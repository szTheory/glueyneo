---
status: verifying
trigger: Phase 09 stable paused exporter waits forever for a partial log tail
created: 2026-11-11
updated: 2026-11-11
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Symptoms

- Source7712c408 compatibility/route/paired audio strict-pass. Fresh continuation confirms special FRAMEADVANCE pause, then read_live_frontend_audio_frame_snapshot reaches its fixed deadline at observations. No state save/import or SRAM policies ran.
- Retained evidence:3,297 complete audio rows,149 MVS records with no exhaustion; cleanup reaped frontend. Replay completion/core unload followed timeout as teardown. Historical live partial bytes were not separately captured unless the private report includes them; confirm before claiming exact tail content.
- Expected: completed validated rows can support progress at stable pause without waiting for an unrelated future append; incomplete required row can never establish capture/continuation/count evidence.

## Current Focus

hypothesis: requiring the newline of a positively unrelated frontend log line blocks a paused audio snapshot even when every audio row is complete
bug_class: concurrency (ordering of append-only log read and paused producer); deterministic frozen-prefix reproduction
next_action: parent independently reviews this two-file repair, freezes source, refreshes witness/manifests and acquires fresh actual evidence; worker does not launch actual frontend
test: real exporter/waiters/parser/save helper with unrelated tail and incomplete required audio-row negative; direct seed/suffix/count controls
expecting: unrelated tail permits exact capture while incomplete/ambiguous audio tail cannot establish a baseline

reasoning_checkpoint:
  hypothesis: shared snapshot blocks a paused producer because it requires an unrelated frontend subsystem line's newline even after audio rows are complete
  confirming_evidence:
    - real exporter/reader/parser/save lifecycle with fixed bracketed frontend tail fails at snapshot deadline; baseline has three failures including positive tail case (10.948s)
    - pinned logger distinguishes frontend bracketed subsystem messages from libretro INFO audio records; all four direct readers share the overbroad gate
  falsification_test: same lifecycle still fails after allowing only positively unrelated tails, or incomplete required audio permits a save/count baseline
  fix_rationale: remove only unrelated frontend-line dependency; retain audio/ambiguous-tail wait, strict complete-row checks and exact capture/save/suffix/registration guards
  blind_spots: original live tail not captured; fresh actual may expose an ambiguous tail still correctly blocked; no actual frontend proof authorized for worker
  candidate_causes:
    - code: snapshot treats unrelated and required pending lines identically
    - data: stopped prefix ends inside frontend subsystem line rather than required audio record
    - environment: producer pause means no future guest frame can supply an unrelated newline
    - config: caps/deadline too small (rejected as remedy; frozen deterministic tail never completes at any larger finite deadline)
  and_gate: yes; overbroad gate and a pending unrelated line at producer pause together cause this deterministic deadlock; historical tail type remains unconfirmed

## Evidence

- checked: private current invocation result and exporter process-output log
  found: result records snapshot timeout at transaction11271/helper4002; 3297 complete audio rows survive, with teardown lines ending in newline. No live-tail bytes or tail classification were recorded.
  implication: historical exact pending bytes and whether they were audio-related remain unknown; checkpoint causal-tail wording is stronger than saved evidence.
- checked: shared snapshot and all consumers
  found: four direct call sites: active-scene completed_core_frame_count, seed neutral baseline, exporter paused baseline, importer suffix baseline. The active count is read at neutral origin and twice around replay registration; target waiter already parses complete prefix independently.
  implication: arbitrary complete-prefix baselines could undercount a hidden required audio row; fix must distinguish a positively unrelated tail from ambiguous/required audio.
- checked: pinned RetroArch69a4f source runloop.c903-907 and verbosity.c219-345; owned core log_mvs_audio_frame
  found: core audio rows have the libretro INFO tag and fixed glueyneo marker; frontend subsystem lines use frontend level tag followed by bracketed subsystem. A frontend subsystem prefix is distinguishable; incomplete logger/core-marker prefixes remain ambiguous.
  implication: narrow source-supported unrelated-tail acceptance can be shared by all exact-baseline consumers without manufacturing a frame count. Fresh actual may reveal a still-ambiguous tail; capture private timeout evidence.
