#!/usr/bin/env python3
"""Five-rung claims ladder and the path-free breadth projection.

Media-admitted, boots, attract, start-observed and input-driven playable are
five separate three-valued predicates (``observed``, ``not_observed``,
``unknown``). Each later rung is measured only over the titles the previous
rung observed, so the denominator chain is explicit and no title reaches the
playable rung from a boot, attract or start observation alone.

``build_breadth`` validates every receipt, requires one shared identity and a
full run, and projects one allow-listed, path-free ``mvs-corpus-breadth/v1``
record. Tracked per-title rows name only the already-public set ids; every
other title contributes only to an anonymous count. The record binds the
source, core, catalog, corpus-inventory and plan identities.

Standard library only.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for _path in (ROOT, ROOT / "tools", ROOT / "tools/mvs"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import corpus_run  # noqa: E402
import private_paths  # noqa: E402
import qualify_runner  # noqa: E402

BREADTH_SCHEMA = "mvs-corpus-breadth/v1"
SCHEMA_PATH = ROOT / "corpus/schema/mvs-corpus-breadth-v1.schema.json"

# The fixed rung order is the denominator chain: each rung's eligible set is
# exactly the previous rung's observed titles.
RUNGS = ("media_admitted", "boots", "attract", "start_observed",
         "input_driven_playable")
STATES = ("observed", "not_observed", "unknown")
OBSERVED = "observed"
NOT_OBSERVED = "not_observed"
UNKNOWN = "unknown"

# The active-run qualifier reaches its scripted-start path only after the
# attract/start verdict, so these two statuses prove the handoff occurred.
POST_HANDOFF_RUN_STATUSES = frozenset({
    "active_frames_completed", "start_input_not_observed"})

# The frozen corpus plan is 600 active frames; a shorter completed run is not
# the input-driven playable claim.
MIN_PLAYABLE_ACTIVE_FRAMES = 600

HEX40_PATTERN = corpus_run.HEX40_PATTERN
HEX64_PATTERN = corpus_run.HEX64_PATTERN
TOKEN_PATTERN = qualify_runner.TOKEN_PATTERN
PUBLIC_SET_PATTERN = qualify_runner.PUBLIC_SET_PATTERN
REQUIREMENT_PATTERN = re.compile(r"^[A-Z][A-Z0-9]*-[A-Z][0-9]{2}$")
DIGEST_PATTERN = re.compile(r"[0-9a-f]{32,}")

MAX_TITLES = corpus_run.MAX_TITLES
MAX_EVIDENCE_BYTES = 240

# Explicit allow-lists mirrored by the schema; a projection bug or a hostile
# caller fails closed even if the schema is skipped.
BREADTH_KEYS = frozenset({
    "schema", "inventory_id", "source_revision", "core_sha256",
    "catalog_sha256", "plan_sha256", "run_id", "denominator", "covered",
    "missing", "rungs", "deferred_classes",
})
RUNG_KEYS = frozenset({
    "name", "denominator", "observed", "not_observed", "unknown",
    "public_titles", "anonymous_observed",
})
PUBLIC_ROW_KEYS = frozenset({"set_id", "state"})
DEFERRED_KEYS = frozenset({"class", "requirement", "outcome", "evidence"})
DEFERRED_OUTCOMES = frozenset({"unsupported", "unknown"})
BREADTH_DIGEST_KEYS = frozenset({
    "inventory_id", "core_sha256", "catalog_sha256", "plan_sha256", "run_id",
})

# Every deferred class named at milestone close, with its fail-closed or
# unmeasured basis. The outcome is ``unsupported`` or ``unknown``; no class is
# silently dropped or implied.
DEFERRED_CLASSES = (
    {
        "class": "kof98_transform",
        "requirement": "PROT-F01",
        "outcome": "unsupported",
        "evidence": "Phase 27 declared the KOF98 transform; import fails "
                    "closed with transform_unsupported.",
    },
    {
        "class": "sma_transform",
        "requirement": "PROT-F02",
        "outcome": "unsupported",
        "evidence": "Phase 27 declared the SMA transform; import fails "
                    "closed with transform_unsupported.",
    },
    {
        "class": "k2k2_transform",
        "requirement": "PROT-F03",
        "outcome": "unsupported",
        "evidence": "Phase 27 declared the K2K2 transform; import fails "
                    "closed with transform_unsupported.",
    },
    {
        "class": "sma_fixed_layer_512k",
        "requirement": "PROT-F04",
        "outcome": "unsupported",
        "evidence": "Phase 27 declared the SMA fixed-layer 512K transform; "
                    "import fails closed with transform_unsupported.",
    },
    {
        "class": "adpcm_b",
        "requirement": "DIFF-F01",
        "outcome": "unsupported",
        "evidence": "The optional ADPCM-B role exists but no sound path is "
                    "implemented.",
    },
    {
        "class": "raster_irq2",
        "requirement": "DIFF-F02",
        "outcome": "unknown",
        "evidence": "Raster IRQ2 frequency is not measured.",
    },
    {
        "class": "bios_variants",
        "requirement": "DIFF-F03",
        "outcome": "unknown",
        "evidence": "The Europe MVS 2 BIOS row is admitted; AES and Universe "
                    "BIOS observer evidence does not exist.",
    },
    {
        "class": "full_isa",
        "requirement": "LONG-F01",
        "outcome": "unknown",
        "evidence": "Full instruction-set frequency is not measured.",
    },
)


class BreadthError(corpus_run.CorpusError):
    """The breadth record is not a path-free, identity-bound ladder."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BreadthError(message)


