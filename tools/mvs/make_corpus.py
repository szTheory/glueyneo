#!/usr/bin/env python3
"""Deterministic offline MVS corpus generator.

This tool is the single source of truth for the versioned, path-free set
manifests, the generated C compatibility tables and the compact ``GNSET`` v1
catalog descriptor. It reads only the pinned public MAME metadata vendored
under ``corpus/source/`` and the hand-authored ``corpus/sets.json`` mapping.

No network access, no third-party package and no runtime JSON parser is
involved. ``verify`` regenerates every artifact into a temporary directory and
compares bytes, so any hand edit or non-determinism fails closed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import struct
import sys
import tempfile
import xml.etree.ElementTree as ElementTree
from pathlib import Path


PIN_REVISION = "31e52312c59e4d60d70235118bcbccd220f5232e"
XML_RELATIVE = "hash/neogeo.xml"
CPP_RELATIVE = "src/mame/snk/neogeo.cpp"
XML_BYTES = 861653
XML_SHA256 = "7a5336c9d4f337f2cc41a1171ac2a5fa9464662e59b2c1d1133bdbc27fe42402"
CPP_BYTES = 795545
CPP_SHA256 = "77324df687d4cf49c6874a9f83d6253a69f7db59404b878a51685850207afc97"
SHARED_ROWS_RELATIVE = "neogeo-shared-rows.txt"
# The tracked declaration extraction is bound to its own bytes as well as the
# full upstream file, so a hand edit cannot silently change the shared member
# identities while the manifests still cite the pinned neogeo.cpp digest.
SHARED_ROWS_BYTES = 4997
SHARED_ROWS_SHA256 = "2b632bcbe9b3c7ebf75705cd59c8272acf1485613a10d99080cbbcc87f61cd76"

# Verbatim declaration ranges in the pinned neogeo.cpp. Kept here so the
# extraction is reproducible and reviewable.
NEOGEO_BIOS_LINES = (2253, 2293)
NEO_BIOS_AUDIO_128K_LINES = (2304, 2310)
ROM_Y_ZOOM_LINES = (2368, 2370)

SHARED_ROW_NAMES = ("sp-s2.sp1", "sm1.sm1", "000-lo.lo")

# The five existing public C tables are the compatibility oracle. This fixed
# order is also the global candidate numbering used by the test-only identity
# seam: MSX 0, LB2 13, lresort 27, neobombe 36, lastblad 45.
SET_ORDER = (
    "mslugx", "lastbld2", "lresort", "neobombe", "lastblad",
    "aof", "blazstar", "fatfury1", "kof2002", "kof98", "magdrop3",
    "mslug", "pulstar", "samsho2", "shocktr2", "turfmast",
    "garou", "lbowling", "mslug3", "sengoku3",
)
ORACLE_SET_ORDER = SET_ORDER[:5]

ROLE_BY_DATAAREA = {
    "maincpu": "program",
    "fixed": "fixed",
    "audiocpu": "audio_program",
    "audiocrypt": "audio_program",
    "ymsnd:adpcma": "samples",
    "sprites": "sprites",
    "audiobios": "audio_bios",
    "spritegen:zoomy": "y_zoom",
}
# Dataareas that carry descriptors but never a bundle role.
OPTIONAL_DATAAREAS = ("ymsnd:adpcmb",)
BOARD_DATAAREAS = ("mcu",)
ROLE_NUMBER = {
    "bios": 1,
    "program": 2,
    "fixed": 3,
    "audio_program": 4,
    "samples": 5,
    "sprites": 6,
    "audio_bios": 7,
    "y_zoom": 8,
}
# Append-only: existing ids 0-3 keep their numbers; 4-9 are added by phase 24.
TRANSFORM_NUMBER = {
    "copy": 0, "word_swap": 1, "even": 2, "odd": 3,
    "word32_swap": 4, "word32": 5,
    "byte32_lane0": 6, "byte32_lane1": 7,
    "byte32_lane2": 8, "byte32_lane3": 9,
}
TRANSFORM_C_NAME = {
    "copy": "COPY", "word_swap": "WORD_SWAP", "even": "EVEN", "odd": "ODD",
    "word32_swap": "WORD32_SWAP", "word32": "WORD32",
    "byte32_lane0": "BYTE32_LANE0", "byte32_lane1": "BYTE32_LANE1",
    "byte32_lane2": "BYTE32_LANE2", "byte32_lane3": "BYTE32_LANE3",
}
# Whole-region transform ids. Append-only and separate from TRANSFORM_NUMBER:
# a region id is never a placement id, and vice versa.
REGION_TRANSFORM_NUMBER = {
    "cmc42_gfx": 0, "cmc50_gfx": 1, "sfix_generate": 2,
    "sfix_generate_512k": 3, "kof98_prot": 4, "sma_prot": 5,
    "k2k2_prot": 6, "cmc50_m1": 7,
}
REGION_TRANSFORM_C_NAME = {
    "cmc42_gfx": "CMC42_GFX", "cmc50_gfx": "CMC50_GFX",
    "sfix_generate": "SFIX_GENERATE",
    "sfix_generate_512k": "SFIX_GENERATE_512K",
    "kof98_prot": "KOF98_PROT", "sma_prot": "SMA_PROT",
    "k2k2_prot": "K2K2_PROT", "cmc50_m1": "CMC50_M1",
}
# Only the CMC gfx transforms consume a key byte. Every other transform must
# carry a zero key so a stray value cannot silently change the applied bytes.
REGION_TRANSFORMS_WITH_KEY = ("cmc42_gfx", "cmc50_gfx")
# Sizes a CMC gfx transform must never accept: their geometry is not a plain
# power-of-two word span.
CMC_FORBIDDEN_SIZES = (0x3000000, 0x6000000)
MAX_REGION_TRANSFORMS_PER_SET = 8
# Written-span stride: how many destination bytes one source byte occupies.
SPAN_FACTOR = {
    "copy": 1, "word_swap": 1, "even": 2, "odd": 2,
    "word32": 2, "word32_swap": 2,
    "byte32_lane0": 4, "byte32_lane1": 4,
    "byte32_lane2": 4, "byte32_lane3": 4,
}
# The named loadflag table. A flag absent here fails generation; there is no
# copy fallback. Structural flags are named so they can be rejected explicitly.
LOADFLAG_TABLE = {
    None: "copy",
    "load16_word": "copy",
    "load16_word_swap": "word_swap",
    "load16_byte": "even",
    "load32_byte": "byte32_lane0",
    "load32_word": "word32",
    "load32_word_swap": "word32_swap",
    "continue": "continue",
    "fill": "fill",
    "ignore": "ignore",
}
STRUCTURAL_LOADFLAGS = ("continue", "fill", "ignore")
PROFILE_NUMBER = {"shared": 0, "msx": 1, "lb2": 2, "generic": 3}
# The BIOS region is a fixed board capacity, not a member sum.
BIOS_REGION_BYTES = 0x80000
SHARED_REGION_BYTES = 0x20000

GNSET_MAGIC = b"GNSET\0"
GNSET_VERSION = 1
GNSET_HEADER_BYTES = 64
GNSET_PROBE_BUDGET = 256
GNSET_SET_RECORD_BYTES = 44
GNSET_MEMBER_RECORD_BYTES = 44
GNSET_INDEX_RECORD_BYTES = 12
# v2 appends a placement section and a fill section after the index and
# extends the header to 72 bytes with the two counts.
GNSET_V2_VERSION = 2
GNSET_V2_HEADER_BYTES = 72
GNSET_PLACEMENT_RECORD_BYTES = 18
GNSET_FILL_RECORD_BYTES = 12
# v3 appends a region-transform section before the string blob and extends the
# header to 76 bytes with the region-transform count at offset 72.
GNSET_V3_VERSION = 3
GNSET_V3_HEADER_BYTES = 76
GNSET_REGION_TRANSFORM_RECORD_BYTES = 12

SCHEMA_NAME = "mvs-set-manifest/v3"
SCHEMA_VERSION = 3


class CorpusError(RuntimeError):
    """A deterministic generation or verification failure."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_json_bytes(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("utf-8")


