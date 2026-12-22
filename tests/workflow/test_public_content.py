#!/usr/bin/env python3
"""Fail-closed public content and rights inventory controls."""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import subprocess
from pathlib import Path
import sys
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import public_content as content  # noqa: E402
import release_manifest as release  # noqa: E402
import verify_sdk  # noqa: E402
import verify_playable as playable  # noqa: E402


PHASE08_PUBLIC_SOURCE_INPUTS = {
    ".github/workflows/ci.yml", ".github/workflows/release.yml",
    "CMakeLists.txt", "README.md", "cmake/GlueyneoBuildIdentity.cmake", "cmake/glueyneo_build_identity.h.in",
    "docs/first-play.md", "docs/first-playable-build.md",
    "docs/frontend-continuation.md", "docs/mvs-media.md",
    "docs/native-save.md", "docs/native-state.md", "docs/ownership-and-errors.md",
    "docs/releasing.md", "docs/testing.md",
    "src/host/mvs_archive.c", "src/host/mvs_archive.h",
    "src/instance.c", "src/libretro/glueyneo_libretro.info",
    "src/libretro/libretro_core.c", "src/sdk_private.h",
    "tests/consumers/check_package.py", "tests/consumers/test_check_package.py",
    "tests/consumers/test_delivery_contract.py", "tests/consumers/test_release_consumer.py",
    "tests/fixture/public_save_guest.c", "tests/fixture/public_sound_guest.c",
    "tests/libretro/callback_harness.c", "tests/libretro/frontend_observer_test.py",
    "tests/libretro/retroarch_smoke.py", "tests/libretro/state_safety.c",
    "tests/libretro/test_frontend_registration.py", "tests/libretro/test_frontend_replay.py",
    "tests/libretro/test_retroarch_smoke.py", "tests/mvs/fuzz_import.c",
    "tests/mvs/test_mvs.c", "tests/mvs/test_mvs_qualification.py",
    "tests/sdk/state_process.c", "tests/support/portable_stdio.h",
    "tests/sdk/test_matrix_evidence.py",
    "tests/workflow/test_build_identity.py", "tests/workflow/test_ci_policy.py", "tests/workflow/test_phase08_completion.py",
    "tests/workflow/test_public_content.py", "tests/workflow/test_release_identity.py",
    "tests/workflow/test_release_recovery.py",
    "tools/mvs/frontend_replay.py", "tools/mvs/mvs_import.c",
    "tools/mvs/qualify_local_boot.py", "tools/public_content.py",
    "tools/release_manifest.py", "tools/release_state.py",
    "tools/verify_playable.py", "tools/verify_sdk.py",
    "tools/sdk_evidence.py",
    "tools/workflow/ci_policy.py", "tools/workflow/phase08_completion.py",
}


