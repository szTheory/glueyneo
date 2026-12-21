#!/usr/bin/env python3
"""Create deterministic offline source and installed SDK release archives."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile


VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z]+(?:[.-][0-9A-Za-z]+)*)?(?:\+[0-9A-Za-z]+(?:[.-][0-9A-Za-z]+)*)?$")
SOURCE_PATHS = (
    ".release-please-manifest.json",
    "CMakeLists.txt",
    "CMakePresets.json",
    "LICENSE",
    "README.md",
    "cmake",
    "corpus/baseline",
    "corpus/coverage",
    "corpus/generated",
    "corpus/inventory",
    "corpus/manifests",
    "corpus/schema",
    "docs",
    "examples",
    "experiments/owned_cpu",
    "fixtures/diagnostic",
    "include",
    "src",
    "tests",
    "third_party/unity",
    "third_party/libretro",
    "third_party/zlib",
    "third_party/chips",
    "third_party/ymfm",
    "tools/diagnostic",
    "tools/release_manifest.py",
    "tools/release_state.py",
    "tools/mvs",
    "tools/public_content.py",
    "tools/sdk_evidence.py",
    "tools/verify_sdk.py",
)
MAX_MEMBERS = 50_000
MAX_MEMBER_BYTES = 128 * 1024 * 1024
MAX_ARCHIVE_BYTES = 512 * 1024 * 1024
# The single packaged-example mapping. Each key is the archive filename and
# each value is the repository-relative source. Adding a second copy of a
# shipped example would make the archive drift from its tested source.
SDK_EXAMPLE_SOURCES = {
    ".release-please-manifest.json": ".release-please-manifest.json",
    "CMakeLists.txt": "tests/consumers/CMakeLists.txt",
    "header.cpp": "tests/consumers/header.cpp",
    "diagnostic.c": "examples/diagnostic.c",
    "continuation.c": "examples/continuation.c",
    "persistence.c": "examples/persistence.c",
    "persistence_host.c": "examples/persistence_host.c",
    "persistence_host.h": "examples/persistence_host.h",
    "sound_consumer.c": "tests/consumers/sound_consumer.c",
    "public_sound_guest.c": "tests/fixture/public_sound_guest.c",
    "public_persistence_guest.c": "tests/fixture/public_persistence_guest.c",
    "public_save_guest.c": "tests/fixture/public_save_guest.c",
    "libfuturo_consumer.c": "tests/consumers/libfuturo_consumer.c",
}

# The single packaged-guide mapping. Each entry is a repository-relative path
# under docs/; the archive stages the same basename into its docs/ directory.
# The libfuturo documents are included so the pointers from testing.md and
# sdk-examples.md resolve inside the SDK archive.
SDK_GUIDE_DOCUMENTS = (
    "sdk-examples.md", "native-state.md", "native-save.md",
    "frontend-continuation.md", "testing.md", "ownership-and-errors.md",
    "libfuturo-integration.md", "libfuturo-handoff.md",
    "libfuturo-profile.md", "libfuturo-extension-proposal.md",
)


class ReleaseError(RuntimeError):
    """A release artifact failed a named integrity or build check."""


def canonical_json(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode()


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run(argv: list[str], *, cwd: Path, timeout: int = 300) -> str:
    try:
        result = subprocess.run(
            argv, cwd=cwd, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=timeout, check=False,
            env={key: value for key, value in os.environ.items()
                 if key not in {"CFLAGS", "CXXFLAGS", "CPPFLAGS", "LDFLAGS",
                                "CMAKE_PREFIX_PATH", "CMAKE_MODULE_PATH",
                                "CMAKE_TOOLCHAIN_FILE", "CMAKE_PROJECT_INCLUDE",
                                "CMAKE_PROJECT_INCLUDE_BEFORE", "CMAKE_GENERATOR"}},
        )
    except subprocess.TimeoutExpired as error:
        raise ReleaseError(f"Timed out running {' '.join(argv)}") from error
    if result.returncode:
        raise ReleaseError(f"Command failed ({result.returncode}): {' '.join(argv)}\n{result.stdout[-12000:]}")
    return result.stdout


def generated_compiler_identity(build: Path) -> dict[str, str]:
    """Read the configured compiler identity from CMake's generated compiler files."""
    compiler_files = sorted((build / "CMakeFiles").glob("*/CMakeCCompiler.cmake"))
    identities: set[tuple[str, str, str]] = set()
    for compiler_file in compiler_files:
        try:
            data = compiler_file.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue

        values: dict[str, str] = {}
        for name in ("CMAKE_C_COMPILER", "CMAKE_C_COMPILER_ID", "CMAKE_C_COMPILER_VERSION"):
            match = re.search(rf'^set\({name} "([^"\r\n]*)"\)$', data, re.MULTILINE)
            if match is None:
                break
            values[name] = match.group(1)
        if len(values) != 3 or not all(values.values()):
            continue
        identities.add((values["CMAKE_C_COMPILER"], values["CMAKE_C_COMPILER_ID"],
                        values["CMAKE_C_COMPILER_VERSION"]))

    if len(identities) != 1:
        raise ReleaseError("generated build does not provide a unique compiler identity")
    compiler_path, compiler_id, compiler_version = next(iter(identities))
    compiler_basename = compiler_path.replace("\\", "/").rsplit("/", 1)[-1]
    if not compiler_basename:
        raise ReleaseError("generated build does not provide a compiler identity")
    return {"path_basename": compiler_basename, "id": compiler_id, "version": compiler_version}


