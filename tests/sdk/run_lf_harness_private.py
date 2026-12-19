#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Opt-in private Last Blade 2 harness wrapper.

The wrapper is never a CI dependency. It accepts two caller-supplied ZIP spans
that must resolve inside ``<root>/local``, runs the built ``lf_harness``
``private-zip`` mode in a bounded child process, and writes only to an ignored
``<root>/local/qualification/20-lf-harness-<run-id>/`` directory created 0o700
with every file created exclusively at 0o600. Child output is redacted with
``tools/private_paths.py`` and scanned before any write; a survivor refuses the
write. The console prints only one fixed label and ``pass``, ``fail`` or
``blocked_or_unknown``.

The local receipt records the outcome, case inventory, assertion count, source
revision, provider and harness SHA-256, trace SHA-256 and the unadmitted
booleans from ``git check-ignore``, ``git ls-files`` and the bounded
``tools/public_content.py --history-base <compiled revision>`` scan. No private
path, media hash or media byte enters a tracked file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import private_paths  # noqa: E402

FIXED_LABEL = "lf-harness-private"
MAX_INPUT_BYTES = 64 * 1024 * 1024
MAX_CHILD_SECONDS = 240.0
MAX_CHILD_OUTPUT_BYTES = 1024 * 1024
RUN_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
OUTCOMES = ("pass", "fail", "blocked_or_unknown")
NOFOLLOW_AVAILABLE = hasattr(os, "O_NOFOLLOW")


class WrapperError(RuntimeError):
    """A named refusal with one fixed outcome."""

    def __init__(self, outcome: str, message: str):
        super().__init__(message)
        self.outcome = outcome


def emit_outcome(outcome: str) -> None:
    """Print only the fixed label and one outcome. Never print a path."""
    print(f"{FIXED_LABEL}: {outcome}")


def _within(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def resolve_local_input(root: Path, supplied: str | Path) -> Path:
    """Resolve one private input strictly inside ``<root>/local``."""
    local_path = root / "local"
    if local_path.is_symlink():
        raise WrapperError("fail", "local/ must not be a symlink")
    local = local_path.resolve()
    candidate = Path(supplied)
    try:
        info = candidate.lstat()
    except OSError as error:
        raise WrapperError("fail", "private input is missing") from error
    if stat.S_ISLNK(info.st_mode):
        raise WrapperError("fail", "private input must not be a symlink")
    if not stat.S_ISREG(info.st_mode):
        raise WrapperError("fail", "private input must be a regular file")
    if info.st_size <= 0 or info.st_size > MAX_INPUT_BYTES:
        raise WrapperError("fail", "private input is empty or exceeds 64 MiB")
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as error:
        raise WrapperError("fail", "private input could not be resolved") from error
    if not _within(resolved, local):
        raise WrapperError("fail", "private input must resolve inside local/")
    return resolved


def create_private_dir(root: Path, run_id: str) -> Path:
    """Create the ignored per-run directory at mode 0o700."""
    if RUN_ID.fullmatch(run_id) is None:
        raise WrapperError("fail", "run id is not a bounded path-safe token")
    local = root / "local"
    qualification = local / "qualification"
    if local.is_symlink() or qualification.is_symlink():
        raise WrapperError("fail", "private output directory must not be a symlink")
    qualification.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory = qualification / f"20-lf-harness-{run_id}"
    if directory.is_symlink():
        raise WrapperError("fail", "private output directory must not be a symlink")
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode):
        raise WrapperError("fail", "private output path is not a directory")
    os.chmod(directory, 0o700)
    return directory


