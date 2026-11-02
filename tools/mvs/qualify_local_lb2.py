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
import time
import uuid

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_SCHEMA = "glueyneo.phase09.input-manifest.v7"
RECEIPT_SCHEMA = "glueyneo.phase09.lb2-route-receipt.v7"
DISCOVERY_RECEIPT_SCHEMA = "glueyneo.phase09.lb2-selector-discovery-receipt.v1"
MEDIA_ID = "mame-lastbld2-id-0243"
MAX_GUEST_FRAMES = 3600
ROUTE_MASKS = tuple([0x20] * 8 + [0] + [0x40] + [0] * 30)
AUDIO_WINDOW_FRAMES = 120
AUDIO_ACTION_FRAME = 10
AUDIO_POST_ACTION_FRAMES = 30
AUDIO_BLOCK_FRAMES = 30
AUDIO_SAMPLE_RATE_HZ = 48_000
AUDIO_PCM_FORMAT = "pcm_s16le_interleaved_stereo"
ACTIVE_INPUT_EVENT_SPECS = (("right_hold", 8), ("neutral_after_right", 1),
                            ("a_press", 1), ("neutral_release", 30))
SELECTOR_MASKS = (1, 0, 2, 0, 0x40, 0, 0x400, 0, 0x800, 0,
                  0x10000, 0, 0x40, 0)
SELECTOR_PHASES = ("credit", "credit-release", "p1-start", "p1-start-release",
                   "advance-how-to-play", "advance-how-to-play-release",
                   "coin2", "coin2-release", "p2-start", "p2-start-release",
                   "confirm-moriya", "confirm-moriya-release",
                   "confirm-kaede", "confirm-kaede-release")
DISCOVERY_SELECTOR_PHASES = SELECTOR_PHASES[:10]
DISCOVERY_SELECTOR_MASKS = SELECTOR_MASKS[:10]
MAX_SELECTOR_NEUTRAL_LAG_FRAMES = 8
MAX_LOG_BYTES = 16 * 1024 * 1024
MAX_MAIN_CPU_FAULT_LINE_BYTES = 512
MAX_ROUTE_SECONDS = 180.0
MAX_ROUTE_CAPTURES = 32
MAX_CAPTURE_BYTES = 8 * 1024 * 1024
MAX_CAPTURE_CLASSIFIER_LINE_BYTES = 24 * 1024
MAX_ACTIVE_OBSERVER_LINE_BYTES = 16 * 1024
MVS_INPUT_SUPPORTED_MASK = 0x000FFFFF
LB2_TITLE_SAMPLE_WIDTH = 64
LB2_TITLE_LOGO_HEIGHT = 32
LB2_TITLE_FOOTER_HEIGHT = 24
LB2_TITLE_SAMPLE_HEIGHT = LB2_TITLE_LOGO_HEIGHT + LB2_TITLE_FOOTER_HEIGHT
LB2_ACTIVE_SAMPLE_WIDTH = 128
LB2_ACTIVE_SAMPLE_HEIGHT = 24
RECEIPT_NAME = "lb2-route.json"
DISCOVERY_RECEIPT_NAME = "lb2-selector-discovery.json"
EXPECTED_FRONTEND_ID = "com.libretro.dist.RetroArch"
EXPECTED_FRONTEND_VERSION = "1.22.2"
CONFIGURATION_POLICY = "lb2-system-first-stdin-frame-step-v2"
FRAME_CONTROL_CONFIG_SHA256 = hashlib.sha256(
    b'network_cmd_enable = "false"\nstdin_cmd_enable = "true"\n').hexdigest()
STARTUP_READY_POLICY = "mvs-bios-title-demo-event-v1"
SELECTOR_SAMPLE_ACK_POLICY = "how-to-play-p2-join-moriya-kaede-confirm-one-frame-sampled-v4"
ROUTE_ID = "lb2-kaede-vs-moriya-right8-a1-neutral30-p2-join-v7"


class QualificationError(RuntimeError):
    def __init__(self, stage: str, reason: str):
        super().__init__(reason)
        self.stage = stage
        self.reason = reason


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
    if action_counts != omission_counts:
        raise QualificationError("audio", "matched-route-sample-counts-differ")

    def pcm_range(pcm: bytes, first_frame: int, end_frame: int) -> bytes:
        start = sum(action_counts[:first_frame]) * 4
        end = sum(action_counts[:end_frame]) * 4
        return pcm[start:end]

    prefix_frames = AUDIO_ACTION_FRAME - 1
    suffix_first = AUDIO_ACTION_FRAME
    suffix_end = AUDIO_ACTION_FRAME + AUDIO_POST_ACTION_FRAMES
    action_prefix = pcm_range(action_pcm, 0, prefix_frames)
    omission_prefix = pcm_range(omission_pcm, 0, prefix_frames)
    action_suffix = pcm_range(action_pcm, suffix_first, suffix_end)
    omission_suffix = pcm_range(omission_pcm, suffix_first, suffix_end)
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
    for label, pcm in (("action", action_pcm), ("omission", omission_pcm)):
        blocks = []
        for index in range(0, AUDIO_WINDOW_FRAMES, AUDIO_BLOCK_FRAMES):
            block = pcm_range(pcm, index, index + AUDIO_BLOCK_FRAMES)
            stats = _pcm_metrics(block)
            if stats["nonzero_samples"] == 0:
                raise QualificationError("audio", "active-match-music-block-is-empty")
            stats.update(guest_frame_start=index + 1,
                         guest_frame_end=index + AUDIO_BLOCK_FRAMES)
            blocks.append(stats)
        run_stats[label] = {"sample_frames": sum(action_counts),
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
        "prefix_guest_frames": prefix_frames,
        "pre_action_prefix_equal": True,
        "pre_action_prefix_sha256": hashlib.sha256(action_prefix).hexdigest(),
        "post_action_guest_frames": AUDIO_POST_ACTION_FRAMES,
        "post_action_suffix_differs": True,
        "action_suffix": action_suffix_metrics,
        "omission_suffix": omission_suffix_metrics,
        "music_blocks": block_pairs, "runs": run_stats,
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
                info.st_mode & 0o077 or
                (hasattr(os, "getuid") and info.st_uid != os.getuid())):
            raise QualificationError("preflight", "private-directory-permissions-rejected")
        if current == boundary:
            break
        if boundary not in current.parents:
            raise QualificationError("preflight", "private-path-outside-local")
        current = current.parent


