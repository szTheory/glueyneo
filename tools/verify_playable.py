#!/usr/bin/env python3
"""Clean-build and qualify the public playable tracer on the selected host.

The receipt and command logs are generated under ignored build/ and contain no
private content. An unavailable frontend or candidate gate remains unknown and
fails the aggregate result; mocks never count as evidence.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import platform
import plistlib
import posixpath
import re
import runpy
import select
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import unicodedata
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import private_paths  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "build" / "playable-qualification"
FIXTURE_SHA256 = "59ed3645b156db15e20599ab71f40d416f870472078e8f6751d2174afe7a5cf0"
YMFM_REVISION = "81aec25ccbb98f4873a255f7551ac4dadac59b4a"
Z80_REVISION = "9e88298ce56319953ac7a43213a1120359f7a3a6"
RETROARCH_SHA256 = "ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65"
INVENTORY_SCHEMA = "glueyneo.source-inventory/v1"
MAX_ARCHIVE_BYTES = 256 * 1024 * 1024
MAX_SOURCE_FILE_BYTES = 64 * 1024 * 1024
MAX_GIT_COMMAND_SECONDS = 120


class SnapshotError(RuntimeError):
    """A named fail-closed error while identifying or validating source bytes."""

    def __init__(self, reason: str, detail: str) -> None:
        super().__init__(detail)
        self.reason = reason
        # Private diagnostic metadata is deliberately absent from public error text.
        self.archive_mismatch: dict[str, Any] | None = None


@dataclass(frozen=True)
class SourceSnapshot:
    root: Path
    commit: str
    inventory: tuple[dict[str, Any], ...]
    digest: str
    archive_sha256: str


def clean_environment() -> dict[str, str]:
    """Keep host tool discovery while dropping build, loader, and Python injection."""
    blocked = {
        "CC", "CXX", "CFLAGS", "CXXFLAGS", "CPPFLAGS", "LDFLAGS",
        "CMAKE_PREFIX_PATH", "CMAKE_MODULE_PATH", "CMAKE_TOOLCHAIN_FILE",
        "CMAKE_PROJECT_INCLUDE", "CMAKE_PROJECT_INCLUDE_BEFORE", "CMAKE_GENERATOR",
        "CPATH", "C_INCLUDE_PATH", "CPLUS_INCLUDE_PATH", "OBJC_INCLUDE_PATH",
        "LIBRARY_PATH", "LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH", "DYLD_FRAMEWORK_PATH",
        "DYLD_INSERT_LIBRARIES", "PKG_CONFIG_PATH", "PKG_CONFIG_LIBDIR",
        "PYTHONPATH", "PYTHONHOME", "PYTHONUSERBASE", "GIT_DIR", "GIT_WORK_TREE",
        "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_COMMON_DIR", "GIT_CEILING_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_COUNT",
        "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_GLOBAL", "GIT_ATTR_NOSYSTEM",
        "GLUEYNEO_ARCHIVE_DIAGNOSTIC_DIR",
    }
    environment = {
        key: value for key, value in os.environ.items()
        if key not in blocked and key not in {"SDKROOT", "MACOSX_DEPLOYMENT_TARGET", "ARCHFLAGS"}
        and not key.startswith(("CMAKE_", "GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_", "GIT_TRACE", "DYLD_", "LD_"))
    }
    path_entries = []
    for entry in environment.get("PATH", "").split(os.pathsep):
        candidate = Path(entry or os.curdir).resolve()
        if candidate == ROOT or ROOT in candidate.parents:
            continue
        path_entries.append(entry)
    environment["PATH"] = os.pathsep.join(path_entries)
    environment["PYTHONNOUSERSITE"] = "1"
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["GIT_CONFIG_NOSYSTEM"] = "1"
    environment["GIT_CONFIG_GLOBAL"] = os.devnull
    environment["GIT_ATTR_NOSYSTEM"] = "1"
    return environment


def _git(repository: Path, arguments: list[str]) -> bytes:
    try:
        result = subprocess.run(
            ["git", *arguments], cwd=repository, env=clean_environment(),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise SnapshotError("git-archive-failed", f"Git source snapshot command failed ({type(error).__name__})") from error
    if result.returncode != 0:
        raise SnapshotError("git-archive-failed", "Git could not resolve or archive the committed source")
    return result.stdout


def _git_archive(repository: Path, commit: str) -> bytes:
    """Stream the tar to a bounded temporary file instead of buffering an unbounded archive."""
    command = ["git", "-c", f"core.attributesFile={os.devnull}", "archive", "--format=tar", commit]
    try:
        with tempfile.TemporaryFile() as archive_file, tempfile.TemporaryFile() as error_file:
            process = subprocess.Popen(command, cwd=repository, env=clean_environment(),
                                       stdout=archive_file, stderr=error_file)
            deadline = time.monotonic() + MAX_GIT_COMMAND_SECONDS
            while process.poll() is None:
                if archive_file.tell() > MAX_ARCHIVE_BYTES:
                    process.kill()
                    process.wait()
                    raise SnapshotError("archive-size-limit", "committed source archive exceeds the configured size bound")
                if time.monotonic() >= deadline:
                    process.kill()
                    process.wait()
                    raise SnapshotError("git-archive-timeout", "Git source archive exceeded its time bound")
                time.sleep(0.025)
            archive_size = archive_file.tell()
            if process.returncode != 0:
                raise SnapshotError("git-archive-failed", "Git could not archive the committed source")
            if archive_size > MAX_ARCHIVE_BYTES:
                raise SnapshotError("archive-size-limit", "committed source archive exceeds the configured size bound")
            archive_file.seek(0)
            archive = archive_file.read(MAX_ARCHIVE_BYTES + 1)
    except SnapshotError:
        raise
    except (OSError, subprocess.SubprocessError) as error:
        raise SnapshotError("git-archive-failed", f"Git source archive command failed ({type(error).__name__})") from error
    if len(archive) != archive_size:
        raise SnapshotError("archive-read-failed", "Git source archive could not be read completely")
    return archive


def _commit_id(repository: Path, revision: str) -> str:
    output = _git(repository, ["rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}"])
    commit = output.decode("ascii", errors="strict").strip()
    if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", commit):
        raise SnapshotError("invalid-source-commit", "Git did not return a full immutable commit ID")
    return commit


def _safe_repo_path(path: str) -> str:
    if (not path or path.startswith("/") or "\\" in path or
            unicodedata.normalize("NFC", path) != path or
            any(ord(character) < 32 or ord(character) == 127 for character in path)):
        raise SnapshotError("unsafe-archive-path", "source archive contains a non-portable or ambiguous path")
    parts = path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise SnapshotError("unsafe-archive-path", "source archive contains a non-canonical path")
    return path


def _expected_tree(repository: Path, commit: str) -> dict[str, str]:
    raw = _git(repository, ["ls-tree", "-rz", "--full-tree", commit])
    expected: dict[str, str] = {}
    folded: dict[str, str] = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        try:
            metadata, path_bytes = record.split(b"\t", 1)
            mode, object_type, _object_id = metadata.decode("ascii").split(" ")
            path = _safe_repo_path(path_bytes.decode("utf-8", errors="strict"))
        except (ValueError, UnicodeDecodeError) as error:
            raise SnapshotError("ambiguous-source-tree", "committed source tree has an ambiguous entry") from error
        for prefix in _path_prefixes(path):
            folded_path = prefix.casefold()
            if folded_path in folded and folded[folded_path] != prefix:
                raise SnapshotError("ambiguous-source-tree", "committed source tree has case-colliding paths")
            folded[folded_path] = prefix
        if path in expected:
            raise SnapshotError("ambiguous-source-tree", "committed source tree has duplicate paths")
        if object_type == "commit" or mode == "160000":
            raise SnapshotError("unsupported-submodule", "source snapshot contains a Git submodule entry")
        if object_type != "blob" or mode not in {"100644", "100755", "120000"}:
            raise SnapshotError("unsupported-source-entry", "source snapshot contains an unsupported Git tree entry")
        expected[path] = "symlink" if mode == "120000" else ("file-executable" if mode == "100755" else "file")
    for path in expected:
        if any(parent in expected for parent in _parent_paths(path)):
            raise SnapshotError("ambiguous-source-tree", "committed source tree uses a file as a directory")
    return expected


def _validate_symlink(path: str, target: str, expected: dict[str, str]) -> str:
    if (not target or target.startswith("/") or "\\" in target or
            any(ord(character) < 32 or ord(character) == 127 for character in target)):
        raise SnapshotError("unsafe-symlink", "source snapshot contains an absolute or ambiguous symlink")
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
    if resolved in ("", ".", "..") or resolved.startswith("../") or resolved.startswith("/"):
        raise SnapshotError("unsafe-symlink", "source snapshot contains a symlink that escapes its root")
    resolved = _safe_repo_path(resolved)
    if expected.get(resolved) == "symlink":
        raise SnapshotError("unsafe-symlink", "source snapshot contains a chained symlink")
    components = resolved.split("/")
    for end in range(1, len(components)):
        if expected.get("/".join(components[:end])) == "symlink":
            raise SnapshotError("unsafe-symlink", "source snapshot traverses a symlink directory")
    if resolved not in expected and not any(candidate.startswith(resolved + "/") for candidate in expected):
        raise SnapshotError("unsafe-symlink", "source snapshot contains a dangling symlink")
    return target


def inventory_tree(root: Path) -> tuple[dict[str, Any], ...]:
    """Inventory regular files and symlinks without traversing symlink directories."""
    root = root.resolve()
    rows: list[dict[str, Any]] = []
    folded: set[str] = set()
    for current, directories, files in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)
        entries = sorted(directories + files)
        directories[:] = [name for name in directories if not (current_path / name).is_symlink()]
        for name in entries:
            path = current_path / name
            relative = _safe_repo_path(path.relative_to(root).as_posix())
            if path.is_dir() and not path.is_symlink():
                continue
            folded_path = relative.casefold()
            if folded_path in folded:
                raise SnapshotError("ambiguous-materialization", "materialized source has case-colliding paths")
            folded.add(folded_path)
            metadata = path.lstat()
            if stat.S_ISREG(metadata.st_mode):
                if metadata.st_size > MAX_ARCHIVE_BYTES:
                    raise SnapshotError("source-file-size-limit", "materialized source file exceeds the configured size bound")
                rows.append({"path": relative, "type": "file",
                             "mode": "executable" if metadata.st_mode & 0o111 else "regular",
                             "bytes": metadata.st_size, "sha256": sha256(path)})
            elif stat.S_ISLNK(metadata.st_mode):
                target = os.readlink(path)
                encoded = target.encode("utf-8", errors="strict")
                rows.append({"path": relative, "type": "symlink", "target": target,
                             "bytes": len(encoded), "sha256": hashlib.sha256(encoded).hexdigest()})
            else:
                raise SnapshotError("unsupported-materialized-entry", "materialized source contains a special file")
    return tuple(sorted(rows, key=lambda row: row["path"].encode("utf-8")))


def inventory_digest(rows: tuple[dict[str, Any], ...] | list[dict[str, Any]]) -> str:
    canonical = json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _archive_members(
    archive: bytes, expected: dict[str, str],
) -> tuple[dict[str, tuple[bytes, bool]], dict[str, str], tuple[dict[str, Any], ...]]:
    """Parse a bounded Git archive once and derive rows from its actual member bytes."""
    files: dict[str, tuple[bytes, bool]] = {}
    symlinks: dict[str, str] = {}
    directories: set[str] = set()
    all_names: set[str] = set()
    folded: set[str] = set()
    try:
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
            for member in tar:
                name = member.name[:-1] if member.isdir() and member.name.endswith("/") else member.name
                name = _safe_repo_path(name)
                folded_name = name.casefold()
                if name in all_names or folded_name in folded:
                    raise SnapshotError("ambiguous-archive", "Git archive contains duplicate or case-colliding names")
                all_names.add(name)
                folded.add(folded_name)
                if member.isdir():
                    directories.add(name)
                elif member.isfile():
                    if member.size < 0 or member.size > MAX_ARCHIVE_BYTES:
                        raise SnapshotError("archive-size-limit", "Git archive member exceeds the configured size bound")
                    stream = tar.extractfile(member)
                    if stream is None:
                        raise SnapshotError("archive-read-failed", "Git archive file entry could not be read")
                    data = stream.read(MAX_ARCHIVE_BYTES + 1)
                    if len(data) > MAX_ARCHIVE_BYTES or len(data) != member.size:
                        raise SnapshotError("archive-read-failed", "Git archive file entry exceeded its declared size")
                    files[name] = (data, bool(member.mode & 0o111))
                elif member.issym():
                    symlinks[name] = member.linkname
                else:
                    raise SnapshotError("unsupported-archive-entry", "Git archive contains a non-file source entry")
    except SnapshotError:
        raise
    except (tarfile.TarError, OSError, UnicodeError) as error:
        raise SnapshotError("archive-read-failed", "Git archive could not be parsed safely") from error

    archived_types = {
        **{path: ("file-executable" if executable else "file") for path, (_data, executable) in files.items()},
        **{path: "symlink" for path in symlinks},
    }
    # A directory replacing a committed file is a type difference; ordinary
    # parent directories remain outside the committed blob/symlink map.
    archived_types.update({path: "directory" for path in directories if path in expected})
    if archived_types != expected:
        missing = expected.keys() - archived_types.keys()
        extra = archived_types.keys() - expected.keys()
        changed = {path for path in expected.keys() & archived_types.keys()
                   if expected[path] != archived_types[path]}
        examples = []
        for path in sorted(missing | extra | changed)[:5]:
            example = {"path": path[:160], "expected": expected.get(path), "archived": archived_types.get(path)}
            if len(path) > 160:
                example["path_truncated"] = True
            examples.append(example)
        error = SnapshotError(
            "incomplete-archive", "Git archive does not contain the complete committed source tree "
            f"(missing={len(missing)}, extra={len(extra)}, type_mismatches={len(changed)})")
        error.archive_mismatch = {
            "expected_count": len(expected), "archived_count": len(archived_types),
            "missing_count": len(missing), "extra_count": len(extra), "type_mismatch_count": len(changed),
            "examples": examples,
        }
        raise error
    for path in directories:
        if path in expected or not any(candidate.startswith(path + "/") for candidate in expected):
            raise SnapshotError("ambiguous-archive", "Git archive contains an unexpected directory entry")
    for path, target in symlinks.items():
        _validate_symlink(path, target, expected)

    rows: list[dict[str, Any]] = []
    for path, (data, executable) in files.items():
        rows.append({"path": path, "type": "file", "mode": "executable" if executable else "regular",
                     "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    for path, target in symlinks.items():
        try:
            encoded = target.encode("utf-8", errors="strict")
        except UnicodeError as error:
            raise SnapshotError("unsafe-symlink", "source archive contains a non-UTF-8 symlink target") from error
        rows.append({"path": path, "type": "symlink", "target": target,
                     "bytes": len(encoded), "sha256": hashlib.sha256(encoded).hexdigest()})
    rows.sort(key=lambda row: row["path"].encode("utf-8"))
    return files, symlinks, tuple(rows)


def _capture_archive_mismatch(repository: Path, commit: str, archive: bytes, error: SnapshotError) -> None:
    """Opt-in private evidence; capture failure must not replace archive rejection."""
    selected = os.environ.get("GLUEYNEO_ARCHIVE_DIAGNOSTIC_DIR")
    if not selected or error.reason != "incomplete-archive":
        return
    directory_fd = None
    temporary_name = None
    recorded = False
    try:
        directory = Path(selected).resolve(strict=True)
        if any(os.path.samefile(parent, root) for parent in (directory, *directory.parents)
               for root in (repository, ROOT)):
            raise ValueError("in-tree diagnostic directory")
        directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        name = f"glueyneo-archive-mismatch-{os.urandom(12).hex()}.json"
        temporary_name = name + ".tmp"
        descriptor = os.open(temporary_name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=directory_fd)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump({"schema": "glueyneo.archive-mismatch/v1", "commit": commit,
                       "archive_sha256": hashlib.sha256(archive).hexdigest(),
                       "mismatch": error.archive_mismatch}, stream, sort_keys=True, ensure_ascii=True)
            stream.write("\n")
        os.rename(temporary_name, name, src_dir_fd=directory_fd, dst_dir_fd=directory_fd)
        recorded = True
    except (OSError, ValueError, AttributeError, NotImplementedError):
        pass
    finally:
        if directory_fd is not None:
            if temporary_name is not None and not recorded:
                try:
                    os.unlink(temporary_name, dir_fd=directory_fd)
                except OSError:
                    pass
            try:
                os.close(directory_fd)
            except OSError:
                pass
    status = "recorded" if recorded else "unavailable"
    error.args = (f"{error} (private diagnostic {status})",)


def create_snapshot(repository: Path, revision: str, destination: Path) -> SourceSnapshot:
    """Materialize and verify the complete committed Git archive without checkout inputs."""
    repository = repository.resolve()
    commit = _commit_id(repository, revision)
    expected = _expected_tree(repository, commit)
    archive = _git_archive(repository, commit)

    try:
        files, symlinks, archive_rows = _archive_members(archive, expected)
    except SnapshotError as error:
        _capture_archive_mismatch(repository, commit, archive, error)
        raise

    destination = destination.absolute()
    if destination.exists() or destination.is_symlink():
        raise SnapshotError("snapshot-destination-exists", "source snapshot destination must be fresh")
    try:
        destination.mkdir(parents=True, exist_ok=False)
        directory_names = {parent for name in expected for parent in _parent_paths(name)}
        for directory in sorted(directory_names, key=lambda value: (value.count("/"), value)):
            (destination / Path(*directory.split("/"))).mkdir(exist_ok=True)
        for path, (data, executable) in files.items():
            target_path = destination / Path(*path.split("/"))
            with target_path.open("xb") as stream:
                stream.write(data)
            target_path.chmod(0o755 if executable else 0o644)
        for path, target in symlinks.items():
            (destination / Path(*path.split("/"))).symlink_to(target)
    except (OSError, ValueError) as error:
        shutil.rmtree(destination, ignore_errors=True)
        raise SnapshotError("snapshot-materialization-failed", "committed source snapshot could not be materialized") from error

    rows = inventory_tree(destination)
    if rows != archive_rows:
        raise SnapshotError("snapshot-inventory-mismatch", "materialized source inventory differs from archived member bytes")
    for path, target in symlinks.items():
        _validate_symlink(path, target, expected)
    actual_types = {
        row["path"]: ("file-executable" if row["type"] == "file" and row["mode"] == "executable"
                       else "file" if row["type"] == "file" else "symlink")
        for row in rows
    }
    if actual_types != expected:
        raise SnapshotError("incomplete-snapshot", "materialized source inventory differs from the committed tree")
    return SourceSnapshot(destination, commit, rows, inventory_digest(rows), hashlib.sha256(archive).hexdigest())


def _parent_paths(path: str) -> set[str]:
    parts = path.split("/")
    return {"/".join(parts[:index]) for index in range(1, len(parts))}


def _path_prefixes(path: str) -> tuple[str, ...]:
    parts = path.split("/")
    return tuple("/".join(parts[:index]) for index in range(1, len(parts) + 1))


def _materialized_directories(root: Path) -> frozenset[str]:
    """Real (non-symlink) directories under root, as repository-relative POSIX paths."""
    root = root.resolve()
    found: set[str] = set()
    for current, directories, _files in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)
        directories[:] = [name for name in directories if not (current_path / name).is_symlink()]
        for name in directories:
            found.add(_safe_repo_path((current_path / name).relative_to(root).as_posix()))
    return frozenset(found)


def _inventory_directories(rows: tuple[dict[str, Any], ...] | list[dict[str, Any]]) -> frozenset[str]:
    found: set[str] = set()
    for row in rows:
        found |= _parent_paths(row["path"])
    return frozenset(found)


def verify_snapshot(snapshot: SourceSnapshot) -> tuple[tuple[dict[str, Any], ...], str]:
    """Compare file/symlink rows and the directory set against the archive-time snapshot.

    The directory set must equal the parent directories of the recorded rows, so an
    added empty directory fails here at the lane that created it (04-52).
    """
    rows = inventory_tree(snapshot.root)
    digest = inventory_digest(rows)
    if rows != snapshot.inventory or digest != snapshot.digest:
        raise SnapshotError("snapshot-inventory-mismatch", "materialized source inventory changed after archive creation")
    if _materialized_directories(snapshot.root) != _inventory_directories(snapshot.inventory):
        raise SnapshotError("snapshot-inventory-mismatch", "materialized source directory set changed after archive creation")
    return rows, digest


def snapshot_record(snapshot: SourceSnapshot) -> dict[str, Any]:
    return {
        "status": "pass", "commit": snapshot.commit, "schema": INVENTORY_SCHEMA,
        "digest_algorithm": "sha256(canonical-json-v1)",
        "inventory_sha256": snapshot.digest, "archive_sha256": snapshot.archive_sha256,
        "entry_count": len(snapshot.inventory),
        "file_count": sum(row["type"] == "file" for row in snapshot.inventory),
        "symlink_count": sum(row["type"] == "symlink" for row in snapshot.inventory),
        "entries": list(snapshot.inventory),
    }


def validate_snapshot_record(record: dict[str, Any], repository: Path | None = None) -> None:
    """Reject malformed, incomplete-count, or stale source inventory receipts."""
    if (record.get("status") != "pass" or record.get("schema") != INVENTORY_SCHEMA or
            record.get("digest_algorithm") != "sha256(canonical-json-v1)" or
            not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", str(record.get("commit", ""))) or
            not re.fullmatch(r"[0-9a-f]{64}", str(record.get("archive_sha256", "")))):
        raise SnapshotError("snapshot-record-invalid", "source snapshot receipt identity is incomplete")
    entries = record.get("entries")
    if not isinstance(entries, list):
        raise SnapshotError("snapshot-record-invalid", "source snapshot receipt has no inventory rows")
    for field in ("entry_count", "file_count", "symlink_count"):
        value = record.get(field)
        if type(value) is not int or value < 0:
            raise SnapshotError("snapshot-record-invalid", f"source snapshot receipt has an invalid {field}")
    paths: set[str] = set()
    folded: set[str] = set()
    previous = b""
    file_count = symlink_count = 0
    expected: dict[str, str] = {}
    symlinks: list[tuple[str, str]] = []
    for row in entries:
        if not isinstance(row, dict):
            raise SnapshotError("snapshot-record-invalid", "source snapshot receipt contains a malformed row")
        path = _safe_repo_path(str(row.get("path", "")))
        encoded_path = path.encode("utf-8")
        if encoded_path <= previous or path in paths or path.casefold() in folded:
            raise SnapshotError("snapshot-record-invalid", "source snapshot receipt paths are duplicated or unordered")
        previous = encoded_path
        paths.add(path)
        folded.add(path.casefold())
        digest = row.get("sha256")
        byte_count = row.get("bytes")
        if type(byte_count) is not int or byte_count < 0 or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise SnapshotError("snapshot-record-invalid", "source snapshot receipt contains an invalid byte identity")
        if row.get("type") == "file":
            mode = row.get("mode")
            if mode not in {"regular", "executable"}:
                raise SnapshotError("snapshot-record-invalid", "source snapshot file row has an invalid mode")
            expected[path] = "file-executable" if mode == "executable" else "file"
            if set(row) != {"path", "type", "mode", "bytes", "sha256"}:
                raise SnapshotError("snapshot-record-invalid", "source snapshot file row has unexpected fields")
            file_count += 1
        elif row.get("type") == "symlink":
            expected[path] = "symlink"
            target = row.get("target")
            if not isinstance(target, str) or len(target.encode("utf-8")) != byte_count:
                raise SnapshotError("snapshot-record-invalid", "source snapshot symlink row has an invalid target")
            if hashlib.sha256(target.encode("utf-8")).hexdigest() != digest:
                raise SnapshotError("snapshot-record-invalid", "source snapshot symlink digest does not match its target")
            if set(row) != {"path", "type", "target", "bytes", "sha256"}:
                raise SnapshotError("snapshot-record-invalid", "source snapshot symlink row has unexpected fields")
            symlink_count += 1
            symlinks.append((path, target))
        else:
            raise SnapshotError("snapshot-record-invalid", "source snapshot receipt contains an unsupported entry type")
    for path, target in symlinks:
        _validate_symlink(path, target, expected)
    actual_digest = inventory_digest(entries)
    if (record.get("inventory_sha256") != actual_digest or
            record.get("entry_count") != len(entries) or
            record.get("file_count") != file_count or
            record.get("symlink_count") != symlink_count):
        raise SnapshotError("snapshot-record-digest-mismatch", "source snapshot receipt inventory is missing, stale, or inconsistent")
    if repository is not None:
        repository = repository.resolve()
        if _expected_tree(repository, str(record["commit"])) != expected:
            raise SnapshotError("snapshot-record-incomplete", "source snapshot receipt does not list the complete committed tree")
        archive = _git_archive(repository, str(record["commit"]))
        if hashlib.sha256(archive).hexdigest() != record["archive_sha256"]:
            raise SnapshotError("snapshot-record-source-mismatch", "source snapshot receipt archive digest does not match its commit")
        _files, _symlinks, archive_rows = _archive_members(archive, expected)
        if list(archive_rows) != entries:
            raise SnapshotError("snapshot-record-source-mismatch", "source snapshot receipt rows do not match committed archive bytes")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def redact(text: str) -> str:
    # Subprocess output is one unstructured value; drop everything from the
    # first private root (in any known form) to its end.
    return private_paths.redact(text, extra_roots=(ROOT, OUTPUT))


def _public_reason(text: str) -> str:
    """Redact a failure reason and fall back to a fixed token if a private root survives the scan."""
    cleaned = redact(text)
    try:
        private_paths.scan_public(cleaned, (ROOT, OUTPUT))
    except private_paths.PrivatePathError:
        return "private-path-survived"
    return cleaned


def emit_error(prefix: str, error: BaseException | str) -> None:
    """Print a CLI error to stderr after redaction and the public-sink scan."""
    text = prefix + redact(str(error))
    try:
        private_paths.scan_public(text, (ROOT, OUTPUT))
    except private_paths.PrivatePathError:
        text = prefix + "private-path-survived"
    print(text, file=sys.stderr)


LANE_GRACE_SECONDS = 30
LANE_AFTER_KILL_SECONDS = 10
SURVIVOR_GRACE_SECONDS = 5


def _signal_group(proc: subprocess.Popen[bytes], signum: int) -> None:
    try:
        os.killpg(proc.pid, signum)  # pgid equals pid under start_new_session=True
    except (ProcessLookupError, PermissionError):
        pass


def _leader_exited(pid: int) -> bool:
    """True once the child `pid` has exited, without reaping it (WNOWAIT).

    An exited but unreaped leader is a zombie that still pins its PID and process group,
    so a group signal sent while this is the only state change observed cannot reach a
    recycled group. ChildProcessError means the child was already reaped.
    """
    try:
        return os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None
    except ChildProcessError:
        return True


def _drain(fd: int, chunks: list[bytes], seconds: float) -> bool:
    """Read what `fd` offers for up to `seconds`; True on EOF. Never reaps the child (T-04-54)."""
    end = time.monotonic() + seconds
    while True:
        remaining = end - time.monotonic()
        if remaining <= 0:
            return False
        ready, _, _ = select.select([fd], [], [], remaining)
        if not ready:
            return False
        try:
            data = os.read(fd, 65536)
        except OSError:
            return True
        if not data:
            return True
        chunks.append(data)


def _decode_lane_output(data: bytes) -> str:
    """Decode lane bytes once as UTF-8 with replacement, then apply the text-mode newline translation (G4WR-01, G4WR-03)."""
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")


def _as_bytes(value: object) -> bytes:
    """Bytes of captured lane output; a str from a test double is encoded UTF-8 and anything else is empty."""
    if isinstance(value, bytes):
        return value
    if isinstance(value, str):
        return value.encode("utf-8", errors="replace")
    return b""


def _terminate_lane_group(proc: subprocess.Popen[bytes], expired: subprocess.TimeoutExpired) -> str:
    """SIGTERM the lane's group, drain output for a bounded grace period, then SIGKILL; keep partial output.

    Invariant (T-04-54): no group signal is sent after the leader is reaped. The leader
    stays unreaped, alive or a zombie, until after the group SIGKILL, so its PID and group
    cannot have been recycled while a signal is sent. `communicate` and `wait` are therefore
    not used before the SIGKILL (they reap); the pipe is read with `select`/`os.read`
    instead so a lane that writes a large shutdown message after SIGTERM is not blocked on
    a full pipe for the whole grace period (G2IN-02). The lane pipe is binary: the bytes of
    the first `communicate`, the drained chunks and the genuinely new tail are joined in
    emission order and decoded once, so a pipe held open by a detached descendant cannot drop
    the earlier segment, no segment repeats, and a character split across segments is whole
    (G4WR-01, G4WR-03).
    """
    chunks: list[bytes] = []
    earlier = _as_bytes(expired.output)
    # `communicate` closes the parent's pipe end at EOF, so a lane that closed its stdout and kept running
    # reaches here with a closed stream; it must still be signalled (D58WR-02).
    stream = getattr(proc, "stdout", None)
    fd = stream.fileno() if stream is not None and not stream.closed else None
    _signal_group(proc, signal.SIGTERM)
    deadline = time.monotonic() + LANE_GRACE_SECONDS
    eof = fd is None
    while time.monotonic() < deadline and not _leader_exited(proc.pid):
        if eof:
            time.sleep(0.1)
        else:
            eof = _drain(fd, chunks, 0.1)
    # Descendants in the group may outlive the leader or ignore SIGTERM; end them now.
    _signal_group(proc, signal.SIGKILL)
    if not eof:
        _drain(fd, chunks, LANE_AFTER_KILL_SECONDS)
    tail = _collect_after_kill(proc)
    # Popen's buffer starts with the first-communicate bytes; only the suffix is new. If it somehow does not,
    # keep the whole tail rather than drop bytes.
    rest = tail[len(earlier):] if tail.startswith(earlier) else tail
    return f"TimeoutExpired: {expired}\n" + _decode_lane_output(earlier + b"".join(chunks) + rest)


def _retroarch_pids() -> set[int] | None:
    """Running RetroArch PIDs via `pgrep -x RetroArch`; None when enumeration fails."""
    try:
        result = subprocess.run(["/usr/bin/pgrep", "-x", "RetroArch"], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, check=False, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode == 1:
        return set()
    if result.returncode != 0:
        return None
    try:
        return {int(token) for token in result.stdout.split()}
    except ValueError:
        return None


def _collect_after_kill(proc: subprocess.Popen[bytes]) -> bytes:
    """Reap the lane leader and return Popen's buffered bytes; only valid after the group SIGKILL.

    When a descendant that left the group keeps the pipe open, the second `communicate` expires too; its
    `output` is then Popen's full buffer so far (G4WR-01). The leader is reaped with a bounded wait and the
    parent's pipe end is closed so that descendant does not keep our descriptor.
    """
    try:
        output, _ = proc.communicate(timeout=LANE_AFTER_KILL_SECONDS)
    except subprocess.TimeoutExpired as again:
        output = again.output
        try:
            proc.wait(timeout=LANE_AFTER_KILL_SECONDS)
        except subprocess.TimeoutExpired:
            pass
        stream = getattr(proc, "stdout", None)
        if stream is not None:
            try:
                stream.close()
            except OSError:
                pass
    return _as_bytes(output)


def _recorded_listed(recorded: int, grace: float) -> bool | None:
    """Poll `pgrep` until `recorded` is no longer listed or `grace` seconds pass.

    True means a successful listing still showed `recorded` at the deadline; False means a
    successful listing no longer showed it. None means no listing ever succeeded, so
    liveness is unknown and must never justify escalation (T-04-67).
    """
    deadline = time.monotonic() + grace
    confirmed = False
    while True:
        listed = _retroarch_pids()
        if listed is not None:
            if recorded not in listed:
                return False
            confirmed = True
        if time.monotonic() >= deadline:
            return True if confirmed else None
        time.sleep(0.25)


def _end_recorded_group(recorded: int) -> str:
    """SIGTERM, then SIGKILL, the group of the PID the smoke recorded; never any other PID.

    Returns terminated, killed, still-running or not-signalled. A group is signalled only
    while the recorded PID is its leader (getpgid(recorded) == recorded).
    """
    try:
        if os.getpgid(recorded) != recorded:
            return "not-signalled"
        os.killpg(recorded, signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        return "not-signalled"
    listed = _recorded_listed(recorded, SURVIVOR_GRACE_SECONDS)
    if listed is False:
        return "terminated"
    if listed is None:
        return "still-running"  # liveness never confirmed: report it, do not SIGKILL
    try:
        if os.getpgid(recorded) != recorded:
            return "terminated"
        os.killpg(recorded, signal.SIGKILL)
    except ProcessLookupError:
        return "terminated"
    except PermissionError:
        return "still-running"
    return "killed" if _recorded_listed(recorded, 2) is False else "still-running"


def run_frontend_smoke_lane(runner: "Runner", source_root: Path, retroarch: Path, core: Path,
                            fixture: Path) -> tuple[dict[str, object], str | None]:
    """Run the pinned-frontend smoke lane with before/after instance assertions.

    Returns the receipt's retroarch_smoke record and a failure reason (None on success).
    The lane never signals a RetroArch PID it did not start: only the process group of
    the PID the smoke itself recorded, and only while it is a surviving group leader.
    """
    def refused(reason: str, detail: str) -> tuple[dict[str, object], str]:
        runner.lanes["actual-retroarch-smoke"] = {"status": "fail", "reason": reason}
        return {"status": "unknown", "stage": "pre-launch", "reason": reason, "detail": detail}, reason

    before = _retroarch_pids()
    if before is None:
        return refused("retroarch-instance-unknown", "could not enumerate RetroArch instances")
    if before:
        return refused("retroarch-instance-already-running",
                       "a RetroArch instance exists; refusing to stack another")
    pid_file = runner.work / "retroarch-child.pid"
    pid_file.unlink(missing_ok=True)
    smoke = runner.command("actual-retroarch-smoke", [
        sys.executable, str(source_root / "tests/libretro/retroarch_smoke.py"),
        "--retroarch", str(retroarch), "--core", str(core), "--content", str(fixture),
        "--child-pid-file", str(pid_file),
    ], timeout=180, allow_failure=True)
    try:
        smoke_data = json.loads(smoke.stdout.strip().splitlines()[-1])
    except (json.JSONDecodeError, IndexError):
        smoke_data = {"status": "unknown", "reason": "smoke omitted a machine-readable result"}
    reason: str | None = None
    after = _retroarch_pids()
    survivors = (after or set()) - before
    if after is None:
        reason = "retroarch-instance-unknown"
        detail = "could not enumerate RetroArch instances after the lane"
    elif survivors:
        reason = "retroarch-instance-survived"
        recorded_state = "not-signalled"
        try:
            recorded = int(pid_file.read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            recorded = None
        if recorded is not None and recorded in survivors:
            recorded_state = _end_recorded_group(recorded)
        signalled = 1 if recorded_state != "not-signalled" else 0
        detail = (f"{len(survivors)} surviving instance(s); recorded group {recorded_state}; "
                  f"{len(survivors) - signalled} not signalled")
    if reason is not None:
        runner.lanes["actual-retroarch-smoke"] = {
            **runner.lanes.get("actual-retroarch-smoke", {}), "status": "fail", "reason": reason}
        return {**smoke_data, "status": "unknown", "stage": "post-lane",
                "reason": reason, "detail": detail}, reason
    if smoke.returncode == 0 and smoke_data.get("status") == "pass":
        return smoke_data, None
    return {**smoke_data, "status": "unknown"}, (
        "actual pinned RetroArch load/input/video/unload gate is unknown or failed")


class Runner:
    def __init__(self, work: Path, source_root: Path, snapshot: SourceSnapshot) -> None:
        self.work = work
        self.source_root = source_root
        self.snapshot = snapshot
        self.lanes: dict[str, dict[str, object]] = {}

    def command(self, name: str, argv: list[str], *, cwd: Path | None = None,
                timeout: int = 600, allow_failure: bool = False,
                source_build_overlay: Path | None = None) -> subprocess.CompletedProcess[str]:
        verify_snapshot(self.snapshot)
        build_link: Path | None = None
        if source_build_overlay is not None:
            build_link = self.source_root / "build"
            overlay = source_build_overlay.resolve()
            if not overlay.is_relative_to(self.work.resolve()):
                raise SnapshotError("generated-output-escape", "generated build output is outside the ignored qualification directory")
            if build_link.exists() or build_link.is_symlink():
                raise SnapshotError("generated-output-path-conflict", "source archive already contains a build output path")
            overlay.mkdir(parents=True, exist_ok=True)
            build_link.symlink_to(overlay, target_is_directory=True)
        started = time.monotonic()
        try:
            # Each lane runs in its own session so a timeout can end the whole process
            # group, not only the direct child (WR-03).
            # The pipe is binary: output is decoded exactly once, with replacement, so non-UTF-8 bytes
            # are recorded rather than raised (G4WR-03).
            proc = subprocess.Popen(argv, cwd=cwd or self.source_root, env=clean_environment(),
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    start_new_session=True)
            try:
                raw_output, _ = proc.communicate(timeout=timeout)
                output = _decode_lane_output(raw_output)
                code = proc.returncode
            except subprocess.TimeoutExpired as error:
                output = _terminate_lane_group(proc, error)
                code = -1
        except (OSError, ValueError) as error:
            output = f"{type(error).__name__}: {error}"
            code = -1
        finally:
            if build_link is not None and build_link.is_symlink():
                build_link.unlink()
        verify_snapshot(self.snapshot)
        elapsed = round(time.monotonic() - started, 3)
        safe_output = redact(output)
        (self.work / f"{name}.log").write_text(safe_output, encoding="utf-8")
        status = "pass" if code == 0 else "fail"
        self.lanes[name] = {
            "status": status, "command": [redact(part) for part in [Path(argv[0]).name, *argv[1:]]],
            "exit_code": code, "seconds": elapsed,
            "log_sha256": sha256(self.work / f"{name}.log"),
        }
        if code != 0 and not allow_failure:
            raise RuntimeError(f"{name} failed; see ignored build/playable-qualification logs")
        return subprocess.CompletedProcess([redact(part) for part in argv], code, safe_output)


def cache_identity(cache: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in cache.read_text(encoding="utf-8").splitlines():
        if line.startswith("//") or not line or ":" not in line or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.split(":", 1)[0]] = value
    identity = {key: values.get(key, "unknown") for key in (
        "CMAKE_C_COMPILER_ID", "CMAKE_C_COMPILER_VERSION", "CMAKE_CXX_COMPILER_ID",
        "CMAKE_CXX_COMPILER_VERSION", "CMAKE_GENERATOR", "CMAKE_BUILD_TYPE",
        "CMAKE_OSX_SYSROOT", "CMAKE_OSX_DEPLOYMENT_TARGET",
        "CMAKE_C_COMPILER", "CMAKE_CXX_COMPILER",
    )}
    for language in ("C", "CXX"):
        files = sorted(cache.parent.glob(f"CMakeFiles/*/CMake{language}Compiler.cmake"))
        if files:
            text = files[0].read_text(encoding="utf-8")
            for key in ("ID", "VERSION"):
                match = re.search(rf'set\(CMAKE_{language}_COMPILER_{key} "([^"]*)"\)', text)
                if match:
                    identity[f"CMAKE_{language}_COMPILER_{key}"] = match.group(1)
        compiler = values.get(f"CMAKE_{language}_COMPILER", "")
        compiler_path = Path(compiler) if compiler else Path()
        identity[f"CMAKE_{language}_COMPILER_PATH_BASENAME"] = compiler_path.name if compiler else "unknown"
        identity[f"CMAKE_{language}_COMPILER_SHA256"] = (
            sha256(compiler_path.resolve()) if compiler_path.is_file() else "unknown"
        )
        identity.pop(f"CMAKE_{language}_COMPILER", None)
    if identity.get("CMAKE_OSX_SYSROOT", "").startswith("/"):
        identity["CMAKE_OSX_SYSROOT"] = Path(identity["CMAKE_OSX_SYSROOT"]).name
    return identity


def run_consumer(runner: Runner, source_root: Path, prefix: Path, fixture: Path, core: Path,
                 variant: str) -> None:
    consumer_source = source_root / "tests" / "consumers"
    consumer_build = runner.work / f"consumer-{variant}"
    diagnostic_fixture = fixture.with_name("diagnostic-original-a.bin")
    runner.command(f"consumer-{variant}-configure", [
        "cmake", "-S", str(consumer_source), "-B", str(consumer_build),
        f"-DGlueyneo_DIR={prefix / 'lib/cmake/Glueyneo'}",
        f"-DGLUEYNEO_CONSUMER_C_SOURCE={source_root / 'examples/diagnostic.c'}",
        "-DCMAKE_BUILD_TYPE=Release",
    ])
    runner.command(f"consumer-{variant}-build", ["cmake", "--build", str(consumer_build), "--parallel", "2"])
    consumer = consumer_build / "glueyneo-installed-c"
    runner.command(f"consumer-{variant}-check", [
        sys.executable, str(source_root / "tests/consumers/test_playable_install.py"),
        "--prefix", str(prefix), "--consumer", str(consumer), "--fixture", str(diagnostic_fixture),
        "--core", str(core),
        "--sound-consumer", str(consumer_build / "glueyneo-installed-sound"),
        "--sound-reference-consumer", str(fixture.parent / "sound_consumer_reference"),
        "--sound-fixture", str(fixture.parent / "public-sound-mvs.bin"),
    ])


def frontend_identity(bundle: Path) -> dict[str, str]:
    plist_path = bundle / "Contents/Info.plist"
    if not plist_path.is_file():
        return {"status": "unknown", "reason": "RetroArch bundle or Info.plist missing"}
    try:
        with plist_path.open("rb") as stream:
            info = plistlib.load(stream)
        executable = bundle / "Contents/MacOS" / str(info.get("CFBundleExecutable", ""))
        return {
            "status": "identified" if executable.is_file() else "unknown",
            "version": str(info.get("CFBundleShortVersionString", "unknown")),
            "bundle_id": str(info.get("CFBundleIdentifier", "unknown")),
            "executable_sha256": sha256(executable) if executable.is_file() else "unknown",
        }
    except (OSError, plistlib.InvalidFileException):
        return {"status": "unknown", "reason": "RetroArch identity could not be read"}


def _markdown_table_rows(document: str, header: str) -> list[list[str]]:
    lines = document.splitlines()
    try:
        start = next(index for index, line in enumerate(lines) if line.startswith(header))
    except StopIteration as error:
        raise RuntimeError(f"validation map is missing table {header!r}") from error
    rows: list[list[str]] = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def _player_contract_errors(sources: dict[str, str]) -> list[str]:
    """Compare the player guide's structured claims with current Libretro source."""
    errors: list[str] = []
    readme, guide, media = sources["readme"], sources["guide"], sources["media"]
    core, info, cmake = sources["core"], sources["info"], sources["cmake"]
    readme_flat = " ".join(readme.split())
    guide_flat, media_flat = " ".join(guide.split()), " ".join(media.split())

    def rows(document: str, header: str, description: str) -> list[list[str]]:
        try:
            return _markdown_table_rows(document, header)
        except RuntimeError:
            errors.append(f"first-play documentation is missing its {description} table")
            return []

    info_values = {
        key: value for key, value in re.findall(
            r'^([A-Za-z0-9_]+)\s*=\s*"([^"]*)"\s*$', info, re.MULTILINE)
    }
    runtime_match = re.search(
        r'info->valid_extensions\s*=\s*"([^"]+)"\s*;', core)
    cmake_match = re.search(
        r'set\(GLUEYNEO_BUILD_SUPPORTED_EXTENSIONS\s+"([^"]+)"\)', cmake)
    runtime_extensions: list[str] = []
    if runtime_match is None or cmake_match is None:
        errors.append("runtime or CMake supported-extension declaration is missing")
    else:
        runtime_extensions = runtime_match.group(1).split("|")
        if (len(runtime_extensions) != len(set(runtime_extensions)) or
                runtime_extensions != cmake_match.group(1).split("|") or
                info_values.get("supported_extensions") !=
                "@GLUEYNEO_BUILD_SUPPORTED_EXTENSIONS@"):
            errors.append("runtime, generated info template, and CMake extensions disagree")
    extension_rows = rows(guide, "| Suffix | Route |", "supported-format")
    documented_extensions = {
        row[0].strip().strip("`").lstrip(".")
        for row in extension_rows if len(row) == 2
    }
    if runtime_extensions and documented_extensions != set(runtime_extensions):
        errors.append("first-play format table does not match the runtime extensions")

    for key, expected in (("firmware0_path", "neogeo.zip"), ("firmware0_opt", "true")):
        documented = (f"`{expected}`" in guide if key == "firmware0_path" else
                      "firmware0_opt = true" in guide)
        if info_values.get(key) != expected or not documented:
            errors.append(f"first-play firmware guidance disagrees with {key}")
    if info_values.get("firmware0_desc") != (
            "Required for raw MVS ZIP loading (Europe BIOS, SM1 audio BIOS, and zoom data); "
            "GNFX and self-contained GNMV need no external copy."):
        errors.append("Libretro info firmware description no longer states the bounded requirement")
    firmware_rows = rows(
        guide, "| Required role | Member in `neogeo.zip` |", "firmware-role")
    members = {
        row[0].strip(" `").lower(): row[1].strip(" `")
        for row in firmware_rows if len(row) == 2
    }
    if members != {
        "europe mvs main bios": "sp-s2.sp1",
        "sm1 audio bios": "sm1.sm1",
        "zoom lookup data": "000-lo.lo",
    }:
        errors.append("first-play firmware roles do not list the required archive members")

    descriptor_rows = re.findall(
        r'\{\s*0u,\s*RETRO_DEVICE_JOYPAD,\s*0u,\s*'
        r'RETRO_DEVICE_ID_JOYPAD_([A-Z]+),\s*"([^"]+)"\s*\}', core)
    pad_labels = {
        "UP": "Up", "DOWN": "Down", "LEFT": "Left", "RIGHT": "Right",
        "A": "A", "B": "B", "X": "X", "Y": "Y",
        "SELECT": "Select", "START": "Start",
    }
    runtime_controls = {
        pad_labels.get(button, button): re.sub(r"[^a-z0-9]", "", label.lower())
        for button, label in descriptor_rows
    }
    control_rows = rows(guide, "| RetroPad input | Emulated line |", "control-mapping")
    documented_controls = {
        row[0].strip(" `"): re.sub(r"[^a-z0-9]", "", row[1].lower())
        for row in control_rows if len(row) == 2
    }
    if (len(descriptor_rows) != 10 or len(runtime_controls) != len(descriptor_rows) or
            documented_controls != runtime_controls):
        errors.append("first-play controls do not match the adapter's P1 input descriptors")

    install_contract = (
        'LIBRARY DESTINATION "${CMAKE_INSTALL_LIBDIR}/libretro"',
        'RUNTIME DESTINATION "${CMAKE_INSTALL_LIBDIR}/libretro"',
        'DESTINATION "${CMAKE_INSTALL_DATADIR}/libretro/info"',
        'DESTINATION "${CMAKE_INSTALL_DATADIR}/doc/Glueyneo"',
    )
    if any(item not in cmake or item.split('"')[1] not in guide
           for item in install_contract):
        errors.append("first-play install paths disagree with the CMake install layout")
    if "OUTPUT_NAME glueyneo_libretro" not in cmake or 'PREFIX ""' not in cmake:
        errors.append("CMake Libretro core filename base has changed")
    filename_rows = rows(guide, "| Platform | Core file |", "platform-core-filename")
    filenames = {row[1].strip(" `") for row in filename_rows if len(row) == 2}
    if filenames != {
        "glueyneo_libretro.dylib", "glueyneo_libretro.so", "glueyneo_libretro.dll"
    }:
        errors.append("first-play platform filenames are incomplete or unexpected")

    load = core[core.find("static bool load_zip_content"):core.find("bool retro_load_game")]
    if (not load or load.find("system_candidate") < 0 or
            load.find("parent_candidate") < load.find("system_candidate") or
            "if (bios_status == HOST_FILE_ABSENT) continue;" not in load):
        errors.append("ZIP firmware search order or absent-only fallback changed")
    if ("system directory first" not in guide_flat or
            "only when there is no `neogeo.zip` there" not in guide_flat or
            "does not silently fall back" not in guide_flat):
        errors.append("first-play BIOS lookup guidance does not explain the source fallback")

    if ("[first-play guide](docs/first-play.md)" not in readme or
            "private media acceptance" not in readme_flat.lower() or
            "official v0.4.0 player archive delivers the matching Libretro core and .info pair"
            not in readme_flat):
        errors.append("README does not lead to the guide or state the release boundary")
    if ("private media acceptance" not in guide_flat.lower() or
            "remain pending" not in guide_flat.lower() or
            "no machine remains" not in guide_flat):
        errors.append("first-play guide overstates acceptance or failed-load recovery")
    if ("block_sram_overwrite = false" not in guide or
            "block_sram_overwrite = true" not in guide or
            "hybrid" not in guide.lower() or "renaming a ZIP" not in guide):
        errors.append("first-play guide omits SRAM/state or archive-path behavior")
    if ("system directory first" not in media_flat or "host archive target" not in media_flat or
            "native runtime library does not link" not in media_flat):
        errors.append("MVS media guide omits ZIP placement or host-only boundaries")

    if not errors:
        # Require the positive control above to reject meaningful source/doc mismatches.
        controls = (
            ("extension", {**sources, "core": core.replace(
                'info->valid_extensions = "bin|gnmv|zip";',
                'info->valid_extensions = "bin|gnmv";', 1)}),
            ("firmware", {**sources, "info": info.replace(
                'firmware0_path = "neogeo.zip"',
                'firmware0_path = "bios.zip"', 1)}),
            ("controls", {**sources, "guide": guide.replace(
                "| B | P1 Button A |", "| B | P1 Button B |", 1)}),
            ("install path", {**sources, "cmake": cmake.replace(
                '${CMAKE_INSTALL_LIBDIR}/libretro',
                '${CMAKE_INSTALL_LIBDIR}/cores', 1)}),
        )
        for name, mismatched in controls:
            if not _player_contract_errors(mismatched):
                errors.append(f"first-play source check missed its deliberate {name} mismatch")
    return errors