def _hex(value: str) -> int:
    return int(value, 16)


def transform_for(loadflag: str | None, offset: int) -> str:
    if loadflag not in LOADFLAG_TABLE:
        raise CorpusError(f"unmapped loadflag {loadflag!r}")
    if loadflag in STRUCTURAL_LOADFLAGS:
        raise CorpusError(f"structural loadflag {loadflag!r} is not a member transform")
    transform = LOADFLAG_TABLE[loadflag]
    if loadflag == "load16_byte":
        return "even" if offset % 2 == 0 else "odd"
    if loadflag == "load32_byte":
        return f"byte32_lane{offset % 4}"
    return transform


def destination_for(offset: int, transform: str) -> int:
    # Even/odd byte lanes write to the even base address; 32-bit interleaves
    # write at a four-byte-aligned base (the lane is carried by the transform
    # name or the destination bit); every other transform writes at the offset.
    if transform in ("even", "odd"):
        return offset & ~1
    if transform.startswith("byte32_lane") or transform in ("word32", "word32_swap"):
        return offset & ~3
    return offset


def _placement(source_offset: int, size: int, destination: int,
               transform: str) -> dict[str, object]:
    if source_offset < 0 or size <= 0 or destination < 0:
        raise CorpusError("member placement is out of range")
    if transform not in TRANSFORM_NUMBER:
        raise CorpusError(f"member placement has an unknown transform {transform!r}")
    return {
        "source_offset": source_offset,
        "size": size,
        "destination": destination,
        "transform": transform,
    }


def _member(name: str, size: int, crc: str, sha1: str, role: str,
            placements: list[dict[str, object]]) -> dict[str, object]:
    if re.fullmatch(r"[0-9a-f]{8}", crc) is None:
        raise CorpusError(f"member {name} has a malformed CRC-32")
    if re.fullmatch(r"[0-9a-f]{40}", sha1) is None:
        raise CorpusError(f"member {name} has a malformed SHA-1")
    if not placements:
        raise CorpusError(f"member {name} has no placements")
    if sum(int(item["size"]) for item in placements) != size:
        raise CorpusError(f"member {name} placements do not sum to its size")
    cursor = 0
    for item in sorted(placements, key=lambda entry: int(entry["source_offset"])):
        if int(item["source_offset"]) != cursor:
            raise CorpusError(f"member {name} placements do not cover its source")
        cursor += int(item["size"])
    if cursor != size:
        raise CorpusError(f"member {name} placements do not cover its source")
    return {
        "name": name,
        "size": size,
        "crc32": crc,
        "sha1": sha1,
        "role": role,
        "placements": placements,
    }


def _first_placement(member: dict[str, object]) -> dict[str, object]:
    return member["placements"][0]


def _parse_dataarea(area: str, dataarea: ElementTree.Element,
                    members: list[dict[str, object]],
                    fills: list[dict[str, object]],
                    optional: list[dict[str, object]],
                    board_roles: list[dict[str, object]],
                    annotations: dict[str, object]) -> None:
    if area in OPTIONAL_DATAAREAS:
        for rom in dataarea.findall("rom"):
            optional.append({
                "name": rom.get("name", ""),
                "size": _hex(rom.get("size", "0x0")),
                "crc32": rom.get("crc", ""),
                "sha1": rom.get("sha1", ""),
                "role": "adpcmb",
            })
        return
    if area in BOARD_DATAAREAS:
        board_roles.append({
            "role": area,
            "size": _hex(dataarea.get("size", "0x0")),
            "load": False,
        })
        return
    role = ROLE_BY_DATAAREA.get(area)
    if role is None:
        raise CorpusError(f"unmapped dataarea {area!r}")
    if area == "audiocrypt":
        annotations["audio_protection"] = "k2k2-deferred"

    entries = list(dataarea.findall("rom"))
    index = 0
    while index < len(entries):
        rom = entries[index]
        loadflag = rom.get("loadflag")
        if loadflag == "fill":
            size = _hex(rom.get("size", "0x0"))
            value = _hex(rom.get("value", "0x0")) if rom.get("value") is not None else 0
            fills.append({"role": role, "size": size, "value": value})
            index += 1
            continue
        if loadflag == "ignore":
            raise CorpusError("a configured set uses an ignore loadflag")
        if loadflag == "continue":
            raise CorpusError("a continue loadflag has no preceding member")
        transform = transform_for(loadflag, _hex(rom.get("offset", "0x0")))
        chain: list[tuple[ElementTree.Element, str]] = [(rom, transform)]
        index += 1
        while index < len(entries) and entries[index].get("loadflag") == "continue":
            chain.append((entries[index], chain[-1][1]))
            index += 1
        placements: list[dict[str, object]] = []
        source_offset = 0
        total_size = 0
        for entry, entry_transform in chain:
            entry_size = _hex(entry.get("size", "0x0"))
            placements.append(_placement(
                source_offset, entry_size,
                destination_for(_hex(entry.get("offset", "0x0")), entry_transform),
                entry_transform))
            source_offset += entry_size
            total_size += entry_size
        members.append(_member(
            rom.get("name", ""),
            total_size,
            rom.get("crc", ""),
            rom.get("sha1", ""),
            role,
            placements,
        ))


def parse_xml(xml_path: Path, wanted: set[str]) -> dict[str, dict[str, object]]:
    root = ElementTree.parse(xml_path).getroot()
    if root.tag != "softwarelist":
        raise CorpusError("pinned metadata root is not a softwarelist")
    result: dict[str, dict[str, object]] = {}
    for software in root.findall("software"):
        name = software.get("name")
        if name is None or name not in wanted:
            continue
        members: list[dict[str, object]] = []
        fills: list[dict[str, object]] = []
        optional: list[dict[str, object]] = []
        board_roles: list[dict[str, object]] = []
        annotations: dict[str, object] = {}
        for part in software.findall("part"):
            for dataarea in part.findall("dataarea"):
                area = dataarea.get("name")
                if area is None:
                    raise CorpusError(f"set {name} has an unnamed dataarea")
                try:
                    _parse_dataarea(area, dataarea, members, fills, optional,
                                    board_roles, annotations)
                except CorpusError as error:
                    raise CorpusError(f"set {name}: {error}") from error
        result[name] = {
            "members": members,
            "fills": fills,
            "optional_members": optional,
            "board_roles": board_roles,
            "annotations": annotations,
        }
    return result


def parse_system_bios(shared_path: Path) -> dict[str, object]:
    text = shared_path.read_text(encoding="utf-8")
    match = re.search(
        r'ROM_SYSTEM_BIOS\(\s*(\d+),\s*"euro",\s*"([^"]+)"\s*\)', text)
    if match is None:
        raise CorpusError("the pinned extraction has no Europe MVS 2 system BIOS row")
    return {"id": "euro", "display_name": match.group(2),
            "index": int(match.group(1))}


def parse_shared_rows(shared_path: Path) -> list[dict[str, object]]:
    text = shared_path.read_text(encoding="utf-8")
    rows: list[dict[str, object]] = []
    for name in SHARED_ROW_NAMES:
        match = re.search(
            r'"' + re.escape(name) + r'"[^\n]*?CRC\(([0-9a-f]{8})\)\s*SHA1\(([0-9a-f]{40})\)',
            text)
        if match is None:
            raise CorpusError(f"shared row {name} is absent from the pinned extraction")
        size_match = re.search(
            r'"' + re.escape(name) + r'"[^\n]*?0x[0-9a-fA-F]+,\s*(0x[0-9a-fA-F]+),',
            text)
        if size_match is None:
            raise CorpusError(f"shared row {name} has no declared size")
        if name == "sp-s2.sp1":
            role, transform = "bios", "word_swap"
        elif name == "sm1.sm1":
            role, transform = "audio_bios", "copy"
        else:
            role, transform = "y_zoom", "copy"
        rows.append(_member(name, _hex(size_match.group(1)), match.group(1), match.group(2),
                            role,
                            [_placement(0, _hex(size_match.group(1)), 0, transform)]))
    return rows


