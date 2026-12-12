#!/usr/bin/env python3
"""Download, verify, install and exercise an exact delivered player artifact.

This tool is the DEL-08 delivered-byte route. It never loads a build-tree core:
it anonymously downloads the published release assets, verifies SHA256SUMS,
extracts the player bundle, verifies the bundle contract, installs the exact
core/info pair into an owner-only isolated catalog, and launches the pinned
RetroArch frontend against the public fixtures.

The receipt is public-safe: it records hashes and relative identities only,
never absolute paths, private media or captured bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests/consumers"))
sys.path.insert(0, str(ROOT / "tests/libretro"))

import check_package  # noqa: E402
import private_paths  # noqa: E402
import release_manifest  # noqa: E402
import retroarch_smoke as smoke  # noqa: E402


PINNED_FRONTEND_SHA256 = (
    "ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65"
)
PINNED_FRONTEND_VERSION = "1.22.2"
MAX_DOWNLOAD_BYTES = 512 * 1024 * 1024
MAX_SOUND_FRAMES = 8192
MIN_SOUND_FRAMES = 1
GN_MVS_AUDIO_CAPACITY_FRAMES = 812
PLATFORM_SUFFIX = {"macos-arm64": ".dylib"}
GNMV_SOUND_FIXTURE_SHA256 = (
    "79c375c69fb18693be07ab1ccfd2eecb84ad045d759db21d438f4327751c7ea4"
)
GNFX_FIXTURE_SHA256 = (
    "59ed3645b156db15e20599ab71f40d416f870472078e8f6751d2174afe7a5cf0"
)
GNFX_FIXTURE_BYTES = 602


class DeliveredError(RuntimeError):
    """A delivered-player check failed at a named stage."""

    def __init__(self, stage: str, message: str) -> None:
        super().__init__(message)
        self.stage = stage


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _require_regular(path: Path, label: str, *, maximum: int | None = None) -> Path:
    try:
        info = Path(path).lstat()
    except OSError as error:
        raise DeliveredError("input", f"{label} is missing") from error
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise DeliveredError("input", f"{label} is not a regular file")
    if maximum is not None and info.st_size > maximum:
        raise DeliveredError("input", f"{label} exceeds its bounded size")
    return Path(path)


def expected_asset_names(version: str, platform_name: str) -> tuple[str, ...]:
    return (
        f"glueyneo-source-{version}.tar.gz",
        f"glueyneo-sdk-{version}-{platform_name}.tar.gz",
        f"glueyneo-player-{version}-{platform_name}.tar.gz",
        f"glueyneo-player-{version}-{platform_name}.tar.gz.sha256",
        "glueyneo_libretro.dylib" if platform_name.startswith("macos") else
        ("glueyneo_libretro.so" if platform_name.startswith("linux") else "glueyneo_libretro.dll"),
        "glueyneo_libretro.info",
        "INSTALL.md",
        "SHA256SUMS",
    )


def parse_sha256sums(path: Path) -> dict[str, str]:
    """Parse one bounded, duplicate-free ``<sha256>  <name>`` list."""
    text = _require_regular(path, "SHA256SUMS", maximum=1024 * 1024).read_text(
        encoding="ascii")
    rows: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  ([^/\\\x00]+)", line)
        if match is None:
            raise DeliveredError("digest", "SHA256SUMS contains a malformed line")
        digest, name = match.groups()
        if name in rows:
            raise DeliveredError("digest", "SHA256SUMS contains a duplicate asset")
        rows[name] = digest
    if not rows:
        raise DeliveredError("digest", "SHA256SUMS is empty")
    return rows


def verify_sha256sums(download_dir: Path, *, version: str,
                      platform_name: str) -> dict[str, object]:
    """Verify every published digest and require the exact delivered asset set."""
    download_dir = Path(download_dir)
    rows = parse_sha256sums(download_dir / "SHA256SUMS")
    required = {
        f"glueyneo-source-{version}.tar.gz",
        f"glueyneo-sdk-{version}-{platform_name}.tar.gz",
        f"glueyneo-player-{version}-{platform_name}.tar.gz",
        "glueyneo_libretro.dylib" if platform_name.startswith("macos") else
        ("glueyneo_libretro.so" if platform_name.startswith("linux") else "glueyneo_libretro.dll"),
        "glueyneo_libretro.info",
        "INSTALL.md",
    }
    if set(rows) != required:
        raise DeliveredError(
            "digest", "SHA256SUMS does not cover exactly the delivered assets")
    for name, digest in rows.items():
        path = download_dir / name
        _require_regular(path, name, maximum=MAX_DOWNLOAD_BYTES)
        observed = sha256_file(path)
        if observed != digest:
            raise DeliveredError("digest", f"SHA256SUMS mismatch for {name}")
    return {"outcome": "pass", "assets": rows,
            "sha256sums_sha256": sha256_file(download_dir / "SHA256SUMS")}


def _download_one(url: str, destination: Path, *, maximum: int) -> None:
    """Stream one anonymous HTTPS asset into a fresh owner-only file.

    The file is opened by this process with ``O_EXCL|O_NOFOLLOW`` and the bytes
    are piped through it, so a symlink swapped into the destination path cannot
    redirect the write. ``--max-filesize`` aborts the transfer once the byte
    cap is exceeded; the size check after the transfer is a second guard.
    """
    temporary = destination.with_name(destination.name + ".part")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(temporary, flags, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            result = subprocess.run(
                ["curl", "-fsSL", "--retry", "3", "--connect-timeout", "20",
                 "--max-time", "600", "--max-filesize", str(maximum),
                 "--proto", "=https", "--proto-redir", "=https", url],
                stdout=stream, stderr=subprocess.PIPE, check=False, timeout=660,
            )
        if result.returncode:
            raise DeliveredError(
                "download",
                f"anonymous download failed for {destination.name}: "
                f"{result.stderr.decode(errors='replace')[-400:]}")
        if temporary.stat().st_size > maximum:
            raise DeliveredError(
                "download", f"anonymous download exceeded its byte bound for {destination.name}")
        os.replace(temporary, destination)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def download_release(release_tag: str, download_dir: Path, *,
                     version: str, platform_name: str) -> None:
    """Anonymous download; never use an authenticated ``gh`` path."""
    download_dir = _owner_only_directory(download_dir, stage="download")
    base = (f"https://github.com/szTheory/glueyneo/releases/download/"
            f"{urllib.parse.quote(release_tag, safe='')}")
    names = expected_asset_names(version, platform_name)
    for name in names:
        destination = download_dir / name
        if destination.exists() or destination.is_symlink():
            raise DeliveredError("download", "download destination is not fresh")
        url = f"{base}/{urllib.parse.quote(name, safe='')}"
        _download_one(url, destination, maximum=MAX_DOWNLOAD_BYTES)


def extract_player_bundle(download_dir: Path, destination: Path, *,
                          version: str, platform_name: str) -> tuple[Path, str]:
    archive = download_dir / f"glueyneo-player-{version}-{platform_name}.tar.gz"
    _require_regular(archive, "player archive", maximum=MAX_DOWNLOAD_BYTES)
    try:
        release_manifest.safe_extract(archive, destination)
    except (OSError, release_manifest.ReleaseError) as error:
        raise DeliveredError("archive", f"player archive extraction failed: {error}") from error
    bundle = destination / f"glueyneo-player-{version}"
    if not bundle.is_dir() or bundle.is_symlink():
        raise DeliveredError("archive", "player bundle root is missing after extraction")
    sidecar = archive.with_suffix(archive.suffix + ".sha256")
    if sidecar.is_file() and not sidecar.is_symlink():
        expected = f"{sha256_file(archive)}  {archive.name}\n"
        if sidecar.read_text(encoding="ascii") != expected:
            raise DeliveredError("archive", "player archive sidecar differs from its bytes")
    return bundle, sha256_file(archive)


def verify_delivered_bundle(bundle_root: Path, *, platform_name: str,
                            version: str, source_archive_sha256: str) -> dict[str, object]:
    """Call the existing consumer contract; this is supporting, not startup, proof."""
    manifest_path = bundle_root / "artifact-manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DeliveredError("bundle", "player artifact manifest is unreadable") from error
    source_commit = manifest.get("source_commit") if isinstance(manifest, dict) else None
    if not isinstance(source_commit, str):
        raise DeliveredError("bundle", "player artifact manifest has no source commit")
    try:
        result = check_package.verify_player_bundle(
            bundle_root, platform_name=platform_name,
            source_commit=source_commit, version=version,
            source_archive_sha256=source_archive_sha256,
        )
    except check_package.CheckError as error:
        raise DeliveredError("bundle", f"player bundle verification failed: {error}") from error
    return {"outcome": result["outcome"], "source_commit": source_commit,
            "core_sha256": result["core_sha256"],
            "artifact_manifest_sha256": sha256_file(manifest_path)}


def _owner_only_directory(path: Path, *, stage: str = "catalog") -> Path:
    path = Path(path)
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = path.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_mode & 0o077
            or path.absolute() != path.resolve(strict=True)):
        raise DeliveredError(stage, f"{stage} directory is not owner-only and direct")
    return path


def install_catalog(bundle_root: Path, work: Path, *, platform_name: str) -> dict[str, object]:
    """Install the exact delivered core/info into an isolated owner-only catalog."""
    suffix = PLATFORM_SUFFIX.get(platform_name)
    if suffix is None:
        raise DeliveredError("platform", f"unsupported delivered platform: {platform_name}")
    source_core = bundle_root / f"core/glueyneo_libretro{suffix}"
    source_info = bundle_root / "info/glueyneo_libretro.info"
    _require_regular(source_core, "player core", maximum=128 * 1024 * 1024)
    _require_regular(source_info, "player info", maximum=16 * 1024)
    core_dir = _owner_only_directory(work / "cores")
    info_dir = _owner_only_directory(work / "info")
    _owner_only_directory(work / "system")
    core = core_dir / f"glueyneo_libretro{suffix}"
    info = info_dir / "glueyneo_libretro.info"
    for source, destination in ((source_core, core), (source_info, info)):
        data = source.read_bytes()
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(destination, flags, 0o600)
        try:
            os.write(descriptor, data)
        finally:
            os.close(descriptor)
        if destination.read_bytes() != data:
            raise DeliveredError("catalog", "installed catalog bytes differ from the delivered bundle")
    if (set(core_dir.iterdir()) != {core} or set(info_dir.iterdir()) != {info}):
        raise DeliveredError("catalog", "installed catalog contains an unrelated entry")
    return {"core_path": core, "info_path": info,
            "core_sha256": sha256_file(core), "info_sha256": sha256_file(info),
            "core_relative": f"cores/{core.name}", "info_relative": "info/glueyneo_libretro.info"}


def verify_installed_catalog(catalog: dict[str, object], *,
                             expected_core_sha256: str,
                             expected_info_sha256: str) -> None:
    """Reject a catalog whose installed bytes differ from the verified delivered bundle."""
    core = Path(catalog["core_path"])
    info = Path(catalog["info_path"])
    _require_regular(core, "installed core", maximum=128 * 1024 * 1024)
    _require_regular(info, "installed info", maximum=16 * 1024)
    if (sha256_file(core) != expected_core_sha256
            or sha256_file(info) != expected_info_sha256):
        raise DeliveredError("catalog", "installed catalog bytes differ from the delivered bundle")


def validate_sound_capture(recording: dict[str, object], *, max_frames: int) -> None:
    """Reject an empty, silent, wrong-format or out-of-bound callback recording."""
    if not isinstance(recording, dict):
        raise DeliveredError("audio", "recording receipt is not an object")
    if recording.get("sample_rate_hz") != 48000 or recording.get("channels") != 2:
        raise DeliveredError("audio", "recorded PCM is not 48 kHz stereo")
    sample_frames = recording.get("sample_frames")
    nonzero = recording.get("nonzero_samples")
    if type(sample_frames) is not int or sample_frames <= 0:
        raise DeliveredError("audio", "recorded PCM is empty")
    if type(nonzero) is not int or nonzero <= 0:
        raise DeliveredError("audio", "recorded PCM is silent")
    if sample_frames > max_frames * GN_MVS_AUDIO_CAPACITY_FRAMES:
        raise DeliveredError("audio", "recorded PCM exceeds the bounded run")


def validate_audio_driver_retries(retries: object) -> None:
    """The bounded probe permits at most one audio-driver retry."""
    if type(retries) is not int or not 0 <= retries <= 1:
        raise DeliveredError("audio", "audio-driver retry count exceeds its bound")


def validate_exit(exit_code: object) -> None:
    """A delivered route must reach its bounded end with a successful exit."""
    if type(exit_code) is not int or exit_code != 0:
        raise DeliveredError("unload", "frontend did not exit successfully")


def require_clean_frontend(pids: set[int]) -> None:
    """Reject a run that leaves any owned frontend process behind."""
    if pids:
        raise DeliveredError("cleanup", "an owned RetroArch process remained after exit")


def write_delivered_config(work: Path, screenshots: Path, *, null_audio: bool,
                           record: bool = False, audio_driver_mode: str = "null") -> Path:
    """Write the isolated frontend config through the qualified harness writer."""
    if audio_driver_mode not in ("null", "default"):
        raise DeliveredError("configuration", "invalid audio driver mode")
    config = smoke.write_frontend_config(
        work, screenshots, system_directory=work / "system",
        null_audio=null_audio and audio_driver_mode == "null")
    with config.open("a", encoding="utf-8") as stream:
        stream.write(f'libretro_directory = "{work / "cores"}"\n')
        stream.write(f'libretro_info_path = "{work / "info"}"\n')
        stream.write('config_save_on_exit = "false"\n')
        if record:
            stream.write('record_driver = "wav"\n')
            stream.write(f'recording_output_directory = "{screenshots / "recordings"}"\n')
            stream.write(f'recording_config_directory = "{work}"\n')
            stream.write('audio_enable = "true"\n')
            stream.write('audio_mute_enable = "false"\n')
            (screenshots / "recordings").mkdir(mode=0o700, exist_ok=True)
    config.chmod(0o600)
    text = config.read_text(encoding="utf-8")
    if not smoke.validate_active_config_destinations(
            text, work, screenshots, system_directory=work / "system",
            private_core_catalog=True):
        raise DeliveredError("configuration", "isolated delivered configuration failed its contract")
    return config


def frontend_identity(retroarch_app: Path) -> dict[str, object]:
    import plistlib
    bundle = Path(retroarch_app).resolve()
    plist_path = bundle / "Contents" / "Info.plist"
    if not bundle.is_dir() or not plist_path.is_file():
        raise DeliveredError("frontend", "RetroArch bundle or Info.plist is missing")
    with plist_path.open("rb") as stream:
        info = plistlib.load(stream)
    executable_name = str(info.get("CFBundleExecutable", ""))
    executable = bundle / "Contents" / "MacOS" / executable_name
    _require_regular(executable, "RetroArch executable")
    digest = sha256_file(executable)
    version = str(info.get("CFBundleShortVersionString", ""))
    bundle_id = str(info.get("CFBundleIdentifier", ""))
    if (digest != PINNED_FRONTEND_SHA256 or version != PINNED_FRONTEND_VERSION
            or bundle_id != smoke.EXPECTED_BUNDLE_IDENTIFIER):
        raise DeliveredError("frontend", "RetroArch build does not match the pinned frontend")
    return {"executable": executable, "bundle_id": bundle_id,
            "version": version, "executable_sha256": digest}


def _validate_fixture(path: Path, *, kind: str) -> dict[str, str]:
    path = _require_regular(path, f"{kind} fixture")
    digest = sha256_file(path)
    if kind == "gnfx":
        if path.stat().st_size != GNFX_FIXTURE_BYTES or digest != GNFX_FIXTURE_SHA256:
            raise DeliveredError("fixture", "public GNFX fixture identity differs")
    else:
        if digest != GNMV_SOUND_FIXTURE_SHA256:
            raise DeliveredError("fixture", "public sound GNMV fixture identity differs")
    return {"kind": kind, "sha256": digest, "bytes": str(path.stat().st_size)}


def _launch(executable: Path, config: Path, core_argument: str, content: Path,
            process_log: Path, *, extra: list[str] | None = None):
    command = [str(executable), "--verbose", "--config", str(config),
               "-L", core_argument, str(content)]
    if extra:
        command.extend(extra)
    output = process_log.open("wb")
    try:
        process = subprocess.Popen(
            command, stdout=output, stderr=subprocess.STDOUT,
            start_new_session=True)
    finally:
        output.close()
    return process


def _terminate_and_reap(process, timeout: float) -> int:
    try:
        smoke.kill_launched_group(process)
    except (OSError, ProcessLookupError):
        pass
    code = process.poll()
    if code is None:
        try:
            process.wait(timeout=max(0.0, timeout))
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=2.0)
    return process.returncode if process.returncode is not None else -1


def _run_gnfx_scenario(work: Path, *, identity: dict[str, object],
                       bundle_root: Path, fixture: Path, catalog_mode: str,
                       mask: int, frames: int, timeout: float) -> dict[str, object]:
    """One bounded process-local replay run with an end-of-run screenshot."""
    work.mkdir(mode=0o700, parents=True)
    catalog = install_catalog(bundle_root, work, platform_name="macos-arm64")
    verify_installed_catalog(
        catalog,
        expected_core_sha256=sha256_file(bundle_root / "core/glueyneo_libretro.dylib"),
        expected_info_sha256=sha256_file(bundle_root / "info/glueyneo_libretro.info"))
    core_argument = ("glueyneo_libretro" if catalog_mode == "short-name"
                     else str(catalog["core_path"]))
    screenshots = work / "screenshots"
    screenshots.mkdir(mode=0o700)
    config = write_delivered_config(work, screenshots, null_audio=True)
    replay = work / "replay.bsv"
    smoke.write_private_bsv_replay(replay, [0] + [mask] * frames)
    screenshot = screenshots / "end-of-run.png"
    process_log = work / "process-output.log"
    process = None
    try:
        smoke.refuse_stacked_launch()
        process = _launch(
            identity["executable"], config, core_argument, fixture, process_log,
            extra=["--play-replay", str(replay), f"--max-frames={frames}",
                   "--max-frames-ss", f"--max-frames-ss-path={screenshot}"])
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if process.poll() is not None:
                break
            time.sleep(0.05)
        if process.poll() is None:
            raise DeliveredError("unload", "bounded GNFX run did not exit")
        exit_code = process.returncode
        _terminate_and_reap(process, 2.0)
        validate_exit(exit_code)
        require_clean_frontend(smoke.running_retroarch_pids())
        _require_regular(screenshot, "GNFX end screenshot", maximum=32 * 1024 * 1024)
        width, height, _, _ = smoke.decode_png(screenshot)
        if (width, height) != (320, 224):
            raise DeliveredError("video", "GNFX screenshot geometry is not 320x224")
        return {
            "marker": list(smoke.find_marker(smoke.decode_png(screenshot))),
            "screenshot_sha256": sha256_file(screenshot),
            "configuration_sha256": smoke.effective_frontend_configuration_sha256(config, work),
            "core_sha256": catalog["core_sha256"],
            "info_sha256": catalog["info_sha256"],
        }
    except (DeliveredError, smoke.SmokeBlocked) as error:
        diagnostic = {
            "stage": getattr(error, "stage", "gnfx"),
            "reason": str(error)[:400],
            "process_exited": bool(process is not None and smoke.frontend_exited(process)),
            "process_log_sha256": sha256_file(process_log) if process_log.is_file() else None,
        }
        raise DeliveredError(diagnostic["stage"], json.dumps(diagnostic, sort_keys=True)) from error
    finally:
        if process is not None:
            _terminate_and_reap(process, 2.0)


def _attempt_gnfx(work: Path, *, identity: dict[str, object], bundle_root: Path,
                  fixture: Path, catalog_mode: str, timeout: float) -> dict[str, object]:
    neutral = _run_gnfx_scenario(
        work / "neutral", identity=identity, bundle_root=bundle_root,
        fixture=fixture, catalog_mode=catalog_mode, mask=0, frames=120,
        timeout=timeout)
    left = _run_gnfx_scenario(
        work / "left", identity=identity, bundle_root=bundle_root,
        fixture=fixture, catalog_mode=catalog_mode, mask=0x10, frames=120,
        timeout=timeout)
    right = _run_gnfx_scenario(
        work / "right", identity=identity, bundle_root=bundle_root,
        fixture=fixture, catalog_mode=catalog_mode, mask=0x20, frames=120,
        timeout=timeout)
    before = neutral["marker"]
    wrong = left["marker"]
    after = right["marker"]
    if wrong != before:
        raise DeliveredError("input", "Left Arrow wrong-input control moved the guest marker")
    if (after[1] != before[1] or after[2] != before[2] or after[0] <= before[0]):
        raise DeliveredError("input", "Right Arrow did not move the guest marker right")
    return {
        "outcome": "pass", "stage": "gnfx",
        "exit_code": 0,
        "marker_before": before,
        "marker_after_right": after,
        "startup_screenshot_sha256": neutral["screenshot_sha256"],
        "post_input_screenshot_sha256": right["screenshot_sha256"],
        "wrong_input_screenshot_sha256": left["screenshot_sha256"],
        "configuration_sha256": neutral["configuration_sha256"],
        "core_sha256": neutral["core_sha256"],
        "info_sha256": neutral["info_sha256"],
    }


def run_gnfx_route(work: Path, *, identity: dict[str, object],
                   bundle_root: Path, fixture: Path, timeout: float) -> dict[str, object]:
    """Prefer the installed short-name catalog; fall back to the full installed path."""
    attempts: list[dict[str, object]] = []
    try:
        result = _attempt_gnfx(work / "short-name", identity=identity, bundle_root=bundle_root,
                               fixture=fixture, catalog_mode="short-name",
                               timeout=timeout)
        result["catalog_mode"] = "short-name"
        result["catalog_attempts"] = attempts
        return result
    except DeliveredError as error:
        attempts.append({"catalog_mode": "short-name", "outcome": "fail",
                         "stage": error.stage, "reason": str(error)[:400]})
    result = _attempt_gnfx(work / "full-path", identity=identity, bundle_root=bundle_root,
                           fixture=fixture, catalog_mode="full-path",
                           timeout=timeout)
    result["catalog_mode"] = "full-path"
    result["catalog_attempts"] = attempts
    return result


def _prepare_sound_fixture(path: Path) -> Path:
    if path.is_file() and not path.is_symlink():
        return path
    generator = ROOT / "build/owned-debug-isolated/public_sound_test"
    _require_regular(generator, "public sound fixture generator")
    path.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [str(generator), "--write-fixture", str(path)],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        check=False, timeout=120,
    )
    if result.returncode:
        raise DeliveredError(
            "fixture", f"public sound fixture generation failed: {result.stdout.decode(errors='replace')[-400:]}")
    return path


def _sound_attempt(work: Path, *, identity: dict[str, object], bundle_root: Path,
                   fixture: Path, max_frames: int, audio_driver_mode: str,
                   timeout: float) -> dict[str, object]:
    work.mkdir(mode=0o700, parents=True)
    catalog = install_catalog(bundle_root, work, platform_name="macos-arm64")
    verify_installed_catalog(
        catalog,
        expected_core_sha256=sha256_file(bundle_root / "core/glueyneo_libretro.dylib"),
        expected_info_sha256=sha256_file(bundle_root / "info/glueyneo_libretro.info"))
    screenshots = work / "captures"
    screenshots.mkdir(mode=0o700)
    config = write_delivered_config(
        work, screenshots, null_audio=audio_driver_mode == "null",
        record=True, audio_driver_mode=audio_driver_mode)
    wav = screenshots / "frontend-audio-callback.wav"
    end_png = screenshots / "end-of-run.png"
    process_log = work / "process-output.log"
    process = None
    started_ns = time.time_ns()
    try:
        smoke.refuse_stacked_launch()
        process = _launch(
            identity["executable"], config, str(catalog["core_path"]), fixture,
            process_log, extra=[f"--max-frames={max_frames}", "--max-frames-ss",
                                f"--max-frames-ss-path={end_png}",
                                "--record", str(wav)])
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if process.poll() is not None:
                break
            time.sleep(0.05)
        finished_ns = time.time_ns()
        if process.poll() is None:
            raise DeliveredError("unload", "bounded sound run did not exit")
        exit_code = process.returncode
        _terminate_and_reap(process, 2.0)
        validate_exit(exit_code)
        require_clean_frontend(smoke.running_retroarch_pids())
        recording = smoke.select_frontend_audio_recording(
            screenshots, started_ns=started_ns, finished_ns=finished_ns)
        pcm = smoke.extract_frontend_audio_pcm(
            screenshots / recording["recording_relative_path"],
            owned_directory=screenshots, started_ns=started_ns,
            finished_ns=finished_ns, expected_capture=recording)
        validate_sound_capture(recording, max_frames=max_frames)
        sample_frames = int(recording["sample_frames"])
        _require_regular(end_png, "end screenshot", maximum=32 * 1024 * 1024)
        width, height, _, _ = smoke.decode_png(end_png)
        if (width, height) != (320, 224):
            raise DeliveredError("video", "end screenshot geometry is not 320x224")
        return {
            "outcome": "pass", "stage": "sound", "exit_code": exit_code,
            "catalog_mode": "full-path",
            "audio_driver_mode": audio_driver_mode,
            "sample_rate": recording["sample_rate_hz"],
            "channels": recording["channels"],
            "sample_frames": sample_frames,
            "pcm_sha256": hashlib.sha256(pcm).hexdigest(),
            "wav_sha256": recording["recording_sha256"],
            "wav_bytes": recording["capture_bytes"],
            "nonzero_samples": recording["nonzero_samples"],
            "peak_sample": recording["peak_sample"],
            "end_screenshot_sha256": sha256_file(end_png),
            "configuration_sha256": smoke.effective_frontend_configuration_sha256(config, work),
            "core_sha256": catalog["core_sha256"], "info_sha256": catalog["info_sha256"],
        }
    except (DeliveredError, smoke.SmokeBlocked) as error:
        diagnostic = {
            "stage": getattr(error, "stage", "sound"),
            "reason": str(error)[:400],
            "process_exited": bool(process is not None and smoke.frontend_exited(process)),
            "wav_present": wav.is_file(),
            "process_log_sha256": sha256_file(process_log) if process_log.is_file() else None,
        }
        raise DeliveredError(diagnostic["stage"], json.dumps(diagnostic, sort_keys=True)) from error
    finally:
        if process is not None:
            _terminate_and_reap(process, 2.0)


def run_sound_route(work: Path, *, identity: dict[str, object],
                    bundle_root: Path, fixture: Path, max_frames: int,
                    timeout: float) -> dict[str, object]:
    """Bounded audio-driver probe: null first, default only if no nonzero PCM."""
    attempts: list[dict[str, object]] = []
    for mode in ("null", "default"):
        try:
            result = _sound_attempt(work / mode, identity=identity, bundle_root=bundle_root,
                                    fixture=fixture, max_frames=max_frames,
                                    audio_driver_mode=mode, timeout=timeout)
            result["audio_driver_retries"] = len(attempts)
            result["bounded_run_frames"] = max_frames
            validate_audio_driver_retries(result["audio_driver_retries"])
            result["audio_driver_attempts"] = attempts
            return result
        except DeliveredError as error:
            attempts.append({"audio_driver_mode": mode, "outcome": "fail",
                             "stage": error.stage, "reason": str(error)[:400]})
            if mode == "default":
                raise
    raise DeliveredError("audio", "no audio driver produced nonzero PCM")


def _receipt(release: dict[str, object], *, route: dict[str, object],
             identity: dict[str, object], catalog: dict[str, object],
             fixture: dict[str, str], platform_name: str,
             unverified: list[str]) -> dict[str, object]:
    receipt = {
        "schema_version": 1,
        "outcome": "pass",
        "platform": platform_name,
        "release_tag": release["release_tag"],
        "release_commit": release["release_commit"],
        "assets": release["assets"],
        "source_archive_sha256": release["source_archive_sha256"],
        "artifact_manifest_sha256": release["artifact_manifest_sha256"],
        "player_archive_sha256": release["player_archive_sha256"],
        "core_sha256": catalog["core_sha256"],
        "info_sha256": catalog["info_sha256"],
        "frontend": {
            "version": identity["version"],
            "bundle_id": identity["bundle_id"],
            "executable_sha256": identity["executable_sha256"],
        },
        "fixtures": fixture,
        "route": route,
        "unverified": unverified,
    }
    for key in ("catalog_mode", "audio_driver_mode", "audio_driver_retries",
                "bounded_run_frames", "sample_rate", "channels", "sample_frames",
                "exit_code", "wav_sha256", "pcm_sha256", "end_screenshot_sha256"):
        if key in route:
            receipt[key] = route[key]
    return receipt


def _write_receipt(path: Path, receipt: dict[str, object]) -> None:
    try:
        private_paths.scan_public_value(receipt, (ROOT,))
    except private_paths.PrivatePathError as error:
        raise DeliveredError("receipt", "receipt contains a private path") from error
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n",
                         encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, path)


def _load_delivered(download_dir: Path, work: Path, *, release_tag: str,
                    version: str, platform_name: str) -> tuple[dict[str, object], Path]:
    if download_dir is None:
        download_dir = work / "download"
        download_release(release_tag, download_dir, version=version,
                         platform_name=platform_name)
    digest = verify_sha256sums(download_dir, version=version, platform_name=platform_name)
    bundle, player_sha256 = extract_player_bundle(
        download_dir, work / "extracted", version=version, platform_name=platform_name)
    verified = verify_delivered_bundle(
        bundle, platform_name=platform_name, version=version,
        source_archive_sha256=digest["assets"][f"glueyneo-source-{version}.tar.gz"])
    return {
        "release_tag": release_tag,
        "release_commit": verified["source_commit"],
        "assets": [{"name": name, "sha256": value}
                   for name, value in sorted(digest["assets"].items())],
        "source_archive_sha256": digest["assets"][f"glueyneo-source-{version}.tar.gz"],
        "artifact_manifest_sha256": verified["artifact_manifest_sha256"],
        "player_archive_sha256": player_sha256,
    }, bundle


def _expected_platform_members(platform_name: str) -> set[str]:
    if platform_name != "linux-x86_64":
        raise DeliveredError("platform", f"unsupported identity platform: {platform_name}")
    return ({"core/glueyneo_libretro.so", "info/glueyneo_libretro.info",
             "docs/first-play.md", "LICENSE"}
            | set(release_manifest.PLAYER_NOTICE_PATHS))


def verify_platform_members(bundle_root: Path, *, version: str,
                            platform_name: str) -> dict[str, object]:
    """Validate a non-macOS player manifest and every member digest without loading it."""
    manifest_path = bundle_root / "artifact-manifest.json"
    _require_regular(manifest_path, "artifact manifest", maximum=1024 * 1024)
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DeliveredError("manifest", "player artifact manifest is unreadable") from error
    source = manifest.get("source_archive") if isinstance(manifest, dict) else None
    if (not isinstance(manifest, dict) or manifest.get("schema_version") != 1
            or manifest.get("kind") != "player" or manifest.get("version") != version
            or manifest.get("platform") != "linux"
            or manifest.get("architecture") != "x86_64"
            or manifest.get("configuration") != "Release"
            or not isinstance(manifest.get("source_commit"), str)
            or re.fullmatch(r"[0-9a-f]{40}", manifest["source_commit"]) is None):
        raise DeliveredError("manifest", "player artifact manifest has a wrong platform or version identity")
    if (not isinstance(source, dict) or set(source) != {"name", "sha256"}
            or source.get("name") != f"glueyneo-source-{version}.tar.gz"
            or re.fullmatch(r"[0-9a-f]{64}", str(source.get("sha256", ""))) is None):
        raise DeliveredError("manifest", "player artifact manifest has a wrong source archive identity")
    assets = manifest.get("assets")
    expected = _expected_platform_members(platform_name)
    if not isinstance(assets, list) or not assets:
        raise DeliveredError("manifest", "player artifact manifest has no members")
    records: dict[str, dict[str, object]] = {}
    for item in assets:
        if (not isinstance(item, dict) or set(item) != {"path", "size", "sha256"}
                or not isinstance(item.get("path"), str)
                or Path(item["path"]).is_absolute() or ".." in Path(item["path"]).parts
                or "\\" in item["path"]
                or type(item.get("size")) is not int
                or not 0 <= item["size"] <= MAX_DOWNLOAD_BYTES
                or re.fullmatch(r"[0-9a-f]{64}", str(item.get("sha256", ""))) is None):
            raise DeliveredError("manifest", "player artifact manifest has a malformed member")
        if item["path"] in records:
            raise DeliveredError("manifest", "player artifact manifest has a duplicate member")
        candidate = bundle_root / item["path"]
        _require_regular(candidate, item["path"], maximum=MAX_DOWNLOAD_BYTES)
        if candidate.stat().st_size != item["size"] or sha256_file(candidate) != item["sha256"]:
            raise DeliveredError("manifest", f"player member digest differs for {item['path']}")
        records[item["path"]] = item
    if set(records) != expected:
        raise DeliveredError("manifest", "player artifact manifest does not cover exactly the delivered members")
    return {
        "source_commit": manifest["source_commit"],
        "source_archive": source,
        "members": [{"path": path, "size": records[path]["size"],
                     "sha256": records[path]["sha256"]}
                    for path in sorted(records)],
        "artifact_manifest_sha256": sha256_file(manifest_path),
    }


def verify_platform_identity(download_dir: Path | None, work: Path, *,
                             release_tag: str, version: str,
                             platform_name: str) -> dict[str, object]:
    """Verify an existing non-macOS artifact's download/archive/member identity only.

    This mode never loads the shared object: no runtime loader, ``otool`` or
    gameplay claim. It verifies the published ``SHA256SUMS``, safe-extracts the
    player archive, and checks the manifest and every member digest.
    """
    if download_dir is None:
        download_dir = work / "download"
        download_release(release_tag, download_dir, version=version,
                         platform_name=platform_name)
    digest = verify_sha256sums(download_dir, version=version, platform_name=platform_name)
    bundle, player_sha256 = extract_player_bundle(
        download_dir, work / "extracted", version=version, platform_name=platform_name)
    verified = verify_platform_members(bundle, version=version, platform_name=platform_name)
    source_sha = digest["assets"][f"glueyneo-source-{version}.tar.gz"]
    if verified["source_archive"]["sha256"] != source_sha:
        raise DeliveredError("manifest", "player source archive differs from the published digest")
    for raw_name, member in (("glueyneo_libretro.so", "core/glueyneo_libretro.so"),
                             ("glueyneo_libretro.info", "info/glueyneo_libretro.info")):
        raw = download_dir / raw_name
        _require_regular(raw, raw_name, maximum=MAX_DOWNLOAD_BYTES)
        member_record = next(item for item in verified["members"] if item["path"] == member)
        if sha256_file(raw) != member_record["sha256"]:
            raise DeliveredError("manifest", f"raw {raw_name} differs from its archive member")
    core = next(item for item in verified["members"] if item["path"] == "core/glueyneo_libretro.so")
    info = next(item for item in verified["members"] if item["path"] == "info/glueyneo_libretro.info")
    return {
        "schema_version": 1,
        "outcome": "pass",
        "release_tag": release_tag,
        "version": version,
        "release_commit": verified["source_commit"],
        "platform": platform_name,
        "runtime_claim": "none",
        "assets": [{"name": name, "sha256": value}
                   for name, value in sorted(digest["assets"].items())],
        "source_archive_sha256": source_sha,
        "player_archive_sha256": player_sha256,
        "artifact_manifest_sha256": verified["artifact_manifest_sha256"],
        "core_sha256": core["sha256"],
        "info_sha256": info["sha256"],
        "members": verified["members"],
        "unverified": ["Linux runtime loading and gameplay are not claimed"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-tag", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--platform", default="macos-arm64")
    parser.add_argument("--download-dir", type=Path)
    parser.add_argument("--retroarch", type=Path, default=Path("/Applications/RetroArch.app"))
    parser.add_argument("--gnfx", type=Path)
    parser.add_argument("--sound", type=Path)
    parser.add_argument("--max-frames", type=int, default=240)
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--verify-platform-identity", action="store_true")
    args = parser.parse_args(argv)
    if args.verify_platform_identity:
        if (not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.version)
                or args.platform != "linux-x86_64"
                or args.gnfx is not None or args.sound is not None):
            parser.error("invalid platform-identity arguments")
    elif (not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.version)
            or args.platform not in PLATFORM_SUFFIX
            or not 0 < args.timeout <= 120
            or not MIN_SOUND_FRAMES <= args.max_frames <= MAX_SOUND_FRAMES
            or (args.gnfx is None and args.sound is None)
            or (args.sound is not None and not args.record)):
        parser.error("invalid delivered-player arguments")
    try:
        args.output_dir = args.output_dir.resolve()
        if args.download_dir is not None:
            args.download_dir = args.download_dir.resolve()
        if args.output_dir.exists():
            raise DeliveredError("output", "output directory is not fresh")
        args.output_dir.mkdir(parents=True)
        work = args.output_dir / "work"
        work.mkdir(mode=0o700)
        if args.verify_platform_identity:
            receipt = verify_platform_identity(
                args.download_dir, work, release_tag=args.release_tag,
                version=args.version, platform_name=args.platform)
            _write_receipt(args.receipt, receipt)
            print(json.dumps({"outcome": "pass", "receipt": args.receipt.name,
                              "release_tag": args.release_tag,
                              "platform": args.platform,
                              "runtime_claim": receipt["runtime_claim"]},
                             sort_keys=True))
            return 0
        identity = frontend_identity(args.retroarch)
        release, bundle = _load_delivered(
            args.download_dir, work, release_tag=args.release_tag,
            version=args.version, platform_name=args.platform)
        route: dict[str, object]
        fixture: dict[str, str]
        unverified: list[str] = []
        if args.gnfx is not None:
            fixture = _validate_fixture(args.gnfx, kind="gnfx")
            route = run_gnfx_route(
                work / "gnfx", identity=identity, bundle_root=bundle,
                fixture=Path(args.gnfx).resolve(), timeout=args.timeout)
        else:
            fixture = _validate_fixture(_prepare_sound_fixture(args.sound), kind="sound")
            route = run_sound_route(
                work / "sound", identity=identity, bundle_root=bundle,
                fixture=Path(args.sound).resolve(), max_frames=args.max_frames,
                timeout=args.timeout)
            unverified.append("Linux x86_64 delivered runtime is verified separately")
        catalog = {"core_sha256": route["core_sha256"],
                   "info_sha256": route["info_sha256"]}
        receipt = _receipt(release, route=route, identity=identity, catalog=catalog,
                           fixture=fixture, platform_name=args.platform,
                           unverified=unverified)
        _write_receipt(args.receipt, receipt)
        print(json.dumps({"outcome": "pass", "receipt": args.receipt.name,
                          "route": route.get("stage"),
                          "catalog_mode": route.get("catalog_mode"),
                          "audio_driver_mode": route.get("audio_driver_mode")},
                         sort_keys=True))
        return 0
    except (DeliveredError, smoke.SmokeBlocked, OSError, ValueError,
            private_paths.PrivatePathError, subprocess.SubprocessError) as error:
        stage = getattr(error, "stage", "delivered")
        print(json.dumps({"outcome": "fail", "stage": stage,
                          "reason": str(error)[:600]}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
