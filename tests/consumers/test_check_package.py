#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Installed-core dependency parsing and the macOS system-path allowlist (IN-03, T-04-58)."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "consumers"))
import check_package  # noqa: E402

SPACED = "/Library/Application Support/x/libfoo.dylib"
VERSION = "(compatibility version 1.0.0, current version 1.0.0)"


def otool_output(*dependencies: str) -> str:
    lines = ["/prefix/lib/glueyneo_libretro.dylib:"]
    lines += [f"\t{dependency} {VERSION}" for dependency in dependencies]
    return "\n".join(lines) + "\n"


def completed(output: str) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess([], 0, stdout=output)


class CoreDependencyTest(unittest.TestCase):
    def dependencies(self, *names: str) -> list[str]:
        with mock.patch.object(check_package.sys, "platform", "darwin"), \
                mock.patch.object(check_package.shutil, "which", return_value="/usr/bin/otool"), \
                mock.patch.object(check_package, "run", return_value=completed(otool_output(*names))):
            return check_package.core_dependencies(Path("core.dylib"))

    def check(self, *names: str) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-core-") as temporary:
            prefix = Path(temporary)
            core = prefix / "lib" / "glueyneo_libretro.dylib"
            core.parent.mkdir()
            core.write_bytes(b"core")
            with mock.patch.object(check_package.sys, "platform", "darwin"), \
                    mock.patch.object(check_package.shutil, "which", return_value="/usr/bin/otool"), \
                    mock.patch.object(check_package, "run", return_value=completed(otool_output(*names))):
                check_package.check_core_self_contained(prefix)

    def test_dependency_path_with_spaces_is_returned_whole(self) -> None:
        self.assertEqual(self.dependencies(SPACED, "/usr/lib/libSystem.B.dylib"),
                         [SPACED, "/usr/lib/libSystem.B.dylib"])

    def test_non_system_dependencies_are_rejected_on_macos(self) -> None:
        for name in ("@rpath/libglueyneo.dylib", "/opt/homebrew/lib/libz.1.dylib", SPACED):
            with self.subTest(name=name), self.assertRaises(check_package.CheckError) as raised:
                self.check("/usr/lib/libSystem.B.dylib", name)
            self.assertIn(raised.exception.code, {"core-dependency", "core-not-self-contained"})

    def test_system_dependencies_pass_on_macos(self) -> None:
        self.check("/usr/lib/libSystem.B.dylib",
                   "/System/Library/Frameworks/CoreFoundation.framework/Versions/A/CoreFoundation")

    def test_own_install_name_line_is_not_a_dependency(self) -> None:
        self.check("@rpath/glueyneo_libretro.dylib", "/usr/lib/libSystem.B.dylib")

    def test_unexpected_dependency_error_names_the_dependency(self) -> None:
        with self.assertRaises(check_package.CheckError) as raised:
            self.check("/opt/homebrew/lib/libz.1.dylib")
        self.assertEqual(raised.exception.code, "core-dependency")
        self.assertIn("/opt/homebrew/lib/libz.1.dylib", str(raised.exception))


