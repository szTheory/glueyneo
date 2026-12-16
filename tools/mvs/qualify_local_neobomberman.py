#!/usr/bin/env python3
"""Bounded private Neo Bomberman actual-route driver.

`prepare` writes a deterministic input schedule and a path-free plan without
launching any frontend. `run` refuses unless the host session is unlocked, the
user has recorded a fresh readiness flag, and no RetroArch instance is running.
All output is private and ignored under build/phase13/ and
local/qualification/phase13/; receipts carry hashes and counters only, never
absolute paths, private media names or media bytes.
"""

from __future__ import annotations

import argparse
import ctypes
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.mvs import replay_route  # noqa: E402

PHASE13_ROOT = ROOT / "build" / "phase13"
DEFAULT_READINESS = PHASE13_ROOT / "host-readiness.json"
OBSERVATION_CORE = (
    ROOT / "build" / "local-frontend-observations-release" / "glueyneo_libretro.dylib")
RETROARCH_BUNDLE = Path("/Applications/RetroArch.app")
APPLICATION_SERVICES = (
    "/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices")
CORE_FOUNDATION = (
    "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")

MAX_ACTIVE_FRAMES = 3600
MAX_MANIFEST_BYTES = 16 * 1024
MAX_READINESS_BYTES = 16 * 1024
MAX_BUNDLE_BYTES = 96 * 1024 * 1024
MAX_CORE_BYTES = 64 * 1024 * 1024
MAX_SCHEDULE_BYTES = 2 * 1024 * 1024
READINESS_MAX_AGE_SECONDS = 600
CAPTURE_WIDTH = 320
CAPTURE_HEIGHT = 224

COIN_MASK = 1
START_MASK = 2
RIGHT_BOMB_MASK = 0x60
LEFT_BOMB_MASK = 0x50
MOVEMENT_MIN_DIFFERING_BYTES = 64
MOVEMENT_MIN_DIFFERING_PERCENT = 1
MOVEMENT_PLAYFIELD_TOP = 24
MOVEMENT_PLAYFIELD_BOTTOM = 208

MANIFEST_KEYS = frozenset({
    "schema", "content_route", "bundle", "core", "retroarch", "schedule",
    "active_frames", "capture_frames", "sound_window",
})

# The core's ``log_mvs_first_failure`` emits one bounded row per loaded instance:
#   glueyneo: MVS first fault: valid=.. component=.. stage=.. reason=..
#   site=.. cause=.. status=.. pc_valid=.. pc=%08x opcode_valid=.. opcode=%04x
#   bus_valid=.. bus_operation=.. bus_width=.. bus_address=%08x
# Only the marker and the fields needed for the Phase 14 ledger are parsed here;
# the numeric codes map to the same tokens ``native_failure`` uses.
FIRST_FAULT_MARKER = "MVS first fault:"
FIRST_FAULT_FIELDS = (
    "valid", "component", "stage", "reason", "pc_valid", "pc",
    "opcode_valid", "opcode",
)
FAILURE_COMPONENT_NAMES = {
    1: "main_cpu", 2: "sound_cpu", 3: "board", 4: "internal"}
FAILURE_STAGE_NAMES = {
    1: "observe", 2: "irq_update", 3: "execute", 4: "bus_access",
    5: "sound_catchup", 6: "watchdog_reset", 7: "timing_accounting"}
FAILURE_REASON_NAMES = {
    1: "internal_failure", 2: "bus_failure", 3: "cycle_limit",
    4: "invalid_state", 5: "clock_overflow", 6: "accounting_mismatch"}
MAX_FAULT_LINE_BYTES = 1024
MAX_REPLAY_RECEIPT_BYTES = 4 * 1024 * 1024
MAX_LEDGER_BYTES = 4 * 1024 * 1024
_FIRST_FAULT_FIELD = re.compile(r"([a-z_]+)=(\S+)")


class NeoBombermanError(ValueError):
    """Finite failure token; never include private paths or media bytes."""


