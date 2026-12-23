#!/usr/bin/env python3
"""Generation, catalog-agreement, id-parity and no-set-id checks for v3.

The test is deliberately dependency-free: standard-library Python only. It
binds the Python region-transform id table to the C macros, every manifest
transform to a generated catalog record, every invalid descriptor class to a
``CorpusError`` with no artifact written, and the runtime C to the rule that no
corpus set id may appear as a per-title branch.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/mvs"))
import cmc_reference  # noqa: E402
import make_corpus  # noqa: E402

CONFIG = ROOT / "corpus/sets.json"
SOURCE = ROOT / "corpus/source/mame-31e52312"
MANIFESTS = ROOT / "corpus/manifests"
CATALOG_V3 = ROOT / "corpus/generated/gnset-v3.bin"
CATALOG_V3_INCLUDE = ROOT / "corpus/generated/mvs_set_catalog_v3.inc"
HEADER = ROOT / "src/host/mvs_set_catalog.h"
CMC_TABLES = ROOT / "corpus/generated/neogeo_cmc_tables.h"
CMC_VECTORS = ROOT / "tests/mvs/cmc_vectors.h"
CMC_TABLES_BYTES = 30823
CMC_TABLES_SHA256 = "fb2e227a916412178f992b9eb44ec0ed25dc23fb3de2d681190ba33712ede310"
CMC_VECTORS_BYTES = 104978
CMC_VECTORS_SHA256 = "6b54255763e860089d4eec9dba580bc1f516bab81cf49532aff00795ce16c110"

REGION_NAME_BY_ID = {value: name for name, value in
                     make_corpus.REGION_TRANSFORM_NUMBER.items()}
ROLE_NAME_BY_ID = {value: name for name, value in make_corpus.ROLE_NUMBER.items()}

V3_HEADER = struct.Struct("<6sHHIIIIIH32sIII")
V3_HEADER_BYTES = 76
SET_RECORD_BYTES = 44
MEMBER_RECORD_BYTES = 44
INDEX_RECORD_BYTES = 12
PLACEMENT_RECORD_BYTES = 18
FILL_RECORD_BYTES = 12
REGION_RECORD_BYTES = 12
REGION_RECORD = struct.Struct("<HBBBBHI")

# Final written-span extents used by the generation controls.
SIZES = {
    "bios": 0x80000,
    "program": 0x200000,
    "fixed": 0x20000,
    "audio_program": 0x20000,
    "samples": 0x400000,
    "sprites": 0x800000,
    "audio_bios": 0x20000,
    "y_zoom": 0x20000,
}


def _manifests() -> dict[str, dict]:
    return {manifest["set_id"]: manifest
            for manifest in (json.loads(path.read_text(encoding="utf-8"))
                             for path in sorted(MANIFESTS.glob("*.json")))}


def _parse_v3(data: bytes) -> tuple[dict, list[str], list[dict], bytes]:
    values = V3_HEADER.unpack_from(data, 0)
    keys = ("magic", "version", "flags", "header_bytes", "set_count",
            "member_count", "index_count", "string_bytes", "probe_budget",
            "body_sha", "placement_count", "fill_count", "region_count")
    header = dict(zip(keys, values))
    body = data[header["header_bytes"]:]
    set_records = 0
    member_records = set_records + header["set_count"] * SET_RECORD_BYTES
    index_records = member_records + header["member_count"] * MEMBER_RECORD_BYTES
    placement_records = index_records + header["index_count"] * INDEX_RECORD_BYTES
    fill_records = placement_records + header["placement_count"] * PLACEMENT_RECORD_BYTES
    region_records = fill_records + header["fill_count"] * FILL_RECORD_BYTES
    blob_offset = region_records + header["region_count"] * REGION_RECORD_BYTES
    blob = body[blob_offset:blob_offset + header["string_bytes"]]

    set_ids: list[str] = []
    for index in range(header["set_count"]):
        id_offset, id_length = struct.unpack_from("<HH", body,
                                                  index * SET_RECORD_BYTES)
        set_ids.append(blob[id_offset:id_offset + id_length].decode("utf-8"))

    records: list[dict] = []
    for index in range(header["region_count"]):
        offset = region_records + index * REGION_RECORD_BYTES
        (set_index, role, source_role, transform, key, flags, size) = \
            REGION_RECORD.unpack_from(body, offset)
        records.append({
            "set_index": set_index,
            "role": role,
            "source_role": source_role,
            "transform": transform,
            "key": key,
            "flags": flags,
            "size": size,
        })
    return header, set_ids, records, body


def _strip_c(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    text = re.sub(r"^[ \t]*#[ \t]*include[^\n]*\n", "", text, flags=re.MULTILINE)
    return text


class RegionIdParityTests(unittest.TestCase):
    def test_python_ids_match_the_c_macros(self) -> None:
        text = HEADER.read_text(encoding="utf-8")
        macros = {name.lower(): int(value) for name, value in re.findall(
            r"#define\s+GN_MVS_REGION_TRANSFORM_([A-Z0-9_]+)\s+(\d+)u", text)}
        self.assertEqual(macros, make_corpus.REGION_TRANSFORM_NUMBER)
        self.assertIn("#define GN_MVS_REGION_TRANSFORM_UNKNOWN UINT32_MAX", text)

    def test_region_names_are_distinct_from_placement_names(self) -> None:
        self.assertEqual(len(set(make_corpus.REGION_TRANSFORM_NUMBER)),
                         len(make_corpus.REGION_TRANSFORM_NUMBER))
        self.assertFalse(set(make_corpus.REGION_TRANSFORM_NUMBER) &
                         set(make_corpus.TRANSFORM_NUMBER))
        self.assertEqual(len(set(make_corpus.REGION_TRANSFORM_C_NAME.values())),
                         len(make_corpus.REGION_TRANSFORM_NUMBER))


class CatalogAgreementTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data = CATALOG_V3.read_bytes()
        self.header, self.set_ids, self.records, self.body = _parse_v3(self.data)
        self.manifests = _manifests()

    def test_catalog_header_and_body_agree(self) -> None:
        header = self.header
        self.assertEqual(header["magic"], b"GNSET\0")
        self.assertEqual((header["version"], header["flags"], header["header_bytes"]),
                         (3, 0, V3_HEADER_BYTES))
        self.assertEqual(header["set_count"], len(self.set_ids))
        self.assertEqual(header["index_count"], header["member_count"])
        expected = (header["set_count"] * SET_RECORD_BYTES +
                    header["member_count"] * MEMBER_RECORD_BYTES +
                    header["index_count"] * INDEX_RECORD_BYTES +
                    header["placement_count"] * PLACEMENT_RECORD_BYTES +
                    header["fill_count"] * FILL_RECORD_BYTES +
                    header["region_count"] * REGION_RECORD_BYTES +
                    header["string_bytes"])
        self.assertEqual(len(self.body), expected)
        self.assertEqual(hashlib.sha256(self.body).digest(), header["body_sha"])

    def test_every_manifest_transform_has_a_catalog_record(self) -> None:
        expected: list[tuple] = []
        for set_id in self.set_ids:
            manifest = self.manifests[set_id]
            for transform in manifest["transforms"]:
                expected.append((
                    set_id,
                    transform["role"],
                    transform["source_role"],
                    transform["transform"],
                    transform["key"],
                    transform["size"],
                ))
        actual: list[tuple] = []
        for record in self.records:
            set_id = self.set_ids[record["set_index"]]
            actual.append((
                set_id,
                ROLE_NAME_BY_ID[record["role"]],
                ROLE_NAME_BY_ID[record["source_role"]],
                REGION_NAME_BY_ID[record["transform"]],
                record["key"],
                record["size"],
            ))
        self.assertEqual(actual, expected)

    def test_every_catalog_record_is_valid_and_ordered(self) -> None:
        previous = -1
        for record in self.records:
            self.assertIn(record["set_index"], range(len(self.set_ids)))
            self.assertIn(record["role"], ROLE_NAME_BY_ID)
            self.assertIn(record["source_role"], ROLE_NAME_BY_ID)
            self.assertIn(record["transform"], REGION_NAME_BY_ID)
            self.assertEqual(record["flags"], 0)
            self.assertGreaterEqual(record["set_index"], previous)
            previous = record["set_index"]


class Sengoku3DeclarationTests(unittest.TestCase):
    """The first protected board is admitted as data: two ordered records and a
    generated fixed layer that no member placement writes."""

    SET_ID = "sengoku3"
    SPRITES_SIZE = 0x2000000
    FIXED_SIZE = 0x20000

    def setUp(self) -> None:
        self.manifest = _manifests()[self.SET_ID]

    def test_manifest_declares_both_transforms_in_order(self) -> None:
        self.assertEqual(self.manifest["transforms"], [
            {"role": "sprites", "source_role": "sprites",
             "transform": "cmc42_gfx", "key": 254,
             "size": self.SPRITES_SIZE},
            {"role": "fixed", "source_role": "sprites",
             "transform": "sfix_generate", "key": 0,
             "size": self.FIXED_SIZE},
        ])

    def test_fixed_region_keeps_the_zero_fill_and_has_no_member_writer(self) -> None:
        self.assertEqual(self.manifest["fills"],
                         [{"role": "fixed", "size": self.FIXED_SIZE, "value": 0}])
        regions = {region["role"]: region["size"] for region in self.manifest["regions"]}
        self.assertEqual(regions["fixed"], self.FIXED_SIZE)
        self.assertEqual(regions["sprites"], self.SPRITES_SIZE)
        for member in self.manifest["members"]:
            self.assertNotEqual(member["role"], "fixed", member["name"])
        # The only declared writer of the final fixed bytes is the ordered
        # sfix_generate record reading the post-decrypt sprite tail.
        fixed_writers = [transform for transform in self.manifest["transforms"]
                         if transform["role"] == "fixed"]
        self.assertEqual([transform["transform"] for transform in fixed_writers],
                         ["sfix_generate"])

    def test_binary_catalog_carries_the_same_ordered_records(self) -> None:
        header, set_ids, records, _ = _parse_v3(CATALOG_V3.read_bytes())
        self.assertIn(self.SET_ID, set_ids)
        index = set_ids.index(self.SET_ID)
        actual = [(ROLE_NAME_BY_ID[record["role"]],
                   ROLE_NAME_BY_ID[record["source_role"]],
                   REGION_NAME_BY_ID[record["transform"]],
                   record["key"],
                   record["size"])
                  for record in records if record["set_index"] == index]
        self.assertEqual(actual, [
            ("sprites", "sprites", "cmc42_gfx", 254, self.SPRITES_SIZE),
            ("fixed", "sprites", "sfix_generate", 0, self.FIXED_SIZE),
        ])
        self.assertEqual(header["region_count"], len(records))

    def test_generated_include_carries_the_same_ordered_records(self) -> None:
        text = CATALOG_V3_INCLUDE.read_text(encoding="utf-8")
        block = re.search(
            r"static const gn_mvs_catalog_region_transform "
            r"gn_generated_region_transforms\[\]\s*=\s*\{(.*?)\};",
            text, re.DOTALL)
        self.assertIsNotNone(block)
        rows = re.findall(
            r"\{(\d+)u,\s*(\d+)u,\s*(\d+)u,\s*(TRANSFORM_REGION_[A-Z0-9_]+),\s*"
            r"(\d+)u,\s*(0x[0-9a-f]+)u\}", block.group(1))
        index = _parse_v3(CATALOG_V3.read_bytes())[1].index(self.SET_ID)
        actual = [(ROLE_NAME_BY_ID[int(role)], ROLE_NAME_BY_ID[int(source)],
                   name[len("TRANSFORM_REGION_"):].lower(), int(key), int(size, 16))
                  for set_index, role, source, name, key, size in rows
                  if int(set_index) == index]
        self.assertEqual(actual, [
            ("sprites", "sprites", "cmc42_gfx", 254, self.SPRITES_SIZE),
            ("fixed", "sprites", "sfix_generate", 0, self.FIXED_SIZE),
        ])


def _c_region_transform_table() -> dict[str, int]:
    """The named region-transform table with each id's implemented flag."""
    text = (ROOT / "src/host/mvs_set_catalog.c").read_text(encoding="utf-8")
    block = re.search(
        r"static const named_region_transform named_region_transforms\[\]\s*=\s*"
        r"\{(.*?)\};", text, re.DOTALL)
    if block is None:
        raise AssertionError("the C region-transform table is absent")
    rows = re.findall(
        r'\{"([a-z0-9_]+)",\s*GN_MVS_REGION_TRANSFORM_[A-Z0-9_]+,\s*([01])\}',
        block.group(1))
    return {name: int(implemented) for name, implemented in rows}


