#!/usr/bin/env python3
"""Opt-in conformance run of the committed contract diff against the pin.

The driver reads GLUEYNEO_LIBFUTURO_PIN at run time (or --pin). When neither is
present it prints a fixed skip line and exits 77, which CTest maps to a skipped
test. When a pin is present it:

1. validates the pin (exact revision, clean checkout or pristine extraction,
   recorded header size and digest) and refuses symlinks anywhere in the tree;
2. copies the pin into a per-run 0o700 temporary directory, using `git archive`
   with a bounded extraction or a symlink-refusing `shutil.copytree`;
3. applies tests/libfuturo/glueyneo-contract.diff with `git apply --check`
   first and `git apply` second, both with argument arrays and no shell;
4. configures with the default profile (Muhtari and GabbaBoy off), builds with
   two jobs and runs the pin's full CTest suite, each under an explicit time
   bound;
5. writes a canonical receipt with the pin revision, diff digest, copied-tree
   digest, stage durations and outcomes, the observed test inventory, the exact
   failed test names and a redacted excerpt.

The run never writes into the supplied pin and verifies the pin header size and
digest before and after. `pass` is recorded only for a fully green configure,
build and CTest with a positive test inventory; every other result is
`blocked_or_unknown` with the exact stage, reason and preserved output. Exit
codes: 0 for pass, 77 for blocked_or_unknown, 1 for an internal argument,
receipt or pin-integrity error. The driver never runs scripts/check.sh.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import private_paths  # noqa: E402

PIN_MODULE_PATH = Path(__file__).resolve().parent / "test_libfuturo_pin_conformance.py"
_spec = importlib.util.spec_from_file_location(
    "test_libfuturo_pin_conformance", PIN_MODULE_PATH
)
if _spec is None or _spec.loader is None:  # pragma: no cover - import failure
    raise SystemExit(f"could not load {PIN_MODULE_PATH}")
pin_conformance = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pin_conformance)

PIN = pin_conformance.PIN
PIN_HEADER_RELATIVE = pin_conformance.PIN_HEADER_RELATIVE
PIN_HEADER_BYTES = pin_conformance.PIN_HEADER_BYTES
PIN_HEADER_SHA256 = pin_conformance.PIN_HEADER_SHA256
SKIP_RETURN_CODE = pin_conformance.SKIP_RETURN_CODE
execute_bounded = pin_conformance.execute_bounded
ProbeError = pin_conformance.ProbeError
validate_pin = pin_conformance.validate_pin

MAX_PIN_TREE_BYTES = 64 * 1024 * 1024
MAX_CAPTURE_BYTES = 8 * 1024 * 1024
EXCERPT_BYTES = 4000
CONFIGURE_TIMEOUT_SECONDS = 600
BUILD_TIMEOUT_SECONDS = 1200
CTEST_TIMEOUT_SECONDS = 900
SKIP_LINE = (
    "libfuturo contract conformance skipped: GLUEYNEO_LIBFUTURO_PIN is not set"
)


class StageError(RuntimeError):
    """A stage could not reach a green result; the message is the reason."""


class StageTimeout(StageError):
    pass


def file_digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def header_state(pin: Path) -> dict:
    header = pin / PIN_HEADER_RELATIVE
    return {
        "bytes": header.stat().st_size,
        "sha256": file_digest(header),
    }


def scan_tree(root: Path) -> tuple[int, int]:
    """Return (regular file count, total bytes) and reject symlinks/devices."""
    files = 0
    total = 0
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        base = Path(directory)
        if ".git" in dirnames:
            dirnames.remove(".git")
        for name in list(dirnames):
            path = base / name
            if path.is_symlink():
                raise StageError(f"pin tree contains a symlink: {path}")
        for name in filenames:
            path = base / name
            info = path.lstat()
            if path.is_symlink():
                raise StageError(f"pin tree contains a symlink: {path}")
            if not path.is_file():
                raise StageError(f"pin tree contains a non-regular file: {path}")
            files += 1
            total += info.st_size
    if total > MAX_PIN_TREE_BYTES:
        raise StageError(
            f"pin tree is {total} bytes, above the {MAX_PIN_TREE_BYTES}-byte bound"
        )
    return files, total


def tree_digest(root: Path) -> dict:
    digest = hashlib.sha256()
    files = 0
    total = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise StageError(f"copied tree contains a symlink: {path}")
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        size = path.stat().st_size
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(size).encode("ascii"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(file_digest(path)))
        files += 1
        total += size
    return {"tree_sha256": digest.hexdigest(), "files": files, "bytes": total}


def run_bounded(
    argv: list[str], *, cwd: Path | None, timeout: int
) -> tuple[int, str, bool, int]:
    """Run a command with a wall bound and a capped combined output.

    Returns (returncode, output, truncated, duration_ms). The child runs in its
    own session so a timeout kills the whole process group.
    """
    start = time.monotonic()
    try:
        process = subprocess.Popen(
            argv,
            cwd=None if cwd is None else str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    except OSError as error:
        raise StageError(f"could not start {argv[0]}: {error}") from error

    captured = bytearray()
    truncated = False
    lock = threading.Lock()

    def drain() -> None:
        nonlocal truncated
        assert process.stdout is not None
        while True:
            chunk = process.stdout.read(8192)
            if not chunk:
                break
            with lock:
                remaining = MAX_CAPTURE_BYTES - len(captured)
                if remaining > 0:
                    captured.extend(chunk[:remaining])
                if len(chunk) > remaining:
                    truncated = True
        process.stdout.close()

    reader = threading.Thread(target=drain)
    reader.start()
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(process.pid), signal.SIGKILL)
        except OSError:
            process.kill()
        process.wait()
        reader.join()
        raise StageTimeout(f"timed out after {timeout}s: {' '.join(argv)}")
    reader.join()
    duration_ms = int((time.monotonic() - start) * 1000)
    return (
        process.returncode,
        bytes(captured).decode("utf-8", "replace"),
        truncated,
        duration_ms,
    )


def git_tree_size(pin: Path) -> None:
    """Bound a Git checkout's tree and reject tracked symlinks/gitlinks."""
    try:
        result = execute_bounded(
            ["git", "-C", str(pin), "ls-tree", "-r", "-l", PIN],
            timeout=60,
        )
    except ProbeError as error:
        raise StageError(str(error)) from error
    if result.returncode != 0:
        raise StageError(f"git ls-tree failed: {result.stderr.strip()}")
    total = 0
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        meta, _, path = line.partition("\t")
        fields = meta.split()
        if len(fields) < 4:
            raise StageError(f"unexpected git ls-tree row: {line}")
        mode, kind, _object, size = fields[0], fields[1], fields[2], fields[3]
        if mode == "120000":
            raise StageError(f"pin tree contains a tracked symlink: {path}")
        if kind != "blob" or not size.isdigit():
            raise StageError(f"pin tree contains a non-blob entry: {path}")
        total += int(size)
    if total > MAX_PIN_TREE_BYTES:
        raise StageError(
            f"pin tree is {total} bytes, above the {MAX_PIN_TREE_BYTES}-byte bound"
        )