def region_sizes(members: list[dict[str, object]],
                 fills: list[dict[str, object]]) -> dict[str, int]:
    """Written-span extent per role, not the member-size sum.

    Each placement writes ``size * stride(transform)`` bytes starting at its
    destination; a fill contributes its declared size. The region is the
    maximum end offset across both, so a gap or a single-lane member sizes
    correctly instead of summing source bytes.
    """
    sizes: dict[str, int] = {}
    for member in members:
        role = str(member["role"])
        for placement in member["placements"]:
            span = int(placement["size"]) * SPAN_FACTOR[str(placement["transform"])]
            end = int(placement["destination"]) + span
            sizes[role] = max(sizes.get(role, 0), end)
    for fill in fills:
        role = str(fill["role"])
        sizes[role] = max(sizes.get(role, 0), int(fill["size"]))
    return sizes


def _positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _power_of_two_words(size: int) -> bool:
    """True when the CMC module accepts `size`.

    The pinned algorithm works on 32-bit longwords, so the size must be a
    multiple of 4 and its longword count a power of two. The generator, the
    catalog loader and the module share this predicate; a size that only the
    generator accepted would load and then fail at import.
    """
    if size <= 0 or size % 4 != 0:
        return False
    words = size // 4
    return words != 0 and (words & (words - 1)) == 0


def resolve_region_transforms(set_id: str, declared: object,
                              sizes: dict[str, int]) -> list[dict[str, object]]:
    """Resolve and validate one set's declared whole-region transform list.

    Every rejection is a ``CorpusError`` raised before any artifact is
    written. There is no default transform and no copy fallback: an absent or
    unknown name fails closed. ``sizes`` is the final written-span extent per
    role, including the shared board capacities.
    """
    if declared is None:
        declared = []
    if not isinstance(declared, list):
        raise CorpusError(f"set {set_id}: transforms is not a list")
    if len(declared) > MAX_REGION_TRANSFORMS_PER_SET:
        raise CorpusError(
            f"set {set_id}: more than {MAX_REGION_TRANSFORMS_PER_SET} region transforms")
    resolved: list[dict[str, object]] = []
    seen_roles: set[str] = set()
    for item in declared:
        if not isinstance(item, dict):
            raise CorpusError(f"set {set_id}: region transform entry is malformed")
        name = item.get("transform")
        if name not in REGION_TRANSFORM_NUMBER:
            raise CorpusError(
                f"set {set_id}: unknown region transform {name!r}")
        role = item.get("role")
        if role not in ROLE_NUMBER:
            raise CorpusError(
                f"set {set_id}: transform {name} has an unknown target role {role!r}")
        if role not in sizes:
            raise CorpusError(
                f"set {set_id}: transform {name} target role {role} is absent from the set")
        source_role = item.get("source_role", role)
        if source_role not in ROLE_NUMBER:
            raise CorpusError(
                f"set {set_id}: transform {name} has an unknown source role {source_role!r}")
        if source_role not in sizes:
            raise CorpusError(
                f"set {set_id}: transform {name} source role {source_role} is absent from the set")
        if name == "sfix_generate" and source_role == role:
            raise CorpusError(
                f"set {set_id}: sfix_generate needs a source role distinct from {role}")
        if role in seen_roles:
            raise CorpusError(
                f"set {set_id}: duplicate region transform target role {role}")
        seen_roles.add(role)
        key = item.get("key", 0)
        if not isinstance(key, int) or isinstance(key, bool) or not 0 <= key <= 255:
            raise CorpusError(
                f"set {set_id}: transform {name} key must be an integer 0-255")
        if name not in REGION_TRANSFORMS_WITH_KEY and key != 0:
            raise CorpusError(
                f"set {set_id}: transform {name} takes no key but declares {key}")
        size = item.get("size", sizes[role])
        if not _positive_int(size):
            raise CorpusError(
                f"set {set_id}: transform {name} size must be a positive integer")
        if size > sizes[role]:
            raise CorpusError(
                f"set {set_id}: transform {name} size exceeds the {role} region")
        if name == "sfix_generate":
            if size % 32 != 0:
                raise CorpusError(
                    f"set {set_id}: sfix_generate size must be a multiple of 32")
            if size > sizes[source_role]:
                raise CorpusError(
                    f"set {set_id}: sfix_generate size exceeds the {source_role} region")
        elif name == "sfix_generate_512k":
            if size % 32 != 0:
                raise CorpusError(
                    f"set {set_id}: sfix_generate_512k size must be a multiple of 32")
        elif name in REGION_TRANSFORMS_WITH_KEY:
            if size != sizes[role]:
                raise CorpusError(
                    f"set {set_id}: {name} size must equal the {role} region")
            if size in CMC_FORBIDDEN_SIZES:
                raise CorpusError(
                    f"set {set_id}: {name} does not accept size 0x{size:x}")
            if not _power_of_two_words(size):
                raise CorpusError(
                    f"set {set_id}: {name} size must be a multiple of 4 with a "
                    f"power-of-two longword count")
        resolved.append({
            "role": role,
            "source_role": source_role,
            "transform": name,
            "key": key,
            "size": size,
        })
    return resolved


def _provenance(declaration: str) -> dict[str, object]:
    return {
        "source": "mame",
        "revision": PIN_REVISION,
        "hash_file": XML_RELATIVE,
        "hash_file_bytes": XML_BYTES,
        "hash_file_sha256": XML_SHA256,
        "declaration": declaration,
        "declaration_file": CPP_RELATIVE,
        "declaration_file_bytes": CPP_BYTES,
        "declaration_file_sha256": CPP_SHA256,
        "licenses": ["CC0-1.0 (hash/neogeo.xml)", "BSD-3-Clause (src/mame/snk/neogeo.cpp)"],
    }


def load_config(config_path: Path) -> dict[str, object]:
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise CorpusError("corpus set config is unreadable or malformed") from error
    if config.get("schema") != "mvs-corpus-sets/v1":
        raise CorpusError("corpus set config schema is not mvs-corpus-sets/v1")
    return config