class ConsumerVersionTest(unittest.TestCase):
    def test_staged_consumer_requires_exact_manifest_version_after_bump(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-version-") as temporary:
            work = Path(temporary)
            source = work / "source"
            source.mkdir()
            (source / ".release-please-manifest.json").write_text('{".":"9.8.7"}\n')
            for name in (
                "tests/consumers/CMakeLists.txt", "tests/consumers/header.cpp",
                "tests/consumers/sound_consumer.c", "tests/consumers/libfuturo_consumer.c",
                "examples/diagnostic.c",
                "examples/continuation.c", "examples/persistence.c",
                "examples/persistence_host.c", "examples/persistence_host.h",
                "tests/fixture/public_sound_guest.c",
                "tests/fixture/public_persistence_guest.c",
            ):
                target = source / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / name, target)
            staged = work / "relocated-consumer"
            with mock.patch.object(check_package, "ROOT", source):
                check_package.stage_consumer_project(staged)
            shutil.rmtree(source)
            package = work / "package"
            package.mkdir()
            (package / "GlueyneoConfig.cmake").write_text(
                "add_library(Glueyneo::glueyneo INTERFACE IMPORTED)\n"
                "add_library(Glueyneo::libfuturo INTERFACE IMPORTED)\n")
            for version, succeeds in (("9.8.7", True), ("9.8.8", False)):
                with self.subTest(installed_version=version):
                    version_script = work / "version.cmake"
                    version_script.write_text(
                        'include(CMakePackageConfigHelpers)\n'
                        f'write_basic_package_version_file("{(package / "GlueyneoConfigVersion.cmake").as_posix()}" '
                        f'VERSION "{version}" COMPATIBILITY SameMajorVersion ARCH_INDEPENDENT)\n')
                    subprocess.run(["cmake", "-P", str(version_script)], check=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
                    result = subprocess.run(
                        ["cmake", "-S", str(staged), "-B", str(work / f"build-{version}"),
                         f"-DGlueyneo_DIR={package}", "-DGLUEYNEO_CONSUMER_C_SOURCE=diagnostic.c"],
                        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        check=False, timeout=60)
                    self.assertEqual(result.returncode == 0, succeeds, result.stdout)
                    if not succeeds:
                        self.assertIn('requested version "9.8.7"', result.stdout)


class DocumentationClosureTest(unittest.TestCase):
    def source_tree(self, omitted: str | None = None) -> Path:
        self.temporary = tempfile.TemporaryDirectory(prefix="glueyneo-doc-closure-")
        self.addCleanup(self.temporary.cleanup)
        source = Path(self.temporary.name) / "source"
        for relative in (
            "cmake", "corpus/generated", "include", "src", "experiments/owned_cpu",
            "third_party/libretro", "third_party/zlib", "third_party/chips",
            "third_party/ymfm", "third_party/unity",
        ):
            (source / relative).mkdir(parents=True, exist_ok=True)
        files = (
            "CMakeLists.txt", "LICENSE", ".release-please-manifest.json",
            "docs/first-play.md", "docs/sdk-examples.md", "tools/diagnostic/main.c",
            "docs/native-state.md", "docs/native-save.md", "docs/frontend-continuation.md",
            "docs/testing.md", "docs/ownership-and-errors.md",
            "tests/sdk/guest_fixture.c", "tests/sdk/guest_fixture.h",
            "tests/consumers/CMakeLists.txt", "tests/consumers/header.cpp",
            "tests/consumers/sound_consumer.c", "tests/fixture/public_sound_guest.c",
            "tests/fixture/public_save_guest.c",
            "examples/diagnostic.c", "examples/continuation.c",
            "examples/persistence.c", "examples/persistence_host.c",
            "examples/persistence_host.h", "tests/fixture/public_persistence_guest.c",
            "third_party/libretro/NOTICE.md", "third_party/zlib/LICENSE",
            "third_party/chips/NOTICE.md", "third_party/ymfm/LICENSE",
            "third_party/ymfm/NOTICE.md", "third_party/unity/LICENSE.txt",
        )
        for relative in files:
            if relative == omitted:
                continue
            path = source / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"fixture: {relative}\n", encoding="utf-8")
        return source

    def stage(self, source: Path) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-doc-stage-") as temporary, \
                mock.patch.object(check_package, "ROOT", source):
            check_package.stage_documentation_project(Path(temporary) / "staged")

    def test_missing_example_helper_fails_with_a_named_reason(self) -> None:
        source = self.source_tree("examples/persistence_host.c")
        with self.assertRaisesRegex(check_package.CheckError, "missing example helper"):
            self.stage(source)

    def test_missing_recipe_fails_with_a_named_reason(self) -> None:
        source = self.source_tree("tests/fixture/public_persistence_guest.c")
        with self.assertRaisesRegex(check_package.CheckError, "missing recipe"):
            self.stage(source)

    def test_missing_notice_fails_with_a_named_reason(self) -> None:
        source = self.source_tree("third_party/ymfm/LICENSE")
        with self.assertRaisesRegex(check_package.CheckError, "missing notice"):
            self.stage(source)

    def test_missing_first_play_guide_fails_with_a_named_reason(self) -> None:
        source = self.source_tree("docs/first-play.md")
        with self.assertRaisesRegex(check_package.CheckError, "missing guide"):
            self.stage(source)

    def test_first_play_guide_is_copied_into_documentation_project(self) -> None:
        source = self.source_tree()
        with tempfile.TemporaryDirectory(prefix="glueyneo-doc-stage-") as temporary, \
                mock.patch.object(check_package, "ROOT", source):
            staged = Path(temporary) / "staged"
            check_package.stage_documentation_project(staged)
            self.assertEqual(
                (staged / "docs/first-play.md").read_bytes(),
                (source / "docs/first-play.md").read_bytes(),
            )


