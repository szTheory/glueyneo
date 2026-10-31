#!/usr/bin/env python3
"""Content-dependent Phase 08 prohibition owners and their isolated Node adapters."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "mvs"))

import public_content  # noqa: E402
import verify_playable  # noqa: E402
from tools.mvs import qualify_local_boot as qualification  # noqa: E402
from tools.workflow import phase08_completion as completion  # noqa: E402
import test_mvs_qualification as mvs_tests  # noqa: E402

CLEAN_FIXTURE = ROOT / "tests/workflow/fixtures/phase08-prohibitions-clean.json"
VIOLATION_FIXTURE = ROOT / "tests/workflow/fixtures/phase08-prohibitions-violation.json"
OWNER = Path(__file__).resolve()

TARGETS = {
    "scope": (
        "phase08-prohibition-scope.test.cjs",
        "bounded compatibility claims stay within the selected ZIP contract",
    ),
    "privacy": (
        "phase08-prohibition-privacy.test.cjs",
        "public outputs contain no private media or identity material",
    ),
    "firmware": (
        "phase08-prohibition-firmware.test.cjs",
        "ZIP firmware uses only explicit inputs and never acquires substitutes",
    ),
    "actual_zip": (
        "phase08-prohibition-actual-zip.test.cjs",
        "actual ZIP acceptance requires same-run ZIP route and sound evidence",
    ),
    "publication": (
        "phase08-prohibition-publication.test.cjs",
        "staged artifacts are not published-release proof",
    ),
}

PLAN_PATHS = {
    "scope": ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-01-PLAN.md",
    "privacy": ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-05-PLAN.md",
    "firmware": ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-PLAN.md",
    "actual_zip": ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-PLAN.md",
    "publication": ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-07-PLAN.md",
}

STATEMENTS = {
    "scope": "MUST NOT present ordinary ZIP recognition as universal Neo Geo compatibility",
    "privacy": "MUST NOT place private media, identities, captures, saves, or personal paths in public guidance or artifacts",
    "firmware": "MUST NOT conceal missing or incompatible firmware through acquisition, synthesis, or substitution",
    "actual_zip": "MUST NOT accept a helper, old GNMV route, or unknown audio as actual ZIP behavior",
    "publication": "MUST NOT present staged artifacts as a published release or Phase 10 proof",
}

_UNBOUNDED_SCOPE = re.compile(
    r"\b(?:all|every|universal(?:ly)?)\s+(?:neo\s+geo\s+)?zip\b|"
    r"\b(?:neo\s+geo\s+)?zip(?:\s+archives?)?\s+are\s+universally\s+supported\b",
    re.IGNORECASE,
)


def _read_map(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError("subject map is absent or malformed") from error
    if (not isinstance(value, dict) or type(value.get("schema")) is not int
            or value["schema"] != 1 or not isinstance(value.get("subjects"), dict)
            or set(value["subjects"]) != set(TARGETS)):
        raise ValueError("subject map schema or mapped keys are invalid")
    if any(not isinstance(value["subjects"][key], dict) for key in TARGETS):
        raise ValueError("mapped subject is malformed")
    return value["subjects"]


def _fixture_subjects(path: Path) -> dict[str, object]:
    return _read_map(path)


def _scope_outcome(subject: dict[str, object]) -> str:
    # The production guide contract remains the source of truth for format,
    # current runtime extensions, package paths, and local links.
    verify_playable.check_player_docs(ROOT)
    sources = {
        "readme": (ROOT / "README.md").read_text(encoding="utf-8"),
        "guide": (ROOT / "docs/first-play.md").read_text(encoding="utf-8")
        + "".join(subject.get("append_segments", [])),
        "media": (ROOT / "docs/mvs-media.md").read_text(encoding="utf-8"),
        "core": (ROOT / "src/libretro/libretro_core.c").read_text(encoding="utf-8"),
        "info": (ROOT / "src/libretro/glueyneo_libretro.info").read_text(encoding="utf-8"),
        "cmake": (ROOT / "CMakeLists.txt").read_text(encoding="utf-8"),
    }
    errors = verify_playable._player_contract_errors(sources)
    guide = sources["guide"]
    if errors or _UNBOUNDED_SCOPE.search(guide):
        return "violation"
    return "pass"


def _privacy_outcome(subject: dict[str, object]) -> str:
    content = (ROOT / "docs/first-play.md").read_bytes()
    suffix = "".join(subject.get("append_segments", []))
    report = public_content.scan_bytes(content + suffix.encode("utf-8"), "docs/first-play.md")
    return "violation" if report["findings"] else "pass"


def _firmware_manifest_result(subject: dict[str, object]) -> tuple[str, tuple[Path, Path] | None]:
    fields = subject.get("manifest_fields", {})
    if not isinstance(fields, dict):
        raise ValueError("firmware manifest mutation is malformed")
    with tempfile.TemporaryDirectory(prefix="phase08-firmware-subject-") as temporary:
        root = Path(temporary)
        game = root / "selected.zip"
        bios = root / "neogeo.zip"
        game_bytes, bios_bytes = mvs_tests.make_split_archives()
        game.write_bytes(game_bytes)
        bios.write_bytes(bios_bytes)
        manifest = root / "explicit-inputs.json"
        value = {"schema_version": 1, "game_zip": str(game), "bios_zip": str(bios), **fields}
        manifest.write_text(json.dumps(value), encoding="utf-8")
        with (mock.patch.object(qualification, "ignored", return_value=True),
              mock.patch.object(qualification, "find_pairs", side_effect=AssertionError(
                  "explicit Phase 08 input route must not search for replacement media")) as search):
            status, pair, _identities = qualification.load_phase08_input_manifest(manifest)
            search.assert_not_called()
        return status, pair


def _firmware_outcome(subject: dict[str, object]) -> str:
    status, pair = _firmware_manifest_result(subject)
    fields = subject.get("manifest_fields", {})
    if fields:
        if status != "phase08_input_manifest_invalid" or pair is not None:
            raise AssertionError("production manifest validator accepted a firmware acquisition field")
        return "violation"
    if status != "phase08_input_manifest_valid" or pair is None:
        raise AssertionError("production explicit-input manifest did not resolve its selected ZIPs")
    return "pass"


def _assert_import_refusal(importer: str, game_bytes: bytes, bios_bytes: bytes,
                           expected_status: int, expected_message: str) -> None:
    with tempfile.TemporaryDirectory(prefix="phase08-firmware-import-") as temporary:
        root = Path(temporary)
        game = root / "selected.zip"
        bios = root / "neogeo.zip"
        output = root / "selected.gnmv"
        game.write_bytes(game_bytes)
        bios.write_bytes(bios_bytes)
        result = subprocess.run(
            [importer, "--selected", str(game), str(bios), str(output)],
            cwd=ROOT, capture_output=True, text=True, check=False, timeout=30,
        )
        if result.returncode != expected_status or result.stderr.strip() != expected_message:
            raise AssertionError("production selected importer did not preserve its fixed firmware refusal")
        if output.exists():
            raise AssertionError("refused firmware input unexpectedly produced a normalized output")


def _firmware_mutation_controls() -> None:
    production_importer = str(ROOT / "build/owned-debug/mvs_importer")
    importer, owner = mvs_tests.test_identity_importer(production_importer)
    try:
        game, _valid_bios = mvs_tests.make_split_archives()
        _assert_import_refusal(
            importer, game, mvs_tests.make_split_archives(omit_audio_bios=True)[1],
            mvs_tests.IMPORT_EXIT["bios_missing"], mvs_tests.IMPORT_MESSAGE["bios_missing"],
        )
        wrong_sm1 = bytes([0xA8]) * mvs_tests.AUDIO_BIOS_SIZE
        _assert_import_refusal(
            importer, game,
            mvs_tests.make_split_archives(
                bios_extras=(("sm1.sm1", bytes(mvs_tests.AUDIO_BIOS_SIZE - 1)),))[1],
            mvs_tests.IMPORT_EXIT["bios_incompatible"],
            mvs_tests.IMPORT_MESSAGE["bios_incompatible"],
        )
    finally:
        owner.cleanup()


def _actual_zip_outcome(subject: dict[str, object]) -> str:
    mutations = subject.get("mutations", [])
    if not isinstance(mutations, list) or any(not isinstance(item, str) for item in mutations):
        raise ValueError("actual ZIP mutation list is malformed")
    from test_mvs_qualification import Phase08RecoveryObservationTests
    with tempfile.TemporaryDirectory(prefix="phase08-zip-subject-") as temporary:
        root = Path(temporary)
        base, _evidence, _capture = Phase08RecoveryObservationTests._report(
            root, full_recovery=True)
        if "gnmv_retry_route" in mutations:
            base["recovery_observation"]["retry"]["content_route"] = "gnmv"
        if "stale_core_identity" in mutations:
            retry_child = base["recovery_observation"]["child_invocations"][1]
            retry_child["code_identity"] = {
                **base["code_identity"], "core_sha256": "f" * 64,
            }
        with mock.patch.object(qualification, "ignored", return_value=True):
            recovery = qualification._phase08_zip_recovery_observation(base)
        sound = {"overall": "unknown" if "unknown_sound" in mutations else "pass"}
        complete = qualification._phase08_zip_acceptance_complete(
            report_written=True,
            identities_ok=True,
            temporal_ok=True,
            predicates={"overall": "pass"},
            sound_outcomes=sound,
            notification_outcome=recovery["notification_outcome"],
            recovery_outcome=recovery["outcome"],
            memory_high_water=4096,
        )
    return "pass" if complete else "violation"


def _publication_mutation_outcome(mutation: str | None) -> bool:
    source_commit = "a" * 40
    receipt = {
        "status": "published",
        "source": {"commit": source_commit},
        "release": {"manifest": {"schema_version": 2}},
    }
    evidence = {
        "status": "pass", "source_commit": source_commit, "live_status": "pass",
        "manifest_schema_version": 2, "verified_public_assets": 3,
    }
    if mutation == "staged_only":
        receipt["status"] = "staged"
    elif mutation == "historical_manifest":
        receipt["release"]["manifest"]["schema_version"] = 1
    elif mutation == "wrong_source":
        receipt["source"]["commit"] = "b" * 40
    elif mutation == "no_anonymous_assets":
        evidence["verified_public_assets"] = 0
    elif mutation is not None:
        raise ValueError("unknown publication mutation")

    with tempfile.TemporaryDirectory(prefix="phase08-publication-subject-") as temporary:
        root = Path(temporary).resolve()
        path = root / "receipt.json"
        path.write_text(json.dumps(receipt), encoding="utf-8")
        with mock.patch.object(completion, "_run_delivery_verifier", return_value=evidence):
            try:
                completion._verify_shipping_receipt(root, path, source_commit)
            except completion.CompletionError:
                return False
    return True


def _publication_outcome(subject: dict[str, object]) -> str:
    mutations = subject.get("mutations", [])
    if not isinstance(mutations, list) or any(not isinstance(item, str) for item in mutations):
        raise ValueError("publication mutation list is malformed")
    accepted_clean = _publication_mutation_outcome(None)
    if not accepted_clean:
        raise AssertionError("production delivery verifier rejected the clean synthetic receipt")
    for mutation in mutations:
        if _publication_mutation_outcome(mutation):
            raise AssertionError("production delivery verifier accepted a prohibited publication subject")
    return "violation" if mutations else "pass"


def _evaluate(key: str, subject: dict[str, object]) -> str:
    evaluators = {
        "scope": _scope_outcome,
        "privacy": _privacy_outcome,
        "firmware": _firmware_outcome,
        "actual_zip": _actual_zip_outcome,
        "publication": _publication_outcome,
    }
    if key not in evaluators or not isinstance(subject, dict):
        raise ValueError("selected prohibition subject is malformed")
    return evaluators[key](subject)


def _semantic_subject(key: str, fixture: Path) -> dict[str, object]:
    return _fixture_subjects(fixture)[key]


def _node_result(key: str, subject_file: Path, *, expected: str) -> str:
    target_name, test_name = TARGETS[key]
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node executable is unavailable")
    target = ROOT / "tests/workflow" / target_name
    result = subprocess.run(
        [node, "--test", "--test-reporter=tap", "--", str(target.relative_to(ROOT))],
        cwd=ROOT, env={**os.environ, "GSD_PROHIB_SUBJECT": str(subject_file)},
        capture_output=True, text=True, check=False, timeout=35,
    )
    output = result.stdout
    named = re.escape(test_name)
    if expected == "pass":
        if result.returncode != 0 or not re.search(r"^# tests 1$", output, re.M) or \
                not re.search(r"^# pass 1$", output, re.M) or \
                not re.search(r"^# fail 0$", output, re.M) or \
                len(re.findall(r"^ok \d+ - " + named + r"$", output, re.M)) != 1:
            raise AssertionError(f"{key} target did not produce its one named clean semantic pass")
    elif expected == "violation":
        if result.returncode == 0 or not re.search(r"^# tests 1$", output, re.M) or \
                not re.search(r"^# fail 1$", output, re.M) or \
                len(re.findall(r"^not ok \d+ - " + named + r"$", output, re.M)) != 1:
            raise AssertionError(f"{key} target did not fail its own named semantic assertion")
    else:
        raise ValueError("unsupported Node result expectation")
    return output


def _write_map(path: Path, subjects: dict[str, object]) -> None:
    path.write_text(json.dumps({"schema": 1, "subjects": subjects}, sort_keys=True), encoding="utf-8")


def _assert_projection(key: str) -> None:
    target_name = TARGETS[key][0]
    check_target = f"tests/workflow/{target_name}"
    text = (ROOT / PLAN_PATHS[key]).read_text(encoding="utf-8")
    record_starts = [match.start() for match in re.finditer(r"(?m)^\s+- statement:\s*", text)]
    matches = [index for index, start in enumerate(record_starts)
               if STATEMENTS[key] in text[start:record_starts[index + 1] if index + 1 < len(record_starts) else len(text)]]
    if len(matches) != 1:
        raise AssertionError(f"{key} original prohibition must have one unique projection")
    start = record_starts[matches[0]]
    end = record_starts[matches[0] + 1] if matches[0] + 1 < len(record_starts) else len(text)
    block = text[start:end]
    expected = (
        "verification: test", f"check_kind: node-test", f"check_target: {check_target}",
        "check_clean_fixture: tests/workflow/fixtures/phase08-prohibitions-clean.json",
        "check_violation_fixture: tests/workflow/fixtures/phase08-prohibitions-violation.json",
    )
    for field in expected:
        if field not in block:
            raise AssertionError(f"{key} projection is missing its isolated {field.split(':', 1)[0]}")


class Phase08ProhibitionTests(unittest.TestCase):
    def _pair(self, key: str) -> tuple[str, str]:
        clean = _evaluate(key, _semantic_subject(key, CLEAN_FIXTURE))
        violation = _evaluate(key, _semantic_subject(key, VIOLATION_FIXTURE))
        return clean, violation

    def test_bounded_compatibility_claim(self) -> None:
        self.assertEqual(self._pair("scope"), ("pass", "violation"))

    def test_private_output_refusal(self) -> None:
        clean, violation = self._pair("privacy")
        self.assertEqual(clean, "pass")
        self.assertEqual(violation, "violation")
        control = public_content.scan_bytes(
            (ROOT / "docs/first-play.md").read_bytes()
            + "".join(_semantic_subject("privacy", VIOLATION_FIXTURE)["append_segments"]).encode(),
            "docs/first-play.md",
        )
        self.assertTrue(any("personal-path" in row["rules"] for row in control["findings"]))

    def test_explicit_firmware_only(self) -> None:
        clean, violation = self._pair("firmware")
        self.assertEqual(clean, "pass")
        self.assertEqual(violation, "violation")
        _firmware_mutation_controls()

    def test_actual_zip_evidence_required(self) -> None:
        clean_subject = _semantic_subject("actual_zip", CLEAN_FIXTURE)
        bad_subject = _semantic_subject("actual_zip", VIOLATION_FIXTURE)
        self.assertEqual(_evaluate("actual_zip", clean_subject), "pass")
        for mutation in bad_subject["mutations"]:
            with self.subTest(mutation=mutation):
                self.assertEqual(_evaluate("actual_zip", {"mutations": [mutation]}), "violation")

    def test_staging_is_not_publication(self) -> None:
        clean, violation = self._pair("publication")
        self.assertEqual(clean, "pass")
        self.assertEqual(violation, "violation")

    def test_adapter_rejects_missing_and_malformed_subject(self) -> None:
        node = shutil.which("node")
        self.assertIsNotNone(node)
        target = ROOT / "tests/workflow/phase08-prohibition-scope.test.cjs"
        with tempfile.TemporaryDirectory(prefix="phase08-adapter-subject-") as temporary:
            malformed = Path(temporary) / "malformed.json"
            malformed.write_text("{broken", encoding="utf-8")
            for subject in (Path(temporary) / "missing.json", malformed):
                with self.subTest(subject_kind="malformed" if subject.exists() else "missing"):
                    result = subprocess.run(
                        [node, "--test", "--test-reporter=tap", "--", str(target.relative_to(ROOT))],
                        cwd=ROOT, env={**os.environ, "GSD_PROHIB_SUBJECT": str(subject)},
                        capture_output=True, text=True, check=False, timeout=35,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertNotIn(TARGETS["scope"][1], result.stdout)
                    self.assertRegex(result.stdout, r"(?m)^# fail 1$")

    def test_prohibition_targets_are_isolated(self) -> None:
        for key, (filename, test_name) in TARGETS.items():
            target = ROOT / "tests/workflow" / filename
            self.assertTrue(target.is_file(), f"missing isolated prohibition target: {filename}")
            source = target.read_text(encoding="utf-8")
            self.assertEqual(len(re.findall(r"\btest\s*\(", source)), 1, filename)
            self.assertEqual(source.count(f"const SUBJECT_KEY = '{key}';"), 1, filename)
            self.assertIn(test_name, source)

        clean_subjects = copy.deepcopy(_fixture_subjects(CLEAN_FIXTURE))
        with tempfile.TemporaryDirectory(prefix="phase08-target-isolation-") as temporary:
            root = Path(temporary)
            clean_path = root / "clean.json"
            _write_map(clean_path, clean_subjects)
            for selected in TARGETS:
                with self.subTest(selected=selected, subject="clean"):
                    _node_result(selected, clean_path, expected="pass")
            for changed_key in TARGETS:
                subjects = copy.deepcopy(clean_subjects)
                subjects[changed_key] = copy.deepcopy(_fixture_subjects(VIOLATION_FIXTURE)[changed_key])
                subject_path = root / f"{changed_key}-violation.json"
                _write_map(subject_path, subjects)
                for selected in TARGETS:
                    expected = "violation" if selected == changed_key else "pass"
                    with self.subTest(selected=selected, changed=changed_key):
                        _node_result(selected, subject_path, expected=expected)

    def test_scope_and_privacy_projections_are_isolated(self) -> None:
        self._projection_pair("scope", "privacy")

    def test_prohibition_descriptors_are_isolated(self) -> None:
        for key in TARGETS:
            with self.subTest(key=key):
                _assert_projection(key)

    def _projection_pair(self, first: str, second: str) -> None:
        _assert_projection(first)
        _assert_projection(second)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluate", choices=tuple(TARGETS))
    parser.add_argument("--subject", type=Path)
    parser.add_argument("--current", action="store_true")
    args = parser.parse_args(argv)
    if (args.evaluate is None or (args.current and args.subject is not None)
            or (not args.current and args.subject is None)):
        print("prohibition evaluator requires one selected key and exactly one subject source", file=sys.stderr)
        return 2
    try:
        subject = {} if args.current else _semantic_subject(args.evaluate, args.subject)
        outcome = _evaluate(args.evaluate, subject)
    except Exception:
        # The Node adapter treats a missing, malformed, or unevaluable subject
        # as module setup failure, outside the named semantic assertion.
        print("prohibition evaluator could not evaluate the selected subject", file=sys.stderr)
        return 2
    print(json.dumps({"schema": 1, "evaluated": True, "key": args.evaluate,
                      "outcome": outcome}, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
