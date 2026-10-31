---
phase: "08"
status: partial
review: 08-REVIEW.md
source: 05e8211cdb159f8f15a452b77b0470516a4de0ed
---

# Phase 08 — Review Repairs

The original 47-file review is preserved at `25b6748a`; the independent focused re-review covers 15 cumulative repair paths and retains WR-02 as unfinished work. This record does not complete Phase 08 or a requirement. All GUI actions remain held.

## Fixed Issues

### CR-01: Failed shipping proof can leave DEL-07 marked Complete

RED `387f3512` preceded GREEN `09fb6c32`. Shipping no longer inspects the existence, contents or symlink status of an execution summary. Failed proof demotes only DEL-07 under the metadata lock before returning the original error. Execute-mode summary validation and safe target checks remain strict. Independent security recheck passed 16 completion tests plus eight execute refusal/document-retention probes; both reopened threats are closed. Evidence: `build/phase08-review-repair/guard-summary-{red,green}.log`, `build/phase08-final-closure/security-recheck.json`, and `08-SECURITY.md`.

### WR-01: An unused adjacent BIOS path can prevent use of a valid system BIOS

RED `387f3512` preceded GREEN `09fb6c32`. The adapter reads the fixed system BIOS first and derives the adjacent candidate only when fallback is needed. The near-limit content-path regression proves valid system firmware can load even when an unused adjacent path cannot fit; required fallback still refuses overflow. The three affected headless callback/ZIP contracts passed, with frame/audio assertions. Evidence: `build/phase08-review-repair/bios-{red,green}.log`. The independent repair review found no additional defect.

### WR-03: New source changes lack current rights and provenance closure

The final current-byte audit at `4f85403f` validates 58 frontend and 21 save-source rows, exact global candidate membership, ancestor source blobs and outer manifest pin. It preserves historical evidence and all 36 third-party records. The new CMake identity helper and regression have affirmative original MIT coverage. The scoped Carbon scanner disposition was rebound only after checking the unchanged zero-initialized local. The independent reviewer also verified all 11 inventory-bound repair paths. Evidence: `build/phase08-final-closure/final-inventory-audit.json` and `inventory-audit.log`. Final recurring suite results are recorded in `08-EXECUTION-VALIDATION.md` when complete; this finding's source closure is independently verified.

### WR-04: New build-identity and completion regressions are outside recurring test execution

Integration `8071e421` adds each exact unittest module once to the existing frontend lane. It requires expected case identities, measured positive assertions, and rejects failure, missing/empty/duplicate output or skips. Focused invocation/denominator regressions pass after retained RED evidence. The CMake helper is included in source identity and has a mutation regression. Existing CTests and ZIP fixture dependency remain. The independent reviewer confirmed the measurement wrapper delegates original assertions unchanged. Evidence: `build/phase08-final-closure/workflow-{red,green}.log` and `matrix.log`. The subsequent current-source recurring frontend run passed at `05e8211c`: all 15 existing CTests, with build-identity and completion modules each executed exactly once and no skipped proof. The receipt measures positive assertion counts and exact case IDs; it does not infer success from registration. Evidence: `build/phase08-final-closure/frontend.log`.

## Deferred Unfinished Issue

### WR-02: The ZIP qualifier cannot record a passing notification observation

The qualifier still sets notification outcome to unknown and has no producer that binds an actual visible notification, valid retry and sentinel observation to its frontend/input/configuration evidence. This is unfinished implementation and execution within existing task 08-06-02, not accepted risk or a human-only approval. GUIHOLD prohibits the actual frontend work until explicit user resume. Callback/log evidence and an unbound free-form witness cannot supply a pass. Scene, sound and actual memory acceptance also remain unknown; publication stays a separate shipping step.


## Additional Regression Repair

The first final frontend run failed in the synthetic smoke harness. Invalid invocation IDs and Popen fakes needed consistent sampler doubles; a real-child test also assumed sandbox permission for `ps`. More significantly, two production sampler `poll()` calls could reap the leader before cleanup's ownership check. RED regressions precede the five-line repair in `a5310b9e`: use the established non-reaping exit observer and discard readback/stop sampling across exit. Strict bounds and unavailable-memory outcomes remain intact.

The corrected full smoke module passed 240 tests with the existing public observation producer supplied. Independent security recheck passed 13 focused sampler/leader controls, and the independent two-file code re-review found no new defect. Current rights/source/outer pins were refreshed at `15c63a14` and `05e8211c`; the scoped scanner disposition remains exact-path/exact-byte. Failed initial invocations and full frontend results remain under `build/phase08-final-closure/`. None of these synthetic results qualifies actual GUI memory or notification behavior.