def _require(condition: bool, token: str) -> None:
    if not condition:
        raise NeoBombermanError(token)


def _decimal_field(fields: dict[str, str], name: str) -> int:
    value = fields[name]
    _require(re.fullmatch(r"[0-9]{1,10}", value) is not None,
             "invalid first fault field")
    return int(value)


def _hex_field(fields: dict[str, str], name: str, maximum: int) -> int:
    value = fields[name]
    _require(re.fullmatch(r"[0-9a-fA-F]{1,8}", value) is not None,
             "invalid first fault field")
    parsed = int(value, 16)
    _require(0 <= parsed <= maximum, "invalid first fault field")
    return parsed


def parse_first_fault_line(line: object, active_frames: int) -> dict[str, object]:
    """Parse one bounded ``MVS first fault:`` row into a ledger site.

    Tolerates a frontend log prefix before the marker and rejects a line that
    is missing the marker, a required field, a valid flag or a known code.
    ``pc``/``opcode`` are integers only when their valid flags are set.
    """
    _require(type(active_frames) is int and
             0 <= active_frames <= MAX_ACTIVE_FRAMES,
             "invalid active frame count")
    _require(isinstance(line, str), "invalid first fault line")
    try:
        line_bytes = len(line.encode())
    except UnicodeEncodeError as error:
        raise NeoBombermanError("invalid first fault line") from error
    _require(0 < line_bytes <= MAX_FAULT_LINE_BYTES, "invalid first fault line")
    marker = line.find(FIRST_FAULT_MARKER)
    _require(marker >= 0, "missing first fault marker")
    tail = line[marker + len(FIRST_FAULT_MARKER):]
    fields: dict[str, str] = {}
    for match in _FIRST_FAULT_FIELD.finditer(tail):
        fields[match.group(1)] = match.group(2)
    _require(all(name in fields for name in FIRST_FAULT_FIELDS),
             "missing first fault field")
    _require(_decimal_field(fields, "valid") == 1, "first fault is not valid")
    component_code = _decimal_field(fields, "component")
    stage_code = _decimal_field(fields, "stage")
    reason_code = _decimal_field(fields, "reason")
    _require(component_code in FAILURE_COMPONENT_NAMES, "unknown first fault component")
    _require(stage_code in FAILURE_STAGE_NAMES, "unknown first fault stage")
    _require(reason_code in FAILURE_REASON_NAMES, "unknown first fault reason")
    pc_valid = _decimal_field(fields, "pc_valid")
    opcode_valid = _decimal_field(fields, "opcode_valid")
    _require(pc_valid in (0, 1) and opcode_valid in (0, 1),
             "invalid first fault flag")
    pc = _hex_field(fields, "pc", 0xFFFFFFFF)
    opcode = _hex_field(fields, "opcode", 0xFFFF)
    return {
        "component": FAILURE_COMPONENT_NAMES[component_code],
        "stage": FAILURE_STAGE_NAMES[stage_code],
        "reason": FAILURE_REASON_NAMES[reason_code],
        "pc": pc if pc_valid == 1 else None,
        "opcode": opcode if opcode_valid == 1 else None,
        "active_frames": active_frames,
    }