def build_model(source_dir: Path, config_path: Path) -> dict[str, object]:
    xml_path = source_dir / XML_RELATIVE
    shared_path = source_dir / SHARED_ROWS_RELATIVE
    if sha256_file(xml_path) != XML_SHA256 or xml_path.stat().st_size != XML_BYTES:
        raise CorpusError("pinned hash/neogeo.xml does not match its recorded identity")
    if not shared_path.is_file():
        raise CorpusError("pinned shared-row extraction is unreadable")
    if (sha256_file(shared_path) != SHARED_ROWS_SHA256 or
            shared_path.stat().st_size != SHARED_ROWS_BYTES):
        raise CorpusError(
            "pinned shared-row extraction does not match its recorded identity")

    config = load_config(config_path)
    bios_config = config.get("bios")
    if not isinstance(bios_config, dict):
        raise CorpusError("corpus set config has no bios block")
    sets_config = config.get("sets")
    if not isinstance(sets_config, list):
        raise CorpusError("corpus set config has no sets list")
    wanted = {str(entry.get("software", entry.get("set_id")))
              for entry in sets_config if isinstance(entry, dict)}
    software = parse_xml(xml_path, wanted)
    shared = parse_shared_rows(shared_path)
    system_bios = parse_system_bios(shared_path)

    by_id: dict[str, dict[str, object]] = {}
    for entry in sets_config:
        if not isinstance(entry, dict):
            raise CorpusError("corpus set config entry is malformed")
        set_id = str(entry.get("set_id"))
        if set_id in by_id:
            raise CorpusError(f"corpus set config repeats set {set_id}")
        by_id[set_id] = entry
    configured = [str(entry["set_id"]) for entry in sets_config]
    if configured != [set_id for set_id in SET_ORDER if set_id in by_id]:
        raise CorpusError("corpus set config must list oracle sets in the fixed global order")
    if not configured:
        raise CorpusError("corpus set config lists no sets")

    sets: list[dict[str, object]] = []
    for set_id in configured:
        entry = by_id[set_id]
        software_name = str(entry.get("software", set_id))
        if software_name not in software:
            raise CorpusError(f"pinned metadata is missing set {software_name}")
        parsed = software[software_name]
        members = parsed["members"]
        fills = parsed["fills"]
        sizes = region_sizes(members, fills)
        # Shared board capacities are always present so the catalog and the
        # importer agree on the audio-BIOS and Y-zoom regions.
        sizes["audio_bios"] = max(sizes.get("audio_bios", 0), SHARED_REGION_BYTES)
        sizes["y_zoom"] = max(sizes.get("y_zoom", 0), SHARED_REGION_BYTES)
        transforms = resolve_region_transforms(set_id, entry.get("transforms"), sizes)
        regions = [{"role": role, "size": sizes[role]} for role in
                   ("program", "fixed", "audio_program", "samples", "sprites",
                    "audio_bios", "y_zoom") if role in sizes]
        sets.append({
            "kind": "set",
            "set_id": set_id,
            "display_name": str(entry["display_name"]),
            "profile": str(entry["profile"]),
            "c_table": str(entry["c_table"]),
            "declaration": str(entry["declaration"]),
            "bios_ref": str(bios_config["set_id"]),
            "regions": regions,
            "fills": fills,
            "optional_members": parsed["optional_members"],
            "board_roles": parsed["board_roles"],
            "transforms": transforms,
            "annotations": parsed["annotations"],
            "members": members,
        })

    bios_sizes = {"bios": BIOS_REGION_BYTES, "audio_bios": SHARED_REGION_BYTES,
                  "y_zoom": SHARED_REGION_BYTES}
    bios = {
        "kind": "bios",
        "set_id": str(bios_config["set_id"]),
        "display_name": str(bios_config["display_name"]),
        "profile": "shared",
        "c_table": None,
        "declaration": "NEOGEO_BIOS / NEO_BIOS_AUDIO_128K / ROM_Y_ZOOM",
        "bios_ref": None,
        "system_bios": system_bios,
        "regions": [{"role": role, "size": bios_sizes[role]}
                    for role in ("bios", "audio_bios", "y_zoom")],
        "fills": [],
        "optional_members": [],
        "board_roles": [],
        "transforms": [],
        "members": shared,
    }
    return {"sets": sets, "bios": bios}


def manifest_for(entry: dict[str, object]) -> dict[str, object]:
    manifest: dict[str, object] = {
        "schema": SCHEMA_NAME,
        "schema_version": SCHEMA_VERSION,
        "kind": entry["kind"],
        "set_id": entry["set_id"],
        "display_name": entry["display_name"],
        "profile": entry["profile"],
        "provenance": _provenance(str(entry["declaration"])),
        "regions": entry["regions"],
        "fills": entry["fills"],
        "optional_members": entry["optional_members"],
        "board_roles": entry["board_roles"],
        "transforms": entry.get("transforms", []),
        "members": entry["members"],
    }
    if entry["kind"] == "set":
        manifest["bios_ref"] = entry["bios_ref"]
    else:
        manifest["system_bios"] = entry["system_bios"]
    annotations = entry.get("annotations")
    if annotations:
        manifest["annotations"] = annotations
    return manifest


def generate_manifests(model: dict[str, object]) -> dict[str, bytes]:
    outputs: dict[str, bytes] = {}
    for entry in model["sets"]:
        outputs[f"{entry['set_id']}.json"] = canonical_json_bytes(manifest_for(entry))
    bios = model["bios"]
    outputs[f"bios-{bios['set_id']}.json"] = canonical_json_bytes(manifest_for(bios))
    return outputs


def _c_member(member: dict[str, object]) -> str:
    role = ROLE_NUMBER[str(member["role"])]
    placement = _first_placement(member)
    transform = TRANSFORM_C_NAME[str(placement["transform"])]
    return (f'    {{"{member["name"]}", 0x{int(member["size"]):08x}u, {role}u, '
            f'0x{int(placement["destination"]):08x}u, TRANSFORM_{transform}, '
            f'0x{member["crc32"]}u, "{member["sha1"]}"}}')


def generate_table_include(model: dict[str, object]) -> bytes:
    lines = [
        "/* Generated by tools/mvs/make_corpus.py from pinned MAME metadata.",
        " * Do not edit; regenerate with `python3 tools/mvs/make_corpus.py generate-catalog`.",
        " * Field order matches the host `source_member` struct. */",
        "",
    ]
    for entry in model["sets"]:
        name = f"gn_generated_{entry['c_table']}"
        lines.append(f"static const source_member {name}[] = {{")
        for member in entry["members"]:
            lines.append(_c_member(member) + ",")
        lines.append("};")
        lines.append("")
    shared = {str(member["role"]): member for member in model["bios"]["members"]}
    for role, name in (("bios", "gn_generated_selected_bios"),
                       ("audio_bios", "gn_generated_selected_audio_bios"),
                       ("y_zoom", "gn_generated_selected_y_zoom")):
        member = shared[role]
        role_number = ROLE_NUMBER[role]
        placement = _first_placement(member)
        transform = TRANSFORM_C_NAME[str(placement["transform"])]
        lines.append(f"static const source_member {name} = {{")
        lines.append(f'    "{member["name"]}", 0x{int(member["size"]):08x}u, {role_number}u, '
                     f'0x{int(placement["destination"]):08x}u, TRANSFORM_{transform}, '
                     f'0x{member["crc32"]}u, "{member["sha1"]}"}};')
        lines.append("")
    return ("\n".join(lines).rstrip("\n") + "\n").encode("utf-8")


def _string_blob(values: list[str]) -> tuple[bytes, dict[str, tuple[int, int]]]:
    unique = sorted(set(values))
    blob = bytearray()
    offsets: dict[str, tuple[int, int]] = {}
    for value in unique:
        encoded = value.encode("utf-8")
        offsets[value] = (len(blob), len(encoded))
        blob.extend(encoded)
        blob.append(0)
    return bytes(blob), offsets


def generate_catalog(model: dict[str, object]) -> bytes:
    catalog_sets = list(model["sets"]) + [model["bios"]]
    names: list[str] = [str(entry["set_id"]) for entry in catalog_sets]
    members_flat: list[tuple[int, dict[str, object]]] = []
    for set_index, entry in enumerate(catalog_sets):
        for member in entry["members"]:
            names.append(str(member["name"]))
            members_flat.append((set_index, member))
    blob, offsets = _string_blob(names)

    set_records = bytearray()
    member_offset = 0
    for entry in catalog_sets:
        set_id = str(entry["set_id"])
        id_off, id_len = offsets[set_id]
        region_sizes = [0] * 8
        if entry["kind"] == "set":
            region_sizes[ROLE_NUMBER["bios"] - 1] = BIOS_REGION_BYTES
        for region in entry["regions"]:
            region_sizes[ROLE_NUMBER[str(region["role"])] - 1] = int(region["size"])
        set_records.extend(struct.pack(
            "<HHBBH8II", id_off, id_len, PROFILE_NUMBER[str(entry["profile"])],
            len(entry["members"]), member_offset, *region_sizes, 0))
        member_offset += len(entry["members"])

    member_records = bytearray()
    for set_index, member in members_flat:
        name = str(member["name"])
        name_off, name_len = offsets[name]
        sha1 = bytes.fromhex(str(member["sha1"]))
        placement = _first_placement(member)
        member_records.extend(struct.pack(
            "<HHII20sBBHII", name_off, name_len, int(member["size"]),
            int(str(member["crc32"]), 16), sha1, ROLE_NUMBER[str(member["role"])],
            TRANSFORM_NUMBER[str(placement["transform"])], set_index,
            int(placement["destination"]), 0))

    index_rows = sorted(
        (int(member["size"]), int(str(member["crc32"]), 16), index)
        for index, (_, member) in enumerate(members_flat))
    index_records = bytearray()
    for size, crc, member_index in index_rows:
        index_records.extend(struct.pack("<IIHH", size, crc, member_index, 0))

    body = bytes(set_records + member_records + index_records + blob)
    header = struct.pack(
        "<6sHHIIIIIH32s", GNSET_MAGIC, GNSET_VERSION, 0, GNSET_HEADER_BYTES,
        len(catalog_sets), len(members_flat), len(index_rows), len(blob),
        GNSET_PROBE_BUDGET, hashlib.sha256(body).digest())
    return header + body