def copy_from_checkout(pin: Path, destination: Path) -> None:
    git_tree_size(pin)
    scan_tree(pin)
    archive = destination.parent / "pin.tar"
    result = run_bounded(
        [
            "git",
            "-C",
            str(pin),
            "archive",
            "--format=tar",
            f"--output={archive}",
            PIN,
        ],
        cwd=None,
        timeout=120,
    )
    returncode, output, _truncated, _duration = result
    if returncode != 0:
        raise StageError(f"git archive failed: {output.strip()}")
    if not archive.is_file():
        raise StageError("git archive produced no archive")
    if archive.stat().st_size > MAX_PIN_TREE_BYTES:
        raise StageError("git archive exceeds the 64 MiB bound")
    extract_archive(archive, destination)


def extract_archive(archive: Path, destination: Path) -> None:
    try:
        handle = tarfile.open(archive, "r:")
    except tarfile.TarError as error:
        raise StageError(f"could not open the pin archive: {error}") from error
    with handle:
        members = handle.getmembers()
        total = 0
        for member in members:
            name = member.name
            path = PurePosixPath(name)
            if path.is_absolute() or name.startswith("/"):
                raise StageError(f"archive member is absolute: {name}")
            if ".." in path.parts:
                raise StageError(f"archive member escapes the tree: {name}")
            if member.issym() or member.islnk():
                raise StageError(f"archive member is a link: {name}")
            if member.isdev() or member.isfifo():
                raise StageError(f"archive member is a device: {name}")
            total += member.size
        if total > MAX_PIN_TREE_BYTES:
            raise StageError(
                f"archive extracts {total} bytes, above the 64 MiB bound"
            )
        try:
            handle.extractall(destination, filter="data")
        except TypeError:  # Python without the extraction filter
            handle.extractall(destination)


