#!/usr/bin/env python3
"""Bounded real-RetroArch load/input/software-video/unload smoke for macOS."""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import errno
import hashlib
import importlib
import io
import json
import math
import os
import plistlib
import platform
import re
import signal
import stat as stat_module
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import traceback
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import private_paths  # noqa: E402


BINARY_FLAGS = getattr(os, "O_BINARY", 0)
POSIX_PERMISSION_BITS = os.name == "posix"


def owner_only_mode(mode: int, mask: int = 0o077) -> bool:
    """True when the host reports no group/other permission bits for this mode.

    Windows does not model POSIX group/other bits, so the owner-identity half
    of these predicates is already guarded with hasattr(os, "getuid"); guard the
    mode half the same way so the portable harness logic runs on every host.
    """
    return not POSIX_PERMISSION_BITS or not (mode & mask)


EXPECTED_VERSION = "1.22.2"
EXPECTED_EXECUTABLE_SHA256 = (
    "ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65"
)
EXPECTED_FIXTURE_SHA256 = "59ed3645b156db15e20599ab71f40d416f870472078e8f6751d2174afe7a5cf0"
EXPECTED_BUNDLE_IDENTIFIER = "com.libretro.dist.RetroArch"
RASTATE_MAX_BYTES = 8 * 1024 * 1024
RASTATE_MAX_BLOCK_BYTES = 1024 * 1024
RASTATE_MAX_BLOCKS = 8
RASTATE_BLOCK_ALIGNMENT = 8
CONTINUATION_LOG_MAX_BYTES = 16 * 1024 * 1024
CONTINUATION_RAW_MAX_BYTES = 8 * 1024 * 1024
CONTINUATION_WINDOW_FRAMES = 4
PROCESS_LOCAL_REPLAY_MAX_BYTES = 2 * 1024 * 1024
PROCESS_LOCAL_PAUSE_LEAD_FRAMES = 180
PROCESS_LOCAL_SEED_HOLD_FRAMES = 256
# The fresh continuation importer must cover its own startup, restore and
# suffix work within the same established LB2 frontend ceiling the
# compatibility importer uses (tools/mvs/qualify_local_lb2.py
# MAX_FRONTEND_FRAMES). The prior 256 seed-hold value was shorter than the
# observed startup/restore sequence and produced a false frontend-exit.
CONTINUATION_IMPORT_FRAME_CEILING = 3660
RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT = 256 * 1024
CONTINUATION_CHUNK_BYTES = 192
CONTINUATION_AUDIO_MAX_FRAMES = 812
GNMV_PROFILE_MSX = 0x4D53584D
GNMV_PROFILE_LB2 = 0x4C42324D
GNMV_PROFILE_GENERIC = 0x47454E4D
MVS_GNST_MEMORY_BYTES = 217_088
MVS_GNST_BACKUP_RAM_OFFSET = 0x10000
MVS_GNST_BACKUP_RAM_BYTES = 0x10000
GNMV_REGION_LENGTHS = {
    1: 0x80000,
    2: 0x500000,
    3: 0x20000,
    4: 0x20000,
    5: 0xA00000,
    6: 0x3000000,
    7: 0x20000,
    8: 0x20000,
}
GNMV_LB2_REGION_LENGTHS = {
    **GNMV_REGION_LENGTHS,
    5: 0x1000000,
}
GNMV_V2_ROLES = frozenset(range(1, 8))
GNMV_V3_REQUIRED_ROLES = frozenset((*range(1, 7), 8))
GNMV_MAX_REGIONS = 8
GNMV_MAX_BYTES = 64 * 1024 * 1024 + 16 + GNMV_MAX_REGIONS * 12
GNMV_GENERIC_MAX_BYTES = 64 * 1024 * 1024 + 16 + GNMV_MAX_REGIONS * 12
GNMV_LB2_MAX_BYTES = 70 * 1024 * 1024 + 16 + GNMV_MAX_REGIONS * 12
MAX_FRONTEND_ZIP_BYTES = 96 * 1024 * 1024
WIDTH = 320
HEIGHT = 224
CONTINUATION_VIDEO_BYTES = WIDTH * HEIGHT * 4
RIGHT_KEY_CODE = 124
DIAGNOSTIC_OUTPUT_LIMIT = 12 * 1024
DIAGNOSTIC_PROBE_SECONDS = 1.0
CRASH_REPORT_WAIT_SECONDS = 8.0
APPLICATION_SERVICES = "/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices"
CG_HID_EVENT_TAP = 0
CG_LEFT_MOUSE_DOWN = 1
CG_LEFT_MOUSE_UP = 2
CG_LEFT_MOUSE_BUTTON = 0
POINTER_READBACK_TIMEOUT_SECONDS = 2.0


class _CGPoint(ctypes.Structure):
    _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double)]
OWNED_FOCUS_READBACK_TIMEOUT_SECONDS = 2.0
OWNED_FOCUS_READBACK_POLL_SECONDS = 0.01
# RetroArch samples keyboard state once per frame (~16.7 ms at 60 Hz); hold
# each injected key for several frames so the poll observes the press.
KEY_HOLD_SECONDS = 0.1
QUIT_KEY_CODE = 53
ARROW_HOLD_SECONDS = 0.25
KEY_GAP_SECONDS = 0.05
FOCUS_SETTLE_SECONDS = 0.2
SCREENSHOT_KEY_CODE = 100
SAVE_STATE_KEY_CODE = 120
LOAD_STATE_KEY_CODE = 118
MENU_TOGGLE_KEY_CODE = 122
MENU_DOWN_KEY_CODE = 125
MENU_CONFIRM_KEY_CODE = 36
# RetroArch 1.22.2 menu_displaylist.c orders the direct state list as
# State Slot, Save State, Load State, Undo Save State, Undo Load State.
UNDO_LOAD_MENU_DOWN_PRESSES = 4
NATIVE_MENU_ACTION_TIMEOUT_SECONDS = 8
STATE_SLOT_DECREASE_KEY_CODE = 97
STATE_SLOT_INCREASE_KEY_CODE = 98
RESET_KEY_CODE = 4
PAUSE_KEY_CODE = 35
FRAME_ADVANCE_KEY_CODE = 40
FRAME_ADVANCE_RELEASE_SECONDS = 0.1
FRONTEND_STDIN_COMMANDS = frozenset({
    "VERSION", "GET_STATUS", "RESET", "SAVE_STATE", "LOAD_STATE",
    "QUIT", "PAUSE_TOGGLE", "FRAMEADVANCE", "SCREENSHOT", "MENU_TOGGLE", "MENU_DOWN",
    "MENU_A", "MENU_B", "STATE_SLOT_PLUS", "STATE_SLOT_MINUS",
    "HALT_REPLAY", "PLAY_REPLAY_SLOT 0",
})
FRONTEND_STDIN_COMMAND_SEQUENCES = frozenset({
    ("PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE"),
})
RESET_PENDING_SAMPLE_DELAY_SECONDS = 0.75
RESET_PENDING_SAMPLE_SECONDS = 1
RESET_PENDING_SAMPLE_TIMEOUT_SECONDS = 5
CONTINUATION_STARTUP_NEUTRAL_FRAME_COUNT = 2
SCREENSHOT_RETRY_SECONDS = 1.0
LEFT_KEY_CODE = 123
TITLE_OCR_TIMEOUT_SECONDS = 10.0
TITLE_OCR_EXECUTABLE = "/usr/bin/swift"
TITLE_OCR_ENVIRONMENT = {
    "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
    "HOME": "/tmp",
    "TMPDIR": "/tmp",
}
TITLE_CAPTURE_MAX_BYTES = 12 * 1024 * 1024
AUDIO_CAPTURE_MAX_BYTES = 16 * 1024 * 1024
MVS_FRONTEND_LOAD_MARKER = "glueyneo: MVS bundle loaded"
MVS_VIDEO_CHECKPOINT_MARKER = "glueyneo: MVS video checkpoint: 720 frames"
MVS_FRONTEND_FAILURE_MARKERS = (
    "glueyneo: MVS input update failed",
    "glueyneo: MVS guest run fault",
    "glueyneo: MVS guest run error",
    "glueyneo: MVS video rendering failed",
)
TITLE_OCR_SCRIPT = r'''import Foundation
import Vision
let path = ProcessInfo.processInfo.environment["GLUEYNEO_TITLE_CAPTURE"]!
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false
do {
    try VNImageRequestHandler(url: URL(fileURLWithPath: path), options: [:]).perform([request])
    let text = (request.results ?? []).compactMap { $0.topCandidates(1).first?.string.lowercased() }
        .joined(separator: " ").replacingOccurrences(of: "-", with: " ")
    if text.contains("metal") && text.contains("slug") {
        print("metal_slug_title")
    } else if text.contains("neogeo") || text.contains("neo geo") {
        print("known_wrong_title")
    } else {
        print("title_unrecognized")
    }
} catch {
    print("title_ocr_unknown")
}
'''

FRONTEND_WINDOW_CAPTURE_SCRIPT = r'''import AppKit
import CoreGraphics
import Foundation
let pidText = ProcessInfo.processInfo.environment["GLUEYNEO_TARGET_PID"] ?? ""
guard let pid = Int32(pidText), pid > 0 else { exit(2) }
// Query the existing grant only. Capture itself is performed by the system tool.
guard CGPreflightScreenCaptureAccess() else { exit(5) }
guard let rows = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements],
                                           kCGNullWindowID) as? [[String: Any]] else { exit(3) }
let candidates = rows.compactMap { row -> (Int, Double, Double)? in
    guard (row[kCGWindowOwnerPID as String] as? Int32) == pid,
          (row[kCGWindowLayer as String] as? Int) == 0,
          let number = row[kCGWindowNumber as String] as? Int, number > 0,
          let bounds = row[kCGWindowBounds as String] as? [String: Any],
          let width = bounds["Width"] as? Double, let height = bounds["Height"] as? Double,
          width >= 320, height >= 200 else { return nil }
    return (number, width, height)
}.sorted { $0.1 * $0.2 > $1.1 * $1.2 }
guard let selected = candidates.first else { exit(6) }
let scale = NSScreen.screens.map { $0.backingScaleFactor }.max() ?? 1
let width = (selected.1 * scale).rounded(.up)
let height = (selected.2 * scale).rounded(.up)
guard scale.isFinite, scale >= 1, width.isFinite, height.isFinite,
      width <= 8192, height <= 8192 else { exit(7) }
print("\(pid) \(selected.0)")
'''

MISSING_SM1_OCR_SCRIPT = r'''import Foundation
import Vision
let path = ProcessInfo.processInfo.environment["GLUEYNEO_NOTIFICATION_CAPTURE"]!
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false
do {
    try VNImageRequestHandler(url: URL(fileURLWithPath: path), options: [:]).perform([request])
    let text = (request.results ?? []).compactMap { $0.topCandidates(1).first?.string.lowercased() }
        .joined(separator: " ").replacingOccurrences(of: "[^a-z0-9.]+", with: " ",
                                                        options: .regularExpression)
    let required = ["glueyneo", "bios", "archive", "needs", "europe", "sm1", "sound",
                    "supply", "complete", "matching", "neogeo.zip"]
    if required.allSatisfy({ text.contains($0) }) {
        print("missing_sm1_visible")
    } else {
        print("notification_not_observed")
    }
} catch {
    print("notification_ocr_unknown")
}
'''


def _read_owned_process_start(pid: int, execute=None) -> str | None:
    """Return the host's process-start identity for one owned direct child."""
    if type(pid) is not int or pid <= 0:
        return None
    execute = subprocess.run if execute is None else execute
    try:
        result = execute(["/bin/ps", "-o", "lstart=", "-p", str(pid)],
                         capture_output=True, text=True, check=False, timeout=2)
    except (OSError, subprocess.SubprocessError):
        return None
    stdout = getattr(result, "stdout", "")
    if (getattr(result, "returncode", 1) != 0 or not isinstance(stdout, str) or
            len(stdout) > 128):
        return None
    value = stdout.strip()
    return value if value else None


def _discard_oversized_capture(path: Path, limit_bytes: int) -> bool:
    """Retain a bounded failure record instead of an over-budget PNG."""
    if path.is_symlink() or not path.is_file():
        return False
    observed = path.stat().st_size
    if observed <= limit_bytes:
        return False
    try:
        failure = path.with_name(path.name + ".oversize.json")
        with os.fdopen(os.open(failure, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as stream:
            json.dump({"status": "capture_rejected", "reason": "retained_png_budget_exceeded",
                       "observed_bytes": observed, "allowed_bytes": limit_bytes}, stream)
    finally:
        path.unlink()
    return True


def _capture_owned_frontend_window(process, destination: Path, execute=None, *,
                                   timeout_seconds: float = 12.0) -> dict[str, int] | None:
    """Capture the largest visible regular window owned by the supplied PID."""
    execute = subprocess.run if execute is None else execute
    pid = getattr(process, "pid", None)
    if (sys.platform != "darwin" or type(pid) is not int or pid <= 0 or
            type(timeout_seconds) not in (int, float) or not 0 < timeout_seconds <= 12):
        return None
    if destination.exists() or destination.is_symlink():
        return None
    deadline = time.monotonic() + timeout_seconds
    environment = dict(TITLE_OCR_ENVIRONMENT)
    environment["GLUEYNEO_TARGET_PID"] = str(pid)
    environment["GLUEYNEO_WINDOW_CAPTURE"] = str(destination)
    try:
        result = execute([TITLE_OCR_EXECUTABLE, "-e", FRONTEND_WINDOW_CAPTURE_SCRIPT],
                         capture_output=True, text=True, check=False, timeout=timeout_seconds,
                         env=environment)
    except (OSError, subprocess.SubprocessError):
        return None
    stdout = getattr(result, "stdout", "")
    stderr = getattr(result, "stderr", "")
    if (getattr(result, "returncode", 1) != 0 or not isinstance(stdout, str) or
            not isinstance(stderr, str) or len(stdout) > 128 or len(stderr) > 1024):
        return None
    fields = stdout.strip().split()
    if len(fields) != 2:
        return None
    try:
        owner_pid, window_id = map(int, fields)
    except ValueError:
        return None
    if owner_pid != pid or window_id <= 0:
        return None
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return None
    try:
        captured = execute(
            ["/usr/sbin/screencapture", "-x", "-o", "-t", "png",
             f"-l{window_id}", str(destination)],
            capture_output=True, text=True, check=False, timeout=remaining,
            env=environment)
        if _discard_oversized_capture(destination, TITLE_CAPTURE_MAX_BYTES):
            return None
        if (getattr(captured, "returncode", 1) != 0 or destination.is_symlink() or
                not destination.is_file() or
                not 0 < destination.stat().st_size <= TITLE_CAPTURE_MAX_BYTES):
            return None
        width, height = read_png_capture_geometry(destination)
        if not (320 <= width <= 8192 and 200 <= height <= 8192):
            return None
    except (OSError, subprocess.SubprocessError, SmokeBlocked):
        try:
            _discard_oversized_capture(destination, TITLE_CAPTURE_MAX_BYTES)
        except OSError:
            pass
        return None
    return {"owner_pid": owner_pid, "window_id": window_id}


def recognize_missing_sm1_capture(path: Path, execute=None) -> str:
    """Recognize only the fixed SM1 failure and matching neogeo.zip remedy."""
    execute = subprocess.run if execute is None else execute
    try:
        if (path.is_symlink() or not path.is_file() or
                not 0 < path.stat().st_size <= TITLE_CAPTURE_MAX_BYTES):
            return "unknown"
        width, height = read_png_capture_geometry(path)
        if not (320 <= width <= 8192 and 200 <= height <= 8192):
            return "unknown"
        swift = Path(TITLE_OCR_EXECUTABLE)
        if not swift.is_file() or not os.access(swift, os.X_OK):
            return "unknown"
        environment = dict(TITLE_OCR_ENVIRONMENT)
        environment["GLUEYNEO_NOTIFICATION_CAPTURE"] = str(path)
        result = execute([str(swift), "-e", MISSING_SM1_OCR_SCRIPT],
                         capture_output=True, text=True, check=False,
                         timeout=TITLE_OCR_TIMEOUT_SECONDS, env=environment)
    except (OSError, subprocess.SubprocessError, UnicodeError, SmokeBlocked):
        return "unknown"
    stdout = getattr(result, "stdout", "")
    stderr = getattr(result, "stderr", "")
    if (getattr(result, "returncode", 1) != 0 or not isinstance(stdout, str) or
            not isinstance(stderr, str) or len(stdout) > 128 or len(stderr) > 1024):
        return "unknown"
    token = stdout.strip()
    if token == "missing_sm1_visible":
        return token
    if token == "notification_not_observed":
        return token
    return "unknown"


def observe_missing_sm1_notification(
    *, process, invocation: dict[str, object], capture_root: Path,
    capture_window=None, read_foreground_pid=None, read_process_start=None,
    recognize=None, clock_ns=time.time_ns, execute=None,
) -> dict[str, object]:
    """Bind exact missing-SM1 OCR to a fresh owned frontend-window capture."""
    unknown = {"outcome": "unknown", "witness": None}
    pid = getattr(process, "pid", None) if process is not None else None
    if (type(pid) is not int or pid <= 0 or not isinstance(invocation, dict) or
            invocation.get("pid") != pid or
            not isinstance(invocation.get("run_nonce"), str) or
            re.fullmatch(r"[0-9a-f]{32}", invocation["run_nonce"]) is None or
            not isinstance(invocation.get("invocation_id"), str) or
            re.fullmatch(r"[0-9a-f]{32}", invocation["invocation_id"]) is None or
            not isinstance(invocation.get("process_start"), str) or
            not invocation["process_start"] or
            type(invocation.get("started_at_ns")) is not int or
            type(invocation.get("ended_at_ns")) is not int or
            invocation["started_at_ns"] <= 0 or
            invocation["ended_at_ns"] < invocation["started_at_ns"]):
        return unknown
    capture_deadline = invocation.get("capture_deadline_ns", invocation["ended_at_ns"])
    if (type(capture_deadline) is not int or
            capture_deadline < invocation["started_at_ns"]):
        return unknown
    try:
        # Keep an exited child unreaped for the group sweep in cleanup_child.
        # frontend_exited may fall back to Popen.poll() for non-waitable children.
        if _exited_unreaped(process) is not False:
            return unknown
    except (OSError, AttributeError, subprocess.SubprocessError):
        return unknown
    try:
        root = Path(capture_root)
        if root.is_symlink() or not root.is_dir():
            return unknown
        root = root.resolve(strict=True)
        path = root / ("notification-" + invocation["run_nonce"] + "-" +
                       invocation["invocation_id"] + ".png")
        if path.exists() or path.is_symlink():
            return unknown
        foreground = frontmost_pid if read_foreground_pid is None else read_foreground_pid
        process_start = (_read_owned_process_start if read_process_start is None
                         else read_process_start)
        capture = (_capture_owned_frontend_window if capture_window is None
                   else capture_window)
        ocr = recognize_missing_sm1_capture if recognize is None else recognize
        start_before = process_start(pid)
        foreground_before = foreground()
        if (start_before != invocation["process_start"] or foreground_before != pid):
            return unknown
        remaining_capture = (capture_deadline - clock_ns()) / 1_000_000_000
        if remaining_capture <= 0:
            return unknown
        captured = (capture(process, path, timeout_seconds=min(12.0, remaining_capture))
                    if capture_window is None else capture(pid, path))
        captured_at_ns = clock_ns()
        foreground_after = foreground()
        start_after = process_start(pid)
        if (not isinstance(captured, dict) or captured.get("owner_pid") != pid or
                type(captured.get("window_id")) is not int or captured["window_id"] <= 0 or
                foreground_after != pid or start_after != start_before or
                not invocation["started_at_ns"] <= captured_at_ns <= capture_deadline or
                path.is_symlink() or not path.is_file() or
                path.stat().st_size > TITLE_CAPTURE_MAX_BYTES or
                not path.resolve(strict=True).is_relative_to(root)):
            return unknown
        width, height = read_png_capture_geometry(path)
        if not (320 <= width <= 8192 and 200 <= height <= 8192):
            return unknown
        capture_sha256 = sha256(path)
        recognition = ocr(path)
        if recognition not in {"missing_sm1_visible", "notification_not_observed"}:
            return unknown
        witness = {
            "run_nonce": invocation["run_nonce"],
            "invocation_id": invocation["invocation_id"],
            "pid": pid,
            "process_start": start_before,
            "window_id": captured["window_id"],
            "captured_at_ns": captured_at_ns,
            "capture_path": str(path),
            "capture_sha256": capture_sha256,
            "recognition": recognition,
        }
        return {"outcome": "pass" if recognition == "missing_sm1_visible" else "fail",
                "witness": witness}
    except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
            subprocess.SubprocessError, SmokeBlocked):
        return unknown


def _phase08_recovery_directory_snapshot(directory: Path) -> list[dict[str, object]] | None:
    """Hash bounded recovery directory membership without following links."""
    rows = []
    try:
        if directory.is_symlink() or not directory.is_dir():
            return None
        for current, directories, files in os.walk(directory, followlinks=False):
            current_path = Path(current)
            for name in sorted(directories):
                path = current_path / name
                if path.is_symlink() or not stat_module.S_ISDIR(path.lstat().st_mode):
                    return None
                rows.append({"name": path.relative_to(directory).as_posix(), "kind": "directory"})
            for name in sorted(files):
                path = current_path / name
                info = path.lstat()
                if (not stat_module.S_ISREG(info.st_mode) or info.st_size < 0 or
                        info.st_size > MAX_FRONTEND_ZIP_BYTES or path.is_symlink()):
                    return None
                rows.append({"name": path.relative_to(directory).as_posix(), "kind": "file",
                             "size": info.st_size, "sha256": sha256(path)})
            if len(rows) > 256:
                return None
    except OSError:
        return None
    return sorted(rows, key=lambda row: row["name"])


def _derive_missing_sm1_bios(accepted_bios_zip: Path, scratch_directory: Path) -> dict[str, object] | None:
    """Build a local BIOS derivative by removing only the exact SM1 role member."""
    source = Path(accepted_bios_zip)
    destination = Path(scratch_directory) / "missing-sm1-neogeo.zip"
    try:
        if (source.is_symlink() or not source.is_file() or
                not 0 < source.stat().st_size <= MAX_FRONTEND_ZIP_BYTES or
                destination.exists() or destination.is_symlink()):
            return None
        with zipfile.ZipFile(source, "r") as archive:
            members = archive.infolist()
            sm1 = [item for item in members if item.filename.casefold() == "sm1.sm1"]
            if (len(members) > 4096 or len(sm1) != 1 or
                    sum(max(item.file_size, 0) for item in members) > MAX_FRONTEND_ZIP_BYTES):
                return None
            with zipfile.ZipFile(destination, "x", allowZip64=False) as output:
                for item in members:
                    if item is sm1[0]:
                        continue
                    if item.file_size < 0 or item.file_size > MAX_FRONTEND_ZIP_BYTES:
                        return None
                    output.writestr(item, archive.read(item))
        if not 0 < destination.stat().st_size <= MAX_FRONTEND_ZIP_BYTES:
            destination.unlink(missing_ok=True)
            return None
        return {"source_path": str(source.resolve()),
                "source_sha256": sha256(source),
                "derived_path": str(destination.resolve()),
                "derived_sha256": sha256(destination),
                "omitted_member": sm1[0].filename}
    except (OSError, RuntimeError, ValueError, zipfile.BadZipFile,
            zipfile.LargeZipFile, NotImplementedError):
        try:
            destination.unlink(missing_ok=True)
        except OSError:
            pass
        return None


def run_phase08_zip_recovery_sequence(
    *, run_nonce: str, game_zip: Path, accepted_bios_zip: Path,
    progress_directory: Path, scratch_directory: Path, capture_root: Path,
    identity_context: dict[str, object], services: dict[str, object],
) -> dict[str, object]:
    """Orchestrate injected owned-child recovery and retain bounded witnesses.

    Production callers provide the already-pinned RetroArch lifecycle services;
    tests inject fake children, window capture, retry and cleanup operations.
    No fallback can synthesize a successful observation when a host service is
    unavailable.
    """
    unknown = {"run_nonce": run_nonce, "child_invocations": [],
               "recovery_observation": {"run_nonce": run_nonce,
                   "child_invocations": [], "notification": None, "retry": None,
                   "sentinels": None, "bad_bios_derivation": None,
                   "notification_outcome": "unknown", "retry_outcome": "unknown",
                   "sentinel_outcome": "unknown", "outcome": "unknown"},
               "status": "incomplete"}
    if (not isinstance(run_nonce, str) or re.fullmatch(r"[0-9a-f]{32}", run_nonce) is None or
            not isinstance(identity_context, dict) or not isinstance(services, dict)):
        return unknown
    required_services = ("launch_invalid", "observe_notification", "retry_valid",
                         "release_neutral_input", "cleanup_child")
    if any(not callable(services.get(name)) for name in required_services):
        return unknown
    source_game, source_bios = Path(game_zip), Path(accepted_bios_zip)
    progress, scratch, captures = (Path(progress_directory), Path(scratch_directory),
                                   Path(capture_root))
    try:
        if (any(path.is_symlink() or not path.is_dir() for path in (progress, scratch, captures)) or
                len({path.resolve(strict=True) for path in (progress, scratch, captures)}) != 3 or
                any(left.resolve(strict=True).is_relative_to(right.resolve(strict=True)) or
                    right.resolve(strict=True).is_relative_to(left.resolve(strict=True))
                    for index, left in enumerate((progress, scratch, captures))
                    for right in (progress, scratch, captures)[index + 1:]) or
                any(source.is_symlink() or not source.is_file() or
                    not 0 < source.stat().st_size <= MAX_FRONTEND_ZIP_BYTES
                    for source in (source_game, source_bios))):
            return unknown
        game_before, bios_before = sha256(source_game), sha256(source_bios)
        context_input = identity_context.get("input_identity")
        context_code = identity_context.get("code_identity")
        context_frontend = identity_context.get("frontend_identity")
        context_configuration = identity_context.get("configuration_identity")
        if not all(value is not None for value in
                   (context_input, context_code, context_frontend, context_configuration)):
            return unknown
        expected_game = (context_input.get("game_zip_sha256")
                         if isinstance(context_input, dict) else None)
        if expected_game is not None and expected_game != game_before:
            return unknown
        for name, contents in (
                ("phase08-sram-sentinel.bin", b"phase08 recovery SRAM sentinel v1\n"),
                ("phase08-state-sentinel.bin", b"phase08 recovery state sentinel v1\n")):
            path = progress / name
            if path.exists() or path.is_symlink():
                return unknown
            with path.open("xb") as stream:
                stream.write(contents)
        progress_before = _phase08_recovery_directory_snapshot(progress)
        scratch_before = _phase08_recovery_directory_snapshot(scratch)
        derivation = _derive_missing_sm1_bios(source_bios, scratch)
        if progress_before is None or scratch_before is None or derivation is None:
            return unknown
        bad_system = scratch / "bad-system"
        valid_system = scratch / "valid-system"
        bad_system.mkdir()
        valid_system.mkdir()
        bad_system_bios = bad_system / "neogeo.zip"
        valid_system_bios = valid_system / "neogeo.zip"
        shutil.copyfile(derivation["derived_path"], bad_system_bios)
        shutil.copyfile(source_bios, valid_system_bios)
        if (sha256(bad_system_bios) != derivation["derived_sha256"] or
                sha256(valid_system_bios) != bios_before):
            return unknown
        progress_rejected_base = _phase08_recovery_directory_snapshot(progress)
        scratch_rejected_base = _phase08_recovery_directory_snapshot(scratch)
        valid_configuration = {"base_identity": context_configuration,
                               "system_directory": str(valid_system.resolve()),
                               "system_bios_sha256": bios_before}
        bad_configuration = {"base_identity": context_configuration,
                             "system_directory": str(bad_system.resolve()),
                             "system_bios_sha256": derivation["derived_sha256"]}
        derivation = {**derivation,
                      "derived_system_directory": str(bad_system.resolve()),
                      "valid_system_directory": str(valid_system.resolve()),
                      "isolated": bad_system.resolve() != valid_system.resolve()}
    except (OSError, RuntimeError, ValueError, TypeError):
        return unknown

    children: list[dict[str, object]] = []
    processes: list[object] = []
    notification = None
    notification_attempts = []
    retry = None
    failed_child_cleanup = None
    cleanup_status = "complete"
    progress_after_rejection = progress_rejected_base
    scratch_after_rejection = scratch_rejected_base
    failure = False
    clock_ns = services.get("clock_ns")
    if not callable(clock_ns):
        clock_ns = time.time_ns

    def cleanup_owned(process: object, invocation_id: str) -> dict[str, object]:
        release_status = "complete"
        child_cleanup_status = "complete"
        try:
            services["release_neutral_input"](process)
        except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
                subprocess.SubprocessError, SmokeBlocked):
            release_status = "interrupted"
        try:
            services["cleanup_child"](process)
        except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
                subprocess.SubprocessError, SmokeBlocked):
            child_cleanup_status = "interrupted"
        try:
            completed_at = clock_ns()
        except (OSError, RuntimeError, TypeError, ValueError):
            completed_at = None
        status = ("complete" if release_status == child_cleanup_status == "complete"
                  and type(completed_at) is int and completed_at > 0 else "interrupted")
        return {"run_nonce": run_nonce, "invocation_id": invocation_id,
                "release_status": release_status,
                "cleanup_status": child_cleanup_status,
                "completed_at_ns": completed_at, "status": status}

    try:
        service_context = dict(identity_context, _capture_root=captures)
        launch = services["launch_invalid"](
            source_game, bad_system_bios, progress, bad_system, run_nonce, service_context)
        if not isinstance(launch, dict):
            raise RuntimeError("invalid recovery launch result")
        process = launch.get("process")
        invocation = launch.get("invocation")
        if process is not None:
            processes.append(process)
        if (process is None or not isinstance(invocation, dict) or
                invocation.get("pid") != getattr(process, "pid", None)):
            raise RuntimeError("missing owned recovery child")
        failed_child = dict(invocation)
        failed_child.update({"run_nonce": run_nonce, "role": "missing_sm1",
                             "input_identity": context_input, "code_identity": context_code,
                             "frontend_identity": context_frontend,
                             "configuration_identity": bad_configuration})
        children.append(failed_child)
        notification_result = services["observe_notification"](process, failed_child)
        if isinstance(notification_result, dict) and isinstance(notification_result.get("witness"), dict):
            notification = notification_result["witness"]
        if isinstance(notification_result, dict) and isinstance(notification_result.get("attempts"), list):
            notification_attempts = notification_result["attempts"]

        failed_child_cleanup = cleanup_owned(process, str(failed_child.get("invocation_id", "")))
        completed_at = failed_child_cleanup.get("completed_at_ns")
        if type(completed_at) is int and completed_at >= failed_child.get("started_at_ns", 0):
            failed_child["ended_at_ns"] = completed_at
        if failed_child_cleanup["status"] == "complete":
            processes.remove(process)
        else:
            cleanup_status = "interrupted"
            failure = True
        progress_after_rejection = _phase08_recovery_directory_snapshot(progress)
        scratch_after_rejection = _phase08_recovery_directory_snapshot(scratch)
        if failed_child_cleanup["status"] != "complete":
            raise RuntimeError("missing-SM1 frontend child cleanup was incomplete")

        # The failed child is fully cleaned before a new frontend child starts.
        # The retry service receives only the original ZIP and valid BIOS route,
        # so it cannot reuse the bad child's live process or system directory.
        retry_result = services["retry_valid"](
            source_game, valid_system_bios, progress, valid_system,
            run_nonce, service_context)
        if not isinstance(retry_result, dict):
            raise RuntimeError("invalid recovery retry result")
        retry_process = retry_result.get("process")
        retry_invocation = retry_result.get("invocation")
        receipt = retry_result.get("receipt")
        if retry_process is not None and retry_process is not process:
            processes.append(retry_process)
        if (retry_process is None or retry_process is process or
                not isinstance(retry_invocation, dict) or not isinstance(receipt, dict) or
                retry_invocation.get("pid") != getattr(retry_process, "pid", None) or
                retry_invocation.get("invocation_id") == failed_child.get("invocation_id")):
            raise RuntimeError("valid retry must be a distinct owned frontend child")
        retry_child = dict(retry_invocation)
        retry_child.update({"run_nonce": run_nonce, "role": "valid_retry",
                            "input_identity": context_input, "code_identity": context_code,
                            "frontend_identity": context_frontend,
                            "configuration_identity": valid_configuration})
        children.append(retry_child)
        retry = dict(receipt)
        retry.setdefault("configuration_identity", valid_configuration)
    except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
            subprocess.SubprocessError, SmokeBlocked):
        failure = True
    finally:
        for process in reversed(processes):
            invocation_id = next((child.get("invocation_id") for child in children
                                  if child.get("pid") == getattr(process, "pid", None)), "")
            cleanup_record = cleanup_owned(process, str(invocation_id))
            child = next((row for row in children
                          if row.get("invocation_id") == invocation_id), None)
            completed_at = cleanup_record.get("completed_at_ns")
            if (isinstance(child, dict) and type(completed_at) is int and
                    completed_at >= child.get("started_at_ns", 0)):
                child["ended_at_ns"] = completed_at
            if cleanup_record["status"] != "complete":
                cleanup_status = "interrupted"
        if cleanup_status == "complete" and failed_child_cleanup is not None:
            # An earlier cleanup failure remains visible even if a retry of the
            # owned cleanup operation later succeeds.
            if failed_child_cleanup.get("status") != "complete":
                cleanup_status = "interrupted"

    retry_outcome = "unknown"
    retry_child = next((child for child in children if child.get("role") == "valid_retry"), None)
    if retry is not None and isinstance(retry_child, dict):
        sequences = (retry.get("video_witness", {}).get("video_sequences")
                     if isinstance(retry.get("video_witness"), dict) else None)
        if (retry.get("run_nonce") == run_nonce and
                retry.get("invocation_id") == retry_child.get("invocation_id") and
                retry.get("pid") == retry_child.get("pid") and
                retry.get("process_start") == retry_child.get("process_start") and
                retry.get("route") == "retroarch_load_content" and
                retry.get("content_route") == "zip" and
                retry.get("content_sha256") == game_before and
                retry.get("configuration_identity") == valid_configuration and
                isinstance(failed_child_cleanup, dict) and
                type(failed_child_cleanup.get("completed_at_ns")) is int and
                failed_child_cleanup["completed_at_ns"] < retry_child.get("started_at_ns", 0) and
                isinstance(sequences, list) and len(sequences) >= 2 and
                all(type(value) is int and value > 0 for value in sequences) and
                sequences == sorted(set(sequences)) and
                isinstance(retry.get("video_witness"), dict) and
                retry["video_witness"].get("status") == "complete" and
                retry["video_witness"].get("policy") == "adapter_video" and
                cleanup_status == "complete"):
            retry_outcome = "pass"
        elif retry is not None:
            retry_outcome = "fail"
        else:
            retry_outcome = "unknown"

    progress_after_recovery = _phase08_recovery_directory_snapshot(progress)
    scratch_after_recovery = _phase08_recovery_directory_snapshot(scratch)

    notification_outcome = "unknown"
    failed_child = next((child for child in children if child.get("role") == "missing_sm1"), None)
    if isinstance(notification, dict) and isinstance(failed_child, dict):
        notification_outcome = ("pass" if
            notification.get("run_nonce") == run_nonce and
            notification.get("invocation_id") == failed_child.get("invocation_id") and
            notification.get("pid") == failed_child.get("pid") and
            notification.get("process_start") == failed_child.get("process_start") and
            notification.get("recognition") == "missing_sm1_visible" else "unknown")
    progress_after_rejection = progress_after_rejection or []
    scratch_after_rejection = scratch_after_rejection or []
    progress_after_recovery = progress_after_recovery or []
    scratch_after_recovery = scratch_after_recovery or []
    progress_sentinels = {row.get("name") for row in progress_before or []}
    expected_sentinels = {"phase08-sram-sentinel.bin", "phase08-state-sentinel.bin"}
    sentinel_outcome = "unknown"
    if progress_before is not None and scratch_before is not None:
        sentinel_outcome = "pass" if (
            expected_sentinels <= progress_sentinels and
            progress_before == progress_after_rejection == progress_after_recovery and
            scratch_after_rejection == scratch_after_recovery and
            sha256(source_game) == game_before and sha256(source_bios) == bios_before and
            cleanup_status == "complete" and isinstance(failed_child_cleanup, dict) and
            failed_child_cleanup.get("status") == "complete") else "fail"
    observation = {
        "run_nonce": run_nonce, "child_invocations": children,
        "bad_bios_derivation": derivation,
        "source_inputs": {"game_zip": str(source_game.resolve()),
                          "bios_zip": str(source_bios.resolve())},
        "notification": notification, "notification_attempts": notification_attempts,
        "retry": retry,
        "failed_child_cleanup": failed_child_cleanup,
        "sentinels": {"progress_before": progress_before,
                      "progress_after_rejection": progress_after_rejection,
                      "progress_after_recovery": progress_after_recovery,
                      "scratch_before": scratch_before,
                      "scratch_after_rejection": scratch_after_rejection,
                      "scratch_after_recovery": scratch_after_recovery,
                      "game_zip_sha256_before": game_before,
                      "game_zip_sha256_after": sha256(source_game),
                      "bios_zip_sha256_before": bios_before,
                      "bios_zip_sha256_after": sha256(source_bios),
                      "cleanup_status": cleanup_status},
        "notification_outcome": notification_outcome,
        "retry_outcome": retry_outcome,
        "sentinel_outcome": sentinel_outcome,
        "outcome": "pass" if notification_outcome == retry_outcome == sentinel_outcome == "pass" else "unknown",
    }
    return {"run_nonce": run_nonce, "child_invocations": children,
            **{key: identity_context[key] for key in
               ("input_identity", "code_identity", "frontend_identity", "configuration_identity")},
            "recovery_observation": observation,
            "status": "complete" if observation["outcome"] == "pass" and not failure else "incomplete"}


class SmokeBlocked(RuntimeError):
    def __init__(self, stage: str, detail: str, *, diagnostic: dict[str, object] | None = None) -> None:
        super().__init__(detail)
        self.stage = stage
        self.diagnostic = diagnostic
        self.availability = (
            "unavailable" if stage == "input" and "could not inject" in detail else None
        )


class OwnedPhase08RecoveryFrontend:
    """Own the two bounded RetroArch children used by ordinary ZIP recovery."""

    def __init__(self, *, core: dict[str, object], frontend_identity: dict[str, object],
                 configuration_identity: object, report_directory: Path,
                 host_services: dict[str, object] | None = None,
                 process_local_input: bool = False,
                 allow_foreground_activation: bool = False):
        if (type(process_local_input) is not bool or
                type(allow_foreground_activation) is not bool):
            raise SmokeBlocked("identity", "recovery input or activation option is invalid")
        if process_local_input and (
                not isinstance(configuration_identity, str) or
                re.fullmatch(r"[0-9a-f]{64}", configuration_identity) is None):
            raise SmokeBlocked("identity", "process-local recovery requires a configuration digest")
        self.core_identity = dict(core)
        self.frontend_identity = dict(frontend_identity)
        self.configuration_identity = configuration_identity
        self.process_local_input = process_local_input
        self.allow_foreground_activation = allow_foreground_activation
        self.report_directory = Path(report_directory).resolve(strict=True)
        self.host = dict(host_services or {})
        self.owned: dict[int, dict[str, object]] = {}
        self.run_nonce: str | None = None

    def services(self) -> dict[str, object]:
        return {
            "launch_invalid": self.launch_invalid,
            "observe_notification": self.observe_notification,
            "retry_valid": self.retry_valid,
            "release_neutral_input": self.release_neutral_input,
            "cleanup_child": self.cleanup_child,
            "clock_ns": self._clock_ns,
        }

    def _host(self, name: str, fallback):
        value = self.host.get(name)
        return value if callable(value) else fallback

    def _clock_ns(self) -> int:
        return int(self._host("clock_ns", time.time_ns)())

    def _path_is_owned(self, path: Path, root: Path) -> bool:
        try:
            return (not path.is_symlink() and path.resolve(strict=True).is_relative_to(
                root.resolve(strict=True)))
        except (OSError, RuntimeError, ValueError):
            return False

    def _validate_context(self, game_zip: Path, bios_zip: Path,
                          run_nonce: str, identity_context: dict[str, object]) -> None:
        if (self.run_nonce not in (None, run_nonce) or
                identity_context.get("frontend_identity") != self.frontend_identity or
                identity_context.get("configuration_identity") != self.configuration_identity):
            raise SmokeBlocked("identity", "recovery run identity changed")
        code = identity_context.get("code_identity")
        sources = code.get("frontend_sources") if isinstance(code, dict) else None
        if (not isinstance(sources, dict) or
                sources.get("core_sha256") != self.core_identity.get("sha256")):
            raise SmokeBlocked("identity", "recovery core source identity changed")
        inputs = identity_context.get("input_identity")
        def input_row(role: str) -> dict[str, object] | None:
            if isinstance(inputs, dict):
                return inputs
            if isinstance(inputs, list):
                matches = [row for row in inputs if isinstance(row, dict) and row.get("role") == role]
                return matches[0] if len(matches) == 1 else None
            return None
        game_row = input_row("game_zip")
        bios_row = input_row("bios_zip")
        game_hash = (game_row.get("game_zip_sha256", game_row.get("sha256"))
                     if isinstance(game_row, dict) else None)
        if (not isinstance(game_hash, str) or re.fullmatch(r"[0-9a-f]{64}", game_hash) is None or
                not game_zip.is_file() or game_zip.is_symlink() or sha256(game_zip) != game_hash or
                not bios_zip.is_file() or bios_zip.is_symlink() or not zipfile.is_zipfile(bios_zip)):
            raise SmokeBlocked("identity", "recovery ZIP input identity is unavailable")
        if isinstance(bios_row, dict) and isinstance(bios_row.get("path"), str):
            source_bios = Path(bios_row["path"])
            expected_bios = bios_row.get("bios_zip_sha256", bios_row.get("sha256"))
            if (not isinstance(expected_bios, str) or
                    re.fullmatch(r"[0-9a-f]{64}", expected_bios) is None or
                    source_bios.is_symlink() or not source_bios.is_file() or
                    sha256(source_bios) != expected_bios):
                raise SmokeBlocked("identity", "accepted BIOS source identity changed")
        if (not self.core_identity.get("path") or
                not isinstance(self.core_identity.get("sha256"), str) or
                re.fullmatch(r"[0-9a-f]{64}", self.core_identity["sha256"]) is None):
            raise SmokeBlocked("identity", "recovery core identity is malformed")
        self.run_nonce = run_nonce

    def _validated_launch_inputs(self, *, game_zip: Path, bios_zip: Path,
                                 core: Path, captures: Path):
        args = argparse.Namespace(
            retroarch=Path("/Applications/RetroArch.app"), core=core,
            content=game_zip, timeout=120, capture_dir=captures,
            child_pid_file=None, content_route="zip", system_bios=bios_zip,
            comparison_bundle=core)
        validator = self._host("validate_inputs", None)
        if validator is not None:
            executable, observed_core, content, identity = validator(args)
            if (Path(observed_core).resolve(strict=True) != core.resolve(strict=True) or
                    Path(content).resolve(strict=True) != game_zip.resolve(strict=True) or
                    not isinstance(identity, dict) or
                    identity.get("content_route") != "zip" or
                    identity.get("content_kind") != "selected-mvs" or
                    any(identity.get(key) != value for key, value in self.frontend_identity.items())):
                raise SmokeBlocked("identity", "host launch identity did not match the pinned recovery inputs")
            return Path(executable), Path(observed_core), Path(content), identity

        if sys.platform != "darwin":
            raise SmokeBlocked("identity", "production frontend recovery is supported only on macOS")
        bundle = Path("/Applications/RetroArch.app")
        plist_path = bundle / "Contents" / "Info.plist"
        try:
            with plist_path.open("rb") as stream:
                info = plistlib.load(stream)
        except (OSError, plistlib.InvalidFileException):
            raise SmokeBlocked("identity", "pinned RetroArch bundle identity is unavailable") from None
        executable_name = info.get("CFBundleExecutable")
        executable = bundle / "Contents" / "MacOS" / str(executable_name or "")
        core_path = Path(str(self.core_identity["path"])).resolve(strict=True)
        expected_core = Path(core).resolve(strict=True)
        if (info.get("CFBundleIdentifier") != EXPECTED_BUNDLE_IDENTIFIER or
                str(info.get("CFBundleShortVersionString", "")) != EXPECTED_VERSION or
                not executable.is_file() or
                sha256(executable) != EXPECTED_EXECUTABLE_SHA256 or
                sha256(executable) != self.frontend_identity.get("retroarch_executable_sha256") or
                core_path != expected_core or sha256(core_path) != self.core_identity.get("sha256") or
                self.frontend_identity.get("core_sha256") != self.core_identity.get("sha256") or
                game_zip.suffix.lower() != ".zip" or not zipfile.is_zipfile(game_zip)):
            raise SmokeBlocked("identity", "pinned RetroArch, core or ZIP input changed")
        identity = {
            "retroarch_version": EXPECTED_VERSION,
            "retroarch_executable_sha256": EXPECTED_EXECUTABLE_SHA256,
            "core_sha256": self.core_identity["sha256"],
            "content_kind": "selected-mvs", "content_route": "zip",
            "bundle_id": EXPECTED_BUNDLE_IDENTIFIER,
        }
        if any(identity.get(key) != value for key, value in self.frontend_identity.items()
               if key in identity):
            raise SmokeBlocked("identity", "current frontend identity differs from the frozen identity")
        return executable, core_path, game_zip.resolve(strict=True), identity

    @staticmethod
    def _configuration_digest(text: str) -> str:
        destinations = {
            "content_history_path", "savefile_directory", "savestate_directory",
            "system_directory", "cache_directory", "screenshot_directory", "log_dir",
            "playlist_directory", "content_history_directory", "content_favorites_directory",
            "content_image_history_directory", "content_music_history_directory",
            "content_video_directory",
        }
        lines = []
        for line in text.splitlines():
            key = line.partition("=")[0].strip()
            lines.append(f'{key} = "<private-destination>"' if key in destinations else line)
        return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()

    def _prepare_child(self, *, game_zip: Path, bios_zip: Path, system_directory: Path,
                       run_nonce: str, role: str, captures_root: Path,
                       progress: Path, identity_context: dict[str, object]) -> dict[str, object]:
        self._validate_context(game_zip, bios_zip, run_nonce, identity_context)
        if (not system_directory.is_dir() or system_directory.is_symlink() or
                (system_directory / "neogeo.zip").resolve(strict=True) != bios_zip.resolve(strict=True)):
            raise SmokeBlocked("identity", "recovery BIOS is outside its isolated system directory")
        capture_root = Path(captures_root).resolve(strict=True)
        report_root = self.report_directory
        try:
            if not capture_root.is_relative_to(report_root) and not self.host:
                raise SmokeBlocked("identity", "recovery capture root escaped the private report directory")
        except (OSError, RuntimeError, ValueError):
            raise SmokeBlocked("identity", "recovery capture root is unavailable") from None
        invocation_id = uuid.uuid4().hex
        runtime = capture_root / "frontend-runtime"
        if runtime.exists() and (runtime.is_symlink() or not runtime.is_dir()):
            raise SmokeBlocked("identity", "recovery frontend runtime path is not private")
        runtime.mkdir(mode=0o700, exist_ok=True)
        child_root = runtime / invocation_id
        child_root.mkdir(mode=0o700)
        work, screenshots = child_root / "work", child_root / "captures"
        work.mkdir(mode=0o700)
        screenshots.mkdir(mode=0o700)
        savestates = work / "savestates" if self.process_local_input else None
        if savestates is not None:
            savestates.mkdir(mode=0o700)
        config = write_frontend_config(work, screenshots, direct_log=True,
                                       system_directory=system_directory,
                                       savestates=savestates,
                                       process_local_input=self.process_local_input)
        with config.open("a", encoding="utf-8") as stream:
            stream.write('config_save_on_exit = "false"\n')
        config_text = config.read_text(encoding="utf-8")
        if not validate_active_config_destinations(
                config_text, work, screenshots, system_directory=system_directory,
                savestates=savestates, process_local_input=self.process_local_input):
            raise SmokeBlocked("identity", "recovery frontend destination configuration is invalid")
        config_digest = sha256(config)
        if (isinstance(self.configuration_identity, str) and
                self._configuration_digest(config_text) != self.configuration_identity):
            raise SmokeBlocked("identity", "recovery frontend configuration differs from the frozen identity")
        log, process_log = work / "retroarch.log", work / "process-output.log"
        log.touch(mode=0o600)
        return {
            "invocation_id": invocation_id, "role": role, "work": work,
            "captures": screenshots, "config": config, "config_sha256": config_digest,
            "log": log, "process_log": process_log, "system_directory": system_directory,
            "bios_sha256": sha256(bios_zip), "game_sha256": sha256(game_zip),
            "progress": progress,
        }

    def _start_child(self, game_zip: Path, bios_zip: Path, progress: Path,
                     system_directory: Path, run_nonce: str,
                     identity_context: dict[str, object], role: str) -> dict[str, object]:
        core = Path(str(self.core_identity["path"])).resolve(strict=True)
        fields = self._prepare_child(
            game_zip=game_zip, bios_zip=bios_zip, system_directory=system_directory,
            run_nonce=run_nonce, role=role,
            captures_root=Path(identity_context.get("_capture_root", "")),
            progress=progress, identity_context=identity_context)
        executable, core, content, identity = self._validated_launch_inputs(
            game_zip=game_zip, bios_zip=bios_zip, core=core, captures=fields["captures"])
        # A fresh core log is bounded and invocation-owned. Its writer is closed
        # in the launch window after Popen returns, even on partial initialization.
        stream = fields["process_log"].open("xb")
        sink = BoundedFrontendLog(stream)
        try:
            sink.__enter__()
        except BaseException:
            stream.close()
            raise
        process = None
        entry = {**fields, "process": None, "pid": None, "stream": stream, "sink": sink,
                 "collector": None, "process_start": None, "cleaned": False,
                 "cleanup_error": None, "released": False,
                 "executable": executable, "observed_core": core,
                 "deadline_monotonic": self._host("monotonic", time.monotonic)() + 120.0}
        command = [str(executable), "--verbose", "--max-frames=8192", "--no-patch",
                   "--sram-mode=noload-nosave", "--config", str(fields["config"]),
                   "-L", str(core), str(content)]
        if role == "missing_sm1":
            # Pinned RA 1.22.2 retroarch.c parses this flag to retain its menu
            # after CLI load rejection, so the real error can be presented.
            command.insert(command.index("-L"), "--load-menu-on-error")
        try:
            with self._host("launch_window", launch_window)():
                process = self._host("popen", subprocess.Popen)(
                    command, stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL, stderr=sink.writer,
                    start_new_session=True)
                entry["process"] = process
                self.owned[id(process)] = entry
                sink.close_writer()
                pid = getattr(process, "pid", None)
                if type(pid) is not int or pid <= 0:
                    raise SmokeBlocked("launch", "owned recovery child has no valid PID")
                entry["pid"] = pid
                start_reader = self._host("read_process_start", _read_owned_process_start)
                process_start = start_reader(pid)
                if not isinstance(process_start, str) or not process_start:
                    raise SmokeBlocked("identity", "owned recovery process-start identity is unavailable")
                invocation_started = self._clock_ns()
                entry["process_start"] = process_start
                entry["collector"] = MVSObservationCollector(process, fields["process_log"],
                                                               fields["invocation_id"])
                entry["collector"].log_guard = sink
                entry["collector"].expect_mask(0)
                entry["invocation"] = {
                    "run_nonce": run_nonce, "invocation_id": fields["invocation_id"],
                    "pid": pid, "process_start": process_start,
                    "started_at_ns": invocation_started,
                    "ended_at_ns": invocation_started,
                    "capture_deadline_ns": invocation_started + 12_000_000_000,
                    "content_route": "zip", "content_sha256": fields["game_sha256"],
                    "launch_configuration_sha256": fields["config_sha256"],
                }
            if process is None or frontend_exited(process):
                raise SmokeBlocked("launch", "owned recovery child exited before readiness")
            if sha256(fields["config"]) != fields["config_sha256"]:
                raise SmokeBlocked("identity", "recovery launch configuration changed during startup")
            return entry
        except BaseException:
            if process is not None:
                try:
                    self.cleanup_child(process)
                except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
                        subprocess.SubprocessError, SmokeBlocked):
                    pass
            else:
                sink.close_writer()
                sink.finish()
                stream.close()
            raise

    def _entry(self, process: object) -> dict[str, object] | None:
        entry = self.owned.get(id(process))
        if (not isinstance(entry, dict) or entry.get("process") is not process or
                getattr(process, "pid", None) != entry.get("pid")):
            return None
        return entry

    def launch_invalid(self, game_zip: Path, bios_zip: Path, progress: Path,
                       system_directory: Path, run_nonce: str,
                       identity_context: dict[str, object]) -> dict[str, object]:
        entry = self._start_child(game_zip, bios_zip, progress, system_directory,
                                  run_nonce, identity_context, "missing_sm1")
        return {"process": entry["process"], "invocation": entry["invocation"]}

    def observe_notification(self, process: object,
                            invocation: dict[str, object]) -> dict[str, object]:
        entry = self._entry(process)
        if entry is None or invocation.get("invocation_id") != entry["invocation_id"]:
            return {"outcome": "unknown", "witness": None}
        collector = entry.get("collector")
        attempts = []
        unknown = {"outcome": "unknown", "witness": None, "attempts": attempts}
        try:
            if not isinstance(collector, MVSObservationCollector):
                return unknown
            monotonic = self._host("monotonic", time.monotonic)
            sleep = self._host("sleep", time.sleep)
            capture_deadline = invocation.get("capture_deadline_ns", invocation["ended_at_ns"])
            remaining_wall = (capture_deadline - self._clock_ns()) / 1_000_000_000
            deadline = monotonic() + min(12.0, max(0.0, remaining_wall))
            capture_root = Path(invocation.get("capture_root", entry["captures"]))
            if (capture_root.is_symlink() or not capture_root.is_dir() or
                    not capture_root.resolve(strict=True).is_relative_to(entry["captures"].resolve(strict=True))):
                return unknown
            result = unknown
            while monotonic() < deadline and self._clock_ns() <= capture_deadline:
                if collector.drain() or frontend_exited(process):
                    return unknown
                foreground = self._host("frontmost_pid", frontmost_pid)()
                if foreground != process.pid:
                    if not self.allow_foreground_activation:
                        return unknown
                    if deadline - monotonic() < OWNED_PID_ACTIVATION_PROCESS_TIMEOUT_SECONDS:
                        break
                    activate = self._host(
                        "activate_owned_frontend_pid", activate_owned_frontend_pid)
                    ready = activate(process) is True
                else:
                    ready = True
                if ready:
                    attempt_root = capture_root / ("notification-attempt-" + uuid.uuid4().hex)
                    attempt_root.mkdir(mode=0o700)
                    result = observe_missing_sm1_notification(
                        process=process, invocation=invocation, capture_root=attempt_root,
                        capture_window=self.host.get("capture_window"),
                        read_foreground_pid=self._host("frontmost_pid", frontmost_pid),
                        read_process_start=self._host("read_process_start", _read_owned_process_start),
                        recognize=self.host.get("recognize"), clock_ns=self._clock_ns)
                    attempts.append(dict(result))
                    if any(attempt_root.glob("*.oversize.json")):
                        attempts[-1] = {"outcome": "unknown", "witness": None,
                                        "reason": "retained_png_budget_exceeded"}
                        return unknown
                    retained_bytes = 0
                    for path in capture_root.rglob("*.png"):
                        if path.is_symlink():
                            return unknown
                        retained_bytes += path.stat().st_size
                    if retained_bytes > TITLE_CAPTURE_MAX_BYTES:
                        for path in attempt_root.rglob("*.png"):
                            remaining = max(0, TITLE_CAPTURE_MAX_BYTES -
                                            (retained_bytes - path.stat().st_size))
                            _discard_oversized_capture(path, remaining)
                        attempts[-1] = {"outcome": "unknown", "witness": None,
                                        "reason": "retained_png_budget_exceeded"}
                        return unknown
                    if result.get("outcome") == "pass":
                        break
                    if retained_bytes >= TITLE_CAPTURE_MAX_BYTES:
                        break
                remaining = deadline - monotonic()
                if remaining <= 0:
                    break
                sleep(min(0.1, remaining))
            if result.get("outcome") != "pass":
                return {**result, "attempts": attempts}
            settle_deadline = monotonic() + 0.25
            while True:
                if collector.drain() or frontend_exited(process):
                    return unknown
                remaining = settle_deadline - monotonic()
                if remaining <= 0:
                    break
                sink = entry.get("sink")
                if isinstance(sink, BoundedFrontendLog):
                    sink.thread.join(min(0.005, remaining))
                sleep(min(0.005, remaining))
            return {**result, "attempts": attempts}
        except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
                subprocess.SubprocessError, SmokeBlocked):
            return unknown

    def retry_valid(self, game_zip: Path, bios_zip: Path, progress: Path,
                    system_directory: Path, run_nonce: str,
                    identity_context: dict[str, object]) -> dict[str, object]:
        entry = self._start_child(game_zip, bios_zip, progress, system_directory,
                                  run_nonce, identity_context, "valid_retry")
        invocation = entry["invocation"]
        collector = entry.get("collector")
        try:
            monotonic = self._host("monotonic", time.monotonic)
            sleep = self._host("sleep", time.sleep)
            deadline = entry.get("deadline_monotonic")
            if (type(deadline) not in (int, float) or
                    not math.isfinite(float(deadline))):
                raise SmokeBlocked("observations", "valid recovery deadline is unavailable")
            videos: list[dict[str, object]] = []
            while True:
                if not isinstance(collector, MVSObservationCollector):
                    raise SmokeBlocked("observations", "recovery video collector is unavailable")
                records = collector.drain()
                videos = [row for row in records if row.get("event_kind") == "V"]
                if (len(videos) >= 2 and
                        all(row.get("sampled_mask") == 0 for row in videos[-2:]) and
                        videos[-2]["successful_video_sequence"] <
                        videos[-1]["successful_video_sequence"]):
                    break
                if frontend_exited(entry["process"]):
                    raise SmokeBlocked("observations", "valid recovery child exited before video")
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise SmokeBlocked("observations", "valid recovery video timed out")
                sleep(min(0.005, remaining))
            if sha256(entry["config"]) != entry["config_sha256"]:
                raise SmokeBlocked("identity", "valid recovery launch configuration changed")
            if (self._host("read_process_start", _read_owned_process_start)(entry["pid"]) !=
                    invocation["process_start"] or frontend_exited(entry["process"])):
                raise SmokeBlocked("identity", "valid recovery child ownership changed before video receipt")
            ended = self._clock_ns()
            receipt = {
                "run_nonce": run_nonce, "invocation_id": invocation["invocation_id"],
                "pid": invocation["pid"], "process_start": invocation["process_start"],
                "started_at_ns": invocation["started_at_ns"], "ended_at_ns": ended,
                "route": "retroarch_load_content", "content_route": "zip",
                "content_sha256": entry["game_sha256"],
                "configuration_identity": {
                    "base_identity": identity_context["configuration_identity"],
                    "system_directory": str(Path(system_directory).resolve()),
                    "system_bios_sha256": entry["bios_sha256"],
                },
                "launch_configuration_sha256": entry["config_sha256"],
                "video_witness": {"status": "complete", "policy": "adapter_video",
                                  "video_sequences": [row["successful_video_sequence"]
                                                      for row in videos[-2:]]},
            }
            return {"process": entry["process"], "invocation": invocation, "receipt": receipt}
        except BaseException:
            # The orchestrator can't clean a callback that failed before return.
            try:
                self.release_neutral_input(entry["process"])
            finally:
                self.cleanup_child(entry["process"])
            raise

    def release_neutral_input(self, process: object) -> None:
        entry = self._entry(process)
        if entry is None:
            raise SmokeBlocked("input", "refusing neutral release for a foreign frontend")
        release = self._host("release_neutral_input", None)
        if release is not None:
            release(process)
        else:
            HeldMVSKeys(process).release_all()
        entry["released"] = True

    def cleanup_child(self, process: object) -> None:
        entry = self._entry(process)
        if entry is None:
            raise SmokeBlocked("unload", "refusing cleanup for a foreign frontend")
        if entry.get("cleaned") is True:
            return
        first_error = None
        try:
            try:
                if (entry.get("config").is_symlink() or
                        sha256(entry["config"]) != entry.get("config_sha256")):
                    raise SmokeBlocked("identity", "recovery launch configuration changed before cleanup")
                if not self.host:
                    executable = Path(entry["executable"])
                    observed_core = Path(entry["observed_core"])
                    if (sha256(executable) != self.frontend_identity.get(
                            "retroarch_executable_sha256") or
                            sha256(observed_core) != self.core_identity.get("sha256")):
                        raise SmokeBlocked("identity", "pinned executable or core changed during recovery")
            except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
                    SmokeBlocked) as error:
                first_error = error
            reaper = self._host("reap_frontend", reap_frontend)
            try:
                if not frontend_exited(process):
                    terminate = self._host("terminate_frontend", None)
                    if terminate is not None:
                        terminate(process)
                    elif not frontend_exited(process):
                        # The owned unreaped child pins this PID. Avoid Popen's
                        # implicit poll/reap before the process-group sweep.
                        try:
                            os.kill(process.pid, signal.SIGTERM)
                        except ProcessLookupError:
                            pass
                result = reaper(process, 2.0)
                if result is None:
                    raise SmokeBlocked("unload", "owned recovery child exceeded cleanup deadline")
            except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
                    subprocess.SubprocessError, SmokeBlocked) as error:
                first_error = error
                try:
                    self._host("kill_launched_group", kill_launched_group)(process)
                except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
                        subprocess.SubprocessError, SmokeBlocked):
                    pass
                try:
                    # Exit can race termination or the first bounded wait. Always
                    # retry the owned reaper after the group sweep; WNOWAIT keeps
                    # an exited leader pinned until this sweep has run.
                    reaper(process, 2.0)
                except (OSError, RuntimeError, TypeError, ValueError, AttributeError,
                        subprocess.SubprocessError, SmokeBlocked):
                    pass
        finally:
            sink = entry.get("sink")
            stream = entry.get("stream")
            try:
                if isinstance(sink, BoundedFrontendLog):
                    sink.close_writer()
                    sink.finish()
                    sink.check()
            except (OSError, RuntimeError, ValueError, AttributeError, SmokeBlocked) as error:
                if first_error is None:
                    first_error = error
            finally:
                try:
                    if stream is not None and not getattr(stream, "closed", True):
                        stream.close()
                except OSError as error:
                    if first_error is None:
                        first_error = error
        if getattr(process, "returncode", None) is None:
            raise SmokeBlocked("unload", "owned recovery child remains unreaped after bounded cleanup")
        entry["cleaned"] = first_error is None
        entry["cleanup_error"] = (None if first_error is None else type(first_error).__name__)
        if first_error is not None:
            raise SmokeBlocked("unload", "owned recovery cleanup was interrupted") from first_error


def create_phase08_recovery_services(
        *, core: dict[str, object], frontend_identity: dict[str, object],
        configuration_identity: object, report_directory: Path,
        host_services: dict[str, object] | None = None,
        process_local_input: bool = False,
        allow_foreground_activation: bool = False) -> dict[str, object]:
    """Construct inert callbacks for the owned ordinary-ZIP recovery lifecycle."""
    if (not isinstance(core, dict) or not isinstance(frontend_identity, dict) or
            configuration_identity is None or
            not isinstance(report_directory, (str, Path))):
        raise SmokeBlocked("identity", "recovery service factory inputs are incomplete")
    if host_services is not None and not isinstance(host_services, dict):
        raise SmokeBlocked("identity", "recovery test host services are malformed")
    owner = OwnedPhase08RecoveryFrontend(
        core=core, frontend_identity=frontend_identity,
        configuration_identity=configuration_identity,
        report_directory=Path(report_directory), host_services=host_services,
        process_local_input=process_local_input,
        allow_foreground_activation=allow_foreground_activation)
    return owner.services()


def extract_rastate_mem(container: bytes) -> bytes:
    """Return the single uncompressed core payload from a bounded RASTATE1 file.

    Framing follows RetroArch 1.22.2 at pinned commit
    69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576: an 8-byte file header,
    little-endian 8-byte block headers, 8-byte padded payloads, and a final
    zero-size END block. The core receives only the unaligned MEM payload.
    """
    if not isinstance(container, bytes) or len(container) > RASTATE_MAX_BYTES:
        raise SmokeBlocked("state-container", "RASTATE file exceeds its byte bound")
    if len(container) < 24 or container[:8] != b"RASTATE\x01":
        raise SmokeBlocked("state-container", "unsupported RASTATE header or compression")

    cursor = 8
    seen: set[bytes] = set()
    order = {b"RPLY": 0, b"MEM ": 1, b"ACHV": 2}
    last_order = -1
    mem_payload: bytes | None = None
    ended = False
    for _ in range(RASTATE_MAX_BLOCKS):
        if cursor > len(container) or len(container) - cursor < 8:
            raise SmokeBlocked("state-container", "truncated RASTATE block header")
        marker = container[cursor:cursor + 4]
        block_size = int.from_bytes(container[cursor + 4:cursor + 8], "little")
        cursor += 8
        if marker == b"END ":
            if block_size != 0 or cursor != len(container):
                raise SmokeBlocked("state-container", "invalid RASTATE end block or trailing bytes")
            ended = True
            break
        if marker not in order or marker in seen or order[marker] <= last_order:
            raise SmokeBlocked("state-container", "duplicate, unknown, or misordered RASTATE block")
        if block_size == 0 or block_size > RASTATE_MAX_BLOCK_BYTES:
            raise SmokeBlocked("state-container", "RASTATE block size is outside its bound")
        padded_size = (block_size + RASTATE_BLOCK_ALIGNMENT - 1) & ~(RASTATE_BLOCK_ALIGNMENT - 1)
        if padded_size < block_size or padded_size > len(container) - cursor:
            raise SmokeBlocked("state-container", "truncated or overflowing RASTATE block")
        block_end = cursor + block_size
        padded_end = cursor + padded_size
        if any(container[block_end:padded_end]):
            raise SmokeBlocked("state-container", "RASTATE alignment padding is not zero")
        seen.add(marker)
        last_order = order[marker]
        if marker == b"MEM ":
            mem_payload = container[cursor:block_end]
        cursor = padded_end
    if not ended or mem_payload is None or b"MEM " not in seen:
        raise SmokeBlocked("state-container", "RASTATE requires one complete MEM block and END")
    if not mem_payload.startswith(b"GNST"):
        raise SmokeBlocked("state-container", "RASTATE MEM payload is not a native GNST state")
    return mem_payload


def parse_continuation_observations(
        log: bytes, *, require_post_suffix_state: bool = False) -> dict[str, object]:
    """Parse a bounded capture/restore, optional paused snapshot, and four frames."""
    prefix = b"glueyneo: continuation "
    if not isinstance(log, bytes) or len(log) > CONTINUATION_LOG_MAX_BYTES:
        raise SmokeBlocked("continuation-observations", "continuation log exceeds its byte bound")
    selected: list[bytes] = []
    for line in log.splitlines(keepends=True):
        if prefix not in line:
            continue
        if not line.endswith(b"\n") or len(line) > 600 or line.count(prefix) != 1:
            raise SmokeBlocked("continuation-observations", "truncated continuation log record")
        selected.append(line[line.index(prefix):-1])
    selected_bytes = sum(len(line) + 1 for line in selected)
    if selected_bytes > CONTINUATION_RAW_MAX_BYTES or len(selected) > 10_000:
        raise SmokeBlocked("continuation-observations", "continuation records exceed their bound")
    if not selected:
        raise SmokeBlocked("continuation-observations", "continuation records are missing")

    def integer(value: str, maximum: int) -> int:
        if not value or not value.isascii() or not value.isdecimal():
            raise ValueError("invalid integer")
        number = int(value)
        if number > maximum:
            raise ValueError("integer exceeds bound")
        return number

    state = "capture"
    captures: list[dict[str, int]] = []
    capture: dict[str, int] | None = None
    restore: dict[str, int] | None = None
    restore_state: bytearray | None = None
    paused_states: list[dict[str, object]] = []
    frames: list[dict[str, object]] = []
    post_suffix_state: dict[str, int] | None = None
    current: dict[str, object] | None = None
    raw_kind: str | None = None
    raw_buffer: bytearray | None = None
    raw_expected = 0
    last_cycle = 0
    try:
        for raw_line in selected:
            if len(raw_line) > 600:
                raise ValueError("oversized record")
            text = raw_line[len(prefix):].decode("ascii")
            fields = text.split(" ")
            kind = fields[0]
            if kind == "S" and state in {"capture", "restore"} and len(fields) == 4:
                candidate = {
                    "state_bytes": integer(fields[1], 1024 * 1024),
                    "completed_frames": integer(fields[2], (1 << 64) - 1),
                    "executed_cycles": integer(fields[3], (1 << 64) - 1),
                }
                # A paused frontend can serialize twice at one boundary: the explicit
                # startup save and RetroArch's load-undo capture. Accept exactly one
                # identical duplicate before the restore marker; a repeated or later
                # capture must still advance.
                same_boundary_undo = (
                    state == "restore" and restore is None and len(captures) == 1 and
                    candidate == captures[-1])
                if (candidate["state_bytes"] < 72 or candidate["completed_frames"] == 0 or
                        (captures and not same_boundary_undo and (
                            candidate["state_bytes"] != captures[0]["state_bytes"] or
                            candidate["completed_frames"] <= captures[-1]["completed_frames"] or
                            candidate["executed_cycles"] <= captures[-1]["executed_cycles"]))):
                    raise ValueError("invalid capture boundary")
                captures.append(candidate)
                capture = captures[0]
                state = "restore"
            elif (kind == "S" and state == "frames" and not frames and
                  not paused_states and len(fields) == 4):
                # A frontend-triggered serialization while paused gives us the
                # effective state after RetroArch applies block_sram_overwrite.
                # It is accepted only before the measured post-load frames.
                candidate = {
                    "state_bytes": integer(fields[1], 1024 * 1024),
                    "completed_frames": integer(fields[2], (1 << 64) - 1),
                    "executed_cycles": integer(fields[3], (1 << 64) - 1),
                }
                if (candidate["state_bytes"] != captures[0]["state_bytes"] or
                        candidate["completed_frames"] < restore["completed_frames"] or
                        candidate["executed_cycles"] < restore["executed_cycles"]):
                    raise ValueError("invalid paused post-restore snapshot boundary")
                paused_states.append(candidate)
            elif kind == "R" and state == "restore" and len(fields) == 4 and captures:
                restore = {
                    "state_bytes": integer(fields[1], 1024 * 1024),
                    "completed_frames": integer(fields[2], (1 << 64) - 1),
                    "executed_cycles": integer(fields[3], (1 << 64) - 1),
                }
                last_capture = captures[-1]
                same_boundary = (
                    restore["completed_frames"] == last_capture["completed_frames"] and
                    restore["executed_cycles"] == last_capture["executed_cycles"])
                later_boundary = (
                    restore["completed_frames"] > last_capture["completed_frames"] and
                    restore["executed_cycles"] > last_capture["executed_cycles"])
                if (restore["state_bytes"] != captures[0]["state_bytes"] or
                        not (same_boundary or later_boundary)):
                    raise ValueError("restore boundary does not follow the latest capture")
                restore_state = bytearray()
                state = "restore-payload"
            elif kind == "M" and state == "restore-payload" and len(fields) == 4 and restore and restore_state is not None:
                frame = integer(fields[1], 0)
                offset = integer(fields[2], 1024 * 1024)
                encoded = fields[3]
                if (frame != 0 or not encoded or len(encoded) > CONTINUATION_CHUNK_BYTES * 2 or
                        len(encoded) % 2 or offset != len(restore_state)):
                    raise ValueError("invalid restored state chunk")
                chunk = bytes.fromhex(encoded)
                if len(chunk) > int(restore["state_bytes"]) - len(restore_state):
                    raise ValueError("restored state exceeds its exact extent")
                restore_state.extend(chunk)
                if len(restore_state) == int(restore["state_bytes"]):
                    restore["state"] = bytes(restore_state)
                    state = "frames"
            elif kind == "F" and state == "frames" and len(fields) == 5:
                frame = integer(fields[1], CONTINUATION_WINDOW_FRAMES)
                input_mask = integer(fields[2], MVS_INPUT_SUPPORTED_MASK)
                cycle_delta = integer(fields[3], (1 << 64) - 1)
                audio_frames = integer(fields[4], CONTINUATION_AUDIO_MAX_FRAMES)
                if (frame != len(frames) or frame >= CONTINUATION_WINDOW_FRAMES or
                        cycle_delta <= last_cycle or audio_frames == 0):
                    raise ValueError("invalid post-restore frame boundary")
                current = {"frame": frame, "input_mask": input_mask,
                           "cycle_delta": cycle_delta,
                           "audio_frames": audio_frames}
                raw_kind = "V"
                raw_buffer = bytearray()
                raw_expected = CONTINUATION_VIDEO_BYTES
                state = "video"
                last_cycle = cycle_delta
            elif kind in {"V", "A"} and len(fields) == 4 and current and raw_buffer is not None:
                frame = integer(fields[1], CONTINUATION_WINDOW_FRAMES)
                offset = integer(fields[2], CONTINUATION_VIDEO_BYTES +
                                 CONTINUATION_AUDIO_MAX_FRAMES * 4)
                encoded = fields[3]
                if (kind != raw_kind or frame != current["frame"] or
                        not encoded or len(encoded) > CONTINUATION_CHUNK_BYTES * 2 or
                        len(encoded) % 2 or offset != len(raw_buffer)):
                    raise ValueError("invalid raw callback chunk")
                chunk = bytes.fromhex(encoded)
                if len(chunk) > raw_expected - len(raw_buffer):
                    raise ValueError("raw callback exceeds its exact frame extent")
                raw_buffer.extend(chunk)
                if len(raw_buffer) == raw_expected:
                    if raw_kind == "V":
                        current["video"] = bytes(raw_buffer)
                        raw_kind = "A"
                        raw_buffer = bytearray()
                        raw_expected = int(current["audio_frames"]) * 4
                        state = "audio"
                    else:
                        current["audio"] = bytes(raw_buffer)
                        frames.append(current)
                        current = None
                        raw_buffer = None
                        raw_kind = None
                        state = "frames"
            elif kind == "E" and state == "frames" and len(fields) == 2:
                completed = integer(fields[1], CONTINUATION_WINDOW_FRAMES)
                if completed != CONTINUATION_WINDOW_FRAMES or len(frames) != completed:
                    raise ValueError("continuation ended before all frames completed")
                state = "complete"
            elif kind == "S" and state == "complete" and post_suffix_state is None and len(fields) == 4 and restore:
                candidate = {
                    "state_bytes": integer(fields[1], 1024 * 1024),
                    "completed_frames": integer(fields[2], (1 << 64) - 1),
                    "executed_cycles": integer(fields[3], (1 << 64) - 1),
                }
                if (candidate["state_bytes"] != captures[0]["state_bytes"] or
                        candidate["completed_frames"] <
                        restore["completed_frames"] + CONTINUATION_WINDOW_FRAMES or
                        candidate["executed_cycles"] <= restore["executed_cycles"]):
                    raise ValueError("invalid post-suffix guest-state boundary")
                post_suffix_state = candidate
            else:
                raise ValueError("unexpected, duplicate, or incomplete continuation event")
    except (UnicodeDecodeError, ValueError, OverflowError) as error:
        raise SmokeBlocked("continuation-observations", "continuation records are malformed") from error
    if state != "complete" or capture is None or not captures or restore is None or len(frames) != CONTINUATION_WINDOW_FRAMES:
        raise SmokeBlocked("continuation-observations", "continuation window is incomplete")
    if require_post_suffix_state and post_suffix_state is None:
        raise SmokeBlocked("continuation-observations", "terminal post-suffix state event is missing")
    return {"capture": capture, "captures": captures, "restore": restore,
            "paused_states": paused_states, "frames": frames,
            "post_suffix_state": post_suffix_state,
            "record_bytes": selected_bytes}


def read_private_regular_file(path: Path, maximum: int) -> bytes:
    """Read one stable, bounded, no-follow file owned by the private invocation."""
    descriptor = -1
    try:
        before_path = path.lstat()
        if (not stat_module.S_ISREG(before_path.st_mode) or before_path.st_size > maximum):
            raise SmokeBlocked("state-container", "private evidence file is not a bounded regular file")
        descriptor = os.open(path, os.O_RDONLY | BINARY_FLAGS |
                             getattr(os, "O_NOFOLLOW", 0))
        before_fd = os.fstat(descriptor)
        identity = lambda item: (item.st_dev, item.st_ino, item.st_size, item.st_mtime_ns)
        if not stat_module.S_ISREG(before_fd.st_mode) or identity(before_fd) != identity(before_path):
            raise SmokeBlocked("state-container", "private evidence file changed before read")
        chunks: list[bytes] = []
        total = 0
        while total <= maximum:
            chunk = os.read(descriptor, min(1024 * 1024, maximum + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        after_fd = os.fstat(descriptor)
        after_path = path.lstat()
        if (total > maximum or identity(before_fd) != identity(after_fd) or
                identity(after_fd) != identity(after_path) or total != after_fd.st_size):
            raise SmokeBlocked("state-container", "private evidence file changed during read")
        return b"".join(chunks)
    except OSError as error:
        raise SmokeBlocked("state-container", "private evidence file is unavailable") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def preserve_private_unclassified_state(directory: Path, native_state: bytes) -> str:
    """Keep an unknown guest state only inside the mode-0700 attempt workspace."""
    root = directory.parent.parent
    digest = hashlib.sha256(native_state).hexdigest()
    target = root / f"unclassified-state-{digest[:24]}.gnst"
    try:
        root_info = root.lstat()
    except OSError as error:
        raise SmokeBlocked("state-container", "private state evidence workspace is unavailable") from error
    effective_uid = getattr(os, "geteuid", None)
    current_uid = effective_uid() if effective_uid is not None else None
    if (stat_module.S_ISLNK(root_info.st_mode) or not stat_module.S_ISDIR(root_info.st_mode) or
            not owner_only_mode(root_info.st_mode) or
            (current_uid is not None and root_info.st_uid != current_uid)):
        raise SmokeBlocked("state-container", "private state evidence workspace is not owner-only")
    descriptor = -1
    try:
        descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                             BINARY_FLAGS | getattr(os, "O_NOFOLLOW", 0), 0o600)
    except FileExistsError:
        if read_private_regular_file(target, len(native_state)) != native_state:
            raise SmokeBlocked("state-container", "private state evidence name collision")
        return digest
    except OSError as error:
        raise SmokeBlocked("state-container", "private state evidence could not be retained") from error
    try:
        with os.fdopen(descriptor, "wb") as stream:
            descriptor = -1
            stream.write(native_state)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError as error:
        try:
            target.unlink()
        except OSError:
            pass
        raise SmokeBlocked("state-container", "private state evidence could not be retained") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)
    return digest


def _mvs_state_memory_bounds(state: bytes) -> tuple[int, int]:
    """Return the bounded native GNST memory payload range."""
    if (not isinstance(state, bytes) or not 72 <= len(state) <= 1024 * 1024 or
            state[:4] != b"GNST" or int.from_bytes(state[8:12], "big") != 72 or
            int.from_bytes(state[12:16], "big") != len(state) or
            int.from_bytes(state[24:28], "big") not in {
                GNMV_PROFILE_MSX, GNMV_PROFILE_LB2} or
            int.from_bytes(state[64:68], "big") != 5):
        raise SmokeBlocked("state-container", "native MVS state header is invalid")
    cursor = 72
    memory_bounds: tuple[int, int] | None = None
    for expected_id in range(1, 6):
        if len(state) - cursor < 8:
            raise SmokeBlocked("state-container", "native MVS state section header is truncated")
        section_id = int.from_bytes(state[cursor:cursor + 4], "big")
        section_size = int.from_bytes(state[cursor + 4:cursor + 8], "big")
        cursor += 8
        if section_id != expected_id or section_size > len(state) - cursor:
            raise SmokeBlocked("state-container", "native MVS state sections are invalid")
        if section_id == 2:
            if section_size != MVS_GNST_MEMORY_BYTES:
                raise SmokeBlocked("state-container", "native MVS memory section has an invalid extent")
            memory_bounds = (cursor, section_size)
        cursor += section_size
    if cursor != len(state) or memory_bounds is None:
        raise SmokeBlocked("state-container", "native MVS state is incomplete")
    return memory_bounds


def extract_mvs_memory(state: bytes) -> bytes:
    """Extract the complete fixed memory section from native MVS GNST."""
    start, size = _mvs_state_memory_bounds(state)
    return state[start:start + size]


def extract_mvs_save_ram(state: bytes) -> bytes:
    """Extract exactly the fixed SAVE_RAM window from a validated native GNST."""
    memory = extract_mvs_memory(state)
    start = MVS_GNST_BACKUP_RAM_OFFSET
    end = start + MVS_GNST_BACKUP_RAM_BYTES
    return memory[start:end]


def public_save_guest_readback(state: bytes) -> str | None:
    """Classify the six read-before-write bytes retained in the guest work RAM."""
    memory = extract_mvs_memory(state)
    actual = bytes(memory[index] for index in range(6))
    if actual == bytes((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)):
        return "A"
    if actual == bytes((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6)):
        return "B"
    return None


def native_state_without_save_ram(state: bytes) -> bytes:
    """Return a comparison copy with only the modeled SRAM window zeroed."""
    memory_start, memory_size = _mvs_state_memory_bounds(state)
    if (MVS_GNST_BACKUP_RAM_OFFSET > memory_size or
            MVS_GNST_BACKUP_RAM_BYTES > memory_size - MVS_GNST_BACKUP_RAM_OFFSET):
        raise SmokeBlocked("state-container", "native MVS backup RAM window exceeds memory")
    result = bytearray(state)
    start = memory_start + MVS_GNST_BACKUP_RAM_OFFSET
    result[start:start + MVS_GNST_BACKUP_RAM_BYTES] = bytes(MVS_GNST_BACKUP_RAM_BYTES)
    return bytes(result)


def native_state_with_save_ram(state: bytes, source_state: bytes) -> bytes:
    """Compose a witness state from one machine history and another SRAM image."""
    memory_start, memory_size = _mvs_state_memory_bounds(state)
    source = extract_mvs_save_ram(source_state)
    if (MVS_GNST_BACKUP_RAM_OFFSET > memory_size or
            len(source) > memory_size - MVS_GNST_BACKUP_RAM_OFFSET):
        raise SmokeBlocked("state-container", "native MVS backup RAM window exceeds memory")
    result = bytearray(state)
    start = memory_start + MVS_GNST_BACKUP_RAM_OFFSET
    result[start:start + len(source)] = source
    return bytes(result)


def validate_sram_policy_outcome(policy: str, historical_state: bytes,
                                 current_state: bytes, effective_state: bytes,
                                 autosave_interval_seconds: int,
                                 independent_witness: object) -> dict[str, object]:
    """Verify the two declared SRAM outcomes against a reset-prefix witness."""
    if policy not in {"restore-history", "preserve-current"}:
        raise SmokeBlocked("sram-policy", "unknown fresh-process SRAM policy")
    if (type(autosave_interval_seconds) is not int or
            autosave_interval_seconds != 0):
        raise SmokeBlocked("sram-policy", "periodic autosave must be disabled during state operations")
    if not all(isinstance(state, bytes) for state in
               (historical_state, current_state, effective_state)):
        raise SmokeBlocked("sram-policy", "fresh-process policy state payload is unavailable")
    try:
        historical_sram = extract_mvs_save_ram(historical_state)
        current_sram = extract_mvs_save_ram(current_state)
        effective_sram = extract_mvs_save_ram(effective_state)
        historical_machine = native_state_without_save_ram(historical_state)
        effective_machine = native_state_without_save_ram(effective_state)
    except SmokeBlocked as error:
        raise SmokeBlocked("sram-policy", "fresh-process policy state payload is invalid") from error
    if historical_sram == current_sram:
        raise SmokeBlocked("sram-policy", "historical and current SRAM must be distinct before restore")
    if effective_machine != historical_machine:
        raise SmokeBlocked("sram-policy", "effective machine state differs from historical capture")
    if policy == "restore-history":
        expected_sram = historical_sram
        if effective_state != historical_state:
            raise SmokeBlocked("sram-policy", "historical policy did not restore the exact captured state")
        outcome = "historical"
    else:
        expected_sram = current_sram
        if effective_sram != current_sram:
            raise SmokeBlocked("sram-policy", "preserve-current policy did not retain current SRAM")
        outcome = "current"
    if effective_sram != expected_sram:
        raise SmokeBlocked("sram-policy", "effective SRAM bytes differ from the declared policy")
    channels = ("guest_state", "video_bytes", "pcm_bytes", "emulated_cycles")
    if (not isinstance(independent_witness, dict) or
            independent_witness.get("started_from_reset") is not True or
            independent_witness.get("prefix_replayed") is not True or
            independent_witness.get("independent_processes") is not True or
            type(independent_witness.get("assertions")) is not int or
            independent_witness["assertions"] <= 0 or
            not re.fullmatch(r"[0-9a-f]{64}", str(
                independent_witness.get("reset_prefix_trace_sha256", ""))) or
            not re.fullmatch(r"[0-9a-f]{64}", str(
                independent_witness.get("suffix_guest_state_sha256", ""))) or
            independent_witness.get("suffix_guest_state_sha256") !=
            independent_witness.get("reset_prefix_suffix_state_sha256") or
            independent_witness.get("checkpoint_mem_sha256") !=
            hashlib.sha256(effective_state).hexdigest()):
        raise SmokeBlocked("sram-policy", "independent reset-prefix witness is missing or stale")
    future = independent_witness.get("future_outputs")
    if (not isinstance(future, dict) or set(future) != set(channels) or
            any(future.get(channel) is not True for channel in channels)):
        raise SmokeBlocked("sram-policy", "independent future guest or callback output differs")
    return {
        "status": "pass",
        "policy": policy,
        "sram_outcome": outcome,
        "hybrid_state": policy == "preserve-current",
        "autosave_interval_seconds": 0,
        "historical_sram_sha256": hashlib.sha256(historical_sram).hexdigest(),
        "current_sram_sha256": hashlib.sha256(current_sram).hexdigest(),
        "effective_state_sha256": hashlib.sha256(effective_state).hexdigest(),
        "independent_reset_prefix_witness": {
            "started_from_reset": True,
            "prefix_replayed": True,
            "independent_processes": True,
            "assertions": independent_witness["assertions"],
            "checkpoint_mem_sha256": independent_witness["checkpoint_mem_sha256"],
            "reset_prefix_trace_sha256": independent_witness["reset_prefix_trace_sha256"],
            "suffix_guest_state_sha256": independent_witness["suffix_guest_state_sha256"],
            "reset_prefix_suffix_state_sha256":
                independent_witness["reset_prefix_suffix_state_sha256"],
            "future_outputs": {channel: True for channel in channels},
        },
        "future_channels": list(channels),
    }


def public_save_guest_sram_outcome(state: bytes) -> str | None:
    """Classify the public A/B fixture's six independently checked SRAM bytes."""
    save_ram = extract_mvs_save_ram(state)
    offsets = (0, 1, 0x1234, 0x1235, 0xFFFE, 0xFFFF)
    actual = bytes(save_ram[offset] for offset in offsets)
    if actual == bytes((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)):
        return "A"
    if actual == bytes((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6)):
        return "B"
    return None


def compare_frontend_trace(trace: bytes, observations: dict[str, object]) -> dict[str, int]:
    """Compare each exact raw frontend callback and cycle with native GNFO bytes."""
    frames = observations.get("frames")
    if (not isinstance(frames, list) or len(frames) != CONTINUATION_WINDOW_FRAMES or
            not isinstance(trace, bytes) or len(trace) > 8 * 1024 * 1024 or
            len(trace) < 12 or trace[:12] != b"GNFO" + struct.pack(">II", 1, 4)):
        raise SmokeBlocked("continuation-witness", "fresh native witness trace is malformed")
    cursor = 12
    prior_cycles = 0
    nonzero_audio = nonzero_video = 0
    for frame in frames:
        if len(trace) - cursor < 24:
            raise SmokeBlocked("continuation-witness", "fresh native witness frame is truncated")
        input_mask, = struct.unpack_from(">I", trace, cursor)
        elapsed_cycles, = struct.unpack_from(">Q", trace, cursor + 4)
        audio_frames, video_bytes, audio_bytes = struct.unpack_from(">III", trace, cursor + 12)
        cursor += 24
        if (input_mask != frame["input_mask"] or
                elapsed_cycles != frame["cycle_delta"] - prior_cycles or
                audio_frames != frame["audio_frames"] or
                video_bytes != CONTINUATION_VIDEO_BYTES or audio_bytes != audio_frames * 4 or
                video_bytes + audio_bytes > len(trace) - cursor):
            raise SmokeBlocked("continuation-witness", "native input, cycle, or callback extent differs")
        native_video = trace[cursor:cursor + video_bytes]
        cursor += video_bytes
        native_audio = trace[cursor:cursor + audio_bytes]
        cursor += audio_bytes
        if native_video != frame["video"] or native_audio != frame["audio"]:
            raise SmokeBlocked("continuation-witness", "raw callback video or core PCM differs")
        nonzero_video += sum(value != 0 for value in native_video)
        nonzero_audio += sum(sample != 0 for sample, in struct.iter_unpack("<h", native_audio))
        prior_cycles = frame["cycle_delta"]
    if cursor != len(trace):
        raise SmokeBlocked("continuation-witness", "native continuation trace has trailing bytes")
    return {"elapsed_cycles": prior_cycles, "nonzero_audio_samples": nonzero_audio,
            "nonzero_video_bytes": nonzero_video, "trace_bytes": len(trace)}


def require_matching_frontend_mem(observed_mem: object, extracted_mem: object) -> None:
    """Require the actual frontend restore payload to equal its saved RASTATE MEM."""
    if (not isinstance(observed_mem, bytes) or not isinstance(extracted_mem, bytes) or
            observed_mem != extracted_mem):
        raise SmokeBlocked("continuation-observations",
                           "actual loaded MEM differs from slot-zero state")


def parse_frontend_save_ram_queries(log: bytes) -> dict[str, object]:
    """Summarize the observer-only SAVE_RAM API queries made by RetroArch."""
    if not isinstance(log, bytes) or len(log) > MVS_FRONTEND_LOG_LIMIT:
        raise SmokeBlocked("continuation-observations", "frontend log exceeds its byte bound")
    text = log.decode("utf-8", errors="replace")
    sizes = re.findall(
        r"glueyneo: frontend queried MVS SAVE_RAM size: ([0-9]+) bytes", text)
    data_queries = text.count("glueyneo: frontend queried MVS SAVE_RAM data")
    size_bytes = int(sizes[-1]) if sizes else None
    if data_queries < 1 or size_bytes != MVS_GNST_BACKUP_RAM_BYTES:
        raise SmokeBlocked(
            "continuation-observations",
            "RetroArch did not query the expected MVS SAVE_RAM interface",
            diagnostic={"data_query_count": data_queries, "size_query_count": len(sizes),
                        "size_bytes": size_bytes},
        )
    return {"data_query_count": data_queries, "size_query_count": len(sizes),
            "size_bytes": size_bytes}


def _is_private_ignored_phase09_workspace(candidate: Path,
                                          repository: Path) -> bool:
    """Allow Phase 09's owner-only ignored output area, and no other checkout path."""
    private_root = repository / "local" / "qualification" / "phase09"
    absolute = Path(os.path.abspath(candidate))
    try:
        absolute.relative_to(private_root)
    except ValueError:
        return False
    try:
        ignored = subprocess.run(
            ["git", "check-ignore", "--quiet", "--",
             absolute.relative_to(repository).as_posix()],
            cwd=repository, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            check=False, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return False
    if ignored.returncode != 0:
        return False
    current = absolute
    private_prefix = repository / "local"
    while current != repository:
        try:
            info = current.lstat()
        except OSError:
            return False
        if (not stat_module.S_ISDIR(info.st_mode) or
                stat_module.S_ISLNK(info.st_mode)):
            return False
        if current == private_prefix or current.is_relative_to(private_prefix):
            if (not owner_only_mode(info.st_mode) or
                    (hasattr(os, "getuid") and info.st_uid != os.getuid())):
                return False
        current = current.parent
    try:
        repository_info = repository.lstat()
    except OSError:
        return False
    return (stat_module.S_ISDIR(repository_info.st_mode) and
            not stat_module.S_ISLNK(repository_info.st_mode))


def private_public_state_workspace(report_value: Path | None) -> tuple[Path, Path]:
    raw_root = os.environ.get("GLUEYNEO_FRONTEND_WORK")
    if not raw_root or report_value is None:
        raise SmokeBlocked("preflight", "private frontend workspace or report is unavailable")
    root_candidate = Path(raw_root)
    try:
        root_stat = root_candidate.lstat()
        root = root_candidate.resolve(strict=True)
    except OSError as error:
        raise SmokeBlocked("preflight", "private frontend workspace is unavailable") from error
    repository = Path(__file__).resolve().parents[2]
    inside_repository = root == repository or root.is_relative_to(repository)
    approved_private_output = _is_private_ignored_phase09_workspace(
        root_candidate, repository)
    if (stat_module.S_ISLNK(root_stat.st_mode) or not root.is_dir() or
            (inside_repository and not approved_private_output) or
            not owner_only_mode(root_stat.st_mode) or not os.access(root, os.W_OK)):
        raise SmokeBlocked(
            "preflight", "private frontend workspace must be outside Git or inside the owner-only ignored Phase 09 output area")
    report = report_value if report_value.is_absolute() else (Path.cwd() / report_value)
    try:
        parent = report.parent.resolve(strict=True)
        report_stat = report.lstat() if report.exists() or report.is_symlink() else None
    except OSError as error:
        raise SmokeBlocked("preflight", "private result report location is unavailable") from error
    if (not parent.is_relative_to(root) or report_stat is not None or
            report.suffix.lower() != ".json"):
        raise SmokeBlocked("preflight", "private result report must be a new JSON file inside the workspace")
    return root, parent / report.name


def write_private_public_state_report(path: Path, report: dict[str, object]) -> None:
    encoded = (json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    if len(encoded) > 64 * 1024:
        raise SmokeBlocked("report", "private result report exceeds its size bound")
    descriptor = -1
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                             BINARY_FLAGS | getattr(os, "O_NOFOLLOW", 0), 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            descriptor = -1
            if stream.write(encoded) != len(encoded):
                raise OSError("short report write")
    except OSError as error:
        raise SmokeBlocked("report", "private result report could not be retained") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def _read_frontend_log_with_identity(
        path: Path, *, expected_identity: tuple[int, int] | None = None
) -> tuple[bytes, tuple[int, int] | None]:
    """Read one bounded regular logfile and return the identity that supplied it."""
    descriptor = -1
    try:
        before_path = path.lstat()
    except FileNotFoundError:
        if expected_identity is not None:
            raise SmokeBlocked("observations", "frontend log disappeared before read")
        return b"", None
    try:
        if (not stat_module.S_ISREG(before_path.st_mode) or
                before_path.st_size > MVS_FRONTEND_LOG_LIMIT):
            raise SmokeBlocked("observations", "frontend log is not a bounded regular file")
        descriptor = os.open(path, os.O_RDONLY | BINARY_FLAGS |
                             getattr(os, "O_NOFOLLOW", 0) |
                             getattr(os, "O_NONBLOCK", 0))
        before_fd = os.fstat(descriptor)
        identity = lambda item: (item.st_dev, item.st_ino)
        if not stat_module.S_ISREG(before_fd.st_mode) or identity(before_fd) != identity(before_path):
            raise SmokeBlocked("observations", "frontend log changed before read")
        if expected_identity is not None and identity(before_fd) != expected_identity:
            raise SmokeBlocked("observations", "frontend log was replaced before read")
        chunks: list[bytes] = []
        remaining = before_fd.st_size
        while remaining:
            chunk = os.read(descriptor, min(1024 * 1024, remaining))
            if not chunk:
                raise SmokeBlocked("observations", "frontend log was truncated during read")
            chunks.append(chunk)
            remaining -= len(chunk)
        after_fd = os.fstat(descriptor)
        after_path = path.lstat()
        if (identity(before_fd) != identity(after_fd) or
                identity(after_fd) != identity(after_path) or
                after_fd.st_size < before_fd.st_size or
                after_fd.st_size > MVS_FRONTEND_LOG_LIMIT):
            raise SmokeBlocked("observations", "frontend log changed during read")
        return b"".join(chunks), identity(before_fd)
    except OSError as error:
        raise SmokeBlocked("observations", "frontend log could not be read safely") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def read_frontend_log(path: Path, *, expected_identity: tuple[int, int] | None = None) -> bytes:
    return _read_frontend_log_with_identity(
        path, expected_identity=expected_identity)[0]


def send_frontend_stdin_command(process, command: str) -> dict[str, object]:
    """Send one pinned RetroArch command over its private stdin pipe."""
    if not isinstance(command, str) or command not in FRONTEND_STDIN_COMMANDS:
        raise SmokeBlocked("input", "unsupported or batched RetroArch stdin command")
    requires_ready = bool(getattr(process, "_glueyneo_require_guest_ready", False))
    guest_ready = bool(getattr(process, "_glueyneo_guest_ready", False))
    cleanup_allowed = bool(getattr(process, "_glueyneo_cleanup_command_allowed", False))
    if (requires_ready and not guest_ready and command != "VERSION" and
            not (command == "QUIT" and cleanup_allowed)):
        raise SmokeBlocked("input", "owned frontend guest startup readiness was not established")
    if frontend_exited(process):
        raise SmokeBlocked("input", "RetroArch exited before the stdin command")
    stream = getattr(process, "stdin", None)
    if stream is None or getattr(stream, "closed", False):
        raise SmokeBlocked("input", "owned RetroArch stdin command pipe is unavailable")
    payload = (command + "\n").encode("ascii")
    try:
        written = stream.write(payload)
        stream.flush()
    except (BrokenPipeError, OSError, ValueError) as error:
        raise SmokeBlocked("input", "owned RetroArch stdin command pipe failed") from error
    if written != len(payload):
        raise SmokeBlocked("input", "owned RetroArch stdin command was not fully written")
    trace = getattr(process, "_glueyneo_command_trace", None)
    if isinstance(trace, list):
        trace.append(command)
    return {"command": command, "bytes_written": written}


def send_frontend_stdin_sequence(process, commands: tuple[str, ...]) -> dict[str, object]:
    """Write the one source-ordered frame-advance recovery sequence atomically.

    RetroArch 1.22.2 returns early from its special FRAMEADVANCE pause before
    save/replay hotkeys are checked. PAUSE_TOGGLE clears that mode; keeping the
    halt and save keys in the same stdin poll lets RetroArch process both before
    the next guest frame. The caller still verifies the save marker and neutral
    post-halt sample; a successful pipe write is not completion evidence.
    """
    if (not isinstance(commands, tuple) or
            commands not in FRONTEND_STDIN_COMMAND_SEQUENCES):
        raise SmokeBlocked("input", "unsupported or unbatched RetroArch command sequence")
    requires_ready = bool(getattr(process, "_glueyneo_require_guest_ready", False))
    guest_ready = bool(getattr(process, "_glueyneo_guest_ready", False))
    if requires_ready and not guest_ready:
        raise SmokeBlocked("input", "owned frontend guest startup readiness was not established")
    if frontend_exited(process):
        raise SmokeBlocked("input", "RetroArch exited before the stdin command sequence")
    stream = getattr(process, "stdin", None)
    if stream is None or getattr(stream, "closed", False):
        raise SmokeBlocked("input", "owned RetroArch stdin command pipe is unavailable")
    payload = ("\n".join(commands) + "\n").encode("ascii")
    try:
        written = stream.write(payload)
        stream.flush()
    except (BrokenPipeError, OSError, ValueError) as error:
        raise SmokeBlocked("input", "owned RetroArch stdin command sequence failed") from error
    if written != len(payload):
        raise SmokeBlocked("input", "owned RetroArch stdin command sequence was not fully written")
    trace = getattr(process, "_glueyneo_command_trace", None)
    if isinstance(trace, list):
        trace.extend(commands)
    return {"commands": list(commands), "bytes_written": written}


def wait_for_frontend_stdin_reply(process_log: Path, *, command: str,
                                  previous_size: int, process,
                                  deadline: float) -> str:
    """Read one bounded stdout response emitted by a pinned stdin query."""
    if (command not in {"VERSION", "GET_STATUS", "PLAY_REPLAY_SLOT 0"} or
            type(previous_size) is not int or
            previous_size < 0):
        raise SmokeBlocked("input", "invalid RetroArch stdin reply request")
    while time.monotonic() < deadline:
        if frontend_exited(process):
            exit_code = frontend_returncode(process)
            output = read_frontend_log(process_log)
            tail = output[previous_size:]
            protocol_lines = []
            for line in tail.splitlines():
                if (line == EXPECTED_VERSION.encode("ascii") or
                        line.startswith(b"GET_STATUS ") or
                        line.startswith(b"[Command] Command ")):
                    protocol_lines.append(
                        sanitize_diagnostic_text(
                            line.decode("utf-8", errors="replace"))[:256])
            raise SmokeBlocked(
                "input", "RetroArch exited before the stdin command reply",
                diagnostic={"schema": "glueyneo.frontend.stdin-reply-diagnostic.v1",
                            "command": command, "exit_code": exit_code,
                            "stdout_bytes_after_request": len(tail),
                            "stdout_tail_sha256": hashlib.sha256(tail).hexdigest(),
                            "protocol_lines": protocol_lines[-8:]},
            )
        current = read_frontend_log(process_log)
        if len(current) < previous_size:
            raise SmokeBlocked("input", "RetroArch stdout changed during command reply")
        for line in current[previous_size:].splitlines():
            if command == "VERSION" and line == EXPECTED_VERSION.encode("ascii"):
                return EXPECTED_VERSION
            if command == "GET_STATUS" and (
                    line == b"GET_STATUS CONTENTLESS" or re.fullmatch(
                        rb"GET_STATUS (?:PAUSED|PLAYING) [^\r\n]+,crc32=[0-9a-f]+", line)):
                return line.decode("ascii")
            if command == "PLAY_REPLAY_SLOT 0":
                if re.fullmatch(rb"PLAY_REPLAY_SLOT [0-9]+", line):
                    return line.decode("ascii")
                if line == b'[Command] Command "0" failed.':
                    raise SmokeBlocked("input", "pinned frontend rejected replay slot 0")
        time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("input", "RetroArch stdin command reply timed out")


def frontend_replay_eof_evidence(log: bytes) -> dict[str, object] | None:
    """Recognize one natural BSV EOF and its completion marker in RA output."""
    if not isinstance(log, bytes) or len(log) > MVS_FRONTEND_LOG_LIMIT:
        raise SmokeBlocked("observations", "frontend replay log exceeds its byte bound")
    eof_marker = b"[Replay] EOF after buttons"
    completion_marker = "[Replay] La relecture des touches pressées est terminée.".encode(
        "utf-8")
    lines = log.splitlines()
    eof_positions = [index for index, line in enumerate(lines) if eof_marker in line]
    completion_positions = [index for index, line in enumerate(lines)
                            if completion_marker in line]
    if len(eof_positions) > 1 or len(completion_positions) > 1:
        raise SmokeBlocked("observations", "frontend replay EOF marker repeated")
    if not eof_positions or not completion_positions:
        return None
    if eof_positions[0] >= completion_positions[0]:
        return None
    return {
        "status": "observed",
        "eof_marker_count": 1,
        "completion_marker_count": 1,
        "eof_line": eof_positions[0],
        "completion_line": completion_positions[0],
    }


def frontend_route_replay_eof_evidence(
        log: bytes, *, active_start_frame: int) -> dict[str, object] | None:
    """Validate selector EOF while allowing one later active-replay completion."""
    if (not isinstance(log, bytes) or len(log) > MVS_FRONTEND_LOG_LIMIT or
            type(active_start_frame) is not int or active_start_frame < 2):
        return None
    lines = log.splitlines()
    eof_marker = b"[Replay] EOF after buttons"
    completion_marker = "[Replay] La relecture des touches pressées est terminée.".encode(
        "utf-8")
    eof_positions = [index for index, line in enumerate(lines)
                      if eof_marker in line]
    completion_positions = [index for index, line in enumerate(lines)
                            if completion_marker in line]
    if (len(eof_positions) != 1 or not 1 <= len(completion_positions) <= 2 or
            eof_positions[0] >= completion_positions[0]):
        return None
    if len(completion_positions) == 2:
        active_sample = re.compile(rb"glueyneo: mvs S ([0-9]+) ")
        if not any(
                (match := active_sample.search(lines[index])) is not None and
                int(match.group(1)) >= active_start_frame
                for index in range(completion_positions[0] + 1,
                                   completion_positions[1])):
            return None
    return {
        "status": "observed",
        "eof_marker_count": 1,
        "completion_marker_count": 1,
        "extra_completion_marker_count": len(completion_positions) - 1,
        "eof_line": eof_positions[0],
        "completion_line": completion_positions[0],
    }


def frontend_savestate_redirect_path(log: bytes) -> Path | None:
    """Return RetroArch's one logged runtime savestate target when unambiguous."""
    if not isinstance(log, bytes) or len(log) > MVS_FRONTEND_LOG_LIMIT:
        raise SmokeBlocked("observations", "frontend savestate log exceeds its byte bound")
    text = log.decode("utf-8", errors="replace")
    paths = re.findall(r'\[Override\][^\r\n]*?"([^"\r\n]+\.state)"', text)
    if len(paths) != 1 or not Path(paths[0]).is_absolute():
        return None
    return Path(paths[0])


def wait_for_frontend_replay_eof(process_log: Path, process,
                                 deadline: float) -> dict[str, object]:
    """Wait for RetroArch to release its current BSV after its final record."""
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("input", "RetroArch exited before selector replay EOF")
        evidence = frontend_replay_eof_evidence(read_frontend_log(process_log))
        if evidence is not None:
            return evidence
        time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("input", "pinned frontend selector replay EOF was not observed")


def query_frontend_stdin(process, process_log: Path, command: str,
                         deadline: float) -> str:
    """Issue a single query and require its exact pinned protocol response."""
    if command not in {"VERSION", "GET_STATUS"}:
        raise SmokeBlocked("input", "unsupported RetroArch stdin query")
    before_size = len(read_frontend_log(process_log))
    send_frontend_stdin_command(process, command)
    return wait_for_frontend_stdin_reply(
        process_log, command=command, previous_size=before_size,
        process=process, deadline=deadline)


def continuation_marker_records(log: bytes) -> list[tuple[str, tuple[int, ...]]]:
    prefix = b"glueyneo: continuation "
    records: list[tuple[str, tuple[int, ...]]] = []
    for line in log.splitlines(keepends=True):
        if prefix not in line:
            continue
        if not line.endswith(b"\n") or len(line) > 600:
            raise SmokeBlocked("continuation-observations", "truncated continuation log record")
        try:
            fields = line[line.index(prefix) + len(prefix):-1].decode("ascii").split(" ")
            kind = fields[0]
            if kind in {"S", "R"} and len(fields) == 4:
                values = tuple(int(value) for value in fields[1:])
            elif kind == "F" and len(fields) == 5:
                values = tuple(int(value) for value in fields[1:])
            elif kind in {"E", "X"} and len(fields) == 2:
                values = (int(fields[1]),)
            elif kind in {"M", "V", "A"} and len(fields) == 4:
                continue
            else:
                raise ValueError("record shape")
            if any(value < 0 for value in values):
                raise ValueError("negative value")
            records.append((kind, values))
        except (UnicodeDecodeError, ValueError) as error:
            raise SmokeBlocked("continuation-observations", "malformed continuation marker") from error
    return records


def completed_continuation_frame_count(log: bytes) -> int:
    """Count frames only after their synchronous video and audio traces finish."""
    prefix = b"glueyneo: continuation "
    if not isinstance(log, bytes) or len(log) > CONTINUATION_LOG_MAX_BYTES:
        raise SmokeBlocked("continuation-observations", "continuation log exceeds its byte bound")
    restore = log.rfind(prefix + b"R ")
    if restore < 0:
        return 0

    complete = 0
    current: dict[str, int] | None = None
    for line in log[restore:].splitlines(keepends=True):
        if prefix not in line:
            continue
        if not line.endswith(b"\n"):
            # The frontend can append a callback record while this file is read.
            # The next poll will see the completed line.
            continue
        if len(line) > 600 or line.count(prefix) != 1:
            raise SmokeBlocked("continuation-observations", "invalid continuation callback chunk")
        try:
            fields = line[line.index(prefix) + len(prefix):-1].decode("ascii").split(" ")
            kind = fields[0]
            if kind == "R" and len(fields) == 4:
                complete = 0
                current = None
            elif kind == "F" and len(fields) == 5:
                frame, _input_mask, cycle_delta, audio_frames = (
                    int(value) for value in fields[1:])
                if (frame != complete or frame >= CONTINUATION_WINDOW_FRAMES or
                        cycle_delta <= 0 or not 0 < audio_frames <= CONTINUATION_AUDIO_MAX_FRAMES or
                        current is not None):
                    raise ValueError("invalid frame boundary")
                current = {"frame": frame, "video_bytes": 0,
                           "audio_bytes": 0, "audio_expected": audio_frames * 4}
            elif kind in {"V", "A"} and len(fields) == 4 and current is not None:
                frame, offset = (int(value) for value in fields[1:3])
                encoded = fields[3]
                if (frame != current["frame"] or not encoded or
                        len(encoded) > CONTINUATION_CHUNK_BYTES * 2 or len(encoded) % 2):
                    raise ValueError("invalid callback extent")
                chunk = bytes.fromhex(encoded)
                if kind == "V":
                    if current["audio_bytes"] or offset != current["video_bytes"]:
                        raise ValueError("nonsequential video callback")
                    next_offset = current["video_bytes"] + len(chunk)
                    if next_offset > CONTINUATION_VIDEO_BYTES:
                        raise ValueError("video callback exceeds its extent")
                    current["video_bytes"] = next_offset
                else:
                    if (current["video_bytes"] != CONTINUATION_VIDEO_BYTES or
                            offset != current["audio_bytes"]):
                        raise ValueError("audio callback precedes complete video")
                    next_offset = current["audio_bytes"] + len(chunk)
                    if next_offset > current["audio_expected"]:
                        raise ValueError("audio callback exceeds its extent")
                    current["audio_bytes"] = next_offset
                    if next_offset == current["audio_expected"]:
                        complete += 1
                        current = None
            elif kind in {"S", "M", "E", "X"}:
                continue
            else:
                raise ValueError("unexpected continuation record")
        except (UnicodeDecodeError, ValueError, OverflowError) as error:
            raise SmokeBlocked("continuation-observations", "malformed continuation callback trace") from error
    return complete


def parse_continuation_restore_states(log: bytes, *,
                                      allow_partial_tail: bool = False) -> list[bytes]:
    """Extract each complete native GNST payload emitted by a frontend restore."""
    if (not isinstance(log, bytes) or len(log) > MVS_FRONTEND_LOG_LIMIT or
            type(allow_partial_tail) is not bool):
        raise SmokeBlocked("continuation-observations", "frontend log exceeds its byte bound")
    prefix = b"glueyneo: continuation "
    restores: list[bytes] = []
    expected_size: int | None = None
    restored = bytearray()
    lines = log.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if prefix not in line:
            continue
        if not line.endswith(b"\n") or len(line) > 600 or line.count(prefix) != 1:
            if allow_partial_tail and index == len(lines) - 1 and not line.endswith(b"\n"):
                break
            raise SmokeBlocked("continuation-observations", "truncated continuation restore record")
        marker_offset = line.index(prefix)
        if line[:marker_offset] not in (b"", b"[INFO] ", b"[libretro INFO] "):
            raise SmokeBlocked("continuation-observations", "unexpected continuation restore prefix")
        try:
            fields = line[marker_offset + len(prefix):-1].decode("ascii").split(" ")
            kind = fields[0]
            if kind == "R" and len(fields) == 4:
                if expected_size is not None or len(restores) >= 16:
                    raise ValueError("nested or excessive restore")
                size, completed_frames, cycles = (int(value) for value in fields[1:])
                if not 72 <= size <= 1024 * 1024 or min(completed_frames, cycles) < 0:
                    raise ValueError("invalid restore boundary")
                expected_size = size
                restored = bytearray()
            elif kind == "M" and len(fields) == 4:
                if expected_size is None:
                    raise ValueError("payload without restore")
                frame, offset = int(fields[1]), int(fields[2])
                encoded = fields[3]
                if (frame != 0 or offset != len(restored) or not encoded or
                        len(encoded) > CONTINUATION_CHUNK_BYTES * 2 or
                        len(encoded) % 2):
                    raise ValueError("invalid restore chunk")
                chunk = bytes.fromhex(encoded)
                if len(chunk) > expected_size - len(restored):
                    raise ValueError("restore chunk exceeds exact extent")
                restored.extend(chunk)
                if len(restored) == expected_size:
                    if restored[:4] != b"GNST":
                        raise ValueError("restore payload is not GNST")
                    _mvs_state_memory_bounds(bytes(restored))
                    restores.append(bytes(restored))
                    expected_size = None
                    restored = bytearray()
            elif expected_size is not None:
                raise ValueError("restore payload was interrupted")
        except (UnicodeDecodeError, ValueError, OverflowError, SmokeBlocked) as error:
            raise SmokeBlocked("continuation-observations",
                               "continuation restore payloads are malformed") from error
    if expected_size is not None and not allow_partial_tail:
        raise SmokeBlocked("continuation-observations", "frontend restore payload is incomplete")
    return restores


def wait_for_continuation_restore_states(log: Path, count: int, process,
                                         deadline: float, *,
                                         expected_identity: tuple[int, int] | None = None
                                         ) -> list[bytes]:
    """Wait for complete chunked restore payloads after their early R markers."""
    if type(count) is not int or not 1 <= count <= 16:
        raise SmokeBlocked("continuation-observations", "invalid restore payload count")
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("continuation-observations",
                               "RetroArch exited before restore payload completion")
        restores = parse_continuation_restore_states(
            read_frontend_log(log, expected_identity=expected_identity),
            allow_partial_tail=True)
        if len(restores) >= count:
            return restores
        time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked(
        "continuation-observations", "frontend restore payload did not complete",
        diagnostic={"required_restore_count": count,
                    "complete_restore_count": len(restores) if "restores" in locals() else 0})


def validate_undo_load_restore_history(restores: object,
                                       loaded_state: object) -> dict[str, object]:
    """Require undo-load to restore distinct pre-load B history.

    RetroArch captures the live machine immediately before Load State. That
    branch may have advanced since its separately saved B container, so verify
    the actual guest B readback and SRAM plus non-SRAM divergence from the A
    load instead of requiring byte identity with the older B file.
    """
    if (not isinstance(restores, (list, tuple)) or len(restores) != 2 or
            not isinstance(loaded_state, bytes) or
            any(not isinstance(state, bytes) for state in restores)):
        raise SmokeBlocked("continuation-observations", "load and undo-load restore history is incomplete")
    loaded, undo = restores
    if loaded != loaded_state:
        raise SmokeBlocked("continuation-observations", "load payload differs from historical A state")
    if (native_state_without_save_ram(undo) ==
            native_state_without_save_ram(loaded)):
        raise SmokeBlocked("continuation-observations", "undo-load did not restore distinct machine history")
    guest_readback = public_save_guest_readback(undo)
    sram_outcome = public_save_guest_sram_outcome(undo)
    if guest_readback != "B" or sram_outcome != "B":
        raise SmokeBlocked("continuation-observations", "undo-load payload does not carry B guest state and SRAM")
    return {"undo_guest_readback": guest_readback, "undo_sram_outcome": sram_outcome,
            "distinct_non_sram_machine_state": True}


def validate_focused_undo_load_history(restores: object,
                                       loaded_state: object) -> dict[str, object]:
    """Check focused actual undo A/B state without requiring a prior raw seed."""
    if (not isinstance(restores, (list, tuple)) or len(restores) != 2 or
            not isinstance(loaded_state, bytes) or
            any(not isinstance(state, bytes) for state in restores)):
        raise SmokeBlocked("continuation-observations",
                           "focused load and undo restore history is incomplete")
    loaded, undo = restores
    if loaded != loaded_state:
        raise SmokeBlocked("continuation-observations",
                           "focused Load State payload differs from saved A")
    if native_state_without_save_ram(undo) == native_state_without_save_ram(loaded):
        raise SmokeBlocked("continuation-observations",
                           "focused Undo Load did not restore distinct machine history")
    sram_outcome = public_save_guest_sram_outcome(undo)
    guest_readback = public_save_guest_readback(undo)
    if sram_outcome != "B" or guest_readback not in (None, "B"):
        raise SmokeBlocked("continuation-observations",
                           "focused Undo Load lacks the actual live B SRAM witness")
    return {"undo_guest_readback": guest_readback,
            "undo_sram_outcome": sram_outcome,
            "distinct_non_sram_machine_state": True}


def validate_continuation_operation_matrix(
    route: str, *, state_operations: bool, autosave_interval: int,
    external_sram_write: bool = False,
) -> str:
    """Enforce the pinned frontend's separate state and threaded-autosave routes."""
    if (route not in {"sram-policies", "periodic-save", "focused-undo-control", "private-state"} or
            type(state_operations) is not bool or type(autosave_interval) is not int or
            autosave_interval < 0 or type(external_sram_write) is not bool):
        raise SmokeBlocked("operation-matrix", "invalid SRAM continuation operation profile")
    if route in {"sram-policies", "focused-undo-control", "private-state"}:
        if not state_operations or autosave_interval != 0 or external_sram_write:
            raise SmokeBlocked(
                "operation-matrix",
                "SRAM load/undo requires state operations, autosave_interval=0, and no external writer")
    elif state_operations or autosave_interval == 0 or external_sram_write:
        raise SmokeBlocked(
            "operation-matrix",
            "periodic save requires a nonzero interval with no state operations or external writer")
    return route


def public_state_files(directory: Path, expected_count: int, *,
                       started_ns: int,
                       require_distinct: bool = True) -> list[dict[str, object]]:
    files = list(directory.iterdir())
    if len(files) > 4:
        raise SmokeBlocked("state-container", "frontend created too many state files")
    result: list[dict[str, object]] = []
    total = 0
    for path in files:
        try:
            info = path.lstat()
        except OSError as error:
            raise SmokeBlocked("state-container", "frontend state file changed during enumeration") from error
        entry_name = "".join(
            char if char.isascii() and (char.isalnum() or char in "._-") else "_"
            for char in path.name)[:80] or "<empty>"
        if stat_module.S_ISLNK(info.st_mode):
            raise SmokeBlocked("state-container", f"frontend state directory contains a symbolic link entry: {entry_name}")
        if not stat_module.S_ISREG(info.st_mode):
            entry_kind = "directory" if stat_module.S_ISDIR(info.st_mode) else "special"
            raise SmokeBlocked("state-container", f"frontend state directory contains a {entry_kind} entry: {entry_name}")
        if info.st_mtime_ns < started_ns or info.st_size > RASTATE_MAX_BYTES:
            raise SmokeBlocked("state-container", "frontend state file is stale or oversized")
        total += info.st_size
        if total > 2 * RASTATE_MAX_BYTES:
            raise SmokeBlocked("state-container", "frontend state files exceed their aggregate bound")
        container = read_private_regular_file(path, RASTATE_MAX_BYTES)
        if not container.startswith(b"RASTATE"):
            raise SmokeBlocked("state-container", "frontend state directory contains an unexpected file")
        try:
            mem = extract_rastate_mem(container)
        except SmokeBlocked:
            continue  # The pinned frontend writes its bounded state asynchronously.
        outcome = public_save_guest_sram_outcome(mem)
        if outcome is None:
            digest = preserve_private_unclassified_state(directory, mem)
            raise SmokeBlocked(
                "state-container",
                "actual frontend state has no expected public save-guest effects "
                f"(private GNST sha256 {digest})")
        result.append({"name": path.name, "container": container, "mem": mem,
                       "sram_outcome": outcome,
                       "guest_readback": public_save_guest_readback(mem),
                       "container_sha256": hashlib.sha256(container).hexdigest(),
                       "mem_sha256": hashlib.sha256(mem).hexdigest()})
    if len(result) != expected_count:
        return []
    if (require_distinct and
            len({item["sram_outcome"] for item in result}) != expected_count):
        raise SmokeBlocked("state-container", "saved A/B branches are not distinguishable")
    return result


def public_state_file_identity_snapshot(
    directory: Path, states: list[dict[str, object]] | None = None,
) -> dict[str, dict[str, object]]:
    """Bind each complete public state to its current disk identity."""
    if not directory.exists():
        return {}
    entries = list(directory.iterdir())
    if len(entries) > 4:
        raise SmokeBlocked("state-container", "frontend created too many state files")
    if states is None:
        states = public_state_files(
            directory, len(entries), started_ns=0, require_distinct=False)
    if len(states) != len(entries):
        raise SmokeBlocked("state-container", "state directory has an incomplete existing capture")
    snapshot: dict[str, dict[str, object]] = {}
    for state in states:
        name = state.get("name")
        if not isinstance(name, str) or name in snapshot:
            raise SmokeBlocked("state-container", "state capture identity is ambiguous")
        path = directory / name
        try:
            info = path.lstat()
        except OSError as error:
            raise SmokeBlocked("state-container", "state capture changed during identity read") from error
        if (not stat_module.S_ISREG(info.st_mode) or
                info.st_size != len(state.get("container", b""))):
            raise SmokeBlocked("state-container", "state capture changed after complete parsing")
        snapshot[name] = {
            "sha256": state["container_sha256"],
            "mtime_ns": info.st_mtime_ns,
            "size": info.st_size,
            "device": info.st_dev,
            "inode": info.st_ino,
        }
    return snapshot


def wait_for_public_state_files(directory: Path, expected_count: int,
                                started_ns: int, deadline: float, *,
                                require_distinct: bool = True) -> list[dict[str, object]]:
    while time.monotonic() < deadline:
        candidates = public_state_files(
            directory, expected_count, started_ns=started_ns,
            require_distinct=require_distinct)
        if candidates:
            return candidates
        time.sleep(min(0.025, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("state-container", "frontend did not produce the expected complete A/B state files")


def wait_for_changed_public_state_files(
    directory: Path, expected_count: int, started_ns: int,
    previous: dict[str, dict[str, object]], deadline: float,
) -> tuple[list[dict[str, object]], list[str]]:
    """Wait until the requested complete state set includes one post-save file identity."""
    if (type(expected_count) is not int or not 1 <= expected_count <= 4 or
            not isinstance(previous, dict)):
        raise SmokeBlocked("state-container", "invalid state-save identity request")
    while time.monotonic() < deadline:
        candidates = public_state_files(
            directory, expected_count, started_ns=started_ns,
            require_distinct=False)
        if candidates:
            current = public_state_file_identity_snapshot(directory, candidates)
            changed = [name for name, identity in current.items()
                       if previous.get(name) != identity]
            if len(changed) == 1:
                return candidates, changed
            if len(changed) > 1:
                raise SmokeBlocked(
                    "state-container", "one state-save command changed multiple slot files",
                    diagnostic={"changed_slot_count": len(changed)})
        time.sleep(min(0.02, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked(
        "state-container", "state-save callback completed without one changed complete RASTATE file",
        diagnostic={"expected_state_files": expected_count})


def wait_for_new_public_state_file(directory: Path, expected_count: int,
                                  previous_names: set[str], started_ns: int,
                                  deadline: float) -> dict[str, object]:
    candidates = wait_for_public_state_files(
        directory, expected_count, started_ns, deadline, require_distinct=False)
    new_files = [item for item in candidates if item["name"] not in previous_names]
    if len(new_files) != 1:
        raise SmokeBlocked("state-container", "frontend state save did not create one new slot file")
    return new_files[0]


def wait_for_mvs_completed_mask(log: Path, mask: int, baseline_video: int,
                                process, invocation_id: str, deadline: float,
                                *, first: bool = False) -> dict[str, object]:
    if type(first) is not bool:
        raise SmokeBlocked("observations", "invalid completed-mask selection")
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("observations", "RetroArch exited before the requested input frame")
        text = read_frontend_log(log).decode("utf-8", errors="replace")
        records = parse_latest_mvs_input_epoch(text, invocation_id=invocation_id)
        videos = [record for record in records if record["event_kind"] == "V" and
                  record["sampled_mask"] == mask and
                  record["successful_video_sequence"] > baseline_video]
        if videos:
            return videos[0] if first else videos[-1]
        time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("observations", "requested guest input did not reach a completed frame")


def mvs_observation_epoch_count(log: bytes) -> int:
    """Count complete core-emitted observer begins in a bounded frontend log."""
    if not isinstance(log, bytes) or len(log) > MVS_FRONTEND_LOG_LIMIT:
        raise SmokeBlocked("observations", "frontend log exceeds its byte bound")
    prefix = b"glueyneo: mvs "
    begins = 0
    for line in log.splitlines(keepends=True):
        if prefix not in line or not line.endswith(b"\n") or line.count(prefix) != 1:
            continue
        marker_offset = line.index(prefix)
        if line[:marker_offset] not in (b"", b"[INFO] ", b"[libretro INFO] "):
            continue
        if re.search(rb"glueyneo: mvs B 0 0 0 0\n$", line[marker_offset:]):
            begins += 1
    return begins


def wait_for_new_mvs_observation_epoch(log: Path, previous_count: int, process,
                                       deadline: float) -> int:
    """Wait for an owned frontend reset to restart the core observation epoch."""
    if type(previous_count) is not int or previous_count < 0:
        raise SmokeBlocked("observations", "invalid prior MVS observation epoch count")
    last_log = b""
    current_count = previous_count
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("observations", "RetroArch exited before the reset epoch")
        last_log = read_frontend_log(log)
        current_count = mvs_observation_epoch_count(last_log)
        if current_count > previous_count:
            return current_count
        time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
    diagnostic: dict[str, object] = {
        "previous_epoch_count": previous_count,
        "final_epoch_count": current_count,
        "frontend_log_sha256": hashlib.sha256(last_log).hexdigest(),
    }
    try:
        write_private_bytes(log.parent.parent / "reset-failure.log",
                            last_log, MVS_FRONTEND_LOG_LIMIT)
        diagnostic["private_log_retained"] = True
    except SmokeBlocked:
        diagnostic["private_log_retained"] = False
    raise SmokeBlocked("observations", "owned reset did not start a new MVS observation epoch",
                       diagnostic=diagnostic)


def take_owned_process_sample(process, directory: Path) -> dict[str, object]:
    """Take one bounded private stack sample for an owned frontend process."""
    pid = getattr(process, "pid", None)
    if type(pid) is not int or pid <= 0:
        return {"status": "invalid-owned-process"}
    path = directory / f"reset-pending-{pid}-{time.monotonic_ns()}.sample.txt"
    try:
        result = subprocess.run(
            ["/usr/bin/sample", str(pid), str(RESET_PENDING_SAMPLE_SECONDS), "10",
             "-file", str(path)],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False,
            timeout=RESET_PENDING_SAMPLE_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return {"status": "sample-timeout"}
    except OSError:
        return {"status": "sample-unavailable"}
    if not path.exists():
        return {"status": "sample-unavailable", "return_code": result.returncode,
                "stderr_sha256": hashlib.sha256(result.stderr).hexdigest()}
    try:
        sample = read_private_regular_file(path, 4 * 1024 * 1024)
    except SmokeBlocked:
        return {"status": "sample-output-invalid", "return_code": result.returncode}
    return {"status": "sampled" if result.returncode == 0 else "sample-command-failed",
            "return_code": result.returncode, "bytes": len(sample),
            "sha256": hashlib.sha256(sample).hexdigest(),
            "stderr_sha256": hashlib.sha256(result.stderr).hexdigest()}


def sample_owned_process_if_reset_pending(log: Path, previous_count: int, process,
                                          deadline: float) -> dict[str, object]:
    """Take one bounded private stack sample if the native reset stays pending."""
    sample_at = min(deadline, time.monotonic() + RESET_PENDING_SAMPLE_DELAY_SECONDS)
    while time.monotonic() < sample_at:
        if frontend_exited(process):
            return {"status": "process-exited-before-sample"}
        if mvs_observation_epoch_count(read_frontend_log(log)) > previous_count:
            return {"status": "reset-epoch-arrived-before-sample"}
        time.sleep(min(0.01, max(0.0, sample_at - time.monotonic())))

    if frontend_exited(process):
        return {"status": "process-exited-before-sample"}
    if mvs_observation_epoch_count(read_frontend_log(log)) > previous_count:
        return {"status": "reset-epoch-arrived-before-sample"}
    return take_owned_process_sample(process, log.parent)


def reset_guest_under_mask(keys: "HeldMVSKeys", mask: int, log: Path,
                           process, invocation_id: str,
                           deadline: float, *,
                           via_native_menu: bool = False) -> dict[str, object]:
    """Prove reset was delivered while the fixture selector remained held."""
    if type(via_native_menu) is not bool:
        raise SmokeBlocked("input", "invalid guest reset trigger")
    keys.set_mask(mask)
    previous_epochs = mvs_observation_epoch_count(read_frontend_log(log))
    reset_menu_probe: dict[str, object] | None = None
    pending_sample: dict[str, object] | None = None
    if via_native_menu:
        reset_menu_probe = invoke_native_reset_menu(process, log=log)
        pending_sample = reset_menu_probe.pop("pending_sample", {"status": "not-pending"})
        if pending_sample.get("status") == "not-pending":
            pending_sample = sample_owned_process_if_reset_pending(
                log, previous_epochs, process, deadline)
        try:
            reset_epoch = wait_for_new_mvs_observation_epoch(
                log, previous_epochs, process, deadline)
        except SmokeBlocked as error:
            if error.diagnostic is None:
                error.diagnostic = {}
            error.diagnostic.update({"reset_menu_probe": reset_menu_probe,
                                     "reset_pending_sample": pending_sample})
            raise
    else:
        keys.post_key(RESET_KEY_CODE, True)
        try:
            reset_epoch = wait_for_new_mvs_observation_epoch(
                log, previous_epochs, process, deadline)
        finally:
            keys.post_key(RESET_KEY_CODE, False)
    reset_frame = wait_for_mvs_completed_mask(
        log, mask, -1, process, invocation_id, deadline)
    # For keyboard reset, RetroArch detects a key-down edge. The reset marker
    # may arrive before that runloop poll has consumed our key-up, so wait
    # through one more completed frame under the held selector before another
    # reset may be requested. The native Command action has no key release but
    # follows the same two-frame selector witness contract.
    released_frame = wait_for_mvs_completed_mask(
        log, mask, int(reset_frame["successful_video_sequence"]),
        process, invocation_id, deadline)
    if via_native_menu:
        reset_action = ("RetroArch stdin RESET" if reset_menu_probe and
                        reset_menu_probe.get("activation") ==
                        "pinned stdin RESET command" else "RetroArch Command > Reset")
    else:
        reset_action = "configured reset key"
    result = {**released_frame, "observation_epoch": reset_epoch,
              "reset_trigger_video_sequence": reset_frame["successful_video_sequence"],
              "reset_action": reset_action}
    if via_native_menu:
        result.update(reset_menu_probe=reset_menu_probe,
                      reset_pending_sample=pending_sample)
    return result


def parse_latest_mvs_input_epoch(log_text: str, *, invocation_id: str) -> list[dict[str, object]]:
    lines = log_text.splitlines(keepends=True)
    starts = [index for index, line in enumerate(lines)
              if re.search(r"glueyneo: mvs B 0 0 0 0\n$", line)]
    if not starts:
        return []
    return parse_mvs_input_observations("".join(lines[starts[-1]:]),
                                        invocation_id=invocation_id, complete=False)


def wait_for_continuation_frame(log: Path, frame_count: int, process,
                                deadline: float) -> None:
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("continuation-observations", "RetroArch exited before the observer frame")
        if completed_continuation_frame_count(read_frontend_log(log)) >= frame_count:
            return
        time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("continuation-observations", "post-restore observer frame timed out")


def preserve_continuation_failure_log(base: Path, log: Path) -> None:
    """Retain a bounded frontend trace privately when a live route fails."""
    try:
        write_private_bytes(base / "continuation-failure.log",
                            read_frontend_log(log), MVS_FRONTEND_LOG_LIMIT)
    except SmokeBlocked as error:
        if error.stage == "interrupted":
            raise


def press_owned_key(keys: "HeldMVSKeys", key_code: int, hold: float = 0.06) -> None:
    keys.post_key(key_code, True)
    try:
        time.sleep(hold)
    finally:
        keys.post_key(key_code, False)


def press_owned_menu_key(keys: "HeldMVSKeys", key_code: int) -> None:
    """Pulse one RGUI key and leave a full release interval for its frame poll."""
    press_owned_key(keys, key_code, KEY_HOLD_SECONDS)
    time.sleep(KEY_GAP_SECONDS)


def wait_for_neutral_mvs_guest_frames(log: Path, process,
                                      baseline_log_size: int, count: int,
                                      deadline: float) -> list[dict[str, object]]:
    """Wait for distinct appended guest audio-frame callbacks with neutral input."""
    if (type(baseline_log_size) is not int or baseline_log_size < 0 or
            type(count) is not int or not 1 <= count <= 8):
        raise SmokeBlocked("continuation-observations",
                           "invalid menu input-release frame request")
    frames: list[dict[str, object]] = []
    nonneutral_frames: list[dict[str, object]] = []
    previous_frame = -1
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("continuation-observations",
                               "RetroArch exited during the guest input-release interval",
                               diagnostic={"neutral_frames_observed": frames})
        data = read_frontend_log(log)
        if len(data) < baseline_log_size:
            raise SmokeBlocked("observations", "frontend log shrank during input-release wait")
        appended = data[baseline_log_size:]
        for line in appended.splitlines(keepends=True):
            if not line.endswith(b"\n"):
                continue
            match = re.search(
                rb"glueyneo: MVS audio frame: ([0-9]+) ([0-9]+) ", line)
            if match is None:
                continue
            frame_number, sampled_mask = map(int, match.groups())
            if frame_number <= previous_frame:
                continue
            if sampled_mask != 0:
                frames.clear()
                nonneutral_frames.append({"frame": frame_number,
                                          "sampled_mask": sampled_mask})
                nonneutral_frames = nonneutral_frames[-8:]
                previous_frame = frame_number
                continue
            frames.append({"frame": frame_number, "sampled_mask": sampled_mask})
            previous_frame = frame_number
            if len(frames) >= count:
                return frames
        time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked(
        "observations", "guest did not produce consecutive neutral input-release frames",
        diagnostic={"required_neutral_frames": count,
                    "neutral_frames_observed": frames,
                    "nonneutral_frames_observed": nonneutral_frames})


def wait_for_owned_quick_menu_release(process, log: Path,
                                      baseline_log_size: int,
                                      deadline: float) -> dict[str, object]:
    """Wait after Undo Load's source-pinned RESUME closes RGUI and flushes input."""
    release_frames = wait_for_neutral_mvs_guest_frames(
        log, process, baseline_log_size, 3, deadline)
    return {
        "closure": "Undo Load State -> CMD_EVENT_RESUME -> retroarch_menu_running_finished(false)",
        "input_release_frames": release_frames,
        "baseline_log_bytes": baseline_log_size,
    }


def activate_owned_menu_item(keys: "HeldMVSKeys", down_presses: int) -> None:
    """Select a source-pinned direct Quick Menu row from its initial State Slot."""
    if type(down_presses) is not int or not 0 <= down_presses <= 16:
        raise SmokeBlocked("input", "invalid pinned Quick Menu row offset")
    press_owned_menu_key(keys, MENU_TOGGLE_KEY_CODE)
    time.sleep(FOCUS_SETTLE_SECONDS)
    for _ in range(down_presses):
        press_owned_menu_key(keys, MENU_DOWN_KEY_CODE)
    press_owned_menu_key(keys, MENU_CONFIRM_KEY_CODE)


def write_private_bytes(path: Path, data: bytes, maximum: int) -> None:
    if not isinstance(data, bytes) or len(data) > maximum:
        raise SmokeBlocked("continuation-witness", "private witness input exceeds its byte bound")
    descriptor = -1
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                             BINARY_FLAGS | getattr(os, "O_NOFOLLOW", 0), 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            descriptor = -1
            if stream.write(data) != len(data):
                raise OSError("short private input write")
    except OSError as error:
        raise SmokeBlocked("continuation-witness", "private witness input could not be retained") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def write_private_bsv_replay(path: Path, callback_masks: list[int], *,
                             retire_existing: bool = False,
                             previous_sha256: str | None = None,
                             dense_ranges: list[tuple[int, int]] | None = None
                             ) -> dict[str, object]:
    """Write a bounded input-only two-port BSV for one owned frontend process.

    ``callback_masks`` includes the neutral bootstrap row that exists before
    RetroArch begins consuming BSV records. The first file record therefore
    corresponds to callback row two. Replacements are allowed only after the
    caller has halted playback; the prior replay is retained under a new name.
    """
    if (not isinstance(callback_masks, list) or len(callback_masks) < 2 or
            callback_masks[0] != 0 or len(callback_masks) > 8192 or
            any(type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK
                for mask in callback_masks) or
            type(retire_existing) is not bool or
            (previous_sha256 is not None and
             (not isinstance(previous_sha256, str) or
              re.fullmatch(r"[0-9a-f]{64}", previous_sha256) is None))):
        raise SmokeBlocked("input", "invalid bounded process-local replay schedule")
    try:
        if dense_ranges is None:
            encoded = mvs_input_replay_bytes(
                callback_masks, dense_from=1, dense_until=len(callback_masks),
                force_two_ports=True)
        else:
            encoded = mvs_input_replay_bytes(
                callback_masks, dense_ranges=dense_ranges, force_two_ports=True)
    except SmokeBlocked as error:
        raise SmokeBlocked("input", "process-local replay encoding failed") from error
    if len(encoded) > PROCESS_LOCAL_REPLAY_MAX_BYTES:
        raise SmokeBlocked("input", "process-local replay exceeds its private byte limit")
    archived: str | None = None
    try:
        before = path.lstat()
    except FileNotFoundError:
        before = None
    except OSError as error:
        raise SmokeBlocked("input", "owned process-local replay path is unavailable") from error
    if before is not None:
        if (not retire_existing or not stat_module.S_ISREG(before.st_mode) or
                stat_module.S_ISLNK(before.st_mode) or not owner_only_mode(before.st_mode) or
                (hasattr(os, "getuid") and before.st_uid != os.getuid())):
            raise SmokeBlocked("input", "process-local replay replacement was not authorized")
        old = read_private_regular_file(path, PROCESS_LOCAL_REPLAY_MAX_BYTES)
        old_digest = hashlib.sha256(old).hexdigest()
        if previous_sha256 is None or old_digest != previous_sha256:
            raise SmokeBlocked("identity", "halted process-local replay identity changed")
        archive_directory = path.parent.parent / "replay-archive"
        try:
            archive_directory.mkdir(mode=0o700, exist_ok=True)
            archive_info = archive_directory.lstat()
        except OSError as error:
            raise SmokeBlocked("input", "process-local replay archive is unavailable") from error
        if (not stat_module.S_ISDIR(archive_info.st_mode) or
                stat_module.S_ISLNK(archive_info.st_mode) or
                not owner_only_mode(archive_info.st_mode) or
                (hasattr(os, "getuid") and archive_info.st_uid != os.getuid())):
            raise SmokeBlocked("input", "process-local replay archive is not private")
        archived_path = archive_directory / f"{path.name}.{old_digest[:16]}.halted"
        if archived_path.exists() or archived_path.is_symlink():
            raise SmokeBlocked("input", "retired process-local replay name is already used")
        try:
            path.rename(archived_path)
        except OSError as error:
            raise SmokeBlocked("input", "halted process-local replay could not be retained") from error
        archived = archived_path.name
    elif retire_existing:
        raise SmokeBlocked("identity", "expected prior process-local replay is missing")
    write_private_bytes(path, encoded, PROCESS_LOCAL_REPLAY_MAX_BYTES)
    if read_private_regular_file(path, PROCESS_LOCAL_REPLAY_MAX_BYTES) != encoded:
        raise SmokeBlocked("identity", "process-local replay changed after private write")
    return {"sha256": hashlib.sha256(encoded).hexdigest(),
            "bytes": len(encoded),
            "callback_sample_count": len(callback_masks) - 1,
            "dual_port": True,
            "retired_previous_name": archived}


def compile_active_scene_callback_masks(events: list[tuple[int, int]],
                                        active_frames: int) -> list[int]:
    """Compile frozen target-frame requests into post-target BSV sample rows.

    The active origin is the observed neutral video callback after P.  The
    bootstrap row represents that callback; requested target T changes the
    mask at the following guest sample, relative row T+1, matching the
    existing wait-for-video-then-transition protocol.  This function changes
    only the transport encoding, never the requested events or horizon.
    """
    if (type(active_frames) is not int or not 1 <= active_frames <= 3600 or
            not isinstance(events, list) or len(events) > 64):
        raise SmokeBlocked("input", "invalid process-local active input bounds")
    previous = -1
    for event in events:
        if (not isinstance(event, (tuple, list)) or len(event) != 2 or
                type(event[0]) is not int or not previous < event[0] < active_frames or
                type(event[1]) is not int or not 0 <= event[1] <= 1023):
            raise SmokeBlocked("input", "invalid process-local active input event")
        previous = event[0]
    masks = [0] * (active_frames + 1)
    mask = 0
    by_sample = {target + 1: value for target, value in events}
    for sample in range(1, active_frames + 1):
        mask = by_sample.get(sample, mask)
        masks[sample] = mask
    return masks


def compile_process_local_startup_hold_masks(mask: int,
                                             active_frames: int) -> list[int]:
    """Compile a bounded held Coin/Start replay from the existing scene horizon."""
    if (type(mask) is not int or mask not in (1, 2) or
            type(active_frames) is not int or not 1 <= active_frames <= 3600):
        raise SmokeBlocked("input", "invalid process-local startup hold bounds")
    return [0, *([mask] * active_frames)]


def active_scene_expected_mask_changes(origin_sample_sequence: int,
                                       callback_masks: list[int]) -> dict[int, int]:
    """Return only the exact changed-mask rows within the replay horizon."""
    if (type(origin_sample_sequence) is not int or origin_sample_sequence < 1 or
            not isinstance(callback_masks, list) or not 2 <= len(callback_masks) <= 3601 or
            callback_masks[0] != 0 or
            any(type(mask) is not int or not 0 <= mask <= 1023 for mask in callback_masks) or
            origin_sample_sequence + len(callback_masks) - 1 > 8192):
        raise SmokeBlocked("input", "invalid process-local active expected-mask horizon")
    expected = {}
    previous = callback_masks[0]
    for offset, mask in enumerate(callback_masks[1:], 1):
        if mask != previous:
            expected[origin_sample_sequence + offset] = mask
            previous = mask
    if not expected or len(expected) > 64:
        raise SmokeBlocked("input", "invalid process-local active expected transitions")
    return expected


class OwnedActiveSceneInput:
    """Own process-local BSV/stdin requests separately from stdout replies."""

    def __init__(self, process, process_log: Path, reply_log: Path, replay_path: Path,
                 expected_state_path: Path, deadline: float):
        if (process is None or getattr(process, "stdin", None) is None or
                not isinstance(process_log, Path) or not isinstance(reply_log, Path) or
                process_log.resolve(strict=False) == reply_log.resolve(strict=False) or
                not isinstance(replay_path, Path) or
                not isinstance(expected_state_path, Path) or
                type(deadline) not in (int, float) or deadline <= 0):
            raise SmokeBlocked("input", "owned active-scene stdin transport is unavailable")
        self.process = process
        self.process_log = process_log
        self.log = process_log  # Owned core log; query replies use reply_log.
        self.reply_log = reply_log
        self.replay_path = replay_path
        self.expected_state_path = expected_state_path
        self.deadline = float(deadline)
        self.process_local = True
        self.replay_sha256: str | None = None
        self.requests: list[str] = []
        self.replies: list[str] = []
        self.halted = True
        self.runtime_state_path: Path | None = None

    def verify_runtime_state_path(self) -> Path:
        if self.runtime_state_path is not None:
            return self.runtime_state_path
        runtime_path = frontend_savestate_redirect_path(
            read_frontend_log(self.process_log))
        if (runtime_path is None or
                runtime_path.resolve(strict=False) !=
                self.expected_state_path.resolve(strict=False)):
            raise SmokeBlocked(
                "identity",
                "frontend replay slot runtime path differs from its private state directory")
        self.runtime_state_path = runtime_path
        return runtime_path

    def completed_core_frame_count(self) -> int:
        """Count bounded per-frame records for the paused handoff checks."""
        rows = read_live_frontend_audio_frame_snapshot(
            self.process_log, self.process, self.deadline)
        if not rows:
            raise SmokeBlocked(
                "observations", "owned frontend core frame count is unavailable")
        return len(rows)

    def send(self, command: str) -> dict[str, object]:
        result = send_frontend_stdin_command(self.process, command)
        self.requests.append(command)
        return result

    def query(self, command: str) -> str:
        if command not in {"VERSION", "GET_STATUS"}:
            raise SmokeBlocked("input", "unsupported active-scene frontend query")
        before_size = len(read_frontend_log(self.reply_log))
        self.send(command)
        reply = wait_for_frontend_stdin_reply(
            self.reply_log, command=command, previous_size=before_size,
            process=self.process, deadline=self.deadline)
        self.replies.append(reply)
        return reply

    def play(self, masks: list[int], *,
             dense_ranges: list[tuple[int, int]] | None = None) -> dict[str, object]:
        if self.halted is False:
            raise SmokeBlocked("input", "process-local replay must be halted before replacement")
        if (self.replay_path.parent.is_symlink() or
                not self.replay_path.parent.is_dir()):
            raise SmokeBlocked("input", "private process-local replay directory is unavailable")
        try:
            directory_info = self.replay_path.parent.stat()
        except OSError as error:
            raise SmokeBlocked("input", "private process-local replay directory is unavailable") from error
        if not owner_only_mode(directory_info.st_mode) or (
                hasattr(os, "getuid") and directory_info.st_uid != os.getuid()):
            raise SmokeBlocked("identity", "process-local replay directory is not owner-only")
        self.verify_runtime_state_path()
        replay = write_private_bsv_replay(
            self.replay_path, masks, retire_existing=self.replay_sha256 is not None,
            previous_sha256=self.replay_sha256, dense_ranges=dense_ranges)
        before_size = len(read_frontend_log(self.reply_log))
        self.send("PLAY_REPLAY_SLOT 0")
        reply = wait_for_frontend_stdin_reply(
            self.reply_log, command="PLAY_REPLAY_SLOT 0", previous_size=before_size,
            process=self.process, deadline=min(self.deadline, time.monotonic() + 8.0))
        if reply != "PLAY_REPLAY_SLOT 0":
            raise SmokeBlocked("input", "process-local replay slot acknowledgement changed")
        self.replies.append(reply)
        self.replay_sha256 = str(replay["sha256"])
        self.halted = False
        replay["slot"] = 0
        replay["command_reply"] = reply
        return replay

    def halt(self) -> None:
        if self.halted:
            return
        self.send("HALT_REPLAY")
        self.halted = True

    def request_screenshot(self) -> None:
        self.send("SCREENSHOT")

    def quit(self, timeout: float) -> int:
        if type(timeout) not in (int, float) or not 0 < timeout <= 8:
            raise SmokeBlocked("unload", "invalid process-local frontend quit timeout")
        self.send("QUIT")
        code = reap_frontend(self.process, timeout)
        if code is None or code != 0:
            raise SmokeBlocked("unload", "process-local frontend did not exit cleanly after stdin QUIT")
        self.close_stdin()
        return int(code)

    def close_stdin(self) -> None:
        stream = getattr(self.process, "stdin", None)
        if stream is not None and not getattr(stream, "closed", False):
            try:
                stream.close()
            except OSError:
                pass

    def cleanup(self) -> None:
        try:
            if (getattr(self.process, "returncode", None) is None and
                    not frontend_exited(self.process)):
                try:
                    self.send("QUIT")
                except SmokeBlocked:
                    # A child may exit while QUIT is being written. Reaping
                    # below still has to sweep its group while its PID is pinned.
                    pass
            if getattr(self.process, "returncode", None) is None:
                # frontend_exited deliberately leaves an owned zombie unreaped.
                # Always make the bounded reap attempt after QUIT, even when a
                # write error or timeout raced with the child becoming a zombie.
                code = reap_frontend(self.process, 2.0)
                if code is None and getattr(self.process, "returncode", None) is None:
                    # Do not gate this sweep on frontend_exited: that predicate
                    # is true for a zombie, which is exactly when the process
                    # group must be swept before its leader is reaped.
                    kill_launched_group(self.process)
                if getattr(self.process, "returncode", None) is None:
                    # Retain a final bounded reap if the kill/sweep helper had
                    # to return without observing the leader's exit.
                    reap_frontend(self.process, 2.0)
            if getattr(self.process, "returncode", None) is None:
                raise SmokeBlocked(
                    "unload",
                    "owned process-local frontend remains unreaped after bounded cleanup")
        finally:
            # Cleanup attempts finish before closing the pipe, while the outer
            # owner keeps its log pumps and RSS sampler alive through cleanup.
            self.close_stdin()


def start_private_bsv_replay(owner: "OwnedContinuationFrontend", path: Path,
                             callback_masks: list[int], *,
                             retire_existing: bool = False,
                             previous_sha256: str | None = None
                             ) -> dict[str, object]:
    """Start a prepared/retained BSV slot and require RetroArch's stdout reply."""
    if (not isinstance(owner, OwnedContinuationFrontend) or
            owner.process_local is not True or owner.process is None):
        raise SmokeBlocked("input", "process-local replay requires its owned stdin frontend")
    replay = write_private_bsv_replay(
        path, callback_masks, retire_existing=retire_existing,
        previous_sha256=previous_sha256)
    reply = owner.query("PLAY_REPLAY_SLOT 0")
    if reply != "PLAY_REPLAY_SLOT 0":
        raise SmokeBlocked("input", "pinned frontend did not acknowledge replay slot zero")
    replay["slot"] = 0
    replay["command_reply"] = reply
    return replay


def retire_private_bsv_replay(path: Path, expected_sha256: str) -> str:
    """Move one halted slot file out of the savestate directory before saving."""
    if (not isinstance(expected_sha256, str) or
            re.fullmatch(r"[0-9a-f]{64}", expected_sha256) is None):
        raise SmokeBlocked("identity", "invalid halted process-local replay identity")
    try:
        info = path.lstat()
    except OSError as error:
        raise SmokeBlocked("input", "halted process-local replay is unavailable") from error
    if (not stat_module.S_ISREG(info.st_mode) or stat_module.S_ISLNK(info.st_mode) or
            not owner_only_mode(info.st_mode) or
            (hasattr(os, "getuid") and info.st_uid != os.getuid())):
        raise SmokeBlocked("input", "halted process-local replay is not a private regular file")
    encoded = read_private_regular_file(path, PROCESS_LOCAL_REPLAY_MAX_BYTES)
    if hashlib.sha256(encoded).hexdigest() != expected_sha256:
        raise SmokeBlocked("identity", "halted process-local replay identity changed")
    archive_directory = path.parent.parent / "replay-archive"
    try:
        archive_directory.mkdir(mode=0o700, exist_ok=True)
        archive_info = archive_directory.lstat()
    except OSError as error:
        raise SmokeBlocked("input", "process-local replay archive is unavailable") from error
    if (not stat_module.S_ISDIR(archive_info.st_mode) or
            stat_module.S_ISLNK(archive_info.st_mode) or
            not owner_only_mode(archive_info.st_mode) or
            (hasattr(os, "getuid") and archive_info.st_uid != os.getuid())):
        raise SmokeBlocked("input", "process-local replay archive is not private")
    destination = archive_directory / f"{path.name}.{expected_sha256[:16]}.halted"
    if destination.exists() or destination.is_symlink():
        raise SmokeBlocked("input", "retired process-local replay name is already used")
    try:
        path.rename(destination)
    except OSError as error:
        raise SmokeBlocked("input", "halted process-local replay could not be retained") from error
    return destination.name


def wait_for_private_frontend_frame_rows(process_log: Path, process,
                                         target_count: int,
                                         deadline: float, *,
                                         frame_reader: "PrivateFrontendFrameRows | None" = None,
                                         context: dict[str, object] | None = None
                                         ) -> list[dict[str, object]]:
    """Wait for exact per-frame input/audio rows from an owned frontend child."""
    if type(target_count) is not int or not 1 <= target_count <= 8192:
        raise SmokeBlocked("observations", "invalid process-local frame-row target")
    now = time.monotonic()
    diagnostic: dict[str, object] = {
        "schema": "glueyneo.private-frame-row-wait.v1",
        "target_audio_frame_rows": target_count,
        "row_wait_entry_budget_ms": max(0, int((deadline - now) * 1000)),
        "snapshot_read": False,
        "complete_audio_frame_rows": None,
        "last_complete_audio_sequence": None,
        "row_wait_reads": 0,
    }
    if context:
        diagnostic.update(context)
    while now < deadline:
        if frontend_exited(process):
            raise SmokeBlocked(
                "observations", "frontend exited before its process-local input rows",
                diagnostic=diagnostic)
        # A complete target prefix is enough to hand control back for PAUSE.
        # Waiting for an unrelated later partial line can chase the moving
        # replay log until EOF, preventing the caller from sending that pause.
        if frame_reader is None:
            rows, _pending_line = parse_live_frontend_audio_frame_snapshot(
                read_frontend_log(process_log))
            count = len(rows)
            last_sequence = rows[-1]["sequence"] if rows else None
        else:
            count, last_sequence = frame_reader.read_progress(process_log)
        # Keep only the last valid live read. Cleanup/future log bytes cannot
        # explain what the waiter actually observed before its fixed boundary.
        diagnostic.update(
            snapshot_read=True, complete_audio_frame_rows=count,
            last_complete_audio_sequence=last_sequence,
            row_wait_reads=int(diagnostic["row_wait_reads"]) + 1)
        if count >= target_count:
            return rows if frame_reader is None else frame_reader.snapshot()
        time.sleep(min(0.005, max(0.0, deadline - time.monotonic())))
        now = time.monotonic()
    raise SmokeBlocked(
        "observations", "process-local input rows did not reach their fixed boundary",
        diagnostic=diagnostic)


def save_private_process_local_state(owner: "OwnedContinuationFrontend", log: Path,
                                     state_path: Path, started_ns: int, *,
                                     after_frame_advance: bool = False,
                                     require_public_sram: bool = True
                                     ) -> dict[str, object]:
    """Save one exact paused process-local boundary and parse its actual slot."""
    if (not isinstance(owner, OwnedContinuationFrontend) or
            owner.process_local is not True or owner.process is None or
            type(after_frame_advance) is not bool or
            type(require_public_sram) is not bool or
            type(started_ns) is not int or started_ns <= 0):
        raise SmokeBlocked("state-container", "invalid process-local state-save request")
    process = owner.process
    if state_path.parent.is_symlink() or not state_path.parent.is_dir():
        raise SmokeBlocked("state-container", "process-local state directory is unavailable")
    previous_saves = continuation_event_count(read_frontend_log(log), "S")
    if after_frame_advance:
        sent = send_frontend_stdin_sequence(
            process, ("PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE"))
        if sent.get("bytes_written") != len(b"PAUSE_TOGGLE\nHALT_REPLAY\nSAVE_STATE\n"):
            raise SmokeBlocked("input", "paused process-local save sequence was incomplete")
    else:
        owner.send("SAVE_STATE")
    records = _wait_continuation_event_count(
        log, "S", previous_saves + 1, process, owner.deadline)
    save_records = [values for kind, values in records if kind == "S"]
    if (len(save_records) < previous_saves + 1 or
            save_records[previous_saves][1] == 0):
        raise SmokeBlocked("continuation-observations", "process-local state save lacks a completed-frame marker")
    captured = _wait_for_private_rastate(
        state_path, process, started_ns, owner.deadline)
    mem = captured.get("mem")
    container = captured.get("container")
    if not isinstance(mem, bytes) or not isinstance(container, bytes):
        raise SmokeBlocked("state-container", "process-local save lacks a complete RASTATE/MEM payload")
    outcome = public_save_guest_sram_outcome(mem)
    if require_public_sram and outcome is None:
        digest = preserve_private_unclassified_state(state_path.parent, mem)
        raise SmokeBlocked(
            "state-container",
            "actual process-local state lacks expected save-guest effects "
            f"(private GNST sha256 {digest})")
    return {"name": state_path.name, "container": container, "mem": mem,
            "sram_outcome": outcome,
            "guest_readback": public_save_guest_readback(mem),
            "container_sha256": captured["container_sha256"],
            "mem_sha256": captured["mem_sha256"]}


def invoke_independent_reset_prefix_state(runner: Path, bundle: Path,
                                          context: dict[str, object],
                                          work: Path, *,
                                          expected_future_frames: int =
                                          CONTINUATION_WINDOW_FRAMES,
                                          initial_sram: bytes | None = None,
                                          allow_unrendered: bool = False) -> dict[str, object]:
    """Start from reset, replay the selected private prefix, and capture GNST.

    ``allow_unrendered`` admits a reset-prefix boundary that precedes the
    BIOS's first full raw frame. It relaxes only the rendered-output checks;
    the paired export/import trace equality is still required.

    ``work`` must be an existing owned directory; this helper creates its
    exclusive ``independent-reset-prefix`` child without creating parents.
    """
    if initial_sram is not None and (
            not isinstance(initial_sram, bytes) or len(initial_sram) != 0x10000):
        raise SmokeBlocked("continuation-witness", "independent initial SRAM must contain exactly 65536 bytes")
    capture_frame = context.get("capture_frame")
    masks = context.get("masks")
    if (type(capture_frame) is not int or
            type(expected_future_frames) is not int or
            not 1 <= expected_future_frames <= 8 or
            not isinstance(masks, list) or
            len(masks) <= capture_frame + expected_future_frames):
        raise SmokeBlocked("continuation-witness", "independent reset-prefix schedule is unavailable")
    root = work / "independent-reset-prefix"
    output = root / "process-output"
    try:
        if not work.is_dir() or work.is_symlink():
            raise NotADirectoryError("reset-prefix work parent is unavailable")
        root.mkdir(mode=0o700)
        output.mkdir(mode=0o700)
    except OSError as error:
        raise SmokeBlocked(
            "continuation-witness",
            f"independent reset-prefix workspace is not fresh (errno {error.errno})") from error
    schedule_path = root / "schedule.bin"
    state_path = output / "continuation.bin"
    trace_path = output / "uninterrupted.trace"
    sram_path = output / "historical-sram.bin"
    try:
        if (capture_frame < 0 or len(masks) > 3600 or
                any(type(mask) is not int or not 0 <= mask <= 0x000FFFFF
                    for mask in masks)):
            raise ValueError("invalid Phase 09 reset-prefix schedule")
        future_frames = len(masks) - capture_frame - 1
        if future_frames != expected_future_frames:
            raise ValueError("Phase 09 reset-prefix suffix length differs")
        schedule_bytes = (b"GNSL" + struct.pack(
            ">5I", 1, capture_frame, future_frames, 2, len(masks)) +
            b"".join(struct.pack(">I", mask) for mask in masks))
    except (TypeError, ValueError, struct.error) as error:
        raise SmokeBlocked("continuation-witness", "independent reset-prefix schedule is invalid") from error
    write_private_bytes(schedule_path, schedule_bytes, 64 * 1024)
    initial_arguments: list[str] = []
    if initial_sram is not None:
        initial_path = root / "initial-sram.bin"
        write_private_bytes(initial_path, initial_sram, 0x10000)
        initial_arguments = ["--initial-sram", str(initial_path)]
    unrendered_arguments = ["--allow-unrendered"] if allow_unrendered else []
    supervisor = Path(__file__).resolve().parents[2] / "tests/sdk/test_state_exchange.py"
    try:
        child = subprocess.run(
            [sys.executable, str(supervisor), "--mode", "local", "--runner",
             str(runner.resolve()), "--bundle", str(bundle.resolve()),
             "--schedule", str(schedule_path), *initial_arguments,
             *unrendered_arguments, "--output-dir", str(output)],
            cwd=Path(__file__).resolve().parents[2], stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, check=False, timeout=180)
    except (OSError, subprocess.SubprocessError) as error:
        raise SmokeBlocked("continuation-witness", "independent reset-prefix process could not complete") from error
    if (not isinstance(child.stdout, bytes) or not isinstance(child.stderr, bytes) or
            len(child.stdout) > RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT or
            len(child.stderr) > RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT):
        raise SmokeBlocked("continuation-witness", "independent reset-prefix output exceeded its bound")
    try:
        write_private_bytes(root / "native-state-supervisor.stdout",
                            child.stdout, RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT)
        write_private_bytes(root / "native-state-supervisor.stderr",
                            child.stderr, RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT)
    except (OSError, SmokeBlocked) as error:
        raise SmokeBlocked(
            "continuation-witness",
            "independent reset-prefix supervisor output could not be retained") from error
    result_lines = [line for line in child.stdout.splitlines()
                    if line.startswith(b"STATE_LOCAL_RESULT ")]
    if len(result_lines) != 1:
        raise SmokeBlocked("continuation-witness", "independent reset-prefix result is missing or duplicated")
    try:
        result = json.loads(result_lines[0].split(b" ", 1)[1])
    except (json.JSONDecodeError, IndexError) as error:
        raise SmokeBlocked("continuation-witness", "independent reset-prefix result is malformed") from error
    state = read_private_regular_file(state_path, 1024 * 1024)
    trace = read_private_regular_file(trace_path, 8 * 1024 * 1024)
    saved_sram = read_private_regular_file(sram_path, 0x10000)
    if (child.returncode != 0 or not isinstance(result, dict) or
            result.get("schema_version") != 1 or result.get("outcome") != "pass" or
            result.get("cases") != 1 or type(result.get("assertions")) is not int or
            result["assertions"] <= 0 or result.get("independent_processes") is not True or
            result.get("full_trace_equal") is not True or
            result.get("future_frames") != expected_future_frames or
            result.get("state_bytes") != len(state) or len(saved_sram) != 0x10000 or
            (allow_unrendered and
             result.get("unrendered_boundary") is not True) or
            len(trace) <= 12 or trace[:4] != b"GNSL"):
        raise SmokeBlocked("continuation-witness", "independent reset-prefix evidence did not pass")
    return {"state": state, "trace_sha256": hashlib.sha256(trace).hexdigest(),
            "state_sha256": hashlib.sha256(state).hexdigest(),
            "future_frames": result["future_frames"],
            "assertions": result["assertions"],
            "independent_processes": True, "started_from_reset": True,
            "prefix_replayed": True, "unrendered_boundary": allow_unrendered}


def invoke_frontend_native_witness(runner: Path, bundle: Path, mem: bytes,
                                   observations: dict[str, object], work: Path,
                                   stem: str, *, capture_final_state: bool = False) -> dict[str, object]:
    if type(capture_final_state) is not bool:
        raise SmokeBlocked("continuation-witness", "invalid final-state witness request")
    try:
        runner_info = runner.lstat()
    except OSError as error:
        raise SmokeBlocked(
            "preflight", "native state witness executable is unavailable") from error
    if (runner.name not in {"sdk_state_process", "sdk_state_process.exe"} or
            not stat_module.S_ISREG(runner_info.st_mode) or
            stat_module.S_ISLNK(runner_info.st_mode) or
            not os.access(runner, os.X_OK)):
        raise SmokeBlocked(
            "preflight", "native state witness must be the executable SDK process runner")
    frames = observations.get("frames")
    if not isinstance(frames, list) or len(frames) != CONTINUATION_WINDOW_FRAMES:
        raise SmokeBlocked("continuation-witness", "observed future input window is incomplete")
    state_path = work / f"{stem}.gnst"
    inputs_path = work / f"{stem}.gnfi"
    trace_path = work / f"{stem}.gnfo"
    write_private_bytes(state_path, mem, 1024 * 1024)
    inputs = bytearray(b"GNFI" + struct.pack(">II", 1, len(frames)))
    for frame in frames:
        inputs.extend(struct.pack(">IQ", frame["input_mask"], frame["cycle_delta"]))
    write_private_bytes(inputs_path, bytes(inputs), 1024)
    final_path = work / f"{stem}.final.gnst"
    final_arguments = ["--final-state", str(final_path)] if capture_final_state else []
    try:
        child = subprocess.run(
            [str(runner), "frontend-import", str(bundle), str(state_path),
             str(inputs_path), str(trace_path), *final_arguments],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=60,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise SmokeBlocked("continuation-witness", "fresh native witness process could not complete") from error
    if child.returncode != 0 or len(child.stdout) > 256 * 1024:
        raise SmokeBlocked("continuation-witness", "fresh native witness rejected the actual frontend state",
                           diagnostic={"return_code": child.returncode,
                                       "stdout_sha256": hashlib.sha256(child.stdout).hexdigest(),
                                       "stderr_sha256": hashlib.sha256(child.stderr).hexdigest()})
    result_lines = [line for line in child.stdout.splitlines()
                    if line.startswith(b"STATE_FRONTEND_RESULT ")]
    if len(result_lines) != 1:
        raise SmokeBlocked("continuation-witness", "fresh native witness result is missing or duplicated")
    try:
        result = json.loads(result_lines[0].split(b" ", 1)[1])
    except (json.JSONDecodeError, IndexError) as error:
        raise SmokeBlocked("continuation-witness", "fresh native witness result is malformed") from error
    if (result.get("outcome") != "pass" or result.get("frames") != 4 or
            result.get("state_bytes") != len(mem)):
        retained = {
            "actual-frontend.gnst": (state_path, 1024 * 1024),
            "actual-frontend.gnfi": (inputs_path, 1024),
            "actual-frontend.gnfo": (trace_path, 8 * 1024 * 1024),
        }
        for name, (source, maximum) in retained.items():
            try:
                payload = read_private_regular_file(source, maximum)
            except SmokeBlocked:
                continue
            write_private_bytes(work.parent.parent / name, payload, maximum)
        raise SmokeBlocked(
            "continuation-witness",
            "fresh native witness did not prove known-signal continuation",
            diagnostic={key: result.get(key) for key in (
                "outcome", "assertions", "frames", "elapsed_cycles",
                "nonzero_audio_samples", "nonzero_video_bytes", "state_bytes")},
        )
    trace = read_private_regular_file(trace_path, 8 * 1024 * 1024)
    stats = compare_frontend_trace(trace, observations)
    evidence = {"result": result, "trace_sha256": hashlib.sha256(trace).hexdigest(),
                "comparison": stats}
    if capture_final_state:
        final_state = read_private_regular_file(final_path, 1024 * 1024)
        _mvs_state_memory_bounds(final_state)
        evidence["final_state"] = final_state
    return evidence


def frontend_native_witness_runner(args: argparse.Namespace) -> Path:
    """Resolve the native SDK runner, distinct from the Python tracer source."""
    runner = getattr(args, "independent_state_runner", None)
    if isinstance(runner, Path):
        return runner.resolve()
    # Legacy callers pass the native runner as ``witness``. Phase 09 supplies
    # both paths explicitly and always takes the native executable above.
    return args.witness.resolve()


def _independent_history_context(masks: list[int]) -> dict[str, object]:
    if not masks or len(masks) + 4 > 3600:
        raise SmokeBlocked("continuation-witness", "independent history exceeds the reset-prefix schedule bound")
    return {"capture_frame": len(masks) - 1, "masks": [*masks, 0, 0, 0, 0]}


def _require_sram_writeback(savefiles: Path, expected_state: bytes) -> dict[str, object]:
    snapshot = frontend_sram_snapshot(savefiles)
    expected = extract_mvs_save_ram(expected_state)
    if (snapshot is None or snapshot.get("bytes") != len(expected) or
            snapshot.get("sha256") != hashlib.sha256(expected).hexdigest()):
        raise SmokeBlocked("sram-policy", "frontend exit SRAM differs from the independently executed history")
    return snapshot


def _invoke_independent_neutral_tail(runner: Path, bundle: Path, state: bytes,
                                     masks: list[int], work: Path) -> bytes:
    """Continue an independent expected boundary through existing neutral rows."""
    if len(masks) > 8 or any(type(mask) is not int or mask != 0 for mask in masks):
        raise SmokeBlocked("continuation-witness", "post-save neutral history exceeds the bounded local witness")
    if not masks:
        return state
    root = work / "independent-neutral-tail"
    root.mkdir(mode=0o700)
    paths = {name: root / name for name in ("state.gnst", "sram.bin", "schedule.bin", "tail.trace", "final.gnst")}
    write_private_bytes(paths["state.gnst"], state, 1024 * 1024)
    write_private_bytes(paths["sram.bin"], extract_mvs_save_ram(state), 0x10000)
    schedule = (b"GNSL" + struct.pack(">5I", 1, 0, len(masks), 2, len(masks) + 1) +
                b"".join(struct.pack(">I", mask) for mask in [0, *masks]))
    write_private_bytes(paths["schedule.bin"], schedule, 64 * 1024)
    try:
        child = subprocess.run(
            [str(runner), "local-import", str(bundle), str(paths["schedule.bin"]),
             str(paths["state.gnst"]), str(paths["sram.bin"]), str(paths["tail.trace"]),
             "--final-state", str(paths["final.gnst"])],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
    except (OSError, subprocess.SubprocessError) as error:
        raise SmokeBlocked("continuation-witness", "independent neutral tail did not complete") from error
    if len(child.stdout) > RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT or len(child.stderr) > RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT:
        raise SmokeBlocked("continuation-witness", "independent neutral tail output exceeded its bound")
    write_private_bytes(root / "stdout", child.stdout, RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT)
    write_private_bytes(root / "stderr", child.stderr, RESET_PREFIX_SUPERVISOR_OUTPUT_LIMIT)
    lines = [line for line in child.stdout.splitlines() if line.startswith(b"STATE_LOCAL_RESULT ")]
    try:
        result = json.loads(lines[0].split(b" ", 1)[1]) if len(lines) == 1 else None
    except (ValueError, IndexError) as error:
        raise SmokeBlocked("continuation-witness", "independent neutral tail result is malformed") from error
    if (child.returncode != 0 or not isinstance(result, dict) or result.get("outcome") != "pass" or
            result.get("mode") != "local-import" or result.get("future_frames") != len(masks) or
            type(result.get("assertions")) is not int or result["assertions"] <= 0 or
            result.get("state_bytes") != len(state)):
        raise SmokeBlocked("continuation-witness", "independent neutral tail evidence did not pass")
    trace = read_private_regular_file(paths["tail.trace"], 8 * 1024 * 1024)
    if len(trace) <= 12 or trace[:4] != b"GNSL":
        raise SmokeBlocked("continuation-witness", "independent neutral tail trace is incomplete")
    final = read_private_regular_file(paths["final.gnst"], 1024 * 1024)
    _mvs_state_memory_bounds(final)
    return final


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


FRESH_PROCESS_IDENTITY_FIELDS = (
    "retroarch_sha256", "core_sha256", "observed_core_sha256",
    "content_sha256", "bios_sha256", "route_sha256", "witness_sha256",
    "effective_config_sha256",
)


def validate_fresh_process_lifecycle(exporter: object, importer: object,
                                     expected_identity: object,
                                     expected_invocation_id: str
                                     ) -> dict[str, object]:
    """Require a terminated source frontend and a source-matched fresh importer."""
    def reject(reason: str) -> None:
        raise SmokeBlocked("fresh-process-lifecycle", reason)

    if (not isinstance(exporter, dict) or not isinstance(importer, dict) or
            not isinstance(expected_identity, dict) or
            set(expected_identity) != set(FRESH_PROCESS_IDENTITY_FIELDS) or
            not isinstance(expected_invocation_id, str) or
            re.fullmatch(r"[0-9a-f]{24}", expected_invocation_id) is None):
        reject("fresh-process-evidence-shape-invalid")
    for digest in expected_identity.values():
        if (not isinstance(digest, str) or
                re.fullmatch(r"[0-9a-f]{64}", digest) is None):
            reject("fresh-process-source-identity-invalid")
    for record, role in ((exporter, "exporter"), (importer, "importer")):
        pid = record.get("pid")
        start = record.get("process_start")
        started = record.get("started_at_ns")
        exited = record.get("exited_at_ns")
        if (type(pid) is not int or pid <= 0 or
                not isinstance(start, str) or not start or len(start) > 256 or
                type(started) is not int or started <= 0 or
                type(exited) is not int or exited <= started or
                record.get("invocation_id") != expected_invocation_id or
                record.get("identity") != expected_identity or
                type(record.get("autosave_interval_seconds")) is not int or
                record.get("autosave_interval_seconds") != 0):
            reject(f"fresh-process-{role}-identity-or-lifecycle-invalid")
        for key in ("core_sha256", "observed_core_sha256", "content_sha256", "bios_sha256",
                    "route_sha256", "witness_sha256", "effective_config_sha256"):
            if expected_identity.get(key) != record["identity"].get(key):
                reject(f"fresh-process-{role}-source-mismatch")
    # `ps lstart` has one-second resolution; the owned child PID plus its
    # captured start string form the process identity, so two distinct PIDs
    # launched in one second may legitimately share the string.
    if exporter["pid"] == importer["pid"]:
        reject("fresh-process-importer-reused-exporter-identity")
    if (exporter.get("exited") is not True or
            type(exporter.get("exit_code")) is not int or exporter.get("exit_code") != 0 or
            exporter["exited_at_ns"] >= importer["started_at_ns"]):
        reject("fresh-process-exporter-not-terminated-before-import")
    if (importer.get("exited") is not True or
            type(importer.get("exit_code")) is not int or importer.get("exit_code") != 0):
        reject("fresh-process-importer-not-terminated-cleanly")
    if exporter.get("save_event") is not True:
        reject("fresh-process-exporter-save-event-missing")
    if importer.get("restore_event") is not True:
        reject("fresh-process-importer-restore-event-missing")
    if importer.get("completed_frame_witness") is not True:
        reject("fresh-process-completed-frame-witness-missing")
    container_digest = exporter.get("state_container_sha256")
    imported_container_digest = importer.get("loaded_state_container_sha256")
    saved_digest = exporter.get("native_mem_sha256")
    restored_digest = importer.get("restored_mem_sha256")
    saved_size = exporter.get("native_mem_bytes")
    restored_size = importer.get("restored_mem_bytes")
    if (not isinstance(container_digest, str) or
            re.fullmatch(r"[0-9a-f]{64}", container_digest) is None or
            imported_container_digest != container_digest or
            not isinstance(saved_digest, str) or
            re.fullmatch(r"[0-9a-f]{64}", saved_digest) is None or
            type(saved_size) is not int or not 72 <= saved_size <= 1024 * 1024):
        reject("fresh-process-exported-state-identity-invalid")
    if (restored_digest != saved_digest or restored_size != saved_size):
        reject("fresh-process-restored-payload-mismatch")
    return {
        "status": "pass",
        "invocation_id": expected_invocation_id,
        "exporter_pid": exporter["pid"],
        "importer_pid": importer["pid"],
        "exporter_process_start": exporter["process_start"],
        "importer_process_start": importer["process_start"],
        "state_container_sha256": container_digest,
        "imported_container_matches_capture": True,
        "exporter_exited_before_importer": True,
        "restored_payload_matches_capture": True,
        "autosave_interval_seconds": 0,
        "identity": dict(expected_identity),
    }


def effective_frontend_configuration_sha256(config: Path, workspace: Path) -> str:
    """Hash the effective config while normalizing only its private root path."""
    data = read_private_regular_file(config, 12 * 1024)
    root = os.fsencode(str(workspace.resolve(strict=True)))
    if not root or root not in data:
        raise SmokeBlocked("identity", "isolated frontend configuration root is missing")
    return hashlib.sha256(data.replace(root, b"$WORK")).hexdigest()


def parse_frontend_audio_capture(path: Path, *, owned_directory: Path,
                                 started_ns: int, finished_ns: int,
                                 maximum_bytes: int = AUDIO_CAPTURE_MAX_BYTES,
                                 _allow_empty: bool = False) -> dict[str, object]:
    """Validate a fresh bounded RetroArch WAV of raw libretro audio callbacks.

    RetroArch v1.22.2 forwards the recorder's input batch before audio flush
    applies mute, resampling, DSP, and device output. The receipt therefore
    binds frontend callback PCM, never device playback or listener audibility.
    """
    if (type(started_ns) is not int or type(finished_ns) is not int or
            started_ns <= 0 or finished_ns < started_ns or
            type(maximum_bytes) is not int or not 44 <= maximum_bytes <= AUDIO_CAPTURE_MAX_BYTES or
            type(_allow_empty) is not bool):
        raise SmokeBlocked("audio-capture", "invalid audio capture bounds")
    root = Path(owned_directory)
    target = Path(path)
    try:
        root_real = root.resolve(strict=True)
        before_path = target.lstat()
        resolved = target.resolve(strict=True)
    except OSError as error:
        raise SmokeBlocked("audio-capture", "frontend audio capture is missing") from error
    if (stat_module.S_ISLNK(before_path.st_mode) or not stat_module.S_ISREG(before_path.st_mode)
            or not resolved.is_relative_to(root_real)
            or before_path.st_size < 44 or before_path.st_size > maximum_bytes
            or not started_ns <= before_path.st_mtime_ns <= finished_ns):
        raise SmokeBlocked("audio-capture", "frontend audio capture is stale, oversized, or outside its owner")
    descriptor = -1
    try:
        flags = os.O_RDONLY | BINARY_FLAGS | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(target, flags)
        before_fd = os.fstat(descriptor)
        if (not stat_module.S_ISREG(before_fd.st_mode) or
                (before_fd.st_dev, before_fd.st_ino, before_fd.st_size, before_fd.st_mtime_ns) !=
                (before_path.st_dev, before_path.st_ino, before_path.st_size, before_path.st_mtime_ns)):
            raise SmokeBlocked("audio-capture", "frontend audio capture changed before read")
        chunks = []
        total = 0
        while total <= maximum_bytes:
            chunk = os.read(descriptor, min(1024 * 1024, maximum_bytes + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        after_fd = os.fstat(descriptor)
        after_path = target.lstat()
        if (total > maximum_bytes or
                (before_fd.st_dev, before_fd.st_ino, before_fd.st_size, before_fd.st_mtime_ns) !=
                (after_fd.st_dev, after_fd.st_ino, after_fd.st_size, after_fd.st_mtime_ns) or
                (after_fd.st_dev, after_fd.st_ino, after_fd.st_size, after_fd.st_mtime_ns) !=
                (after_path.st_dev, after_path.st_ino, after_path.st_size, after_path.st_mtime_ns)):
            raise SmokeBlocked("audio-capture", "frontend audio capture changed during read")
    except OSError as error:
        raise SmokeBlocked("audio-capture", "frontend audio capture could not be read safely") from error
    finally:
        if descriptor >= 0:
            os.close(descriptor)
    encoded = b"".join(chunks)
    container = "riff_wave"
    if (len(encoded) >= 56 and encoded[:8] == b"RIFF\0\0\0\0" and
            encoded[12:24] == b"WAVE\0fmt \0\0\0" and
            encoded[44:52] == b"data\0\0\0\0"):
        # Pinned RetroArch v1.22.2 record/drivers/record_wav.c writes its
        # wav_hdr_t directly: char[5] tags and ABI padding make 56 bytes.
        # Recognize only this exact layout; it is explicitly not standard WAV.
        # https://github.com/libretro/RetroArch/blob/v1.22.2/record/drivers/record_wav.c
        riff_size, = struct.unpack_from("<I", encoded, 8)
        fmt_size, = struct.unpack_from("<I", encoded, 24)
        tag, channels, sample_rate, byte_rate, block, bits = struct.unpack_from(
            "<HHIIHH", encoded, 28)
        data_size, = struct.unpack_from("<I", encoded, 52)
        if (riff_size != len(encoded) - 12 or fmt_size != 16 or tag != 1 or
                channels != 2 or sample_rate != 48000 or byte_rate != 192000 or
                block != 4 or bits != 16 or data_size != len(encoded) - 56 or
                data_size % 4 != 0):
            raise SmokeBlocked("audio-capture", "pinned recorder header is incomplete or unsupported")
        container = "retroarch_v1_22_2_wav_padded56"
        sample_width, compression = 2, "NONE"
        frame_count = data_size // 4
        samples = encoded[56:]
    else:
        if (len(encoded) < 12 or encoded[:4] != b"RIFF" or encoded[8:12] != b"WAVE" or
                struct.unpack_from("<I", encoded, 4)[0] != len(encoded) - 8):
            raise SmokeBlocked("audio-capture", "frontend audio capture is not a complete RIFF/WAVE file")
        try:
            import wave
            with wave.open(io.BytesIO(encoded), "rb") as capture:
                channels = capture.getnchannels()
                sample_width = capture.getsampwidth()
                sample_rate = capture.getframerate()
                frame_count = capture.getnframes()
                compression = capture.getcomptype()
                samples = capture.readframes(frame_count)
        except (EOFError, OSError, wave.Error) as error:
            raise SmokeBlocked("audio-capture", "frontend audio capture is not a complete WAV") from error
    expected_bytes = frame_count * 4
    if (channels != 2 or sample_width != 2 or sample_rate != 48000 or
            compression != "NONE" or frame_count < 0 or
            (frame_count == 0 and not _allow_empty) or len(samples) != expected_bytes):
        raise SmokeBlocked("audio-capture", "frontend audio capture format or frame count is unsupported")
    sample_values = (sample[0] for sample in struct.iter_unpack("<h", samples))
    nonzero_samples = 0
    peak = 0
    for value in sample_values:
        if value:
            nonzero_samples += 1
            peak = max(peak, abs(value))
    if not nonzero_samples and not (_allow_empty and frame_count == 0):
        raise SmokeBlocked("audio-capture", "frontend audio capture is silent")
    return {
        # Empty startup segments are diagnostic candidates, never qualification.
        "status": "empty" if frame_count == 0 else "pass",
        "container": container,
        "stage": "frontend_libretro_audio_callback_pre_flush",
        "format": "pcm_s16le_interleaved_stereo",
        "sample_rate_hz": sample_rate,
        "channels": channels,
        "sample_width_bytes": sample_width,
        "sample_frames": frame_count,
        "pcm_bytes": len(samples),
        "pcm_sha256": hashlib.sha256(samples).hexdigest(),
        "recording_sha256": hashlib.sha256(encoded).hexdigest(),
        "nonzero_samples": nonzero_samples,
        "peak_sample": peak,
        "capture_bytes": len(encoded),
        "capture_started_ns": started_ns,
        "capture_finished_ns": finished_ns,
        "capture_mtime_ns": after_fd.st_mtime_ns,
    }


def extract_frontend_audio_pcm(path: Path, *, owned_directory: Path,
                               started_ns: int, finished_ns: int,
                               expected_capture: object) -> bytes:
    """Return only stable callback PCM bound to a previously validated WAV receipt."""
    if not isinstance(expected_capture, dict):
        raise SmokeBlocked("audio-capture", "frontend audio capture receipt is invalid")
    try:
        before = parse_frontend_audio_capture(
            path, owned_directory=owned_directory, started_ns=started_ns,
            finished_ns=finished_ns)
        encoded = read_private_regular_file(Path(path), AUDIO_CAPTURE_MAX_BYTES)
        after = parse_frontend_audio_capture(
            path, owned_directory=owned_directory, started_ns=started_ns,
            finished_ns=finished_ns)
    except SmokeBlocked as error:
        raise SmokeBlocked("audio-capture", "frontend audio capture changed or became invalid") from error
    fields = ("container", "stage", "format", "sample_rate_hz", "channels",
              "sample_width_bytes", "sample_frames", "pcm_bytes", "pcm_sha256",
              "recording_sha256", "capture_bytes", "capture_mtime_ns")
    if (before != after or any(expected_capture.get(field) != before.get(field)
                                for field in fields) or
            len(encoded) != before["capture_bytes"] or
            hashlib.sha256(encoded).hexdigest() != before["recording_sha256"]):
        raise SmokeBlocked("audio-capture", "frontend audio capture receipt changed")
    if before["container"] == "retroarch_v1_22_2_wav_padded56":
        pcm = encoded[56:]
    else:
        try:
            import wave
            with wave.open(io.BytesIO(encoded), "rb") as capture:
                pcm = capture.readframes(capture.getnframes())
        except (EOFError, OSError, wave.Error) as error:
            raise SmokeBlocked("audio-capture", "frontend callback PCM cannot be decoded") from error
    if (len(pcm) != before["sample_frames"] * 4 or
            hashlib.sha256(pcm).hexdigest() != before["pcm_sha256"]):
        raise SmokeBlocked("audio-capture", "frontend callback PCM count or identity changed")
    return pcm


def select_frontend_audio_recording(captures: Path, *, started_ns: int,
                                    finished_ns: int,
                                    restart_directory: Path | None = None,
                                    include_internal_path: bool = False) -> dict[str, object]:
    """Require one complete stream from this run; AV reinit may leave an empty startup file."""
    if type(include_internal_path) is not bool:
        raise SmokeBlocked("audio-capture", "invalid audio capture selection options")
    root = Path(captures)
    directory = (root / "recordings" if restart_directory is None
                 else Path(restart_directory))
    if directory.is_symlink() or not directory.is_dir():
        raise SmokeBlocked("audio-capture", "owned recorder restart directory is missing")
    entries = []
    for entry in directory.iterdir():
        info = entry.lstat()
        if not stat_module.S_ISREG(info.st_mode):
            raise SmokeBlocked("audio-capture", "owned recording candidate is not a regular file")
        entries.append(entry)
        if len(entries) > (2 if restart_directory is None else 4):
            raise SmokeBlocked("audio-capture", "recorder restart count exceeds its bound")
    initial = root / "frontend-audio-callback.wav"
    try:
        initial_info = initial.lstat()
    except OSError as error:
        raise SmokeBlocked("audio-capture", "owned recording candidate is missing") from error
    if not stat_module.S_ISREG(initial_info.st_mode):
        raise SmokeBlocked("audio-capture", "owned recording candidate is not a regular file")
    if not started_ns <= initial_info.st_mtime_ns <= finished_ns:
        raise SmokeBlocked("audio-capture", "initial audio recording is stale")
    fresh_entries = []
    for entry in entries:
        info = entry.lstat()
        if started_ns <= info.st_mtime_ns <= finished_ns:
            fresh_entries.append(entry)
    if len(fresh_entries) > 2:
        raise SmokeBlocked("audio-capture", "fresh recorder restart count exceeds its bound")
    candidates = [initial, *fresh_entries]
    total, empty, nonempty = 0, 0, []
    for path in candidates:
        try:
            info = path.lstat()
        except OSError as error:
            raise SmokeBlocked("audio-capture", "owned recording candidate is missing") from error
        if not stat_module.S_ISREG(info.st_mode):
            raise SmokeBlocked("audio-capture", "owned recording candidate is not a regular file")
        total += info.st_size
        if total > AUDIO_CAPTURE_MAX_BYTES:
            raise SmokeBlocked("audio-capture", "combined recordings exceed their output bound")
        result = parse_frontend_audio_capture(
            path, owned_directory=path.parent, started_ns=started_ns,
            finished_ns=finished_ns, _allow_empty=True)
        if result["status"] == "empty":
            if path != initial:
                raise SmokeBlocked("audio-capture", "restarted recording contains no PCM")
            empty += 1
        else:
            if path == initial or path.is_relative_to(root):
                owner = "capture_directory"
                relative_path = path.relative_to(root).as_posix()
            else:
                owner = "restart_directory"
                relative_path = path.relative_to(directory).as_posix()
            nonempty.append({**result, "recording_owner": owner,
                             "recording_relative_path": relative_path,
                             **({"recording_path": path} if include_internal_path else {})})
    if len(nonempty) != 1:
        raise SmokeBlocked("audio-capture", "one complete nonempty recording is required")
    return {**nonempty[0], "startup_empty_recordings": empty}


def stop_owned_frontend_recording(process, keys, timeout: float) -> None:
    """Use the owned frontend's ordinary exit so the recorder finalizes."""
    if type(timeout) not in (int, float) or not 0 < timeout <= 8:
        raise SmokeBlocked("unload", "invalid recording shutdown timeout")
    keys.post_key(53, True)  # Configured Escape: normal runloop shutdown.
    try:
        time.sleep(0.05)
    finally:
        keys.post_key(53, False)
    if reap_frontend(process, timeout) != 0:
        raise SmokeBlocked("unload", "frontend did not finalize recording through normal exit")


def parse_frontend_audio_frame_records(
        encoded: bytes, *, start_sequence: int = 1,
        current_epoch_only: bool = False) -> list[dict[str, object]]:
    """Validate bounded complete per-frame records starting at a known sequence.

    A guest reset restarts the chip sequence at 1 with ``reset=1``. Live
    baseline callers that use the row count as an exact ordinal pass
    ``current_epoch_only=True`` so the returned rows are the post-reset epoch
    and their sequences start at ``start_sequence`` again. Full-log evidence
    callers keep the strict single-epoch behavior.
    """
    if (not isinstance(encoded, bytes) or len(encoded) > MVS_FRONTEND_LOG_LIMIT or
            type(start_sequence) is not int or not 1 <= start_sequence <= 8192 or
            type(current_epoch_only) is not bool):
        raise SmokeBlocked("audio-frames", "invalid audio frame record input")
    marker = "glueyneo: MVS audio frame:"
    counters = ("chip_clocks", "fm_key_on_writes", "fm_key_off_writes", "fm_register_writes",
                "ssg_register_writes", "ssg_volume_writes", "adpcm_a_register_writes",
                "adpcm_a_control_writes", "adpcm_a_reads", "adpcm_b_register_writes",
                "adpcm_b_control_writes", "adpcm_b_reads", "native_nonzero_frames")
    rows = []
    epoch_start = 0
    text = encoded.decode("utf-8", errors="replace")
    if "glueyneo: MVS audio frame unavailable" in text:
        raise SmokeBlocked("audio-frames", "chip observation unavailable")
    for line in text.splitlines():
        if marker not in line:
            continue
        numbers = line.split(marker, 1)[1].strip().split()
        if (line.count(marker) != 1 or len(numbers) != 18 or
                any(re.fullmatch(r"0|[1-9][0-9]{0,6}", value) is None for value in numbers)):
            raise SmokeBlocked("audio-frames", "malformed chip frame record")
        sequence, mask, cycles, frames, reset, *values = map(int, numbers)
        sequence_ok = sequence == start_sequence + (len(rows) - epoch_start)
        # A guest reset restarts the sequence at 1. The record's `reset` flag is
        # not reliable here: the real seed log's first post-reset frame carries
        # reset=0. Detect the epoch restart from the sequence returning to 1 for
        # live baseline callers; full-log evidence callers stay strict.
        restart = (current_epoch_only and sequence == 1 and
                   len(rows) > epoch_start)
        if (not (sequence_ok or restart) or sequence > 8192 or
                mask > MVS_INPUT_SUPPORTED_MASK or
                not 202752 - 159 <= cycles <= 202752 + 159 or not 0 < frames <= 812 or
                reset not in (0, 1) or any(value > 1_000_000 for value in values) or
                values[-1] > 100_000):
            raise SmokeBlocked("audio-frames", "inconsistent chip frame record")
        if restart:
            epoch_start = len(rows)
        rows.append(dict(sequence=sequence, sampled_mask=mask, elapsed_cycles=cycles,
                         audio_frames=frames, chip=dict(chip_reset=bool(reset), **dict(zip(counters, values)))))
    return rows[epoch_start:] if current_epoch_only else rows


def parse_live_frontend_audio_frame_snapshot(
        encoded: bytes, *, start_sequence: int = 1,
        current_epoch_only: bool = True
        ) -> tuple[list[dict[str, object]], bool]:
    """Parse complete live-log lines and report whether the final line is pending."""
    if not isinstance(encoded, bytes) or len(encoded) > MVS_FRONTEND_LOG_LIMIT:
        raise SmokeBlocked("audio-frames", "invalid audio frame record input")
    if not encoded or encoded.endswith(b"\n"):
        return parse_frontend_audio_frame_records(
            encoded, start_sequence=start_sequence,
            current_epoch_only=current_epoch_only), False
    complete_end = encoded.rfind(b"\n") + 1
    complete_lines = encoded[:complete_end]
    rows = parse_frontend_audio_frame_records(
        complete_lines, start_sequence=start_sequence,
        current_epoch_only=current_epoch_only)
    return rows, True


def _frontend_frame_log_identity(path: Path) -> tuple[int, int]:
    try:
        info = path.lstat()
    except OSError as error:
        raise SmokeBlocked("observations", "frontend frame log identity is unavailable") from error
    return info.st_dev, info.st_ino


class PrivateFrontendFrameRows:
    """Reuse validated rows within one invocation's append-only owned log.

    Every read still checks the bounded file and every prior byte. Only numeric
    parsing of unchanged complete lines is avoided; pending bytes remain part
    of the checked prefix and are parsed only when their newline arrives.
    """

    def __init__(self, path: Path):
        self.path = path
        self.identity: tuple[int, int] | None = None
        self.encoded = b""
        self.complete_end = 0
        self.rows: list[dict[str, object]] = []

    def read_progress(self, path: Path) -> tuple[int, int | None]:
        """Validate every byte and return complete count/last sequence, without copies."""
        if path != self.path:
            raise SmokeBlocked("observations", "frontend frame reader changed its owned log")
        before = _frontend_frame_log_identity(path)
        encoded = read_frontend_log(path)
        after = _frontend_frame_log_identity(path)
        if before != after or (self.identity is not None and after != self.identity):
            raise SmokeBlocked("observations", "frontend frame log was replaced between reads")
        if not encoded.startswith(self.encoded):
            raise SmokeBlocked("observations", "frontend frame log rewrote its validated prefix")
        complete_end = encoded.rfind(b"\n") + 1
        if complete_end > self.complete_end:
            if len(self.rows) == 8192:
                # The full parser already distinguishes an unrelated message
                # after the ceiling from an invalid additional audio row.
                self.rows, _pending = parse_live_frontend_audio_frame_snapshot(encoded)
            else:
                appended, _pending = parse_live_frontend_audio_frame_snapshot(
                    encoded[self.complete_end:complete_end], start_sequence=len(self.rows) + 1)
                self.rows.extend(appended)
        self.identity = after
        self.encoded = encoded
        self.complete_end = complete_end
        return len(self.rows), self.rows[-1]["sequence"] if self.rows else None

    def snapshot(self) -> list[dict[str, object]]:
        """Detach all rows from the last validated read, without another file read."""
        # A caller must not be able to mutate the validated evidence reused by
        # the next poll. Chip counters are the only nested row structure.
        return [{**row, **({"chip": dict(row["chip"])} if "chip" in row else {})}
                for row in self.rows]

    def read(self, path: Path) -> tuple[bytes, list[dict[str, object]], bool]:
        self.read_progress(path)
        return self.encoded, self.snapshot(), self.complete_end != len(self.encoded)


def read_live_frontend_audio_frame_snapshot(
        process_log: Path, process, deadline: float
        ) -> list[dict[str, object]]:
    """Wait for an exact audio baseline, independent of a pending frontend message.

    Pinned RetroArch69a4f runloop.c:907 tags core audio with [libretro INFO].
    Frontend subsystem messages instead begin with a level and [subsystem].
    Only that positively unrelated framing is safe to ignore here: an unknown
    or partial core/logger prefix could hide a required audio row. Unlike the
    target waiter, these callers use the returned length as an exact baseline.
    """
    diagnostic: dict[str, object] = {"schema": "glueyneo.live-audio-snapshot.v1",
                                     "snapshot_read": False}
    while True:
        if frontend_exited(process):
            raise SmokeBlocked(
                "observations", "frontend exited before the live audio frame snapshot was accepted",
                diagnostic=diagnostic)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise SmokeBlocked(
                "observations", "live audio frame snapshot exceeded its fixed boundary",
                diagnostic=diagnostic)
        encoded = read_frontend_log(process_log)
        rows, pending_line = parse_live_frontend_audio_frame_snapshot(encoded)
        tail = encoded[encoded.rfind(b"\n") + 1:] if pending_line else b""
        unrelated_tail = (tail.startswith((b"[INFO] [", b"[WARN] [", b"[ERROR] [", b"[DEBUG] ["))
                          and b"glueyneo" not in tail)
        if not pending_line or unrelated_tail:
            return rows
        # Retain the last bounded read, never read again after deadline/exit.
        # These fields go only through the private-state report allowlist.
        diagnostic.update(snapshot_read=True, frontend_log_bytes=len(encoded),
                          complete_audio_frame_rows=len(rows), pending_tail_bytes=len(tail),
                          pending_tail_prefix_hex=tail[:512].hex(),
                          pending_tail_sha256=hashlib.sha256(tail).hexdigest(),
                          pending_tail_truncated=len(tail) > 512)
        time.sleep(min(0.005, remaining))


def parse_frontend_audio_frames(log_path: Path) -> list[dict[str, object]]:
    """Read opt-in per-frame chip deltas; no sample bytes or hardware-truth claim."""
    try:
        if Path(log_path).is_symlink():
            raise SmokeBlocked("audio-frames", "audio frame log must be owned")
        with Path(log_path).open("rb") as stream:
            encoded = stream.read(MVS_FRONTEND_LOG_LIMIT + 1)
    except OSError as error:
        raise SmokeBlocked("audio-frames", "audio frame log unavailable") from error
    if len(encoded) > MVS_FRONTEND_LOG_LIMIT:
        raise SmokeBlocked("audio-frames", "audio frame log exceeds its bound")
    rows = parse_frontend_audio_frame_records(encoded)
    if not rows:
        raise SmokeBlocked("audio-frames", "audio frame records are missing")
    return rows


def parse_frontend_audio_delivery(log_path: Path) -> dict[str, object]:
    """Read one opt-in adapter total, separately from recorder and device stages."""
    try:
        with Path(log_path).open("rb") as stream:
            encoded = stream.read(MVS_FRONTEND_LOG_LIMIT + 1)
    except OSError as error:
        raise SmokeBlocked("audio-delivery", "adapter audio totals unavailable") from error
    if len(encoded) > MVS_FRONTEND_LOG_LIMIT:
        raise SmokeBlocked("audio-delivery", "adapter audio log exceeds its bound")
    marker = "glueyneo: MVS audio final delivery:"
    lines = [line for line in encoded.decode("utf-8", errors="replace").splitlines() if marker in line]
    if len(lines) != 1 or lines[0].count(marker) != 1:
        raise SmokeBlocked("audio-delivery", "one final adapter audio total is required")
    number = r"(0|[1-9][0-9]{0,6})"
    match = re.search(re.escape(marker) + " generated=" + number +
        " submitted=" + number + " processed=" + number + " discarded=" + number +
        " overreports=" + number + r"$", lines[0])
    if match is None:
        raise SmokeBlocked("audio-delivery", "malformed adapter audio totals")
    generated, submitted, processed, discarded, overreports = map(int, match.groups())
    if (generated > 8192 * 812 or not processed <= submitted <= generated or
            generated != processed + discarded or overreports > 8192):
        raise SmokeBlocked("audio-delivery", "inconsistent adapter audio totals")
    return dict(status="pass", stage="adapter_callback_return_totals",
                generated=generated, submitted=submitted, processed=processed,
                discarded=discarded, overreports=overreports)


def parse_frontend_audio_route(log_path: Path, *, control: str) -> dict[str, object]:
    """Summarize the owned process log without exposing raw host paths."""
    if control not in ("normal", "muted", "disabled"):
        raise SmokeBlocked("audio-route", "unsupported audio route control")
    try:
        info = Path(log_path).stat()
        if not stat_module.S_ISREG(info.st_mode) or info.st_size > MVS_FRONTEND_LOG_LIMIT:
            raise SmokeBlocked("audio-route", "frontend audio route log exceeds its bound")
        with Path(log_path).open("rb") as stream:
            raw = stream.read(MVS_FRONTEND_LOG_LIMIT + 1)
    except OSError as error:
        raise SmokeBlocked("audio-route", "frontend audio route log unavailable") from error
    if len(raw) > MVS_FRONTEND_LOG_LIMIT:
        raise SmokeBlocked("audio-route", "frontend audio route log exceeds its bound")
    text = raw.decode("utf-8", errors="replace")
    driver_match = re.search(
        r"(?i)(?:found audio driver|using audio driver|audio driver)\s*[:=]?\s*[\"']?"
        r"(coreaudio3|coreaudio|null|sdl2?|pulseaudio|alsa|pipewire|wasapi|dsound|xaudio|audioio)\b",
        text,
    )
    driver = driver_match.group(1).lower() if driver_match else "unknown"
    # This driver-owned initialization message is not translated, unlike the
    # generic driver-selection message. Still require the separate started log.
    if driver == "unknown" and re.search(
            r"\[CoreAudio3\] Using buffer size of [1-9][0-9]* bytes: "
            r"\(latency = [0-9]+ ms\)\.", text):
        driver = "coreaudio3"
    started = bool(re.search(r"(?i)started synchronous audio driver|audio driver initialized", text))
    enabled = control != "disabled"
    muted = control == "muted"
    if control == "disabled":
        route_status = "pass" if not started else "fail"
        route_state = "disabled" if not started else "unexpectedly-active"
    elif not enabled:
        route_status, route_state = "unknown", "unknown"
    elif not started or driver in ("unknown", "null"):
        route_status, route_state = "unknown", "unobserved"
    else:
        route_status, route_state = "pass", "active-driver-initialized"
    control_status = ("configured_unverified" if muted else route_status)
    return {
        "status": route_status,
        "control": control,
        "audio_enabled": enabled,
        "mute_configured": muted,
        "driver": driver,
        "driver_initialized": started,
        "route_state": route_state,
        "control_status": control_status,
        "evidence": "launch-config-plus-owned-frontend-stderr",
    }


def frontend_audio_evidence_is_valid(capture: object, route: object, *,
                                     expected_control: str,
                                     delivery: object = None) -> bool:
    """Fail closed on stale/mis-staged PCM or a route inconsistent with its control."""
    if (expected_control not in ("normal", "muted", "disabled") or
            not isinstance(capture, dict) or not isinstance(route, dict)):
        return False
    integer_fields = (
        "sample_rate_hz", "channels", "sample_width_bytes", "sample_frames", "pcm_bytes",
        "nonzero_samples", "peak_sample", "capture_bytes", "capture_started_ns",
        "capture_finished_ns", "capture_mtime_ns",
    )
    if (capture.get("status") != "pass" or
            capture.get("container") not in ("riff_wave", "retroarch_v1_22_2_wav_padded56") or
            capture.get("stage") != "frontend_libretro_audio_callback_pre_flush" or
            capture.get("format") != "pcm_s16le_interleaved_stereo" or
            any(type(capture.get(field)) is not int for field in integer_fields) or
            capture.get("sample_rate_hz") != 48000 or capture.get("channels") != 2 or
            capture.get("sample_width_bytes") != 2 or capture.get("sample_frames") <= 0 or
            capture.get("pcm_bytes") != capture.get("sample_frames") * 4 or
            not 0 < capture.get("nonzero_samples") <= capture.get("sample_frames") * 2 or
            not 0 < capture.get("peak_sample") <= 32768 or
            not capture.get("capture_started_ns") <= capture.get("capture_mtime_ns") <=
                capture.get("capture_finished_ns") or
            not 44 <= capture.get("capture_bytes") <= AUDIO_CAPTURE_MAX_BYTES or
            any(not isinstance(capture.get(field), str) or
                re.fullmatch(r"[0-9a-f]{64}", capture[field]) is None
                for field in ("pcm_sha256", "recording_sha256"))):
        return False
    if (not isinstance(delivery, dict) or delivery.get("status") != "pass" or
            delivery.get("stage") != "adapter_callback_return_totals" or
            any(type(delivery.get(key)) is not int for key in
                ("generated", "submitted", "processed", "discarded", "overreports")) or
            not 0 < delivery["generated"] <= 8192 * 812 or
            delivery["generated"] != delivery["submitted"] or
            delivery["submitted"] != delivery["processed"] or
            capture["sample_frames"] != delivery["processed"] or
            delivery["discarded"] != 0 or delivery["overreports"] != 0):
        return False
    if (route.get("status") != "pass" or route.get("control") != expected_control or
            type(route.get("audio_enabled")) is not bool or
            type(route.get("mute_configured")) is not bool or
            type(route.get("driver_initialized")) is not bool or
            not isinstance(route.get("driver"), str) or
            not isinstance(route.get("route_state"), str)):
        return False
    if expected_control == "disabled":
        return (route["audio_enabled"] is False and route["mute_configured"] is False and
                route["driver_initialized"] is False and route["route_state"] == "disabled" and
                route.get("control_status") == "pass")
    driver_is_active = route["driver_initialized"] and route["driver"] not in ("", "null", "unknown")
    if expected_control == "muted":
        return (route["audio_enabled"] is True and route["mute_configured"] is True and
                route["route_state"] == "active-driver-initialized" and driver_is_active and
                route.get("control_status") == "configured_unverified")
    return (route["audio_enabled"] is True and route["mute_configured"] is False and
            route["route_state"] == "active-driver-initialized" and driver_is_active and
            route.get("control_status") == "pass")


def _gnmv_generic_region_size_valid(role: int, size: int) -> bool:
    """Mirror src/instance.c gn_mvs_region_size_valid for the generic profile.

    BIOS, fixed, audio-program, audio-BIOS and Y-zoom stay exact; program,
    samples and sprites are variable within the MVS board maxima.
    """
    if role == 1:
        return size == 0x80000
    if role == 2:
        return size != 0 and size <= 0x500000 and size % 2 == 0
    if role == 3:
        return size == 0x20000
    if role == 4:
        return size == 0x20000
    if role == 5:
        return 0 < size <= 0x1000000
    if role == 6:
        return 0 < size <= 0x3000000
    if role == 7:
        return size == 0x20000
    if role == 8:
        return size == 0x20000
    return False


def is_normalized_mvs_bundle(content: bytes) -> bool:
    if len(content) < 16 or content[:4] != b"GNMV":
        return False
    version = int.from_bytes(content[4:8], "big")
    profile = int.from_bytes(content[8:12], "big")
    region_count = int.from_bytes(content[12:16], "big")
    generic = False
    if profile == GNMV_PROFILE_MSX:
        expected_sizes = GNMV_REGION_LENGTHS
        maximum_bytes = GNMV_MAX_BYTES
    elif profile == GNMV_PROFILE_LB2:
        expected_sizes = GNMV_LB2_REGION_LENGTHS
        maximum_bytes = GNMV_LB2_MAX_BYTES
        if version != 3 or region_count != 8:
            return False
    elif profile == GNMV_PROFILE_GENERIC:
        expected_sizes = None
        maximum_bytes = GNMV_GENERIC_MAX_BYTES
        generic = True
        if version != 3 or region_count != 8:
            return False
    else:
        return False
    if len(content) > maximum_bytes:
        return False
    if generic:
        expected_roles = GNMV_V3_REQUIRED_ROLES | {7}
    elif version == 2 and profile == GNMV_PROFILE_MSX:
        expected_roles = GNMV_V2_ROLES
    elif version == 3 and region_count in (7, 8):
        expected_roles = GNMV_V3_REQUIRED_ROLES
        if region_count == 8:
            expected_roles = expected_roles | {7}
    else:
        return False
    if region_count != len(expected_roles) or region_count > GNMV_MAX_REGIONS:
        return False
    cursor = 16
    found: set[int] = set()
    for _ in range(region_count):
        if len(content) - cursor < 12:
            return False
        role = int.from_bytes(content[cursor:cursor + 4], "big")
        size = int.from_bytes(content[cursor + 4:cursor + 12], "big")
        cursor += 12
        if role not in GNMV_REGION_LENGTHS or role in found:
            return False
        if generic:
            size_valid = _gnmv_generic_region_size_valid(role, size)
        else:
            size_valid = size == expected_sizes[role]
        if not size_valid or size > len(content) - cursor:
            return False
        cursor += size
        found.add(role)
    return cursor == len(content) and found == expected_roles


def normalized_mvs_bundle_limit(profile: int) -> int:
    if profile == GNMV_PROFILE_MSX:
        return GNMV_MAX_BYTES
    if profile == GNMV_PROFILE_LB2:
        return GNMV_LB2_MAX_BYTES
    if profile == GNMV_PROFILE_GENERIC:
        return GNMV_GENERIC_MAX_BYTES
    return 0


def sanitize_diagnostic_text(text: str, *, temporary_root: Path | None = None) -> str:
    # Frontend and crash output is one unstructured value; drop everything
    # from the first private root (in any known form) to its end.
    roots = [Path(__file__).resolve().parents[2]] + ([temporary_root] if temporary_root is not None else [])
    text = private_paths.redact(text, extra_roots=roots)
    if len(text) > DIAGNOSTIC_OUTPUT_LIMIT:
        marker = "\n[diagnostic output truncated]"
        text = text[-(DIAGNOSTIC_OUTPUT_LIMIT - len(marker)):] + marker
    return text.strip()


def public_json(result: dict[str, object]) -> str:
    """Serialize a result for stdout, failing closed if a private root survives."""
    try:
        text = json.dumps(result, sort_keys=True)
    except (TypeError, ValueError, OverflowError):
        return json.dumps({"status": "fail", "reason": "private-report-serialization-failed"},
                          sort_keys=True)
    try:
        private_paths.scan_public_value(result, (Path(__file__).resolve().parents[2],))
    except private_paths.PrivatePathError:
        result["status"] = "fail"
        text = json.dumps({"status": "fail", "reason": "private-path-survived"}, sort_keys=True)
    return text


def private_state_public_receipt(status: object) -> dict[str, str]:
    """Publish only fixed route/status values; identities and diagnostics stay local.

    Do not add fields from the private result here: even serializable hashes,
    nested witness fields, exception names and diagnostic text can identify
    private media, state or captures. The full report is persisted separately.
    """
    if type(status) is not str or status not in ("pass", "fail", "blocked_or_unknown"):
        status = "fail"
    return {"mode": "private-state", "status": status}


PRIVATE_STATE_IDENTITY_FIELDS = frozenset({
    "phase09_scene_sha256", "schedule_identity", "route_audio_binding_sha256",
    "task01_manifest_sha256", "task01_receipt_sha256", "audio_manifest_sha256",
    "task01_route_log_sha256",
    "audio_receipt_sha256", "action_receipt_sha256", "omission_receipt_sha256",
    "audio_binding_start_sha256", "audio_binding_result_sha256",
    "media_identity_sha256", "importer_sha256", "content_sha256",
    "production_core_sha256", "observed_core_sha256", "witness_sha256",
    "retroarch_sha256",
})


def validate_private_state_identity(expected: object, actual: object) -> bool:
    """Require complete, current source and artifact identities for local state evidence."""
    if (not isinstance(expected, dict) or not isinstance(actual, dict) or
            set(expected) != PRIVATE_STATE_IDENTITY_FIELDS or
            set(actual) != PRIVATE_STATE_IDENTITY_FIELDS):
        return False
    if any(not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None
           for value in (*expected.values(), *actual.values())):
        return False
    return expected == actual


def extract_crash_reason(report: str) -> str:
    selected: list[str] = []
    decoder = json.JSONDecoder()
    cursor = 0
    while cursor < len(report):
        start = report.find("{", cursor)
        if start < 0:
            break
        try:
            record, end = decoder.raw_decode(report, start)
        except json.JSONDecodeError:
            cursor = start + 1
            continue
        cursor = end
        if not isinstance(record, dict):
            continue
        exception = record.get("exception")
        termination = record.get("termination")
        if isinstance(exception, dict):
            fields = [str(exception.get(key, ""))
                      for key in ("type", "signal", "subtype")]
            value = " ".join(field for field in fields if field)
            if value:
                selected.append("Exception: " + value)
        if isinstance(termination, dict):
            fields = [str(termination.get(key, ""))
                      for key in ("namespace", "code", "indicator")]
            value = " ".join(field for field in fields if field)
            if value:
                selected.append("Termination: " + value)
    for line in report.splitlines():
        stripped = line.strip()
        if stripped.startswith("{"):
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError:
                record = None
            if isinstance(record, dict):
                exception = record.get("exception")
                termination = record.get("termination")
                if isinstance(exception, dict):
                    fields = [str(exception.get(key, "")) for key in ("type", "signal", "subtype")]
                    value = " ".join(field for field in fields if field)
                    if value:
                        selected.append("Exception: " + value)
                if isinstance(termination, dict):
                    fields = [str(termination.get(key, "")) for key in ("namespace", "code", "indicator")]
                    value = " ".join(field for field in fields if field)
                    if value:
                        selected.append("Termination: " + value)
            continue
        if re.search(
            r"(?i)(exception type|termination reason|dyld error message|library not loaded|namespace dyld)",
            stripped,
        ):
            selected.append(stripped)
    if not selected and report.lstrip().startswith("{"):
        for section, label, keys in (
            ("exception", "Exception", ("type", "signal", "subtype")),
            ("termination", "Termination", ("namespace", "code", "indicator")),
        ):
            match = re.search(rf'"{section}"\s*:\s*\{{([^}}]*)\}}', report, re.DOTALL)
            if not match:
                continue
            values: list[str] = []
            for key in keys:
                field = re.search(
                    rf'"{key}"\s*:\s*(?:"((?:\\.|[^"\\])*)"|(-?\d+))',
                    match.group(1),
                )
                if field:
                    values.append(field.group(1) if field.group(1) is not None else field.group(2))
            if values:
                selected.append(f"{label}: " + " ".join(values))
    return sanitize_diagnostic_text("\n".join(dict.fromkeys(selected)))


def build_diagnostic(
    *,
    stage: str,
    return_code: int | None,
    survived_before_screenshot: bool | None,
    output: str,
    temporary_root: Path | None = None,
    crash_report: str | None = None,
) -> dict[str, object]:
    record: dict[str, object] = {
        "stage": stage,
        "return_code": return_code,
        "survived_before_screenshot": survived_before_screenshot,
        "output": sanitize_diagnostic_text(output, temporary_root=temporary_root),
        "output_available": bool(output.strip()),
    }
    reason = extract_crash_reason(crash_report or "")
    if reason:
        reason = sanitize_diagnostic_text(reason, temporary_root=temporary_root)
    if not reason and crash_report:
        reason = sanitize_diagnostic_text(crash_report, temporary_root=temporary_root)
    record["macos_crash_reason_available"] = bool(reason)
    if reason:
        record["macos_crash_reason"] = reason
    return record


def compare_launch_probes(no_content: dict[str, object], core_content: dict[str, object]) -> str:
    for probe in (no_content, core_content):
        diagnostic = probe.get("diagnostic")
        if isinstance(diagnostic, dict) and diagnostic.get("stage") == "pid-record":
            # A PID record failure says nothing about whether the frontend started (G3WR-03).
            return "diagnostic-pid-record-failed"
    if not bool(no_content.get("survived_window")):
        return "frontend-startup-failed"
    if not bool(core_content.get("survived_window")):
        return "core-or-content-invocation-failed"
    return "both-launch-probes-survived"


PNG_IEND_TRAILER = b"\x00\x00\x00\x00IEND\xaeB`\x82"
SCREENSHOT_STABLE_SECONDS = 0.05
MAX_CAPTURE_DIMENSION = 4096


def select_fresh_screenshot(directory: Path, prior: dict[Path, int]) -> Path | None:
    """Pick the newest new capture that is a complete, no-longer-growing PNG (WR-04)."""
    candidates: list[tuple[int, Path]] = []
    for path in directory.glob("*.png"):
        try:
            stat = path.stat()
            if path in prior and stat.st_mtime_ns <= prior[path]:
                continue
            if stat.st_size < len(PNG_IEND_TRAILER):
                continue
            with path.open("rb") as stream:
                stream.seek(-len(PNG_IEND_TRAILER), os.SEEK_END)
                if stream.read(len(PNG_IEND_TRAILER)) != PNG_IEND_TRAILER:
                    continue
        except OSError:
            continue
        candidates.append((stat.st_mtime_ns, path))
    for _, path in sorted(candidates, reverse=True):
        try:
            first = path.stat()
            time.sleep(SCREENSHOT_STABLE_SECONDS)
            second = path.stat()
        except OSError:
            continue
        if (first.st_size, first.st_mtime_ns) == (second.st_size, second.st_mtime_ns):
            return path
    return None


def read_bounded_text(
    path: Path, limit: int = DIAGNOSTIC_OUTPUT_LIMIT, *, tail: bool = True
) -> str:
    try:
        with path.open("rb") as stream:
            if tail:
                stream.seek(0, os.SEEK_END)
                size = stream.tell()
                stream.seek(max(0, size - limit))
            data = stream.read(limit)
    except OSError:
        return ""
    return data.decode("utf-8", errors="replace")


def collect_frontend_output(process_log: Path, frontend_log: Path, temporary_root: Path) -> str:
    process_text = read_bounded_text(process_log, DIAGNOSTIC_OUTPUT_LIMIT // 2)
    frontend_text = read_bounded_text(frontend_log, DIAGNOSTIC_OUTPUT_LIMIT // 2)
    sections = []
    if process_text:
        sections.append("stdout/stderr:\n" + process_text)
    if frontend_text:
        sections.append("RetroArch file log:\n" + frontend_text)
    return sanitize_diagnostic_text("\n".join(sections), temporary_root=temporary_root)


def crash_report_snapshot() -> dict[Path, tuple[int, int]]:
    if sys.platform != "darwin":
        return {}
    reports = Path.home() / "Library" / "Logs" / "DiagnosticReports"
    snapshot: dict[Path, tuple[int, int]] = {}
    try:
        for pattern in ("RetroArch*.crash", "RetroArch*.ips"):
            for path in reports.glob(pattern):
                if path.is_file():
                    stat = path.stat()
                    snapshot[path] = (stat.st_mtime_ns, stat.st_size)
    except OSError:
        return snapshot
    return snapshot


def find_recent_crash_reason(
    started_at: float, prior_reports: dict[Path, tuple[int, int]] | None = None
) -> str | None:
    if sys.platform != "darwin":
        return None
    reports = Path.home() / "Library" / "Logs" / "DiagnosticReports"
    candidates: list[tuple[float, Path]] = []
    for pattern in ("RetroArch*.crash", "RetroArch*.ips"):
        try:
            paths = reports.glob(pattern)
            for path in paths:
                try:
                    stat = path.stat()
                except OSError:
                    continue
                identity = (stat.st_mtime_ns, stat.st_size)
                if (path.is_file() and stat.st_mtime >= started_at - 1.0
                        and (prior_reports is None or prior_reports.get(path) != identity)):
                    candidates.append((stat.st_mtime, path))
        except OSError:
            continue
    for _, path in sorted(candidates, reverse=True)[:3]:
        report = read_bounded_text(path, DIAGNOSTIC_OUTPUT_LIMIT, tail=False)
        reason = extract_crash_reason(report)
        if reason:
            return reason
    return None


def wait_for_recent_crash_reason(
    started_at: float,
    prior_reports: dict[Path, tuple[int, int]] | None = None,
    timeout: float = CRASH_REPORT_WAIT_SECONDS,
) -> str | None:
    deadline = time.monotonic() + timeout
    while True:
        reason = find_recent_crash_reason(started_at, prior_reports)
        if reason:
            return reason
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return None
        time.sleep(min(0.1, remaining))


def decode_png(path: Path) -> tuple[int, int, int, bytes]:
    try:
        return _decode_png(path)
    except (struct.error, zlib.error, IndexError, ValueError, OSError) as error:
        raise SmokeBlocked("video", "frontend screenshot could not be decoded") from error


def recognize_title_capture(path: Path, execute=None) -> str:
    """Use macOS Vision but expose only finite title-recognition tokens."""
    execute = subprocess.run if execute is None else execute
    try:
        if not path.is_file() or not 0 < path.stat().st_size <= TITLE_CAPTURE_MAX_BYTES:
            return "unknown"
        image = decode_png(path)
        if image[:2] != (WIDTH, HEIGHT):
            return "unknown"
        if capture_is_black(image):
            return "fail"
        swift = Path(TITLE_OCR_EXECUTABLE)
        if not swift.is_file() or not os.access(swift, os.X_OK):
            return "unknown"
        environment = dict(TITLE_OCR_ENVIRONMENT)
        environment["GLUEYNEO_TITLE_CAPTURE"] = str(path)
        result = execute(
            [str(swift), "-e", TITLE_OCR_SCRIPT], capture_output=True, text=True,
            check=False, timeout=TITLE_OCR_TIMEOUT_SECONDS, env=environment,
        )
    except (OSError, subprocess.SubprocessError, UnicodeError, SmokeBlocked):
        return "unknown"
    stdout = getattr(result, "stdout", "")
    stderr = getattr(result, "stderr", "")
    if (result.returncode != 0 or not isinstance(stdout, str) or
            not isinstance(stderr, str) or len(stdout) > 128 or len(stderr) > 1024):
        return "unknown"
    token = stdout.strip()
    if token == "metal_slug_title":
        return "pass"
    if token == "known_wrong_title":
        return "fail"
    return "unknown"


def capture_is_black(image: tuple[int, int, int, bytes]) -> bool:
    """Classify only a fully black frame as a definite negative title result."""
    width, height, channels, pixels = image
    if (width <= 0 or height <= 0 or channels not in {3, 4} or
            len(pixels) != width * height * channels):
        return False
    return all(max(pixels[offset:offset + 3]) <= 8
               for offset in range(0, len(pixels), channels))


def title_recognition_outcome(results: list[str]) -> str:
    """Aggregate bounded captures without letting uncertain OCR claim a title."""
    if any(result not in {"pass", "fail", "unknown"} for result in results):
        return "unknown"
    if "pass" in results:
        return "pass"
    if results and all(result == "fail" for result in results):
        return "fail"
    return "unknown"


def mvs_frontend_log_outcome(log_text: object) -> str:
    """Require a load marker and reject any bounded generic runtime failure."""
    if not isinstance(log_text, str):
        return "unknown"
    lowered = log_text.lower()
    if any(marker.lower() in lowered for marker in MVS_FRONTEND_FAILURE_MARKERS):
        return "fail"
    if MVS_FRONTEND_LOAD_MARKER.lower() in lowered:
        return "pass"
    return "unknown"


MVS_OBSERVATION_PREFIX = "glueyneo: mvs "
MVS_OBSERVATION_LIMIT = 1024
MVS_OBSERVATION_LOG_LIMIT = 128 * 1024
MVS_FRONTEND_LOG_LIMIT = 16 * 1024 * 1024
FRONTEND_STDOUT_REPLY_LIMIT = 64 * 1024
FRONTEND_STDOUT_MAX_LINE_BYTES = 4096
FRONTEND_STDOUT_REPLY_IDLE_SECONDS = 0.025
MVS_INPUT_SUPPORTED_MASK = 0x000FFFFF
MVS_MASK_KEY_CODES = {1: 18, 2: 19, 4: 126, 8: 125,
                      16: 123, 32: 124, 64: 6, 128: 7, 256: 0, 512: 1,
                      1024: 20, 2048: 21, 4096: 34, 8192: 40,
                      16384: 38, 32768: 37, 65536: 11, 131072: 45,
                      262144: 46, 524288: 31}


class BoundedFrontendLog:
    """Drain owned stderr continuously, retaining at most one finite prefix.

    stdout is mirrored RetroArch noise and goes to DEVNULL. Overflow is latched
    independently of protocol parsing and remains a failure after child exit.
    The reader is nonblocking so even an inherited writer cannot strand cleanup.
    """
    def __init__(self, stream, *, limit: int | None = None):
        self.stream = stream
        self.limit = MVS_FRONTEND_LOG_LIMIT if limit is None else limit
        self.reader, self.writer = os.pipe()
        os.set_blocking(self.reader, False)
        self.stop = threading.Event()
        self.exceeded = threading.Event()
        self.failed = threading.Event()
        self.thread = threading.Thread(target=self._pump, name="frontend-stderr-pump")

    def __enter__(self):
        self.thread.start()
        return self

    def close_writer(self):
        if self.writer is not None:
            os.close(self.writer)
            self.writer = None

    def _pump(self):
        retained = 0
        try:
            while not self.stop.is_set():
                try:
                    chunk = os.read(self.reader, 64 * 1024)
                except BlockingIOError:
                    self.stop.wait(0.005)
                    continue
                if not chunk:
                    break
                keep = min(len(chunk), self.limit - retained)
                if keep:
                    self.stream.write(chunk[:keep])
                    self.stream.flush()  # live authoritative observation reader
                    retained += keep
                if keep < len(chunk):
                    self.exceeded.set()
        except (OSError, ValueError):
            self.failed.set()
        finally:
            os.close(self.reader)

    def finish(self):
        self.close_writer()
        # The caller first sweeps the owned group. A writer that nevertheless
        # remains open is an explicit failure, never an unbounded thread join.
        self.thread.join(1.0)
        if self.thread.is_alive():
            self.failed.set()
            self.stop.set()
            self.thread.join()

    def check(self):
        if self.exceeded.is_set():
            raise SmokeBlocked("observations", "frontend log output budget exhausted")
        if self.failed.is_set():
            raise SmokeBlocked("observations", "frontend log pump failed or did not close")

    def __exit__(self, *_exc):
        self.finish()


def _is_frontend_stdin_reply_line(line: bytes) -> bool:
    """Recognize only the pinned command responses needed by supervisors."""
    if (not isinstance(line, bytes) or
            len(line) > FRONTEND_STDOUT_MAX_LINE_BYTES):
        return False
    if line == EXPECTED_VERSION.encode("ascii") or \
            line == b'GET_STATUS CONTENTLESS' or \
            line == b'[Command] Command "0" failed.':
        return True
    if re.fullmatch(
            rb"GET_STATUS (?:PAUSED|PLAYING) [^\r\n]+,crc32=[0-9a-f]+", line):
        return True
    return re.fullmatch(rb"PLAY_REPLAY_SLOT [0-9]+", line) is not None


class BoundedFrontendStdout:
    """Drain mirrored stdout but retain only bounded stdin command replies."""

    def __init__(self, stream, *, output_limit: int | None = None,
                 reply_limit: int = FRONTEND_STDOUT_REPLY_LIMIT):
        if (output_limit is not None and
                (type(output_limit) is not int or output_limit <= 0)):
            raise ValueError("invalid frontend stdout output limit")
        if type(reply_limit) is not int or reply_limit <= 0:
            raise ValueError("invalid frontend stdout reply limit")
        self.stream = stream
        self.output_limit = (MVS_FRONTEND_LOG_LIMIT if output_limit is None
                             else output_limit)
        self.reply_limit = reply_limit
        self.reader, self.writer = os.pipe()
        os.set_blocking(self.reader, False)
        self.stop = threading.Event()
        self.output_exceeded = threading.Event()
        self.reply_exceeded = threading.Event()
        self.failed = threading.Event()
        self.total_bytes = 0
        self.retained_bytes = 0
        self.pending = bytearray()
        self.discarding_line = False
        self.candidate: bytes | None = None
        self.candidate_since = 0.0
        self.started = False
        self.finished = False
        self.thread = threading.Thread(
            target=self._pump, name="frontend-stdout-pump")

    def __enter__(self):
        if self.started:
            raise RuntimeError("frontend stdout pump already started")
        self.started = True
        self.thread.start()
        return self

    def close_writer(self):
        if self.writer is not None:
            os.close(self.writer)
            self.writer = None

    def _retain_line(self, line: bytes) -> None:
        line = line.rstrip(b"\r")
        if _is_frontend_stdin_reply_line(line):
            self._write_reply(line)
            return
        for token in (EXPECTED_VERSION.encode("ascii"),
                      b"GET_STATUS CONTENTLESS", b"PLAY_REPLAY_SLOT 0"):
            if line.startswith(token) and len(line) > len(token):
                following = line[len(token):len(token) + 1]
                if token == b"PLAY_REPLAY_SLOT 0" and following.isdigit():
                    continue
                if following in (b"\r", b"\n", b"["):
                    self._write_reply(token)
                    return
        status = re.match(
            rb"GET_STATUS (?:PAUSED|PLAYING) [^\r\n]+,crc32=[0-9a-f]{8}", line)
        if status is not None and line[status.end():status.end() + 1] in (
                b"\r", b"\n", b"["):
            self._write_reply(status.group(0))

    def _write_reply(self, line: bytes) -> None:
        record = line + b"\n"
        if self.retained_bytes + len(record) > self.reply_limit:
            self.reply_exceeded.set()
            return
        try:
            written = self.stream.write(record)
            if written != len(record):
                self.failed.set()
                return
            self.stream.flush()
            self.retained_bytes += written
        except (OSError, ValueError, AttributeError):
            self.failed.set()

    def _consume(self, chunk: bytes) -> None:
        data = bytes(self.pending) + chunk
        self.pending.clear()
        lines = data.split(b"\n")
        trailing = lines.pop()
        for line in lines:
            if self.discarding_line:
                self.discarding_line = False
            else:
                self._retain_line(line)
        if len(trailing) > FRONTEND_STDOUT_MAX_LINE_BYTES:
            self.discarding_line = True
        elif self.discarding_line:
            self.discarding_line = True
        else:
            self.pending.extend(trailing)
            self._capture_unterminated_reply()

    def _capture_unterminated_reply(self, *, eof: bool = False) -> None:
        """Capture a flushed stdin reply even when RetroArch omits a newline."""
        data = bytes(self.pending)
        candidates = (EXPECTED_VERSION.encode("ascii"),
                      b"GET_STATUS CONTENTLESS", b"PLAY_REPLAY_SLOT 0")
        candidate = next((token for token in candidates if data == token), None)
        boundary = False
        if candidate is None:
            for token in candidates:
                if data.startswith(token) and len(data) > len(token):
                    following = data[len(token):len(token) + 1]
                    if token == b"PLAY_REPLAY_SLOT 0" and following.isdigit():
                        continue
                    if following in (b"\r", b"\n", b"["):
                        candidate, boundary = token, True
                        break
        if candidate is None:
            status = re.match(
                rb"GET_STATUS (?:PAUSED|PLAYING) [^\r\n]+,crc32=[0-9a-f]{8}",
                data)
            if status is not None:
                candidate = status.group(0)
                following = data[status.end():status.end() + 1]
                boundary = bool(following and following in (b"\r", b"\n", b"["))
        if candidate is None:
            self.candidate = None
            self.candidate_since = 0.0
            return
        now = time.monotonic()
        if boundary or eof or (self.candidate == candidate and
                               now - self.candidate_since >=
                               FRONTEND_STDOUT_REPLY_IDLE_SECONDS):
            self._write_reply(candidate)
            del self.pending[:len(candidate)]
            self.candidate = None
            self.candidate_since = 0.0
            return
        if self.candidate != candidate:
            self.candidate = candidate
            self.candidate_since = now

    def _pump(self):
        try:
            while not self.stop.is_set():
                try:
                    chunk = os.read(self.reader, 64 * 1024)
                except BlockingIOError:
                    if self.pending and not self.discarding_line:
                        self._capture_unterminated_reply()
                    self.stop.wait(0.005)
                    continue
                if not chunk:
                    break
                self.total_bytes += len(chunk)
                if self.total_bytes > self.output_limit:
                    self.output_exceeded.set()
                elif not self.output_exceeded.is_set():
                    self._consume(chunk)
            if self.pending and not self.discarding_line and not self.output_exceeded.is_set():
                self._capture_unterminated_reply(eof=True)
                if self.pending:
                    self._retain_line(bytes(self.pending))
        except (OSError, ValueError):
            self.failed.set()
        finally:
            try:
                os.close(self.reader)
            except OSError:
                pass

    def finish(self):
        if self.finished:
            return
        self.finished = True
        self.close_writer()
        if self.started:
            self.thread.join(1.0)
            if self.thread.is_alive():
                self.failed.set()
                self.stop.set()
                self.thread.join(1.0)
                if self.thread.is_alive():
                    self.failed.set()

    def check(self):
        if self.output_exceeded.is_set():
            raise SmokeBlocked("observations", "frontend stdout output budget exhausted")
        if self.reply_exceeded.is_set():
            raise SmokeBlocked("observations", "frontend stdout reply budget exhausted")
        if self.failed.is_set():
            raise SmokeBlocked("observations", "frontend stdout protocol pump failed")

    def __exit__(self, *_exc):
        self.finish()


def parse_mvs_input_observations(log_text: str, *, invocation_id: str,
                                 expected_invocation_id: str | None = None,
                                 complete: bool = True) -> list[dict[str, object]]:
    """Parse one owned invocation's bounded protocol; return private records.

    Host identity is bound by the fresh log owner, never by guest-provided text.
    Partial trailing lines are allowed only while collecting an append-only log.
    """
    if (not isinstance(log_text, str) or not isinstance(invocation_id, str)
            or not invocation_id or len(invocation_id) > 128
            or (expected_invocation_id is not None and invocation_id != expected_invocation_id)
            or type(complete) is not bool):
        raise SmokeBlocked("observations", "invalid observation invocation")
    if mvs_frontend_log_outcome(log_text) == "fail":
        raise SmokeBlocked("observations", "MVS runtime failed during observations")
    lines = log_text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        if complete and MVS_OBSERVATION_PREFIX in lines[-1]:
            raise SmokeBlocked("observations", "truncated observation record")
        lines.pop()
    records: list[dict[str, object]] = []
    observation_bytes = 0
    sample = video = cycles = mask = last_video_sample = 0
    sampled = False
    events: set[str] = set()
    for line in lines:
        if MVS_OBSERVATION_PREFIX not in line:
            continue
        payload = line[line.index(MVS_OBSERVATION_PREFIX):]
        observation_bytes += len(payload.encode("utf-8"))
        if observation_bytes > MVS_OBSERVATION_LOG_LIMIT or len(records) >= MVS_OBSERVATION_LIMIT:
            raise SmokeBlocked("observations", "observation collection budget exhausted")
        match = re.fullmatch(r"glueyneo: mvs ([BSVRPX]) (0|[1-9][0-9]{0,19}) (0|[1-9][0-9]{0,6}) (0|[1-9][0-9]{0,19}) (0|[1-9][0-9]{0,19})\n", payload)
        if match is None:
            raise SmokeBlocked("observations", "malformed observation record")
        kind = match[1]
        current_sample, current_mask, current_video, current_cycles = map(int, match.groups()[1:])
        if (max(current_sample, current_video, current_cycles) > (1 << 64) - 1 or
                current_mask > MVS_INPUT_SUPPORTED_MASK):
            raise SmokeBlocked("observations", "observation integer exceeds limit")
        if not records:
            if kind != "B" or any((current_sample, current_mask, current_video, current_cycles)):
                raise SmokeBlocked("observations", "missing initial observation begin")
        elif kind == "B":
            raise SmokeBlocked("observations", "duplicate or reset observation begin")
        elif kind == "X":
            raise SmokeBlocked("observations", "observation emission budget exhausted")
        else:
            if current_sample < sample or current_video < video or current_cycles < cycles:
                raise SmokeBlocked("observations", "reordered observation progress")
            if kind == "S":
                if current_sample <= sample:
                    raise SmokeBlocked("observations", "reordered sampled input")
                if sampled and current_mask == mask:
                    raise SmokeBlocked("observations", "duplicate sampled input")
                sampled = True
            elif (not sampled or current_mask != mask):
                raise SmokeBlocked("observations", "video missing its sampled input")
            if kind == "V":
                if current_sample <= last_video_sample or current_video <= video or current_cycles <= cycles:
                    raise SmokeBlocked("observations", "duplicate successful video")
                last_video_sample = current_sample
            elif kind in ("R", "P"):
                if (kind in events or current_video == 0 or current_video != video
                        or current_cycles != cycles or current_sample != sample
                        or sample != last_video_sample):
                    raise SmokeBlocked("observations", "invalid readiness observation")
                events.add(kind)
        sample, mask, video, cycles = current_sample, current_mask, current_video, current_cycles
        records.append(dict(event_kind=kind, sample_sequence=sample, sampled_mask=mask,
                            successful_video_sequence=video, executed_cycles=cycles,
                            invocation_id=invocation_id))
    if complete and not records:
        raise SmokeBlocked("observations", "missing initial observation begin")
    return records


def _validated_observation_records(records: object, invocation_id: str) -> list[dict[str, object]]:
    if not isinstance(records, list) or not records or len(records) > MVS_OBSERVATION_LIMIT:
        raise SmokeBlocked("observations", "missing observation chain")
    lines = []
    keys = ("sample_sequence", "sampled_mask", "successful_video_sequence", "executed_cycles")
    for record in records:
        if (not isinstance(record, dict) or record.get("invocation_id") != invocation_id
                or any(type(record.get(key)) is not int for key in keys)
                or record.get("event_kind") not in ("B", "S", "V", "R", "P", "X")):
            raise SmokeBlocked("observations", "invalid or stale observation chain")
        lines.append("glueyneo: mvs " + record["event_kind"] + " " +
                     " ".join(str(record[key]) for key in keys) + "\n")
    return parse_mvs_input_observations("".join(lines), invocation_id=invocation_id)


def bind_active_scene_capture(before: list[dict[str, object]], after: list[dict[str, object]], *,
                              invocation_id: str, expected_mask: int,
                              capture_sha256: str) -> dict[str, object]:
    """Bind a fresh stable software capture to a conservative callback interval.

    ``before`` is fully drained immediately before F8, ``after`` after the fresh
    PNG completed. The caller owns freshness/geometry checks. No exact frame is
    claimed: the screenshot may land anywhere between the two video records. The upper
    endpoint is the latest fully drained callback after PNG completion.
    """
    if (type(expected_mask) is not int or
            not 0 <= expected_mask <= MVS_INPUT_SUPPORTED_MASK or
            not isinstance(capture_sha256, str) or
            re.fullmatch(r"[0-9a-f]{64}", capture_sha256) is None):
        raise SmokeBlocked("observations", "invalid capture identity or mask")
    before = _validated_observation_records(before, invocation_id)
    after = _validated_observation_records(after, invocation_id)
    if after[:len(before)] != before:
        raise SmokeBlocked("observations", "capture observation chain was replaced")
    videos = [record for record in before if record["event_kind"] == "V"]
    later = [record for record in after[len(before):] if record["event_kind"] == "V"]
    if not videos or not later:
        raise SmokeBlocked("observations", "capture lacks progressing successful video")
    lower, upper = videos[-1], later[-1]
    # The latest video callback can lag a newer input sample. Keep the two
    # sequence domains separate: the sample interval starts at the last row
    # drained immediately before F8, while the video interval remains bounded
    # by the surrounding successful callbacks.
    relevant = after[len(before) - 1:]
    if any(record["sampled_mask"] != expected_mask for record in relevant):
        raise SmokeBlocked("observations", "capture interval has wrong or released input")
    return dict(invocation_id=invocation_id, capture_sha256=capture_sha256,
                sampled_mask=expected_mask,
                sample_sequence_interval=[before[-1]["sample_sequence"],
                                          upper["sample_sequence"]],
                successful_video_interval=[lower["successful_video_sequence"], upper["successful_video_sequence"]],
                exact_frame="unknown")


class MVSObservationCollector:
    """Drain one fresh owned log, bounded independently of unrelated log noise.

    Construct before launching with a missing or empty log. Call drain() before
    F8 and after its fresh PNG is complete; preserve records in private evidence.
    """
    def __init__(self, process, log: Path, invocation_id: str):
        if log.exists() and log.stat().st_size != 0:
            raise SmokeBlocked("observations", "observation log is not fresh")
        if not isinstance(invocation_id, str) or not invocation_id or len(invocation_id) > 128:
            raise SmokeBlocked("observations", "invalid observation invocation")
        self.process, self.log, self.invocation_id = process, log, invocation_id
        self.log_guard = None
        self.offset = 0
        self.identity = None
        self.pending = b""
        self.protocol = ""
        self.protocol_bytes = 0
        self.records: list[dict[str, object]] = []
        self.expected_mask: int | None = None
        self.expected_schedule: dict[int, int] | None = None
        self.expected_schedule_exact_changes = False
        self.expected_schedule_initial_mask = 0
        self.expected_schedule_seen: set[int] = set()
        self.previous_mask: int | None = None
        self.transition_seen = False

    def expect_mask(self, mask: int) -> None:
        """Allow one intentional old-to-new transition, rejecting other samples.

        Drain the old segment before calling, then post the requested key changes.
        Initial neutral expectation may be set before the process is launched.
        """
        if type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK:
            raise SmokeBlocked("observations", "invalid expected input mask")
        self.expected_schedule = None
        self.expected_schedule_exact_changes = False
        self.expected_schedule_initial_mask = 0
        self.expected_schedule_seen.clear()
        self.previous_mask = self.expected_mask
        self.expected_mask = mask
        self.transition_seen = self.previous_mask == mask

    def expect_mask_schedule(self, schedule: dict[int, int], *,
                             exact_changes: bool = False,
                             initial_mask: int = 0) -> None:
        """Validate startup replay samples against their exact guest rows."""
        if (type(exact_changes) is not bool or type(initial_mask) is not int or
                not 0 <= initial_mask <= MVS_INPUT_SUPPORTED_MASK or
                not isinstance(schedule, dict) or not schedule or
                len(schedule) > MVS_OBSERVATION_LIMIT or
                any(type(sequence) is not int or sequence < 1 or
                    type(mask) is not int or
                    not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK
                    for sequence, mask in schedule.items())):
            raise SmokeBlocked("observations", "invalid expected input schedule")
        self.expected_schedule = dict(schedule)
        self.expected_schedule_exact_changes = exact_changes
        self.expected_schedule_initial_mask = initial_mask
        self.expected_schedule_seen.clear()
        self.previous_mask = None
        self.expected_mask = initial_mask
        self.transition_seen = True

    def complete_mask_schedule(self, through_sequence: int) -> None:
        """Require every exact transition in a bounded replay horizon to be observed."""
        if (self.expected_schedule is None or
                not self.expected_schedule_exact_changes or
                type(through_sequence) is not int or through_sequence < 1):
            raise SmokeBlocked("observations", "invalid expected input schedule completion")
        missing = [sequence for sequence in self.expected_schedule
                   if sequence <= through_sequence and
                   sequence not in self.expected_schedule_seen]
        if missing:
            raise SmokeBlocked("observations", "missing expected sampled input transition")

    def drain(self) -> list[dict[str, object]]:
        """Drain all current backlog before readiness; later failures win."""
        if self.log_guard is not None:
            self.log_guard.check()
        stdout_guard = getattr(self, "stdout_guard", None)
        if stdout_guard is not None:
            stdout_guard.check()
        if frontend_exited(self.process):
            raise SmokeBlocked("observations", "frontend exited before capture evidence")
        try:
            with self.log.open("rb") as stream:
                stat = os.fstat(stream.fileno())
                identity = (stat.st_dev, stat.st_ino)
                if self.identity is not None and self.identity != identity or stat.st_size < self.offset:
                    raise SmokeBlocked("observations", "observation log replaced or truncated")
                self.identity = identity
                stream.seek(self.offset)
                while True:
                    chunk = stream.read(64 * 1024)
                    self.offset += len(chunk)
                    if self.offset > MVS_FRONTEND_LOG_LIMIT:
                        raise SmokeBlocked("observations", "frontend log scan budget exhausted")
                    data = self.pending + chunk
                    # Keep incomplete log lines bounded, including unrelated noise.
                    lines = data.split(b"\n")
                    self.pending = lines.pop()
                    if len(self.pending) > DIAGNOSTIC_OUTPUT_LIMIT:
                        raise SmokeBlocked("observations", "observation line budget exhausted")
                    for line in lines:
                        text = line.decode("utf-8", errors="replace") + "\n"
                        if mvs_frontend_log_outcome(text) == "fail":
                            raise SmokeBlocked("observations", "MVS runtime failed during observations")
                        if MVS_OBSERVATION_PREFIX in text:
                            payload = text[text.index(MVS_OBSERVATION_PREFIX):]
                            self.protocol_bytes += len(payload.encode("utf-8"))
                            if self.protocol_bytes > MVS_OBSERVATION_LOG_LIMIT:
                                raise SmokeBlocked("observations", "observation collection budget exhausted")
                            self.protocol += payload
                    if len(chunk) < 64 * 1024:
                        break
        except FileNotFoundError:
            if self.offset:
                raise SmokeBlocked("observations", "observation log disappeared")
        if self.pending and (MVS_OBSERVATION_PREFIX.encode() in self.pending or any(marker.encode() in self.pending for marker in MVS_FRONTEND_FAILURE_MARKERS)):
            raise SmokeBlocked("observations", "truncated observation or failure record")
        previous_count = len(self.records)
        self.records = parse_mvs_input_observations(self.protocol, invocation_id=self.invocation_id, complete=False)
        if self.expected_mask is not None:
            for record in self.records[previous_count:]:
                if record["event_kind"] == "B":
                    continue
                mask = record["sampled_mask"]
                if self.expected_schedule is not None:
                    sequence = record.get("sample_sequence")
                    if type(sequence) is not int or sequence < 1:
                        raise SmokeBlocked("observations", "invalid scheduled input sequence")
                    if self.expected_schedule_exact_changes:
                        missed = [expected_sequence for expected_sequence in self.expected_schedule
                                  if expected_sequence < sequence and
                                  expected_sequence not in self.expected_schedule_seen]
                        if missed:
                            raise SmokeBlocked(
                                "observations", "missing expected sampled input transition")
                        if record["event_kind"] == "S":
                            if sequence not in self.expected_schedule:
                                raise SmokeBlocked(
                                    "observations", "unexpected sampled input mask transition")
                            if mask != self.expected_schedule[sequence]:
                                raise SmokeBlocked("observations", "unexpected sampled input mask")
                            self.expected_schedule_seen.add(sequence)
                        expected_changes = [expected_sequence for expected_sequence in
                                            self.expected_schedule if expected_sequence <= sequence]
                        expected_mask = (self.expected_schedule[max(expected_changes)]
                                         if expected_changes else
                                         self.expected_schedule_initial_mask)
                    else:
                        expected_mask = self.expected_schedule.get(sequence, 0)
                    if mask != expected_mask:
                        raise SmokeBlocked("observations", "unexpected sampled input mask")
                    self.previous_mask = self.expected_mask
                    self.expected_mask = expected_mask
                    self.transition_seen = True
                elif mask == self.expected_mask:
                    self.transition_seen = True
                elif self.transition_seen or mask != self.previous_mask:
                    raise SmokeBlocked("observations", "unexpected sampled input mask")
        if frontend_exited(self.process):
            raise SmokeBlocked("observations", "frontend exited before capture evidence")
        return [dict(record) for record in self.records]

    def wait_for_video(self, target: int, expected_mask: int, timeout: float, *,
                       accept_historical_match: bool = False) -> list[dict[str, object]]:
        if (type(target) is not int or target < 1 or type(expected_mask) is not int or
                not 0 <= expected_mask <= MVS_INPUT_SUPPORTED_MASK or
                not 0 <= timeout <= 120):
            raise SmokeBlocked("observations", "invalid observation wait bound")
        if type(accept_historical_match) is not bool:
            raise SmokeBlocked("observations", "invalid historical observation policy")
        deadline = time.monotonic() + timeout
        while True:
            records = self.drain()
            videos = [record for record in records if record["event_kind"] == "V"]
            if accept_historical_match:
                matched = any(record["successful_video_sequence"] >= target and
                              record["sampled_mask"] == expected_mask for record in videos)
            else:
                matched = (bool(videos) and videos[-1]["successful_video_sequence"] >= target and
                           videos[-1]["sampled_mask"] == expected_mask and
                           records[-1]["sampled_mask"] == expected_mask)
            if matched:
                return records
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise SmokeBlocked("observations", "sampled video observation timed out")
            time.sleep(min(0.005, remaining))


def wait_for_mvs_video_checkpoint(process, log: Path, timeout: float) -> None:
    """Wait for successful guest frames, never mistake boot blanking for title."""
    deadline = time.monotonic() + timeout
    offset = 0
    overlap = b""
    checkpoint_seen = False
    # Keep markers spanning reads, without retaining an unbounded log or line.
    marker_bytes = max(len(marker.encode("utf-8")) for marker in (
        MVS_VIDEO_CHECKPOINT_MARKER, *MVS_FRONTEND_FAILURE_MARKERS))
    chunk_size = 64 * 1024
    while True:
        if frontend_exited(process):
            raise SmokeBlocked("video", "frontend exited before video checkpoint")
        try:
            # The invocation owns a fresh append-only log. Advance through it;
            # rereading a fixed prefix would hide later readiness/fault markers.
            with log.open("rb") as stream:
                stream.seek(offset)
                chunk = stream.read(chunk_size)
        except FileNotFoundError:
            chunk = b""
        offset += len(chunk)
        observed = overlap + chunk
        text = observed.decode("utf-8", errors="replace")
        overlap = observed[-(marker_bytes - 1):]
        if mvs_frontend_log_outcome(text) == "fail":
            raise SmokeBlocked("video", "MVS runtime failed before video checkpoint")
        checkpoint_seen = checkpoint_seen or MVS_VIDEO_CHECKPOINT_MARKER in text
        # Drain the current backlog before accepting readiness, so a fault in
        # the next chunk still takes precedence over an earlier checkpoint.
        if checkpoint_seen and len(chunk) < chunk_size:
            return
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise SmokeBlocked("video", "MVS video checkpoint timed out")
        if len(chunk) < chunk_size:
            time.sleep(min(0.05, remaining))


def retain_frontend_logs(log: Path, process_log: Path, process_log_stream,
                         capture_dir: Path) -> tuple[str, list[str], list[str]]:
    """Retain bounded prefixes; any truncated log is an explicit failure.

    This also serves the ordinary smoke lane, whose existing files may already
    exceed the limit on early exit. Never read or copy such files wholesale.
    """
    paths: list[str] = []
    digests: list[str] = []
    outcome = "unknown"
    oversized = False
    marker_bytes = max(len(marker.encode()) for marker in
                       (MVS_FRONTEND_LOAD_MARKER, *MVS_FRONTEND_FAILURE_MARKERS))
    try:
        process_log_stream.flush()
        for source, destination in (
                (log, capture_dir / "retroarch-private.log"),
                (process_log, capture_dir / "frontend-process-private.log")):
            if destination.exists() or destination.is_symlink() or not source.is_file():
                return "fail" if oversized else "unknown", paths, digests
            retained = 0
            overlap = b""
            with source.open("rb") as reader, destination.open("xb") as writer:
                while True:
                    chunk = reader.read(min(64 * 1024, MVS_FRONTEND_LOG_LIMIT - retained + 1))
                    if not chunk:
                        break
                    keep = min(len(chunk), MVS_FRONTEND_LOG_LIMIT - retained)
                    writer.write(chunk[:keep])
                    retained += keep
                    if source == log:
                        observed = overlap + chunk[:keep]
                        status = mvs_frontend_log_outcome(observed.decode("utf-8", errors="replace"))
                        if status == "fail" or outcome == "unknown":
                            outcome = status
                        overlap = observed[-(marker_bytes - 1):]
                    if keep < len(chunk):
                        oversized = True
                        break
            paths.append(destination.as_posix())
            digests.append(sha256(destination))
        return "fail" if oversized else outcome, paths, digests
    except (OSError, UnicodeError):
        return "fail" if oversized else "unknown", paths, digests


def frontend_acceptance_outcome(*, exited_cleanly: bool,
                                capture_geometry_ok: bool,
                                log_outcome: str) -> str:
    if log_outcome == "fail" or not exited_cleanly or not capture_geometry_ok:
        return "fail"
    if log_outcome == "pass":
        return "pass"
    return "unknown"


def _decode_png(path: Path) -> tuple[int, int, int, bytes]:
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise SmokeBlocked("video", "RetroArch screenshot is not a PNG")
    offset = 8
    width = height = bit_depth = color_type = interlace = None
    compressed = bytearray()
    while offset < len(data):
        length = struct.unpack_from(">I", data, offset)[0]
        kind = data[offset + 4 : offset + 8]
        if length > len(data) - offset - 12:
            raise SmokeBlocked("video", "PNG chunk is truncated")
        chunk = data[offset + 8 : offset + 8 + length]
        offset += length + 12
        if kind == b"IHDR":
            if length != 13:
                raise SmokeBlocked("video", "PNG header is malformed")
            width, height, bit_depth, color_type, compression, filtering, interlace = (
                struct.unpack(">IIBBBBB", chunk)
            )
            if compression != 0 or filtering != 0:
                raise SmokeBlocked("video", "PNG uses unsupported compression metadata")
        elif kind == b"IDAT":
            compressed.extend(chunk)
        elif kind == b"IEND":
            break
    if width is None or height is None or bit_depth != 8 or interlace != 0:
        raise SmokeBlocked("video", "PNG format is outside the bounded decoder")
    if not (0 < width <= MAX_CAPTURE_DIMENSION and 0 < height <= MAX_CAPTURE_DIMENSION):
        raise SmokeBlocked("video", "PNG dimensions are outside the bounded decoder")
    channels = {2: 3, 6: 4}.get(color_type)
    if channels is None:
        raise SmokeBlocked("video", "PNG is not RGB or RGBA")
    bpp = channels
    stride = width * bpp
    expected = height * (stride + 1)
    inflater = zlib.decompressobj()
    raw = inflater.decompress(bytes(compressed), expected + 1)  # bounded: never inflate past expected
    if (len(raw) != expected or inflater.unconsumed_tail
            or not inflater.eof or inflater.unused_data):
        raise SmokeBlocked("video", "PNG has an unexpected decoded byte count")
    pixels = bytearray(height * stride)
    source = 0
    for y in range(height):
        filter_type = raw[source]
        source += 1
        row_start = y * stride
        for x in range(stride):
            value = raw[source + x]
            left = pixels[row_start + x - bpp] if x >= bpp else 0
            above = pixels[row_start - stride + x] if y else 0
            upper_left = pixels[row_start - stride + x - bpp] if y and x >= bpp else 0
            if filter_type == 1:
                value += left
            elif filter_type == 2:
                value += above
            elif filter_type == 3:
                value += (left + above) // 2
            elif filter_type == 4:
                estimate = left + above - upper_left
                distances = (abs(estimate - left), abs(estimate - above), abs(estimate - upper_left))
                predictor = left if distances[0] <= min(distances[1:]) else (
                    above if distances[1] <= distances[2] else upper_left
                )
                value += predictor
            elif filter_type != 0:
                raise SmokeBlocked("video", "PNG uses an unknown row filter")
            pixels[row_start + x] = value & 0xFF
        source += stride
    return width, height, channels, bytes(pixels)


def rgb_at(image: tuple[int, int, int, bytes], x: int, y: int) -> tuple[int, int, int]:
    width, height, channels, pixels = image
    if x < 0 or y < 0 or x >= width or y >= height:
        return (-1, -1, -1)
    offset = (y * width + x) * channels
    return tuple(pixels[offset : offset + 3])  # type: ignore[return-value]


def find_marker(image: tuple[int, int, int, bytes]) -> tuple[int, int, int]:
    """Find the solid 8x8 white fixture tile over its black backdrop."""
    width, height, _, pixels = image
    candidates: list[tuple[int, int, int]] = []
    for scale in range(1, 9):
        side = scale * 8
        for y in range(1, height - side):
            for x in range(1, width - side):
                if rgb_at(image, x, y) != (255, 255, 255):
                    continue
                if rgb_at(image, x - 1, y + side // 2) != (0, 0, 0):
                    continue
                if rgb_at(image, x + side, y + side // 2) != (0, 0, 0):
                    continue
                if rgb_at(image, x + side // 2, y - 1) != (0, 0, 0):
                    continue
                if rgb_at(image, x + side // 2, y + side) != (0, 0, 0):
                    continue
                if any(
                    rgb_at(image, x + dx, y + dy) != (255, 255, 255)
                    for dy in range(side)
                    for dx in range(side)
                ):
                    continue
                candidates.append((x, y, scale))
    if not candidates:
        raise SmokeBlocked("video", "visible 8x8 guest marker on black backdrop was not found")
    if len(candidates) != 1:
        raise SmokeBlocked("video", "semantic marker inspection was ambiguous")
    return candidates[0]


def request_screenshot(process: subprocess.Popen[bytes], directory: Path,
                       prior: dict[Path, int], timeout: float) -> Path:
    if frontend_exited(process):
        raise SmokeBlocked("first-screenshot", f"RetroArch exited before screenshot (status {frontend_returncode(process)})")
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        # A hotkey sent before the window and frame loop are ready is dropped,
        # so repeat the request at a bounded interval until a capture appears.
        if frontend_exited(process):
            raise SmokeBlocked("first-screenshot", f"RetroArch exited before screenshot (status {frontend_returncode(process)})")
        inject_key(SCREENSHOT_KEY_CODE)
        retry_at = min(deadline, time.monotonic() + SCREENSHOT_RETRY_SECONDS)
        while time.monotonic() < retry_at:
            fresh = select_fresh_screenshot(directory, prior)
            if fresh is not None:
                return fresh
            time.sleep(0.1)
    raise SmokeBlocked("video", "RetroArch did not create a software-video screenshot")


def _keyboard_services():
    import ctypes
    services = ctypes.CDLL(APPLICATION_SERVICES)
    services.CGPreflightPostEventAccess.restype = ctypes.c_bool
    services.CGEventCreateKeyboardEvent.restype = ctypes.c_void_p
    services.CGEventCreateKeyboardEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint16, ctypes.c_bool]
    services.CGEventPost.restype = None
    services.CGEventPost.argtypes = [ctypes.c_uint32, ctypes.c_void_p]
    services.CFRelease.restype = None
    services.CFRelease.argtypes = [ctypes.c_void_p]
    if not services.CGPreflightPostEventAccess():
        raise OSError("macOS denied keyboard event posting")
    return services


def _mouse_services():
    services = ctypes.CDLL(APPLICATION_SERVICES)
    services.CGPreflightPostEventAccess.restype = ctypes.c_bool
    services.CGEventCreateMouseEvent.restype = ctypes.c_void_p
    services.CGEventCreateMouseEvent.argtypes = [
        ctypes.c_void_p, ctypes.c_uint32, _CGPoint, ctypes.c_uint32,
    ]
    services.CGEventGetLocation.restype = _CGPoint
    services.CGEventGetLocation.argtypes = [ctypes.c_void_p]
    services.CGEventPost.argtypes = [ctypes.c_uint32, ctypes.c_void_p]
    services.CGEventPost.restype = None
    services.CFRelease.argtypes = [ctypes.c_void_p]
    services.CFRelease.restype = None
    if not services.CGPreflightPostEventAccess():
        raise OSError("macOS denied mouse event posting")
    return services


def current_global_mouse_location() -> dict[str, object]:
    """Read AppKit's current pointer position and convert it to Quartz space."""
    script = (
        'ObjC.import("AppKit"); ObjC.import("CoreGraphics"); '
        'var p=$.NSEvent.mouseLocation; var b=$.CGDisplayBounds($.CGMainDisplayID()); '
        'console.log("GLUEYNEO_MOUSE_LOCATION="+p.x+","+p.y+","+b.size.height);'
    )
    try:
        result = subprocess.run(
            ["/usr/bin/osascript", "-l", "JavaScript", "-e", script],
            check=False, capture_output=True, text=True,
            timeout=POINTER_READBACK_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return {"status": "timed-out"}
    except OSError as error:
        return {"status": "unavailable", "error_type": type(error).__name__}
    # JXA's `console.log` is emitted on stderr by osascript. The probe emits a
    # single line, so accept that channel when stdout is empty while still
    # rejecting any extra diagnostics or malformed response.
    output = result.stdout.strip() if result.stdout.strip() else result.stderr.strip()
    match = re.fullmatch(
        r"GLUEYNEO_MOUSE_LOCATION=(-?\d+(?:\.\d+)?),"
        r"(-?\d+(?:\.\d+)?),(\d+(?:\.\d+)?)",
        output,
    )
    if result.returncode != 0 or match is None:
        return {"status": "unavailable", "return_code": result.returncode,
                "stdout_sha256": hashlib.sha256(result.stdout.encode()).hexdigest(),
                "stderr_sha256": hashlib.sha256(result.stderr.encode()).hexdigest()}
    appkit_x, appkit_y, main_height = (float(value) for value in match.groups())
    if (not all(math.isfinite(value) for value in (appkit_x, appkit_y, main_height)) or
            main_height <= 0):
        return {"status": "invalid-readback"}
    return {"status": "read", "appkit_lower_left": [appkit_x, appkit_y],
            "main_display_height": main_height,
            "quartz_global": [appkit_x, main_height - appkit_y]}


def post_owned_mouse_click(pid: int, x: int, y: int) -> dict[str, object]:
    """Post and read back a global left click while its intended process is frontmost."""
    if (type(pid) is not int or pid <= 0 or
            type(x) is not int or type(y) is not int):
        raise ValueError("invalid owned mouse target")
    if frontmost_pid() != pid:
        raise SmokeBlocked("input", "owned RetroArch is not frontmost for menu dismissal")
    services = _mouse_services()
    point = _CGPoint(float(x), float(y))
    event_locations: list[list[float]] = []
    for event_type in (CG_LEFT_MOUSE_DOWN, CG_LEFT_MOUSE_UP):
        event = services.CGEventCreateMouseEvent(
            None, event_type, point, CG_LEFT_MOUSE_BUTTON)
        if not event:
            raise OSError("macOS could not create an owned mouse event")
        try:
            services.CGEventPost(CG_HID_EVENT_TAP, event)
            location = services.CGEventGetLocation(event)
            if (location.x != point.x or location.y != point.y):
                raise SmokeBlocked(
                    "input", "posted mouse event location differs from the requested global point",
                    diagnostic={"requested_global": [x, y],
                                "event_global": [location.x, location.y]})
            event_locations.append([location.x, location.y])
        finally:
            services.CFRelease(event)
    pointer_readback = current_global_mouse_location()
    owned_frontmost_after_click = frontmost_pid() == pid
    if not owned_frontmost_after_click:
        raise SmokeBlocked(
            "input", "RetroArch lost foreground after the owned mouse click",
            diagnostic={"requested_global": [x, y],
                        "event_locations_global": event_locations,
                        "pointer_readback": pointer_readback,
                        "owned_frontmost_after_click": False},
        )
    quartz_pointer = (pointer_readback.get("quartz_global")
                      if isinstance(pointer_readback, dict) else None)
    pointer_matches_requested_global = (
        isinstance(pointer_readback, dict) and pointer_readback.get("status") == "read" and
        isinstance(quartz_pointer, (list, tuple)) and len(quartz_pointer) == 2 and
        all(type(value) in (int, float) and math.isfinite(value)
            for value in quartz_pointer) and
        abs(float(quartz_pointer[0]) - x) <= 1.0 and
        abs(float(quartz_pointer[1]) - y) <= 1.0
    )
    if not pointer_matches_requested_global:
        raise SmokeBlocked(
            "input", "system pointer did not confirm the owned global click location",
            diagnostic={"requested_global": [x, y],
                        "event_locations_global": event_locations,
                        "pointer_readback": pointer_readback,
                        "owned_frontmost_after_click": True},
        )
    return {"event_locations_global": event_locations,
            "pointer_readback": pointer_readback,
            "owned_frontmost_after_click": True,
            "pointer_matches_requested_global": True}


def window_relative_point_to_global(
        point: tuple[int, int], window_position: tuple[int, int],
        window_size: tuple[int, int]) -> tuple[int, int]:
    """Map an AX window-local point into Quartz global screen coordinates.

    Accessibility positions use the global screen coordinate space with the
    menu-bar display at the origin. Quartz mouse events use that same global
    space, so this transform is translation only; the size validates that the
    local point belongs to the captured window and must not be used to scale it.
    """
    pairs = (point, window_position, window_size)
    if any(type(pair) is not tuple or len(pair) != 2 or
           any(type(value) is not int for value in pair) for pair in pairs):
        raise ValueError("window mapping requires integer coordinate pairs")
    local_x, local_y = point
    origin_x, origin_y = window_position
    width, height = window_size
    if width <= 0 or height <= 0 or not (0 <= local_x < width and 0 <= local_y < height):
        raise ValueError("window-local point is outside the captured window")
    return origin_x + local_x, origin_y + local_y


def _active_scene_process_readbacks(process, *, foreground_pid: int | None = None) -> dict[str, object]:
    """Collect independent local PIDs without changing foreground ownership."""
    pid = getattr(process, "pid", None) if process is not None else None
    if type(pid) is not int or pid <= 0:
        pid = None
    if foreground_pid is None:
        try:
            foreground = frontmost_pid()
            foreground_status = "available"
        except SmokeBlocked:
            foreground = None
            foreground_status = "unavailable"
    else:
        foreground = foreground_pid
        foreground_status = "available"
    try:
        retroarch_pids = sorted(running_retroarch_pids())
        retroarch_status = "available"
    except SmokeBlocked:
        retroarch_pids = None
        retroarch_status = "unavailable"
    try:
        exited = _exited_unreaped(process) if process is not None else None
    except (OSError, TypeError, AttributeError):
        exited = None
    return {"owned_pid": pid, "owned_process_exited": exited,
            "foreground_pid": foreground, "foreground_readback": foreground_status,
            "retroarch_pids": retroarch_pids,
            "retroarch_process_readback": retroarch_status,
            "foreground_is_owned": (foreground == pid)
            if foreground is not None and pid is not None else None,
            "owned_pid_present": (pid in retroarch_pids)
            if pid is not None and retroarch_pids is not None else None}


class OwnedProcessRssSampler:
    """Sample RSS for one owned RetroArch child, without claiming its true peak."""

    METHOD = "/bin/ps -o rss=,lstart= -p <owned_pid>"
    INTERVAL_SECONDS = 0.25
    EXIT_READBACK_GRACE_SECONDS = 0.05

    def __init__(self, process, *, invocation_id: str,
                 interval_seconds: float = INTERVAL_SECONDS) -> None:
        pid = getattr(process, "pid", None)
        if (type(pid) is not int or pid <= 0 or
                not isinstance(invocation_id, str) or
                re.fullmatch(r"[0-9a-f]{32}", invocation_id) is None or
                type(interval_seconds) not in (int, float) or
                not 0 < interval_seconds <= 5):
            raise ValueError("invalid owned-process RSS sampling bounds")
        self.process = process
        self.pid = pid
        self.invocation_id = invocation_id
        self.interval_seconds = float(interval_seconds)
        self.stop_event = threading.Event()
        self.lock = threading.Lock()
        self.thread: threading.Thread | None = None
        self.process_start: str | None = None
        self.sample_count = 0
        self.max_rss_kib = 0
        self.failure = None

    def _sample_once(self) -> None:
        if frontend_exited(self.process):
            self.stop_event.set()
            return
        try:
            sample = subprocess.run(
                ["/bin/ps", "-o", "rss=,lstart=", "-p", str(self.pid)],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                text=True, check=False, timeout=1.0)
        except (OSError, subprocess.SubprocessError):
            with self.lock:
                self.failure = "sampler_unavailable"
            self.stop_event.set()
            return
        line = sample.stdout.strip()
        fields = line.split(maxsplit=1)
        if sample.returncode != 0 or len(fields) != 2 or not fields[0].isdigit():
            with self.lock:
                self.failure = "owned_process_readback_unavailable"
            self.stop_event.set()
            return
        if frontend_exited(self.process):
            self.stop_event.set()
            return
        rss_kib, process_start = int(fields[0]), fields[1]
        with self.lock:
            if self.process_start is not None and self.process_start != process_start:
                self.failure = "owned_pid_identity_changed"
                self.stop_event.set()
                return
        if rss_kib <= 0 or not process_start:
            if rss_kib == 0 and self.process_start == process_start:
                # macOS can expose teardown RSS zero before waitid reports exit.
                # Preserve prior samples only for the same identified child and
                # positively observed exit within this small non-reaping bound.
                deadline = time.monotonic() + self.EXIT_READBACK_GRACE_SECONDS
                while True:
                    if frontend_exited(self.process):
                        if time.monotonic() <= deadline:
                            self.stop_event.set()
                            return
                        break
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        break
                    time.sleep(min(0.005, remaining))
            elif frontend_exited(self.process):
                self.stop_event.set()
                return
            with self.lock:
                self.failure = "invalid_owned_process_readback"
            self.stop_event.set()
            return
        with self.lock:
            if self.process_start is None:
                self.process_start = process_start
            elif self.process_start != process_start:
                self.failure = "owned_pid_identity_changed"
                self.stop_event.set()
                return
            self.sample_count += 1
            self.max_rss_kib = max(self.max_rss_kib, rss_kib)

    def _run(self) -> None:
        while not self.stop_event.is_set():
            self.stop_event.wait(self.interval_seconds)
            if not self.stop_event.is_set():
                self._sample_once()

    def start(self) -> None:
        if self.thread is not None:
            raise RuntimeError("owned-process RSS sampler already started")
        self._sample_once()
        self.thread = threading.Thread(
            target=self._run, name="owned-retroarch-rss-sampler", daemon=True)
        self.thread.start()

    def stop(self) -> dict[str, object]:
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=2.0)
            if self.thread.is_alive():
                with self.lock:
                    self.failure = "sampler_shutdown_timeout"
        with self.lock:
            failure = self.failure
            sample_count = self.sample_count
            max_rss_bytes = self.max_rss_kib * 1024
        return {
            "status": "measured" if sample_count > 0 and failure is None else "unavailable",
            "method": self.METHOD,
            "unit": "bytes",
            "attribution": "owned_direct_child",
            "owned_pid": self.pid,
            "invocation_id": self.invocation_id,
            "sampling_interval_target_ms": round(self.interval_seconds * 1000),
            "sample_count": sample_count,
            "max_observed_rss_bytes": max_rss_bytes if sample_count > 0 else None,
            "peak_claim": "observed_sampled_maximum_not_true_peak",
            "scope": "owned RetroArch direct child process only",
            "limitation": ("Fixed-interval RSS samples can miss shorter peaks; RSS is a "
                           "process-level resident-set snapshot, not allocator-stage accounting."),
            "failure": failure,
        }


def preflight_keyboard_posting(*, process=None) -> None:
    """Check posting authority before focusing or holding any input."""
    try:
        _keyboard_services()
    except (OSError, AttributeError) as error:
        blocked = SmokeBlocked("input", "macOS could not inject frontend keyboard input")
        blocked.diagnostic = {"preactivation_readbacks":
                              _active_scene_process_readbacks(process)}
        raise blocked from error


def post_key_transition(key_code: int, down: bool, *, pid: int | None = None) -> None:
    """Post one key transition without focus changes or timing sleeps."""
    if type(key_code) is not int or not 0 <= key_code <= 127 or type(down) is not bool:
        raise ValueError("invalid keyboard transition")
    services = _keyboard_services()
    event = services.CGEventCreateKeyboardEvent(None, key_code, down)
    if not event:
        raise OSError("macOS could not create a keyboard event")
    try:
        if pid is None:
            services.CGEventPost(CG_HID_EVENT_TAP, event)
        else:
            import ctypes
            if type(pid) is not int or pid <= 0:
                raise ValueError("invalid keyboard target")
            services.CGEventPostToPid.argtypes = [ctypes.c_int, ctypes.c_void_p]
            services.CGEventPostToPid.restype = None
            services.CGEventPostToPid(pid, event)
    finally:
        services.CFRelease(event)


def post_held_key(key_code: int, hold: float) -> None:
    """Post keyDown and guarantee keyUp even if the bounded hold is interrupted."""
    post_key_transition(key_code, True)
    try:
        time.sleep(hold)
    finally:
        post_key_transition(key_code, False)


class HeldMVSKeys:
    """Hold complete Classic masks while the caller polls sampled video.

    Use inside the owned frontend invocation. Enter preflights posting; the first
    guest key after readiness acquires foreground ownership. Every press rechecks
    ownership and targets that PID. Exit releases every key, including after
    polling/capture errors.
    """
    def __init__(self, process):
        self.process = process
        self.held: set[int] = set()
        self.observation_burst = False
        self.preactivation_readbacks: dict[str, object] | None = None

    def __enter__(self):
        if frontend_exited(self.process):
            raise SmokeBlocked("input", "frontend exited before input")
        if (getattr(self.process, "_glueyneo_require_guest_ready", False) and
                not getattr(self.process, "_glueyneo_guest_ready", False)):
            raise SmokeBlocked("input", "owned frontend guest startup readiness was not established")
        preflight_keyboard_posting(process=self.process)
        # Wait for the guest-ready callback before activating the newly launched
        # frontend. Its process can exist before macOS accepts it as foreground.
        return self

    def post_key(self, key: int, down: bool) -> None:
        if frontend_exited(self.process):
            if down:
                raise SmokeBlocked("input", "frontend exited before owned input")
            return  # Never address a PID after its child has exited.
        if down:
            try:
                foreground = frontmost_pid()
            except SmokeBlocked as error:
                readbacks = _active_scene_process_readbacks(self.process)
                self.preactivation_readbacks = readbacks
                error.diagnostic = {"preactivation_readbacks": readbacks}
                raise
        else:
            foreground = None
        if down and foreground != self.process.pid:
            readbacks = _active_scene_process_readbacks(
                self.process, foreground_pid=foreground)
            self.preactivation_readbacks = readbacks
            try:
                focus_owned_frontend(self.process)
            except SmokeBlocked as error:
                error.diagnostic = {"preactivation_readbacks": readbacks}
                raise
            # Cocoa may clear its keyboard state on resigning active. Reassert
            # the complete held state after reacquisition, including diagnostic L3.
            for held in sorted(self.held - {key}):
                post_key_transition(held, False, pid=self.process.pid)
                post_key_transition(held, True, pid=self.process.pid)
        post_key_transition(key, down, pid=self.process.pid)

    def set_mask(self, mask: int) -> None:
        if type(mask) is not int or not 0 <= mask <= MVS_INPUT_SUPPORTED_MASK:
            raise ValueError("invalid complete MVS mask")
        wanted = {key for bit, key in MVS_MASK_KEY_CODES.items() if mask & bit}
        if self.observation_burst:
            wanted.add(12)
        try:
            for key in sorted(self.held - wanted):
                self.post_key(key, False)
                self.held.remove(key)
            for key in sorted(wanted - self.held):
                # Track before posting so partial authority failures still release.
                self.held.add(key)
                self.post_key(key, True)
        except (OSError, AttributeError) as error:
            self.release_all()
            raise SmokeBlocked("input", "macOS could not inject frontend keyboard input") from error

    def set_observation_burst(self, enabled: bool) -> None:
        """Hold diagnostic-only RetroPad L3; it never enters the game mask."""
        if type(enabled) is not bool:
            raise ValueError("invalid observation burst flag")
        if enabled == self.observation_burst:
            return
        if enabled:
            self.held.add(12)
            self.post_key(12, True)
        else:
            self.post_key(12, False)
            self.held.discard(12)
        self.observation_burst = enabled

    def release_all(self) -> None:
        error = None
        for key in sorted(self.held):
            try:
                self.post_key(key, False)
                self.held.remove(key)
            except (OSError, AttributeError) as failure:
                error = failure
        if error is not None:
            raise SmokeBlocked("input", "macOS could not inject frontend release input") from error

    def __exit__(self, *_):
        self.release_all()


def frontmost_pid() -> int:
    """Read the foreground process without launching a slow script per frame.

    Carbon's process readback is limited to this pinned macOS host lane. An
    unavailable readback is an error, never evidence that another app has focus.
    """
    import ctypes
    try:
        services = ctypes.CDLL(APPLICATION_SERVICES)
        serial_words = (ctypes.c_uint32 * 2)()
        pid = ctypes.c_int()
        services.GetFrontProcess.argtypes = [ctypes.c_void_p]
        services.GetFrontProcess.restype = ctypes.c_int32
        services.GetProcessPID.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        services.GetProcessPID.restype = ctypes.c_int32
        if (services.GetFrontProcess(ctypes.byref(serial_words)) != 0
                or services.GetProcessPID(ctypes.byref(serial_words), ctypes.byref(pid)) != 0
                or pid.value <= 0):
            raise OSError("foreground readback unavailable")
        return pid.value
    except (OSError, AttributeError) as error:
        raise SmokeBlocked("input", "macOS foreground ownership readback unavailable") from error


def _activate_owned_pid_with_appkit(pid: int) -> bool:
    """Ask AppKit to activate only the already-owned frontend PID."""
    if type(pid) is not int or pid <= 0:
        return False
    source = (
        "import AppKit\n"
        "import Foundation\n"
        'guard let pid = Int32(ProcessInfo.processInfo.environment["GLUEYNEO_TARGET_PID"] ?? "") else { exit(2) }\n'
        "guard let app = NSRunningApplication(processIdentifier: pid) else { exit(3) }\n"
        "guard app.activate(options: [.activateIgnoringOtherApps]) else { exit(4) }\n"
        f"let deadline = Date().addingTimeInterval({OWNED_PID_ACTIVATION_READBACK_TIMEOUT_SECONDS})\n"
        "while Date() < deadline {\n"
        "    if NSWorkspace.shared.frontmostApplication?.processIdentifier == pid { exit(0) }\n"
        f"    let nextPoll = Date().addingTimeInterval({OWNED_PID_ACTIVATION_READBACK_POLL_SECONDS})\n"
        "    RunLoop.current.run(until: min(nextPoll, deadline))\n"
        "}\n"
        "exit(5)\n"
    )
    environment = os.environ.copy()
    environment["GLUEYNEO_TARGET_PID"] = str(pid)
    try:
        result = subprocess.run(
            ["/usr/bin/swift", "-e", source], check=False,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=OWNED_PID_ACTIVATION_PROCESS_TIMEOUT_SECONDS, env=environment,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0


OWNED_PID_ACTIVATION_READBACK_TIMEOUT_SECONDS = 2.0
OWNED_PID_ACTIVATION_READBACK_POLL_SECONDS = 0.01
OWNED_PID_ACTIVATION_PROCESS_TIMEOUT_SECONDS = 8.0


def activate_owned_frontend_pid(process) -> bool:
    """Opt in to activating one live owned RetroArch PID with native readback.

    Both process-list snapshots must contain exactly the direct child PID, and
    AppKit must report that same PID as frontmost after activation. Any missing
    native service, ambiguous process set, activation error, or dead child fails
    closed. Existing keyboard/focus flows do not call this helper implicitly.
    """
    try:
        pid = getattr(process, "pid", None)
        if type(pid) is not int or pid <= 0 or frontend_exited(process):
            return False
        if running_retroarch_pids() != {pid}:
            return False
        if frontend_exited(process):
            return False
        try:
            activation_confirmed = _activate_owned_pid_with_appkit(pid)
        except Exception:
            activation_confirmed = False
        # Always take the second process snapshot after dispatch was attempted:
        # a failed UI binding can still have created another frontend process.
        if running_retroarch_pids() != {pid}:
            return False
        return activation_confirmed is True and not frontend_exited(process)
    except Exception:
        # PID enumeration, process readback and native activation are evidence
        # gates: inability to establish any one of them cannot authorize use.
        return False


def focus_owned_frontend(process) -> None:
    """Focus only the freshly launched PID, never another RetroArch instance."""
    if type(process.pid) is not int or process.pid <= 0 or frontend_exited(process):
        raise SmokeBlocked("input", "frontend exited before owned focus")
    script = ('tell application "System Events" to set frontmost of '
              f'(first process whose unix id is {process.pid}) to true')
    system_events_failed = False
    try:
        subprocess.run(["/usr/bin/osascript", "-e", script], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
    except (OSError, subprocess.SubprocessError) as error:
        system_events_failed = True
        system_events_error = error
    deadline = time.monotonic() + OWNED_FOCUS_READBACK_TIMEOUT_SECONDS
    readback_error = None
    if not system_events_failed:
        while True:
            if frontend_exited(process):
                raise SmokeBlocked("input", "frontend exited before owned focus")
            try:
                if frontmost_pid() == process.pid:
                    return
                readback_error = None
            except SmokeBlocked as error:
                readback_error = error
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(OWNED_FOCUS_READBACK_POLL_SECONDS, remaining))
    if readback_error is not None:
        raise readback_error
    if not _activate_owned_pid_with_appkit(process.pid):
        if system_events_failed:
            raise SmokeBlocked("input", "macOS could not activate owned frontend") from system_events_error
        raise SmokeBlocked("input", "owned frontend did not acquire foreground input")
    deadline = time.monotonic() + OWNED_FOCUS_READBACK_TIMEOUT_SECONDS
    while True:
        if frontend_exited(process):
            raise SmokeBlocked("input", "frontend exited before owned focus")
        try:
            if frontmost_pid() == process.pid:
                return
        except SmokeBlocked as error:
            readback_error = error
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            if readback_error is not None:
                raise readback_error
            raise SmokeBlocked("input", "owned frontend did not acquire foreground input")
        time.sleep(min(OWNED_FOCUS_READBACK_POLL_SECONDS, remaining))


def read_png_capture_geometry(path: Path) -> tuple[int, int]:
    """Read only the bounded IHDR; full pixel validation runs after frontend exit.

    Freshness, stable size/time and complete IEND are checked by the screenshot
    selector. This cheap header read keeps RGB decompression out of the measured
    callback interval without treating the header as full PNG validity evidence.
    """
    try:
        if path.stat().st_size > TITLE_CAPTURE_MAX_BYTES:
            raise SmokeBlocked("video", "active scene capture exceeds size limit")
        with path.open("rb") as stream:
            header = stream.read(33)
    except OSError as error:
        raise SmokeBlocked("video", "active scene capture header unavailable") from error
    if (len(header) != 33 or header[:8] != b"\x89PNG\r\n\x1a\n"
            or header[8:16] != b"\x00\x00\x00\rIHDR"
            or zlib.crc32(header[12:29]) & 0xffffffff != int.from_bytes(header[29:33], "big")):
        raise SmokeBlocked("video", "invalid active scene capture header")
    return struct.unpack(">II", header[16:24])


def _active_png_framing_is_valid(data: bytes) -> bool:
    """Validate bounded PNG framing/CRCs, leaving RGB inflation until exit."""
    if len(data) > TITLE_CAPTURE_MAX_BYTES or not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return False
    offset, chunks, idat, idat_ended = 8, 0, False, False
    while offset < len(data) and chunks < 4096:
        if len(data) - offset < 12:
            return False
        size = int.from_bytes(data[offset:offset + 4], "big")
        kind = data[offset + 4:offset + 8]
        if (size > len(data) - offset - 12
                or any(not (65 <= value <= 90 or 97 <= value <= 122) for value in kind)):
            return False
        if not kind[0] & 0x20 and kind not in (b"IHDR", b"PLTE", b"IDAT", b"IEND"):
            return False
        end = offset + 8 + size
        if zlib.crc32(memoryview(data)[offset + 4:end]) & 0xffffffff != int.from_bytes(data[end:end + 4], "big"):
            return False
        if chunks == 0:
            if kind != b"IHDR" or size != 13:
                return False
            fields = struct.unpack(">IIBBBBB", data[offset + 8:end])
            if fields not in ((WIDTH, HEIGHT, 8, 2, 0, 0, 0),
                              (WIDTH, HEIGHT, 8, 6, 0, 0, 0)):
                return False
        elif kind == b"IHDR":
            return False
        if kind == b"IDAT":
            if idat_ended:
                return False
            idat = True
        elif idat:
            idat_ended = True
        offset = end + 4
        chunks += 1
        if kind == b"IEND":
            return size == 0 and idat and offset == len(data)
    return False


def snapshot_active_scene_png(path: Path, prior: dict[Path, int]) -> tuple[Path, str] | None:
    """Own one consistent complete PNG byte snapshot without a pacing sleep.

    Producer completion is not asserted: one no-follow regular-file read must
    have stable descriptor/path identity and metadata and valid chunk framing.
    The copied bytes, never the producer inode, own the evidence identity.
    """
    def identity(value):
        return (value.st_dev, value.st_ino, value.st_size,
                value.st_mtime_ns, value.st_ctime_ns)
    try:
        initial = path.lstat()
        if (not stat_module.S_ISREG(initial.st_mode) or initial.st_size > TITLE_CAPTURE_MAX_BYTES
                or (path in prior and initial.st_mtime_ns <= prior[path])):
            return None
        descriptor = os.open(path, os.O_RDONLY | BINARY_FLAGS |
                             getattr(os, "O_NOFOLLOW", 0) |
                             getattr(os, "O_NONBLOCK", 0))
        with os.fdopen(descriptor, "rb", buffering=0) as producer:
            before = os.fstat(producer.fileno())
            if not stat_module.S_ISREG(before.st_mode) or identity(before) != identity(initial):
                return None
            data = producer.read(TITLE_CAPTURE_MAX_BYTES + 1)
            after = os.fstat(producer.fileno())
        current = path.lstat()
        if (identity(before) != identity(after) or identity(after) != identity(current)
                or not stat_module.S_ISREG(current.st_mode) or len(data) != after.st_size
                or not _active_png_framing_is_valid(data)):
            return None
    except OSError:
        return None
    descriptor, name = tempfile.mkstemp(prefix="active-capture-", suffix=".png", dir=path.parent)
    stored = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as owned:
            owned.write(data)
    except OSError as error:
        stored.unlink(missing_ok=True)
        raise SmokeBlocked("video", "active scene snapshot could not be retained") from error
    return stored, hashlib.sha256(data).hexdigest()


def select_active_scene_png(directory: Path, prior: dict[Path, int]) -> tuple[Path, str] | None:
    """Try bounded fresh producer candidates; ordinary screenshot policy stays separate."""
    candidates = []
    for path in directory.glob("*.png"):
        try:
            candidates.append((path.lstat().st_mtime_ns, path))
        except OSError:
            continue
    for _, path in sorted(candidates, reverse=True):
        snapshot = snapshot_active_scene_png(path, prior)
        if snapshot is not None:
            return snapshot
    return None


def request_active_scene_screenshot(collector: MVSObservationCollector, directory: Path,
                                    expected_mask: int, timeout: float = 10.0, *,
                                    post_transition=None, request_command=None):
    """Request a screenshot and retain a fresh PNG bound to progressing callbacks.

    Keyboard callers pulse F8. An owned process-local caller supplies a
    whitelisted stdin SCREENSHOT request; it uses the same freshness and
    callback-interval proof without touching host keyboard input.
    """
    if not 0 < timeout <= 120:
        raise SmokeBlocked("video", "invalid screenshot timeout")
    if request_command is not None and not callable(request_command):
        raise SmokeBlocked("video", "invalid process-local screenshot request")
    prior = screenshot_snapshot(directory)
    post = post_key_transition if post_transition is None else post_transition
    before = collector.drain()
    deadline = time.monotonic() + timeout
    def progress():
        records = collector.drain()
        videos = [record for record in records if record["event_kind"] == "V"]
        target = videos[-1]["successful_video_sequence"] + 1 if videos else 1
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise SmokeBlocked("video", "active scene screenshot timed out")
        return collector.wait_for_video(target, expected_mask, remaining)
    while True:
        fresh = None
        after = None
        records = collector.drain()
        videos = [record for record in records if record["event_kind"] == "V"]
        attempt_start = videos[-1]["successful_video_sequence"] if videos else 0
        if request_command is not None:
            request_command()
            progress()
            while True:
                collector.drain()
                fresh = select_active_scene_png(directory, prior)
                if fresh is not None:
                    after = progress()
                    break
                records = collector.drain()
                videos = [record for record in records if record["event_kind"] == "V"]
                if videos and videos[-1]["successful_video_sequence"] - attempt_start >= 8:
                    break
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise SmokeBlocked("video", "active scene screenshot timed out")
                time.sleep(min(0.005, remaining))
            if fresh is None:
                continue
        else:
            post(SCREENSHOT_KEY_CODE, True)
            try:
                progress()
                # RA's screenshot hotkey queues a threaded write. Poll availability
                # before spending callback progress on keyUp cleanup. Keep the same
                # complete framing/CRC and stable-read snapshot, never narrow late PNGs.
                # RA 69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576:
                # retroarch.c:3386-3391; tasks/task_screenshot.c:385-410.
                # Holding F8 does not enqueue another screenshot each callback:
                # runloop.c:5916 uses the rising-edge HOTKEY_CHECK at5084-5092.
                while True:
                    collector.drain()
                    fresh = select_active_scene_png(directory, prior)
                    if fresh is not None:
                        break
                    records = collector.drain()
                    videos = [record for record in records if record["event_kind"] == "V"]
                    if videos and videos[-1]["successful_video_sequence"] - attempt_start >= 8:
                        break
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise SmokeBlocked("video", "active scene screenshot timed out")
                    time.sleep(min(0.005, remaining))
                if fresh is not None:
                    # Bind the first fully drained callback after PNG completion,
                    # before unrelated keyUp cleanup callbacks widen the interval.
                    after = progress()
            finally:
                post(SCREENSHOT_KEY_CODE, False)
                progress()
                progress()
        if fresh is None:
            fresh = select_active_scene_png(directory, prior)
        if fresh is None:
            # Every retry follows two complete progressing release callbacks.
            continue
        if after is None:
            # A file first noticed after release retains the wider interval.
            after = progress()
        stored, capture_digest = fresh
        binding = bind_active_scene_capture(before, after, invocation_id=collector.invocation_id,
                                             expected_mask=expected_mask, capture_sha256=capture_digest)
        return stored, binding


def focus_frontend() -> None:
    script = 'tell application "System Events" to set frontmost of process "RetroArch" to true'
    try:
        subprocess.run(["/usr/bin/osascript", "-e", script], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=8)
        time.sleep(FOCUS_SETTLE_SECONDS)
    except (OSError, subprocess.SubprocessError) as error:
        raise SmokeBlocked("input", "macOS could not inject frontend focus input") from error


def inject_key(key_code: int, *, repeats: int = 1, hold: float = KEY_HOLD_SECONDS) -> None:
    focus_frontend()
    try:
        for _ in range(repeats):
            post_held_key(key_code, hold)
            time.sleep(KEY_GAP_SECONDS)
    except (OSError, AttributeError, subprocess.SubprocessError) as error:
        raise SmokeBlocked("input", "macOS could not inject the mapped arrow-key input") from error


def screenshot_snapshot(directory: Path) -> dict[Path, int]:
    return {path: path.stat().st_mtime_ns for path in directory.glob("*.png")}


FRONTEND_GAME_INPUT_BINDINGS = (
    ("input_player1_up", "up"),
    ("input_player1_down", "down"),
    ("input_player1_select", "num1"),
    ("input_player1_start", "num2"),
    ("input_player1_b", "z"),
    ("input_player1_a", "x"),
    ("input_player1_y", "a"),
    ("input_player1_x", "s"),
    ("input_player1_l3", "q"),
    ("input_player1_left", "left"),
    ("input_player1_right", "right"),
    ("input_player2_up", "i"),
    ("input_player2_down", "k"),
    ("input_player2_left", "j"),
    ("input_player2_right", "l"),
    ("input_player2_select", "num3"),
    ("input_player2_start", "num4"),
    ("input_player2_b", "b"),
    ("input_player2_a", "n"),
    ("input_player2_y", "m"),
    ("input_player2_x", "o"),
)


def validate_active_config_destinations(
    text: str, work: Path, captures: Path, *, savefiles: Path | None = None,
    savestates: Path | None = None, public_state: bool = False,
    periodic_save: bool = False, block_sram_overwrite: bool = False,
    autosave_interval: int = 0, stdin_commands: bool = False,
    process_local_input: bool = False,
    system_directory: Path | None = None,
    private_core_catalog: bool = False,
) -> bool:
    """Validate requested destinations before any cross-run path projection.

    This validates the owned launch contract, not an unobserved frontend runtime
    setting. Exact config bytes are checked separately after the invocation.
    """
    if (not isinstance(text, str) or len(text.encode("utf-8")) > 12 * 1024 or
            type(public_state) is not bool or type(periodic_save) is not bool or
            (public_state and periodic_save) or type(block_sram_overwrite) is not bool or
            type(autosave_interval) is not int or autosave_interval < 0 or
            type(stdin_commands) is not bool or type(process_local_input) is not bool or
            (process_local_input and stdin_commands) or type(private_core_catalog) is not bool):
        return False
    settings = {}
    for line in text.splitlines():
        match = re.fullmatch(r'([a-z0-9_]+) = "([^"\r\n]*)"', line)
        if match is None or match[1] in settings:
            return False
        settings[match[1]] = match[2]
    expected = {key: work for key in (
        "playlist_directory", "content_history_directory", "content_favorites_directory",
        "content_image_history_directory", "content_music_history_directory", "content_video_directory",
        "cache_directory", "log_dir")}
    expected["system_directory"] = work if system_directory is None else system_directory
    expected.update(savefile_directory=work if savefiles is None else savefiles,
                    savestate_directory=work if savestates is None else savestates)
    expected.update(content_history_path=work / "content_history.lpl", screenshot_directory=captures)
    if private_core_catalog:
        expected.update(libretro_directory=work / "cores", libretro_info_path=work / "info")
    if settings.get("record_driver") == "wav":
        expected.update(recording_output_directory=captures / "recordings",
                        recording_config_directory=work)
    for key, path in expected.items():
        value = settings.get(key)
        if not value or not Path(value).is_absolute() or Path(value).resolve() != path.resolve():
            return False
    if (settings.get("bundle_assets_extract_enable") != "false" or
            settings.get("config_save_on_exit") != "false"):
        return False
    if process_local_input and any(settings.get(key) != value for key, value in {
            "stdin_cmd_enable": "true", "network_cmd_enable": "false",
            "quit_press_twice": "false", "threaded_data_runloop_enable": "false",
            "sort_savestates_enable": "false", "sort_savefiles_enable": "false",
            "sort_savestates_by_content_enable": "false",
            "sort_savefiles_by_content_enable": "false"}.items()):
        return False
    if process_local_input and settings.get("video_vsync") != "false":
        return False
    if process_local_input and any(
            settings.get(key) != "nul" for key, _value in FRONTEND_GAME_INPUT_BINDINGS):
        return False
    if public_state:
        required = {
            "sort_savestates_enable": "false",
            "sort_savefiles_enable": "false",
            "sort_savestates_by_content_enable": "false",
            "sort_savefiles_by_content_enable": "false",
            "input_enable_hotkey": "nul",
            "input_save_state": "f2",
            "input_load_state": "f4",
            "input_menu_toggle": "f1",
            "menu_driver": "rgui",
            # Pin the source-defined state row order used by the real undo path.
            "quick_menu_show_resume_content": "false",
            "quick_menu_show_restart_content": "false",
            "quick_menu_show_close_content": "false",
            "quick_menu_show_savestate_submenu": "false",
            "quick_menu_show_save_load_state": "true",
            "quick_menu_show_undo_save_load_state": "true",
            "quick_menu_show_take_screenshot": "false",
            "quit_press_twice": "false",
            "input_pause_toggle": "p",
            "input_frame_advance": "k",
            "input_state_slot_decrease": "f6",
            "input_state_slot_increase": "f7",
            "input_reset": "h",
            "state_slot": "0",
            "savestate_file_compression": "false",
            "savestate_thumbnail_enable": "false",
            "savestate_auto_save": "false",
            "savestate_auto_load": "false",
            "savestate_auto_index": "false",
            "block_sram_overwrite": "true" if block_sram_overwrite else "false",
            "autosave_interval": str(autosave_interval),
            "save_file_compression": "false",
            "input_exit_emulator": "escape",
            "quit_press_twice": "false",
        }
        if stdin_commands:
            required.update(stdin_cmd_enable="true", network_cmd_enable="false")
        return all(settings.get(key) == value for key, value in required.items())
    if periodic_save:
        required = {
            "input_enable_hotkey": "nul",
            "input_save_state": "nul",
            "input_load_state": "nul",
            "input_reset": "h",
            "state_slot": "0",
            "savestate_file_compression": "false",
            "savestate_thumbnail_enable": "false",
            "savestate_auto_save": "false",
            "savestate_auto_load": "false",
            "savestate_auto_index": "false",
            "block_sram_overwrite": "false",
            "input_menu_toggle": "nul",
            "autosave_interval": str(autosave_interval),
            "save_file_compression": "false",
            "input_exit_emulator": "escape",
            "quit_press_twice": "false",
        }
        if stdin_commands:
            required.update(stdin_cmd_enable="true", network_cmd_enable="false")
        return autosave_interval > 0 and all(
            settings.get(key) == value for key, value in required.items())
    return True


def write_frontend_config(work: Path, screenshots: Path, *, direct_log: bool = False,
                          savefiles: Path | None = None,
                          savestates: Path | None = None,
                          system_directory: Path | None = None,
                          public_state: bool = False,
                          periodic_save: bool = False,
                          stdin_commands: bool = False,
                          process_local_input: bool = False,
                          block_sram_overwrite: bool = False,
                          autosave_interval: int = 0,
                          null_audio: bool = False) -> Path:
    if type(process_local_input) is not bool or (process_local_input and stdin_commands):
        raise SmokeBlocked("operation-matrix", "invalid active process-local input configuration")
    config = work / "retroarch.cfg"
    input_bindings = [
        f'{key} = "{("nul" if process_local_input else value)}"'
        for key, value in FRONTEND_GAME_INPUT_BINDINGS
    ]
    video_vsync = "false" if process_local_input else "true"
    settings = [
                'video_driver = "gl"',
                'video_fullscreen = "false"',
                'video_windowed_fullscreen = "false"',
                'video_scale = "2"',
                'video_smooth = "false"',
                f'video_vsync = "{video_vsync}"',
                'pause_nonactive = "false"',
                'video_gpu_screenshot = "false"',
                'notification_show_screenshot = "false"',
                # Pinned RA menu_driver.c bundle_decompressed saves configuration
                # even when config_save_on_exit is false. This lane needs no extraction.
                'bundle_assets_extract_enable = "false"',
                'input_driver = "cocoa"',
                *input_bindings,
                'input_screenshot = "f8"',
                f'content_history_path = "{work / "content_history.lpl"}"',
                # configuration.c migrates a path when its directory is default.
                f'playlist_directory = "{work}"',
                f'content_history_directory = "{work}"',
                f'content_favorites_directory = "{work}"',
                f'content_image_history_directory = "{work}"',
                f'content_music_history_directory = "{work}"',
                f'content_video_directory = "{work}"',
                f'savefile_directory = "{work if savefiles is None else savefiles}"',
                'save_file_compression = "false"',
                f'savestate_directory = "{work if savestates is None else savestates}"',
                f'autosave_interval = "{autosave_interval if periodic_save else 0}"',
                f'system_directory = "{work if system_directory is None else system_directory}"',
                f'cache_directory = "{work}"',
                f'screenshot_directory = "{screenshots}"',
                'log_to_file = "false"' if direct_log else 'log_to_file = "true"',
                f'log_dir = "{work}"',
            ]
    if null_audio:
        # The core observer captures raw PCM before the frontend sink. A null
        # sink keeps this evidence lane independent of host audio backpressure.
        settings.insert(0, 'audio_driver = "null"')
    config.write_text(
        "\n".join(settings) + "\n",
        encoding="utf-8",
    )
    if process_local_input:
        with config.open("a", encoding="utf-8") as stream:
            stream.write('stdin_cmd_enable = "true"\n')
            stream.write('network_cmd_enable = "false"\n')
            stream.write('quit_press_twice = "false"\n')
            stream.write('threaded_data_runloop_enable = "false"\n')
            stream.write('sort_savestates_enable = "false"\n')
            stream.write('sort_savefiles_enable = "false"\n')
            stream.write('sort_savestates_by_content_enable = "false"\n')
            stream.write('sort_savefiles_by_content_enable = "false"\n')
    if public_state or periodic_save:
        if (public_state and periodic_save) or type(block_sram_overwrite) is not bool or \
                type(autosave_interval) is not int or autosave_interval < 0 or \
                type(stdin_commands) is not bool or \
                (stdin_commands and not (public_state or periodic_save)):
            raise SmokeBlocked("operation-matrix", "invalid state/SRAM frontend configuration")
        state_load = "f4" if public_state else "nul"
        block_sram_value = "true" if block_sram_overwrite else "false"
        settings_to_append = [
                'config_save_on_exit = "false"',
                'sort_savestates_enable = "false"',
                'sort_savefiles_enable = "false"',
                'sort_savestates_by_content_enable = "false"',
                'sort_savefiles_by_content_enable = "false"',
                'input_enable_hotkey = "nul"',
                f'input_save_state = "{"f2" if public_state else "nul"}"',
                f'input_load_state = "{state_load}"',
                'input_reset = "h"',
                'state_slot = "0"',
                'savestate_file_compression = "false"',
                'savestate_thumbnail_enable = "false"',
                'savestate_auto_save = "false"',
                'savestate_auto_load = "false"',
                'savestate_auto_index = "false"',
                f'block_sram_overwrite = "{block_sram_value}"',
                'input_exit_emulator = "escape"',
            ]
        if stdin_commands:
            settings_to_append.extend((
                'stdin_cmd_enable = "true"',
                'network_cmd_enable = "false"',
            ))
        if public_state:
            settings_to_append.extend((
                'input_menu_toggle = "f1"',
                'menu_driver = "rgui"',
                'quick_menu_show_resume_content = "false"',
                'quick_menu_show_restart_content = "false"',
                'quick_menu_show_close_content = "false"',
                'quick_menu_show_savestate_submenu = "false"',
                'quick_menu_show_save_load_state = "true"',
                'quick_menu_show_undo_save_load_state = "true"',
                'quick_menu_show_take_screenshot = "false"',
                'quit_press_twice = "false"',
                'input_pause_toggle = "p"',
                'input_frame_advance = "k"',
                'input_state_slot_decrease = "f6"',
                'input_state_slot_increase = "f7"',
            ))
        if periodic_save:
            settings_to_append.extend((
                'input_menu_toggle = "nul"',
                'quit_press_twice = "false"',
            ))
        with config.open("a", encoding="utf-8") as stream:
            stream.write("\n".join(settings_to_append) + "\n")
    return config


def running_retroarch_pids() -> set[int]:
    """Return the PIDs of every running RetroArch process; fail closed on any doubt.

    The project allows at most one RetroArch instance, and key injection and the
    bundle-id quit act on any instance, so every launch and quit consults this.
    """
    if platform.system() != "Darwin":
        raise SmokeBlocked("pre-launch", "cannot enumerate running RetroArch instances")
    try:
        services = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        list_pids = services.proc_listpids
        list_pids.argtypes = (ctypes.c_uint32, ctypes.c_uint32,
                              ctypes.c_void_p, ctypes.c_int)
        list_pids.restype = ctypes.c_int
        pid_path = services.proc_pidpath
        pid_path.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32)
        pid_path.restype = ctypes.c_int
        capacity = 1024 * 1024
        maximum = 16 * 1024 * 1024
        while True:
            buffer = ctypes.create_string_buffer(capacity)
            ctypes.set_errno(0)
            size = list_pids(1, 0, buffer, capacity)  # PROC_ALL_PIDS
            if size < 0:
                raise OSError(ctypes.get_errno(), "proc_listpids failed")
            if size >= capacity:
                if capacity >= maximum:
                    raise OSError("process list exceeds the bounded enumeration buffer")
                capacity = min(capacity * 2, maximum)
                continue
            if size % ctypes.sizeof(ctypes.c_int):
                raise OSError("proc_listpids returned a malformed PID list")
            pids = ctypes.cast(buffer, ctypes.POINTER(ctypes.c_int))
            path_buffer = ctypes.create_string_buffer(4096)
            result: set[int] = set()
            for index in range(size // ctypes.sizeof(ctypes.c_int)):
                pid = pids[index]
                if pid <= 0:
                    continue
                ctypes.set_errno(0)
                path_size = pid_path(pid, path_buffer, len(path_buffer))
                if path_size <= 0:
                    error_number = ctypes.get_errno()
                    if error_number in {errno.ESRCH, errno.ENOENT}:
                        # The process exited or lost its executable after the PID snapshot.
                        continue
                    raise OSError(error_number, "proc_pidpath failed")
                executable = os.fsdecode(path_buffer.value)
                if os.path.basename(executable).casefold() == "retroarch":
                    result.add(pid)
            return result
    except (AttributeError, OSError, TypeError, ValueError) as error:
        raise SmokeBlocked(
            "pre-launch", "cannot enumerate running RetroArch instances") from error


def record_child_pid(path: object, process: subprocess.Popen[bytes]) -> None:
    """Persist the launched frontend PID atomically for the runner's scoped survivor cleanup."""
    pid = getattr(process, "pid", None)
    if not isinstance(path, Path) or not isinstance(pid, int):
        return
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(f"{pid}\n", encoding="utf-8")
    os.replace(temporary, path)


def _exited_unreaped(process: subprocess.Popen[bytes]) -> bool | None:
    """True/False for an exited/running child of this process, None when it is not waitable.

    Uses WNOWAIT so the leader is NOT reaped: an exited leader stays a zombie that pins
    its PID and process group until `reap_frontend` has swept the group (GWR-05b).
    """
    pid = getattr(process, "pid", None)
    if not isinstance(pid, int) or pid <= 1:
        return None
    try:
        return os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None
    except ChildProcessError:
        return None


def frontend_exited(process: subprocess.Popen[bytes]) -> bool:
    """Non-reaping liveness check for the launched frontend."""
    if getattr(process, "returncode", None) is not None:
        return True
    state = _exited_unreaped(process)
    if state is None:  # already reaped elsewhere, or not a waitable child
        return process.poll() is not None
    return state


def reap_frontend(process: subprocess.Popen[bytes], timeout: float) -> int | None:
    """Wait for the frontend leader to exit, sweep its group while it is a zombie, then reap.

    Returns the return code, or None when the leader is still running at `timeout`.
    """
    deadline = time.monotonic() + timeout
    while True:
        if getattr(process, "returncode", None) is not None:
            return process.returncode
        state = _exited_unreaped(process)
        if state is None:  # not a waitable child (already reaped elsewhere): plain bounded wait
            try:
                process.wait(timeout=max(0.0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                return None
            return process.returncode
        if state:
            pid = process.pid
            try:
                os.killpg(pid, signal.SIGKILL)  # the unreaped leader pins the group
            except (ProcessLookupError, PermissionError):
                pass
            process.wait()
            return process.returncode
        if time.monotonic() >= deadline:
            return None
        time.sleep(0.05)


def frontend_returncode(process: subprocess.Popen[bytes]) -> int | None:
    """Return code of an exited frontend (reaped after the group sweep), None while running."""
    if frontend_exited(process):
        return reap_frontend(process, 2.0)
    return None


def kill_launched_group(process: subprocess.Popen[bytes]) -> None:
    """Kill the isolated frontend process group while its leader is unreaped.

    The leader's alive or zombie state pins its PID (pgid == pid), so the group
    cannot be recycled. Process-local Cocoa launches keep the caller's session
    and isolate only the process group; other launches use a new session. After
    reaping, nothing is signalled.
    """
    pid = getattr(process, "pid", None)
    if not isinstance(pid, int) or pid <= 1 or getattr(process, "returncode", None) is not None:
        return
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        return
    reap_frontend(process, 2.0)


# Launch-window state for GWR-05a. Signals are deferred (not masked) while the frontend is
# being launched. Do NOT use pthread_sigmask for this: a blocked mask is inherited across
# fork/exec, so the frontend would start with SIGTERM blocked and could never be stopped.
_LAUNCH_WINDOW: dict[str, object] = {"open": False, "pending": None}


def _ignore_further_signals() -> None:
    for name in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(name, signal.SIG_IGN)  # a second signal must not abort the cleanup


@contextlib.contextmanager
def launch_window():  # type: ignore[no-untyped-def]
    """Defer termination signals around Popen, process assignment and the child PID record.

    On exit, a signal that arrived inside the window raises SmokeBlocked("interrupted"),
    after the caller has assigned `process`, so its cleanup always sees the child. The
    signal is raised from `finally`, chained from any body exception, so it is never dropped
    when the window body raises (G2WR-06).
    """
    _LAUNCH_WINDOW["open"] = True
    _LAUNCH_WINDOW["pending"] = None
    body_error: BaseException | None = None
    try:
        yield
    except BaseException as error:
        body_error = error
        raise
    finally:
        _LAUNCH_WINDOW["open"] = False
        # G2WR-06: the pending check runs here so a raising body cannot drop the signal; the
        # SmokeBlocked below replaces the body exception and is chained from it.
        if _LAUNCH_WINDOW["pending"] is not None:
            _LAUNCH_WINDOW["pending"] = None
            _ignore_further_signals()
            raise SmokeBlocked(
                "interrupted", "smoke was signalled before completion") from body_error


def install_signal_cleanup() -> None:
    """Turn SIGTERM/SIGINT/SIGHUP into SmokeBlocked so the launch `finally` quit runs."""
    def interrupted(signum: int, _frame: object) -> None:
        if _LAUNCH_WINDOW["open"]:
            _LAUNCH_WINDOW["pending"] = signum  # raised by launch_window on exit
            return
        _ignore_further_signals()
        raise SmokeBlocked("interrupted", "smoke was signalled before completion")

    for name in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(name, interrupted)


def refuse_stacked_launch() -> None:
    if running_retroarch_pids():
        raise SmokeBlocked(
            "pre-launch", "another RetroArch instance is running; refusing to start a second instance")


def request_frontend_quit(bundle_id: str, process: subprocess.Popen[bytes], timeout: float) -> bool:
    if frontend_exited(process):
        return frontend_returncode(process) == 0
    sole_instance = False
    if bundle_id == EXPECTED_BUNDLE_IDENTIFIER:
        try:
            sole_instance = running_retroarch_pids() == {process.pid}
        except SmokeBlocked:
            sole_instance = False
    # The bundle-id quit addresses any instance; use it only when ours is the only one.
    if sole_instance:
        try:
            subprocess.run(
                ["/usr/bin/osascript", "-e", f'tell application id "{bundle_id}" to quit'],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                timeout=min(8.0, timeout),
            )
            if reap_frontend(process, min(8.0, timeout)) is not None:
                return process.returncode == 0
        except (OSError, subprocess.SubprocessError):
            pass
    process.terminate()
    if reap_frontend(process, 2.0) is None:
        process.kill()
        reap_frontend(process, 2.0)
    return process.returncode == 0


def run_launch_probe(
    executable: Path,
    core: Path,
    content: Path,
    bundle_id: str,
    *,
    probe: str,
    timeout: float,
    child_pid_file: Path | None = None,
) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix=f"glueyneo-retroarch-{probe}-") as temporary:
        work = Path(temporary)
        screenshots = work / "screenshots"
        screenshots.mkdir()
        config = write_frontend_config(work, screenshots, null_audio=True)
        log = work / "retroarch.log"
        process_log = work / "process-output.log"
        prior_crash_reports = crash_report_snapshot()
        arguments = [str(executable), "--verbose", "--config", str(config)]
        if probe == "core_content":
            arguments.extend(["-L", str(core), str(content)])
        started_at = time.time()
        refuse_stacked_launch()
        try:
            process = None
            pid_record_error: OSError | None = None
            with process_log.open("wb") as log_stream:
                try:
                    with launch_window():
                        process = subprocess.Popen(
                            arguments, stdout=log_stream, stderr=subprocess.STDOUT,
                            start_new_session=True,
                        )
                        # A PID record failure is not a launch failure (G3WR-03): the frontend
                        # is running and the finally below still kills its group.
                        try:
                            record_child_pid(child_pid_file, process)
                        except OSError as error:
                            pid_record_error = error
                    if pid_record_error is not None:
                        survived_window = None
                        return_code = None
                        diagnostic = build_diagnostic(
                            stage="pid-record",
                            return_code=None,
                            survived_before_screenshot=None,
                            output=f"{type(pid_record_error).__name__}: {pid_record_error}",
                            temporary_root=work,
                        )
                    else:
                        reaped = reap_frontend(process, min(DIAGNOSTIC_PROBE_SECONDS, timeout))
                        survived_window = reaped is None
                        return_code = reaped
                        crash_reason = (
                            wait_for_recent_crash_reason(started_at, prior_crash_reports)
                            if return_code is not None and return_code < 0
                            else find_recent_crash_reason(started_at, prior_crash_reports)
                        )
                        diagnostic = build_diagnostic(
                            stage="no-content-startup" if probe == "no_content" else "core-content-load",
                            return_code=return_code,
                            survived_before_screenshot=None,
                            output=collect_frontend_output(process_log, log, work),
                            temporary_root=work,
                            crash_report=crash_reason,
                        )
                        request_frontend_quit(bundle_id, process, timeout)
                    cleanup_return_code = None
                finally:
                    if process is not None:
                        kill_launched_group(process)
                if process is not None:
                    cleanup_return_code = frontend_returncode(process)
        except OSError as error:
            survived_window = False
            return_code = None
            cleanup_return_code = None
            diagnostic = build_diagnostic(
                stage="launch",
                return_code=None,
                survived_before_screenshot=None,
                output=str(error),
                temporary_root=work,
            )
        return {
            "return_code": return_code,
            "survived_window": survived_window,
            "cleanup_return_code": cleanup_return_code,
            "diagnostic": diagnostic,
            "profile": "fresh temporary config and capture directory",
        }


def run_diagnostics(args: argparse.Namespace) -> dict[str, object]:
    executable, core, content, identity = validate_inputs(args)
    child_pid_file = getattr(args, "child_pid_file", None)
    no_content = run_launch_probe(
        executable, core, content, identity["bundle_id"],
        probe="no_content", timeout=args.timeout, child_pid_file=child_pid_file,
    )
    diagnostic = no_content.get("diagnostic")
    if isinstance(diagnostic, dict) and diagnostic.get("stage") == "pid-record":
        # The PID file cannot be trusted after a record failure, and the finding is already decided, so a
        # second frontend launch adds nothing (G4IN-03).
        core_content = {"probe": "core_content", "status": "not-run", "reason": "skipped-after-pid-record"}
    else:
        core_content = run_launch_probe(
            executable, core, content, identity["bundle_id"],
            probe="core_content", timeout=args.timeout, child_pid_file=child_pid_file,
        )
    return {
        "status": "diagnostic_only",
        "finding": compare_launch_probes(no_content, core_content),
        "identity": identity,
        "probes": {"no_content": no_content, "core_content": core_content},
        "acceptance": "diagnostic probes do not satisfy HOST-02",
    }


def prepare_zip_frontend_inputs(work: Path, game_zip: Path, bios_zip: Path) -> tuple[Path, Path, str]:
    """Copy only the explicit BIOS ZIP into an isolated frontend system directory."""
    work = work.resolve()
    game_zip = Path(game_zip)
    bios_zip = Path(bios_zip)
    for path in (game_zip, bios_zip):
        if (path.is_symlink() or not path.is_file() or path.suffix.lower() != ".zip" or
                not 1 <= path.stat().st_size <= MAX_FRONTEND_ZIP_BYTES or
                not zipfile.is_zipfile(path)):
            raise SmokeBlocked("input", "explicit ZIP input is missing, invalid, or over the bounded size")
    system_directory = work / "system"
    if system_directory.exists() or system_directory.is_symlink():
        raise SmokeBlocked("input", "isolated system directory is not fresh")
    try:
        system_directory.mkdir(mode=0o700)
        bios_copy = system_directory / "neogeo.zip"
        shutil.copyfile(bios_zip, bios_copy)
        bios_copy.chmod(0o600)
        source_digest = sha256(bios_zip)
        copied_digest = sha256(bios_copy)
        if source_digest != copied_digest or sorted(path.name for path in system_directory.iterdir()) != ["neogeo.zip"]:
            raise SmokeBlocked("identity", "isolated system BIOS copy differs from explicit input")
        return system_directory, bios_copy, copied_digest
    except SmokeBlocked:
        raise
    except OSError as error:
        raise SmokeBlocked("input", "isolated system BIOS copy is unavailable") from error


def validate_inputs(args: argparse.Namespace) -> tuple[Path, Path, Path, dict[str, str]]:
    if sys.platform != "darwin":
        raise SmokeBlocked("identity", "actual frontend smoke is supported only on macOS")
    content_route = getattr(args, "content_route", "gnmv")
    if content_route not in ("gnmv", "zip"):
        raise SmokeBlocked("input", "unsupported active-scene content route")
    if Path(args.content).is_symlink():
        raise SmokeBlocked("input", "content input must be a regular non-symlink file")
    bundle = args.retroarch.resolve()
    core = args.core.resolve()
    content = args.content.resolve()
    plist_path = bundle / "Contents" / "Info.plist"
    if not bundle.is_dir() or not plist_path.is_file():
        raise SmokeBlocked("identity", "RetroArch bundle or Info.plist is missing")
    with plist_path.open("rb") as stream:
        info = plistlib.load(stream)
    bundle_id = info.get("CFBundleIdentifier")
    if bundle_id != EXPECTED_BUNDLE_IDENTIFIER:
        raise SmokeBlocked("identity", "RetroArch bundle identifier does not match the pinned application")
    version = str(info.get("CFBundleShortVersionString", ""))
    executable_name = str(info.get("CFBundleExecutable", ""))
    executable = bundle / "Contents" / "MacOS" / executable_name
    if version != EXPECTED_VERSION:
        raise SmokeBlocked("identity", f"expected RetroArch {EXPECTED_VERSION}; observed {version or 'unknown'}")
    if not executable.is_file():
        raise SmokeBlocked("identity", "RetroArch executable is missing from its bundle")
    executable_hash = sha256(executable)
    if executable_hash != EXPECTED_EXECUTABLE_SHA256:
        raise SmokeBlocked("identity", "RetroArch executable digest does not match the pinned artifact")
    if not core.is_file() or not content.is_file():
        raise SmokeBlocked("input", "built Libretro core or requested content is missing")
    with content.open("rb") as stream:
        magic = stream.read(4)
    fixture_digest: str | None = None
    if content_route == "zip":
        bios_source = Path(getattr(args, "system_bios", ""))
        comparison_bundle = Path(getattr(args, "comparison_bundle", ""))
        if (content.suffix.lower() != ".zip" or
                not 1 <= content.stat().st_size <= MAX_FRONTEND_ZIP_BYTES or
                not zipfile.is_zipfile(content) or bios_source.is_symlink() or
                not bios_source.is_file() or bios_source.suffix.lower() != ".zip" or
                not 1 <= bios_source.stat().st_size <= MAX_FRONTEND_ZIP_BYTES or
                not zipfile.is_zipfile(bios_source)):
            raise SmokeBlocked("input", "whole-ZIP content and explicit BIOS ZIP are required")
        if not comparison_bundle.is_file() or comparison_bundle.is_symlink():
            raise SmokeBlocked("input", "normalized native comparison bundle is missing")
        if comparison_bundle.stat().st_size > GNMV_LB2_MAX_BYTES:
            raise SmokeBlocked("input", "normalized native comparison bundle exceeds the bounded size")
        selected_bundle = comparison_bundle.read_bytes()
        if not is_normalized_mvs_bundle(selected_bundle):
            raise SmokeBlocked("input", "normalized native comparison bundle is malformed")
        content_kind = "selected-mvs"
    elif magic == b"GNMV":
        with content.open("rb") as stream:
            header = stream.read(12)
        profile = int.from_bytes(header[8:12], "big") if len(header) == 12 else 0
        content_limit = normalized_mvs_bundle_limit(profile)
        if content_limit == 0 or content.stat().st_size > content_limit:
            raise SmokeBlocked("input", "selected MVS bundle exceeds the bounded input size")
        with content.open("rb") as stream:
            selected_bundle = stream.read(content_limit + 1)
        if len(selected_bundle) > content_limit:
            raise SmokeBlocked("input", "selected MVS bundle exceeds the bounded input size")
        if not is_normalized_mvs_bundle(selected_bundle):
            raise SmokeBlocked("input", "selected MVS bundle is malformed or outside the supported profile")
        content_kind = "selected-mvs"
    else:
        if content.stat().st_size != 602:
            raise SmokeBlocked("input", "content is neither the public GNFX fixture nor a normalized MVS bundle")
        fixture = content.read_bytes()
        if len(fixture) != 602 or fixture[:4] != b"GNFX" or fixture[4:8] != b"\0\0\0\1":
            raise SmokeBlocked("input", "content is neither the public GNFX fixture nor a normalized MVS bundle")
        fixture_digest = hashlib.sha256(fixture).hexdigest()
        if fixture_digest != EXPECTED_FIXTURE_SHA256:
            raise SmokeBlocked("input", "content digest does not match the pinned public GNFX fixture")
        content_kind = "public-fixture"
    identity = {
        "retroarch_version": version,
        "retroarch_executable_sha256": executable_hash,
        "core_sha256": sha256(core),
        "content_kind": content_kind,
        "content_route": content_route,
        "os": f"macOS {platform.mac_ver()[0]} {platform.machine()}",
        "input_mapping": "RetroPad RIGHT <- Right Arrow; LEFT control <- Left Arrow",
        "control": "local keyboard and frontend screenshots; no network command interface",
        "bundle_id": bundle_id,
    }
    if fixture_digest is not None:
        identity["fixture_sha256"] = fixture_digest
    return executable, core, content, identity


def sampled_mvs_masks(actual: dict, frame_count: int, *,
                      require_video_through_frame: bool = True) -> list[int]:
    """Expand the observed input chain, without fitting frame offsets.

    Most callers require a video callback at the requested boundary. The
    process-local frame-step route can remain paused between sparse video
    callbacks, so it opts out and proves the exact boundary from per-frame
    input rows plus the serialized-frame marker instead.
    """
    records = _validated_observation_records(actual.get("observations"), actual.get("invocation_id"))
    if (type(frame_count) is not int or not 1 <= frame_count <= 8192 or
            type(require_video_through_frame) is not bool or
            (require_video_through_frame and
             max(row["successful_video_sequence"] for row in records) < frame_count)):
        raise SmokeBlocked("input-replay", "incomplete replay input history")
    changes = {row["sample_sequence"]: row["sampled_mask"] for row in records if row["event_kind"] == "S"}
    if 1 not in changes:
        raise SmokeBlocked("input-replay", "missing initial replay sample")
    mask, result = 0, []
    for sequence in range(1, frame_count + 1):
        mask = changes.get(sequence, mask)
        result.append(mask)
    return result


def mvs_input_replay_bytes(masks: list[int], *,
                           dense_from: int | None = None,
                           dense_until: int | None = None,
                           dense_ranges: list[tuple[int, int]] | None = None,
                           include_first_frame: bool = False,
                           force_two_ports: bool = False) -> bytes:
    """Independently authored input-only BSV1 producer for pinned RA1.22.2.

    Format facts: upstream input/bsv/bsvmovie.h, input/input_driver.h and
    bsv_movie_reset_playback/read_next_events, tag v1.22.2. No upstream code
    copied. Zero state and no checkpoints: this is not snapshot compatibility.
    The pinned zero-state reader consumes 40 header bytes even for version1.
    Cocoa's nonthreaded task queue starts CLI playback after the first guest
    frame; record1 therefore supplies frame2. Require the neutral bootstrap,
    omit it from the file, and check every actual sample after acquisition.
    This fixed source-derived launch mapping is not an offset search.
    Explicit keyed queries cover all joypad IDs, including observation-only L3.
    """
    if (not isinstance(masks, list) or not 2 <= len(masks) <= 8192 or
            any(type(mask) is not int or not 0 <= mask <= 0xFFFFF for mask in masks) or
            (masks[0] != 0 and not include_first_frame) or
            type(include_first_frame) is not bool or
            type(force_two_ports) is not bool):
        raise SmokeBlocked("input-replay", "invalid bounded replay masks")
    if dense_ranges is None:
        if (type(dense_from) is not int or type(dense_until) is not int or
                not 1 <= dense_from <= dense_until <= len(masks)):
            raise SmokeBlocked("input-replay", "invalid bounded replay observation range")
        ranges = [(dense_from, dense_until)]
    else:
        if (dense_from is not None or dense_until is not None or
                not isinstance(dense_ranges, list) or not dense_ranges):
            raise SmokeBlocked("input-replay", "invalid bounded replay observation ranges")
        ranges = []
        previous_end = 0
        for value in dense_ranges:
            if (not isinstance(value, (tuple, list)) or len(value) != 2 or
                    type(value[0]) is not int or type(value[1]) is not int or
                    not previous_end < value[0] <= value[1] <= len(masks)):
                raise SmokeBlocked("input-replay", "invalid bounded replay observation ranges")
            ranges.append((value[0], value[1]))
            previous_end = value[1]
    # Neo Geo bits map to libretro SELECT, START, UP, DOWN, LEFT, RIGHT,
    # B, A, Y, X. Other IDs remain explicitly neutral; L3 only enables logs.
    bits = {2: 1, 3: 2, 4: 4, 5: 8, 6: 16, 7: 32, 0: 64, 8: 128, 1: 256, 9: 512}
    two_ports = force_two_ports or any(mask > 1023 for mask in masks)
    port_count = 2 if two_ports else 1
    output = bytearray(struct.pack("<10I", 0x42535632, 1, 0, 0, 0, 0, 0, 0, 0, 0))
    source_masks = masks if include_first_frame else masks[1:]
    first_sequence = 1 if include_first_frame else 2
    for sequence, mask in enumerate(source_masks, first_sequence):
        output.extend(struct.pack("<BH", 0, port_count * 16))  # no keyboard; keyed joypad events
        for port in range(port_count):
            port_mask = (mask >> (10 * port)) & 0x3FF
            for identifier in range(16):
                value = int(any(first <= sequence <= last for first, last in ranges)) \
                    if identifier == 14 and port == 0 else int(bool(port_mask & bits.get(identifier, 0)))
                output.extend(struct.pack("<BBBBHh", port, 1, 0, 0, identifier, value))
        output.append(ord("f"))
    return bytes(output)


def _matching_replay_event_video(records, expected_event, *, lower: int, upper: int):
    """Find the exact source-bound video sample for one replayed input event."""
    fields = {"target_frame", "mask", "sample_sequence", "successful_video_sequence"}
    if (not isinstance(records, list) or not isinstance(expected_event, dict) or
            set(expected_event) != fields or type(lower) is not int or type(upper) is not int or
            not 1 <= lower <= upper or
            type(expected_event["target_frame"]) is not int or expected_event["target_frame"] < 0 or
            type(expected_event["mask"]) is not int or not 0 <= expected_event["mask"] <= 1023 or
            type(expected_event["sample_sequence"]) is not int or expected_event["sample_sequence"] < 1 or
            type(expected_event["successful_video_sequence"]) is not int or
            not lower <= expected_event["successful_video_sequence"] <= upper):
        return None
    matches = [record for record in records
               if isinstance(record, dict) and record.get("event_kind") == "V" and
               record.get("sample_sequence") == expected_event["sample_sequence"] and
               record.get("successful_video_sequence") == expected_event["successful_video_sequence"] and
               record.get("sampled_mask") == expected_event["mask"]]
    return dict(matches[0]) if len(matches) == 1 else None


def _bounded_replay_dense_ranges(events, *, origin: int, replay_length: int,
                                 capture_frames: list[int]) -> list[tuple[int, int]]:
    """Keep dense L3 observations near replay events and visual captures only."""
    if (not isinstance(events, list) or type(origin) is not int or origin < 1 or
            type(replay_length) is not int or not origin < replay_length <= 8192 or
            not isinstance(capture_frames, list) or
            any(type(frame) is not int or frame < 0 or origin + frame > replay_length
                for frame in capture_frames)):
        raise SmokeBlocked("input-replay", "invalid bounded replay observation schedule")
    ranges = []
    for event in events:
        if (not isinstance(event, dict) or
                type(event.get("successful_video_sequence")) is not int or
                not origin < event["successful_video_sequence"] <= replay_length):
            raise SmokeBlocked("input-replay", "invalid replay event observation window")
        center = event["successful_video_sequence"]
        ranges.append((max(2, center - 2), min(replay_length, center + 2)))
    for frame in capture_frames:
        center = origin + frame
        ranges.append((max(2, center - 40), min(replay_length, center + 32)))
    merged = []
    for first, last in sorted(ranges):
        if merged and first <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(last, merged[-1][1]))
        else:
            merged.append((first, last))
    return merged


def _active_scene_workspace_scope(args: argparse.Namespace, captures: Path):
    """Use a private retained workspace when its invocation owns one."""
    attributes = getattr(args, "__dict__", None)
    configured = attributes.get("configuration_work_directory") if isinstance(attributes, dict) else None
    if configured is None:
        return tempfile.TemporaryDirectory(prefix="glueyneo-active-scene-")
    if not isinstance(configured, (str, Path)):
        raise SmokeBlocked("workspace", "active scene configuration workspace is invalid")
    work = Path(configured)
    try:
        capture_root = captures.resolve(strict=True)
        if (not work.is_absolute() or work.resolve(strict=False) != work or
                work.name != "work" or capture_root.name != "captures" or
                work.parent != capture_root.parent or work.exists() or work.is_symlink()):
            raise SmokeBlocked("workspace", "active scene configuration workspace is invalid")
        work.mkdir(mode=0o700)
        if (work.is_symlink() or not work.is_dir() or
                work.resolve(strict=True) != work):
            raise SmokeBlocked("workspace", "active scene configuration workspace is invalid")
    except SmokeBlocked:
        raise
    except (OSError, RuntimeError, ValueError) as error:
        raise SmokeBlocked(
            "workspace", "active scene configuration workspace is unavailable") from error
    return contextlib.nullcontext(work.as_posix())


def run_mvs_active_scene(args: argparse.Namespace, schedule: dict[str, object], *,
                         invocation_id: str,
                         audio_control: str | None = None,
                         input_replay: dict | None = None) -> dict[str, object]:
    """Retain a private reason when active-scene preflight blocks before launch."""
    try:
        return _run_mvs_active_scene_impl(args, schedule, invocation_id=invocation_id,
                                          audio_control=audio_control, input_replay=input_replay)
    except SmokeBlocked as error:
        diagnostic=getattr(error,"diagnostic",None)
        if not isinstance(diagnostic,dict):
            diagnostic={}
        error.diagnostic={**diagnostic,"status":"incomplete","stage":error.stage,
                          "failure_reason":str(error)[:256],"invocation_id":invocation_id,
                          "observations":diagnostic.get("observations",[]),
                          "captures":diagnostic.get("captures",[]),
                          "observed_events":diagnostic.get("observed_events",[])}
        raise


def bind_manual_gameplay_capture(before, after, *, invocation_id, capture_sha256):
    """Full history supports variable input; no semantic or exact-phase claim."""
    _validated_observation_records(before, invocation_id)
    _validated_observation_records(after, invocation_id)
    if after[:len(before)] != before:
        raise SmokeBlocked("observations", "manual capture history prefix changed")
    earlier = [r for r in before if r["event_kind"] == "V"]
    later = [r for r in after[len(before):] if r["event_kind"] == "V"]
    if not earlier or not later or re.fullmatch(r"[0-9a-f]{64}", capture_sha256) is None:
        raise SmokeBlocked("observations", "manual capture lacks progressing endpoints")
    lo, hi = earlier[-1]["successful_video_sequence"], later[-1]["successful_video_sequence"]
    if not 0 < hi - lo <= 64:
        raise SmokeBlocked("observations", "manual capture interval exceeded")
    masks = sorted({r["sampled_mask"] for r in after
                    if lo <= r["successful_video_sequence"] <= hi and r["event_kind"] in ("S", "V")})
    return dict(manual_capture_policy="manual_full_history_interval_v1",
        capture_sha256=capture_sha256, successful_video_interval=[lo, hi],
        sampled_masks=masks, before_record_count=len(before), after_record_count=len(after),
        exact_frame="unknown", invocation_id=invocation_id)


def request_manual_gameplay_screenshot(collector, directory, timeout, *, post_transition):
    """Actual screenshot, any progressing input mask, immutable byte ownership."""
    before = collector.drain(); prior = screenshot_snapshot(directory)
    deadline = time.monotonic() + timeout
    post_transition(SCREENSHOT_KEY_CODE, True)
    try:
        while True:
            after = collector.drain()
            fresh = select_active_scene_png(directory, prior)
            if fresh is not None and any(r["event_kind"] == "V" for r in after[len(before):]):
                path, sha = fresh
                return path, bind_manual_gameplay_capture(before, after,
                    invocation_id=collector.invocation_id, capture_sha256=sha)
            if frontend_exited(collector.process) or time.monotonic() >= deadline:
                raise SmokeBlocked("video", "manual screenshot unavailable")
            time.sleep(.005)
    finally:
        post_transition(SCREENSHOT_KEY_CODE, False)


def _manual_from_boot(collector, keys, captures, total, targets, remaining, handoff):
    """Human owns Coin/Start and all gameplay input from the first callback."""
    collector.expected_mask = None
    handoff(0)
    while True:
        records = collector.drain()
        if len(records) > 250:
            raise SmokeBlocked("observations", "manual boot record budget")
        ready = [r for r in records if r["event_kind"] == "R"]
        started = [r for r in records if r["event_kind"] == "P"]
        if ready and started:
            origin = started[0]["successful_video_sequence"]
            result = _manual_active_window(collector, keys, captures, origin,
                total, targets, remaining, lambda _origin: None, from_boot=True)
            result["active_origin_video_sequence"] = origin
            result["manual_boot_policy"] = "human_coin_start_from_boot_v1"
            return result
        if frontend_exited(collector.process):
            raise SmokeBlocked("unload", "manual boot exited before actual readiness/start")
        time.sleep(min(.005, remaining()))


def _manual_active_window(collector, keys, captures, origin, total, targets, remaining, handoff, *, from_boot=False):
    """Owned live human window; only screenshot hotkeys after explicit handoff.

    This lane never interprets the scripted schedule as human input evidence.
    Thirty-two changes and the existing source cap are fail-closed resource limits.
    """
    if total > 1800 or len(targets) != 3 or not callable(handoff):
        raise SmokeBlocked("input", "manual window requires <=1800 frames and three captures")
    if not from_boot:
        keys.release_all()
    before = collector.drain()
    if len(before) > 47:
        raise SmokeBlocked("observations", "manual preactive record budget")
    collector.expected_mask = None
    begin = 1 if from_boot else len(before)
    original_drain = collector.drain
    def bounded_drain():
        records = original_drain()
        if (len(records) > 250 or
            sum(r["event_kind"] == "S" for r in records[begin:]) > 32 or
            any(r["successful_video_sequence"] > origin + total + 128 for r in records[begin:])):
            raise SmokeBlocked("observations", "manual observation/input/horizon budget")
        return records
    collector.drain = bounded_drain
    try:
        handoff(origin)
        result = {"input_mode": "manual", "handoff_record_count": begin, "captures": []}
        pending = iter(targets); target = next(pending, None)
        while True:
            records = collector.drain()
            if len(records) > 250 or sum(r["event_kind"] == "S" for r in records[begin:]) > 32:
                raise SmokeBlocked("observations", "manual observation/input budget")
            videos = [r for r in records if r["event_kind"] == "V"]
            if not videos:
                raise SmokeBlocked("observations", "manual video missing")
            video = videos[-1]
            if target is not None and video["successful_video_sequence"] >= origin + target:
                path, binding = request_manual_gameplay_screenshot(collector, captures,
                    min(8.0, remaining()), post_transition=keys.post_key)
                result["captures"].append(dict(path=path.as_posix(), sha256=binding["capture_sha256"],
                                               target_frame=target, **binding))
                target = next(pending, None)
            if video["successful_video_sequence"] >= origin + total:
                if target is not None:
                    raise SmokeBlocked("observations", "manual window incomplete or unreleased")
                break
            if frontend_exited(collector.process):
                raise SmokeBlocked("unload", "manual window exited before horizon")
            time.sleep(min(.005, remaining()))
        result["close_record_count"] = len(collector.drain())
        return result
    finally:
        collector.drain = original_drain


def _active_scene_observation_burst_start(capture_frames: list[int]) -> int | None:
    """Return the bounded pre-capture observation burst start, if captures exist."""
    if not capture_frames:
        return None
    return max(0, capture_frames[0] - 40)


def _wait_for_input_sample(collector: MVSObservationCollector, mask: int,
                           after_sequence: int, remaining) -> dict[str, object]:
    while True:
        records = collector.drain()
        matches = [record for record in records if record["event_kind"] == "S" and
                   record["sample_sequence"] > after_sequence and
                   record["sampled_mask"] == mask]
        if matches:
            return matches[0]
        time.sleep(min(0.005, remaining()))


def _process_local_active_dense_ranges(events: list[tuple[int, int]],
                                       capture_frames: list[int],
                                       active_frames: int) -> list[tuple[int, int]]:
    """Request dense observations around events, captures, and the terminal row."""
    ranges: list[tuple[int, int]] = []
    for target, _mask in events:
        center = target + 2  # BSV record index: bootstrap row plus target+1 sample.
        ranges.append((max(2, center - 2), min(active_frames + 1, center + 2)))
    for target in capture_frames:
        center = target + 1  # BSV record index for the target callback.
        ranges.append((max(2, center - 40), min(active_frames + 1, center + 32)))
    ranges.append((active_frames + 1, active_frames + 1))
    merged: list[tuple[int, int]] = []
    for first, last in sorted(ranges):
        if first <= last:
            if merged and first <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], last))
            else:
                merged.append((first, last))
    return merged or [(2, 2)]


def _run_process_local_startup(collector: MVSObservationCollector,
                               owner: OwnedActiveSceneInput,
                               ready: dict[str, object],
                               schedule: dict[str, object], events: list[tuple[int, int]],
                               targets: list[int], remaining) -> tuple[int, int, list[int]]:
    """Apply the R/Coin/R+600/Start/P contract and freeze its neutral origin."""
    ready_video = ready["successful_video_sequence"]
    ready_sample = ready["sample_sequence"]
    coin_masks = compile_process_local_startup_hold_masks(
        1, schedule["active_frames"])
    collector.expect_mask(1)
    owner.play(coin_masks, dense_ranges=[(2, 12)])
    coin_sample = _wait_for_input_sample(collector, 1, ready_sample, remaining)
    # Keep Coin held until the same observed +8-video threshold as the
    # keyboard path. The first actual Coin sample is the transition origin.
    coin_records = collector.wait_for_video(ready_video + 1, 1, remaining(),
                                             accept_historical_match=True)
    coin_videos = [record for record in coin_records if record["event_kind"] == "V" and
                   record["successful_video_sequence"] >= ready_video + 1 and
                   record["sampled_mask"] == 1]
    if not coin_videos:
        raise SmokeBlocked("observations", "process-local Coin sample lacks a post-R video")
    coin_video = coin_videos[0]["successful_video_sequence"]
    coin_end = coin_video + 8
    collector.wait_for_video(coin_end, 1, remaining(),
                             accept_historical_match=True)
    collector.expect_mask(0)
    owner.halt()
    _wait_for_input_sample(collector, 0, coin_sample["sample_sequence"], remaining)
    collector.wait_for_video(coin_end + 1, 0, remaining(),
                             accept_historical_match=True)
    collector.wait_for_video(ready_video + 600, 0, remaining(),
                             accept_historical_match=True)

    start_masks = compile_process_local_startup_hold_masks(
        2, schedule["active_frames"])
    collector.expect_mask(2)
    owner.play(start_masks, dense_ranges=[(2, 2)])
    start = None
    while start is None:
        records = collector.drain()
        starts = [record for record in records if record["event_kind"] == "P"]
        if starts:
            start = starts[0]
        else:
            time.sleep(min(0.005, remaining()))
    if start["sampled_mask"] != 2:
        raise SmokeBlocked("observations", "process-local P1 start lacks sampled Start")
    # Stop the guest while Start is still held. Preparing and acknowledging the
    # 936 KB active replay can take host time; those paused host operations must
    # not consume any of the frozen relative guest frames.
    owner.send("PAUSE_TOGGLE")
    paused_video = _wait_for_private_paused_mvs_frontend(owner, collector)
    collector.expect_mask(0)
    owner.halt()
    frames_before_neutral_step = owner.completed_core_frame_count()
    owner.send("FRAMEADVANCE")
    stepped_rows = wait_for_private_frontend_frame_rows(
        owner.process_log, owner.process, frames_before_neutral_step + 1,
        owner.deadline)
    if len(stepped_rows) != frames_before_neutral_step + 1:
        raise SmokeBlocked(
            "observations", "paused neutral origin advanced more than one core frame")
    release_records = collector.wait_for_video(
        paused_video + 1, 0, remaining())
    origins = [record for record in release_records if record["event_kind"] == "V" and
               record["successful_video_sequence"] > paused_video and
               record["sampled_mask"] == 0]
    if not origins:
        raise SmokeBlocked("observations", "process-local Start release lacks its neutral origin")
    origin = origins[0]
    if not any(record["event_kind"] == "S" and
               record["sample_sequence"] == origin["sample_sequence"] and
               record["sampled_mask"] == 0 for record in release_records):
        raise SmokeBlocked(
            "observations", "paused neutral origin lacks its matching sampled input")
    active_masks = compile_active_scene_callback_masks(events, schedule["active_frames"])
    expected = active_scene_expected_mask_changes(
        origin["sample_sequence"], active_masks)
    collector.expect_mask_schedule(expected, exact_changes=True)
    frames_before_registration = owner.completed_core_frame_count()
    active_replay = owner.play(
        active_masks,
        dense_ranges=_process_local_active_dense_ranges(
            events, targets, schedule["active_frames"]))
    if owner.completed_core_frame_count() != frames_before_registration:
        raise SmokeBlocked(
            "observations", "guest advanced while registering the frozen active replay")
    owner.send("PAUSE_TOGGLE")
    return origin["successful_video_sequence"], origin["sample_sequence"], active_masks


def _wait_for_active_event_video(collector: MVSObservationCollector, mask: int,
                                 lower: int, upper: int, remaining) -> dict[str, object]:
    if type(lower) is not int or type(upper) is not int or not 1 <= lower <= upper:
        raise SmokeBlocked("observations", "invalid process-local event video bounds")
    while True:
        records = collector.drain()
        matches = [record for record in records if record["event_kind"] == "V" and
                   lower <= record["successful_video_sequence"] <= upper and
                   record["sampled_mask"] == mask]
        if matches:
            return matches[0]
        videos = [record for record in records if record["event_kind"] == "V"]
        if videos and videos[-1]["successful_video_sequence"] > upper:
            raise SmokeBlocked("observations", "process-local event missed its bounded video window")
        time.sleep(min(0.005, remaining()))


def _process_local_route_supported(content_route: object,
                                   process_local_input: object) -> bool:
    """Admit the self-contained gnmv bundle alongside the selected ZIP route."""
    return (content_route, process_local_input) in (("zip", True), ("gnmv", True))


def _run_mvs_active_scene_impl(args: argparse.Namespace, schedule: dict[str, object], *,
                               invocation_id: str, manual_handoff=None,
                               audio_control: str | None = None,
                               input_replay: dict | None = None) -> dict[str, object]:
    """Run one private owned frontend case; completion is never scene acceptance.

    schedule={"events": [[relative_video, complete_mask], ...],
              "capture_frames": [nominal_video, ...], "active_frames": N}.
    Relative videos begin at the first observed neutral callback after P1 start.
    Captures carry conservative intervals and actual observed transition times.
    All output here is PRIVATE; the qualification caller projects finite status.
    """
    executable, core, content, identity = validate_inputs(args)
    content_route = identity.get("content_route")
    if content_route not in ("gnmv", "zip"):
        candidate_route = getattr(args, "content_route", "gnmv")
        content_route = candidate_route if candidate_route in ("gnmv", "zip") else "gnmv"
    comparison_bundle = (Path(args.comparison_bundle).resolve()
                         if content_route == "zip" else content)
    if identity.get("content_kind") != "selected-mvs":
        raise SmokeBlocked("input", "active scene requires selected MVS content")
    process_local_input = getattr(args, "process_local_input", False)
    if (type(process_local_input) is not bool or
            (process_local_input and
             not _process_local_route_supported(content_route, process_local_input))):
        raise SmokeBlocked("input", "process-local active input requires a supported selected route")
    activate_owned_pid = getattr(args, "activate_owned_pid", False) is True
    if activate_owned_pid and not process_local_input:
        raise SmokeBlocked("activation", "owned-PID assistance requires process-local ZIP input")
    if process_local_input and sys.version_info < (3, 11):
        raise SmokeBlocked("launch", "process-local active frontend requires Python 3.11 or newer")
    if process_local_input and manual_handoff is not None:
        raise SmokeBlocked("input", "manual handoff cannot share the process-local input route")
    if not isinstance(schedule, dict) or set(schedule) != {"events", "capture_frames", "active_frames"}:
        raise SmokeBlocked("input", "invalid active scene schedule")
    total, events, targets = schedule["active_frames"], schedule["events"], schedule["capture_frames"]
    zip_audio_only = content_route == "zip" and audio_control is not None and not targets
    if (type(total) is not int or not 1 <= total <= 3600 or not isinstance(events, list)
            or not isinstance(targets, list) or
            not (1 <= len(targets) <= 6 or zip_audio_only) or len(events) > 64
            or any(type(frame) is not int or not 0 <= frame <= total for frame in targets)
            or targets != sorted(set(targets))):
        raise SmokeBlocked("input", "invalid active scene bounds")
    if zip_audio_only and not events:
        raise SmokeBlocked("input", "audio-only replay requires a bounded input event anchor")
    previous = -1
    for event in events:
        if (not isinstance(event, (list, tuple)) or len(event) != 2
                or type(event[0]) is not int or not previous < event[0] <= total
                or type(event[1]) is not int or not 0 <= event[1] <= 1023):
            raise SmokeBlocked("input", "invalid active scene event")
        previous = event[0]
    if process_local_input and any(frame >= total for frame, _mask in events):
        raise SmokeBlocked("input", "process-local event has no post-target sample inside the frozen horizon")
    if type(args.timeout) not in (int, float) or not 0 < args.timeout <= 120:
        raise SmokeBlocked("input", "invalid frontend invocation timeout")
    if audio_control is not None and audio_control not in ("normal", "muted", "disabled"):
        raise SmokeBlocked("audio-route", "unsupported audio route control")
    captures = Path(args.capture_dir).resolve()
    captures.mkdir(parents=True, exist_ok=True)
    if any(captures.iterdir()):
        raise SmokeBlocked("input", "active scene capture directory is not fresh")
    deadline = time.monotonic() + args.timeout
    def remaining():
        value = deadline - time.monotonic()
        if value <= 0:
            raise SmokeBlocked("observations", "active scene invocation timed out")
        return value
    with _active_scene_workspace_scope(args, captures) as temporary:
        work = Path(temporary)
        system_directory = work
        savestates = work / "savestates" if process_local_input else None
        if savestates is not None:
            try:
                savestates.mkdir(mode=0o700)
            except OSError as error:
                raise SmokeBlocked("workspace", "private active-scene savestate directory is unavailable") from error
        system_bios_sha256 = None
        if content_route == "zip":
            system_directory, _bios_copy, copied_bios_sha256 = prepare_zip_frontend_inputs(
                work, content, Path(args.system_bios))
            system_bios_sha256 = copied_bios_sha256
            if copied_bios_sha256 != sha256(Path(args.system_bios)):
                raise SmokeBlocked("identity", "explicit system BIOS changed before frontend launch")
        config = write_frontend_config(work, captures, direct_log=True,
                                       system_directory=system_directory,
                                       savestates=savestates,
                                       process_local_input=process_local_input)
        # Bind the exact launch bytes; frontend exit must not replace this small
        # explicit contract with a serialized defaults/runtime configuration.
        with config.open("a", encoding="utf-8") as configuration:
            configuration.write('config_save_on_exit = "false"\n')
            if manual_handoff is not None or audio_control is not None:
                if not process_local_input:
                    configuration.write('quit_press_twice = "false"\nthreaded_data_runloop_enable = "false"\n')
                configuration.write('input_exit_emulator = "escape"\n')
            if audio_control is not None:
                configuration.write('record_driver = "wav"\n')
                configuration.write(f'recording_output_directory = "{captures / "recordings"}"\n')
                configuration.write(f'recording_config_directory = "{work}"\n')
                (captures / "recordings").mkdir()
                configuration.write('audio_enable = "false"\n' if audio_control == "disabled"
                                    else 'audio_enable = "true"\n')
                configuration.write('audio_mute_enable = "true"\n' if audio_control == "muted"
                                    else 'audio_mute_enable = "false"\n')
        launch_configuration = config.read_bytes()
        if not validate_active_config_destinations(
                launch_configuration.decode("utf-8"), work, captures,
                savestates=savestates,
                system_directory=system_directory,
                process_local_input=process_local_input):
            raise SmokeBlocked("identity", "active scene configuration destinations invalid")
        launch_configuration_sha256 = hashlib.sha256(launch_configuration).hexdigest()
        log, process_log = work / "retroarch.log", work / "process-output.log"
        # File logging is disabled for this active-only lane; retain an explicit
        # empty placeholder alongside the live stderr stream for local diagnosis.
        log.touch()
        # Total frontend safety cap is separate from the requested active
        # horizon and host deadline; capture intervals remain explicitly bounded.
        command = [str(executable), "--verbose", "--max-frames=8192", "--no-patch",
                   "--sram-mode=noload-nosave", "--config", str(config), "-L", str(core), str(content)]
        audio_path = None
        audio_started_ns = None
        if audio_control is not None:
            audio_path = captures / "frontend-audio-callback.wav"
            if audio_path.exists() or audio_path.is_symlink():
                raise SmokeBlocked("audio-capture", "frontend audio capture destination is not fresh")
            command.extend(("--record", str(audio_path)))
        replay_masks = None
        replay_events: list[dict[str, int]] = []
        replay_events_by_target: dict[int, dict[str, int]] = {}
        reply_log = work / "process-stdout-replies.log"
        if input_replay is not None:
            if manual_handoff is not None or audio_control is None:
                raise SmokeBlocked("input-replay", "replay requires bounded automated audio control")
            replay_masks = input_replay["masks"]
            replay_origin = input_replay["origin"]
            if (type(replay_origin) is not int or not 1 <= replay_origin < 8192 or
                    not isinstance(replay_masks, list) or len(replay_masks) != replay_origin + total):
                raise SmokeBlocked("input-replay", "invalid replay origin or horizon")
            candidate_events = input_replay.get("events")
            event_fields = {"target_frame", "mask", "sample_sequence", "successful_video_sequence"}
            previous_video = replay_origin
            if not isinstance(candidate_events, list) or len(candidate_events) != len(events):
                raise SmokeBlocked("input-replay", "invalid replay event bindings")
            for (frame, _mask), candidate in zip(events, candidate_events):
                if (not isinstance(candidate, dict) or set(candidate) != event_fields or
                        type(candidate["target_frame"]) is not int or candidate["target_frame"] != frame or
                        type(candidate["mask"]) is not int or not 0 <= candidate["mask"] <= 1023 or
                        type(candidate["sample_sequence"]) is not int or
                        not 1 <= candidate["sample_sequence"] <= len(replay_masks) or
                        type(candidate["successful_video_sequence"]) is not int or
                        not max(previous_video + 1, replay_origin + frame) <=
                        candidate["successful_video_sequence"] <= replay_origin + frame + 64 or
                        replay_masks[candidate["sample_sequence"] - 1] != candidate["mask"]):
                    raise SmokeBlocked("input-replay", "invalid replay event binding")
                row = dict(candidate)
                replay_events.append(row)
                replay_events_by_target[frame] = row
                previous_video = candidate["successful_video_sequence"]
            replay_path = work / "input-only.bsv"
            dense_ranges = _bounded_replay_dense_ranges(
                replay_events, origin=replay_origin, replay_length=len(replay_masks),
                capture_frames=targets)
            replay_bytes = mvs_input_replay_bytes(replay_masks + [0] * min(128, 8192-len(replay_masks)),
                                                 dense_ranges=dense_ranges)
            replay_path.write_bytes(replay_bytes)
            command.extend(("--play-replay", str(replay_path)))
        process = None
        memory_sampler = None
        process_local_owner: OwnedActiveSceneInput | None = None
        stdout_sink: BoundedFrontendStdout | None = None
        collector = MVSObservationCollector(None, process_log, invocation_id)
        if manual_handoff is None and replay_masks is None:
            collector.expect_mask(0)
        result: dict[str, object] = dict(status="incomplete", invocation_id=invocation_id,
                                         identity=identity, captures=[], observed_events=[],
                                         frontend_log_source="owned-process-stderr",
                                         process_local_input=process_local_input)
        if process_local_input:
            result["identity"] = {**identity,
                                   "input_mapping": "two-port RetroPad masks from pinned input-only BSV1",
                                   "control": "owned stdin commands and process-local BSV; no OS keyboard or network command interface"}
        if not process_local_input:
            preflight_keyboard_posting()
        with process_log.open("wb") as stream, BoundedFrontendLog(stream) as log_sink:
            collector.log_guard = log_sink
            refuse_stacked_launch()
            primary_error = None
            reply_stream = reply_log.open("wb") if process_local_input else None
            if reply_stream is not None:
                stdout_sink = BoundedFrontendStdout(reply_stream)
                stdout_sink.__enter__()
                collector.stdout_guard = stdout_sink

            def stop_memory_sampling() -> None:
                if memory_sampler is None or "process_memory" in result:
                    return
                result["process_memory"] = memory_sampler.stop()
                diagnostic = getattr(primary_error, "diagnostic", None)
                if isinstance(diagnostic, dict):
                    diagnostic["process_memory"] = result["process_memory"]

            try:
                with launch_window():
                    try:
                        # RA v1.22.2 verbosity.c:287-326 mirrors macOS log lines
                        # to buffered stdout and flushed stderr. Combining them
                        # replays protocol records when stdout's buffer flushes.
                        # https://github.com/libretro/RetroArch/blob/v1.22.2/verbosity.c#L287
                        audio_started_ns = time.time_ns() if audio_control is not None else None
                        if process_local_input:
                            process = subprocess.Popen(
                                command, stdin=subprocess.PIPE, stdout=stdout_sink.writer,
                                stderr=log_sink.writer, start_new_session=False, process_group=0)
                            process._glueyneo_stdin_commands = True
                            process._glueyneo_command_trace = []
                            stdout_sink.close_writer()
                        else:
                            process = subprocess.Popen(command, stdout=subprocess.DEVNULL,
                                                       stderr=log_sink.writer,
                                                       start_new_session=True)
                    except OSError as error:
                        raise SmokeBlocked("launch", "pinned active scene frontend could not be started") from error
                    finally:
                        log_sink.close_writer()
                    try:
                        record_child_pid(getattr(args, "child_pid_file", None), process)
                    except OSError as error:
                        raise SmokeBlocked("pid-record", "active scene child PID could not be recorded") from error
                collector.process = process
                if process_local_input:
                    if savestates is None:
                        raise SmokeBlocked("workspace", "process-local savestate directory is unavailable")
                    process_local_owner = OwnedActiveSceneInput(
                        process, process_log, reply_log,
                        savestates / f"{content.stem}.replay0",
                        savestates / f"{content.stem}.state", deadline)
                memory_sampler = OwnedProcessRssSampler(
                    process, invocation_id=invocation_id)
                memory_sampler.start()
                def wait_event(kind):
                    while True:
                        records = collector.drain()
                        found = [record for record in records if record["event_kind"] == kind]
                        if found:
                            return found[0]
                        time.sleep(min(0.005, remaining()))
                def latest_video(records):
                    videos = [record for record in records if record["event_kind"] == "V"]
                    if not videos:
                        raise SmokeBlocked("observations", "missing successful callback video")
                    return videos[-1]
                key_context = contextlib.nullcontext(None) if process_local_input else HeldMVSKeys(process)
                with key_context as keys:
                    if manual_handoff is not None:
                        focus_owned_frontend(process)
                        result.update(_manual_from_boot(collector, keys, captures,
                            total, targets, remaining, manual_handoff))
                    else:
                        def transition(mask):
                            collector.drain()
                            if not (process_local_input and replay_masks is None):
                                collector.expect_mask(mask)
                                keys.set_mask(mask)
                        # A background RetroArch process can emit one video callback,
                        # then stop advancing before the game reaches readiness. Activate
                        # only this owned process as soon as its window has rendered.
                        wait_event("V")
                        if activate_owned_pid:
                            confirmed = activate_owned_frontend_pid(process)
                            result["owned_pid_activation"] = {
                                "method": "native AppKit activation with owned-PID readback",
                                "confirmed": confirmed,
                            }
                            if not confirmed:
                                raise SmokeBlocked(
                                    "activation", "owned-PID activation could not be confirmed")
                        if process_local_input and replay_masks is not None:
                            process_local_owner.verify_runtime_state_path()
                        if replay_masks is None:
                            if process_local_input:
                                ready = wait_event("R")
                                origin, origin_sample, process_local_masks = _run_process_local_startup(
                                    collector, process_local_owner, ready,
                                    {"active_frames": total}, events, targets, remaining)
                                result["active_origin_sample_sequence"] = origin_sample
                                result["process_local_active_schedule"] = {
                                    "policy": "frozen_target_plus_one_sample_bsv1",
                                    "callback_count": len(process_local_masks) - 1,
                                    "masks_sha256": hashlib.sha256(
                                        struct.pack("<" + "H" * len(process_local_masks),
                                                    *process_local_masks)).hexdigest(),
                                    "bsv_sha256": process_local_owner.replay_sha256,
                                }
                            else:
                                focus_owned_frontend(process)
                                ready = wait_event("R")
                                ready_video = ready["successful_video_sequence"]
                                transition(1)
                                coin = latest_video(collector.wait_for_video(ready_video + 1, 1, remaining()))
                                collector.wait_for_video(coin["successful_video_sequence"] + 8, 1, remaining())
                                transition(0)
                                collector.wait_for_video(ready_video + 600, 0, remaining())
                                transition(2)
                                start = wait_event("P")
                                if start["sampled_mask"] != 2:
                                    raise SmokeBlocked("observations", "P1 start lacks requested sampled input")
                                transition(0)
                                origin = latest_video(collector.wait_for_video(
                                    start["successful_video_sequence"] + 1, 0, remaining()))[
                                        "successful_video_sequence"]
                        else:
                            start = wait_event("P")
                            origin = replay_origin
                            if start["sampled_mask"] != 2 or start["successful_video_sequence"] >= origin:
                                raise SmokeBlocked("input-replay", "replay start differs from reference")
                            collector.wait_for_video(origin, 0, remaining(),
                                                     accept_historical_match=True)
                        result["active_origin_video_sequence"] = origin
                        mask = 0
                        timeline = [(frame, 0, value) for frame, value in events]
                        timeline += [(frame, 1, None) for frame in targets]
                        # Ordinary observation checkpoints may lag by 31 callbacks;
                        # dense observations are needed around visual captures only.
                        # Audio-only traces retain per-frame audio rows and the input
                        # transition records; a long video burst would exhaust the
                        # bounded event log before the later sound windows.
                        burst_start = _active_scene_observation_burst_start(targets)
                        if burst_start is not None:
                            timeline.append((burst_start, -1, None))
                        last_replay_event_video = origin
                        for frame, kind, value in sorted(timeline):
                            replay_event = (replay_events_by_target.get(frame)
                                            if replay_masks is not None and kind == 0 else None)
                            wait_target = (replay_event["successful_video_sequence"]
                                           if replay_event is not None else max(1, origin + frame))
                            wait_mask = (replay_event["mask"] if replay_event is not None else
                                         replay_masks[min(len(replay_masks), origin + frame)-1]
                                         if replay_masks is not None else mask)
                            records = collector.wait_for_video(
                                wait_target, wait_mask, remaining(),
                                accept_historical_match=(replay_masks is not None or
                                                         process_local_input))
                            if kind == -1:
                                if replay_masks is None and not process_local_input:
                                    keys.set_observation_burst(True)
                            elif kind == 0:
                                before_video = latest_video(records)["successful_video_sequence"]
                                if process_local_input and replay_masks is None:
                                    observed = _wait_for_active_event_video(
                                        collector, value,
                                        max(last_replay_event_video + 1, origin + frame),
                                        origin + frame + 64, remaining)
                                    last_replay_event_video = observed["successful_video_sequence"]
                                elif replay_masks is None:
                                    transition(value)
                                    observed = latest_video(collector.wait_for_video(before_video + 1, value, remaining()))
                                else:
                                    lower = max(last_replay_event_video + 1, origin + frame)
                                    upper = origin + frame + 64
                                    observed = _matching_replay_event_video(
                                        records, replay_event, lower=lower, upper=upper)
                                    if observed is None:
                                        raise SmokeBlocked(
                                            "input-replay", "replayed event lacks a bounded matching video")
                                    last_replay_event_video = observed["successful_video_sequence"]
                                result["observed_events"].append(dict(target_frame=frame, mask=value,
                                    sample_sequence=observed["sample_sequence"],
                                    successful_video_sequence=observed["successful_video_sequence"]))
                                if replay_masks is not None:
                                    result["observed_events"][-1]["mask"] = observed["sampled_mask"]
                                mask = value
                            else:
                                screenshot_kwargs = ({"request_command":
                                                      process_local_owner.request_screenshot}
                                                     if process_local_input else
                                                     {"post_transition": keys.post_key})
                                path, binding = request_active_scene_screenshot(
                                    collector, captures, mask,
                                    min(10.0, remaining()), **screenshot_kwargs)
                                result["captures"].append(dict(target_frame=frame, path=path.as_posix(),
                                    sha256=binding["capture_sha256"], **binding))
                                if frame == targets[-1] and replay_masks is None and not process_local_input:
                                    keys.set_observation_burst(False)
                        collector.wait_for_video(origin + total, mask, remaining(),
                                                 accept_historical_match=process_local_input)
                    if process_local_input and replay_masks is None:
                        collector.complete_mask_schedule(origin_sample + total)
                    result["observations"] = collector.drain()
                    if replay_masks is not None:
                        if sampled_mvs_masks(result, len(replay_masks)) != replay_masks:
                            raise SmokeBlocked("input-replay", "actual sampled input differs from replay")
                        result["input_replay"] = dict(policy="pinned_bsv1_input_only", state_bytes=0,
                            neutral_bootstrap_frames=1,
                            sha256=hashlib.sha256(replay_bytes).hexdigest(), frames=len(replay_masks),
                            events=replay_events,
                            sampled_masks_sha256=hashlib.sha256(struct.pack("<" + "H" * len(replay_masks), *replay_masks)).hexdigest())
                    if audio_control is not None:
                        if not process_local_input:
                            keys.set_mask(0)
                            stop_owned_frontend_recording(process, keys, min(8.0, remaining()))
                if process_local_input:
                    code = process_local_owner.quit(min(8.0, remaining()))
                    quit_ok = code == 0
                else:
                    quit_ok = request_frontend_quit(identity["bundle_id"], process, min(8.0, remaining()))
                    code = frontend_returncode(process)
                result["frontend_exit_code"] = code
                if not quit_ok or code != 0:
                    raise SmokeBlocked("unload", "active scene frontend did not exit cleanly")
                if process_local_input:
                    stdout_sink.finish()
                    stdout_sink.check()
                    reply_bytes = read_private_regular_file(
                        reply_log, FRONTEND_STDOUT_REPLY_LIMIT)
                    result["process_local_commands"] = {
                        "requests": list(process_local_owner.requests),
                        "stdout_acknowledgements": list(process_local_owner.replies),
                        "stdout_reply_bytes": len(reply_bytes),
                        "stdout_reply_sha256": hashlib.sha256(reply_bytes).hexdigest(),
                        "runtime_state_path_confirmed": str(process_local_owner.verify_runtime_state_path().relative_to(work)),
                    }
                try:
                    with config.open("rb") as configuration:
                        unchanged = configuration.read(len(launch_configuration) + 1) == launch_configuration
                except OSError as error:
                    raise SmokeBlocked("identity", "active scene launch configuration unavailable") from error
                if not unchanged:
                    raise SmokeBlocked("identity", "active scene launch configuration changed")
                if audio_control is not None and audio_path is not None and audio_started_ns is not None:
                    finished_ns = time.time_ns()
                    try:
                        audio_receipt = select_frontend_audio_recording(
                            captures, started_ns=audio_started_ns, finished_ns=finished_ns)
                    except SmokeBlocked as error:
                        detail = str(error).lower()
                        reason = ("silent" if "silent" in detail else
                                  "missing" if "missing" in detail else "invalid")
                        audio_receipt = {"status": "unavailable" if reason == "missing" else "fail",
                                         "stage": "frontend_libretro_audio_callback_pre_flush",
                                         "reason": reason,
                                         "format": "pcm_s16le_interleaved_stereo"}
                    try:
                        route_receipt = parse_frontend_audio_route(process_log, control=audio_control)
                    except SmokeBlocked:
                        route_receipt = {"status": "unknown", "control": audio_control,
                                         "driver": "unknown", "driver_initialized": False,
                                         "control_status": "unknown"}
                    try:
                        delivery_receipt = parse_frontend_audio_delivery(process_log)
                    except SmokeBlocked:
                        delivery_receipt = {"status": "unknown", "stage": "adapter_callback_return_totals"}
                    result["audio_evidence"] = {
                        "capture": audio_receipt,
                        "route": route_receipt,
                        "delivery": delivery_receipt,
                        "stage_source": "RetroArch v1.22.2 audio/audio_driver.c recorder-before-flush",
                    }
                    result["audio_recording_directory"] = captures.as_posix()
                # Full decompression/pixel validation happens after the owned
                # frontend exits, preserving the already bound capture intervals.
                for capture in result["captures"]:
                    path = Path(capture["path"])
                    if (decode_png(path)[:2] != (WIDTH, HEIGHT)
                            or sha256(path) != capture["sha256"]):
                        raise SmokeBlocked("video", "active scene capture failed full validation")
                video_sequences = [row["successful_video_sequence"] for row in result["observations"]
                                   if row.get("event_kind") == "V"]
                result.update(status="complete", configuration_text=launch_configuration.decode("utf-8"),
                              configuration_work_directory=work.as_posix(),
                              configuration_sha256=launch_configuration_sha256,
                              selected_bundle_sha256=sha256(comparison_bundle),
                              content_route=content_route,
                              frontend_content_sha256=sha256(content),
                              system_bios_sha256=system_bios_sha256,
                              frontend_command=command)
                if content_route == "zip":
                    result.update(system_directory_scope="isolated",
                                  adapter_frame_witness={
                                      "policy": "libretro_video_callback_v1",
                                      "video_sequences": video_sequences})
            except SmokeBlocked as error:
                primary_error = error
                diagnostic=getattr(error,"diagnostic",None)
                if not isinstance(diagnostic,dict):
                    diagnostic={}
                if "owned_pid_activation" in result:
                    diagnostic["owned_pid_activation"] = result["owned_pid_activation"]
                if process is not None and error.stage == "observations":
                    diagnostic["failure_process_readbacks"] = _active_scene_process_readbacks(process)
                error.diagnostic={**diagnostic,"status":"incomplete","stage":error.stage,
                                  "failure_reason":str(error)[:256],"invocation_id":invocation_id,
                                  "observations":diagnostic.get(
                                      "observations",[] if collector is None else collector.records),
                                  "captures":diagnostic.get("captures",result["captures"]),
                                  "observed_events":diagnostic.get(
                                      "observed_events",result["observed_events"])}
                raise
            except BaseException as error:
                primary_error = error
                raise
            finally:
                cleanup_failure = None
                try:
                    if process is not None:
                        try:
                            if getattr(process, "returncode", None) is None:
                                if process_local_owner is not None:
                                    process_local_owner.cleanup()
                                elif process_local_input:
                                    try:
                                        send_frontend_stdin_command(process, "QUIT")
                                        reap_frontend(process, 2.0)
                                    except SmokeBlocked:
                                        pass
                                else:
                                    request_frontend_quit(identity["bundle_id"], process, 2.0)
                        except Exception as error:
                            cleanup_failure = error
                        finally:
                            if process_local_owner is None:
                                kill_launched_group(process)
                finally:
                    try:
                        stop_memory_sampling()
                    finally:
                        log_sink.finish()
                        log_status, _, _ = retain_frontend_logs(log, process_log, stream, captures)
                        if stdout_sink is not None:
                            stdout_sink.finish()
                            if (reply_stream is not None and not reply_stream.closed and
                                    not stdout_sink.thread.is_alive()):
                                reply_stream.flush()
                                reply_stream.close()
                        try:
                            log_sink.check()
                            if stdout_sink is not None:
                                stdout_sink.check()
                            if log_status == "fail":
                                raise SmokeBlocked("observations", "frontend log retention budget or runtime failure")
                        except SmokeBlocked as output_error:
                            if primary_error is None and cleanup_failure is None:
                                raise
                            # Preserve the first fault, while retaining both
                            # cleanup and output failures as secondary evidence.
                            if cleanup_failure is not None and isinstance(cleanup_failure, SmokeBlocked):
                                diagnostic = cleanup_failure.diagnostic
                                if not isinstance(diagnostic, dict):
                                    diagnostic = {}
                                diagnostic["secondary_output_failure"] = str(output_error)[:256]
                                cleanup_failure.diagnostic = diagnostic
                            elif cleanup_failure is not None:
                                cleanup_failure.add_note(
                                    f"Secondary frontend output failure: {str(output_error)[:256]}")
                            elif isinstance(primary_error, SmokeBlocked):
                                primary_error.diagnostic["secondary_output_failure"] = str(output_error)[:256]
                if cleanup_failure is not None:
                    if primary_error is None:
                        raise cleanup_failure
                    detail = str(cleanup_failure)[:256]
                    if isinstance(primary_error, SmokeBlocked):
                        diagnostic = primary_error.diagnostic
                        if not isinstance(diagnostic, dict):
                            diagnostic = {}
                        diagnostic["secondary_cleanup_failure"] = detail
                        primary_error.diagnostic = diagnostic
                    else:
                        primary_error.add_note(f"Secondary frontend cleanup failure: {detail}")
        return result


def run_smoke(args: argparse.Namespace) -> dict[str, object]:
    executable, core, content, identity = validate_inputs(args)
    acceptance_mode = getattr(args, "acceptance", False) is True
    if acceptance_mode and identity["content_kind"] != "selected-mvs":
        raise SmokeBlocked("input", "acceptance requires selected MVS content")
    with tempfile.TemporaryDirectory(prefix="glueyneo-retroarch-") as temporary:
        work = Path(temporary)
        capture_value = getattr(args, "capture_dir", None) if acceptance_mode else None
        if capture_value is None:
            screenshots = work / "screenshots"
            screenshots.mkdir()
        else:
            screenshots = Path(capture_value).resolve()
            screenshots.mkdir(parents=True, exist_ok=False)
        config = write_frontend_config(work, screenshots, null_audio=True)
        log = work / "retroarch.log"
        process_log = work / "process-output.log"
        prior_crash_reports = crash_report_snapshot()
        started_at = time.time()
        with process_log.open("wb") as log_stream:
            refuse_stacked_launch()
            process = None
            outcome: dict[str, object] = {"observations": []}
            survived_before_screenshot = False
            title_status = "unknown"
            title_results: list[str] = []
            capture_geometry_ok = False
            frontend_exit_code: int | None = None
            try:
                with launch_window():
                    try:
                        frontend_command = [
                            str(executable), "--verbose", "--config", str(config),
                        ]
                        frontend_command.extend([
                            "-L", str(core), str(content),
                        ])
                        process = subprocess.Popen(
                            frontend_command,
                            stdout=log_stream,
                            stderr=subprocess.STDOUT,
                            start_new_session=True,
                        )
                    except OSError as error:
                        diagnostic = build_diagnostic(
                            stage="launch", return_code=None, survived_before_screenshot=False,
                            output=str(error), temporary_root=work,
                        )
                        raise SmokeBlocked(
                            "launch", "pinned RetroArch could not be started", diagnostic=diagnostic
                        ) from error
                    # Signals stay deferred around the PID record (T-04-66). A record failure is
                    # not a launch failure (G2WR-06): `process` is already assigned, so the outer
                    # cleanup still quits and reaps the started frontend. The outer handler
                    # builds the single diagnostic; the detail keeps the error class (G3IN-02).
                    try:
                        record_child_pid(getattr(args, "child_pid_file", None), process)
                    except OSError as error:
                        raise SmokeBlocked(
                            "pid-record",
                            f"child PID could not be recorded ({type(error).__name__})",
                        ) from error
                time.sleep(0.5)
                survived_before_screenshot = not frontend_exited(process)
                if acceptance_mode:
                    focus_frontend()
                    wait_for_mvs_video_checkpoint(process, log, args.timeout)
                    capture = request_screenshot(
                        process, screenshots, screenshot_snapshot(screenshots), args.timeout)
                    first_frame = decode_png(capture)
                    if first_frame[:2] != (WIDTH, HEIGHT):
                        raise SmokeBlocked(
                            "video", "selected MVS screenshot geometry is unsupported")
                    title_results.append(recognize_title_capture(capture))
                    title_status = title_recognition_outcome(title_results)
                    capture_geometry_ok = True
                    outcome["input_response"] = "not-classified"
                    outcome["frontend_capture_method"] = "software-screenshot-hotkey"
                    outcome["frontend_frame_boundary"] = "at-least-720-successful-video-frames"
                else:
                    first = request_screenshot(process, screenshots, {}, args.timeout)
                    first_frame = decode_png(first)
                first_marker = right_marker = None
                if acceptance_mode:
                    capture_geometry_ok = capture_geometry_ok and first_frame[:2] == (
                        WIDTH, HEIGHT)
                else:
                    time.sleep(0.25)
                    second = request_screenshot(process, screenshots,
                                                screenshot_snapshot(screenshots),
                                                args.timeout)
                    second_frame = decode_png(second)
                if not acceptance_mode and identity["content_kind"] == "public-fixture":
                    first_marker = find_marker(first_frame)
                    second_marker = find_marker(second_frame)
                    if second_marker != first_marker:
                        raise SmokeBlocked("input", "no-input control changed the guest marker")
                    inject_key(LEFT_KEY_CODE, hold=ARROW_HOLD_SECONDS)
                    time.sleep(0.25)
                    wrong_input = request_screenshot(
                        process, screenshots, screenshot_snapshot(screenshots), args.timeout
                    )
                    wrong_marker = find_marker(decode_png(wrong_input))
                    if wrong_marker != first_marker:
                        raise SmokeBlocked("input", "Left Arrow wrong-input control moved the guest marker")
                    inject_key(RIGHT_KEY_CODE, hold=ARROW_HOLD_SECONDS)
                    time.sleep(0.25)
                    third = request_screenshot(
                        process, screenshots, screenshot_snapshot(screenshots), args.timeout
                    )
                    right_marker = find_marker(decode_png(third))
                    if (right_marker[1] != first_marker[1] or right_marker[2] != first_marker[2]
                            or right_marker[0] <= first_marker[0]):
                        raise SmokeBlocked("input", "mapped Right Arrow did not move the guest marker right")
                    outcome["input_response"] = "observed"
                elif not acceptance_mode:
                    inject_key(RIGHT_KEY_CODE, hold=ARROW_HOLD_SECONDS)
                    request_screenshot(process, screenshots,
                                       screenshot_snapshot(screenshots), args.timeout)
                    outcome["input_response"] = "unknown"

                if not request_frontend_quit(identity["bundle_id"], process, args.timeout):
                    raise SmokeBlocked("unload", "RetroArch did not quit cleanly after loaded content")
                frontend_exit_code = frontend_returncode(process)
                if acceptance_mode and frontend_exit_code != 0:
                    raise SmokeBlocked("unload", "RetroArch did not exit successfully")
                outcome["observations"] = [
                    "RetroArch launched the requested core and content path",
                    ("frontend captured a screenshot through the software screenshot hotkey"
                     if acceptance_mode else "frontend produced bounded screenshots"),
                    ("RetroArch exited through its application quit path after capture"
                     if acceptance_mode else "RetroArch exited through its application quit path"),
                ]
                if not acceptance_mode:
                    outcome["observations"].insert(
                        2, "configured Right Arrow input was injected")
                if acceptance_mode:
                    outcome["observations"].append(
                        "selected MVS screenshot matched 320x224 software-video geometry")
                    outcome["observations"].append(
                        "selected MVS title recognition returned a finite local result")
                elif first_marker is not None and right_marker is not None:
                    outcome["observations"].extend([
                        "frontend screenshot contained the guest marker and black backdrop",
                        "repeated no-input screenshots retained the same marker position",
                        "configured Left Arrow wrong-input control did not move the marker",
                        "configured Right Arrow input moved the marker right",
                    ])
                    outcome["marker_before"] = list(first_marker)
                    outcome["marker_after_right"] = list(right_marker)
                else:
                    outcome["observations"].append("selected-game input response remains unclassified")
                outcome["frontend_unloaded"] = True
            except SmokeBlocked as error:
                if process is None:
                    raise
                return_code = frontend_returncode(process)
                crash_reason = (
                    wait_for_recent_crash_reason(started_at, prior_crash_reports)
                    if return_code is not None and return_code < 0
                    else find_recent_crash_reason(started_at, prior_crash_reports)
                )
                error.diagnostic = build_diagnostic(
                    stage=error.stage,
                    return_code=return_code,
                    survived_before_screenshot=survived_before_screenshot,
                    output=collect_frontend_output(process_log, log, work),
                    temporary_root=work,
                    crash_report=crash_reason,
                )
                raise
            finally:
                try:
                    if process is not None:
                        try:
                            request_frontend_quit(identity["bundle_id"], process, args.timeout)
                        finally:
                            kill_launched_group(process)
                finally:
                    frontend_log_status = "unknown"
                    frontend_log_paths: list[str] = []
                    frontend_log_hashes: list[str] = []
                    if acceptance_mode and capture_value is not None:
                        (frontend_log_status, frontend_log_paths,
                         frontend_log_hashes) = retain_frontend_logs(
                             log, process_log, log_stream, screenshots)
                    active_error = sys.exc_info()[1]
                    diagnostic = getattr(active_error, "diagnostic", None)
                    if isinstance(active_error, SmokeBlocked) and isinstance(diagnostic, dict):
                        diagnostic.update({
                            "frontend_log_status": frontend_log_status,
                            "frontend_log_paths": frontend_log_paths,
                            "frontend_log_sha256": frontend_log_hashes,
                        })
            actual_frontend = (
                frontend_acceptance_outcome(
                    exited_cleanly=(outcome.get("frontend_unloaded") is True and
                                    frontend_exit_code == 0),
                    capture_geometry_ok=capture_geometry_ok,
                    log_outcome=frontend_log_status,
                ) if acceptance_mode else "unknown")
            result_status = (
                "pass" if identity["content_kind"] == "public-fixture" or
                (acceptance_mode and actual_frontend == "pass") else "unknown")
            result: dict[str, object] = {"status": result_status,
                                        "identity": identity, **outcome}
            if acceptance_mode:
                captures = sorted(screenshots.glob("*.png"))
                result["acceptance"] = {
                    "actual_frontend": actual_frontend,
                    "recognizable_title": title_status,
                }
                result["private_evidence"] = {
                    "retroarch_bundle_path": args.retroarch.resolve().as_posix(),
                    "core_path": core.as_posix(),
                    "content_path": content.as_posix(),
                    "identity": identity,
                    "frontend_command": frontend_command,
                    "configuration_path": config.as_posix(),
                    "configuration_sha256": sha256(config),
                    "configuration_text": config.read_text(encoding="utf-8"),
                    "selected_bundle_sha256": sha256(content),
                    "capture_paths": [path.as_posix() for path in captures],
                    "capture_sha256": [sha256(path) for path in captures],
                    "capture_geometry": [list(decode_png(path)[:2])
                                         for path in captures],
                    "title_ocr_executable": TITLE_OCR_EXECUTABLE,
                    "title_result": title_status,
                    "title_capture_results": title_results,
                    "frontend_exit_code": frontend_exit_code,
                    "frontend_capture_method": outcome.get(
                        "frontend_capture_method", "unspecified"),
                    "frontend_frame_boundary": outcome.get(
                        "frontend_frame_boundary", "unmeasured"),
                    "frontend_log_status": frontend_log_status,
                    "frontend_log_paths": frontend_log_paths,
                    "frontend_log_sha256": frontend_log_hashes,
                }
            return result


def _wait_frontend_log_marker(log: Path, marker: bytes, process,
                              deadline: float, stage: str) -> bytes:
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked(stage, "RetroArch exited before the requested frontend event")
        current = read_frontend_log(log)
        if marker in current:
            return current
        time.sleep(min(0.02, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked(stage, "requested frontend event timed out")


def _wait_mvs_audio_frame_after(log: Path, previous_size: int, process,
                                deadline: float) -> bytes:
    """Require a completed guest observer callback after one frontend input poll."""
    if type(previous_size) is not int or previous_size < 0:
        raise SmokeBlocked("continuation-observations", "invalid observer log offset")
    marker = b"glueyneo: MVS audio frame:"
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("continuation-observations",
                               "RetroArch exited before the post-command observer frame")
        current = read_frontend_log(log)
        if len(current) < previous_size:
            raise SmokeBlocked("continuation-observations",
                               "frontend observer log shrank after the menu command")
        appended = current[previous_size:]
        start = appended.find(marker)
        if start >= 0:
            end = appended.find(b"\n", start)
            if end > start:
                return appended[start:end]
        time.sleep(min(0.02, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("continuation-observations",
                       "no guest observer frame followed the menu-close command")


def _wait_continuation_event_count(log: Path, event: str, count: int,
                                   process, deadline: float,
                                   poll_interval: float = 0.02) -> list[tuple[str, tuple[int, ...]]]:
    if not isinstance(poll_interval, (int, float)) or not 0 < poll_interval <= 0.1:
        raise SmokeBlocked("continuation-observations", "invalid frontend event polling interval")
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("continuation-observations", "RetroArch exited before the state operation")
        records = continuation_marker_records(read_frontend_log(log))
        if sum(kind == event for kind, _ in records) >= count:
            return records
        time.sleep(min(poll_interval, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("continuation-observations", "frontend state operation was not observed")


def _wait_continuation_restore_boundary(log: Path, pre_pause_video: object,
                                        process, deadline: float, *,
                                        previous_restores: int = 0
                                        ) -> dict[str, object]:
    """Bind a paused fresh importer's restore boundary to its synchronous marker.

    The core emits the continuation R record synchronously from retro_unserialize
    (continuation_note_restore), followed by the raw state chunks, independent of
    pause/frame progress. The MVS R record comes only from a successful video
    callback, which a paused importer cannot produce, so the restore boundary is
    the continuation R marker plus the last MVS video record observed before the
    pause instead of a post-restore video callback.

    ``log`` is the owned logfile, whose log callback is flushed after each
    message. The child's macOS stdout mirror is fully buffered and can strand a
    paused tail, so it is retained as final evidence rather than read live.
    ``previous_restores`` is the continuation R count observed before LOAD_STATE;
    the boundary uses the first R record emitted after that point.
    """
    if (not isinstance(pre_pause_video, dict) or
            type(pre_pause_video.get("successful_video_sequence")) is not int or
            pre_pause_video["successful_video_sequence"] <= 0):
        raise SmokeBlocked("continuation-observations",
                           "fresh importer lacks a pre-pause video boundary")
    if type(previous_restores) is not int or previous_restores < 0:
        raise SmokeBlocked("continuation-observations", "invalid prior restore marker count")
    identity: tuple[int, int] | None = None
    last_size = 0
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("continuation-observations",
                               "RetroArch exited before the restore marker")
        try:
            info = log.lstat()
        except FileNotFoundError:
            info = None
        if info is not None:
            if (not stat_module.S_ISREG(info.st_mode) or
                    info.st_size > MVS_FRONTEND_LOG_LIMIT):
                raise SmokeBlocked("continuation-observations",
                                   "frontend log is not a bounded regular file")
            current = (info.st_dev, info.st_ino)
            if identity is None:
                identity = current
            elif current != identity:
                raise SmokeBlocked("continuation-observations",
                                   "restore channel was replaced")
            if info.st_size < last_size:
                raise SmokeBlocked("continuation-observations",
                                   "restore channel was truncated")
            last_size = info.st_size
        data, read_identity = _read_frontend_log_with_identity(
            log, expected_identity=identity)
        if identity is None and read_identity is not None:
            # The channel appeared between the stat and the read; bind the
            # identity returned by the read that supplied these bytes.
            identity = read_identity
            last_size = len(data)
        records = continuation_marker_records(data)
        restores = [values for kind, values in records if kind == "R"]
        if len(restores) > previous_restores:
            payload_bytes, completed_frames, executed_cycles = restores[previous_restores]
            if executed_cycles <= 0 or payload_bytes <= 0:
                raise SmokeBlocked("continuation-observations",
                                   "fresh restore lacks a positive executed-cycle witness")
            if identity is None:
                raise SmokeBlocked("continuation-observations",
                                   "restore channel identity was not established")
            return {"executed_cycles": executed_cycles,
                    "completed_frames": completed_frames,
                    "payload_bytes": payload_bytes,
                    "successful_video_sequence": pre_pause_video["successful_video_sequence"],
                    "restore_channel": "owned-logfile",
                    "restore_ordinal": previous_restores + 1,
                    "channel_identity": identity,
                    "pre_pause_video": pre_pause_video}
        time.sleep(min(0.001, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("continuation-observations",
                       "frontend state operation was not observed")


def continuation_event_count(log: bytes, event: str) -> int:
    if event not in {"S", "R", "E", "X"}:
        raise SmokeBlocked("continuation-observations", "unsupported continuation event count")
    return sum(kind == event for kind, _ in continuation_marker_records(log))


def _regular_save_ram_outcome(save_ram: bytes) -> str | None:
    if len(save_ram) != 0x10000:
        return None
    offsets = (0, 1, 0x1234, 0x1235, 0xFFFE, 0xFFFF)
    actual = bytes(save_ram[offset] for offset in offsets)
    if actual == bytes((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)):
        return "A"
    if actual == bytes((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6)):
        return "B"
    return None


def validate_final_policy_sram(live_state: bytes,
                               disk_snapshot: dict[str, object] | None,
                               expected_outcome: str) -> dict[str, object]:
    """Compare final live MEM SRAM with the quiescent raw frontend save bytes."""
    if expected_outcome not in {"A", "B"}:
        raise SmokeBlocked("sram-persistence", "invalid final SRAM outcome expectation")
    live_save_ram = extract_mvs_save_ram(live_state)
    live_digest = hashlib.sha256(live_save_ram).hexdigest()
    live_outcome = public_save_guest_sram_outcome(live_state)
    live_guest = public_save_guest_readback(live_state)
    disk_bytes = disk_snapshot.get("bytes") if isinstance(disk_snapshot, dict) else None
    disk_digest = disk_snapshot.get("sha256") if isinstance(disk_snapshot, dict) else None
    disk_outcome = disk_snapshot.get("sram_outcome") if isinstance(disk_snapshot, dict) else None
    result: dict[str, object] = {
        "live_guest_readback": live_guest,
        "live_sram_outcome": live_outcome,
        "live_sram_bytes": len(live_save_ram),
        "live_sram_sha256": live_digest,
        "disk_sram_outcome": disk_outcome,
        "disk_sram_bytes": disk_bytes,
        "disk_sram_sha256": disk_digest,
        "live_disk_bytes_match": (
            disk_bytes == len(live_save_ram) and disk_digest == live_digest),
    }
    if (live_guest != expected_outcome or live_outcome != expected_outcome or
            disk_outcome != expected_outcome or
            result["live_disk_bytes_match"] is not True):
        raise SmokeBlocked(
            "sram-persistence",
            "final live guest SRAM and raw frontend save do not match the expected policy bytes",
            diagnostic=result,
        )
    return result


def validate_focused_reset_state(state: object) -> dict[str, object]:
    """Require the selected A SRAM state without inventing a prior save read."""
    if not isinstance(state, dict) or state.get("sram_outcome") != "A":
        raise SmokeBlocked(
            "state-container",
            "focused actual state lacks the held-A SRAM witness",
            diagnostic={"sram_outcome": (state.get("sram_outcome")
                                          if isinstance(state, dict) else None),
                        "guest_readback": (state.get("guest_readback")
                                           if isinstance(state, dict) else None),
                        "state_container_sha256": (state.get("container_sha256")
                                                    if isinstance(state, dict) else None)},
        )
    return {"sram_outcome": "A", "guest_readback": state.get("guest_readback"),
            "container_sha256": state.get("container_sha256")}


def frontend_sram_snapshot(savefiles: Path) -> dict[str, object] | None:
    """Read the single stable raw SAVE_RAM file without preserving its path."""
    entries = list(savefiles.iterdir())
    if not entries:
        return None
    if len(entries) != 1:
        raise SmokeBlocked("sram-persistence", "save directory does not contain one isolated SRAM file",
                           diagnostic={"entry_count": len(entries)})
    path = entries[0]
    try:
        before = path.lstat()
    except OSError as error:
        raise SmokeBlocked("sram-persistence", "frontend SRAM file changed during enumeration") from error
    if not stat_module.S_ISREG(before.st_mode):
        raise SmokeBlocked("sram-persistence", "frontend SRAM entry is not a regular file")
    data = read_private_regular_file(path, MVS_GNST_BACKUP_RAM_BYTES)
    try:
        after = path.lstat()
    except OSError as error:
        raise SmokeBlocked("sram-persistence", "frontend SRAM file changed after read") from error
    if ((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) !=
            (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)):
        raise SmokeBlocked("sram-persistence", "frontend SRAM file changed during snapshot")
    return {"name": path.name, "bytes": len(data), "size": after.st_size,
            "mtime_ns": after.st_mtime_ns,
            "sha256": hashlib.sha256(data).hexdigest(),
            "sram_outcome": _regular_save_ram_outcome(data)}


def validate_periodic_save_update(before: dict[str, object] | None,
                                  after: dict[str, object] | None, *,
                                  owned_process_alive: bool,
                                  initial_outcome: str = "A",
                                  expected_outcome: str = "B") -> dict[str, object]:
    """Require changed expected SRAM bytes while the owned frontend is alive."""
    if type(owned_process_alive) is not bool or before is None or after is None:
        raise SmokeBlocked("periodic-save", "periodic SRAM update lacks a bounded before/after file identity")
    if not owned_process_alive:
        raise SmokeBlocked("periodic-save", "frontend exited before a periodic SRAM update")
    if (before.get("size") != MVS_GNST_BACKUP_RAM_BYTES or
            after.get("size") != MVS_GNST_BACKUP_RAM_BYTES or
            before.get("name") != after.get("name") or
            before.get("sha256") == after.get("sha256") or
            type(before.get("mtime_ns")) is not int or
            type(after.get("mtime_ns")) is not int or
            after["mtime_ns"] <= before["mtime_ns"]):
        raise SmokeBlocked("periodic-save", "SRAM bytes did not change before frontend exit")
    if (before.get("sram_outcome") != initial_outcome or
            after.get("sram_outcome") != expected_outcome):
        raise SmokeBlocked("periodic-save", "pre-exit SRAM bytes do not match the guest branch")
    return {"status": "updated-before-exit", "before_sha256": before["sha256"],
            "after_sha256": after["sha256"], "before_mtime_ns": before["mtime_ns"],
            "after_mtime_ns": after["mtime_ns"], "bytes": after["size"],
            "sram_outcome": after["sram_outcome"], "owned_process_alive": True}


def validate_periodic_seed_file(seed: dict[str, object] | None,
                                snapshot: dict[str, object] | None,
                                expected_outcome: str = "A") -> dict[str, object]:
    """Bind the periodic lane's initial raw file to its actual frontend producer."""
    if not isinstance(seed, dict) or not isinstance(snapshot, dict):
        raise SmokeBlocked("periodic-save", "initial SRAM seed identity is missing")
    digest = seed.get("sha256")
    if (seed.get("status") != "persisted" or seed.get("sram_outcome") != expected_outcome or
            seed.get("bytes") != MVS_GNST_BACKUP_RAM_BYTES or
            not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None or
            snapshot.get("size") != MVS_GNST_BACKUP_RAM_BYTES or
            snapshot.get("sha256") != digest or snapshot.get("sram_outcome") != expected_outcome or
            not isinstance(snapshot.get("name"), str) or not snapshot["name"]):
        raise SmokeBlocked("periodic-save", "initial raw SRAM file does not match the frontend-produced A seed")
    return {"status": "frontend-seed-verified", "sha256": digest,
            "bytes": MVS_GNST_BACKUP_RAM_BYTES, "sram_outcome": expected_outcome,
            "seed_frontend_pid": seed.get("frontend_pid"),
            "savefile_name": snapshot["name"]}


def validate_initial_neutral_guest_frame(records: object) -> dict[str, object]:
    """Require two distinct neutral guest frames before frontend controls."""
    if not isinstance(records, list) or not records:
        raise SmokeBlocked("periodic-save", "fresh periodic frontend has no startup input observations")
    samples = [record for record in records if isinstance(record, dict) and
               record.get("event_kind") == "S"]
    videos = [record for record in records if isinstance(record, dict) and
              record.get("event_kind") == "V"]
    if (len(videos) < CONTINUATION_STARTUP_NEUTRAL_FRAME_COUNT or
            any(sample.get("sampled_mask") != 0 for sample in samples) or
            any(video.get("sampled_mask") != 0 for video in videos) or
            any(type(video.get("successful_video_sequence")) is not int or
                video["successful_video_sequence"] <= 0 for video in videos) or
            any(later["successful_video_sequence"] <= earlier["successful_video_sequence"]
                for earlier, later in zip(videos, videos[1:]))):
        raise SmokeBlocked("periodic-save", "periodic guest received a write input before its startup SRAM read")
    return {"status": "seed-loaded-before-write-input",
            "first_video_sequence": videos[0]["successful_video_sequence"],
            "first_input_mask": 0,
            "neutral_completed_frames": len(videos),
            "neutral_video_sequences": [
                video["successful_video_sequence"]
                for video in videos[:CONTINUATION_STARTUP_NEUTRAL_FRAME_COUNT]],
            "last_neutral_video_sequence": videos[
                CONTINUATION_STARTUP_NEUTRAL_FRAME_COUNT - 1][
                    "successful_video_sequence"]}


def wait_for_initial_neutral_guest_frame(log: Path, process, invocation_id: str,
                                         deadline: float) -> dict[str, object]:
    """Drain the pinned frontend's two-poll startup input flush before controls."""
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("periodic-save", "frontend exited before its initial guest SRAM read")
        records = parse_latest_mvs_input_epoch(
            read_frontend_log(log).decode("utf-8", errors="replace"),
            invocation_id=invocation_id)
        videos = [record for record in records if record.get("event_kind") == "V"]
        if videos and videos[0].get("sampled_mask") != 0:
            raise SmokeBlocked(
                "periodic-save", "periodic guest received a write input before its startup SRAM read")
        if len(videos) >= CONTINUATION_STARTUP_NEUTRAL_FRAME_COUNT:
            # Pinned 1.22.2 task_content.c issues CMD_EVENT_RESUME after content
            # initialization. retroarch_menu_running_finished(false) sets
            # input_driver_flushing_input=2; runloop.c decrements it only on
            # neutral input polls and clears hotkeys while it remains nonzero.
            # Two distinct successful guest video callbacks therefore drain
            # that startup flush before any stdin or keyboard control is sent.
            startup = validate_initial_neutral_guest_frame(records)
            return {**startup,
                    "observation_epoch": mvs_observation_epoch_count(
                        read_frontend_log(log))}
        time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("periodic-save", "periodic guest did not run a neutral startup frame")


def wait_for_periodic_save_update(savefiles: Path,
                                  before: dict[str, object] | None, process,
                                  expected_outcome: str,
                                  deadline: float) -> dict[str, object]:
    last_snapshot: dict[str, object] | None = None
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("periodic-save", "frontend exited before a periodic SRAM update")
        current = frontend_sram_snapshot(savefiles)
        if current is not None:
            last_snapshot = current
            if before is not None and current.get("sha256") != before.get("sha256"):
                try:
                    if running_retroarch_pids() != {process.pid}:
                        raise SmokeBlocked("periodic-save", "owned frontend is not the sole live RetroArch writer")
                    return validate_periodic_save_update(
                        before, current, owned_process_alive=True,
                        expected_outcome=expected_outcome)
                except SmokeBlocked as error:
                    if (current.get("size") != MVS_GNST_BACKUP_RAM_BYTES or
                            current.get("sram_outcome") != expected_outcome):
                        time.sleep(min(0.025, max(0.0, deadline - time.monotonic())))
                        continue
                    raise error
        time.sleep(min(0.025, max(0.0, deadline - time.monotonic())))
    if last_snapshot is not None and before is not None:
        validate_periodic_save_update(
            before, last_snapshot, owned_process_alive=True,
            expected_outcome=expected_outcome)
    raise SmokeBlocked("periodic-save", "no matching periodic SRAM update occurred before the deadline")


def _clean_exit_sram(savefiles: Path, *, expected_outcome: str = "A") -> dict[str, object]:
    entries = list(savefiles.iterdir())
    if not entries:
        return {"status": "not_written", "entry_count": 0}
    if len(entries) != 1:
        raise SmokeBlocked(
            "sram-persistence",
            "frontend did not retain one isolated SRAM file on clean exit",
            diagnostic={"entry_count": len(entries)},
        )
    path = entries[0]
    data = read_private_regular_file(path, 0x10000)
    outcome = _regular_save_ram_outcome(data)
    if outcome != expected_outcome:
        return {"status": "unexpected_bytes", "entry_count": 1,
                "sram_outcome": outcome or "unclassified", "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest()}
    return {"status": "persisted", "entry_count": 1,
            "bytes": len(data), "sram_outcome": outcome,
            "sha256": hashlib.sha256(data).hexdigest()}


def _continuation_identity(args: argparse.Namespace,
                           attempt: dict[str, object]) -> tuple[Path, Path, Path, Path,
                                                                  dict[str, str], str, str, str]:
    executable, core, content, identity = validate_inputs(args)
    if identity.get("content_kind") != "selected-mvs":
        raise SmokeBlocked("input", "SRAM continuation requires the original normalized save guest")
    observed_core = args.observed_core.resolve()
    witness = args.witness.resolve()
    if (not observed_core.is_file() or not witness.is_file() or
            observed_core == core or observed_core.stat().st_size == 0 or
            witness.stat().st_size == 0):
        raise SmokeBlocked("identity", "observed core or fresh native witness is missing or mismatched")
    observed_digest = sha256(observed_core)
    witness_digest = sha256(witness)
    content_digest = sha256(content)
    if observed_digest == identity["core_sha256"]:
        raise SmokeBlocked("identity", "observed and production core artifacts are identical")
    identity.update(observed_core_sha256=observed_digest,
                    witness_sha256=witness_digest, content_sha256=content_digest)
    attempt["identity"] = identity
    return (executable, core, content, observed_core, identity,
            observed_digest, witness_digest, content_digest)


# Static fields from src/libretro/glueyneo_libretro.info. Deliberately omit the
# optional templated version/extensions: generated metadata may predate the pin.
PRIVATE_CONTINUATION_CORE_INFO = (
    b'display_name = "Glueyneo"\ncorename = "Glueyneo"\ndatabase = "Neo Geo"\n'
    b'authors = "Glueyneo contributors"\ncategories = "Emulator"\n'
    b'systemname = "Neo Geo"\nsystemid = "neogeo"\n')
PRIVATE_CONTINUATION_CORE_MAX_BYTES = 128 * 1024 * 1024


def _private_catalog_path(path: Path, *, directory: bool) -> None:
    """Reject indirect paths and non-owned/shared catalog entries."""
    try:
        info = path.lstat()
        kind = stat_module.S_ISDIR if directory else stat_module.S_ISREG
        if (not kind(info.st_mode) or path.absolute() != path.resolve(strict=True) or
                (hasattr(os, "getuid") and info.st_uid != os.getuid()) or not owner_only_mode(info.st_mode)):
            raise SmokeBlocked("identity", "private core catalog path is not owner-only and direct")
    except OSError as error:
        raise SmokeBlocked("identity", "private core catalog path is unavailable") from error


def _validate_private_continuation_catalog(config: Path, core_digest: str, *,
                                         after_run: bool = False) -> Path:
    """Read back the exact prelaunch catalog, never host defaults or caches.

    Pinned OSX core_info lookup normalizes *_libretro* to *_libretro.info.
    The canonical copied basename works for the observed pin without relabeling
    its identity. core_info.cache/refresh use this explicit info directory;
    neither is accepted as an input before launch.
    """
    work = config.parent
    core = work / "cores/glueyneo_libretro.dylib"
    info = work / "info/glueyneo_libretro.info"
    for path in (work, core.parent, info.parent):
        _private_catalog_path(path, directory=True)
    for path in (core, info, config):
        _private_catalog_path(path, directory=False)
    info_entries = set(info.parent.iterdir())
    if after_run:
        for entry in info_entries - {info}:
            if entry.name not in {"core_info.cache", "core_info.refresh"}:
                raise SmokeBlocked("identity", "private core catalog has an unrelated output")
            _private_catalog_path(entry, directory=False)
            read_private_regular_file(entry, 1024 * 1024)
    if (set(core.parent.iterdir()) != {core} or
            (not after_run and info_entries != {info}) or
            re.fullmatch(r"[0-9a-f]{64}", core_digest) is None):
        raise SmokeBlocked("identity", "private core catalog entries or pinned hash differ")
    core_bytes = read_private_regular_file(core, PRIVATE_CONTINUATION_CORE_MAX_BYTES)
    info_bytes = read_private_regular_file(info, 16 * 1024)
    if (not core_bytes or hashlib.sha256(core_bytes).hexdigest() != core_digest or
            info_bytes != PRIVATE_CONTINUATION_CORE_INFO):
        raise SmokeBlocked("identity", "private core catalog bytes differ from pinned core/static metadata")
    # Check exact spelling as well as resolved destinations: no symlink or
    # alternate-directory redirection can enter the effective config digest.
    settings = {}
    for line in read_private_regular_file(config, 12 * 1024).decode("utf-8").splitlines():
        match = re.fullmatch(r'([a-z0-9_]+) = "([^"\r\n]*)"', line)
        if match is None or match[1] in settings:
            raise SmokeBlocked("identity", "private core catalog configuration is malformed")
        settings[match[1]] = match[2]
    if (settings.get("libretro_directory") != str(core.parent) or
            settings.get("libretro_info_path") != str(info.parent)):
        raise SmokeBlocked("identity", "private core catalog configuration was redirected or omitted")
    return core


def _prepare_private_continuation_catalog(work: Path, source: Path, digest: str) -> None:
    # The original observed artifact remains independently pinned at startup;
    # read stable bounded bytes and verify before creating the canonical copy.
    try:
        if source.absolute() != source.resolve(strict=True):
            raise SmokeBlocked("identity", "pinned catalog source uses a symlink")
    except OSError as error:
        raise SmokeBlocked("identity", "pinned catalog source is unavailable") from error
    data = read_private_regular_file(source, PRIVATE_CONTINUATION_CORE_MAX_BYTES)
    if not data or hashlib.sha256(data).hexdigest() != digest:
        raise SmokeBlocked("identity", "private catalog source differs from the pinned core")
    _private_catalog_path(work, directory=True)
    for name in ("cores", "info"):
        (work / name).mkdir(mode=0o700)
    write_private_bytes(work / "cores/glueyneo_libretro.dylib", data,
                        PRIVATE_CONTINUATION_CORE_MAX_BYTES)
    write_private_bytes(work / "info/glueyneo_libretro.info",
                        PRIVATE_CONTINUATION_CORE_INFO, 16 * 1024)


def _continuation_work_tree(work: Path, savefiles: Path, *,
                            state_route: bool = True,
                            periodic_save: bool = False,
                            block_sram_overwrite: bool = False,
                            autosave_interval: int = 0,
                            system_directory: Path | None = None,
                            catalog_core: Path | None = None,
                            catalog_core_sha256: str | None = None) -> tuple[Path, Path]:
    if (catalog_core is None) != (catalog_core_sha256 is None):
        raise SmokeBlocked("identity", "private core catalog requires its pinned source hash")
    captures = work / "captures"
    savestates = work / "savestates"
    system = work / "system" if system_directory is None else system_directory
    for directory in (captures, savestates):
        directory.mkdir(mode=0o700)
    if not system.exists():
        system.mkdir(mode=0o700)
    if system.is_symlink() or not system.is_dir() or not owner_only_mode(system.stat().st_mode):
        raise SmokeBlocked("identity", "isolated frontend system directory is not private")
    config = write_frontend_config(
        work, captures, savefiles=savefiles, savestates=savestates,
        system_directory=system,
        public_state=state_route, periodic_save=periodic_save,
        stdin_commands=True,
        block_sram_overwrite=block_sram_overwrite,
        autosave_interval=autosave_interval, null_audio=True,
    )
    if catalog_core is not None:
        _prepare_private_continuation_catalog(work, catalog_core, catalog_core_sha256)
        with config.open("a", encoding="utf-8") as stream:
            stream.write(f'libretro_directory = "{work / "cores"}"\n'
                         f'libretro_info_path = "{work / "info"}"\n')
        config.chmod(0o600)
        _validate_private_continuation_catalog(config, catalog_core_sha256)
    config_bytes = read_private_regular_file(config, 12 * 1024)
    if not validate_active_config_destinations(
            config_bytes.decode("utf-8"), work, captures,
            savefiles=savefiles, savestates=savestates,
            public_state=state_route, periodic_save=periodic_save,
            stdin_commands=True,
            block_sram_overwrite=block_sram_overwrite,
            autosave_interval=autosave_interval,
            system_directory=system, private_core_catalog=catalog_core is not None):
        raise SmokeBlocked("identity", "isolated SRAM policy configuration failed its contract")
    return config, captures


def _start_continuation_frontend(args: argparse.Namespace, *, executable: Path,
                                 content: Path, observed_core: Path,
                                 identity: dict[str, str], config: Path,
                                 log: Path, process_log: Path,
                                 observed_digest: str, witness: Path,
                                 witness_digest: str, content_digest: str,
                                 core: Path, process_local: bool = False,
                                 replay_file: Path | None = None,
                                 frame_limit: int | None = None,
                                 catalog_required: bool = False
                                 ) -> tuple[subprocess.Popen[bytes], float, str]:
    deadline = time.monotonic() + args.timeout
    config_digest = sha256(config)
    process: subprocess.Popen[bytes] | None = None
    try:
        if (type(process_local) is not bool or type(catalog_required) is not bool or
                (catalog_required and not process_local) or
                (replay_file is not None and not process_local)):
            raise SmokeBlocked("input", "invalid process-local replay launch policy")
        if process_local and sys.version_info < (3, 11):
            raise SmokeBlocked(
                "launch",
                "process-local RetroArch launch requires Python 3.11 or newer "
                "for isolated process-group startup")
        refuse_stacked_launch()
        if (frame_limit is not None and
                (type(frame_limit) is not int or not 1 <= frame_limit <= 8192)):
            raise SmokeBlocked("input", "invalid frontend frame limit")
        if not process_local:
            preflight_keyboard_posting()
        launch_core = (_validate_private_continuation_catalog(config, observed_digest)
                       if catalog_required else observed_core)
        if catalog_required and observed_core.absolute() != observed_core.resolve(strict=True):
            raise SmokeBlocked("identity", "pinned catalog source uses a symlink")
        if replay_file is not None:
            replay_path = Path(replay_file)
            replay_bytes = read_private_regular_file(replay_path, 2 * 1024 * 1024)
            if (len(replay_bytes) < 40 or replay_bytes[:4] != b"2VSB" or
                    replay_path.is_symlink()):
                raise SmokeBlocked("input", "owned BSV replay file is invalid")
        executable_now, core_now, content_now, identity_now = validate_inputs(args)
        if (executable_now != executable or core_now != core or content_now != content or
                identity_now["retroarch_executable_sha256"] != identity["retroarch_executable_sha256"] or
                sha256(observed_core) != observed_digest or sha256(witness) != witness_digest or
                sha256(content) != content_digest or sha256(core) != identity["core_sha256"] or
                sha256(config) != config_digest):
            raise SmokeBlocked("identity", "frontend evidence inputs changed before the owned launch")
        with process_log.open("wb") as output:
            command = [str(executable), "--verbose", "--config", str(config),
                       "-L", str(launch_core), str(content)]
            if frame_limit is not None:
                command.append(f"--max-frames={frame_limit}")
            if replay_file is not None:
                command.extend(("--play-replay", str(replay_path)))
            prior_crash_reports = crash_report_snapshot()
            started_at = time.time()
            # Cocoa needs the caller's login session to register the GUI app.
            # Keep process-local launches in that session, but give each child
            # a private process group so targeted cleanup remains isolated.
            launch_options = ({"start_new_session": False, "process_group": 0}
                              if process_local else {"start_new_session": True})
            with launch_window():
                process = subprocess.Popen(command, stdout=output,
                                           stderr=subprocess.STDOUT,
                                           stdin=subprocess.PIPE,
                                           **launch_options)
                process._glueyneo_stdin_commands = True
                process._glueyneo_command_trace = []
                record_child_pid(getattr(args, "child_pid_file", None), process)
        _wait_frontend_log_marker(log, MVS_FRONTEND_LOAD_MARKER.encode(),
                                  process, deadline, "launch")
        if running_retroarch_pids() != {process.pid}:
            raise SmokeBlocked("pre-launch", "owned RetroArch process set changed after launch")
        if not process_local:
            preflight_keyboard_posting(process=process)
            focus_owned_frontend(process)
        return process, deadline, config_digest
    except BaseException as error:
        if process is not None and isinstance(error, SmokeBlocked):
            def bounded_log_size(path: Path) -> int | None:
                try:
                    info = path.lstat()
                except OSError:
                    return None
                if (not stat_module.S_ISREG(info.st_mode) or
                        info.st_size < 0 or info.st_size > MVS_FRONTEND_LOG_LIMIT):
                    return None
                return info.st_size

            diagnostic = dict(error.diagnostic or {})
            diagnostic.update({
                "schema": "glueyneo.frontend.continuation-launch-diagnostic.v1",
                "frontend_exit_code": frontend_returncode(process),
                "frontend_log_bytes": bounded_log_size(log),
                "process_output_bytes": bounded_log_size(process_log),
            })
            exit_code = diagnostic["frontend_exit_code"]
            crash_reason = (
                wait_for_recent_crash_reason(started_at, prior_crash_reports)
                if isinstance(exit_code, int) and exit_code < 0 else None)
            if crash_reason:
                diagnostic["macos_crash_reason"] = crash_reason
            error.diagnostic = diagnostic
        if process is not None:
            try:
                if getattr(process, "returncode", None) is None:
                    if process_local:
                        process._glueyneo_cleanup_command_allowed = True
                        try:
                            send_frontend_stdin_command(process, "QUIT")
                            reap_frontend(process, 2.0)
                        except SmokeBlocked:
                            pass
                    else:
                        request_frontend_quit(identity["bundle_id"], process, 2.0)
            finally:
                if not frontend_exited(process):
                    kill_launched_group(process)
        raise


class OwnedContinuationFrontend:
    """Scope one private stdin-controlled frontend and all of its cleanup."""

    def __init__(self, args: argparse.Namespace, *, executable: Path,
                 content: Path, observed_core: Path, identity: dict[str, str],
                 config: Path, log: Path, process_log: Path, observed_digest: str,
                 witness: Path, witness_digest: str, content_digest: str,
                 core: Path, failure_root: Path,
                 process_local: bool = False,
                 replay_file: Path | None = None,
                 require_guest_ready: bool = True,
                 frame_limit: int | None = None,
                 catalog_required: bool = False):
        self.args = args
        self.executable = executable
        self.content = content
        self.observed_core = observed_core
        self.identity = identity
        self.config = config
        self.log = log
        self.process_log = process_log
        self.observed_digest = observed_digest
        self.witness = witness
        self.witness_digest = witness_digest
        self.content_digest = content_digest
        self.core = core
        self.failure_root = failure_root
        self.process_local = process_local
        self.replay_file = replay_file
        self.require_guest_ready = require_guest_ready
        self.frame_limit = frame_limit
        self.catalog_required = catalog_required
        self.process: subprocess.Popen[bytes] | None = None
        self.deadline = 0.0
        self.config_digest = ""
        self.version = ""
        self.status = ""
        self.exit_code: int | None = None
        self.command_trace: list[str] = []
        self.startup: dict[str, object] | None = None

    def start(self) -> "OwnedContinuationFrontend":
        if self.process is not None:
            raise SmokeBlocked("launch", "owned frontend session was started more than once")
        self.process, self.deadline, self.config_digest = _start_continuation_frontend(
            self.args, executable=self.executable, content=self.content,
            observed_core=self.observed_core, identity=self.identity,
            config=self.config, log=self.log, process_log=self.process_log,
            observed_digest=self.observed_digest, witness=self.witness,
            witness_digest=self.witness_digest, content_digest=self.content_digest,
            core=self.core, process_local=self.process_local,
            replay_file=self.replay_file, frame_limit=self.frame_limit,
            catalog_required=self.catalog_required)
        self.command_trace = self.process._glueyneo_command_trace
        self.process._glueyneo_require_guest_ready = self.require_guest_ready
        self.process._glueyneo_guest_ready = False
        self.process._glueyneo_cleanup_command_allowed = False
        try:
            self.version = self.query("VERSION")
            if self.version != EXPECTED_VERSION:
                raise SmokeBlocked("identity", "stdin frontend version did not match the pinned build")
            return self
        except BaseException:
            self.cleanup(preserve=True)
            raise

    def __enter__(self) -> "OwnedContinuationFrontend":
        return self.start()

    def ready(self, invocation_id: str) -> dict[str, object]:
        """Establish the one shared neutral guest startup boundary before input."""
        if self.process is None:
            raise SmokeBlocked("launch", "owned frontend session was not started")
        if self.startup is not None:
            return self.startup
        self.startup = wait_for_initial_neutral_guest_frame(
            self.log, self.process, invocation_id, self.deadline)
        self.process._glueyneo_guest_ready = True
        return self.startup

    def send(self, command: str) -> dict[str, object]:
        if self.process is None:
            raise SmokeBlocked("input", "owned frontend session was not started")
        return send_frontend_stdin_command(self.process, command)

    def query(self, command: str) -> str:
        if self.process is None:
            raise SmokeBlocked("input", "owned frontend session was not started")
        before_size = len(read_frontend_log(self.process_log))
        requested_monotonic_ns = time.monotonic_ns()
        requested_wall_ns = time.time_ns()
        self.send(command)
        try:
            return wait_for_frontend_stdin_reply(
                self.process_log, command=command, previous_size=before_size,
                process=self.process, deadline=self.deadline)
        except SmokeBlocked as error:
            # Failure-only observation: retain the attempted command and launch
            # facts before cleanup appends QUIT. These are supplied config values,
            # not proof of RetroArch's effective settings or its exit branch.
            diagnostic = dict(error.diagnostic or {})
            trace = getattr(self.process, "_glueyneo_command_trace", [])
            trace = trace if isinstance(trace, list) else []
            diagnostic.update(
                schema="glueyneo.frontend.stdin-reply-diagnostic.v1",
                command=command, stdout_previous_size=before_size,
                query_request_monotonic_ns=requested_monotonic_ns,
                reply_failure_monotonic_ns=time.monotonic_ns(),
                query_request_wall_ns=requested_wall_ns,
                reply_failure_wall_ns=time.time_ns(),
                query_ordinal=trace.count(command), frame_limit=self.frame_limit,
                last_nonquery_command=next((item for item in reversed(trace)
                    if item in FRONTEND_STDIN_COMMANDS and item not in {
                        "VERSION", "GET_STATUS", "PLAY_REPLAY_SLOT 0"}), ""),
                command_trace_tail_json=json.dumps(trace[-16:]))
            argv = getattr(self.process, "args", None)
            if isinstance(argv, (list, tuple)) and all(isinstance(item, str) for item in argv):
                diagnostic["launch_argv_json"] = json.dumps(
                    [sanitize_diagnostic_text(item)[:512] for item in argv[:16]])
            try:
                supplied = read_private_regular_file(self.config, 12 * 1024).decode("utf-8")
                settings = dict(re.findall(
                    r'^(video_vsync|pause_nonactive|audio_driver|input_poll_type_behavior|stdin_cmd_enable) = "([^"\r\n]{0,64})"$',
                    supplied, re.MULTILINE))
                diagnostic["supplied_config_json"] = json.dumps(settings, sort_keys=True)
            except (SmokeBlocked, OSError, UnicodeError):
                pass  # A diagnostic read must not mask the original failure.
            error.diagnostic = diagnostic
            raise

    def quit(self, timeout: float) -> int:
        if (self.process is None or
                self.identity.get("bundle_id") != EXPECTED_BUNDLE_IDENTIFIER):
            raise SmokeBlocked("unload", "owned frontend identity is unavailable for stdin quit")
        self.send("QUIT")
        code = reap_frontend(self.process, timeout)
        if code is None:
            raise SmokeBlocked("unload", "frontend did not exit after stdin QUIT")
        if code != 0:
            raise SmokeBlocked("unload", "owned RetroArch frontend returned a failure code")
        if running_retroarch_pids():
            raise SmokeBlocked("unload", "RetroArch process remained after stdin QUIT")
        self.exit_code = int(code)
        self.close_stdin()
        if self.catalog_required:
            _validate_private_continuation_catalog(
                self.config, self.observed_digest, after_run=True)
        return int(code)

    def close_stdin(self) -> None:
        if self.process is None:
            return
        stream = getattr(self.process, "stdin", None)
        if stream is not None and not getattr(stream, "closed", False):
            try:
                stream.close()
            except OSError:
                pass

    def _fallback_cleanup(self, *, preserve: bool) -> None:
        process = self.process
        if process is None:
            return
        if preserve:
            preserve_continuation_failure_log(self.failure_root, self.log)
        try:
            if not frontend_exited(process):
                if self.process_local:
                    process._glueyneo_cleanup_command_allowed = True
                    try:
                        send_frontend_stdin_command(process, "QUIT")
                        reap_frontend(process, 2.0)
                    except SmokeBlocked as error:
                        if error.stage == "interrupted":
                            raise
                    if not frontend_exited(process):
                        kill_launched_group(process)
                else:
                    try:
                        request_frontend_quit(
                            self.identity["bundle_id"], process, 2.0)
                    finally:
                        kill_launched_group(process)
        finally:
            self.close_stdin()
            if self.exit_code is None:
                self.exit_code = frontend_returncode(process)

    def cleanup(self, *, preserve: bool = True) -> None:
        """Reap a failed or abandoned session without hiding its evidence."""
        process = self.process
        if process is None:
            return
        original_error = sys.exc_info()[1]
        cleanup_error: BaseException | None = None

        def finish() -> None:
            # Use only the captured original child. Its unreaped leader pins
            # the process group; kill_launched_group never signals after reap.
            try:
                stream = getattr(process, "stdin", None)
                if stream is not None and not getattr(stream, "closed", False):
                    try:
                        stream.close()
                    except OSError:
                        pass
            finally:
                process._glueyneo_cleanup_command_allowed = False
                kill_launched_group(process)
                if self.exit_code is None:
                    self.exit_code = frontend_returncode(process)

        try:
            try:
                try:
                    if not frontend_exited(process):
                        process._glueyneo_cleanup_command_allowed = True
                        try:
                            self.quit(min(2.0, max(0.1, float(self.args.timeout))))
                        except SmokeBlocked as error:
                            if error.stage == "interrupted":
                                raise
                            self._fallback_cleanup(preserve=preserve)
                    elif self.exit_code is None:
                        self.exit_code = frontend_returncode(process)
                except BaseException as error:
                    cleanup_error = error
            finally:
                # Include error capture and the handoff to finish in the guard:
                # a first signal between those steps must still reap the child.
                finish()
        except BaseException as error:
            if cleanup_error is None:
                cleanup_error = error
            # The first installed handler ignores subsequent signals before
            # raising. Retry the same bounded teardown if it interrupted the
            # close/sweep/reap itself; no launch, new owner or deadline is added.
            try:
                finish()
            finally:
                raise original_error if original_error is not None else cleanup_error
        if cleanup_error is not None:
            # A failure already being unwound owns its stage, reason and object.
            # With no active failure, cancellation must still escape as failure.
            raise original_error if original_error is not None else cleanup_error

    def __exit__(self, exc_type, exc, traceback) -> bool:
        if self.process is None:
            return False
        if exc_type is not None:
            self.cleanup(preserve=True)
            return False
        if not frontend_exited(self.process):
            try:
                self.quit(self.args.timeout)
            except SmokeBlocked:
                self.cleanup(preserve=True)
                raise
        else:
            self.exit_code = frontend_returncode(self.process)
            self.close_stdin()
        return False


def _stop_continuation_frontend(process: subprocess.Popen[bytes],
                                bundle_id: str, timeout: float) -> int:
    if bundle_id != EXPECTED_BUNDLE_IDENTIFIER:
        raise SmokeBlocked("unload", "configured frontend exit route has an unexpected application identity")
    if frontend_exited(process):
        code = frontend_returncode(process)
        if code != 0:
            raise SmokeBlocked("unload", "owned RetroArch frontend returned a failure code")
        return int(code)
    # The successful policy transaction closes the source-pinned Quick Menu,
    # then uses RetroArch's configured exit key. Keep that verified path for
    # writeback routes; an app-level quit exited cleanly but wrote no A file in
    # the isolated seed probe.
    with HeldMVSKeys(process) as keys:
        press_owned_key(keys, QUIT_KEY_CODE, KEY_HOLD_SECONDS)
        time.sleep(KEY_GAP_SECONDS)
    if reap_frontend(process, timeout) is None:
        raise SmokeBlocked("unload", "frontend did not exit through its configured quit action")
    code = frontend_returncode(process)
    if code != 0:
        raise SmokeBlocked("unload", "owned RetroArch frontend returned a failure code")
    if running_retroarch_pids():
        raise SmokeBlocked("unload", "RetroArch process remained after the owned frontend exit")
    return int(code)


def _quit_continuation_application(process: subprocess.Popen[bytes],
                                   bundle_id: str, timeout: float) -> int:
    """Quit read-only/periodic routes through the owned application identity."""
    if bundle_id != EXPECTED_BUNDLE_IDENTIFIER:
        raise SmokeBlocked("unload", "application quit has an unexpected frontend identity")
    if frontend_exited(process):
        code = frontend_returncode(process)
        if code != 0:
            raise SmokeBlocked("unload", "owned RetroArch frontend returned a failure code")
        return int(code)
    if not request_frontend_quit(bundle_id, process, timeout):
        raise SmokeBlocked("unload", "frontend did not exit through its application quit action")
    code = frontend_returncode(process)
    if code is None or code != 0:
        raise SmokeBlocked("unload", "owned RetroArch frontend returned a failure code")
    if running_retroarch_pids():
        raise SmokeBlocked("unload", "RetroArch process remained after the owned frontend exit")
    return int(code)


def frontend_stdin_commands_available(process) -> bool:
    return (getattr(process, "_glueyneo_stdin_commands", False) is True and
            getattr(process, "stdin", None) is not None)


def native_save_state_menu_script(pid: int) -> str:
    """Build the pinned macOS menu path for RetroArch's native Save State action."""
    return native_state_menu_script(pid, "Save State")


def native_state_menu_script(pid: int, action: str) -> str:
    """Build a pinned native menu action for the current savestate slot."""
    if type(pid) is not int or pid <= 0:
        raise SmokeBlocked("input", "invalid RetroArch process for native state menu")
    if not isinstance(action, str) or action not in {"Save State", "Load State"}:
        raise SmokeBlocked("input", "unsupported RetroArch native state menu action")
    quote = chr(34)
    return "\n".join((
        "tell application " + quote + "System Events" + quote,
        "  tell first process whose unix id is " + str(pid),
        *_native_menu_dismissal_setup_lines(),
        "    click menu bar item " + quote + "Command" + quote + " of menu bar 1",
        "    delay 0.2",
        "    click menu item " + quote + action + quote + " of menu 1 of menu item " +
        quote + "Save State Options" + quote + " of menu 1 of menu bar item " +
        quote + "Command" + quote + " of menu bar 1",
        _native_menu_dismissal_click_line(),
        "  end tell",
        "end tell",
    ))


def _native_menu_dismissal_setup_lines() -> tuple[str, ...]:
    """Capture the owned window center before native menu tracking starts."""
    return (
        "    set dismissWindow to window 1",
        "    set dismissPosition to position of dismissWindow",
        "    set dismissSize to size of dismissWindow",
        "    set dismissX to (item 1 of dismissPosition) + ((item 1 of dismissSize) / 2)",
        "    set dismissY to (item 2 of dismissPosition) + ((item 2 of dismissSize) / 2)",
    )


def _native_menu_dismissal_click_line() -> str:
    """Dismiss AppKit menu tracking with the previously captured center."""
    return "    click at {dismissX, dismissY}"


def native_reset_menu_script(pid: int) -> str:
    """Build the accessible pinned Command > Reset action for the owned app."""
    if type(pid) is not int or pid <= 0:
        raise SmokeBlocked("input", "invalid RetroArch process for native Reset menu")
    quote = chr(34)
    return "\n".join((
        "tell application " + quote + "System Events" + quote,
        "  tell first process whose unix id is " + str(pid),
        *_native_menu_dismissal_setup_lines(),
        "    set commandMenuBarItem to menu bar item " + quote + "Command" +
        quote + " of menu bar 1",
        "    click commandMenuBarItem",
        "    delay 0.2",
        "    click menu item " + quote + "Reset" + quote + " of menu 1 of menu bar item " +
        quote + "Command" + quote + " of menu bar 1",
        "    return " + quote + "MENU_WINDOW_GEOMETRY=" + quote +
        " & ((item 1 of dismissPosition as integer) as text) & " + quote + "," + quote +
        " & ((item 2 of dismissPosition as integer) as text) & " + quote + "," + quote +
        " & ((item 1 of dismissSize as integer) as text) & " + quote + "," + quote +
        " & ((item 2 of dismissSize as integer) as text) & linefeed & " +
        quote + "RESET_MENU_CONFIRMED" + quote,
        "  end tell",
        "end tell",
    ))


def invoke_native_reset_menu(process, *, log: Path | None = None) -> dict[str, object]:
    """Trigger a pinned Reset action; an observer epoch proves delivery."""
    if frontend_exited(process):
        raise SmokeBlocked("input", "RetroArch exited before native Reset menu action")
    if frontend_stdin_commands_available(process):
        command = send_frontend_stdin_command(process, "RESET")
        return {"activation": "pinned stdin RESET command", "command": command,
                "pending_sample": {"status": "not-applicable"}}
    pid = getattr(process, "pid", None)
    script = native_reset_menu_script(pid)
    if frontmost_pid() != pid:
        raise SmokeBlocked("input", "RetroArch is not frontmost for native Reset menu action")
    started = time.monotonic()
    command = ["/usr/bin/osascript", "-e", script]
    try:
        action = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        pending_sample: dict[str, object] = {"status": "not-pending"}
        try:
            stdout, stderr = action.communicate(
                timeout=min(RESET_PENDING_SAMPLE_DELAY_SECONDS,
                            NATIVE_MENU_ACTION_TIMEOUT_SECONDS))
        except subprocess.TimeoutExpired:
            pending_sample = (
                take_owned_process_sample(process, log.parent)
                if log is not None else {"status": "sample-context-unavailable"})
            remaining = max(0.0, NATIVE_MENU_ACTION_TIMEOUT_SECONDS -
                            (time.monotonic() - started))
            stdout, stderr = action.communicate(timeout=remaining)
    except subprocess.TimeoutExpired as error:
        action.kill()
        stdout, stderr = action.communicate()
        raise SmokeBlocked(
            "input", "RetroArch native Reset menu action timed out",
            diagnostic={"pending_sample": pending_sample,
                        "stdout_sha256": hashlib.sha256(stdout).hexdigest(),
                        "stderr_sha256": hashlib.sha256(stderr).hexdigest()},
        ) from error
    except (OSError, subprocess.SubprocessError) as error:
        raise SmokeBlocked("input", "RetroArch native Reset menu action could not run") from error
    if action.returncode != 0:
        raise SmokeBlocked(
            "input", "RetroArch native Reset menu action failed",
            diagnostic={"return_code": action.returncode,
                        "stderr_sha256": hashlib.sha256(stderr).hexdigest(),
                        "stderr_summary": sanitize_diagnostic_text(
                            stderr.decode("utf-8", errors="replace"),
                            temporary_root=log.parent if log is not None else None),
                        "pending_sample": pending_sample},
        )
    try:
        output_lines = stdout.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        output_lines = []
    geometry_match = (re.fullmatch(
        r"MENU_WINDOW_GEOMETRY=(-?\d+),(-?\d+),(\d+),(\d+)", output_lines[0])
                    if len(output_lines) == 2 else None)
    if geometry_match is None or output_lines[1] != "RESET_MENU_CONFIRMED":
        raise SmokeBlocked("input", "RetroArch native Reset menu selection was not confirmed",
                           diagnostic={"stdout_sha256": hashlib.sha256(stdout).hexdigest(),
                                       "pending_sample": pending_sample})
    window_x, window_y, window_width, window_height = (
        int(value) for value in geometry_match.groups())
    window_position = (window_x, window_y)
    window_size = (window_width, window_height)
    center_x, center_y = window_relative_point_to_global(
        (window_width // 2, window_height // 2), window_position, window_size)
    try:
        # System Events can become the foreground process while selecting a
        # native menu item. Reacquire only the owned PID, then let the click
        # helper verify foreground again before posting any global event.
        focus_owned_frontend(process)
        mouse_event_probe = post_owned_mouse_click(pid, center_x, center_y)
    except (OSError, AttributeError, ValueError) as error:
        raise SmokeBlocked(
            "input", "macOS could not dismiss native Reset menu tracking",
            diagnostic={"window_position_global": list(window_position),
                        "window_size": list(window_size),
                        "window_center_global": [center_x, center_y],
                        "pending_sample": pending_sample},
        ) from error
    return {"menu_bar_item": "Command", "item": "Reset",
            "activation": "accessible menu-item click returned",
            "dismissal": "frontmost-owned global HID click posted",
            "window_position_global": list(window_position),
            "window_size": list(window_size),
            "window_center_global": [center_x, center_y],
            "mouse_event_probe": mouse_event_probe,
            "pending_sample": pending_sample}


def invoke_native_save_state_menu(process) -> None:
    """Request a real frontend state save through stdin or the pinned menu."""
    invoke_native_state_menu(process, "Save State")


def invoke_native_load_state_menu(process) -> None:
    """Use the pinned app's accessible Command menu to load the selected slot."""
    invoke_native_state_menu(process, "Load State")


def invoke_native_state_menu(process, action: str) -> None:
    """Run a whitelisted native save/load action against the owned process."""
    if frontend_exited(process):
        raise SmokeBlocked("input", "RetroArch exited before native state menu action")
    if frontend_stdin_commands_available(process):
        token = {"Save State": "SAVE_STATE", "Load State": "LOAD_STATE"}.get(action)
        if token is None:
            raise SmokeBlocked("input", "unsupported RetroArch native state menu action")
        send_frontend_stdin_command(process, token)
        return
    pid = getattr(process, "pid", None)
    script = native_state_menu_script(pid, action)
    focus_owned_frontend(process)
    try:
        result = subprocess.run(
            ["/usr/bin/osascript", "-e", script],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            check=False, timeout=NATIVE_MENU_ACTION_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError) as error:
        raise SmokeBlocked("input", "RetroArch native state menu action could not run") from error
    if result.returncode != 0:
        raise SmokeBlocked(
            "input", "RetroArch native state menu action failed",
            diagnostic={"return_code": result.returncode,
                        "stderr_sha256": hashlib.sha256(result.stderr).hexdigest()},
        )


def _save_state_file(keys: "HeldMVSKeys", log: Path,
                     savestates: Path, count: int, started_ns: int,
                     process, deadline: float, *, via_native_menu: bool = False,
                     event_count: int | None = None) -> list[dict[str, object]]:
    if (type(via_native_menu) is not bool or
            (event_count is not None and
             (type(event_count) is not int or event_count <= 0))):
        raise SmokeBlocked("input", "invalid state-save trigger")
    previous = public_state_file_identity_snapshot(savestates)
    requested_events = count if event_count is None else event_count
    if via_native_menu:
        invoke_native_save_state_menu(process)
    else:
        press_owned_key(keys, SAVE_STATE_KEY_CODE, KEY_HOLD_SECONDS)
    records = _wait_continuation_event_count(
        log, "S", requested_events, process, deadline)
    state_records = [values for kind, values in records if kind == "S"]
    if (len(state_records) < requested_events or
            state_records[requested_events - 1][1] == 0):
        raise SmokeBlocked("continuation-observations", "frontend state save lacked a completed-frame boundary")
    states, changed = wait_for_changed_public_state_files(
        savestates, count, started_ns, previous, deadline)
    if len(changed) != 1:
        raise SmokeBlocked(
            "state-container", "state-save completion lacks one changed slot identity")
    changed_names = set(changed)
    for state in states:
        state["save_file_changed"] = state["name"] in changed_names
    return states


def _run_fresh_sram_reader(args: argparse.Namespace, *, base: Path,
                           savefiles: Path, executable: Path, core: Path,
                           content: Path, observed_core: Path,
                           identity: dict[str, str], observed_digest: str,
                           witness: Path, witness_digest: str,
                           content_digest: str, expected: str) -> dict[str, object]:
    before = frontend_sram_snapshot(savefiles)
    if before is None or before.get("sram_outcome") != expected:
        raise SmokeBlocked("sram-persistence", "fresh reader has no matching raw SRAM input")
    work = base / f"reader-{hashlib.sha256(os.urandom(16)).hexdigest()[:12]}"
    work.mkdir(mode=0o700)
    config, captures = _continuation_work_tree(work, savefiles)
    log = work / "retroarch.log"
    process_log = work / "process-output.log"
    owner = OwnedContinuationFrontend(
        args, executable=executable, content=content,
        observed_core=observed_core, identity=identity, config=config,
        log=log, process_log=process_log, observed_digest=observed_digest,
        witness=witness, witness_digest=witness_digest,
        content_digest=content_digest, core=core, failure_root=base)
    process: subprocess.Popen[bytes] | None = None
    exit_code: int | None = None
    invocation = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
    try:
        owner.start()
        process = owner.process
        if process is None:
            raise SmokeBlocked("launch", "owned fresh-reader frontend did not start")
        deadline = owner.deadline
        config_digest = owner.config_digest
        startup = owner.ready(invocation)
        with HeldMVSKeys(process) as keys:
            first_read = reset_guest_under_mask(keys, 0, log, process,
                                                invocation, deadline,
                                                via_native_menu=True)
            input_records = parse_latest_mvs_input_epoch(
                read_frontend_log(log).decode("utf-8", errors="replace"),
                invocation_id=invocation)
            if (not input_records or
                    any(item["sampled_mask"] != 0 for item in input_records)):
                raise SmokeBlocked("sram-consumption", "fresh process sampled an SRAM write input before readback")
            states = _save_state_file(
                keys, log, work / "savestates", 1, time.time_ns(),
                process, deadline, via_native_menu=True)
            state = states[0]
            if (state["sram_outcome"] != expected or
                    state.get("guest_readback") != expected):
                raise SmokeBlocked("sram-consumption", "fresh guest readback does not match the saved SRAM bytes")
        if sha256(config) != config_digest:
            raise SmokeBlocked("identity", "fresh-reader configuration changed during execution")
        exit_code = owner.quit(args.timeout)
    finally:
        owner.cleanup()
        if process is not None and exit_code is None:
            exit_code = owner.exit_code
    if exit_code != 0:
        raise SmokeBlocked("unload", "fresh SRAM reader did not exit cleanly")
    after = frontend_sram_snapshot(savefiles)
    if after is None or after.get("sha256") != before.get("sha256"):
        raise SmokeBlocked("sram-consumption", "read-only fresh guest changed the persisted SRAM bytes")
    return {"status": "consumed-before-write", "pid": process.pid,
            "input_mask": 0, "input_samples": len(input_records),
            "startup_observation_epoch": startup["observation_epoch"],
            "reset_action": first_read["reset_action"],
            "reset_video_sequence": first_read["successful_video_sequence"],
            "state_container_sha256": state["container_sha256"],
            "guest_readback": state["guest_readback"],
            "sram_sha256": after["sha256"], "frontend_exit_code": exit_code}


def _run_sram_policy_case(args: argparse.Namespace, *, base: Path,
                          executable: Path, core: Path, content: Path,
                          observed_core: Path, identity: dict[str, str],
                          observed_digest: str, witness: Path,
                          witness_digest: str, content_digest: str,
                          block_sram_overwrite: bool) -> dict[str, object]:
    policy = "preserve-current" if block_sram_overwrite else "restore-history"
    run_id = hashlib.sha256(os.urandom(16)).hexdigest()[:12]
    work = base / f"policy-{policy}-{run_id}"
    work.mkdir(mode=0o700)
    savefiles = work / "savefiles"
    savefiles.mkdir(mode=0o700)
    seed = _run_sram_seed_frontend(
        args, base=base, run_id=f"policy-{run_id}", executable=executable,
        core=core, content=content, observed_core=observed_core,
        identity=identity, observed_digest=observed_digest, witness=witness,
        witness_digest=witness_digest, content_digest=content_digest,
        savefiles=savefiles)
    config_work = work / "writer"
    config_work.mkdir(mode=0o700)
    config, captures = _continuation_work_tree(
        config_work, savefiles, block_sram_overwrite=block_sram_overwrite)
    savestates = config_work / "savestates"
    config_bytes = read_private_regular_file(config, 12 * 1024)
    config_digest = hashlib.sha256(config_bytes).hexdigest()
    if not validate_active_config_destinations(
            config_bytes.decode("utf-8"), config_work, captures,
            savefiles=savefiles, savestates=savestates, public_state=True,
            block_sram_overwrite=block_sram_overwrite, autosave_interval=0):
        raise SmokeBlocked("operation-matrix", "effective SRAM policy configuration failed validation")
    log = config_work / "retroarch.log"
    process_log = config_work / "process-output.log"
    invocation = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
    owner = OwnedContinuationFrontend(
        args, executable=executable, content=content,
        observed_core=observed_core, identity=identity, config=config,
        log=log, process_log=process_log, observed_digest=observed_digest,
        witness=witness, witness_digest=witness_digest,
        content_digest=content_digest, core=core, failure_root=base)
    process: subprocess.Popen[bytes] | None = None
    exit_code: int | None = None
    observations: dict[str, object] | None = None
    try:
        owner.start()
        process = owner.process
        if process is None:
            raise SmokeBlocked("launch", "owned policy frontend did not start")
        deadline = owner.deadline
        launched_config_digest = owner.config_digest
        if launched_config_digest != config_digest:
            raise SmokeBlocked("identity", "launch configuration identity changed")
        startup = owner.ready(invocation)
        with HeldMVSKeys(process) as keys:
            branch_a = reset_guest_under_mask(keys, 64, log, process,
                                              invocation, deadline,
                                              via_native_menu=True)
            if (branch_a.get("sampled_mask") != 64 or
                    branch_a.get("observation_epoch", 0) <=
                    startup.get("observation_epoch", 0)):
                raise SmokeBlocked(
                    "continuation-observations",
                    "A policy branch lacks a new reset epoch under held A")
            keys.set_mask(0)
            state_started_ns = time.time_ns()
            state_a_candidates = _save_state_file(
                keys, log, savestates, 1, state_started_ns, process, deadline,
                via_native_menu=True)
            state_a = state_a_candidates[0]
            if state_a["sram_outcome"] != "A" or state_a["guest_readback"] != "A":
                raise SmokeBlocked("state-container", "actual A save state lacks matching SRAM and guest effects")
            state_a_capture = state_a

            branch_b = reset_guest_under_mask(keys, 128, log, process,
                                              invocation, deadline,
                                              via_native_menu=True)
            keys.set_mask(0)
            press_owned_key(keys, STATE_SLOT_INCREASE_KEY_CODE, KEY_HOLD_SECONDS)
            states = _save_state_file(
                keys, log, savestates, 2, state_started_ns, process, deadline,
                via_native_menu=True)
            state_a = next((item for item in states if item["sram_outcome"] == "A"), None)
            state_b = next((item for item in states if item["sram_outcome"] == "B"), None)
            if (state_a is None or state_b is None or
                    state_a["container_sha256"] == state_b["container_sha256"] or
                    state_a["container_sha256"] != state_a_capture["container_sha256"] or
                    state_a["mem_sha256"] != state_a_capture["mem_sha256"] or
                    state_a["guest_readback"] != "A" or state_b["guest_readback"] != "B"):
                raise SmokeBlocked("state-container", "actual A/B state files are not distinguishable")
            if (state_a["name"] != f"{content.stem}.state" or
                    state_b["name"] != f"{content.stem}.state1"):
                raise SmokeBlocked(
                    "state-container",
                    "actual A/B frontend state files do not match pinned slots 0 and 1")

            # Pause, select the historical A state, then serialize while paused
            # to observe RetroArch's effective policy copy before later input.
            press_owned_menu_key(keys, PAUSE_KEY_CODE)
            press_owned_menu_key(keys, STATE_SLOT_DECREASE_KEY_CODE)
            invoke_native_load_state_menu(process)
            wait_for_continuation_restore_states(log, 1, process, deadline)
            # RetroArch has returned to slot 0 with the loaded historical A
            # state. Snapshot the post-load policy result over that same file;
            # the original A/B containers are already retained in memory. A
            # LOAD_STATE command first serializes the undo buffer, so count
            # state saves only after its restore marker before waiting for this
            # separate post-load snapshot.
            postload_save_baseline = continuation_event_count(
                read_frontend_log(log), "S")
            state_candidates = _save_state_file(
                keys, log, savestates, 2, state_started_ns, process, deadline,
                via_native_menu=True, event_count=postload_save_baseline + 1)
            postload = [item for item in state_candidates if item["name"] == state_a["name"]]
            if len(postload) != 1 or postload[0]["guest_readback"] != "A":
                raise SmokeBlocked("state-container", "effective post-load state snapshot is missing")
            effective = postload[0]
            requested_future_masks = (0, 64, 128, 32)
            keys.set_mask(0)
            for index, mask in enumerate(requested_future_masks):
                keys.set_mask(mask)
                press_owned_key(keys, FRAME_ADVANCE_KEY_CODE)
                wait_for_continuation_frame(log, index + 1, process, deadline)
                time.sleep(FRAME_ADVANCE_RELEASE_SECONDS)
            keys.set_mask(0)
            press_owned_key(keys, PAUSE_KEY_CODE)
            load_log = read_frontend_log(log)
            try:
                observations = parse_continuation_observations(load_log)
            except SmokeBlocked:
                preserve_continuation_failure_log(base, log)
                raise
            if ([frame["input_mask"] for frame in observations["frames"]] !=
                    list(requested_future_masks) or len(observations["paused_states"]) != 1):
                raise SmokeBlocked(
                    "continuation-observations",
                    "load policy input or effective state evidence differs",
                    diagnostic={
                        "expected_input_masks": list(requested_future_masks),
                        "observed_input_masks": [frame["input_mask"]
                                                 for frame in observations["frames"]],
                        "paused_state_count": len(observations["paused_states"]),
                    },
                )
            loaded_state = observations["restore"]["state"]
            if loaded_state != state_a_capture["mem"]:
                raise SmokeBlocked(
                    "continuation-observations",
                    "load payload does not match the exact captured A state file MEM",
                    diagnostic={
                        "state_a_container_sha256": state_a_capture["container_sha256"],
                        "state_a_mem_sha256": state_a_capture["mem_sha256"],
                        "load_payload_sha256": hashlib.sha256(loaded_state).hexdigest(),
                    },
                )
            require_matching_frontend_mem(loaded_state, state_a["mem"])
            if not block_sram_overwrite:
                if effective.get("save_file_changed") is not True:
                    raise SmokeBlocked(
                        "state-container", "post-load state file was not rewritten by its Save State event")
                require_matching_frontend_mem(effective["mem"], state_a["mem"])
                policy_claim = "historical SRAM and machine state restored"
            else:
                expected_hybrid = native_state_with_save_ram(state_a["mem"], state_b["mem"])
                effective_machine_matches = (
                    native_state_without_save_ram(effective["mem"]) ==
                    native_state_without_save_ram(expected_hybrid))
                effective_sram_matches = (
                    extract_mvs_save_ram(effective["mem"]) ==
                    extract_mvs_save_ram(state_b["mem"]))
                if (effective.get("save_file_changed") is not True or
                        not effective_machine_matches or not effective_sram_matches):
                    raise SmokeBlocked(
                        "continuation-observations",
                        "preserve-current route did not produce the expected hybrid",
                        diagnostic={
                            "state_a_container_sha256": state_a_capture["container_sha256"],
                            "state_a_mem_sha256": state_a_capture["mem_sha256"],
                            "state_b_container_sha256": state_b["container_sha256"],
                            "load_payload_sha256": hashlib.sha256(loaded_state).hexdigest(),
                            "load_payload_matches_captured_a_mem": True,
                            "postload_state_container_sha256": effective["container_sha256"],
                            "postload_state_mem_sha256": effective["mem_sha256"],
                            "postload_state_file_changed_after_save_event":
                                effective.get("save_file_changed") is True,
                            "postload_machine_matches_hybrid": effective_machine_matches,
                            "postload_sram_matches_current_b": effective_sram_matches,
                        },
                    )
                policy_claim = "historical machine state with current SRAM retained; exact historical output withheld"
            witness_result = invoke_frontend_native_witness(
                witness, content, effective["mem"], observations, config_work,
                f"actual-{policy}")

            # The pinned 1.22.2 display-list source places these five rows in
            # the exact order below. The config hides every earlier Quick Menu
            # item and the nested savestate submenu, so four Down presses from
            # the initial State Slot row select Undo Load State.
            activate_owned_menu_item(keys, UNDO_LOAD_MENU_DOWN_PRESSES)
            restores = wait_for_continuation_restore_states(log, 2, process, deadline)
            final_log = read_frontend_log(log)
            undo_evidence = validate_undo_load_restore_history(restores, state_a["mem"])
            menu_close_baseline = len(read_frontend_log(log))
            menu_close = wait_for_owned_quick_menu_release(
                process, log, menu_close_baseline, deadline)
            # Capture actual live MEM after Undo Load State, independently of
            # the retro_unserialize payload. The retained A bytes are already
            # in memory, so reuse slot 0 rather than relying on another hotkey
            # slot change while the frontend returns from its menu.
            final_states = _save_state_file(
                keys, log, savestates, 2, state_started_ns, process, deadline,
                via_native_menu=True, event_count=6)
            final_live_states = [item for item in final_states
                                 if item["name"] == state_a["name"] and
                                 item.get("save_file_changed") is True and
                                 item["container_sha256"] != state_a["container_sha256"]]
            if (len(final_live_states) != 1 or
                    final_live_states[0]["guest_readback"] != "B" or
                    final_live_states[0]["sram_outcome"] != "B"):
                raise SmokeBlocked(
                    "sram-persistence",
                    "new frontend state immediately before quit did not contain live B guest/SRAM",
                    diagnostic={
                    "final_state_count": len(final_live_states),
                        "live_guest_readback": (final_live_states[0]["guest_readback"]
                                                if final_live_states else None),
                        "live_sram_outcome": (final_live_states[0]["sram_outcome"]
                                              if final_live_states else None),
                    },
                )
            final_live_state = final_live_states[0]

        if sha256(config) != config_digest or sha256(content) != content_digest or \
                sha256(observed_core) != observed_digest or sha256(witness) != witness_digest:
            raise SmokeBlocked("identity", "SRAM policy evidence input changed during execution")
        exit_code = owner.quit(args.timeout)
    except SmokeBlocked:
        preserve_continuation_failure_log(base, log)
        raise
    finally:
        owner.cleanup()
        if process is not None and exit_code is None:
            exit_code = owner.exit_code
    if exit_code != 0:
        raise SmokeBlocked("unload", "SRAM policy frontend did not exit cleanly")
    sram_exit = _clean_exit_sram(savefiles, expected_outcome="B")
    raw_after_exit = frontend_sram_snapshot(savefiles)
    try:
        final_sram_evidence = validate_final_policy_sram(
            final_live_state["mem"], raw_after_exit, "B")
    except SmokeBlocked as error:
        raise SmokeBlocked(
            "sram-persistence",
            "clean-exit raw SRAM differs from the new native MEM state captured before quit",
            diagnostic={"clean_exit_snapshot": sram_exit,
                        "final_live_disk_comparison": error.diagnostic},
        ) from error
    if (sram_exit.get("status") != "persisted" or raw_after_exit is None or
            raw_after_exit.get("sha256") != sram_exit.get("sha256")):
        raise SmokeBlocked(
            "sram-persistence", "clean-exit SRAM identity changed before fresh consumption",
            diagnostic={"clean_exit_snapshot": sram_exit,
                        "quiescent_snapshot_sha256": (raw_after_exit.get("sha256")
                                                       if raw_after_exit else None),
                        "final_live_state_sha256": final_live_state["mem_sha256"]},
        )
    reader = _run_fresh_sram_reader(
        args, base=base, savefiles=savefiles, executable=executable, core=core,
        content=content, observed_core=observed_core, identity=identity,
        observed_digest=observed_digest, witness=witness,
        witness_digest=witness_digest, content_digest=content_digest,
        expected="B")
    final_log = read_frontend_log(log)
    restores = parse_continuation_restore_states(final_log)
    queries = parse_frontend_save_ram_queries(final_log)
    raw_after_reader = frontend_sram_snapshot(savefiles)
    if raw_after_reader is None or raw_after_reader["sha256"] != sram_exit["sha256"]:
        raise SmokeBlocked("sram-persistence", "raw SRAM identity changed across quiescent teardown")
    return {
        "status": "pass", "policy": policy, "block_sram_overwrite": block_sram_overwrite,
        "startup_observation_epoch": startup["observation_epoch"],
        "reset_observation_epochs": [branch_a["observation_epoch"],
                                     branch_b["observation_epoch"]],
        "reset_action": branch_a["reset_action"],
        "reset_menu_diagnostics": [
            {"menu": branch_a.get("reset_menu_probe"),
             "pending_sample": branch_a.get("reset_pending_sample")},
            {"menu": branch_b.get("reset_menu_probe"),
             "pending_sample": branch_b.get("reset_pending_sample")}],
        "state_menu_actions": {
            "save": "RetroArch stdin SAVE_STATE",
            "load": "RetroArch stdin LOAD_STATE",
        },
        "state_slots": {"A": {"slot": 0, "file": state_a["name"]},
                        "B": {"slot": 1, "file": state_b["name"]},
                        "policy_load": 0},
        "claim": policy_claim, "identity": identity,
        "sram_seed": seed,
        "state_a_sha256": state_a["container_sha256"],
        "state_a_captured_file": {
            "container_sha256": state_a_capture["container_sha256"],
            "mem_sha256": state_a_capture["mem_sha256"],
            "rewritten_by_save_event": state_a_capture.get("save_file_changed") is True,
        },
        "state_b_sha256": state_b["container_sha256"],
        "load_payload_sha256": hashlib.sha256(restores[0]).hexdigest(),
        "load_payload_matches_captured_a_mem": restores[0] == state_a_capture["mem"],
        "undo_load_payload_sha256": hashlib.sha256(restores[1]).hexdigest(),
        "effective_state_sha256": effective["mem_sha256"],
        "effective_state_file": {
            "container_sha256": effective["container_sha256"],
            "mem_sha256": effective["mem_sha256"],
            "rewritten_by_postload_save_event": effective.get("save_file_changed") is True,
        },
        "effective_sram": public_save_guest_sram_outcome(effective["mem"]),
        "effective_guest_readback": effective["guest_readback"],
        "undo_kind": "Quick Menu Undo Load State; Undo Save State not selected",
            "undo_menu_close": menu_close,
        "undo_guest_readback": undo_evidence["undo_guest_readback"],
        "undo_sram_outcome": undo_evidence["undo_sram_outcome"],
        "undo_distinct_non_sram_machine_state": undo_evidence[
            "distinct_non_sram_machine_state"],
        "final_live_state": {
            "slot": state_a["name"],
            "container_sha256": final_live_state["container_sha256"],
            "native_mem_sha256": final_live_state["mem_sha256"],
            "guest_readback": final_live_state["guest_readback"],
            "sram_outcome": final_live_state["sram_outcome"],
            "sram_sha256": hashlib.sha256(
                extract_mvs_save_ram(final_live_state["mem"])).hexdigest(),
        },
        "native_witness": witness_result,
        "frontend_save_ram_queries": queries,
        "retained_sram_ordering": {
            "save_ram_queries_precede_first_restore": final_log.find(b"frontend queried MVS SAVE_RAM data") < final_log.find(b"continuation R "),
            "restore_count": len(restores), "frontend_exit_code": exit_code,
            "raw_file_read_after_frontend_exit": True,
            "fresh_frontend_pid": reader["pid"],
            "fresh_guest_consumed_before_write": reader["status"] == "consumed-before-write",
        },
        "sram_exit": sram_exit, "final_live_disk_comparison": final_sram_evidence,
        "fresh_reader": reader,
        "input_probes": {"save_a_video": branch_a["successful_video_sequence"],
                         "save_b_video": branch_b["successful_video_sequence"]},
    }


def _run_fresh_sram_policy_case(args: argparse.Namespace, *, base: Path,
                               policy: str,
                               production_control: dict[str, object]
                               ) -> dict[str, object]:
    if policy not in {"restore-history", "preserve-current"}:
        raise SmokeBlocked("sram-policy", "unknown fresh-process SRAM policy")
    attempt: dict[str, object] = {
        "schema_version": 1, "mode": "sram-policy-case", "status": "running",
        "invocation_id": hashlib.sha256(os.urandom(24)).hexdigest()[:24],
    }
    result = _run_private_state_transaction(
        args, base, attempt, sram_policy=policy,
        production_control=production_control)
    if (result.get("status") != "pass" or result.get("policy") != policy or
            not isinstance(result.get("fresh_process_lifecycle"), dict)):
        raise SmokeBlocked("sram-policy", "fresh-process SRAM policy case did not pass")
    return {"case_invocation_id": attempt["invocation_id"], **result}


def run_sram_policies(args: argparse.Namespace) -> dict[str, object]:
    validate_continuation_operation_matrix(
        "sram-policies", state_operations=True, autosave_interval=0,
        external_sram_write=False)
    base, report_path = private_public_state_workspace(getattr(args, "report", None))
    attempt: dict[str, object] = {"schema_version": 1, "mode": "sram-policies",
                                  "status": "running",
                                  "invocation_id": hashlib.sha256(os.urandom(24)).hexdigest()[:24]}
    try:
        executable, core, content, observed_core, identity, observed_digest, \
            witness_digest, content_digest = _continuation_identity(args, attempt)
        # Match the proven public-state lane: an isolated production-core
        # invocation establishes normal content loading/unloading before the
        # observed core performs its frontend state operations.
        refuse_stacked_launch()
        production = _run_private_state_production_control(
            args, base, executable=executable, core=core, content=content,
            identity=identity, content_digest=content_digest, attempt=attempt)
        if (production.get("frontend_unloaded") is not True or
                not isinstance(production.get("identity"), dict) or
                production["identity"].get("core_sha256") != identity["core_sha256"]):
            raise SmokeBlocked("production-control", "separate production-core frontend smoke did not unload cleanly")
        attempt["production_control"] = {
            "status": production.get("status"),
            "frontend_unloaded": production.get("frontend_unloaded"),
            "core_sha256": production["identity"].get("core_sha256"),
            "content_sha256": content_digest,
        }
        results = []
        for policy in ("restore-history", "preserve-current"):
            results.append(_run_fresh_sram_policy_case(
                args, base=base, policy=policy, production_control=production))
        result: dict[str, object] = {"status": "pass", "mode": "sram-policies",
                                     "identity": identity,
                                     "production_control": attempt["production_control"],
                                     "policies": results}
        attempt.update(status="pass", result=result)
        write_private_public_state_report(report_path, attempt)
        return result
    except SmokeBlocked as error:
        attempt.update(status="fail", stage=error.stage,
                       reason=sanitize_diagnostic_text(str(error)),
                       identity=attempt.get("identity", {}))
        diagnostic = _private_state_diagnostic_record(error.diagnostic)
        if diagnostic is not None:
            attempt["diagnostic"] = diagnostic
        write_private_public_state_report(report_path, attempt)
        raise
    except Exception as error:
        attempt.update(status="fail", stage="internal",
                       reason=f"execution failed ({type(error).__name__})",
                       identity=attempt.get("identity", {}))
        write_private_public_state_report(report_path, attempt)
        raise


def run_focused_reset_control(args: argparse.Namespace) -> dict[str, object]:
    """Run one scoped RESET/SAVE_STATE/QUIT and prove normal SRAM writeback."""
    validate_continuation_operation_matrix(
        "sram-policies", state_operations=True, autosave_interval=0,
        external_sram_write=False)
    base, report_path = private_public_state_workspace(getattr(args, "report", None))
    attempt: dict[str, object] = {
        "schema_version": 1, "mode": "focused-reset-control", "status": "running",
        "invocation_id": hashlib.sha256(os.urandom(24)).hexdigest()[:24],
    }
    started = time.monotonic()
    failure_log: Path | None = None
    try:
        executable, core, content, observed_core, identity, observed_digest, \
            witness_digest, content_digest = _continuation_identity(args, attempt)
        work = base / f"focused-reset-{attempt['invocation_id']}"
        work.mkdir(mode=0o700)
        savefiles = work / "savefiles"
        savefiles.mkdir(mode=0o700)
        config, captures = _continuation_work_tree(
            work, savefiles, state_route=True, autosave_interval=0)
        log = work / "retroarch.log"
        process_log = work / "process-output.log"
        failure_log = log
        invocation = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
        processes_before = running_retroarch_pids()
        with OwnedContinuationFrontend(
                args, executable=executable, content=content,
                observed_core=observed_core, identity=identity, config=config,
                log=log, process_log=process_log, observed_digest=observed_digest,
                witness=args.witness.resolve(), witness_digest=witness_digest,
                content_digest=content_digest, core=core, failure_root=base) as owner:
            if sha256(config) != owner.config_digest:
                raise SmokeBlocked("identity", "focused route configuration changed during launch")
            process = owner.process
            if process is None:
                raise SmokeBlocked("launch", "owned frontend launch returned no process")
            startup = owner.ready(invocation)
            with HeldMVSKeys(process) as keys:
                # GET_STATUS crashes the exact pinned 1.22.2 build after
                # startup; the completed neutral guest frame is the route's
                # non-invasive running-state witness.
                owner.status = "neutral-completed-frame-observed"
                reset = reset_guest_under_mask(
                    keys, 64, log, process, invocation, owner.deadline,
                    via_native_menu=True)
                if (reset.get("sampled_mask") != 64 or
                        reset.get("observation_epoch", 0) <=
                        startup.get("observation_epoch", 0)):
                    raise SmokeBlocked(
                        "continuation-observations",
                        "focused reset did not create a new observed epoch under held A")
                keys.set_mask(0)
                state_started_ns = time.time_ns()
                states = _save_state_file(
                    keys, log, work / "savestates", 1, state_started_ns,
                    process, owner.deadline, via_native_menu=True)
                state = states[0]
                focused_state = validate_focused_reset_state(state)
            if frontend_exited(process) or running_retroarch_pids() != {process.pid}:
                raise SmokeBlocked(
                    "continuation-observations",
                    "frontend process identity changed before focused QUIT")
            if frontend_sram_snapshot(savefiles) is not None:
                raise SmokeBlocked(
                    "sram-persistence",
                    "focused raw SRAM appeared before normal frontend QUIT")
            owner.quit(args.timeout)
        if owner.exit_code != 0:
            raise SmokeBlocked("unload", "focused frontend did not exit cleanly")
        persisted = _clean_exit_sram(savefiles, expected_outcome="A")
        if persisted.get("status") != "persisted":
            raise SmokeBlocked(
                "sram-persistence",
                "normal stdin QUIT did not write the focused A SRAM bytes",
                diagnostic=persisted)
        if running_retroarch_pids():
            raise SmokeBlocked("unload", "RetroArch process remained after focused QUIT")
        result: dict[str, object] = {
            "status": "pass", "mode": "focused-reset-control",
            "claim": "one frontend reset under held A, actual state save, and raw A SRAM writeback on stdin QUIT",
            "identity": identity,
            "version_reply": owner.version,
            "startup_status": owner.status,
            "commands": owner.command_trace,
            "startup_observation_epoch": startup["observation_epoch"],
            "reset_observation_epoch": reset["observation_epoch"],
            "reset_action": reset["reset_action"],
            "state_container_sha256": focused_state["container_sha256"],
            "state_guest_readback": focused_state["guest_readback"],
            "state_sram_outcome": focused_state["sram_outcome"],
            "raw_sram_files_before_quit": 0,
            "same_owned_pid_for_reset_and_save": process.pid,
            "frontend_exit_code": owner.exit_code,
            "writeback": persisted,
            "process_count": {"before": len(processes_before),
                              "owned_peak": 1, "after": len(running_retroarch_pids())},
            "elapsed_ms": round((time.monotonic() - started) * 1000),
            "configuration_sha256": owner.config_digest,
        }
        attempt.update(status="pass", result=result)
        write_private_public_state_report(report_path, attempt)
        return result
    except SmokeBlocked as error:
        if failure_log is not None:
            preserve_continuation_failure_log(base, failure_log)
        attempt.update(status="fail", stage=error.stage,
                       reason=sanitize_diagnostic_text(str(error)),
                       identity=attempt.get("identity", {}))
        if error.diagnostic is not None:
            attempt["diagnostic"] = error.diagnostic
        write_private_public_state_report(report_path, attempt)
        raise
    except Exception as error:
        if failure_log is not None:
            preserve_continuation_failure_log(base, failure_log)
        attempt.update(status="fail", stage="internal",
                       reason=f"execution failed ({type(error).__name__})",
                       identity=attempt.get("identity", {}))
        write_private_public_state_report(report_path, attempt)
        raise


def run_focused_undo_control(args: argparse.Namespace) -> dict[str, object]:
    """Reproduce A/B save, load, real Undo Load, menu close and live B save."""
    validate_continuation_operation_matrix(
        "focused-undo-control", state_operations=True, autosave_interval=0,
        external_sram_write=False)
    base, report_path = private_public_state_workspace(getattr(args, "report", None))
    attempt: dict[str, object] = {
        "schema_version": 1, "mode": "focused-undo-control", "status": "running",
        "invocation_id": hashlib.sha256(os.urandom(24)).hexdigest()[:24],
    }
    started = time.monotonic()
    failure_log: Path | None = None
    try:
        executable, core, content, observed_core, identity, observed_digest, \
            witness_digest, content_digest = _continuation_identity(args, attempt)
        work = base / f"focused-undo-{attempt['invocation_id']}"
        work.mkdir(mode=0o700)
        savefiles = work / "savefiles"
        savefiles.mkdir(mode=0o700)
        config, captures = _continuation_work_tree(
            work, savefiles, state_route=True, block_sram_overwrite=False,
            autosave_interval=0)
        log = work / "retroarch.log"
        process_log = work / "process-output.log"
        failure_log = log
        savestates = work / "savestates"
        invocation = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
        state_started_ns = time.time_ns()
        processes_before = running_retroarch_pids()
        owner = OwnedContinuationFrontend(
            args, executable=executable, content=content,
            observed_core=observed_core, identity=identity, config=config,
            log=log, process_log=process_log, observed_digest=observed_digest,
            witness=args.witness.resolve(), witness_digest=witness_digest,
            content_digest=content_digest, core=core, failure_root=base)
        with owner:
            if sha256(config) != owner.config_digest:
                raise SmokeBlocked("identity", "focused undo configuration changed during launch")
            process = owner.process
            if process is None:
                raise SmokeBlocked("launch", "focused undo frontend launch returned no process")
            deadline = owner.deadline
            startup = owner.ready(invocation)
            with HeldMVSKeys(process) as keys:
                branch_a = reset_guest_under_mask(
                    keys, 64, log, process, invocation, deadline, via_native_menu=True)
                keys.set_mask(0)
                saved_a = _save_state_file(
                    keys, log, savestates, 1, state_started_ns, process, deadline,
                    via_native_menu=True)[0]
                if saved_a["sram_outcome"] != "A":
                    raise SmokeBlocked(
                        "state-container", "focused Undo Load A state lacks SRAM A")

                branch_b = reset_guest_under_mask(
                    keys, 128, log, process, invocation, deadline, via_native_menu=True)
                keys.set_mask(0)
                baseline = len(read_frontend_log(log))
                slot_plus = owner.send("STATE_SLOT_PLUS")
                slot_plus_frame = wait_for_neutral_mvs_guest_frames(
                    log, process, baseline, 1, deadline)[0]
                saved_states = _save_state_file(
                    keys, log, savestates, 2, state_started_ns, process, deadline,
                    via_native_menu=True)
                saved_a = next((state for state in saved_states
                                if state["name"] == f"{content.stem}.state"), None)
                saved_b = next((state for state in saved_states
                                if state["name"] == f"{content.stem}.state1"), None)
                if (saved_a is None or saved_b is None or
                        saved_a["sram_outcome"] != "A" or
                        saved_b["sram_outcome"] != "B" or
                        saved_a["container_sha256"] == saved_b["container_sha256"]):
                    raise SmokeBlocked(
                        "state-container", "focused Undo Load did not produce distinct A/B state files")

                baseline = len(read_frontend_log(log))
                slot_minus = owner.send("STATE_SLOT_MINUS")
                slot_minus_frame = wait_for_neutral_mvs_guest_frames(
                    log, process, baseline, 1, deadline)[0]
                owner.send("LOAD_STATE")
                load_restore_states = wait_for_continuation_restore_states(
                    log, 1, process, deadline)
                if (len(load_restore_states) != 1 or
                        load_restore_states[0] != saved_a["mem"]):
                    raise SmokeBlocked(
                        "continuation-observations", "focused Load State did not restore the saved A state")

                activate_owned_menu_item(keys, UNDO_LOAD_MENU_DOWN_PRESSES)
                restores = wait_for_continuation_restore_states(
                    log, 2, process, deadline)
                undo = validate_focused_undo_load_history(restores, saved_a["mem"])
                menu_close_baseline = len(read_frontend_log(log))
                menu_close = wait_for_owned_quick_menu_release(
                    process, log, menu_close_baseline, deadline)

                save_baseline = continuation_event_count(read_frontend_log(log), "S")
                final_states = _save_state_file(
                    keys, log, savestates, 2, state_started_ns, process, deadline,
                    via_native_menu=True, event_count=save_baseline + 1)
                final_live = [state for state in final_states
                              if state["name"] == f"{content.stem}.state" and
                              state.get("save_file_changed") is True and
                              state["container_sha256"] != saved_a["container_sha256"]]
                if (len(final_live) != 1 or final_live[0]["sram_outcome"] != "B" or
                        final_live[0]["guest_readback"] not in (None, "B")):
                    raise SmokeBlocked(
                        "sram-persistence",
                        "post-undo actual state save did not contain live B guest/SRAM",
                        diagnostic={
                            "final_state_count": len(final_live),
                            "live_guest_readback": (final_live[0]["guest_readback"]
                                                    if final_live else None),
                            "live_sram_outcome": (final_live[0]["sram_outcome"]
                                                  if final_live else None),
                        },
                    )
                final_live = final_live[0]

            if (frontend_exited(process) or running_retroarch_pids() != {process.pid} or
                    sha256(config) != owner.config_digest or
                    sha256(content) != content_digest or
                    sha256(observed_core) != observed_digest or
                    sha256(args.witness.resolve()) != witness_digest):
                raise SmokeBlocked(
                    "identity", "focused undo frontend or evidence identity changed before QUIT")
            if frontend_sram_snapshot(savefiles) is not None:
                raise SmokeBlocked(
                    "sram-persistence", "focused raw SRAM appeared before normal frontend QUIT")
            owner.quit(args.timeout)
        if owner.exit_code != 0:
            raise SmokeBlocked("unload", "focused undo frontend did not exit cleanly")
        persisted = _clean_exit_sram(savefiles, expected_outcome="B")
        if persisted.get("status") != "persisted" or running_retroarch_pids():
            raise SmokeBlocked(
                "sram-persistence", "focused undo normal QUIT did not persist B and reap RetroArch",
                diagnostic=persisted)
        result: dict[str, object] = {
            "status": "pass", "mode": "focused-undo-control",
            "claim": "one frontend saved A/B, loaded A, performed actual Quick Menu Undo Load, saved live B SRAM, and wrote B on normal QUIT; initial raw SRAM readback is not claimed",
            "identity": identity,
            "version_reply": owner.version,
            "commands": owner.command_trace,
            "startup_observation_epoch": startup["observation_epoch"],
            "reset_observation_epochs": [branch_a["observation_epoch"],
                                         branch_b["observation_epoch"]],
            "state_a_sha256": saved_a["container_sha256"],
            "state_b_sha256": saved_b["container_sha256"],
            "load_restore_sha256": hashlib.sha256(load_restore_states[0]).hexdigest(),
            "undo_restore_sha256": hashlib.sha256(restores[1]).hexdigest(),
            "undo_guest_readback": undo["undo_guest_readback"],
            "undo_sram_outcome": undo["undo_sram_outcome"],
            "undo_distinct_non_sram_machine_state": undo[
                "distinct_non_sram_machine_state"],
            "menu_close": menu_close,
            "slot_commands": {"plus": slot_plus, "plus_frame": slot_plus_frame,
                              "minus": slot_minus, "minus_frame": slot_minus_frame},
            "final_live_state": {
                "container_sha256": final_live["container_sha256"],
                "mem_sha256": final_live["mem_sha256"],
                "guest_readback": final_live["guest_readback"],
                "sram_outcome": final_live["sram_outcome"],
            },
            "frontend_exit_code": owner.exit_code,
            "writeback": persisted,
            "process_count": {"before": len(processes_before), "owned_peak": 1,
                              "after": len(running_retroarch_pids())},
            "elapsed_ms": round((time.monotonic() - started) * 1000),
            "configuration_sha256": owner.config_digest,
        }
        attempt.update(status="pass", result=result)
        write_private_public_state_report(report_path, attempt)
        return result
    except SmokeBlocked as error:
        if failure_log is not None:
            preserve_continuation_failure_log(base, failure_log)
        attempt.update(status="fail", stage=error.stage,
                       reason=sanitize_diagnostic_text(str(error)),
                       identity=attempt.get("identity", {}))
        if error.diagnostic is not None:
            attempt["diagnostic"] = error.diagnostic
        write_private_public_state_report(report_path, attempt)
        raise
    except Exception as error:
        if failure_log is not None:
            preserve_continuation_failure_log(base, failure_log)
        attempt.update(status="fail", stage="internal",
                       reason=f"execution failed ({type(error).__name__})",
                       identity=attempt.get("identity", {}))
        write_private_public_state_report(report_path, attempt)
        raise


def _run_sram_seed_frontend(args: argparse.Namespace, *, base: Path,
                            run_id: str,
                            executable: Path, core: Path, content: Path,
                            observed_core: Path, identity: dict[str, str],
                            observed_digest: str, witness: Path,
                            witness_digest: str, content_digest: str,
                            savefiles: Path, input_mask: int = 64,
                            expected_outcome: str = "A",
                            starting_sram_sha256: str | None = None,
                            include_state_payload: bool = False,
                            known_incoming_sram: bytes | None = None) -> dict[str, object]:
    """Seed one isolated SRAM outcome through normal frontend exit writeback."""
    expected_masks = {"A": 64, "B": 128}
    if (expected_outcome not in expected_masks or
            input_mask != expected_masks[expected_outcome] or
            type(include_state_payload) is not bool):
        raise SmokeBlocked("sram-persistence", "unsupported isolated SRAM seed request")
    initial_sram = frontend_sram_snapshot(savefiles)
    if known_incoming_sram is not None:
        _public_writer_expected_sram(known_incoming_sram, expected_outcome)
        if ((initial_sram is None and known_incoming_sram != bytes(0x10000)) or
                (initial_sram is not None and initial_sram.get("sha256") !=
                 hashlib.sha256(known_incoming_sram).hexdigest())):
            raise SmokeBlocked("sram-persistence", "public writer incoming SRAM differs from its independent history")
    if starting_sram_sha256 is None:
        if initial_sram is not None:
            raise SmokeBlocked("sram-persistence", "seed workspace contains unapproved starting SRAM")
    elif (initial_sram is None or
          initial_sram.get("sha256") != starting_sram_sha256):
        raise SmokeBlocked("sram-persistence", "seed workspace SRAM identity is stale")
    work = base / f"sram-seed-{run_id}"
    work.mkdir(mode=0o700)
    config_work = work / "writer"
    config_work.mkdir(mode=0o700)
    config, _ = _continuation_work_tree(
        config_work, savefiles, state_route=True,
        periodic_save=False, autosave_interval=0,
        catalog_core=observed_core, catalog_core_sha256=observed_digest)
    savestates = config_work / "savestates"
    log = config_work / "retroarch.log"
    process_log = config_work / "process-output.log"
    owner = OwnedContinuationFrontend(
        args, executable=executable, content=content,
        observed_core=observed_core, identity=identity, config=config,
        log=log, process_log=process_log, observed_digest=observed_digest,
        witness=witness, witness_digest=witness_digest,
        content_digest=content_digest, core=core, failure_root=base,
        process_local=True, frame_limit=1024, catalog_required=True)
    invocation = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
    collector = MVSObservationCollector(None, log, invocation)
    process: subprocess.Popen[bytes] | None = None
    exit_code: int | None = None
    try:
        owner.start()
        process = owner.process
        if process is None:
            raise SmokeBlocked("launch", "owned SRAM seed frontend did not start")
        deadline = owner.deadline
        config_digest = owner.config_digest
        startup = owner.ready(invocation)
        collector.process = process
        collector.drain()
        owner.send("PAUSE_TOGGLE")
        _wait_for_private_paused_mvs_frontend(owner, collector)
        replay_path = savestates / f"{content.stem}.replay0"
        seed_replay = start_private_bsv_replay(
            owner, replay_path,
            [0, *([input_mask] * PROCESS_LOCAL_SEED_HOLD_FRAMES), 0, 0, 0])
        owner.send("FRAMEADVANCE")
        first_seed_frame = wait_for_mvs_completed_mask(
            log, input_mask, -1, process, invocation, deadline)
        if first_seed_frame.get("sampled_mask") != input_mask:
            raise SmokeBlocked("sram-persistence", "SRAM seed BSV did not hold its branch mask at the paused boundary")
        if not owner.query("GET_STATUS").startswith("GET_STATUS PAUSED "):
            raise SmokeBlocked("input", "SRAM seed BSV frame step did not preserve the paused frontend")
        previous_epochs = mvs_observation_epoch_count(read_frontend_log(log))
        reset_probe = invoke_native_reset_menu(process, log=log)
        owner.send("FRAMEADVANCE")
        reset_epoch = wait_for_new_mvs_observation_epoch(
            log, previous_epochs, process, deadline)
        reset_frame = wait_for_mvs_completed_mask(
            log, input_mask, -1, process, invocation, deadline, first=True)
        # The public writer must prove the guest's first masked execution after
        # reset read the incoming SRAM before it wrote. Capture that exact
        # paused boundary and exit before a later masked execution can persist
        # the guest's unlock probe (0x5a at 0x5555).
        writer_readback_mem: bytes | None = None
        writer_state: dict[str, object] | None = None
        if known_incoming_sram is not None:
            readback_started_ns = time.time_ns()
            writer_state = save_private_process_local_state(
                owner, log, savestates / f"{content.stem}.state",
                readback_started_ns, after_frame_advance=True,
                require_public_sram=False)
            writer_readback_mem = writer_state["mem"]
            write_seed = {
                **reset_frame,
                "observation_epoch": reset_epoch,
                "reset_trigger_video_sequence": reset_frame["successful_video_sequence"],
                "reset_action": "RetroArch stdin RESET",
                "reset_menu_probe": reset_probe,
                "reset_pending_sample": {"status": "not-applicable-process-local"},
                "input_replay": seed_replay,
                "first_input_video_sequence": first_seed_frame["successful_video_sequence"],
                "released_boundary": "first-masked-frame-before-further-execution",
            }
            if writer_state.get("sram_outcome") != expected_outcome:
                raise SmokeBlocked(
                    "sram-persistence",
                    "public writer did not hold the declared guest bytes before exit")
            if sha256(config) != config_digest:
                raise SmokeBlocked("identity", "SRAM seed configuration changed during execution")
            exit_code = owner.quit(args.timeout)
            seed_state = writer_state
        else:
            owner.send("FRAMEADVANCE")
            released_frame = wait_for_mvs_completed_mask(
                log, input_mask,
                int(reset_frame["successful_video_sequence"]),
                process, invocation, deadline)
            if (released_frame.get("sampled_mask") != input_mask or
                    reset_epoch <= startup.get("observation_epoch", 0)):
                raise SmokeBlocked(
                    "sram-persistence",
                    "SRAM seed reset did not start a new observed input epoch under its BSV mask")
            write_seed = {
                **released_frame,
                "observation_epoch": reset_epoch,
                "reset_trigger_video_sequence": reset_frame["successful_video_sequence"],
                "reset_action": "RetroArch stdin RESET",
                "reset_menu_probe": reset_probe,
                "reset_pending_sample": {"status": "not-applicable-process-local"},
                "input_replay": seed_replay,
                "first_input_video_sequence": first_seed_frame["successful_video_sequence"],
            }
            if not owner.query("GET_STATUS").startswith("GET_STATUS PAUSED "):
                raise SmokeBlocked("input", "SRAM seed reset frame steps did not preserve the paused frontend")
            owner.send("HALT_REPLAY")
            retired_seed_replay = retire_private_bsv_replay(
                replay_path, str(seed_replay["sha256"]))
            neutral_replay = start_private_bsv_replay(
                owner, replay_path, [0, 0])
            rows_before_neutral = read_live_frontend_audio_frame_snapshot(
                log, process, deadline)
            if not rows_before_neutral:
                raise SmokeBlocked("observations", "SRAM seed has no completed frame baseline")
            neutral_target = len(rows_before_neutral) + 1
            owner.send("FRAMEADVANCE")
            neutral_rows = wait_for_private_frontend_frame_rows(
                log, process, neutral_target, deadline)
            if (len(neutral_rows) != neutral_target or
                    neutral_rows[-1].get("sequence") != neutral_target or
                    neutral_rows[-1].get("sampled_mask") != 0):
                raise SmokeBlocked("input", "SRAM seed replay did not release to a neutral sampled frame")
            save_started_ns = time.time_ns()
            seed_state = save_private_process_local_state(
                owner, log, savestates / f"{content.stem}.state",
                save_started_ns, after_frame_advance=True)
            retire_private_bsv_replay(replay_path, str(neutral_replay["sha256"]))
            write_seed["input_replay"] = {
                "seed": seed_replay,
                "seed_retired_name": retired_seed_replay,
                "neutral": neutral_replay,
                "neutral_sample_sequence": neutral_target,
            }
            before_exit = frontend_sram_snapshot(savefiles)
            if ((initial_sram is None and before_exit is not None) or
                    (initial_sram is not None and
                     (before_exit is None or before_exit.get("sha256") !=
                      initial_sram.get("sha256")))):
                raise SmokeBlocked(
                    "sram-persistence",
                    "autosave-disabled SRAM seed changed bytes before normal frontend exit")
            if seed_state.get("sram_outcome") != expected_outcome:
                raise SmokeBlocked(
                    "sram-persistence",
                    "SRAM seed did not hold the declared guest bytes before exit")
            if sha256(config) != config_digest:
                raise SmokeBlocked("identity", "SRAM seed configuration changed during execution")
            exit_code = owner.quit(args.timeout)
    finally:
        owner.cleanup()
        if process is not None and exit_code is None:
            exit_code = owner.exit_code
    if exit_code != 0:
        raise SmokeBlocked("unload", "SRAM seed frontend did not exit cleanly")
    persisted = _clean_exit_sram(savefiles, expected_outcome=expected_outcome)
    if persisted.get("status") != "persisted":
        raise SmokeBlocked("sram-persistence", "normal frontend exit did not write the expected SRAM bytes",
                           diagnostic=persisted)
    if known_incoming_sram is None:
        persisted_state_match = validate_final_policy_sram(
            seed_state["mem"], persisted, expected_outcome)
    else:
        _validate_public_writer_state(writer_readback_mem or seed_state["mem"],
                                      known_incoming_sram,
                                      expected_outcome, persisted)
        persisted_state_match = {"live_disk_bytes_match": True}
    result = {**persisted, "frontend_pid": process.pid,
            "frontend_exit_code": exit_code,
            "source": "pinned RetroArch normal-exit SAVE_RAM writeback",
            "pre_exit_state_sha256": seed_state["container_sha256"],
            "pre_exit_sram_outcome": seed_state["sram_outcome"],
            "reset_menu_probe": write_seed.get("reset_menu_probe"),
            "reset_pending_sample": write_seed.get("reset_pending_sample"),
            "input_replay": write_seed.get("input_replay"),
            "startup_video_sequence": startup["first_video_sequence"],
            "startup_observation_epoch": startup["observation_epoch"],
            "reset_observation_epoch": write_seed["observation_epoch"],
            "reset_action": write_seed["reset_action"],
            "reset_trigger_video_sequence": write_seed["reset_trigger_video_sequence"],
            "reset_video_sequence": write_seed["successful_video_sequence"],
            "configuration_sha256": config_digest,
            "autosave_interval_seconds": 0,
            "raw_sram_matches_pre_exit_guest_state":
                persisted_state_match["live_disk_bytes_match"] is True}
    if include_state_payload:
        result["state_mem"] = seed_state["mem"]
    return result


PUBLIC_SAVE_GUEST_SHA256 = "9cefb11420e190f5902e8861f5becda1c63c7ccd988118d7d93dc814a1b36690"
PUBLIC_SAVE_GUEST_BYTES = 67_108_976
PUBLIC_SAVE_OFFSETS = (0, 1, 0x1234, 0x1235, 0xfffe, 0xffff)


def _public_writer_expected_sram(incoming: bytes, outcome: str) -> bytes:
    """The first-party public program changes exactly six documented bytes."""
    if not isinstance(incoming, bytes) or len(incoming) != 0x10000 or outcome not in {"A", "B"}:
        raise SmokeBlocked("sram-persistence", "invalid public writer byte history")
    result = bytearray(incoming)
    values = bytes.fromhex("123456789abc" if outcome == "A" else "a1b2c3d4e5f6")
    for offset, value in zip(PUBLIC_SAVE_OFFSETS, values):
        result[offset] = value
    return bytes(result)


def _validate_public_writer_state(state: bytes, incoming: bytes, outcome: str,
                                  persisted: dict[str, object]) -> None:
    expected = _public_writer_expected_sram(incoming, outcome)
    readback = bytes(incoming[offset] for offset in PUBLIC_SAVE_OFFSETS)
    if (extract_mvs_memory(state)[:6] != readback or
            extract_mvs_save_ram(state) != expected or
            public_save_guest_sram_outcome(state) != outcome or
            persisted.get("bytes") != len(expected) or
            persisted.get("sha256") != hashlib.sha256(expected).hexdigest()):
        raise SmokeBlocked("sram-persistence", "public writer read-before-write, exact updated SRAM or exit writeback differs")


def _prepare_private_policy_public_writer(args: argparse.Namespace, work: Path,
                                           selected_content: Path) -> dict[str, object]:
    """Generate first-party writer media; only RetroArch writes the game .srm."""
    media = work / "auxiliary-public-writer"
    media.mkdir(mode=0o700)
    runner = frontend_native_witness_runner(args).with_name("sdk_save_process")
    try:
        info = runner.lstat()
        if not stat_module.S_ISREG(info.st_mode) or runner.is_symlink() or not os.access(runner, os.X_OK):
            raise OSError("public fixture generator unavailable")
    except OSError as error:
        raise SmokeBlocked("preflight", "public save fixture generator is unavailable") from error
    generator_digest = sha256(runner)
    # Basename selects RetroArch's owned save destination; the media remains
    # explicitly identified as the public MSX-profile diagnostic, never LB2.
    content = media / f"{selected_content.stem}.gnmv"
    try:
        child = subprocess.run([str(runner), "--write-fixture", str(content)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=60, check=False)
    except (OSError, subprocess.SubprocessError) as error:
        raise SmokeBlocked("preflight", "public save fixture generation failed") from error
    if len(child.stdout) > 256 * 1024 or len(child.stderr) > 256 * 1024:
        raise SmokeBlocked("preflight", "public save fixture generator output exceeded its bound")
    write_private_bytes(media / "generator.stdout", child.stdout, 256 * 1024)
    write_private_bytes(media / "generator.stderr", child.stderr, 256 * 1024)
    if (child.returncode != 0 or
            content.is_symlink() or not content.is_file() or
            content.stat().st_size != PUBLIC_SAVE_GUEST_BYTES or
            sha256(content) != PUBLIC_SAVE_GUEST_SHA256 or sha256(runner) != generator_digest):
        raise SmokeBlocked("identity", "public save fixture does not match its first-party recipe")
    content.chmod(0o600)
    writer_args = argparse.Namespace(**vars(args))
    writer_args.content = content
    writer_args.content_route = "gnmv"
    writer_args.comparison_bundle = None
    writer_args.system_bios = None
    identity_tuple = _continuation_identity(writer_args, {})
    return {"args": writer_args, "identity_tuple": identity_tuple,
            "generator_sha256": generator_digest,
            "content_sha256": PUBLIC_SAVE_GUEST_SHA256,
            "content_role": "first-party-public-save-diagnostic",
            "savefile_name": f"{selected_content.stem}.srm"}


def _run_private_policy_public_writer(writer: dict[str, object], *, base: Path,
                                       savefiles: Path, run_id: str,
                                       incoming: bytes, outcome: str) -> dict[str, object]:
    executable, core, content, observed_core, identity, observed_digest, witness_digest, content_digest = writer["identity_tuple"]
    initial = frontend_sram_snapshot(savefiles)
    result = _run_sram_seed_frontend(
        writer["args"], base=base, run_id=run_id, executable=executable,
        core=core, content=content, observed_core=observed_core, identity=identity,
        observed_digest=observed_digest, witness=writer["args"].witness.resolve(),
        witness_digest=witness_digest, content_digest=content_digest,
        savefiles=savefiles, input_mask=64 if outcome == "A" else 128,
        expected_outcome=outcome,
        starting_sram_sha256=initial["sha256"] if initial is not None else None,
        include_state_payload=True, known_incoming_sram=incoming)
    persisted = frontend_sram_snapshot(savefiles)
    if persisted is None or persisted.get("name") != writer["savefile_name"]:
        raise SmokeBlocked("sram-persistence", "public frontend writer used an unexpected scratch basename")
    result["writer_identity"] = {
        "content_role": writer["content_role"], "content_sha256": content_digest,
        "generator_sha256": writer["generator_sha256"],
        "core_sha256": identity["core_sha256"], "observed_core_sha256": observed_digest,
        "configuration_sha256": result["configuration_sha256"],
        "input_transport": "pinned-two-port-bsv-plus-stdin",
        "incoming_sram_sha256": hashlib.sha256(incoming).hexdigest(),
        "updated_sram_sha256": hashlib.sha256(_public_writer_expected_sram(incoming, outcome)).hexdigest(),
    }
    return result


def _run_periodic_save_transaction(args: argparse.Namespace, base: Path,
                                   attempt: dict[str, object]) -> dict[str, object]:
    executable, core, content, observed_core, identity, observed_digest, \
        witness_digest, content_digest = _continuation_identity(args, attempt)
    route = validate_continuation_operation_matrix(
        "periodic-save", state_operations=False, autosave_interval=1,
        external_sram_write=False)
    if route != "periodic-save":
        raise SmokeBlocked("operation-matrix", "periodic save route selection failed")
    run_id = hashlib.sha256(os.urandom(16)).hexdigest()[:12]
    work = base / f"periodic-live-{run_id}"
    work.mkdir(mode=0o700)
    savefiles = work / "savefiles"
    savefiles.mkdir(mode=0o700)
    seed = _run_sram_seed_frontend(
        args, base=base, run_id=run_id,
        executable=executable, core=core, content=content,
        observed_core=observed_core, identity=identity,
        observed_digest=observed_digest, witness=args.witness.resolve(),
        witness_digest=witness_digest, content_digest=content_digest,
        savefiles=savefiles)
    seed_snapshot = frontend_sram_snapshot(savefiles)
    seed_identity = validate_periodic_seed_file(seed, seed_snapshot)
    seed_reader = _run_fresh_sram_reader(
        args, base=base, savefiles=savefiles, executable=executable, core=core,
        content=content, observed_core=observed_core, identity=identity,
        observed_digest=observed_digest, witness=args.witness.resolve(),
        witness_digest=witness_digest, content_digest=content_digest,
        expected="A")
    if seed_reader.get("guest_readback") != "A":
        raise SmokeBlocked("sram-consumption", "fresh A seed reader did not consume A before periodic launch")
    after_seed_read = frontend_sram_snapshot(savefiles)
    if after_seed_read is None or after_seed_read.get("sha256") != seed_snapshot.get("sha256"):
        raise SmokeBlocked("periodic-save", "read-only A seed consumer changed the periodic input file")

    writer = work / "writer"
    writer.mkdir(mode=0o700)
    config, _ = _continuation_work_tree(
        writer, savefiles, state_route=False, periodic_save=True,
        autosave_interval=1)
    config_bytes = read_private_regular_file(config, 12 * 1024)
    config_digest = hashlib.sha256(config_bytes).hexdigest()
    log = writer / "retroarch.log"
    process_log = writer / "process-output.log"
    invocation = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
    owner = OwnedContinuationFrontend(
        args, executable=executable, content=content,
        observed_core=observed_core, identity=identity, config=config,
        log=log, process_log=process_log, observed_digest=observed_digest,
        witness=args.witness.resolve(), witness_digest=witness_digest,
        content_digest=content_digest, core=core, failure_root=base)
    process: subprocess.Popen[bytes] | None = None
    exit_code: int | None = None
    try:
        owner.start()
        process = owner.process
        if process is None:
            raise SmokeBlocked("launch", "owned periodic-save frontend did not start")
        deadline = owner.deadline
        launched_config_digest = owner.config_digest
        if launched_config_digest != config_digest:
            raise SmokeBlocked("identity", "periodic-save configuration identity changed")
        startup = owner.ready(invocation)
        with HeldMVSKeys(process) as keys:
            before = frontend_sram_snapshot(savefiles)
            if before is None or before.get("sha256") != seed_snapshot.get("sha256"):
                raise SmokeBlocked("periodic-save", "periodic frontend did not retain the seeded A file at startup")
            branch_a = reset_guest_under_mask(keys, 64, log, process,
                                              invocation, deadline,
                                              via_native_menu=True)
            keys.set_mask(0)
            if (branch_a.get("sampled_mask") != 64 or
                    branch_a.get("observation_epoch", 0) <=
                    startup.get("observation_epoch", 0)):
                raise SmokeBlocked("periodic-save", "A guest branch lacks a new reset epoch under held A")
            a_branch_file = frontend_sram_snapshot(savefiles)
            if a_branch_file is None or a_branch_file.get("sha256") != before.get("sha256"):
                raise SmokeBlocked("periodic-save", "initial A branch changed the seeded file before B")
            branch_b = reset_guest_under_mask(keys, 128, log, process,
                                              invocation, deadline,
                                              via_native_menu=True)
            keys.set_mask(0)
            update = wait_for_periodic_save_update(
                savefiles, before, process, "B", deadline)
        if (running_retroarch_pids() != {process.pid} or frontend_exited(process)):
            raise SmokeBlocked("periodic-save", "matching SRAM update was not observed before owned-process exit")
        if sha256(config) != config_digest or sha256(content) != content_digest or \
                sha256(observed_core) != observed_digest or sha256(args.witness.resolve()) != witness_digest:
            raise SmokeBlocked("identity", "periodic-save evidence input changed during execution")
        exit_code = owner.quit(args.timeout)
    finally:
        owner.cleanup()
        if process is not None and exit_code is None:
            exit_code = owner.exit_code
    if exit_code != 0:
        raise SmokeBlocked("unload", "periodic-save frontend did not exit cleanly")
    after_exit = _clean_exit_sram(savefiles, expected_outcome="B")
    if after_exit.get("status") != "persisted" or after_exit.get("sha256") != update["after_sha256"]:
        raise SmokeBlocked("sram-persistence", "clean exit changed bytes after the periodic update")
    reader = _run_fresh_sram_reader(
        args, base=base, savefiles=savefiles, executable=executable, core=core,
        content=content, observed_core=observed_core, identity=identity,
        observed_digest=observed_digest, witness=args.witness.resolve(),
        witness_digest=witness_digest, content_digest=content_digest,
        expected="B")
    return {"status": "pass", "mode": "periodic-save", "identity": identity,
            "configuration_sha256": config_digest, "autosave_interval_seconds": 1,
            "seed": seed, "seed_identity": seed_identity,
            "seed_reader": seed_reader,
            "before": {"bytes": before["size"], "sram_sha256": before["sha256"],
                       "sram_outcome": before["sram_outcome"]},
            "startup": startup,
            "A_branch_file_unchanged": a_branch_file["sha256"] == before["sha256"],
            "periodic_update": update,
            "writer": {"pid": process.pid, "exit_code": exit_code,
                       "guest_branches": ["A", "B"],
                       "reset_action": branch_a["reset_action"],
                       "reset_menu_diagnostics": [
                           {"menu": branch_a.get("reset_menu_probe"),
                            "pending_sample": branch_a.get("reset_pending_sample")},
                           {"menu": branch_b.get("reset_menu_probe"),
                            "pending_sample": branch_b.get("reset_pending_sample")}],
                       "initial_reset_epoch": branch_a["observation_epoch"],
                       "reset_epoch": branch_b["observation_epoch"],
                       "initial_reset_trigger_video_sequence":
                           branch_a["reset_trigger_video_sequence"],
                       "reset_trigger_video_sequence":
                           branch_b["reset_trigger_video_sequence"],
                       "initial_reset_video_sequence": branch_a["successful_video_sequence"],
                       "reset_video_sequence": branch_b["successful_video_sequence"]},
            "clean_exit": after_exit, "fresh_reader": reader,
            "no_restore_or_undo": True, "external_sram_writer": False}


def run_periodic_save(args: argparse.Namespace) -> dict[str, object]:
    validate_continuation_operation_matrix(
        "periodic-save", state_operations=False, autosave_interval=1,
        external_sram_write=False)
    base, report_path = private_public_state_workspace(getattr(args, "report", None))
    attempt: dict[str, object] = {"schema_version": 1, "mode": "periodic-save",
                                  "status": "running",
                                  "invocation_id": hashlib.sha256(os.urandom(24)).hexdigest()[:24]}
    try:
        result = _run_periodic_save_transaction(args, base, attempt)
        attempt.update(status="pass", result=result)
        write_private_public_state_report(report_path, attempt)
        return result
    except SmokeBlocked as error:
        attempt.update(status="fail", stage=error.stage,
                       reason=sanitize_diagnostic_text(str(error)),
                       identity=attempt.get("identity", {}))
        if error.diagnostic is not None:
            attempt["diagnostic"] = error.diagnostic
        write_private_public_state_report(report_path, attempt)
        raise
    except Exception as error:
        attempt.update(status="fail", stage="internal",
                       reason=f"execution failed ({type(error).__name__})",
                       identity=attempt.get("identity", {}))
        write_private_public_state_report(report_path, attempt)
        raise


def _run_public_state_transaction(args: argparse.Namespace, base: Path,
                                  attempt: dict[str, object]) -> dict[str, object]:
    executable, core, content, identity = validate_inputs(args)
    if identity.get("content_kind") != "selected-mvs":
        raise SmokeBlocked("input", "public-state continuation requires the original normalized save guest")
    observed_core = args.observed_core.resolve()
    witness = args.witness.resolve()
    if (not observed_core.is_file() or not witness.is_file() or
            observed_core == core or observed_core.stat().st_size == 0 or
            witness.stat().st_size == 0):
        raise SmokeBlocked("identity", "observed core or fresh native witness is missing or mismatched")
    observed_digest = sha256(observed_core)
    witness_digest = sha256(witness)
    if observed_digest == identity["core_sha256"]:
        raise SmokeBlocked("identity", "observed and production core artifacts are identical")
    content_digest = sha256(content)
    identity.update(observed_core_sha256=observed_digest,
                    witness_sha256=witness_digest, content_sha256=content_digest)
    attempt["identity"] = identity

    # Establish the production-core frontend control in its own invocation.
    refuse_stacked_launch()
    preflight_keyboard_posting()
    production = run_smoke(args)
    if (production.get("frontend_unloaded") is not True or
            not isinstance(production.get("identity"), dict) or
            production["identity"].get("core_sha256") != identity["core_sha256"]):
        raise SmokeBlocked("production-control", "separate production-core frontend smoke did not unload cleanly")
    attempt["production_control"] = {
        "status": production.get("status"),
        "frontend_unloaded": production.get("frontend_unloaded"),
        "core_sha256": production["identity"].get("core_sha256"),
        "content_sha256": content_digest,
    }

    invocation = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
    with tempfile.TemporaryDirectory(prefix="glueyneo-public-state-", dir=base) as temporary:
        work = Path(temporary)
        os.chmod(work, 0o700)
        captures = work / "captures"
        savefiles = work / "savefiles"
        savestates = work / "savestates"
        system = work / "system"
        for directory in (captures, savefiles, savestates, system):
            directory.mkdir(mode=0o700)
        config = write_frontend_config(work, captures, savefiles=savefiles,
                                       savestates=savestates, public_state=True,
                                       null_audio=True)
        config_bytes = config.read_bytes()
        config_sha = hashlib.sha256(config_bytes).hexdigest()
        if not validate_active_config_destinations(
                config_bytes.decode("utf-8"), work, captures,
                savefiles=savefiles, savestates=savestates, public_state=True):
            raise SmokeBlocked("identity", "isolated public-state configuration failed its contract")
        log = work / "retroarch.log"
        process_log = work / "process-output.log"
        deadline = time.monotonic() + args.timeout
        process = None
        frontend_exit_code: int | None = None
        final_log = b""
        with process_log.open("wb") as process_output:
            try:
                refuse_stacked_launch()
                preflight_keyboard_posting()
                # Rebind app, input, core, content and witness after creating the
                # fresh isolated config and immediately before the owned launch.
                executable_now, core_now, content_now, identity_now = validate_inputs(args)
                if (executable_now != executable or core_now != core or content_now != content or
                        identity_now["retroarch_executable_sha256"] != identity["retroarch_executable_sha256"] or
                        sha256(observed_core) != observed_digest or sha256(witness) != witness_digest or
                        sha256(content) != content_digest or sha256(core) != identity["core_sha256"]):
                    raise SmokeBlocked("identity", "frontend inputs changed after their initial binding")
                command = [str(executable), "--verbose", "--config", str(config),
                           "-L", str(observed_core), str(content)]
                with launch_window():
                    process = subprocess.Popen(command, stdout=process_output,
                                               stderr=subprocess.STDOUT,
                                               start_new_session=True)
                    record_child_pid(getattr(args, "child_pid_file", None), process)
                _wait_frontend_log_marker(log, b"glueyneo: MVS bundle loaded",
                                          process, deadline, "launch")
                if running_retroarch_pids() != {process.pid}:
                    raise SmokeBlocked("pre-launch", "owned RetroArch process set changed after launch")
                preflight_keyboard_posting(process=process)
                focus_owned_frontend(process)

                with HeldMVSKeys(process) as keys:
                    # The public save guest reads its A/B selector once. Reset
                    # while holding each key so each state captures that branch.
                    branch_a_video = reset_guest_under_mask(
                        keys, 64, log, process, invocation, deadline)
                    keys.set_mask(0)

                    save_a_started_ns = time.time_ns()
                    press_owned_key(keys, SAVE_STATE_KEY_CODE)
                    save_records = _wait_continuation_event_count(
                        log, "S", 1, process, deadline)
                    if save_records[0][1][1] == 0:
                        raise SmokeBlocked("continuation-observations", "initial save lacked a completed-frame boundary")
                    state_a_candidates = wait_for_public_state_files(
                        savestates, 1, save_a_started_ns, deadline)
                    state_a_file = state_a_candidates[0]
                    if state_a_file["sram_outcome"] != "A":
                        raise SmokeBlocked("state-container", "slot-zero state does not contain the A guest branch")

                    # The guest samples its A/B selector only at reset. Keep B
                    # held until the core proves reset began a new epoch.
                    branch_b_video = reset_guest_under_mask(
                        keys, 128, log, process, invocation, deadline)
                    keys.set_mask(0)
                    press_owned_key(keys, STATE_SLOT_INCREASE_KEY_CODE)
                    save_b_started_ns = time.time_ns()
                    press_owned_key(keys, SAVE_STATE_KEY_CODE)
                    save_records = _wait_continuation_event_count(
                        log, "S", 2, process, deadline)
                    if save_records[1][1][1] <= save_records[0][1][1]:
                        raise SmokeBlocked("continuation-observations", "A/B saves lack distinct frame boundaries")
                    state_candidates = wait_for_public_state_files(
                        savestates, 2, save_a_started_ns, deadline)
                    state_a = next((item for item in state_candidates
                                    if item["sram_outcome"] == "A"), None)
                    state_b = next((item for item in state_candidates
                                    if item["sram_outcome"] == "B"), None)
                    if (state_a is None or state_b is None or
                            state_a["container_sha256"] == state_b["container_sha256"]):
                        raise SmokeBlocked("state-container", "actual A/B state files are not distinct")

                    # Slot 1 contains the distinguishable B branch; explicitly
                    # return to slot 0 and load its real RASTATE file. Pause the
                    # frontend so host key posting cannot race the four measured
                    # post-load frames; each requested mask gets one UI step.
                    press_owned_key(keys, PAUSE_KEY_CODE)
                    press_owned_key(keys, STATE_SLOT_DECREASE_KEY_CODE)
                    press_owned_key(keys, LOAD_STATE_KEY_CODE)
                    restore_records = _wait_continuation_event_count(
                        log, "R", 1, process, deadline)
                    if not restore_records:
                        raise SmokeBlocked("continuation-observations", "actual UI load did not restore the core")

                    keys.set_mask(0)
                    requested_future_masks = (0, 64, 128, 32)
                    try:
                        for index, mask in enumerate(requested_future_masks):
                            keys.set_mask(mask)
                            press_owned_key(keys, FRAME_ADVANCE_KEY_CODE)
                            wait_for_continuation_frame(log, index + 1, process, deadline)
                            # The pinned frontend edge-detects frame advance;
                            # let its paused runloop observe key-up before the
                            # next key-down can request another measured frame.
                            time.sleep(FRAME_ADVANCE_RELEASE_SECONDS)
                    except SmokeBlocked:
                        preserve_continuation_failure_log(base, log)
                        raise
                    keys.set_mask(0)
                    press_owned_key(keys, PAUSE_KEY_CODE)

                final_log = read_frontend_log(log)
                try:
                    observations = parse_continuation_observations(final_log)
                except SmokeBlocked:
                    try:
                        write_private_bytes(base / "continuation-failure.log",
                                            final_log, MVS_FRONTEND_LOG_LIMIT)
                    except SmokeBlocked:
                        pass
                    raise
                if (len(observations["captures"]) not in (2, 3) or
                        [frame["input_mask"] for frame in observations["frames"]] !=
                        list(requested_future_masks)):
                    try:
                        write_private_bytes(base / "continuation-failure.log",
                                            final_log, MVS_FRONTEND_LOG_LIMIT)
                    except SmokeBlocked:
                        pass
                    raise SmokeBlocked("continuation-observations", "actual post-load input sequence differs")
                restored_mem = observations["restore"].get("state")
                require_matching_frontend_mem(restored_mem, state_a["mem"])
                if state_b["mem"] == restored_mem:
                    raise SmokeBlocked("continuation-observations", "loaded state is not distinguishable from branch B")
                try:
                    witness_result = invoke_frontend_native_witness(
                        witness, content, restored_mem, observations, work, "actual-frontend")
                except SmokeBlocked:
                    preserve_continuation_failure_log(base, log)
                    raise
                if (sha256(config) != config_sha or sha256(content) != content_digest or
                        sha256(observed_core) != observed_digest or sha256(witness) != witness_digest):
                    raise SmokeBlocked("identity", "frontend evidence inputs changed during execution")
                if not request_frontend_quit(identity["bundle_id"], process, args.timeout):
                    raise SmokeBlocked("unload", "actual observed-core RetroArch did not exit cleanly")
                frontend_exit_code = frontend_returncode(process)
                if frontend_exit_code != 0:
                    raise SmokeBlocked("unload", "actual observed-core RetroArch returned a failure code")
                final_log = read_frontend_log(log)
            finally:
                if process is not None:
                    try:
                        if getattr(process, "returncode", None) is None:
                            request_frontend_quit(identity["bundle_id"], process, 2.0)
                    finally:
                        kill_launched_group(process)
                if process is not None and frontend_exit_code is None:
                    frontend_exit_code = frontend_returncode(process)

        if frontend_exit_code != 0:
            raise SmokeBlocked("unload", "actual observed-core RetroArch cleanup did not exit cleanly")
        if sha256(config) != config_sha:
            raise SmokeBlocked("identity", "frontend changed the isolated configuration")
        try:
            sram_exit = _clean_exit_sram(savefiles)
        except SmokeBlocked:
            preserve_continuation_failure_log(base, log)
            raise
        try:
            observations = parse_continuation_observations(final_log)
        except SmokeBlocked:
            try:
                write_private_bytes(base / "continuation-failure.log",
                                    final_log, MVS_FRONTEND_LOG_LIMIT)
            except SmokeBlocked:
                pass
            raise
        frames = [{"input_mask": frame["input_mask"],
                   "cycle_delta": frame["cycle_delta"],
                   "audio_frames": frame["audio_frames"],
                   "video_sha256": hashlib.sha256(frame["video"]).hexdigest(),
                   "audio_sha256": hashlib.sha256(frame["audio"]).hexdigest()}
                  for frame in observations["frames"]]
        save_ram_interface = parse_frontend_save_ram_queries(final_log)
        return {
            "status": "pass",
            "mode": "public-state",
            "identity": identity,
            "production_control": attempt["production_control"],
            "observer_window": {
                "capture_count": len(observations["captures"]),
                "restore_state_bytes": len(restored_mem),
                "restore_state_sha256": hashlib.sha256(restored_mem).hexdigest(),
                "restored_slot": "A",
                "branch_state_sha256": state_b["mem_sha256"],
                "slot_zero_container_sha256": state_a["container_sha256"],
                "slot_one_container_sha256": state_b["container_sha256"],
                "frames": frames,
                "raw_record_bytes": observations["record_bytes"],
            },
            "native_witness": witness_result,
            "save_ram_interface": save_ram_interface,
            "sram_exit": sram_exit,
            "frontend_exit_code": frontend_exit_code,
            "configuration_sha256": config_sha,
            "capture_boundaries": [
                {"completed_frames": capture["completed_frames"],
                 "executed_cycles": capture["executed_cycles"]}
                for capture in observations["captures"]],
            "restore_boundary": {"completed_frames": observations["restore"]["completed_frames"],
                                 "executed_cycles": observations["restore"]["executed_cycles"]},
            "input_probes": {
                "save_a": {"mask": 64, "completed_video": branch_a_video["successful_video_sequence"],
                           "cycles": branch_a_video["executed_cycles"]},
                "branch_b": {"mask": 128, "completed_video": branch_b_video["successful_video_sequence"],
                             "cycles": branch_b_video["executed_cycles"]},
            },
        }


def _private_state_scene(args: argparse.Namespace, base: Path) -> dict[str, object]:
    """Bind the normalized LB2 input to the current Phase 09 scene and receipts."""
    scene = getattr(args, "phase09_fresh_state_scene", None)
    required_scene_fields = {
        "schema", "scene_sha256", "schedule_identity", "route_audio_binding_sha256",
        "parent_receipts", "media_identity", "capture_policy", "suffix_policy",
        "capture_frame", "masks", "suffix_masks", "importer_path", "importer_sha256",
    }
    if (not isinstance(scene, dict) or set(scene) != required_scene_fields or
            scene.get("schema") != "glueyneo.phase09.lb2-fresh-state-scene.v1" or
            not isinstance(scene.get("parent_receipts"), dict) or
            not isinstance(scene.get("media_identity"), dict)):
        raise SmokeBlocked("preflight", "current Phase 09 route/audio scene is unavailable")
    for key in ("scene_sha256", "schedule_identity", "route_audio_binding_sha256",
                "importer_sha256", *scene["parent_receipts"].keys()):
        value = scene.get(key) if key in scene else scene["parent_receipts"].get(key)
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
            raise SmokeBlocked("identity", "current Phase 09 scene identity is invalid")
    capture_frame = scene.get("capture_frame")
    masks = scene.get("masks")
    suffix = scene.get("suffix_masks")
    if (type(capture_frame) is not int or capture_frame < 1 or
            not isinstance(masks, list) or not isinstance(suffix, list) or
            len(suffix) != CONTINUATION_WINDOW_FRAMES or
            masks[capture_frame] != 0 or
            masks[capture_frame + 1:capture_frame + 1 + CONTINUATION_WINDOW_FRAMES] != suffix):
        raise SmokeBlocked("input", "Phase 09 neutral capture or fixed suffix is invalid")
    importer_path = Path(scene["importer_path"])
    try:
        importer_info = importer_path.lstat()
    except OSError as error:
        raise SmokeBlocked("identity", "current LB2 importer is unavailable") from error
    if (not stat_module.S_ISREG(importer_info.st_mode) or
            stat_module.S_ISLNK(importer_info.st_mode) or
            sha256(importer_path) != scene["importer_sha256"]):
        raise SmokeBlocked("identity", "current LB2 importer identity differs")
    supplied = getattr(args, "comparison_bundle", None)
    if not isinstance(supplied, Path):
        raise SmokeBlocked("input", "current normalized LB2 bundle is unavailable")
    supplied = supplied.resolve()
    try:
        info = supplied.lstat()
        bundle = read_private_regular_file(supplied, GNMV_LB2_MAX_BYTES)
    except (OSError, SmokeBlocked) as error:
        raise SmokeBlocked("input", "current normalized LB2 bundle is unavailable") from error
    if (not stat_module.S_ISREG(info.st_mode) or stat_module.S_ISLNK(info.st_mode) or
            not is_normalized_mvs_bundle(bundle)):
        raise SmokeBlocked("identity", "normalized current LB2 bundle is invalid")
    content_digest = hashlib.sha256(bundle).hexdigest()
    return {
        "scene": scene, "capture_frame": capture_frame, "masks": masks,
        "schedule_identity": scene["schedule_identity"], "importer_path": importer_path,
        "importer_digest": scene["importer_sha256"], "content": supplied,
        "content_digest": content_digest,
    }


def _validate_private_state_content_binding(
        args: argparse.Namespace, context: dict[str, object]) -> None:
    """Recheck the normalized comparison bundle independently of the game ZIP."""
    supplied = getattr(args, "comparison_bundle", None)
    bound_path = context.get("content")
    bound_digest = context.get("content_digest")
    if (not isinstance(supplied, Path) or not isinstance(bound_path, Path) or
            not isinstance(bound_digest, str)):
        raise SmokeBlocked("identity", "private continuation content binding changed before launch")
    try:
        bundle = read_private_regular_file(supplied, GNMV_LB2_MAX_BYTES)
        supplied_path = supplied.resolve(strict=True)
    except (OSError, SmokeBlocked) as error:
        raise SmokeBlocked("identity", "private continuation content binding changed before launch") from error
    if (supplied_path != bound_path or
            hashlib.sha256(bundle).hexdigest() != bound_digest or
            not is_normalized_mvs_bundle(bundle)):
        raise SmokeBlocked("identity", "private continuation content binding changed before launch")


def _run_private_state_production_control(
        args: argparse.Namespace, base: Path, *, executable: Path, core: Path,
        content: Path, identity: dict[str, str], content_digest: str,
        attempt: dict[str, object]) -> dict[str, object]:
    """Prove the ordinary core loads through the bounded process-local path."""
    invocation = attempt.get("invocation_id")
    if not isinstance(invocation, str) or re.fullmatch(r"[0-9a-f]{24}", invocation) is None:
        raise SmokeBlocked("identity", "production-control invocation identity is invalid")
    work = base / f"production-control-{invocation}"
    if work.exists() or work.is_symlink():
        raise SmokeBlocked("launch", "production-control workspace already exists")
    work.mkdir(mode=0o700)
    savefiles = work / "savefiles"
    savefiles.mkdir(mode=0o700)
    system_directory = None
    if getattr(args, "content_route", "gnmv") == "zip":
        system_directory, _bios_copy, bios_digest = prepare_zip_frontend_inputs(
            work, content, args.system_bios)
        if bios_digest != sha256(args.system_bios):
            raise SmokeBlocked("identity", "production-control BIOS copy differs from its pinned input")
    config, _captures = _continuation_work_tree(
        work, savefiles, state_route=True, autosave_interval=0,
        system_directory=system_directory)
    log, process_log = work / "retroarch.log", work / "process-output.log"
    witness = args.witness.resolve()
    witness_digest = sha256(witness)
    if (sha256(core) != identity.get("core_sha256") or
            sha256(content) != content_digest or
            witness_digest != identity.get("witness_sha256")):
        raise SmokeBlocked("identity", "production-control inputs changed before launch")
    executable_now, core_now, content_now, production_identity = validate_inputs(args)
    if (executable_now != executable or core_now != core.resolve() or
            content_now != content.resolve() or
            production_identity.get("retroarch_executable_sha256") !=
                identity.get("retroarch_executable_sha256") or
            production_identity.get("core_sha256") != identity.get("core_sha256")):
        raise SmokeBlocked("identity", "production-control inputs changed before launch")
    with OwnedContinuationFrontend(
            args, executable=executable, content=content, observed_core=core,
            identity=production_identity, config=config, log=log,
            process_log=process_log, observed_digest=sha256(core),
            witness=witness, witness_digest=witness_digest,
            content_digest=content_digest, core=core, failure_root=base,
            process_local=True, require_guest_ready=False) as owner:
        process = owner.process
        if process is None:
            raise SmokeBlocked("launch", "production-control frontend did not start")
        wait_for_mvs_video_checkpoint(
            process, log, max(0.0, owner.deadline - time.monotonic()))
    if owner.exit_code != 0:
        raise SmokeBlocked("unload", "production-control frontend did not unload cleanly")
    return {"status": "pass", "frontend_unloaded": True,
            "identity": production_identity}


def _private_state_diagnostic_record(diagnostic: object) -> dict[str, object] | None:
    """Keep bounded launch facts while excluding paths and unrelated private fields."""
    if not isinstance(diagnostic, dict):
        return None
    allowed = {
        "schema", "stage", "return_code", "survived_before_screenshot",
        "output_available", "output", "macos_crash_reason_available",
        "macos_crash_reason", "frontend_exit_code", "frontend_log_bytes",
        "process_output_bytes",
        "snapshot_read", "complete_audio_frame_rows", "pending_tail_bytes",
        "pending_tail_prefix_hex", "pending_tail_sha256", "pending_tail_truncated",
        "target_audio_frame_rows", "last_complete_audio_sequence",
        "row_wait_entry_budget_ms", "row_wait_reads",
        "command", "exit_code", "stdout_bytes_after_request", "stdout_tail_sha256",
        "stdout_previous_size", "query_request_monotonic_ns", "reply_failure_monotonic_ns",
        "query_request_wall_ns", "reply_failure_wall_ns",
        "query_ordinal", "frame_limit", "last_nonquery_command", "command_trace_tail_json",
        "launch_argv_json", "supplied_config_json",
    }
    record: dict[str, object] = {}
    for key in allowed & diagnostic.keys():
        value = diagnostic[key]
        if isinstance(value, str):
            record[key] = sanitize_diagnostic_text(value)[:DIAGNOSTIC_OUTPUT_LIMIT]
        elif value is None or type(value) in (bool, int):
            record[key] = value
    protocol = diagnostic.get("protocol_lines")
    if isinstance(protocol, list) and all(isinstance(line, str) for line in protocol):
        record["protocol_lines"] = [sanitize_diagnostic_text(line)[:256] for line in protocol[-8:]]
    return record or None


def _private_state_identity(context: dict[str, object], identity: dict[str, str],
                            observed_digest: str, witness_digest: str) -> dict[str, str]:
    scene = context["scene"]
    media_identity = scene.get("media_identity")
    media_bytes = json.dumps(media_identity, sort_keys=True, separators=(",", ":")).encode()
    return {
        "phase09_scene_sha256": scene["scene_sha256"],
        "schedule_identity": context["schedule_identity"],
        "route_audio_binding_sha256": scene["route_audio_binding_sha256"],
        **scene["parent_receipts"],
        "media_identity_sha256": hashlib.sha256(media_bytes).hexdigest(),
        "importer_sha256": context["importer_digest"],
        "content_sha256": context["content_digest"],
        "production_core_sha256": identity["core_sha256"],
        "observed_core_sha256": observed_digest,
        "witness_sha256": witness_digest,
        "retroarch_sha256": identity["retroarch_executable_sha256"],
    }


def _phase09_scene_report(context: dict[str, object]) -> dict[str, object]:
    scene = context["scene"]
    capture_frame = context["capture_frame"]
    masks = context["masks"]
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


def _revalidate_phase09_scene(context: dict[str, object],
                              args: argparse.Namespace) -> None:
    revalidate = getattr(args, "phase09_scene_revalidator", None)
    if not callable(revalidate):
        raise SmokeBlocked("identity", "current Phase 09 receipt revalidation is unavailable")
    try:
        current = revalidate()
    except Exception as error:
        raise SmokeBlocked("identity", "current Phase 09 route/audio receipts changed") from error
    original = context["scene"]
    if (not isinstance(current, dict) or
            any(current.get(key) != original.get(key) for key in (
                "scene_sha256", "schedule_identity", "route_audio_binding_sha256",
                "parent_receipts", "media_identity", "capture_policy", "suffix_policy",
                "capture_frame", "masks", "suffix_masks", "importer_path",
                "importer_sha256"))):
        raise SmokeBlocked("identity", "current Phase 09 route/audio scene changed")


def _wait_mvs_event(collector: "MVSObservationCollector", kind: str,
                    deadline: float) -> dict[str, object]:
    if kind not in {"R", "P"}:
        raise SmokeBlocked("observations", "unsupported active-scene event")
    while time.monotonic() < deadline:
        records = collector.drain()
        found = [record for record in records if record["event_kind"] == kind]
        if found:
            return found[0]
        time.sleep(min(0.005, max(0.0, deadline - time.monotonic())))
    raise SmokeBlocked("observations", "selected scene did not reach its observed input boundary")


def _latest_mvs_video(records: list[dict[str, object]]) -> dict[str, object]:
    videos = [record for record in records if record.get("event_kind") == "V"]
    if not videos:
        raise SmokeBlocked("observations", "selected scene has no completed input video")
    return videos[-1]


def _wait_for_private_rastate(path: Path, process, started_ns: int,
                              deadline: float) -> dict[str, object]:
    """Read one complete, stable private RASTATE file after a save callback."""
    if type(started_ns) is not int or started_ns <= 0:
        raise SmokeBlocked("state-container", "invalid private state file start boundary")
    while time.monotonic() < deadline:
        if frontend_exited(process):
            raise SmokeBlocked("state-container", "frontend exited before its private RASTATE save")
        try:
            first_stat = path.lstat()
            if (not stat_module.S_ISREG(first_stat.st_mode) or first_stat.st_size > RASTATE_MAX_BYTES or
                    first_stat.st_mtime_ns < started_ns):
                time.sleep(min(0.02, max(0.0, deadline - time.monotonic())))
                continue
            first = read_private_regular_file(path, RASTATE_MAX_BYTES)
            time.sleep(min(0.025, max(0.0, deadline - time.monotonic())))
            second_stat = path.lstat()
            second = read_private_regular_file(path, RASTATE_MAX_BYTES)
        except (OSError, SmokeBlocked):
            time.sleep(min(0.02, max(0.0, deadline - time.monotonic())))
            continue
        first_identity = (first_stat.st_dev, first_stat.st_ino, first_stat.st_size, first_stat.st_mtime_ns)
        second_identity = (second_stat.st_dev, second_stat.st_ino, second_stat.st_size, second_stat.st_mtime_ns)
        if first_identity != second_identity or first != second:
            continue
        mem = extract_rastate_mem(second)
        return {"container": second, "mem": mem,
                "container_sha256": hashlib.sha256(second).hexdigest(),
                "mem_sha256": hashlib.sha256(mem).hexdigest()}
    raise SmokeBlocked("state-container", "frontend did not produce one stable private RASTATE file")


def _wait_for_paused_mvs_frontend(collector: "MVSObservationCollector",
                                  process, deadline: float) -> int:
    """Confirm host callback progress stopped after the pinned pause command."""
    stable_since = time.monotonic()
    last_video = _latest_mvs_video(collector.drain())["successful_video_sequence"]
    while time.monotonic() < deadline:
        time.sleep(min(0.025, max(0.0, deadline - time.monotonic())))
        current = collector.drain()
        sequence = _latest_mvs_video(current)["successful_video_sequence"]
        if sequence != last_video:
            last_video = sequence
            stable_since = time.monotonic()
        if time.monotonic() - stable_since >= 0.25:
            return last_video
        if frontend_exited(process):
            raise SmokeBlocked("input", "frontend exited while entering its paused runloop")
    raise SmokeBlocked("input", "frontend did not hold a stable paused runloop")


def _wait_for_private_paused_mvs_frontend(owner: "OwnedContinuationFrontend | OwnedActiveSceneInput",
                                          collector: "MVSObservationCollector") -> int:
    """Acknowledge a private pause without GET_STATUS.

    Pinned RetroArch v1.22.2 command.c:1034 command_get_status() copies
    core_info->system_id without a NULL check. This private core has no core
    info entry, so the query segfaults the frontend (observed SIGSEGV at
    _platform_strlen from command_get_status) once content is initialized.
    VERSION proves the owned stdin pipe is still serviced, and two equal exact
    audio row snapshots over a bounded window prove the paused runloop appended
    no complete core frame; a running guest appends one per core frame.
    PAUSED alone and a successful pipe write are insufficient.
    """
    process, deadline = owner.process, owner.deadline
    if process is None or owner.process_local is not True:
        raise SmokeBlocked("input", "private pause requires its owned process-local frontend")

    def live() -> None:
        if time.monotonic() >= deadline:
            raise SmokeBlocked("input", "private pause acknowledgment exceeded its fixed boundary")
        if frontend_exited(process):
            raise SmokeBlocked("input", "frontend exited before its private pause acknowledgment")

    live()
    owner.query("VERSION")
    while True:
        live()
        before = read_live_frontend_audio_frame_snapshot(owner.log, process, deadline)
        live()
        time.sleep(min(0.25, max(0.0, deadline - time.monotonic())))
        live()
        after = read_live_frontend_audio_frame_snapshot(owner.log, process, deadline)
        live()
        if before and before == after:
            return int(_latest_mvs_video(collector.drain())["successful_video_sequence"])


def _run_private_state_transaction_same_process_legacy(
        args: argparse.Namespace, base: Path,
        attempt: dict[str, object]) -> dict[str, object]:
    context = _private_state_scene(args, base)
    executable, core, content, observed_core, identity, observed_digest, \
        witness_digest, content_digest = _continuation_identity(args, attempt)
    _validate_private_state_content_binding(args, context)
    capture_frame = context["capture_frame"]
    masks = context["masks"]
    future_masks = masks[capture_frame + 1:capture_frame + 5]
    if (type(capture_frame) is not int or capture_frame < 1 or
            len(future_masks) != CONTINUATION_WINDOW_FRAMES or masks[0] != 0):
        raise SmokeBlocked("input", "selected scene continuation window is outside its approved schedule")
    operation = validate_continuation_operation_matrix(
        "private-state", state_operations=True, autosave_interval=0,
        external_sram_write=False)
    if operation != "private-state":
        raise SmokeBlocked("operation-matrix", "private state operation profile was not selected")

    refuse_stacked_launch()
    preflight_keyboard_posting()
    production = run_smoke(args)
    if (production.get("frontend_unloaded") is not True or
            not isinstance(production.get("identity"), dict) or
            production["identity"].get("core_sha256") != identity["core_sha256"]):
        raise SmokeBlocked("production-control", "separate production-core frontend smoke failed to unload")
    work = base / f"private-state-{attempt['invocation_id']}"
    work.mkdir(mode=0o700)
    savefiles = work / "savefiles"
    savefiles.mkdir(mode=0o700)
    config, _ = _continuation_work_tree(
        work, savefiles, state_route=True, block_sram_overwrite=False,
        autosave_interval=0)
    config_bytes = read_private_regular_file(config, 12 * 1024)
    if not validate_active_config_destinations(
            config_bytes.decode("utf-8"), work, work / "captures",
            savefiles=savefiles, savestates=work / "savestates", public_state=True,
            stdin_commands=True, block_sram_overwrite=False, autosave_interval=0):
        raise SmokeBlocked("operation-matrix", "private state configuration failed its bounded route contract")
    config_digest = hashlib.sha256(config_bytes).hexdigest()
    log, process_log = work / "retroarch.log", work / "process-output.log"
    invocation = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
    failure_log: Path | None = log
    owner = OwnedContinuationFrontend(
        args, executable=executable, content=content, observed_core=observed_core,
        identity=identity, config=config, log=log, process_log=process_log,
        observed_digest=observed_digest, witness=args.witness.resolve(),
        witness_digest=witness_digest, content_digest=content_digest, core=core,
        failure_root=base)
    collector = MVSObservationCollector(None, log, invocation)
    collector.expect_mask(0)
    exit_code: int | None = None
    saved_mem: bytes | None = None
    restored_mem: bytes | None = None
    witness: dict[str, object] | None = None
    alignment: dict[str, object] | None = None
    capture_boundary: dict[str, object] | None = None
    branch_video: dict[str, object] | None = None
    try:
        owner.start()
        process = owner.process
        if process is None or owner.config_digest != config_digest:
            raise SmokeBlocked("launch", "private observed-core frontend failed its launch identity")
        startup = owner.ready(invocation)
        collector.process = process
        deadline = owner.deadline

        def remaining() -> float:
            value = deadline - time.monotonic()
            if value <= 0:
                raise SmokeBlocked("observations", "private continuation exceeded its invocation deadline")
            return value

        def transition(mask: int) -> None:
            collector.drain()
            collector.expect_mask(mask)
            keys.set_mask(mask)

        with HeldMVSKeys(process) as keys:
            ready = _wait_mvs_event(collector, "R", deadline)
            transition(1)
            coin = _latest_mvs_video(collector.wait_for_video(
                int(ready["successful_video_sequence"]) + 1, 1, remaining()))
            collector.wait_for_video(int(coin["successful_video_sequence"]) + 8, 1, remaining())
            transition(0)
            collector.wait_for_video(int(ready["successful_video_sequence"]) + 600, 0, remaining())
            transition(2)
            start = _wait_mvs_event(collector, "P", deadline)
            if start["sampled_mask"] != 2:
                raise SmokeBlocked("observations", "private scene start event lacks its sampled input")
            transition(0)
            origin_records = collector.wait_for_video(
                int(start["successful_video_sequence"]) + 1, 0, remaining())
            origin = int(_latest_mvs_video(origin_records)["successful_video_sequence"])
            current_mask = 0
            for frame_index in range(1, capture_frame + 1):
                desired = masks[frame_index]
                if desired != current_mask:
                    transition(desired)
                    current_mask = desired
                collector.wait_for_video(origin + frame_index, desired, remaining())
            capture_records = collector.drain()
            capture_boundary = _latest_mvs_video(capture_records)
            started_ns = time.time_ns()
            owner.send("SAVE_STATE")
            _wait_continuation_event_count(log, "S", 1, process, deadline)
            savestate_path = work / "savestates" / f"{content.stem}.state"
            captured = _wait_for_private_rastate(savestate_path, process, started_ns, deadline)
            saved_mem = captured["mem"]
            if not isinstance(saved_mem, bytes):
                raise SmokeBlocked("state-container", "private saved state has no complete GNST payload")

            branch_mask = future_masks[0] ^ 1
            transition(branch_mask)
            branch_baseline = int(_latest_mvs_video(collector.drain())["successful_video_sequence"])
            branch_records = collector.wait_for_video(branch_baseline + 1, branch_mask, remaining())
            branch_video = _latest_mvs_video(branch_records)
            transition(future_masks[0])
            owner.send("LOAD_STATE")
            # Wait for RetroArch's early restore marker before pausing. Sending
            # both commands in one poll can coalesce them before Load State is
            # applied; every callback that runs while waiting remains part of
            # the measured continuation and is checked below.
            _wait_continuation_event_count(
                log, "R", 1, process, deadline, poll_interval=0.001)
            owner.send("PAUSE_TOGGLE")
            restored_states = wait_for_continuation_restore_states(log, 1, process, deadline)
            restored_mem = restored_states[0]
            require_matching_frontend_mem(restored_mem, saved_mem)
            _wait_for_paused_mvs_frontend(collector, process, deadline)
            already_completed = completed_continuation_frame_count(read_frontend_log(log))
            if already_completed > CONTINUATION_WINDOW_FRAMES:
                raise SmokeBlocked("continuation-observations",
                                   "state load advanced beyond its measured continuation window")
            restore_boundary = branch_video
            for index in range(already_completed, CONTINUATION_WINDOW_FRAMES):
                expected_mask = future_masks[index]
                if index:
                    transition(expected_mask)
                    time.sleep(KEY_HOLD_SECONDS)
                owner.send("FRAMEADVANCE")
                wait_for_continuation_frame(log, index + 1, process, deadline)
                collector.drain()
            final_records = collector.drain()
            observed = parse_continuation_observations(read_frontend_log(log))
            if ([frame["input_mask"] for frame in observed["frames"]] != future_masks or
                    observed["restore"].get("state") != saved_mem):
                raise SmokeBlocked("continuation-observations", "restored scene inputs or RASTATE payload diverged")
            replay_module = importlib.import_module("mvs.frontend_replay")
            alignment = replay_module.continuation_alignment(
                final_records, observed["frames"], invocation_id=invocation,
                after_video_sequence=int(restore_boundary["successful_video_sequence"]))
            witness = invoke_frontend_native_witness(
                frontend_native_witness_runner(args), content, restored_mem, observed, work,
                "private-scene-continuation")
            comparison = witness.get("comparison")
            if (not isinstance(comparison, dict) or
                    comparison.get("nonzero_audio_samples", 0) <= 0 or
                    comparison.get("nonzero_video_bytes", 0) <= 0):
                raise SmokeBlocked("continuation-witness", "private continuation did not emit meaningful raw core outputs")
        if (sha256(config) != config_digest or sha256(content) != content_digest or
                sha256(observed_core) != observed_digest or
                sha256(args.witness.resolve()) != witness_digest or
                sha256(core) != identity["core_sha256"]):
            raise SmokeBlocked("identity", "private continuation artifact changed while the frontend was running")
        _revalidate_phase09_scene(context, args)
        if sha256(context["importer_path"]) != context["importer_digest"]:
            raise SmokeBlocked("identity", "current LB2 importer changed during the continuation")
        exit_code = owner.quit(args.timeout)
    except SmokeBlocked:
        if failure_log is not None:
            preserve_continuation_failure_log(base, failure_log)
        raise
    finally:
        owner.cleanup()
        if owner.process is not None and exit_code is None:
            exit_code = owner.exit_code
    if exit_code != 0 or saved_mem is None or restored_mem is None or witness is None or alignment is None:
        raise SmokeBlocked("unload", "private observed-core continuation did not exit with complete evidence")
    observed = parse_continuation_observations(read_frontend_log(log))
    frame_evidence = [{"input_mask": frame["input_mask"],
                       "cycle_delta": frame["cycle_delta"],
                       "audio_frames": frame["audio_frames"],
                       "video_sha256": hashlib.sha256(frame["video"]).hexdigest(),
                       "audio_sha256": hashlib.sha256(frame["audio"]).hexdigest()}
                      for frame in observed["frames"]]
    production_identity = production["identity"]
    private_identity = _private_state_identity(context, identity, observed_digest, witness_digest)
    attempt["identity"] = {**identity,
                           "production_control_core_sha256": production_identity["core_sha256"],
                           "observed_core_sha256": observed_digest,
                           "witness_sha256": witness_digest,
                           "content_sha256": content_digest}
    return {"status": "pass", "mode": "private-state", "identity": private_identity,
            "production_control": {"status": production.get("status"),
                                   "frontend_unloaded": production.get("frontend_unloaded"),
                                   "core_sha256": production_identity["core_sha256"]},
            "private_continuation": {"saved_mem_sha256": hashlib.sha256(saved_mem).hexdigest(),
                                     "restored_mem_sha256": hashlib.sha256(restored_mem).hexdigest(),
                                     "saved_and_restored_mem_equal": saved_mem == restored_mem,
                                     "branch_mask": future_masks[0] ^ 1,
                                     "branch_video_sequence": (branch_video or {}).get("successful_video_sequence"),
                                     "capture_video_sequence": (capture_boundary or {}).get("successful_video_sequence"),
                                     "future_masks": future_masks,
                                     "alignment": alignment,
                                     "frames": frame_evidence,
                                     "native_witness": witness,
                                     "frontend_exit_code": exit_code,
                                     "configuration_sha256": config_digest,
                                     "autosave_interval_seconds": 0,
                                     "block_sram_overwrite": False,
                                     "sram_claim": "not evaluated"}}


def _run_private_state_transaction(args: argparse.Namespace, base: Path,
                                   attempt: dict[str, object], *,
                                   sram_policy: str | None = None,
                                   production_control: dict[str, object] | None = None
                                   ) -> dict[str, object]:
    """Capture in one frontend, exit it, then restore in a fresh frontend."""
    if sram_policy not in {None, "restore-history", "preserve-current"}:
        raise SmokeBlocked("sram-policy", "unknown fresh-process SRAM policy")
    context = _private_state_scene(args, base)
    executable, core, content, observed_core, identity, observed_digest, \
        witness_digest, content_digest = _continuation_identity(args, attempt)
    _validate_private_state_content_binding(args, context)
    capture_frame = context["capture_frame"]
    masks = context["masks"]
    future_masks = masks[capture_frame + 1:capture_frame + 5]
    if (type(capture_frame) is not int or capture_frame < 1 or
            len(future_masks) != CONTINUATION_WINDOW_FRAMES or masks[0] != 0):
        raise SmokeBlocked("input", "selected scene continuation window is outside its approved schedule")
    validate_continuation_operation_matrix(
        "sram-policies" if sram_policy is not None else "private-state",
        state_operations=True, autosave_interval=0,
        external_sram_write=False)
    refuse_stacked_launch()
    production = (production_control if production_control is not None else
                  _run_private_state_production_control(
                      args, base, executable=executable, core=core, content=content,
                      identity=identity, content_digest=content_digest,
                      attempt=attempt))
    if (not isinstance(production, dict) or
            production.get("frontend_unloaded") is not True or
            not isinstance(production.get("identity"), dict) or
            production["identity"].get("core_sha256") != identity["core_sha256"]):
        raise SmokeBlocked("production-control", "separate production-core frontend smoke failed to unload")

    invocation = str(attempt["invocation_id"])
    work_root = base
    policy_savefiles: Path | None = None
    seed_a: dict[str, object] | None = None
    public_writer: dict[str, object] | None = None
    initial_historical_sram: bytes | None = None
    if sram_policy is not None:
        work_root = base / f"sram-policy-{sram_policy}-{invocation}"
        if work_root.exists() or work_root.is_symlink():
            raise SmokeBlocked("launch", "fresh policy workspace already exists")
        work_root.mkdir(mode=0o700)
        policy_savefiles = work_root / "savefiles"
        policy_savefiles.mkdir(mode=0o700)
        public_writer = _prepare_private_policy_public_writer(args, work_root, content)
        seed_a = _run_private_policy_public_writer(
            public_writer, base=work_root, savefiles=policy_savefiles,
            run_id="historical-a", incoming=bytes(0x10000), outcome="A")
        initial_historical_sram = _public_writer_expected_sram(bytes(0x10000), "A")
    export_work = work_root / f"fresh-exporter-{invocation}"
    if export_work.exists() or export_work.is_symlink():
        raise SmokeBlocked("launch", "fresh exporter workspace already exists")
    export_work.mkdir(mode=0o700)
    export_savefiles = policy_savefiles or export_work / "savefiles"
    if policy_savefiles is None:
        export_savefiles.mkdir(mode=0o700)
    export_system = None
    if getattr(args, "content_route", "gnmv") == "zip":
        export_system, _bios_copy, bios_digest = prepare_zip_frontend_inputs(
            export_work, content, args.system_bios)
        if bios_digest != sha256(args.system_bios):
            raise SmokeBlocked("identity", "fresh exporter BIOS copy differs from its pinned input")
    export_config, _ = _continuation_work_tree(
        export_work, export_savefiles, state_route=True,
        block_sram_overwrite=sram_policy == "preserve-current", autosave_interval=0,
        system_directory=export_system,
        catalog_core=observed_core, catalog_core_sha256=observed_digest)
    export_config_digest = effective_frontend_configuration_sha256(
        export_config, export_work)
    export_log = export_work / "retroarch.log"
    export_process_log = export_work / "process-output.log"
    expected_prefix = masks[:capture_frame + 1]
    if (len(expected_prefix) != capture_frame + 1 or
            expected_prefix[0] != 0 or expected_prefix[-1] != 0):
        raise SmokeBlocked("input", "fresh exporter prefix is not the bound neutral capture schedule")
    capture_sequence = len(expected_prefix)
    export_state_path = export_work / "savestates" / f"{content.stem}.state"
    export_replay_path = export_state_path.with_suffix(".replay0")
    # S/transition/periodic records cover the prefix independently of L3.
    # Request the exact capture and fail sentinel only; a dense long prefix
    # would exhaust the fixed MVS observation cap before the paused save.
    export_replay = write_private_bsv_replay(
        export_replay_path, [*expected_prefix, 32],
        dense_ranges=[(capture_sequence, capture_sequence + 1)])
    export_owner = OwnedContinuationFrontend(
        args, executable=executable, content=content, observed_core=observed_core,
        identity=identity, config=export_config, log=export_log,
        process_log=export_process_log, observed_digest=observed_digest,
        witness=args.witness.resolve(), witness_digest=witness_digest,
        content_digest=content_digest, core=core, failure_root=base,
        process_local=True, replay_file=export_replay_path,
        frame_limit=min(8192, capture_sequence + PROCESS_LOCAL_PAUSE_LEAD_FRAMES),
        catalog_required=True)
    export_collector = MVSObservationCollector(None, export_log, invocation + "-export")
    export_frame_reader = PrivateFrontendFrameRows(export_log)
    exporter: dict[str, object] | None = None
    saved_mem: bytes | None = None
    state_container: bytes | None = None
    export_exit: int | None = None
    export_process = None
    capture_boundary: dict[str, object] | None = None
    try:
        export_started_at_ns = time.time_ns()
        export_owner.start()
        export_process = export_owner.process
        if export_process is None:
            raise SmokeBlocked("launch", "fresh exporter process did not start")
        export_start_identity = _read_owned_process_start(export_process.pid)
        if not export_start_identity:
            raise SmokeBlocked("identity", "fresh exporter process-start identity is unavailable")
        if export_owner.config_digest == "":
            raise SmokeBlocked("identity", "fresh exporter configuration identity is unavailable")
        export_owner.ready(invocation + "-export")
        export_collector.process = export_process
        deadline = export_owner.deadline
        pause_checkpoint = max(1, capture_sequence - PROCESS_LOCAL_PAUSE_LEAD_FRAMES)
        # RA69a4f verbosity.c RARCH_LOG_V flushes the owned logfile after
        # each message. Its macOS stdout mirror is unflushed and may strand
        # even a partial core audio row at pause. Use the same flushed source
        # as the MVS collector for all exact audio counts; command replies
        # remain on export_process_log. No extra guest frame is needed.
        wait_for_private_frontend_frame_rows(
            export_log, export_process, pause_checkpoint, deadline,
            frame_reader=export_frame_reader)
        # Pinned RA69a4f runloop.c:7326 renders cached video during ordinary
        # PAUSE, spending --max-frames while guest/BSV progress is stopped.
        # FRAMEADVANCE enters its polling/sleep pause instead (6583-6634,
        # 6690-6693), executing one next prefix row before holding. The exact
        # row checks below include that row; save's atomic recovery sequence
        # later clears this mode before HALT_REPLAY/SAVE_STATE.
        export_owner.send("FRAMEADVANCE")
        _wait_for_private_paused_mvs_frontend(export_owner, export_collector)
        paused_rows = read_live_frontend_audio_frame_snapshot(
            export_log, export_process, deadline)
        paused_at = len(paused_rows)
        if (paused_at > capture_sequence or
                [row["sampled_mask"] for row in paused_rows[:paused_at]] !=
                expected_prefix[:paused_at]):
            raise SmokeBlocked("input", "process-local BSV prefix diverged before its neutral capture row")
        frame_advance_steps = 1  # Includes the step that entered special pause.
        # A loaded host can need longer than the frontend's original launch
        # budget for the full fixed prefix. Give the exact-row stage its own
        # timeout; the fixed boundary and mask checks are unchanged.
        prefix_deadline = time.monotonic() + args.timeout
        while paused_at < capture_sequence:
            export_owner.send("FRAMEADVANCE")
            advanced_rows = wait_for_private_frontend_frame_rows(
                export_log, export_process, paused_at + 1, prefix_deadline,
                frame_reader=export_frame_reader)
            if (len(advanced_rows) != paused_at + 1 or
                    advanced_rows[-1].get("sequence") != paused_at + 1 or
                    advanced_rows[-1].get("sampled_mask") != expected_prefix[paused_at]):
                raise SmokeBlocked("input", "FRAMEADVANCE diverged from the fixed LB2 prefix")
            paused_rows = advanced_rows
            paused_at += 1
            frame_advance_steps += 1
        export_records = export_collector.drain()
        sampled_prefix = sampled_mvs_masks(
            {"observations": export_records,
             "invocation_id": export_collector.invocation_id},
            capture_sequence, require_video_through_frame=False)
        prefix_videos = [row for row in export_records if row.get("event_kind") == "V"]
        if (sampled_prefix != expected_prefix or
                [row.get("sampled_mask") for row in paused_rows[:capture_sequence]] !=
                expected_prefix or not prefix_videos):
            raise SmokeBlocked("input", "two-port BSV callbacks differ from the fixed LB2 prefix")
        capture_boundary = _latest_mvs_video(export_records)
        if capture_boundary.get("sampled_mask") != 0:
            raise SmokeBlocked("input", "fresh exporter capture point is not neutral")
        state_started_ns = time.time_ns()
        saved_state = save_private_process_local_state(
            export_owner, export_log, export_state_path,
            state_started_ns, after_frame_advance=True, require_public_sram=False)
        state_container = saved_state["container"]
        saved_mem = saved_state["mem"]
        save_records = [values for kind, values in continuation_marker_records(
            read_frontend_log(export_log)) if kind == "S"]
        if (not isinstance(state_container, bytes) or
                not isinstance(saved_mem, bytes) or
                extract_rastate_mem(state_container) != saved_mem or
                len(save_records) != 1 or save_records[0][1] != capture_sequence):
            raise SmokeBlocked("state-container", "fresh exporter did not save the exact neutral replay boundary")
        export_neutral_rows = wait_for_private_frontend_frame_rows(
            export_log, export_process, capture_sequence + 1, prefix_deadline,
            frame_reader=export_frame_reader)
        if any(row.get("sampled_mask") != 0
               for row in export_neutral_rows[capture_sequence:]):
            raise SmokeBlocked("input", "HALT_REPLAY did not preserve a neutral capture sentinel")
        retire_private_bsv_replay(export_replay_path, str(export_replay["sha256"]))
        exporter = {
            "invocation_id": invocation,
            "pid": export_process.pid,
            "process_start": export_start_identity,
            "started_at_ns": export_started_at_ns,
            "exited_at_ns": None,
            "exited": False,
            "exit_code": None,
            "save_event": True,
            "state_container_sha256": hashlib.sha256(state_container).hexdigest(),
            "native_mem_sha256": hashlib.sha256(saved_mem).hexdigest(),
            "native_mem_bytes": len(saved_mem),
            "autosave_interval_seconds": 0,
            "input_transport": "pinned-two-port-bsv-plus-stdin",
            "replay_sha256": export_replay["sha256"],
            "replay_callback_samples": export_replay["callback_sample_count"],
            "capture_frame_sequence": capture_sequence,
            "save_completed_frame_sequence": save_records[0][1],
            "frame_advance_steps": frame_advance_steps,
            "replay_halted_before_next_guest_frame": True,
            "halt_sentinel_sampled_neutral": True,
        }
        export_exit = export_owner.quit(args.timeout)
        export_exited_at_ns = time.time_ns()
        if not frontend_exited(export_process) or running_retroarch_pids():
            raise SmokeBlocked("unload", "fresh exporter remained alive before importer launch")
        if exporter is None:
            raise SmokeBlocked("state-container", "fresh exporter lost its BSV capture evidence")
        exporter.update(exited_at_ns=export_exited_at_ns, exited=True,
                        exit_code=export_exit)
    except SmokeBlocked:
        preserve_continuation_failure_log(base, export_log)
        raise
    finally:
        export_owner.cleanup()
        if export_owner.process is not None and export_exit is None:
            export_exit = export_owner.exit_code

    if (export_exit != 0 or exporter is None or state_container is None or
            saved_mem is None or capture_boundary is None):
        raise SmokeBlocked("unload", "fresh exporter did not terminate with a complete state capture")

    reset_prefix = invoke_independent_reset_prefix_state(
        frontend_native_witness_runner(args), Path(context["content"]), context,
        export_work, initial_sram=initial_historical_sram)
    require_matching_frontend_mem(saved_mem, reset_prefix["state"])
    export_rows = parse_frontend_audio_frame_records(read_frontend_log(export_log))
    export_masks = [row["sampled_mask"] for row in export_rows]
    if (export_masks[:capture_sequence] != expected_prefix or
            any(mask != 0 for mask in export_masks[capture_sequence:])):
        raise SmokeBlocked("sram-policy", "exporter exit history differs from the prefix and neutral recovery")
    exporter_final_state = _invoke_independent_neutral_tail(
        frontend_native_witness_runner(args), Path(context["content"]),
        reset_prefix["state"], export_masks[capture_sequence:], export_work)

    seed_b: dict[str, object] | None = None
    current_mem: bytes | None = None
    initial_current_sram: bytes | None = None
    if sram_policy is not None and policy_savefiles is not None and public_writer is not None:
        _require_sram_writeback(policy_savefiles, exporter_final_state)
        incoming_b = extract_mvs_save_ram(exporter_final_state)
        seed_b = _run_private_policy_public_writer(
            public_writer, base=work_root, savefiles=policy_savefiles,
            run_id="current-b", incoming=incoming_b, outcome="B")
        initial_current_sram = _public_writer_expected_sram(incoming_b, "B")

    import_work = work_root / f"fresh-importer-{invocation}"
    if import_work.exists() or import_work.is_symlink():
        raise SmokeBlocked("launch", "fresh importer workspace already exists")
    import_work.mkdir(mode=0o700)
    import_savefiles = policy_savefiles or import_work / "savefiles"
    if policy_savefiles is None:
        import_savefiles.mkdir(mode=0o700)
    import_system = None
    if getattr(args, "content_route", "gnmv") == "zip":
        import_system, _bios_copy, bios_digest = prepare_zip_frontend_inputs(
            import_work, content, args.system_bios)
        if bios_digest != sha256(args.system_bios):
            raise SmokeBlocked("identity", "fresh importer BIOS copy differs from its pinned input")
    import_config, import_captures = _continuation_work_tree(
        import_work, import_savefiles, state_route=True,
        block_sram_overwrite=sram_policy == "preserve-current", autosave_interval=0,
        system_directory=import_system,
        catalog_core=observed_core, catalog_core_sha256=observed_digest)
    import_config_digest = effective_frontend_configuration_sha256(
        import_config, import_work)
    if import_config_digest != export_config_digest:
        raise SmokeBlocked("identity", "exporter and importer effective configurations differ")
    if sram_policy is not None and seed_b is not None:
        before_import = frontend_sram_snapshot(import_savefiles)
        if (before_import is None or
                before_import.get("sha256") != seed_b.get("sha256")):
            raise SmokeBlocked("sram-policy", "importer did not receive the measured current SRAM bytes")
    import_state_path = import_work / "savestates" / f"{content.stem}.state"
    write_private_bytes(import_state_path, state_container, RASTATE_MAX_BYTES)
    if read_private_regular_file(import_state_path, RASTATE_MAX_BYTES) != state_container:
        raise SmokeBlocked("state-container", "fresh importer state copy changed the captured container")
    import_log = import_work / "retroarch.log"
    import_process_log = import_work / "process-output.log"
    import_invocation = invocation + "-import"
    import_owner = OwnedContinuationFrontend(
        args, executable=executable, content=content, observed_core=observed_core,
        identity=identity, config=import_config, log=import_log,
        process_log=import_process_log, observed_digest=observed_digest,
        witness=args.witness.resolve(), witness_digest=witness_digest,
        content_digest=content_digest, core=core, failure_root=base,
        process_local=True, frame_limit=CONTINUATION_IMPORT_FRAME_CEILING,
        catalog_required=True)
    import_collector = MVSObservationCollector(None, import_log, import_invocation)
    importer: dict[str, object] | None = None
    importer_process = None
    import_exit: int | None = None
    restored_mem: bytes | None = None
    effective_mem: bytes | None = None
    witness: dict[str, object] | None = None
    policy_result: dict[str, object] | None = None
    alignment: dict[str, object] | None = None
    restore_boundary: dict[str, object] | None = None
    try:
        import_started_at_ns = time.time_ns()
        import_owner.start()
        importer_process = import_owner.process
        if importer_process is None:
            raise SmokeBlocked("launch", "fresh importer process did not start")
        import_start_identity = _read_owned_process_start(importer_process.pid)
        if not import_start_identity:
            raise SmokeBlocked("identity", "fresh importer process-start identity is unavailable")
        import_owner.ready(import_invocation)
        import_collector.process = importer_process
        import_deadline = import_owner.deadline
        import_collector.drain()
        import_owner.send("PAUSE_TOGGLE")
        _wait_for_private_paused_mvs_frontend(import_owner, import_collector)
        # The guest is now held, so this is the last pre-pause MVS video record.
        # It replaces the post-restore video callback a paused importer cannot emit.
        pre_pause_video = _latest_mvs_video(import_collector.drain())
        import_owner.send("STATE_SLOT_PLUS")
        startup_state_started_ns = time.time_ns()
        startup_state = save_private_process_local_state(
            import_owner, import_log,
            import_work / "savestates" / f"{content.stem}.state1",
            startup_state_started_ns, require_public_sram=False)
        startup_rows = read_live_frontend_audio_frame_snapshot(
            import_log, importer_process, import_deadline)
        startup_masks = [row["sampled_mask"] for row in startup_rows]
        if not startup_masks or any(mask != 0 for mask in startup_masks):
            raise SmokeBlocked("sram-policy", "fresh importer startup history is not independently reproducible neutral input")
        import_owner.send("STATE_SLOT_MINUS")
        previous_restores = continuation_event_count(read_frontend_log(import_log), "R")
        if previous_restores != 0:
            raise SmokeBlocked("continuation-observations",
                               "fresh importer had an unexpected prior restore")
        import_owner.send("LOAD_STATE")
        # The synchronous continuation R marker is observed live on the owned
        # logfile, which the pinned frontend flushes after every log message.
        # Its macOS stdout mirror is fully buffered, so process-output.log stays
        # final evidence rather than the live wait channel.
        restore_boundary = _wait_continuation_restore_boundary(
            import_log, pre_pause_video, importer_process, import_deadline,
            previous_restores=previous_restores)
        restored_states = wait_for_continuation_restore_states(
            import_log, 1, importer_process, import_deadline,
            expected_identity=restore_boundary["channel_identity"])
        restored_mem = restored_states[0]
        if (restore_boundary["executed_cycles"] <= 0 or
                restore_boundary["successful_video_sequence"] <= 0 or
                restore_boundary["payload_bytes"] != len(restored_mem)):
            raise SmokeBlocked("continuation-observations", "fresh restore lacks a completed-frame witness")
        already_completed = completed_continuation_frame_count(
            read_frontend_log(import_log,
                              expected_identity=restore_boundary["channel_identity"]))
        if already_completed != 0:
            raise SmokeBlocked("continuation-observations",
                               "fresh importer advanced before its separate BSV suffix")
        if sram_policy is not None:
            effective_started_ns = time.time_ns()
            effective_state = save_private_process_local_state(
                import_owner, import_log, import_state_path, effective_started_ns,
                require_public_sram=False)
            effective_mem = effective_state["mem"]
            if not isinstance(effective_mem, bytes):
                raise SmokeBlocked("state-container", "policy importer lacks a measured post-restore state")
        suffix_replay_path = import_state_path.with_suffix(".replay0")
        suffix_replay = start_private_bsv_replay(
            import_owner, suffix_replay_path, [0, *future_masks, 32])
        # The restore can consume most of the importer's original deadline. Give
        # the bounded suffix stage its own args.timeout budget so a slow restore
        # cannot starve the four FRAMEADVANCE waits.
        suffix_deadline = time.monotonic() + args.timeout
        rows_before_suffix = read_live_frontend_audio_frame_snapshot(
            import_log, importer_process, suffix_deadline)
        suffix_row_base = len(rows_before_suffix)
        for index, expected_mask in enumerate(future_masks):
            import_owner.send("FRAMEADVANCE")
            wait_for_continuation_frame(
                import_log, index + 1, importer_process, suffix_deadline)
            frame_rows = wait_for_private_frontend_frame_rows(
                import_log, importer_process,
                suffix_row_base + index + 1, suffix_deadline,
                context={"args_timeout": args.timeout,
                         "suffix_entry_budget_ms":
                             int((suffix_deadline - time.monotonic()) * 1000)})
            if (len(frame_rows) != suffix_row_base + index + 1 or
                    frame_rows[-1].get("sampled_mask") != expected_mask):
                raise SmokeBlocked("input", "fresh BSV suffix sampled a mask outside the fixed schedule")
            import_collector.drain()
        records = import_collector.drain()
        # Freeze the four-frame subject stream before its post-suffix save.
        # Raw decoding, full comparisons and independent native execution must
        # not consume the live frontend's frame/deadline/neutral-tail budgets.
        suffix_observation_log = read_frontend_log(import_log)
        post_suffix_started_ns = time.time_ns()
        post_suffix_state = save_private_process_local_state(
            import_owner, import_log, import_state_path,
            post_suffix_started_ns, after_frame_advance=True, require_public_sram=False)
        post_suffix_mem = post_suffix_state["mem"]
        retire_private_bsv_replay(suffix_replay_path, str(suffix_replay["sha256"]))
        import_exit = import_owner.quit(args.timeout)
        import_exited_at_ns = time.time_ns()
        if (import_exit != 0 or not frontend_exited(importer_process) or
                running_retroarch_pids()):
            raise SmokeBlocked("unload", "fresh importer remained alive after acceptance observations")
        importer = {
            "invocation_id": invocation,
            "pid": importer_process.pid,
            "process_start": import_start_identity,
            "started_at_ns": import_started_at_ns,
            "exited_at_ns": import_exited_at_ns,
            "exited": True,
            "exit_code": import_exit,
            "restore_event": True,
            "loaded_state_container_sha256": hashlib.sha256(state_container).hexdigest(),
            "restored_mem_sha256": hashlib.sha256(restored_mem).hexdigest(),
            "restored_mem_bytes": len(restored_mem),
            "completed_frame_witness": True,
            "autosave_interval_seconds": 0,
            "input_transport": "pinned-two-port-bsv-plus-stdin",
            "startup_slot_mem_sha256": startup_state["mem_sha256"],
            "suffix_replay_sha256": suffix_replay["sha256"],
            "suffix_replay_callback_samples": suffix_replay["callback_sample_count"],
        }
    except SmokeBlocked:
        preserve_continuation_failure_log(base, import_log)
        raise
    finally:
        import_owner.cleanup()
        if import_owner.process is not None and import_exit is None:
            import_exit = import_owner.exit_code
    try:
        if import_exit != 0 or importer is None or restored_mem is None:
            raise SmokeBlocked("unload", "fresh importer did not terminate with complete restore evidence")
        # Positive normal death and cleanup above are prerequisites for every
        # independent importer history and full subject/oracle comparison.
        if startup_state["mem"] == saved_mem:
            raise SmokeBlocked("state-container", "fresh importer startup slot unexpectedly equals exporter state")
        require_matching_frontend_mem(restored_mem, saved_mem)
        if sram_policy is not None:
            startup_work = import_work / "startup-history"
            startup_work.mkdir(mode=0o700)
            independent_startup = invoke_independent_reset_prefix_state(
                frontend_native_witness_runner(args), Path(context["content"]),
                _independent_history_context(startup_masks), startup_work,
                initial_sram=initial_current_sram, allow_unrendered=True)
            require_matching_frontend_mem(startup_state["mem"], independent_startup["state"])
            current_mem = independent_startup["state"]
        observed = parse_continuation_observations(suffix_observation_log)
        if ([frame["input_mask"] for frame in observed["frames"]] != future_masks or
                observed["restore"].get("state") != saved_mem or
                observed["restore"].get("completed_frames", 0) <= 0):
            raise SmokeBlocked("continuation-observations",
                               "fresh restore or fixed BSV suffix differs from its captured state")
        if (sram_policy is not None and
                (not isinstance(effective_mem, bytes) or
                 len(observed["paused_states"]) != 1 or
                 observed["paused_states"][0].get("state_bytes") != len(effective_mem))):
            raise SmokeBlocked("sram-policy", "policy effective state lacks one measured paused save event")
        replay_module = importlib.import_module("mvs.frontend_replay")
        alignment = replay_module.continuation_alignment(
            records, observed["frames"], invocation_id=import_invocation,
            after_video_sequence=int(restore_boundary["successful_video_sequence"]))
        expected_checkpoint = reset_prefix["state"]
        if sram_policy is None:
            require_matching_frontend_mem(restored_mem, reset_prefix["state"])
        else:
            if (not isinstance(effective_mem, bytes) or
                    not isinstance(current_mem, bytes)):
                raise SmokeBlocked("sram-policy", "policy importer or current SRAM state is missing")
            if sram_policy == "preserve-current":
                expected_checkpoint = native_state_with_save_ram(
                    reset_prefix["state"], current_mem)
            require_matching_frontend_mem(effective_mem, expected_checkpoint)
        witness = invoke_frontend_native_witness(
            frontend_native_witness_runner(args), Path(context["content"]), expected_checkpoint,
            observed, import_work,
            "fresh-process-continuation" if sram_policy is None else
            f"fresh-process-{sram_policy}", capture_final_state=True)
        expected_suffix_state = witness.pop("final_state", None)
        if not isinstance(expected_suffix_state, bytes):
            raise SmokeBlocked("continuation-witness", "independent suffix lacks its final guest state")
        require_matching_frontend_mem(post_suffix_mem, expected_suffix_state)
        comparison = witness.get("comparison")
        if (not isinstance(comparison, dict) or
                comparison.get("nonzero_audio_samples", 0) <= 0 or
                comparison.get("nonzero_video_bytes", 0) <= 0):
            raise SmokeBlocked("continuation-witness",
                               "fresh state route lacks meaningful raw core outputs")
        parse_continuation_observations(
            read_frontend_log(import_log), require_post_suffix_state=True)
        if (hashlib.sha256(post_suffix_mem).hexdigest() !=
                hashlib.sha256(expected_suffix_state).hexdigest()):
            raise SmokeBlocked("continuation-witness",
                               "frontend suffix guest state differs from the independent reset-prefix witness")
        if sram_policy is not None:
            witness_result = witness.get("result")
            future_outputs = {
                "guest_state": isinstance(witness_result, dict) and
                    witness_result.get("outcome") == "pass",
                "video_bytes": comparison.get("nonzero_video_bytes", 0) > 0,
                "pcm_bytes": comparison.get("nonzero_audio_samples", 0) > 0,
                "emulated_cycles": comparison.get("elapsed_cycles", 0) > 0,
            }
            independent_witness = {
                "started_from_reset": reset_prefix["started_from_reset"],
                "prefix_replayed": reset_prefix["prefix_replayed"],
                "independent_processes": reset_prefix["independent_processes"],
                "assertions": reset_prefix["assertions"],
                "checkpoint_mem_sha256": hashlib.sha256(expected_checkpoint).hexdigest(),
                "reset_prefix_trace_sha256": witness["trace_sha256"],
                "suffix_guest_state_sha256": hashlib.sha256(post_suffix_mem).hexdigest(),
                "reset_prefix_suffix_state_sha256": hashlib.sha256(
                    expected_suffix_state).hexdigest(),
                "future_outputs": future_outputs,
            }
            policy_result = validate_sram_policy_outcome(
                sram_policy, saved_mem, current_mem, effective_mem, 0,
                independent_witness)
        if witness is None or alignment is None:
            raise SmokeBlocked("continuation-witness", "fresh importer lacks complete independent restore evidence")
        if sram_policy is not None:
            final_rows = parse_frontend_audio_frame_records(read_frontend_log(import_log))
            final_masks = [row["sampled_mask"] for row in final_rows]
            if final_masks[:suffix_row_base + 4] != [*startup_masks, *future_masks]:
                raise SmokeBlocked("sram-policy", "importer exit history differs from startup and fixed suffix")
            expected_exit_state = _invoke_independent_neutral_tail(
                frontend_native_witness_runner(args), Path(context["content"]),
                expected_suffix_state, final_masks[suffix_row_base + 4:], import_work)
            _require_sram_writeback(import_savefiles, expected_exit_state)
            if policy_result is None or not isinstance(effective_mem, bytes):
                raise SmokeBlocked("sram-policy", "fresh policy result lacks effective-state evidence")
    except SmokeBlocked:
        preserve_continuation_failure_log(base, import_log)
        raise

    scene = context["scene"]
    media_identity = scene["media_identity"]
    expected_identity = {
        "retroarch_sha256": identity["retroarch_executable_sha256"],
        "core_sha256": identity["core_sha256"],
        "observed_core_sha256": observed_digest,
        "content_sha256": content_digest,
        "bios_sha256": media_identity["bios_sha256"],
        "route_sha256": scene["scene_sha256"],
        "witness_sha256": witness_digest,
        "effective_config_sha256": export_config_digest,
    }
    exporter["identity"] = expected_identity
    importer["identity"] = expected_identity
    lifecycle = validate_fresh_process_lifecycle(
        exporter, importer, expected_identity, invocation)
    if (sha256(export_config) != export_owner.config_digest or
            sha256(import_config) != import_owner.config_digest or
            sha256(content) != content_digest or sha256(observed_core) != observed_digest or
            sha256(args.witness.resolve()) != witness_digest or
            sha256(core) != identity["core_sha256"]):
        raise SmokeBlocked("identity", "fresh continuation source identity changed during execution")
    _revalidate_phase09_scene(context, args)
    if sha256(context["importer_path"]) != context["importer_digest"]:
        raise SmokeBlocked("identity", "current LB2 importer changed during fresh-process continuation")
    observed = parse_continuation_observations(read_frontend_log(import_log))
    frame_evidence = [{
        "input_mask": frame["input_mask"],
        "cycle_delta": frame["cycle_delta"],
        "audio_frames": frame["audio_frames"],
        "video_sha256": hashlib.sha256(frame["video"]).hexdigest(),
        "audio_sha256": hashlib.sha256(frame["audio"]).hexdigest(),
    } for frame in observed["frames"]]
    private_identity = _private_state_identity(
        context, identity, observed_digest, witness_digest)
    attempt["identity"] = {**identity,
                           "observed_core_sha256": observed_digest,
                           "witness_sha256": witness_digest,
                           "content_sha256": content_digest}
    if sram_policy is not None:
        return {
            "status": "pass", "policy": sram_policy,
            "sram_outcome": policy_result["sram_outcome"],
            "hybrid_state": policy_result["hybrid_state"],
            "autosave_interval_seconds": 0,
            "effective_config_sha256": export_config_digest,
            "fresh_process_lifecycle": lifecycle,
            "policy_evidence": policy_result,
            "public_writer_evidence": {
                "historical": seed_a["writer_identity"],
                "current": seed_b["writer_identity"],
            },
            "sram_history": {
                "initial_installed_before_first_frame": True,
                "historical_initial_sha256": hashlib.sha256(initial_historical_sram).hexdigest(),
                "historical_checkpoint_sha256": hashlib.sha256(reset_prefix["state"]).hexdigest(),
                "exporter_exit_sram_sha256": hashlib.sha256(extract_mvs_save_ram(exporter_final_state)).hexdigest(),
                "current_initial_sha256": hashlib.sha256(initial_current_sram).hexdigest(),
                "startup_neutral_frames": len(startup_masks),
                "startup_state_sha256": hashlib.sha256(current_mem).hexdigest(),
                "expected_restore_boundary_sha256": hashlib.sha256(expected_checkpoint).hexdigest(),
                "sram_policy_applied_before_suffix": True,
                "expected_suffix_state_sha256": hashlib.sha256(expected_suffix_state).hexdigest(),
                "exit_sram_sha256": hashlib.sha256(extract_mvs_save_ram(expected_exit_state)).hexdigest(),
            },
            "phase09_identity": private_identity,
            "phase09_scene": _phase09_scene_report(context),
        }
    return {
        "status": "pass", "mode": "fresh-process-continuation",
        "identity": private_identity,
        "production_control": {
            "status": production.get("status"),
            "frontend_unloaded": production.get("frontend_unloaded"),
            "core_sha256": production["identity"]["core_sha256"],
        },
        "fresh_process_lifecycle": lifecycle,
        "private_continuation": {
            "saved_mem_sha256": hashlib.sha256(saved_mem).hexdigest(),
            "restored_mem_sha256": hashlib.sha256(restored_mem).hexdigest(),
            "saved_and_restored_mem_equal": saved_mem == restored_mem,
            "capture_video_sequence": capture_boundary["successful_video_sequence"],
            "future_masks": future_masks,
            "alignment": alignment,
            "frames": frame_evidence,
            "native_witness": witness,
            "phase09_scene": _phase09_scene_report(context),
            "independent_reset_prefix_witness": {
                "started_from_reset": reset_prefix["started_from_reset"],
                "prefix_replayed": reset_prefix["prefix_replayed"],
                "independent_processes": reset_prefix["independent_processes"],
                "checkpoint_mem_sha256": reset_prefix["state_sha256"],
                "reset_prefix_trace_sha256": reset_prefix["trace_sha256"],
                "suffix_guest_state_sha256": hashlib.sha256(post_suffix_mem).hexdigest(),
                "reset_prefix_suffix_state_sha256": hashlib.sha256(expected_suffix_state).hexdigest(),
                "assertions": reset_prefix["assertions"],
                "future_outputs": {
                    "guest_state": True,
                    "video_bytes": True,
                    "pcm_bytes": True,
                    "emulated_cycles": True,
                },
            },
            "exporter_exit_code": export_exit,
            "importer_exit_code": import_exit,
            "configuration_sha256": export_config_digest,
            "autosave_interval_seconds": 0,
            "block_sram_overwrite": False,
            "sram_claim": "not evaluated",
        },
    }


def run_private_state(args: argparse.Namespace) -> dict[str, object]:
    validate_continuation_operation_matrix(
        "private-state", state_operations=True, autosave_interval=0,
        external_sram_write=False)
    base, report_path = private_public_state_workspace(getattr(args, "report", None))
    attempt: dict[str, object] = {
        "schema_version": 1, "mode": "private-state", "status": "running",
        "invocation_id": hashlib.sha256(os.urandom(24)).hexdigest()[:24],
    }
    try:
        result = _run_private_state_transaction(args, base, attempt)
        attempt.update(status="pass", result=result)
        write_private_public_state_report(report_path, attempt)
        return result
    except SmokeBlocked as error:
        status = "blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"
        trace = traceback.extract_tb(error.__traceback__)
        attempt.update(status=status, stage=error.stage,
                       reason=sanitize_diagnostic_text(str(error)),
                       failure_frames=[{"function": frame.name, "line": frame.lineno}
                                       for frame in trace[-6:]],
                       identity=attempt.get("identity", {}))
        diagnostic = _private_state_diagnostic_record(error.diagnostic)
        if diagnostic is not None:
            attempt["diagnostic"] = diagnostic
        write_private_public_state_report(report_path, attempt)
        raise
    except Exception as error:
        trace = traceback.extract_tb(error.__traceback__)
        attempt.update(status="fail", stage="internal",
                       reason=f"execution failed ({type(error).__name__})",
                       internal_error=type(error).__name__,
                       internal_frames=[{"function": frame.name, "line": frame.lineno}
                                        for frame in trace[-6:]],
                       identity=attempt.get("identity", {}))
        symbol = getattr(error, "name", None)
        if isinstance(symbol, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", symbol):
            attempt["internal_symbol"] = symbol
        write_private_public_state_report(report_path, attempt)
        raise


def run_public_state(args: argparse.Namespace) -> dict[str, object]:
    base, report_path = private_public_state_workspace(getattr(args, "report", None))
    attempt: dict[str, object] = {
        "schema_version": 1,
        "mode": "public-state",
        "status": "running",
        "invocation_id": hashlib.sha256(os.urandom(24)).hexdigest()[:24],
    }
    try:
        result = _run_public_state_transaction(args, base, attempt)
        attempt.update(status="pass", result=result)
        write_private_public_state_report(report_path, attempt)
        return result
    except SmokeBlocked as error:
        status = "blocked_or_unknown" if error.stage in {
            "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"
        attempt.update(status=status, stage=error.stage,
                       reason=sanitize_diagnostic_text(str(error)),
                       identity=attempt.get("identity", {}))
        if error.stage == "sram-persistence" and isinstance(error.diagnostic, dict):
            attempt["diagnostic"] = {
                key: error.diagnostic[key]
                for key in ("entry_count", "sram_outcome", "bytes", "sha256")
                if key in error.diagnostic
            }
        write_private_public_state_report(report_path, attempt)
        raise
    except Exception as error:
        attempt.update(status="fail", stage="internal",
                       reason=f"execution failed ({type(error).__name__})",
                       identity=attempt.get("identity", {}))
        write_private_public_state_report(report_path, attempt)
        raise


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--retroarch", type=Path, required=True, help="RetroArch .app bundle")
    parser.add_argument("--core", type=Path, required=True, help="built glueyneo_libretro.dylib")
    parser.add_argument("--content", type=Path, required=True,
                        help="generated GNFX fixture or normalized GNMV bundle")
    parser.add_argument(
        "--diagnose", action="store_true",
        help="compare fresh no-content and core/content launches; this is not acceptance",
    )
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--continuation-route",
                        choices=("public-state", "sram-policies", "periodic-save",
                                 "focused-reset-control", "focused-undo-control",
                                 "private-state"),
                        default=None)
    parser.add_argument("--observed-core", type=Path, default=None)
    parser.add_argument("--witness", type=Path, default=None)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--child-pid-file", type=Path, default=None,
                        help="record the launched frontend PID here for the runner's scoped cleanup")
    args = parser.parse_args()
    continuation_arguments = (args.observed_core, args.witness, args.report)
    if args.continuation_route is None and any(value is not None for value in continuation_arguments):
        parser.error("--observed-core, --witness, and --report require a continuation route")
    if args.continuation_route is not None and any(value is None for value in continuation_arguments):
        parser.error("--continuation-route requires --observed-core, --witness, and --report")
    if args.timeout <= 0 or args.timeout > 120:
        parser.error("--timeout must be greater than 0 and at most 120 seconds")
    install_signal_cleanup()
    try:
        if args.continuation_route == "public-state":
            result = run_public_state(args)
        elif args.continuation_route == "private-state":
            result = run_private_state(args)
            result = private_state_public_receipt(result.get("status"))
        elif args.continuation_route == "sram-policies":
            result = run_sram_policies(args)
        elif args.continuation_route == "periodic-save":
            result = run_periodic_save(args)
        elif args.continuation_route == "focused-reset-control":
            result = run_focused_reset_control(args)
        elif args.continuation_route == "focused-undo-control":
            result = run_focused_undo_control(args)
        else:
            result = run_diagnostics(args) if args.diagnose else run_smoke(args)
        print(public_json(result))
        return 0 if result.get("status") == "pass" else 1
    except SmokeBlocked as error:
        if args.continuation_route == "private-state":
            status = "blocked_or_unknown" if error.stage in {
                "preflight", "pre-launch", "launch", "input", "interrupted"} else "fail"
            print(public_json(private_state_public_receipt(status)))
            return 1
        identity: dict[str, str] = {}
        try:
            _, _, _, identity = validate_inputs(args)
        except SmokeBlocked:
            pass
        result: dict[str, object] = {
            "status": "blocked_or_unknown",
            "stage": error.stage,
            "reason": sanitize_diagnostic_text(str(error)),
            "identity": identity,
        }
        if error.diagnostic is not None:
            result["diagnostic"] = error.diagnostic
        if error.availability is not None:
            result["availability"] = error.availability
        print(public_json(result))
        return 1
    except Exception as error:  # A decode or parser failure must not print an unscanned traceback.
        if args.continuation_route == "private-state":
            print(public_json(private_state_public_receipt("fail")))
            return 1
        print(public_json({"status": "blocked_or_unknown", "stage": "internal",
                           "reason": type(error).__name__}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