def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_hex(value: Any, length: int) -> bool:
    pattern = HEX40_PATTERN if length == 40 else HEX64_PATTERN
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _has_nonzero_mask(frame_inputs: Any) -> bool:
    """True when the plan's input schedule carries at least one non-zero mask."""
    if not isinstance(frame_inputs, str) or not frame_inputs:
        return False
    for item in frame_inputs.split(","):
        _, _, mask = item.partition(":")
        try:
            value = int(mask, 16)
        except ValueError:
            return False
        if value != 0:
            return True
    return False


def evaluate_rungs(receipt: dict[str, Any],
                   plan: dict[str, Any]) -> dict[str, str]:
    """Return the three-valued state of every rung for one raw receipt tuple.

    Pure: it never mutates the receipt or the plan and never widens a rung.
    """
    states: dict[str, str] = {}
    import_ok = receipt["import"]["status"] == "ok"
    states["media_admitted"] = OBSERVED if import_ok else NOT_OBSERVED

    run = receipt["run"]
    run_status = run["status"]
    load_status = receipt["load"]["status"]
    if not import_ok or load_status != "ok":
        boots = NOT_OBSERVED
    elif run_status is None:
        boots = UNKNOWN
    elif run["guest_executed"] is True:
        boots = OBSERVED
    else:
        boots = UNKNOWN
    states["boots"] = boots

    if boots != OBSERVED:
        attract = NOT_OBSERVED
    elif run_status == "attract_start" or run_status in POST_HANDOFF_RUN_STATUSES:
        attract = OBSERVED
    else:
        attract = UNKNOWN
    states["attract"] = attract

    start = run["start_observed"]
    if attract == NOT_OBSERVED:
        start_state = NOT_OBSERVED
    elif start is True:
        start_state = OBSERVED
    elif start is False:
        start_state = NOT_OBSERVED
    elif plan["active_frames"] is None:
        start_state = NOT_OBSERVED
    else:
        start_state = UNKNOWN
    states["start_observed"] = start_state

    frames_requested = run["frames_requested"]
    frames_completed = run["frames_completed"]
    if start_state != OBSERVED:
        playable = NOT_OBSERVED
    elif run_status is None:
        playable = UNKNOWN
    elif (run_status == "active_frames_completed"
          and _is_int(frames_requested) and _is_int(frames_completed)
          and frames_completed == frames_requested
          and frames_requested >= MIN_PLAYABLE_ACTIVE_FRAMES
          and _has_nonzero_mask(plan["frame_inputs"])
          and receipt["classification"] == "pass"):
        playable = OBSERVED
    else:
        playable = NOT_OBSERVED
    states["input_driven_playable"] = playable
    return states