def copy_from_archive(pin: Path, destination: Path) -> None:
    files, total = scan_tree(pin)
    if total > MAX_PIN_TREE_BYTES:
        raise StageError("pin tree exceeds the 64 MiB bound")
    shutil.copytree(pin, destination, symlinks=False)


def apply_diff(copy_root: Path, diff: Path) -> dict:
    for arguments in (
        ["git", "apply", "--check", "-p1", str(diff)],
        ["git", "apply", "-p1", str(diff)],
    ):
        returncode, output, _truncated, _duration = run_bounded(
            arguments, cwd=copy_root, timeout=120
        )
        if returncode != 0:
            raise StageError(
                f"{' '.join(arguments[:3])} failed: {output.strip()}"
            )
    return {"sha256": file_digest(diff), "bytes": diff.stat().st_size}


def parse_inventory(output: str) -> list[str]:
    # CTest right-aligns the test number, so a single-digit test prints
    # `Test  #1:` while a two-digit test prints `Test #10:`.
    names = []
    for line in output.splitlines():
        match = re.match(r"^\s*Test\s+#\d+:\s*(\S+)", line)
        if match:
            names.append(match.group(1))
    return names


def parse_failed(output: str) -> list[str]:
    failed = []
    for line in output.splitlines():
        match = re.match(r"^\s*Test\s+#\d+:\s*(\S+).*\*\*\*Failed", line)
        if match is None:
            match = re.match(r"^\s*\d+\s+-\s+(\S+)\s+\(Failed\)", line)
        if match and match.group(1) not in failed:
            failed.append(match.group(1))
    return failed


def sanitize(text: str, *, pin: Path, temp_dir: Path) -> str:
    for value, label in (
        (str(pin), "<pin>"),
        (str(temp_dir), "<temp>"),
        (str(ROOT), "<repo>"),
    ):
        text = text.replace(value, label)
    text = private_paths.redact(text)
    if len(text) > EXCERPT_BYTES:
        text = text[-EXCERPT_BYTES:]
    return text