def _region_size_array(entry: dict[str, object]) -> list[int]:
    sizes = [0] * 8
    if entry["kind"] == "set":
        sizes[ROLE_NUMBER["bios"] - 1] = BIOS_REGION_BYTES
    for region in entry["regions"]:
        sizes[ROLE_NUMBER[str(region["role"])] - 1] = int(region["size"])
    return sizes


def _is_new_set(entry: dict[str, object]) -> bool:
    return entry["kind"] == "set" and str(entry["set_id"]) not in ORACLE_SET_ORDER


def generate_catalog_v2(model: dict[str, object]) -> bytes:
    catalog_sets = list(model["sets"]) + [model["bios"]]
    names: list[str] = [str(entry["set_id"]) for entry in catalog_sets]
    members_flat: list[tuple[int, dict[str, object]]] = []
    for set_index, entry in enumerate(catalog_sets):
        for member in entry["members"]:
            names.append(str(member["name"]))
            members_flat.append((set_index, member))
    blob, offsets = _string_blob(names)

    set_records = bytearray()
    member_offset = 0
    for entry in catalog_sets:
        set_id = str(entry["set_id"])
        id_off, id_len = offsets[set_id]
        set_records.extend(struct.pack(
            "<HHBBH8II", id_off, id_len, PROFILE_NUMBER[str(entry["profile"])],
            len(entry["members"]), member_offset, *_region_size_array(entry), 0))
        member_offset += len(entry["members"])

    member_records = bytearray()
    for set_index, member in members_flat:
        name = str(member["name"])
        name_off, name_len = offsets[name]
        placement = _first_placement(member)
        member_records.extend(struct.pack(
            "<HHII20sBBHII", name_off, name_len, int(member["size"]),
            int(str(member["crc32"]), 16), bytes.fromhex(str(member["sha1"])),
            ROLE_NUMBER[str(member["role"])],
            TRANSFORM_NUMBER[str(placement["transform"])], set_index,
            int(placement["destination"]), 0))

    index_rows = sorted(
        (int(member["size"]), int(str(member["crc32"]), 16), index)
        for index, (_, member) in enumerate(members_flat))
    index_records = bytearray()
    for size, crc, member_index in index_rows:
        index_records.extend(struct.pack("<IIHH", size, crc, member_index, 0))

    placement_records = bytearray()
    placement_count = 0
    for member_index, (set_index, member) in enumerate(members_flat):
        if not _is_new_set(catalog_sets[set_index]):
            continue
        for placement in member["placements"]:
            placement_records.extend(struct.pack(
                "<HIIIB3x", member_index, int(placement["source_offset"]),
                int(placement["size"]), int(placement["destination"]),
                TRANSFORM_NUMBER[str(placement["transform"])]))
            placement_count += 1

    fill_records = bytearray()
    fill_count = 0
    for set_index, entry in enumerate(catalog_sets):
        for fill in entry["fills"]:
            fill_records.extend(struct.pack(
                "<HBxIB3x", set_index, ROLE_NUMBER[str(fill["role"])],
                int(fill["size"]), int(fill["value"])))
            fill_count += 1

    body = bytes(set_records + member_records + index_records
                 + placement_records + fill_records + blob)
    header = struct.pack(
        "<6sHHIIIIIH32sII", GNSET_MAGIC, GNSET_V2_VERSION, 0,
        GNSET_V2_HEADER_BYTES, len(catalog_sets), len(members_flat),
        len(index_rows), len(blob), GNSET_PROBE_BUDGET,
        hashlib.sha256(body).digest(), placement_count, fill_count)
    return header + body


def generate_catalog_v3(model: dict[str, object]) -> bytes:
    catalog_sets = list(model["sets"]) + [model["bios"]]
    names: list[str] = [str(entry["set_id"]) for entry in catalog_sets]
    members_flat: list[tuple[int, dict[str, object]]] = []
    for set_index, entry in enumerate(catalog_sets):
        for member in entry["members"]:
            names.append(str(member["name"]))
            members_flat.append((set_index, member))
    blob, offsets = _string_blob(names)

    set_records = bytearray()
    member_offset = 0
    for entry in catalog_sets:
        set_id = str(entry["set_id"])
        id_off, id_len = offsets[set_id]
        set_records.extend(struct.pack(
            "<HHBBH8II", id_off, id_len, PROFILE_NUMBER[str(entry["profile"])],
            len(entry["members"]), member_offset, *_region_size_array(entry), 0))
        member_offset += len(entry["members"])

    member_records = bytearray()
    for set_index, member in members_flat:
        name = str(member["name"])
        name_off, name_len = offsets[name]
        placement = _first_placement(member)
        member_records.extend(struct.pack(
            "<HHII20sBBHII", name_off, name_len, int(member["size"]),
            int(str(member["crc32"]), 16), bytes.fromhex(str(member["sha1"])),
            ROLE_NUMBER[str(member["role"])],
            TRANSFORM_NUMBER[str(placement["transform"])], set_index,
            int(placement["destination"]), 0))

    index_rows = sorted(
        (int(member["size"]), int(str(member["crc32"]), 16), index)
        for index, (_, member) in enumerate(members_flat))
    index_records = bytearray()
    for size, crc, member_index in index_rows:
        index_records.extend(struct.pack("<IIHH", size, crc, member_index, 0))

    placement_records = bytearray()
    placement_count = 0
    for member_index, (set_index, member) in enumerate(members_flat):
        if not _is_new_set(catalog_sets[set_index]):
            continue
        for placement in member["placements"]:
            placement_records.extend(struct.pack(
                "<HIIIB3x", member_index, int(placement["source_offset"]),
                int(placement["size"]), int(placement["destination"]),
                TRANSFORM_NUMBER[str(placement["transform"])]))
            placement_count += 1

    fill_records = bytearray()
    fill_count = 0
    for set_index, entry in enumerate(catalog_sets):
        for fill in entry["fills"]:
            fill_records.extend(struct.pack(
                "<HBxIB3x", set_index, ROLE_NUMBER[str(fill["role"])],
                int(fill["size"]), int(fill["value"])))
            fill_count += 1

    region_records = bytearray()
    region_count = 0
    for set_index, entry in enumerate(catalog_sets):
        for transform in entry.get("transforms", []):
            region_records.extend(struct.pack(
                "<HBBBBHI", set_index,
                ROLE_NUMBER[str(transform["role"])],
                ROLE_NUMBER[str(transform["source_role"])],
                REGION_TRANSFORM_NUMBER[str(transform["transform"])],
                int(transform["key"]), 0, int(transform["size"])))
            region_count += 1

    body = bytes(set_records + member_records + index_records
                 + placement_records + fill_records + region_records + blob)
    header = struct.pack(
        "<6sHHIIIIIH32sIII", GNSET_MAGIC, GNSET_V3_VERSION, 0,
        GNSET_V3_HEADER_BYTES, len(catalog_sets), len(members_flat),
        len(index_rows), len(blob), GNSET_PROBE_BUDGET,
        hashlib.sha256(body).digest(), placement_count, fill_count,
        region_count)
    return header + body


