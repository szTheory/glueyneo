#!/usr/bin/env python3
"""Private deterministic route replay for the Glueyneo Libretro core.

This tool replays a recorded input schedule against one core build without a
frontend. It is intentionally small and fail-closed: it never prints or stores
media bytes, paths, or digests of private content in public places, and it
bounds every input it reads.

Typical private workflow:

    # Once, from a RetroArch replay recorded on the Deck:
    python3 tools/mvs/replay_route.py parse-bsv \
        --input local/playtest/route.bsv --output local/playtest/route.json

    # Per build, against a private normalized bundle:
    python3 tools/mvs/replay_route.py replay \
        --core build/owned-debug-isolated/glueyneo_libretro.dylib \
        --content local/playtest/mslugx.gnmv \
        --schedule local/playtest/route.json \
        --output local/playtest/receipt.json

The schedule is a JSON object {"schema": 1, "masks": [...]}. Each entry is one
emulated frame's P1/P2 input mask. A checkpoint can save the core state after a
frame and restore it in a later process; `verify-checkpoint` compares a cold
and a restored run so a build change cannot silently make checkpoints stale.
"""

from __future__ import annotations

import argparse
import ctypes as c
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import subprocess
import sys

MAX_SCHEDULE_FRAMES = 200_000
MAX_BSV_BYTES = 16 * 1024 * 1024
MAX_CHECKPOINT_BYTES = 64 * 1024 * 1024
MAX_LOG_LINE_BYTES = 512
MAX_LOG_LINES = 64
BSV_MAGIC = b"2VSB"
BSV_HEADER_BYTES = 40

# Libretro joypad identifiers to the core's Neo Geo P1/P2 input mask bits.
JOYPAD_BITS = {2: 1, 3: 2, 4: 4, 5: 8, 6: 16, 7: 32, 0: 64, 8: 128, 1: 256, 9: 512}
PORT_MASK_BITS = 10


class ReplayRouteError(ValueError):
    """Finite failure token; never include private paths or media bytes."""


def _require(condition: bool, token: str) -> None:
    if not condition:
        raise ReplayRouteError(token)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_regular(path: Path, limit: int, token: str) -> bytes:
    try:
        info = path.lstat()
    except OSError as error:
        raise ReplayRouteError(token) from error
    if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        raise ReplayRouteError(token)
    try:
        return path.read_bytes()
    except OSError as error:
        raise ReplayRouteError(token) from error


def parse_bsv(data: bytes) -> list[int]:
    """Parse a bounded RetroArch BSV1 input replay into per-frame masks.

    The producer this project already uses writes a 40-byte zero-state header,
    then one record per frame: a two-byte keyboard/key-count header, one
    10-byte event per keyed joypad identifier, and a trailing 'f'. Keyboard
    events are rejected rather than guessed at.
    """
    _require(isinstance(data, bytes) and len(data) >= BSV_HEADER_BYTES,
             "invalid BSV header")
    _require(data[:4] == BSV_MAGIC, "invalid BSV magic")
    version = struct.unpack_from("<I", data, 4)[0]
    _require(version == 1, "unsupported BSV version")
    offset = BSV_HEADER_BYTES
    masks: list[int] = []
    while offset < len(data):
        _require(offset + 3 <= len(data), "truncated BSV frame header")
        keyboard, key_count = struct.unpack_from("<BH", data, offset)
        offset += 3
        _require(keyboard == 0, "keyboard BSV events are unsupported")
        _require(key_count <= 64, "BSV frame has too many events")
        mask = 0
        for _ in range(key_count):
            _require(offset + 8 <= len(data), "truncated BSV event")
            port, device, _index, _identifier, key, value = struct.unpack_from(
                "<BBBBHh", data, offset)
            offset += 8
            if port not in (0, 1) or device != 1:
                continue
            bit = JOYPAD_BITS.get(key)
            if bit is None:
                continue
            if value != 0:
                mask |= bit << (PORT_MASK_BITS * port)
        _require(offset < len(data) and data[offset] == ord("f"),
                 "missing BSV frame terminator")
        offset += 1
        masks.append(mask)
        _require(len(masks) <= MAX_SCHEDULE_FRAMES, "BSV exceeds the frame limit")
    _require(bool(masks), "BSV has no frames")
    return masks