def write_receipt(path: Path, receipt: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n"
    path.write_text(text, encoding="utf-8")


def blocked(receipt: dict, stage: str, reason: str, excerpt: str = "") -> dict:
    receipt["outcome"] = "blocked_or_unknown"
    receipt["blocked"] = {
        "stage": stage,
        "reason": reason,
        "excerpt": excerpt,
    }
    return receipt


def run(args: argparse.Namespace, receipt: dict) -> int:
    pin_value = args.pin or os.environ.get("GLUEYNEO_LIBFUTURO_PIN", "")
    if not pin_value:
        receipt["outcome"] = "skipped"
        receipt["skip"] = "GLUEYNEO_LIBFUTURO_PIN is not set"
        print(SKIP_LINE)
        return SKIP_RETURN_CODE

    pin = Path(pin_value)
    receipt["pin"]["path_kind"] = "git-checkout" if (pin / ".git").exists() else "archive"
    receipt["pin"]["revision"] = PIN

    work_dir = args.work_dir
    if work_dir is None:
        receipt["outcome"] = "fail"
        receipt["error"] = "internal argument error: --work-dir is required"
        return 1
    if args.receipt is None:
        receipt["outcome"] = "fail"
        receipt["error"] = "internal argument error: --receipt is required"
        return 1

    temp_dir: Path | None = None
    stage = "validation"
    try:
        if pin.is_symlink() or not pin.is_dir():
            raise StageError(f"pin is not a regular directory: {pin}")
        work_resolved = work_dir.resolve()
        pin_resolved = pin.resolve()
        if work_resolved == pin_resolved or work_resolved.is_relative_to(pin_resolved):
            raise StageError("--work-dir resolves inside the pin")
        receipt_resolved = args.receipt.resolve()
        if (
            receipt_resolved == pin_resolved
            or receipt_resolved.is_relative_to(pin_resolved)
        ):
            raise StageError("--receipt resolves inside the pin")

        problem = validate_pin(pin)
        if problem:
            raise StageError(problem)
        scan_tree(pin)

        before = header_state(pin)
        receipt["pin"]["header_before"] = before

        diff = args.diff
        if diff.is_symlink() or not diff.is_file():
            raise StageError(f"--diff is not a regular file: {diff}")
        diff_absolute = diff.resolve()
        receipt["diff"] = {"path": str(diff), "sha256": file_digest(diff),
                           "bytes": diff.stat().st_size}

        work_dir.mkdir(parents=True, exist_ok=True)
        temp_dir = Path(tempfile.mkdtemp(prefix="lf-contract-", dir=work_dir))
        os.chmod(temp_dir, 0o700)
        copy_root = temp_dir / "pin"
        build_dir = temp_dir / "build"

        stage = "copy"
        stage_start = time.monotonic()
        if (pin / ".git").exists():
            copy_from_checkout(pin, copy_root)
        else:
            copy_from_archive(pin, copy_root)
        receipt["stages"]["copy"] = {
            "outcome": "pass",
            "duration_ms": int((time.monotonic() - stage_start) * 1000),
        }

        stage = "apply"
        apply_start = time.monotonic()
        receipt["diff"].update(apply_diff(copy_root, diff_absolute))
        receipt["copy"] = tree_digest(copy_root)
        receipt["stages"]["apply"] = {
            "outcome": "pass",
            "duration_ms": int((time.monotonic() - apply_start) * 1000),
        }

        stage = "configure"

        configure = [
            "cmake",
            "-S",
            str(copy_root),
            "-B",
            str(build_dir),
            "-DBUILD_TESTING=ON",
            "-DCMAKE_BUILD_TYPE=Debug",
            "-DLIBFUTURO_ENABLE_MUHTARI=OFF",
            "-DLIBFUTURO_ENABLE_GABBABOY=OFF",
        ]
        returncode, output, truncated, duration = run_bounded(
            configure, cwd=None, timeout=CONFIGURE_TIMEOUT_SECONDS
        )
        receipt["stages"]["configure"] = {
            "outcome": "pass" if returncode == 0 else "blocked_or_unknown",
            "exit_code": returncode,
            "duration_ms": duration,
            "output_truncated": truncated,
        }
        if returncode != 0:
            excerpt = sanitize(output, pin=pin, temp_dir=temp_dir)
            receipt["excerpt"] = excerpt
            blocked(receipt, "configure", f"cmake configure exited {returncode}",
                    excerpt)
            return SKIP_RETURN_CODE

        build = ["cmake", "--build", str(build_dir), "--parallel", "2"]
        stage = "build"
        returncode, output, truncated, duration = run_bounded(
            build, cwd=None, timeout=BUILD_TIMEOUT_SECONDS
        )
        receipt["stages"]["build"] = {
            "outcome": "pass" if returncode == 0 else "blocked_or_unknown",
            "exit_code": returncode,
            "duration_ms": duration,
            "output_truncated": truncated,
        }
        if returncode != 0:
            excerpt = sanitize(output, pin=pin, temp_dir=temp_dir)
            receipt["excerpt"] = excerpt
            blocked(receipt, "build", f"cmake build exited {returncode}", excerpt)
            return SKIP_RETURN_CODE

        list_code, list_output, _list_truncated, _list_duration = run_bounded(
            ["ctest", "--test-dir", str(build_dir), "-N"],
            cwd=None,
            timeout=120,
        )
        inventory = parse_inventory(list_output) if list_code == 0 else []
        receipt["observed_tests"] = inventory
        receipt["observed_test_count"] = len(inventory)

        ctest = [
            "ctest",
            "--test-dir",
            str(build_dir),
            "--output-on-failure",
            "--no-tests=error",
        ]
        stage = "ctest"
        returncode, output, truncated, duration = run_bounded(
            ctest, cwd=None, timeout=CTEST_TIMEOUT_SECONDS
        )
        failed = parse_failed(output)
        receipt["failed_tests"] = failed
        receipt["stages"]["ctest"] = {
            "outcome": "pass" if returncode == 0 else "blocked_or_unknown",
            "exit_code": returncode,
            "duration_ms": duration,
            "output_truncated": truncated,
        }
        if returncode != 0:
            excerpt = sanitize(output, pin=pin, temp_dir=temp_dir)
            receipt["excerpt"] = excerpt
            blocked(
                receipt,
                "ctest",
                f"ctest exited {returncode} with failed tests: {failed}",
                excerpt,
            )
            return SKIP_RETURN_CODE
        if not inventory:
            excerpt = sanitize(output, pin=pin, temp_dir=temp_dir)
            receipt["excerpt"] = excerpt
            blocked(receipt, "ctest", "ctest reported an empty test inventory",
                    excerpt)
            return SKIP_RETURN_CODE

        receipt["outcome"] = "pass"
        return 0
    except StageError as error:
        if temp_dir is not None:
            receipt["excerpt"] = sanitize(
                str(error), pin=pin, temp_dir=temp_dir
            )
        else:
            receipt["excerpt"] = ""
        blocked(receipt, stage, str(error), receipt["excerpt"])
        return SKIP_RETURN_CODE
    finally:
        if temp_dir is not None:
            shutil.rmtree(temp_dir, ignore_errors=True)
        if "header_before" in receipt["pin"]:
            try:
                after = header_state(pin)
            except OSError:
                after = None
            receipt["pin"]["header_after"] = after
            receipt["pin"]["header_unchanged"] = after == receipt["pin"][
                "header_before"
            ]
            if after is not None and not receipt["pin"]["header_unchanged"]:
                receipt["outcome"] = "fail"
                receipt["blocked"] = {
                    "stage": "pin-integrity",
                    "reason": "the pin header changed during the run",
                    "excerpt": "",
                }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the committed contract diff against the pinned libfuturo."
    )
    parser.add_argument("--pin", type=Path)
    parser.add_argument("--diff", required=True, type=Path)
    parser.add_argument("--work-dir", type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args(argv)

    receipt = {
        "schema_version": 1,
        "outcome": "blocked_or_unknown",
        "pin": {},
        "diff": {"path": str(args.diff)},
        "stages": {},
        "observed_tests": [],
        "observed_test_count": 0,
        "failed_tests": [],
        "excerpt": "",
    }

    try:
        code = run(args, receipt)
    except Exception as error:  # noqa: BLE001 - internal error is a hard fail
        receipt["outcome"] = "fail"
        receipt["error"] = f"internal error: {error}"
        code = 1

    if receipt.get("outcome") == "fail" and code != 1:
        code = 1

    if args.receipt is not None:
        try:
            write_receipt(args.receipt, receipt)
        except OSError as error:
            print(
                f"libfuturo contract conformance failed: could not write receipt: {error}",
                file=sys.stderr,
            )
            return 1

    if code == 0:
        print(
            "libfuturo contract conformance passed: "
            f"{receipt['observed_test_count']} tests at {PIN}"
        )
    elif code == SKIP_RETURN_CODE and receipt.get("blocked"):
        print(
            "libfuturo contract conformance blocked_or_unknown: "
            f"{receipt['blocked']['stage']}: {receipt['blocked']['reason']}",
            file=sys.stderr,
        )
    return code


if __name__ == "__main__":
    sys.exit(main())
