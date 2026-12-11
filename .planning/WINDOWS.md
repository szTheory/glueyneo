---
schema_version: 1
open_count: 13
waived_count: 2
fixed_count: 14
total_count: 29
last_updated: 2026-12-11T19:59:36.075Z
---

# Broken Windows Ledger

> Cross-phase defect register. With `workflow.windows_enforce` enabled, `/gsd-ship` blocks while `open_count > 0`.
> Waive with `gsd-tools windows waive <id> "<reason>"` (reason required).
> Mark fixed with `gsd-tools windows fixed <id>`.

| id | phase | kind | file | line | description | status | reason | recorded_at | resolved_at |
|----|-------|------|------|------|-------------|--------|--------|-------------|-------------|
| 1 | 01 | unrun-verify | .planning/phases/01-cpu-acceptance-experiment/01-01-PLAN.md |  | Task 1 guest/control CTests and Task 2 closure/budget controls remain unrun because the adapted backend does not compile. | fixed |  | 2026-10-01T16:32:36.895Z | 2026-10-01T17:35:10.918Z |
| 2 | 01 | unmet-truth | experiments/cpu/cpu_adapter.c | 63 | CPU experiment does not compile: CPU_STOPPED macro collision and generated immediate OPER_I calls omit context; source adaptation halted after three correction attempts. | fixed |  | 2026-10-01T16:33:14.447Z | 2026-10-01T17:35:11.098Z |
| 3 | 01 | todo | third_party/musashi/m68kmake.c | 53 | Retained upstream TODOs and incomplete later-model instructions/timings are not qualified; compiled 68000 closure and semantic review remain pending. | waived | Later-model instructions and timings remain outside the bounded private 68000 experiment and are explicitly unsupported. The compiled 68000 closure and independent semantic review are complete; this records the retained upstream TODOs as an intentional scope deferral. | 2026-10-01T16:33:14.562Z | 2026-10-01T21:07:56.583Z |
| 4 | 01 | deviation | experiments/cpu/evidence/plan-01-02/irq-fault-counterexample.json |  | Odd IRQ stack host crash repaired within final adaptation attempt; regression and clean sanitizer evidence retained | fixed |  | 2026-10-01T18:01:10.588Z | 2026-10-01T18:01:36.109Z |
| 5 | 01 | deviation | experiments/cpu/evidence/plan-01-02/sanitizer-counterexample.json |  | UBSan test-bus pointer arithmetic repaired; fatal diagnostics enabled and affected lanes rerun clean | fixed |  | 2026-10-01T18:01:36.231Z | 2026-10-01T18:01:36.386Z |
| 6 | 01 | deviation | experiments/cpu/evidence/plan-01-03/reset-counterexamples.md |  | Reset debt, stale NMI and BSD address-error boundary counterexamples repaired within the final frozen attempt | fixed |  | 2026-10-01T18:25:33.135Z | 2026-10-01T18:25:33.314Z |
| 7 | 01 | deviation | experiments/cpu/evidence/plan-01-03/state-review-counterexamples.md |  | Inconsistent reset records and zero-request counter guard repaired with atomicity and no-op regressions | fixed |  | 2026-10-01T18:25:33.491Z | 2026-10-01T18:25:33.655Z |
| 8 | 01 | unmet-truth | experiments/owned_cpu/CONTRACT.md | 61 | F14-03: frozen ILLEGAL next-PC contract conflicts with implemented and tested fault-PC frame; user-directed canonical reconciliation required | open |  | 2026-10-03T01:37:56.782Z |  |
| 9 | 04 | deviation | CMakeLists.txt |  | Installed Libretro core was missing for clean frontend qualification; install rule added under lib/libretro and static/shared installs verified. | fixed |  | 2026-10-07T22:07:35.122Z | 2026-10-07T22:07:43.989Z |
| 10 | 04 | deviation | README.md |  | Clean package checks exposed README links to removed flat-mode planning paths; updated links to active workstream documents. | fixed |  | 2026-10-07T22:07:35.229Z | 2026-10-07T22:07:44.128Z |
| 11 | 04 | deviation | .planning/workstreams/first-playable-game/phases/04-public-playable-tracer/04-12-SUMMARY.md |  | Requirement completion retains HOST-02 and QUAL-03 pending under the explicit frontend claim boundary. | open |  | 2026-10-08T11:51:10.577Z |  |
| 12 | 05 | unrun-verify | .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-34-PLAN.md | 202 | The C48 audit and full Task3/Task4 gate-and-finish verification remained unrun because synthetic append verification deterministically blocks audit, finish, and C49 readiness; no C48 or C49 reservation or call occurred. | waived | User-directed retirement of the former Phase05 development-run permission workflow on 2026-10-16. Its unrun audit remains historical evidence; this obsolete protocol task is no longer active. Current development follows .planning/workstreams/first-playable-game/DEVELOPMENT.md. No emulator fix, acceptance or security risk waiver is claimed. | 2026-10-16T04:05:34.081Z | 2026-10-16T23:54:59.254Z |
| 13 | 05 | unrun-verify | tests/owned_cpu/test_semantics.c | 2446 | Plan 05-02 task 2 full verification remains open; the synthetic MOVEA address-error control targets the wrong vector-table offset. | open |  | 2026-10-19T00:46:38.933Z |  |
| 14 | 07 | lint-warning | third_party/ymfm/src/ymfm.h | 527 | 16 pre-existing unused-parameter warnings in vendored ymfm during sdk-debug rights-check build; build and checker passed. | open |  | 2026-10-23T23:28:12.884Z |  |
| 15 | 04 | unrun-verify | CMakeLists.txt |  | planning_security_register_consistency was not registered because .planning/workstreams/first-playable-game is absent. | open |  | 2026-10-25T23:09:35.626Z |  |
| 16 | 04 | deviation | docs/state-z80-inventory.md | 23 | Pinned decoder step labels are contiguous 0..1708; validator rejects out-of-domain steps and source-derived cross-field violations because no interior holes exist. | fixed |  | 2026-10-25T23:36:46.988Z | 2026-10-25T23:36:49.734Z |
| 17 | 04 | deviation | tests/sdk/state_controls.py |  | Added dedicated exact-signature supervisor for state omission controls. | open |  | 2026-10-26T01:37:46.281Z |  |
| 18 | 04 | deviation | src/instance.c |  | Z80 staged OOM was reported as invalid media; restore now preserves the OOM status. | fixed |  | 2026-10-26T02:50:48.006Z | 2026-10-26T02:50:49.735Z |
| 19 | 04 | deviation | tests/chips/check_ym2610.py |  | YMFM test-source digest pins lagged test instrumentation; refreshed hashes and rights provenance. | fixed |  | 2026-10-26T02:50:51.846Z | 2026-10-26T02:50:54.109Z |
| 20 | 04 | deviation | tests/fuzz/state_mutation.c |  | State witness assertions printed raw retained RAM pointers; they now log boolean equality only. | fixed |  | 2026-10-26T02:50:56.211Z | 2026-10-26T02:50:58.163Z |
| 21 | 04 | deviation | CMakeLists.txt |  | Release MVS test targets undefine NDEBUG so assertions remain active and strict Release builds pass. | fixed |  | 2026-10-26T03:31:26.952Z | 2026-10-26T03:31:40.572Z |
| 22 | 05 | todo | src/instance.c | 956 | RTC serial interrupt-output commands 12–14 remain unsupported; the comment cites an upstream TODO. This pre-existing hardware gap is outside Plan 05-02 save ownership scope and does not prevent this plan’s goal. | open |  | 2026-10-26T23:33:58.392Z |  |
| 23 | 08 | deviation | tests/workflow/test_phase08_prohibitions.py | 409 | Task 2 added an explicit target-existence assertion so missing adapters fail as named RED evidence instead of read_text setup errors. | fixed |  | 2026-10-31T16:11:02.843Z | 2026-10-31T16:11:14.470Z |
| 24 | 09 | unrun-verify | tools/mvs/qualify_local_lb2.py |  | Policies strict validator and the five final no-launch re-validators did not run: SRAM restore-history actual failed at audio-frames (inconsistent chip frame record) on the seed-path audio-frame sequence restart; preserved at 6e245e30. | open |  | 2026-12-11T18:38:48.254Z |  |
| 25 | 09 | unrun-verify | tests/libretro/retroarch_smoke.py |  | Policies strict validator and the five final no-launch re-validators did not run at 23d9ad5e: SRAM restore-history actual failed at audio-frames (inconsistent chip frame record). The 93cdb60e current-epoch rebind requires reset==1, but the real post-reset seed row carries reset=0 after [Core] Réinitialisation; the restart is therefore not detected. Preserved. | open |  | 2026-12-11T18:56:29.467Z |  |
| 26 | 09 | unrun-verify | tools/mvs/qualify_local_lb2.py |  | Policies strict validator and the five final no-launch re-validators did not run at 5a1290eb: continuation failed at observations after 63.686 s in the fixed 2-second per-step FRAMEADVANCE wait (target 3425, complete 3424; exporter log contiguous 1..3424 with no reset; process alive). Preserved. | open |  | 2026-12-11T19:14:15.229Z |  |
| 27 | 09 | unmet-truth | tests/libretro/retroarch_smoke.py |  | Continuation actual at 5a1290eb failed at observations: the fixed 2-second per-step FRAMEADVANCE waiter observed 3424 of 3425 rows while the exporter process stayed alive; the exporter log has contiguous sequences 1..3424 and no reset. The 72c47332 sequence-reset repair remains unvalidated by an actual policy run. Preserved. | open |  | 2026-12-11T19:14:21.343Z |  |
| 28 | 09 | unrun-verify | tools/mvs/qualify_local_lb2.py |  | At 1fb03578 the policies actual passed the sequence-reset audio-frames stage but failed at continuation-witness; the policies strict validator and the five final no-launch validators did not run. Preserved. | open |  | 2026-12-11T19:59:36.010Z |  |
| 29 | 09 | unmet-truth | tests/libretro/retroarch_smoke.py |  | At 1fb03578 the restore-history policy importer startup-history native local-export with initial SRAM returned non-zero: capture-boundary-has-full-raw-frame observed=0 (0 cycles, 0 video, 0 audio, state_bytes 0), so the independent reset-prefix result was missing. Continuation actual and its strict validator passed. Preserved. | open |  | 2026-12-11T19:59:36.075Z |  |

