#!/usr/bin/env python3
"""Bind the accepted Task-01 route receipt to its matched audio qualification."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import stat
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "mvs"))

import qualify_local_lb2 as route  # noqa: E402

BINDING_SCHEMA = "glueyneo.phase09.lb2-task01-audio-binding.v4"
BINDING_START_NAME = "task01-audio-binding-start.json"
BINDING_RESULT_NAME = "task01-audio-binding-result.json"
STABLE_IDENTITY_FIELDS = (
    "game_sha256", "bios_sha256", "ordinary_core_sha256",
    "observed_core_sha256", "witness_sha256", "route_tool_sha256",
    "visual_reference_sha256",
)


def read_private_json(path: Path) -> dict[str, object]:
    route.reject_symlink_components(path)
    try:
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077 or
                (hasattr(os, "getuid") and info.st_uid != os.getuid()) or
                info.st_size > 2 * 1024 * 1024):
            raise route.QualificationError("receipt", "private-binding-file-rejected")
        value = json.loads(path.read_text(encoding="utf-8"))
    except route.QualificationError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise route.QualificationError("receipt", "private-binding-file-invalid") from error
    if not isinstance(value, dict):
        raise route.QualificationError("receipt", "private-binding-file-invalid")
    return value


def stable_manifest_identity_matches(baseline: dict[str, object],
                                     audio: dict[str, object]) -> bool:
    try:
        return (
            baseline["selected_media"] == audio["selected_media"] == route.MEDIA_ID and
            baseline["bios_source"] == audio["bios_source"] and
            baseline["route"] == audio["route"] and
            baseline["configuration"] == audio["configuration"] and
            baseline["frontend"] == audio["frontend"] and
            all(baseline[key]["sha256"] == audio[key]["sha256"]
                for key in ("game_zip", "bios_zip", "core", "observed_core",
                            "witness", "route_tool", "visual_reference"))
        )
    except (KeyError, TypeError):
        return False


def _fixed_target_matches(receipt: dict[str, object]) -> bool:
    target = receipt.get("fixed_target")
    return (
        receipt.get("schema") == route.RECEIPT_SCHEMA and
        receipt.get("status") == "pass" and
        receipt.get("mode") == "route" and
        isinstance(target, dict) and
        target.get("player1") == "Kaede" and
        target.get("opponent") == "Moriya" and
        target.get("stage_policy") == "ordinary-default" and
        target.get("guest_frame_ceiling") == route.MAX_GUEST_FRAMES and
        target.get("frontend_frame_ceiling") == route.MAX_FRONTEND_FRAMES and
        target.get("startup_ready_policy") == route.STARTUP_READY_POLICY and
        target.get("selector_sample_ack_policy") == route.SELECTOR_SAMPLE_ACK_POLICY and
        target.get("first_match_capture_policy") == route.FIRST_MATCH_CAPTURE_POLICY and
        target.get("active_round_readiness_policy") ==
            route.ACTIVE_ROUND_READINESS_POLICY and
        target.get("selector_inputs") == list(route.SELECTOR_MASKS) and
        target.get("active_inputs") == list(route.ROUTE_MASKS)
    )


def task01_route_matches_audio_pair(baseline: dict[str, object],
                                    action: dict[str, object],
                                    omission: dict[str, object]) -> bool:
    """Require the accepted route's exact selector and active prefix in both children."""
    if (not _fixed_target_matches(baseline) or
            not _fixed_target_matches(action) or
            not _fixed_target_matches(omission) or
            action.get("audio_variant") != "action" or
            omission.get("audio_variant") != "omission" or
            not route.paired_selector_input_sequences_match(baseline, action) or
            not route.paired_selector_input_sequences_match(baseline, omission) or
            not route.paired_selector_input_timelines_match(baseline, action) or
            not route.paired_selector_input_timelines_match(baseline, omission)):
        return False
    baseline_rows = baseline.get("active_input_rows")
    action_rows = action.get("active_input_rows")
    omission_rows = omission.get("active_input_rows")
    baseline_start = baseline.get("active_input_start_frame")
    action_start = action.get("active_input_start_frame")
    omission_start = omission.get("active_input_start_frame")
    if (not isinstance(baseline_rows, list) or
            baseline_rows != list(route.ROUTE_MASKS) or
            type(baseline_start) is not int or
            action_start != baseline_start or omission_start != baseline_start or
            not isinstance(action_rows, list) or
            not isinstance(omission_rows, list) or
            action_rows != list(route.audio_active_input_masks("action")[:len(route.ROUTE_MASKS)]) or
            omission_rows != list(route.audio_active_input_masks("omission")[:len(route.ROUTE_MASKS)])):
        return False
    if action_rows[:len(route.ROUTE_MASKS)] != baseline_rows:
        return False

    baseline_readiness = baseline.get("active_round_readiness")
    baseline_ready_row = (baseline_readiness.get("ready_guest_frame_sequence")
                          if isinstance(baseline_readiness, dict) else None)
    baseline_start = baseline.get("active_input_start_frame")

    def aligned_to_baseline(child: dict[str, object]) -> bool:
        captures = child.get("captures")
        readiness_capture = (next((item for item in captures
                                   if isinstance(item, dict) and
                                   item.get("stage") == "active-readiness" and
                                   item.get("token") == "active_match"), None)
                       if isinstance(captures, list) else None)
        capture_binding = (readiness_capture.get("binding")
                           if isinstance(readiness_capture, dict) else None)
        candidate_frame = (capture_binding.get("guest_frame_sequence")
                           if isinstance(capture_binding, dict) else None)
        alignment = child.get("active_start_alignment")
        readiness = child.get("active_round_readiness")
        ready_row = (readiness.get("ready_guest_frame_sequence")
                     if isinstance(readiness, dict) else None)
        expected = (route.audio_start_alignment_plan(candidate_frame, baseline_start)
                    if type(candidate_frame) is int else None)
        return (expected is not None and alignment == expected and
                child.get("active_input_start_frame") == baseline_start and
                candidate_frame == ready_row == baseline_ready_row and
                isinstance(readiness, dict) and
                readiness.get("status") == "ready" and
                readiness.get("active_input_start_frame") == baseline_start)

    return (aligned_to_baseline(action) and aligned_to_baseline(omission) and
            [index for index, (left, right) in enumerate(
                zip(baseline_rows, omission_rows[:len(route.ROUTE_MASKS)]))
             if left != right] == [9])


