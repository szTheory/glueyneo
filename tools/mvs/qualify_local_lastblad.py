#!/usr/bin/env python3
"""Bounded private The Last Blade coverage driver.

`prepare` writes a deterministic input schedule and a path-free plan without
launching any frontend. `record-native-fault` maps one native `mvs_qualify`
receipt into the Phase 14 first-fault ledger, and `record-replay-fault`
re-exports the Neo Bomberman replay-receipt appender. All output is private and
ignored under build/phase14/ and local/qualification/phase14/; receipts and the
ledger carry hashes and counters only, never absolute paths, private media names
or media bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.mvs import replay_route  # noqa: E402
from tools.mvs.qualify_local_boot import safe_native_failure  # noqa: E402
from tools.mvs.qualify_local_neobomberman import (  # noqa: E402
    MAX_ACTIVE_FRAMES,
    parse_first_fault_line,
    record_replay_fault,
)

__all__ = [
    "LastBladeError", "build_route_masks", "prepare", "record_native_fault",
    "record_replay_fault", "parse_first_fault_line", "set_disposition", "main",
]

PHASE14_ROOT = ROOT / "build" / "phase14"
MAX_RECEIPT_BYTES = 4 * 1024 * 1024
MAX_LEDGER_BYTES = 4 * 1024 * 1024
COIN_MASK = 1
START_MASK = 2
COIN_FRAMES = (1, 9)
START_FRAMES = (599, 607)
DISPOSITIONS = frozenset({"fixed", "open", "deferred"})
CLOSING_DISPOSITIONS = frozenset({"fixed", "deferred"})
_ABSOLUTE_PATH = re.compile(
    r"(^/|^[A-Za-z]:[\\/]|^\\\\|/(Users|home|private|tmp|var|etc|opt|Volumes)/)")


class LastBladeError(ValueError):
    """Finite failure token; never include private paths or media bytes."""


def _require(condition: bool, token: str) -> None:
    if not condition:
        raise LastBladeError(token)


def _contains_absolute_path(text: str) -> bool:
    return _ABSOLUTE_PATH.search(text) is not None


def _validate_form(decoded_form: object) -> None:
    _require(isinstance(decoded_form, str) and bool(decoded_form),
             "invalid decoded form")
    _require(not _contains_absolute_path(decoded_form),
             "decoded form must be path-free")


def build_route_masks(active_frames: int) -> list[int]:
    """Return one neutral bootstrap plus the bounded The Last Blade frames.

    The boot/attract/start window holds Coin for frames 1-8 and Start for frames
    599-606 with no movement masks. The discovery receipts require no movement
    input beyond that window, so every other frame stays neutral.
    """
    _require(type(active_frames) is int and 1 <= active_frames <= MAX_ACTIVE_FRAMES,
             "invalid active frame count")
    masks = [0] * (active_frames + 1)

    def fill(bounds: tuple[int, int], mask: int) -> None:
        for index in range(bounds[0], min(bounds[1], len(masks))):
            masks[index] = mask

    fill(COIN_FRAMES, COIN_MASK)
    fill(START_FRAMES, START_MASK)
    return masks


def prepare(bundle_path: Path, active_frames: int, output: Path,
            core_path: Path | None = None) -> dict[str, object]:
    """Write the deterministic schedule and a path-free plan; never launch."""
    _require(type(active_frames) is int and 1 <= active_frames <= MAX_ACTIVE_FRAMES,
             "invalid active frame count")
    output = Path(output).resolve()
    masks = build_route_masks(active_frames)
    schedule_sha256 = replay_route.write_schedule(
        output / "lastblad-schedule.json", masks)
    plan: dict[str, object] = {
        "schema": 1,
        "status": "prepared",
        "launch_authorized": False,
        "active_frames": active_frames,
        "schedule_sha256": schedule_sha256,
        "content_sha256": replay_route._sha256_file(Path(bundle_path)),
    }
    if core_path is not None:
        plan["core_sha256"] = replay_route._sha256_file(Path(core_path))
    (output / "lastblad-plan.json").write_text(
        json.dumps(plan, indent=2, sort_keys=True) + "\n")
    return plan


def _read_bounded_json(path: Path, limit: int, *tokens: str) -> object:
    missing, invalid, bounded = tokens
    try:
        info = Path(path).lstat()
    except OSError as error:
        raise LastBladeError(missing) from error
    _require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= limit, bounded)
    try:
        return json.loads(Path(path).read_bytes())
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise LastBladeError(invalid) from error


def record_native_fault(receipt_path: Path, ledger_path: Path, disposition: str,
                        decoded_form: str, note: str) -> dict[str, object]:
    """Map one native receipt into the Phase 14 first-fault ledger.

    A clean ``active_frames_completed`` receipt with no failure records nothing.
    Every other receipt must carry a valid bounded ``native_failure`` object; it
    is mapped into the shared ledger site schema and appended to ``sites``. The
    ledger is created when absent, unrelated keys are preserved, and the output
    is path-free.
    """
    _require(disposition in DISPOSITIONS, "unknown ledger disposition")
    _validate_form(decoded_form)
    _require(isinstance(note, str) and bool(note), "invalid ledger note")
    _require(not _contains_absolute_path(note), "ledger note must be path-free")

    try:
        info = Path(receipt_path).lstat()
    except OSError as error:
        raise LastBladeError("native receipt is missing") from error
    _require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= MAX_RECEIPT_BYTES,
             "native receipt is not a bounded regular file")
    receipt_bytes = Path(receipt_path).read_bytes()
    try:
        receipt = json.loads(receipt_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise LastBladeError("invalid native receipt JSON") from error
    _require(isinstance(receipt, dict), "invalid native receipt schema")

    failure = receipt.get("native_failure")
    first_event = receipt.get("first_unsupported_event")
    if (receipt.get("status") == "active_frames_completed" and
            not failure and not first_event):
        return {"recorded": False}

    validated = safe_native_failure(failure)
    _require(validated is not None, "invalid native failure schema")
    active_frames = receipt.get("active_frames_completed")
    _require(type(active_frames) is int and
             0 <= active_frames <= MAX_ACTIVE_FRAMES,
             "invalid active frame count")

    site: dict[str, object] = {
        "component": validated["component"],
        "stage": validated["stage"],
        "reason": validated["reason"],
        "pc": validated["pc"] if validated["pc_valid"] else None,
        "opcode": validated["opcode"] if validated["opcode_valid"] else None,
        "active_frames": active_frames,
        "status": validated["underlying_status"],
        "decoded_form": decoded_form,
        "observed": True,
        "fixed_here": disposition == "fixed",
        "disposition": disposition,
        "source": "native",
        "receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest(),
    }
    if disposition == "fixed":
        site["fix"] = note
    else:
        site["deferred_reason"] = note

    ledger: dict[str, object] = {"sites": []}
    ledger_path = Path(ledger_path)
    if ledger_path.exists():
        existing = _read_bounded_json(
            ledger_path, MAX_LEDGER_BYTES, "first-fault ledger is missing",
            "invalid first-fault ledger JSON",
            "first-fault ledger is not a bounded regular file")
        _require(isinstance(existing, dict), "invalid first-fault ledger schema")
        sites = existing.get("sites", [])
        _require(isinstance(sites, list), "invalid first-fault ledger sites")
        ledger = existing
        ledger["sites"] = sites
    sites = ledger["sites"]
    _require(isinstance(sites, list), "invalid first-fault ledger sites")
    if any(isinstance(recorded, dict) and
           recorded.get("pc") == site["pc"] and
           recorded.get("opcode") == site["opcode"] and
           recorded.get("receipt_sha256") == site["receipt_sha256"]
           for recorded in sites):
        # Retrying the same receipt must be a no-op: an unconditional append
        # would make the site selector ambiguous and brick set-disposition.
        return {"recorded": False, "duplicate": True}
    sites.append(site)
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n")
    return {"recorded": True, "site": site}


def set_disposition(ledger_path: Path, disposition: str, note: str, *,
                    pc: int | None = None, opcode: int | None = None,
                    component: str | None = None, stage: str | None = None,
                    reason: str | None = None,
                    active_frames: int | None = None,
                    decoded_form: str | None = None) -> dict[str, object]:
    """Close exactly one existing ledger site without hand-editing the JSON.

    A CPU site is selected by ``pc`` and ``opcode``; a board site by
    ``component``/``stage``/``reason``/``active_frames``. The update sets
    ``disposition``, the boolean ``fixed_here`` and either ``fix`` (fixed) or
    ``deferred_reason`` (deferred), removing the other key. A missing or
    ambiguous match, an already-closed site, an unknown closing disposition and
    an absolute path in the note or decoded form all fail closed. The ledger
    keeps unrelated keys and stays path-free.
    """
    _require(disposition in CLOSING_DISPOSITIONS, "unknown closing disposition")
    _require(isinstance(note, str) and bool(note), "invalid ledger note")
    _require(not _contains_absolute_path(note), "ledger note must be path-free")
    if decoded_form is not None:
        _validate_form(decoded_form)

    ledger = _read_bounded_json(
        Path(ledger_path), MAX_LEDGER_BYTES, "first-fault ledger is missing",
        "invalid first-fault ledger JSON",
        "first-fault ledger is not a bounded regular file")
    _require(isinstance(ledger, dict), "invalid first-fault ledger schema")
    sites = ledger.get("sites", [])
    _require(isinstance(sites, list), "invalid first-fault ledger sites")

    if pc is not None or opcode is not None:
        _require(pc is not None and opcode is not None, "incomplete site selector")
        _require(type(pc) is int and type(opcode) is int, "invalid site selector")
        matches = [site for site in sites
                   if isinstance(site, dict) and site.get("pc") == pc and
                   site.get("opcode") == opcode]
    else:
        _require(component is not None and stage is not None and
                 reason is not None and active_frames is not None,
                 "incomplete board site selector")
        _require(type(active_frames) is int, "invalid board site selector")
        matches = [site for site in sites
                   if isinstance(site, dict) and
                   site.get("component") == component and
                   site.get("stage") == stage and
                   site.get("reason") == reason and
                   site.get("active_frames") == active_frames]
    _require(bool(matches), "ledger site is missing")
    _require(len(matches) == 1, "ledger site is ambiguous")

    site = matches[0]
    # Replay-sourced sites historically carried no disposition key; a missing
    # key is still open, while an explicit closed disposition stays closed.
    _require(site.get("disposition", "open") == "open",
             "ledger site is already closed")
    site["disposition"] = disposition
    site["fixed_here"] = disposition == "fixed"
    if disposition == "fixed":
        site["fix"] = note
        site.pop("deferred_reason", None)
    else:
        site["deferred_reason"] = note
        site.pop("fix", None)
    if decoded_form is not None:
        site["decoded_form"] = decoded_form

    ledger_path = Path(ledger_path)
    ledger_path.write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n")
    return site


def _prepare_command(args) -> int:
    plan = prepare(args.bundle, args.active_frames, args.output, args.core)
    print(json.dumps({
        "status": plan["status"],
        "launch_authorized": plan["launch_authorized"],
        "active_frames": plan["active_frames"],
        "schedule_sha256": plan["schedule_sha256"],
    }, sort_keys=True))
    return 0


def _record_native_command(args) -> int:
    result = record_native_fault(
        args.receipt, args.ledger, args.disposition, args.decoded_form,
        args.note)
    if result.get("recorded") is not True:
        print(json.dumps({"status": "no-op", "recorded": False}, sort_keys=True))
        return 0
    site = result["site"]
    print(json.dumps({
        "status": "recorded",
        "component": site["component"],
        "stage": site["stage"],
        "reason": site["reason"],
        "pc": site["pc"],
        "opcode": site["opcode"],
        "active_frames": site["active_frames"],
        "disposition": site["disposition"],
        "fixed_here": site["fixed_here"],
        "receipt_sha256": site["receipt_sha256"],
    }, sort_keys=True))
    return 0


def _set_disposition_command(args) -> int:
    site = set_disposition(
        args.ledger, args.disposition, args.note, pc=args.pc,
        opcode=args.opcode, component=args.component, stage=args.stage,
        reason=args.reason, active_frames=args.active_frames,
        decoded_form=args.decoded_form)
    print(json.dumps({
        "status": "updated",
        "pc": site.get("pc"),
        "opcode": site.get("opcode"),
        "component": site.get("component"),
        "stage": site.get("stage"),
        "reason": site.get("reason"),
        "active_frames": site.get("active_frames"),
        "disposition": site["disposition"],
        "fixed_here": site["fixed_here"],
        "decoded_form": site.get("decoded_form"),
    }, sort_keys=True))
    return 0


def _record_replay_command(args) -> int:
    site = record_replay_fault(args.replay, args.ledger)
    print(json.dumps({
        "status": "recorded",
        "component": site["component"],
        "stage": site["stage"],
        "reason": site["reason"],
        "pc": site["pc"],
        "opcode": site["opcode"],
        "active_frames": site["active_frames"],
        "fault_line_sha256": site["fault_line_sha256"],
    }, sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    prepare_command = commands.add_parser(
        "prepare", help="write the schedule and a path-free plan; never launch")
    prepare_command.add_argument("--bundle", type=Path, required=True)
    prepare_command.add_argument("--active-frames", type=int, required=True)
    prepare_command.add_argument("--output", type=Path, required=True)
    prepare_command.add_argument("--core", type=Path, default=None)
    prepare_command.set_defaults(func=_prepare_command)

    native_command = commands.add_parser(
        "record-native-fault",
        help="append one native mvs_qualify receipt to the ledger")
    native_command.add_argument("--receipt", type=Path, required=True)
    native_command.add_argument("--ledger", type=Path, required=True)
    native_command.add_argument("--disposition", required=True)
    native_command.add_argument("--decoded-form", required=True)
    native_command.add_argument("--note", required=True)
    native_command.set_defaults(func=_record_native_command)

    replay_command = commands.add_parser(
        "record-replay-fault",
        help="append a replay receipt's first fault to the ledger")
    replay_command.add_argument("--replay", type=Path, required=True)
    replay_command.add_argument("--ledger", type=Path, required=True)
    replay_command.set_defaults(func=_record_replay_command)

    set_command = commands.add_parser(
        "set-disposition",
        help="close exactly one existing ledger site")
    set_command.add_argument("--ledger", type=Path, required=True)
    set_command.add_argument("--disposition", required=True)
    set_command.add_argument("--note", required=True)
    set_command.add_argument("--pc", type=int, default=None)
    set_command.add_argument("--opcode", type=int, default=None)
    set_command.add_argument("--component", default=None)
    set_command.add_argument("--stage", default=None)
    set_command.add_argument("--reason", default=None)
    set_command.add_argument("--active-frames", type=int, default=None)
    set_command.add_argument("--decoded-form", default=None)
    set_command.set_defaults(func=_set_disposition_command)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except LastBladeError as error:
        print(f"LASTBLADE {{\"outcome\":\"fail\",\"error\":{json.dumps(str(error)[:256])}}}",
              file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        # Host OSError text can embed absolute paths; expose only the class.
        print(f"LASTBLADE {{\"outcome\":\"fail\",\"error\":{json.dumps(type(error).__name__)}}}",
              file=sys.stderr)
        return 1
    except Exception as error:  # noqa: BLE001 - receipts must stay path-free
        # Unexpected exceptions can embed absolute repository or media paths;
        # expose only the class.
        print(f"LASTBLADE {{\"outcome\":\"fail\",\"error\":{json.dumps(type(error).__name__)}}}",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
