#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Independent input and output checks for Star Catch."""
import argparse
from array import array
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager

sys.dont_write_bytecode = True
from check import HERE, build, manifest, require, run

START, LEFT, RIGHT, ACTION = 2, 16, 32, 64
WIDTH, HEIGHT = 320, 224
FRAME_BYTES = WIDTH * HEIGHT * 3
LANES = (9, 19, 29)
YELLOW, CYAN, GREEN = ("ffff00", "00ffff", "00ff00")


def script(length, events):
    buttons = bytearray(length)
    for frame, mask in events.items():
        buttons[frame] = mask
    return buttons


def observe(player, bundle, buttons):
    require(0 < len(buttons) <= 1800, "invalid frame count")
    data = str(len(bundle)).encode() + b"\n" + bundle + buttons
    result = subprocess.run([player], input=data, capture_output=True, timeout=120)
    require(result.returncode == 0, f"consumer failed: {result.stderr.decode(errors='replace')}")
    source = io.BytesIO(result.stdout)
    build_id = source.readline().decode().strip()
    frames = []
    for index, expected in enumerate(buttons):
        number, mask, ticks, count, cost, elapsed = source.readline().split()
        require(int(number) == index and int(mask) == expected, "input mismatch")
        require(0 < int(count) <= 1624 and int(count) % 2 == 0, "invalid PCM count")
        image = source.read(FRAME_BYTES)
        pcm = source.read(int(count) * 2)
        require(len(image) == FRAME_BYTES and len(pcm) == int(count) * 2, "truncated output")
        samples = array("h", pcm)
        frames.append((image, max(map(abs, samples)), int(ticks), float(cost), pcm, float(elapsed)))
    require(not source.read(1), "unexpected output")
    return build_id, frames


def tile(image, x, y):
    start = (y * 8 * WIDTH + x * 8) * 3
    return b"".join(image[start + row * WIDTH * 3:start + row * WIDTH * 3 + 24]
                    for row in range(8))


def center(image, x, y):
    return tile(image, x, y)[108:111].hex()


def check_game(player, bundle, record):
    # A release separates each action. Left and right are held across multiple
    # frames to distinguish edge-triggered movement from repeat.
    win = winning_inputs()
    loss = script(130, {0: START, 126: START})
    wrong = script(130, {0: START, 52: ACTION, 69: RIGHT, 112: ACTION})
    held = script(130, {0: START, 1: LEFT, 65: RIGHT})
    held[52:] = bytes([ACTION] * (len(held) - 52))
    held[65] |= RIGHT
    title = script(5, {})
    boundary = script(123, {0: START, 1: LEFT, 60: RIGHT, 121: START})
    scenarios = {"title": title, "win": win, "idle": loss, "wrong": wrong, "held": held,
                 "boundary": boundary}
    results = {}
    for name, buttons in scenarios.items():
        build_id, frames = observe(player, bundle, buttons)
        if "build_id" in record:
            require(build_id == record["build_id"], "provider identity changed")
        record["build_id"] = build_id
        results[name] = frames
    check_results(results)
    # Negative controls exercise the verifier itself, without changing the guest.
    for muted in (False, True):
        bad = dict(results)
        bad["win"] = [(image, 0, ticks, cpu, bytes(len(pcm)), elapsed) if muted
                      else (bytes(FRAME_BYTES), peak, ticks, cpu, pcm, elapsed)
                      for image, peak, ticks, cpu, pcm, elapsed in results["win"]]
        try:
            check_results(bad)
        except SystemExit:
            continue
        raise SystemExit("blank or muted control passed")
    record["scenarios"] = {name: {"frames": len(frames), "ticks": frames[-1][2],
                                 "video_sha256": stream_digest(frames, 0),
                                 "pcm_sha256": stream_digest(frames, 4),
                                 "inputs_sha256": hashlib.sha256(scenarios[name]).hexdigest(),
                                 "audible_frames": [i for i, frame in enumerate(frames) if frame[1] > 100]}
                           for name, frames in results.items()}


def winning_inputs():
    return script(190, {0: START, 1: LEFT, 2: LEFT, 3: LEFT,
                        52: ACTION, 53: ACTION, 65: RIGHT, 112: ACTION,
                        125: RIGHT, 172: ACTION, 186: START})


def stream_digest(frames, field):
    sha = hashlib.sha256()
    for frame in frames:
        sha.update(frame[field])
    return sha.hexdigest()


