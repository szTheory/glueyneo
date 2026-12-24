#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Verify an anonymous release download and run Star Catch outside the checkout."""
import argparse
import json
import platform
import shutil
import statistics
import select
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from urllib.request import urlopen

sys.dont_write_bytecode = True
from check import HERE, digest, require
from game_check import observe, stream_digest, verified_game, winning_inputs

VERSION = "0.6.2"
SOURCE = "ac6cbcefee23c87028658b8733ae969689a800d3"
ARCHIVE = "glueyneo-sdk-0.6.2-macos-arm64.tar.gz"
SHA256 = "0f51899e9fceff68fcdbecbb39bd485a6a92f0261256edc749e75fde5b458657"
URL = f"https://github.com/szTheory/glueyneo/releases/download/v{VERSION}/{ARCHIVE}"


def install(root, local):
    archive = root / ARCHIVE
    if local:
        shutil.copyfile(local, archive)
    else:
        with urlopen(URL, timeout=30) as response:
            archive.write_bytes(response.read(4 * 1024 * 1024))
    require(digest(archive.read_bytes()) == SHA256, "SDK archive identity mismatch")
    # Only the pinned bytes can reach extraction.
    with tarfile.open(archive, "r:gz") as package:
        package.extractall(root, filter="data")
    sdk = root / f"glueyneo-sdk-{VERSION}"
    relocated = sdk.rename(root / "relocated").resolve()
    manifest = json.loads((relocated / "artifact-manifest.json").read_text())
    require(manifest["version"] == VERSION and manifest["source_commit"] == SOURCE and
            manifest["platform"] == "Darwin" and manifest["architecture"] == "arm64",
            "wrong SDK identity")
    paths = set()
    for item in manifest["assets"]:
        path = relocated / item["path"]
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(relocated),
                "unsafe asset")
        data = path.read_bytes()
        require(len(data) == item["size"] and digest(data) == item["sha256"], "asset mismatch")
        paths.add(item["path"])
    actual = {str(p.relative_to(relocated)) for p in relocated.rglob("*") if p.is_file()}
    require(actual == paths | {"artifact-manifest.json"} and len(paths) == len(manifest["assets"]),
            "asset inventory mismatch")
    return relocated / "shared", len(paths)


def sample(player, bundle, expected):
    identity, frames = observe(player, bundle, winning_inputs())
    require(identity == SOURCE[:12] and frames[-1][2] == expected["ticks"] and
            stream_digest(frames, 0) == expected["video_sha256"] and
            stream_digest(frames, 4) == expected["pcm_sha256"], "repeated gameplay differed")
    cpu = [f[3] for f in frames]
    elapsed = [f[5] for f in frames]
    nominal = 264 / 15625
    require(sum(elapsed) > 0, "invalid clock")
    return {"frames": len(frames), "ticks": frames[-1][2], "cpu_seconds": sum(cpu),
            "elapsed_seconds": sum(elapsed), "guest_to_elapsed": frames[-1][2] / 12000000 / sum(elapsed),
            "median_ms": statistics.median(elapsed) * 1000,
            "p95_ms": sorted(elapsed)[int(len(elapsed) * .95)] * 1000,
            "max_ms": max(elapsed) * 1000, "over_nominal_budget": sum(t > nominal for t in elapsed)}


def measurements(player, bundle, expected):
    baseline = [sample(player, bundle, expected) for _ in range(2)]
    # One bounded worker with a 50% duty cycle. A deadline limits its lifetime even if
    # the parent is interrupted. Stop it as soon as the two calls finish.
    worker = subprocess.Popen([sys.executable, "-c",
        "import time; end=time.monotonic()+15; count=0\n"
        "while time.monotonic()<end:\n"
        "    until=time.monotonic()+0.005\n"
        "    while time.monotonic()<until: pass\n"
        "    count+=1; print(count,flush=True)\n"
        "    time.sleep(0.005)"], stdout=subprocess.PIPE)
    try:
        require(select.select([worker.stdout], [], [], 3)[0] and worker.stdout.readline() == b"1\n",
                "worker failed to start")
        loaded = [sample(player, bundle, expected) for _ in range(2)]
        require(worker.poll() is None, "background workload ended early")
    finally:
        worker.terminate()
        worker.wait(timeout=5)
    cycles = 1 + len(worker.stdout.read().splitlines())
    worker.stdout.close()
    require(cycles > 1, "background workload did not advance")
    return {"baseline": baseline, "one_extra_worker": loaded, "frame_budget_ms": 264000 / 15625,
            "worker_cycles": cycles,
            "scope": "unpaced provider advance only, no player or device observations"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, help="optional cached SDK with the same digest")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--measure", action="store_true")
    args = parser.parse_args()
    require(platform.system() == "Darwin" and platform.machine() == "arm64", "macOS arm64 required")
    with tempfile.TemporaryDirectory(prefix="glueyneo-public-") as tmp:
        root = Path(tmp)
        prefix, count = install(root, args.archive)
        with verified_game(argparse.Namespace(prefix=prefix, sdk=None)) as (player, bundle, record):
            require(record["build_id"] == SOURCE[:12], "wrong provider build")
            if args.measure:
                record["measurements"] = measurements(player, bundle, record["scenarios"]["win"])
        record["sdk"] = {"version": VERSION, "revision": SOURCE, "sha256": SHA256, "assets": count}
        record["host"] = {"architecture": platform.machine(), "os": platform.mac_ver()[0]}
        record["consumer_sources"] = {p.name: digest(p.read_bytes()) for p in sorted(HERE.iterdir())
                                      if p.is_file()}
        if args.output:
            args.output.mkdir()
            (args.output / "star-catch.gnmv").write_bytes(bundle)
            (args.output / "receipt.json").write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