def manifest_version(raw: bytes) -> str:
    def reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ReleaseError("release-please manifest contains a duplicate key")
            result[key] = value
        return result

    try:
        value = json.loads(raw, object_pairs_hook=reject_duplicate_keys)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ReleaseError("release-please manifest is not valid UTF-8 JSON") from error
    if not isinstance(value, dict) or set(value) != {"."} or not isinstance(value["."], str):
        raise ReleaseError("release-please manifest must contain only the root package key '.'")
    if not VERSION_RE.fullmatch(value["."]):
        raise ReleaseError("release-please manifest root version is malformed")
    return value["."]


def validate_members(archive: Path) -> list[tarfile.TarInfo]:
    try:
        if archive.stat().st_size > MAX_ARCHIVE_BYTES:
            raise ReleaseError("compressed archive exceeds the input size limit")
    except OSError as error:
        raise ReleaseError(f"archive cannot be read: {archive.name}") from error
    try:
        with tarfile.open(archive, "r:gz") as stream:
            members = stream.getmembers()
    except (OSError, tarfile.TarError) as error:
        raise ReleaseError(f"archive cannot be read as gzip tar: {archive.name}") from error
    if len(members) == 0 or len(members) > MAX_MEMBERS:
        raise ReleaseError("archive member count is empty or exceeds the limit")
    names: set[str] = set()
    total = 0
    for member in members:
        name = member.name
        path = PurePosixPath(name)
        if (not name or "\\" in name or "\x00" in name or path.is_absolute()
                or any(part in {"", ".", ".."} for part in name.split("/"))
                or re.match(r"^[A-Za-z]:", name)):
            raise ReleaseError(f"unsafe archive member path: {name!r}")
        if name in names:
            raise ReleaseError(f"duplicate archive member: {name!r}")
        names.add(name)
        if member.isdir():
            continue
        if not member.isfile():
            raise ReleaseError(f"archive member is not a regular file or directory: {name!r}")
        if member.size < 0 or member.size > MAX_MEMBER_BYTES:
            raise ReleaseError(f"archive member exceeds the per-file size limit: {name!r}")
        total += member.size
        if total > MAX_ARCHIVE_BYTES:
            raise ReleaseError("archive exceeds the total uncompressed size limit")
    return members


