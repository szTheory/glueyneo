#!/usr/bin/env python3
"""Run bounded, private MVS import/guest qualification without logging identity."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import struct
import tempfile
import uuid
import zipfile


MAX_ARCHIVE_BYTES = 96 * 1024 * 1024
MAX_COMBINED_BYTES = 128 * 1024 * 1024
MAX_ENTRY_BYTES = 8 * 1024 * 1024
IMPORT_COMBINED_ARCHIVE_BYTES = 128 * 1024 * 1024
IMPORT_COMBINED_EXPANDED_BYTES = 128 * 1024 * 1024
QUALIFIER_BUILD_TIMEOUT_SECONDS = 180
IMPORT_TIMEOUT_SECONDS = 30
NATIVE_QUALIFICATION_TIMEOUT_SECONDS = 120
QUALIFICATION_REPORT_MAX_BYTES = 1024 * 1024
QUALIFIER_TARGETS = ("mvs_importer", "mvs_qualify")
QUALIFIER_PRESET = "owned-debug"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIGURED_IMPORTER_PATH = PROJECT_ROOT / "build" / "owned-debug" / (
    "mvs_importer.exe" if os.name == "nt" else "mvs_importer")
DEFAULT_IMPORTER_ARGUMENT = CONFIGURED_IMPORTER_PATH.relative_to(PROJECT_ROOT).as_posix()
CONFIGURED_QUALIFIER_PATH = PROJECT_ROOT / "build" / "owned-debug" / (
    "mvs_qualify.exe" if os.name == "nt" else "mvs_qualify")
NINJA_UP_TO_DATE = "ninja: no work to do."


class QualifierFreshness(str):
    """A build status plus the artifact identity captured from that build."""

    importer_identity: dict[str, str] | None
    qualifier_identity: dict[str, str] | None

    def __new__(cls, status: str,
                importer_identity: dict[str, str] | None = None,
                qualifier_identity: dict[str, str] | None = None) -> "QualifierFreshness":
        result = str.__new__(cls, status)
        result.importer_identity = importer_identity
        result.qualifier_identity = qualifier_identity
        return result


class ImporterIdentityChanged(RuntimeError):
    """A configured importer changed after its build identity was captured."""


GAME_IDENTITIES = {
    "250-p1.p1": (0x100000, 0x81f1f60b, "4c19f2e9824e606178ac1c9d4b0516fbaa625035"),
    "250-p2.ep1": (0x400000, 0x1fda2e12, "18aaa7a3ba8da99f78c430e9be69ccde04bc04d9"),
    "250-s1.s1": (0x20000, 0xfb6f441d, "2cc392ecde5d5afb28ddbaa1030552b48571dcfb"),
    "250-m1.m1": (0x20000, 0xfd42a842, "55769bad4860f64ef53a333e0da9e073db483d6a"),
    "250-v1.v1": (0x400000, 0xc79ede73, "ebfcc67204ff9677cf7972fd5b6b7faabf07280c"),
    "250-v2.v2": (0x400000, 0xea9aabe1, "526c42ca9a388f7435569400e2f132e2724c71ff"),
    "250-v3.v3": (0x200000, 0x2ca65102, "45979d1edb1fc774a415d9386f98d7cb252a2043"),
    "250-c1.c1": (0x800000, 0x09a52c6f, "c3e8a8ccdac0f8bddc4c3413277626532405fae2"),
    "250-c2.c2": (0x800000, 0x31679821, "554f600a3aa09c16c13c625299b087a79d0d15c5"),
    "250-c3.c3": (0x800000, 0xfd602019, "c56646c62387bc1439d46610258c755beb8d7dd8"),
    "250-c4.c4": (0x800000, 0x31354513, "31be8ea2498001f68ce4b06b8b90acbf2dcab6af"),
    "250-c5.c5": (0x800000, 0xa4b56124, "d41069856df990a1a99d39fb263c8303389d5475"),
    "250-c6.c6": (0x800000, 0x83e3e69d, "39be66287696829d243fb71b3fb8b7dc2bc3298f"),
}


def pair_fits_import_limits(game_bytes: int, bios_bytes: int,
                            game_expanded: int, bios_expanded: int) -> bool:
    return (game_bytes <= MAX_ARCHIVE_BYTES and bios_bytes <= MAX_ARCHIVE_BYTES and
            game_bytes + bios_bytes <= IMPORT_COMBINED_ARCHIVE_BYTES and
            game_expanded + bios_expanded <= IMPORT_COMBINED_EXPANDED_BYTES)


def archive_expanded_size(path: Path) -> int:
    with zipfile.ZipFile(path) as archive:
        return sum(item.file_size for item in archive.infolist())


def _resolve_executable_path(value: str | Path | list[str] | None) -> Path | None:
    """Resolve one existing executable path; command vectors are never shell syntax."""
    if value is None:
        candidate = CONFIGURED_IMPORTER_PATH
    elif isinstance(value, (list, tuple)):
        if len(value) != 1 or not isinstance(value[0], str) or not value[0]:
            return None
        candidate = Path(value[0])
    elif isinstance(value, (str, Path)) and str(value):
        candidate = Path(value)
    else:
        return None
    if not candidate.is_absolute():
        candidate = PROJECT_ROOT / candidate
    try:
        resolved = candidate.resolve(strict=True)
    except (OSError, RuntimeError):
        return None
    if not resolved.is_file() or not os.access(resolved, os.X_OK):
        return None
    return resolved


def _canonical_importer_command(importer: str | Path | list[str] | None = None) -> str | None:
    """Return the configured executable only when the request names that same file."""
    candidate = _resolve_executable_path(importer)
    configured = _resolve_executable_path(CONFIGURED_IMPORTER_PATH)
    if candidate is None or configured is None:
        return None
    try:
        if not os.path.samefile(candidate, configured):
            return None
    except OSError:
        return None
    return str(configured)


def _production_importer_identity() -> dict[str, str] | None:
    configured = _resolve_executable_path(CONFIGURED_IMPORTER_PATH)
    if configured is None:
        return None
    try:
        digest = hashlib.sha256(configured.read_bytes()).hexdigest()
    except OSError:
        return None
    return {"scope": "production", "path": str(configured), "sha256": digest}


def _importer_identity_matches(importer: str | Path | list[str] | None,
                               identity: object) -> bool:
    if not isinstance(identity, dict) or identity.get("scope") != "production":
        return False
    expected_path = identity.get("path")
    expected_digest = identity.get("sha256")
    if (not isinstance(expected_path, str) or
            not re.fullmatch(r"[0-9a-f]{64}", str(expected_digest or ""))):
        return False
    command = _canonical_importer_command(importer)
    if command is None or command != expected_path:
        return False
    try:
        return hashlib.sha256(Path(command).read_bytes()).hexdigest() == expected_digest
    except OSError:
        return False


def checked_importer_command(importer: str | Path | list[str] | None = None,
                             *, identity: object = None) -> str | None:
    """Return the configured importer only while its captured build bytes match."""
    if not _importer_identity_matches(importer, identity):
        return None
    return _canonical_importer_command(importer)


def _production_qualifier_identity() -> dict[str, str] | None:
    configured = _resolve_executable_path(CONFIGURED_QUALIFIER_PATH)
    if configured is None:
        return None
    try:
        return {"scope": "production", "path": str(configured),
                "sha256": hashlib.sha256(configured.read_bytes()).hexdigest()}
    except OSError:
        return None


def checked_qualifier_command(*, identity: object) -> str | None:
    """Use only the configured runner whose bytes were captured after rebuilding."""
    current = _production_qualifier_identity()
    if current is None or current != identity:
        return None
    return current["path"]


def checked_synthetic_importer_command(
        importer: str | Path | list[str], identity: object) -> str | None:
    """Return an explicitly synthetic executable only when path and digest match."""
    if not isinstance(identity, dict) or identity.get("importer_identity_scope") != "synthetic":
        return None
    expected = identity.get("synthetic_importer_identity")
    if not isinstance(expected, dict):
        return None
    expected_path_value = expected.get("path")
    candidate = _resolve_executable_path(importer)
    if not isinstance(expected_path_value, str) or not expected_path_value:
        return None
    expected_path = _resolve_executable_path(expected_path_value)
    expected_digest = expected.get("sha256")
    if (candidate is None or expected_path is None or
            not re.fullmatch(r"[0-9a-f]{64}", str(expected_digest or ""))):
        return None
    try:
        if not os.path.samefile(candidate, expected_path):
            return None
        if hashlib.sha256(candidate.read_bytes()).hexdigest() != expected_digest:
            return None
    except OSError:
        return None
    return str(expected_path)


def synthetic_importer_identity(
        importer: str | Path | list[str], *, expected_path: str | Path,
        expected_sha256: str) -> dict[str, object] | None:
    """Validate an explicitly synthetic test executable without granting production scope."""
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        return None
    candidate = _resolve_executable_path(importer)
    expected = _resolve_executable_path(expected_path)
    if candidate is None or expected is None:
        return None
    try:
        if not os.path.samefile(candidate, expected):
            return None
        digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
    except OSError:
        return None
    if digest != expected_sha256:
        return None
    return {
        "importer_identity_scope": "synthetic",
        "synthetic_importer_identity": {
            "path": str(candidate),
            "sha256": digest,
        },
    }
BIOS_IDENTITY = ("sp-s2.sp1", 0x20000, 0x9036d879,
                 "4f5ed7105b7128794654ce82b51723e16e389543")
# `mvs_importer --selected` exit codes mapped to fixed report tokens. The
# wrapper never records importer stderr; the class comes from the code alone
# (docs/ownership-and-errors.md "MVS import and load errors").
IMPORT_ERROR_CLASSES = {
    1: "malformed", 2: "unsupported_feature", 3: "limit_exceeded",
    5: "decompress_failed", 6: "memory", 7: "ambiguous",
    8: "missing_input", 9: "unsupported_set", 10: "bios_missing",
    11: "bios_incompatible", 12: "output_failed",
    13: "zoom_incompatible",
}


def import_error_class(returncode: int) -> str:
    """Return the fixed class token for a nonzero importer exit code."""
    return IMPORT_ERROR_CLASSES.get(returncode, "import_failed")


SAFE_RUNNER_STATUSES = frozenset({
    "missing_audio_region", "mvs_bus_access_fault", "native_execution_error",
    "unsupported_guest_event", "guest_stopped",
    "guest_instruction_budget_exhausted", "attract_start",
})
MAX_VIDEO_ADVANCE_FRAMES = 600
PRIVATE_VIDEO_ACTIVITY_FIELDS = frozenset({
    "nonzero_vram_words", "fixed_tilemap_words", "sprite_words",
    "palette_entries", "visible_sprites", "visible_nonfull_y_zoom_samples",
    "frame_count", "backdrop_palette_nonzero", "video_ram_offset",
    "video_ram_modulo", "palette_bank_selected", "screen_shadow",
    "video_auto_animation_speed", "video_auto_animation_disabled",
    "display_position_interrupt_control",
})


def validated_private_video_activity(value: object) -> dict[str, int] | None:
    """Validate the exact native private-video activity schema and integer bounds."""
    if not isinstance(value, dict) or set(value) != PRIVATE_VIDEO_ACTIVITY_FIELDS:
        return None
    if any(type(field_value) is not int or not 0 <= field_value <= 0xFFFFFFFF
           for field_value in value.values()):
        return None
    return value


def _private_video_activity(stderr: str) -> dict[str, int] | None:
    """Accept only the native qualifier's bounded, private diagnostic object."""
    try:
        decoded = json.loads(stderr)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(decoded, dict) or set(decoded) != {"private_video_activity"}:
        return None
    return validated_private_video_activity(decoded["private_video_activity"])