def _c_placement_rows(model: dict[str, object]) -> tuple[list[str], dict[str, tuple[int, int]]]:
    catalog_sets = list(model["sets"]) + [model["bios"]]
    rows: list[str] = []
    offsets: dict[str, tuple[int, int]] = {}
    running = 0
    member_index = 0
    for entry in catalog_sets:
        set_id = str(entry["set_id"])
        start = running
        for member in entry["members"]:
            if _is_new_set(entry):
                for placement in member["placements"]:
                    transform = TRANSFORM_C_NAME[str(placement["transform"])]
                    rows.append(
                        f"    {{{member_index}u, 0x{int(placement['source_offset']):08x}u, "
                        f"0x{int(placement['size']):08x}u, "
                        f"0x{int(placement['destination']):08x}u, TRANSFORM_{transform}}}")
                    running += 1
            member_index += 1
        offsets[set_id] = (start, running - start)
    return rows, offsets


def _c_fill_rows(model: dict[str, object]) -> tuple[list[str], dict[str, tuple[int, int]]]:
    catalog_sets = list(model["sets"]) + [model["bios"]]
    rows: list[str] = []
    offsets: dict[str, tuple[int, int]] = {}
    running = 0
    for set_index, entry in enumerate(catalog_sets):
        set_id = str(entry["set_id"])
        start = running
        for fill in entry["fills"]:
            rows.append(
                f"    {{{set_index}u, {ROLE_NUMBER[str(fill['role'])]}u, "
                f"0x{int(fill['size']):08x}u, {int(fill['value'])}u}}")
            running += 1
        offsets[set_id] = (start, running - start)
    return rows, offsets


def generate_table_include_v2(model: dict[str, object]) -> bytes:
    catalog_sets = list(model["sets"]) + [model["bios"]]
    new_sets = [entry for entry in model["sets"] if _is_new_set(entry)]
    placement_rows, placement_offsets = _c_placement_rows(model)
    fill_rows, fill_offsets = _c_fill_rows(model)

    lines = [
        "/* Generated by tools/mvs/make_corpus.py from pinned MAME metadata.",
        " * Do not edit; regenerate with `python3 tools/mvs/make_corpus.py generate-catalog`.",
        " * The five frozen tables are included exactly once; the extended catalog",
        " * follows. The shared BIOS set record is last and exposes its rows through",
        " * gn_generated_bios_members rather than a contiguous member array. */",
        "",
        '#include "mvs_set_tables_v1.inc"',
        "",
    ]
    for entry in new_sets:
        name = f"gn_generated_{entry['c_table']}"
        lines.append(f"static const source_member {name}[] = {{")
        for member in entry["members"]:
            lines.append(_c_member(member) + ",")
        lines.append("};")
        lines.append("")

    lines.append("static const gn_mvs_catalog_placement gn_generated_placements[] = {")
    if placement_rows:
        lines.extend(row + "," for row in placement_rows)
    else:
        lines.append("    {0u, 0u, 0u, 0u, TRANSFORM_COPY},")
    lines.append("};")
    lines.append("")

    lines.append("static const gn_mvs_catalog_fill gn_generated_fills[] = {")
    if fill_rows:
        lines.extend(row + "," for row in fill_rows)
    else:
        lines.append("    {0u, 0u, 0u, 0u},")
    lines.append("};")
    lines.append("")

    lines.append("static const gn_mvs_catalog_member *const gn_generated_bios_members[] = {")
    lines.append("    &gn_generated_selected_bios,")
    lines.append("    &gn_generated_selected_audio_bios,")
    lines.append("    &gn_generated_selected_y_zoom,")
    lines.append("};")
    lines.append("")

    member_offset = 0
    lines.append("static const gn_mvs_catalog_set gn_generated_sets[] = {")
    for entry in catalog_sets:
        set_id = str(entry["set_id"])
        profile = PROFILE_NUMBER[str(entry["profile"])]
        profile_name = {
            0: "GN_MVS_CATALOG_PROFILE_SHARED",
            1: "GN_MVS_CATALOG_PROFILE_MSX",
            2: "GN_MVS_CATALOG_PROFILE_LB2",
            3: "GN_MVS_CATALOG_PROFILE_GENERIC",
        }[profile]
        if entry["kind"] == "bios":
            members_name = "NULL"
        else:
            members_name = f"gn_generated_{entry['c_table']}"
        placement_start, placement_count = placement_offsets[set_id]
        fill_start, fill_count = fill_offsets[set_id]
        placement_ptr = ("NULL" if placement_count == 0
                         else f"gn_generated_placements + {placement_start}u")
        fill_ptr = ("NULL" if fill_count == 0
                    else f"gn_generated_fills + {fill_start}u")
        region = ", ".join(f"0x{value:08x}u" for value in _region_size_array(entry))
        lines.append(
            f'    {{.set_id = "{set_id}", .profile = {profile_name},')
        lines.append(
            f"     .member_count = {len(entry['members'])}u, "
            f".first_member = {member_offset}u,")
        lines.append(f"     .members = {members_name},")
        lines.append(f"     .region_size = {{{region}}},")
        lines.append(
            f"     .placements = {placement_ptr}, .placement_count = {placement_count}u,")
        lines.append(f"     .fills = {fill_ptr}, .fill_count = {fill_count}u}},")
        member_offset += len(entry["members"])
    lines.append("};")
    lines.append("")

    members_flat = [(set_index, member) for set_index, entry in enumerate(catalog_sets)
                    for member in entry["members"]]
    index_rows = sorted(
        (int(member["size"]), int(str(member["crc32"]), 16), index)
        for index, (_, member) in enumerate(members_flat))
    lines.append("static const gn_mvs_catalog_index gn_generated_index[] = {")
    for size, crc, member_index in index_rows:
        lines.append(f"    {{0x{size:08x}u, 0x{crc:08x}u, {member_index}u, 0u}},")
    lines.append("};")
    lines.append("")

    lines.append("static const gn_mvs_set_catalog gn_generated_catalog = {")
    lines.append("    gn_generated_sets,")
    lines.append("    sizeof(gn_generated_sets) / sizeof(gn_generated_sets[0]),")
    lines.append("    gn_generated_bios_members,")
    lines.append("    sizeof(gn_generated_bios_members) / sizeof(gn_generated_bios_members[0]),")
    bios_first_member = sum(len(entry["members"]) for entry in model["sets"])
    lines.append(f"    {bios_first_member}u,")
    lines.append("    gn_generated_index,")
    lines.append("    sizeof(gn_generated_index) / sizeof(gn_generated_index[0]),")
    lines.append("    GN_MVS_CATALOG_PROBE_BUDGET,")
    lines.append("};")
    return ("\n".join(lines).rstrip("\n") + "\n").encode("utf-8")


def _c_region_transform_rows(
        model: dict[str, object]) -> tuple[list[str], dict[str, tuple[int, int]]]:
    catalog_sets = list(model["sets"]) + [model["bios"]]
    rows: list[str] = []
    offsets: dict[str, tuple[int, int]] = {}
    running = 0
    for set_index, entry in enumerate(catalog_sets):
        set_id = str(entry["set_id"])
        start = running
        for transform in entry.get("transforms", []):
            name = REGION_TRANSFORM_C_NAME[str(transform["transform"])]
            rows.append(
                f"    {{{set_index}u, {ROLE_NUMBER[str(transform['role'])]}u, "
                f"{ROLE_NUMBER[str(transform['source_role'])]}u, "
                f"TRANSFORM_REGION_{name}, {int(transform['key'])}u, "
                f"0x{int(transform['size']):08x}u}}")
            running += 1
        offsets[set_id] = (start, running - start)
    return rows, offsets