def safe_extract(archive: Path, destination: Path) -> list[tarfile.TarInfo]:
    members = validate_members(archive)
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    with tarfile.open(archive, "r:gz") as stream:
        for member in members:
            output = destination.joinpath(*PurePosixPath(member.name).parts)
            if output.resolve().parent != root and root not in output.resolve().parents:
                raise ReleaseError(f"archive member escapes extraction root: {member.name!r}")
            if member.isdir():
                output.mkdir(parents=True, exist_ok=True)
                continue
            output.parent.mkdir(parents=True, exist_ok=True)
            source = stream.extractfile(member)
            if source is None:
                raise ReleaseError(f"archive member has no file body: {member.name!r}")
            with source, output.open("xb") as target:
                copied = 0
                while block := source.read(1024 * 1024):
                    copied += len(block)
                    if copied > member.size or copied > MAX_MEMBER_BYTES:
                        raise ReleaseError(f"archive member body exceeds its declared size: {member.name!r}")
                    target.write(block)
                if copied != member.size:
                    raise ReleaseError(f"archive member body is truncated: {member.name!r}")
            output.chmod(0o755 if member.mode & 0o111 else 0o644)
    return members


def write_archive(directory: Path, archive: Path, prefix: str) -> None:
    archive.parent.mkdir(parents=True, exist_ok=True)
    with archive.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as zipped:
        with tarfile.open(fileobj=zipped, mode="w", format=tarfile.PAX_FORMAT) as tar:
            for path in sorted(directory.rglob("*"), key=lambda item: item.as_posix()):
                relative = path.relative_to(directory).as_posix()
                archive_name = f"{prefix.rstrip('/')}/{relative}" if prefix else relative
                info = tarfile.TarInfo(archive_name)
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mtime = 0
                if path.is_symlink():
                    raise ReleaseError(f"release trees cannot contain links: {relative}")
                if path.is_dir():
                    info.type = tarfile.DIRTYPE
                    info.mode = 0o755
                    info.size = 0
                    tar.addfile(info)
                elif path.is_file():
                    info.type = tarfile.REGTYPE
                    info.mode = 0o755 if path.stat().st_mode & 0o111 else 0o644
                    info.size = path.stat().st_size
                    with path.open("rb") as body:
                        tar.addfile(info, body)
                else:
                    raise ReleaseError(f"release tree contains an unsupported file: {relative}")


def write_digest(archive: Path) -> None:
    archive.with_suffix(archive.suffix + ".sha256").write_text(
        f"{sha256_file(archive)}  {archive.name}\n", encoding="ascii"
    )


def write_release_manifest(directory: Path, commit: str, version: str, repo: Path = Path.cwd()) -> Path:
    """Create a canonical manifest for every versioned release asset."""
    resolved, committed_version = read_commit(repo, commit)
    if committed_version != version:
        raise ReleaseError("release manifest version differs from the tested commit manifest")
    names = sorted((f"glueyneo-source-{version}.tar.gz",
                    *(f"glueyneo-sdk-{version}-{profile}.tar.gz"
                      for profile in ("linux-x86_64", "macos-arm64", "windows-x86_64")),
                    *(name for profile in ("linux-x86_64", "macos-arm64", "windows-x86_64")
                      for name in (f"glueyneo-player-{version}-{profile}.tar.gz",
                                   f"glueyneo-player-{version}-{profile}.tar.gz.sha256"))))
    assets = []
    for name in names:
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ReleaseError(f"required release archive is missing or unsafe: {name}")
        assets.append({"name": name, "size": path.stat().st_size, "sha256": sha256_file(path)})
    manifest = {"schema_version": 2, "tag": f"v{version}", "source_commit": resolved,
                "version": version, "assets": assets}
    destination = directory / "release-manifest.json"
    destination.write_bytes(canonical_json(manifest))
    return destination


