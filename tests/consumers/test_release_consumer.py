#!/usr/bin/env python3
"""Release archive and single-version-source acceptance tests."""

from __future__ import annotations

import hashlib
import io
import json
import os
import platform
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import textwrap
import time
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import release_manifest
import release_state
import public_content
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_package


ROOT = Path(__file__).resolve().parents[2]


def copy_release_fixture(
    source: Path, destination: Path, *, include_git_attributes: bool = False,
) -> None:
    """Copy tracked release paths, optionally including Git attributes for a fixture repo."""
    source = source.resolve(strict=True)
    source_paths = release_manifest.SOURCE_PATHS
    if include_git_attributes:
        source_paths = (*source_paths, ".gitattributes")
    paths = subprocess.run(
        ["git", "ls-files", "-z", "--", *source_paths],
        cwd=source, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=30,
    ).stdout.split(b"\0")
    destination.mkdir(parents=True)
    for encoded in paths:
        if not encoded:
            continue
        relative = Path(os.fsdecode(encoded))
        original = source / relative
        if (relative.is_absolute() or ".." in relative.parts
                or not original.resolve(strict=True).is_relative_to(source)
                or any(path.is_symlink() for path in (original, *original.parents)
                       if path != source and source in path.parents)
                or not original.is_file()):
            raise release_manifest.ReleaseError("release fixture requires contained regular source files")
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, target)


