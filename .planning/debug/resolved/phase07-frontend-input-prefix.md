---
status: resolved
trigger: "Phase07 Plan05 deterministic frontend input history --ws first-playable-game"
created: 2026-10-24
updated: 2026-10-24
---

## Current Focus

hypothesis: Confirmed: host-timed menu changes plus variable frontend scheduling produce unequal sampled prefixes; origin-only comparison cannot detect them.
test: Completed retained-pair reproduction, producer boundaries, exact pre-fix function revert/reconfirm, affected CTests, independent review and bounded original-fixture frontend probes.
expecting: The repaired acquisition reuses one normal/action input history, rejects all unintended sampled differences and retains exact common-music PCM equality.
next_action: Pause at the debug boundary; resume `$gsd-execute-phase 07 --ws first-playable-game` only on user continuation. Establish desktop availability before actual selected-media controls; keep Plan05, Plan07 and phase requirements pending until their own evidence passes.

reasoning_checkpoint:
  hypothesis: Host-observed menu checkpoints cannot schedule two independent boots on identical guest frames because posting occurs after host log drainage and focus checks.
  confirming_evidence:
    - Retained normal action/control have different first non-neutral sampled transitions despite equal active origins.
    - The producer posts each menu transition after wait_for_video, rather than specifying its sampled frame.
  falsification_test: Reconstruct complete sampled histories and show equality through first firing sample; or a frame-indexed replay yields differing sampled masks.
  fix_rationale: Use the acquired action's full sampled history as the input-only replay for subsequent controls, with exactly the intended fire interval omitted for the omission branch, and reject actual sampled mismatches before PCM comparison.
  blind_spots: Original query-fixture null-driver replay is proved, including the complete retained input histories; selected-game Cocoa/device controls remain pending and require desktop availability in resumed execute07.
  candidate_causes:
    - code: host checkpoint-to-key latency moves guest input edges.
    - environment: frontend scheduling and focus latency vary between boots.
    - data: matching active origins hide unequal prior menu histories.
  and_gate: yes; host-driven input posting combined with variable host/frontend scheduling causes the unequal history, and origin-only validation failed to reject it early.
bug_class: Heisenbug-Mandelbug

## Symptoms

expected: Actual pinned RetroArch action/control runs share identical sampled boot/menu input history and common music, then branch only at the intentional fire omission.
actual: Both runs reach the same active origin and aligned music frame/sample boundaries, but earlier menu input transitions land on different guest frames and the complete music PCM differs.
errors: Maintained audio-control invocation exits1 after two windows. Original control parsing also exposed a stale clock bound; that separate defect is repaired at77b40d33. Saved-data common-music outcome remains unknown, not pass.
timeline: First actual paired audio-control acquisition on2026-10-24; public/native sound and the individual actual action recorder/route/PCM replay already pass their bounded claims. No actual paired common-history frontend qualification has passed.
reproduction: Use the two newest retained frontend-audio-trace reports selected explicitly by build/private-plan-evidence/07-05-controls-latest-report.txt and the adjacent preceding normal/action report. Original ignored diagnostic is build/private-plan-evidence/07-05-retained-control-diagnosis.json. Reproduce with no GUI, playback or new acceptance receipt.

## Evidence

- timestamp: 2026-10-24
  checked: Maintained --frontend-audio-controls-only run and saved action/control histories.
  found: Action passes recorder, active route, complete PCM/RGB replay and chip/input/clock binding. Control completed recording but first failed the stale131-clock parser. After source-derived bound repair, saved music windows are valid and aligned with equal frame sample counts, but PCM differs and pre-fire input histories differ at the first non-neutral transition. Active origins match.
  implication: Preserve the failed acquisition; fix deterministic acquisition rather than fit offsets or weaken exact common-history equality.

- timestamp: 2026-10-24
  checked: Current CPU bound repair77b40d33 and its independent source audit.
  found: Current immediate DIVS can take160 clocks, giving159 atomic excess and still812 PCM capacity. CPU semantics,155 smoke tests (one existing skip), affected3/3 integration, frame alignment, inventory and documentation gates pass. No runtime timing or sound criterion changed.
  implication: Do not redo the completed analytical repair or use its earlier failure to excuse missing input-prefix equality.

- timestamp: 2026-10-24
  checked: Actual pinned executable --help and upstream RetroArch1.22.2 CLI/input replay source.
  found: --play-replay, --record-replay, --max-frames and --eof-exit are present. Legacy replay supports per-query input with a declared initial-state size. Actual compatible input-only operation with this core remains unproved.
  implication: Prefer evaluating existing bounded input replay before a new subsystem; no replay/savestate compatibility claim follows from CLI support.

- timestamp: 2026-10-24
  checked: Explicit saved action report and control report selected by the retained pointer, without executing the guest.
  found: First coin sample differs by one guest frame while active origins match. The new complete-prefix and fire-only branch validator rejects the original pair.
  implication: The producer must reuse actual sampled history; matching active origins and aligned PCM windows cannot substitute for it.

- timestamp: 2026-10-24
  checked: Official RetroArch v1.22.2 input replay source and bounded original-fixture null-driver experiments.
  found: Raw version0 candidate fails with an invalid replay token. BSV1 keyed events with zero state are accepted. Ordinary null Cocoa does not self-wake for multiple frames; the original query fixture's test-only documented fast-forward override supplies that wakeup without modifying Glueyneo or adding a driver. Cocoa processes the CLI replay task after its first iteration; replay record1 supplies guest frame2. The producer therefore requires one neutral bootstrap frame and omits precisely that frame from wire records, with no offset search.
  implication: Keep failed probes and distinguish transport proof from selected-game/device qualification.

