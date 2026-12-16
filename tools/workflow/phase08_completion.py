#!/usr/bin/env python3
"""Reconcile Phase 08 bookkeeping without turning plan coverage into acceptance."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


WORKSTREAM = "cpu-bus-diagnostic-sdk-alpha"
PHASE_DIR = "08-zip-and-bios-first-play"
PHASE_REQUIREMENTS = ("LOAD-01", "LOAD-03", "LOAD-04", "PLAY-01", "DEL-07", "DOC-04")
# Include the checked gap plans added after the original 08-01..08-08 set.
# Keep this allowlist aligned with the canonical plan files in the active phase.
PHASE_PLANS = frozenset(f"08-{number:02d}" for number in range(1, 17))
SOURCE_COMMIT_RE = re.compile(r"[0-9a-f]{40}")
DEFAULT_ROOT = Path(__file__).resolve().parents[2]
LOCK_WAIT_SECONDS = 10.0


class CompletionError(Exception):
    """A malformed, unsafe, or unproven Phase 08 completion request."""


def _path(root: Path, relative: str, *, required: bool = True) -> Path:
    """Resolve a fixed project-relative target while rejecting symlink traversal."""
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise CompletionError("project root is not a directory")
    candidate = root / relative
    try:
        relative_parts = Path(relative).parts
        current = root
        for part in relative_parts[:-1]:
            current = current / part
            if current.is_symlink() or not current.is_dir():
                raise CompletionError("planning target contains an unsafe directory")
        if candidate.is_symlink():
            raise CompletionError("planning target is a symbolic link")
        if required and not candidate.is_file():
            raise CompletionError("required planning file is missing")
        if candidate.exists():
            resolved = candidate.resolve(strict=True)
        else:
            resolved = candidate.parent.resolve(strict=True) / candidate.name
        if resolved != root and root not in resolved.parents:
            raise CompletionError("planning target escapes the project root")
    except OSError as error:
        raise CompletionError("planning target could not be inspected") from error
    return candidate


def _frontmatter(text: str, label: str) -> tuple[list[str], int]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise CompletionError(f"{label} has no YAML frontmatter")
    end = next((index for index in range(1, len(lines))
                if lines[index].strip() == "---"), None)
    if end is None:
        raise CompletionError(f"{label} frontmatter is unterminated")
    return lines, end


def _field_value(lines: list[str], end: int, key: str, label: str) -> str:
    matches = []
    pattern = re.compile(rf"^{re.escape(key)}:\s*(.*?)\s*(?:\r?\n)?$")
    for index, line in enumerate(lines[1:end], start=1):
        match = pattern.fullmatch(line)
        if match:
            matches.append(match.group(1))
    if len(matches) != 1:
        raise CompletionError(f"{label} must contain exactly one {key} field")
    return matches[0]


def _yaml_array(value: str, label: str) -> list[str]:
    match = re.fullmatch(r"\[([^\]]*)\]", value.strip())
    if match is None:
        raise CompletionError(f"{label} must be a simple inline array")
    body = match.group(1).strip()
    items = [] if not body else [item.strip().strip("\"'") for item in body.split(",")]
    if any(not item for item in items) or len(items) != len(set(items)):
        raise CompletionError(f"{label} contains empty or duplicate IDs")
    return items


def _plan_requirements(root: Path, plan_id: str) -> tuple[Path, list[str]]:
    if plan_id not in PHASE_PLANS:
        raise CompletionError("plan ID must be a known Phase 08 plan such as 08-01")
    relatives = (
        f".planning/workstreams/{WORKSTREAM}/phases/{PHASE_DIR}/{plan_id}-PLAN.md",
        # Milestone completion archives the v0.3 phase directories here.
        f".planning/workstreams/{WORKSTREAM}/milestones/v0.3-phases/"
        f"{PHASE_DIR}/{plan_id}-PLAN.md",
    )
    path = None
    for relative in relatives:
        try:
            candidate = _path(root, relative)
        except CompletionError:
            continue
        if candidate.is_file():
            path = candidate
            break
    if path is None:
        raise CompletionError("plan file could not be read")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise CompletionError("plan file could not be read") from error
    lines, end = _frontmatter(text, "plan")
    declared_phase = _field_value(lines, end, "phase", "plan").strip("\"'")
    declared_plan = _field_value(lines, end, "plan", "plan").strip("\"'")
    if declared_phase != PHASE_DIR or declared_plan != plan_id[-2:]:
        raise CompletionError("plan identity does not match its fixed Phase 08 path")
    requirements = _yaml_array(_field_value(lines, end, "requirements", "plan"),
                               "plan requirements")
    if not set(requirements).issubset(PHASE_REQUIREMENTS):
        raise CompletionError("plan declares a requirement outside Phase 08 ownership")
    return path, requirements


def _target_paths(root: Path, plan_id: str, *, summary_required: bool,
                  inspect_summary: bool = True
                  ) -> tuple[Path, Path, Path, list[str]]:
    root = root.resolve(strict=True)
    req_path = _path(root, f".planning/workstreams/{WORKSTREAM}/REQUIREMENTS.md")
    _plan_path, plan_requirements = _plan_requirements(root, plan_id)
    summary_relative = (f".planning/workstreams/{WORKSTREAM}/phases/{PHASE_DIR}/"
                        f"{plan_id}-SUMMARY.md")
    # Shipping owns the plan/requirements scope only. Do not inspect even the
    # existence or target of an execution summary in that mode.
    summary_path = (_path(root, summary_relative, required=summary_required)
                    if inspect_summary else root / summary_relative)
    return root, req_path, summary_path, plan_requirements


def _row_locations(text: str) -> tuple[dict[str, int], dict[str, int]]:
    lines = text.splitlines(keepends=True)
    checkboxes: dict[str, int] = {}
    traceability: dict[str, int] = {}
    in_traceability = False
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped == "## Traceability":
            if in_traceability:
                raise CompletionError("requirements document has duplicate Traceability sections")
            in_traceability = True
            continue
        if in_traceability and stripped.startswith("## "):
            in_traceability = False
        if not in_traceability:
            check = re.match(r"^\s*-\s*\[[ xX]\]\s+\*\*([A-Z0-9-]+)\*\*", line)
            if check and check.group(1) in PHASE_REQUIREMENTS:
                requirement = check.group(1)
                if requirement in checkboxes:
                    raise CompletionError("requirements document has duplicate Phase 08 checkboxes")
                checkboxes[requirement] = index
        else:
            row = re.match(r"^\s*\|\s*([A-Z0-9-]+)\s*\|\s*Phase 08\s*\|\s*([^|]+)\|", line)
            if row and row.group(1) in PHASE_REQUIREMENTS:
                requirement = row.group(1)
                if requirement in traceability:
                    raise CompletionError("requirements document has duplicate Phase 08 trace rows")
                traceability[requirement] = index
    expected = set(PHASE_REQUIREMENTS)
    if set(checkboxes) != expected or set(traceability) != expected:
        raise CompletionError("requirements document is missing a Phase 08 checkbox or trace row")
    return checkboxes, traceability


def _requirement_statuses(text: str) -> dict[str, tuple[str, str]]:
    lines = text.splitlines(keepends=True)
    checkbox_rows, trace_rows = _row_locations(text)
    statuses: dict[str, tuple[str, str]] = {}
    for requirement in PHASE_REQUIREMENTS:
        checkbox_line = lines[checkbox_rows[requirement]]
        checkbox = re.match(r"^\s*-\s*\[([ xX])\]", checkbox_line)
        trace = re.match(
            r"^\s*\|\s*[A-Z0-9-]+\s*\|\s*Phase 08\s*\|\s*([^|]+)\|",
            lines[trace_rows[requirement]],
        )
        if checkbox is None or trace is None:
            raise CompletionError("requirements status row is malformed")
        statuses[requirement] = (
            "Complete" if checkbox.group(1).lower() == "x" else "Pending",
            trace.group(1).strip(),
        )
    return statuses


def _set_requirement_statuses(text: str, desired: dict[str, str]) -> str:
    lines = text.splitlines(keepends=True)
    checkbox_rows, trace_rows = _row_locations(text)
    for requirement, status in desired.items():
        if requirement not in PHASE_REQUIREMENTS or status not in {"Pending", "Complete"}:
            raise CompletionError("requested requirement status is unsupported")
        index = checkbox_rows[requirement]
        line = lines[index]
        marker = "x" if status == "Complete" else " "
        changed, count = re.subn(r"^(\s*-\s*)\[[ xX]\]", rf"\1[{marker}]", line, count=1)
        if count != 1:
            raise CompletionError("requirements checkbox is malformed")
        lines[index] = changed

        index = trace_rows[requirement]
        line = lines[index]
        changed, count = re.subn(
            r"^(\s*\|\s*[A-Z0-9-]+\s*\|\s*Phase 08\s*\|\s*)([^|]+)(\|.*)$",
            lambda match: (match.group(1) + status
                           + re.search(r"\s*$", match.group(2)).group() + match.group(3)),
            line,
            count=1,
        )
        if count != 1:
            raise CompletionError("requirements traceability row is malformed")
        lines[index] = changed
    return "".join(lines)


def _summary_arrays(text: str) -> tuple[list[str], list[str], list[str], int]:
    lines, end = _frontmatter(text, "summary")
    phase = _field_value(lines, end, "phase", "summary").strip("\"'")
    plan = _field_value(lines, end, "plan", "summary").strip("\"'")
    if phase != PHASE_DIR or plan != "01" and not re.fullmatch(r"[0-9]{2}", plan):
        raise CompletionError("summary identity is malformed")
    covered = _yaml_array(_field_value(lines, end, "requirements-covered", "summary"),
                          "summary requirements-covered")
    completed = _yaml_array(_field_value(lines, end, "requirements-completed", "summary"),
                            "summary requirements-completed")
    return lines, covered, completed, end


def _set_summary_arrays(text: str, plan_id: str, requirements: list[str]) -> str:
    lines, _covered, _completed, end = _summary_arrays(text)
    for key, values in (("requirements-covered", requirements),
                        ("requirements-completed", [])):
        found = []
        pattern = re.compile(rf"^{re.escape(key)}:\s*\[[^\]]*\]\s*(?:#.*)?$")
        for index in range(1, end):
            if pattern.fullmatch(lines[index].rstrip("\r\n")):
                found.append(index)
        if len(found) != 1:
            raise CompletionError(f"summary must contain exactly one {key} inline array")
        newline = "\r\n" if lines[found[0]].endswith("\r\n") else "\n" if lines[found[0]].endswith("\n") else ""
        lines[found[0]] = f"{key}: [{', '.join(values)}]{newline}"
    # The summary path already selects the plan. Validate its declared number as well.
    summary_plan = _field_value(lines, end, "plan", "summary").strip("\"'")
    if summary_plan != plan_id[-2:]:
        raise CompletionError("summary identity does not match the requested plan")
    return "".join(lines)


def _lock_name(root: Path) -> Path:
    identity = hashlib.sha256(str(root.resolve()).encode("utf-8")).hexdigest()[:24]
    return Path(tempfile.gettempdir()) / f"glueyneo-phase08-{identity}.lock"


@contextmanager
def _exclusive_lock(root: Path, timeout: float = LOCK_WAIT_SECONDS) -> Iterator[None]:
    """Serialize writers with a persistent lock in the system temporary directory."""
    lock_path = _lock_name(root)
    try:
        handle = open(lock_path, "a+b")
    except OSError as error:
        raise CompletionError("could not open the local completion lock") from error
    try:
        if os.name == "nt":
            import msvcrt

            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b"\0")
                handle.flush()
            deadline = time.monotonic() + timeout
            while True:
                try:
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() >= deadline:
                        raise CompletionError("timed out waiting for the completion lock")
                    time.sleep(0.025)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            deadline = time.monotonic() + timeout
            while True:
                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise CompletionError("timed out waiting for the completion lock")
                    time.sleep(0.025)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    finally:
        handle.close()


def _prepare_atomic(path: Path, content: str) -> Path:
    try:
        mode = path.stat().st_mode & 0o777
        descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp",
                                            dir=path.parent)
        temporary = Path(name)
        os.chmod(temporary, mode)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(content.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())
        return temporary
    except (OSError, UnicodeError) as error:
        raise CompletionError("could not prepare an atomic planning-file update") from error


def _replace_files(changes: dict[Path, str], originals: dict[Path, str]) -> None:
    prepared: dict[Path, Path] = {}
    replaced: list[Path] = []
    try:
        for path, content in changes.items():
            prepared[path] = _prepare_atomic(path, content)
        for path, temporary in prepared.items():
            os.replace(temporary, path)
            replaced.append(path)
    except (OSError, CompletionError) as error:
        # Restore already replaced files from their original contents if a later
        # rename fails. Each replacement is same-directory and atomic.
        for path in reversed(replaced):
            try:
                restore = _prepare_atomic(path, originals[path])
                os.replace(restore, path)
            except (OSError, CompletionError):
                pass
        if isinstance(error, CompletionError):
            raise
        raise CompletionError("atomic planning-file replacement failed") from error
    finally:
        for temporary in prepared.values():
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise CompletionError("planning document could not be read") from error


def _requirements_for_stage(stage: str) -> dict[str, str]:
    if stage == "shipping":
        return {"DEL-07": "Complete"}
    return {requirement: "Pending" for requirement in PHASE_REQUIREMENTS}


def _receipt_source(receipt_path: Path, source_commit: str) -> dict[str, object]:
    if SOURCE_COMMIT_RE.fullmatch(source_commit) is None:
        raise CompletionError("source commit must be a full lowercase 40-character SHA")
    if receipt_path.is_symlink() or not receipt_path.is_file():
        raise CompletionError("delivery receipt is missing or unsafe")
    try:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise CompletionError("delivery receipt is unreadable or malformed") from error
    source = receipt.get("source") if isinstance(receipt, dict) else None
    actual_commit = source.get("commit") if isinstance(source, dict) else None
    if not isinstance(receipt, dict) or receipt.get("status") != "published" or actual_commit != source_commit:
        raise CompletionError("delivery receipt does not prove the exact requested published source")
    return receipt


def _run_delivery_verifier(root: Path, receipt_path: Path) -> dict[str, object]:
    command = [sys.executable, str(root / "tests/consumers/test_delivery_contract.py"),
               "--mode", "verify", "--receipt", str(receipt_path)]
    try:
        result = subprocess.run(command, cwd=root, capture_output=True, text=True,
                                check=False, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CompletionError("live delivery receipt verification could not complete") from error
    if result.returncode != 0:
        raise CompletionError("live delivery receipt verifier failed")
    try:
        evidence = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise CompletionError("live delivery receipt verifier returned malformed evidence") from error
    if not isinstance(evidence, dict):
        raise CompletionError("live delivery receipt verifier returned malformed evidence")
    return evidence


def _verify_shipping_receipt(root: Path, delivery_receipt: Path | str | None,
                             source_commit: str | None) -> None:
    if delivery_receipt is None or source_commit is None:
        raise CompletionError("shipping requires a delivery receipt and source commit")
    try:
        receipt_argument = Path(delivery_receipt).expanduser()
        if receipt_argument.is_symlink():
            raise CompletionError("delivery receipt is missing or unsafe")
        receipt_path = receipt_argument.resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise CompletionError("delivery receipt is missing or unsafe") from error
    if root != receipt_path and root not in receipt_path.parents:
        raise CompletionError("delivery receipt must be inside the project root")
    receipt = _receipt_source(receipt_path, source_commit)
    release = receipt.get("release")
    manifest = release.get("manifest") if isinstance(release, dict) else None
    # Schema 1 is still a valid historical SDK delivery. Only schema 2 makes
    # the existing verifier require the full player inventory, staged/published
    # real-core consumers and matching anonymous player archive downloads.
    if (not isinstance(manifest, dict)
            or type(manifest.get("schema_version")) is not int
            or manifest["schema_version"] != 2):
        raise CompletionError("Phase 08 shipping requires the current player delivery manifest")
    evidence = _run_delivery_verifier(root, receipt_path)
    if (evidence.get("status") != "pass"
            or evidence.get("source_commit") != source_commit
            or evidence.get("live_status") != "pass"
            or type(evidence.get("manifest_schema_version")) is not int
            or evidence["manifest_schema_version"] != 2
            or type(evidence.get("verified_public_assets")) is not int
            or evidence["verified_public_assets"] < 1):
        raise CompletionError("live evidence does not prove exact-source anonymous published assets")


def reconcile(project_root: Path | str, *, ws: str, stage: str, plan: str,
              allow_missing_summary: bool = False,
              delivery_receipt: Path | str | None = None,
              source_commit: str | None = None) -> dict[str, object]:
    """Reconcile only the six Phase 08 requirement rows and this plan's summary fields."""
    if ws != WORKSTREAM:
        raise CompletionError("workstream must be cpu-bus-diagnostic-sdk-alpha")
    if stage not in {"execute", "shipping"}:
        raise CompletionError("stage must be execute or shipping")
    if stage == "execute" and (delivery_receipt is not None or source_commit is not None):
        raise CompletionError("delivery receipt and source commit are shipping-only")
    root = Path(project_root).resolve(strict=True)
    _root, requirements_path, summary_path, plan_requirements = _target_paths(
        root, plan, summary_required=not allow_missing_summary,
        inspect_summary=stage == "execute")
    shipping_error: CompletionError | None = None
    if stage == "shipping":
        try:
            _verify_shipping_receipt(root, delivery_receipt, source_commit)
        except CompletionError as error:
            shipping_error = error
    with _exclusive_lock(root):
        # Reinspect paths and reread documents after the external verification
        # wait. Another cooperating writer may have updated unrelated rows.
        _root, requirements_path, summary_path, plan_requirements = _target_paths(
            root, plan, summary_required=not allow_missing_summary,
            inspect_summary=stage == "execute")
        original_requirements = _read_text(requirements_path)
        desired = ({"DEL-07": "Pending"} if shipping_error is not None
                   else _requirements_for_stage(stage))
        updated_requirements = _set_requirement_statuses(
            original_requirements, desired)
        changes: dict[Path, str] = {}
        originals = {requirements_path: original_requirements}
        if updated_requirements != original_requirements:
            changes[requirements_path] = updated_requirements
        if stage == "execute":
            if summary_path.exists():
                original_summary = _read_text(summary_path)
                updated_summary = _set_summary_arrays(original_summary, plan, plan_requirements)
                originals[summary_path] = original_summary
                if updated_summary != original_summary:
                    changes[summary_path] = updated_summary
            elif not allow_missing_summary:
                raise CompletionError("real plan summary is missing")
        if changes:
            _replace_files(changes, originals)
        if shipping_error is not None:
            raise shipping_error
        return _check_local(root, ws=ws, stage=stage, plan=plan,
                            allow_missing_summary=allow_missing_summary)