def _load_smoke():
    module_path = ROOT / "tests" / "libretro" / "retroarch_smoke.py"
    spec = importlib.util.spec_from_file_location(
        "glueyneo_retroarch_smoke", module_path)
    if spec is None or spec.loader is None:
        raise NeoBombermanError("frontend smoke module is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_route_masks(active_frames: int) -> list[int]:
    """Return one neutral bootstrap plus the deterministic active frames."""
    _require(type(active_frames) is int and 1 <= active_frames <= MAX_ACTIVE_FRAMES,
             "invalid active frame count")
    masks = [0] * (active_frames + 1)

    def fill(first: int, stop: int, mask: int) -> None:
        for index in range(first, min(stop, len(masks))):
            masks[index] = mask

    fill(1, 9, COIN_MASK)
    fill(599, 607, START_MASK)
    fill(900, 940, RIGHT_BOMB_MASK)
    fill(1150, 1190, LEFT_BOMB_MASK)
    fill(1400, 1440, RIGHT_BOMB_MASK)
    # The attract loop, mode select and story intro consume the early windows;
    # the A press skips the story intro and the later windows land on the
    # controllable playfield.
    fill(2000, 2008, 0x40)
    fill(2400, 2440, RIGHT_BOMB_MASK)
    fill(2700, 2740, LEFT_BOMB_MASK)
    fill(3000, 3040, RIGHT_BOMB_MASK)
    return masks


def route_events(masks: list[int]) -> list[tuple[int, int]]:
    """Return the movement transitions the active-scene startup contract replays.

    Coin and Start are driven by the process-local startup contract itself, so
    they are excluded here; the remaining transitions are the prepared
    movement/bomb windows expressed as origin-relative target frames. A
    transition needs a post-target sample inside the frozen horizon, so the
    horizon frame itself (``len(masks) - 1``) is never emitted.
    """
    _require(isinstance(masks, list) and bool(masks), "invalid route masks")
    events: list[tuple[int, int]] = []
    previous = 0
    for frame in range(1, len(masks) - 1):
        mask = masks[frame]
        if mask in (COIN_MASK, START_MASK) or mask == previous:
            continue
        events.append((frame, mask))
        previous = mask
    return events


def _resolve_candidate(value: object, root: Path, *, allow_missing: bool) -> Path:
    _require(isinstance(value, str) and value, "invalid manifest path")
    raw = Path(value)
    candidate = raw if raw.is_absolute() else root / raw
    if candidate.is_symlink():
        raise NeoBombermanError("manifest path is a symlink")
    if allow_missing and not candidate.exists():
        resolved = candidate.resolve(strict=False)
        _require(resolved.is_relative_to(root), "manifest path is outside its root")
        return resolved
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as error:
        raise NeoBombermanError("manifest path is missing") from error
    _require(resolved.is_relative_to(root), "manifest path is outside its root")
    return resolved


def _confined_file(value: object, root: Path, limit: int, *,
                   allow_missing: bool = False) -> Path:
    resolved = _resolve_candidate(value, root, allow_missing=allow_missing)
    if allow_missing and not resolved.exists():
        return resolved
    try:
        info = resolved.lstat()
    except OSError as error:
        raise NeoBombermanError("manifest file is missing") from error
    _require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= limit,
             "manifest file is not a bounded regular file")
    return resolved


def load_manifest(path: Path, *, require_schedule: bool = False) -> dict[str, object]:
    """Load and fail closed on the private route manifest."""
    try:
        info = Path(path).lstat()
    except OSError as error:
        raise NeoBombermanError("manifest file is missing") from error
    _require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= MAX_MANIFEST_BYTES,
             "manifest file is not a bounded regular file")
    try:
        document = json.loads(Path(path).read_bytes())
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise NeoBombermanError("invalid manifest JSON") from error
    _require(isinstance(document, dict) and set(document) == MANIFEST_KEYS,
             "invalid manifest schema")
    _require(type(document.get("schema")) is int and document.get("schema") == 1,
             "invalid manifest version")
    _require(document.get("content_route") == "gnmv",
             "unsupported manifest content route")
    active_frames = document.get("active_frames")
    _require(type(active_frames) is int and 1 <= active_frames <= MAX_ACTIVE_FRAMES,
             "invalid active frame count")
    capture_frames = document.get("capture_frames")
    _require(isinstance(capture_frames, list) and 3 <= len(capture_frames) <= 6 and
             all(type(frame) is int and 0 <= frame <= active_frames
                 for frame in capture_frames) and
             capture_frames == sorted(set(capture_frames)),
             "invalid capture frames")
    sound_window = document.get("sound_window")
    _require(isinstance(sound_window, list) and len(sound_window) == 2 and
             all(type(edge) is int and 0 <= edge <= active_frames
                 for edge in sound_window) and
             sound_window[0] < sound_window[1],
             "invalid sound window")
    retroarch = _resolve_candidate(document.get("retroarch"), RETROARCH_BUNDLE,
                                   allow_missing=False)
    bundle = _confined_file(document.get("bundle"), ROOT, MAX_BUNDLE_BYTES)
    core = _confined_file(document.get("core"), ROOT, MAX_CORE_BYTES)
    schedule = _confined_file(document.get("schedule"), ROOT, MAX_SCHEDULE_BYTES,
                              allow_missing=not require_schedule)
    _require(retroarch.is_dir(), "pinned frontend bundle is missing")
    _require(retroarch == RETROARCH_BUNDLE,
             "manifest frontend is not the pinned RetroArch bundle")
    _require(not require_schedule or schedule.is_file(),
             "manifest schedule is missing")
    return {
        "schema": 1,
        "content_route": "gnmv",
        "bundle": bundle,
        "core": core,
        "retroarch": retroarch,
        "schedule": schedule,
        "active_frames": active_frames,
        "capture_frames": list(capture_frames),
        "sound_window": list(sound_window),
    }


