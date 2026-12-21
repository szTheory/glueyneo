#!/usr/bin/env python3
"""Exercise source identity through real, isolated CMake builds and core queries."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import select
import signal
import shutil
import subprocess
import sys
import tempfile
import time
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


class BuildIdentityFixture:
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
                     "corpus/generated", "experiments/owned_cpu",
                     "tools/diagnostic", "tests/sdk"):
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

    def run_command(self, *args: str, cwd: Path | None = None,
                    timeout: float = 90) -> subprocess.CompletedProcess[str]:
        return subprocess.run(args, cwd=cwd or self.source, env=self.env,
                              capture_output=True, text=True, timeout=timeout, check=False)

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

    def build_installable(self) -> str:
        result = self.run_command("cmake", "--build", str(self.build), "--parallel", "2")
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


class BuildIdentityTests(BuildIdentityFixture, unittest.TestCase):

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


class InterruptedBuildIdentityTests(BuildIdentityFixture, unittest.TestCase):
    def setUp(self) -> None:
        super().setUp()
        self.barrier_script = self.base / "owned-barrier.py"
        self.barrier_script.write_text(
            "import os\n"
            "ready = os.open(os.environ['GLUEYNEO_READY_FIFO'], os.O_WRONLY)\n"
            "os.write(ready, b'ready')\n"
            "os.close(ready)\n"
            "blocked = os.open(os.environ['GLUEYNEO_BLOCK_FIFO'], os.O_RDONLY)\n"
            "os.read(blocked, 1)\n"
            "os.close(blocked)\n",
            encoding="utf-8")

    @staticmethod
    def _cmake_literal(value: str) -> str:
        return f"[===[{value}]===]"

    def _barrier_code(self) -> str:
        return ("execute_process(COMMAND " + self._cmake_literal(sys.executable) + " " +
                self._cmake_literal(str(self.barrier_script)) + ")")

    def _inject_configure_barrier(self) -> None:
        cmake = self.source / "CMakeLists.txt"
        contents = cmake.read_text(encoding="utf-8")
        boundary = 'configure_file(src/libretro/glueyneo_libretro.info'
        self.assertEqual(contents.count(boundary), 1)
        cmake.write_text(contents.replace(boundary, self._barrier_code() + "\n" + boundary),
                          encoding="utf-8")

    def _inject_install_barrier(self) -> str:
        script = self.build / "cmake_install.cmake"
        contents = script.read_text(encoding="utf-8")
        lines = contents.splitlines()
        matches = [index for index, line in enumerate(lines)
                   if "file(INSTALL DESTINATION" in line and
                   "TYPE SHARED_LIBRARY" in line and "glueyneo_libretro." in line]
        self.assertEqual(len(matches), 1, "expected one real Libretro shared-library install")
        lines.insert(matches[0] + 1, self._barrier_code())
        script.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return contents

    def _interrupt_at_barrier(self, *command: str, cwd: Path | None = None,
                              barrier_timeout: float = 60) -> subprocess.CompletedProcess[str]:
        ready_fifo = self.base / f"ready-{time.monotonic_ns()}"
        block_fifo = self.base / f"block-{time.monotonic_ns()}"
        os.mkfifo(ready_fifo)
        os.mkfifo(block_fifo)
        ready_fd = os.open(ready_fifo, os.O_RDWR | os.O_NONBLOCK)
        self.addCleanup(os.close, ready_fd)
        env = self.env.copy()
        env["GLUEYNEO_READY_FIFO"] = str(ready_fifo)
        env["GLUEYNEO_BLOCK_FIFO"] = str(block_fifo)
        process = subprocess.Popen(command, cwd=cwd or self.source, env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   text=True, start_new_session=True)
        ready, _, _ = select.select([ready_fd], [], [], barrier_timeout)
        if not ready:
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=10)
            self.fail("owned child did not reach the explicit interruption barrier: " +
                      stdout + stderr)
        self.assertEqual(os.read(ready_fd, 16), b"ready")
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate(timeout=10)
        self.assertNotEqual(process.returncode, 0,
                            "interrupted producer unexpectedly completed")
        return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)

    def _bump_manifest_and_commit(self) -> str:
        manifest_path = self.source / ".release-please-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        major, minor, patch = (int(part) for part in manifest["."].split("."))
        manifest["."] = f"{major}.{minor}.{patch + 1}"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return self.commit("advance fixture release version")

    @staticmethod
    def _display_version(header: str) -> str:
        match = re.search(r'^#define GLUEYNEO_BUILD_DISPLAY_VERSION "([^"]+)"$',
                          header, re.MULTILINE)
        if match is None:
            raise AssertionError("generated header has no complete display version")
        return match.group(1)

    def _assert_pair_consistent(self, build: Path) -> None:
        header = (build / "generated/glueyneo_build_identity.h").read_text(encoding="utf-8")
        info = (build / "generated/glueyneo_libretro.info").read_text(encoding="utf-8")
        display = self._display_version(header)
        self.assertIn(f'display_version = "{display}"', info,
                      "generated header and frontend info belong to different generations")

    def _assert_installed_consumer_matches(self, prefix: Path) -> None:
        libraries = [path for path in prefix.rglob("glueyneo_libretro.*")
                     if path.suffix in (".so", ".dylib", ".dll")]
        infos = list(prefix.rglob("glueyneo_libretro.info"))
        self.assertEqual(len(libraries), 1, libraries)
        self.assertEqual(len(infos), 1, infos)
        result = self.run_command(sys.executable, "-c", QUERY_CORE, str(libraries[0]))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        runtime = json.loads(result.stdout)["version"]
        info = infos[0].read_text(encoding="utf-8")
        self.assertIn(f'display_version = "{runtime}"', info,
                      "installed info does not match the relocated runtime core")

    def _install(self, prefix: Path) -> subprocess.CompletedProcess[str]:
        return self.run_command("cmake", "--install", str(self.build), "--prefix", str(prefix),
                               timeout=60)

    def test_interrupt_existing_and_empty_generation_refuses_partial(self) -> None:
        previous = self.init_repository()
        self.assert_configures()
        self.build_installable()
        prefix = self.base / "prior-install"
        result = self._install(prefix)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        original_header = (self.build / "generated/glueyneo_build_identity.h").read_bytes()
        original_info = (self.build / "generated/glueyneo_libretro.info").read_bytes()
        original_installed_info = next(prefix.rglob("glueyneo_libretro.info")).read_bytes()

        latest = self._bump_manifest_and_commit()
        self._inject_configure_barrier()
        self._interrupt_at_barrier("cmake", "-S", str(self.source), "-B", str(self.build),
                                   "-G", "Ninja", "-DBUILD_TESTING=OFF",
                                   "-DGLUEYNEO_BUILD_TESTS=OFF")

        self.assertEqual((self.build / "generated/glueyneo_build_identity.h").read_bytes(),
                         original_header,
                         "an interrupted configure published a new header without its info")
        self.assertEqual((self.build / "generated/glueyneo_libretro.info").read_bytes(),
                         original_info)
        self._assert_pair_consistent(self.build)
        self._assert_installed_consumer_matches(prefix)
        self.assertEqual(next(prefix.rglob("glueyneo_libretro.info")).read_bytes(),
                         original_installed_info)
        self.assertNotEqual(previous, latest)

        empty_build = self.base / "empty-build"
        self._interrupt_at_barrier("cmake", "-S", str(self.source), "-B", str(empty_build),
                                   "-G", "Ninja", "-DBUILD_TESTING=OFF",
                                   "-DGLUEYNEO_BUILD_TESTS=OFF")
        self.assertFalse((empty_build / "generated/glueyneo_build_identity.h").exists(),
                         "an interrupted first configure exposed a generated header")
        self.assertFalse((empty_build / "generated/glueyneo_libretro.info").exists(),
                         "an interrupted first configure exposed a generated info file")

    def test_interrupted_install_refuses_mixed_identity(self) -> None:
        previous = self.init_repository()
        self.assert_configures()
        self.build_installable()
        prefix = self.base / "install-prefix"
        result = self._install(prefix)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        previous_info = next(prefix.rglob("glueyneo_libretro.info")).read_bytes()
        installed_cores = [path for path in prefix.rglob("glueyneo_libretro.*")
                           if path.suffix in (".so", ".dylib", ".dll")]
        self.assertEqual(len(installed_cores), 1, installed_cores)
        installed_core = installed_cores[0]
        previous_core = installed_core.read_bytes()
        old_query = self.run_command(sys.executable, "-c", QUERY_CORE, str(installed_core))
        self.assertEqual(old_query.returncode, 0, old_query.stdout + old_query.stderr)
        previous_identity = json.loads(old_query.stdout)["version"]
        self.assertEqual(previous_identity, self.assert_generated_identity(previous))

        current = self._bump_manifest_and_commit()
        self.assert_configures()
        self.build_installable()
        built_cores = [path for path in self.build.rglob("glueyneo_libretro.*")
                       if path.suffix in (".so", ".dylib", ".dll")]
        self.assertEqual(len(built_cores), 1, built_cores)
        new_core_bucket = built_cores[0].stat().st_mtime_ns // 1_000_000_000
        old_core_stat = installed_core.stat()
        forced_old_bucket = new_core_bucket - 1
        os.utime(installed_core,
                 ns=(old_core_stat.st_atime_ns, forced_old_bucket * 1_000_000_000))
        installed_core_bucket = installed_core.stat().st_mtime_ns // 1_000_000_000
        self.assertEqual(installed_core_bucket, forced_old_bucket)
        self.assertLess(installed_core_bucket, new_core_bucket,
                        "installed core must be in an earlier whole-second bucket")
        expected_new_identity = self.assert_generated_identity(current)
        original_install_script = self._inject_install_barrier()
        self._interrupt_at_barrier("cmake", "--install", str(self.build), "--prefix", str(prefix),
                                   barrier_timeout=60)

        self.assertNotEqual(installed_core.read_bytes(), previous_core,
                            "the interrupted install must replace the previous core")
        installed_query = self.run_command(sys.executable, "-c", QUERY_CORE,
                                           str(installed_core))
        self.assertEqual(installed_query.returncode, 0,
                         installed_query.stdout + installed_query.stderr)
        installed_identity = json.loads(installed_query.stdout)["version"]
        self.assertEqual(installed_identity, expected_new_identity,
                         "the interrupted install must expose the new source identity")
        self.assertNotEqual(installed_identity, previous_identity)

        with self.assertRaisesRegex(AssertionError, "installed info does not match"):
            self._assert_installed_consumer_matches(prefix)
        installed_info = next(prefix.rglob("glueyneo_libretro.info"))
        self.assertEqual(installed_info.read_bytes(), previous_info,
                         "interruption before info copy must not expose a new info generation")

        (self.build / "cmake_install.cmake").write_text(original_install_script,
                                                        encoding="utf-8")
        result = self._install(prefix)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self._assert_installed_consumer_matches(prefix)
        self.assertIn(current, (self.build / "generated/glueyneo_build_identity.h").read_text())

    def test_clean_retry_matches_runtime_and_info(self) -> None:
        initial = self.init_repository()
        self.assert_configures()
        self.build_core()
        previous_info = (self.build / "generated/glueyneo_libretro.info").read_text()
        current = self._bump_manifest_and_commit()
        self.assert_configures()
        self.build_core()
        self.assert_core_identity(current)
        self._assert_pair_consistent(self.build)

        header = self.build / "generated/glueyneo_build_identity.h"
        info = self.build / "generated/glueyneo_libretro.info"
        original_info = info.read_text(encoding="utf-8")
        try:
            info.write_text('display_version = "', encoding="utf-8")
            with self.assertRaises(AssertionError):
                self._assert_pair_consistent(self.build)
            info.write_text(previous_info, encoding="utf-8")
            with self.assertRaises(AssertionError):
                self._assert_pair_consistent(self.build)
        finally:
            info.write_text(original_info, encoding="utf-8")
        unchanged_mtime = header.stat().st_mtime_ns
        output = self.build_core()
        self.assertEqual(header.stat().st_mtime_ns, unchanged_mtime)
        self.assertIn("no work to do", output)
        self.assertNotIn("Re-running CMake", output)
        self.assertNotEqual(initial, current)


if __name__ == "__main__":
    unittest.main(verbosity=2)
