from __future__ import annotations

import argparse
import copy
import contextlib
import hashlib
import io
import json
import os
import plistlib
import re
import signal
import struct
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
import zlib
import zipfile
from unittest import mock

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

import retroarch_smoke as smoke


def active_png_fixture(marker=b"", *, compressed=None, width=320, height=224):
    def chunk(kind,body):
        return struct.pack(">I",len(body))+kind+body+struct.pack(">I",zlib.crc32(kind+body)&0xffffffff)
    if compressed is None:
        compressed=zlib.compress(bytes(height*(width*3+1)))
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,2,0,0,0))+
            (chunk(b"tEXt",b"fixture\x00"+marker) if marker else b"")+chunk(b"IDAT",compressed)+chunk(b"IEND",b""))


class PrivateContinuationCatalogTests(unittest.TestCase):
    @staticmethod
    def fixture(root):
        root = root.resolve()
        source = root / "glueyneo_libretro_observed.dylib"
        source.write_bytes(b"synthetic pinned observed core")
        work = root / "work"
        work.mkdir(mode=0o700)
        saves = work / "savefiles"
        saves.mkdir(mode=0o700)
        digest = smoke.sha256(source)
        config, _ = smoke._continuation_work_tree(
            work, saves, catalog_core=source, catalog_core_sha256=digest)
        return source, digest, work, config

    def test_factory_catalog_is_bound_before_digest_and_owner_launch(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, digest, work, config = self.fixture(Path(temporary))
            core = work / "cores/glueyneo_libretro.dylib"
            info = work / "info/glueyneo_libretro.info"
            self.assertEqual(core.read_bytes(), source.read_bytes())
            self.assertEqual(smoke.sha256(core), digest)
            self.assertIn('systemid = "neogeo"\n', info.read_text())
            self.assertNotIn("display_version", info.read_text())
            self.assertNotIn("supported_extensions", info.read_text())
            tracked = (REPOSITORY_ROOT / "src/libretro/glueyneo_libretro.info").read_text()
            self.assertTrue(all(line in tracked.splitlines() for line in info.read_text().splitlines()))
            for path in (work / "cores", work / "info", core, info):
                self.assertEqual(path.stat().st_mode & 0o077, 0)
            self.assertIn(f'libretro_directory = "{work / "cores"}"', config.read_text())
            self.assertIn(f'libretro_info_path = "{work / "info"}"', config.read_text())
            self.assertIn('video_vsync = "true"', config.read_text())
            baseline = smoke.effective_frontend_configuration_sha256(config, work)
            other = work.parent / "other"
            other.mkdir(mode=0o700)
            (other / "savefiles").mkdir(mode=0o700)
            other_config, _ = smoke._continuation_work_tree(
                other, other / "savefiles", catalog_core=source, catalog_core_sha256=digest)
            self.assertEqual(baseline, smoke.effective_frontend_configuration_sha256(other_config, other))
            self.assertEqual(self.start_at_launch_seam(source, digest, work, config), core)

    def test_catalog_path_check_handles_absent_posix_uid_api_without_a_platform_claim(self):
        # Offline API fallback only: these are the current host's real private
        # modes, not evidence of Windows ACLs or actual frontend support.
        with tempfile.TemporaryDirectory() as temporary:
            source, digest, work, config = self.fixture(Path(temporary))
            with mock.patch.object(smoke.os, "getuid", create=True):
                del smoke.os.getuid
                self.assertEqual(smoke._validate_private_continuation_catalog(config, digest),
                                 work / "cores/glueyneo_libretro.dylib")

    def start_at_launch_seam(self, source, digest, work, config):
        executable, core, content, witness = (work / name for name in
                                             ("retroarch", "ordinary", "content", "witness"))
        for path in (executable, core, content, witness):
            path.write_bytes(path.name.encode())
        identity = {"retroarch_executable_sha256": smoke.sha256(executable),
                    "core_sha256": smoke.sha256(core)}
        owner = smoke.OwnedContinuationFrontend(
            argparse.Namespace(timeout=5), executable=executable, content=content,
            observed_core=source, observed_digest=digest, identity=identity,
            config=config, log=work / "retroarch.log", process_log=work / "output.log",
            witness=witness, witness_digest=smoke.sha256(witness),
            content_digest=smoke.sha256(content), core=core, failure_root=work,
            process_local=True, catalog_required=True)
        class ReachedLaunch(Exception):
            pass
        launched = []
        def stop_before_launch(argv, **_kwargs):
            launched.append(argv)
            raise ReachedLaunch()
        with mock.patch.object(smoke, "refuse_stacked_launch"), \
                mock.patch.object(smoke, "validate_inputs", return_value=(executable, core, content, identity)), \
                mock.patch.object(smoke, "crash_report_snapshot", return_value=set()), \
                mock.patch.object(smoke, "launch_window", contextlib.nullcontext), \
                mock.patch.object(smoke.subprocess, "Popen", side_effect=stop_before_launch):
            try:
                owner.start()
            except ReachedLaunch:
                return Path(launched[0][launched[0].index("-L") + 1])
        self.fail("offline startup did not reach the launch seam")

    def test_owner_rejects_missing_corrupt_or_redirected_catalog_before_launch(self):
        mutations = ("missing-core", "corrupt-core", "empty-core", "missing-info", "empty-info",
                     "empty-systemid", "wrong-systemid", "stale-version", "extra-core",
                     "extra-info", "core-symlink", "info-symlink", "cores-symlink",
                     "info-dir-symlink", "core-mode", "info-mode", "cores-mode", "info-dir-mode",
                     "config-core-redirect", "config-info-redirect", "config-omitted", "source-change",
                     "config-mode", "config-symlink", "source-symlink", "info-cache")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temporary:
                source, digest, work, config = self.fixture(Path(temporary))
                core, info = work / "cores/glueyneo_libretro.dylib", work / "info/glueyneo_libretro.info"
                if mutation.startswith("missing-"):
                    (core if mutation.endswith("core") else info).unlink()
                elif mutation in ("corrupt-core", "empty-core"):
                    core.write_bytes(b"corrupt" if mutation == "corrupt-core" else b"")
                elif mutation == "empty-info":
                    info.write_bytes(b"")
                elif mutation in ("empty-systemid", "wrong-systemid"):
                    info.write_text(info.read_text().replace('"neogeo"', '""' if mutation == "empty-systemid" else '"other"'))
                elif mutation == "stale-version":
                    with info.open("a") as stream:
                        stream.write('display_version = "stale"\n')
                elif mutation.startswith("extra-"):
                    (core.parent if mutation == "extra-core" else info.parent).joinpath("unrelated").write_bytes(b"extra")
                elif mutation.endswith("symlink"):
                    target = {"core-symlink": core, "info-symlink": info,
                              "cores-symlink": core.parent, "info-dir-symlink": info.parent,
                              "config-symlink": config, "source-symlink": source}[mutation]
                    moved = work / (target.name + ".moved")
                    target.rename(moved)
                    target.symlink_to(moved, target_is_directory=moved.is_dir())
                elif mutation.endswith("mode"):
                    target = {"core-mode": core, "info-mode": info,
                              "cores-mode": core.parent, "info-dir-mode": info.parent,
                              "config-mode": config}[mutation]
                    target.chmod(0o755 if target.is_dir() else 0o644)
                elif mutation.startswith("config-"):
                    text = config.read_text()
                    if mutation == "config-omitted":
                        text = "\n".join(line for line in text.splitlines() if not line.startswith("libretro_")) + "\n"
                    else:
                        path = core.parent if mutation == "config-core-redirect" else info.parent
                        text = text.replace(str(path), str(work.parent))
                    config.write_text(text)
                elif mutation == "source-change":
                    source.write_bytes(b"changed source")
                elif mutation == "info-cache":
                    (info.parent / "core_info.cache").write_bytes(b"untrusted cache")
                with self.assertRaises(smoke.SmokeBlocked):
                    self.start_at_launch_seam(source, digest, work, config)

    def test_seed_uses_real_catalog_factory_before_its_owner_starts(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            source = root / "glueyneo_libretro_observed.dylib"
            source.write_bytes(b"synthetic observed seed pin")
            digest = smoke.sha256(source)
            saves = root / "savefiles"
            saves.mkdir(mode=0o700)
            owner = mock.Mock()
            owner.start.side_effect = RuntimeError("offline seed launch seam")
            with mock.patch.object(smoke, "OwnedContinuationFrontend", return_value=owner) as factory:
                with self.assertRaisesRegex(RuntimeError, "offline seed launch seam"):
                    smoke._run_sram_seed_frontend(
                        argparse.Namespace(timeout=5), base=root, run_id="catalog",
                        executable=root / "retroarch", core=root / "ordinary", content=root / "content",
                        observed_core=source, identity={}, observed_digest=digest,
                        witness=root / "witness", witness_digest="b" * 64,
                        content_digest="c" * 64, savefiles=saves)
            kwargs = factory.call_args.kwargs
            self.assertTrue(kwargs["catalog_required"])
            self.assertTrue(kwargs["process_local"])
            self.assertEqual(kwargs["observed_core"], source)
            config = kwargs["config"]
            self.assertEqual(smoke._validate_private_continuation_catalog(config, digest).read_bytes(), source.read_bytes())

    def test_factory_rejects_wrong_source_and_reused_catalog(self):
        for fault in ("missing", "empty", "hash", "symlink", "existing"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary).resolve()
                source = root / "observed.dylib"
                source.write_bytes(b"synthetic pin")
                digest = smoke.sha256(source)
                work = root / "work"
                work.mkdir(mode=0o700)
                (work / "savefiles").mkdir(mode=0o700)
                if fault == "missing":
                    source.unlink()
                elif fault == "empty":
                    source.write_bytes(b"")
                elif fault == "hash":
                    digest = "a" * 64
                elif fault == "symlink":
                    moved = root / "other.dylib"
                    source.rename(moved)
                    source.symlink_to(moved)
                elif fault == "existing":
                    (work / "cores").mkdir(mode=0o700)
                with self.assertRaises((smoke.SmokeBlocked, FileExistsError)):
                    smoke._continuation_work_tree(work, work / "savefiles",
                                                  catalog_core=source, catalog_core_sha256=digest)

    def test_catalog_core_byte_bounds_include_minimum_maximum_and_oversize_neighbor(self):
        for size in (0, 1, 7, 8, 9):
            with self.subTest(size=size), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary).resolve()
                source = root / "observed.dylib"
                source.write_bytes(b"x" * size)
                work = root / "work"
                work.mkdir(mode=0o700)
                (work / "savefiles").mkdir(mode=0o700)
                with mock.patch.object(smoke, "PRIVATE_CONTINUATION_CORE_MAX_BYTES", 8):
                    if size in (0, 9):
                        with self.assertRaises(smoke.SmokeBlocked):
                            smoke._continuation_work_tree(work, work / "savefiles",
                                catalog_core=source, catalog_core_sha256=smoke.sha256(source))
                    else:
                        config, _ = smoke._continuation_work_tree(work, work / "savefiles",
                            catalog_core=source, catalog_core_sha256=smoke.sha256(source))
                        self.assertEqual(smoke._validate_private_continuation_catalog(
                            config, smoke.sha256(source)).stat().st_size, size)

    def test_clean_quit_rechecks_catalog_and_only_allows_bounded_private_cache_outputs(self):
        mutations = ("clean", "cache", "refresh", "core", "info", "redirect",
                     "other", "cache-symlink", "cache-mode", "cache-oversize")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temporary:
                source, digest, work, config = self.fixture(Path(temporary))
                core, info = work / "cores/glueyneo_libretro.dylib", work / "info/glueyneo_libretro.info"
                if mutation.startswith("cache") or mutation == "refresh":
                    cache = info.parent / ("core_info.refresh" if mutation == "refresh" else "core_info.cache")
                    smoke.write_private_bytes(cache, b"" if mutation == "refresh" else b"cache", 8)
                    if mutation == "cache-symlink":
                        cache.unlink()
                        cache.symlink_to(info)
                    elif mutation == "cache-mode":
                        cache.chmod(0o644)
                    elif mutation == "cache-oversize":
                        cache.write_bytes(b"x" * (1024 * 1024 + 1))
                elif mutation == "core":
                    core.write_bytes(b"changed core")
                elif mutation == "info":
                    info.write_bytes(b"changed info")
                elif mutation == "redirect":
                    config.write_text(config.read_text().replace(str(info.parent), str(work)))
                elif mutation == "other":
                    (info.parent / "other").write_bytes(b"other")
                owner = object.__new__(smoke.OwnedContinuationFrontend)
                owner.process = mock.Mock(stdin=io.BytesIO())
                owner.identity = {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
                owner.config, owner.observed_digest, owner.catalog_required = config, digest, True
                with mock.patch.object(owner, "send"), \
                        mock.patch.object(smoke, "reap_frontend", return_value=0), \
                        mock.patch.object(smoke, "running_retroarch_pids", return_value=set()):
                    if mutation in ("clean", "cache", "refresh"):
                        self.assertEqual(owner.quit(1), 0)
                    else:
                        with self.assertRaises(smoke.SmokeBlocked):
                            owner.quit(1)


class ContinuationCleanupInterruptionTests(unittest.TestCase):
    """Exercise the real owner and reporting path without children or OS signals."""

    def run_cleanup_case(self, boundary, signum=signal.SIGTERM, *, cli=True):
        events, handlers, owners, escaped, interruptions = [], {}, [], [], []
        original = smoke.SmokeBlocked("input", "synthetic original readiness failure")
        cleanup_failure = smoke.SmokeBlocked("input", "synthetic cleanup liveness failure")
        real_cleanup = smoke.OwnedContinuationFrontend.cleanup
        real_run = smoke.run_private_state
        real_preserve = smoke.preserve_continuation_failure_log
        real_read = smoke.read_frontend_log
        reads = 0
        fired = False

        def forbidden(*_args, **_kwargs):
            self.fail("fake cleanup must not launch, deliver signals or inspect OS children")

        def interrupt():
            nonlocal fired
            self.assertFalse(fired)
            fired = True
            events.append("first-handler")
            try:
                handlers[signum](signum, None)
            except smoke.SmokeBlocked as error:
                interruptions.append(error)
                raise

        class Stream(io.BytesIO):
            def close(stream):
                if boundary in {"final-close", "finish-close"} and not fired:
                    interrupt()
                if fired:
                    self.assertEqual(handlers[signum], signal.SIG_IGN)
                    events.append("second-signal-ignored")
                events.append("stdin-close")
                super().close()

        class Process:
            pid = 424242
            returncode = None
            alive = True
            exit_status = -9
            stdin = Stream()

            def poll(process):
                forbidden()

            def wait(process, timeout=None):
                self.assertFalse(process.alive)
                if boundary in {"reap", "finish-reap"} and not fired:
                    interrupt()
                events.append("reap-original")
                process.returncode = process.exit_status
                return process.returncode

        process = Process()
        # Failed baseline/mutant assertions must not defer an injected close
        # until BytesIO finalization, outside the fake handler patch lifetime.
        self.addCleanup(io.BytesIO.close, process.stdin)

        def start(owner):
            owners.append(owner)
            owner.process = process
            owner.deadline = 120.0
            owner.config_digest = "a" * 64
            return owner

        def cleanup(owner, *, preserve=True):
            events.append("cleanup")
            return real_cleanup(owner, preserve=preserve)

        def ready(_owner, _invocation):
            if boundary == "already-interrupted":
                interrupt()
            raise original

        def exited(child):
            nonlocal reads
            self.assertIs(child, process)
            reads += 1
            if (boundary.startswith("finish-") or boundary == "capture-gap") and reads == 1:
                raise cleanup_failure
            if ((boundary == "initial-liveness" and reads == 1) or
                    (boundary == "fallback-liveness" and reads == 2)):
                interrupt()
            return not child.alive

        def send(child, command):
            self.assertIs(child, process)
            self.assertEqual(command, "QUIT")
            events.append("QUIT")
            if boundary == "clean":
                child.alive = False
                child.exit_status = 0
                return
            if boundary == "QUIT" and not fired:
                interrupt()
            raise smoke.SmokeBlocked("unload", "synthetic QUIT unavailable")

        def killpg(pid, sent):
            self.assertEqual((pid, sent), (process.pid, signal.SIGKILL))
            self.assertIsNone(process.returncode, "never signal a reaped leader's group")
            if boundary in {"sweep", "finish-sweep"} and not fired:
                interrupt()
            if fired:
                # Simulate delivery using the installed disposition. The first
                # handler has already ignored every subsequent termination signal.
                self.assertTrue(all(handlers[s] == signal.SIG_IGN for s in
                                     (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)))
                events.append("second-signal-ignored")
            events.append("sweep-original")
            process.alive = False

        def read_log(path):
            caller = sys._getframe(1)
            while caller is not None and caller.f_code is not real_preserve.__code__:
                caller = caller.f_back
            if (boundary == "preserve-body" and not fired and
                    caller is not None and
                    caller.f_back.f_code.co_name == "_fallback_cleanup"):
                interrupt()
            return real_read(path)

        def trace(frame, event, _arg):
            if (boundary == "capture-gap" and not fired and event == "line" and
                    frame.f_code is real_cleanup.__code__ and
                    frame.f_locals.get("error") is cleanup_failure):
                interrupt()
            if (boundary == "preserve-entry" and not fired and event == "call" and
                    frame.f_code is real_preserve.__code__ and
                    frame.f_back.f_code.co_name == "_fallback_cleanup"):
                interrupt()
            return trace

        def observe(args):
            try:
                return real_run(args)
            except smoke.SmokeBlocked as error:
                escaped.append(error)
                raise

        with tempfile.TemporaryDirectory() as temporary, contextlib.ExitStack() as stack:
            root = Path(temporary)
            report, path = root / "report.json", root / "synthetic-input"
            identity = {"core_sha256": "c" * 64,
                        "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            output = io.StringIO()
            patches = [
                mock.patch.object(smoke.subprocess, "Popen", side_effect=forbidden),
                mock.patch.object(smoke.os, "kill", side_effect=forbidden),
                mock.patch.object(smoke.os, "waitid", side_effect=forbidden),
                mock.patch.object(smoke.os, "killpg", side_effect=killpg),
                mock.patch.object(smoke.signal, "signal", side_effect=
                                  lambda s, h: handlers.__setitem__(s, h)),
                mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
                mock.patch.object(smoke, "private_public_state_workspace", return_value=(root, report)),
                mock.patch.object(smoke, "_private_state_scene", return_value={"capture_frame": 1, "masks": [0] * 6}),
                mock.patch.object(smoke, "_continuation_identity", return_value=
                                  (path, path, path, path, identity, "o" * 64, "w" * 64, "d" * 64)),
                mock.patch.object(smoke, "_validate_private_state_content_binding"),
                mock.patch.object(smoke, "refuse_stacked_launch"),
                mock.patch.object(smoke, "_run_private_state_production_control", return_value=
                                  {"frontend_unloaded": True, "identity": identity}),
                mock.patch.object(smoke, "_continuation_work_tree", return_value=(root / "synthetic.cfg", None)),
                mock.patch.object(smoke, "effective_frontend_configuration_sha256", return_value="a" * 64),
                mock.patch.object(smoke, "write_private_bsv_replay", return_value={"sha256": "b" * 64}),
                mock.patch.object(smoke, "_read_owned_process_start", return_value="synthetic-start"),
                mock.patch.object(smoke, "_exited_unreaped", side_effect=exited),
                mock.patch.object(smoke, "send_frontend_stdin_command", side_effect=send),
                mock.patch.object(smoke, "read_frontend_log", side_effect=read_log),
                mock.patch.object(smoke.OwnedContinuationFrontend, "start", start),
                mock.patch.object(smoke.OwnedContinuationFrontend, "ready", ready),
                mock.patch.object(smoke.OwnedContinuationFrontend, "cleanup", cleanup),
                mock.patch.object(smoke, "run_private_state", side_effect=observe),
            ]
            for patch in patches:
                stack.enter_context(patch)
            old_trace = sys.gettrace()
            try:
                sys.settrace(trace)
                if cli:
                    argv = ["retroarch_smoke.py", "--retroarch", str(path), "--core", str(path),
                            "--content", str(path), "--observed-core", str(path),
                            "--witness", str(path), "--report", str(report),
                            "--continuation-route", "private-state", "--timeout", "1"]
                    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(output):
                        self.assertEqual(smoke.main(), 1)
                    self.assertEqual(len(escaped), 1)
                    expected = interruptions[0] if boundary == "already-interrupted" else original
                    self.assertIs(escaped[0], expected)
                    result = json.loads(report.read_text())
                    self.assertEqual(result["stage"], expected.stage)
                    self.assertEqual(result["reason"], str(expected))
                    self.assertEqual(result["status"], "blocked_or_unknown")
                    self.assertEqual(json.loads(output.getvalue())["status"], "blocked_or_unknown")
                    owner = owners[0]
                else:
                    smoke.install_signal_cleanup()
                    owner = smoke.OwnedContinuationFrontend(
                        argparse.Namespace(timeout=1), executable=path, content=path,
                        observed_core=path, identity=identity, config=path, log=path,
                        process_log=path, observed_digest="o" * 64, witness=path,
                        witness_digest="w" * 64, content_digest="d" * 64,
                        core=path, failure_root=root, process_local=True)
                    owner.process = process
                    if boundary == "clean":
                        real_cleanup(owner)
                    else:
                        with self.assertRaises(smoke.SmokeBlocked) as raised:
                            real_cleanup(owner)
                        self.assertEqual(len(interruptions), 1)
                        expected = cleanup_failure if boundary.startswith("finish-") else interruptions[0]
                        self.assertIs(raised.exception, expected)
                        self.assertEqual(raised.exception.stage, expected.stage)
            finally:
                sys.settrace(old_trace)
            self.assertIs(owner.process, process)
            self.assertFalse(process.alive)
            self.assertTrue(process.stdin.closed)
            self.assertEqual(process.returncode, 0 if boundary == "clean" else -9)
            self.assertEqual(owner.exit_code, process.returncode)
            self.assertFalse(process._glueyneo_cleanup_command_allowed)
            self.assertIn("sweep-original", events)
            self.assertIn("reap-original", events)
            if cli:
                self.assertEqual(events.count("cleanup"), 1)
            if boundary not in {"baseline", "clean"}:
                self.assertTrue(fired)
                self.assertIn("second-signal-ignored", events)

    def test_real_cli_cleanup_retains_original_failure_after_first_handler(self):
        for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            for boundary in ("initial-liveness", "preserve-entry", "fallback-liveness",
                             "preserve-body", "QUIT", "final-close", "sweep", "reap",
                             "finish-close", "finish-sweep", "finish-reap", "capture-gap"):
                with self.subTest(signum=signum, boundary=boundary):
                    self.run_cleanup_case(boundary, signum)

    def test_cleanup_itself_rethrows_exact_interruption_after_teardown(self):
        for boundary in ("initial-liveness", "preserve-entry", "fallback-liveness",
                         "preserve-body", "QUIT", "final-close", "sweep", "reap",
                         "finish-close", "finish-sweep", "finish-reap"):
            with self.subTest(boundary=boundary):
                self.run_cleanup_case(boundary, cli=False)

    def test_normal_failed_and_clean_owner_baselines_still_reap(self):
        self.run_cleanup_case("baseline")
        self.run_cleanup_case("clean", cli=False)

    def test_real_cli_preserves_an_already_interrupted_failure(self):
        for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            with self.subTest(signum=signum):
                self.run_cleanup_case("already-interrupted", signum)

    def test_already_reaped_owner_closes_stdin_without_signalling_its_group(self):
        process = mock.Mock(pid=424242, returncode=0, stdin=io.BytesIO())
        owner = object.__new__(smoke.OwnedContinuationFrontend)
        owner.process, owner.exit_code = process, None
        with mock.patch.object(smoke.os, "killpg", side_effect=AssertionError("reaped group")):
            owner.cleanup()
        self.assertTrue(process.stdin.closed)
        self.assertEqual(owner.exit_code, 0)
        self.assertFalse(process._glueyneo_cleanup_command_allowed)


class ActivePNGSnapshotTests(unittest.TestCase):
    def test_complete_active_png_snapshot_is_unique_and_immutable(self):
        snapshot=getattr(smoke,"snapshot_active_scene_png",None)
        self.assertTrue(callable(snapshot),"active capture requires immutable validated owned bytes")
        with tempfile.TemporaryDirectory() as temporary:
            producer=Path(temporary)/"producer.png"
            original=active_png_fixture(b"first")
            producer.write_bytes(original)
            first,digest=snapshot(producer,{})
            producer.write_bytes(active_png_fixture(b"second"))
            second,_=snapshot(producer,{})
            self.assertNotEqual(first,producer)
            self.assertNotEqual(first,second)
            self.assertEqual(first.read_bytes(),original)
            self.assertEqual(smoke.sha256(first),digest)
            self.assertTrue(producer.exists())


class PrivateFirstFaultDiagnosticBuildTests(unittest.TestCase):
    def test_first_fault_logger_is_enabled_only_by_private_input_observations(self):
        cmake = (REPOSITORY_ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
        target = cmake.split(
            "add_library(glueyneo_libretro SHARED src/libretro/libretro_core.c)",
            1,
        )[1].split("set_target_properties(glueyneo_libretro PROPERTIES", 1)[0]

        self.assertIn(
            "$<$<BOOL:${GLUEYNEO_MVS_INPUT_OBSERVATIONS}>:"
            "GLUEYNEO_PRIVATE_FIRST_FAULT_DIAGNOSTIC>",
            target,
            "the Phase08 observation core must log its first guest fault",
        )


class Phase08RecoveryLifecycleTests(unittest.TestCase):
    @staticmethod
    def _fixture(root: Path, *, fault: str | None = None,
                 process_local_input: bool = False, bind_configuration: bool = False,
                 allow_foreground_activation: bool = False):
        from contextlib import nullcontext
        from tools.mvs import qualify_local_boot as q

        game, bios, core = root / "selected.zip", root / "neogeo.zip", root / "core.dylib"
        with zipfile.ZipFile(game, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("roms/p1.bin", b"public synthetic selected game")
        with zipfile.ZipFile(bios, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("sm1.sm1", b"public synthetic SM1")
            archive.writestr("mainbios.bin", b"public synthetic main BIOS")
            archive.writestr("000-lo.lo", b"public synthetic zoom")
        core.write_bytes(b"public synthetic pinned core")
        progress, scratch, captures, report = (
            root / name for name in ("progress", "scratch", "captures", "report"))
        for directory in (progress, scratch, captures, report):
            directory.mkdir()
        core_identity = {"path": str(core.resolve()), "sha256": smoke.sha256(core)}
        app_identity = {
            "retroarch_version": smoke.EXPECTED_VERSION,
            "retroarch_executable_sha256": "5" * 64,
            "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER,
            "core_sha256": core_identity["sha256"],
        }
        base_configuration = {"effective_sha256": "6" * 64}
        if bind_configuration:
            reference = root / "reference"
            work, screenshots, system = (reference / name for name in ("work", "captures", "system"))
            for directory in (work, screenshots, system, work / "savestates"):
                directory.mkdir(parents=True, exist_ok=True)
            config = smoke.write_frontend_config(
                work, screenshots, direct_log=True, system_directory=system,
                savestates=work / "savestates", process_local_input=True)
            with config.open("a") as stream:
                stream.write('config_save_on_exit = "false"\n')
            base_configuration = q._frontend_configuration_identity(
                config.read_text(), work_directory=work, capture_directory=screenshots,
                system_directory=system, process_local_input=True)
            assert isinstance(base_configuration, str)
        processes = []
        events = []
        current_pid = [None]
        clock = [1_000_000]
        monotonic = [0.0]
        child_starts = {}
        foreground_override = [fault == "foreground_mismatch"]

        class FakeProcess:
            def __init__(self, pid):
                self.pid = pid
                self.returncode = None
                self.terminated = False
                self.wait_calls = 0

            def poll(self):
                return self.returncode

            def wait(self, timeout=None):
                self.wait_calls += 1
                self.returncode = 0
                return self.returncode

            def terminate(self):
                self.terminated = True
                self.returncode = 0

            def kill(self):
                self.returncode = -9

        def write_video_records(descriptor):
            payload = (b"glueyneo: mvs B 0 0 0 0\n"
                       b"glueyneo: mvs S 1 0 0 0\n"
                       b"glueyneo: mvs V 2 0 1 100\n"
                       b"glueyneo: mvs V 3 0 2 200\n")
            file_descriptor = descriptor if type(descriptor) is int else descriptor.fileno()
            os.write(file_descriptor, payload)

        def popen(command, *, stdout=None, stderr=None, start_new_session=False, **_kwargs):
            ordinal = len(processes)
            pid = 730 + ordinal
            if fault == "retry_spawn" and ordinal == 1:
                raise OSError("synthetic retry spawn failure")
            process = FakeProcess(pid)
            process.stdin_setting = _kwargs.get("stdin")
            current_pid[0] = pid
            child_starts[pid] = f"owned-start-{pid}"
            processes.append(process)
            events.append(("spawn", pid, tuple(map(str, command))))
            if ordinal == 1 and fault != "retry_no_video":
                write_video_records(stderr)
            elif ordinal == 0 and fault == "no_failed_child_records":
                write_video_records(stderr)
            return process

        def read_start(pid):
            if fault == "start_identity" and pid == 730:
                return None
            return child_starts.get(pid)

        def capture(pid, destination):
            destination.write_bytes(active_png_fixture(
                b"owned synthetic frontend window", width=800, height=600))
            owner = pid + 99 if fault == "foreign_window" else pid
            events.append(("capture", pid, owner))
            return {"owner_pid": owner, "window_id": 42}

        recognition_calls = []
        def recognize(_path):
            recognition_calls.append(_path)
            if fault == "ocr_error":
                raise OSError("synthetic OCR failure")
            if fault == "notification_late" and len(recognition_calls) == 1:
                return "notification_not_observed"
            return "notification_not_observed" if fault == "wrong_notification" else "missing_sm1_visible"

        def reap(process, _timeout):
            if fault == "cleanup_first" and process.wait_calls == 0:
                raise OSError("synthetic cleanup failure")
            result = process.wait()
            events.append(("reap", process.pid, result))
            return result

        def release(process):
            events.append(("release", process.pid))
            if fault == "release" and process.pid == 730:
                raise OSError("synthetic neutral release failure")

        def kill_group(process):
            events.append(("kill-owned", process.pid))
            process.kill()

        def activate_owned(process):
            events.append(("activate-pid", process.pid))
            if fault == "activation_failed":
                return False
            current_pid[0] = process.pid
            foreground_override[0] = False
            return True

        host = {
            "popen": popen,
            "launch_window": nullcontext,
            "validate_inputs": lambda args: (
                Path("/Applications/RetroArch.app/Contents/MacOS/RetroArch"),
                core, Path(args.content),
                {**app_identity, "content_route": "zip", "content_kind": "selected-mvs"}),
            "clock_ns": lambda: clock.__setitem__(0, clock[0] + 10) or clock[0],
            "monotonic": lambda: monotonic.__setitem__(0, monotonic[0] +
                (121.0 if fault == "timeout" and monotonic[0] > 0 else 0.001)) or monotonic[0],
            "sleep": lambda seconds: monotonic.__setitem__(0, monotonic[0] + seconds),
            "read_process_start": read_start,
            "frontmost_pid": lambda: (current_pid[0] + 999
                                       if foreground_override[0] else current_pid[0]),
            "capture_window": capture,
            "recognize": recognize,
            "activate_owned_frontend_pid": activate_owned,
            "preflight_keyboard_posting": lambda **_kwargs: None,
            "post_key_transition": lambda *_args, **_kwargs: None,
            "release_neutral_input": release,
            "terminate_frontend": lambda process: process.terminate(),
            "reap_frontend": reap,
            "kill_launched_group": kill_group,
        }
        factory = getattr(smoke, "create_phase08_recovery_services", None)
        if not callable(factory):
            return None, (game, bios, core, progress, scratch, captures, report), processes, events
        factory_arguments = {
            "core": core_identity,
            "frontend_identity": app_identity,
            "configuration_identity": base_configuration,
            "report_directory": report,
            "host_services": host,
            "process_local_input": process_local_input,
        }
        if allow_foreground_activation:
            factory_arguments["allow_foreground_activation"] = True
        services = factory(**factory_arguments)
        identity_context = {
            "input_identity": {"game_zip_sha256": smoke.sha256(game),
                               "bios_zip_sha256": smoke.sha256(bios)},
            "code_identity": {"frontend_sources": {"core_sha256": core_identity["sha256"]},
                              "importer": {"scope": "production", "sha256": "7" * 64}},
            "frontend_identity": app_identity,
            "configuration_identity": base_configuration,
        }
        # Synthetic PID fixtures are not waitable OS children. Model the real
        # launcher's WNOWAIT result explicitly as still running for observation.
        with mock.patch.object(smoke, "_exited_unreaped", return_value=False):
            result = smoke.run_phase08_zip_recovery_sequence(
                run_nonce="a" * 32, game_zip=game, accepted_bios_zip=bios,
                progress_directory=progress, scratch_directory=scratch,
                capture_root=captures, identity_context=identity_context, services=services)
        with mock.patch.object(q, "ignored", return_value=True):
            outcome = q._phase08_zip_recovery_observation(result)
        return (result, outcome), (game, bios, core, progress, scratch, captures, report), processes, events

    @staticmethod
    def _cleanup_owner(root: Path, host: dict[str, object]):
        report = root / "report"
        report.mkdir()
        config = root / "retroarch.cfg"
        config.write_text("owned recovery config\n", encoding="utf-8")
        process = mock.Mock(pid=7321, returncode=None)
        owner = smoke.OwnedPhase08RecoveryFrontend(
            core={}, frontend_identity={}, configuration_identity={},
            report_directory=report, host_services=host)
        owner.owned[id(process)] = {
            "process": process, "pid": process.pid, "invocation_id": "a" * 32,
            "config": config, "config_sha256": smoke.sha256(config),
            "sink": None, "stream": None,
        }
        return owner, process

    def test_recovery_owner_reaps_a_child_that_exited_before_cleanup(self):
        with tempfile.TemporaryDirectory() as temporary:
            events = []

            def reap(process, timeout):
                events.append(("reap", process.returncode, timeout))
                process.returncode = 0
                return 0

            owner, process = self._cleanup_owner(
                Path(temporary), {"reap_frontend": reap})
            with mock.patch.object(smoke, "frontend_exited", return_value=True):
                owner.cleanup_child(process)

        self.assertEqual(events, [("reap", None, 2.0)])
        self.assertTrue(owner.owned[id(process)]["cleaned"])

    def test_recovery_owner_does_not_mark_an_unreaped_child_cleaned(self):
        with tempfile.TemporaryDirectory() as temporary:
            owner, process = self._cleanup_owner(
                Path(temporary), {"reap_frontend": lambda _process, _timeout: 0})
            with mock.patch.object(smoke, "frontend_exited", return_value=True):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "remains unreaped"):
                    owner.cleanup_child(process)

        self.assertIsNone(process.returncode)
        self.assertIsNot(owner.owned[id(process)].get("cleaned"), True)

    def test_recovery_owner_reaps_a_child_that_exits_during_termination(self):
        with tempfile.TemporaryDirectory() as temporary:
            events = []
            terminated = [False]
            reap_count = [0]

            def terminate(process):
                events.append("terminate")
                terminated[0] = True

            def reap(process, timeout):
                reap_count[0] += 1
                events.append(("reap", reap_count[0], process.returncode, timeout))
                if reap_count[0] == 1:
                    return None
                process.returncode = 0
                return 0

            def kill_group(process):
                events.append(("kill-group", process.pid))

            owner, process = self._cleanup_owner(Path(temporary), {
                "terminate_frontend": terminate,
                "reap_frontend": reap,
                "kill_launched_group": kill_group,
            })
            with mock.patch.object(smoke, "frontend_exited",
                                   side_effect=lambda _process: terminated[0]):
                with self.assertRaisesRegex(smoke.SmokeBlocked,
                                            "recovery cleanup was interrupted"):
                    owner.cleanup_child(process)

        self.assertEqual(events, [
            "terminate", ("reap", 1, None, 2.0), ("kill-group", process.pid),
            ("reap", 2, None, 2.0),
        ])
        self.assertEqual(process.returncode, 0,
                         "fallback reaping must run even after termination observed exit")
        self.assertFalse(owner.owned[id(process)]["cleaned"],
                         "the first bounded cleanup failure remains recorded")

    def test_process_local_recovery_matches_real_visual_config_digest_with_closed_stdin(self):
        with tempfile.TemporaryDirectory() as temporary:
            (result, outcome), _paths, processes, events = self._fixture(
                Path(temporary), process_local_input=True, bind_configuration=True)
            self.assertEqual(result["status"], "complete")
            self.assertEqual(outcome["outcome"], "pass")
            self.assertEqual(len(processes), 2)
            for process in processes:
                self.assertIs(process.stdin_setting, subprocess.DEVNULL)
                self.assertTrue(process.terminated)
            commands = [event[2] for event in events if event[0] == "spawn"]
            self.assertIn("--load-menu-on-error", commands[0])
            self.assertLess(commands[0].index("--load-menu-on-error"), commands[0].index("-L"))
            self.assertNotIn("--load-menu-on-error", commands[1])
            for event in events:
                if event[0] == "spawn":
                    command = event[2]
                    config = Path(command[command.index("--config") + 1])
                    self.assertIn('stdin_cmd_enable = "true"', config.read_text())
                    self.assertTrue((config.parent / "savestates").is_dir())

    def test_process_local_recovery_requires_a_configuration_digest(self):
        with tempfile.TemporaryDirectory() as temporary:
            for value in ({"effective_sha256": "6" * 64}, [], "short", "g" * 64):
                with self.subTest(value_type=type(value).__name__):
                    with self.assertRaisesRegex(smoke.SmokeBlocked, "configuration"):
                        smoke.create_phase08_recovery_services(
                            core={}, frontend_identity={}, configuration_identity=value,
                            report_directory=Path(temporary), process_local_input=True)

    def test_notification_readiness_retry_preserves_failed_capture_and_deadline(self):
        with tempfile.TemporaryDirectory() as temporary:
            (result, outcome), _paths, processes, _events = self._fixture(
                Path(temporary), fault="notification_late",
                process_local_input=True, bind_configuration=True)
            self.assertEqual(result["status"], "complete")
            self.assertEqual(outcome["outcome"], "pass")
            attempts = result["recovery_observation"]["notification_attempts"]
            self.assertEqual([row["outcome"] for row in attempts], ["fail", "pass"])
            paths = [Path(row["witness"]["capture_path"]) for row in attempts]
            self.assertEqual(len(set(paths)), 2)
            self.assertTrue(all(path.is_file() for path in paths))
            child = result["child_invocations"][0]
            self.assertTrue(all(child["started_at_ns"] <= row["witness"]["captured_at_ns"] <=
                                child["capture_deadline_ns"] for row in attempts))
            self.assertTrue(all(process.returncode is not None for process in processes))

    def test_notification_retry_cannot_accept_images_over_the_shared_capture_budget(self):
        encoded = active_png_fixture(b"owned synthetic frontend window", width=800, height=600)
        with tempfile.TemporaryDirectory() as temporary, \
                mock.patch.object(smoke, "TITLE_CAPTURE_MAX_BYTES", len(encoded) + 1):
            (result, outcome), _paths, _processes, _events = self._fixture(
                Path(temporary), fault="notification_late",
                process_local_input=True, bind_configuration=True)
            self.assertEqual(result["status"], "incomplete")
            self.assertNotEqual(outcome["outcome"], "pass")
            captures = _paths[5]
            self.assertLessEqual(sum(path.stat().st_size for path in captures.rglob("*.png")),
                                 len(encoded) + 1)
            failures = list(captures.rglob("*.oversize.json"))
            self.assertEqual(len(failures), 1)
            self.assertEqual(json.loads(failures[0].read_text())["reason"],
                             "retained_png_budget_exceeded")
            attempts = result["recovery_observation"]["notification_attempts"]
            self.assertEqual(attempts[-1], {
                "outcome": "unknown", "witness": None,
                "reason": "retained_png_budget_exceeded"})
            for row in attempts:
                if row["outcome"] == "pass":
                    capture = Path(row["witness"]["capture_path"])
                    self.assertTrue(capture.is_file())
                    self.assertEqual(smoke.sha256(capture), row["witness"]["capture_sha256"])

    def test_production_two_child_order_and_evidence(self):
        self.assertTrue(callable(getattr(smoke, "create_phase08_recovery_services", None)),
                        "production recovery services are not wired")
        with tempfile.TemporaryDirectory() as temporary:
            (result, outcome), (_game, _bios, _core, _progress, scratch, _captures,
                                _report), processes, events = self._fixture(Path(temporary))
            self.assertEqual(result["status"], "complete")
            self.assertEqual(outcome["notification_outcome"], "pass")
            self.assertEqual(outcome["retry_outcome"], "pass")
            self.assertEqual(outcome["sentinel_outcome"], "pass")
            children = result["child_invocations"]
            self.assertEqual([child["role"] for child in children], ["missing_sm1", "valid_retry"])
            self.assertNotEqual(children[0]["invocation_id"], children[1]["invocation_id"])
            self.assertLess(children[0]["ended_at_ns"], children[1]["started_at_ns"])
            cleanup = result["recovery_observation"]["failed_child_cleanup"]
            self.assertLess(cleanup["completed_at_ns"], children[1]["started_at_ns"])
            self.assertEqual(result["recovery_observation"]["retry"]["video_witness"], {
                "status": "complete", "policy": "adapter_video", "video_sequences": [1, 2]})
            self.assertEqual(len(processes), 2)
            self.assertTrue(all(process.returncode == 0 for process in processes))
            self.assertEqual([event[0] for event in events if event[0] in {"spawn", "reap"}],
                             ["spawn", "reap", "spawn", "reap"])
            scratch_snapshot = result["recovery_observation"]["sentinels"]["scratch_after_recovery"]
            self.assertFalse(any("retroarch" in row["name"].lower() for row in scratch_snapshot))

    def test_recovery_notification_stays_background_by_default(self):
        with tempfile.TemporaryDirectory() as temporary:
            (result, outcome), _paths, _processes, events = self._fixture(
                Path(temporary), fault="foreground_mismatch")
        self.assertEqual(outcome["notification_outcome"], "unknown")
        self.assertEqual(outcome["outcome"], "unknown")
        self.assertFalse(any(event[0] == "activate-pid" for event in events))

    def test_recovery_notification_uses_guarded_activation_only_when_opted_in(self):
        with tempfile.TemporaryDirectory() as temporary:
            (result, outcome), _paths, _processes, events = self._fixture(
                Path(temporary), fault="foreground_mismatch",
                allow_foreground_activation=True)
        self.assertEqual(outcome["notification_outcome"], "pass")
        notification_pid = result["recovery_observation"]["notification"]["pid"]
        self.assertIn(("activate-pid", notification_pid), events)

    def test_timeout_and_fault_reap_only_owned_children(self):
        self.assertTrue(callable(getattr(smoke, "create_phase08_recovery_services", None)),
                        "production recovery services are not wired")
        for fault in ("start_identity", "ocr_error", "retry_spawn", "retry_no_video",
                      "timeout",
                      "release", "cleanup_first"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as temporary:
                (result, _outcome), (_game, _bios, _core, _progress, _scratch,
                                     _captures, _report), processes, events = self._fixture(
                                         Path(temporary), fault=fault)
                self.assertEqual(result["status"], "incomplete")
                self.assertTrue(all(process.returncode is not None for process in processes),
                                f"owned process survived {fault}")
                self.assertFalse(any(event[0] == "kill-owned" and event[1] > 731
                                     for event in events),
                                 "a foreign or unregistered process must never be cleaned")

    def test_stale_or_foreign_child_and_missing_records_refused(self):
        from tools.mvs import qualify_local_boot as q
        self.assertTrue(callable(getattr(smoke, "create_phase08_recovery_services", None)),
                        "production recovery services are not wired")
        for fault in ("foreign_window", "wrong_notification", "no_failed_child_records"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as temporary:
                (result, outcome), (_game, _bios, _core, _progress, _scratch,
                                    _captures, _report), processes, _events = self._fixture(
                                        Path(temporary), fault=fault)
                self.assertNotEqual(outcome["notification_outcome"], "pass")
                self.assertNotEqual(outcome["outcome"], "pass")
                self.assertTrue(all(process.returncode is not None for process in processes))
                forged = dict(result, child_invocations=[*result["child_invocations"],
                    dict(result["child_invocations"][0])])
                forged["recovery_observation"] = dict(
                    result["recovery_observation"], child_invocations=forged["child_invocations"])
                with mock.patch.object(q, "ignored", return_value=True):
                    self.assertNotEqual(q._phase08_zip_recovery_observation(forged)["outcome"], "pass")

    def test_failed_retry_and_changed_sentinels_remain_incomplete(self):
        from tools.mvs import qualify_local_boot as q
        self.assertTrue(callable(getattr(smoke, "create_phase08_recovery_services", None)),
                        "production recovery services are not wired")
        for fault in ("retry_spawn", "retry_no_video"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as temporary:
                (result, outcome), (_game, _bios, _core, _progress, _scratch,
                                    _captures, _report), _processes, _events = self._fixture(
                                        Path(temporary), fault=fault)
                self.assertEqual(result["status"], "incomplete")
                self.assertNotEqual(outcome["retry_outcome"], "pass")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (result, outcome), (game, _bios, _core, _progress, _scratch,
                                _captures, _report), _processes, _events = self._fixture(root)
            self.assertEqual(result["status"], "complete")
            game.write_bytes(b"changed after the owned recovery run")
            with mock.patch("tools.mvs.qualify_local_boot.ignored", return_value=True):
                self.assertNotEqual(q._phase08_zip_recovery_observation(result)["outcome"], "pass")


class Phase08RecoveryObservationTests(unittest.TestCase):
    def test_native_window_capture_removes_oversized_output_and_retains_failure(self):
        for timed_out in (False, True):
            with self.subTest(timed_out=timed_out), tempfile.TemporaryDirectory() as temporary:
                destination = Path(temporary) / "capture.png"
                def execute(command, **kwargs):
                    if command[0] == smoke.TITLE_OCR_EXECUTABLE:
                        return subprocess.CompletedProcess(command, 0, "812 42\n", "")
                    destination.write_bytes(b"x" * 65)
                    if timed_out:
                        raise subprocess.TimeoutExpired(command, 1)
                    return subprocess.CompletedProcess(command, 0, "", "")
                with mock.patch.object(smoke.sys, "platform", "darwin"), \
                        mock.patch.object(smoke, "TITLE_CAPTURE_MAX_BYTES", 64):
                    self.assertIsNone(smoke._capture_owned_frontend_window(
                        mock.Mock(pid=812), destination, execute=execute))
                self.assertFalse(destination.exists())
                failure = destination.with_name("capture.png.oversize.json")
                self.assertEqual(json.loads(failure.read_text()), {
                    "status": "capture_rejected", "reason": "retained_png_budget_exceeded",
                    "observed_bytes": 65, "allowed_bytes": 64})
                self.assertEqual(failure.stat().st_mode & 0o777, 0o600)

    def test_native_window_capture_uses_only_selected_owner_and_keeps_bounds(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "capture.png"
            process = mock.Mock(pid=812)
            calls = []
            def execute(command, **kwargs):
                calls.append((command, kwargs))
                if command[0] == smoke.TITLE_OCR_EXECUTABLE:
                    return subprocess.CompletedProcess(command, 0, "812 42\n", "")
                destination.write_bytes(active_png_fixture(width=640, height=480))
                return subprocess.CompletedProcess(command, 0, "", "")
            with mock.patch.object(smoke.sys, "platform", "darwin"):
                self.assertEqual(smoke._capture_owned_frontend_window(
                    process, destination, execute=execute), {"owner_pid": 812, "window_id": 42})
            self.assertEqual(calls[1][0], ["/usr/sbin/screencapture", "-x", "-o", "-t", "png",
                                         "-l42", str(destination)])
            self.assertGreater(calls[1][1]["timeout"], 0)
            self.assertLessEqual(calls[1][1]["timeout"], 12)
            for output in ("999 42\n", "812 0\n", "not an owner\n"):
                destination.unlink()
                run = mock.Mock(return_value=subprocess.CompletedProcess([], 0, output, ""))
                with mock.patch.object(smoke.sys, "platform", "darwin"):
                    self.assertIsNone(smoke._capture_owned_frontend_window(
                        process, destination, execute=run))
                run.assert_called_once()
                self.assertFalse(destination.exists())
                destination.write_bytes(b"sentinel")

    @unittest.skipUnless(sys.platform == "darwin" and Path(smoke.TITLE_OCR_EXECUTABLE).is_file(),
                         "native capture helper requires macOS and Swift")
    def test_native_capture_helper_compiles_and_rejects_invalid_pid_without_capture(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "never-created.png"
            environment = dict(smoke.TITLE_OCR_ENVIRONMENT,
                               GLUEYNEO_TARGET_PID="0", GLUEYNEO_WINDOW_CAPTURE=str(destination))
            result = subprocess.run(
                [smoke.TITLE_OCR_EXECUTABLE, "-e", smoke.FRONTEND_WINDOW_CAPTURE_SCRIPT],
                capture_output=True, text=True, check=False, timeout=12, env=environment)
            self.assertEqual(result.returncode, 2, "native helper must compile and hit its invalid-PID guard")
            self.assertFalse(destination.exists())

    @staticmethod
    def _observe(root, *, ocr="missing_sm1_visible", at=150,
                 process_start="owned-start-identity", captured_owner=731,
                 foreground=(731, 731), log_text=""):
        process = type("OwnedProcess", (), {"pid": 731, "poll": lambda self: None})()
        run_nonce = "a" * 32
        invocation_id = "b" * 32
        start = "owned-start-identity"
        end = "owned-start-identity"
        calls = []

        def capture(pid, destination):
            calls.append(("capture", pid, destination))
            destination.write_bytes(active_png_fixture(b"owned frontend window", width=800, height=600))
            return {"owner_pid": captured_owner, "window_id": 42}

        focus_values = iter(foreground)
        def focused_pid():
            return next(focus_values)

        actual_ocr = ocr
        with mock.patch.object(smoke, "_exited_unreaped", return_value=False):
            result = smoke.observe_missing_sm1_notification(
                process=process,
                invocation={"run_nonce": run_nonce, "invocation_id": invocation_id,
                            "pid": 731, "process_start": start,
                            "started_at_ns": 100, "ended_at_ns": 200},
                capture_root=root,
                capture_window=capture,
                read_foreground_pid=focused_pid,
                read_process_start=lambda pid: process_start,
                recognize=(lambda path: actual_ocr),
                clock_ns=lambda: at,
            )
        return result, calls, log_text

    def test_notification_observer_does_not_reap_an_exited_owned_child(self):
        with tempfile.TemporaryDirectory() as temporary:
            process = mock.Mock(pid=731, returncode=None)
            def reaping_poll():
                process.returncode = 0
                return 0
            process.poll.side_effect = reaping_poll
            invocation = {
                "run_nonce": "a" * 32, "invocation_id": "b" * 32,
                "pid": 731, "process_start": "owned-start-identity",
                "started_at_ns": 100, "ended_at_ns": 200,
            }
            with mock.patch.object(smoke, "_exited_unreaped", return_value=True) as exited, \
                    mock.patch.object(smoke, "frontmost_pid") as foreground, \
                    mock.patch.object(smoke, "_read_owned_process_start") as process_start, \
                    mock.patch.object(smoke, "_capture_owned_frontend_window") as capture:
                result = smoke.observe_missing_sm1_notification(
                    process=process, invocation=invocation,
                    capture_root=Path(temporary), clock_ns=lambda: 150)

        self.assertEqual(result, {"outcome": "unknown", "witness": None})
        exited.assert_called_once_with(process)
        process.poll.assert_not_called()
        self.assertIsNone(process.returncode, "notification observation reaped the group leader")
        foreground.assert_not_called()
        process_start.assert_not_called()
        capture.assert_not_called()

    def test_owned_window_visibility_and_freshness(self):
        observe = getattr(smoke, "observe_missing_sm1_notification", None)
        self.assertTrue(callable(observe), "visible-notification evidence needs an owned-window producer")
        with tempfile.TemporaryDirectory() as temporary:
            result, calls, _log = self._observe(Path(temporary))
            self.assertEqual(result["outcome"], "pass")
            witness = result["witness"]
            self.assertEqual(witness["run_nonce"], "a" * 32)
            self.assertEqual(witness["invocation_id"], "b" * 32)
            self.assertEqual(witness["pid"], 731)
            self.assertEqual(witness["process_start"], "owned-start-identity")
            self.assertEqual(witness["window_id"], 42)
            self.assertGreaterEqual(witness["captured_at_ns"], 100)
            self.assertLessEqual(witness["captured_at_ns"], 200)
            self.assertEqual(witness["capture_sha256"], smoke.sha256(Path(witness["capture_path"])))
            self.assertEqual(calls[0][0:2], ("capture", 731))

    def test_callback_and_log_are_not_visible_evidence(self):
        observe = getattr(smoke, "observe_missing_sm1_notification", None)
        self.assertTrue(callable(observe), "visible-notification evidence needs an owned-window producer")
        with tempfile.TemporaryDirectory() as temporary:
            result, _calls, _log = self._observe(
                Path(temporary), ocr="unknown", log_text="SM1 sound BIOS notification callback succeeded")
            self.assertEqual(result["outcome"], "unknown")
            self.assertIsNone(result.get("witness"))

    @staticmethod
    def _run_sequence(root, *, retry_fails=False, mutate_on_retry=None):
        game = root / "selected.zip"
        bios = root / "neogeo.zip"
        with zipfile.ZipFile(game, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("game.p1", b"original selected archive")
        with zipfile.ZipFile(bios, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("sm1.sm1", b"accepted SM1 role")
            archive.writestr("mainbios.bin", b"accepted main BIOS role")
        progress, scratch, captures = root / "progress", root / "scratch", root / "captures"
        progress.mkdir()
        scratch.mkdir()
        captures.mkdir()
        observation_root = {"path": captures}
        process = type("OwnedProcess", (), {"pid": 731, "poll": lambda self: None})()
        valid_process = type("OwnedProcess", (), {"pid": 732, "poll": lambda self: None})()
        invocation = {"run_nonce": "a" * 32, "invocation_id": "b" * 32,
                      "pid": 731, "process_start": "start-1",
                      "started_at_ns": 100, "ended_at_ns": 200}
        valid_invocation = {"run_nonce": "a" * 32, "invocation_id": "c" * 32,
                            "pid": 732, "process_start": "start-2",
                            "started_at_ns": 210, "ended_at_ns": 500}
        events = []

        def launch_invalid(game_zip, bad_bios, progress_dir, scratch_dir, run_nonce, context):
            events.append("launch-invalid")
            return {"process": process, "invocation": dict(invocation)}

        def observe(process_arg, invocation_arg):
            events.append("observe-notification")
            def capture_window(pid, destination):
                destination.write_bytes(active_png_fixture(
                    b"owned frontend notification window", width=800, height=600))
                return {"owner_pid": pid, "window_id": 42}
            with mock.patch.object(smoke, "_exited_unreaped", return_value=False):
                return smoke.observe_missing_sm1_notification(
                    process=process_arg, invocation=invocation_arg,
                    capture_root=observation_root["path"],
                    capture_window=capture_window,
                    read_foreground_pid=iter((731, 731)).__next__,
                    read_process_start=lambda pid: "start-1",
                    recognize=lambda path: "missing_sm1_visible", clock_ns=lambda: 150)

        def retry(*args):
            events.append("launch-valid")
            if retry_fails:
                raise RuntimeError("synthetic retry failure")
            original_zip, valid_bios, progress_dir, scratch_dir, run_nonce, context = args[-6:]
            content_sha256 = smoke.sha256(original_zip)
            if mutate_on_retry == "progress":
                (progress_dir / "unexpected.srm").write_bytes(b"unexpected progress")
            elif mutate_on_retry == "scratch":
                (scratch_dir / "unexpected-output.bin").write_bytes(b"unexpected scratch")
            elif mutate_on_retry == "game":
                original_zip.write_bytes(b"mutated original ZIP")
            return {"process": valid_process, "invocation": dict(valid_invocation),
                    "receipt": {"run_nonce": run_nonce, "invocation_id": "c" * 32,
                                "pid": 732, "process_start": "start-2",
                                "started_at_ns": 220, "ended_at_ns": 300,
                                "route": "retroarch_load_content", "content_route": "zip",
                                "content_sha256": content_sha256,
                                "video_witness": {"status": "complete", "policy": "adapter_video",
                                                  "video_sequences": [12, 13]}}}

        services = {"launch_invalid": launch_invalid,
                    "observe_notification": observe,
                    "retry_valid": retry,
                    "clock_ns": lambda: 205,
                    "release_neutral_input": lambda child: events.append(
                        "release-invalid" if child is process else "release-valid"),
                    "cleanup_child": lambda child: events.append(
                        "cleanup-invalid" if child is process else "cleanup-valid")}
        identity_context = {"input_identity": {"game_zip_sha256": smoke.sha256(game),
                                                "bios_zip_sha256": smoke.sha256(bios)},
                            "code_identity": {"core_sha256": "d" * 64},
                            "frontend_identity": {"executable_sha256": "e" * 64},
                            "configuration_identity": {"effective_sha256": "f" * 64}}
        result = smoke.run_phase08_zip_recovery_sequence(
            run_nonce="a" * 32, game_zip=game, accepted_bios_zip=bios,
            progress_directory=progress, scratch_directory=scratch,
            capture_root=captures, identity_context=identity_context,
            services=services)
        return result, events, game, bios, services, identity_context, observation_root

    def test_failed_then_valid_zip_same_lifecycle(self):
        run = getattr(smoke, "run_phase08_zip_recovery_sequence", None)
        self.assertTrue(callable(run), "ZIP recovery needs a same-run retry and sentinel producer")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result, events, game, bios, _services, _identity_context, _observation_root = (
                self._run_sequence(root))
            observation = result["recovery_observation"]
            self.assertEqual(observation["notification"]["recognition"], "missing_sm1_visible")
            self.assertEqual(observation["retry"]["route"], "retroarch_load_content")
            self.assertEqual(observation["retry"]["content_route"], "zip")
            self.assertEqual(observation["retry"]["content_sha256"], smoke.sha256(game))
            self.assertEqual(observation["retry"]["video_witness"]["status"], "complete")
            self.assertNotEqual(observation["notification"]["pid"], observation["retry"]["pid"])
            self.assertNotEqual(observation["notification"]["process_start"],
                                observation["retry"]["process_start"])
            self.assertEqual(len(result["child_invocations"]), 2)
            failed_child, valid_child = result["child_invocations"]
            self.assertEqual((failed_child["role"], valid_child["role"]),
                             ("missing_sm1", "valid_retry"))
            self.assertNotEqual(failed_child["invocation_id"], valid_child["invocation_id"])
            self.assertEqual(failed_child["run_nonce"], valid_child["run_nonce"])
            self.assertNotEqual(failed_child["configuration_identity"],
                                valid_child["configuration_identity"])
            self.assertEqual(observation["failed_child_cleanup"]["invocation_id"],
                             failed_child["invocation_id"])
            self.assertEqual(observation["failed_child_cleanup"]["status"], "complete")
            self.assertLess(events.index("cleanup-invalid"), events.index("launch-valid"))
            self.assertEqual(observation["retry_outcome"], "pass")
            self.assertEqual(observation["sentinel_outcome"], "pass")
            self.assertEqual(observation["outcome"], "pass")
            with zipfile.ZipFile(bios) as source, zipfile.ZipFile(
                    observation["bad_bios_derivation"]["derived_path"]) as derivative:
                self.assertIn("sm1.sm1", source.namelist())
                self.assertNotIn("sm1.sm1", derivative.namelist())
            for mutation in ("progress", "scratch", "game"):
                with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as changed_tmp:
                    changed_result, _events, _game, _bios, _services, _context, _capture_root = (
                        self._run_sequence(Path(changed_tmp), mutate_on_retry=mutation))
                    changed = changed_result["recovery_observation"]
                    self.assertEqual(changed["retry_outcome"], "pass")
                    self.assertNotEqual(changed["sentinel_outcome"], "pass")

    def test_retry_cleanup_releases_owned_resources(self):
        run = getattr(smoke, "run_phase08_zip_recovery_sequence", None)
        self.assertTrue(callable(run), "ZIP recovery needs bounded cleanup after retry failure")
        with tempfile.TemporaryDirectory() as temporary:
            result, events, _game, _bios, _services, _identity_context, _observation_root = self._run_sequence(
                Path(temporary), retry_fails=True)
            self.assertNotEqual(result["recovery_observation"]["retry_outcome"], "pass")
            self.assertIn("release-invalid", events)
            self.assertIn("cleanup-invalid", events)
            self.assertLess(events.index("cleanup-invalid"), events.index("launch-valid"))
            self.assertNotIn("release-valid", events)

    def test_recovery_sequence_is_wired_through_qualification_report(self):
        from tools.mvs import qualify_local_boot as q
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _result, _events, game, bios, services, context, observation_root = self._run_sequence(root)
            run_directory = root / "runner"
            run_directory.mkdir()
            second_capture_root = root / "report-captures"
            second_capture_root.mkdir()
            observation_root["path"] = second_capture_root
            context["input_identity"] = [
                {"path": str(path.resolve()), "size": path.stat().st_size,
                 "sha256": smoke.sha256(path)}
                for path in (game, bios)]
            qualification = q._run_phase08_zip_recovery_observation(
                smoke, run_directory, run_nonce="a" * 32, child_invocations=[],
                input_identity=context["input_identity"],
                code_identity=context["code_identity"],
                frontend_identity=context["frontend_identity"],
                configuration_identity=context["configuration_identity"],
                media_pair=(game, bios), services=services)
            with mock.patch.object(q, "ignored", return_value=True):
                recovery = q._phase08_zip_recovery_observation(qualification)
            self.assertEqual(recovery["outcome"], "pass")
            self.assertEqual(len(qualification["child_invocations"]), 2)
            report_parent = Path("local/qualification")
            report_parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            report_parent.chmod(0o700)
            report_path = report_parent / f"phase08-zip-{uuid.uuid4().hex}.json"
            try:
                with mock.patch.object(q, "ignored", return_value=True):
                    self.assertTrue(q.write_phase08_zip_report({
                        **qualification, "content_route": "zip", "status": "incomplete",
                        "predicate_results": {"overall": "unknown"},
                        "sound_outcomes": {"overall": "unknown"},
                    }, path=report_path))
                report = json.loads(report_path.read_text(encoding="utf-8"))
                self.assertEqual(report["notification_outcome"], "pass")
                self.assertEqual(report["retry_outcome"], "pass")
                self.assertEqual(report["sentinel_outcome"], "pass")
                self.assertEqual(report["recovery_outcome"], "pass")
                self.assertEqual(report["status"], "incomplete")
            finally:
                report_path.unlink(missing_ok=True)


class Phase08ZipFrontendRouteTests(unittest.TestCase):
    @staticmethod
    def _zip(path, member, payload):
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr(member, payload)

    def test_zip_route_keeps_archive_as_content_and_binds_private_comparison_and_bios(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            bundle = root / "RetroArch.app"
            contents = bundle / "Contents"
            executable = contents / "MacOS" / "RetroArch"
            executable.parent.mkdir(parents=True)
            executable.write_bytes(b"synthetic pinned frontend")
            (contents / "Info.plist").write_bytes(plistlib.dumps({
                "CFBundleIdentifier": smoke.EXPECTED_BUNDLE_IDENTIFIER,
                "CFBundleShortVersionString": smoke.EXPECTED_VERSION,
                "CFBundleExecutable": "RetroArch",
            }))
            core = root / "core.dylib"
            core.write_bytes(b"synthetic core identity")
            game = root / "selected.zip"
            bios = root / "bios.zip"
            self._zip(game, "game.dat", b"whole game archive")
            self._zip(bios, "bios.dat", b"explicit BIOS archive")
            comparison = root / "selected.gnmv"
            comparison.write_bytes(b"GNMV synthetic normalized comparison")
            args = argparse.Namespace(retroarch=bundle, core=core, content=game,
                                      content_route="zip", system_bios=bios,
                                      comparison_bundle=comparison)
            with mock.patch.object(smoke.sys, "platform", "darwin"), \
                    mock.patch.object(smoke, "EXPECTED_EXECUTABLE_SHA256", smoke.sha256(executable)), \
                    mock.patch.object(smoke, "is_normalized_mvs_bundle", return_value=True):
                _executable, _core, content, identity = smoke.validate_inputs(args)
            self.assertEqual(content, game.resolve(), "RetroArch content must remain the original ZIP")
            self.assertEqual(identity["content_route"], "zip")
            self.assertEqual(identity["content_kind"], "selected-mvs")
            self.assertNotIn("frontend_content_sha256", identity)
            self.assertNotIn("selected_bundle_sha256", identity)
            self.assertNotIn("system_bios_sha256", identity)

    def test_zip_route_copies_only_explicit_bios_and_requires_isolated_config_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            game = root / "selected.zip"
            bios = root / "bios.zip"
            self._zip(game, "game.dat", b"game")
            self._zip(bios, "bios.dat", b"explicit BIOS")
            work = root / "work"
            work.mkdir()
            captures = root / "captures"
            captures.mkdir()
            system, copied, digest = smoke.prepare_zip_frontend_inputs(work, game, bios)
            self.assertEqual(copied.read_bytes(), bios.read_bytes())
            self.assertEqual(digest, smoke.sha256(bios))
            self.assertEqual([path.name for path in system.iterdir()], ["neogeo.zip"])
            config = smoke.write_frontend_config(work, captures, system_directory=system)
            with config.open("a", encoding="utf-8") as stream:
                stream.write('config_save_on_exit = "false"\n')
            text = config.read_text(encoding="utf-8")
            self.assertTrue(smoke.validate_active_config_destinations(
                text, work, captures, system_directory=system))
            self.assertFalse(smoke.validate_active_config_destinations(text, work, captures))

    def test_zip_route_rejects_missing_bios_instead_of_falling_back(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            bundle = root / "RetroArch.app"
            contents = bundle / "Contents"
            executable = contents / "MacOS" / "RetroArch"
            executable.parent.mkdir(parents=True)
            executable.write_bytes(b"synthetic pinned frontend")
            (contents / "Info.plist").write_bytes(plistlib.dumps({
                "CFBundleIdentifier": smoke.EXPECTED_BUNDLE_IDENTIFIER,
                "CFBundleShortVersionString": smoke.EXPECTED_VERSION,
                "CFBundleExecutable": "RetroArch",
            }))
            core = root / "core.dylib"
            core.write_bytes(b"synthetic core identity")
            game = root / "selected.zip"
            self._zip(game, "game.dat", b"whole game archive")
            args = argparse.Namespace(retroarch=bundle, core=core, content=game,
                                      content_route="zip", system_bios=root / "missing.zip",
                                      comparison_bundle=root / "comparison.gnmv")
            with mock.patch.object(smoke.sys, "platform", "darwin"), \
                    mock.patch.object(smoke, "EXPECTED_EXECUTABLE_SHA256", smoke.sha256(executable)):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "explicit BIOS ZIP"):
                    smoke.validate_inputs(args)


class RetroArchStateContainerTests(unittest.TestCase):
    @staticmethod
    def _rastate(mem):
        padding = bytes((-len(mem)) % 8)
        return (b"RASTATE\x01" + b"MEM " + len(mem).to_bytes(4, "little") +
                mem + padding + b"END " + bytes(4))

    @staticmethod
    def _mvs_state(save_bytes, guest_readback=None):
        memory = bytearray(0x35000)
        if guest_readback is not None:
            memory[:len(guest_readback)] = bytes(guest_readback)
        for offset, value in zip((0, 1, 0x1234, 0x1235, 0xFFFE, 0xFFFF), save_bytes):
            memory[0x10000 + offset] = value
        sections = ((1, bytes(152)), (2, bytes(memory)), (3, bytes(2794)),
                    (4, bytes(2781)), (5, bytes(1186)))
        state = bytearray(72)
        state[:4] = b"GNST"
        state[4:8] = (1).to_bytes(4, "big")
        state[8:12] = (72).to_bytes(4, "big")
        state[16:20] = (1).to_bytes(4, "big")
        state[20:24] = (1).to_bytes(4, "big")
        state[24:28] = smoke.GNMV_PROFILE_MSX.to_bytes(4, "big")
        state[28:32] = (2).to_bytes(4, "big")
        state[64:68] = (5).to_bytes(4, "big")
        for section_id, payload in sections:
            state.extend(section_id.to_bytes(4, "big"))
            state.extend(len(payload).to_bytes(4, "big"))
            state.extend(payload)
        state[12:16] = len(state).to_bytes(4, "big")
        return bytes(state)

    def test_save_guest_classifier_uses_measured_mvs_backup_ram_extent(self):
        state_a = self._mvs_state((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
        state_b = self._mvs_state((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6))
        self.assertEqual(len(state_a), 224113)
        self.assertEqual(smoke.public_save_guest_sram_outcome(state_a), "A")
        self.assertEqual(smoke.public_save_guest_sram_outcome(state_b), "B")
        malformed = bytearray(state_a)
        malformed[236:240] = (0x20000).to_bytes(4, "big")
        with self.assertRaisesRegex(smoke.SmokeBlocked, "memory section"):
            smoke.extract_mvs_save_ram(bytes(malformed))

    def test_final_policy_sram_compares_actual_state_mem_with_raw_save(self):
        state_a = self._mvs_state((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
        state_b = self._mvs_state((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6),
                                  (0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6))
        raw_b = smoke.extract_mvs_save_ram(state_b)
        snapshot_b = {"bytes": len(raw_b), "sha256": hashlib.sha256(raw_b).hexdigest(),
                      "sram_outcome": "B"}

        evidence = smoke.validate_final_policy_sram(state_b, snapshot_b, "B")
        self.assertEqual(evidence["live_guest_readback"], "B")
        self.assertEqual(evidence["live_sram_outcome"], "B")
        self.assertTrue(evidence["live_disk_bytes_match"])

        raw_a = smoke.extract_mvs_save_ram(state_a)
        snapshot_a = {"bytes": len(raw_a), "sha256": hashlib.sha256(raw_a).hexdigest(),
                      "sram_outcome": "A"}
        with self.assertRaises(smoke.SmokeBlocked) as raised:
            smoke.validate_final_policy_sram(state_b, snapshot_a, "B")
        self.assertEqual(raised.exception.stage, "sram-persistence")
        self.assertEqual(raised.exception.diagnostic["live_sram_outcome"], "B")
        self.assertEqual(raised.exception.diagnostic["disk_sram_outcome"], "A")


    def test_unclassified_frontend_mem_is_retained_only_in_private_workspace(self):
        native = self._mvs_state((0, 0, 0, 0, 0, 0))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            transaction = root / "transaction"
            directory = transaction / "savestates"
            directory.mkdir(parents=True, mode=0o700)
            (directory / "public-save.state").write_bytes(self._rastate(native))
            with self.assertRaisesRegex(smoke.SmokeBlocked, "no expected public save-guest effects"):
                smoke.public_state_files(directory, 1, started_ns=0)
            retained = list(root.glob("unclassified-state-*.gnst"))
            self.assertEqual(len(retained), 1)
            self.assertEqual(smoke.read_private_regular_file(retained[0], len(native)), native)
            self.assertEqual(retained[0].stat().st_mode & 0o777, 0o600)

    def test_state_directory_reports_and_rejects_non_regular_entries(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "states"
            directory.mkdir()
            (directory / "unexpected").mkdir()
            with self.assertRaisesRegex(smoke.SmokeBlocked, "directory entry: unexpected"):
                smoke.public_state_files(directory, 0, started_ns=0)
            (directory / "unexpected").rmdir()
            target = Path(temporary) / "outside-state"
            target.write_bytes(b"private")
            (directory / "linked").symlink_to(target)
            with self.assertRaisesRegex(smoke.SmokeBlocked, "symbolic link entry: linked"):
                smoke.public_state_files(directory, 0, started_ns=0)

    def test_state_save_waits_for_one_changed_complete_container(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "states"
            directory.mkdir()
            path = directory / "public-save.state"
            mem_a = self._mvs_state((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
            mem_b = self._mvs_state((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6),
                                    (0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6))
            path.write_bytes(self._rastate(mem_a))
            previous = smoke.public_state_file_identity_snapshot(directory)

            path.write_bytes(self._rastate(mem_b))
            states, changed = smoke.wait_for_changed_public_state_files(
                directory, 1, 0, previous, time.monotonic() + 1)

            self.assertEqual(changed, ["public-save.state"])
            self.assertEqual(states[0]["mem"], mem_b)
            self.assertNotEqual(states[0]["container_sha256"],
                                previous["public-save.state"]["sha256"])

    def test_state_save_does_not_accept_the_unchanged_existing_container(self):
        unchanged = [{"name": "public-save.state", "container": b"old",
                      "container_sha256": "a" * 64}]
        identity = {"public-save.state": {"sha256": "a" * 64,
                                           "mtime_ns": 10, "size": 3,
                                           "device": 1, "inode": 2}}
        with mock.patch.object(smoke, "public_state_files", return_value=unchanged), \
             mock.patch.object(smoke, "public_state_file_identity_snapshot",
                               return_value=identity), \
             mock.patch.object(smoke.time, "monotonic",
                               side_effect=[0.0, 0.0, 2.0]), \
             mock.patch.object(smoke.time, "sleep"):
            with self.assertRaisesRegex(smoke.SmokeBlocked,
                                        "without one changed complete RASTATE"):
                smoke.wait_for_changed_public_state_files(
                    Path("states"), 1, 0, identity, 1.0)

    def test_extracts_the_exact_aligned_mem_payload(self):
        extract = getattr(smoke, "extract_rastate_mem", None)
        self.assertTrue(callable(extract), "public-state evidence needs a bounded RASTATE MEM extractor")
        native = b"GNST" + bytes(range(13))
        padding = bytes((-len(native)) % 8)
        container = (b"RASTATE\x01" + b"MEM " + struct.pack("<I", len(native)) + native +
                     padding + b"END " + bytes(4))
        self.assertEqual(extract(container), native)

    def test_rastate_mem_rejects_duplicate_unknown_compressed_and_bad_padding(self):
        native = b"GNST" + bytes(range(13))
        padding = bytes((-len(native)) % 8)
        mem = b"MEM " + struct.pack("<I", len(native)) + native + padding
        valid = b"RASTATE\x01" + mem + b"END " + bytes(4)
        mutations = (
            valid[:-12] + mem + valid[-12:],
            b"RASTATE\x01" + b"NOPE" + struct.pack("<I", 1) + b"x" * 8 + mem +
            b"END " + bytes(4),
            valid[:-12],
            valid + b"extra",
            valid[:8] + b"MEM " + struct.pack("<I", len(native)) + native +
            b"\x01" + padding[1:] + b"END " + bytes(4),
            b"RASTATE\x00" + valid[8:],
        )
        for mutation in mutations:
            with self.subTest(size=len(mutation)):
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke.extract_rastate_mem(mutation)


class PrivateStateContinuationTests(unittest.TestCase):
    def test_private_workspace_accepts_only_owner_only_ignored_phase09_output(self):
        private_root = REPOSITORY_ROOT / "local" / "qualification" / "phase09"
        # A clean checkout (including hosted CI) has no ignored private tree yet.
        for directory in (REPOSITORY_ROOT / "local",
                          REPOSITORY_ROOT / "local" / "qualification",
                          private_root):
            directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            directory.chmod(0o700)
        workspace = private_root / ("workspace-test-" + uuid.uuid4().hex)
        workspace.mkdir(mode=0o700)
        report = workspace / "result.json"
        try:
            self.assertEqual(
                subprocess.run(
                    ["git", "check-ignore", "--quiet", "--",
                     str(workspace.relative_to(REPOSITORY_ROOT))],
                    cwd=REPOSITORY_ROOT, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL, check=False, timeout=5).returncode,
                0)
            with mock.patch.dict(os.environ,
                                 {"GLUEYNEO_FRONTEND_WORK": str(workspace)}):
                accepted_root, accepted_report = smoke.private_public_state_workspace(
                    report)
            self.assertEqual(accepted_root, workspace.resolve(strict=True))
            self.assertEqual(accepted_report, report.resolve(strict=False))

            ordinary = REPOSITORY_ROOT / "tests" / "libretro" / (
                "workspace-test-" + uuid.uuid4().hex)
            ordinary.mkdir(mode=0o700)
            try:
                with mock.patch.dict(os.environ,
                                     {"GLUEYNEO_FRONTEND_WORK": str(ordinary)}):
                    with self.assertRaises(smoke.SmokeBlocked):
                        smoke.private_public_state_workspace(ordinary / "result.json")
            finally:
                ordinary.rmdir()
        finally:
            workspace.rmdir()

    def test_private_workspace_rejects_symlinked_or_permissive_ancestors(self):
        with tempfile.TemporaryDirectory(prefix="workspace-boundary-") as temporary:
            repository = Path(temporary) / "repository"
            repository.mkdir(mode=0o700)
            subprocess.run(["git", "init", "--quiet"], cwd=repository,
                           check=True, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=5)
            (repository / ".gitignore").write_text("/local/\n", encoding="utf-8")
            ordinary = repository / "ordinary"
            candidate_target = ordinary / "qualification" / "phase09" / "workspace"
            candidate_target.mkdir(parents=True, mode=0o700)
            (repository / "local").symlink_to(ordinary, target_is_directory=True)
            symlink_candidate = (repository / "local" / "qualification" /
                                 "phase09" / "workspace")
            with mock.patch.object(smoke.subprocess, "run",
                                   return_value=mock.Mock(returncode=0)):
                self.assertFalse(smoke._is_private_ignored_phase09_workspace(
                    symlink_candidate, repository))

            (repository / "local").unlink()
            private = repository / "local" / "qualification" / "phase09" / "workspace"
            private.mkdir(parents=True, mode=0o700)
            for directory in (repository / "local",
                              repository / "local" / "qualification",
                              repository / "local" / "qualification" / "phase09",
                              private):
                directory.chmod(0o700)
            (repository / "local" / "qualification").chmod(0o755)
            self.assertFalse(smoke._is_private_ignored_phase09_workspace(
                private, repository))

    @staticmethod
    def _synthetic_private_result():
        identifiers = {
            name: hashlib.sha256(f"synthetic-only-private-{name}".encode()).hexdigest()
            for name in (*sorted(smoke.PRIVATE_STATE_IDENTITY_FIELDS),
                         "saved_mem_sha256", "restored_mem_sha256", "video_sha256",
                         "audio_sha256", "unexpected_nested_identifier")
        }
        result = {
            "status": "pass", "mode": "private-state",
            "identity": {name: value for name, value in identifiers.items()
                         if name in smoke.PRIVATE_STATE_IDENTITY_FIELDS},
            "private_continuation": {
                "saved_mem_sha256": identifiers["saved_mem_sha256"],
                "restored_mem_sha256": identifiers["restored_mem_sha256"],
                "saved_and_restored_mem_equal": True,
                "frames": [{name: identifiers[name]
                            for name in ("video_sha256", "audio_sha256")}],
                "native_witness": {"unexpected": [{"identifier": identifiers[
                    "unexpected_nested_identifier"]}]},
            },
            "unexpected": {"nested": list(identifiers.values())},
        }
        return result, identifiers

    def _private_main(self, transaction):
        with tempfile.TemporaryDirectory(prefix="glueyneo-private-receipt-") as temporary:
            root = Path(temporary)
            report = root / "private.json"
            argv = ["retroarch_smoke.py", "--retroarch", "synthetic-app",
                    "--core", "synthetic-core", "--content", "synthetic-content",
                    "--observed-core", "synthetic-observed", "--witness", "synthetic-witness",
                    "--continuation-route", "private-state", "--report", str(report)]
            with (mock.patch.object(sys, "argv", argv),
                  mock.patch.dict(os.environ, {"GLUEYNEO_FRONTEND_WORK": str(root)}),
                  mock.patch.object(smoke, "install_signal_cleanup"),
                  mock.patch.object(smoke, "_run_private_state_transaction", side_effect=transaction),
                  mock.patch.object(smoke, "validate_inputs", return_value=(
                      Path("synthetic-app"), Path("synthetic-core"), Path("synthetic-content"),
                      {"unexpected": "synthetic-private-input-identity"})),
                  contextlib.redirect_stdout(io.StringIO()) as stdout,
                  contextlib.redirect_stderr(io.StringIO()) as stderr):
                code = smoke.main()
            lines = stdout.getvalue().splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(stderr.getvalue(), "")
            self.assertEqual(report.stat().st_mode & 0o777, 0o600)
            persisted = json.loads(report.read_text(encoding="utf-8"))
        return code, json.loads(lines[0]), stdout.getvalue() + stderr.getvalue(), persisted

    def test_private_main_success_only_publishes_receipt_and_preserves_full_report(self):
        result, identifiers = self._synthetic_private_result()
        original = json.loads(json.dumps(result))

        def transaction(_args, _root, attempt):
            attempt["identity"] = dict(result["identity"])
            return result

        code, receipt, output, persisted = self._private_main(transaction)
        self.assertEqual(code, 0)
        self.assertEqual(receipt, {"mode": "private-state", "status": "pass"})
        for identifier in identifiers.values():
            self.assertNotIn(identifier, output)
        self.assertEqual(result, original, "publication must not mutate the private result")
        self.assertEqual(persisted["result"], original)
        self.assertEqual(persisted["identity"], original["identity"])
        self.assertEqual(persisted["status"], "pass")

    def test_private_main_blocked_and_failed_diagnostics_stay_private(self):
        result, identifiers = self._synthetic_private_result()
        for stage, status in (("preflight", "blocked_or_unknown"),
                              ("continuation-observations", "fail"),
                              (identifiers["unexpected_nested_identifier"], "fail")):
            with self.subTest(stage=stage):
                def transaction(_args, _root, attempt):
                    attempt["identity"] = dict(result["identity"])
                    attempt["unexpected"] = result["unexpected"]
                    error = smoke.SmokeBlocked(stage, identifiers["saved_mem_sha256"],
                                               diagnostic=result)
                    error.availability = identifiers["audio_sha256"]
                    raise error

                code, receipt, output, persisted = self._private_main(transaction)
                self.assertEqual(code, 1)
                self.assertEqual(receipt, {"mode": "private-state", "status": status})
                for identifier in identifiers.values():
                    self.assertNotIn(identifier, output)
                self.assertNotIn("synthetic-private-input-identity", output)
                self.assertEqual(persisted["status"], status)
                self.assertEqual(persisted["identity"], result["identity"])
                self.assertEqual(persisted["unexpected"], result["unexpected"])
                self.assertEqual(persisted["stage"], stage)
                self.assertEqual(persisted["reason"], identifiers["saved_mem_sha256"])

    def test_live_snapshot_timeout_diagnostic_stays_private_and_bounded(self):
        first = LiveAudioFrameSnapshotTests.FIRST
        tail = b"[libretro INFO] glueyneo: MVS audio frame: 2 " + b"private-tail-" * 100

        def transaction(_args, _root, _attempt):
            with mock.patch.object(smoke, "read_frontend_log", return_value=first + tail), \
                    mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 2.0]), \
                    mock.patch.object(smoke.time, "sleep"):
                smoke.read_live_frontend_audio_frame_snapshot(Path("unused"), mock.Mock(), 1.0)

        code, receipt, output, persisted = self._private_main(transaction)
        self.assertEqual(code, 1)
        self.assertEqual(receipt, {"mode": "private-state", "status": "fail"})
        diagnostic = persisted["diagnostic"]
        self.assertEqual(diagnostic["schema"], "glueyneo.live-audio-snapshot.v1")
        self.assertEqual(diagnostic["complete_audio_frame_rows"], 1)
        self.assertEqual(diagnostic["pending_tail_bytes"], len(tail))
        self.assertEqual(diagnostic["pending_tail_prefix_hex"], tail[:512].hex())
        self.assertEqual(diagnostic["pending_tail_sha256"], hashlib.sha256(tail).hexdigest())
        self.assertTrue(diagnostic["pending_tail_truncated"])
        self.assertNotIn(tail[:512].hex(), output)
        self.assertNotIn(diagnostic["pending_tail_sha256"], output)
        self.assertNotIn("private-tail", output)

    def test_private_status_reply_exit_preserves_query_and_launch_facts(self):
        for prior_queries in (0, 1):
            with self.subTest(prior_queries=prior_queries):
                def transaction(_args, root, _attempt):
                    owner = object.__new__(smoke.OwnedContinuationFrontend)
                    process = mock.Mock(returncode=None, stdin=io.BytesIO())
                    process.args = ["synthetic-frontend", "--config", str(root / "retroarch.cfg"),
                                    "--max-frames=3613"]
                    process._glueyneo_require_guest_ready = False
                    process._glueyneo_command_trace = ["FRAMEADVANCE"] + ["GET_STATUS"] * prior_queries
                    owner.process = process
                    owner.process_log = root / "process-output.log"
                    owner.process_log.write_bytes(b"startup\n")
                    owner.config = root / "retroarch.cfg"
                    owner.config.write_text('video_vsync = "true"\nstdin_cmd_enable = "true"\n')
                    owner.frame_limit = 3613
                    owner.deadline = time.monotonic() + 1
                    protocol = b'[Command] Command "GET_STATUS" failed.\n'
                    wall_reads = 0

                    def stepped_wallclock():
                        nonlocal wall_reads
                        wall_reads += 1
                        return 200 if wall_reads == 1 else 100

                    with mock.patch.object(smoke, "frontend_exited", side_effect=[False, True]), \
                            mock.patch.object(smoke, "frontend_returncode", return_value=-6), \
                            mock.patch.object(smoke.time, "time_ns", side_effect=stepped_wallclock), \
                            mock.patch.object(smoke, "read_frontend_log", side_effect=[b"startup\n", b"startup\n" + protocol]):
                        owner.query("GET_STATUS")

                code, receipt, output, persisted = self._private_main(transaction)
                self.assertEqual(code, 1)
                self.assertEqual(receipt, {"mode": "private-state", "status": "blocked_or_unknown"})
                diagnostic = persisted["diagnostic"]
                self.assertEqual(diagnostic["schema"], "glueyneo.frontend.stdin-reply-diagnostic.v1")
                self.assertEqual(diagnostic["exit_code"], -6)
                self.assertEqual(diagnostic["command"], "GET_STATUS")
                self.assertEqual(diagnostic["query_ordinal"], prior_queries + 1)
                self.assertEqual(diagnostic["last_nonquery_command"], "FRAMEADVANCE")
                self.assertEqual(diagnostic["frame_limit"], 3613)
                self.assertEqual(diagnostic["stdout_previous_size"], len(b"startup\n"))
                self.assertGreaterEqual(diagnostic["reply_failure_monotonic_ns"], diagnostic["query_request_monotonic_ns"])
                self.assertLess(diagnostic["reply_failure_wall_ns"], diagnostic["query_request_wall_ns"])
                self.assertIn('--max-frames=3613', diagnostic["launch_argv_json"])
                self.assertIn('"video_vsync": "true"', diagnostic["supplied_config_json"])
                self.assertEqual(diagnostic["protocol_lines"], ['[Command] Command "GET_STATUS" failed.'])
                self.assertNotIn("diagnostic", output)
                self.assertNotIn("GET_STATUS", output)

    def test_private_reply_diagnostic_bounds_protocol_lines_and_rejects_unrelated_fields(self):
        record = smoke._private_state_diagnostic_record({
            "schema": "glueyneo.frontend.stdin-reply-diagnostic.v1",
            "protocol_lines": ["x" * 300 for _ in range(9)],
            "unrelated_private_field": "must-not-survive",
        })
        self.assertEqual(record["protocol_lines"], ["x" * 256] * 8)
        self.assertNotIn("unrelated_private_field", record)
        for protocol in (None, [], ["ok", 1]):
            with self.subTest(protocol=protocol):
                record = smoke._private_state_diagnostic_record({"protocol_lines": protocol})
                self.assertEqual(record, {"protocol_lines": []} if protocol == [] else None)

    def test_private_row_wait_diagnostic_preserves_budget_and_counts_privately(self):
        def transaction(_args, _root, _attempt):
            with mock.patch.object(smoke, "read_frontend_log", return_value=LiveAudioFrameSnapshotTests.FIRST), \
                    mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 0.0, 3.0]), \
                    mock.patch.object(smoke.time, "sleep"):
                smoke.wait_for_private_frontend_frame_rows(Path("unused"), mock.Mock(), 2, 0.025)

        code, receipt, output, persisted = self._private_main(transaction)
        self.assertEqual(code, 1)
        self.assertEqual(receipt, {"mode": "private-state", "status": "fail"})
        diagnostic = persisted["diagnostic"]
        self.assertEqual(diagnostic["target_audio_frame_rows"], 2)
        self.assertEqual(diagnostic["complete_audio_frame_rows"], 1)
        self.assertEqual(diagnostic["last_complete_audio_sequence"], 1)
        self.assertEqual(diagnostic["row_wait_entry_budget_ms"], 25)
        self.assertEqual(diagnostic["row_wait_reads"], 1)
        self.assertNotIn("diagnostic", output)
        self.assertNotIn("row_wait_entry_budget_ms", output)

    def test_private_main_internal_failure_does_not_publish_exception_identity(self):
        result, identifiers = self._synthetic_private_result()
        private_error = type("SyntheticPrivateError_" + identifiers["video_sha256"],
                             (RuntimeError,), {})

        def transaction(_args, _root, attempt):
            attempt["identity"] = dict(result["identity"])
            raise private_error(identifiers["audio_sha256"])

        code, receipt, output, persisted = self._private_main(transaction)
        self.assertEqual(code, 1)
        self.assertEqual(receipt, {"mode": "private-state", "status": "fail"})
        for identifier in identifiers.values():
            self.assertNotIn(identifier, output)
        self.assertEqual(persisted["status"], "fail")
        self.assertEqual(persisted["internal_error"], private_error.__name__)
        self.assertEqual(persisted["identity"], result["identity"])

    def test_private_main_rejects_untrusted_status_values(self):
        result, identifiers = self._synthetic_private_result()
        for status in (identifiers["content_sha256"], {"nested": identifiers["video_sha256"]}):
            with self.subTest(status=status):
                candidate = dict(result, status=status)
                code, receipt, output, persisted = self._private_main(
                    lambda _args, _root, _attempt: candidate)
                self.assertEqual(code, 1)
                self.assertEqual(receipt, {"mode": "private-state", "status": "fail"})
                for identifier in identifiers.values():
                    self.assertNotIn(identifier, output)
                self.assertEqual(persisted["result"], candidate)

    def test_source_bound_private_state_validator_is_exposed(self):
        validator = getattr(smoke, "validate_private_state_identity", None)
        self.assertTrue(callable(validator),
                        "private continuation must bind current source, scene, and content identities")
        identity_fields = {
            "phase09_scene_sha256", "schedule_identity", "route_audio_binding_sha256",
            "task01_manifest_sha256", "task01_receipt_sha256", "audio_manifest_sha256",
            "task01_route_log_sha256", "audio_receipt_sha256", "action_receipt_sha256",
            "omission_receipt_sha256", "audio_binding_start_sha256",
            "audio_binding_result_sha256", "media_identity_sha256", "importer_sha256",
            "content_sha256", "production_core_sha256", "observed_core_sha256",
            "witness_sha256", "retroarch_sha256",
        }
        self.assertEqual(smoke.PRIVATE_STATE_IDENTITY_FIELDS, identity_fields)
        expected = {key: "a" * 64 for key in identity_fields}
        self.assertTrue(validator(expected, dict(expected)))
        stale_scene = dict(expected, phase09_scene_sha256="b" * 64)
        self.assertFalse(validator(expected, stale_scene), "a different selected scene must fail closed")
        missing_media = dict(expected)
        del missing_media["media_identity_sha256"]
        self.assertFalse(validator(expected, missing_media), "missing selected media identity must fail closed")

    def test_public_json_rejects_raw_private_bytes(self):
        try:
            encoded = smoke.public_json({"status": "pass", "payload": b"private-state-bytes"})
        except (TypeError, ValueError):
            encoded = None
        self.assertEqual(json.loads(encoded) if encoded is not None else None,
                         {"status": "fail", "reason": "private-report-serialization-failed"})

    def test_public_json_redacts_private_capture_paths(self):
        encoded = smoke.public_json({"status": "pass",
                                     "capture": "/private/tmp/owned-session/private-frame.png"})
        self.assertEqual(json.loads(encoded),
                         {"status": "fail", "reason": "private-path-survived"})


class MVSObserverEpochTests(unittest.TestCase):
    def test_reset_records_new_epoch_with_selector_sampled_frame(self):
        keys = mock.Mock()
        process = mock.Mock()
        log = Path("retroarch.log")
        reset_frame = {"sampled_mask": 64, "successful_video_sequence": 1}
        release_frame = {"sampled_mask": 64, "successful_video_sequence": 2}
        with mock.patch.object(smoke, "read_frontend_log", return_value=b"startup"), \
             mock.patch.object(smoke, "mvs_observation_epoch_count", return_value=1), \
             mock.patch.object(smoke, "wait_for_new_mvs_observation_epoch",
                               return_value=2) as wait_epoch, \
             mock.patch.object(smoke, "wait_for_mvs_completed_mask",
                               side_effect=[reset_frame, release_frame]) as wait_frame:
            result = smoke.reset_guest_under_mask(
                keys, 64, log, process, "fresh", 10)
        keys.set_mask.assert_called_once_with(64)
        keys.post_key.assert_has_calls([mock.call(smoke.RESET_KEY_CODE, True),
                                        mock.call(smoke.RESET_KEY_CODE, False)])
        wait_epoch.assert_called_once_with(log, 1, process, 10)
        self.assertEqual(wait_frame.call_args_list, [
            mock.call(log, 64, -1, process, "fresh", 10),
            mock.call(log, 64, 1, process, "fresh", 10),
        ])
        self.assertEqual(result, {**release_frame, "observation_epoch": 2,
                                  "reset_trigger_video_sequence": 1,
                                  "reset_action": "configured reset key"})

    def test_reset_can_use_native_command_action_and_still_requires_new_epoch(self):
        keys = mock.Mock()
        process = mock.Mock()
        log = Path("retroarch.log")
        reset_frame = {"sampled_mask": 64, "successful_video_sequence": 1}
        release_frame = {"sampled_mask": 64, "successful_video_sequence": 2}
        with mock.patch.object(smoke, "read_frontend_log", return_value=b"startup"), \
             mock.patch.object(smoke, "mvs_observation_epoch_count", return_value=1), \
             mock.patch.object(smoke, "invoke_native_reset_menu",
                               return_value={"menu_bar_item": "Command",
                                             "item": "Reset",
                                             "activation": "accessible menu-item click returned"}) as reset_menu, \
             mock.patch.object(smoke, "sample_owned_process_if_reset_pending",
                               return_value={"status": "reset-epoch-arrived-before-sample"}) as sample_pending, \
             mock.patch.object(smoke, "wait_for_new_mvs_observation_epoch",
                               return_value=2) as wait_epoch, \
             mock.patch.object(smoke, "wait_for_mvs_completed_mask",
                               side_effect=[reset_frame, release_frame]) as wait_frame:
            result = smoke.reset_guest_under_mask(
                keys, 64, log, process, "fresh", 10, via_native_menu=True)
        keys.set_mask.assert_called_once_with(64)
        keys.post_key.assert_not_called()
        reset_menu.assert_called_once_with(process, log=log)
        sample_pending.assert_called_once_with(log, 1, process, 10)
        wait_epoch.assert_called_once_with(log, 1, process, 10)
        self.assertEqual(wait_frame.call_args_list, [
            mock.call(log, 64, -1, process, "fresh", 10),
            mock.call(log, 64, 1, process, "fresh", 10),
        ])
        self.assertEqual(result["reset_action"], "RetroArch Command > Reset")
        self.assertEqual(result["observation_epoch"], 2)
        self.assertEqual(result["reset_menu_probe"]["activation"],
                         "accessible menu-item click returned")
        self.assertEqual(result["reset_pending_sample"]["status"],
                         "reset-epoch-arrived-before-sample")

    def test_counts_only_complete_frontend_prefixed_begin_records(self):
        count = getattr(smoke, "mvs_observation_epoch_count", None)
        self.assertTrue(callable(count), "reset-driven guest input needs an observable new MVS epoch")
        log = (
            b"[INFO] glueyneo: mvs B 0 0 0 0\n"
            b"[INFO] glueyneo: mvs S 1 64 0 0\n"
            b"[libretro INFO] glueyneo: mvs B 0 0 0 0\n"
            b"noise glueyneo: mvs B 0 0 0 0\n"
            b"[INFO] glueyneo: mvs B 0 0 0 0"
        )
        self.assertEqual(count(log), 2)

    def test_epoch_counter_rejects_unbounded_or_nonbyte_logs(self):
        count = getattr(smoke, "mvs_observation_epoch_count", None)
        self.assertTrue(callable(count), "reset-driven guest input needs an observable new MVS epoch")
        with self.assertRaisesRegex(smoke.SmokeBlocked, "log exceeds"):
            count(b"x" * (smoke.MVS_FRONTEND_LOG_LIMIT + 1))
        with self.assertRaises(smoke.SmokeBlocked):
            count("not bytes")


class RetroArchContinuationLogTests(unittest.TestCase):
    @staticmethod
    def records():
        prefix = b"glueyneo: continuation "
        restored_state = RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
        lines = [prefix + f"S {len(restored_state)} 2 200".encode(),
                 prefix + f"R {len(restored_state)} 3 300".encode()]
        for offset in range(0, len(restored_state), smoke.CONTINUATION_CHUNK_BYTES):
            chunk = restored_state[offset:offset + smoke.CONTINUATION_CHUNK_BYTES]
            lines.append(prefix + f"M 0 {offset} ".encode() + chunk.hex().encode())
        for frame in range(4):
            lines.append(prefix + f"F {frame} {frame} {(frame + 1) * 100} 2".encode())
            for kind, data in (("V", bytes(smoke.CONTINUATION_VIDEO_BYTES)),
                               ("A", bytes(8))):
                for offset in range(0, len(data), smoke.CONTINUATION_CHUNK_BYTES):
                    chunk = data[offset:offset + smoke.CONTINUATION_CHUNK_BYTES]
                    lines.append(prefix + f"{kind} {frame} {offset} ".encode() +
                                 chunk.hex().encode())
        lines.append(prefix + b"E 4")
        return lines

    @staticmethod
    def witness_trace(frames):
        trace = bytearray(b"GNFO" + struct.pack(">II", 1, 4))
        prior_cycles = 0
        for frame in frames:
            audio_bytes = len(frame["audio"])
            trace.extend(struct.pack(">IQIII", frame["input_mask"],
                                     frame["cycle_delta"] - prior_cycles,
                                     frame["audio_frames"],
                                     len(frame["video"]), audio_bytes))
            trace.extend(frame["video"])
            trace.extend(frame["audio"])
            prior_cycles = frame["cycle_delta"]
        return bytes(trace)

    def test_raw_observer_window_parses_exactly_four_frames(self):
        parsed = smoke.parse_continuation_observations(b"\n".join(self.records()) + b"\n")
        self.assertEqual(parsed["capture"]["completed_frames"], 2)
        self.assertEqual(parsed["restore"]["completed_frames"], 3)
        self.assertEqual(parsed["restore"]["state"], RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)))
        self.assertEqual(len(parsed["frames"]), 4)
        self.assertEqual(len(parsed["frames"][0]["video"]), smoke.CONTINUATION_VIDEO_BYTES)
        self.assertEqual(parsed["frames"][3]["input_mask"], 3)

    def test_post_restore_frames_accept_p2_input_mask_within_supported_bits(self):
        records = self.records()
        frame_zero = next(index for index, line in enumerate(records)
                          if line.startswith(b"glueyneo: continuation F 0 "))
        records[frame_zero] = b"glueyneo: continuation F 0 101411 100 2"
        parsed = smoke.parse_continuation_observations(b"\n".join(records) + b"\n")
        self.assertEqual(parsed["frames"][0]["input_mask"], 0x18C23)

        records[frame_zero] = b"glueyneo: continuation F 0 1048576 100 2"
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_continuation_observations(b"\n".join(records) + b"\n")

    def test_frame_barrier_waits_for_synchronous_video_and_audio_trace(self):
        records = self.records()
        first_frame = records.index(next(record for record in records
                                          if record.startswith(b"glueyneo: continuation F 0 ")))
        second_frame = records.index(next(record for record in records
                                           if record.startswith(b"glueyneo: continuation F 1 ")))
        f_only = b"\n".join(records[:first_frame + 1]) + b"\n"
        first_complete = b"\n".join(records[:second_frame]) + b"\n"
        partial_audio = first_complete[:-2]
        self.assertEqual(smoke.completed_continuation_frame_count(f_only), 0)
        self.assertEqual(smoke.completed_continuation_frame_count(partial_audio), 0)
        self.assertEqual(smoke.completed_continuation_frame_count(first_complete), 1)
        self.assertEqual(smoke.completed_continuation_frame_count(
            b"\n".join(records) + b"\n"), 4)

    def test_load_undo_snapshot_is_not_counted_as_the_post_restore_save(self):
        prefix = b"glueyneo: continuation "
        before_restore = b"\n".join((
            prefix + b"S 224113 15 300",
            prefix + b"S 224113 35 700",
            prefix + b"S 224113 37 750",  # load's undo-buffer serialization
            prefix + b"R 224113 37 750",
        )) + b"\n"
        baseline = smoke.continuation_event_count(before_restore, "S")
        self.assertEqual(baseline, 3)
        after_restore = before_restore + prefix + b"S 224113 37 760\n"
        self.assertEqual(smoke.continuation_event_count(after_restore, "S"), baseline + 1)
        self.assertEqual(smoke.continuation_event_count(after_restore, "R"), 1)
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.continuation_event_count(after_restore, "F")

    def test_failed_live_continuation_trace_is_retained_with_private_permissions(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "transaction").mkdir(mode=0o700)
            log = root / "transaction" / "retroarch.log"
            log.write_bytes(b"[libretro INFO] glueyneo: continuation F 0 1 2 0\n")
            smoke.preserve_continuation_failure_log(root, log)
            retained = root / "continuation-failure.log"
            self.assertEqual(retained.read_bytes(), log.read_bytes())
            self.assertEqual(retained.stat().st_mode & 0o777, 0o600)


    def test_raw_observer_window_accepts_pinned_frontend_log_prefixes(self):
        log = b"\n".join(b"[INFO] " + line for line in self.records()) + b"\n"
        parsed = smoke.parse_continuation_observations(log)
        self.assertEqual(parsed["restore"]["state"], RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)))
        self.assertEqual([frame["input_mask"] for frame in parsed["frames"]], [0, 1, 2, 3])

    def test_frontend_load_undo_capture_may_share_the_restore_boundary(self):
        prefix = b"glueyneo: continuation "
        records = self.records()
        size = len(RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)))
        records.insert(1, prefix + f"S {size} 3 300".encode())
        records[2] = prefix + f"R {size} 3 300".encode()
        parsed = smoke.parse_continuation_observations(b"\n".join(records) + b"\n")
        self.assertEqual(len(parsed["captures"]), 2)
        self.assertEqual(parsed["captures"][-1]["completed_frames"],
                         parsed["restore"]["completed_frames"])

    def test_identical_load_undo_capture_at_the_same_boundary_is_accepted(self):
        prefix = b"glueyneo: continuation "
        records = self.records()
        size = len(RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)))
        records.insert(1, prefix + f"S {size} 2 200".encode())
        parsed = smoke.parse_continuation_observations(b"\n".join(records) + b"\n")
        self.assertEqual(len(parsed["captures"]), 2)
        self.assertEqual(parsed["captures"][0], parsed["captures"][1])
        self.assertEqual(parsed["capture"]["completed_frames"], 2)

    def test_identical_undo_capture_restoring_at_the_same_boundary_is_accepted(self):
        prefix = b"glueyneo: continuation "
        records = self.records()
        size = len(RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)))
        records.insert(1, prefix + f"S {size} 2 200".encode())
        records[2] = prefix + f"R {size} 2 200".encode()
        parsed = smoke.parse_continuation_observations(b"\n".join(records) + b"\n")
        self.assertEqual(parsed["captures"][-1]["completed_frames"],
                         parsed["restore"]["completed_frames"])
        self.assertEqual(parsed["captures"][-1]["executed_cycles"],
                         parsed["restore"]["executed_cycles"])
        self.assertEqual(parsed["restore"]["completed_frames"], 2)

    def test_non_identical_non_advancing_capture_is_rejected(self):
        prefix = b"glueyneo: continuation "
        records = self.records()
        size = len(RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)))
        records.insert(1, prefix + f"S {size} 2 201".encode())
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_continuation_observations(b"\n".join(records) + b"\n")

    def test_repeated_identical_capture_after_the_undo_pair_still_fails(self):
        prefix = b"glueyneo: continuation "
        records = self.records()
        size = len(RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)))
        records.insert(1, prefix + f"S {size} 2 200".encode())
        records.insert(2, prefix + f"S {size} 2 200".encode())
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_continuation_observations(b"\n".join(records) + b"\n")

    def test_public_save_route_compares_exact_silent_output(self):
        parsed = smoke.parse_continuation_observations(b"\n".join(self.records()) + b"\n")
        comparison = smoke.compare_frontend_trace(self.witness_trace(parsed["frames"]), parsed)
        self.assertEqual(comparison["nonzero_audio_samples"], 0)
        self.assertEqual(comparison["nonzero_video_bytes"], 0)

    def test_raw_video_and_pcm_byte_mutations_fail_the_exact_callback_comparison(self):
        parsed = smoke.parse_continuation_observations(b"\n".join(self.records()) + b"\n")
        baseline = self.witness_trace(parsed["frames"])
        first_frame = 12
        video_offset = first_frame + 24
        audio_offset = video_offset + smoke.CONTINUATION_VIDEO_BYTES
        for name, offset in (("video", video_offset), ("PCM", audio_offset)):
            mutated = bytearray(baseline)
            mutated[offset] ^= 0x01
            with self.subTest(callback=name), self.assertRaisesRegex(
                    smoke.SmokeBlocked, "raw callback video or core PCM differs"):
                smoke.compare_frontend_trace(bytes(mutated), parsed)

    def test_input_mask_order_and_replay_cursor_mutations_fail_alignment(self):
        parsed = smoke.parse_continuation_observations(b"\n".join(self.records()) + b"\n")
        baseline = self.witness_trace(parsed["frames"])
        first_mask = bytearray(baseline)
        first_mask[12] ^= 0x40
        with self.assertRaisesRegex(smoke.SmokeBlocked, "native input, cycle, or callback extent differs"):
            smoke.compare_frontend_trace(bytes(first_mask), parsed)

        second_frame_offset = 12 + 24 + smoke.CONTINUATION_VIDEO_BYTES + 8
        reordered = bytearray(baseline)
        reordered[12:16], reordered[second_frame_offset:second_frame_offset + 4] = (
            reordered[second_frame_offset:second_frame_offset + 4], reordered[12:16])
        with self.assertRaisesRegex(smoke.SmokeBlocked, "native input, cycle, or callback extent differs"):
            smoke.compare_frontend_trace(bytes(reordered), parsed)

        replay_cancelled = [dict(frame) for frame in parsed["frames"]]
        replay_cancelled[1]["input_mask"] = replay_cancelled[0]["input_mask"]
        with self.assertRaisesRegex(smoke.SmokeBlocked, "native input, cycle, or callback extent differs"):
            smoke.compare_frontend_trace(baseline, {**parsed, "frames": replay_cancelled})

    def test_cycle_mutation_fails_the_emulated_time_alignment_assertion(self):
        parsed = smoke.parse_continuation_observations(b"\n".join(self.records()) + b"\n")
        mutated = bytearray(self.witness_trace(parsed["frames"]))
        mutated[16] ^= 0x01  # First frame's big-endian elapsed-cycle field.
        with self.assertRaisesRegex(smoke.SmokeBlocked, "native input, cycle, or callback extent differs"):
            smoke.compare_frontend_trace(bytes(mutated), parsed)

    def test_mutated_restore_boundary_and_omitted_load_fail_before_native_import(self):
        prefix = b"glueyneo: continuation "
        valid = self.records()
        restore_index = next(index for index, line in enumerate(valid)
                             if line.startswith(prefix + b"R "))
        boundary_mutation = list(valid)
        size = len(RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)))
        boundary_mutation[restore_index] = prefix + f"R {size} 2 300".encode()
        for name, records in (
                ("restore boundary", boundary_mutation),
                ("swallowed load", [line for line in valid
                                    if not line.startswith((prefix + b"R ", prefix + b"M "))])):
            with self.subTest(mutation=name), self.assertRaises(smoke.SmokeBlocked):
                smoke.parse_continuation_observations(b"\n".join(records) + b"\n")

    def test_mutated_extracted_mem_differs_from_the_observed_restore_payload(self):
        state = RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
        padding = bytes((-len(state)) % 8)
        container = bytearray(b"RASTATE\x01" + b"MEM " + struct.pack("<I", len(state)) +
                              state + padding + b"END " + bytes(4))
        container[16 + len(state) - 1] ^= 0x01
        extracted = smoke.extract_rastate_mem(bytes(container))
        self.assertNotEqual(extracted, state,
                            "one changed extracted MEM byte must break the observed restore identity")
        with self.assertRaisesRegex(smoke.SmokeBlocked,
                                    "actual loaded MEM differs from slot-zero state"):
            smoke.require_matching_frontend_mem(state, extracted)

    def test_raw_observer_window_rejects_missing_duplicate_mutated_and_incomplete_records(self):
        base = self.records()
        prefix = b"glueyneo: continuation "
        video_line = next(index for index, line in enumerate(base)
                          if line.startswith(prefix + b"V "))
        mutations = []
        mutations.append(base[1:])
        mutations.append(base[:2] + [base[1]] + base[2:])
        mutations.append(base[:video_line] + [base[video_line].replace(b"V 0 0 ", b"V 0 1 ", 1)] +
                         base[video_line + 1:])
        mutations.append(base[:video_line] + [prefix + b"X 0"] + base[video_line:])
        mutations.append(base[:-1])
        oversized = base[:video_line] + [base[video_line] + b"00"] + base[video_line + 1:]
        mutations.append(oversized)
        for records in mutations:
            with self.subTest(record_count=len(records)):
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke.parse_continuation_observations(b"\n".join(records) + b"\n")
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_continuation_observations(bytes(smoke.CONTINUATION_LOG_MAX_BYTES + 1))

    def test_active_snapshot_rejects_partial_bad_crc_and_trailing_png_bytes(self):
        valid=active_png_fixture()
        idat=valid.index(b"IDAT")
        size=int.from_bytes(valid[idat-4:idat],"big")
        crc=idat+4+size
        bad_crc=valid[:crc]+bytes([valid[crc]^1])+valid[crc+1:]
        without_idat=valid[:idat-4]+valid[crc+4:]
        iend_body=b"IENDx"
        bad_iend=valid[:-12]+struct.pack(">I",1)+iend_body+struct.pack(">I",zlib.crc32(iend_body)&0xffffffff)
        mutations=(valid[:-12],valid[:-1],bad_crc,valid+b"trailing PNG bytes",
                   without_idat,bad_iend,valid[:33]+valid[8:33]+valid[33:],active_png_fixture(width=321))
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/"candidate.png"
            for data in mutations:
                path.write_bytes(data)
                self.assertIsNone(smoke.snapshot_active_scene_png(path,{}))
            self.assertEqual(list(Path(temporary).glob("active-capture-*.png")),[])

    def test_active_snapshot_rejects_stale_symlink_oversized_and_changing_candidate(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory=Path(temporary)
            path=directory/"candidate.png"
            path.write_bytes(active_png_fixture())
            self.assertIsNone(smoke.snapshot_active_scene_png(path,{path:path.stat().st_mtime_ns}))
            link=directory/"link.png"
            link.symlink_to(path)
            self.assertIsNone(smoke.snapshot_active_scene_png(link,{}))
            with path.open("ab") as stream:
                stream.truncate(smoke.TITLE_CAPTURE_MAX_BYTES+1)
            with mock.patch.object(smoke.os,"open") as opened:
                self.assertIsNone(smoke.snapshot_active_scene_png(path,{}))
                opened.assert_not_called()
            path.write_bytes(active_png_fixture())
            before=path.stat()
            changed=mock.Mock(**{key:getattr(before,key) for key in
                ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode")})
            changed.st_ctime_ns+=1
            with mock.patch.object(smoke.os,"fstat",side_effect=[before,changed]):
                self.assertIsNone(smoke.snapshot_active_scene_png(path,{}))
            replacement=directory/"replacement.png"
            replacement.write_bytes(active_png_fixture(b"replacement"))
            fstat=smoke.os.fstat
            calls=[0]
            def swapped(descriptor):
                value=fstat(descriptor)
                calls[0]+=1
                if calls[0]==2:
                    replacement.replace(path)
                return value
            with mock.patch.object(smoke.os,"fstat",side_effect=swapped):
                self.assertIsNone(smoke.snapshot_active_scene_png(path,{}))
            self.assertEqual(list(directory.glob("active-capture-*.png")),[])

    def test_active_snapshot_rejects_unknown_critical_chunk(self):
        valid=active_png_fixture()
        kind=b"ABCD"
        unknown=struct.pack(">I",0)+kind+struct.pack(">I",zlib.crc32(kind)&0xffffffff)
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/"critical.png"
            path.write_bytes(valid[:33]+unknown+valid[33:])
            self.assertIsNone(smoke.snapshot_active_scene_png(path,{}))

    def test_active_snapshot_rejects_nonconsecutive_idat(self):
        valid=active_png_fixture()
        start=valid.index(b"IDAT")
        size=int.from_bytes(valid[start-4:start],"big")
        stream=valid[start+4:start+4+size]
        def chunk(kind,body):
            return struct.pack(">I",len(body))+kind+body+struct.pack(">I",zlib.crc32(kind+body)&0xffffffff)
        split=(chunk(b"IDAT",stream[:len(stream)//2])+chunk(b"tEXt",b"fixture\x00gap")+
               chunk(b"IDAT",stream[len(stream)//2:]))
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/"split.png"
            path.write_bytes(valid[:start-4]+split+valid[start+size+8:])
            self.assertIsNone(smoke.snapshot_active_scene_png(path,{}))

    def test_active_snapshot_bounds_chunk_count(self):
        valid=active_png_fixture()
        chunk=b"tEXt"
        empty_chunk=struct.pack(">I",0)+chunk+struct.pack(">I",zlib.crc32(chunk)&0xffffffff)
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/"many.png"
            path.write_bytes(valid[:33]+empty_chunk*4096+valid[33:])
            self.assertIsNone(smoke.snapshot_active_scene_png(path,{}))

    def test_full_decoder_rejects_incomplete_or_trailing_deflate_stream(self):
        raw=bytes(224*(320*3+1))
        stream=zlib.compress(raw)
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/"stream.png"
            for bad in (stream[:-4],stream+b"trailing deflate bytes"):
                path.write_bytes(active_png_fixture(compressed=bad))
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke.decode_png(path)


class RetroArchSavePolicyRouteTests(unittest.TestCase):
    def test_cli_exposes_sram_policy_route(self):
        completed = smoke.subprocess.run(
            [smoke.sys.executable, str(Path(smoke.__file__)), "--help"],
            stdout=smoke.subprocess.PIPE, stderr=smoke.subprocess.PIPE,
            text=True, check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("sram-policies", completed.stdout)
        self.assertIn("periodic-save", completed.stdout)
        self.assertIn("focused-undo-control", completed.stdout)

    def test_fresh_guest_readback_is_decodable_from_native_state(self):
        readback = getattr(smoke, "public_save_guest_readback", None)
        self.assertTrue(callable(readback),
                        "fresh save-file consumption needs a native guest readback extractor")
        state_a = bytearray(RetroArchStateContainerTests._mvs_state(
            (0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6)))
        state_a[240:246] = bytes((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6))
        self.assertEqual(readback(bytes(state_a)), "B")
        state_a[240:246] = bytes(6)
        self.assertIsNone(readback(bytes(state_a)))

    def test_restore_history_parser_keeps_load_and_undo_payloads_distinct(self):
        parser = getattr(smoke, "parse_continuation_restore_states", None)
        self.assertTrue(callable(parser),
                        "load and undo-load need separately bound native restore payloads")
        state_a = RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
        state_b = RetroArchStateContainerTests._mvs_state(
            (0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6))

        def records(state):
            prefix = b"glueyneo: continuation "
            lines = [prefix + f"R {len(state)} 2 200".encode()]
            for offset in range(0, len(state), smoke.CONTINUATION_CHUNK_BYTES):
                chunk = state[offset:offset + smoke.CONTINUATION_CHUNK_BYTES]
                lines.append(prefix + f"M 0 {offset} ".encode() + chunk.hex().encode())
            return lines

        parsed = parser(b"\n".join(records(state_a) + records(state_b)) + b"\n")
        self.assertEqual(parsed, [state_a, state_b])

    def test_restore_payload_wait_handles_marker_before_final_chunk(self):
        state_a = RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
        state_b = RetroArchStateContainerTests._mvs_state(
            (0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6))

        def records(state):
            prefix = b"glueyneo: continuation "
            lines = [prefix + f"R {len(state)} 2 200".encode()]
            for offset in range(0, len(state), smoke.CONTINUATION_CHUNK_BYTES):
                chunk = state[offset:offset + smoke.CONTINUATION_CHUNK_BYTES]
                lines.append(prefix + f"M 0 {offset} ".encode() + chunk.hex().encode())
            return lines

        partial_tail = (b"\n".join(records(state_a) + records(state_b)[:-1]) +
                        b"\n" + records(state_b)[-1][:100])
        parser = smoke.parse_continuation_restore_states
        with self.assertRaises(smoke.SmokeBlocked):
            parser(partial_tail)
        self.assertEqual(parser(partial_tail, allow_partial_tail=True), [state_a])
        complete = b"\n".join(records(state_a) + records(state_b)) + b"\n"
        process = mock.Mock(returncode=None)
        process.poll.return_value = None
        with mock.patch.object(smoke, "read_frontend_log",
                               side_effect=[partial_tail, complete]), \
             mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke.time, "sleep"):
            restored = smoke.wait_for_continuation_restore_states(
                Path("private.log"), 2, process, time.monotonic() + 1)
        self.assertEqual(restored, [state_a, state_b])

    def test_undo_load_accepts_preload_b_history_after_it_advanced_past_saved_b_file(self):
        validate = getattr(smoke, "validate_undo_load_restore_history", None)
        self.assertTrue(callable(validate),
                        "undo-load must validate its real pre-load B snapshot")
        def state(save_bytes, guest_bytes):
            value = bytearray(RetroArchStateContainerTests._mvs_state(save_bytes))
            memory_start, _ = smoke._mvs_state_memory_bounds(bytes(value))
            value[memory_start:memory_start + 6] = guest_bytes
            return bytes(value), memory_start

        state_a, _ = state((0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC),
                           (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
        saved_b, memory_start = state((0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6),
                                      (0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6))
        undo_b = bytearray(saved_b)
        undo_b[memory_start + 6] ^= 1  # B continued before the later load captured undo.
        result = validate([state_a, bytes(undo_b)], state_a)
        self.assertEqual(result["undo_guest_readback"], "B")
        self.assertEqual(result["undo_sram_outcome"], "B")
        self.assertTrue(result["distinct_non_sram_machine_state"])
        undo_a = bytearray(state_a)
        undo_a[memory_start + 6] ^= 1
        invalid = (("duplicate load", [state_a, state_a]),
                   ("wrong guest branch", [state_a, bytes(undo_a)]))
        for label, bad_restores in invalid:
            with self.subTest(label=label), self.assertRaises(smoke.SmokeBlocked):
                validate(bad_restores, state_a)

    def test_focused_undo_requires_b_sram_but_allows_empty_initial_readback(self):
        validate = getattr(smoke, "validate_focused_undo_load_history", None)
        self.assertTrue(callable(validate),
                        "focused undo must still prove B SRAM without requiring a seeded file")
        state_a = RetroArchStateContainerTests._mvs_state(
            (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
        undo_b = bytearray(RetroArchStateContainerTests._mvs_state(
            (0xA1, 0xB2, 0xC3, 0xD4, 0xE5, 0xF6)))
        memory_start, _ = smoke._mvs_state_memory_bounds(bytes(undo_b))
        undo_b[memory_start + 6] = 1  # Distinct non-SRAM live history.
        result = validate([state_a, bytes(undo_b)], state_a)
        self.assertIsNone(result["undo_guest_readback"])
        self.assertEqual(result["undo_sram_outcome"], "B")
        self.assertTrue(result["distinct_non_sram_machine_state"])
        wrong_sram = bytearray(undo_b)
        for offset, value in zip((0, 1, 0x1234, 0x1235, 0xFFFE, 0xFFFF),
                                 (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC)):
            wrong_sram[memory_start + 0x10000 + offset] = value
        with self.assertRaises(smoke.SmokeBlocked):
            validate([state_a, bytes(wrong_sram)], state_a)

    def test_operation_matrix_fails_closed_for_autosave_restore_and_external_writes(self):
        validator = getattr(smoke, "validate_continuation_operation_matrix", None)
        self.assertTrue(callable(validator),
                        "frontend route selection needs a fail-closed operation matrix")
        self.assertEqual(validator("sram-policies", state_operations=True,
                                   autosave_interval=0), "sram-policies")
        self.assertEqual(validator("focused-undo-control", state_operations=True,
                                   autosave_interval=0), "focused-undo-control")
        self.assertEqual(validator("periodic-save", state_operations=False,
                                   autosave_interval=1), "periodic-save")
        invalid = (
            {"route": "sram-policies", "state_operations": True,
             "autosave_interval": 1},
            {"route": "periodic-save", "state_operations": True,
             "autosave_interval": 1},
            {"route": "periodic-save", "state_operations": False,
             "autosave_interval": 1, "external_sram_write": True},
        )
        for options in invalid:
            with self.subTest(options=options), self.assertRaises(smoke.SmokeBlocked):
                validator(**options)

    def test_periodic_config_is_separate_and_pins_normal_sram_policy(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work, captures = root / "work", root / "captures"
            savefiles, savestates = root / "savefiles", root / "savestates"
            for directory in (work, captures, savefiles, savestates):
                directory.mkdir()
            path = smoke.write_frontend_config(
                work, captures, savefiles=savefiles, savestates=savestates,
                periodic_save=True, autosave_interval=1, null_audio=True)
            config = path.read_text()
            self.assertIn('autosave_interval = "1"', config)
            self.assertIn('block_sram_overwrite = "false"', config)
            self.assertIn('input_save_state = "nul"', config)
            self.assertIn('input_load_state = "nul"', config)
            self.assertIn('input_menu_toggle = "nul"', config)
            self.assertIn('input_exit_emulator = "escape"', config)
            self.assertIn('save_file_compression = "false"', config)
            self.assertTrue(smoke.validate_active_config_destinations(
                config, work, captures, savefiles=savefiles, savestates=savestates,
                periodic_save=True, autosave_interval=1))
            for invalid in (
                    config.replace('autosave_interval = "1"', 'autosave_interval = "0"'),
                    config.replace('input_load_state = "nul"', 'input_load_state = "f4"'),
                    config.replace('block_sram_overwrite = "false"',
                                   'block_sram_overwrite = "true"'),
                    config.replace('input_exit_emulator = "escape"',
                                   'input_exit_emulator = "nul"'),
                    config.replace('save_file_compression = "false"',
                                   'save_file_compression = "true"')):
                self.assertFalse(smoke.validate_active_config_destinations(
                    invalid, work, captures, savefiles=savefiles, savestates=savestates,
                    periodic_save=True, autosave_interval=1))

    def test_periodic_save_transaction_observes_live_a_then_b_before_clean_exit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            process = mock.Mock(pid=4321, returncode=0)
            keys = mock.Mock()
            identity = {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            executable, core = Path("RetroArch"), Path("core")
            content, observed, witness = Path("content"), Path("observed"), Path("witness")
            digest = hashlib.sha256(b"config").hexdigest()
            config = root / "writer" / "retroarch.cfg"
            captures = root / "writer" / "captures"
            events = []
            route_options = {}
            reset_a = {"successful_video_sequence": 2, "sampled_mask": 64,
                       "observation_epoch": 2, "reset_trigger_video_sequence": 1,
                       "reset_action": "RetroArch Command > Reset"}
            reset_b = {"successful_video_sequence": 2, "sampled_mask": 128,
                       "observation_epoch": 3, "reset_trigger_video_sequence": 1,
                       "reset_action": "RetroArch Command > Reset"}
            seed = {"status": "persisted", "bytes": 65536, "sha256": "a" * 64,
                    "sram_outcome": "A", "frontend_pid": 1111}
            initial_snapshot = {"name": "public-save.srm", "size": 65536,
                                "mtime_ns": 100, "sha256": "a" * 64,
                                "sram_outcome": "A"}
            seed_identity = {"status": "frontend-seed-verified", "sha256": "a" * 64,
                             "bytes": 65536, "sram_outcome": "A",
                             "seed_frontend_pid": 1111, "savefile_name": "public-save.srm"}
            seed_reader = {"status": "consumed-before-write", "pid": 1001,
                           "guest_readback": "A"}
            startup = {"status": "seed-loaded-before-write-input",
                       "first_video_sequence": 1, "first_input_mask": 0,
                       "observation_epoch": 1}
            update = {"status": "updated-before-exit", "before_sha256": "a" * 64,
                      "after_sha256": "b" * 64, "before_mtime_ns": 100,
                      "after_mtime_ns": 200, "bytes": 65536,
                      "sram_outcome": "B", "owned_process_alive": True}
            clean_b = {"status": "persisted", "sha256": "b" * 64,
                       "bytes": 65536, "sram_outcome": "B"}
            reader = {"status": "consumed-before-write", "pid": 8765,
                      "guest_readback": "B"}
            owner = mock.Mock(process=process, deadline=100,
                              config_digest=digest, exit_code=0)
            owner.start.return_value = owner
            owner.quit.side_effect = lambda _timeout: events.append("clean-exit") or 0

            def work_tree(work, save_root, **options):
                route_options.update(options)
                return config, captures

            def reset(keys_arg, mask, *_args, **_kwargs):
                events.append(f"reset-{mask}")
                return reset_a if mask == 64 else reset_b

            def ready(*_args):
                events.append("startup-neutral-frame")
                return startup

            owner.ready.side_effect = ready

            def wait_update(save_root, before, owned, outcome, _deadline):
                events.append("update-b-live")
                self.assertIs(before, initial_snapshot)
                self.assertIs(owned, process)
                self.assertEqual(outcome, "B")
                return update

            def stop(owned, bundle_id, timeout):
                events.append("clean-exit")
                self.assertIs(owned, process)
                self.assertEqual(bundle_id, identity["bundle_id"])
                self.assertEqual(timeout, 45)
                return 0

            with mock.patch.object(smoke, "_continuation_identity", return_value=(
                    executable, core, content, observed, identity, digest,
                    digest, digest)), \
                 mock.patch.object(smoke, "validate_continuation_operation_matrix",
                                   return_value="periodic-save"), \
                 mock.patch.object(smoke, "_run_sram_seed_frontend",
                                   return_value=seed) as make_seed, \
                 mock.patch.object(smoke, "validate_periodic_seed_file",
                                   return_value=seed_identity) as check_seed, \
                 mock.patch.object(smoke, "_run_fresh_sram_reader",
                                   side_effect=[seed_reader, reader]) as readers, \
                 mock.patch.object(smoke, "frontend_sram_snapshot",
                                   side_effect=[initial_snapshot] * 4), \
                 mock.patch.object(smoke, "_continuation_work_tree", side_effect=work_tree), \
                 mock.patch.object(smoke, "read_private_regular_file", return_value=b"config"), \
                 mock.patch.object(smoke, "OwnedContinuationFrontend",
                                   return_value=owner) as owner_type, \
                 mock.patch.object(smoke, "_start_continuation_frontend",
                                   return_value=(process, 100, digest)), \
                 mock.patch.object(smoke, "sha256", return_value=digest), \
                 mock.patch.object(smoke, "HeldMVSKeys") as keys_type, \
                 mock.patch.object(smoke, "reset_guest_under_mask", side_effect=reset), \
                 mock.patch.object(smoke, "wait_for_periodic_save_update",
                                   side_effect=wait_update), \
                 mock.patch.object(smoke, "running_retroarch_pids", return_value={process.pid}), \
                 mock.patch.object(smoke, "frontend_exited", return_value=False), \
                 mock.patch.object(smoke, "_clean_exit_sram", return_value=clean_b):
                keys_type.return_value.__enter__.return_value = keys
                result = smoke._run_periodic_save_transaction(
                    mock.Mock(timeout=45, witness=witness), root, {})

            self.assertEqual(route_options, {
                "state_route": False, "periodic_save": True,
                "autosave_interval": 1,
            })
            make_seed.assert_called_once()
            owner_type.assert_called_once()
            owner.start.assert_called_once_with()
            owner.ready.assert_called_once()
            owner.quit.assert_called_once_with(45)
            owner.cleanup.assert_called_once_with()
            check_seed.assert_called_once_with(seed, initial_snapshot)
            self.assertEqual(readers.call_args_list[0].kwargs["expected"], "A")
            self.assertEqual(readers.call_args_list[1].kwargs["expected"], "B")
            self.assertEqual(events, ["startup-neutral-frame", "reset-64",
                                      "reset-128", "update-b-live", "clean-exit"])
            self.assertEqual(result["seed"], seed)
            self.assertEqual(result["seed_identity"], seed_identity)
            self.assertEqual(result["seed_reader"], seed_reader)
            self.assertEqual(result["startup"], startup)
            self.assertEqual(result["periodic_update"], update)
            self.assertEqual(result["writer"]["guest_branches"], ["A", "B"])
            self.assertEqual(result["writer"]["initial_reset_epoch"], 2)
            self.assertEqual(result["writer"]["reset_epoch"], 3)
            self.assertEqual(result["fresh_reader"], reader)

    def test_sram_seed_requires_live_a_witness_then_uses_policy_exit_path(self):
        for tail in (b"", b"[INFO] [Audio] pending", b"incomplete-required"):
            with self.subTest(tail=tail):
                self._sram_seed_requires_live_a_witness_then_uses_policy_exit_path(tail)

    def _sram_seed_requires_live_a_witness_then_uses_policy_exit_path(self, tail):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            savefiles = root / "savefiles"
            savefiles.mkdir()
            work = root / "sram-seed-seed"
            writer = work / "writer"
            config = writer / "retroarch.cfg"
            process = mock.Mock(pid=4321, returncode=0)
            owner = mock.Mock(process=process, deadline=100,
                              config_digest=hashlib.sha256(b"config").hexdigest(),
                              exit_code=0)
            identity = {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            digest = hashlib.sha256(b"config").hexdigest()
            options = {}
            startup = {"first_video_sequence": 1, "observation_epoch": 1}
            state_mem = RetroArchStateContainerTests._mvs_state(
                (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC),
                (0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC))
            state_sram = smoke.extract_mvs_save_ram(state_mem)
            state = {"mem": state_mem, "sram_outcome": "A", "container_sha256": "a" * 64}
            persisted = {"status": "persisted", "bytes": len(state_sram),
                         "sha256": hashlib.sha256(state_sram).hexdigest(), "sram_outcome": "A"}
            events = []
            mvs_frames = [
                {"successful_video_sequence": sequence, "sampled_mask": 64,
                 "observation_epoch": epoch}
                for sequence, epoch in ((1, 1), (1, 2), (2, 2))]

            def work_tree(work_dir, save_root, **kwargs):
                options.update(kwargs)
                self.assertEqual(save_root, savefiles)
                (work_dir / "savestates").mkdir()
                return config, work_dir / "captures"

            with contextlib.ExitStack() as patches:
                patches.enter_context(mock.patch.object(
                    smoke, "_continuation_work_tree", side_effect=work_tree))
                owner_type = patches.enter_context(mock.patch.object(
                    smoke, "OwnedContinuationFrontend", return_value=owner))
                collector_type = patches.enter_context(mock.patch.object(
                    smoke, "MVSObservationCollector"))
                patches.enter_context(mock.patch.object(
                    smoke, "preflight_keyboard_posting",
                    side_effect=AssertionError("seed must be process-local")))
                patches.enter_context(mock.patch.object(
                    smoke, "HeldMVSKeys",
                    side_effect=AssertionError("seed must not post host keys")))
                patches.enter_context(mock.patch.object(
                    smoke, "reset_guest_under_mask",
                    side_effect=AssertionError("reset must use owned stdin")))
                patches.enter_context(mock.patch.object(
                    smoke, "_save_state_file",
                    side_effect=AssertionError("save must use owned stdin")))
                def reset_menu_call(_process, *, log):
                    events.append(("reset", log))
                    return {"reset_action": "RetroArch stdin RESET"}

                reset_menu = patches.enter_context(mock.patch.object(
                    smoke, "invoke_native_reset_menu", side_effect=reset_menu_call))
                patches.enter_context(mock.patch.object(
                    smoke, "mvs_observation_epoch_count", return_value=1))
                def wait_for_epoch(*_args, **_kwargs):
                    events.append(("epoch", 2))
                    return 2

                patches.enter_context(mock.patch.object(
                    smoke, "wait_for_new_mvs_observation_epoch",
                    side_effect=wait_for_epoch))
                def wait_for_mask(*_args, **_kwargs):
                    frame = mvs_frames.pop(0)
                    events.append(("mask", frame["successful_video_sequence"],
                                   frame["observation_epoch"]))
                    return frame

                wait_mask = patches.enter_context(mock.patch.object(
                    smoke, "wait_for_mvs_completed_mask", side_effect=wait_for_mask))
                def wait_paused(*_args, **_kwargs):
                    events.append(("paused",))

                paused_check = patches.enter_context(mock.patch.object(
                    smoke, "_wait_for_private_paused_mvs_frontend", side_effect=wait_paused))
                def start_replay_call(_owner, _path, masks):
                    mask = masks[1]
                    events.append(("replay", mask))
                    return {"sha256": ("1" if mask else "2") * 64,
                            "callback_sample_count": len(masks) - 1}

                start_replay = patches.enter_context(mock.patch.object(
                    smoke, "start_private_bsv_replay", side_effect=start_replay_call))
                def retire_replay_call(_path, _sha256):
                    events.append(("retire",))
                    return "seed.halted" if len([e for e in events if e[0] == "retire"]) == 1 else "neutral.halted"

                retire_replay = patches.enter_context(mock.patch.object(
                    smoke, "retire_private_bsv_replay", side_effect=retire_replay_call))
                clock = [0.0]
                patches.enter_context(mock.patch.object(
                    smoke.time, "monotonic", side_effect=lambda: clock[0]))
                patches.enter_context(mock.patch.object(
                    smoke.time, "sleep", side_effect=lambda _seconds: clock.__setitem__(0, clock[0] + 10)))
                patches.enter_context(mock.patch.object(smoke, "frontend_exited", return_value=False))
                encoded = LiveAudioFrameSnapshotTests.FIRST.replace(b"1 0 202752", b"1 64 202752")
                pending = (LiveAudioFrameSnapshotTests.SECOND[:-8]
                           if tail == b"incomplete-required" else tail)
                def read_seed_log(path):
                    if path == writer / "process-output.log":
                        # The macOS mirror can lag at pause while the owned
                        # logger has flushed the complete baseline callback.
                        return encoded + LiveAudioFrameSnapshotTests.SECOND[:-8]
                    self.assertEqual(path, writer / "retroarch.log")
                    return encoded + pending

                patches.enter_context(mock.patch.object(
                    smoke, "read_frontend_log", side_effect=read_seed_log))
                neutral_rows = patches.enter_context(mock.patch.object(
                    smoke, "wait_for_private_frontend_frame_rows",
                    return_value=[{"sequence": 1, "sampled_mask": 64},
                                  {"sequence": 2, "sampled_mask": 0}]))
                save_state = patches.enter_context(mock.patch.object(
                    smoke, "save_private_process_local_state", return_value=state))
                patches.enter_context(mock.patch.object(
                    smoke, "frontend_sram_snapshot", side_effect=[None, None]))
                patches.enter_context(mock.patch.object(
                    smoke, "validate_final_policy_sram",
                    return_value={"live_disk_bytes_match": True}))
                patches.enter_context(mock.patch.object(
                    smoke, "sha256", return_value=digest))
                patches.enter_context(mock.patch.object(
                    smoke, "_clean_exit_sram", return_value=persisted))
                collector_type.return_value.drain.return_value = []
                owner.send.side_effect = lambda command: events.append(("send", command))
                def query_status(command):
                    events.append(("query", command))
                    return "GET_STATUS PAUSED CONTENTLESS"

                owner.query.side_effect = query_status
                owner.ready.return_value = startup
                owner.quit.return_value = 0
                if tail == b"incomplete-required":
                    with self.assertRaisesRegex(smoke.SmokeBlocked, "fixed boundary"):
                        smoke._run_sram_seed_frontend(
                            mock.Mock(timeout=45), base=root, run_id="seed",
                            executable=Path("RetroArch"), core=Path("core"),
                            content=Path("content"), observed_core=Path("observed"),
                            identity=identity, observed_digest="c" * 64,
                            witness=Path("witness"), witness_digest="d" * 64,
                            content_digest="e" * 64, savefiles=savefiles)
                    save_state.assert_not_called()
                    self.assertEqual(owner.send.call_args_list.count(mock.call("FRAMEADVANCE")), 3,
                                     "no neutral frame may be requested from an incomplete baseline")
                    return
                result = smoke._run_sram_seed_frontend(
                    mock.Mock(timeout=45), base=root, run_id="seed",
                    executable=Path("RetroArch"), core=Path("core"),
                    content=Path("content"), observed_core=Path("observed"),
                    identity=identity, observed_digest="c" * 64,
                    witness=Path("witness"), witness_digest="d" * 64,
                    content_digest="e" * 64, savefiles=savefiles)

            self.assertEqual(options, {
                "state_route": True, "periodic_save": False,
                "autosave_interval": 0,
                "catalog_core": Path("observed"), "catalog_core_sha256": "c" * 64,
            })
            self.assertTrue(owner_type.call_args.kwargs["catalog_required"])
            owner.ready.assert_called_once()
            reset_menu.assert_called_once_with(process, log=writer / "retroarch.log")
            self.assertEqual(wait_mask.call_count, 3)
            self.assertEqual(neutral_rows.call_args.args[0], writer / "retroarch.log")
            self.assertEqual([call.args[2] for call in wait_mask.call_args_list],
                             [-1, -1, 1])
            self.assertEqual(owner.send.call_args_list, [
                mock.call("PAUSE_TOGGLE"), mock.call("FRAMEADVANCE"),
                mock.call("FRAMEADVANCE"), mock.call("FRAMEADVANCE"),
                mock.call("HALT_REPLAY"), mock.call("FRAMEADVANCE")])
            self.assertLess(events.index(("send", "PAUSE_TOGGLE")),
                            events.index(("paused",)))
            self.assertLess(events.index(("paused",)),
                            events.index(("replay", 64)))
            self.assertLess(events.index(("mask", 1, 1)),
                            events.index(("query", "GET_STATUS")))
            self.assertLess(events.index(("query", "GET_STATUS")),
                            events.index(("reset", writer / "retroarch.log")))
            self.assertLess(events.index(("reset", writer / "retroarch.log")),
                            events.index(("epoch", 2)))
            self.assertLess(events.index(("epoch", 2)), events.index(("mask", 1, 2)))
            query_indices = [index for index, event in enumerate(events)
                             if event == ("query", "GET_STATUS")]
            self.assertEqual(len(query_indices), 2)
            self.assertLess(events.index(("mask", 2, 2)), query_indices[1])
            self.assertEqual(owner.query.call_args_list,
                             [mock.call("GET_STATUS"), mock.call("GET_STATUS")])
            self.assertLess(query_indices[1], events.index(("retire",)))
            self.assertLess(events.index(("retire",)),
                            events.index(("replay", 0)))
            self.assertEqual(start_replay.call_args_list[0].args[2][1], 64)
            self.assertEqual(start_replay.call_args_list[1].args[2], [0, 0])
            self.assertEqual([call.args[2] for call in save_state.call_args_list],
                             [writer / "savestates" / "content.state"])
            self.assertTrue(save_state.call_args.kwargs["after_frame_advance"])
            self.assertEqual(retire_replay.call_count, 2)
            paused_check.assert_called_once()
            self.assertIn("input_replay", result)
            owner_type.assert_called_once()
            owner.start.assert_called_once_with()
            owner.quit.assert_called_once_with(45)
            owner.cleanup.assert_called_once_with()
            self.assertEqual(result["pre_exit_sram_outcome"], "A")
            self.assertEqual(result["pre_exit_state_sha256"], "a" * 64)
            self.assertEqual(result["reset_trigger_video_sequence"], 1)
            self.assertEqual(result["reset_action"], "RetroArch stdin RESET")
            self.assertEqual(result["sha256"], persisted["sha256"])

    def test_process_local_state_save_halts_replay_before_exact_state_file_boundary(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            savestates = root / "savestates"
            savestates.mkdir(mode=0o700)
            state_path = savestates / "game.state"
            process = mock.Mock(returncode=None, stdin=io.BytesIO())
            process.poll.return_value = None
            process._glueyneo_guest_ready = True
            process._glueyneo_command_trace = []
            owner = object.__new__(smoke.OwnedContinuationFrontend)
            owner.process_local = True
            owner.process = process
            owner.deadline = time.monotonic() + 1
            container, mem = b"private RASTATE", b"private GNST"

            with contextlib.ExitStack() as patches:
                patches.enter_context(mock.patch.object(
                    smoke, "read_frontend_log", return_value=b""))
                event_wait = patches.enter_context(mock.patch.object(
                    smoke, "_wait_continuation_event_count",
                    return_value=[("S", (len(container), 2, 20))]))
                rastate_wait = patches.enter_context(mock.patch.object(
                    smoke, "_wait_for_private_rastate",
                    return_value={"container": container, "mem": mem,
                                  "container_sha256": "a" * 64,
                                  "mem_sha256": "b" * 64}))
                patches.enter_context(mock.patch.object(
                    smoke, "public_save_guest_sram_outcome", return_value=None))
                patches.enter_context(mock.patch.object(
                    smoke, "public_save_guest_readback", return_value={"status": "unknown"}))

                result = smoke.save_private_process_local_state(
                    owner, root / "retroarch.log", state_path, time.time_ns(),
                    after_frame_advance=True, require_public_sram=False)

            self.assertEqual(process.stdin.getvalue(),
                             b"PAUSE_TOGGLE\nHALT_REPLAY\nSAVE_STATE\n")
            self.assertEqual(process._glueyneo_command_trace,
                             ["PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE"])
            self.assertEqual(event_wait.call_args.args[1:3], ("S", 1))
            rastate_wait.assert_called_once()
            self.assertEqual(result["container"], container)
            self.assertEqual(result["mem"], mem)

            with mock.patch.object(smoke, "read_frontend_log", return_value=b""), \
                    mock.patch.object(smoke, "_wait_continuation_event_count",
                                      return_value=[("S", (len(container), 0, 20))]), \
                    mock.patch.object(smoke, "_wait_for_private_rastate") as forbidden_read:
                process = mock.Mock(returncode=None, stdin=io.BytesIO())
                process.poll.return_value = None
                owner.process = process
                with self.assertRaisesRegex(smoke.SmokeBlocked, "completed-frame marker"):
                    smoke.save_private_process_local_state(
                        owner, root / "retroarch.log", state_path, time.time_ns(),
                        after_frame_advance=False, require_public_sram=False)
                forbidden_read.assert_not_called()

    def test_continuation_exit_uses_configured_escape_command(self):
        process = mock.Mock(pid=4321)
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "HeldMVSKeys") as keys_type, \
             mock.patch.object(smoke, "press_owned_key") as press, \
             mock.patch.object(smoke.time, "sleep") as sleep, \
             mock.patch.object(smoke, "reap_frontend", return_value=0), \
             mock.patch.object(smoke, "frontend_returncode", return_value=0), \
             mock.patch.object(smoke, "running_retroarch_pids", return_value=set()), \
             mock.patch.object(smoke, "request_frontend_quit") as app_quit:
            keys_type.return_value.__enter__.return_value = "owned-keys"
            result = smoke._stop_continuation_frontend(
                process, smoke.EXPECTED_BUNDLE_IDENTIFIER, 5)
        self.assertEqual(result, 0)
        press.assert_called_once_with(
            "owned-keys", smoke.QUIT_KEY_CODE, smoke.KEY_HOLD_SECONDS)
        sleep.assert_called_once_with(smoke.KEY_GAP_SECONDS)
        app_quit.assert_not_called()

    def test_read_only_continuation_quit_uses_the_owned_application_identity(self):
        process = mock.Mock(pid=4321)
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "request_frontend_quit", return_value=True) as app_quit, \
             mock.patch.object(smoke, "frontend_returncode", return_value=0), \
             mock.patch.object(smoke, "running_retroarch_pids", return_value=set()):
            result = smoke._quit_continuation_application(
                process, smoke.EXPECTED_BUNDLE_IDENTIFIER, 5)
        self.assertEqual(result, 0)
        app_quit.assert_called_once_with(
            smoke.EXPECTED_BUNDLE_IDENTIFIER, process, 5)

    def test_menu_key_pulses_leave_a_release_interval(self):
        keys = object()
        with mock.patch.object(smoke, "press_owned_key") as press, \
             mock.patch.object(smoke.time, "sleep") as sleep:
            smoke.press_owned_menu_key(keys, smoke.MENU_DOWN_KEY_CODE)
        press.assert_called_once_with(
            keys, smoke.MENU_DOWN_KEY_CODE, smoke.KEY_HOLD_SECONDS)
        sleep.assert_called_once_with(smoke.KEY_GAP_SECONDS)

    def test_quick_menu_undo_action_uses_the_pinned_direct_state_row_order(self):
        keys = object()
        with mock.patch.object(smoke, "press_owned_menu_key") as press, \
             mock.patch.object(smoke.time, "sleep") as sleep:
            smoke.activate_owned_menu_item(keys, smoke.UNDO_LOAD_MENU_DOWN_PRESSES)
        press.assert_has_calls([
            mock.call(keys, smoke.MENU_TOGGLE_KEY_CODE),
            *[mock.call(keys, smoke.MENU_DOWN_KEY_CODE)
              for _ in range(smoke.UNDO_LOAD_MENU_DOWN_PRESSES)],
            mock.call(keys, smoke.MENU_CONFIRM_KEY_CODE),
        ])
        self.assertEqual(press.call_count, smoke.UNDO_LOAD_MENU_DOWN_PRESSES + 2)
        sleep.assert_called_once_with(smoke.FOCUS_SETTLE_SECONDS)

    def test_native_save_state_script_targets_the_owned_pid_and_pinned_menu_item(self):
        script = smoke.native_save_state_menu_script(1234)
        self.assertIn("unix id is 1234", script)
        self.assertIn('menu bar item "Command" of menu bar 1', script)
        self.assertIn('menu item "Save State" of menu 1 of menu item "Save State Options"', script)
        self.assertIn("set dismissWindow to window 1", script)
        self.assertIn("set dismissPosition to position of dismissWindow", script)
        self.assertIn("set dismissSize to size of dismissWindow", script)
        self.assertIn("click at {dismissX, dismissY}", script)
        self.assertLess(script.index("set dismissPosition to position of dismissWindow"),
                        script.index('click menu bar item "Command"'))
        self.assertGreater(script.index("click at {dismissX, dismissY}"),
                           script.index('menu item "Save State"'))
        self.assertTrue(script.endswith("end tell"))
        load_script = smoke.native_state_menu_script(1234, "Load State")
        self.assertIn('menu item "Load State" of menu 1 of menu item "Save State Options"',
                      load_script)
        self.assertIn("click at {dismissX, dismissY}", load_script)
        reset_script = smoke.native_reset_menu_script(1234)
        self.assertIn('click commandMenuBarItem', reset_script)
        self.assertIn('click menu item "Reset" of menu 1 of menu bar item "Command"',
                      reset_script)
        self.assertLess(reset_script.index("set dismissPosition to position of dismissWindow"),
                        reset_script.index("click commandMenuBarItem"))
        self.assertIn('"MENU_WINDOW_GEOMETRY="', reset_script)
        self.assertIn('"RESET_MENU_CONFIRMED"', reset_script)
        self.assertNotIn("click at {dismissX, dismissY}", reset_script)
        self.assertGreater(reset_script.index("MENU_WINDOW_GEOMETRY="),
                           reset_script.index('menu item "Reset"'))
        self.assertTrue(reset_script.endswith("end tell"))
        for invalid_pid in (0, -1, True, "1234"):
            with self.subTest(pid=invalid_pid), self.assertRaises(smoke.SmokeBlocked):
                smoke.native_save_state_menu_script(invalid_pid)
            with self.subTest(reset_pid=invalid_pid), self.assertRaises(smoke.SmokeBlocked):
                smoke.native_reset_menu_script(invalid_pid)
        for invalid_action in ("Undo Load State", "", None, []):
            with self.subTest(action=invalid_action), self.assertRaises(smoke.SmokeBlocked):
                smoke.native_state_menu_script(1234, invalid_action)

    def test_native_reset_samples_owned_process_while_menu_action_is_pending(self):
        process = mock.Mock(pid=1234)
        action = mock.Mock(returncode=0)
        mouse_probe = {
            "event_locations_global": [[486.0, 620.0], [486.0, 620.0]],
            "pointer_readback": {"status": "read", "quartz_global": [486.0, 620.0]},
            "owned_frontmost_after_click": True,
        }
        action.communicate.side_effect = [
            subprocess.TimeoutExpired(["osascript"], 0.75),
            (b"MENU_WINDOW_GEOMETRY=86,20,800,1200\nRESET_MENU_CONFIRMED\n", b""),
        ]
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                 mock.patch.object(smoke, "frontmost_pid", return_value=1234), \
                 mock.patch.object(smoke, "focus_owned_frontend") as focus, \
                 mock.patch.object(smoke.subprocess, "Popen", return_value=action) as popen, \
             mock.patch.object(smoke, "post_owned_mouse_click") as dismiss, \
                 mock.patch.object(smoke, "take_owned_process_sample",
                                   return_value={"status": "sampled", "bytes": 100,
                                                 "sha256": "a" * 64}) as sample, \
                 mock.patch.object(smoke.time, "monotonic", side_effect=[1.0, 1.75]):
                dismiss.return_value = mouse_probe
                result = smoke.invoke_native_reset_menu(process, log=log)
        self.assertEqual(result["activation"], "accessible menu-item click returned")
        self.assertEqual(result["dismissal"], "frontmost-owned global HID click posted")
        self.assertEqual(result["pending_sample"]["status"], "sampled")
        self.assertEqual(result["mouse_event_probe"], mouse_probe)
        focus.assert_called_once_with(process)
        dismiss.assert_called_once_with(1234, 486, 620)
        sample.assert_called_once_with(process, log.parent)
        self.assertEqual(popen.call_args.args[0][:2], ["/usr/bin/osascript", "-e"])
        action.communicate.assert_has_calls([
            mock.call(timeout=smoke.RESET_PENDING_SAMPLE_DELAY_SECONDS),
            mock.call(timeout=smoke.NATIVE_MENU_ACTION_TIMEOUT_SECONDS -
                      smoke.RESET_PENDING_SAMPLE_DELAY_SECONDS),
        ])

    def test_native_reset_failure_keeps_a_path_redacted_apple_event_summary(self):
        process = mock.Mock(pid=1234)
        with tempfile.TemporaryDirectory() as temporary:
            private_dir = Path(temporary) / "private-output"
            private_dir.mkdir()
            log = private_dir / "retroarch.log"
            action = mock.Mock(returncode=1)
            action.communicate.return_value = (
                b"", f"System Events: missing menu {private_dir}/Command".encode())
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                 mock.patch.object(smoke, "frontmost_pid", return_value=1234), \
                 mock.patch.object(smoke.subprocess, "Popen", return_value=action):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.invoke_native_reset_menu(process, log=log)
        summary = raised.exception.diagnostic["stderr_summary"]
        self.assertIn("System Events: missing menu", summary)
        self.assertNotIn(temporary, summary)

    def test_pending_native_reset_takes_one_bounded_owned_process_sample(self):
        process = mock.Mock(pid=1234)
        log = Path("/private/tmp/writer/retroarch.log")
        sampled_bytes = b"Process: RetroArch [1234]\nThread 0: runloop sample\n"

        def sample_process(command, **kwargs):
            Path(command[-1]).write_bytes(sampled_bytes)
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                 mock.patch.object(smoke, "read_frontend_log", return_value=b"running"), \
                 mock.patch.object(smoke, "mvs_observation_epoch_count", return_value=1), \
                 mock.patch.object(smoke.time, "monotonic",
                                   side_effect=[0.0, 0.0, 0.1, 0.8]), \
                 mock.patch.object(smoke.time, "sleep"), \
                 mock.patch.object(smoke.subprocess, "run", side_effect=sample_process) as run:
                result = smoke.sample_owned_process_if_reset_pending(
                    log, 1, process, 5.0)
        self.assertEqual(result["status"], "sampled")
        self.assertEqual(result["bytes"], len(sampled_bytes))
        self.assertEqual(result["sha256"], hashlib.sha256(sampled_bytes).hexdigest())
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0][:4],
                         ["/usr/bin/sample", "1234",
                          str(smoke.RESET_PENDING_SAMPLE_SECONDS), "10"])
        self.assertEqual(run.call_args.kwargs["timeout"],
                         smoke.RESET_PENDING_SAMPLE_TIMEOUT_SECONDS)

    def test_fresh_reader_state_capture_can_use_the_frontend_menu_action(self):
        keys, process = object(), object()
        saved_state = [{"name": "public-save.state", "mem_sha256": "b" * 64}]
        with mock.patch.object(smoke, "invoke_native_save_state_menu") as save_menu, \
             mock.patch.object(smoke, "press_owned_key") as hotkey, \
             mock.patch.object(smoke, "_wait_continuation_event_count",
                               return_value=[("S", (224113, 1, 2)),
                                             ("R", (224113, 1, 2)),
                                             ("F", (0, 0, 1, 1)),
                                             ("S", (224113, 10, 20))]), \
             mock.patch.object(smoke, "public_state_file_identity_snapshot",
                               return_value={}) as snapshot, \
             mock.patch.object(smoke, "wait_for_changed_public_state_files",
                               return_value=(saved_state, ["public-save.state"])) as changed:
            result = smoke._save_state_file(
                keys, Path("retroarch.log"), Path("savestates"), 1, 0,
                process, 10, via_native_menu=True, event_count=2)
        self.assertEqual(result, saved_state)
        save_menu.assert_called_once_with(process)
        hotkey.assert_not_called()
        self.assertTrue(saved_state[0]["save_file_changed"])
        snapshot.assert_called_once_with(Path("savestates"))
        self.assertEqual(changed.call_args.args[:4],
                         (Path("savestates"), 1, 0, {}))

    def test_periodic_save_requires_matching_pre_exit_file_mutation(self):
        validate = smoke.validate_periodic_save_update
        before = {"name": "public-save.srm", "size": 65536,
                  "mtime_ns": 100, "sha256": "a" * 64, "sram_outcome": "A"}
        after = {"name": "public-save.srm", "size": 65536,
                 "mtime_ns": 200, "sha256": "b" * 64, "sram_outcome": "B"}
        result = validate(before, after, owned_process_alive=True)
        self.assertEqual(result["status"], "updated-before-exit")
        controls = (
            (before, after, False),  # exit-only change
            (before, None, True),    # missing save file
            (before, {**after, "sram_outcome": "A"}, True),  # wrong guest branch
            (before, {**after, "sha256": before["sha256"]}, True),  # no byte change
            (before, {**after, "name": "other.srm"}, True),  # different save identity
            (before, {**after, "mtime_ns": before["mtime_ns"]}, True),
        )
        for original, current, alive in controls:
            with self.subTest(current=current, alive=alive), self.assertRaises(smoke.SmokeBlocked):
                validate(original, current, owned_process_alive=alive)


class RetroArchSRAMPersistenceTests(unittest.TestCase):
    def test_missing_exit_writeback_is_reported_without_claiming_persistence(self):
        with tempfile.TemporaryDirectory() as temporary:
            savefiles = Path(temporary) / "savefiles"
            savefiles.mkdir(mode=0o700)
            self.assertEqual(smoke._clean_exit_sram(savefiles),
                             {"status": "not_written", "entry_count": 0})

    def test_frontend_memory_api_requires_size_and_data_queries(self):
        log = (b"[libretro INFO] glueyneo: frontend queried MVS SAVE_RAM size: 65536 bytes\n"
               b"[libretro INFO] glueyneo: frontend queried MVS SAVE_RAM data\n")
        self.assertEqual(smoke.parse_frontend_save_ram_queries(log), {
            "data_query_count": 1, "size_query_count": 1, "size_bytes": 65536})
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_frontend_save_ram_queries(
                b"glueyneo: frontend queried MVS SAVE_RAM data\n")

    def test_periodic_seed_identity_requires_actual_a_writeback_and_same_file(self):
        validate = smoke.validate_periodic_seed_file
        seed = {"status": "persisted", "bytes": 65536,
                "sha256": "a" * 64, "sram_outcome": "A", "frontend_pid": 1234}
        snapshot = {"name": "public-save.srm", "size": 65536,
                    "mtime_ns": 100, "sha256": "a" * 64, "sram_outcome": "A"}
        result = validate(seed, snapshot)
        self.assertEqual(result["status"], "frontend-seed-verified")
        self.assertEqual(result["seed_frontend_pid"], 1234)
        controls = (
            (None, snapshot),
            ({**seed, "status": "not_written"}, snapshot),
            ({**seed, "sram_outcome": "B"}, snapshot),
            (seed, {**snapshot, "sram_outcome": "B"}),
            (seed, {**snapshot, "sha256": "c" * 64}),
            (seed, {**snapshot, "size": 1}),
        )
        for source, current in controls:
            with self.subTest(source=source, current=current), self.assertRaises(smoke.SmokeBlocked):
                validate(source, current)

    def test_periodic_startup_neutral_frame_precedes_guest_write_input(self):
        validate = smoke.validate_initial_neutral_guest_frame
        records = [{"event_kind": "B", "sampled_mask": 0,
                    "successful_video_sequence": 0},
                   {"event_kind": "S", "sampled_mask": 0,
                    "successful_video_sequence": 0},
                   {"event_kind": "V", "sampled_mask": 0,
                    "successful_video_sequence": 1},
                   {"event_kind": "S", "sampled_mask": 0,
                    "successful_video_sequence": 1},
                   {"event_kind": "V", "sampled_mask": 0,
                    "successful_video_sequence": 2}]
        startup = validate(records)
        self.assertEqual(startup["first_video_sequence"], 1)
        self.assertEqual(startup["neutral_video_sequences"], [1, 2])
        self.assertEqual(startup["neutral_completed_frames"], 2)
        with self.assertRaises(smoke.SmokeBlocked):
            validate(records[:3])
        with self.assertRaises(smoke.SmokeBlocked):
            validate([{**records[2], "sampled_mask": 64}])
        with self.assertRaises(smoke.SmokeBlocked):
            validate([{**record, "sampled_mask": 64} if index == 1 else record
                      for index, record in enumerate(records)])
        with self.assertRaises(smoke.SmokeBlocked):
            validate([])

    def test_shared_startup_wait_drains_two_distinct_neutral_video_polls(self):
        first_poll = [
            {"event_kind": "B", "sampled_mask": 0,
             "successful_video_sequence": 0},
            {"event_kind": "S", "sampled_mask": 0,
             "successful_video_sequence": 0},
            {"event_kind": "V", "sampled_mask": 0,
             "successful_video_sequence": 1},
        ]
        second_poll = first_poll + [
            {"event_kind": "S", "sampled_mask": 0,
             "successful_video_sequence": 1},
            {"event_kind": "V", "sampled_mask": 0,
             "successful_video_sequence": 2},
        ]
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "read_frontend_log", return_value=b"trace"), \
             mock.patch.object(smoke, "parse_latest_mvs_input_epoch",
                               side_effect=[first_poll, second_poll]) as parse, \
             mock.patch.object(smoke, "mvs_observation_epoch_count", return_value=1), \
             mock.patch.object(smoke.time, "monotonic",
                               side_effect=[0.0, 0.0, 0.1]), \
             mock.patch.object(smoke.time, "sleep"):
            startup = smoke.wait_for_initial_neutral_guest_frame(
                Path("retroarch.log"), object(), "invocation", 1.0)
        self.assertEqual(parse.call_count, 2)
        self.assertEqual(startup["neutral_video_sequences"], [1, 2])
        self.assertEqual(startup["observation_epoch"], 1)


class ActiveSceneObservationTests(unittest.TestCase):
    def setUp(self):
        # Observation and log tests own their fake frontend process. Keep its
        # Popen replacement away from sampler subprocesses; sampler behavior
        # has separate real-child and deterministic-readback coverage below.
        sampler = mock.Mock()
        sampler.stop.return_value = {"status": "unavailable", "failure": "synthetic_not_measured"}
        self.sampler = sampler
        patcher = mock.patch.object(smoke, "OwnedProcessRssSampler", return_value=sampler)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_complete_sampled_video_chain_has_strict_host_binding(self):
        parser = getattr(smoke, "parse_mvs_input_observations", None)
        self.assertTrue(callable(parser), "active-scene input observations require a strict parser")
        records = parser("glueyneo: mvs B 0 0 0 0\n"
                         "glueyneo: mvs S 1 32 0 0\n"
                         "glueyneo: mvs V 1 32 1 202752\n",
                         invocation_id="fresh")
        self.assertEqual(records[-1]["sampled_mask"], 32)
        self.assertEqual(records[-1]["successful_video_sequence"], 1)
        self.assertEqual(records[-1]["invocation_id"], "fresh")
        two_player = parser("glueyneo: mvs B 0 0 0 0\n"
                            "glueyneo: mvs S 1 101411 0 0\n"
                            "glueyneo: mvs V 1 101411 1 202752\n",
                            invocation_id="two-player")
        self.assertEqual(two_player[-1]["sampled_mask"], 0x18C23)
        with self.assertRaises(smoke.SmokeBlocked):
            parser("glueyneo: mvs B 0 0 0 0\n"
                   "glueyneo: mvs S 1 1048576 0 0\n",
                   invocation_id="invalid-two-player-mask")

    CHAIN = ("glueyneo: mvs B 0 0 0 0\n"
             "glueyneo: mvs S 1 0 0 0\n"
             "glueyneo: mvs V 32 0 32 6488064\n"
             "glueyneo: mvs S 40 32 39 7907328\n"
             "glueyneo: mvs V 40 32 40 8110080\n")

    def parse(self, text=None, **kwargs):
        return smoke.parse_mvs_input_observations(self.CHAIN if text is None else text,
                                                  invocation_id="fresh", **kwargs)

    def test_rejects_malformed_stale_reordered_exhausted_or_incomplete_protocol(self):
        mutations = [self.CHAIN.replace("B 0 0 0 0\n", "B 0 0 0 0\nglueyneo: mvs B 0 0 0 0\n"),
                     self.CHAIN.split("\n", 1)[1],
                     self.CHAIN[:-1],
                     self.CHAIN.replace("S 40 32", "S 30 32"),
                     self.CHAIN.replace("V 40 32", "V 40 16"),
                     self.CHAIN.replace("V 40 32 40", "V 40 32 31"),
                     self.CHAIN.replace("S 40 32", "S True 32"),
                     self.CHAIN.replace("V 40 32", "V 40 1024"),
                     self.CHAIN + "glueyneo: mvs X 41 32 41 8312832\n",
                     self.CHAIN + smoke.MVS_FRONTEND_FAILURE_MARKERS[0] + "\n",
                     "glueyneo: mvs B 0 0 0 0\n" + "glueyneo: mvs V 1 32 1 1\n"]
        for text in mutations:
            with self.subTest(text=text[-60:]), self.assertRaises(smoke.SmokeBlocked):
                self.parse(text)
        with self.assertRaises(smoke.SmokeBlocked):
            self.parse(expected_invocation_id="stale")
        with self.assertRaises(smoke.SmokeBlocked):
            self.parse("glueyneo: mvs B 0 0 0 0\n" + "glueyneo: mvs S 1 0 0 0\n" * 256)

    def test_parser_accepts_the_bounded_1214_sample_qualification_prefix(self):
        lines = ["glueyneo: mvs B 0 0 0 0\n"]
        lines.append("glueyneo: mvs S 1 0 0 0\n")
        lines.append("glueyneo: mvs V 1 0 1 100\n")
        for frame in range(2, 1215, 2):
            lines.append(f"glueyneo: mvs V {frame} 0 {frame} {frame * 100}\n")
        records = self.parse("".join(lines))
        self.assertEqual(len(records), 610)
        self.assertEqual(records[-1]["sample_sequence"], 1214)

    def test_capture_binds_interval_and_rejects_wrong_reverse_release_or_stale(self):
        before = self.parse()
        after = self.parse(self.CHAIN + "glueyneo: mvs V 44 32 44 8921088\n")
        binding = smoke.bind_active_scene_capture(before, after, invocation_id="fresh",
                                                   expected_mask=32, capture_sha256="a" * 64)
        self.assertEqual(binding["sample_sequence_interval"], [40, 44])
        self.assertEqual(binding["successful_video_interval"], [40, 44])
        self.assertEqual(binding["exact_frame"], "unknown")
        bad = [before, self.parse(self.CHAIN + "glueyneo: mvs S 41 0 40 8110080\n"
                                 "glueyneo: mvs V 44 0 44 8921088\n"),
               self.parse(self.CHAIN + "glueyneo: mvs S 41 16 40 8110080\n"
                          "glueyneo: mvs V 44 16 44 8921088\n")]
        for records in bad:
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.bind_active_scene_capture(before, records, invocation_id="fresh",
                                                 expected_mask=32, capture_sha256="a" * 64)
        for kwargs in ({"invocation_id": "stale", "expected_mask": 32},
                       {"invocation_id": "fresh", "expected_mask": 16},
                       {"invocation_id": "fresh", "expected_mask": True}):
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.bind_active_scene_capture(before, after, capture_sha256="a" * 64, **kwargs)
        corrupted = [dict(record) for record in after]
        corrupted[-1]["successful_video_sequence"] = -1
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.bind_active_scene_capture(before, corrupted, invocation_id="fresh",
                                             expected_mask=32, capture_sha256="a" * 64)

    def test_capture_sample_lower_bound_uses_latest_input_row_when_video_lags(self):
        before = self.parse(self.CHAIN + "glueyneo: mvs S 41 0 40 8312832\n"
                            "glueyneo: mvs S 42 32 40 8515584\n")
        after = self.parse(self.CHAIN + "glueyneo: mvs S 41 0 40 8312832\n"
                           "glueyneo: mvs S 42 32 40 8515584\n"
                           "glueyneo: mvs V 44 32 44 8921088\n")
        binding = smoke.bind_active_scene_capture(
            before, after, invocation_id="fresh", expected_mask=32,
            capture_sha256="a" * 64)
        self.assertEqual(binding["sample_sequence_interval"], [42, 44])
        self.assertEqual(binding["successful_video_interval"], [40, 44])

    def test_incremental_collector_drains_failure_after_ready_and_rejects_early_exit(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "fresh.log"
            collector = smoke.MVSObservationCollector(object(), log, "fresh")
            log.write_text(self.CHAIN.rsplit("glueyneo:", 1)[0])
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                self.assertEqual(len(collector.drain()), 4)
                with log.open("a") as stream:
                    stream.write("glueyneo:" + self.CHAIN.rsplit("glueyneo:", 1)[1])
                self.assertEqual(collector.wait_for_video(40, 32, 0)[-1]["successful_video_sequence"], 40)
                with log.open("a") as stream:
                    stream.write("noise\n" * 20000 + smoke.MVS_FRONTEND_FAILURE_MARKERS[1] + "\n")
                with self.assertRaisesRegex(smoke.SmokeBlocked, "runtime failed"):
                    collector.wait_for_video(40, 32, 0)
            with mock.patch.object(smoke, "frontend_exited", return_value=True):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "exited"):
                    collector.drain()
            with self.assertRaisesRegex(smoke.SmokeBlocked, "fresh"):
                smoke.MVSObservationCollector(object(), log, "fresh")

    def test_held_masks_only_post_transitions_and_always_release(self):
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "frontmost_pid", return_value=4321), \
             mock.patch.object(smoke, "preflight_keyboard_posting"), \
             mock.patch.object(smoke, "focus_owned_frontend") as focus, \
             mock.patch.object(smoke, "post_key_transition") as post:
            with self.assertRaisesRegex(RuntimeError, "capture failure"):
                with smoke.HeldMVSKeys(mock.Mock(pid=4321)) as keys:
                    keys.set_mask(32)
                    keys.set_mask(32 | 64)
                    keys.set_mask(32 | 64)
                    keys.set_mask(16)
                    raise RuntimeError("capture failure")
            self.assertEqual(post.call_args_list, [mock.call(124, True,pid=4321), mock.call(6, True,pid=4321),
                                                  mock.call(6, False,pid=4321), mock.call(124, False,pid=4321),
                                                  mock.call(123, True,pid=4321), mock.call(123, False,pid=4321)])
            focus.assert_not_called()

    def test_owned_press_recovers_focus_and_reasserts_held_keys(self):
        process = mock.Mock(pid=4321)
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "frontmost_pid", return_value=999, create=True), \
             mock.patch.object(smoke, "focus_owned_frontend") as focus, \
             mock.patch.object(smoke, "post_key_transition") as post:
            keys = smoke.HeldMVSKeys(process)
            keys.held = {124, 12}
            keys.observation_burst = True
            keys.set_mask(32 | 64)
            focus.assert_called_once_with(process)
            self.assertEqual(post.call_args_list, [mock.call(12,False,pid=4321),
                mock.call(12,True,pid=4321), mock.call(124,False,pid=4321),
                mock.call(124,True,pid=4321), mock.call(6,True,pid=4321)])

    def test_appkit_pointer_readback_converts_to_quartz_global_coordinates(self):
        result = subprocess.CompletedProcess(
            args=["osascript"], returncode=0,
            stdout="", stderr="GLUEYNEO_MOUSE_LOCATION=36.5,375.5,982\n")
        with mock.patch.object(smoke.subprocess, "run", return_value=result) as run:
            location = smoke.current_global_mouse_location()
        self.assertEqual(location, {
            "status": "read",
            "appkit_lower_left": [36.5, 375.5],
            "main_display_height": 982.0,
            "quartz_global": [36.5, 606.5],
        })
        self.assertEqual(run.call_args.args[0][:3],
                         ["/usr/bin/osascript", "-l", "JavaScript"])
        self.assertEqual(run.call_args.kwargs["timeout"],
                         smoke.POINTER_READBACK_TIMEOUT_SECONDS)

    def test_appkit_pointer_readback_preserves_unavailable_status(self):
        result = subprocess.CompletedProcess(
            args=["osascript"], returncode=0, stdout="", stderr="connection denied")
        with mock.patch.object(smoke.subprocess, "run", return_value=result):
            location = smoke.current_global_mouse_location()
        self.assertEqual(location["status"], "unavailable")
        self.assertEqual(location["return_code"], 0)
        self.assertEqual(len(location["stderr_sha256"]), 64)

    def test_owned_event_uses_pid_delivery_and_releases_native_event(self):
        services = mock.Mock()
        services.CGEventCreateKeyboardEvent.return_value = 123
        with mock.patch.object(smoke,"_keyboard_services",return_value=services):
            smoke.post_key_transition(124,True,pid=4321)
        services.CGEventPostToPid.assert_called_once_with(4321,123)
        services.CGEventPost.assert_not_called()
        services.CFRelease.assert_called_once_with(123)

    def test_owned_mouse_click_posts_globally_only_while_owned_process_is_frontmost(self):
        self.assertTrue(callable(getattr(smoke, "post_owned_mouse_click", None)),
                        "owned window dismissal needs a frontmost-guarded click helper")
        services = mock.Mock()
        services.CGEventCreateMouseEvent.side_effect = [101, 102]
        services.CGEventGetLocation.return_value = smoke._CGPoint(486.0, 620.0)
        pointer = {"status": "read", "quartz_global": [486.0, 620.0]}
        with mock.patch.object(smoke, "_mouse_services", return_value=services), \
             mock.patch.object(smoke, "frontmost_pid", return_value=4321) as frontmost, \
             mock.patch.object(smoke, "current_global_mouse_location", return_value=pointer):
            result = smoke.post_owned_mouse_click(4321, 486, 620)

        calls = services.CGEventCreateMouseEvent.call_args_list
        self.assertEqual([call.args[1] for call in calls],
                         [smoke.CG_LEFT_MOUSE_DOWN, smoke.CG_LEFT_MOUSE_UP])
        for call in calls:
            self.assertEqual(call.args[0], None)
            self.assertEqual(call.args[2].x, 486)
            self.assertEqual(call.args[2].y, 620)
            self.assertEqual(call.args[3], smoke.CG_LEFT_MOUSE_BUTTON)
        self.assertEqual(services.CGEventPost.call_args_list,
                         [mock.call(smoke.CG_HID_EVENT_TAP, 101),
                          mock.call(smoke.CG_HID_EVENT_TAP, 102)])
        services.CGEventPostToPid.assert_not_called()
        services.CGEventGetLocation.assert_has_calls([mock.call(101), mock.call(102)])
        frontmost.assert_has_calls([mock.call(), mock.call()])
        self.assertEqual(result, {
            "event_locations_global": [[486.0, 620.0], [486.0, 620.0]],
            "pointer_readback": pointer,
            "owned_frontmost_after_click": True,
            "pointer_matches_requested_global": True,
        })
        self.assertEqual(services.CFRelease.call_args_list,
                         [mock.call(101), mock.call(102)])
        with mock.patch.object(smoke, "_mouse_services") as unused_services, \
             mock.patch.object(smoke, "frontmost_pid", return_value=999):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "not frontmost"):
                smoke.post_owned_mouse_click(4321, 486, 620)
        unused_services.assert_not_called()

    def test_owned_mouse_click_rejects_focus_loss_after_posting(self):
        services = mock.Mock()
        services.CGEventCreateMouseEvent.side_effect = [101, 102]
        services.CGEventGetLocation.return_value = smoke._CGPoint(486.0, 620.0)
        with mock.patch.object(smoke, "_mouse_services", return_value=services), \
             mock.patch.object(smoke, "frontmost_pid", side_effect=[4321, 9876]), \
             mock.patch.object(smoke, "current_global_mouse_location",
                               return_value={"status": "read", "quartz_global": [486.0, 620.0]}):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "lost foreground"):
                smoke.post_owned_mouse_click(4321, 486, 620)

    def test_owned_mouse_click_requires_matching_system_pointer_readback(self):
        for pointer in (
                {"status": "unavailable"},
                {"status": "read", "quartz_global": [700.0, 220.0]}):
            services = mock.Mock()
            services.CGEventCreateMouseEvent.side_effect = [101, 102]
            services.CGEventGetLocation.return_value = smoke._CGPoint(486.0, 620.0)
            with self.subTest(pointer=pointer), \
                 mock.patch.object(smoke, "_mouse_services", return_value=services), \
                 mock.patch.object(smoke, "frontmost_pid", return_value=4321), \
                 mock.patch.object(smoke, "current_global_mouse_location",
                                   return_value=pointer):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "pointer did not confirm"):
                    smoke.post_owned_mouse_click(4321, 486, 620)

    def test_window_relative_point_maps_through_moved_window_geometry(self):
        map_point = getattr(smoke, "window_relative_point_to_global", None)
        self.assertTrue(callable(map_point),
                        "window-relative clicks need an explicit global coordinate conversion")
        self.assertEqual(
            map_point((400, 120), (300, 100), (800, 600)),
            (700, 220),
        )
        self.assertEqual(
            map_point((400, 120), (500, 250), (800, 600)),
            (900, 370),
        )
        for invalid in (
                ((800, 120), (300, 100), (800, 600)),
                ((400, 120), (300, 100), (0, 600)),
                ((True, 120), (300, 100), (800, 600)),
                ([400, 120], (300, 100), (800, 600))):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                map_point(*invalid)

    def test_owned_readback_error_is_not_treated_as_focus_loss(self):
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "frontmost_pid", side_effect=smoke.SmokeBlocked("input","readback unavailable")), \
             mock.patch.object(smoke, "focus_owned_frontend") as focus, \
             mock.patch.object(smoke, "post_key_transition") as post:
            with self.assertRaisesRegex(smoke.SmokeBlocked,"readback unavailable"):
                smoke.HeldMVSKeys(mock.Mock(pid=4321)).post_key(124,True)
            focus.assert_not_called()
            post.assert_not_called()

    def test_owned_focus_rejects_unsuccessful_acquisition(self):
        now = [0.0]

        def clock():
            return now[0]

        def sleep(duration):
            now[0] += duration

        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "frontmost_pid", return_value=999), \
             mock.patch.object(smoke.subprocess, "run"), \
             mock.patch.object(smoke, "OWNED_FOCUS_READBACK_TIMEOUT_SECONDS", 0.02), \
             mock.patch.object(smoke.time, "monotonic", side_effect=clock), \
             mock.patch.object(smoke.time, "sleep", side_effect=sleep):
            with self.assertRaisesRegex(smoke.SmokeBlocked,"did not acquire"):
                smoke.focus_owned_frontend(mock.Mock(pid=4321))

    def test_owned_focus_uses_pid_scoped_appkit_activation_after_readback_timeout(self):
        process = mock.Mock(pid=4321)
        now = [0.0]

        def clock():
            return now[0]

        def sleep(duration):
            now[0] += duration

        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "frontmost_pid", return_value=999) as readback, \
             mock.patch.object(smoke.subprocess, "run"), \
             mock.patch.object(smoke, "_activate_owned_pid_with_appkit", create=True) as activate, \
             mock.patch.object(smoke, "OWNED_FOCUS_READBACK_TIMEOUT_SECONDS", 0.02), \
             mock.patch.object(smoke.time, "monotonic", side_effect=clock), \
             mock.patch.object(smoke.time, "sleep", side_effect=sleep):
            def activate_owned(pid):
                readback.return_value = pid
                return True

            activate.side_effect = activate_owned
            blocked = None
            try:
                smoke.focus_owned_frontend(process)
            except smoke.SmokeBlocked as error:
                blocked = error
        self.assertIsNone(blocked, "owned AppKit activation should recover a missed System Events focus")
        activate.assert_called_once_with(4321)

    def test_owned_focus_waits_for_delayed_foreground_readback(self):
        process = mock.Mock(pid=4321)
        now = [0.0]

        def clock():
            return now[0]

        def sleep(duration):
            now[0] += duration

        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "frontmost_pid", side_effect=(999, 999, 4321)) as readback, \
             mock.patch.object(smoke.subprocess, "run"), \
             mock.patch.object(smoke.time, "monotonic", side_effect=clock), \
             mock.patch.object(smoke.time, "sleep", side_effect=sleep) as wait:
            try:
                smoke.focus_owned_frontend(process)
            except smoke.SmokeBlocked:
                acquired = False
            else:
                acquired = True
        self.assertTrue(acquired, "transient foreground readback should settle on the owned process")
        self.assertEqual(readback.call_count, 3)
        self.assertEqual(wait.call_count, 2)

    def test_owned_focus_is_deferred_until_first_guest_input(self):
        process = mock.Mock(pid=4321)
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(smoke, "frontend_exited", return_value=False))
            stack.enter_context(mock.patch.object(smoke, "frontmost_pid", return_value=999))
            stack.enter_context(mock.patch.object(smoke, "preflight_keyboard_posting"))
            focus = stack.enter_context(mock.patch.object(smoke, "focus_owned_frontend"))
            stack.enter_context(mock.patch.object(smoke, "post_key_transition"))
            with smoke.HeldMVSKeys(process) as keys:
                focus.assert_not_called()
                keys.set_mask(32)
            focus.assert_called_once_with(process)

    def test_owned_input_never_addresses_an_exited_child(self):
        with mock.patch.object(smoke, "frontend_exited", return_value=True), \
             mock.patch.object(smoke, "post_key_transition") as post:
            keys = smoke.HeldMVSKeys(mock.Mock(pid=4321))
            keys.post_key(124,False)
            with self.assertRaisesRegex(smoke.SmokeBlocked,"exited"):
                keys.post_key(124,True)
            post.assert_not_called()

    def test_fresh_config_disables_extraction_and_isolates_playlist_migration(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            config = smoke.write_frontend_config(work,work).read_text()
            self.assertIn('bundle_assets_extract_enable = "false"',config)
            for key in ("playlist_directory", "content_history_directory", "content_favorites_directory",
                        "content_image_history_directory", "content_music_history_directory", "content_video_directory"):
                self.assertIn(f'{key} = "{work}"',config)

    def test_fresh_config_uses_null_audio_sink_without_disabling_core_audio_callbacks(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            config = smoke.write_frontend_config(work, work, null_audio=True).read_text()
        self.assertIn('audio_driver = "null"', config)
        self.assertNotIn('audio_enable = "false"', config)

    def test_public_state_config_satisfies_isolated_frontend_contract(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work, captures = root / "work", root / "captures"
            savefiles, savestates = root / "savefiles", root / "savestates"
            for directory in (work, captures, savefiles, savestates):
                directory.mkdir()
            config = smoke.write_frontend_config(
                work, captures, savefiles=savefiles, savestates=savestates,
                public_state=True, null_audio=True).read_text()
            self.assertIn('config_save_on_exit = "false"', config)
            self.assertIn('quit_press_twice = "false"', config)
            self.assertIn('input_pause_toggle = "p"', config)
            self.assertIn('input_frame_advance = "k"', config)
            self.assertIn('input_exit_emulator = "escape"', config)
            self.assertIn('save_file_compression = "false"', config)
            for setting in (
                    'quick_menu_show_resume_content = "false"',
                    'quick_menu_show_restart_content = "false"',
                    'quick_menu_show_close_content = "false"',
                    'quick_menu_show_savestate_submenu = "false"',
                    'quick_menu_show_save_load_state = "true"',
                    'quick_menu_show_undo_save_load_state = "true"',
                    'quick_menu_show_take_screenshot = "false"'):
                self.assertIn(setting, config)
            for key in ("sort_savestates_enable", "sort_savefiles_enable",
                        "sort_savestates_by_content_enable", "sort_savefiles_by_content_enable"):
                self.assertIn(f'{key} = "false"', config)
            self.assertTrue(smoke.validate_active_config_destinations(
                config, work, captures, savefiles=savefiles, savestates=savestates,
                public_state=True))
            confirmed_reset = config.replace(
                'quit_press_twice = "false"', 'quit_press_twice = "true"')
            self.assertFalse(smoke.validate_active_config_destinations(
                confirmed_reset, work, captures, savefiles=savefiles,
                savestates=savestates, public_state=True))
            continuous = config.replace(
                'input_frame_advance = "k"', 'input_frame_advance = "nul"')
            self.assertFalse(smoke.validate_active_config_destinations(
                continuous, work, captures, savefiles=savefiles,
                savestates=savestates, public_state=True))
            for altered in (
                    config.replace('input_exit_emulator = "escape"',
                                   'input_exit_emulator = "nul"'),
                    config.replace('save_file_compression = "false"',
                                   'save_file_compression = "true"'),
                    config.replace('quick_menu_show_savestate_submenu = "false"',
                                   'quick_menu_show_savestate_submenu = "true"'),
                    config.replace('quick_menu_show_undo_save_load_state = "true"',
                                   'quick_menu_show_undo_save_load_state = "false"')):
                self.assertFalse(smoke.validate_active_config_destinations(
                    altered, work, captures, savefiles=savefiles,
                    savestates=savestates, public_state=True))

    def test_continuation_configs_enable_stdin_commands_without_network_listener(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work, captures = root / "work", root / "captures"
            savefiles, savestates = root / "savefiles", root / "savestates"
            for directory in (work, captures, savefiles, savestates):
                directory.mkdir()
            config = smoke.write_frontend_config(
                work, captures, savefiles=savefiles, savestates=savestates,
                public_state=True, stdin_commands=True, null_audio=True).read_text()
            self.assertIn('stdin_cmd_enable = "true"', config)
            self.assertIn('network_cmd_enable = "false"', config)
            self.assertTrue(smoke.validate_active_config_destinations(
                config, work, captures, savefiles=savefiles, savestates=savestates,
                public_state=True, stdin_commands=True))
            self.assertFalse(smoke.validate_active_config_destinations(
                config.replace('network_cmd_enable = "false"',
                               'network_cmd_enable = "true"'),
                work, captures, savefiles=savefiles, savestates=savestates,
                public_state=True, stdin_commands=True))
            self.assertFalse(smoke.validate_active_config_destinations(
                config.replace('stdin_cmd_enable = "true"',
                               'stdin_cmd_enable = "false"'),
                work, captures, savefiles=savefiles, savestates=savestates,
                public_state=True, stdin_commands=True))

    def test_active_process_local_config_pins_private_state_and_no_network_listener(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work, captures = root / "work", root / "captures"
            savestates = work / "savestates"
            for directory in (work, captures):
                directory.mkdir(mode=0o700)
            savestates.mkdir(mode=0o700)
            config = smoke.write_frontend_config(
                work, captures, savestates=savestates, process_local_input=True)
            with config.open("a") as stream:
                stream.write('config_save_on_exit = "false"\n')
            text = config.read_text()
            self.assertIn('stdin_cmd_enable = "true"', text)
            self.assertIn('network_cmd_enable = "false"', text)
            self.assertIn('sort_savestates_by_content_enable = "false"', text)
            self.assertTrue(smoke.validate_active_config_destinations(
                text, work, captures, savestates=savestates,
                process_local_input=True))
            self.assertFalse(smoke.validate_active_config_destinations(
                text.replace('network_cmd_enable = "false"',
                             'network_cmd_enable = "true"'),
                work, captures, savestates=savestates,
                process_local_input=True))
            self.assertFalse(smoke.validate_active_config_destinations(
                text, work, captures, process_local_input=True),
                "the BSV slot must use its explicitly validated runtime state directory")

    def test_process_local_owner_reads_state_redirect_from_stderr_and_ack_from_stdout_reply_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            savestates = root / "savestates"
            savestates.mkdir(mode=0o700)
            stderr_log = root / "process-stderr.log"
            stdout_replies = root / "process-stdout-replies.log"
            expected_state = savestates / "game.state"
            stderr_log.write_text(
                f'[Override] Save state path: "{expected_state}"\n')
            stdout_replies.write_bytes(b"")
            process = mock.Mock(returncode=None, stdin=io.BytesIO())
            process.poll.return_value = None
            replay_path = savestates / "game.replay0"
            owner = smoke.OwnedActiveSceneInput(
                process, stderr_log, stdout_replies, replay_path,
                expected_state, smoke.time.monotonic() + 5)

            def send_and_ack(_process, command):
                self.assertEqual(command, "PLAY_REPLAY_SLOT 0")
                with stdout_replies.open("ab") as stream:
                    stream.write(b"PLAY_REPLAY_SLOT 0\n")
                return {"command": command, "bytes_written": len(command) + 1}

            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke, "send_frontend_stdin_command", side_effect=send_and_ack):
                self.assertEqual(owner.verify_runtime_state_path(), expected_state)
                replay = owner.play([0, 0, 0])
            self.assertEqual(replay["command_reply"], "PLAY_REPLAY_SLOT 0")
            self.assertEqual(owner.requests, ["PLAY_REPLAY_SLOT 0"])
            self.assertEqual(owner.replies, ["PLAY_REPLAY_SLOT 0"])

            swapped = smoke.OwnedActiveSceneInput(
                process, stdout_replies, stderr_log, replay_path,
                expected_state, smoke.time.monotonic() + 5)
            with self.assertRaisesRegex(smoke.SmokeBlocked, "runtime path differs"):
                swapped.verify_runtime_state_path()

    def test_process_local_owner_reaps_an_already_exited_child_before_closing_stdin(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            process_log, reply_log = root / "stderr.log", root / "stdout.log"
            stdin = io.BytesIO()
            process = mock.Mock(returncode=None, stdin=stdin)
            owner = smoke.OwnedActiveSceneInput(
                process, process_log, reply_log, root / "game.replay0",
                root / "game.state", smoke.time.monotonic() + 5)
            def reap_exited(actual_process, timeout):
                self.assertIs(actual_process, process)
                self.assertEqual(timeout, 2.0)
                process.returncode = 0
                return 0

            with mock.patch.object(smoke, "frontend_exited", return_value=True), \
                    mock.patch.object(smoke, "reap_frontend",
                                      side_effect=reap_exited) as reap:
                owner.cleanup()
            reap.assert_called_once_with(process, 2.0)
            self.assertTrue(stdin.closed)

    def test_process_local_owner_reaps_child_that_exits_during_quit_write(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            stdin = io.BytesIO()
            process = mock.Mock(returncode=None, stdin=stdin)
            owner = smoke.OwnedActiveSceneInput(
                process, root / "stderr.log", root / "stdout.log",
                root / "game.replay0", root / "game.state",
                smoke.time.monotonic() + 5)

            def reap_after_broken_pipe(actual_process, timeout):
                self.assertIs(actual_process, process)
                self.assertEqual(timeout, 2.0)
                self.assertFalse(stdin.closed, "stdin closed before the exited child was reaped")
                process.returncode = 0
                return 0

            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(owner, "send", side_effect=smoke.SmokeBlocked(
                        "input", "stdin broke while the child exited")) as send, \
                    mock.patch.object(smoke, "reap_frontend",
                                      side_effect=reap_after_broken_pipe) as reap, \
                    mock.patch.object(smoke, "kill_launched_group") as kill_group:
                owner.cleanup()

            send.assert_called_once_with("QUIT")
            reap.assert_called_once_with(process, 2.0)
            kill_group.assert_not_called()
            self.assertTrue(stdin.closed)

    def test_process_local_owner_sweeps_then_reaps_child_that_exits_after_timeout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            stdin = io.BytesIO()
            process = mock.Mock(returncode=None, stdin=stdin)
            owner = smoke.OwnedActiveSceneInput(
                process, root / "stderr.log", root / "stdout.log",
                root / "game.replay0", root / "game.state",
                smoke.time.monotonic() + 5)
            reap_calls = 0

            def reap_after_timeout(actual_process, timeout):
                nonlocal reap_calls
                self.assertIs(actual_process, process)
                self.assertEqual(timeout, 2.0)
                self.assertFalse(stdin.closed, "stdin closed before the final reap")
                reap_calls += 1
                if reap_calls == 1:
                    return None
                process.returncode = 0
                return 0

            def sweep_zombie(actual_process):
                self.assertIs(actual_process, process)
                self.assertFalse(stdin.closed, "stdin closed before the group sweep")
                # The child exits between the timed wait and group sweep. Its
                # PID remains pinned until the sweep/reap finishes.
                process.zombie = True

            with mock.patch.object(smoke, "frontend_exited", side_effect=[False]), \
                    mock.patch.object(owner, "send", return_value={"command": "QUIT"}) as send, \
                    mock.patch.object(smoke, "reap_frontend",
                                      side_effect=reap_after_timeout) as reap, \
                    mock.patch.object(smoke, "kill_launched_group",
                                      side_effect=sweep_zombie) as kill_group:
                owner.cleanup()

            send.assert_called_once_with("QUIT")
            self.assertEqual(reap.call_count, 2)
            kill_group.assert_called_once_with(process)
            self.assertTrue(process.zombie)
            self.assertTrue(stdin.closed)

    def test_process_local_owner_reports_unreaped_child_when_group_sweep_is_denied(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            stdin = io.BytesIO()
            process = mock.Mock(returncode=None, stdin=stdin, pid=4329)
            owner = smoke.OwnedActiveSceneInput(
                process, root / "stderr.log", root / "stdout.log",
                root / "game.replay0", root / "game.state",
                smoke.time.monotonic() + 5)
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(owner, "send", return_value={"command": "QUIT"}), \
                    mock.patch.object(smoke, "reap_frontend", return_value=None) as reap, \
                    mock.patch.object(smoke.os, "killpg",
                                      side_effect=PermissionError("denied")) as killpg:
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked,
                        "remains unreaped after bounded cleanup") as raised:
                    owner.cleanup()

            self.assertEqual(raised.exception.stage, "unload")
            reap.assert_has_calls([mock.call(process, 2.0), mock.call(process, 2.0)])
            killpg.assert_called_once_with(process.pid, smoke.signal.SIGKILL)
            self.assertTrue(stdin.closed)

    def test_continuation_work_tree_validates_explicit_system_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work, savefiles = root / "work", root / "savefiles"
            system = root / "isolated-system"
            for directory in (work, savefiles, system):
                directory.mkdir(mode=0o700)

            config, captures = smoke._continuation_work_tree(
                work, savefiles, state_route=True, autosave_interval=0,
                system_directory=system)

            self.assertEqual(config.parent, work)
            self.assertEqual(captures, work / "captures")
            self.assertIn(f'system_directory = "{system}"', config.read_text())
            self.assertTrue(smoke.validate_active_config_destinations(
                config.read_text(), work, captures, savefiles=savefiles,
                savestates=work / "savestates", public_state=True,
                stdin_commands=True, system_directory=system))

    def test_frontend_stdin_command_sends_one_whitelisted_line_and_flushes(self):
        stream = io.BytesIO()
        process = mock.Mock(returncode=None, stdin=stream)
        process.poll.return_value = None
        result = smoke.send_frontend_stdin_command(process, "RESET")
        self.assertEqual(stream.getvalue(), b"RESET\n")
        self.assertEqual(result, {"command": "RESET", "bytes_written": 6})
        screenshot_stream = io.BytesIO()
        process.stdin = screenshot_stream
        screenshot = smoke.send_frontend_stdin_command(process, "SCREENSHOT")
        self.assertEqual(screenshot_stream.getvalue(), b"SCREENSHOT\n")
        self.assertEqual(screenshot, {"command": "SCREENSHOT", "bytes_written": 11})

    def test_frontend_stdin_command_rejects_batching_and_closed_process(self):
        process = mock.Mock(returncode=None, stdin=io.BytesIO())
        process.poll.return_value = None
        for invalid in ("RESET\nSAVE_STATE", "QUIT;RESET", "GET_STATUS path",
                        "PLAY_REPLAY_SLOT 1"):
            with self.subTest(command=invalid), self.assertRaises(smoke.SmokeBlocked):
                smoke.send_frontend_stdin_command(process, invalid)
        process.returncode = 0
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.send_frontend_stdin_command(process, "QUIT")

    def test_frameadvance_recovery_sequence_is_one_exact_private_write(self):
        stream = io.BytesIO()
        process = mock.Mock(returncode=None, stdin=stream)
        process.poll.return_value = None
        process._glueyneo_require_guest_ready = True
        process._glueyneo_guest_ready = True
        process._glueyneo_command_trace = []
        sequence = ("PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE")
        result = smoke.send_frontend_stdin_sequence(process, sequence)
        self.assertEqual(stream.getvalue(), b"PAUSE_TOGGLE\nHALT_REPLAY\nSAVE_STATE\n")
        self.assertEqual(result, {"commands": list(sequence), "bytes_written": 36})
        self.assertEqual(process._glueyneo_command_trace, list(sequence))
        for invalid in (
                ("HALT_REPLAY", "PAUSE_TOGGLE", "SAVE_STATE"),
                ("PAUSE_TOGGLE", "SAVE_STATE"),
                ("PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE", "QUIT"),
                "PAUSE_TOGGLE\nHALT_REPLAY\nSAVE_STATE"):
            with self.subTest(commands=invalid), self.assertRaises(smoke.SmokeBlocked):
                smoke.send_frontend_stdin_sequence(process, invalid)

        process._glueyneo_guest_ready = False
        with self.assertRaisesRegex(
                smoke.SmokeBlocked, "startup readiness was not established"):
            smoke.send_frontend_stdin_sequence(process, sequence)

    def test_input_compatibility_commands_are_exact_process_local_lines(self):
        process = mock.Mock(returncode=None, stdin=io.BytesIO())
        process.poll.return_value = None
        for command in ("HALT_REPLAY", "PLAY_REPLAY_SLOT 0"):
            result = smoke.send_frontend_stdin_command(process, command)
            self.assertEqual(result["command"], command)
        self.assertEqual(process.stdin.getvalue(),
                         b"HALT_REPLAY\nPLAY_REPLAY_SLOT 0\n")

    def test_process_local_replay_launch_skips_keyboard_preflight_and_focus(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            executable, core, content = (root / name for name in
                                         ("retroarch", "core.dylib", "game.zip"))
            witness, config, log, process_log = (root / name for name in
                                                   ("witness.py", "config.cfg",
                                                    "retroarch.log", "process.log"))
            replay = root / "input.bsv"
            for path in (executable, core, content, witness, config):
                path.write_bytes(b"input")
            replay.write_bytes(b"2VSB" + bytes(36))
            identity = {"retroarch_executable_sha256": smoke.sha256(executable),
                        "core_sha256": smoke.sha256(core),
                        "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            process = mock.Mock(returncode=None, stdin=io.BytesIO(), pid=4324)
            process.poll.return_value = None
            with mock.patch.object(smoke, "validate_inputs",
                                   return_value=(executable, core, content, identity)), \
                 mock.patch.object(smoke, "refuse_stacked_launch"), \
                 mock.patch.object(smoke, "preflight_keyboard_posting") as preflight, \
                 mock.patch.object(smoke, "focus_owned_frontend") as focus, \
                 mock.patch.object(smoke, "_wait_frontend_log_marker"), \
                 mock.patch.object(smoke, "running_retroarch_pids", return_value={process.pid}), \
                 mock.patch.object(smoke, "record_child_pid"), \
                 mock.patch.object(smoke.subprocess, "Popen", return_value=process) as popen, \
                 mock.patch.object(smoke, "launch_window", return_value=mock.MagicMock()):
                started, _deadline, _digest = smoke._start_continuation_frontend(
                    mock.Mock(timeout=5), executable=executable, content=content,
                    observed_core=core, identity=identity, config=config, log=log,
                    process_log=process_log, observed_digest=smoke.sha256(core),
                    witness=witness, witness_digest=smoke.sha256(witness),
                    content_digest=smoke.sha256(content), core=core,
                    process_local=True, replay_file=replay, frame_limit=3660)
            command = popen.call_args.args[0]
            launch_options = popen.call_args.kwargs
            self.assertIn("--play-replay", command)
            self.assertEqual(command[command.index("--play-replay") + 1], str(replay))
            self.assertIn("--max-frames=3660", command)
            self.assertIs(started, process)
            self.assertIs(launch_options["start_new_session"], False)
            self.assertEqual(launch_options["process_group"], 0)
            preflight.assert_not_called()
            focus.assert_not_called()

    def test_legacy_continuation_launch_keeps_a_separate_session(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            executable, core, content = (root / name for name in
                                         ("retroarch", "core.dylib", "game.zip"))
            witness, config, log, process_log = (root / name for name in
                                                  ("witness.py", "config.cfg",
                                                   "retroarch.log", "process.log"))
            for path in (executable, core, content, witness, config):
                path.write_bytes(b"input")
            identity = {"retroarch_executable_sha256": smoke.sha256(executable),
                        "core_sha256": smoke.sha256(core),
                        "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            process = mock.Mock(returncode=None, stdin=io.BytesIO(), pid=4326)
            process.poll.return_value = None
            with mock.patch.object(smoke, "validate_inputs",
                                   return_value=(executable, core, content, identity)), \
                 mock.patch.object(smoke, "refuse_stacked_launch"), \
                 mock.patch.object(smoke, "preflight_keyboard_posting") as preflight, \
                 mock.patch.object(smoke, "focus_owned_frontend") as focus, \
                 mock.patch.object(smoke, "_wait_frontend_log_marker"), \
                 mock.patch.object(smoke, "running_retroarch_pids", return_value={process.pid}), \
                 mock.patch.object(smoke, "record_child_pid"), \
                 mock.patch.object(smoke.subprocess, "Popen", return_value=process) as popen, \
                 mock.patch.object(smoke, "launch_window", return_value=mock.MagicMock()):
                started, _deadline, _digest = smoke._start_continuation_frontend(
                    mock.Mock(timeout=5), executable=executable, content=content,
                    observed_core=core, identity=identity, config=config, log=log,
                    process_log=process_log, observed_digest=smoke.sha256(core),
                    witness=witness, witness_digest=smoke.sha256(witness),
                    content_digest=smoke.sha256(content), core=core)
            self.assertIs(started, process)
            self.assertIs(popen.call_args.kwargs["start_new_session"], True)
            self.assertNotIn("process_group", popen.call_args.kwargs)
            self.assertEqual(preflight.call_args_list,
                             [mock.call(), mock.call(process=process)])
            focus.assert_called_once_with(process)

    def test_process_local_launch_requires_python_311_before_frontend_side_effects(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            executable, core, content = (root / name for name in
                                         ("retroarch", "core.dylib", "game.zip"))
            witness, config, log, process_log = (root / name for name in
                                                  ("witness.py", "config.cfg",
                                                   "retroarch.log", "process.log"))
            for path in (executable, core, content, witness, config):
                path.write_bytes(b"input")
            identity = {"retroarch_executable_sha256": smoke.sha256(executable),
                        "core_sha256": smoke.sha256(core),
                        "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            with mock.patch.object(smoke.sys, "version_info", (3, 10)), \
                 mock.patch.object(smoke, "refuse_stacked_launch") as refuse, \
                 mock.patch.object(smoke.subprocess, "Popen") as popen, \
                 self.assertRaisesRegex(
                     smoke.SmokeBlocked,
                     "process-local RetroArch launch requires Python 3.11 or newer"):
                smoke._start_continuation_frontend(
                    mock.Mock(timeout=5), executable=executable, content=content,
                    observed_core=core, identity=identity, config=config, log=log,
                    process_log=process_log, observed_digest=smoke.sha256(core),
                    witness=witness, witness_digest=smoke.sha256(witness),
                    content_digest=smoke.sha256(content), core=core,
                    process_local=True)
            refuse.assert_not_called()
            popen.assert_not_called()

    def test_continuation_launch_failure_retains_exit_code_and_log_sizes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            executable, core, content, witness, config = (
                root / name for name in
                ("retroarch", "core.dylib", "game.zip", "witness.py", "config.cfg"))
            log, process_log = root / "retroarch.log", root / "process.log"
            for path in (executable, core, content, witness, config):
                path.write_bytes(b"input")
            log.write_bytes(b"bounded frontend log")
            identity = {"retroarch_executable_sha256": smoke.sha256(executable),
                        "core_sha256": smoke.sha256(core),
                        "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            process = mock.Mock(returncode=-6, stdin=io.BytesIO(), pid=4325)
            process.poll.return_value = -6
            failure = smoke.SmokeBlocked(
                "launch", "RetroArch exited before the requested frontend event")
            with (
                mock.patch.object(smoke, "validate_inputs",
                                  return_value=(executable, core, content, identity)),
                mock.patch.object(smoke, "refuse_stacked_launch"),
                mock.patch.object(smoke, "_wait_frontend_log_marker",
                                  side_effect=failure),
                mock.patch.object(smoke, "record_child_pid"),
                mock.patch.object(smoke.subprocess, "Popen", return_value=process),
                mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
                mock.patch.object(smoke, "wait_for_recent_crash_reason",
                                  return_value="Exception: EXC_CRASH SIGABRT"),
                mock.patch.object(smoke, "launch_window", return_value=mock.MagicMock()),
                self.assertRaises(smoke.SmokeBlocked) as raised,
            ):
                smoke._start_continuation_frontend(
                    mock.Mock(timeout=5), executable=executable, content=content,
                    observed_core=core, identity=identity, config=config, log=log,
                    process_log=process_log, observed_digest=smoke.sha256(core),
                    witness=witness, witness_digest=smoke.sha256(witness),
                    content_digest=smoke.sha256(content), core=core,
                    process_local=True)
            self.assertIs(raised.exception, failure)
            self.assertEqual(failure.diagnostic, {
                "schema": "glueyneo.frontend.continuation-launch-diagnostic.v1",
                "frontend_exit_code": -6,
                "frontend_log_bytes": len(b"bounded frontend log"),
                "process_output_bytes": 0,
                "macos_crash_reason": "Exception: EXC_CRASH SIGABRT",
            })

    def test_owned_frontend_guest_commands_wait_for_shared_startup_readiness(self):
        process = mock.Mock(returncode=None, stdin=io.BytesIO(), pid=4321)
        process.poll.return_value = None
        process._glueyneo_require_guest_ready = True
        process._glueyneo_guest_ready = False
        process._glueyneo_cleanup_command_allowed = False
        process._glueyneo_command_trace = []
        owner = object.__new__(smoke.OwnedContinuationFrontend)
        owner.process = process
        owner.startup = None
        owner.log = Path("private.log")
        owner.deadline = 10.0
        startup = {"observation_epoch": 1}
        with self.assertRaisesRegex(smoke.SmokeBlocked, "startup readiness"):
            smoke.send_frontend_stdin_command(process, "RESET")
        with self.assertRaisesRegex(smoke.SmokeBlocked, "startup readiness"):
            smoke.send_frontend_stdin_command(process, "QUIT")
        with mock.patch.object(smoke, "wait_for_initial_neutral_guest_frame",
                               return_value=startup) as wait_startup:
            self.assertEqual(owner.ready("invocation"), startup)
            self.assertEqual(owner.ready("invocation"), startup)
        wait_startup.assert_called_once_with(
            owner.log, process, "invocation", owner.deadline)
        self.assertTrue(process._glueyneo_guest_ready)
        smoke.send_frontend_stdin_command(process, "RESET")
        smoke.send_frontend_stdin_command(process, "QUIT")
        self.assertEqual(process.stdin.getvalue(), b"RESET\nQUIT\n")

    def test_owned_frontend_can_send_bounded_quit_when_startup_readiness_fails(self):
        class TrackingStream(io.BytesIO):
            def close(self):
                if not self.closed:
                    self.commands = self.getvalue()
                super().close()

        process = mock.Mock(returncode=None, stdin=TrackingStream(), pid=4322)
        process.poll.return_value = None
        process._glueyneo_require_guest_ready = True
        process._glueyneo_guest_ready = False
        process._glueyneo_cleanup_command_allowed = False
        process._glueyneo_command_trace = []
        owner = object.__new__(smoke.OwnedContinuationFrontend)
        owner.catalog_required = False
        owner.process = process
        owner.identity = {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
        owner.args = mock.Mock(timeout=45)
        owner.exit_code = None
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "reap_frontend", return_value=0), \
             mock.patch.object(smoke, "running_retroarch_pids", return_value=[]), \
             mock.patch.object(smoke, "kill_launched_group") as sweep:
            owner.cleanup(preserve=False)
        self.assertEqual(process.stdin.commands, b"QUIT\n")
        self.assertTrue(process.stdin.closed)
        sweep.assert_called_once_with(process)
        self.assertEqual(owner.exit_code, 0)
        self.assertFalse(process._glueyneo_cleanup_command_allowed)

    def test_owned_keyboard_input_is_blocked_before_startup_readiness(self):
        process = mock.Mock(pid=4323)
        process._glueyneo_require_guest_ready = True
        process._glueyneo_guest_ready = False
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "preflight_keyboard_posting") as preflight:
            with self.assertRaisesRegex(smoke.SmokeBlocked, "startup readiness"):
                smoke.HeldMVSKeys(process).__enter__()
        preflight.assert_not_called()

    def test_neutral_guest_audio_wait_requires_distinct_appended_records(self):
        process = mock.Mock(returncode=None)
        process.poll.return_value = None
        frames = [
            b"[libretro INFO] glueyneo: MVS audio frame: 21 128 202750 811 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n",
            b"[libretro INFO] glueyneo: MVS audio frame: 22 0 202750 811 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n",
            b"[libretro INFO] glueyneo: MVS audio frame: 23 0 202750 811 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n",
            b"[libretro INFO] glueyneo: MVS audio frame: 24 0 202750 811 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n",
        ]
        baseline = b"prior log\n"
        with mock.patch.object(smoke, "read_frontend_log",
                               side_effect=[baseline] +
                               [baseline + b"".join(frames[:index])
                                for index in (1, 2, 3, 4)]), \
             mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke.time, "sleep"):
            result = smoke.wait_for_neutral_mvs_guest_frames(
                Path("private.log"), process, len(baseline), 3,
                time.monotonic() + 1)
        self.assertEqual(result, [
            {"frame": 22, "sampled_mask": 0},
            {"frame": 23, "sampled_mask": 0},
            {"frame": 24, "sampled_mask": 0},
        ])

    def test_undo_resume_release_waits_neutral_frames_without_retoggling_menu(self):
        process = mock.Mock()
        frames = [{"frame": sequence, "sampled_mask": 0}
                  for sequence in (4, 6, 8)]
        deadline = time.monotonic() + 1
        baseline_size = 10
        with mock.patch.object(smoke, "wait_for_neutral_mvs_guest_frames",
                               return_value=frames) as wait_neutral:
            result = smoke.wait_for_owned_quick_menu_release(
                process, Path("private.log"), baseline_size, deadline)
        self.assertEqual(result["closure"],
                         "Undo Load State -> CMD_EVENT_RESUME -> retroarch_menu_running_finished(false)")
        self.assertEqual(result["input_release_frames"], frames)
        wait_neutral.assert_called_once_with(
            Path("private.log"), process, baseline_size, 3, deadline)

    def test_stdin_reply_failure_retains_bounded_exit_and_protocol_evidence(self):
        output = b'startup\n[Command] Command "GET_STATUS" failed.\n'
        with mock.patch.object(smoke, "frontend_exited", side_effect=[False, True]), \
             mock.patch.object(smoke, "frontend_returncode", return_value=1), \
             mock.patch.object(smoke, "read_frontend_log", return_value=output), \
             mock.patch.object(smoke.time, "sleep"):
            with self.assertRaises(smoke.SmokeBlocked) as captured:
                smoke.wait_for_frontend_stdin_reply(
                    Path("private-process.log"), command="GET_STATUS",
                    previous_size=len(b"startup\n"), process=object(),
                    deadline=time.monotonic() + 1)
        self.assertEqual(captured.exception.stage, "input")
        self.assertEqual(captured.exception.diagnostic["exit_code"], 1)
        self.assertEqual(captured.exception.diagnostic["protocol_lines"],
                         ['[Command] Command "GET_STATUS" failed.'])
        self.assertEqual(captured.exception.diagnostic["stdout_bytes_after_request"],
                         len(b'[Command] Command "GET_STATUS" failed.\n'))

    def test_stdin_status_query_accepts_pinned_contentless_reply_without_newline(self):
        output = b"prefix\nGET_STATUS CONTENTLESS"
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "read_frontend_log", return_value=output):
            result = smoke.wait_for_frontend_stdin_reply(
                Path("private-process.log"), command="GET_STATUS",
                previous_size=len(b"prefix\n"), process=object(),
                deadline=time.monotonic() + 1)
        self.assertEqual(result, "GET_STATUS CONTENTLESS")

    def test_stdin_replay_slot_reply_requires_the_pinned_success_shape(self):
        output = b'prefix\nPLAY_REPLAY_SLOT 42\n'
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
             mock.patch.object(smoke, "read_frontend_log", return_value=output):
            result = smoke.wait_for_frontend_stdin_reply(
                Path("private-process.log"), command="PLAY_REPLAY_SLOT 0",
                previous_size=len(b"prefix\n"), process=object(),
                deadline=time.monotonic() + 1)
        self.assertEqual(result, "PLAY_REPLAY_SLOT 42")

    def test_replay_end_evidence_requires_one_ordered_natural_eof_pair(self):
        parse = getattr(smoke, "frontend_replay_eof_evidence", None)
        self.assertTrue(callable(parse),
                        "route handoff must wait for RetroArch to release the prior replay")
        eof = b"[INFO] [Replay] EOF after buttons\n"
        done = "[INFO] [Replay] La relecture des touches pressées est terminée.\n".encode(
            "utf-8")
        valid = parse(b"startup\n" + eof + done)
        self.assertEqual(valid["status"], "observed")
        self.assertEqual(valid["eof_marker_count"], 1)
        self.assertEqual(valid["completion_marker_count"], 1)
        for invalid in (b"startup\n" + eof,
                        b"startup\n" + done + eof):
            with self.subTest(log=invalid):
                self.assertIsNone(parse(invalid))
        with self.assertRaises(smoke.SmokeBlocked):
            parse(b"startup\n" + eof + done + eof)

    def test_route_replay_evidence_allows_only_a_later_active_completion(self):
        parse = getattr(smoke, "frontend_route_replay_eof_evidence", None)
        self.assertTrue(callable(parse))
        eof = b"[INFO] [Replay] EOF after buttons\n"
        done = "[INFO] [Replay] La relecture des touches pressées est terminée.\n".encode(
            "utf-8")
        active = b"glueyneo: mvs S 3393 32 1 10\n"
        valid = parse(eof + done + active + done, active_start_frame=3393)
        self.assertEqual(valid["eof_marker_count"], 1)
        self.assertEqual(valid["completion_marker_count"], 1)
        self.assertEqual(valid["extra_completion_marker_count"], 1)
        self.assertIsNone(parse(eof + done + done + active,
                                active_start_frame=3393))
        self.assertIsNone(parse(eof + done + active + done + done,
                                active_start_frame=3393))

    def test_frontend_savestate_redirect_path_requires_one_absolute_target(self):
        parse = getattr(smoke, "frontend_savestate_redirect_path", None)
        self.assertTrue(callable(parse),
                        "route replay slots must bind to RetroArch's runtime save path")
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "savestates" / "lastbld2.state"
            line = f'[INFO] [Override] Redirecting savestate to "{target}".\n'
            self.assertEqual(parse(line.encode()), target)
            duplicate = (line + line.replace("lastbld2.state", "other.state")).encode()
            self.assertIsNone(parse(duplicate))
            self.assertIsNone(parse(b"startup without a savestate redirect\n"))

    def test_focused_reset_state_requires_a_sram_but_allows_no_prior_save_read(self):
        validate = getattr(smoke, "validate_focused_reset_state", None)
        self.assertTrue(callable(validate),
                        "focused control must distinguish startup readback from selected SRAM write")
        result = validate({"sram_outcome": "A", "guest_readback": None,
                          "container_sha256": "a" * 64})
        self.assertEqual(result["sram_outcome"], "A")
        self.assertIsNone(result["guest_readback"])
        with self.assertRaises(smoke.SmokeBlocked):
            validate({"sram_outcome": "B", "guest_readback": None,
                      "container_sha256": "b" * 64})

    def test_fresh_config_has_explicit_classic_full_mask_mapping(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            config = smoke.write_frontend_config(work, work).read_text()
        for key, value in {"select": "num1", "start": "num2", "up": "up", "down": "down",
                           "left": "left", "right": "right", "b": "z", "a": "x", "y": "a", "x": "s"}.items():
            self.assertIn(f'input_player1_{key} = "{value}"', config)
        for key, value in {"select": "num3", "start": "num4", "up": "i", "down": "k",
                           "left": "j", "right": "l", "b": "b", "a": "n", "y": "m", "x": "o"}.items():
            self.assertIn(f'input_player2_{key} = "{value}"', config)

    def test_process_local_config_neutralizes_game_keyboard_bindings_only(self):
        p1_keys = ("up", "down", "select", "start", "b", "a", "y", "x", "left", "right")
        p2_keys = ("up", "down", "left", "right", "select", "start", "b", "a", "y", "x")
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            normal = smoke.write_frontend_config(work, work).read_text()
            process_local = smoke.write_frontend_config(
                work, work, process_local_input=True).read_text()

        self.assertIn('video_vsync = "true"', normal)
        self.assertIn('video_vsync = "false"', process_local)
        for player, keys in ((1, p1_keys), (2, p2_keys)):
            for key in keys:
                binding = f'input_player{player}_{key}'
                with self.subTest(player=player, key=key):
                    self.assertIn(f'{binding} = "nul"', process_local)
                    self.assertNotIn(f'{binding} = "nul"', normal)
        self.assertIn('input_player1_l3 = "nul"', process_local)
        self.assertIn('input_player1_l3 = "q"', normal)

    def test_process_local_config_validator_requires_every_neutral_game_binding(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            captures = work / "captures"
            savestates = work / "savestates"
            captures.mkdir()
            savestates.mkdir()
            config = smoke.write_frontend_config(
                work, captures, savestates=savestates, process_local_input=True)
            with config.open("a", encoding="utf-8") as stream:
                stream.write('config_save_on_exit = "false"\n')
            text = config.read_text()

        self.assertTrue(smoke.validate_active_config_destinations(
            text, work, captures, savestates=savestates, process_local_input=True))
        for changed in (
                text.replace('input_player1_up = "nul"\n', "", 1),
                text.replace('input_player2_x = "nul"', 'input_player2_x = "o"', 1),
                text.replace('input_player1_l3 = "nul"', 'input_player1_l3 = "q"', 1)):
            with self.subTest(changed=changed != text):
                self.assertFalse(smoke.validate_active_config_destinations(
                    changed, work, captures, savestates=savestates,
                    process_local_input=True))

    def test_process_local_config_validator_requires_private_vsync_false(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            captures = work / "captures"
            savestates = work / "savestates"
            captures.mkdir()
            savestates.mkdir()
            config = smoke.write_frontend_config(
                work, captures, savestates=savestates, process_local_input=True)
            with config.open("a", encoding="utf-8") as stream:
                stream.write('config_save_on_exit = "false"\n')
            text = config.read_text()

        self.assertTrue(smoke.validate_active_config_destinations(
            text, work, captures, savestates=savestates, process_local_input=True))
        for changed in (
                text.replace('video_vsync = "false"\n', "", 1),
                text.replace('video_vsync = "false"', 'video_vsync = "true"', 1),
                text.replace('video_vsync = "false"', 'video_vsync = "off"', 1),
                text + 'video_vsync = "false"\n'):
            with self.subTest(changed=changed != text):
                self.assertFalse(smoke.validate_active_config_destinations(
                    changed, work, captures, savestates=savestates,
                    process_local_input=True))

    def test_original_callback_trace_parses_when_executable_is_supplied(self):
        # CTest may supply the synthetic callback producer; no private media.
        executable = os.environ.get("GLUEYNEO_MVS_OBSERVATION_TEST")
        if executable is None:
            self.skipTest("original callback trace exercised by local integration command")
        trace = subprocess.run([executable, "--input-observations"], check=True,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        records = self.parse(trace.stdout)
        masks = [record["sampled_mask"] for record in records if record["event_kind"] == "S"]
        self.assertEqual(masks, [35, 3, 19, 99, 67, 3])
        self.assertTrue(any(record["event_kind"] == "V" for record in records))

    def test_collector_rejects_truncation_replacement_and_typed_record_bypasses(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "fresh.log"
            collector = smoke.MVSObservationCollector(object(), log, "fresh")
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                log.write_text(self.CHAIN)
                collector.drain()
                log.write_text(self.CHAIN[:20])
                with self.assertRaises(smoke.SmokeBlocked):
                    collector.drain()
        before = self.parse()
        after = self.parse(self.CHAIN + "glueyneo: mvs V 44 32 44 8921088\n")
        for value in (True, "44", -1):
            corrupt = [dict(record) for record in after]
            corrupt[-1]["sample_sequence"] = value
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.bind_active_scene_capture(before, corrupt, invocation_id="fresh",
                                                 expected_mask=32, capture_sha256="a" * 64)

    def test_diagnostic_l3_remains_held_across_masks_and_releases_on_failure(self):
        with mock.patch.object(smoke,"frontend_exited",return_value=False), \
             mock.patch.object(smoke,"frontmost_pid",return_value=4321), \
             mock.patch.object(smoke,"preflight_keyboard_posting"), \
             mock.patch.object(smoke,"focus_owned_frontend"), \
             mock.patch.object(smoke,"post_key_transition") as post:
            with self.assertRaisesRegex(RuntimeError,"failure"):
                with smoke.HeldMVSKeys(mock.Mock(pid=4321)) as keys:
                    keys.set_observation_burst(True)
                    keys.set_mask(32)
                    keys.set_mask(16)
                    self.assertNotIn(mock.call(12,False,pid=4321),post.call_args_list)
                    raise RuntimeError("failure")
        self.assertEqual(post.call_args_list.count(mock.call(12,True,pid=4321)),1)
        self.assertEqual(post.call_args_list.count(mock.call(12,False,pid=4321)),1)

    def test_active_only_config_uses_direct_live_stderr(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            normal = smoke.write_frontend_config(work,work).read_text()
            active = smoke.write_frontend_config(work,work,direct_log=True).read_text()
        self.assertIn('log_to_file = "true"',normal)
        self.assertIn('log_to_file = "false"',active)
        self.assertIn('input_player1_l3 = "q"',active)

    def test_key_release_runs_even_when_wait_is_interrupted(self):
        with mock.patch.object(smoke, "post_key_transition") as post, \
             mock.patch.object(smoke.time, "sleep", side_effect=RuntimeError("interrupted")):
            with self.assertRaises(RuntimeError):
                smoke.post_held_key(124, 0.1)
        self.assertEqual(post.call_args_list, [mock.call(124, True), mock.call(124, False)])

    def test_active_capture_binds_after_file_completion_and_never_refocuses(self):
        before = self.parse()
        after = self.parse(self.CHAIN + "glueyneo: mvs V 44 32 44 8921088\n")
        collector = mock.Mock(invocation_id="fresh", records=before)
        collector.drain.return_value = before
        collector.wait_for_video.return_value = after
        with tempfile.TemporaryDirectory() as temporary:
            capture = Path(temporary) / "fresh.png"
            capture.write_bytes(active_png_fixture(b"synthetic"))
            with mock.patch.object(smoke, "screenshot_snapshot", return_value={}), \
                 mock.patch.object(smoke, "select_active_scene_png", side_effect=lambda *args: smoke.snapshot_active_scene_png(capture, {})), \
                 mock.patch.object(smoke, "decode_png", return_value=(320,224,3,b"")) as decode, \
                 mock.patch.object(smoke, "read_png_capture_geometry", return_value=(320,224)), \
                 mock.patch.object(smoke, "post_key_transition") as post, \
                 mock.patch.object(smoke, "focus_frontend") as focus:
                path, binding = smoke.request_active_scene_screenshot(collector, Path(temporary), 32)
            self.assertNotEqual(path, capture)
            self.assertEqual(path.read_bytes(), active_png_fixture(b"synthetic"))
        self.assertEqual(binding["successful_video_interval"], [40,44])
        self.assertEqual(binding["sample_sequence_interval"], [40,44])
        focus.assert_not_called()
        decode.assert_not_called()
        self.assertEqual(post.call_args_list, [mock.call(100, True), mock.call(100, False)])

    def test_process_local_active_capture_requests_screenshot_without_keyboard_input(self):
        before = self.parse()
        after = self.parse(self.CHAIN + "glueyneo: mvs V 44 32 44 8921088\n")
        collector = mock.Mock(invocation_id="fresh", records=before)
        collector.drain.return_value = before
        collector.wait_for_video.return_value = after
        commands = []
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            capture = directory / "fresh.png"
            capture.write_bytes(active_png_fixture(b"process-local screenshot"))
            with mock.patch.object(smoke, "screenshot_snapshot", return_value={}), \
                    mock.patch.object(smoke, "select_active_scene_png",
                                      side_effect=lambda *_args: smoke.snapshot_active_scene_png(capture, {})), \
                    mock.patch.object(smoke, "post_key_transition",
                                      side_effect=AssertionError("process-local screenshot posted a key")):
                path, binding = smoke.request_active_scene_screenshot(
                    collector, directory, 32,
                    request_command=lambda: commands.append("SCREENSHOT"))
            self.assertEqual(path.read_bytes(), active_png_fixture(b"process-local screenshot"))
        self.assertEqual(commands, ["SCREENSHOT"])
        self.assertEqual(binding["successful_video_interval"], [40, 44])

    def test_repeated_active_captures_are_immutable_and_release_crosses_a_poll(self):
        test = self
        transitions = []
        class Collector:
            invocation_id = "fresh"
            def __init__(self):
                self.text = test.CHAIN
                self.records = test.parse(self.text)
                self.sequence = 40
            def drain(self):
                return list(self.records)
            def wait_for_video(self, target, mask, timeout):
                self.sequence = max(self.sequence + 1, target)
                self.text += f"glueyneo: mvs V {self.sequence} 32 {self.sequence} {self.sequence * 202752}\n"
                self.records = test.parse(self.text)
                transitions.append(("video", self.sequence))
                return list(self.records)
        collector = Collector()
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            # RetroArch's filename has only second resolution and overwrites.
            producer_path = directory / "content-2026-10-21-120000.png"
            payloads = iter((active_png_fixture(b"first synthetic PNG"), active_png_fixture(b"second synthetic PNG")))
            def post(key, down):
                transitions.append(("down" if down else "up", key))
                if down:
                    producer_path.write_bytes(next(payloads))
            with mock.patch.object(smoke, "post_key_transition", side_effect=post), \
                 mock.patch.object(smoke, "select_active_scene_png", side_effect=lambda *args: smoke.snapshot_active_scene_png(producer_path, {})), \
                 mock.patch.object(smoke, "read_png_capture_geometry", return_value=(320,224)):
                first, first_binding = smoke.request_active_scene_screenshot(collector, directory, 32)
                second, second_binding = smoke.request_active_scene_screenshot(collector, directory, 32)
            self.assertNotEqual(first, second, "successive capture records must never share an overwritten file")
            self.assertEqual(first.read_bytes(), active_png_fixture(b"first synthetic PNG"))
            self.assertEqual(second.read_bytes(), active_png_fixture(b"second synthetic PNG"))
            self.assertEqual(smoke.sha256(first), first_binding["capture_sha256"])
            self.assertEqual(smoke.sha256(second), second_binding["capture_sha256"])
            first_up = transitions.index(("up",100))
            second_down = transitions.index(("down",100), 1)
            self.assertTrue(any(event[0] == "video" for event in transitions[first_up + 1:second_down]),
                            "F8 keyup must cross a successful input poll before a new keydown")

    def test_readiness_cannot_relabel_prior_video_under_a_new_sample(self):
        text = ("glueyneo: mvs B 0 0 0 0\n"
                "glueyneo: mvs S 1 0 0 0\n"
                "glueyneo: mvs V 1 0 1 202752\n"
                "glueyneo: mvs S 2 32 1 202752\n")
        for kind in ("R", "P"):
            with self.assertRaises(smoke.SmokeBlocked, msg="readiness requires video under the current sampled mask"):
                self.parse(text + f"glueyneo: mvs {kind} 2 32 1 202752\n")

    def test_active_screenshot_retries_dropped_hotkey_only_after_release_polls(self):
        test = self
        clock = [0.0]
        actions = []
        class Collector:
            invocation_id = "fresh"
            def __init__(self):
                self.text = test.CHAIN
                self.records = test.parse(self.text)
                self.sequence = 40
            def drain(self):
                return list(self.records)
            def wait_for_video(self, target, mask, timeout):
                self.sequence = max(self.sequence + 1, target)
                self.text += f"glueyneo: mvs V {self.sequence} 32 {self.sequence} {self.sequence * 202752}\n"
                self.records = test.parse(self.text)
                actions.append("video")
                clock[0] += 0.01
                return list(self.records)
        collector = Collector()
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            producer = directory / "same-second.png"
            presses = [0]
            def post(key, down):
                actions.append("down" if down else "up")
                if down:
                    presses[0] += 1
                    if presses[0] == 2:
                        producer.write_bytes(active_png_fixture(b"fresh second attempt"))
            def sleep(seconds):
                clock[0] += seconds
                collector.wait_for_video(collector.sequence + 1,32,1)
            with mock.patch.object(smoke, "post_key_transition", side_effect=post), \
                 mock.patch.object(smoke, "select_active_scene_png", side_effect=lambda *args: smoke.snapshot_active_scene_png(producer,{}) if producer.exists() else None), \
                 mock.patch.object(smoke, "read_png_capture_geometry", return_value=(320,224)), \
                 mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                 mock.patch.object(smoke.time, "sleep", side_effect=sleep):
                try:
                    stored, _ = smoke.request_active_scene_screenshot(collector,directory,32,timeout=1)
                    succeeded = stored.read_bytes() == active_png_fixture(b"fresh second attempt")
                except smoke.SmokeBlocked:
                    succeeded = False
            self.assertTrue(succeeded, "dropped F8 must retry within the bounded capture invocation")
            self.assertEqual(presses[0],2)
            up = actions.index("up")
            down = actions.index("down",1)
            self.assertGreaterEqual(actions[up+1:down].count("video"),2)

    def test_collector_rejects_unrequested_mask_changes_before_wait_timeout(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "fresh.log"
            collector = smoke.MVSObservationCollector(object(), log, "fresh")
            expect = getattr(collector, "expect_mask", None)
            self.assertTrue(callable(expect), "collector must reject input outside the requested full mask")
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                expect(0)
                log.write_text("glueyneo: mvs B 0 0 0 0\n"
                               "glueyneo: mvs S 1 0 0 0\n"
                               "glueyneo: mvs V 1 0 1 202752\n")
                collector.drain()
                expect(32)
                with log.open("a") as stream:
                    stream.write("glueyneo: mvs S 2 16 1 202752\n"
                                 "glueyneo: mvs V 2 16 2 405504\n")
                with self.assertRaisesRegex(smoke.SmokeBlocked, "unexpected sampled input"):
                    collector.wait_for_video(2,32,0)

    def test_collector_accepts_only_the_frozen_bsv_samples_during_startup(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "fresh.log"
            collector = smoke.MVSObservationCollector(object(), log, "fresh")
            expect = getattr(collector, "expect_mask_schedule", None)
            self.assertTrue(callable(expect),
                            "startup replay must validate its fixed sample schedule")
            expect({40: 32})
            log.write_text(self.CHAIN)
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                records = collector.drain()
            self.assertEqual(records[-1]["sampled_mask"], 32)

        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "fresh.log"
            collector = smoke.MVSObservationCollector(object(), log, "fresh")
            collector.expect_mask_schedule({40: 16})
            log.write_text(self.CHAIN)
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    self.assertRaisesRegex(smoke.SmokeBlocked,
                                           "unexpected sampled input mask"):
                collector.drain()

    def test_collector_validates_compact_exact_transitions_across_frozen_3600_frames(self):
        origin = 99
        masks = smoke.compile_active_scene_callback_masks(
            [(3001, 0x40), (3011, 0), (3471, 0x60), (3501, 0), (3590, 0x20)],
            3600)
        expected = smoke.active_scene_expected_mask_changes(origin, masks)
        self.assertLessEqual(len(expected), 64)
        self.assertEqual(max(expected), origin + 3591)

        def prepare(log, *, schedule=expected):
            collector = smoke.MVSObservationCollector(object(), log, "frozen")
            log.write_text("glueyneo: mvs B 0 0 0 0\n"
                           "glueyneo: mvs S 1 0 0 0\n"
                           "glueyneo: mvs V 1 0 1 202752\n"
                           f"glueyneo: mvs V {origin} 0 {origin} {origin * 202752}\n")
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                collector.drain()
            collector.expect_mask_schedule(schedule, exact_changes=True)
            return collector

        def append_transitions(log, changes, *, omit=None, extra=None,
                               wrong_post_change_video=False):
            rows = [(sequence, mask) for sequence, mask in sorted(changes.items())
                    if sequence != omit]
            if extra is not None:
                rows.append(extra)
                rows.sort()
            output = []
            last_video = origin
            for sequence, mask in rows:
                cycles_before = (sequence - 1) * 202752
                output.append(f"glueyneo: mvs S {sequence} {mask} {last_video} {cycles_before}\n")
                if wrong_post_change_video and sequence == rows[0][0]:
                    output.append(f"glueyneo: mvs V {sequence + 1} 0 {sequence + 1} "
                                  f"{(sequence + 1) * 202752}\n")
                    break
                output.append(f"glueyneo: mvs V {sequence} {mask} {sequence} "
                              f"{sequence * 202752}\n")
                last_video = sequence
            with log.open("a") as stream:
                stream.writelines(output)

        with tempfile.TemporaryDirectory() as temporary, \
                mock.patch.object(smoke, "frontend_exited", return_value=False):
            log = Path(temporary) / "valid.log"
            collector = prepare(log)
            append_transitions(log, expected)
            collector.drain()
            collector.complete_mask_schedule(origin + 3600)
            self.assertEqual(collector.expected_schedule_seen, set(expected))

            oversized = Path(temporary) / "oversized.log"
            excess_collector = smoke.MVSObservationCollector(object(), oversized, "frozen")
            with self.assertRaisesRegex(smoke.SmokeBlocked, "invalid expected input schedule"):
                excess_collector.expect_mask_schedule(
                    {sequence: 0 for sequence in range(1, smoke.MVS_OBSERVATION_LIMIT + 2)},
                    exact_changes=True)

            missing_log = Path(temporary) / "missing.log"
            missing = prepare(missing_log)
            append_transitions(missing_log, expected, omit=max(expected))
            missing.drain()
            with self.assertRaisesRegex(smoke.SmokeBlocked, "missing expected sampled input transition"):
                missing.complete_mask_schedule(origin + 3600)

            shifted_log = Path(temporary) / "shifted.log"
            shifted_schedule = dict(expected)
            first_change = min(shifted_schedule)
            shifted_schedule[first_change + 1] = shifted_schedule.pop(first_change)
            shifted = prepare(shifted_log, schedule=shifted_schedule)
            append_transitions(shifted_log, expected)
            with self.assertRaisesRegex(smoke.SmokeBlocked, "missing expected sampled input transition|unexpected sampled input mask transition"):
                shifted.drain()

            wrong_log = Path(temporary) / "wrong-mask.log"
            wrong = prepare(wrong_log)
            altered = dict(expected)
            altered[min(altered)] ^= 0x20
            wrong.expect_mask_schedule(altered, exact_changes=True)
            append_transitions(wrong_log, expected)
            with self.assertRaisesRegex(smoke.SmokeBlocked, "unexpected sampled input mask"):
                wrong.drain()

            extra_log = Path(temporary) / "extra.log"
            extra = prepare(extra_log)
            append_transitions(extra_log, expected, extra=(origin + 1, 4))
            with self.assertRaisesRegex(smoke.SmokeBlocked, "unexpected sampled input mask transition"):
                extra.drain()

            post_video_log = Path(temporary) / "post-video.log"
            post_video = prepare(post_video_log)
            append_transitions(post_video_log, expected, wrong_post_change_video=True)
            with self.assertRaises(smoke.SmokeBlocked):
                post_video.drain()

    def test_process_local_startup_freezes_neutral_origin_before_active_replay(self):
        order = []

        def record(kind, sequence, mask, video, cycles):
            return {"event_kind": kind, "sample_sequence": sequence,
                    "sampled_mask": mask, "successful_video_sequence": video,
                    "executed_cycles": cycles}

        class Collector:
            def __init__(self):
                self.pending = [record("S", 11, 1, 10, 10 * 202752)]

            def expect_mask(self, mask):
                order.append(("expect", mask))

            def expect_mask_schedule(self, schedule, *, exact_changes=False):
                order.append(("expect-schedule", schedule, exact_changes))

            def drain(self):
                pending, self.pending = self.pending, []
                return pending

            def wait_for_video(self, target, mask, _timeout, *,
                               accept_historical_match=False):
                order.append(("wait-video", target, mask, accept_historical_match))
                if target == 11:
                    return [record("V", 11, 1, 11, 11 * 202752)]
                if target == 19:
                    # Sparse collector cadence can skip odd global sequence 19.
                    return [record("V", 20, 1, 20, 20 * 202752)]
                if target in (20, 610):
                    return [record("V", target + 2, 0, target + 2,
                                   (target + 2) * 202752)]
                if target == 621:
                    return [record("S", 621, 0, 620, 621 * 202752),
                            record("V", 621, 0, 621, 621 * 202752)]
                return []

        class Owner:
            def __init__(self, collector):
                self.collector = collector
                self.played = []
                self.process = self
                self.process_log = Path("synthetic-process-output.log")
                self.deadline = 10.0
                self.paused = False
                self.core_frames = 0
                self.registration_frame_counts = []

            def play(self, masks, *, dense_ranges=None):
                before = self.core_frames
                # Model file serialization plus stdin acknowledgement latency:
                # an unpaused guest advances two callbacks during the operation.
                if not self.paused:
                    self.core_frames += 2
                self.played.append((list(masks), dense_ranges))
                order.append(("play", len(self.played)))
                if len(self.played) == 1:
                    self.collector.pending = [record("S", 11, 1, 10, 10 * 202752),
                                              record("V", 11, 1, 11, 11 * 202752)]
                elif len(self.played) == 2:
                    self.collector.pending = [record("P", 620, 2, 620,
                                                     620 * 202752)]
                else:
                    self.registration_frame_counts.append((before, self.core_frames))
                return {"sha256": "a" * 64}

            def halt(self):
                order.append(("halt", len(self.played)))
                if len(self.played) == 1:
                    self.collector.pending = [record("S", 20, 0, 20,
                                                     19 * 202752)]
            def send(self, command):
                order.append(("send", command))
                if command == "PAUSE_TOGGLE":
                    self.paused = not self.paused
                elif command == "FRAMEADVANCE":
                    if not self.paused:
                        raise AssertionError("FRAMEADVANCE requires the paused owner")
                    self.core_frames += 1

            def completed_core_frame_count(self):
                return self.core_frames

        collector = Collector()
        owner = Owner(collector)
        def wait_paused(process, _collector):
            order.append(("paused", process.paused))
            self.assertTrue(process.paused)
            return 620

        def wait_frame_rows(_log, process, target, _deadline):
            order.append(("frame-rows", target))
            return [{"sequence": sequence} for sequence in range(1, target + 1)]

        with mock.patch.object(smoke, "time") as fake_time:
            fake_time.sleep.side_effect = lambda _seconds: None
            with mock.patch.object(
                    smoke, "_wait_for_private_paused_mvs_frontend",
                    side_effect=wait_paused), mock.patch.object(
                    smoke, "wait_for_private_frontend_frame_rows",
                    side_effect=wait_frame_rows):
                origin, origin_sample, active_masks = smoke._run_process_local_startup(
                    collector, owner,
                    {"successful_video_sequence": 10, "sample_sequence": 10},
                    {"active_frames": 3600}, [(3001, 0x40), (3011, 0)], [],
                    lambda: 10.0)
        self.assertEqual((origin, origin_sample), (621, 621))
        self.assertEqual(len(active_masks), 3601)
        self.assertEqual(owner.played[0][0][0], 0)
        self.assertTrue(all(mask == 1 for mask in owner.played[0][0][1:]),
                        "Coin remains held until the observed legacy +8-video threshold")
        self.assertLess(order.index(("expect", 1)), order.index(("play", 1)))
        self.assertLess(order.index(("expect", 0)), order.index(("halt", 1)))
        self.assertIn(("wait-video", 19, 1, True), order)
        self.assertLess(order.index(("paused", True)), order.index(("halt", 2)))
        self.assertLess(order.index(("halt", 2)), order.index(("send", "FRAMEADVANCE")))
        self.assertLess(order.index(("send", "FRAMEADVANCE")),
                        order.index(("frame-rows", 5)))
        self.assertEqual(owner.registration_frame_counts, [(5, 5)],
                         "active replay serialization and acknowledgement must not advance the guest")
        self.assertEqual(owner.paused, False, "resume only after active replay registration")
        expected = next(event for event in order if event[0] == "expect-schedule")
        self.assertEqual(expected[1], {origin_sample + 3002: 0x40,
                                       origin_sample + 3012: 0})

    def test_replay_wait_can_accept_target_video_after_later_neutral_frames(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "fresh.log"
            collector = smoke.MVSObservationCollector(object(), log, "fresh")
            log.write_text(self.CHAIN +
                           "glueyneo: mvs S 41 0 40 8110080\n"
                           "glueyneo: mvs V 41 0 41 8312832\n")
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                try:
                    records = collector.wait_for_video(
                        40, 32, 0, accept_historical_match=True)
                except TypeError:
                    self.fail("replay waits must accept a matching target video already in history")
        self.assertTrue(any(record["event_kind"] == "V" and
                            record["successful_video_sequence"] == 40 and
                            record["sampled_mask"] == 32 for record in records))
        self.assertEqual(records[-1]["sampled_mask"], 0)

    def test_capture_upper_bound_precedes_post_completion_keyup_callbacks(self):
        test = self
        actions = []
        class Collector:
            invocation_id = "fresh"
            def __init__(self):
                self.text = test.CHAIN
                self.records = test.parse(self.text)
                self.sequence = 40
            def drain(self):
                return list(self.records)
            def wait_for_video(self, target, mask, timeout):
                self.sequence = max(self.sequence + 1,target)
                self.text += f"glueyneo: mvs V {self.sequence} 32 {self.sequence} {self.sequence * 202752}\n"
                self.records = test.parse(self.text)
                actions.append(("video",self.sequence))
                return list(self.records)
        collector = Collector()
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            fresh = directory / "fresh.png"
            fresh.write_bytes(active_png_fixture(b"complete stable PNG"))
            with mock.patch.object(smoke,"screenshot_snapshot",return_value={}), \
                 mock.patch.object(smoke,"select_active_scene_png",side_effect=lambda *args: smoke.snapshot_active_scene_png(fresh, {})), \
                 mock.patch.object(smoke,"read_png_capture_geometry",return_value=(320,224)), \
                 mock.patch.object(smoke,"post_key_transition",side_effect=lambda key,down:actions.append(("down" if down else "up",key))):
                stored,binding=smoke.request_active_scene_screenshot(collector,directory,32)
                self.assertEqual(stored.read_bytes(),active_png_fixture(b"complete stable PNG"))
        upper=binding["successful_video_interval"][1]
        self.assertLess(upper,collector.sequence,
                        "post-completion keyup callbacks belong to cleanup, not the capture interval")
        up=actions.index(("up",100))
        self.assertEqual([seq for kind,seq in actions[up+1:] if kind=="video"], [upper+1,upper+2])
        self.assertEqual(binding["exact_frame"],"unknown")

    def test_png_first_seen_after_release_keeps_wider_interval(self):
        test=self
        held=[False]
        class Collector:
            invocation_id="fresh"
            def __init__(self):
                self.text=test.CHAIN
                self.records=test.parse(self.text)
                self.sequence=40
            def drain(self):
                if held[0]:
                    self.wait_for_video(self.sequence+1,32,1)
                return list(self.records)
            def wait_for_video(self,target,mask,timeout):
                self.sequence=max(self.sequence+1,target)
                self.text+=f"glueyneo: mvs V {self.sequence} 32 {self.sequence} {self.sequence*202752}\n"
                self.records=test.parse(self.text)
                return list(self.records)
        collector=Collector()
        with tempfile.TemporaryDirectory() as temporary:
            directory=Path(temporary)
            fresh=directory/"late.png"
            fresh.write_bytes(active_png_fixture(b"late complete PNG"))
            with mock.patch.object(smoke,"screenshot_snapshot",return_value={}), \
                 mock.patch.object(smoke,"select_active_scene_png",side_effect=lambda *args: None if held[0] else smoke.snapshot_active_scene_png(fresh,{})), \
                 mock.patch.object(smoke,"read_png_capture_geometry",return_value=(320,224)), \
                 mock.patch.object(smoke,"post_key_transition",side_effect=lambda key,down:held.__setitem__(0,down)):
                _,binding=smoke.request_active_scene_screenshot(collector,directory,32)
        self.assertEqual(binding["successful_video_interval"][0],40)
        self.assertGreater(binding["successful_video_interval"][1],48)
        self.assertEqual(binding["successful_video_interval"][1],collector.sequence)
        self.assertEqual(binding["exact_frame"],"unknown")

    def test_bounded_png_header_checks_crc_and_wrong_geometry(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/"header.png"
            import struct
            body=struct.pack(">IIBBBBB",320,224,8,2,0,0,0)
            chunk=b"IHDR"+body
            header=b"\x89PNG\r\n\x1a\n"+struct.pack(">I",13)+chunk+struct.pack(">I",zlib.crc32(chunk)&0xffffffff)
            path.write_bytes(header)
            self.assertEqual(smoke.read_png_capture_geometry(path),(320,224))
            path.write_bytes(header[:-1]+bytes([header[-1]^1]))
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.read_png_capture_geometry(path)
            path.write_bytes(header[:12])
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.read_png_capture_geometry(path)
            path.write_bytes(header)
            path.write_bytes(active_png_fixture(width=321))
            self.assertIsNone(smoke.snapshot_active_scene_png(path,{}))

    def test_active_completion_requires_full_png_validation_after_clean_quit(self):
        order=[]
        process=mock.Mock(pid=4321,returncode=None)
        records=[dict(event_kind="R",sampled_mask=0,successful_video_sequence=1,sample_sequence=1),
                 dict(event_kind="P",sampled_mask=2,successful_video_sequence=700,sample_sequence=700),
                 dict(event_kind="V",sampled_mask=0,successful_video_sequence=900,sample_sequence=900)]
        collector=mock.Mock(records=records)
        collector.drain.return_value=records
        collector.wait_for_video.return_value=records
        def quit_frontend(*args):
            self.assertFalse(self.sampler.stop.called,
                             "RSS sampling must continue until the owned child is reaped")
            order.append("quit")
            process.returncode=0
            return True
        def full_decode(path):
            self.assertEqual(process.returncode,0,"full validation must follow clean owned frontend exit")
            order.append("full-decode")
            raise smoke.SmokeBlocked("video","synthetic invalid pixel stream")
        with tempfile.TemporaryDirectory() as temporary:
            directory=Path(temporary)/"captures"
            args=mock.Mock(timeout=1,capture_dir=directory,child_pid_file=None,
                           process_local_input=False)
            def capture(*args, **kwargs):
                path=directory/"capture.png"
                path.write_bytes(b"plausible header but invalid pixel stream")
                return path,dict(capture_sha256=smoke.sha256(path),invocation_id="a" * 32)
            with mock.patch.object(smoke,"validate_inputs",return_value=(Path("app"),Path("core"),Path("content"),
                         {"content_kind":"selected-mvs","bundle_id":smoke.EXPECTED_BUNDLE_IDENTIFIER})), \
                 mock.patch.object(smoke,"MVSObservationCollector",return_value=collector), \
                 mock.patch.object(smoke,"HeldMVSKeys"), \
                 mock.patch.object(smoke,"preflight_keyboard_posting"), \
                 mock.patch.object(smoke,"focus_owned_frontend"), \
                 mock.patch.object(smoke,"refuse_stacked_launch"), \
                 mock.patch.object(smoke,"record_child_pid"), \
                 mock.patch.object(smoke,"request_frontend_quit",side_effect=quit_frontend), \
                 mock.patch.object(smoke,"frontend_returncode",return_value=0), \
                 mock.patch.object(smoke,"kill_launched_group"), \
                 mock.patch.object(smoke,"request_active_scene_screenshot",side_effect=capture), \
                 mock.patch.object(smoke,"decode_png",side_effect=full_decode), \
                 mock.patch.object(smoke.subprocess,"Popen",return_value=process):
                with self.assertRaisesRegex(smoke.SmokeBlocked,"invalid pixel stream"):
                    smoke.run_mvs_active_scene(args,{"events":[],"capture_frames":[1],"active_frames":2},invocation_id="a" * 32)
        self.assertEqual(order,["quit","full-decode"])
        self.sampler.stop.assert_called_once()

    def test_async_png_is_polled_while_hotkey_held_before_release_cleanup(self):
        test=self
        held=[False]
        checked=[]
        class Collector:
            invocation_id="fresh"
            def __init__(self):
                self.text=test.CHAIN
                self.records=test.parse(self.text)
                self.sequence=40
            def drain(self):
                return list(self.records)
            def wait_for_video(self,target,mask,timeout):
                self.sequence=max(self.sequence+1,target)
                self.text+=f"glueyneo: mvs V {self.sequence} 32 {self.sequence} {self.sequence*202752}\n"
                self.records=test.parse(self.text)
                return list(self.records)
        collector=Collector()
        with tempfile.TemporaryDirectory() as temporary:
            directory=Path(temporary)
            fresh=directory/"async.png"
            fresh.write_bytes(active_png_fixture(b"complete asynchronous PNG"))
            def select(*args):
                checked.append(held[0])
                return smoke.snapshot_active_scene_png(fresh,{}) if len(checked)>=3 else None
            def post(key,down):
                held[0]=down
            with mock.patch.object(smoke,"screenshot_snapshot",return_value={}), \
                 mock.patch.object(smoke,"select_active_scene_png",side_effect=select), \
                 mock.patch.object(smoke,"read_png_capture_geometry",return_value=(320,224)), \
                 mock.patch.object(smoke,"post_key_transition",side_effect=post):
                path,binding=smoke.request_active_scene_screenshot(collector,directory,32)
                self.assertEqual(path.read_bytes(),active_png_fixture(b"complete asynchronous PNG"))
        self.assertEqual(checked[:3],[True,True,True],
                         "asynchronous PNG needs another availability poll before keyup cleanup")
        self.assertEqual(binding["exact_frame"],"unknown")

    def test_active_launch_identity_rejects_frontend_config_rewrite(self):
        process=mock.Mock(pid=4321,returncode=None)
        records=[dict(event_kind="R",sampled_mask=0,successful_video_sequence=1,sample_sequence=1),
                 dict(event_kind="P",sampled_mask=2,successful_video_sequence=700,sample_sequence=700),
                 dict(event_kind="V",sampled_mask=0,successful_video_sequence=900,sample_sequence=900)]
        collector=mock.Mock(records=records)
        collector.drain.return_value=records
        collector.wait_for_video.return_value=records
        launch_identity={}
        def launch(command,**kwargs):
            config=Path(command[command.index("--config")+1])
            launch_identity.update(path=config,text=config.read_text())
            return process
        def quit_frontend(*args):
            process.returncode=0
            launch_identity["path"].write_text('# synthetic frontend rewritten configuration\n')
            return True
        with tempfile.TemporaryDirectory() as temporary:
            directory=Path(temporary)/"captures"
            content=Path(temporary)/"content"
            content.write_bytes(b"original synthetic media identity")
            args=mock.Mock(timeout=1,capture_dir=directory,child_pid_file=None,
                           process_local_input=False)
            def capture(*args, **kwargs):
                path=directory/"capture.png"
                path.write_bytes(b"synthetic pixels")
                return path,dict(capture_sha256=smoke.sha256(path),invocation_id="a" * 32)
            with mock.patch.object(smoke,"validate_inputs",return_value=(Path("app"),Path("core"),content,
                         {"content_kind":"selected-mvs","bundle_id":smoke.EXPECTED_BUNDLE_IDENTIFIER})), \
                 mock.patch.object(smoke,"MVSObservationCollector",return_value=collector), \
                 mock.patch.object(smoke,"HeldMVSKeys"), \
                 mock.patch.object(smoke,"preflight_keyboard_posting"), \
                 mock.patch.object(smoke,"focus_owned_frontend"), \
                 mock.patch.object(smoke,"refuse_stacked_launch"), \
                 mock.patch.object(smoke,"record_child_pid"), \
                 mock.patch.object(smoke,"request_frontend_quit",side_effect=quit_frontend), \
                 mock.patch.object(smoke,"frontend_returncode",return_value=0), \
                 mock.patch.object(smoke,"kill_launched_group"), \
                 mock.patch.object(smoke,"request_active_scene_screenshot",side_effect=capture), \
                 mock.patch.object(smoke,"decode_png",return_value=(320,224,3,b"")), \
                 mock.patch.object(smoke.subprocess,"Popen",side_effect=launch):
                with self.assertRaisesRegex(smoke.SmokeBlocked,"configuration changed"):
                    smoke.run_mvs_active_scene(args,{"events":[],"capture_frames":[1],"active_frames":2},invocation_id="a" * 32)
        self.assertIn('config_save_on_exit = "false"',launch_identity["text"])

    def test_active_scene_retains_requested_configuration_workspace(self):
        with tempfile.TemporaryDirectory(prefix="active-scene-workspace-") as temporary:
            root = Path(temporary)
            run_directory = root / ("run-" + "a" * 32)
            run_directory.mkdir()
            captures = run_directory / "captures"
            work_directory = (run_directory / "work").resolve()
            content = root / "content.gnmv"
            content.write_bytes(b"synthetic selected content")
            args = mock.Mock(timeout=1, capture_dir=captures, child_pid_file=None,
                             configuration_work_directory=work_directory,
                             process_local_input=False)
            with mock.patch.object(smoke, "validate_inputs", return_value=(
                    Path("app"), Path("core"), content,
                    {"content_kind": "selected-mvs",
                     "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER})), \
                 mock.patch.object(smoke, "preflight_keyboard_posting"), \
                 mock.patch.object(smoke, "refuse_stacked_launch"), \
                 mock.patch.object(smoke, "launch_window",
                                   return_value=contextlib.nullcontext()), \
                 mock.patch.object(smoke.subprocess, "Popen",
                                   side_effect=OSError("synthetic unavailable launch")) as launch:
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked, "pinned active scene frontend could not be started"):
                    smoke.run_mvs_active_scene(
                        args, {"events": [], "capture_frames": [1], "active_frames": 2},
                        invocation_id="a" * 32)

            self.assertTrue(
                work_directory.is_dir(),
                "the retained report points into a per-run workspace that must outlive the invocation")
            command = launch.call_args.args[0]
            config = Path(command[command.index("--config") + 1])
            self.assertEqual(config.parent, work_directory.resolve())
            self.assertTrue(config.is_file())

    def test_active_scene_rejects_workspace_outside_capture_run(self):
        with tempfile.TemporaryDirectory(prefix="active-scene-workspace-boundary-") as temporary:
            root = Path(temporary)
            run_directory = root / ("run-" + "b" * 32)
            run_directory.mkdir()
            captures = run_directory / "captures"
            captures.mkdir()
            outside = root / "outside" / "work"
            args = mock.Mock(configuration_work_directory=outside)

            with self.assertRaises(smoke.SmokeBlocked) as caught:
                smoke._active_scene_workspace_scope(args, captures)

            self.assertEqual(caught.exception.stage, "workspace")
            self.assertFalse(outside.exists(), "invalid paths must be rejected before creating output")

    def test_active_preflight_failure_retains_private_diagnostic(self):
        failure=smoke.SmokeBlocked("input","synthetic invalid selected content")
        with tempfile.TemporaryDirectory() as temporary:
            args=mock.Mock(timeout=1,capture_dir=Path(temporary)/"captures",child_pid_file=None,
                           process_local_input=False)
            with mock.patch.object(smoke,"validate_inputs",side_effect=failure):
                with self.assertRaisesRegex(smoke.SmokeBlocked,"synthetic invalid selected content") as caught:
                    smoke.run_mvs_active_scene(args,{"events":[],"capture_frames":[1],"active_frames":2},
                                               invocation_id="a" * 32)
        self.assertEqual(caught.exception.diagnostic,{
            "status":"incomplete","stage":"input",
            "failure_reason":"synthetic invalid selected content","invocation_id":"a" * 32,
            "observations":[],"captures":[],"observed_events":[]})

    def test_active_keyboard_preflight_failure_retains_readbacks_before_focus(self):
        process=mock.Mock(pid=4321,returncode=None)
        with mock.patch.object(smoke,"frontend_exited",return_value=False), \
             mock.patch.object(smoke,"_exited_unreaped",return_value=False), \
             mock.patch.object(smoke,"frontmost_pid",return_value=1234), \
             mock.patch.object(smoke,"running_retroarch_pids",return_value={1234,4321}), \
             mock.patch.object(smoke,"_keyboard_services",side_effect=OSError("synthetic permission denial")), \
             mock.patch.object(smoke,"focus_owned_frontend") as focus:
            with self.assertRaisesRegex(smoke.SmokeBlocked,"could not inject frontend keyboard input") as caught:
                with smoke.HeldMVSKeys(process):
                    self.fail("failed preflight must not enter the owned-key context")
        diagnostic=getattr(caught.exception,"diagnostic",None)
        if not isinstance(diagnostic,dict):
            diagnostic={}
        self.assertEqual(diagnostic.get("preactivation_readbacks"),{
            "owned_pid":4321,"owned_process_exited":False,
            "foreground_pid":1234,"foreground_readback":"available",
            "retroarch_pids":[1234,4321],"retroarch_process_readback":"available",
            "foreground_is_owned":False,"owned_pid_present":True})
        focus.assert_not_called()

    def test_active_scene_focuses_after_first_video_before_waiting_for_game_ready(self):
        process=mock.Mock(pid=4321,returncode=None)
        collector=mock.Mock()
        order=[]
        calls=[0]
        first_video=[
            dict(event_kind="B"),
            dict(event_kind="S"),
            dict(event_kind="V"),
        ]
        def drain():
            order.append("drain")
            calls[0]+=1
            if calls[0] == 1:
                return first_video
            raise smoke.SmokeBlocked("observations","synthetic stop before ready event")
        collector.drain.side_effect=drain
        def focus(_process):
            order.append("focus")
        def quit_frontend(*_args):
            process.returncode=0
            return True
        with tempfile.TemporaryDirectory() as temporary:
            args=mock.Mock(timeout=1,capture_dir=Path(temporary)/"captures",child_pid_file=None,
                           process_local_input=False)
            with mock.patch.object(smoke,"validate_inputs",return_value=(Path("app"),Path("core"),Path("content"),
                         {"content_kind":"selected-mvs","bundle_id":smoke.EXPECTED_BUNDLE_IDENTIFIER})), \
                 mock.patch.object(smoke,"MVSObservationCollector",return_value=collector), \
                 mock.patch.object(smoke,"preflight_keyboard_posting"), \
                 mock.patch.object(smoke,"frontend_exited",return_value=False), \
                 mock.patch.object(smoke,"_exited_unreaped",return_value=False), \
                 mock.patch.object(smoke,"frontmost_pid",return_value=1234), \
                 mock.patch.object(smoke,"running_retroarch_pids",return_value={1234,4321}), \
                 mock.patch.object(smoke,"refuse_stacked_launch"), \
                 mock.patch.object(smoke,"launch_window",return_value=contextlib.nullcontext()), \
                 mock.patch.object(smoke,"record_child_pid"), \
                 mock.patch.object(smoke,"request_frontend_quit",side_effect=quit_frontend), \
                 mock.patch.object(smoke,"kill_launched_group"), \
                 mock.patch.object(smoke,"retain_frontend_logs",return_value=("unknown",[],[])), \
                 mock.patch.object(smoke,"focus_owned_frontend",side_effect=focus), \
                 mock.patch.object(smoke.subprocess,"Popen",return_value=process):
                with self.assertRaisesRegex(smoke.SmokeBlocked,"synthetic stop before ready event"):
                    smoke.run_mvs_active_scene(args,{"events":[],"capture_frames":[1],"active_frames":2},
                                               invocation_id="a" * 32)
        self.assertEqual(order,["drain","focus","drain"],
                         "focus the owned frontend after its window renders, before waiting on guest readiness")

    def test_active_owned_focus_reads_process_identity_before_activation(self):
        process=mock.Mock(pid=4321,returncode=None)
        keys=smoke.HeldMVSKeys(process)
        order=[]
        snapshots=[]
        def foreground():
            order.append("foreground")
            return 1234
        def processes():
            order.append("processes")
            return {4321}
        def focus(_process):
            order.append("focus")
            snapshots.append(getattr(keys,"preactivation_readbacks",None))
        with mock.patch.object(smoke,"frontend_exited",return_value=False), \
             mock.patch.object(smoke,"_exited_unreaped",return_value=False), \
             mock.patch.object(smoke,"frontmost_pid",side_effect=foreground), \
             mock.patch.object(smoke,"running_retroarch_pids",side_effect=processes), \
             mock.patch.object(smoke,"focus_owned_frontend",side_effect=focus), \
             mock.patch.object(smoke,"post_key_transition"):
            keys.post_key(32,True)
        self.assertEqual(snapshots[0],{
            "owned_pid":4321,"owned_process_exited":False,
            "foreground_pid":1234,"foreground_readback":"available",
            "retroarch_pids":[4321],"retroarch_process_readback":"available",
            "foreground_is_owned":False,"owned_pid_present":True})
        self.assertEqual(order,["foreground","processes","focus"])

    def test_active_observation_failure_records_process_readbacks_before_cleanup(self):
        process=mock.Mock(pid=4321,returncode=None)
        collector=mock.Mock()
        collector.drain.side_effect=smoke.SmokeBlocked(
            "observations","synthetic unexpected sampled input mask")
        order=[]
        def frontmost():
            order.append("foreground")
            return 1234
        def process_list():
            order.append("processes")
            return {1234,4321}
        def quit_frontend(*_args):
            order.append("quit")
            process.returncode=0
            return True
        with tempfile.TemporaryDirectory() as temporary:
            args=mock.Mock(timeout=1,capture_dir=Path(temporary)/"captures",child_pid_file=None,
                           process_local_input=False)
            with mock.patch.object(smoke,"validate_inputs",return_value=(Path("app"),Path("core"),Path("content"),
                         {"content_kind":"selected-mvs","bundle_id":smoke.EXPECTED_BUNDLE_IDENTIFIER})), \
                 mock.patch.object(smoke,"MVSObservationCollector",return_value=collector), \
                 mock.patch.object(smoke,"preflight_keyboard_posting"), \
                 mock.patch.object(smoke,"frontend_exited",return_value=False), \
                 mock.patch.object(smoke,"_exited_unreaped",return_value=False), \
                 mock.patch.object(smoke,"frontmost_pid",side_effect=frontmost), \
                 mock.patch.object(smoke,"running_retroarch_pids",side_effect=process_list), \
                 mock.patch.object(smoke,"refuse_stacked_launch"), \
                 mock.patch.object(smoke,"launch_window",return_value=contextlib.nullcontext()), \
                 mock.patch.object(smoke,"record_child_pid"), \
                 mock.patch.object(smoke,"request_frontend_quit",side_effect=quit_frontend), \
                 mock.patch.object(smoke,"frontend_returncode",return_value=0), \
                 mock.patch.object(smoke,"kill_launched_group"), \
                 mock.patch.object(smoke,"retain_frontend_logs",return_value=("unknown",[],[])), \
                 mock.patch.object(smoke,"focus_owned_frontend") as focus, \
                 mock.patch.object(smoke,"post_key_transition") as post_key, \
                 mock.patch.object(smoke.subprocess,"Popen",return_value=process):
                with self.assertRaisesRegex(smoke.SmokeBlocked,"unexpected sampled input mask") as caught:
                    smoke.run_mvs_active_scene(args,{"events":[],"capture_frames":[1],"active_frames":2},
                                               invocation_id="a" * 32)
        self.assertEqual(getattr(caught.exception,"diagnostic",{}).get("failure_process_readbacks"),{
            "owned_pid":4321,"owned_process_exited":False,
            "foreground_pid":1234,"foreground_readback":"available",
            "retroarch_pids":[1234,4321],"retroarch_process_readback":"available",
            "foreground_is_owned":False,"owned_pid_present":True})
        self.assertEqual(order,["foreground","processes","quit"],
                         "capture readbacks inside the owned invocation before cleanup")
        focus.assert_not_called()
        post_key.assert_not_called()

    def test_active_launch_separates_mirrored_stdout_from_observed_stderr(self):
        with tempfile.TemporaryDirectory() as temporary:
            args = mock.Mock(timeout=1,capture_dir=Path(temporary)/"captures",child_pid_file=None,
                             process_local_input=False)
            with mock.patch.object(smoke,"validate_inputs",return_value=(Path("app"),Path("core"),Path("content"),
                         {"content_kind":"selected-mvs","bundle_id":smoke.EXPECTED_BUNDLE_IDENTIFIER})), \
                 mock.patch.object(smoke,"preflight_keyboard_posting"), \
                 mock.patch.object(smoke,"refuse_stacked_launch"), \
                 mock.patch.object(smoke.subprocess,"Popen",side_effect=OSError("synthetic unavailable launch")) as launch:
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke.run_mvs_active_scene(args,{"events":[],"capture_frames":[1],"active_frames":2},invocation_id="a" * 32)
            command=launch.call_args.args[0]
            for flag in ("--max-frames=8192","--no-patch","--sram-mode=noload-nosave"):
                self.assertIn(flag,command,"active invocation must bound frames and isolate persistent inputs")
            kwargs=launch.call_args.kwargs
            self.assertNotEqual(kwargs["stderr"],subprocess.STDOUT,
                                "RA macOS mirrors buffered stdout and flushed stderr; never merge observation channels")
            self.assertIsNot(kwargs["stdout"],kwargs["stderr"])

    def test_active_schedule_rejects_bad_bounds_before_any_launch(self):
        with mock.patch.object(smoke, "validate_inputs", return_value=(Path("app"), Path("core"), Path("content"),
                                  {"content_kind":"selected-mvs"})), \
             mock.patch.object(smoke.subprocess, "Popen") as launch:
            for schedule in ({"events": [], "capture_frames": [1], "active_frames": True},
                             {"events": [[-1,32]], "capture_frames": [1], "active_frames": 10},
                             {"events": [], "capture_frames": [2,1], "active_frames": 10}):
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke.run_mvs_active_scene(
                        mock.Mock(timeout=1, process_local_input=False), schedule,
                        invocation_id="a" * 32)
        launch.assert_not_called()

    def test_process_local_schedule_rejects_final_frame_event_before_launch(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            content, bios = root / "game.zip", root / "bios.zip"
            args = mock.Mock(timeout=1, capture_dir=root / "captures",
                             child_pid_file=None, content=content,
                             comparison_bundle=content, system_bios=bios,
                             process_local_input=True)
            identity = {"content_kind": "selected-mvs", "content_route": "zip",
                        "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            with mock.patch.object(smoke, "validate_inputs",
                                   return_value=(Path("app"), Path("core"), content, identity)), \
                    mock.patch.object(smoke.subprocess, "Popen") as launch:
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked, "no post-target sample inside the frozen horizon"):
                    smoke.run_mvs_active_scene(
                        args, {"events": [[3600, 0x20]], "capture_frames": [1],
                               "active_frames": 3600}, invocation_id="d" * 32)
            launch.assert_not_called()

    def test_process_local_bsv_compiles_all_ten_frozen_pairs_at_target_plus_one(self):
        compile_masks = getattr(smoke, "compile_active_scene_callback_masks", None)
        self.assertTrue(callable(compile_masks))
        entry = [(3001, 0x40), (3011, 0)]
        pairs = {
            "right": ([(3471, 0x20), (3501, 0)], [(3471, 0), (3501, 0)]),
            "left": ([(3471, 0x10), (3501, 0)], [(3471, 0), (3501, 0)]),
            "fire": ([(3471, 0x40), (3496, 0)], [(3471, 0), (3496, 0)]),
            "combined": ([(3471, 0x60), (3501, 0)], [(3471, 0x20), (3501, 0)]),
            "scroll": ([(3471, 0x20), (3590, 0)], [(3471, 0), (3590, 0)]),
        }
        compiled = {}
        for pair, roles in pairs.items():
            for role, active in zip(("action", "control"), roles):
                events = sorted(entry + active)
                masks = compile_masks(events, 3600)
                compiled[(pair, role)] = masks
                self.assertEqual(len(masks), 3601)
                self.assertEqual(masks[0], 0)  # observed neutral origin/bootstrap
                self.assertEqual(masks[3001], 0)
                self.assertEqual(masks[3002], 0x40)
                self.assertEqual(masks[3011], 0x40)
                self.assertEqual(masks[3012], 0)
                self.assertEqual(masks[3471], 0)
                self.assertEqual(masks[3472], active[0][1])
                self.assertEqual(masks[active[-1][0] + 1], 0)
        self.assertEqual(len(compiled), 10, "all five action/control pairs remain separate cold schedules")
        expected = compiled[("combined", "action")]
        changed_mask = compile_masks(sorted(entry + [(3471, 0x20), (3501, 0)]), 3600)
        self.assertNotEqual(changed_mask, expected, "a changed selector mask must change the replay bytes")
        with self.assertRaises(smoke.SmokeBlocked):
            compile_masks([(3011, 0), (3001, 0x40), (3471, 0x20), (3501, 0)], 3600)
        with self.assertRaisesRegex(smoke.SmokeBlocked, "invalid process-local active input event"):
            compile_masks([(3600, 0x20)], 3600)

    def test_process_local_zip_owner_skips_keyboard_preflight_for_action_and_audio_replay(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            game, bios = root / "game.zip", root / "bios.zip"
            for path, member, data in ((game, "roms/p1.bin", b"synthetic game"),
                                       (bios, "neogeo.bin", b"synthetic BIOS")):
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr(member, data)
            identity = {"content_kind": "selected-mvs", "content_route": "zip",
                        "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
            process = mock.Mock(returncode=None, stdin=io.BytesIO(), pid=4327)
            process.poll.return_value = None
            stop = smoke.SmokeBlocked("synthetic", "stop after process-local owner entry")
            collector = mock.Mock()
            collector.drain.side_effect = stop
            replay = {"origin": 3, "masks": [0, 0, 0, 0x40, 0, 0],
                      "events": [
                          {"target_frame": 1, "mask": 0x40, "sample_sequence": 4,
                           "successful_video_sequence": 4},
                          {"target_frame": 2, "mask": 0, "sample_sequence": 5,
                           "successful_video_sequence": 5}]}
            cases = (
                ({"events": [[1, 0x40], [2, 0]], "capture_frames": [1],
                  "active_frames": 3}, None, None),
                ({"events": [[1, 0x40], [2, 0]], "capture_frames": [],
                  "active_frames": 3}, "muted", replay),
            )
            for case_index, (schedule, audio_control, input_replay) in enumerate(cases * 3):
                # Exercise the same cold/replayed routes with explicit native
                # activation and with the default no-activation behavior.
                assisted = case_index >= len(cases)
                activation_ok = case_index < 2 * len(cases)
                expected_message = ("stop after process-local owner entry" if activation_ok
                                    else "owned-PID activation could not be confirmed")
                with self.subTest(process_local_replay=input_replay is not None,
                                  owned_activation=assisted, activation_confirmed=activation_ok):
                    order = []
                    self.sampler.stop.reset_mock()
                    self.sampler.stop.side_effect = lambda: (
                        order.append("rss-sampler-stop") or
                        {"status": "measured", "sample_count": 1,
                         "max_rss_bytes": 1024})
                    args = mock.Mock(timeout=1, capture_dir=root / str(uuid.uuid4()),
                                     child_pid_file=None, content=game,
                                     comparison_bundle=game, system_bios=bios,
                                     process_local_input=True, activate_owned_pid=assisted)
                    collector.drain.side_effect = (
                        [[{"event_kind": "V"}], [{"event_kind": "R"}]]
                        if assisted else stop)
                    launch_process = mock.Mock(returncode=None, stdin=io.BytesIO(), pid=4327)
                    launch_process.poll.return_value = None
                    def cleanup_with_failure(_owner):
                        order.append("owner-reap")
                        raise smoke.SmokeBlocked(
                            "unload", "synthetic owned-child cleanup failure")

                    with mock.patch.object(smoke, "validate_inputs", return_value=(
                            Path("app"), Path("core"), game, identity)), \
                         mock.patch.object(smoke, "MVSObservationCollector", return_value=collector), \
                         mock.patch.object(smoke, "preflight_keyboard_posting",
                                           side_effect=AssertionError("process-local path used keyboard preflight")) as preflight, \
                         mock.patch.object(smoke, "HeldMVSKeys",
                                           side_effect=AssertionError("process-local path created keyboard owner")) as held_keys, \
                         mock.patch.object(smoke, "activate_owned_frontend_pid", return_value=activation_ok) as activate, \
                         mock.patch.object(smoke, "_run_process_local_startup", side_effect=stop), \
                         mock.patch.object(smoke.OwnedActiveSceneInput, "verify_runtime_state_path", side_effect=stop), \
                         mock.patch.object(smoke.OwnedActiveSceneInput, "cleanup",
                                           autospec=True,
                                           side_effect=cleanup_with_failure) as cleanup, \
                         mock.patch.object(smoke, "refuse_stacked_launch"), \
                         mock.patch.object(smoke, "launch_window", return_value=contextlib.nullcontext()), \
                         mock.patch.object(smoke, "record_child_pid"), \
                         mock.patch.object(smoke, "retain_frontend_logs", return_value=("unknown", [], [])), \
                         mock.patch.object(smoke.subprocess, "Popen", return_value=launch_process) as launch:
                        with self.assertRaisesRegex(smoke.SmokeBlocked, expected_message) as raised:
                            smoke.run_mvs_active_scene(
                                args, schedule, invocation_id="c" * 32,
                                audio_control=audio_control, input_replay=input_replay)
                    preflight.assert_not_called()
                    held_keys.assert_not_called()
                    if assisted:
                        activate.assert_called_once_with(launch_process)
                    else:
                        activate.assert_not_called()
                    cleanup.assert_called_once()
                    self.assertEqual(order, ["owner-reap", "rss-sampler-stop"],
                                     "RSS sampling must continue through owned-child cleanup")
                    self.assertEqual(raised.exception.stage, "synthetic" if activation_ok else "activation",
                                     "cleanup failure must not replace the primary failure")
                    if assisted:
                        self.assertIn("owned_pid_activation", raised.exception.diagnostic)
                        self.assertEqual(raised.exception.diagnostic["owned_pid_activation"], {
                            "method": "native AppKit activation with owned-PID readback",
                            "confirmed": activation_ok,
                        })
                    self.assertEqual(
                        raised.exception.diagnostic["secondary_cleanup_failure"],
                        "synthetic owned-child cleanup failure")
                    kwargs = launch.call_args.kwargs
                    self.assertIs(kwargs["stdin"], subprocess.PIPE)
                    self.assertIsNot(kwargs["stdout"], kwargs["stderr"])
                    self.assertIsNot(kwargs["stderr"], subprocess.STDOUT)


    def test_zip_audio_run_without_replay_can_omit_visual_capture_frames(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            game=root/"game.zip"; bios=root/"bios.zip"
            with zipfile.ZipFile(game,"w") as archive:
                archive.writestr("roms/p1.bin",b"synthetic game")
            with zipfile.ZipFile(bios,"w") as archive:
                archive.writestr("neogeo.bin",b"synthetic BIOS")
            args=mock.Mock(timeout=1,capture_dir=root/"captures",child_pid_file=None,
                           content=game,comparison_bundle=game,system_bios=bios,
                           process_local_input=False)
            identity={"content_kind":"selected-mvs","content_route":"zip",
                      "bundle_id":smoke.EXPECTED_BUNDLE_IDENTIFIER}
            with mock.patch.object(smoke,"validate_inputs",
                                   return_value=(Path("app"),Path("core"),game,identity)), \
                 mock.patch.object(smoke,"preflight_keyboard_posting"), \
                 mock.patch.object(smoke,"refuse_stacked_launch"), \
                 mock.patch.object(smoke,"launch_window",return_value=contextlib.nullcontext()), \
                 mock.patch.object(smoke.subprocess,"Popen",
                                   side_effect=OSError("synthetic stop after input validation")) as launch:
                try:
                    smoke.run_mvs_active_scene(
                        args,{"events":[[10,0]],"capture_frames":[],"active_frames":48},
                        invocation_id="a"*32,audio_control="normal")
                except smoke.SmokeBlocked as error:
                    self.assertEqual(error.stage,"launch",
                                     "ZIP audio-only bounds must pass before frontend launch")
                else:
                    self.fail("synthetic launch stop should be reported")
            launch.assert_called_once()

    def test_audio_only_without_captures_does_not_request_video_observation_burst(self):
        burst_start = getattr(smoke, "_active_scene_observation_burst_start", None)
        self.assertTrue(callable(burst_start), "observation burst scheduling must be explicit")
        self.assertIsNone(burst_start([]),
                          "audio-only traces already retain frame audio and input transitions")
        self.assertEqual(burst_start([3470, 3478, 3486, 3496, 3526, 3590]), 3430,
                         "visual captures still arm bounded dense video observations")


class OwnedProcessRssSamplerTests(unittest.TestCase):
    def test_samples_only_the_live_owned_child_and_reports_synthetic_rss(self):
        process = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(3)"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True)
        sampler = None
        def readback(command, **kwargs):
            self.assertEqual(command, ["/bin/ps", "-o", "rss=,lstart=", "-p", str(process.pid)])
            self.assertEqual(kwargs["timeout"], 1.0)
            return subprocess.CompletedProcess(command, 0, "512 Thu Oct 30 12:00:00 2026\n")
        try:
            sampler = smoke.OwnedProcessRssSampler(
                process, invocation_id="a" * 32, interval_seconds=0.02)
            with mock.patch.object(smoke.subprocess, "run", side_effect=readback):
                sampler.start()
                time.sleep(0.08)
                receipt = sampler.stop()
            self.assertEqual(receipt["status"], "measured")
            self.assertEqual(receipt["owned_pid"], process.pid)
            self.assertEqual(receipt["attribution"], "owned_direct_child")
            self.assertEqual(receipt["unit"], "bytes")
            self.assertGreater(receipt["sample_count"], 0)
            self.assertEqual(receipt["max_observed_rss_bytes"], 512 * 1024)
            self.assertEqual(receipt["peak_claim"], "observed_sampled_maximum_not_true_peak")
            self.assertFalse(sampler.thread.is_alive())
        finally:
            if sampler is not None:
                sampler.stop()
            smoke.kill_launched_group(process)
            process.wait(timeout=2)

    def test_unavailable_readback_is_explicit_and_never_a_memory_measurement(self):
        process = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(3)"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="b" * 32)
        try:
            with mock.patch.object(smoke.subprocess, "run", return_value=
                                   subprocess.CompletedProcess([], 1, "")):
                sampler.start()
                receipt = sampler.stop()
            self.assertEqual(receipt["status"], "unavailable")
            self.assertEqual(receipt["failure"], "owned_process_readback_unavailable")
            self.assertEqual(receipt["sample_count"], 0)
            self.assertIsNone(receipt["max_observed_rss_bytes"])
            self.assertFalse(sampler.thread.is_alive())
        finally:
            sampler.stop()
            smoke.kill_launched_group(process)
            process.wait(timeout=2)

    def test_exited_leader_stays_unreaped_until_owned_group_cleanup(self):
        process = subprocess.Popen(
            [sys.executable, "-c", "pass"], stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, start_new_session=True)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="c" * 32)
        try:
            deadline = time.monotonic() + 2
            while not smoke.frontend_exited(process) and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(smoke.frontend_exited(process))
            with mock.patch.object(process, "poll", side_effect=AssertionError("sampler reaped leader")), \
                    mock.patch.object(smoke.subprocess, "run") as readback:
                sampler.start()
                receipt = sampler.stop()
                readback.assert_not_called()
            self.assertTrue(sampler.stop_event.is_set())
            self.assertFalse(sampler.thread.is_alive())
            self.assertEqual(receipt["sample_count"], 0)
            self.assertIsNone(process.returncode)
            sweeps = []
            original_killpg = os.killpg
            def sweep(pgid, signum):
                sweeps.append(process.returncode)
                original_killpg(pgid, signum)
            with mock.patch.object(smoke.os, "killpg", side_effect=sweep):
                self.assertEqual(smoke.reap_frontend(process, 2.0), 0)
            self.assertEqual(sweeps, [None])
            self.assertIsNotNone(process.returncode)
        finally:
            sampler.stop()
            smoke.kill_launched_group(process)
            process.wait(timeout=2)

    def test_exit_during_readback_discards_sample_and_stops_sampling(self):
        process = mock.Mock(pid=4321, returncode=None)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="d" * 32)
        with mock.patch.object(smoke, "frontend_exited", side_effect=[False, True]) as exited, \
                mock.patch.object(smoke.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], 0, "512 synthetic-start\n")):
            sampler._sample_once()
        self.assertEqual(exited.call_count, 2)
        process.poll.assert_not_called()
        self.assertEqual(sampler.stop()["sample_count"], 0)
        self.assertTrue(sampler.stop_event.is_set())

    def test_zero_rss_during_shutdown_preserves_prior_samples(self):
        process = mock.Mock(pid=4321, returncode=None)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="e" * 32)
        sampler.process_start = "synthetic-start"
        sampler.sample_count = 301
        sampler.max_rss_kib = 512
        with mock.patch.object(smoke, "frontend_exited",
                               side_effect=[False, False, True]) as exited, \
                mock.patch.object(smoke.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], 0, "0 synthetic-start\n")):
            sampler._sample_once()
            receipt = sampler.stop()
        self.assertEqual(receipt["status"], "measured")
        self.assertEqual(exited.call_count, 3)
        self.assertEqual(receipt["sample_count"], 301)
        self.assertEqual(receipt["max_observed_rss_bytes"], 512 * 1024)
        self.assertIsNone(receipt["failure"])

    def test_zero_rss_for_live_owned_process_remains_unavailable(self):
        process = mock.Mock(pid=4321, returncode=None)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="f" * 32)
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                mock.patch.object(smoke.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], 0, "0 synthetic-start\n")):
            sampler._sample_once()
            receipt = sampler.stop()
        self.assertEqual(receipt["status"], "unavailable")
        self.assertEqual(receipt["failure"], "invalid_owned_process_readback")
        self.assertEqual(receipt["sample_count"], 0)

    def test_zero_rss_before_exit_notification_preserves_prior_samples(self):
        process = mock.Mock(pid=4321, returncode=None)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="e" * 32)
        sampler.process_start = "synthetic-start"
        sampler.sample_count = 1
        sampler.max_rss_kib = 512
        with mock.patch.object(smoke, "frontend_exited",
                               side_effect=[False, False, False, True]) as exited, \
                mock.patch.object(smoke.time, "sleep") as sleep, \
                mock.patch.object(smoke.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], 0, "0 synthetic-start\n")):
            sampler._sample_once()
            receipt = sampler.stop()
        self.assertEqual(receipt["status"], "measured")
        self.assertEqual(receipt["sample_count"], 1)
        self.assertEqual(receipt["max_observed_rss_bytes"], 512 * 1024)
        self.assertIsNone(receipt["failure"])
        self.assertEqual(exited.call_count, 4)
        sleep.assert_called_once()
        process.poll.assert_not_called()

    def test_zero_rss_at_exit_without_prior_samples_stays_unavailable(self):
        process = mock.Mock(pid=4321, returncode=None)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="e" * 32)
        with mock.patch.object(smoke, "frontend_exited",
                               side_effect=[False, False, True]), \
                mock.patch.object(smoke.time, "sleep") as sleep, \
                mock.patch.object(smoke.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], 0, "0 synthetic-start\n")):
            sampler._sample_once()
            receipt = sampler.stop()
        self.assertEqual(receipt["status"], "unavailable")
        self.assertEqual(receipt["sample_count"], 0)
        self.assertIsNone(receipt["max_observed_rss_bytes"])
        sleep.assert_not_called()

    def test_live_zero_rss_preserves_failure_after_prior_positive_samples(self):
        process = mock.Mock(pid=4321, returncode=None)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="f" * 32)
        sampler.process_start = "synthetic-start"
        sampler.sample_count = 1
        sampler.max_rss_kib = 512
        started = time.monotonic()
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                mock.patch.object(smoke.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], 0, "0 synthetic-start\n")):
            sampler._sample_once()
            receipt = sampler.stop()
        self.assertEqual(receipt["status"], "unavailable")
        self.assertEqual(receipt["failure"], "invalid_owned_process_readback")
        self.assertEqual(receipt["sample_count"], 1)
        self.assertEqual(receipt["max_observed_rss_bytes"], 512 * 1024)
        self.assertLess(time.monotonic() - started, 1.0)

    def test_zero_rss_exit_confirmation_must_be_within_grace(self):
        for observed_after, expected_status in ((0.049, "measured"),
                                                (0.051, "unavailable")):
            with self.subTest(observed_after=observed_after):
                process = mock.Mock(pid=4321, returncode=None)
                sampler = smoke.OwnedProcessRssSampler(process, invocation_id="e" * 32)
                sampler.process_start = "synthetic-start"
                sampler.sample_count = 1
                sampler.max_rss_kib = 512
                with mock.patch.object(smoke, "frontend_exited",
                                       side_effect=[False, False, True]), \
                        mock.patch.object(smoke.time, "monotonic",
                                          side_effect=[10.0, 10.0 + observed_after]), \
                        mock.patch.object(smoke.subprocess, "run", return_value=
                                          subprocess.CompletedProcess([], 0, "0 synthetic-start\n")):
                    sampler._sample_once()
                    receipt = sampler.stop()
                self.assertEqual(receipt["status"], expected_status)
                self.assertEqual(receipt["failure"], None if expected_status == "measured"
                                 else "invalid_owned_process_readback")
                self.assertEqual(receipt["sample_count"], 1)

    def test_zero_rss_with_changed_start_identity_fails_even_during_exit(self):
        process = mock.Mock(pid=4321, returncode=None)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="e" * 32)
        sampler.process_start = "original-start"
        sampler.sample_count = 1
        sampler.max_rss_kib = 512
        with mock.patch.object(smoke, "frontend_exited",
                               side_effect=[False, False, True]), \
                mock.patch.object(smoke.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], 0, "0 different-start\n")):
            sampler._sample_once()
            receipt = sampler.stop()
        self.assertEqual(receipt["status"], "unavailable")
        self.assertEqual(receipt["failure"], "owned_pid_identity_changed")
        self.assertEqual(receipt["sample_count"], 1)
        self.assertEqual(receipt["max_observed_rss_bytes"], 512 * 1024)

    def test_positive_rss_with_changed_start_identity_remains_unavailable(self):
        process = mock.Mock(pid=4321, returncode=None)
        sampler = smoke.OwnedProcessRssSampler(process, invocation_id="e" * 32)
        sampler.process_start = "original-start"
        sampler.sample_count = 1
        sampler.max_rss_kib = 512
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                mock.patch.object(smoke.subprocess, "run", return_value=
                                  subprocess.CompletedProcess([], 0, "1024 different-start\n")):
            sampler._sample_once()
            receipt = sampler.stop()
        self.assertEqual(receipt["status"], "unavailable")
        self.assertEqual(receipt["failure"], "owned_pid_identity_changed")
        self.assertEqual(receipt["sample_count"], 1)
        self.assertEqual(receipt["max_observed_rss_bytes"], 512 * 1024)

    def test_invalid_owned_pid_invocation_and_sampling_bounds_are_rejected(self):
        for pid, invocation, interval in ((True, "a" * 32, 0.25), (0, "a" * 32, 0.25),
                                          (4321, "fresh", 0.25), (4321, "a" * 32, 0),
                                          (4321, "a" * 32, 6)):
            with self.subTest(pid=pid, invocation=invocation, interval=interval), \
                    self.assertRaises(ValueError):
                smoke.OwnedProcessRssSampler(mock.Mock(pid=pid), invocation_id=invocation,
                                            interval_seconds=interval)


class FrontendLogBoundTests(unittest.TestCase):
    def setUp(self):
        # Observation and log tests own their fake frontend process. Keep its
        # Popen replacement away from sampler subprocesses; sampler behavior
        # has separate real-child and deterministic-readback coverage below.
        sampler = mock.Mock()
        sampler.stop.return_value = {"status": "unavailable", "failure": "synthetic_not_measured"}
        patcher = mock.patch.object(smoke, "OwnedProcessRssSampler", return_value=sampler)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_bounded_stderr_sink_preserves_exact_limit_and_rejects_one_more_byte(self):
        for size in (4096, 4097):
            with self.subTest(size=size), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / "stderr.log"
                with path.open("wb") as stream, smoke.BoundedFrontendLog(stream, limit=4096) as sink:
                    process = subprocess.Popen(
                        [sys.executable, "-c", "import os,sys; os.write(2,b'x'*int(sys.argv[1]))", str(size)],
                        stdout=subprocess.DEVNULL, stderr=sink.writer, start_new_session=True)
                    sink.close_writer()
                    try:
                        self.assertEqual(process.wait(timeout=5), 0)
                    finally:
                        smoke.kill_launched_group(process)
                        sink.finish()
                    self.assertFalse(sink.thread.is_alive(), "owned stderr pump must stop")
                    if size == 4096:
                        sink.check()
                    else:
                        with self.assertRaisesRegex(smoke.SmokeBlocked, "log.*budget"):
                            sink.check()
                self.assertEqual(path.stat().st_size, 4096)

    def test_sink_cleanup_is_bounded_when_another_writer_remains_open(self):
        with tempfile.TemporaryDirectory() as temporary:
            with (Path(temporary) / "stderr.log").open("wb") as stream:
                with smoke.BoundedFrontendLog(stream, limit=4096) as sink:
                    inherited_writer = os.dup(sink.writer)
                    try:
                        started = time.monotonic()
                        sink.finish()
                        self.assertLess(time.monotonic() - started, 2.0)
                        self.assertFalse(sink.thread.is_alive())
                        with self.assertRaisesRegex(smoke.SmokeBlocked, "pump failed"):
                            sink.check()
                    finally:
                        os.close(inherited_writer)

    def test_retention_bounds_both_files_and_never_classifies_truncated_load_as_pass(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            captures = work / "captures"
            captures.mkdir()
            log, process_log = work / "frontend.log", work / "process.log"
            log.write_bytes(smoke.MVS_FRONTEND_LOAD_MARKER.encode() + b"\n" + b"x" * 8192)
            process_log.write_bytes(b"y" * 8192)
            with process_log.open("ab") as stream, \
                 mock.patch.object(smoke, "MVS_FRONTEND_LOG_LIMIT", 4096), \
                 mock.patch.object(Path, "read_text", side_effect=AssertionError("unbounded read_text")):
                status, retained, digests = smoke.retain_frontend_logs(log, process_log, stream, captures)
            self.assertEqual(status, "fail")
            self.assertEqual(len(retained), 2)
            self.assertEqual(len(digests), 2)
            self.assertEqual([Path(path).stat().st_size for path in retained], [4096, 4096])

    def test_output_overflow_preserves_primary_failure_and_process_readbacks(self):
        real_popen = subprocess.Popen
        def launch(_command, **kwargs):
            process = real_popen([sys.executable, "-c", "import os; os.write(2,b'e'*1048576)"], **kwargs)
            process.wait(timeout=5)  # ensure overflow precedes the primary fault
            return process
        collector = mock.Mock(records=[])
        collector.drain.side_effect = smoke.SmokeBlocked("observations", "synthetic primary observation failure")
        readbacks = {"owned_process_exited": True, "foreground_is_owned": False}
        with tempfile.TemporaryDirectory() as temporary:
            args = mock.Mock(timeout=2, capture_dir=Path(temporary) / "captures", child_pid_file=None,
                             process_local_input=False)
            with mock.patch.object(smoke, "validate_inputs", return_value=(Path("app"), Path("core"), Path("content"),
                         {"content_kind": "selected-mvs", "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER})), \
                 mock.patch.object(smoke, "MVS_FRONTEND_LOG_LIMIT", 4096), \
                 mock.patch.object(smoke, "MVSObservationCollector", return_value=collector), \
                 mock.patch.object(smoke, "preflight_keyboard_posting"), \
                 mock.patch.object(smoke, "refuse_stacked_launch"), \
                 mock.patch.object(smoke, "launch_window", return_value=contextlib.nullcontext()), \
                 mock.patch.object(smoke, "record_child_pid"), \
                 mock.patch.object(smoke, "HeldMVSKeys"), \
                 mock.patch.object(smoke, "request_frontend_quit", return_value=False), \
                 mock.patch.object(smoke, "_active_scene_process_readbacks", return_value=readbacks), \
                 mock.patch.object(smoke.subprocess, "Popen", side_effect=launch):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "synthetic primary observation failure") as caught:
                    smoke.run_mvs_active_scene(args, {"events": [], "capture_frames": [1], "active_frames": 2},
                                               invocation_id="b" * 32)
            diagnostic = caught.exception.diagnostic
            self.assertEqual(diagnostic["failure_process_readbacks"], readbacks)
            self.assertEqual(diagnostic["failure_reason"], "synthetic primary observation failure")
            self.assertEqual(diagnostic["status"], "incomplete")
            self.assertIn("budget", diagnostic["secondary_output_failure"])
            self.assertLessEqual(len(diagnostic["secondary_output_failure"]), 256)

    def test_active_early_exit_noisy_both_channels_is_bounded_and_nonpassing(self):
        real_popen = subprocess.Popen
        children = []
        def launch(_command, **kwargs):
            # stdout exceeds a pipe capacity before stderr: a serial/unread pipe
            # implementation would hang; stderr then exceeds its own sink cap.
            script = "import os; os.write(1,b'o'*1048576); os.write(2,b'e'*1048576)"
            process = real_popen([sys.executable, "-c", script], **kwargs)
            children.append(process)
            return process
        with tempfile.TemporaryDirectory() as temporary:
            captures = Path(temporary) / "captures"
            args = mock.Mock(timeout=2, capture_dir=captures, child_pid_file=None,
                             process_local_input=False)
            with mock.patch.object(smoke, "validate_inputs", return_value=(Path("app"), Path("core"), Path("content"),
                         {"content_kind": "selected-mvs", "bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER})), \
                 mock.patch.object(smoke, "MVS_FRONTEND_LOG_LIMIT", 4096), \
                 mock.patch.object(smoke, "preflight_keyboard_posting"), \
                 mock.patch.object(smoke, "refuse_stacked_launch"), \
                 mock.patch.object(smoke, "launch_window", return_value=contextlib.nullcontext()), \
                 mock.patch.object(smoke, "record_child_pid"), \
                 mock.patch.object(smoke, "HeldMVSKeys"), \
                 mock.patch.object(smoke, "request_frontend_quit", return_value=False), \
                 mock.patch.object(smoke, "_active_scene_process_readbacks", return_value={}), \
                 mock.patch.object(smoke.subprocess, "Popen", side_effect=launch):
                with self.assertRaises(smoke.SmokeBlocked) as caught:
                    smoke.run_mvs_active_scene(args, {"events": [], "capture_frames": [1], "active_frames": 2},
                                               invocation_id="c" * 32)
            self.assertEqual(caught.exception.diagnostic["status"], "incomplete")
            self.assertIn("log output budget", json.dumps(caught.exception.diagnostic))
            self.assertEqual(len(children), 1)
            self.assertIsNotNone(children[0].returncode, "owned child must be reaped")
            self.assertLessEqual(sum(path.stat().st_size for path in captures.iterdir()), 2 * 4096)
            self.assertFalse(any(thread.name == "frontend-stderr-pump"
                                 for thread in threading.enumerate()), "owned pump must not leak")
            self.assertFalse((captures / "frontend-stdout-private.log").exists(),
                             "mirrored stdout is deliberately discarded")


class BoundedFrontendStdoutTests(unittest.TestCase):
    def test_unterminated_play_reply_is_available_while_frontend_stays_running(self):
        with tempfile.TemporaryDirectory() as temporary:
            reply_log = Path(temporary) / "stdout-replies.log"
            script = (
                "import os, time; os.write(1, b'PLAY_REPLAY_SLOT 0'); "
                "time.sleep(0.2); os.write(1, b'[INFO] following log\\n')"
            )
            with reply_log.open("xb", buffering=0) as output, \
                    smoke.BoundedFrontendStdout(
                        output, output_limit=4096, reply_limit=256) as sink:
                child = subprocess.Popen(
                    [sys.executable, "-c", script], stdout=sink.writer,
                    stderr=subprocess.DEVNULL)
                sink.close_writer()
                deadline = time.monotonic() + 1
                while reply_log.stat().st_size == 0 and time.monotonic() < deadline:
                    time.sleep(0.005)
                self.assertIsNone(child.poll(), "reply must be retained before child EOF")
                self.assertEqual(reply_log.read_bytes(), b"PLAY_REPLAY_SLOT 0\n")
                self.assertEqual(child.wait(timeout=5), 0)
                sink.finish()
                sink.check()

    def test_retains_only_pinned_stdin_replies_and_drains_mirrored_noise(self):
        with tempfile.TemporaryDirectory() as temporary:
            reply_log = Path(temporary) / "stdout-replies.log"
            script = (
                "import os; "
                "os.write(1, b'mirrored log noise\\nPLAY_REPLAY_SLOT '); "
                "os.write(1, b'0\\n[Command] Command \\\"0\\\" failed.\\n'); "
                "os.write(1, b'GET_STATUS PAUSED content,crc32=01234567\\n')"
            )
            with reply_log.open("xb", buffering=0) as output, \
                    smoke.BoundedFrontendStdout(
                        output, output_limit=4096, reply_limit=256) as sink:
                child = subprocess.Popen(
                    [sys.executable, "-c", script], stdout=sink.writer,
                    stderr=subprocess.DEVNULL)
                sink.close_writer()
                self.assertEqual(child.wait(timeout=5), 0)
                sink.finish()
                sink.check()
            self.assertEqual(
                reply_log.read_bytes(),
                b'PLAY_REPLAY_SLOT 0\n[Command] Command "0" failed.\n'
                b'GET_STATUS PAUSED content,crc32=01234567\n')
            self.assertFalse(any(thread.name == "frontend-stdout-pump"
                                 for thread in threading.enumerate()))

    def test_stdout_budget_overflow_is_retained_as_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            reply_log = Path(temporary) / "stdout-replies.log"
            with reply_log.open("xb", buffering=0) as output, \
                    smoke.BoundedFrontendStdout(
                        output, output_limit=8, reply_limit=64) as sink:
                child = subprocess.Popen(
                    [sys.executable, "-c", "import os; os.write(1,b'x'*128)"],
                    stdout=sink.writer, stderr=subprocess.DEVNULL)
                sink.close_writer()
                self.assertEqual(child.wait(timeout=5), 0)
                sink.finish()
                with self.assertRaises(smoke.SmokeBlocked):
                    sink.check()
            self.assertEqual(reply_log.read_bytes(), b"")
            self.assertFalse(any(thread.name == "frontend-stdout-pump"
                                 for thread in threading.enumerate()))


class VideoCheckpointTests(unittest.TestCase):
    def test_waits_for_emulated_checkpoint_not_load_or_wall_time(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_text(smoke.MVS_FRONTEND_LOAD_MARKER)
            def advance(_seconds):
                log.write_text(smoke.MVS_FRONTEND_LOAD_MARKER + "\n" +
                               smoke.MVS_VIDEO_CHECKPOINT_MARKER)
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                 mock.patch.object(smoke.time, "sleep", side_effect=advance) as sleep:
                smoke.wait_for_mvs_video_checkpoint(object(), log, 1)
            self.assertEqual(sleep.call_count, 1)

    def test_missing_checkpoint_times_out_and_failure_overrides_checkpoint(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "timed out"):
                    smoke.wait_for_mvs_video_checkpoint(object(), log, 0)
                log.write_text(smoke.MVS_VIDEO_CHECKPOINT_MARKER + "\n" +
                               smoke.MVS_FRONTEND_FAILURE_MARKERS[0])
                with self.assertRaisesRegex(smoke.SmokeBlocked, "runtime failed"):
                    smoke.wait_for_mvs_video_checkpoint(object(), log, 1)
            with mock.patch.object(smoke, "frontend_exited", return_value=True):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "exited"):
                    smoke.wait_for_mvs_video_checkpoint(object(), log, 1)

    def test_checkpoint_beyond_old_prefix_limit_and_split_read_boundary(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            # Split the marker across a 64-KiB boundary beyond the old 1-MiB
            # prefix. This also exceeds the bounded overlap's retained size.
            log.write_text("x" * (17 * 64 * 1024 - 7) +
                           smoke.MVS_VIDEO_CHECKPOINT_MARKER)
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                smoke.wait_for_mvs_video_checkpoint(object(), log, 1)

    def test_runtime_failure_split_across_read_boundary_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_text("x" * (64 * 1024 - 7) +
                           smoke.MVS_FRONTEND_FAILURE_MARKERS[0] + "\n" +
                           smoke.MVS_VIDEO_CHECKPOINT_MARKER)
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "runtime failed"):
                    smoke.wait_for_mvs_video_checkpoint(object(), log, 1)

    def test_checkpoint_before_later_chunk_failure_does_not_pass(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_text(smoke.MVS_VIDEO_CHECKPOINT_MARKER + "x" * (64 * 1024) +
                           smoke.MVS_FRONTEND_FAILURE_MARKERS[0])
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "runtime failed"):
                    smoke.wait_for_mvs_video_checkpoint(object(), log, 1)


class FixtureIdentityTests(unittest.TestCase):
    EXPECTED_FIXTURE_SHA256 = "59ed3645b156db15e20599ab71f40d416f870472078e8f6751d2174afe7a5cf0"
    EXPECTED_APP_SHA256 = smoke.EXPECTED_EXECUTABLE_SHA256

    def make_fixture(self, directory: Path) -> Path:
        compiler = shutil.which("cc")
        self.assertIsNotNone(compiler, "the project C compiler is required to generate its public fixture")
        writer = directory / "fixture_writer.c"
        writer.write_text(
            '#include "public_guest.c"\n'
            'int main(int argc, char **argv) { return argc == 2 && public_guest_write(argv[1]) ? 0 : 1; }\n',
            encoding="utf-8",
        )
        executable = directory / "fixture_writer"
        root = Path(__file__).resolve().parents[2]
        subprocess.run(
            [compiler, "-std=c17", "-I", str(root / "tests/fixture"), str(writer), "-o", str(executable)],
            cwd=root, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        fixture = directory / "public-playable.bin"
        subprocess.run([str(executable), str(fixture)], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return fixture

    def make_inputs(self, directory: Path, fixture: Path) -> tuple[object, Path]:
        bundle = directory / "RetroArch.app"
        executable = bundle / "Contents" / "MacOS" / "RetroArch"
        executable.parent.mkdir(parents=True)
        executable.write_bytes(b"mock pinned app bytes")
        (bundle / "Contents" / "Info.plist").write_bytes(plistlib.dumps({
            "CFBundleShortVersionString": smoke.EXPECTED_VERSION,
            "CFBundleExecutable": "RetroArch",
            "CFBundleIdentifier": "com.libretro.dist.RetroArch",
        }))
        core = directory / "glueyneo_libretro.dylib"
        core.write_bytes(b"core")
        args = type("Args", (), {"retroarch": bundle, "core": core, "content": fixture, "timeout": 20.0})()
        return args, executable

    def validate(self, args: object, executable: Path) -> dict[str, str]:
        actual_sha = smoke.sha256
        with (
            mock.patch.object(smoke.sys, "platform", "darwin"),
            mock.patch.object(smoke, "sha256", side_effect=lambda path: (
                self.EXPECTED_APP_SHA256 if Path(path).resolve() == executable.resolve() else actual_sha(Path(path))
            )),
        ):
            return smoke.validate_inputs(args)[3]

    def test_generated_public_fixture_is_accepted_as_the_pinned_identity(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            fixture = self.make_fixture(directory)
            args, executable = self.make_inputs(directory, fixture)

            identity = self.validate(args, executable)

        self.assertEqual(identity["fixture_sha256"], self.EXPECTED_FIXTURE_SHA256)

    def test_wrong_digest_fixture_is_rejected_before_frontend_launch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            fixture = self.make_fixture(directory)
            content = bytearray(fixture.read_bytes())
            self.assertEqual(len(content), 602)
            self.assertEqual(content[:8], b"GNFX\0\0\0\1")
            content[-1] ^= 1
            fixture.write_bytes(content)
            args, executable = self.make_inputs(directory, fixture)
            actual_sha = smoke.sha256
            with (
                mock.patch.object(smoke.sys, "platform", "darwin"),
                mock.patch.object(smoke, "sha256", side_effect=lambda path: (
                    self.EXPECTED_APP_SHA256 if Path(path).resolve() == executable.resolve() else actual_sha(Path(path))
                )),
                mock.patch.object(smoke.subprocess, "Popen", side_effect=OSError("launch attempted")) as popen,
            ):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.run_smoke(args)

        self.assertEqual(raised.exception.stage, "input")
        self.assertIn("digest", str(raised.exception))
        popen.assert_not_called()


class SelectedMVSContentTests(unittest.TestCase):
    REGION_LENGTHS = (0x80000, 0x500000, 0x20000, 0x20000, 0xA00000, 0x3000000)
    PROFILE_MSX = 0x4D53584D

    def make_bundle(self, directory: Path, *, malformed: bool = False,
                    version: int = 1, roles: tuple[int, ...] | None = None) -> Path:
        if roles is None:
            roles = ((1, 2, 3, 4, 5, 6) if version == 1 else
                     (1, 2, 3, 4, 5, 6, 7) if version == 2 else
                     (1, 2, 3, 4, 5, 6, 8))
        lengths_by_role = dict(zip(range(1, 7), self.REGION_LENGTHS)) | {
            7: 0x20000, 8: 0x20000,
        }
        bundle = bytearray(b"GNMV" + version.to_bytes(4, "big") +
                           self.PROFILE_MSX.to_bytes(4, "big") +
                           len(roles).to_bytes(4, "big"))
        for role in roles:
            length = lengths_by_role[role]
            if malformed and role == 1:
                length -= 1
            bundle.extend(role.to_bytes(4, "big"))
            bundle.extend(length.to_bytes(8, "big"))
            bundle.extend(bytes(length))
        path = directory / "selected.gnmv"
        path.write_bytes(bundle)
        return path

    def make_inputs(self, directory: Path, content: Path) -> tuple[object, Path]:
        app = directory / "RetroArch.app"
        executable = app / "Contents" / "MacOS" / "RetroArch"
        executable.parent.mkdir(parents=True)
        executable.write_bytes(b"mock pinned app bytes")
        (app / "Contents" / "Info.plist").write_bytes(plistlib.dumps({
            "CFBundleShortVersionString": smoke.EXPECTED_VERSION,
            "CFBundleExecutable": "RetroArch",
            "CFBundleIdentifier": smoke.EXPECTED_BUNDLE_IDENTIFIER,
        }))
        core = directory / "glueyneo_libretro.dylib"
        core.write_bytes(b"synthetic core")
        args = type("Args", (), {
            "retroarch": app, "core": core, "content": content, "timeout": 20.0,
        })()
        return args, executable

    def test_synthetic_selected_bundle_is_accepted_without_publishing_content_digest(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            content = self.make_bundle(directory, version=2)
            args, executable = self.make_inputs(directory, content)
            actual_sha = smoke.sha256
            with (
                mock.patch.object(smoke.sys, "platform", "darwin"),
                mock.patch.object(smoke, "sha256", side_effect=lambda path: (
                    smoke.EXPECTED_EXECUTABLE_SHA256 if Path(path).resolve() == executable.resolve()
                    else actual_sha(Path(path))
                )),
            ):
                identity = smoke.validate_inputs(args)[3]
            serialized = json.dumps(identity, sort_keys=True)
            content_digest = smoke.sha256(content)

        self.assertEqual(identity["content_kind"], "selected-mvs")
        self.assertNotIn("fixture_sha256", identity)
        self.assertNotIn("content_sha256", identity)
        self.assertNotIn(str(content), serialized)
        self.assertNotIn(content_digest, serialized)

    def test_frontend_rejects_missing_audio_bios_and_accepts_current_versions(self) -> None:
        for version, roles, expected in (
            (1, (1, 2, 3, 4, 5, 6), False),
            (2, (1, 2, 3, 4, 5, 6, 7), True),
            (3, (1, 2, 3, 4, 5, 6, 8), True),
            (3, (1, 2, 3, 4, 5, 6, 7, 8), True),
        ):
            with self.subTest(version=version, roles=roles), \
                    tempfile.TemporaryDirectory() as temporary:
                content = self.make_bundle(Path(temporary), version=version,
                                           roles=roles)
                self.assertIs(smoke.is_normalized_mvs_bundle(content.read_bytes()), expected)

    def test_wrong_zoom_version_role_sets_are_rejected(self) -> None:
        invalid = (
            (2, (1, 2, 3, 4, 5, 6, 8)),
            (3, (1, 2, 3, 4, 5, 6, 7)),
            (3, (1, 2, 3, 4, 5, 6, 7, 7)),
            (4, (1, 2, 3, 4, 5, 6)),
        )
        for version, roles in invalid:
            with self.subTest(version=version, roles=roles), \
                    tempfile.TemporaryDirectory() as temporary:
                content = self.make_bundle(Path(temporary), version=version,
                                           roles=roles)
                self.assertFalse(smoke.is_normalized_mvs_bundle(content.read_bytes()))

    def test_title_ocr_returns_only_finite_outcomes_and_fails_closed(self) -> None:
        executable = getattr(smoke, "TITLE_OCR_EXECUTABLE", None)
        self.assertEqual(executable, "/usr/bin/swift",
                         "title OCR must use the trusted system Swift executable")
        with tempfile.TemporaryDirectory() as temporary:
            capture = Path(temporary) / "capture.png"
            capture.write_bytes(b"bounded test capture")
            cases = (
                ("metal_slug_title\n", "pass"),
                ("known_wrong_title\n", "fail"),
                ("title_unrecognized\n", "unknown"),
                ("raw OCR text with private data", "unknown"),
            )
            nonblack = (smoke.WIDTH, smoke.HEIGHT, 3,
                        bytes([32, 24, 16]) * (smoke.WIDTH * smoke.HEIGHT))
            for output, expected in cases:
                with self.subTest(output=expected), \
                        mock.patch.object(smoke, "decode_png", return_value=nonblack), \
                        mock.patch.object(smoke.Path, "is_file", autospec=True,
                                          side_effect=lambda path: True), \
                        mock.patch.object(smoke.os, "access", return_value=True), \
                        mock.patch.object(smoke.shutil, "which",
                                          side_effect=AssertionError("PATH lookup is forbidden")), \
                        mock.patch.dict(smoke.os.environ, {
                            "PATH": "/untrusted/test/path",
                            "GLUEYNEO_TEST_SECRET": "must-not-be-inherited",
                        }), \
                        mock.patch.object(
                            smoke.subprocess, "run",
                            return_value=subprocess.CompletedProcess(
                                [executable], 0, output, "")) as run:
                    self.assertEqual(smoke.recognize_title_capture(capture), expected)
                    self.assertLessEqual(run.call_args.kwargs["timeout"], 10.0)
                    self.assertEqual(run.call_args.args[0][0],
                                     executable)
                    self.assertEqual(set(run.call_args.kwargs["env"]), {
                        "PATH", "HOME", "TMPDIR", "GLUEYNEO_TITLE_CAPTURE",
                    })
                    self.assertEqual(
                        run.call_args.kwargs["env"]["PATH"],
                        smoke.TITLE_OCR_ENVIRONMENT["PATH"],
                    )
                    self.assertEqual(
                        run.call_args.kwargs["env"]["GLUEYNEO_TITLE_CAPTURE"],
                        str(capture),
                    )
            with mock.patch.object(smoke.Path, "is_file", autospec=True,
                                   side_effect=lambda path: True), \
                    mock.patch.object(smoke.os, "access", return_value=True), \
                    mock.patch.object(smoke.shutil, "which",
                                      side_effect=AssertionError("PATH lookup is forbidden")), \
                    mock.patch.object(
                        smoke.subprocess, "run",
                        side_effect=subprocess.TimeoutExpired(
                            [executable], 10)):
                self.assertEqual(smoke.recognize_title_capture(capture), "unknown")
            with mock.patch.object(smoke.Path, "is_file", autospec=True,
                                   side_effect=lambda path: True), \
                    mock.patch.object(smoke.os, "access", return_value=True), \
                    mock.patch.object(smoke.shutil, "which",
                                      side_effect=AssertionError("PATH lookup is forbidden")), \
                    mock.patch.object(smoke.subprocess, "run", side_effect=OSError("unavailable")):
                self.assertEqual(smoke.recognize_title_capture(capture), "unknown")
            capture.unlink()
            self.assertEqual(smoke.recognize_title_capture(capture), "unknown")

    def test_black_title_capture_fails_without_calling_ocr(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            capture = Path(temporary) / "black.png"
            capture.write_bytes(b"bounded test capture")
            black = (smoke.WIDTH, smoke.HEIGHT, 3,
                     bytes(smoke.WIDTH * smoke.HEIGHT * 3))
            with mock.patch.object(smoke, "decode_png", return_value=black), \
                    mock.patch.object(smoke.subprocess, "run") as run:
                self.assertEqual(smoke.recognize_title_capture(capture), "fail")
                run.assert_not_called()

    def test_title_retry_uses_later_recognized_capture_and_fails_closed(self) -> None:
        self.assertEqual(smoke.title_recognition_outcome(["fail", "pass"]), "pass")
        self.assertEqual(smoke.title_recognition_outcome(["fail", "fail", "fail"]), "fail")
        self.assertEqual(smoke.title_recognition_outcome(["fail", "unknown"]), "unknown")
        self.assertEqual(smoke.title_recognition_outcome([]), "unknown")
        self.assertEqual(smoke.title_recognition_outcome(["pass", "private text"]), "unknown")

    def test_mvs_frontend_log_keeps_runtime_fault_active_after_title(self) -> None:
        loaded = "[INFO] glueyneo: MVS bundle loaded\n"
        classify = smoke.mvs_frontend_log_outcome
        self.assertEqual(classify(loaded), "pass")
        self.assertEqual(classify(loaded +
                         "[ERROR] glueyneo: MVS guest run fault\n"), "fail")
        self.assertEqual(classify("[WARN] stock GLSL\n"), "unknown")
        self.assertEqual(classify(None), "unknown")
        # A title in the first frame cannot mask a fault logged during later captures.
        self.assertEqual(smoke.title_recognition_outcome(["pass", "fail", "fail"]), "pass")
        self.assertEqual(smoke.frontend_acceptance_outcome(
            exited_cleanly=True, capture_geometry_ok=True,
            log_outcome=classify(loaded +
                                 "[ERROR] glueyneo: MVS guest run fault\n")),
            "fail")
        self.assertEqual(smoke.frontend_acceptance_outcome(
            exited_cleanly=True, capture_geometry_ok=True, log_outcome="pass"),
            "pass")
        self.assertEqual(smoke.frontend_acceptance_outcome(
            exited_cleanly=True, capture_geometry_ok=True, log_outcome="unknown"),
            "unknown")

    def test_frontend_logs_are_retained_and_runtime_fault_is_classified(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            frontend_log = directory / "retroarch.log"
            process_log = directory / "process.log"
            capture_dir = directory / "captures"
            capture_dir.mkdir()
            frontend_log.write_text(
                "glueyneo: MVS bundle loaded\n"
                "glueyneo: MVS guest run fault\n", encoding="utf-8")
            with process_log.open("wb") as stream:
                status, retained, _hashes = smoke.retain_frontend_logs(
                    frontend_log, process_log, stream, capture_dir)
            self.assertEqual(status, "fail")
            self.assertEqual(len(retained), 2)
            self.assertEqual(len(list(capture_dir.iterdir())), 2)

    def test_selected_acceptance_retains_logs_and_hashes_after_frontend_failure(self) -> None:
        class CrashedProcess:
            pid = 4321
            returncode: int | None = None

            def poll(self) -> int | None:
                return self.returncode

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            capture_dir = directory / "captures"
            content = self.make_bundle(directory, version=3)
            args, _executable = self.make_inputs(directory, content)
            args.acceptance = True
            args.capture_dir = capture_dir
            process = CrashedProcess()

            def screenshot(_process: CrashedProcess, screenshots: Path,
                           _prior: dict[Path, int], _timeout: float) -> Path:
                capture = screenshots / "selected-capture.png"
                capture.write_bytes(b"bounded screenshot")
                process.returncode = -11
                return capture

            def launch(command: list[str], **kwargs: object) -> CrashedProcess:
                config = Path(command[command.index("--config") + 1])
                (config.parent / "retroarch.log").write_text(
                    "glueyneo: MVS bundle loaded\n" +
                    smoke.MVS_VIDEO_CHECKPOINT_MARKER + "\n", encoding="utf-8")
                stream = kwargs.get("stdout")
                if stream is not None:
                    stream.write(b"bounded process output\n")
                return process

            with (
                mock.patch.object(smoke, "validate_inputs", return_value=(
                    args.retroarch / "Contents" / "MacOS" / "RetroArch",
                    args.core, content,
                    {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER,
                     "content_kind": "selected-mvs"},
                )),
                mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
                mock.patch.object(smoke, "wait_for_recent_crash_reason",
                                  return_value="Exception: EXC_BAD_ACCESS SIGSEGV"),
                mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
                mock.patch.object(smoke, "record_child_pid"),
                mock.patch.object(smoke, "request_frontend_quit", return_value=False),
                mock.patch.object(smoke, "kill_launched_group"),
                mock.patch.object(smoke, "focus_frontend"),
                mock.patch.object(smoke, "request_screenshot", side_effect=screenshot),
                mock.patch.object(smoke, "decode_png", return_value=(
                    smoke.WIDTH, smoke.HEIGHT, 3,
                    bytes([32, 24, 16]) * (smoke.WIDTH * smoke.HEIGHT))),
                mock.patch.object(smoke, "recognize_title_capture", return_value="unknown"),
                mock.patch.object(smoke.subprocess, "Popen", side_effect=launch),
                mock.patch.object(smoke.time, "sleep"),
            ):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.run_smoke(args)

            diagnostic = raised.exception.diagnostic
            self.assertEqual(raised.exception.stage, "unload")
            self.assertEqual(diagnostic["return_code"], -11)
            self.assertEqual(diagnostic["frontend_log_status"], "pass")
            self.assertEqual(len(diagnostic["frontend_log_paths"]), 2)
            self.assertEqual(len(diagnostic["frontend_log_sha256"]), 2)
            self.assertEqual(len(list(capture_dir.glob("*-private.log"))), 2)

    def test_selected_acceptance_uses_bounded_hotkey_capture_and_clean_exit(self) -> None:
        class RunningProcess:
            pid = 4321
            returncode: int | None = None

            def poll(self) -> int | None:
                return self.returncode

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            capture_dir = directory / "captures"
            content = self.make_bundle(directory, version=3)
            args, _executable = self.make_inputs(directory, content)
            args.acceptance = True
            args.capture_dir = capture_dir
            process = RunningProcess()
            command: list[str] = []

            def launch(arguments: list[str], **kwargs: object) -> RunningProcess:
                command.extend(arguments)
                config = Path(arguments[arguments.index("--config") + 1])
                (config.parent / "retroarch.log").write_text(
                    "glueyneo: MVS bundle loaded\n" +
                    smoke.MVS_VIDEO_CHECKPOINT_MARKER + "\n", encoding="utf-8")
                return process

            def screenshot(_process: RunningProcess, screenshots: Path,
                           _prior: dict[Path, int], _timeout: float) -> Path:
                capture = screenshots / "selected-capture.png"
                capture.write_bytes(b"bounded screenshot")
                return capture

            def quit_frontend(*_args: object) -> bool:
                process.returncode = 0
                return True

            with (
                mock.patch.object(smoke, "validate_inputs", return_value=(
                    args.retroarch / "Contents" / "MacOS" / "RetroArch",
                    args.core, content,
                    {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER,
                     "content_kind": "selected-mvs"},
                )),
                mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
                mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
                mock.patch.object(smoke, "record_child_pid"),
                mock.patch.object(smoke, "focus_frontend") as focus,
                mock.patch.object(smoke, "wait_for_mvs_video_checkpoint",
                                  wraps=smoke.wait_for_mvs_video_checkpoint) as checkpoint,
                mock.patch.object(smoke, "request_screenshot", side_effect=screenshot) as request,
                mock.patch.object(smoke, "decode_png", return_value=(
                    smoke.WIDTH, smoke.HEIGHT, 3,
                    bytes([32, 24, 16]) * (smoke.WIDTH * smoke.HEIGHT))),
                mock.patch.object(smoke, "recognize_title_capture", return_value="unknown"),
                mock.patch.object(smoke, "request_frontend_quit", side_effect=quit_frontend),
                mock.patch.object(smoke, "kill_launched_group"),
                mock.patch.object(smoke, "launch_window", return_value=contextlib.nullcontext()),
                mock.patch.object(smoke, "inject_key",
                                  side_effect=AssertionError("selected-game input is not part of acceptance")),
                mock.patch.object(smoke.subprocess, "Popen", side_effect=launch),
                mock.patch.object(smoke.time, "sleep"),
            ):
                result = smoke.run_smoke(args)

        self.assertEqual(request.call_count, 1)
        self.assertEqual(focus.call_count, 1)
        self.assertEqual(checkpoint.call_count, 1)
        self.assertFalse(any(arg.startswith("--max-frames") for arg in command))
        self.assertEqual(result["acceptance"], {
            "actual_frontend": "pass", "recognizable_title": "unknown"})
        self.assertEqual(result["frontend_frame_boundary"], "at-least-720-successful-video-frames")
        observations = result["observations"]
        self.assertTrue(any("software screenshot hotkey" in entry for entry in observations))
        self.assertTrue(any("application quit path after capture" in entry
                            for entry in observations))
        self.assertFalse(any("600-frame boundary" in entry for entry in observations))
        private = result["private_evidence"]
        self.assertEqual(private["frontend_log_status"], "pass")
        self.assertEqual(private["capture_geometry"], [[smoke.WIDTH, smoke.HEIGHT]])
        self.assertEqual(private["frontend_frame_boundary"], "at-least-720-successful-video-frames")

    def test_malformed_selected_bundle_is_rejected_before_frontend_launch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            content = self.make_bundle(directory, malformed=True)
            args, executable = self.make_inputs(directory, content)
            actual_sha = smoke.sha256
            with (
                mock.patch.object(smoke.sys, "platform", "darwin"),
                mock.patch.object(smoke, "sha256", side_effect=lambda path: (
                    smoke.EXPECTED_EXECUTABLE_SHA256 if Path(path).resolve() == executable.resolve()
                    else actual_sha(Path(path))
                )),
                mock.patch.object(smoke.subprocess, "Popen", side_effect=OSError("launch attempted")) as popen,
            ):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.run_smoke(args)

        self.assertEqual(raised.exception.stage, "input")
        popen.assert_not_called()

    def test_missing_selected_bundle_is_rejected_before_frontend_launch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            content = directory / "missing.gnmv"
            args, executable = self.make_inputs(directory, content)
            actual_sha = smoke.sha256
            with (
                mock.patch.object(smoke.sys, "platform", "darwin"),
                mock.patch.object(smoke, "sha256", side_effect=lambda path: (
                    smoke.EXPECTED_EXECUTABLE_SHA256 if Path(path).resolve() == executable.resolve()
                    else actual_sha(Path(path))
                )),
                mock.patch.object(smoke.subprocess, "Popen", side_effect=OSError("launch attempted")) as popen,
            ):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.run_smoke(args)

        self.assertEqual(raised.exception.stage, "input")
        popen.assert_not_called()

    def test_oversized_selected_bundle_is_rejected_before_frontend_launch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            content = directory / "oversized.gnmv"
            with content.open("wb") as stream:
                stream.write(b"GNMV")
                stream.truncate(smoke.GNMV_MAX_BYTES + 1)
            args, executable = self.make_inputs(directory, content)
            actual_sha = smoke.sha256
            with (
                mock.patch.object(smoke.sys, "platform", "darwin"),
                mock.patch.object(smoke, "sha256", side_effect=lambda path: (
                    smoke.EXPECTED_EXECUTABLE_SHA256 if Path(path).resolve() == executable.resolve()
                    else actual_sha(Path(path))
                )),
                mock.patch.object(smoke.subprocess, "Popen", side_effect=OSError("launch attempted")) as popen,
            ):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.run_smoke(args)

        self.assertEqual(raised.exception.stage, "input")
        self.assertIn("bounded input size", str(raised.exception))
        popen.assert_not_called()


class BundleIdentifierTests(unittest.TestCase):
    VALID_BUNDLE_ID = "com.libretro.dist.RetroArch"
    INVALID_BUNDLE_IDS = (
        "", "com.libretro.dist.RetroArch\"; do shell script \"open /tmp/private\"; --",
        "com.libretro.dist.RetroArch\nquit", "com.libretro.dist.RetroArch'",
        "com.libretro.dist.RetroArch\x01",
    )

    class RunningProcess:
        returncode: int | None = None

        def __init__(self) -> None:
            self.terminated = False
            self.killed = False

        def poll(self) -> int | None:
            return self.returncode

        def wait(self, timeout: float | None = None) -> int:
            self.returncode = 0
            return 0

        def terminate(self) -> None:
            self.terminated = True

        def kill(self) -> None:
            self.killed = True

    def test_plist_identifier_must_match_pinned_app_before_input_validation(self) -> None:
        for bundle_id in self.INVALID_BUNDLE_IDS:
            with self.subTest(bundle_id="malformed"):
                with tempfile.TemporaryDirectory() as temporary:
                    directory = Path(temporary)
                    bundle = directory / "RetroArch.app"
                    contents = bundle / "Contents"
                    contents.mkdir(parents=True)
                    executable = contents / "MacOS" / "RetroArch"
                    executable.parent.mkdir()
                    executable.write_bytes(b"mock executable bytes")
                    (contents / "Info.plist").write_bytes(plistlib.dumps({
                        "CFBundleShortVersionString": smoke.EXPECTED_VERSION,
                        "CFBundleExecutable": "RetroArch",
                        "CFBundleIdentifier": bundle_id,
                    }, fmt=plistlib.FMT_BINARY))
                    args = type("Args", (), {
                        "retroarch": bundle, "core": directory / "core", "content": directory / "fixture",
                    })()
                    with (
                        mock.patch.object(smoke.sys, "platform", "darwin"),
                        mock.patch.object(smoke.subprocess, "run") as run,
                    ):
                        with self.assertRaises(smoke.SmokeBlocked) as raised:
                            smoke.validate_inputs(args)

                self.assertEqual(raised.exception.stage, "identity")
                self.assertIn("bundle identifier", str(raised.exception))
                if bundle_id:
                    self.assertNotIn(bundle_id, str(raised.exception))
                run.assert_not_called()

    def test_quit_helper_uses_one_bounded_fixed_command_for_pinned_identifier(self) -> None:
        process = self.RunningProcess()
        process.pid = 4321
        with (
            mock.patch.object(smoke, "running_retroarch_pids", return_value={4321}),
            mock.patch.object(smoke.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run,
        ):
            smoke.request_frontend_quit(self.VALID_BUNDLE_ID, process, 20.0)

        run.assert_called_once()
        args, kwargs = run.call_args
        self.assertEqual(args[0][0:2], ["/usr/bin/osascript", "-e"])
        self.assertEqual(args[0][2], 'tell application id "com.libretro.dist.RetroArch" to quit')
        self.assertTrue(kwargs["check"])
        self.assertLessEqual(kwargs["timeout"], 8.0)
        self.assertFalse(process.terminated)

    def test_invalid_identifier_skips_quit_subprocess_and_terminates_owned_process(self) -> None:
        for bundle_id in self.INVALID_BUNDLE_IDS:
            with self.subTest(bundle_id="malformed"):
                process = self.RunningProcess()
                with mock.patch.object(smoke.subprocess, "run") as run:
                    smoke.request_frontend_quit(bundle_id, process, 20.0)

                run.assert_not_called()
                self.assertTrue(process.terminated)

    def test_cleanup_after_smoke_failure_cannot_launch_quit_for_bad_identifier(self) -> None:
        process = self.RunningProcess()
        identity = {"bundle_id": self.INVALID_BUNDLE_IDS[1]}
        args = mock.Mock(timeout=1.0)
        with (
            mock.patch.object(smoke, "validate_inputs", return_value=(Path("/app"), Path("/core"), Path("/fixture"), identity)),
            mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
            mock.patch.object(smoke, "request_screenshot", side_effect=smoke.SmokeBlocked("video", "expected test failure")),
            mock.patch.object(smoke, "collect_frontend_output", return_value=""),
            mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
            mock.patch.object(smoke.subprocess, "Popen", return_value=process),
            mock.patch.object(smoke.subprocess, "run") as run,
            mock.patch.object(smoke.time, "sleep"),
        ):
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.run_smoke(args)

        run.assert_not_called()
        self.assertTrue(process.terminated)


class IdentityCheckTest(unittest.TestCase):
    """IN-02: the pinned equality alone refuses every other bundle id; the bounds test is subsumed."""

    def refuse(self, bundle_id: str) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            contents = directory / "RetroArch.app" / "Contents"
            (contents / "MacOS").mkdir(parents=True)
            (contents / "Info.plist").write_bytes(plistlib.dumps({
                "CFBundleShortVersionString": smoke.EXPECTED_VERSION,
                "CFBundleExecutable": "RetroArch",
                "CFBundleIdentifier": bundle_id,
            }, fmt=plistlib.FMT_BINARY))
            args = type("Args", (), {"retroarch": directory / "RetroArch.app",
                                     "core": directory / "core", "content": directory / "fixture"})()
            with mock.patch.object(smoke.sys, "platform", "darwin"), \
                    mock.patch.object(smoke.subprocess, "run") as run:
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.validate_inputs(args)
            run.assert_not_called()
            self.assertEqual(raised.exception.stage, "identity")

    def test_non_pinned_and_spaced_bundle_ids_are_refused(self) -> None:
        for bundle_id in ("com.example.Other", "com.libretro.dist.Retro Arch"):
            with self.subTest(bundle_id=bundle_id):
                self.refuse(bundle_id)

    def test_validate_inputs_has_no_redundant_pattern_check(self) -> None:
        import inspect
        source = inspect.getsource(smoke.validate_inputs)
        self.assertNotIn("re.fullmatch", source)
        self.assertNotIn("cursor > len(content)", source)

    def test_truncated_bundles_are_still_rejected(self) -> None:
        header = b"GNMV" + (1).to_bytes(4, "big") + smoke.GNMV_PROFILE_MSX.to_bytes(4, "big") \
            + len(smoke.GNMV_REGION_LENGTHS).to_bytes(4, "big")
        for label, content in (("header only", header), ("partial region header", header + b"\x00" * 5)):
            with self.subTest(label=label):
                self.assertFalse(smoke.is_normalized_mvs_bundle(content))


class SingleInstanceTest(unittest.TestCase):
    """E6/CR-07: never stack a second RetroArch and never quit an instance we did not start."""

    class Running:
        returncode: int | None = None

        def __init__(self, pid: int = 4321) -> None:
            self.pid = pid
            self.terminated = False
            self.killed = False

        def poll(self) -> int | None:
            return self.returncode

        def wait(self, timeout: float | None = None) -> int:
            self.returncode = 0
            return 0

        def terminate(self) -> None:
            self.terminated = True

        def kill(self) -> None:
            self.killed = True

    def stub_inputs(self) -> mock._patch:
        identity = {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER}
        return mock.patch.object(
            smoke, "validate_inputs",
            return_value=(Path("/app"), Path("/core"), Path("/fixture"), identity))

    def test_run_smoke_refuses_when_an_instance_exists(self) -> None:
        args = mock.Mock(timeout=1.0, child_pid_file=None)
        with (
            self.stub_inputs(),
            mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
            mock.patch.object(smoke, "running_retroarch_pids", return_value={4242}),
            mock.patch.object(smoke.subprocess, "Popen") as popen,
        ):
            with self.assertRaises(smoke.SmokeBlocked) as raised:
                smoke.run_smoke(args)
        self.assertEqual(raised.exception.stage, "pre-launch")
        popen.assert_not_called()

    def test_run_launch_probe_refuses_when_an_instance_exists(self) -> None:
        with (
            mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
            mock.patch.object(smoke, "running_retroarch_pids", return_value={4242}),
            mock.patch.object(smoke.subprocess, "Popen") as popen,
        ):
            with self.assertRaises(smoke.SmokeBlocked) as raised:
                smoke.run_launch_probe(Path("/RetroArch"), Path("/core"), Path("/fixture"),
                                       smoke.EXPECTED_BUNDLE_IDENTIFIER,
                                       probe="no_content", timeout=1)
        self.assertEqual(raised.exception.stage, "pre-launch")
        popen.assert_not_called()

    def test_main_prints_one_blocked_json_line_and_returns_one(self) -> None:
        argv = ["retroarch_smoke.py", "--retroarch", "/app", "--core", "/core", "--content", "/fixture"]
        with (
            mock.patch.object(sys, "argv", argv),
            self.stub_inputs(),
            mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
            mock.patch.object(smoke, "running_retroarch_pids", return_value={4242}),
            mock.patch.object(smoke.subprocess, "Popen") as popen,
            contextlib.redirect_stdout(io.StringIO()) as stdout,
        ):
            exit_code = smoke.main()
        lines = stdout.getvalue().strip().splitlines()
        self.assertEqual(len(lines), 1)
        result = json.loads(lines[0])
        self.assertEqual(exit_code, 1)
        self.assertEqual(result["status"], "blocked_or_unknown")
        self.assertEqual(result["stage"], "pre-launch")
        popen.assert_not_called()

    def test_lister_fails_closed(self) -> None:
        with (
            mock.patch.object(smoke.platform, "system", return_value="Darwin"),
            mock.patch.object(smoke.ctypes, "CDLL",
                              side_effect=OSError("libproc unavailable")),
            self.assertRaises(smoke.SmokeBlocked) as raised,
        ):
            smoke.running_retroarch_pids()
        self.assertEqual(raised.exception.stage, "pre-launch")

        services = mock.Mock()
        services.proc_listpids = mock.Mock(return_value=-1)
        services.proc_pidpath = mock.Mock()
        with (
            mock.patch.object(smoke.platform, "system", return_value="Darwin"),
            mock.patch.object(smoke.ctypes, "CDLL", return_value=services),
            mock.patch.object(smoke.ctypes, "get_errno", return_value=1),
            self.assertRaises(smoke.SmokeBlocked) as raised,
        ):
            smoke.running_retroarch_pids()
        self.assertEqual(raised.exception.stage, "pre-launch")

        services.proc_listpids = mock.Mock(return_value=1)
        with (
            mock.patch.object(smoke.platform, "system", return_value="Darwin"),
            mock.patch.object(smoke.ctypes, "CDLL", return_value=services),
            self.assertRaises(smoke.SmokeBlocked) as raised,
        ):
            smoke.running_retroarch_pids()
        self.assertEqual(raised.exception.stage, "pre-launch")

    def test_lister_maps_native_process_paths_and_exit_races(self) -> None:
        services = mock.Mock()

        def list_processes(_kind, _info, buffer, _capacity):
            values = (4242, 4243, 4244)
            pids = smoke.ctypes.cast(buffer, smoke.ctypes.POINTER(smoke.ctypes.c_int))
            for index, pid in enumerate(values):
                pids[index] = pid
            return len(values) * smoke.ctypes.sizeof(smoke.ctypes.c_int)

        def process_path(pid, buffer, _capacity):
            paths = {
                4242: b"/Applications/RetroArch.app/Contents/MacOS/RetroArch",
                4243: b"/Applications/Other.app/Contents/MacOS/Other",
            }
            if pid == 4244:
                smoke.ctypes.set_errno(3)  # ESRCH: exited after the PID snapshot.
                return 0
            value = paths[pid] + b"\0"
            smoke.ctypes.memmove(buffer, value, len(value))
            return len(value) - 1

        services.proc_listpids = mock.Mock(side_effect=list_processes)
        services.proc_pidpath = mock.Mock(side_effect=process_path)
        with (
            mock.patch.object(smoke.platform, "system", return_value="Darwin"),
            mock.patch.object(smoke.ctypes, "CDLL", return_value=services),
        ):
            self.assertEqual(smoke.running_retroarch_pids(), {4242})
        self.assertEqual(services.proc_listpids.call_args.args[:2], (1, 0))
        self.assertEqual(services.proc_pidpath.call_count, 3)

    def test_lister_fails_closed_when_a_process_path_is_unavailable(self) -> None:
        services = mock.Mock()

        def list_processes(_kind, _info, buffer, _capacity):
            smoke.ctypes.cast(buffer, smoke.ctypes.POINTER(smoke.ctypes.c_int))[0] = 4242
            return smoke.ctypes.sizeof(smoke.ctypes.c_int)

        services.proc_listpids = mock.Mock(side_effect=list_processes)
        services.proc_pidpath = mock.Mock(return_value=0)
        with (
            mock.patch.object(smoke.platform, "system", return_value="Darwin"),
            mock.patch.object(smoke.ctypes, "CDLL", return_value=services),
            mock.patch.object(smoke.ctypes, "get_errno", return_value=1),
            self.assertRaises(smoke.SmokeBlocked) as raised,
        ):
            smoke.running_retroarch_pids()
        self.assertEqual(raised.exception.stage, "pre-launch")

    def test_quit_uses_osascript_only_when_started_pid_is_the_sole_instance(self) -> None:
        process = self.Running(pid=4321)
        with (
            mock.patch.object(smoke, "running_retroarch_pids", return_value={4321}),
            mock.patch.object(smoke.subprocess, "run",
                              return_value=subprocess.CompletedProcess([], 0)) as run,
        ):
            smoke.request_frontend_quit(smoke.EXPECTED_BUNDLE_IDENTIFIER, process, 20.0)
        run.assert_called_once()
        self.assertFalse(process.terminated)

    def test_quit_terminates_by_pid_when_a_foreign_instance_exists(self) -> None:
        process = self.Running(pid=4321)
        with (
            mock.patch.object(smoke, "running_retroarch_pids", return_value={4321, 999}),
            mock.patch.object(smoke.subprocess, "run") as run,
        ):
            smoke.request_frontend_quit(smoke.EXPECTED_BUNDLE_IDENTIFIER, process, 20.0)
        run.assert_not_called()
        self.assertTrue(process.terminated)

    def test_quit_terminates_by_pid_when_the_lister_fails(self) -> None:
        process = self.Running(pid=4321)
        with (
            mock.patch.object(smoke, "running_retroarch_pids",
                              side_effect=smoke.SmokeBlocked("pre-launch", "cannot enumerate")),
            mock.patch.object(smoke.subprocess, "run") as run,
        ):
            smoke.request_frontend_quit(smoke.EXPECTED_BUNDLE_IDENTIFIER, process, 20.0)
        run.assert_not_called()
        self.assertTrue(process.terminated)


class OwnedPIDActivationTests(unittest.TestCase):
    """Visible activation must stay bound to one live, exact frontend PID."""

    class Running:
        def __init__(self, pid: object = 4321) -> None:
            self.pid = pid
            self.alive = True

        def poll(self):
            return None if self.alive else 1

    def test_invalid_or_dead_owned_pid_refuses_before_enumerating(self) -> None:
        for pid in (None, True, 0, -1, "4321"):
            with self.subTest(pid=pid):
                process = self.Running(pid)
                with (mock.patch.object(smoke, "running_retroarch_pids") as pids,
                      mock.patch.object(smoke, "_activate_owned_pid_with_appkit") as activate):
                    self.assertFalse(smoke.activate_owned_frontend_pid(process))
                pids.assert_not_called()
                activate.assert_not_called()

        process = self.Running()
        process.alive = False
        with (mock.patch.object(smoke, "running_retroarch_pids") as pids,
              mock.patch.object(smoke, "_activate_owned_pid_with_appkit") as activate):
            self.assertFalse(smoke.activate_owned_frontend_pid(process))
        pids.assert_not_called()
        activate.assert_not_called()

    def test_activation_requires_the_owned_pid_to_be_the_sole_preexisting_frontend(self) -> None:
        for pids_before in (set(), {9999}, {4321, 9999}):
            with self.subTest(pids_before=pids_before), \
                    mock.patch.object(smoke, "running_retroarch_pids", return_value=pids_before), \
                    mock.patch.object(smoke, "_activate_owned_pid_with_appkit") as activate:
                self.assertFalse(smoke.activate_owned_frontend_pid(self.Running()))
            activate.assert_not_called()

    def test_unavailable_pre_activation_process_readback_fails_closed(self) -> None:
        with (mock.patch.object(smoke, "running_retroarch_pids",
                                side_effect=smoke.SmokeBlocked("pre-launch", "unavailable")),
              mock.patch.object(smoke, "_activate_owned_pid_with_appkit") as activate):
            self.assertFalse(smoke.activate_owned_frontend_pid(self.Running()))
        activate.assert_not_called()

    def test_activation_requires_the_same_sole_frontend_afterward(self) -> None:
        for pids_after in (set(), {9999}, {4321, 9999}):
            with self.subTest(pids_after=pids_after), \
                    mock.patch.object(smoke, "running_retroarch_pids",
                                      side_effect=({4321}, pids_after)), \
                    mock.patch.object(smoke, "_activate_owned_pid_with_appkit",
                                      return_value=True) as activate:
                self.assertFalse(smoke.activate_owned_frontend_pid(self.Running()))
            activate.assert_called_once_with(4321)

    def test_activation_requires_owned_process_to_remain_alive(self) -> None:
        process = self.Running()

        def activate(_pid):
            process.alive = False
            return True

        with (mock.patch.object(smoke, "running_retroarch_pids",
                                side_effect=({4321}, {4321})),
              mock.patch.object(smoke, "_activate_owned_pid_with_appkit",
                                side_effect=activate)):
            self.assertFalse(smoke.activate_owned_frontend_pid(process))

    def test_activation_timeout_or_dispatch_exception_fails_closed(self) -> None:
        for failure in (subprocess.TimeoutExpired(["/usr/bin/swift"], 8),
                        OSError("Swift unavailable")):
            with self.subTest(failure=type(failure).__name__), \
                    mock.patch.object(smoke, "running_retroarch_pids", return_value={4321}), \
                    mock.patch.object(smoke, "_activate_owned_pid_with_appkit",
                                      side_effect=failure):
                self.assertFalse(smoke.activate_owned_frontend_pid(self.Running()))

    def test_post_activation_process_snapshot_runs_after_false_or_raised_dispatch(self) -> None:
        for failure in (False, OSError("AppKit dispatch failed")):
            with self.subTest(failure=failure), \
                    mock.patch.object(smoke, "running_retroarch_pids",
                                      side_effect=({4321}, {4321})) as pids, \
                    mock.patch.object(smoke, "_activate_owned_pid_with_appkit",
                                      return_value=False,
                                      side_effect=failure if isinstance(failure, Exception) else None):
                self.assertFalse(smoke.activate_owned_frontend_pid(self.Running()))
            self.assertEqual(pids.call_count, 2)

    def test_post_activation_snapshot_detects_extra_pid_even_when_dispatch_fails(self) -> None:
        with (mock.patch.object(smoke, "running_retroarch_pids",
                                side_effect=({4321}, {4321, 9999})) as pids,
              mock.patch.object(smoke, "_activate_owned_pid_with_appkit",
                                return_value=False)):
            self.assertFalse(smoke.activate_owned_frontend_pid(self.Running()))
        self.assertEqual(pids.call_count, 2)

    def test_appkit_activation_requires_successful_dispatch_and_frontmost_pid_readback(self) -> None:
        for returncode in (4, 5):
            with self.subTest(returncode=returncode), \
                    mock.patch.object(smoke.sys, "platform", "darwin"), \
                    mock.patch.object(smoke.subprocess, "run",
                                      return_value=subprocess.CompletedProcess([], returncode)) as run:
                self.assertFalse(smoke._activate_owned_pid_with_appkit(4321))

            command = run.call_args.args[0]
            self.assertEqual(command[:2], ["/usr/bin/swift", "-e"])
            source = command[2]
            self.assertIn("NSRunningApplication(processIdentifier: pid)", source)
            self.assertIn("app.activate(options: [.activateIgnoringOtherApps])", source)
            self.assertIn("NSWorkspace.shared.frontmostApplication?.processIdentifier == pid", source)
            self.assertIn("RunLoop.current.run(until:", source)
            self.assertEqual(run.call_args.kwargs["env"]["GLUEYNEO_TARGET_PID"], "4321")
            self.assertEqual(run.call_args.kwargs["timeout"],
                             smoke.OWNED_PID_ACTIVATION_PROCESS_TIMEOUT_SECONDS)

    def test_appkit_activation_timeout_fails_closed_without_running_ui_code_in_test(self) -> None:
        with (mock.patch.object(smoke.sys, "platform", "darwin"),
              mock.patch.object(smoke.subprocess, "run",
                                side_effect=subprocess.TimeoutExpired(["/usr/bin/swift"], 8)) as run):
            self.assertFalse(smoke._activate_owned_pid_with_appkit(4321))
        self.assertEqual(run.call_args.args[0][:2], ["/usr/bin/swift", "-e"])
        self.assertEqual(run.call_args.kwargs["timeout"],
                         smoke.OWNED_PID_ACTIVATION_PROCESS_TIMEOUT_SECONDS)

    def test_success_requires_exact_before_and_after_snapshots_and_appkit_confirmation(self) -> None:
        process = self.Running()
        with (mock.patch.object(smoke, "running_retroarch_pids",
                                side_effect=({4321}, {4321})) as pids,
              mock.patch.object(smoke, "_activate_owned_pid_with_appkit",
                                return_value=True) as activate):
            self.assertTrue(smoke.activate_owned_frontend_pid(process))
        self.assertEqual(pids.call_count, 2)
        activate.assert_called_once_with(4321)

class OuterTimeoutTest(unittest.TestCase):
    """E6: an outer runner timeout must not orphan the launched frontend (uses a fake executable)."""

    ROOT = Path(__file__).resolve().parents[2]

    def test_child_pid_file_is_written_before_frontend_interaction(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            pid_file = Path(temporary) / "child.pid"
            process = SingleInstanceTest.Running(pid=4321)
            args = mock.Mock(timeout=1.0, child_pid_file=pid_file)
            observed: list[str] = []

            def screenshot(*_a: object, **_k: object) -> Path:
                observed.append(pid_file.read_text(encoding="utf-8"))
                raise smoke.SmokeBlocked("video", "expected test failure")

            with (
                mock.patch.object(smoke, "validate_inputs", return_value=(
                    Path("/app"), Path("/core"), Path("/fixture"),
                    {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER})),
                mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
                mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
                mock.patch.object(smoke, "request_screenshot", side_effect=screenshot),
                mock.patch.object(smoke, "collect_frontend_output", return_value=""),
                mock.patch.object(smoke, "request_frontend_quit"),
                mock.patch.object(smoke.subprocess, "Popen", return_value=process),
                mock.patch.object(smoke.os, "killpg"),
                mock.patch.object(smoke.time, "sleep"),
            ):
                with self.assertRaises(smoke.SmokeBlocked):
                    smoke.run_smoke(args)
        self.assertEqual(observed, ["4321\n"])

    def test_outer_timeout_leaves_no_fake_frontend_behind(self) -> None:
        sys.path.insert(0, str(self.ROOT / "tools"))
        import verify_playable as playable

        with tempfile.TemporaryDirectory(prefix="outer-timeout-") as temporary:
            base = Path(temporary)
            pid_file = base / "frontend.pid"
            fake = base / "fake-frontend"
            fake.write_text(
                f"#!/bin/sh\necho $$ > '{pid_file}'\nexec sleep 60\n", encoding="utf-8")
            fake.chmod(0o755)
            driver = base / "driver.py"
            driver.write_text(
                "import sys, time\n"
                # Deliberately exceed the operational timeout before startup:
                # fixture readiness must be independent of interpreter/import cost.
                "time.sleep(3.25)\n"
                f"sys.path.insert(0, {str(self.ROOT / 'tests/libretro')!r})\n"
                "import retroarch_smoke as smoke\n"
                "from pathlib import Path\n"
                "identity = {'bundle_id': smoke.EXPECTED_BUNDLE_IDENTIFIER}\n"
                f"smoke.validate_inputs = lambda a: (Path({str(fake)!r}), Path('/core'), Path('/fixture'), identity)\n"
                "smoke.running_retroarch_pids = lambda: set()\n"
                "smoke.crash_report_snapshot = lambda: {}\n"
                "smoke.request_screenshot = lambda *a, **k: time.sleep(60)\n"
                "sys.argv = ['retroarch_smoke.py', '--retroarch', '/a', '--core', '/c', '--content', '/f']\n"
                "raise SystemExit(smoke.main())\n",
                encoding="utf-8")

            seen: list[int] = []

            def reap() -> None:
                # The temporary directory is gone by cleanup time; use the PID captured in the test body.
                for survivor in seen:
                    try:
                        os.kill(survivor, signal.SIGKILL)
                    except OSError:
                        pass

            self.addCleanup(reap)
            work = base / "work"
            work.mkdir()
            runner = playable.Runner(work, base, None)  # type: ignore[arg-type]
            real_popen = subprocess.Popen

            def launch_ready(*args: object, **kwargs: object):
                process = real_popen(*args, **kwargs)
                ready_deadline = time.monotonic() + 10
                while not pid_file.is_file():
                    if playable._leader_exited(process.pid) or time.monotonic() >= ready_deadline:
                        playable._terminate_lane_group(process, subprocess.TimeoutExpired(args[0], 10))
                        self.fail("fake frontend failed bounded startup before timeout exercise")
                    time.sleep(0.01)
                return process

            started = time.monotonic()
            with mock.patch.object(playable, "verify_snapshot"), \
                 mock.patch.object(playable.subprocess, "Popen", side_effect=launch_ready):
                result = runner.command("actual-retroarch-smoke", [sys.executable, str(driver)],
                                        timeout=3, allow_failure=True)
            self.assertLess(time.monotonic() - started, 60)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("TimeoutExpired:", result.stdout, "cleanup must follow a real outer timeout")
            self.assertTrue(pid_file.is_file(), "the fake frontend never started")
            pid = int(pid_file.read_text(encoding="utf-8"))
            seen.append(pid)
            deadline = time.monotonic() + 10
            alive = True
            while alive and time.monotonic() < deadline:
                try:
                    os.kill(pid, 0)
                    time.sleep(0.1)
                except ProcessLookupError:
                    alive = False
            self.assertFalse(alive, f"fake frontend survived the outer timeout: pid {pid}")


class CaptureRobustnessTest(unittest.TestCase):
    """WR-04/WR-05: partial captures and hostile PNGs stay inside the scanned smoke result."""

    IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"

    @staticmethod
    def chunk(kind: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(kind + data) & 0xFFFFFFFF
        return len(data).to_bytes(4, "big") + kind + data + crc.to_bytes(4, "big")

    def png(self, width: int, height: int, raw: bytes, *, ihdr: bytes | None = None,
            idat: bytes | None = None) -> bytes:
        header = ihdr if ihdr is not None else (
            width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([8, 2, 0, 0, 0]))
        body = idat if idat is not None else zlib.compress(raw)
        return (b"\x89PNG\r\n\x1a\n" + self.chunk(b"IHDR", header)
                + self.chunk(b"IDAT", body) + self.chunk(b"IEND", b""))

    def decode_error(self, data: bytes) -> smoke.SmokeBlocked:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "capture.png"
            path.write_bytes(data)
            with self.assertRaises(smoke.SmokeBlocked) as raised:
                smoke.decode_png(path)
        return raised.exception

    def test_valid_png_still_decodes(self) -> None:
        raw = b"".join(b"\x00" + bytes(range(6)) for _ in range(2))
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "ok.png"
            path.write_bytes(self.png(2, 2, raw))
            self.assertEqual(smoke.decode_png(path)[:3], (2, 2, 3))

    def test_png_without_iend_is_not_selected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "partial.png").write_bytes(b"\x89PNG\r\n\x1a\npartial")
            self.assertIsNone(smoke.select_fresh_screenshot(directory, {}))

    def test_complete_stable_png_is_selected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            capture = directory / "done.png"
            capture.write_bytes(b"\x89PNG\r\n\x1a\nbody" + self.IEND)
            self.assertEqual(smoke.select_fresh_screenshot(directory, {}), capture)

    def test_still_growing_png_is_not_selected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            capture = directory / "growing.png"
            capture.write_bytes(b"\x89PNG\r\n\x1a\nbody" + self.IEND)

            def grow(_seconds: float) -> None:
                with capture.open("ab") as stream:
                    stream.write(self.IEND)

            with mock.patch.object(smoke.time, "sleep", side_effect=grow):
                self.assertIsNone(smoke.select_fresh_screenshot(directory, {}))

    def test_decode_failures_are_video_stage_blocks(self) -> None:
        width, height = 320, 224
        expected = height * (1 + width * 3)
        cases = {
            "truncated-ihdr": self.png(width, height, b"", ihdr=b"\x00\x00\x01"),
            "corrupt-idat": self.png(width, height, b"", idat=b"not a zlib stream" * 4),
            "oversized-inflate": self.png(width, height, bytes(expected + 4096)),
            "zero-dimensions": self.png(0, 0, b""),
        }
        for name, data in cases.items():
            with self.subTest(case=name):
                self.assertEqual(self.decode_error(data).stage, "video")

    def test_truncated_chunk_stream_is_a_video_stage_block(self) -> None:
        data = b"\x89PNG\r\n\x1a\n" + (500).to_bytes(4, "big") + b"IDATshort"
        self.assertEqual(self.decode_error(data).stage, "video")

    def test_non_gnmv_content_is_size_checked_before_it_is_read(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            content = directory / "blob.bin"
            content.write_bytes(b"NOPE" + bytes(696))
            fixtures = FixtureIdentityTests()
            args, executable = fixtures.make_inputs(directory, content)
            actual_sha = smoke.sha256
            with (
                mock.patch.object(smoke.sys, "platform", "darwin"),
                mock.patch.object(smoke, "sha256", side_effect=lambda path: (
                    smoke.EXPECTED_EXECUTABLE_SHA256 if Path(path).resolve() == executable.resolve()
                    else actual_sha(Path(path)))),
                mock.patch.object(Path, "read_bytes", side_effect=AssertionError("read before size check")),
            ):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.validate_inputs(args)
        self.assertEqual(raised.exception.stage, "input")


class ScreenshotFreshnessTests(unittest.TestCase):
    def test_ambiguous_paths_and_temporary_descendants_are_fully_redacted(self) -> None:
        roots = ("/Users/private-person", "/Volumes/synthetic", "/tmp/synthetic",
                 "/private/var/folders/private-person", str(Path.home()),
                 str(Path(__file__).resolve().parents[2]), "/custom/synthetic-root")
        for root in roots:
            for component in ("private,tail", "private:tail", "private in tail"):
                for quote in ("", '"', "'"):
                    with self.subTest(component=component, quoted=bool(quote)):
                        path = f"{root}/{component}/sensitive.bin"
                        text = f"video failed status -6: {quote}{path}{quote}"
                        safe = smoke.sanitize_diagnostic_text(text, temporary_root=Path(root))
                        record = smoke.build_diagnostic(
                            stage="video", return_code=-6, survived_before_screenshot=False,
                            output=text, temporary_root=Path(root),
                            crash_report=f"Exception Type: EXC_CRASH {quote}{path}{quote}",
                        )
                        retained = safe + json.dumps(record)
                        self.assertNotIn(root, retained)
                        self.assertNotIn(component, retained)
                        self.assertNotIn("sensitive.bin", retained)
                        self.assertIn("video failed status -6", retained)

    def test_old_screenshot_is_not_selected_for_a_new_run(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            stale = directory / "stale.png"
            stale.write_bytes(b"old capture")
            prior = smoke.screenshot_snapshot(directory)

            selector = getattr(smoke, "select_fresh_screenshot", None)
            selected = selector(directory, prior) if callable(selector) else None
            self.assertIsNone(selected)

    def test_new_screenshot_is_selected_after_the_prior_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            stale = directory / "stale.png"
            stale.write_bytes(b"old capture")
            prior = smoke.screenshot_snapshot(directory)
            fresh = directory / "fresh.png"
            fresh.write_bytes(b"new capture" + CaptureRobustnessTest.IEND)
            fresh.touch()

            selector = getattr(smoke, "select_fresh_screenshot", None)
            selected = selector(directory, prior) if callable(selector) else None
            self.assertEqual(selected, fresh)


class DiagnosticTests(unittest.TestCase):
    def test_json_escaped_quote_and_apostrophe_paths_are_removed_from_frontend_records(self) -> None:
        with tempfile.TemporaryDirectory(prefix="private-root-") as temporary:
            root = Path(temporary)
            diagnostics = (
                f'video failed status -6: "{root}/private capture/secret\\"tail.rom" permission denied',
                f"Exception Type: EXC_CRASH '{root}/O'Brien/private secret.rom' signal 6",
                f'video failed status -6: "{root}/private"tail/sensitive.bin"',
            )
            for diagnostic in diagnostics:
                with self.subTest(diagnostic=diagnostic):
                    safe = smoke.sanitize_diagnostic_text(diagnostic, temporary_root=root)
                    self.assertEqual(smoke.sanitize_diagnostic_text(safe, temporary_root=root), safe)
                    record = smoke.build_diagnostic(
                        stage="video", return_code=-6, survived_before_screenshot=False,
                        output=f"video failed status -6: {diagnostic}", temporary_root=root,
                        crash_report=diagnostic if diagnostic.startswith("Exception") else None,
                    )
                    serialized = json.dumps(record, sort_keys=True)
                    self.assertEqual(record["stage"], "video")
                    self.assertEqual(record["return_code"], -6)
                    self.assertIn("status -6", record["output"])
                    self.assertNotIn(str(root), serialized)
                    for private in ("private capture", "secret", "tail.rom", "O'Brien", "private secret", "secret.rom", "tail/sensitive.bin"):
                        self.assertNotIn(private, serialized)
                    if diagnostic.startswith("Exception"):
                        self.assertIn("EXC_CRASH", serialized)

    def test_newline_private_path_suffix_is_removed_from_frontend_and_crash_sinks(self) -> None:
        root = Path("/tmp/synthetic-frontend-temp")
        output = f"video failed status -6: {root}/private\n/tail/sensitive.bin"
        crash_report = (
            f"Exception Type: EXC_CRASH {root}/private\n"
            "Termination Reason: namespace POSIX, code 9, /tail/sensitive.bin"
        )

        safe = smoke.sanitize_diagnostic_text(output, temporary_root=root)
        reason = smoke.extract_crash_reason(crash_report)
        record = smoke.build_diagnostic(
            stage="video", return_code=-6, survived_before_screenshot=False,
            output=output, temporary_root=root, crash_report=crash_report,
        )
        serialized = json.dumps(record, sort_keys=True)
        retained = safe + reason + serialized

        self.assertEqual(smoke.sanitize_diagnostic_text(safe, temporary_root=root), safe)
        self.assertIn("video failed status -6", retained)
        self.assertIn("EXC_CRASH", retained)
        self.assertEqual(record["stage"], "video")
        self.assertEqual(record["return_code"], -6)
        self.assertFalse(record["survived_before_screenshot"])
        self.assertNotIn("/tail/sensitive.bin", retained)
        self.assertNotIn("private", retained)

    def test_space_containing_private_paths_are_removed_from_all_diagnostic_forms(self) -> None:
        cases = (
            ('failed: "/Users/private-person home/private capture/secret.rom": permission denied',
             ("synthetic home", "private capture", "secret.rom")),
            ("failed exit 5: /tmp/temporary work/private file.rom", ("temporary work", "private file.rom")),
            ("failed: /private/var/folders/private-person root/private cache/secret.bin\ncontinued",
             ("cache root", "private cache", "secret.bin")),
            ("failed exit 6: /Volumes/private drive/private media/secret.rom\nready",
             ("private drive", "private media", "secret.rom")),
        )
        for diagnostic, private_parts in cases:
            with self.subTest(prefix=diagnostic.split(":", 1)[0]):
                safe = smoke.sanitize_diagnostic_text(diagnostic)
                for private in private_parts:
                    self.assertNotIn(private, safe)
                self.assertIn("failed", safe)
                details = ("exit 5", "exit 6")
                if any(detail in diagnostic for detail in details):
                    self.assertTrue(any(detail in safe for detail in details))
                if "continued" in diagnostic:
                    self.assertNotIn("continued", safe)
                if "ready" in diagnostic:
                    self.assertNotIn("ready", safe)

    def test_crash_reason_and_serialized_diagnostic_redact_complete_paths(self) -> None:
        report = (
            'Exception Type: EXC_CRASH /Users/private-person home/private capture/secret.rom: '
            'signal 6\nTermination Reason: namespace POSIX, code 9'
        )
        reason = smoke.extract_crash_reason(report)
        record = smoke.build_diagnostic(
            stage="frontend", return_code=-6, survived_before_screenshot=False,
            output='stderr exit 6: /Volumes/private drive/private media/secret.rom',
            crash_report=report,
        )
        serialized = json.dumps(record, sort_keys=True) + reason

        for private in ("synthetic home", "private capture", "secret.rom", "private drive", "private media"):
            self.assertNotIn(private, serialized)
        self.assertIn("EXC_CRASH", serialized)
        self.assertNotIn("Termination Reason", serialized)
        self.assertIn("exit 6", serialized)
    def test_failure_diagnostic_preserves_stage_exit_and_survival(self) -> None:
        builder = getattr(smoke, "build_diagnostic", None)
        record = builder(
            stage="frontend",
            return_code=-6,
            survived_before_screenshot=False,
            output="RetroArch exited before screenshot (status -6)",
        ) if callable(builder) else {}

        self.assertEqual(record.get("stage"), "frontend")
        self.assertEqual(record.get("return_code"), -6)
        self.assertFalse(record.get("survived_before_screenshot"))
        self.assertIn("status -6", record.get("output", ""))

    def test_diagnostic_output_redacts_user_temp_and_checkout_paths(self) -> None:
        builder = getattr(smoke, "build_diagnostic", None)
        record = builder(
            stage="core-content-load",
            return_code=1,
            survived_before_screenshot=False,
            output="failed /Users/private-person/private/game.rom\ntemporary /private/var/folders/private-person/temp\ncheckout /Users/private-person/worktree",
            temporary_root=Path("/private/var/folders/private-person/temp"),
        ) if callable(builder) else {}

        serialized = str(record)
        self.assertNotIn("alice", serialized)
        self.assertNotIn("bob", serialized)
        self.assertNotIn("private/game.rom", serialized)
        self.assertNotIn("/private/var/folders/private-person/temp", serialized)
        self.assertIn("[redacted-path]", serialized)
        self.assertNotIn("temporary", serialized)
        self.assertNotIn("checkout", serialized)

    def test_diagnostic_output_redacts_the_full_home_relative_path(self) -> None:
        text = f"file load failed: {Path.home()}/projects/private-data/rom.bin"

        sanitized = smoke.sanitize_diagnostic_text(text)

        self.assertNotIn("projects/private-data/rom.bin", sanitized)
        self.assertNotIn(str(Path.home()), sanitized)

    def test_frontend_and_subprocess_logs_are_captured_separately(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            process_log = work / "process-output.log"
            frontend_log = work / "retroarch.log"
            process_log.write_text("stdout and stderr", encoding="utf-8")
            frontend_log.write_text("frontend startup trace", encoding="utf-8")

            output = smoke.collect_frontend_output(process_log, frontend_log, work)

        self.assertIn("stdout and stderr", output)
        self.assertIn("frontend startup trace", output)
        self.assertIn("stdout/stderr", output)
        self.assertIn("RetroArch file log", output)

    def test_crash_parser_keeps_only_bounded_reason_fields(self) -> None:
        report = """Process: RetroArch [123]
Path: /Users/private-person/Applications/RetroArch.app/Contents/MacOS/RetroArch
Exception Type: EXC_CRASH (SIGABRT)
Termination Reason: Namespace DYLD, Code 1 Library not loaded: /Users/private-person/private/lib.dylib
Sensitive unrelated line: private capture name
"""

        parser = getattr(smoke, "extract_crash_reason", None)
        reason = parser(report) if callable(parser) else ""

        self.assertIn("EXC_CRASH", reason)
        self.assertIn("DYLD", reason)
        self.assertNotIn("alice", reason)
        self.assertNotIn("private capture", reason)

    def test_crash_parser_reads_macos_ips_json_reason_fields(self) -> None:
        report = "\n".join(
            [
                json.dumps({"app_name": "RetroArch", "procName": "RetroArch"}),
                json.dumps({
                    "exception": {"type": "EXC_CRASH", "signal": "SIGABRT"},
                    "termination": {
                        "namespace": "DYLD", "code": 1,
                        "indicator": "Library not loaded: /Users/private-person/private/lib.dylib",
                        "details": "private desktop session detail",
                    },
                }, indent=2),
            ]
        )

        reason = smoke.extract_crash_reason(report)

        self.assertIn("EXC_CRASH", reason)
        self.assertIn("DYLD", reason)
        self.assertNotIn("alice", reason)
        self.assertNotIn("desktop session", reason)

    def test_crash_parser_extracts_reasons_from_bounded_truncated_ips(self) -> None:
        report = json.dumps({
            "exception": {"type": "EXC_CRASH", "signal": "SIGABRT"},
            "termination": {"namespace": "DYLD", "code": 1, "indicator": "Library not loaded"},
            "large_tail": "x" * (smoke.DIAGNOSTIC_OUTPUT_LIMIT * 2),
        })[:smoke.DIAGNOSTIC_OUTPUT_LIMIT]

        reason = smoke.extract_crash_reason(report)

        self.assertIn("EXC_CRASH", reason)
        self.assertIn("DYLD", reason)

    def test_diagnostic_preserves_pre_extracted_macos_crash_reason(self) -> None:
        record = smoke.build_diagnostic(
            stage="no-content-startup", return_code=-6,
            survived_before_screenshot=None, output="",
            crash_report="Exception: EXC_CRASH SIGABRT\nTermination: SIGNAL 6 Abort trap: 6",
        )

        self.assertTrue(record["macos_crash_reason_available"])
        self.assertIn("EXC_CRASH", record["macos_crash_reason"])
        self.assertIn("Abort trap", record["macos_crash_reason"])

    def test_diagnostic_tail_is_bounded(self) -> None:
        record = smoke.build_diagnostic(
            stage="frontend", return_code=1, survived_before_screenshot=False,
            output="x" * (smoke.DIAGNOSTIC_OUTPUT_LIMIT + 100),
        )

        self.assertLessEqual(len(record["output"]), smoke.DIAGNOSTIC_OUTPUT_LIMIT)
        self.assertIn("diagnostic output truncated", record["output"])

    def test_pre_screenshot_exit_attaches_process_and_stage_diagnostic(self) -> None:
        class ExitedProcess:
            returncode = -6

            def poll(self) -> int:
                return self.returncode

        args = mock.Mock(timeout=1)
        with (
            mock.patch.object(smoke, "validate_inputs", return_value=(
                Path("/RetroArch"), Path("/core"), Path("/fixture"), {"bundle_id": "org.example.RetroArch"},
            )),
            mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
            mock.patch.object(smoke, "find_recent_crash_reason", return_value=None),
            mock.patch.object(smoke, "wait_for_recent_crash_reason", return_value=None),
            mock.patch.object(smoke, "CRASH_REPORT_WAIT_SECONDS", 0),
            mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
            mock.patch.object(smoke.subprocess, "Popen", return_value=ExitedProcess()),
            mock.patch.object(smoke, "request_frontend_quit"),
            mock.patch.object(smoke.time, "sleep"),
        ):
            with self.assertRaises(smoke.SmokeBlocked) as raised:
                smoke.run_smoke(args)

        self.assertEqual(raised.exception.stage, "first-screenshot")
        self.assertEqual(raised.exception.diagnostic["return_code"], -6)
        self.assertFalse(raised.exception.diagnostic["survived_before_screenshot"])

    def test_launch_comparison_localizes_content_failure_after_clean_startup(self) -> None:
        compare = getattr(smoke, "compare_launch_probes", None)
        finding = compare(
            {"return_code": None, "survived_window": True},
            {"return_code": -6, "survived_window": False},
        ) if callable(compare) else ""

        self.assertEqual(finding, "core-or-content-invocation-failed")

    def test_keyboard_authority_failure_is_unavailable_not_a_pass(self) -> None:
        with mock.patch.object(
            smoke.subprocess,
            "run",
            side_effect=subprocess.CalledProcessError(1, ["osascript"]),
        ):
            with self.assertRaises(smoke.SmokeBlocked) as raised:
                smoke.inject_key(smoke.RIGHT_KEY_CODE, repeats=1)

        self.assertEqual(raised.exception.stage, "input")
        self.assertIn("could not inject", str(raised.exception))
        self.assertEqual(raised.exception.availability, "unavailable")

    def test_injected_keys_are_held_across_frame_polls_not_tapped(self) -> None:
        # RetroArch samples key state once per frame; a back-to-back down/up
        # (System Events `key code`) can fall between polls and be ignored.
        with (
            mock.patch.object(smoke.subprocess, "run") as run,
            mock.patch.object(smoke, "post_held_key") as post,
            mock.patch.object(smoke.time, "sleep"),
        ):
            smoke.inject_key(smoke.SCREENSHOT_KEY_CODE)
            smoke.inject_key(smoke.RIGHT_KEY_CODE, hold=smoke.ARROW_HOLD_SECONDS)

        for call in run.call_args_list:
            self.assertNotIn("key code", call.args[0][-1])
            self.assertIn("frontmost", call.args[0][-1])
        self.assertEqual(post.call_args_list, [
            mock.call(smoke.SCREENSHOT_KEY_CODE, smoke.KEY_HOLD_SECONDS),
            mock.call(smoke.RIGHT_KEY_CODE, smoke.ARROW_HOLD_SECONDS),
        ])
        frame = 1.0 / 60.0
        self.assertGreaterEqual(smoke.KEY_HOLD_SECONDS, 3 * frame)
        self.assertGreaterEqual(smoke.ARROW_HOLD_SECONDS, smoke.KEY_HOLD_SECONDS)

    def test_held_key_posts_down_then_waits_hold_then_up(self) -> None:
        log: list[tuple[str, object]] = []

        class Services:
            def __init__(self, preflight: bool) -> None:
                self.preflight = preflight
                self.CGPreflightPostEventAccess = lambda: self.preflight
                self.CGEventCreateKeyboardEvent = lambda source, key, down: 1000 + key * 2 + int(down)
                self.CGEventPost = lambda tap, event: log.append(("post", (tap, event)))
                self.CFRelease = lambda event: log.append(("release", event))

        with (
            mock.patch("ctypes.CDLL", return_value=Services(True)),
            mock.patch.object(smoke.time, "sleep", side_effect=lambda s: log.append(("sleep", s))),
        ):
            smoke.post_held_key(smoke.RIGHT_KEY_CODE, 0.25)

        down = 1000 + smoke.RIGHT_KEY_CODE * 2 + 1
        up = 1000 + smoke.RIGHT_KEY_CODE * 2
        self.assertEqual(log, [
            ("post", (smoke.CG_HID_EVENT_TAP, down)), ("release", down), ("sleep", 0.25),
            ("post", (smoke.CG_HID_EVENT_TAP, up)), ("release", up),
        ])

        log.clear()
        with (
            mock.patch("ctypes.CDLL", return_value=Services(False)),
            mock.patch.object(smoke.subprocess, "run"),
            mock.patch.object(smoke.time, "sleep"),
        ):
            with self.assertRaises(smoke.SmokeBlocked) as raised:
                smoke.inject_key(smoke.RIGHT_KEY_CODE)
        self.assertEqual(log, [])
        self.assertEqual(raised.exception.availability, "unavailable")

    def test_screenshot_request_repeats_hotkey_dropped_before_frontend_is_ready(self) -> None:
        class Running:
            returncode = None

            def poll(self) -> None:
                return None

        clock = [0.0]
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            requests: list[int] = []

            def inject(key_code: int) -> None:
                requests.append(key_code)
                if len(requests) == 3:  # first two requests are dropped
                    (directory / "capture.png").write_bytes(b"png" + CaptureRobustnessTest.IEND)

            def sleep(seconds: float) -> None:
                clock[0] += seconds

            with (
                mock.patch.object(smoke, "inject_key", side_effect=inject),
                mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]),
                mock.patch.object(smoke.time, "sleep", side_effect=sleep),
            ):
                selected = smoke.request_screenshot(Running(), directory, {}, timeout=20.0)

            self.assertEqual(selected, directory / "capture.png")
            self.assertEqual(requests, [smoke.SCREENSHOT_KEY_CODE] * 3)

            with (
                mock.patch.object(smoke, "inject_key", side_effect=lambda key_code: requests.append(key_code)),
                mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]),
                mock.patch.object(smoke.time, "sleep", side_effect=sleep),
            ):
                requests.clear()
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.request_screenshot(Running(), directory, smoke.screenshot_snapshot(directory), timeout=3.0)
            self.assertEqual(raised.exception.stage, "video")
            self.assertLessEqual(len(requests), 4)  # bounded by timeout / retry interval

    def test_frontend_config_captures_raw_core_frame_without_osd(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            text = smoke.write_frontend_config(work, work / "screenshots").read_text(encoding="utf-8")
        self.assertIn('video_gpu_screenshot = "false"', text)
        self.assertIn('video_scale = "2"', text)
        self.assertIn('notification_show_screenshot = "false"', text)
        self.assertIn('input_screenshot = "f8"', text)

    def test_selected_acceptance_uses_software_hotkey_capture(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            text = smoke.write_frontend_config(work, work / "screenshots").read_text(encoding="utf-8")
        self.assertIn('video_gpu_screenshot = "false"', text)
        self.assertIn('video_scale = "2"', text)

    def test_blocked_keyboard_authority_stays_unknown_in_command_result(self) -> None:
        error = smoke.SmokeBlocked("input", "macOS could not inject the mapped arrow-key input")
        stdout = io.StringIO()
        with (
            mock.patch.object(sys, "argv", [
                "retroarch_smoke.py", "--retroarch", "/Applications/RetroArch.app",
                "--core", "/tmp/core.dylib", "--content", "/tmp/fixture.bin",
            ]),
            mock.patch.object(smoke, "run_smoke", side_effect=error),
            mock.patch.object(smoke, "validate_inputs", return_value=(Path("/app"), Path("/core"), Path("/fixture"), {"fixture_sha256": "abc"})),
            contextlib.redirect_stdout(stdout),
        ):
            exit_code = smoke.main()

        result = json.loads(stdout.getvalue())
        self.assertEqual(exit_code, 1)
        self.assertEqual(result["status"], "blocked_or_unknown")
        self.assertEqual(result["availability"], "unavailable")
        self.assertNotEqual(result["status"], "pass")

    def test_launch_probes_use_distinct_profiles_without_starting_gui(self) -> None:
        class FakeProcess:
            def __init__(self, return_code: int | None) -> None:
                self.returncode = return_code

            def wait(self, timeout: float | None = None) -> int:
                if self.returncode is None:
                    raise subprocess.TimeoutExpired("fake-retroarch", timeout)
                return self.returncode

            def poll(self) -> int | None:
                return self.returncode

        with (
            mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
            mock.patch.object(smoke.subprocess, "Popen", side_effect=[FakeProcess(None), FakeProcess(-6)]) as popen,
            mock.patch.object(smoke, "request_frontend_quit"),
            mock.patch.object(smoke, "find_recent_crash_reason", return_value=None),
            mock.patch.object(smoke, "wait_for_recent_crash_reason", return_value=None),
            mock.patch.object(smoke, "CRASH_REPORT_WAIT_SECONDS", 0),
            mock.patch.object(smoke, "DIAGNOSTIC_PROBE_SECONDS", 0.01),
        ):
            no_content = smoke.run_launch_probe(
                Path("/RetroArch"), Path("/core"), Path("/fixture"), "org.example.RetroArch",
                probe="no_content", timeout=1,
            )
            core_content = smoke.run_launch_probe(
                Path("/RetroArch"), Path("/core"), Path("/fixture"), "org.example.RetroArch",
                probe="core_content", timeout=1,
            )

        config_paths = [call.args[0][call.args[0].index("--config") + 1] for call in popen.call_args_list]
        self.assertNotEqual(config_paths[0], config_paths[1])
        self.assertTrue(no_content["survived_window"])
        self.assertFalse(core_content["survived_window"])
        self.assertEqual(smoke.compare_launch_probes(no_content, core_content), "core-or-content-invocation-failed")


class LaunchWindowTest(unittest.TestCase):
    """GWR-05a: a termination signal during the frontend launch is deferred, never lost (T-04-66)."""

    def install(self) -> dict[int, object]:
        handlers: dict[int, object] = {}
        patcher = mock.patch.object(
            smoke.signal, "signal", side_effect=lambda signum, handler: handlers.__setitem__(signum, handler))
        patcher.start()
        self.addCleanup(patcher.stop)
        smoke.install_signal_cleanup()
        return handlers

    def test_launch_window_defers_a_signal_and_raises_on_exit(self) -> None:
        handlers = self.install()
        handler = handlers[signal.SIGTERM]
        with self.assertRaises(smoke.SmokeBlocked) as raised:
            with smoke.launch_window():
                handler(signal.SIGTERM, None)  # type: ignore[operator]
                inside = True
        self.assertTrue(inside)
        self.assertEqual(raised.exception.stage, "interrupted")
        # The second-signal guards are installed before the raise.
        self.assertEqual(handlers[signal.SIGTERM], signal.SIG_IGN)

    def test_launch_window_without_a_signal_exits_quietly(self) -> None:
        self.install()
        with smoke.launch_window():
            pass

    def test_handler_outside_the_launch_window_raises_immediately(self) -> None:
        handlers = self.install()
        with self.assertRaises(smoke.SmokeBlocked) as raised:
            handlers[signal.SIGHUP](signal.SIGHUP, None)  # type: ignore[operator]
        self.assertEqual(raised.exception.stage, "interrupted")

    def test_signal_during_popen_still_records_and_kills_the_child(self) -> None:
        handlers = self.install()
        process = SingleInstanceTest.Running(pid=4321)
        with tempfile.TemporaryDirectory() as temporary:
            pid_file = Path(temporary) / "child.pid"
            args = mock.Mock(timeout=1.0, child_pid_file=pid_file)

            def popen(*_a: object, **_k: object) -> object:
                handlers[signal.SIGTERM](signal.SIGTERM, None)  # type: ignore[operator]
                return process

            with (
                mock.patch.object(smoke, "validate_inputs", return_value=(
                    Path("/app"), Path("/core"), Path("/fixture"),
                    {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER})),
                mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
                mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
                mock.patch.object(smoke, "collect_frontend_output", return_value=""),
                mock.patch.object(smoke, "request_frontend_quit") as quit_frontend,
                mock.patch.object(smoke, "kill_launched_group") as kill_group,
                mock.patch.object(smoke.subprocess, "Popen", side_effect=popen),
                mock.patch.object(smoke.time, "sleep"),
            ):
                with self.assertRaises(smoke.SmokeBlocked) as raised:
                    smoke.run_smoke(args)
            self.assertEqual(raised.exception.stage, "interrupted")
            self.assertEqual(pid_file.read_text(encoding="utf-8"), "4321\n")
        quit_frontend.assert_called_once()
        kill_group.assert_called_once_with(process)

    def test_g2wr_06_deferred_signal_survives_a_raising_body(self) -> None:
        handlers = self.install()
        body_error = OSError("x")
        with self.assertRaises(smoke.SmokeBlocked) as raised:
            with smoke.launch_window():
                handlers[signal.SIGTERM](signal.SIGTERM, None)  # type: ignore[operator]
                raise body_error
        self.assertEqual(raised.exception.stage, "interrupted")
        self.assertIs(raised.exception.__cause__, body_error)
        self.assertIsNone(smoke._LAUNCH_WINDOW["pending"])
        self.assertFalse(smoke._LAUNCH_WINDOW["open"])

    def test_g2wr_06_body_error_without_signal_propagates_unchanged(self) -> None:
        self.install()
        body_error = OSError("x")
        with self.assertRaises(OSError) as raised:
            with smoke.launch_window():
                raise body_error
        self.assertIs(raised.exception, body_error)

    def test_g2wr_06_pid_record_failure_is_not_a_launch_failure(self) -> None:
        self.install()
        process = SingleInstanceTest.Running(pid=4321)
        args = mock.Mock(timeout=1.0, child_pid_file=Path("child.pid"))
        with (
            mock.patch.object(smoke, "validate_inputs", return_value=(
                Path("/app"), Path("/core"), Path("/fixture"),
                {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER})),
            mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
            mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
            mock.patch.object(smoke, "collect_frontend_output", return_value=""),
            mock.patch.object(smoke, "record_child_pid", side_effect=OSError("disk full")),
            mock.patch.object(smoke, "request_frontend_quit") as quit_frontend,
            mock.patch.object(smoke, "kill_launched_group") as kill_group,
            mock.patch.object(smoke.subprocess, "Popen", return_value=process),
            mock.patch.object(smoke.time, "sleep"),
        ):
            with self.assertRaises(smoke.SmokeBlocked) as raised:
                smoke.run_smoke(args)
        self.assertEqual(raised.exception.stage, "pid-record")
        self.assertNotIn("could not be started", str(raised.exception))
        quit_frontend.assert_called_once()
        kill_group.assert_called_once_with(process)

    def run_smoke_pid_record_failure(self, error: OSError) -> tuple[smoke.SmokeBlocked, mock.Mock, mock.Mock, mock.Mock]:
        self.install()
        process = SingleInstanceTest.Running(pid=4321)
        args = mock.Mock(timeout=1.0, child_pid_file=Path("child.pid"))
        with (
            mock.patch.object(smoke, "validate_inputs", return_value=(
                Path("/app"), Path("/core"), Path("/fixture"),
                {"bundle_id": smoke.EXPECTED_BUNDLE_IDENTIFIER})),
            mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
            mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
            mock.patch.object(smoke, "collect_frontend_output", return_value=""),
            mock.patch.object(smoke, "record_child_pid", side_effect=error),
            mock.patch.object(smoke, "request_frontend_quit") as quit_frontend,
            mock.patch.object(smoke, "kill_launched_group") as kill_group,
            mock.patch.object(smoke, "build_diagnostic", wraps=smoke.build_diagnostic) as build,
            mock.patch.object(smoke.subprocess, "Popen", return_value=process),
            mock.patch.object(smoke.time, "sleep"),
        ):
            try:
                smoke.run_smoke(args)
            except smoke.SmokeBlocked as blocked:
                return blocked, quit_frontend, kill_group, build
            except Exception as unexpected:  # noqa: BLE001 - RED discipline: report, never error
                self.fail(f"uncaught {type(unexpected).__name__}")
        self.fail("run_smoke did not raise SmokeBlocked")

    def test_g3in_02_pid_record_detail_keeps_the_error_class(self) -> None:
        blocked, quit_frontend, kill_group, _build = self.run_smoke_pid_record_failure(
            PermissionError("denied"))
        self.assertEqual(blocked.stage, "pid-record")
        self.assertIn("PermissionError", str(blocked))
        self.assertEqual(blocked.diagnostic["stage"], "pid-record")
        quit_frontend.assert_called_once()
        kill_group.assert_called_once()

    def test_g3in_02_single_pid_record_diagnostic(self) -> None:
        _blocked, _quit, _kill, build = self.run_smoke_pid_record_failure(OSError("disk full"))
        self.assertEqual(build.call_count, 1)
        self.assertEqual(build.call_args.kwargs["stage"], "pid-record")

    def probe_with(self, *, popen: dict[str, object], pid_record: dict[str, object]) -> tuple[dict[str, object], mock.Mock, mock.Mock]:
        """Run `run_launch_probe` with every host operation mocked (G3WR-03)."""
        self.install()
        try:
            with (
                mock.patch.object(smoke, "running_retroarch_pids", return_value=set()),
                mock.patch.object(smoke, "crash_report_snapshot", return_value={}),
                mock.patch.object(smoke, "collect_frontend_output", return_value=""),
                mock.patch.object(smoke, "find_recent_crash_reason", return_value=None),
                mock.patch.object(smoke, "record_child_pid", **pid_record),
                mock.patch.object(smoke, "request_frontend_quit"),
                mock.patch.object(smoke, "reap_frontend", return_value=None) as reap,
                mock.patch.object(smoke, "kill_launched_group") as kill_group,
                mock.patch.object(smoke.subprocess, "Popen", **popen),
                mock.patch.object(smoke, "DIAGNOSTIC_PROBE_SECONDS", 0.01),
            ):
                record = smoke.run_launch_probe(
                    Path("/RetroArch"), Path("/core"), Path("/fixture"), "org.example.RetroArch",
                    probe="no_content", timeout=1, child_pid_file=Path("child.pid"),
                )
        except Exception as error:  # noqa: BLE001 - RED discipline: report, never error
            self.fail(f"uncaught {type(error).__name__}")
        return record, kill_group, reap

    def test_g3wr_03_probe_pid_record_failure_is_not_a_launch_failure(self) -> None:
        process = SingleInstanceTest.Running(pid=4321)
        record, kill_group, reap = self.probe_with(
            popen={"return_value": process}, pid_record={"side_effect": OSError("disk full")})
        self.assertEqual(record["diagnostic"]["stage"], "pid-record")
        self.assertIsNone(record["survived_window"])
        self.assertIsNone(record["return_code"])
        self.assertIn("OSError", record["diagnostic"]["output"])
        kill_group.assert_called_once_with(process)
        reap.assert_not_called()

    def test_g3wr_03_probe_popen_failure_is_still_launch(self) -> None:
        record, kill_group, _reap = self.probe_with(
            popen={"side_effect": OSError("no such file")}, pid_record={"return_value": None})
        self.assertEqual(record["diagnostic"]["stage"], "launch")
        self.assertIs(record["survived_window"], False)
        kill_group.assert_not_called()

    def test_g3wr_03_compare_launch_probes_reports_pid_record(self) -> None:
        failed = {"survived_window": None, "diagnostic": {"stage": "pid-record"}}
        ok = {"survived_window": True, "diagnostic": {"stage": "no-content-startup"}}
        self.assertEqual(smoke.compare_launch_probes(failed, ok), "diagnostic-pid-record-failed")
        self.assertEqual(smoke.compare_launch_probes(ok, failed), "diagnostic-pid-record-failed")
        self.assertEqual(smoke.compare_launch_probes(ok, ok), "both-launch-probes-survived")
        dead = {"survived_window": False, "diagnostic": {"stage": "launch"}}
        self.assertEqual(smoke.compare_launch_probes(dead, ok), "frontend-startup-failed")

    def test_g3wr_03_run_diagnostics_reports_pid_record_finding(self) -> None:
        failed = {"survived_window": None, "diagnostic": {"stage": "pid-record"}}
        ok = {"survived_window": True, "diagnostic": {"stage": "core-content-load"}}
        args = mock.Mock(timeout=1.0, child_pid_file=None)
        with (
            mock.patch.object(smoke, "validate_inputs", return_value=(
                Path("/app"), Path("/core"), Path("/fixture"), {"bundle_id": "org.example.RetroArch"})),
            mock.patch.object(smoke, "run_launch_probe", side_effect=[failed, ok]),
        ):
            result = smoke.run_diagnostics(args)
        self.assertEqual(result["finding"], "diagnostic-pid-record-failed")

    def test_g4in_03_pid_record_failure_skips_second_probe(self) -> None:
        failed = {"survived_window": None, "diagnostic": {"stage": "pid-record"}}
        ok = {"survived_window": True, "diagnostic": {"stage": "core-content-load"}}
        args = mock.Mock(timeout=1.0, child_pid_file=None)
        inputs = (Path("/app"), Path("/core"), Path("/fixture"), {"bundle_id": "org.example.RetroArch"})
        with (
            mock.patch.object(smoke, "validate_inputs", return_value=inputs),
            mock.patch.object(smoke, "run_launch_probe", side_effect=[failed, ok]) as launch,
        ):
            result = smoke.run_diagnostics(args)
        self.assertEqual(launch.call_count, 1)
        self.assertEqual(result["probes"]["core_content"],
                         {"probe": "core_content", "status": "not-run", "reason": "skipped-after-pid-record"})
        self.assertEqual(result["finding"], "diagnostic-pid-record-failed")
        # A normal first probe still runs the second.
        with (
            mock.patch.object(smoke, "validate_inputs", return_value=inputs),
            mock.patch.object(smoke, "run_launch_probe", side_effect=[ok, ok]) as launch,
        ):
            result = smoke.run_diagnostics(args)
        self.assertEqual(launch.call_count, 2)
        self.assertEqual(result["finding"], "both-launch-probes-survived")

    def test_launch_window_does_not_use_a_signal_mask(self) -> None:
        source = Path(smoke.__file__).read_text(encoding="utf-8")
        calls = [line for line in source.splitlines()
                 if "pthread_sigmask(" in line and not line.lstrip().startswith("#")]
        self.assertEqual(calls, [], "a blocked mask would be inherited by the frontend")


class LeaderSweepTest(unittest.TestCase):
    """GWR-05b: liveness checks do not reap, and the group is swept while the leader pins it."""

    def spawn(self, script: str) -> subprocess.Popen[bytes]:
        process = subprocess.Popen(["/bin/sh", "-c", script], stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, start_new_session=True)
        self.addCleanup(self.finish, process)
        return process

    def finish(self, process: subprocess.Popen[bytes]) -> None:
        self.kill_group(process.pid)
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
        if process.stdout is not None:
            process.stdout.close()

    @staticmethod
    def kill_group(pid: int) -> None:
        try:
            os.killpg(pid, signal.SIGKILL)
        except OSError:
            pass

    @staticmethod
    def gone(pid: int, timeout: float = 5.0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return True
            time.sleep(0.05)
        return False

    def test_frontend_exited_does_not_reap(self) -> None:
        process = self.spawn("exit 3")
        deadline = time.monotonic() + 5
        while not smoke.frontend_exited(process) and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(smoke.frontend_exited(process))
        self.assertIsNone(process.returncode, "the liveness check reaped the leader")
        self.assertEqual(smoke.reap_frontend(process, 2.0), 3)
        self.assertEqual(process.returncode, 3)

    def test_frontend_exited_is_false_for_a_running_leader(self) -> None:
        process = self.spawn("sleep 30")
        self.assertFalse(smoke.frontend_exited(process))

    def test_reap_frontend_returns_none_when_the_leader_outlives_the_timeout(self) -> None:
        process = self.spawn("sleep 30")
        self.assertIsNone(smoke.reap_frontend(process, 0.2))

    def test_reap_frontend_sweeps_the_group_of_an_exited_leader(self) -> None:
        process = self.spawn("sleep 60 </dev/null >/dev/null 2>&1 & echo $!; exit 0")
        helper = int(process.stdout.readline())  # type: ignore[union-attr]
        self.assertEqual(smoke.reap_frontend(process, 5.0), 0)
        self.assertTrue(self.gone(helper), "a helper in the frontend group outlived cleanup")

    def test_group_sweep_happens_before_the_leader_is_reaped(self) -> None:
        process = self.spawn("exit 0")
        seen: list[int | None] = []
        real_killpg = os.killpg

        def killpg(pgid: int, signum: int) -> None:
            seen.append(process.returncode)
            real_killpg(pgid, signum)

        with mock.patch.object(smoke.os, "killpg", side_effect=killpg):
            smoke.reap_frontend(process, 5.0)
        self.assertEqual(seen, [None], "killpg must run exactly once, while the leader is unreaped")

    def test_kill_launched_group_sweeps_an_exited_but_unreaped_leader(self) -> None:
        process = self.spawn("sleep 60 </dev/null >/dev/null 2>&1 & echo $!; exit 0")
        helper = int(process.stdout.readline())  # type: ignore[union-attr]
        deadline = time.monotonic() + 5
        while not smoke.frontend_exited(process) and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertIsNone(process.returncode)
        smoke.kill_launched_group(process)
        self.assertTrue(self.gone(helper), "the sweep skipped an exited but unreaped leader")
        self.assertIsNotNone(process.returncode)

    def test_kill_launched_group_never_signals_after_the_leader_is_reaped(self) -> None:
        process = self.spawn("exit 0")
        process.wait(timeout=5)
        with mock.patch.object(smoke.os, "killpg") as killpg:
            smoke.kill_launched_group(process)
        killpg.assert_not_called()

    def test_liveness_is_routed_through_the_non_reaping_helpers(self) -> None:
        source = Path(smoke.__file__).read_text(encoding="utf-8")
        direct = [line for line in source.splitlines()
                  if re.search(r"process\.(poll|wait)\(", line)]
        self.assertLessEqual(len(direct), 3, direct)
        self.assertIn("WNOWAIT", source)


class InputOnlyReplayTests(unittest.TestCase):
    def test_seed_consecutive_steps_follow_core_poll_before_audio_publication(self):
        # Derived oracle: the seed/reset/release caller's four consecutive
        # steps can expose the next audio row before the next last-key check.
        # Skipping the source-required core poll is the negative control: only
        # then does the predicted coalescing actually lose the second command.
        for omit_core_poll in (False, True):
            with self.subTest(omit_core_poll=omit_core_poll):
                clock = [0.0]
                masks = [64, 64, 64, 0]
                pending = []
                rows = []
                phase = ["pause-poll"]
                level = [False]
                old = [False]
                trace = []
                def poll():
                    level[0] = False
                    if pending:
                        pending.clear()
                        level[0] = True
                def read_log(_path):
                    trace.append((phase[0], len(rows), old[0]))
                    if phase[0] == "check":
                        trigger = level[0] and not old[0]
                        old[0] = level[0]
                        phase[0] = "core-poll" if trigger else "pause-poll"
                    elif phase[0] == "core-poll":
                        if not omit_core_poll:
                            poll()
                        phase[0] = "publish"
                    elif phase[0] == "publish":
                        rows.append(masks[len(rows)])
                        phase[0] = "check"
                    else:
                        poll()
                        phase[0] = "check"
                    return b"".join(
                        (f"[libretro INFO] glueyneo: MVS audio frame: {index} {mask} "
                         "202752 811 0 135168 0 0 0 1 1 0 0 0 1 1 128 7000\n").encode()
                        for index, mask in enumerate(rows, 1))
                with mock.patch.object(smoke, "read_frontend_log", side_effect=read_log), \
                        mock.patch.object(smoke, "frontend_exited", return_value=False), \
                        mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                        mock.patch.object(smoke.time, "sleep", side_effect=lambda seconds: clock.__setitem__(0, clock[0] + seconds)):
                    for index, mask in enumerate(masks):
                        pending.append("FRAMEADVANCE")
                        if omit_core_poll and index == 1:
                            with self.assertRaisesRegex(smoke.SmokeBlocked, "fixed boundary"):
                                smoke.wait_for_private_frontend_frame_rows(Path("owned.log"), object(), index + 1,
                                                                          min(120.0, clock[0] + 2.0))
                            break
                        result = smoke.wait_for_private_frontend_frame_rows(
                            Path("owned.log"), object(), index + 1, min(120.0, clock[0] + 2.0))
                        self.assertEqual(len(result), index + 1)
                        self.assertEqual(result[-1]["sampled_mask"], mask)
                    self.assertEqual(rows, masks[:1] if omit_core_poll else masks)
                    self.assertTrue(any(event[0] == "publish" and event[2] for event in trace),
                                    "the next command may be queued before the old last-key flag clears")

    def test_active_pause_query_uses_only_its_owned_reply_stream(self):
        process = mock.Mock(stdin=io.BytesIO())
        owner = smoke.OwnedActiveSceneInput(
            process, Path("core.log"), Path("reply.log"), Path("slot.replay0"),
            Path("slot.state"), deadline=123.0)
        reply = "GET_STATUS PAUSED model,crc32=0"
        with mock.patch.object(smoke, "read_frontend_log", return_value=b"previous") as read, \
                mock.patch.object(smoke, "frontend_exited", return_value=False), \
                mock.patch.object(smoke, "wait_for_frontend_stdin_reply", return_value=reply) as wait:
            self.assertEqual(owner.query("GET_STATUS"), reply)
        read.assert_called_once_with(Path("reply.log"))
        wait.assert_called_once_with(Path("reply.log"), command="GET_STATUS", previous_size=8,
                                     process=process, deadline=123.0)
        self.assertEqual(process.stdin.getvalue(), b"GET_STATUS\n")
        self.assertEqual(owner.log, Path("core.log"))
        self.assertTrue(owner.process_local)
        self.assertEqual(owner.requests, ["GET_STATUS"])
        self.assertEqual(owner.replies, [reply])

    def test_private_pause_uses_version_and_stable_exact_audio(self):
        for scenario in ("stable", "running", "partial", "empty", "exited", "expired",
                         "exit-after-reply", "late-reply"):
            with self.subTest(scenario=scenario):
                clock = [0.0]
                process = object()
                owner = mock.Mock(process=process, log=Path("owned.log"), deadline=1.0,
                                  process_local=True)
                collector = mock.Mock()
                # Sparse V remains constant for >0.25s despite ongoing core rows.
                collector.drain.return_value = [{"event_kind": "V", "successful_video_sequence": 32}]
                counts = [32]
                queries = []
                reads = []

                def query(command):
                    self.assertEqual(command, "VERSION")
                    queries.append(command)
                    clock[0] += 0.1
                    return "VERSION"

                owner.query.side_effect = query

                def snapshot(*_args):
                    if scenario == "partial":
                        raise smoke.SmokeBlocked(
                            "observations", "live audio frame snapshot exceeded its fixed boundary")
                    if scenario == "empty":
                        reads.append(1)
                        return []
                    reads.append(1)
                    if scenario == "running" and len(reads) <= 2:
                        counts[0] += 1
                    return [{"sequence": i, "sampled_mask": 0}
                            for i in range(1, counts[0] + 1)]

                if scenario == "expired":
                    clock[0] = 2.0
                elif scenario == "late-reply":
                    owner.deadline = 0.05
                with mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                        mock.patch.object(smoke.time, "sleep",
                                          side_effect=lambda seconds: clock.__setitem__(
                                              0, clock[0] + seconds)), \
                        mock.patch.object(smoke, "frontend_exited", side_effect=lambda _process: (
                            scenario == "exited" or
                            (scenario == "exit-after-reply" and bool(queries)))), \
                        mock.patch.object(smoke, "read_live_frontend_audio_frame_snapshot",
                                          side_effect=snapshot) as read:
                    if scenario in ("stable", "running"):
                        self.assertEqual(
                            smoke._wait_for_private_paused_mvs_frontend(owner, collector), 32)
                    else:
                        with self.assertRaises(smoke.SmokeBlocked):
                            smoke._wait_for_private_paused_mvs_frontend(owner, collector)
                if scenario in ("stable", "running"):
                    self.assertEqual(queries, ["VERSION"])
                    self.assertGreaterEqual(len(reads), 4 if scenario == "running" else 2)
                if scenario in ("exited", "expired"):
                    owner.query.assert_not_called()
                    read.assert_not_called()
                elif scenario in ("exit-after-reply", "late-reply"):
                    self.assertEqual(len(queries), 1)
                    read.assert_not_called()
                elif scenario == "empty":
                    self.assertEqual(queries, ["VERSION"])
                    self.assertGreaterEqual(len(reads), 2)

    def test_fresh_exporter_pause_advance_save_lifetime_preserves_frontend_cap(self):
        # Derived oracle: pinned RA69a4f runloop.c PAUSE renders cached video
        # (spending --max-frames), FRAMEADVANCE idle polls/sleeps without video,
        # and PAUSE_TOGGLE clears that special mode before HALT_REPLAY/SAVE_STATE.
        # Drive the real exporter, row waiters, pause waiter and save helper.
        # Only the external frontend/file callbacks are modeled; no app launches.
        for capture_sequence in (181, 182, 3433, 3434):
            scenarios = [(delay, "complete") for delay in (0.0, 6.0)]
            if capture_sequence in (181, 3433):
                scenarios += [(0.0, "async_release_suffix")]
            if capture_sequence in (181, 182):
                scenarios += [(6.0, "buffered_mirror")]
            if capture_sequence == 181:
                scenarios += [(6.0, tail) for tail in (
                    "unrelated", "incomplete_baseline", "incomplete_capture", "overshoot", "wrong_save",
                    "buffered_mirror_suffix", "incomplete_suffix_baseline", "incomplete_suffix_row",
                    "overshoot_suffix", "wrong_suffix_mask")]
            for observation_delay, tail_mode in scenarios:
                with self.subTest(capture=capture_sequence, delay=observation_delay, tail=tail_mode), \
                        tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary).resolve()
                    observed = root / "glueyneo_libretro_observed.dylib"
                    observed.write_bytes(b"synthetic observed pin")
                    observed_digest = smoke.sha256(observed)
                    prefix = [0] * capture_sequence
                    prefix[8:11] = [64, 64, 0]
                    context = {"content": "synthetic.gnmv", "capture_frame": capture_sequence - 1,
                               "masks": [*prefix, 64, 0, 128, 0]}
                    private_mem = RetroArchStateContainerTests._mvs_state((1, 2, 3, 4, 5, 6))
                    startup_mem = RetroArchStateContainerTests._mvs_state((7, 8, 9, 10, 11, 12))
                    identity = {"core_sha256": "c" * 64}
                    owners = []
                    clock = [0.0]
                    audio_reads = []
                    exporter_readers = []
                    through_suffix = "suffix" in tail_mode
                    asynchronous = tail_mode == "async_release_suffix"
                    future_masks = context["masks"][capture_sequence:]

                    class Frontend(smoke.OwnedContinuationFrontend):
                        def __init__(self, args, **kwargs):
                            super().__init__(args, **kwargs)
                            owners.append(self)
                            self.process = self
                            self.pid = 731
                            self.returncode = None
                            self.stdin = self
                            self.closed = False
                            self.deadline = 120.0
                            self.config_digest = "a" * 64
                            self.rows = []
                            self.video_frames = 0
                            self.paused = False
                            self.special_pause = False
                            self.replay = True
                            self.saved_at = None
                            self.save_history = []
                            self.commands = []
                            self.delayed = False
                            self.is_importer = len(owners) == 2
                            self.suffix_started = False
                            self.suffix_base = 1
                            self.pending_payloads = []
                            self.command_frameadvance = False
                            self.old_frameadvance = False
                            self.phase = "check"
                            self.lifecycle = []

                        def start(self):
                            self.core_frame()

                        def ready(self, _invocation):
                            return {}

                        def core_frame(self):
                            sequence = len(self.rows) + 1
                            mask = prefix[sequence - 1] if self.replay else 0
                            if self.is_importer:
                                mask = future_masks[sequence - self.suffix_base - 1] if self.suffix_started else 0
                                if tail_mode == "wrong_suffix_mask" and self.suffix_started:
                                    mask ^= 64
                            self.rows.append({"sequence": sequence, "sampled_mask": mask})
                            self.video_frames += 1

                        def idle(self, seconds):
                            if tail_mode != "complete" and not asynchronous:
                                seconds = max(seconds, 1.0)  # Bounded simulated deadline, no real sleep.
                            clock[0] += seconds
                            if self.paused and not self.special_pause:
                                # Six seconds of ordinary 60Hz redraws exhaust
                                # the original 180-frame lead without guest work.
                                self.video_frames += int(seconds * 60)
                            if self.video_frames >= self.frame_limit:
                                self.returncode = 0

                        def write(self, payload):
                            if asynchronous:
                                # Pipe delivery cannot synchronously publish a
                                # core row. Poll/check/core/row are separate.
                                self.pending_payloads.append(payload)
                                return len(payload)
                            return self.apply_commands(payload)

                        def apply_commands(self, payload):
                            for command in payload.decode("ascii").splitlines():
                                self.commands.append(command)
                                if command == "PAUSE_TOGGLE":
                                    self.paused = not self.paused
                                    self.special_pause = False
                                elif command == "FRAMEADVANCE":
                                    self.paused = self.special_pause = True
                                    self.core_frame()
                                    if tail_mode == "overshoot" or (
                                            self.is_importer and tail_mode == "overshoot_suffix"):
                                        self.core_frame()
                                elif command == "PLAY_REPLAY_SLOT 0":
                                    self.suffix_started = True
                                    self.suffix_base = len(self.rows)
                                elif not self.special_pause and command == "HALT_REPLAY":
                                    self.replay = False
                                elif not self.special_pause and command == "SAVE_STATE":
                                    self.saved_at = len(self.rows)
                                    self.save_history.append(self.saved_at)
                            # One stdin poll handles the atomic save sequence
                            # before the following core_run. The fail sentinel
                            # must therefore be replaced by one neutral sample.
                            if not self.paused and self.saved_at is not None and not self.is_importer:
                                self.core_frame()
                            return len(payload)

                        def poll_commands(self):
                            # Pinned input_driver.c6421 clears before poll;
                            # command.c302 reads/drains before parsing/replies.
                            self.command_frameadvance = False
                            pending, self.pending_payloads = self.pending_payloads, []
                            for payload in pending:
                                for command in payload.decode("ascii").splitlines():
                                    if command == "FRAMEADVANCE":
                                        self.commands.append(command)
                                        self.command_frameadvance = True
                                    else:
                                        self.apply_commands((command + "\n").encode("ascii"))

                        def progress(self):
                            if not asynchronous:
                                return
                            self.lifecycle.append((self.phase, len(self.rows), self.old_frameadvance))
                            if self.phase == "check":
                                # runloop.c5644 collects prior polled flags,
                                # 6583-6602 computes edge and updates last-key.
                                trigger = self.command_frameadvance and not self.old_frameadvance
                                self.old_frameadvance = self.command_frameadvance
                                if trigger:
                                    self.paused = self.special_pause = True
                                self.phase = "core-poll" if trigger or not self.paused else "pause-poll"
                            elif self.phase == "core-poll":
                                self.poll_commands()
                                self.phase = "publish"
                            elif self.phase == "publish":
                                # Core input poll is BEFORE log publication
                                # (libretro_core.c1318/1459), never after it.
                                self.core_frame()
                                self.phase = "check"
                            else:
                                self.poll_commands()
                                self.phase = "check"

                        def flush(self):
                            pass

                        def quit(self, _timeout):
                            if through_suffix and not self.is_importer:
                                self.returncode = 0
                                return 0
                            if self.is_importer:
                                # Full raw decoding now follows positive death;
                                # this protocol-only model stops at that boundary.
                                raise RuntimeError("offline exact suffix completed")
                            raise RuntimeError("offline exact exporter completed")

                        def query(self, command):
                            self.send(command)
                            while self.pending_payloads:
                                self.progress()
                            return (f"GET_STATUS {'PAUSED' if self.paused else 'PLAYING'} model,crc32=0"
                                    if command == "GET_STATUS" else command)

                        def cleanup(self):
                            pass

                    class Collector:
                        def __init__(self, _process, _log, invocation):
                            self.invocation_id = invocation
                            self.process = None
                            self.owner = owners[-1]

                        def drain(self):
                            owner = self.owner
                            owner.progress()
                            if owner.returncode is not None:
                                raise smoke.SmokeBlocked("observations", "frontend exited before capture evidence")
                            return [{"event_kind": "V", "sampled_mask": owner.rows[-1]["sampled_mask"],
                                     "successful_video_sequence": len(owner.rows)}]

                    def read_log(path, **_kwargs):
                        owner = next(item for item in owners if path in (item.log, item.process_log))
                        if owner.returncode is None:
                            owner.progress()
                        # Advance the running prefix to the existing checkpoint.
                        checkpoint = max(1, capture_sequence - smoke.PROCESS_LOCAL_PAUSE_LEAD_FRAMES)
                        while not owner.is_importer and not owner.paused and len(owner.rows) < checkpoint:
                            owner.core_frame()
                        encoded = b"".join(
                            (f"[INFO] [Audio] pending frontend message\n"
                             f"[libretro INFO] glueyneo: MVS audio frame: "
                             f"{row['sequence']} {row['sampled_mask']} 202752 811 0 "
                             "135168 0 0 0 1 1 0 0 0 1 1 128 7000\n").encode()
                            for row in owner.rows)
                        if owner.paused and (owner.saved_at is None or owner.is_importer):
                            if owner.is_importer and (
                                    tail_mode == "incomplete_suffix_baseline" or
                                    (tail_mode == "incomplete_suffix_row" and owner.suffix_started
                                     and len(owner.rows) > 1)):
                                return encoded[:-8]
                            if tail_mode in ("buffered_mirror", "buffered_mirror_suffix"):
                                # RA69a4f verbosity.c flushes owned fp after
                                # vfprintf, but its macOS printf mirror has no
                                # flush. No new guest callback is available to
                                # complete that mirror while special-paused.
                                self.assertIn(path, (owner.log, owner.process_log))
                                return encoded[:-8] if path == owner.process_log else encoded
                            if tail_mode == "incomplete_baseline" or (
                                    tail_mode == "incomplete_capture" and
                                    len(owner.rows) == capture_sequence):
                                return encoded[:-8]
                            return encoded + b"[INFO] [Audio] pending frontend message"
                        return encoded

                    def snapshot(*args):
                        audio_reads.append((args[0], args[1].log))
                        rows = original_snapshot(*args)
                        owner = owners[0]
                        if not owner.delayed:
                            owner.delayed = True
                            owner.idle(observation_delay)
                        return rows

                    def save_records(_encoded):
                        owner = owners[-1]
                        return [("S", (1, count + int(tail_mode == "wrong_save")))
                                for count in owner.save_history]

                    def wait_save_records(*_args, **_kwargs):
                        if asynchronous and _args[1] == "S":
                            for _ in range(8):
                                if len(owners[-1].save_history) >= _args[2]:
                                    break
                                owners[-1].progress()
                        return save_records(b"")

                    def read_state(*_args):
                        return {"container": b"rastate",
                                "mem": startup_mem if owners[-1].is_importer else private_mem,
                                "container_sha256": "b" * 64, "mem_sha256": "c" * 64}

                    original_snapshot = smoke.read_live_frontend_audio_frame_snapshot
                    original_row_wait = smoke.wait_for_private_frontend_frame_rows

                    def wait_rows(*args, **kwargs):
                        audio_reads.append((args[0], args[1].log))
                        if args[1] is owners[0]:
                            exporter_readers.append(kwargs.get("frame_reader"))
                        return original_row_wait(*args, **kwargs)

                    with contextlib.ExitStack() as stack:
                        for name, value in (
                                ("_private_state_scene", context),
                                ("_continuation_identity", (
                                    Path("retroarch"), Path("core"), Path("game.gnmv"),
                                    observed, identity,
                                    observed_digest, "e" * 64, "f" * 64)),
                                ("_validate_private_state_content_binding", None),
                                ("refuse_stacked_launch", None),
                                ("effective_frontend_configuration_sha256", "a" * 64),
                                ("_read_owned_process_start", "owned-start"),
                                ("sampled_mvs_masks", prefix),
                                ("extract_rastate_mem", private_mem),
                                ("invoke_independent_reset_prefix_state", {"state": private_mem}),
                                ("_invoke_independent_neutral_tail", private_mem)):
                            stack.enter_context(mock.patch.object(smoke, name, return_value=value))
                        stack.enter_context(mock.patch.object(smoke, "OwnedContinuationFrontend", Frontend))
                        stack.enter_context(mock.patch.object(smoke, "_wait_for_private_rastate", side_effect=read_state))
                        stack.enter_context(mock.patch.object(smoke, "MVSObservationCollector", Collector))
                        stack.enter_context(mock.patch.object(smoke, "read_frontend_log", side_effect=read_log))
                        stack.enter_context(mock.patch.object(smoke, "_frontend_frame_log_identity", return_value=(1, 1)))
                        stack.enter_context(mock.patch.object(smoke, "continuation_marker_records", side_effect=save_records))
                        stack.enter_context(mock.patch.object(
                            smoke, "_wait_continuation_event_count", side_effect=wait_save_records))
                        stack.enter_context(mock.patch.object(
                            smoke, "frontend_exited", side_effect=lambda process: process.returncode is not None))
                        stack.enter_context(mock.patch.object(
                            smoke, "read_live_frontend_audio_frame_snapshot", side_effect=snapshot))
                        stack.enter_context(mock.patch.object(
                            smoke, "wait_for_private_frontend_frame_rows", side_effect=wait_rows))
                        stack.enter_context(mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]))
                        stack.enter_context(mock.patch.object(smoke.time, "sleep", side_effect=lambda seconds: owners[0].idle(seconds)))
                        if through_suffix:
                            for name, value in (
                                    ("running_retroarch_pids", set()),
                                    ("_wait_continuation_restore_boundary",
                                     {"executed_cycles": 202752,
                                      "completed_frames": 2,
                                      "payload_bytes": len(private_mem),
                                      "successful_video_sequence": 1,
                                      "restore_channel": "owned-logfile",
                                      "channel_identity": (1, 1),
                                      "pre_pause_video": {"successful_video_sequence": 1}}),
                                    ("wait_for_continuation_restore_states", [private_mem]),
                                    ("completed_continuation_frame_count", 0),
                                    ("wait_for_continuation_frame", None)):
                                stack.enter_context(mock.patch.object(smoke, name, return_value=value))
                            stack.enter_context(mock.patch.object(
                                smoke, "_wait_mvs_event",
                                side_effect=AssertionError(
                                    "the paused importer must not wait for a post-restore video")))
                            decode = stack.enter_context(mock.patch.object(
                                smoke, "parse_continuation_observations",
                                side_effect=AssertionError("full raw decoding preceded importer death")))
                        rejection = {
                            "incomplete_baseline": "fixed boundary",
                            "incomplete_capture": "fixed boundary",
                            "overshoot": "FRAMEADVANCE diverged",
                            "wrong_save": "exact neutral replay boundary",
                            "incomplete_suffix_baseline": "fixed boundary",
                            "incomplete_suffix_row": "fixed boundary",
                            "overshoot_suffix": "outside the fixed schedule",
                            "wrong_suffix_mask": "outside the fixed schedule",
                        }.get(tail_mode)
                        expected_error = smoke.SmokeBlocked if rejection else RuntimeError
                        with self.assertRaisesRegex(expected_error, rejection or (
                                "offline exact suffix completed" if through_suffix else "offline exact exporter completed")):
                            smoke._run_private_state_transaction(
                                argparse.Namespace(witness=Path("witness"), timeout=120), root,
                                {"invocation_id": "a" * 24},
                                production_control={"frontend_unloaded": True, "identity": identity})

                    owner = owners[0]
                    if rejection:
                        if tail_mode != "wrong_save" and not through_suffix:
                            self.assertIsNone(owner.saved_at, "incomplete/overshooting rows must never reach save")
                        if through_suffix:
                            expected_steps = 0 if tail_mode == "incomplete_suffix_baseline" else 1
                            self.assertEqual(owners[1].commands.count("FRAMEADVANCE"), expected_steps,
                                             "rejected suffix evidence must not cause blind extra steps")
                        continue
                    self.assertTrue(audio_reads)
                    self.assertTrue(exporter_readers)
                    self.assertTrue(all(isinstance(reader, smoke.PrivateFrontendFrameRows)
                                        and reader is exporter_readers[0] for reader in exporter_readers),
                                    "the exporter must reuse one invocation-local validated prefix")
                    self.assertTrue(all(actual == owned for actual, owned in audio_reads),
                                    "every exact audio count must share the owned MVS logfile")
                    if through_suffix:
                        importer = owners[1]
                        self.assertEqual([row["sampled_mask"] for row in importer.rows],
                                         [0] * importer.suffix_base + future_masks)
                        self.assertEqual(importer.commands.count("FRAMEADVANCE"), 4)
                        self.assertEqual(importer.frame_limit,
                                         smoke.CONTINUATION_IMPORT_FRAME_CEILING)
                        self.assertEqual(importer.deadline, 120.0)
                        self.assertEqual(importer.save_history,
                                         [importer.suffix_base, importer.suffix_base + 4])
                        self.assertEqual([command for command in importer.commands
                                          if command != "GET_STATUS"][-3:],
                                         ["PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE"])
                        decode.assert_not_called()
                    self.assertEqual(owner.saved_at, capture_sequence)
                    self.assertEqual([row["sampled_mask"] for row in owner.rows], [*prefix, 0])
                    self.assertFalse(owner.replay)
                    if asynchronous:
                        for item in owners:
                            self.assertGreater(sum(event[0] == "pause-poll" for event in item.lifecycle), 1)
                            self.assertGreater(sum(event[0] == "core-poll" for event in item.lifecycle), 1)
                    self.assertEqual([command for command in owner.commands if command != "GET_STATUS"][-3:],
                                     ["PAUSE_TOGGLE", "HALT_REPLAY", "SAVE_STATE"])
                    self.assertLess(owner.video_frames, owner.frame_limit)
                    self.assertEqual(owner.frame_limit, capture_sequence + 180)
                    for session in owners:
                        self.assertTrue(session.catalog_required)
                        self.assertEqual(session.observed_core, observed)
                        self.assertEqual(smoke._validate_private_continuation_catalog(
                            session.config, observed_digest).read_bytes(), observed.read_bytes())
                    self.assertEqual(owner.deadline, 120.0)
                    self.assertLess(clock[0], owner.deadline)
                    # Preserve the exact prefix plus hostile (non-neutral)
                    # sentinel; successful halt must prevent its consumption.
                    archived = list(owner.config.parent.rglob("*.halted"))
                    self.assertEqual(len(archived), 1)
                    self.assertEqual(archived[0].read_bytes(), smoke.mvs_input_replay_bytes(
                        [*prefix, 32], dense_ranges=[(capture_sequence, capture_sequence + 1)],
                        force_two_ports=True))
                    if through_suffix:
                        suffix_archived = list(importer.config.parent.rglob("*.halted"))
                        self.assertEqual(len(suffix_archived), 1)
                        self.assertEqual(suffix_archived[0].read_bytes(), smoke.mvs_input_replay_bytes(
                            [0, *future_masks, 32], dense_from=1, dense_until=len(future_masks) + 2,
                            force_two_ports=True))

    def test_fresh_exporter_wires_bounded_capture_observations_for_long_prefix(self):
        # Exercise the real transaction and writer, stopping at the launch seam.
        # No frontend process or native witness is started by this test.
        schedules = [(length, None) for length in
                     (2, 1023, 1024, 1025, 3432, 3433, 3434)]
        schedules += [(3433, policy) for policy in
                      ("restore-history", "preserve-current")]
        for capture_sequence, policy in schedules:
            with self.subTest(capture_sequence=capture_sequence, policy=policy), \
                    tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary).resolve()
                observed = root / "glueyneo_libretro_observed.dylib"
                observed.write_bytes(b"synthetic observed pin")
                observed_digest = smoke.sha256(observed)
                prefix = [0] * capture_sequence
                for first, last, mask in (
                        (2, 9, 1), (610, 619, 2), (1000, 1009, 64),
                        (1500, 1509, 128), (2000, 2009, 1 << 10),
                        (3000, 3009, (1 << 19) | 64), (3300, 3309, 32)):
                    for sequence in range(first, min(last, capture_sequence - 1) + 1):
                        prefix[sequence - 1] = mask
                expected_masks = [*prefix, 32]
                context = {"capture_frame": capture_sequence - 1,
                           "masks": [*prefix, 64, 0, 128, 0]}
                identity = {"core_sha256": "c" * 64}
                owner = mock.Mock(process=None)
                owner.start.side_effect = RuntimeError("offline exporter launch seam")
                with contextlib.ExitStack() as stack:
                    for name, value in (
                            ("_private_state_scene", context),
                            ("_continuation_identity", (
                                Path("retroarch"), Path("core"), Path("game.gnmv"),
                                observed, identity,
                                observed_digest, "e" * 64, "f" * 64)),
                            ("_validate_private_state_content_binding", None),
                            ("refuse_stacked_launch", None),
                            ("effective_frontend_configuration_sha256", "a" * 64),
                            ("_prepare_private_policy_public_writer", {}),
                            ("_run_private_policy_public_writer", {"state_mem": b"synthetic"})):
                        stack.enter_context(mock.patch.object(smoke, name, return_value=value))
                    owner_factory = stack.enter_context(mock.patch.object(
                        smoke, "OwnedContinuationFrontend", return_value=owner))
                    with self.assertRaisesRegex(RuntimeError, "offline exporter launch seam"):
                        smoke._run_private_state_transaction(
                            argparse.Namespace(witness=Path("witness")), root,
                            {"invocation_id": "a" * 24}, sram_policy=policy,
                            production_control={"frontend_unloaded": True,
                                                "identity": identity})
                owner.start.assert_called_once_with()
                owner.cleanup.assert_called_once_with()
                self.assertTrue(owner_factory.call_args.kwargs["catalog_required"])
                self.assertEqual(smoke._validate_private_continuation_catalog(
                    owner_factory.call_args.kwargs["config"], observed_digest).read_bytes(), observed.read_bytes())
                replay_paths = list(root.rglob("*.replay0"))
                self.assertEqual(len(replay_paths), 1)
                encoded = replay_paths[0].read_bytes()
                self.assertEqual(len(encoded), 40 + 260 * (len(expected_masks) - 1))
                dense_sequences = []
                decoded_masks = [0]
                mapping = {0: 64, 1: 256, 2: 1, 3: 2, 4: 4,
                           5: 8, 6: 16, 7: 32, 8: 128, 9: 512}
                for sequence in range(2, len(expected_masks) + 1):
                    block = encoded[40 + (sequence - 2) * 260:
                                    40 + (sequence - 1) * 260]
                    self.assertEqual(block[:3], b"\0\x20\0")
                    self.assertEqual(block[-1:], b"f")
                    sampled = 0
                    for port in range(2):
                        for identifier in range(16):
                            event = struct.unpack_from(
                                "<BBBBHh", block, 3 + (port * 16 + identifier) * 8)
                            self.assertEqual(event[:5], (port, 1, 0, 0, identifier))
                            value = event[-1]
                            self.assertIn(value, (0, 1))
                            if port == 0 and identifier == 14:
                                if value:
                                    dense_sequences.append(sequence)
                            elif identifier in mapping:
                                sampled |= (mapping[identifier] << (10 * port)) * value
                            else:
                                self.assertEqual(value, 0)
                    decoded_masks.append(sampled)
                self.assertEqual(decoded_masks, expected_masks)
                # Independent core contract: each transition can emit S plus
                # three V rows; periodic video every 32 frames; B and R/P
                # (including their V) add at most five records. Overcounting
                # overlaps gives a safe bound, including the fail sentinel.
                transitions = 1 + sum(left != right for left, right in
                                      zip(expected_masks, expected_masks[1:]))
                record_bound = (len(dense_sequences) + len(expected_masks) // 32 +
                                transitions * 4 + 5)
                self.assertLess(record_bound, smoke.MVS_OBSERVATION_LIMIT)
                self.assertEqual(dense_sequences,
                                 [capture_sequence, capture_sequence + 1])

    def test_process_local_startup_and_frozen_active_replays_fit_private_byte_limit(self):
        startup_masks = getattr(smoke, "compile_process_local_startup_hold_masks", None)
        self.assertTrue(
            callable(startup_masks),
            "the process-local boot needs bounded held Coin/Start programs",
        )

        coin = startup_masks(1, 3600)
        start = startup_masks(2, 3600)
        self.assertEqual(coin, [0, *([1] * 3600)])
        self.assertEqual(start, [0, *([2] * 3600)])

        events = [(3001, 0x40), (3011, 0)]
        active = smoke.compile_active_scene_callback_masks(events, 3600)
        self.assertEqual(active, [0] * 3002 + [0x40] * 10 + [0] * 589)
        active_ranges = smoke._process_local_active_dense_ranges(events, [], 3600)
        self.assertEqual(active_ranges[-1], (3601, 3601))

        schedules = (
            ("coin", coin, [(2, 12)]),
            ("start", start, [(2, 2)]),
            ("active", active, active_ranges),
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name, masks, dense_ranges in schedules:
                with self.subTest(name=name):
                    path = root / f"{name}.bsv"
                    result = smoke.write_private_bsv_replay(
                        path, masks, dense_ranges=dense_ranges)
                    encoded = smoke.read_private_regular_file(
                        path, smoke.PROCESS_LOCAL_REPLAY_MAX_BYTES)
                    self.assertLessEqual(len(encoded), smoke.PROCESS_LOCAL_REPLAY_MAX_BYTES)
                    self.assertEqual(result["bytes"], len(encoded))
                    self.assertEqual(result["callback_sample_count"], len(masks) - 1)
                    self.assertEqual(
                        encoded,
                        smoke.mvs_input_replay_bytes(
                            masks, dense_ranges=dense_ranges, force_two_ports=True),
                    )

            active_bytes = (root / "active.bsv").read_bytes()

            def l3(sequence):
                offset = 40 + (sequence - 2) * 260 + 3 + 14 * 8
                return struct.unpack_from("<BBBBHh", active_bytes, offset)[-1]

            self.assertEqual([l3(sequence) for sequence in (3000, 3001, 3003, 3005, 3006)],
                             [0, 1, 1, 1, 0])
            self.assertEqual([l3(sequence) for sequence in (3600, 3601)], [0, 1])

    def test_frozen_visual_windows_and_terminal_fit_observation_budget(self):
        events = [(3001, 0x40), (3011, 0), (3488, 0x40), (3530, 0)]
        captures = [3470, 3478, 3486, 3496, 3526, 3590]
        ranges = smoke._process_local_active_dense_ranges(events, captures, 3600)
        dense_active_rows = sum(last - first + 1 for first, last in ranges)
        self.assertEqual(dense_active_rows, 181)
        self.assertEqual(ranges[-1][1], 3601)
        self.assertEqual(
            sum(last - first + 1 for first, last in
                smoke._process_local_active_dense_ranges(events, [], 3600)), 21)

        # The production frontend command caps one owned process at 8,192
        # frames. Capture windows cover 171 rows; four five-row event windows
        # and a terminal row are added independently as a conservative bound.
        # Then bound periodic, startup, and per-transition records separately.
        periodic_video_rows = 8192 // 32
        dense_active_upper_bound = 171 + 4 * 5 + 1
        startup_dense_rows = (12 - 2 + 1) + 1
        input_transitions = 9  # initial neutral, four startup, four active
        worst_records = (periodic_video_rows + dense_active_upper_bound + startup_dense_rows +
                         input_transitions * 4 + 2 + 2 + 1)
        self.assertEqual(worst_records, 501)
        self.assertLess(worst_records, smoke.MVS_OBSERVATION_LIMIT)
        self.assertLess(worst_records * 90, smoke.MVS_OBSERVATION_LOG_LIMIT)

    def test_sample_history_can_be_complete_while_video_callback_is_sparse(self):
        invocation = "b" * 32
        text = (
            "glueyneo: mvs B 0 0 0 0\n"
            "glueyneo: mvs S 1 0 0 0\n"
            "glueyneo: mvs V 1 0 1 100\n"
            "glueyneo: mvs S 3 32 1 100\n"
            "glueyneo: mvs V 3 32 2 200\n")
        records = smoke.parse_mvs_input_observations(text, invocation_id=invocation)
        with self.assertRaisesRegex(smoke.SmokeBlocked, "incomplete replay input history"):
            smoke.sampled_mvs_masks(
                {"observations": records, "invocation_id": invocation}, 3)
        self.assertEqual(smoke.sampled_mvs_masks(
            {"observations": records, "invocation_id": invocation}, 3,
            require_video_through_frame=False), [0, 0, 32])

    def test_bsv1_encodes_full_twenty_bit_mvs_masks_on_both_ports(self):
        masks = [0, (1 << 5) | (1 << 10) | (1 << 16), 1 << 11, 0]
        try:
            encoded = smoke.mvs_input_replay_bytes(
                masks, dense_from=1, dense_until=4)
        except smoke.SmokeBlocked as error:
            self.fail(f"the input-only replay must encode both MVS ports: {error}")

        self.assertEqual(struct.unpack('<10I', encoded[:40]), (0x42535632,1,0,0,0,0,0,0,0,0))
        self.assertEqual(len(encoded), 40 + 260 * (len(masks) - 1))
        mapping = {0:64, 1:256, 2:1, 3:2, 4:4, 5:8, 6:16, 7:32, 8:128, 9:512}
        for frame, mask in enumerate(masks[1:], 2):
            block = encoded[40 + (frame-2)*260:40+(frame-1)*260]
            self.assertEqual(block[:3], b'\0\x20\0')
            self.assertEqual(block[-1:], b'f')
            for port in range(2):
                port_mask = (mask >> (10 * port)) & 0x3ff
                for identifier in range(16):
                    event = struct.unpack_from(
                        '<BBBBHh', block, 3 + (port * 16 + identifier) * 8)
                    event_port, device, index, padding, key, value = event
                    self.assertEqual((event_port, device, index, padding, key),
                                     (port, 1, 0, 0, identifier))
                    expected = (int(1 <= frame <= 4) if key == 14 and port == 0
                                else int(bool(port_mask & mapping.get(key, 0))))
                    self.assertEqual(value, expected, (frame, port, key))

        for invalid in ((1 << 20), -1, True):
            with self.subTest(invalid=invalid), self.assertRaises(smoke.SmokeBlocked):
                smoke.mvs_input_replay_bytes(
                    [0, invalid], dense_from=1, dense_until=1)

    def test_bsv1_slot_replay_consumes_exact_suffix_and_releases_both_ports(self):
        masks = [0x20, 0, 0x40, 0]
        encoded = smoke.mvs_input_replay_bytes(
            masks, dense_from=1, dense_until=len(masks),
            include_first_frame=True, force_two_ports=True)
        self.assertEqual(len(encoded), 40 + 260 * 4)
        for frame, mask in enumerate(masks, 1):
            block = encoded[40 + (frame - 1) * 260:40 + frame * 260]
            self.assertEqual(block[:3], b'\0\x20\0')
            for port in range(2):
                for identifier in range(16):
                    event = struct.unpack_from(
                        '<BBBBHh', block, 3 + (port * 16 + identifier) * 8)
                    self.assertEqual(event[:4], (port, 1, 0, 0))
                    expected = int(bool(((mask >> (10 * port)) & 0x3ff) &
                                        {0:64, 1:256, 2:1, 3:2, 4:4, 5:8,
                                         6:16, 7:32, 8:128, 9:512}.get(identifier, 0)))
                    if identifier == 14 and port == 0:
                        expected = 1
                    self.assertEqual(event[-1], expected, (frame, port, identifier))

    def test_bsv1_zero_state_keyed_masks_cover_all_queries_and_bounds(self):
        masks = [0, *[1 << bit for bit in range(10)], 1023, 0]
        encoded = smoke.mvs_input_replay_bytes(masks, dense_from=3, dense_until=8)
        self.assertEqual(struct.unpack('<10I', encoded[:40]), (0x42535632,1,0,0,0,0,0,0,0,0))
        self.assertEqual(len(encoded), 40 + 132 * (len(masks)-1))
        mapping = {0:64, 1:256, 2:1, 3:2, 4:4, 5:8, 6:16, 7:32, 8:128, 9:512}
        for frame, mask in enumerate(masks[1:], 2):
            block = encoded[40 + (frame-2)*132:40+(frame-1)*132]
            self.assertEqual(block[:3], b'\0\x10\0')
            self.assertEqual(block[-1:], b'f')
            for identifier in range(16):
                port, device, index, padding, key, value = struct.unpack_from('<BBBBHh', block, 3+identifier*8)
                self.assertEqual((port,device,index,padding,key), (0,1,0,0,identifier))
                expected = int(3 <= frame <= 8) if key == 14 else int(bool(mask & mapping.get(key,0)))
                self.assertEqual(value, expected, (frame,key))
        for bad in ([], [0], [True], [-1], [1024], [1,0], [0]*8193):
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.mvs_input_replay_bytes(bad, dense_from=1, dense_until=1)
        for lo, hi in ((0,1),(1,0),(2,1),(1,14),(True,1)):
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.mvs_input_replay_bytes(masks, dense_from=lo, dense_until=hi)
        self.assertEqual(len(smoke.mvs_input_replay_bytes([0]*8192,dense_from=1,dense_until=8192)),40+132*8191)

    def test_bsv1_supports_separate_bounded_dense_observation_windows(self):
        masks = [0] * 20
        encoded = smoke.mvs_input_replay_bytes(masks, dense_ranges=[(3, 4), (10, 12)])
        for frame in range(2, len(masks) + 1):
            block = encoded[40 + (frame-2)*132:40 + (frame-1)*132]
            observation = struct.unpack_from('<BBBBHh', block, 3 + 14*8)
            self.assertEqual(observation[-1], int(frame in (3, 4, 10, 11, 12)), frame)
        for ranges in ([], [(3, 4), (4, 5)], [(5, 4)], [(0, 1)], [(1, 21)]):
            with self.subTest(ranges=ranges), self.assertRaises(smoke.SmokeBlocked):
                smoke.mvs_input_replay_bytes(masks, dense_ranges=ranges)

    def test_replay_event_video_requires_exact_source_sample_and_role_mask(self):
        matcher = getattr(smoke, "_matching_replay_event_video", None)
        self.assertTrue(callable(matcher), "replay event matching must bind an exact sample")
        event = dict(target_frame=3488, mask=0, sample_sequence=4418,
                     successful_video_sequence=4418)
        records = [
            dict(event_kind="V", sample_sequence=4388, sampled_mask=0,
                 successful_video_sequence=4388),
            dict(event_kind="V", sample_sequence=4418, sampled_mask=0,
                 successful_video_sequence=4418),
        ]
        self.assertEqual(matcher(records, event, lower=4388, upper=4452), records[1])
        for bad_event in (dict(event, mask=64), dict(event, sample_sequence=4419),
                          dict(event, successful_video_sequence=4453)):
            self.assertIsNone(matcher(records, bad_event, lower=4388, upper=4452))

    def test_replay_dense_windows_stay_near_each_event_and_visual_capture(self):
        ranges = smoke._bounded_replay_dense_ranges(
            [dict(successful_video_sequence=value) for value in (105, 500, 505)],
            origin=100, replay_length=1000, capture_frames=[100])
        self.assertEqual(ranges, [(103, 107), (160, 232), (498, 507)])


class LiveAudioFrameSnapshotTests(unittest.TestCase):
    def test_incremental_target_wait_detaches_all_rows_only_once_at_target(self):
        # Specified oracle: below-target polls validate bytes/counts without
        # copying history; the target return includes overshoot and is detached.
        copies = []

        class CopyObservedRows(list):
            def __iter__(self):
                copies.append(len(self))
                if self:
                    self_test.assertGreaterEqual(len(self), 2,
                                                 "below-target polls must not copy validated history")
                return super().__iter__()

        self_test = self
        third = self.SECOND.replace(b"frame: 2 ", b"frame: 3 ", 1)
        fourth = self.SECOND.replace(b"frame: 2 ", b"frame: 4 ", 1)
        snapshots = [b"", self.FIRST, self.FIRST + self.SECOND[:-8],
                     self.FIRST + self.SECOND + third + fourth[:-8]]
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "core.log"
            path.write_bytes(snapshots.pop(0))
            reader = smoke.PrivateFrontendFrameRows(path)
            reader.rows = CopyObservedRows()
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", return_value=0.0), \
                    mock.patch.object(smoke.time, "sleep", side_effect=lambda _s: path.write_bytes(snapshots.pop(0))), \
                    mock.patch.object(smoke, "read_frontend_log", wraps=smoke.read_frontend_log) as read:
                rows = smoke.wait_for_private_frontend_frame_rows(
                    path, mock.Mock(), 2, 1.0, frame_reader=reader)
            self.assertEqual(read.call_count, 4, "every poll must read and validate actual bytes")
            self.assertEqual(copies, [3], "copy all complete rows once, without slicing overshoot")
            self.assertEqual([row["sequence"] for row in rows], [1, 2, 3])
            self.assertEqual(rows, smoke.parse_frontend_audio_frame_records(
                self.FIRST + self.SECOND + third))
            rows[0]["sampled_mask"] = 99
            rows[0]["chip"]["chip_clocks"] = 99
            rows.pop()
            _, later, pending = reader.read(path)
            self.assertEqual([row["sequence"] for row in later], [1, 2, 3])
            self.assertEqual(later[0]["sampled_mask"], 0)
            self.assertEqual(later[0]["chip"]["chip_clocks"], 135168)
            self.assertTrue(pending)

    def test_incremental_rows_validate_only_appended_complete_lines(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "core.log"
            reader = smoke.PrivateFrontendFrameRows(path)
            path.write_bytes(self.FIRST + self.SECOND[:-8])
            original = smoke.parse_live_frontend_audio_frame_snapshot
            with mock.patch.object(smoke, "parse_live_frontend_audio_frame_snapshot", wraps=original) as parse:
                _, rows, pending = reader.read(path)
                self.assertEqual([row["sequence"] for row in rows], [1])
                self.assertTrue(pending)
                # Returned objects cannot mutate previously validated evidence.
                rows[0]["sampled_mask"] = 99
                rows[0]["chip"]["chip_clocks"] = 99
                path.write_bytes(self.FIRST + self.SECOND)
                _, rows, pending = reader.read(path)
                self.assertEqual([row["sequence"] for row in rows], [1, 2])
                self.assertEqual(rows[0]["sampled_mask"], 0)
                self.assertEqual(rows[0]["chip"]["chip_clocks"], 135168)
                self.assertFalse(pending)
                self.assertEqual(parse.call_args_list[1], mock.call(self.SECOND, start_sequence=2))
                reader.read(path)
                self.assertEqual(parse.call_count, 2, "unchanged bytes require no numeric reparsing")

    def test_live_snapshot_rebinds_to_the_current_epoch_after_a_guest_reset(self):
        # The real seed log's first post-reset frame carries reset=0; the epoch
        # restart is detected from the sequence returning to 1.
        reset = (b"[libretro INFO] glueyneo: MVS audio frame: "
                 b"1 0 202752 811 0 135168 0 0 0 1 1 0 0 0 1 1 128 7000\n")
        after = (b"[libretro INFO] glueyneo: MVS audio frame: "
                 b"2 0 202752 811 0 135168 1 0 1 0 0 1 1 120 0 0 0 7000\n")
        encoded = self.FIRST + self.SECOND + reset + after
        rows, pending = smoke.parse_live_frontend_audio_frame_snapshot(encoded)
        self.assertFalse(pending)
        self.assertEqual([row["sequence"] for row in rows], [1, 2])
        # Full-log evidence callers keep strict continuity and reject the restart.
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_frontend_audio_frame_records(encoded)

    def test_incremental_rows_reject_rewrite_truncation_replacement_and_wrong_path(self):
        for damage in ("rewrite", "truncate", "replace", "wrong-path"):
            with self.subTest(damage=damage), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / "core.log"
                path.write_bytes(self.FIRST)
                reader = smoke.PrivateFrontendFrameRows(path)
                reader.read(path)
                target = path
                if damage == "rewrite":
                    path.write_bytes(self.FIRST.replace(b" 202752 ", b" 202753 ") + self.SECOND)
                elif damage == "truncate":
                    path.write_bytes(self.FIRST[:-1])
                elif damage == "replace":
                    replacement = path.with_suffix(".new")
                    replacement.write_bytes(self.FIRST + self.SECOND)
                    replacement.replace(path)
                else:
                    target = path.with_suffix(".other")
                    target.write_bytes(self.FIRST + self.SECOND)
                with self.assertRaises(smoke.SmokeBlocked):
                    reader.read(target)

    def test_incremental_target_wait_checks_each_below_target_read(self):
        # Specified oracle: a cached singleton cannot bypass byte, identity,
        # regular-file, numeric or availability checks on its next poll.
        for damage in ("rewrite", "truncate", "replace", "symlink", "malformed", "unavailable", "byte-limit"):
            with self.subTest(damage=damage), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / "core.log"
                path.write_bytes(self.FIRST)
                reader = smoke.PrivateFrontendFrameRows(path)

                def damage_log(_seconds):
                    if damage == "rewrite":
                        path.write_bytes(self.FIRST.replace(b" 202752 ", b" 202753 ") + self.SECOND)
                    elif damage == "truncate":
                        path.write_bytes(self.FIRST[:-1])
                    elif damage in ("replace", "symlink"):
                        replacement = path.with_suffix(".new")
                        replacement.write_bytes(self.FIRST + self.SECOND)
                        if damage == "replace":
                            replacement.replace(path)
                        else:
                            path.unlink()
                            path.symlink_to(replacement)
                    elif damage == "malformed":
                        path.write_bytes(self.FIRST + self.SECOND.replace(b" 811 ", b" 813 "))
                    elif damage == "unavailable":
                        path.write_bytes(self.FIRST + b"glueyneo: MVS audio frame unavailable\n")
                    else:
                        path.write_bytes(self.FIRST + b"x" * smoke.MVS_FRONTEND_LOG_LIMIT)

                with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                        mock.patch.object(smoke.time, "monotonic", return_value=0.0), \
                        mock.patch.object(smoke.time, "sleep", side_effect=damage_log) as sleep, \
                        mock.patch.object(reader, "snapshot", wraps=reader.snapshot) as snapshot:
                    with self.assertRaises(smoke.SmokeBlocked):
                        smoke.wait_for_private_frontend_frame_rows(
                            path, mock.Mock(), 2, 1.0, frame_reader=reader)
                sleep.assert_called_once()
                snapshot.assert_not_called()

    def test_incremental_progress_preserves_frame_limit_and_unrelated_tail(self):
        def line(sequence):
            return self.FIRST.replace(b"frame: 1 ", f"frame: {sequence} ".encode(), 1)

        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "core.log"
            path.write_bytes(b"".join(line(sequence) for sequence in range(1, 8192)))
            reader = smoke.PrivateFrontendFrameRows(path)
            self.assertEqual(reader.read_progress(path), (8191, 8191))
            with path.open("ab") as stream:
                stream.write(line(8192))
            self.assertEqual(reader.read_progress(path), (8192, 8192))
            with path.open("ab") as stream:
                stream.write(b"[INFO] unrelated complete message\n")
            self.assertEqual(reader.read_progress(path), (8192, 8192))
            with path.open("ab") as stream:
                stream.write(line(8193))
            with self.assertRaisesRegex(smoke.SmokeBlocked, "inconsistent chip frame"):
                reader.read_progress(path)

    def test_incremental_target_wait_keeps_last_valid_diagnostic_without_final_copy(self):
        for exited, times, reason, expected_reads in (
                (False, [2.0], "fixed boundary", 0),
                (True, [0.0], "frontend exited before", 0),
                (False, [0.0, 0.0, 2.0], "fixed boundary", 1),
                ([False, True], [0.0, 0.0, 0.1], "frontend exited before", 1)):
            with self.subTest(exited=exited, times=times), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / "core.log"
                path.write_bytes(self.FIRST + self.SECOND[:-8])
                reader = smoke.PrivateFrontendFrameRows(path)
                liveness = {"side_effect": exited} if isinstance(exited, list) else {"return_value": exited}
                with mock.patch.object(smoke, "read_frontend_log", wraps=smoke.read_frontend_log) as read, \
                        mock.patch.object(smoke, "frontend_exited", **liveness), \
                        mock.patch.object(smoke.time, "monotonic", side_effect=times), \
                        mock.patch.object(smoke.time, "sleep"), \
                        mock.patch.object(reader, "snapshot", wraps=reader.snapshot) as snapshot:
                    with self.assertRaisesRegex(smoke.SmokeBlocked, reason) as caught:
                        smoke.wait_for_private_frontend_frame_rows(
                            path, mock.Mock(), 2, 1.0, frame_reader=reader)
                diagnostic = caught.exception.diagnostic
                self.assertEqual(diagnostic["row_wait_reads"], expected_reads)
                self.assertEqual(diagnostic["snapshot_read"], bool(expected_reads))
                self.assertEqual(diagnostic["complete_audio_frame_rows"], 1 if expected_reads else None)
                self.assertEqual(diagnostic["last_complete_audio_sequence"], 1 if expected_reads else None)
                self.assertEqual(diagnostic["row_wait_entry_budget_ms"], 0 if times[0] > 1.0 else 1000)
                self.assertEqual(read.call_count, expected_reads)
                snapshot.assert_not_called()

    def test_incremental_row_wait_preserves_partial_malformed_overshoot_and_caps(self):
        for suffix in (self.SECOND[:-8], self.SECOND,
                       self.SECOND + self.SECOND.replace(b"frame: 2 ", b"frame: 3 ", 1),
                       self.SECOND.replace(b" 811 ", b" 813 ", 1),
                       b"x" * (smoke.MVS_FRONTEND_LOG_LIMIT + 1)):
            with self.subTest(size=len(suffix)), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / "core.log"
                path.write_bytes(self.FIRST)
                reader = smoke.PrivateFrontendFrameRows(path)
                reader.read(path)
                path.write_bytes(self.FIRST + suffix)
                with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                        mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 0.0, 2.0]), \
                        mock.patch.object(smoke.time, "sleep"):
                    if suffix in (self.SECOND, self.SECOND + self.SECOND.replace(b"frame: 2 ", b"frame: 3 ", 1)):
                        rows = smoke.wait_for_private_frontend_frame_rows(path, mock.Mock(), 2, 1.0, frame_reader=reader)
                        self.assertEqual(len(rows), 2 if suffix == self.SECOND else 3)
                    else:
                        with self.assertRaises(smoke.SmokeBlocked):
                            smoke.wait_for_private_frontend_frame_rows(path, mock.Mock(), 2, 1.0, frame_reader=reader)

    def test_row_timeout_retains_last_valid_count_and_entry_budget_without_extra_read(self):
        for budget in (0.025, 2.0):
            with self.subTest(budget=budget), \
                    mock.patch.object(smoke, "read_frontend_log", return_value=self.FIRST + self.SECOND[:-8]) as read, \
                    mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 0.0, 3.0]), \
                    mock.patch.object(smoke.time, "sleep"):
                with self.assertRaises(smoke.SmokeBlocked) as caught:
                    smoke.wait_for_private_frontend_frame_rows(Path("core.log"), mock.Mock(), 2, budget)
                diagnostic = caught.exception.diagnostic
                self.assertIsInstance(diagnostic, dict)
                self.assertEqual(diagnostic["schema"], "glueyneo.private-frame-row-wait.v1")
                self.assertEqual(diagnostic["target_audio_frame_rows"], 2)
                self.assertEqual(diagnostic["complete_audio_frame_rows"], 1)
                self.assertEqual(diagnostic["last_complete_audio_sequence"], 1)
                self.assertEqual(diagnostic["row_wait_entry_budget_ms"], int(budget * 1000))
                self.assertEqual(diagnostic["row_wait_reads"], 1)
                self.assertTrue(diagnostic["snapshot_read"])
                read.assert_called_once()

    def test_expired_or_exited_row_diagnostic_cannot_read_a_future_row(self):
        for exited, times, reason in ((False, [2.0], "fixed boundary"),
                                      (True, [0.0], "frontend exited before")):
            with self.subTest(exited=exited), \
                    mock.patch.object(smoke, "read_frontend_log") as read, \
                    mock.patch.object(smoke, "frontend_exited", return_value=exited), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=times):
                with self.assertRaisesRegex(smoke.SmokeBlocked, reason) as caught:
                    smoke.wait_for_private_frontend_frame_rows(Path("core.log"), mock.Mock(), 2, 1.0)
                diagnostic = caught.exception.diagnostic
                self.assertIsInstance(diagnostic, dict)
                self.assertFalse(diagnostic["snapshot_read"])
                self.assertIsNone(diagnostic["complete_audio_frame_rows"])
                self.assertIsNone(diagnostic["last_complete_audio_sequence"])
                self.assertEqual(diagnostic["row_wait_reads"], 0)
                read.assert_not_called()

    def test_row_wait_failure_merges_caller_context(self):
        with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 0.0, 2.0, 2.0]), \
                mock.patch.object(smoke.time, "sleep"), \
                mock.patch.object(smoke, "read_frontend_log", return_value=self.FIRST):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "fixed boundary") as caught:
                smoke.wait_for_private_frontend_frame_rows(
                    Path("core.log"), mock.Mock(), 2, 1.0,
                    context={"args_timeout": 120, "suffix_entry_budget_ms": 999})
        self.assertEqual(caught.exception.diagnostic["args_timeout"], 120)
        self.assertEqual(caught.exception.diagnostic["suffix_entry_budget_ms"], 999)

    def test_exited_row_wait_retains_only_the_previous_live_read(self):
        with mock.patch.object(smoke, "read_frontend_log", return_value=self.FIRST) as read, \
                mock.patch.object(smoke, "frontend_exited", side_effect=[False, True]), \
                mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 0.0, 0.1]), \
                mock.patch.object(smoke.time, "sleep"):
            with self.assertRaises(smoke.SmokeBlocked) as caught:
                smoke.wait_for_private_frontend_frame_rows(Path("core.log"), mock.Mock(), 2, 1.0)
        self.assertEqual(caught.exception.diagnostic["complete_audio_frame_rows"], 1)
        self.assertEqual(caught.exception.diagnostic["last_complete_audio_sequence"], 1)
        read.assert_called_once()

    FIRST = (b"[libretro INFO] glueyneo: MVS audio frame: "
             b"1 0 202752 811 0 135168 0 0 0 1 1 0 0 0 1 1 128 7000\n")
    SECOND = (b"[libretro INFO] glueyneo: MVS audio frame: "
              b"2 101411 202752 811 0 135168 1 0 1 0 0 1 1 120 0 0 0 7000\n")

    def test_paused_buffered_mirror_cannot_replace_flushed_owned_audio_log(self):
        # Derived oracle: RA69a4f verbosity.c writes both outputs, but flushes
        # only owned fp. Exercise real buffered files with a producer held at
        # pause: a partial mirror must block, while all owned rows are exact.
        for split in (1, 55, len(self.SECOND) - 1):
            with self.subTest(split=split), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                mirror, owned = root / "process-output.log", root / "retroarch.log"
                with mirror.open("wb", buffering=8192) as producer, owned.open("wb") as logger:
                    producer.write(self.FIRST + self.SECOND[:split])
                    producer.flush()  # Last mirror buffer boundary before pause.
                    producer.write(self.SECOND[split:])  # Still held by stdio.
                    logger.write(self.FIRST + self.SECOND)
                    logger.flush()  # Pinned logger flushes the whole message.
                    frozen_mirror = mirror.read_bytes()
                    self.assertEqual(frozen_mirror, self.FIRST + self.SECOND[:split])
                    process = mock.Mock()
                    with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                            mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 2.0]), \
                            mock.patch.object(smoke.time, "sleep"):
                        with self.assertRaisesRegex(smoke.SmokeBlocked, "fixed boundary"):
                            smoke.read_live_frontend_audio_frame_snapshot(mirror, process, 1.0)
                    with mock.patch.object(smoke, "frontend_exited", return_value=False):
                        rows = smoke.read_live_frontend_audio_frame_snapshot(
                            owned, process, time.monotonic() + 1)
                    self.assertEqual(rows, smoke.parse_frontend_audio_frame_records(
                        self.FIRST + self.SECOND))
                    self.assertEqual([row["sequence"] for row in rows], [1, 2])
                    self.assertEqual([row["sampled_mask"] for row in rows], [0, 0x18C23])
                    self.assertEqual(mirror.read_bytes(), frozen_mirror,
                                     "acceptance must not flush or advance the paused mirror")
                    producer.flush()  # Teardown may later make both files identical.
                    self.assertEqual(mirror.read_bytes(), owned.read_bytes())

    def test_paused_snapshot_and_owned_count_ignore_only_frontend_subsystem_tail(self):
        process = mock.Mock(stdin=mock.Mock())
        owner = smoke.OwnedActiveSceneInput(
            process, Path("core.log"), Path("reply.log"), Path("slot.replay0"),
            Path("state"), deadline=10.0)
        for tail in (b"", b"[INFO] [Audio] pending", b"[WARN] [Core] pending",
                     b"[ERROR] [Core] pending", b"[DEBUG] [Audio] pending"):
            with self.subTest(tail=tail), \
                    mock.patch.object(smoke, "read_frontend_log", return_value=self.FIRST + tail) as read, \
                    mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", return_value=0.0), \
                    mock.patch.object(smoke.time, "sleep") as sleep:
                self.assertEqual(owner.completed_core_frame_count(), 1)
                read.assert_called_once()
                sleep.assert_not_called()

    def test_owned_exact_count_cannot_hide_pending_audio_or_ambiguous_prefix(self):
        process = mock.Mock(stdin=mock.Mock())
        owner = smoke.OwnedActiveSceneInput(
            process, Path("core.log"), Path("reply.log"), Path("slot.replay0"),
            Path("state"), deadline=1.0)
        tails = [b"[", b"[INFO] ", b"[libretro INFO] ", b"unknown",
                 b"[INFO] [Core] glueyneo: MVS audio frame: 2 ",
                 self.SECOND[:-8], self.SECOND[:-1]]
        for tail in tails:
            with self.subTest(tail=tail), \
                    mock.patch.object(smoke, "read_frontend_log", return_value=self.FIRST + tail), \
                    mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 2.0]), \
                    mock.patch.object(smoke.time, "sleep"):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "fixed boundary"):
                    owner.completed_core_frame_count()

    def test_suffix_baseline_waits_for_pending_row_and_preserves_exact_overshoot(self):
        process = mock.Mock()
        clock = [0.0]
        # A pending second row cannot become the suffix baseline. Only after
        # it completes is the next requested row unambiguously sequence 3.
        with mock.patch.object(smoke, "read_frontend_log", side_effect=[
                self.FIRST + self.SECOND[:-8],
                self.FIRST + self.SECOND + b"[INFO] [Audio] pending"]), \
                mock.patch.object(smoke, "frontend_exited", return_value=False), \
                mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                mock.patch.object(smoke.time, "sleep", side_effect=lambda _seconds: clock.__setitem__(0, 0.1)):
            baseline = smoke.read_live_frontend_audio_frame_snapshot(Path("core.log"), process, 1.0)
        self.assertEqual(len(baseline), 2)
        third = self.SECOND.replace(b"frame: 2 ", b"frame: 3 ", 1)
        fourth = self.SECOND.replace(b"frame: 2 ", b"frame: 4 ", 1)
        for suffix, expected in ((third[:-8], "missing"), (third, "exact"),
                                 (third + fourth, "overshoot")):
            with self.subTest(suffix=expected), \
                    mock.patch.object(smoke, "read_frontend_log", return_value=self.FIRST + self.SECOND + suffix), \
                    mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 0.0, 2.0]), \
                    mock.patch.object(smoke.time, "sleep"):
                if expected == "missing":
                    with self.assertRaisesRegex(smoke.SmokeBlocked, "fixed boundary"):
                        smoke.wait_for_private_frontend_frame_rows(Path("core.log"), process, len(baseline) + 1, 1.0)
                else:
                    rows = smoke.wait_for_private_frontend_frame_rows(Path("core.log"), process, len(baseline) + 1, 1.0)
                    self.assertEqual(len(rows), 3 if expected == "exact" else 4)

    def test_complete_checkpoint_allows_pause_before_partial_tail_reaches_eof(self):
        process = mock.Mock(pid=731, returncode=None)
        commands = []
        reads = 0

        def read_log(_path):
            nonlocal reads
            reads += 1
            # The next read is too late: the finite producer finishes unless
            # its consumer has already returned and requested the pause.
            if reads > 1 and not commands:
                process.returncode = 0
            return self.FIRST + self.SECOND[:-8]

        with mock.patch.object(smoke, "read_frontend_log", side_effect=read_log), \
                mock.patch.object(smoke, "frontend_exited",
                                  side_effect=lambda _process: process.returncode is not None), \
                mock.patch.object(smoke, "send_frontend_stdin_command",
                                  side_effect=lambda _process, command: commands.append(command)), \
                mock.patch.object(smoke.time, "sleep"):
            rows = smoke.wait_for_private_frontend_frame_rows(
                Path("unused.log"), process, 1, time.monotonic() + 2)
            smoke.send_frontend_stdin_command(process, "PAUSE_TOGGLE")

        self.assertEqual([row["sequence"] for row in rows], [1])
        self.assertEqual(commands, ["PAUSE_TOGGLE"])
        self.assertEqual(reads, 1)
        self.assertIsNone(process.returncode)

    def test_wait_for_rows_buffers_partial_tail_until_exact_row_completes(self):
        partial = self.FIRST + self.SECOND[:-8]
        process = mock.Mock(pid=731, returncode=None)
        with mock.patch.object(smoke, "read_frontend_log",
                               side_effect=[partial, self.FIRST + self.SECOND]) as read, \
                mock.patch.object(smoke, "frontend_exited", return_value=False), \
                mock.patch.object(smoke.time, "sleep"):
            rows = smoke.wait_for_private_frontend_frame_rows(
                Path("unused.log"), process, 2, time.monotonic() + 2)

        self.assertEqual([row["sequence"] for row in rows], [1, 2])
        self.assertEqual([row["sampled_mask"] for row in rows], [0, 0x18C23])
        self.assertEqual(read.call_count, 2)

    def test_complete_malformed_row_is_rejected_even_with_partial_tail(self):
        malformed = self.SECOND.replace(b" 811 ", b" 813 ", 1)
        process = mock.Mock(pid=731, returncode=None)
        with mock.patch.object(smoke, "read_frontend_log",
                               return_value=self.FIRST + malformed + b"partial"), \
                mock.patch.object(smoke, "frontend_exited", return_value=False):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "inconsistent chip frame"):
                smoke.wait_for_private_frontend_frame_rows(
                    Path("unused.log"), process, 1, time.monotonic() + 2)

    def test_complete_rows_beyond_target_remain_visible_for_overshoot_checks(self):
        process = mock.Mock(pid=731, returncode=None)
        with mock.patch.object(smoke, "read_frontend_log",
                               return_value=self.FIRST + self.SECOND + b"partial"), \
                mock.patch.object(smoke, "frontend_exited", return_value=False):
            rows = smoke.wait_for_private_frontend_frame_rows(
                Path("unused.log"), process, 1, time.monotonic() + 2)

        self.assertEqual([row["sequence"] for row in rows], [1, 2],
                         "callers must see overshoot rather than a truncated target prefix")

    def test_expired_row_wait_does_not_read_complete_target(self):
        with mock.patch.object(smoke, "read_frontend_log") as read, \
                mock.patch.object(smoke.time, "monotonic", return_value=2.0):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "fixed boundary"):
                smoke.wait_for_private_frontend_frame_rows(
                    Path("unused.log"), mock.Mock(), 1, deadline=1.0)
        read.assert_not_called()

    def test_exited_child_cannot_supply_complete_target(self):
        with mock.patch.object(smoke, "read_frontend_log", return_value=self.FIRST) as read, \
                mock.patch.object(smoke, "frontend_exited", return_value=True):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "frontend exited before"):
                smoke.wait_for_private_frontend_frame_rows(
                    Path("unused.log"), mock.Mock(), 1, time.monotonic() + 2)
        read.assert_not_called()

    def test_process_exit_with_incomplete_frame_cannot_satisfy_target(self):
        partial = self.FIRST + self.SECOND[:-8]
        process = mock.Mock(pid=731, returncode=None)
        with mock.patch.object(smoke, "read_frontend_log", return_value=partial), \
                mock.patch.object(smoke, "frontend_exited", side_effect=[False, True]), \
                mock.patch.object(smoke.time, "sleep"):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "exited before its process-local input rows"):
                smoke.wait_for_private_frontend_frame_rows(
                    Path("unused.log"), process, 2, time.monotonic() + 2)

    def test_snapshot_does_not_accept_completion_after_deadline(self):
        partial = self.FIRST + self.SECOND[:-8]
        process = mock.Mock(pid=731, returncode=None)
        with mock.patch.object(smoke, "read_frontend_log",
                               side_effect=[partial, self.FIRST + self.SECOND]) as read, \
                mock.patch.object(smoke, "frontend_exited", return_value=False), \
                mock.patch.object(smoke.time, "monotonic", side_effect=[0.0, 2.0]), \
                mock.patch.object(smoke.time, "sleep"):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "fixed boundary"):
                smoke.read_live_frontend_audio_frame_snapshot(
                    Path("unused.log"), process, deadline=1.0)

        self.assertEqual(read.call_count, 1,
                         "an expired snapshot must not read or accept later bytes")

    def test_snapshot_does_not_accept_completion_after_process_exit(self):
        partial = self.FIRST + self.SECOND[:-8]
        process = mock.Mock(pid=731, returncode=None)
        with mock.patch.object(smoke, "read_frontend_log",
                               side_effect=[partial, self.FIRST + self.SECOND]) as read, \
                mock.patch.object(smoke, "frontend_exited", side_effect=[False, True]), \
                mock.patch.object(smoke.time, "sleep"):
            with self.assertRaisesRegex(smoke.SmokeBlocked, "exited before"):
                smoke.read_live_frontend_audio_frame_snapshot(
                    Path("unused.log"), process, deadline=time.monotonic() + 2)

        self.assertEqual(read.call_count, 1,
                         "an exited child must not contribute a later completed snapshot")

    def test_live_snapshot_checks_full_byte_bound_before_tail_handling(self):
        oversized_partial = b"x" * (smoke.MVS_FRONTEND_LOG_LIMIT + 1)
        with self.assertRaises(smoke.SmokeBlocked):
            smoke.parse_live_frontend_audio_frame_snapshot(oversized_partial)

    def test_final_audio_file_parser_still_rejects_a_truncated_tail(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "audio.log"
            path.write_bytes(self.FIRST + self.SECOND[:-8])
            with self.assertRaisesRegex(smoke.SmokeBlocked, "malformed chip frame"):
                smoke.parse_frontend_audio_frames(path)


class FrontendAudioCaptureTests(unittest.TestCase):
    def make_wave(self, path: Path, samples: bytes) -> None:
        import wave
        with wave.open(str(path), "wb") as output:
            output.setnchannels(2)
            output.setsampwidth(2)
            output.setframerate(48000)
            output.writeframes(samples)

    def test_adapter_audio_totals_require_one_bounded_complete_account(self) -> None:
        parse = getattr(smoke, "parse_frontend_audio_delivery", None)
        self.assertTrue(callable(parse), "frontend receipt needs actual adapter submission totals")
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "frontend.log"
            valid = ('[INFO] glueyneo: MVS audio final delivery: generated=1622 '
                     'submitted=1622 processed=1622 discarded=0 overreports=0\n')
            path.write_text(valid)
            self.assertEqual(parse(path)["processed"], 1622)
            for text in ('', valid+valid, valid.replace('processed=1622','processed=1621'),
                         valid.replace('generated=1622','generated=99999999999999999999')):
                path.write_text(text)
                with self.subTest(text=text), self.assertRaises(smoke.SmokeBlocked):
                    parse(path)

    def test_audio_restart_destinations_and_owned_normal_exit_are_required(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work, captures = root / "work", root / "captures"
            work.mkdir(); captures.mkdir()
            path = smoke.write_frontend_config(work, captures, direct_log=True)
            text = path.read_text() + 'config_save_on_exit = "false"\nrecord_driver = "wav"\n'
            self.assertFalse(smoke.validate_active_config_destinations(text, work, captures),
                             "a recorder restart must not use an ambient output directory")
            text += (f'recording_output_directory = "{captures / "recordings"}"\n'
                     f'recording_config_directory = "{work}"\n')
            self.assertTrue(smoke.validate_active_config_destinations(text, work, captures))
        stop = getattr(smoke, "stop_owned_frontend_recording", None)
        self.assertTrue(callable(stop), "recording must finalize through the owned normal exit")
        process, keys = mock.Mock(), mock.Mock()
        with mock.patch.object(smoke, "reap_frontend", return_value=0), \
                mock.patch.object(smoke.time, "sleep"):
            stop(process, keys, 2.0)
        self.assertEqual(keys.post_key.call_args_list,
                         [mock.call(53, True), mock.call(53, False)])
        with mock.patch.object(smoke, "reap_frontend", return_value=None), \
                mock.patch.object(smoke.time, "sleep"), self.assertRaises(smoke.SmokeBlocked):
            stop(process, keys, 2.0)

    def test_restarted_recording_selects_only_one_fresh_nonempty_owned_stream(self) -> None:
        select = getattr(smoke, "select_frontend_audio_recording", None)
        self.assertTrue(callable(select), "AV reinit can restart recording in the explicit owned directory")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            recordings = root / "recordings"; recordings.mkdir()
            initial = root / "frontend-audio-callback.wav"
            started = time.time_ns()
            self.make_wave(initial, b"")
            path = recordings / "restart.mkv"
            self.make_wave(path, struct.pack("<hhhh", 1, -1, 2, -2))
            result = select(root, started_ns=started, finished_ns=time.time_ns() + 1_000_000)
            self.assertEqual(result["recording_relative_path"], "recordings/restart.mkv")
            self.assertEqual(result["startup_empty_recordings"], 1)
            second = recordings / "second.mkv"
            self.make_wave(second, struct.pack("<hhhh", 1, -1, 2, -2))
            with self.assertRaises(smoke.SmokeBlocked):
                select(root, started_ns=started, finished_ns=time.time_ns() + 1_000_000)
            second.unlink()
            path.unlink(); path.symlink_to(initial)
            with self.assertRaises(smoke.SmokeBlocked):
                select(root, started_ns=started, finished_ns=time.time_ns() + 1_000_000)

    def test_pinned_recorder_padded_header_is_explicit_and_strict(self) -> None:
        # RetroArch v1.22.2 record_wav.c writes sizeof(wav_hdr_t): five-byte
        # tags plus ABI padding. It is not standard RIFF; retain that identity.
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "capture.wav"
            pcm = struct.pack("<hhhh", 1, -1, 2, -2)
            header = bytearray(56)
            header[:4] = b"RIFF"
            struct.pack_into("<I", header, 8, 44 + len(pcm))
            header[12:17] = b"WAVE\0"
            header[17:22] = b"fmt \0"
            struct.pack_into("<IHHIIHH", header, 24, 16, 1, 2, 48000, 192000, 4, 16)
            header[44:49] = b"data\0"
            struct.pack_into("<I", header, 52, len(pcm))
            before = time.time_ns()
            path.write_bytes(header + pcm)
            result = smoke.parse_frontend_audio_capture(
                path, owned_directory=root, started_ns=before,
                finished_ns=time.time_ns() + 1_000_000)
            self.assertEqual(result["container"], "retroarch_v1_22_2_wav_padded56")
            self.assertEqual(result["sample_frames"], 2)
            self.assertEqual(result["pcm_sha256"], hashlib.sha256(pcm).hexdigest())
            for offset in (5, 8, 12, 17, 24, 28, 30, 32, 36, 40, 42, 44, 49, 52):
                bad = bytearray(header + pcm)
                bad[offset] ^= 1
                path.write_bytes(bad)
                with self.subTest(offset=offset), self.assertRaises(smoke.SmokeBlocked):
                    smoke.parse_frontend_audio_capture(
                        path, owned_directory=root, started_ns=before,
                        finished_ns=time.time_ns() + 1_000_000)
            path.write_bytes(header + pcm[:-1])
            with self.assertRaises(smoke.SmokeBlocked):
                smoke.parse_frontend_audio_capture(
                    path, owned_directory=root, started_ns=before,
                    finished_ns=time.time_ns() + 1_000_000)

    def test_coreaudio3_runtime_message_survives_localized_driver_selection(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "frontend.log"
            message = '[INFO] [CoreAudio3] Using buffer size of 24576 bytes: (latency = 64 ms).\n'
            path.write_text(message + '[INFO] [Audio]: Started synchronous audio driver.\n')
            route = smoke.parse_frontend_audio_route(path, control="normal")
            self.assertEqual((route["status"], route["driver"]), ("pass", "coreaudio3"))
            for text in (message, '[INFO] [Audio]: Started synchronous audio driver.\n',
                         '[INFO] [CoreAudio3] Failed to initialize.\n'):
                path.write_text(text)
                self.assertNotEqual(smoke.parse_frontend_audio_route(
                    path, control="normal")["status"], "pass")

    def test_frontend_audio_chip_frames_require_complete_bounded_contiguous_records(self):
        parse = getattr(smoke,"parse_frontend_audio_frames",None)
        self.assertTrue(callable(parse))
        first="glueyneo: MVS audio frame: 1 0 202752 811 0 135168 0 0 0 1 1 0 0 0 1 1 128 7000\n"
        second="glueyneo: MVS audio frame: 2 101411 202752 811 0 135168 1 0 1 0 0 1 1 120 0 0 0 7000\n"
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"log"
            path.write_text(first+second)
            rows=parse(path)
            self.assertEqual(len(rows),2)
            self.assertEqual(rows[1]["sampled_mask"],0x18C23)
            self.assertEqual(rows[1]["chip"]["fm_key_on_writes"],1)
            self.assertFalse(rows[1]["chip"]["chip_reset"])
            for bad in ("",second,first+first,first+second.replace("2 101411","3 101411"),
                        first.replace("202752","0"),first.replace(" 811 "," 813 "),
                        first.replace(" 0 135168 "," 2 135168 "),first.rstrip()+" extra\n"):
                path.write_text(bad)
                with self.assertRaises(smoke.SmokeBlocked): parse(path)

    def test_audio_chip_frames_allow_current_cpu_atomic_excess_and_reject_overbound(self):
        # Current owned DIVS.W #1,D0 with D0=-1 costs160 clocks, not132.
        # Frame carry can therefore leave159 clocks of indivisible excess.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "log"
            for excess in (-159, -136, 0, 136, 159):
                path.write_text("glueyneo: MVS audio frame: 1 0 " + str(202752 + excess) +
                                " 811 0 135168 0 0 0 1 1 0 0 0 1 1 128 7000\n")
                with self.subTest(excess=excess):
                    self.assertEqual(len(smoke.parse_frontend_audio_frames(path)), 1)
            for excess in (-160, 160):
                path.write_text("glueyneo: MVS audio frame: 1 0 " + str(202752 + excess) +
                                " 811 0 135168 0 0 0 1 1 0 0 0 1 1 128 7000\n")
                with self.subTest(excess=excess):
                    with self.assertRaises(smoke.SmokeBlocked):
                        smoke.parse_frontend_audio_frames(path)
        maximum_main = 202752 + 159
        ticks = (maximum_main + 2) // 3
        samples = (2 * ticks + 15) // 16
        self.assertEqual((12 * samples + 124) // 125, 812)

    def test_frontend_audio_capture_requires_fresh_bounded_non_silent_callback_pcm(self) -> None:
        parse = getattr(smoke, "parse_frontend_audio_capture", None)
        self.assertTrue(callable(parse), "frontend audio needs a bounded actual callback receipt")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "capture.wav"
            self.make_wave(path, struct.pack("<hhhh", 1, -1, 2, -2))
            # Anchor the positive interval to the stored timestamp. A
            # filesystem may round mtime down past a wall-clock sample taken
            # immediately before writing the fixture.
            capture_mtime = path.stat().st_mtime_ns
            before = capture_mtime
            after = max(time.time_ns(), capture_mtime) + 1_000_000
            receipt = parse(path, owned_directory=root, started_ns=before, finished_ns=after)
            self.assertEqual(receipt["stage"], "frontend_libretro_audio_callback_pre_flush")
            self.assertEqual(receipt["format"], "pcm_s16le_interleaved_stereo")
            self.assertEqual(receipt["sample_rate_hz"], 48000)
            self.assertEqual(receipt["channels"], 2)
            self.assertEqual(receipt["sample_frames"], 2)
            self.assertEqual(receipt["nonzero_samples"], 4)
            self.assertEqual(len(receipt["pcm_sha256"]), 64)
            with self.assertRaises(smoke.SmokeBlocked):
                parse(path, owned_directory=root, started_ns=capture_mtime + 1,
                      finished_ns=after)

            self.make_wave(path, bytes(8))
            with self.assertRaises(smoke.SmokeBlocked):
                parse(path, owned_directory=root, started_ns=before, finished_ns=time.time_ns() + 1_000_000)

    def test_frontend_audio_capture_rejects_malformed_stale_and_wrong_format_files(self) -> None:
        parse = getattr(smoke, "parse_frontend_audio_capture", None)
        self.assertTrue(callable(parse), "frontend audio needs freshness and format rejection")
        import wave
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "capture.wav"
            path.write_bytes(b"not a RIFF capture")
            now = time.time_ns()
            for start, finish in ((now + 1_000_000_000, now + 2_000_000_000),
                                  (now - 2_000_000_000, now - 1_000_000_000)):
                with self.subTest(start=start), self.assertRaises(smoke.SmokeBlocked):
                    parse(path, owned_directory=root, started_ns=start, finished_ns=finish)
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(44100)
                output.writeframes(struct.pack("<hh", 1, -1))
            with self.assertRaises(smoke.SmokeBlocked):
                parse(path, owned_directory=root, started_ns=now - 1_000_000_000,
                      finished_ns=time.time_ns() + 1_000_000_000)

    def test_frontend_audio_capture_rejects_symlinks_and_outside_owned_directory(self) -> None:
        parse = getattr(smoke, "parse_frontend_audio_capture", None)
        self.assertTrue(callable(parse), "frontend audio must stay inside the owned capture directory")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            outside = root / "outside.wav"
            self.make_wave(outside, struct.pack("<hh", 1, -1))
            owned = root / "owned"
            owned.mkdir()
            link = owned / "capture.wav"
            link.symlink_to(outside)
            now = time.time_ns()
            with self.assertRaises(smoke.SmokeBlocked):
                parse(link, owned_directory=owned, started_ns=now - 1_000_000_000,
                      finished_ns=time.time_ns() + 1_000_000_000)
            with self.assertRaises(smoke.SmokeBlocked):
                parse(outside, owned_directory=owned, started_ns=now - 1_000_000_000,
                      finished_ns=time.time_ns() + 1_000_000_000)

    def test_frontend_audio_route_keeps_driver_initialization_separate_from_mute(self) -> None:
        route = getattr(smoke, "parse_frontend_audio_route", None)
        self.assertTrue(callable(route), "audio route requires runtime log evidence")
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "frontend.log"
            log.write_text('[Audio]: Found audio driver: "coreaudio"\n'
                           '[Audio]: Started synchronous audio driver\n', encoding="utf-8")
            active = route(log, control="normal")
            self.assertEqual((active["status"], active["driver_initialized"], active["driver"]),
                             ("pass", True, "coreaudio"))
            muted = route(log, control="muted")
            self.assertEqual(muted["status"], "pass")
            self.assertEqual(muted["control_status"], "configured_unverified")
            self.assertTrue(muted["mute_configured"])

            log.write_text("[Audio]: audio is disabled by launch config\n", encoding="utf-8")
            disabled = route(log, control="disabled")
            self.assertEqual((disabled["status"], disabled["route_state"]), ("pass", "disabled"))
            log.write_text('[Audio]: Found audio driver: "coreaudio"\n'
                           '[Audio]: Started synchronous audio driver\n', encoding="utf-8")
            self.assertEqual(route(log, control="disabled")["status"], "fail")
            log.write_text('[Audio]: Found audio driver: "null"\n'
                           '[Audio]: Started synchronous audio driver\n', encoding="utf-8")
            self.assertEqual(route(log, control="normal")["status"], "unknown")

    def test_frontend_audio_evidence_rejects_stale_stage_format_and_inactive_route(self) -> None:
        validate = getattr(smoke, "frontend_audio_evidence_is_valid", None)
        self.assertTrue(callable(validate), "audio evidence needs strict stage, format, age, and route binding")
        capture = {
            "status": "pass", "container": "riff_wave",
            "stage": "frontend_libretro_audio_callback_pre_flush",
            "format": "pcm_s16le_interleaved_stereo", "sample_rate_hz": 48000,
            "channels": 2, "sample_width_bytes": 2, "sample_frames": 2,
            "pcm_bytes": 8, "pcm_sha256": "a" * 64, "recording_sha256": "b" * 64,
            "nonzero_samples": 4, "peak_sample": 2, "capture_bytes": 52,
            "capture_started_ns": 100, "capture_finished_ns": 200,
            "capture_mtime_ns": 150,
        }
        active = {"status": "pass", "control": "normal", "audio_enabled": True,
                  "mute_configured": False, "driver": "coreaudio",
                  "driver_initialized": True, "route_state": "active-driver-initialized",
                  "control_status": "pass"}
        delivery = dict(status="pass", stage="adapter_callback_return_totals",
                        generated=2, submitted=2, processed=2, discarded=0, overreports=0)
        self.assertFalse(validate(capture, active, expected_control="normal"))
        self.assertTrue(validate(capture, active, expected_control="normal", delivery=delivery))
        for key, value in (("generated", 3), ("processed", 1), ("discarded", 1), ("overreports", 1)):
            self.assertFalse(validate(capture, active, expected_control="normal",
                                      delivery={**delivery, key:value}))
        for field, value in (("container", "unannounced"), ("stage", "device-output"), ("format", "float32-stereo"),
                             ("sample_rate_hz", 44100), ("capture_mtime_ns", 201),
                             ("pcm_sha256", "bad"), ("nonzero_samples", 0)):
            with self.subTest(field=field):
                self.assertFalse(validate({**capture, field: value}, active,
                                          expected_control="normal", delivery=delivery))
        muted = {**active, "control": "muted", "mute_configured": True,
                 "control_status": "configured_unverified"}
        self.assertTrue(validate(capture, muted, expected_control="muted", delivery=delivery),
                        "pre-flush callback PCM may remain non-silent when device mute is configured")
        disabled = {"status": "pass", "control": "disabled", "audio_enabled": False,
                    "mute_configured": False, "driver": "unknown",
                    "driver_initialized": False, "route_state": "disabled",
                    "control_status": "pass"}
        self.assertTrue(validate(capture, disabled, expected_control="disabled", delivery=delivery),
                        "pre-flush callback PCM may remain non-silent when device audio is disabled")
        self.assertFalse(validate(capture, active, expected_control="disabled", delivery=delivery))


class PrivateSeededHistoryTests(unittest.TestCase):
    @staticmethod
    def state(sram, readback=b"", marker=0, *, private=False):
        state = bytearray(RetroArchStateContainerTests._mvs_state(()))
        if private:
            state[24:28] = smoke.GNMV_PROFILE_LB2.to_bytes(4, "big")
            state[28:32] = (3).to_bytes(4, "big")
        start, _size = smoke._mvs_state_memory_bounds(bytes(state))
        state[start:start + len(readback)] = readback
        state[start + 20] = marker
        state[start + 0x10000:start + 0x20000] = sram
        return bytes(state)

    @staticmethod
    def public_update(incoming, outcome):
        result = bytearray(incoming)
        for offset, value in zip((0, 1, 0x1234, 0x1235, 0xfffe, 0xffff),
                                 bytes.fromhex("123456789abc" if outcome == "A" else "a1b2c3d4e5f6")):
            result[offset] = value
        return bytes(result)

    def test_public_writer_checks_all_bytes_and_actual_read_before_write(self):
        for incoming in (bytes(65536), bytes(range(256)) * 256):
            for outcome in ("A", "B"):
                expected = self.public_update(incoming, outcome)
                readback = bytes(incoming[offset] for offset in smoke.PUBLIC_SAVE_OFFSETS)
                state = self.state(expected, readback)
                disk = {"bytes": 65536, "sha256": hashlib.sha256(expected).hexdigest()}
                smoke._validate_public_writer_state(state, incoming, outcome, disk)
                mutations = [
                    (state, incoming, {**disk, "sha256": "0" * 64}),
                    (self.state(expected, bytes(value ^ 1 for value in readback)), incoming, disk),
                    (state, bytes(value ^ 1 for value in incoming), disk),
                    # A later masked execution can observe the written bytes
                    # instead of the incoming read-before-write values.
                    (self.state(expected, bytes.fromhex(
                        "123456789abc" if outcome == "A" else "a1b2c3d4e5f6")),
                     incoming, disk),
                ]
                changed = bytearray(expected)
                changed[0x100] ^= 1  # Outside the six documented writes.
                mutations.append((self.state(bytes(changed), readback), incoming, disk))
                for bad_state, bad_input, bad_disk in mutations:
                    with self.assertRaises(smoke.SmokeBlocked):
                        smoke._validate_public_writer_state(bad_state, bad_input, outcome, bad_disk)
        for size in (0, 65535, 65537):
            with self.assertRaises(smoke.SmokeBlocked):
                smoke._public_writer_expected_sram(bytes(size), "A")

    def test_real_helper_preserves_public_default_and_accepts_explicit_private_role(self):
        private = self.state(bytes(65536), marker=99, private=True)
        cases = [(private, {}, False), (private, {"require_public_sram": False}, True)]
        for outcome in ("A", "B"):
            public = self.state(self.public_update(bytes(65536), outcome))
            cases.append((public, {}, True))
        for state, kwargs, accepted in cases:
            with self.subTest(public=smoke.public_save_guest_sram_outcome(state), kwargs=kwargs), \
                    tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary).resolve() / "writer" / "savestates"
                root.mkdir(parents=True, mode=0o700)
                owner = object.__new__(smoke.OwnedContinuationFrontend)
                owner.process_local, owner.process, owner.deadline = True, mock.Mock(), time.monotonic() + 2
                owner.send = mock.Mock()
                container = RetroArchStateContainerTests._rastate(state)
                with mock.patch.object(smoke, "read_frontend_log", return_value=b""), \
                     mock.patch.object(smoke, "_wait_continuation_event_count", return_value=[("S", (len(container), 2))]), \
                     mock.patch.object(smoke, "_wait_for_private_rastate", return_value={
                         "mem": state, "container": container, "container_sha256": "a" * 64,
                         "mem_sha256": hashlib.sha256(state).hexdigest()}):
                    if accepted:
                        self.assertEqual(smoke.save_private_process_local_state(
                            owner, root / "log", root / "slot", time.time_ns(), **kwargs)["mem"], state)
                    else:
                        with self.assertRaisesRegex(smoke.SmokeBlocked, "save-guest effects"):
                            smoke.save_private_process_local_state(
                                owner, root / "log", root / "slot", time.time_ns(), **kwargs)

    def test_reset_prefix_initial_sram_is_an_exact_separate_preframe_input(self):
        incoming = bytes(range(256)) * 256
        state = self.state(incoming, private=True)
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            def supervisor(argv, **kwargs):
                self.assertIn("--initial-sram", argv)
                initial = Path(argv[argv.index("--initial-sram") + 1])
                self.assertEqual(initial.read_bytes(), incoming)
                self.assertEqual(initial.stat().st_mode & 0o077, 0)
                schedule = Path(argv[argv.index("--schedule") + 1]).read_bytes()
                self.assertEqual(struct.unpack_from(">5I", schedule, 4), (1, 1, 4, 2, 6))
                output = Path(argv[-1])
                smoke.write_private_bytes(output / "continuation.bin", state, 1024 * 1024)
                smoke.write_private_bytes(output / "historical-sram.bin", incoming, 65536)
                smoke.write_private_bytes(output / "uninterrupted.trace", b"GNSL" + bytes(16), 100)
                result = {"schema_version": 1, "outcome": "pass", "cases": 1, "assertions": 3,
                          "independent_processes": True, "full_trace_equal": True,
                          "future_frames": 4, "state_bytes": len(state)}
                return subprocess.CompletedProcess(argv, 0,
                    b"STATE_LOCAL_RESULT " + json.dumps(result).encode() + b"\n", b"")
            with mock.patch.object(smoke.subprocess, "run", side_effect=supervisor):
                result = smoke.invoke_independent_reset_prefix_state(
                    Path("not-executed"), Path("public.gnmv"),
                    {"capture_frame": 1, "masks": [0, 0, 32, 0, 64, 0]}, work,
                    initial_sram=incoming)
            self.assertEqual(result["state"], state)

    def test_unrendered_prefix_witness_keeps_paired_trace_equality(self):
        incoming = bytes(range(256)) * 256
        state = self.state(incoming, private=True)
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            def supervisor(argv, **kwargs):
                self.assertIn("--allow-unrendered", argv)
                self.assertIn("--initial-sram", argv)
                initial = Path(argv[argv.index("--initial-sram") + 1])
                self.assertEqual(initial.read_bytes(), incoming)
                schedule = Path(argv[argv.index("--schedule") + 1]).read_bytes()
                self.assertEqual(struct.unpack_from(">5I", schedule, 4), (1, 1, 4, 2, 6))
                output = Path(argv[-1])
                smoke.write_private_bytes(output / "continuation.bin", state, 1024 * 1024)
                smoke.write_private_bytes(output / "historical-sram.bin", incoming, 65536)
                smoke.write_private_bytes(output / "uninterrupted.trace", b"GNSL" + bytes(16), 100)
                result = {"schema_version": 1, "outcome": "pass", "cases": 1, "assertions": 12,
                          "independent_processes": True, "full_trace_equal": True,
                          "future_frames": 4, "state_bytes": len(state),
                          "unrendered_boundary": True}
                return subprocess.CompletedProcess(argv, 0,
                    b"STATE_LOCAL_RESULT " + json.dumps(result).encode() + b"\n", b"")
            with mock.patch.object(smoke.subprocess, "run", side_effect=supervisor):
                result = smoke.invoke_independent_reset_prefix_state(
                    Path("not-executed"), Path("public.gnmv"),
                    {"capture_frame": 1, "masks": [0, 0, 32, 0, 64, 0]}, work,
                    initial_sram=incoming, allow_unrendered=True)
            self.assertEqual(result["state"], state)
            self.assertTrue(result["unrendered_boundary"])
            self.assertTrue(result["prefix_replayed"])

    def test_auxiliary_writer_media_is_public_with_only_a_controlled_scratch_basename(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            runner = root / "sdk_state_process"
            generator = root / "sdk_save_process"
            generator.write_bytes(b"first-party fixture generator executable identity")
            generator.chmod(0o700)
            payload = b"GNMV synthetic first-party generator seam"
            digest = hashlib.sha256(payload).hexdigest()
            args = argparse.Namespace(independent_state_runner=runner, content=Path("private-game.zip"),
                                      content_route="zip", comparison_bundle=Path("private.gnmv"),
                                      system_bios=Path("private-bios.zip"))
            observed = []
            def generate(argv, **kwargs):
                self.assertEqual(argv[:2], [str(generator), "--write-fixture"])
                path = Path(argv[2])
                self.assertEqual(path.name, "private-game.gnmv")
                self.assertEqual(path.parent.name, "auxiliary-public-writer")
                self.assertFalse(path.exists())
                path.write_bytes(payload)
                return subprocess.CompletedProcess(argv, 0, b"", b"")
            def identity(writer_args, attempt):
                observed.append(writer_args)
                self.assertEqual(writer_args.content_route, "gnmv")
                self.assertIsNone(writer_args.system_bios)
                self.assertIsNone(writer_args.comparison_bundle)
                self.assertEqual(writer_args.content.read_bytes(), payload)
                return (Path("frontend"), Path("core"), writer_args.content, Path("observed"),
                        {"core_sha256": "a" * 64}, "b" * 64, "c" * 64, digest)
            with mock.patch.object(smoke.subprocess, "run", side_effect=generate), \
                    mock.patch.object(smoke, "_continuation_identity", side_effect=identity), \
                    mock.patch.object(smoke, "PUBLIC_SAVE_GUEST_SHA256", digest), \
                    mock.patch.object(smoke, "PUBLIC_SAVE_GUEST_BYTES", len(payload)):
                writer = smoke._prepare_private_policy_public_writer(args, root, args.content)
            self.assertEqual(writer["content_role"], "first-party-public-save-diagnostic")
            self.assertEqual(writer["savefile_name"], "private-game.srm")
            self.assertEqual(writer["generator_sha256"], smoke.sha256(generator))
            self.assertEqual(args.content_route, "zip")
            self.assertEqual(list(root.rglob("*.srm")), [])
            self.assertEqual(len(observed), 1)

    def test_native_final_state_and_neutral_tail_wrappers_keep_exact_boundaries(self):
        state = self.state(bytes(65536), marker=1, private=True)
        final = self.state(bytes(65536), marker=2, private=True)
        for tail in (0, 1, 8, 9):
            with self.subTest(tail=tail), tempfile.TemporaryDirectory() as temporary:
                work = Path(temporary)
                def native(argv, **kwargs):
                    self.assertEqual(argv[1], "local-import")
                    self.assertEqual(Path(argv[4]).read_bytes(), state)
                    self.assertEqual(Path(argv[5]).read_bytes(), bytes(65536))
                    schedule = Path(argv[3]).read_bytes()
                    self.assertEqual(struct.unpack_from(">5I", schedule, 4), (1, 0, tail, 2, tail + 1))
                    self.assertEqual(argv[-2], "--final-state")
                    smoke.write_private_bytes(Path(argv[-1]), final, 1024 * 1024)
                    smoke.write_private_bytes(Path(argv[6]), b"GNSL" + bytes(16), 100)
                    result = {"mode": "local-import", "outcome": "pass", "future_frames": tail,
                              "assertions": 2, "state_bytes": len(state)}
                    return subprocess.CompletedProcess(argv, 0,
                        b"STATE_LOCAL_RESULT " + json.dumps(result).encode() + b"\n", b"")
                with mock.patch.object(smoke.subprocess, "run", side_effect=native) as run:
                    if tail > 8:
                        with self.assertRaises(smoke.SmokeBlocked):
                            smoke._invoke_independent_neutral_tail(Path("runner"), Path("public"), state, [0] * tail, work)
                        run.assert_not_called()
                    else:
                        actual = smoke._invoke_independent_neutral_tail(
                            Path("runner"), Path("public"), state, [0] * tail, work)
                        self.assertEqual(actual, final if tail else state)
                        self.assertEqual(run.call_count, int(tail > 0))
        for capture in (False, True):
            with self.subTest(capture=capture), tempfile.TemporaryDirectory() as temporary:
                work = Path(temporary)
                runner = work / "sdk_state_process"
                runner.write_bytes(b"synthetic executable identity")
                runner.chmod(0o700)
                def native(argv, **kwargs):
                    self.assertEqual(argv[1], "frontend-import")
                    self.assertEqual(Path(argv[3]).read_bytes(), state)
                    self.assertEqual(len(argv), 8 if capture else 6)
                    if capture:
                        self.assertEqual(argv[-2], "--final-state")
                        smoke.write_private_bytes(Path(argv[-1]), final, 1024 * 1024)
                    smoke.write_private_bytes(Path(argv[5]), b"fake trace checked separately", 100)
                    result = {"outcome": "pass", "frames": 4, "state_bytes": len(state)}
                    return subprocess.CompletedProcess(argv, 0,
                        b"STATE_FRONTEND_RESULT " + json.dumps(result).encode() + b"\n", b"")
                frames = [{"input_mask": 0, "cycle_delta": index * 202752} for index in range(1, 5)]
                with mock.patch.object(smoke.subprocess, "run", side_effect=native), \
                        mock.patch.object(smoke, "compare_frontend_trace", return_value={"raw_checked": True}):
                    result = smoke.invoke_frontend_native_witness(
                        runner, Path("public"), state, {"frames": frames}, work, "suffix", capture_final_state=capture)
                self.assertEqual(result.get("final_state"), final if capture else None)

    def test_policy_transaction_uses_independent_seed_startup_and_boundary_histories(self):
        for policy in ("restore-history", "preserve-current"):
            with self.subTest(policy=policy), tempfile.TemporaryDirectory() as temporary:
                self.run_policy_model(Path(temporary).resolve(), policy)

    def test_importer_independent_work_requires_positive_death(self):
        for policy in (None, "restore-history", "preserve-current"):
            with self.subTest(policy=policy), tempfile.TemporaryDirectory() as temporary:
                self.run_policy_model(Path(temporary).resolve(), policy)

    def test_importer_live_independent_work_would_spend_unchanged_budgets(self):
        for policy, hazard in (("restore-history", "startup-cap"),
                               ("preserve-current", "startup-cap"),
                               (None, "suffix-tail"),
                               ("restore-history", "suffix-tail"),
                               ("preserve-current", "suffix-tail")):
            with self.subTest(policy=policy, hazard=hazard), tempfile.TemporaryDirectory() as temporary:
                self.run_policy_model(Path(temporary).resolve(), policy, hazard=hazard)

    def test_importer_failed_lifecycle_prevents_deferred_work(self):
        for failure in ("quit", "nonzero", "alive", "process-set", "cleanup"):
            for policy in (None, "restore-history", "preserve-current"):
                with self.subTest(failure=failure, policy=policy), tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary).resolve()
                    with self.assertRaisesRegex(smoke.SmokeBlocked, "model lifecycle|fresh importer"):
                        self.run_policy_model(root, policy, lifecycle_failure=failure)

    def test_importer_postdeath_mismatches_fail_and_retain_log(self):
        for mismatch in ("startup", "restored", "effective", "suffix", "raw",
                         "video", "audio", "cycle_delta", "audio_frames"):
            with self.subTest(mismatch=mismatch), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary).resolve()
                with self.assertRaises(smoke.SmokeBlocked):
                    self.run_policy_model(root, "preserve-current", mismatch=mismatch)
                retained = root / "continuation-failure.log"
                self.assertTrue(retained.is_file(), "deferred rejection must retain importer observations")
                self.assertIn(b"MVS audio frame", retained.read_bytes())

    def test_importer_exit_tail_boundaries_remain_unchanged(self):
        for policy in ("restore-history", "preserve-current"):
            for tail_count in (0, 1, 8, 9):
                with self.subTest(policy=policy, tail_count=tail_count), tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary).resolve()
                    if tail_count > 8:
                        with self.assertRaisesRegex(smoke.SmokeBlocked, "eight-row neutral tail"):
                            self.run_policy_model(root, policy, tail_count=tail_count)
                    else:
                        self.run_policy_model(root, policy, tail_count=tail_count)

    def run_policy_model(self, root, policy, *, hazard=None, lifecycle_failure=None,
                         mismatch=None, tail_count=1):
        paths = {name: root / name for name in ("retroarch", "core", "observed", "witness", "game.zip", "public.gnmv")}
        for name, path in paths.items():
            path.write_bytes(name.encode())
        identity = {"core_sha256": smoke.sha256(paths["core"]),
                    "retroarch_executable_sha256": smoke.sha256(paths["retroarch"])}
        observed_digest = smoke.sha256(paths["observed"])
        a = self.public_update(bytes(65536), "A") if policy is not None else bytes(65536)
        def advance(sram, count):
            changed = bytearray(sram)
            # The private guest may overwrite public marker locations as well
            # as unrelated SRAM; no A/B classifier may become its oracle.
            changed[0] = (changed[0] + count) & 255
            changed[0x100] = (changed[0x100] + count) & 255
            return bytes(changed)
        historical = self.state(advance(a, 2), marker=11, private=True)
        export_final = self.state(advance(a, 3), marker=12, private=True)
        b = self.public_update(smoke.extract_mvs_save_ram(export_final), "B")
        startup = self.state(advance(b, 2), marker=20, private=True)
        boundary = (historical if policy != "preserve-current" else
                    self.state(smoke.extract_mvs_save_ram(startup), marker=11, private=True))
        final = self.state(advance(smoke.extract_mvs_save_ram(boundary), 4), marker=30, private=True)
        exit_state = (self.state(advance(smoke.extract_mvs_save_ram(final), tail_count),
                                 marker=31, private=True) if tail_count else final)
        owners, independent_calls, witness_inputs, seed_calls, events = [], [], [], [], []
        test = self
        class Frontend(smoke.OwnedContinuationFrontend):
            def start(self):
                self.is_importer = bool(owners)
                owners.append(self)
                self.process, self.pid, self.deadline = self, len(owners) + 10, time.monotonic() + 60
                self.returncode, self.saves = None, []
                self.rows = [0, 0] if self.is_importer else [0]
                self.config_digest = smoke.sha256(self.config)
                self.stdin, self.closed = self, False
                self._glueyneo_command_trace = []
                self.log.write_bytes(b"")
                self.process_log.write_bytes(b"")
                self.suffix = False
                self.measured_states = []
                self.reaped = self.positive_death = self.cleaned = self.cap_spent = False
                return self
            def ready(self, invocation):
                return {"first_video_sequence": 1, "observation_epoch": 1}
            def send(self, command):
                if self.cap_spent:
                    raise smoke.SmokeBlocked("observations", "model cached redraws exhausted unchanged frame cap")
                if command.startswith("PLAY_REPLAY_SLOT"):
                    self.suffix = True
                elif command == "FRAMEADVANCE":
                    self.rows.append([32, 0, 64, 0][len(self.rows) - 2] if self.is_importer else 0)
                elif command == "SAVE_STATE":
                    self.saves.append(("S", (1, len(self.rows))))
                    if not self.is_importer or len(self.saves) == (3 if policy is not None else 2):
                        self.rows.extend([0] * (tail_count if self.is_importer else 1))
            def write(self, payload):
                for command in payload.decode().splitlines():
                    self.send(command)
                return len(payload)
            def flush(self):
                pass
            def query(self, command):
                return "GET_STATUS PAUSED model" if command == "GET_STATUS" else command
            def quit(self, timeout):
                events.append(("quit", self.is_importer))
                if self.is_importer and lifecycle_failure == "quit":
                    raise smoke.SmokeBlocked("unload", "model lifecycle quit failed")
                self.returncode = 1 if self.is_importer and lifecycle_failure == "nonzero" else 0
                self.reaped = True
                events.append(("reap", self.is_importer))
                destination = (self.config.parent.parent if policy is not None else
                               self.config.parent) / "savefiles" / "game.srm"
                # The real frontend alone owns this write in production.
                destination.write_bytes(smoke.extract_mvs_save_ram(exit_state if self.is_importer else export_final))
                destination.chmod(0o600)
                return self.returncode
            def cleanup(self):
                if self.is_importer and lifecycle_failure == "cleanup":
                    raise smoke.SmokeBlocked("unload", "model lifecycle cleanup failed")
                self.cleaned = True
                events.append(("cleanup", self.is_importer))
        collector_logs = []
        class Collector:
            def __init__(self, process, log, invocation):
                self.invocation_id, self.process = invocation, process
                self.log = log
                collector_logs.append(log)
            def drain(self):
                owner = next(owner for owner in owners if owner.log == self.log)
                return [{"event_kind": "V", "sampled_mask": 0,
                         "successful_video_sequence": 2, "executed_cycles": 405504}]
        read_paths = []
        def raw_log(path, **_kwargs):
            read_paths.append(path)
            owner = next(owner for owner in owners if path in (owner.log, owner.process_log))
            return b"".join((f"glueyneo: MVS audio frame: {index} {mask} 202752 811 0 "
                             "135168 0 0 0 1 1 0 0 0 1 1 128 7000\n").encode()
                            for index, mask in enumerate(owner.rows, 1))
        def captured(path, *_args):
            owner = owners[-1]
            state = historical if not owner.is_importer else (
                startup if path.suffix == ".state1" else boundary
                if policy is not None and len(owner.saves) == 2 else final)
            if owner.is_importer and ((mismatch == "startup" and path.suffix == ".state1") or
                    (mismatch == "effective" and policy is not None and len(owner.saves) == 2) or
                    (mismatch == "suffix" and len(owner.saves) == (3 if policy is not None else 2))):
                state = test.state(smoke.extract_mvs_save_ram(state), marker=99, private=True)
            # Distinct actual observation object even when bytes match expected.
            state = bytes(bytearray(state))
            owner.measured_states.append(state)
            return {"container": RetroArchStateContainerTests._rastate(state), "mem": state,
                    "container_sha256": "a" * 64, "mem_sha256": hashlib.sha256(state).hexdigest()}
        writer_args = argparse.Namespace(content=paths["public.gnmv"], witness=paths["witness"])
        writer = {"args": writer_args,
                  "identity_tuple": (paths["retroarch"], paths["core"], paths["public.gnmv"], paths["observed"],
                                     identity, observed_digest, smoke.sha256(paths["witness"]), smoke.sha256(paths["public.gnmv"])),
                  "generator_sha256": "9" * 64, "content_role": "first-party-public-save-diagnostic",
                  "savefile_name": "game.srm"}
        def seed(args, **kwargs):
            test.assertIs(args, writer_args)
            test.assertEqual(kwargs["content"], paths["public.gnmv"])
            incoming = bytes(65536) if not seed_calls else smoke.extract_mvs_save_ram(export_final)
            test.assertEqual(kwargs["known_incoming_sram"], incoming)
            updated = a if not seed_calls else b
            seed_calls.append(kwargs)
            path = kwargs["savefiles"] / "game.srm"
            path.write_bytes(updated)
            path.chmod(0o600)
            return {"configuration_sha256": "8" * 64, "sha256": hashlib.sha256(updated).hexdigest(),
                    "state_mem": test.state(updated)}
        def assert_dead(kind):
            owner = owners[-1]
            if owner.is_importer:
                events.append((kind, True))
                if (hazard is not None and owner.returncode is None and
                        kind in ("decode", "full-state-comparison")):
                    # Hostile callback controls model frontend progress during
                    # native work; separate strict cases assert all full work
                    # is after death rather than short-circuiting that model.
                    return
                if hazard == "startup-cap" and kind == "startup" and owner.returncode is None:
                    # Ordinary pause can spend cached frontend video budget
                    # without publishing any additional guest/audio row.
                    test.assertEqual(owner.frame_limit,
                                     smoke.CONTINUATION_IMPORT_FRAME_CEILING)
                    owner.cap_spent = True
                    return
                if hazard == "suffix-tail" and kind == "suffix" and owner.returncode is None:
                    owner.rows.extend([0] * 9)
                    return
            test.assertEqual(owner.returncode, 0, f"{kind} requires normal frontend death")
            test.assertTrue(owner.reaped and owner.positive_death and owner.cleaned,
                            f"{kind} requires reap, positive death and completed cleanup")
        def independent(runner, bundle, context, work, **kwargs):
            assert_dead("startup" if len(independent_calls) else "export-prefix")
            independent_calls.append((context, kwargs))
            if len(independent_calls) == 1:
                test.assertEqual(kwargs["initial_sram"], a if policy is not None else None)
                state = historical
            else:
                test.assertEqual(kwargs["initial_sram"], b)
                test.assertEqual(context["masks"], [0] * 6)
                test.assertEqual(context["capture_frame"], 1)
                state = startup
            return {"state": state, "state_sha256": hashlib.sha256(state).hexdigest(),
                    "assertions": 3, "started_from_reset": True, "prefix_replayed": True,
                    "independent_processes": True, "trace_sha256": "7" * 64}
        def witness(runner, bundle, state, observed, work, stem, **kwargs):
            assert_dead("suffix")
            test.assertEqual(state, boundary)
            test.assertFalse(any(state is measured for measured in owners[-1].measured_states),
                             "the witness must never use the subject effective/startup snapshot")
            test.assertTrue(kwargs["capture_final_state"])
            witness_inputs.append(state)
            if observed["frames"] != expected_frames:
                raise smoke.SmokeBlocked("continuation-witness", "model raw four-frame output mismatch")
            return {"result": {"outcome": "pass"}, "final_state": final, "trace_sha256": "6" * 64,
                    "comparison": {"nonzero_audio_samples": 4, "nonzero_video_bytes": 4, "elapsed_cycles": 811008}}
        def tail(runner, bundle, state, masks, work):
            assert_dead("tail")
            if len(masks) > 8:
                raise smoke.SmokeBlocked("sram-policy", "model exceeds unchanged eight-row neutral tail")
            test.assertEqual(masks, [0] * (tail_count if len(owners) == 2 else 1))
            test.assertEqual(state, historical if len(owners) == 1 else final)
            return export_final if len(owners) == 1 else exit_state
        frames = [{"input_mask": mask, "cycle_delta": (index + 1) * 202752,
                   "audio_frames": 811, "video": b"video", "audio": b"audio"}
                  for index, mask in enumerate((32, 0, 64, 0))]
        expected_frames = copy.deepcopy(frames)
        observed = {"frames": frames, "restore": {"state": historical, "completed_frames": 2},
                    "paused_states": [{"state_bytes": len(boundary)}]}
        if mismatch == "raw":
            observed["frames"][0]["input_mask"] = 1
        elif mismatch in ("video", "audio"):
            observed["frames"][0][mismatch] = b"changed"
        elif mismatch in ("cycle_delta", "audio_frames"):
            observed["frames"][0][mismatch] += 1
        frozen_observed = copy.deepcopy(observed)
        decoded_logs = []
        def decoded(raw, **_kwargs):
            assert_dead("decode")
            if not decoded_logs:
                test.assertEqual([row["sampled_mask"] for row in
                                  smoke.parse_frontend_audio_frame_records(raw)],
                                 [0, 0, 32, 0, 64, 0],
                                 "the frozen four-frame stream must precede recovery rows")
            decoded_logs.append(raw)
            return observed
        real_matching = smoke.require_matching_frontend_mem
        def matching(actual, expected):
            assert_dead("full-state-comparison")
            return real_matching(actual, expected)
        def exited(process):
            if process.is_importer and lifecycle_failure == "alive":
                return False
            dead = process.returncode is not None
            if dead:
                process.positive_death = True
                events.append(("positive-death", process.is_importer))
            return dead
        def processes():
            return {999} if (owners and owners[-1].is_importer and
                             owners[-1].reaped and lifecycle_failure == "process-set") else set()
        restore_boundary_calls = []
        def restore_boundary(log, pre_pause_video, process, deadline, *,
                             previous_restores=0):
            restore_boundary_calls.append((log, pre_pause_video, previous_restores))
            return {"executed_cycles": 405504, "completed_frames": 2,
                    "payload_bytes": len(historical),
                    "successful_video_sequence": 2,
                    "restore_channel": "owned-logfile",
                    "restore_ordinal": previous_restores + 1,
                    "channel_identity": (1, 1),
                    "pre_pause_video": pre_pause_video}
        context = {"content": paths["game.zip"], "capture_frame": 1,
                   "masks": [0, 0, 32, 0, 64, 0], "scene": {"media_identity": {"bios_sha256": "5" * 64},
                   "scene_sha256": "4" * 64}, "importer_path": paths["witness"],
                   "importer_digest": smoke.sha256(paths["witness"])}
        args = argparse.Namespace(witness=paths["witness"], timeout=60)
        with contextlib.ExitStack() as stack:
            values = {
                "_private_state_scene": context,
                "_continuation_identity": (paths["retroarch"], paths["core"], paths["game.zip"], paths["observed"], identity,
                    observed_digest, smoke.sha256(paths["witness"]), smoke.sha256(paths["game.zip"])),
                "_validate_private_state_content_binding": None, "refuse_stacked_launch": None,
                "_prepare_private_policy_public_writer": writer, "_read_owned_process_start": "owned-start",
                "effective_frontend_configuration_sha256": "a" * 64,
                "_wait_for_private_paused_mvs_frontend": None, "sampled_mvs_masks": [0, 0],
                "completed_continuation_frame_count": 0,
                "wait_for_continuation_restore_states": [historical if mismatch != "restored" else startup],
                "wait_for_continuation_frame": None,
                "_revalidate_phase09_scene": None,
                "_private_state_identity": {}, "_phase09_scene_report": {}, "validate_fresh_process_lifecycle": {},
            }
            for name, value in values.items():
                stack.enter_context(mock.patch.object(smoke, name, return_value=value))
            stack.enter_context(mock.patch.object(
                smoke, "_wait_continuation_restore_boundary", side_effect=restore_boundary))
            stack.enter_context(mock.patch.object(
                smoke, "_wait_mvs_event",
                side_effect=AssertionError(
                    "the paused importer must not wait for a post-restore video")))
            stack.enter_context(mock.patch.object(smoke, "OwnedContinuationFrontend", Frontend))
            stack.enter_context(mock.patch.object(smoke, "MVSObservationCollector", Collector))
            for name, effect in (("read_frontend_log", raw_log), ("_wait_for_private_rastate", captured),
                    ("continuation_marker_records", lambda _raw: owners[-1].saves),
                    ("_wait_continuation_event_count", lambda *_args, **_kwargs: owners[-1].saves),
                    ("frontend_exited", exited), ("running_retroarch_pids", processes),
                    ("parse_continuation_observations", decoded),
                    ("require_matching_frontend_mem", matching),
                    ("_run_sram_seed_frontend", seed), ("invoke_independent_reset_prefix_state", independent),
                    ("invoke_frontend_native_witness", witness), ("_invoke_independent_neutral_tail", tail)):
                stack.enter_context(mock.patch.object(smoke, name, side_effect=effect))
            replay = mock.Mock(continuation_alignment=mock.Mock(return_value={}))
            stack.enter_context(mock.patch.object(smoke.importlib, "import_module", return_value=replay))
            try:
                result = smoke._run_private_state_transaction(args, root, {"invocation_id": "a" * 24},
                    sram_policy=policy, production_control={"frontend_unloaded": True, "identity": identity})
            finally:
                test.assertEqual(observed, frozen_observed, "subject raw observations must remain frozen")
                if lifecycle_failure is not None:
                    test.assertEqual(len(independent_calls), 1,
                                     "failed importer lifecycle must prevent startup reconstruction")
                    test.assertEqual(witness_inputs, [], "failed importer lifecycle must prevent suffix work")
                    test.assertEqual(decoded_logs, [], "failed importer lifecycle must prevent full raw decoding")
                if mismatch is not None:
                    test.assertTrue(owners[-1].positive_death and owners[-1].cleaned,
                                    "full comparisons must reject only after positive death and cleanup")
        self.assertEqual(result["status"], "pass")
        self.assertEqual(len(seed_calls), 2 if policy is not None else 0)
        self.assertEqual(len(independent_calls), 2 if policy is not None else 1)
        self.assertEqual(len(witness_inputs), 1)
        importer_events = [kind for kind, is_importer in events if is_importer]
        self.assertEqual(importer_events[:4], ["quit", "reap", "positive-death", "cleanup"])
        self.assertTrue(all(owner.returncode == 0 and not owner.cap_spent for owner in owners))
        importer = owners[-1]
        self.assertTrue(restore_boundary_calls, "the importer must derive its restore boundary")
        boundary_log, boundary_video, previous_restores = restore_boundary_calls[-1]
        self.assertEqual(boundary_log, importer.log,
                         "the restore marker must be observed on the flushed owned logfile")
        self.assertEqual(previous_restores, 0,
                         "the boundary must count restores emitted before LOAD_STATE")
        self.assertEqual(boundary_video["successful_video_sequence"], 2)
        self.assertIn(importer.log, collector_logs,
                      "the MVS collector must read the flushed owned logfile")
        self.assertNotIn(importer.process_log, collector_logs,
                         "the buffered process-output mirror must not drive live MVS observation")
        self.assertIn(importer.log, read_paths,
                      "the pre-suffix frame guard must read the flushed owned logfile")
        self.assertNotIn(importer.process_log, read_paths,
                         "the buffered process-output mirror must not drive the live frame guard")
        if policy is not None:
            self.assertTrue(result["sram_history"]["sram_policy_applied_before_suffix"])
        return result


class ContinuationRestoreBoundaryTests(unittest.TestCase):
    """A paused importer binds restore to its synchronous marker, not to video."""

    @staticmethod
    def _process():
        return mock.Mock(returncode=None, pid=4242)

    def test_live_restore_marker_is_observed_on_the_flushed_owned_log(self):
        # The synchronous continuation R marker is emitted from retro_unserialize
        # and reaches the flushed owned logfile while the child is still alive.
        # The marker arrives during the wait, not before it starts.
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(b"")
            process = self._process()
            clock = [0.0]
            calls = [0]
            def alive(_process):
                calls[0] += 1
                if calls[0] == 2:
                    log.write_bytes(
                        b"[libretro INFO] glueyneo: continuation R 224113 6 1216516\n")
                return False
            with mock.patch.object(smoke, "frontend_exited", side_effect=alive), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                    mock.patch.object(smoke.time, "sleep",
                                      side_effect=lambda seconds: clock.__setitem__(
                                          0, clock[0] + max(seconds, 0.5))):
                boundary = smoke._wait_continuation_restore_boundary(
                    log, {"successful_video_sequence": 40}, process, 10.0)
            self.assertIsNone(process.returncode, "the marker must be observed before exit")
            self.assertGreaterEqual(calls[0], 2, "the marker must arrive during the wait")
        self.assertEqual(boundary["executed_cycles"], 1216516)
        self.assertEqual(boundary["completed_frames"], 6)
        self.assertEqual(boundary["payload_bytes"], 224113)
        self.assertEqual(boundary["successful_video_sequence"], 40)
        self.assertEqual(boundary["restore_channel"], "owned-logfile")
        self.assertIsInstance(boundary["channel_identity"], tuple)
        self.assertEqual(len(boundary["channel_identity"]), 2)

    def test_buffered_mirror_only_marker_does_not_satisfy_the_live_wait(self):
        # The child's macOS stdout mirror is fully buffered. A marker that exists
        # only in process-output.log must not be reported as a live observation.
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            log = work / "retroarch.log"
            log.write_bytes(b"")
            (work / "process-output.log").write_bytes(
                b"[libretro INFO] glueyneo: continuation R 224113 6 1216516\n")
            clock = [0.0]
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                    mock.patch.object(smoke.time, "sleep",
                                      side_effect=lambda seconds: clock.__setitem__(
                                          0, clock[0] + max(seconds, 0.5))):
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked, "state operation was not observed"):
                    smoke._wait_continuation_restore_boundary(
                        log, {"successful_video_sequence": 40}, self._process(), 1.0)

    def test_paused_buffered_restore_without_mvs_video_reproduces_the_old_failure(self):
        # Control: the old wait required an MVS R video record that a paused
        # importer never emits; it must keep failing closed rather than return
        # a synthetic success.
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            collector = smoke.MVSObservationCollector(None, log, "old-failure")
            log.write_bytes(b"[libretro INFO] glueyneo: continuation R 224113 6 1216516\n")
            clock = [0.0]
            with mock.patch.object(smoke, "frontend_exited", return_value=False), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                    mock.patch.object(smoke.time, "sleep",
                                      side_effect=lambda seconds: clock.__setitem__(
                                          0, clock[0] + max(seconds, 0.5))):
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked, "selected scene did not reach"):
                    smoke._wait_mvs_event(collector, "R", 1.0)

    def test_restore_boundary_requires_a_pre_pause_video_record(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(
                b"[libretro INFO] glueyneo: continuation R 224113 6 1216516\n")
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked, "pre-pause video boundary"):
                    smoke._wait_continuation_restore_boundary(
                        log, None, self._process(), time.monotonic() + 2.0)
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked, "pre-pause video boundary"):
                    smoke._wait_continuation_restore_boundary(
                        log, {"successful_video_sequence": 0},
                        self._process(), time.monotonic() + 2.0)

    def test_restore_boundary_rejects_a_marker_without_positive_cycles(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(
                b"[libretro INFO] glueyneo: continuation R 224113 6 0\n")
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                with self.assertRaisesRegex(
                        smoke.SmokeBlocked, "positive executed-cycle witness"):
                    smoke._wait_continuation_restore_boundary(
                        log, {"successful_video_sequence": 40},
                        self._process(), time.monotonic() + 2.0)

    def test_restore_boundary_uses_the_first_new_marker_after_load(self):
        # An earlier R on the same channel must not satisfy the post-load wait.
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(
                b"[libretro INFO] glueyneo: continuation R 111 4 500\n"
                b"[libretro INFO] glueyneo: continuation R 224113 6 1216516\n")
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                boundary = smoke._wait_continuation_restore_boundary(
                    log, {"successful_video_sequence": 40},
                    self._process(), time.monotonic() + 2.0, previous_restores=1)
        self.assertEqual(boundary["executed_cycles"], 1216516)
        self.assertEqual(boundary["payload_bytes"], 224113)
        self.assertEqual(boundary["restore_ordinal"], 2)

    def test_live_restore_wait_rejects_a_replaced_channel(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(b"noise\n")
            clock = [0.0]
            calls = [0]
            def alive(_process):
                calls[0] += 1
                if calls[0] == 2:
                    replacement = log.with_name("replacement.log")
                    replacement.write_bytes(
                        b"[libretro INFO] glueyneo: continuation R 224113 6 1216516\n")
                    replacement.replace(log)
                return False
            with mock.patch.object(smoke, "frontend_exited", side_effect=alive), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                    mock.patch.object(smoke.time, "sleep",
                                      side_effect=lambda seconds: clock.__setitem__(
                                          0, clock[0] + max(seconds, 0.5))):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "replaced"):
                    smoke._wait_continuation_restore_boundary(
                        log, {"successful_video_sequence": 40}, self._process(), 10.0)

    def test_live_restore_wait_rejects_a_truncated_channel(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(b"noise\n")
            clock = [0.0]
            calls = [0]
            def alive(_process):
                calls[0] += 1
                if calls[0] == 2:
                    log.write_bytes(b"")
                return False
            with mock.patch.object(smoke, "frontend_exited", side_effect=alive), \
                    mock.patch.object(smoke.time, "monotonic", side_effect=lambda: clock[0]), \
                    mock.patch.object(smoke.time, "sleep",
                                      side_effect=lambda seconds: clock.__setitem__(
                                          0, clock[0] + max(seconds, 0.5))):
                with self.assertRaisesRegex(smoke.SmokeBlocked, "truncated"):
                    smoke._wait_continuation_restore_boundary(
                        log, {"successful_video_sequence": 40}, self._process(), 10.0)

    def test_read_frontend_log_binds_the_expected_identity_to_the_read(self):
        # The identity check must be inside the same open as the read; a
        # replacement between a caller's lstat and this read is rejected.
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(b"old\n")
            info = log.lstat()
            old_identity = (info.st_dev, info.st_ino)
            replacement = log.with_name("replacement.log")
            replacement.write_bytes(b"new\n")
            replacement.replace(log)
            with self.assertRaisesRegex(smoke.SmokeBlocked, "replaced before read"):
                smoke.read_frontend_log(log, expected_identity=old_identity)
            self.assertEqual(smoke.read_frontend_log(log), b"new\n")

    def test_bounded_read_returns_the_identity_that_supplied_the_bytes(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(b"data\n")
            info = log.lstat()
            data, identity = smoke._read_frontend_log_with_identity(log)
        self.assertEqual(data, b"data\n")
        self.assertEqual(identity, (info.st_dev, info.st_ino))

    def test_read_frontend_log_rejects_a_missing_bound_path(self):
        # A bound read must not treat a removed channel as empty evidence.
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "retroarch.log"
            log.write_bytes(b"noise\n")
            info = log.lstat()
            identity = (info.st_dev, info.st_ino)
            log.unlink()
            with self.assertRaisesRegex(smoke.SmokeBlocked, "disappeared before read"):
                smoke.read_frontend_log(log, expected_identity=identity)
            self.assertEqual(smoke.read_frontend_log(log), b"")

    def test_live_restore_wait_rejects_non_regular_and_oversized_channels(self):
        with tempfile.TemporaryDirectory() as temporary:
            work = Path(temporary)
            directory = work / "channel"
            directory.mkdir()
            oversized = work / "oversized.log"
            with oversized.open("wb") as stream:
                stream.truncate(smoke.MVS_FRONTEND_LOG_LIMIT + 1)
            with mock.patch.object(smoke, "frontend_exited", return_value=False):
                for path in (directory, oversized):
                    with self.subTest(path=path.name), self.assertRaisesRegex(
                            smoke.SmokeBlocked, "bounded regular file"):
                        smoke._wait_continuation_restore_boundary(
                            path, {"successful_video_sequence": 40},
                            self._process(), time.monotonic() + 2.0)


class ContinuationFrameCeilingTests(unittest.TestCase):
    """The fresh importer must use the established frontend frame ceiling."""

    def test_fresh_importer_uses_the_established_frontend_ceiling(self):
        self.assertEqual(smoke.CONTINUATION_IMPORT_FRAME_CEILING, 3660)
        self.assertLessEqual(smoke.CONTINUATION_IMPORT_FRAME_CEILING, 8192)
        self.assertGreater(smoke.CONTINUATION_IMPORT_FRAME_CEILING,
                           smoke.PROCESS_LOCAL_SEED_HOLD_FRAMES)
        tools_path = REPOSITORY_ROOT / "tools" / "mvs"
        if str(tools_path) not in sys.path:
            sys.path.insert(0, str(tools_path))
        import qualify_local_lb2 as route
        self.assertEqual(smoke.CONTINUATION_IMPORT_FRAME_CEILING,
                         route.MAX_FRONTEND_FRAMES)


if __name__ == "__main__":
    unittest.main()
