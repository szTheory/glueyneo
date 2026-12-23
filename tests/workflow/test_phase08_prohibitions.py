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
import verify_sdk  # noqa: E402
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

PHASE_DIRS = (
    ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play",
    # Milestone completion archives the v0.3 phase directories here.
    ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.3-phases/"
    "08-zip-and-bios-first-play",
)
PLAN_PATHS = {
    "scope": "08-01-PLAN.md",
    "privacy": "08-05-PLAN.md",
    "firmware": "08-06-PLAN.md",
    "actual_zip": "08-06-PLAN.md",
    "publication": "08-07-PLAN.md",
}


def read_plan(name: str) -> str:
    for directory in PHASE_DIRS:
        path = ROOT / directory / name
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"Phase 08 plan is missing from the active and archived paths: {name}")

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
    text = read_plan(PLAN_PATHS[key])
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


class Phase08GapRegistrationTests(unittest.TestCase):
    RECOVERY_TEST_IDS = {
        "test_retroarch_smoke.py": (
            "Phase08RecoveryObservationTests.test_owned_window_visibility_and_freshness",
            "Phase08RecoveryObservationTests.test_callback_and_log_are_not_visible_evidence",
            "Phase08RecoveryObservationTests.test_failed_then_valid_zip_same_lifecycle",
            "Phase08RecoveryObservationTests.test_retry_cleanup_releases_owned_resources",
            "Phase08RecoveryLifecycleTests.test_production_two_child_order_and_evidence",
            "Phase08RecoveryLifecycleTests.test_timeout_and_fault_reap_only_owned_children",
            "Phase08RecoveryLifecycleTests.test_stale_or_foreign_child_and_missing_records_refused",
            "Phase08RecoveryLifecycleTests.test_failed_retry_and_changed_sentinels_remain_incomplete",
        ),
        "test_mvs_qualification.py": (
            "Phase08RecoveryObservationTests.test_zip_frontend_configuration_identity_binds_isolated_system_directory",
            "Phase08RecoveryObservationTests.test_visible_notification_reaches_report",
            "Phase08RecoveryObservationTests.test_notification_identity_and_image_substitutions_refused",
            "Phase08RecoveryObservationTests.test_retry_and_sentinel_negative_controls",
            "Phase08RecoveryObservationTests.test_recovery_does_not_accept_unknown_scene_sound_or_memory",
            "Phase08RecoveryCliTests.test_main_zip_uses_production_recovery_factory",
            "Phase08RecoveryCliTests.test_main_zip_missing_recovery_evidence_stays_incomplete",
        ),
    }
    NODE_TESTS = {
        "phase08-prohibition-scope.test.cjs":
            "bounded compatibility claims stay within the selected ZIP contract",
        "phase08-prohibition-privacy.test.cjs":
            "public outputs contain no private media or identity material",
        "phase08-prohibition-firmware.test.cjs":
            "ZIP firmware uses only explicit inputs and never acquires substitutes",
        "phase08-prohibition-actual-zip.test.cjs":
            "actual ZIP acceptance requires same-run ZIP route and sound evidence",
        "phase08-prohibition-publication.test.cjs":
            "staged artifacts are not published-release proof",
    }
    PROHIBITION_TEST_IDS = (
        "Phase08ProhibitionTests.test_actual_zip_evidence_required",
        "Phase08ProhibitionTests.test_adapter_rejects_missing_and_malformed_subject",
        "Phase08ProhibitionTests.test_bounded_compatibility_claim",
        "Phase08ProhibitionTests.test_explicit_firmware_only",
        "Phase08ProhibitionTests.test_private_output_refusal",
        "Phase08ProhibitionTests.test_prohibition_targets_are_isolated",
        "Phase08ProhibitionTests.test_scope_and_privacy_projections_are_isolated",
        "Phase08ProhibitionTests.test_staging_is_not_publication",
        "Phase08ProhibitionTests.test_prohibition_descriptors_are_isolated",
        "Phase08GapRegistrationTests.test_recurring_registration_requires_all_gap_ids",
        "Phase08GapRegistrationTests.test_missing_duplicate_skipped_gap_cases_fail",
        "Phase08GapRegistrationTests.test_current_rights_cover_gap_source_files",
        "Phase08GapRegistrationTests.test_missing_or_stale_gap_fingerprint_refused",
    )
    BUILD_INTERRUPTION_TEST_IDS = (
        "InterruptedBuildIdentityTests.test_interrupt_existing_and_empty_generation_refuses_partial",
        "InterruptedBuildIdentityTests.test_interrupted_install_refuses_mixed_identity",
        "InterruptedBuildIdentityTests.test_clean_retry_matches_runtime_and_info",
    )
    RELEASE_INTERRUPTION_TEST_IDS = (
        "InterruptedPlayerStagingTests.test_interrupted_copy_manifest_and_archive_refused",
        "InterruptedPlayerStagingTests.test_interruption_preserves_prior_qualified_output",
        "InterruptedPlayerStagingTests.test_retry_matches_real_runtime_and_info",
    )

    def test_recurring_registration_requires_all_gap_ids(self) -> None:
        self.assertEqual(
            getattr(verify_sdk, "PHASE08_RECOVERY_TEST_IDS", {}),
            self.RECOVERY_TEST_IDS,
            "the recurring frontend collector must pin every recovery, lifecycle, CLI and configuration identity",
        )
        self.assertEqual(
            getattr(verify_sdk, "PHASE08_NODE_TESTS", {}),
            self.NODE_TESTS,
            "each Phase 08 Node target must have its own exact semantic test name",
        )
        workflow_ids = getattr(verify_sdk, "FRONTEND_WORKFLOW_TEST_IDS", {})
        self.assertEqual(workflow_ids.get("test_phase08_prohibitions.py"), self.PROHIBITION_TEST_IDS)
        self.assertTrue(set(self.BUILD_INTERRUPTION_TEST_IDS) <= set(workflow_ids.get("test_build_identity.py", ())))
        self.assertEqual(
            getattr(verify_sdk, "RELEASE_CONSUMER_GAP_TEST_IDS", ()),
            self.RELEASE_INTERRUPTION_TEST_IDS,
        )

        required_sources = {
            "tests/workflow/test_phase08_prohibitions.py",
            *[f"tests/workflow/{name}" for name in self.NODE_TESTS],
            "tests/workflow/fixtures/phase08-prohibitions-clean.json",
            "tests/workflow/fixtures/phase08-prohibitions-violation.json",
        }
        self.assertTrue(required_sources <= set(getattr(verify_sdk, "FRONTEND_PHASE_SOURCE_FILES", ())))
        self.assertTrue(required_sources <= set(getattr(verify_sdk, "FRONTEND_SOURCE_PATHS", ())))
        source_code = {
            "tests/workflow/test_phase08_prohibitions.py",
            *[f"tests/workflow/{name}" for name in self.NODE_TESTS],
        }
        fixture_subjects = {
            "tests/workflow/fixtures/phase08-prohibitions-clean.json",
            "tests/workflow/fixtures/phase08-prohibitions-violation.json",
        }
        self.assertTrue(source_code <= set(public_content.TEST_SOURCE_PATHS))
        self.assertTrue(fixture_subjects.isdisjoint(public_content.TEST_SOURCE_PATHS))
        self.assertTrue(all(public_content._is_rights_candidate(path) for path in fixture_subjects))

        report, _calls = self._run_injected_collector()
        for path, ids in self.RECOVERY_TEST_IDS.items():
            key = f"phase08-recovery:{path}"
            self.assertEqual(report[key]["named_tests"], sorted(ids))
            self.assertGreater(report[key]["assertions"], 0)
        for target, test_name in self.NODE_TESTS.items():
            row = report[f"phase08-node:{target}"]
            self.assertEqual(row["named_tests"], [test_name])
            self.assertEqual(row["cases"], 1)
            self.assertEqual(row["command"][0], "node")

        env = {
            **os.environ,
            "PYTHONPATH": os.pathsep.join((str(ROOT / "tests/mvs"), str(ROOT / "tests/libretro"), str(ROOT))),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        focused = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "-v",
             "test_mvs_qualification.Phase08RecoveryCliTests.test_main_zip_uses_production_recovery_factory"],
            cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            check=False, timeout=60,
        )
        self.assertEqual(focused.returncode, 0, focused.stdout)
        self.assertIn("Ran 1 test", focused.stdout)
        self.assertRegex(focused.stdout, r"(?m)^test_main_zip_uses_production_recovery_factory ")

    def test_missing_duplicate_skipped_gap_cases_fail(self) -> None:
        report, _calls = self._run_injected_collector()
        self.assertIn(
            "phase08-recovery:test_retroarch_smoke.py",
            report,
            "the recurring collector must execute exact recovery selectors before mutation controls can qualify",
        )
        for mutation in ("missing", "duplicate", "zero", "skipped", "unrelated", "failed",
                         "node_missing", "node_duplicate", "node_skipped", "node_unrelated"):
            with self.subTest(mutation=mutation), self.assertRaises(verify_sdk.VerificationError):
                self._run_injected_collector(mutation=mutation)

    def test_current_rights_cover_gap_source_files(self) -> None:
        fixture_subjects = {
            "tests/workflow/fixtures/phase08-prohibitions-clean.json",
            "tests/workflow/fixtures/phase08-prohibitions-violation.json",
        }
        source_paths = {
            "tools/verify_sdk.py", "tools/public_content.py",
            "tools/workflow/phase08_completion.py",
            "tests/workflow/test_build_identity.py",
            "tests/workflow/test_phase08_completion.py",
            "tests/workflow/test_phase08_prohibitions.py",
            *[f"tests/workflow/{name}" for name in self.NODE_TESTS],
            *fixture_subjects,
        }
        raw = (ROOT / "tests/fixture/rights-manifest.json").read_text(encoding="utf-8")
        manifest = verify_sdk.parse_frontend_fixture_manifest(raw)
        self.assertGreater(verify_sdk.validate_frontend_phase_provenance_contract(manifest, ROOT), 0)
        declared_sources = {row["path"] for row in manifest["frontend_continuation"]["source_files"]}
        self.assertTrue(source_paths <= declared_sources)

        inventory = public_content.load_rights_inventory(ROOT)
        items = {row["path"]: row for row in inventory["items"]}
        self.assertTrue(fixture_subjects <= items.keys())
        for path in fixture_subjects:
            self.assertEqual(items[path]["rights"], "affirmative")
            self.assertEqual(items[path]["license"], "MIT")
        checked = public_content.validate_repository_inventory(ROOT)
        self.assertTrue(checked["passed"])

    def test_missing_or_stale_gap_fingerprint_refused(self) -> None:
        inventory = public_content.load_rights_inventory(ROOT)
        source_paths = public_content._git_source_paths(ROOT)
        actual = {
            path: (ROOT / path).read_bytes()
            for path in source_paths if public_content._is_rights_candidate(path)
        }
        fixture_path = "tests/workflow/fixtures/phase08-prohibitions-clean.json"
        missing = copy.deepcopy(inventory)
        missing["items"] = [row for row in missing["items"] if row["path"] != fixture_path]
        with self.assertRaises(public_content.ContentError):
            public_content.validate_inventory(missing, actual)

        stale = copy.deepcopy(inventory)
        row = next(row for row in stale["items"] if row["path"] == fixture_path)
        row["sha256"] = "0" * 64
        with self.assertRaisesRegex(public_content.ContentError, "shipped content differs from the exact rights inventory"):
            public_content.validate_inventory(stale, actual)

        raw = (ROOT / "tests/fixture/rights-manifest.json").read_text(encoding="utf-8")
        source_manifest = verify_sdk.parse_frontend_fixture_manifest(raw)
        source_row = next(
            row for row in source_manifest["frontend_continuation"]["source_files"]
            if row["path"] == "tests/workflow/fixtures/phase08-prohibitions-clean.json"
        )
        source_row["sha256"] = "0" * 64
        with self.assertRaisesRegex(verify_sdk.VerificationError, "frontend source fingerprint is stale"):
            verify_sdk.validate_frontend_phase_provenance_contract(source_manifest, ROOT)

    def _run_injected_collector(self, *, mutation: str | None = None):
        recovery_by_module = {
            "test_retroarch_smoke": self.RECOVERY_TEST_IDS["test_retroarch_smoke.py"],
            "test_mvs_qualification": self.RECOVERY_TEST_IDS["test_mvs_qualification.py"],
        }
        calls = []

        def python_output(ids: list[str], module: str, *, altered: str | None = None):
            observed = list(ids)
            skipped = 0
            returncode = 0
            if altered == "missing":
                observed.pop()
            elif altered == "duplicate":
                observed.append(observed[0])
            elif altered == "zero":
                observed = []
            elif altered == "skipped":
                skipped = 1
            elif altered == "unrelated":
                observed[-1] = "Phase08RecoveryLifecycleTests.test_unrelated_green_case"
            elif altered == "failed":
                returncode = 1
            lines = []
            for index, case in enumerate(observed):
                suite, method = case.split(".", 1)
                status = "skipped 'not executed'" if skipped and index == 0 else "ok"
                lines.append(f"{method} ({module}.{suite}.{method}) ... {status}")
            count = len(observed)
            lines.append(f"Ran {count} tests in 0.001s")
            lines.append("OK (skipped=1)" if skipped else "OK")
            receipt = {"tests": count, "assertions": count * 2 if count and not skipped else 0,
                       "failures": 1 if returncode else 0, "errors": 0, "skipped": skipped,
                       "expected_failures": 0, "unexpected_successes": 0}
            lines.append("FRONTEND_WORKFLOW_RESULT " + json.dumps(receipt, sort_keys=True))
            return subprocess.CompletedProcess([], returncode, "\n".join(lines))

        def fake_run(command, **kwargs):
            calls.append(command)
            if "--test-reporter=tap" in command:
                target = Path(command[-1]).name
                test_name = self.NODE_TESTS[target]
                altered = mutation if mutation and mutation.startswith("node_") and \
                    (mutation == "node_skipped" or target == "phase08-prohibition-scope.test.cjs") else None
                if altered == "node_missing":
                    output = "# TAP version 13\n1..0\n# tests 0\n# pass 0\n# fail 0\n# cancelled 0\n# skipped 0\n# todo 0\n"
                elif altered == "node_duplicate":
                    output = (f"# TAP version 13\nok 1 - {test_name}\nok 2 - {test_name}\n1..2\n"
                              "# tests 2\n# pass 2\n# fail 0\n# cancelled 0\n# skipped 0\n# todo 0\n")
                elif altered == "node_skipped":
                    output = (f"# TAP version 13\nok 1 - {test_name} # SKIP not executed\n1..1\n"
                              "# tests 1\n# pass 0\n# fail 0\n# cancelled 0\n# skipped 1\n# todo 0\n")
                elif altered == "node_unrelated":
                    output = ("# TAP version 13\nok 1 - unrelated green test\n1..1\n# tests 1\n"
                              "# pass 1\n# fail 0\n# cancelled 0\n# skipped 0\n# todo 0\n")
                else:
                    output = (f"# TAP version 13\nok 1 - {test_name}\n1..1\n# tests 1\n"
                              "# pass 1\n# fail 0\n# cancelled 0\n# skipped 0\n# todo 0\n")
                return subprocess.CompletedProcess(command, 0, output)

            if "-p" in command:
                name = command[command.index("-p") + 1]
                ids = list(verify_sdk.FRONTEND_WORKFLOW_TEST_IDS[name])
                return python_output(ids, name[:-3].replace(".", "_"))

            selectors = command[command.index("-v") + 1:]
            module = selectors[0].split(".", 1)[0]
            if module in recovery_by_module:
                ids = list(recovery_by_module[module])
                altered = mutation if module == "test_retroarch_smoke" and \
                    mutation in {"missing", "duplicate", "zero", "skipped", "unrelated", "failed"} else None
                return python_output(ids, module, altered=altered)
            raise AssertionError(f"unexpected recurring collector command: {command}")

        with mock.patch.object(verify_sdk.subprocess, "run", side_effect=fake_run), \
                mock.patch.object(verify_sdk, "preserve_output", return_value="a" * 64):
            report = verify_sdk.run_frontend_workflow_controls()
        return report, calls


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