class PublicContentTests(unittest.TestCase):
    def test_current_source_dispositions_bind_path_bytes_and_rule(self) -> None:
        for (path, digest), disposition in content.SOURCE_FINDING_DISPOSITIONS.items():
            with self.subTest(path=path):
                data = (ROOT / path).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
                for location in (path, "glueyneo-source/" + path):
                    result = content.scan_bytes(data, location)
                    self.assertEqual(result["findings"], [])
                    self.assertEqual(set(result["dispositions"][0]["rules"]), disposition["rules"])
                self.assertTrue(content.scan_bytes(data + b"\n", path)["findings"])
                self.assertTrue(content.scan_bytes(data, "ci-log-1")["findings"])
                self.assertTrue(content.scan_bytes(data, "other/" + path)["findings"])
        license_data = (ROOT / "third_party/zlib/LICENSE").read_bytes()
        for variant in ("static", "shared"):
            location = f"glueyneo-sdk-9.8.7/{variant}/share/licenses/Glueyneo/zlib/LICENSE"
            result = content.scan_bytes(license_data, location)
            self.assertEqual(result["findings"], [])
            self.assertEqual(result["dispositions"][0]["rules"], ["private-identity"])
            self.assertTrue(content.scan_bytes(license_data + b"\n", location)["findings"])
        for location in (
            "ci-log-1",
            "glueyneo-sdk-9.8.7/static/share/licenses/Other/zlib/LICENSE",
            "other/third_party/zlib/LICENSE",
        ):
            self.assertTrue(content.scan_bytes(license_data, location)["findings"])
        crlf_license = license_data.replace(b"\n", b"\r\n")
        self.assertEqual(crlf_license.replace(b"\r\n", b"\n"), license_data)
        for location in (
            "third_party/zlib/LICENSE",
            "glueyneo-source/third_party/zlib/LICENSE",
            "glueyneo-sdk-9.8.7/static/share/licenses/Glueyneo/zlib/LICENSE",
            "glueyneo-sdk-9.8.7/shared/share/licenses/Glueyneo/zlib/LICENSE",
        ):
            self.assertTrue(content.scan_bytes(crlf_license, location)["findings"])

    def test_public_tooling_is_inside_the_scan_roots(self) -> None:
        tracked = subprocess.run(
            ["git", "ls-files", "-z", "--", "tools"], cwd=ROOT,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        tool_paths = {raw.decode("utf-8") for raw in tracked.stdout.split(b"\0")
                      if raw}
        self.assertTrue(tool_paths)
        scanned = set(content._git_source_paths(ROOT))
        self.assertEqual(tool_paths - scanned, set())
        for path in ("tools/mvs/make_corpus.py", "tools/mvs/qualify_runner.py",
                     "tools/mvs/corpus_run.py", "tools/sdk_evidence.py",
                     "tools/verify_sdk.py"):
            with self.subTest(path=path):
                self.assertTrue(any(path == root or path.startswith(root + "/")
                                    for root in content.SOURCE_PATHS), path)
                self.assertTrue(any(path == root or path.startswith(root + "/")
                                    for root in release.SOURCE_PATHS), path)
        self.assertEqual(tuple(content.SOURCE_PATHS), release.SOURCE_PATHS)
        canary = b'{"note":"' + b"/Users/" + b'owner/game.zip"}'
        self.assertTrue(content.scan_bytes(
            canary, "tools/mvs/make_corpus.py")["findings"])
        # The redaction detector's own generic-root table is a bound false
        # positive at its exact current bytes only.
        private_paths = (ROOT / "tools/private_paths.py").read_bytes()
        result = content.scan_bytes(private_paths, "tools/private_paths.py")
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["dispositions"][0]["rules"], ["personal-path"])
        self.assertTrue(content.scan_bytes(
            private_paths + b"\n", "tools/private_paths.py")["findings"])

    def test_source_scan_tracks_release_archive_policy(self) -> None:
        self.assertEqual(tuple(content.SOURCE_PATHS), release.SOURCE_PATHS)
        self.assertIn(".github/workflows", content.REPOSITORY_PATHS)
        self.assertIn("release-please-config.json", content.REPOSITORY_PATHS)
        self.assertNotIn(".github/workflows", content.SOURCE_PATHS)
        # The pinned SingleStepTests fixture is publication-scanned but never a
        # release-archive input or runtime dependency.
        self.assertIn("third_party/singlestep-m68000", content.REPOSITORY_PATHS)
        self.assertNotIn("third_party/singlestep-m68000", content.SOURCE_PATHS)
        self.assertNotIn("third_party/singlestep-m68000", release.SOURCE_PATHS)

    def test_corpus_paths_are_public_and_release_registered(self) -> None:
        public = (
            "corpus/baseline", "corpus/coverage", "corpus/generated",
            "corpus/inventory", "corpus/manifests", "corpus/schema",
        )
        for path in public:
            with self.subTest(path=path):
                self.assertIn(path, content.SOURCE_PATHS)
                self.assertIn(path, release.SOURCE_PATHS)
        # The pinned metadata is published and scanned, but never shipped in the
        # release source archive; its generated outputs are tracked instead.
        self.assertIn("corpus/source", content.REPOSITORY_PATHS)
        self.assertNotIn("corpus/source", content.SOURCE_PATHS)
        self.assertNotIn("corpus/source", release.SOURCE_PATHS)

        # A synthetic corpus manifest that names a local path or a private
        # identity is rejected by the same scanner that covers the tracked data.
        # The canaries are assembled at runtime so this source file does not
        # itself contain a literal the detector flags.
        canaries = (
            b'{"note":"' + b"/Users/" + b'private/game.zip"}',
            b'{"note":"' + b"/home/" + b'private/game.zip"}',
            b'{"note":"' + b"https://" + b"user:secret@" + b'private-host.invalid/game"}',
            b'{"note":"' + b"owner@" + b'private-corp.net"}',
        )
        for canary in canaries:
            with self.subTest(canary=canary[:24]):
                self.assertTrue(content.scan_bytes(
                    canary, "corpus/manifests/canary.json")["findings"])
        clean = b'{"schema":"mvs-set-manifest/v1","set_id":"lresort"}'
        self.assertEqual(content.scan_bytes(
            clean, "corpus/manifests/canary.json")["findings"], [])

    def test_complete_current_inventory_matches_current_candidate_paths(self) -> None:
        paths = content._git_source_paths(ROOT)
        actual = {
            path for path in paths
            if content._is_rights_candidate(path)
        }
        inventory = content.load_rights_inventory(ROOT)
        declared = {item["path"] for item in inventory["items"]}
        self.assertEqual(declared, actual)
        self.assertEqual(content.validate_repository_inventory(ROOT)["items"], len(actual))

    def test_frontend_source_identity_covers_current_phase08_public_inputs(self) -> None:
        manifest = json.loads((ROOT / "tests/fixture/rights-manifest.json").read_text(encoding="utf-8"))
        frontend = manifest["frontend_continuation"]
        current = set(verify_sdk.FRONTEND_PHASE_SOURCE_FILES)
        missing = PHASE08_PUBLIC_SOURCE_INPUTS - current
        self.assertEqual(missing, set(), f"frontend provenance omitted current Phase 08 inputs: {sorted(missing)}")
        self.assertTrue(PHASE08_PUBLIC_SOURCE_INPUTS <= set(verify_sdk.FRONTEND_SOURCE_PATHS))
        self.assertEqual(current, {row["path"] for row in frontend["source_files"]})
        self.assertIn("tests/workflow/test_phase08_completion.py", content.TEST_SOURCE_PATHS)

        self.assertGreater(verify_sdk.validate_frontend_phase_provenance_contract(manifest, ROOT), len(current))

    def test_frontend_provenance_mutations_have_positive_coverage(self) -> None:
        result = verify_sdk.frontend_provenance_checks(ROOT)
        self.assertGreater(result["source_files"], 0)
        self.assertGreater(result["mutation_controls"], 0)
        self.assertGreater(result["assertions"], result["source_files"])

    # ---- CR-01: pin-only post-squash allowlist tolerance ----

    @staticmethod
    def _git(cwd: Path, *arguments: str) -> str:
        return subprocess.run(
            ["git", "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *arguments],
            check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.strip()

    def _commit(self, repo: Path, message: str, *paths: str) -> str:
        self._git(repo, "add", "--", *paths)
        self._git(repo, "commit", "-q", "-m", message)
        return self._git(repo, "rev-parse", "HEAD")

    @staticmethod
    def _read_inventory(root: Path) -> list[dict[str, object]]:
        text = (root / playable.RIGHTS_INVENTORY).read_text(encoding="utf-8")
        return json.loads(re.search(r"```json\s*\n(.*?)\n```", text, re.DOTALL).group(1))["items"]

    def _write_inventory(self, root: Path, items: list[dict[str, object]]) -> None:
        (root / "docs").mkdir(exist_ok=True)
        (root / playable.RIGHTS_INVENTORY).write_text(
            "# Inventory\n\n```json\n" + json.dumps({"schema": 1, "items": items}) + "\n```\n",
            encoding="utf-8")

    @staticmethod
    def _write_allowlist(root: Path, rows: list[dict[str, str]], base: str) -> None:
        (root / "docs").mkdir(exist_ok=True)
        (root / playable.HISTORY_ALLOWLIST).write_text(json.dumps({
            "schema": 1, "scope": playable.HISTORY_ALLOWLIST_SCOPE, "base_revision": base,
            "rows": rows}, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    @staticmethod
    def _set_allowlist_row(root: Path, key: str, **fields: str) -> None:
        path = root / playable.HISTORY_ALLOWLIST
        document = json.loads(path.read_text(encoding="utf-8"))
        row = next(row for row in document["rows"] if row["key"] == key)
        row.update(fields)
        path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def _pin_only_fixture(self) -> SimpleNamespace:
        """A squashed single-branch clone whose only allowlist delta is the rights-manifest pin rebind."""
        temporary = tempfile.TemporaryDirectory(prefix="public-content-pin-only-")
        self.addCleanup(temporary.cleanup)
        base_dir = Path(temporary.name)
        repo = base_dir / "repo"
        repo.mkdir()
        self._git(repo, "init", "-q", "-b", "main")
        (repo / "base.txt").write_text("base\n", encoding="utf-8")
        base = self._commit(repo, "base", "base.txt")
        self._git(repo, "checkout", "-q", "-b", "feature")

        source_path = "tests/source.c"
        source_bytes = b"source bytes\n"
        (repo / source_path).parent.mkdir(parents=True, exist_ok=True)
        (repo / source_path).write_bytes(source_bytes)
        recipe = repo / playable.HISTORICAL_RECIPE_ORIGIN_PATH
        recipe.parent.mkdir(parents=True, exist_ok=True)
        recipe.write_text("historical recipe\n", encoding="utf-8")
        helpers = sorted(playable.HISTORICAL_SAMPLE_ORIGIN_PATHS)
        for helper in helpers:
            (repo / helper).write_bytes(f"helper {helper}\n".encode())
        source_revision = self._commit(
            repo, "source", source_path, playable.HISTORICAL_RECIPE_ORIGIN_PATH, *helpers)

        manifest_path = playable.FIXTURE_RIGHTS_MANIFEST.as_posix()
        manifest = {
            "mvs_save_fixture": {
                "generator_source": {
                    "path": source_path, "source_revision": source_revision,
                    "sha256": hashlib.sha256(source_bytes).hexdigest(), "bytes": len(source_bytes),
                    "license": "MIT", "notice": "LICENSE", "provenance": "fixture source",
                },
                "recipe_origin": {
                    "path": playable.HISTORICAL_RECIPE_ORIGIN_PATH, "source_revision": base,
                    "description": "Immutable historical recipe origin, not a current source fingerprint.",
                },
            },
            "frontend_continuation": {"public_fixture_ancestry": {"recipe_origin_revision": base}},
            "sample_owned_helper": {"origin_sources": [
                {"path": path, "source_revision": source_revision,
                 "sha256": hashlib.sha256((repo / path).read_bytes()).hexdigest(),
                 "bytes": (repo / path).stat().st_size}
                for path in helpers]},
        }
        manifest_file = repo / manifest_path
        manifest_file.parent.mkdir(parents=True)
        manifest_file.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        manifest_revision = self._commit(repo, "manifest", manifest_path)

        outer = {
            "path": manifest_path, "sha256": hashlib.sha256(manifest_file.read_bytes()).hexdigest(),
            "kind": "fixture-rights-manifest", "license": "MIT", "rights": "affirmative",
            "source_revision": manifest_revision, "provenance": "fixture manifest", "notice": "LICENSE",
        }
        source_item = {
            "path": source_path, "sha256": hashlib.sha256(source_bytes).hexdigest(), "kind": "test",
            "license": "MIT", "rights": "original", "source_revision": source_revision,
            "provenance": "fixture source", "notice": "LICENSE",
        }
        self._write_inventory(repo, [outer, source_item])
        self._commit(repo, "inventory", playable.RIGHTS_INVENTORY.as_posix())
        self._write_allowlist(repo, [
            {"kind": "rights", "key": manifest_path, "revision": manifest_revision,
             "pin": playable._canonical_digest(outer)},
            {"kind": "rights", "key": source_path, "revision": source_revision,
             "pin": playable._canonical_digest(source_item)},
        ], base)
        self._commit(repo, "allowlist", playable.HISTORY_ALLOWLIST.as_posix())

        self._git(repo, "checkout", "-q", "main")
        self._git(repo, "merge", "--squash", "feature")
        self._git(repo, "commit", "-q", "-m", "squash feature")
        clone = base_dir / "clone"
        self._git(base_dir, "clone", "-q", "--no-local", "--single-branch", "--branch", "main",
                  str(repo), str(clone))
        return SimpleNamespace(clone=clone, base=base, manifest_path=manifest_path, source_path=source_path)

    def _pin_only_rebind(self, root: Path, fixture: SimpleNamespace) -> str:
        """Rebind the manifest, inventory item and allowlist row to one new commit (the tolerated delta)."""
        manifest_file = root / fixture.manifest_path
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        manifest["mvs_save_fixture"]["generator_source"]["provenance"] = "rebound provenance"
        manifest_file.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        manifest_commit = self._commit(root, "rebind manifest", fixture.manifest_path)
        items = self._read_inventory(root)
        outer = next(item for item in items if item["path"] == fixture.manifest_path)
        outer["sha256"] = hashlib.sha256(manifest_file.read_bytes()).hexdigest()
        outer["bytes"] = manifest_file.stat().st_size
        outer["source_revision"] = manifest_commit
        self._write_inventory(root, items)
        self._commit(root, "update inventory", playable.RIGHTS_INVENTORY.as_posix())
        self._set_allowlist_row(root, fixture.manifest_path,
                                revision=manifest_commit, pin=playable._canonical_digest(outer))
        self._commit(root, "update allowlist", playable.HISTORY_ALLOWLIST.as_posix())
        return manifest_commit

    @staticmethod
    def _run_playable_cli(root: Path, *arguments: str) -> tuple[int, str, str]:
        with mock.patch.object(playable, "ROOT", root), \
                mock.patch.object(sys, "argv", ["verify_playable.py", *arguments]), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as stdout, \
                mock.patch("sys.stderr", new_callable=io.StringIO) as stderr:
            status = playable.main()
        return status, stdout.getvalue(), stderr.getvalue()

    def test_pin_only_post_squash_allowlist_edit_is_tolerated_and_other_deltas_fail(self) -> None:
        fixture = self._pin_only_fixture()
        clone = fixture.clone
        allowlist_path = clone / playable.HISTORY_ALLOWLIST
        self._git(clone, "checkout", "-q", "-b", "later")

        def reset() -> None:
            self._git(clone, "checkout", "-q", "-B", "later", "main")

        def run(*arguments: str) -> tuple[int, str, str]:
            return self._run_playable_cli(clone, *arguments)

        def assert_fails(label: str) -> None:
            status, out, err = run("--history-allowlist", "ci", "--base", "main")
            self.assertEqual(status, 1, f"{label}: {out}\n{err}")

        def rewrite_allowlist(document: dict[str, object]) -> None:
            allowlist_path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        # The legitimate pin-only rebind is tolerated by `ci` but rejected by strict `check`.
        self._pin_only_rebind(clone, fixture)
        status, out, err = run("--history-allowlist", "ci", "--base", "main")
        self.assertEqual(status, 0, f"{out}\n{err}")
        self.assertIn("post-squash rights-row edit tolerated", out)
        status, _out, _err = run("--history-allowlist", "check", "--base", "main")
        self.assertEqual(status, 1, "strict check must stay strict after the squash")

        # Wrong 64-hex pin on the manifest row.
        reset()
        self._pin_only_rebind(clone, fixture)
        self._set_allowlist_row(clone, fixture.manifest_path, pin="0" * 64)
        self._commit(clone, "wrong pin", playable.HISTORY_ALLOWLIST.as_posix())
        assert_fails("wrong pin")

        # Manifest-row revision that differs from the item source_revision.
        reset()
        self._pin_only_rebind(clone, fixture)
        self._set_allowlist_row(clone, fixture.manifest_path, revision=fixture.base)
        self._commit(clone, "wrong revision", playable.HISTORY_ALLOWLIST.as_posix())
        assert_fails("wrong revision")

        # An added extra row makes the delta more than one (kind, key) group.
        reset()
        self._pin_only_rebind(clone, fixture)
        document = json.loads(allowlist_path.read_text(encoding="utf-8"))
        document["rows"].append({"kind": "rights", "key": "tests/extra.c",
                                 "revision": fixture.base, "pin": "0" * 64})
        rewrite_allowlist(document)
        self._commit(clone, "add extra row", playable.HISTORY_ALLOWLIST.as_posix())
        assert_fails("added extra row")

        # A single changed group whose key is not the manifest path.
        reset()
        self._set_allowlist_row(clone, fixture.source_path, pin="0" * 64)
        self._commit(clone, "change another rights row", playable.HISTORY_ALLOWLIST.as_posix())
        assert_fails("single changed different rights row")

        # A changed document scope.
        reset()
        document = json.loads(allowlist_path.read_text(encoding="utf-8"))
        document["scope"] = str(document["scope"]) + " changed"
        rewrite_allowlist(document)
        self._commit(clone, "change scope", playable.HISTORY_ALLOWLIST.as_posix())
        assert_fails("changed scope")

        # A changed base_revision naming another valid commit.
        reset()
        document = json.loads(allowlist_path.read_text(encoding="utf-8"))
        document["base_revision"] = self._git(clone, "rev-parse", "main")
        rewrite_allowlist(document)
        self._commit(clone, "change base revision", playable.HISTORY_ALLOWLIST.as_posix())
        assert_fails("changed base_revision")

        # Checked-head manifest bytes changed without updating the item sha256.
        reset()
        manifest_file = clone / fixture.manifest_path
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        manifest["mvs_save_fixture"]["generator_source"]["provenance"] = "drifted provenance"
        manifest_file.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        drift_commit = self._commit(clone, "drift manifest", fixture.manifest_path)
        items = self._read_inventory(clone)
        outer = next(item for item in items if item["path"] == fixture.manifest_path)
        outer["bytes"] = manifest_file.stat().st_size
        outer["source_revision"] = drift_commit
        self._write_inventory(clone, items)
        self._commit(clone, "update inventory without digest", playable.RIGHTS_INVENTORY.as_posix())
        self._set_allowlist_row(clone, fixture.manifest_path,
                                revision=drift_commit, pin=playable._canonical_digest(outer))
        self._commit(clone, "update allowlist after drift", playable.HISTORY_ALLOWLIST.as_posix())
        assert_fails("manifest content drift")

        # A 63-hex malformed pin.
        reset()
        self._pin_only_rebind(clone, fixture)
        self._set_allowlist_row(clone, fixture.manifest_path, pin="a" * 63)
        self._commit(clone, "malformed pin", playable.HISTORY_ALLOWLIST.as_posix())
        assert_fails("malformed pin")

        # An uncommitted working-tree allowlist edit.
        reset()
        self._pin_only_rebind(clone, fixture)
        allowlist_path.write_bytes(allowlist_path.read_bytes() + b"\n")
        assert_fails("uncommitted allowlist edit")

    # ---- Outer rights-row checked-head fallback after a squash merge ----

    def _rights_squash_fixture(self) -> SimpleNamespace:
        """A squashed single-branch clone whose outer rights row cites a branch commit absent from main."""
        temporary = tempfile.TemporaryDirectory(prefix="public-content-rights-squash-")
        self.addCleanup(temporary.cleanup)
        base_dir = Path(temporary.name)
        repo = base_dir / "repo"
        repo.mkdir()
        self._git(repo, "init", "-q", "-b", "main")
        (repo / "base.txt").write_text("base\n", encoding="utf-8")
        base = self._commit(repo, "base", "base.txt")
        self._git(repo, "checkout", "-q", "-b", "feature")

        path = "tests/libretro/test_frontend_registration.py"
        content = b"rights source bytes\n"
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_bytes(content)
        source_revision = self._commit(repo, "source", path)
        item = {
            "path": path, "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content),
            "kind": "test-tool", "license": "MIT", "rights": "affirmative",
            "source_revision": source_revision, "provenance": "fixture source", "notice": "LICENSE",
        }
        self._write_inventory(repo, [item])
        self._commit(repo, "inventory", playable.RIGHTS_INVENTORY.as_posix())
        self._write_allowlist(repo, [
            {"kind": "rights", "key": path, "revision": source_revision,
             "pin": playable._canonical_digest(item)},
        ], base)
        self._commit(repo, "allowlist", playable.HISTORY_ALLOWLIST.as_posix())

        self._git(repo, "checkout", "-q", "main")
        self._git(repo, "merge", "--squash", "feature")
        self._git(repo, "commit", "-q", "-m", "squash feature")
        clone = base_dir / "clone"
        self._git(base_dir, "clone", "-q", "--no-local", "--single-branch", "--branch", "main",
                  str(repo), str(clone))
        return SimpleNamespace(repo=repo, clone=clone, base=base, path=path,
                               source_revision=source_revision, content=content)

    def test_squash_absent_outer_rights_row_requires_checked_head_bytes_and_pin(self) -> None:
        fixture = self._rights_squash_fixture()
        clone = fixture.clone
        self._git(clone, "checkout", "-q", "-b", "check")

        def reset() -> None:
            self._git(clone, "checkout", "-q", "-B", "check", "main")

        def errors() -> list[str]:
            return playable.rights_revision_errors(clone, clone, "HEAD")

        # The absent revision passes only with matching checked-head bytes and a matching pin.
        notes: list[str] = []
        self.assertEqual(playable.rights_revision_errors(clone, clone, "HEAD", unverifiable=notes), [])
        self.assertEqual(len(notes), 1, notes)
        for expected in (fixture.path, fixture.source_revision[:12], "unverifiable-history"):
            self.assertIn(expected, notes[0])

        # A byte mismatch at the checked head fails.
        reset()
        (clone / fixture.path).write_bytes(b"changed bytes\n")
        self._commit(clone, "drift bytes", fixture.path)
        self.assertTrue(any("does not hold the recorded SHA-256" in error for error in errors()), errors())

        # A recorded size that disagrees with the checked-head bytes fails even when the digest matches.
        reset()
        (clone / fixture.path).write_bytes(b"changed bytes\n")
        items = self._read_inventory(clone)
        items[0]["sha256"] = hashlib.sha256((clone / fixture.path).read_bytes()).hexdigest()
        self._write_inventory(clone, items)
        self._set_allowlist_row(clone, fixture.path, pin=playable._canonical_digest(items[0]))
        self._commit(clone, "digest without size", fixture.path,
                     playable.RIGHTS_INVENTORY.as_posix(), playable.HISTORY_ALLOWLIST.as_posix())
        self.assertTrue(any("does not hold the recorded byte count" in error for error in errors()), errors())

        # A digest mismatch (allowlist pin does not match the current inventory item) fails closed.
        reset()
        self._set_allowlist_row(clone, fixture.path, pin="0" * 64)
        self._commit(clone, "wrong pin", playable.HISTORY_ALLOWLIST.as_posix())
        self.assertTrue(errors())
        self.assertIn(fixture.path, errors()[0])

        # A non-allowlisted absent row is tolerated when the checked-head bytes match
        # (the general squash-merge case); a byte mismatch is still covered above.
        reset()
        self._write_allowlist(clone, [], fixture.base)
        self._commit(clone, "drop allowlist row", playable.HISTORY_ALLOWLIST.as_posix())
        self.assertEqual(errors(), [], errors())

        # A malformed revision fails before any Git call.
        reset()
        items = self._read_inventory(clone)
        items[0]["source_revision"] = "not-a-revision"
        self._write_inventory(clone, items)
        self._commit(clone, "malformed revision", playable.RIGHTS_INVENTORY.as_posix())
        self.assertTrue(any("is not 40 hex" in error for error in errors()), errors())

        # A descendant revision is never tolerated by the relation helper (the tolerance is
        # specifically for history-absent revisions, not for forward citations).
        self._git(fixture.repo, "checkout", "-q", "-b", "future", "main")
        (fixture.repo / "future.txt").write_text("future\n", encoding="utf-8")
        future = self._commit(fixture.repo, "future", "future.txt")
        self.assertEqual(playable._revision_relation(fixture.repo, future, "main"), "descendant")
        self._git(fixture.repo, "checkout", "-q", "main")

    def test_post_squash_added_rights_row_is_tolerated_only_when_it_matches_the_inventory(self) -> None:
        fixture = self._pin_only_fixture()
        clone = fixture.clone
        self._git(clone, "checkout", "-q", "-b", "later")

        def reset() -> None:
            self._git(clone, "checkout", "-q", "-B", "later", "main")

        def run() -> tuple[int, str, str]:
            return self._run_playable_cli(clone, "--history-allowlist", "ci", "--base", "main")

        def add_row(text: bytes) -> str:
            path = "tests/added.c"
            (clone / path).write_bytes(text)
            item = {
                "path": path, "sha256": hashlib.sha256(text).hexdigest(), "bytes": len(text),
                "kind": "test", "license": "MIT", "rights": "original",
                "source_revision": "0" * 40, "provenance": "added fixture", "notice": "LICENSE",
            }
            items = self._read_inventory(clone)
            items.append(item)
            self._write_inventory(clone, items)
            revision = self._commit(clone, "add rights file", path, playable.RIGHTS_INVENTORY.as_posix())
            item["source_revision"] = revision
            items[-1] = item
            self._write_inventory(clone, items)
            self._commit(clone, "bind added row", playable.RIGHTS_INVENTORY.as_posix())
            document = json.loads((clone / playable.HISTORY_ALLOWLIST).read_text(encoding="utf-8"))
            document["rows"].append({"kind": "rights", "key": path, "revision": revision,
                                     "pin": playable._canonical_digest(item)})
            (clone / playable.HISTORY_ALLOWLIST).write_text(
                json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            self._commit(clone, "add allowlist row", playable.HISTORY_ALLOWLIST.as_posix())
            return revision

        # The added row passes when its revision, pin and checked-head bytes match the inventory item.
        reset()
        add_row(b"added rights bytes\n")
        status, out, err = run()
        self.assertEqual(status, 0, f"{out}\n{err}")
        self.assertIn("post-squash rights-row edit tolerated", out)
        self.assertIn("tests/added.c", out)

        # A wrong pin fails closed.
        reset()
        add_row(b"added rights bytes\n")
        self._set_allowlist_row(clone, "tests/added.c", pin="0" * 64)
        self._commit(clone, "wrong added pin", playable.HISTORY_ALLOWLIST.as_posix())
        self.assertEqual(run()[0], 1)

        # A checked-head byte mismatch fails closed.
        reset()
        add_row(b"added rights bytes\n")
        (clone / "tests/added.c").write_bytes(b"drifted added bytes\n")
        self._commit(clone, "drift added file", "tests/added.c")
        self.assertEqual(run()[0], 1)

        # A non-rights delta fails closed.
        reset()
        add_row(b"added rights bytes\n")
        document = json.loads((clone / playable.HISTORY_ALLOWLIST).read_text(encoding="utf-8"))
        document["rows"].append({"kind": "reviewed_revision", "key": "04-REVIEW.md",
                                 "revision": fixture.base, "pin": "0" * 64})
        (clone / playable.HISTORY_ALLOWLIST).write_text(
            json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        self._commit(clone, "non-rights delta", playable.HISTORY_ALLOWLIST.as_posix())
        self.assertEqual(run()[0], 1)

        # A removed rights row fails closed.
        reset()
        document = json.loads((clone / playable.HISTORY_ALLOWLIST).read_text(encoding="utf-8"))
        document["rows"] = [row for row in document["rows"] if row["key"] != fixture.manifest_path]
        (clone / playable.HISTORY_ALLOWLIST).write_text(
            json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        self._commit(clone, "removed rights row", playable.HISTORY_ALLOWLIST.as_posix())
        self.assertEqual(run()[0], 1)

    def test_private_identity_bytes_in_an_archive_are_found_without_echoing_values(self) -> None:
        private_path = "/".join(("", "Us" + "ers", "synthetic-person", "MVS", "rom.zip"))
        private_identity = "player@" + "fictional-company.local"
        archive_path = "glueyneo-source/README.md"
        with tempfile.TemporaryDirectory(prefix="public-content-private-canary-") as temp:
            archive_path_on_disk = Path(temp) / "private-canaries.tar"
            with tarfile.open(archive_path_on_disk, "w") as archive:
                for name, body in ((archive_path, (private_path + "\n").encode()),
                                   ("glueyneo-source/docs/first-play.md", private_identity.encode())):
                    info = tarfile.TarInfo(name)
                    info.size = len(body)
                    archive.addfile(info, io.BytesIO(body))
            report = content.scan_archive(archive_path_on_disk)
        rules = {rule for row in report["findings"] for rule in row["rules"]}
        self.assertIn("personal-path", rules)
        self.assertIn("private-identity", rules)
        self.assertNotIn(private_path, json.dumps(report))
        self.assertNotIn(private_identity, json.dumps(report))

    def test_uninventoried_private_media_member_is_rejected_from_source_archive(self) -> None:
        member_name = "glueyneo-source/tests/fixture/private-title.bin"
        body = b"synthetic private payload; no redistributed bytes"
        with tempfile.TemporaryDirectory(prefix="public-content-private-member-") as temp:
            archive_path = Path(temp) / "private-member.tar"
            with tarfile.open(archive_path, "w") as archive:
                info = tarfile.TarInfo(member_name)
                info.size = len(body)
                archive.addfile(info, io.BytesIO(body))
            with self.assertRaises(content.ContentError) as caught:
                content.scan_archive(archive_path)
        self.assertEqual(caught.exception.reason, "rights-path-set")

    def test_public_content_cli_accepts_all_history_as_option_value(self) -> None:
        with tempfile.TemporaryDirectory(prefix="public-content-cli-") as temp:
            root = Path(temp)
            (root / "README.md").write_text("synthetic clean input\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            (root / "docs").mkdir()
            (root / "docs/rights-inventory.md").write_text(
                "# Synthetic rights inventory\n\n```json\n{\"schema\":1,\"items\":[]}\n```\n",
                encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            env = {**os.environ, "GIT_AUTHOR_NAME": "Public User",
                   "GIT_AUTHOR_EMAIL": "public@example.org", "GIT_COMMITTER_NAME": "Public User",
                   "GIT_COMMITTER_EMAIL": "public@example.org"}
            subprocess.run(["git", "add", "README.md", "LICENSE", "docs/rights-inventory.md"],
                           cwd=root, env=env, check=True)
            subprocess.run(["git", "commit", "-qm", "synthetic input"], cwd=root, env=env, check=True)
            report = root / "report.json"
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/public_content.py"), "--root", str(root),
                 "--history-revision=--all", "--json", str(report)], cwd=ROOT,
                text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
            self.assertTrue(report.is_file(), "CLI should parse --all and emit its structured scan report")
            parsed = json.loads(report.read_text(encoding="utf-8"))
            self.assertNotIn("usage:", result.stderr.lower())
            self.assertEqual(parsed.get("outcome"), "pass")
            self.assertEqual(parsed.get("coverage", {}).get("history_mode"), "all reachable refs")
            self.assertEqual(result.returncode, 0)
            selected = content.scan_inputs(root=root, paths=["README.md"], history_revision="HEAD")
            self.assertEqual(selected["coverage"]["history_mode"], "selected revision")
            self.assertEqual(selected["coverage"]["history_revision"], "HEAD")
            self.assertEqual(selected["coverage"]["history_scope"], "objects available in this checkout")

    def test_deleted_reachable_blob_is_scanned_without_exposing_match(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("public\n", encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            env = {**os.environ, "GIT_AUTHOR_NAME": "Public User",
                   "GIT_AUTHOR_EMAIL": "public@example.org", "GIT_COMMITTER_NAME": "Public User",
                   "GIT_COMMITTER_EMAIL": "public@example.org"}
            marker = "ghp_" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
            (root / "deleted.bin").write_text(marker, encoding="ascii")
            subprocess.run(["git", "add", "README.md", "deleted.bin"], cwd=root, env=env, check=True)
            subprocess.run(["git", "commit", "-qm", "add synthetic canary"], cwd=root, env=env, check=True)
            (root / "deleted.bin").unlink()
            subprocess.run(["git", "add", "-u"], cwd=root, env=env, check=True)
            subprocess.run(["git", "commit", "-qm", "remove synthetic canary"], cwd=root, env=env, check=True)
            result = content.scan_inputs(root=root, paths=["README.md"])
        self.assertEqual(result["outcome"], "fail")
        self.assertTrue(any("credential" in finding["rules"] and finding["location"].startswith("history/")
                            for finding in result["findings"]))
        self.assertNotIn(marker, json.dumps(result))

    def test_delta_history_scans_new_metadata_only_and_keeps_the_bound(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("public\n", encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            env = {**os.environ, "GIT_AUTHOR_NAME": "Public User",
                   "GIT_AUTHOR_EMAIL": "public@example.org", "GIT_COMMITTER_NAME": "Public User",
                   "GIT_COMMITTER_EMAIL": "public@example.org"}
            marker = "ghp_" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
            (root / "deleted.bin").write_text(marker, encoding="ascii")
            subprocess.run(["git", "add", "README.md", "deleted.bin"], cwd=root, env=env, check=True)
            subprocess.run(["git", "commit", "-qm", "base commit"], cwd=root, env=env, check=True)
            base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, check=True,
                                  text=True, stdout=subprocess.PIPE).stdout.strip()
            (root / "deleted.bin").unlink()
            (root / "delta.txt").write_text("public delta\n", encoding="utf-8")
            synthetic_path = "/" + "Users" + "/synthetic/private"
            subprocess.run(["git", "add", "-A"], cwd=root, env=env, check=True)
            subprocess.run(["git", "commit", "-qm",
                            f"remove canary and add delta {synthetic_path}"],
                           cwd=root, env=env, check=True)
            result = content.scan_inputs(root=root, paths=["README.md", "delta.txt"],
                                         history_base=base)
        self.assertEqual(result["coverage"]["history_mode"], "new since base (metadata only)")
        self.assertEqual(result["coverage"]["history_base"], base)
        self.assertEqual(result["coverage"]["history_revision"], f"{base}..HEAD")
        self.assertIs(result["coverage"]["history_blob_bodies_scanned"], False)
        self.assertEqual(result["counts"]["history"]["files"], 1)
        self.assertEqual(result["limits"]["total_bytes"], 512 * 1024 * 1024)
        rules = {rule for finding in result["findings"] for rule in finding["rules"]}
        self.assertIn("personal-path", rules)
        self.assertNotIn(marker, json.dumps(result))
        self.assertNotIn(synthetic_path, json.dumps(result))

    def test_delta_history_metadata_bound_is_still_enforced(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("x", encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            env = {**os.environ, "GIT_AUTHOR_NAME": "Public User",
                   "GIT_AUTHOR_EMAIL": "public@example.org", "GIT_COMMITTER_NAME": "Public User",
                   "GIT_COMMITTER_EMAIL": "public@example.org"}
            subprocess.run(["git", "add", "README.md"], cwd=root, env=env, check=True)
            subprocess.run(["git", "commit", "-qm", "base"], cwd=root, env=env, check=True)
            base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, check=True,
                                  text=True, stdout=subprocess.PIPE).stdout.strip()
            (root / "delta.txt").write_text("y", encoding="utf-8")
            subprocess.run(["git", "add", "delta.txt"], cwd=root, env=env, check=True)
            subprocess.run(["git", "commit", "-qm", "d" * 200], cwd=root, env=env, check=True)
            with mock.patch.object(content, "MAX_TOTAL_BYTES", 100):
                with self.assertRaises(content.ContentError) as caught:
                    content.scan_inputs(root=root, paths=["README.md", "delta.txt"],
                                        history_base=base)
        self.assertEqual(caught.exception.reason, "history-limit")

    def test_exact_history_dispositions_remain_visible_and_provenance_bound(self) -> None:
        # Exercise the exact available audited blobs, rather than scan unrelated
        # private refs or let repository growth consume the scanner's byte limit.
        # Public clones need not retain every historical object in this register.
        expected = set()
        stream = bytearray()

        def add_blob(path: str, data: bytes) -> None:
            stream.extend(
                b"commit refs/heads/fixture\n"
                b"committer Public User <public@example.invalid> 1 +0000\n"
                b"data 7\nfixture\n"
            )
            stream.extend(f"M 100644 inline {json.dumps(path)}\ndata {len(data)}\n".encode())
            stream.extend(data + b"\n\n")

        add_blob("README.md", b"synthetic bounded history\n")
        inspected = subprocess.run(
            ["git", "cat-file", "--batch-check"], cwd=ROOT, check=True,
            input="\n".join(content.HISTORY_FINDING_DISPOSITIONS) + "\n",
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout.splitlines()
        self.assertEqual(len(inspected), len(content.HISTORY_FINDING_DISPOSITIONS))
        for (object_id, disposition), row in zip(
                content.HISTORY_FINDING_DISPOSITIONS.items(), inspected):
            fields = row.split()
            self.assertEqual(fields[0], object_id)
            if fields[1:] == ["missing"]:
                continue  # an absent old blob is expected in fresh public clones
            self.assertEqual(fields[1], "blob")
            result = subprocess.run(
                ["git", "cat-file", "blob", object_id], cwd=ROOT,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
            )
            expected.add(object_id)
            add_blob(disposition["path"], result.stdout)

        with tempfile.TemporaryDirectory(prefix="public-content-dispositions-") as temp:
            root = Path(temp)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "fast-import", "--quiet"], cwd=root,
                           input=bytes(stream), check=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            _, dispositions, _, _ = content._git_history(root, "refs/heads/fixture")
        observed = {row["object"] for row in dispositions if "reason" in row}
        self.assertEqual(observed, expected)
        for row in dispositions:
            if "reason" in row:
                self.assertTrue(row["location"].startswith("history/"))
                self.assertTrue(row["rules"])
                self.assertTrue(row["reason"])

    def test_archived_history_disposition_retains_exact_blob_and_path_binding(self) -> None:
        with tempfile.TemporaryDirectory(prefix="public-content-archive-") as temp:
            root = Path(temp)
            original = ".planning/workstreams/first-playable-game/phases/04-public-playable-tracer/04-10-PLAN.md"
            archived = original.replace("workstreams/first-playable-game", "milestones/ws-first-playable-game-2026-10-24")
            target = root / original
            target.parent.mkdir(parents=True)
            target.write_text("/".join(("", "Us" + "ers", "placeholder", "sentinel.txt")), encoding="utf-8")
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            def commit(message: str) -> None:
                subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
                subprocess.run(["git", "-C", str(root), "-c", "user.name=Public User", "-c",
                                "user.email=public@example.invalid", "commit", "-qm", message], check=True)
            commit("original")
            oid = subprocess.check_output(["git", "-C", str(root), "hash-object", original], text=True).strip()
            (root / archived).parent.mkdir(parents=True)
            target.rename(root / archived)
            commit("archive")
            entry = {oid: {"path": original, "rules": {"personal-path"}, "reason": "synthetic audited object"}}
            with mock.patch.object(content, "HISTORY_FINDING_DISPOSITIONS", entry):
                _, rows, _, _ = content._git_history(root)
                self.assertTrue(any(row["object"] == oid and "reason" in row for row in rows))
                with mock.patch.dict(entry[oid], {"rules": {"private-identity"}}):
                    with self.assertRaisesRegex(content.ContentError, "no longer matches"):
                        content._git_history(root)
                # A changed blob remains a finding even at the admitted archive path.
                with (root / archived).open("a", encoding="utf-8") as stream:
                    stream.write(" changed")
                commit("changed blob")
                _, rows, _, _ = content._git_history(root)
                self.assertTrue(any("reason" not in row for row in rows))
                (root / archived).write_bytes(subprocess.check_output(["git", "-C", str(root), "cat-file", "blob", oid]))
                (root / archived).rename(root / "other.md")
                commit("unrelated path")
                with self.assertRaisesRegex(content.ContentError, "no longer matches"):
                    content._git_history(root)

    def test_tracked_plan_text_has_no_unaudited_privacy_finding(self) -> None:
        tracked = subprocess.run(
            ["git", "ls-files", "--", ".planning"], cwd=ROOT, check=True,
            text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        ).stdout.splitlines()
        findings: list[tuple[str, list[str]]] = []
        for path in tracked:
            if not path.endswith("-PLAN.md"):
                continue
            object_id = subprocess.run(
                ["git", "hash-object", path], cwd=ROOT, check=True,
                text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            ).stdout.strip()
            if object_id in content.HISTORY_FINDING_DISPOSITIONS:
                continue
            report = content.scan_bytes((ROOT / path).read_bytes(), path)
            findings.extend((path, row["rules"]) for row in report["findings"])
        self.assertEqual(findings, [], f"unaudited plan privacy findings: {findings}")

        canary = "/".join(("", "Us" + "ers", "placeholder", "sentinel.txt"))
        detected = content.scan_bytes(canary.encode(), "tests/synthetic-plan-canary.txt")
        self.assertTrue(any("personal-path" in row["rules"]
                            for row in detected["findings"]))

    def test_uncatalogued_binary_test_asset_fails_tree_and_archive_rights_gates(self) -> None:
        for suffix in (".bin", ".json", ".txt", ".md", ".py", ".extension", ""):
            path = f"tests/cpu/title{suffix}"
            with tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "docs").mkdir()
                (root / "tests/cpu").mkdir(parents=True)
                (root / path).write_bytes(b"synthetic test payload")
                (root / "docs/rights-inventory.md").write_text(
                    "```json\n{\"schema\":1,\"items\":[]}\n```\n", encoding="utf-8")
                with mock.patch.object(content, "_git_source_paths", return_value=[path]):
                    with self.assertRaises(content.ContentError) as caught:
                        content.validate_repository_inventory(root)
                self.assertEqual(caught.exception.reason, "rights-path-set", path)
                archive = root / "source.tar.gz"
                with tarfile.open(archive, "w:gz") as stream:
                    item = tarfile.TarInfo(path)
                    item.size = len(b"synthetic test payload")
                    stream.addfile(item, io.BytesIO(b"synthetic test payload"))
                with self.assertRaises(content.ContentError) as caught:
                    content.scan_archive(archive)
                self.assertEqual(caught.exception.reason, "rights-path-set", path)

    def test_personal_path_roots_are_found_and_redacted(self) -> None:
        suffix = "/".join((".codex", "config.toml"))
        home_roots = ("/" + "home/runnerfixture", "/" + "Users/runnerfixture")
        for home_root in home_roots:
            path = home_root + "/" + suffix
            for text in ("@" + path, "(" + path + ")", "[config] (" + path + ")"):
                result = content.scan_bytes(text.encode(), "tests/synthetic-reference.txt")
                self.assertIn("personal-path", result["findings"][0]["rules"])
                self.assertNotIn(home_root, json.dumps(result))

    def test_only_listed_noreply_trailer_identities_are_public(self) -> None:
        trailer = "Co-Authored-By: Claude <" + "noreply" + "@anthropic.com>"
        self.assertEqual(content.scan_bytes(trailer.encode(), "history/commit-metadata")["findings"], [])
        other = "Contact: <" + "someone" + "@anthropic.com>"
        result = content.scan_bytes(other.encode(), "history/commit-metadata")
        self.assertIn("private-identity", result["findings"][0]["rules"])
        for lookalike in ("noreply" + "@anthropic.com.evil.test", "xnoreply" + "@anthropic.com",
                          "noreply" + "@mail.anthropic.com"):
            with self.subTest(lookalike=lookalike):
                found = content.scan_bytes(("Contact: <" + lookalike + ">").encode(), "history/commit-metadata")
                self.assertIn("private-identity", found["findings"][0]["rules"])

    def test_private_key_header_is_detected_without_echoing_header(self) -> None:
        header = "-----BEGIN " + "OPENSSH " + "PRIVATE KEY-----"
        result = content.scan_bytes((header + "\nsynthetic-key\n-----END OPENSSH PRIVATE KEY-----").encode(),
                                    "tests/synthetic-key.txt")
        self.assertIn("private-key", result["findings"][0]["rules"])
        self.assertNotIn(header, json.dumps(result))

    def test_windows_home_paths_are_detected_and_redacted(self) -> None:
        for separator in ("\\", "/"):
            path = separator.join(("C:", "Users", "synthetic-account", "private.txt"))
            result = content.scan_bytes(("[file](" + path + ")").encode(), "tests/synthetic-reference.txt")
            self.assertIn("personal-path", result["findings"][0]["rules"])
            self.assertNotIn(path, json.dumps(result))

    def test_openpgp_private_key_header_is_detected_and_redacted(self) -> None:
        header = "-----BEGIN " + "PGP PRIVATE KEY BLOCK-----"
        result = content.scan_bytes(header.encode(), "tests/synthetic-key.txt")
        self.assertIn("private-key", result["findings"][0]["rules"])
        self.assertNotIn(header, json.dumps(result))

    def test_secret_canaries_are_redacted_and_rule_labeled(self) -> None:
        personal_path = "/".join(("Users", "alice", "private.txt"))
        identity = "alice" + "@" + "private-domain" + ".example"
        machine = "machine" + "_id=" + "HOST-SECRET"
        credential = "ghp_" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        private_url = "https://user" + ":pass" + "word" + "@private-host.invalid/repo"
        data = ("/" + personal_path + " " + identity + " " + machine +
                " token=" + credential + " " + private_url + "\n").encode()
        result = content.scan_bytes(data, "tests/canary.txt")
        rendered = json.dumps(result, sort_keys=True)
        for rule in ("personal-path", "machine-identifier", "credential", "private-url"):
            self.assertIn(rule, rendered)
        expected_path = "/".join(("Users", "alice"))
        expected_url_identity = "user:pass" + "word" + "@private-host.invalid"
        for secret in (identity, "HOST-SECRET", credential, "/" + expected_path, expected_url_identity):
            self.assertNotIn(secret, rendered)

    def test_archive_rejects_escape_links_duplicates_and_limits(self) -> None:
        for name, kind, reason in (("../escape", tarfile.REGTYPE, "archive-path"),
                                   ("link", tarfile.SYMTYPE, "archive-link"),
                                   ("duplicate", tarfile.REGTYPE, "archive-duplicate")):
            archive = Path(tempfile.mkstemp(suffix=".tar.gz")[1])
            try:
                with tarfile.open(archive, "w:gz") as stream:
                    first = tarfile.TarInfo(name)
                    first.type = kind
                    if kind == tarfile.REGTYPE:
                        first.size = 1
                        stream.addfile(first, io.BytesIO(b"x"))
                    else:
                        first.linkname = "../outside"
                        stream.addfile(first)
                    if name == "duplicate":
                        second = tarfile.TarInfo(name)
                        second.size = 1
                        stream.addfile(second, io.BytesIO(b"y"))
                with self.assertRaises(content.ContentError) as caught:
                    content.scan_archive(archive)
                self.assertEqual(caught.exception.reason, reason)
            finally:
                archive.unlink(missing_ok=True)

    def test_archive_limits_fail_before_acceptance(self) -> None:
        archive = Path(tempfile.mkstemp(suffix=".tar.gz")[1])
        original_file_limit = content.MAX_FILE_BYTES
        original_count_limit = content.MAX_MEMBERS
        try:
            with tarfile.open(archive, "w:gz") as stream:
                item = tarfile.TarInfo("small.txt")
                item.size = 4
                stream.addfile(item, io.BytesIO(b"four"))
            content.MAX_FILE_BYTES = 3
            with self.assertRaises(content.ContentError) as caught:
                content.scan_archive(archive)
            self.assertEqual(caught.exception.reason, "archive-file-limit")
            content.MAX_FILE_BYTES = original_file_limit
            content.MAX_MEMBERS = 0
            with self.assertRaises(content.ContentError) as caught:
                content.scan_archive(archive)
            self.assertEqual(caught.exception.reason, "archive-count")
        finally:
            content.MAX_FILE_BYTES = original_file_limit
            content.MAX_MEMBERS = original_count_limit
            archive.unlink(missing_ok=True)

    def test_archive_resource_limits_accept_the_boundary_and_reject_the_next_byte_or_member(self) -> None:
        with tempfile.TemporaryDirectory(prefix="public-content-limits-") as temp:
            archive = Path(temp) / "bounded.tar.gz"

            def write_archive(members: list[tuple[str, bytes]]) -> None:
                with tarfile.open(archive, "w:gz") as stream:
                    for name, body in members:
                        item = tarfile.TarInfo(name)
                        item.size = len(body)
                        stream.addfile(item, io.BytesIO(body))

            with mock.patch.object(content, "MAX_FILE_BYTES", 4), \
                    mock.patch.object(content, "MAX_MEMBERS", 2):
                write_archive([("payload/one.bin", b"1234"), ("payload/two.bin", b"5678")])
                self.assertEqual(content.scan_archive(archive)["members"], 2)
                write_archive([("payload/one.bin", b"12345")])
                with self.assertRaises(content.ContentError) as caught:
                    content.scan_archive(archive)
                self.assertEqual(caught.exception.reason, "archive-file-limit")
                write_archive([(f"payload/{index}.bin", b"x") for index in range(3)])
                with self.assertRaises(content.ContentError) as caught:
                    content.scan_archive(archive)
                self.assertEqual(caught.exception.reason, "archive-count")

            with mock.patch.object(content, "MAX_TOTAL_BYTES", 512):
                write_archive([("payload/one.bin", b"a" * 256), ("payload/two.bin", b"b" * 256)])
                self.assertEqual(content.scan_archive(archive)["bytes"], 512)
                write_archive([("payload/one.bin", b"a" * 256), ("payload/two.bin", b"b" * 257)])
                with self.assertRaises(content.ContentError) as caught:
                    content.scan_archive(archive)
                self.assertEqual(caught.exception.reason, "archive-total-limit")

    def test_archive_rights_gate_rejects_uninventoried_fixture_and_missing_notice(self) -> None:
        inventory = content.load_rights_inventory(ROOT)
        full_without_notice = [(item["path"], (ROOT / item["path"]).read_bytes())
                               for item in inventory["items"]]
        cases = [([( "fixtures/private.bin", b"private")], "rights-path-set"),
                 (full_without_notice, "rights-notice")]
        for members, reason in cases:
            archive = Path(tempfile.mkstemp(suffix=".tar.gz")[1])
            try:
                with tarfile.open(archive, "w:gz") as stream:
                    for name, body in members:
                        item = tarfile.TarInfo(name)
                        item.size = len(body)
                        stream.addfile(item, io.BytesIO(body))
                with self.assertRaises(content.ContentError) as caught:
                    content.scan_archive(archive)
                self.assertEqual(caught.exception.reason, reason)
            finally:
                archive.unlink(missing_ok=True)

    def test_archive_rights_gate_allows_a_declared_test_only_item_to_be_absent(self) -> None:
        inventory = content.load_rights_inventory(ROOT)
        test_only = [item for item in inventory["items"]
                     if item["path"].startswith("third_party/singlestep-m68000/")]
        self.assertTrue(test_only, "expected the test-only fixture inventory rows")
        shipped = [(item["path"], (ROOT / item["path"]).read_bytes())
                   for item in inventory["items"] if item not in test_only]
        shipped.append(("LICENSE", (ROOT / "LICENSE").read_bytes()))
        archive = Path(tempfile.mkstemp(suffix=".tar.gz")[1])
        try:
            with tarfile.open(archive, "w:gz") as stream:
                for name, body in shipped:
                    item = tarfile.TarInfo(name)
                    item.size = len(body)
                    stream.addfile(item, io.BytesIO(body))
            report = content.scan_archive(archive)
            self.assertTrue(report["rights"]["passed"])
        finally:
            archive.unlink(missing_ok=True)

    def test_repository_inventory_matches_recorded_fixture_and_dependency_bytes(self) -> None:
        result = content.validate_repository_inventory(ROOT)
        self.assertTrue(result["passed"])
        actual_count = sum(content._is_rights_candidate(path) for path in content._git_source_paths(ROOT))
        self.assertEqual(result["items"], actual_count)

    def test_rights_inventory_binds_bytes_and_rejects_unknown_or_changed_item(self) -> None:
        inventory = {"schema": 1, "items": [{
            "path": "fixture.bin", "sha256": hashlib.sha256(b"fixture").hexdigest(),
            "kind": "fixture", "license": "MIT", "rights": "affirmative",
            "source_revision": "a" * 40, "provenance": "original project work", "notice": "LICENSE",
        }]}
        self.assertTrue(content.validate_inventory(inventory, {"fixture.bin": b"fixture"})["passed"])
        for actual, reason in (({"unknown.bin": b"x"}, "rights-path-set"),
                               ({"fixture.bin": b"changed"}, "rights-digest")):
            with self.assertRaises(content.ContentError):
                try:
                    content.validate_inventory(inventory, actual)
                except content.ContentError as error:
                    self.assertEqual(error.reason, reason)
                    raise
        inventory["items"][0]["rights"] = "unknown"
        with self.assertRaises(content.ContentError):
            content.validate_inventory(inventory, {"fixture.bin": b"fixture"})

    def test_original_recipe_provenance_tracks_guest_and_sample_helper_copy(self) -> None:
        manifest = json.loads((ROOT / "tests/fixture/rights-manifest.json").read_text(encoding="utf-8"))
        identity_notes: list[str] = []
        self.assertEqual(playable.fixture_source_identity_errors(
            ROOT, ROOT, "HEAD", manifest=manifest, unverifiable=identity_notes), [])
        shallow = subprocess.check_output(
            ["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT, text=True).strip() == "true"
        if shallow:
            self.assertTrue(any("shallow" in note for note in identity_notes), identity_notes)
        identities, _references, malformed = playable._fixture_source_records(manifest)
        self.assertEqual(malformed, [])
        for pointer, record in identities:
            relation = playable._revision_relation(ROOT, record["source_revision"], "HEAD")
            if relation != "ancestor":
                self.assertTrue(any(pointer in note for note in identity_notes),
                                f"non-ancestor source row was not reported: {pointer}; notes={identity_notes}")
        fixture = manifest["public_persistence_fixture"]
        self.assertEqual(fixture["rights"], {
            "status": "affirmative", "license": "MIT", "notice": "LICENSE",
            "third_party_guest_bytes": False, "game_rom_or_commercial_bytes": False,
            "production_bios_bytes": False, "private_media_or_capture_bytes": False,
        })
        self.assertFalse(fixture["oracle"]["hardware_truth_established"])
        self.assertTrue(fixture["oracle"]["emulator_only"])
        for row in (fixture["generator_source"], fixture["base_source"]):
            current = (ROOT / row["path"]).read_bytes()
            self.assertEqual(len(current), row["bytes"])
            self.assertEqual(hashlib.sha256(current).hexdigest(), row["sha256"])

        helper = manifest["sample_owned_helper"]
        self.assertEqual(helper["license"], "MIT")
        self.assertEqual(helper["owner"], "Glueyneo Maintainers")
        self.assertIn("review drift", helper["drift_check"].lower())
        origins = helper["origin_sources"]
        self.assertTrue(origins)
        origin_revision = origins[0]["source_revision"]
        self.assertRegex(origin_revision, r"^[0-9a-f]{40}$")
        self.assertTrue(all(row["source_revision"] == origin_revision for row in origins))
        for row in origins:
            self.assertIn(row["path"], playable.HISTORICAL_SAMPLE_ORIGIN_PATHS)
            relation = playable._revision_relation(ROOT, row["source_revision"], "HEAD")
            if relation == "ancestor":
                original = playable._head_blob_entry(ROOT, row["source_revision"], row["path"])
                self.assertIsNotNone(original)
                self.assertEqual(len(original[0]), row["bytes"])
                self.assertEqual(hashlib.sha256(original[0]).hexdigest(), row["sha256"])
            else:
                self.assertTrue(any("/sample_owned_helper/origin_sources/" in note
                                    for note in identity_notes), identity_notes)
        for row in helper["sample_sources"]:
            self.assertRegex(row["source_revision"], r"^[0-9a-f]{40}$")
            current = (ROOT / row["path"]).read_bytes()
            self.assertEqual(len(current), row["bytes"])
            self.assertEqual(hashlib.sha256(current).hexdigest(), row["sha256"])

    def test_rights_inventory_rejects_nonobjects_mixed_rows_and_noncanonical_paths(self) -> None:
        valid_item = {
            "path": "fixture.bin", "sha256": hashlib.sha256(b"fixture").hexdigest(),
            "kind": "fixture", "license": "MIT", "rights": "affirmative",
            "source_revision": "a" * 40, "provenance": "original project work", "notice": "LICENSE",
        }
        malformed = (
            (None, "rights-schema"),
            ([], "rights-schema"),
            ({"schema": True, "items": [valid_item]}, "rights-schema"),
            ({"schema": 1, "items": [valid_item, None]}, "rights-schema"),
            ({"schema": 1, "items": [{**valid_item, "path": []}]}, "rights-path"),
        )
        for inventory, reason in malformed:
            with self.subTest(inventory=inventory):
                with self.assertRaises(content.ContentError) as caught:
                    content.validate_inventory(inventory, {"fixture.bin": b"fixture"})
                self.assertEqual(caught.exception.reason, reason)
        for path in ("", "-fixture.bin", "fixture//asset.bin", "fixture/./asset.bin",
                     "fixture/../asset.bin", "/fixture.bin", "fixture\\asset.bin"):
            with self.subTest(path=path):
                candidate = {"schema": 1, "items": [{**valid_item, "path": path}]}
                with self.assertRaises(content.ContentError) as caught:
                    content.validate_inventory(candidate, {path: b"fixture"})
                self.assertEqual(caught.exception.reason, "rights-path")

    def test_archive_rights_inventory_rejects_nonobject_and_mixed_rows(self) -> None:
        candidates = (
            (None, "rights-schema"),
            ([], "rights-schema"),
            ({"schema": True, "items": []}, "rights-schema"),
            ({"schema": 1, "items": [None]}, "rights-schema"),
            ({"schema": 1, "items": [{"path": []}]}, "rights-path"),
        )
        rows = [{"path": "tests/fixture/public.bin", "sha256": hashlib.sha256(b"x").hexdigest()}]
        for inventory, reason in candidates:
            with self.subTest(inventory=inventory), mock.patch.object(
                    content, "load_rights_inventory", return_value=inventory):
                with self.assertRaises(content.ContentError) as caught:
                    content._validate_archive_inventory(rows)
                self.assertEqual(caught.exception.reason, reason)

    def test_full_scan_reports_each_available_class_and_detector_limitation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("Public documentation\n", encoding="utf-8")
            (root / "ci.log").write_text("all checks passed\n", encoding="utf-8")
            with tarfile.open(root / "release.tar.gz", "w:gz") as stream:
                item = tarfile.TarInfo("README.md")
                body = b"Public documentation\n"
                item.size = len(body)
                stream.addfile(item, io.BytesIO(body))
            result = content.scan_inputs(root=root, paths=["README.md"],
                                         logs=[root / "ci.log"], archives=[root / "release.tar.gz"],
                                         history_text="commit Author: Public User <user@example.org>\n")
        self.assertTrue(result["detector_negative_only"])
        self.assertEqual(set(result["counts"]), {"source", "history", "logs", "archives"})
        self.assertTrue(all(row["files"] > 0 for row in result["counts"].values()))

    def test_unreadable_or_non_regular_source_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "link").symlink_to(root / "missing")
            with self.assertRaises(content.ContentError) as caught:
                content.scan_tree(root, ["link"])
            self.assertEqual(caught.exception.reason, "input-type")
            (root / "original").write_bytes(b"public")
            os.link(str(root / "original"), str(root / "hardlink"))
            with self.assertRaises(content.ContentError) as caught:
                content.scan_tree(root, ["hardlink"])
            self.assertEqual(caught.exception.reason, "input-type")

    def test_source_tree_file_count_and_byte_limits_accept_boundary_and_reject_next_unit(self) -> None:
        with tempfile.TemporaryDirectory(prefix="public-content-source-limits-") as temp:
            root = Path(temp)
            for name in ("one.txt", "two.txt", "three.txt"):
                (root / name).write_bytes(b"x")
            with mock.patch.object(content, "MAX_SOURCE_FILES", 2), \
                    mock.patch.object(content, "MAX_TOTAL_BYTES", 2):
                self.assertEqual(content.scan_tree(root, ["one.txt", "two.txt"])["bytes"], 2)
                with self.assertRaises(content.ContentError) as caught:
                    content.scan_tree(root, ["one.txt", "two.txt", "three.txt"])
                self.assertEqual(caught.exception.reason, "source-count")
                with mock.patch.object(content, "MAX_SOURCE_FILES", 3):
                    with self.assertRaises(content.ContentError) as caught:
                        content.scan_tree(root, ["one.txt", "two.txt", "three.txt"])
                    self.assertEqual(caught.exception.reason, "input-total-limit")


if __name__ == "__main__":
    unittest.main(verbosity=2)