def create_private_file(path: Path, data: bytes) -> None:
    """Create one file exclusively at mode 0o600 without following a symlink."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if NOFOLLOW_AVAILABLE:
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags, 0o600)
    except FileExistsError as error:
        raise WrapperError("fail", "private file already exists") from error
    except OSError as error:
        raise WrapperError("fail", "private file could not be created") from error
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
    except BaseException:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise


def redact_text(text: str, root: Path, output_dir: Path) -> str:
    return private_paths.redact(text, extra_roots=(root, output_dir))


def ensure_public(text: str, root: Path, output_dir: Path) -> None:
    private_paths.scan_public(text, extra_roots=(root, output_dir))


def run_child(command: list[str], root: Path,
              timeout: float = MAX_CHILD_SECONDS) -> dict:
    started = time.monotonic()
    try:
        child = subprocess.Popen(
            command,
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=(os.name == "posix"),
        )
    except OSError as error:
        raise WrapperError("blocked_or_unknown",
                           "harness executable could not be started") from error
    output = bytearray()
    overflow = threading.Event()

    def read_output() -> None:
        assert child.stdout is not None
        while True:
            chunk = child.stdout.read(4096)
            if not chunk:
                return
            if len(output) + len(chunk) > MAX_CHILD_OUTPUT_BYTES:
                overflow.set()
                return
            output.extend(chunk)

    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
    deadline = time.monotonic() + timeout
    timed_out = False
    while child.poll() is None:
        if overflow.is_set() or time.monotonic() >= deadline:
            timed_out = not overflow.is_set()
            if os.name == "posix":
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:  # pragma: no cover - non-POSIX
                child.kill()
            break
        time.sleep(0.02)
    returncode = child.wait()
    reader.join(timeout=2.0)
    if child.stdout is not None:
        child.stdout.close()
    return {
        "returncode": returncode,
        "output": output.decode("utf-8", errors="replace"),
        "timed_out": timed_out,
        "overflow": overflow.is_set(),
        "seconds": time.monotonic() - started,
    }


def parse_sdk_result(output: str) -> dict:
    lines = [line for line in output.splitlines() if line.startswith("SDK_RESULT ")]
    if len(lines) != 1:
        raise WrapperError("fail", "expected exactly one SDK_RESULT line")
    try:
        return json.loads(lines[0][len("SDK_RESULT "):])
    except json.JSONDecodeError as error:
        raise WrapperError("fail", "SDK_RESULT is not valid JSON") from error


def parse_case_inventory(output: str) -> list[str]:
    return sorted({line.split()[2] for line in output.splitlines()
                   if line.startswith("# CASE ") and len(line.split()) >= 3})


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def provider_library(build_dir: Path) -> Path | None:
    for name in ("libglueyneo_libfuturo.dylib", "libglueyneo_libfuturo.so",
                 "glueyneo_libfuturo.dll"):
        candidate = build_dir / name
        if candidate.is_file():
            return candidate
    return None


def resolve_revision(root: Path, revision: object) -> str | None:
    """Resolve a recorded (possibly short) revision to a full commit ID."""
    if not isinstance(revision, str) or not revision:
        return None
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--verify", "--quiet",
             f"{revision}^{{commit}}"],
            cwd=root, capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    resolved = result.stdout.strip()
    if result.returncode != 0 or re.fullmatch(r"[0-9a-f]{40,64}", resolved) is None:
        return None
    return resolved


def unadmitted_proofs(root: Path, path: Path,
                      source_revision: object) -> dict:
    """Prove the private evidence path is ignored, untracked and public-clean.

    The public-content scan is bounded to commits new since the compiled source
    revision, matching the lane's ``--history-base`` invocation. Scanning the
    full reachable history exceeds the frozen history budget on a full clone and
    would report a successful private run as ``fail``. When the revision cannot
    be resolved the bounded proof is recorded as blocked, never promoted to a
    pass.
    """
    ignored = subprocess.run(["git", "check-ignore", "-q", "--", str(path)],
                             cwd=root, capture_output=True, timeout=60,
                             check=False).returncode == 0
    untracked = subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", str(path)],
        cwd=root, capture_output=True, timeout=60, check=False).returncode != 0
    base = resolve_revision(root, source_revision)
    command = [sys.executable, "tools/public_content.py", "--root", "."]
    if base is not None:
        command.extend(["--history-base", base])
    completed = subprocess.run(command, cwd=root, capture_output=True,
                               timeout=600, check=False)
    public_clean = completed.returncode == 0
    reason = None
    if not public_clean:
        match = re.search(r'"reason":"([^"]+)"',
                          completed.stdout.decode("utf-8", "replace"))
        reason = match.group(1) if match else None
    blocked = (not public_clean and base is None
               and reason == "history-total-limit")
    return {"git_check_ignore": ignored, "git_ls_files_absent": untracked,
            "public_content_clean": public_clean,
            "public_content_history_base": base,
            "public_content_reason": reason,
            "public_content_blocked": blocked}


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--game", required=True)
    parser.add_argument("--bios", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--harness", type=Path,
                        help="built lf_harness path (default build/sdk-debug)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        game = resolve_local_input(root, args.game)
        bios = resolve_local_input(root, args.bios)
        output_dir = create_private_dir(root, args.run_id)
        build_dir = (root / "build" / "sdk-debug").resolve()
        suffix = ".exe" if sys.platform == "win32" else ""
        harness = (args.harness or (build_dir / f"lf_harness{suffix}")).resolve()
        if not harness.is_file():
            raise WrapperError("blocked_or_unknown",
                               "the lf_harness executable is not built")
        provider = provider_library(build_dir)
        if provider is None:
            raise WrapperError("blocked_or_unknown",
                               "the provider library is not built")

        child = run_child([str(harness), "private-zip",
                           "--output-dir", str(output_dir),
                           "--game", str(game), "--bios", str(bios)], root)
        redacted = redact_text(child["output"], root, output_dir)
        try:
            ensure_public(redacted, root, output_dir)
        except private_paths.PrivatePathError as error:
            raise WrapperError("fail",
                               "private path survived redaction") from error
        if child["timed_out"]:
            raise WrapperError("fail", "harness child exceeded its time bound")
        if child["overflow"]:
            raise WrapperError("fail", "harness child exceeded its output bound")
        if child["returncode"] != 0:
            raise WrapperError("fail", "harness child exited nonzero")
        sdk = parse_sdk_result(child["output"])
        if sdk.get("outcome") != "pass":
            raise WrapperError("fail", "harness outcome is not pass")
        if not isinstance(sdk.get("cases"), int) or sdk["cases"] <= 0:
            raise WrapperError("fail", "harness cases are not positive")
        if not isinstance(sdk.get("assertions"), int) or sdk["assertions"] <= 0:
            raise WrapperError("fail", "harness assertions are not positive")
        cases = parse_case_inventory(child["output"])
        if cases != ["lf.harness.private-zip"]:
            raise WrapperError("fail", "harness case inventory differs")

        trace = output_dir / "private.trace"
        meta = output_dir / "private.json"
        for path in (trace, meta):
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode):
                raise WrapperError("fail", "private evidence is not a regular file")
        proofs = unadmitted_proofs(
            root, output_dir, sdk.get("identity", {}).get("source_revision"))
        if not (proofs["git_check_ignore"] and proofs["git_ls_files_absent"]):
            raise WrapperError("fail", "private evidence is not provably unadmitted")
        if not proofs["public_content_clean"]:
            if proofs["public_content_blocked"]:
                raise WrapperError("blocked_or_unknown",
                                   "public-content history proof is blocked")
            raise WrapperError("fail", "public content scan found a survivor")

        receipt = {
            "schema_version": 1,
            "mode": "private",
            "outcome": "pass",
            "run_id": args.run_id,
            "case_inventory": cases,
            "cases": sdk["cases"],
            "assertions": sdk["assertions"],
            "source_revision": sdk.get("identity", {}).get("source_revision"),
            "configuration": sdk.get("identity", {}).get("configuration"),
            "harness_sha256": sha256_file(harness),
            "provider_sha256": sha256_file(provider),
            "trace_sha256": sha256_file(trace),
            "trace_bytes": trace.stat().st_size,
            "private_meta_sha256": sha256_file(meta),
            "no_follow_available": NOFOLLOW_AVAILABLE,
            "posix_mode_bits": os.name == "posix",
            "unadmitted": proofs,
            "child_output": redacted,
        }
        try:
            private_paths.scan_public_value(receipt,
                                            extra_roots=(root, output_dir))
        except private_paths.PrivatePathError as error:
            raise WrapperError("fail",
                               "private path survived in the local receipt") from error
        create_private_file(output_dir / "receipt.json", canonical(receipt))
        emit_outcome("pass")
        return 0
    except WrapperError as error:
        emit_outcome(error.outcome)
        return 0 if error.outcome == "pass" else (
            1 if error.outcome == "fail" else 2)
    except Exception:  # noqa: BLE001 - never print an exception that may carry a path
        emit_outcome("blocked_or_unknown")
        return 2


if __name__ == "__main__":
    sys.exit(main())
