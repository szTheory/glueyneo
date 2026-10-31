#!/usr/bin/env python3
"""Exercise source identity through real, isolated CMake builds and core queries."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
QUERY_CORE = r'''
import ctypes, json, sys
class Info(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("version", ctypes.c_char_p),
                ("extensions", ctypes.c_char_p), ("fullpath", ctypes.c_bool),
                ("block_extract", ctypes.c_bool)]
core = ctypes.CDLL(sys.argv[1])
core.retro_get_system_info.argtypes = [ctypes.POINTER(Info)]
core.retro_get_system_info.restype = None
info = Info()
core.retro_get_system_info(ctypes.byref(info))
print(json.dumps({"version": info.version.decode("ascii"),
                  "extensions": info.extensions.decode("ascii")}))
'''


class BuildIdentityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="glueyneo-build-identity-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.source = self.base / "source"
        self.build = self.base / "build"
        self.source.mkdir()
        # Copy working source bytes, including an uncommitted repair, without
        # copying repository history, private media, or another build tree.
        for name in ("src", "include", "cmake", "third_party", "docs",
                     "experiments/owned_cpu", "tools/diagnostic", "tests/sdk"):
            shutil.copytree(ROOT / name, self.source / name,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for name in ("CMakeLists.txt", ".release-please-manifest.json", "LICENSE"):
            shutil.copy2(ROOT / name, self.source / name)
        # Public fixture identity applies only to disposable repositories.
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_AUTHOR_NAME="Build identity fixture",
                        GIT_AUTHOR_EMAIL="fixture@example.invalid",
                        GIT_COMMITTER_NAME="Build identity fixture",
                        GIT_COMMITTER_EMAIL="fixture@example.invalid")

    def run_command(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(args, cwd=cwd or self.source, env=self.env,
                              capture_output=True, text=True, timeout=90, check=False)

    def git(self, *args: str, cwd: Path | None = None) -> str:
        result = self.run_command("git", *args, cwd=cwd)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout.strip()

    def init_repository(self, source: Path | None = None) -> str:
        source = source or self.source
        self.git("init", "-q", cwd=source)
        return self.commit("initial fixture", source)

    def commit(self, message: str, source: Path | None = None) -> str:
        source = source or self.source
        self.git("add", ".", cwd=source)
        self.git("commit", "-q", "--allow-empty", "-m", message, cwd=source)
        return self.git("rev-parse", "HEAD", cwd=source)

    def configure(self, *options: str) -> subprocess.CompletedProcess[str]:
        return self.run_command(
            "cmake", "-S", str(self.source), "-B", str(self.build), "-G", "Ninja",
            "-DBUILD_TESTING=OFF", "-DGLUEYNEO_BUILD_TESTS=OFF", *options)

    def assert_configures(self, *options: str) -> None:
        result = self.configure(*options)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assert_generated_identity(self, commit: str) -> str:
        version = json.loads((self.source / ".release-please-manifest.json").read_text())["."]
        display = f"{version} (source {commit})"
        header = (self.build / "generated/glueyneo_build_identity.h").read_text()
        info = (self.build / "generated/glueyneo_libretro.info").read_text()
        self.assertIn(f'#define GLUEYNEO_BUILD_SOURCE_COMMIT "{commit}"', header)
        self.assertIn(f'#define GLUEYNEO_BUILD_DISPLAY_VERSION "{display}"', header)
        self.assertIn(f'display_version = "{display}"', info)
        self.assertLess(len(display), 128)
        return display

    def build_core(self) -> str:
        result = self.run_command("cmake", "--build", str(self.build),
                                  "--target", "glueyneo_libretro", "--parallel", "2")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def assert_core_identity(self, commit: str) -> None:
        display = self.assert_generated_identity(commit)
        candidates = [path for path in self.build.rglob("glueyneo_libretro.*")
                      if path.suffix in (".so", ".dylib", ".dll")]
        self.assertEqual(len(candidates), 1, candidates)
        result = self.run_command(sys.executable, "-c", QUERY_CORE, str(candidates[0]))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout),
                         {"version": display, "extensions": "bin|gnmv|zip"})

    def test_git_checkout_rejects_explicit_identity_that_differs_from_head(self) -> None:
        self.init_repository()
        result = self.configure("-DGLUEYNEO_SOURCE_COMMIT=" + "0" * 40)
        self.assertNotEqual(result.returncode, 0,
                            "CMake accepted a source identity unrelated to checkout HEAD")
        self.assertIn("GLUEYNEO_SOURCE_COMMIT", result.stdout + result.stderr)

    def test_incremental_build_tracks_commit_and_detached_packed_ref_checkout(self) -> None:
        initial = self.init_repository()
        self.assert_configures()
        self.build_core()
        self.assert_core_identity(initial)
        later = self.commit("later fixture revision")
        self.git("pack-refs", "--all", "--prune")
        self.build_core()  # Deliberately no manual CMake configure after commit.
        self.assert_core_identity(later)
        self.git("checkout", "--detach", initial)
        self.build_core()
        self.assert_core_identity(initial)
        header = self.build / "generated/glueyneo_build_identity.h"
        unchanged_mtime = header.stat().st_mtime_ns
        output = self.build_core()
        self.assertEqual(header.stat().st_mtime_ns, unchanged_mtime,
                         "An unchanged build must not rewrite identity artifacts")
        self.assertIn("no work to do", output)
        self.assertNotIn("Re-running CMake", output)

    def test_linked_worktree_uses_its_own_head_and_shared_packed_refs(self) -> None:
        initial = self.init_repository()
        worktree = self.base / "linked-source"
        self.git("worktree", "add", "-q", "-b", "identity-worktree", str(worktree))
        self.source = worktree
        self.assert_configures()
        self.build_core()
        self.assert_core_identity(initial)
        later = self.commit("linked worktree revision")
        self.git("pack-refs", "--all", "--prune")
        self.build_core()
        self.assert_core_identity(later)
        self.git("checkout", "--detach", initial)
        self.build_core()
        self.assert_core_identity(initial)
        self.assertIn("no work to do", self.build_core())

    def test_clearing_explicit_pin_restores_automatic_checkout_identity(self) -> None:
        initial = self.init_repository()
        self.assert_configures("-DGLUEYNEO_SOURCE_COMMIT=" + initial)
        later = self.commit("later automatic revision")
        self.assert_configures("-DGLUEYNEO_SOURCE_COMMIT=")
        self.build_core()
        self.assert_core_identity(later)
        newest = self.commit("automatic revision remains unpinned")
        self.build_core()
        self.assert_core_identity(newest)

    def test_gitless_archive_does_not_inherit_unrelated_parent_repository(self) -> None:
        self.init_repository(self.base)
        self.assert_configures()
        self.assert_generated_identity("unknown-development")
        explicit = "a" * 40
        self.assert_configures("-DGLUEYNEO_SOURCE_COMMIT=" + explicit)
        self.assert_generated_identity(explicit)

    def test_gitless_archive_accepts_exact_identity_or_honest_unknown(self) -> None:
        self.assert_configures()
        self.assert_generated_identity("unknown-development")
        explicit = "a" * 40
        self.assert_configures("-DGLUEYNEO_SOURCE_COMMIT=" + explicit)
        self.assert_generated_identity(explicit)
        self.assert_configures("-DGLUEYNEO_SOURCE_COMMIT=")
        self.assert_generated_identity("unknown-development")

    def test_malformed_or_truncated_explicit_identities_are_rejected(self) -> None:
        for invalid in ("a" * 39, "a" * 41, "A" * 40, "g" * 40,
                        '";injected', "unknown-development"):
            with self.subTest(identity=invalid):
                result = self.configure("-DGLUEYNEO_SOURCE_COMMIT=" + invalid)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("GLUEYNEO_SOURCE_COMMIT", result.stdout + result.stderr)

    def test_exact_checkout_identity_is_accepted_but_cannot_survive_head_change(self) -> None:
        initial = self.init_repository()
        self.assert_configures("-DGLUEYNEO_SOURCE_COMMIT=" + initial)
        self.assert_generated_identity(initial)
        self.commit("explicit pin no longer matches")
        result = self.run_command("cmake", "--build", str(self.build),
                                  "--target", "glueyneo_libretro", "--parallel", "2")
        self.assertNotEqual(result.returncode, 0,
                            "Incremental build retained an explicit identity after HEAD changed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