class PlayerBundleContractTest(unittest.TestCase):
    VERSION = "9.8.7"
    COMMIT = "a" * 40
    SOURCE_SHA256 = "b" * 64
    PLATFORM = "linux-x86_64"

    def bundle(self, root: Path) -> Path:
        bundle = root / f"glueyneo-player-{self.VERSION}"
        paths = {
            "core/glueyneo_libretro.so": b"fake core bytes",
            "info/glueyneo_libretro.info": (
                f'display_version = "{self.VERSION} (source {self.COMMIT})"\n'
                'supported_extensions = "bin|gnmv|zip"\n'
            ).encode(),
            "docs/first-play.md": b"guide\n",
            "LICENSE": b"project license\n",
            **{path: b"dependency notice\n" for path in check_package.PLAYER_NOTICES},
        }
        assets = []
        for relative, data in paths.items():
            output = bundle / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(data)
            assets.append({"path": relative, "size": len(data),
                           "sha256": check_package.sha256(output)})
        (bundle / "artifact-manifest.json").write_text(json.dumps({
            "schema_version": 1,
            "kind": "player",
            "source_commit": self.COMMIT,
            "version": self.VERSION,
            "platform": "linux",
            "architecture": "x86_64",
            "configuration": "Release",
            "source_archive": {"name": f"glueyneo-source-{self.VERSION}.tar.gz",
                               "sha256": self.SOURCE_SHA256},
            "assets": assets,
        }), encoding="utf-8")
        return bundle

    def verify(self, bundle: Path, *, platform_name: str = PLATFORM) -> dict[str, object]:
        runtime_info = {
            "library_name": "Glueyneo",
            "library_version": f"{self.VERSION} (source {self.COMMIT})",
            "valid_extensions": "bin|gnmv|zip",
            "need_fullpath": True,
            "block_extract": True,
        }
        with mock.patch.object(check_package, "check_core_self_contained"), \
                mock.patch.object(check_package, "_load_player_core_system_info", return_value=runtime_info):
            return check_package.verify_player_bundle(
                bundle, platform_name=platform_name, source_commit=self.COMMIT,
                version=self.VERSION, source_archive_sha256=self.SOURCE_SHA256)

    def test_exact_player_members_and_matching_runtime_info_pass(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-player-check-") as temporary:
            result = self.verify(self.bundle(Path(temporary)))
        self.assertEqual(result["case_id"], "player.core-system-info")
        self.assertEqual(result["outcome"], "pass")

    def test_missing_extra_wrong_platform_and_stale_identity_fail(self) -> None:
        for kind in ("missing", "extra"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory(prefix="glueyneo-player-check-") as temporary:
                bundle = self.bundle(Path(temporary))
                if kind == "missing":
                    (bundle / "licenses/zlib/LICENSE").unlink()
                    message = "missing, extra, or wrong-platform members"
                else:
                    (bundle / "README.md").write_text("extra", encoding="utf-8")
                    message = "missing, extra, or wrong-platform members"
                with self.assertRaisesRegex(check_package.CheckError, message):
                    self.verify(bundle)

        with tempfile.TemporaryDirectory(prefix="glueyneo-player-check-") as temporary:
            bundle = self.bundle(Path(temporary))
            with self.assertRaisesRegex(check_package.CheckError, "identity is stale or mismatched"):
                self.verify(bundle, platform_name="macos-arm64")
            manifest_path = bundle / "artifact-manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["source_commit"] = "c" * 40
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(check_package.CheckError, "identity is stale or mismatched"):
                self.verify(bundle)

    def test_member_digest_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-player-check-") as temporary:
            bundle = self.bundle(Path(temporary))
            (bundle / "docs/first-play.md").write_text("changed guide\n", encoding="utf-8")
            with self.assertRaisesRegex(check_package.CheckError, "size or digest differs"):
                self.verify(bundle)

    def test_duplicate_manifest_field_and_empty_extra_directory_fail(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-player-check-") as temporary:
            bundle = self.bundle(Path(temporary))
            (bundle / "unexpected").mkdir()
            with self.assertRaisesRegex(check_package.CheckError, "unexpected directories"):
                self.verify(bundle)
            (bundle / "unexpected").rmdir()
            manifest_path = bundle / "artifact-manifest.json"
            manifest_path.write_text(
                manifest_path.read_text(encoding="utf-8").replace(
                    '"kind": "player",', '"kind": "player", "kind": "player",', 1),
                encoding="utf-8")
            with self.assertRaisesRegex(check_package.CheckError, "duplicate field"):
                self.verify(bundle)


if __name__ == "__main__":
    unittest.main()