SCRIPTED_START_INPUT_SCRIPT = "coin@1,start@2"

def safe_flat_member(name: str) -> bool:
    return (1 <= len(name) < 64 and name[0] != "." and
            all(character.isascii() and
                (character.isalnum() or character in "._-")
                for character in name))


def _extra_fields_valid(extra: bytes) -> bool:
    cursor = 0
    while cursor < len(extra):
        if len(extra) - cursor < 4:
            return False
        identifier, length = struct.unpack_from("<HH", extra, cursor)
        cursor += 4
        if length > len(extra) - cursor or identifier == 1:  # ZIP64
            return False
        cursor += length
    return True


def _central_directory_matches(archive: zipfile.ZipFile,
                               entries: list[zipfile.ZipInfo],
                               central_end: int) -> bool:
    """Require the entire candidate central extent to match parsed records."""
    central_cursor = archive.start_dir
    for item in entries:
        archive.fp.seek(central_cursor)
        record = archive.fp.read(46)
        if len(record) != 46 or struct.unpack_from("<I", record)[0] != 0x02014B50:
            return False
        flags, method = struct.unpack_from("<HH", record, 8)
        crc, compressed, expanded = struct.unpack_from("<III", record, 16)
        name_length, extra_length, comment_length, disk = struct.unpack_from("<HHHH", record, 28)
        local_offset = struct.unpack_from("<I", record, 42)[0]
        variable = archive.fp.read(name_length + extra_length + comment_length)
        raw_name = item.filename.encode("ascii")
        if (len(variable) != name_length + extra_length + comment_length or
                flags != item.flag_bits or method != item.compress_type or
                crc != item.CRC or compressed != item.compress_size or
                expanded != item.file_size or name_length != len(raw_name) or
                variable[:name_length] != raw_name or disk != 0 or
                local_offset != item.header_offset or
                not _extra_fields_valid(variable[name_length:name_length + extra_length])):
            return False
        central_cursor += 46 + len(variable)
    return central_cursor == central_end


def _archive_structure_valid(archive: zipfile.ZipFile,
                             entries: list[zipfile.ZipInfo]) -> bool:
    """Match the selected C parser's ZIP32 local/central and extent checks."""
    extents: list[tuple[int, int]] = []
    try:
        archive.fp.seek(0, 2)
        total_size = archive.fp.tell()
        tail_length = min(total_size, 65557)
        archive.fp.seek(total_size - tail_length)
        tail = archive.fp.read(tail_length)
        eocd_candidates: list[int] = []
        cursor = 0
        while True:
            position = tail.find(b"PK\x05\x06", cursor)
            if position < 0:
                break
            cursor = position + 1
            if position + 22 > len(tail):
                continue
            disk, central_disk, disk_count, total_count, central_size, central_offset, comment = \
                struct.unpack_from("<HHHHIIH", tail, position + 4)
            absolute = total_size - tail_length + position
            if (absolute + 22 + comment == total_size and disk == 0 and
                    central_disk == 0 and disk_count == total_count == len(entries) and
                    central_offset + central_size == absolute and
                    central_offset == archive.start_dir and
                    _central_directory_matches(archive, entries, absolute)):
                eocd_candidates.append(absolute)
        if len(eocd_candidates) != 1:
            return False
        for item in entries:
            if (not _extra_fields_valid(item.extra) or item.flag_bits & ~0x0806 or
                    (item.compress_type != zipfile.ZIP_DEFLATED and item.flag_bits & 0x0006)):
                return False
            if item.header_offset < 0 or item.header_offset + 30 > archive.start_dir:
                return False
            archive.fp.seek(item.header_offset)
            header = archive.fp.read(30)
            if len(header) != 30 or struct.unpack_from("<I", header)[0] != 0x04034B50:
                return False
            flags, method = struct.unpack_from("<HH", header, 6)
            crc, compressed, expanded = struct.unpack_from("<III", header, 14)
            name_length, extra_length = struct.unpack_from("<HH", header, 26)
            variable = archive.fp.read(name_length + extra_length)
            if len(variable) != name_length + extra_length:
                return False
            raw_name = item.filename.encode("ascii")
            if (flags != item.flag_bits or method != item.compress_type or
                    crc != item.CRC or compressed != item.compress_size or
                    expanded != item.file_size or name_length != len(raw_name) or
                    variable[:name_length] != raw_name or
                    not _extra_fields_valid(variable[name_length:])):
                return False
            start = item.header_offset
            end = start + 30 + name_length + extra_length + compressed
            if end > archive.start_dir:
                return False
            extents.append((start, end))
        for index, (start, end) in enumerate(extents):
            if any(start < other_end and other_start < end
                   for other_start, other_end in extents[index + 1:]):
                return False
        return True
    except (OSError, UnicodeEncodeError, struct.error):
        return False