def _parse_utc(value: object) -> dt.datetime:
    _require(isinstance(value, str) and value, "invalid readiness timestamp")
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = dt.datetime.fromisoformat(text)
    except ValueError as error:
        raise NeoBombermanError("invalid readiness timestamp") from error
    _require(parsed.tzinfo is not None and
             parsed.utcoffset() == dt.timedelta(0),
             "readiness timestamp is not UTC")
    return parsed


def _load_readiness(path: Path, *, now: dt.datetime | None = None) -> dict[str, object]:
    try:
        info = Path(path).lstat()
    except OSError as error:
        raise NeoBombermanError("host readiness file is missing") from error
    _require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= MAX_READINESS_BYTES,
             "host readiness file is not a bounded regular file")
    try:
        document = json.loads(Path(path).read_bytes())
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise NeoBombermanError("invalid host readiness JSON") from error
    _require(isinstance(document, dict), "invalid host readiness schema")
    _require(document.get("unlocked") is True and document.get("available") is True and
             document.get("confirmed_by_user") is True,
             "host readiness is not confirmed")
    recorded = _parse_utc(document.get("recorded_at"))
    current = now if now is not None else dt.datetime.now(dt.timezone.utc)
    age = (current - recorded).total_seconds()
    _require(0 <= age <= READINESS_MAX_AGE_SECONDS,
             "host readiness is stale")
    return document