def _load_baseline_and_audio(task01_manifest_path: Path,
                             task01_output: Path,
                             audio_manifest_path: Path,
                             audio_output: Path
                             ) -> tuple[dict[str, object], dict[str, object],
                                        dict[str, object]]:
    baseline_manifest = route.load_manifest(task01_manifest_path, task01_output)
    baseline_receipt = route.validate_receipt(baseline_manifest, task01_output)
    audio_manifest = route.load_manifest(audio_manifest_path, audio_output)
    if not stable_manifest_identity_matches(baseline_manifest, audio_manifest):
        raise route.QualificationError("identity", "task01-audio-manifest-identity-differs")
    identity = baseline_receipt.get("identity")
    if not isinstance(identity, dict):
        raise route.QualificationError("receipt", "task01-route-identity-invalid")
    expected = {
        "game_sha256": baseline_manifest["game_zip"]["sha256"],
        "bios_sha256": baseline_manifest["bios_zip"]["sha256"],
        "ordinary_core_sha256": baseline_manifest["core"]["sha256"],
        "observed_core_sha256": baseline_manifest["observed_core"]["sha256"],
        "witness_sha256": baseline_manifest["witness"]["sha256"],
        "route_tool_sha256": baseline_manifest["route_tool"]["sha256"],
        "visual_reference_sha256": baseline_manifest["visual_reference"]["sha256"],
    }
    if (any(identity.get(key) != value for key, value in expected.items()) or
            not route.re_full_sha256(identity.get("config_sha256"))):
        raise route.QualificationError("identity", "task01-route-identity-differs")
    return baseline_manifest, baseline_receipt, audio_manifest


def _binding_identity(task01_manifest_path: Path, task01_output: Path,
                      audio_manifest_path: Path, audio_output: Path,
                      baseline_manifest: dict[str, object],
                      baseline_receipt: dict[str, object],
                      audio_manifest: dict[str, object]) -> dict[str, object]:
    selector_inputs = baseline_receipt.get("selector_inputs")
    if route.selector_input_frame_map(selector_inputs) is None:
        raise route.QualificationError("receipt", "task01-selector-input-timeline-invalid")
    return {
        "route_id": route.ROUTE_ID,
        # The audio runner reloads and validates these private, ignored Task-01
        # artifacts before each child. The hashes bind the evidence while the
        # paths let the validator re-open it without trusting copied metadata.
        "task01_manifest_path": str(task01_manifest_path.resolve(strict=True)),
        "task01_output_dir": str(task01_output.resolve(strict=True)),
        "task01_receipt_sha256": route.sha256_file(
            task01_output / route.RECEIPT_NAME, 2 * 1024 * 1024)[0],
        "task01_manifest_sha256": route.sha256_file(
            task01_manifest_path, 64 * 1024)[0],
        "audio_manifest_sha256": route.sha256_file(
            audio_manifest_path, 64 * 1024)[0],
        "binding_tool_sha256": route.sha256_file(
            Path(__file__).resolve(strict=True), 1 * 1024 * 1024)[0],
        "task01_configuration_policy": baseline_manifest["configuration"],
        "audio_configuration_policy": audio_manifest["configuration"],
        "task01_runtime_config_sha256": baseline_receipt["identity"]["config_sha256"],
        "task01_target": baseline_manifest["route"],
        "task01_selector_inputs": selector_inputs,
        "task01_active_input_start_frame": baseline_receipt["active_input_start_frame"],
        "stable_identity_sha256": {
            key: baseline_receipt["identity"][key] for key in STABLE_IDENTITY_FIELDS
        },
    }