def check_player_docs(source_root: Path) -> None:
    """Validate player-facing claims against current source and package layout."""
    paths = {
        "readme": PLAYER_README, "guide": PLAYER_GUIDE, "media": MEDIA_GUIDE,
        "core": Path("src/libretro/libretro_core.c"),
        "info": Path("src/libretro/glueyneo_libretro.info"),
        "cmake": Path("CMakeLists.txt"),
    }
    missing = [path.as_posix() for path in paths.values()
               if not (source_root / path).is_file()]
    if missing:
        raise RuntimeError(f"player documentation check is missing source files: {', '.join(missing)}")
    sources = {
        name: (source_root / path).read_text(encoding="utf-8")
        for name, path in paths.items()
    }
    try:
        for name in ("readme", "guide", "media"):
            private_paths.scan_public(sources[name], (ROOT, OUTPUT))
    except private_paths.PrivatePathError as error:
        raise RuntimeError("player documentation contains a private absolute path") from error
    errors = _player_contract_errors(sources)
    if errors:
        raise RuntimeError(errors[0])

    for name, document_path in (("readme", PLAYER_README), ("guide", PLAYER_GUIDE)):
        document = sources[name]
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", document):
            target = target.split()[0].strip("<>")
            if target.startswith(("https://", "http://", "mailto:")) or target.startswith("#"):
                continue
            local_target = target.split("#", 1)[0]
            if not local_target:
                continue
            resolved = (source_root / document_path.parent / local_target).resolve()
            if not resolved.is_relative_to(source_root.resolve()) or not resolved.exists():
                raise RuntimeError(f"player documentation has a broken local link in {document_path}")