def _session_screen_locked() -> bool | None:
    """Read CGSessionCopyCurrentDictionary without printing host details."""
    try:
        app_services = ctypes.CDLL(APPLICATION_SERVICES)
        core_foundation = ctypes.CDLL(CORE_FOUNDATION)
    except OSError:
        return None
    app_services.CGSessionCopyCurrentDictionary.restype = ctypes.c_void_p
    app_services.CGSessionCopyCurrentDictionary.argtypes = []
    core_foundation.CFStringCreateWithCString.restype = ctypes.c_void_p
    core_foundation.CFStringCreateWithCString.argtypes = [
        ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
    core_foundation.CFDictionaryGetValue.restype = ctypes.c_void_p
    core_foundation.CFDictionaryGetValue.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    core_foundation.CFBooleanGetValue.restype = ctypes.c_bool
    core_foundation.CFBooleanGetValue.argtypes = [ctypes.c_void_p]
    core_foundation.CFGetTypeID.restype = ctypes.c_ulong
    core_foundation.CFGetTypeID.argtypes = [ctypes.c_void_p]
    core_foundation.CFBooleanGetTypeID.restype = ctypes.c_ulong
    core_foundation.CFBooleanGetTypeID.argtypes = []
    core_foundation.CFRelease.restype = None
    core_foundation.CFRelease.argtypes = [ctypes.c_void_p]

    session = app_services.CGSessionCopyCurrentDictionary()
    if not session:
        return None
    keys: list[int] = []
    try:
        def make_key(name: str) -> int:
            key = core_foundation.CFStringCreateWithCString(
                None, name.encode(), 0x08000100)  # kCFStringEncodingUTF8
            if not key:
                raise NeoBombermanError("session key unavailable")
            keys.append(key)
            return key

        on_console_key = make_key("kCGSSessionOnConsoleKey")
        locked_key = make_key("CGSSessionScreenIsLocked")
        on_console = core_foundation.CFDictionaryGetValue(session, on_console_key)
        if (not on_console or
                core_foundation.CFGetTypeID(on_console) !=
                core_foundation.CFBooleanGetTypeID() or
                not core_foundation.CFBooleanGetValue(on_console)):
            return None
        locked = core_foundation.CFDictionaryGetValue(session, locked_key)
        if not locked:
            return False
        if (core_foundation.CFGetTypeID(locked) !=
                core_foundation.CFBooleanGetTypeID()):
            return None
        return bool(core_foundation.CFBooleanGetValue(locked))
    finally:
        for key in keys:
            core_foundation.CFRelease(key)
        core_foundation.CFRelease(session)


def _schedule_digest(masks: list[int]) -> str:
    return replay_route._sha256_bytes(json.dumps(
        {"schema": 1, "masks": masks}, separators=(",", ":")).encode())


def _verify_schedule(path: Path, masks: list[int]) -> None:
    """Require the prepared schedule file to carry the expected route masks.

    The path was bounded during ``load_manifest``; re-check at read time so a
    swap between validation and this read cannot bypass the size limit.
    """
    try:
        info = Path(path).lstat()
    except OSError as error:
        raise NeoBombermanError("manifest schedule is missing") from error
    _require(stat.S_ISREG(info.st_mode) and
             0 < info.st_size <= MAX_SCHEDULE_BYTES,
             "manifest schedule is not a bounded regular file")
    try:
        data = Path(path).read_bytes()
    except OSError as error:
        raise NeoBombermanError("manifest schedule is missing") from error
    try:
        document = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise NeoBombermanError("invalid manifest schedule JSON") from error
    _require(isinstance(document, dict) and
             type(document.get("schema")) is int and
             document == {"schema": 1, "masks": masks},
             "manifest schedule does not match the route masks")


def prepare(manifest_path: Path, output: Path) -> dict[str, object]:
    """Write the deterministic schedule and a path-free plan; never launch."""
    manifest = load_manifest(manifest_path)
    output = Path(output).resolve()
    masks = build_route_masks(manifest["active_frames"])
    schedule_sha256 = replay_route.write_schedule(
        output / "neobombe-schedule.json", masks)
    plan = {
        "schema": 1,
        "status": "prepared",
        "launch_authorized": False,
        "content_route": manifest["content_route"],
        "active_frames": manifest["active_frames"],
        "capture_frames": manifest["capture_frames"],
        "sound_window": manifest["sound_window"],
        "schedule_sha256": schedule_sha256,
        "core_sha256": replay_route._sha256_file(manifest["core"]),
        "content_sha256": replay_route._sha256_file(manifest["bundle"]),
        "requires_ready_flag": True,
        "requires_unlocked_session": True,
        "readiness_path": "build/phase13/host-readiness.json",
    }
    (output / "neobombe-plan.json").write_text(
        json.dumps(plan, indent=2, sort_keys=True) + "\n")
    return plan


def _read_bounded_json(path: Path, limit: int, *tokens: str) -> object:
    missing, invalid, bounded = tokens
    try:
        info = Path(path).lstat()
    except OSError as error:
        raise NeoBombermanError(missing) from error
    _require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= limit, bounded)
    try:
        return json.loads(Path(path).read_bytes())
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise NeoBombermanError(invalid) from error


