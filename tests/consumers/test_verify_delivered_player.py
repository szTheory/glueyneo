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


class PlayerBundleTests(unittest.TestCase):
    def test_wrong_platform_extra_and_missing_members_are_rejected(self) -> None:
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

    def test_wrong_platform_identity_is_refused_before_the_consumer(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            bundle = Path(temp) / "bundle"
            bundle.mkdir()
            (bundle / "artifact-manifest.json").write_text(
                json.dumps({"source_commit": "a" * 40}), encoding="utf-8")
            with mock.patch.object(check_package, "verify_player_bundle") as verify:
                with self.assertRaisesRegex(delivered.DeliveredError, "unsupported delivered platform"):
                    delivered.install_catalog(bundle, Path(temp) / "work",
                                              platform_name="linux-x86_64")
                verify.assert_not_called()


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