def generate_table_include_v3(model: dict[str, object]) -> bytes:
    catalog_sets = list(model["sets"]) + [model["bios"]]
    new_sets = [entry for entry in model["sets"] if _is_new_set(entry)]
    placement_rows, placement_offsets = _c_placement_rows(model)
    fill_rows, fill_offsets = _c_fill_rows(model)
    region_rows, region_offsets = _c_region_transform_rows(model)

    lines = [
        "/* Generated by tools/mvs/make_corpus.py from pinned MAME metadata.",
        " * Do not edit; regenerate with `python3 tools/mvs/make_corpus.py generate`.",
        " * The five frozen tables are included exactly once; the extended catalog",
        " * follows. The shared BIOS set record is last and exposes its rows through",
        " * gn_generated_bios_members rather than a contiguous member array. The",
        " * region-transform rows are applied once per set after every member. */",
        "",
        '#include "mvs_set_tables_v1.inc"',
        "",
    ]
    for entry in new_sets:
        name = f"gn_generated_{entry['c_table']}"
        lines.append(f"static const source_member {name}[] = {{")
        for member in entry["members"]:
            lines.append(_c_member(member) + ",")
        lines.append("};")
        lines.append("")

    lines.append("static const gn_mvs_catalog_placement gn_generated_placements[] = {")
    if placement_rows:
        lines.extend(row + "," for row in placement_rows)
    else:
        lines.append("    {0u, 0u, 0u, 0u, TRANSFORM_COPY},")
    lines.append("};")
    lines.append("")

    lines.append("static const gn_mvs_catalog_fill gn_generated_fills[] = {")
    if fill_rows:
        lines.extend(row + "," for row in fill_rows)
    else:
        lines.append("    {0u, 0u, 0u, 0u},")
    lines.append("};")
    lines.append("")

    lines.append(
        "static const gn_mvs_catalog_region_transform gn_generated_region_transforms[] = {")
    if region_rows:
        lines.extend(row + "," for row in region_rows)
    else:
        lines.append("    {0u, 0u, 0u, TRANSFORM_REGION_CMC42_GFX, 0u, 0u},")
    lines.append("};")
    lines.append("")

    lines.append("static const gn_mvs_catalog_member *const gn_generated_bios_members[] = {")
    lines.append("    &gn_generated_selected_bios,")
    lines.append("    &gn_generated_selected_audio_bios,")
    lines.append("    &gn_generated_selected_y_zoom,")
    lines.append("};")
    lines.append("")

    member_offset = 0
    lines.append("static const gn_mvs_catalog_set gn_generated_sets[] = {")
    for entry in catalog_sets:
        set_id = str(entry["set_id"])
        profile = PROFILE_NUMBER[str(entry["profile"])]
        profile_name = {
            0: "GN_MVS_CATALOG_PROFILE_SHARED",
            1: "GN_MVS_CATALOG_PROFILE_MSX",
            2: "GN_MVS_CATALOG_PROFILE_LB2",
            3: "GN_MVS_CATALOG_PROFILE_GENERIC",
        }[profile]
        if entry["kind"] == "bios":
            members_name = "NULL"
        else:
            members_name = f"gn_generated_{entry['c_table']}"
        placement_start, placement_count = placement_offsets[set_id]
        fill_start, fill_count = fill_offsets[set_id]
        region_start, region_count = region_offsets[set_id]
        placement_ptr = ("NULL" if placement_count == 0
                         else f"gn_generated_placements + {placement_start}u")
        fill_ptr = ("NULL" if fill_count == 0
                    else f"gn_generated_fills + {fill_start}u")
        region_ptr = ("NULL" if region_count == 0
                      else f"gn_generated_region_transforms + {region_start}u")
        region = ", ".join(f"0x{value:08x}u" for value in _region_size_array(entry))
        lines.append(
            f'    {{.set_id = "{set_id}", .profile = {profile_name},')
        lines.append(
            f"     .member_count = {len(entry['members'])}u, "
            f".first_member = {member_offset}u,")
        lines.append(f"     .members = {members_name},")
        lines.append(f"     .region_size = {{{region}}},")
        lines.append(
            f"     .placements = {placement_ptr}, .placement_count = {placement_count}u,")
        lines.append(f"     .fills = {fill_ptr}, .fill_count = {fill_count}u,")
        lines.append(
            f"     .region_transforms = {region_ptr}, "
            f".region_transform_count = {region_count}u}},")
        member_offset += len(entry["members"])
    lines.append("};")
    lines.append("")

    members_flat = [(set_index, member) for set_index, entry in enumerate(catalog_sets)
                    for member in entry["members"]]
    index_rows = sorted(
        (int(member["size"]), int(str(member["crc32"]), 16), index)
        for index, (_, member) in enumerate(members_flat))
    lines.append("static const gn_mvs_catalog_index gn_generated_index[] = {")
    for size, crc, member_index in index_rows:
        lines.append(f"    {{0x{size:08x}u, 0x{crc:08x}u, {member_index}u, 0u}},")
    lines.append("};")
    lines.append("")

    lines.append("static const gn_mvs_set_catalog gn_generated_catalog = {")
    lines.append("    gn_generated_sets,")
    lines.append("    sizeof(gn_generated_sets) / sizeof(gn_generated_sets[0]),")
    lines.append("    gn_generated_bios_members,")
    lines.append("    sizeof(gn_generated_bios_members) / sizeof(gn_generated_bios_members[0]),")
    bios_first_member = sum(len(entry["members"]) for entry in model["sets"])
    lines.append(f"    {bios_first_member}u,")
    lines.append("    gn_generated_index,")
    lines.append("    sizeof(gn_generated_index) / sizeof(gn_generated_index[0]),")
    lines.append("    GN_MVS_CATALOG_PROBE_BUDGET,")
    lines.append("};")
    return ("\n".join(lines).rstrip("\n") + "\n").encode("utf-8")


def generate_all(source_dir: Path, config_path: Path) -> tuple[dict[str, bytes], bytes, bytes]:
    model = build_model(source_dir, config_path)
    return generate_manifests(model), generate_table_include(model), generate_catalog(model)


def generate_v2_all(source_dir: Path,
                    config_path: Path) -> tuple[dict[str, bytes], bytes, bytes]:
    model = build_model(source_dir, config_path)
    return (generate_manifests(model), generate_table_include_v2(model),
            generate_catalog_v2(model))


def generate_v3_all(source_dir: Path,
                    config_path: Path) -> tuple[dict[str, bytes], bytes, bytes]:
    model = build_model(source_dir, config_path)
    return (generate_manifests(model), generate_table_include_v3(model),
            generate_catalog_v3(model))


def _write_outputs(manifests: dict[str, bytes], table: bytes, catalog: bytes,
                   manifests_dir: Path, tables_path: Path, catalog_path: Path,
                   table_v3: bytes | None = None,
                   catalog_v3: bytes | None = None,
                   tables_v3_path: Path | None = None,
                   catalog_v3_path: Path | None = None) -> None:
    manifests_dir.mkdir(parents=True, exist_ok=True)
    for name, data in manifests.items():
        (manifests_dir / name).write_bytes(data)
    tables_path.parent.mkdir(parents=True, exist_ok=True)
    tables_path.write_bytes(table)
    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_path.write_bytes(catalog)
    if table_v3 is not None and tables_v3_path is not None:
        tables_v3_path.parent.mkdir(parents=True, exist_ok=True)
        tables_v3_path.write_bytes(table_v3)
    if catalog_v3 is not None and catalog_v3_path is not None:
        catalog_v3_path.parent.mkdir(parents=True, exist_ok=True)
        catalog_v3_path.write_bytes(catalog_v3)