def record_replay_fault(replay_path: Path, ledger_path: Path) -> dict[str, object]:
    """Append the receipt's first fault to the Phase 14 ledger.

    The replay receipt must be a ``fault`` stop with a non-empty ``fault_line``.
    The appended site carries the parsed component/stage/reason/pc/opcode/
    active_frames plus a ``replay`` source and the fault-line digest. The
    ledger is created when absent and never contains paths or media bytes.
    """
    receipt = _read_bounded_json(
        replay_path, MAX_REPLAY_RECEIPT_BYTES, "replay receipt is missing",
        "invalid replay receipt JSON", "replay receipt is not a bounded regular file")
    _require(isinstance(receipt, dict), "invalid replay receipt schema")
    _require(receipt.get("stop_reason") == "fault", "replay receipt is not a fault")
    fault_line = receipt.get("fault_line")
    _require(isinstance(fault_line, str) and bool(fault_line.strip()),
             "replay receipt has no fault line")
    frames = receipt.get("frames_executed")
    _require(type(frames) is int and 0 <= frames <= MAX_ACTIVE_FRAMES,
             "invalid replay frame count")
    site = parse_first_fault_line(fault_line, frames)
    site["source"] = "replay"
    site["fault_line_sha256"] = hashlib.sha256(fault_line.encode()).hexdigest()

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
    ledger["sites"].append(site)
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n")
    return site


def _capture_pixels(
        smoke, captures: list[dict[str, object]]
) -> dict[int, tuple[int, int, int, bytes]]:
    pixels: dict[int, tuple[int, int, int, bytes]] = {}
    for row in captures:
        path = Path(row["path"])
        image = smoke.decode_png(path)
        _require(image[:2] == (CAPTURE_WIDTH, CAPTURE_HEIGHT),
                 "capture is not the expected frame size")
        _require(image[2] in (3, 4) and
                 len(image[3]) == CAPTURE_WIDTH * CAPTURE_HEIGHT * image[2],
                 "capture is not a valid pixel buffer")
        pixels[row["target_frame"]] = image
    return pixels