def read_commit(repo: Path, commit: str) -> tuple[str, str]:
    if re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", commit) is None:
        raise ReleaseError("release commit must be a full immutable Git object ID")
    resolved = run(["git", "rev-parse", "--verify", f"{commit}^{{commit}}"], cwd=repo).strip()
    if resolved.lower() != commit.lower():
        raise ReleaseError("resolved release commit differs from the requested full object ID")
    raw = subprocess.run(
        ["git", "show", f"{resolved}:.release-please-manifest.json"], cwd=repo,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=30,
    )
    if raw.returncode:
        raise ReleaseError("release commit has no root release-please manifest")
    return resolved, manifest_version(raw.stdout)


def workspace_parent(workspace_dir: Path | None = None) -> Path:
    """Select an existing parent; Windows build metadata can retain its path."""
    selected = workspace_dir
    if selected is None:
        selected = Path(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir())
    if not selected.is_absolute():
        raise ReleaseError("release workspace parent must be absolute")
    try:
        parent = selected.resolve(strict=True)
    except OSError as error:
        raise ReleaseError("release workspace parent must be an existing directory") from error
    if not parent.is_dir():
        raise ReleaseError("release workspace parent must be an existing directory")
    # Do not sanitize finished binaries: prevent profile paths from entering
    # compiler/librarian inputs. Resolve links before checking the real parent.
    windows_path = parent.as_posix()
    if windows_path.startswith("//?/"):
        windows_path = windows_path[4:]
    if platform.system() == "Windows" and re.match(
            r"(?i)^[a-z]:/(?:users|documents and settings)(?:/|$)",
            windows_path):
        raise ReleaseError("Windows release workspace must be outside user profiles; "
                           "set RUNNER_TEMP or --workspace-dir to a neutral directory")
    return parent


PLAYER_PLATFORMS = {
    "linux-x86_64": ("linux", "x86_64", ".so"),
    "macos-arm64": ("macos", "arm64", ".dylib"),
    "windows-x86_64": ("windows", "x86_64", ".dll"),
}
PLAYER_NOTICE_PATHS = {
    "licenses/libretro/libretro.h": "libretro/libretro.h",
    "licenses/libretro/NOTICE.md": "libretro/NOTICE.md",
    "licenses/chips/NOTICE.md": "chips/NOTICE.md",
    "licenses/ymfm/LICENSE": "ymfm/LICENSE",
    "licenses/ymfm/NOTICE.md": "ymfm/NOTICE.md",
    "licenses/zlib/LICENSE": "zlib/LICENSE",
}


def _contained_regular_file(root: Path, path: Path, label: str) -> Path:
    try:
        resolved_root = root.resolve(strict=True)
        resolved_path = path.resolve(strict=True)
    except OSError as error:
        raise ReleaseError(f"required installed player {label} is missing") from error
    if (path.is_symlink() or not resolved_path.is_file()
            or not resolved_path.is_relative_to(resolved_root)):
        raise ReleaseError(f"installed player {label} is not a contained regular file")
    return resolved_path