def _check_local(project_root: Path | str, *, ws: str, stage: str, plan: str,
                 allow_missing_summary: bool = False) -> dict[str, object]:
    if ws != WORKSTREAM:
        raise CompletionError("workstream must be cpu-bus-diagnostic-sdk-alpha")
    if stage not in {"execute", "shipping"}:
        raise CompletionError("stage must be execute or shipping")
    root = Path(project_root).resolve(strict=True)
    _root, requirements_path, summary_path, plan_requirements = _target_paths(
        root, plan, summary_required=not allow_missing_summary,
        inspect_summary=stage == "execute")
    statuses = _requirement_statuses(_read_text(requirements_path))
    expected = _requirements_for_stage(stage)
    mismatched = [requirement for requirement in expected
                  if statuses[requirement] != (expected[requirement], expected[requirement])]
    if mismatched:
        raise CompletionError("Phase 08 requirement rows are not reconciled")
    if stage == "execute" and summary_path.exists():
        summary = _read_text(summary_path)
        lines, _covered, completed, end = _summary_arrays(summary)
        declared_plan = _field_value(lines, end, "plan", "summary").strip("\"'")
        if declared_plan != plan[-2:]:
            raise CompletionError("summary identity does not match the requested plan")
        covered, completed = (
            _yaml_array(_field_value(lines, end, "requirements-covered", "summary"),
                        "summary requirements-covered"),
            _yaml_array(_field_value(lines, end, "requirements-completed", "summary"),
                        "summary requirements-completed"),
        )
        if covered != plan_requirements or completed:
            raise CompletionError("summary coverage/completion fields do not match execute policy")
    elif stage == "execute" and not allow_missing_summary:
        raise CompletionError("real plan summary is missing")
    return {"status": "pass", "stage": stage, "plan": plan,
            "requirements-covered": plan_requirements,
            "requirements-completed": []}