def _movement_changed(pixels: dict[int, tuple[int, int, int, bytes]],
                      capture_frames: list[int]) -> bool:
    in_game = [frame for frame in capture_frames if frame in pixels]
    if len(in_game) < 2:
        return False
    first_image = pixels[in_game[-2]]
    last_image = pixels[in_game[-1]]
    if first_image[:3] != last_image[:3]:
        return False
    width, height, channels, first = first_image
    last = last_image[3]
    stride = width * channels
    start = min(height, MOVEMENT_PLAYFIELD_TOP) * stride
    stop = min(height, MOVEMENT_PLAYFIELD_BOTTOM) * stride
    if len(first) != len(last) or stop <= start:
        return False
    region = stop - start
    differing = sum(1 for left, right in zip(first[start:stop], last[start:stop])
                    if left != right)
    # For the enforced 320x224 capture the percentage floor is at least 1,766
    # bytes, so the 64-byte minimum never wins; it only binds if
    # CAPTURE_WIDTH or CAPTURE_HEIGHT shrink below that enforced size.
    threshold = max(MOVEMENT_MIN_DIFFERING_BYTES,
                    region * MOVEMENT_MIN_DIFFERING_PERCENT // 100)
    return differing >= threshold


def _chip_window_totals(smoke, log_path: Path, sound_window: list[int],
                        origin: int) -> tuple[bool, dict[str, int], int]:
    """Aggregate the per-frame chip deltas across the in-game sound window.

    The retained rows carry per-frame deltas, not cumulative counters, so the
    window's activity is the sum of its rows. The manifest window is expressed
    in active-frame offsets from the observed neutral origin.
    """
    rows = smoke.parse_frontend_audio_frames(log_path)
    first = origin + sound_window[0]
    last = origin + sound_window[1]
    window = [row for row in rows if first <= row["sequence"] <= last]
    names = ("chip_clocks", "fm_key_on_writes", "ssg_register_writes",
             "adpcm_a_register_writes", "native_nonzero_frames")
    totals = {name: sum(row["chip"][name] for row in window) for name in names}
    advanced = (len(window) >= 2 and totals["chip_clocks"] > 0 and
                any(totals[name] > 0 for name in
                    ("fm_key_on_writes", "ssg_register_writes",
                     "adpcm_a_register_writes")) and
                totals["native_nonzero_frames"] > 0)
    return advanced, totals, len(window)


def _build_receipt(smoke, manifest: dict[str, object], actual: dict[str, object],
                   masks: list[int]) -> dict[str, object]:
    captures = actual.get("captures")
    _require(isinstance(captures, list), "actual run has no captures")
    pixels = _capture_pixels(smoke, captures)
    hashes = [row["sha256"] for row in captures]
    video = {
        "attract_non_black": any(
            not smoke.capture_is_black(image)
            for image in pixels.values()),
        "distinct_captures": len(set(hashes)),
        "movement_changed": _movement_changed(
            pixels, manifest["capture_frames"]),
    }
    audio_evidence = actual.get("audio_evidence")
    _require(isinstance(audio_evidence, dict), "actual run has no audio evidence")
    origin = actual.get("active_origin_sample_sequence")
    _require(type(origin) is int and origin >= 1, "actual run has no origin sample")
    chip_log = Path(actual["configuration_work_directory"]).parent / "captures" / \
        "frontend-process-private.log"
    chip_advanced, chip_totals, chip_rows = _chip_window_totals(
        smoke, chip_log, manifest["sound_window"], origin)
    audio = {
        "evidence_valid": smoke.frontend_audio_evidence_is_valid(
            audio_evidence.get("capture"), audio_evidence.get("route"),
            expected_control="normal", delivery=audio_evidence.get("delivery")),
        "chip_counters_advanced": chip_advanced,
        "sound_window_origin_sample_sequence": origin,
        "sound_window_rows": chip_rows,
        "sound_window_totals": chip_totals,
    }
    owned_process_reaped = actual.get("frontend_exit_code") == 0
    owned_set_empty = smoke.running_retroarch_pids() == set()
    passed = (video["attract_non_black"] and video["distinct_captures"] >= 3 and
              video["movement_changed"] and audio["evidence_valid"] and
              audio["chip_counters_advanced"] and owned_process_reaped and
              owned_set_empty)
    return {
        "schema": 1,
        "status": "pass" if passed else "incomplete",
        "content_route": manifest["content_route"],
        "active_frames": manifest["active_frames"],
        "capture_frames": manifest["capture_frames"],
        "sound_window": manifest["sound_window"],
        "start_observed": type(actual.get("active_origin_video_sequence")) is int,
        "active_origin_video_sequence": actual.get("active_origin_video_sequence"),
        "active_origin_sample_sequence": origin,
        "video": video,
        "audio": audio,
        "owned_process_reaped": owned_process_reaped,
        "owned_set_empty": owned_set_empty,
        "schedule_sha256": _schedule_digest(masks),
        "core_sha256": replay_route._sha256_file(manifest["core"]),
        "content_sha256": replay_route._sha256_file(manifest["bundle"]),
    }


def run(manifest_path: Path, output: Path, *, ready: bool) -> dict[str, object]:
    """Launch only after an explicit --ready and a fresh unlocked host check."""
    _require(ready, "explicit --ready is required before any launch")
    manifest = load_manifest(manifest_path, require_schedule=True)
    _load_readiness(DEFAULT_READINESS)
    _require(_session_screen_locked() is False,
             "host session is locked or unavailable")
    smoke = _load_smoke()
    masks = build_route_masks(manifest["active_frames"])
    _verify_schedule(manifest["schedule"], masks)
    output = Path(output).resolve()
    actual_root = output / "neobombe-actual"
    capture_dir = actual_root / "captures"
    namespace = argparse.Namespace(
        retroarch=manifest["retroarch"], core=manifest["core"],
        content=manifest["bundle"], timeout=120, capture_dir=capture_dir,
        child_pid_file=None,
        configuration_work_directory=(actual_root / "work").resolve(),
        content_route="gnmv", system_bios=None,
        comparison_bundle=manifest["bundle"], process_local_input=True,
        activate_owned_pid=False)
    # The process-local startup contract drives Coin/Start and freezes the
    # neutral origin; the prepared movement/bomb windows are replayed from it.
    try:
        smoke.refuse_stacked_launch()
        actual = smoke.run_mvs_active_scene(
            namespace,
            {"events": route_events(masks),
             "capture_frames": manifest["capture_frames"],
             "active_frames": manifest["active_frames"]},
            invocation_id=uuid.uuid4().hex, audio_control="normal")
        receipt = _build_receipt(smoke, manifest, actual, masks)
    except smoke.SmokeBlocked as error:
        raise NeoBombermanError(f"frontend route failed: {error.stage}") from error
    output.mkdir(parents=True, exist_ok=True)
    (output / "neobombe-actual-receipt.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    return receipt


def _prepare_command(args) -> int:
    plan = prepare(args.manifest, args.output)
    print(json.dumps({"status": plan["status"],
                      "launch_authorized": plan["launch_authorized"],
                      "schedule_sha256": plan["schedule_sha256"]}, sort_keys=True))
    return 0


def _run_command(args) -> int:
    receipt = run(args.manifest, args.output, ready=args.ready)
    print(json.dumps({"status": receipt["status"],
                      "video": receipt["video"], "audio": receipt["audio"]},
                     sort_keys=True))
    return 0 if receipt["status"] == "pass" else 1


def _record_fault_command(args) -> int:
    site = record_replay_fault(args.replay, args.ledger)
    print(json.dumps({"status": "recorded",
                      "component": site["component"], "stage": site["stage"],
                      "reason": site["reason"], "pc": site["pc"],
                      "opcode": site["opcode"],
                      "active_frames": site["active_frames"],
                      "fault_line_sha256": site["fault_line_sha256"]},
                     sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare_command = commands.add_parser(
        "prepare", help="write the schedule and a path-free plan; never launch")
    prepare_command.add_argument("--manifest", type=Path, required=True)
    prepare_command.add_argument("--output", type=Path, required=True)
    prepare_command.set_defaults(func=_prepare_command)
    run_command = commands.add_parser(
        "run", help="launch the bounded actual route after readiness checks")
    run_command.add_argument("--manifest", type=Path, required=True)
    run_command.add_argument("--output", type=Path, required=True)
    run_command.add_argument("--ready", action="store_true")
    run_command.set_defaults(func=_run_command)
    record_command = commands.add_parser(
        "record-fault", help="append a replay receipt's first fault to the ledger")
    record_command.add_argument("--replay", type=Path, required=True)
    record_command.add_argument("--ledger", type=Path, required=True)
    record_command.set_defaults(func=_record_fault_command)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except NeoBombermanError as error:
        print(f"NEO_BOMBERMAN {{\"outcome\":\"fail\",\"error\":{json.dumps(str(error)[:256])}}}",
              file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        # Host OSError text can embed absolute paths; expose only the class.
        print(f"NEO_BOMBERMAN {{\"outcome\":\"fail\",\"error\":{json.dumps(type(error).__name__)}}}",
              file=sys.stderr)
        return 1
    except Exception as error:  # noqa: BLE001 - receipts must stay path-free
        # Unexpected exceptions (KeyError, RuntimeError, struct/zlib errors)
        # can embed absolute repository or media paths; expose only the class.
        print(f"NEO_BOMBERMAN {{\"outcome\":\"fail\",\"error\":{json.dumps(type(error).__name__)}}}",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
