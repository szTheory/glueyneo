#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build and check the original firmware probe against an installed provider."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROLES = ("bios", "program", "fixed", "audio_program", "samples", "sprites",
         "audio_bios", "zoom")


def run(*args, expected=0):
    result = subprocess.run(args, capture_output=True, text=True, timeout=90)
    if result.returncode != expected:
        raise SystemExit(f"{args[0]} returned {result.returncode}: {result.stderr}\n{result.stdout}")
    return result.stdout


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(data):
    require(struct.unpack_from(">4sIII", data) == (b"GNMV", 3, 0x47454e4d, 8),
            "wrong bundle header")
    positions = {}
    roles = {}
    offset = 16
    for index, name in enumerate(ROLES, 1):
        role, size = struct.unpack_from(">IQ", data, offset)
        offset += 12
        require(role == index and 0 < size <= len(data) - offset, f"bad {name} descriptor")
        positions[name] = offset
        roles[name] = {"bytes": size, "sha256": digest(data[offset:offset + size])}
        offset += size
    require(offset == len(data), "trailing bundle data")
    return {"roles": roles, "bytes": offset, "sha256": digest(data)}, positions


def build(directory, prefix, compiler, cmake, ninja):
    source = directory / "source"
    source.mkdir(parents=True)
    for name in ("CMakeLists.txt", "build.c", "probe.c", "game.h", "game.c", "play.c"):
        shutil.copyfile(HERE / name, source / name)
    run(cmake, "-S", source, "-B", directory, "-G", "Ninja",
        f"-DCMAKE_C_COMPILER={compiler}", f"-DCMAKE_MAKE_PROGRAM={ninja}",
        f"-DCMAKE_PREFIX_PATH={prefix}")
    run(cmake, "--build", directory, "-j", "2")
    suffix = ".exe" if os.name == "nt" else ""
    builder = directory / ("build" + suffix)
    bundle = directory / "probe.gnmv"
    run(builder, bundle)
    return builder, directory / ("probe" + suffix), bundle


def verify(probe, trusted, candidate, root, lock):
    data = trusted.read_bytes()
    record, positions = manifest(data)
    require(data == candidate.read_bytes(), "clean builds differ")
    require(record["sha256"] == lock["sha256"] and record["roles"] == lock["roles"],
            "generated bundle or role identity differs from the trusted lock")
    output = run(probe, trusted, candidate)
    header, *frames = output.splitlines()
    profile, configuration, size, build_id = header.split()
    require(int(size) == len(data) and len(frames) == 6, "incomplete run")
    record.update(profile=profile, configuration=configuration, build_id=build_id,
                  frames=frames)
    colors = [frame.split()[-1] for frame in frames]
    peaks = [int(frame.split()[-2]) for frame in frames]
    require(colors == ["ffffff"] * 2 + ["ff0000"] * 2 + ["ffffff"] * 2,
            "cartridge landmark did not follow P1 A")
    require(peaks[:2] == [0, 0] and min(peaks[2:4]) > 0 and peaks[-1] == 0,
            "audio did not follow P1 A and return to silence")
    wrong = root / "wrong.gnmv"
    for name in ("bios", "audio_bios"):
        start = positions[name]
        end = start + record["roles"][name]["bytes"]
        altered = bytearray(data)
        altered[start + 1] ^= 1
        for variant in (data[:start - 12] + data[end:], altered,
                        data[:start] + bytes(end - start) + data[end:]):
            wrong.write_bytes(variant)
            run(probe, trusted, wrong, expected=2)
    wrong.write_bytes(data + b"\0")
    run(probe, trusted, wrong, expected=2)
    return record


def check_handoff(record):
    guide = (HERE.parent.parent / "docs/homebrew-probe.md").read_text()
    for value in (record["profile"], record["configuration"], record["sha256"],
                  str(record["bytes"]), "registration", "content-open", "P1 A",
                  "presented video", "mixed audio", "master ticks"):
        require(value in guide, f"handoff missing {value}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sdk", type=Path, required=True, help="built SDK directory")
    parser.add_argument("--handoff", action="store_true")
    parser.add_argument("--tool-lock", type=Path, default=HERE / "probe-lock.json",
                        help="trusted tool and bundle identities")
    parser.add_argument("--output", type=Path, help="new directory for probe and receipt")
    args = parser.parse_args()
    cmake = shutil.which("cmake")
    compiler = shutil.which(os.environ.get("CC", "cc"))
    ninja = shutil.which("ninja")
    if not all((cmake, compiler, ninja)):
        raise SystemExit("C compiler, CMake and Ninja required")
    tools = {tool: run(tool, "--version").splitlines()[0] for tool in (cmake, compiler, ninja)}
    lock = json.loads(args.tool_lock.read_text())
    require(lock["tools"] == list(tools.values()), "tool versions differ from the reference receipt")
    with tempfile.TemporaryDirectory(prefix="glueyneo-homebrew-") as tmp:
        root = Path(tmp)
        prefix = root / "installed"
        run(cmake, "--install", args.sdk.resolve(), "--prefix", prefix)
        builder, probe, trusted = build(root / "one", prefix, compiler, cmake, ninja)
        _, _, candidate = build(root / "two", prefix, compiler, cmake, ninja)
        require(tools == {tool: run(tool, "--version").splitlines()[0] for tool in tools},
                "tool version changed during rebuild")
        record = verify(probe, trusted, candidate, root, lock)
        bad = root / "bad-marker.gnmv"
        run(builder, bad, "--bad-marker")
        run(probe, trusted, bad, expected=2)
        # This deliberate control has its own trusted bytes. It must run without
        # reaching the cartridge's landmark, unlike the rejected input variants.
        control = run(probe, bad, bad).splitlines()[1:]
        require(len(control) == 6 and all(line.endswith(" 0 000000") for line in control),
                "wrong marker reached cartridge output")
        record["bad_marker"] = control
        if args.handoff:
            check_handoff(record)
        record["tools"] = list(tools.values())
        record["source"] = {name: digest((HERE / name).read_bytes())
                            for name in ("CMakeLists.txt", "build.c", "probe.c", "check.py")}
        if args.output:
            args.output.mkdir()
            shutil.copyfile(trusted, args.output / "probe.gnmv")
            (args.output / "receipt.json").write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
