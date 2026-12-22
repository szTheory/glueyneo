#!/usr/bin/env python3
"""Generic headless MVS qualification runner and canonical receipt writer.

One runner drives the existing ``mvs_importer`` and ``mvs_qualify`` processes:

    import (selected media) -> load (normalized bundle) -> bounded run

It emits one canonical, path-free, timestamp-free receipt
(``mvs-qualification-receipt/v1``) carrying the raw import/load/run statuses,
the first-fault tuple, bounded frame and observation counters, and one total
classification computed by the single table-driven function in this module.
The rich private qualifier report stays a debugging surface; the receipt is
validated and its classification is recomputed before publication.

Standard library only. The plan is untrusted JSON and is validated against a
strict allow-list; unknown fields, paths, timestamps and private hashes are
rejected.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

PLAN_SCHEMA = "mvs-qualification-plan/v1"
RECEIPT_SCHEMA = "mvs-qualification-receipt/v1"
PLAN_SCHEMA_PATH = ROOT / "corpus/schema/mvs-qualification-plan-v1.schema.json"
RECEIPT_SCHEMA_PATH = ROOT / "corpus/schema/mvs-qualification-receipt-v1.schema.json"
DEFAULT_CATALOG = ROOT / "corpus/generated/gnset-v1.bin"

MAX_ACTIVE_FRAMES = 3600
MAX_CAPTURE_FRAMES = 6
MAX_VIDEO_ADVANCE_FRAMES = 600
MAX_PLAN_STRING_BYTES = 4096
MAX_SCRIPT_START_FRAME = 600
MIN_SCRIPT_START_FRAME = 2
MAX_SOUND_WINDOWS = 4
MAX_SOUND_WINDOW_FRAMES = 120
# Mirrors GN_MVS_INPUT_SUPPORTED_MASK: the 20 defined P1/P2/coin/start bits.
INPUT_SUPPORTED_MASK = 0x000FFFFF
SOUND_WINDOW_NAMES = frozenset({"music", "fire", "control", "release"})
AUDIO_CAPACITY_FRAMES = 812
MAX_SOUND_WINDOW_AUDIO_FRAMES = MAX_SOUND_WINDOW_FRAMES * AUDIO_CAPACITY_FRAMES
IMPORT_TIMEOUT_SECONDS = 120
QUALIFIER_TIMEOUT_SECONDS = 300
QUALIFIER_REPORT_MAX_BYTES = 8 * 1024 * 1024

# `mvs_importer --selected` exit codes mapped to fixed report tokens. This is
# the one canonical map (docs/ownership-and-errors.md "MVS import and load
# errors"); plan 23-02 appended the distinct probe-budget exit 14.
IMPORT_ERROR_CLASSES = {
    1: "malformed", 2: "unsupported_feature", 3: "limit_exceeded",
    5: "decompress_failed", 6: "memory", 7: "ambiguous",
    8: "missing_input", 9: "unsupported_set", 10: "bios_missing",
    11: "bios_incompatible", 12: "output_failed",
    13: "zoom_incompatible", 14: "probe_budget",
    15: "transform_unsupported",
}
IMPORT_FALLBACK_STATUS = "import_failed"

# Statuses the qualifier prints while loading the normalized bundle. A nonzero
# process exit with one of these is the documented load rejection path.
LOAD_STATUSES = frozenset({
    "normalized_bundle_unavailable", "normalized_bundle_out_of_bounds",
    "normalized_bundle_read_failed", "normalized_bundle_malformed",
    "native_instance_unavailable", "normalized_profile_rejected",
    "missing_audio_region",
})

# Statuses the qualifier prints from the bounded run path.
RUN_STATUSES = frozenset({
    "attract_start", "guest_stopped", "unsupported_guest_event",
    "native_execution_error", "active_frames_completed",
    "start_input_not_observed", "native_video_unavailable",
    "native_video_unsupported",
    "native_audio_capture_unavailable", "native_sound_observation_unavailable",
    "native_audio_capture_inconsistent", "guest_instruction_budget_exhausted",
    "mvs_bus_access_fault",
})

IMPORT_STATUSES = (frozenset({"ok"}) | frozenset(IMPORT_ERROR_CLASSES.values()) |
                   {IMPORT_FALLBACK_STATUS})
KNOWN_IMPORT_STATUSES = frozenset(IMPORT_ERROR_CLASSES.values())

CLASSES = frozenset({
    "pass", "media_set_mismatch", "load_rejected", "unsupported_cpu_encoding",
    "board_fault", "bios_mismatch", "video_gap", "audio_gap", "host_fault",
    "budget_exhausted", "transform_unsupported", "unknown",
})

# Host-side failures are failures of the tool/process, not a classified media
# or emulation result.
HOST_FAULT_UNDERLYING_STATUSES = frozenset({
    "owned_cpu_host_fault", "owned_cpu_counter_overflow",
    "owned_cpu_allocation_failure", "owned_cpu_invalid_argument",
    "z80_out_of_memory", "ym2610_no_memory",
})

# --- The one total classifier -------------------------------------------

IMPORT_CLASS_TABLE = {
    "bios_missing": "bios_mismatch",
    "bios_incompatible": "bios_mismatch",
    "zoom_incompatible": "bios_mismatch",
    "memory": "host_fault",
    "output_failed": "host_fault",
    "import_failed": "host_fault",
    "malformed": "media_set_mismatch",
    "unsupported_feature": "media_set_mismatch",
    "limit_exceeded": "media_set_mismatch",
    "decompress_failed": "media_set_mismatch",
    "ambiguous": "media_set_mismatch",
    "missing_input": "media_set_mismatch",
    "unsupported_set": "media_set_mismatch",
    "probe_budget": "media_set_mismatch",
    "transform_unsupported": "transform_unsupported",
}

LOAD_CLASS_TABLE = {
    "normalized_bundle_unavailable": "load_rejected",
    "normalized_bundle_out_of_bounds": "load_rejected",
    "normalized_bundle_read_failed": "load_rejected",
    "normalized_bundle_malformed": "load_rejected",
    "normalized_profile_rejected": "load_rejected",
    "missing_audio_region": "load_rejected",
    "native_instance_unavailable": "host_fault",
}

RUN_CLASS_TABLE = {
    "native_video_unavailable": "host_fault",
    "native_video_unsupported": "video_gap",
    "native_audio_capture_unavailable": "host_fault",
    "native_sound_observation_unavailable": "host_fault",
    "native_audio_capture_inconsistent": "host_fault",
    "native_execution_error": "host_fault",
    "mvs_bus_access_fault": "board_fault",
    "guest_instruction_budget_exhausted": "budget_exhausted",
    "start_input_not_observed": "budget_exhausted",
    "guest_stopped": "budget_exhausted",
    "attract_start": "budget_exhausted",
}

FAULT_KEYS = frozenset({
    "component", "stage", "reason", "site", "site_valid", "device_cause",
    "device_cause_valid", "underlying_status", "underlying_status_valid",
    "emulated_cycle", "emulated_cycle_valid", "completed_main_instructions",
    "instruction_boundary_valid", "pc", "pc_valid", "opcode", "opcode_valid",
    "operation", "address", "width", "bus_access_valid",
})
FAULT_TOKEN_KEYS = ("component", "stage", "reason", "site", "device_cause",
                    "underlying_status", "operation")
FAULT_BOOL_KEYS = ("site_valid", "device_cause_valid", "underlying_status_valid",
                   "emulated_cycle_valid", "instruction_boundary_valid",
                   "pc_valid", "opcode_valid", "bus_access_valid")
FAULT_INT_BOUNDS = {
    "emulated_cycle": 0xFFFFFFFFFFFFFFFF,
    "completed_main_instructions": 0xFFFFFFFFFFFFFFFF,
    "pc": 0xFFFFFF,
    "opcode": 0xFFFF,
    "address": 0xFFFFFFFF,
    "width": 2,
}
TOKEN_PATTERN = re.compile(r"^[a-z][a-z0-9_]{0,47}$")
HEX40_PATTERN = re.compile(r"^[0-9a-f]{40}$")
HEX64_PATTERN = re.compile(r"^[0-9a-f]{64}$")
PUBLIC_SET_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,31}$")
OPAQUE_ID_PATTERN = re.compile(r"^t-[0-9]{4,6}$")
FRAME_INPUTS_PATTERN = re.compile(
    r"^[0-9]+:0x[0-9a-fA-F]+(?:,[0-9]+:0x[0-9a-fA-F]+)*$")
SOUND_WINDOWS_PATTERN = re.compile(
    r"^[A-Za-z0-9_-]{1,16}:[0-9]+-[0-9]+"
    r"(?:,[A-Za-z0-9_-]{1,16}:[0-9]+-[0-9]+){0,3}$")
PPM_HEADER = b"P6\n320 224\n255\n"
PPM_BYTES = len(PPM_HEADER) + 320 * 224 * 3


class RunnerError(Exception):
    """A runner, plan or child-process contract failure."""


class PlanError(RunnerError):
    """The plan is not a valid ``mvs-qualification-plan/v1`` document."""


class ReceiptError(RunnerError):
    """The receipt is not a valid ``mvs-qualification-receipt/v1`` document."""


# --- Canonical JSON ------------------------------------------------------

def canonical_json_bytes(value: Any) -> bytes:
    """Canonical UTF-8 JSON: sorted keys, compact separators, final newline."""
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False) + "\n").encode("utf-8")


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise RunnerError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def load_json_object(data: bytes | str, *, label: str) -> dict[str, Any]:
    """Decode one JSON object, rejecting duplicate keys and non-object roots."""
    try:
        text = data.decode("utf-8") if isinstance(data, bytes) else data
        value = json.loads(text, object_pairs_hook=_reject_duplicate_keys)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise RunnerError(f"{label} is not valid JSON: {error}") from error
    if not isinstance(value, dict):
        raise RunnerError(f"{label} must be one JSON object")
    return value


# --- Plan validation -----------------------------------------------------

def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_bool(value: Any) -> bool:
    return type(value) is bool


def validate_plan(plan: dict[str, Any]) -> None:
    """Validate the strict, path-free bounded plan allow-list."""
    required = {"schema", "active_frames", "frame_inputs", "capture_frames",
                "sound_windows", "video_advance_frames", "video_required",
                "audio_required"}
    if set(plan) != required:
        unknown = sorted(set(plan) - required)
        missing = sorted(required - set(plan))
        raise PlanError(f"plan fields differ: unknown={unknown} missing={missing}")
    if plan["schema"] != PLAN_SCHEMA:
        raise PlanError(f"plan schema must be {PLAN_SCHEMA!r}")
    active = plan["active_frames"]
    if active is not None and (not _is_int(active) or
                               not 1 <= active <= MAX_ACTIVE_FRAMES):
        raise PlanError("active_frames must be null or an integer in [1, 3600]")
    advance = plan["video_advance_frames"]
    if not _is_int(advance) or not 0 <= advance <= MAX_VIDEO_ADVANCE_FRAMES:
        raise PlanError("video_advance_frames must be an integer in [0, 600]")
    if active is not None and advance != 0:
        raise PlanError("active_frames and video_advance_frames are exclusive")
    frame_inputs = plan["frame_inputs"]
    if frame_inputs is not None:
        if (not isinstance(frame_inputs, str) or
                len(frame_inputs.encode("utf-8")) > MAX_PLAN_STRING_BYTES or
                FRAME_INPUTS_PATTERN.fullmatch(frame_inputs) is None):
            raise PlanError("frame_inputs is not a bounded frame:mask list")
        if active is None:
            raise PlanError("frame_inputs requires active_frames")
        previous_frame: int | None = None
        for item in frame_inputs.split(","):
            frame_text, _, mask_text = item.partition(":")
            frame = int(frame_text)
            mask = int(mask_text, 16)
            if frame >= active:
                raise PlanError("frame_inputs frames must lie inside active_frames")
            if previous_frame is not None and frame <= previous_frame:
                raise PlanError("frame_inputs frames must be strictly increasing")
            if mask & ~INPUT_SUPPORTED_MASK:
                raise PlanError("frame_inputs mask has unsupported bits")
            previous_frame = frame
    captures = plan["capture_frames"]
    if captures is not None:
        if (not isinstance(captures, list) or not captures or
                len(captures) > MAX_CAPTURE_FRAMES or
                any(not _is_int(frame) for frame in captures) or
                any(captures[index] >= captures[index + 1]
                    for index in range(len(captures) - 1))):
            raise PlanError("capture_frames must be a strictly increasing "
                            "list of at most six integers")
        if active is None:
            raise PlanError("capture_frames requires active_frames")
        if any(frame < 0 or frame >= active for frame in captures):
            raise PlanError("capture_frames must lie inside active_frames")
    sound_windows = plan["sound_windows"]
    if sound_windows is not None:
        if (not isinstance(sound_windows, str) or
                len(sound_windows.encode("utf-8")) > MAX_PLAN_STRING_BYTES or
                SOUND_WINDOWS_PATTERN.fullmatch(sound_windows) is None):
            raise PlanError("sound_windows is not a bounded window list")
        if active is None:
            raise PlanError("sound_windows requires active_frames")
        for window in sound_windows.split(","):
            name, _, span = window.partition(":")
            first, _, last = span.partition("-")
            if name not in SOUND_WINDOW_NAMES:
                raise PlanError("sound_windows name must be music, fire, "
                                "control or release")
            first_frame, last_frame = int(first), int(last)
            if not 0 <= first_frame <= last_frame < active:
                raise PlanError("sound_windows span is outside active_frames")
            if last_frame - first_frame >= MAX_SOUND_WINDOW_FRAMES:
                raise PlanError("sound_windows span exceeds the frame cap")
    if not _is_bool(plan["video_required"]) or not _is_bool(plan["audio_required"]):
        raise PlanError("video_required and audio_required must be booleans")
    if plan["video_required"] and active is not None and not captures:
        raise PlanError("video_required needs a captured frame witness")
    if plan["audio_required"] and sound_windows is None:
        raise PlanError("audio_required needs sound_windows")
    _assert_path_free(plan, "plan")


def _plan_sound_windows(plan: dict[str, Any]) -> list[tuple[str, int, int]]:
    """Return the plan's (name, first_frame, last_frame) window list."""
    text = plan["sound_windows"]
    if text is None:
        return []
    windows: list[tuple[str, int, int]] = []
    for item in text.split(","):
        name, _, span = item.partition(":")
        first, _, last = span.partition("-")
        windows.append((name, int(first), int(last)))
    return windows


