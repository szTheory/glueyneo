#!/usr/bin/env python3
"""Contract and end-to-end checks for the tracked 3-way corpus baseline.

The baseline is a point-in-time, identity-bound measurement: every frozen
title is ``media_rejected``, ``load_rejected`` or a ``run_outcome`` against an
inventory id and denominator. It is never a pass/fail gate, and a media
rejection is explicitly not counted as an emulation failure.

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _path in (ROOT, ROOT / "tools", ROOT / "tools/mvs"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import corpus_run as corpus  # noqa: E402
import private_paths  # noqa: E402
import public_content  # noqa: E402
import qualify_runner as runner  # noqa: E402
from tests.mvs.test_corpus_receipt import (  # noqa: E402
    _discover_build, _plan, _receipt,
)
from tests.mvs.test_mvs_qualification import (  # noqa: E402
    make_split_archives, test_identity_importer,
)

EXPLICIT = {"importer": None, "qualifier": None, "core": None}


def _one_title_inventory(public_set_id: str = "mslugx") -> dict:
    titles = [{"opaque_id": "t-0001", "public_set_id": public_set_id}]
    return {
        "schema": corpus.INVENTORY_SCHEMA,
        "inventory_id": corpus.inventory_digest(titles),
        "frozen_at": "2026-12-20",
        "denominator": len(titles),
        "titles": titles,
    }


def _overlay(inventory: dict) -> dict:
    return {
        "schema": corpus.OVERLAY_SCHEMA,
        "inventory_id": inventory["inventory_id"],
        "titles": {"t-0001": {"game": "game.zip", "bios": "bios.zip",
                              "plan": "plan.json"}},
    }


def _valid_baseline(*, denominator: int = 2, covered: int = 2,
                    missing_reason: str | None = None) -> dict:
    counts = {"load_rejected": 0, "media_rejected": 0, "run_outcome": covered}
    return {
        "schema": corpus.BASELINE_SCHEMA,
        "inventory_id": "1" * 64,
        "source_revision": "2" * 40,
        "catalog_sha256": "3" * 64,
        "plan_sha256": "4" * 64,
        "media_caps": corpus.current_media_caps(),
        "denominator": denominator,
        "covered": covered,
        "missing": {"count": denominator - covered, "reason": missing_reason},
        "partial": denominator > covered,
        "counts": counts,
        "by_classification": {"pass": covered} if covered else {},
        "public_titles": ([{"set_id": "mslugx", "classification": "pass",
                            "frames_completed": 2}][:covered]),
        "anonymous_count": max(covered - 1, 0),
        "media_rejection_semantics": corpus.BASELINE_MEDIA_SEMANTICS,
        "measurement": {"run_id": "5" * 64, "command": corpus.BASELINE_COMMAND},
    }


class ContractTests(unittest.TestCase):
    """The baseline schema is an explicit allow-list and derives the caps."""

    def test_schema_is_an_explicit_allow_list(self) -> None:
        schema = json.loads(
            corpus.BASELINE_SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(schema["required"]), set(schema["properties"]))
        self.assertEqual(schema["properties"]["schema"]["const"],
                         corpus.BASELINE_SCHEMA)
        self.assertEqual(
            set(schema["$defs"]["media_caps"]["required"]),
            set(corpus.MEDIA_CAP_CONSTANTS))
        self.assertEqual(set(schema["$defs"]["missing"]["required"]),
                         {"count", "reason"})
        self.assertEqual(set(schema["$defs"]["measurement"]["required"]),
                         {"run_id", "command"})
        self.assertEqual(
            schema["properties"]["media_rejection_semantics"]["const"],
            corpus.BASELINE_MEDIA_SEMANTICS)

    def test_media_caps_are_derived_from_the_c_header(self) -> None:
        caps = corpus.current_media_caps()
        self.assertEqual(caps["max_media_bytes"], 64 * 1024 * 1024)
        self.assertEqual(caps["max_region_bytes"], 48 * 1024 * 1024)
        self.assertEqual(caps["program_bytes"], 0x500000)
        self.assertEqual(caps["fixed_bytes"], 0x20000)
        self.assertEqual(caps["sprites_bytes"], 0x3000000)
        self.assertEqual(caps["lb2_max_media_bytes"], 70 * 1024 * 1024)

    def test_media_caps_follow_a_changed_header(self) -> None:
        header = corpus.MEDIA_CAPS_HEADER.read_text(encoding="utf-8")
        changed = header.replace(
            "#define GN_MVS_MAX_MEDIA_BYTES ((size_t)64u * 1024u * 1024u)",
            "#define GN_MVS_MAX_MEDIA_BYTES ((size_t)96u * 1024u * 1024u)")
        self.assertNotEqual(header, changed)
        with tempfile.TemporaryDirectory(prefix="baseline-caps-") as temp:
            path = Path(temp) / "glueyneo.h"
            path.write_text(changed, encoding="utf-8")
            caps = corpus.current_media_caps(path)
        self.assertEqual(caps["max_media_bytes"], 96 * 1024 * 1024)

    def test_a_missing_cap_macro_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory(prefix="baseline-caps-") as temp:
            path = Path(temp) / "glueyneo.h"
            path.write_text("#define GN_MVS_MAX_MEDIA_BYTES (1)\n",
                            encoding="utf-8")
            with self.assertRaises(corpus.CorpusError):
                corpus.current_media_caps(path)


class EndToEndBaselineTests(unittest.TestCase):
    """One synthetic frozen title produces a valid 3-way baseline."""

    importer = None
    qualifier = None
    core = None

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        importer, qualifier, core = (EXPLICIT["importer"], EXPLICIT["qualifier"],
                                     EXPLICIT["core"])
        if importer is None or qualifier is None or core is None:
            discovered = _discover_build()
            if discovered is None:
                raise unittest.SkipTest("no owned build with mvs_importer, "
                                        "mvs_qualify and the core library")
            importer, qualifier, core = discovered
        synthetic, owner = test_identity_importer(str(importer))
        cls.addClassCleanup(owner.cleanup)
        cls.importer = Path(synthetic)
        cls.qualifier = Path(qualifier)
        cls.core = Path(core)

    def _run(self, directory: Path, *, qualify=None,
             public_set_id: str = "mslugx"):
        game, bios = make_split_archives(
            attract_guest=True, attract_loop=True, active_input_guest=True)
        (directory / "game.zip").write_bytes(game)
        (directory / "bios.zip").write_bytes(bios)
        (directory / "plan.json").write_bytes(
            runner.canonical_json_bytes(_plan()))
        inventory = _one_title_inventory(public_set_id)
        overlay = _overlay(inventory)
        scratch = directory / "scratch"
        scratch.mkdir()
        result = corpus.run_corpus(
            inventory, overlay, directory, importer=self.importer,
            qualifier=self.qualifier, core=self.core, catalog=None,
            repo_root=ROOT, workers=1, scratch_parent=scratch,
            matrix_dir=directory / "matrix",
            aggregate_path=directory / "aggregate.json", qualify=qualify)
        return inventory, result

    def test_one_frozen_title_produces_a_valid_baseline(self) -> None:
        with tempfile.TemporaryDirectory(prefix="baseline-e2e-") as temp:
            directory = Path(temp)
            inventory, result = self._run(directory)
            baseline = corpus.build_baseline(inventory, result.aggregate)
            written = directory / "baseline.json"
            corpus.write_baseline(baseline, written)
            self.assertEqual(written.read_bytes(),
                             corpus.canonical_json_bytes(baseline))
        self.assertEqual(baseline["schema"], corpus.BASELINE_SCHEMA)
        self.assertEqual(baseline["denominator"], 1)
        self.assertEqual(baseline["covered"], 1)
        self.assertEqual(baseline["missing"], {"count": 0, "reason": None})
        self.assertFalse(baseline["partial"])
        self.assertEqual(sum(baseline["counts"].values()), baseline["covered"])
        self.assertEqual(baseline["covered"] + baseline["missing"]["count"],
                         baseline["denominator"])
        self.assertEqual(baseline["counts"]["run_outcome"], 1)
        self.assertEqual(baseline["by_classification"], {"pass": 1})
        self.assertEqual([row["set_id"] for row in baseline["public_titles"]],
                         ["mslugx"])
        self.assertEqual(baseline["anonymous_count"], 0)
        self.assertEqual(baseline["inventory_id"], inventory["inventory_id"])
        self.assertEqual(baseline["media_caps"], corpus.current_media_caps())
        self.assertEqual(baseline["measurement"]["command"],
                         corpus.BASELINE_COMMAND)
        self.assertEqual(baseline["measurement"]["run_id"],
                         result.aggregate["run_id"])
        data = corpus.canonical_json_bytes(baseline)
        self.assertNotIn(b"local/", data)
        self.assertNotIn(b"/" + b"Users/", data)
        self.assertNotIn(b"t-0001", data)
        self.assertEqual(public_content.scan_bytes(
            data, "corpus/baseline/synthetic.json")["findings"], [])
        private_paths.scan_public_value(baseline)

    def test_media_rejected_is_not_an_emulation_failure(self) -> None:
        def qualify(plan, *, plan_digest, game, bios, set_ref):
            receipt = _receipt(
                plan, import_status="unsupported_set", exit_code=9,
                load_status=None, run_status=None, frames_completed=None,
                guest_executed=None, start_observed=None, video_frames=0,
                video_nonzero=None)
            receipt["set_ref"] = set_ref
            receipt["classification"] = runner.classify(receipt, plan)
            return receipt

        with tempfile.TemporaryDirectory(prefix="baseline-media-") as temp:
            inventory, result = self._run(Path(temp), qualify=qualify)
            baseline = corpus.build_baseline(inventory, result.aggregate)
        self.assertEqual(baseline["counts"]["media_rejected"], 1)
        self.assertEqual(baseline["counts"]["load_rejected"], 0)
        self.assertEqual(baseline["counts"]["run_outcome"], 0)
        self.assertEqual(baseline["by_classification"],
                         {"media_set_mismatch": 1})
        self.assertIn("not an emulation failure",
                      baseline["media_rejection_semantics"])
        self.assertEqual(sum(baseline["counts"].values()), baseline["covered"])

    def test_a_load_rejection_is_a_distinct_class(self) -> None:
        def qualify(plan, *, plan_digest, game, bios, set_ref):
            receipt = _receipt(
                plan, import_status="ok", exit_code=0,
                load_status="normalized_bundle_malformed", run_status=None,
                frames_completed=None, guest_executed=None, start_observed=None,
                video_frames=0, video_nonzero=None)
            receipt["set_ref"] = set_ref
            receipt["classification"] = runner.classify(receipt, plan)
            return receipt

        with tempfile.TemporaryDirectory(prefix="baseline-load-") as temp:
            inventory, result = self._run(Path(temp), qualify=qualify)
            baseline = corpus.build_baseline(inventory, result.aggregate)
        self.assertEqual(baseline["counts"]["load_rejected"], 1)
        self.assertEqual(baseline["counts"]["media_rejected"], 0)
        self.assertEqual(baseline["by_classification"], {"load_rejected": 1})


class PartialBaselineTests(unittest.TestCase):
    """A partial run is recorded as partial and never as the full baseline."""

    def test_a_partial_fixture_validates(self) -> None:
        baseline = _valid_baseline(denominator=2, covered=1,
                                   missing_reason="one title was unavailable")
        corpus.validate_baseline(baseline)
        self.assertTrue(baseline["partial"])
        self.assertEqual(baseline["missing"]["count"], 1)
        self.assertEqual(baseline["covered"] + baseline["missing"]["count"],
                         baseline["denominator"])
        self.assertEqual(sum(baseline["counts"].values()), baseline["covered"])

    def test_a_partial_run_needs_a_reason(self) -> None:
        baseline = _valid_baseline(denominator=2, covered=1)
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline(baseline)
        baseline = _valid_baseline(denominator=2, covered=1, missing_reason="")
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline(baseline)

    def test_a_partial_reason_must_be_path_free(self) -> None:
        baseline = _valid_baseline(
            denominator=2, covered=1,
            missing_reason="local" + "/private/game.zip")
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline(baseline)

    def test_a_full_run_must_not_carry_a_reason(self) -> None:
        baseline = _valid_baseline(denominator=2, covered=2,
                                   missing_reason="unexpected")
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline(baseline)

    def test_partial_flag_must_match_the_missing_count(self) -> None:
        baseline = _valid_baseline(denominator=2, covered=1,
                                   missing_reason="one title was unavailable")
        baseline["partial"] = False
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline(baseline)

    def test_missing_count_must_match_the_denominator(self) -> None:
        baseline = _valid_baseline(denominator=2, covered=1,
                                   missing_reason="one title was unavailable")
        baseline["missing"]["count"] = 0
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline(baseline)

    def test_counts_must_sum_to_covered(self) -> None:
        baseline = _valid_baseline(denominator=2, covered=1,
                                   missing_reason="one title was unavailable")
        baseline["counts"]["run_outcome"] = 2
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline(baseline)

    def test_build_baseline_requires_a_reason_for_a_partial_run(self) -> None:
        inventory = _one_title_inventory()
        inventory["denominator"] = 2
        inventory["titles"].append({"opaque_id": "t-0002",
                                    "public_set_id": None})
        inventory["inventory_id"] = corpus.inventory_digest(inventory["titles"])
        aggregate = _aggregate_for(inventory, covered=1)
        with self.assertRaises(corpus.BaselineError):
            corpus.build_baseline(inventory, aggregate)
        baseline = corpus.build_baseline(
            inventory, aggregate, missing_reason="one title was unavailable")
        self.assertTrue(baseline["partial"])
        self.assertEqual(baseline["missing"]["count"], 1)


def _aggregate_for(inventory: dict, *, covered: int) -> dict:
    """A valid synthetic aggregate bound to ``inventory``."""
    aggregate = {
        "schema": corpus.AGGREGATE_SCHEMA,
        "inventory_id": inventory["inventory_id"],
        "source_revision": "2" * 40,
        "catalog_sha256": "3" * 64,
        "plan_sha256": "4" * 64,
        "run_id": "5" * 64,
        "denominator": inventory["denominator"],
        "covered": covered,
        "missing": inventory["denominator"] - covered,
        "counts": {"load_rejected": 0, "media_rejected": 0,
                   "run_outcome": covered},
        "by_classification": {"pass": covered} if covered else {},
        "decode_cells": [],
        "public_titles": ([{"set_id": "mslugx", "classification": "pass",
                            "frames_completed": 2}][:covered]),
        "anonymous_count": max(covered - 1, 0),
    }
    corpus.validate_aggregate(aggregate)
    return aggregate


class PartialRunTests(unittest.TestCase):
    """A real orchestrator partial run records the missing count and reason."""

    importer = None
    qualifier = None
    core = None

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        importer, qualifier, core = (EXPLICIT["importer"], EXPLICIT["qualifier"],
                                     EXPLICIT["core"])
        if importer is None or qualifier is None or core is None:
            discovered = _discover_build()
            if discovered is None:
                raise unittest.SkipTest("no owned build with mvs_importer, "
                                        "mvs_qualify and the core library")
            importer, qualifier, core = discovered
        synthetic, owner = test_identity_importer(str(importer))
        cls.addClassCleanup(owner.cleanup)
        cls.importer = Path(synthetic)
        cls.qualifier = Path(qualifier)
        cls.core = Path(core)

    def test_a_missing_title_is_recorded_as_partial(self) -> None:
        game, bios = make_split_archives(
            attract_guest=True, attract_loop=True, active_input_guest=True)
        with tempfile.TemporaryDirectory(prefix="baseline-partial-") as temp:
            directory = Path(temp)
            (directory / "game.zip").write_bytes(game)
            (directory / "bios.zip").write_bytes(bios)
            (directory / "plan.json").write_bytes(
                runner.canonical_json_bytes(_plan()))
            titles = [{"opaque_id": "t-0001", "public_set_id": "mslugx"},
                      {"opaque_id": "t-0002", "public_set_id": None}]
            inventory = {
                "schema": corpus.INVENTORY_SCHEMA,
                "inventory_id": corpus.inventory_digest(titles),
                "frozen_at": "2026-12-20",
                "denominator": len(titles),
                "titles": titles,
            }
            overlay = {
                "schema": corpus.OVERLAY_SCHEMA,
                "inventory_id": inventory["inventory_id"],
                "titles": {
                    "t-0001": {"game": "game.zip", "bios": "bios.zip",
                               "plan": "plan.json"},
                    "t-0002": {"game": "missing.zip", "bios": "bios.zip",
                               "plan": "plan.json"},
                },
            }
            scratch = directory / "scratch"
            scratch.mkdir()
            result = corpus.run_corpus(
                inventory, overlay, directory, importer=self.importer,
                qualifier=self.qualifier, core=self.core, catalog=None,
                repo_root=ROOT, workers=1, scratch_parent=scratch,
                matrix_dir=directory / "matrix",
                aggregate_path=directory / "aggregate.json",
                allow_partial=True)
            baseline = corpus.build_baseline(
                inventory, result.aggregate,
                missing_reason="one title archive was unavailable")
            self.assertEqual(list(scratch.iterdir()), [])
        self.assertEqual(result.aggregate["covered"], 1)
        self.assertEqual(result.aggregate["missing"], 1)
        self.assertEqual(len(result.matrix["errors"]), 1)
        self.assertEqual(result.matrix["errors"][0]["opaque_id"], "t-0002")
        self.assertTrue(baseline["partial"])
        self.assertEqual(baseline["missing"],
                         {"count": 1,
                          "reason": "one title archive was unavailable"})
        self.assertEqual(baseline["covered"], 1)
        self.assertEqual(baseline["denominator"], 2)
        self.assertEqual(sum(baseline["counts"].values()), baseline["covered"])


class TrackedBaselineTests(unittest.TestCase):
    """The tracked index, aggregate and baseline are frozen and path-free."""

    INVENTORY = ROOT / "corpus/inventory/corpus-v1.json"
    AGGREGATE = ROOT / "corpus/coverage/corpus-v1-aggregate.json"
    BASELINE = ROOT / "corpus/baseline/corpus-v1.json"

    def setUp(self) -> None:
        self.inventory = corpus.load_inventory(self.INVENTORY)
        self.aggregate = json.loads(self.AGGREGATE.read_text(encoding="utf-8"))
        self.baseline = json.loads(self.BASELINE.read_text(encoding="utf-8"))
        corpus.validate_aggregate(self.aggregate)
        corpus.validate_baseline(self.baseline)

    def test_the_tracked_identity_is_frozen(self) -> None:
        self.assertEqual(self.inventory["denominator"], 19)
        self.assertEqual(len(self.inventory["titles"]), 19)
        self.assertEqual(self.inventory["inventory_id"],
                         corpus.inventory_digest(self.inventory["titles"]))
        public = {title["public_set_id"] for title in self.inventory["titles"]
                  if title["public_set_id"] is not None}
        self.assertEqual(public,
                         {"lastblad", "lresort", "mslugx", "neobombe"})
        self.assertNotIn("lastbld2", public)

    def test_the_baseline_binds_the_tracked_identities(self) -> None:
        self.assertEqual(self.baseline["inventory_id"],
                         self.inventory["inventory_id"])
        self.assertEqual(self.baseline["denominator"],
                         self.inventory["denominator"])
        self.assertEqual(self.baseline["source_revision"],
                         self.aggregate["source_revision"])
        self.assertEqual(self.baseline["catalog_sha256"],
                         self.aggregate["catalog_sha256"])
        self.assertEqual(self.baseline["plan_sha256"],
                         self.aggregate["plan_sha256"])
        self.assertEqual(self.baseline["measurement"]["run_id"],
                         self.aggregate["run_id"])
        self.assertEqual(self.baseline["media_caps"],
                         corpus.current_media_caps())

    def test_the_three_way_counts_are_complete(self) -> None:
        self.assertEqual(sum(self.baseline["counts"].values()),
                         self.baseline["covered"])
        self.assertEqual(self.baseline["covered"] +
                         self.baseline["missing"]["count"],
                         self.baseline["denominator"])
        self.assertFalse(self.baseline["partial"])
        self.assertEqual(self.baseline["covered"],
                         self.baseline["denominator"])
        self.assertEqual(self.baseline["missing"]["count"], 0)

    def test_the_tracked_documents_are_path_free(self) -> None:
        for path, value in ((self.INVENTORY, self.inventory),
                            (self.AGGREGATE, self.aggregate),
                            (self.BASELINE, self.baseline)):
            with self.subTest(path=path.name):
                data = path.read_bytes()
                self.assertNotIn(b"local/", data)
                self.assertNotIn(b".zip", data)
                self.assertNotIn(b"/" + b"Users/", data)
                if path != self.INVENTORY:
                    self.assertNotIn(b"t-0001", data)
                self.assertEqual(public_content.scan_bytes(
                    data, path.as_posix())["findings"], [])
                private_paths.scan_public_value(value)


class IdentityBindingTests(unittest.TestCase):
    """The baseline binds the exact inventory, catalog, plan and source."""

    def test_a_membership_change_creates_a_new_inventory_id(self) -> None:
        first = _one_title_inventory()
        second = _one_title_inventory()
        second["titles"].append({"opaque_id": "t-0002",
                                 "public_set_id": None})
        second["denominator"] = len(second["titles"])
        second["inventory_id"] = corpus.inventory_digest(second["titles"])
        self.assertNotEqual(first["inventory_id"], second["inventory_id"])

    def test_a_mismatched_inventory_is_rejected(self) -> None:
        inventory = _one_title_inventory()
        aggregate = _aggregate_for(inventory, covered=1)
        other = _one_title_inventory()
        other["titles"].append({"opaque_id": "t-0002", "public_set_id": None})
        other["denominator"] = 2
        other["inventory_id"] = corpus.inventory_digest(other["titles"])
        with self.assertRaises(corpus.BaselineError):
            corpus.build_baseline(other, aggregate)

    def test_the_baseline_binds_every_identity(self) -> None:
        inventory = _one_title_inventory()
        aggregate = _aggregate_for(inventory, covered=1)
        baseline = corpus.build_baseline(inventory, aggregate)
        self.assertEqual(baseline["inventory_id"], inventory["inventory_id"])
        self.assertEqual(baseline["source_revision"],
                         aggregate["source_revision"])
        self.assertEqual(baseline["catalog_sha256"],
                         aggregate["catalog_sha256"])
        self.assertEqual(baseline["plan_sha256"], aggregate["plan_sha256"])
        self.assertEqual(baseline["denominator"], inventory["denominator"])


def _valid_baseline_v2(*, denominator: int = 2, covered: int = 2,
                       missing_reason: str | None = None) -> dict:
    baseline = _valid_baseline(denominator=denominator, covered=covered,
                               missing_reason=missing_reason)
    baseline["schema"] = corpus.BASELINE_V2_SCHEMA
    baseline["generic_media_caps"] = corpus.current_generic_media_caps()
    baseline["measurement"]["command"] = corpus.BASELINE_V2_COMMAND
    return baseline


class V2ContractTests(unittest.TestCase):
    """The v2 baseline carries both cap objects and the full class enum."""

    def test_v2_schema_is_an_explicit_allow_list(self) -> None:
        schema = json.loads(
            corpus.BASELINE_V2_SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(schema["required"]), set(schema["properties"]))
        self.assertEqual(schema["properties"]["schema"]["const"],
                         corpus.BASELINE_V2_SCHEMA)
        self.assertEqual(
            set(schema["$defs"]["media_caps"]["required"]),
            set(corpus.MEDIA_CAP_CONSTANTS))
        self.assertEqual(
            set(schema["$defs"]["generic_media_caps"]["required"]),
            set(corpus.GENERIC_MEDIA_CAP_CONSTANTS))
        self.assertEqual(
            schema["$defs"]["measurement"]["properties"]["command"]["const"],
            corpus.BASELINE_V2_COMMAND)
        self.assertEqual(
            set(schema["properties"]["by_classification"]["propertyNames"]["enum"]),
            set(runner.CLASSES))
        self.assertEqual(
            set(schema["$defs"]["public_title"]["properties"]["classification"]["enum"]),
            set(runner.CLASSES))

    def test_generic_media_caps_are_derived_from_the_c_header(self) -> None:
        caps = corpus.current_generic_media_caps()
        self.assertEqual(caps["generic_max_media_bytes"], 96 * 1024 * 1024)
        self.assertEqual(caps["generic_max_region_bytes"], 64 * 1024 * 1024)
        self.assertEqual(caps["generic_program_bytes"], 9 * 1024 * 1024)
        self.assertEqual(caps["generic_fixed_bytes"], 512 * 1024)
        self.assertEqual(caps["generic_audio_program_bytes"], 512 * 1024)
        self.assertEqual(caps["generic_sprites_bytes"], 64 * 1024 * 1024)

    def test_v2_and_v1_validators_are_distinct(self) -> None:
        v2 = _valid_baseline_v2()
        corpus.validate_baseline_v2(v2)
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline(v2)
        v1 = _valid_baseline()
        corpus.validate_baseline(v1)
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline_v2(v1)
        frozen = json.loads(
            (ROOT / "corpus/baseline/corpus-v1.json").read_text(encoding="utf-8"))
        corpus.validate_baseline(frozen)
        with self.assertRaises(corpus.BaselineError):
            corpus.validate_baseline_v2(frozen)

    def test_v2_accepts_every_classifier_class(self) -> None:
        baseline = _valid_baseline_v2(denominator=2, covered=2)
        baseline["counts"] = {"load_rejected": 0, "media_rejected": 0,
                              "run_outcome": 2}
        baseline["by_classification"] = {"transform_unsupported": 1,
                                         "unsupported_cpu_encoding": 1}
        corpus.validate_baseline_v2(baseline)

    def test_v2_negative_controls_reject_private_values(self) -> None:
        path = "local" + "/private/game.zip"
        partial = _valid_baseline_v2(denominator=2, covered=1,
                                     missing_reason="one title was unavailable")
        cases = (
            ("path", lambda value: value["missing"].__setitem__("reason", path)),
            ("bare digest", lambda value: value["missing"].__setitem__(
                "reason", "a" * 64)),
            ("anonymous row", lambda value: value["public_titles"].append(
                {"set_id": "t-0002", "classification": "pass",
                 "frames_completed": 2})),
            ("free-form field", lambda value: value.__setitem__("note", "x")),
        )
        for label, mutate in cases:
            with self.subTest(label=label):
                value = json.loads(json.dumps(partial))
                mutate(value)
                with self.assertRaises(corpus.BaselineError):
                    corpus.validate_baseline_v2(value)


class V2BuilderTests(unittest.TestCase):
    """The v2 builder projects the measured aggregate into both cap objects."""

    def test_build_baseline_v2_carries_both_cap_objects(self) -> None:
        inventory = _one_title_inventory()
        aggregate = _aggregate_for(inventory, covered=1)
        baseline = corpus.build_baseline_v2(inventory, aggregate)
        self.assertEqual(baseline["schema"], corpus.BASELINE_V2_SCHEMA)
        self.assertEqual(set(baseline), set(corpus.BASELINE_V2_KEYS))
        self.assertEqual(baseline["media_caps"], corpus.current_media_caps())
        self.assertEqual(baseline["generic_media_caps"],
                         corpus.current_generic_media_caps())
        self.assertEqual(set(baseline["generic_media_caps"]),
                         set(corpus.GENERIC_MEDIA_CAP_CONSTANTS))
        self.assertEqual(baseline["inventory_id"], inventory["inventory_id"])
        self.assertEqual(baseline["denominator"], inventory["denominator"])
        self.assertEqual(baseline["covered"], aggregate["covered"])
        self.assertEqual(baseline["measurement"]["command"],
                         corpus.BASELINE_V2_COMMAND)
        self.assertEqual(public_content.scan_bytes(
            corpus.canonical_json_bytes(baseline),
            "corpus/baseline/synthetic-v2.json")["findings"], [])
        private_paths.scan_public_value(baseline)


class DeltaTests(unittest.TestCase):
    """The delta binds both baselines and reconciles their counts."""

    @staticmethod
    def _before() -> dict:
        return json.loads(
            (ROOT / "corpus/baseline/corpus-v1.json").read_text(encoding="utf-8"))

    @staticmethod
    def _after(before: dict) -> dict:
        denominator = before["denominator"]
        after = _valid_baseline_v2(denominator=denominator, covered=denominator)
        after["inventory_id"] = before["inventory_id"]
        after["source_revision"] = "a" * 40
        after["catalog_sha256"] = "b" * 64
        after["plan_sha256"] = "c" * 64
        after["counts"] = {"load_rejected": 0, "media_rejected": 0,
                           "run_outcome": denominator}
        after["by_classification"] = {"pass": denominator}
        after["public_titles"] = [dict(row) for row in before["public_titles"]]
        after["anonymous_count"] = denominator - len(after["public_titles"])
        return after

    def test_build_delta_binds_both_baselines(self) -> None:
        before = self._before()
        after = self._after(before)
        delta = corpus.build_delta(before, after)
        self.assertEqual(delta["schema"], corpus.DELTA_SCHEMA)
        self.assertEqual(set(delta), set(corpus.DELTA_KEYS))
        self.assertEqual(delta["before"],
                         {key: before[key] for key in corpus.DELTA_IDENTITY_KEYS})
        self.assertEqual(delta["after"],
                         {key: after[key] for key in corpus.DELTA_IDENTITY_KEYS})
        self.assertEqual(delta["counts"]["media_rejected"],
                         {"before": 15, "after": 0})
        self.assertEqual(delta["counts"]["run_outcome"],
                         {"before": 4, "after": 19})
        self.assertEqual(delta["by_classification_delta"],
                         {"media_set_mismatch": -15, "pass": 15})
        self.assertEqual(sum(delta["by_classification_delta"].values()),
                         after["covered"] - before["covered"])
        corpus.validate_delta(delta)
        self.assertEqual(public_content.scan_bytes(
            corpus.canonical_json_bytes(delta),
            "corpus/coverage/synthetic-delta.json")["findings"], [])
        private_paths.scan_public_value(delta)

    def test_delta_rejects_free_form_fields_and_mismatched_identities(self) -> None:
        before = self._before()
        after = self._after(before)
        delta = corpus.build_delta(before, after)

        free_form = json.loads(json.dumps(delta))
        free_form["note"] = "x"
        with self.assertRaises(corpus.DeltaError):
            corpus.validate_delta(free_form)

        mismatched = json.loads(json.dumps(delta))
        mismatched["before"]["inventory_id"] = "0" * 64
        with self.assertRaises(corpus.DeltaError):
            corpus.validate_delta(mismatched)

        path_like = json.loads(json.dumps(delta))
        path_like["before"]["source_revision"] = "local" + "/private"
        with self.assertRaises(corpus.DeltaError):
            corpus.validate_delta(path_like)

        other = json.loads(json.dumps(after))
        other["inventory_id"] = "0" * 64
        with self.assertRaises(corpus.DeltaError):
            corpus.build_delta(before, other)


class DocsTests(unittest.TestCase):
    """The baseline contract and the 44-name lane are documented and pinned."""

    def test_media_doc_documents_the_baseline(self) -> None:
        text = (ROOT / "docs/mvs-media.md").read_text(encoding="utf-8")
        for name in ("mvs-corpus-baseline/v1", "media_rejected",
                     "not an emulation failure", "partial", "media_caps"):
            with self.subTest(name=name):
                self.assertIn(name, text)

    def test_testing_doc_documents_the_frozen_workflow(self) -> None:
        text = (ROOT / "docs/testing.md").read_text(encoding="utf-8")
        for name in ("corpus_baseline", "45-case", "--allow-partial",
                     "inventory_id", "--baseline-v2", "--delta-before",
                     "mvs-corpus-delta/v1", "stays frozen"):
            with self.subTest(name=name):
                self.assertIn(name, text)

    def test_evidence_schema_documents_the_baseline(self) -> None:
        text = (ROOT / "docs/evidence-schema.md").read_text(encoding="utf-8")
        for name in ("mvs-corpus-baseline/v1", "media_rejection_semantics",
                     "covered + missing.count", "mvs-corpus-baseline/v2",
                     "generic_media_caps", "mvs-corpus-delta/v1"):
            with self.subTest(name=name):
                self.assertIn(name, text)

    def test_the_lane_inventory_names_the_case(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import verify_sdk  # noqa: E402

        self.assertIn("corpus_baseline", verify_sdk.CTEST_CASES["mvs"])
        self.assertEqual(len(verify_sdk.CTEST_CASES["mvs"]), 45)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--importer")
    parser.add_argument("--qualifier")
    parser.add_argument("--core")
    arguments, remaining = parser.parse_known_args()
    if arguments.importer:
        EXPLICIT["importer"] = Path(arguments.importer)
    if arguments.qualifier:
        EXPLICIT["qualifier"] = Path(arguments.qualifier)
    if arguments.core:
        EXPLICIT["core"] = Path(arguments.core)
    program = unittest.main(argv=[sys.argv[0], *remaining], exit=False)
    return 0 if program.result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