````json
[
  {
    "id": 1,
    "kind": "unrun-verify",
    "phase": "01",
    "file": ".planning/phases/01-cpu-acceptance-experiment/01-01-PLAN.md",
    "line": null,
    "description": "Task 1 guest/control CTests and Task 2 closure/budget controls remain unrun because the adapted backend does not compile.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-01T16:32:36.895Z",
    "resolved_at": "2026-10-01T17:35:10.918Z",
    "milestone": "v0.1"
  },
  {
    "id": 2,
    "kind": "unmet-truth",
    "phase": "01",
    "file": "experiments/cpu/cpu_adapter.c",
    "line": 63,
    "description": "CPU experiment does not compile: CPU_STOPPED macro collision and generated immediate OPER_I calls omit context; source adaptation halted after three correction attempts.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-01T16:33:14.447Z",
    "resolved_at": "2026-10-01T17:35:11.098Z",
    "milestone": "v0.1"
  },
  {
    "id": 3,
    "kind": "todo",
    "phase": "01",
    "file": "third_party/musashi/m68kmake.c",
    "line": 53,
    "description": "Retained upstream TODOs and incomplete later-model instructions/timings are not qualified; compiled 68000 closure and semantic review remain pending.",
    "status": "waived",
    "reason": "Later-model instructions and timings remain outside the bounded private 68000 experiment and are explicitly unsupported. The compiled 68000 closure and independent semantic review are complete; this records the retained upstream TODOs as an intentional scope deferral.",
    "recorded_at": "2026-10-01T16:33:14.562Z",
    "resolved_at": "2026-10-01T21:07:56.583Z",
    "milestone": "v0.1"
  },
  {
    "id": 4,
    "kind": "deviation",
    "phase": "01",
    "file": "experiments/cpu/evidence/plan-01-02/irq-fault-counterexample.json",
    "line": null,
    "description": "Odd IRQ stack host crash repaired within final adaptation attempt; regression and clean sanitizer evidence retained",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-01T18:01:10.588Z",
    "resolved_at": "2026-10-01T18:01:36.109Z",
    "milestone": "v0.1"
  },
  {
    "id": 5,
    "kind": "deviation",
    "phase": "01",
    "file": "experiments/cpu/evidence/plan-01-02/sanitizer-counterexample.json",
    "line": null,
    "description": "UBSan test-bus pointer arithmetic repaired; fatal diagnostics enabled and affected lanes rerun clean",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-01T18:01:36.231Z",
    "resolved_at": "2026-10-01T18:01:36.386Z",
    "milestone": "v0.1"
  },
  {
    "id": 6,
    "kind": "deviation",
    "phase": "01",
    "file": "experiments/cpu/evidence/plan-01-03/reset-counterexamples.md",
    "line": null,
    "description": "Reset debt, stale NMI and BSD address-error boundary counterexamples repaired within the final frozen attempt",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-01T18:25:33.135Z",
    "resolved_at": "2026-10-01T18:25:33.314Z",
    "milestone": "v0.1"
  },
  {
    "id": 7,
    "kind": "deviation",
    "phase": "01",
    "file": "experiments/cpu/evidence/plan-01-03/state-review-counterexamples.md",
    "line": null,
    "description": "Inconsistent reset records and zero-request counter guard repaired with atomicity and no-op regressions",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-01T18:25:33.491Z",
    "resolved_at": "2026-10-01T18:25:33.655Z",
    "milestone": "v0.1"
  },
  {
    "id": 8,
    "kind": "unmet-truth",
    "phase": "01",
    "file": "experiments/owned_cpu/CONTRACT.md",
    "line": 61,
    "description": "F14-03: frozen ILLEGAL next-PC contract conflicts with implemented and tested fault-PC frame; user-directed canonical reconciliation required",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-10-03T01:37:56.782Z",
    "resolved_at": null,
    "milestone": "v0.1"
  },
  {
    "id": 9,
    "kind": "deviation",
    "phase": "04",
    "file": "CMakeLists.txt",
    "line": null,
    "description": "Installed Libretro core was missing for clean frontend qualification; install rule added under lib/libretro and static/shared installs verified.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-07T22:07:35.122Z",
    "resolved_at": "2026-10-07T22:07:43.989Z",
    "milestone": null
  },
  {
    "id": 10,
    "kind": "deviation",
    "phase": "04",
    "file": "README.md",
    "line": null,
    "description": "Clean package checks exposed README links to removed flat-mode planning paths; updated links to active workstream documents.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-07T22:07:35.229Z",
    "resolved_at": "2026-10-07T22:07:44.128Z",
    "milestone": null
  },
  {
    "id": 11,
    "kind": "deviation",
    "phase": "04",
    "file": ".planning/workstreams/first-playable-game/phases/04-public-playable-tracer/04-12-SUMMARY.md",
    "line": null,
    "description": "Requirement completion retains HOST-02 and QUAL-03 pending under the explicit frontend claim boundary.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-10-08T11:51:10.577Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 12,
    "kind": "unrun-verify",
    "phase": "05",
    "file": ".planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-34-PLAN.md",
    "line": 202,
    "description": "The C48 audit and full Task3/Task4 gate-and-finish verification remained unrun because synthetic append verification deterministically blocks audit, finish, and C49 readiness; no C48 or C49 reservation or call occurred.",
    "status": "waived",
    "reason": "User-directed retirement of the former Phase05 development-run permission workflow on 2026-10-16. Its unrun audit remains historical evidence; this obsolete protocol task is no longer active. Current development follows .planning/workstreams/first-playable-game/DEVELOPMENT.md. No emulator fix, acceptance or security risk waiver is claimed.",
    "recorded_at": "2026-10-16T04:05:34.081Z",
    "resolved_at": "2026-10-16T23:54:59.254Z",
    "milestone": null
  },
  {
    "id": 13,
    "kind": "unrun-verify",
    "phase": "05",
    "file": "tests/owned_cpu/test_semantics.c",
    "line": 2446,
    "description": "Plan 05-02 task 2 full verification remains open; the synthetic MOVEA address-error control targets the wrong vector-table offset.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-10-19T00:46:38.933Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 14,
    "kind": "lint-warning",
    "phase": "07",
    "file": "third_party/ymfm/src/ymfm.h",
    "line": 527,
    "description": "16 pre-existing unused-parameter warnings in vendored ymfm during sdk-debug rights-check build; build and checker passed.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-10-23T23:28:12.884Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 15,
    "kind": "unrun-verify",
    "phase": "04",
    "file": "CMakeLists.txt",
    "line": null,
    "description": "planning_security_register_consistency was not registered because .planning/workstreams/first-playable-game is absent.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-10-25T23:09:35.626Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 16,
    "kind": "deviation",
    "phase": "04",
    "file": "docs/state-z80-inventory.md",
    "line": 23,
    "description": "Pinned decoder step labels are contiguous 0..1708; validator rejects out-of-domain steps and source-derived cross-field violations because no interior holes exist.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-25T23:36:46.988Z",
    "resolved_at": "2026-10-25T23:36:49.734Z",
    "milestone": null
  },
  {
    "id": 17,
    "kind": "deviation",
    "phase": "04",
    "file": "tests/sdk/state_controls.py",
    "line": null,
    "description": "Added dedicated exact-signature supervisor for state omission controls.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-10-26T01:37:46.281Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 18,
    "kind": "deviation",
    "phase": "04",
    "file": "src/instance.c",
    "line": null,
    "description": "Z80 staged OOM was reported as invalid media; restore now preserves the OOM status.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-26T02:50:48.006Z",
    "resolved_at": "2026-10-26T02:50:49.735Z",
    "milestone": null
  },
  {
    "id": 19,
    "kind": "deviation",
    "phase": "04",
    "file": "tests/chips/check_ym2610.py",
    "line": null,
    "description": "YMFM test-source digest pins lagged test instrumentation; refreshed hashes and rights provenance.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-26T02:50:51.846Z",
    "resolved_at": "2026-10-26T02:50:54.109Z",
    "milestone": null
  },
  {
    "id": 20,
    "kind": "deviation",
    "phase": "04",
    "file": "tests/fuzz/state_mutation.c",
    "line": null,
    "description": "State witness assertions printed raw retained RAM pointers; they now log boolean equality only.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-26T02:50:56.211Z",
    "resolved_at": "2026-10-26T02:50:58.163Z",
    "milestone": null
  },
  {
    "id": 21,
    "kind": "deviation",
    "phase": "04",
    "file": "CMakeLists.txt",
    "line": null,
    "description": "Release MVS test targets undefine NDEBUG so assertions remain active and strict Release builds pass.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-26T03:31:26.952Z",
    "resolved_at": "2026-10-26T03:31:40.572Z",
    "milestone": null
  },
  {
    "id": 22,
    "kind": "todo",
    "phase": "05",
    "file": "src/instance.c",
    "line": 956,
    "description": "RTC serial interrupt-output commands 12–14 remain unsupported; the comment cites an upstream TODO. This pre-existing hardware gap is outside Plan 05-02 save ownership scope and does not prevent this plan’s goal.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-10-26T23:33:58.392Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 23,
    "kind": "deviation",
    "phase": "08",
    "file": "tests/workflow/test_phase08_prohibitions.py",
    "line": 409,
    "description": "Task 2 added an explicit target-existence assertion so missing adapters fail as named RED evidence instead of read_text setup errors.",
    "status": "fixed",
    "reason": "",
    "recorded_at": "2026-10-31T16:11:02.843Z",
    "resolved_at": "2026-10-31T16:11:14.470Z",
    "milestone": null
  },
  {
    "id": 24,
    "kind": "unrun-verify",
    "phase": "09",
    "file": "tools/mvs/qualify_local_lb2.py",
    "line": null,
    "description": "Policies strict validator and the five final no-launch re-validators did not run: SRAM restore-history actual failed at audio-frames (inconsistent chip frame record) on the seed-path audio-frame sequence restart; preserved at 6e245e30.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-11T18:38:48.254Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 25,
    "kind": "unrun-verify",
    "phase": "09",
    "file": "tests/libretro/retroarch_smoke.py",
    "line": null,
    "description": "Policies strict validator and the five final no-launch re-validators did not run at 23d9ad5e: SRAM restore-history actual failed at audio-frames (inconsistent chip frame record). The 93cdb60e current-epoch rebind requires reset==1, but the real post-reset seed row carries reset=0 after [Core] Réinitialisation; the restart is therefore not detected. Preserved.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-11T18:56:29.467Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 26,
    "kind": "unrun-verify",
    "phase": "09",
    "file": "tools/mvs/qualify_local_lb2.py",
    "line": null,
    "description": "Policies strict validator and the five final no-launch re-validators did not run at 5a1290eb: continuation failed at observations after 63.686 s in the fixed 2-second per-step FRAMEADVANCE wait (target 3425, complete 3424; exporter log contiguous 1..3424 with no reset; process alive). Preserved.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-11T19:14:15.229Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 27,
    "kind": "unmet-truth",
    "phase": "09",
    "file": "tests/libretro/retroarch_smoke.py",
    "line": null,
    "description": "Continuation actual at 5a1290eb failed at observations: the fixed 2-second per-step FRAMEADVANCE waiter observed 3424 of 3425 rows while the exporter process stayed alive; the exporter log has contiguous sequences 1..3424 and no reset. The 72c47332 sequence-reset repair remains unvalidated by an actual policy run. Preserved.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-11T19:14:21.343Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 28,
    "kind": "unrun-verify",
    "phase": "09",
    "file": "tools/mvs/qualify_local_lb2.py",
    "line": null,
    "description": "At 1fb03578 the policies actual passed the sequence-reset audio-frames stage but failed at continuation-witness; the policies strict validator and the five final no-launch validators did not run. Preserved.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-11T19:59:36.010Z",
    "resolved_at": null,
    "milestone": null
  },
  {
    "id": 29,
    "kind": "unmet-truth",
    "phase": "09",
    "file": "tests/libretro/retroarch_smoke.py",
    "line": null,
    "description": "At 1fb03578 the restore-history policy importer startup-history native local-export with initial SRAM returned non-zero: capture-boundary-has-full-raw-frame observed=0 (0 cycles, 0 video, 0 audio, state_bytes 0), so the independent reset-prefix result was missing. Continuation actual and its strict validator passed. Preserved.",
    "status": "open",
    "reason": "",
    "recorded_at": "2026-12-11T19:59:36.075Z",
    "resolved_at": null,
    "milestone": null
  }
]
````