# The accepted workstream is archived; its committed review ancestry retains
# the original paths. Keep evidence lookup separate from historical Git lookup.
PHASE_DIRECTORY = Path(".planning/milestones/ws-first-playable-game-2026-10-24/phases/04-public-playable-tracer")
PHASE_HISTORY_DIRECTORY = Path(".planning/workstreams/first-playable-game/phases/04-public-playable-tracer")
FRONTEND_EVIDENCE = PHASE_DIRECTORY / "04-FRONTEND-RECEIPT.json"
GUIDE = Path("docs/first-playable-build.md")
PLAYER_README = Path("README.md")
PLAYER_GUIDE = Path("docs/first-play.md")
MEDIA_GUIDE = Path("docs/mvs-media.md")
VALIDATION = PHASE_DIRECTORY / "04-VALIDATION.md"
SECURITY = PHASE_DIRECTORY / "04-SECURITY.md"
REVIEW = PHASE_DIRECTORY / "04-REVIEW.md"
DISPOSITION = PHASE_DIRECTORY / "04-REVIEW-DISPOSITION.md"
REVIEW_ROUNDS = "04-REVIEW-GAPS*.md"
REQUIRED_FRONTEND_OBSERVATIONS = (
    "RetroArch launched the requested core and content path",
    "frontend screenshot contained the guest marker and black backdrop",
    "repeated no-input screenshots retained the same marker position",
    "configured Left Arrow wrong-input control did not move the marker",
    "configured Right Arrow input moved the marker right",
    "RetroArch exited through its application quit path",
)
REQUIRED_FRONTEND_LANES = frozenset({
    "actual-retroarch-smoke", "consumer-shared-build", "consumer-shared-check", "consumer-shared-configure",
    "consumer-static-build", "consumer-static-check", "consumer-static-configure", "full-sdk-ctest",
    "shared-build", "shared-configure", "shared-install", "static-build", "static-configure", "static-install",
    "ym2610-installed-linkages", "ym2610-source", "z80-source",
})
STATUS_BEGIN = "<!-- frontend-status:begin (generated by --record-frontend-evidence) -->"
STATUS_END = "<!-- frontend-status:end -->"
PINNED_REVISIONS = frozenset({YMFM_REVISION, Z80_REVISION})
_GUIDE_CLAIM_PATTERNS = (
    re.compile(r"\b[A-Z]{2,6}-\d{2}\b"),
    re.compile(r"(?<![0-9A-Za-z])(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?![0-9A-Za-z])"),
    re.compile(r"\b(?:Complete|Completed|Qualified)\b"),
)
EXPECTED_INPUT_MAPPING = "RetroPad RIGHT <- Right Arrow; LEFT control <- Left Arrow"
PENDING_FRONTEND_ROW = ("HOST-02 Pending; frontend QUAL-03 Pending; actual-app identities and observations "
                        "unavailable; frontend claim unknown")


def validate_frontend_evidence(summary: dict[str, Any]) -> str:
    """Return the receipt revision when the tracked summary proves HOST-02."""
    revision = summary.get("source_revision")
    if summary.get("schema") != 1 or not isinstance(revision, str) or re.fullmatch(r"[0-9a-f]{40}", revision) is None:
        raise RuntimeError("frontend evidence must name schema 1 and a full committed source revision")
    if not isinstance(summary.get("inventory_sha256"), str) or re.fullmatch(r"[0-9a-f]{64}", summary["inventory_sha256"]) is None:
        raise RuntimeError("frontend evidence must record the source snapshot inventory digest")
    if summary.get("status") != "pass" or summary.get("retroarch_status") != "pass":
        raise RuntimeError("frontend evidence must come from a passing committed-snapshot receipt")
    retroarch = summary.get("retroarch")
    if not isinstance(retroarch, dict) or retroarch.get("version") != "1.22.2" or retroarch.get("executable_sha256") != RETROARCH_SHA256:
        raise RuntimeError("frontend evidence must identify the pinned RetroArch build")
    if summary.get("fixture_sha256") != FIXTURE_SHA256:
        raise RuntimeError("frontend evidence must identify the generated public fixture")
    operating_system = summary.get("os")
    if not isinstance(operating_system, str) or not operating_system.strip() or "\n" in operating_system \
            or "\r" in operating_system:
        raise RuntimeError("frontend evidence must record a non-empty single-line operating system")
    core_digest = summary.get("core_sha256")
    if not isinstance(core_digest, str) or re.fullmatch(r"[0-9a-f]{64}", core_digest) is None:
        raise RuntimeError("frontend evidence must record a lowercase SHA-256 core digest")
    if summary.get("input_mapping") != EXPECTED_INPUT_MAPPING:
        raise RuntimeError("frontend evidence must record the documented input mapping")
    lanes = summary.get("lanes")
    if not isinstance(lanes, dict) or set(lanes) != REQUIRED_FRONTEND_LANES or any(
            status != "pass" for status in lanes.values()):
        raise RuntimeError("frontend evidence must record every qualification lane as pass")
    observations = summary.get("observations")
    if not isinstance(observations, list) or any(item not in observations for item in REQUIRED_FRONTEND_OBSERVATIONS):
        raise RuntimeError("frontend evidence omits a required load, video, input or exit observation")
    before, after = summary.get("marker_before"), summary.get("marker_after_right")
    if (not isinstance(before, list) or not isinstance(after, list) or len(before) < 2 or len(after) < 2
            or not all(isinstance(value, int) and not isinstance(value, bool) for value in before[:2] + after[:2])
            or after[0] <= before[0] or after[1] != before[1]):
        raise RuntimeError("frontend evidence must show the marker moving right on the same row")
    if summary.get("frontend_unloaded") is not True:
        raise RuntimeError("frontend evidence must record content unload")
    try:
        private_paths.scan_public_value(summary, (ROOT,))
    except private_paths.PrivatePathError as error:
        raise RuntimeError("frontend evidence contains a private absolute path") from error
    return revision


def frontend_evidence_summary(receipt: dict[str, Any]) -> dict[str, Any]:
    identity = receipt.get("identity") or {}
    smoke = receipt.get("retroarch_smoke") or {}
    smoke_identity = smoke.get("identity") or {}
    retroarch = identity.get("retroarch") or {}
    summary = {
        "schema": 1,
        "source_revision": identity.get("source_revision"),
        "inventory_sha256": (identity.get("source_snapshot") or {}).get("inventory_sha256"),
        "status": receipt.get("status"),
        "retroarch_status": smoke.get("status"),
        "retroarch": {key: retroarch.get(key) for key in ("bundle_id", "version", "executable_sha256")},
        "os": smoke_identity.get("os"),
        "core_sha256": smoke_identity.get("core_sha256"),
        "fixture_sha256": smoke_identity.get("fixture_sha256"),
        "input_mapping": smoke_identity.get("input_mapping"),
        "observations": smoke.get("observations"),
        "marker_before": smoke.get("marker_before"),
        "marker_after_right": smoke.get("marker_after_right"),
        "frontend_unloaded": smoke.get("frontend_unloaded"),
        "lanes": {name: (lane or {}).get("status") for name, lane in sorted((receipt.get("lanes") or {}).items())},
    }
    validate_frontend_evidence(summary)
    return summary