def identify_archive(path: Path) -> str | None:
    """Classify a bounded ZIP by public content while keeping local values private."""
    try:
        if path.stat().st_size > MAX_ARCHIVE_BYTES:
            return None
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            if not entries or len(entries) > 64 or sum(item.file_size for item in entries) > MAX_COMBINED_BYTES:
                return None
            if not _archive_structure_valid(archive, entries):
                return None
            names = [item.filename for item in entries]
            if len(set(names)) != len(names) or any(item.file_size > MAX_ENTRY_BYTES for item in entries):
                return None
            if any(not safe_flat_member(item.filename) or
                   item.flag_bits & ~0x0806 or
                   (item.compress_type != zipfile.ZIP_DEFLATED and item.flag_bits & 0x0006) or
                   item.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                   for item in entries):
                return None
            if set(names) == set(GAME_IDENTITIES):
                expected = GAME_IDENTITIES
                if any(next(item for item in entries if item.filename == name).file_size != identity[0]
                       for name, identity in expected.items()):
                    return None
                for item in entries:
                    size, crc, digest = expected[item.filename]
                    if item.CRC != crc:
                        return None
                    actual = hashlib.sha1()
                    measured = 0
                    with archive.open(item) as source:
                        while chunk := source.read(1024 * 1024):
                            measured += len(chunk)
                            if measured > size:
                                return None
                            actual.update(chunk)
                    if measured != size or actual.hexdigest() != digest:
                        return None
                return "game"
            if names.count(BIOS_IDENTITY[0]) != 1:
                return None
            for item in entries:
                if item.filename != BIOS_IDENTITY[0]:
                    # Drain and validate CRC for permitted nonselected catalog entries.
                    with archive.open(item) as source:
                        while source.read(1024 * 1024):
                            pass
                    continue
                if item.file_size != BIOS_IDENTITY[1] or item.CRC != BIOS_IDENTITY[2]:
                    return None
                actual = hashlib.sha1()
                with archive.open(item) as source:
                    while chunk := source.read(1024 * 1024):
                        actual.update(chunk)
                if actual.hexdigest() != BIOS_IDENTITY[3]:
                    return None
            return "bios"
    except (OSError, zipfile.BadZipFile, RuntimeError, EOFError, KeyError, ValueError):
        return None