def check(project_root: Path | str, *, ws: str, stage: str, plan: str,
          allow_missing_summary: bool = False,
          delivery_receipt: Path | str | None = None,
          source_commit: str | None = None) -> dict[str, object]:
    """Read-only validation of Phase 08 requirement and summary bookkeeping."""
    if ws != WORKSTREAM:
        raise CompletionError("workstream must be cpu-bus-diagnostic-sdk-alpha")
    if stage not in {"execute", "shipping"}:
        raise CompletionError("stage must be execute or shipping")
    if stage == "execute" and (delivery_receipt is not None or source_commit is not None):
        raise CompletionError("delivery receipt and source commit are shipping-only")
    root = Path(project_root).resolve(strict=True)
    _target_paths(root, plan, summary_required=not allow_missing_summary,
                  inspect_summary=stage == "execute")
    if stage == "shipping":
        _verify_shipping_receipt(root, delivery_receipt, source_commit)
    return _check_local(root, ws=ws, stage=stage, plan=plan,
                        allow_missing_summary=allow_missing_summary)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("reconcile", "check"))
    parser.add_argument("--ws", required=True)
    parser.add_argument("--stage", required=True, choices=("execute", "shipping"))
    parser.add_argument("--plan", required=True)
    parser.add_argument("--allow-missing-summary", action="store_true")
    parser.add_argument("--delivery-receipt")
    parser.add_argument("--source-commit")
    parser.add_argument("--project-root", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.stage != "shipping" and (args.delivery_receipt or args.source_commit):
        parser.error("--delivery-receipt and --source-commit are shipping-only")
    root = Path(args.project_root) if args.project_root else DEFAULT_ROOT
    operation = reconcile if args.operation == "reconcile" else check
    try:
        result = operation(
            root, ws=args.ws, stage=args.stage, plan=args.plan,
            allow_missing_summary=args.allow_missing_summary,
            delivery_receipt=args.delivery_receipt, source_commit=args.source_commit,
        )
    except CompletionError as error:
        print(f"phase08 completion guard: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