class DeferredBoardDeclarationTests(unittest.TestCase):
    """KOF98, Garou, Metal Slug 3 and KOF2002 declare the full
    recognized-unimplemented transform set their pinned boards require, so
    every one of them fails closed at import instead of being admitted with
    encrypted program or sprite bytes."""

    SPRITES_SIZE = 0x4000000
    DEFERRED_IDS = ("sfix_generate_512k", "kof98_prot", "sma_prot",
                    "k2k2_prot", "cmc50_m1")
    EXPECTED = {
        "kof98": [
            {"role": "program", "source_role": "program",
             "transform": "kof98_prot", "key": 0, "size": 0x600000},
        ],
        "garou": [
            {"role": "program", "source_role": "program",
             "transform": "sma_prot", "key": 0, "size": 0x900000},
            {"role": "sprites", "source_role": "sprites",
             "transform": "cmc42_gfx", "key": 6, "size": 0x4000000},
            {"role": "fixed", "source_role": "sprites",
             "transform": "sfix_generate_512k", "key": 0, "size": 0x80000},
        ],
        "mslug3": [
            {"role": "program", "source_role": "program",
             "transform": "sma_prot", "key": 0, "size": 0x900000},
            {"role": "sprites", "source_role": "sprites",
             "transform": "cmc42_gfx", "key": 173, "size": 0x4000000},
            {"role": "fixed", "source_role": "sprites",
             "transform": "sfix_generate_512k", "key": 0, "size": 0x80000},
        ],
        "kof2002": [
            {"role": "program", "source_role": "program",
             "transform": "k2k2_prot", "key": 0, "size": 0x500000},
            {"role": "sprites", "source_role": "sprites",
             "transform": "cmc50_gfx", "key": 236, "size": 0x4000000},
            {"role": "audio_program", "source_role": "audio_program",
             "transform": "cmc50_m1", "key": 0, "size": 0x20000},
        ],
    }

    def setUp(self) -> None:
        self.manifests = _manifests()

    def test_each_deferred_board_declares_its_exact_transform_set(self) -> None:
        for set_id, expected in self.EXPECTED.items():
            with self.subTest(set_id=set_id):
                self.assertEqual(self.manifests[set_id]["transforms"], expected)

    def test_each_deferred_board_keeps_its_members_and_fills(self) -> None:
        # The declarations are additive: no member placement or fill changes.
        expected_fills = {
            "kof98": [],
            "garou": [{"role": "fixed", "size": 0x80000, "value": 0}],
            "mslug3": [{"role": "fixed", "size": 0x80000, "value": 0}],
            "kof2002": [{"role": "fixed", "size": 0x20000, "value": 0}],
        }
        for set_id, fills in expected_fills.items():
            with self.subTest(set_id=set_id):
                self.assertEqual(self.manifests[set_id]["fills"], fills)
        self.assertEqual(
            self.manifests["kof2002"]["annotations"],
            {"audio_protection": "k2k2-deferred"})

    def test_every_declared_id_exists_in_the_c_region_table(self) -> None:
        table = _c_region_transform_table()
        self.assertEqual(set(table), set(make_corpus.REGION_TRANSFORM_NUMBER))
        for set_id, expected in self.EXPECTED.items():
            for transform in expected:
                with self.subTest(set_id=set_id, transform=transform["transform"]):
                    self.assertIn(transform["transform"], table)

    def test_the_five_deferred_ids_remain_unimplemented(self) -> None:
        table = _c_region_transform_table()
        for name in self.DEFERRED_IDS:
            with self.subTest(transform=name):
                self.assertEqual(table[name], 0)
        # The two ids this phase did implement stay implemented.
        self.assertEqual(table["cmc42_gfx"], 1)
        self.assertEqual(table["cmc50_gfx"], 1)

    def test_catalog_and_include_carry_the_deferred_records(self) -> None:
        _, set_ids, records, _ = _parse_v3(CATALOG_V3.read_bytes())
        text = CATALOG_V3_INCLUDE.read_text(encoding="utf-8")
        block = re.search(
            r"static const gn_mvs_catalog_region_transform "
            r"gn_generated_region_transforms\[\]\s*=\s*\{(.*?)\};",
            text, re.DOTALL)
        self.assertIsNotNone(block)
        include_rows = re.findall(
            r"\{(\d+)u,\s*(\d+)u,\s*(\d+)u,\s*(TRANSFORM_REGION_[A-Z0-9_]+),\s*"
            r"(\d+)u,\s*(0x[0-9a-f]+)u\}", block.group(1))
        for set_id, expected in self.EXPECTED.items():
            with self.subTest(set_id=set_id):
                index = set_ids.index(set_id)
                actual = [(ROLE_NAME_BY_ID[record["role"]],
                           ROLE_NAME_BY_ID[record["source_role"]],
                           REGION_NAME_BY_ID[record["transform"]],
                           record["key"], record["size"])
                          for record in records if record["set_index"] == index]
                wanted = [(transform["role"], transform["source_role"],
                           transform["transform"], transform["key"],
                           transform["size"]) for transform in expected]
                self.assertEqual(actual, wanted)
                include = [(ROLE_NAME_BY_ID[int(role)],
                            ROLE_NAME_BY_ID[int(source)],
                            name[len("TRANSFORM_REGION_"):].lower(),
                            int(key), int(size, 16))
                           for set_index, role, source, name, key, size
                           in include_rows if int(set_index) == index]
                self.assertEqual(include, wanted)

    def test_an_unknown_region_name_still_raises_corpus_error(self) -> None:
        sizes = {"program": 0x200000, "sprites": 0x4000000, "fixed": 0x20000}
        with self.assertRaises(make_corpus.CorpusError):
            make_corpus.resolve_region_transforms(
                "kof98", [{"role": "program", "transform": "kof98_typo"}], sizes)