- checked: knowledge base, optional semantic recall and SBFL prerequisites
  found: MemPalace CLI absent; keyword fallback has no exact paused-tail match. Existing target-prefix repair is candidate precedent. No per-test coverage spectrum is configured; SBFL skipped. Concurrency order checklist identifies producer pause before consumer waits for unrelated future newline; no shared read-modify-write or lock deadlock involved.
  implication: deterministic offline frozen-tail lifecycle differentiates the reader gate from timing/cap/config causes.
- checked: real exporter lifecycle with real encoded audio/parser/row waiters/pause/save helper, complete and pending frontend tails
  found: baseline RED (10.948s, three mismatched failures) at unrelated-tail snapshot. Shared fix GREEN (1.958s); it preserves exact capture/state-save count, sparse capture/sentinel, special pause/recovery, old long-prefix cases and original caps. Incomplete initial baseline and incomplete capture rows never reach save; overshoot and wrong saved-state frame count reject at their original guards.
  implication: failure has a deterministic causal reproduction, not merely a direct replacement-helper test. Existing accepted repairs remain exercised.
- checked: focused consumer/parser/privacy checks
  found: focused GREEN3.885s; final focused GREEN1.239s after indentation-only churn reduction. Seed's real consumer accepts unrelated tail and rejects incomplete baseline before neutral FRAMEADVANCE/save. Active owner count accepts positive frontend framing and rejects seven audio/ambiguous-tail cases. Suffix direct snapshot/row-waiter controls require complete baseline, reject missing required row, and expose overshoot for caller's exact-count check.
  implication: all shared-reader consumers retain exact-baseline accounting; no new assumption that a transient undercount is a completed frame.
- checked: reverted acceptance predicate, reapplied predicate, and unsafe unconditional-prefix mutant
  found: reverting only the predicate restores three lifecycle failures in0.576s; reapply GREEN1.363s. Unsafe unconditional-prefix mutant is killed by seven direct owner-count negative cases in0.008s. Runtime file restored before full suites.
  implication: root-cause acceptance behavior and safety boundary are both tested; no mutant remains.
- checked: full root-entrypoint smoke and LB2 suites, Python3.14, background CLI only
  found: full smoke GREEN25.734s (one pre-existing original callback-trace integration skip); LB2 GREEN4.792s. Final focused GREEN1.239s after test-loop formatting-only minimization. git diff --check passes. No frontend/native actual, resource/cap change, commit/archive or global-planning write by worker.
  implication: adjacent harness, strict final parser, existing source/privacy/rights checks and LB2 contracts remain green; actual continuation remains parent-owned proof.

## Consumer audit

| Consumer | Exact-count obligation and retained check | Effect of shared repair |
| --- | --- | --- |
| OwnedActiveSceneInput.completed_core_frame_count (neutral origin and before/after active replay registration) | Nonempty complete audio baseline; next neutral target requires exactly baseline+1; registration counts must stay equal | Only positively unrelated frontend tail ignored; ambiguous/audio tail blocks, preventing a hidden row from passing equality |
| SRAM seed neutral baseline | Nonempty complete baseline; neutral row count/sequence exactly+1, mask0 before save | Real seed regression covers unrelated positive and incomplete-required negative; no neutral request/save from incomplete baseline |
| Exporter paused baseline | Prefix masks/count, exact one-step row count, exact neutral capture, S marker count equals capture, hostile sentinel halted | Real lifecycle/parser regression covers positive pending tail, incomplete baseline/capture, overshoot and incorrect state-save count |
| Importer suffix baseline | Already-completed continuation count0 after restore; each continuation frame plus audio count exactly baseline+index+1 and expected mask; final complete continuation/state/independent comparison | Shared reader still waits for required/ambiguous tail; direct suffix baseline/required-row/overshoot controls pass; no full fresh importer actual claimed |
| Prior target-row waiter (fifth relevant path) | Minimum completed target prefix can return with later pending row; returns every completed row so caller's exact overshoot guard remains effective | Unchanged accepted repair; pending required target cannot satisfy target, later complete overshoot remains visible |