def check_results(results):
    win, idle, wrong, held = (results[key] for key in ("win", "idle", "wrong", "held"))
    boundary = results["boundary"]
    require(center(boundary[59][0], 9, 22) == CYAN and
            center(boundary[60][0], 19, 22) == CYAN and center(boundary[61][0], 19, 22) == CYAN,
            "drop boundary lost a movement tap")
    require(boundary[121][0] == boundary[0][0] and boundary[122][1] == 0,
            "replay during the result tone failed")
    for tick in range(60):
        require(center(win[tick][0], 9, 6 + tick // 4) == YELLOW, f"star at tick {tick}")
    for frame, x in ((0, 19), (1, 9), (3, 9), (65, 19), (125, 29)):
        require(center(win[frame][0], x, 22) == CYAN, f"catcher at frame {frame}")
    require(center(win[52][0], 9, 22) == GREEN and center(wrong[52][0], 19, 22) == CYAN,
            "aligned and wrong catches indistinguishable")
    require(tile(win[120][0], 10, 3) != tile(held[120][0], 10, 3), "held action repeated")
    require(tile(win[180][0], 18, 13) != tile(idle[120][0], 18, 13), "no distinct results")
    for frames, restart in ((win, 186), (idle, 126)):
        require(frames[restart][0] == frames[0][0], "restart differs from a fresh round")
    for frames, events in ((win, (60, 120, 180)), (idle, (60, 120))):
        for start in events:
            require(frames[start][1] > 100 and frames[start + 5][1] == 0, "sound event failed")
    require(tile(wrong[120][0], 31, 3) == tile(idle[120][0], 31, 3),
            "wrong lane did not miss")
    for name, ticks in (("win", (0, 60, 120, 180)), ("idle", (0, 60, 120))):
        for score, tick in enumerate(ticks):
            image = results[name][tick][0]
            digit = tile(image, 10 if name == "win" else 31, 3)
            require(glyph(digit) == DIGITS[score], f"{name} progress at frame {tick}")
    for image, x, y, word in ((results["title"][0][0], 14, 13, "PRESS START"),
                              (win[0][0], 15, 1, "STAR CATCH"),
                              (win[0][0], 5, 25, "LEFT RIGHT MOVE  A CATCH IN GATE"),
                              (win[0][0], 9, 26, "3 CATCHES WIN  2 MISS LOSE"),
                              (win[180][0], 14, 15, "START REPLAY"),
                              (idle[120][0], 14, 15, "START REPLAY"),
                              (win[180][0], 18, 13, "WIN"),
                              (idle[120][0], 18, 13, "LOSS")):
        require([glyph(tile(image, x + index, y)) for index in range(len(word))] ==
                [LETTERS[key] for key in word], f"missing or illegible {word}")
    for name, frames in results.items():
        events = {"title": (), "win": (60, 120, 180), "boundary": (60, 120)}.get(name, (60, 120))
        for index, frame in enumerate(frames):
            offset = min((index - t for t in events if index >= t), default=99)
            if name == "boundary" and index >= 122:
                require(frame[1] == 0, "replay did not silence the result tone")
            elif offset < 4 and not (name == "boundary" and index == 121):
                samples = array("h", frame[4])
                require(sum(abs(s) > 100 for s in samples) > len(samples) // 2,
                        f"{name} missing effect at frame {index}")
            elif offset > 4:
                require(frame[1] == 0, f"{name} unexpected sound at frame {index}")


def glyph(data):
    return tuple(sum(1 << (5 - x) for x in range(1, 6) if any(data[24*y+3*x:24*y+3*x+3]))
                 for y in range(7))


DIGITS = ((14,17,19,21,25,17,14), (4,12,4,4,4,4,14),
          (14,17,1,2,4,8,31), (30,1,1,14,1,1,30))
LETTERS = {
    "2": DIGITS[2], "3": DIGITS[3],
    "F": (31,16,16,30,16,16,16), "G": (14,17,16,23,17,17,14),
    "M": (17,27,21,21,17,17,17), "V": (17,17,17,17,17,10,4),
    "Y": (17,17,10,4,4,4,4),
    " ": (0,)*7, "A": (14,17,17,31,17,17,17), "C": (14,17,16,16,16,17,14),
    "E": (31,16,16,30,16,16,31), "H": (17,17,17,31,17,17,17),
    "I": (31,4,4,4,4,4,31), "L": (16,16,16,16,16,16,31),
    "N": (17,25,25,21,19,19,17), "O": (14,17,17,17,17,17,14),
    "P": (30,17,17,30,16,16,16), "R": (30,17,17,30,20,18,17),
    "S": (15,16,16,14,1,1,30), "T": (31,4,4,4,4,4,4),
    "W": (17,17,17,21,21,27,17),
}


@contextmanager
def verified_game(args):
    lock = json.loads((HERE / "game-lock.json").read_text())
    tools = [shutil.which(name) for name in ("cmake", os.environ.get("CC", "cc"), "ninja")]
    require(all(tools), "CMake, C compiler and Ninja required")
    require([run(tool, "--version").splitlines()[0] for tool in tools] == lock["tools"],
            "tool versions differ from the lock")
    with tempfile.TemporaryDirectory(prefix="glueyneo-game-") as tmp:
        root = Path(tmp)
        prefix = args.prefix.resolve() if args.prefix else root / "installed"
        if args.sdk:
            run(tools[0], "--install", args.sdk.resolve(), "--prefix", prefix)
        bundles = []
        for name in ("one", "two"):
            directory = root / name
            build(directory, prefix, tools[1], tools[0], tools[2])
            suffix = ".exe" if os.name == "nt" else ""
            path = directory / "game.gnmv"
            run(directory / ("game-builder" + suffix), path)
            bundles.append(path.read_bytes())
        bundle = bundles[0]
        record, _ = manifest(bundle)
        require(bundle == bundles[1] and record["sha256"] == lock["sha256"] and
                record["roles"] == lock["roles"], "game identity mismatch")
        player = root / "one" / ("play" + suffix)
        check_game(player, bundle, record)
        yield player, bundle, record


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--sdk", type=Path)
    source.add_argument("--prefix", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with verified_game(args) as (_, bundle, record):
        if args.output:
            args.output.mkdir()
            (args.output / "star-catch.gnmv").write_bytes(bundle)
            (args.output / "receipt.json").write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