def build_breadth(inventory: dict[str, Any],
                  records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Project validated receipts into the path-free breadth record.

    ``records`` maps opaque ids to the orchestrator record shape
    (``opaque_id``, ``public_set_id``, ``plan``, ``plan_sha256``, ``receipt``).
    A partial run, a receipt that disagrees with its plan, a divergent identity
    or an out-of-order projection fails closed.
    """
    corpus_run.validate_inventory(inventory)
    _require(isinstance(records, dict) and bool(records),
             "a breadth record needs at least one receipt")
    _require(len(records) == inventory["denominator"],
             "a breadth record requires a full run")
    _require(set(records) == {title["opaque_id"] for title in inventory["titles"]},
             "a breadth record requires every indexed title")
    titles_by_opaque = {title["opaque_id"]: title
                        for title in inventory["titles"]}

    ordered: list[tuple[str, dict[str, Any]]] = []
    identities: dict[str, Any] | None = None
    for opaque in sorted(records):
        record = records[opaque]
        _require(record["opaque_id"] == opaque,
                 f"the record key {opaque!r} disagrees with its opaque_id")
        plan = record["plan"]
        receipt = record["receipt"]
        try:
            qualify_runner.validate_receipt(receipt, plan)
        except qualify_runner.ReceiptError as error:
            raise BreadthError(
                f"the receipt for {opaque!r} is invalid") from error
        _require(record["plan_sha256"] == qualify_runner.plan_sha256(plan),
                 "a record plan_sha256 does not bind its plan")
        if identities is None:
            identities = receipt["identities"]
        elif receipt["identities"] != identities:
            raise BreadthError(
                "every title must share one source/core/catalog identity")
        ordered.append((opaque, record))
    assert identities is not None

    rungs: list[dict[str, Any]] = []
    eligible = ordered
    denominator = inventory["denominator"]
    for name in RUNGS:
        states = [(opaque, record,
                   evaluate_rungs(record["receipt"], record["plan"])[name])
                  for opaque, record in eligible]
        observed = sum(1 for _, _, state in states if state == OBSERVED)
        not_observed = sum(1 for _, _, state in states if state == NOT_OBSERVED)
        unknown = sum(1 for _, _, state in states if state == UNKNOWN)
        public_titles = []
        for opaque, record, state in states:
            public = titles_by_opaque[opaque]["public_set_id"]
            _require(record["public_set_id"] == public,
                     f"the record for {opaque!r} disagrees "
                     "with the frozen inventory")
            if public is not None:
                public_titles.append({"set_id": public, "state": state})
        public_titles.sort(key=lambda row: row["set_id"])
        public_observed = sum(1 for row in public_titles
                              if row["state"] == OBSERVED)
        rungs.append({
            "name": name,
            "denominator": denominator,
            "observed": observed,
            "not_observed": not_observed,
            "unknown": unknown,
            "public_titles": public_titles,
            "anonymous_observed": observed - public_observed,
        })
        eligible = [(opaque, record) for opaque, record, state in states
                    if state == OBSERVED]
        denominator = observed

    artifact = {
        "schema": BREADTH_SCHEMA,
        "inventory_id": inventory["inventory_id"],
        "source_revision": identities["source_revision"],
        "core_sha256": identities["core_sha256"],
        "catalog_sha256": identities["catalog_sha256"],
        "plan_sha256": corpus_run.plan_identity(
            [record["plan_sha256"] for _, record in ordered]),
        "run_id": corpus_run.run_identity(inventory["inventory_id"],
                                          identities["catalog_sha256"]),
        "denominator": inventory["denominator"],
        "covered": len(ordered),
        "missing": 0,
        "rungs": rungs,
        "deferred_classes": [dict(entry) for entry in DEFERRED_CLASSES],
    }
    validate_breadth(artifact, inventory)
    return artifact


def _walk_forbidden(value: Any, location: str = "breadth") -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if isinstance(key, str) and key in corpus_run.FORBIDDEN_FIELDS:
                raise BreadthError(f"forbidden breadth field at {location}")
            _walk_forbidden(item, f"{location}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _walk_forbidden(item, f"{location}[{index}]")


def _walk_digests(value: Any, location: str = "breadth", *,
                  top_key: str | None = None) -> None:
    if isinstance(value, str):
        if top_key == "source_revision" and HEX40_PATTERN.fullmatch(value):
            return
        if top_key in BREADTH_DIGEST_KEYS and HEX64_PATTERN.fullmatch(value):
            return
        if DIGEST_PATTERN.fullmatch(value):
            raise BreadthError(f"bare digest at {location}")
        return
    if isinstance(value, list):
        for index, item in enumerate(value):
            _walk_digests(item, f"{location}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _walk_digests(item, f"{location}.{key}", top_key=key)


def validate_breadth(artifact: dict[str, Any],
                     inventory: dict[str, Any] | None = None) -> None:
    """Strictly validate the path-free, identity-bound breadth record.

    ``run_id`` is re-derived from the inventory and catalog identities. The
    ``plan_sha256`` cannot be re-derived here because the per-title plan
    digests are not projected into the record; it is bound only by the
    builder that computes it from the validated plans.

    When ``inventory`` is supplied it must bind the record's ``inventory_id``,
    and the first rung's public rows must equal exactly the inventory's
    declared public set. Later rungs are already bound to the previous rung's
    observed set; this closes the first rung, which otherwise accepts any
    allow-listed id.
    """
    _require(isinstance(artifact, dict), "breadth must be an object")
    _require(set(artifact) == BREADTH_KEYS, "breadth fields differ")
    _require(artifact["schema"] == BREADTH_SCHEMA, "breadth schema differs")
    _require(_is_hex(artifact["inventory_id"], 64),
             "inventory_id must be 64 lowercase hex")
    _require(_is_hex(artifact["source_revision"], 40),
             "source_revision must be 40 lowercase hex")
    for key in ("core_sha256", "catalog_sha256", "plan_sha256", "run_id"):
        _require(_is_hex(artifact[key], 64),
                 f"{key} must be 64 lowercase hex")
    _require(artifact["run_id"] == corpus_run.run_identity(
                 artifact["inventory_id"], artifact["catalog_sha256"]),
             "run_id does not bind the inventory and catalog identities")
    denominator = artifact["denominator"]
    covered = artifact["covered"]
    missing = artifact["missing"]
    _require(_is_int(denominator) and 1 <= denominator <= MAX_TITLES,
             "denominator is out of bounds")
    _require(_is_int(covered) and 0 <= covered <= denominator,
             "covered is out of bounds")
    _require(_is_int(missing) and missing == 0,
             "a breadth record requires a full run")
    _require(covered == denominator,
             "a breadth record requires a full run")

    expected_public: list[str] | None = None
    if inventory is not None:
        corpus_run.validate_inventory(inventory)
        _require(inventory["inventory_id"] == artifact["inventory_id"],
                 "the supplied inventory does not bind the breadth record")
        expected_public = sorted({title["public_set_id"]
                                  for title in inventory["titles"]
                                  if title["public_set_id"] is not None})

    rungs = artifact["rungs"]
    _require(isinstance(rungs, list) and len(rungs) == len(RUNGS),
             "rungs must be the five fixed rungs")
    previous_observed: int | None = None
    previous_public_observed: list[str] = []
    for index, name in enumerate(RUNGS):
        rung = rungs[index]
        _require(isinstance(rung, dict) and set(rung) == RUNG_KEYS,
                 f"rung {index} fields differ")
        _require(rung["name"] == name, "rung order differs")
        expected = artifact["denominator"] if index == 0 else previous_observed
        _require(_is_int(rung["denominator"]) and rung["denominator"] == expected,
                 f"rung {name} denominator breaks the observed chain")
        for key in ("observed", "not_observed", "unknown", "anonymous_observed"):
            _require(_is_int(rung[key]) and rung[key] >= 0,
                     f"rung {name} {key} is out of bounds")
        _require(rung["observed"] + rung["not_observed"] + rung["unknown"] ==
                 rung["denominator"],
                 f"rung {name} states must sum to its denominator")
        rows = rung["public_titles"]
        _require(isinstance(rows, list), f"rung {name} public_titles is not a list")
        set_ids: list[str] = []
        for row in rows:
            _require(isinstance(row, dict) and set(row) == PUBLIC_ROW_KEYS,
                     f"rung {name} public row fields differ")
            _require(isinstance(row["set_id"], str) and
                     row["set_id"] in corpus_run.PUBLIC_SET_IDS,
                     f"rung {name} public row is not a public set id")
            _require(row["state"] in STATES,
                     f"rung {name} public row state is unknown")
            set_ids.append(row["set_id"])
        _require(set_ids == sorted(set(set_ids)),
                 f"rung {name} public rows must be sorted and unique")
        _require(len(rows) <= rung["denominator"],
                 f"rung {name} has more public rows than titles")
        public_observed = sum(1 for row in rows if row["state"] == OBSERVED)
        public_not_observed = sum(1 for row in rows
                                  if row["state"] == NOT_OBSERVED)
        public_unknown = sum(1 for row in rows if row["state"] == UNKNOWN)
        _require(public_not_observed <= rung["not_observed"],
                 f"rung {name} public not_observed rows contradict its counts")
        _require(public_unknown <= rung["unknown"],
                 f"rung {name} public unknown rows contradict its counts")
        if index == 0:
            if expected_public is not None:
                _require(set_ids == expected_public,
                         f"rung {name} public rows escape the declared inventory")
        else:
            _require(set_ids == previous_public_observed,
                     f"rung {name} public rows escape the observed chain")
        _require(rung["anonymous_observed"] == rung["observed"] - public_observed,
                 f"rung {name} anonymous_observed does not reconcile")
        previous_observed = rung["observed"]
        previous_public_observed = [row["set_id"] for row in rows
                                    if row["state"] == OBSERVED]

    deferred = artifact["deferred_classes"]
    _require(isinstance(deferred, list) and len(deferred) == len(DEFERRED_CLASSES),
             "deferred_classes must be the eight fixed classes")
    for index, expected_entry in enumerate(DEFERRED_CLASSES):
        entry = deferred[index]
        _require(isinstance(entry, dict) and set(entry) == DEFERRED_KEYS,
                 f"deferred_classes[{index}] fields differ")
        _require(entry["class"] == expected_entry["class"],
                 "a deferred class is missing or out of order")
        _require(entry["requirement"] == expected_entry["requirement"],
                 "a deferred requirement is missing or out of order")
        _require(entry["outcome"] in DEFERRED_OUTCOMES,
                 "a deferred outcome is neither unsupported nor unknown")
        _require(entry["outcome"] == expected_entry["outcome"],
                 "a deferred outcome differs from the declared class")
        _require(entry["evidence"] == expected_entry["evidence"],
                 "deferred evidence differs from the declared class")
        _require(isinstance(entry["evidence"], str) and
                 0 < len(entry["evidence"].encode("utf-8")) <= MAX_EVIDENCE_BYTES,
                 f"deferred_classes[{index}] evidence is empty or too long")

    _walk_forbidden(artifact)
    _walk_digests(artifact)
    try:
        private_paths.scan_public_value(artifact)
    except private_paths.PrivatePathError as error:
        raise BreadthError(
            "a private value survived the breadth scan") from error


def write_breadth(artifact: dict[str, Any], path: Path) -> None:
    """Validate, then write canonical sorted-key JSON with a trailing newline."""
    validate_breadth(artifact)
    data = qualify_runner.canonical_json_bytes(artifact)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    temporary.write_bytes(data)
    os.replace(temporary, path)
