---
status: resolved
trigger: "Phase 05: native title succeeds; current RetroArch capture is black"
created: 2026-10-20
updated: 2026-10-20
---

## Current Focus

hypothesis: Host-delay capture precedes useful guest video; post-load metadata probes also erase the logger needed to observe readiness.
test: Recorded actual changed-app invocations, regression/revert checks and final affected closeout checks.
expecting: Successful-video readiness and runtime logger survive metadata probes; faults still override readiness.
next_action: Archive resolved focused repair and return exact metadata candidates to manager; Plan05-04 remains incomplete and next user-controlled command is $gsd-execute-phase 05 --ws first-playable-game.
bug_class: Bohrbug (logger lifecycle) plus host/emulated-time capture mismatch.
reasoning_checkpoint:
  hypothesis: retro_set_environment clears log_cb during RetroArch metadata probing, so later frame and fault diagnostics disappear.
  confirming_evidence:
    - Flushed stderr shows logger present at load, two subsequent setter calls with logger absent, then successful first retro_run/video with logger absent.
    - RetroArch official runloop source temporarily swaps environment callbacks and ignores environment requests during restoration.
  falsification_test: A synthetic post-load ignored environment callback preserves checkpoints before the lifecycle fix.
  fix_rationale: Acquire optional runtime interface once in retro_init, maintaining its lifetime until retro_deinit, so metadata probes cannot erase it.
  blind_spots: Exact screenshot frame remains unmeasured beyond the lower bound; second OCR result remains unknown. Other platforms and whole-phase acceptance are unqualified.
  candidate_causes:
    - code/logger interface lifetime in environment setter
    - environment/RetroArch metadata probing calls
    - code/host-time screenshot request before guest title
  and_gate: Yes for missing milestones: setter reset and post-load frontend metadata probes jointly cause loss. Original black capture may additionally depend on timing.

## Symptoms

expected: The current selected MVS content reaches a recognizable guest-rendered title through the pinned actual RetroArch path.
actual: Native qualification reaches a recognizable title at its 600-video-frame boundary, while the current actual RetroArch software-hotkey capture is all black despite successful content load and clean process exit. Its emulated frame boundary is unmeasured.
errors: Current frontend title and overall acceptance predicates fail; no guest runtime-fault marker appears. Earlier automatic software capture crashed inside RetroArch screenshot conversion, and an earlier GPU capture was black. Those failures remain preserved.
timeline: Plan 05-03 native rendering completed. Plan 05-04 remains incomplete at the latest actual frontend title checkpoint. An older live recognizable title observation is historical corroboration with stale core identity.
reproduction: Use the existing bounded private selected-media qualification/frontend route documented in the Plan 05-04 checkpoint. Inputs, captures, raw command arguments, identities and reports remain ignored and local.

## Context and Constraints

- Active workstream: first-playable-game; Phase 05, Plan 05-04, task 05-04-03 remains incomplete.
- Starting implementation/checkpoint HEAD: ed50d77. No named execution or verification step may be silently chained after debugging.
- Read .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-04-CHECKPOINT.md, the active DEVELOPMENT.md and METHODOLOGY.md before investigation.
- Symptoms above are already supplied by the preceding session and the user's invocation. Do not repeat the symptom interview or seek another approval for ordinary in-scope repair.
- User explicitly requires all commercial screenshots, captures, recordings and derived private reports to stay out of Git. Keep these in ignored local storage; publish only permitted generic outcomes. No embedded capture bytes or private media identities in tracked documents.
- Do not weaken the black-frame failure or override it with manual review. Native success and older frontend success cannot substitute for current actual frontend evidence.
- Use source-qualified evidence, bounded execution and independent repair review. Do not resume retired lifetime counters or per-run admission protocols.
- Preserve the three existing unrelated user edits in config/preparation files, unstaged and unchanged.

## Evidence

- timestamp: 2026-10-20
  checked: Final inventory provenance, repository/candidate privacy and protected-file integrity.
  found: Inventory 50/50 passed and rights_revision_errors returned no errors. Exact ten candidates and 138 repository files scanned with ed50d77..HEAD history: zero findings. Three protected unrelated files matched supplied SHA-256 values. Additional public-content suite passed 17/19; two pre-existing constraints remain: hardcoded 47-item assertion versus 50 rows already present at starting HEAD, and all-reachable history exceeds the scanner's byte cap (also observed before repair commit). No row counts, history caps, acceptance criteria or tests were relaxed.
  implication: Focused repair and exact inventory/content checks pass. Broader public-content suite is not green; preserve its unrelated baseline failures for follow-up rather than claiming all checks pass.