class GenerationControlTests(unittest.TestCase):
    def test_valid_descriptors_resolve(self) -> None:
        self.assertEqual(make_corpus.resolve_region_transforms("x", [], SIZES), [])
        sfix = make_corpus.resolve_region_transforms(
            "x", [{"role": "fixed", "transform": "sfix_generate",
                   "source_role": "sprites"}], SIZES)
        self.assertEqual(sfix, [{"role": "fixed", "source_role": "sprites",
                                 "transform": "sfix_generate", "key": 0,
                                 "size": 0x20000}])
        cmc = make_corpus.resolve_region_transforms(
            "x", [{"role": "fixed", "transform": "cmc42_gfx", "key": 0x5a}], SIZES)
        self.assertEqual(cmc[0]["key"], 0x5a)
        self.assertEqual(cmc[0]["size"], 0x20000)

    def test_invalid_descriptors_raise_corpus_error(self) -> None:
        sfix = {"role": "fixed", "transform": "sfix_generate",
                "source_role": "sprites"}
        without_samples = {role: size for role, size in SIZES.items()
                           if role != "samples"}
        odd_fixed = dict(SIZES, fixed=0x60000)
        special_sprites = dict(SIZES, sprites=0x3000000)
        cases = [
            ("unknown-name", [{"role": "fixed", "transform": "not_a_transform"}], SIZES),
            ("target-role-unknown", [{"role": "mcu", "transform": "sfix_generate",
                                      "source_role": "sprites"}], SIZES),
            ("target-role-absent", [{"role": "samples", "transform": "sfix_generate",
                                     "source_role": "sprites"}], without_samples),
            ("source-role-unknown", [{"role": "fixed", "transform": "sfix_generate",
                                      "source_role": "mcu"}], SIZES),
            ("source-role-absent", [{"role": "fixed", "transform": "sfix_generate",
                                     "source_role": "samples"}], without_samples),
            ("same-role", [{"role": "fixed", "transform": "sfix_generate",
                            "source_role": "fixed"}], SIZES),
            ("duplicate-role", [sfix, dict(sfix)], SIZES),
            ("too-many", [sfix] * 9, SIZES),
            ("key-range", [{"role": "fixed", "transform": "cmc42_gfx",
                            "key": 256}], SIZES),
            ("key-nonzero", [dict(sfix, key=1)], SIZES),
            ("size-zero", [dict(sfix, size=0)], SIZES),
            ("size-over-target", [dict(sfix, size=0x40000)], SIZES),
            ("sfix-not-multiple", [{"role": "sprites",
                                    "transform": "sfix_generate",
                                    "source_role": "program",
                                    "size": 0x10010}], SIZES),
            ("sfix-over-source", [{"role": "sprites", "transform": "sfix_generate",
                                   "source_role": "fixed", "size": 0x40000}], SIZES),
            ("cmc-size-mismatch", [{"role": "fixed", "transform": "cmc42_gfx",
                                    "size": 0x10000}], SIZES),
            ("cmc-special-size", [{"role": "sprites", "transform": "cmc42_gfx"}],
             special_sprites),
            ("cmc-word-count", [{"role": "fixed", "transform": "cmc42_gfx"}],
             odd_fixed),
            ("sfix512-not-multiple", [{"role": "sprites",
                                       "transform": "sfix_generate_512k",
                                       "size": 0x10010}], SIZES),
        ]
        for label, declared, sizes in cases:
            with self.subTest(label=label):
                with self.assertRaises(make_corpus.CorpusError):
                    make_corpus.resolve_region_transforms("x", declared, sizes)

    def test_generation_writes_no_artifact_on_an_invalid_descriptor(self) -> None:
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        for entry in config["sets"]:
            if entry["set_id"] == "lresort":
                entry["transforms"] = [{"role": "fixed",
                                        "transform": "not_a_transform"}]
        with tempfile.TemporaryDirectory(prefix="glueyneo-protection-") as temp:
            root = Path(temp)
            config_path = root / "sets.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            arguments = argparse.Namespace(
                source=SOURCE, config=config_path,
                manifests=root / "manifests", tables=root / "v2.inc",
                catalog=root / "v2.bin", tables_v3=root / "v3.inc",
                catalog_v3=root / "v3.bin", oracle_config=None,
                oracle_tables=root / "oracle.inc",
                oracle_catalog=root / "oracle.bin")
            with self.assertRaises(make_corpus.CorpusError):
                make_corpus.command_generate(arguments)
            self.assertEqual(sorted(path.name for path in root.iterdir()),
                             ["sets.json"])