def build_player_archive(repo: Path, static_prefix: Path, output_dir: Path, staging_dir: Path, *,
                         commit: str, version: str, source_archive: Path,
                         platform_name: str) -> tuple[str, str]:
    """Package the player files from the already-built static Release install."""
    resolved, committed_version = read_commit(repo, commit)
    if resolved != commit:
        raise ReleaseError("player source identity differs from the requested exact commit")
    if committed_version != version:
        raise ReleaseError("player archive version differs from its exact source commit")
    identity = PLAYER_PLATFORMS.get(platform_name)
    if identity is None:
        raise ReleaseError(f"unsupported player archive platform: {platform_name}")
    os_name, architecture, suffix = identity
    source_archive = _contained_regular_file(source_archive.parent, source_archive,
                                             "source archive")
    source_name = f"glueyneo-source-{version}.tar.gz"
    if source_archive.name != source_name:
        raise ReleaseError("player source archive name differs from the exact version")

    core_dir = static_prefix / "lib" / "libretro"
    core_candidates = sorted(path for path in core_dir.glob("glueyneo_libretro.*")
                             if path.suffix in {".so", ".dylib", ".dll"})
    if len(core_candidates) != 1 or core_candidates[0].suffix != suffix:
        raise ReleaseError("static Release install does not contain exactly one core for its platform")
    core = _contained_regular_file(static_prefix, core_candidates[0], "platform core")
    info = _contained_regular_file(
        static_prefix, static_prefix / "share/libretro/info/glueyneo_libretro.info", "info file")
    guide = _contained_regular_file(
        static_prefix, static_prefix / "share/doc/Glueyneo/first-play.md", "first-play guide")
    license_file = _contained_regular_file(
        static_prefix, static_prefix / "share/licenses/Glueyneo/LICENSE", "project license")

    info_values: dict[str, str] = {}
    for line in info.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r'([a-z][a-z0-9_]*) = "([^"\r\n]*)"', line)
        if match is None:
            raise ReleaseError("installed player info file contains an unsupported line")
        key, value = match.groups()
        if key in info_values:
            raise ReleaseError("installed player info file contains a duplicate field")
        info_values[key] = value
    if (info_values.get("display_version") != f"{version} (source {commit})"
            or info_values.get("supported_extensions") != "bin|gnmv|zip"):
        raise ReleaseError("installed player info does not match its source/version identity")

    if staging_dir.exists():
        raise ReleaseError("player staging directory already exists")
    staging_dir.mkdir(parents=True)
    members = {"core/" + core.name: core,
               "info/glueyneo_libretro.info": info,
               "docs/first-play.md": guide,
               "LICENSE": license_file}
    for destination, source_relative in PLAYER_NOTICE_PATHS.items():
        source = _contained_regular_file(
            static_prefix,
            static_prefix / "share/licenses/Glueyneo" / source_relative,
            f"dependency notice {source_relative}")
        members[destination] = source
    for relative, source in members.items():
        destination = staging_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)

    assets = [{"path": path.relative_to(staging_dir).as_posix(),
               "size": path.stat().st_size, "sha256": sha256_file(path)}
              for path in sorted(staging_dir.rglob("*")) if path.is_file()]
    manifest = {
        "schema_version": 1,
        "kind": "player",
        "source_commit": commit,
        "version": version,
        "platform": os_name,
        "architecture": architecture,
        "configuration": "Release",
        "source_archive": {"name": source_name, "sha256": sha256_file(source_archive)},
        "assets": assets,
    }
    (staging_dir / "artifact-manifest.json").write_bytes(canonical_json(manifest))
    archive_name = f"glueyneo-player-{version}-{platform_name}.tar.gz"
    archive = output_dir / archive_name
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".glueyneo-player-", dir=output_dir) as private_name:
        private_archive = Path(private_name) / archive_name
        write_archive(staging_dir, private_archive, f"glueyneo-player-{version}")
        validate_members(private_archive)
        digest = sha256_file(private_archive)
        write_digest(private_archive)
        private_sidecar = private_archive.with_suffix(private_archive.suffix + ".sha256")
        if private_sidecar.read_text(encoding="ascii") != f"{digest}  {archive_name}\n":
            raise ReleaseError("player archive digest sidecar failed private finalization")

        # Each replace is atomic on this filesystem. A killed writer during
        # archive construction leaves only private scratch, never a final name.
        os.replace(private_archive, archive)
        os.replace(
            private_sidecar,
            archive.with_suffix(archive.suffix + ".sha256"),
        )
    return archive_name, digest