- timestamp: 2026-10-20
  checked: Focused repair closeout and exact-byte inventory reconciliation.
  found: Fresh affected CTest 3/3 in 8.46 seconds; Python 93/93 in 4.371 seconds. Exact five-file content scan passed with zero findings. Empty history range was rejected as unavailable; unbounded HEAD ancestry exceeded scanner byte limit; bounded HEAD commit scan passed. Eight stale shipped-file rows (three repair rows and five already-committed rows) were refreshed against matching committed blobs without changing rights or acceptance policy.
  implication: No runtime or test implementation change was needed for closeout; manager committed the verified five-file repair as 22807dd. Final metadata/content/history and protected-file checks follow before handoff. MemPalace is unavailable; this session and knowledge base retain the resolution.

- timestamp: 2026-10-20
  checked: Completed public suite and final changed-file hygiene.
  found: Full CTest 67/67 passed in 235.82 seconds. It began before final Python reader repair; affected callback/frontend checks reran after repair and passed 3/3 with Python 93/93. Protected unrelated files remain byte-identical, no files staged, no commits created.
  implication: Applicable self-verification guardrails accepted. Later closeout instruction confirms recorded actual workflow evidence is sufficient without another human repeat; no Plan05-04 or phase completion is asserted.


- timestamp: 2026-10-20
  checked: Final focused regressions, logger revert/reconfirm, sanitizer callbacks, independent review and two changed actual-app captures.
  found: Python 93/93; final focused CTest 3/3; ASan/UBSan callbacks 2/2. Reverting logger acquisition to environment setter restores regression failure; reapplying passes. Independent review found fixed-prefix log blindness, repaired with incremental bounded reads and three regressions; rereview reports no findings. Both actual captures are visibly recognizable selected title with all checkpoints and zero exit; first OCR pass, second OCR unknown, preserved unchanged.
  implication: Repair has independent and differential support; original black failure remains historical evidence. Full public CTest is still running its bounded qualification-runner test.


- timestamp: 2026-10-20
  checked: Logger lifecycle regression and actual changed-app capture after temporary probes removed.
  found: Regression failed before fix; focused callback/frontend tests passed 3/3 after fix. Actual app emitted all six checkpoints, exited zero and returned recognizable-title pass. Bound screenshot was privately inspected as recognizable selected title.
  implication: Logger lifecycle repair restores diagnostic readiness; checkpoint-gated capture reaches the required visible output. Original black result remains preserved as the before-fix failure. Full regression and independent review pending.


- timestamp: 2026-10-20
  checked: Two actual-app invocations with temporary flushed stderr first-entry and logger-lifecycle probes.
  found: All required callbacks and instance were present; first input poll, guest run and video callback returned. Logger was present at load, then cleared by subsequent metadata environment setters before retro_run. No frame checkpoint was visible.
  implication: Missing logger disproves inference of zero successful frames. Fix logger lifetime before assessing capture timing. Temporary probes will be removed.


- timestamp: 2026-10-20
  checked: Direct maintained actual-app smoke with bounded 120-through-720 successful-frame milestones, then temporary first-successful-frame INFO diagnostic.
  found: Both retained logs lacked all milestone messages and the temporary first-frame message after cleanup; same-severity bundle-loaded message was present. App log named the expected built core path. The temporary first-frame message was removed after it disturbed a separate synthetic log-count contract; its failing CTest was preserved in tool output.
  implication: No successful callback/log checkpoint is observed, but zero retro_run calls is not proven. Probe function entry and silent callback guard next. Focus and nonactive pause hypotheses did not repair the symptom.

- timestamp: 2026-10-20
  checked: Three current actual-app attempts with candidate emulated-frame capture gate, then explicit focus and nonactive-pause setting.
  found: All failed waiting for the 720-frame checkpoint. Retained logs lacked that marker and had no runtime-fault marker. Focus and nonactive-pause changes did not establish the cause.
  implication: Candidate capture-readiness repair is NOT verified. Need actual successful-frame progression measurement; do not relabel the original black result as unknown or pass.

