#!/usr/bin/env python3
"""Schema, determinism, compiled-table, catalog and docs checks for the corpus.

The test is deliberately dependency-free: it uses only the Python standard
library and the project's C17 compiler. Every assertion binds the tracked
manifests and generated artifacts to the pinned public MAME metadata.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/mvs"))
import make_corpus  # noqa: E402

MANIFESTS = ROOT / "corpus/manifests"
GENERATED = ROOT / "corpus/generated"
SOURCE = ROOT / "corpus/source/mame-31e52312"
CONFIG = ROOT / "corpus/sets.json"
ORACLE_CONFIG = ROOT / "corpus/sets-oracle-v1.json"
SCHEMA_PATH = ROOT / "corpus/schema/mvs-set-manifest-v3.schema.json"
DOCS = ROOT / "docs/mvs-media.md"
TABLES = GENERATED / "mvs_set_tables_v1.inc"
CATALOG = GENERATED / "gnset-v1.bin"
CATALOG_V2 = GENERATED / "mvs_set_catalog_v2.inc"
CATALOG_V2_BIN = GENERATED / "gnset-v2.bin"
CATALOG_V3 = GENERATED / "mvs_set_catalog_v3.inc"
CATALOG_V3_BIN = GENERATED / "gnset-v3.bin"

PINNED_GNSET_SHA256 = "156b440c8076c3c9ebfeccd9c1d3c8bb2d7f50e3f2788c1dff2a6b3e4e3bf023"
PINNED_GNSET_V2_SHA256 = "0a5308150bffba018d3f3121676889232846bcca78dad4a230ca91242eb38974"
PINNED_CATALOG_V2_INCLUDE_SHA256 = "bdff42acfd5be3d78188063f7d60d2daed537fc63dc7fa1e60f553de874c4ee2"
PINNED_GNSET_V3_SHA256 = "a149086de0feca2aa249e66c2a82da83ca3c62e022398ed698a9fecd85f065be"
PINNED_CATALOG_V3_INCLUDE_SHA256 = "ec8d468cff7117522494906e5d31c44310d0b06af350fa50c71adcb844e5b9cb"
SET_ORDER = (
    "mslugx", "lastbld2", "lresort", "neobombe", "lastblad",
    "aof", "blazstar", "fatfury1", "kof2002", "kof98", "magdrop3",
    "mslug", "pulstar", "samsho2", "shocktr2", "turfmast",
    "garou", "lbowling", "mslug3", "sengoku3",
)
ORACLE_SETS = SET_ORDER[:5]
EXPECTED_COUNTS = {"mslugx": 13, "lastbld2": 14, "lresort": 9, "neobombe": 9, "lastblad": 14}
EXPECTED_BASES = {"mslugx": 0, "lastbld2": 13, "lresort": 27, "neobombe": 36, "lastblad": 45}
SHARED_ROLES = ("bios", "audio_bios", "y_zoom")
FIXED_ROLES = ("fixed", "audio_program", "audio_bios", "y_zoom")
ROLE_LABELS = {
    "program": "program",
    "fixed": "fixed",
    "audio program": "audio_program",
    "samples": "samples",
    "sprites": "sprites",
    "bios": "bios",
    "audio bios, role 7": "audio_bios",
    "y-zoom lookup, role 8": "y_zoom",
    "audio bios (v2)": "audio_bios",
    "y-zoom lookup (v3)": "y_zoom",
    "audio bios / y-zoom": ("audio_bios", "y_zoom"),
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _c_integer(path: Path, name: str) -> int:
    """Read one constant `#define` as a product of integer literals."""
    text = path.read_text(encoding="utf-8")
    match = re.search(rf"^#define\s+{re.escape(name)}\s+(.+)$", text, re.MULTILINE)
    if match is None:
        raise AssertionError(f"C define {name} not found in {path.name}")
    expression = match.group(1).replace("(size_t)", "").strip()
    if expression.startswith("(") and expression.endswith(")"):
        expression = expression[1:-1].strip()
    if re.fullmatch(
            r"(?:0x[0-9a-fA-F]+|\d+)u?(?:\s*\*\s*(?:0x[0-9a-fA-F]+|\d+)u?)*",
            expression) is None:
        raise AssertionError(f"C define {name} is not a constant product: {expression!r}")
    value = 1
    for literal in re.findall(r"0x[0-9a-fA-F]+|\d+", expression):
        value *= int(literal, 0)
    return value


def _markdown_rows(text: str, header_parts: tuple[str, ...]) -> list[list[str]]:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("|") and all(part in line for part in header_parts):
            rows: list[list[str]] = []
            cursor = index + 2
            while cursor < len(lines) and lines[cursor].startswith("|"):
                rows.append([cell.strip() for cell in lines[cursor].strip().strip("|").split("|")])
                cursor += 1
            return rows
    raise AssertionError(f"docs table not found: {header_parts}")


def _member_names(cell: str) -> list[str]:
    tokens = re.findall(r"`([^`]+)`", cell)
    names = [token for token in tokens
             if not re.fullmatch(r"0x[0-9a-fA-F]+|\d+", token)]
    if " through " in cell and len(names) >= 2:
        return _expand_range(names[0], names[-1])
    return names


def _expand_range(first: str, last: str) -> list[str]:
    pattern = re.compile(r"^(.+?)(\d+)\.([A-Za-z]+)(\d+)$")
    first_match = pattern.match(first)
    last_match = pattern.match(last)
    if first_match is None or last_match is None:
        raise AssertionError(f"cannot expand member range {first!r} through {last!r}")
    prefix, first_a, letters, first_b = first_match.groups()
    last_prefix, last_a, last_letters, last_b = last_match.groups()
    if (prefix, letters) != (last_prefix, last_letters) or first_a != first_b or last_a != last_b:
        raise AssertionError(f"unexpected member range {first!r} through {last!r}")
    return [f"{prefix}{number}.{letters}{number}"
            for number in range(int(first_a), int(last_a) + 1)]


def _json_type_matches(value: object, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    raise AssertionError(f"unsupported schema type {expected!r}")


def _schema_errors(value: object, schema: dict, root: dict, path: str = "$") -> list[str]:
    """Validate the JSON Schema subset this project's schemas use.

    The corpus tests are dependency-free, so this covers the keywords the
    tracked schemas actually exercise rather than importing ``jsonschema``.
    """
    errors: list[str] = []
    if "$ref" in schema:
        target = root
        for part in str(schema["$ref"])[2:].split("/"):
            target = target[part]
        return _schema_errors(value, target, root, path)
    for sub in schema.get("allOf", []):
        errors.extend(_schema_errors(value, sub, root, path))
    if "if" in schema:
        if not _schema_errors(value, schema["if"], root, path):
            for key in ("then", "else"):
                if key in schema:
                    errors.extend(_schema_errors(value, schema[key], root, path))
    if "not" in schema:
        if not _schema_errors(value, schema["not"], root, path):
            errors.append(f"{path}: matches a forbidden schema")
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} is not in the enum")
    if "type" in schema and not _json_type_matches(value, str(schema["type"])):
        errors.append(f"{path}: expected type {schema['type']!r}")
        return errors
    if isinstance(value, str):
        if "pattern" in schema and re.search(str(schema["pattern"]), value) is None:
            errors.append(f"{path}: does not match {schema['pattern']!r}")
        if "minLength" in schema and len(value) < int(schema["minLength"]):
            errors.append(f"{path}: shorter than minLength")
    if isinstance(value, int) and not isinstance(value, bool):
        if "minimum" in schema and value < int(schema["minimum"]):
            errors.append(f"{path}: below minimum {schema['minimum']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < int(schema["minItems"]):
            errors.append(f"{path}: fewer than minItems")
        if "maxItems" in schema and len(value) > int(schema["maxItems"]):
            errors.append(f"{path}: more than maxItems")
        if "items" in schema:
            for index, item in enumerate(value):
                errors.extend(_schema_errors(item, schema["items"], root, f"{path}[{index}]"))
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required {key!r}")
        properties = schema.get("properties", {})
        for key, sub in properties.items():
            if key in value:
                errors.extend(_schema_errors(value[key], sub, root, f"{path}.{key}"))
        if "additionalProperties" in schema:
            extra = schema["additionalProperties"]
            for key in value:
                if key in properties:
                    continue
                if extra is False:
                    errors.append(f"{path}: unexpected property {key!r}")
                elif isinstance(extra, dict):
                    errors.extend(_schema_errors(value[key], extra, root, f"{path}.{key}"))
    return errors


def _expected_region_sizes(manifest: dict) -> dict[str, int]:
    if manifest["kind"] == "bios":
        return {"bios": 0x80000, "audio_bios": 0x20000, "y_zoom": 0x20000}
    sizes = make_corpus.region_sizes(manifest["members"], manifest["fills"])
    sizes["audio_bios"] = max(sizes.get("audio_bios", 0), 0x20000)
    sizes["y_zoom"] = max(sizes.get("y_zoom", 0), 0x20000)
    return sizes


class CorpusManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = json.loads(CONFIG.read_text(encoding="utf-8"))
        cls.manifests = {
            manifest["set_id"]: manifest
            for manifest in (json.loads(path.read_text(encoding="utf-8"))
                             for path in sorted(MANIFESTS.glob("*.json")))
        }
        cls.bios_id = cls.config["bios"]["set_id"]

    def test_schema_file_declares_the_contract(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(schema["properties"]["schema"]["const"], make_corpus.SCHEMA_NAME)
        self.assertEqual(schema["properties"]["schema_version"]["const"],
                         make_corpus.SCHEMA_VERSION)
        self.assertEqual(schema["$defs"]["member"]["properties"]["role"]["enum"],
                         list(make_corpus.ROLE_NUMBER))
        self.assertEqual(schema["$defs"]["placement"]["properties"]["transform"]["enum"],
                         list(make_corpus.TRANSFORM_NUMBER))
        self.assertIn("placements", schema["$defs"]["member"]["required"])
        self.assertIn("transforms", schema["required"])
        self.assertEqual(schema["$defs"]["region_transform"]["properties"]["transform"]["enum"],
                         list(make_corpus.REGION_TRANSFORM_NUMBER))
        self.assertFalse(schema["$defs"]["region_transform"]["additionalProperties"])
        self.assertEqual(schema["$defs"]["region_transform"]["required"],
                         ["role", "transform"])
        self.assertEqual(schema["properties"]["transforms"]["maxItems"], 8)
        self.assertEqual(schema["properties"]["provenance"]["$ref"], "#/$defs/provenance")
        for key in ("fills", "optional_members", "board_roles", "system_bios"):
            self.assertIn(key, schema["properties"])

    def test_every_manifest_validates(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(set(self.manifests), set(SET_ORDER) | {self.bios_id})
        for set_id, manifest in self.manifests.items():
            with self.subTest(set_id=set_id):
                errors = _schema_errors(manifest, schema, schema)
                self.assertEqual(errors, [], errors)
                self._validate_manifest(manifest)

    def test_manifest_bytes_are_canonical(self) -> None:
        for path in sorted(MANIFESTS.glob("*.json")):
            with self.subTest(path=path.name):
                value = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(path.read_bytes(), make_corpus.canonical_json_bytes(value))

    def test_regeneration_is_byte_identical(self) -> None:
        manifests, _, _ = make_corpus.generate_all(SOURCE, CONFIG)
        for name, data in manifests.items():
            with self.subTest(manifest=name):
                self.assertEqual((MANIFESTS / name).read_bytes(), data)
        # The frozen five-set oracle config, not the extended config, must
        # regenerate the legacy table include and GNSET bytes.
        _, oracle_table, oracle_catalog = make_corpus.generate_all(SOURCE, ORACLE_CONFIG)
        self.assertEqual(TABLES.read_bytes(), oracle_table)
        self.assertEqual(CATALOG.read_bytes(), oracle_catalog)
        self.assertEqual(hashlib.sha256(oracle_catalog).hexdigest(), PINNED_GNSET_SHA256)

    def test_lresort_manifest_is_the_v3_shape(self) -> None:
        manifest = self.manifests["lresort"]
        self.assertEqual(manifest["schema"], "mvs-set-manifest/v3")
        self.assertEqual(manifest["schema_version"], 3)
        self.assertEqual(manifest["transforms"], [])
        expected = {
            "024-p1.p1": (0, "word_swap"),
            "024-s1.s1": (0, "copy"),
            "024-m1.m1": (0, "copy"),
            "024-v1.v1": (0, "copy"),
            "024-v2.v2": (1048576, "copy"),
            "024-c1.c1": (0, "even"),
            "024-c2.c2": (0, "odd"),
            "024-c3.c3": (2097152, "even"),
            "024-c4.c4": (2097152, "odd"),
        }
        for member in manifest["members"]:
            with self.subTest(member=member["name"]):
                self.assertEqual(len(member["placements"]), 1)
                placement = member["placements"][0]
                self.assertEqual(placement["source_offset"], 0)
                self.assertEqual(placement["size"], member["size"])
                self.assertEqual(
                    (placement["destination"], placement["transform"]),
                    expected[member["name"]])

    def test_schema_rejects_unknown_top_level_field(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        manifest = json.loads((MANIFESTS / "lresort.json").read_text(encoding="utf-8"))
        manifest["unexpected"] = 1
        self.assertTrue(_schema_errors(manifest, schema, schema))

    def test_schema_rejects_missing_placements(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        manifest = json.loads((MANIFESTS / "lresort.json").read_text(encoding="utf-8"))
        del manifest["members"][0]["placements"]
        self.assertTrue(_schema_errors(manifest, schema, schema))

    def test_generator_rejects_unbalanced_placements(self) -> None:
        with self.assertRaises(make_corpus.CorpusError):
            make_corpus._member("x.p1", 0x100, "00000000", "0" * 40, "program",
                                [make_corpus._placement(0, 0x80, 0, "copy")])
        with self.assertRaises(make_corpus.CorpusError):
            make_corpus._member("x.p1", 0x100, "00000000", "0" * 40, "program",
                                [make_corpus._placement(0x10, 0x100, 0, "copy")])

    def test_cmc_geometry_uses_32_bit_longwords(self) -> None:
        """The generator, the loader and the module share one predicate.

        A size that only the generator accepted would load and then fail at
        import; the discriminating case is 2 bytes (an even, power-of-two
        16-bit word count that is not a 32-bit longword).
        """
        resolved = make_corpus.resolve_region_transforms(
            "synthetic",
            [{"transform": "cmc42_gfx", "role": "sprites", "size": 0x20000,
              "key": 0}],
            {"sprites": 0x20000})
        self.assertEqual(resolved[0]["size"], 0x20000)
        for size in (2, 0x60002):
            with self.subTest(size=size):
                with self.assertRaises(make_corpus.CorpusError):
                    make_corpus.resolve_region_transforms(
                        "synthetic",
                        [{"transform": "cmc42_gfx", "role": "sprites",
                          "size": size, "key": 0}],
                        {"sprites": size})

    def test_every_pinned_loadflag_is_named(self) -> None:
        root = ElementTree.parse(SOURCE / make_corpus.XML_RELATIVE).getroot()
        flags = {rom.get("loadflag") for rom in root.iter("rom")}
        self.assertTrue(flags)
        for flag in flags:
            with self.subTest(loadflag=flag):
                self.assertIn(flag, make_corpus.LOADFLAG_TABLE)
        with self.assertRaises(make_corpus.CorpusError):
            make_corpus.transform_for("reload", 0)
        with self.assertRaises(make_corpus.CorpusError):
            make_corpus.transform_for("ignore", 0)

    def test_continue_chain_program_layout(self) -> None:
        program = [m for m in self.manifests["samsho2"]["members"]
                   if m["role"] == "program"]
        self.assertEqual(len(program), 1)
        member = program[0]
        self.assertEqual(member["size"], 0x200000)
        self.assertEqual(member["placements"], [
            {"source_offset": 0x000000, "size": 0x100000,
             "destination": 0x100000, "transform": "word_swap"},
            {"source_offset": 0x100000, "size": 0x100000,
             "destination": 0x000000, "transform": "word_swap"},
        ])

    def test_continue_chain_sprite_layout(self) -> None:
        member = next(m for m in self.manifests["aof"]["members"]
                      if m["name"] == "044-c1.c1")
        self.assertEqual(member["role"], "sprites")
        self.assertEqual(member["size"], 0x200000)
        self.assertEqual([(p["source_offset"], p["size"], p["destination"], p["transform"])
                          for p in member["placements"]],
                         [(0x000000, 0x100000, 0x000000, "even"),
                          (0x100000, 0x100000, 0x400000, "even")])
        odd = next(m for m in self.manifests["aof"]["members"]
                   if m["name"] == "044-c2.c2")
        self.assertEqual([p["transform"] for p in odd["placements"]], ["odd", "odd"])

    def test_fill_and_audiocrypt_layout(self) -> None:
        manifest = self.manifests["kof2002"]
        self.assertEqual(manifest["fills"], [{"role": "fixed", "size": 0x20000, "value": 0}])
        self.assertFalse([m for m in manifest["members"] if m["role"] == "fixed"])
        regions = {r["role"]: r["size"] for r in manifest["regions"]}
        # The XML dataarea is 0x80000, but the written span is one 0x20000 copy.
        self.assertEqual(regions["audio_program"], 0x20000)
        self.assertNotEqual(regions["audio_program"], 0x80000)
        self.assertEqual(manifest["annotations"], {"audio_protection": "k2k2-deferred"})

    def test_large_fixed_fills(self) -> None:
        for set_id in ("garou", "mslug3"):
            manifest = self.manifests[set_id]
            with self.subTest(set_id=set_id):
                self.assertEqual(manifest["fills"],
                                 [{"role": "fixed", "size": 0x80000, "value": 0}])
                self.assertFalse([m for m in manifest["members"] if m["role"] == "fixed"])
                regions = {r["role"]: r["size"] for r in manifest["regions"]}
                self.assertEqual(regions["fixed"], 0x80000)

    def test_optional_and_board_roles(self) -> None:
        manifest = self.manifests["lbowling"]
        self.assertEqual([(o["name"], o["size"], o["role"])
                          for o in manifest["optional_members"]],
                         [("019-v21.v21", 0x80000, "adpcmb")])
        self.assertEqual(manifest["board_roles"],
                         [{"role": "mcu", "size": 0x1000, "load": False}])
        self.assertNotIn("adpcmb", {m["role"] for m in manifest["members"]})

    def test_system_bios_descriptor(self) -> None:
        bios = self.manifests[self.bios_id]
        self.assertEqual(bios["system_bios"],
                         {"id": "euro", "display_name": "Europe MVS (Ver. 2)", "index": 0})

    def test_span_rule_uses_gaps_not_the_sum(self) -> None:
        members = [
            make_corpus._member("sma", 0x40000, "00000000", "0" * 40, "program",
                                [make_corpus._placement(0, 0x40000, 0xc0000, "word_swap")]),
            make_corpus._member("p1", 0x400000, "11111111", "1" * 40, "program",
                                [make_corpus._placement(0, 0x400000, 0x100000, "word_swap")]),
            make_corpus._member("p2", 0x400000, "22222222", "2" * 40, "program",
                                [make_corpus._placement(0, 0x400000, 0x500000, "word_swap")]),
        ]
        self.assertEqual(make_corpus.region_sizes(members, []), {"program": 0x900000})
        self.assertNotEqual(make_corpus.region_sizes(members, [])["program"], 0x840000)

    def test_shared_row_extraction_is_digest_bound(self) -> None:
        tracked = SOURCE / make_corpus.SHARED_ROWS_RELATIVE
        self.assertEqual(make_corpus.sha256_file(tracked),
                         make_corpus.SHARED_ROWS_SHA256)
        self.assertEqual(tracked.stat().st_size, make_corpus.SHARED_ROWS_BYTES)
        with tempfile.TemporaryDirectory(prefix="glueyneo-corpus-") as temp:
            source = Path(temp) / "source"
            shutil.copytree(SOURCE, source)
            shared = source / make_corpus.SHARED_ROWS_RELATIVE
            shared.write_bytes(shared.read_bytes() + b"\n")
            with self.assertRaises(make_corpus.CorpusError):
                make_corpus.build_model(source, CONFIG)

    def test_verify_command_rejects_a_manifest_mutation(self) -> None:
        with tempfile.TemporaryDirectory(prefix="glueyneo-corpus-") as temp:
            copied = Path(temp)
            for path in MANIFESTS.glob("*.json"):
                shutil.copyfile(path, copied / path.name)
            target = copied / "lresort.json"
            data = bytearray(target.read_bytes())
            index = data.index(b'"crc32"')
            data[index + len(b'"crc32": "'):index + len(b'"crc32": "') + 1] = b"0"
            target.write_bytes(bytes(data))
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/mvs/make_corpus.py"), "verify",
                 "--manifests", str(copied)],
                cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False)
            self.assertNotEqual(result.returncode, 0, "verify accepted a mutated manifest")

    def test_compiled_tables_equal_the_legacy_oracle(self) -> None:
        compiler = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
        self.assertIsNotNone(compiler, "no C17 compiler is available")
        with tempfile.TemporaryDirectory(prefix="glueyneo-corpus-") as temp:
            binary = Path(temp) / "corpus_tables"
            compile_result = subprocess.run(
                [compiler, "-std=c17", "-Wall", "-Wextra", "-Werror",
                 "-I", str(ROOT / "tests/mvs"), "-I", str(GENERATED),
                 str(ROOT / "tests/mvs/test_corpus_tables.c"), "-o", str(binary)],
                cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
            self.assertEqual(compile_result.returncode, 0, compile_result.stdout.decode())
            run_result = subprocess.run([str(binary)], cwd=ROOT, check=False)
            self.assertEqual(run_result.returncode, 0)

    def test_candidate_numbering_matches_the_legacy_seam(self) -> None:
        base = 0
        for set_id in ORACLE_SETS:
            manifest = self.manifests[set_id]
            self.assertEqual(len(manifest["members"]), EXPECTED_COUNTS[set_id])
            self.assertEqual(base, EXPECTED_BASES[set_id])
            base += EXPECTED_COUNTS[set_id]
        self.assertEqual(base, 59)
        self.assertEqual([member["role"] for member in self.manifests[self.bios_id]["members"]],
                         list(SHARED_ROLES))

    def test_gnset_digest_header_and_body(self) -> None:
        data = CATALOG.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), PINNED_GNSET_SHA256)
        self.assertEqual(data[:6], b"GNSET\0")
        (version, flags, header_bytes, set_count, member_count, index_count,
         string_bytes, probe_budget) = __import__("struct").unpack_from("<HHIIIIIH", data, 6)
        self.assertEqual((version, flags, header_bytes), (1, 0, 64))
        self.assertEqual(set_count, 6)
        self.assertEqual(member_count, sum(EXPECTED_COUNTS.values()) + 3)
        self.assertEqual(index_count, member_count)
        self.assertGreaterEqual(probe_budget, 256)
        body = data[64:]
        self.assertEqual(len(body), set_count * 44 + member_count * 44
                         + index_count * 12 + string_bytes)
        self.assertEqual(hashlib.sha256(body).digest(), data[32:64])

    def test_v2_catalog_regenerates_byte_identically(self) -> None:
        manifests, table, catalog = make_corpus.generate_v2_all(SOURCE, CONFIG)
        for name, data in manifests.items():
            with self.subTest(manifest=name):
                self.assertEqual((MANIFESTS / name).read_bytes(), data)
        self.assertEqual(CATALOG_V2.read_bytes(), table)
        self.assertEqual(CATALOG_V2_BIN.read_bytes(), catalog)
        self.assertEqual(hashlib.sha256(table).hexdigest(), PINNED_CATALOG_V2_INCLUDE_SHA256)
        self.assertEqual(hashlib.sha256(catalog).hexdigest(), PINNED_GNSET_V2_SHA256)

    def test_v2_catalog_include_pulls_the_v1_tables_once(self) -> None:
        text = CATALOG_V2.read_text(encoding="utf-8")
        self.assertEqual(text.count('#include "mvs_set_tables_v1.inc"'), 1)
        self.assertIn("static const gn_mvs_catalog_placement gn_generated_placements[]", text)
        self.assertIn("static const gn_mvs_catalog_fill gn_generated_fills[]", text)
        self.assertIn("static const gn_mvs_set_catalog gn_generated_catalog", text)

    def test_word32_swap_member_emits_a_defined_transform_symbol(self) -> None:
        """WR-01: a manifest member using a phase-24 transform emits the bare
        ``TRANSFORM_<NAME>`` token the catalog translation unit defines."""
        member = {
            "name": "999-p1.p1", "size": 4, "role": "program",
            "crc32": "00000000", "sha1": "0" * 40,
            "placements": [{"source_offset": 0, "size": 4,
                            "destination": 0, "transform": "word32_swap"}],
        }
        row = make_corpus._c_member(member)
        self.assertIn("TRANSFORM_WORD32_SWAP", row)
        catalog_source = (ROOT / "src/host/mvs_set_catalog.c").read_text(
            encoding="utf-8")
        self.assertIn("TRANSFORM_WORD32_SWAP = GN_MVS_TRANSFORM_WORD32_SWAP",
                      catalog_source)

    def test_v2_catalog_header_counts(self) -> None:
        data = CATALOG_V2_BIN.read_bytes()
        self.assertEqual(data[:6], b"GNSET\0")
        fields = __import__("struct").unpack_from("<6sHHIIIIIH32sII", data, 0)
        (_, version, flags, header_bytes, set_count, member_count, index_count,
         string_bytes, probe_budget, body_sha, placement_count, fill_count) = fields
        self.assertEqual((version, flags, header_bytes), (2, 0, 72))
        self.assertEqual(set_count, len(SET_ORDER) + 1)
        expected_members = sum(len(self.manifests[set_id]["members"]) for set_id in SET_ORDER)
        expected_members += len(self.manifests[self.bios_id]["members"])
        self.assertEqual(member_count, expected_members)
        self.assertEqual(index_count, member_count)
        expected_placements = sum(
            len(member["placements"])
            for set_id in SET_ORDER if set_id not in ORACLE_SETS
            for member in self.manifests[set_id]["members"])
        self.assertEqual(placement_count, expected_placements)
        expected_fills = sum(len(self.manifests[set_id]["fills"])
                             for set_id in SET_ORDER)
        self.assertEqual(fill_count, expected_fills)
        self.assertGreaterEqual(probe_budget, 256)
        body = data[header_bytes:]
        self.assertEqual(len(body), set_count * 44 + member_count * 44
                         + index_count * 12 + placement_count * 18
                         + fill_count * 12 + string_bytes)
        self.assertEqual(hashlib.sha256(body).digest(), body_sha)

    def test_v3_catalog_regenerates_byte_identically(self) -> None:
        manifests, table, catalog = make_corpus.generate_v3_all(SOURCE, CONFIG)
        for name, data in manifests.items():
            with self.subTest(manifest=name):
                self.assertEqual((MANIFESTS / name).read_bytes(), data)
        self.assertEqual(CATALOG_V3.read_bytes(), table)
        self.assertEqual(CATALOG_V3_BIN.read_bytes(), catalog)
        self.assertEqual(hashlib.sha256(table).hexdigest(),
                         PINNED_CATALOG_V3_INCLUDE_SHA256)
        self.assertEqual(hashlib.sha256(catalog).hexdigest(),
                         PINNED_GNSET_V3_SHA256)

    def test_v3_catalog_include_pulls_the_v1_tables_once(self) -> None:
        text = CATALOG_V3.read_text(encoding="utf-8")
        self.assertEqual(text.count('#include "mvs_set_tables_v1.inc"'), 1)
        self.assertNotIn("mvs_set_catalog_v2.inc", text)
        self.assertIn(
            "static const gn_mvs_catalog_region_transform gn_generated_region_transforms[]",
            text)
        self.assertIn(".region_transforms =", text)
        self.assertIn(".region_transform_count =", text)
        self.assertIn("TRANSFORM_REGION_", text)
        self.assertIn("static const gn_mvs_set_catalog gn_generated_catalog", text)

    def test_v3_catalog_header_counts(self) -> None:
        data = CATALOG_V3_BIN.read_bytes()
        self.assertEqual(data[:6], b"GNSET\0")
        fields = __import__("struct").unpack_from("<6sHHIIIIIH32sIII", data, 0)
        (_, version, flags, header_bytes, set_count, member_count, index_count,
         string_bytes, probe_budget, body_sha, placement_count, fill_count,
         region_count) = fields
        self.assertEqual((version, flags, header_bytes), (3, 0, 76))
        self.assertEqual(set_count, len(SET_ORDER) + 1)
        expected_members = sum(len(self.manifests[set_id]["members"]) for set_id in SET_ORDER)
        expected_members += len(self.manifests[self.bios_id]["members"])
        self.assertEqual(member_count, expected_members)
        self.assertEqual(index_count, member_count)
        expected_placements = sum(
            len(member["placements"])
            for set_id in SET_ORDER if set_id not in ORACLE_SETS
            for member in self.manifests[set_id]["members"])
        self.assertEqual(placement_count, expected_placements)
        expected_fills = sum(len(self.manifests[set_id]["fills"])
                             for set_id in SET_ORDER)
        self.assertEqual(fill_count, expected_fills)
        expected_regions = sum(len(self.manifests[set_id]["transforms"])
                               for set_id in list(SET_ORDER) + [self.bios_id])
        self.assertEqual(region_count, expected_regions)
        self.assertGreaterEqual(probe_budget, 256)
        body = data[header_bytes:]
        self.assertEqual(len(body), set_count * 44 + member_count * 44
                         + index_count * 12 + placement_count * 18
                         + fill_count * 12 + region_count * 12 + string_bytes)
        self.assertEqual(hashlib.sha256(body).digest(), body_sha)

    def test_docs_tables_agree_with_manifests(self) -> None:
        text = DOCS.read_text(encoding="utf-8")
        self._check_msx_docs(text)
        self._check_lb2_docs(text)
        self._check_generic_docs(text)
        self._check_generic_size_rules(text)
        self._check_importer_resource_limit(text)
        self._check_m1_bank_mask(text)

    def test_fixed_region_is_the_loaded_size(self) -> None:
        for set_id in ORACLE_SETS:
            regions = {region["role"]: region["size"] for region in self.manifests[set_id]["regions"]}
            with self.subTest(set_id=set_id):
                self.assertEqual(regions["fixed"], 0x20000)
                self.assertNotEqual(regions["fixed"], 0x40000)

    def test_manifests_are_path_free(self) -> None:
        forbidden = re.compile(r"(?i)(?:^|[/\\])(?:Users|home|private|var|tmp)(?:[/\\]|$)|^[A-Za-z]:[/\\]")
        for path in sorted(MANIFESTS.glob("*.json")):
            raw = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertIsNone(forbidden.search(raw))
                self.assertNotIn("local/", raw)
                self.assertNotIn("\\\\", raw)

    # -- helpers -----------------------------------------------------------

    def _validate_manifest(self, manifest: dict) -> None:
        required = {"schema", "schema_version", "kind", "set_id", "display_name",
                    "profile", "provenance", "regions", "fills", "optional_members",
                    "board_roles", "transforms", "members"}
        self.assertTrue(required <= set(manifest))
        self.assertEqual(manifest["schema"], "mvs-set-manifest/v3")
        self.assertEqual(manifest["schema_version"], 3)
        self.assertIn(manifest["kind"], ("set", "bios"))
        self.assertRegex(manifest["set_id"], r"^[a-z0-9][a-z0-9-]*$")
        self.assertIn(manifest["profile"], ("msx", "lb2", "generic", "shared"))
        if manifest["kind"] == "set":
            self.assertEqual(manifest["bios_ref"], self.bios_id)
            self.assertNotIn("system_bios", manifest)
        else:
            self.assertNotIn("bios_ref", manifest)
            self.assertEqual(manifest["system_bios"]["id"], "euro")
            self.assertEqual(manifest["system_bios"]["index"], 0)

        provenance = manifest["provenance"]
        self.assertEqual(provenance["source"], "mame")
        self.assertEqual(provenance["revision"], make_corpus.PIN_REVISION)
        self.assertEqual(provenance["hash_file"], "hash/neogeo.xml")
        self.assertEqual(provenance["hash_file_bytes"], make_corpus.XML_BYTES)
        self.assertEqual(provenance["hash_file_sha256"], make_corpus.XML_SHA256)
        self.assertEqual(provenance["declaration_file"], "src/mame/snk/neogeo.cpp")
        self.assertEqual(provenance["declaration_file_bytes"], make_corpus.CPP_BYTES)
        self.assertEqual(provenance["declaration_file_sha256"], make_corpus.CPP_SHA256)
        self.assertTrue(any("CC0" in item for item in provenance["licenses"]))
        self.assertTrue(any("BSD-3" in item for item in provenance["licenses"]))

        regions = {region["role"]: region["size"] for region in manifest["regions"]}
        self.assertEqual(len(regions), len(manifest["regions"]))
        members = manifest["members"]
        member_roles = {member["role"] for member in members}
        for member in members:
            self.assertIn(member["role"], make_corpus.ROLE_NUMBER)
            self.assertGreater(member["size"], 0)
            self.assertRegex(member["crc32"], r"^[0-9a-f]{8}$")
            self.assertRegex(member["sha1"], r"^[0-9a-f]{40}$")
            placements = member["placements"]
            self.assertTrue(placements, member["name"])
            cursor = 0
            for placement in sorted(placements, key=lambda item: item["source_offset"]):
                self.assertIn(placement["transform"], make_corpus.TRANSFORM_NUMBER)
                self.assertEqual(placement["source_offset"], cursor)
                cursor += placement["size"]
            self.assertEqual(cursor, member["size"], member["name"])
        if manifest["kind"] == "bios":
            self.assertEqual(member_roles, set(SHARED_ROLES))
        else:
            self.assertFalse(member_roles & set(SHARED_ROLES))
        self.assertEqual(regions, _expected_region_sizes(manifest))

        transforms = manifest["transforms"]
        self.assertLessEqual(len(transforms), 8)
        transform_roles: set[str] = set()
        for transform in transforms:
            self.assertIn(transform["role"], make_corpus.ROLE_NUMBER)
            self.assertIn(transform["source_role"], make_corpus.ROLE_NUMBER)
            self.assertIn(transform["transform"], make_corpus.REGION_TRANSFORM_NUMBER)
            self.assertNotIn(transform["role"], transform_roles)
            transform_roles.add(transform["role"])
            self.assertGreater(transform["size"], 0)
            self.assertGreaterEqual(transform["key"], 0)
            self.assertLessEqual(transform["key"], 255)

    def _check_msx_docs(self, text: str) -> None:
        rows = _markdown_rows(text, ("Source members", "GNMV region", "Mapping"))
        documented: dict[str, set[str]] = {}
        for row in rows:
            role = ROLE_LABELS[row[1].lower()]
            if isinstance(role, tuple):
                for item in role:
                    documented.setdefault(item, set()).update(_member_names(row[0]))
            else:
                documented.setdefault(role, set()).update(_member_names(row[0]))
        manifest = self.manifests["mslugx"]
        for role in ("program", "fixed", "audio_program", "samples", "sprites"):
            self.assertEqual(documented[role], {m["name"] for m in manifest["members"]
                                                if m["role"] == role}, role)
        shared = {m["name"] for m in self.manifests[self.bios_id]["members"]}
        self.assertEqual(documented["bios"], {m["name"] for m in self.manifests[self.bios_id]["members"]
                                              if m["role"] == "bios"})
        self.assertEqual(documented["audio_bios"] | documented["y_zoom"],
                         shared - documented["bios"])

        profile_rows = _markdown_rows(text, ("Role", "MAME region", "Mapped bytes"))
        sizes = {}
        for row in profile_rows:
            role = ROLE_LABELS[row[0].lower()]
            sizes[role] = int(re.search(r"0x[0-9a-fA-F]+", row[2]).group(0), 16)
        regions = {region["role"]: region["size"] for region in manifest["regions"]}
        regions["bios"] = 0x80000
        for role in ("bios", "program", "fixed", "audio_program", "samples",
                     "sprites", "audio_bios", "y_zoom"):
            self.assertEqual(sizes[role], regions[role], role)

    def _check_lb2_docs(self, text: str) -> None:
        rows = _markdown_rows(text, ("Region", "Members", "Normalized load"))
        manifest = self.manifests["lastbld2"]
        for row in rows:
            role = ROLE_LABELS[row[0].lower()]
            names = set(_member_names(row[1]))
            if isinstance(role, tuple):
                shared = {m["name"] for m in self.manifests[self.bios_id]["members"]
                          if m["role"] in role}
                self.assertEqual(names, shared, row[0])
            elif role == "bios":
                self.assertEqual(names, {m["name"] for m in self.manifests[self.bios_id]["members"]
                                         if m["role"] == "bios"})
            else:
                self.assertEqual(names, {m["name"] for m in manifest["members"]
                                         if m["role"] == role}, role)

    def _check_generic_docs(self, text: str) -> None:
        manifest_rows = _markdown_rows(text, ("Set", "Program", "Samples", "Sprites"))
        for row in manifest_rows:
            set_id = re.search(r"`([^`]+)`", row[0]).group(1)
            manifest = self.manifests[set_id]
            regions = {region["role"]: region["size"] for region in manifest["regions"]}
            for cell, role in zip(row[1:4], ("program", "samples", "sprites")):
                self.assertEqual(int(re.search(r"0x[0-9a-fA-F]+", cell).group(0), 16),
                                 regions[role], (set_id, role))

        region_rows = _markdown_rows(text, ("Region", "`lresort` members",
                                            "`neobombe` members", "`lastblad` members"))
        columns = ("lresort", "neobombe", "lastblad")
        for row in region_rows:
            label = row[0].lower()
            if label.startswith("bios"):
                continue
            role = ROLE_LABELS[label]
            for set_id, cell in zip(columns, row[1:4]):
                manifest = self.manifests[set_id]
                expected = {m["name"] for m in manifest["members"] if m["role"] == role}
                self.assertEqual(set(_member_names(cell)), expected, (set_id, role))

    def _check_generic_size_rules(self, text: str) -> None:
        rows = _markdown_rows(text, ("Role", "Generic size rule"))
        rules = {row[0].lower(): row[1] for row in rows}
        header = ROOT / "include/glueyneo/glueyneo.h"
        program = _c_integer(header, "GN_MVS_GENERIC_PROGRAM_BYTES")
        fixed = _c_integer(header, "GN_MVS_GENERIC_FIXED_BYTES")
        audio_program = _c_integer(header, "GN_MVS_GENERIC_AUDIO_PROGRAM_BYTES")
        samples = _c_integer(header, "GN_MVS_LB2_SAMPLES_BYTES")
        sprites = _c_integer(header, "GN_MVS_GENERIC_SPRITES_BYTES")
        bios = _c_integer(header, "GN_MVS_BIOS_BYTES")
        audio_bios = _c_integer(header, "GN_MVS_AUDIO_BIOS_BYTES")
        y_zoom = _c_integer(header, "GN_MVS_Y_ZOOM_BYTES")

        def bounds(cell: str) -> tuple[int, int]:
            match = re.search(r"`([^`]+?)\.\.([^`]+?)`", cell)
            if match is None:
                raise AssertionError(f"expected a numeric range in {cell!r}")
            return int(match.group(1), 0), int(match.group(2), 0)

        self.assertEqual(bounds(rules["program"]), (1, program))
        self.assertIn("even", rules["program"])
        fixed_bounds = bounds(rules["fixed"])
        self.assertEqual(fixed_bounds, (0x10000, fixed))
        self.assertIn("`0x10000` steps", rules["fixed"])
        self.assertEqual(bounds(rules["audio program"]), (0x20000, audio_program))
        self.assertEqual(bounds(rules["samples"]), (1, samples))
        self.assertEqual(bounds(rules["sprites"]), (1, sprites))
        self.assertEqual(int(re.search(r"0x[0-9a-fA-F]+", rules["bios"]).group(0), 16),
                         bios)
        self.assertEqual(
            int(re.search(r"0x[0-9a-fA-F]+", rules["audio bios"]).group(0), 16),
            audio_bios)
        self.assertEqual(
            int(re.search(r"0x[0-9a-fA-F]+", rules["y-zoom lookup"]).group(0), 16),
            y_zoom)
        # The audio-program floor is the sound-bus program minimum in code.
        bus = (ROOT / "src/mvs/mvs_bus.c").read_text(encoding="utf-8")
        floor = re.search(r"program_size < 0x([0-9a-fA-F]+)u", bus)
        self.assertIsNotNone(floor)
        self.assertEqual(int(floor.group(1), 16),
                         bounds(rules["audio program"])[0])

    def _check_importer_resource_limit(self, text: str) -> None:
        rows = _markdown_rows(text, ("Resource", "Limit"))
        row = next((item for item in rows
                    if item[0].lower().startswith(
                        "complete normalized gnmv output")), None)
        self.assertIsNotNone(row)
        cell = row[1]
        selected_role_max = _c_integer(ROOT / "src/host/mvs_archive.c",
                                       "SELECTED_ROLE_MAX")
        self.assertEqual(selected_role_max, 8)
        framing = 16 + selected_role_max * 12
        self.assertIn("96 MiB", cell)
        self.assertIn("`SELECTED_ROLE_MAX * 12`", cell)
        self.assertIn(f"`{framing}` framing bytes", cell)
        generic_max = _c_integer(ROOT / "include/glueyneo/glueyneo.h",
                                 "GN_MVS_GENERIC_MAX_MEDIA_BYTES")
        self.assertEqual(generic_max // (1024 * 1024), 96)

    def _check_m1_bank_mask(self, text: str) -> None:
        rows = _markdown_rows(text, ("M1 program size", "Bank mask"))
        documented: dict[int, int] = {}
        for row in rows:
            size = int(re.search(r"0x[0-9a-fA-F]+", row[0]).group(0), 16)
            mask = int(re.search(r"0x[0-9a-fA-F]+", row[1]).group(0), 16)
            documented[size] = mask
        self.assertEqual(set(documented), {0x20000, 0x40000, 0x80000})
        for size, mask in documented.items():
            formula = ((size - 1) if size <= 0x20000
                       else (size - 0x10000 - 1)) & 0x3FFFF
            self.assertEqual(mask, formula, hex(size))


if __name__ == "__main__":
    unittest.main()
