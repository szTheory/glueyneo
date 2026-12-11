#!/usr/bin/env python3
"""Scoped mutation controls for Phase 08 completion bookkeeping."""
from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

from tools.workflow import phase08_completion as completion


PROJECT_ROOT = Path(__file__).resolve().parents[2]
HELPER = PROJECT_ROOT / "tools" / "workflow" / "phase08_completion.py"
WORKSTREAM = "cpu-bus-diagnostic-sdk-alpha"
PHASE_DIR = "08-zip-and-bios-first-play"
PHASE_REQUIREMENTS = ("LOAD-01", "LOAD-03", "LOAD-04", "PLAY-01", "DEL-07", "DOC-04")

# Use the existing receipt fixtures and validator together: historical SDK
# verification remains valid even though it cannot establish Phase 08 shipping.
_delivery_spec = importlib.util.spec_from_file_location(
    "phase08_delivery_contract", PROJECT_ROOT / "tests/consumers/test_delivery_contract.py")
assert _delivery_spec is not None and _delivery_spec.loader is not None
delivery = importlib.util.module_from_spec(_delivery_spec)
_delivery_spec.loader.exec_module(delivery)


def verifier_process(receipt: dict, live: dict) -> subprocess.CompletedProcess:
    """Substitute external observations, keeping the actual receipt checks."""
    try:
        evidence = delivery.validate_live_observations(receipt, live)
    except delivery.DeliveryContractError as error:
        return subprocess.CompletedProcess([], 1, "", str(error))
    return subprocess.CompletedProcess([], 0, json.dumps(evidence), "")


def planning_paths(root: Path) -> tuple[Path, Path]:
    workstream = root / ".planning/workstreams" / WORKSTREAM
    return (workstream / "REQUIREMENTS.md",
            workstream / "phases" / PHASE_DIR / "08-01-SUMMARY.md")


def with_delivery_pending(text: str) -> str:
    return text.replace("- [x] **DEL-07**", "- [ ] **DEL-07**").replace(
        "| DEL-07 | Phase 08 | Complete |", "| DEL-07 | Phase 08 | Pending |")


def unowned_summary(root: Path, condition: str) -> Path:
    """Prepare execution metadata that shipping has no authority to interpret."""
    _requirements, summary = planning_paths(root)
    if condition == "missing":
        summary.unlink()
    elif condition == "malformed":
        summary.write_text("Unfinished execution summary with no frontmatter.\n", encoding="utf-8")
    elif condition == "unrelated":
        summary.write_text(summary.read_text(encoding="utf-8").replace(
            "phase: 08-zip-and-bios-first-play", "phase: another-phase").replace(
            'plan: "01"', 'plan: "99"'), encoding="utf-8")
    elif condition == "symlink":
        target = root.parent / "unowned-summary.md"
        target.write_bytes(summary.read_bytes())
        summary.unlink()
        summary.symlink_to(target)
    else:
        raise AssertionError("unknown summary fixture condition")
    return summary


def make_project(root: Path, *, summary: bool = True) -> None:
    phase = (root / ".planning" / "workstreams" / WORKSTREAM / "phases"
             / "08-zip-and-bios-first-play")
    phase.mkdir(parents=True)
    requirements = root / ".planning" / "workstreams" / WORKSTREAM / "REQUIREMENTS.md"
    requirements.parent.mkdir(parents=True, exist_ok=True)
    checkboxes = "\n".join(f"- [x] **{req}**: covered by the plan" for req in PHASE_REQUIREMENTS)
    checkboxes += "\n- [x] **LOAD-02**: unrelated completed requirement\n"
    traceability = "\n".join(f"| {req} | Phase 08 | Complete |" for req in PHASE_REQUIREMENTS)
    traceability += "\n| LOAD-02 | Phase 09 | Complete |\n"
    requirements.write_text(
        "# Requirements\n\n## v1 Requirements\n\n" + checkboxes
        + "\n## Traceability\n\n" + traceability,
        encoding="utf-8",
    )
    plan = phase / "08-01-PLAN.md"
    plan.write_text(
        "---\nphase: 08-zip-and-bios-first-play\nplan: \"01\"\n"
        "requirements: [LOAD-01, LOAD-04, DEL-07]\n---\n",
        encoding="utf-8",
    )
    if summary:
        (phase / "08-01-SUMMARY.md").write_text(
            "---\nphase: 08-zip-and-bios-first-play\nplan: \"01\"\n"
            "requirements-covered: [LOAD-01]\n"
            "requirements-completed: [LOAD-01, LOAD-04]\n"
            "status: complete\n---\n\n## Task status\nblocked private acceptance\n",
            encoding="utf-8",
        )


