#!/usr/bin/env python3
"""Delivered-player route regressions for digest, archive, catalog, audio and cleanup."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests/consumers"))

import check_package  # noqa: E402
import private_paths  # noqa: E402
import verify_delivered_player as delivered  # noqa: E402


VERSION = "0.4.1"
PLATFORM = "macos-arm64"
ASSETS = (
    f"glueyneo-source-{VERSION}.tar.gz",
    f"glueyneo-sdk-{VERSION}-{PLATFORM}.tar.gz",
    f"glueyneo-player-{VERSION}-{PLATFORM}.tar.gz",
    "glueyneo_libretro.dylib",
    "glueyneo_libretro.info",
    "INSTALL.md",
)


def write_asset(directory: Path, name: str, body: bytes) -> str:
    path = directory / name
    path.write_bytes(body)
    return hashlib.sha256(body).hexdigest()


def write_sums(directory: Path, rows: dict[str, str]) -> None:
    (directory / "SHA256SUMS").write_text(
        "".join(f"{digest}  {name}\n" for name, digest in rows.items()),
        encoding="ascii")


class Sha256SumsTests(unittest.TestCase):
    def make_delivered(self, directory: Path) -> dict[str, str]:
        rows = {}
        for index, name in enumerate(ASSETS):
            rows[name] = write_asset(directory, name, f"asset-{index}\n".encode())
        write_sums(directory, rows)
        return rows

    def test_sha256sums_rejects_tampered_and_missing_assets(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            rows = self.make_delivered(directory)
            result = delivered.verify_sha256sums(
                directory, version=VERSION, platform_name=PLATFORM)
            self.assertEqual(result["outcome"], "pass")
            self.assertEqual(set(result["assets"]), set(ASSETS))

            (directory / ASSETS[0]).write_bytes(b"tampered\n")
            with self.assertRaisesRegex(delivered.DeliveredError, "mismatch"):
                delivered.verify_sha256sums(
                    directory, version=VERSION, platform_name=PLATFORM)

            (directory / ASSETS[0]).write_bytes(b"asset-0\n")
            (directory / ASSETS[-1]).unlink()
            with self.assertRaisesRegex(delivered.DeliveredError, "missing"):
                delivered.verify_sha256sums(
                    directory, version=VERSION, platform_name=PLATFORM)

    def test_sha256sums_rejects_extra_or_malformed_assets(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            rows = self.make_delivered(directory)
            rows["extra.bin"] = "0" * 64
            write_sums(directory, rows)
            with self.assertRaisesRegex(delivered.DeliveredError, "exactly"):
                delivered.verify_sha256sums(
                    directory, version=VERSION, platform_name=PLATFORM)

            (directory / "SHA256SUMS").write_text("not a sums line\n", encoding="ascii")
            with self.assertRaisesRegex(delivered.DeliveredError, "malformed"):
                delivered.verify_sha256sums(
                    directory, version=VERSION, platform_name=PLATFORM)


class DownloadSafetyTests(unittest.TestCase):
    def test_download_uses_bounded_https_flags_and_exclusive_open(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "asset.bin"
            observed: dict[str, object] = {}
            real_open = os.open

            def recording_open(path: object, flags: int, mode: int = 0o777) -> int:
                observed["path"] = Path(path)
                observed["flags"] = flags
                observed["mode"] = mode
                return real_open(path, flags, mode)

            def fake_run(argv: list[str], **kwargs: object) -> mock.Mock:
                kwargs["stdout"].write(b"payload\n")  # type: ignore[union-attr]
                return mock.Mock(returncode=0, stderr=b"")

            with mock.patch.object(delivered.subprocess, "run", side_effect=fake_run) as run:
                with mock.patch.object(delivered.os, "open", side_effect=recording_open):
                    delivered._download_one(
                        "https://example.test/asset", destination, maximum=1024)

            argv = run.call_args.args[0]
            self.assertEqual(argv[0], "curl")
            self.assertEqual(argv[argv.index("--max-filesize") + 1], "1024")
            self.assertEqual(argv[argv.index("--proto") + 1], "=https")
            self.assertEqual(argv[argv.index("--proto-redir") + 1], "=https")
            expected_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
            self.assertEqual(observed["flags"], expected_flags)
            self.assertEqual(observed["path"], destination.with_name("asset.bin.part"))
            self.assertEqual(observed["mode"], 0o600)
            self.assertEqual(destination.read_bytes(), b"payload\n")

    def test_download_rejects_preexisting_part_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "asset.bin"
            part = destination.with_name(destination.name + ".part")
            part.write_bytes(b"stale\n")
            with mock.patch.object(delivered.subprocess, "run") as run:
                with self.assertRaises(FileExistsError):
                    delivered._download_one(
                        "https://example.test/asset", destination, maximum=1024)
            run.assert_not_called()
            self.assertEqual(part.read_bytes(), b"stale\n")

    def test_download_release_rejects_unsafe_download_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            group_writable = root / "group-writable"
            group_writable.mkdir()
            group_writable.chmod(0o755)
            target = root / "real"
            target.mkdir()
            symlinked = root / "symlinked"
            symlinked.symlink_to(target, target_is_directory=True)
            for directory in (group_writable, symlinked):
                with self.subTest(directory=directory.name), mock.patch.object(
                        delivered.subprocess, "run") as run:
                    with self.assertRaisesRegex(
                            delivered.DeliveredError, "not owner-only and direct"):
                        delivered.download_release(
                            "v0.4.1-player.1", directory,
                            version=VERSION, platform_name=PLATFORM)
                    run.assert_not_called()


class PlayerBundleTests(unittest.TestCase):
    @staticmethod
    def write_manifest(bundle: Path, manifest: dict[str, object]) -> None:
        (bundle / "artifact-manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8")

    def make_platform_bundle(self, root: Path, *, version: str = "0.4.0") -> dict[str, object]:
        root.mkdir(parents=True, exist_ok=True)
        assets = []
        for member in sorted(delivered._expected_platform_members("linux-x86_64")):
            candidate = root / member
            candidate.parent.mkdir(parents=True, exist_ok=True)
            body = f"member:{member}\n".encode()
            candidate.write_bytes(body)
            assets.append({"path": member, "size": len(body),
                           "sha256": hashlib.sha256(body).hexdigest()})
        manifest = {
            "schema_version": 1,
            "kind": "player",
            "version": version,
            "platform": "linux",
            "architecture": "x86_64",
            "configuration": "Release",
            "source_commit": "a" * 40,
            "source_archive": {"name": f"glueyneo-source-{version}.tar.gz",
                               "sha256": "b" * 64},
            "assets": assets,
        }
        self.write_manifest(root, manifest)
        return manifest

    def test_bundle_verification_error_is_translated(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "bundle"
            bundle.mkdir()
            (bundle / "artifact-manifest.json").write_text(
                json.dumps({"source_commit": "a" * 40}), encoding="utf-8")
            for message in (
                "player bundle has missing, extra, or wrong-platform members",
                "player bundle has missing, extra, or unexpected directories",
            ):
                with self.subTest(message=message), mock.patch.object(
                        check_package, "verify_player_bundle",
                        side_effect=check_package.CheckError(message)):
                    with self.assertRaisesRegex(delivered.DeliveredError, "verification failed"):
                        delivered.verify_delivered_bundle(
                            bundle, platform_name=PLATFORM, version=VERSION,
                            source_archive_sha256="b" * 64)

    def test_unsupported_delivered_platform_is_refused_before_catalog_creation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "bundle"
            bundle.mkdir()
            work = Path(temp) / "work"
            with self.assertRaisesRegex(delivered.DeliveredError, "unsupported delivered platform"):
                delivered.install_catalog(bundle, work, platform_name="linux-x86_64")
            self.assertFalse(work.exists())

    def test_platform_members_accept_exact_bundle_and_reject_bad_ones(self) -> None:
        version = "0.4.0"
        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "bundle"
            manifest = self.make_platform_bundle(bundle)
            result = delivered.verify_platform_members(
                bundle, version=version, platform_name="linux-x86_64")
            self.assertEqual(result["source_commit"], manifest["source_commit"])
            self.assertEqual(len(result["members"]), len(manifest["assets"]))

            manifest["platform"] = "macos"
            self.write_manifest(bundle, manifest)
            with self.assertRaisesRegex(delivered.DeliveredError, "wrong platform or version identity"):
                delivered.verify_platform_members(
                    bundle, version=version, platform_name="linux-x86_64")

            manifest["platform"] = "linux"
            extra = bundle / "extra.bin"
            extra.write_bytes(b"extra")
            manifest["assets"].append({"path": "extra.bin", "size": 5,
                                       "sha256": hashlib.sha256(b"extra").hexdigest()})
            self.write_manifest(bundle, manifest)
            with self.assertRaisesRegex(delivered.DeliveredError, "exactly the delivered members"):
                delivered.verify_platform_members(
                    bundle, version=version, platform_name="linux-x86_64")

            manifest["assets"].pop()
            missing = manifest["assets"].pop()
            (bundle / missing["path"]).unlink()
            self.write_manifest(bundle, manifest)
            with self.assertRaisesRegex(delivered.DeliveredError, "exactly the delivered members"):
                delivered.verify_platform_members(
                    bundle, version=version, platform_name="linux-x86_64")

            manifest = self.make_platform_bundle(bundle)
            victim = manifest["assets"][0]
            (bundle / victim["path"]).write_bytes(b"changed")
            with self.assertRaisesRegex(delivered.DeliveredError, "member digest differs"):
                delivered.verify_platform_members(
                    bundle, version=version, platform_name="linux-x86_64")


class CatalogTests(unittest.TestCase):
    def make_catalog(self, root: Path) -> dict[str, object]:
        work = root / "work"
        (work / "cores").mkdir(parents=True)
        (work / "info").mkdir()
        core = work / "cores/glueyneo_libretro.dylib"
        info = work / "info/glueyneo_libretro.info"
        core.write_bytes(b"core-bytes")
        info.write_bytes(b'display_name = "Glueyneo"\n')
        return {"core_path": core, "info_path": info}

    def test_installed_catalog_rejects_mismatched_core_or_info_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            catalog = self.make_catalog(Path(temp))
            core_sha = hashlib.sha256(b"core-bytes").hexdigest()
            info_sha = hashlib.sha256(b'display_name = "Glueyneo"\n').hexdigest()
            delivered.verify_installed_catalog(
                catalog, expected_core_sha256=core_sha,
                expected_info_sha256=info_sha)
            Path(catalog["core_path"]).write_bytes(b"changed")
            with self.assertRaisesRegex(delivered.DeliveredError, "installed catalog"):
                delivered.verify_installed_catalog(
                    catalog, expected_core_sha256=core_sha,
                    expected_info_sha256=info_sha)


class SoundAndCleanupTests(unittest.TestCase):
    def recording(self, **overrides: object) -> dict[str, object]:
        value = {
            "sample_rate_hz": 48000,
            "channels": 2,
            "sample_frames": 192000,
            "nonzero_samples": 1000,
        }
        value.update(overrides)
        return value

    def test_sound_receipt_rejects_silent_or_missing_wav(self) -> None:
        delivered.validate_sound_capture(self.recording(), max_frames=240)
        with self.assertRaisesRegex(delivered.DeliveredError, "empty"):
            delivered.validate_sound_capture(
                self.recording(sample_frames=0), max_frames=240)
        with self.assertRaisesRegex(delivered.DeliveredError, "silent"):
            delivered.validate_sound_capture(
                self.recording(nonzero_samples=0), max_frames=240)
        with self.assertRaisesRegex(delivered.DeliveredError, "48 kHz stereo"):
            delivered.validate_sound_capture(
                self.recording(sample_rate_hz=44100), max_frames=240)

    def test_sound_receipt_rejects_missing_progress_and_nonzero_exit(self) -> None:
        with self.assertRaisesRegex(delivered.DeliveredError, "exceeds the bounded run"):
            delivered.validate_sound_capture(
                self.recording(sample_frames=240 * 812 + 1), max_frames=240)
        with self.assertRaisesRegex(delivered.DeliveredError, "exit successfully"):
            delivered.validate_exit(1)
        with self.assertRaisesRegex(delivered.DeliveredError, "exit successfully"):
            delivered.validate_exit(None)
        delivered.validate_exit(0)

    def test_owned_process_remaining_is_rejected(self) -> None:
        delivered.require_clean_frontend(set())
        with self.assertRaisesRegex(delivered.DeliveredError, "remained"):
            delivered.require_clean_frontend({4242})


class InstallDocTests(unittest.TestCase):
    def test_install_doc_has_no_private_paths(self) -> None:
        text = (ROOT / "docs/install-macos.md").read_text(encoding="utf-8")
        private_paths.scan_public(text, (ROOT,))
        with self.assertRaises(private_paths.PrivatePathError):
            private_paths.scan_public(
                "Install from /Users/private-person/glueyneo.\n", (ROOT,))


if __name__ == "__main__":
    unittest.main()
