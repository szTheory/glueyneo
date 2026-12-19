#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Always-on controls for the opt-in private Last Blade 2 wrapper.

These controls run without any private media. They prove that the wrapper
refuses inputs outside ``local/`` and every symlink or non-regular input,
creates private directories and files with the required permissions and
exclusive creation, redacts a synthetic private path, refuses a survivor in a
public sink, and prints only a fixed label and outcome.

Platform limit: Windows does not model POSIX group/other permission bits, so the
exact 0o700/0o600 mode assertions and the POSIX symlink control are gated to
hosts where the kernel enforces them. Exclusive creation is still asserted
everywhere, and the private wrapper records ``posix_mode_bits`` in its receipt.
"""

from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_lf_harness_private as wrapper  # noqa: E402


class PrivateWrapperControls(unittest.TestCase):
    def test_input_outside_local_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "local").mkdir()
            outside = root / "outside.zip"
            outside.write_bytes(b"synthetic")
            with self.assertRaises(wrapper.WrapperError):
                wrapper.resolve_local_input(root, outside)

    def test_symlinked_input_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            local = root / "local"
            local.mkdir()
            target = local / "target.zip"
            target.write_bytes(b"synthetic")
            link = local / "link.zip"
            try:
                os.symlink(target, link)
            except (OSError, NotImplementedError) as error:
                self.skipTest(
                    f"symlinks are unavailable on this host: {error.__class__.__name__}")
            with self.assertRaises(wrapper.WrapperError):
                wrapper.resolve_local_input(root, link)

    def test_symlinked_local_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            real = root / "real-local"
            real.mkdir()
            game = real / "game.zip"
            game.write_bytes(b"synthetic")
            try:
                (root / "local").symlink_to(real, target_is_directory=True)
            except (OSError, NotImplementedError) as error:
                self.skipTest(
                    f"symlinks are unavailable on this host: {error.__class__.__name__}")
            with self.assertRaises(wrapper.WrapperError):
                wrapper.resolve_local_input(root, game)
            with self.assertRaises(wrapper.WrapperError):
                wrapper.create_private_dir(root, "unit")

    def test_non_regular_input_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            local = root / "local"
            local.mkdir()
            directory = local / "directory.zip"
            directory.mkdir()
            with self.assertRaises(wrapper.WrapperError):
                wrapper.resolve_local_input(root, directory)

    def test_oversized_input_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            local = root / "local"
            local.mkdir()
            oversized = local / "oversized.zip"
            with oversized.open("wb") as stream:
                stream.truncate(wrapper.MAX_INPUT_BYTES + 1)
            with self.assertRaises(wrapper.WrapperError):
                wrapper.resolve_local_input(root, oversized)

    def test_inside_local_input_resolves(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            local = root / "local"
            local.mkdir()
            game = local / "game.zip"
            game.write_bytes(b"synthetic")
            self.assertEqual(wrapper.resolve_local_input(root, game),
                             game.resolve())

    @unittest.skipUnless(os.name == "posix",
                         "POSIX mode bits are not modelled on Windows")
    def test_private_directory_is_owner_only(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = wrapper.create_private_dir(root, "unit")
            self.assertTrue(directory.is_dir())
            self.assertEqual(stat.S_IMODE(directory.lstat().st_mode), 0o700)

    def test_private_file_is_exclusive_and_0600_on_posix(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = wrapper.create_private_dir(root, "unit")
            path = directory / "receipt.json"
            wrapper.create_private_file(path, b"{}\n")
            # Windows models only the read-only attribute, not POSIX group and
            # other bits, so the exact 0o600 check is limited to POSIX hosts.
            # The exclusive-create refusal is platform independent.
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(path.lstat().st_mode), 0o600)
            self.assertEqual(path.read_bytes(), b"{}\n")
            with self.assertRaises(wrapper.WrapperError):
                wrapper.create_private_file(path, b"again\n")

    def test_synthetic_private_path_is_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = wrapper.create_private_dir(root, "unit")
            text = f"evidence at {root}/local/qualification/unit/private.trace\n"
            redacted = wrapper.redact_text(text, root, directory)
            self.assertNotIn(str(root), redacted)

    def test_public_scan_rejects_a_survivor(self) -> None:
        with self.assertRaises(Exception):
            wrapper.ensure_public("see /Users/private-person/private/file",
                                  Path("/tmp"), Path("/tmp"))

    def test_outcome_printer_emits_no_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                wrapper.emit_outcome("pass")
            output = buffer.getvalue().strip()
            self.assertEqual(output, f"{wrapper.FIXED_LABEL}: pass")
            self.assertNotIn(temp, output)
            self.assertNotIn(os.sep + "Users", output)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="repository root (controls use temporary roots)")
    _args, _remaining = parser.parse_known_args()
    unittest.main(argv=[sys.argv[0], *_remaining], verbosity=2)