def read_requirement_rows(path: Path) -> tuple[dict[str, str], dict[str, str]]:
    checkboxes: dict[str, str] = {}
    traceability: dict[str, str] = {}
    in_traceability = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() == "## Traceability":
            in_traceability = True
            continue
        if not in_traceability:
            for req in PHASE_REQUIREMENTS:
                if f"**{req}**" in line and line.lstrip().startswith("- ["):
                    checkboxes[req] = "Complete" if line.lstrip().startswith("- [x]") else "Pending"
        elif line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) >= 3 and cells[0] in PHASE_REQUIREMENTS:
                traceability[cells[0]] = cells[2]
    return checkboxes, traceability


class Phase08CompletionTests(unittest.TestCase):
    def test_gap_plan_ids_are_supported_and_unknown_ids_remain_refused(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-gap-plan-ids-") as directory:
            root = Path(directory)
            make_project(root)
            phase = (root / ".planning" / "workstreams" / WORKSTREAM / "phases"
                     / PHASE_DIR)
            for number in range(9, 17):
                plan_id = f"08-{number:02d}"
                (phase / f"{plan_id}-PLAN.md").write_text(
                    f"---\nphase: {PHASE_DIR}\nplan: \"{number:02d}\"\n"
                    "requirements: [DEL-07, DOC-04]\n---\n",
                    encoding="utf-8",
                )
                _path, requirements = completion._plan_requirements(root, plan_id)
                self.assertEqual(requirements, ["DEL-07", "DOC-04"])

            with self.assertRaises(completion.CompletionError):
                completion._plan_requirements(root, "08-17")
            with self.assertRaises(completion.CompletionError):
                completion._plan_requirements(root, "08-99")

    def test_coverage_only_gap_plans_stay_pending(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-coverage-only-") as directory:
            root = Path(directory)
            make_project(root)
            requirements_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            phase = (root / ".planning" / "workstreams" / WORKSTREAM / "phases"
                     / PHASE_DIR)

            for number in (14, 15, 16):
                plan_id = f"08-{number:02d}"
                (phase / f"{plan_id}-PLAN.md").write_text(
                    f"---\nphase: {PHASE_DIR}\nplan: \"{number:02d}\"\n"
                    "requirements: []\n---\n",
                    encoding="utf-8",
                )
                summary_path = phase / f"{plan_id}-SUMMARY.md"
                summary_path.write_text(
                    f"---\nphase: {PHASE_DIR}\nplan: \"{number:02d}\"\n"
                    "requirements-covered: [LOAD-01, LOAD-03]\n"
                    "requirements-completed: [LOAD-04]\nstatus: complete\n---\n",
                    encoding="utf-8",
                )

                reconciled = subprocess.run(
                    [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                     "--stage", "execute", "--plan", plan_id,
                     "--project-root", str(root)],
                    cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
                )
                self.assertEqual(reconciled.returncode, 0, reconciled.stderr)
                self.assertEqual(json.loads(reconciled.stdout), {
                    "status": "pass", "stage": "execute", "plan": plan_id,
                    "requirements-covered": [], "requirements-completed": [],
                })

                checkbox_rows, trace_rows = read_requirement_rows(requirements_path)
                pending = {requirement: "Pending" for requirement in PHASE_REQUIREMENTS}
                self.assertEqual(checkbox_rows, pending)
                self.assertEqual(trace_rows, pending)
                summary = summary_path.read_text(encoding="utf-8")
                _lines, covered, completed, _end = completion._summary_arrays(summary)
                self.assertEqual(covered, [])
                self.assertEqual(completed, [])

                before_check = requirements_path.read_bytes(), summary_path.read_bytes()
                checked = subprocess.run(
                    [sys.executable, str(HELPER), "check", "--ws", WORKSTREAM,
                     "--stage", "execute", "--plan", plan_id,
                     "--project-root", str(root)],
                    cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
                )
                self.assertEqual(checked.returncode, 0, checked.stderr)
                self.assertEqual(json.loads(checked.stdout), {
                    "status": "pass", "stage": "execute", "plan": plan_id,
                    "requirements-covered": [], "requirements-completed": [],
                })
                self.assertEqual((requirements_path.read_bytes(), summary_path.read_bytes()),
                                 before_check)

            with self.assertRaises(completion.CompletionError):
                completion._plan_requirements(root, "08-17")

    def test_execute_reconcile_demotes_stale_generic_completion(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-completion-") as directory:
            root = Path(directory)
            make_project(root)
            requirements_path = (root / ".planning" / "workstreams" / WORKSTREAM
                                 / "REQUIREMENTS.md")
            summary_path = (root / ".planning" / "workstreams" / WORKSTREAM / "phases"
                            / "08-zip-and-bios-first-play" / "08-01-SUMMARY.md")

            result = subprocess.run(
                [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-01", "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
            )

            checkbox_rows, trace_rows = read_requirement_rows(requirements_path)
            self.assertEqual(checkbox_rows, {req: "Pending" for req in PHASE_REQUIREMENTS})
            self.assertEqual(trace_rows, {req: "Pending" for req in PHASE_REQUIREMENTS})
            summary = summary_path.read_text(encoding="utf-8")
            self.assertIn("requirements-covered: [LOAD-01, LOAD-04, DEL-07]", summary)
            self.assertIn("requirements-completed: []", summary)
            self.assertIn("status: complete", summary)
            self.assertIn("blocked private acceptance", summary)
            self.assertIn("- [x] **LOAD-02**: unrelated completed requirement",
                          requirements_path.read_text(encoding="utf-8"))
            self.assertIn("| LOAD-02 | Phase 09 | Complete |",
                          requirements_path.read_text(encoding="utf-8"))
            self.assertEqual(result.returncode, 0, result.stderr)

            requirements_after_first = requirements_path.read_bytes()
            summary_after_first = summary_path.read_bytes()
            again = subprocess.run(
                [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-01", "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertEqual(requirements_path.read_bytes(), requirements_after_first)
            self.assertEqual(summary_path.read_bytes(), summary_after_first)

    def test_check_is_read_only_and_rejects_stale_generic_completion(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-check-") as directory:
            root = Path(directory)
            make_project(root)
            requirements_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            summary_path = (root / ".planning/workstreams" / WORKSTREAM / "phases"
                            / PHASE_DIR / "08-01-SUMMARY.md")
            before = requirements_path.read_bytes(), summary_path.read_bytes()
            result = subprocess.run(
                [sys.executable, str(HELPER), "check", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-01", "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((requirements_path.read_bytes(), summary_path.read_bytes()), before)

    def test_missing_summary_requires_explicit_mode_and_is_never_fabricated(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-no-summary-") as directory:
            root = Path(directory)
            make_project(root, summary=False)
            phase = root / ".planning/workstreams" / WORKSTREAM / "phases" / PHASE_DIR
            summary_path = phase / "08-01-SUMMARY.md"
            base = [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                    "--stage", "execute", "--plan", "08-01", "--project-root", str(root)]
            refused = subprocess.run(base, cwd=PROJECT_ROOT, capture_output=True,
                                     text=True, check=False)
            self.assertNotEqual(refused.returncode, 0)
            self.assertFalse(summary_path.exists())

            allowed = subprocess.run([*base, "--allow-missing-summary"], cwd=PROJECT_ROOT,
                                     capture_output=True, text=True, check=False)
            self.assertEqual(allowed.returncode, 0, allowed.stderr)
            checked = subprocess.run(
                [sys.executable, str(HELPER), "check", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-01", "--allow-missing-summary",
                 "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertFalse(summary_path.exists())

    def test_wrong_workstream_and_unknown_plan_are_refused(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-unsafe-") as directory:
            root = Path(directory)
            make_project(root)
            base = [sys.executable, str(HELPER), "reconcile", "--stage", "execute",
                    "--plan", "08-01", "--project-root", str(root)]
            wrong_ws = subprocess.run([*base, "--ws", "another-workstream"],
                                      cwd=PROJECT_ROOT, capture_output=True, check=False)
            self.assertNotEqual(wrong_ws.returncode, 0)
            unknown_plan = subprocess.run(
                [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "09-01", "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, check=False,
            )
            self.assertNotEqual(unknown_plan.returncode, 0)
            phase = root / ".planning/workstreams" / WORKSTREAM / "phases" / PHASE_DIR
            (phase / "08-99-PLAN.md").write_text(
                "---\nphase: 08-zip-and-bios-first-play\nplan: \"99\"\n"
                "requirements: [LOAD-01]\n---\n", encoding="utf-8")
            unregistered_plan = subprocess.run(
                [sys.executable, str(HELPER), "reconcile", "--ws", WORKSTREAM,
                 "--stage", "execute", "--plan", "08-99", "--allow-missing-summary",
                 "--project-root", str(root)],
                cwd=PROJECT_ROOT, capture_output=True, check=False,
            )
            self.assertNotEqual(unregistered_plan.returncode, 0)

    @unittest.skipIf(sys.platform == "win32", "symlink creation requires extra privileges on Windows")
    def test_symlink_requirement_target_is_refused(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-symlink-") as directory:
            root = Path(directory)
            make_project(root)
            req_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            outside = root / "outside.md"
            outside.write_bytes(req_path.read_bytes())
            req_path.unlink()
            req_path.symlink_to(outside)
            with self.assertRaises(completion.CompletionError):
                completion.reconcile(root, ws=WORKSTREAM, stage="execute", plan="08-01")

    def test_atomic_replace_failure_rolls_back_the_first_document(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-atomic-") as directory:
            root = Path(directory)
            make_project(root)
            req_path = root / ".planning/workstreams" / WORKSTREAM / "REQUIREMENTS.md"
            summary_path = (root / ".planning/workstreams" / WORKSTREAM / "phases"
                            / PHASE_DIR / "08-01-SUMMARY.md")
            before = req_path.read_bytes(), summary_path.read_bytes()
            replace = completion.os.replace
            calls = 0

            def fail_second(source: str | Path, destination: str | Path) -> None:
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("injected replacement failure")
                replace(source, destination)

            with mock.patch.object(completion.os, "replace", side_effect=fail_second):
                with self.assertRaises(completion.CompletionError):
                    completion.reconcile(root, ws=WORKSTREAM, stage="execute", plan="08-01")
            self.assertGreaterEqual(calls, 3)
            self.assertEqual((req_path.read_bytes(), summary_path.read_bytes()), before)

    def test_concurrent_reconciles_serialize_and_leave_consistent_documents(self) -> None:
        with tempfile.TemporaryDirectory(prefix="phase08-concurrent-") as directory:
            root = Path(directory)
            make_project(root)
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(
                    lambda _index: completion.reconcile(
                        root, ws=WORKSTREAM, stage="execute", plan="08-01"),
                    range(4),
                ))
            self.assertTrue(all(result["status"] == "pass" for result in results))
            completion.check(root, ws=WORKSTREAM, stage="execute", plan="08-01")

    def test_current_player_receipt_promotes_only_delivery_and_preserves_summary(self) -> None:
        receipt_data = delivery._valid_receipt(manifest_schema_version=2)
        live = delivery._valid_live_observations(receipt_data)
        verified = verifier_process(receipt_data, live)
        self.assertEqual(verified.returncode, 0, verified.stderr)
        commit = receipt_data["source"]["commit"]
        with tempfile.TemporaryDirectory(prefix="phase08-shipping-") as directory:
            root = Path(directory)
            make_project(root)
            receipt = root / "receipt.json"
            receipt.write_text(json.dumps(receipt_data), encoding="utf-8")
            req_path, summary_path = planning_paths(root)
            # Other Phase 08 acceptance has its own evidence owner. Shipping
            # must neither promote pending rows nor revoke completed ones.
            original = req_path.read_text(encoding="utf-8").replace(
                "- [x] **PLAY-01**", "- [ ] **PLAY-01**").replace(
                "| PLAY-01 | Phase 08 | Complete |", "| PLAY-01 | Phase 08 | Pending |")
            req_path.write_text(with_delivery_pending(original), encoding="utf-8")
            summary_before = summary_path.read_bytes()
            command_expected = [sys.executable,
                                str(root.resolve() / "tests/consumers/test_delivery_contract.py"),
                                "--mode", "verify", "--receipt", str(receipt.resolve())]
            with mock.patch.object(completion.subprocess, "run", return_value=verified) as run:
                result = completion.reconcile(
                    root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                    delivery_receipt=receipt, source_commit=commit)
                checked = completion.check(
                    root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                    delivery_receipt=receipt, source_commit=commit)
            self.assertTrue(all(call.args[0] == command_expected for call in run.call_args_list))
            self.assertEqual(result["status"], "pass")
            self.assertEqual(checked["status"], "pass")
            self.assertEqual(req_path.read_text(encoding="utf-8"), original)
            self.assertEqual(summary_path.read_bytes(), summary_before)

    def test_historical_generic_proof_remains_valid_but_cannot_qualify_player_shipping(self) -> None:
        receipt_data = delivery._valid_receipt(manifest_schema_version=1)
        live = delivery._valid_live_observations(receipt_data)
        verified = verifier_process(receipt_data, live)
        self.assertEqual(verified.returncode, 0, verified.stderr)
        self.assertEqual(json.loads(verified.stdout)["verified_public_assets"], 5)
        self.assertFalse(any(row["name"].startswith("glueyneo-player-")
                             for row in receipt_data["release"]["manifest"]["assets"]))
        with tempfile.TemporaryDirectory(prefix="phase08-historical-") as directory:
            root = Path(directory)
            make_project(root)
            receipt = root / "receipt.json"
            receipt.write_text(json.dumps(receipt_data), encoding="utf-8")
            req_path, summary_path = planning_paths(root)
            original = req_path.read_text(encoding="utf-8")
            summary_before = summary_path.read_bytes()
            with mock.patch.object(completion.subprocess, "run", return_value=verified):
                with self.assertRaises(completion.CompletionError):
                    completion.reconcile(
                        root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                        delivery_receipt=receipt, source_commit=receipt_data["source"]["commit"])
            self.assertEqual(req_path.read_text(encoding="utf-8"), with_delivery_pending(original))
            self.assertEqual(summary_path.read_bytes(), summary_before)

    def test_shipping_rejects_historical_proof_selected_during_receipt_replacement(self) -> None:
        player_receipt = delivery._valid_receipt(manifest_schema_version=2)
        historical_receipt = delivery._valid_receipt(manifest_schema_version=1)
        historical_live = delivery._valid_live_observations(historical_receipt)
        self.assertEqual(player_receipt["source"]["commit"], historical_receipt["source"]["commit"])
        with tempfile.TemporaryDirectory(prefix="phase08-proof-binding-") as directory:
            root = Path(directory).resolve()
            make_project(root)
            receipt = root / "receipt.json"
            player_bytes = json.dumps(player_receipt).encode("utf-8")
            receipt.write_bytes(player_bytes)
            req_path, summary_path = planning_paths(root)
            original = req_path.read_text(encoding="utf-8")
            summary_before = summary_path.read_bytes()
            real_run = completion.subprocess.run

            def observe(command: list[str], **_kwargs: object) -> subprocess.CompletedProcess:
                # The real validator may inspect source closure using local
                # Git reads when this regression runs alone with cold caches.
                if command[0] == "git":
                    return real_run(command, **_kwargs)
                self.assertEqual(command[-1], str(receipt))
                # The actual generic validator reads the historical receipt.
                # Restore current bytes before returning: neither a precheck
                # nor before/after file comparison identifies its proof class.
                receipt.write_text(json.dumps(historical_receipt), encoding="utf-8")
                try:
                    selected = json.loads(receipt.read_text(encoding="utf-8"))
                    verified = verifier_process(selected, historical_live)
                    self.assertEqual(verified.returncode, 0, verified.stderr)
                    self.assertEqual(json.loads(verified.stdout)["verified_public_assets"], 5)
                finally:
                    receipt.write_bytes(player_bytes)
                return verified

            with mock.patch.object(completion.subprocess, "run", side_effect=observe) as run:
                with self.assertRaises(completion.CompletionError):
                    completion.reconcile(
                        root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                        delivery_receipt=receipt, source_commit=player_receipt["source"]["commit"])
                self.assertEqual(sum(call.args[0][0] == sys.executable
                                     for call in run.call_args_list), 1)
            self.assertEqual(receipt.read_bytes(), player_bytes)
            self.assertEqual(req_path.read_text(encoding="utf-8"), with_delivery_pending(original))
            self.assertEqual(summary_path.read_bytes(), summary_before)

    def test_failed_shipping_proof_demotes_stale_delivery_only(self) -> None:
        valid = delivery._valid_receipt(manifest_schema_version=2)
        live = delivery._valid_live_observations(valid)
        commit = valid["source"]["commit"]
        # Include actual invalid player consumers and anonymous inventories;
        # the real generic validator must reject them before guard promotion.
        no_consumer = copy.deepcopy(valid)
        item = no_consumer["platform_evidence"][0]
        item["consumer_result"].pop("player")
        item["consumer_result_sha256"] = delivery.digest(item["consumer_result"])
        item.pop("evidence_sha256")
        item["evidence_sha256"] = delivery.digest(item)
        no_download = copy.deepcopy(live)
        no_download["anonymous_asset_rows"] = [
            row for row in no_download["anonymous_asset_rows"]
            if row["name"] != "glueyneo-player-1.2.3-macos-arm64.tar.gz"]
        staged = copy.deepcopy(valid)
        staged["status"] = "staged"
        wrong_source = copy.deepcopy(valid)
        wrong_source["source"]["commit"] = "b" * 40
        cases = (
            ("missing receipt", None, None),
            ("staged", staged, None),
            ("wrong source", wrong_source, None),
            ("failed live verifier", valid, subprocess.CompletedProcess([], 1, "", "failed")),
            ("absent player consumer", no_consumer, verifier_process(no_consumer, live)),
            ("absent anonymous player download", valid, verifier_process(valid, no_download)),
            ("no anonymous assets", valid, subprocess.CompletedProcess(
                [], 0, json.dumps({"status": "pass", "source_commit": commit,
                                   "live_status": "pass", "verified_public_assets": 0}), "")),
        )
        for label, data, verified in cases:
            with self.subTest(reason=label), tempfile.TemporaryDirectory(
                    prefix="phase08-refusal-") as directory:
                root = Path(directory)
                make_project(root)
                req_path, summary_path = planning_paths(root)
                original = req_path.read_text(encoding="utf-8")
                summary_before = summary_path.read_bytes()
                receipt = root / "receipt.json"
                if data is not None:
                    receipt.write_text(json.dumps(data), encoding="utf-8")
                with mock.patch.object(completion.subprocess, "run", return_value=verified):
                    with self.assertRaises(completion.CompletionError):
                        completion.reconcile(
                            root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                            delivery_receipt=receipt, source_commit=commit)
                self.assertEqual(req_path.read_text(encoding="utf-8"), with_delivery_pending(original))
                self.assertEqual(summary_path.read_bytes(), summary_before)

    def test_shipping_check_rejects_historical_proof_without_any_writes(self) -> None:
        receipt_data = delivery._valid_receipt(manifest_schema_version=1)
        verified = verifier_process(receipt_data, delivery._valid_live_observations(receipt_data))
        self.assertEqual(verified.returncode, 0, verified.stderr)
        with tempfile.TemporaryDirectory(prefix="phase08-readonly-") as directory:
            root = Path(directory)
            make_project(root)
            # Reconcile only execute bookkeeping so that the old guard would
            # otherwise accept exactly the historical DEL-07 shipping claim.
            completion.reconcile(root, ws=WORKSTREAM, stage="execute", plan="08-01")
            req_path, _summary_path = planning_paths(root)
            req_path.write_text(req_path.read_text(encoding="utf-8").replace(
                "- [ ] **DEL-07**", "- [x] **DEL-07**").replace(
                "| DEL-07 | Phase 08 | Pending", "| DEL-07 | Phase 08 | Complete"),
                encoding="utf-8")
            receipt = root / "receipt.json"
            receipt.write_text(json.dumps(receipt_data), encoding="utf-8")
            before = {path.relative_to(root): path.read_bytes()
                      for path in root.rglob("*") if path.is_file()}
            with mock.patch.object(completion.subprocess, "run", return_value=verified), \
                    contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                status = completion.main([
                    "check", "--ws", WORKSTREAM, "--stage", "shipping", "--plan", "08-01",
                    "--delivery-receipt", str(receipt), "--source-commit", receipt_data["source"]["commit"],
                    "--project-root", str(root)])
            self.assertNotEqual(status, 0)
            self.assertEqual({path.relative_to(root): path.read_bytes()
                              for path in root.rglob("*") if path.is_file()}, before)

    def test_shipping_keeps_latest_unrelated_rows_written_during_verification(self) -> None:
        receipt_data = delivery._valid_receipt(manifest_schema_version=2)
        verified = verifier_process(receipt_data, delivery._valid_live_observations(receipt_data))
        self.assertEqual(verified.returncode, 0, verified.stderr)
        with tempfile.TemporaryDirectory(prefix="phase08-writer-") as directory:
            root = Path(directory)
            make_project(root)
            req_path, summary_path = planning_paths(root)
            summary_before = summary_path.read_bytes()
            receipt = root / "receipt.json"
            receipt.write_text(json.dumps(receipt_data), encoding="utf-8")
            expected = req_path.read_text(encoding="utf-8").replace(
                "unrelated completed requirement", "independently updated requirement")

            def observe(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess:
                # Represents a cooperating writer completing before the guard
                # acquires its metadata lock; stale pre-verifier reads lose it.
                req_path.write_text(expected, encoding="utf-8")
                return verified

            with mock.patch.object(completion.subprocess, "run", side_effect=observe):
                completion.reconcile(
                    root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                    delivery_receipt=receipt, source_commit=receipt_data["source"]["commit"])
            self.assertEqual(req_path.read_text(encoding="utf-8"), expected)
            self.assertEqual(summary_path.read_bytes(), summary_before)

    def test_shipping_failure_demotes_delivery_independently_of_execution_summary(self) -> None:
        for condition in ("missing", "malformed", "unrelated", "symlink"):
            if condition == "symlink" and sys.platform == "win32":
                continue
            for proof in ("missing", "staged"):
                with self.subTest(summary=condition, proof=proof), tempfile.TemporaryDirectory(
                        prefix="phase08-summary-failure-") as directory:
                    root = Path(directory).resolve() / "project"
                    make_project(root)
                    summary = unowned_summary(root, condition)
                    summary_before = summary.read_bytes() if summary.exists() else None
                    req_path, _summary = planning_paths(root)
                    original = req_path.read_text(encoding="utf-8")
                    receipt = root / "receipt.json"
                    if proof == "staged":
                        receipt.write_text(json.dumps({"status": "staged", "source": {
                            "commit": "a" * 40}}), encoding="utf-8")
                    with mock.patch.object(completion.subprocess, "run") as run:
                        with self.assertRaises(completion.CompletionError) as refused:
                            completion.reconcile(
                                root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                                delivery_receipt=receipt, source_commit="a" * 40)
                        run.assert_not_called()
                    self.assertEqual(req_path.read_text(encoding="utf-8"),
                                     with_delivery_pending(original))
                    self.assertIn("delivery receipt", str(refused.exception))
                    self.assertEqual(summary.read_bytes() if summary.exists() else None,
                                     summary_before)
                    self.assertEqual(summary.is_symlink(), condition == "symlink")

    def test_shipping_success_and_check_ignore_unowned_execution_summary(self) -> None:
        receipt_data = delivery._valid_receipt(manifest_schema_version=2)
        verified = verifier_process(receipt_data, delivery._valid_live_observations(receipt_data))
        self.assertEqual(verified.returncode, 0, verified.stderr)
        for condition in ("missing", "malformed", "unrelated", "symlink"):
            if condition == "symlink" and sys.platform == "win32":
                continue
            with self.subTest(summary=condition), tempfile.TemporaryDirectory(
                    prefix="phase08-summary-success-") as directory:
                root = Path(directory).resolve() / "project"
                make_project(root)
                summary = unowned_summary(root, condition)
                summary_before = summary.read_bytes() if summary.exists() else None
                req_path, _summary = planning_paths(root)
                original = req_path.read_text(encoding="utf-8")
                req_path.write_text(with_delivery_pending(original), encoding="utf-8")
                receipt = root / "receipt.json"
                receipt.write_text(json.dumps(receipt_data), encoding="utf-8")
                with mock.patch.object(completion.subprocess, "run", return_value=verified):
                    result = completion.reconcile(
                        root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                        delivery_receipt=receipt, source_commit=receipt_data["source"]["commit"])
                    before_check = {path.relative_to(directory): path.read_bytes()
                                    for path in Path(directory).rglob("*") if path.is_file()}
                    checked = completion.check(
                        root, ws=WORKSTREAM, stage="shipping", plan="08-01",
                        delivery_receipt=receipt, source_commit=receipt_data["source"]["commit"])
                self.assertEqual(result["status"], "pass")
                self.assertEqual(checked["status"], "pass")
                self.assertEqual(req_path.read_text(encoding="utf-8"), original)
                self.assertEqual(summary.read_bytes() if summary.exists() else None, summary_before)
                self.assertEqual(summary.is_symlink(), condition == "symlink")
                self.assertEqual({path.relative_to(directory): path.read_bytes()
                                  for path in Path(directory).rglob("*") if path.is_file()}, before_check)

    @unittest.skipIf(sys.platform == "win32", "symlink creation requires extra privileges on Windows")
    def test_shipping_refuses_unsafe_layout_before_changing_any_documents(self) -> None:
        for unsafe in ("wrong workstream", "unknown plan", "symlink requirements",
                       "symlink plan", "escaping phase directory"):
            with self.subTest(layout=unsafe), tempfile.TemporaryDirectory(
                    prefix="phase08-layout-") as directory:
                root = Path(directory) / "project"
                make_project(root)
                req_path, summary_path = planning_paths(root)
                outside = Path(directory) / "outside"
                outside.mkdir()
                ws, plan = WORKSTREAM, "08-01"
                if unsafe == "wrong workstream":
                    ws = "another-workstream"
                elif unsafe == "unknown plan":
                    plan = "08-99"
                elif unsafe in {"symlink requirements", "symlink plan"}:
                    path = (req_path if unsafe == "symlink requirements"
                            else summary_path.with_name("08-01-PLAN.md"))
                    target = outside / path.name
                    target.write_bytes(path.read_bytes())
                    path.unlink()
                    path.symlink_to(target)
                else:
                    phase = summary_path.parent
                    moved = outside / PHASE_DIR
                    phase.rename(moved)
                    phase.symlink_to(moved, target_is_directory=True)
                before = {path.relative_to(directory): path.read_bytes()
                          for path in Path(directory).rglob("*") if path.is_file()}
                with mock.patch.object(completion.subprocess, "run") as run:
                    with self.assertRaises(completion.CompletionError):
                        completion.reconcile(
                            root, ws=ws, stage="shipping", plan=plan,
                            delivery_receipt=root / "missing.json", source_commit="a" * 40)
                    run.assert_not_called()
                self.assertEqual({path.relative_to(directory): path.read_bytes()
                                  for path in Path(directory).rglob("*") if path.is_file()}, before)


if __name__ == "__main__":
    unittest.main()
