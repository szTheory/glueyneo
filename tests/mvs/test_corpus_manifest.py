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
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/mvs"))
import make_corpus  # noqa: E402

MANIFESTS = ROOT / "corpus/manifests"
GENERATED = ROOT / "corpus/generated"
SOURCE = ROOT / "corpus/source/mame-31e52312"
CONFIG = ROOT / "corpus/sets.json"
SCHEMA_PATH = ROOT / "corpus/schema/mvs-set-manifest-v1.schema.json"
DOCS = ROOT / "docs/mvs-media.md"
TABLES = GENERATED / "mvs_set_tables_v1.inc"
CATALOG = GENERATED / "gnset-v1.bin"

PINNED_GNSET_SHA256 = "156b440c8076c3c9ebfeccd9c1d3c8bb2d7f50e3f2788c1dff2a6b3e4e3bf023"
SET_ORDER = ("mslugx", "lastbld2", "lresort", "neobombe", "lastblad")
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
        self.assertEqual(schema["$defs"]["member"]["properties"]["role"]["enum"],
                         list(make_corpus.ROLE_NUMBER))
        self.assertEqual(schema["$defs"]["member"]["properties"]["transform"]["enum"],
                         list(make_corpus.TRANSFORM_NUMBER))
        self.assertEqual(schema["properties"]["provenance"]["$ref"], "#/$defs/provenance")
        self.assertIn("bios_ref", schema["properties"])

    def test_every_manifest_validates(self) -> None:
        self.assertEqual(set(self.manifests), set(SET_ORDER) | {self.bios_id})
        for set_id, manifest in self.manifests.items():
            with self.subTest(set_id=set_id):
                self._validate_manifest(manifest)

    def test_manifest_bytes_are_canonical(self) -> None:
        for path in sorted(MANIFESTS.glob("*.json")):
            with self.subTest(path=path.name):
                value = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(path.read_bytes(), make_corpus.canonical_json_bytes(value))

    def test_regeneration_is_byte_identical(self) -> None:
        manifests, table, catalog = make_corpus.generate_all(SOURCE, CONFIG)
        for name, data in manifests.items():
            with self.subTest(manifest=name):
                self.assertEqual((MANIFESTS / name).read_bytes(), data)
        self.assertEqual(TABLES.read_bytes(), table)
        self.assertEqual(CATALOG.read_bytes(), catalog)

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
        for set_id in SET_ORDER:
            manifest = self.manifests[set_id]
            self.assertEqual(len(manifest["members"]), EXPECTED_COUNTS[set_id])
            self.assertEqual(base, EXPECTED_BASES[set_id])
            base += EXPECTED_COUNTS[set_id]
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

    def test_docs_tables_agree_with_manifests(self) -> None:
        text = DOCS.read_text(encoding="utf-8")
        self._check_msx_docs(text)
        self._check_lb2_docs(text)
        self._check_generic_docs(text)
        self._check_generic_size_rules(text)

    def test_fixed_region_is_the_loaded_size(self) -> None:
        for set_id in SET_ORDER:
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
                    "profile", "provenance", "regions", "members"}
        self.assertTrue(required <= set(manifest))
        self.assertEqual(manifest["schema"], "mvs-set-manifest/v1")
        self.assertEqual(manifest["schema_version"], 1)
        self.assertIn(manifest["kind"], ("set", "bios"))
        self.assertRegex(manifest["set_id"], r"^[a-z0-9][a-z0-9-]*$")
        self.assertIn(manifest["profile"], ("msx", "lb2", "generic", "shared"))
        if manifest["kind"] == "set":
            self.assertEqual(manifest["bios_ref"], self.bios_id)
        else:
            self.assertNotIn("bios_ref", manifest)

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
            self.assertIn(member["transform"], make_corpus.TRANSFORM_NUMBER)
            self.assertGreater(member["size"], 0)
            self.assertGreaterEqual(member["destination"], 0)
            self.assertRegex(member["crc32"], r"^[0-9a-f]{8}$")
            self.assertRegex(member["sha1"], r"^[0-9a-f]{40}$")
        if manifest["kind"] == "bios":
            self.assertEqual(member_roles, set(SHARED_ROLES))
            self.assertEqual(set(regions), set(SHARED_ROLES))
        else:
            self.assertFalse(member_roles & set(SHARED_ROLES))
            self.assertEqual(set(regions), set(make_corpus.ROLE_BY_DATAAREA.values())
                             - {"bios"})
        for role, size in regions.items():
            if role == "bios":
                self.assertEqual(size, 0x80000)
            elif role in FIXED_ROLES:
                self.assertEqual(size, 0x20000)
            else:
                self.assertEqual(size, sum(member["size"] for member in members
                                           if member["role"] == role))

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
        self.assertIn("0x20000", rules["fixed"])
        self.assertIn("0x20000", rules["audio program"])
        self.assertIn("0x20000", rules["audio bios"])
        self.assertIn("0x20000", rules["y-zoom lookup"])
        self.assertIn("0x80000", rules["bios"])


if __name__ == "__main__":
    unittest.main()