def _run_tool(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *arguments], cwd=ROOT,
                          capture_output=True, text=True, check=False)


def _array_values(text: str, name: str) -> list[int]:
    match = re.search(
        rf"static const uint8_t {re.escape(name)}\[[^\]]*\]\s*=\s*\{{(.*?)\}};",
        text, re.DOTALL)
    if match is None:
        raise AssertionError(f"array {name} is absent")
    return [int(value, 16)
            for value in re.findall(r"0x([0-9a-fA-F]{2})", match.group(1))]


def _table_header_arrays() -> dict[str, list[int]]:
    text = CMC_TABLES.read_text(encoding="utf-8")
    arrays: dict[str, list[int]] = {}
    for match in re.finditer(
            r"static const uint8_t (gn_cmc_[A-Za-z0-9_]+)\[256\]\s*=\s*\{(.*?)\};",
            text, re.DOTALL):
        arrays[match.group(1)] = [int(value, 16) for value in
                                  re.findall(r"0x([0-9a-fA-F]{2})",
                                             match.group(2))]
    return arrays


class CmcTableTests(unittest.TestCase):
    """The generated tables are extracted from the pinned snapshot and bound
    to two independent parsers."""

    def test_extractor_check_passes(self) -> None:
        completed = _run_tool("tools/mvs/make_cmc_tables.py", "--check",
                              str(CMC_TABLES))
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_bare_invocation_does_not_rewrite_the_header(self) -> None:
        before = CMC_TABLES.read_bytes()
        completed = _run_tool("tools/mvs/make_cmc_tables.py")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertNotIn("Traceback", completed.stderr)
        self.assertEqual(CMC_TABLES.read_bytes(), before)

    def test_out_of_tree_target_is_reported_without_a_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "neogeo_cmc_tables.h"
            for arguments in (("--write", str(target)),
                              ("--check", str(target))):
                completed = _run_tool("tools/mvs/make_cmc_tables.py", *arguments)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertNotIn("Traceback", completed.stderr)
                self.assertIn(str(target), completed.stdout)

    def test_generated_header_identity(self) -> None:
        data = CMC_TABLES.read_bytes()
        self.assertEqual(len(data), CMC_TABLES_BYTES)
        self.assertEqual(hashlib.sha256(data).hexdigest(), CMC_TABLES_SHA256)
        text = data.decode("utf-8")
        self.assertIn("SPDX-License-Identifier: BSD-3-Clause", text)
        self.assertIn(cmc_reference.PIN_REVISION, text)
        self.assertIn(cmc_reference.SNAPSHOT_SHA256, text)

    def test_header_agrees_with_independent_snapshot_parse(self) -> None:
        header = _table_header_arrays()
        reference = cmc_reference.parse_tables(cmc_reference.read_snapshot())
        self.assertEqual(len(header), 18)
        self.assertEqual(len([name for name in header if name.startswith(
            "gn_cmc_kof99_")]), 9)
        self.assertEqual(len([name for name in header if name.startswith(
            "gn_cmc_kof2000_")]), 9)
        self.assertEqual(set(header), {f"gn_cmc_{name}" for name in reference})
        for name, values in reference.items():
            self.assertEqual(header[f"gn_cmc_{name}"], values, name)