class ReleaseFixtureTests(unittest.TestCase):
    def assert_source_directory_alias_rejected(self, *, external: bool) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-fixture-alias-") as temp:
            root = Path(temp).resolve()
            source = root / "repo"
            original = source / "src"
            original.mkdir(parents=True)
            (original / "owned.c").write_text("int owned;\n", encoding="utf-8")
            subprocess.run(["git", "init", "-q", str(source)], check=True)
            subprocess.run(["git", "add", "src/owned.c"], cwd=source, check=True)
            target = root / "outside" if external else source / "actual-src"
            original.rename(target)
            copied = root / "copied"

            def rejected() -> None:
                with mock.patch.object(shutil, "copy2", wraps=shutil.copy2) as copy:
                    with self.assertRaisesRegex(release_manifest.ReleaseError, "contained regular"):
                        copy_release_fixture(source, copied)
                    copy.assert_not_called()
                self.assertFalse((copied / "src/owned.c").exists())

            try:
                original.symlink_to(target, target_is_directory=True)
            except (OSError, NotImplementedError):
                # Windows runners may lack symlink privilege. Model the same
                # resolved escape/ancestor link while retaining ordinary bytes
                # at the source path, so the old leaf-only check still fails.
                original.mkdir()
                (original / "owned.c").write_text("int owned;\n", encoding="utf-8")
                real_resolve = Path.resolve
                real_is_symlink = Path.is_symlink

                def resolve(path: Path, *args, **kwargs):
                    if path == original / "owned.c":
                        return target / "owned.c"
                    return real_resolve(path, *args, **kwargs)

                def is_symlink(path: Path):
                    return path == original or real_is_symlink(path)

                with mock.patch.object(Path, "resolve", resolve), \
                        mock.patch.object(Path, "is_symlink", is_symlink):
                    rejected()
            else:
                rejected()

    def test_source_directory_symlink_cannot_escape_checkout(self) -> None:
        self.assert_source_directory_alias_rejected(external=True)

    def test_source_directory_symlink_cannot_alias_tracked_paths(self) -> None:
        self.assert_source_directory_alias_rejected(external=False)

    def test_only_tracked_distributable_files_are_copied(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-fixture-copy-") as temp:
            root = Path(temp)
            source = root / "repo"
            source.mkdir()
            subprocess.run(["git", "init", "-q", str(source)], check=True)
            files = {
                "CMakeLists.txt": "project(synthetic C)\n",
                ".release-please-manifest.json": '{".":"1.2.3"}\n',
                "src/owned.c": "int original;\n",
                "local/private.bin": "private local input\n",
                ".env.local": "private configuration\n",
                "src/untracked-private.bin": "private untracked input\n",
                ".gitignore": "src/untracked-private.bin\n",
                ".planning/private.md": "private planning\n",
            }
            for relative, data in files.items():
                target = source / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(data, encoding="utf-8")
            subprocess.run(
                ["git", "add", "CMakeLists.txt", ".release-please-manifest.json",
                 "src/owned.c", "local/private.bin", ".env.local", ".planning/private.md"],
                cwd=source, check=True,
            )
            # Exercise working-tree edits, not just the bytes stored in Git.
            (source / "src/owned.c").write_text("int current;\n", encoding="utf-8")
            copied = root / "source"
            copy_release_fixture(source, copied)
            self.assertEqual(
                {path.relative_to(copied).as_posix() for path in copied.rglob("*") if path.is_file()},
                {"CMakeLists.txt", ".release-please-manifest.json", "src/owned.c"},
            )
            self.assertEqual((copied / "src/owned.c").read_text(), "int current;\n")


class ReleaseManifestExampleSourcesTests(unittest.TestCase):
    def test_provider_consumer_is_the_single_packaged_example(self) -> None:
        mapping = release_manifest.SDK_EXAMPLE_SOURCES
        self.assertEqual(
            mapping["libfuturo_consumer.c"],
            "tests/consumers/libfuturo_consumer.c",
        )
        for packaged, original in mapping.items():
            source = ROOT / original
            self.assertFalse(
                source.is_symlink(),
                f"packaged example source is a symlink: {original}",
            )
            self.assertTrue(source.is_file(), f"missing packaged example source: {original}")
            self.assertTrue(
                source.resolve().is_relative_to(ROOT),
                f"packaged example source escapes the repository: {original}",
            )
        self.assertEqual(
            [original for original in mapping.values() if original.endswith("libfuturo_consumer.c")],
            ["tests/consumers/libfuturo_consumer.c"],
            "the provider consumer example must have exactly one tracked source",
        )
        with tempfile.TemporaryDirectory(prefix="glueyneo-sdk-example-sources-") as temporary:
            destination = Path(temporary) / "source"
            release_manifest.stage_sdk_example_sources(ROOT, destination)
            self.assertEqual(
                (destination / "libfuturo_consumer.c").read_bytes(),
                (ROOT / "tests/consumers/libfuturo_consumer.c").read_bytes(),
            )
        tracked = subprocess.run(
            ["git", "ls-files", "--", "*libfuturo_consumer.c"], cwd=ROOT,
            check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
        ).stdout.splitlines()
        self.assertEqual(tracked, ["tests/consumers/libfuturo_consumer.c"])

    def test_libfuturo_docs_are_packaged(self) -> None:
        guides = release_manifest.SDK_GUIDE_DOCUMENTS
        for guide in (
            "libfuturo-integration.md",
            "libfuturo-handoff.md",
            "libfuturo-profile.md",
            "libfuturo-extension-proposal.md",
        ):
            with self.subTest(guide=guide):
                self.assertIn(guide, guides)
                source = ROOT / "docs" / guide
                self.assertFalse(source.is_symlink(), f"{guide} is a symlink")
                self.assertTrue(source.is_file(), guide)
        with tempfile.TemporaryDirectory(prefix="glueyneo-sdk-guide-docs-") as temporary:
            destination = Path(temporary) / "docs"
            release_manifest.stage_sdk_guide_documents(ROOT, destination)
            for guide in guides:
                with self.subTest(staged=guide):
                    self.assertEqual(
                        (destination / guide).read_bytes(),
                        (ROOT / "docs" / guide).read_bytes(),
                    )


class ReleaseManifestLinkMaterializationTests(unittest.TestCase):
    """Containment guard for the link-free SDK archive boundary."""

    def _symlink(self, link: Path, target: Path, *,
                 target_is_directory: bool = False) -> None:
        try:
            link.symlink_to(target, target_is_directory=target_is_directory)
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"symlinks are unavailable: {error}")

    def _sdk_root(self, temporary: str) -> Path:
        root = Path(temporary) / "sdk"
        root.mkdir()
        return root

    def test_rejects_link_that_escapes_the_tree(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-links-") as temporary:
            root = self._sdk_root(temporary)
            outside = Path(temporary) / "outside.bin"
            outside.write_bytes(b"outside")
            self._symlink(root / "escape", outside)
            with self.assertRaisesRegex(release_manifest.ReleaseError, "escapes"):
                release_manifest.materialize_sdk_links(root)
            self.assertTrue((root / "escape").is_symlink())

    def test_rejects_link_to_a_non_regular_target(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-links-") as temporary:
            root = self._sdk_root(temporary)
            (root / "target").mkdir()
            self._symlink(root / "directory", root / "target",
                          target_is_directory=True)
            with self.assertRaisesRegex(release_manifest.ReleaseError,
                                        "regular file"):
                release_manifest.materialize_sdk_links(root)

    def test_rejects_dangling_link(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-links-") as temporary:
            root = self._sdk_root(temporary)
            self._symlink(root / "dangling", root / "missing")
            with self.assertRaisesRegex(release_manifest.ReleaseError,
                                        "does not resolve"):
                release_manifest.materialize_sdk_links(root)

    def test_materializes_in_tree_link_to_regular_bytes(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-links-") as temporary:
            root = self._sdk_root(temporary)
            target = root / "libglueyneo.so.1.2.3"
            target.write_bytes(b"library bytes")
            target.chmod(0o755)
            link = root / "libglueyneo.so"
            self._symlink(link, Path(target.name))
            release_manifest.materialize_sdk_links(root)
            self.assertFalse(link.is_symlink())
            self.assertEqual(link.read_bytes(), b"library bytes")
            if os.name == "posix":
                # Windows has no executable mode bit to preserve.
                self.assertTrue(link.stat().st_mode & 0o111)


class ReleaseWorkspaceTests(unittest.TestCase):
    def test_explicit_parent_precedes_runner_temp_and_runner_precedes_default(self):
        with tempfile.TemporaryDirectory(prefix="glueyneo-workspace-test-") as temp:
            root = Path(temp)
            explicit, runner = root / "explicit", root / "runner"
            explicit.mkdir()
            runner.mkdir()
            with mock.patch.dict(os.environ, {"RUNNER_TEMP": str(runner)}), \
                    mock.patch.object(release_manifest.platform, "system", return_value="Linux"):
                self.assertEqual(release_manifest.workspace_parent(explicit), explicit.resolve())
                self.assertEqual(release_manifest.workspace_parent(), runner.resolve())
            with mock.patch.dict(os.environ, {"RUNNER_TEMP": ""}), \
                    mock.patch.object(tempfile, "gettempdir", return_value=str(root)), \
                    mock.patch.object(release_manifest.platform, "system", return_value="Linux"):
                self.assertEqual(release_manifest.workspace_parent(), root.resolve())

    def test_parent_must_be_absolute_existing_directory(self):
        with self.assertRaisesRegex(release_manifest.ReleaseError, "absolute"):
            release_manifest.workspace_parent(Path("relative-workspace"))
        with tempfile.TemporaryDirectory(prefix="glueyneo-workspace-test-") as temp:
            root = Path(temp)
            with self.assertRaisesRegex(release_manifest.ReleaseError, "directory"):
                release_manifest.workspace_parent(root / "missing")
            file = root / "file"
            file.write_text("not a directory", encoding="ascii")
            with self.assertRaisesRegex(release_manifest.ReleaseError, "directory"):
                release_manifest.workspace_parent(file)

    def test_windows_rejects_resolved_profile_parents_including_runner_temp(self):
        # Model resolved Windows paths on every test host; links must be checked
        # after resolution, and no rejected identity may appear in the error.
        selected = Path(tempfile.gettempdir())
        for path in ("C:/" + "Users/synthetic/AppData/Local/Temp", "c:/USERS",
                     "D:/" + "Documents and Settings/synthetic/temp",
                     "//?/C:/" + "Users/synthetic/temp"):
            with self.subTest(path=path):
                resolved = mock.Mock(spec=Path)
                resolved.is_dir.return_value = True
                resolved.as_posix.return_value = path
                with mock.patch.object(release_manifest.platform, "system", return_value="Windows"), \
                        mock.patch.object(Path, "resolve", return_value=resolved), \
                        mock.patch.dict(os.environ, {"RUNNER_TEMP": str(selected)}):
                    with self.assertRaisesRegex(release_manifest.ReleaseError, "outside user profiles") as caught:
                        release_manifest.workspace_parent()
                    self.assertNotIn(path, str(caught.exception))

    def test_windows_accepts_neutral_parent_and_profile_prefix_neighbor(self):
        selected = Path(tempfile.gettempdir())
        for path in ("D:/runner/temp", "C:/UsersBackup/temp", "//?/D:/runner/temp"):
            with self.subTest(path=path):
                resolved = mock.Mock(spec=Path)
                resolved.is_dir.return_value = True
                resolved.as_posix.return_value = path
                with mock.patch.object(release_manifest.platform, "system", return_value="Windows"), \
                        mock.patch.object(Path, "resolve", return_value=resolved):
                    self.assertIs(release_manifest.workspace_parent(selected), resolved)


class ArchiveMemberBoundaryTests(unittest.TestCase):
    @staticmethod
    def member(name: str, size: int = 0) -> tarfile.TarInfo:
        result = tarfile.TarInfo(name)
        result.size = size
        return result

    def test_member_count_limit_accepts_limit_minus_one_and_limit(self) -> None:
        release_manifest.validate_member_info(
            [self.member("a"), self.member("b")], max_members=3)
        release_manifest.validate_member_info(
            [self.member("a"), self.member("b"), self.member("c")], max_members=3)
        with self.assertRaisesRegex(release_manifest.ReleaseError, "member count"):
            release_manifest.validate_member_info(
                [self.member("a"), self.member("b"), self.member("c"), self.member("d")],
                max_members=3)

    def test_member_extent_limit_accepts_limit_minus_one_and_limit(self) -> None:
        release_manifest.validate_member_info([self.member("below", 7)], max_member_bytes=8)
        release_manifest.validate_member_info([self.member("at", 8)], max_member_bytes=8)
        with self.assertRaisesRegex(release_manifest.ReleaseError, "per-file size limit"):
            release_manifest.validate_member_info([self.member("above", 9)], max_member_bytes=8)

    def test_expanded_total_limit_accepts_limit_minus_one_and_limit(self) -> None:
        release_manifest.validate_member_info(
            [self.member("a", 3), self.member("b", 4)],
            max_member_bytes=8, max_archive_bytes=8)
        release_manifest.validate_member_info(
            [self.member("a", 3), self.member("b", 5)],
            max_member_bytes=8, max_archive_bytes=8)
        with self.assertRaisesRegex(release_manifest.ReleaseError, "total uncompressed size"):
            release_manifest.validate_member_info(
                [self.member("a", 4), self.member("b", 5)],
                max_member_bytes=8, max_archive_bytes=8)


class ReleaseManifestBoundaryTests(unittest.TestCase):
    VERSION = "0.1.0"
    COMMIT = "a" * 40
    DIGEST = "b" * 64

    def expected_inventory(self, size: int = 7) -> dict[str, dict[str, object]]:
        names = release_state.required_archive_names(self.VERSION) | {"release-manifest.json"}
        return {name: {"size": size, "sha256": self.DIGEST} for name in names}

    def valid_release(self, size: int = 7) -> dict[str, object]:
        return {
            "tag_name": f"v{self.VERSION}", "tag_commit": self.COMMIT,
            "target_commitish": self.COMMIT, "draft": True, "prerelease": False,
            "assets": [
                {"name": name, "size": size, "digest": self.DIGEST, "state": "uploaded"}
                for name in sorted(self.expected_inventory(size))
            ],
        }

    def validate(self, release: dict[str, object], *, size: int = 7,
                 commit: str | None = None) -> dict[str, object]:
        return release_state.validate_release(
            release, expected_tag=f"v{self.VERSION}", expected_version=self.VERSION,
            expected_commit=commit or self.COMMIT, manifest_version=self.VERSION,
            expected_assets=self.expected_inventory(size),
        )

    def test_release_rejects_each_nonobject_asset_and_mixed_rows(self) -> None:
        for malformed in (None, "not-an-object", [], 7):
            with self.subTest(row=malformed):
                release = self.valid_release()
                release["assets"].append(malformed)
                result = self.validate(release)
                self.assertEqual(result["error"], "release contains a malformed asset")

    def test_release_sizes_are_exact_integers_above_float_precision_boundary(self) -> None:
        size = 2**53 + 1
        release = self.valid_release(size)
        self.assertEqual(self.validate(release, size=size)["status"], "ready")
        release["assets"][0]["size"] += 1
        result = self.validate(release, size=size)
        self.assertEqual(result["error"], "existing release asset bytes differ from staged bytes")

    def test_release_requires_full_digest_and_full_commit_identity(self) -> None:
        release = self.valid_release()
        release["assets"][0]["digest"] = self.DIGEST[:-1] + "c"
        self.assertEqual(self.validate(release)["error"],
                         "existing release asset bytes differ from staged bytes")
        release = self.valid_release()
        release["tag_commit"] = self.COMMIT[:-1] + "c"
        self.assertEqual(self.validate(release)["error"],
                         "release tag does not target the tested versioned commit")

    def test_download_manifest_rejects_nonobject_and_mixed_rows(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-manifest-shape-") as temporary:
            root = Path(temporary)
            names = sorted(release_state.required_archive_names(self.VERSION))
            rows = [{"name": name, "size": 1, "sha256": self.DIGEST} for name in names]
            manifest_path = root / "manifest.json"
            for malformed in (None, "not-an-object", [], 7):
                manifest = {"schema_version": 1, "tag": f"v{self.VERSION}",
                            "source_commit": self.COMMIT, "version": self.VERSION,
                            "assets": [*rows, malformed]}
                manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
                with self.subTest(row=malformed), self.assertRaisesRegex(
                        release_state.ReleaseStateError, "manifest row is malformed"):
                    release_state.validate_downloaded_assets(root, manifest_path)

    def test_boolean_schema_version_is_not_integer_schema_version(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-manifest-schema-") as temporary:
            root = Path(temporary)
            manifest = {"schema_version": True, "tag": f"v{self.VERSION}",
                        "source_commit": self.COMMIT, "version": self.VERSION,
                        "assets": [{"name": name, "size": 1, "sha256": self.DIGEST}
                                   for name in sorted(release_state.required_archive_names(self.VERSION))]}
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(release_state.ReleaseStateError, "identity is malformed"):
                release_state.validate_downloaded_assets(root, manifest_path)
            with self.assertRaisesRegex(release_state.ReleaseStateError, "identity is malformed"):
                release_state.expected_api_assets(manifest_path)

    def test_player_sidecars_are_exact_and_bound_to_manifest_archives(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-player-sidecar-") as temporary:
            root = Path(temporary)
            files: dict[str, bytes] = {}
            for name in sorted(release_state.required_archive_names(self.VERSION, schema_version=2)):
                if name.endswith(".sha256"):
                    archive_name = name.removesuffix(".sha256")
                    archive_digest = hashlib.sha256(files[archive_name]).hexdigest()
                    content = f"{archive_digest}  {archive_name}\n".encode("ascii")
                else:
                    content = f"archive bytes: {name}".encode("ascii")
                files[name] = content
            rows = []
            for name, content in files.items():
                (root / name).write_bytes(content)
                rows.append({"name": name, "size": len(content),
                             "sha256": hashlib.sha256(content).hexdigest()})
            manifest = {"schema_version": 2, "tag": f"v{self.VERSION}",
                        "source_commit": self.COMMIT, "version": self.VERSION,
                        "assets": rows}
            manifest_path = root / "release-manifest.json"
            manifest_path.write_text(json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n")
            manifest_download = root / "release-manifest.json"
            manifest_download.write_bytes(manifest_path.read_bytes())
            self.assertEqual(release_state.validate_downloaded_assets(root, manifest_path)["schema_version"], 2)
            sidecar_name = "glueyneo-player-0.1.0-linux-x86_64.tar.gz.sha256"
            sidecar = f"{'0' * 64}  {sidecar_name.removesuffix('.sha256')}\n".encode("ascii")
            (root / sidecar_name).write_bytes(sidecar)
            sidecar_row = next(row for row in manifest["assets"] if row["name"] == sidecar_name)
            sidecar_row.update(size=len(sidecar), sha256=hashlib.sha256(sidecar).hexdigest())
            manifest_path.write_text(json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n")
            manifest_download.write_bytes(manifest_path.read_bytes())
            with self.assertRaisesRegex(release_state.ReleaseStateError, "sidecar differs"):
                release_state.validate_downloaded_assets(root, manifest_path)


def packaged_record(output: str, marker: str, *, role: str | None = None) -> dict[str, object]:
    rows = [line[len(marker):] for line in output.splitlines() if line.startswith(marker)]
    if len(rows) != 1:
        raise release_manifest.ReleaseError(f"expected one {marker.strip()} result record, found {len(rows)}")
    try:
        record = json.loads(rows[0])
    except json.JSONDecodeError as error:
        raise release_manifest.ReleaseError(f"malformed {marker.strip()} result record") from error
    if (not isinstance(record, dict) or type(record.get("schema_version")) is not int
            or record["schema_version"] != 1):
        raise release_manifest.ReleaseError(f"invalid {marker.strip()} result record")
    if role is not None and record.get("role") != role:
        raise release_manifest.ReleaseError(f"unexpected role in {marker.strip()} result record")
    return record


_PACKAGED_CONSUMER_TARGETS = frozenset({
    "glueyneo-installed-c",
    "glueyneo-installed-cxx",
    "glueyneo-installed-sound",
    "glueyneo-installed-continuation",
    "glueyneo-installed-persistence",
    "glueyneo-installed-libfuturo",
})


def packaged_consumer_executable(consumer_build: Path, target: str) -> Path:
    """Resolve a staged consumer target at its declared config-independent output root."""
    if target not in _PACKAGED_CONSUMER_TARGETS:
        raise release_manifest.ReleaseError("unknown packaged consumer target")
    suffix = ".exe" if os.name == "nt" else ""
    build_root = consumer_build.resolve(strict=True)
    executable = build_root / f"{target}{suffix}"
    if executable.is_symlink():
        raise release_manifest.ReleaseError(
            f"packaged consumer target is not a direct build output: {target}"
        )
    if executable.is_file():
        resolved = executable.resolve(strict=True)
        if resolved.parent != build_root:
            raise release_manifest.ReleaseError(
                f"packaged consumer target resolved outside its output root: {target}"
            )
        return resolved
    release_executable = build_root / "Release" / f"{target}{suffix}"
    if release_executable.is_file():
        raise release_manifest.ReleaseError(
            f"packaged consumer target used a config-specific output directory: {target}"
        )
    raise release_manifest.ReleaseError(f"packaged SDK omitted consumer executable: {target}")


def archive_scan_failure_identity(
    label: str, findings: list[dict[str, object]], source_root: Path, sdk_root: Path,
) -> str:
    """Summarize source/install notice identity without exposing contents or host paths."""
    safe_findings = []
    for finding in findings[:8]:
        location = finding.get("location")
        normalized_location = location.replace("\\", "/") if isinstance(location, str) else ""
        drive_absolute = (len(normalized_location) >= 3 and normalized_location[0].isalpha()
                          and normalized_location[1:3] == ":/")
        if (normalized_location.startswith("/") or drive_absolute
                or ".." in normalized_location.split("/")):
            normalized_location = "<redacted-location>"
        safe_findings.append({
            "location": normalized_location[:240] if normalized_location else "<redacted-location>",
            "rules": sorted(rule for rule in finding.get("rules", []) if isinstance(rule, str))[:8],
        })
    summary: dict[str, object] = {
        "archive": label,
        "finding_count": len(findings),
        "findings": safe_findings,
    }
    try:
        identities = []
        for variant in ("static", "shared"):
            data = (sdk_root / variant / "share/licenses/Glueyneo/zlib/LICENSE").read_bytes()
            identities.append({
                "path": f"{variant}/share/licenses/Glueyneo/zlib/LICENSE",
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            })
        source_license = (source_root / "third_party/zlib/LICENSE").read_bytes()
    except OSError:
        summary["license_identity_status"] = "unavailable"
    else:
        summary["source_license"] = {
            "bytes": len(source_license),
            "sha256": hashlib.sha256(source_license).hexdigest(),
        }
        summary["installed_licenses"] = identities
    return json.dumps(summary, sort_keys=True, separators=(",", ":"))


class ReleaseArchiveScanDiagnosticTests(unittest.TestCase):
    def test_failure_summary_is_path_safe_and_binds_exact_license_bytes(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-archive-scan-diagnostic-") as temporary:
            root = Path(temporary)
            source = root / "source"
            sdk = root / "sdk"
            (source / "third_party/zlib").mkdir(parents=True)
            license_bytes = b"upstream license fixture\n"
            (source / "third_party/zlib/LICENSE").write_bytes(license_bytes)
            for variant in ("static", "shared"):
                target = sdk / variant / "share/licenses/Glueyneo/zlib/LICENSE"
                target.parent.mkdir(parents=True)
                target.write_bytes(license_bytes)
            findings = [
                {"location": str(root / "private"), "rules": ["private-identity"]},
                {"location": "Q:\\fixture\\private", "rules": ["private-identity"]},
            ]

            summary = archive_scan_failure_identity("SDK", findings, source, sdk)

            self.assertNotIn(str(root), summary)
            self.assertNotIn("Q:", summary)
            self.assertIn("<redacted-location>", summary)
            self.assertIn(hashlib.sha256(license_bytes).hexdigest(), summary)
            self.assertIn('"finding_count":2', summary)

    def test_failure_summary_has_value_free_fallback_when_license_reads_fail(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-archive-scan-fallback-") as temporary:
            root = Path(temporary)
            findings = [{"location": str(root / "private"), "rules": ["private-identity"]}]
            with mock.patch.object(Path, "read_bytes", side_effect=OSError("host path must not escape")):
                summary = archive_scan_failure_identity("SDK", findings, root, root)

            self.assertNotIn(str(root), summary)
            self.assertNotIn("host path must not escape", summary)
            self.assertIn('"license_identity_status":"unavailable"', summary)


class PackagedConsumerExecutableTests(unittest.TestCase):
    def test_target_symlink_cannot_select_an_outside_executable(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-consumer-symlink-") as temporary:
            root = Path(temporary)
            build = root / "consumer-build"
            outside = root / "outside"
            build.mkdir()
            outside.mkdir()
            suffix = ".exe" if os.name == "nt" else ""
            executable = build.resolve() / f"glueyneo-installed-c{suffix}"
            external = outside.resolve() / executable.name
            external.write_bytes(b"outside executable marker")
            try:
                executable.symlink_to(external)
            except (OSError, NotImplementedError):
                # Model a Windows symlink when the current account lacks the
                # privilege; the production path must still reject it before launch.
                executable.write_bytes(b"modeled symlink target")
                original_is_symlink = Path.is_symlink

                def is_symlink(path: Path) -> bool:
                    return path == executable or original_is_symlink(path)

                with mock.patch.object(Path, "is_symlink", is_symlink):
                    with self.assertRaisesRegex(
                            release_manifest.ReleaseError, "not a direct build output"):
                        packaged_consumer_executable(build, "glueyneo-installed-c")
            else:
                with self.assertRaisesRegex(
                        release_manifest.ReleaseError, "not a direct build output"):
                    packaged_consumer_executable(build, "glueyneo-installed-c")

    def test_resolved_target_must_remain_at_the_staged_output_root(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-consumer-alias-") as temporary:
            root = Path(temporary)
            build = root / "consumer-build"
            outside = root / "outside"
            build.mkdir()
            outside.mkdir()
            suffix = ".exe" if os.name == "nt" else ""
            executable = build.resolve() / f"glueyneo-installed-c{suffix}"
            executable.write_bytes(b"regular staged output")
            resolved_elsewhere = outside.resolve() / executable.name
            resolved_elsewhere.write_bytes(b"external target")
            original_resolve = Path.resolve

            def resolve(path: Path, *args, **kwargs) -> Path:
                if path == executable:
                    return resolved_elsewhere
                return original_resolve(path, *args, **kwargs)

            with mock.patch.object(Path, "resolve", resolve):
                with self.assertRaisesRegex(
                        release_manifest.ReleaseError, "outside its output root"):
                    packaged_consumer_executable(build, "glueyneo-installed-c")


def run_packaged_examples(
    consumer_build: Path, prefix: Path, run_root: Path, *,
    environment: dict[str, str] | None = None,
) -> dict[str, object]:
    """Run the packaged continuation and persistence examples against a relocated SDK."""
    env = dict(os.environ if environment is None else environment)
    env["PATH"] = str(prefix / "bin") + os.pathsep + env.get("PATH", "")
    run_root.mkdir(parents=True)

    def invoke(name: str, arguments: list[str], *, timeout: int = 120) -> str:
        executable = packaged_consumer_executable(consumer_build, name)
        result = subprocess.run(
            [str(executable), *arguments], cwd=run_root, env=env,
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            check=False, timeout=timeout,
        )
        if result.returncode:
            raise release_manifest.ReleaseError(
                f"packaged SDK example failed ({name}, {result.returncode}): {result.stdout[-4000:]}"
            )
        return result.stdout

    media = run_root / "public-sound-mvs.bin"
    invoke("glueyneo-installed-sound", ["--write-fixture", str(media)])
    trace = run_root / "sound.trace"
    sound_output = invoke("glueyneo-installed-sound", [str(media), "--trace", str(trace)])
    if (not any(line.startswith('SDK_SOUND {"outcome":"pass"') for line in sound_output.splitlines())
            or not media.is_file() or media.stat().st_size <= 0
            or not trace.is_file() or trace.stat().st_size <= 0):
        raise release_manifest.ReleaseError("packaged sound recipe did not produce its public fixture")

    state, expected, observed = (run_root / name for name in ("position.gnst", "expected.gnct", "observed.gnct"))
    producer = packaged_record(invoke("glueyneo-installed-continuation", [
        "--produce", str(media), str(state), str(expected),
    ]), "SDK_CONTINUATION ", role="producer")
    reader = packaged_record(invoke("glueyneo-installed-continuation", [
        "--consume", str(media), str(state), str(expected), str(observed),
    ]), "SDK_CONTINUATION ", role="reader")
    for record, fields in (
        (producer, ("frames", "elapsed_cycles", "audio_frames", "nonzero_audio_samples")),
        (reader, ("frames", "elapsed_cycles", "audio_frames")),
    ):
        if (record.get("outcome") != "pass" or record.get("case_id") != "sdk.continuation.process"
                or not all(type(record.get(field)) is int and record[field] > 0 for field in fields)):
            raise release_manifest.ReleaseError("packaged continuation did not prove guest/time/video/PCM progress")
    if (producer.get("frames") != reader.get("frames")
            or producer.get("elapsed_cycles") != reader.get("elapsed_cycles")
            or producer.get("audio_frames") != reader.get("audio_frames")
            or not expected.is_file() or not observed.is_file()
            or expected.read_bytes() != observed.read_bytes()
            or reader.get("control") != "pass"):
        raise release_manifest.ReleaseError("packaged continuation trace, including video and PCM, did not match")

    portable_slot = run_root / "portable.gnsave"
    portable_producer = packaged_record(invoke("glueyneo-installed-persistence", [
        "--mode", "portable", "--role", "producer", "--value", "A",
        "--slot", str(portable_slot), "--scope", "00000000000000000000000000000021",
    ]), "SDK_PERSISTENCE ", role="producer")
    portable_reader = packaged_record(invoke("glueyneo-installed-persistence", [
        "--mode", "portable", "--role", "reader", "--slot", str(portable_slot),
        "--scope", "00000000000000000000000000000022",
    ]), "SDK_PERSISTENCE ", role="reader")
    portable_omitted = packaged_record(invoke("glueyneo-installed-persistence", [
        "--mode", "portable", "--role", "reader", "--slot", str(portable_slot),
        "--scope", "00000000000000000000000000000025", "--no-import",
    ]), "SDK_PERSISTENCE ", role="reader")
    for record in (portable_producer, portable_reader, portable_omitted):
        if (record.get("case_id") != "sdk.persistence.portable" or record.get("outcome") != "pass"
                or record.get("host_file_commit") != "not_claimed"
                or type(record.get("assertions")) is not int or record["assertions"] <= 0):
            raise release_manifest.ReleaseError("packaged portable persistence did not report guest consumption")
    if (portable_reader.get("public_observation") == portable_omitted.get("public_observation")
            or not isinstance(portable_reader.get("public_observation"), dict)
            or type(portable_reader["public_observation"].get("instructions")) is not int
            or portable_reader["public_observation"]["instructions"] <= 0
            or portable_reader.get("transfer_bytes") != 65632):
        raise release_manifest.ReleaseError("packaged portable persistence did not prove the imported guest state was consumed")

    host_dir = run_root / "host"
    host_dir.mkdir()
    host_slot = host_dir / "slot.gnsave"
    host_producer = packaged_record(invoke("glueyneo-installed-persistence", [
        "--mode", "host", "--role", "producer", "--value", "A", "--slot", str(host_slot),
        "--scratch-dir", str(host_dir), "--scope", "00000000000000000000000000000023",
    ]), "SDK_PERSISTENCE ", role="producer")
    host_reader = packaged_record(invoke("glueyneo-installed-persistence", [
        "--mode", "host", "--role", "reader", "--reopen", "--slot", str(host_slot),
        "--scratch-dir", str(host_dir), "--scope", "00000000000000000000000000000024",
    ]), "SDK_PERSISTENCE ", role="reader")
    if (host_producer.get("case_id") != "sdk.persistence.host"
            or host_reader.get("case_id") != "sdk.persistence.host"):
        raise release_manifest.ReleaseError("packaged host persistence result was mislabeled")
    if host_producer.get("outcome") == "unsupported":
        if (host_reader.get("outcome") != "unsupported"
                or host_producer.get("host_file_commit") != "unsupported"
                or host_reader.get("host_file_commit") != "unsupported"
                or not host_producer.get("reason") or not host_reader.get("reason")):
            raise release_manifest.ReleaseError("packaged unsupported host persistence result was incomplete")
        host_outcome = "unsupported"
    elif (host_producer.get("outcome") == "pass" and host_reader.get("outcome") == "pass"
          and host_producer.get("host_file_commit") == "committed_darwin_apfs"
          and host_reader.get("host_file_commit") == "read_only_reopen"
          and host_producer.get("receipt_acked") == 1 and host_reader.get("receipt_acked") == 0):
        host_outcome = "committed-and-reopened"
    else:
        raise release_manifest.ReleaseError("packaged host persistence result did not match its platform contract")

    provider = packaged_record(invoke("glueyneo-installed-libfuturo", []), "SDK_LIBFUTURO ")
    if (provider.get("outcome") != "pass"
            or provider.get("case_id") != "sdk.libfuturo.consumer"
            or provider.get("profile") != "glueyneo-mvs-v1"
            or provider.get("capability") != 1
            or provider.get("extension") != 1):
        raise release_manifest.ReleaseError(
            "packaged libfuturo consumer did not report the installed provider profile")
    return {"continuation": "guest/time/video/PCM pass", "portable_persistence": "guest-consumed",
            "host_persistence": host_outcome, "provider": "pass"}


class ReleaseManifestCompilerIdentityTests(unittest.TestCase):
    def test_generated_compiler_identity_accepts_visual_studio_string_and_filepath_cache(self):
        compiler = (
            "C:/Program Files/Microsoft Visual Studio/2022/Enterprise/VC/Tools/MSVC/"
            "14.44.35207/bin/Hostx64/x64/cl.exe"
        )
        expected = {"path_basename": "cl.exe", "id": "MSVC", "version": "19.44.35207.1"}
        with tempfile.TemporaryDirectory(prefix="glueyneo-compiler-id-") as temp:
            build = Path(temp)
            generated = build / "CMakeFiles/4.2.0/CMakeCCompiler.cmake"
            generated.parent.mkdir(parents=True)
            generated.write_text(
                f'set(CMAKE_C_COMPILER "{compiler}")\n'
                'set(CMAKE_C_COMPILER_ID "MSVC")\n'
                'set(CMAKE_C_COMPILER_VERSION "19.44.35207.1")\n',
                encoding="utf-8",
            )
            cache = build / "CMakeCache.txt"
            for cache_type in ("STRING", "FILEPATH"):
                with self.subTest(cache_type=cache_type):
                    cache.write_text(f"CMAKE_C_COMPILER:{cache_type}={compiler}\n", encoding="utf-8")
                    self.assertEqual(release_manifest.generated_compiler_identity(build), expected)

    def test_generated_compiler_identity_rejects_missing_fields(self):
        incomplete = (
            'set(CMAKE_C_COMPILER_ID "MSVC")\nset(CMAKE_C_COMPILER_VERSION "19.44.35207.1")\n',
            'set(CMAKE_C_COMPILER "C:/VS/cl.exe")\nset(CMAKE_C_COMPILER_VERSION "19.44.35207.1")\n',
            'set(CMAKE_C_COMPILER "C:/VS/cl.exe")\nset(CMAKE_C_COMPILER_ID "MSVC")\n',
        )
        for generated_text in incomplete:
            with self.subTest(generated_text=generated_text):
                with tempfile.TemporaryDirectory(prefix="glueyneo-compiler-id-missing-") as temp:
                    generated = Path(temp) / "CMakeFiles/4.2.0/CMakeCCompiler.cmake"
                    generated.parent.mkdir(parents=True)
                    generated.write_text(generated_text, encoding="utf-8")
                    with self.assertRaisesRegex(release_manifest.ReleaseError, "compiler identity"):
                        release_manifest.generated_compiler_identity(generated.parents[2])


class ReleaseConsumerCompilerIdentityTests(unittest.TestCase):
    def test_consumer_identity_uses_generated_cmake_file_when_cache_omits_compiler_id(self):
        compiler = "/usr/bin/clang"
        with tempfile.TemporaryDirectory(prefix="glueyneo-consumer-compiler-id-") as temp:
            build = Path(temp)
            generated = build / "CMakeFiles/3.31.6/CMakeCCompiler.cmake"
            generated.parent.mkdir(parents=True)
            generated.write_text(
                f'set(CMAKE_C_COMPILER "{compiler}")\n'
                'set(CMAKE_C_COMPILER_ID "Clang")\n'
                'set(CMAKE_C_COMPILER_VERSION "18.1.3")\n',
                encoding="utf-8",
            )
            (build / "CMakeCache.txt").write_text(
                "CMAKE_GENERATOR:INTERNAL=Ninja\n",
                encoding="utf-8",
            )

            self.assertEqual(
                _consumer_cache_values(build / "CMakeCache.txt"),
                {"CMAKE_GENERATOR": "Ninja", "CMAKE_C_COMPILER_ID": "Clang",
                 "CMAKE_C_COMPILER_VERSION": "18.1.3"},
            )

    def test_consumer_identity_rejects_missing_generated_compiler_metadata(self):
        with tempfile.TemporaryDirectory(prefix="glueyneo-consumer-compiler-id-missing-") as temp:
            build = Path(temp)
            generated = build / "CMakeFiles/3.31.6/CMakeCCompiler.cmake"
            generated.parent.mkdir(parents=True)
            generated.write_text(
                'set(CMAKE_C_COMPILER "/usr/bin/clang")\n'
                'set(CMAKE_C_COMPILER_ID "Clang")\n',
                encoding="utf-8",
            )
            (build / "CMakeCache.txt").write_text(
                "CMAKE_GENERATOR:INTERNAL=Ninja\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(release_manifest.ReleaseError, "compiler identity"):
                _consumer_cache_values(build / "CMakeCache.txt")


class ReleaseConsumerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="glueyneo-release-red-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "source"
        copy_release_fixture(ROOT, self.root)

    def configure(self) -> subprocess.CompletedProcess[str]:
        build = Path(self.temp.name) / "build"
        return subprocess.run(
            ["cmake", "-S", str(self.root), "-B", str(build), "-DBUILD_TESTING=OFF"],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
            timeout=60,
        )

    def test_root_manifest_controls_cmake_and_package_version(self) -> None:
        (self.root / ".release-please-manifest.json").write_text(
            '{".": "9.8.7"}\n', encoding="utf-8"
        )
        result = self.configure()
        self.assertEqual(result.returncode, 0, result.stdout)
        version_file = Path(self.temp.name) / "build" / "GlueyneoConfigVersion.cmake"
        self.assertTrue(version_file.is_file(), result.stdout)
        self.assertIn("PACKAGE_VERSION \"9.8.7\"", version_file.read_text(encoding="utf-8"))

    def test_malformed_manifest_fails_before_project_configuration(self) -> None:
        (self.root / ".release-please-manifest.json").write_text(
            '{".": "not-a-version"}\n', encoding="utf-8"
        )
        result = self.configure()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("release-please", result.stdout.lower())

    def test_release_archive_rebuilds_offline_and_relocates_consumers(self) -> None:
        repo = Path(self.temp.name) / "repo"
        copy_release_fixture(ROOT, repo, include_git_attributes=True)
        canonical_zlib_license = subprocess.run(
            ["git", "show", "HEAD:third_party/zlib/LICENSE"], cwd=ROOT,
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10,
        ).stdout
        (repo / "third_party/zlib/LICENSE").write_bytes(
            canonical_zlib_license.replace(b"\n", b"\r\n")
        )
        subprocess.run(["git", "init", "--quiet", str(repo)], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        subprocess.run(["git", "add", "--all"], cwd=repo, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        indexed_zlib_license = subprocess.run(
            ["git", "show", ":third_party/zlib/LICENSE"], cwd=repo,
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10,
        ).stdout
        self.assertEqual(indexed_zlib_license, canonical_zlib_license)
        subprocess.run(
            ["git", "-c", "user.name=Glueyneo Tests", "-c", "user.email=tests@example.org",
             "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "test: snapshot release source"],
            cwd=repo, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
        )
        (repo / ".release-please-manifest.json").write_text('{".": "9.8.7"}\n', encoding="utf-8")
        subprocess.run(
            ["git", "-c", "user.name=Glueyneo Tests", "-c", "user.email=tests@example.org",
             "-c", "commit.gpgsign=false", "commit", "--quiet", "-am", "test: bump release version"],
            cwd=repo, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
        )
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, check=True, text=True,
            stdout=subprocess.PIPE, timeout=10,
        ).stdout.strip()
        output = Path(self.temp.name) / "artifacts"
        workspace_temp = tempfile.TemporaryDirectory(
            prefix="glueyneo-packaging-test-", dir=release_manifest.workspace_parent())
        self.addCleanup(workspace_temp.cleanup)
        workspace = Path(workspace_temp.name)
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools/release_manifest.py"), "build",
             "--repo", str(repo), "--commit", commit, "--output-dir", str(output),
             "--workspace-dir", str(workspace)],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            check=False, timeout=600,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(list(workspace.iterdir()), [])
        record = json.loads(result.stdout)
        source_archive = output / record["source"]
        sdk_archive = output / record["sdk"]
        self.assertEqual(record["version"], "9.8.7")
        self.assertEqual(hashlib.sha256(source_archive.read_bytes()).hexdigest(), record["source_sha256"])
        self.assertEqual(hashlib.sha256(sdk_archive.read_bytes()).hexdigest(), record["sdk_sha256"])
        source_extract = Path(self.temp.name) / "source-extracted"
        release_manifest.safe_extract(source_archive, source_extract)
        source_root = source_extract / "glueyneo-source"
        self.assertFalse((source_root / ".gitattributes").exists())
        self.assertEqual(
            (source_root / "third_party/zlib/LICENSE").read_bytes(), canonical_zlib_license,
        )
        # The shipped archive must configure and build with the private owned-CPU
        # experiment ON even though third_party/musashi is intentionally not
        # shipped. The experiment's own documented Clang/GNU compiler gate is the
        # only accepted exception; a missing experiment source fails here.
        experiment_build = Path(self.temp.name) / "experiment-build"
        experiment_configure = subprocess.run(
            ["cmake", "-S", str(source_root), "-B", str(experiment_build),
             "-DBUILD_TESTING=OFF", "-DGLUEYNEO_BUILD_TESTS=OFF",
             "-DGLUEYNEO_CPU_EXPERIMENT=OFF",
             "-DGLUEYNEO_OWNED_CPU_EXPERIMENT=ON",
             "-DCMAKE_BUILD_TYPE=Release"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            check=False, timeout=120,
        )
        if "requires a Clang or GNU C compiler" not in experiment_configure.stdout:
            self.assertEqual(experiment_configure.returncode, 0,
                             experiment_configure.stdout)
            experiment_build_result = subprocess.run(
                ["cmake", "--build", str(experiment_build), "--target", "owned_cpu",
                 "--config", "Release", "--parallel", "2"],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                check=False, timeout=180,
            )
            self.assertEqual(experiment_build_result.returncode, 0,
                             experiment_build_result.stdout)
        source_build = Path(self.temp.name) / "offline-build"
        configure = subprocess.run(
            ["cmake", "-S", str(source_root), "-B", str(source_build),
             "-DBUILD_TESTING=OFF", "-DGLUEYNEO_BUILD_TESTS=OFF",
             "-DCMAKE_BUILD_TYPE=Release",
             "-DFETCHCONTENT_FULLY_DISCONNECTED=ON"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            check=False, timeout=120,
        )
        self.assertEqual(configure.returncode, 0, configure.stdout)
        build = subprocess.run(
            ["cmake", "--build", str(source_build), "--config", "Release", "--parallel", "2"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            check=False, timeout=180,
        )
        self.assertEqual(build.returncode, 0, build.stdout)
        guide = subprocess.run(
            [sys.executable, str(source_root / "tests/consumers/test_example_docs.py"), "--mode", "commands"],
            cwd=source_root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            check=False, timeout=900,
        )
        self.assertEqual(guide.returncode, 0, guide.stdout)
        self.assertIn('"commands_executed": 28', guide.stdout)

        sdk_extract = Path(self.temp.name) / "sdk-extracted"
        release_manifest.safe_extract(sdk_archive, sdk_extract)
        sdk_root = sdk_extract / f"glueyneo-sdk-{record['version']}"
        manifest = json.loads((sdk_root / "artifact-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_commit"], commit)
        self.assertEqual(manifest["version"], record["version"])
        self.assertEqual(
            manifest["source_archive"]["sha256"],
            hashlib.sha256(source_archive.read_bytes()).hexdigest(),
        )
        for asset in manifest["assets"]:
            asset_path = sdk_root / asset["path"]
            self.assertTrue(asset_path.is_file(), asset["path"])
            self.assertEqual(hashlib.sha256(asset_path.read_bytes()).hexdigest(), asset["sha256"])
            self.assertEqual(asset_path.stat().st_size, asset["size"])
        example_closure = {
            "consumer-example/source/libfuturo_consumer.c": "tests/consumers/libfuturo_consumer.c",
            "consumer-example/source/continuation.c": "examples/continuation.c",
            "consumer-example/source/persistence.c": "examples/persistence.c",
            "consumer-example/source/persistence_host.c": "examples/persistence_host.c",
            "consumer-example/source/persistence_host.h": "examples/persistence_host.h",
            "consumer-example/source/public_persistence_guest.c": "tests/fixture/public_persistence_guest.c",
            "docs/sdk-examples.md": "docs/sdk-examples.md",
            "docs/native-state.md": "docs/native-state.md",
            "docs/native-save.md": "docs/native-save.md",
            "docs/testing.md": "docs/testing.md",
            "docs/frontend-continuation.md": "docs/frontend-continuation.md",
            "docs/libfuturo-integration.md": "docs/libfuturo-integration.md",
            "docs/libfuturo-handoff.md": "docs/libfuturo-handoff.md",
            "docs/libfuturo-profile.md": "docs/libfuturo-profile.md",
            "docs/libfuturo-extension-proposal.md": "docs/libfuturo-extension-proposal.md",
        }
        for packaged, original in example_closure.items():
            self.assertEqual((sdk_root / packaged).read_bytes(), (source_root / original).read_bytes(), packaged)
        notices = {
            "libretro/libretro.h": "third_party/libretro/libretro.h",
            "libretro/NOTICE.md": "third_party/libretro/NOTICE.md",
            "chips/NOTICE.md": "third_party/chips/NOTICE.md",
            "ymfm/LICENSE": "third_party/ymfm/LICENSE",
            "ymfm/NOTICE.md": "third_party/ymfm/NOTICE.md",
            "zlib/LICENSE": "third_party/zlib/LICENSE",
        }
        for variant in ("static", "shared"):
            for notice, original in notices.items():
                self.assertEqual((sdk_root / variant / "share/licenses/Glueyneo" / notice).read_bytes(),
                                 (source_root / original).read_bytes(), f"{variant}/{notice}")
        consumer_source = sdk_root / "consumer-example/source"
        self.assertEqual((consumer_source / ".release-please-manifest.json").read_bytes(),
                         (source_root / ".release-please-manifest.json").read_bytes())
        cmake_sources = [sdk_root / "README.md"]
        cmake_sources.extend(sorted((sdk_root / "static").rglob("*.cmake")))
        cmake_sources.extend(sorted((sdk_root / "shared").rglob("*.cmake")))
        for path in cmake_sources:
            self.assertNotIn(str(repo), path.read_text(encoding="utf-8"))
            self.assertNotIn(str(source_root), path.read_text(encoding="utf-8"))
        source_cmake = (source_root / "CMakeLists.txt").read_text(encoding="utf-8")
        self.assertNotRegex(
            source_cmake,
            r"FetchContent_Declare|ExternalProject_Add|CPMAddPackage|file\s*\(\s*DOWNLOAD|COMMAND\s+(?:curl|wget)\b",
        )
        self.assertIn("static", {path.name for path in sdk_root.iterdir() if path.is_dir()})
        self.assertIn("shared", {path.name for path in sdk_root.iterdir() if path.is_dir()})

        moved_sdk = Path(self.temp.name) / "relocated" / "sdk"
        moved_sdk.parent.mkdir()
        shutil.move(str(sdk_root), moved_sdk)
        disabled_repo = repo.with_name("repo-unavailable")
        disabled_source = source_root.with_name("source-unavailable")
        disabled_build = source_build.with_name("build-unavailable")
        repo.rename(disabled_repo)
        source_root.rename(disabled_source)
        source_build.rename(disabled_build)
        for variant in ("static", "shared"):
            prefix = moved_sdk / variant
            fixture = prefix / "share/glueyneo/diagnostic-original-a.bin"
            runner = next((prefix / "bin").glob("glueyneo-diagnostic*"))
            diagnostic = subprocess.run(
                [str(runner), "--check-fixture", str(fixture)],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                check=False, timeout=30,
            )
            self.assertEqual(diagnostic.returncode, 0, diagnostic.stdout)
            consumer_source = moved_sdk / "consumer-example/source"
            consumer_build = Path(self.temp.name) / f"consumer-{variant}"
            configure = subprocess.run(
                ["cmake", "-S", str(consumer_source), "-B", str(consumer_build),
                 f"-DGlueyneo_DIR={prefix / 'lib/cmake/Glueyneo'}",
                 "-DGLUEYNEO_CONSUMER_C_SOURCE=diagnostic.c", "-DCMAKE_BUILD_TYPE=Release"],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                check=False, timeout=60,
            )
            self.assertEqual(configure.returncode, 0, configure.stdout)
            build = subprocess.run(
                ["cmake", "--build", str(consumer_build), "--config", "Release", "--parallel", "2"],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                check=False, timeout=120,
            )
            self.assertEqual(build.returncode, 0, build.stdout)
            cache = (consumer_build / "CMakeCache.txt").read_text(encoding="utf-8")
            multi_config = any(line.startswith("CMAKE_CONFIGURATION_TYPES:")
                               for line in cache.splitlines())
            consumer_exe = packaged_consumer_executable(
                consumer_build, "glueyneo-installed-c"
            )
            consumer_cxx_exe = packaged_consumer_executable(
                consumer_build, "glueyneo-installed-cxx"
            )
            if multi_config:
                self.assertEqual(consumer_exe.parent, consumer_build.resolve())
                self.assertEqual(consumer_cxx_exe.parent, consumer_build.resolve())
            consumer_env = os.environ.copy()
            consumer_env["PATH"] = (str(prefix / "bin") + os.pathsep
                                     + consumer_env.get("PATH", ""))
            consumer = subprocess.run(
                [str(consumer_exe), str(fixture)],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                check=False, timeout=30, env=consumer_env,
            )
            self.assertEqual(consumer.returncode, 0, "installed C consumer failed")
            self.assertIn('"outcome":"pass"', consumer.stdout)
            consumer_cxx = subprocess.run(
                [str(consumer_cxx_exe)],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                check=False, timeout=30, env=consumer_env,
            )
            self.assertEqual(consumer_cxx.returncode, 0, "installed C++ consumer failed")
            self.assertIn('SDK_CONSUMER_CPP {"schema_version":1,"case_id":"sdk.consumer.cpp","outcome":"pass"',
                          consumer_cxx.stdout)
            examples = run_packaged_examples(
                consumer_build, prefix, Path(self.temp.name) / f"examples-{variant}",
            )
            self.assertEqual(examples["continuation"], "guest/time/video/PCM pass")
            self.assertEqual(examples["portable_persistence"], "guest-consumed")
            self.assertIn(examples["host_persistence"], {"unsupported", "committed-and-reopened"})
            self.assertEqual(examples["provider"], "pass")
        self.assertFalse(repo.exists())
        self.assertFalse(source_root.exists())
        self.assertFalse(source_build.exists())
        self.assertTrue(disabled_repo.exists())
        self.assertTrue(disabled_source.exists())
        self.assertTrue(disabled_build.exists())
        content_errors = []
        for label, archive in (("source", source_archive), ("SDK", sdk_archive)):
            try:
                report = public_content.scan_archive(archive)
            except public_content.ContentError as error:
                content_errors.append(f"{label}: {error}")
            else:
                if report["findings"]:
                    self.fail(archive_scan_failure_identity(
                        label, report["findings"], disabled_source, moved_sdk
                    ))
        self.assertEqual(content_errors, [], "; ".join(content_errors))

    def test_archive_extraction_rejects_traversal_and_links(self) -> None:
        for member in (
            tarfile.TarInfo("../outside"),
            tarfile.TarInfo("glueyneo-source/link"),
        ):
            archive = Path(self.temp.name) / f"unsafe-{len(list(Path(self.temp.name).glob('unsafe-*')))}.tar.gz"
            with tarfile.open(archive, "w:gz") as stream:
                if member.name.endswith("link"):
                    member.type = tarfile.SYMTYPE
                    member.linkname = "../../outside"
                    stream.addfile(member)
                else:
                    body = b"unsafe"
                    member.size = len(body)
                    stream.addfile(member, io.BytesIO(body))
            with self.assertRaises(release_manifest.ReleaseError):
                release_manifest.safe_extract(archive, Path(self.temp.name) / "unsafe-extract")

    def test_downloaded_release_requires_exact_bytes_and_complete_archive_set(self) -> None:
        download = Path(self.temp.name) / "downloaded"
        download.mkdir()
        contents = {
            "glueyneo-source-0.1.0.tar.gz": b"source archive",
            "glueyneo-sdk-0.1.0-linux-x86_64.tar.gz": b"linux archive",
            "glueyneo-sdk-0.1.0-macos-arm64.tar.gz": b"mac archive",
            "glueyneo-sdk-0.1.0-windows-x86_64.tar.gz": b"windows archive",
        }
        rows = []
        for name, data in contents.items():
            (download / name).write_bytes(data)
            rows.append({"name": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        source_commit = "a" * 40
        manifest = {"schema_version": 1, "tag": "v0.1.0", "source_commit": source_commit,
                    "version": "0.1.0", "assets": rows}
        staged_manifest = Path(self.temp.name) / "expected-release-manifest.json"
        staged_manifest.write_text(json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n")
        (download / "release-manifest.json").write_bytes(staged_manifest.read_bytes())

        result = release_state.validate_downloaded_assets(download, staged_manifest)
        self.assertEqual(result["outcome"], "pass")
        self.assertEqual(result["source_commit"], source_commit)

        linux_archive = download / "glueyneo-sdk-0.1.0-linux-x86_64.tar.gz"
        linux_archive.write_bytes(b"x" + contents[linux_archive.name][1:])
        with self.assertRaises(release_state.ReleaseStateError):
            release_state.validate_downloaded_assets(download, staged_manifest)
        linux_archive.write_bytes(contents[linux_archive.name])
        (download / "unexpected.zip").write_bytes(b"extra")
        with self.assertRaises(release_state.ReleaseStateError):
            release_state.validate_downloaded_assets(download, staged_manifest)
        (download / "unexpected.zip").unlink()
        (download / "glueyneo-sdk-0.1.0-linux-x86_64.tar.gz").unlink()
        with self.assertRaisesRegex(release_state.ReleaseStateError, "names differ from the manifest"):
            release_state.validate_downloaded_assets(download, staged_manifest)


class PlayerArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Stage under the neutral release workspace parent so Windows hosted
        # runners do not place the archive workspace inside a user profile.
        cls.temp = tempfile.TemporaryDirectory(
            prefix="glueyneo-player-archive-",
            dir=release_manifest.workspace_parent())
        cls.addClassCleanup(cls.temp.cleanup)
        root = Path(cls.temp.name)
        repo = root / "repo"
        copy_release_fixture(ROOT, repo, include_git_attributes=True)
        subprocess.run(["git", "init", "--quiet", str(repo)], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        subprocess.run(["git", "add", "--all"], cwd=repo, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        subprocess.run(
            ["git", "-c", "user.name=Glueyneo Tests", "-c", "user.email=tests@example.org",
             "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "test: snapshot player release source"],
            cwd=repo, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
        )
        cls.repo = repo
        cls.commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, check=True, text=True,
            stdout=subprocess.PIPE, timeout=10,
        ).stdout.strip()
        cls.output = root / "artifacts"
        workspace = root / "workspace"
        workspace.mkdir()
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools/release_manifest.py"), "build",
             "--repo", str(repo), "--commit", cls.commit, "--output-dir", str(cls.output),
             "--workspace-dir", str(workspace)],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            check=False, timeout=900,
        )
        if result.returncode:
            raise AssertionError("release archive build failed:\n" + result.stdout + result.stderr)
        cls.record = json.loads(result.stdout)
        cls.version = cls.record["version"]
        cls.player_archive = cls.output / cls.record.get(
            "player", f"glueyneo-player-{cls.version}-missing.tar.gz")
        cls.platform_name = cls.record.get("player", "").removeprefix(
            f"glueyneo-player-{cls.version}-").removesuffix(".tar.gz")

    def extract_player(self, label: str) -> Path:
        destination = Path(self.temp.name) / label
        release_manifest.safe_extract(self.player_archive, destination)
        return destination / f"glueyneo-player-{self.version}"

    def verify_player(self, root: Path, **overrides: str) -> dict[str, object]:
        return check_package.verify_player_bundle(
            root,
            platform_name=overrides.get("platform_name", self.platform_name),
            source_commit=overrides.get("source_commit", self.commit),
            version=overrides.get("version", self.version),
            source_archive_sha256=overrides.get("source_archive_sha256", self.record["source_sha256"]),
        )

    def test_release_build_produces_player_archive(self) -> None:
        self.assertIn("player", self.record,
                      "release build must expose the player archive from its static Release install")
        expected_archive = f"glueyneo-player-{self.version}-{self.platform_name}.tar.gz"
        self.assertEqual(self.record["player"], expected_archive)
        self.assertTrue(self.player_archive.is_file())
        digest = hashlib.sha256(self.player_archive.read_bytes()).hexdigest()
        self.assertEqual(self.record["player_sha256"], digest)
        sidecar = self.player_archive.with_suffix(self.player_archive.suffix + ".sha256")
        self.assertEqual(sidecar.read_text(encoding="ascii"), f"{digest}  {self.player_archive.name}\n")

        root = self.extract_player("relocated-player")
        result = self.verify_player(root)
        self.assertEqual(result["outcome"], "pass")
        self.assertEqual(result["source_commit"], self.commit)
        self.assertEqual(result["version"], self.version)

        sdk_extract = Path(self.temp.name) / "sdk-extracted"
        sdk_archive = self.output / self.record["sdk"]
        release_manifest.safe_extract(sdk_archive, sdk_extract)
        sdk_root = sdk_extract / f"glueyneo-sdk-{self.version}"
        sdk_manifest = json.loads((sdk_root / "artifact-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(sdk_manifest["source_commit"], self.commit)
        self.assertEqual(sdk_manifest["source_archive"]["sha256"], self.record["source_sha256"])
        for variant in ("static", "shared"):
            variant_root = sdk_root / variant
            variant_core = list((variant_root / "lib/libretro").glob("glueyneo_libretro.*"))
            self.assertEqual(len(variant_core), 1)
            runtime_info = check_package._load_player_core_system_info(variant_core[0])
            self.assertEqual(runtime_info["library_version"], f"{self.version} (source {self.commit})")
            self.assertEqual(runtime_info["valid_extensions"], "bin|gnmv|zip")
        static = sdk_root / "static"
        source_map = {
            "core/": "lib/libretro/",
            "info/glueyneo_libretro.info": "share/libretro/info/glueyneo_libretro.info",
            "docs/first-play.md": "share/doc/Glueyneo/first-play.md",
            "LICENSE": "share/licenses/Glueyneo/LICENSE",
            "licenses/libretro/libretro.h": "share/licenses/Glueyneo/libretro/libretro.h",
            "licenses/libretro/NOTICE.md": "share/licenses/Glueyneo/libretro/NOTICE.md",
            "licenses/chips/NOTICE.md": "share/licenses/Glueyneo/chips/NOTICE.md",
            "licenses/ymfm/LICENSE": "share/licenses/Glueyneo/ymfm/LICENSE",
            "licenses/ymfm/NOTICE.md": "share/licenses/Glueyneo/ymfm/NOTICE.md",
            "licenses/zlib/LICENSE": "share/licenses/Glueyneo/zlib/LICENSE",
        }
        for packaged, installed in source_map.items():
            if packaged.endswith("/"):
                candidates = list(static.glob(installed + "glueyneo_libretro.*"))
                packaged_core = list((root / "core").glob("glueyneo_libretro.*"))
                self.assertEqual(len(candidates), 1)
                self.assertEqual(len(packaged_core), 1)
                self.assertEqual(packaged_core[0].read_bytes(), candidates[0].read_bytes())
            else:
                self.assertEqual((root / packaged).read_bytes(), (static / installed).read_bytes())

    def test_downloaded_player_consumer_emits_source_and_archive_bound_runtime_proof(self) -> None:
        download = Path(self.temp.name) / "player-download"
        download.mkdir()
        shutil.copy2(self.player_archive, download / self.player_archive.name)
        proof = verify_downloaded_player(
            download, commit=self.commit, version=self.version,
            platform_name=self.platform_name,
            source_archive_sha256=self.record["source_sha256"],
            destination=Path(self.temp.name) / "player-consumer-proof",
        )
        self.assertEqual(proof["outcome"], "pass")
        self.assertEqual(proof["case_id"], "player.core-system-info")
        self.assertEqual(proof["source_commit"], self.commit)
        self.assertEqual(proof["archive_sha256"], self.record["player_sha256"])
        self.assertEqual(proof["source_archive_sha256"], self.record["source_sha256"])
        self.assertRegex(proof["core_sha256"], r"^[0-9a-f]{64}$")

    def test_player_archive_rejects_missing_and_extra_members(self) -> None:
        for label, mutate in (
            ("missing", lambda root: (root / "licenses/zlib/LICENSE").unlink()),
            ("extra", lambda root: (root / "README.md").write_text("extra", encoding="utf-8")),
        ):
            root = self.extract_player(label)
            mutate(root)
            with self.subTest(case=label), self.assertRaisesRegex(
                    check_package.CheckError, "missing, extra, or wrong-platform members"):
                self.verify_player(root)

    def test_player_archive_rejects_wrong_platform_stale_version_and_source(self) -> None:
        root = self.extract_player("identity-controls")
        wrong_platform = next(name for name in check_package.PLAYER_PLATFORMS
                              if name != self.platform_name)
        for overrides in (
            {"platform_name": wrong_platform},
            {"version": "9.8.7"},
            {"source_commit": "f" * 40},
            {"source_archive_sha256": "f" * 64},
        ):
            with self.subTest(overrides=overrides), self.assertRaisesRegex(
                    check_package.CheckError, "identity is stale or mismatched|identity is missing or mismatched"):
                self.verify_player(root, **overrides)

    def test_player_archive_rejects_duplicate_and_traversal_members(self) -> None:
        valid_members = release_manifest.validate_members(self.player_archive)
        duplicate = Path(self.temp.name) / "duplicate-player.tar.gz"
        traversal = Path(self.temp.name) / "traversal-player.tar.gz"
        for destination, add_duplicate, add_traversal in (
            (duplicate, True, False), (traversal, False, True),
        ):
            with tarfile.open(self.player_archive, "r:gz") as source, \
                    tarfile.open(destination, "w:gz") as target:
                for member in valid_members:
                    body = source.extractfile(member) if member.isfile() else None
                    target.addfile(member, body)
                    if add_duplicate and member.isfile():
                        target.addfile(member, source.extractfile(member))
                        break
                if add_traversal:
                    unsafe = tarfile.TarInfo("../outside")
                    unsafe.size = 6
                    target.addfile(unsafe, io.BytesIO(b"unsafe"))
            with self.subTest(archive=destination.name), self.assertRaises(release_manifest.ReleaseError):
                release_manifest.safe_extract(destination, Path(self.temp.name) / destination.stem)


class InterruptedPlayerStagingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="glueyneo-player-interruption-")
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name).resolve()
        cls.repo = cls.root / "repo"
        copy_release_fixture(ROOT, cls.repo, include_git_attributes=True)
        subprocess.run(["git", "init", "--quiet", str(cls.repo)], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        subprocess.run(["git", "add", "--all"], cwd=cls.repo, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        subprocess.run(
            ["git", "-c", "user.name=Glueyneo Tests", "-c", "user.email=tests@example.org",
             "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "test: snapshot interruption source"],
            cwd=cls.repo, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
        )
        cls.commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=cls.repo, check=True, text=True,
            stdout=subprocess.PIPE, timeout=10,
        ).stdout.strip()
        cls.version = release_manifest.read_commit(cls.repo, cls.commit)[1]
        system = {"darwin": "macos", "windows": "windows"}.get(
            platform.system().lower(), platform.system().lower())
        machine = {"amd64": "x86_64", "aarch64": "arm64", "x86-64": "x86_64"}.get(
            platform.machine().lower(), platform.machine().lower())
        cls.platform_name = f"{system}-{machine}"
        if cls.platform_name not in release_manifest.PLAYER_PLATFORMS:
            raise RuntimeError(f"player interruption fixture does not support {cls.platform_name}")

        cls.output_root = cls.root / "outputs"
        cls.output_root.mkdir()
        cls.source_archive = cls.root / f"glueyneo-source-{cls.version}.tar.gz"
        raw_tar = cls.root / "source-fixture.tar"
        raw_source = subprocess.run(
            ["git", "archive", "--format=tar", "--prefix=glueyneo-source/",
             cls.commit, *release_manifest.SOURCE_PATHS],
            cwd=cls.repo, check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=60,
        )
        if raw_source.returncode:
            raise AssertionError(raw_source.stderr.decode(errors="replace"))
        raw_tar.write_bytes(raw_source.stdout)
        source_tree = cls.root / "source-tree"
        source_tree.mkdir()
        release_manifest.safe_extract_raw_tar(raw_tar, source_tree)
        release_manifest.write_archive(source_tree, cls.source_archive, "")
        cls.source_archive_sha256 = release_manifest.sha256_file(cls.source_archive)

        cmake = shutil.which("cmake")
        if cmake is None:
            raise RuntimeError("CMake is required for the player interruption fixture")
        cls.build = cls.root / "build"
        cls.static_prefix = cls.root / "static-install"
        configure = [cmake, "-S", str(cls.repo), "-B", str(cls.build),
                     "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_TESTING=OFF",
                     "-DGLUEYNEO_BUILD_TESTS=OFF", "-DBUILD_SHARED_LIBS=OFF",
                     f"-DGLUEYNEO_SOURCE_COMMIT={cls.commit}",
                     f"-DCMAKE_INSTALL_PREFIX={cls.static_prefix}"]
        if platform.system() == "Windows":
            configure[1:1] = ["-G", "Ninja"]
        started = time.monotonic()
        release_manifest.run(configure, cwd=cls.repo, timeout=120)
        build_command = [cmake, "--build", str(cls.build), "--parallel", "2"]
        install_command = [cmake, "--install", str(cls.build)]
        if platform.system() == "Windows":
            build_command.extend(["--config", "Release"])
            install_command.extend(["--config", "Release"])
        release_manifest.run(build_command, cwd=cls.repo, timeout=300)
        release_manifest.run(install_command, cwd=cls.repo, timeout=60)
        cls.static_setup_seconds = time.monotonic() - started

        cls.child_script = cls.root / "interrupt-player-staging.py"
        cls.child_script.write_text(textwrap.dedent(r'''
            import json
            import os
            from pathlib import Path
            import sys
            import tarfile

            sys.path.insert(0, str(Path(sys.argv[1]) / "tools"))
            import release_manifest

            repo, static_prefix, output_dir, staging_dir = map(Path, sys.argv[2:6])
            commit, version, source_archive = sys.argv[6:9]
            platform_name, point = sys.argv[9:11]

            def barrier():
                Path(os.environ["GLUEYNEO_READY_FILE"]).write_text("ready")
                blocked = Path(os.environ["GLUEYNEO_BLOCK_FILE"])
                while not blocked.exists():
                    import time
                    time.sleep(0.01)

            if point in {"core", "info"}:
                original_copy2 = release_manifest.shutil.copy2
                def copy2(source, destination, *args, **kwargs):
                    result = original_copy2(source, destination, *args, **kwargs)
                    relative = Path(destination).relative_to(staging_dir)
                    if ((point == "core" and relative.parts[:1] == ("core",))
                            or (point == "info" and relative.as_posix() == "info/glueyneo_libretro.info")):
                        barrier()
                    return result
                release_manifest.shutil.copy2 = copy2

            if point == "manifest":
                original_write_bytes = Path.write_bytes
                def write_bytes(path, data):
                    if path.name == "artifact-manifest.json":
                        partial = data[:max(1, len(data) // 2)]
                        result = original_write_bytes(path, partial)
                        barrier()
                        return original_write_bytes(path, data)
                    return original_write_bytes(path, data)
                Path.write_bytes = write_bytes

            if point == "archive":
                original_addfile = tarfile.TarFile.addfile
                state = [False]
                def addfile(stream, member, fileobj=None):
                    result = original_addfile(stream, member, fileobj)
                    if member.isfile() and not state[0]:
                        state[0] = True
                        barrier()
                    return result
                tarfile.TarFile.addfile = addfile

            result = release_manifest.build_player_archive(
                repo, static_prefix, output_dir, staging_dir, commit=commit,
                version=version, source_archive=Path(source_archive),
                platform_name=platform_name)
            print(json.dumps({"name": result[0], "sha256": result[1]}, sort_keys=True))
        ''').lstrip(), encoding="utf-8")

    def _archive_paths(self, output: Path) -> tuple[Path, Path]:
        archive = output / f"glueyneo-player-{self.version}-{self.platform_name}.tar.gz"
        return archive, archive.with_suffix(archive.suffix + ".sha256")

    def _child_args(self, output: Path, staging: Path, point: str) -> list[str]:
        return [
            sys.executable, str(self.child_script), str(ROOT), str(self.repo),
            str(self.static_prefix), str(output), str(staging), self.commit,
            self.version, str(self.source_archive), self.platform_name, point,
        ]

    def _interrupt(self, point: str, output: Path, staging: Path) -> subprocess.CompletedProcess[str]:
        ready = self.root / f"ready-{point}-{time.monotonic_ns()}"
        blocked = self.root / f"blocked-{point}-{time.monotonic_ns()}"
        env = check_package.clean_environment()
        env["GLUEYNEO_READY_FILE"] = str(ready)
        env["GLUEYNEO_BLOCK_FILE"] = str(blocked)
        process = subprocess.Popen(
            self._child_args(output, staging, point), cwd=ROOT, env=env, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=(os.name != "nt"),
            creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0),
        )
        deadline = time.monotonic() + 60
        while not ready.is_file() and process.poll() is None and time.monotonic() < deadline:
            time.sleep(0.01)
        if not ready.is_file():
            if process.poll() is None:
                if os.name == "nt":
                    process.kill()
                else:
                    os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=10)
            self.fail(f"{point} producer did not reach its file barrier: {stdout}{stderr}")
        if os.name == "nt":
            process.kill()
        else:
            os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate(timeout=10)
        self.assertNotEqual(process.returncode, 0, f"{point} process completed without interruption")
        return subprocess.CompletedProcess(process.args, process.returncode, stdout, stderr)

    def _run_build(self, output: Path, staging: Path) -> dict[str, str]:
        result = subprocess.run(
            self._child_args(output, staging, "none"), cwd=ROOT,
            env=check_package.clean_environment(), text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def _verify_player(self, bundle: Path) -> dict[str, object]:
        return check_package.verify_player_bundle(
            bundle, platform_name=self.platform_name, source_commit=self.commit,
            version=self.version, source_archive_sha256=self.source_archive_sha256)

    def _extract_bundle(self, archive: Path, label: str) -> Path:
        destination = self.root / f"extract-{label}-{time.monotonic_ns()}"
        release_manifest.safe_extract(archive, destination)
        return destination / f"glueyneo-player-{self.version}"

    def _verify_archive(self, archive: Path) -> dict[str, object]:
        sidecar = archive.with_suffix(archive.suffix + ".sha256")
        digest = release_manifest.sha256_file(archive)
        self.assertEqual(sidecar.read_text(encoding="ascii"),
                         f"{digest}  {archive.name}\n",
                         "player archive sidecar does not match the final archive bytes")
        members = release_manifest.validate_members(archive)
        self.assertTrue(members)
        prefix = f"glueyneo-player-{self.version}/"
        member_by_name = {member.name: member for member in members}
        with tarfile.open(archive, "r:gz") as stream:
            manifest_member = member_by_name[prefix + "artifact-manifest.json"]
            manifest_body = stream.extractfile(manifest_member)
            self.assertIsNotNone(manifest_body)
            manifest = json.loads(manifest_body.read())
            for asset in manifest["assets"]:
                self.assertIs(type(asset["size"]), int)
                member = member_by_name[prefix + asset["path"]]
                body_stream = stream.extractfile(member)
                self.assertIsNotNone(body_stream)
                body = body_stream.read()
                self.assertEqual(member.size, len(body))
                self.assertEqual(asset["size"], len(body))
                self.assertEqual(asset["sha256"], hashlib.sha256(body).hexdigest())
        return self._verify_player(self._extract_bundle(archive, archive.stem))

    def test_interrupted_copy_manifest_and_archive_refused(self) -> None:
        output = self.output_root / "new-output"
        output.mkdir()
        archive, sidecar = self._archive_paths(output)
        for point in ("core", "info", "manifest", "archive"):
            staging = self.root / f"staging-{point}"
            self._interrupt(point, output, staging)
            self.assertFalse(archive.exists(),
                             f"interrupted {point} staging exposed the completed archive name")
            self.assertFalse(sidecar.exists(),
                             f"interrupted {point} staging exposed an archive digest sidecar")
            if point == "archive":
                result = self._verify_player(staging)
                self.assertEqual(result["outcome"], "pass")
            else:
                with self.assertRaises(check_package.CheckError):
                    self._verify_player(staging)

    def test_interruption_preserves_prior_qualified_output(self) -> None:
        output = self.output_root / "replacement"
        output.mkdir()
        staging = self.root / "qualified-staging"
        archive_name, digest = release_manifest.build_player_archive(
            self.repo, self.static_prefix, output, staging, commit=self.commit,
            version=self.version, source_archive=self.source_archive,
            platform_name=self.platform_name)
        archive, sidecar = self._archive_paths(output)
        self.assertEqual(archive_name, archive.name)
        self.assertEqual(digest, release_manifest.sha256_file(archive))
        self._verify_archive(archive)
        prior_archive = archive.read_bytes()
        prior_sidecar = sidecar.read_bytes()

        for point in ("core", "info", "manifest", "archive"):
            failed_staging = self.root / f"replacement-staging-{point}"
            self._interrupt(point, output, failed_staging)
            self.assertEqual(archive.read_bytes(), prior_archive,
                             f"interrupted {point} replacement changed the qualified archive")
            self.assertEqual(sidecar.read_bytes(), prior_sidecar,
                             f"interrupted {point} replacement changed the qualified sidecar")
        self._verify_archive(archive)

        sidecar.write_text("0" * 64 + f"  {archive.name}\n", encoding="ascii")
        with self.assertRaises(AssertionError):
            self._verify_archive(archive)
        sidecar.write_bytes(prior_sidecar)
        bundle = self._extract_bundle(archive, "manifest-negative-control")
        manifest_path = bundle / "artifact-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["assets"][0]["sha256"] = "0" * 64
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaises(check_package.CheckError):
            self._verify_player(bundle)

        info_bundle = self._extract_bundle(archive, "info-negative-control")
        info_path = info_bundle / "info/glueyneo_libretro.info"
        correct_version = f"{self.version} (source {self.commit})"
        wrong_version = "999.999.999" if self.version != "999.999.999" else "999.999.998"
        wrong_commit = "0" * 40 if self.commit != "0" * 40 else "f" * 40
        original_info = info_path.read_text(encoding="utf-8")
        wrong_info = original_info.replace(
            f'display_version = "{correct_version}"',
            f'display_version = "{wrong_version} (source {wrong_commit})"')
        self.assertNotEqual(wrong_info, original_info)
        info_path.write_text(wrong_info, encoding="utf-8")
        manifest_path = info_bundle / "artifact-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        info_asset = next(asset for asset in manifest["assets"]
                          if asset["path"] == "info/glueyneo_libretro.info")
        info_bytes = info_path.read_bytes()
        info_asset["size"] = len(info_bytes)
        info_asset["sha256"] = hashlib.sha256(info_bytes).hexdigest()
        manifest_path.write_bytes(release_manifest.canonical_json(manifest))
        with self.assertRaises(check_package.CheckError):
            self._verify_player(info_bundle)

    def test_retry_matches_real_runtime_and_info(self) -> None:
        output = self.output_root / "retry"
        output.mkdir()
        archive, sidecar = self._archive_paths(output)
        self._interrupt("archive", output, self.root / "failed-retry-staging")
        self.assertFalse(archive.exists())
        self.assertFalse(sidecar.exists())

        result = self._run_build(output, self.root / "clean-retry-staging")
        self.assertEqual(result["name"], archive.name)
        self.assertEqual(result["sha256"], release_manifest.sha256_file(archive))
        proof = self._verify_archive(archive)
        self.assertEqual(proof["outcome"], "pass")
        self.assertEqual(proof["source_commit"], self.commit)
        self.assertEqual(proof["version"], self.version)
        self.assertEqual(proof["library_version"], f"{self.version} (source {self.commit})")
        self.assertEqual(sidecar.read_text(encoding="ascii"),
                         f"{result['sha256']}  {archive.name}\n")


def _consumer_cache_values(cache: Path) -> dict[str, str]:
    """Read cached generator settings and compiler identity from CMake's generated compiler file."""
    values: dict[str, str] = {}
    for line in cache.read_text(encoding="utf-8").splitlines():
        if line.startswith("CMAKE_GENERATOR:"):
            key, value = line.split("=", 1)
            values[key.split(":", 1)[0]] = value
    compiler = release_manifest.generated_compiler_identity(cache.parent)
    values["CMAKE_C_COMPILER_ID"] = compiler["id"]
    values["CMAKE_C_COMPILER_VERSION"] = compiler["version"]
    return values


def verify_downloaded_player(download: Path, *, commit: str, version: str,
                            platform_name: str, source_archive_sha256: str,
                            destination: Path) -> dict[str, object]:
    """Extract the exact downloaded player asset and return its real-core proof."""
    archive = download / f"glueyneo-player-{version}-{platform_name}.tar.gz"
    archive_sha256 = hashlib.sha256(archive.read_bytes()).hexdigest()
    extracted = destination / "player"
    release_manifest.safe_extract(archive, extracted)
    bundle = extracted / f"glueyneo-player-{version}"
    try:
        result = check_package.verify_player_bundle(
            bundle, platform_name=platform_name, source_commit=commit,
            version=version, source_archive_sha256=source_archive_sha256,
        )
    except check_package.CheckError as error:
        raise RuntimeError(f"downloaded player consumer failed: {error}") from error
    return {
        "outcome": result["outcome"],
        "case_id": result["case_id"],
        "platform": result["platform"],
        "source_commit": result["source_commit"],
        "version": result["version"],
        "archive": archive.name,
        "archive_sha256": archive_sha256,
        "source_archive_sha256": source_archive_sha256,
        "core_sha256": result["core_sha256"],
        "library_version": result["library_version"],
        "valid_extensions": result["valid_extensions"],
    }


def verify_downloaded_release(download: Path, staged_manifest: Path, *, commit: str, version: str,
                              platform_name: str | None = None) -> dict[str, object]:
    """Rebuild source offline and execute consumers from downloaded release bytes."""
    identity = release_state.validate_downloaded_assets(download, staged_manifest)
    if identity["source_commit"] != commit or identity["version"] != version:
        raise RuntimeError("downloaded release identity differs from the tested commit and version")
    source_archive = download / f"glueyneo-source-{version}.tar.gz"
    os_name = {"darwin": "macos", "windows": "windows"}.get(platform.system().lower(), platform.system().lower())
    machine_name = {"amd64": "x86_64", "aarch64": "arm64", "x86-64": "x86_64"}.get(
        platform.machine().lower(), platform.machine().lower())
    platform_name = platform_name or f"{os_name}-{machine_name}"
    sdk_archive = download / f"glueyneo-sdk-{version}-{platform_name}.tar.gz"
    source_archive_sha256 = hashlib.sha256(source_archive.read_bytes()).hexdigest()
    cmake = shutil.which("cmake")
    if cmake is None:
        raise RuntimeError("CMake is required for downloaded release verification")

    def run(argv: list[str], *, cwd: Path, timeout: int = 300) -> str:
        try:
            return release_manifest.run(argv, cwd=cwd, timeout=timeout)
        except release_manifest.ReleaseError as error:
            raise RuntimeError(str(error)) from error

    with tempfile.TemporaryDirectory(prefix="glueyneo-downloaded-consumer-") as temp_name:
        work = Path(temp_name)
        source_dir = work / "source"
        release_manifest.safe_extract(source_archive, source_dir)
        source_root = source_dir / "glueyneo-source"
        build = work / "offline-build"
        cases: list[dict[str, str]] = [
            {"id": "downloaded-assets", "status": "pass",
             "detail": "all downloaded bytes matched the trusted staged manifest"},
        ]
        run([cmake, "-S", str(source_root), "-B", str(build), "-DBUILD_TESTING=OFF",
             "-DGLUEYNEO_BUILD_TESTS=OFF", "-DCMAKE_BUILD_TYPE=Release",
             "-DFETCHCONTENT_FULLY_DISCONNECTED=ON"], cwd=source_root)
        run([cmake, "--build", str(build), "--config", "Release", "--parallel", "2"], cwd=source_root)
        cases.append({"id": "offline-source-build", "status": "pass",
                      "detail": "the downloaded source archive configured and built offline"})
        source_toolchain = _consumer_cache_values(build / "CMakeCache.txt")
        if not source_toolchain.get("CMAKE_C_COMPILER_ID") or not source_toolchain.get("CMAKE_C_COMPILER_VERSION"):
            raise RuntimeError("offline source build did not record its C compiler identity")
        guide = run(
            [sys.executable, str(source_root / "tests/consumers/test_example_docs.py"), "--mode", "commands"],
            cwd=source_root, timeout=900,
        )
        if ('"commands_executed": 28' not in guide or '"result_records_checked": 12' not in guide
                or '"outcome": "pass"' not in guide):
            raise RuntimeError(f"downloaded source archive guide command closure was incomplete: {guide[-4000:]}")
        cases.append({"id": "guide-command-closure", "status": "pass",
                      "detail": "28 documented commands and 12 result records passed"})
        cmake_version = run([cmake, "--version"], cwd=work).splitlines()[0]

        sdk_dir = work / "sdk"
        release_manifest.safe_extract(sdk_archive, sdk_dir)
        sdk_root = sdk_dir / f"glueyneo-sdk-{version}"
        toolchain_builds: list[dict[str, str]] = []
        for variant in ("static", "shared"):
            prefix = sdk_root / variant
            fixture = prefix / "share/glueyneo/diagnostic-original-a.bin"
            runner = next((prefix / "bin").glob("glueyneo-diagnostic*"))
            diagnostic = subprocess.run([str(runner), "--check-fixture", str(fixture)],
                                        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        check=False, timeout=30)
            if diagnostic.returncode:
                raise RuntimeError(f"relocated {variant} diagnostic failed: {diagnostic.stdout[-4000:]}")
            cases.append({"id": f"{variant}-diagnostic", "status": "pass",
                          "detail": "relocated SDK diagnostic accepted the original public fixture"})
            consumer_source = sdk_root / "consumer-example/source"
            consumer_build = work / f"consumer-{variant}"
            run([cmake, "-S", str(consumer_source), "-B", str(consumer_build),
                 f"-DGlueyneo_DIR={prefix / 'lib/cmake/Glueyneo'}",
                 "-DGLUEYNEO_CONSUMER_C_SOURCE=diagnostic.c", "-DCMAKE_BUILD_TYPE=Release"], cwd=work)
            run([cmake, "--build", str(consumer_build), "--config", "Release", "--parallel", "2"], cwd=work)
            consumer_exe = packaged_consumer_executable(
                consumer_build, "glueyneo-installed-c"
            )
            process_env = dict(__import__("os").environ)
            binary_dir = str(prefix / "bin")
            process_env["PATH"] = binary_dir + __import__("os").pathsep + process_env.get("PATH", "")
            consumer = subprocess.run([str(consumer_exe), str(fixture)],
                                      text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      check=False, timeout=30, env=process_env)
            if consumer.returncode or '"outcome":"pass"' not in consumer.stdout:
                raise RuntimeError(f"relocated {variant} SDK consumer failed: {consumer.stdout[-4000:]}")
            cases.append({"id": f"{variant}-c-consumer", "status": "pass",
                          "detail": "compiled installed C consumer passed"})
            examples = run_packaged_examples(
                consumer_build, prefix, work / f"examples-{variant}",
                environment=process_env,
            )
            if examples.get("provider") != "pass":
                raise RuntimeError(f"relocated {variant} libfuturo consumer failed")
            cases.append({"id": f"{variant}-libfuturo-consumer", "status": "pass",
                          "detail": "installed provider consumer reported the profile, capability and extension"})
            cases.append({"id": f"{variant}-continuation", "status": "pass",
                          "detail": str(examples["continuation"])})
            cases.append({"id": f"{variant}-portable-persistence", "status": "pass",
                          "detail": str(examples["portable_persistence"])})
            host_status = "unsupported" if examples["host_persistence"] == "unsupported" else "pass"
            cases.append({"id": f"{variant}-host-persistence", "status": host_status,
                          "detail": "host file-commit route is unsupported on this platform" if host_status == "unsupported"
                          else "host file persistence committed and reopened in a fresh process"})
            cache = _consumer_cache_values(consumer_build / "CMakeCache.txt")
            if not cache.get("CMAKE_C_COMPILER_ID") or not cache.get("CMAKE_C_COMPILER_VERSION"):
                raise RuntimeError(f"{variant} installed consumer build did not record its C compiler identity")
            toolchain_builds.append({"linkage": variant, "compiler_id": cache["CMAKE_C_COMPILER_ID"],
                                     "compiler_version": cache["CMAKE_C_COMPILER_VERSION"],
                                     "generator": cache.get("CMAKE_GENERATOR", "unknown")})
        player_proof: dict[str, object] | None = None
        if identity.get("schema_version") == 2:
            player_proof = verify_downloaded_player(
                download, commit=commit, version=version, platform_name=platform_name,
                source_archive_sha256=source_archive_sha256, destination=work,
            )
            cases.append({"id": "player-core-system-info", "status": "pass",
                          "detail": "downloaded player archive was relocated and its real core reported matching system info"})
        return {"outcome": "pass", "source_commit": commit, "version": version,
                "platform": platform_name, "variants": ["static", "shared"], "downloaded_byte_verification": "pass",
                "source_archive_sha256": source_archive_sha256,
                "sdk_archive_sha256": hashlib.sha256(sdk_archive.read_bytes()).hexdigest(),
                "offline_source_rebuild": "pass", "guide_command_closure": "pass",
                "relocated_consumer": "pass", "packaged_examples": "pass", "cases": cases,
                **({"player": player_proof} if player_proof is not None else {}),
                "toolchain": {"cmake_version": cmake_version, "configuration": "Release",
                              "source_compiler_id": source_toolchain["CMAKE_C_COMPILER_ID"],
                              "source_compiler_version": source_toolchain["CMAKE_C_COMPILER_VERSION"],
                              "builds": toolchain_builds}}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--verify-downloaded":
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--verify-downloaded", action="store_true")
        parser.add_argument("--directory", type=Path, required=True)
        parser.add_argument("--manifest", type=Path, required=True)
        parser.add_argument("--commit", required=True)
        parser.add_argument("--version", required=True)
        parser.add_argument("--platform")
        parser.add_argument("--output", type=Path)
        args = parser.parse_args()
        result = verify_downloaded_release(args.directory, args.manifest,
                                           commit=args.commit, version=args.version,
                                           platform_name=args.platform)
        serialized = json.dumps(result, sort_keys=True, separators=(",", ":"))
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(serialized + "\n", encoding="utf-8")
        print(serialized)
    else:
        unittest.main(verbosity=2)