def read_schedule(path: Path) -> list[int]:
    data = _read_regular(path, MAX_SCHEDULE_FRAMES * 16, "invalid schedule file")
    try:
        document = json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ReplayRouteError("invalid schedule JSON") from error
    _require(isinstance(document, dict) and document.get("schema") == 1,
             "invalid schedule schema")
    masks = document.get("masks")
    _require(isinstance(masks, list) and 0 < len(masks) <= MAX_SCHEDULE_FRAMES,
             "invalid schedule masks")
    for mask in masks:
        _require(type(mask) is int and 0 <= mask <= 0xFFFFF,
                 "invalid schedule mask")
    return masks


def write_schedule(path: Path, masks: list[int]) -> str:
    _require(isinstance(masks, list) and 0 < len(masks) <= MAX_SCHEDULE_FRAMES,
             "invalid schedule")
    payload = json.dumps({"schema": 1, "masks": masks},
                         separators=(",", ":")).encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return _sha256_bytes(payload)


def _input_mask(masks: list[int], frame: int) -> int:
    return masks[frame - 1] if 1 <= frame <= len(masks) else 0


def _capture_core_log(level: int, fmt, argument) -> str | None:
    """Return one bounded error-level core log line, or None.

    ``log_t`` declares ``fmt`` as ``c_char_p``, so ctypes delivers it as
    ``bytes`` (or None). The format must be compared as bytes directly: calling
    ``c.string_at(fmt)`` treats the bytes as a pointer and segfaults on the
    first error-level line. Only ``argument`` is a real pointer to read.
    """
    if level != 3 or not isinstance(fmt, bytes):  # RETRO_LOG_ERROR only
        return None
    # The core emits bounded fixed strings through "%s\n"; other error formats
    # carry integer varargs and are ignored rather than guessed at.
    if fmt not in (b"%s\n", b"%s") or not argument:
        return None
    try:
        text = c.string_at(argument).decode("utf-8", "replace")
    except Exception:
        return None
    text = text.strip()
    if not text or len(text.encode()) > MAX_LOG_LINE_BYTES:
        return None
    return text