def _assert_path_free(value: Any, location: str) -> None:
    """Reject path-like strings and bare media hashes outside digest fields."""
    if isinstance(value, str):
        if value in (PLAN_SCHEMA, RECEIPT_SCHEMA):
            return
        if "/" in value or "\\" in value:
            raise RunnerError(f"path-like value at {location}")
        if re.fullmatch(r"[0-9a-f]{32,}", value):
            raise RunnerError(f"bare digest at {location}")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _assert_path_free(item, f"{location}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _assert_path_free(item, f"{location}.{key}")


def plan_sha256(plan: dict[str, Any]) -> str:
    """SHA-256 of the canonical plan bytes."""
    return hashlib.sha256(canonical_json_bytes(plan)).hexdigest()


def load_plan(path: Path) -> tuple[dict[str, Any], str]:
    plan = load_json_object(path.read_bytes(), label="plan")
    validate_plan(plan)
    return plan, plan_sha256(plan)


# --- The total classification -------------------------------------------

def classify(receipt: dict[str, Any], plan: dict[str, Any]) -> str:
    """Return the one total class for a validated receipt's raw tuple."""
    import_status = receipt["import"]["status"]
    if import_status != "ok":
        return IMPORT_CLASS_TABLE.get(import_status, "unknown")
    load_status = receipt["load"]["status"]
    if load_status is None:
        return "unknown"
    if load_status != "ok":
        return LOAD_CLASS_TABLE.get(load_status, "unknown")
    run = receipt["run"]
    run_status = run["status"]
    if run_status is None:
        return "unknown"
    if run_status in RUN_CLASS_TABLE:
        return RUN_CLASS_TABLE[run_status]
    if run_status == "unsupported_guest_event":
        fault = receipt.get("fault")
        if not isinstance(fault, dict):
            return "unknown"
        if (fault.get("component") == "main_cpu" and
                fault.get("stage") == "execute" and
                fault.get("underlying_status") == "owned_cpu_unsupported_opcode"):
            return "unsupported_cpu_encoding"
        if (fault.get("component") == "board" or
                fault.get("reason") == "bus_failure"):
            return "board_fault"
        if fault.get("underlying_status") in HOST_FAULT_UNDERLYING_STATUSES:
            return "host_fault"
        return "unknown"
    if run_status == "active_frames_completed":
        observations = receipt["observations"]
        if plan["video_required"] and observations["video_nonzero"] is not True:
            return "video_gap"
        if plan["audio_required"] and not observations["audio_frames_delivered"]:
            return "audio_gap"
        return "pass"
    return "unknown"


# --- Receipt validation --------------------------------------------------

def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ReceiptError(message)


def _validate_fault(fault: Any) -> None:
    _require(isinstance(fault, dict), "fault must be an object")
    _require(set(fault) == FAULT_KEYS,
             f"fault fields differ: {sorted(set(fault) ^ FAULT_KEYS)}")
    for key in FAULT_TOKEN_KEYS:
        _require(isinstance(fault[key], str) and
                 TOKEN_PATTERN.fullmatch(fault[key]) is not None,
                 f"fault.{key} is not a token")
    for key in FAULT_BOOL_KEYS:
        _require(_is_bool(fault[key]), f"fault.{key} is not a boolean")
    for key, maximum in FAULT_INT_BOUNDS.items():
        _require(_is_int(fault[key]) and 0 <= fault[key] <= maximum,
                 f"fault.{key} is out of bounds")
    _assert_path_free(fault, "receipt.fault")


def _validate_identities(identities: Any) -> None:
    _require(isinstance(identities, dict), "identities must be an object")
    expected = {"source_revision", "core_sha256", "catalog_sha256",
                "importer_sha256", "qualifier_sha256"}
    _require(set(identities) == expected, "identities fields differ")
    _require(isinstance(identities["source_revision"], str) and
             HEX40_PATTERN.fullmatch(identities["source_revision"]) is not None,
             "source_revision must be 40 lowercase hex")
    for key in expected - {"source_revision"}:
        _require(isinstance(identities[key], str) and
                 HEX64_PATTERN.fullmatch(identities[key]) is not None,
                 f"identities.{key} must be 64 lowercase hex")


def _validate_set_ref(set_ref: Any) -> None:
    _require(isinstance(set_ref, dict), "set_ref must be an object")
    kind = set_ref.get("kind")
    if kind == "public":
        _require(set(set_ref) == {"kind", "id"}, "public set_ref fields differ")
        _require(isinstance(set_ref["id"], str) and
                 PUBLIC_SET_PATTERN.fullmatch(set_ref["id"]) is not None,
                 "public set id is not a bounded identifier")
    elif kind == "local":
        _require(set(set_ref) == {"kind", "opaque_id"},
                 "local set_ref fields differ")
        _require(isinstance(set_ref["opaque_id"], str) and
                 OPAQUE_ID_PATTERN.fullmatch(set_ref["opaque_id"]) is not None,
                 "local set_ref needs a non-hash opaque id")
    else:
        raise ReceiptError("set_ref.kind must be 'public' or 'local'")


def _validate_observations(observations: Any, run: dict[str, Any],
                           plan: dict[str, Any]) -> None:
    _require(isinstance(observations, dict), "observations must be an object")
    expected = {"frames_completed", "video_frames", "video_nonzero",
                "audio_frames_generated", "audio_frames_delivered",
                "start_observed"}
    _require(set(observations) == expected, "observations fields differ")
    frames = observations["frames_completed"]
    _require(frames is None or (_is_int(frames) and 0 <= frames <= MAX_ACTIVE_FRAMES),
             "observations.frames_completed is out of bounds")
    _require(_is_int(observations["video_frames"]) and
             observations["video_frames"] >= 0,
             "observations.video_frames is out of bounds")
    _require(observations["video_nonzero"] is None or
             _is_bool(observations["video_nonzero"]),
             "observations.video_nonzero must be boolean or null")
    _require((observations["video_nonzero"] is None) ==
             (observations["video_frames"] == 0),
             "video_nonzero must be null exactly when no frame was observed")
    generated = observations["audio_frames_generated"]
    delivered = observations["audio_frames_delivered"]
    _require((generated is None) == (delivered is None),
             "audio counters must both be null or both be integers")
    if generated is not None:
        _require(_is_int(generated) and generated >= 0 and
                 _is_int(delivered) and delivered >= 0,
                 "audio counters are out of bounds")
        _require(delivered <= generated,
                 "audio_frames_delivered exceeds audio_frames_generated")
        _require(generated <= MAX_ACTIVE_FRAMES * AUDIO_CAPACITY_FRAMES,
                 "audio counters exceed the bounded run capacity")
    _require(observations["start_observed"] is None or
             _is_bool(observations["start_observed"]),
             "observations.start_observed must be boolean or null")
    if run["status"] is not None:
        _require(observations["frames_completed"] == run["frames_completed"],
                 "frames_completed disagrees with the run tuple")
        _require(observations["start_observed"] == run["start_observed"],
                 "start_observed disagrees with the run tuple")
    else:
        _require(observations["frames_completed"] is None and
                 observations["start_observed"] is None,
                 "observations must be empty when the run did not execute")
    witness_capacity = (len(plan["capture_frames"] or ())
                        if plan["active_frames"] is not None else
                        (1 if plan["video_required"] else 0))
    _require(observations["video_frames"] <= witness_capacity,
             "observations.video_frames exceeds the plan's witness capacity")


def _validate_run(run: Any, plan: dict[str, Any], load_status: str | None) -> None:
    _require(isinstance(run, dict), "run must be an object")
    expected = {"status", "frames_requested", "frames_completed",
                "guest_executed", "start_observed"}
    _require(set(run) == expected, "run fields differ")
    status = run["status"]
    if load_status != "ok":
        _require(status is None and run["frames_requested"] is None and
                 run["frames_completed"] is None and
                 run["guest_executed"] is None and run["start_observed"] is None,
                 "run must be null before a successful load")
        return
    _require(isinstance(status, str) and status in RUN_STATUSES,
             "run.status is not a known run token")
    requested = run["frames_requested"]
    completed = run["frames_completed"]
    if plan["active_frames"] is None:
        _require(requested is None and completed is None,
                 "an attract plan carries no frame counters")
    else:
        _require(requested == plan["active_frames"],
                 "frames_requested must equal plan.active_frames")
        _require(completed is None or
                 (_is_int(completed) and 0 <= completed <= requested),
                 "frames_completed is out of bounds")
    _require(run["guest_executed"] is None or _is_bool(run["guest_executed"]),
             "guest_executed must be boolean or null")
    _require(run["start_observed"] is None or _is_bool(run["start_observed"]),
             "start_observed must be boolean or null")


def validate_receipt(receipt: dict[str, Any], plan: dict[str, Any]) -> None:
    """Strictly validate a receipt and recompute its classification."""
    expected = {"schema", "plan_sha256", "set_ref", "identities", "import",
                "load", "run", "fault", "observations", "classification"}
    _require(set(receipt) == expected, "receipt fields differ")
    _require(receipt["schema"] == RECEIPT_SCHEMA, "receipt schema is not v1")
    _require(receipt["plan_sha256"] == plan_sha256(plan),
             "plan_sha256 does not bind the canonical plan")
    _validate_set_ref(receipt["set_ref"])
    _validate_identities(receipt["identities"])

    import_record = receipt["import"]
    _require(isinstance(import_record, dict) and
             set(import_record) == {"status", "exit_code"},
             "import fields differ")
    _require(isinstance(import_record["status"], str) and
             import_record["status"] in IMPORT_STATUSES,
             "import.status is not a known import token")
    _require(_is_int(import_record["exit_code"]) and
             -255 <= import_record["exit_code"] <= 255,
             "import.exit_code is out of bounds")
    _require((import_record["status"] == "ok") ==
             (import_record["exit_code"] == 0),
             "import.status and exit_code disagree")

    load_record = receipt["load"]
    _require(isinstance(load_record, dict) and set(load_record) == {"status"},
             "load fields differ")
    load_status = load_record["status"]
    if import_record["status"] != "ok":
        _require(load_status is None, "load must be null after a failed import")
    else:
        _require(load_status == "ok" or load_status in LOAD_STATUSES,
                 "load.status is not a known load token")

    _validate_run(receipt["run"], plan, load_status)
    _validate_observations(receipt["observations"], receipt["run"], plan)

    fault = receipt["fault"]
    if fault is not None:
        _validate_fault(fault)
        _require(receipt["run"]["status"] in {"unsupported_guest_event",
                                              "native_execution_error"},
                 "a fault is only valid for a run failure")
    _require(isinstance(receipt["classification"], str) and
             receipt["classification"] in CLASSES,
             "classification is not a known class")
    _require(receipt["classification"] == classify(receipt, plan),
             "classification does not match the recomputed raw tuple")
    _assert_path_free({key: value for key, value in receipt.items()
                       if key not in {"plan_sha256", "identities"}},
                      "receipt")


# --- Process execution ---------------------------------------------------

def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_revision(repo_root: Path) -> str:
    result = subprocess.run(["git", "-C", str(repo_root), "rev-parse", "HEAD"],
                            capture_output=True, text=True, check=False)
    revision = result.stdout.strip()
    if result.returncode != 0 or HEX40_PATTERN.fullmatch(revision) is None:
        raise RunnerError("could not resolve the source revision")
    return revision


def _discover_core(qualifier: Path) -> Path:
    for name in ("libglueyneo.a", "libglueyneo_runtime_static.a",
                 "glueyneo.lib", "glueyneo_runtime_static.lib"):
        candidate = qualifier.resolve().parent / name
        if candidate.is_file():
            return candidate
    raise RunnerError("could not find the linked core library; pass --core")


def _read_frame_witness(path: Path) -> bool:
    try:
        data = path.read_bytes()
    except OSError as error:
        raise RunnerError(f"captured frame is unreadable: {error}") from error
    if len(data) != PPM_BYTES or not data.startswith(PPM_HEADER):
        raise RunnerError("captured frame is not the exact private PPM shape")
    return any(data[len(PPM_HEADER):])


def _run_process(command: list[str], *, timeout: int, cwd: Path | None = None
                 ) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(command, capture_output=True, text=True,
                              check=False, timeout=timeout, cwd=cwd)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RunnerError(f"child process failed: {error}") from error


def run_qualification(plan: dict[str, Any], *, plan_digest: str,
                      importer: Path, qualifier: Path, game: Path, bios: Path,
                      set_ref: dict[str, str], catalog: Path | None = None,
                      core: Path | None = None,
                      repo_root: Path = ROOT) -> dict[str, Any]:
    """Drive import -> load -> bounded run and return a validated receipt."""
    importer = Path(importer).resolve()
    qualifier = Path(qualifier).resolve()
    game = Path(game).resolve()
    bios = Path(bios).resolve()
    catalog = Path(catalog).resolve() if catalog is not None else None
    core = Path(core).resolve() if core is not None else None
    repo_root = Path(repo_root).resolve()
    identities = {
        "source_revision": _source_revision(repo_root),
        "core_sha256": _sha256_file(core if core is not None
                                    else _discover_core(qualifier)),
        "catalog_sha256": _sha256_file(catalog if catalog is not None
                                       else DEFAULT_CATALOG),
        "importer_sha256": _sha256_file(importer),
        "qualifier_sha256": _sha256_file(qualifier),
    }
    receipt: dict[str, Any] = {
        "schema": RECEIPT_SCHEMA,
        "plan_sha256": plan_digest,
        "set_ref": dict(set_ref),
        "identities": identities,
        "import": {"status": "ok", "exit_code": 0},
        "load": {"status": None},
        "run": {"status": None, "frames_requested": None,
                "frames_completed": None, "guest_executed": None,
                "start_observed": None},
        "fault": None,
        "observations": {"frames_completed": None, "video_frames": 0,
                         "video_nonzero": None,
                         "audio_frames_generated": None,
                         "audio_frames_delivered": None,
                         "start_observed": None},
        "classification": "unknown",
    }
    with tempfile.TemporaryDirectory(prefix="glueyneo-qualify-") as temporary:
        workspace = Path(temporary)
        bundle = workspace / "normalized.gnmv"
        command = [str(importer), "--selected"]
        if catalog is not None:
            command.extend(("--catalog", str(catalog)))
        if set_ref["kind"] == "public":
            command.extend(("--set", set_ref["id"]))
        command.extend((str(game), str(bios), str(bundle)))
        imported = _run_process(command, timeout=IMPORT_TIMEOUT_SECONDS)
        if imported.returncode != 0:
            receipt["import"] = {
                "status": IMPORT_ERROR_CLASSES.get(imported.returncode,
                                                   IMPORT_FALLBACK_STATUS),
                "exit_code": imported.returncode,
            }
            receipt["classification"] = classify(receipt, plan)
            validate_receipt(receipt, plan)
            return receipt

        capture_root = workspace / "capture"
        capture_root.mkdir(parents=True, exist_ok=True)
        capture_directory: Path | None = None
        frame_output: Path | None = None
        if plan["active_frames"] is not None:
            if plan["capture_frames"] or plan["sound_windows"]:
                capture_directory = (capture_root / "local" / "qualification" /
                                     "phase06" / ("run-" + os.urandom(16).hex()))
                capture_directory.mkdir(parents=True)
        elif plan["video_required"]:
            (capture_root / "local" / "qualification").mkdir(parents=True)
            frame_output = (capture_root / "local" / "qualification" /
                            ("phase05-" + os.urandom(16).hex() + ".ppm"))
        relative = (lambda path: path.relative_to(capture_root).as_posix()
                    if path is not None else None)

        qualifier_command = [str(qualifier), str(bundle)]
        if plan["active_frames"] is not None:
            # The plan carries no free-form script. The runner's fixed
            # coin-then-start schedule is bounded by the plan horizon so a
            # short plan still reaches the documented start predicate.
            start_frame = max(MIN_SCRIPT_START_FRAME,
                              min(MAX_SCRIPT_START_FRAME, plan["active_frames"]))
            qualifier_command.extend((
                "--input-script", f"coin@1,start@{start_frame}",
                "--active-frames", str(plan["active_frames"])))
            if plan["frame_inputs"] is not None:
                qualifier_command.extend(("--frame-inputs", plan["frame_inputs"]))
            if capture_directory is not None:
                qualifier_command.extend(("--capture-directory",
                                          relative(capture_directory)))
                if plan["capture_frames"]:
                    qualifier_command.extend((
                        "--capture-frames",
                        ",".join(str(frame) for frame in plan["capture_frames"])))
                if plan["sound_windows"] is not None:
                    qualifier_command.extend(("--sound-windows",
                                              plan["sound_windows"]))
        elif plan["video_advance_frames"]:
            qualifier_command.extend(("--video-advance-frames",
                                      str(plan["video_advance_frames"])))
        if frame_output is not None:
            qualifier_command.extend(("--frame-output", relative(frame_output)))

        execution = _run_process(qualifier_command, timeout=QUALIFIER_TIMEOUT_SECONDS,
                                 cwd=capture_root)
        if len(execution.stdout.encode("utf-8")) > QUALIFIER_REPORT_MAX_BYTES:
            raise RunnerError("qualifier output exceeds the report limit")
        report = load_json_object(execution.stdout, label="qualifier output")
        status = report.get("status")
        if not isinstance(status, str):
            raise RunnerError("qualifier output has no status")
        # The status token, not the numeric exit code, carries the bounded
        # classification. mvs_qualify exits 1 for the documented load
        # rejections and host-fault run outcomes; only an unknown token is a
        # runner contract failure.
        if execution.returncode != 0 and status not in LOAD_STATUSES \
                and status not in RUN_STATUSES:
            raise RunnerError(f"qualifier exited {execution.returncode} "
                              f"with unknown status {status!r}")

        if status in LOAD_STATUSES:
            receipt["load"] = {"status": status}
            receipt["classification"] = classify(receipt, plan)
            validate_receipt(receipt, plan)
            return receipt
        if status not in RUN_STATUSES:
            raise RunnerError(f"qualifier status {status!r} is not a known token")

        receipt["load"] = {"status": "ok"}
        run = receipt["run"]
        run["status"] = status
        run["guest_executed"] = report.get("guest_executed") if _is_bool(
            report.get("guest_executed")) else None
        run["start_observed"] = report.get("start_observed") if _is_bool(
            report.get("start_observed")) else None
        if plan["active_frames"] is not None:
            requested = report.get("active_frames_requested")
            completed = report.get("active_frames_completed")
            # The plan owns the request. A bounded early stop may omit the
            # counters (guest_instruction_budget_exhausted does); that is zero
            # completed frames, not a runner contract failure. A reported
            # request that disagrees, or a missing counter on a success
            # status, is still a contract failure.
            if requested is not None and requested != plan["active_frames"]:
                raise RunnerError("qualifier frame counters disagree with the plan")
            if completed is None:
                completed = (None if status in {"attract_start",
                                                "active_frames_completed"}
                             else 0)
            if not _is_int(completed):
                raise RunnerError("qualifier frame counters disagree with the plan")
            run["frames_requested"] = plan["active_frames"]
            run["frames_completed"] = completed
        if isinstance(report.get("native_failure"), dict):
            receipt["fault"] = report["native_failure"]

        observations = receipt["observations"]
        observations["frames_completed"] = run["frames_completed"]
        observations["start_observed"] = run["start_observed"]

        witnessed = 0
        nonzero = False
        success_status = status in {"attract_start", "active_frames_completed"}
        if capture_directory is not None and plan["capture_frames"]:
            completed_captures = report.get("capture_frames")
            if completed_captures is None and not success_status:
                # A host-fault or early-stop report may omit the capture list;
                # the failure token already carries the classification.
                completed_captures = []
            if not isinstance(completed_captures, list):
                raise RunnerError("qualifier did not report its captured frames")
            for frame in completed_captures:
                if not _is_int(frame) or frame not in plan["capture_frames"]:
                    raise RunnerError("qualifier reported an unrequested capture")
                witnessed += 1
                nonzero = nonzero or _read_frame_witness(
                    capture_directory / f"frame-{frame:04d}.ppm")
        elif frame_output is not None:
            written = report.get("frame_output_written") is True
            # A bounded failure that never reaches attract writes no frame;
            # only a reported success must produce the requested witness.
            if success_status and not written:
                raise RunnerError("qualifier did not write the requested frame")
            if written:
                witnessed = 1
                nonzero = _read_frame_witness(frame_output)
        observations["video_frames"] = witnessed
        observations["video_nonzero"] = nonzero if witnessed else None

        windows = report.get("sound_windows")
        requested_windows = _plan_sound_windows(plan)
        if requested_windows and windows is None:
            # Only the guest_stopped and active_frames_completed reports carry
            # the sound-window array; a bounded failure that stops earlier
            # leaves the audio counters unobserved rather than unclassified.
            if success_status:
                raise RunnerError(
                    "qualifier did not report the requested sound windows")
        elif requested_windows:
            if not isinstance(windows, list):
                raise RunnerError(
                    "qualifier did not report the requested sound windows")
            if len(windows) != len(requested_windows):
                raise RunnerError(
                    "qualifier sound window count disagrees with the plan")
            generated = 0
            delivered = 0
            for (name, first, last), window in zip(requested_windows, windows):
                if not isinstance(window, dict):
                    raise RunnerError("qualifier sound window is malformed")
                if (window.get("name"), window.get("first_frame"),
                        window.get("last_frame")) != (name, first, last):
                    raise RunnerError(
                        "qualifier sound window disagrees with the plan")
                completed = window.get("completed_frames")
                span = last - first + 1
                if (not _is_int(completed) or completed < 0 or
                        completed > span):
                    raise RunnerError(
                        "qualifier sound window coverage is malformed")
                if success_status and completed != span:
                    raise RunnerError(
                        "qualifier did not cover the requested sound window")
                window_generated = window.get("audio_frames_generated")
                window_delivered = window.get("audio_frames_delivered")
                if (not _is_int(window_generated) or
                        not _is_int(window_delivered) or
                        window_generated < 0 or window_delivered < 0 or
                        window_delivered > window_generated or
                        window_generated > MAX_SOUND_WINDOW_AUDIO_FRAMES):
                    raise RunnerError("qualifier audio counters are malformed")
                generated += window_generated
                delivered += window_delivered
            observations["audio_frames_generated"] = generated
            observations["audio_frames_delivered"] = delivered
        elif windows:
            raise RunnerError(
                "qualifier reported sound windows the plan did not request")

        receipt["classification"] = classify(receipt, plan)
        validate_receipt(receipt, plan)
        return receipt


def write_receipt(receipt: dict[str, Any], path: Path) -> None:
    """Validate and publish the receipt as canonical bytes, atomically."""
    data = canonical_json_bytes(receipt)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    temporary.write_bytes(data)
    os.replace(temporary, path)


# --- CLI -----------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--game", required=True)
    parser.add_argument("--bios", required=True)
    parser.add_argument("--importer", required=True)
    parser.add_argument("--qualifier", required=True)
    parser.add_argument("--catalog")
    parser.add_argument("--core")
    parser.add_argument("--set-id")
    parser.add_argument("--opaque-id")
    parser.add_argument("--repo-root", default=str(ROOT))
    parser.add_argument("--out", required=True)
    arguments = parser.parse_args(argv)
    try:
        plan, digest = load_plan(Path(arguments.plan))
        if bool(arguments.set_id) == bool(arguments.opaque_id):
            raise RunnerError("supply exactly one of --set-id or --opaque-id")
        set_ref = ({"kind": "public", "id": arguments.set_id}
                   if arguments.set_id else
                   {"kind": "local", "opaque_id": arguments.opaque_id})
        receipt = run_qualification(
            plan, plan_digest=digest,
            importer=Path(arguments.importer),
            qualifier=Path(arguments.qualifier),
            game=Path(arguments.game), bios=Path(arguments.bios),
            set_ref=set_ref,
            catalog=Path(arguments.catalog) if arguments.catalog else None,
            core=Path(arguments.core) if arguments.core else None,
            repo_root=Path(arguments.repo_root))
        write_receipt(receipt, Path(arguments.out))
    except (RunnerError, OSError) as error:
        print(f"qualify_runner: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