def load_frontend_evidence(source_root: Path, *, repository: Path | None = None,
                           head: str = "HEAD", allowlist: HistoryAllowlist | None = None,
                           unverifiable: list[str] | None = None) -> dict[str, Any] | None:
    """Load tracked evidence and bind it to committed bytes, or fail closed.

    The binding repository is the explicit ``repository`` (the originating checkout when the docs are
    checked inside a ``.git``-less snapshot) or the checked tree's own ``.git``.

    Tolerance is per row (G5WR-01, T-04-104). A receipt revision is history-absent when it does not
    resolve, or resolves but is neither an ancestor nor a descendant of ``head`` (unrelated history), so
    a local squash behaves like a fresh clone. Only a history-absent receipt listed in
    ``docs/history-allowlist.json`` with a pin equal to the canonical digest of the receipt object is
    tolerated (appended to ``unverifiable``, without the snapshot binding). An ancestor or descendant
    revision and any unlisted or edited receipt keep today's checks. The allowlist covers only listed
    pre-ship rows of the first-playable-game milestone branch. ``allowlist=None`` reads the file under
    ``source_root``.
    """
    path = source_root / FRONTEND_EVIDENCE
    if not path.is_file():
        return None
    try:
        summary = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise RuntimeError(f"frontend evidence is unreadable: {error}") from error
    if not isinstance(summary, dict):
        raise RuntimeError("frontend evidence must be a JSON object")
    revision = validate_frontend_evidence(summary)
    if repository is None and (source_root / ".git").exists():
        repository = source_root
    if repository is None:
        raise RuntimeError("frontend evidence cannot be bound to committed bytes without a Git repository")
    try:
        ancestor = subprocess.run(
            ["git", "-C", str(repository), "merge-base", "--is-ancestor", revision, head],
            env=clean_environment(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
            timeout=MAX_GIT_COMMAND_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("frontend evidence revision cannot be checked") from error
    if ancestor.returncode != 0:
        if allowlist is None:
            allowlist = load_history_allowlist(source_root, repository=repository, head=head)
        allowlist = anchored_history_allowlist(allowlist, repository, head)
        if (_revision_relation(repository, revision, head) == "absent"
                and allowlist.covers("frontend_receipt", "source_revision", revision, _canonical_digest(summary))):
            _note_once(unverifiable, f"frontend evidence revision {revision[:12]}: {PRE_SHIP_ROW}")
            return summary
        if ancestor.returncode == 1:
            raise RuntimeError("frontend evidence revision is not a committed ancestor of the checked head")
        raise RuntimeError("frontend evidence revision cannot be checked")
    # Bind the summary to the committed bytes it was observed on.
    with tempfile.TemporaryDirectory(prefix="glueyneo-evidence-") as temporary:
        try:
            snapshot = create_snapshot(repository, revision, Path(temporary) / "source")
        except SnapshotError as error:
            raise RuntimeError(f"frontend evidence revision cannot be archived: {error}") from error
        if inventory_digest(snapshot.inventory) != summary["inventory_sha256"]:
            raise RuntimeError("frontend evidence inventory digest does not match its committed revision")
    return summary


def guide_claims_outside_block(guide: str) -> list[str]:
    """Claim-like tokens in the guide outside the single generated status block (CR-04)."""
    begin = guide.find(STATUS_BEGIN)
    end = guide.find(STATUS_END, begin + len(STATUS_BEGIN)) if begin >= 0 else -1
    rest = guide if end < 0 else guide[:begin] + "\n" + guide[end + len(STATUS_END):]
    found = [match.group(0) for pattern in _GUIDE_CLAIM_PATTERNS for match in pattern.finditer(rest)]
    return [token for token in found if token not in PINNED_REVISIONS]


def frontend_status_block(summary: dict[str, Any] | None) -> str:
    """The guide's frontend status, generated from the tracked evidence only."""
    if summary is None:
        body = ("HOST-02 and frontend QUAL-03: Pending. No passing committed-snapshot receipt summary is "
                "tracked, so actual pinned RetroArch behavior is unknown.")
    else:
        body = (f"HOST-02 and frontend QUAL-03: Complete at `{summary['source_revision'][:12]}` for the generated "
                f"public fixture in pinned RetroArch {summary['retroarch']['version']} "
                f"(`{summary['retroarch']['executable_sha256'][:12]}`) on {summary['os']}. "
                "Other frontends, versions, operating systems and content are unsupported/unknown.")
    return f"{STATUS_BEGIN}\n{body}\n{STATUS_END}"


def frontend_row_status(summary: dict[str, Any] | None) -> str:
    if summary is None:
        return PENDING_FRONTEND_ROW
    return ("HOST-02 Complete; frontend QUAL-03 Complete; committed-snapshot receipt "
            f"{summary['source_revision'][:12]} pass")


def write_frontend_records(source_root: Path, summary: dict[str, Any]) -> None:
    """Validate and scan all three new contents, then replace the files all-or-nothing in process (WR-01, T-04-53).

    Order: evidence JSON, validation row, guide status block. If any replace fails, every file already
    replaced is restored byte-for-byte from the originals read beforehand (a file that did not exist
    before, as on first-time generation, is removed again), and the error propagates. Every restore is
    attempted even if an earlier one fails; files whose content could not be restored are then reported as
    one `evidence rollback incomplete: <base names>` error, never naming a directory (G2WR-05). Every
    `.restore` and `.tmp` cleanup is attempted too: an OSError removing one never aborts the loop or
    replaces the original error. A `.restore` or `.tmp` file that survives is debris, reported apart from
    unrestored files as `; could not remove: <base names>`, or as `evidence rollback complete; could not
    remove: <base names>` when every file was restored; the original failure is always the `__cause__`
    (G3WR-04, G4IN-02).
    Limit (GWR-06): a hard crash (power loss, SIGKILL) between replaces cannot be rolled back and can
    leave a mix of old and new files. The guide block is written last, so `--check-docs` detects such a
    mix as an evidence/block mismatch instead of accepting it.
    """
    validate_frontend_evidence(summary)
    evidence_path = source_root / FRONTEND_EVIDENCE
    guide_path = source_root / GUIDE
    validation_path = source_root / VALIDATION
    evidence_text = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    guide = guide_path.read_text(encoding="utf-8")
    block = re.compile(re.escape(STATUS_BEGIN) + r".*?" + re.escape(STATUS_END), re.DOTALL)
    if block.search(guide) is None:
        raise RuntimeError("integrator documentation has no generated frontend status block")
    generated_block = frontend_status_block(summary)
    new_guide = block.sub(lambda _: generated_block, guide, count=1)
    text = validation_path.read_text(encoding="utf-8")
    row_status = frontend_row_status(summary)
    updated = re.sub(r"(?m)^(\| 04-15 T2 \|(?:[^|]*\|){8})[^|]*\|$",
                     lambda match: f"{match.group(1)} {row_status} |", text, count=1)
    if updated == text and row_status not in text:
        raise RuntimeError("validation map has no 04-15 T2 frontend row")
    try:
        private_paths.scan_public_value(summary, (ROOT, OUTPUT))
        for candidate in (generated_block, row_status, new_guide):
            private_paths.scan_public(candidate, (ROOT, OUTPUT))
    except private_paths.PrivatePathError as error:
        raise RuntimeError("frontend evidence records contain a private absolute path") from error
    claims = guide_claims_outside_block(new_guide)
    if claims:
        raise RuntimeError(f"integrator documentation makes a status claim outside the generated block: {claims[0]}")
    writes = ((evidence_path, evidence_text), (validation_path, updated), (guide_path, new_guide))
    originals = [path.read_bytes() if path.exists() else None for path, _ in writes]
    temporaries = [path.with_name(path.name + ".tmp") for path, _ in writes]
    replaced: list[int] = []
    failure: BaseException | None = None
    unrestored: list[str] = []
    debris: list[str] = []
    try:
        try:
            for temporary, (_, content) in zip(temporaries, writes):
                temporary.write_text(content, encoding="utf-8")
            for index, (temporary, (path, _)) in enumerate(zip(temporaries, writes)):
                os.replace(temporary, path)
                replaced.append(index)
        except BaseException as error:
            failure = error
            for index in reversed(replaced):
                path = writes[index][0]
                restore = path.with_name(path.name + ".restore")
                try:
                    if originals[index] is None:
                        path.unlink(missing_ok=True)
                    else:
                        restore.write_bytes(originals[index])
                        os.replace(restore, path)
                except OSError:
                    unrestored.append(path.name)
                try:
                    restore.unlink(missing_ok=True)
                except OSError:
                    debris.append(restore.name)
    finally:
        for temporary in temporaries:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                debris.append(temporary.name)  # never mask the result or skip the remaining temporaries (G3WR-04)
    if failure is None:
        return  # a fully successful write is unchanged; leftover cleanup failures cannot undo it
    leftovers = "; could not remove: " + ", ".join(debris) if debris else ""
    if not isinstance(failure, Exception):
        # An interrupt or exit stays what it is; the leftovers are reported beside it (D58IN-01).
        if unrestored or debris:
            incomplete = "evidence rollback incomplete: " + ", ".join(unrestored) if unrestored else "evidence rollback complete"
            try:
                print(incomplete + leftovers, file=sys.stderr)
            except OSError:
                pass  # a broken stderr never replaces the interrupt (D58IN-03)
        raise failure
    if unrestored:
        raise RuntimeError("evidence rollback incomplete: " + ", ".join(unrestored) + leftovers) from failure
    if debris:
        raise RuntimeError("evidence rollback complete" + leftovers) from failure
    raise failure


def _frontmatter(text: str) -> list[str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return []
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return lines[1:index]
    return []


FRONTMATTER_KEY = re.compile(r"""\s*(?:"([A-Za-z_][A-Za-z0-9_-]*)"|'([A-Za-z_][A-Za-z0-9_-]*)'|([A-Za-z_][A-Za-z0-9_-]*))\s*:""")


def _frontmatter_keys(review_text: str) -> list[str]:
    """Top-level frontmatter keys with quotes and padding before the colon normalized away (G2WR-02)."""
    keys: list[str] = []
    for line in _frontmatter(review_text):
        match = FRONTMATTER_KEY.match(line)
        if match is not None and not line[:1].isspace():
            keys.append(next(group for group in match.groups() if group))
    return keys


def _reviewed_revision(review_text: str) -> str:
    """The single 40-hex revision the review covered through (WR-11, G2WR-02)."""
    values = [FRONTMATTER_KEY.sub("", line, count=1).strip() for line in _frontmatter(review_text)
              if not line[:1].isspace() and (match := FRONTMATTER_KEY.match(line)) is not None
              and next(group for group in match.groups() if group) == "reviewed_revision"]
    if len(values) != 1:
        raise RuntimeError("review frontmatter needs exactly one 40-hex reviewed_revision (WR-11)")
    value = values[0]
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    if re.fullmatch(r"[0-9a-f]{40}", value) is None:
        raise RuntimeError("review frontmatter needs exactly one 40-hex reviewed_revision (WR-11)")
    return value


def _reviewed_paths(review_text: str) -> set[str]:
    keys = _frontmatter_keys(review_text)
    duplicates = sorted({key for key in keys if keys.count(key) > 1})
    if duplicates:
        raise RuntimeError(f"review frontmatter has duplicate key {duplicates[0]} (WR-11)")
    paths: set[str] = set()
    inside = False
    for line in _frontmatter(review_text):
        if line.startswith("files_reviewed_list:"):
            inside = True
        elif inside and line.startswith("  - "):
            paths.add(line[4:].strip())
        elif inside:
            break
    return paths


def review_round_paths(source_root: Path) -> set[str]:
    """Files reviewed by the phase review or any later diff-scoped round, which a finding scope may cite."""
    reviewed = _reviewed_paths((source_root / REVIEW).read_text(encoding="utf-8"))
    for round_report in sorted((source_root / PHASE_DIRECTORY).glob(REVIEW_ROUNDS)):
        reviewed |= _reviewed_paths(round_report.read_text(encoding="utf-8"))
    return reviewed


def _disposition_triples(disposition_text: str) -> dict[str, tuple[str, str]]:
    """Finding id -> (severity, disposition), cross-checked between the frontmatter and the table."""
    from_frontmatter: dict[str, tuple[str, str]] = {}
    current: dict[str, str] = {}
    for line in _frontmatter(disposition_text):
        match = re.fullmatch(r"\s*(?:-\s+)?(id|severity|disposition):\s*(\S+)\s*", line)
        if match is None:
            continue
        if match.group(1) == "id":
            current = {"id": match.group(2)}
        elif current:
            current[match.group(1)] = match.group(2)
            if "severity" in current and "disposition" in current:
                from_frontmatter[current["id"]] = (current["severity"], current["disposition"])
    from_table: dict[str, tuple[str, str]] = {}
    for row in _markdown_table_rows(disposition_text, "| Finding | Severity | Disposition | Source |"):
        if len(row) != 4:
            raise RuntimeError("review disposition record has a malformed row")
        from_table[row[0]] = (row[1], row[2])
    if from_frontmatter != from_table:
        raise RuntimeError("review disposition record table differs from its frontmatter")
    return from_table


REVIEW_FINDING_HEADING = re.compile(r"(?m)^#{2,4} ((?:G\d*)?(?:CR|WR|IN)-\d{2}):")


def _review_round_findings(source_root: Path) -> set[str]:
    """Every finding ID raised by 04-REVIEW.md and each 04-REVIEW-GAPS[-R<n>].md round present under the root."""
    directory = source_root / PHASE_DIRECTORY
    rounds = [directory / "04-REVIEW.md", *sorted(directory.glob("04-REVIEW-GAPS*.md"))]
    findings: set[str] = set()
    for path in rounds:
        if path.is_file():
            findings.update(REVIEW_FINDING_HEADING.findall(path.read_text(encoding="utf-8")))
    return findings


# Whole IDs: before G9 the two-digit form read T-04-103 as T-04-10 and the register skipped three-digit rows.
THREAT_REFERENCE = re.compile(r"T-04-(?:\d{2,}(?!\d)|SC \(04-\d{2}\))")


def _register_threats(security_text: str) -> set[str]:
    threats: set[str] = set()
    registered = False
    for line in security_text.splitlines():
        if not line.startswith("|"):
            registered = False
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and cells[0] == "Threat ID":
            registered = "Severity" in cells and "Status" in cells
        elif registered and cells and THREAT_REFERENCE.fullmatch(cells[0]):
            threats.add(cells[0])
    return threats


PATH_REFERENCE = re.compile(r"`([A-Za-z0-9_.][A-Za-z0-9_./-]*\.[A-Za-z0-9]+)(?::\d+(?:-\d+)?)?`")


def crosswalk_errors(source_root: Path, validation_text: str) -> list[str]:
    """Check the review crosswalk against the disposition record, the threat register and the reviewed files."""
    record = _disposition_triples((source_root / DISPOSITION).read_text(encoding="utf-8"))
    threats = _register_threats((source_root / SECURITY).read_text(encoding="utf-8"))
    reviewed = review_round_paths(source_root)
    rows = _markdown_table_rows(
        validation_text, "| Review Finding | Severity | Existing Threat Scope | Disposition |",
    )
    if not rows:
        return ["validation map has no current review dispositions"]
    errors: list[str] = []
    seen: set[str] = set()
    controlled_states = {"open", "fixed", "skipped", "deferred"}
    for row in rows:
        if len(row) != 4:
            errors.append("validation map has a malformed review disposition row")
            continue
        finding_id, severity, scope, recorded_state = row
        state = recorded_state.strip().lower()
        if state not in controlled_states:
            errors.append(f"review crosswalk controlled review disposition must be one controlled state ({finding_id})")
            continue
        if finding_id in seen:
            errors.append(f"duplicate review finding {finding_id}")
            continue
        seen.add(finding_id)
        threat_ids = THREAT_REFERENCE.findall(scope)
        path_ids = PATH_REFERENCE.findall(scope)
        if not threat_ids and not path_ids:
            errors.append(f"review finding {finding_id} scope names no threat or reviewed path")
        for threat in threat_ids:
            if threat not in threats:
                errors.append(f"review finding {finding_id} scope cites unknown threat {threat}")
        for path in path_ids:
            parts = PurePosixPath(path).parts
            if ".." in parts or PurePosixPath(path).is_absolute():
                errors.append(f"review finding {finding_id} scope path {path} has a parent segment")
            elif not (source_root / path).is_file():
                errors.append(f"review finding {finding_id} scope path {path} does not exist")
            elif path not in reviewed:
                errors.append(f"review finding {finding_id} scope path {path} is not in the reviewed file list")
        if finding_id in record and (severity, state) != record[finding_id]:
            errors.append(f"review finding {finding_id} differs from the disposition record")
    if seen != set(record):
        errors.append("crosswalk findings differ from the disposition record")
    # A new review round cannot pass silently: each raised finding needs a recorded disposition, even `open`.
    undispositioned = sorted(_review_round_findings(source_root) - set(record))
    if undispositioned:
        errors.append("review findings have no disposition record: " + ", ".join(undispositioned))
    return errors


def _git_exit(repository: Path, arguments: list[str]) -> int:
    """Exit code of a read-only Git command in a clean environment; raises RuntimeError on timeout."""
    try:
        return subprocess.run(
            ["git", "-C", str(repository), *arguments], env=clean_environment(),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
            timeout=MAX_GIT_COMMAND_SECONDS).returncode
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("review provenance revision cannot be checked") from error


def _git_stdout(repository: Path, arguments: list[str]) -> str | None:
    """Stdout of a read-only Git command in a clean environment, or None on a non-zero exit."""
    try:
        result = subprocess.run(
            ["git", "-C", str(repository), *arguments], env=clean_environment(),
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False,
            timeout=MAX_GIT_COMMAND_SECONDS, text=True)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("review provenance revision cannot be checked") from error
    return result.stdout if result.returncode == 0 else None


def _git_bytes(repository: Path, arguments: list[str]) -> bytes | None:
    """Stdout bytes of a read-only Git command in a clean environment, or None on a non-zero exit."""
    try:
        result = subprocess.run(
            ["git", "-C", str(repository), *arguments], env=clean_environment(),
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False,
            timeout=MAX_GIT_COMMAND_SECONDS)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("rights source_revision cannot be checked") from error
    return result.stdout if result.returncode == 0 else None


RIGHTS_INVENTORY = Path("docs/rights-inventory.md")
FIXTURE_RIGHTS_MANIFEST = Path("tests/fixture/rights-manifest.json")
HISTORICAL_RECIPE_ORIGIN_POINTER = "/mvs_save_fixture/recipe_origin"
HISTORICAL_RECIPE_ORIGIN_PATH = "tests/sdk/save_process.c"
HISTORICAL_SAMPLE_ORIGIN_PATHS = {"tests/sdk/save_host.c", "tests/sdk/save_host.h"}
RIGHTS_REVISION = re.compile(r"[0-9a-f]{40}")
RIGHTS_EXEMPT_PREFIX = "third_party/"


HISTORY_ALLOWLIST = Path("docs/history-allowlist.json")
HISTORY_ALLOWLIST_KINDS = ("reviewed_revision", "review_citation", "frontend_receipt", "rights")
PRE_SHIP_ROW = "allowlisted pre-ship row (first-playable-game branch)"
# CR-01: any rights row may be refreshed after a squash, but only when the refreshed row's revision,
# pin and checked-head bytes all match the current rights-inventory item. The rights manifest's own pin
# is rebound whenever its embedded source fingerprints change, and a row whose cited branch commit was
# squashed away cannot be regenerated by `--history-allowlist write` on the squashed history.


def _canonical_digest(value: object) -> str:
    """SHA-256 of the canonical JSON form of a value (sorted keys, compact separators, UTF-8)."""
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _disposition_row_pin(text: str, finding_id: str) -> str | None:
    """SHA-256 of a finding's own disposition table row (leading to trailing `|`), or None when it is absent."""
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        if stripped.strip("|").split("|", 1)[0].strip() == finding_id:
            return hashlib.sha256(stripped.encode("utf-8")).hexdigest()
    return None


def _reviewed_revision_pin(reviewed: str) -> str:
    return hashlib.sha256(f"reviewed_revision: {reviewed}".encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class HistoryAllowlist:
    """Per-row, per-record-pinned list of pre-ship rows whose cited revision may be history-absent (T-04-104)."""

    rows: dict[tuple[str, str, str], str]
    base_revision: str | None = None

    def covers(self, kind: str, key: str, revision: str, current_pin: str | None) -> bool:
        """True only for a listed (kind, key, revision) row whose pin equals the pin of the record as it is now."""
        return current_pin is not None and self.rows.get((kind, key, revision)) == current_pin


HistoryAllowlist.EMPTY = HistoryAllowlist(rows={})  # type: ignore[attr-defined]


def _history_allowlist_from_document(document: object) -> HistoryAllowlist:
    """Validate one decoded allowlist document and return its rows (CR-01 shared validator).

    Both the tracked working-tree file (through `load_history_allowlist`) and the PR-base blob
    (through `history_allowlist_post_squash_rights_delta`) use this one validator, so a document
    accepted in one place cannot be malformed in the other.
    """
    malformed = RuntimeError("history allowlist is malformed")
    if (not isinstance(document, dict) or type(document.get("schema")) is not int or document["schema"] != 1
            or not isinstance(document.get("scope"), str) or not isinstance(document.get("rows"), list)
            or not isinstance(document.get("base_revision"), str)
            or re.fullmatch(r"[0-9a-f]{40}", document["base_revision"]) is None):
        raise malformed
    rows: dict[tuple[str, str, str], str] = {}
    for row in document["rows"]:
        if (not isinstance(row, dict) or row.get("kind") not in HISTORY_ALLOWLIST_KINDS
                or not isinstance(row.get("key"), str) or row["key"] == ""
                or not isinstance(row.get("revision"), str) or re.fullmatch(r"[0-9a-f]{12,40}", row["revision"]) is None
                or not isinstance(row.get("pin"), str) or re.fullmatch(r"[0-9a-f]{64}", row["pin"]) is None):
            raise malformed
        triple = (row["kind"], row["key"], row["revision"])
        if triple in rows:  # G6WR-02: a repeated row is ambiguous, never "last one wins"
            raise malformed
        rows[triple] = row["pin"]
    return HistoryAllowlist(rows=rows, base_revision=document["base_revision"])


def load_history_allowlist(source_root: Path, *, repository: Path | None = None,
                           head: str | None = None) -> HistoryAllowlist:
    """Read a bounded regular allowlist, optionally binding it to the exact checked-head blob and mode."""
    path = source_root / HISTORY_ALLOWLIST
    malformed = RuntimeError("history allowlist is malformed")
    mismatch = RuntimeError("history allowlist differs from the checked head")
    if (repository is None) != (head is None):
        raise ValueError("history allowlist binding requires both repository and head")
    try:
        relative = HISTORY_ALLOWLIST.as_posix()
        if repository is None:
            raw = _read_regular_source_bytes(source_root, relative)
            if raw is None:
                try:
                    path.lstat()
                except FileNotFoundError:
                    return HistoryAllowlist.EMPTY  # type: ignore[attr-defined]
                raise malformed
        else:
            checked = _head_blob_entry(repository, head or "HEAD", relative)
            if checked is None:
                try:
                    path.lstat()
                except FileNotFoundError:
                    return HistoryAllowlist.EMPTY  # type: ignore[attr-defined]
                raise mismatch
            checked_bytes, checked_mode = checked
            raw = _read_regular_source_bytes(source_root, relative,
                                             expected_size=len(checked_bytes), expected_mode=checked_mode)
            if raw is None or raw != checked_bytes:
                raise mismatch
        document = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeError, ValueError) as error:
        if error is mismatch:
            raise
        raise malformed from error
    return _history_allowlist_from_document(document)


HISTORY_ALLOWLIST_BASE_MISSING = "history allowlist base_revision is not a commit of this repository"


def history_allowlist_anchor_errors(allowlist: HistoryAllowlist, repository: Path, head: str) -> list[str]:
    """Rows of the allowlist that do not satisfy the documented scope relation against real history (G6WR-01).

    Scope: pre-ship rows of the milestone branch, not reachable from `git merge-base HEAD main`, which
    the file records as `base_revision`. `base_revision` must resolve to a commit that is an ancestor of
    `head`; a row whose revision resolves to a commit must not be reachable from `base_revision`. A row
    whose revision does not resolve cannot be checked (a squashed-away branch is the point of the
    tolerance, user decision 2026-10-11), so it is accepted on its pin alone. The pins themselves are
    self-attested; only a signature would change that, and that is a policy decision, not made here.
    This is a consistency check: a dropped row is reachable from an ancestor of `head`, so it was
    strict anyway, and forged rows are caught only by `--history-allowlist ci` in CI (G7WR-01).
    """
    if not allowlist.rows:
        return []
    base = allowlist.base_revision
    if (base is None or RIGHTS_REVISION.fullmatch(base) is None
            or _git_exit(repository, ["rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"]) != 0):
        return [HISTORY_ALLOWLIST_BASE_MISSING]
    if _git_exit(repository, ["merge-base", "--is-ancestor", base, head]) != 0:
        return ["history allowlist base_revision is not an ancestor of the checked head"]
    reachable = _rows_reachable_from(allowlist, repository, base)
    return [f"history allowlist row {kind} {key} cites revision {revision[:12]} reachable from base_revision"
            for kind, key, revision in sorted(allowlist.rows) if (kind, key, revision) in reachable]


def _rows_reachable_from(allowlist: HistoryAllowlist, repository: Path, base: str) -> set[tuple[str, str, str]]:
    """Rows whose revision resolves to a commit reachable from `base` (`merge-base --is-ancestor`, inclusive).

    One `rev-list` and one `cat-file --batch-check` for the whole allowlist instead of two Git processes per
    row, which made each `check_docs` spawn over two thousand of them as the branch history grew.
    """
    rows = sorted(allowlist.rows)
    if not rows:
        return set()
    ancestors = set((_git_stdout(repository, ["rev-list", base]) or "").split())
    if not ancestors:
        raise RuntimeError("review provenance revision cannot be checked")
    if any("\n" in revision or "\r" in revision for _kind, _key, revision in rows):
        raise RuntimeError("history allowlist row revision is malformed")
    query = "".join(f"{revision}^{{commit}}\n" for _kind, _key, revision in rows).encode()
    try:
        result = subprocess.run(
            ["git", "-C", str(repository), "cat-file", "--batch-check=%(objectname) %(objecttype)"],
            input=query, env=clean_environment(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            check=False, timeout=MAX_GIT_COMMAND_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("review provenance revision cannot be checked") from error
    answers = result.stdout.decode("utf-8", "replace").splitlines()
    if result.returncode != 0 or len(answers) != len(rows):
        raise RuntimeError("review provenance revision cannot be checked")
    reachable: set[tuple[str, str, str]] = set()
    for row, answer in zip(rows, answers):
        parts = answer.split()
        if len(parts) == 2 and parts[1] == "commit" and RIGHTS_REVISION.fullmatch(parts[0]) and parts[0] in ancestors:
            reachable.add(row)
    return reachable


def anchored_history_allowlist(allowlist: HistoryAllowlist, repository: Path, head: str) -> HistoryAllowlist:
    """The allowlist with every row that fails `history_allowlist_anchor_errors` removed, so it is strict (G6WR-01)."""
    if not allowlist.rows:
        return allowlist
    base = allowlist.base_revision
    if (base is None or RIGHTS_REVISION.fullmatch(base) is None
            or _git_exit(repository, ["rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"]) != 0
            or _git_exit(repository, ["merge-base", "--is-ancestor", base, head]) != 0):
        return HistoryAllowlist(rows={}, base_revision=base)
    reachable = _rows_reachable_from(allowlist, repository, base)
    return HistoryAllowlist(rows={triple: pin for triple, pin in allowlist.rows.items() if triple not in reachable},
                            base_revision=base)


def _relation_of_commit(repository: Path, commit: str, head: str) -> str:
    """`ancestor`, `descendant` or `absent` (unrelated history) for a revision that resolves to a commit."""
    if _git_exit(repository, ["merge-base", "--is-ancestor", commit, head]) == 0:
        return "ancestor"
    if _git_exit(repository, ["merge-base", "--is-ancestor", head, commit]) == 0:
        return "descendant"
    return "absent"


def _revision_relation(repository: Path, revision: str, head: str) -> str:
    """History relation of a form-validated revision to `head`: `ancestor`, `descendant` or `absent`.

    A revision is history-absent when it does not resolve, or resolves but is neither an ancestor nor a
    descendant of `head` (unrelated history, for example a squashed-away feature branch whose objects a
    local clone still holds).
    """
    if _git_exit(repository, ["rev-parse", "--verify", "--quiet", f"{revision}^{{commit}}"]) != 0:
        return "absent"
    return _relation_of_commit(repository, revision, head)


def _note_once(notes: list[str] | None, note: str) -> None:
    if notes is not None and note not in notes:
        notes.append(note)


def _rights_path_is_relative_posix(path: object) -> bool:
    """Normalized relative POSIX path without Windows drive prefixes in any component."""
    if not isinstance(path, str) or path == "" or path.startswith(("/", "-")) or "\\" in path:
        return False
    segments = path.split("/")
    return (all(segment not in ("", ".", "..") and re.match(r"^[A-Za-z]:", segment) is None
                for segment in segments))


def _head_blob(repository: Path, head: str, path: str) -> bytes | None:
    """Committed bytes of `path` at `head`, or None unless it is a regular file there (G6WR-03, G7WR-03).

    The tolerated rights branch judges the bytes Git holds at the checked head, as the strict branch
    judges the blob at the cited revision, so untracked, ignored, dirty or hard-linked working-tree
    content cannot pass or fail a row differently than a fresh clone. A symlink entry (mode 120000), a
    path through a symlinked directory (which Git does not resolve), a submodule or a missing entry
    yields None. `path` is form-validated by `_rights_path_is_relative_posix` before this call.
    """
    entry = _head_blob_entry(repository, head, path)
    return entry[0] if entry is not None else None


def _head_blob_entry(repository: Path, head: str, path: str) -> tuple[bytes, str] | None:
    """Committed bytes and Git regular-file mode for a path at `head`, or None."""
    if not _rights_path_is_relative_posix(path):
        return None
    listing = _git_stdout(repository, ["ls-tree", "-z", head, "--", path])
    if not listing:
        return None
    entries = [entry for entry in listing.split("\0") if entry]
    if len(entries) != 1:
        return None
    meta, _tab, listed = entries[0].partition("\t")
    fields = meta.split(" ")
    if (listed != path or len(fields) != 3 or fields[0] not in ("100644", "100755") or fields[1] != "blob"
            or re.fullmatch(r"[0-9a-f]{40,64}", fields[2]) is None):
        return None
    size_text = _git_stdout(repository, ["cat-file", "-s", fields[2]])
    if size_text is None or re.fullmatch(r"[0-9]+", size_text.strip()) is None:
        return None
    size = int(size_text.strip())
    if size > MAX_SOURCE_FILE_BYTES:
        return None
    data = _git_bytes(repository, ["cat-file", "blob", fields[2]])
    return (data, fields[0]) if data is not None and len(data) == size else None


def _read_regular_source_bytes(source_root: Path, relative: str, *, expected_size: int | None = None,
                               expected_mode: str | None = None) -> bytes | None:
    """Read bounded regular bytes without following symlinks and recheck directory identity afterward."""
    if (not _rights_path_is_relative_posix(relative) or
            (expected_size is not None and (type(expected_size) is not int or expected_size <= 0 or
                                            expected_size > MAX_SOURCE_FILE_BYTES)) or
            (expected_mode is not None and expected_mode not in {"100644", "100755"})):
        return None
    limit = expected_size if expected_size is not None else MAX_SOURCE_FILE_BYTES
    descriptor: int | None = None
    directory_fd: int | None = None
    try:
        root = source_root.resolve(strict=True)
        root_info = root.lstat()
        root_signature = _directory_source_signature(root_info)
        if root_signature is None:
            return None
        parts = relative.split("/")
        directory_signatures: list[tuple[Path, tuple[int, int, int]]] = [(root, root_signature)]
        target = root
        for component in parts[:-1]:
            target = target / component
            parent_info = target.lstat()
            parent_signature = _directory_source_signature(parent_info)
            if parent_signature is None:
                return None
            directory_signatures.append((target, parent_signature))
        target = target / parts[-1]
        before_info = target.lstat()
        before = _regular_source_signature(before_info)
        working_mode = "100755" if before_info.st_mode & 0o111 else "100644"
        if (before is None or before_info.st_size > limit or
                (expected_mode is not None and working_mode != expected_mode) or
                (expected_size is not None and before_info.st_size != expected_size)):
            return None

        nofollow = getattr(os, "O_NOFOLLOW", 0)
        nonblock = getattr(os, "O_NONBLOCK", 0)
        leaf_flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | nofollow | nonblock
        use_directory_fds = (os.open in getattr(os, "supports_dir_fd", set()) and
                             hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW"))
        if use_directory_fds:
            directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            directory_fd = os.open(root, directory_flags)
            for component in parts[:-1]:
                next_fd = os.open(component, directory_flags, dir_fd=directory_fd)
                os.close(directory_fd)
                directory_fd = next_fd
            descriptor = os.open(parts[-1], leaf_flags, dir_fd=directory_fd)
        else:
            descriptor = os.open(target, leaf_flags)

        opened = _regular_source_signature(os.fstat(descriptor))
        if opened is None or opened != before:
            return None
        with os.fdopen(descriptor, "rb") as stream:
            descriptor = None
            data = stream.read(limit + 1)
            after = _regular_source_signature(os.fstat(stream.fileno()))
        try:
            path_after = _regular_source_signature(target.lstat())
        except OSError:
            return None
        directories_after: list[tuple[Path, tuple[int, int, int] | None]] = []
        for directory, _signature in directory_signatures:
            try:
                directories_after.append((directory, _directory_source_signature(directory.lstat())))
            except OSError:
                directories_after.append((directory, None))
        if (after != before or path_after != before or
                any(current != expected for (_, expected), (_, current)
                    in zip(directory_signatures, directories_after)) or len(data) > limit or
                (expected_size is not None and len(data) != expected_size)):
            return None
        return data
    except (OSError, RuntimeError, ValueError):
        return None
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if directory_fd is not None:
            try:
                os.close(directory_fd)
            except OSError:
                pass


def _regular_source_signature(file_stat: os.stat_result) -> tuple[int, int, int, int, int, int] | None:
    if not stat.S_ISREG(file_stat.st_mode) or file_stat.st_nlink != 1:
        return None
    return (file_stat.st_dev, getattr(file_stat, "st_ino", 0),
            getattr(file_stat, "st_mtime_ns", int(file_stat.st_mtime * 1_000_000_000)),
            getattr(file_stat, "st_ctime_ns", int(file_stat.st_ctime * 1_000_000_000)),
            file_stat.st_size, int(bool(file_stat.st_mode & 0o111)))


def _directory_source_signature(file_stat: os.stat_result) -> tuple[int, int, int] | None:
    if not stat.S_ISDIR(file_stat.st_mode):
        return None
    return (file_stat.st_dev, getattr(file_stat, "st_ino", 0),
            getattr(file_stat, "st_ctime_ns", int(file_stat.st_ctime * 1_000_000_000)))


def rights_revision_errors(source_root: Path, repository: Path, head: str, *,
                           allowlist: HistoryAllowlist | None = None,
                           unverifiable: list[str] | None = None) -> list[str]:
    """Every non-third_party rights row cites a commit that holds its recorded bytes (G4WR-04, T-04-103).

    For a row whose path is not under `third_party/` (those cite an upstream pin), `path` must be a
    relative POSIX path and `source_revision` must be 40 lowercase hex, both checked before any Git call,
    that resolves to a commit, is an ancestor of `head`, and whose blob at `path` hashes to the recorded
    `sha256`. That five-part predicate is the whole check; it does not require the last commit that
    touched the file (merge commits make that fragile). The inventory is the single JSON block of
    `docs/rights-inventory.md` under `source_root`.

    Tolerance is per row (G5WR-01, T-04-104). A revision is history-absent when it does not resolve, or
    when it resolves but is neither an ancestor nor a descendant of `head` (unrelated history, for
    example a squashed-away feature branch whose objects a local clone still holds), so a local squash
    behaves like a fresh clone. Only a history-absent row that is listed in `docs/history-allowlist.json`
    with a pin equal to the canonical digest of its own inventory item, and whose committed file at
    `head` (a regular file, read with `git cat-file`) hashes to the recorded `sha256` and, when the row
    records `bytes`, has that exact size, is tolerated; it is appended to `unverifiable` as an
    `unverifiable-history` note naming the path and revision. An ancestor or descendant revision and any
    unlisted or edited row keep the strict checks. The allowlist covers only listed pre-ship rows of the
    first-playable-game milestone branch. `allowlist=None` reads the file under `source_root`.
    """
    inventory_path = RIGHTS_INVENTORY.as_posix()
    inventory_bytes = _read_regular_source_bytes(source_root, inventory_path)
    if inventory_bytes is None:
        return ["rights inventory is not a regular file without symlinked path components"]
    text = inventory_bytes.decode("utf-8")
    blocks = re.findall(r"```json\s*\n(.*?)\n```", text, re.DOTALL)
    if len(blocks) != 1:
        raise RuntimeError("rights inventory must contain one JSON record")
    try:
        items = json.loads(blocks[0])["items"]
    except (ValueError, KeyError, TypeError) as error:
        raise RuntimeError("rights inventory JSON is malformed") from error
    if not isinstance(items, list):
        raise RuntimeError("rights inventory JSON is malformed")
    for item in items:
        path = item.get("path") if isinstance(item, dict) else None
        if not _rights_path_is_relative_posix(path):
            return [f"rights path {path} is not a relative POSIX path"]
        if path.startswith(RIGHTS_EXEMPT_PREFIX):
            continue
        revision = item.get("source_revision")
        if not isinstance(revision, str) or RIGHTS_REVISION.fullmatch(revision) is None:
            return [f"rights source_revision for {path} is not 40 hex"]

    inventory_entry = _head_blob_entry(repository, head, inventory_path)
    if inventory_entry is None:
        return ["rights inventory is absent from the checked head"]
    verified_inventory = _read_regular_source_bytes(
        source_root, inventory_path, expected_size=len(inventory_entry[0]), expected_mode=inventory_entry[1])
    if inventory_bytes != inventory_entry[0] or verified_inventory != inventory_entry[0]:
        return ["rights inventory differs from the checked head"]
    if allowlist is None:
        try:
            allowlist = load_history_allowlist(source_root, repository=repository, head=head)
        except RuntimeError as error:
            return [str(error)]
    allowlist = anchored_history_allowlist(allowlist, repository, head)
    errors: list[str] = []
    for item in items:
        path = item.get("path") if isinstance(item, dict) else None
        # G5IN-01: the path form is checked before the exemption, so `third_party/../x` is not exempt.
        if not _rights_path_is_relative_posix(path):
            errors.append(f"rights path {path} is not a relative POSIX path")
            continue
        if path.startswith(RIGHTS_EXEMPT_PREFIX):
            continue
        revision = item.get("source_revision")
        if not isinstance(revision, str) or RIGHTS_REVISION.fullmatch(revision) is None:
            errors.append(f"rights source_revision for {path} is not 40 hex")
            continue
        label = f"rights source_revision {revision[:12]} for {path}"
        relation = _revision_relation(repository, revision, head)
        if relation == "ancestor":
            blob = _git_bytes(repository, ["cat-file", "blob", f"{revision}:{path}"])
            if blob is None or hashlib.sha256(blob).hexdigest() != item.get("sha256"):
                errors.append(f"{label} does not hold the recorded SHA-256")
        elif relation == "absent":
            allowlisted = allowlist.covers("rights", path, revision, _canonical_digest(item))
            listed = any(kind == "rights" and key == path for (kind, key, _revision) in allowlist.rows)
            if listed and not allowlisted:
                errors.append(f"{label} is listed but its pin does not match the current inventory item")
                continue
            resolves = _git_exit(repository, ["rev-parse", "--verify", "--quiet",
                                              f"{revision}^{{commit}}"]) == 0
            if not allowlisted and not resolves:
                errors.append(f"{label} does not resolve")
                continue
            unverifiable_label = (
                f"{label} is unverifiable-history "
                + ("(allowlisted pre-ship row, first-playable-game branch)"
                   if allowlisted else
                   "(history-absent after a squash merge; checked-head bytes are verified)"))
            content = _head_blob(repository, head, path)
            held = hashlib.sha256(content).hexdigest() if content is not None else None
            expected_size = item.get("bytes")
            size_recorded = expected_size is not None
            if size_recorded and (type(expected_size) is not int or expected_size < 0):
                errors.append(f"{unverifiable_label} and the recorded byte count is malformed")
            elif held is None:
                errors.append(f"{unverifiable_label} and the file at the checked head is missing")
            elif held != item.get("sha256"):
                errors.append(f"{unverifiable_label} and the file at the checked head does not hold the recorded SHA-256")
            elif size_recorded and len(content) != expected_size:
                errors.append(f"{unverifiable_label} and the file at the checked head does not hold the recorded byte count")
            else:
                basis = (PRE_SHIP_ROW if allowlisted else
                         "the cited commit is history-absent after a squash merge and the checked-head bytes match")
                _note_once(unverifiable, f"rights {path} source_revision {revision[:12]} is unverifiable-history; "
                                         f"{basis}; digest at the checked head matches")
        elif _git_exit(repository, ["rev-parse", "--verify", "--quiet", f"{revision}^{{commit}}"]) != 0:
            errors.append(f"{label} does not resolve")
        else:
            errors.append(f"{label} is not an ancestor of the checked head")
    return errors


def _fixture_source_records(value: object) -> tuple[list[tuple[str, dict[str, Any]]],
                                                    list[tuple[str, dict[str, Any]]], list[str]]:
    """Return complete first-party source identities, short references, and malformed identity paths."""
    identities: list[tuple[str, dict[str, Any]]] = []
    references: list[tuple[str, dict[str, Any]]] = []
    errors: list[str] = []

    def escape(part: str) -> str:
        return part.replace("~", "~0").replace("/", "~1")

    def walk(item: object, pointer: str) -> None:
        if isinstance(item, dict):
            if pointer == HISTORICAL_RECIPE_ORIGIN_POINTER:
                expected_fields = {"path", "source_revision", "description"}
                if (set(item) != expected_fields or item.get("path") != HISTORICAL_RECIPE_ORIGIN_PATH or
                        not isinstance(item.get("description"), str) or not item["description"]):
                    errors.append(f"fixture source reference {pointer} has an unexpected historical-origin schema")
                else:
                    references.append((pointer, item))
                return
            if "path" in item and "source_revision" in item:
                if {"path", "source_revision", "sha256", "bytes"}.issubset(item):
                    identities.append((pointer or "/", item))
                elif "sha256" in item or "bytes" in item:
                    errors.append(f"fixture source identity {pointer or '/'} is incomplete")
                else:
                    references.append((pointer or "/", item))
            for key, child in item.items():
                walk(child, f"{pointer}/{escape(str(key))}")
        elif isinstance(item, list):
            for index, child in enumerate(item):
                walk(child, f"{pointer}/{index}")

    walk(value, "")
    save_fixture = value.get("mvs_save_fixture") if isinstance(value, dict) else None
    if not isinstance(save_fixture, dict) or "recipe_origin" not in save_fixture:
        errors.append(f"fixture source reference {HISTORICAL_RECIPE_ORIGIN_POINTER} is missing")
    elif not isinstance(save_fixture["recipe_origin"], dict):
        errors.append(f"fixture source reference {HISTORICAL_RECIPE_ORIGIN_POINTER} has an unexpected historical-origin schema")
    if isinstance(value, dict) and "sample_owned_helper" in value:
        helper = value["sample_owned_helper"]
        origins = helper.get("origin_sources") if isinstance(helper, dict) else None
        required = {"path", "source_revision", "sha256", "bytes"}
        if (not isinstance(origins, list) or len(origins) != len(HISTORICAL_SAMPLE_ORIGIN_PATHS) or
                any(not isinstance(row, dict) or not required.issubset(row) or
                    not isinstance(row["path"], str) for row in origins) or
                {row["path"] for row in origins} != HISTORICAL_SAMPLE_ORIGIN_PATHS):
            errors.append("fixture sample helper origins must identify both helper paths exactly once")
    return identities, references, errors


def _historical_recipe_origin_error(reference: object, ancestry: object, repository: Path, head: str, *,
                                    outer_allowed: bool,
                                    unverifiable: list[str] | None = None) -> str | None:
    """Validate the intentionally historical save-recipe reference, separate from current byte identities."""
    expected_fields = {"path", "source_revision", "description"}
    if (not isinstance(reference, dict) or set(reference) != expected_fields or
            reference.get("path") != HISTORICAL_RECIPE_ORIGIN_PATH or
            not isinstance(reference.get("description"), str) or not reference["description"]):
        return "historical save recipe origin has an unexpected schema or path"
    revision = reference.get("source_revision")
    mirrored_revision = ancestry.get("recipe_origin_revision") if isinstance(ancestry, dict) else None
    if (not isinstance(revision, str) or RIGHTS_REVISION.fullmatch(revision) is None or
            not isinstance(ancestry, dict) or not isinstance(mirrored_revision, str) or
            RIGHTS_REVISION.fullmatch(mirrored_revision) is None or mirrored_revision != revision):
        return "historical save recipe origin does not match the mirrored ancestry revision"
    relation = _revision_relation(repository, revision, head)
    if relation == "descendant":
        return "historical save recipe origin revision is a descendant of the checked head"
    resolves = _git_exit(repository, ["rev-parse", "--verify", "--quiet", f"{revision}^{{commit}}"]) == 0
    if relation == "ancestor":
        if _head_blob_entry(repository, revision, reference["path"]) is None:
            return "historical save recipe origin path is not a regular file at its cited revision"
        return None
    if not outer_allowed:
        state = "available but unordered" if resolves else "unavailable"
        return f"historical save recipe origin is {state} and the exact outer rights-manifest row is not pinned"
    if resolves:
        if _head_blob_entry(repository, revision, reference["path"]) is None:
            return "historical save recipe origin path is not a regular file at its cited revision"
        _note_once(unverifiable, f"historical save recipe origin revision {revision[:12]} is available but not ordered "
                                 "with the checked head; cited regular path is present, ancestry is not claimed")
    else:
        _note_once(unverifiable, f"historical save recipe origin revision {revision[:12]} is unavailable; "
                                 "the exact outer rights-manifest pin retains the reference, bytes are not verified")
    return None


def fixture_source_identity_errors(source_root: Path, repository: Path, head: str, *,
                                   manifest: object | None = None,
                                   allowlist: HistoryAllowlist | None = None,
                                   unverifiable: list[str] | None = None) -> list[str]:
    """Validate rights-manifest source rows against history or its exact outer rights row after squash.

    Source revisions are strict when their commit is available: it must be an ancestor of `head` and
    its path must hold the recorded bytes. If a cited commit is missing after the squash, the complete
    manifest must still be pinned by a passing `rights_revision_errors` row and every source path at
    the checked head must match its recorded byte count and digest. Missing history is reported as
    unverifiable; it is never presented as proof of the original commit's contents. A depth-limited
    checkout performs only the exact pin and checked-head byte checks; the required full-history
    public-content job remains responsible for proving source ancestry before merge.
    The sample helper's two origin_sources name immutable derivation blobs, not
    live helper bytes; their cited blobs are checked without a current-byte claim.
    """
    manifest_path = FIXTURE_RIGHTS_MANIFEST.as_posix()
    checked_entry = _head_blob_entry(repository, head, manifest_path)
    manifest_file = source_root / FIXTURE_RIGHTS_MANIFEST
    if checked_entry is None:
        try:
            manifest_file.lstat()
        except FileNotFoundError:
            return []
        return ["fixture rights manifest is absent from the checked head"]
    checked_manifest, checked_mode = checked_entry
    try:
        checked_value = json.loads(checked_manifest.decode("utf-8"))
        working_bytes = _read_regular_source_bytes(
            source_root, manifest_path, expected_size=len(checked_manifest), expected_mode=checked_mode)
        if working_bytes is None:
            return ["fixture rights manifest is not a regular file with checked-head size and mode"]
        working_value = json.loads(working_bytes.decode("utf-8"))
    except (OSError, UnicodeError, ValueError) as error:
        return [f"fixture rights manifest is unreadable ({type(error).__name__})"]
    value = working_value if manifest is None else manifest
    if working_bytes != checked_manifest or value != checked_value:
        return ["fixture rights manifest differs from the checked head"]

    try:
        inventory_path = RIGHTS_INVENTORY.as_posix()
        checked_inventory_entry = _head_blob_entry(repository, head, inventory_path)
        if checked_inventory_entry is None:
            return ["rights inventory is absent from the checked head"]
        checked_inventory, inventory_mode = checked_inventory_entry
        inventory_bytes = _read_regular_source_bytes(
            source_root, inventory_path, expected_size=len(checked_inventory), expected_mode=inventory_mode)
        if inventory_bytes is None:
            return ["rights inventory is not a regular file with checked-head size and mode"]
        if inventory_bytes != checked_inventory:
            return ["rights inventory differs from the checked head"]
        inventory_text = inventory_bytes.decode("utf-8")
        blocks = re.findall(r"```json\s*\n(.*?)\n```", inventory_text, re.DOTALL)
        if len(blocks) != 1:
            return ["rights inventory must contain one JSON record"]
        inventory = json.loads(blocks[0])
        items = inventory["items"]
    except (OSError, UnicodeError, ValueError, KeyError, TypeError):
        return ["rights inventory is malformed while binding the fixture manifest"]
    if not isinstance(items, list):
        return ["rights inventory is malformed while binding the fixture manifest"]
    outer_rows = [item for item in items if isinstance(item, dict) and item.get("path") == manifest_path]
    if len(outer_rows) != 1:
        return ["fixture rights manifest must have exactly one outer rights row"]
    outer = outer_rows[0]
    if outer.get("rights") != "affirmative" or hashlib.sha256(checked_manifest).hexdigest() != outer.get("sha256"):
        return ["fixture rights manifest does not match its affirmative outer rights row"]

    try:
        selected_allowlist = (allowlist if allowlist is not None else
                              load_history_allowlist(source_root, repository=repository, head=head))
    except RuntimeError as error:
        return [str(error)]
    observed: list[str] = []
    shallow_output = (_git_stdout(repository, ["rev-parse", "--is-shallow-repository"]) or "").strip()
    if shallow_output not in {"true", "false"}:
        return ["fixture source identity checkout depth could not be determined"]
    shallow = shallow_output == "true"
    if shallow:
        anchored = selected_allowlist
    else:
        anchor_problems = history_allowlist_anchor_errors(selected_allowlist, repository, head)
        if anchor_problems:
            return [f"fixture rights manifest outer rights row is not verified: {anchor_problems[0]}"]
        anchored = anchored_history_allowlist(selected_allowlist, repository, head)
        right_problems = rights_revision_errors(source_root, repository, head, allowlist=anchored)
        if right_problems:
            return [f"fixture rights manifest outer rights row is not verified: {right_problems[0]}"]
    outer_revision = outer.get("source_revision")
    if not isinstance(outer_revision, str) or RIGHTS_REVISION.fullmatch(outer_revision) is None:
        return ["fixture rights manifest outer source revision is malformed"]
    outer_resolves = (_git_exit(repository, ["rev-parse", "--verify", "--quiet",
                                             f"{outer_revision}^{{commit}}"]) == 0)
    outer_relation = _revision_relation(repository, outer_revision, head)
    outer_allowed = anchored.covers("rights", manifest_path, outer_revision, _canonical_digest(outer))
    if outer_relation == "descendant":
        return ["fixture rights manifest outer source revision is a descendant of the checked head"]
    if outer_relation == "absent" and not outer_allowed:
        return ["fixture rights manifest outer source revision is missing and its rights row is not allowlisted"]
    if outer_relation == "ancestor" or outer_resolves:
        outer_entry = _head_blob_entry(repository, outer_revision, manifest_path)
        if outer_entry is None or outer_entry[0] != checked_manifest:
            return ["fixture rights manifest outer source revision does not hold the checked-head manifest bytes"]
        if outer_relation == "absent":
            _note_once(observed, "fixture rights-manifest source revision resolves but is not ordered with the checked head; its exact rights-row pin and cited manifest blob match")
    else:
        _note_once(observed, "fixture rights-manifest source revision unavailable; its exact rights-row pin and checked-head bytes match")
    if shallow:
        _note_once(observed, "fixture source history is shallow; public full-history CI is required to prove available source ancestry")

    identities, references, malformed = _fixture_source_records(value)
    if malformed:
        return malformed
    if not isinstance(value, dict) or "sample_owned_helper" not in value:
        return ["fixture sample helper origins are missing"]
    if not identities:
        return ["fixture rights manifest has no complete source identity records"]
    errors: list[str] = []
    by_path_revision: set[tuple[str, str]] = set()
    for pointer, record in identities:
        path = record.get("path")
        revision = record.get("source_revision")
        digest = record.get("sha256")
        size = record.get("bytes")
        if (not _rights_path_is_relative_posix(path) or path.startswith(RIGHTS_EXEMPT_PREFIX) or
                not isinstance(revision, str) or RIGHTS_REVISION.fullmatch(revision) is None or
                not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None or
                type(size) is not int or size <= 0):
            errors.append(f"fixture source identity {pointer} has malformed path, revision, digest, or byte count")
            continue
        by_path_revision.add((path, revision))
        historical_helper = re.fullmatch(r"/sample_owned_helper/origin_sources/[0-9]+", pointer) is not None
        if historical_helper and path not in HISTORICAL_SAMPLE_ORIGIN_PATHS:
            errors.append(f"fixture source identity {pointer} has an unexpected historical helper path")
            continue
        # The copied sample's derivation origin is immutable history, even when
        # the live test helper is repaired later. Only these two named origins
        # use historical bytes; sample_sources and all current rows stay strict.
        if not historical_helper:
            head_entry = _head_blob_entry(repository, head, path)
            if head_entry is None:
                errors.append(f"fixture source identity {pointer} does not match the checked-head path and bytes")
                continue
            head_bytes, source_mode = head_entry
            current_bytes = _read_regular_source_bytes(
                source_root, path, expected_size=size, expected_mode=source_mode)
            if (current_bytes is None or current_bytes != head_bytes or
                    len(head_bytes) != size or hashlib.sha256(head_bytes).hexdigest() != digest):
                errors.append(f"fixture source identity {pointer} does not match the checked-head path and bytes")
                continue
        resolves = (_git_exit(repository, ["rev-parse", "--verify", "--quiet",
                                           f"{revision}^{{commit}}"] ) == 0)
        relation = _revision_relation(repository, revision, head)
        if relation == "descendant":
            errors.append(f"fixture source identity {pointer} revision {revision[:12]} is a descendant of the checked head")
            continue
        if relation == "ancestor":
            historical_entry = _head_blob_entry(repository, revision, path)
            recorded = historical_entry[0] if historical_entry is not None else None
            if recorded is None or len(recorded) != size or hashlib.sha256(recorded).hexdigest() != digest:
                errors.append(f"fixture source identity {pointer} revision {revision[:12]} does not hold the recorded bytes")
        elif resolves:
            if not outer_allowed:
                errors.append(f"fixture source identity {pointer} is available but unordered with the checked head and the outer rights-manifest row is not pinned")
                continue
            historical_entry = _head_blob_entry(repository, revision, path)
            recorded = historical_entry[0] if historical_entry is not None else None
            if recorded is None or len(recorded) != size or hashlib.sha256(recorded).hexdigest() != digest:
                errors.append(f"fixture source identity {pointer} revision {revision[:12]} does not hold the recorded bytes")
            else:
                _note_once(observed, f"fixture source identity {pointer} revision {revision[:12]}: historical commit is available but not ordered with the checked head; cited blob matches under the exact outer rights-manifest pin")
        else:
            if not outer_allowed:
                errors.append(f"fixture source identity {pointer} is unavailable and the outer rights-manifest row is not pinned")
                continue
            detail = ("historical helper bytes are not verified" if historical_helper else
                      "checked-head path and bytes match")
            _note_once(observed, f"fixture source identity {pointer} revision {revision[:12]}: historical commit unavailable; "
                                 f"{detail} under the outer rights-manifest pin")

    ancestry = value.get("frontend_continuation", {}) if isinstance(value, dict) else {}
    ancestry = ancestry.get("public_fixture_ancestry", {}) if isinstance(ancestry, dict) else {}
    for pointer, reference in references:
        if pointer == HISTORICAL_RECIPE_ORIGIN_POINTER:
            problem = _historical_recipe_origin_error(reference, ancestry, repository, head,
                                                      outer_allowed=outer_allowed, unverifiable=observed)
            if problem:
                errors.append(f"fixture source reference {pointer}: {problem}")
            continue
        path = reference.get("path")
        revision = reference.get("source_revision")
        if (not isinstance(path, str) or not isinstance(revision, str) or
                (path, revision) not in by_path_revision):
            errors.append(f"fixture source reference {pointer} has no matching complete identity row")
    for note in observed:
        _note_once(unverifiable, note)
    return errors


REVIEW_REVISION_FORMS = (
    re.compile(r"review \(04-\d{2}, ([0-9a-f]{12,40})\)"),
    re.compile(r"revision `([0-9a-f]{40})`"),
)
# CR/WR/IN-NN come from 04-REVIEW.md; G<n>CR/G<n>WR/G<n>IN-NN from the gap round that raised them (G3WR-05).
REVIEW_ROUND_ID = re.compile(r"^(?:(?:CR|WR|IN)|G(?P<round>\d*)(?:CR|WR|IN))-\d{2}$")


def _review_round_anchor(finding_id: str, source_root: Path, repository: Path, head: str) -> tuple[str, str] | str:
    """The (40-hex anchor, label) of the review round that raised a finding, or an error string (G3WR-05).

    Gap-round anchors are mechanical: the earliest commit at `head` that added the round's review file.
    """
    match = REVIEW_ROUND_ID.match(finding_id)
    if match is None:
        return f"review finding {finding_id} has no known review round"
    if not finding_id.startswith("G"):
        return _reviewed_revision((source_root / REVIEW).read_text(encoding="utf-8")), "04-REVIEW.md reviewed_revision"
    round_number = match.group("round")
    name = "04-REVIEW-GAPS.md" if not round_number else f"04-REVIEW-GAPS-R{round_number}.md"
    # Prefer the immutable original path so archiving cannot become a new
    # review-round anchor. Avoid rename heuristics: separate rounds can have
    # identical text. The archive path supports histories without the old path.
    lines: list[str] = []
    for directory in (PHASE_HISTORY_DIRECTORY, PHASE_DIRECTORY):
        added = _git_stdout(repository, ["log", "--diff-filter=A", "--format=%H", head,
                                         "--", (directory / name).as_posix()])
        lines = added.split() if added else []
        if lines:
            break
    if not lines:
        return f"review round file {name} for {finding_id} is not committed at the checked head"
    return lines[-1], name


def review_provenance_errors(source_root: Path, repository: Path, head: str, *,
                             allowlist: HistoryAllowlist | None = None,
                             unverifiable: list[str] | None = None) -> list[str]:
    """Closure-bearing dispositions cite a revision strictly after the review round that raised them (T-04-38, G3WR-05).

    A row that is not `open` must cite at least one revision in a recognized form
    (`review (04-NN, <12-40 hex>)` or ``revision `<40 hex>` ``); other hexadecimal text such as
    digests is ignored. `reviewed_revision` in 04-REVIEW.md must be a committed ancestor of `head`.
    Each cited revision must resolve to a commit, be an ancestor of `head`, strictly descend from the
    anchor of the round that raised the finding and differ from that anchor. The anchor is
    04-REVIEW.md `reviewed_revision` for `CR/WR/IN`, and the commit that added 04-REVIEW-GAPS.md or
    04-REVIEW-GAPS-R<n>.md for `G`, `G<n>` findings.

    This proves ordering only, relative to the review round that raised the finding: the cited revision
    comes strictly after it and is an ancestor of the head. It does not prove that a review ran at the
    cited commit, that a verdict covered the cited files, or that those files are unchanged since;
    freshness is the focused re-review's changed-path rule.

    Tolerance is per row (G5WR-01, T-04-104). A revision is history-absent when it does not resolve, or
    when it resolves but is neither an ancestor nor a descendant of `head` (unrelated history, for
    example a squashed-away feature branch whose objects a local clone still holds), so a local squash
    behaves like a fresh clone. Only a history-absent `reviewed_revision` or citation that is listed in
    `docs/history-allowlist.json` with a pin equal to the digest of its own record (the
    `reviewed_revision` field, or that finding's disposition table row) is tolerated, and it is appended
    to `unverifiable`. An ancestor or descendant revision and any unlisted or edited row keep the strict
    checks; an ancestor cited against an unverifiable anchor fails closed. The allowlist covers only
    listed pre-ship rows of the first-playable-game milestone branch. `allowlist=None` reads the file
    under `source_root`.
    """
    if allowlist is None:
        allowlist = load_history_allowlist(source_root, repository=repository, head=head)
    allowlist = anchored_history_allowlist(allowlist, repository, head)
    reviewed = _reviewed_revision((source_root / REVIEW).read_text(encoding="utf-8"))
    anchor_unverifiable = False
    relation = _revision_relation(repository, reviewed, head)
    if relation != "ancestor":
        if relation == "absent" and allowlist.covers(
                "reviewed_revision", "04-REVIEW.md", reviewed, _reviewed_revision_pin(reviewed)):
            _note_once(unverifiable, f"04-REVIEW.md reviewed_revision {reviewed[:12]}: {PRE_SHIP_ROW}")
            anchor_unverifiable = True
        else:
            return [f"reviewed revision {reviewed[:12]} is not a committed ancestor of the checked head"]
    text = (source_root / DISPOSITION).read_text(encoding="utf-8")
    errors: list[str] = []
    for row in _markdown_table_rows(text, "| Finding | Severity | Disposition | Source |"):
        if len(row) != 4:
            errors.append("review disposition record has a malformed row")
            continue
        finding_id, _severity, state, source = row
        if state.strip().lower() == "open":
            continue
        revisions = [match for form in REVIEW_REVISION_FORMS for match in form.findall(source)]
        if not revisions:
            errors.append(f"review finding {finding_id} disposition cites no review revision")
            continue
        anchor = _review_round_anchor(finding_id, source_root, repository, head)
        if isinstance(anchor, str):
            errors.append(anchor)
            continue
        anchor_sha, label = anchor
        base_round = not finding_id.startswith("G")
        for revision in revisions:
            full = (_git_stdout(repository, ["rev-parse", "--verify", "--quiet", f"{revision}^{{commit}}"]) or "").strip()
            relation = _relation_of_commit(repository, full, head) if full else "absent"
            if relation == "absent" and allowlist.covers(
                    "review_citation", finding_id, revision, _disposition_row_pin(text, finding_id)):
                _note_once(unverifiable, f"review finding {finding_id} revision {revision}: {PRE_SHIP_ROW}")
            elif relation != "ancestor":
                errors.append(f"review finding {finding_id} cites revision {revision[:12]} that is not a committed ancestor")
            elif anchor_unverifiable and base_round:
                errors.append(f"review finding {finding_id} cites revision {revision[:12]} that cannot be ordered "
                              "after its unverifiable review round anchor")
            elif full == anchor_sha:
                errors.append(f"review finding {finding_id} cites revision {revision[:12]} equal to its review round anchor ({label})")
            elif _git_exit(repository, ["merge-base", "--is-ancestor", anchor_sha, full]) != 0:
                where = "the reviewed revision" if base_round else f"its review round ({label})"
                errors.append(f"review finding {finding_id} cites revision {revision[:12]} that does not descend from {where}")
    return errors


def history_allowlist_stale(source_root: Path, *, repository: Path | None = None,
                            head: str | None = None) -> list[str]:
    """`<kind> <key>` of each listed row whose current record is missing or no longer matches its pin (report only).

    A voided row is already evaluated strictly by the gates, so `check_docs` does not fail on it; this
    report feeds the pre-ship regeneration step. Empty when no allowlist is tracked.
    """
    allowlist = (load_history_allowlist(source_root, repository=repository, head=head)
                 if repository is not None and head is not None else load_history_allowlist(source_root))
    if not allowlist.rows:
        return []
    current: dict[tuple[str, str], str | None] = {}
    try:
        review = _reviewed_revision((source_root / REVIEW).read_text(encoding="utf-8"))
    except (OSError, RuntimeError):
        review = None
    disposition = None
    try:
        disposition = (source_root / DISPOSITION).read_text(encoding="utf-8")
    except OSError:
        pass
    receipt = None
    try:
        receipt = json.loads((source_root / FRONTEND_EVIDENCE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    items: list[object] = []
    try:
        blocks = re.findall(r"```json\s*\n(.*?)\n```", (source_root / RIGHTS_INVENTORY).read_text(encoding="utf-8"), re.DOTALL)
        items = json.loads(blocks[0])["items"] if len(blocks) == 1 else []
    except (OSError, ValueError, KeyError, TypeError):
        pass
    stale: set[str] = set()
    for (kind, key, revision), pin in allowlist.rows.items():
        if kind == "reviewed_revision":
            now = _reviewed_revision_pin(review) if review is not None and review == revision else None
        elif kind == "review_citation":
            now = _disposition_row_pin(disposition, key) if disposition is not None else None
        elif kind == "frontend_receipt":
            now = _canonical_digest(receipt) if isinstance(receipt, dict) and receipt.get("source_revision") == revision else None
        else:
            now = next((_canonical_digest(item) for item in items
                        if isinstance(item, dict) and item.get("path") == key and item.get("source_revision") == revision), None)
        if now != pin:
            stale.add(f"{kind} {key}")
    return sorted(stale)


HISTORY_ALLOWLIST_SCOPE = "first-playable-game milestone branch pre-ship records"
HISTORY_BASE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]*")
# G7CR-02: the default base is the upstream main ref, the base a pull request is compared with in
# CI; a local `main` branch can be arbitrarily stale. It must be fetched (`git fetch origin`).
HISTORY_DEFAULT_BASE = "origin/main"


def _allowlist_refusal(reason: str) -> RuntimeError:
    return RuntimeError(f"history allowlist cannot be generated: {reason}")


def history_allowlist_document(source_root: Path, repository: Path, head: str,
                               base: str = HISTORY_DEFAULT_BASE) -> str:
    """Deterministic `docs/history-allowlist.json` text for the rows introduced on this branch (G5WR-01, T-04-106).

    M is `git merge-base <head> <base>`; `base` defaults to `origin/main`, the ref a pull request to main
    is compared with, never the possibly stale local `main` branch (G7CR-02). Generation first runs the three history gates strictly (empty
    allowlist) and refuses on any error or note, so only rows that verified against the checked head can
    be listed and nothing can be generated on a squashed history, where listed rows are absent. A row is
    listed only when its cited revision is not an ancestor of M (rows reachable from main stay strict),
    with the per-record pin the gates compare. A listed rights row must also pass the post-squash
    predicate now: the file at the checked head holds the recorded SHA-256 (G7CR-01). In a sanitized public
    checkout with no private review, disposition or frontend receipt record in either the checkout or
    checked commit, only the rights gate is available; it still runs strictly, and the resulting allowlist
    contains rights rows only. Any present or partially checked-out private evidence retains the full
    review, frontend and rights checks. The text has no timestamp, host or absolute path.
    """
    if not isinstance(base, str) or (RIGHTS_REVISION.fullmatch(base) is None and HISTORY_BASE_NAME.fullmatch(base) is None):
        raise _allowlist_refusal("base is not a revision or branch name")
    if _git_exit(repository, ["rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"]) != 0:
        raise _allowlist_refusal(f"base {base} does not resolve to a commit; run `git fetch origin` "
                                 "or pass --base <revision>")
    merge_base = (_git_stdout(repository, ["merge-base", head, base]) or "").strip()
    if RIGHTS_REVISION.fullmatch(merge_base) is None:
        raise _allowlist_refusal(f"base {base} has no merge-base with the checked head")
    notes: list[str] = []
    planning_records = (REVIEW, DISPOSITION, FRONTEND_EVIDENCE)
    tracked_planning_records = {
        relative: _git_exit(repository, ["cat-file", "-e", f"{head}:{relative.as_posix()}"]) == 0
        for relative in planning_records
    }
    missing_tracked_records = [relative.as_posix() for relative, tracked in tracked_planning_records.items()
                               if tracked and not (source_root / relative).is_file()]
    if missing_tracked_records:
        raise _allowlist_refusal("private planning record is missing from the checked-out source")
    has_planning_history = any(tracked_planning_records.values()) or any(
        (source_root / relative).is_file() for relative in planning_records)
    try:
        if has_planning_history:
            load_frontend_evidence(source_root, repository=repository, head=head,
                                   allowlist=HistoryAllowlist.EMPTY, unverifiable=notes)  # type: ignore[attr-defined]
            review_problems = review_provenance_errors(
                source_root, repository, head, allowlist=HistoryAllowlist.EMPTY,
                unverifiable=notes)  # type: ignore[attr-defined]
        else:
            # Sanitized public histories omit all three private evidence records. Unrelated .planning
            # documents may remain public, but any one of these paths makes the full gate apply. The
            # rights rows below still have to prove their bytes.
            review_problems = []
        problems = [*review_problems,
                    *rights_revision_errors(source_root, repository, head,
                                            allowlist=HistoryAllowlist.EMPTY, unverifiable=notes),
                    *fixture_source_identity_errors(source_root, repository, head,
                                                    allowlist=HistoryAllowlist.EMPTY,
                                                    unverifiable=notes)]  # type: ignore[attr-defined]
    except (RuntimeError, OSError, UnicodeError, ValueError) as error:
        raise _allowlist_refusal(str(error)) from error
    if problems or notes:
        raise _allowlist_refusal((problems or notes)[0])

    def introduced(revision: str) -> bool:
        full = (_git_stdout(repository, ["rev-parse", "--verify", "--quiet", f"{revision}^{{commit}}"]) or "").strip()
        if RIGHTS_REVISION.fullmatch(full) is None:
            raise _allowlist_refusal(f"revision {revision[:12]} does not resolve")
        return _git_exit(repository, ["merge-base", "--is-ancestor", full, merge_base]) != 0

    rows: set[tuple[str, str, str, str]] = set()
    if has_planning_history:
        review_text = (source_root / REVIEW).read_text(encoding="utf-8")
        reviewed = _reviewed_revision(review_text)
        if introduced(reviewed):
            rows.add(("reviewed_revision", "04-REVIEW.md", reviewed, _reviewed_revision_pin(reviewed)))
        disposition = (source_root / DISPOSITION).read_text(encoding="utf-8")
        for row in _markdown_table_rows(disposition, "| Finding | Severity | Disposition | Source |"):
            finding_id, _severity, state, source = row
            if state.strip().lower() == "open":
                continue
            for revision in {match for form in REVIEW_REVISION_FORMS for match in form.findall(source)}:
                if introduced(revision):
                    rows.add(("review_citation", finding_id, revision, _disposition_row_pin(disposition, finding_id) or ""))
    receipt_path = source_root / FRONTEND_EVIDENCE
    if receipt_path.is_file():
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if introduced(receipt["source_revision"]):
            rows.add(("frontend_receipt", "source_revision", receipt["source_revision"], _canonical_digest(receipt)))
    inventory = re.findall(r"```json\s*\n(.*?)\n```", (source_root / RIGHTS_INVENTORY).read_text(encoding="utf-8"), re.DOTALL)
    for item in json.loads(inventory[0])["items"]:
        if item["path"].startswith(RIGHTS_EXEMPT_PREFIX):
            continue
        if introduced(item["source_revision"]):
            # G7CR-01: after the squash a listed row is judged by the file at the checked head, so a row
            # whose file changed after its source_revision would pass strictly here and fail on main.
            held = _head_blob(repository, head, item["path"])
            if held is None or hashlib.sha256(held).hexdigest() != item.get("sha256"):
                raise _allowlist_refusal(f"rights row {item['path']} would fail after the squash: "
                                         "the checked head does not hold the recorded SHA-256")
            rows.add(("rights", item["path"], item["source_revision"], _canonical_digest(item)))
    document = {
        "schema": 1, "scope": HISTORY_ALLOWLIST_SCOPE, "base_revision": merge_base,
        "rows": [{"kind": kind, "key": key, "revision": revision, "pin": pin}
                 for kind, key, revision, pin in sorted(rows)],
    }
    return json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def history_allowlist_is_current(source_root: Path, repository: Path, head: str,
                                 base: str = HISTORY_DEFAULT_BASE) -> bool:
    """True only when the tracked allowlist file equals what `history_allowlist_document` produces now."""
    document = history_allowlist_document(source_root, repository, head, base)
    working = _read_regular_source_bytes(source_root, HISTORY_ALLOWLIST.as_posix(),
                                         expected_size=len(document.encode("utf-8")))
    return working == document.encode("utf-8")


def history_allowlist_post_squash_rights_delta(source_root: Path, repository: Path, head: str,
                                               base: str) -> str | None:
    """Reason when every allowlist delta against `base` is a post-squash rights-row rebind (CR-01).

    The tracked file is bound to the checked head first, so an uncommitted or divergent working-tree
    allowlist still raises "differs from the checked head" rather than being tolerated. The base and
    checked-head documents must share schema, scope and base_revision, remove no group, and change only
    `rights` groups. Each changed or added group must carry exactly one head row whose revision equals
    the current rights-inventory item's `source_revision`, whose pin equals that item's canonical digest,
    and whose committed bytes at the checked head hash to the item's `sha256` and, when recorded, have
    the item's `bytes` size. A removed group, a non-rights group, a second row in a group, a changed
    scope or base, a mismatched revision, pin, digest or size returns None; malformed documents raise.
    This is the only tolerated delta: `check` and `write` stay strict.
    """
    load_history_allowlist(source_root, repository=repository, head=head)
    base_bytes = _git_bytes(repository, ["cat-file", "blob", f"{base}:{HISTORY_ALLOWLIST.as_posix()}"])
    if base_bytes is None:
        return None
    head_bytes = _head_blob(repository, head, HISTORY_ALLOWLIST.as_posix())
    if head_bytes is None:
        return None
    base_document = json.loads(base_bytes.decode("utf-8"))
    head_document = json.loads(head_bytes.decode("utf-8"))
    _history_allowlist_from_document(base_document)
    _history_allowlist_from_document(head_document)
    if any(base_document[key] != head_document[key] for key in ("schema", "scope", "base_revision")):
        return None

    def grouped(document: dict[str, Any]) -> dict[tuple[str, str], list[tuple[str, str]]]:
        groups: dict[tuple[str, str], list[tuple[str, str]]] = {}
        for row in document["rows"]:
            groups.setdefault((row["kind"], row["key"]), []).append((row["revision"], row["pin"]))
        return {key: sorted(value) for key, value in groups.items()}

    base_groups, head_groups = grouped(base_document), grouped(head_document)
    if set(base_groups) - set(head_groups):
        return None
    changed = sorted(key for key in head_groups
                     if key not in base_groups or base_groups[key] != head_groups[key])
    if not changed:
        return None
    if any(kind != "rights" for kind, _key in changed):
        return None

    inventory_path = RIGHTS_INVENTORY.as_posix()
    inventory_entry = _head_blob_entry(repository, head, inventory_path)
    if inventory_entry is None:
        return None
    inventory_bytes = _read_regular_source_bytes(
        source_root, inventory_path, expected_size=len(inventory_entry[0]), expected_mode=inventory_entry[1])
    if inventory_bytes is None or inventory_bytes != inventory_entry[0]:
        return None
    blocks = re.findall(r"```json\s*\n(.*?)\n```", inventory_bytes.decode("utf-8"), re.DOTALL)
    if len(blocks) != 1:
        raise RuntimeError("rights inventory must contain one JSON record")
    items = json.loads(blocks[0])["items"]
    if not isinstance(items, list):
        raise RuntimeError("rights inventory JSON is malformed")
    tolerated: list[str] = []
    for _kind, path in changed:
        head_rows = head_groups[(_kind, path)]
        if len(head_rows) != 1:
            return None
        revision, pin = head_rows[0]
        matching = [item for item in items if isinstance(item, dict) and item.get("path") == path]
        if len(matching) != 1:
            return None
        item = matching[0]
        if revision != item.get("source_revision") or pin != _canonical_digest(item):
            return None
        content = _head_blob(repository, head, path)
        if content is None or hashlib.sha256(content).hexdigest() != item.get("sha256"):
            return None
        size = item.get("bytes")
        if size is not None and (type(size) is not int or size < 0 or len(content) != size):
            return None
        tolerated.append(f"rights {path} revision {revision[:12]} matches the current rights inventory item")
    return "; ".join(tolerated)


def history_allowlist_check_applies(source_root: Path, repository: Path, head: str, base: str) -> str | None:
    """Why the pull request freshness check applies, or None when it cannot apply (G7WR-02).

    The check applies whenever `docs/history-allowlist.json` differs from `base` (a failed diff counts as
    a change), and whenever any listed revision is an ancestor of `head` but not of `base`, which holds
    on the pre-ship branch whose history the rows come from, whatever file the pull request touches: a
    disposition row, a receipt, a rights item or a rights file's bytes can each make the shipped
    allowlist stale. Rows already reachable from `base` are public history, not rows this pull request
    introduces, so they do not make the check apply. That covers both post-squash pull requests, where
    the rows are history-absent, and pull requests after a milestone merge commit, where the rows stay
    reachable from the merged base. `check` refuses by design on squashed history and a voided row is
    strict, so `--check-docs` is the gate. No history-independent staleness check is added (G8IN-01):
    after the squash an unrefreshed edit to a listed rights file already fails the tolerated branch's
    digest check, a refreshed row cites a main commit and is evaluated strictly, and an orphaned row is
    inert; the allowlist cannot be edited after the squash because this mode then applies and `check`
    refuses on squashed history. `ci` additionally tolerates post-squash rebinds of `rights` rows
    (CR-01): every changed or added row's revision and pin must match the current rights-inventory item
    and the checked-head bytes must hash to that item's sha256 and, when recorded, match its `bytes`.
    No other delta is tolerated, and `check` and `write` stay strict. A malformed allowlist raises.
    """
    if not isinstance(base, str) or (RIGHTS_REVISION.fullmatch(base) is None and HISTORY_BASE_NAME.fullmatch(base) is None):
        raise RuntimeError("history allowlist base is not a revision or branch name")
    if _git_exit(repository, ["diff", "--quiet", base, head, "--", HISTORY_ALLOWLIST.as_posix()]) != 0:
        return f"{HISTORY_ALLOWLIST.as_posix()} differs from {base}"
    allowlist = load_history_allowlist(source_root, repository=repository, head=head)
    reachable_from_base = _rows_reachable_from(allowlist, repository, base)
    for kind, key, revision in sorted(allowlist.rows):
        if (kind, key, revision) in reachable_from_base:
            continue
        if _revision_relation(repository, revision, head) == "ancestor":
            return f"listed revision {revision[:12]} is in this history"
    return None


def check_docs(source_root: Path, *, repository: Path | None = None, head: str = "HEAD") -> list[str]:
    """Check the player/integrator guides, validation map, and reviews against source/evidence.

    The review provenance of each closure-bearing disposition is ordered strictly after the review round
    that raised the finding and bound to a committed ancestor of `head` (T-04-38, G3WR-05); it proves
    ordering only, not that a review ran at the cited commit. Whenever a repository is available, every
    non-third_party rights row must also cite a resolvable ancestor commit that holds its recorded
    SHA-256 (`rights_revision_errors`, G4WR-04). Without a Git repository and without tracked frontend evidence there is nothing to
    bind to, so only the repository-free checks run; tracked evidence without a repository fails closed.

    Returns the tolerated items: one note per listed pre-ship row of `docs/history-allowlist.json`
    whose cited revision is history-absent (G5WR-01); empty on full history or with no allowlist.
    """
    binding = repository
    if binding is None and (source_root / ".git").exists():
        binding = source_root
    allowlist = (load_history_allowlist(source_root, repository=binding, head=head)
                 if binding is not None else load_history_allowlist(source_root))
    notes: list[str] = []
    if binding is not None:
        # G7IN-01: a base_revision missing from this repository (for example a shallow clone) is
        # reported before the frontend gate turns the emptied allowlist into a less specific error;
        # every other anchor problem keeps its place after the crosswalk check below.
        anchor_problems = history_allowlist_anchor_errors(allowlist, binding, head)
        if anchor_problems and anchor_problems[0] == HISTORY_ALLOWLIST_BASE_MISSING:
            raise RuntimeError(anchor_problems[0])
    evidence = load_frontend_evidence(source_root, repository=binding, head=head,
                                      allowlist=allowlist, unverifiable=notes)
    if (source_root / "CMakeLists.txt").is_file():
        check_player_docs(source_root)
    guide = (source_root / GUIDE).read_text(encoding="utf-8")
    validation = (source_root / VALIDATION).read_text(encoding="utf-8")
    # Frontend status is generated from structured evidence. Prose outside the
    # block may not carry requirement IDs, revision-like hex or status words;
    # other prose is not a qualification claim and is not machine-checked.
    try:
        private_paths.scan_public(guide, (ROOT, OUTPUT))
    except private_paths.PrivatePathError as error:
        raise RuntimeError("integrator documentation contains a private absolute path") from error
    claims = guide_claims_outside_block(guide)
    if claims:
        raise RuntimeError(f"integrator documentation makes a status claim outside the generated block: {claims[0]}")
    if guide.count(STATUS_BEGIN) != 1 or frontend_status_block(evidence) not in guide:
        raise RuntimeError("integrator documentation frontend status block does not match the tracked evidence")
    required = (
        "python3 tools/verify_playable.py --retroarch /Applications/RetroArch.app --clean",
        "public-playable.bin", "RetroArch", "macOS", "unsupported", "unknown",
        "complete committed Git snapshot", "inventory SHA-256", "dirty and untracked checkout files",
        YMFM_REVISION, Z80_REVISION,
    )
    missing = [term for term in required if term not in guide]
    if missing:
        raise RuntimeError(f"integrator documentation omits: {', '.join(missing)}")

    crosswalk_problems = crosswalk_errors(source_root, validation)
    if crosswalk_problems:
        raise RuntimeError(crosswalk_problems[0])
    provenance_repository = repository
    if provenance_repository is None and (source_root / ".git").exists():
        provenance_repository = source_root
    if provenance_repository is not None:
        anchor_problems = history_allowlist_anchor_errors(allowlist, provenance_repository, head)
        if anchor_problems:
            raise RuntimeError(anchor_problems[0])
        provenance_problems = review_provenance_errors(source_root, provenance_repository, head,
                                                       allowlist=allowlist, unverifiable=notes)
        if provenance_problems:
            raise RuntimeError(provenance_problems[0])
        rights_problems = rights_revision_errors(source_root, provenance_repository, head,
                                                 allowlist=allowlist, unverifiable=notes)
        if rights_problems:
            raise RuntimeError(rights_problems[0])
        source_identity_problems = fixture_source_identity_errors(
            source_root, provenance_repository, head, allowlist=allowlist, unverifiable=notes)
        if source_identity_problems:
            raise RuntimeError(source_identity_problems[0])

    task_rows = _markdown_table_rows(
        validation,
        "| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |",
    )
    frontend_rows = [
        row for row in task_rows
        if len(row) == 10 and row[0] == "04-15 T2" and row[1] == "04-15"
    ]
    if len(frontend_rows) != 1:
        raise RuntimeError("HOST-02 and frontend QUAL-03 must remain Pending/unknown in the current validation map")
    requirement_ids = {item.strip() for item in frontend_rows[0][3].split(",")}
    frontend_status = frontend_rows[0][9]
    if re.search(r"\b(TBD|planned)\b", frontend_status, re.IGNORECASE):
        raise RuntimeError("unfinished placeholder in current frontend status")
    if not {"HOST-02", "QUAL-03"}.issubset(requirement_ids) or frontend_status != frontend_row_status(evidence):
        raise RuntimeError("HOST-02 and frontend QUAL-03 status in the validation map does not match the tracked evidence")
    runpy.run_path(str(source_root / "tests/consumers/test_playable_install.py"))["validate_sound_recipe"](source_root)
    return notes


def _tool_record(name: str) -> dict[str, str]:
    executable = shutil.which(name, path=clean_environment().get("PATH", ""))
    if not executable:
        return {"status": "unknown", "name": name, "path_basename": "unknown", "sha256": "unknown"}
    resolved = Path(executable).resolve()
    return {"status": "identified", "name": name, "path_basename": resolved.name,
            "sha256": sha256(resolved) if resolved.is_file() else "unknown"}


def _artifact_file(path: Path, output_root: Path) -> dict[str, object]:
    if not path.is_file():
        return {"status": "unknown", "path": path.relative_to(output_root).as_posix() if path.is_relative_to(output_root) else "external"}
    return {"status": "identified", "path": path.relative_to(output_root).as_posix() if path.is_relative_to(output_root) else "external",
            "bytes": path.stat().st_size, "sha256": sha256(path)}


def _artifact_tree(path: Path, output_root: Path) -> dict[str, object]:
    if not path.is_dir():
        return {"status": "unknown", "path": path.relative_to(output_root).as_posix() if path.is_relative_to(output_root) else "external"}
    # CMakeFiles holds build internals whose object directory names embed the
    # absolute source path; they are byproducts, not installed artifacts.
    rows = tuple(row for row in inventory_tree(path) if "CMakeFiles" not in row["path"].split("/"))
    return {"status": "identified", "path": path.relative_to(output_root).as_posix(),
            "inventory_schema": INVENTORY_SCHEMA, "inventory_sha256": inventory_digest(rows), "entries": rows}


def _write_receipt(receipt: dict[str, Any]) -> str:
    source_snapshot = receipt.get("identity", {}).get("source_snapshot", {})
    if source_snapshot.get("status") == "pass":
        validate_snapshot_record(source_snapshot)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    temporary_path = OUTPUT / "receipt.json.tmp"
    receipt_path = OUTPUT / "receipt.json"
    def sanitize(value: Any) -> Any:
        if isinstance(value, str):
            return redact(value)
        if isinstance(value, list):
            return [sanitize(item) for item in value]
        if isinstance(value, tuple):
            return [sanitize(item) for item in value]
        if isinstance(value, dict):
            # Keys are identities (lane names), never paths. They are not
            # rewritten: a key holding a private root must fail the key scan
            # below closed instead of silently renaming an identity.
            return {key: sanitize(item) for key, item in value.items()}
        return value

    safe_receipt = sanitize(receipt)
    text = json.dumps(safe_receipt, indent=2, sort_keys=True) + "\n"
    summary = json.dumps({
        "status": safe_receipt["status"], "receipt": "build/playable-qualification/receipt.json",
        "qualification_scope": safe_receipt.get("qualification_scope", "frontend-integration"),
        "fixture_sha256": safe_receipt.get("fixture", {}).get("sha256", "unknown"),
        "retroarch_status": safe_receipt.get("retroarch_smoke", {}).get("status", "unknown"),
        "reason": safe_receipt.get("reason", ""),
    }, sort_keys=True)
    try:
        private_paths.scan_public_value(safe_receipt, (ROOT, OUTPUT))
        private_paths.scan_public_value(json.loads(summary), (ROOT, OUTPUT))
    except private_paths.PrivatePathError:
        # Fail closed: record only the reason, never the surviving value.
        safe_receipt = {"status": "fail", "reason": "private-path-survived"}
        text = json.dumps(safe_receipt, indent=2, sort_keys=True) + "\n"
        summary = json.dumps({"status": "fail", "receipt": "build/playable-qualification/receipt.json",
                              "fixture_sha256": "unknown", "retroarch_status": "unknown",
                              "reason": "private-path-survived"}, sort_keys=True)
    temporary_path.write_text(text, encoding="utf-8")
    temporary_path.replace(receipt_path)
    print(summary)
    return str(safe_receipt["status"])


def _write_minimal_fail_receipt(token: str) -> None:
    """Write a path-free fail receipt for a setup or receipt error (T-04-11); report a failed write by token only."""
    leading = token.split(":", 1)[0]
    try:
        _write_receipt({
            "schema": "glueyneo.playable-qualification/v1", "status": "fail", "reason": token,
            "identity": {"source_snapshot": {"status": "fail", "reason": leading}},
            "lanes": {}, "retroarch_smoke": {"status": "unknown", "reason": leading},
            "unsupported_configurations": ["non-macOS", "architectures other than this host", "unlisted compilers and SDKs"],
        })
    except Exception:
        emit_error("receipt: ", "receipt-write-failed")


def entry() -> int:
    """Script entry guard (T-04-11): no uncaught error or interrupt prints a traceback or private path."""
    try:
        return main()
    except KeyboardInterrupt:
        emit_error("verify_playable: ", "interrupted")
        return 130
    except Exception as error:
        emit_error("verify_playable: ", f"internal-error: {type(error).__name__}")
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retroarch", type=Path)
    parser.add_argument("--clean", action="store_true", help="qualify a fresh committed-source snapshot and fresh build/install directories")
    parser.add_argument("--headless", action="store_true",
                        help="check public core/packages from committed source without launching RetroArch; no device evidence")
    parser.add_argument("--check-docs", action="store_true")
    parser.add_argument("--record-frontend-evidence", action="store_true",
                        help="write the public-safe summary of a passing receipt to the tracked Phase 04 evidence file")
    parser.add_argument("--history-allowlist", choices=("write", "check", "ci"),
                        help="write or freshness-check docs/history-allowlist.json for this milestone branch "
                             "(G5WR-01); `ci` runs `check` whenever it applies to the pull request (G7WR-02), "
                             "tolerating post-squash rights-row rebinds that match the current inventory item "
                             "(CR-01) and no other delta")
    parser.add_argument("--base", default=None,
                        help=f"revision or branch the allowlist excludes (default {HISTORY_DEFAULT_BASE}, which must be "
                             "fetched); only with --history-allowlist")
    args = parser.parse_args()
    if args.headless and (not args.clean or args.retroarch is not None or args.record_frontend_evidence):
        parser.error("--headless requires --clean and cannot acquire or publish frontend evidence")
    if args.base is not None and args.history_allowlist is None:
        parser.error("--base is only accepted with --history-allowlist")
    if args.history_allowlist is not None:
        if args.retroarch is not None or args.clean or args.check_docs or args.record_frontend_evidence:
            parser.error("--history-allowlist cannot be combined with --retroarch, --clean, "
                         "--check-docs or --record-frontend-evidence")
        if args.history_allowlist == "ci" and args.base is None:
            parser.error("--history-allowlist ci requires --base <pull request base>")
        base = args.base if args.base is not None else HISTORY_DEFAULT_BASE
        try:
            if args.history_allowlist == "ci":
                reason = history_allowlist_check_applies(ROOT, ROOT, "HEAD", base)
                if reason is None:
                    print(f"History allowlist check does not apply: {HISTORY_ALLOWLIST.as_posix()} is unchanged "
                          "and none of its rows is new in this history.")
                    return 0
                print(f"History allowlist check applies: {reason}.")
                generation_error: Exception | None = None
                try:
                    current = history_allowlist_is_current(ROOT, ROOT, "HEAD", base)
                except (RuntimeError, OSError, UnicodeError, ValueError) as error:
                    current = False
                    generation_error = error
                if current:
                    print(f"History allowlist is current ({len(load_history_allowlist(ROOT).rows)} rows).")
                    return 0
                tolerated = history_allowlist_post_squash_rights_delta(ROOT, ROOT, "HEAD", base)
                if tolerated is not None:
                    print(f"History allowlist post-squash rights-row edit tolerated: {tolerated}.")
                    return 0
                if generation_error is not None:
                    raise generation_error
            if args.history_allowlist == "write":
                text = history_allowlist_document(ROOT, ROOT, "HEAD", base)
                target = ROOT / HISTORY_ALLOWLIST
                target.parent.mkdir(parents=True, exist_ok=True)
                temporary_target = target.with_name(target.name + ".tmp")
                temporary_target.write_text(text, encoding="utf-8")
                temporary_target.replace(target)
                print(f"Wrote {HISTORY_ALLOWLIST.as_posix()} ({len(json.loads(text)['rows'])} rows).")
                return 0
            if history_allowlist_is_current(ROOT, ROOT, "HEAD", base):
                print(f"History allowlist is current ({len(load_history_allowlist(ROOT).rows)} rows).")
                return 0
            message = "history allowlist is stale or missing; run --history-allowlist write"
            stale = history_allowlist_stale(ROOT)
            if stale:
                message += "; stale rows: " + ", ".join(stale)
            emit_error("", message)
            return 1
        except (RuntimeError, OSError, UnicodeError, ValueError) as error:
            emit_error("", error)
            return 1
        except Exception as error:  # Never let a traceback carry an unscanned path.
            emit_error("", type(error).__name__)
            return 1
    if args.record_frontend_evidence:
        prefix = "frontend evidence not recorded: "
        try:
            receipt = json.loads((OUTPUT / "receipt.json").read_text(encoding="utf-8"))
            summary = frontend_evidence_summary(receipt)
            write_frontend_records(ROOT, summary)
        except (RuntimeError, OSError, UnicodeError, ValueError) as error:
            emit_error(prefix, error)
            return 1
        except Exception as error:  # Never let a traceback carry an unscanned path.
            emit_error(prefix, type(error).__name__)
            return 1
        print(f"Recorded frontend evidence for {summary['source_revision']}.")
        return 0
    if args.check_docs and not args.clean:
        try:
            notes = check_docs(ROOT)
        except (RuntimeError, OSError, UnicodeError, ValueError) as error:
            emit_error("", error)
            return 1
        except Exception as error:  # Never let a traceback carry an unscanned path.
            emit_error("", type(error).__name__)
            return 1
        for note in notes:
            print(f"unverifiable-history: {note}")
        print("Phase 04 documentation gate passed.")
        return 0
    if args.retroarch is None and not args.headless:
        parser.error("--retroarch is required unless --check-docs is used without --clean")
    try:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix="clean-", dir=OUTPUT))
    except Exception as error:  # T-04-11: setup failures are typed tokens, never tracebacks.
        token = f"setup-error: {type(error).__name__}"
        emit_error("qualification: ", token)
        try:
            output_exists = OUTPUT.is_dir()
        except OSError:
            output_exists = False
        if output_exists:
            _write_minimal_fail_receipt(token)
        return 1
    snapshot: SourceSnapshot | None = None
    runner: Runner | None = None
    source_root = work / "source"
    identity: dict[str, Any] = {
        "source_revision": "unknown", "source_snapshot": {"status": "unknown"},
        "os": platform.platform(), "architecture": platform.machine(),
        "python": platform.python_version(), "fixture_sha256_expected": FIXTURE_SHA256,
        "ymfm_candidate_revision": YMFM_REVISION, "z80_candidate_revision": Z80_REVISION,
    }
    status = "fail"
    reason = "qualification did not start"
    fixture_static = Path()
    fixture_shared = Path()
    static_core = Path()
    shared_core = Path()
    prefixes: dict[str, Path] = {}
    report_path = work / "ym2610-admission.json"
    try:
        if not args.clean:
            raise RuntimeError("--clean is required for qualification")
        snapshot = create_snapshot(ROOT, "HEAD", source_root)
        archived_runner = source_root / "tools/verify_playable.py"
        executing_runner_sha = sha256(Path(__file__).resolve())
        archived_runner_sha = sha256(archived_runner) if archived_runner.is_file() else "unknown"
        runner_matches = archived_runner_sha == executing_runner_sha
        identity["runner_source"] = {
            "status": "pass" if runner_matches else "fail",
            "executing_sha256": executing_runner_sha,
            "archived_sha256": archived_runner_sha,
        }
        if not runner_matches:
            raise SnapshotError("runner-source-mismatch", "executing qualification runner differs from the committed archive")
        verify_snapshot(snapshot)
        identity["source_revision"] = snapshot.commit
        identity["source_snapshot"] = snapshot_record(snapshot)
        validate_snapshot_record(identity["source_snapshot"], repository=ROOT)
        source_root = snapshot.root
        runner = Runner(work, source_root, snapshot)
        environment = clean_environment()
        identity["toolchain"] = {
            "python": {"version": platform.python_version(), "path_basename": Path(sys.executable).name,
                       "sha256": sha256(Path(sys.executable).resolve())},
            "cmake": _tool_record("cmake"), "ninja": _tool_record("ninja"),
        }
        cmake_version = subprocess.run(["cmake", "--version"], cwd=source_root, env=environment,
                                       text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                       check=False, timeout=30)
        ninja_version = subprocess.run(["ninja", "--version"], cwd=source_root, env=environment,
                                       text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                       check=False, timeout=30)
        identity["cmake"] = cmake_version.stdout.splitlines()[0] if cmake_version.returncode == 0 and cmake_version.stdout else "unknown"
        identity["ninja"] = ninja_version.stdout.strip() if ninja_version.returncode == 0 else "unknown"
        identity["retroarch"] = (frontend_identity(args.retroarch.resolve()) if not args.headless else
                                 {"status": "not-run", "reason": "explicit public-core headless mode"})
        if sys.platform == "darwin" and shutil.which("xcrun", path=environment.get("PATH", "")):
            sdk = subprocess.run(["xcrun", "--show-sdk-version"], cwd=source_root, env=environment,
                                 text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 check=False, timeout=30)
            identity["macos_sdk"] = sdk.stdout.strip() if sdk.returncode == 0 else "unknown"
        else:
            identity["macos_sdk"] = "unsupported on this host"

        static_core = work / "static-install/lib/libretro/glueyneo_libretro.dylib"
        shared_core = work / "shared-install/lib/libretro/glueyneo_libretro.dylib"
        build_roots: dict[str, Path] = {}
        for variant, shared in (("static", "OFF"), ("shared", "ON")):
            build = work / f"{variant}-build"
            prefix = work / f"{variant}-install"
            build_roots[variant] = build
            prefixes[variant] = prefix
            runner.command(f"{variant}-configure", [
                "cmake", "-S", str(source_root), "-B", str(build), "-G", "Ninja",
                "-DCMAKE_BUILD_TYPE=Debug", f"-DCMAKE_INSTALL_PREFIX={prefix}",
                f"-DBUILD_SHARED_LIBS={shared}",
                "-DBUILD_TESTING=ON", "-DGLUEYNEO_BUILD_TESTS=ON",
                "-DGLUEYNEO_CPU_EXPERIMENT=OFF", "-DGLUEYNEO_OWNED_CPU_EXPERIMENT=OFF",
                "-DCMAKE_FIND_USE_PACKAGE_REGISTRY=OFF", "-DCMAKE_EXPORT_NO_PACKAGE_REGISTRY=ON",
            ])
            runner.command(f"{variant}-build", ["cmake", "--build", str(build), "--parallel", "2"], timeout=1200)
            runner.command(f"{variant}-install", ["cmake", "--install", str(build)])
            candidate = build / "public-playable.bin"
            if not candidate.is_file() or sha256(candidate) != FIXTURE_SHA256:
                raise RuntimeError(f"{variant} generated fixture identity mismatch")
            if variant == "shared":
                fixture_shared = candidate
                shared_cache = build / "CMakeCache.txt"
            else:
                fixture_static = candidate
            run_consumer(runner, source_root, prefix, candidate,
                         prefix / "lib/libretro/glueyneo_libretro.dylib", variant)

        identity["build"] = cache_identity(shared_cache)
        if sha256(fixture_static) != sha256(fixture_shared):
            raise RuntimeError("static and shared builds generated different public fixture bytes")
        runner.command("full-sdk-ctest", [
            "ctest", "--test-dir", str(build_roots["shared"]), "--verbose",
            "--output-on-failure", "--no-tests=error", "--parallel", "2",
        ], timeout=1200)
        runner.command("z80-source", [sys.executable, str(source_root / "tests/chips/check_z80_source.py")])
        runner.command("ym2610-source", [sys.executable, str(source_root / "tests/chips/check_ym2610.py"), "source"])
        # The pinned candidate helper expects ROOT/build/sdk-debug and ROOT/build/ym2610-admission;
        # route that legacy location to ignored output and remove the temporary link after the lane.
        candidate_build_overlay = work / "candidate-generated-build"
        candidate_binary = candidate_build_overlay / "sdk-debug/ym2610_admission_test"
        candidate_binary.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(build_roots["shared"] / "ym2610_admission_test", candidate_binary)
        runner.command("ym2610-installed-linkages", [
            sys.executable, str(source_root / "tests/chips/check_ym2610.py"), "link",
            "--both-linkages", "--report", str(report_path),
        ], timeout=1200, source_build_overlay=candidate_build_overlay)
        candidate_report = json.loads(report_path.read_text(encoding="utf-8"))
        candidate_report["build"]["glueyneo_revision"] = snapshot.commit
        candidate_report["build"]["source_snapshot"] = {
            "inventory_sha256": snapshot.digest,
            "archive_sha256": snapshot.archive_sha256,
        }
        for linkage, result in candidate_report.get("linkages", {}).items():
            result["source_revision"] = snapshot.commit
            candidate_report["gates"][f"installed_{linkage}_c_consumer"]["evidence"] = (
                f"{work.relative_to(OUTPUT).as_posix()}/installed/{linkage}"
            )
        report_path.write_text(json.dumps(candidate_report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        verify_snapshot(snapshot)
        status, reason = "pass", ""
    except (RuntimeError, OSError, SnapshotError) as error:
        status = "fail"
        reason = getattr(error, "reason", "qualification-failed")
        if not isinstance(error, SnapshotError):
            reason = _public_reason(str(error))
    except Exception as error:  # Fail closed while still retaining an inspectable receipt.
        status = "fail"
        reason = f"qualification-internal-error: {type(error).__name__}: {_public_reason(str(error))}"

    # T-04-11 / G2CR-02: no traceback or exception message text leaves the receipt section;
    # only the exception type name is printed and recorded.
    try:
        receipt: dict[str, object] = {
            "schema": "glueyneo.playable-qualification/v1",
            "qualification_scope": "public-core-headless" if args.headless else "frontend-integration",
            "status": status,
            "identity": identity,
            "lanes": runner.lanes if runner is not None else {},
            "fixture": {"status": "pass" if fixture_shared.is_file() and sha256(fixture_shared) == FIXTURE_SHA256 else "unknown",
                        "sha256": sha256(fixture_shared) if fixture_shared.is_file() else "unknown"},
            "retroarch_smoke": {"status": "unknown", "reason": "not run"},
            "artifacts": {
                "static_fixture": _artifact_file(fixture_static, OUTPUT),
                "shared_fixture": _artifact_file(fixture_shared, OUTPUT),
                "static_core": _artifact_file(static_core, OUTPUT),
                "shared_core": _artifact_file(shared_core, OUTPUT),
                "static_install": _artifact_tree(prefixes["static"], OUTPUT) if "static" in prefixes else {"status": "unknown"},
                "shared_install": _artifact_tree(prefixes["shared"], OUTPUT) if "shared" in prefixes else {"status": "unknown"},
                "ym2610_candidate_report": _artifact_file(report_path, OUTPUT),
                "ym2610_candidate_builds": _artifact_tree(work / "installed", OUTPUT),
                "ym2610_direct_test": _artifact_file(work / "candidate-generated-build/sdk-debug/ym2610_admission_test", OUTPUT),
            },
            "unsupported_configurations": ["non-macOS", "architectures other than this host", "unlisted compilers and SDKs"],
        }
        if snapshot is None:
            receipt["identity"]["source_snapshot"] = {"status": "fail", "reason": reason}  # type: ignore[index]
        if runner is None:
            receipt["lanes"] = {}
        if args.headless:
            receipt["retroarch_smoke"] = {"status": "not-run", "reason": "explicit public-core headless mode; no device evidence"}
        elif snapshot is not None and runner is not None and shared_core.is_file() and fixture_shared.is_file():
            try:
                smoke_record, lane_failure = run_frontend_smoke_lane(
                    runner, source_root, args.retroarch.resolve(), shared_core, fixture_shared)
                receipt["retroarch_smoke"] = smoke_record
                if lane_failure is not None:
                    status = "fail"
                    reason = reason or lane_failure
            except Exception as error:
                lane_reason = getattr(error, "reason", "smoke-lane-error")
                receipt["retroarch_smoke"] = {"status": "unknown", "stage": "source-integrity" if isinstance(error, SnapshotError) else "frontend", "reason": lane_reason}
                status = "fail"
                reason = reason or lane_reason
        else:
            receipt["retroarch_smoke"] = {"status": "unknown", "reason": "clean installed core or fixture unavailable"}
            status = "fail"
            reason = reason or "actual RetroArch lane could not run"
        if args.check_docs:
            try:
                if snapshot is None:
                    raise SnapshotError("documentation-snapshot-unavailable", "documentation cannot be checked without a source snapshot")
                verify_snapshot(snapshot)
                check_docs(source_root, repository=ROOT, head=snapshot.commit)
                verify_snapshot(snapshot)
                receipt["documentation"] = {"status": "pass"}
            except RuntimeError as error:
                documentation_reason = _public_reason(str(error))
                receipt["documentation"] = {"status": "fail", "reason": documentation_reason}
                status = "fail"
                reason = reason or documentation_reason
            except Exception as error:  # Never let a traceback or message carry an unscanned path.
                documentation_reason = f"documentation-check-error: {type(error).__name__}"
                receipt["documentation"] = {"status": "fail", "reason": documentation_reason}
                status = "fail"
                reason = reason or documentation_reason
        if snapshot is not None:
            try:
                verify_snapshot(snapshot)
                validate_snapshot_record(receipt["identity"]["source_snapshot"], repository=ROOT)  # type: ignore[index]
            except SnapshotError as error:
                receipt["identity"]["source_snapshot"]["status"] = "fail"  # type: ignore[index]
                receipt["identity"]["source_snapshot"]["reason"] = error.reason  # type: ignore[index]
                status = "fail"
                reason = reason or error.reason
        if receipt["identity"]["source_snapshot"].get("status") == "pass":  # type: ignore[index]
            try:
                validate_snapshot_record(receipt["identity"]["source_snapshot"])  # type: ignore[index]
            except SnapshotError as error:
                receipt["identity"]["source_snapshot"]["status"] = "fail"  # type: ignore[index]
                receipt["identity"]["source_snapshot"]["reason"] = error.reason  # type: ignore[index]
                status = "fail"
                reason = reason or error.reason
        receipt["status"] = status
        receipt["reason"] = reason
        receipt["output"] = {"run_directory": work.relative_to(OUTPUT).as_posix()}
        if runner is not None:
            receipt["lanes"] = runner.lanes
        return 0 if _write_receipt(receipt) == "pass" else 1
    except Exception as error:
        token = f"receipt-error: {type(error).__name__}"
        emit_error("receipt: ", token)
        _write_minimal_fail_receipt(token)
        return 1


if __name__ == "__main__":
    raise SystemExit(entry())