class CmcVectorTests(unittest.TestCase):
    """Synthetic vectors are generated by the independent Python reference and
    carry no private media."""

    def test_reference_check_passes(self) -> None:
        completed = _run_tool("tools/mvs/cmc_reference.py", "--check",
                              str(CMC_VECTORS))
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_bare_invocation_does_not_rewrite_the_vectors(self) -> None:
        before = CMC_VECTORS.read_bytes()
        completed = _run_tool("tools/mvs/cmc_reference.py")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertNotIn("Traceback", completed.stderr)
        self.assertEqual(CMC_VECTORS.read_bytes(), before)

    def test_out_of_tree_target_is_reported_without_a_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "cmc_vectors.h"
            for arguments in (("--write-vectors", str(target)),
                              ("--check", str(target))):
                completed = _run_tool("tools/mvs/cmc_reference.py", *arguments)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertNotIn("Traceback", completed.stderr)
                self.assertIn(str(target), completed.stdout)

    def test_reference_self_test_passes(self) -> None:
        completed = _run_tool("tools/mvs/cmc_reference.py", "--self-test")
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_vector_header_identity(self) -> None:
        data = CMC_VECTORS.read_bytes()
        self.assertEqual(len(data), CMC_VECTORS_BYTES)
        self.assertEqual(hashlib.sha256(data).hexdigest(), CMC_VECTORS_SHA256)
        self.assertIn("SPDX-License-Identifier: MIT", data.decode("utf-8"))

    def test_inputs_follow_the_documented_formula(self) -> None:
        text = CMC_VECTORS.read_text(encoding="utf-8")
        self.assertEqual(
            _array_values(text, "gn_cmc42_input"),
            list(cmc_reference.vector_input(cmc_reference.CMC42_STRIDE,
                                            cmc_reference.CMC42_OFFSET)))
        self.assertEqual(
            _array_values(text, "gn_cmc50_input"),
            list(cmc_reference.vector_input(cmc_reference.CMC50_STRIDE,
                                            cmc_reference.CMC50_OFFSET)))

    def test_expected_values_match_the_independent_reference(self) -> None:
        text = CMC_VECTORS.read_text(encoding="utf-8")
        data = cmc_reference.vectors()
        self.assertEqual(_array_values(text, "gn_cmc42_expected"),
                         list(data["cmc42_expected"]))
        self.assertEqual(_array_values(text, "gn_cmc50_expected"),
                         list(data["cmc50_expected"]))
        self.assertEqual(_array_values(text, "gn_cmc_sfix_expected"),
                         list(data["sfix_expected"]))

    def test_no_private_media_identity_appears(self) -> None:
        text = CMC_VECTORS.read_text(encoding="utf-8")
        for manifest in _manifests().values():
            for member in manifest["members"]:
                self.assertNotIn(member["name"], text)
        self.assertNotIn("sp-s2.sp1", text)
        self.assertNotIn("000-lo.lo", text)

    def test_table_header_equals_the_reference_parse(self) -> None:
        header = _table_header_arrays()
        reference = cmc_reference.parse_tables(cmc_reference.read_snapshot())
        for name, values in reference.items():
            self.assertEqual(header[f"gn_cmc_{name}"], values, name)


class NoSetIdTests(unittest.TestCase):
    def test_runtime_c_has_no_corpus_set_id(self) -> None:
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        set_ids = {entry["set_id"] for entry in config["sets"]}
        set_ids.add(config["bios"]["set_id"])
        sources = sorted((ROOT / "src").rglob("*.c")) + \
            sorted((ROOT / "src").rglob("*.h"))
        self.assertTrue(sources)
        for path in sources:
            text = _strip_c(path.read_text(encoding="utf-8", errors="replace"))
            for set_id in sorted(set_ids):
                if re.search(rf"\b{re.escape(set_id)}\b", text):
                    self.fail(f"{path.relative_to(ROOT)}: corpus set id {set_id!r}")


if __name__ == "__main__":
    unittest.main()