def command_generate(args: argparse.Namespace) -> int:
    model = build_model(args.source, args.config)
    manifests = generate_manifests(model)
    table = generate_table_include_v2(model)
    catalog = generate_catalog_v2(model)
    table_v3 = generate_table_include_v3(model)
    catalog_v3 = generate_catalog_v3(model)
    _write_outputs(manifests, table, catalog, args.manifests, args.tables,
                   args.catalog, table_v3, catalog_v3, args.tables_v3,
                   args.catalog_v3)
    result: dict[str, object] = {"outcome": "pass", "manifests": sorted(manifests),
                                 "catalog_sha256": sha256_bytes(catalog),
                                 "catalog_v3_sha256": sha256_bytes(catalog_v3)}
    if args.oracle_config is not None:
        _, oracle_table, oracle_catalog = generate_all(args.source, args.oracle_config)
        args.oracle_tables.parent.mkdir(parents=True, exist_ok=True)
        args.oracle_tables.write_bytes(oracle_table)
        args.oracle_catalog.parent.mkdir(parents=True, exist_ok=True)
        args.oracle_catalog.write_bytes(oracle_catalog)
        result["oracle_catalog_sha256"] = sha256_bytes(oracle_catalog)
    print(json.dumps(result, sort_keys=True))
    return 0


def _compare_file(path: Path, expected: bytes, label: str,
                  failures: list[str]) -> None:
    if not path.is_file():
        failures.append(f"{label} missing")
    elif path.read_bytes() != expected:
        failures.append(f"{label} drift")


def command_verify(args: argparse.Namespace) -> int:
    model = build_model(args.source, args.config)
    manifests = generate_manifests(model)
    table = generate_table_include_v2(model)
    catalog = generate_catalog_v2(model)
    table_v3 = generate_table_include_v3(model)
    catalog_v3 = generate_catalog_v3(model)
    failures: list[str] = []
    for name, expected in sorted(manifests.items()):
        path = args.manifests / name
        if not path.is_file():
            failures.append(f"manifest missing: {name}")
        elif path.read_bytes() != expected:
            failures.append(f"manifest drift: {name}")
    _compare_file(args.tables, table, "catalog include", failures)
    _compare_file(args.catalog, catalog, "catalog", failures)
    _compare_file(args.tables_v3, table_v3, "v3 catalog include", failures)
    _compare_file(args.catalog_v3, catalog_v3, "v3 catalog", failures)
    result: dict[str, object] = {"outcome": "pass", "manifests": sorted(manifests),
                                 "catalog_sha256": sha256_bytes(catalog),
                                 "catalog_v3_sha256": sha256_bytes(catalog_v3)}
    if args.oracle_config is not None:
        _, oracle_table, oracle_catalog = generate_all(args.source, args.oracle_config)
        _compare_file(args.oracle_tables, oracle_table, "oracle table include", failures)
        _compare_file(args.oracle_catalog, oracle_catalog, "oracle catalog", failures)
        result["oracle_catalog_sha256"] = sha256_bytes(oracle_catalog)
    if failures:
        for failure in failures:
            print(f"DRIFT {failure}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


def _extract_declaration(cpp_lines: list[str], line_range: tuple[int, int]) -> str:
    start, end = line_range
    return "\n".join(cpp_lines[start - 1:end]) + "\n"


def command_extract_source(args: argparse.Namespace) -> int:
    if args.from_upstream is not None:
        xml_path = args.from_upstream / XML_RELATIVE
        cpp_path = args.from_upstream / CPP_RELATIVE
    else:
        if args.xml is None or args.cpp is None:
            raise CorpusError("extract-source needs --from-upstream or both --xml and --cpp")
        xml_path = args.xml
        cpp_path = args.cpp
    if sha256_file(xml_path) != XML_SHA256 or xml_path.stat().st_size != XML_BYTES:
        raise CorpusError("source hash/neogeo.xml does not match the recorded pin")
    if sha256_file(cpp_path) != CPP_SHA256 or cpp_path.stat().st_size != CPP_BYTES:
        raise CorpusError("source neogeo.cpp does not match the recorded pin")

    out = args.out
    (out / "hash").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(xml_path, out / XML_RELATIVE)
    cpp_lines = cpp_path.read_text(encoding="utf-8").splitlines()
    blocks = [
        ("NEOGEO_BIOS", NEOGEO_BIOS_LINES),
        ("NEO_BIOS_AUDIO_128K", NEO_BIOS_AUDIO_128K_LINES),
        ("ROM_Y_ZOOM", ROM_Y_ZOOM_LINES),
    ]
    header = [
        "Pinned MAME shared BIOS/audio-BIOS/Y-zoom declaration extraction.",
        f"Upstream: {CPP_RELATIVE} at {PIN_REVISION}",
        f"Full-file bytes: {CPP_BYTES}",
        f"Full-file SHA-256: {CPP_SHA256}",
        "License: BSD-3-Clause (MAME)",
        "Source line ranges: " + ", ".join(
            f"{name} {start}-{end}" for name, (start, end) in blocks),
        "This is a verbatim declaration extraction. It is public metadata, not a",
        "redistribution grant for game media or BIOS images.",
        "",
    ]
    parts = ["\n".join(header)]
    for name, line_range in blocks:
        parts.append(f"/* {name} */")
        parts.append(_extract_declaration(cpp_lines, line_range))
    (out / SHARED_ROWS_RELATIVE).write_text("\n".join(parts), encoding="utf-8")
    extracted = out / SHARED_ROWS_RELATIVE
    if (sha256_file(extracted) != SHARED_ROWS_SHA256 or
            extracted.stat().st_size != SHARED_ROWS_BYTES):
        raise CorpusError(
            "extracted shared rows do not match the recorded identity")
    print(json.dumps({"outcome": "pass", "xml_sha256": XML_SHA256,
                      "cpp_sha256": CPP_SHA256}, sort_keys=True))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    extract = subparsers.add_parser("extract-source",
                                    help="vendor the pinned public MAME metadata")
    extract.add_argument("--from-upstream", type=Path,
                         help="local MAME source root containing hash/neogeo.xml and src/mame/snk/neogeo.cpp")
    extract.add_argument("--xml", type=Path)
    extract.add_argument("--cpp", type=Path)
    extract.add_argument("--out", type=Path, required=True)
    extract.set_defaults(func=command_extract_source)

    def add_common(sub: argparse.ArgumentParser) -> None:
        sub.add_argument("--source", type=Path, default=Path("corpus/source/mame-31e52312"))
        sub.add_argument("--config", type=Path, default=Path("corpus/sets.json"))
        sub.add_argument("--manifests", type=Path, default=Path("corpus/manifests"))
        sub.add_argument("--tables", type=Path,
                         default=Path("corpus/generated/mvs_set_catalog_v2.inc"))
        sub.add_argument("--catalog", type=Path,
                         default=Path("corpus/generated/gnset-v2.bin"))
        sub.add_argument("--tables-v3", type=Path,
                         default=Path("corpus/generated/mvs_set_catalog_v3.inc"))
        sub.add_argument("--catalog-v3", type=Path,
                         default=Path("corpus/generated/gnset-v3.bin"))
        sub.add_argument("--oracle-config", type=Path, default=None,
                         help="frozen five-set config that regenerates the v1 oracle")
        sub.add_argument("--oracle-tables", type=Path,
                         default=Path("corpus/generated/mvs_set_tables_v1.inc"))
        sub.add_argument("--oracle-catalog", type=Path,
                         default=Path("corpus/generated/gnset-v1.bin"))

    for name, func in (("generate-manifests", command_generate),
                       ("generate-catalog", command_generate),
                       ("generate", command_generate)):
        sub = subparsers.add_parser(name)
        add_common(sub)
        sub.set_defaults(func=func)

    verify = subparsers.add_parser("verify", help="regenerate and compare every artifact")
    add_common(verify)
    verify.set_defaults(func=command_verify)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except CorpusError as error:
        print(f"CORPUS_ERROR {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