def load_manifest(path: Path, output_dir: Path | None = None) -> dict[str, object]:
    reject_symlink_components(path)
    require_private_directory_chain(path.parent)
    if not ignored_path(path):
        raise QualificationError("preflight", "input-manifest-must-be-ignored")
    try:
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077 or
                (hasattr(os, "getuid") and info.st_uid != os.getuid()) or
                info.st_size > 64 * 1024):
            raise QualificationError("preflight", "input-manifest-permissions-rejected")
        value = json.loads(path.read_text(encoding="utf-8"))
    except QualificationError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise QualificationError("preflight", "input-manifest-invalid") from error
    if (not isinstance(value, dict) or
            set(value) != {"schema", "selected_media", "game_zip", "bios_zip",
                           "core", "observed_core", "witness", "route_tool", "frontend",
                           "configuration", "route", "output_dir", "bios_source"} or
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
        if digest != record["sha256"]:
            raise QualificationError("identity", "build-identity-mismatch")
        record["resolved_path"] = candidate.resolve(strict=True)
        if key in {"core", "observed_core"}:
            try:
                candidate.resolve(strict=True).relative_to(ROOT / "build" / "owned-debug")
            except (OSError, ValueError) as error:
                raise QualificationError("preflight", "build-artifact-path-rejected") from error
        else:
            expected = (ROOT / ("tests/libretro/retroarch_smoke.py" if key == "witness"
                                else "tools/mvs/qualify_local_lb2.py")).resolve(strict=True)
            if candidate.resolve(strict=True) != expected:
                raise QualificationError("preflight", "qualification-code-path-rejected")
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
            "startup_ready_policy": STARTUP_READY_POLICY,
            "selector_sample_ack_policy": SELECTOR_SAMPLE_ACK_POLICY,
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
    return value


def re_full_sha256(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(
        character in "0123456789abcdef" for character in value)


def require_private_output(path: Path) -> Path:
    reject_symlink_components(path)
    absolute = path.resolve(strict=False)
    require_private_directory_chain(absolute)
    try:
        absolute.relative_to(ROOT / "local" / "qualification" / "phase09")
    except ValueError as error:
        raise QualificationError("preflight", "output-directory-outside-private-workspace") from error
    if not ignored_path(absolute):
        raise QualificationError("preflight", "output-directory-must-be-ignored")
    absolute.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = absolute.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_mode & 0o077 or
            (hasattr(os, "getuid") and info.st_uid != os.getuid())):
        raise QualificationError("preflight", "output-directory-permissions-rejected")
    return absolute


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
                       smoke) -> dict[str, object]:
    invocation = uuid.uuid4().hex
    work = output / ("work-" + invocation)
    captures = work / "captures"
    cores = work / "cores"
    info_dir = work / "info"
    for directory in (work, captures, cores, info_dir):
        directory.mkdir(mode=0o700)
    game = Path(manifest["game_zip"]["resolved_path"])
    bios = Path(manifest["bios_zip"]["resolved_path"])
    ordinary_core = Path(manifest["core"]["resolved_path"])
    source_core = Path(manifest["observed_core"]["resolved_path"])
    source_info = ROOT / "build/owned-debug/generated/glueyneo_libretro.info"
    importer = ROOT / "build/owned-debug/mvs_importer"
    if not source_core.is_file() or not source_info.is_file() or not importer.is_file():
        raise QualificationError("preflight", "current-observed-core-or-importer-unavailable")
    if sha256_file(ordinary_core, 128 * 1024 * 1024)[0] != manifest["core"]["sha256"]:
        raise QualificationError("identity", "ordinary-core-identity-mismatch")
    if sha256_file(source_core, 128 * 1024 * 1024)[0] != manifest["observed_core"]["sha256"]:
        raise QualificationError("identity", "observed-core-identity-mismatch")
    witness_path = ROOT / "tests/libretro/retroarch_smoke.py"
    if (Path(manifest["witness"]["resolved_path"]) != witness_path.resolve(strict=True) or
            sha256_file(witness_path, 4 * 1024 * 1024)[0] != manifest["witness"]["sha256"] or
            sha256_file(Path(manifest["route_tool"]["resolved_path"]), 4 * 1024 * 1024)[0] !=
            manifest["route_tool"]["sha256"]):
        raise QualificationError("identity", "qualification-code-identity-mismatch")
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
    config = smoke.write_frontend_config(
        work, captures, direct_log=True, system_directory=system_directory,
        null_audio=True)
    try:
        config_text = config.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise QualificationError("preflight", "frame-step-configuration-unavailable") from error
    updated_config = upsert_frontend_config_settings(config_text, {
        "config_save_on_exit": "false",
        "libretro_directory": str(cores),
        "libretro_info_path": str(info_dir),
        "savefile_directory": str(work),
        "savestate_directory": str(work),
        "input_exit_emulator": "escape",
        "input_enable_hotkey": "nul",
        "quit_press_twice": "false",
        "stdin_cmd_enable": "true",
        "network_cmd_enable": "false",
    })
    if updated_config is None:
        raise QualificationError("preflight", "frame-step-configuration-invalid")
    try:
        config.write_text(updated_config, encoding="utf-8")
    except OSError as error:
        raise QualificationError("preflight", "frame-step-configuration-unavailable") from error
    config_digest = sha256_file(config, 64 * 1024)[0]
    return {
        "invocation": invocation, "work": work, "captures": captures,
        "game": game, "bios": bios, "bios_copy": bios_copy,
        "comparison": comparison, "core": core, "info": info_path,
        "executable": executable, "frontend_identity": frontend_identity,
        "config": config, "config_sha256": config_digest,
        "game_sha256": manifest["game_zip"]["sha256"],
        "bios_sha256": manifest["bios_zip"]["sha256"],
        "core_sha256": sha256_file(core, 128 * 1024 * 1024)[0],
        "info_sha256": sha256_file(info_path, 16 * 1024)[0],
        "comparison_sha256": sha256_file(comparison, 80 * 1024 * 1024)[0],
        "witness_sha256": manifest["witness"]["sha256"],
        "route_tool_sha256": manifest["route_tool"]["sha256"],
        "ordinary_core_sha256": manifest["core"]["sha256"],
    }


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


def active_match_capture_evidence(capture_sha256: str) -> dict[str, object]:
    return {
        "left_player_name": "Kaede", "right_player_name": "Moriya",
        "center_timer": True, "paired_health_bars": True,
        "layout": "two-player-hud-v1", "capture_sha256": capture_sha256,
    }