def build_source_archive(repo: Path, commit: str, output_dir: Path,
                         workspace_dir: Path | None = None) -> Path:
    """Build the exact-commit source archive once, for every platform job to share."""
    repo = repo.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    commit, version = read_commit(repo, commit)
    source_archive = output_dir / f"glueyneo-source-{version}.tar.gz"
    with tempfile.TemporaryDirectory(prefix="glueyneo-source-",
                                     dir=workspace_parent(workspace_dir)) as temp_name:
        work = Path(temp_name)
        raw_tar = work / "source.tar"
        archive = subprocess.run(
            ["git", "archive", "--format=tar", f"--prefix=glueyneo-source/", commit, *SOURCE_PATHS],
            cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=60,
        )
        if archive.returncode:
            raise ReleaseError(f"git archive failed: {archive.stderr.decode(errors='replace')}")
        raw_tar.write_bytes(archive.stdout)
        safe_extract_raw_tar(raw_tar, work / "source-tree")
        write_archive(work / "source-tree", source_archive, "")
        write_digest(source_archive)
    return source_archive


def stage_sdk_example_sources(source_root: Path, destination: Path) -> None:
    """Copy the single tracked example mapping into an SDK archive tree."""
    destination.mkdir(parents=True, exist_ok=True)
    for packaged, original in SDK_EXAMPLE_SOURCES.items():
        shutil.copy2(source_root / original, destination / packaged)


def stage_sdk_guide_documents(source_root: Path, destination: Path) -> None:
    """Copy the packaged guide documents into an SDK archive tree."""
    destination.mkdir(parents=True, exist_ok=True)
    for guide in SDK_GUIDE_DOCUMENTS:
        shutil.copy2(source_root / "docs" / guide, destination / guide)


def materialize_sdk_links(root: Path) -> None:
    """Replace installed version symlinks with regular copies so archives stay link-free.

    CMake installs a versioned shared library as one real file plus SOVERSION and
    linker-name symlinks. The release archive contract rejects links, so the SDK
    tree copies each link's resolved bytes in place before the tree is scanned or
    archived. Links that escape the tree or do not resolve to a regular file fail
    closed.
    """
    resolved_root = root.resolve(strict=True)
    links = [path for path in root.rglob("*") if path.is_symlink()]
    for path in sorted(links):
        try:
            target = path.resolve(strict=True)
        except OSError as error:
            raise ReleaseError(
                f"release tree link does not resolve: {path.relative_to(root).as_posix()}") from error
        if not target.is_relative_to(resolved_root) or not target.is_file():
            raise ReleaseError(
                f"release tree link escapes or is not a regular file: {path.relative_to(root).as_posix()}")
        data = target.read_bytes()
        executable = bool(target.stat().st_mode & 0o111)
        path.unlink()
        path.write_bytes(data)
        path.chmod(0o755 if executable else 0o644)