- timestamp: 2026-10-20
  checked: Public focused regressions, sanitizer callback check and independent repair review.
  found: Focused callback/frontend tests passed 2/2; Python suite passed 90 tests after focus classification repair. Earlier SDK sanitizer callback passed 1/1. Review found focus-error classification regression, repaired, misplaced docs heading, repaired, and intermediate checkpoint sequence test gap, repaired. Full public suite finished 67/67, but began before the last diagnostic-line changes; final focused rerun is required for those changes.
  implication: Regressions support diagnostic candidate only, not resolution of actual app black capture.

- timestamp: 2026-10-20
  checked: Private callback probe against retained current frontend binary and reimported bundle verified against retained bundle identity.
  found: Reset samples 1 and 60 black; later callback samples nonblack; frame 720 locally inspected as recognizable selected title. Acceptance screenshot is requested after only 0.5 host seconds.
  implication: Repair capture readiness before changing rendering or screenshot modes. Later blank intervals mean an arbitrary longer sleep also lacks a reliable oracle.

- timestamp: 2026-10-20
  checked: Current workstream state and Plan 05-04 checkpoint at session start.
  found: Plans 05-01 through 05-03 complete; 05-04 incomplete; callback geometry/count known but callback pixel content unmeasured. Current frontend title explicitly fails on black capture.
  implication: Diagnose the callback boundary before another capture-mode attempt.

## Eliminated

- hypothesis: Missing milestones mean retro_run is never entered or required callbacks are absent.
  evidence: Flushed first-entry probe recorded instance and all required callbacks present; first guest execution and video callback returned.
  timestamp: 2026-10-20
- hypothesis: INFO severity filtering alone explains missing milestones.
  evidence: Logger function pointer was directly observed NULL after metadata setter calls despite being present at load.
  timestamp: 2026-10-20

## Resolution

root_cause: Screenshot request used host delay without guest progress; additional logger lifetime defect erased readiness and fault diagnostics during RetroArch post-load metadata probes. Actual changed-app checkpoint capture now reaches recognizable title.
fix: Gate capture on bounded successful-video checkpoint; acquire optional logger in retro_init so metadata probes cannot erase it. Temporary stderr probes removed. Self-verification, independent review and recorded real-workflow evidence accepted for focused repair closeout.
oracle_type: specified (logger survives metadata probes; failures override readiness); derived (successful callback checkpoint gates capture); explicit visual title inspection
verification:
  target_test: {result: pass, details: "Final focused CTest 3/3; Python 93/93"}
  mutation_check: {result: skipped, reason_if_skipped: "Stryker not configured for this C/Python project"}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, details: "Relocates logger acquisition to initialization; adds readiness evidence without suppressing failures"}
  adjacent_tests: {result: pass, suites_run: ["ASan/UBSan callback checks 2/2", "full public CTest 67/67, 235.82 seconds; started before final Python reader repair", "affected final callback/frontend rerun 3/3 and Python 93/93 after repair"]}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true}
  actual_app: "Two clean changed-app runs; both recognizable title by private inspection; OCR first pass, second unknown retained"
  independent_review: "No remaining findings after incremental-log-reader repair and rereview"
  privacy: "Final exact ten candidates and 138 repository files plus ed50d77..HEAD history: zero findings; inventory 50/50, source revisions valid; protected unrelated files 3/3 byte-identical; broader history scan exceeded bounded limit"
  closeout_limits: "Additional public-content suite 17/19: pre-existing 47-versus-50 inventory count assertion and all-reachable history byte cap; neither policy nor acceptance criteria relaxed"
  guardrail_verdict: accepted
files_changed: [src/libretro/libretro_core.c, tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, tests/mvs/test_mvs.c, docs/mvs-media.md]

## Prevention

- Code/capture branch: host delay observed elapsed wall time rather than guest progress; early blanking remained a valid frame. Bound capture now waits for submitted successful-video milestones; title classification remains separate.
- Code/environment branch: metadata setter calls also reset a runtime interface, and actual RetroArch probes invoke the setter with requests disabled. Logger acquisition now belongs to initialization.
- Why not caught: synthetic callback tests did not simulate post-load metadata probes, and capture tests accepted host delay without a successful-video checkpoint.
- Recurrence guard: tests/mvs/test_mvs.c exercises ignored post-load environment requests, ordered checkpoint boundaries, one-shot behavior and reset; tests/libretro/test_retroarch_smoke.py VideoCheckpointTests covers missing/late/split readiness, timeout, early exit and fault precedence.
- Limits: original black/crash failures remain retained, second actual OCR remains unknown, and this focused repair does not close Plan05-04, its security disposition, GAME-02 or Phase05.