def replay(core_path: Path, content_path: Path, masks: list[int], *,
           max_frames: int | None = None, checkpoint_save: Path | None = None,
           checkpoint_frame: int | None = None,
           checkpoint_restore: Path | None = None,
           checkpoint_mask: int | None = None) -> dict[str, object]:
    """Replay one bounded schedule and return a private, path-free receipt."""
    _require(core_path.is_file(), "core file is missing")
    _require(content_path.is_file(), "content file is missing")
    _require(isinstance(masks, list) and 0 < len(masks) <= MAX_SCHEDULE_FRAMES,
             "invalid schedule")
    frames = len(masks)
    if max_frames is not None:
        _require(type(max_frames) is int and 1 <= max_frames <= frames,
                 "invalid frame limit")
        frames = max_frames
    if checkpoint_save is not None:
        _require(type(checkpoint_frame) is int and
                 1 <= checkpoint_frame <= frames,
                 "invalid checkpoint save request")
    elif checkpoint_frame is not None and checkpoint_restore is None:
        raise ReplayRouteError("invalid checkpoint save request")
    if checkpoint_restore is not None:
        _require(type(checkpoint_frame) is int and 1 <= checkpoint_frame < frames and
                 type(checkpoint_mask) is int and 0 <= checkpoint_mask <= 0xFFFFF,
                 "invalid checkpoint restore request")

    content = _read_regular(content_path, 256 * 1024 * 1024, "invalid content")
    core = c.CDLL(str(core_path.resolve()))

    env_t = c.CFUNCTYPE(c.c_bool, c.c_uint, c.c_void_p)
    video_t = c.CFUNCTYPE(None, c.c_void_p, c.c_uint, c.c_uint, c.c_size_t)
    poll_t = c.CFUNCTYPE(None)
    input_t = c.CFUNCTYPE(c.c_int16, c.c_uint, c.c_uint, c.c_uint, c.c_uint)
    audio_t = c.CFUNCTYPE(c.c_size_t, c.c_void_p, c.c_size_t)
    log_t = c.CFUNCTYPE(None, c.c_int, c.c_char_p, c.c_void_p)

    class Game(c.Structure):
        _fields_ = [("path", c.c_char_p), ("data", c.c_void_p),
                    ("size", c.c_size_t), ("meta", c.c_char_p)]

    class GameInfoExt(c.Structure):
        _fields_ = [("full_path", c.c_char_p), ("archive_path", c.c_char_p),
                    ("archive_file", c.c_char_p), ("dir", c.c_char_p),
                    ("name", c.c_char_p), ("ext", c.c_char_p),
                    ("meta", c.c_char_p), ("data", c.c_void_p),
                    ("size", c.c_size_t), ("file_in_archive", c.c_bool),
                    ("persistent_data", c.c_bool)]

    state = {"frame": 0, "mask": 0, "polls": 0, "videos": 0}
    errors: list[str] = []
    logs: list[str] = []
    fault_line: str | None = None

    def environment(command: int, data) -> bool:
        if command == 65:  # RETRO_ENVIRONMENT_SET_CONTENT_INFO_OVERRIDE
            return True
        if command == 66:  # RETRO_ENVIRONMENT_GET_GAME_INFO_EXT
            if not data:
                return False
            c.cast(data, c.POINTER(c.c_void_p))[0] = c.addressof(game_info_ext)
            return True
        if command == 10:  # RETRO_ENVIRONMENT_SET_PIXEL_FORMAT
            return bool(data) and c.cast(data, c.POINTER(c.c_int))[0] == 1
        if command == 27:  # RETRO_ENVIRONMENT_GET_LOG_INTERFACE
            if not data:
                return False
            c.cast(data, c.POINTER(c.c_void_p))[0] = c.cast(logger, c.c_void_p).value
            return True
        return False

    def video(_data, _width, _height, _pitch) -> None:
        state["videos"] += 1

    def poll() -> None:
        state["polls"] += 1

    def inputs(port: int, device: int, _index: int, key: int) -> int:
        if port not in (0, 1) or device != 1 or key not in JOYPAD_BITS:
            return 0
        return int(bool((state["mask"] >> (PORT_MASK_BITS * port)) &
                        JOYPAD_BITS[key]))

    def audio(_data, count: int) -> int:
        return count

    def log(level: int, fmt, argument) -> None:
        nonlocal fault_line
        text = _capture_core_log(level, fmt, argument)
        if text is None:
            return
        if len(logs) < MAX_LOG_LINES:
            logs.append(text)
        if fault_line is None and "MVS first fault:" in text:
            fault_line = text

    logger = log_t(log)
    callbacks = [env_t(environment), video_t(video), poll_t(poll),
                 input_t(inputs), audio_t(audio)]
    for name, callback in zip(("environment", "video_refresh", "input_poll",
                               "input_state", "audio_sample_batch"), callbacks):
        setter = getattr(core, "retro_set_" + name)
        setter.argtypes, setter.restype = [type(callback)], None
        setter(callback)
    for name in ("retro_init", "retro_run", "retro_unload_game", "retro_deinit"):
        getattr(core, name).argtypes, getattr(core, name).restype = [], None
    core.retro_load_game.argtypes = [c.POINTER(Game)]
    core.retro_load_game.restype = c.c_bool

    full_path = os.fsencode(str(content_path.resolve()))
    content_directory = os.fsencode(str(content_path.parent.resolve()))
    storage = c.create_string_buffer(content)
    game_info_ext = GameInfoExt(
        full_path, None, None, content_directory, b"selected",
        content_path.suffix[1:].encode(), None, c.cast(storage, c.c_void_p),
        len(content), False, False)
    game = Game(full_path, c.cast(storage, c.c_void_p), len(content), None)

    checkpoint: dict[str, object] = {"status": "not-requested"}
    start_frame = 0
    core.retro_init()
    try:
        loaded = bool(core.retro_load_game(c.byref(game)))
        _require(loaded, "core rejected the content")
        if checkpoint_restore is not None:
            _require(_input_mask(masks, checkpoint_frame) == checkpoint_mask,
                     "checkpoint mask does not bind this schedule")
            state_bytes = _read_regular(checkpoint_restore, MAX_CHECKPOINT_BYTES,
                                        "invalid checkpoint file")
            size_fn = getattr(core, "retro_serialize_size", None)
            restore_fn = getattr(core, "retro_unserialize", None)
            _require(size_fn is not None and restore_fn is not None,
                     "checkpoint restore unsupported")
            size_fn.argtypes, size_fn.restype = [], c.c_size_t
            restore_fn.argtypes, restore_fn.restype = [c.c_void_p, c.c_size_t], c.c_bool
            expected = int(size_fn())
            _require(0 < expected <= MAX_CHECKPOINT_BYTES and
                     len(state_bytes) == expected, "checkpoint size rejected")
            buffer = c.create_string_buffer(state_bytes, expected)
            _require(bool(restore_fn(buffer, expected)), "checkpoint restore rejected")
            state["frame"] = checkpoint_frame
            state["mask"] = checkpoint_mask
            start_frame = checkpoint_frame
            checkpoint = {"status": "restored", "frame": checkpoint_frame,
                          "mask": checkpoint_mask, "size": len(state_bytes),
                          "sha256": _sha256_bytes(state_bytes)}
        stop_reason = "schedule-end"
        for frame in range(start_frame + 1, frames + 1):
            state.update(frame=frame, mask=_input_mask(masks, frame),
                         polls=0, videos=0)
            core.retro_run()
            _require(state["polls"] == 1 and state["videos"] == 1,
                     "core callback contract failed")
            if fault_line is not None:
                stop_reason = "fault"
                break
            if checkpoint_save is not None and frame == checkpoint_frame:
                size_fn = getattr(core, "retro_serialize_size", None)
                save_fn = getattr(core, "retro_serialize", None)
                _require(size_fn is not None and save_fn is not None,
                         "checkpoint save unsupported")
                size_fn.argtypes, size_fn.restype = [], c.c_size_t
                save_fn.argtypes, save_fn.restype = [c.c_void_p, c.c_size_t], c.c_bool
                size = int(size_fn())
                _require(0 < size <= MAX_CHECKPOINT_BYTES,
                         "checkpoint size unsupported")
                buffer = c.create_string_buffer(size)
                _require(bool(save_fn(buffer, size)), "checkpoint save rejected")
                state_bytes = c.string_at(buffer, size)
                checkpoint_save.write_bytes(state_bytes)
                checkpoint = {"status": "saved", "frame": frame,
                              "mask": state["mask"], "size": len(state_bytes),
                              "sha256": _sha256_bytes(state_bytes)}
                stop_reason = "checkpoint-saved"
                break
        receipt = {
            "schema": 1,
            "core_sha256": _sha256_file(core_path),
            "content_sha256": _sha256_bytes(content),
            "schedule_sha256": _sha256_bytes(json.dumps(
                {"schema": 1, "masks": masks}, separators=(",", ":")).encode()),
            "frames_requested": frames,
            "frames_executed": state["frame"] - start_frame,
            "start_frame": start_frame,
            "last_frame": state["frame"],
            "stop_reason": stop_reason,
            "fault_line": fault_line,
            "error_lines": logs,
            "checkpoint": checkpoint,
            "final_state_sha256": None,
        }
        size_fn = getattr(core, "retro_serialize_size", None)
        save_fn = getattr(core, "retro_serialize", None)
        if size_fn is not None and save_fn is not None:
            size_fn.argtypes, size_fn.restype = [], c.c_size_t
            save_fn.argtypes, save_fn.restype = [c.c_void_p, c.c_size_t], c.c_bool
            size = int(size_fn())
            if 0 < size <= MAX_CHECKPOINT_BYTES:
                buffer = c.create_string_buffer(size)
                if save_fn(buffer, size):
                    receipt["final_state_sha256"] = _sha256_bytes(
                        c.string_at(buffer, size))
    finally:
        core.retro_unload_game()
        core.retro_deinit()
    return receipt