def build_archives(repo: Path, commit: str, output_dir: Path,
                   workspace_dir: Path | None = None,
                   source_archive: Path | None = None) -> dict[str, object]:
    repo = repo.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    commit, version = read_commit(repo, commit)
    source_name = f"glueyneo-source-{version}.tar.gz"
    system = {"darwin": "macos", "windows": "windows"}.get(platform.system().lower(), platform.system().lower())
    machine = {"amd64": "x86_64", "x86-64": "x86_64", "aarch64": "arm64"}.get(
        platform.machine().lower(), platform.machine().lower())
    sdk_name = f"glueyneo-sdk-{version}-{system}-{machine}.tar.gz"
    if source_archive is None:
        shared_source = build_source_archive(repo, commit, output_dir, workspace_dir)
    else:
        provided = source_archive.resolve()
        if provided.name != source_name or not provided.is_file():
            raise ReleaseError("provided source archive is missing or misnamed for this release")
        shared_source = output_dir / source_name
        if provided != shared_source:
            shutil.copyfile(provided, shared_source)
        write_digest(shared_source)
    sdk_archive = output_dir / sdk_name

    with tempfile.TemporaryDirectory(prefix="glueyneo-release-",
                                     dir=workspace_parent(workspace_dir)) as temp_name:
        work = Path(temp_name)
        extracted = work / "extracted-source"
        safe_extract(shared_source, extracted)
        source_root = extracted / "glueyneo-source"
        sdk_root = work / "sdk-tree"
        sdk_root.mkdir()
        for variant, shared in (("static", "OFF"), ("shared", "ON")):
            build = work / f"build-{variant}"
            prefix = sdk_root / variant
            cmake = shutil.which("cmake")
            if cmake is None:
                raise ReleaseError("CMake is required to build the release SDK")
            # Keep one explicit Windows packaging generator. Both generators
            # still require a neutral workspace and the complete artifact scan.
            generator = ["-G", "Ninja"] if platform.system() == "Windows" else []
            run([cmake, *generator, "-S", str(source_root), "-B", str(build),
                 "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_TESTING=OFF",
                 "-DGLUEYNEO_BUILD_TESTS=OFF", f"-DBUILD_SHARED_LIBS={shared}",
                 f"-DGLUEYNEO_SOURCE_COMMIT={commit}",
                 f"-DCMAKE_INSTALL_PREFIX={prefix}"], cwd=source_root)
            build_command = [cmake, "--build", str(build), "--parallel", "2"]
            install_command = [cmake, "--install", str(build)]
            if platform.system() == "Windows":
                # Visual Studio is a multi-config generator; CMAKE_BUILD_TYPE is ignored.
                build_command.extend(["--config", "Release"])
                install_command.extend(["--config", "Release"])
            run(build_command, cwd=source_root)
            run(install_command, cwd=source_root)
        materialize_sdk_links(sdk_root)
        shutil.copy2(source_root / "README.md", sdk_root / "README.md")
        shutil.copy2(source_root / "LICENSE", sdk_root / "LICENSE")
        stage_sdk_guide_documents(source_root, sdk_root / "docs")
        (sdk_root / "licenses").mkdir()
        shutil.copy2(source_root / "third_party/unity/LICENSE.txt", sdk_root / "licenses/Unity-LICENSE.txt")
        example = sdk_root / "consumer-example"
        stage_sdk_example_sources(source_root, example / "source")
        player_name, player_sha256 = build_player_archive(
            repo, sdk_root / "static", output_dir, work / "player-tree", commit=commit,
            version=version, source_archive=shared_source,
            platform_name=f"{system}-{machine}")
        installed_files = [p for p in sorted(sdk_root.rglob("*")) if p.is_file()]
        assets = [{"path": p.relative_to(sdk_root).as_posix(), "size": p.stat().st_size,
                   "sha256": sha256_file(p)} for p in installed_files]
        compiler = generated_compiler_identity(work / "build-static")
        cmake_version = run([cmake, "--version"], cwd=source_root).splitlines()[0]
        manifest = {
            "schema_version": 1,
            "source_commit": commit,
            "version": version,
            "platform": platform.system(),
            "architecture": platform.machine(),
            "configuration": "Release",
            "cmake": cmake_version,
            "compiler": compiler,
            "source_archive": {"name": source_name, "sha256": sha256_file(shared_source)},
            "assets": assets,
        }
        (sdk_root / "artifact-manifest.json").write_bytes(canonical_json(manifest))
        write_archive(sdk_root, sdk_archive, f"glueyneo-sdk-{version}")
        write_digest(sdk_archive)
    return {"source": source_name, "sdk": sdk_name, "player": player_name,
            "commit": commit, "version": version,
            "source_sha256": sha256_file(shared_source), "sdk_sha256": sha256_file(sdk_archive),
            "player_sha256": player_sha256}


def safe_extract_raw_tar(archive: Path, destination: Path) -> None:
    try:
        with tarfile.open(archive, "r:") as stream:
            members = stream.getmembers()
            validate_member_info(members)
            stream.extractall(destination, members=members)
    except (OSError, tarfile.TarError) as error:
        raise ReleaseError(f"source tree archive is invalid: {archive.name}") from error