def active_match_capture_evidence_valid(capture: dict[str, object]) -> bool:
    capture_sha256 = capture.get("sha256")
    evidence = capture.get("active_match_evidence")
    return (isinstance(capture_sha256, str) and len(capture_sha256) == 64 and
            isinstance(evidence, dict) and
            evidence == active_match_capture_evidence(capture_sha256))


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
          let left = resized(leftCrop, 6), let right = resized(rightCrop, 6),
          let timer = resized(timerCrop, 8) else { return "O|0|0|0" }
    let gap = 32
    let timerStart = left.width + gap
    let rightStart = timerStart + timer.width + gap
    let width = rightStart + right.width
    let height = max(left.height, max(timer.height, right.height))
    guard let context = CGContext(data: nil, width: width, height: height,
                                  bitsPerComponent: 8, bytesPerRow: 0,
                                  space: CGColorSpaceCreateDeviceRGB(),
                                  bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue |
                                      CGBitmapInfo.byteOrder32Big.rawValue) else { return "O|0|0|0" }
    context.setFillColor(CGColor(gray: 0, alpha: 1))
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    context.draw(left, in: CGRect(x: 0, y: (height - left.height) / 2,
                                  width: left.width, height: left.height))
    context.draw(timer, in: CGRect(x: timerStart, y: (height - timer.height) / 2,
                                   width: timer.width, height: timer.height))
    context.draw(right, in: CGRect(x: rightStart, y: (height - right.height) / 2,
                                   width: right.width, height: right.height))
    guard let montage = context.makeImage() else { return "O|0|0|0" }
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    do {
        try VNImageRequestHandler(cgImage: montage, options: [:]).perform([request])
    } catch {
        return "O|0|0|0"
    }
    var leftName = false
    var rightName = false
    var centerTimer = false
    for observation in request.results ?? [] {
        guard let candidate = observation.topCandidates(1).first else { continue }
        let value = normalized(candidate.string)
        let x = observation.boundingBox.midX * CGFloat(width)
        if x < CGFloat(left.width) && value.contains("kaede") {
            leftName = true
        } else if x >= CGFloat(rightStart) && value.contains("moriya") {
            rightName = true
        } else if x >= CGFloat(timerStart) && x < CGFloat(rightStart) &&
                    value.filter({ $0.isNumber }).count >= 2 {
            centerTimer = true
        }
    }
    return "O|" + (leftName ? "1" : "0") + "|" +
           (rightName ? "1" : "0") + "|" + (centerTimer ? "1" : "0")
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
    } else if operation == "O" {
        if cachedPath != path {
            cachedPath = path
            cachedImage = loadImage(path)
        }
        guard let image = cachedImage else {
            emit("O|0|0|0")
            continue
        }
        emit(recognizeNamesAndTimer(image))
    } else {
        emit("E")
    }
}
'''


class ActiveHUDObserver:
    """Keep a bounded image sampler alive through active-match polling."""
    def __init__(self, deadline: float):
        self.process: subprocess.Popen[str] | None = None
        try:
            self.process = subprocess.Popen(
                ["/usr/bin/swift", "-e", ACTIVE_HUD_OBSERVER_SWIFT],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, bufsize=1,
                env=smoke_environment())
        except (OSError, subprocess.SubprocessError) as error:
            raise QualificationError(
                "observations", "active-hud-observer-unavailable") from error
        route_time_remaining(deadline)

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
        return line.rstrip("\n")

    def classify(self, path: Path, deadline: float) -> tuple[
            str, str] | tuple[str, str, dict[str, object] | None]:
        try:
            path_text = str(path.resolve(strict=True))
        except OSError as error:
            raise QualificationError("video", "capture-copy-verification-failed") from error
        if any(character in path_text for character in "\r\n\t"):
            raise QualificationError("video", "capture-copy-verification-failed")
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
        ocr_reply = self._exchange("O\t" + path_text, deadline)
        fields = ocr_reply.split("|")
        if fields != ["O", "1", "1", "1"]:
            return "unknown", ""
        capture_sha256, _size = sha256_file(path, MAX_CAPTURE_BYTES)
        return ("active_match", "Kaede Moriya timer",
                active_match_capture_evidence(capture_sha256))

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
                     stage: str | None = None) -> tuple[str, str] | tuple[
                         str, str, dict[str, object] | None]:
    """Return a finite visual token and private recognized text."""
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
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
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

    prefix = b"glueyneo: MVS private first fault: "
    line = next((item for item in contents.splitlines()
                 if prefix in item), None)
    if line is None:
        return {"schema": unavailable["schema"], "status": "not-observed"}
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


def selector_input_evidence(phase: str, mask: int,
                            before: list[dict[str, object]],
                            after: list[dict[str, object]]) -> dict[str, object]:
    """Bind one selector input to its exact sampled frame after bounded neutral lag."""
    if (phase not in SELECTOR_PHASES or type(mask) is not int or
            SELECTOR_MASKS[SELECTOR_PHASES.index(phase)] != mask or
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


def run_frame_stepped_active_schedule(smoke, keys, collector, log: Path,
                                      process, deadline: float,
                                      audio_frame_log: RouteAudioFrameLog | None = None
                                      ) -> tuple[list[dict[str, object]], int, int, int]:
    """Pause once, then bind every frozen active-input mask to one guest frame."""
    route_time_remaining(deadline)
    try:
        collector.drain()
        collector.expect_mask(0)
        keys.set_mask(0)
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-input-posting-failed") from error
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
    start_index = len(rows)
    for mask in ROUTE_MASKS:
        rows = frame_step_mask_for_one_guest_frame(
            smoke, keys, collector, log, process, mask, deadline, audio_frame_log)
    if len(rows) - start_index != len(ROUTE_MASKS):
        raise QualificationError("schedule", "guest-frame-input-sequence-diverged")
    if [int(row["sampled_mask"]) for row in rows[start_index:]] != list(ROUTE_MASKS):
        raise QualificationError("schedule", "fixed-active-sequence-did-not-match")
    return rows, start_index, paused_guest_frame, latest_successful_video_sequence(collector)


def active_input_event_evidence(start_frame: int) -> list[dict[str, object]]:
    if type(start_frame) is not int or start_frame <= 0:
        raise QualificationError("schedule", "invalid-active-input-start-frame")
    events = []
    offset = 0
    for name, frames in ACTIVE_INPUT_EVENT_SPECS:
        masks = ROUTE_MASKS[offset:offset + frames]
        if len(masks) != frames or not masks or any(mask != masks[0] for mask in masks):
            raise QualificationError("schedule", "fixed-active-input-events-inconsistent")
        events.append({"event": name, "mask": masks[0], "frames": frames,
                       "guest_frame_start": start_frame + offset,
                       "guest_frame_end": start_frame + offset + frames - 1})
        offset += frames
    if offset != len(ROUTE_MASKS):
        raise QualificationError("schedule", "fixed-active-input-events-inconsistent")
    return events


def capture_file_identity(path: Path) -> tuple[int, int, int, int, int]:
    try:
        info = path.lstat()
    except OSError as error:
        raise QualificationError("video", "capture-copy-verification-failed") from error
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise QualificationError("video", "capture-copy-verification-failed")
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns,
            info.st_ctime_ns)


def request_paused_frame_screenshot(smoke, collector, captures: Path, process,
                                    deadline: float,
                                    expected_video_sequence: int,
                                    expected_guest_frame_sequence: int,
                                    audio_frame_log: RouteAudioFrameLog | None = None
                                    ) -> tuple[Path, dict[str, object]]:
    """Capture the cached post-exchange framebuffer without advancing the guest."""
    if (type(expected_video_sequence) is not int or expected_video_sequence <= 0 or
            type(expected_guest_frame_sequence) is not int or
            expected_guest_frame_sequence <= 0):
        raise QualificationError("video", "paused-frame-identity-unavailable")
    before_rows = read_route_rows(smoke, collector.log, audio_frame_log)
    if (not before_rows or before_rows[-1].get("sampled_mask") != 0 or
            before_rows[-1].get("sequence") != expected_guest_frame_sequence):
        raise QualificationError("schedule", "paused-frame-neutral-release-not-established")
    if latest_successful_video_sequence(collector) != expected_video_sequence:
        raise QualificationError("video", "paused-frame-identity-changed")
    prior = smoke.screenshot_snapshot(captures)
    send_frame_control_command(smoke, process, "SCREENSHOT")
    capture_deadline = min(deadline, time.monotonic() + 8.0)
    while time.monotonic() < capture_deadline:
        if smoke.frontend_exited(process):
            raise QualificationError("video", "frontend-exited-during-paused-screenshot")
        route_time_remaining(deadline)
        try:
            collector.drain()
        except smoke.SmokeBlocked as error:
            raise QualificationError(error.stage, "frontend-observation-invalid") from error
        current_rows = read_route_rows(smoke, collector.log, audio_frame_log)
        current_video_sequence = latest_successful_video_sequence(collector)
        if (current_rows != before_rows or
                current_video_sequence != expected_video_sequence):
            raise QualificationError("schedule", "guest-frame-advanced-during-paused-screenshot")
        fresh = smoke.select_active_scene_png(captures, prior)
        if fresh is not None:
            stored, digest = fresh
            route_time_remaining(deadline)
            try:
                collector.drain()
            except smoke.SmokeBlocked as error:
                raise QualificationError(error.stage,
                                         "frontend-observation-invalid") from error
            if (read_route_rows(smoke, collector.log, audio_frame_log) != before_rows or
                    latest_successful_video_sequence(collector) != expected_video_sequence):
                raise QualificationError("schedule", "guest-frame-advanced-during-paused-screenshot")
            return stored, {
                "capture_sha256": digest,
                "invocation_id": collector.invocation_id,
                "sampled_mask": 0,
                "guest_frame_sequence": expected_guest_frame_sequence,
                "sample_sequence_interval": [expected_guest_frame_sequence,
                                             expected_guest_frame_sequence],
                "successful_video_interval": [expected_video_sequence,
                                               expected_video_sequence],
                "exact_frame": "paused-after-fixed-active-input",
            }
        time.sleep(min(0.005, max(0.0, capture_deadline - time.monotonic())))
    raise QualificationError("video", "paused-frame-screenshot-timeout")


def take_capture(smoke, collector, keys, captures: Path, mask: int,
                 stage: str, deadline: float,
                 active_observer: ActiveHUDObserver | None = None,
                 paused_frame_video_sequence: int | None = None,
                 paused_frame_guest_sequence: int | None = None,
                 audio_frame_log: RouteAudioFrameLog | None = None
                 ) -> dict[str, object]:
    try:
        timeout = min(8.0, route_time_remaining(deadline))
        existing = [path for path in captures.iterdir() if path.is_file() and not path.is_symlink()]
        if len(existing) >= MAX_ROUTE_CAPTURES or sum(path.stat().st_size for path in existing) >= 64 * 1024 * 1024:
            raise QualificationError("video", "frontend-capture-budget-exhausted")
        capture_root = captures.resolve(strict=True)
        before_capture = {}
        for path in captures.iterdir():
            try:
                info = path.lstat()
            except OSError as error:
                raise QualificationError(
                    "video", "capture-copy-verification-failed") from error
            if stat.S_ISREG(info.st_mode):
                before_capture[path] = (
                    info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns,
                    info.st_ctime_ns)
        if paused_frame_video_sequence is None:
            stored, binding = smoke.request_active_scene_screenshot(
                collector, captures, mask, timeout=timeout,
                post_transition=lambda key, down: keys.post_key(key, down))
        else:
            if mask != 0:
                raise QualificationError("video", "paused-frame-capture-requires-neutral")
            stored, binding = request_paused_frame_screenshot(
                smoke, collector, captures, collector.process, deadline,
                paused_frame_video_sequence, paused_frame_guest_sequence,
                audio_frame_log)
        route_time_remaining(deadline)
        stored = Path(stored)
        if stored.resolve(strict=True).parent != capture_root:
            raise QualificationError("video", "capture-copy-verification-failed")
        stored_identity = capture_file_identity(stored)
        if stored_identity[2] > MAX_CAPTURE_BYTES:
            raise QualificationError("video", "frontend-capture-size-bound-exceeded")
        stored_bytes = stored.read_bytes()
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
        active_stages = {"first-match", "active-match-before-exchange",
                         "active-match-after-exchange"}
        if stage in active_stages and active_observer is None:
            raise QualificationError("observations", "active-hud-observer-required")
        if stage in active_stages:
            classification = active_observer.classify(stored, deadline)
        else:
            classification = classify_capture(stored, deadline, stage)
        token, recognized = classification[:2]
        capture_evidence = classification[2] if len(classification) == 3 else None
        route_time_remaining(deadline)
        capture = {"stage": stage, "token": token,
                   "relative_path": stored.relative_to(captures.parent).as_posix(),
                   "sha256": hashlib.sha256(stored.read_bytes()).hexdigest(),
                   "recognized_text": recognized, "binding": binding}
        if token == "two_player_character_select" and capture_evidence is not None:
            capture["selector_cursor_evidence"] = capture_evidence
        if token == "active_match" and capture_evidence is not None:
            capture["active_match_evidence"] = capture_evidence
        return capture
    except smoke.SmokeBlocked as error:
        if time.monotonic() >= deadline:
            raise QualificationError("timeout", "fixed-route-deadline-exceeded") from error
        # Preserve the bounded frontend helper's concrete cause in the private
        # receipt so a capture failure can be repaired from evidence. The
        # process stdout remains the fixed three-value public outcome.
        raise QualificationError(error.stage,
                                 "frontend-capture-failed: " + str(error)) from error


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


def run_route(manifest: dict[str, object], output: Path, smoke, *,
              selector_discovery: bool = False) -> dict[str, object]:
    receipt_path = output / (DISCOVERY_RECEIPT_NAME if selector_discovery
                             else RECEIPT_NAME)
    if receipt_path.exists() or receipt_path.is_symlink():
        raise QualificationError("receipt", "no-replace-receipt-already-exists")
    try:
        if sys.platform != "darwin":
            raise QualificationError("preflight", "actual-route-requires-macos")
        smoke.preflight_keyboard_posting()
        smoke.refuse_stacked_launch()
    except smoke.SmokeBlocked as error:
        raise QualificationError(error.stage, "frontend-preflight-blocked") from error
    prepared = prepare_invocation(manifest, output, smoke)
    work, captures = prepared["work"], prepared["captures"]
    log = work / "process-output.log"
    log.touch(mode=0o600)
    audio_frame_log = RouteAudioFrameLog()
    invocation = prepared["invocation"]
    process = None
    exit_code = None
    active_observer: ActiveHUDObserver | None = None
    attempt: dict[str, object] = {
        "schema": DISCOVERY_RECEIPT_SCHEMA if selector_discovery else RECEIPT_SCHEMA,
        "status": "running", "mode": "selector-discovery" if selector_discovery else "route",
        "invocation_id": invocation, "fixed_target": {
            "player1": "Kaede", "opponent": "Moriya",
            "stage_policy": "ordinary-default", "guest_frame_ceiling": MAX_GUEST_FRAMES,
            "startup_ready_policy": STARTUP_READY_POLICY,
            "selector_sample_ack_policy": SELECTOR_SAMPLE_ACK_POLICY,
            "selector_inputs": list(SELECTOR_MASKS), "active_inputs": list(ROUTE_MASKS)},
        "identity": {key: prepared[key] for key in (
            "game_sha256", "bios_sha256", "ordinary_core_sha256", "core_sha256",
            "witness_sha256", "route_tool_sha256", "info_sha256",
            "comparison_sha256", "config_sha256")},
        "captures": [], "startup_ready": None, "ordered_checkpoints": [],
        "selector_inputs": [], "active_input_rows": [],
        "active_input_start_frame": None, "active_input_frames": [],
        "active_input_events": [], "active_input_control": None,
    }
    deadline = 0.0
    command = [str(prepared["executable"]), "--verbose",
               f"--max-frames={MAX_GUEST_FRAMES}", "--no-patch",
               "--sram-mode=noload-nosave", "--config", str(prepared["config"]),
               "-L", str(prepared["core"]), str(prepared["game"])]
    frontend_environment = isolated_frontend_environment(work)
    with log.open("wb") as stream, smoke.BoundedFrontendLog(stream) as sink:
        collector = smoke.MVSObservationCollector(None, log, invocation)
        collector.log_guard = sink
        collector.expect_mask(0)
        keys = None
        try:
            smoke.refuse_stacked_launch()
            process = subprocess.Popen(
                command, cwd=ROOT, stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL, stderr=sink.writer,
                start_new_session=True, env=frontend_environment)
            process._glueyneo_stdin_commands = True
            process._glueyneo_command_trace = []
            sink.close_writer()
            collector.process = process
            deadline = time.monotonic() + MAX_ROUTE_SECONDS
            if smoke.running_retroarch_pids() != {process.pid}:
                raise QualificationError("pre-launch", "owned-frontend-process-set-changed")
            prepared["process_start"] = smoke._read_owned_process_start(process.pid)
            if not prepared["process_start"]:
                raise QualificationError("identity", "owned-frontend-process-start-unavailable")
            try:
                smoke.preflight_keyboard_posting(process=process)
                smoke.focus_owned_frontend(process)
            except smoke.SmokeBlocked as error:
                raise QualificationError(error.stage, "frontend-activation-blocked") from error
            keys = smoke.HeldMVSKeys(process)
            with keys:
                ready, rows = wait_for_mvs_startup_ready(
                    smoke, log, process, collector, deadline, audio_frame_log)
                attempt["startup_ready"] = ready
                attempt["ordered_checkpoints"].append("bios_title_demo_ready")
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[0], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[0], audio_frame_log=audio_frame_log)
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[1], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[1], audio_frame_log=audio_frame_log)
                title = None
                previous_count = -MAX_GUEST_FRAMES
                while len(rows) < MAX_GUEST_FRAMES:
                    route_time_remaining(deadline)
                    if smoke.frontend_exited(process):
                        raise QualificationError(
                            "guest", "frontend-exited-before-route-boundary")
                    if len(rows) - previous_count >= 60:
                        try:
                            collector.drain()
                        except smoke.SmokeBlocked as error:
                            raise QualificationError(error.stage,
                                                     "frontend-observation-invalid") from error
                        capture = take_capture(smoke, collector, keys, captures, 0,
                                               "startup-title", deadline)
                        attempt["captures"].append(capture)
                        if capture["token"] == "title":
                            title = capture
                            attempt["ordered_checkpoints"].append("title")
                            break
                        previous_count = len(read_route_rows(smoke, log, audio_frame_log))
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) > MAX_GUEST_FRAMES:
                        raise QualificationError("frames", "guest-frame-ceiling-exceeded")
                    time.sleep(0.01)
                if title is None:
                    raise QualificationError("selector", "title-checkpoint-not-reached")

                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[2], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[2], audio_frame_log=audio_frame_log)
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[3], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[3], audio_frame_log=audio_frame_log)
                tutorial = None
                while len(rows) < MAX_GUEST_FRAMES:
                    route_time_remaining(deadline)
                    capture = take_capture(smoke, collector, keys, captures, 0,
                                           "how-to-play", deadline)
                    attempt["captures"].append(capture)
                    if capture["token"] == "how_to_play":
                        tutorial = capture
                        attempt["ordered_checkpoints"].append("how_to_play_interstitial")
                        break
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(0.1)
                if tutorial is None:
                    raise QualificationError("selector", "how-to-play-interstitial-not-reached")

                # The first P1 action dismisses How To Play. The selector must
                # then produce a fresh screenshot before Kaede is confirmed.
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[4], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[4], audio_frame_log=audio_frame_log)
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[5], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[5], audio_frame_log=audio_frame_log)
                selection = None
                while len(rows) < MAX_GUEST_FRAMES:
                    route_time_remaining(deadline)
                    capture = take_capture(smoke, collector, keys, captures, 0,
                                           "character-selection", deadline)
                    attempt["captures"].append(capture)
                    if capture["token"] == "character_select":
                        selection = capture
                        attempt["ordered_checkpoints"].append("character_select")
                        break
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(0.1)
                if selection is None:
                    raise QualificationError("selector", "character-selection-checkpoint-not-reached")

                # Join P2 at the live selector. Coin2 and P2 Start are sampled
                # separately, with a fresh two-player capture before either
                # fighter is confirmed.
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[6], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[6], audio_frame_log=audio_frame_log)
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[7], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[7], audio_frame_log=audio_frame_log)
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[8], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[8], audio_frame_log=audio_frame_log)
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[9], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[9], audio_frame_log=audio_frame_log)
                two_player_selection = None
                while len(rows) < MAX_GUEST_FRAMES:
                    route_time_remaining(deadline)
                    capture = take_capture(smoke, collector, keys, captures, 0,
                                           "two-player-character-selection", deadline)
                    attempt["captures"].append(capture)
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
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(0.1)
                if two_player_selection is None:
                    raise QualificationError(
                        "selector", "two-player-selection-checkpoint-not-reached")

                # Confirm P2's default Moriya first, release the shared
                # RetroPad A line, and capture the still-waiting P1 selector.
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[10], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[10], audio_frame_log=audio_frame_log)
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[11], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[11], audio_frame_log=audio_frame_log)
                p2_confirmed = None
                while len(rows) < MAX_GUEST_FRAMES:
                    route_time_remaining(deadline)
                    capture = take_capture(smoke, collector, keys, captures, 0,
                                           "p2-confirmed-character-selection", deadline)
                    attempt["captures"].append(capture)
                    record_ability_prompt_checkpoint(attempt, capture)
                    if capture["token"] == "two_player_character_select":
                        p2_confirmed = capture
                        attempt["ordered_checkpoints"].append("p2_moriya_confirmed")
                        break
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(0.1)
                if p2_confirmed is None:
                    raise QualificationError(
                        "selector", "p2-confirmation-checkpoint-not-reached")

                # Only after the fresh post-P2-confirmation capture does P1
                # confirm the preselected Kaede.
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[12], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[12], audio_frame_log=audio_frame_log)
                rows = set_mask_for_frames(
                    smoke, keys, collector, log, process, SELECTOR_MASKS[13], 1,
                    deadline, evidence=attempt["selector_inputs"],
                    phase=SELECTOR_PHASES[13], audio_frame_log=audio_frame_log)
                attempt["ordered_checkpoints"].append("p1_kaede_confirmed")
                active_observer = ActiveHUDObserver(deadline)
                active = None
                while len(rows) < MAX_GUEST_FRAMES:
                    route_time_remaining(deadline)
                    capture = take_capture(smoke, collector, keys, captures, 0,
                                           "first-match", deadline,
                                           active_observer=active_observer)
                    attempt["captures"].append(capture)
                    record_ability_prompt_checkpoint(attempt, capture)
                    if (capture["token"] == "active_match" and
                            active_match_capture_evidence_valid(capture)):
                        active = capture
                        attempt["ordered_checkpoints"].append("first_match_moriya")
                        break
                    rows = read_route_rows(smoke, log, audio_frame_log)
                    if len(rows) + 2 >= MAX_GUEST_FRAMES:
                        break
                    time.sleep(0.1)
                if active is None:
                    raise QualificationError("selector", "fixed-kaede-moriya-match-not-reached")

                # The active-match checkpoint is itself the no-input baseline.
                # Reusing it avoids spending guest frames on a duplicate capture.
                baseline = active
                baseline["_path"] = str(captures.parent / baseline["relative_path"])
                matched_rows, active_origin, paused_guest_frame, paused_video_sequence = (
                    run_frame_stepped_active_schedule(
                        smoke, keys, collector, log, process, deadline,
                        audio_frame_log))
                attempt["active_input_rows"] = [
                    int(row["sampled_mask"])
                    for row in matched_rows[active_origin:active_origin + len(ROUTE_MASKS)]]
                attempt["active_input_start_frame"] = int(
                    matched_rows[active_origin]["sequence"])
                attempt["active_input_frames"] = [
                    int(row["sequence"])
                    for row in matched_rows[active_origin:active_origin + len(ROUTE_MASKS)]]
                attempt["active_input_events"] = active_input_event_evidence(
                    attempt["active_input_start_frame"])
                attempt["active_input_control"] = {
                    "transport": "private-stdin", "pause_command": "PAUSE_TOGGLE",
                    "pause_confirmed_guest_frame": paused_guest_frame,
                    "frame_advance_command": "FRAMEADVANCE",
                    "frame_advance_count": len(ROUTE_MASKS),
                    "capture_command": "SCREENSHOT",
                    "paused_capture_video_sequence": paused_video_sequence,
                    "paused_capture_guest_frame_sequence": int(
                        matched_rows[active_origin + len(ROUTE_MASKS) - 1]["sequence"]),
                    "network_control_enabled": False,
                }
                if attempt["active_input_rows"] != list(ROUTE_MASKS):
                    raise QualificationError("schedule", "fixed-active-sequence-did-not-match")
                after = take_capture(smoke, collector, keys, captures, 0,
                                     "active-match-after-exchange", deadline,
                                     active_observer=active_observer,
                                     paused_frame_video_sequence=paused_video_sequence,
                                     paused_frame_guest_sequence=int(
                                         matched_rows[active_origin + len(ROUTE_MASKS) - 1][
                                             "sequence"]),
                                     audio_frame_log=audio_frame_log)
                attempt["captures"].append(after)
                after["_path"] = str(captures.parent / after["relative_path"])
                attempt["visible_effect"] = visual_effect(baseline, after, smoke)
                attempt["guest_frames"] = len(read_route_rows(smoke, log, audio_frame_log))
                if not 1 <= attempt["guest_frames"] <= MAX_GUEST_FRAMES:
                    raise QualificationError("frames", "guest-frame-ceiling-exceeded")
                attempt["ordered_checkpoints"].append("movement_attack_release")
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
                    collector.drain()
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
                if (sha256_file(prepared["game"], 96 * 1024 * 1024)[0] != prepared["game_sha256"] or
                        sha256_file(prepared["bios"], 96 * 1024 * 1024)[0] != prepared["bios_sha256"] or
                        sha256_file(prepared["core"], 128 * 1024 * 1024)[0] != prepared["core_sha256"] or
                        sha256_file(prepared["info"], 16 * 1024)[0] != prepared["info_sha256"] or
                        sha256_file(prepared["config"], 64 * 1024)[0] != prepared["config_sha256"]):
                    raise QualificationError("identity", "route-input-identity-changed")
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
            attempt.update(status=("blocked_or_unknown" if error.stage in
                                  {"preflight", "pre-launch", "launch", "input", "interrupted"}
                                  else "fail"),
                           failure={"stage": error.stage, "reason": error.reason,
                                    "frontend_exit_code": exit_code})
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
            attempt.update(status=("blocked_or_unknown" if error.stage in
                                  {"preflight", "pre-launch", "launch", "input", "interrupted"}
                                  else "fail"),
                           failure={"stage": error.stage,
                                    "reason": "frontend-route-observation-blocked",
                                    "frontend_exit_code": exit_code})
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
            attempt.update(status="fail", failure={
                "stage": "internal", "reason": "route-execution-error-" + type(error).__name__,
                "frontend_exit_code": exit_code})
        finally:
            if active_observer is not None:
                active_observer.close()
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
    record_private_main_cpu_fault(attempt, log)
    if selector_discovery and attempt.get("status") == "discovered":
        validate_selector_discovery_contract(attempt)
    attempt["completed_at_ns"] = time.time_ns()
    write_receipt(receipt_path, attempt)
    return attempt


def validate_receipt(manifest: dict[str, object], output: Path) -> dict[str, object]:
    path = output / RECEIPT_NAME
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode) or info.st_mode & 0o077:
            raise QualificationError("receipt", "private-receipt-permissions-rejected")
        receipt = json.loads(path.read_text(encoding="utf-8"))
    except QualificationError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise QualificationError("receipt", "private-receipt-unavailable-or-invalid") from error
    return validate_receipt_record(manifest, output, receipt)


def validate_receipt_record(manifest: dict[str, object], output: Path,
                             receipt: object) -> dict[str, object]:
    """Validate a bounded receipt record against retained private evidence."""
    if not isinstance(receipt, dict):
        raise QualificationError("receipt", "private-route-receipt-did-not-pass-contract")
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
        "movement_attack_release",
    ]
    capture_pairs = ([(item.get("stage"), item.get("token")) for item in captures]
                     if isinstance(captures, list) and
                     all(isinstance(item, dict) for item in captures) else [])
    selector = receipt.get("selector_inputs")
    expected_selector = list(zip(SELECTOR_PHASES, SELECTOR_MASKS))
    selector_pairs = ([(item.get("phase"), item.get("mask")) for item in selector]
                      if isinstance(selector, list) and
                      all(isinstance(item, dict) for item in selector) else [])
    startup_ready = receipt.get("startup_ready")
    effect = receipt.get("visible_effect")
    frontend = receipt.get("frontend_identity")
    frame_count = receipt.get("guest_frames")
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
         if item != "ability_prompt_interstitial"] == expected_checkpoints and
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
                      7 <= len(captures) <= MAX_ROUTE_CAPTURES and
                      all(isinstance(item, dict) and
                          isinstance(item.get("relative_path"), str) and
                          not Path(item["relative_path"]).is_absolute() and
                          ".." not in Path(item["relative_path"]).parts and
                          re_full_sha256(item.get("sha256")) and
                          (item.get("stage") not in {
                              "two-player-character-selection",
                              "p2-confirmed-character-selection"} or
                           item.get("token") != "two_player_character_select" or
                           selector_cursor_evidence_valid(item)) and
                          (item.get("stage") not in {
                              "first-match", "active-match-before-exchange",
                              "active-match-after-exchange"} or
                           item.get("token") != "active_match" or
                           active_match_capture_evidence_valid(item))
                          for item in captures))
    invocation = receipt.get("invocation_id")
    if not isinstance(invocation, str) or len(invocation) != 32 or any(
            character not in "0123456789abcdef" for character in invocation):
        captures_valid = False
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

    active_interval = capture_interval(
        "first-match", "active_match", "sample_sequence_interval")
    active_video_interval = capture_interval(
        "first-match", "active_match", "successful_video_interval")
    selector_timeline_valid = False
    if (type(frame_count) is int and isinstance(selector, list) and
            len(selector) == len(SELECTOR_PHASES) and selector_pairs == expected_selector and
            all(isinstance(item, dict) and item.get("frames") == 1 and
                type(item.get("guest_frame_start")) is int and
                item.get("guest_frame_start") == item.get("guest_frame_end") and
                1 <= item["guest_frame_start"] <= frame_count for item in selector)):
        frame_indices = [item["guest_frame_start"] for item in selector]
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
        selector_timeline_valid = (
            all(previous < current for previous, current in
                zip(frame_indices, frame_indices[1:])) and
            isinstance(startup_ready, dict) and
            type(startup_ready.get("sample_sequence")) is int and
            frame_indices[0] > startup_ready["sample_sequence"] and
            title_interval is not None and title_interval[0] > frame_indices[1] and
            frame_indices[2] > title_interval[1] and
            tutorial_interval is not None and
            tutorial_interval[0] > frame_indices[3] and
            frame_indices[4] > tutorial_interval[1] and
            selection_interval is not None and
            selection_interval[0] > frame_indices[5] and
            frame_indices[6] > selection_interval[1] and
            two_player_interval is not None and
            two_player_interval[0] >= frame_indices[9] and
            frame_indices[10] > two_player_interval[1] and
            p2_confirmed_interval is not None and
            p2_confirmed_interval[0] >= frame_indices[11] and
            frame_indices[12] > p2_confirmed_interval[1] and
            active_interval is not None and active_interval[0] > frame_indices[13])
    active_input_frames = receipt.get("active_input_frames")
    active_input_start_frame = receipt.get("active_input_start_frame")
    active_input_events = receipt.get("active_input_events")
    active_input_control = receipt.get("active_input_control")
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
        len(active_input_frames) == len(ROUTE_MASKS) and
        all(type(frame) is int for frame in active_input_frames) and
        active_input_frames == list(range(
            active_input_start_frame,
            active_input_start_frame + len(ROUTE_MASKS))) and
        type(frame_count) is int and active_interval is not None and
        active_input_start_frame > active_interval[1] and
        active_input_frames[-1] <= frame_count and
        after_active_interval is not None)
    expected_active_input_events = (
        active_input_event_evidence(active_input_start_frame)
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
        active_interval is not None and
        active_input_control["pause_confirmed_guest_frame"] > active_interval[1] and
        1 <= active_input_control["pause_confirmed_guest_frame"] <
            active_input_start_frame and
        active_input_control.get("frame_advance_command") == "FRAMEADVANCE" and
        active_input_control.get("frame_advance_count") == len(ROUTE_MASKS) and
        active_input_control.get("capture_command") == "SCREENSHOT" and
        type(active_input_control.get("paused_capture_video_sequence")) is int and
        type(active_input_control.get("paused_capture_guest_frame_sequence")) is int and
        isinstance(active_input_frames, list) and active_input_frames and
        active_input_control["paused_capture_guest_frame_sequence"] == active_input_frames[-1] and
        after_active_interval is not None and
        after_active_interval == (
            active_input_control["paused_capture_guest_frame_sequence"],
            active_input_control["paused_capture_guest_frame_sequence"]) and
        after_active_video_interval == (
            active_input_control["paused_capture_video_sequence"],
            active_input_control["paused_capture_video_sequence"]) and
        isinstance(after_active_binding, dict) and
        after_active_binding.get("exact_frame") ==
            "paused-after-fixed-active-input" and
        after_active_binding.get("guest_frame_sequence") ==
            active_input_control["paused_capture_guest_frame_sequence"] and
        active_video_interval is not None and
        active_input_control["paused_capture_video_sequence"] > active_video_interval[1] and
        active_input_control.get("network_control_enabled") is False)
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
    if (receipt.get("schema") != RECEIPT_SCHEMA or receipt.get("mode") != "route" or
            receipt.get("status") != "pass" or not isinstance(target, dict) or
            target.get("player1") != "Kaede" or target.get("opponent") != "Moriya" or
            target.get("stage_policy") != "ordinary-default" or
            target.get("guest_frame_ceiling") != MAX_GUEST_FRAMES or
            target.get("startup_ready_policy") != STARTUP_READY_POLICY or
            target.get("selector_sample_ack_policy") != SELECTOR_SAMPLE_ACK_POLICY or
            target.get("selector_inputs") != list(SELECTOR_MASKS) or
            target.get("active_inputs") != list(ROUTE_MASKS) or not isinstance(identity, dict) or
            identity.get("game_sha256") != manifest["game_zip"]["sha256"] or
            identity.get("bios_sha256") != manifest["bios_zip"]["sha256"] or
            identity.get("ordinary_core_sha256") != manifest["core"]["sha256"] or
            identity.get("observed_core_sha256") != manifest["observed_core"]["sha256"] or
            identity.get("witness_sha256") != manifest["witness"]["sha256"] or
            identity.get("route_tool_sha256") != manifest["route_tool"]["sha256"] or
            not startup_ready_valid or
            not ordered_checkpoints_valid or
            receipt.get("active_input_rows") != list(ROUTE_MASKS) or
            not active_input_timeline_valid or
            not active_input_events_valid or
            not active_input_control_valid or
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
            type(frame_count) is not int or not len(ROUTE_MASKS) <= frame_count <= MAX_GUEST_FRAMES or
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
                "comparison_sha256", "config_sha256"):
        if not re_full_sha256(identity.get(key)):
            raise QualificationError("receipt", "private-route-receipt-identity-incomplete")
    return receipt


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


def nonempty_path_argument(value: str) -> Path:
    if not value:
        raise argparse.ArgumentTypeError("path must not be empty")
    return Path(value)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("route", "selector-discovery"), default="route")
    parser.add_argument("--input-manifest", type=nonempty_path_argument, required=True)
    parser.add_argument("--output-dir", type=nonempty_path_argument, required=True)
    parser.add_argument("--validate-receipt", action="store_true")
    args = parser.parse_args(argv)
    if args.validate_receipt and args.mode != "route":
        parser.error("--validate-receipt applies only to --mode route")
    receipt_path_name = (DISCOVERY_RECEIPT_NAME if args.mode == "selector-discovery"
                         else RECEIPT_NAME)
    try:
        output = require_private_output(args.output_dir)
        manifest = load_manifest(args.input_manifest, output)
        if args.validate_receipt:
            receipt = validate_receipt(manifest, output)
        elif args.mode == "selector-discovery":
            receipt = run_route(manifest, output, load_smoke(), selector_discovery=True)
        else:
            receipt = run_route(manifest, output, load_smoke())
        status = str(receipt.get("status", "fail"))
    except QualificationError as error:
        status = "blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"
        # Keep failure detail in the private receipt when possible; stdout is
        # deliberately only the fixed three-valued public outcome.
        try:
            output = require_private_output(args.output_dir)
            path = output / receipt_path_name
            if not path.exists() and not path.is_symlink():
                write_receipt(path, {
                    "schema": (DISCOVERY_RECEIPT_SCHEMA if args.mode == "selector-discovery"
                               else RECEIPT_SCHEMA),
                    "mode": args.mode, "status": status,
                    "failure": {"stage": error.stage, "reason": error.reason},
                    "fixed_target": {"player1": "Kaede", "opponent": "Moriya",
                                     "stage_policy": "ordinary-default",
                                     "guest_frame_ceiling": MAX_GUEST_FRAMES,
                                     "startup_ready_policy": STARTUP_READY_POLICY,
                                     "selector_sample_ack_policy": SELECTOR_SAMPLE_ACK_POLICY,
                                     "selector_inputs": list(SELECTOR_MASKS),
                                     "active_inputs": list(ROUTE_MASKS)},
                    "identity": {"game_sha256": manifest.get("game_zip", {}).get("sha256"),
                                 "bios_sha256": manifest.get("bios_zip", {}).get("sha256")},
                    "completed_at_ns": time.time_ns()})
        except (QualificationError, OSError):
            pass
    except Exception as error:
        status = "fail"
        try:
            output = require_private_output(args.output_dir)
            path = output / receipt_path_name
            if not path.exists() and not path.is_symlink():
                write_receipt(path, {"schema": (DISCOVERY_RECEIPT_SCHEMA
                                                  if args.mode == "selector-discovery"
                                                  else RECEIPT_SCHEMA),
                                     "mode": args.mode,
                                     "status": status,
                                     "failure": {"stage": "internal",
                                                 "reason": "route-entry-error-" + type(error).__name__},
                                     "completed_at_ns": time.time_ns()})
        except (QualificationError, OSError):
            pass
    print(public_discovery_outcome(status) if args.mode == "selector-discovery"
          else public_outcome(status))
    return 0 if status in {"pass", "discovered"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