def _parse_bsv_command(args) -> int:
    data = _read_regular(args.input, MAX_BSV_BYTES, "invalid BSV file")
    masks = parse_bsv(data)
    digest = write_schedule(args.output, masks)
    print(json.dumps({"outcome": "pass", "frames": len(masks),
                      "schedule_sha256": digest}, sort_keys=True))
    return 0


def _replay_command(args) -> int:
    masks = read_schedule(args.schedule)
    receipt = replay(
        args.core, args.content, masks, max_frames=args.max_frames,
        checkpoint_save=args.checkpoint_save,
        checkpoint_frame=args.checkpoint_frame,
        checkpoint_restore=args.checkpoint_restore,
        checkpoint_mask=args.checkpoint_mask)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, sort_keys=True) + "\n")
    print(json.dumps({key: receipt[key] for key in (
        "stop_reason", "last_frame", "frames_executed", "fault_line",
        "checkpoint")}, sort_keys=True))
    return 0


def _run_replay_subprocess(arguments: list[str]) -> None:
    completed = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), *arguments],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        timeout=900, check=False)
    if completed.returncode != 0:
        raise ReplayRouteError("replay subprocess failed")


def _verify_checkpoint_command(args) -> int:
    masks = read_schedule(args.schedule)
    _require(type(args.checkpoint_frame) is int and
             1 <= args.checkpoint_frame < len(masks),
             "invalid verification checkpoint frame")
    import tempfile
    with tempfile.TemporaryDirectory(prefix="glueyneo-verify-") as temporary:
        root = Path(temporary)
        cold_path = root / "cold.json"
        save_path = root / "save.json"
        restored_path = root / "restored.json"
        state_path = root / "state.bin"
        common = ["--core", str(args.core), "--content", str(args.content),
                  "--schedule", str(args.schedule)]
        _run_replay_subprocess(["replay", *common, "--output", str(cold_path)])
        _run_replay_subprocess([
            "replay", *common, "--output", str(save_path),
            "--max-frames", str(args.checkpoint_frame),
            "--checkpoint-save", str(state_path),
            "--checkpoint-frame", str(args.checkpoint_frame)])
        save_receipt = json.loads(save_path.read_text())
        checkpoint = save_receipt.get("checkpoint")
        _require(isinstance(checkpoint, dict) and checkpoint.get("status") == "saved",
                 "checkpoint was not saved")
        _run_replay_subprocess([
            "replay", *common, "--output", str(restored_path),
            "--checkpoint-restore", str(state_path),
            "--checkpoint-frame", str(args.checkpoint_frame),
            "--checkpoint-mask", str(checkpoint["mask"])])
        cold = json.loads(cold_path.read_text())
        restored = json.loads(restored_path.read_text())
    _require(cold.get("last_frame", 0) > args.checkpoint_frame,
             "checkpoint is at or after the cold stop frame")
    final_cold = cold.get("final_state_sha256")
    final_restored = restored.get("final_state_sha256")
    compatible = (
        cold.get("stop_reason") == restored.get("stop_reason") and
        cold.get("last_frame") == restored.get("last_frame") and
        cold.get("fault_line") == restored.get("fault_line") and
        (final_cold is None or final_cold == final_restored))
    result = {
        "schema": 1,
        "checkpoint_compatible": compatible,
        "frame": args.checkpoint_frame,
        "cold_stop_reason": cold.get("stop_reason"),
        "restored_stop_reason": restored.get("stop_reason"),
        "cold_last_frame": cold.get("last_frame"),
        "restored_last_frame": restored.get("last_frame"),
        "cold_fault_line": cold.get("fault_line"),
        "restored_fault_line": restored.get("fault_line"),
        "cold_final_state_sha256": final_cold,
        "restored_final_state_sha256": final_restored,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if compatible else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    parse = commands.add_parser("parse-bsv", help="convert a BSV1 replay to a schedule")
    parse.add_argument("--input", type=Path, required=True)
    parse.add_argument("--output", type=Path, required=True)
    parse.set_defaults(func=_parse_bsv_command)
    run = commands.add_parser("replay", help="replay one schedule against one core")
    run.add_argument("--core", type=Path, required=True)
    run.add_argument("--content", type=Path, required=True)
    run.add_argument("--schedule", type=Path, required=True)
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--max-frames", type=int, default=None)
    run.add_argument("--checkpoint-save", type=Path, default=None)
    run.add_argument("--checkpoint-frame", type=int, default=None)
    run.add_argument("--checkpoint-restore", type=Path, default=None)
    run.add_argument("--checkpoint-mask", type=int, default=None)
    run.set_defaults(func=_replay_command)
    verify = commands.add_parser(
        "verify-checkpoint",
        help="compare a cold route replay with a checkpoint-restored replay")
    verify.add_argument("--core", type=Path, required=True)
    verify.add_argument("--content", type=Path, required=True)
    verify.add_argument("--schedule", type=Path, required=True)
    verify.add_argument("--checkpoint-frame", type=int, required=True)
    verify.add_argument("--output", type=Path, required=True)
    verify.set_defaults(func=_verify_checkpoint_command)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (ReplayRouteError, OSError, ValueError) as error:
        print(f"REPLAY_ROUTE {{\"outcome\":\"fail\",\"error\":{json.dumps(str(error))}}}",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