def validate_member_info(
    members: list[tarfile.TarInfo], *, max_members: int | None = None,
    max_member_bytes: int | None = None, max_archive_bytes: int | None = None,
) -> None:
    """Validate archive bounds, with injectable limits for small adjacency tests."""
    member_limit = MAX_MEMBERS if max_members is None else max_members
    member_bytes_limit = MAX_MEMBER_BYTES if max_member_bytes is None else max_member_bytes
    archive_bytes_limit = MAX_ARCHIVE_BYTES if max_archive_bytes is None else max_archive_bytes
    if not members or len(members) > member_limit:
        raise ReleaseError("archive member count is empty or exceeds the limit")
    seen: set[str] = set()
    total = 0
    for member in members:
        name = member.name
        path = PurePosixPath(name)
        if (not name or "\\" in name or "\x00" in name or path.is_absolute()
                or any(part in {"", ".", ".."} for part in name.split("/"))
                or re.match(r"^[A-Za-z]:", name)):
            raise ReleaseError(f"unsafe archive member path: {name!r}")
        if name in seen:
            raise ReleaseError(f"duplicate archive member: {name!r}")
        seen.add(name)
        if member.isdir():
            continue
        if not member.isfile():
            raise ReleaseError(f"archive member is not a regular file or directory: {name!r}")
        if member.size < 0 or member.size > member_bytes_limit:
            raise ReleaseError(f"archive member exceeds the per-file size limit: {name!r}")
        total += member.size
        if total > archive_bytes_limit:
            raise ReleaseError("archive exceeds the total uncompressed size limit")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    build = subparsers.add_parser("build", help="build exact-commit source and local-host SDK archives")
    build.add_argument("--commit", required=True, help="full immutable Git commit ID")
    build.add_argument("--repo", type=Path, default=Path.cwd())
    build.add_argument("--output-dir", type=Path, required=True)
    build.add_argument("--workspace-dir", type=Path,
                       help="existing absolute temporary parent (defaults to RUNNER_TEMP, then system temp)")
    build.add_argument("--source-archive", type=Path,
                       help="shared source archive built once for every platform job")
    source = subparsers.add_parser("source", help="build only the exact-commit source archive")
    source.add_argument("--commit", required=True, help="full immutable Git commit ID")
    source.add_argument("--repo", type=Path, default=Path.cwd())
    source.add_argument("--output-dir", type=Path, required=True)
    source.add_argument("--workspace-dir", type=Path)
    release_manifest_cmd = subparsers.add_parser("release-manifest", help="manifest the four staged release archives")
    release_manifest_cmd.add_argument("--commit", required=True)
    release_manifest_cmd.add_argument("--version", required=True)
    release_manifest_cmd.add_argument("--repo", type=Path, default=Path.cwd())
    release_manifest_cmd.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "build":
            result = build_archives(args.repo, args.commit, args.output_dir, args.workspace_dir,
                                    args.source_archive)
            print(json.dumps({"outcome": "pass", **result}, sort_keys=True))
        elif args.command == "source":
            archive = build_source_archive(args.repo, args.commit, args.output_dir, args.workspace_dir)
            print(json.dumps({"outcome": "pass", "source_archive": archive.name}, sort_keys=True))
        elif args.command == "release-manifest":
            resolved, version = read_commit(args.repo, args.commit)
            if args.version != version:
                raise ReleaseError("requested release version differs from the tested commit manifest")
            output = write_release_manifest(args.output_dir, resolved, version, args.repo)
            print(json.dumps({"outcome": "pass", "manifest": output.name,
                              "commit": resolved, "version": version}, sort_keys=True))
    except (OSError, ReleaseError, ValueError) as error:
        print(f"RELEASE_MANIFEST {{\"outcome\":\"fail\",\"error\":{json.dumps(str(error))}}}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
