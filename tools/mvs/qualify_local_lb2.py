#!/usr/bin/env python3
"""Bounded, private RetroArch first-exchange qualification for Last Blade 2."""

from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import math
import os
from pathlib import Path
import plistlib
import re
import shutil
import select
import stat
import struct
import subprocess
import sys
import traceback
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
POSIX_PERMISSION_BITS = os.name == "posix"
BINARY_FLAGS = getattr(os, "O_BINARY", 0)


def owner_only_mode(mode: int, mask: int = 0o077) -> bool:
    """True when the host reports no group/other permission bits for this mode.

    Windows does not model POSIX group/other bits: a writable file reports
    0o666 there, so a mode-bit check would reject every private file. The
    owner-identity half of the same predicate is already guarded with
    ``hasattr(os, "getuid")``; the mode half is guarded here so the contract
    tests can exercise the portable logic on every host. The actual route still
    refuses to run outside macOS, where these checks are enforced.
    """
    return not POSIX_PERMISSION_BITS or not (mode & mask)


MANIFEST_SCHEMA = "glueyneo.phase09.input-manifest.v13"
RECEIPT_SCHEMA = "glueyneo.phase09.lb2-route-receipt.v23"
DISCOVERY_RECEIPT_SCHEMA = "glueyneo.phase09.lb2-selector-discovery-receipt.v1"
AUDIO_RECEIPT_SCHEMA = "glueyneo.phase09.lb2-audio-receipt.v10"
INPUT_REPLAY_TRANSPORT_SCHEMA = "glueyneo.phase09.lb2-input-replay-transport.v5"
BINDING_SCHEMA = "glueyneo.phase09.lb2-task01-audio-binding.v4"
FRESH_STATE_RECEIPT_SCHEMA = "glueyneo.phase09.lb2-fresh-state-receipt.v1"
SELECTOR_PARENT_REFERENCE_SCHEMA = "glueyneo.phase09.lb2-selector-parent-reference.v1"
BINDING_START_NAME = "task01-audio-binding-start.json"
BINDING_RESULT_NAME = "task01-audio-binding-result.json"
MEDIA_ID = "mame-lastbld2-id-0243"
MAX_GUEST_FRAMES = 3600
MAX_FRONTEND_FRAMES = 3660
FRONTEND_FRAME_ALLOWANCE = 60
INPUT_COMPATIBILITY_OBSERVATION_RECORD_LIMIT = 1024
ROUTE_OBSERVATION_RECORD_LIMIT = 1024
INPUT_COMPATIBILITY_PAUSE_LEAD_FRAMES = 180
INPUT_COMPATIBILITY_PAUSE_TIMEOUT_SECONDS = 2.5
INPUT_COMPATIBILITY_SAVE_MARKER_TIMEOUT_SECONDS = 3.0
INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS = 0.06
INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS = 0.25
INPUT_COMPATIBILITY_RECOVERY_TRIGGER_SLACK_SECONDS = 0.5
INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS = 2.0
INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS = 2.0
INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS = 8.0
ROUTE_MASKS = tuple([0x20] * 8 + [0] + [0x40] + [0] * 30)
# The Phase 09 continuation boundary follows the complete accepted Task-01
# active exchange. Replay one guest frame of each selected movement, release,
# attack, and release input; this explicit short suffix is separate from the
# route's 30-frame neutral tail and is bound into the private scene digest.
FRESH_STATE_CAPTURE_ACTIVE_ROWS = len(ROUTE_MASKS)
FRESH_STATE_SUFFIX_MASKS = (0x20, 0, 0x40, 0)
FRESH_STATE_CAPTURE_POLICY = "task01-active-route-final-neutral-frame-v1"
FRESH_STATE_SUFFIX_POLICY = "task01-active-route-tail-four-rows-v1"
FRESH_STATE_PARENT_RECEIPT_FIELDS = (
    "task01_manifest_sha256", "task01_receipt_sha256", "audio_manifest_sha256",
    "task01_route_log_sha256",
    "audio_receipt_sha256", "action_receipt_sha256", "omission_receipt_sha256",
    "audio_binding_start_sha256", "audio_binding_result_sha256",
)
FRESH_STATE_REPORT_IDENTITY_FIELDS = frozenset({
    "phase09_scene_sha256", "schedule_identity", "route_audio_binding_sha256",
    *FRESH_STATE_PARENT_RECEIPT_FIELDS,
    "media_identity_sha256", "importer_sha256", "content_sha256",
    "production_core_sha256", "observed_core_sha256", "witness_sha256",
    "retroarch_sha256",
})
TASK01_STABLE_IDENTITY_FIELDS = (
    "game_sha256", "bios_sha256", "ordinary_core_sha256",
    "observed_core_sha256", "witness_sha256", "route_tool_sha256",
    "visual_reference_sha256",
)
AUDIO_WINDOW_FRAMES = 120
AUDIO_ACTION_FRAME = 10
AUDIO_POST_ACTION_FRAMES = 30
AUDIO_BLOCK_FRAMES = 30
AUDIO_SAMPLE_RATE_HZ = 48_000
AUDIO_PCM_FORMAT = "pcm_s16le_interleaved_stereo"
AUDIO_CAPTURE_MAX_BYTES = 16 * 1024 * 1024
ACTIVE_INPUT_EVENT_SPECS = (("right_hold", 8), ("neutral_after_right", 1),
                            ("a_press", 1), ("neutral_release", 30))
SELECTOR_MASKS = (1, 0, 2, 0, 0x40, 0, 0x400, 0, 0x800, 0,
                  0x10000, 0, 0x40, 0)
SELECTOR_PHASES = ("credit", "credit-release", "p1-start", "p1-start-release",
                   "advance-how-to-play", "advance-how-to-play-release",
                   "coin2", "coin2-release", "p2-start", "p2-start-release",
                   "confirm-moriya", "confirm-moriya-release",
                   "confirm-kaede", "confirm-kaede-release")
HOW_TO_PLAY_CONFIRM_DELAY_FRAMES = 254
DISCOVERY_SELECTOR_PHASES = SELECTOR_PHASES[:10]
DISCOVERY_SELECTOR_MASKS = SELECTOR_MASKS[:10]
MAX_SELECTOR_NEUTRAL_LAG_FRAMES = 8
MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS = MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1
MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM = MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS + 1
# Pause a BSV route well before its first scheduled input. Startup readiness can
# be only a few guest rows before that input, which leaves too little time for
# the process-local pause command to settle under host scheduling load.
ROUTE_STARTUP_PAUSE_LEAD_ROWS = 48
MAX_LOG_BYTES = 16 * 1024 * 1024
MAX_ROUTE_INTERNAL_TRACEBACK_BYTES = 64 * 1024
ROUTE_INTERNAL_TRACEBACK_SCHEMA = "glueyneo.phase09.route-internal-traceback.v1"
AUDIO_SAVESTATE_OVERRIDE_SCHEMA = "glueyneo.phase09.audio-savestate-override.v1"
MAX_MAIN_CPU_FAULT_LINE_BYTES = 512
MAX_ROUTE_SECONDS = 180.0
MAX_ROUTE_REPLAY_BYTES = 2 * 1024 * 1024
ROUTE_REPLAY_NEUTRAL_TAIL_FRAMES = 128
MAX_ROUTE_CAPTURES = 32
SELECTOR_CAPTURE_RETRY_SECONDS = 1.0
STARTUP_TITLE_FIRST_CAPTURE_DELAY_GUEST_ROWS = 65
CHARACTER_SELECT_FIRST_CAPTURE_DELAY_GUEST_ROWS = 67
TWO_PLAYER_SELECT_FIRST_CAPTURE_DELAY_GUEST_ROWS = 262
FRONTEND_FRAME_RATE_ESTIMATE_HZ = 60
FRONTEND_BUDGET_SAFETY_FRAMES = 32
FIRST_MATCH_CAPTURE_AFTER_P2_CONFIRM_GUEST_ROWS = 1822
FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS = 60
MAX_FIRST_MATCH_CAPTURE_ATTEMPTS = 2
MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS = (
    2 * MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS)
FIRST_MATCH_CAPTURE_POLICY = (
    "p2-confirm-plus-1822-one-60-neutral-fallback-v1")
ACTIVE_ROUND_READINESS_POLICY = "active-hud-pixel-tick-no-intro-v5-360"
TASK01_PARENT_BASELINE_READINESS_POLICY = (
    "task01-parent-first-match-baseline-plus-360-readiness-v1")
ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS = 360
MAX_ACTIVE_ROUND_READINESS_POLLS = 1
MAX_ACTIVE_ROUND_READINESS_PAUSE_ROWS = ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS
MAX_ACTIVE_ROUND_READINESS_GUEST_ROWS = (
    MAX_ACTIVE_ROUND_READINESS_POLLS * MAX_ACTIVE_ROUND_READINESS_PAUSE_ROWS)
ACTIVE_TIMER_ROI_MIN_CHANGED_PIXELS = 8
# A cold per-child OCR request is slower than the warm active-HUD captures in
# the route receipts. Reserve its measured upper bound when a child reuses the
# Task-01 image as its readiness baseline.
ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS = 1600
# Stage reserves are derived from the preserved real route captures and rounded
# upward within the same 60 Hz frame bucket. The small padding absorbs the
# in-memory pixel scan added after capture without changing the guest schedule.
FIRST_MATCH_CAPTURE_RESERVE_MS = 550
ACTIVE_READINESS_CAPTURE_RESERVE_MS = 132
ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS = 380
ACTIVE_ROUND_INTRO_ROI_X = (42, 58)
ACTIVE_ROUND_INTRO_ROI_Y = (42, 64)
ACTIVE_ROUND_INTRO_WHITE_MIN = 145
ACTIVE_ROUND_INTRO_MAX_CHANNEL_SPREAD = 64
ACTIVE_ROUND_INTRO_GLYPH_COMPONENT = (64, 190, 10, 22, 14, 24)
ACTIVE_ROUND_INTRO_WORD_COMPONENT = (200, 450, 26, 48, 28, 46)
MAX_CAPTURE_BYTES = 8 * 1024 * 1024
ROUTE_CAPTURE_STAGES = frozenset({
    "startup-title", "how-to-play", "character-selection",
    "two-player-character-selection", "p2-confirmed-character-selection",
    "first-match", "active-match-before-exchange",
    "active-match-after-exchange", "active-readiness",
})
PARENT_SELECTOR_CAPTURE_STAGES = (
    ("startup-title", "title"),
    ("how-to-play", "how_to_play"),
    ("character-selection", "character_select"),
    ("two-player-character-selection", "two_player_character_select"),
    ("p2-confirmed-character-selection", "two_player_character_select"),
)
MAX_CAPTURE_CLASSIFIER_LINE_BYTES = 24 * 1024
MAX_ACTIVE_OBSERVER_LINE_BYTES = 24 * 1024
MVS_INPUT_SUPPORTED_MASK = 0x000FFFFF
LB2_TITLE_SAMPLE_WIDTH = 64
LB2_TITLE_LOGO_HEIGHT = 32
LB2_TITLE_FOOTER_HEIGHT = 24
LB2_TITLE_SAMPLE_HEIGHT = LB2_TITLE_LOGO_HEIGHT + LB2_TITLE_FOOTER_HEIGHT
LB2_ACTIVE_SAMPLE_WIDTH = 128
LB2_ACTIVE_SAMPLE_HEIGHT = 24
RECEIPT_NAME = "lb2-route.json"
DISCOVERY_RECEIPT_NAME = "lb2-selector-discovery.json"
AUDIO_RECEIPT_NAME = "lb2-audio.json"
FRESH_CONTINUATION_RECEIPT_NAME = "lb2-fresh-continuation.json"
FRESH_POLICIES_RECEIPT_NAME = "lb2-fresh-policies.json"
INPUT_COMPAT_RECEIPT_SCHEMA = "glueyneo.phase09.lb2-input-compatibility-receipt.v1"
INPUT_COMPAT_RECEIPT_NAME = "lb2-input-compatibility.json"
EXPECTED_FRONTEND_ID = "com.libretro.dist.RetroArch"
EXPECTED_FRONTEND_VERSION = "1.22.2"
CONFIGURATION_POLICY = "lb2-system-first-stdin-frame-step-v2"
FRAME_CONTROL_CONFIG_SHA256 = hashlib.sha256(
    b'network_cmd_enable = "false"\nstdin_cmd_enable = "true"\n').hexdigest()
STARTUP_READY_POLICY = "mvs-bios-title-demo-event-v1"
SELECTOR_SAMPLE_ACK_POLICY = (
    "how-to-play-bounded-page-advance-p2-join-moriya-kaede-confirm-one-frame-sampled-settled-captures-65-67-262-v6")
ROUTE_ID = "lb2-kaede-vs-moriya-right8-a1-neutral30-p2-join-round-ready-v12"
TUTORIAL_REFERENCE_REGION = (0.30, 0.70, 0.55, 0.85)
TUTORIAL_REFERENCE_GRID_WIDTH = 32
TUTORIAL_REFERENCE_GRID_HEIGHT = 24
TUTORIAL_REFERENCE_MAX_MEAN_CHANNEL_DELTA = 0.22


class QualificationError(RuntimeError):
    def __init__(self, stage: str, reason: str):
        super().__init__(reason)
        self.stage = stage
        self.reason = reason


def retain_route_internal_traceback(work: Path, output: Path,
                                    error: Exception) -> dict[str, object] | None:
    """Retain a bounded traceback privately for unexpected route failures."""
    if not isinstance(work, Path) or not isinstance(output, Path):
        return None
    try:
        if work.is_symlink() or output.is_symlink():
            return None
        output_path = output.resolve(strict=True)
        work_path = work.resolve(strict=True)
        if (not output_path.is_dir() or not work_path.is_dir() or
                output_path not in work_path.parents):
            return None
        output_stat, work_stat = output_path.stat(), work_path.stat()
        if (not owner_only_mode(output_stat.st_mode) or
                not owner_only_mode(work_stat.st_mode)):
            return None
        get_uid = getattr(os, "getuid", None)
        if get_uid is not None and (output_stat.st_uid != get_uid() or
                                    work_stat.st_uid != get_uid()):
            return None
        path = work_path / "route-internal-exception.log"
        rendered = "".join(traceback.format_exception(
            type(error), error, error.__traceback__, limit=12))
        payload = rendered.encode("utf-8", "replace")
        truncated = len(payload) > MAX_ROUTE_INTERNAL_TRACEBACK_BYTES
        if truncated:
            marker = b"\n[traceback truncated at 65536 bytes]\n"
            payload = payload[:MAX_ROUTE_INTERNAL_TRACEBACK_BYTES - len(marker)] + marker
        flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL | BINARY_FLAGS |
                 getattr(os, "O_NOFOLLOW", 0))
        descriptor = os.open(path, flags, 0o600)
        try:
            # Windows models only the read-only bit and lacks os.fchmod before
            # Python 3.13; the owner-only intent is carried by POSIX mode bits.
            if POSIX_PERMISSION_BITS:
                os.fchmod(descriptor, 0o600)
            with os.fdopen(descriptor, "wb") as stream:
                descriptor = -1
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
        finally:
            if descriptor >= 0:
                os.close(descriptor)
        return {
            "schema": ROUTE_INTERNAL_TRACEBACK_SCHEMA,
            "relative_path": path.relative_to(output_path).as_posix(),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "bytes": len(payload),
            "truncated": truncated,
        }
    except (OSError, ValueError, TypeError):
        return None


def route_capture_poll_interval(stage: str) -> float:
    """Return the sole retry interval for a fresh, genuinely unknown image.

    Selector screens use a measured guest-row gate for their first capture.
    A one-second retry is available only when OCR classifies a fresh image as
    unknown; known but unexpected screens fail closed. First-match captures use
    their separate exact guest-row schedule.
    """
    if stage in {"character-selection", "two-player-character-selection",
                 "p2-confirmed-character-selection", "startup-title"}:
        return SELECTOR_CAPTURE_RETRY_SECONDS
    raise ValueError("unsupported route capture polling stage")


def selector_capture_retry_allowed(token: object) -> bool:
    """Do not spend captures polling a screen the classifier already knows."""
    return token == "unknown"


def selector_first_capture_target(stage: str,
                                  release_guest_sequence: int) -> int | None:
    """Return the measured neutral-row gate before a selector's first capture."""
    delays = {
        "startup-title": STARTUP_TITLE_FIRST_CAPTURE_DELAY_GUEST_ROWS,
        "character-selection": CHARACTER_SELECT_FIRST_CAPTURE_DELAY_GUEST_ROWS,
        "two-player-character-selection": TWO_PLAYER_SELECT_FIRST_CAPTURE_DELAY_GUEST_ROWS,
    }
    if (stage not in delays or type(release_guest_sequence) is not int or
            release_guest_sequence < 1):
        return None
    return release_guest_sequence + delays[stage]


def selector_release_keeps_pause(event_guest_sequence: int,
                                 next_event_guest_sequence: int | None) -> bool:
    """Choose whether a release can stay paused for its next nearby event."""
    return (
        type(event_guest_sequence) is int and
        1 <= event_guest_sequence <= MAX_GUEST_FRAMES and
        type(next_event_guest_sequence) is int and
        event_guest_sequence < next_event_guest_sequence <= MAX_GUEST_FRAMES and
        next_event_guest_sequence - event_guest_sequence <=
            MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS + 1)


def selector_capture_gate_valid(capture: object, stage: str,
                                release_guest_sequence: int) -> bool:
    """Bind the fresh capture to its measured neutral-row offset."""
    target = selector_first_capture_target(stage, release_guest_sequence)
    binding = capture.get("binding") if isinstance(capture, dict) else None
    sequence = (binding.get("guest_frame_sequence")
                if isinstance(binding, dict) else None)
    return (target is not None and type(sequence) is int and
            target <= sequence <= target + MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS)


def selector_capture_neutral_rows_valid(rows: object, capture: object,
                                        release_guest_sequence: int) -> bool:
    """Prove every sampled guest row from release to capture stayed neutral."""
    binding = capture.get("binding") if isinstance(capture, dict) else None
    sequence = (binding.get("guest_frame_sequence")
                if isinstance(binding, dict) else None)
    if (not isinstance(rows, list) or type(release_guest_sequence) is not int or
            type(sequence) is not int or sequence <= release_guest_sequence or
            sequence > len(rows)):
        return False
    selected = rows[release_guest_sequence:sequence]
    return (len(selected) == sequence - release_guest_sequence and
            all(isinstance(row, dict) and
                row.get("sequence") == release_guest_sequence + index + 1 and
                row.get("sampled_mask") == 0
                for index, row in enumerate(selected)))


def wait_for_neutral_capture_target(smoke, log: Path, process, collector,
                                    target_guest_sequence: int, deadline: float,
                                    audio_frame_log: RouteAudioFrameLog | None = None
                                    ) -> list[dict[str, object]]:
    """Wait to an exact selector gate and refuse any non-neutral sampled row."""
    if (type(target_guest_sequence) is not int or
            not 1 <= target_guest_sequence <= MAX_GUEST_FRAMES):
        raise QualificationError("schedule", "selector-capture-target-invalid")
    before = read_route_rows(smoke, log, audio_frame_log)
    if len(before) > target_guest_sequence:
        raise QualificationError("schedule", "selector-capture-target-missed")
    rows = before
    if len(rows) < target_guest_sequence:
        rows = wait_rows(smoke, log, process, collector,
                         target_guest_sequence, deadline, audio_frame_log)
    if (len(rows) < target_guest_sequence or
            len(rows) > target_guest_sequence + MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS or
            any(row.get("sampled_mask") != 0
                for row in rows[len(before):])):
        raise QualificationError("schedule", "selector-capture-neutral-gate-invalid")
    return rows


def wait_for_selector_input_target(smoke, log: Path, process, collector,
                                   target_guest_sequence: int, deadline: float,
                                   expected_preceding_mask: int,
                                   audio_frame_log: RouteAudioFrameLog | None = None
                                   ) -> list[dict[str, object]]:
    """Hold neutral until the exact Task-01 selector row is next, failing late."""
    if (type(target_guest_sequence) is not int or
            not 2 <= target_guest_sequence <= MAX_GUEST_FRAMES or
            type(expected_preceding_mask) is not int or
            not 0 <= expected_preceding_mask <= MVS_INPUT_SUPPORTED_MASK):
        raise QualificationError("schedule", "task01-selector-input-target-invalid")
    before = read_route_rows(smoke, log, audio_frame_log)
    if not before or len(before) >= target_guest_sequence:
        raise QualificationError("schedule", "task01-selector-input-target-missed")
    target_before = target_guest_sequence - 1
    rows = before
    if (type(before[-1].get("sequence")) is not int or
            before[-1].get("sequence") != len(before) or
            before[-1].get("sampled_mask") != expected_preceding_mask):
        raise QualificationError(
            "schedule", "task01-selector-input-preceding-row-mismatch")
    if len(rows) < target_before:
        if expected_preceding_mask != 0:
            raise QualificationError(
                "schedule", "task01-selector-input-neutral-alignment-invalid")
        rows = wait_rows(smoke, log, process, collector, target_before,
                         deadline, audio_frame_log)
    if (len(rows) != target_before or
            any(row.get("sampled_mask") != 0 for row in rows[len(before):])):
        raise QualificationError("schedule", "task01-selector-input-neutral-alignment-invalid")
    return rows


def paused_selector_pair_event_targets(current_guest_sequence: int
                                      ) -> tuple[int, int] | None:
    """Choose the next two exact rows after the initial neutral pause boundary."""
    if (type(current_guest_sequence) is not int or
            not 1 <= current_guest_sequence <= MAX_GUEST_FRAMES):
        return None
    press = current_guest_sequence + 1
    release = press + 1
    if release > MAX_GUEST_FRAMES:
        return None
    return press, release


def pause_route_at_neutral_boundary(smoke, collector, log: Path, process,
                                    deadline: float,
                                    audio_frame_log: RouteAudioFrameLog | None = None
                                    ) -> list[dict[str, object]]:
    """Pause at the current neutral row before establishing dynamic input targets."""
    rows = read_route_rows(smoke, log, audio_frame_log)
    if (not rows or rows[-1].get("sequence") != len(rows) or
            rows[-1].get("sampled_mask") != 0):
        raise QualificationError("schedule", "selector-pause-requires-neutral-boundary")
    initial_guest_rows = len(rows)
    initial_video_sequence = latest_successful_video_sequence(collector)
    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
    try:
        _video_sequence, paused_rows = wait_for_route_capture_pause(
            smoke, collector, log, process, deadline, initial_video_sequence,
            initial_guest_rows, audio_frame_log)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage,
                                 "frontend-pause-not-confirmed") from error
    if (not paused_rows or paused_rows[-1].get("sequence") != len(paused_rows) or
            paused_rows[-1].get("sampled_mask") != 0):
        raise QualificationError("schedule", "selector-pause-boundary-invalid")
    return paused_rows


def pause_audio_selector_replay_at_startup_ready(
        smoke, collector, log: Path, process, initial_rows: list[dict[str, object]],
        first_selector_target: int, deadline: float,
        audio_frame_log: RouteAudioFrameLog | None = None) -> list[dict[str, object]]:
    """Pause immediately on the startup-ready boundary before replaying row-bound input."""
    if (not initial_rows or
            initial_rows[-1].get("sequence") != len(initial_rows) or
            initial_rows[-1].get("sampled_mask") != 0 or
            type(first_selector_target) is not int or
            not 2 <= first_selector_target <= MAX_GUEST_FRAMES or
            len(initial_rows) >= first_selector_target):
        raise QualificationError("schedule", "task01-selector-startup-boundary-invalid")
    initial_guest_rows = len(initial_rows)
    initial_video_sequence = latest_successful_video_sequence(collector)
    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
    try:
        _video_sequence, paused_rows = wait_for_route_capture_pause(
            smoke, collector, log, process, deadline, initial_video_sequence,
            initial_guest_rows, audio_frame_log)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage,
                                 "frontend-pause-not-confirmed") from error
    if (not paused_rows or
            paused_rows[-1].get("sequence") != len(paused_rows) or
            paused_rows[-1].get("sequence") > first_selector_target - 1 or
            paused_rows[-1].get("sampled_mask") != 0):
        raise QualificationError("schedule", "task01-selector-pause-target-missed")
    return paused_rows


def frame_step_paused_neutral_to(smoke, keys, collector, log: Path, process,
                                 target_guest_sequence: int, deadline: float,
                                 audio_frame_log: RouteAudioFrameLog | None = None
                                 ) -> list[dict[str, object]]:
    """Advance a paused route only through neutral rows to an exact target."""
    if (type(target_guest_sequence) is not int or
            not 1 <= target_guest_sequence <= MAX_GUEST_FRAMES):
        raise QualificationError("schedule", "paused-neutral-target-invalid")
    rows = read_route_rows(smoke, log, audio_frame_log)
    if (not rows or rows[-1].get("sequence") != len(rows) or
            rows[-1].get("sequence") > target_guest_sequence):
        raise QualificationError("schedule", "paused-neutral-target-missed")
    if rows[-1].get("sequence") == target_guest_sequence:
        if rows[-1].get("sampled_mask") != 0:
            raise QualificationError("schedule", "paused-neutral-target-invalid")
        return rows
    while len(rows) < target_guest_sequence:
        prior_count = len(rows)
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, 0, deadline, audio_frame_log)
        if (not rows or len(rows) != prior_count + 1 or
                rows[-1].get("sequence") != prior_count + 1):
            raise QualificationError("schedule", "paused-neutral-target-invalid")
        if rows[-1].get("sampled_mask") != 0:
            raise QualificationError("schedule", "paused-neutral-target-invalid")
    if (len(rows) != target_guest_sequence or
            rows[-1].get("sequence") != target_guest_sequence):
        raise QualificationError("schedule", "paused-neutral-target-invalid")
    return rows


def frame_step_selector_mask_at_target(smoke, keys, collector, log: Path,
                                       process, target_guest_sequence: int,
                                       mask: int, deadline: float,
                                       evidence: list[dict[str, object]],
                                       phase: str,
                                       expected_preceding_mask: int,
                                       next_target_guest_sequence: int | None,
                                       audio_frame_log: RouteAudioFrameLog | None = None
                                       ) -> list[dict[str, object]]:
    """Sample one selector input on its bound guest row while already paused.

    The caller owns and proves the paused process state. Every gap before the
    target is stepped as neutral. A nonzero event is released immediately while
    paused, then one neutral row is sampled before a later (non-adjacent) event.
    """
    if (type(target_guest_sequence) is not int or
            not 2 <= target_guest_sequence <= MAX_GUEST_FRAMES or
            type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK or
            type(expected_preceding_mask) is not int or
            not 0 <= expected_preceding_mask <= MVS_INPUT_SUPPORTED_MASK or
            phase not in dict(zip(SELECTOR_PHASES, SELECTOR_MASKS)) or
            dict(zip(SELECTOR_PHASES, SELECTOR_MASKS)).get(phase) != mask or
            (next_target_guest_sequence is not None and
             (type(next_target_guest_sequence) is not int or
              next_target_guest_sequence <= target_guest_sequence))):
        raise QualificationError("schedule", "task01-selector-input-target-invalid")
    rows = read_route_rows(smoke, log, audio_frame_log)
    if (not rows or rows[-1].get("sequence") != len(rows) or
            len(rows) >= target_guest_sequence):
        raise QualificationError("schedule", "task01-selector-input-target-missed")
    while len(rows) < target_guest_sequence - 1:
        prior_count = len(rows)
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, 0, deadline, audio_frame_log)
        if (len(rows) != prior_count + 1 or
                rows[-1].get("sequence") != prior_count + 1 or
                rows[-1].get("sampled_mask") != 0):
            raise QualificationError(
                "schedule", "task01-selector-neutral-alignment-invalid")
    if rows[-1].get("sequence") != target_guest_sequence - 1:
        raise QualificationError("schedule", "task01-selector-input-target-missed")
    if rows[-1].get("sampled_mask") != expected_preceding_mask:
        raise QualificationError(
            "schedule", "task01-selector-input-preceding-row-mismatch")
    before_event = rows
    rows = frame_step_mask_for_one_guest_frame(
        smoke, keys, collector, log, process, mask, deadline, audio_frame_log)
    if (len(rows) != target_guest_sequence or
            rows[-1].get("sequence") != target_guest_sequence or
            rows[-1].get("sampled_mask") != mask):
        raise QualificationError("schedule", "task01-selector-input-row-drifted")
    evidence.append(selector_input_evidence(phase, mask, before_event, rows))
    try:
        collector.expect_mask(0)
        keys.set_mask(0)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage,
                                 "frontend-input-release-failed") from error
    if (mask != 0 and next_target_guest_sequence is not None and
            next_target_guest_sequence > target_guest_sequence + 1):
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, 0, deadline, audio_frame_log)
        if (len(rows) != target_guest_sequence + 1 or
                rows[-1].get("sequence") != target_guest_sequence + 1 or
                rows[-1].get("sampled_mask") != 0):
            raise QualificationError(
                "schedule", "task01-selector-neutral-release-ack-invalid")
    return rows


def pause_then_frame_step_selector_mask_at_target(
        smoke, keys, collector, log: Path, process,
        target_guest_sequence: int, mask: int, deadline: float,
        evidence: list[dict[str, object]], phase: str,
        expected_preceding_mask: int, next_target_guest_sequence: int | None,
        *, already_paused: bool = False,
        audio_frame_log: RouteAudioFrameLog | None = None
        ) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Pause with transition headroom, then sample the selector at its exact row."""
    if type(already_paused) is not bool:
        raise QualificationError("schedule", "task01-selector-pause-state-invalid")
    rows = read_route_rows(smoke, log, audio_frame_log)
    if (not rows or rows[-1].get("sequence") != len(rows) or
            len(rows) >= target_guest_sequence):
        raise QualificationError("schedule", "task01-selector-input-target-missed")
    pause_video = latest_successful_video_sequence(collector)
    pause_guest = int(rows[-1]["sequence"])
    pause_command = None
    if not already_paused:
        lead_target = max(1, target_guest_sequence -
                          MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS - 1)
        if len(rows) < lead_target:
            prior_count = len(rows)
            rows = wait_rows(smoke, log, process, collector, lead_target,
                             deadline, audio_frame_log)
            if (len(rows) < lead_target or
                    any(row.get("sampled_mask") != 0
                        for row in rows[prior_count:])):
                raise QualificationError(
                    "schedule", "task01-selector-pause-lead-invalid")
        if rows[-1].get("sampled_mask") != 0:
            raise QualificationError(
                "schedule", "task01-selector-pause-requires-neutral")
        pause_guest = int(rows[-1]["sequence"])
        pause_video = latest_successful_video_sequence(collector)
        send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
        pause_command = "PAUSE_TOGGLE"
        try:
            pause_video, paused_rows = wait_for_route_capture_pause(
                smoke, collector, log, process, deadline, pause_video,
                len(rows), audio_frame_log)
        except smoke.SmokeBlocked as error:
            raise QualificationError(error.stage,
                                     "frontend-pause-not-confirmed") from error
        rows = paused_rows
        if (not rows or rows[-1].get("sequence") != len(rows) or
                rows[-1].get("sequence") > target_guest_sequence - 1):
            raise QualificationError(
                "schedule", "task01-selector-pause-target-missed")
        pause_guest = int(rows[-1]["sequence"])
    elif (rows[-1].get("sampled_mask") not in (0, expected_preceding_mask) or
          rows[-1].get("sequence") > target_guest_sequence - 1):
        raise QualificationError("schedule", "task01-selector-pause-state-invalid")

    rows = frame_step_selector_mask_at_target(
        smoke, keys, collector, log, process, target_guest_sequence, mask,
        deadline, evidence, phase, expected_preceding_mask,
        next_target_guest_sequence, audio_frame_log)
    return rows, {
        "status": "accepted", "pause_command": pause_command,
        "already_paused": already_paused,
        "pause_confirmed_guest_frame_sequence": pause_guest,
        "pause_confirmed_video_sequence": pause_video,
        "event_guest_frame_sequence": target_guest_sequence,
        "frame_advance_command": "FRAMEADVANCE",
        "event_sampled_mask": mask,
    }


def first_match_capture_plan(p2_confirm_guest_sequence: int,
                             current_guest_rows: int, *,
                             audio_window: bool) -> dict[str, int] | None:
    """Plan one P2-confirm-relative active-HUD sample and one bounded retry.

    Both possible captures include the maximum pause-transition rows. The
    budget reserves the complete measured window and the normal pause-settling
    headroom before any long neutral wait begins.
    """
    if (type(p2_confirm_guest_sequence) is not int or
            type(current_guest_rows) is not int or
            type(audio_window) is not bool or
            p2_confirm_guest_sequence <= 0 or
            current_guest_rows < p2_confirm_guest_sequence or
            current_guest_rows > MAX_GUEST_FRAMES):
        return None
    first_target = (p2_confirm_guest_sequence +
                    FIRST_MATCH_CAPTURE_AFTER_P2_CONFIRM_GUEST_ROWS)
    latest_first_capture = first_target + MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS
    latest_fallback_capture = (
        latest_first_capture + FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS +
        MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS)
    required_window = AUDIO_WINDOW_FRAMES if audio_window else len(ROUTE_MASKS)
    first_required_guest_rows = (latest_first_capture +
                                 MAX_ACTIVE_ROUND_READINESS_GUEST_ROWS +
                                 required_window +
                                 MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM)
    required_guest_rows = (latest_fallback_capture +
                           MAX_ACTIVE_ROUND_READINESS_GUEST_ROWS +
                           required_window +
                           MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM)
    if (first_target < current_guest_rows or
            required_guest_rows > MAX_GUEST_FRAMES):
        return None
    return {
        "first_capture_target_guest_sequence": first_target,
        "latest_first_capture_guest_sequence": latest_first_capture,
        "latest_fallback_capture_guest_sequence": latest_fallback_capture,
        "first_required_guest_rows": first_required_guest_rows,
        "required_guest_rows": required_guest_rows,
    }


def capture_frontend_budget(required_guest_rows: int, captures: object, *,
                            future_capture_count: int,
                            future_capture_elapsed_override_ms: int | None = None,
                            future_capture_elapsed_overrides_ms: list[int] | None = None
                            ) -> dict[str, int | bool] | None:
    """Estimate outer frontend rows from measured paused-capture wall time.

    The pinned frontend runs near 60 Hz. This deliberately over-reserves each
    future screenshot by the slowest measured capture plus pause-transition
    headroom; it is a budget estimate, not a main-loop frame counter.
    """
    if (type(required_guest_rows) is not int or
            not 1 <= required_guest_rows <= MAX_GUEST_FRAMES or
            type(future_capture_count) is not int or
            not 0 <= future_capture_count <= MAX_ROUTE_CAPTURES or
            (future_capture_elapsed_override_ms is not None and
             future_capture_elapsed_overrides_ms is not None) or
            (future_capture_elapsed_override_ms is not None and
             (type(future_capture_elapsed_override_ms) is not int or
              not 1 <= future_capture_elapsed_override_ms <=
                  int(MAX_ROUTE_SECONDS * 1000))) or
            (future_capture_elapsed_overrides_ms is not None and
             (not isinstance(future_capture_elapsed_overrides_ms, list) or
              len(future_capture_elapsed_overrides_ms) != future_capture_count or
              any(type(value) is not int or not 1 <= value <=
                  int(MAX_ROUTE_SECONDS * 1000)
                  for value in future_capture_elapsed_overrides_ms))) or
            not isinstance(captures, list) or not captures or
            not all(isinstance(item, dict) and
                    type(item.get("capture_frontend_elapsed_ms")) is int and
                    0 <= item["capture_frontend_elapsed_ms"] <=
                        int(MAX_ROUTE_SECONDS * 1000) and
                    type(item.get("capture_frontend_observer_warm", True)) is bool
                    for item in captures)):
        return None
    elapsed_ms = sum(item["capture_frontend_elapsed_ms"] for item in captures)
    warm_capture_times = [item["capture_frontend_elapsed_ms"] for item in captures
                          if item.get("capture_frontend_observer_warm", True)]
    if not warm_capture_times:
        return None
    measured_frames = math.ceil(
        elapsed_ms * FRONTEND_FRAME_RATE_ESTIMATE_HZ / 1000)
    if future_capture_elapsed_overrides_ms is not None:
        future_capture_reference_ms = max(
            future_capture_elapsed_overrides_ms, default=0)
        future_capture_frames = sum(
            math.ceil(elapsed_ms * FRONTEND_FRAME_RATE_ESTIMATE_HZ / 1000) +
            MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS
            for elapsed_ms in future_capture_elapsed_overrides_ms)
    else:
        future_capture_reference_ms = (
            future_capture_elapsed_override_ms
            if future_capture_elapsed_override_ms is not None
            else max(warm_capture_times))
        slowest_capture_frames = math.ceil(
            future_capture_reference_ms *
            FRONTEND_FRAME_RATE_ESTIMATE_HZ / 1000)
        future_capture_frames = future_capture_count * (
            slowest_capture_frames + MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS)
    projected = (required_guest_rows + measured_frames + future_capture_frames +
                 FRONTEND_BUDGET_SAFETY_FRAMES)
    result: dict[str, int | bool] = {
        "required_guest_rows": required_guest_rows,
        "measured_capture_elapsed_ms": elapsed_ms,
        "estimated_frontend_frames_for_measured_captures": measured_frames,
        "future_capture_count": future_capture_count,
        "future_capture_reference_elapsed_ms": future_capture_reference_ms,
        "future_capture_frames_reserved": future_capture_frames,
        "safety_margin_frames": FRONTEND_BUDGET_SAFETY_FRAMES,
        "estimated_total_frontend_frames": projected,
        "frontend_frame_ceiling": MAX_FRONTEND_FRAMES,
        "fits": projected <= MAX_FRONTEND_FRAMES,
    }
    if future_capture_elapsed_overrides_ms is not None:
        result["future_capture_elapsed_overrides_ms"] = list(
            future_capture_elapsed_overrides_ms)
    return result


def first_match_frontend_budgets(plan: object, captures: object, *,
                                 audio_window: bool = False
                                 ) -> dict[str, dict[str, int | bool]] | None:
    if not isinstance(plan, dict) or type(audio_window) is not bool:
        return None
    if audio_window:
        first_reserves = [ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS]
        fallback_reserves = [ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS] * 2
    else:
        first_reserves = [FIRST_MATCH_CAPTURE_RESERVE_MS,
                          ACTIVE_READINESS_CAPTURE_RESERVE_MS,
                          ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]
        fallback_reserves = [FIRST_MATCH_CAPTURE_RESERVE_MS] * 2 + [
            ACTIVE_READINESS_CAPTURE_RESERVE_MS,
            ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]
    first = capture_frontend_budget(
        plan.get("first_required_guest_rows"), captures,
        future_capture_count=len(first_reserves),
        future_capture_elapsed_overrides_ms=first_reserves)
    fallback = capture_frontend_budget(
        plan.get("required_guest_rows"), captures,
        future_capture_count=len(fallback_reserves),
        future_capture_elapsed_overrides_ms=fallback_reserves)
    if first is None or fallback is None:
        return None
    return {"first_capture": first, "fallback": fallback}


def first_match_window_frontend_budget(capture_guest_sequence: int,
                                       captures: object, *,
                                       audio_window: bool) -> dict[str, int | bool] | None:
    """Reserve the readiness screenshot, fixed window and route screenshot."""
    if (type(capture_guest_sequence) is not int or
            not 1 <= capture_guest_sequence <= MAX_GUEST_FRAMES or
            type(audio_window) is not bool):
        return None
    window = AUDIO_WINDOW_FRAMES if audio_window else len(ROUTE_MASKS)
    required_guest_rows = (capture_guest_sequence + window +
                           MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM)
    if required_guest_rows > MAX_GUEST_FRAMES:
        return None
    reserves = ([ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS] if audio_window else
                [ACTIVE_READINESS_CAPTURE_RESERVE_MS,
                 ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS])
    return capture_frontend_budget(
        required_guest_rows, captures, future_capture_count=len(reserves),
        future_capture_elapsed_overrides_ms=reserves)


def first_match_fallback_frontend_budget(first_capture_guest_sequence: int,
                                         captures: object, *,
                                         audio_window: bool) -> dict[str, int | bool] | None:
    """Reserve the +60 retry, readiness check and route-specific tail."""
    if (type(first_capture_guest_sequence) is not int or
            not 1 <= first_capture_guest_sequence <= MAX_GUEST_FRAMES or
            type(audio_window) is not bool):
        return None
    window = AUDIO_WINDOW_FRAMES if audio_window else len(ROUTE_MASKS)
    latest_fallback = (first_capture_guest_sequence +
                       FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS +
                       MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS)
    required_guest_rows = (latest_fallback + window +
                           MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM)
    if required_guest_rows > MAX_GUEST_FRAMES:
        return None
    reserves = ([ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS] * 2 if audio_window else
                [FIRST_MATCH_CAPTURE_RESERVE_MS,
                 ACTIVE_READINESS_CAPTURE_RESERVE_MS,
                 ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS])
    return capture_frontend_budget(
        required_guest_rows, captures, future_capture_count=len(reserves),
        future_capture_elapsed_overrides_ms=reserves)


def active_timer_roi_mask_from_rgb(rgb: bytes) -> str | None:
    """Pack the bright pixels from the centered timer-digit ROI only."""
    width = LB2_ACTIVE_SAMPLE_WIDTH
    height = LB2_ACTIVE_SAMPLE_HEIGHT
    if type(rgb) is not bytes or len(rgb) != width * height * 3:
        return None
    roi_x0, roi_x1 = 50, 78
    mask = bytearray(((roi_x1 - roi_x0) * height + 7) // 8)
    for y in range(height):
        for x in range(roi_x0, roi_x1):
            offset = (y * width + x) * 3
            if min(rgb[offset:offset + 3]) > 180:
                bit = y * (roi_x1 - roi_x0) + (x - roi_x0)
                mask[bit // 8] |= 0x80 >> (bit % 8)
    packed = bytes(mask)
    if not active_timer_roi_mask_valid(base64.b64encode(packed).decode("ascii")):
        return None
    return base64.b64encode(packed).decode("ascii")


def active_timer_roi_mask_decode(value: object) -> bytes | None:
    if type(value) is not str or not 1 <= len(value) <= 256:
        return None
    try:
        decoded = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError):
        return None
    return decoded if len(decoded) == (28 * LB2_ACTIVE_SAMPLE_HEIGHT // 8) else None


def active_timer_roi_mask_valid(value: object) -> bool:
    decoded = active_timer_roi_mask_decode(value)
    if decoded is None:
        return False
    bright_pixels = sum(byte.bit_count() for byte in decoded)
    return 8 <= bright_pixels <= 28 * LB2_ACTIVE_SAMPLE_HEIGHT - 8


def active_timer_roi_mask_delta(before: object, after: object) -> int | None:
    first = active_timer_roi_mask_decode(before)
    second = active_timer_roi_mask_decode(after)
    if first is None or second is None:
        return None
    return sum((left ^ right).bit_count() for left, right in zip(first, second))


def round_intro_graphic_pixel_marker(frame: object) -> bool | None:
    """Detect the centered compact glyph or `Ready` overlay in an active HUD.

    This is deliberately a small, bounded pixel-shape check rather than an
    image/template match. The retained intro glyph is a compact bright component
    centered below the HUD; the `Ready` word is a larger component in the same
    fixed region. Large combat flashes and scenery are outside these component
    dimensions and do not satisfy either marker.
    """
    if (not isinstance(frame, tuple) or len(frame) != 4 or
            type(frame[0]) is not int or type(frame[1]) is not int or
            type(frame[2]) is not int or not isinstance(frame[3], bytes)):
        return None
    width, height, channels, pixels = frame
    if (width != 320 or height != 224 or channels not in (3, 4) or
            len(pixels) != width * height * channels):
        return None
    x0, x1 = (width * ACTIVE_ROUND_INTRO_ROI_X[0] // 100,
              width * ACTIVE_ROUND_INTRO_ROI_X[1] // 100)
    y0, y1 = (height * ACTIVE_ROUND_INTRO_ROI_Y[0] // 100,
              height * ACTIVE_ROUND_INTRO_ROI_Y[1] // 100)
    roi_width = x1 - x0
    mask = bytearray(roi_width * (y1 - y0))
    for y in range(y0, y1):
        for x in range(x0, x1):
            offset = (y * width + x) * channels
            red, green, blue = pixels[offset:offset + 3]
            low, high = min(red, green, blue), max(red, green, blue)
            if (low >= ACTIVE_ROUND_INTRO_WHITE_MIN and
                    high - low <= ACTIVE_ROUND_INTRO_MAX_CHANNEL_SPREAD):
                mask[(y - y0) * roi_width + x - x0] = 1

    seen = bytearray(len(mask))
    for start, candidate in enumerate(mask):
        if not candidate or seen[start]:
            continue
        seen[start] = 1
        stack = [start]
        count = 0
        min_x = max_x = start % roi_width
        min_y = max_y = start // roi_width
        while stack:
            index = stack.pop()
            x, y = index % roi_width, index // roi_width
            count += 1
            min_x, max_x = min(min_x, x), max(max_x, x)
            min_y, max_y = min(min_y, y), max(max_y, y)
            for neighbor in (index - 1, index + 1,
                             index - roi_width, index + roi_width):
                if (neighbor < 0 or neighbor >= len(mask) or seen[neighbor] or
                        not mask[neighbor] or
                        abs(neighbor % roi_width - x) > 1):
                    continue
                seen[neighbor] = 1
                stack.append(neighbor)
        component_width = max_x - min_x + 1
        component_height = max_y - min_y + 1
        glyph_min, glyph_max, glyph_w_min, glyph_w_max, glyph_h_min, glyph_h_max = (
            ACTIVE_ROUND_INTRO_GLYPH_COMPONENT)
        word_min, word_max, word_w_min, word_w_max, word_h_min, word_h_max = (
            ACTIVE_ROUND_INTRO_WORD_COMPONENT)
        if ((glyph_min <= count <= glyph_max and
             glyph_w_min <= component_width <= glyph_w_max and
             glyph_h_min <= component_height <= glyph_h_max) or
                (word_min <= count <= word_max and
                 word_w_min <= component_width <= word_w_max and
                 word_h_min <= component_height <= word_h_max)):
            return True
    return False


def active_round_intro_graphic_pixel_marker(
        frame: object, *, active_hud_candidate: object) -> bool | None:
    """Gate the center-pixel marker on the independent active-HUD classifier."""
    if type(active_hud_candidate) is not bool:
        return None
    if not active_hud_candidate:
        return False
    return round_intro_graphic_pixel_marker(frame)


def active_round_readiness_observation_valid(value: object) -> bool:
    return (isinstance(value, dict) and set(value) == {
                "timer_roi_mask", "round_intro_present",
                "round_intro_graphic_present"} and
            active_timer_roi_mask_valid(value.get("timer_roi_mask")) and
            type(value.get("round_intro_present")) is bool and
            type(value.get("round_intro_graphic_present")) is bool)


def active_round_held_frame_step_valid(value: object) -> bool:
    required = {
        "origin_guest_frame_sequence", "pause_target_guest_frame_sequence",
        "pause_confirmed_guest_frame_sequence", "guest_frame_sequence",
        "frame_advance_command", "frame_advance_count",
        "first_guest_frame_sequence", "last_guest_frame_sequence",
    }
    if (not isinstance(value, dict) or set(value) != required or
            value.get("frame_advance_command") != "FRAMEADVANCE" or
            any(type(value.get(key)) is not int for key in (
                "origin_guest_frame_sequence", "pause_target_guest_frame_sequence",
                "pause_confirmed_guest_frame_sequence", "guest_frame_sequence",
                "frame_advance_count", "first_guest_frame_sequence",
                "last_guest_frame_sequence"))):
        return False
    origin = value["origin_guest_frame_sequence"]
    target = value["guest_frame_sequence"]
    pause_target = value["pause_target_guest_frame_sequence"]
    paused = value["pause_confirmed_guest_frame_sequence"]
    count = value["frame_advance_count"]
    return (origin > 0 and target == origin + ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS and
            pause_target == target - MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS and
            pause_target <= paused < target and 1 <= count <=
            MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS and count == target - paused and
            value["first_guest_frame_sequence"] == paused + 1 and
            value["last_guest_frame_sequence"] == target)


def active_round_held_frame_step_matches_capture(
        value: object, guest_sequence: object) -> bool:
    return (active_round_held_frame_step_valid(value) and
            type(guest_sequence) is int and
            value["guest_frame_sequence"] == guest_sequence)


def active_round_readiness_decision(baseline_observation: object,
                                    observation: object) -> str:
    """Use only a substantial timer-ROI pixel change with no intro token."""
    if (not active_round_readiness_observation_valid(baseline_observation) or
            not active_round_readiness_observation_valid(observation)):
        return "invalid"
    if (observation["round_intro_present"] or
            observation["round_intro_graphic_present"]):
        return "wait"
    changed = active_timer_roi_mask_delta(
        baseline_observation["timer_roi_mask"], observation["timer_roi_mask"])
    if changed is None:
        return "invalid"
    return ("ready" if changed >= ACTIVE_TIMER_ROI_MIN_CHANGED_PIXELS
            else "wait")


def active_round_readiness_budget(current_guest_sequence: int,
                                  captures: object, *, audio_window: bool,
                                  polls_remaining: int,
                                  future_capture_elapsed_override_ms: int | None = None,
                                  future_capture_elapsed_overrides_ms: list[int] | None = None
                                  ) -> dict[str, object] | None:
    """Reserve remaining 60-row readiness polls and the fixed active window."""
    if (type(current_guest_sequence) is not int or
            not 1 <= current_guest_sequence <= MAX_GUEST_FRAMES or
            type(audio_window) is not bool or
            type(polls_remaining) is not int or
            not 0 <= polls_remaining <= MAX_ACTIVE_ROUND_READINESS_POLLS):
        return None
    window = AUDIO_WINDOW_FRAMES if audio_window else len(ROUTE_MASKS)
    poll_guest_rows = polls_remaining * MAX_ACTIVE_ROUND_READINESS_PAUSE_ROWS
    required_guest_rows = (current_guest_sequence + poll_guest_rows + window +
                           MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM)
    if required_guest_rows > MAX_GUEST_FRAMES:
        return None
    future_captures = polls_remaining + (0 if audio_window else 1)
    base = capture_frontend_budget(
        required_guest_rows, captures, future_capture_count=future_captures,
        future_capture_elapsed_override_ms=future_capture_elapsed_override_ms,
        future_capture_elapsed_overrides_ms=future_capture_elapsed_overrides_ms)
    if base is None:
        return None
    return {
        **base,
        "policy": ACTIVE_ROUND_READINESS_POLICY,
        "polls_remaining": polls_remaining,
        "poll_guest_rows_reserved": poll_guest_rows,
        "active_window_frames": window,
    }


def active_round_readiness_receipt_valid(
        evidence: object, captures: object, route_rows: object,
        active_input_start_frame: object, *, audio_window: bool) -> bool:
    required_keys = {
        "policy", "status", "baseline_capture_sha256",
        "baseline_guest_frame_sequence", "baseline_video_sequence",
        "baseline_observation", "poll_interval_guest_rows", "max_poll_count",
        "max_guest_rows_per_poll", "polls", "budget_before_poll",
        "earliest_active_input_start_frame", "active_input_start_frame",
        "budget_after_poll",
        "ready_guest_frame_sequence",
    }
    if (not isinstance(evidence, dict) or set(evidence) != required_keys or
            evidence.get("policy") != ACTIVE_ROUND_READINESS_POLICY or
            evidence.get("status") != "ready" or
            evidence.get("poll_interval_guest_rows") !=
                ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS or
            evidence.get("max_poll_count") != MAX_ACTIVE_ROUND_READINESS_POLLS or
            evidence.get("max_guest_rows_per_poll") !=
                MAX_ACTIVE_ROUND_READINESS_PAUSE_ROWS or
            not active_round_readiness_observation_valid(
                evidence.get("baseline_observation")) or
            type(evidence.get("baseline_guest_frame_sequence")) is not int or
            type(evidence.get("baseline_video_sequence")) is not int or
            type(active_input_start_frame) is not int or
            evidence.get("active_input_start_frame") != active_input_start_frame or
            type(evidence.get("ready_guest_frame_sequence")) is not int or
            evidence.get("earliest_active_input_start_frame") !=
                evidence["ready_guest_frame_sequence"] + 1 or
            active_input_start_frame < evidence["earliest_active_input_start_frame"] or
            (not audio_window and
             active_input_start_frame != evidence["earliest_active_input_start_frame"]) or
            not isinstance(captures, list) or not isinstance(route_rows, list)):
        return False
    baseline_capture = next((item for item in captures
                             if isinstance(item, dict) and
                             item.get("stage") == "first-match" and
                             item.get("token") == "active_match"), None)
    readiness_captures = [item for item in captures
                          if isinstance(item, dict) and
                          item.get("stage") == "active-readiness"]
    polls = evidence.get("polls")
    if (not isinstance(baseline_capture, dict) or len(readiness_captures) != 1 or
            not isinstance(polls, list) or len(polls) !=
                MAX_ACTIVE_ROUND_READINESS_POLLS):
        return False
    baseline_binding = baseline_capture.get("binding")
    baseline_sequence = (baseline_binding.get("guest_frame_sequence")
                         if isinstance(baseline_binding, dict) else None)
    baseline_video = (baseline_binding.get("successful_video_interval")
                      if isinstance(baseline_binding, dict) else None)
    baseline_observation = baseline_capture.get("round_readiness")
    if (baseline_sequence != evidence.get("baseline_guest_frame_sequence") or
            not isinstance(baseline_video, list) or len(baseline_video) != 2 or
            baseline_video[1] != evidence.get("baseline_video_sequence") or
            baseline_capture.get("sha256") !=
                evidence.get("baseline_capture_sha256") or
            baseline_observation != evidence.get("baseline_observation") or
            not active_round_readiness_observation_valid(baseline_observation)):
        return False
    poll = polls[0]
    capture = readiness_captures[0]
    binding = capture.get("binding")
    sequence = binding.get("guest_frame_sequence") if isinstance(binding, dict) else None
    video_interval = (binding.get("successful_video_interval")
                      if isinstance(binding, dict) else None)
    observation = capture.get("round_readiness")
    if (not isinstance(poll, dict) or set(poll) != {
            "guest_frame_sequence", "video_sequence", "capture_sha256",
            "observation", "neutral_guest_rows", "budget"} or
            capture.get("token") != "active_match" or
            sequence != evidence.get("ready_guest_frame_sequence") or
            not isinstance(video_interval, list) or len(video_interval) != 2 or
            poll.get("guest_frame_sequence") != sequence or
            poll.get("video_sequence") != video_interval[1] or
            poll.get("capture_sha256") != capture.get("sha256") or
            poll.get("observation") != observation or
            not active_round_readiness_observation_valid(observation) or
            poll.get("neutral_guest_rows") != sequence - baseline_sequence or
            type(poll.get("neutral_guest_rows")) is not int or
            poll["neutral_guest_rows"] != ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS or
            active_round_readiness_decision(
                baseline_observation, observation) != "ready"):
        return False
    if (sequence != baseline_sequence + ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS or
            sequence > len(route_rows) or baseline_sequence >= sequence or
            any(not isinstance(row, dict) or
                row.get("sequence") != baseline_sequence + index + 1 or
                row.get("sampled_mask") != 0
                for index, row in enumerate(
                    route_rows[baseline_sequence:sequence]))):
        return False
    if type(active_input_start_frame) is not int or active_input_start_frame <= sequence:
        return False
    alignment_rows = route_rows[sequence:active_input_start_frame - 1]
    if (len(alignment_rows) != active_input_start_frame - sequence - 1 or
            any(not isinstance(row, dict) or
                row.get("sequence") != sequence + index + 1 or
                row.get("sampled_mask") != 0
                for index, row in enumerate(alignment_rows))):
        return False
    readiness_index = next(index for index, item in enumerate(captures)
                            if item is capture)
    baseline_index = next(index for index, item in enumerate(captures)
                          if item is baseline_capture)
    if (readiness_index != baseline_index + 1 or
            type(baseline_capture.get("capture_frontend_elapsed_ms")) is not int or
            type(capture.get("capture_frontend_elapsed_ms")) is not int):
        return False
    prefix = captures[:readiness_index]
    before_poll_capture_reserves = (
        [ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS]
        if audio_window else
        [ACTIVE_READINESS_CAPTURE_RESERVE_MS,
         ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS])
    expected_after_budget = active_round_readiness_budget(
        sequence, captures[:readiness_index + 1], audio_window=audio_window,
        polls_remaining=0,
        future_capture_elapsed_overrides_ms=(
            [] if audio_window else [ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]))
    expected_budget = active_round_readiness_budget(
        baseline_sequence, prefix, audio_window=audio_window,
        polls_remaining=MAX_ACTIVE_ROUND_READINESS_POLLS,
        future_capture_elapsed_overrides_ms=before_poll_capture_reserves)
    return (expected_budget is not None and expected_budget.get("fits") is True and
            evidence.get("budget_before_poll") == expected_budget and
            poll.get("budget") == expected_budget and
            expected_after_budget is not None and
            expected_after_budget.get("fits") is True and
            evidence.get("budget_after_poll") == expected_after_budget)


def first_match_capture_plan_from_rows(smoke, log: Path,
                                       audio_frame_log: RouteAudioFrameLog | None,
                                       p2_confirm_guest_sequence: int, *,
                                       audio_window: bool
                                       ) -> tuple[list[dict[str, object]],
                                                  dict[str, int] | None]:
    """Plan against the log refreshed after the P2 screenshot/resume boundary."""
    rows = read_route_rows(smoke, log, audio_frame_log)
    return rows, first_match_capture_plan(
        p2_confirm_guest_sequence, len(rows), audio_window=audio_window)


def reused_p2_confirmation_requires_alignment(audio_variant: str | None,
                                              selector_parent_replay: bool) -> bool:
    """Both current selector-parent replay and audio replay share the P2 image row."""
    return audio_variant is not None or selector_parent_replay


def current_active_hud_observer_required(audio_variant: str | None,
                                        selector_parent_replay: bool) -> bool:
    """Reused selector evidence still needs a fresh current active-HUD observer."""
    return audio_variant is not None or selector_parent_replay


def align_reused_p2_confirmation_row(
        smoke, keys, collector, log: Path, process, target_guest_sequence: int,
        selector_route_paused: bool, deadline: float,
        audio_frame_log: RouteAudioFrameLog | None = None
        ) -> list[dict[str, object]]:
    """Align paused replay to the reused Task-01 P2-confirm image row."""
    if (type(selector_route_paused) is not bool or not selector_route_paused or
            type(target_guest_sequence) is not int or
            not 2 <= target_guest_sequence <= MAX_GUEST_FRAMES):
        raise QualificationError(
            "schedule", "task01-p2-confirmation-row-alignment-invalid")
    rows = read_route_rows(smoke, log, audio_frame_log)
    if (not rows or rows[-1].get("sequence") != len(rows) or
            rows[-1].get("sampled_mask") != 0):
        raise QualificationError(
            "schedule", "task01-p2-confirmation-row-alignment-invalid")
    if len(rows) > target_guest_sequence:
        raise QualificationError("schedule", "task01-p2-confirmation-row-missed")
    if len(rows) < target_guest_sequence:
        rows = frame_step_paused_neutral_to(
            smoke, keys, collector, log, process, target_guest_sequence,
            deadline, audio_frame_log)
    if (len(rows) != target_guest_sequence or
            rows[-1].get("sequence") != target_guest_sequence or
            rows[-1].get("sampled_mask") != 0):
        raise QualificationError(
            "schedule", "task01-p2-confirmation-row-alignment-invalid")
    return rows


def align_audio_reused_parent_baseline(
        smoke, keys, collector, log: Path, process,
        p2_confirmation_guest_sequence: int, baseline_guest_sequence: int,
        selector_route_paused: bool, deadline: float,
        audio_frame_log: RouteAudioFrameLog | None = None
        ) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Pause at the exact reused Task-01 baseline row, failing closed on drift."""
    if (type(selector_route_paused) is not bool or selector_route_paused or
            type(p2_confirmation_guest_sequence) is not int or
            type(baseline_guest_sequence) is not int or
            not 1 <= p2_confirmation_guest_sequence < baseline_guest_sequence <=
            MAX_GUEST_FRAMES):
        raise QualificationError("schedule", "task01-parent-baseline-alignment-invalid")
    rows = read_route_rows(smoke, log, audio_frame_log)
    if (not rows or rows[-1].get("sequence") != len(rows) or
            rows[-1].get("sampled_mask") != 0 or len(rows) >= baseline_guest_sequence):
        raise QualificationError("schedule", "task01-parent-baseline-alignment-invalid")
    alignment_start = len(rows) + 1
    pause_target = (baseline_guest_sequence -
                    MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS - 1)
    if pause_target < len(rows):
        raise QualificationError("schedule", "task01-parent-baseline-row-missed")
    before_wait = len(rows)
    if len(rows) < pause_target:
        rows = wait_rows(smoke, log, process, collector, pause_target,
                         deadline, audio_frame_log)
    if (len(rows) < pause_target or
            any(row.get("sampled_mask") != 0 for row in rows[before_wait:])):
        raise QualificationError("schedule", "task01-parent-baseline-neutral-wait-invalid")
    initial_count = len(rows)
    initial_video = latest_successful_video_sequence(collector)
    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
    try:
        pause_video, paused_rows = wait_for_route_capture_pause(
            smoke, collector, log, process, deadline, initial_video,
            initial_count, audio_frame_log)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage,
                                 "task01-parent-baseline-pause-failed") from error
    pause_sequence = int(paused_rows[-1]["sequence"])
    if (pause_sequence > baseline_guest_sequence - 1 or
            pause_sequence - initial_count > MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS or
            any(row.get("sampled_mask") != 0
                for row in paused_rows[before_wait:])):
        raise QualificationError("schedule", "task01-parent-baseline-pause-late")
    rows = paused_rows
    first_step = pause_sequence + 1
    while len(rows) < baseline_guest_sequence:
        expected = len(rows) + 1
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, 0, deadline, audio_frame_log)
        if (len(rows) != expected or rows[-1].get("sequence") != expected or
                rows[-1].get("sampled_mask") != 0):
            raise QualificationError("schedule", "task01-parent-baseline-frame-step-invalid")
    if (len(rows) != baseline_guest_sequence or
            rows[-1].get("sequence") != baseline_guest_sequence or
            rows[-1].get("sampled_mask") != 0 or
            any(row.get("sequence") != alignment_start + index or
                row.get("sampled_mask") != 0
                for index, row in enumerate(rows[alignment_start - 1:]))):
        raise QualificationError("schedule", "task01-parent-baseline-alignment-invalid")
    return rows, {
        "policy": TASK01_PARENT_BASELINE_READINESS_POLICY,
        "p2_confirmation_guest_sequence": p2_confirmation_guest_sequence,
        "alignment_start_guest_sequence": alignment_start,
        "parent_baseline_guest_sequence": baseline_guest_sequence,
        "pause_target_guest_sequence": pause_target,
        "pause_confirmed_guest_sequence": pause_sequence,
        "pause_confirmed_video_sequence": pause_video,
        "frame_advance_command": "FRAMEADVANCE",
        "frame_advance_count": baseline_guest_sequence - pause_sequence,
        "first_frame_advance_guest_sequence": first_step,
        "last_frame_advance_guest_sequence": baseline_guest_sequence,
        "neutral_guest_rows": baseline_guest_sequence - alignment_start + 1,
        "guest_rows_neutral": True,
        "paused_at_parent_baseline": True,
    }


def task01_parent_baseline_alignment_valid(
        evidence: object, captures: object, route_rows: object,
        selector_inputs: object, active_input_start_frame: object) -> bool:
    """Validate the exact neutral child rows used to reach the reused baseline."""
    required = {
        "policy", "p2_confirmation_guest_sequence",
        "alignment_start_guest_sequence", "parent_baseline_guest_sequence",
        "pause_target_guest_sequence", "pause_confirmed_guest_sequence",
        "pause_confirmed_video_sequence", "frame_advance_command",
        "frame_advance_count", "first_frame_advance_guest_sequence",
        "last_frame_advance_guest_sequence", "neutral_guest_rows",
        "guest_rows_neutral", "paused_at_parent_baseline",
    }
    if (not isinstance(evidence, dict) or set(evidence) != required or
            evidence.get("policy") != TASK01_PARENT_BASELINE_READINESS_POLICY or
            evidence.get("frame_advance_command") != "FRAMEADVANCE" or
            evidence.get("guest_rows_neutral") is not True or
            evidence.get("paused_at_parent_baseline") is not True or
            not isinstance(captures, list) or not isinstance(route_rows, list) or
            not isinstance(selector_inputs, list) or not selector_inputs or
            type(active_input_start_frame) is not int):
        return False
    baseline = next((item for item in captures
                     if isinstance(item, dict) and
                     item.get("stage") == "first-match" and
                     item.get("token") == "active_match"), None)
    p2 = next((item for item in captures
               if isinstance(item, dict) and
               item.get("stage") == "p2-confirmed-character-selection" and
               item.get("token") == "two_player_character_select"), None)
    readiness = next((item for item in captures
                      if isinstance(item, dict) and
                      item.get("stage") == "active-readiness" and
                      item.get("token") == "active_match"), None)
    baseline_binding = baseline.get("binding") if isinstance(baseline, dict) else None
    p2_binding = p2.get("binding") if isinstance(p2, dict) else None
    ready_binding = readiness.get("binding") if isinstance(readiness, dict) else None
    baseline_sequence = (baseline_binding.get("guest_frame_sequence")
                         if isinstance(baseline_binding, dict) else None)
    p2_sequence = (p2_binding.get("guest_frame_sequence")
                   if isinstance(p2_binding, dict) else None)
    ready_sequence = (ready_binding.get("guest_frame_sequence")
                      if isinstance(ready_binding, dict) else None)
    last_event = selector_inputs[-1]
    if not isinstance(last_event, dict):
        return False
    event_end = last_event.get("guest_frame_end")
    start = evidence.get("alignment_start_guest_sequence")
    pause_target = evidence.get("pause_target_guest_sequence")
    pause_sequence = evidence.get("pause_confirmed_guest_sequence")
    advance_count = evidence.get("frame_advance_count")
    neutral_count = evidence.get("neutral_guest_rows")
    video_sequence = evidence.get("pause_confirmed_video_sequence")
    if (type(baseline_sequence) is not int or type(p2_sequence) is not int or
            type(ready_sequence) is not int or type(event_end) is not int or
            type(start) is not int or type(pause_target) is not int or
            type(pause_sequence) is not int or type(advance_count) is not int or
            type(neutral_count) is not int or type(video_sequence) is not int or
            evidence.get("parent_baseline_guest_sequence") != baseline_sequence or
            evidence.get("p2_confirmation_guest_sequence") != p2_sequence or
            ready_sequence != baseline_sequence + ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS or
            active_input_start_frame != ready_sequence + 1 or
            start != event_end + 1 or baseline_sequence <= event_end or
            pause_target != baseline_sequence - MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS - 1 or
            not pause_target <= pause_sequence < baseline_sequence or
            pause_sequence - pause_target > MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS or
            advance_count != baseline_sequence - pause_sequence or
            not 1 <= advance_count <= MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS or
            evidence.get("first_frame_advance_guest_sequence") != pause_sequence + 1 or
            evidence.get("last_frame_advance_guest_sequence") != baseline_sequence or
            neutral_count != baseline_sequence - start + 1 or
            video_sequence <= 0 or baseline_sequence > len(route_rows) or
            any(not isinstance(row, dict) or
                row.get("sequence") != start + index or
                row.get("sampled_mask") != 0
                for index, row in enumerate(route_rows[start - 1:baseline_sequence]))):
        return False
    return True


def selector_replay_uses_bound_timeline(audio_variant: object,
                                        selector_parent_replay: object) -> bool:
    """Both audio and selector-parent routes must sample the frozen event rows."""
    return (audio_variant in {"action", "omission"} or
            selector_parent_replay is True)


def first_match_fallback_target_guest_sequence(
        first_capture_guest_sequence: int, current_guest_rows: int, *,
        audio_window: bool, capture_attempts: int,
        active_match_accepted: bool = False) -> int | None:
    """Return the sole +60 neutral fallback if the full window still fits."""
    if (type(active_match_accepted) is not bool or active_match_accepted or
            type(capture_attempts) is not int or capture_attempts != 1):
        return None
    if (type(first_capture_guest_sequence) is not int or
            type(current_guest_rows) is not int or
            type(audio_window) is not bool or
            first_capture_guest_sequence <= 0 or
            current_guest_rows < first_capture_guest_sequence or
            current_guest_rows > MAX_GUEST_FRAMES):
        return None
    target = (first_capture_guest_sequence +
              FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS)
    required_window = AUDIO_WINDOW_FRAMES if audio_window else len(ROUTE_MASKS)
    latest_capture = target + MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS
    if (target <= current_guest_rows or
            latest_capture + required_window + MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM >
            MAX_GUEST_FRAMES):
        return None
    return target


def route_frame_budget_observation(guest_rows_completed: int | None,
                                   captures: object = None
                                   ) -> dict[str, int | None]:
    """Record guest rows against the separately fixed frontend ceiling.

    The gap is a ceiling-minus-guest comparison, not an independent count of
    RetroArch main-loop iterations.
    """
    if (type(guest_rows_completed) is not int or guest_rows_completed < 0 or
            guest_rows_completed > MAX_GUEST_FRAMES):
        guest_rows_completed = None
    capture_elapsed_ms = None
    capture_frontend_frames = None
    if (isinstance(captures, list) and
            all(isinstance(item, dict) and
                type(item.get("capture_frontend_elapsed_ms")) is int and
                item["capture_frontend_elapsed_ms"] >= 0 for item in captures)):
        capture_elapsed_ms = sum(item["capture_frontend_elapsed_ms"]
                                 for item in captures)
        capture_frontend_frames = math.ceil(
            capture_elapsed_ms * FRONTEND_FRAME_RATE_ESTIMATE_HZ / 1000)
    return {
        "guest_rows_completed": guest_rows_completed,
        "frontend_frame_ceiling": MAX_FRONTEND_FRAMES,
        "frontend_ceiling_minus_guest_rows": (
            MAX_FRONTEND_FRAMES - guest_rows_completed
            if guest_rows_completed is not None else None),
        "capture_frontend_elapsed_ms": capture_elapsed_ms,
        "estimated_frontend_capture_frames": capture_frontend_frames,
    }


class SelectorDiscoveryComplete(Exception):
    """Internal control flow after preserving the bounded selector capture."""


def _audio_run_window(run: object, expected_masks: tuple[int, ...]
                      ) -> tuple[dict[str, object], list[int], bytes]:
    if not isinstance(run, dict) or run.get("status") != "pass" or run.get("route_id") != ROUTE_ID:
        raise QualificationError("audio", "matched-route-evidence-invalid")
    identity = run.get("identity")
    window = run.get("window")
    if not isinstance(identity, dict) or not identity or not isinstance(window, dict):
        raise QualificationError("audio", "matched-route-evidence-invalid")
    start = window.get("start_guest_frame")
    rows = window.get("input_rows")
    if (type(start) is not int or start < 1 or
            start + AUDIO_WINDOW_FRAMES - 1 > MAX_GUEST_FRAMES or
            window.get("frames") != AUDIO_WINDOW_FRAMES or
            not isinstance(rows, list) or len(rows) != AUDIO_WINDOW_FRAMES):
        raise QualificationError("audio", "audio-window-frame-alignment-invalid")
    expected_sequence = list(range(start, start + AUDIO_WINDOW_FRAMES))
    sequences: list[int] = []
    masks: list[int] = []
    audio_counts: list[int] = []
    for row in rows:
        if (not isinstance(row, dict) or
                set(row) != {"sequence", "sampled_mask", "audio_frames"} or
                type(row.get("sequence")) is not int or
                type(row.get("sampled_mask")) is not int or
                type(row.get("audio_frames")) is not int or
                not 1 <= row["audio_frames"] <= 812):
            raise QualificationError("audio", "audio-window-frame-alignment-invalid")
        sequences.append(row["sequence"])
        masks.append(row["sampled_mask"])
        audio_counts.append(row["audio_frames"])
    if sequences != expected_sequence or masks != list(expected_masks):
        raise QualificationError("audio", "audio-window-input-sequence-invalid")
    if (window.get("format") != AUDIO_PCM_FORMAT or
            window.get("sample_rate_hz") != AUDIO_SAMPLE_RATE_HZ or
            window.get("channels") != 2 or window.get("sample_width_bytes") != 2 or
            type(window.get("sample_frames")) is not int or
            window["sample_frames"] != sum(audio_counts) or
            not isinstance(window.get("pcm"), bytes) or
            len(window["pcm"]) != window["sample_frames"] * 4):
        raise QualificationError("audio", "audio-window-sample-count-or-encoding-invalid")
    return identity, audio_counts, window["pcm"]


def _pcm_metrics(pcm: bytes) -> dict[str, object]:
    if not pcm or len(pcm) % 2:
        raise QualificationError("audio", "audio-window-sample-count-or-encoding-invalid")
    nonzero = 0
    peak = 0
    sum_squares = 0
    samples = 0
    for (value,) in struct.iter_unpack("<h", pcm):
        magnitude = abs(value)
        nonzero += int(value != 0)
        peak = max(peak, magnitude)
        sum_squares += value * value
        samples += 1
    if samples == 0:
        raise QualificationError("audio", "audio-window-sample-count-or-encoding-invalid")
    return {"sample_values": samples, "nonzero_samples": nonzero,
            "peak_sample": peak, "rms": math.sqrt(sum_squares / samples),
            "pcm_sha256": hashlib.sha256(pcm).hexdigest()}


def compare_callback_pcm_windows(action: object, omission: object) -> dict[str, object]:
    """Compare exact 120-frame callback PCM windows for one A and its omission."""
    action_masks = tuple([0x20] * 8 + [0, 0x40] + [0] * 110)
    omission_masks = tuple([0x20] * 8 + [0] * 112)
    action_identity, action_counts, action_pcm = _audio_run_window(action, action_masks)
    omission_identity, omission_counts, omission_pcm = _audio_run_window(
        omission, omission_masks)
    if action_identity != omission_identity:
        raise QualificationError("audio", "matched-route-identity-differs")
    prefix_frames = AUDIO_ACTION_FRAME - 1
    suffix_first = AUDIO_ACTION_FRAME
    suffix_end = AUDIO_ACTION_FRAME + AUDIO_POST_ACTION_FRAMES
    block_totals_match = all(
        sum(action_counts[index:index + AUDIO_BLOCK_FRAMES]) ==
        sum(omission_counts[index:index + AUDIO_BLOCK_FRAMES])
        for index in range(0, AUDIO_WINDOW_FRAMES, AUDIO_BLOCK_FRAMES))
    prefix_sample_counts_match = (
        sum(action_counts[:prefix_frames]) ==
        sum(omission_counts[:prefix_frames]))
    suffix_sample_counts_match = (
        sum(action_counts[suffix_first:suffix_end]) ==
        sum(omission_counts[suffix_first:suffix_end]))
    if (len(action_counts) != len(omission_counts) or
            sum(action_counts) != sum(omission_counts) or
            not prefix_sample_counts_match or
            not suffix_sample_counts_match or
            not block_totals_match):
        raise QualificationError("audio", "matched-route-sample-counts-differ")

    def pcm_range(pcm: bytes, counts: list[int],
                  first_frame: int, end_frame: int) -> bytes:
        start = sum(counts[:first_frame]) * 4
        end = sum(counts[:end_frame]) * 4
        return pcm[start:end]

    action_prefix = pcm_range(action_pcm, action_counts, 0, prefix_frames)
    omission_prefix = pcm_range(omission_pcm, omission_counts, 0, prefix_frames)
    action_suffix = pcm_range(action_pcm, action_counts, suffix_first, suffix_end)
    omission_suffix = pcm_range(omission_pcm, omission_counts, suffix_first, suffix_end)
    if not action_prefix or action_prefix != omission_prefix:
        raise QualificationError("audio", "pre-action-callback-prefix-differs")
    action_suffix_metrics = _pcm_metrics(action_suffix)
    omission_suffix_metrics = _pcm_metrics(omission_suffix)
    if (action_suffix == omission_suffix or
            action_suffix_metrics["nonzero_samples"] == 0 or
            omission_suffix_metrics["nonzero_samples"] == 0):
        raise QualificationError("audio", "action-omission-callback-suffix-not-different")

    run_stats: dict[str, dict[str, object]] = {}
    block_pairs = []
    for label, counts, pcm in (("action", action_counts, action_pcm),
                               ("omission", omission_counts, omission_pcm)):
        blocks = []
        for index in range(0, AUDIO_WINDOW_FRAMES, AUDIO_BLOCK_FRAMES):
            block = pcm_range(pcm, counts, index, index + AUDIO_BLOCK_FRAMES)
            stats = _pcm_metrics(block)
            if stats["nonzero_samples"] == 0:
                raise QualificationError("audio", "active-match-music-block-is-empty")
            stats.update(guest_frame_start=index + 1,
                         guest_frame_end=index + AUDIO_BLOCK_FRAMES)
            blocks.append(stats)
        run_stats[label] = {"sample_frames": sum(counts),
                            "pcm_sha256": hashlib.sha256(pcm).hexdigest(),
                            "nonzero_samples": _pcm_metrics(pcm)["nonzero_samples"],
                            "peak_sample": _pcm_metrics(pcm)["peak_sample"],
                            "rms": _pcm_metrics(pcm)["rms"],
                            "music_blocks": blocks}
    for index in range(4):
        block_pairs.append({"guest_frame_start": index * AUDIO_BLOCK_FRAMES + 1,
                            "guest_frame_end": (index + 1) * AUDIO_BLOCK_FRAMES,
                            "action_nonzero_samples": run_stats["action"]["music_blocks"][index]["nonzero_samples"],
                            "omission_nonzero_samples": run_stats["omission"]["music_blocks"][index]["nonzero_samples"]})
    return {
        "status": "pass", "window_guest_frames": AUDIO_WINDOW_FRAMES,
        "sample_frames_per_run": sum(action_counts),
        "sample_count_alignment": {
            "policy": "prefix-block-suffix-window",
            "per_row_counts_equal": action_counts == omission_counts,
            "different_guest_rows": [
                index + 1 for index, (action_count, omission_count) in
                enumerate(zip(action_counts, omission_counts))
                if action_count != omission_count],
            "prefix_sample_frames": sum(action_counts[:prefix_frames]),
            "block_sample_frames": [
                sum(action_counts[index:index + AUDIO_BLOCK_FRAMES])
                for index in range(0, AUDIO_WINDOW_FRAMES, AUDIO_BLOCK_FRAMES)],
            "action_suffix_sample_frames":
                sum(action_counts[suffix_first:suffix_end]),
            "window_sample_frames": sum(action_counts),
        },
        "prefix_guest_frames": prefix_frames,
        "pre_action_prefix_equal": True,
        "pre_action_prefix_sha256": hashlib.sha256(action_prefix).hexdigest(),
        "post_action_guest_frames": AUDIO_POST_ACTION_FRAMES,
        "post_action_suffix_differs": True,
        "action_suffix": action_suffix_metrics,
        "omission_suffix": omission_suffix_metrics,
        "music_blocks": block_pairs, "runs": run_stats,
    }


def audio_active_input_masks(variant: str) -> tuple[int, ...]:
    if variant not in {"action", "omission"}:
        raise QualificationError("audio", "matched-route-variant-invalid")
    button = 0x40 if variant == "action" else 0
    return tuple([0x20] * 8 + [0, button] + [0] * 110)


def write_private_bytes_noreplace(path: Path, payload: bytes) -> None:
    if path.exists() or path.is_symlink() or not isinstance(payload, bytes):
        raise QualificationError("audio", "private-audio-window-not-fresh")
    temporary = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex)
    descriptor = -1
    try:
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                             BINARY_FLAGS, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            descriptor = -1
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
        temporary.unlink()
    except OSError as error:
        if descriptor >= 0:
            os.close(descriptor)
        temporary.unlink(missing_ok=True)
        raise QualificationError("audio", "private-audio-window-write-failed") from error


def capture_audio_window(smoke, captures: Path, audio_restart_dir: Path,
                         run_output_root: Path, pair_output_root: Path,
                         work: Path, started_ns: int,
                         frame_rows: list[dict[str, object]], start_guest_frame: int
                         ) -> tuple[dict[str, object], dict[str, object]]:
    if (type(start_guest_frame) is not int or start_guest_frame < 1 or
            len(frame_rows) < start_guest_frame + AUDIO_WINDOW_FRAMES - 1):
        raise QualificationError("audio", "audio-window-frame-alignment-invalid")
    complete_rows = frame_rows[:]
    if any(row.get("sequence") != index for index, row in enumerate(complete_rows, 1)):
        raise QualificationError("audio", "audio-frame-log-sequence-invalid")
    selected = smoke.select_frontend_audio_recording(
        captures, started_ns=started_ns, finished_ns=time.time_ns(),
        restart_directory=audio_restart_dir, include_internal_path=True)
    recording_path = selected.pop("recording_path", None)
    owner = selected.pop("recording_owner", None)
    if (not isinstance(recording_path, Path) or
            owner not in {"capture_directory", "restart_directory"}):
        raise QualificationError("audio", "frontend-audio-recording-selection-invalid")
    recording_owner = captures if owner == "capture_directory" else audio_restart_dir
    source_recording_sha = selected.get("recording_sha256")
    pcm = smoke.extract_frontend_audio_pcm(
        recording_path, owned_directory=recording_owner,
        started_ns=started_ns, finished_ns=selected["capture_finished_ns"],
        expected_capture=selected)
    if owner == "restart_directory":
        try:
            source_bytes = smoke.read_private_regular_file(
                recording_path, AUDIO_CAPTURE_MAX_BYTES)
        except smoke.SmokeBlocked as error:
            raise QualificationError("audio", "frontend-audio-recording-invalid") from error
        if hashlib.sha256(source_bytes).hexdigest() != source_recording_sha:
            raise QualificationError("audio", "frontend-audio-recording-identity-changed")
        preserved_path = captures / "frontend-audio-restart-preserved.wav"
        # The copy is new by construction (no-replace write); the window only
        # rejects a pre-existing file, so keep a one-second margin for hosts
        # whose filesystem timestamp tick is coarser than time.time_ns().
        copied_started_ns = time.time_ns() - 1_000_000_000
        write_private_bytes_noreplace(preserved_path, source_bytes)
        copied_finished_ns = time.time_ns() + 1_000_000_000
        try:
            preserved_bytes = smoke.read_private_regular_file(
                preserved_path, AUDIO_CAPTURE_MAX_BYTES)
            preserved = smoke.parse_frontend_audio_capture(
                preserved_path, owned_directory=captures,
                started_ns=copied_started_ns, finished_ns=copied_finished_ns)
        except smoke.SmokeBlocked as error:
            raise QualificationError("audio", "frontend-audio-preserved-copy-invalid") from error
        if (preserved_bytes != source_bytes or
                preserved["recording_sha256"] != source_recording_sha):
            raise QualificationError("audio", "frontend-audio-preserved-copy-mismatch")
        pcm_copy = smoke.extract_frontend_audio_pcm(
            preserved_path, owned_directory=captures,
            started_ns=copied_started_ns, finished_ns=copied_finished_ns,
            expected_capture=preserved)
        if pcm_copy != pcm:
            raise QualificationError("audio", "frontend-audio-preserved-copy-mismatch")
        preserved["startup_empty_recordings"] = selected["startup_empty_recordings"]
        selected = preserved
        recording_path = preserved_path
        recording_owner = captures
    try:
        recording_relative = recording_path.resolve(strict=True).relative_to(
            pair_output_root.resolve(strict=True)).as_posix()
    except (OSError, ValueError) as error:
        raise QualificationError("audio", "frontend-audio-recording-outside-output") from error
    if selected["sample_frames"] != sum(int(row["audio_frames"]) for row in complete_rows):
        raise QualificationError("audio", "recorded-pcm-count-does-not-match-frame-log")
    start_index = start_guest_frame - 1
    window_rows = complete_rows[start_index:start_index + AUDIO_WINDOW_FRAMES]
    if len(window_rows) != AUDIO_WINDOW_FRAMES:
        raise QualificationError("audio", "audio-window-frame-alignment-invalid")
    prefix_samples = sum(int(row["audio_frames"]) for row in complete_rows[:start_index])
    sample_frames = sum(int(row["audio_frames"]) for row in window_rows)
    byte_start = prefix_samples * 4
    byte_end = (prefix_samples + sample_frames) * 4
    window_pcm = pcm[byte_start:byte_end]
    if len(window_pcm) != sample_frames * 4:
        raise QualificationError("audio", "audio-window-sample-count-or-encoding-invalid")
    pcm_path = work / "audio-window.pcm"
    write_private_bytes_noreplace(pcm_path, window_pcm)
    try:
        pcm_relative = pcm_path.resolve(strict=True).relative_to(
            run_output_root.resolve(strict=True)).as_posix()
    except (OSError, ValueError) as error:
        raise QualificationError("audio", "private-audio-window-outside-output") from error
    projected_rows = [{"sequence": int(row["sequence"]),
                       "sampled_mask": int(row["sampled_mask"]),
                       "audio_frames": int(row["audio_frames"])}
                      for row in window_rows]
    window = {
        "start_guest_frame": start_guest_frame, "frames": AUDIO_WINDOW_FRAMES,
        "input_rows": projected_rows, "format": AUDIO_PCM_FORMAT,
        "sample_rate_hz": AUDIO_SAMPLE_RATE_HZ, "channels": 2,
        "sample_width_bytes": 2, "sample_offset_frames": prefix_samples,
        "frame_advance_count": AUDIO_WINDOW_FRAMES,
        "paused_capture_guest_frame_sequence": start_guest_frame + len(ROUTE_MASKS) - 1,
        "sample_frames": sample_frames, "pcm_bytes": len(window_pcm),
        "pcm_sha256": hashlib.sha256(window_pcm).hexdigest(),
        "pcm_relative_path": pcm_relative,
    }
    recording = {key: selected[key] for key in (
        "container", "stage", "format", "sample_rate_hz", "channels",
        "sample_width_bytes", "sample_frames", "pcm_bytes", "pcm_sha256",
        "recording_sha256", "capture_bytes", "capture_started_ns",
        "capture_finished_ns", "capture_mtime_ns", "nonzero_samples",
        "peak_sample", "startup_empty_recordings")}
    recording["source_recording_owner"] = owner
    recording["source_recording_sha256"] = source_recording_sha
    recording["relative_path"] = recording_relative
    return window, recording


def finalize_paused_audio_recording(smoke, keys, collector, log: Path, process,
                                    audio_frame_log: RouteAudioFrameLog | None,
                                    expected_guest_frame: int,
                                    deadline: float) -> dict[str, object]:
    """Close RetroArch at the paused window boundary so its WAV header is final."""
    if type(expected_guest_frame) is not int or not 1 <= expected_guest_frame <= MAX_GUEST_FRAMES:
        raise QualificationError("audio-capture", "audio-window-final-frame-invalid")
    before = read_route_rows(smoke, log, audio_frame_log)
    if (len(before) != expected_guest_frame or not before or
            before[-1].get("sequence") != expected_guest_frame or
            before[-1].get("sampled_mask") != 0):
        raise QualificationError("audio-capture", "audio-window-final-row-not-neutral")
    route_time_remaining(deadline)
    try:
        keys.set_mask(0)
        process._glueyneo_cleanup_command_allowed = True
        result = smoke.send_frontend_stdin_command(process, "QUIT")
        if result.get("bytes_written") != len(b"QUIT\n"):
            raise QualificationError(
                "audio-capture", "frontend-audio-recording-quit-command-invalid")
        if smoke.reap_frontend(process, min(8.0, route_time_remaining(deadline))) != 0:
            raise QualificationError(
                "audio-capture", "frontend-audio-recording-finalization-failed")
    except smoke.SmokeBlocked as error:
        raise QualificationError("audio-capture", "frontend-audio-recording-finalization-failed") from error
    if not smoke.frontend_exited(process):
        raise QualificationError("audio-capture", "frontend-audio-recording-did-not-exit")
    exit_code = frontend_return_code(process)
    if exit_code != 0:
        raise QualificationError("audio-capture", "frontend-audio-recording-exit-failed")
    after = read_route_rows(smoke, log, audio_frame_log)
    if after != before:
        raise QualificationError("audio-capture", "guest-frame-advanced-during-recording-finalization")
    return {
        "guest_frame_sequence": expected_guest_frame,
        "guest_row_count": len(after), "frontend_exit_code": exit_code,
        "shutdown_command": "QUIT", "guest_rows_unchanged": True,
    }


def validate_selector_discovery_contract(receipt: dict[str, object]) -> None:
    """Require a fresh P2 selector capture and prove discovery sent no confirm."""
    rows = receipt.get("selector_inputs")
    captures = receipt.get("captures")
    discovery = receipt.get("discovery")
    selector = next((row for row in captures if isinstance(row, dict) and
                     row.get("stage") == "two-player-character-selection"), None) \
        if isinstance(captures, list) else None
    phases = ([row.get("phase") for row in rows if isinstance(row, dict)]
              if isinstance(rows, list) else [])
    masks = ([row.get("mask") for row in rows if isinstance(row, dict)]
             if isinstance(rows, list) else [])
    frame_values = ([row.get("guest_frame_start") for row in rows
                     if isinstance(row, dict)] if isinstance(rows, list) else [])
    if (receipt.get("schema") != DISCOVERY_RECEIPT_SCHEMA or
            receipt.get("mode") != "selector-discovery" or
            receipt.get("status") != "discovered" or
            phases != list(DISCOVERY_SELECTOR_PHASES) or
            masks != list(DISCOVERY_SELECTOR_MASKS) or
            len(frame_values) != len(DISCOVERY_SELECTOR_PHASES) or
            any(type(frame) is not int or frame < 1 for frame in frame_values) or
            any(previous >= current for previous, current in
                zip(frame_values, frame_values[1:])) or
            any(row.get("frames") != 1 or
                row.get("guest_frame_end") != row.get("guest_frame_start")
                for row in rows if isinstance(row, dict)) or
            not isinstance(discovery, dict) or
            discovery.get("status") != "awaiting-private-cursor-review" or
            not isinstance(selector, dict) or
            selector.get("token") != "two_player_character_select" or
            not selector_cursor_evidence_valid(selector) or
            discovery.get("selector_capture_sha256") != selector.get("sha256") or
            receipt.get("guest_frames", 0) < frame_values[-1] or
            receipt.get("guest_frames", MAX_GUEST_FRAMES + 1) > MAX_GUEST_FRAMES or
            receipt.get("ordered_checkpoints", [])[-1:] !=
                ["two_player_selector_capture"] or
            any(phase in phases for phase in
                ("confirm-moriya", "confirm-moriya-release",
                 "confirm-kaede", "confirm-kaede-release"))):
        raise QualificationError("receipt", "selector-discovery-contract-invalid")


def load_smoke():
    import importlib.util

    path = ROOT / "tests/libretro/retroarch_smoke.py"
    spec = importlib.util.spec_from_file_location("glueyneo_lb2_retroarch_smoke", path)
    if spec is None or spec.loader is None:
        raise QualificationError("preflight", "frontend-observer-unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def frame_step_config_valid(text: str) -> bool:
    """Require private stdin commands while keeping UDP/network control disabled."""
    settings = parse_frontend_config_settings(text)
    return (settings is not None and
            settings.get("stdin_cmd_enable") == "true" and
            settings.get("network_cmd_enable") == "false")


def route_savestate_config_valid(text: str, savestates: Path) -> bool:
    """Keep replay slots in the explicit private directory, without RA subfolders."""
    settings = parse_frontend_config_settings(text)
    try:
        expected = str(savestates.resolve(strict=True))
    except OSError:
        return False
    return (settings is not None and savestates.is_dir() and
            settings.get("savestate_directory") == expected and
            settings.get("sort_savestates_enable") == "false" and
            settings.get("sort_savestates_by_content_enable") == "false" and
            settings.get("savestates_in_content_dir") == "false")


def parse_frontend_config_settings(text: str) -> dict[str, str] | None:
    """Parse the generated settings-only config and reject malformed/duplicate keys."""
    if not isinstance(text, str) or len(text.encode("utf-8")) > 64 * 1024:
        return None
    settings: dict[str, str] = {}
    for line in text.splitlines():
        match = re.fullmatch(r'([a-z0-9_]+) = "([^"\r\n]*)"', line)
        if match is None or match[1] in settings:
            return None
        settings[match[1]] = match[2]
    return settings


def upsert_frontend_config_settings(text: str,
                                    overrides: dict[str, str]) -> str | None:
    """Replace selected generated settings once and append only absent keys."""
    settings = parse_frontend_config_settings(text)
    if (settings is None or not isinstance(overrides, dict) or
            any(not isinstance(key, str) or
                re.fullmatch(r"[a-z0-9_]+", key) is None or
                not isinstance(value, str) or '"' in value or
                "\r" in value or "\n" in value for key, value in overrides.items())):
        return None
    lines = []
    seen: set[str] = set()
    for line in text.splitlines():
        key = line.split(" = ", 1)[0]
        seen.add(key)
        value = overrides.get(key)
        lines.append(f'{key} = "{value}"' if value is not None else line)
    lines.extend(f'{key} = "{value}"' for key, value in overrides.items()
                 if key not in seen)
    updated = "\n".join(lines) + "\n"
    return updated if frame_step_config_valid(updated) else None


def audio_recording_config_valid(text: str, restart_directory: Path,
                                 config_directory: Path,
                                 screenshot_directory: Path) -> bool:
    settings = parse_frontend_config_settings(text)
    if settings is None:
        return False
    expected = {
        "record_driver": "wav",
        "recording_output_directory": str(restart_directory.resolve()),
        "recording_config_directory": str(config_directory.resolve()),
        "screenshot_directory": str(screenshot_directory.resolve()),
        "audio_enable": "true",
        "audio_mute_enable": "false",
        "stdin_cmd_enable": "true",
        "network_cmd_enable": "false",
    }
    return all(settings.get(key) == value for key, value in expected.items())


def audio_savestate_override_valid(output: Path, invocation: object,
                                   record: object) -> bool:
    """Bind an audio child to its own private RetroArch savestate directory."""
    if (not isinstance(invocation, str) or
            re.fullmatch(r"[0-9a-f]{32}", invocation) is None or
            not isinstance(record, dict) or set(record) != {
                "schema", "config_relative_path", "config_sha256",
                "savestate_directory_relative_path"} or
            record.get("schema") != AUDIO_SAVESTATE_OVERRIDE_SCHEMA):
        return False
    prefix = f"work-{invocation}"
    expected_config_relative = f"{prefix}/audio-savestate-override.cfg"
    expected_savestate_relative = f"{prefix}/savestates"
    if (record.get("config_relative_path") != expected_config_relative or
            record.get("savestate_directory_relative_path") !=
                expected_savestate_relative or
            not re_full_sha256(record.get("config_sha256"))):
        return False
    config_path = output / expected_config_relative
    savestate_directory = output / expected_savestate_relative
    try:
        reject_symlink_components(savestate_directory)
        if not savestate_directory.is_dir():
            return False
        directory_info = savestate_directory.stat()
        if (not owner_only_mode(directory_info.st_mode) or
                (hasattr(os, "getuid") and directory_info.st_uid != os.getuid())):
            return False
        payload = read_private_owned_bytes(config_path, 4096)
        if hashlib.sha256(payload).hexdigest() != record["config_sha256"]:
            return False
        settings = parse_frontend_config_settings(payload.decode("utf-8"))
        return settings == {
            "savestate_directory": str(savestate_directory.resolve(strict=True))}
    except (QualificationError, OSError, UnicodeError, TypeError, ValueError):
        return False


def audio_savestate_runtime_path_valid(manifest: dict[str, object], output: Path,
                                       receipt: dict[str, object],
                                       audio_variant: str) -> bool:
    """Require RetroArch's logged state path to land in this audio child."""
    invocation = receipt.get("invocation_id")
    game = manifest.get("game_zip")
    resolved_game = game.get("resolved_path") if isinstance(game, dict) else None
    if (audio_variant not in {"action", "omission"} or
            not isinstance(invocation, str) or
            re.fullmatch(r"[0-9a-f]{32}", invocation) is None or
            not isinstance(resolved_game, Path) or
            receipt.get("audio_savestate_runtime_path") !=
                f"work-{invocation}/savestates/{resolved_game.stem}.state"):
        return False
    try:
        smoke = load_smoke()
        parser = getattr(smoke, "frontend_savestate_redirect_path", None)
        if not callable(parser):
            return False
        log = read_private_owned_bytes(
            output / f"work-{invocation}/process-output.log", MAX_LOG_BYTES)
        actual = parser(log)
        expected = (output / receipt["audio_savestate_runtime_path"]).resolve(strict=False)
        return isinstance(actual, Path) and actual.resolve(strict=False) == expected
    except (QualificationError, OSError, TypeError, ValueError):
        return False


def frontend_route_command(prepared: dict[str, object], output: Path, *,
                           audio_variant: str | None,
                           selector_replay_path: Path | None,
                           audio_savestate_override: object = None) -> list[str]:
    """Build the pinned frontend argv, including each audio child's private path."""
    if audio_variant not in {None, "action", "omission"}:
        raise QualificationError("audio", "matched-route-variant-invalid")
    command = [str(prepared["executable"]), "--verbose",
               frontend_max_frames_argument(), "--no-patch",
               "--sram-mode=noload-nosave", "--config", str(prepared["config"])]
    if audio_variant is not None:
        invocation = prepared.get("invocation")
        if not audio_savestate_override_valid(
                output, invocation, audio_savestate_override):
            raise QualificationError(
                "preflight", "audio-route-savestate-override-invalid")
        command.append("--appendconfig=" + str(
            output / audio_savestate_override["config_relative_path"]))
    elif audio_savestate_override is not None:
        raise QualificationError("preflight", "unexpected-route-savestate-override")
    command.extend(("-L", str(prepared["core"]), str(prepared["game"])))
    if selector_replay_path is not None:
        command.extend(("--play-replay", str(selector_replay_path)))
    return command


def sha256_file(path: Path, maximum: int) -> tuple[str, int]:
    try:
        info = path.lstat()
    except OSError as error:
        raise QualificationError("input", "private-input-unavailable") from error
    if (stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or
            info.st_size <= 0 or info.st_size > maximum):
        raise QualificationError("input", "private-input-rejected")
    if hasattr(os, "getuid") and info.st_uid != os.getuid():
        raise QualificationError("input", "private-input-owner-rejected")
    digest = hashlib.sha256()
    total = 0
    try:
        with path.open("rb") as stream:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > maximum:
                    raise QualificationError("input", "private-input-limit-exceeded")
                digest.update(chunk)
        after = path.lstat()
    except QualificationError:
        raise
    except OSError as error:
        raise QualificationError("input", "private-input-unavailable") from error
    if ((info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns) !=
            (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns) or
            total != info.st_size):
        raise QualificationError("identity", "private-input-changed-during-read")
    return digest.hexdigest(), total


def ignored_path(path: Path) -> bool:
    try:
        relative = path.resolve(strict=False).relative_to(ROOT).as_posix()
        result = subprocess.run(
            ["git", "check-ignore", "-q", "--", relative], cwd=ROOT,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, check=False, timeout=5)
    except (OSError, subprocess.SubprocessError, ValueError):
        return False
    return result.returncode == 0


def reject_symlink_components(path: Path) -> None:
    absolute = path.absolute()
    for component in (absolute, *absolute.parents):
        if component == Path(component.anchor):
            break
        try:
            if component.is_symlink():
                raise QualificationError("preflight", "private-path-symlink-rejected")
        except OSError as error:
            raise QualificationError("preflight", "private-path-unavailable") from error


def read_private_owned_bytes(path: Path, maximum: int) -> bytes:
    reject_symlink_components(path)
    try:
        before = path.lstat()
        if (not stat.S_ISREG(before.st_mode) or not owner_only_mode(before.st_mode) or
                (hasattr(os, "getuid") and before.st_uid != os.getuid()) or
                before.st_size < 0 or before.st_size > maximum):
            raise QualificationError("audio", "private-audio-file-rejected")
        descriptor = os.open(path, os.O_RDONLY | BINARY_FLAGS |
                             getattr(os, "O_NOFOLLOW", 0))
        try:
            opened = os.fstat(descriptor)
            if (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns) != (
                    before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns):
                raise QualificationError("audio", "private-audio-file-changed")
            chunks = []
            total = 0
            while total <= maximum:
                chunk = os.read(descriptor, min(1024 * 1024, maximum + 1 - total))
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
            after_fd = os.fstat(descriptor)
            after_path = path.lstat()
            if (total > maximum or
                    (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns) !=
                    (after_fd.st_dev, after_fd.st_ino, after_fd.st_size, after_fd.st_mtime_ns) or
                    (after_fd.st_dev, after_fd.st_ino, after_fd.st_size, after_fd.st_mtime_ns) !=
                    (after_path.st_dev, after_path.st_ino, after_path.st_size,
                     after_path.st_mtime_ns)):
                raise QualificationError("audio", "private-audio-file-changed")
            return b"".join(chunks)
        finally:
            os.close(descriptor)
    except QualificationError:
        raise
    except OSError as error:
        raise QualificationError("audio", "private-audio-file-unavailable") from error


def require_private_directory_chain(path: Path) -> None:
    absolute = path.resolve(strict=False)
    boundary = ROOT / "local"
    try:
        absolute.relative_to(boundary)
    except ValueError as error:
        raise QualificationError("preflight", "private-path-outside-local") from error
    current = absolute if absolute.exists() else absolute.parent
    while True:
        try:
            info = current.lstat()
        except OSError as error:
            raise QualificationError("preflight", "private-path-unavailable") from error
        if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode) or
                not owner_only_mode(info.st_mode) or
                (hasattr(os, "getuid") and info.st_uid != os.getuid())):
            raise QualificationError("preflight", "private-directory-permissions-rejected")
        if current == boundary:
            break
        if boundary not in current.parents:
            raise QualificationError("preflight", "private-path-outside-local")
        current = current.parent


def load_manifest(path: Path, output_dir: Path | None = None, *,
                  allow_current_code: bool = False) -> dict[str, object]:
    reject_symlink_components(path)
    require_private_directory_chain(path.parent)
    if not ignored_path(path):
        raise QualificationError("preflight", "input-manifest-must-be-ignored")
    try:
        value = _read_private_json(path, 64 * 1024)
    except QualificationError as error:
        raise QualificationError("preflight", "input-manifest-invalid") from error
    if (not isinstance(value, dict) or
            set(value) != {"schema", "selected_media", "game_zip", "bios_zip",
                           "core", "observed_core", "witness", "route_tool", "frontend",
                           "configuration", "route", "output_dir", "bios_source",
                           "shared_screenshot_directory", "visual_reference",
                           "selector_parent_reference"} or
            value.get("schema") != MANIFEST_SCHEMA or
            value.get("selected_media") != MEDIA_ID):
        raise QualificationError("preflight", "input-manifest-contract-mismatch")
    bios_source = value.get("bios_source")
    if bios_source not in {"explicit-private", "phase08-admitted-baseline"}:
        raise QualificationError("preflight", "bios-admission-source-invalid")
    for key in ("game_zip", "bios_zip"):
        record = value.get(key)
        if (not isinstance(record, dict) or
                set(record) != {"path", "size_bytes", "sha256"} or
                not isinstance(record.get("path"), str) or
                type(record.get("size_bytes")) is not int or
                not isinstance(record.get("sha256"), str) or
                len(record["sha256"]) != 64):
            raise QualificationError("preflight", "input-manifest-media-contract-invalid")
        candidate = Path(record["path"])
        if not candidate.is_absolute():
            candidate = ROOT / candidate
        reject_symlink_components(candidate)
        allowed_root = (ROOT / "local" / "retained-inputs" if
                        key == "game_zip" or bios_source == "explicit-private" else
                        ROOT / "local" / "roms")
        try:
            candidate.resolve(strict=True).relative_to(allowed_root)
        except (OSError, ValueError) as error:
            raise QualificationError("preflight", "private-media-path-rejected") from error
        require_private_directory_chain(candidate.parent)
        if not ignored_path(candidate):
            raise QualificationError("preflight", "private-media-must-be-ignored")
        digest, size = sha256_file(candidate, 96 * 1024 * 1024)
        if size != record["size_bytes"] or digest != record["sha256"]:
            raise QualificationError("identity", "private-input-identity-mismatch")
        record["resolved_path"] = candidate.resolve(strict=True)
    current_code_hashes: dict[str, str] = {}
    private_core_pin_dirs: dict[str, Path] = {}
    for key in ("core", "observed_core", "witness", "route_tool"):
        record = value.get(key)
        if (not isinstance(record, dict) or
                set(record) != {"path", "sha256"} or
                not isinstance(record.get("path"), str) or
                not isinstance(record.get("sha256"), str) or
                re_full_sha256(record["sha256"]) is False):
            raise QualificationError("preflight", "build-identity-contract-invalid")
        candidate = Path(record["path"])
        if not candidate.is_absolute():
            candidate = ROOT / candidate
        reject_symlink_components(candidate)
        digest, _size = sha256_file(candidate, 128 * 1024 * 1024)
        if digest != record["sha256"] and not (
                allow_current_code and key in {"witness", "route_tool"}):
            raise QualificationError("identity", "build-identity-mismatch")
        if key in {"witness", "route_tool"}:
            current_code_hashes[key] = digest
        record["resolved_path"] = candidate.resolve(strict=True)
        if key in {"core", "observed_core"}:
            resolved_candidate = candidate.resolve(strict=True)
            build_artifact_root = (ROOT / "build" / "owned-debug").resolve(strict=False)
            private_pin_root = (
                ROOT / "local" / "qualification" / "phase09" / "pinned-cores"
            ).resolve(strict=False)
            in_build_artifact_root = resolved_candidate.is_relative_to(build_artifact_root)
            in_private_pin_root = resolved_candidate.is_relative_to(private_pin_root)
            if in_private_pin_root:
                require_private_directory_chain(candidate.parent)
                if resolved_candidate.parent.parent != private_pin_root:
                    raise QualificationError("preflight", "build-artifact-path-rejected")
                directory_info = resolved_candidate.parent.lstat()
                file_info = resolved_candidate.lstat()
                if (not owner_only_mode(directory_info.st_mode, 0o277) or
                        not owner_only_mode(file_info.st_mode, 0o277) or
                        not stat.S_ISREG(file_info.st_mode) or file_info.st_nlink != 1 or
                        (hasattr(os, "getuid") and
                         (directory_info.st_uid != os.getuid() or
                          file_info.st_uid != os.getuid()))):
                    raise QualificationError(
                        "preflight", "private-core-pin-permissions-rejected")
                private_core_pin_dirs[key] = resolved_candidate.parent
            if ((not in_build_artifact_root and not in_private_pin_root) or
                    not ignored_path(candidate)):
                raise QualificationError("preflight", "build-artifact-path-rejected")
        else:
            expected = (ROOT / ("tests/libretro/retroarch_smoke.py" if key == "witness"
                                else "tools/mvs/qualify_local_lb2.py")).resolve(strict=True)
            if candidate.resolve(strict=True) != expected:
                raise QualificationError("preflight", "qualification-code-path-rejected")
    if private_core_pin_dirs and (
            set(private_core_pin_dirs) != {"core", "observed_core"} or
            len(set(private_core_pin_dirs.values())) != 1):
        raise QualificationError("preflight", "build-artifact-path-rejected")
    frontend = value.get("frontend")
    if (not isinstance(frontend, dict) or
            set(frontend) != {"bundle_identifier", "version", "executable_sha256"} or
            frontend.get("bundle_identifier") != EXPECTED_FRONTEND_ID or
            frontend.get("version") != EXPECTED_FRONTEND_VERSION or
            re_full_sha256(frontend.get("executable_sha256")) is False):
        raise QualificationError("identity", "frontend-manifest-contract-mismatch")
    if value["configuration"] != {
            "policy": CONFIGURATION_POLICY,
            "frame_control_sha256": FRAME_CONTROL_CONFIG_SHA256}:
        raise QualificationError("preflight", "configuration-policy-mismatch")
    if value["route"] != {
            "id": ROUTE_ID, "player1": "Kaede", "opponent": "Moriya",
            "stage_policy": "ordinary-default", "guest_frame_ceiling": MAX_GUEST_FRAMES,
            "frontend_frame_ceiling": MAX_FRONTEND_FRAMES,
            "startup_ready_policy": STARTUP_READY_POLICY,
            "selector_sample_ack_policy": SELECTOR_SAMPLE_ACK_POLICY,
            "first_match_capture_policy": FIRST_MATCH_CAPTURE_POLICY,
            "active_round_readiness_policy": ACTIVE_ROUND_READINESS_POLICY,
            "selector_inputs": list(SELECTOR_MASKS), "active_inputs": list(ROUTE_MASKS)}:
        raise QualificationError("preflight", "fixed-route-contract-mismatch")
    output_value = value.get("output_dir")
    if not isinstance(output_value, str):
        raise QualificationError("preflight", "output-directory-contract-invalid")
    output_path = Path(output_value)
    if not output_path.is_absolute():
        output_path = ROOT / output_path
    reject_symlink_components(output_path)
    try:
        output_path.resolve(strict=False).relative_to(ROOT / "local" / "qualification" / "phase09")
    except ValueError as error:
        raise QualificationError("preflight", "output-directory-contract-invalid") from error
    value["resolved_output_dir"] = output_path.resolve(strict=False)
    if output_dir is not None and value["resolved_output_dir"] != Path(output_dir).resolve(strict=False):
        raise QualificationError("preflight", "output-directory-contract-mismatch")
    reference = value.get("visual_reference")
    if (not isinstance(reference, dict) or
            set(reference) != {"purpose", "path", "sha256"} or
            reference.get("purpose") != "how-to-play" or
            not isinstance(reference.get("path"), str) or
            not re_full_sha256(reference.get("sha256"))):
        raise QualificationError("preflight", "visual-reference-contract-invalid")
    reference_path = Path(reference["path"])
    if not reference_path.is_absolute():
        reference_path = ROOT / reference_path
    reject_symlink_components(reference_path)
    try:
        reference_path.resolve(strict=True).relative_to(
            ROOT / "local" / "qualification" / "phase09")
    except (OSError, ValueError) as error:
        raise QualificationError(
            "preflight", "visual-reference-path-rejected") from error
    if (reference_path.resolve(strict=False) == value["resolved_output_dir"] or
            value["resolved_output_dir"] in reference_path.resolve(strict=False).parents):
        raise QualificationError("preflight", "visual-reference-must-be-preserved-input")
    require_private_directory_chain(reference_path.parent)
    if not ignored_path(reference_path):
        raise QualificationError("preflight", "visual-reference-must-be-ignored")
    reference_digest, reference_size = sha256_file(reference_path, MAX_CAPTURE_BYTES)
    if (reference_digest != reference["sha256"] or reference_size <= 0):
        raise QualificationError("identity", "visual-reference-identity-mismatch")
    try:
        reference_frame = load_smoke().decode_png(reference_path)
    except Exception as error:
        raise QualificationError("preflight", "visual-reference-image-invalid") from error
    reference_feature = tutorial_visual_reference_feature(reference_frame)
    if reference_feature is None:
        raise QualificationError("preflight", "visual-reference-image-invalid")
    value["resolved_visual_reference"] = reference_path.resolve(strict=True)
    value["_tutorial_reference_feature"] = reference_feature
    value["_visual_reference_sha256"] = reference_digest
    screenshot_value = value.get("shared_screenshot_directory")
    if not isinstance(screenshot_value, str) or not screenshot_value:
        raise QualificationError("preflight", "shared-screenshot-directory-contract-invalid")
    screenshot_path = Path(screenshot_value)
    if not screenshot_path.is_absolute():
        screenshot_path = ROOT / screenshot_path
    reject_symlink_components(screenshot_path)
    expected_screenshot_path = value["resolved_output_dir"] / "shared-screenshots"
    if screenshot_path.resolve(strict=False) != expected_screenshot_path.resolve(strict=False):
        raise QualificationError("preflight", "shared-screenshot-directory-contract-invalid")
    require_private_directory_chain(screenshot_path)
    value["resolved_shared_screenshot_directory"] = screenshot_path.resolve(strict=False)
    value["_manifest_path"] = path.resolve(strict=True)
    value["_manifest_sha256"] = sha256_file(path, 64 * 1024)[0]
    value["_current_code_hashes"] = current_code_hashes
    value["_selector_parent_binding"] = load_selector_parent_reference(value)
    return value


def re_full_sha256(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(
        character in "0123456789abcdef" for character in value)


def selector_parent_manifest_compatible(parent: object,
                                       current: dict[str, object]) -> bool:
    """Match historical selector schedule provenance to the current target.

    A parent receipt validates against its own manifest and identities. It
    supplies only the frozen selector rows to a replacement-core run, so the
    parent core, observer, witness, and route-tool digests are intentionally
    not identities for the current run. The current run binds and validates
    those identities independently. Content, BIOS, frontend, configuration,
    visual reference, route, and qualification-tool path must remain aligned.
    """
    if (not isinstance(parent, dict) or
            parent.get("schema") not in {
                "glueyneo.phase09.input-manifest.v10",
                "glueyneo.phase09.input-manifest.v11"} or
            parent.get("selected_media") != current.get("selected_media") or
            parent.get("bios_source") != current.get("bios_source") or
            parent.get("configuration") != current.get("configuration") or
            parent.get("frontend") != current.get("frontend")):
        return False
    for key in ("game_zip", "bios_zip", "visual_reference"):
        left, right = parent.get(key), current.get(key)
        if (not isinstance(left, dict) or not isinstance(right, dict) or
                left.get("sha256") != right.get("sha256") or
                not re_full_sha256(left.get("sha256"))):
            return False
    parent_tool = parent.get("route_tool")
    current_tool = current.get("route_tool")
    if (not isinstance(parent_tool, dict) or not isinstance(current_tool, dict) or
            parent_tool.get("path") != current_tool.get("path") or
            not re_full_sha256(parent_tool.get("sha256"))):
        return False
    old_route, new_route = parent.get("route"), current.get("route")
    stable_route_keys = (
        "player1", "opponent", "stage_policy", "guest_frame_ceiling",
        "frontend_frame_ceiling", "startup_ready_policy",
        "selector_sample_ack_policy", "first_match_capture_policy",
        "selector_inputs", "active_inputs")
    return (isinstance(old_route, dict) and isinstance(new_route, dict) and
            all(old_route.get(key) == new_route.get(key)
                for key in stable_route_keys) and
            # Selector parents predate the round-readiness policy field. They
            # supply only immutable title/selector captures and input rows;
            # the current run applies and records its own readiness policy.
            ("active_round_readiness_policy" not in old_route or
             old_route.get("active_round_readiness_policy") ==
                 new_route.get("active_round_readiness_policy")) and
            old_route.get("player1") == "Kaede" and
            old_route.get("opponent") == "Moriya" and
            old_route.get("selector_inputs") == list(SELECTOR_MASKS) and
            old_route.get("active_inputs") == list(ROUTE_MASKS))


def selector_parent_receipt_compatible(parent_manifest: object,
                                       receipt: object,
                                       current_manifest: dict[str, object]
                                       ) -> bool:
    """Validate only the accepted parent facts reused by the current route."""
    if (not selector_parent_manifest_compatible(parent_manifest, current_manifest) or
            not isinstance(parent_manifest, dict) or
            not isinstance(receipt, dict) or
            receipt.get("schema") != "glueyneo.phase09.lb2-route-receipt.v16" or
            receipt.get("mode") != "route" or receipt.get("status") != "pass"):
        return False
    parent_route = parent_manifest.get("route")
    target = receipt.get("fixed_target")
    stable_target_keys = (
        "player1", "opponent", "stage_policy", "guest_frame_ceiling",
        "frontend_frame_ceiling", "startup_ready_policy",
        "selector_sample_ack_policy", "first_match_capture_policy",
        "active_round_readiness_policy", "selector_inputs", "active_inputs")
    if (not isinstance(parent_route, dict) or not isinstance(target, dict) or
            any(target.get(key) != parent_route.get(key)
                for key in stable_target_keys) or
            receipt.get("selection_target") != {
                "player1": "Kaede", "player2": "Moriya",
                "evidence": "fresh-two-player-selection-before-confirmation",
                "capture_sha256": next((item.get("sha256") for item in
                    receipt.get("captures", []) if isinstance(item, dict) and
                    item.get("stage") == "two-player-character-selection" and
                    item.get("token") == "two_player_character_select"), None)}):
        return False
    invocation = receipt.get("invocation_id")
    identity = receipt.get("identity")
    if (not isinstance(invocation, str) or len(invocation) != 32 or
            any(character not in "0123456789abcdef" for character in invocation) or
            not isinstance(identity, dict) or
            not selector_input_frame_map(receipt.get("selector_inputs")) or
            not isinstance(receipt.get("startup_ready"), dict) or
            not re_full_sha256(identity.get("config_sha256"))):
        return False
    identity_records = {
        "game_sha256": "game_zip", "bios_sha256": "bios_zip",
        "ordinary_core_sha256": "core", "observed_core_sha256": "observed_core",
        "witness_sha256": "witness", "visual_reference_sha256": "visual_reference",
        "route_tool_sha256": "route_tool",
    }
    for identity_key, manifest_key in identity_records.items():
        record = parent_manifest.get(manifest_key)
        if (not isinstance(record, dict) or
                identity.get(identity_key) != record.get("sha256")):
            return False
    frontend = receipt.get("frontend_identity")
    if (not isinstance(frontend, dict) or
            frontend.get("bundle_identifier") != EXPECTED_FRONTEND_ID or
            frontend.get("version") != EXPECTED_FRONTEND_VERSION or
            frontend.get("executable_sha256") !=
                parent_manifest.get("frontend", {}).get("executable_sha256")):
        return False
    events = receipt.get("selector_inputs")
    event_rows = selector_input_frame_map(events)
    captures = receipt.get("captures")
    if (event_rows is None or not isinstance(captures, list) or len(captures) < 5 or
            [(item.get("stage"), item.get("token")) for item in captures[:5]
             if isinstance(item, dict)] != list(PARENT_SELECTOR_CAPTURE_STAGES)):
        return False
    if len([item for item in captures[:5] if isinstance(item, dict)]) != 5:
        return False
    required_selector_checkpoints = (
        "bios_title_demo_ready", "title", "how_to_play_interstitial",
        "character_select", "two_player_character_select",
        "p2_moriya_confirmed", "p1_kaede_confirmed")
    ordered = receipt.get("ordered_checkpoints")
    if (not isinstance(ordered, list) or
            not all(token in ordered for token in required_selector_checkpoints)):
        return False
    event_map = selector_input_frame_map(events)
    assert event_map is not None
    tutorial = captures[1]
    tutorial_binding = tutorial.get("binding")
    if (not isinstance(tutorial_binding, dict) or
            tutorial_binding.get("guest_frame_sequence") !=
                event_map[SELECTOR_PHASES[2]] + HOW_TO_PLAY_CONFIRM_DELAY_FRAMES - 1 or
            event_map[SELECTOR_PHASES[4]] !=
                event_map[SELECTOR_PHASES[2]] + HOW_TO_PLAY_CONFIRM_DELAY_FRAMES or
            event_map[SELECTOR_PHASES[5]] != event_map[SELECTOR_PHASES[4]] + 1):
        return False
    return all(
        isinstance(item, dict) and re_full_sha256(item.get("sha256")) and
        isinstance(item.get("relative_path"), str) and
        not Path(item["relative_path"]).is_absolute() and
        ".." not in Path(item["relative_path"]).parts and
        isinstance(item.get("binding"), dict) and
        type(item["binding"].get("guest_frame_sequence")) is int and
        item["binding"]["guest_frame_sequence"] <= MAX_GUEST_FRAMES and
        (item.get("stage") not in {
            "two-player-character-selection",
            "p2-confirmed-character-selection"} or
         selector_cursor_evidence_valid(item))
        for item in captures[:5])


def load_selector_parent_reference(current_manifest: dict[str, object]
                                   ) -> dict[str, object] | None:
    """Load and byte-bind the private accepted selector parent, if configured."""
    reference = current_manifest.get("selector_parent_reference")
    if reference is None:
        return None
    if (not isinstance(reference, dict) or set(reference) != {
            "schema", "manifest_path", "manifest_sha256", "receipt_sha256"} or
            reference.get("schema") != SELECTOR_PARENT_REFERENCE_SCHEMA or
            not isinstance(reference.get("manifest_path"), str) or
            not re_full_sha256(reference.get("manifest_sha256")) or
            not re_full_sha256(reference.get("receipt_sha256"))):
        raise QualificationError("preflight", "selector-parent-reference-invalid")
    manifest_path = Path(reference["manifest_path"])
    if not manifest_path.is_absolute():
        raise QualificationError("preflight", "selector-parent-reference-path-invalid")
    reject_symlink_components(manifest_path)
    try:
        manifest_path.resolve(strict=True).relative_to(
            ROOT / "local" / "qualification" / "phase09")
    except (OSError, ValueError) as error:
        raise QualificationError(
            "preflight", "selector-parent-reference-path-invalid") from error
    require_private_directory_chain(manifest_path.parent)
    try:
        manifest_bytes = read_private_owned_bytes(manifest_path, 64 * 1024)
        if hashlib.sha256(manifest_bytes).hexdigest() != reference["manifest_sha256"]:
            raise QualificationError("identity", "selector-parent-manifest-identity-mismatch")
        parent_manifest = _strict_private_json(manifest_bytes, 64 * 1024)
        if not isinstance(parent_manifest, dict):
            raise QualificationError("preflight", "selector-parent-manifest-invalid")
        output_value = parent_manifest.get("output_dir")
        if not isinstance(output_value, str) or not output_value:
            raise QualificationError("preflight", "selector-parent-manifest-invalid")
        output = Path(output_value)
        if not output.is_absolute():
            output = ROOT / output
        reject_symlink_components(output)
        output.resolve(strict=True).relative_to(
            ROOT / "local" / "qualification" / "phase09")
        require_private_directory_chain(output)
        if (output.resolve(strict=True) == current_manifest["resolved_output_dir"] or
                output.resolve(strict=True) in
                    current_manifest["resolved_output_dir"].parents or
                current_manifest["resolved_output_dir"] in output.resolve(strict=True).parents):
            raise QualificationError("preflight", "selector-parent-output-path-invalid")
        receipt_path = output / RECEIPT_NAME
        receipt_bytes = read_private_owned_bytes(receipt_path, 2 * 1024 * 1024)
        if hashlib.sha256(receipt_bytes).hexdigest() != reference["receipt_sha256"]:
            raise QualificationError("identity", "selector-parent-receipt-identity-mismatch")
        receipt = _strict_private_json(receipt_bytes, 2 * 1024 * 1024)
    except QualificationError:
        raise
    except (OSError, ValueError, UnicodeError, json.JSONDecodeError) as error:
        raise QualificationError("preflight", "selector-parent-reference-unavailable") from error
    if not selector_parent_receipt_compatible(parent_manifest, receipt,
                                              current_manifest):
        raise QualificationError("identity", "selector-parent-evidence-mismatch")
    invocation = receipt["invocation_id"]
    source_work = output / ("work-" + invocation)
    source_captures = []
    for capture in receipt["captures"][:5]:
        source_path = source_work / capture["relative_path"]
        reject_symlink_components(source_path)
        payload = read_private_owned_bytes(source_path, MAX_CAPTURE_BYTES)
        if hashlib.sha256(payload).hexdigest() != capture["sha256"]:
            raise QualificationError("identity", "selector-parent-capture-identity-mismatch")
        source_captures.append(payload)
    return {
        "manifest_path": manifest_path.resolve(strict=True),
        "manifest_sha256": reference["manifest_sha256"],
        "manifest": parent_manifest,
        "output": output.resolve(strict=True),
        "receipt_sha256": reference["receipt_sha256"],
        "receipt": receipt,
        "source_captures": source_captures,
    }


def selector_parent_route_reference(binding: object) -> dict[str, object] | None:
    if not isinstance(binding, dict):
        return None
    receipt, parent_manifest = binding.get("receipt"), binding.get("manifest")
    if not isinstance(receipt, dict) or not isinstance(parent_manifest, dict):
        return None
    events = receipt.get("selector_inputs")
    event_rows = selector_input_frame_map(events)
    captures = receipt.get("captures")
    if (event_rows is None or not isinstance(captures, list) or len(captures) < 5):
        return None
    return {
        "schema": SELECTOR_PARENT_REFERENCE_SCHEMA,
        "route_id": parent_manifest["route"]["id"],
        "manifest_sha256": binding["manifest_sha256"],
        "receipt_sha256": binding["receipt_sha256"],
        "parent_route_tool_sha256": parent_manifest["route_tool"]["sha256"],
        "stable_identity_sha256": {
            key: receipt["identity"][key] for key in (
                "game_sha256", "bios_sha256", "ordinary_core_sha256",
                "observed_core_sha256", "witness_sha256", "visual_reference_sha256")},
        "selector_input_rows": event_rows,
        "capture_refs": [
            {"index": index, "stage": capture["stage"],
             "token": capture["token"], "guest_frame_sequence":
                 capture["binding"]["guest_frame_sequence"],
             "sha256": capture["sha256"]}
            for index, capture in enumerate(captures[:5])],
    }


def materialize_selector_parent_captures(binding: dict[str, object],
                                         destination: Path) -> list[dict[str, object]]:
    receipt = binding.get("receipt")
    payloads = binding.get("source_captures")
    if (not isinstance(receipt, dict) or not isinstance(payloads, list) or
            len(payloads) != len(PARENT_SELECTOR_CAPTURE_STAGES)):
        raise QualificationError("receipt", "selector-parent-evidence-unavailable")
    source_captures = receipt.get("captures")
    if not isinstance(source_captures, list) or len(source_captures) < 5:
        raise QualificationError("receipt", "selector-parent-evidence-unavailable")
    reused = []
    for index, (source, payload, expected) in enumerate(zip(
            source_captures[:5], payloads, PARENT_SELECTOR_CAPTURE_STAGES)):
        if (not isinstance(source, dict) or
                (source.get("stage"), source.get("token")) != expected or
                not isinstance(payload, bytes) or
                hashlib.sha256(payload).hexdigest() != source.get("sha256")):
            raise QualificationError("identity", "selector-parent-capture-identity-mismatch")
        target_name = f"selector-parent-{index:02d}.png"
        target_path = destination / target_name
        write_private_bytes_noreplace(target_path, payload)
        if (sha256_file(target_path, MAX_CAPTURE_BYTES)[0] != source["sha256"] or
                target_path.stat().st_size != len(payload)):
            raise QualificationError("video", "selector-parent-capture-copy-mismatch")
        clone = json.loads(json.dumps(source))
        clone["relative_path"] = "captures/" + target_name
        clone["capture_frontend_elapsed_ms"] = 0
        clone["selector_parent_capture"] = {
            "receipt_sha256": binding["receipt_sha256"],
            "capture_index": index,
            "capture_sha256": source["sha256"],
        }
        reused.append(clone)
    return reused


def selector_parent_capture_records_valid(captures: object,
                                          binding: object) -> bool:
    if not isinstance(captures, list) or not isinstance(binding, dict):
        return False
    receipt = binding.get("receipt")
    baseline = receipt.get("captures") if isinstance(receipt, dict) else None
    if not isinstance(baseline, list) or len(baseline) < 5:
        return False
    actual = [item for item in captures if isinstance(item, dict) and
              "selector_parent_capture" in item]
    if len(actual) != 5:
        return False
    for index, (item, source, expected_stage) in enumerate(zip(
            actual, baseline[:5], PARENT_SELECTOR_CAPTURE_STAGES)):
        if not isinstance(source, dict):
            return False
        reference = item.get("selector_parent_capture")
        expected = json.loads(json.dumps(source))
        expected["relative_path"] = item.get("relative_path")
        expected["capture_frontend_elapsed_ms"] = 0
        expected["selector_parent_capture"] = {
            "receipt_sha256": binding.get("receipt_sha256"),
            "capture_index": index,
            "capture_sha256": source.get("sha256"),
        }
        projected = item
        if "task01_reused_capture" in item:
            reuse = item.get("task01_reused_capture")
            if (not isinstance(reuse, dict) or set(reuse) != {
                    "receipt_sha256", "capture_index", "capture_sha256"} or
                    not re_full_sha256(reuse.get("receipt_sha256")) or
                    reuse.get("capture_index") != index or
                    reuse.get("capture_sha256") != source.get("sha256")):
                return False
            projected = {key: value for key, value in item.items()
                          if key != "task01_reused_capture"}
        if ((source.get("stage"), source.get("token")) != expected_stage or
                reference != expected["selector_parent_capture"] or
                projected != expected):
            return False
    return [(item.get("stage"), item.get("token")) for item in actual] == list(
        PARENT_SELECTOR_CAPTURE_STAGES)


def require_private_output(path: Path, *, create: bool = True) -> Path:
    reject_symlink_components(path)
    absolute = path.resolve(strict=False)
    require_private_directory_chain(absolute)
    try:
        absolute.relative_to(ROOT / "local" / "qualification" / "phase09")
    except ValueError as error:
        raise QualificationError("preflight", "output-directory-outside-private-workspace") from error
    if not ignored_path(absolute):
        raise QualificationError("preflight", "output-directory-must-be-ignored")
    if create:
        absolute.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        info = absolute.lstat()
    except OSError as error:
        raise QualificationError("preflight", "output-directory-unavailable") from error
    if (not stat.S_ISDIR(info.st_mode) or not owner_only_mode(info.st_mode) or
            (hasattr(os, "getuid") and info.st_uid != os.getuid())):
        raise QualificationError("preflight", "output-directory-permissions-rejected")
    return absolute


def task01_audio_start_binding(manifest: dict[str, object], output: Path
                               ) -> dict[str, object]:
    """Reload the private Task-01 receipt and validate the audio binding to it."""
    path = output / BINDING_START_NAME
    try:
        record = _read_private_json(path, 64 * 1024)
    except QualificationError as error:
        raise QualificationError("preflight", "task01-audio-start-binding-unavailable") from error
    identity = record.get("identity") if isinstance(record, dict) else None
    if not isinstance(identity, dict):
        raise QualificationError("preflight", "task01-audio-start-binding-invalid")
    stable = identity.get("stable_identity_sha256")
    expected_stable = {
        "game_sha256": manifest["game_zip"]["sha256"],
        "bios_sha256": manifest["bios_zip"]["sha256"],
        "ordinary_core_sha256": manifest["core"]["sha256"],
        "observed_core_sha256": manifest["observed_core"]["sha256"],
        "witness_sha256": manifest["witness"]["sha256"],
        "route_tool_sha256": manifest["route_tool"]["sha256"],
        "visual_reference_sha256": manifest["visual_reference"]["sha256"],
    }
    start_frame = identity.get("task01_active_input_start_frame")
    selector_inputs = identity.get("task01_selector_inputs")
    if (record.get("schema") != BINDING_SCHEMA or record.get("status") != "ready" or
            identity.get("route_id") != ROUTE_ID or
            identity.get("audio_manifest_sha256") != manifest.get("_manifest_sha256") or
            identity.get("task01_target") != manifest.get("route") or
            stable != expected_stable or type(start_frame) is not int or
            not 1 <= start_frame <= MAX_GUEST_FRAMES - AUDIO_WINDOW_FRAMES + 1 or
            selector_input_frame_map(selector_inputs) is None):
        raise QualificationError("preflight", "task01-audio-start-binding-invalid")

    manifest_value = identity.get("task01_manifest_path")
    output_value = identity.get("task01_output_dir")
    if (not isinstance(manifest_value, str) or not manifest_value or
            not isinstance(output_value, str) or not output_value):
        raise QualificationError("preflight", "task01-route-reference-unavailable")
    task01_manifest_path, task01_output = Path(manifest_value), Path(output_value)
    if not task01_manifest_path.is_absolute() or not task01_output.is_absolute():
        raise QualificationError("preflight", "task01-route-reference-path-invalid")
    reject_symlink_components(task01_manifest_path)
    reject_symlink_components(task01_output)
    try:
        private_root = (ROOT / "local" / "qualification" / "phase09").resolve(strict=True)
        manifest_real = task01_manifest_path.resolve(strict=True)
        output_real = task01_output.resolve(strict=True)
        manifest_real.relative_to(private_root)
        output_real.relative_to(private_root)
    except (OSError, ValueError) as error:
        raise QualificationError("preflight", "task01-route-reference-path-invalid") from error
    if (output_real == Path(output).resolve(strict=False) or
            output_real in Path(output).resolve(strict=False).parents or
            Path(output).resolve(strict=False) in output_real.parents or
            not ignored_path(manifest_real) or not ignored_path(output_real)):
        raise QualificationError("preflight", "task01-route-reference-path-invalid")
    require_private_directory_chain(manifest_real.parent)
    require_private_directory_chain(output_real)
    if (sha256_file(manifest_real, 64 * 1024)[0] !=
            identity.get("task01_manifest_sha256") or
            sha256_file(output_real / RECEIPT_NAME, 2 * 1024 * 1024)[0] !=
            identity.get("task01_receipt_sha256")):
        raise QualificationError("identity", "task01-route-reference-identity-mismatch")
    task01_manifest = load_manifest(manifest_real, output_real)
    task01_receipt = validate_receipt(task01_manifest, output_real)
    task01_identity = task01_receipt.get("identity")
    expected_task01_stable = {
        "game_sha256": task01_manifest["game_zip"]["sha256"],
        "bios_sha256": task01_manifest["bios_zip"]["sha256"],
        "ordinary_core_sha256": task01_manifest["core"]["sha256"],
        "observed_core_sha256": task01_manifest["observed_core"]["sha256"],
        "witness_sha256": task01_manifest["witness"]["sha256"],
        "route_tool_sha256": task01_manifest["route_tool"]["sha256"],
        "visual_reference_sha256": task01_manifest["visual_reference"]["sha256"],
    }
    if (not isinstance(task01_identity, dict) or
            task01_identity.get("route_tool_sha256") != manifest["route_tool"]["sha256"] or
            task01_identity.get("config_sha256") !=
                identity.get("task01_runtime_config_sha256") or
            identity.get("stable_identity_sha256") != expected_task01_stable or
            task01_identity.get("route_tool_sha256") !=
                identity.get("stable_identity_sha256", {}).get("route_tool_sha256") or
            task01_receipt.get("active_input_start_frame") != start_frame or
            selector_input_frame_map(task01_receipt.get("selector_inputs")) !=
                selector_input_frame_map(selector_inputs) or
            task01_manifest.get("route") != identity.get("task01_target") or
            task01_manifest.get("configuration") !=
                identity.get("task01_configuration_policy")):
        raise QualificationError("identity", "task01-route-reference-identity-mismatch")
    validated = dict(identity)
    # These values are passed only inside the current process and are never
    # serialized into public output. The path and raw receipt stay in /local/.
    validated["_task01_manifest"] = task01_manifest
    validated["_task01_receipt"] = task01_receipt
    validated["_task01_output"] = output_real
    return validated


def task01_audio_start_frame(manifest: dict[str, object], output: Path) -> int:
    return int(task01_audio_start_binding(manifest, output)[
        "task01_active_input_start_frame"])


def task01_audio_route_reference(binding: dict[str, object]) -> dict[str, object]:
    """Return the minimal receipt-bound evidence reused by audio children."""
    receipt = binding.get("_task01_receipt")
    if not isinstance(receipt, dict):
        raise QualificationError("preflight", "task01-route-reference-unavailable")
    captures = receipt.get("captures")
    if not isinstance(captures, list) or not captures:
        raise QualificationError("receipt", "task01-route-reference-invalid")
    return {
        "schema": "glueyneo.phase09.lb2-task01-route-reference.v1",
        "route_id": ROUTE_ID,
        "manifest_sha256": binding["task01_manifest_sha256"],
        "receipt_sha256": binding["task01_receipt_sha256"],
        "stable_identity_sha256": binding["stable_identity_sha256"],
        "target": binding["task01_target"],
        "selector_inputs": binding["task01_selector_inputs"],
        "active_input_start_frame": binding["task01_active_input_start_frame"],
        "selection_target": receipt.get("selection_target"),
        "stage_evidence": receipt.get("stage_evidence"),
        "visible_effect": receipt.get("visible_effect"),
        "ordered_checkpoints": receipt.get("ordered_checkpoints"),
        "capture_refs": [
            {"index": index, "stage": capture.get("stage"),
             "token": capture.get("token"), "sha256": capture.get("sha256")}
            for index, capture in enumerate(captures)
            if isinstance(capture, dict)],
    }


def reload_task01_audio_binding(manifest: dict[str, object], output: Path,
                                expected_reference: dict[str, object]
                                ) -> dict[str, object]:
    """Revalidate the accepted Task-01 receipt immediately before a child."""
    current = task01_audio_start_binding(manifest, output)
    if task01_audio_route_reference(current) != expected_reference:
        raise QualificationError(
            "identity", "task01-route-reference-changed-between-audio-children")
    return current


def materialize_task01_reused_captures(binding: dict[str, object],
                                       destination: Path) -> list[dict[str, object]]:
    """Copy accepted Task-01 images privately without making new frontend captures."""
    receipt = binding.get("_task01_receipt")
    source_output = binding.get("_task01_output")
    if not isinstance(receipt, dict) or not isinstance(source_output, Path):
        raise QualificationError("preflight", "task01-route-reference-unavailable")
    invocation = receipt.get("invocation_id")
    source_captures = receipt.get("captures")
    if (not isinstance(invocation, str) or not isinstance(source_captures, list) or
            len(source_captures) > MAX_ROUTE_CAPTURES):
        raise QualificationError("receipt", "task01-route-reference-invalid")
    source_work = source_output / ("work-" + invocation)
    reused = []
    for index, source in enumerate(source_captures):
        if (not isinstance(source, dict) or source.get("stage") in {
                "active-readiness",
                "active-match-before-exchange"}):
            continue
        relative = source.get("relative_path")
        digest = source.get("sha256")
        if (not isinstance(relative, str) or Path(relative).is_absolute() or
                ".." in Path(relative).parts or not re_full_sha256(digest)):
            raise QualificationError("receipt", "task01-route-reference-invalid")
        source_path = source_work / relative
        reject_symlink_components(source_path)
        payload = read_private_owned_bytes(source_path, MAX_CAPTURE_BYTES)
        if hashlib.sha256(payload).hexdigest() != digest:
            raise QualificationError("identity", "task01-route-reference-capture-mismatch")
        target_name = f"task01-reference-{index:02d}.png"
        target_path = destination / target_name
        write_private_bytes_noreplace(target_path, payload)
        if (sha256_file(target_path, MAX_CAPTURE_BYTES)[0] != digest or
                target_path.stat().st_size != len(payload)):
            raise QualificationError("video", "task01-route-reference-copy-mismatch")
        clone = json.loads(json.dumps(source))
        clone["relative_path"] = "captures/" + target_name
        # This evidence was already captured in Task-01; it costs no frontend
        # iterations in this child. Its source identity remains receipt-bound.
        clone["capture_frontend_elapsed_ms"] = 0
        clone["task01_reused_capture"] = {
            "receipt_sha256": binding["task01_receipt_sha256"],
            "capture_index": index,
            "capture_sha256": digest,
        }
        reused.append(clone)
    return reused


def task01_reused_capture_records_valid(captures: object,
                                        binding: dict[str, object]) -> bool:
    """Require every reused image record to match the validated Task-01 receipt."""
    receipt = binding.get("_task01_receipt")
    if not isinstance(captures, list) or not isinstance(receipt, dict):
        return False
    baseline_captures = receipt.get("captures")
    if not isinstance(baseline_captures, list):
        return False
    expected_indices = [index for index, item in enumerate(baseline_captures)
                        if isinstance(item, dict) and item.get("stage") not in {
                            "active-readiness",
                            "active-match-before-exchange"}]
    actual = [item for item in captures if isinstance(item, dict) and
              "task01_reused_capture" in item]
    actual_indices = []
    for item in actual:
        reference = item.get("task01_reused_capture")
        index = reference.get("capture_index") if isinstance(reference, dict) else None
        if (type(index) is not int or not 0 <= index < len(baseline_captures) or
                index in actual_indices):
            return False
        source = baseline_captures[index]
        if not isinstance(source, dict):
            return False
        expected = json.loads(json.dumps(source))
        expected["relative_path"] = item.get("relative_path")
        expected["capture_frontend_elapsed_ms"] = 0
        expected["task01_reused_capture"] = {
            "receipt_sha256": binding.get("task01_receipt_sha256"),
            "capture_index": index,
            "capture_sha256": source.get("sha256"),
        }
        if item != expected:
            return False
        actual_indices.append(index)
    if actual_indices != expected_indices:
        return False
    # The parent first-match image is an explicit immutable baseline; the
    # readiness capture is the only fresh active-HUD image in each audio child.
    stages = [(item.get("stage"), item.get("token")) for item in captures
              if isinstance(item, dict)]
    active_index = stages.index(("first-match", "active_match")) \
        if ("first-match", "active_match") in stages else -1
    after_index = stages.index(("active-match-after-exchange", "active_match")) \
        if ("active-match-after-exchange", "active_match") in stages else -1
    readiness_index = stages.index(("active-readiness", "active_match")) \
        if ("active-readiness", "active_match") in stages else -1
    active_capture = (captures[active_index] if active_index >= 0 else None)
    return (active_index >= 0 and readiness_index == active_index + 1 and
            isinstance(active_capture, dict) and
            isinstance(active_capture.get("task01_reused_capture"), dict) and
            after_index > readiness_index and
            sum(1 for stage, token in stages
                if stage == "first-match" and token == "active_match") == 1 and
            sum(1 for stage, token in stages
                if stage == "active-readiness" and token == "active_match") == 1)


def task01_audio_parent_baseline_plan(binding: dict[str, object],
                                      captures: object,
                                      p2_confirmation_guest_sequence: object,
                                      current_guest_rows: object
                                      ) -> dict[str, object] | None:
    """Plan the child readiness capture against Task-01's immutable HUD baseline."""
    receipt = binding.get("_task01_receipt")
    if (not isinstance(receipt, dict) or not isinstance(captures, list) or
            type(p2_confirmation_guest_sequence) is not int or
            type(current_guest_rows) is not int or current_guest_rows < 1 or
            current_guest_rows > MAX_GUEST_FRAMES):
        return None
    baseline_capture = next((item for item in captures
                             if isinstance(item, dict) and
                             item.get("stage") == "first-match" and
                             item.get("token") == "active_match" and
                             isinstance(item.get("task01_reused_capture"), dict)), None)
    p2_capture = next((item for item in captures
                       if isinstance(item, dict) and
                       item.get("stage") == "p2-confirmed-character-selection" and
                       item.get("token") == "two_player_character_select" and
                       isinstance(item.get("task01_reused_capture"), dict)), None)
    readiness = receipt.get("active_round_readiness")
    baseline_binding = (baseline_capture.get("binding")
                        if isinstance(baseline_capture, dict) else None)
    p2_binding = p2_capture.get("binding") if isinstance(p2_capture, dict) else None
    baseline_sequence = (baseline_binding.get("guest_frame_sequence")
                         if isinstance(baseline_binding, dict) else None)
    p2_sequence = (p2_binding.get("guest_frame_sequence")
                   if isinstance(p2_binding, dict) else None)
    ready_sequence = (readiness.get("ready_guest_frame_sequence")
                      if isinstance(readiness, dict) else None)
    active_start = binding.get("task01_active_input_start_frame")
    if (type(baseline_sequence) is not int or
            type(p2_sequence) is not int or
            p2_sequence != p2_confirmation_guest_sequence or
            type(ready_sequence) is not int or
            ready_sequence != baseline_sequence + ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS or
            type(active_start) is not int or active_start != ready_sequence + 1 or
            readiness.get("active_input_start_frame") != active_start or
            baseline_sequence <= p2_sequence or current_guest_rows >= baseline_sequence):
        return None
    required_guest_rows = (active_start + AUDIO_WINDOW_FRAMES - 1 +
                           MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM)
    if required_guest_rows > MAX_GUEST_FRAMES:
        return None
    budget = active_round_readiness_budget(
        baseline_sequence, captures, audio_window=True,
        polls_remaining=MAX_ACTIVE_ROUND_READINESS_POLLS,
        future_capture_elapsed_overrides_ms=[ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS])
    if budget is None or budget.get("fits") is not True:
        return None
    return {
        "p2_confirmation_guest_sequence": p2_sequence,
        "parent_baseline_guest_sequence": baseline_sequence,
        "ready_guest_frame_sequence": ready_sequence,
        "active_input_start_frame": active_start,
        "required_guest_rows": required_guest_rows,
        "frontend_budget": budget,
        "parent_baseline_capture_sha256": baseline_capture.get("sha256"),
    }


def find_retroarch_bundle() -> Path:
    candidates = [Path("/Applications/RetroArch.app"),
                  Path.home() / "Applications" / "RetroArch.app"]
    for bundle in candidates:
        info_path = bundle / "Contents" / "Info.plist"
        try:
            if not bundle.is_dir() or not info_path.is_file():
                continue
            with info_path.open("rb") as stream:
                info = plistlib.load(stream)
            if (info.get("CFBundleIdentifier") == EXPECTED_FRONTEND_ID and
                    str(info.get("CFBundleShortVersionString", "")) == EXPECTED_FRONTEND_VERSION):
                return bundle
        except (OSError, plistlib.InvalidFileException, ValueError):
            continue
    raise QualificationError("identity", "pinned-frontend-unavailable")


def prepare_invocation(manifest: dict[str, object], output: Path,
                       smoke, *, audio_recording: bool = False,
                       allow_current_code: bool = False) -> dict[str, object]:
    invocation = uuid.uuid4().hex
    work = output / ("work-" + invocation)
    captures = work / "captures"
    cores = work / "cores"
    info_dir = work / "info"
    savestates = work / "savestates"
    for directory in (work, captures, cores, info_dir, savestates):
        directory.mkdir(mode=0o700)
    game = Path(manifest["game_zip"]["resolved_path"])
    bios = Path(manifest["bios_zip"]["resolved_path"])
    ordinary_core = Path(manifest["core"]["resolved_path"])
    source_core = Path(manifest["observed_core"]["resolved_path"])
    source_info = ROOT / "build/owned-debug/generated/glueyneo_libretro.info"
    importer = ROOT / "build/owned-debug/mvs_importer"
    witness_path = ROOT / "tests/libretro/retroarch_smoke.py"
    current_witness_digest = sha256_file(witness_path, 4 * 1024 * 1024)[0]
    current_route_tool_digest = sha256_file(
        Path(manifest["route_tool"]["resolved_path"]), 4 * 1024 * 1024)[0]
    if not source_core.is_file() or not source_info.is_file() or not importer.is_file():
        raise QualificationError("preflight", "current-observed-core-or-importer-unavailable")
    importer_digest = sha256_file(importer, 64 * 1024 * 1024)[0]
    if sha256_file(ordinary_core, 128 * 1024 * 1024)[0] != manifest["core"]["sha256"]:
        raise QualificationError("identity", "ordinary-core-identity-mismatch")
    if sha256_file(source_core, 128 * 1024 * 1024)[0] != manifest["observed_core"]["sha256"]:
        raise QualificationError("identity", "observed-core-identity-mismatch")
    if (Path(manifest["witness"]["resolved_path"]) != witness_path.resolve(strict=True) or
            Path(manifest["route_tool"]["resolved_path"]) !=
            (ROOT / "tools/mvs/qualify_local_lb2.py").resolve(strict=True) or
            (not allow_current_code and
             (current_witness_digest != manifest["witness"]["sha256"] or
              current_route_tool_digest != manifest["route_tool"]["sha256"]))):
        raise QualificationError("identity", "qualification-code-identity-mismatch")
    if (sha256_file(Path(manifest["resolved_visual_reference"]), MAX_CAPTURE_BYTES)[0] !=
            manifest["_visual_reference_sha256"]):
        raise QualificationError("identity", "visual-reference-identity-mismatch")
    core = cores / "glueyneo_libretro.dylib"
    info_path = info_dir / "glueyneo_libretro.info"
    try:
        shutil.copyfile(source_core, core)
        shutil.copyfile(source_info, info_path)
        core.chmod(0o600)
        info_path.chmod(0o600)
    except OSError as error:
        raise QualificationError("preflight", "matched-core-info-copy-failed") from error
    if (sha256_file(core, 128 * 1024 * 1024)[0] !=
            sha256_file(source_core, 128 * 1024 * 1024)[0] or
            sha256_file(info_path, 16 * 1024)[0] !=
            sha256_file(source_info, 16 * 1024)[0]):
        raise QualificationError("identity", "matched-core-info-copy-mismatch")
    comparison = work / "comparison.gnmv"
    try:
        imported = subprocess.run(
            [str(importer), "--selected", str(game), str(bios), str(comparison)],
            cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, check=False, timeout=45)
    except (OSError, subprocess.SubprocessError) as error:
        raise QualificationError("input", "private-selected-import-failed") from error
    if imported.returncode != 0 or not comparison.is_file():
        raise QualificationError("input", "private-selected-import-failed")
    if sha256_file(importer, 64 * 1024 * 1024)[0] != importer_digest:
        raise QualificationError("identity", "selected-importer-changed-during-preparation")
    args = argparse.Namespace(
        retroarch=find_retroarch_bundle(), core=core, content=game,
        content_route="zip", system_bios=bios, comparison_bundle=comparison)
    try:
        executable, checked_core, checked_game, frontend_identity = smoke.validate_inputs(args)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-input-identity-check-failed") from error
    if checked_core != core or checked_game != game.resolve(strict=True):
        raise QualificationError("identity", "frontend-input-path-binding-failed")
    if manifest["observed_core"]["sha256"] != sha256_file(core, 128 * 1024 * 1024)[0]:
        raise QualificationError("identity", "observed-core-identity-mismatch")
    if frontend_identity.get("retroarch_executable_sha256") != manifest["frontend"]["executable_sha256"]:
        raise QualificationError("identity", "frontend-executable-identity-mismatch")
    system_directory, bios_copy, copied_bios_digest = smoke.prepare_zip_frontend_inputs(
        work, game, bios)
    if copied_bios_digest != manifest["bios_zip"]["sha256"]:
        raise QualificationError("identity", "isolated-system-bios-copy-mismatch")
    audio_restart_dir = work / "audio-restarts"
    if audio_recording:
        audio_restart_dir.mkdir(mode=0o700)
        screenshot_directory = manifest["resolved_shared_screenshot_directory"]
        if screenshot_png_inventory(screenshot_directory):
            raise QualificationError("preflight", "shared-screenshot-directory-not-fresh")
    else:
        screenshot_directory = captures
    config = smoke.write_frontend_config(
        work, screenshot_directory, direct_log=True, system_directory=system_directory,
        savestates=savestates, null_audio=not audio_recording)
    try:
        config_text = config.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise QualificationError("preflight", "frame-step-configuration-unavailable") from error
    updated_config = upsert_frontend_config_settings(config_text, {
        "config_save_on_exit": "false",
        "libretro_directory": str(cores),
        "libretro_info_path": str(info_dir),
        "savefile_directory": str(work),
        "savestate_directory": str(savestates),
        "sort_savestates_enable": "false",
        "sort_savestates_by_content_enable": "false",
        "savestates_in_content_dir": "false",
        "input_exit_emulator": "escape",
        "input_enable_hotkey": "nul",
        "quit_press_twice": "false",
        "stdin_cmd_enable": "true",
        "network_cmd_enable": "false",
    })
    if audio_recording:
        updated_config = upsert_frontend_config_settings(updated_config or "", {
            "record_driver": "wav",
            "recording_output_directory": str(audio_restart_dir),
            "recording_config_directory": str(work),
            "audio_enable": "true",
            "audio_mute_enable": "false",
        })
    if (updated_config is None or
            not route_savestate_config_valid(updated_config, savestates)):
        raise QualificationError("preflight", "frame-step-configuration-invalid")
    try:
        config.write_text(updated_config, encoding="utf-8")
    except OSError as error:
        raise QualificationError("preflight", "frame-step-configuration-unavailable") from error
    if audio_recording and not audio_recording_config_valid(
            config.read_text(encoding="utf-8"), audio_restart_dir, work,
            screenshot_directory):
        raise QualificationError("preflight", "audio-recording-configuration-invalid")
    config_digest = sha256_file(config, 64 * 1024)[0]
    return {
        "invocation": invocation, "work": work, "captures": captures,
        "savestates": savestates,
        "output_root": output.resolve(strict=True),
        "game": game, "bios": bios, "bios_copy": bios_copy,
        "comparison": comparison, "core": core, "info": info_path,
        "executable": executable, "frontend_identity": frontend_identity,
        "config": config, "config_sha256": config_digest,
        "screenshot_directory": screenshot_directory,
        "audio_recording": audio_recording,
        "audio_restart_dir": audio_restart_dir if audio_recording else None,
        "audio_output_root": output.resolve(strict=True),
        "game_sha256": manifest["game_zip"]["sha256"],
        "bios_sha256": manifest["bios_zip"]["sha256"],
        "core_sha256": sha256_file(core, 128 * 1024 * 1024)[0],
        "info_sha256": sha256_file(info_path, 16 * 1024)[0],
        "comparison_sha256": sha256_file(comparison, 80 * 1024 * 1024)[0],
        "importer_sha256": importer_digest,
        "witness_sha256": current_witness_digest,
        "route_tool_sha256": current_route_tool_digest,
        "visual_reference_sha256": manifest["_visual_reference_sha256"],
        "ordinary_core_sha256": manifest["core"]["sha256"],
    }


def tutorial_visual_reference_feature(frame: object) -> bytes | None:
    """Sample a private, fixed HUD-free tutorial region at a normalized grid."""
    if (not isinstance(frame, tuple) or len(frame) != 4 or
            type(frame[0]) is not int or type(frame[1]) is not int or
            type(frame[2]) is not int or frame[0] <= 0 or frame[1] <= 0 or
            frame[2] not in {3, 4} or not isinstance(frame[3], bytes) or
            len(frame[3]) != frame[0] * frame[1] * frame[2]):
        return None
    width, height, channels, pixels = frame
    x0, y0, x1, y1 = TUTORIAL_REFERENCE_REGION
    sampled = bytearray()
    for grid_y in range(TUTORIAL_REFERENCE_GRID_HEIGHT):
        y = min(height - 1, int((y0 + (grid_y + 0.5) /
                                 TUTORIAL_REFERENCE_GRID_HEIGHT * (y1 - y0)) * height))
        for grid_x in range(TUTORIAL_REFERENCE_GRID_WIDTH):
            x = min(width - 1, int((x0 + (grid_x + 0.5) /
                                   TUTORIAL_REFERENCE_GRID_WIDTH * (x1 - x0)) * width))
            offset = (y * width + x) * channels
            sampled.extend(pixels[offset:offset + 3])
    return bytes(sampled)


def tutorial_visual_reference_matches(candidate: object,
                                       reference: object) -> bool:
    expected_length = TUTORIAL_REFERENCE_GRID_WIDTH * TUTORIAL_REFERENCE_GRID_HEIGHT * 3
    if (not isinstance(candidate, bytes) or not isinstance(reference, bytes) or
            len(candidate) != expected_length or len(reference) != expected_length):
        return False
    total_delta = sum(abs(actual - expected)
                      for actual, expected in zip(candidate, reference))
    return (total_delta <= math.floor(
        TUTORIAL_REFERENCE_MAX_MEAN_CHANNEL_DELTA * 255 * expected_length))


def title_logo_signature_matches(rgb: bytes) -> bool:
    """Recognize the LB2 title's three-color logo in the upper sample band."""
    if (type(rgb) is not bytes or
            len(rgb) != LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_SAMPLE_HEIGHT * 3):
        return False

    orange = blue = yellow = saturated = 0
    logo_bytes = LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_LOGO_HEIGHT * 3
    for offset in range(0, logo_bytes, 3):
        red, green, blue_channel = rgb[offset:offset + 3]
        high = max(red, green, blue_channel)
        low = min(red, green, blue_channel)
        if high - low >= 55 and high >= 100:
            saturated += 1
        if red > 150 and green > 90 and blue_channel < 110 and red * 100 > green * 112:
            orange += 1
        if (blue_channel > 120 and blue_channel * 100 > red * 120 and
                blue_channel * 100 > green * 120):
            blue += 1
        if red > 180 and green > 140 and blue_channel < 120:
            yellow += 1

    pixels = LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_SAMPLE_HEIGHT
    minimum_palette_pixels = math.ceil(pixels * 0.003)
    minimum_saturated_pixels = math.ceil(pixels * 0.05)
    return (orange >= minimum_palette_pixels and blue >= minimum_palette_pixels and
            yellow >= minimum_palette_pixels and saturated >= minimum_saturated_pixels)


def title_footer_signature_matches(rgb: bytes) -> bool:
    """Require the title capture's blue SNK/cyan copyright footer as a second cue."""
    if (type(rgb) is not bytes or
            len(rgb) != LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_SAMPLE_HEIGHT * 3):
        return False

    blue = cyan = 0
    logo_bytes = LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_LOGO_HEIGHT * 3
    for offset in range(logo_bytes, len(rgb), 3):
        red, green, blue_channel = rgb[offset:offset + 3]
        if (blue_channel > 120 and blue_channel * 100 > red * 120 and
                blue_channel * 100 > green * 120):
            blue += 1
        if (blue_channel > 100 and green > 90 and
                blue_channel * 100 > red * 125 and green * 100 > red * 115):
            cyan += 1
    return blue >= 20 and cyan >= 8


def selection_footer_signature_matches(rgb: bytes) -> bool:
    """Recognize Player Select's bright name/footer band, absent on the tutorial page."""
    if (type(rgb) is not bytes or
            len(rgb) != LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_SAMPLE_HEIGHT * 3):
        return False

    longest_run = current_run = 0
    footer_start = LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_LOGO_HEIGHT * 3
    row_bytes = LB2_TITLE_SAMPLE_WIDTH * 3
    for row in range(LB2_TITLE_FOOTER_HEIGHT):
        offset = footer_start + row * row_bytes
        bright = 0
        for pixel in range(LB2_TITLE_SAMPLE_WIDTH):
            red, green, blue = rgb[offset + pixel * 3:offset + pixel * 3 + 3]
            if min(red, green, blue) > 180 and max(red, green, blue) - min(red, green, blue) < 55:
                bright += 1
        if bright:
            current_run += 1
            longest_run = max(longest_run, current_run)
        else:
            current_run = 0
    return longest_run >= 9


def two_player_selection_text(text: str) -> bool:
    """Require OCR for the P2 label in a Player Select context.

    The selected image's P1 label is visible but OCR misses it at native size;
    its left/right slot is verified separately from the in-memory color sample.
    """
    compact = "".join(character for character in text.lower() if character.isalnum())
    if "attract" in compact or "howtoplay" in compact:
        return False
    selector_label = any(marker in compact for marker in
                          ("playerselect", "plaverselect", "characterselect"))
    return "p2" in compact and selector_label


def two_player_cursor_markers_match(rgb: bytes) -> bool:
    """Require the blue P1 and red P2 slot labels in their expected columns.

    Cursor art can carry the same colors on the opposite half of the grid.
    Restrict this test to the label columns and allow vertical placement
    changes within the sampled upper panel.
    """
    if (type(rgb) is not bytes or
            len(rgb) != LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_SAMPLE_HEIGHT * 3):
        return False

    def largest_color_component(x0: int, x1: int, predicate) -> int:
        remaining = set()
        for y in range(LB2_TITLE_LOGO_HEIGHT):
            for x in range(x0, x1):
                offset = (y * LB2_TITLE_SAMPLE_WIDTH + x) * 3
                if predicate(*rgb[offset:offset + 3]):
                    remaining.add((x, y))
        largest = 0
        while remaining:
            component = 0
            pending = [remaining.pop()]
            while pending:
                x, y = pending.pop()
                component += 1
                for next_y in range(max(0, y - 1),
                                    min(LB2_TITLE_LOGO_HEIGHT, y + 2)):
                    for next_x in range(max(x0, x - 1), min(x1, x + 2)):
                        point = (next_x, next_y)
                        if point in remaining:
                            remaining.remove(point)
                            pending.append(point)
            largest = max(largest, component)
        return largest

    p1_blue = largest_color_component(
        14, 24,
        lambda red, green, blue: blue > 120 and blue * 100 > red * 120 and
        blue * 100 > green * 100)
    p2_red = largest_color_component(
        40, 50,
        lambda red, green, blue: red > 145 and red * 100 > green * 125 and
        red * 100 > blue * 115)
    return p1_blue >= 3 and p2_red >= 4


def selector_cursor_evidence(capture_sha256: str) -> dict[str, object]:
    return {
        "p1_slot": "first-row-left", "p2_slot": "first-row-right",
        "p1_marker": "blue", "p2_marker": "red",
        "selection_footer": True,
        "capture_sha256": capture_sha256,
    }


def selector_cursor_evidence_valid(capture: dict[str, object]) -> bool:
    capture_sha256 = capture.get("sha256")
    evidence = capture.get("selector_cursor_evidence")
    return (isinstance(capture_sha256, str) and len(capture_sha256) == 64 and
            isinstance(evidence, dict) and
            evidence == selector_cursor_evidence(capture_sha256))


def active_health_bars_match(rgb: bytes) -> bool:
    """Require paired horizontal health bars with a clear timer gap."""
    width = LB2_ACTIVE_SAMPLE_WIDTH
    height = LB2_ACTIVE_SAMPLE_HEIGHT
    if type(rgb) is not bytes or len(rgb) != width * height * 3:
        return False

    def longest_run(y: int, x0: int, x1: int) -> int:
        best = run = 0
        for x in range(x0, x1):
            offset = (y * width + x) * 3
            red, green, blue = rgb[offset:offset + 3]
            if (red > 120 and green > 100 and red * 100 > blue * 130 and
                    green * 100 > blue * 125):
                run += 1
                best = max(best, run)
            else:
                run = 0
        return best

    return any(longest_run(y, 0, 60) >= 34 and
               longest_run(y, 68, width) >= 34 for y in range(height))


def active_timer_marker_match(rgb: bytes) -> bool:
    """Require bright timer pixels inside the center gap between the bars."""
    width = LB2_ACTIVE_SAMPLE_WIDTH
    height = LB2_ACTIVE_SAMPLE_HEIGHT
    if type(rgb) is not bytes or len(rgb) != width * height * 3:
        return False
    bright_pixels = 0
    for y in range(height):
        for x in range(50, 78):
            offset = (y * width + x) * 3
            red, green, blue = rgb[offset:offset + 3]
            if red > 180 and green > 180 and blue > 180:
                bright_pixels += 1
    return bright_pixels >= 8


def active_hud_pixel_signature_match(rgb: bytes) -> bool:
    return active_health_bars_match(rgb) and active_timer_marker_match(rgb)


def active_match_texts_match(left_text: str, right_text: str,
                             timer_text: str) -> bool:
    """Use separate player-name crops and the centered timer crop."""
    left = "".join(character for character in left_text.lower() if character.isalnum())
    right = "".join(character for character in right_text.lower() if character.isalnum())
    timer = "".join(character for character in timer_text.lower() if character.isalnum())
    digits = "".join(character for character in timer if character.isdigit())
    return "kaede" in left and "moriya" in right and len(digits) >= 2


def active_match_capture_evidence(capture_sha256: str,
                                 timer_roi_mask: str,
                                 round_intro_present: bool,
                                 round_intro_graphic_present: bool = False
                                 ) -> dict[str, object]:
    return {
        "left_player_name": "Kaede", "right_player_name": "Moriya",
        "center_timer": True, "paired_health_bars": True,
        "layout": "two-player-hud-v1", "capture_sha256": capture_sha256,
        "timer_roi_mask": timer_roi_mask,
        "round_intro_present": round_intro_present,
        "round_intro_graphic_present": round_intro_graphic_present,
    }


def active_match_capture_evidence_valid(capture: dict[str, object]) -> bool:
    capture_sha256 = capture.get("sha256")
    evidence = capture.get("active_match_evidence")
    return (isinstance(capture_sha256, str) and len(capture_sha256) == 64 and
            isinstance(evidence, dict) and
            active_round_readiness_observation_valid({
                "timer_roi_mask": evidence.get("timer_roi_mask"),
                "round_intro_present": evidence.get("round_intro_present"),
                "round_intro_graphic_present": evidence.get(
                    "round_intro_graphic_present")}) and
            evidence == active_match_capture_evidence(
                capture_sha256, evidence["timer_roi_mask"],
                evidence["round_intro_present"],
                evidence["round_intro_graphic_present"]))


def first_match_capture_schedule_valid(schedule: object, captures: object, *,
                                       audio_window: bool,
                                       readiness: object = None,
                                       active_input_start_frame: object = None
                                       ) -> bool:
    """Validate P2-relative timing and the single permitted neutral fallback."""
    if (not isinstance(schedule, dict) or
            set(schedule) != {
                "policy", "p2_confirmation_guest_sequence",
                "first_capture_target_guest_sequence",
                "fallback_neutral_guest_rows", "max_capture_attempts",
                "audio_window_frames", "first_required_guest_rows",
                "required_guest_rows", "frontend_budget", "capture_attempts",
                "runtime_frontend_budget_checks"} or
            not isinstance(captures, list) or
            not all(isinstance(item, dict) for item in captures)):
        return False
    expected_policy = (TASK01_PARENT_BASELINE_READINESS_POLICY if audio_window
                       else FIRST_MATCH_CAPTURE_POLICY)
    expected_fallback_rows = (0 if audio_window else
                              FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS)
    expected_attempt_limit = (0 if audio_window else
                              MAX_FIRST_MATCH_CAPTURE_ATTEMPTS)
    if (schedule.get("policy") != expected_policy or
            schedule.get("fallback_neutral_guest_rows") != expected_fallback_rows or
            schedule.get("max_capture_attempts") != expected_attempt_limit or
            schedule.get("audio_window_frames") != (
                AUDIO_WINDOW_FRAMES if audio_window else len(ROUTE_MASKS))):
        return False
    p2_captures = [item for item in captures
                   if item.get("stage") == "p2-confirmed-character-selection" and
                   item.get("token") == "two_player_character_select"]
    first_match_captures = [item for item in captures
                            if item.get("stage") == "first-match"]
    if len(p2_captures) != 1:
        return False
    p2_binding = p2_captures[0].get("binding")
    p2_sequence = (p2_binding.get("guest_frame_sequence")
                   if isinstance(p2_binding, dict) else None)
    if audio_window:
        baseline_captures = [item for item in captures
                             if item.get("stage") == "first-match" and
                             item.get("token") == "active_match"]
        readiness_captures = [item for item in captures
                              if item.get("stage") == "active-readiness" and
                              item.get("token") == "active_match"]
        baseline = baseline_captures[0] if len(baseline_captures) == 1 else None
        baseline_binding = baseline.get("binding") if isinstance(baseline, dict) else None
        baseline_sequence = (baseline_binding.get("guest_frame_sequence")
                             if isinstance(baseline_binding, dict) else None)
        ready_capture = readiness_captures[0] if len(readiness_captures) == 1 else None
        ready_binding = (ready_capture.get("binding")
                         if isinstance(ready_capture, dict) else None)
        ready_sequence = (ready_binding.get("guest_frame_sequence")
                          if isinstance(ready_binding, dict) else None)
        budget = schedule.get("frontend_budget")
        checks = schedule.get("runtime_frontend_budget_checks")
        required_guest_rows = (
            active_input_start_frame + AUDIO_WINDOW_FRAMES - 1 +
            MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM
            if type(active_input_start_frame) is int else None)
        if (schedule.get("policy") != TASK01_PARENT_BASELINE_READINESS_POLICY or
                schedule.get("fallback_neutral_guest_rows") != 0 or
                schedule.get("max_capture_attempts") != 0 or
                schedule.get("p2_confirmation_guest_sequence") != p2_sequence or
                type(p2_sequence) is not int or
                type(baseline_sequence) is not int or
                baseline_sequence <= p2_sequence or
                schedule.get("first_capture_target_guest_sequence") != baseline_sequence or
                schedule.get("first_required_guest_rows") != required_guest_rows or
                schedule.get("required_guest_rows") != required_guest_rows or
                type(required_guest_rows) is not int or
                required_guest_rows > MAX_GUEST_FRAMES or
                len(baseline_captures) != 1 or len(readiness_captures) != 1 or
                not isinstance(baseline.get("task01_reused_capture"), dict) or
                "task01_reused_capture" in ready_capture or
                ready_sequence != baseline_sequence + ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS or
                not isinstance(readiness, dict) or
                readiness.get("ready_guest_frame_sequence") != ready_sequence or
                readiness.get("active_input_start_frame") != active_input_start_frame or
                readiness.get("baseline_capture_sha256") != baseline.get("sha256") or
                readiness.get("baseline_guest_frame_sequence") != baseline_sequence or
                budget != readiness.get("budget_before_poll") or
                not isinstance(budget, dict) or budget.get("fits") is not True or
                budget.get("required_guest_rows") != required_guest_rows or
                not isinstance(checks, list) or len(checks) != 1 or
                checks[0] != {
                    "after_capture_guest_sequence": ready_sequence,
                    "purpose": "task01-readiness-and-audio-window",
                    "budget": readiness.get("budget_after_poll"),
                } or
                not isinstance(readiness.get("budget_after_poll"), dict) or
                readiness["budget_after_poll"].get("fits") is not True or
                readiness["budget_after_poll"].get("required_guest_rows") !=
                    required_guest_rows or
                schedule.get("capture_attempts") != []):
            return False
        return True
    plan = first_match_capture_plan(
        p2_sequence, p2_sequence, audio_window=audio_window)
    if (plan is None or
            schedule.get("p2_confirmation_guest_sequence") != p2_sequence or
            schedule.get("first_capture_target_guest_sequence") !=
                plan["first_capture_target_guest_sequence"] or
            schedule.get("first_required_guest_rows") !=
                plan["first_required_guest_rows"] or
            schedule.get("required_guest_rows") != plan["required_guest_rows"]):
        return False
    pre_match_captures = [item for item in captures
                          if item.get("stage") not in {
                              "first-match", "active-readiness",
                              "active-match-before-exchange",
                              "active-match-after-exchange"}]
    expected_frontend_budget = first_match_frontend_budgets(
        plan, pre_match_captures, audio_window=audio_window)
    if (expected_frontend_budget is None or
            schedule.get("frontend_budget") != expected_frontend_budget or
            not expected_frontend_budget["first_capture"].get("fits")):
        return False
    attempts = schedule.get("capture_attempts")
    if (not isinstance(attempts, list) or
            len(attempts) not in (1, MAX_FIRST_MATCH_CAPTURE_ATTEMPTS) or
            len(attempts) != len(first_match_captures)):
        return False
    for evidence, capture in zip(attempts, first_match_captures):
        if (not isinstance(evidence, dict) or
                set(evidence) != {"guest_sequence", "token"}):
            return False
        binding = capture.get("binding")
        sequence = (binding.get("guest_frame_sequence")
                    if isinstance(binding, dict) else None)
        if (type(sequence) is not int or
                evidence.get("guest_sequence") != sequence or
                evidence.get("token") != capture.get("token")):
            return False
    first_target = plan["first_capture_target_guest_sequence"]
    first_sequence = attempts[0]["guest_sequence"]
    if (type(first_sequence) is not int or
            not first_target <= first_sequence <=
                plan["latest_first_capture_guest_sequence"]):
        return False
    if len(attempts) == 1:
        expected_runtime_checks = 1 if attempts[0].get("token") == "active_match" else 0
        checks = schedule.get("runtime_frontend_budget_checks")
        if (not isinstance(checks, list) or len(checks) != expected_runtime_checks or
                (expected_runtime_checks and not _first_match_runtime_budget_check_valid(
                    checks[0], attempts[0]["guest_sequence"], captures,
                    audio_window=audio_window, fallback=False))):
            return False
        return attempts[0].get("token") == "active_match"
    fallback_target = (first_sequence +
                       FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS)
    fallback_sequence = attempts[1]["guest_sequence"]
    checks = schedule.get("runtime_frontend_budget_checks")
    return (
        isinstance(checks, list) and len(checks) == 2 and
        _first_match_runtime_budget_check_valid(
            checks[0], first_sequence, captures, audio_window=audio_window,
            fallback=True) and
        _first_match_runtime_budget_check_valid(
            checks[1], fallback_sequence, captures, audio_window=audio_window,
            fallback=False) and
        attempts[0].get("token") != "active_match" and
        attempts[1].get("token") == "active_match" and
        type(fallback_sequence) is int and
        fallback_target <= fallback_sequence <=
            fallback_target + MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS)


def _first_match_runtime_budget_check_valid(check: object, capture_sequence: int,
                                            captures: list[dict[str, object]], *,
                                            audio_window: bool,
                                            fallback: bool) -> bool:
    purpose = ("fallback-window-and-final-capture" if fallback else
               "window-and-final-capture")
    future_capture_reserves = (
        ([ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS] * 2 if fallback else
         [ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS])
        if audio_window else
        ([FIRST_MATCH_CAPTURE_RESERVE_MS,
          ACTIVE_READINESS_CAPTURE_RESERVE_MS,
          ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS] if fallback else
         [ACTIVE_READINESS_CAPTURE_RESERVE_MS,
          ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]))
    window = AUDIO_WINDOW_FRAMES if audio_window else len(ROUTE_MASKS)
    if (not isinstance(check, dict) or set(check) != {
            "after_capture_guest_sequence", "purpose", "budget"} or
            check.get("after_capture_guest_sequence") != capture_sequence or
            check.get("purpose") != purpose):
        return False
    matching = [item for item in captures
                if item.get("stage") == "first-match" and
                isinstance(item.get("binding"), dict) and
                type(item["binding"].get("guest_frame_sequence")) is int and
                item["binding"]["guest_frame_sequence"] <= capture_sequence]
    if not matching:
        return False
    through_capture = matching[-1]
    through_index = next(index for index, item in enumerate(captures)
                         if item is through_capture)
    prior_captures = captures[:through_index + 1]
    required_guest_rows = (capture_sequence +
                           (FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS +
                            MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS
                            if fallback else 0) + window +
                           MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM)
    expected = capture_frontend_budget(
        required_guest_rows, prior_captures,
        future_capture_count=len(future_capture_reserves),
        future_capture_elapsed_overrides_ms=future_capture_reserves)
    return (expected is not None and expected.get("fits") is True and
            check.get("budget") == expected)


def active_candidate_pause_evidence_valid(capture: dict[str, object], *,
                                         required: bool = False) -> bool:
    evidence = capture.get("classification_pause")
    if evidence is None:
        return not required
    if not isinstance(evidence, dict):
        return False
    required_keys = {
            "status", "pause_command", "pause_confirmed_guest_frame_sequence",
            "pause_confirmed_video_sequence", "ocr_completed_guest_frame_sequence",
            "ocr_completed_video_sequence", "guest_rows_stable_during_ocr",
            "resume_command", "resume_ack_guest_frame_sequence",
            "resume_ack_sampled_mask"}
    pause_command = evidence.get("pause_command")
    held_step = evidence.get("held_neutral_frame_step")
    if capture.get("stage") == "active-readiness" and pause_command != "FRAMEADVANCE_HELD":
        return False
    if pause_command == "FRAMEADVANCE_HELD":
        if (capture.get("stage") != "active-readiness" or
                not active_round_held_frame_step_matches_capture(
                    held_step, evidence.get("pause_confirmed_guest_frame_sequence"))):
            return False
        required_keys.add("held_neutral_frame_step")
    elif pause_command != "PAUSE_TOGGLE" or "held_neutral_frame_step" in evidence:
        return False
    if set(evidence) != required_keys:
        return False
    binding = capture.get("binding")
    sample_interval = binding.get("sample_sequence_interval") if isinstance(binding, dict) else None
    video_interval = binding.get("successful_video_interval") if isinstance(binding, dict) else None
    paused_guest = evidence.get("pause_confirmed_guest_frame_sequence")
    paused_video = evidence.get("pause_confirmed_video_sequence")
    if (evidence.get("guest_rows_stable_during_ocr") is not True or
            type(paused_guest) is not int or type(paused_video) is not int or
            evidence.get("ocr_completed_guest_frame_sequence") != paused_guest or
            evidence.get("ocr_completed_video_sequence") != paused_video or
            not isinstance(sample_interval, list) or len(sample_interval) != 2 or
            any(type(value) is not int for value in sample_interval) or
            sample_interval[1] > paused_guest or
            not isinstance(video_interval, list) or len(video_interval) != 2 or
            any(type(value) is not int for value in video_interval) or
            video_interval[1] > paused_video):
        return False
    if evidence.get("status") == "accepted":
        return (capture.get("stage") in {"first-match", "active-readiness"} and
                capture.get("token") == "active_match" and
                evidence.get("resume_command") is None and
                evidence.get("resume_ack_guest_frame_sequence") is None and
                evidence.get("resume_ack_sampled_mask") is None)
    if evidence.get("status") == "rejected":
        return (capture.get("stage") in {"first-match", "active-readiness"} and
                capture.get("token") != "active_match" and
                evidence.get("resume_command") == "PAUSE_TOGGLE" and
                type(evidence.get("resume_ack_guest_frame_sequence")) is int and
                evidence["resume_ack_guest_frame_sequence"] == paused_guest + 1 and
                evidence.get("resume_ack_sampled_mask") == 0)
    return False


ACTIVE_HUD_OBSERVER_SWIFT = r'''import Foundation
import Vision
import ImageIO
import CoreGraphics
func emit(_ line: String) {
    FileHandle.standardOutput.write((line + "\n").data(using: .utf8)!)
}
func normalized(_ value: String) -> String {
    return value.lowercased().filter { $0.isLetter || $0.isNumber }
}
func loadImage(_ path: String) -> CGImage? {
    let url = URL(fileURLWithPath: path)
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(source, 0, nil)
}
func sample(_ image: CGImage) -> [UInt8]? {
    let cropHeight = max(1, image.height / 4)
    guard let crop = image.cropping(to: CGRect(x: 0, y: 0,
                                               width: image.width,
                                               height: cropHeight)) else { return nil }
    let width = 128
    let height = 24
    var rgba = [UInt8](repeating: 0, count: width * height * 4)
    var rendered = false
    rgba.withUnsafeMutableBytes { storage in
        guard let context = CGContext(data: storage.baseAddress,
                                      width: width, height: height,
                                      bitsPerComponent: 8, bytesPerRow: width * 4,
                                      space: CGColorSpaceCreateDeviceRGB(),
                                      bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue |
                                          CGBitmapInfo.byteOrder32Big.rawValue) else { return }
        context.interpolationQuality = .none
        context.draw(crop, in: CGRect(x: 0, y: 0,
                                      width: width, height: height))
        rendered = true
    }
    if !rendered { return nil }
    var rgb = [UInt8]()
    rgb.reserveCapacity(width * height * 3)
    for offset in stride(from: 0, to: rgba.count, by: 4) {
        rgb.append(rgba[offset])
        rgb.append(rgba[offset + 1])
        rgb.append(rgba[offset + 2])
    }
    return rgb
}
func resized(_ image: CGImage, _ scale: Int) -> CGImage? {
    guard let context = CGContext(data: nil, width: image.width * scale,
                                  height: image.height * scale,
                                  bitsPerComponent: 8, bytesPerRow: 0,
                                  space: CGColorSpaceCreateDeviceRGB(),
                                  bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue |
                                      CGBitmapInfo.byteOrder32Big.rawValue) else { return nil }
    context.interpolationQuality = .high
    context.draw(image, in: CGRect(x: 0, y: 0,
                                   width: image.width * scale,
                                   height: image.height * scale))
    return context.makeImage()
}
func recognizeNamesAndTimer(_ image: CGImage) -> String {
    let imageWidth = CGFloat(image.width)
    let imageHeight = CGFloat(image.height)
    let cropHeight = imageHeight * 0.25
    guard let leftCrop = image.cropping(to: CGRect(
              x: 0, y: 0, width: imageWidth * 0.45, height: cropHeight)),
          let rightCrop = image.cropping(to: CGRect(
              x: imageWidth * 0.55, y: 0, width: imageWidth * 0.45,
              height: cropHeight)),
          let timerCrop = image.cropping(to: CGRect(
              x: imageWidth * 0.40, y: 0, width: imageWidth * 0.20,
              height: cropHeight)),
          let introCrop = image.cropping(to: CGRect(
              x: imageWidth * 0.25, y: imageHeight * 0.18,
              width: imageWidth * 0.50, height: imageHeight * 0.64)),
          let left = resized(leftCrop, 6), let right = resized(rightCrop, 6),
          let timer = resized(timerCrop, 8),
          let intro = resized(introCrop, 2) else { return "O|0|0|0|0" }
    let gap = 32
    let timerStart = left.width + gap
    let rightStart = timerStart + timer.width + gap
    let width = rightStart + right.width + gap
    let baseHeight = max(left.height, max(timer.height, right.height))
    let introY = baseHeight + gap
    let height = introY + intro.height
    guard let context = CGContext(data: nil, width: width, height: height,
                                  bitsPerComponent: 8, bytesPerRow: 0,
                                  space: CGColorSpaceCreateDeviceRGB(),
                                      bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue |
                                      CGBitmapInfo.byteOrder32Big.rawValue) else { return "O|0|0|0|0" }
    context.setFillColor(CGColor(gray: 0, alpha: 1))
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    context.draw(left, in: CGRect(x: 0, y: (height - left.height) / 2,
                                  width: left.width, height: left.height))
    context.draw(timer, in: CGRect(x: timerStart, y: (height - timer.height) / 2,
                                   width: timer.width, height: timer.height))
    context.draw(right, in: CGRect(x: rightStart, y: (height - right.height) / 2,
                                   width: right.width, height: right.height))
    context.draw(intro, in: CGRect(x: timerStart, y: introY,
                                   width: intro.width, height: intro.height))
    guard let montage = context.makeImage() else { return "O|0|0|0|0" }
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    do {
        try VNImageRequestHandler(cgImage: montage, options: [:]).perform([request])
    } catch {
        return "O|0|0|0|0"
    }
    var leftName = false
    var rightName = false
    var centerTimer = false
    var roundIntroPresent = false
    for observation in request.results ?? [] {
        guard let candidate = observation.topCandidates(1).first else { continue }
        let value = normalized(candidate.string)
        let x = observation.boundingBox.midX * CGFloat(width)
        let y = observation.boundingBox.midY * CGFloat(height)
        if x < CGFloat(left.width) && value.contains("kaede") {
            leftName = true
        } else if x >= CGFloat(rightStart) && value.contains("moriya") {
            rightName = true
        } else if x >= CGFloat(timerStart) && x < CGFloat(rightStart) &&
                    value.filter({ $0.isNumber }).count >= 2 {
            centerTimer = true
        } else if y >= CGFloat(baseHeight) && x >= CGFloat(timerStart) &&
                    x < CGFloat(timerStart + intro.width) {
            roundIntroPresent = roundIntroPresent || value.contains("round") ||
                value.contains("ready") || value.contains("fight") || value == "go"
        }
    }
    return "O|" + (leftName ? "1" : "0") + "|" +
           (rightName ? "1" : "0") + "|" + (centerTimer ? "1" : "0") + "|" +
           (roundIntroPresent ? "1" : "0")
}
func rgbSample(_ source: CGImage, _ width: Int, _ sampleHeight: Int) -> [UInt8]? {
    var rgba = [UInt8](repeating: 0, count: width * sampleHeight * 4)
    var rendered = false
    rgba.withUnsafeMutableBytes { storage in
        guard let context = CGContext(data: storage.baseAddress,
                                      width: width, height: sampleHeight,
                                      bitsPerComponent: 8,
                                      bytesPerRow: width * 4,
                                      space: CGColorSpaceCreateDeviceRGB(),
                                      bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue |
                                          CGBitmapInfo.byteOrder32Big.rawValue) else { return }
        context.interpolationQuality = .none
        context.draw(source, in: CGRect(x: 0, y: 0, width: width,
                                        height: sampleHeight))
        rendered = true
    }
    if !rendered { return nil }
    var pixels = [UInt8]()
    pixels.reserveCapacity(width * sampleHeight * 3)
    for offset in stride(from: 0, to: rgba.count, by: 4) {
        pixels.append(rgba[offset])
        pixels.append(rgba[offset + 1])
        pixels.append(rgba[offset + 2])
    }
    return pixels
}
func recognizeText(_ image: CGImage) -> [String] {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    do {
        try VNImageRequestHandler(cgImage: image, options: [:]).perform([request])
    } catch {
        return []
    }
    return (request.results ?? []).compactMap {
        $0.topCandidates(1).first?.string.lowercased()
    }
}
func recognizeSceneText(_ image: CGImage) -> String {
    var recognized = recognizeText(image)
    let panelRect = CGRect(x: CGFloat(image.width) * 0.08,
                           y: CGFloat(image.height) * 0.20,
                           width: CGFloat(image.width) * 0.84,
                           height: CGFloat(image.height) * 0.60)
    if let panel = image.cropping(to: panelRect),
       let enlargedPanel = resized(panel, 2) {
        recognized.append(contentsOf: recognizeText(enlargedPanel))
    }
    let text = recognized.joined(separator: " ").replacingOccurrences(
        of: "[^a-z0-9]+", with: " ", options: .regularExpression)
    return String(text.prefix(1024))
}
func classifyScene(_ image: CGImage) -> String {
    let width = 64
    let logoHeight = 32
    let footerHeight = 24
    let logoRect = CGRect(x: CGFloat(image.width) * 0.05,
                          y: CGFloat(image.height) * 0.08,
                          width: CGFloat(image.width) * 0.90,
                          height: CGFloat(image.height) * 0.50)
    let footerRect = CGRect(x: CGFloat(image.width) * 0.05,
                            y: CGFloat(image.height) * 0.72,
                            width: CGFloat(image.width) * 0.90,
                            height: CGFloat(image.height) * 0.28)
    let text = recognizeSceneText(image)
    guard let logo = image.cropping(to: logoRect),
          let footer = image.cropping(to: footerRect),
          let logoRGB = rgbSample(logo, width, logoHeight),
          let footerRGB = rgbSample(footer, width, footerHeight) else {
        return "unknown|" + text
    }
    let encoded = Data(logoRGB + footerRGB).base64EncodedString()
    return "sample|" + encoded + "|" + text
}
var cachedPath = ""
var cachedImage: CGImage?
while let input = readLine() {
    let fields = input.split(separator: "\t", maxSplits: 1,
                             omittingEmptySubsequences: false).map(String.init)
    if fields.count != 2 || fields[1].isEmpty || fields[1].count > 4096 {
        emit("E")
        continue
    }
    let operation = fields[0]
    let path = fields[1]
    if operation == "S" {
        cachedPath = path
        cachedImage = loadImage(path)
        guard let image = cachedImage, let rgb = sample(image) else {
            emit("S|error")
            continue
        }
        emit("S|" + Data(rgb).base64EncodedString())
    } else if operation == "C" {
        if cachedPath != path {
            cachedPath = path
            cachedImage = loadImage(path)
        }
        guard let image = cachedImage else {
            emit("unknown|")
            continue
        }
        emit(classifyScene(image))
    } else if operation == "O" {
        if cachedPath != path {
            cachedPath = path
            cachedImage = loadImage(path)
        }
        guard let image = cachedImage else {
            emit("O|0|0|0|0")
            continue
        }
        emit(recognizeNamesAndTimer(image))
    } else {
        emit("E")
    }
}
'''


class ActiveHUDObserver:
    """Keep bounded image sampling and Vision classification in one process."""
    def __init__(self, deadline: float):
        self.process: subprocess.Popen[str] | None = None
        self.warm = False
        try:
            self.process = subprocess.Popen(
                ["/usr/bin/swift", "-e", ACTIVE_HUD_OBSERVER_SWIFT],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, bufsize=1,
                env=smoke_environment())
        except (OSError, subprocess.SubprocessError) as error:
            raise QualificationError(
                "observations", "active-hud-observer-unavailable") from error
        try:
            route_time_remaining(deadline)
        except QualificationError:
            self.close()
            raise

    def _exchange(self, command: str, deadline: float) -> str:
        process = self.process
        if (process is None or process.poll() is not None or
                process.stdin is None or process.stdout is None):
            raise QualificationError("observations", "active-hud-observer-exited")
        remaining = route_time_remaining(deadline)
        try:
            process.stdin.write(command + "\n")
            process.stdin.flush()
            readable, _, _ = select.select(
                [process.stdout], [], [], min(8.0, remaining))
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            raise QualificationError(
                "observations", "active-hud-observer-communication-failed") from error
        if not readable:
            route_time_remaining(deadline)
            raise QualificationError("observations", "active-hud-observer-response-timeout")
        try:
            line = process.stdout.readline(MAX_ACTIVE_OBSERVER_LINE_BYTES + 1)
        except (OSError, ValueError) as error:
            raise QualificationError(
                "observations", "active-hud-observer-communication-failed") from error
        route_time_remaining(deadline)
        if (not line.endswith("\n") or
                len(line.encode("utf-8", errors="replace")) >
                MAX_ACTIVE_OBSERVER_LINE_BYTES):
            raise QualificationError("observations", "active-hud-observer-response-invalid")
        self.warm = True
        return line.rstrip("\n")

    @staticmethod
    def _capture_path(path: Path) -> str:
        try:
            path_text = str(path.resolve(strict=True))
        except OSError as error:
            raise QualificationError("video", "capture-copy-verification-failed") from error
        if any(character in path_text for character in "\r\n\t"):
            raise QualificationError("video", "capture-copy-verification-failed")
        return path_text

    def classify_scene_capture(self, path: Path, deadline: float,
                               stage: str | None = None) -> str:
        del stage  # Stage-specific predicates remain in the Python classifier.
        path_text = self._capture_path(path)
        line = self._exchange("C\t" + path_text, deadline)
        if (line == "unknown|" or line.startswith("unknown|") or
                line.startswith("sample|")):
            return line
        raise QualificationError("observations", "active-hud-observer-response-invalid")

    def classify(self, path: Path, deadline: float, *,
                 on_pixel_candidate=None) -> tuple[
            str, str] | tuple[str, str, dict[str, object] | None]:
        path_text = self._capture_path(path)
        sample_reply = self._exchange("S\t" + path_text, deadline)
        if not sample_reply.startswith("S|"):
            raise QualificationError("observations", "active-hud-observer-response-invalid")
        try:
            sample = base64.b64decode(sample_reply[2:], validate=True)
        except (binascii.Error, ValueError):
            return "unknown", ""
        expected = LB2_ACTIVE_SAMPLE_WIDTH * LB2_ACTIVE_SAMPLE_HEIGHT * 3
        if (len(sample) != expected or
                not active_hud_pixel_signature_match(sample)):
            return "unknown", ""
        timer_roi_mask = active_timer_roi_mask_from_rgb(sample)
        if timer_roi_mask is None:
            return "unknown", ""
        if on_pixel_candidate is not None:
            on_pixel_candidate()
        ocr_reply = self._exchange("O\t" + path_text, deadline)
        fields = ocr_reply.split("|")
        if (len(fields) != 5 or fields[:4] != ["O", "1", "1", "1"] or
                fields[4] not in {"0", "1"}):
            return "unknown", ""
        capture_sha256, _size = sha256_file(path, MAX_CAPTURE_BYTES)
        evidence = active_match_capture_evidence(
            capture_sha256, timer_roi_mask, fields[4] == "1", False)
        return ("active_match", "Kaede Moriya timer",
                evidence)

    def close(self) -> None:
        process = self.process
        self.process = None
        if process is None:
            return
        try:
            if process.stdin is not None:
                process.stdin.close()
            process.wait(timeout=2.0)
        except (OSError, subprocess.TimeoutExpired, ValueError):
            try:
                process.terminate()
                process.wait(timeout=0.5)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    process.kill()
                    process.wait(timeout=0.5)
                except (OSError, subprocess.TimeoutExpired):
                    pass


def classify_active_capture_with_pause(observer, path: Path, deadline: float, *,
                                       pause_candidate, current_position,
                                       resume_after_rejection):
    """Freeze only pixel candidates during OCR; resume rejected candidates exactly once."""
    pause_evidence = None

    def pause_on_candidate():
        nonlocal pause_evidence
        if pause_evidence is not None:
            raise QualificationError("schedule", "active-candidate-paused-more-than-once")
        evidence = pause_candidate()
        if (not isinstance(evidence, dict) or
                type(evidence.get("guest_frame_sequence")) is not int or
                type(evidence.get("successful_video_sequence")) is not int or
                type(evidence.get("guest_row_count")) is not int or
                evidence["guest_frame_sequence"] <= 0 or
                evidence["successful_video_sequence"] <= 0 or
                evidence["guest_row_count"] <= 0):
            raise QualificationError("schedule", "active-candidate-pause-evidence-invalid")
        pause_evidence = evidence

    classification = observer.classify(
        path, deadline, on_pixel_candidate=pause_on_candidate)
    if pause_evidence is None:
        return classification, None
    current = current_position()
    if (not isinstance(current, dict) or
            current.get("guest_frame_sequence") != pause_evidence["guest_frame_sequence"] or
            current.get("successful_video_sequence") !=
                pause_evidence["successful_video_sequence"]):
        raise QualificationError("schedule", "guest-frame-advanced-during-active-classification")
    accepted = classification[0] == "active_match"
    result = {
        "status": "accepted" if accepted else "rejected",
        "pause_command": "PAUSE_TOGGLE",
        "pause_confirmed_guest_frame_sequence": pause_evidence["guest_frame_sequence"],
        "pause_confirmed_video_sequence": pause_evidence["successful_video_sequence"],
        "ocr_completed_guest_frame_sequence": current["guest_frame_sequence"],
        "ocr_completed_video_sequence": current["successful_video_sequence"],
        "guest_rows_stable_during_ocr": True,
        "resume_command": None,
        "resume_ack_guest_frame_sequence": None,
        "resume_ack_sampled_mask": None,
    }
    if not accepted:
        resumed = resume_after_rejection(pause_evidence)
        if (not isinstance(resumed, dict) or
                resumed.get("guest_frame_sequence") !=
                    pause_evidence["guest_frame_sequence"] + 1 or
                resumed.get("sampled_mask") != 0):
            raise QualificationError("schedule", "active-candidate-resume-ack-invalid")
        result.update(resume_command="PAUSE_TOGGLE",
                      resume_ack_guest_frame_sequence=resumed["guest_frame_sequence"],
                      resume_ack_sampled_mask=resumed["sampled_mask"])
    return classification, result


def classify_capture_text(text: str) -> str:
    """Map private OCR text to a finite token, with an explicit attract/demo veto."""
    compact = "".join(character for character in text.lower() if character.isalnum())
    if "attract" in compact:
        return "unknown"
    if "howtoplay" in compact:
        return "how_to_play"
    if ability_prompt_text(text):
        return "ability_prompt_interstitial"
    if "lastblade2" in compact or "lastbladeii" in compact:
        return "title"
    if ("kaede" in compact and "moriya" in compact and
            any(marker in compact for marker in ("time", "fight", "99"))):
        return "active_match"
    if "select" in compact and ("character" in compact or "player" in compact):
        return "character_select"
    if "kaede" in compact or "moriya" in compact:
        return "fighter_text"
    return "unknown"


def ability_prompt_text(text: str) -> bool:
    """Recognize a combined Speed/Power mode prompt as a non-passing screen."""
    compact = "".join(character for character in text.lower() if character.isalnum())
    return ("speed" in compact and "power" in compact and
            any(marker in compact for marker in ("mode", "select", "style", "type")))


def record_ability_prompt_checkpoint(attempt: dict[str, object],
                                    capture: dict[str, object]) -> None:
    if (capture.get("token") == "ability_prompt_interstitial" and
            "ability_prompt_interstitial" not in attempt["ordered_checkpoints"]):
        attempt["ordered_checkpoints"].append("ability_prompt_interstitial")


def classify_capture(path: Path, deadline: float,
                     stage: str | None = None, *, observer=None,
                     tutorial_reference_feature: bytes | None = None,
                     tutorial_capture_feature: bytes | None = None) -> tuple[
                         str, str] | tuple[str, str, dict[str, object] | None]:
    """Return a finite visual token and private recognized text."""
    if observer is not None:
        try:
            line = observer.classify_scene_capture(path, deadline, stage)
        except QualificationError:
            raise
        except Exception:
            return "unknown", ""
        return classify_capture_reply(
            line, stage, path, tutorial_reference_feature,
            tutorial_capture_feature)

    source = r'''import Foundation
import Vision
import CoreGraphics
import ImageIO
let path = ProcessInfo.processInfo.environment["GLUEYNEO_LB2_CAPTURE"]!
var text = ""
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false
if (try? VNImageRequestHandler(url: URL(fileURLWithPath: path), options: [:])
        .perform([request])) != nil {
    text = (request.results ?? []).compactMap { $0.topCandidates(1).first?.string.lowercased() }
        .joined(separator: " ").replacingOccurrences(of: "[^a-z0-9]+", with: " ",
                                                       options: .regularExpression)
}
let imageURL = URL(fileURLWithPath: path)
if let imageSource = CGImageSourceCreateWithURL(imageURL as CFURL, nil),
   let image = CGImageSourceCreateImageAtIndex(imageSource, 0, nil) {
    func rgbSample(_ source: CGImage, _ width: Int, _ sampleHeight: Int) -> [UInt8]? {
        var rgba = [UInt8](repeating: 0, count: width * sampleHeight * 4)
        var rendered = false
        rgba.withUnsafeMutableBytes { storage in
            guard let context = CGContext(data: storage.baseAddress,
                                          width: width, height: sampleHeight,
                                          bitsPerComponent: 8,
                                          bytesPerRow: width * 4,
                                          space: CGColorSpaceCreateDeviceRGB(),
                                          bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue |
                                              CGBitmapInfo.byteOrder32Big.rawValue) else { return }
            context.interpolationQuality = .none
            context.draw(source, in: CGRect(x: 0, y: 0, width: width,
                                            height: sampleHeight))
            rendered = true
        }
        if !rendered { return nil }
        var pixels = [UInt8]()
        pixels.reserveCapacity(width * sampleHeight * 3)
        for offset in stride(from: 0, to: rgba.count, by: 4) {
            pixels.append(rgba[offset])
            pixels.append(rgba[offset + 1])
            pixels.append(rgba[offset + 2])
        }
        return pixels
    }
    let width = 64
    let logoHeight = 32
    let footerHeight = 24
    let logoRect = CGRect(x: CGFloat(image.width) * 0.05,
                          y: CGFloat(image.height) * 0.08,
                          width: CGFloat(image.width) * 0.90,
                          height: CGFloat(image.height) * 0.50)
    let footerRect = CGRect(x: CGFloat(image.width) * 0.05,
                            y: CGFloat(image.height) * 0.72,
                            width: CGFloat(image.width) * 0.90,
                            height: CGFloat(image.height) * 0.28)
    if let logo = image.cropping(to: logoRect),
       let footer = image.cropping(to: footerRect) {
        if let logoRGB = rgbSample(logo, width, logoHeight),
           let footerRGB = rgbSample(footer, width, footerHeight) {
            let encoded = Data(logoRGB + footerRGB).base64EncodedString()
            print("sample|" + encoded + "|" + String(text.prefix(1024)))
        } else {
            print("unknown|" + String(text.prefix(1024)))
        }
    } else {
        print("unknown|" + String(text.prefix(1024)))
    }
} else {
    print("unknown|" + String(text.prefix(1024)))
}
'''
    environment = dict(smoke_environment())
    environment["GLUEYNEO_LB2_CAPTURE"] = str(path)
    timeout = min(10.0, route_time_remaining(deadline))
    try:
        result = subprocess.run(
            ["/usr/bin/swift", "-e", source], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
            check=False, timeout=timeout, env=environment)
    except subprocess.TimeoutExpired as error:
        if time.monotonic() >= deadline:
            raise QualificationError("timeout", "fixed-route-deadline-exceeded") from error
        return "unknown", ""
    except (OSError, subprocess.SubprocessError):
        return "unknown", ""
    route_time_remaining(deadline)
    line = result.stdout.strip()
    if (result.returncode != 0 or len(line) > MAX_CAPTURE_CLASSIFIER_LINE_BYTES or
            "|" not in line):
        return "unknown", ""
    return classify_capture_reply(
        line, stage, path, tutorial_reference_feature,
        tutorial_capture_feature)


def classify_capture_reply(line: str, stage: str | None,
                          path: Path,
                          tutorial_reference_feature: bytes | None = None,
                          tutorial_capture_feature: bytes | None = None) -> tuple[
        str, str] | tuple[str, str, dict[str, object] | None]:
    if len(line) > MAX_CAPTURE_CLASSIFIER_LINE_BYTES or "|" not in line:
        return "unknown", ""
    fields = line.split("|")
    token = fields[0]
    if token == "sample" and len(fields) == 3:
        try:
            sample = base64.b64decode(fields[1], validate=True)
        except (binascii.Error, ValueError):
            return "unknown", ""
        expected = LB2_TITLE_SAMPLE_WIDTH * LB2_TITLE_SAMPLE_HEIGHT * 3
        if len(sample) != expected:
            return "unknown", ""
        recognized = fields[2]
        if stage in {"two-player-character-selection",
                     "p2-confirmed-character-selection"}:
            compact = "".join(character for character in recognized.lower()
                              if character.isalnum())
            if "attract" in compact:
                return "unknown", recognized, None
            if "howtoplay" in compact:
                return "how_to_play", recognized, None
            if (stage == "p2-confirmed-character-selection" and
                    ability_prompt_text(recognized)):
                return "ability_prompt_interstitial", recognized, None
            if (selection_footer_signature_matches(sample) and
                    two_player_cursor_markers_match(sample)):
                capture_sha256, _size = sha256_file(path, MAX_CAPTURE_BYTES)
                return ("two_player_character_select", recognized,
                        selector_cursor_evidence(capture_sha256))
            return "unknown", recognized, None
        text_token = classify_capture_text(recognized)
        if text_token != "unknown":
            return text_token, recognized
        compact = "".join(character for character in recognized.lower() if character.isalnum())
        if "attract" not in compact:
            if (stage == "how-to-play" and
                    tutorial_visual_reference_matches(
                        tutorial_capture_feature, tutorial_reference_feature)):
                return "how_to_play", recognized
            logo_matches = title_logo_signature_matches(sample)
            has_title_footer = title_footer_signature_matches(sample)
            has_selection_footer = selection_footer_signature_matches(sample)
            if logo_matches and has_title_footer:
                return "title", recognized
            if stage == "character-selection" and has_selection_footer:
                return "character_select", recognized
            if stage == "how-to-play" and logo_matches and not has_selection_footer:
                return "how_to_play", recognized
        return "unknown", recognized
    if len(fields) != 2:
        return "unknown", ""
    recognized = fields[1]
    if token not in {"title", "how_to_play", "character_select", "two_player_character_select", "fighter_text",
                     "active_match", "ability_prompt_interstitial", "unknown"}:
        return "unknown", ""
    if (stage in {"p2-confirmed-character-selection", "first-match"} and
            ability_prompt_text(recognized)):
        return "ability_prompt_interstitial", recognized
    if stage in {"two-player-character-selection",
                 "p2-confirmed-character-selection"}:
        return "unknown", recognized
    if token == "title":
        compact = "".join(character for character in recognized.lower() if character.isalnum())
        if "attract" in compact:
            return "unknown", recognized
        if "howtoplay" in compact:
            return "how_to_play", recognized
        return "title", recognized
    if token == "unknown":
        return "unknown", recognized
    text_token = classify_capture_text(recognized)
    if stage in active_stages and text_token == "active_match":
        text_token = "fighter_text"
    return text_token, recognized


def smoke_environment() -> dict[str, str]:
    return {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": "/tmp",
            "TMPDIR": "/tmp"}


def isolated_frontend_environment(work: Path) -> dict[str, str]:
    environment = {
        "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
        "HOME": str(work), "TMPDIR": str(work), "TMP": str(work),
        "XDG_CONFIG_HOME": str(work), "XDG_DATA_HOME": str(work),
        "LANG": os.environ.get("LANG", "en_US.UTF-8"),
    }
    if "__CF_USER_TEXT_ENCODING" in os.environ:
        environment["__CF_USER_TEXT_ENCODING"] = os.environ["__CF_USER_TEXT_ENCODING"]
    return environment


def write_receipt(path: Path, receipt: dict[str, object]) -> None:
    if path.exists() or path.is_symlink():
        raise QualificationError("receipt", "no-replace-receipt-already-exists")
    temporary = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex)
    encoded = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(encoded) > 2 * 1024 * 1024:
        raise QualificationError("receipt", "private-receipt-size-limit-exceeded")
    descriptor = -1
    try:
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                             BINARY_FLAGS, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            descriptor = -1
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
        temporary.unlink()
    except OSError as error:
        if descriptor >= 0:
            os.close(descriptor)
        temporary.unlink(missing_ok=True)
        raise QualificationError("receipt", "private-receipt-write-failed") from error


class RouteAudioFrameLog:
    """Read new complete audio-frame rows without rescanning the retained log."""
    def __init__(self):
        self.offset = 0
        self.identity: tuple[int, int] | None = None
        self.pending = b""
        self.rows: list[dict[str, object]] = []

    def read(self, smoke, log: Path) -> list[dict[str, object]]:
        try:
            info = log.lstat()
            if (stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode) or
                    info.st_size > MAX_LOG_BYTES or info.st_size < self.offset):
                raise QualificationError("observations", "frontend-log-bound-exceeded")
            with log.open("rb") as stream:
                opened = os.fstat(stream.fileno())
                identity = (opened.st_dev, opened.st_ino)
                if ((info.st_dev, info.st_ino) != identity or
                        (self.identity is not None and self.identity != identity)):
                    raise QualificationError("observations", "frontend-log-replaced")
                self.identity = identity
                stream.seek(self.offset)
                chunk = stream.read(MAX_LOG_BYTES - self.offset + 1)
            if self.offset + len(chunk) > MAX_LOG_BYTES:
                raise QualificationError("observations", "frontend-log-bound-exceeded")
            self.offset += len(chunk)
            data = self.pending + chunk
            complete_end = data.rfind(b"\n") + 1
            complete, self.pending = data[:complete_end], data[complete_end:]
            if complete:
                added = smoke.parse_frontend_audio_frame_records(
                    complete, start_sequence=len(self.rows) + 1)
                self.rows.extend(added)
            return list(self.rows)
        except QualificationError:
            raise
        except smoke.SmokeBlocked as error:
            raise QualificationError(
                error.stage, "per-frame-input-observation-invalid") from error
        except OSError as error:
            raise QualificationError("observations", "frontend-log-unavailable") from error


def read_route_rows(smoke, log: Path,
                    reader: RouteAudioFrameLog | None = None) -> list[dict[str, object]]:
    try:
        if log.is_symlink() or log.stat().st_size > MAX_LOG_BYTES:
            raise QualificationError("observations", "frontend-log-bound-exceeded")
        if reader is not None:
            return reader.read(smoke, log)
        return smoke.parse_frontend_audio_frames(log)
    except smoke.SmokeBlocked as error:
        if str(error) == "audio frame records are missing":
            return []
        raise QualificationError(error.stage, "per-frame-input-observation-invalid") from error
    except OSError as error:
        raise QualificationError("observations", "frontend-log-unavailable") from error


def private_main_cpu_fault_diagnostic(log: Path) -> dict[str, object]:
    """Extract at most the first bounded main-CPU fault tuple from a private log."""
    unavailable = {"schema": "glueyneo.phase09.private-main-cpu-fault.v1",
                   "status": "unavailable"}
    try:
        metadata = log.lstat()
        if (stat.S_ISLNK(metadata.st_mode) or not stat.S_ISREG(metadata.st_mode) or
                metadata.st_size > MAX_LOG_BYTES):
            return {**unavailable, "reason": "log-bound-or-file-type-rejected"}
        with log.open("rb") as stream:
            contents = stream.read(MAX_LOG_BYTES + 1)
        if len(contents) > MAX_LOG_BYTES:
            return {**unavailable, "reason": "log-bound-exceeded"}
    except OSError:
        return {**unavailable, "reason": "log-unavailable"}

    prefixes = (b"glueyneo: MVS first fault: ",
                b"glueyneo: MVS private first fault: ")
    found = next(((item, prefix) for item in contents.splitlines()
                  for prefix in prefixes if prefix in item), None)
    if found is None:
        return {"schema": unavailable["schema"], "status": "not-observed"}
    line, prefix = found
    marker_offset = line.find(prefix)
    if (len(line) > MAX_MAIN_CPU_FAULT_LINE_BYTES or
            line.count(prefix) != 1):
        return {"schema": unavailable["schema"], "status": "invalid-record"}

    fields: dict[str, int] = {}
    hexadecimal_fields = {"pc", "opcode", "bus_address"}
    try:
        for token in line[marker_offset + len(prefix):].decode("ascii").split():
            name, encoded = token.split("=", 1)
            if name in fields or name not in {
                    "valid", "component", "stage", "reason", "site", "cause",
                    "status", "pc_valid", "pc", "opcode_valid", "opcode",
                    "bus_valid", "bus_operation", "bus_width", "bus_address"}:
                return {"schema": unavailable["schema"], "status": "invalid-record"}
            fields[name] = int(encoded, 16 if name in hexadecimal_fields else 10)
    except (UnicodeDecodeError, ValueError):
        return {"schema": unavailable["schema"], "status": "invalid-record"}

    required = {"valid", "component", "stage", "reason", "site", "cause",
                "status", "pc_valid", "pc", "opcode_valid", "opcode",
                "bus_valid", "bus_operation", "bus_width", "bus_address"}
    if set(fields) != required or fields["valid"] != 1:
        return {"schema": unavailable["schema"], "status": "invalid-record"}
    if fields["component"] != 1:
        return {"schema": unavailable["schema"], "status": "non-main-cpu-fault"}

    cpu_status = {
        12: "invalid_argument", 13: "allocation_failure", 14: "address_error",
        15: "host_fault", 16: "unsupported_opcode", 17: "budget",
        18: "counter_overflow", 19: "privilege_violation",
    }
    result: dict[str, object] = {
        "schema": unavailable["schema"], "status": "captured",
        "component": "main_cpu", "stage": fields["stage"],
        "fault_class": cpu_status.get(fields["status"], "other"),
        "pc_valid": fields["pc_valid"] == 1,
        "opcode_valid": fields["opcode_valid"] == 1,
    }
    if result["pc_valid"]:
        if not 0 <= fields["pc"] <= 0xffffffff:
            return {"schema": unavailable["schema"], "status": "invalid-record"}
        result["logical_pc"] = fields["pc"]
    if result["opcode_valid"]:
        if not 0 <= fields["opcode"] <= 0xffff:
            return {"schema": unavailable["schema"], "status": "invalid-record"}
        result["opcode"] = fields["opcode"]
    return result


def record_private_main_cpu_fault(receipt: dict[str, object], log: Path) -> None:
    """Attach exactly one bounded diagnostic record to the private receipt."""
    receipt["private_fault_diagnostic"] = private_main_cpu_fault_diagnostic(log)


def route_time_remaining(deadline: float) -> float:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise QualificationError("timeout", "fixed-route-deadline-exceeded")
    return remaining


def frontend_return_code(process) -> int | None:
    try:
        poll = getattr(process, "poll", None)
        value = poll() if callable(poll) else getattr(process, "returncode", None)
    except Exception:
        return None
    return value if type(value) is int else None


def mvs_startup_ready(records: object, invocation_id: str) -> dict[str, object] | None:
    """Return the one bounded BIOS title/demo-ready witness from this invocation.

    The observed core checks this state on every successful video callback and
    emits one ``R`` record once the BIOS request is corroborated. The witness
    only authorizes the initial credit input; it never satisfies the visual
    title, selection, or active-match checkpoints.
    """
    if (not isinstance(records, list) or not isinstance(invocation_id, str) or
            not invocation_id or len(invocation_id) > 128):
        raise QualificationError("observations", "startup-readiness-evidence-invalid")
    ready = [record for record in records
             if isinstance(record, dict) and record.get("event_kind") == "R"]
    if not ready:
        return None
    if len(ready) != 1:
        raise QualificationError("observations", "startup-readiness-evidence-invalid")
    record = ready[0]
    numeric = ("sample_sequence", "sampled_mask", "successful_video_sequence",
               "executed_cycles")
    if (record.get("invocation_id") != invocation_id or
            any(type(record.get(key)) is not int for key in numeric) or
            record["sampled_mask"] != 0 or record["sample_sequence"] <= 0 or
            record["successful_video_sequence"] <= 0 or record["executed_cycles"] <= 0):
        raise QualificationError("observations", "startup-readiness-evidence-invalid")
    return {"event_kind": "R", "sample_sequence": record["sample_sequence"],
            "sampled_mask": 0,
            "successful_video_sequence": record["successful_video_sequence"],
            "executed_cycles": record["executed_cycles"],
            "invocation_id": invocation_id}


def how_to_play_confirm_due_frame(p1_start_guest_frame: int) -> int:
    if (type(p1_start_guest_frame) is not int or p1_start_guest_frame < 1 or
            p1_start_guest_frame + HOW_TO_PLAY_CONFIRM_DELAY_FRAMES >
            MAX_GUEST_FRAMES):
        raise QualificationError("schedule", "tutorial-confirm-frame-outside-route-bound")
    return p1_start_guest_frame + HOW_TO_PLAY_CONFIRM_DELAY_FRAMES


def how_to_play_confirm_capture_frame(p1_start_guest_frame: int) -> int:
    return how_to_play_confirm_due_frame(p1_start_guest_frame) - 1


def how_to_play_neutral_step_count(p1_start_guest_frame: int,
                                   current_guest_frame: int) -> int:
    capture_frame = how_to_play_confirm_capture_frame(p1_start_guest_frame)
    if (type(current_guest_frame) is not int or
            current_guest_frame < p1_start_guest_frame or
            current_guest_frame > capture_frame):
        raise QualificationError("schedule", "tutorial-confirm-capture-window-missed")
    return capture_frame - current_guest_frame


def tutorial_confirm_gate_evidence(p1_start_guest_frame: int,
                                   p1_start_release_guest_frame: int,
                                   capture: dict[str, object],
                                   pause_guest_frame: int,
                                   resume_ack_guest_frame: int) -> dict[str, object]:
    due_frame = how_to_play_confirm_due_frame(p1_start_guest_frame)
    capture_frame = due_frame - 1
    binding = capture.get("binding") if isinstance(capture, dict) else None
    sample_interval = (binding.get("sample_sequence_interval")
                       if isinstance(binding, dict) else None)
    video_interval = (binding.get("successful_video_interval")
                      if isinstance(binding, dict) else None)
    capture_sha256 = capture.get("sha256") if isinstance(capture, dict) else None
    if (not isinstance(capture, dict) or
            capture.get("stage") != "how-to-play" or
            capture.get("token") != "how_to_play" or
            not re_full_sha256(capture_sha256) or
            not isinstance(binding, dict) or
            binding.get("exact_frame") != "paused-before-first-how-to-play-confirm" or
            binding.get("guest_frame_sequence") != capture_frame or
            binding.get("sampled_mask") != 0 or
            binding.get("capture_sha256") != capture_sha256 or
            sample_interval != [capture_frame, capture_frame] or
            not isinstance(video_interval, list) or len(video_interval) != 2 or
            type(video_interval[0]) is not int or
            video_interval != [video_interval[0], video_interval[0]] or
            video_interval[0] <= 0 or
            type(p1_start_release_guest_frame) is not int or
            p1_start_release_guest_frame != p1_start_guest_frame + 2 or
            type(pause_guest_frame) is not int or
            not p1_start_release_guest_frame <= pause_guest_frame <= capture_frame or
            type(resume_ack_guest_frame) is not int or
            resume_ack_guest_frame != due_frame + 2):
        raise QualificationError("schedule", "tutorial-confirm-gate-evidence-invalid")
    return {
        "p1_start_guest_frame": p1_start_guest_frame,
        "p1_start_release_guest_frame": p1_start_release_guest_frame,
        "confirm_delay_frames": HOW_TO_PLAY_CONFIRM_DELAY_FRAMES,
        "confirm_guest_frame": due_frame,
        "release_guest_frame": due_frame + 1,
        "neutral_gate_start_guest_frame": p1_start_release_guest_frame + 1,
        "neutral_gate_end_guest_frame": due_frame - 1,
        "neutral_gate_frames": due_frame - p1_start_release_guest_frame - 1,
        "pause_confirmed_guest_frame": pause_guest_frame,
        "neutral_frame_advance_count": capture_frame - pause_guest_frame,
        "capture_guest_frame": capture_frame,
        "capture_video_sequence": video_interval[0],
        "capture_sha256": capture_sha256,
        "resume_ack_guest_frame": resume_ack_guest_frame,
    }


def tutorial_neutral_rows_valid(output: Path, invocation: str,
                                p1_start_guest_frame: int,
                                p1_start_release_guest_frame: int,
                                due_guest_frame: int) -> bool:
    if (not isinstance(invocation, str) or len(invocation) != 32 or
            type(p1_start_guest_frame) is not int or
            type(p1_start_release_guest_frame) is not int or
            p1_start_release_guest_frame != p1_start_guest_frame + 2 or
            type(due_guest_frame) is not int or
            due_guest_frame != p1_start_guest_frame +
                HOW_TO_PLAY_CONFIRM_DELAY_FRAMES):
        return False
    log = output / ("work-" + invocation) / "process-output.log"
    try:
        reject_symlink_components(log)
        rows = load_smoke().parse_frontend_audio_frames(log)
    except (QualificationError, OSError, ValueError):
        return False
    by_sequence = {row.get("sequence"): row for row in rows
                   if isinstance(row, dict)}
    return (isinstance(by_sequence.get(p1_start_guest_frame), dict) and
            by_sequence[p1_start_guest_frame].get("sampled_mask") ==
                SELECTOR_MASKS[2] and
            isinstance(by_sequence.get(p1_start_release_guest_frame), dict) and
            by_sequence[p1_start_release_guest_frame].get("sampled_mask") == 0 and
            all(isinstance(by_sequence.get(sequence), dict) and
               by_sequence[sequence].get("sampled_mask") == 0
                for sequence in range(p1_start_release_guest_frame + 1,
                                      due_guest_frame)) and
            isinstance(by_sequence.get(due_guest_frame), dict) and
            by_sequence[due_guest_frame].get("sampled_mask") == SELECTOR_MASKS[4] and
            isinstance(by_sequence.get(due_guest_frame + 1), dict) and
            by_sequence[due_guest_frame + 1].get("sampled_mask") == SELECTOR_MASKS[5])


def selector_input_evidence(phase: str, mask: int,
                            before: list[dict[str, object]],
                            after: list[dict[str, object]]) -> dict[str, object]:
    """Bind one selector input to its exact sampled frame after bounded neutral lag."""
    expected_masks = dict(zip(SELECTOR_PHASES, SELECTOR_MASKS))
    if (phase not in expected_masks or type(mask) is not int or
            expected_masks[phase] != mask or
            not isinstance(before, list) or not isinstance(after, list) or not before or
            len(after) <= len(before)):
        raise QualificationError("schedule", "selector-input-frame-evidence-invalid")
    previous, current = before[-1], after[-1]
    prior_frame = previous.get("sequence")
    guest_frame = current.get("sequence")
    prior_mask = previous.get("sampled_mask")
    sampled_rows = after[len(before):]
    if (type(prior_frame) is not int or type(guest_frame) is not int or
            type(prior_mask) is not int or type(current.get("sampled_mask")) is not int or
            not 0 <= prior_mask <= MVS_INPUT_SUPPORTED_MASK or
            not 1 <= len(sampled_rows) <= MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1 or
            any(type(row.get("sequence")) is not int or
                row["sequence"] != prior_frame + index + 1
                for index, row in enumerate(sampled_rows)) or
            current["sampled_mask"] != mask or
            (prior_mask == mask and len(sampled_rows) != 1) or
            (prior_mask != mask and any(row.get("sampled_mask") != prior_mask
                                        for row in sampled_rows[:-1]))):
        raise QualificationError("schedule", "selector-input-frame-evidence-invalid")
    return {"phase": phase, "mask": mask, "frames": 1,
            "guest_frame_start": guest_frame, "guest_frame_end": guest_frame}


def set_selector_mask_for_one_frame(smoke, keys, collector, log: Path, process,
                                    mask: int, deadline: float,
                                    evidence: list[dict[str, object]], phase: str,
                                    audio_frame_log: RouteAudioFrameLog | None = None
                                    ) -> list[dict[str, object]]:
    """Hold one selector mask until its one sampled guest frame is observed."""
    try:
        collector.drain()
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-observation-invalid") from error
    before = read_route_rows(smoke, log, audio_frame_log)
    if not before:
        raise QualificationError("observations", "no-completed-guest-frame-observed")
    prior_mask = before[-1].get("sampled_mask")
    if type(prior_mask) is not int or not 0 <= prior_mask <= MVS_INPUT_SUPPORTED_MASK:
        raise QualificationError("schedule", "selector-input-frame-evidence-invalid")
    collector.expect_mask(mask)
    try:
        keys.set_mask(mask)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-input-posting-failed") from error

    rows = before
    for _ in range(MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1):
        rows = wait_rows(smoke, log, process, collector, len(rows) + 1, deadline,
                         audio_frame_log)
        try:
            item = selector_input_evidence(phase, mask, before, rows)
        except QualificationError as error:
            segment = rows[len(before):]
            if (len(segment) <= MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1 and segment and
                    all(row.get("sampled_mask") == prior_mask for row in segment)):
                continue
            raise error
        evidence.append(item)
        return rows
    raise QualificationError("schedule", "selector-input-not-sampled")


def wait_for_mvs_startup_ready(smoke, log: Path, process, collector,
                               deadline: float,
                               audio_frame_log: RouteAudioFrameLog | None = None
                               ) -> tuple[dict[str, object], list[dict[str, object]]]:
    """Poll the per-video BIOS readiness observer without making screenshots."""
    while True:
        route_time_remaining(deadline)
        if smoke.frontend_exited(process):
            raise QualificationError("selector", "startup-ready-state-not-reached")
        try:
            records = collector.drain()
        except smoke.SmokeBlocked as error:
            if smoke.frontend_exited(process):
                raise QualificationError(
                    "selector", "startup-ready-state-not-reached") from error
            raise QualificationError(error.stage, "frontend-observation-invalid") from error
        ready = mvs_startup_ready(records, collector.invocation_id)
        rows = read_route_rows(smoke, log, audio_frame_log)
        if ready is not None:
            return ready, rows
        if len(rows) >= MAX_GUEST_FRAMES:
            raise QualificationError("selector", "startup-ready-state-not-reached")
        route_time_remaining(deadline)
        time.sleep(0.002)


def pause_bsv_selector_replay_before_startup_input(
        smoke, keys, collector, log: Path, process, first_selector_target: int,
        deadline: float,
        audio_frame_log: RouteAudioFrameLog | None = None
        ) -> tuple[dict[str, object], list[dict[str, object]]]:
    """Pause early, then frame-step startup to the bound first selector row."""
    if (type(first_selector_target) is not int or
            first_selector_target <= ROUTE_STARTUP_PAUSE_LEAD_ROWS + 1 or
            first_selector_target > MAX_GUEST_FRAMES):
        raise QualificationError(
            "schedule", "startup-selector-pause-headroom-unavailable")
    safe_pause_target = first_selector_target - ROUTE_STARTUP_PAUSE_LEAD_ROWS
    rows = wait_rows(smoke, log, process, collector, safe_pause_target,
                     deadline, audio_frame_log)
    if (len(rows) < safe_pause_target or
            rows[-1].get("sequence") != len(rows) or
            len(rows) >= first_selector_target or
            any(row.get("sampled_mask") != 0 for row in rows)):
        raise QualificationError(
            "schedule", "startup-selector-neutral-prefix-invalid")

    initial_video = latest_successful_video_sequence(collector)
    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
    try:
        _paused_video, rows = wait_for_route_capture_pause(
            smoke, collector, log, process, deadline, initial_video, len(rows),
            audio_frame_log)
    except smoke.SmokeBlocked as error:
        raise QualificationError(
            error.stage, "startup-selector-pause-not-confirmed") from error
    if (not rows or rows[-1].get("sequence") != len(rows) or
            len(rows) >= first_selector_target or
            any(row.get("sampled_mask") != 0 for row in rows)):
        raise QualificationError(
            "schedule", "startup-selector-pause-target-missed")

    ready = None
    while len(rows) < first_selector_target - 1:
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, 0, deadline, audio_frame_log)
        ready = mvs_startup_ready(
            getattr(collector, "records", None), collector.invocation_id)
        if (not rows or rows[-1].get("sequence") != len(rows) or
                rows[-1].get("sampled_mask") != 0):
            raise QualificationError(
                "schedule", "startup-selector-neutral-step-invalid")
    if ready is None:
        ready = mvs_startup_ready(
            getattr(collector, "records", None), collector.invocation_id)
    if (not isinstance(ready, dict) or
            type(ready.get("sample_sequence")) is not int or
            ready["sample_sequence"] >= first_selector_target or
            rows[-1].get("sequence") != first_selector_target - 1):
        raise QualificationError(
            "selector", "startup-ready-state-not-reached-before-first-input")
    return ready, rows


def wait_rows(smoke, log: Path, process, collector, target: int,
              deadline: float, audio_frame_log: RouteAudioFrameLog | None = None
              ) -> list[dict[str, object]]:
    while True:
        if smoke.frontend_exited(process):
            raise QualificationError("guest", "frontend-exited-before-route-boundary")
        route_time_remaining(deadline)
        try:
            collector.drain()
        except smoke.SmokeBlocked as error:
            raise QualificationError(error.stage, "frontend-observation-invalid") from error
        route_time_remaining(deadline)
        rows = read_route_rows(smoke, log, audio_frame_log)
        route_time_remaining(deadline)
        if len(rows) >= target:
            if len(rows) > MAX_GUEST_FRAMES:
                raise QualificationError("frames", "guest-frame-ceiling-exceeded")
            return rows
        time.sleep(0.002)


def wait_for_input_compatibility_pause(
        smoke, process, collector, log: Path,
        audio_frame_log: RouteAudioFrameLog, deadline: float
        ) -> list[dict[str, object]]:
    """Confirm pause from per-frame core records, not sparse video logs."""
    pause_deadline = min(
        deadline, time.monotonic() + INPUT_COMPATIBILITY_PAUSE_TIMEOUT_SECONDS)
    rows = read_route_rows(smoke, log, audio_frame_log)
    if not rows:
        raise smoke.SmokeBlocked(
            "input", "process-local pause has no completed-frame baseline")
    completed = len(rows)
    stable_since = time.monotonic()
    while True:
        if smoke.frontend_exited(process):
            raise smoke.SmokeBlocked(
                "input", "frontend exited while entering its paused runloop")
        try:
            collector.drain()
        except smoke.SmokeBlocked as error:
            raise smoke.SmokeBlocked(
                error.stage, "frontend observation failed while pausing") from error
        rows = read_route_rows(smoke, log, audio_frame_log)
        now = time.monotonic()
        if len(rows) < completed:
            raise smoke.SmokeBlocked(
                "input", "completed-frame log moved backward while pausing")
        if len(rows) > completed:
            completed = len(rows)
            stable_since = now
        if now - stable_since >= 0.25:
            if audio_frame_log.pending:
                raise smoke.SmokeBlocked(
                    "observations", "paused frontend left a partial completed-frame record")
            return rows
        remaining = pause_deadline - now
        if remaining <= 0:
            raise smoke.SmokeBlocked(
                "input", "process-local pause did not stop per-frame guest progress")
        time.sleep(min(0.005, remaining))


def set_mask_for_frames(smoke, keys, collector, log: Path, process,
                        mask: int, frames: int, deadline: float, *,
                        evidence: list[dict[str, object]] | None = None,
                        phase: str | None = None,
                        acknowledge_first_sample: bool = False,
                        audio_frame_log: RouteAudioFrameLog | None = None) -> list[dict[str, object]]:
    if type(mask) is not int or type(frames) is not int or frames <= 0:
        raise QualificationError("schedule", "invalid-fixed-input-segment")
    if ((evidence is None) != (phase is None) or
            (evidence is not None and frames != 1)):
        raise QualificationError("schedule", "invalid-selector-input-evidence-request")
    if evidence is not None:
        return set_selector_mask_for_one_frame(
            smoke, keys, collector, log, process, mask, deadline, evidence, phase,
            audio_frame_log)
    try:
        collector.drain()
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-observation-invalid") from error
    before = read_route_rows(smoke, log, audio_frame_log)
    if not before:
        raise QualificationError("observations", "no-completed-guest-frame-observed")
    collector.expect_mask(mask)
    try:
        keys.set_mask(mask)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-input-posting-failed") from error
    if acknowledge_first_sample:
        if mask == 0 or before[-1].get("sampled_mask") != 0:
            raise QualificationError("schedule", "invalid-active-input-ack-request")
        rows = before
        start_index = None
        for _ in range(MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1):
            rows = wait_rows(smoke, log, process, collector, len(rows) + 1,
                             deadline, audio_frame_log)
            sampled = rows[-1].get("sampled_mask")
            if sampled == mask:
                start_index = len(rows) - 1
                break
            if sampled != 0:
                raise QualificationError("schedule", "guest-frame-input-sequence-diverged")
        if start_index is None:
            raise QualificationError("schedule", "active-input-mask-not-sampled")
        target_count = start_index + frames
        if len(rows) < target_count:
            rows = wait_rows(smoke, log, process, collector, target_count,
                             deadline, audio_frame_log)
        actual = [int(row["sampled_mask"])
                  for row in rows[start_index:target_count]]
        if (len(rows) != target_count or len(actual) != frames or
                actual != [mask] * frames):
            raise QualificationError("schedule", "guest-frame-input-sequence-diverged")
        return rows
    after = wait_rows(smoke, log, process, collector, len(before) + frames, deadline,
                      audio_frame_log)
    expected = [mask] * frames
    actual = [int(row["sampled_mask"]) for row in after[len(before):len(before) + frames]]
    if actual != expected or len(after) != len(before) + frames:
        raise QualificationError("schedule", "guest-frame-input-sequence-diverged")
    if evidence is not None:
        evidence.append(selector_input_evidence(phase, mask, before, after))
    return after


def send_frame_control_command(smoke, process, command: str) -> None:
    if command not in {"PAUSE_TOGGLE", "FRAMEADVANCE", "SCREENSHOT"}:
        raise QualificationError("schedule", "unsupported-private-frame-control")
    if getattr(process, "_glueyneo_stdin_commands", False) is not True:
        raise QualificationError("schedule", "private-stdin-frame-control-unavailable")
    try:
        result = smoke.send_frontend_stdin_command(process, command)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "private-frame-control-command-failed") from error
    expected_bytes = len((command + "\n").encode("ascii"))
    if (not isinstance(result, dict) or result.get("command") != command or
            result.get("bytes_written") != expected_bytes):
        raise QualificationError("schedule", "private-frame-control-command-invalid")


def frontend_max_frames_argument() -> str:
    """Return the separately approved outer video-frame watchdog argument."""
    if MAX_FRONTEND_FRAMES != MAX_GUEST_FRAMES + FRONTEND_FRAME_ALLOWANCE:
        raise QualificationError("preflight", "frontend-frame-allowance-contract-invalid")
    return f"--max-frames={MAX_FRONTEND_FRAMES}"


def frame_step_mask_for_one_guest_frame(smoke, keys, collector, log: Path, process,
                                        mask: int, deadline: float,
                                        audio_frame_log: RouteAudioFrameLog | None = None
                                        ) -> list[dict[str, object]]:
    """Post one mask and prove FRAMEADVANCE sampled exactly one guest-frame row.

    Successful-video observation records are intentionally sparse. Validate a
    record when emitted for this frame, but use the per-frame audio/input row as
    the exact acknowledgement when no V record is emitted.
    """
    if type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK:
        raise QualificationError("schedule", "invalid-fixed-input-segment")
    route_time_remaining(deadline)
    try:
        collector.drain()
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-observation-invalid") from error
    before = read_route_rows(smoke, log, audio_frame_log)
    if not before:
        raise QualificationError("observations", "no-completed-guest-frame-observed")
    if len(before) >= MAX_GUEST_FRAMES:
        raise QualificationError("frames", "guest-frame-ceiling-exceeded")
    video_before = latest_successful_video_sequence(collector)
    try:
        collector.expect_mask(mask)
        keys.set_mask(mask)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-input-posting-failed") from error
    route_time_remaining(deadline)
    send_frame_control_command(smoke, process, "FRAMEADVANCE")
    after = wait_rows(smoke, log, process, collector, len(before) + 1,
                      deadline, audio_frame_log)
    video_rows = [record for record in getattr(collector, "records", [])
                  if record.get("event_kind") == "V" and
                  record.get("successful_video_sequence", 0) > video_before]
    if len(after) != len(before) + 1:
        raise QualificationError("schedule", "guest-frame-input-sequence-diverged")
    row = after[-1]
    if (type(before[-1].get("sequence")) is not int or
            type(row.get("sequence")) is not int or
            row.get("sequence") != before[-1]["sequence"] + 1 or
            row.get("sampled_mask") != mask or len(video_rows) > 1 or
            (video_rows and
             (video_rows[0].get("successful_video_sequence") != row["sequence"] or
              video_rows[0].get("successful_video_sequence", 0) <= video_before or
              video_rows[0].get("sampled_mask") != mask))):
        raise QualificationError("schedule", "guest-frame-input-sequence-diverged")
    return after


def audio_start_alignment_plan(current_guest_frame: int,
                                task01_start_guest_frame: int
                                ) -> dict[str, int | None] | None:
    """Plan neutral-only alignment to the accepted Task-01 active input row."""
    if (type(current_guest_frame) is not int or current_guest_frame < 1 or
            type(task01_start_guest_frame) is not int or
            not 1 <= task01_start_guest_frame <=
            MAX_GUEST_FRAMES - AUDIO_WINDOW_FRAMES + 1 or
            current_guest_frame >= task01_start_guest_frame):
        return None
    neutral_rows = task01_start_guest_frame - current_guest_frame - 1
    return {
        "task01_active_input_start_frame": task01_start_guest_frame,
        "active_hud_capture_guest_frame": current_guest_frame,
        "neutral_guest_frames": neutral_rows,
        "neutral_guest_frame_start": current_guest_frame + 1 if neutral_rows else None,
        "neutral_guest_frame_end": task01_start_guest_frame - 1 if neutral_rows else None,
        "active_input_start_frame": task01_start_guest_frame,
    }


def align_audio_active_start(smoke, keys, collector, log: Path, process,
                             deadline: float,
                             audio_frame_log: RouteAudioFrameLog | None,
                             active_capture: dict[str, object],
                             task01_start_guest_frame: int
                             ) -> tuple[dict[str, object], dict[str, object]]:
    """Advance only neutral guest rows until the Task-01 row is next to run."""
    rows = read_route_rows(smoke, log, audio_frame_log)
    binding = active_capture.get("binding")
    pause = active_capture.get("classification_pause")
    if (not rows or not isinstance(binding, dict) or not isinstance(pause, dict) or
            type(binding.get("guest_frame_sequence")) is not int or
            rows[-1].get("sequence") != binding.get("guest_frame_sequence") or
            pause.get("status") != "accepted" or
            pause.get("pause_confirmed_guest_frame_sequence") != rows[-1].get("sequence") or
            any(row.get("sampled_mask") != 0 for row in rows[
                max(0, int(binding["guest_frame_sequence"]) - 1):])):
        raise QualificationError("schedule", "audio-active-candidate-boundary-invalid")
    plan = audio_start_alignment_plan(
        int(rows[-1]["sequence"]), task01_start_guest_frame)
    if plan is None:
        raise QualificationError("schedule", "task01-active-input-start-frame-missed")
    current = int(rows[-1]["sequence"])
    for expected_sequence in range(current + 1, task01_start_guest_frame):
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, 0, deadline, audio_frame_log)
        if (not rows or rows[-1].get("sequence") != expected_sequence or
                rows[-1].get("sampled_mask") != 0):
            raise QualificationError("schedule", "audio-active-start-neutral-alignment-invalid")
    if (len(rows) != task01_start_guest_frame - 1 or
            any(row.get("sampled_mask") != 0 for row in rows[current:])):
        raise QualificationError("schedule", "audio-active-start-neutral-alignment-invalid")
    pause_evidence = {
        "status": "accepted", "pause_command": "PAUSE_TOGGLE",
        "pause_confirmed_guest_frame_sequence": task01_start_guest_frame - 1,
        "pause_confirmed_video_sequence": latest_successful_video_sequence(collector),
        "guest_rows_stable_during_ocr": True,
    }
    return plan, pause_evidence


def latest_successful_video_sequence(collector) -> int:
    records = getattr(collector, "records", None)
    if not isinstance(records, list):
        raise QualificationError("observations", "video-frame-observation-unavailable")
    videos = [record for record in records if isinstance(record, dict) and
              record.get("event_kind") == "V" and
              type(record.get("successful_video_sequence")) is int]
    if not videos:
        raise QualificationError("observations", "video-frame-observation-unavailable")
    return int(videos[-1]["successful_video_sequence"])


def latest_successful_video_observation(collector) -> dict[str, object]:
    """Return the newest video observation with its guest input sample identity."""
    records = getattr(collector, "records", None)
    if not isinstance(records, list):
        raise QualificationError("observations", "video-frame-observation-unavailable")
    videos = [record for record in records if isinstance(record, dict) and
              record.get("event_kind") == "V" and
              type(record.get("successful_video_sequence")) is int]
    if not videos:
        raise QualificationError("observations", "video-frame-observation-unavailable")
    return videos[-1]


def paused_capture_video_sequence(collector, pause_video_sequence: int) -> int:
    """Bind the cached screenshot to the latest video observed after frame steps."""
    if type(pause_video_sequence) is not int or pause_video_sequence <= 0:
        raise QualificationError("video", "paused-frame-identity-unavailable")
    current = latest_successful_video_sequence(collector)
    if current < pause_video_sequence:
        raise QualificationError("video", "paused-frame-identity-changed")
    return current


def active_schedule_pause_evidence_valid(evidence: object,
                                         guest_sequence: object,
                                         video_sequence: object) -> bool:
    if (not isinstance(evidence, dict) or
            evidence.get("status") != "accepted" or
            evidence.get("pause_confirmed_guest_frame_sequence") != guest_sequence or
            evidence.get("pause_confirmed_video_sequence") != video_sequence or
            evidence.get("guest_rows_stable_during_ocr") is not True):
        return False
    command = evidence.get("pause_command")
    held_step = evidence.get("held_neutral_frame_step")
    if command == "PAUSE_TOGGLE":
        return "held_neutral_frame_step" not in evidence
    return (command == "FRAMEADVANCE_HELD" and
            active_round_held_frame_step_matches_capture(
                held_step, guest_sequence))


class BSVRouteInputs:
    """Input adapter for routes whose samples come only from a bounded BSV file."""

    def __init__(self, smoke, process):
        self.smoke = smoke
        self.process = process

    def __enter__(self):
        if self.process is None or self.smoke.frontend_exited(self.process):
            raise QualificationError("input", "frontend-exited-before-bsv-route-input")
        return self

    def __exit__(self, *_args):
        return None

    def set_mask(self, mask: int) -> None:
        if type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK:
            raise QualificationError("schedule", "invalid-bsv-route-input-mask")

    def set_observation_burst(self, _enabled: bool) -> None:
        # BSV records already request the observation-only L3 query for every
        # scheduled row, including neutral rows.
        return None

    def post_key(self, *_args, **_kwargs) -> None:
        raise QualificationError("input", "host-keyboard-forbidden-on-bsv-route")

    def release_all(self) -> None:
        return None


def route_frontend_savestate_target(smoke, log: Path,
                                    prepared: dict[str, object]) -> Path:
    """Require RetroArch's logged savestate prefix to match the private route dir."""
    savestates = prepared.get("savestates")
    game = prepared.get("game")
    if not isinstance(savestates, Path) or not isinstance(game, Path):
        raise QualificationError("preflight", "active-route-replay-slot-path-invalid")
    try:
        actual = smoke.frontend_savestate_redirect_path(
            smoke.read_frontend_log(log))
        expected = (savestates / f"{game.stem}.state").resolve(strict=False)
        if actual is None or actual.resolve(strict=False) != expected:
            raise QualificationError(
                "preflight", "frontend-replay-slot-directory-mismatch")
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-savestate-target-unavailable") from error
    return expected


def prepare_selector_route_replay(smoke, selector_inputs: object,
                                  capture_frames: object, end_frame: int,
                                  prepared: dict[str, object]) -> dict[str, object]:
    """Retain an input-only two-port replay for all selectors and neutral rows."""
    masks = route_selector_replay_masks(selector_inputs, end_frame=end_frame)
    ranges = route_selector_replay_observation_ranges(
        smoke, selector_inputs, capture_frames)
    observation_upper_bound = route_selector_replay_observation_record_upper_bound(
        masks, ranges)
    observation_limit = getattr(smoke, "MVS_OBSERVATION_LIMIT", None)
    if (observation_limit != ROUTE_OBSERVATION_RECORD_LIMIT or
            observation_upper_bound is None or
            observation_upper_bound > observation_limit):
        raise QualificationError("preflight", "selector-replay-observation-budget-insufficient")
    try:
        replay_bytes = smoke.mvs_input_replay_bytes(
            masks, dense_ranges=ranges, force_two_ports=True)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "selector-route-replay-encoding-failed") from error
    if not isinstance(replay_bytes, bytes) or not 40 <= len(replay_bytes) <= MAX_ROUTE_REPLAY_BYTES:
        raise QualificationError("schedule", "selector-route-replay-byte-bound-invalid")
    work = prepared.get("work")
    output_root = prepared.get("output_root")
    if not isinstance(work, Path) or not isinstance(output_root, Path):
        raise QualificationError("preflight", "selector-route-replay-path-invalid")
    replay_path = work / "selector-prefix.bsv"
    try:
        smoke.write_private_bytes(replay_path, replay_bytes, MAX_ROUTE_REPLAY_BYTES)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "selector-route-replay-retention-failed") from error
    return {
        "schema": INPUT_REPLAY_TRANSPORT_SCHEMA,
        "selector_schedule_sha256": route_input_replay_schedule_sha256(
            kind="selector", masks=masks, observation_ranges=ranges),
        "selector_replay_sha256": hashlib.sha256(replay_bytes).hexdigest(),
        "selector_observation_ranges": [list(row) for row in ranges],
        "selector_observation_record_upper_bound": observation_upper_bound,
        "selector_observation_record_limit": observation_limit,
        "selector_replay_end_guest_frame": end_frame,
        "selector_replay_end_policy": "natural-eof-at-active-readiness",
        "selector_replay_eof_observed": None,
        "selector_replay_relative_path": replay_path.relative_to(output_root).as_posix(),
        "selector_replay_sample_limit": len(masks),
        "selector_replay_dual_port": True,
        "resolved_savestate_relative_path": None,
        "active_schedule_sha256": None, "active_replay_sha256": None,
        "active_replay_relative_path": None,
        "active_replay_start_guest_frame": None,
        "active_replay_sample_count": None, "active_replay_slot": None,
        "active_replay_command": None, "active_replay_halt_command": None,
        "active_replay_reply": None,
        "active_replay_reply_log_relative_path": None,
        "active_replay_reply_log_sha256": None,
        "active_replay_dual_port": None,
    }


def start_active_route_replay(smoke, process, log: Path, prepared: dict[str, object],
                              masks: tuple[int, ...], start_frame: int, *,
                              selector_replay_end_frame: int,
                              variant: str | None, deadline: float,
                              audio_frame_log: RouteAudioFrameLog | None = None
                              ) -> tuple[dict[str, object], int]:
    """Queue active BSV after selector EOF and return its stdout-reply boundary."""
    if (not isinstance(masks, tuple) or not 1 <= len(masks) <= AUDIO_WINDOW_FRAMES or
            any(type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK
                for mask in masks) or type(start_frame) is not int or start_frame < 2 or
            type(selector_replay_end_frame) is not int or
            start_frame != selector_replay_end_frame + 1 or
            variant not in {None, "action", "omission"}):
        raise QualificationError("schedule", "active-route-replay-schedule-invalid")
    rows = read_route_rows(smoke, log, audio_frame_log)
    if (not rows or rows[-1].get("sequence") != start_frame - 1 or
            rows[-1].get("sampled_mask") != 0):
        raise QualificationError("schedule", "active-route-replay-start-boundary-invalid")
    replay_masks = [0, *masks, *([0] * ROUTE_REPLAY_NEUTRAL_TAIL_FRAMES)]
    try:
        replay_bytes = smoke.mvs_input_replay_bytes(
            replay_masks, dense_from=2, dense_until=len(replay_masks),
            force_two_ports=True)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "active-route-replay-encoding-failed") from error
    if not isinstance(replay_bytes, bytes) or not 40 <= len(replay_bytes) <= MAX_ROUTE_REPLAY_BYTES:
        raise QualificationError("schedule", "active-route-replay-byte-bound-invalid")
    state_path = route_frontend_savestate_target(smoke, log, prepared)
    stdout_reply_log = Path(prepared["stdout_reply_log"])
    replay_path = state_path.with_suffix(".replay0")
    try:
        smoke.write_private_bytes(replay_path, replay_bytes, MAX_ROUTE_REPLAY_BYTES)
        eof = smoke.wait_for_frontend_replay_eof(
            log, process, min(deadline, time.monotonic() + 3.0))
        previous_size = len(smoke.read_frontend_log(stdout_reply_log))
        smoke.send_frontend_stdin_command(process, "PLAY_REPLAY_SLOT 0")
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "active-route-replay-command-failed") from error
    return ({
        "active_schedule_sha256": route_input_replay_schedule_sha256(
            kind="active", masks=list(masks), start_frame=start_frame,
            variant=variant or "route"),
        "active_replay_sha256": hashlib.sha256(replay_bytes).hexdigest(),
        "active_replay_relative_path": replay_path.relative_to(
            Path(prepared["output_root"])).as_posix(),
        "active_replay_start_guest_frame": start_frame,
        "active_replay_sample_count": len(masks),
        "active_replay_slot": 0,
        "active_replay_command": "PLAY_REPLAY_SLOT 0",
        "active_replay_halt_command": None,
        "active_replay_reply": None,
        "active_replay_reply_log_relative_path": stdout_reply_log.resolve(
            strict=False).relative_to(Path(prepared["output_root"]).resolve(
                strict=True)).as_posix(),
        "active_replay_reply_log_sha256": None,
        "active_replay_dual_port": True,
        "selector_replay_eof_observed": eof["status"] == "observed",
        "selector_replay_eof_marker_count": eof["eof_marker_count"],
        "selector_replay_completion_marker_count": eof["completion_marker_count"],
        "resolved_savestate_relative_path": state_path.relative_to(
            Path(prepared["output_root"])).as_posix(),
    }, previous_size)


def run_frame_stepped_active_schedule(smoke, keys, collector, log: Path,
                                      process, deadline: float,
                                      audio_frame_log: RouteAudioFrameLog | None = None,
                                      masks: tuple[int, ...] = ROUTE_MASKS,
                                      initial_pause_evidence: dict[str, object] | None = None
                                      ) -> tuple[list[dict[str, object]], int, int, int]:
    """Pause once, then bind each approved active-input mask to one guest frame."""
    if (not isinstance(masks, tuple) or not 1 <= len(masks) <= AUDIO_WINDOW_FRAMES or
            any(type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK
                for mask in masks)):
        raise QualificationError("schedule", "invalid-fixed-input-segment")
    route_time_remaining(deadline)
    try:
        collector.drain()
        collector.expect_mask(0)
        keys.set_mask(0)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-input-posting-failed") from error
    if initial_pause_evidence is None:
        send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
        try:
            smoke._wait_for_paused_mvs_frontend(collector, process, deadline)
        except smoke.SmokeBlocked as error:
            raise QualificationError(error.stage, "frontend-pause-not-confirmed") from error
    route_time_remaining(deadline)
    rows = read_route_rows(smoke, log, audio_frame_log)
    if not rows:
        raise QualificationError("observations", "no-completed-guest-frame-observed")
    if len(rows) >= MAX_GUEST_FRAMES:
        raise QualificationError("frames", "guest-frame-ceiling-exceeded")
    paused_guest_frame = rows[-1].get("sequence")
    if type(paused_guest_frame) is not int:
        raise QualificationError("observations", "per-frame-input-observation-invalid")
    if initial_pause_evidence is not None:
        if not active_schedule_pause_evidence_valid(
                initial_pause_evidence, paused_guest_frame,
                latest_successful_video_sequence(collector)):
            raise QualificationError("schedule", "active-candidate-pause-evidence-invalid")
    start_index = len(rows)
    for mask in masks:
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, mask, deadline, audio_frame_log)
    if len(rows) - start_index != len(masks):
        raise QualificationError("schedule", "guest-frame-input-sequence-diverged")
    if [int(row["sampled_mask"]) for row in rows[start_index:]] != list(masks):
        raise QualificationError("schedule", "fixed-active-sequence-did-not-match")
    return rows, start_index, paused_guest_frame, latest_successful_video_sequence(collector)


def active_input_event_evidence(start_frame: int, *, masks: tuple[int, ...] = ROUTE_MASKS,
                                audio_variant: str | None = None) -> list[dict[str, object]]:
    if type(start_frame) is not int or start_frame <= 0:
        raise QualificationError("schedule", "invalid-active-input-start-frame")
    expected = (audio_active_input_masks(audio_variant)[:len(ROUTE_MASKS)]
                if audio_variant is not None else ROUTE_MASKS)
    if masks != expected:
        raise QualificationError("schedule", "fixed-active-input-events-inconsistent")
    specs = ACTIVE_INPUT_EVENT_SPECS
    if audio_variant == "omission":
        specs = (("right_hold", 8), ("neutral_after_right", 1),
                 ("action_omission_neutral", 1), ("neutral_release", 30))
    events = []
    offset = 0
    for name, frames in specs:
        segment = masks[offset:offset + frames]
        if len(segment) != frames or not segment or any(mask != segment[0] for mask in segment):
            raise QualificationError("schedule", "fixed-active-input-events-inconsistent")
        events.append({"event": name, "mask": segment[0], "frames": frames,
                       "guest_frame_start": start_frame + offset,
                       "guest_frame_end": start_frame + offset + frames - 1})
        offset += frames
    if offset != len(masks):
        raise QualificationError("schedule", "fixed-active-input-events-inconsistent")
    return events


def active_input_control_evidence(*, pause_guest_frame: int,
                                  pause_video_sequence: int,
                                  frame_count: int,
                                  capture_guest_frame: int,
                                  after_capture: dict[str, object],
                                  audio_variant: str | None) -> dict[str, object]:
    """Bind the control receipt to the video callback proven by its capture."""
    capture_video_sequence = pause_video_sequence
    if audio_variant is None:
        binding = after_capture.get("binding")
        sample_interval = (binding.get("sample_sequence_interval")
                           if isinstance(binding, dict) else None)
        video_interval = (binding.get("successful_video_interval")
                          if isinstance(binding, dict) else None)
        if (after_capture.get("stage") != "active-match-after-exchange" or
                after_capture.get("token") != "active_match" or
                not isinstance(binding, dict) or
                binding.get("exact_frame") != "paused-after-fixed-active-input" or
                binding.get("guest_frame_sequence") != capture_guest_frame or
                sample_interval != [capture_guest_frame, capture_guest_frame] or
                not isinstance(video_interval, list) or len(video_interval) != 2 or
                any(type(value) is not int or value <= 0 for value in video_interval) or
                video_interval[0] != video_interval[1] or
                video_interval[1] < pause_video_sequence):
            raise QualificationError("video", "active-capture-binding-invalid")
        capture_video_sequence = video_interval[1]
    return {
        "transport": "private-stdin", "pause_command": "PAUSE_TOGGLE",
        "pause_confirmed_guest_frame": pause_guest_frame,
        "frame_advance_command": "FRAMEADVANCE",
        "frame_advance_count": frame_count,
        "capture_command": ("SCREENSHOT" if audio_variant is None else
                            "TASK01_REFERENCE"),
        "paused_capture_video_sequence": capture_video_sequence,
        "paused_capture_guest_frame_sequence": capture_guest_frame,
        "network_control_enabled": False,
    }


def validate_input_replay_transport(manifest: dict[str, object], output: Path,
                                    receipt: dict[str, object], *,
                                    audio_variant: str | None) -> bool:
    """Reopen and compare both raw BSV inputs against this route's observed masks."""
    transport = receipt.get("input_replay_transport")
    fields = {
        "schema", "selector_schedule_sha256", "selector_replay_sha256",
        "selector_replay_relative_path", "selector_replay_sample_limit",
        "selector_replay_dual_port", "selector_observation_ranges",
        "selector_observation_record_upper_bound",
        "selector_observation_record_limit", "selector_replay_end_guest_frame",
        "selector_replay_end_policy", "selector_replay_eof_observed",
        "selector_replay_eof_marker_count", "selector_replay_completion_marker_count",
        "resolved_savestate_relative_path",
        "active_schedule_sha256",
        "active_replay_sha256", "active_replay_relative_path",
        "active_replay_start_guest_frame", "active_replay_sample_count",
        "active_replay_slot", "active_replay_command", "active_replay_halt_command",
        "active_replay_reply", "active_replay_reply_log_relative_path",
        "active_replay_reply_log_sha256", "active_replay_dual_port",
    }
    invocation = receipt.get("invocation_id")
    active_start = receipt.get("active_input_start_frame")
    if (not isinstance(transport, dict) or set(transport) != fields or
            transport.get("schema") != INPUT_REPLAY_TRANSPORT_SCHEMA or
            not isinstance(invocation, str) or
            not re.fullmatch(r"[0-9a-f]{32}", invocation) or
            type(active_start) is not int or active_start < 2 or
            transport.get("selector_replay_relative_path") !=
                f"work-{invocation}/selector-prefix.bsv" or
            transport.get("resolved_savestate_relative_path") !=
                f"work-{invocation}/savestates/" +
                f"{Path(manifest['game_zip']['resolved_path']).stem}.state" or
            transport.get("active_replay_relative_path") !=
                f"work-{invocation}/savestates/" +
                f"{Path(manifest['game_zip']['resolved_path']).stem}.replay0" or
            transport.get("active_replay_reply_log_relative_path") !=
                f"work-{invocation}/frontend-stdout-protocol.log" or
            not re_full_sha256(transport.get("active_replay_reply_log_sha256")) or
            transport.get("active_replay_start_guest_frame") != active_start or
            transport.get("selector_replay_sample_limit") !=
                transport.get("selector_replay_end_guest_frame") or
            transport.get("selector_replay_end_policy") !=
                "natural-eof-at-active-readiness" or
            transport.get("selector_replay_eof_observed") is not True or
            transport.get("selector_replay_eof_marker_count") != 1 or
            transport.get("selector_replay_completion_marker_count") != 1 or
            transport.get("selector_replay_dual_port") is not True or
            transport.get("active_replay_sample_count") !=
                len(audio_active_input_masks(audio_variant)
                    if audio_variant is not None else ROUTE_MASKS) or
            transport.get("active_replay_slot") != 0 or
            transport.get("active_replay_command") != "PLAY_REPLAY_SLOT 0" or
            transport.get("active_replay_halt_command") is not None or
            transport.get("active_replay_reply") != "PLAY_REPLAY_SLOT 0" or
            transport.get("active_replay_dual_port") is not True):
        return False
    active_masks = list(audio_active_input_masks(audio_variant)
                        if audio_variant is not None else ROUTE_MASKS)
    try:
        smoke = load_smoke()
    except QualificationError:
        return False
    try:
        parent_binding = manifest.get("_selector_parent_binding")
        parent_receipt = (parent_binding.get("receipt")
                          if isinstance(parent_binding, dict) else None)
        end_frame = route_selector_replay_end_frame(
            receipt.get("selector_inputs"),
            parent_receipt.get("captures") if isinstance(parent_receipt, dict) else None)
        if transport.get("selector_replay_end_guest_frame") != end_frame:
            return False
        capture_frames = route_selector_parent_capture_frames(
            parent_receipt.get("captures")
            if isinstance(parent_receipt, dict) else None)
        capture_frames.append(end_frame)
        if any(previous >= current for previous, current in
               zip(capture_frames, capture_frames[1:])):
            return False
        selector_masks = route_selector_replay_masks(
            receipt.get("selector_inputs"), end_frame=end_frame)
        observation_ranges = route_selector_replay_observation_ranges(
            smoke, receipt.get("selector_inputs"), capture_frames)
        observation_upper_bound = route_selector_replay_observation_record_upper_bound(
            selector_masks, observation_ranges)
        observation_limit = getattr(smoke, "MVS_OBSERVATION_LIMIT", None)
        if (observation_upper_bound is None or
                observation_limit != ROUTE_OBSERVATION_RECORD_LIMIT or
                observation_upper_bound > observation_limit):
            return False
        expected_selector = smoke.mvs_input_replay_bytes(
            selector_masks, dense_ranges=observation_ranges,
            force_two_ports=True)
        active_schedule = [0, *active_masks,
                           *([0] * ROUTE_REPLAY_NEUTRAL_TAIL_FRAMES)]
        expected_active = smoke.mvs_input_replay_bytes(
            active_schedule, dense_from=2, dense_until=len(active_schedule),
            force_two_ports=True)
        selector_path = output / transport["selector_replay_relative_path"]
        active_path = output / transport["active_replay_relative_path"]
        selector_bytes = read_private_owned_bytes(selector_path, MAX_ROUTE_REPLAY_BYTES)
        active_bytes = read_private_owned_bytes(active_path, MAX_ROUTE_REPLAY_BYTES)
        process_log = read_private_owned_bytes(
            output / f"work-{invocation}/process-output.log", MAX_LOG_BYTES)
        reply_log = read_private_owned_bytes(
            output / transport["active_replay_reply_log_relative_path"],
            smoke.FRONTEND_STDOUT_REPLY_LIMIT)
        eof_evidence = smoke.frontend_route_replay_eof_evidence(
            process_log, active_start_frame=active_start)
        state_target = smoke.frontend_savestate_redirect_path(process_log)
        expected_state_target = (output / transport[
            "resolved_savestate_relative_path"]).resolve(strict=False)
    except (QualificationError, smoke.SmokeBlocked, OSError, TypeError, ValueError):
        return False
    variant = audio_variant or "route"
    return (
        selector_bytes == expected_selector and active_bytes == expected_active and
        reply_log == b"PLAY_REPLAY_SLOT 0\n" and
        hashlib.sha256(reply_log).hexdigest() ==
            transport.get("active_replay_reply_log_sha256") and
        eof_evidence is not None and state_target is not None and
        state_target.resolve(strict=False) == expected_state_target and
        eof_evidence.get("eof_marker_count") ==
            transport.get("selector_replay_eof_marker_count") and
        eof_evidence.get("completion_marker_count") ==
            transport.get("selector_replay_completion_marker_count") and
        transport.get("selector_observation_ranges") ==
            [list(row) for row in observation_ranges] and
        transport.get("selector_observation_record_upper_bound") ==
            observation_upper_bound and
        transport.get("selector_observation_record_limit") == observation_limit and
        transport.get("selector_schedule_sha256") ==
            route_input_replay_schedule_sha256(
                kind="selector", masks=selector_masks,
                observation_ranges=observation_ranges) and
        transport.get("selector_replay_sha256") == hashlib.sha256(selector_bytes).hexdigest() and
        transport.get("active_schedule_sha256") == route_input_replay_schedule_sha256(
            kind="active", masks=active_masks, start_frame=active_start,
            variant=variant) and
        transport.get("active_replay_sha256") == hashlib.sha256(active_bytes).hexdigest())


def capture_identity(info: os.stat_result) -> tuple[int, ...]:
    """Identity fields that detect a capture swapped between lstat and open.

    Windows reports creation time as st_ctime and can report it differently for
    a path and an open handle, so that field is compared only on POSIX. Device,
    inode, size and modification time still bind the file on every host.
    """
    if POSIX_PERMISSION_BITS:
        return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns,
                info.st_ctime_ns)
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)


def capture_file_identity(path: Path) -> tuple[int, ...]:
    try:
        info = path.lstat()
    except OSError as error:
        raise QualificationError("video", "capture-copy-verification-failed") from error
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise QualificationError("video", "capture-copy-verification-failed")
    return capture_identity(info)


def screenshot_png_inventory(directory: Path) -> dict[Path, tuple[int, int, int, int, int]]:
    """Snapshot bounded producer PNGs without following links or touching unrelated files."""
    reject_symlink_components(directory)
    try:
        info = directory.lstat()
        if (stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode) or
                not owner_only_mode(info.st_mode) or
                (hasattr(os, "getuid") and info.st_uid != os.getuid())):
            raise QualificationError("video", "shared-screenshot-directory-invalid")
        entries = list(directory.iterdir())
    except QualificationError:
        raise
    except OSError as error:
        raise QualificationError("video", "shared-screenshot-directory-unavailable") from error
    if len(entries) > MAX_ROUTE_CAPTURES:
        raise QualificationError("video", "shared-screenshot-file-bound-exceeded")
    inventory = {}
    total_bytes = 0
    for path in entries:
        identity = capture_file_identity(path)
        total_bytes += identity[2]
        if total_bytes > 64 * 1024 * 1024:
            raise QualificationError("video", "shared-screenshot-byte-bound-exceeded")
        if path.suffix.lower() == ".png":
            inventory[path] = identity
    return inventory


def read_capture_bytes_stable(path: Path) -> bytes:
    """Read one bounded regular screenshot through a no-follow descriptor."""
    before = capture_file_identity(path)
    if before[2] > MAX_CAPTURE_BYTES:
        raise QualificationError("video", "frontend-capture-size-bound-exceeded")
    descriptor = -1
    try:
        descriptor = os.open(path, os.O_RDONLY | BINARY_FLAGS |
                             getattr(os, "O_NOFOLLOW", 0))
        opened = os.fstat(descriptor)
        if capture_identity(opened) != before:
            raise QualificationError("video", "capture-copy-verification-failed")
        chunks = []
        total = 0
        while total <= MAX_CAPTURE_BYTES:
            chunk = os.read(descriptor, min(1024 * 1024, MAX_CAPTURE_BYTES + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        after_fd = os.fstat(descriptor)
        after_path = capture_file_identity(path)
        after_identity = capture_identity(after_fd)
        if (total > MAX_CAPTURE_BYTES or after_identity != before or
                after_path != before or total != before[2]):
            raise QualificationError("video", "capture-copy-verification-failed")
        return b"".join(chunks)
    except QualificationError:
        raise
    except OSError as error:
        raise QualificationError("video", "capture-copy-verification-failed") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def copy_shared_screenshot_to_child(
        screenshot_directory: Path, child_captures: Path, source_snapshot: Path,
        before: dict[Path, tuple[int, int, int, int, int]]) -> Path:
    """Retain one verified shared producer capture in this child receipt directory."""
    source_root = screenshot_directory.resolve(strict=True)
    child_root = child_captures.resolve(strict=True)
    if source_root == child_root or source_snapshot.resolve(strict=True).parent != source_root:
        raise QualificationError("video", "shared-screenshot-source-invalid")
    source_identity = capture_file_identity(source_snapshot)
    source_bytes = read_capture_bytes_stable(source_snapshot)
    after = screenshot_png_inventory(screenshot_directory)
    new_producers = [path for path, identity in after.items()
                     if path != source_snapshot and before.get(path) != identity]
    if len(new_producers) != 1:
        raise QualificationError("video", "shared-screenshot-capture-count-invalid")
    producer = new_producers[0]
    producer_identity = capture_file_identity(producer)
    producer_bytes = read_capture_bytes_stable(producer)
    if producer_bytes != source_bytes:
        raise QualificationError("video", "shared-screenshot-copy-verification-failed")
    child_copy = child_captures / ("active-capture-copy-" + uuid.uuid4().hex + ".png")
    try:
        write_private_bytes_noreplace(child_copy, source_bytes)
    except QualificationError as error:
        raise QualificationError("video", "shared-screenshot-copy-write-failed") from error
    child_identity = capture_file_identity(child_copy)
    child_bytes = read_capture_bytes_stable(child_copy)
    if (child_bytes != source_bytes or
            hashlib.sha256(child_bytes).digest() != hashlib.sha256(source_bytes).digest() or
            capture_file_identity(source_snapshot) != source_identity or
            capture_file_identity(producer) != producer_identity or
            read_capture_bytes_stable(source_snapshot) != source_bytes or
            read_capture_bytes_stable(producer) != producer_bytes or
            capture_file_identity(child_copy) != child_identity):
        raise QualificationError("video", "shared-screenshot-copy-verification-failed")
    for source, identity in ((producer, producer_identity),
                             (source_snapshot, source_identity)):
        if capture_file_identity(source) != identity:
            raise QualificationError("video", "shared-screenshot-copy-verification-failed")
        try:
            source.unlink()
        except OSError as error:
            raise QualificationError("video", "shared-screenshot-source-cleanup-failed") from error
    remaining = screenshot_png_inventory(screenshot_directory)
    if any(path not in before or before.get(path) != identity
           for path, identity in remaining.items()):
        raise QualificationError("video", "shared-screenshot-directory-not-fresh")
    return child_copy


def request_paused_frame_screenshot(smoke, collector, captures: Path, process,
                                    deadline: float,
                                    expected_video_sequence: int,
                                    expected_guest_frame_sequence: int,
                                    audio_frame_log: RouteAudioFrameLog | None = None,
                                    screenshot_directory: Path | None = None,
                                    exact_frame: str = "paused-after-fixed-active-input"
                                    ) -> tuple[Path, dict[str, object]]:
    """Capture the cached post-exchange framebuffer without advancing the guest."""
    if (type(expected_video_sequence) is not int or expected_video_sequence <= 0 or
            type(expected_guest_frame_sequence) is not int or
            expected_guest_frame_sequence <= 0 or
            exact_frame not in {"paused-after-fixed-active-input",
                                "paused-before-first-how-to-play-confirm",
                                "paused-during-route-capture"}):
        raise QualificationError("video", "paused-frame-identity-unavailable")
    try:
        collector.drain()
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-observation-invalid") from error
    before_rows = read_route_rows(smoke, collector.log, audio_frame_log)
    if (not before_rows or before_rows[-1].get("sampled_mask") != 0 or
            before_rows[-1].get("sequence") != expected_guest_frame_sequence):
        raise QualificationError("schedule", "paused-frame-neutral-release-not-established")
    screenshot_directory = captures if screenshot_directory is None else screenshot_directory
    capture_deadline = min(deadline, time.monotonic() + 8.0)
    bound_video_sequence: int | None = None

    def progress_error(current_rows: list[dict[str, object]],
                       current_video_sequence: int) -> QualificationError:
        error = QualificationError(
            "schedule", "guest-frame-advanced-during-paused-screenshot")
        error.diagnostic = {
            "schema": "glueyneo.phase09.paused-screenshot-progress.v1",
            "expected_guest_frame": expected_guest_frame_sequence,
            "before_guest_frame": before_rows[-1].get("sequence"),
            "observed_guest_frame": (
                current_rows[-1].get("sequence") if current_rows else None),
            "expected_video_sequence": expected_video_sequence,
            "observed_video_sequence": current_video_sequence,
            "guest_rows_changed": current_rows != before_rows,
            "video_sequence_changed":
                current_video_sequence != expected_video_sequence,
        }
        return error

    # A V observation may be written after the matching guest input row. Wait
    # for the callback tied to this frozen guest row before asking RetroArch
    # to save its cached framebuffer. A later sample or changed input rows
    # remains a hard failure.
    while time.monotonic() < capture_deadline:
        if smoke.frontend_exited(process):
            raise QualificationError("video", "frontend-exited-during-paused-screenshot")
        route_time_remaining(deadline)
        try:
            collector.drain()
        except smoke.SmokeBlocked as error:
            raise QualificationError(error.stage, "frontend-observation-invalid") from error
        current_rows = read_route_rows(smoke, collector.log, audio_frame_log)
        try:
            video = latest_successful_video_observation(collector)
            current_video_sequence = int(video["successful_video_sequence"])
        except (QualificationError, KeyError, TypeError, ValueError) as error:
            raise QualificationError("observations",
                                     "video-frame-observation-unavailable") from error
        if current_rows != before_rows:
            raise progress_error(current_rows, current_video_sequence)
        sample_sequence = video.get("sample_sequence")
        sampled_mask = video.get("sampled_mask")
        if type(sample_sequence) is not int or sample_sequence > expected_guest_frame_sequence:
            raise progress_error(current_rows, current_video_sequence)
        if sample_sequence == expected_guest_frame_sequence:
            if (sampled_mask != 0 or
                    current_video_sequence < expected_video_sequence):
                raise QualificationError("video", "paused-frame-identity-changed")
            bound_video_sequence = current_video_sequence
            break
        time.sleep(min(0.005, max(0.0, capture_deadline - time.monotonic())))
    if bound_video_sequence is None:
        raise QualificationError("video", "paused-frame-video-callback-timeout")

    # Diagnostics and the final binding use the video callback proven to
    # correspond to the frozen guest row, which may be newer than the pause
    # wait had observed.
    expected_video_sequence = bound_video_sequence
    prior = smoke.screenshot_snapshot(screenshot_directory)
    send_frame_control_command(smoke, process, "SCREENSHOT")

    while time.monotonic() < capture_deadline:
        if smoke.frontend_exited(process):
            raise QualificationError("video", "frontend-exited-during-paused-screenshot")
        route_time_remaining(deadline)
        try:
            collector.drain()
        except smoke.SmokeBlocked as error:
            raise QualificationError(error.stage, "frontend-observation-invalid") from error
        current_rows = read_route_rows(smoke, collector.log, audio_frame_log)
        video = latest_successful_video_observation(collector)
        current_video_sequence = int(video["successful_video_sequence"])
        if (current_rows != before_rows or
                current_video_sequence != expected_video_sequence or
                video.get("sample_sequence") != expected_guest_frame_sequence or
                video.get("sampled_mask") != 0):
            raise progress_error(current_rows, current_video_sequence)
        fresh = smoke.select_active_scene_png(screenshot_directory, prior)
        if fresh is not None:
            stored, digest = fresh
            route_time_remaining(deadline)
            try:
                collector.drain()
            except smoke.SmokeBlocked as error:
                raise QualificationError(error.stage,
                                         "frontend-observation-invalid") from error
            final_rows = read_route_rows(smoke, collector.log, audio_frame_log)
            final_video = latest_successful_video_observation(collector)
            final_video_sequence = int(final_video["successful_video_sequence"])
            if (final_rows != before_rows or
                    final_video_sequence != expected_video_sequence or
                    final_video.get("sample_sequence") != expected_guest_frame_sequence or
                    final_video.get("sampled_mask") != 0):
                raise progress_error(final_rows, final_video_sequence)
            return stored, {
                "capture_sha256": digest,
                "invocation_id": collector.invocation_id,
                "sampled_mask": 0,
                "guest_frame_sequence": expected_guest_frame_sequence,
                "sample_sequence_interval": [expected_guest_frame_sequence,
                                             expected_guest_frame_sequence],
                "successful_video_interval": [expected_video_sequence,
                                               expected_video_sequence],
                "exact_frame": exact_frame,
            }
        time.sleep(min(0.005, max(0.0, capture_deadline - time.monotonic())))
    raise QualificationError("video", "paused-frame-screenshot-timeout")


def take_capture(smoke, collector, keys, captures: Path, mask: int,
                 stage: str, deadline: float,
                 active_observer: ActiveHUDObserver | None = None,
                 observer_holder: list[ActiveHUDObserver | None] | None = None,
                 tutorial_reference_feature: bytes | None = None,
                 paused_frame_video_sequence: int | None = None,
                 paused_frame_guest_sequence: int | None = None,
                 audio_frame_log: RouteAudioFrameLog | None = None,
                 screenshot_directory: Path | None = None,
                 pause_active_candidate_ocr: bool = False,
                 paused_frame_exact_frame: str = "paused-after-fixed-active-input"
                 ) -> dict[str, object]:
    capture_started = time.monotonic()
    try:
        if stage in ROUTE_CAPTURE_STAGES and paused_frame_video_sequence is None:
            raise QualificationError("video", "route-capture-requires-paused-identity")
        timeout = min(8.0, route_time_remaining(deadline))
        existing = [path for path in captures.iterdir() if path.is_file() and not path.is_symlink()]
        if len(existing) >= MAX_ROUTE_CAPTURES or sum(path.stat().st_size for path in existing) >= 64 * 1024 * 1024:
            raise QualificationError("video", "frontend-capture-budget-exhausted")
        capture_root = captures.resolve(strict=True)
        screenshot_directory = captures if screenshot_directory is None else screenshot_directory
        screenshot_root = screenshot_directory.resolve(strict=True)
        shared_screenshot = screenshot_root != capture_root
        source_before = screenshot_png_inventory(screenshot_directory) if shared_screenshot else {}
        if shared_screenshot and source_before:
            raise QualificationError("video", "shared-screenshot-directory-not-fresh")
        before_capture = {}
        for path in captures.iterdir():
            try:
                info = path.lstat()
            except OSError as error:
                raise QualificationError(
                    "video", "capture-copy-verification-failed") from error
            if stat.S_ISREG(info.st_mode):
                before_capture[path] = capture_identity(info)
        if paused_frame_video_sequence is None:
            stored, binding = smoke.request_active_scene_screenshot(
                collector, screenshot_directory, mask, timeout=timeout,
                post_transition=lambda key, down: keys.post_key(key, down))
        else:
            if mask != 0:
                raise QualificationError("video", "paused-frame-capture-requires-neutral")
            stored, binding = request_paused_frame_screenshot(
                smoke, collector, captures, collector.process, deadline,
                paused_frame_video_sequence, paused_frame_guest_sequence,
                audio_frame_log, screenshot_directory=screenshot_directory,
                exact_frame=paused_frame_exact_frame)
        route_time_remaining(deadline)
        stored = Path(stored)
        if shared_screenshot:
            stored = copy_shared_screenshot_to_child(
                screenshot_directory, captures, stored, source_before)
        if stored.resolve(strict=True).parent != capture_root:
            raise QualificationError("video", "capture-copy-verification-failed")
        stored_identity = capture_file_identity(stored)
        if stored_identity[2] > MAX_CAPTURE_BYTES:
            raise QualificationError("video", "frontend-capture-size-bound-exceeded")
        stored_bytes = read_capture_bytes_stable(stored)
        if (len(stored_bytes) != stored_identity[2] or
                capture_file_identity(stored) != stored_identity or
                not isinstance(binding, dict) or
                binding.get("capture_sha256") != hashlib.sha256(stored_bytes).hexdigest()):
            raise QualificationError("video", "capture-copy-verification-failed")

        originals = []
        for candidate in captures.iterdir():
            if candidate == stored or candidate.suffix.lower() != ".png":
                continue
            try:
                identity = capture_file_identity(candidate)
            except QualificationError:
                if candidate not in before_capture:
                    raise
                continue
            if before_capture.get(candidate) != identity:
                originals.append((candidate, identity))

        # RetroArch keeps the original screenshot beside the helper's immutable
        # byte copy. Compare every fresh original completely before deleting any;
        # a mismatch leaves all evidence in place and fails closed.
        for original, identity in originals:
            source_bytes = original.read_bytes()
            if (capture_file_identity(original) != identity or
                    source_bytes != stored_bytes):
                raise QualificationError("video", "capture-copy-verification-failed")
        if capture_file_identity(stored) != stored_identity or stored.read_bytes() != stored_bytes:
            raise QualificationError("video", "capture-copy-verification-failed")
        route_time_remaining(deadline)
        for original, identity in originals:
            if capture_file_identity(original) != identity:
                raise QualificationError("video", "capture-copy-verification-failed")
            try:
                original.unlink()
            except OSError as error:
                raise QualificationError(
                    "video", "capture-original-cleanup-failed") from error
        route_time_remaining(deadline)
        active_stages = {"first-match", "active-readiness",
                         "active-match-before-exchange",
                         "active-match-after-exchange"}
        if stage in active_stages and active_observer is None:
            raise QualificationError("observations", "active-hud-observer-required")
        observer_for_capture = active_observer
        if stage not in active_stages and observer_for_capture is None and observer_holder is not None:
            if len(observer_holder) != 1:
                raise QualificationError("observations", "active-hud-observer-handle-invalid")
            observer_for_capture = observer_holder[0]
            if observer_for_capture is None:
                observer_for_capture = ActiveHUDObserver(deadline)
                observer_holder[0] = observer_for_capture
        observer_warm_at_classification = bool(
            observer_for_capture is not None and observer_for_capture.warm)
        tutorial_capture_feature = None
        if stage == "how-to-play" and tutorial_reference_feature is not None:
            try:
                tutorial_capture_feature = tutorial_visual_reference_feature(
                    smoke.decode_png(stored))
            except smoke.SmokeBlocked as error:
                raise QualificationError(
                    "video", "captured-frame-decode-failed") from error
            if tutorial_capture_feature is None:
                raise QualificationError("video", "captured-frame-decode-failed")
        classification_pause = None
        if stage in active_stages:
            if stage == "first-match" and pause_active_candidate_ocr:
                def pause_candidate():
                    process = collector.process
                    if process is None or smoke.frontend_exited(process):
                        raise QualificationError(
                            "guest", "frontend-exited-before-active-classification")
                    route_time_remaining(deadline)
                    try:
                        collector.drain()
                        rows_before = read_route_rows(smoke, collector.log,
                                                      audio_frame_log)
                        collector.expect_mask(0)
                        keys.set_mask(0)
                    except smoke.SmokeBlocked as error:
                        raise QualificationError(
                            error.stage, "frontend-observation-invalid") from error
                    if not rows_before:
                        raise QualificationError(
                            "observations", "no-completed-guest-frame-observed")
                    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
                    try:
                        paused_video = smoke._wait_for_paused_mvs_frontend(
                            collector, process, deadline)
                        collector.drain()
                    except smoke.SmokeBlocked as error:
                        raise QualificationError(
                            error.stage, "frontend-pause-not-confirmed") from error
                    rows = read_route_rows(smoke, collector.log, audio_frame_log)
                    if (not rows or rows[-1].get("sampled_mask") != 0 or
                            type(rows[-1].get("sequence")) is not int or
                            len(rows) < len(rows_before) or
                            latest_successful_video_sequence(collector) != paused_video):
                        raise QualificationError(
                            "schedule", "active-candidate-pause-evidence-invalid")
                    return {"guest_frame_sequence": rows[-1]["sequence"],
                            "successful_video_sequence": paused_video,
                            "guest_row_count": len(rows)}

                def current_candidate_position():
                    try:
                        collector.drain()
                    except smoke.SmokeBlocked as error:
                        raise QualificationError(
                            error.stage, "frontend-observation-invalid") from error
                    rows = read_route_rows(smoke, collector.log, audio_frame_log)
                    if not rows:
                        raise QualificationError(
                            "observations", "no-completed-guest-frame-observed")
                    return {"guest_frame_sequence": rows[-1]["sequence"],
                            "successful_video_sequence":
                                latest_successful_video_sequence(collector)}

                def resume_rejected_candidate(pause_state):
                    process = collector.process
                    if process is None or smoke.frontend_exited(process):
                        raise QualificationError(
                            "guest", "frontend-exited-before-candidate-resume")
                    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
                    rows = wait_rows(
                        smoke, collector.log, process, collector,
                        pause_state["guest_row_count"] + 1, deadline, audio_frame_log)
                    row = rows[-1]
                    if (row.get("sequence") !=
                            pause_state["guest_frame_sequence"] + 1 or
                            row.get("sampled_mask") != 0):
                        raise QualificationError(
                            "schedule", "active-candidate-resume-ack-invalid")
                    return {"guest_frame_sequence": row["sequence"],
                            "sampled_mask": row["sampled_mask"]}

                classification, classification_pause = classify_active_capture_with_pause(
                    active_observer, stored, deadline,
                    pause_candidate=pause_candidate,
                    current_position=current_candidate_position,
                    resume_after_rejection=resume_rejected_candidate)
            else:
                classification = active_observer.classify(stored, deadline)
        else:
            classification = classify_capture(
                stored, deadline, stage, observer=observer_for_capture,
                tutorial_reference_feature=tutorial_reference_feature,
                tutorial_capture_feature=tutorial_capture_feature)
        token, recognized = classification[:2]
        capture_evidence = classification[2] if len(classification) == 3 else None
        if token == "active_match" and isinstance(capture_evidence, dict):
            active_hud_candidate = active_match_capture_evidence_valid({
                "sha256": capture_evidence.get("capture_sha256"),
                "active_match_evidence": capture_evidence})
            if not active_hud_candidate:
                raise QualificationError(
                    "observations", "active-hud-pixel-signature-evidence-invalid")
            try:
                round_intro_graphic_present = active_round_intro_graphic_pixel_marker(
                    smoke.decode_png(stored),
                    active_hud_candidate=active_hud_candidate)
            except smoke.SmokeBlocked as error:
                raise QualificationError(
                    "video", "active-hud-pixel-decode-failed") from error
            if type(round_intro_graphic_present) is not bool:
                raise QualificationError(
                    "video", "active-hud-pixel-decode-failed")
            capture_evidence = active_match_capture_evidence(
                capture_evidence.get("capture_sha256", ""),
                capture_evidence.get("timer_roi_mask", ""),
                capture_evidence.get("round_intro_present"),
                round_intro_graphic_present)
        route_time_remaining(deadline)
        capture = {"stage": stage, "token": token,
                   "relative_path": stored.relative_to(captures.parent).as_posix(),
                   "sha256": hashlib.sha256(stored.read_bytes()).hexdigest(),
                   "recognized_text": recognized, "binding": binding,
                   "capture_frontend_observer_warm": observer_warm_at_classification,
                   "capture_frontend_elapsed_ms": max(
                       0, math.ceil((time.monotonic() - capture_started) * 1000))}
        if classification_pause is not None:
            capture["classification_pause"] = classification_pause
        if token == "two_player_character_select" and capture_evidence is not None:
            capture["selector_cursor_evidence"] = capture_evidence
        if token == "active_match" and capture_evidence is not None:
            capture["active_match_evidence"] = capture_evidence
            if (isinstance(capture_evidence, dict) and
                    active_round_readiness_observation_valid({
                        "timer_roi_mask": capture_evidence.get("timer_roi_mask"),
                        "round_intro_present":
                            capture_evidence.get("round_intro_present"),
                        "round_intro_graphic_present":
                            capture_evidence.get(
                                "round_intro_graphic_present")})):
                capture["round_readiness"] = {
                    "timer_roi_mask": capture_evidence["timer_roi_mask"],
                    "round_intro_present": capture_evidence["round_intro_present"],
                    "round_intro_graphic_present": capture_evidence[
                        "round_intro_graphic_present"],
                }
        return capture
    except smoke.SmokeBlocked as error:
        if time.monotonic() >= deadline:
            raise QualificationError("timeout", "fixed-route-deadline-exceeded") from error
        # Preserve the bounded frontend helper's concrete cause in the private
        # receipt so a capture failure can be repaired from evidence. The
        # process stdout remains the fixed three-value public outcome.
        raise QualificationError(error.stage,
                                 "frontend-capture-failed: " + str(error)) from error


def take_route_capture(smoke, collector, keys, log: Path, captures: Path,
                       process, mask: int, stage: str, deadline: float,
                       active_observer: ActiveHUDObserver | None = None,
                       observer_holder: list[ActiveHUDObserver | None] | None = None,
                       tutorial_reference_feature: bytes | None = None,
                       audio_frame_log: RouteAudioFrameLog | None = None,
                       screenshot_directory: Path | None = None,
                       keep_paused_after_capture: bool = False,
                       held_neutral_frame_step: dict[str, object] | None = None
                       ) -> dict[str, object]:
    """Pause and acknowledge the guest before every route screenshot/classification.

    Rejected captures get one explicit neutral guest row while still paused. Only
    after that fresh capture and row acknowledgement does the frontend resume.
    An accepted first-match capture remains paused for the fixed frame-stepped
    input schedule.
    """
    if mask != 0:
        raise QualificationError("video", "route-capture-requires-neutral-mask")
    route_time_remaining(deadline)
    if process is None or smoke.frontend_exited(process):
        raise QualificationError("guest", "frontend-exited-before-route-capture")
    try:
        collector.drain()
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-observation-invalid") from error
    before = read_route_rows(smoke, log, audio_frame_log)
    if not before:
        raise QualificationError("observations", "no-completed-guest-frame-observed")
    if (len(before) + MAX_ROUTE_CAPTURE_MINIMUM_HEADROOM >
            MAX_GUEST_FRAMES):
        raise QualificationError("frames", "guest-frame-ceiling-exceeded")
    if before[-1].get("sampled_mask") != 0:
        raise QualificationError("schedule", "route-capture-neutral-sample-not-established")
    try:
        collector.expect_mask(0)
        keys.set_mask(0)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-input-posting-failed") from error

    capture_pause_started = time.monotonic()
    if held_neutral_frame_step is None:
        initial_video = latest_successful_video_sequence(collector)
        send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
        paused_video, paused_rows = wait_for_route_capture_pause(
            smoke, collector, log, process, deadline, initial_video,
            len(before), audio_frame_log)
    else:
        if (stage != "active-readiness" or
                not active_round_held_frame_step_valid(held_neutral_frame_step) or
                before[-1].get("sequence") !=
                    held_neutral_frame_step["guest_frame_sequence"] or
                any(row.get("sequence") !=
                        held_neutral_frame_step["origin_guest_frame_sequence"] + index + 1 or
                    row.get("sampled_mask") != 0
                    for index, row in enumerate(before[
                        held_neutral_frame_step["origin_guest_frame_sequence"]:
                        held_neutral_frame_step["guest_frame_sequence"]]))):
            raise QualificationError("schedule", "held-neutral-route-capture-boundary-invalid")
        paused_rows = before
        paused_video = latest_successful_video_sequence(collector)
    pause_guest = int(paused_rows[-1]["sequence"])
    pause_row_count = len(paused_rows)

    capture = take_capture(
        smoke, collector, keys, captures, 0, stage, deadline,
        active_observer=active_observer,
        observer_holder=observer_holder,
        tutorial_reference_feature=tutorial_reference_feature,
        paused_frame_video_sequence=paused_video,
        paused_frame_guest_sequence=pause_guest,
        audio_frame_log=audio_frame_log,
        screenshot_directory=screenshot_directory,
        paused_frame_exact_frame="paused-during-route-capture")
    capture_binding = capture.get("binding")
    capture_video_interval = (capture_binding.get("successful_video_interval")
                              if isinstance(capture_binding, dict) else None)
    if (not isinstance(capture_video_interval, list) or
            len(capture_video_interval) != 2 or
            capture_video_interval[0] != capture_video_interval[1] or
            type(capture_video_interval[1]) is not int or
            capture_video_interval[1] < paused_video or
            capture_binding.get("guest_frame_sequence") != pause_guest or
            capture_binding.get("sample_sequence_interval") !=
                [pause_guest, pause_guest]):
        raise QualificationError("video", "paused-frame-identity-changed")
    paused_video = capture_video_interval[1]
    try:
        collector.drain()
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-observation-invalid") from error
    if (read_route_rows(smoke, log, audio_frame_log) != paused_rows or
            latest_successful_video_sequence(collector) != paused_video):
        raise QualificationError("schedule", "guest-frame-advanced-during-route-capture")

    accepted_match = (stage in {"first-match", "active-readiness"} and
                      capture.get("token") == "active_match" and
                      active_match_capture_evidence_valid(capture))
    retain_pause = (keep_paused_after_capture is True and
                    not accepted_match and capture.get("token") != "unknown")
    is_active_candidate = stage in {"first-match", "active-readiness"}
    pause_status = ("accepted-active-match" if accepted_match else
                    "paused-after-capture-ack" if retain_pause else
                    "resumed-after-capture")
    capture_pause: dict[str, object] = {
        "status": pause_status,
        "pause_command": ("FRAMEADVANCE_HELD" if held_neutral_frame_step is not None
                          else "PAUSE_TOGGLE"),
        "pause_guest_frame_sequence": pause_guest,
        "pause_video_sequence": paused_video,
        "guest_row_count_at_capture": pause_row_count,
        "guest_rows_stable_during_capture": True,
        "frame_advance_command": None if accepted_match else "FRAMEADVANCE",
        "resume_ack_guest_frame_sequence": None,
        "resume_ack_sampled_mask": None,
        "resume_command": None if accepted_match or retain_pause else "PAUSE_TOGGLE",
    }
    if held_neutral_frame_step is not None:
        capture_pause["held_neutral_frame_step"] = held_neutral_frame_step
    if accepted_match:
        capture["classification_pause"] = {
            "status": "accepted",
            "pause_command": ("FRAMEADVANCE_HELD"
                              if held_neutral_frame_step is not None
                              else "PAUSE_TOGGLE"),
            "pause_confirmed_guest_frame_sequence": pause_guest,
            "pause_confirmed_video_sequence": paused_video,
            "ocr_completed_guest_frame_sequence": pause_guest,
            "ocr_completed_video_sequence": paused_video,
            "guest_rows_stable_during_ocr": True,
            "resume_command": None,
            "resume_ack_guest_frame_sequence": None,
            "resume_ack_sampled_mask": None,
        }
        if held_neutral_frame_step is not None:
            capture["classification_pause"][
                "held_neutral_frame_step"] = held_neutral_frame_step
    elif held_neutral_frame_step is not None:
        capture_pause["status"] = "paused-after-readiness-rejection"
        capture_pause["frame_advance_command"] = None
        capture_pause["resume_ack_guest_frame_sequence"] = None
        capture_pause["resume_ack_sampled_mask"] = None
        capture_pause["resume_command"] = None
    else:
        if pause_row_count >= MAX_GUEST_FRAMES:
            raise QualificationError("frames", "guest-frame-ceiling-exceeded")
        acknowledged = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, 0, deadline, audio_frame_log)
        if (len(acknowledged) != pause_row_count + 1 or
                acknowledged[-1].get("sequence") != pause_guest + 1 or
                acknowledged[-1].get("sampled_mask") != 0):
            raise QualificationError("schedule", "route-capture-resume-ack-invalid")
        capture_pause["resume_ack_guest_frame_sequence"] = pause_guest + 1
        capture_pause["resume_ack_sampled_mask"] = 0
        if is_active_candidate:
            capture["classification_pause"] = {
                "status": "rejected", "pause_command": "PAUSE_TOGGLE",
                "pause_confirmed_guest_frame_sequence": pause_guest,
                "pause_confirmed_video_sequence": paused_video,
                "ocr_completed_guest_frame_sequence": pause_guest,
                "ocr_completed_video_sequence": paused_video,
                "guest_rows_stable_during_ocr": True,
                "resume_command": "PAUSE_TOGGLE",
                "resume_ack_guest_frame_sequence": pause_guest + 1,
                "resume_ack_sampled_mask": 0,
            }
        if not retain_pause:
            send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
    capture["capture_pause"] = capture_pause
    capture["capture_frontend_elapsed_ms"] = max(
        0, math.ceil((time.monotonic() - capture_pause_started) * 1000))
    return capture


def wait_for_active_round_readiness(smoke, keys, collector, log: Path,
                                   captures: Path, process, deadline: float,
                                   audio_frame_log: RouteAudioFrameLog | None,
                                   active_capture: dict[str, object],
                                   active_observer: ActiveHUDObserver,
                                   route_capture, screenshot_directory: Path,
                                   attempt: dict[str, object], *,
                                   audio_window: bool
                                   ) -> tuple[dict[str, object], dict[str, object]]:
    """Wait one bounded neutral interval for a falling timer and no intro cue."""
    binding = active_capture.get("binding")
    pause = active_capture.get("classification_pause")
    if (active_capture.get("stage") != "first-match" or
            active_capture.get("token") != "active_match" or
            not isinstance(binding, dict) or not isinstance(pause, dict) or
            pause.get("status") != "accepted" or
            type(binding.get("guest_frame_sequence")) is not int or
            type(binding.get("successful_video_interval")) is not list):
        raise QualificationError("schedule", "active-round-baseline-boundary-invalid")
    baseline_sequence = int(binding["guest_frame_sequence"])
    baseline_observation = active_capture.get("round_readiness")
    if not active_round_readiness_observation_valid(baseline_observation):
        raise QualificationError(
            "observations", "active-round-baseline-timer-evidence-invalid")
    budget = active_round_readiness_budget(
        baseline_sequence, attempt["captures"], audio_window=audio_window,
        polls_remaining=MAX_ACTIVE_ROUND_READINESS_POLLS,
        future_capture_elapsed_overrides_ms=(
            [ACTIVE_HUD_COLD_CAPTURE_RESERVE_MS] if audio_window else
            [ACTIVE_READINESS_CAPTURE_RESERVE_MS,
             ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]))
    readiness: dict[str, object] = {
        "policy": ACTIVE_ROUND_READINESS_POLICY,
        "status": "waiting",
        "baseline_capture_sha256": active_capture.get("sha256"),
        "baseline_guest_frame_sequence": baseline_sequence,
        "baseline_video_sequence": binding["successful_video_interval"][1],
        "baseline_observation": baseline_observation,
        "poll_interval_guest_rows": ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS,
        "max_poll_count": MAX_ACTIVE_ROUND_READINESS_POLLS,
        "max_guest_rows_per_poll": MAX_ACTIVE_ROUND_READINESS_PAUSE_ROWS,
        "polls": [], "budget_before_poll": budget,
        "budget_after_poll": None,
        "earliest_active_input_start_frame": baseline_sequence + 1,
        "active_input_start_frame": None,
    }
    attempt["active_round_readiness"] = readiness
    if (budget is None or not budget.get("fits") or
            budget.get("required_guest_rows", MAX_GUEST_FRAMES + 1) >
                MAX_GUEST_FRAMES):
        readiness["status"] = "budget-refused"
        raise QualificationError("frames", "active-round-readiness-budget-refused")

    rows = read_route_rows(smoke, log, audio_frame_log)
    if (not rows or rows[-1].get("sequence") != baseline_sequence or
            rows[-1].get("sampled_mask") != 0 or
            pause.get("pause_confirmed_guest_frame_sequence") != baseline_sequence):
        readiness["status"] = "baseline-row-mismatch"
        raise QualificationError("schedule", "active-round-readiness-baseline-row-invalid")
    process = collector.process if process is None else process
    if process is None or smoke.frontend_exited(process):
        readiness["status"] = "frontend-exited"
        raise QualificationError("guest", "frontend-exited-before-round-readiness")
    target_sequence = baseline_sequence + ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS
    pause_target = target_sequence - MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS
    if pause_target <= baseline_sequence:
        readiness["status"] = "pause-headroom-invalid"
        raise QualificationError("schedule", "active-round-readiness-pause-target-invalid")
    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
    rows = wait_rows(smoke, log, process, collector, pause_target,
                     deadline, audio_frame_log)
    if (len(rows) < pause_target or
            int(rows[-1].get("sequence", MAX_GUEST_FRAMES + 1)) >
                target_sequence - 1 or
            any(row.get("sequence") != baseline_sequence + index + 1 or
                row.get("sampled_mask") != 0
                for index, row in enumerate(rows[baseline_sequence:]))):
        readiness["status"] = "neutral-wait-invalid"
        raise QualificationError("schedule", "active-round-readiness-neutral-wait-invalid")

    pause_video_before = latest_successful_video_sequence(collector)
    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
    try:
        paused_video, paused_rows = wait_for_route_capture_pause(
            smoke, collector, log, process, deadline, pause_video_before,
            len(rows), audio_frame_log)
    except smoke.SmokeBlocked as error:
        readiness["status"] = "pause-failed"
        raise QualificationError(
            error.stage, "active-round-readiness-pause-failed") from error
    pause_guest_sequence = int(paused_rows[-1]["sequence"])
    if (pause_guest_sequence > target_sequence - 1 or
            any(row.get("sequence") != baseline_sequence + index + 1 or
                row.get("sampled_mask") != 0
                for index, row in enumerate(paused_rows[baseline_sequence:]))):
        readiness["status"] = "pause-past-target"
        raise QualificationError("schedule", "active-round-readiness-pause-late")
    frame_advance_count = target_sequence - pause_guest_sequence
    rows = paused_rows
    for expected_sequence in range(pause_guest_sequence + 1,
                                   target_sequence + 1):
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, 0, deadline,
            audio_frame_log)
        if (not rows or rows[-1].get("sequence") != expected_sequence or
                rows[-1].get("sampled_mask") != 0):
            readiness["status"] = "neutral-frame-step-invalid"
            raise QualificationError(
                "schedule", "active-round-readiness-neutral-frame-step-invalid")
    if (len(rows) != target_sequence or rows[-1].get("sequence") != target_sequence or
            any(row.get("sequence") != baseline_sequence + index + 1 or
                row.get("sampled_mask") != 0
                for index, row in enumerate(rows[baseline_sequence:target_sequence]))):
        readiness["status"] = "neutral-sequence-invalid"
        raise QualificationError("schedule", "active-round-readiness-neutral-sequence-invalid")
    held_neutral_frame_step = {
        "origin_guest_frame_sequence": baseline_sequence,
        "pause_target_guest_frame_sequence": pause_target,
        "pause_confirmed_guest_frame_sequence": pause_guest_sequence,
        "guest_frame_sequence": target_sequence,
        "frame_advance_command": "FRAMEADVANCE",
        "frame_advance_count": frame_advance_count,
        "first_guest_frame_sequence": pause_guest_sequence + 1,
        "last_guest_frame_sequence": target_sequence,
    }

    capture = route_capture(
        smoke, collector, keys, log, captures, process, 0,
        "active-readiness", deadline, active_observer=active_observer,
        audio_frame_log=audio_frame_log,
        screenshot_directory=screenshot_directory,
        held_neutral_frame_step=held_neutral_frame_step)
    attempt["captures"].append(capture)
    capture_binding = capture.get("binding")
    sample_sequence = (capture_binding.get("guest_frame_sequence")
                       if isinstance(capture_binding, dict) else None)
    if (capture.get("token") != "active_match" or
            not active_match_capture_evidence_valid(capture) or
            type(sample_sequence) is not int or sample_sequence != target_sequence):
        readiness["status"] = "active-hud-lost"
        raise QualificationError("observations", "active-round-readiness-hud-lost")
    all_rows = read_route_rows(smoke, log, audio_frame_log)
    intervening = all_rows[baseline_sequence:sample_sequence]
    if (len(intervening) != sample_sequence - baseline_sequence or
            any(row.get("sequence") != baseline_sequence + index + 1 or
                row.get("sampled_mask") != 0
                for index, row in enumerate(intervening))):
        readiness["status"] = "neutral-sequence-invalid"
        raise QualificationError("schedule", "active-round-readiness-neutral-sequence-invalid")

    observation = capture.get("round_readiness")
    if not active_round_readiness_observation_valid(observation):
        readiness["status"] = "invalid-observation"
        raise QualificationError(
            "observations", "active-round-readiness-observation-invalid")
    poll = {
        "guest_frame_sequence": sample_sequence,
        "video_sequence": capture_binding["successful_video_interval"][1],
        "capture_sha256": capture.get("sha256"),
        "observation": observation,
        "neutral_guest_rows": sample_sequence - baseline_sequence,
        "budget": budget,
    }
    readiness["polls"] = [poll]
    after_budget = active_round_readiness_budget(
        sample_sequence, attempt["captures"], audio_window=audio_window,
        polls_remaining=0,
        future_capture_elapsed_overrides_ms=(
            [] if audio_window else [ACTIVE_POST_EXCHANGE_CAPTURE_RESERVE_MS]))
    readiness["budget_after_poll"] = after_budget
    if after_budget is None or not after_budget.get("fits"):
        readiness["status"] = "budget-exhausted-after-poll"
        raise QualificationError("frames", "active-round-readiness-post-poll-budget-refused")
    decision = active_round_readiness_decision(
        baseline_observation, observation)
    if decision != "ready":
        readiness["status"] = "not-ready" if decision == "wait" else "invalid-observation"
        readiness["last_decision"] = decision
        raise QualificationError(
            "frames", "active-round-readiness-not-reached-within-bound")
    readiness["status"] = "ready"
    readiness["ready_guest_frame_sequence"] = sample_sequence
    readiness["earliest_active_input_start_frame"] = sample_sequence + 1
    readiness["active_input_start_frame"] = sample_sequence + 1
    attempt["ordered_checkpoints"].append("active_round_ready")
    return capture, readiness


def wait_for_route_capture_pause(smoke, collector, log: Path, process,
                                 deadline: float, initial_video_sequence: int,
                                 initial_guest_row_count: int,
                                 audio_frame_log: RouteAudioFrameLog | None = None
                                 ) -> tuple[int, list[dict[str, object]]]:
    """Confirm pause while continuously enforcing the guest-row watchdog."""
    stable_since = time.monotonic()
    last_video = initial_video_sequence
    last_guest_sequence = initial_guest_row_count
    while True:
        route_time_remaining(deadline)
        if smoke.frontend_exited(process):
            raise QualificationError("guest", "frontend-exited-before-route-pause")
        time.sleep(min(0.002, route_time_remaining(deadline)))
        try:
            collector.drain()
        except smoke.SmokeBlocked as error:
            raise QualificationError(error.stage,
                                     "frontend-observation-invalid") from error
        rows = read_route_rows(smoke, log, audio_frame_log)
        if len(rows) > MAX_GUEST_FRAMES:
            raise QualificationError("frames", "guest-frame-ceiling-exceeded")
        if (len(rows) < initial_guest_row_count or
                len(rows) - initial_guest_row_count >
                    MAX_ROUTE_CAPTURE_PAUSE_TRANSITION_ROWS or
                any(row.get("sampled_mask") != 0
                    for row in rows[max(0, initial_guest_row_count - 1):])):
            raise QualificationError("schedule", "route-capture-pause-ack-invalid")
        guest_sequence = (int(rows[-1]["sequence"]) if rows else 0)
        try:
            current_video = latest_successful_video_sequence(collector)
        except QualificationError as error:
            raise QualificationError(error.stage,
                                     "frontend-observation-invalid") from error
        if current_video != last_video or guest_sequence != last_guest_sequence:
            last_video = current_video
            last_guest_sequence = guest_sequence
            stable_since = time.monotonic()
        elif time.monotonic() - stable_since >= 0.25:
            if (not rows or rows[-1].get("sequence") != len(rows) or
                    rows[-1].get("sequence") is None):
                raise QualificationError(
                    "observations", "per-frame-input-observation-invalid")
            return current_video, rows


def route_capture_pause_evidence_valid(capture: dict[str, object], *,
                                       required: bool = False) -> bool:
    binding = capture.get("binding")
    guarded = (isinstance(binding, dict) and
               binding.get("exact_frame") == "paused-during-route-capture")
    evidence = capture.get("capture_pause")
    if not guarded:
        return not required and evidence is None
    if not isinstance(evidence, dict):
        return False
    required_keys = {
            "status", "pause_command", "pause_guest_frame_sequence",
            "pause_video_sequence", "guest_row_count_at_capture",
            "guest_rows_stable_during_capture", "frame_advance_command",
            "resume_ack_guest_frame_sequence", "resume_ack_sampled_mask",
            "resume_command"}
    pause_command = evidence.get("pause_command")
    held_step = evidence.get("held_neutral_frame_step")
    if capture.get("stage") == "active-readiness" and pause_command != "FRAMEADVANCE_HELD":
        return False
    if pause_command == "FRAMEADVANCE_HELD":
        if (capture.get("stage") != "active-readiness" or
                not active_round_held_frame_step_matches_capture(
                    held_step, evidence.get("pause_guest_frame_sequence"))):
            return False
        required_keys.add("held_neutral_frame_step")
    elif pause_command != "PAUSE_TOGGLE" or "held_neutral_frame_step" in evidence:
        return False
    if set(evidence) != required_keys:
        return False
    sample_interval = binding.get("sample_sequence_interval")
    video_interval = binding.get("successful_video_interval")
    pause_guest = evidence.get("pause_guest_frame_sequence")
    pause_video = evidence.get("pause_video_sequence")
    if (evidence.get("guest_rows_stable_during_capture") is not True or
            type(pause_guest) is not int or pause_guest <= 0 or
            type(pause_video) is not int or pause_video <= 0 or
            type(evidence.get("guest_row_count_at_capture")) is not int or
            evidence.get("guest_row_count_at_capture") != pause_guest or
            not isinstance(sample_interval, list) or
            len(sample_interval) != 2 or
            any(type(value) is not int for value in sample_interval) or
            not isinstance(video_interval, list) or
            len(video_interval) != 2 or
            any(type(value) is not int for value in video_interval) or
            sample_interval != [pause_guest, pause_guest] or
            video_interval != [pause_video, pause_video] or
            type(binding.get("sampled_mask")) is not int or
            binding.get("sampled_mask") != 0 or
            type(binding.get("guest_frame_sequence")) is not int or
            binding.get("guest_frame_sequence") != pause_guest):
        return False
    accepted_match = (capture.get("stage") in {"first-match", "active-readiness"} and
                      capture.get("token") == "active_match" and
                      active_match_capture_evidence_valid(capture))
    if accepted_match:
        return (evidence.get("status") == "accepted-active-match" and
                evidence.get("frame_advance_command") is None and
                evidence.get("resume_ack_guest_frame_sequence") is None and
                evidence.get("resume_ack_sampled_mask") is None and
                evidence.get("resume_command") is None)
    common_ack = (
        evidence.get("frame_advance_command") == "FRAMEADVANCE" and
        type(evidence.get("resume_ack_guest_frame_sequence")) is int and
        evidence.get("resume_ack_guest_frame_sequence") == pause_guest + 1 and
        type(evidence.get("resume_ack_sampled_mask")) is int and
        evidence.get("resume_ack_sampled_mask") == 0)
    if evidence.get("status") == "resumed-after-capture":
        return common_ack and evidence.get("resume_command") == "PAUSE_TOGGLE"
    return (evidence.get("status") == "paused-after-capture-ack" and
            common_ack and evidence.get("resume_command") is None)


def visual_effect(before: dict[str, object], after: dict[str, object], smoke) -> dict[str, object]:
    first = Path(before["_path"])
    second = Path(after["_path"])
    try:
        a = smoke.decode_png(first)
        b = smoke.decode_png(second)
    except smoke.SmokeBlocked as error:
        raise QualificationError("video", "captured-frame-decode-failed") from error
    if a[:3] != b[:3] or a[0] < 320 or a[1] < 200:
        raise QualificationError("video", "captured-frame-geometry-mismatch")
    width, height, channels, pixels_a = a
    _width, _height, _channels, pixels_b = b
    # Count pixel changes in the lower-left half, where P1's fighter occupies
    # the ordinary 1P Neo Geo stage. The interval spans the fixed movement,
    # attack, and release sequence; this is visual output evidence, not a
    # claim about a particular animation frame or physical display.
    left, right = width // 8, width * 5 // 8
    top, bottom = height * 2 // 5, height * 19 // 20
    changed = sampled = 0
    for y in range(top, bottom, 2):
        for x in range(left, right, 2):
            offset = (y * width + x) * channels
            if pixels_a[offset:offset + channels] != pixels_b[offset:offset + channels]:
                changed += 1
            sampled += 1
    fraction = changed / sampled if sampled else 0.0
    if fraction < 0.01:
        raise QualificationError("video", "fixed-exchange-had-no-visible-p1-region-change")
    return {"sampled_pixels": sampled, "changed_pixels": changed,
            "changed_fraction": fraction}


def capture_with_private_path(capture: object, captures_root: Path
                              ) -> dict[str, object]:
    """Add a temporary decoder path without mutating receipt provenance."""
    if not isinstance(capture, dict) or not isinstance(captures_root, Path):
        raise QualificationError("video", "capture-path-view-invalid")
    relative = capture.get("relative_path")
    if (not isinstance(relative, str) or not relative or
            Path(relative).is_absolute() or ".." in Path(relative).parts):
        raise QualificationError("video", "capture-path-view-invalid")
    return {**capture, "_path": str(captures_root / relative)}


def self_validate_route_attempt(manifest: dict[str, object], output: Path,
                                attempt: dict[str, object]) -> None:
    """Fail a live route before reporting success if its retained receipt is invalid."""
    if attempt.get("status") != "pass":
        return
    try:
        validate_receipt_record(manifest, output, attempt)
    except QualificationError as error:
        attempt.update(status="fail", failure={
            "stage": "receipt", "reason": error.reason})
    except Exception as error:
        attempt.update(status="fail", failure={
            "stage": "internal",
            "reason": "route-receipt-self-validation-error-" + type(error).__name__})


def run_route(manifest: dict[str, object], output: Path, smoke, *,
              selector_discovery: bool = False,
              audio_variant: str | None = None,
              task01_start_guest_frame: int | None = None,
              task01_selector_inputs: object = None,
              task01_binding: dict[str, object] | None = None,
              prepared_override: dict[str, object] | None = None) -> dict[str, object]:
    selector_parent_binding = manifest.get("_selector_parent_binding")
    selector_parent_replay = selector_parent_binding is not None
    if audio_variant not in {None, "action", "omission"}:
        raise QualificationError("audio", "matched-route-variant-invalid")
    if selector_discovery and audio_variant is not None:
        raise QualificationError("audio", "selector-discovery-audio-combination-invalid")
    if selector_discovery and selector_parent_replay:
        raise QualificationError("selector", "selector-discovery-parent-replay-invalid")
    uses_bsv_inputs = selector_parent_replay and not selector_discovery
    use_bound_selector_timeline = selector_replay_uses_bound_timeline(
        audio_variant, selector_parent_replay)
    if ((audio_variant is None and task01_start_guest_frame is not None) or
            (audio_variant is not None and
             (type(task01_start_guest_frame) is not int or
              not 1 <= task01_start_guest_frame <=
              MAX_GUEST_FRAMES - AUDIO_WINDOW_FRAMES + 1)) or
            (audio_variant is None and task01_selector_inputs is not None) or
            (audio_variant is not None and
             (selector_input_frame_map(task01_selector_inputs) is None or
              not isinstance(task01_binding, dict) or
              not isinstance(task01_binding.get("_task01_receipt"), dict) or
              not isinstance(task01_binding.get("_task01_output"), Path)))):
        raise QualificationError("audio", "task01-active-input-start-frame-invalid")
    task01_selector_frame_targets = (
        selector_input_frame_map(task01_selector_inputs)
        if audio_variant is not None else
        selector_input_frame_map(selector_parent_binding["receipt"].get("selector_inputs"))
        if selector_parent_replay else {})
    if selector_parent_replay and task01_selector_frame_targets is None:
        raise QualificationError("preflight", "selector-parent-input-timeline-invalid")
    receipt_path = output / (DISCOVERY_RECEIPT_NAME if selector_discovery
                             else RECEIPT_NAME)
    if receipt_path.exists() or receipt_path.is_symlink():
        raise QualificationError("receipt", "no-replace-receipt-already-exists")
    try:
        if sys.platform != "darwin":
            raise QualificationError("preflight", "actual-route-requires-macos")
        if not uses_bsv_inputs:
            smoke.preflight_keyboard_posting()
        smoke.refuse_stacked_launch()
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-preflight-blocked") from error
    prepared = (prepared_override if prepared_override is not None else
                prepare_invocation(manifest, output, smoke,
                                   audio_recording=audio_variant is not None))
    if audio_variant is not None and (
            prepared.get("audio_recording") is not True or
            not isinstance(prepared.get("audio_restart_dir"), Path)):
        raise QualificationError("preflight", "matched-route-audio-recorder-not-prepared")
    work, captures = prepared["work"], prepared["captures"]
    log = work / "process-output.log"
    log.touch(mode=0o600)
    stdout_reply_log = work / "frontend-stdout-protocol.log"
    if stdout_reply_log.exists() or stdout_reply_log.is_symlink():
        raise QualificationError("preflight", "frontend-stdout-protocol-log-not-fresh")
    prepared["stdout_reply_log"] = stdout_reply_log
    audio_frame_log = RouteAudioFrameLog()
    invocation = prepared["invocation"]
    process = None
    exit_code = None
    active_observer: ActiveHUDObserver | None = None
    observer_holder: list[ActiveHUDObserver | None] = [None]
    tutorial_reference_feature = manifest["_tutorial_reference_feature"]
    attempt: dict[str, object] = {
        "schema": DISCOVERY_RECEIPT_SCHEMA if selector_discovery else RECEIPT_SCHEMA,
        "status": "running", "mode": "selector-discovery" if selector_discovery else "route",
        "invocation_id": invocation, "fixed_target": {
            "player1": "Kaede", "opponent": "Moriya",
            "stage_policy": "ordinary-default", "guest_frame_ceiling": MAX_GUEST_FRAMES,
            "frontend_frame_ceiling": MAX_FRONTEND_FRAMES,
            "startup_ready_policy": STARTUP_READY_POLICY,
            "selector_sample_ack_policy": SELECTOR_SAMPLE_ACK_POLICY,
            "first_match_capture_policy": FIRST_MATCH_CAPTURE_POLICY,
        "active_round_readiness_policy": ACTIVE_ROUND_READINESS_POLICY,
            "selector_inputs": list(SELECTOR_MASKS), "active_inputs": list(ROUTE_MASKS)},
        "identity": {key: prepared[key] for key in (
            "game_sha256", "bios_sha256", "ordinary_core_sha256", "core_sha256",
            "witness_sha256", "route_tool_sha256", "info_sha256",
            "comparison_sha256", "config_sha256", "visual_reference_sha256")},
        "captures": [], "startup_ready": None, "ordered_checkpoints": [],
        "selector_inputs": [], "active_input_rows": [],
        "active_input_start_frame": None, "active_input_frames": [],
        "active_input_events": [], "active_input_control": None,
        "input_replay_transport": None,
        "task01_baseline_alignment": None,
    }
    reused_task01_after_capture = None
    if selector_parent_replay:
        parent_reference = selector_parent_route_reference(selector_parent_binding)
        if parent_reference is None:
            raise QualificationError("preflight", "selector-parent-evidence-unavailable")
        attempt["selector_parent_provenance"] = parent_reference
        attempt["captures"] = materialize_selector_parent_captures(
            selector_parent_binding, captures)
    if audio_variant is not None:
        attempt["audio_variant"] = audio_variant
        attempt["active_start_alignment"] = None
        attempt["identity"]["shared_screenshot_directory"] = str(
            prepared["screenshot_directory"].resolve(strict=True))
        override_path = prepared.get("audio_savestate_override_config")
        override_digest = prepared.get("audio_savestate_override_sha256")
        child_savestates = output / f"work-{invocation}" / "savestates"
        override_record = {
            "schema": AUDIO_SAVESTATE_OVERRIDE_SCHEMA,
            "config_relative_path":
                f"work-{invocation}/audio-savestate-override.cfg",
            "config_sha256": override_digest,
            "savestate_directory_relative_path":
                f"work-{invocation}/savestates",
        }
        if (not isinstance(override_path, Path) or
                override_path.resolve(strict=False) !=
                    (output / override_record["config_relative_path"]).resolve(strict=False) or
                not isinstance(override_digest, str) or
                prepared.get("savestates") != child_savestates or
                not audio_savestate_override_valid(output, invocation,
                                                   override_record)):
            raise QualificationError(
                "preflight", "audio-route-savestate-override-invalid")
        attempt["audio_savestate_override"] = override_record
        attempt["task01_route_reference"] = task01_audio_route_reference(
            task01_binding)
        reused = materialize_task01_reused_captures(
            task01_binding, captures)
        attempt["captures"] = [item for item in reused if item.get("stage") !=
                                "active-match-after-exchange"]
        reused_task01_after_capture = next(
            (item for item in reused if item.get("stage") ==
             "active-match-after-exchange" and item.get("token") == "active_match"),
            None)
        if reused_task01_after_capture is None:
            raise QualificationError("receipt", "task01-post-exchange-evidence-unavailable")
    selector_replay_path = None
    if uses_bsv_inputs:
        selector_parent_receipt = selector_parent_binding["receipt"]
        selector_parent_inputs = selector_parent_receipt.get("selector_inputs")
        selector_replay_end_frame = route_selector_replay_end_frame(
            selector_parent_inputs, selector_parent_receipt.get("captures"))
        selector_capture_frames = route_selector_parent_capture_frames(
            selector_parent_receipt.get("captures"))
        selector_capture_frames.append(selector_replay_end_frame)
        selector_replay = prepare_selector_route_replay(
            smoke, selector_parent_inputs, selector_capture_frames,
            selector_replay_end_frame, prepared)
        selector_replay_path = work / "selector-prefix.bsv"
        attempt["input_replay_transport"] = selector_replay
    deadline = 0.0
    command = frontend_route_command(
        prepared, output, audio_variant=audio_variant,
        selector_replay_path=selector_replay_path,
        audio_savestate_override=attempt.get("audio_savestate_override"))
    audio_recording_path = (captures / "frontend-audio-callback.wav"
                            if audio_variant is not None else None)
    if audio_recording_path is not None:
        if audio_recording_path.exists() or audio_recording_path.is_symlink():
            raise QualificationError("preflight", "matched-route-audio-recording-not-fresh")
        command.extend(("--record", str(audio_recording_path)))
    environment_root = prepared.get("environment_root", work)
    frontend_environment = isolated_frontend_environment(environment_root)
    audio_started_ns = None
    startup_selector_inputs = (
        task01_selector_inputs if audio_variant is not None else
        selector_parent_binding["receipt"].get("selector_inputs")
        if selector_parent_replay else None)
    with log.open("wb") as stream, smoke.BoundedFrontendLog(stream) as sink, \
            stdout_reply_log.open("xb", buffering=0) as reply_stream, \
            smoke.BoundedFrontendStdout(reply_stream) as stdout_sink:
        if POSIX_PERMISSION_BITS:
            os.fchmod(reply_stream.fileno(), 0o600)
        collector = smoke.MVSObservationCollector(None, log, invocation)
        collector.log_guard = sink
        collector.stdout_guard = stdout_sink
        configure_startup_input_expectation(
            collector, uses_bsv_inputs=uses_bsv_inputs,
            selector_inputs=startup_selector_inputs)
        keys = None
        try:
            smoke.refuse_stacked_launch()
            if audio_variant is not None:
                audio_started_ns = time.time_ns()
            process = subprocess.Popen(
                command, cwd=ROOT, stdin=subprocess.PIPE,
                # Keep stderr authoritative for observations. Drain stdout
                # separately and retain only bounded stdin command replies.
                stdout=stdout_sink.writer, stderr=sink.writer,
                start_new_session=True, env=frontend_environment)
            process._glueyneo_stdin_commands = True
            process._glueyneo_command_trace = []
            sink.close_writer()
            stdout_sink.close_writer()
            collector.process = process
            deadline = time.monotonic() + MAX_ROUTE_SECONDS
            if smoke.running_retroarch_pids() != {process.pid}:
                raise QualificationError("pre-launch", "owned-frontend-process-set-changed")
            prepared["process_start"] = smoke._read_owned_process_start(process.pid)
            if not prepared["process_start"]:
                raise QualificationError("identity", "owned-frontend-process-start-unavailable")
            if not uses_bsv_inputs:
                try:
                    smoke.preflight_keyboard_posting(process=process)
                    smoke.focus_owned_frontend(process)
                except smoke.SmokeBlocked as error:
                    raise QualificationError(error.stage, "frontend-activation-blocked") from error
            keys = (BSVRouteInputs(smoke, process) if uses_bsv_inputs else
                    smoke.HeldMVSKeys(process))
            with keys:
                selector_route_paused = False
                initial_selector_targets: dict[str, int] = {}

                def route_capture(*args, **kwargs):
                    nonlocal selector_route_paused
                    stage = args[7] if len(args) > 7 else kwargs.get("stage")
                    if audio_variant is not None and stage != "first-match":
                        kwargs["keep_paused_after_capture"] = True
                    capture = take_route_capture(*args, **kwargs)
                    if audio_variant is not None:
                        pause = capture.get("capture_pause")
                        selector_route_paused = (
                            isinstance(pause, dict) and
                            pause.get("status") in {
                                "paused-after-capture-ack",
                                "accepted-active-match"})
                    return capture

                def set_selector_phase(mask: int, phase: str):
                    nonlocal selector_route_paused
                    if (audio_variant is None and not selector_parent_replay and
                            phase == SELECTOR_PHASES[0]):
                        paused_rows = pause_route_at_neutral_boundary(
                            smoke, collector, log, process, deadline,
                            audio_frame_log)
                        selector_route_paused = True
                        pair_targets = paused_selector_pair_event_targets(
                            paused_rows[-1].get("sequence"))
                        if pair_targets is None:
                            raise QualificationError(
                                "schedule", "initial-selector-pause-headroom-unavailable")
                        initial_selector_targets.update(zip(
                            SELECTOR_PHASES[:2], pair_targets))
                        updated = frame_step_selector_mask_at_target(
                            smoke, keys, collector, log, process, pair_targets[0],
                            mask, deadline, attempt["selector_inputs"], phase, 0,
                            pair_targets[1], audio_frame_log)
                        return updated
                    if (audio_variant is None and not selector_parent_replay and
                            phase == SELECTOR_PHASES[1]):
                        target = initial_selector_targets.get(phase)
                        if target is None or not selector_route_paused:
                            raise QualificationError(
                                "schedule", "initial-selector-release-boundary-invalid")
                        updated = frame_step_selector_mask_at_target(
                            smoke, keys, collector, log, process, target, mask,
                            deadline, attempt["selector_inputs"], phase,
                            SELECTOR_MASKS[0], None, audio_frame_log)
                        send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
                        selector_route_paused = False
                        return updated

                    target = task01_selector_frame_targets.get(phase)
                    if target is not None:
                        phase_index = SELECTOR_PHASES.index(phase)
                        expected_preceding_mask = 0
                        if phase_index > 0:
                            previous_phase = SELECTOR_PHASES[phase_index - 1]
                            previous_target = task01_selector_frame_targets[
                                previous_phase]
                            if target == previous_target + 1:
                                expected_preceding_mask = SELECTOR_MASKS[
                                    phase_index - 1]
                        if audio_variant is not None or selector_parent_replay:
                            next_target = (
                                task01_selector_frame_targets.get(
                                    SELECTOR_PHASES[phase_index + 1])
                                if phase_index + 1 < len(SELECTOR_PHASES) else None)
                            updated, _pause_evidence = (
                                pause_then_frame_step_selector_mask_at_target(
                                    smoke, keys, collector, log, process, target,
                                    mask, deadline, attempt["selector_inputs"],
                                    phase, expected_preceding_mask, next_target,
                                    already_paused=selector_route_paused,
                                    audio_frame_log=audio_frame_log))
                            selector_route_paused = True
                            if mask == 0:
                                if not selector_release_keeps_pause(target, next_target):
                                    send_frame_control_command(
                                        smoke, process, "PAUSE_TOGGLE")
                                    selector_route_paused = False
                            return updated
                        wait_for_selector_input_target(
                            smoke, log, process, collector, target, deadline,
                            expected_preceding_mask, audio_frame_log)
                    previous_events = len(attempt["selector_inputs"])
                    updated = set_mask_for_frames(
                        smoke, keys, collector, log, process, mask, 1,
                        deadline, evidence=attempt["selector_inputs"],
                        phase=phase, audio_frame_log=audio_frame_log)
                    if target is not None:
                        if (len(attempt["selector_inputs"]) != previous_events + 1 or
                                attempt["selector_inputs"][-1].get("guest_frame_start") != target):
                            raise QualificationError(
                                "schedule", "task01-selector-input-row-drifted")
                    return updated

                if selector_parent_replay and audio_variant is None:
                    first_selector_target = task01_selector_frame_targets.get(
                        SELECTOR_PHASES[0])
                    ready, rows = pause_bsv_selector_replay_before_startup_input(
                        smoke, keys, collector, log, process,
                        first_selector_target, deadline, audio_frame_log)
                    selector_route_paused = True
                else:
                    ready, rows = wait_for_mvs_startup_ready(
                        smoke, log, process, collector, deadline, audio_frame_log)
                if uses_bsv_inputs or audio_variant is not None:
                    route_state_target = route_frontend_savestate_target(
                        smoke, log, prepared)
                    state_relative = route_state_target.relative_to(
                        Path(prepared["output_root"])).as_posix()
                    if uses_bsv_inputs:
                        attempt["input_replay_transport"][
                            "resolved_savestate_relative_path"] = state_relative
                    if audio_variant is not None:
                        attempt["audio_savestate_runtime_path"] = state_relative
                if audio_variant is not None:
                    first_selector_target = task01_selector_frame_targets.get(
                        SELECTOR_PHASES[0])
                    if first_selector_target is None:
                        raise QualificationError(
                            "schedule", "task01-selector-input-target-invalid")
                    rows = pause_audio_selector_replay_at_startup_ready(
                        smoke, collector, log, process, rows,
                        first_selector_target, deadline, audio_frame_log)
                    selector_route_paused = True
                attempt["startup_ready"] = ready
                attempt["ordered_checkpoints"].append("bios_title_demo_ready")
                rows = set_selector_phase(SELECTOR_MASKS[0], SELECTOR_PHASES[0])
                rows = set_selector_phase(SELECTOR_MASKS[1], SELECTOR_PHASES[1])
                title = ({"token": "title"} if audio_variant is not None else
                         next((item for item in attempt["captures"]
                               if item.get("stage") == "startup-title" and
                               item.get("token") == "title"), None)
                         if selector_parent_replay else None)
                title_target = selector_first_capture_target(
                    "startup-title",
                    attempt["selector_inputs"][1]["guest_frame_end"])
                rows = wait_for_neutral_capture_target(
                    smoke, log, process, collector, title_target, deadline,
                    audio_frame_log)
                while (audio_variant is None and not selector_parent_replay and
                       len(rows) < MAX_GUEST_FRAMES):
                    route_time_remaining(deadline)
                    if smoke.frontend_exited(process):
                        raise QualificationError(
                            "guest", "frontend-exited-before-route-boundary")
                    try:
                        collector.drain()
                    except smoke.SmokeBlocked as error:
                        raise QualificationError(error.stage,
                                                 "frontend-observation-invalid") from error
                    capture = route_capture(
                        smoke, collector, keys, log, captures, process, 0,
                        "startup-title", deadline,
                        observer_holder=observer_holder,
                        tutorial_reference_feature=tutorial_reference_feature,
                        audio_frame_log=audio_frame_log,
                        screenshot_directory=prepared["screenshot_directory"])
                    attempt["captures"].append(capture)
                    if capture["token"] == "title":
                        if not selector_capture_gate_valid(
                                capture, "startup-title",
                                attempt["selector_inputs"][1]["guest_frame_end"]):
                            raise QualificationError(
                                "schedule", "startup-title-capture-offset-invalid")
                        title = capture
                        attempt["ordered_checkpoints"].append("title")
                        break
                    if not selector_capture_retry_allowed(capture.get("token")):
                        raise QualificationError(
                            "selector", "startup-title-known-unexpected-screen")
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) > MAX_GUEST_FRAMES:
                        raise QualificationError("frames", "guest-frame-ceiling-exceeded")
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(route_capture_poll_interval("startup-title"))
                if title is None:
                    raise QualificationError("selector", "title-checkpoint-not-reached")
                if selector_parent_replay:
                    attempt["ordered_checkpoints"].append("title")

                rows = set_selector_phase(SELECTOR_MASKS[2], SELECTOR_PHASES[2])
                rows = set_selector_phase(SELECTOR_MASKS[3], SELECTOR_PHASES[3])
                # The passing route sampled P1's first start, waited exactly
                # 254 guest frames, and only then advanced the fresh tutorial
                # screen. Pause at the preceding neutral row so OCR latency
                # cannot shift this selector input.
                p1_start_guest_frame = attempt["selector_inputs"][2][
                    "guest_frame_start"]
                p1_start_release_guest_frame = attempt["selector_inputs"][3][
                    "guest_frame_start"]
                tutorial_capture_frame = how_to_play_confirm_capture_frame(
                    p1_start_guest_frame)
                if (task01_selector_frame_targets and
                        (task01_selector_frame_targets.get(SELECTOR_PHASES[4]) !=
                            how_to_play_confirm_due_frame(p1_start_guest_frame) or
                         task01_selector_frame_targets.get(SELECTOR_PHASES[5]) !=
                            how_to_play_confirm_due_frame(p1_start_guest_frame) + 1)):
                    raise QualificationError(
                        "schedule", "task01-tutorial-selector-rows-incompatible")
                if audio_variant is None and not selector_parent_replay:
                    try:
                        collector.drain()
                        collector.expect_mask(0)
                        keys.set_mask(0)
                    except smoke.SmokeBlocked as error:
                        raise QualificationError(
                            error.stage, "frontend-observation-invalid") from error
                    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
                    try:
                        pause_video_sequence = smoke._wait_for_paused_mvs_frontend(
                            collector, process, deadline)
                        collector.drain()
                    except smoke.SmokeBlocked as error:
                        raise QualificationError(
                            error.stage, "frontend-pause-not-confirmed") from error
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if (not rows or rows[-1].get("sampled_mask") != 0 or
                            type(rows[-1].get("sequence")) is not int or
                            rows[-1]["sequence"] > tutorial_capture_frame or
                            latest_successful_video_sequence(collector) !=
                                pause_video_sequence):
                        raise QualificationError(
                            "schedule", "tutorial-confirm-pause-boundary-invalid")
                    pause_guest_frame = rows[-1]["sequence"]
                    neutral_steps = how_to_play_neutral_step_count(
                        p1_start_guest_frame, pause_guest_frame)
                    for _ in range(neutral_steps):
                        rows = frame_step_mask_for_one_guest_frame(
                            smoke, keys, collector, log, process, 0, deadline,
                            audio_frame_log)
                    if (not rows or rows[-1].get("sequence") != tutorial_capture_frame or
                            rows[-1].get("sampled_mask") != 0):
                        raise QualificationError(
                            "schedule", "tutorial-confirm-capture-frame-invalid")
                    capture_video_sequence = paused_capture_video_sequence(
                        collector, pause_video_sequence)
                    tutorial = take_capture(
                        smoke, collector, keys, captures, 0, "how-to-play", deadline,
                        paused_frame_video_sequence=capture_video_sequence,
                        paused_frame_guest_sequence=tutorial_capture_frame,
                        audio_frame_log=audio_frame_log,
                        observer_holder=observer_holder,
                        tutorial_reference_feature=tutorial_reference_feature,
                        screenshot_directory=prepared["screenshot_directory"],
                        paused_frame_exact_frame=
                            "paused-before-first-how-to-play-confirm")
                    attempt["captures"].append(tutorial)
                else:
                    tutorial = next((item for item in attempt["captures"]
                                     if item.get("stage") == "how-to-play" and
                                     item.get("token") == "how_to_play"), None)
                    if tutorial is None:
                        raise QualificationError(
                            "receipt", "task01-tutorial-evidence-unavailable")
                    # Task-01 already proves this tutorial image and its exact
                    # relation to P1 Start. Keep the long neutral delay running
                    # normally, then the row-target helper pauses at its bounded
                    # lead and steps only the final neutral rows.
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    pause_guest_frame = tutorial_capture_frame
                if tutorial["token"] != "how_to_play":
                    raise QualificationError(
                        "selector", "tutorial-confirm-capture-not-ready")
                attempt["ordered_checkpoints"].append("how_to_play_interstitial")

                if not use_bound_selector_timeline:
                    press_before = rows
                    rows = frame_step_mask_for_one_guest_frame(
                        smoke, keys, collector, log, process, SELECTOR_MASKS[4], deadline,
                        audio_frame_log)
                    attempt["selector_inputs"].append(selector_input_evidence(
                        SELECTOR_PHASES[4], SELECTOR_MASKS[4], press_before, rows))
                    release_before = rows
                    rows = frame_step_mask_for_one_guest_frame(
                        smoke, keys, collector, log, process, SELECTOR_MASKS[5], deadline,
                        audio_frame_log)
                    attempt["selector_inputs"].append(selector_input_evidence(
                        SELECTOR_PHASES[5], SELECTOR_MASKS[5], release_before, rows))
                    send_frame_control_command(smoke, process, "PAUSE_TOGGLE")
                    resumed_rows = wait_rows(
                        smoke, log, process, collector, len(rows) + 1,
                        deadline, audio_frame_log)
                    resumed = resumed_rows[len(rows):]
                    if (not resumed or resumed[0].get("sequence") !=
                            how_to_play_confirm_due_frame(p1_start_guest_frame) + 2 or
                            any(row.get("sampled_mask") != 0 for row in resumed)):
                        raise QualificationError(
                            "schedule", "tutorial-confirm-resume-ack-invalid")
                else:
                    rows = set_selector_phase(SELECTOR_MASKS[4], SELECTOR_PHASES[4])
                    rows = set_selector_phase(SELECTOR_MASKS[5], SELECTOR_PHASES[5])
                    resumed_rows = wait_rows(
                        smoke, log, process, collector,
                        how_to_play_confirm_due_frame(p1_start_guest_frame) + 2,
                        deadline, audio_frame_log)
                    resumed = resumed_rows[len(rows):]
                    if (not resumed or resumed[0].get("sequence") !=
                            how_to_play_confirm_due_frame(p1_start_guest_frame) + 2 or
                            any(row.get("sampled_mask") != 0 for row in resumed)):
                        raise QualificationError(
                            "schedule", "tutorial-confirm-resume-ack-invalid")
                attempt["tutorial_confirm_gate"] = tutorial_confirm_gate_evidence(
                    p1_start_guest_frame, p1_start_release_guest_frame,
                    tutorial, pause_guest_frame,
                    resumed[0]["sequence"])
                rows = resumed_rows

                character_select_target = selector_first_capture_target(
                    "character-selection",
                    attempt["selector_inputs"][5]["guest_frame_end"])
                rows = wait_for_neutral_capture_target(
                    smoke, log, process, collector, character_select_target,
                    deadline, audio_frame_log)

                selection = ({"token": "character_select"}
                             if audio_variant is not None else
                             next((item for item in attempt["captures"]
                                   if item.get("stage") == "character-selection" and
                                   item.get("token") == "character_select"), None)
                             if selector_parent_replay else None)
                while (audio_variant is None and not selector_parent_replay and
                       len(rows) < MAX_GUEST_FRAMES):
                    route_time_remaining(deadline)
                    capture = route_capture(
                        smoke, collector, keys, log, captures, process, 0,
                        "character-selection", deadline,
                        observer_holder=observer_holder,
                        tutorial_reference_feature=tutorial_reference_feature,
                        audio_frame_log=audio_frame_log,
                        screenshot_directory=prepared["screenshot_directory"])
                    attempt["captures"].append(capture)
                    if capture["token"] == "character_select":
                        if not selector_capture_gate_valid(
                                capture, "character-selection",
                                attempt["selector_inputs"][5]["guest_frame_end"]):
                            raise QualificationError(
                                "schedule", "character-selection-capture-offset-invalid")
                        selection = capture
                        attempt["ordered_checkpoints"].append("character_select")
                        break
                    if not selector_capture_retry_allowed(capture.get("token")):
                        raise QualificationError(
                            "selector", "character-selection-known-unexpected-screen")
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(route_capture_poll_interval("character-selection"))
                if selection is None:
                    raise QualificationError("selector", "character-selection-checkpoint-not-reached")
                if selector_parent_replay:
                    attempt["ordered_checkpoints"].append("character_select")

                # Join P2 at the live selector. Coin2 and P2 Start are sampled
                # separately, with a fresh two-player capture before either
                # fighter is confirmed.
                rows = set_selector_phase(SELECTOR_MASKS[6], SELECTOR_PHASES[6])
                rows = set_selector_phase(SELECTOR_MASKS[7], SELECTOR_PHASES[7])
                rows = set_selector_phase(SELECTOR_MASKS[8], SELECTOR_PHASES[8])
                rows = set_selector_phase(SELECTOR_MASKS[9], SELECTOR_PHASES[9])
                two_player_select_target = selector_first_capture_target(
                    "two-player-character-selection",
                    attempt["selector_inputs"][9]["guest_frame_end"])
                rows = wait_for_neutral_capture_target(
                    smoke, log, process, collector, two_player_select_target,
                    deadline, audio_frame_log)
                two_player_selection = next((item for item in attempt["captures"]
                                             if item.get("stage") ==
                                             "two-player-character-selection" and
                                             item.get("token") ==
                                             "two_player_character_select"), None) \
                    if audio_variant is not None or selector_parent_replay else None
                while (audio_variant is None and not selector_parent_replay and
                       len(rows) < MAX_GUEST_FRAMES):
                    route_time_remaining(deadline)
                    capture = route_capture(
                        smoke, collector, keys, log, captures, process, 0,
                        "two-player-character-selection", deadline,
                        observer_holder=observer_holder,
                        tutorial_reference_feature=tutorial_reference_feature,
                        audio_frame_log=audio_frame_log,
                        screenshot_directory=prepared["screenshot_directory"])
                    attempt["captures"].append(capture)
                    if not selector_capture_gate_valid(
                            capture, "two-player-character-selection",
                            attempt["selector_inputs"][9]["guest_frame_end"]):
                        raise QualificationError(
                            "schedule", "two-player-selection-capture-offset-invalid")
                    if selector_discovery:
                        attempt["ordered_checkpoints"].append(
                            "two_player_selector_capture")
                        attempt["guest_frames"] = len(
                            read_route_rows(smoke, log, audio_frame_log))
                        if not 1 <= attempt["guest_frames"] <= MAX_GUEST_FRAMES:
                            raise QualificationError(
                                "frames", "guest-frame-ceiling-exceeded")
                        attempt["discovery"] = {
                            "status": "awaiting-private-cursor-review",
                            "selector_capture_sha256": capture["sha256"],
                            "selector_token": capture["token"],
                            "selector_inputs": attempt["selector_inputs"],
                        }
                        attempt["identity"]["observed_core_sha256"] = prepared["core_sha256"]
                        attempt["collector_identity"] = invocation
                        attempt["frontend_identity"] = {
                            "bundle_identifier": prepared["frontend_identity"].get("bundle_id"),
                            "version": prepared["frontend_identity"].get("retroarch_version"),
                            "executable_sha256": prepared["frontend_identity"].get(
                                "retroarch_executable_sha256"),
                        }
                        try:
                            collector.drain()
                            keys.set_mask(0)
                            keys.post_key(53, True)
                            try:
                                time.sleep(0.05)
                            finally:
                                keys.post_key(53, False)
                            exit_code = smoke.reap_frontend(process, 8.0)
                        except smoke.SmokeBlocked as error:
                            raise QualificationError(
                                error.stage, "owned-frontend-unload-failed") from error
                        if exit_code != 0:
                            raise QualificationError(
                                "unload", "owned-frontend-exit-failed")
                        sink.check()
                        attempt.update(status="discovered", frontend_exit_code=exit_code,
                                       process_start=prepared["process_start"],
                                       elapsed_seconds=time.monotonic() -
                                       (deadline - MAX_ROUTE_SECONDS))
                        raise SelectorDiscoveryComplete()
                    if capture["token"] == "two_player_character_select":
                        two_player_selection = capture
                        attempt["ordered_checkpoints"].append(
                            "two_player_character_select")
                        attempt["selection_target"] = {
                            "player1": "Kaede", "player2": "Moriya",
                            "evidence": "fresh-two-player-selection-before-confirmation",
                            "capture_sha256": capture["sha256"],
                        }
                        break
                    if not selector_capture_retry_allowed(capture.get("token")):
                        raise QualificationError(
                            "selector", "two-player-selection-known-unexpected-screen")
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(route_capture_poll_interval(
                        "two-player-character-selection"))
                if two_player_selection is None:
                    raise QualificationError(
                        "selector", "two-player-selection-checkpoint-not-reached")
                if selector_parent_replay:
                    attempt["ordered_checkpoints"].append(
                        "two_player_character_select")
                    attempt["selection_target"] = {
                        "player1": "Kaede", "player2": "Moriya",
                        "evidence": "fresh-two-player-selection-before-confirmation",
                        "capture_sha256": two_player_selection["sha256"],
                    }

                # Confirm P2's default Moriya first, release the shared
                # RetroPad A line, and capture the still-waiting P1 selector.
                rows = set_selector_phase(SELECTOR_MASKS[10], SELECTOR_PHASES[10])
                rows = set_selector_phase(SELECTOR_MASKS[11], SELECTOR_PHASES[11])
                p2_confirmed = next((item for item in attempt["captures"]
                                     if item.get("stage") ==
                                     "p2-confirmed-character-selection" and
                                     item.get("token") ==
                                     "two_player_character_select"), None) \
                    if audio_variant is not None or selector_parent_replay else None
                while (audio_variant is None and not selector_parent_replay and
                       len(rows) < MAX_GUEST_FRAMES):
                    route_time_remaining(deadline)
                    capture = route_capture(
                        smoke, collector, keys, log, captures, process, 0,
                        "p2-confirmed-character-selection", deadline,
                        observer_holder=observer_holder,
                        tutorial_reference_feature=tutorial_reference_feature,
                        audio_frame_log=audio_frame_log,
                        screenshot_directory=prepared["screenshot_directory"])
                    attempt["captures"].append(capture)
                    record_ability_prompt_checkpoint(attempt, capture)
                    if capture["token"] == "two_player_character_select":
                        p2_confirmed = capture
                        attempt["ordered_checkpoints"].append("p2_moriya_confirmed")
                        break
                    if not selector_capture_retry_allowed(capture.get("token")):
                        raise QualificationError(
                            "selector", "p2-confirmation-known-unexpected-screen")
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(route_capture_poll_interval(
                        "p2-confirmed-character-selection"))
                if p2_confirmed is None:
                    raise QualificationError(
                        "selector", "p2-confirmation-checkpoint-not-reached")
                if selector_parent_replay:
                    attempt["ordered_checkpoints"].append("p2_moriya_confirmed")

                p2_binding = p2_confirmed.get("binding")
                p2_confirm_guest_sequence = (
                    p2_binding.get("guest_frame_sequence")
                    if isinstance(p2_binding, dict) else None)
                if reused_p2_confirmation_requires_alignment(
                        audio_variant, selector_parent_replay):
                    rows = align_reused_p2_confirmation_row(
                        smoke, keys, collector, log, process,
                        p2_confirm_guest_sequence, selector_route_paused,
                        deadline, audio_frame_log)
                if audio_variant is not None:
                    audio_plan = task01_audio_parent_baseline_plan(
                        task01_binding, attempt["captures"],
                        p2_confirm_guest_sequence, len(rows))
                    if audio_plan is None:
                        raise QualificationError(
                            "frames", "task01-parent-baseline-audio-budget-refused")
                    attempt["first_match_capture_schedule"] = {
                        "policy": TASK01_PARENT_BASELINE_READINESS_POLICY,
                        "p2_confirmation_guest_sequence": p2_confirm_guest_sequence,
                        "first_capture_target_guest_sequence":
                            audio_plan["parent_baseline_guest_sequence"],
                        "fallback_neutral_guest_rows": 0,
                        "max_capture_attempts": 0,
                        "audio_window_frames": AUDIO_WINDOW_FRAMES,
                        "first_required_guest_rows": audio_plan["required_guest_rows"],
                        "required_guest_rows": audio_plan["required_guest_rows"],
                        "frontend_budget": audio_plan["frontend_budget"],
                        "capture_attempts": [],
                        "runtime_frontend_budget_checks": [],
                    }
                else:
                    rows, first_match_plan = first_match_capture_plan_from_rows(
                        smoke, log, audio_frame_log, p2_confirm_guest_sequence,
                        audio_window=False)
                    if first_match_plan is None:
                        raise QualificationError(
                            "frames", "first-match-capture-budget-refused")
                    frontend_budget = first_match_frontend_budgets(
                        first_match_plan, attempt["captures"], audio_window=False)
                    if (frontend_budget is None or
                            not frontend_budget["first_capture"].get("fits")):
                        raise QualificationError(
                            "frames", "first-match-frontend-budget-refused")
                    attempt["first_match_capture_schedule"] = {
                        "policy": FIRST_MATCH_CAPTURE_POLICY,
                        "p2_confirmation_guest_sequence": p2_confirm_guest_sequence,
                        "first_capture_target_guest_sequence":
                            first_match_plan["first_capture_target_guest_sequence"],
                        "fallback_neutral_guest_rows":
                            FIRST_MATCH_FALLBACK_NEUTRAL_GUEST_ROWS,
                        "max_capture_attempts": MAX_FIRST_MATCH_CAPTURE_ATTEMPTS,
                        "audio_window_frames": len(ROUTE_MASKS),
                        "first_required_guest_rows":
                            first_match_plan["first_required_guest_rows"],
                        "required_guest_rows": first_match_plan["required_guest_rows"],
                        "frontend_budget": frontend_budget,
                        "capture_attempts": [],
                        "runtime_frontend_budget_checks": [],
                    }

                # The baseline receipt proves the P2 selection state; the audio
                # child replays its bound P1 confirmation rows without a new
                # selector screenshot.
                rows = set_selector_phase(SELECTOR_MASKS[12], SELECTOR_PHASES[12])
                rows = set_selector_phase(SELECTOR_MASKS[13], SELECTOR_PHASES[13])
                attempt["ordered_checkpoints"].append("p1_kaede_confirmed")
                active_observer = observer_holder[0]
                if (active_observer is None and
                        current_active_hud_observer_required(
                            audio_variant, selector_parent_replay)):
                    active_observer = ActiveHUDObserver(deadline)
                    observer_holder[0] = active_observer
                if active_observer is None:
                    raise QualificationError(
                        "observations", "active-hud-observer-required")
                active = None
                first_capture_guest_sequence = None
                if audio_variant is not None:
                    parent_baseline = next((item for item in attempt["captures"]
                                            if item.get("stage") == "first-match" and
                                            item.get("token") == "active_match" and
                                            isinstance(item.get(
                                                "task01_reused_capture"), dict)), None)
                    audio_plan = task01_audio_parent_baseline_plan(
                        task01_binding, attempt["captures"],
                        p2_confirm_guest_sequence, len(rows))
                    if (parent_baseline is None or audio_plan is None or
                            selector_route_paused):
                        raise QualificationError(
                            "schedule", "task01-parent-baseline-alignment-invalid")
                    rows, alignment_evidence = align_audio_reused_parent_baseline(
                        smoke, keys, collector, log, process,
                        p2_confirm_guest_sequence,
                        audio_plan["parent_baseline_guest_sequence"],
                        selector_route_paused, deadline, audio_frame_log)
                    attempt["task01_baseline_alignment"] = alignment_evidence
                    active = parent_baseline
                    attempt["ordered_checkpoints"].append("first_match_moriya")
                    capture_attempt_limit = 0
                else:
                    capture_attempt_limit = MAX_FIRST_MATCH_CAPTURE_ATTEMPTS
                for capture_attempt_index in range(capture_attempt_limit):
                    route_time_remaining(deadline)
                    if capture_attempt_index == 0:
                        target_guest_sequence = first_match_plan[
                            "first_capture_target_guest_sequence"]
                    else:
                        target_guest_sequence = first_match_fallback_target_guest_sequence(
                            first_capture_guest_sequence, len(rows),
                            audio_window=audio_variant is not None,
                            capture_attempts=capture_attempt_index,
                            active_match_accepted=active is not None)
                        if target_guest_sequence is None:
                            break
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) > (target_guest_sequence +
                                    MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1):
                        raise QualificationError(
                            "schedule", "first-match-capture-target-missed")
                    previous_rows = len(rows)
                    if len(rows) < target_guest_sequence:
                        rows = wait_rows(
                            smoke, log, process, collector, target_guest_sequence,
                            deadline, audio_frame_log)
                    if (any(row.get("sampled_mask") != 0
                            for row in rows[previous_rows:]) or
                            len(rows) < target_guest_sequence or
                            len(rows) > target_guest_sequence +
                                MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1):
                        raise QualificationError(
                            "schedule", "first-match-neutral-target-invalid")
                    capture = route_capture(
                        smoke, collector, keys, log, captures, process, 0,
                        "first-match", deadline,
                        active_observer=active_observer,
                        audio_frame_log=audio_frame_log,
                        screenshot_directory=prepared["screenshot_directory"])
                    attempt["captures"].append(capture)
                    record_ability_prompt_checkpoint(attempt, capture)
                    binding = capture.get("binding")
                    capture_guest_sequence = (
                        binding.get("guest_frame_sequence")
                        if isinstance(binding, dict) else None)
                    if (type(capture_guest_sequence) is not int or
                            capture_guest_sequence < target_guest_sequence or
                            capture_guest_sequence > target_guest_sequence +
                                MAX_FIRST_MATCH_CAPTURE_BOUNDARY_DRIFT_ROWS):
                        raise QualificationError(
                            "schedule", "first-match-capture-boundary-invalid")
                    attempt["first_match_capture_schedule"][
                        "capture_attempts"].append({
                            "guest_sequence": capture_guest_sequence,
                            "token": capture["token"],
                        })
                    if capture_attempt_index == 0:
                        first_capture_guest_sequence = capture_guest_sequence
                    if (capture["token"] == "active_match" and
                            active_match_capture_evidence_valid(capture)):
                        runtime_budget = first_match_window_frontend_budget(
                            capture_guest_sequence, attempt["captures"],
                            audio_window=audio_variant is not None)
                        runtime_check = {
                            "after_capture_guest_sequence": capture_guest_sequence,
                            "purpose": "window-and-final-capture",
                            "budget": runtime_budget,
                        }
                        attempt["first_match_capture_schedule"][
                            "runtime_frontend_budget_checks"].append(runtime_check)
                        if (runtime_budget is None or
                                not runtime_budget.get("fits")):
                            raise QualificationError(
                                "frames", "active-window-frontend-budget-refused")
                        active = capture
                        attempt["ordered_checkpoints"].append("first_match_moriya")
                        break
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if capture_attempt_index + 1 >= MAX_FIRST_MATCH_CAPTURE_ATTEMPTS:
                        break
                    fallback_target = first_match_fallback_target_guest_sequence(
                        first_capture_guest_sequence, len(rows),
                        audio_window=audio_variant is not None,
                        capture_attempts=capture_attempt_index + 1)
                    if fallback_target is None:
                        break
                    runtime_budget = first_match_fallback_frontend_budget(
                        first_capture_guest_sequence, attempt["captures"],
                        audio_window=audio_variant is not None)
                    runtime_check = {
                        "after_capture_guest_sequence": first_capture_guest_sequence,
                        "purpose": "fallback-window-and-final-capture",
                        "budget": runtime_budget,
                    }
                    attempt["first_match_capture_schedule"][
                        "runtime_frontend_budget_checks"].append(runtime_check)
                    if runtime_budget is None or not runtime_budget.get("fits"):
                        raise QualificationError(
                            "frames", "first-match-fallback-frontend-budget-refused")
                    previous_rows = len(rows)
                    rows = wait_rows(
                        smoke, log, process, collector, fallback_target,
                        deadline, audio_frame_log)
                    if (len(rows) < fallback_target or
                            len(rows) > fallback_target +
                                MAX_SELECTOR_NEUTRAL_LAG_FRAMES + 1 or
                            any(row.get("sampled_mask") != 0
                                for row in rows[previous_rows:])):
                        raise QualificationError(
                            "schedule", "first-match-fallback-neutral-ack-invalid")
                if active is None:
                    raise QualificationError("selector", "fixed-kaede-moriya-match-not-reached")

                # The active-match checkpoint is itself the no-input baseline.
                # Reusing it avoids spending guest frames on a duplicate capture.
                baseline = capture_with_private_path(active, captures.parent)
                ready_capture, readiness = wait_for_active_round_readiness(
                    smoke, keys, collector, log, captures, process, deadline,
                    audio_frame_log, active, active_observer, route_capture,
                    prepared["screenshot_directory"], attempt,
                    audio_window=audio_variant is not None)
                if audio_variant is not None:
                    attempt["first_match_capture_schedule"][
                        "runtime_frontend_budget_checks"] = [{
                            "after_capture_guest_sequence": readiness[
                                "ready_guest_frame_sequence"],
                            "purpose": "task01-readiness-and-audio-window",
                            "budget": readiness["budget_after_poll"],
                        }]
                active_masks = (audio_active_input_masks(audio_variant)[:len(ROUTE_MASKS)]
                                if audio_variant is not None else ROUTE_MASKS)
                initial_pause_evidence = ready_capture.get("classification_pause")
                if audio_variant is not None:
                    alignment, initial_pause_evidence = align_audio_active_start(
                        smoke, keys, collector, log, process, deadline,
                        audio_frame_log, ready_capture, task01_start_guest_frame)
                    attempt["active_start_alignment"] = alignment
                if uses_bsv_inputs:
                    rows_before_active_replay = read_route_rows(
                        smoke, log, audio_frame_log)
                    if not rows_before_active_replay:
                        raise QualificationError(
                            "schedule", "active-route-replay-start-row-unavailable")
                    active_start_frame = int(
                        rows_before_active_replay[-1]["sequence"]) + 1
                    full_active_replay_masks = (
                        audio_active_input_masks(audio_variant)
                        if audio_variant is not None else ROUTE_MASKS)
                    active_replay_identity, active_replay_reply_log_offset = start_active_route_replay(
                        smoke, process, log, prepared, full_active_replay_masks,
                        active_start_frame,
                        selector_replay_end_frame=int(
                            attempt["input_replay_transport"][
                                "selector_replay_end_guest_frame"]),
                        variant=audio_variant, deadline=deadline,
                        audio_frame_log=audio_frame_log)
                    attempt["input_replay_transport"].update(
                        active_replay_identity)
                matched_rows, active_origin, paused_guest_frame, paused_video_sequence = (
                    run_frame_stepped_active_schedule(
                        smoke, keys, collector, log, process, deadline,
                        audio_frame_log, masks=active_masks,
                        initial_pause_evidence=initial_pause_evidence))
                attempt["active_input_rows"] = [
                    int(row["sampled_mask"])
                    for row in matched_rows[active_origin:active_origin + len(active_masks)]]
                attempt["active_input_start_frame"] = int(
                    matched_rows[active_origin]["sequence"])
                readiness["active_input_start_frame"] = int(
                    attempt["active_input_start_frame"])
                if (audio_variant is not None and
                        attempt["active_input_start_frame"] != task01_start_guest_frame):
                    raise QualificationError(
                        "schedule", "task01-active-input-start-frame-drifted")
                attempt["active_input_frames"] = [
                    int(row["sequence"])
                    for row in matched_rows[active_origin:active_origin + len(active_masks)]]
                attempt["active_input_events"] = active_input_event_evidence(
                    attempt["active_input_start_frame"], masks=active_masks,
                    audio_variant=audio_variant)
                if uses_bsv_inputs:
                    try:
                        active_replay_reply = smoke.wait_for_frontend_stdin_reply(
                            stdout_reply_log, command="PLAY_REPLAY_SLOT 0",
                            previous_size=active_replay_reply_log_offset,
                            process=process,
                            deadline=min(deadline, time.monotonic() + 3.0))
                    except smoke.SmokeBlocked as error:
                        raise QualificationError(
                            error.stage, "active-route-replay-command-reply-failed") from error
                    attempt["input_replay_transport"]["active_replay_reply"] = (
                        active_replay_reply)
                    attempt["input_replay_transport"][
                        "active_replay_reply_log_sha256"] = sha256_file(
                            stdout_reply_log,
                            smoke.FRONTEND_STDOUT_REPLY_LIMIT)[0]
                if attempt["active_input_rows"] != list(active_masks):
                    raise QualificationError("schedule", "fixed-active-sequence-did-not-match")
                capture_guest_frame = int(
                    matched_rows[active_origin + len(active_masks) - 1]["sequence"])
                if audio_variant is None:
                    after = take_capture(
                        smoke, collector, keys, captures, 0,
                        "active-match-after-exchange", deadline,
                        active_observer=active_observer,
                        screenshot_directory=prepared["screenshot_directory"],
                        paused_frame_video_sequence=paused_video_sequence,
                        paused_frame_guest_sequence=capture_guest_frame,
                        audio_frame_log=audio_frame_log)
                else:
                    after = reused_task01_after_capture
                attempt["active_input_control"] = active_input_control_evidence(
                    pause_guest_frame=paused_guest_frame,
                    pause_video_sequence=paused_video_sequence,
                    frame_count=len(active_masks),
                    capture_guest_frame=capture_guest_frame,
                    after_capture=after,
                    audio_variant=audio_variant)
                attempt["captures"].append(after)
                if audio_variant is None:
                    after_view = capture_with_private_path(after, captures.parent)
                    attempt["visible_effect"] = visual_effect(
                        baseline, after_view, smoke)
                else:
                    attempt["visible_effect"] = task01_binding["_task01_receipt"][
                        "visible_effect"]
                if audio_variant is not None:
                    for _ in range(AUDIO_WINDOW_FRAMES - len(ROUTE_MASKS)):
                        matched_rows = frame_step_mask_for_one_guest_frame(
                            smoke, keys, collector, log, process, 0, deadline,
                            audio_frame_log)
                    route_rows = read_route_rows(smoke, log, audio_frame_log)
                    final_audio_frame = (attempt["active_input_start_frame"] +
                                         AUDIO_WINDOW_FRAMES - 1)
                    attempt["audio_recording_finalization"] = (
                        finalize_paused_audio_recording(
                            smoke, keys, collector, log, process, audio_frame_log,
                            final_audio_frame, deadline))
                    route_time_remaining(deadline)
                    attempt["audio_window"], attempt["audio_recording"] = (
                        capture_audio_window(
                            smoke, captures, prepared["audio_restart_dir"],
                            output, prepared["audio_output_root"], work, audio_started_ns,
                            route_rows, attempt["active_input_start_frame"]))
                    route_time_remaining(deadline)
                attempt["guest_frames"] = len(read_route_rows(smoke, log, audio_frame_log))
                if not 1 <= attempt["guest_frames"] <= MAX_GUEST_FRAMES:
                    raise QualificationError("frames", "guest-frame-ceiling-exceeded")
                attempt["ordered_checkpoints"].append("movement_attack_release")
                if audio_variant is None:
                    attempt["stage_evidence"] = {
                        "selection_policy": "two-player-ordinary-default",
                        "active_match_frame_sha256": active.get("sha256"),
                        "recognized_hud_text": active.get("recognized_text", ""),
                        "active_match_evidence": active.get("active_match_evidence"),
                    }
                else:
                    task01_receipt = task01_binding["_task01_receipt"]
                    attempt["selection_target"] = task01_receipt["selection_target"]
                    attempt["ordered_checkpoints"] = task01_receipt[
                        "ordered_checkpoints"]
                    attempt["stage_evidence"] = {
                        "selection_policy": "two-player-ordinary-default",
                        "active_match_frame_sha256": active.get("sha256"),
                        "recognized_hud_text": active.get("recognized_text", ""),
                        "active_match_evidence": active.get("active_match_evidence"),
                    }
                attempt["frontend_identity"] = {
                    "bundle_identifier": prepared["frontend_identity"].get("bundle_id"),
                    "version": prepared["frontend_identity"].get("retroarch_version"),
                    "executable_sha256": prepared["frontend_identity"].get(
                        "retroarch_executable_sha256"),
                }
                attempt["identity"]["observed_core_sha256"] = prepared["core_sha256"]
                attempt["collector_identity"] = invocation
                try:
                    if audio_variant is not None and smoke.frontend_exited(process):
                        exit_code = frontend_return_code(process)
                    else:
                        collector.drain()
                        if uses_bsv_inputs:
                            process._glueyneo_cleanup_command_allowed = True
                            smoke.send_frontend_stdin_command(process, "QUIT")
                        else:
                            keys.set_mask(0)
                            keys.post_key(53, True)
                            try:
                                time.sleep(0.05)
                            finally:
                                keys.post_key(53, False)
                        exit_code = smoke.reap_frontend(process, 8.0)
                except smoke.SmokeBlocked as error:
                    raise QualificationError(error.stage, "owned-frontend-unload-failed") from error
                if exit_code != 0:
                    raise QualificationError("unload", "owned-frontend-exit-failed")
                sink.check()
                stdout_sink.check()
                if (sha256_file(prepared["game"], 96 * 1024 * 1024)[0] != prepared["game_sha256"] or
                        sha256_file(prepared["bios"], 96 * 1024 * 1024)[0] != prepared["bios_sha256"] or
                        sha256_file(prepared["core"], 128 * 1024 * 1024)[0] != prepared["core_sha256"] or
                        sha256_file(prepared["info"], 16 * 1024)[0] != prepared["info_sha256"] or
                        sha256_file(prepared["config"], 64 * 1024)[0] != prepared["config_sha256"] or
                        sha256_file(Path(manifest["resolved_visual_reference"]),
                                    MAX_CAPTURE_BYTES)[0] !=
                            prepared["visual_reference_sha256"]):
                    raise QualificationError("identity", "route-input-identity-changed")
                if (audio_variant is not None and
                        not audio_savestate_override_valid(
                            output, invocation,
                            attempt.get("audio_savestate_override"))):
                    raise QualificationError(
                        "identity", "audio-route-savestate-override-changed")
                attempt.update(status="pass", frontend_exit_code=exit_code,
                               process_start=prepared["process_start"],
                               elapsed_seconds=time.monotonic() - (deadline - MAX_ROUTE_SECONDS))
        except SelectorDiscoveryComplete:
            pass
        except QualificationError as error:
            if process is not None:
                if smoke.frontend_exited(process):
                    exit_code = frontend_return_code(process)
                else:
                    if keys is not None:
                        try:
                            keys.release_all()
                        except Exception:
                            pass
                    try:
                        smoke.kill_launched_group(process)
                        exit_code = smoke.reap_frontend(process, 3.0)
                    except Exception:
                        exit_code = None
            failure = {"stage": error.stage, "reason": error.reason,
                       "frontend_exit_code": exit_code}
            diagnostic = getattr(error, "diagnostic", None)
            if isinstance(diagnostic, dict):
                failure["diagnostic"] = diagnostic
            attempt.update(status=("blocked_or_unknown" if error.stage in
                                  {"preflight", "pre-launch", "launch", "input", "interrupted"}
                                  else "fail"),
                           failure=failure)
        except smoke.SmokeBlocked as error:
            if process is not None:
                if smoke.frontend_exited(process):
                    exit_code = frontend_return_code(process)
                else:
                    if keys is not None:
                        try:
                            keys.release_all()
                        except Exception:
                            pass
                    try:
                        smoke.kill_launched_group(process)
                        exit_code = smoke.reap_frontend(process, 3.0)
                    except Exception:
                        exit_code = None
            failure = {"stage": error.stage,
                       "reason": "frontend-route-observation-blocked",
                       "frontend_exit_code": exit_code}
            diagnostic = getattr(error, "diagnostic", None)
            if isinstance(diagnostic, dict):
                failure["diagnostic"] = diagnostic
            attempt.update(status=("blocked_or_unknown" if error.stage in
                                  {"preflight", "pre-launch", "launch", "input", "interrupted"}
                                  else "fail"),
                           failure=failure)
        except Exception as error:
            if process is not None:
                if smoke.frontend_exited(process):
                    exit_code = frontend_return_code(process)
                else:
                    try:
                        smoke.kill_launched_group(process)
                        exit_code = smoke.reap_frontend(process, 3.0)
                    except Exception:
                        exit_code = None
            failure = {
                "stage": "internal", "reason": "route-execution-error-" + type(error).__name__,
                "frontend_exit_code": exit_code}
            traceback_diagnostic = retain_route_internal_traceback(
                work, output, error)
            if traceback_diagnostic is not None:
                failure["diagnostic"] = traceback_diagnostic
            attempt.update(status="fail", failure=failure)
        finally:
            observer_to_close = active_observer or observer_holder[0]
            if observer_to_close is not None:
                observer_to_close.close()
            if process is not None:
                stream = getattr(process, "stdin", None)
                if stream is not None and not getattr(stream, "closed", False):
                    try:
                        stream.close()
                    except OSError:
                        pass
        if attempt.get("status") == "running":
            attempt.update(status="fail", failure={"stage": "internal",
                           "reason": "route-finished-without-outcome"})
        collector.log_guard = None
    guest_rows_completed = attempt.get("guest_frames")
    if type(guest_rows_completed) is not int:
        try:
            guest_rows_completed = len(read_route_rows(
                smoke, log, audio_frame_log))
        except (QualificationError, smoke.SmokeBlocked, OSError, ValueError):
            guest_rows_completed = None
    attempt["frame_budget_observation"] = route_frame_budget_observation(
        guest_rows_completed, attempt.get("captures"))
    record_private_main_cpu_fault(attempt, log)
    if selector_discovery and attempt.get("status") == "discovered":
        validate_selector_discovery_contract(attempt)
    elif audio_variant is None:
        self_validate_route_attempt(manifest, output, attempt)
    attempt["completed_at_ns"] = time.time_ns()
    write_receipt(receipt_path, attempt)
    return attempt


def validate_receipt(manifest: dict[str, object], output: Path) -> dict[str, object]:
    path = output / RECEIPT_NAME
    receipt = _read_private_json(path, 2 * 1024 * 1024)
    return validate_receipt_record(manifest, output, receipt)


def validate_receipt_record(manifest: dict[str, object], output: Path,
                            receipt: object, *,
                            audio_variant: str | None = None,
                            task01_binding: dict[str, object] | None = None
                            ) -> dict[str, object]:
    """Validate a bounded receipt record against retained private evidence."""
    if audio_variant not in {None, "action", "omission"}:
        raise QualificationError("receipt", "private-route-receipt-did-not-pass-contract")
    if not isinstance(receipt, dict):
        raise QualificationError("receipt", "private-route-receipt-did-not-pass-contract")
    task01_receipt = None
    if audio_variant is not None:
        if (not isinstance(task01_binding, dict) or
                not isinstance(task01_binding.get("_task01_receipt"), dict) or
                receipt.get("task01_route_reference") !=
                    task01_audio_route_reference(task01_binding)):
            raise QualificationError("receipt", "task01-route-reference-mismatch")
        task01_receipt = task01_binding["_task01_receipt"]
    expected_active_masks = (audio_active_input_masks(audio_variant)[:len(ROUTE_MASKS)]
                             if audio_variant is not None else ROUTE_MASKS)
    target = receipt.get("fixed_target")
    identity = receipt.get("identity")
    captures = receipt.get("captures")
    expected_capture_tokens = [
        ("startup-title", "title"),
        ("how-to-play", "how_to_play"),
        ("character-selection", "character_select"),
        ("two-player-character-selection", "two_player_character_select"),
        ("p2-confirmed-character-selection", "two_player_character_select"),
        ("first-match", "active_match"),
        ("active-match-after-exchange", "active_match"),
    ]
    expected_checkpoints = [
        "bios_title_demo_ready", "title", "how_to_play_interstitial",
        "character_select", "two_player_character_select",
        "p2_moriya_confirmed", "p1_kaede_confirmed", "first_match_moriya",
        "active_round_ready", "movement_attack_release",
    ]
    capture_pairs = ([(item.get("stage"), item.get("token")) for item in captures]
                     if isinstance(captures, list) and
                     all(isinstance(item, dict) for item in captures) else [])
    selector = receipt.get("selector_inputs")
    expected_selector = list(zip(SELECTOR_PHASES, SELECTOR_MASKS))
    selector_pairs = ([(item.get("phase"), item.get("mask")) for item in selector]
                      if isinstance(selector, list) and
                      all(isinstance(item, dict) for item in selector) else [])
    selector_layout_valid = selector_pairs == expected_selector
    startup_ready = receipt.get("startup_ready")
    effect = receipt.get("visible_effect")
    frontend = receipt.get("frontend_identity")
    frame_count = receipt.get("guest_frames")
    frame_budget_observation = receipt.get("frame_budget_observation")
    stage_evidence = receipt.get("stage_evidence")
    ordered_checkpoints = receipt.get("ordered_checkpoints")
    ability_capture_present = (isinstance(captures, list) and any(
        isinstance(item, dict) and
        item.get("token") == "ability_prompt_interstitial" for item in captures))
    ability_checkpoint_count = (ordered_checkpoints.count("ability_prompt_interstitial")
                                if isinstance(ordered_checkpoints, list) else 0)
    ordered_checkpoints_valid = (
        isinstance(ordered_checkpoints, list) and
        [item for item in ordered_checkpoints
         if item != "ability_prompt_interstitial"]
        == expected_checkpoints and
        ability_checkpoint_count <= 1 and
        (ability_checkpoint_count == 1) == ability_capture_present and
        (ability_checkpoint_count == 0 or
         ordered_checkpoints.index("ability_prompt_interstitial") >
             ordered_checkpoints.index("two_player_character_select") and
         ordered_checkpoints.index("ability_prompt_interstitial") <
             ordered_checkpoints.index("first_match_moriya")))
    ordered_capture_match = 0
    for pair in capture_pairs:
        if (ordered_capture_match < len(expected_capture_tokens) and
                pair == expected_capture_tokens[ordered_capture_match]):
            ordered_capture_match += 1
    active_capture = next((item for item in captures if isinstance(item, dict) and
                           item.get("stage") == "first-match" and
                           item.get("token") == "active_match"), None) if isinstance(captures, list) else None
    captures_valid = (isinstance(captures, list) and
                      8 <= len(captures) <= MAX_ROUTE_CAPTURES and
                      all(isinstance(item, dict) and
                          isinstance(item.get("relative_path"), str) and
                          not Path(item["relative_path"]).is_absolute() and
                          ".." not in Path(item["relative_path"]).parts and
                          re_full_sha256(item.get("sha256")) and
                          type(item.get("capture_frontend_elapsed_ms")) is int and
                          0 <= item["capture_frontend_elapsed_ms"] <=
                              int(MAX_ROUTE_SECONDS * 1000) and
                          type(item.get("capture_frontend_observer_warm")) is bool and
                          (item.get("stage") not in {
                              "two-player-character-selection",
                              "p2-confirmed-character-selection"} or
                           item.get("token") != "two_player_character_select" or
                           selector_cursor_evidence_valid(item)) and
                          (item.get("stage") not in {
                              "first-match", "active-readiness",
                              "active-match-before-exchange",
                              "active-match-after-exchange"} or
                           item.get("token") != "active_match" or
                           active_match_capture_evidence_valid(item)) and
                          active_candidate_pause_evidence_valid(
                              item, required=(item is active_capture or
                                             item.get("stage") == "active-readiness")) and
                          route_capture_pause_evidence_valid(
                              item, required=item.get("stage") in {
                                  "startup-title", "character-selection",
                                  "two-player-character-selection",
                                  "p2-confirmed-character-selection", "first-match",
                                  "active-readiness"})
                          for item in captures))
    if audio_variant is not None:
        captures_valid = (captures_valid and
                          task01_reused_capture_records_valid(
                              captures, task01_binding) and
                          isinstance(active_capture, dict) and
                          isinstance(active_capture.get(
                              "task01_reused_capture"), dict))
    selector_parent_binding = manifest.get("_selector_parent_binding")
    expected_selector_parent = selector_parent_route_reference(
        selector_parent_binding) if selector_parent_binding is not None else None
    selector_parent_valid = (
        (expected_selector_parent is None and
         "selector_parent_provenance" not in receipt and
         not any(isinstance(item, dict) and
                 "selector_parent_capture" in item
                 for item in (captures if isinstance(captures, list) else []))) or
        (expected_selector_parent is not None and
         receipt.get("selector_parent_provenance") == expected_selector_parent and
         selector_parent_capture_records_valid(captures,
                                               selector_parent_binding)))
    invocation = receipt.get("invocation_id")
    if not isinstance(invocation, str) or len(invocation) != 32 or any(
            character not in "0123456789abcdef" for character in invocation):
        captures_valid = False
    route_log_rows = None
    if isinstance(invocation, str):
        try:
            route_log_rows = read_route_rows(
                load_smoke(), output / ("work-" + invocation) / "process-output.log")
        except (QualificationError, OSError, ValueError):
            route_log_rows = None
    active_round_readiness_valid = active_round_readiness_receipt_valid(
        receipt.get("active_round_readiness"), captures, route_log_rows,
        receipt.get("active_input_start_frame"),
        audio_window=audio_variant is not None)
    task01_baseline_alignment_valid = (
        (audio_variant is None and
         receipt.get("task01_baseline_alignment") is None) or
        (audio_variant is not None and
         task01_parent_baseline_alignment_valid(
             receipt.get("task01_baseline_alignment"), captures, route_log_rows,
             selector, receipt.get("active_input_start_frame"))))
    startup_ready_valid = False
    if isinstance(startup_ready, dict) and isinstance(invocation, str):
        try:
            startup_ready_valid = (
                mvs_startup_ready([startup_ready], invocation) == startup_ready)
        except QualificationError:
            startup_ready_valid = False
    if captures_valid:
        work = output / ("work-" + invocation)
        for item in captures:
            candidate = work / item["relative_path"]
            try:
                reject_symlink_components(candidate)
                digest, size = sha256_file(candidate, MAX_CAPTURE_BYTES)
            except QualificationError:
                captures_valid = False
                break
            if digest != item["sha256"] or size <= 0:
                captures_valid = False
                break

    def capture_interval(stage: str, token: str, field: str) -> tuple[int, int] | None:
        item = next((candidate for candidate in captures if isinstance(candidate, dict) and
                     candidate.get("stage") == stage and candidate.get("token") == token), None) \
            if isinstance(captures, list) else None
        binding = item.get("binding") if isinstance(item, dict) else None
        interval = binding.get(field) if isinstance(binding, dict) else None
        if (not isinstance(interval, list) or len(interval) != 2 or
                any(type(value) is not int for value in interval) or
                interval[0] <= 0 or interval[1] < interval[0]):
            return None
        return interval[0], interval[1]

    def capture_record(stage: str, token: str) -> dict[str, object] | None:
        return next((candidate for candidate in captures
                     if isinstance(candidate, dict) and
                     candidate.get("stage") == stage and
                     candidate.get("token") == token), None) \
            if isinstance(captures, list) else None

    active_interval = capture_interval(
        "first-match", "active_match", "sample_sequence_interval")
    active_video_interval = capture_interval(
        "first-match", "active_match", "successful_video_interval")
    tutorial_captures = [item for item in captures if isinstance(item, dict) and
                         item.get("stage") == "how-to-play" and
                         item.get("token") == "how_to_play"] \
        if isinstance(captures, list) else []
    tutorial_tokens = [item for item in captures if isinstance(item, dict) and
                       item.get("token") == "how_to_play"] \
        if isinstance(captures, list) else []
    tutorial_gate = receipt.get("tutorial_confirm_gate")
    tutorial_gate_valid = False
    if (len(tutorial_captures) == 1 and tutorial_tokens == tutorial_captures and
            isinstance(selector, list) and
            len(selector) == len(SELECTOR_PHASES) and
            isinstance(tutorial_gate, dict)):
        gate_events = {item.get("phase"): item for item in selector
                       if isinstance(item, dict)}
        p1_start_event = gate_events.get("p1-start")
        p1_start_release_event = gate_events.get("p1-start-release")
        if (isinstance(p1_start_event, dict) and
                isinstance(p1_start_release_event, dict)):
            try:
                expected_gate = tutorial_confirm_gate_evidence(
                    p1_start_event.get("guest_frame_start"),
                    p1_start_release_event.get("guest_frame_start"),
                    tutorial_captures[0],
                    tutorial_gate.get("pause_confirmed_guest_frame"),
                    tutorial_gate.get("resume_ack_guest_frame"))
                due_frame = expected_gate["confirm_guest_frame"]
                tutorial_gate_valid = (
                    tutorial_gate == expected_gate and
                    tutorial_neutral_rows_valid(
                        output, invocation, expected_gate["p1_start_guest_frame"],
                        expected_gate["p1_start_release_guest_frame"], due_frame))
            except QualificationError:
                tutorial_gate_valid = False
    selector_timeline_valid = False
    if (type(frame_count) is int and isinstance(selector, list) and
            selector_layout_valid and
            len(selector) == len(SELECTOR_PHASES) and
            all(isinstance(item, dict) and item.get("frames") == 1 and
                type(item.get("guest_frame_start")) is int and
                item.get("guest_frame_start") == item.get("guest_frame_end") and
                1 <= item["guest_frame_start"] <= frame_count for item in selector)):
        frame_indices = [item["guest_frame_start"] for item in selector]
        events_by_phase = {item["phase"]: item for item in selector}
        base_frame_indices = [events_by_phase[phase]["guest_frame_start"]
                              for phase in SELECTOR_PHASES]
        title_interval = capture_interval(
            "startup-title", "title", "sample_sequence_interval")
        tutorial_interval = capture_interval(
            "how-to-play", "how_to_play", "sample_sequence_interval")
        selection_interval = capture_interval(
            "character-selection", "character_select", "sample_sequence_interval")
        two_player_interval = capture_interval(
            "two-player-character-selection", "two_player_character_select",
            "sample_sequence_interval")
        p2_confirmed_interval = capture_interval(
            "p2-confirmed-character-selection", "two_player_character_select",
            "sample_sequence_interval")
        title_capture = capture_record("startup-title", "title")
        character_capture = capture_record("character-selection", "character_select")
        two_player_capture = capture_record(
            "two-player-character-selection", "two_player_character_select")
        title_release = events_by_phase[SELECTOR_PHASES[1]]["guest_frame_end"]
        tutorial_release = events_by_phase[SELECTOR_PHASES[5]]["guest_frame_end"]
        p2_start_release = events_by_phase[SELECTOR_PHASES[9]]["guest_frame_end"]
        selector_capture_gates_valid = (
            route_log_rows is not None and
            selector_capture_gate_valid(
                title_capture, "startup-title", title_release) and
            selector_capture_neutral_rows_valid(
                route_log_rows, title_capture, title_release) and
            selector_capture_gate_valid(
                character_capture, "character-selection", tutorial_release) and
            selector_capture_neutral_rows_valid(
                route_log_rows, character_capture, tutorial_release) and
            selector_capture_gate_valid(
                two_player_capture, "two-player-character-selection",
                p2_start_release) and
            selector_capture_neutral_rows_valid(
                route_log_rows, two_player_capture, p2_start_release))
        selector_timeline_valid = (
            all(previous < current for previous, current in
                zip(frame_indices, frame_indices[1:])) and
            isinstance(startup_ready, dict) and
            type(startup_ready.get("sample_sequence")) is int and
            base_frame_indices[0] > startup_ready["sample_sequence"] and
            title_interval is not None and title_interval[0] > base_frame_indices[1] and
            selector_capture_gates_valid and
            base_frame_indices[2] > title_interval[1] and
            tutorial_interval is not None and
            tutorial_interval == (
                base_frame_indices[2] + HOW_TO_PLAY_CONFIRM_DELAY_FRAMES - 1,
                base_frame_indices[2] + HOW_TO_PLAY_CONFIRM_DELAY_FRAMES - 1) and
            base_frame_indices[4] == base_frame_indices[2] +
                HOW_TO_PLAY_CONFIRM_DELAY_FRAMES and
            base_frame_indices[5] == base_frame_indices[4] + 1 and
            tutorial_gate_valid and
            selection_interval is not None and
            selection_interval[0] > base_frame_indices[5] and
            events_by_phase[SELECTOR_PHASES[6]]["guest_frame_start"] >
                selection_interval[1] and
            two_player_interval is not None and
            two_player_interval[0] >= base_frame_indices[9] and
            base_frame_indices[10] > two_player_interval[1] and
            p2_confirmed_interval is not None and
            p2_confirmed_interval[0] >= base_frame_indices[11] and
            base_frame_indices[12] > p2_confirmed_interval[1] and
            active_interval is not None and
            active_interval[0] > base_frame_indices[13])
    active_input_frames = receipt.get("active_input_frames")
    active_input_start_frame = receipt.get("active_input_start_frame")
    active_input_events = receipt.get("active_input_events")
    active_input_control = receipt.get("active_input_control")
    active_start_alignment = receipt.get("active_start_alignment")
    readiness_interval = capture_interval(
        "active-readiness", "active_match", "sample_sequence_interval")
    readiness_video_interval = capture_interval(
        "active-readiness", "active_match", "successful_video_interval")
    readiness_capture = capture_record("active-readiness", "active_match")
    readiness_classification_pause = (
        readiness_capture.get("classification_pause")
        if isinstance(readiness_capture, dict) else None)
    candidate_active_frame = (readiness_interval[1]
                              if readiness_interval is not None else None)
    expected_alignment = (
        audio_start_alignment_plan(candidate_active_frame, active_input_start_frame)
        if audio_variant is not None and type(candidate_active_frame) is int and
        type(active_input_start_frame) is int else None)
    alignment_rows_valid = False
    if (audio_variant is not None and expected_alignment is not None and
            isinstance(active_start_alignment, dict) and
            active_start_alignment == expected_alignment and
            isinstance(route_log_rows, list)):
        alignment_start = active_input_start_frame
        alignment_end = candidate_active_frame
        aligned_rows = route_log_rows[alignment_end:alignment_start - 1]
        alignment_rows_valid = (
            len(aligned_rows) == expected_alignment["neutral_guest_frames"] and
            all(isinstance(row, dict) and
                row.get("sequence") == alignment_end + index + 1 and
                row.get("sampled_mask") == 0
                for index, row in enumerate(aligned_rows)))
    if audio_variant is None:
        active_pause_matches = (
            "active_start_alignment" not in receipt and
            isinstance(readiness_classification_pause, dict) and
            readiness_classification_pause.get("status") == "accepted" and
            readiness_classification_pause.get("pause_confirmed_guest_frame_sequence") ==
                (active_input_control.get("pause_confirmed_guest_frame")
                 if isinstance(active_input_control, dict) else None) and
            type(active_input_start_frame) is int and
            active_input_start_frame ==
                readiness_classification_pause.get(
                    "pause_confirmed_guest_frame_sequence") + 1 and
            readiness_interval is not None and
            active_input_start_frame == readiness_interval[1] + 1)
    else:
        active_pause_matches = (
            alignment_rows_valid and
            isinstance(readiness_classification_pause, dict) and
            readiness_classification_pause.get("status") == "accepted" and
            readiness_classification_pause.get("pause_confirmed_guest_frame_sequence") ==
                candidate_active_frame and
            readiness_video_interval is not None and
            readiness_classification_pause.get("pause_confirmed_video_sequence") ==
                readiness_video_interval[1] and
            type(active_input_start_frame) is int and
            active_start_alignment.get("task01_active_input_start_frame") ==
                active_input_start_frame)
    after_active_interval = capture_interval(
        "active-match-after-exchange", "active_match", "sample_sequence_interval")
    after_active_video_interval = capture_interval(
        "active-match-after-exchange", "active_match", "successful_video_interval")
    after_active_capture = next((item for item in captures if isinstance(item, dict) and
                                 item.get("stage") == "active-match-after-exchange" and
                                 item.get("token") == "active_match"), None) \
        if isinstance(captures, list) else None
    after_active_binding = (after_active_capture.get("binding")
                            if isinstance(after_active_capture, dict) else None)
    active_input_timeline_valid = (
        type(active_input_start_frame) is int and
        isinstance(active_input_frames, list) and
        len(active_input_frames) == len(expected_active_masks) and
        all(type(frame) is int for frame in active_input_frames) and
        active_input_frames == list(range(
            active_input_start_frame,
            active_input_start_frame + len(expected_active_masks))) and
        type(frame_count) is int and active_interval is not None and
        active_input_start_frame > active_interval[1] and
        active_input_frames[-1] <= frame_count and
        after_active_interval is not None and
        (audio_variant is None or
         after_active_interval == (active_input_frames[0] + len(ROUTE_MASKS) - 1,
                                   active_input_frames[0] + len(ROUTE_MASKS) - 1)))
    expected_active_input_events = (
        active_input_event_evidence(active_input_start_frame,
                                    masks=expected_active_masks,
                                    audio_variant=audio_variant)
        if type(active_input_start_frame) is int else [])
    active_input_events_valid = (
        isinstance(active_input_events, list) and
        len(active_input_events) == len(expected_active_input_events) and
        all(isinstance(event, dict) and
            type(event.get("mask")) is int and type(event.get("frames")) is int and
            type(event.get("guest_frame_start")) is int and
            type(event.get("guest_frame_end")) is int
            for event in active_input_events) and
        active_input_events == expected_active_input_events)
    active_input_control_valid = (
        isinstance(active_input_control, dict) and
        set(active_input_control) == {
            "transport", "pause_command", "pause_confirmed_guest_frame",
            "frame_advance_command", "frame_advance_count", "capture_command",
            "paused_capture_video_sequence", "paused_capture_guest_frame_sequence",
            "network_control_enabled"} and
        active_input_control.get("transport") == "private-stdin" and
        active_input_control.get("pause_command") == "PAUSE_TOGGLE" and
        type(active_input_control.get("pause_confirmed_guest_frame")) is int and
        type(active_input_start_frame) is int and
        readiness_interval is not None and
        active_input_control["pause_confirmed_guest_frame"] == (
            readiness_interval[1] if audio_variant is None else
            active_input_start_frame - 1 if type(active_input_start_frame) is int else None) and
        1 <= active_input_control["pause_confirmed_guest_frame"] <
            active_input_start_frame and
        active_input_control.get("frame_advance_command") == "FRAMEADVANCE" and
        active_input_control.get("frame_advance_count") == len(expected_active_masks) and
        active_input_control.get("capture_command") == (
            "SCREENSHOT" if audio_variant is None else "TASK01_REFERENCE") and
        type(active_input_control.get("paused_capture_video_sequence")) is int and
        type(active_input_control.get("paused_capture_guest_frame_sequence")) is int and
        isinstance(active_input_frames, list) and active_input_frames and
        active_input_control["paused_capture_guest_frame_sequence"] == active_input_frames[-1] and
        after_active_interval is not None and
        after_active_interval == (
            active_input_control["paused_capture_guest_frame_sequence"],
            active_input_control["paused_capture_guest_frame_sequence"]) and
        (audio_variant is not None or after_active_video_interval == (
            active_input_control["paused_capture_video_sequence"],
            active_input_control["paused_capture_video_sequence"])) and
        isinstance(after_active_binding, dict) and
        after_active_binding.get("exact_frame") ==
            "paused-after-fixed-active-input" and
        after_active_binding.get("guest_frame_sequence") ==
            active_input_control["paused_capture_guest_frame_sequence"] and
        active_video_interval is not None and
        active_input_control["paused_capture_video_sequence"] > active_video_interval[1] and
        active_input_control.get("network_control_enabled") is False and
        (audio_variant is None or
         isinstance(after_active_capture.get("task01_reused_capture")
                    if isinstance(after_active_capture, dict) else None, dict)))
    active_input_control_valid = active_input_control_valid and active_pause_matches
    replay_transport = receipt.get("input_replay_transport")
    if replay_transport is None:
        # Task-01 owns the live selector capture that later routes replay.
        # A route that has no selector-parent provenance must stay on its
        # established live-input path. Audio child savestate overrides are
        # checked independently against the frontend's observed runtime path.
        input_replay_transport_valid = (
            "selector_parent_provenance" not in receipt)
    else:
        input_replay_transport_valid = validate_input_replay_transport(
            manifest, output, receipt, audio_variant=audio_variant)
    audio_evidence_valid = (audio_variant is None and
                            not any(key in receipt for key in (
                                "audio_variant", "audio_window", "audio_recording",
                                "audio_recording_finalization")))
    if audio_variant is not None:
        audio_evidence_valid = (
            type(active_input_start_frame) is int and type(frame_count) is int and
            frame_count == active_input_start_frame + AUDIO_WINDOW_FRAMES - 1 and
            receipt.get("audio_recording_finalization") == {
                "guest_frame_sequence": frame_count,
                "guest_row_count": frame_count,
                "frontend_exit_code": 0,
                "shutdown_command": "QUIT",
                "guest_rows_unchanged": True,
            } and
            receipt.get("frontend_exit_code") == 0 and
            receipt.get("audio_variant") == audio_variant and
            identity.get("shared_screenshot_directory") == str(
                manifest["resolved_shared_screenshot_directory"]))
        window = receipt.get("audio_window")
        recording = receipt.get("audio_recording")
        expected_window_masks = audio_active_input_masks(audio_variant)
        expected_window_fields = {
            "start_guest_frame", "frames", "input_rows", "format", "sample_rate_hz",
            "channels", "sample_width_bytes", "sample_offset_frames", "sample_frames",
            "frame_advance_count", "paused_capture_guest_frame_sequence",
            "pcm_bytes", "pcm_sha256", "pcm_relative_path"}
        expected_recording_fields = {
            "container", "stage", "format", "sample_rate_hz", "channels",
            "sample_width_bytes", "sample_frames", "pcm_bytes", "pcm_sha256",
            "recording_sha256", "capture_bytes", "capture_started_ns",
            "capture_finished_ns", "capture_mtime_ns", "nonzero_samples",
            "peak_sample", "startup_empty_recordings", "relative_path",
            "source_recording_owner", "source_recording_sha256"}
        window_rows = window.get("input_rows") if isinstance(window, dict) else None
        window_rows_valid = (
            type(active_input_start_frame) is int and
            isinstance(window_rows, list) and len(window_rows) == AUDIO_WINDOW_FRAMES and
            all(isinstance(row, dict) and
                set(row) == {"sequence", "sampled_mask", "audio_frames"} and
                type(row.get("sequence")) is int and
                type(row.get("sampled_mask")) is int and
                type(row.get("audio_frames")) is int and
                1 <= row["audio_frames"] <= 812 for row in window_rows) and
            [row["sequence"] for row in window_rows] == list(range(
                active_input_start_frame,
                active_input_start_frame + AUDIO_WINDOW_FRAMES)) and
            [row["sampled_mask"] for row in window_rows] == list(expected_window_masks))
        if (isinstance(window, dict) and window_rows_valid and
                window.get("pcm_relative_path") ==
                    f"work-{invocation}/audio-window.pcm"):
            try:
                window_path = output / str(window.get("pcm_relative_path", ""))
                reject_symlink_components(window_path)
                window_bytes = read_private_owned_bytes(
                    window_path, AUDIO_WINDOW_FRAMES * 812 * 4)
                audio_evidence_valid = (audio_evidence_valid and
                    set(window) == expected_window_fields and
                    window.get("start_guest_frame") == active_input_start_frame and
                    window.get("frames") == AUDIO_WINDOW_FRAMES and
                    window.get("format") == AUDIO_PCM_FORMAT and
                    window.get("sample_rate_hz") == AUDIO_SAMPLE_RATE_HZ and
                    window.get("channels") == 2 and
                    window.get("sample_width_bytes") == 2 and
                    type(window.get("sample_offset_frames")) is int and
                    window["sample_offset_frames"] >= 0 and
                    window.get("frame_advance_count") == AUDIO_WINDOW_FRAMES and
                    window.get("paused_capture_guest_frame_sequence") ==
                        active_input_start_frame + len(ROUTE_MASKS) - 1 and
                    type(window.get("sample_frames")) is int and
                    window["sample_frames"] == sum(
                        row["audio_frames"] for row in window_rows) and
                    window.get("pcm_bytes") == len(window_bytes) and
                    len(window_bytes) == window["sample_frames"] * 4 and
                    re_full_sha256(window.get("pcm_sha256")) and
                    hashlib.sha256(window_bytes).hexdigest() == window["pcm_sha256"] and
                    window.get("pcm_relative_path") ==
                        f"work-{invocation}/audio-window.pcm" and
                    isinstance(recording, dict) and
                    set(recording) == expected_recording_fields and
                    recording.get("stage") == "frontend_libretro_audio_callback_pre_flush" and
                    recording.get("format") == AUDIO_PCM_FORMAT and
                    recording.get("sample_rate_hz") == AUDIO_SAMPLE_RATE_HZ and
                    recording.get("channels") == 2 and
                    recording.get("sample_width_bytes") == 2 and
                    type(recording.get("sample_frames")) is int and
                    recording["sample_frames"] >=
                        window["sample_offset_frames"] + window["sample_frames"] and
                    type(recording.get("capture_started_ns")) is int and
                    type(recording.get("capture_finished_ns")) is int and
                    type(recording.get("capture_mtime_ns")) is int and
                    recording["capture_started_ns"] <= recording["capture_mtime_ns"] <=
                        recording["capture_finished_ns"] and
                    type(recording.get("nonzero_samples")) is int and
                    recording["nonzero_samples"] > 0 and
                    type(recording.get("peak_sample")) is int and
                    1 <= recording["peak_sample"] <= 32768 and
                    type(recording.get("startup_empty_recordings")) is int and
                    recording["startup_empty_recordings"] in {0, 1} and
                    isinstance(recording.get("relative_path"), str) and
                    not Path(recording["relative_path"]).is_absolute() and
                    ".." not in Path(recording["relative_path"]).parts and
                    re_full_sha256(recording.get("pcm_sha256")) and
                    re_full_sha256(recording.get("recording_sha256")) and
                    type(recording.get("capture_bytes")) is int and
                    44 <= recording["capture_bytes"] <= AUDIO_CAPTURE_MAX_BYTES and
                    type(recording.get("pcm_bytes")) is int and
                    recording["pcm_bytes"] == recording["sample_frames"] * 4 and
                    recording.get("container") in {
                        "riff_wave", "retroarch_v1_22_2_wav_padded56"} and
                    recording.get("source_recording_owner") in {
                        "capture_directory", "restart_directory"} and
                    recording.get("source_recording_sha256") ==
                        recording.get("recording_sha256"))
            except (QualificationError, OSError, TypeError, ValueError):
                audio_evidence_valid = False
        else:
            audio_evidence_valid = False
    selection_capture = next((item for item in captures if isinstance(item, dict) and
                              item.get("stage") == "two-player-character-selection" and
                              item.get("token") == "two_player_character_select"), None) \
        if isinstance(captures, list) else None
    selection_target = receipt.get("selection_target")
    selection_target_valid = (
        isinstance(selection_target, dict) and
        selection_target.get("player1") == "Kaede" and
        selection_target.get("player2") == "Moriya" and
        selection_target.get("evidence") ==
            "fresh-two-player-selection-before-confirmation" and
        isinstance(selection_capture, dict) and
        selection_target.get("capture_sha256") == selection_capture.get("sha256") and
        selector_cursor_evidence_valid(selection_capture))
    audio_variant_valid = (
        receipt.get("audio_variant") == audio_variant and
        audio_savestate_override_valid(
            output, invocation, receipt.get("audio_savestate_override")) and
        audio_savestate_runtime_path_valid(
            manifest, output, receipt, audio_variant)
        if audio_variant is not None else
        not any(key in receipt for key in (
            "audio_variant", "audio_window", "audio_recording",
            "audio_savestate_override", "audio_savestate_runtime_path")))
    if (receipt.get("schema") != RECEIPT_SCHEMA or receipt.get("mode") != "route" or
            receipt.get("status") != "pass" or not isinstance(target, dict) or
            target.get("player1") != "Kaede" or target.get("opponent") != "Moriya" or
            target.get("stage_policy") != "ordinary-default" or
            target.get("guest_frame_ceiling") != MAX_GUEST_FRAMES or
            target.get("frontend_frame_ceiling") != MAX_FRONTEND_FRAMES or
            target.get("startup_ready_policy") != STARTUP_READY_POLICY or
            target.get("selector_sample_ack_policy") != SELECTOR_SAMPLE_ACK_POLICY or
            target.get("first_match_capture_policy") != FIRST_MATCH_CAPTURE_POLICY or
            target.get("active_round_readiness_policy") !=
                ACTIVE_ROUND_READINESS_POLICY or
            target.get("selector_inputs") != list(SELECTOR_MASKS) or
            target.get("active_inputs") != list(ROUTE_MASKS) or not isinstance(identity, dict) or
            identity.get("game_sha256") != manifest["game_zip"]["sha256"] or
            identity.get("bios_sha256") != manifest["bios_zip"]["sha256"] or
            identity.get("ordinary_core_sha256") != manifest["core"]["sha256"] or
            identity.get("observed_core_sha256") != manifest["observed_core"]["sha256"] or
            identity.get("witness_sha256") != manifest["witness"]["sha256"] or
            identity.get("route_tool_sha256") != manifest["route_tool"]["sha256"] or
            identity.get("visual_reference_sha256") !=
                manifest["visual_reference"]["sha256"] or
            not startup_ready_valid or
            not ordered_checkpoints_valid or
            not audio_variant_valid or
            not first_match_capture_schedule_valid(
                receipt.get("first_match_capture_schedule"), captures,
                audio_window=audio_variant is not None,
                readiness=receipt.get("active_round_readiness"),
                active_input_start_frame=receipt.get("active_input_start_frame")) or
            receipt.get("active_input_rows") != list(expected_active_masks) or
            not active_input_timeline_valid or
            not active_input_events_valid or
            not active_input_control_valid or
            not input_replay_transport_valid or
            not active_round_readiness_valid or
            not task01_baseline_alignment_valid or
            not audio_evidence_valid or
            not selector_parent_valid or
            not captures_valid or ordered_capture_match != len(expected_capture_tokens) or
            not selector_timeline_valid or not selection_target_valid or
            not isinstance(effect, dict) or
            type(effect.get("changed_fraction")) not in (float, int) or
            not math.isfinite(effect.get("changed_fraction")) or
            effect.get("changed_fraction", 0) < 0.01 or
            not isinstance(effect.get("changed_pixels"), int) or
            not isinstance(effect.get("sampled_pixels"), int) or
            effect.get("changed_pixels", 0) <= 0 or effect.get("sampled_pixels", 0) <= 0 or
            effect.get("changed_pixels", 0) > effect.get("sampled_pixels", 0) or
            type(frame_count) is not int or
            not (AUDIO_WINDOW_FRAMES if audio_variant is not None else len(ROUTE_MASKS)) <=
                frame_count <= MAX_GUEST_FRAMES or
            frame_budget_observation != route_frame_budget_observation(frame_count, captures) or
            not isinstance(stage_evidence, dict) or
            stage_evidence.get("selection_policy") != "two-player-ordinary-default" or
            not isinstance(active_capture, dict) or
            stage_evidence.get("active_match_frame_sha256") != active_capture.get("sha256") or
            stage_evidence.get("active_match_evidence") !=
                active_capture.get("active_match_evidence") or
            not active_match_capture_evidence_valid(active_capture) or
            not isinstance(frontend, dict) or
            frontend.get("bundle_identifier") != EXPECTED_FRONTEND_ID or
            frontend.get("version") != EXPECTED_FRONTEND_VERSION or
            frontend.get("executable_sha256") != manifest["frontend"]["executable_sha256"] or
            not isinstance(receipt.get("process_start"), str) or not receipt["process_start"] or
            receipt.get("collector_identity") != receipt.get("invocation_id")):
        raise QualificationError("receipt", "private-route-receipt-did-not-pass-contract")
    for key in ("ordinary_core_sha256", "observed_core_sha256", "witness_sha256",
                "route_tool_sha256", "core_sha256", "info_sha256",
                "comparison_sha256", "config_sha256", "visual_reference_sha256"):
        if not re_full_sha256(identity.get(key)):
            raise QualificationError("receipt", "private-route-receipt-identity-incomplete")
    return receipt


def _validated_audio_recording(output: Path, receipt: dict[str, object], smoke
                               ) -> tuple[dict[str, object], bytes]:
    recording = receipt.get("audio_recording")
    if not isinstance(recording, dict):
        raise QualificationError("audio", "frontend-audio-recording-receipt-invalid")
    relative = recording.get("relative_path")
    if (not isinstance(relative, str) or Path(relative).is_absolute() or
            ".." in Path(relative).parts or not relative):
        raise QualificationError("audio", "frontend-audio-recording-path-invalid")
    path = output / relative
    reject_symlink_components(path)
    owner = path.parent
    try:
        parsed = smoke.parse_frontend_audio_capture(
            path, owned_directory=owner,
            started_ns=recording["capture_started_ns"],
            finished_ns=recording["capture_finished_ns"])
    except (KeyError, smoke.SmokeBlocked) as error:
        raise QualificationError("audio", "frontend-audio-recording-invalid") from error
    fields = ("container", "stage", "format", "sample_rate_hz", "channels",
              "sample_width_bytes", "sample_frames", "pcm_bytes", "pcm_sha256",
              "recording_sha256", "capture_bytes", "capture_started_ns",
              "capture_finished_ns", "capture_mtime_ns", "nonzero_samples", "peak_sample")
    if any(recording.get(field) != parsed.get(field) for field in fields):
        raise QualificationError("audio", "frontend-audio-recording-identity-changed")
    try:
        pcm = smoke.extract_frontend_audio_pcm(
            path, owned_directory=owner,
            started_ns=recording["capture_started_ns"],
            finished_ns=recording["capture_finished_ns"], expected_capture=parsed)
    except smoke.SmokeBlocked as error:
        raise QualificationError("audio", "frontend-audio-recording-invalid") from error
    return recording, pcm


def paired_selector_input_sequences_match(action: dict[str, object],
                                          omission: dict[str, object]) -> bool:
    """Match pre-game press/release phases while allowing different frame indices."""
    def sequence(receipt: dict[str, object]) -> tuple[tuple[str, int, int], ...] | None:
        events = receipt.get("selector_inputs")
        if not isinstance(events, list) or not events:
            return None
        result = []
        for event in events:
            if (not isinstance(event, dict) or
                    not isinstance(event.get("phase"), str) or
                    type(event.get("mask")) is not int or
                    type(event.get("frames")) is not int or
                    event.get("frames") != 1):
                return None
            result.append((event["phase"], event["mask"], event["frames"]))
        return tuple(result)

    left = sequence(action)
    right = sequence(omission)
    expected = tuple((phase, mask, 1)
                     for phase, mask in zip(SELECTOR_PHASES, SELECTOR_MASKS))
    return left == expected and right == expected


def selector_input_frame_map(events: object) -> dict[str, int] | None:
    """Validate the fixed selector events and return their exact guest rows."""
    if not isinstance(events, list) or len(events) != len(SELECTOR_PHASES):
        return None
    result: dict[str, int] = {}
    previous = 0
    for event, phase, mask in zip(events, SELECTOR_PHASES, SELECTOR_MASKS):
        if (not isinstance(event, dict) or
                set(event) != {"phase", "mask", "frames", "guest_frame_start",
                               "guest_frame_end"} or
                event.get("phase") != phase or event.get("mask") != mask or
                type(event.get("mask")) is not int or
                type(event.get("frames")) is not int or
                event.get("frames") != 1 or
                type(event.get("guest_frame_start")) is not int or
                type(event.get("guest_frame_end")) is not int or
                event.get("guest_frame_end") != event.get("guest_frame_start") or
                not previous < event["guest_frame_start"] <= MAX_GUEST_FRAMES):
            return None
        result[phase] = event["guest_frame_start"]
        previous = event["guest_frame_start"]
    return result


def selector_input_mask_schedule(events: object) -> dict[int, int] | None:
    """Map the fixed Task-01 selector rows to their one-frame BSV masks."""
    frame_map = selector_input_frame_map(events)
    if frame_map is None:
        return None
    return {frame_map[phase]: mask
            for phase, mask in zip(SELECTOR_PHASES, SELECTOR_MASKS)}


def configure_startup_input_expectation(collector, *, uses_bsv_inputs: bool,
                                        selector_inputs: object) -> None:
    """Use exact scheduled masks for BSV startup; otherwise require neutral input."""
    if type(uses_bsv_inputs) is not bool:
        raise QualificationError("schedule", "startup-input-mode-invalid")
    if not uses_bsv_inputs:
        collector.expect_mask(0)
        return
    schedule = selector_input_mask_schedule(selector_inputs)
    if schedule is None:
        raise QualificationError("schedule", "startup-selector-input-schedule-invalid")
    collector.expect_mask_schedule(schedule)


def input_compatibility_observation_record_upper_bound(
        frame_count: object, mask_change_count: object,
        dense_frames: object = 0) -> int | None:
    """Bound B/S/V/R/P rows for one bounded dense-L3 compatibility replay.

    Since 9e5ab6ad the observed core emits one V row for every dense-requested
    frame, not one every two frames. Outside the caller's bounded dense ranges
    it emits V rows on input changes, short transition windows,
    readiness/player-start, and every 32nd video. The fixed 1024-record budget
    is unchanged; callers pass the exact dense frame count so this bound tracks
    the current cadence and a drift back to the old model fails closed.
    """
    if (type(frame_count) is not int or not 1 <= frame_count <= MAX_GUEST_FRAMES or
            type(mask_change_count) is not int or
            not 0 <= mask_change_count < frame_count or
            type(dense_frames) is not int or
            not 0 <= dense_frames <= frame_count):
        return None
    sparse_frames = frame_count - dense_frames
    sparse_video = (mask_change_count + 2 + 2 * mask_change_count +
                    (sparse_frames + 31) // 32 + 1)
    return (1 + (1 + mask_change_count) + dense_frames + sparse_video + 2 + 8)


def input_compatibility_schedule(selector_inputs: object) -> dict[str, object]:
    """Expand frozen selector timing into a dual-port prefix and exact suffix."""
    targets = selector_input_frame_map(selector_inputs)
    if targets is None:
        raise QualificationError("schedule", "input-compatibility-selector-timeline-invalid")
    last_selector = max(targets.values())
    capture_frame = last_selector + 1
    if capture_frame > MAX_GUEST_FRAMES or min(targets.values()) < 2:
        raise QualificationError("schedule", "input-compatibility-selector-boundary-invalid")
    prefix = [0] * capture_frame
    for phase, mask in zip(SELECTOR_PHASES, SELECTOR_MASKS):
        target = targets.get(phase)
        if (type(target) is not int or not 1 <= target <= last_selector or
                type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK):
            raise QualificationError("schedule", "input-compatibility-selector-boundary-invalid")
        prefix[target - 1] = mask
    if prefix[-1] != 0:
        raise QualificationError("schedule", "input-compatibility-capture-not-neutral")
    suffix = list(FRESH_STATE_SUFFIX_MASKS)
    masks = [0, *prefix, *suffix]
    if len(masks) != capture_frame + 1 + len(suffix):
        raise QualificationError("schedule", "input-compatibility-schedule-length-invalid")
    return {
        "selector_inputs": json.loads(json.dumps(selector_inputs)),
        "selector_frame_targets": targets,
        "prefix_masks": prefix,
        "capture_frame": capture_frame,
        "capture_mask": prefix[-1],
        "suffix_masks": suffix,
        "masks": masks,
        "schedule_sha256": _canonical_private_digest({
            "schema": "glueyneo.phase09.lb2-input-compatibility-schedule.v1",
            "selector_inputs": selector_inputs,
            "prefix_masks": prefix,
            "capture_frame": capture_frame,
            "suffix_masks": suffix,
        }),
    }


def route_selector_replay_end_frame(selector_inputs: object, captures: object) -> int:
    """Stop selector playback after the source-bound first-match readiness poll."""
    schedule = input_compatibility_schedule(selector_inputs)
    if not isinstance(captures, list):
        raise QualificationError("schedule", "selector-parent-capture-timeline-invalid")
    baselines = [capture for capture in captures
                 if isinstance(capture, dict) and
                 capture.get("stage") == "first-match" and
                 capture.get("token") == "active_match"]
    if len(baselines) != 1:
        raise QualificationError("schedule", "selector-parent-match-baseline-invalid")
    binding = baselines[0].get("binding")
    baseline_frame = (binding.get("guest_frame_sequence")
                      if isinstance(binding, dict) else None)
    end_frame = (baseline_frame + ACTIVE_ROUND_READINESS_POLL_GUEST_ROWS
                 if type(baseline_frame) is int else None)
    if (type(end_frame) is not int or
            end_frame < len(schedule["prefix_masks"]) or
            end_frame > MAX_GUEST_FRAMES):
        raise QualificationError("schedule", "selector-parent-readiness-end-frame-invalid")
    return end_frame


def route_selector_replay_masks(selector_inputs: object, *,
                                end_frame: int | None = None) -> list[int]:
    """Expand selectors and neutral readiness rows after the omitted BSV bootstrap row."""
    schedule = input_compatibility_schedule(selector_inputs)
    # mvs_input_replay_bytes omits mask[0] and numbers its first record as
    # guest frame 2. The compatibility prefix stores target N at prefix[N-1],
    # so use that prefix directly: a frozen event for guest frame N must be
    # encoded at mask index N-1 to land on sampled guest frame N.
    masks = list(schedule["prefix_masks"])
    if end_frame is None:
        end_frame = len(masks)
    if (type(end_frame) is not int or end_frame < len(masks) or
            end_frame > MAX_GUEST_FRAMES):
        raise QualificationError("schedule", "route-selector-replay-exceeds-frame-cap")
    masks.extend([0] * (end_frame - len(masks)))
    if len(masks) != end_frame or not masks or masks[0] != 0:
        raise QualificationError("schedule", "route-selector-replay-invalid")
    return masks


def route_selector_parent_capture_frames(captures: object) -> list[int]:
    """Return the source-bound guest frames whose screenshots need dense video."""
    if not isinstance(captures, list) or len(captures) < len(PARENT_SELECTOR_CAPTURE_STAGES):
        raise QualificationError("schedule", "selector-parent-capture-timeline-invalid")
    frames = []
    for capture in captures:
        binding = capture.get("binding") if isinstance(capture, dict) else None
        frame = binding.get("guest_frame_sequence") if isinstance(binding, dict) else None
        if type(frame) is not int or not 1 <= frame <= MAX_GUEST_FRAMES:
            raise QualificationError("schedule", "selector-parent-capture-timeline-invalid")
        frames.append(frame)
    if any(previous >= current for previous, current in zip(frames, frames[1:])):
        raise QualificationError("schedule", "selector-parent-capture-timeline-invalid")
    return frames


def route_selector_replay_observation_ranges(smoke, selector_inputs: object,
                                             capture_frames: object
                                             ) -> list[tuple[int, int]]:
    """Request dense L3 video only around frozen selector events and captures."""
    targets = selector_input_frame_map(selector_inputs)
    if (targets is None or not isinstance(capture_frames, list) or
            not capture_frames or
            any(type(frame) is not int or not 1 <= frame <= MAX_GUEST_FRAMES
                for frame in capture_frames)):
        raise QualificationError("schedule", "selector-replay-observation-schedule-invalid")
    masks = route_selector_replay_masks(
        selector_inputs, end_frame=max(capture_frames))
    events = [{"successful_video_sequence": targets[phase]}
              for phase in SELECTOR_PHASES]
    try:
        ranges = smoke._bounded_replay_dense_ranges(
            events, origin=1, replay_length=len(masks),
            capture_frames=[frame - 1 for frame in capture_frames])
    except smoke.SmokeBlocked as error:
        raise QualificationError(
            error.stage, "selector-replay-observation-schedule-invalid") from error
    if (not isinstance(ranges, list) or not ranges or
            any(not isinstance(row, (tuple, list)) or len(row) != 2 or
                type(row[0]) is not int or type(row[1]) is not int or
                not 2 <= row[0] <= row[1] <= len(masks)
                for row in ranges)):
        raise QualificationError("schedule", "selector-replay-observation-schedule-invalid")
    return [(row[0], row[1]) for row in ranges]


def route_selector_replay_observation_record_upper_bound(
        masks: object, ranges: object) -> int | None:
    """Bound selector plus the later active BSV against the fixed core log cap."""
    if (not isinstance(masks, list) or not 2 <= len(masks) <= MAX_GUEST_FRAMES or
            any(type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK
                for mask in masks) or not isinstance(ranges, list) or not ranges):
        return None
    previous_end = 1
    dense_video_rows = 0
    for row in ranges:
        if (not isinstance(row, (tuple, list)) or len(row) != 2 or
                type(row[0]) is not int or type(row[1]) is not int or
                not previous_end < row[0] <= row[1] <= MAX_GUEST_FRAMES):
            return None
        dense_video_rows += row[1] // 2 - (row[0] - 1) // 2
        previous_end = row[1]
    sample_changes = 1 + sum(before != after
                             for before, after in zip(masks, masks[1:]))
    periodic_video_rows = (MAX_GUEST_FRAMES + 31) // 32
    active_sample_changes = 5
    active_dense_video_rows = (
        AUDIO_WINDOW_FRAMES + ROUTE_REPLAY_NEUTRAL_TAIL_FRAMES + 1) // 2
    # One pending V plus the two transition-context V rows per sampled-mask
    # change, the periodic cadence, dense even-sequence rows, B, R/P markers,
    # and the later active replay's maximum samples/transitions/dense tail.
    return (1 + sample_changes + 3 * sample_changes + periodic_video_rows +
            dense_video_rows + active_sample_changes +
            3 * active_sample_changes + active_dense_video_rows + 4)


def route_input_replay_schedule_sha256(*, kind: str, masks: object,
                                       start_frame: int | None = None,
                                       variant: str | None = None,
                                       observation_ranges: object = None) -> str:
    """Hash input schedules separately from emulated-state compatibility IDs."""
    if (kind not in {"selector", "active"} or not isinstance(masks, list) or
            not masks or any(type(mask) is not int or
                             not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK
                             for mask in masks) or
            (kind == "selector" and
             (start_frame is not None or variant is not None or
              not isinstance(observation_ranges, list) or not observation_ranges or
              any(not isinstance(row, (tuple, list)) or len(row) != 2 or
                  type(row[0]) is not int or type(row[1]) is not int or
                  not 2 <= row[0] <= row[1] <= len(masks)
                  for row in observation_ranges))) or
            (kind == "active" and
             (type(start_frame) is not int or start_frame < 1 or
              variant not in {"route", "action", "omission"} or
              observation_ranges is not None))):
        raise QualificationError("schedule", "route-input-replay-schedule-invalid")
    return _canonical_private_digest({
        "schema": INPUT_REPLAY_TRANSPORT_SCHEMA, "kind": kind,
        "masks": masks, "start_guest_frame": start_frame,
        "variant": variant, "two_ports": True,
        "observation_ranges": ([list(row) for row in observation_ranges]
                               if kind == "selector" else None),
    })


def input_compatibility_native_witnesses_match(
        suffix_witness: object, reset_prefix_witness: object) -> bool:
    """Compare same-format GNFO outputs from the two independent native runs."""
    if not isinstance(suffix_witness, dict) or not isinstance(reset_prefix_witness, dict):
        return False
    suffix_trace = suffix_witness.get("trace_sha256")
    prefix_trace = reset_prefix_witness.get("trace_sha256")
    if (not re_full_sha256(suffix_trace) or not re_full_sha256(prefix_trace) or
            suffix_trace != prefix_trace):
        return False
    for witness in (suffix_witness, reset_prefix_witness):
        comparison = witness.get("comparison")
        if (not isinstance(comparison, dict) or
                any(type(comparison.get(key)) is not int or comparison[key] <= 0
                    for key in ("elapsed_cycles", "nonzero_audio_samples",
                                "nonzero_video_bytes", "trace_bytes"))):
            return False
    return True


def paired_selector_input_timelines_match(action: dict[str, object],
                                          omission: dict[str, object]) -> bool:
    """Require both cold runs to sample each selector event on identical rows."""
    left = selector_input_frame_map(action.get("selector_inputs"))
    right = selector_input_frame_map(omission.get("selector_inputs"))
    return left is not None and left == right


def validate_audio_receipt_record(manifest: dict[str, object], output: Path,
                                  receipt: object, smoke) -> dict[str, object]:
    if not isinstance(receipt, dict):
        raise QualificationError("receipt", "private-audio-receipt-did-not-pass-contract")
    task01_binding = task01_audio_start_binding(manifest, output)
    expected_task01_start_frame = int(
        task01_binding["task01_active_input_start_frame"])
    expected_task01_selector_frames = selector_input_frame_map(
        task01_binding.get("task01_selector_inputs"))
    expected_fields = {"schema", "status", "mode", "route_id", "identity", "runs",
                       "comparison", "task01_active_input_start_frame",
                       "task01_selector_inputs",
                       "completed_at_ns"}
    runs = receipt.get("runs")
    identity = receipt.get("identity")
    if (set(receipt) != expected_fields or receipt.get("schema") != AUDIO_RECEIPT_SCHEMA or
            receipt.get("status") != "pass" or receipt.get("mode") != "audio" or
            receipt.get("route_id") != ROUTE_ID or
            receipt.get("task01_active_input_start_frame") !=
                expected_task01_start_frame or
            selector_input_frame_map(receipt.get("task01_selector_inputs")) !=
                expected_task01_selector_frames or
            type(receipt.get("completed_at_ns")) is not int or
            not isinstance(identity, dict) or not isinstance(runs, dict) or
            set(runs) != {"action", "omission"} or
            manifest.get("configuration", {}).get("policy") != CONFIGURATION_POLICY or
            manifest.get("configuration", {}).get("frame_control_sha256") !=
                FRAME_CONTROL_CONFIG_SHA256 or
            manifest.get("route", {}).get("id") != ROUTE_ID):
        raise QualificationError("receipt", "private-audio-receipt-did-not-pass-contract")
    action, omission = runs["action"], runs["omission"]
    for label, child in (("action", action), ("omission", omission)):
        route_path = output / label / RECEIPT_NAME
        saved_child = _read_private_json(route_path, 2 * 1024 * 1024)
        if saved_child != child:
            raise QualificationError("receipt", "paired-child-receipt-mismatch")
    action = validate_receipt_record(manifest, output / "action", action,
                                     audio_variant="action",
                                     task01_binding=task01_binding)
    omission = validate_receipt_record(manifest, output / "omission", omission,
                                       audio_variant="omission",
                                       task01_binding=task01_binding)
    if (action.get("active_input_start_frame") != expected_task01_start_frame or
            omission.get("active_input_start_frame") != expected_task01_start_frame):
        raise QualificationError("audio", "task01-active-input-start-frame-mismatch")
    # Each child's strict validator above checks the full alignment schema,
    # bounded pause, step arithmetic and every neutral guest row. The pause
    # completion row/video and corresponding manual-step count are host
    # transport facts: continuous BSV playback fixes inputs independently of
    # those facts. Match guest coordinates here, then compare the complete
    # observed setup history and PCM below, rather than equating pause latency.
    baseline_guest_fields = (
        "policy", "p2_confirmation_guest_sequence",
        "alignment_start_guest_sequence", "parent_baseline_guest_sequence",
        "pause_target_guest_sequence", "frame_advance_command",
        "last_frame_advance_guest_sequence", "neutral_guest_rows",
        "guest_rows_neutral", "paused_at_parent_baseline")
    if any(action["task01_baseline_alignment"][field] !=
           omission["task01_baseline_alignment"][field]
           for field in baseline_guest_fields):
        raise QualificationError("audio", "task01-parent-baseline-alignment-differs")
    if not paired_selector_input_sequences_match(action, omission):
        raise QualificationError("audio", "matched-route-selector-input-sequence-differs")
    if (expected_task01_selector_frames is None or
            selector_input_frame_map(action.get("selector_inputs")) !=
                expected_task01_selector_frames or
            selector_input_frame_map(omission.get("selector_inputs")) !=
                expected_task01_selector_frames or
            not paired_selector_input_timelines_match(action, omission)):
        raise QualificationError("audio", "task01-selector-input-frame-mismatch")
    if (identity != action.get("identity") or identity != omission.get("identity") or
            action.get("identity") != omission.get("identity")):
        raise QualificationError("audio", "matched-route-identity-differs")
    expected_identity = action["identity"]
    if (expected_identity.get("game_sha256") != manifest["game_zip"]["sha256"] or
            expected_identity.get("bios_sha256") != manifest["bios_zip"]["sha256"] or
            expected_identity.get("ordinary_core_sha256") != manifest["core"]["sha256"] or
            expected_identity.get("observed_core_sha256") != manifest["observed_core"]["sha256"] or
            expected_identity.get("witness_sha256") != manifest["witness"]["sha256"] or
            expected_identity.get("route_tool_sha256") != manifest["route_tool"]["sha256"] or
            expected_identity.get("visual_reference_sha256") !=
                manifest["visual_reference"]["sha256"]):
        raise QualificationError("audio", "matched-route-identity-differs")

    envelopes = []
    setup_rows = None
    setup_pcm = None
    for label, child in (("action", action), ("omission", omission)):
        recording, pcm = _validated_audio_recording(output, child, smoke)
        window = child["audio_window"]
        input_rows = window["input_rows"]
        invocation = child["invocation_id"]
        work = output / label / ("work-" + invocation)
        log = work / "process-output.log"
        try:
            log_bytes = read_private_owned_bytes(log, MAX_LOG_BYTES)
            all_rows = smoke.parse_frontend_audio_frame_records(log_bytes)
        except (QualificationError, smoke.SmokeBlocked) as error:
            raise QualificationError("audio", "audio-frame-log-invalid") from error
        start = window["start_guest_frame"]
        projected = all_rows[start - 1:start - 1 + AUDIO_WINDOW_FRAMES]
        if (len(all_rows) != child.get("guest_frames") or
                child.get("guest_frames") != start + AUDIO_WINDOW_FRAMES - 1 or
                len(projected) != AUDIO_WINDOW_FRAMES or
                [{"sequence": row["sequence"], "sampled_mask": row["sampled_mask"],
                  "audio_frames": row["audio_frames"]} for row in projected] != input_rows or
                sum(int(row["audio_frames"]) for row in all_rows) !=
                    recording["sample_frames"]):
            raise QualificationError("audio", "audio-frame-log-window-mismatch")
        sample_offset = sum(int(row["audio_frames"]) for row in all_rows[:start - 1])
        if sample_offset != window["sample_offset_frames"]:
            raise QualificationError("audio", "audio-window-sample-offset-mismatch")
        # Exclude the first active row exactly. Keep the raw prefix tied to
        # the sum of its callback counts; no search, trimming or offset repair.
        prefix_rows = all_rows[:start - 1]
        prefix_pcm = memoryview(pcm)[:sample_offset * 4]
        if setup_rows is None:
            setup_rows, setup_pcm = prefix_rows, prefix_pcm
        elif prefix_rows != setup_rows:
            raise QualificationError("audio", "matched-route-setup-history-differs")
        elif prefix_pcm != setup_pcm:
            raise QualificationError("audio", "matched-route-setup-pcm-differs")
        sample_count = window["sample_frames"]
        pcm_window = pcm[sample_offset * 4:(sample_offset + sample_count) * 4]
        window_path = output / label / window["pcm_relative_path"]
        window_bytes = read_private_owned_bytes(
            window_path, AUDIO_WINDOW_FRAMES * 812 * 4)
        if (pcm_window != window_bytes or
                hashlib.sha256(pcm_window).hexdigest() != window["pcm_sha256"]):
            raise QualificationError("audio", "audio-window-does-not-match-recording")
        envelopes.append({"status": "pass", "route_id": ROUTE_ID,
                          "identity": child["identity"],
                          "window": {**window, "pcm": window_bytes}})
    comparison = compare_callback_pcm_windows(envelopes[0], envelopes[1])
    if receipt.get("comparison") != comparison:
        raise QualificationError("audio", "audio-comparison-receipt-mismatch")
    return receipt


def validate_audio_receipt(manifest: dict[str, object], output: Path,
                           smoke=None) -> dict[str, object]:
    path = output / AUDIO_RECEIPT_NAME
    receipt = _read_private_json(path, 2 * 1024 * 1024)
    return validate_audio_receipt_record(
        manifest, output, receipt, load_smoke() if smoke is None else smoke)


def run_audio_qualification(manifest: dict[str, object], output: Path,
                            smoke) -> dict[str, object]:
    receipt_path = output / AUDIO_RECEIPT_NAME
    if receipt_path.exists() or receipt_path.is_symlink():
        raise QualificationError("receipt", "no-replace-receipt-already-exists")
    attempt: dict[str, object] = {
        "schema": AUDIO_RECEIPT_SCHEMA, "status": "running", "mode": "audio",
        "route_id": ROUTE_ID, "identity": {}, "runs": {},
        "task01_active_input_start_frame": None, "task01_selector_inputs": None,
    }
    try:
        task01_binding = task01_audio_start_binding(manifest, output)
        task01_reference = task01_audio_route_reference(task01_binding)
        task01_start_guest_frame = int(
            task01_binding["task01_active_input_start_frame"])
        task01_selector_inputs = task01_binding["task01_selector_inputs"]
        attempt["task01_active_input_start_frame"] = task01_start_guest_frame
        attempt["task01_selector_inputs"] = task01_selector_inputs
        prepared = prepare_invocation(manifest, output, smoke, audio_recording=True)
        config_text = prepared["config"].read_text(encoding="utf-8")
        if not audio_recording_config_valid(
                config_text, prepared["audio_restart_dir"], prepared["work"],
                prepared["screenshot_directory"]):
            raise QualificationError("preflight", "audio-recording-configuration-invalid")
        runs: dict[str, object] = {}
        shared_identity: dict[str, object] | None = None
        prepared_children = []
        for variant in ("action", "omission"):
            run_output = output / variant
            run_output.mkdir(mode=0o700)
            invocation = uuid.uuid4().hex
            run_work = run_output / ("work-" + invocation)
            run_captures = run_work / "captures"
            run_savestates = run_work / "savestates"
            # Create each level explicitly: parents=True would create missing
            # parents using the process umask (commonly 0o022), leaving private
            # logs and replay state in world-searchable directories.
            run_work.mkdir(mode=0o700)
            run_captures.mkdir(mode=0o700)
            run_savestates.mkdir(mode=0o700)
            override_path = run_work / "audio-savestate-override.cfg"
            override_text = (
                f'savestate_directory = "{run_savestates.resolve(strict=True)}"\n')
            write_private_bytes_noreplace(override_path,
                                          override_text.encode("utf-8"))
            override_digest = sha256_file(override_path, 4096)[0]
            run_prepared = {
                **prepared,
                "invocation": invocation,
                "work": run_work,
                "captures": run_captures,
                "savestates": run_savestates,
                "audio_savestate_override_config": override_path,
                "audio_savestate_override_sha256": override_digest,
                # Route-child receipts are reopened relative to run_output.
                # Bind their serialized artifact paths to that same root,
                # while shared recorder/configuration artifacts stay at the
                # enclosing audio output root.
                "output_root": run_output.resolve(strict=True),
                "environment_root": prepared["work"],
                "audio_output_root": output.resolve(strict=True),
            }
            prepared_children.append((variant, run_output, run_prepared))
        for variant, run_output, run_prepared in prepared_children:
            current_task01_binding = reload_task01_audio_binding(
                manifest, output, task01_reference)
            if sha256_file(prepared["config"], 64 * 1024)[0] != prepared["config_sha256"]:
                raise QualificationError("identity", "shared-audio-config-changed")
            if screenshot_png_inventory(prepared["screenshot_directory"]):
                raise QualificationError("video", "shared-screenshot-directory-not-fresh")
            child = run_route(manifest, run_output, smoke,
                              audio_variant=variant,
                              task01_start_guest_frame=task01_start_guest_frame,
                              task01_selector_inputs=task01_selector_inputs,
                              task01_binding=current_task01_binding,
                              prepared_override=run_prepared)
            if child.get("status") != "pass":
                failure = child.get("failure")
                if isinstance(failure, dict):
                    raise QualificationError(str(failure.get("stage", "audio")),
                                             "matched-route-child-did-not-pass")
                raise QualificationError("audio", "matched-route-child-did-not-pass")
            validate_receipt_record(manifest, run_output, child,
                                     audio_variant=variant,
                                     task01_binding=current_task01_binding)
            child_identity = child.get("identity")
            if not isinstance(child_identity, dict):
                raise QualificationError("audio", "matched-route-identity-invalid")
            if shared_identity is None:
                shared_identity = child_identity
            elif child_identity != shared_identity:
                raise QualificationError("audio", "matched-route-identity-differs")
            runs[variant] = child
        if shared_identity is None:
            raise QualificationError("audio", "matched-route-identity-invalid")
        attempt.update(status="pass", identity=shared_identity, runs=runs,
                       comparison=compare_callback_pcm_windows(
                           {"status": "pass", "route_id": ROUTE_ID,
                            "identity": runs["action"]["identity"],
                            "window": {**runs["action"]["audio_window"],
                                       "pcm": read_private_owned_bytes(
                                           output / "action" /
                                           runs["action"]["audio_window"]["pcm_relative_path"],
                                           AUDIO_WINDOW_FRAMES * 812 * 4)}},
                           {"status": "pass", "route_id": ROUTE_ID,
                            "identity": runs["omission"]["identity"],
                            "window": {**runs["omission"]["audio_window"],
                                       "pcm": read_private_owned_bytes(
                                           output / "omission" /
                                           runs["omission"]["audio_window"]["pcm_relative_path"],
                                           AUDIO_WINDOW_FRAMES * 812 * 4)}}))
        attempt["completed_at_ns"] = time.time_ns()
        validate_audio_receipt_record(manifest, output, attempt, smoke)
    except QualificationError as error:
        attempt.update(status=("blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"),
            failure={"stage": error.stage, "reason": error.reason})
    except smoke.SmokeBlocked as error:
        attempt.update(status=("blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"),
            failure={"stage": error.stage, "reason": "frontend-audio-route-blocked"})
    except Exception as error:
        attempt.update(status="fail", failure={
            "stage": "internal", "reason": "audio-route-execution-error-" +
            type(error).__name__})
    if attempt.get("status") == "running":
        attempt.update(status="fail", failure={
            "stage": "internal", "reason": "audio-route-finished-without-outcome"})
    attempt["completed_at_ns"] = time.time_ns()
    write_receipt(receipt_path, attempt)
    return attempt


def _unique_json_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON key")
        value[key] = item
    return value


def _strict_private_json(data: bytes, maximum: int) -> object:
    if not isinstance(data, bytes) or not 0 < len(data) <= maximum:
        raise QualificationError("receipt", "private-report-size-invalid")
    try:
        return json.loads(
            data.decode("utf-8"), object_pairs_hook=_unique_json_object,
            parse_constant=lambda _value: (_ for _ in ()).throw(ValueError("nonfinite JSON number")))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
        raise QualificationError("receipt", "private-report-json-invalid") from error


def _read_fresh_private_file(path: Path, maximum: int, *, exact_size: int | None = None) -> bytes:
    """Read stable owner-only receipt evidence without following symlinks."""
    descriptor = -1
    try:
        reject_symlink_components(path)
        before_path = path.lstat()
        if (not stat.S_ISREG(before_path.st_mode) or not owner_only_mode(before_path.st_mode) or
                (hasattr(os, "getuid") and before_path.st_uid != os.getuid()) or
                before_path.st_size < 0 or before_path.st_size > maximum or
                (exact_size is not None and before_path.st_size != exact_size)):
            raise QualificationError("receipt", "fresh-state-private-file-invalid")
        descriptor = os.open(path, os.O_RDONLY | BINARY_FLAGS |
                             getattr(os, "O_NOFOLLOW", 0))
        before_fd = os.fstat(descriptor)
        identity = lambda item: (item.st_dev, item.st_ino, item.st_size,
                                 item.st_mtime_ns, item.st_mode, item.st_uid)
        if (not stat.S_ISREG(before_fd.st_mode) or not owner_only_mode(before_fd.st_mode) or
                (hasattr(os, "getuid") and before_fd.st_uid != os.getuid()) or
                identity(before_fd) != identity(before_path)):
            raise QualificationError("receipt", "fresh-state-private-file-changed")
        chunks = []
        total = 0
        while total <= maximum:
            chunk = os.read(descriptor, min(1024 * 1024, maximum + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        after_fd = os.fstat(descriptor)
        after_path = path.lstat()
        if (total > maximum or (exact_size is not None and total != exact_size) or
                total != after_fd.st_size or identity(before_fd) != identity(after_fd) or
                identity(after_fd) != identity(after_path)):
            raise QualificationError("receipt", "fresh-state-private-file-changed")
        return b"".join(chunks)
    except QualificationError:
        raise
    except OSError as error:
        raise QualificationError("receipt", "fresh-state-private-file-unavailable") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def _read_private_json(path: Path, maximum: int) -> object:
    """Read strict JSON from a stable, owner-only file under the private root."""
    require_private_directory_chain(path.parent)
    return _strict_private_json(_read_fresh_private_file(path, maximum), maximum)


FRESH_OUTPUT_CHANNELS = {"guest_state", "video_bytes", "pcm_bytes", "emulated_cycles"}


def _fresh_digest(value: object) -> bool:
    return isinstance(value, str) and re_full_sha256(value)


def _fresh_lifecycle_contract(value: object) -> bool:
    if not isinstance(value, dict):
        return False
    identity = value.get("identity")
    return (
        value.get("status") == "pass" and
        isinstance(value.get("invocation_id"), str) and
        re.fullmatch(r"[0-9a-f]{24}", value["invocation_id"]) is not None and
        isinstance(value.get("exporter_process_start"), str) and
        0 < len(value["exporter_process_start"]) <= 256 and
        isinstance(value.get("importer_process_start"), str) and
        0 < len(value["importer_process_start"]) <= 256 and
        _fresh_digest(value.get("state_container_sha256")) and
        value.get("imported_container_matches_capture") is True and
        value.get("exporter_exited_before_importer") is True and
        value.get("restored_payload_matches_capture") is True and
        value.get("autosave_interval_seconds") == 0 and
        type(value.get("exporter_pid")) is int and
        type(value.get("importer_pid")) is int and
        value.get("exporter_pid") > 0 and value.get("importer_pid") > 0 and
        value.get("exporter_pid") != value.get("importer_pid") and
        isinstance(identity, dict) and
        set(identity) == {"retroarch_sha256", "core_sha256", "observed_core_sha256",
                          "content_sha256", "bios_sha256", "route_sha256",
                          "witness_sha256", "effective_config_sha256"} and
        all(_fresh_digest(digest) for digest in identity.values())
    )


def _fresh_reset_prefix_contract(value: object, checkpoint_sha256: object) -> bool:
    if not isinstance(value, dict):
        return False
    outputs = value.get("future_outputs")
    suffix_state = value.get("suffix_guest_state_sha256")
    reset_suffix_state = value.get("reset_prefix_suffix_state_sha256")
    return (
        value.get("started_from_reset") is True and
        value.get("prefix_replayed") is True and
        value.get("independent_processes") is True and
        type(value.get("assertions")) is int and value["assertions"] > 0 and
        _fresh_digest(checkpoint_sha256) and
        value.get("checkpoint_mem_sha256") == checkpoint_sha256 and
        _fresh_digest(value.get("reset_prefix_trace_sha256")) and
        _fresh_digest(suffix_state) and suffix_state == reset_suffix_state and
        isinstance(outputs, dict) and set(outputs) == FRESH_OUTPUT_CHANNELS and
        all(outputs.get(channel) is True for channel in FRESH_OUTPUT_CHANNELS)
    )


def _fresh_state_scene_report_contract(value: object) -> bool:
    expected_fields = {
        "schema", "scene_sha256", "capture_policy", "capture_guest_frame",
        "capture_mask", "suffix_policy", "suffix_masks", "schedule_identity",
        "route_audio_binding_sha256", "importer_sha256", "parent_receipts",
    }
    if (not isinstance(value, dict) or set(value) != expected_fields or
            value.get("schema") != "glueyneo.phase09.lb2-fresh-state-scene-evidence.v1" or
            value.get("capture_policy") != FRESH_STATE_CAPTURE_POLICY or
            value.get("suffix_policy") != FRESH_STATE_SUFFIX_POLICY or
            type(value.get("capture_guest_frame")) is not int or
            value["capture_guest_frame"] <= 0 or value.get("capture_mask") != 0 or
            value.get("suffix_masks") != list(FRESH_STATE_SUFFIX_MASKS) or
            not isinstance(value.get("parent_receipts"), dict) or
            set(value["parent_receipts"]) != set(FRESH_STATE_PARENT_RECEIPT_FIELDS)):
        return False
    digests = (value.get("scene_sha256"), value.get("schedule_identity"),
               value.get("route_audio_binding_sha256"), value.get("importer_sha256"),
               *value["parent_receipts"].values())
    return all(re_full_sha256(digest) for digest in digests)


def _fresh_policy_history_contract(policy: dict[str, object]) -> bool:
    writers = policy.get("public_writer_evidence")
    history = policy.get("sram_history")
    if (not isinstance(writers, dict) or set(writers) != {"historical", "current"} or
            not isinstance(history, dict) or
            history.get("initial_installed_before_first_frame") is not True or
            history.get("sram_policy_applied_before_suffix") is not True or
            type(history.get("startup_neutral_frames")) is not int or
            not 1 <= history["startup_neutral_frames"] <= 3596):
        return False
    lifecycle = policy.get("fresh_process_lifecycle")
    evidence = policy.get("policy_evidence")
    if not isinstance(lifecycle, dict) or not isinstance(evidence, dict):
        return False
    lifecycle_identity = lifecycle.get("identity")
    prefix = evidence.get("independent_reset_prefix_witness")
    if not isinstance(lifecycle_identity, dict) or not isinstance(prefix, dict):
        return False
    for writer in writers.values():
        if (not isinstance(writer, dict) or
                writer.get("content_role") != "first-party-public-save-diagnostic" or
                writer.get("content_sha256") != "9cefb11420e190f5902e8861f5becda1c63c7ccd988118d7d93dc814a1b36690" or
                writer.get("input_transport") != "pinned-two-port-bsv-plus-stdin" or
                writer.get("core_sha256") != lifecycle_identity.get("core_sha256") or
                writer.get("observed_core_sha256") != lifecycle_identity.get("observed_core_sha256") or
                any(not _fresh_digest(writer.get(key)) for key in (
                    "generator_sha256", "configuration_sha256", "incoming_sram_sha256", "updated_sram_sha256"))):
            return False
    historical, current = writers["historical"], writers["current"]
    digest_keys = ("historical_initial_sha256", "historical_checkpoint_sha256", "exporter_exit_sram_sha256",
                   "current_initial_sha256", "startup_state_sha256", "expected_restore_boundary_sha256",
                   "expected_suffix_state_sha256", "exit_sram_sha256")
    return (all(_fresh_digest(history.get(key)) for key in digest_keys) and
            historical["incoming_sram_sha256"] == hashlib.sha256(bytes(0x10000)).hexdigest() and
            history["historical_initial_sha256"] == historical["updated_sram_sha256"] and
            history["exporter_exit_sram_sha256"] == current["incoming_sram_sha256"] and
            history["current_initial_sha256"] == current["updated_sram_sha256"] and
            history["expected_restore_boundary_sha256"] == evidence.get("effective_state_sha256") and
            history["expected_suffix_state_sha256"] == prefix.get("reset_prefix_suffix_state_sha256"))


def _fresh_state_result_contract(mode: str, value: object) -> bool:
    if not isinstance(value, dict) or value.get("status") != "pass":
        return False
    if mode == "continuation":
        if (value.get("mode") != "fresh-process-continuation" or
                not _fresh_lifecycle_contract(value.get("fresh_process_lifecycle"))):
            return False
        continuation = value.get("private_continuation")
        if not isinstance(continuation, dict):
            return False
        saved = continuation.get("saved_mem_sha256")
        restored = continuation.get("restored_mem_sha256")
        frames = continuation.get("frames")
        masks = continuation.get("future_masks")
        alignment = continuation.get("alignment")
        witness = continuation.get("native_witness")
        witness_result = witness.get("result") if isinstance(witness, dict) else None
        comparison = witness.get("comparison") if isinstance(witness, dict) else None
        if (not _fresh_digest(saved) or restored != saved or
                continuation.get("saved_and_restored_mem_equal") is not True or
                type(continuation.get("capture_video_sequence")) is not int or
                continuation["capture_video_sequence"] <= 0 or
                continuation.get("autosave_interval_seconds") != 0 or
                continuation.get("block_sram_overwrite") is not False or
                type(continuation.get("exporter_exit_code")) is not int or
                continuation.get("exporter_exit_code") != 0 or
                type(continuation.get("importer_exit_code")) is not int or
                continuation.get("importer_exit_code") != 0 or
                not isinstance(masks, list) or len(masks) != 4 or
                any(type(mask) is not int or not 0 <= mask <= 0x3ff for mask in masks) or
                not isinstance(frames, list) or len(frames) != 4 or
                not isinstance(alignment, dict) or
                alignment.get("policy") != "post_restore_sample_alignment_v1" or
                not _fresh_state_scene_report_contract(
                    continuation.get("phase09_scene")) or
                alignment.get("sampled_masks") != masks or
                not isinstance(alignment.get("video_interval"), list) or
                len(alignment["video_interval"]) != 2 or
                any(type(item) is not int or item <= 0 for item in alignment["video_interval"]) or
                alignment["video_interval"][0] > alignment["video_interval"][1] or
                not isinstance(witness_result, dict) or
                witness_result.get("outcome") != "pass" or
                witness_result.get("frames") != 4 or
                type(witness_result.get("state_bytes")) is not int or
                witness_result["state_bytes"] < 72 or
                not isinstance(comparison, dict) or
                any(type(comparison.get(key)) is not int or comparison[key] <= 0
                    for key in ("elapsed_cycles", "nonzero_audio_samples",
                                "nonzero_video_bytes", "trace_bytes"))):
            return False
        prior_cycles = 0
        for index, frame in enumerate(frames):
            if (not isinstance(frame, dict) or frame.get("input_mask") != masks[index] or
                    type(frame.get("cycle_delta")) is not int or
                    frame["cycle_delta"] <= prior_cycles or
                    type(frame.get("audio_frames")) is not int or frame["audio_frames"] <= 0 or
                    not _fresh_digest(frame.get("video_sha256")) or
                    not _fresh_digest(frame.get("audio_sha256"))):
                return False
            prior_cycles = frame["cycle_delta"]
        return _fresh_reset_prefix_contract(
            continuation.get("independent_reset_prefix_witness"), saved)
    policies = value.get("policies")
    if (value.get("mode") != "sram-policies" or not isinstance(policies, list) or
            len(policies) != 2):
        return False
    expected = (("restore-history", "historical", False),
                ("preserve-current", "current", True))
    effective_configurations: list[str] = []
    invocation_ids: list[str] = []
    for policy, (name, outcome, hybrid) in zip(policies, expected):
        evidence = policy.get("policy_evidence") if isinstance(policy, dict) else None
        lifecycle = policy.get("fresh_process_lifecycle") if isinstance(policy, dict) else None
        phase09_identity = policy.get("phase09_identity") if isinstance(policy, dict) else None
        phase09_scene = policy.get("phase09_scene") if isinstance(policy, dict) else None
        effective_config = policy.get("effective_config_sha256") if isinstance(policy, dict) else None
        invocation_id = policy.get("case_invocation_id") if isinstance(policy, dict) else None
        if (not isinstance(policy, dict) or policy.get("status") != "pass" or
                not _fresh_policy_history_contract(policy) or
                not isinstance(invocation_id, str) or
                re.fullmatch(r"[0-9a-f]{24}", invocation_id) is None or
                policy.get("policy") != name or policy.get("sram_outcome") != outcome or
                policy.get("hybrid_state") is not hybrid or
                policy.get("autosave_interval_seconds") != 0 or
                not _fresh_lifecycle_contract(lifecycle) or
                lifecycle.get("invocation_id") != invocation_id or
                not isinstance(phase09_identity, dict) or
                set(phase09_identity) != FRESH_STATE_REPORT_IDENTITY_FIELDS or
                not all(re_full_sha256(value) for value in phase09_identity.values()) or
                not _fresh_state_scene_report_contract(phase09_scene) or
                not _fresh_digest(effective_config) or
                effective_config != lifecycle["identity"].get("effective_config_sha256") or
                not isinstance(evidence, dict) or evidence.get("status") != "pass" or
                evidence.get("policy") != name or evidence.get("sram_outcome") != outcome or
                evidence.get("hybrid_state") is not hybrid or
                evidence.get("autosave_interval_seconds") != 0 or
                not _fresh_digest(evidence.get("historical_sram_sha256")) or
                not _fresh_digest(evidence.get("current_sram_sha256")) or
                evidence.get("historical_sram_sha256") == evidence.get("current_sram_sha256") or
                not _fresh_digest(evidence.get("effective_state_sha256")) or
                not _fresh_reset_prefix_contract(
                    evidence.get("independent_reset_prefix_witness"),
                    evidence.get("effective_state_sha256"))):
            return False
        effective_configurations.append(effective_config)
        invocation_ids.append(invocation_id)
    return len(set(effective_configurations)) == 2 and len(set(invocation_ids)) == 2


def _canonical_private_digest(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                         allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def phase09_fresh_state_scene(manifest: dict[str, object], output: Path,
                              smoke) -> dict[str, object]:
    """Derive the LB2 continuation scene from the current accepted route/audio evidence."""
    binding = task01_audio_start_binding(manifest, output)
    audio_receipt = validate_audio_receipt(manifest, output, smoke)
    task01_receipt = binding.get("_task01_receipt")
    task01_output = binding.get("_task01_output")
    if not isinstance(task01_receipt, dict) or not isinstance(task01_output, Path):
        raise QualificationError("preflight", "task01-route-reference-unavailable")

    start_path = output / BINDING_START_NAME
    result_path = output / BINDING_RESULT_NAME
    start_bytes = _read_fresh_private_file(start_path, 64 * 1024)
    result_bytes = _read_fresh_private_file(result_path, 64 * 1024)
    start_record = _strict_private_json(start_bytes, 64 * 1024)
    result = _strict_private_json(result_bytes, 64 * 1024)
    identity = {key: value for key, value in binding.items()
                if not key.startswith("_")}
    if (not isinstance(start_record, dict) or
            set(start_record) != {"schema", "status", "identity", "created_at_ns"} or
            start_record.get("schema") != BINDING_SCHEMA or
            start_record.get("status") != "ready" or
            start_record.get("identity") != identity or
            type(start_record.get("created_at_ns")) is not int or
            start_record["created_at_ns"] <= 0):
        raise QualificationError("receipt", "task01-audio-start-binding-invalid")
    stable_identity = binding.get("stable_identity_sha256")
    if (binding.get("route_id") != ROUTE_ID or
            any(not re_full_sha256(binding.get(key)) for key in (
                "task01_manifest_sha256", "task01_receipt_sha256",
                "audio_manifest_sha256", "binding_tool_sha256",
                "task01_runtime_config_sha256")) or
            not isinstance(stable_identity, dict) or
            set(stable_identity) != set(TASK01_STABLE_IDENTITY_FIELDS) or
            any(not re_full_sha256(value) for value in stable_identity.values())):
        raise QualificationError("identity", "task01-audio-binding-identity-invalid")
    current_binding_tool = ROOT / "tools/mvs/bind_lb2_audio_route.py"
    current_binding_tool_digest, _ = sha256_file(current_binding_tool, 1 * 1024 * 1024)
    if binding.get("binding_tool_sha256") != current_binding_tool_digest:
        raise QualificationError("identity", "task01-audio-binding-tool-stale")

    expected_result_fields = {
        "schema", "status", "identity", "task01_active_input_start_frame",
        "action_active_input_start_frame", "omission_active_input_start_frame",
        "action_neutral_alignment_rows", "omission_neutral_alignment_rows",
        "audio_receipt_sha256", "action_receipt_sha256", "omission_receipt_sha256",
        "task01_selector_sequence_matches", "action_prefix_matches_task01",
        "omission_differs_only_at_a_frame", "fresh_active_hud_per_audio_child",
        "completed_at_ns",
    }
    runs = audio_receipt.get("runs")
    action = runs.get("action") if isinstance(runs, dict) else None
    omission = runs.get("omission") if isinstance(runs, dict) else None
    action_alignment = action.get("active_start_alignment") if isinstance(action, dict) else None
    omission_alignment = omission.get("active_start_alignment") if isinstance(omission, dict) else None
    result_hashes = {
        "audio_receipt_sha256": sha256_file(output / AUDIO_RECEIPT_NAME, 2 * 1024 * 1024)[0],
        "action_receipt_sha256": sha256_file(
            output / "action" / RECEIPT_NAME, 2 * 1024 * 1024)[0],
        "omission_receipt_sha256": sha256_file(
            output / "omission" / RECEIPT_NAME, 2 * 1024 * 1024)[0],
    }
    start_frame = binding.get("task01_active_input_start_frame")
    if (not isinstance(result, dict) or set(result) != expected_result_fields or
            result.get("schema") != BINDING_SCHEMA or result.get("status") != "pass" or
            result.get("identity") != identity or
            type(result.get("completed_at_ns")) is not int or
            result["completed_at_ns"] <= 0 or
            any(result.get(key) is not True for key in (
                "task01_selector_sequence_matches", "action_prefix_matches_task01",
                "omission_differs_only_at_a_frame", "fresh_active_hud_per_audio_child")) or
            not isinstance(action_alignment, dict) or
            not isinstance(omission_alignment, dict) or
            result.get("task01_active_input_start_frame") != start_frame or
            result.get("action_active_input_start_frame") != start_frame or
            result.get("omission_active_input_start_frame") != start_frame or
            result.get("action_neutral_alignment_rows") !=
                action_alignment.get("neutral_guest_frames") or
            result.get("omission_neutral_alignment_rows") !=
                omission_alignment.get("neutral_guest_frames") or
            any(result.get(key) != digest for key, digest in result_hashes.items())):
        raise QualificationError("receipt", "task01-audio-binding-result-invalid")

    invocation = task01_receipt.get("invocation_id")
    active_start = binding.get("task01_active_input_start_frame")
    guest_frames = task01_receipt.get("guest_frames")
    if (not isinstance(invocation, str) or re.fullmatch(r"[0-9a-f]{32}", invocation) is None or
            type(active_start) is not int or type(guest_frames) is not int or
            task01_receipt.get("active_input_start_frame") != active_start or
            task01_receipt.get("active_input_rows") != list(ROUTE_MASKS) or
            task01_receipt.get("active_input_frames") !=
                list(range(active_start, active_start + FRESH_STATE_CAPTURE_ACTIVE_ROWS))):
        raise QualificationError("receipt", "task01-active-schedule-invalid")
    log_path = task01_output / ("work-" + invocation) / "process-output.log"
    try:
        route_log_bytes = read_private_owned_bytes(log_path, MAX_LOG_BYTES)
        route_rows = smoke.parse_frontend_audio_frame_records(route_log_bytes)
    except (QualificationError, smoke.SmokeBlocked) as error:
        raise QualificationError("observations", "task01-reset-prefix-input-timeline-invalid") from error
    if (not isinstance(route_rows, list) or len(route_rows) != guest_frames or
            any(not isinstance(row, dict) or row.get("sequence") != index + 1 or
                type(row.get("sampled_mask")) is not int or
                not 0 <= row["sampled_mask"] <= MVS_INPUT_SUPPORTED_MASK
                for index, row in enumerate(route_rows))):
        raise QualificationError("observations", "task01-reset-prefix-input-timeline-invalid")
    active_rows = route_rows[active_start - 1:active_start - 1 + FRESH_STATE_CAPTURE_ACTIVE_ROWS]
    if ([row["sampled_mask"] for row in active_rows] != list(ROUTE_MASKS) or
            len(active_rows) != FRESH_STATE_CAPTURE_ACTIVE_ROWS):
        raise QualificationError("observations", "task01-active-schedule-observation-differs")
    capture_frame = active_start + FRESH_STATE_CAPTURE_ACTIVE_ROWS - 1
    if (guest_frames != capture_frame or capture_frame > len(route_rows) or
            route_rows[capture_frame - 1].get("sampled_mask") != 0 or
            len(FRESH_STATE_SUFFIX_MASKS) != 4):
        raise QualificationError("schedule", "phase09-neutral-capture-boundary-invalid")

    current_binding = task01_audio_start_binding(manifest, output)
    current_identity = {key: value for key, value in current_binding.items()
                        if not key.startswith("_")}
    if current_identity != identity:
        raise QualificationError("identity", "task01-audio-binding-changed-during-scene-read")
    if hashlib.sha256(read_private_owned_bytes(log_path, MAX_LOG_BYTES)).digest() != \
            hashlib.sha256(route_log_bytes).digest():
        raise QualificationError("identity", "task01-route-log-changed-during-scene-read")

    masks = [0, *(row["sampled_mask"] for row in route_rows), *FRESH_STATE_SUFFIX_MASKS]
    schedule_identity = _canonical_private_digest({
        "schema": "glueyneo.phase09.lb2-fresh-state-schedule.v1",
        "capture_policy": FRESH_STATE_CAPTURE_POLICY,
        "suffix_policy": FRESH_STATE_SUFFIX_POLICY,
        "capture_frame": capture_frame,
        "capture_mask": masks[capture_frame],
        "prefix_masks": masks[:capture_frame + 1],
        "suffix_masks": list(FRESH_STATE_SUFFIX_MASKS),
    })
    parent_receipts = {
        "task01_manifest_sha256": binding["task01_manifest_sha256"],
        "task01_receipt_sha256": binding["task01_receipt_sha256"],
        "task01_route_log_sha256": hashlib.sha256(route_log_bytes).hexdigest(),
        "audio_manifest_sha256": binding["audio_manifest_sha256"],
        "audio_receipt_sha256": result_hashes["audio_receipt_sha256"],
        "action_receipt_sha256": result_hashes["action_receipt_sha256"],
        "omission_receipt_sha256": result_hashes["omission_receipt_sha256"],
        "audio_binding_start_sha256": hashlib.sha256(start_bytes).hexdigest(),
        "audio_binding_result_sha256": hashlib.sha256(result_bytes).hexdigest(),
    }
    if any(not re_full_sha256(value) for value in parent_receipts.values()):
        raise QualificationError("identity", "task01-audio-parent-receipt-identity-invalid")
    media_identity = {
        "selected_media": manifest["selected_media"],
        "game_sha256": manifest["game_zip"]["sha256"],
        "bios_sha256": manifest["bios_zip"]["sha256"],
        "ordinary_core_sha256": manifest["core"]["sha256"],
        "observed_core_sha256": manifest["observed_core"]["sha256"],
        "configuration_policy": manifest["configuration"]["policy"],
        "route_id": ROUTE_ID,
    }
    importer = ROOT / "build/owned-debug/mvs_importer"
    importer_digest, _ = sha256_file(importer, 64 * 1024 * 1024)
    scene_digest = _canonical_private_digest({
        "schema": "glueyneo.phase09.lb2-fresh-state-scene.v1",
        "manifest_sha256": manifest["_manifest_sha256"],
        "media_identity": media_identity,
        "importer_sha256": importer_digest,
        "parent_receipts": parent_receipts,
        "capture_policy": FRESH_STATE_CAPTURE_POLICY,
        "suffix_policy": FRESH_STATE_SUFFIX_POLICY,
        "active_input_start_frame": active_start,
        "active_input_rows": list(ROUTE_MASKS),
        "capture_frame": capture_frame,
        "capture_mask": masks[capture_frame],
        "suffix_masks": list(FRESH_STATE_SUFFIX_MASKS),
        "schedule_identity": schedule_identity,
    })
    return {
        "schema": "glueyneo.phase09.lb2-fresh-state-scene.v1",
        "scene_sha256": scene_digest,
        "schedule_identity": schedule_identity,
        "route_audio_binding_sha256": _canonical_private_digest({
            "start_sha256": parent_receipts["audio_binding_start_sha256"],
            "result_sha256": parent_receipts["audio_binding_result_sha256"],
        }),
        "parent_receipts": parent_receipts,
        "media_identity": media_identity,
        "capture_policy": FRESH_STATE_CAPTURE_POLICY,
        "suffix_policy": FRESH_STATE_SUFFIX_POLICY,
        "capture_frame": capture_frame,
        "masks": masks,
        "suffix_masks": list(FRESH_STATE_SUFFIX_MASKS),
        "importer_path": str(importer),
        "importer_sha256": importer_digest,
    }


def _fresh_state_source_identity(manifest: dict[str, object], output: Path,
                                 smoke, scene: dict[str, object] | None = None, *,
                                 mode: str = "continuation") -> dict[str, str]:
    scene = phase09_fresh_state_scene(manifest, output, smoke) if scene is None else scene
    identity = {
        "manifest_sha256": manifest["_manifest_sha256"],
        "frontend_sha256": manifest["frontend"]["executable_sha256"],
        "core_sha256": manifest["core"]["sha256"],
        "observed_core_sha256": manifest["observed_core"]["sha256"],
        "content_sha256": manifest["game_zip"]["sha256"],
        "bios_sha256": manifest["bios_zip"]["sha256"],
        "witness_sha256": manifest["witness"]["sha256"],
        "route_tool_sha256": manifest["route_tool"]["sha256"],
        "phase09_scene_sha256": scene["scene_sha256"],
        "schedule_identity": scene["schedule_identity"],
        "route_audio_binding_sha256": scene["route_audio_binding_sha256"],
        "importer_sha256": scene["importer_sha256"],
        **scene["parent_receipts"],
    }
    if mode == "policies":
        runner = phase09_independent_state_runner_path()
        generator = runner.with_name("sdk_save_process")
        try:
            info = generator.lstat()
            if not stat.S_ISREG(info.st_mode) or generator.is_symlink() or not os.access(generator, os.X_OK):
                raise OSError("public writer generator unavailable")
        except OSError as error:
            raise QualificationError("preflight", "phase09-public-writer-generator-unavailable") from error
        identity.update(independent_state_runner_sha256=sha256_file(runner, 128 * 1024 * 1024)[0],
                        public_writer_generator_sha256=sha256_file(generator, 128 * 1024 * 1024)[0],
                        public_writer_content_sha256=smoke.PUBLIC_SAVE_GUEST_SHA256)
    return identity


def phase09_independent_state_runner_path() -> Path:
    """Return the isolated build's native local-state witness executable."""
    candidate = ROOT / "build/owned-debug-isolated/sdk_state_process"
    try:
        info = candidate.lstat()
        if (not stat.S_ISREG(info.st_mode) or candidate.is_symlink() or
                not os.access(candidate, os.X_OK)):
            raise OSError("isolated state runner is not a regular executable")
        return candidate.resolve(strict=True)
    except OSError as error:
        raise QualificationError(
            "preflight", "phase09-independent-state-runner-unavailable") from error


def _fresh_state_scene_report(scene: dict[str, object]) -> dict[str, object]:
    capture_frame = scene["capture_frame"]
    masks = scene["masks"]
    return {
        "schema": "glueyneo.phase09.lb2-fresh-state-scene-evidence.v1",
        "scene_sha256": scene["scene_sha256"],
        "capture_policy": scene["capture_policy"],
        "capture_guest_frame": capture_frame,
        "capture_mask": masks[capture_frame],
        "suffix_policy": scene["suffix_policy"],
        "suffix_masks": scene["suffix_masks"],
        "schedule_identity": scene["schedule_identity"],
        "route_audio_binding_sha256": scene["route_audio_binding_sha256"],
        "importer_sha256": scene["importer_sha256"],
        "parent_receipts": scene["parent_receipts"],
    }


def fresh_state_workspace_root(output: Path) -> Path:
    """Keep fresh-process private reports inside their ignored run output."""
    root = output / "fresh-state-private"
    try:
        root.mkdir(mode=0o700)
    except FileExistsError:
        pass
    except OSError as error:
        raise QualificationError("preflight", "fresh-state-private-workspace-unavailable") from error
    try:
        info = root.lstat()
    except OSError as error:
        raise QualificationError("preflight", "fresh-state-private-workspace-unavailable") from error
    if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode) or
            not owner_only_mode(info.st_mode) or
            (hasattr(os, "getuid") and info.st_uid != os.getuid())):
        raise QualificationError("preflight", "fresh-state-private-workspace-not-private")
    require_private_directory_chain(root)
    return root.resolve(strict=True)


def acquire_fresh_state_ownership(workspace_root: Path) -> Path:
    """Atomically claim the shared private frontend workspace for one run."""
    require_private_directory_chain(workspace_root)
    ownership = workspace_root / ".phase09-fresh-state-owner"
    try:
        ownership.mkdir(mode=0o700)
    except OSError as error:
        raise QualificationError("pre-launch", "fresh-state-workspace-already-owned") from error
    return ownership


def release_fresh_state_ownership(ownership: Path) -> None:
    """Release only our empty ownership directory; preserve unexpected contents."""
    try:
        info = ownership.lstat()
        if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode) or
                not owner_only_mode(info.st_mode) or
                (hasattr(os, "getuid") and info.st_uid != os.getuid())):
            return
        ownership.rmdir()
    except OSError:
        pass


def validate_fresh_state_receipt(manifest: dict[str, object], output: Path,
                                 mode: str, smoke,
                                 receipt_value: object | None = None) -> dict[str, object]:
    if mode not in {"continuation", "policies"}:
        raise QualificationError("receipt", "fresh-state-mode-invalid")
    name = FRESH_CONTINUATION_RECEIPT_NAME if mode == "continuation" else FRESH_POLICIES_RECEIPT_NAME
    path = output / name
    if receipt_value is None:
        receipt = _strict_private_json(_read_fresh_private_file(path, 64 * 1024), 64 * 1024)
    else:
        receipt = receipt_value
    expected_fields = {
        "schema", "mode", "status", "invocation_id", "source_identity",
        "private_report", "private_report_sha256", "private_report_bytes",
        "completed_at_ns",
    }
    if (not isinstance(receipt, dict) or set(receipt) != expected_fields or
            receipt.get("schema") != FRESH_STATE_RECEIPT_SCHEMA or
            receipt.get("mode") != mode or receipt.get("status") != "pass" or
            not isinstance(receipt.get("invocation_id"), str) or
            re.fullmatch(r"[0-9a-f]{24}", receipt["invocation_id"]) is None or
            type(receipt.get("completed_at_ns")) is not int or
            type(receipt.get("private_report_bytes")) is not int or
            not 1 <= receipt["private_report_bytes"] <= 64 * 1024 or
            not isinstance(receipt.get("private_report_sha256"), str) or
            not re_full_sha256(receipt["private_report_sha256"])):
        raise QualificationError("receipt", "fresh-state-receipt-contract-invalid")
    scene = phase09_fresh_state_scene(manifest, output, smoke)
    expected_identity = _fresh_state_source_identity(manifest, output, smoke, scene, mode=mode)
    if receipt.get("source_identity") != expected_identity:
        raise QualificationError("identity", "fresh-state-source-identity-stale")
    relative = receipt.get("private_report")
    if (not isinstance(relative, str) or not relative or "\\" in relative or
            Path(relative).is_absolute() or ".." in Path(relative).parts or
            Path(relative).as_posix() != relative):
        raise QualificationError("receipt", "fresh-state-report-path-invalid")
    root = fresh_state_workspace_root(output)
    report_path = root / Path(relative)
    report_bytes = _read_fresh_private_file(
        report_path, 64 * 1024, exact_size=receipt["private_report_bytes"])
    if hashlib.sha256(report_bytes).hexdigest() != receipt["private_report_sha256"]:
        raise QualificationError("identity", "fresh-state-report-identity-stale")
    report = _strict_private_json(report_bytes, 64 * 1024)
    expected_report_mode = "private-state" if mode == "continuation" else "sram-policies"
    if (not isinstance(report, dict) or report.get("status") != "pass" or
            report.get("mode") != expected_report_mode or
            report.get("invocation_id") != receipt["invocation_id"] or
            not isinstance(report.get("result"), dict) or
            not _fresh_state_result_contract(mode, report.get("result"))):
        raise QualificationError("receipt", "fresh-state-private-report-contract-invalid")
    scene_identity_keys = {
        "phase09_scene_sha256", "schedule_identity", "route_audio_binding_sha256",
        "importer_sha256",
        *scene["parent_receipts"].keys(),
    }
    report_result = report["result"]
    report_identities = ([report_result.get("identity")] if mode == "continuation" else
                         [item.get("phase09_identity") for item in report_result["policies"]
                          if isinstance(item, dict)])
    report_scenes = ([report_result.get("private_continuation", {}).get("phase09_scene")]
                     if mode == "continuation" else
                     [item.get("phase09_scene") for item in report_result["policies"]
                      if isinstance(item, dict)])
    expected_scene_identity = {key: expected_identity[key] for key in scene_identity_keys}
    expected_scene_report = _fresh_state_scene_report(scene)
    if (len(report_identities) != (1 if mode == "continuation" else 2) or
            len(report_scenes) != (1 if mode == "continuation" else 2) or
            any(not isinstance(value, dict) or
                {key: value.get(key) for key in scene_identity_keys} != expected_scene_identity
                for value in report_identities) or
            any(value != expected_scene_report for value in report_scenes)):
        raise QualificationError("identity", "fresh-state-report-scene-identity-stale")
    if mode == "policies":
        for policy in report_result["policies"]:
            for writer in policy["public_writer_evidence"].values():
                if (writer["generator_sha256"] != expected_identity["public_writer_generator_sha256"] or
                        writer["content_sha256"] != expected_identity["public_writer_content_sha256"]):
                    raise QualificationError("identity", "fresh-state-public-writer-identity-stale")
    return receipt


def run_fresh_state_qualification(manifest: dict[str, object], output: Path,
                                  smoke, mode: str) -> dict[str, object]:
    if mode not in {"continuation", "policies"}:
        raise QualificationError("preflight", "fresh-state-mode-invalid")
    name = FRESH_CONTINUATION_RECEIPT_NAME if mode == "continuation" else FRESH_POLICIES_RECEIPT_NAME
    receipt_path = output / name
    if receipt_path.exists() or receipt_path.is_symlink():
        raise QualificationError("receipt", "no-replace-receipt-already-exists")
    workspace_root = fresh_state_workspace_root(output)
    ownership = acquire_fresh_state_ownership(workspace_root)
    invocation_id = uuid.uuid4().hex[:24]
    private_attempt = workspace_root / f"phase09-{mode}-{invocation_id}"
    try:
        private_attempt.mkdir(mode=0o700)
    except OSError as error:
        release_fresh_state_ownership(ownership)
        raise QualificationError("preflight", "fresh-state-private-workspace-not-fresh") from error
    report_path = private_attempt / "result.json"
    report_relative = report_path.relative_to(workspace_root).as_posix()
    result: dict[str, object] = {
        "schema": FRESH_STATE_RECEIPT_SCHEMA,
        "mode": mode,
        "status": "running",
        "invocation_id": invocation_id,
        "source_identity": {},
        "private_report": report_relative,
        "private_report_sha256": "0" * 64,
        "private_report_bytes": 1,
        "completed_at_ns": time.time_ns(),
    }
    original_workspace = os.environ.get("GLUEYNEO_FRONTEND_WORK")
    try:
        scene = phase09_fresh_state_scene(manifest, output, smoke)
        result["source_identity"] = _fresh_state_source_identity(
            manifest, output, smoke, scene, mode=mode)
        prepared = prepare_invocation(manifest, output, smoke)
        args = argparse.Namespace(
            retroarch=find_retroarch_bundle(),
            core=Path(manifest["core"]["resolved_path"]),
            content=Path(prepared["game"]),
            observed_core=Path(manifest["observed_core"]["resolved_path"]),
            witness=Path(manifest["witness"]["resolved_path"]),
            independent_state_runner=phase09_independent_state_runner_path(),
            comparison_bundle=Path(prepared["comparison"]),
            system_bios=Path(prepared["bios"]),
            content_route="zip", diagnose=False, timeout=120,
            continuation_route=("private-state" if mode == "continuation"
                                else "sram-policies"),
            phase09_fresh_state_scene=scene,
            phase09_scene_revalidator=lambda: phase09_fresh_state_scene(
                manifest, output, smoke),
            report=report_path,
            child_pid_file=None,
        )
        os.environ["GLUEYNEO_FRONTEND_WORK"] = str(private_attempt)
        execution = (smoke.run_private_state(args) if mode == "continuation"
                     else smoke.run_sram_policies(args))
        if not _fresh_state_result_contract(mode, execution):
            result.update(status="fail", failure={"stage": "execution",
                                                   "reason": "fresh-state-mode-did-not-pass"})
        else:
            report_bytes = _read_fresh_private_file(report_path, 64 * 1024)
            private_report = _strict_private_json(report_bytes, 64 * 1024)
            if not isinstance(private_report, dict) or not isinstance(
                    private_report.get("invocation_id"), str):
                raise QualificationError("receipt", "fresh-state-private-report-invalid")
            result["invocation_id"] = private_report["invocation_id"]
            result.update(status="pass",
                          private_report_sha256=hashlib.sha256(report_bytes).hexdigest(),
                          private_report_bytes=len(report_bytes),
                          completed_at_ns=time.time_ns())
            validate_fresh_state_receipt(
                {**manifest, "_manifest_sha256": manifest["_manifest_sha256"]},
                output, mode, smoke, receipt_value=result)
    except QualificationError as error:
        result.update(status=("blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"),
                      failure={"stage": error.stage, "reason": error.reason})
    except smoke.SmokeBlocked as error:
        result.update(status=("blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"),
                      failure={"stage": error.stage,
                               "reason": "fresh-state-frontend-route-blocked"})
    except Exception as error:
        result.update(status="fail", failure={
            "stage": "internal", "reason": "fresh-state-route-error-" + type(error).__name__})
    finally:
        if original_workspace is None:
            os.environ.pop("GLUEYNEO_FRONTEND_WORK", None)
        else:
            os.environ["GLUEYNEO_FRONTEND_WORK"] = original_workspace
        release_fresh_state_ownership(ownership)
    result["completed_at_ns"] = time.time_ns()
    write_receipt(receipt_path, result)
    return result


def public_outcome(status: str) -> str:
    if status == "pass":
        return 'LB2_LOCAL_ROUTE {"outcome":"pass"}'
    if status == "blocked_or_unknown":
        return 'LB2_LOCAL_ROUTE {"outcome":"blocked_or_unknown"}'
    return 'LB2_LOCAL_ROUTE {"outcome":"fail"}'


def public_discovery_outcome(status: str) -> str:
    if status == "discovered":
        return 'LB2_SELECTOR_DISCOVERY {"outcome":"captured"}'
    if status == "blocked_or_unknown":
        return 'LB2_SELECTOR_DISCOVERY {"outcome":"blocked_or_unknown"}'
    return 'LB2_SELECTOR_DISCOVERY {"outcome":"fail"}'


def public_audio_outcome(status: str) -> str:
    if status == "pass":
        return 'LB2_LOCAL_AUDIO {"outcome":"pass"}'
    if status == "blocked_or_unknown":
        return 'LB2_LOCAL_AUDIO {"outcome":"blocked_or_unknown"}'
    return 'LB2_LOCAL_AUDIO {"outcome":"fail"}'


def public_fresh_state_outcome(mode: str, status: str) -> str:
    label = "LB2_LOCAL_CONTINUATION" if mode == "continuation" else "LB2_LOCAL_POLICIES"
    if status == "pass":
        return f'{label} {{"outcome":"pass"}}'
    if status == "blocked_or_unknown":
        return f'{label} {{"outcome":"blocked_or_unknown"}}'
    return f'{label} {{"outcome":"fail"}}'


def input_compatibility_source_identity(manifest: dict[str, object]) -> dict[str, str]:
    """Bind the compatibility report to current code and admitted inputs."""
    current = manifest.get("_current_code_hashes")
    if not isinstance(current, dict):
        current = {}
    witness = sha256_file(ROOT / "tests/libretro/retroarch_smoke.py", 4 * 1024 * 1024)[0]
    route_tool = sha256_file(ROOT / "tools/mvs/qualify_local_lb2.py", 4 * 1024 * 1024)[0]
    state_runner = phase09_independent_state_runner_path()
    state_runner_digest = sha256_file(state_runner, 64 * 1024 * 1024)[0]
    importer = ROOT / "build/owned-debug/mvs_importer"
    importer_digest = sha256_file(importer, 64 * 1024 * 1024)[0]
    if (current.get("witness") != witness or current.get("route_tool") != route_tool):
        raise QualificationError("identity", "input-compatibility-current-code-identity-invalid")
    return {
        "manifest_sha256": str(manifest.get("_manifest_sha256", "")),
        "route_tool_sha256": route_tool,
        "witness_sha256": witness,
        "independent_state_runner_sha256": state_runner_digest,
        "importer_sha256": importer_digest,
        "frontend_sha256": str(manifest["frontend"]["executable_sha256"]),
        "ordinary_core_sha256": str(manifest["core"]["sha256"]),
        "observed_core_sha256": str(manifest["observed_core"]["sha256"]),
        "game_sha256": str(manifest["game_zip"]["sha256"]),
        "bios_sha256": str(manifest["bios_zip"]["sha256"]),
        "configuration_sha256": FRAME_CONTROL_CONFIG_SHA256,
    }


def input_compatibility_progression_recovery_valid(
        value: object, target: int) -> bool:
    """Validate that a reported recovery is backed by observed video rows."""
    if value is None:
        return False
    if (not isinstance(value, dict) or
            value.get("status") not in {"confirmed", "resumed", "paused", "recovered"} or
            value.get("target_guest_frame") != target or
            type(value.get("frame_advance_count")) is not int or
            value["frame_advance_count"] < 0 or
            type(value.get("acknowledged_frame_count")) is not int or
            value["acknowledged_frame_count"] < 0 or
            type(value.get("frontend_paused_at_return")) is not bool):
        return False
    status = value["status"]
    checkpoint = value.get("checkpoint_after_guest_frame")
    if type(checkpoint) is not int or checkpoint < target:
        return False
    if status == "confirmed":
        return (value["frame_advance_count"] == 0 and
                value["acknowledged_frame_count"] == 0 and
                value["frontend_paused_at_return"] is False and
                value.get("command_order") == [])
    if status == "resumed":
        return (value["frame_advance_count"] == 0 and
                value["acknowledged_frame_count"] > 0 and
                value["frontend_paused_at_return"] is False and
                value.get("command_order") in (
                    ["PAUSE_TOGGLE"], ["PAUSE_TOGGLE", "PAUSE_TOGGLE"]))
    if status == "paused":
        return (value["frame_advance_count"] == 0 and
                value["acknowledged_frame_count"] > 0 and
                value["frontend_paused_at_return"] is True and
                value.get("command_order") == ["PAUSE_TOGGLE", "PAUSE_TOGGLE"])
    before = value.get("checkpoint_before_guest_frame")
    steps = value["frame_advance_count"]
    return (type(before) is int and 1 <= before < target and
            steps == target - before and
            value["acknowledged_frame_count"] == steps and
            value["frontend_paused_at_return"] is False and
            value.get("all_frame_advances_acknowledged") is True and
            value.get("all_sampled_masks_matched") is True and
            value.get("command_order") in (
                ["PAUSE_TOGGLE", "FRAMEADVANCE x N", "PAUSE_TOGGLE"],
                ["PAUSE_TOGGLE", "PAUSE_TOGGLE", "FRAMEADVANCE x N",
                 "PAUSE_TOGGLE"]))


def input_compatibility_progression_video_valid(
        recovery: object, target: int, video_sequences: object) -> bool:
    """Require the claimed recovery checkpoint in the retained actual video rows."""
    if (not input_compatibility_progression_recovery_valid(recovery, target) or
            not isinstance(video_sequences, list) or not video_sequences or
            any(type(sequence) is not int or sequence < 1
                for sequence in video_sequences)):
        return False
    checkpoint = recovery.get("checkpoint_after_guest_frame")
    return (max(video_sequences) >= target and checkpoint in video_sequences)


def input_compatibility_capture_pause_toggle_required(recovery: object) -> bool:
    """Return whether capture orchestration must toggle a running frontend to pause."""
    if (not isinstance(recovery, dict) or
            type(recovery.get("frontend_paused_at_return")) is not bool):
        raise QualificationError(
            "observations", "input-compatibility-recovery-state-is-unknown")
    return recovery["frontend_paused_at_return"] is False


def send_input_compatibility_capture_pause_toggle(owner, recovery: object) -> bool:
    """Pause a running exporter; preserve an exporter already confirmed paused."""
    if input_compatibility_capture_pause_toggle_required(recovery):
        owner.send("PAUSE_TOGGLE")
        return True
    return False


def validate_input_compatibility_receipt(
        manifest: dict[str, object], output: Path, smoke,
        receipt_value: object | None = None) -> dict[str, object]:
    """Reopen a private typed compatibility report without launching RetroArch."""
    if receipt_value is None:
        receipt_value = _read_private_json(output / INPUT_COMPAT_RECEIPT_NAME, 64 * 1024)
    fields = {
        "schema", "mode", "status", "invocation_id", "source_identity",
        "selector_provenance", "schedule", "frontend_build", "production_control",
        "prefix", "exporter", "importer", "suffix", "raw_report_path",
        "raw_report_bytes", "raw_report_sha256", "raw_files", "failure",
        "completed_at_ns",
    }
    if (not isinstance(receipt_value, dict) or set(receipt_value) != fields or
            receipt_value.get("schema") != INPUT_COMPAT_RECEIPT_SCHEMA or
            receipt_value.get("mode") != "input-compatibility" or
            receipt_value.get("status") not in {"pass", "fail", "blocked_or_unknown"} or
            not isinstance(receipt_value.get("invocation_id"), str) or
            re.fullmatch(r"[0-9a-f]{32}", receipt_value["invocation_id"]) is None or
            type(receipt_value.get("completed_at_ns")) is not int or
            receipt_value["completed_at_ns"] <= 0 or
            receipt_value.get("source_identity") != input_compatibility_source_identity(manifest)):
        raise QualificationError("receipt", "input-compatibility-receipt-contract-invalid")
    selector_binding = manifest.get("_selector_parent_binding")
    selector_receipt = (selector_binding.get("receipt")
                        if isinstance(selector_binding, dict) else None)
    selector_provenance = receipt_value.get("selector_provenance")
    schedule_value = receipt_value.get("schedule")
    if (not isinstance(selector_receipt, dict) or
            not isinstance(selector_provenance, dict) or
            selector_provenance.get("parent_receipt_sha256") !=
            _canonical_private_digest(selector_receipt) or
            selector_provenance.get("selector_inputs") !=
            selector_receipt.get("selector_inputs") or
            not isinstance(schedule_value, dict) or
            schedule_value != input_compatibility_schedule(
                selector_receipt.get("selector_inputs"))):
        raise QualificationError("receipt", "input-compatibility-selector-schedule-invalid")
    path_text = receipt_value.get("raw_report_path")
    if path_text is None:
        if (receipt_value.get("raw_report_bytes") is not None or
                receipt_value.get("raw_report_sha256") is not None or
                receipt_value.get("status") == "pass"):
            raise QualificationError("receipt", "input-compatibility-report-reference-invalid")
    else:
        if (path_text != "input-compatibility-report.json" or
                type(receipt_value.get("raw_report_bytes")) is not int or
                not 1 <= receipt_value["raw_report_bytes"] <= 2 * 1024 * 1024 or
                not re_full_sha256(receipt_value.get("raw_report_sha256"))):
            raise QualificationError("receipt", "input-compatibility-report-reference-invalid")
        report_bytes = _read_fresh_private_file(
            output / path_text, 2 * 1024 * 1024,
            exact_size=receipt_value["raw_report_bytes"])
        if hashlib.sha256(report_bytes).hexdigest() != receipt_value["raw_report_sha256"]:
            raise QualificationError("identity", "input-compatibility-report-identity-mismatch")
        report = _strict_private_json(report_bytes, 2 * 1024 * 1024)
        if (not isinstance(report, dict) or
                report.get("schema") != INPUT_COMPAT_RECEIPT_SCHEMA or
                report.get("mode") != "input-compatibility-report" or
                report.get("status") != receipt_value["status"] or
                report.get("invocation_id") != receipt_value["invocation_id"] or
                report.get("source_identity") != receipt_value["source_identity"] or
                report.get("selector_provenance") != receipt_value["selector_provenance"] or
                report.get("schedule") != receipt_value["schedule"] or
                report.get("frontend_build") != receipt_value["frontend_build"] or
                report.get("production_control") != receipt_value["production_control"] or
                report.get("prefix") != receipt_value["prefix"] or
                report.get("exporter") != receipt_value["exporter"] or
                report.get("importer") != receipt_value["importer"] or
                report.get("suffix") != receipt_value["suffix"] or
                report.get("raw_files") != receipt_value["raw_files"] or
                report.get("failure") != receipt_value["failure"]):
            raise QualificationError("receipt", "input-compatibility-private-report-invalid")
    if receipt_value.get("status") == "pass":
        records = {name: receipt_value.get(name) for name in (
            "frontend_build", "production_control", "prefix", "exporter",
            "importer", "suffix")}
        if (not isinstance(receipt_value.get("selector_provenance"), dict) or
                not isinstance(receipt_value.get("schedule"), dict) or
                any(not isinstance(record, dict) for record in records.values()) or
                records["frontend_build"].get("version") != EXPECTED_FRONTEND_VERSION or
                records["frontend_build"].get("executable_sha256") !=
                receipt_value["source_identity"].get("frontend_sha256") or
                records["frontend_build"].get("bsv_playback_proven") is not True or
                records["frontend_build"].get("slot_command_proven") is not True or
                records["production_control"].get("unloaded") is not True or
                records["production_control"].get("ordinary_core_sha256") !=
                receipt_value["source_identity"].get("ordinary_core_sha256") or
                not input_compatibility_progression_recovery_valid(
                    records["prefix"].get("progression_recovery"),
                    max(1, len(schedule_value["prefix_masks"]) + 1 -
                        INPUT_COMPATIBILITY_PAUSE_LEAD_FRAMES)) or
                records["prefix"].get("capture_pause_toggle_sent") is not
                (records["prefix"]["progression_recovery"].get(
                    "frontend_paused_at_return") is False) or
                records["prefix"].get("all_samples_match") is not True or
                records["prefix"].get("actual_masks") !=
                [0, *schedule_value["prefix_masks"]] or
                records["prefix"].get("sample_count") !=
                len(schedule_value["prefix_masks"]) + 1 or
                records["exporter"].get("reaped") is not True or
                records["exporter"].get("replay_halted_before_next_guest_frame") is not True or
                type(records["exporter"].get("capture_frame_sequence")) is not int or
                records["exporter"].get("save_completed_frame_sequence") !=
                records["exporter"].get("capture_frame_sequence") or
                records["exporter"].get("halt_sentinel_sampled_neutral") is not True or
                records["exporter"].get("halt_sentinel_frame_sequence") !=
                records["exporter"].get("capture_frame_sequence") + 1 or
                records["importer"].get("fresh_process") is not True or
                records["importer"].get("state_load_completed") is not True or
                records["importer"].get("restore_state_sha256") !=
                records["exporter"].get("native_state_sha256") or
                records["suffix"].get("all_samples_match") is not True or
                records["suffix"].get("actual_masks") != schedule_value["suffix_masks"] or
                records["suffix"].get("independent_outputs_match") is not True or
                records["suffix"].get("state_sha256") !=
                records["exporter"].get("native_state_sha256") or
                not re_full_sha256(records["suffix"].get("native_trace_sha256")) or
                not re_full_sha256(records["suffix"].get("reset_prefix_trace_sha256")) or
                records["suffix"].get("native_trace_sha256") !=
                records["suffix"].get("reset_prefix_trace_sha256") or
                not re_full_sha256(
                    records["suffix"].get("reset_prefix_state_trace_sha256")) or
                records["suffix"].get("reset_prefix_state_runner_sha256") !=
                receipt_value["source_identity"].get(
                    "independent_state_runner_sha256")):
            raise QualificationError("receipt", "input-compatibility-pass-predicates-invalid")
    elif not isinstance(receipt_value.get("failure"), dict):
        raise QualificationError("receipt", "input-compatibility-failure-not-retained")
    raw_files = receipt_value.get("raw_files")
    if not isinstance(raw_files, list) or len(raw_files) > 9:
        raise QualificationError("receipt", "input-compatibility-raw-file-list-invalid")
    raw_by_path = {}
    for item in raw_files:
        if (not isinstance(item, dict) or set(item) != {"path", "bytes", "sha256"} or
                not isinstance(item.get("path"), str) or Path(item["path"]).is_absolute() or
                ".." in Path(item["path"]).parts or type(item.get("bytes")) is not int or
                not 0 <= item["bytes"] <= 16 * 1024 * 1024 or
                not re_full_sha256(item.get("sha256"))):
            raise QualificationError("receipt", "input-compatibility-raw-file-reference-invalid")
        raw_path = output / item["path"]
        raw_bytes = _read_fresh_private_file(raw_path, 16 * 1024 * 1024,
                                             exact_size=item["bytes"])
        if hashlib.sha256(raw_bytes).hexdigest() != item["sha256"]:
            raise QualificationError("identity", "input-compatibility-raw-file-identity-mismatch")
        raw_by_path[item["path"]] = raw_bytes
    if receipt_value.get("status") == "pass":
        prefix_path = next((path for path in raw_by_path
                            if path.endswith("/exporter/retroarch.log")), None)
        importer_path = next((path for path in raw_by_path
                              if path.endswith("/importer/retroarch.log")), None)
        control_path = next((path for path in raw_by_path
                             if path.endswith("/production-control/retroarch.log")), None)
        if prefix_path is None or importer_path is None or control_path is None:
            raise QualificationError("receipt", "input-compatibility-raw-log-missing")
        if not input_compatibility_production_checkpoint_valid(
                receipt_value["production_control"], raw_by_path[control_path], smoke):
            raise QualificationError(
                "receipt", "input-compatibility-production-checkpoint-invalid")
        prefix_id = receipt_value["prefix"].get("invocation_id")
        try:
            prefix_records = smoke.parse_latest_mvs_input_epoch(
                raw_by_path[prefix_path].decode("utf-8", errors="replace"),
                invocation_id=prefix_id)
            prefix_video_sequences = [
                record.get("successful_video_sequence") for record in prefix_records
                if record.get("event_kind") == "V"]
            recovery_target = max(
                1, len(schedule_value["prefix_masks"]) + 1 -
                INPUT_COMPATIBILITY_PAUSE_LEAD_FRAMES)
            if not input_compatibility_progression_video_valid(
                    receipt_value["prefix"].get("progression_recovery"),
                    recovery_target, prefix_video_sequences):
                raise QualificationError(
                    "receipt", "input-compatibility-recovery-video-checkpoint-invalid")
            sampled_prefix = smoke.sampled_mvs_masks(
                {"observations": prefix_records, "invocation_id": prefix_id},
                len(schedule_value["prefix_masks"]) + 1,
                require_video_through_frame=False)
            suffix_observed = smoke.parse_continuation_observations(
                raw_by_path[importer_path])
            exporter_log = raw_by_path[prefix_path]
            exporter_rows = smoke.parse_frontend_audio_frame_records(
                exporter_log, start_sequence=1)
            save_markers = [values for kind, values in
                            smoke.continuation_marker_records(exporter_log)
                            if kind == "S"]
        except smoke.SmokeBlocked as error:
            raise QualificationError("receipt", "input-compatibility-raw-observation-invalid") from error
        capture_sequence = receipt_value["exporter"].get("capture_frame_sequence")
        if (type(capture_sequence) is not int or
                len(exporter_rows) < capture_sequence + 1 or
                [row["sampled_mask"] for row in exporter_rows[:capture_sequence]] !=
                receipt_value["prefix"].get("actual_masks") or
                any(row["sampled_mask"] != 0
                    for row in exporter_rows[capture_sequence:]) or
                len(save_markers) != 1 or save_markers[0][1] != capture_sequence or
                receipt_value["exporter"].get("save_completed_frame_sequence") !=
                save_markers[0][1]):
            raise QualificationError("receipt", "input-compatibility-raw-capture-boundary-invalid")
        if (sampled_prefix != receipt_value["prefix"].get("actual_masks") or
                [frame.get("input_mask") for frame in suffix_observed["frames"]] !=
                schedule_value["suffix_masks"]):
            raise QualificationError("receipt", "input-compatibility-raw-input-mismatch")
    return receipt_value


def secure_private_compatibility_artifact(path: Path) -> None:
    """Restrict child-created retained files before hashing them into receipts."""
    reject_symlink_components(path)
    try:
        info = path.lstat()
    except OSError as error:
        raise QualificationError(
            "receipt", "input-compatibility-raw-file-unavailable") from error
    if (not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode) or
            (hasattr(os, "getuid") and info.st_uid != os.getuid())):
        raise QualificationError("receipt", "input-compatibility-raw-file-type-invalid")
    if POSIX_PERMISSION_BITS and not owner_only_mode(info.st_mode):
        try:
            os.chmod(path, 0o600, follow_symlinks=False)
        except OSError as error:
            raise QualificationError(
                "receipt", "input-compatibility-raw-file-private-mode-failed") from error
    after = path.lstat()
    if (not stat.S_ISREG(after.st_mode) or not owner_only_mode(after.st_mode) or
            (hasattr(os, "getuid") and after.st_uid != os.getuid())):
        raise QualificationError("receipt", "input-compatibility-raw-file-not-private")


def latest_input_compatibility_video_checkpoint(
        smoke, log: Path, frame_limit: int = MAX_FRONTEND_FRAMES) -> int | None:
    """Read the last valid 120-frame progress marker from the owned core log."""
    if type(frame_limit) is not int or frame_limit < 120:
        return None
    raw = smoke.read_frontend_log(log)
    text = raw.decode("utf-8", errors="replace")
    if smoke.mvs_frontend_log_outcome(text) == "fail":
        raise smoke.SmokeBlocked(
            "video", "ordinary production core reported a runtime failure")
    return latest_input_compatibility_video_checkpoint_from_text(text, frame_limit)


def latest_input_compatibility_video_checkpoint_from_text(
        text: str, frame_limit: int = MAX_FRONTEND_FRAMES) -> int | None:
    """Return the last bounded 120-frame marker from retained log text."""
    if type(frame_limit) is not int or frame_limit < 120:
        return None
    matches = re.findall(
        r"glueyneo: MVS video checkpoint: ([0-9]+) frames", text)
    for value in reversed(matches):
        checkpoint = int(value)
        if 120 <= checkpoint <= frame_limit and checkpoint % 120 == 0:
            return checkpoint
    return None


def input_compatibility_production_checkpoint_valid(
        production_control: object, log_bytes: bytes, smoke) -> bool:
    """Bind the claimed ordinary-core checkpoint to its retained, fault-free log."""
    if not isinstance(production_control, dict):
        return False
    checkpoint = production_control.get("video_checkpoint_guest_frame")
    if (type(checkpoint) is not int or checkpoint < 120 or
            checkpoint > MAX_FRONTEND_FRAMES or checkpoint % 120 != 0):
        return False
    text = log_bytes.decode("utf-8", errors="replace")
    checkpoints = [int(value) for value in re.findall(
        r"glueyneo: MVS video checkpoint: ([0-9]+) frames", text)]
    return (smoke.mvs_frontend_log_outcome(text) != "fail" and
            checkpoint in checkpoints)


def wait_for_input_compatibility_production_checkpoint(
        owner, smoke, production_control: dict[str, object]) -> int:
    """Prove one bounded ordinary-core video checkpoint before process-local quit."""
    while True:
        if smoke.frontend_exited(owner.process):
            raise smoke.SmokeBlocked(
                "video", "ordinary production core exited before its first video checkpoint")
        checkpoint = latest_input_compatibility_video_checkpoint(
            smoke, owner.log, MAX_FRONTEND_FRAMES)
        if checkpoint is not None:
            production_control["video_checkpoint_guest_frame"] = checkpoint
            return checkpoint
        remaining = owner.deadline - time.monotonic()
        if remaining <= 0:
            raise smoke.SmokeBlocked(
                "video", "ordinary production core video checkpoint timed out")
        time.sleep(min(0.05, remaining))


def latest_input_compatibility_video(collector):
    """Return the newest retained video row, including rows drained earlier."""
    collector.drain()
    videos = [row for row in collector.records if row.get("event_kind") == "V"]
    return videos[-1] if videos else None


def validate_input_compatibility_video_prefix(
        collector, expected_masks: list[int], through_sample: int, smoke) -> None:
    """Reject video callbacks whose sampled input differs from their fixed BSV row."""
    if type(through_sample) is not int or not 1 <= through_sample <= len(expected_masks):
        raise smoke.SmokeBlocked(
            "input", "input-compatibility recovery sample bound is invalid")
    for row in collector.records:
        if row.get("event_kind") != "V":
            continue
        sample = row.get("sample_sequence")
        if type(sample) is not int or not 1 <= sample <= through_sample:
            raise smoke.SmokeBlocked(
                "input", "input-compatibility recovery video sample is outside the prefix")
        if row.get("sampled_mask") != expected_masks[sample - 1]:
            raise smoke.SmokeBlocked(
                "input", "input-compatibility recovery sampled an unexpected BSV mask")


def wait_for_input_compatibility_observed_video(
        owner, collector, smoke, target: int, expected_masks: list[int],
        recovery: dict[str, object]) -> dict[str, object]:
    """Recover a stalled BSV prefix only when each stepped frame is observed."""
    if (type(target) is not int or target < 1 or target > len(expected_masks) or
            len(expected_masks) > MAX_GUEST_FRAMES or owner.process is None):
        raise smoke.SmokeBlocked(
            "observations", "input-compatibility recovery target is invalid")

    current = latest_input_compatibility_video(collector)
    first_video_deadline = min(
        owner.deadline - INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS,
        time.monotonic() + INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS)
    while current is None and time.monotonic() < first_video_deadline:
        time.sleep(min(0.002, max(0.0, first_video_deadline - time.monotonic())))
        current = latest_input_compatibility_video(collector)
    if current is None:
        raise smoke.SmokeBlocked(
            "observations", "input-compatibility BSV video callback is missing")
    current_sequence = current.get("successful_video_sequence")
    current_sample = current.get("sample_sequence")
    if (type(current_sequence) is not int or current_sequence < 1 or
            type(current_sample) is not int or current_sample < 1):
        raise smoke.SmokeBlocked(
            "observations", "input-compatibility BSV video sequence is invalid")
    validate_input_compatibility_video_prefix(
        collector, expected_masks, min(current_sample, len(expected_masks)), smoke)
    if current_sequence >= target:
        recovery.update(status="confirmed", target_guest_frame=target,
                        frame_advance_count=0, acknowledged_frame_count=0,
                        checkpoint_after_guest_frame=current_sequence,
                        frontend_paused_at_return=False, command_order=[])
        return current

    initial_steps = target - current_sequence
    recovery_budget = (
        initial_steps * INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS +
        INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS +
        INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS +
        INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS +
        INPUT_COMPATIBILITY_RECOVERY_TRIGGER_SLACK_SECONDS)
    initial_deadline = max(time.monotonic(), owner.deadline - recovery_budget)
    while time.monotonic() < initial_deadline:
        current = latest_input_compatibility_video(collector)
        if current is not None:
            current_sequence = current.get("successful_video_sequence")
            current_sample = current.get("sample_sequence")
            if (type(current_sequence) is not int or current_sequence < 1 or
                    type(current_sample) is not int or current_sample < 1):
                raise smoke.SmokeBlocked(
                    "observations", "input-compatibility BSV video sequence is invalid")
            validate_input_compatibility_video_prefix(
                collector, expected_masks, min(current_sample, len(expected_masks)), smoke)
            if current_sequence >= target:
                recovery.update(status="confirmed", target_guest_frame=target,
                                frame_advance_count=0, acknowledged_frame_count=0,
                                checkpoint_after_guest_frame=current_sequence,
                                frontend_paused_at_return=False, command_order=[])
                return current
        time.sleep(min(0.002, max(0.0, initial_deadline - time.monotonic())))

    current = latest_input_compatibility_video(collector)
    if current is None:
        raise smoke.SmokeBlocked(
            "observations", "input-compatibility BSV video callback disappeared")
    current_sequence = current.get("successful_video_sequence")
    current_sample = current.get("sample_sequence")
    if (type(current_sequence) is not int or current_sequence < 1 or
            type(current_sample) is not int or current_sample < 1):
        raise smoke.SmokeBlocked(
            "observations", "input-compatibility BSV video sequence is invalid")
    validate_input_compatibility_video_prefix(
        collector, expected_masks, min(current_sample, len(expected_masks)), smoke)
    if current_sequence >= target:
        recovery.update(status="confirmed", target_guest_frame=target,
                        frame_advance_count=0,
                        acknowledged_frame_count=0,
                        checkpoint_after_guest_frame=current_sequence,
                        frontend_paused_at_return=False,
                        command_order=[])
        return current

    needed = target - current_sequence
    remaining = owner.deadline - time.monotonic()
    required = (
        needed * INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS +
        INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS +
        INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS +
        INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS)
    recovery.update(
        status="attempted",
        method="private-stdin with per-frame BSV video acknowledgments",
        transport="private-stdin", target_guest_frame=target,
        checkpoint_before_guest_frame=current_sequence,
        frame_advance_count=0, acknowledged_frame_count=0,
        deadline_budget_seconds=round(max(0.0, remaining), 3),
        required_budget_seconds=round(required, 3),
        frame_ceiling=MAX_FRONTEND_FRAMES)
    if remaining < required:
        recovery.update(status="refused",
                        refusal_reason="fixed-120-second-deadline-has-insufficient-time")
        raise smoke.SmokeBlocked(
            "observations", "input-compatibility recovery has insufficient deadline budget")

    owner.send("PAUSE_TOGGLE")
    recovery["pause_command"] = "PAUSE_TOGGLE"
    observed_progress = False
    start_sequence = current_sequence
    last_sequence = current_sequence
    last_sample_sequence = current_sample
    last_progress_at = time.monotonic()
    stability_deadline = min(
        owner.deadline - INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS,
        time.monotonic() + INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS)
    while time.monotonic() < stability_deadline:
        current = latest_input_compatibility_video(collector)
        if current is not None:
            sequence = current.get("successful_video_sequence")
            sample = current.get("sample_sequence")
            if (type(sequence) is not int or sequence < last_sequence or
                    type(sample) is not int or sample < 1):
                raise smoke.SmokeBlocked(
                    "observations", "input-compatibility video sequence moved backward")
            validate_input_compatibility_video_prefix(
                collector, expected_masks, min(sample, len(expected_masks)), smoke)
            if sequence > last_sequence:
                observed_progress = True
                last_sequence = sequence
                last_sample_sequence = sample
                last_progress_at = time.monotonic()
            if sequence >= target:
                recovery.update(
                    status="resumed", frame_advance_count=0,
                    acknowledged_frame_count=sequence - start_sequence,
                    checkpoint_after_guest_frame=sequence,
                    frontend_paused_at_return=False,
                    command_order=["PAUSE_TOGGLE"])
                return current
        remaining = stability_deadline - time.monotonic()
        if remaining > 0:
            time.sleep(min(0.002, remaining))

    toggle_count = 1
    if observed_progress:
        # A callback immediately after PAUSE_TOGGLE can be transient. Keep
        # allowing natural progress, but reserve enough time to pause again
        # and recover one acknowledged frame at a time if the callback stalls.
        natural_reserve = (
            max(0, target - last_sequence) *
            INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS +
            INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS +
            INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS +
            INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS)
        natural_deadline = owner.deadline - natural_reserve
        while time.monotonic() < natural_deadline:
            current = latest_input_compatibility_video(collector)
            if current is not None:
                sequence = current.get("successful_video_sequence")
                sample = current.get("sample_sequence")
                if (type(sequence) is not int or sequence < last_sequence or
                        type(sample) is not int or sample < 1):
                    raise smoke.SmokeBlocked(
                        "observations", "input-compatibility video sequence moved backward")
                validate_input_compatibility_video_prefix(
                    collector, expected_masks, min(sample, len(expected_masks)), smoke)
                if sequence >= target:
                    recovery.update(
                        status="resumed", frame_advance_count=0,
                        acknowledged_frame_count=sequence - start_sequence,
                        checkpoint_after_guest_frame=sequence,
                        frontend_paused_at_return=False,
                        command_order=["PAUSE_TOGGLE"])
                    return current
                if sequence > last_sequence:
                    last_sequence = sequence
                    last_sample_sequence = sample
                    last_progress_at = time.monotonic()
            if (time.monotonic() - last_progress_at >=
                    INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS):
                break
            time.sleep(min(0.002, max(0.0, natural_deadline - time.monotonic())))

        # Progress was observed, so the first toggle left the frontend running.
        # Toggle again and require a quiet interval before issuing frame steps.
        owner.send("PAUSE_TOGGLE")
        toggle_count = 2
        remaining_steps = max(0, target - last_sequence)
        pause_reserve = (
            remaining_steps * INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS +
            INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS +
            INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS)
        pause_deadline = owner.deadline - pause_reserve
        stable_since = time.monotonic()
        reached_target_during_repause = False
        while (time.monotonic() < pause_deadline and
               time.monotonic() - stable_since <
               INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS):
            current = latest_input_compatibility_video(collector)
            if current is not None:
                sequence = current.get("successful_video_sequence")
                sample = current.get("sample_sequence")
                if (type(sequence) is not int or sequence < last_sequence or
                        type(sample) is not int or sample < last_sample_sequence):
                    raise smoke.SmokeBlocked(
                        "observations", "input-compatibility video sequence moved backward")
                validate_input_compatibility_video_prefix(
                    collector, expected_masks, min(sample, len(expected_masks)), smoke)
                if sequence >= target:
                    reached_target_during_repause = True
                if sequence > last_sequence:
                    last_sequence = sequence
                    last_sample_sequence = sample
                    stable_since = time.monotonic()
            time.sleep(min(0.002, max(0.0, pause_deadline - time.monotonic())))
        pause_confirmed = (time.monotonic() - stable_since >=
                           INPUT_COMPATIBILITY_RECOVERY_PAUSE_STABILITY_SECONDS)
        if reached_target_during_repause and pause_confirmed:
            current = latest_input_compatibility_video(collector)
            if current is None:
                raise smoke.SmokeBlocked(
                    "observations", "target BSV video callback disappeared while pausing")
            current_sequence = current.get("successful_video_sequence")
            recovery.update(
                status="paused", frame_advance_count=0,
                acknowledged_frame_count=current_sequence - start_sequence,
                checkpoint_after_guest_frame=current_sequence,
                frontend_paused_at_return=True,
                command_order=["PAUSE_TOGGLE", "PAUSE_TOGGLE"])
            return current
        if not pause_confirmed:
            recovery.update(status="failed", failure="video-did-not-pause-before-deadline")
            raise smoke.SmokeBlocked(
                "observations", "BSV video did not pause before the recovery deadline")

    stepped = 0
    last_video_sequence = last_sequence
    recovery["checkpoint_before_guest_frame"] = last_video_sequence
    try:
        while last_video_sequence < target:
            now = time.monotonic()
            left = target - last_video_sequence
            reserve = (
                left * INPUT_COMPATIBILITY_FRAMEADVANCE_RESERVE_SECONDS +
                INPUT_COMPATIBILITY_RECOVERY_CONFIRMATION_SECONDS +
                INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS)
            if owner.deadline - now < reserve:
                raise smoke.SmokeBlocked(
                    "observations", "fixed deadline expired during acknowledged frame recovery")
            if smoke.frontend_exited(owner.process):
                raise smoke.SmokeBlocked(
                    "observations", "frontend exited during acknowledged frame recovery")
            expected_sample = last_sample_sequence + 1
            if expected_sample > len(expected_masks):
                raise smoke.SmokeBlocked(
                    "observations", "frame recovery exceeded the fixed BSV prefix")
            collector.expect_mask(expected_masks[expected_sample - 1])
            owner.send("FRAMEADVANCE")
            recovery["frame_advance_count"] = stepped + 1
            step_deadline = min(
                owner.deadline - INPUT_COMPATIBILITY_RECOVERY_QUIT_RESERVE_SECONDS,
                time.monotonic() + INPUT_COMPATIBILITY_RECOVERY_STEP_TIMEOUT_SECONDS)
            while time.monotonic() < step_deadline:
                current = latest_input_compatibility_video(collector)
                if current is not None:
                    sequence = current.get("successful_video_sequence")
                    sample = current.get("sample_sequence")
                    if (type(sequence) is not int or sequence < last_video_sequence or
                            type(sample) is not int or sample < last_sample_sequence):
                        raise smoke.SmokeBlocked(
                            "observations", "input-compatibility video sequence moved backward")
                    validate_input_compatibility_video_prefix(
                        collector, expected_masks, min(sample, len(expected_masks)), smoke)
                    if sequence > last_video_sequence:
                        if sequence != last_video_sequence + 1 or sample != expected_sample:
                            raise smoke.SmokeBlocked(
                                "observations", "one FRAMEADVANCE produced an unexpected video count")
                        if current.get("sampled_mask") != expected_masks[expected_sample - 1]:
                            raise smoke.SmokeBlocked(
                                "input", "FRAMEADVANCE sampled a different fixed BSV mask")
                        last_video_sequence = sequence
                        last_sample_sequence = sample
                        stepped += 1
                        recovery["acknowledged_frame_count"] = stepped
                        break
                if smoke.frontend_exited(owner.process):
                    raise smoke.SmokeBlocked(
                        "observations", "frontend exited during FRAMEADVANCE acknowledgment")
                time.sleep(min(0.002, max(0.0, step_deadline - time.monotonic())))
            else:
                raise smoke.SmokeBlocked(
                    "observations", "FRAMEADVANCE had no matching video acknowledgment")
        owner.send("PAUSE_TOGGLE")
    except Exception as error:
        recovery.update(
            status="failed", checkpoint_after_guest_frame=last_video_sequence,
            failure=type(error).__name__, detail=str(error).splitlines()[0][:256])
        raise

    recovery.update(
        status="recovered", checkpoint_after_guest_frame=last_video_sequence,
        frontend_paused_at_return=False,
        command_order=(["PAUSE_TOGGLE"] * toggle_count +
                       ["FRAMEADVANCE x N", "PAUSE_TOGGLE"]),
        all_frame_advances_acknowledged=True,
        all_sampled_masks_matched=True)
    current = latest_input_compatibility_video(collector)
    if current is None or current.get("successful_video_sequence") != target:
        raise smoke.SmokeBlocked(
            "observations", "recovered BSV video target was not retained")
    return current

def run_input_compatibility(manifest: dict[str, object], output: Path,
                            smoke) -> dict[str, object]:
    """Prove process-local dual-port BSV, state transport, and a fresh suffix."""
    receipt_path = output / INPUT_COMPAT_RECEIPT_NAME
    report_path = output / "input-compatibility-report.json"
    if any(path.exists() or path.is_symlink() for path in (receipt_path, report_path)):
        raise QualificationError("receipt", "input-compatibility-output-already-exists")

    invocation_id = uuid.uuid4().hex[:32]
    selector_binding = manifest.get("_selector_parent_binding")
    selector_receipt = (selector_binding.get("receipt")
                        if isinstance(selector_binding, dict) else None)
    selector_inputs = (selector_receipt.get("selector_inputs")
                       if isinstance(selector_receipt, dict) else None)
    schedule = input_compatibility_schedule(selector_inputs)
    source_identity = input_compatibility_source_identity(manifest)
    prepared = prepare_invocation(manifest, output, smoke, allow_current_code=True)
    if prepared.get("importer_sha256") != source_identity["importer_sha256"]:
        raise QualificationError("identity", "input-compatibility-importer-identity-invalid")
    route_args = argparse.Namespace(
        retroarch=prepared["frontend_identity"].get("bundle_path") or find_retroarch_bundle(),
        core=Path(prepared["core"]), content=Path(prepared["game"]),
        observed_core=Path(prepared["core"]), system_bios=Path(prepared["bios"]),
        comparison_bundle=Path(prepared["comparison"]), content_route="zip",
        timeout=120, child_pid_file=None, report=report_path,
        continuation_route="private-state", phase09_fresh_state_scene=schedule,
    )
    if not route_args.retroarch.is_dir():
        route_args.retroarch = find_retroarch_bundle()

    def create_owner(work: Path, *, core: Path, invocation: str,
                     replay_file: Path | None = None,
                     require_guest_ready: bool = True):
        if work.exists() or work.is_symlink():
            raise QualificationError("preflight", "input-compatibility-process-work-not-fresh")
        work.mkdir(mode=0o700)
        savefiles = work / "savefiles"
        savefiles.mkdir(mode=0o700)
        system, _bios_copy, bios_digest = smoke.prepare_zip_frontend_inputs(
            work, Path(prepared["game"]), Path(prepared["bios"]))
        if bios_digest != manifest["bios_zip"]["sha256"]:
            raise QualificationError("identity", "input-compatibility-bios-copy-mismatch")
        config, _captures = smoke._continuation_work_tree(
            work, savefiles, state_route=True, autosave_interval=0,
            system_directory=system)
        process_args = argparse.Namespace(
            retroarch=route_args.retroarch, core=core,
            content=Path(prepared["game"]), observed_core=core,
            system_bios=Path(prepared["bios"]),
            comparison_bundle=Path(prepared["comparison"]), content_route="zip",
            timeout=120, child_pid_file=None,
        )
        executable, checked_core, checked_game, identity = smoke.validate_inputs(process_args)
        if checked_core != core.resolve(strict=True) or checked_game != Path(prepared["game"]).resolve(strict=True):
            raise QualificationError("identity", "input-compatibility-frontend-input-mismatch")
        digest = sha256_file(core, 128 * 1024 * 1024)[0]
        owner = smoke.OwnedContinuationFrontend(
            process_args, executable=executable, content=checked_game,
            observed_core=core, identity=identity, config=config,
            log=work / "retroarch.log", process_log=work / "process-output.log",
            observed_digest=digest, witness=Path(manifest["witness"]["resolved_path"]),
            witness_digest=sha256_file(Path(manifest["witness"]["resolved_path"]),
                                       4 * 1024 * 1024)[0],
            content_digest=sha256_file(checked_game, 80 * 1024 * 1024)[0],
            core=core, failure_root=work, process_local=True,
            replay_file=replay_file, require_guest_ready=require_guest_ready,
            frame_limit=MAX_FRONTEND_FRAMES,
        )
        collector = smoke.MVSObservationCollector(None, work / "retroarch.log", invocation)
        return owner, collector, identity, work

    report: dict[str, object] = {
        "schema": INPUT_COMPAT_RECEIPT_SCHEMA,
        "mode": "input-compatibility-report", "status": "running",
        "invocation_id": invocation_id, "source_identity": source_identity,
        "selector_provenance": {
            "parent_receipt_sha256": _canonical_private_digest(selector_receipt),
            "selector_inputs": selector_inputs,
        },
        "schedule": schedule,
        "frontend_build": {"version": None, "version_probe": "stdin VERSION",
                           "expected_version": EXPECTED_FRONTEND_VERSION,
                           "bsv_playback_proven": False, "slot_command_proven": False,
                           "frame_limit": MAX_FRONTEND_FRAMES},
        "production_control": {"unloaded": False, "process_local": True},
        "prefix": {"all_samples_match": False,
                   "expected_sample_count": len(schedule["prefix_masks"]) + 1},
        "exporter": {"reaped": False,
                     "replay_halted_before_next_guest_frame": False},
        "importer": {"fresh_process": False, "state_load_completed": False},
        "suffix": {"all_samples_match": False, "independent_outputs_match": False},
        "raw_files": [], "failure": None,
    }
    owners = []
    child_pids: list[int] = []
    final_receipt: dict[str, object] | None = None
    try:
        if not isinstance(selector_receipt, dict):
            raise QualificationError("preflight", "input-compatibility-selector-parent-unavailable")
        if not isinstance(schedule.get("masks"), list):
            raise QualificationError("schedule", "input-compatibility-schedule-unavailable")
        expected_prefix = list(schedule["masks"][:int(schedule["capture_frame"]) + 1])
        if len(expected_prefix) != len(schedule["prefix_masks"]) + 1:
            raise QualificationError("schedule", "input-compatibility-prefix-length-invalid")
        playback_masks = expected_prefix + [32]
        capture_sequence = len(expected_prefix)
        pause_target = max(
            1, capture_sequence - INPUT_COMPATIBILITY_PAUSE_LEAD_FRAMES)
        # Dense L3 observations are bounded to the two fixed orchestration
        # checkpoints. The pause window lets the exporter confirm the exact
        # pre-capture frame before PAUSE_TOGGLE; the capture window covers the
        # neutral save frame and the halt sentinel. Per-frame audio rows still
        # carry every sampled input, so the frame-advance, state, suffix and
        # independent-process predicates are unchanged. See 9e5ab6ad: one V row
        # is now emitted per dense frame, so the full-prefix range would exceed
        # the fixed 1024-record budget.
        dense_ranges = smoke._bounded_replay_dense_ranges(
            [{"successful_video_sequence": pause_target}],
            origin=1, replay_length=len(playback_masks),
            capture_frames=[capture_sequence - 1])
        dense_frames = sum(last - first + 1 for first, last in dense_ranges)
        progression_recovery: dict[str, object] = {
            "status": "not-needed",
            "target_guest_frame": pause_target,
            "frame_advance_count": 0, "acknowledged_frame_count": 0,
        }
        report["prefix"]["progression_recovery"] = progression_recovery
        mask_change_count = sum(
            before != after for before, after in zip(playback_masks, playback_masks[1:]))
        observation_record_upper_bound = input_compatibility_observation_record_upper_bound(
            len(playback_masks), mask_change_count, dense_frames)
        observation_record_limit = getattr(smoke, "MVS_OBSERVATION_LIMIT", None)
        if (observation_record_limit != INPUT_COMPATIBILITY_OBSERVATION_RECORD_LIMIT or
                observation_record_upper_bound is None or
                observation_record_upper_bound > observation_record_limit):
            raise QualificationError(
                "preflight", "input-compatibility-observation-budget-insufficient")
        report["exporter"].update(
            observation_record_upper_bound=observation_record_upper_bound,
            observation_record_limit=observation_record_limit,
        )
        root = Path(prepared["work"])
        ordinary_core = Path(manifest["core"]["resolved_path"])
        control_work = root / "production-control"
        control_owner, control_collector, control_identity, _ = create_owner(
            control_work, core=ordinary_core, invocation=invocation_id + "-control",
            require_guest_ready=False)
        owners.append(control_owner)
        control_owner.start()
        if control_owner.version != EXPECTED_FRONTEND_VERSION:
            raise smoke.SmokeBlocked("identity", "pinned frontend VERSION did not match")
        report["frontend_build"]["version"] = control_owner.version
        report["frontend_build"]["executable_sha256"] = control_identity.get(
            "retroarch_executable_sha256")
        # The ordinary production core intentionally has no detailed observer
        # wrapper. Its 120-frame checkpoint proves it entered the run loop
        # before this input-free process-local unload control.
        if control_owner.process is None:
            raise smoke.SmokeBlocked(
                "launch", "ordinary production core did not start")
        production_checkpoint = wait_for_input_compatibility_production_checkpoint(
            control_owner, smoke, report["production_control"])
        report["production_control"].update(
            video_checkpoint_guest_frame=production_checkpoint,
            command_trace=list(control_owner.command_trace),
            ordinary_core_sha256=control_identity.get("core_sha256"),
        )
        if control_owner.quit(8.0) != 0:
            raise smoke.SmokeBlocked("unload", "ordinary-core process-local control did not exit cleanly")
        report["production_control"].update(
            unloaded=True, process_local=True,
            command_trace=list(control_owner.command_trace),
        )

        prefix_replay = root / "input-prefix.bsv"
        prefix_bytes = smoke.mvs_input_replay_bytes(
            playback_masks, dense_ranges=dense_ranges,
            force_two_ports=True)
        smoke.write_private_bytes(prefix_replay, prefix_bytes, 2 * 1024 * 1024)
        export_work = root / "exporter"
        export_owner, export_collector, export_identity, _ = create_owner(
            export_work, core=Path(prepared["core"]),
            invocation=invocation_id + "-exporter", replay_file=prefix_replay)
        owners.append(export_owner)
        export_owner.start()
        if export_owner.version != EXPECTED_FRONTEND_VERSION:
            raise smoke.SmokeBlocked("identity", "pinned exporter VERSION did not match")
        if (export_identity.get("retroarch_executable_sha256") !=
                manifest["frontend"]["executable_sha256"] or
                export_identity.get("core_sha256") != manifest["observed_core"]["sha256"]):
            raise QualificationError("identity", "input-compatibility-exporter-identity-mismatch")
        export_owner.ready(invocation_id + "-exporter")
        if export_owner.process is None:
            raise smoke.SmokeBlocked("launch", "input-compatibility exporter did not start")
        export_collector.process = export_owner.process
        export_process = export_owner.process
        child_pids.append(export_process.pid)
        capture_sequence = len(expected_prefix)
        pause_checkpoint = max(
            1, capture_sequence - INPUT_COMPATIBILITY_PAUSE_LEAD_FRAMES)
        wait_for_input_compatibility_observed_video(
            export_owner, export_collector, smoke, pause_checkpoint,
            expected_prefix, progression_recovery)
        # Stop well before the capture row. The dense BSV prefix can otherwise
        # consume the neutral row and its sentinel while Python sends PAUSE.
        capture_pause_toggle_sent = send_input_compatibility_capture_pause_toggle(
            export_owner, progression_recovery)
        report["prefix"]["capture_pause_toggle_sent"] = capture_pause_toggle_sent
        export_audio_log = RouteAudioFrameLog()
        paused_rows = wait_for_input_compatibility_pause(
            smoke, export_process, export_collector, export_owner.log,
            export_audio_log, export_owner.deadline)
        paused_at = len(paused_rows)
        if paused_at > capture_sequence:
            raise smoke.SmokeBlocked(
                "input", f"process-local pause stopped at frame {paused_at}, "
                f"after capture frame {capture_sequence}")
        if ([row["sampled_mask"] for row in paused_rows[:paused_at]] !=
                expected_prefix[:paused_at]):
            raise smoke.SmokeBlocked(
                "input", "per-frame input diverged before the neutral capture row")
        frame_advance_steps = 0
        while paused_at < capture_sequence:
            previous = paused_at
            send_frame_control_command(smoke, export_process, "FRAMEADVANCE")
            step_deadline = min(export_owner.deadline, time.monotonic() + 2.0)
            advanced_rows = wait_rows(
                smoke, export_owner.log, export_process, export_collector,
                previous + 1, step_deadline, export_audio_log)
            if (len(advanced_rows) != previous + 1 or
                    advanced_rows[-1].get("sequence") != previous + 1 or
                    advanced_rows[-1].get("sampled_mask") != expected_prefix[previous]):
                raise smoke.SmokeBlocked(
                    "input", "FRAMEADVANCE did not produce the next fixed prefix row")
            paused_rows = advanced_rows
            paused_at += 1
            frame_advance_steps += 1
        prefix_observations = list(export_collector.records)
        prefix_videos = [record for record in prefix_observations
                         if record.get("event_kind") == "V"]
        actual_prefix = smoke.sampled_mvs_masks(
            {"observations": prefix_observations,
             "invocation_id": export_collector.invocation_id}, capture_sequence,
            require_video_through_frame=False)
        frame_prefix = [row.get("sampled_mask") for row in paused_rows[:capture_sequence]]
        if (actual_prefix != expected_prefix or frame_prefix != expected_prefix or
                not prefix_videos):
            report["prefix"].update(
                sample_count=len(actual_prefix), actual_masks=actual_prefix,
                requested_masks=expected_prefix,
                per_frame_masks=frame_prefix,
                latest_observed_video_sequence=(
                    max(int(record["successful_video_sequence"])
                        for record in prefix_videos) if prefix_videos else None))
            raise smoke.SmokeBlocked("input", "two-port BSV samples differ from the fixed selector schedule")
        report["frontend_build"]["bsv_playback_proven"] = True
        report["prefix"].update(all_samples_match=True, sample_count=len(actual_prefix),
                                 invocation_id=export_collector.invocation_id,
                                 actual_masks=actual_prefix,
                                 per_frame_masks=frame_prefix,
                                 video_callback_count=len(prefix_videos),
                                 latest_observed_video_sequence=max(
                                     int(record["successful_video_sequence"])
                                     for record in prefix_videos),
                                 dual_port=True, exact_order=True)

        # FRAMEADVANCE leaves RetroArch in a special pause path that skips later
        # hotkeys. Clear it and issue HALT/SAVE in one poll; the serializer marker
        # and first post-halt row prove the actual frame and stop boundary.
        report["exporter"].update(
            pause_command="PAUSE_TOGGLE", frame_advance_command="FRAMEADVANCE",
            paused_before_frame_advance=paused_at - frame_advance_steps,
            capture_frame_sequence=capture_sequence,
            frame_advance_steps=frame_advance_steps,
            pause_confirmed_by="stable per-frame core records",
            save_halt_command_sequence=[
                "PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE"],
        )
        capture_started_ns = time.time_ns()
        command_sequence = smoke.send_frontend_stdin_sequence(
            export_process, ("PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE"))
        if command_sequence.get("bytes_written") != len(
                b"PAUSE_TOGGLE\nHALT_REPLAY\nSAVE_STATE\n"):
            raise smoke.SmokeBlocked(
                "input", "frame-step save/halt command sequence was not fully written")
        save_deadline = min(
            export_owner.deadline,
            time.monotonic() + INPUT_COMPATIBILITY_SAVE_MARKER_TIMEOUT_SECONDS)
        smoke._wait_continuation_event_count(
            export_owner.log, "S", 1, export_process, save_deadline)
        state_path = export_work / "savestates" / f"{Path(prepared['game']).stem}.state"
        captured = smoke._wait_for_private_rastate(
            state_path, export_process, capture_started_ns,
            min(export_owner.deadline,
                time.monotonic() + INPUT_COMPATIBILITY_SAVE_MARKER_TIMEOUT_SECONDS))
        state_container = captured["container"]
        saved_mem = captured["mem"]
        if not isinstance(state_container, bytes) or not isinstance(saved_mem, bytes):
            raise smoke.SmokeBlocked("state-container", "exporter state file is incomplete")
        save_records = [record for record in smoke.continuation_marker_records(
            smoke.read_frontend_log(export_owner.log)) if record[0] == "S"]
        if len(save_records) != 1 or save_records[0][1][1] != len(expected_prefix):
            raise smoke.SmokeBlocked("state-container", "exported state missed the exact neutral capture frame")
        post_halt_rows = wait_rows(
            smoke, export_owner.log, export_process, export_collector,
            capture_sequence + 1,
            min(export_owner.deadline, time.monotonic() + 2.0),
            export_audio_log)
        sentinel_rows = post_halt_rows[capture_sequence:]
        if (not sentinel_rows or sentinel_rows[0].get("sequence") != capture_sequence + 1 or
                sentinel_rows[0].get("sampled_mask") != 0 or
                any(row.get("sampled_mask") != 0 for row in sentinel_rows)):
            raise smoke.SmokeBlocked("input", "HALT_REPLAY did not stop the next scheduled input")
        export_owner.send("PAUSE_TOGGLE")
        paused_after_halt = wait_for_input_compatibility_pause(
            smoke, export_process, export_collector, export_owner.log,
            export_audio_log, export_owner.deadline)
        if any(row.get("sampled_mask") != 0
               for row in paused_after_halt[capture_sequence:]):
            raise smoke.SmokeBlocked(
                "input", "input continued after replay halt sentinel")
        observed_videos = [record for record in export_collector.records
                           if record.get("event_kind") == "V"]
        latest_observed_video_sequence = (
            max(int(record["successful_video_sequence"])
                for record in observed_videos) if observed_videos else None)
        exporter_pid = export_process.pid
        exporter_exit = export_owner.quit(8.0)
        if exporter_exit != 0 or not smoke.frontend_exited(export_process):
            raise smoke.SmokeBlocked("unload", "input-compatibility exporter was not reaped")
        report["exporter"].update(
            reaped=True, replay_halted_before_next_guest_frame=True,
            save_completed_frame_sequence=save_records[0][1][1],
            halt_sentinel_frame_sequence=capture_sequence + 1,
            command_batch_bytes=command_sequence["bytes_written"],
            process_id=exporter_pid,
            state_container_sha256=hashlib.sha256(state_container).hexdigest(),
            native_state_sha256=hashlib.sha256(saved_mem).hexdigest(),
            halt_sentinel_sampled_neutral=True,
            latest_observed_video_sequence_at_exporter_shutdown=(
                latest_observed_video_sequence),
            exit_code=exporter_exit,
        )

        state_runner = phase09_independent_state_runner_path()
        state_runner_digest = sha256_file(state_runner, 64 * 1024 * 1024)[0]
        if state_runner_digest != source_identity["independent_state_runner_sha256"]:
            raise QualificationError(
                "identity", "input-compatibility-independent-state-runner-changed")
        reset_prefix = smoke.invoke_independent_reset_prefix_state(
            state_runner, Path(prepared["comparison"]), schedule, root)
        if sha256_file(state_runner, 64 * 1024 * 1024)[0] != state_runner_digest:
            raise QualificationError(
                "identity", "input-compatibility-independent-state-runner-changed")
        if reset_prefix.get("state_sha256") != hashlib.sha256(saved_mem).hexdigest():
            raise smoke.SmokeBlocked(
                "continuation-witness", "fresh BSV prefix state differs from the independent reset-prefix state")

        import_work = root / "importer"
        import_owner, import_collector, import_identity, _ = create_owner(
            import_work, core=Path(prepared["core"]),
            invocation=invocation_id + "-importer")
        owners.append(import_owner)
        import_state = import_work / "savestates" / f"{Path(prepared['game']).stem}.state"
        smoke.write_private_bytes(import_state, state_container, smoke.RASTATE_MAX_BYTES)
        if smoke.read_private_regular_file(import_state, smoke.RASTATE_MAX_BYTES) != state_container:
            raise smoke.SmokeBlocked("state-container", "fresh importer state copy changed")
        import_owner.start()
        if import_owner.version != EXPECTED_FRONTEND_VERSION:
            raise smoke.SmokeBlocked("identity", "pinned importer VERSION did not match")
        if (import_identity != export_identity or
                import_identity.get("retroarch_executable_sha256") !=
                manifest["frontend"]["executable_sha256"] or
                import_identity.get("core_sha256") != manifest["observed_core"]["sha256"]):
            raise QualificationError("identity", "input-compatibility-importer-identity-mismatch")
        import_owner.ready(invocation_id + "-importer")
        if import_owner.process is None:
            raise smoke.SmokeBlocked("launch", "fresh process-local importer did not start")
        import_process = import_owner.process
        import_collector.process = import_process
        child_pids.append(import_process.pid)
        if importer_pid := import_process.pid:
            if importer_pid == exporter_pid or not smoke.frontend_exited(export_process):
                raise smoke.SmokeBlocked("unload", "importer did not follow a distinct reaped exporter")
        import_owner.send("PAUSE_TOGGLE")
        smoke._wait_for_paused_mvs_frontend(
            import_collector, import_process, import_owner.deadline)
        import_owner.send("LOAD_STATE")
        smoke._wait_continuation_event_count(
            import_owner.log, "R", 1, import_process, import_owner.deadline,
            poll_interval=0.001)
        restored_states = smoke.wait_for_continuation_restore_states(
            import_owner.log, 1, import_process, import_owner.deadline)
        restored_mem = restored_states[0]
        smoke.require_matching_frontend_mem(restored_mem, saved_mem)
        suffix_replay = import_work / "savestates" / f"{Path(prepared['game']).stem}.replay0"
        suffix_masks = list(schedule["suffix_masks"])
        suffix_replay_bytes = smoke.mvs_input_replay_bytes(
            [0, *suffix_masks], dense_from=2, dense_until=len(suffix_masks) + 1,
            force_two_ports=True)
        smoke.write_private_bytes(suffix_replay, suffix_replay_bytes, 2 * 1024 * 1024)
        play_offset = len(smoke.read_frontend_log(import_owner.process_log))
        import_owner.send("PLAY_REPLAY_SLOT 0")
        reply = smoke.wait_for_frontend_stdin_reply(
            import_owner.process_log, command="PLAY_REPLAY_SLOT 0",
            previous_size=play_offset, process=import_process,
            deadline=import_owner.deadline)
        if reply != "PLAY_REPLAY_SLOT 0":
            raise smoke.SmokeBlocked("input", "pinned frontend did not acknowledge replay slot zero")
        report["frontend_build"]["slot_command_proven"] = True
        import_owner.send("PAUSE_TOGGLE")
        smoke.wait_for_continuation_frame(
            import_owner.log, len(suffix_masks), import_process, import_owner.deadline)
        observed = smoke.parse_continuation_observations(
            smoke.read_frontend_log(import_owner.log))
        observed_masks = [frame["input_mask"] for frame in observed["frames"]]
        if observed_masks != suffix_masks:
            report["suffix"].update(
                actual_masks=observed_masks, requested_masks=suffix_masks,
                sample_count=len(observed_masks), replay_slot_reply=reply)
            raise smoke.SmokeBlocked("input", "fresh replay-slot suffix samples differ from the fixed schedule")
        suffix_witness = smoke.invoke_frontend_native_witness(
            state_runner, Path(prepared["comparison"]),
            restored_mem, observed, import_work, "input-compatibility")
        suffix_comparison = suffix_witness.get("comparison")
        reset_prefix_output_witness = smoke.invoke_frontend_native_witness(
            state_runner, Path(prepared["comparison"]), reset_prefix["state"],
            observed, import_work, "input-compatibility-reset-prefix")
        reset_prefix_comparison = reset_prefix_output_witness.get("comparison")
        if sha256_file(state_runner, 64 * 1024 * 1024)[0] != state_runner_digest:
            raise QualificationError(
                "identity", "input-compatibility-independent-state-runner-changed")
        independent_trace_matches = input_compatibility_native_witnesses_match(
            suffix_witness, reset_prefix_output_witness)
        if not independent_trace_matches:
            raise smoke.SmokeBlocked(
                "continuation-witness", "actual fresh suffix outputs differ from independent reset-prefix outputs")
        report["importer"].update(
            fresh_process=True, state_load_completed=True,
            process_id=import_process.pid, replay_slot_reply=reply,
            restore_state_sha256=hashlib.sha256(restored_mem).hexdigest(),
            command_trace=list(import_owner.command_trace),
        )
        report["suffix"].update(
            all_samples_match=True, independent_outputs_match=True,
            actual_masks=observed_masks, requested_masks=suffix_masks,
            replay_slot_reply=reply,
            callback_comparison=suffix_comparison,
            native_trace_sha256=suffix_witness["trace_sha256"],
            reset_prefix_trace_sha256=reset_prefix_output_witness["trace_sha256"],
            reset_prefix_state_trace_sha256=reset_prefix["trace_sha256"],
            reset_prefix_callback_comparison=reset_prefix_comparison,
            reset_prefix_state_runner_sha256=state_runner_digest,
            state_sha256=hashlib.sha256(restored_mem).hexdigest(),
        )
        import_exit = import_owner.quit(8.0)
        if import_exit != 0:
            raise smoke.SmokeBlocked("unload", "fresh importer did not exit cleanly")
        report["status"] = "pass"
    except QualificationError as error:
        report.update(status="blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail",
                      failure={"stage": error.stage, "reason": error.reason})
    except smoke.SmokeBlocked as error:
        failure = {
            "stage": error.stage,
            "reason": "input-compatibility-route-" + error.stage,
            "detail": str(error).splitlines()[0][:256],
        }
        diagnostic = getattr(error, "diagnostic", None)
        if isinstance(diagnostic, dict):
            failure["diagnostic"] = diagnostic
        report.update(status="blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail",
                      failure=failure)
    except Exception as error:
        report.update(status="fail", failure={
            "stage": "internal", "reason": "input-compatibility-route-error-" + type(error).__name__})
    finally:
        for owner in reversed(owners):
            try:
                owner.cleanup(preserve=True)
            except Exception:
                pass
        raw_files = []
        for relative in (
                "work-" + str(prepared["invocation"]) + "/production-control/process-output.log",
                "work-" + str(prepared["invocation"]) + "/production-control/retroarch.log",
                "work-" + str(prepared["invocation"]) + "/exporter/process-output.log",
                "work-" + str(prepared["invocation"]) + "/exporter/retroarch.log",
                "work-" + str(prepared["invocation"]) + "/input-prefix.bsv",
                "work-" + str(prepared["invocation"]) + "/exporter/savestates/" +
                Path(prepared["game"]).stem + ".state",
                "work-" + str(prepared["invocation"]) + "/importer/savestates/" +
                Path(prepared["game"]).stem + ".replay0",
                "work-" + str(prepared["invocation"]) + "/importer/process-output.log",
                "work-" + str(prepared["invocation"]) + "/importer/retroarch.log",
        ):
            path = output / relative
            if path.exists() or path.is_symlink():
                try:
                    secure_private_compatibility_artifact(path)
                    payload = smoke.read_private_regular_file(path, 16 * 1024 * 1024)
                except (smoke.SmokeBlocked, QualificationError, OSError):
                    if report.get("status") == "pass":
                        report.update(
                            status="fail",
                            failure={"stage": "receipt",
                                     "reason": "input-compatibility-raw-file-not-private"})
                    continue
                raw_files.append({"path": relative, "bytes": len(payload),
                                  "sha256": hashlib.sha256(payload).hexdigest()})
        report["raw_files"] = raw_files
        report["completed_at_ns"] = time.time_ns()
        try:
            encoded_report = (json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n").encode()
            smoke.write_private_bytes(report_path, encoded_report, 2 * 1024 * 1024)
            report_digest = hashlib.sha256(encoded_report).hexdigest()
            receipt = {
                "schema": INPUT_COMPAT_RECEIPT_SCHEMA, "mode": "input-compatibility",
                "status": report.get("status", "fail"), "invocation_id": invocation_id,
                "source_identity": source_identity,
                "selector_provenance": report["selector_provenance"],
                "schedule": schedule, "frontend_build": report["frontend_build"],
                "production_control": report["production_control"],
                "prefix": report["prefix"], "exporter": report["exporter"],
                "importer": report["importer"], "suffix": report["suffix"],
                "raw_report_path": "input-compatibility-report.json",
                "raw_report_bytes": len(encoded_report), "raw_report_sha256": report_digest,
                "raw_files": raw_files, "failure": report.get("failure"),
                "completed_at_ns": report["completed_at_ns"],
            }
            write_receipt(receipt_path, receipt)
            validate_input_compatibility_receipt(manifest, output, smoke,
                                                  receipt_value=receipt)
            final_receipt = receipt
        except (QualificationError, OSError, smoke.SmokeBlocked) as error:
            if isinstance(error, QualificationError):
                raise
            raise QualificationError("receipt", "input-compatibility-receipt-retention-failed") from error
    if final_receipt is None:
        raise QualificationError("receipt", "input-compatibility-receipt-unavailable")
    return final_receipt


def public_input_compatibility_outcome(status: str) -> str:
    if status == "pass":
        return 'LB2_INPUT_COMPATIBILITY {"outcome":"pass"}'
    if status == "blocked_or_unknown":
        return 'LB2_INPUT_COMPATIBILITY {"outcome":"blocked_or_unknown"}'
    return 'LB2_INPUT_COMPATIBILITY {"outcome":"fail"}'


def nonempty_path_argument(value: str) -> Path:
    if not value:
        raise argparse.ArgumentTypeError("path must not be empty")
    return Path(value)


def isolated_build_directory_for_preset(preset_name: str,
                                        manifest: dict[str, object]) -> Path:
    """Resolve a CMake build preset and reject output dirs containing pinned cores."""
    try:
        presets = json.loads((ROOT / "CMakePresets.json").read_text(encoding="utf-8"))
        if presets.get("include"):
            raise ValueError("included presets are not resolved by the preflight")
        build_preset = next(
            item for item in presets["buildPresets"]
            if item.get("name") == preset_name)
        configure_name = build_preset["configurePreset"]
        configure_presets = {
            item.get("name"): item for item in presets["configurePresets"]
            if isinstance(item, dict) and isinstance(item.get("name"), str)
        }

        def inherited_presets(name: str, visiting: frozenset[str] = frozenset()
                              ) -> list[dict[str, object]]:
            if name in visiting:
                raise ValueError("cyclic configure preset inheritance")
            preset = configure_presets[name]
            parents = preset.get("inherits", [])
            if isinstance(parents, str):
                parents = [parents]
            if not isinstance(parents, list) or not all(
                    isinstance(parent, str) for parent in parents):
                raise TypeError("invalid configure preset inheritance")
            chain: list[dict[str, object]] = []
            for parent in parents:
                chain.extend(inherited_presets(parent, visiting | {name}))
            chain.append(preset)
            return chain

        configure_chain = inherited_presets(configure_name)
        for configure_preset in configure_chain:
            if configure_preset.get("toolchainFile"):
                raise QualificationError(
                    "preflight", "build-directory-overlaps-pinned-core")
            cache_variables = configure_preset.get("cacheVariables", {})
            environment = configure_preset.get("environment", {})
            if not isinstance(cache_variables, dict) or not isinstance(environment, dict):
                raise TypeError("invalid configure preset variables")
            for variable in (*cache_variables, *environment):
                if not isinstance(variable, str):
                    raise TypeError("invalid configure preset variable")
                upper_variable = variable.upper()
                if ("OUTPUT_DIRECTORY" in upper_variable or
                        upper_variable.endswith("_OUTPUT_PATH") or
                        upper_variable == "CMAKE_TOOLCHAIN_FILE" or
                        upper_variable.startswith("CMAKE_USER_MAKE_RULES_OVERRIDE") or
                        (upper_variable.startswith("CMAKE_PROJECT_") and
                         "_INCLUDE" in upper_variable)):
                    raise QualificationError(
                        "preflight", "build-directory-overlaps-pinned-core")

        configure_preset = configure_chain[-1]
        binary_dir = configure_preset["binaryDir"]
        if not isinstance(binary_dir, str):
            raise TypeError("binaryDir must be a string")
        binary_dir = binary_dir.replace("${sourceDir}", str(ROOT))
        if "$" in binary_dir:
            raise ValueError("unresolved CMake preset variable")
        candidate = Path(binary_dir)
        if not candidate.is_absolute():
            candidate = ROOT / candidate
        candidate = candidate.resolve(strict=False)
        build_root = (ROOT / "build").resolve(strict=False)
        candidate.relative_to(build_root)
    except (OSError, KeyError, StopIteration, TypeError, ValueError) as error:
        raise QualificationError("preflight", "isolated-build-preset-invalid") from error

    for key in ("core", "observed_core"):
        record = manifest.get(key)
        if not isinstance(record, dict) or not isinstance(record.get("resolved_path"), Path):
            raise QualificationError("preflight", "pinned-core-path-unavailable")
        core_directory = record["resolved_path"].resolve(strict=False).parent
        if (candidate == core_directory or candidate in core_directory.parents or
                core_directory in candidate.parents):
            raise QualificationError("preflight", "build-directory-overlaps-pinned-core")
    return candidate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("route", "selector-discovery", "audio",
                                           "continuation", "policies",
                                           "input-compatibility"), default="route")
    parser.add_argument("--input-manifest", type=nonempty_path_argument, required=True)
    parser.add_argument("--output-dir", type=nonempty_path_argument)
    parser.add_argument("--validate-receipt", action="store_true")
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--build-preset", type=nonempty_path_argument)
    args = parser.parse_args(argv)
    if args.preflight_only:
        if (args.mode != "input-compatibility" or args.validate_receipt or
                args.build_preset is None):
            parser.error("--preflight-only requires input-compatibility and --build-preset without --validate-receipt")
        try:
            manifest = load_manifest(args.input_manifest, None, allow_current_code=True)
            isolated_build_directory_for_preset(str(args.build_preset), manifest)
        except QualificationError as error:
            safe_reason = {
                "build-identity-mismatch": "core-identity-mismatch",
                "build-directory-overlaps-pinned-core": "unsafe-build-directory",
                "isolated-build-preset-invalid": "invalid-build-preset",
            }.get(error.reason, "manifest-preflight-failed")
            print('LB2_INPUT_COMPATIBILITY_PREFLIGHT ' + json.dumps(
                {"outcome": "fail", "reason": safe_reason}, separators=(",", ":")))
            return 1
        except Exception:
            print('LB2_INPUT_COMPATIBILITY_PREFLIGHT '
                  '{"outcome":"fail","reason":"unexpected-preflight-error"}')
            return 1
        print('LB2_INPUT_COMPATIBILITY_PREFLIGHT {"outcome":"pass"}')
        return 0
    if args.build_preset is not None:
        parser.error("--build-preset applies only with --preflight-only")
    if args.output_dir is None:
        parser.error("--output-dir is required unless --preflight-only is used")
    if args.validate_receipt and args.mode == "selector-discovery":
        parser.error("--validate-receipt does not apply to selector discovery")
    receipt_path_name = (DISCOVERY_RECEIPT_NAME if args.mode == "selector-discovery" else
                         AUDIO_RECEIPT_NAME if args.mode == "audio" else RECEIPT_NAME)
    if args.mode == "continuation":
        receipt_path_name = FRESH_CONTINUATION_RECEIPT_NAME
    elif args.mode == "policies":
        receipt_path_name = FRESH_POLICIES_RECEIPT_NAME
    elif args.mode == "input-compatibility":
        receipt_path_name = INPUT_COMPAT_RECEIPT_NAME
    manifest: dict[str, object] = {}
    try:
        output = require_private_output(args.output_dir, create=not args.validate_receipt)
        if args.mode == "input-compatibility":
            manifest = load_manifest(args.input_manifest, None, allow_current_code=True)
        else:
            manifest = load_manifest(args.input_manifest, output)
        if args.validate_receipt:
            if args.mode == "audio":
                receipt = validate_audio_receipt(manifest, output)
            elif args.mode in {"continuation", "policies"}:
                receipt = validate_fresh_state_receipt(manifest, output,
                                                       args.mode, load_smoke())
            elif args.mode == "input-compatibility":
                receipt = validate_input_compatibility_receipt(
                    manifest, output, load_smoke())
            else:
                receipt = validate_receipt(manifest, output)
        elif args.mode == "selector-discovery":
            receipt = run_route(manifest, output, load_smoke(), selector_discovery=True)
        elif args.mode == "audio":
            receipt = run_audio_qualification(manifest, output, load_smoke())
        elif args.mode in {"continuation", "policies"}:
            receipt = run_fresh_state_qualification(
                manifest, output, load_smoke(), args.mode)
        elif args.mode == "input-compatibility":
            receipt = run_input_compatibility(manifest, output, load_smoke())
        else:
            receipt = run_route(manifest, output, load_smoke())
        status = str(receipt.get("status", "fail"))
    except QualificationError as error:
        status = "blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"
        if not args.validate_receipt:
            # Execution failures are retained privately; no-launch validation is read-only.
            try:
                output = require_private_output(args.output_dir)
                path = output / receipt_path_name
                if not path.exists() and not path.is_symlink():
                    write_receipt(path, {
                        "schema": (INPUT_COMPAT_RECEIPT_SCHEMA if args.mode == "input-compatibility" else
                                   DISCOVERY_RECEIPT_SCHEMA if args.mode == "selector-discovery" else
                                   AUDIO_RECEIPT_SCHEMA if args.mode == "audio" else
                                   FRESH_STATE_RECEIPT_SCHEMA if args.mode in {"continuation", "policies"}
                                   else RECEIPT_SCHEMA),
                        "mode": args.mode, "status": status,
                        "failure": {"stage": error.stage, "reason": error.reason},
                        "fixed_target": {"player1": "Kaede", "opponent": "Moriya",
                                         "stage_policy": "ordinary-default",
                                         "guest_frame_ceiling": MAX_GUEST_FRAMES,
                                         "frontend_frame_ceiling": MAX_FRONTEND_FRAMES,
                                         "startup_ready_policy": STARTUP_READY_POLICY,
                                         "selector_sample_ack_policy": SELECTOR_SAMPLE_ACK_POLICY,
                                         "first_match_capture_policy": FIRST_MATCH_CAPTURE_POLICY,
                                         "active_round_readiness_policy":
                                             ACTIVE_ROUND_READINESS_POLICY,
                                         "selector_inputs": list(SELECTOR_MASKS),
                                         "active_inputs": list(ROUTE_MASKS)},
                        "identity": {"game_sha256": manifest.get("game_zip", {}).get("sha256"),
                                     "bios_sha256": manifest.get("bios_zip", {}).get("sha256")},
                        "completed_at_ns": time.time_ns()})
            except (QualificationError, OSError):
                pass
    except Exception as error:
        status = "fail"
        if not args.validate_receipt:
            try:
                output = require_private_output(args.output_dir)
                path = output / receipt_path_name
                if not path.exists() and not path.is_symlink():
                    write_receipt(path, {"schema": (INPUT_COMPAT_RECEIPT_SCHEMA
                                                      if args.mode == "input-compatibility" else
                                                      DISCOVERY_RECEIPT_SCHEMA
                                                      if args.mode == "selector-discovery" else
                                                      AUDIO_RECEIPT_SCHEMA if args.mode == "audio" else
                                                      FRESH_STATE_RECEIPT_SCHEMA
                                                      if args.mode in {"continuation", "policies"} else
                                                      RECEIPT_SCHEMA),
                                         "mode": args.mode,
                                         "status": status,
                                         "failure": {"stage": "internal",
                                                     "reason": "route-entry-error-" + type(error).__name__},
                                         "completed_at_ns": time.time_ns()})
            except (QualificationError, OSError):
                pass
    print(public_input_compatibility_outcome(status)
          if args.mode == "input-compatibility" else
          public_discovery_outcome(status) if args.mode == "selector-discovery" else
          public_audio_outcome(status) if args.mode == "audio" else
          public_fresh_state_outcome(args.mode, status)
          if args.mode in {"continuation", "policies"} else public_outcome(status))
    return 0 if status in {"pass", "discovered"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