- timestamp: 2026-10-24
  checked: Current producer in the pinned app with original query fixture, null drivers and isolated output destinations.
  found: Both complete retained 4500-frame input histories match every one of16 queried joypad IDs; the boot/menu prefix is equal and only the intended firing interval differs. L3 changes diagnostics only; other unused IDs remain neutral. No state deserialization occurs. Both branches exit0. Separate actual Glueyneo public-adapter callback proof covers12 frames, exact prefix, intended RIGHT input and release continuation.
  implication: The bounded input transport is proved headlessly. Actual selected-media renderer/audio-device integration and exact game common-music PCM remain pending; no frontend acceptance receipt was created.

- timestamp: 2026-10-24
  checked: Independent repair review and function-level revert/reconfirm against exact pre-fix source.
  found: Review caught and then cleared bootstrap alignment and missing positive-suite registration. Reviewer reran producer and compiled callback regressions and checked proof identities. Restoring the exact pre-fix matrix function makes the new regression fail; restoring the fixed function passes. The affected positive integration also exposed an existing old132-excess rejection fixture left behind the prior159-bound repair; its intended overbound negative now uses160 excess, with no runtime or criterion change.
  implication: Keep this test repair and the failed integration result; finish affected checks before committing.

## Constraints

- This is the authorized debug step, find-and-fix; pause before resuming execute07 or any other named workflow.
- Begin with PROJECT.md and active workstream STATE/REQUIREMENTS/ROADMAP, DEVELOPMENT.md and METHODOLOGY.md. The current Plan05 checkpoint owns recovery; earlier routing is historical.
- Keep runtime timing, frozen signal thresholds, contracts, private rights boundaries and exact common-music criteria. No public snapshot API, new frontend, driver/dependency, virtual display/audio capture or general replay framework is selected.
- Default headless; no fresh foreground availability has been granted for this debug. Explain exact value/window count/duration and establish desktop availability before any foreground acquisition. Never silently fall back from headless to GUI.
- Keep each native execution bounded, task-owned processes clean and private inputs/captures/derived outputs ignored. Other repositories are read-only.
- Preserve unrelated dirty config/preparation and Phase06 handoff files. Use the supplied root guard before edits/commits and public noreply identity. No publication of this branch's unsanitized historical commits.

## Eliminated

- hypothesis: Matching active-origin frame numbers establish common guest history.
  evidence: Saved sampled histories diverge before fire even with the same active origin.

## Resolution

root_cause: Host-observed checkpoint-to-key posting plus variable frontend scheduling moves menu edges between guest frames; equal active origins did not establish a common sampled prefix.
fix: Reuse normal/action's complete sampled history through bounded zero-state pinned BSV1 playback for subsequent controls, omit only intended fire input for the omission branch, and reject every actual sampled-mask mismatch before PCM slicing. Commit50bfdc45.
oracle_type: specified and metamorphic
verification:
  target_test: { result: pass, evidence: producer boundary and complete-prefix/fire-only mutation regressions }
  mutation_check: { result: skipped, reason_if_skipped: no Stryker configured for this Python harness; explicit boundary mutations are covered by regression tests }
  no_op_deletion: { result: pass, deletion_justified_by_rca: true, evidence: host input remains for first action; subsequent controls use bounded existing frontend playback; exact PCM criteria unchanged }
  adjacent_tests: { result: pass, suites_run: [qualification_runner, qualification_frontend_smoke, qualification_frontend_replay, mvs_import_contract, documentation_gate] }
  revert_and_reconfirm: { result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, evidence: exact pre-fix matrix function restores regression failure; fixed function passes }
  guardrail_verdict: accepted
  original_fixture_frontend_transport: pass;4500 frames per branch, every16 queried joypad IDs exact, common prefix and intended-only fire difference, zero state deserialization
  actual_public_adapter_callbacks: pass;12 frames with exact common prefix, intended RIGHT branch and release continuation
  selected_game_frontend_device_controls: pending;no new selected-media window, device observation, common-music receipt or acceptance claim
  initial_affected_integration: failed;existing old132-excess negative retained, corrected to160 excess under the already-established159 bound
  final_affected_checks: qualification_runner158.42s,frontend_smoke10.93s,frontend_replay0.52s,mvs_import_contract16.98s;all pass;documentation gate passes
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, tests/libretro/test_frontend_replay.py, tools/mvs/qualify_local_boot.py, tests/mvs/test_mvs_qualification.py]
investigation_cycles: 2
fix_cycles: 2
prevention: why not caught: existing individual callback replay admitted independently sampled host histories without a pair-wide prefix/branch gate; guard: complete sampled-history comparison, keyed replay bounds/bootstrap tests and registered positive integration regression.

## Specialist Review

Independent Python/harness source review found and cleared the bootstrap mapping
and positive-suite registration findings. Re-review reports no remaining blocker,
independently reruns producer and compiled callback regressions, and verifies proof
identities. Original-fixture null-driver results explicitly leave selected-media
Cocoa/device controls pending. No matching dedicated specialist skill was available.

## Primary source boundary

- RetroArch v1.22.2 `input/bsv/bsvmovie.h`, `input/input_driver.h`,
  `input/bsv/bsvmovie.c`, `tasks/task_movie.c`: keyed input representation,
  zero-state reader behavior, no-checkpoint playback and enqueue/dequeue.
- RetroArch v1.22.2 `ui/drivers/cocoa/cocoa_common.m`: iterate before task queue
  and fast-motion-only observer wakeup; `runloop.c`: dequeue before core_run.
- Original producer and query fixture authored independently; no GPL
  implementation copied and no new runtime dependency admitted.