## Eliminated

- hypothesis: saved final log can identify the historical pending line bytes/type
  evidence: report lacks any last-read snapshot and log completed/changed during teardown; live prefix was not retained
- hypothesis: accept every pending tail as an exact baseline
  evidence: unsafe-prefix mutant returns hidden audio/ambiguous baselines and fails seven negative controls; exact registration/suffix/seed counts cannot be manufactured
- hypothesis: larger frame/time/log/observation caps are necessary to repair deterministic frozen-tail wait
  evidence: unchanged finite tail cannot acquire a newline at any increased finite deadline; source-supported unrelated-line classification fixes the reproduction with all caps unchanged

## Resolution

root_cause: confirmed offline mechanism is the conjunction of an exact-baseline reader gating on every pending log line and a paused producer leaving a positively unrelated frontend subsystem line pending. The saved actual proves only that this gate timed out after stable pause; historical tail bytes/type are unknown, so matching this mechanism to that exact actual remains an inference.
fix: shared reader ignores only source-supported frontend bracketed subsystem framing without glueyneo content; unknown/core/audio partial tails still wait. All completed rows are validated and returned, with no count slicing. Timeout/exit carries last bounded read's complete-row count, log size, tail size/hash and first512 tail bytes in hex through existing private diagnostic allowlist. Public receipt remains status/mode only.
oracle_type: derived (pinned frontend logger/runloop framing plus exact prefix/capture/save/suffix contracts); specified (no incomplete required row may establish evidence, no raw private diagnostic in public receipt)
files_changed:
  - tests/libretro/retroarch_smoke.py (shared reader3995-4029; private diagnostic allowlist10812-10813)
  - tests/libretro/test_retroarch_smoke.py (private diagnostic1280; seed2079; lifecycle7537; direct snapshot/count/suffix8046)
verification:
  target_test: {result: pass, evidence: real lifecycle baseline RED and repaired GREEN}
  mutation_check: {result: pass, mutant_killed: true, method: hand-seeded unsafe unconditional-prefix predicate; seven negative cases kill it; Stryker not configured for Python}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, evidence: only irrelevant frontend-line newline gate bypassed; audio validation and every exact consumer guard retained}
  adjacent_tests: {result: pass, suites_run: [root smoke, root LB2, final focused]}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true}
  guardrail_verdict: accepted
  actual_proof: pending parent source-bound fresh actual; unknown/ambiguous tail may still correctly block and will now retain private diagnostic evidence
artifacts: build/phase09/paused-tail-debug/{lifecycle-red,lifecycle-green-1,focused-green-1,revert-reconfirm-red,reapply-green,unsafe-prefix-mutant,full-smoke,lb2,final-focused}.log
status_note: offline repair/testing complete; remain verifying for parent-owned review/freeze/witness/bindings/actuals. No human acknowledgment needed for this offline work; no Phase09 completion claim.

## Scope and authority

Offline debugging and in-scope harness/test repair are authorized. Worker owns tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, directly required tests/libretro/test_lb2_frontend.py and this debug record/ignored diagnostics. Parent owns commits, source bindings, global planning, witness refresh and actuals. No frontend/native launch, focus/input/permission/CUA changes or relaxed time/frame/log/core caps. Preserve all prior repairs and failed roots. This is a shared codebase; do not revert others. Audit all remaining live-snapshot consumers and their exact-count witnesses now, not just the failing caller. Need holistic incomplete-tail regression, not a mirrored replacement helper test. No user action needed for authorized diagnosis.