def ignored(path: Path) -> bool:
    result = subprocess.run(["git", "check-ignore", "-q", str(path)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            check=False)
    return result.returncode == 0


PUBLIC_REGISTER_WINDOWS = ((0x300000, 0x3FFFFF), (0x2FFFE0, 0x2FFFFF))
ATTRACT_REJECTION_NAMES = frozenset({
    "NONE", "NO_REQUEST", "WRONG_VALUE", "WRONG_SOURCE", "WRONG_ORDER",
    "TRACE_OVERFLOW",
})
NATIVE_FAILURE_COMPONENTS = frozenset({
    "main_cpu", "sound_cpu", "board", "internal",
})
NATIVE_FAILURE_STAGES = frozenset({
    "observe", "irq_update", "execute", "bus_access", "sound_catchup",
    "watchdog_reset", "timing_accounting",
})
NATIVE_FAILURE_REASONS = frozenset({
    "internal_failure", "bus_failure", "cycle_limit", "invalid_state",
    "clock_overflow", "accounting_mismatch",
})
NATIVE_FAILURE_SITES = frozenset({
    "unknown", "main_observe", "main_irq_update", "main_execution",
    "main_bus_read", "main_bus_write", "sound_memory_read",
    "sound_memory_write", "sound_io_read", "sound_io_write",
    "sound_interrupt_ack", "sound_tick", "sound_reset",
    "ym2610_sample_read", "board_watchdog_reset", "internal_timing",
})
NATIVE_FAILURE_CAUSES = frozenset({
    "unknown", "main_bus_callback", "sound_bus_callback", "z80_tick",
    "z80_reset", "ym2610_callback", "owned_cpu", "board_reset",
    "timing_accounting",
})
NATIVE_FAILURE_STATUSES = frozenset({
    "unknown", "z80_invalid_argument", "z80_out_of_memory",
    "z80_bus_failure", "z80_cycle_limit", "z80_invalid_snapshot",
    "ym2610_invalid_argument", "ym2610_no_memory",
    "ym2610_callback_failure", "ym2610_exception", "ym2610_capacity",
    "ym2610_limit", "owned_cpu_invalid_argument",
    "owned_cpu_allocation_failure", "owned_cpu_address_error",
    "owned_cpu_host_fault", "owned_cpu_unsupported_opcode",
    "owned_cpu_budget", "owned_cpu_counter_overflow",
    "owned_cpu_privilege_violation",
})
NATIVE_FAILURE_OPERATIONS = frozenset({"unknown", "read", "write", "interrupt_ack"})
MAX_POLLED_ROWS = 8
UINT64_MAX = 0xFFFFFFFFFFFFFFFF


def _count(value: object) -> bool:
    return type(value) is int and 0 <= value <= UINT64_MAX


def _polled_row(row: object) -> dict[str, object] | None:
    """Keep only {address, reads} rows whose address is a public register."""
    if not isinstance(row, dict) or set(row) != {"address", "reads"}:
        return None
    address, reads = row["address"], row["reads"]
    if (not isinstance(address, str) or not _count(reads) or
            re.fullmatch(r"0x[0-9a-f]{6}", address) is None):
        return None
    numeric = int(address, 16)
    if not any(low <= numeric <= high for low, high in PUBLIC_REGISTER_WINDOWS):
        return None
    return {"address": address, "reads": reads}


def safe_diagnosis(diagnosis: object) -> dict[str, object] | None:
    """Reduce a native stall diagnosis to counts and public register names.

    Unknown keys, wrong types and out-of-range values are dropped one key at a
    time; polled-register rows outside the two public windows are dropped and
    the table is capped at eight rows (docs/mvs-media.md "Stall diagnosis").
    """
    if not isinstance(diagnosis, dict):
        return None
    clean: dict[str, object] = {}
    for key in ("interrupts_taken", "irq_ack_writes", "low_program_window_reads",
                "unmapped_read_count", "polled_untracked_reads"):
        if _count(diagnosis.get(key)):
            clean[key] = diagnosis[key]
    for key, length in (("sr_mask_histogram", 8), ("pc_region_histogram", 5)):
        values = diagnosis.get(key)
        if isinstance(values, list) and len(values) == length and all(_count(v) for v in values):
            clean[key] = list(values)
    rows = diagnosis.get("polled_registers")
    if isinstance(rows, list):
        kept = [row for row in map(_polled_row, rows[:64]) if row is not None]
        clean["polled_registers"] = kept[:MAX_POLLED_ROWS]
    variables = diagnosis.get("bios_variables")
    names = ("system_mode", "user_request", "user_mode")
    if (isinstance(variables, dict) and
            all(type(variables.get(name)) is int and 0 <= variables[name] <= 255
                for name in names)):
        clean["bios_variables"] = {name: variables[name] for name in names}
    rejection = diagnosis.get("attract_rejection")
    if isinstance(rejection, str) and rejection in ATTRACT_REJECTION_NAMES:
        clean["attract_rejection"] = rejection
    return clean


NATIVE_FAILURE_KEYS = frozenset({
    "component", "stage", "reason", "site", "site_valid", "device_cause",
    "device_cause_valid", "underlying_status", "underlying_status_valid",
    "emulated_cycle", "emulated_cycle_valid", "completed_main_instructions",
    "instruction_boundary_valid", "pc", "pc_valid", "opcode", "opcode_valid",
    "operation", "address", "width", "bus_access_valid",
})


def _native_u64(record: dict[object, object], name: str) -> bool:
    return type(record.get(name)) is int and 0 <= record[name] <= UINT64_MAX


def _native_failure_tuple_is_valid(failure: dict[object, object]) -> bool:
    component, stage, reason = failure["component"], failure["stage"], failure["reason"]
    site, cause = failure["site"], failure["device_cause"]
    underlying, operation = failure["underlying_status"], failure["operation"]
    has_bus = failure["bus_access_valid"]

    if component == "main_cpu":
        if stage in {"observe", "irq_update", "execute"}:
            expected_site = {"observe": "main_observe", "irq_update": "main_irq_update",
                             "execute": "main_execution"}[stage]
            cpu_execution_statuses = {
                "unknown", "owned_cpu_invalid_argument",
                "owned_cpu_allocation_failure", "owned_cpu_address_error",
                "owned_cpu_privilege_violation", "owned_cpu_host_fault",
                "owned_cpu_unsupported_opcode", "owned_cpu_counter_overflow",
            }
            status_valid = (underlying in cpu_execution_statuses
                            if stage == "execute" else underlying == "unknown")
            return (reason == "internal_failure" and site == expected_site and
                    cause == "owned_cpu" and status_valid and not has_bus)
        if stage == "bus_access":
            return (reason == "bus_failure" and
                    site in {"main_bus_read", "main_bus_write"} and
                    cause == "main_bus_callback" and underlying == "unknown" and
                    operation == ("read" if site == "main_bus_read" else "write") and
                    failure["width"] in {1, 2} and has_bus)
        return False

    if component == "sound_cpu":
        if stage == "bus_access" and reason == "bus_failure":
            if (site == "sound_tick" and cause == "z80_tick" and
                    underlying == "z80_bus_failure"):
                return not has_bus
            z80_bus_sites = {
                "sound_memory_read": "read", "sound_memory_write": "write",
                "sound_io_read": "read", "sound_io_write": "write",
                "sound_interrupt_ack": "interrupt_ack",
            }
            if (cause == "sound_bus_callback" and underlying == "z80_bus_failure" and
                    site in z80_bus_sites):
                return operation == z80_bus_sites[site] and failure["width"] == 1 and has_bus
            ym_bus_statuses = {
                "ym2610_invalid_argument", "ym2610_no_memory",
                "ym2610_callback_failure", "ym2610_exception",
                "ym2610_capacity", "ym2610_limit",
            }
            return (cause == "ym2610_callback" and underlying in ym_bus_statuses and
                    site in {"sound_io_read", "sound_io_write"} and
                    operation == ("read" if site == "sound_io_read" else "write") and
                    failure["width"] == 1 and has_bus)

        if stage != "sound_catchup" or has_bus:
            return False
        z80_statuses = {
            "z80_invalid_argument", "z80_out_of_memory", "z80_bus_failure",
            "z80_cycle_limit", "z80_invalid_snapshot",
        }
        ym_statuses = {
            "ym2610_invalid_argument", "ym2610_no_memory",
            "ym2610_callback_failure", "ym2610_exception",
            "ym2610_capacity", "ym2610_limit",
        }
        if site == "sound_tick" and cause == "z80_tick":
            return ((reason == "cycle_limit" and underlying == "z80_cycle_limit") or
                    (reason == "clock_overflow" and underlying == "unknown") or
                    (reason == "invalid_state" and underlying in z80_statuses - {
                        "z80_bus_failure", "z80_cycle_limit"}))
        if site == "sound_tick" and cause == "ym2610_callback":
            return reason == "internal_failure" and underlying in ym_statuses
        if site == "ym2610_sample_read" and cause == "ym2610_callback":
            return (reason == "internal_failure" and
                    underlying == "ym2610_callback_failure")
        if site == "sound_reset" and cause == "z80_reset":
            return reason == "invalid_state" and underlying in z80_statuses
        if site == "sound_reset" and cause == "ym2610_callback":
            return reason == "internal_failure" and underlying in ym_statuses
        return False

    if component == "board":
        return (stage == "watchdog_reset" and reason == "internal_failure" and
                site == "board_watchdog_reset" and cause == "board_reset" and
                underlying == "unknown" and not has_bus)
    if component == "internal":
        return (stage == "timing_accounting" and reason == "accounting_mismatch" and
                site == "internal_timing" and cause == "timing_accounting" and
                underlying == "unknown" and not has_bus)
    return False


def safe_native_failure(value: object) -> dict[str, object] | None:
    """Accept the exact bounded local failure schema; keep private detail local."""
    if not isinstance(value, dict) or set(value) != NATIVE_FAILURE_KEYS:
        return None
    component, stage, reason = value["component"], value["stage"], value["reason"]
    if (type(component) is not str or component not in NATIVE_FAILURE_COMPONENTS or
            type(stage) is not str or stage not in NATIVE_FAILURE_STAGES or
            type(reason) is not str or reason not in NATIVE_FAILURE_REASONS):
        return None
    site, cause, underlying = value["site"], value["device_cause"], value["underlying_status"]
    operation = value["operation"]
    if (type(site) is not str or site not in NATIVE_FAILURE_SITES or
            type(cause) is not str or cause not in NATIVE_FAILURE_CAUSES or
            type(underlying) is not str or underlying not in NATIVE_FAILURE_STATUSES or
            type(operation) is not str or operation not in NATIVE_FAILURE_OPERATIONS):
        return None
    bool_fields = (
        "site_valid", "device_cause_valid", "underlying_status_valid",
        "emulated_cycle_valid", "instruction_boundary_valid", "pc_valid",
        "opcode_valid", "bus_access_valid",
    )
    if any(type(value[name]) is not bool for name in bool_fields):
        return None
    if not all(_native_u64(value, name) for name in
               ("emulated_cycle", "completed_main_instructions")):
        return None
    numeric_ranges = (("pc", 0xFFFFFFFF), ("address", 0xFFFFFFFF),
                      ("opcode", 0xFFFF), ("width", 0xFF))
    if any(type(value[name]) is not int or not 0 <= value[name] <= maximum
           for name, maximum in numeric_ranges):
        return None
    if (value["site_valid"] != (site != "unknown") or
            value["device_cause_valid"] != (cause != "unknown") or
            value["underlying_status_valid"] != (underlying != "unknown")):
        return None
    if ((not value["emulated_cycle_valid"] and value["emulated_cycle"] != 0) or
            (not value["instruction_boundary_valid"] and
             value["completed_main_instructions"] != 0) or
            (not value["pc_valid"] and value["pc"] != 0) or
            (not value["opcode_valid"] and value["opcode"] != 0)):
        return None
    if value["bus_access_valid"]:
        if operation == "unknown" or value["width"] == 0:
            return None
    elif operation != "unknown" or value["address"] != 0 or value["width"] != 0:
        return None
    valid = (
        (component == "main_cpu" and stage in {"observe", "irq_update", "execute"} and
         reason == "internal_failure") or
        (component == "main_cpu" and stage == "bus_access" and reason == "bus_failure") or
        (component == "sound_cpu" and stage == "bus_access" and reason == "bus_failure") or
        (component == "sound_cpu" and stage == "sound_catchup" and
         reason in {"internal_failure", "cycle_limit", "invalid_state", "clock_overflow"}) or
        (component == "board" and stage == "watchdog_reset" and
         reason == "internal_failure") or
        (component == "internal" and stage == "timing_accounting" and
         reason == "accounting_mismatch")
    )
    if not valid:
        return None
    site_matches_component = (
        (site == "unknown") or
        (component == "main_cpu" and site in {
            "main_observe", "main_irq_update", "main_execution", "main_bus_read",
            "main_bus_write"}) or
        (component == "sound_cpu" and site in {
            "sound_memory_read", "sound_memory_write", "sound_io_read",
            "sound_io_write", "sound_interrupt_ack", "sound_tick", "sound_reset",
            "ym2610_sample_read"}) or
        (component == "board" and site == "board_watchdog_reset") or
        (component == "internal" and site == "internal_timing")
    )
    cause_matches_component = (
        (cause == "unknown") or
        (component == "main_cpu" and cause in {"main_bus_callback", "owned_cpu"}) or
        (component == "sound_cpu" and cause in {
            "sound_bus_callback", "z80_tick", "z80_reset", "ym2610_callback"}) or
        (component == "board" and cause == "board_reset") or
        (component == "internal" and cause == "timing_accounting")
    )
    if not site_matches_component or not cause_matches_component:
        return None
    if not _native_failure_tuple_is_valid(value):
        return None
    return {name: value[name] for name in sorted(NATIVE_FAILURE_KEYS)}


def public_result(report: dict[str, object]) -> dict[str, object]:
    """Project a local native report to finite outcome tokens without private fields."""
    local = safe_result(report)
    public: dict[str, object] = {"status": local["status"]}
    if type(local.get("guest_executed")) is bool:
        public["guest_executed"] = local["guest_executed"]
    failure = local.get("native_failure")
    if isinstance(failure, dict):
        public["native_failure"] = {
            name: failure[name] for name in ("component", "stage", "reason", "site")
        }
    return public


def safe_result(report: dict[str, object]) -> dict[str, object]:
    if not isinstance(report, dict):
        return {"status": "native_qualification_failed",
                "retroarch_observation": "manual-only-unknown",
                "private_identity_recorded": False}
    status = report.get("status")
    if not isinstance(status, str) or status not in SAFE_RUNNER_STATUSES:
        return {"status": "native_qualification_failed",
                "retroarch_observation": "manual-only-unknown",
                "private_identity_recorded": False}
    if ("input_response" in report and
            (status != "attract_start" or
             report["input_response"] not in ("observed", "not_observed"))):
        return {"status": "native_qualification_failed",
                "retroarch_observation": "manual-only-unknown",
                "private_identity_recorded": False}
    legacy_advance = report.get("video_advance_frames")
    requested_advance = report.get("video_advance_requested")
    completed_advance = report.get("video_advance_completed")
    has_advance = any(key in report for key in (
        "video_advance_frames", "video_advance_requested",
        "video_advance_completed"))
    if has_advance:
        if status not in {"attract_start", "unsupported_guest_event", "guest_stopped"}:
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        if ("video_advance_frames" in report and
                (type(legacy_advance) is not int or
                 not 1 <= legacy_advance <= MAX_VIDEO_ADVANCE_FRAMES)):
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        if ("video_advance_requested" in report and
                (type(requested_advance) is not int or
                 not 1 <= requested_advance <= MAX_VIDEO_ADVANCE_FRAMES)):
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        if ("video_advance_frames" in report and
                "video_advance_requested" in report and
                legacy_advance != requested_advance):
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        requested = (requested_advance if "video_advance_requested" in report
                     else legacy_advance)
        if ("video_advance_requested" in report and
                "video_advance_completed" not in report):
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        if ("video_advance_completed" in report and
                (requested is None or type(completed_advance) is not int or
                 not 0 <= completed_advance <= requested or
                 (status == "attract_start" and
                  completed_advance != requested) or
                 (status in {"unsupported_guest_event", "guest_stopped"} and
                  completed_advance >= requested))):
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        if "video_advance_completed" in report and requested is None:
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
    if ("frame_output_written" in report and
            (type(report["frame_output_written"]) is not bool or
             report["frame_output_written"] is not True or
             status not in {"attract_start", "unsupported_guest_event",
                            "guest_stopped"})):
        return {"status": "native_qualification_failed",
                "retroarch_observation": "manual-only-unknown",
                "private_identity_recorded": False}
    clean: dict[str, object] = {
        "status": status,
        "retroarch_observation": "manual-only-unknown",
        "private_identity_recorded": False,
    }
    if "frame_output_written" in report:
        clean["frame_output_written"] = True
    if "video_advance_frames" in report:
        clean["video_advance_frames"] = report["video_advance_frames"]
    if "video_advance_requested" in report:
        clean["video_advance_requested"] = report["video_advance_requested"]
    if "video_advance_completed" in report:
        clean["video_advance_completed"] = report["video_advance_completed"]
    if "native_failure" in report:
        native_failure = safe_native_failure(report["native_failure"])
        if (status not in {"native_execution_error", "unsupported_guest_event"} or
                native_failure is None or
                ("guest_executed" in report and
                 type(report["guest_executed"]) is bool and
                 report["guest_executed"] !=
                 (native_failure["completed_main_instructions"] != 0))):
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        clean["native_failure"] = native_failure
    if "guest_executed" in report:
        if type(report["guest_executed"]) is not bool:
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        clean["guest_executed"] = report["guest_executed"]
    if status == "missing_audio_region":
        if set(report) != {"status"}:
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        return clean
    if status == "attract_start":
        # The positive result is accepted only in its exact documented shape:
        # guest_executed true and a checkpoint with exactly three keys. Anything
        # else (extra keys, wrong types, out-of-range chunk, an unknown request
        # name) is not a trustworthy attract/start claim.
        checkpoint = report.get("checkpoint")
        if (report.get("guest_executed") is not True or
                not isinstance(checkpoint, dict) or
                set(checkpoint) != {"user_request", "chunk", "user_mode_corroborated"} or
                checkpoint["user_request"] not in ("demo", "title") or
                type(checkpoint["chunk"]) is not int or
                not 1 <= checkpoint["chunk"] <= 256 or
                type(checkpoint["user_mode_corroborated"]) is not bool):
            return {"status": "native_qualification_failed",
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False}
        clean["guest_executed"] = True
        clean["checkpoint"] = {
            "user_request": checkpoint["user_request"],
            "chunk": checkpoint["chunk"],
            "user_mode_corroborated": checkpoint["user_mode_corroborated"],
        }
        if "input_response" in report:
            input_response = report["input_response"]
            clean["input_response"] = input_response
        return clean
    if report.get("guest_executed") is True:
        clean["guest_executed"] = True
    profile = report.get("profile")
    if isinstance(profile, dict):
        count_fields = ("chunks", "stable_chunks", "output_transition_chunks",
                        "video_transition_chunks", "bank_transition_chunks",
                        "watchdog_pet_count", "watchdog_reset_count")
        bounds = {key: 256 for key in count_fields[:5]}
        bounds.update({"watchdog_pet_count": 0xFFFFFFFF,
                       "watchdog_reset_count": 0xFFFFFFFF})
        if (all(isinstance(profile.get(key), int) and
                0 <= profile[key] <= bounds[key] for key in count_fields) and
                isinstance(profile.get("repeated_boundary_suffix"), bool)):
            clean["profile"] = {key: profile[key] for key in count_fields}
            clean["profile"]["repeated_boundary_suffix"] = profile[
                "repeated_boundary_suffix"]
    last_execution = report.get("last_execution")
    if isinstance(last_execution, dict):
        fields = ("pc", "opcode", "instructions", "elapsed_cycles",
                  "mame_watchdog_reset_count")
        if all(isinstance(last_execution.get(key), int) for key in fields):
            if 0 <= last_execution["pc"] <= 0xFFFFFF and 0 <= last_execution["opcode"] <= 0xFFFF:
                clean["last_execution"] = {key: last_execution[key] for key in fields}
    clean_diagnosis = safe_diagnosis(report.get("diagnosis"))
    if clean_diagnosis:
        clean["diagnosis"] = clean_diagnosis
    recent_fetches = report.get("recent_fetches")
    if isinstance(recent_fetches, list) and len(recent_fetches) <= 16:
        clean_fetches = []
        for event in recent_fetches:
            fields = ("pc", "word", "cursor", "run", "cycles")
            if (not isinstance(event, dict) or
                    not all(isinstance(event.get(key), int) for key in fields) or
                    not 0 <= event["pc"] <= 0xFFFFFF or
                    not 0 <= event["cursor"] <= 0xFFFFFFFF or
                    not 0 <= event["word"] <= 0xFFFF):
                clean_fetches = []
                break
            clean_fetches.append({key: event[key] for key in fields})
        clean["recent_fetches"] = clean_fetches
    event = report.get("first_unsupported_event")
    if isinstance(event, dict):
        pc, opcode = event.get("pc"), event.get("opcode")
        if isinstance(pc, int) and isinstance(opcode, int):
            clean["first_unsupported_event"] = {"pc": pc, "opcode": opcode}
            for key in ("mame_unmapped_write_count", "mame_watchdog_pet_count",
                        "mame_watchdog_reset_count"):
                if isinstance(event.get(key), int):
                    clean["first_unsupported_event"][key] = event[key]
        elif (event.get("kind") == "mvs_bus_access" and
              isinstance(event.get("address"), int) and
              event.get("operation") in ("read", "write") and
              event.get("width") in (1, 2) and
              isinstance(event.get("mame_unmapped_write_count"), int)):
            clean["first_unsupported_event"] = {
                "kind": "mvs_bus_access", "address": event["address"],
                "operation": event["operation"], "width": event["width"],
                "mame_unmapped_write_count": event["mame_unmapped_write_count"]}
    return clean


NEGATIVE_REPORT = Path("local/qualification/phase05-negative.json")


def invocation_report_path(report_path: Path) -> Path:
    """Give each invocation a private destination that cannot replace old evidence."""
    return report_path.with_name(
        f"{report_path.stem}-{uuid.uuid4().hex}{report_path.suffix}")


def private_frame_path(report_path: Path) -> Path:
    """Pair an ignored local report with a non-overwriting private pixel file."""
    return report_path.with_suffix(".ppm")


def private_frame_path_is_safe(path: Path) -> bool:
    frame_name = path.as_posix()
    return (re.fullmatch(r"local/qualification/phase05-[0-9a-f]{32}\.ppm",
                         frame_name) is not None and
            not Path("local").is_symlink() and
            not Path("local/qualification").is_symlink() and ignored(path))


def private_frame_is_valid(path: Path) -> bool:
    """Check only a local frame's fixed public geometry, never inspect/publish pixels."""
    header = b"P6\n320 224\n255\n"
    try:
        if path.stat().st_size != len(header) + 320 * 224 * 3:
            return False
        with path.open("rb") as frame:
            return frame.read(len(header)) == header
    except OSError:
        return False


def qualifier_dry_run_fresh(run=None) -> bool:
    """Return whether the selected qualifier targets have no pending Ninja work."""
    run = subprocess.run if run is None else run
    command = ["cmake", "--build", "--preset", QUALIFIER_PRESET,
               "--target", *QUALIFIER_TARGETS, "--", "-n"]
    try:
        result = run(command, capture_output=True, text=True, check=False,
                     timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return (result.returncode == 0 and
            NINJA_UP_TO_DATE in (getattr(result, "stdout", "") or ""))


def ensure_fresh_qualifier(run=None) -> QualifierFreshness:
    """Build selected targets incrementally and bind freshness to their bytes."""
    run = subprocess.run if run is None else run
    command = ["cmake", "--build", "--preset", QUALIFIER_PRESET,
               "--target", *QUALIFIER_TARGETS]
    try:
        result = run(command, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, check=False,
                     timeout=QUALIFIER_BUILD_TIMEOUT_SECONDS)
    except (OSError, subprocess.TimeoutExpired):
        return QualifierFreshness("build_failed")
    if result.returncode != 0:
        return QualifierFreshness("build_failed")
    identity = _production_importer_identity()
    qualifier_identity = _production_qualifier_identity()
    if identity is None or qualifier_identity is None:
        return QualifierFreshness("build_failed")
    if not qualifier_dry_run_fresh(run=run):
        return QualifierFreshness("stale")
    if not _importer_identity_matches(identity["path"], identity):
        return QualifierFreshness("unchecked")
    if checked_qualifier_command(identity=qualifier_identity) is None:
        return QualifierFreshness("stale")
    return QualifierFreshness("fresh", identity, qualifier_identity)


def run_selected_qualification(input_root: Path,
                               importer: str | Path | list[str] | None = None,
                               freshness=ensure_fresh_qualifier,
                               execute=subprocess.run,
                               synthetic_identity: dict[str, object] | None = None,
                               scripted_start: bool = False,
                               frame_output_path: Path | None = None,
                               video_advance_frames: int = 0,
                               video_state_diagnostic: bool = False) -> dict[str, object]:
    """Run local selected-media qualification only after freshness is proven."""
    if (isinstance(video_advance_frames, bool) or
            not isinstance(video_advance_frames, int) or
            not 0 <= video_advance_frames <= MAX_VIDEO_ADVANCE_FRAMES or
            (scripted_start and video_advance_frames != 0) or
            type(video_state_diagnostic) is not bool or
            (video_state_diagnostic and frame_output_path is None)):
        return {"qualifier_build": "not_started",
                "retroarch_observation": "manual-only-unknown",
                "private_identity_recorded": False,
                "qualification_invocation_state": "not_started",
                "status": "video_advance_out_of_bounds"}
    build = freshness()
    build_status = str(build)
    base: dict[str, object] = {
        "qualifier_build": build_status,
        "retroarch_observation": "manual-only-unknown",
        "private_identity_recorded": False,
        "qualification_invocation_state": "not_started",
    }
    if build_status != "fresh":
        if build_status == "unchecked":
            base["qualifier_build"] = "unchecked"
            base["status"] = "importer_identity_rejected"
        else:
            base["status"] = ("qualifier_build_failed" if build_status == "build_failed"
                              else "qualifier_stale")
        return base

    if frame_output_path is not None:
        if (not private_frame_path_is_safe(frame_output_path) or
                frame_output_path.exists() or
                frame_output_path.is_symlink()):
            return {**base, "status": "native_qualification_failed"}

    production_identity = getattr(build, "importer_identity", None)
    synthetic_scope = synthetic_identity is not None
    importer_command = (checked_synthetic_importer_command(importer, synthetic_identity)
                        if synthetic_scope else
                        checked_importer_command(importer, identity=production_identity))
    if importer_command is None:
        return {**base, "qualifier_build": "unchecked",
                "status": "importer_identity_rejected"}
    qualifier_identity = getattr(build, "qualifier_identity", None)
    qualifier_command = (None if synthetic_scope else
                         checked_qualifier_command(identity=qualifier_identity))
    if not synthetic_scope and qualifier_command is None:
        return {**base, "qualifier_build": "stale", "status": "qualifier_stale"}
    if synthetic_scope:
        base["qualifier_build"] = "unchecked"
    if not input_root.is_dir():
        return {**base, "status": "private_media_unavailable"}

    pairs = find_pairs(input_root)
    if not pairs:
        return {**base, "status": "no_supported_role_bundle_archive",
                "first_blocking_checkpoint": "archive_to_region_mapping",
                "next_technical_dependency": "select and map the supported game and BIOS archives"}
    if len(pairs) > 1:
        return {**base, "status": "ambiguous_private_media_inputs"}

    try:
        with tempfile.TemporaryDirectory(prefix="glueyneo-mvs-") as temporary:
            normalized = Path(temporary) / "normalized.gnmv"
            command_is_current = (
                checked_synthetic_importer_command(importer, synthetic_identity)
                if synthetic_scope else
                checked_importer_command(importer, identity=production_identity))
            if command_is_current != importer_command:
                return {**base, "qualifier_build": "unchecked",
                        "status": "importer_identity_rejected"}
            if (not synthetic_scope and
                    checked_qualifier_command(identity=qualifier_identity) != qualifier_command):
                return {**base, "qualifier_build": "stale", "status": "qualifier_stale"}
            try:
                imported_result = execute(
                    [importer_command, "--selected", str(pairs[0][0]),
                     str(pairs[0][1]), str(normalized)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    check=False, timeout=IMPORT_TIMEOUT_SECONDS,
                )
            except subprocess.TimeoutExpired:
                return {**base, "status": "selected_media_import_timeout"}
            except KeyboardInterrupt:
                return {**base, "status": "selected_media_import_interrupted"}
            except OSError:
                return {**base, "status": "selected_media_import_failed"}
            if imported_result.returncode != 0:
                return {**base, "status": "selected_media_import_failed",
                        "import_error_class": import_error_class(imported_result.returncode)}
            if synthetic_scope:
                return {**base, "qualifier_build": "unchecked",
                        "status": "synthetic_importer_identity_verified",
                        "importer_identity_scope": "synthetic"}
            if checked_importer_command(importer, identity=production_identity) != importer_command:
                return {**base, "qualifier_build": "unchecked",
                        "status": "importer_identity_rejected"}
            if checked_qualifier_command(identity=qualifier_identity) != qualifier_command:
                return {**base, "qualifier_build": "stale", "status": "qualifier_stale"}
            base["qualification_invocation_state"] = "attempted"
            try:
                native_command = [qualifier_command, str(normalized)]
                if scripted_start:
                    native_command.extend(("--input-script", SCRIPTED_START_INPUT_SCRIPT))
                if frame_output_path is not None:
                    native_command.extend(("--frame-output",
                                           frame_output_path.as_posix()))
                if video_advance_frames != 0:
                    native_command.extend(("--video-advance-frames",
                                           str(video_advance_frames)))
                if video_state_diagnostic:
                    native_command.append("--video-state-diagnostic")
                execution = execute(
                    native_command, capture_output=True, text=True, check=False,
                    timeout=NATIVE_QUALIFICATION_TIMEOUT_SECONDS,
                )
            except KeyboardInterrupt:
                base["qualification_invocation_state"] = "uncertain"
                return {**base, "status": "native_qualification_interrupted"}
            except (OSError, subprocess.TimeoutExpired, UnicodeError):
                base["qualification_invocation_state"] = "uncertain"
                return {**base, "status": "native_qualification_failed"}
            try:
                output = execution.stdout
                stderr_output = getattr(execution, "stderr", "")
                if (not isinstance(output, str) or not isinstance(stderr_output, str) or
                        len(output.encode("utf-8")) +
                        len(stderr_output.encode("utf-8")) >
                        QUALIFICATION_REPORT_MAX_BYTES):
                    return {**base, "status": "native_qualification_output_limit"}
                decoded = json.loads(output)
                # A positive checkpoint is trustworthy only when the producer
                # itself exited successfully. Exit 1 is reserved for the
                # bounded native failure paths: execution diagnostics and
                # captured main-CPU bus faults classified as guest events.
                if execution.returncode != 0 and not (
                        execution.returncode == 1 and
                        isinstance(decoded, dict) and
                        (decoded.get("status") == "native_execution_error" or
                         (decoded.get("status") == "unsupported_guest_event" and
                          isinstance(decoded.get("native_failure"), dict)))):
                    return {**base, "status": "native_qualification_failed"}
                safe = safe_result(decoded)
                private_activity = None
                if video_state_diagnostic:
                    private_activity = _private_video_activity(stderr_output)
                    if private_activity is None:
                        return {**base, "status": "native_qualification_failed"}
                frame_reported = safe.get("frame_output_written") is True
                if frame_output_path is None:
                    if frame_reported:
                        return {**base, "status": "native_qualification_failed"}
                elif not frame_reported or not private_frame_is_valid(frame_output_path):
                    return {**base, "status": "native_qualification_failed"}
                result = {**safe, **base}
                if private_activity is not None:
                    result["private_video_activity"] = private_activity
                return result
            except UnicodeError:
                base["qualification_invocation_state"] = "uncertain"
                return {**base, "status": "native_qualification_failed"}
            except (json.JSONDecodeError, TypeError):
                return {**base, "status": "native_qualification_failed"}
    except OSError:
        return {**base, "status": "native_qualification_failed"}
# Local-only derived controls: name -> class token the importer must report.
# Only these tokens, never paths, member names or digests, reach the report.
NEGATIVE_EXPECTED = {
    "bios_absent": "missing_input",
    "game_member_removed": "unsupported_set",
    "bios_member_zeroed": "bios_incompatible",
    "bios_payload_flipped": "decompress_failed",
    "game_oversized": "limit_exceeded",
    "game_directory_truncated": "malformed",
}


def _rebuild_archive(source: Path, target: Path, *, drop: str | None = None,
                     zero: str | None = None) -> None:
    """Rewrite a ZIP as stored members, dropping or zero-filling one member."""
    with zipfile.ZipFile(source) as original, \
            zipfile.ZipFile(target, "w", compression=zipfile.ZIP_STORED,
                            allowZip64=False) as rebuilt:
        for item in original.infolist():
            if item.filename == drop:
                continue
            payload = bytes(item.file_size) if item.filename == zero else original.read(item)
            rebuilt.writestr(item.filename, payload)


def _flip_member_payload(source: Path, target: Path, member: str) -> None:
    """Copy a ZIP and flip one low bit in the first stored/compressed payload byte."""
    shutil.copyfile(source, target)
    with zipfile.ZipFile(source) as archive:
        info = archive.getinfo(member)
    with open(target, "r+b") as handle:
        handle.seek(info.header_offset + 26)
        name_length, extra_length = struct.unpack("<HH", handle.read(4))
        payload = info.header_offset + 30 + name_length + extra_length
        handle.seek(payload)
        first = handle.read(1)
        handle.seek(payload)
        handle.write(bytes([first[0] ^ 1]))


def _run_import(importer: list[str], game: Path, bios: Path, output: Path,
                identity_check=None) -> str:
    """Run the selected importer once; return a class token, never its output."""
    if identity_check is not None and not identity_check():
        raise ImporterIdentityChanged
    try:
        result = subprocess.run([*importer, "--selected", str(game), str(bios), str(output)],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                check=False, timeout=IMPORT_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return "import_timeout"
    except KeyboardInterrupt:
        return "import_interrupted"
    except OSError:
        return "importer_unavailable"
    produced = output.exists() or any(output.parent.glob(output.name + ".tmp-*"))
    for stray in [output, *output.parent.glob(output.name + ".tmp-*")]:
        stray.unlink(missing_ok=True)
    if result.returncode == 0:
        return "imported"
    return "partial_output" if produced else import_error_class(result.returncode)


def run_negative_controls(importer: list[str], game: Path, bios: Path,
                          workdir: Path, identity_check=None) -> tuple[dict[str, str], bool]:
    """Import the selected pair, then derive and classify each local control.

    Derived copies live only in `workdir`, are removed after their control and
    never alter the originals. Returns (token report, every expectation met).
    """
    report: dict[str, str] = {}
    output = workdir / "control.gnmv"
    positive = _run_import(importer, game, bios, output, identity_check)
    report["positive_import"] = positive
    ok = positive == "imported"
    if positive in {"import_timeout", "import_interrupted"}:
        return report, False
    def absent_bios(target: Path) -> tuple[Path, Path]:
        return game, target  # never created: a nonexistent BIOS path

    def member_removed(target: Path) -> tuple[Path, Path]:
        _rebuild_archive(game, target, drop="250-m1.m1")
        return target, bios

    def bios_zeroed(target: Path) -> tuple[Path, Path]:
        _rebuild_archive(bios, target, zero=BIOS_IDENTITY[0])
        return game, target

    def bios_flipped(target: Path) -> tuple[Path, Path]:
        _flip_member_payload(bios, target, BIOS_IDENTITY[0])
        return game, target

    def oversized(target: Path) -> tuple[Path, Path]:
        shutil.copyfile(game, target)
        os.truncate(target, MAX_ARCHIVE_BYTES + 1)
        return target, bios

    def directory_truncated(target: Path) -> tuple[Path, Path]:
        shutil.copyfile(game, target)
        os.truncate(target, game.stat().st_size - 4)
        return target, bios

    controls = {
        "bios_absent": absent_bios,
        "game_member_removed": member_removed,
        "bios_member_zeroed": bios_zeroed,
        "bios_payload_flipped": bios_flipped,
        "game_oversized": oversized,
        "game_directory_truncated": directory_truncated,
    }
    for name, derive in controls.items():
        derived = workdir / (name + ".zip")
        try:
            pair = derive(derived)
            token = _run_import(importer, pair[0], pair[1], output, identity_check)
        except (OSError, zipfile.BadZipFile, KeyError, struct.error):
            token = "derivation_failed"
        finally:
            derived.unlink(missing_ok=True)
        report[name] = token
        ok = ok and token == NEGATIVE_EXPECTED[name]
        if token in {"import_timeout", "import_interrupted"}:
            break
    return report, ok


def find_pairs(input_root: Path) -> list[tuple[Path, Path]]:
    """Return every (game, BIOS) pair that is identified and fits import limits."""
    archives = [path for path in input_root.iterdir()
                if path.is_file() and not path.is_symlink() and
                path.suffix.lower() == ".zip"]
    games = [path for path in archives if identify_archive(path) == "game"]
    bioses = [path for path in archives if identify_archive(path) == "bios"]
    expanded_sizes = {path: archive_expanded_size(path) for path in games + bioses}
    return [(game, bios) for game in games for bios in bioses
            if game != bios and pair_fits_import_limits(
                game.stat().st_size, bios.stat().st_size,
                expanded_sizes[game], expanded_sizes[bios])]


def write_report(report_path: Path, result: dict[str, object]) -> bool:
    temporary_report: Path | None = None
    try:
        payload = (json.dumps(result, sort_keys=True) + "\n").encode("utf-8")
        if len(payload) > QUALIFICATION_REPORT_MAX_BYTES:
            print("local qualification report exceeded the output limit")
            return False
        with tempfile.NamedTemporaryFile(
                mode="wb", dir=report_path.parent,
                prefix=".phase05-", suffix=".tmp", delete=False) as handle:
            temporary_report = Path(handle.name)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        # The same-directory hard link publishes complete contents atomically
        # and fails if the destination exists, preserving earlier diagnostics.
        os.link(temporary_report, report_path)
        temporary_report.unlink()
    except (OSError, TypeError, ValueError):
        if temporary_report is not None:
            temporary_report.unlink(missing_ok=True)
        print("local qualification report could not be written")
        return False
    return True


def negative_controls_main(input_root: Path, importer: str | Path | list[str] | None,
                          freshness=ensure_fresh_qualifier) -> int:
    report_path = invocation_report_path(NEGATIVE_REPORT)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    if not ignored(report_path):
        print("local qualification paths must be Git-ignored")
        return 2
    result: dict[str, object]
    ok = False
    freshness_result = freshness()
    qualifier_build = str(freshness_result)
    importer_identity = getattr(freshness_result, "importer_identity", None)
    if qualifier_build != "fresh":
        if qualifier_build == "unchecked":
            result = {
                "status": "importer_identity_rejected",
                "qualifier_build": qualifier_build,
                "retroarch_observation": "manual-only-unknown",
                "private_identity_recorded": False,
            }
        else:
            result = {
                "status": ("qualifier_build_failed" if qualifier_build == "build_failed"
                           else "qualifier_stale"),
                "qualifier_build": qualifier_build,
                "retroarch_observation": "manual-only-unknown",
                "private_identity_recorded": False,
            }
    elif (importer_command := checked_importer_command(
            importer, identity=importer_identity)) is None:
        qualifier_build = "unchecked"
        result = {
            "status": "importer_identity_rejected",
            "qualifier_build": qualifier_build,
            "retroarch_observation": "manual-only-unknown",
            "private_identity_recorded": False,
        }
    elif not input_root.is_dir():
        result = {"positive_import": "private_media_unavailable"}
    else:
        pairs = find_pairs(input_root)
        if len(pairs) == 0:
            result = {"positive_import": "no_supported_pair"}
        elif len(pairs) > 1:
            result = {"positive_import": "ambiguous_pairs"}
        else:
            identity_check = lambda: checked_importer_command(
                importer, identity=importer_identity) == importer_command
            if not identity_check():
                qualifier_build = "unchecked"
                result = {
                    "status": "importer_identity_rejected",
                    "qualifier_build": qualifier_build,
                    "retroarch_observation": "manual-only-unknown",
                    "private_identity_recorded": False,
                }
            else:
                with tempfile.TemporaryDirectory(prefix="glueyneo-negative-",
                                                 dir=report_path.parent) as temporary:
                    try:
                        result, ok = run_negative_controls(
                            [importer_command], pairs[0][0], pairs[0][1],
                            Path(temporary), identity_check=identity_check)
                    except ImporterIdentityChanged:
                        qualifier_build = "unchecked"
                        result = {
                            "status": "importer_identity_rejected",
                            "qualifier_build": qualifier_build,
                            "retroarch_observation": "manual-only-unknown",
                            "private_identity_recorded": False,
                        }
    result["qualifier_build"] = qualifier_build
    if not write_report(report_path, result):
        return 1
    return 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-root", default="local/roms")
    parser.add_argument("--report", default="local/qualification/phase05.json",
                        help="base name for an invocation-specific private report")
    parser.add_argument("--importer", default=DEFAULT_IMPORTER_ARGUMENT)
    parser.add_argument("--negative-controls", action="store_true",
                        help="derive local-only failing copies of the selected pair "
                             "and report only class tokens")
    parser.add_argument("--check-fresh", action="store_true",
                        help="rebuild selected qualifier targets and check executable identities")
    parser.add_argument("--scripted-start", action="store_true",
                        help="run the bounded documented coin/start input schedule")
    parser.add_argument("--video-advance-frames", type=int, default=0,
                        help="advance at most 600 idle frames after the BIOS entry predicate "
                             "before saving the private local image")
    parser.add_argument("--video-state-diagnostic", action="store_true",
                        help="retain the native guest-video activity diagnostic in the "
                             "ignored local report")
    args = parser.parse_args()
    if (args.video_advance_frames < 0 or
            args.video_advance_frames > MAX_VIDEO_ADVANCE_FRAMES or
            (args.scripted_start and args.video_advance_frames != 0)):
        parser.error("video frame advance must be 0-600 and cannot combine with --scripted-start")
    if args.video_state_diagnostic and (args.check_fresh or args.negative_controls):
        parser.error("video state diagnostic applies only to selected qualification")

    if args.check_fresh:
        importer_command = _canonical_importer_command(args.importer)
        if importer_command is None:
            print("importer_identity_rejected")
            return 1
        fresh = ensure_fresh_qualifier()
        if str(fresh) != "fresh":
            if str(fresh) == "unchecked":
                print("importer_identity_rejected")
                return 1
            print("qualifier stale" if str(fresh) == "stale" else "qualifier_build_failed")
            return 1
        if (checked_importer_command(
                args.importer, identity=getattr(fresh, "importer_identity", None)) !=
                importer_command):
            print("importer_identity_rejected")
            return 1
        if checked_qualifier_command(identity=getattr(fresh, "qualifier_identity", None)) is None:
            print("qualifier stale")
            return 1
        print("qualifier fresh")
        return 0

    input_root = Path(args.input_root)
    report_base = Path(args.report)
    if input_root.as_posix() != "local/roms" or \
            report_base.as_posix() != "local/qualification/phase05.json":
        parser.error("local qualification accepts only the ignored default paths")
    report_path = invocation_report_path(report_base)
    if Path("local").is_symlink() or Path("local/qualification").is_symlink():
        print("local qualification paths must be Git-ignored directories")
        return 2
    report_path.parent.mkdir(parents=True, exist_ok=True)
    frame_output_path = private_frame_path(report_path)
    if (not ignored(input_root) or not ignored(report_path) or
            not private_frame_path_is_safe(frame_output_path)):
        print("local qualification paths must be Git-ignored")
        return 2
    if args.negative_controls:
        return negative_controls_main(input_root, args.importer)
    if args.scripted_start:
        result = run_selected_qualification(input_root, args.importer,
                                            scripted_start=True,
                                            frame_output_path=frame_output_path,
                                            video_state_diagnostic=args.video_state_diagnostic)
    else:
        result = run_selected_qualification(input_root, args.importer,
                                            frame_output_path=frame_output_path,
                                            video_advance_frames=args.video_advance_frames,
                                            video_state_diagnostic=args.video_state_diagnostic)

    if not write_report(report_path, result):
        return 1
    return 0 if (result.get("status") == "attract_start" and
                 result.get("guest_executed") is True and
                 (not args.scripted_start or
                  result.get("input_response") == "observed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