def prepare_binding(task01_manifest_path: Path, task01_output: Path,
                    audio_manifest_path: Path, audio_output: Path) -> dict[str, object]:
    audio_output = route.require_private_output(audio_output)
    start_path = audio_output / BINDING_START_NAME
    if start_path.exists() or start_path.is_symlink():
        raise route.QualificationError("receipt", "no-replace-binding-already-exists")
    baseline_manifest, baseline_receipt, audio_manifest = _load_baseline_and_audio(
        task01_manifest_path, task01_output, audio_manifest_path, audio_output)
    record = {
        "schema": BINDING_SCHEMA, "status": "ready",
        "identity": _binding_identity(
            task01_manifest_path, task01_output, audio_manifest_path, audio_output,
            baseline_manifest, baseline_receipt, audio_manifest),
        "created_at_ns": time.time_ns(),
    }
    route.write_receipt(start_path, record)
    return record


def finalize_binding(task01_manifest_path: Path, task01_output: Path,
                     audio_manifest_path: Path, audio_output: Path,
                     smoke=None) -> dict[str, object]:
    audio_output = route.require_private_output(audio_output)
    start_path = audio_output / BINDING_START_NAME
    result_path = audio_output / BINDING_RESULT_NAME
    if result_path.exists() or result_path.is_symlink():
        raise route.QualificationError("receipt", "no-replace-binding-result-already-exists")
    baseline_manifest, baseline_receipt, audio_manifest = _load_baseline_and_audio(
        task01_manifest_path, task01_output, audio_manifest_path, audio_output)
    start = read_private_json(start_path)
    expected_identity = _binding_identity(
        task01_manifest_path, task01_output, audio_manifest_path, audio_output,
        baseline_manifest, baseline_receipt, audio_manifest)
    if (start.get("schema") != BINDING_SCHEMA or start.get("status") != "ready" or
            start.get("identity") != expected_identity):
        raise route.QualificationError("receipt", "task01-audio-binding-start-invalid")
    audio_receipt = route.validate_audio_receipt(audio_manifest, audio_output, smoke)
    action, omission = audio_receipt["runs"]["action"], audio_receipt["runs"]["omission"]
    if not task01_route_matches_audio_pair(baseline_receipt, action, omission):
        raise route.QualificationError("audio", "task01-audio-route-sequence-differs")
    child_identities = (action["identity"], omission["identity"])
    if (any(not isinstance(identity, dict) for identity in child_identities) or
            any(identity.get(key) != baseline_receipt["identity"].get(key)
                for identity in child_identities for key in STABLE_IDENTITY_FIELDS) or
            action["identity"].get("config_sha256") !=
                omission["identity"].get("config_sha256")):
        raise route.QualificationError("identity", "task01-audio-child-identity-differs")
    result = {
        "schema": BINDING_SCHEMA, "status": "pass",
        "identity": expected_identity,
        "task01_active_input_start_frame":
            baseline_receipt["active_input_start_frame"],
        "action_active_input_start_frame": action["active_input_start_frame"],
        "omission_active_input_start_frame": omission["active_input_start_frame"],
        "action_neutral_alignment_rows":
            action["active_start_alignment"]["neutral_guest_frames"],
        "omission_neutral_alignment_rows":
            omission["active_start_alignment"]["neutral_guest_frames"],
        "audio_receipt_sha256": route.sha256_file(
            audio_output / route.AUDIO_RECEIPT_NAME, 2 * 1024 * 1024)[0],
        "action_receipt_sha256": route.sha256_file(
            audio_output / "action" / route.RECEIPT_NAME, 2 * 1024 * 1024)[0],
        "omission_receipt_sha256": route.sha256_file(
            audio_output / "omission" / route.RECEIPT_NAME, 2 * 1024 * 1024)[0],
        "task01_selector_sequence_matches": True,
        "action_prefix_matches_task01": True,
        "omission_differs_only_at_a_frame": True,
        "fresh_active_hud_per_audio_child": True,
        "completed_at_ns": time.time_ns(),
    }
    route.write_receipt(result_path, result)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("prepare", "finalize"), required=True)
    args = parser.parse_args(argv)
    try:
        values = {
            "task01_manifest_path": Path(os.environ["PHASE09_TASK01_MANIFEST"]),
            "task01_output": Path(os.environ["PHASE09_TASK01_OUTPUT_DIR"]),
            "audio_manifest_path": Path(os.environ["PHASE09_INPUT_MANIFEST"]),
            "audio_output": Path(os.environ["PHASE09_OUTPUT_DIR"]),
        }
        if args.mode == "prepare":
            prepare_binding(**values)
            print('LB2_TASK01_AUDIO_BINDING {"outcome":"ready"}')
        else:
            finalize_binding(**values)
            print('LB2_TASK01_AUDIO_BINDING {"outcome":"pass"}')
    except route.QualificationError as error:
        print('LB2_TASK01_AUDIO_BINDING {"outcome":"fail"}')
        return 1
    except (KeyError, OSError, ValueError, TypeError):
        print('LB2_TASK01_AUDIO_BINDING {"outcome":"fail"}')
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
