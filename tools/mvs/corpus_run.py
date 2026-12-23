#!/usr/bin/env python3
"""Private corpus orchestrator and path-free aggregate projector.

The private corpus is described by two documents:

* a tracked, path-free ``mvs-corpus-inventory/v1`` index of opaque title ids
  and, only for the five already-public sets, a public set id; and
* an ignored ``mvs-corpus-overlay/v1`` file that maps each opaque id to its
  local archive, BIOS and optional plan.

This orchestrator runs every indexed title through
``tools/mvs/qualify_runner.py`` inside a bounded per-task
``tempfile.TemporaryDirectory(prefix="glueyneo-corpus-")``, keeps only the
receipt in the private matrix, removes the scratch directory on success and on
failure, deduplicates faults by decode cell, and projects an allow-listed,
scanned aggregate for tracked publication.

The aggregate never contains a local path, archive name or bytes, per-title
result, private set name or private media hash. Every value is passed through
``tools/private_paths.py:scan_public_value`` before the file is written.

Standard library only.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]
for _path in (ROOT / "tools", ROOT / "tools/mvs"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import private_paths  # noqa: E402
import qualify_runner  # noqa: E402

INVENTORY_SCHEMA = "mvs-corpus-inventory/v1"
OVERLAY_SCHEMA = "mvs-corpus-overlay/v1"
AGGREGATE_SCHEMA = "mvs-corpus-aggregate/v1"
AGGREGATE_SCHEMA_V2 = "mvs-corpus-aggregate/v2"
FAMILY_MAP_SCHEMA = "mvs-opcode-families/v1"
FAMILY_DELTA_SCHEMA = "mvs-corpus-family-delta/v1"
BASELINE_SCHEMA = "mvs-corpus-baseline/v1"
MATRIX_SCHEMA = "mvs-corpus-matrix/v1"
INVENTORY_SCHEMA_PATH = ROOT / "corpus/schema/mvs-corpus-inventory-v1.schema.json"
OVERLAY_SCHEMA_PATH = ROOT / "corpus/schema/mvs-corpus-overlay-v1.schema.json"
AGGREGATE_SCHEMA_PATH = ROOT / "corpus/schema/mvs-corpus-aggregate-v1.schema.json"
AGGREGATE_V2_SCHEMA_PATH = ROOT / "corpus/schema/mvs-corpus-aggregate-v2.schema.json"
FAMILY_DELTA_SCHEMA_PATH = ROOT / "corpus/schema/mvs-corpus-family-delta-v1.schema.json"
BASELINE_SCHEMA_PATH = ROOT / "corpus/schema/mvs-corpus-baseline-v1.schema.json"
MEDIA_CAPS_HEADER = ROOT / "include/glueyneo/glueyneo.h"

# The only set ids whose per-title rows may enter the tracked aggregate. Every
# other title is anonymous there.
PUBLIC_SET_IDS = frozenset({"lastblad", "lastbld2", "lresort", "mslugx",
                            "neobombe"})
BASELINE_CLASSES = ("load_rejected", "media_rejected", "run_outcome")
FAMILY_UNKNOWN = "unknown"

DEFAULT_WORKERS = 2
MAX_WORKERS = 8
MAX_OVERLAY_PATH_BYTES = 4096
MAX_TITLES = 100_000

OPAQUE_ID_PATTERN = re.compile(r"^t-[0-9]{4,6}$")
HEX40_PATTERN = re.compile(r"^[0-9a-f]{40}$")
HEX64_PATTERN = re.compile(r"^[0-9a-f]{64}$")
DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
CELL_PATTERN = re.compile(r"^[0-9]{1,2}:[0-9]:[0-9]$")
FAMILY_TOKEN_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
TOKEN_PATTERN = qualify_runner.TOKEN_PATTERN

# The aggregate is an explicit allow-list. These keys are named here so a
# projection bug or a hostile caller fails closed even if the schema is skipped.
FORBIDDEN_FIELDS = frozenset({
    "local_path", "path", "archive", "archive_path", "zip_sha256",
    "media_identity_sha256", "media_sha256", "sha256", "per_title", "pc",
    "opcode", "capture", "pcm", "save", "opaque_id", "game", "bios",
})
AGGREGATE_KEYS = frozenset({
    "schema", "inventory_id", "source_revision", "catalog_sha256",
    "plan_sha256", "run_id", "denominator", "covered", "missing", "counts",
    "by_classification", "decode_cells", "public_titles", "anonymous_count",
})
DECODE_CELL_KEYS = frozenset({
    "classification", "component", "stage", "reason", "site", "device_cause",
    "underlying_status", "operation", "width", "cell", "ea_class", "family",
    "count", "public_set_ids", "anonymous_count",
})
PUBLIC_TITLE_KEYS = frozenset({"set_id", "classification", "frames_completed"})
FAULT_GROUP_TOKENS = ("component", "stage", "reason", "site", "device_cause",
                      "underlying_status", "operation")

# The tracked baseline binds the exact current media caps. Each field is read
# from the one C header that owns the values; there is no second hand-written
# cap table to drift.
MEDIA_CAP_CONSTANTS = {
    "max_region_bytes": "GN_MVS_MAX_REGION_BYTES",
    "max_media_bytes": "GN_MVS_MAX_MEDIA_BYTES",
    "lb2_max_media_bytes": "GN_MVS_LB2_MAX_MEDIA_BYTES",
    "bios_bytes": "GN_MVS_BIOS_BYTES",
    "program_bytes": "GN_MVS_PROGRAM_BYTES",
    "fixed_bytes": "GN_MVS_FIXED_BYTES",
    "audio_program_bytes": "GN_MVS_AUDIO_PROGRAM_BYTES",
    "audio_bios_bytes": "GN_MVS_AUDIO_BIOS_BYTES",
    "y_zoom_bytes": "GN_MVS_Y_ZOOM_BYTES",
    "samples_bytes": "GN_MVS_SAMPLES_BYTES",
    "lb2_samples_bytes": "GN_MVS_LB2_SAMPLES_BYTES",
    "sprites_bytes": "GN_MVS_SPRITES_BYTES",
}
MEDIA_CAPS_KEYS = frozenset(MEDIA_CAP_CONSTANTS)

# The generic-profile ceilings are a separate object so the frozen v1
# ``media_caps`` equality test keeps its exact 12-field meaning. Both objects
# are read from the same header and never hand-written.
GENERIC_MEDIA_CAP_CONSTANTS = {
    "generic_max_media_bytes": "GN_MVS_GENERIC_MAX_MEDIA_BYTES",
    "generic_max_region_bytes": "GN_MVS_GENERIC_MAX_REGION_BYTES",
    "generic_program_bytes": "GN_MVS_GENERIC_PROGRAM_BYTES",
    "generic_fixed_bytes": "GN_MVS_GENERIC_FIXED_BYTES",
    "generic_audio_program_bytes": "GN_MVS_GENERIC_AUDIO_PROGRAM_BYTES",
    "generic_sprites_bytes": "GN_MVS_GENERIC_SPRITES_BYTES",
}
GENERIC_MEDIA_CAPS_KEYS = frozenset(GENERIC_MEDIA_CAP_CONSTANTS)

BASELINE_KEYS = frozenset({
    "schema", "inventory_id", "source_revision", "catalog_sha256",
    "plan_sha256", "media_caps", "denominator", "covered", "missing",
    "partial", "counts", "by_classification", "public_titles",
    "anonymous_count", "media_rejection_semantics", "measurement",
})
BASELINE_V2_SCHEMA = "mvs-corpus-baseline/v2"
BASELINE_V2_KEYS = BASELINE_KEYS | {"generic_media_caps"}
BASELINE_V2_SCHEMA_PATH = ROOT / "corpus/schema/mvs-corpus-baseline-v2.schema.json"

DELTA_SCHEMA = "mvs-corpus-delta/v1"
DELTA_IDENTITY_KEYS = frozenset({
    "source_revision", "catalog_sha256", "plan_sha256", "inventory_id",
    "denominator",
})
DELTA_KEYS = frozenset({
    "schema", "before", "after", "counts", "by_classification_delta",
})
DELTA_COUNT_KEYS = frozenset({"before", "after"})
DEFAULT_V1_BASELINE = ROOT / "corpus/baseline/corpus-v1.json"

# --- Family-scoped fault delta (Phase 25, additive) ----------------------
FAMILY_DELTA_KEYS = frozenset({
    "schema", "batch", "denominator", "before", "after", "by_classification",
    "by_family", "by_family_delta", "by_classification_delta",
    "closed_families", "new_families",
})
FAMILY_DELTA_IDENTITY_KEYS = frozenset({
    "source_revision", "catalog_sha256", "plan_sha256", "inventory_id",
    "denominator", "run_id",
})
FAMILY_DELTA_BATCH_PATTERN = re.compile(r"^[0-9]{2}-[0-9]{2}$")

MISSING_KEYS = frozenset({"count", "reason"})
MEASUREMENT_KEYS = frozenset({"run_id", "command"})
BASELINE_COMMAND = "corpus_run.py --baseline"
BASELINE_V2_COMMAND = "corpus_run.py --baseline-v2"
BASELINE_MEDIA_SEMANTICS = (
    "media_rejected is a media-capacity or identity result, not an emulation "
    "failure")
MAX_MISSING_REASON_BYTES = 200

# A conservative bounded plan used when an overlay entry names no plan. A
# real inventory should supply a per-title plan; this default keeps the
# orchestrator total without inventing a free-form script.
DEFAULT_PLAN = {
    "schema": qualify_runner.PLAN_SCHEMA,
    "active_frames": 2,
    "frame_inputs": "0:0x20,1:0x0",
    "capture_frames": [0, 1],
    "sound_windows": None,
    "video_advance_frames": 0,
    "video_required": True,
    "audio_required": False,
}


class CorpusError(Exception):
    """A corpus orchestration or projection failure."""


class InventoryError(CorpusError):
    """The tracked index is not a valid ``mvs-corpus-inventory/v1`` document."""


class OverlayError(CorpusError):
    """The private overlay does not bind exactly to the frozen index."""


class AggregateError(CorpusError):
    """The projected aggregate is not a path-free allow-listed document."""


class BaselineError(CorpusError):
    """The baseline is not a path-free, identity-bound measurement."""


class DeltaError(CorpusError):
    """The delta is not a path-free, identity-bound comparison of two baselines."""


@dataclass
class CorpusResult:
    """The validated aggregate, the private matrix and the used scratch paths."""

    aggregate: dict[str, Any]
    matrix: dict[str, Any]
    breadth: dict[str, Any] | None = None
    scratch_paths: list[Path] = field(default_factory=list)


Qualify = Callable[..., dict[str, Any]]


# --- Canonical bytes and small validators --------------------------------

def canonical_json_bytes(value: Any) -> bytes:
    return qualify_runner.canonical_json_bytes(value)


def inventory_digest(titles: list[dict[str, Any]]) -> str:
    """SHA-256 of the canonical ``titles`` array, including its newline."""
    return hashlib.sha256(canonical_json_bytes(titles)).hexdigest()


def plan_identity(plan_digests: list[str]) -> str:
    """SHA-256 of the canonical sorted per-title plan digest multiset."""
    return hashlib.sha256(canonical_json_bytes(sorted(plan_digests))).hexdigest()


def run_identity(inventory_id: str, catalog_sha256: str) -> str:
    """Deterministic run id from the inventory and catalog identities."""
    return hashlib.sha256(canonical_json_bytes({
        "inventory_id": inventory_id,
        "catalog_sha256": catalog_sha256,
    })).hexdigest()


# --- Current media caps from the C header --------------------------------

def _evaluate_c_integer(expression: str, *, macro: str) -> int:
    """Evaluate one bounded integer C constant without executing arbitrary code."""
    cleaned = re.sub(r"\(\s*size_t\s*\)", "", expression)
    cleaned = re.sub(r"(?<=\d)[uUlL]+\b", "", cleaned)
    try:
        tree = ast.parse(cleaned.strip(), mode="eval")
    except SyntaxError as error:
        raise CorpusError(f"media cap {macro} is not a constant expression") from error
    allowed = (ast.Expression, ast.BinOp, ast.Mult, ast.Add, ast.Sub,
               ast.Constant, ast.UnaryOp, ast.UAdd, ast.USub)
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise CorpusError(f"media cap {macro} is not a plain integer expression")
        if isinstance(node, ast.Constant) and type(node.value) is not int:
            raise CorpusError(f"media cap {macro} is not a plain integer expression")
    value = eval(compile(tree, "<media-cap>", "eval"), {"__builtins__": {}}, {})
    if type(value) is not int or value <= 0:
        raise CorpusError(f"media cap {macro} is not a positive integer")
    return value


def _read_caps(header: Path, constants: dict[str, str]) -> dict[str, int]:
    """Read one named cap table from ``include/glueyneo/glueyneo.h``."""
    try:
        text = header.read_text(encoding="utf-8")
    except OSError as error:
        raise CorpusError(f"media cap header is unreadable: {error}") from error
    caps: dict[str, int] = {}
    for field, macro in constants.items():
        match = re.search(
            rf"^#define\s+{re.escape(macro)}\s+(.+?)\s*$", text, re.MULTILINE)
        if match is None:
            raise CorpusError(f"media cap {macro} is not defined")
        caps[field] = _evaluate_c_integer(match.group(1), macro=macro)
    return caps


def current_media_caps(header: Path = MEDIA_CAPS_HEADER) -> dict[str, int]:
    """Read every bound legacy media cap from ``include/glueyneo/glueyneo.h``."""
    return _read_caps(header, MEDIA_CAP_CONSTANTS)


def current_generic_media_caps(header: Path = MEDIA_CAPS_HEADER) -> dict[str, int]:
    """Read the six generic-profile ceilings from the same one C header."""
    return _read_caps(header, GENERIC_MEDIA_CAP_CONSTANTS)


def decode_cell(opcode: int) -> str:
    """One pure decode cell: ``top_nibble:size_bits:ea_mode``.

    Phase 23 uses this provisional cell key; Phase 25 maps cells to the
    authoritative instruction-family registry without changing this schema.
    """
    if type(opcode) is not int or not 0 <= opcode <= 0xFFFF:
        raise CorpusError("opcode must be an integer in [0, 0xFFFF]")
    return f"{opcode >> 12}:{(opcode >> 6) & 3}:{(opcode >> 3) & 7}"


class FamilyMap:
    """The generated ``mvs-opcode-families/v1`` projection of the registry.

    Patterns are exact-match and disjoint; ranges are a sorted, non-overlapping
    total partition of 0..0xFFFF used only as the fallback. Resolution is
    pattern-first, so a measured family is never widened by a coarse range.
    """

    def __init__(self, document: dict[str, Any]) -> None:
        _require(isinstance(document, dict), "family map must be an object",
                 AggregateError)
        _require(document.get("schema") == FAMILY_MAP_SCHEMA,
                 "family map schema is not mvs-opcode-families/v1",
                 AggregateError)
        families = document.get("families")
        patterns = document.get("patterns")
        ranges = document.get("ranges")
        _require(isinstance(families, list), "family map families must be a list",
                 AggregateError)
        _require(isinstance(patterns, list), "family map patterns must be a list",
                 AggregateError)
        _require(isinstance(ranges, list), "family map ranges must be a list",
                 AggregateError)
        self.names: list[str] = []
        for row in families:
            _require(isinstance(row, dict) and _is_int(row.get("id")) and
                     isinstance(row.get("name"), str) and
                     FAMILY_TOKEN_PATTERN.fullmatch(row["name"]) is not None,
                     "family map family row is malformed", AggregateError)
            self.names.append(row["name"])
        _require(len(self.names) == len(set(self.names)),
                 "family map family names are not unique", AggregateError)
        name_set = set(self.names)
        self.patterns: list[tuple[int, int, str]] = []
        pattern_keys = []
        for row in patterns:
            _require(isinstance(row, dict) and _is_int(row.get("mask")) and
                     _is_int(row.get("value")) and row.get("family") in name_set and
                     (row["value"] & ~row["mask"]) == 0,
                     "family map pattern row is malformed", AggregateError)
            self.patterns.append((row["mask"], row["value"], row["family"]))
            pattern_keys.append((row["mask"], row["value"]))
        _require(pattern_keys == sorted(pattern_keys),
                 "family map patterns are not sorted", AggregateError)
        self.ranges: list[tuple[int, int, str]] = []
        expected_first = 0
        for row in ranges:
            _require(isinstance(row, dict) and _is_int(row.get("first")) and
                     _is_int(row.get("last")) and row.get("family") in name_set,
                     "family map range row is malformed", AggregateError)
            _require(row["first"] == expected_first and row["last"] >= row["first"],
                     "family map ranges are not a contiguous total partition",
                     AggregateError)
            expected_first = row["last"] + 1
            self.ranges.append((row["first"], row["last"], row["family"]))
        _require(expected_first == 0x10000,
                 "family map ranges do not cover all 65536 opcodes", AggregateError)
        self.measured = {name for _, _, name in self.patterns}
        _require(bool(self.measured), "family map carries no measured family",
                 AggregateError)
        # Disjointness: no opcode may match two exact patterns.
        for opcode in range(0x10000):
            matches = sum(1 for mask, value, _ in self.patterns
                          if opcode & mask == value)
            _require(matches <= 1, "family map patterns overlap", AggregateError)

    @classmethod
    def load(cls, path: Path) -> "FamilyMap":
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise AggregateError("family map is unreadable") from error
        return cls(document)

    def resolve(self, opcode: int) -> str:
        for mask, value, name in self.patterns:
            if opcode & mask == value:
                return name
        for first, last, name in self.ranges:
            if first <= opcode <= last:
                return name
        raise AggregateError("opcode is not covered by the family map")


def resolve_workers(explicit: int | None) -> int:
    """Default to two workers; accept a bounded explicit override.

    Concurrency is never inferred from the host CPU count.
    """
    if explicit is None:
        return DEFAULT_WORKERS
    if type(explicit) is not int or not 1 <= explicit <= MAX_WORKERS:
        raise CorpusError(
            f"workers must be an integer in [1, {MAX_WORKERS}]")
    return explicit


def _is_int(value: Any) -> bool:
    return type(value) is int


def _require(condition: bool, message: str, error: type[CorpusError]) -> None:
    if not condition:
        raise error(message)


# --- Frozen index --------------------------------------------------------

def _assert_index_path_free(value: Any, location: str, *,
                            top_key: str | None = None) -> None:
    if isinstance(value, str):
        if top_key == "inventory_id":
            return
        if "/" in value or "\\" in value:
            raise InventoryError(f"path-like value at {location}")
        if re.fullmatch(r"[0-9a-f]{32,}", value):
            raise InventoryError(f"private digest at {location}")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _assert_index_path_free(item, f"{location}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _assert_index_path_free(item, f"{location}.{key}", top_key=key)


def validate_inventory(inventory: dict[str, Any]) -> None:
    """Validate the frozen, path-free title index."""
    _require(isinstance(inventory, dict), "inventory must be an object",
             InventoryError)
    _require(set(inventory) == {"schema", "inventory_id", "frozen_at",
                                "denominator", "titles"},
             "inventory fields differ", InventoryError)
    _require(inventory["schema"] == INVENTORY_SCHEMA,
             "inventory schema is not v1", InventoryError)
    _require(isinstance(inventory["inventory_id"], str) and
             HEX64_PATTERN.fullmatch(inventory["inventory_id"]) is not None,
             "inventory_id must be 64 lowercase hex", InventoryError)
    _require(isinstance(inventory["frozen_at"], str) and
             DATE_PATTERN.fullmatch(inventory["frozen_at"]) is not None,
             "frozen_at must be an ISO date", InventoryError)
    _require(_is_int(inventory["denominator"]) and
             1 <= inventory["denominator"] <= MAX_TITLES,
             "denominator is out of bounds", InventoryError)
    titles = inventory["titles"]
    _require(isinstance(titles, list) and 1 <= len(titles) <= MAX_TITLES,
             "titles must be a non-empty bounded list", InventoryError)
    opaque_ids: set[str] = set()
    public_ids: set[str] = set()
    for index, title in enumerate(titles):
        _require(isinstance(title, dict) and
                 set(title) == {"opaque_id", "public_set_id"},
                 f"title {index} fields differ", InventoryError)
        opaque = title["opaque_id"]
        _require(isinstance(opaque, str) and
                 OPAQUE_ID_PATTERN.fullmatch(opaque) is not None,
                 f"title {index} opaque_id is not a stable non-hash label",
                 InventoryError)
        _require(opaque not in opaque_ids,
                 f"duplicate opaque_id {opaque!r}", InventoryError)
        opaque_ids.add(opaque)
        public = title["public_set_id"]
        if public is not None:
            _require(isinstance(public, str) and public in PUBLIC_SET_IDS,
                     f"title {index} public_set_id is not a public set id",
                     InventoryError)
            _require(public not in public_ids,
                     f"duplicate public_set_id {public!r}", InventoryError)
            public_ids.add(public)
    _require(inventory["denominator"] == len(titles),
             "denominator does not match the frozen titles", InventoryError)
    _require(inventory["inventory_id"] == inventory_digest(titles),
             "inventory_id does not bind the canonical titles", InventoryError)
    _assert_index_path_free(titles, "titles")


def load_inventory(path: Path) -> dict[str, Any]:
    inventory = qualify_runner.load_json_object(path.read_bytes(),
                                                label="inventory")
    validate_inventory(inventory)
    return inventory


# --- Private overlay -----------------------------------------------------

def _validate_overlay_entry(entry: Any, opaque: str) -> None:
    _require(isinstance(entry, dict) and
             set(entry) == {"game", "bios", "plan"},
             f"overlay entry {opaque!r} fields differ", OverlayError)
    for key in ("game", "bios"):
        value = entry[key]
        _require(isinstance(value, str) and value and
                 len(value.encode("utf-8")) <= MAX_OVERLAY_PATH_BYTES,
                 f"overlay entry {opaque!r} {key} is not a bounded path",
                 OverlayError)
    plan = entry["plan"]
    _require(plan is None or (isinstance(plan, str) and plan and
                              len(plan.encode("utf-8")) <= MAX_OVERLAY_PATH_BYTES),
             f"overlay entry {opaque!r} plan is not a bounded path",
             OverlayError)


def validate_overlay(overlay: dict[str, Any], inventory: dict[str, Any]) -> None:
    """Require exactly one overlay entry per indexed title and no others."""
    _require(isinstance(overlay, dict), "overlay must be an object", OverlayError)
    _require(set(overlay) == {"schema", "inventory_id", "titles"},
             "overlay fields differ", OverlayError)
    _require(overlay["schema"] == OVERLAY_SCHEMA,
             "overlay schema is not v1", OverlayError)
    _require(overlay["inventory_id"] == inventory["inventory_id"],
             "overlay inventory_id does not match the frozen index", OverlayError)
    entries = overlay["titles"]
    _require(isinstance(entries, dict), "overlay titles must be an object",
             OverlayError)
    indexed = {title["opaque_id"] for title in inventory["titles"]}
    _require(set(entries) == indexed,
             "overlay must name exactly every indexed title",
             OverlayError)
    for opaque, entry in entries.items():
        _require(OPAQUE_ID_PATTERN.fullmatch(opaque) is not None,
                 "overlay key is not an opaque id", OverlayError)
        _validate_overlay_entry(entry, opaque)


def load_overlay(path: Path) -> dict[str, Any]:
    return qualify_runner.load_json_object(path.read_bytes(), label="overlay")


# --- Per-title execution -------------------------------------------------

def _resolve(base: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else base / path


def _set_ref(title: dict[str, Any]) -> dict[str, str]:
    if title["public_set_id"] is not None:
        return {"kind": "public", "id": title["public_set_id"]}
    return {"kind": "local", "opaque_id": title["opaque_id"]}


def run_title(title: dict[str, Any], entry: dict[str, Any], overlay_dir: Path,
              *, importer: Path, qualifier: Path, core: Path,
              catalog: Path | None, repo_root: Path,
              scratch_parent: Path | None, scratch_paths: list[Path],
              qualify: Qualify | None = None) -> dict[str, Any]:
    """Run one title in a bounded per-task directory and return its receipt.

    Only the validated receipt leaves the scratch directory; the normalized
    bundle and any captures are removed when the ``with`` block exits, on
    success and on failure.
    """
    plan_path = (None if entry["plan"] is None
                 else _resolve(overlay_dir, entry["plan"]))
    if plan_path is None:
        plan = dict(DEFAULT_PLAN)
        digest = qualify_runner.plan_sha256(plan)
    else:
        _require(plan_path.is_file(),
                 f"overlay plan for {title['opaque_id']!r} is not a file",
                 CorpusError)
        plan, digest = qualify_runner.load_plan(plan_path)
    game = _resolve(overlay_dir, entry["game"])
    bios = _resolve(overlay_dir, entry["bios"])
    for label, path in (("game", game), ("bios", bios)):
        _require(path.is_file(),
                 f"overlay {label} for {title['opaque_id']!r} is not a file",
                 CorpusError)
    set_ref = _set_ref(title)
    with tempfile.TemporaryDirectory(prefix="glueyneo-corpus-",
                                     dir=scratch_parent) as temporary:
        scratch_paths.append(Path(temporary))
        if qualify is None:
            receipt = qualify_runner.run_qualification(
                plan, plan_digest=digest, importer=importer,
                qualifier=qualifier, game=game, bios=bios, set_ref=set_ref,
                catalog=catalog, core=core, repo_root=repo_root)
        else:
            receipt = qualify(plan, plan_digest=digest, game=game, bios=bios,
                              set_ref=set_ref)
    qualify_runner.validate_receipt(receipt, plan)
    return {
        "opaque_id": title["opaque_id"],
        "public_set_id": title["public_set_id"],
        "plan": plan,
        "plan_sha256": digest,
        "receipt": receipt,
    }


# --- Private matrix and path-free aggregate ------------------------------

def _baseline_class(receipt: dict[str, Any]) -> str:
    if receipt["import"]["status"] != "ok":
        return "media_rejected"
    if receipt["load"]["status"] != "ok":
        return "load_rejected"
    return "run_outcome"


def _fault_group_key(fault: dict[str, Any], family: str) -> tuple[tuple[Any, ...], str, str]:
    cell = decode_cell(fault["opcode"])
    key = (fault["component"], fault["stage"], fault["reason"], fault["site"],
           fault["device_cause"], fault["underlying_status"],
           fault["operation"], fault["width"], cell, family)
    return key, cell, family


def build_matrix(inventory: dict[str, Any], records: dict[str, dict[str, Any]],
                 errors: list[dict[str, str]]) -> dict[str, Any]:
    """The private per-title matrix; it may carry exact PCs and opcodes."""
    titles = []
    for opaque in sorted(records):
        record = records[opaque]
        titles.append({
            "opaque_id": record["opaque_id"],
            "public_set_id": record["public_set_id"],
            "plan_sha256": record["plan_sha256"],
            "receipt": record["receipt"],
        })
    return {
        "schema": MATRIX_SCHEMA,
        "inventory_id": inventory["inventory_id"],
        "titles": titles,
        "errors": errors,
    }


def build_aggregate(inventory: dict[str, Any],
                    records: dict[str, dict[str, Any]],
                    family_map: FamilyMap | None = None) -> dict[str, Any]:
    """Project the validated receipts into the path-free tracked aggregate.

    With a family map the projection is the additive v2 schema: every fault
    opcode resolves pattern-first to a named registry family. Without one it
    stays the frozen v1 schema with the ``unknown`` family constant.
    """
    ordered = [records[opaque] for opaque in sorted(records)]
    _require(bool(ordered), "a corpus aggregate needs at least one receipt",
             AggregateError)
    identities = ordered[0]["receipt"]["identities"]
    for record in ordered[1:]:
        _require(record["receipt"]["identities"] == identities,
                 "every title must share one source/catalog identity",
                 AggregateError)
    counts = {name: 0 for name in BASELINE_CLASSES}
    by_classification: dict[str, int] = {}
    groups: dict[tuple[Any, ...], dict[str, Any]] = {}
    public_titles: list[dict[str, Any]] = []
    anonymous_count = 0
    for record in ordered:
        receipt = record["receipt"]
        classification = receipt["classification"]
        counts[_baseline_class(receipt)] += 1
        by_classification[classification] = (
            by_classification.get(classification, 0) + 1)
        public = record["public_set_id"]
        if public is None:
            anonymous_count += 1
        else:
            public_titles.append({
                "set_id": public,
                "classification": classification,
                "frames_completed": receipt["observations"]["frames_completed"],
            })
        fault = receipt["fault"]
        if fault is None:
            continue
        family = (family_map.resolve(fault["opcode"])
                  if family_map is not None else FAMILY_UNKNOWN)
        key, cell, family = _fault_group_key(fault, family)
        row = groups.get(key)
        if row is None:
            row = {
                "classification": classification,
                "component": fault["component"],
                "stage": fault["stage"],
                "reason": fault["reason"],
                "site": fault["site"],
                "device_cause": fault["device_cause"],
                "underlying_status": fault["underlying_status"],
                "operation": fault["operation"],
                "width": fault["width"],
                "cell": cell,
                "ea_class": int(cell.rsplit(":", 1)[1]),
                "family": family,
                "count": 0,
                "public_set_ids": [],
                "anonymous_count": 0,
            }
            groups[key] = row
        _require(row["classification"] == classification,
                 "one fault tuple produced two classifications", AggregateError)
        row["count"] += 1
        if public is None:
            row["anonymous_count"] += 1
        elif public not in row["public_set_ids"]:
            row["public_set_ids"].append(public)
    for row in groups.values():
        row["public_set_ids"].sort()
    decode_cells = sorted(
        groups.values(),
        key=lambda row: (row["classification"], row["family"], row["cell"],
                         row["width"], row["ea_class"], row["public_set_ids"],
                         row["anonymous_count"]))
    public_titles.sort(key=lambda row: row["set_id"])
    plan_sha256 = plan_identity([record["plan_sha256"] for record in ordered])
    aggregate = {
        "schema": AGGREGATE_SCHEMA_V2 if family_map is not None else AGGREGATE_SCHEMA,
        "inventory_id": inventory["inventory_id"],
        "source_revision": identities["source_revision"],
        "catalog_sha256": identities["catalog_sha256"],
        "plan_sha256": plan_sha256,
        "run_id": run_identity(inventory["inventory_id"],
                               identities["catalog_sha256"]),
        "denominator": inventory["denominator"],
        "covered": len(ordered),
        "missing": inventory["denominator"] - len(ordered),
        "counts": counts,
        "by_classification": by_classification,
        "decode_cells": decode_cells,
        "public_titles": public_titles,
        "anonymous_count": anonymous_count,
    }
    if family_map is not None:
        validate_aggregate_v2(aggregate, family_map)
    else:
        validate_aggregate(aggregate)
    return aggregate


def _walk_keys(value: Any, location: str = "aggregate") -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if isinstance(key, str) and key in FORBIDDEN_FIELDS:
                raise AggregateError(f"forbidden aggregate field at {location}")
            _walk_keys(item, f"{location}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _walk_keys(item, f"{location}[{index}]")


def _walk_digests(value: Any, location: str = "aggregate", *,
                  top_key: str | None = None) -> None:
    allowed = {"inventory_id", "catalog_sha256", "plan_sha256", "run_id"}
    if isinstance(value, str):
        if top_key == "source_revision" and HEX40_PATTERN.fullmatch(value):
            return
        if top_key in allowed and HEX64_PATTERN.fullmatch(value):
            return
        if re.fullmatch(r"[0-9a-f]{32,}", value):
            raise AggregateError(f"bare digest at {location}")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _walk_digests(item, f"{location}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _walk_digests(item, f"{location}.{key}", top_key=key)


def _validate_aggregate_body(aggregate: dict[str, Any], schema: str,
                             family_validator: Callable[[str], bool],
                             family_message: str) -> None:
    _require(isinstance(aggregate, dict), "aggregate must be an object",
             AggregateError)
    _require(set(aggregate) == AGGREGATE_KEYS,
             "aggregate fields differ", AggregateError)
    _require(aggregate["schema"] == schema,
             "aggregate schema differs", AggregateError)
    _require(isinstance(aggregate["inventory_id"], str) and
             HEX64_PATTERN.fullmatch(aggregate["inventory_id"]) is not None,
             "inventory_id must be 64 lowercase hex", AggregateError)
    _require(isinstance(aggregate["source_revision"], str) and
             HEX40_PATTERN.fullmatch(aggregate["source_revision"]) is not None,
             "source_revision must be 40 lowercase hex", AggregateError)
    for key in ("catalog_sha256", "plan_sha256", "run_id"):
        _require(isinstance(aggregate[key], str) and
                 HEX64_PATTERN.fullmatch(aggregate[key]) is not None,
                 f"{key} must be 64 lowercase hex", AggregateError)
    denominator = aggregate["denominator"]
    covered = aggregate["covered"]
    missing = aggregate["missing"]
    _require(_is_int(denominator) and 1 <= denominator <= MAX_TITLES,
             "denominator is out of bounds", AggregateError)
    _require(_is_int(covered) and 0 <= covered <= denominator,
             "covered is out of bounds", AggregateError)
    _require(_is_int(missing) and missing == denominator - covered,
             "missing must equal denominator - covered", AggregateError)
    counts = aggregate["counts"]
    _require(isinstance(counts, dict) and set(counts) == set(BASELINE_CLASSES),
             "counts fields differ", AggregateError)
    for name in BASELINE_CLASSES:
        _require(_is_int(counts[name]) and counts[name] >= 0,
                 f"counts.{name} is out of bounds", AggregateError)
    _require(sum(counts.values()) == covered,
             "baseline counts must sum to covered", AggregateError)
    by_classification = aggregate["by_classification"]
    _require(isinstance(by_classification, dict), "by_classification must be an object",
             AggregateError)
    for name, count in by_classification.items():
        _require(name in qualify_runner.CLASSES,
                 "by_classification has an unknown class", AggregateError)
        _require(_is_int(count) and count > 0,
                 "by_classification counts must be positive integers",
                 AggregateError)
    _require(sum(by_classification.values()) == covered,
             "classification counts must sum to covered", AggregateError)
    decode_cells = aggregate["decode_cells"]
    _require(isinstance(decode_cells, list), "decode_cells must be a list",
             AggregateError)
    for index, row in enumerate(decode_cells):
        _require(isinstance(row, dict) and set(row) == DECODE_CELL_KEYS,
                 f"decode_cells[{index}] fields differ", AggregateError)
        _require(row["classification"] in qualify_runner.CLASSES,
                 "decode cell classification is unknown", AggregateError)
        for key in FAULT_GROUP_TOKENS:
            _require(isinstance(row[key], str) and
                     TOKEN_PATTERN.fullmatch(row[key]) is not None,
                     f"decode cell {key} is not a token", AggregateError)
        _require(_is_int(row["width"]) and 0 <= row["width"] <= 2,
                 "decode cell width is out of bounds", AggregateError)
        _require(isinstance(row["cell"], str) and
                 CELL_PATTERN.fullmatch(row["cell"]) is not None,
                 "decode cell is malformed", AggregateError)
        _require(row["ea_class"] == int(row["cell"].rsplit(":", 1)[1]),
                 "ea_class disagrees with the decode cell", AggregateError)
        _require(isinstance(row["family"], str) and family_validator(row["family"]),
                 family_message, AggregateError)
        _require(_is_int(row["count"]) and row["count"] >= 1,
                 "decode cell count is out of bounds", AggregateError)
        public = row["public_set_ids"]
        _require(isinstance(public, list) and public == sorted(set(public)) and
                 all(item in PUBLIC_SET_IDS for item in public),
                 "decode cell public_set_ids are not sorted public set ids",
                 AggregateError)
        _require(_is_int(row["anonymous_count"]) and row["anonymous_count"] >= 0,
                 "decode cell anonymous_count is out of bounds", AggregateError)
        _require(row["count"] == len(public) + row["anonymous_count"],
                 "decode cell count disagrees with its grouping", AggregateError)
    public_titles = aggregate["public_titles"]
    _require(isinstance(public_titles, list), "public_titles must be a list",
             AggregateError)
    seen_sets: set[str] = set()
    for index, row in enumerate(public_titles):
        _require(isinstance(row, dict) and set(row) == PUBLIC_TITLE_KEYS,
                 f"public_titles[{index}] fields differ", AggregateError)
        _require(isinstance(row["set_id"], str) and
                 row["set_id"] in PUBLIC_SET_IDS,
                 "a public title row must use one of the five public set ids",
                 AggregateError)
        _require(row["set_id"] not in seen_sets,
                 "a public set id may appear at most once", AggregateError)
        seen_sets.add(row["set_id"])
        _require(row["classification"] in qualify_runner.CLASSES,
                 "public title classification is unknown", AggregateError)
        frames = row["frames_completed"]
        _require(frames is None or (_is_int(frames) and
                                    0 <= frames <= qualify_runner.MAX_ACTIVE_FRAMES),
                 "public title frames_completed is out of bounds", AggregateError)
    _require(_is_int(aggregate["anonymous_count"]) and
             aggregate["anonymous_count"] >= 0,
             "anonymous_count is out of bounds", AggregateError)
    _require(aggregate["anonymous_count"] + len(public_titles) == covered,
             "anonymous_count and public_titles must cover the run",
             AggregateError)
    _walk_keys(aggregate)
    _walk_digests(aggregate)
    try:
        private_paths.scan_public_value(aggregate)
    except private_paths.PrivatePathError as error:
        raise AggregateError("a private value survived the aggregate scan") from error


def validate_aggregate(aggregate: dict[str, Any]) -> None:
    """Strictly validate the frozen v1 aggregate (family is the unknown constant)."""
    _validate_aggregate_body(
        aggregate, AGGREGATE_SCHEMA,
        lambda family: family == FAMILY_UNKNOWN,
        "family is reserved as unknown in Phase 23")


def validate_aggregate_v2(aggregate: dict[str, Any],
                          family_map: FamilyMap | None = None) -> None:
    """Validate the additive v2 aggregate, optionally against the family map."""
    names = set(family_map.names) if family_map is not None else None
    _validate_aggregate_body(
        aggregate, AGGREGATE_SCHEMA_V2,
        lambda family: (FAMILY_TOKEN_PATTERN.fullmatch(family) is not None and
                        (names is None or family in names)),
        "aggregate family is not a token from the generated family map")


def _validate_aggregate_any(aggregate: dict[str, Any]) -> None:
    """Accept exactly a v1 or v2 aggregate as a baseline/delta input."""
    schema = aggregate.get("schema") if isinstance(aggregate, dict) else None
    if schema == AGGREGATE_SCHEMA:
        validate_aggregate(aggregate)
    elif schema == AGGREGATE_SCHEMA_V2:
        validate_aggregate_v2(aggregate)
    else:
        raise AggregateError("aggregate schema is not v1 or v2")


# --- Tracked 3-way baseline ----------------------------------------------

def _validate_missing_reason(reason: Any) -> None:
    _require(isinstance(reason, str) and reason.strip() == reason and reason,
             "a partial baseline needs a non-empty missing reason", BaselineError)
    _require(len(reason.encode("utf-8")) <= MAX_MISSING_REASON_BYTES,
             "the missing reason is too long", BaselineError)
    _require("/" not in reason and "\\" not in reason,
             "the missing reason must not be path-like", BaselineError)
    _require(re.fullmatch(r"[0-9a-f]{32,}", reason) is None,
             "the missing reason must not be a bare digest", BaselineError)


def _assemble_baseline(inventory: dict[str, Any], aggregate: dict[str, Any], *,
                       schema: str, media_caps: dict[str, int],
                       generic_media_caps: dict[str, int] | None,
                       missing_reason: str | None,
                       command: str) -> dict[str, Any]:
    """Project the aggregate into a baseline record for one schema version."""
    validate_inventory(inventory)
    _validate_aggregate_any(aggregate)
    _require(aggregate["inventory_id"] == inventory["inventory_id"],
             "the aggregate does not bind the frozen inventory", BaselineError)
    _require(aggregate["denominator"] == inventory["denominator"],
             "the aggregate denominator differs from the frozen index",
             BaselineError)
    denominator = inventory["denominator"]
    covered = aggregate["covered"]
    missing_count = denominator - covered
    if missing_count > 0:
        _require(missing_reason is not None,
                 "a partial run must record its missing reason", BaselineError)
        _validate_missing_reason(missing_reason)
    else:
        _require(missing_reason is None,
                 "a full run must not carry a missing reason", BaselineError)
    baseline = {
        "schema": schema,
        "inventory_id": inventory["inventory_id"],
        "source_revision": aggregate["source_revision"],
        "catalog_sha256": aggregate["catalog_sha256"],
        "plan_sha256": aggregate["plan_sha256"],
        "media_caps": media_caps,
        "denominator": denominator,
        "covered": covered,
        "missing": {"count": missing_count,
                    "reason": missing_reason if missing_count else None},
        "partial": missing_count > 0,
        "counts": dict(aggregate["counts"]),
        "by_classification": dict(aggregate["by_classification"]),
        "public_titles": [dict(row) for row in aggregate["public_titles"]],
        "anonymous_count": aggregate["anonymous_count"],
        "media_rejection_semantics": BASELINE_MEDIA_SEMANTICS,
        "measurement": {"run_id": aggregate["run_id"], "command": command},
    }
    if generic_media_caps is not None:
        baseline["generic_media_caps"] = generic_media_caps
    return baseline


def build_baseline(inventory: dict[str, Any], aggregate: dict[str, Any], *,
                   missing_reason: str | None = None,
                   command: str = BASELINE_COMMAND) -> dict[str, Any]:
    """Project the aggregate into the tracked 3-way baseline measurement.

    The baseline separates a media-capacity/identity result from an emulation
    outcome and records the denominator explicitly. A partial run carries a
    nonzero ``missing.count``, a reason and ``partial: true``; it is never
    presented as the full baseline.
    """
    baseline = _assemble_baseline(
        inventory, aggregate, schema=BASELINE_SCHEMA,
        media_caps=current_media_caps(), generic_media_caps=None,
        missing_reason=missing_reason, command=command)
    validate_baseline(baseline)
    return baseline


def build_baseline_v2(inventory: dict[str, Any], aggregate: dict[str, Any], *,
                      missing_reason: str | None = None,
                      command: str = BASELINE_V2_COMMAND) -> dict[str, Any]:
    """Project the aggregate into the v2 baseline with both cap objects.

    ``media_caps`` keeps the 12 legacy fields exactly as v1 so the frozen
    equality test stays meaningful; ``generic_media_caps`` adds the six generic
    ceilings. A partial run is recorded exactly as in v1.
    """
    baseline = _assemble_baseline(
        inventory, aggregate, schema=BASELINE_V2_SCHEMA,
        media_caps=current_media_caps(),
        generic_media_caps=current_generic_media_caps(),
        missing_reason=missing_reason, command=command)
    validate_baseline_v2(baseline)
    return baseline


def _validate_baseline_record(baseline: dict[str, Any], *, schema: str,
                              keys: frozenset[str], command: str,
                              generic: bool) -> None:
    """Strictly validate a tracked, path-free, identity-bound baseline."""
    _require(isinstance(baseline, dict), "baseline must be an object",
             BaselineError)
    _require(set(baseline) == keys, "baseline fields differ",
             BaselineError)
    _require(baseline["schema"] == schema,
             "baseline schema is not the expected version", BaselineError)
    _require(isinstance(baseline["inventory_id"], str) and
             HEX64_PATTERN.fullmatch(baseline["inventory_id"]) is not None,
             "inventory_id must be 64 lowercase hex", BaselineError)
    _require(isinstance(baseline["source_revision"], str) and
             HEX40_PATTERN.fullmatch(baseline["source_revision"]) is not None,
             "source_revision must be 40 lowercase hex", BaselineError)
    for key in ("catalog_sha256", "plan_sha256"):
        _require(isinstance(baseline[key], str) and
                 HEX64_PATTERN.fullmatch(baseline[key]) is not None,
                 f"{key} must be 64 lowercase hex", BaselineError)
    caps = baseline["media_caps"]
    _require(isinstance(caps, dict) and set(caps) == MEDIA_CAPS_KEYS,
             "media_caps fields differ", BaselineError)
    for field in MEDIA_CAPS_KEYS:
        _require(_is_int(caps[field]) and caps[field] > 0,
                 f"media_caps.{field} is not a positive integer", BaselineError)
    if generic:
        generic_caps = baseline["generic_media_caps"]
        _require(isinstance(generic_caps, dict) and
                 set(generic_caps) == GENERIC_MEDIA_CAPS_KEYS,
                 "generic_media_caps fields differ", BaselineError)
        for field in GENERIC_MEDIA_CAPS_KEYS:
            _require(_is_int(generic_caps[field]) and generic_caps[field] > 0,
                     f"generic_media_caps.{field} is not a positive integer",
                     BaselineError)
    denominator = baseline["denominator"]
    covered = baseline["covered"]
    _require(_is_int(denominator) and 1 <= denominator <= MAX_TITLES,
             "denominator is out of bounds", BaselineError)
    _require(_is_int(covered) and 0 <= covered <= denominator,
             "covered is out of bounds", BaselineError)
    missing = baseline["missing"]
    _require(isinstance(missing, dict) and set(missing) == MISSING_KEYS,
             "missing fields differ", BaselineError)
    _require(_is_int(missing["count"]) and missing["count"] >= 0,
             "missing.count is out of bounds", BaselineError)
    _require(missing["count"] == denominator - covered,
             "missing.count must equal denominator - covered", BaselineError)
    _require(isinstance(baseline["partial"], bool),
             "partial must be a boolean", BaselineError)
    _require(baseline["partial"] == (missing["count"] > 0),
             "partial must be true exactly when titles are missing",
             BaselineError)
    if baseline["partial"]:
        _validate_missing_reason(missing["reason"])
    else:
        _require(missing["reason"] is None,
                 "a full baseline must have a null missing reason", BaselineError)
    counts = baseline["counts"]
    _require(isinstance(counts, dict) and set(counts) == set(BASELINE_CLASSES),
             "counts fields differ", BaselineError)
    for name in BASELINE_CLASSES:
        _require(_is_int(counts[name]) and counts[name] >= 0,
                 f"counts.{name} is out of bounds", BaselineError)
    _require(sum(counts.values()) == covered,
             "baseline counts must sum to covered", BaselineError)
    by_classification = baseline["by_classification"]
    _require(isinstance(by_classification, dict),
             "by_classification must be an object", BaselineError)
    for name, count in by_classification.items():
        _require(name in qualify_runner.CLASSES,
                 "by_classification has an unknown class", BaselineError)
        _require(_is_int(count) and count > 0,
                 "by_classification counts must be positive integers",
                 BaselineError)
    _require(sum(by_classification.values()) == covered,
             "classification counts must sum to covered", BaselineError)
    public_titles = baseline["public_titles"]
    _require(isinstance(public_titles, list), "public_titles must be a list",
             BaselineError)
    seen_sets: set[str] = set()
    for index, row in enumerate(public_titles):
        _require(isinstance(row, dict) and set(row) == PUBLIC_TITLE_KEYS,
                 f"public_titles[{index}] fields differ", BaselineError)
        _require(isinstance(row["set_id"], str) and
                 row["set_id"] in PUBLIC_SET_IDS,
                 "a public title row must use one of the five public set ids",
                 BaselineError)
        _require(row["set_id"] not in seen_sets,
                 "a public set id may appear at most once", BaselineError)
        seen_sets.add(row["set_id"])
        _require(row["classification"] in qualify_runner.CLASSES,
                 "public title classification is unknown", BaselineError)
        frames = row["frames_completed"]
        _require(frames is None or (_is_int(frames) and
                                    0 <= frames <= qualify_runner.MAX_ACTIVE_FRAMES),
                 "public title frames_completed is out of bounds", BaselineError)
    anonymous_count = baseline["anonymous_count"]
    _require(_is_int(anonymous_count) and anonymous_count >= 0,
             "anonymous_count is out of bounds", BaselineError)
    _require(anonymous_count + len(public_titles) == covered,
             "anonymous_count and public_titles must cover the run",
             BaselineError)
    _require(baseline["media_rejection_semantics"] ==
             BASELINE_MEDIA_SEMANTICS,
             "the baseline must state the media-rejection semantics",
             BaselineError)
    measurement = baseline["measurement"]
    _require(isinstance(measurement, dict) and
             set(measurement) == MEASUREMENT_KEYS,
             "measurement fields differ", BaselineError)
    _require(isinstance(measurement["run_id"], str) and
             HEX64_PATTERN.fullmatch(measurement["run_id"]) is not None,
             "measurement.run_id must be 64 lowercase hex", BaselineError)
    _require(measurement["command"] == command,
             "measurement.command is not the documented baseline command",
             BaselineError)
    _walk_keys(baseline)
    _walk_digests(baseline)
    try:
        private_paths.scan_public_value(baseline)
    except private_paths.PrivatePathError as error:
        raise BaselineError("a private value survived the baseline scan") from error


def validate_baseline(baseline: dict[str, Any]) -> None:
    """Strictly validate the tracked, path-free, v1 baseline."""
    _validate_baseline_record(
        baseline, schema=BASELINE_SCHEMA, keys=BASELINE_KEYS,
        command=BASELINE_COMMAND, generic=False)


def validate_baseline_v2(baseline: dict[str, Any]) -> None:
    """Strictly validate the v2 baseline with both cap objects."""
    _validate_baseline_record(
        baseline, schema=BASELINE_V2_SCHEMA, keys=BASELINE_V2_KEYS,
        command=BASELINE_V2_COMMAND, generic=True)


# --- Before/after delta --------------------------------------------------

def _validate_baseline_any(baseline: dict[str, Any]) -> None:
    """Accept exactly a v1 or v2 baseline as a delta input."""
    if not isinstance(baseline, dict):
        raise BaselineError("a delta input must be a baseline object")
    schema = baseline.get("schema")
    if schema == BASELINE_SCHEMA:
        validate_baseline(baseline)
    elif schema == BASELINE_V2_SCHEMA:
        validate_baseline_v2(baseline)
    else:
        raise BaselineError("a delta input must be a v1 or v2 baseline")


def _validate_delta_identity(block: Any, *, label: str) -> None:
    _require(isinstance(block, dict) and set(block) == DELTA_IDENTITY_KEYS,
             f"delta {label} identity fields differ", DeltaError)
    _require(isinstance(block["source_revision"], str) and
             HEX40_PATTERN.fullmatch(block["source_revision"]) is not None,
             f"delta {label} source_revision must be 40 lowercase hex",
             DeltaError)
    for key in ("catalog_sha256", "plan_sha256", "inventory_id"):
        _require(isinstance(block[key], str) and
                 HEX64_PATTERN.fullmatch(block[key]) is not None,
                 f"delta {label} {key} must be 64 lowercase hex", DeltaError)
    _require(_is_int(block["denominator"]) and
             1 <= block["denominator"] <= MAX_TITLES,
             f"delta {label} denominator is out of bounds", DeltaError)


def validate_delta(delta: dict[str, Any]) -> None:
    """Strictly validate the path-free, identity-bound before/after delta."""
    _require(isinstance(delta, dict), "delta must be an object", DeltaError)
    _require(set(delta) == DELTA_KEYS, "delta fields differ", DeltaError)
    _require(delta["schema"] == DELTA_SCHEMA, "delta schema is not v1",
             DeltaError)
    before = delta["before"]
    after = delta["after"]
    _validate_delta_identity(before, label="before")
    _validate_delta_identity(after, label="after")
    _require(before["inventory_id"] == after["inventory_id"],
             "a delta needs one inventory identity", DeltaError)
    _require(before["denominator"] == after["denominator"],
             "a delta needs one denominator", DeltaError)
    counts = delta["counts"]
    _require(isinstance(counts, dict) and set(counts) == set(BASELINE_CLASSES),
             "delta counts fields differ", DeltaError)
    count_delta = 0
    for name in BASELINE_CLASSES:
        entry = counts[name]
        _require(isinstance(entry, dict) and set(entry) == DELTA_COUNT_KEYS,
                 f"delta counts.{name} fields differ", DeltaError)
        for side in ("before", "after"):
            _require(_is_int(entry[side]) and entry[side] >= 0,
                     f"delta counts.{name}.{side} is out of bounds", DeltaError)
        count_delta += entry["after"] - entry["before"]
    by_classification_delta = delta["by_classification_delta"]
    _require(isinstance(by_classification_delta, dict),
             "by_classification_delta must be an object", DeltaError)
    for name, value in by_classification_delta.items():
        _require(name in qualify_runner.CLASSES,
                 "by_classification_delta has an unknown class", DeltaError)
        _require(_is_int(value),
                 "by_classification_delta values must be integers", DeltaError)
    _require(sum(by_classification_delta.values()) == count_delta,
             "delta counts and classification differences must reconcile",
             DeltaError)
    try:
        _walk_keys(delta)
        _walk_digests(delta)
    except AggregateError as error:
        raise DeltaError(str(error)) from error
    try:
        private_paths.scan_public_value(delta)
    except private_paths.PrivatePathError as error:
        raise DeltaError("a private value survived the delta scan") from error


def build_delta(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    """Compute the identity-bound before/after delta from two baselines.

    The two records must bind one inventory and denominator; the counts and the
    classification differences are recomputed from the baselines, never trusted
    from a caller.
    """
    _validate_baseline_any(before)
    _validate_baseline_any(after)
    _require(before["inventory_id"] == after["inventory_id"],
             "a delta needs one inventory identity", DeltaError)
    _require(before["denominator"] == after["denominator"],
             "a delta needs one denominator", DeltaError)
    counts = {
        name: {"before": before["counts"][name], "after": after["counts"][name]}
        for name in sorted(BASELINE_CLASSES)
    }
    classes = sorted(set(before["by_classification"]) |
                     set(after["by_classification"]))
    by_classification_delta = {
        name: (after["by_classification"].get(name, 0) -
               before["by_classification"].get(name, 0))
        for name in classes
    }
    delta = {
        "schema": DELTA_SCHEMA,
        "before": {key: before[key] for key in DELTA_IDENTITY_KEYS},
        "after": {key: after[key] for key in DELTA_IDENTITY_KEYS},
        "counts": counts,
        "by_classification_delta": by_classification_delta,
    }
    validate_delta(delta)
    return delta


def write_baseline(baseline: dict[str, Any], path: Path) -> None:
    validate_baseline(baseline)
    _write_json(baseline, path)


def _family_fault_counts(aggregate: dict[str, Any]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in aggregate["decode_cells"]:
        counts[row["family"]] = counts.get(row["family"], 0) + row["count"]
    return counts


def build_family_delta(before: dict[str, Any], after: dict[str, Any], *,
                       batch: str,
                       family_map: FamilyMap | None = None) -> dict[str, Any]:
    """Recompute the per-batch family fault-count delta from two v2 aggregates.

    Every count is recomputed from the aggregates; ``closed_families`` and
    ``new_families`` are never trusted from a caller.
    """
    validate_aggregate_v2(before, family_map)
    validate_aggregate_v2(after, family_map)
    _require(FAMILY_DELTA_BATCH_PATTERN.fullmatch(batch) is not None,
             "batch must be a MM-NN token", DeltaError)
    _require(before["inventory_id"] == after["inventory_id"],
             "a family delta needs one inventory identity", DeltaError)
    _require(before["denominator"] == after["denominator"],
             "a family delta needs one denominator", DeltaError)
    before_family = _family_fault_counts(before)
    after_family = _family_fault_counts(after)
    families = sorted(set(before_family) | set(after_family))
    by_family_delta = {
        name: {"before": before_family.get(name, 0),
               "after": after_family.get(name, 0)}
        for name in families
    }
    by_family = {name: after_family[name] for name in sorted(after_family)}
    by_classification = {name: after["by_classification"][name]
                         for name in sorted(after["by_classification"])}
    classes = sorted(set(before["by_classification"]) |
                     set(after["by_classification"]))
    by_classification_delta = {
        name: after["by_classification"].get(name, 0) -
              before["by_classification"].get(name, 0)
        for name in classes
    }
    closed_families = sorted(
        name for name in families
        if before_family.get(name, 0) > 0 and after_family.get(name, 0) == 0)
    new_families = sorted(
        name for name in families
        if after_family.get(name, 0) > 0 and before_family.get(name, 0) == 0)
    delta = {
        "schema": FAMILY_DELTA_SCHEMA,
        "batch": batch,
        "denominator": after["denominator"],
        "before": {key: before[key] for key in FAMILY_DELTA_IDENTITY_KEYS},
        "after": {key: after[key] for key in FAMILY_DELTA_IDENTITY_KEYS},
        "by_classification": by_classification,
        "by_family": by_family,
        "by_family_delta": by_family_delta,
        "by_classification_delta": by_classification_delta,
        "closed_families": closed_families,
        "new_families": new_families,
    }
    validate_family_delta(delta)
    return delta


def _validate_family_identity(block: Any, *, label: str) -> None:
    _require(isinstance(block, dict) and set(block) == FAMILY_DELTA_IDENTITY_KEYS,
             f"family delta {label} identity fields differ", DeltaError)
    _require(isinstance(block["source_revision"], str) and
             HEX40_PATTERN.fullmatch(block["source_revision"]) is not None,
             f"family delta {label} source_revision must be 40 lowercase hex",
             DeltaError)
    for key in ("catalog_sha256", "plan_sha256", "inventory_id", "run_id"):
        _require(isinstance(block[key], str) and
                 HEX64_PATTERN.fullmatch(block[key]) is not None,
                 f"family delta {label} {key} must be 64 lowercase hex", DeltaError)
    _require(_is_int(block["denominator"]) and
             1 <= block["denominator"] <= MAX_TITLES,
             f"family delta {label} denominator is out of bounds", DeltaError)


def validate_family_delta(delta: dict[str, Any]) -> None:
    """Strictly validate the path-free, identity-bound family delta."""
    _require(isinstance(delta, dict), "family delta must be an object", DeltaError)
    _require(set(delta) == FAMILY_DELTA_KEYS, "family delta fields differ", DeltaError)
    _require(delta["schema"] == FAMILY_DELTA_SCHEMA,
             "family delta schema is not v1", DeltaError)
    _require(isinstance(delta["batch"], str) and
             FAMILY_DELTA_BATCH_PATTERN.fullmatch(delta["batch"]) is not None,
             "family delta batch is malformed", DeltaError)
    _require(_is_int(delta["denominator"]) and
             1 <= delta["denominator"] <= MAX_TITLES,
             "family delta denominator is out of bounds", DeltaError)
    _validate_family_identity(delta["before"], label="before")
    _validate_family_identity(delta["after"], label="after")
    _require(delta["before"]["inventory_id"] == delta["after"]["inventory_id"],
             "a family delta needs one inventory identity", DeltaError)
    _require(delta["before"]["denominator"] == delta["after"]["denominator"] ==
             delta["denominator"],
             "a family delta needs one denominator", DeltaError)
    by_classification = delta["by_classification"]
    _require(isinstance(by_classification, dict),
             "family delta by_classification must be an object", DeltaError)
    for name, count in by_classification.items():
        _require(name in qualify_runner.CLASSES,
                 "family delta by_classification has an unknown class", DeltaError)
        _require(_is_int(count) and count >= 0,
                 "family delta by_classification counts must be non-negative",
                 DeltaError)
    by_family = delta["by_family"]
    _require(isinstance(by_family, dict),
             "family delta by_family must be an object", DeltaError)
    for name, count in by_family.items():
        _require(FAMILY_TOKEN_PATTERN.fullmatch(name) is not None,
                 "family delta by_family key is not a token", DeltaError)
        _require(_is_int(count) and count > 0,
                 "family delta by_family counts must be positive", DeltaError)
    by_family_delta = delta["by_family_delta"]
    _require(isinstance(by_family_delta, dict),
             "family delta by_family_delta must be an object", DeltaError)
    for name, entry in by_family_delta.items():
        _require(FAMILY_TOKEN_PATTERN.fullmatch(name) is not None,
                 "family delta by_family_delta key is not a token", DeltaError)
        _require(isinstance(entry, dict) and set(entry) == DELTA_COUNT_KEYS,
                 "family delta by_family_delta entry fields differ", DeltaError)
        for side in ("before", "after"):
            _require(_is_int(entry[side]) and entry[side] >= 0,
                     "family delta by_family_delta counts must be non-negative",
                     DeltaError)
        _require(by_family.get(name, 0) == entry["after"],
                 "family delta by_family disagrees with its delta", DeltaError)
    _require(set(by_family) ==
             {name for name, entry in by_family_delta.items() if entry["after"] > 0},
             "family delta by_family must name every after-state family", DeltaError)
    by_classification_delta = delta["by_classification_delta"]
    _require(isinstance(by_classification_delta, dict),
             "family delta by_classification_delta must be an object", DeltaError)
    for name, value in by_classification_delta.items():
        _require(name in qualify_runner.CLASSES,
                 "family delta by_classification_delta has an unknown class",
                 DeltaError)
        _require(_is_int(value),
                 "family delta by_classification_delta values must be integers",
                 DeltaError)
    closed = sorted(name for name, entry in by_family_delta.items()
                    if entry["before"] > 0 and entry["after"] == 0)
    new = sorted(name for name, entry in by_family_delta.items()
                 if entry["before"] == 0 and entry["after"] > 0)
    _require(delta["closed_families"] == closed,
             "family delta closed_families is not recomputed", DeltaError)
    _require(delta["new_families"] == new,
             "family delta new_families is not recomputed", DeltaError)
    try:
        _walk_keys(delta)
        _walk_digests(delta)
    except AggregateError as error:
        raise DeltaError(str(error)) from error
    try:
        private_paths.scan_public_value(delta)
    except private_paths.PrivatePathError as error:
        raise DeltaError("a private value survived the family delta scan") from error


def write_baseline_v2(baseline: dict[str, Any], path: Path) -> None:
    validate_baseline_v2(baseline)
    _write_json(baseline, path)


def write_delta(delta: dict[str, Any], path: Path) -> None:
    validate_delta(delta)
    _write_json(delta, path)


def write_family_delta(delta: dict[str, Any], path: Path) -> None:
    validate_family_delta(delta)
    _write_json(delta, path)


def _write_json(value: dict[str, Any], path: Path) -> None:
    data = canonical_json_bytes(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    temporary.write_bytes(data)
    os.replace(temporary, path)


def write_matrix(matrix: dict[str, Any], matrix_dir: Path) -> Path:
    path = matrix_dir / "matrix.json"
    _write_json(matrix, path)
    return path


def write_aggregate(aggregate: dict[str, Any], path: Path) -> None:
    validate_aggregate(aggregate)
    _write_json(aggregate, path)


def write_aggregate_v2(aggregate: dict[str, Any], path: Path,
                       family_map: FamilyMap | None = None) -> None:
    validate_aggregate_v2(aggregate, family_map)
    _write_json(aggregate, path)


# --- Orchestration -------------------------------------------------------

def run_corpus(inventory: dict[str, Any], overlay: dict[str, Any],
               overlay_dir: Path, *, importer: Path, qualifier: Path,
               core: Path, catalog: Path | None, repo_root: Path = ROOT,
               workers: int | None = None,
               scratch_parent: Path | None = None,
               matrix_dir: Path,
               aggregate_path: Path | None = None,
               aggregate_v2_path: Path | None = None,
               breadth_path: Path | None = None,
               family_map: FamilyMap | None = None,
               qualify: Qualify | None = None,
               allow_partial: bool = False) -> CorpusResult:
    """Run every indexed title, write the private matrix and the aggregate.

    By default any worker failure cancels the run and raises. With
    ``allow_partial`` a failed title stays in the private matrix errors and is
    excluded from ``covered``, so the caller can record an explicit partial
    baseline instead of presenting a full one.
    """
    validate_inventory(inventory)
    validate_overlay(overlay, inventory)
    worker_count = resolve_workers(workers)
    titles = {title["opaque_id"]: title for title in inventory["titles"]}
    entries = overlay["titles"]
    scratch_paths: list[Path] = []
    records: dict[str, dict[str, Any]] = {}
    errors: list[dict[str, str]] = []

    cancelled = threading.Event()

    def task(opaque: str) -> dict[str, Any]:
        if cancelled.is_set():
            raise CorpusError("corpus run cancelled after a worker failure")
        try:
            return run_title(
                titles[opaque], entries[opaque], overlay_dir,
                importer=importer, qualifier=qualifier, core=core,
                catalog=catalog, repo_root=repo_root,
                scratch_parent=scratch_parent, scratch_paths=scratch_paths,
                qualify=qualify)
        except BaseException:
            if not allow_partial:
                cancelled.set()
            raise

    pool = ThreadPoolExecutor(max_workers=worker_count)
    try:
        futures = {pool.submit(task, opaque): opaque
                   for opaque in sorted(titles)}
        for future in as_completed(futures):
            opaque = futures[future]
            try:
                records[opaque] = future.result()
            except Exception as error:  # noqa: BLE001 - fail closed on any worker error
                errors.append({"opaque_id": opaque, "error": str(error)})
                if allow_partial:
                    continue
                cancelled.set()
                for pending in futures:
                    pending.cancel()
                break
    finally:
        pool.shutdown(wait=True, cancel_futures=True)

    matrix = build_matrix(inventory, records, errors)
    if errors and not allow_partial:
        write_matrix(matrix, matrix_dir)
        raise CorpusError(
            "corpus run failed: " + "; ".join(
                f"{item['opaque_id']}: {item['error']}" for item in errors))
    write_matrix(matrix, matrix_dir)
    aggregate = build_aggregate(inventory, records, family_map)
    if aggregate_path is not None:
        write_aggregate(aggregate, aggregate_path)
    if aggregate_v2_path is not None:
        write_aggregate_v2(aggregate, aggregate_v2_path, family_map)
    breadth = None
    if breadth_path is not None:
        # Imported here: breadth_ladder imports this module at load time.
        import breadth_ladder
        breadth = breadth_ladder.build_breadth(inventory, records)
        breadth_ladder.write_breadth(breadth, breadth_path)
    return CorpusResult(aggregate=aggregate, matrix=matrix, breadth=breadth,
                        scratch_paths=scratch_paths)


# --- CLI -----------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--overlay", required=True)
    parser.add_argument("--importer", required=True)
    parser.add_argument("--qualifier", required=True)
    parser.add_argument("--core", required=True)
    parser.add_argument("--catalog")
    parser.add_argument("--matrix-dir", required=True)
    parser.add_argument("--aggregate")
    parser.add_argument("--aggregate-v2")
    parser.add_argument("--breadth")
    parser.add_argument("--family-map")
    parser.add_argument("--baseline")
    parser.add_argument("--baseline-v2")
    parser.add_argument("--delta")
    parser.add_argument("--delta-before", default=str(DEFAULT_V1_BASELINE))
    parser.add_argument("--family-delta")
    parser.add_argument("--family-delta-before")
    parser.add_argument("--batch")
    parser.add_argument("--allow-partial", action="store_true")
    parser.add_argument("--missing-reason")
    parser.add_argument("--workers", type=int)
    parser.add_argument("--scratch-parent")
    parser.add_argument("--repo-root", default=str(ROOT))
    arguments = parser.parse_args(argv)
    try:
        if arguments.aggregate and arguments.aggregate_v2:
            raise CorpusError("give --aggregate or --aggregate-v2, not both")
        if not arguments.aggregate and not arguments.aggregate_v2:
            raise CorpusError("one of --aggregate or --aggregate-v2 is required")
        if arguments.aggregate and arguments.family_map:
            raise CorpusError("--family-map requires --aggregate-v2")
        if (arguments.aggregate_v2 or arguments.family_delta) and not arguments.family_map:
            raise CorpusError("--aggregate-v2 and --family-delta require --family-map")
        if arguments.family_delta and not arguments.batch:
            raise CorpusError("--family-delta requires --batch")
        if arguments.family_delta and not arguments.family_delta_before:
            raise CorpusError("--family-delta requires --family-delta-before")
        family_map = (FamilyMap.load(Path(arguments.family_map))
                      if arguments.family_map else None)
        inventory_path = Path(arguments.inventory)
        overlay_path = Path(arguments.overlay)
        inventory = load_inventory(inventory_path)
        overlay = load_overlay(overlay_path)
        result = run_corpus(
            inventory, overlay, overlay_path.resolve().parent,
            importer=Path(arguments.importer),
            qualifier=Path(arguments.qualifier),
            core=Path(arguments.core),
            catalog=Path(arguments.catalog) if arguments.catalog else None,
            repo_root=Path(arguments.repo_root),
            workers=arguments.workers,
            scratch_parent=(Path(arguments.scratch_parent)
                            if arguments.scratch_parent else None),
            matrix_dir=Path(arguments.matrix_dir),
            aggregate_path=(Path(arguments.aggregate)
                            if arguments.aggregate else None),
            aggregate_v2_path=(Path(arguments.aggregate_v2)
                               if arguments.aggregate_v2 else None),
            breadth_path=(Path(arguments.breadth)
                          if arguments.breadth else None),
            family_map=family_map,
            allow_partial=arguments.allow_partial)
        if arguments.baseline:
            baseline = build_baseline(
                inventory, result.aggregate,
                missing_reason=arguments.missing_reason)
            write_baseline(baseline, Path(arguments.baseline))
            if baseline["partial"]:
                print("corpus_run: partial run: "
                      f"{baseline['missing']['count']} of "
                      f"{baseline['denominator']} titles missing "
                      f"({baseline['missing']['reason']})", file=sys.stderr)
        v2_baseline = None
        if arguments.baseline_v2 or arguments.delta:
            v2_baseline = build_baseline_v2(
                inventory, result.aggregate,
                missing_reason=arguments.missing_reason)
            if arguments.baseline_v2:
                write_baseline_v2(v2_baseline, Path(arguments.baseline_v2))
                if v2_baseline["partial"]:
                    print("corpus_run: partial v2 run: "
                          f"{v2_baseline['missing']['count']} of "
                          f"{v2_baseline['denominator']} titles missing "
                          f"({v2_baseline['missing']['reason']})",
                          file=sys.stderr)
        if arguments.delta:
            before = qualify_runner.load_json_object(
                Path(arguments.delta_before).read_bytes(),
                label="delta before baseline")
            delta = build_delta(before, v2_baseline)
            write_delta(delta, Path(arguments.delta))
        if arguments.family_delta:
            before_aggregate = qualify_runner.load_json_object(
                Path(arguments.family_delta_before).read_bytes(),
                label="family delta before aggregate")
            family_delta = build_family_delta(
                before_aggregate, result.aggregate, batch=arguments.batch,
                family_map=family_map)
            write_family_delta(family_delta, Path(arguments.family_delta))
    except (CorpusError, OSError) as error:
        print(f"corpus_run: {error}", file=sys.stderr)
        return 1
    print(result.aggregate["run_id"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
