---
phase: "08"
slug: "zip-and-bios-first-play"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-10-31"
---

# Phase 08 — Security

## Current security gate — 2026-11-11

All **41 authored threats** remain closed at the current reviewed implementation;
`threats_open: 0`, ASVS L1, no accepted risk. The complete authored register is
present in all fifteen plans. The dated 24-row register and intermediate OPEN
T-08-37 finding below are retained history, superseded by the recorded lifecycle
repair/recheck and this current classification.

The new sampler delta is limited to the owned-child observation class and its
regressions. It enforces established start identity before zero handling and
permits at most 50 ms for positively confirmed non-reaping exit. It never counts
zero as RSS or accepts a live/late/changed-start/no-prior-measurement record.
PID/group pinning, bounded cleanup, default-off activation, private outputs,
source/input/configuration binding and original invocation limits remain intact.
This preserves the authored evidence, invocation-bound and lifecycle mitigations
(T-08-14, T-08-16, T-08-24 and T-08-37); unrelated parser/release closures are
unchanged. The focused independent repair review is clean, both driving
regressions fail against baseline and pass repaired, and the exact affected
smoke/LB2 suites pass.

Fresh `3eea675d` scene/audio/recovery proof passes strict validation, including
all fourteen measured memory records and owned cleanup. Its evidence paths are
in [08-06-SUMMARY.md](08-06-SUMMARY.md#final-repaired-source-evidence-refresh--2026-11-11).
The L1 workflow short-circuit applies because the authored register has no open
threat. No ASVS L2/L3 claim, new risk acceptance, broad frontend qualification,
phase completion or live publication is made. The ignored current classification
is `build/phase08-06/current-security-gate.json`; focused review and diagnosis
remain in that build directory. Next is the installed phase code-review gate.

## Historical audits — retained at their covered sources

Initial independent audit at `ad5c445f450d11fd223b5925ba144cd6a7c3f95d` found four blocking threat rows arising from three distinct findings. The independent recheck at `2b23fe4b0d6fa9d70672249072ccb453c3c52687` closed those findings. A later review reopened two rows for an additional summary-validation edge case; the focused independent recheck at `3641e388508ea845c377619d5034b39c372a5159` closes that repair. All 24 authored threats are closed. No risk was accepted. This security result does not complete private ZIP acceptance or publication.

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation / evidence | Status |
|---|---|---|---|---|---|---|
| T-08-01 | Tampering | container parser | high | mitigate | 08-01-PLAN.md | closed |
| T-08-02 | Information disclosure | shared errors | medium | mitigate | 08-01-PLAN.md | closed |
| T-08-23 | Repudiation | execution requirement bookkeeping | high | mitigate | F1, F2, CR-01 focused recheck | closed |
| T-08-SC | Tampering | dependency linkage | high | mitigate | 08-01-PLAN.md; 08-02-PLAN.md; 08-03-PLAN.md; 08-04-PLAN.md; 08-05-PLAN.md; 08-06-PLAN.md; 08-07-PLAN.md; 08-08-PLAN.md | closed |
| T-08-03 | Spoofing | role resolver | high | mitigate | 08-02-PLAN.md | closed |
| T-08-04 | Denial of service | allocation/expansion | high | mitigate | 08-02-PLAN.md | closed |
| T-08-05 | Tampering | shared parser/zlib state | high | mitigate | 08-02-PLAN.md | closed |
| T-08-06 | Elevation of privilege | filesystem boundary | high | mitigate | 08-03-PLAN.md | closed |
| T-08-07 | Spoofing | firmware selection | high | mitigate | 08-03-PLAN.md | closed |
| T-08-08 | Denial of service | frontend read/ownership | high | mitigate | 08-03-PLAN.md | closed |
| T-08-09 | Information disclosure | notification | high | mitigate | 08-04-PLAN.md | closed |
| T-08-10 | Tampering | replacement/progress | high | mitigate | 08-04-PLAN.md | closed |
| T-08-11 | Denial of service | fault/retry lifecycle | medium | mitigate | 08-04-PLAN.md | closed |
| T-08-12 | Spoofing | core/version/info | high | mitigate | F3 | closed |
| T-08-13 | Information disclosure | player docs | medium | mitigate | 08-05-PLAN.md | closed |
| T-08-14 | Repudiation | scene evidence | high | mitigate | 08-06-PLAN.md | closed |
| T-08-15 | Information disclosure | private runner | high | mitigate | 08-06-PLAN.md | closed |
| T-08-16 | Denial of service | frontend invocation | medium | mitigate | 08-06-PLAN.md | closed |
| T-08-17 | Tampering | player archive | high | mitigate | 08-07-PLAN.md | closed |
| T-08-18 | Elevation of privilege | release jobs | high | mitigate | 08-07-PLAN.md | closed |
| T-08-19 | Repudiation | release identity | high | mitigate | F1 | closed |
| T-08-20 | Information disclosure | public source/package | high | mitigate | 08-08-PLAN.md | closed |
| T-08-21 | Elevation of privilege | CI classification | high | mitigate | 08-08-PLAN.md | closed |
| T-08-22 | Repudiation | completion/publication claims | high | mitigate | F1, F2, CR-01 focused recheck | closed |

## Initial Findings — Repaired

### F1 — Historical SDK receipt can qualify current player publication

Shipping guard accepts successful generic historical schema-1 proof with no player assets; actual generic validation and guard reproduced acceptance with external observations mocked.

Affected paths: `tools/workflow/phase08_completion.py`, `tests/workflow/test_phase08_completion.py`.

### F2 — Failed shipping proof preserves stale Complete status

Shipping verification happens before locked correction; the existing refusal test starts with all requirements Complete and asserts unchanged bytes after failed proof.

Affected paths: `tools/workflow/phase08_completion.py`, `tests/workflow/test_phase08_completion.py`.

### F3 — Git build identity accepts mismatched and stale source IDs

Real project configuration accepts an explicit all-zero source ID; ordinary builds have no Git revision refresh dependency and retained an earlier configured revision.

Affected paths: `CMakeLists.txt`, `cmake/glueyneo_build_identity.h.in`.

## Verification and Limits

The independent auditor reproduced F1 through the real historical delivery validator and actual shipping guard, substituting only external observations. The historical schema-1 fixture had five public assets and zero player archives. The existing completion refusal test reproduces F2. A real tests-disabled CMake configure with an explicit all-zero source ID reproduces F3.

Completion unit controls and generic delivery controls passed but do not cover these integrated gaps. At the initial audit, public-content and CI-policy checks failed closed on six-file fingerprint/disposition drift after Plan 06 repairs. Later current-source reconciliation and gate outcomes are recorded in 08-EXECUTION-VALIDATION.md; the initial failed results remain preserved.

No GUI input, frontend launch, live receipt verification, network publication, or implementation changes occurred in the security audit. GUIHOLD remains active. Actual private acceptance and publication remain unverified/pending.

## Accepted Risks Log

No accepted risks.

## Security Audit Trail

| Audit date | Threats | Closed | Open | Result |
|---|---|---|---|---|
| 2026-10-31 | 24 | 20 | 4 | Blocking findings; repair and focused recheck required |

## Repairs and Independent Recheck

- F1: the actual delivery verifier now attests the manifest schema it validated; the Phase 08 guard requires an integer schema-2 result. Historical generic verification still passes with schema 1. A receipt swap-and-restore regression confirms that historical proof is rejected, rather than relying on before/after file comparisons.
- F2: failed proof demotes only DEL-07 to Pending under the metadata lock after rereading current paths and documents. Valid shipping changes only DEL-07; unrelated acceptance rows, summaries and read-only check semantics are preserved.
- F3: `cmake/GlueyneoBuildIdentity.cmake` validates the source root's own Git checkout, rejects explicit mismatches, tracks current HEAD/loose/packed/worktree references, and preserves explicit or unknown identity for Gitless archives.

The failing regressions were committed before the fixes. Repair commits are `e80929a7` and `2b23fe4b`; the independent security recheck ran completion (14), generic delivery (34) and real build identity (8) controls successfully. The build tests cover incremental commits, packed refs, detached HEAD, linked worktrees, nested Gitless archives, cache transitions and stable no-op builds. Initial failed evidence remains in Git and ignored `build/phase08-security-repair/`.

The other 20 authored closures remain applicable. At that recheck, current-source rights refresh and recurring registration of the new regressions still awaited parent integration; the final execution validation report records their later outcome. GUIHOLD remains active, private scene/recovery/memory acceptance is unknown, and actual publication remains a separate shipping step. No GUI or live network verification occurred in either security audit.

## Security Audit 2026-10-31

| Metric | Count |
|---|---|
| Threats found | 24 |
| Closed | 24 |
| Open | 0 |

## Additional Code Review Finding

The later 47-file code review reopened T-08-22 and T-08-23 for CR-01: missing or malformed execution-summary validation could preempt failed-proof DEL-07 demotion. The prior recheck remains a point-in-time assessment; the new finding was not accepted. RED regression commit `387f3512` preceded repair `09fb6c32`.

The focused independent recheck at `3641e388508ea845c377619d5034b39c372a5159` inspected the actual shipping and execute branches and passed all 16 completion tests. Eight additional probes confirmed that execute reconcile/check still reject missing, malformed, unrelated and symlink summaries without document mutation. Shipping no longer inspects a summary, and a failed proof demotes only DEL-07 under the metadata lock before returning the original error. Valid proof, schema-2 attestation, exact source, receipt swap-and-restore refusal, locked reread and unsafe-target controls remain intact. No new security finding was identified.

The other 22 closures retain their prior evidence; unchanged broad campaigns were not repeated. No GUI, live network verification or publication occurred. Current-source inventory and recurring-suite results are recorded separately in the execution validation report. GUIHOLD and all six Pending requirement rows remain unchanged.

| Focused recheck | Reopened rows | Closed | Open | Result |
|---|---|---|---|---|
| 2026-10-31 | 2 | 2 | 0 | SECURED; private acceptance and publication remain pending |

## Sampler Ownership Repair Recheck

The final frontend regression run exposed a later RSS sampler defect: `Popen.poll()` could reap the owned leader before process-group cleanup checked its identity. Repair `a5310b9e` replaces two sampler liveness checks with the existing non-reaping exit observer and stops sampling when exit occurs during readback. The new sample is discarded in that case. Strict process/invocation bounds and unavailable-memory evidence remain unchanged.

Independent focused security recheck at `05e8211cdb159f8f15a452b77b0470516a4de0ed` closes T-08-16 with 13 passing sampler and leader-sweep controls under Python 3.14.4. These cover a real owned Python child, group cleanup before leader reap, deterministic RSS readback, exit races and unavailable readback. The first incorrectly selected Python 3.9/test-class invocation failed and remains diagnostic evidence; it is not relabeled as a pass. The other 23 closures retain prior evidence, including the unchanged completion guard's focused recheck. No new security finding or accepted risk arose.

The focused code re-review also found no new defect in the two-file sampler repair and exact source/rights bindings. Synthetic RSS controls establish harness behavior only; actual frontend memory remains unknown. No actual GUI or network action occurred. All 24 threat rows remain closed, while private acceptance and publication remain pending.

## Current authored-register refresh — 2026-11-11

Independent ASVS L1 verification at `450f88ae` found 41 unique authored threats across all 15 plans. The 24-row historical register above is superseded for current coverage. Forty mitigations are present; T-08-37 is OPEN and blocks advancement. No risk was accepted, no frontend/build ran, and no publication is qualified.

| Threat | Category | Severity | Status | Evidence |
|---|---|---|---|---|
| T-08-24 | Spoofing | high | closed | 08-09-PLAN.md; 08-09-01 owned-window/freshness/current-identity validator at producer and serialization boundaries; substitution controls. |
| T-08-25 | Tampering | high | closed | 08-09-PLAN.md; 08-09-02/03 same-run two-child ZIP recovery and before/after file membership/byte witnesses. |
| T-08-26 | Information disclosure | high | closed | 08-09-PLAN.md; 08-09-01 ignored bounded no-replace receipts and finite public outcome tokens. |
| T-08-36 | Spoofing | high | closed | 08-09-PLAN.md; 08-09-03 real-main default-factory regression and exact nonce/child/start/config/image/video validation with stale/foreign/missing controls. |
| T-08-37 | Denial of service | high | OPEN | 08-09-PLAN.md; 08-09-03 immediate owned registration, bounded child time/frame/log/output, neutral release and reaping on all partial-start/fault paths; no foreign-process cleanup. |
| T-08-38 | Tampering | high | closed | 08-09-PLAN.md; 08-09-03 exact launch/config/ZIP identities, isolated roots, unchanged membership/byte witnesses and mutation/addition/deletion regressions. |
| T-08-27 | Tampering | high | closed | 08-10-PLAN.md; 08-10-01 deterministic process interruption, byte inspection and completed-pair consumer checks. |
| T-08-28 | Repudiation | high | closed | 08-10-PLAN.md; 08-10-02 real incomplete-output refusal, prior-output preservation and real relocated retry consumer. |
| T-08-29 | Spoofing | high | closed | 08-11-PLAN.md; 08-11-01 production-validator execution, named failures, real clean/violation subjects and installed fail-first evidence. |
| T-08-30 | Repudiation | high | closed | 08-11-PLAN.md; 08-11-02 exact target/key isolation, no foreign-test credit and bounded finite evaluated outcomes. |
| T-08-31 | Information disclosure | high | closed | 08-11-PLAN.md; 08-11-01 original synthetic subjects with no commercial data, private identity or personal paths. |
| T-08-34 | Spoofing | high | closed | 08-12-PLAN.md; 08-12-01/02 distinct target/key/subject checks and installed per-entry named fail-first evidence. |
| T-08-35 | Repudiation | high | closed | 08-12-PLAN.md; 08-12-02 dated supplement preserves historical failures, GUIHOLD and pending publication. |
| T-08-32 | Spoofing | high | closed | 08-13-PLAN.md; 08-13-01 exact IDs/counts/no-skips and missing/duplicate/unrelated-output controls. |
| T-08-33 | Repudiation | high | closed | 08-13-PLAN.md; 08-13-02 actual byte/blob rights checks, stale/omitted controls and independent final review. |
| T-08-39 | Spoofing | high | closed | 08-14-PLAN.md; Force a strictly older whole-second destination mtime, prove the new installed library identity at the barrier, and retain the exact mixed-consumer assertion. |
| T-08-40 | Repudiation | high | closed | 08-15-PLAN.md; Use a successful current save-suite observation, exact source identity in both measured fields, and the existing CI-policy docs contract while retaining unsupported/unknown rows. |

The original 24 closures retain their earlier source-bound evidence. Current parser/firmware bounds, fixed error messages, schema-2/exact-source completion guards, source/configuration/input/nonce/capture validation, no-replace private outputs and default-off activation remain present.

### T-08-37 lifecycle defect

`OwnedPhase08RecoveryFrontend.cleanup_child` guards all reaper calls with `not frontend_exited(process)`. That observer deliberately uses WNOWAIT, so an exited but unreaped leader bypasses cleanup and is marked cleaned with `returncode=None`. An independent no-child synthetic invocation through the real method returned `reaper_calls=[]`, `marked_cleaned=True`, `returncode=None`. The notification observer also calls `process.poll()` before the owned group sweep, potentially reaping its leader early.

Repair the registered owned child lifecycle so exited leaders are swept/reaped too, and replace the early reaping poll. Add exit-before-notification, exit-before-cleanup and exit-during-termination regressions; then obtain a focused independent recheck. Keep all original resource and process-identity limits. The passing 450f88ae actual receipt remains preserved at its covered identity; it does not override this failed lifecycle check.

## Security Audit 2026-11-11

| Metric | Count |
|---|---|
| Threats found | 41 |
| Closed | 40 |
| Open | 1 |

## Focused lifecycle repair recheck — 2026-11-11

The independent ASVS L1 recheck closes T-08-37 in the two-file harness repair. Notification observation now uses `_exited_unreaped` directly and refuses exited or non-waitable children before foreground, identity or capture callbacks. Cleanup calls the bounded owned reaper for both running and exited leaders, always retries reaping after the existing group sweep on failure, and requires an actual return code before recording success. Registered-object/PID guards and sink/stream cleanup in `finally` remain intact. No foreign process is signaled and no cleanup budget increased.

Three RED regressions reproduced the original failures before the repair. All four final lifecycle regressions pass independently; the focused recovery/observation/leader-sweep set passes30 tests in3.838 seconds, and the full smoke module passes326 tests in15.199 seconds with one existing skip. The first bounded cleanup failure remains recorded even when fallback cleanup succeeds. No frontend or native campaign ran during this repair or recheck.

All41 authored threats are now closed; no risk was accepted. The failed450f88ae lifecycle check and the original passing actual receipt remain preserved at their covered identities. The final code review and strict current-source actual evidence gates still precede phase acceptance.

## Security Audit 2026-11-11

| Metric | Count |
|---|---|
| Threats found | 41 |
| Closed | 41 |
| Open | 0 |

## Test-only candidate preselection review

The synthetic completeness-probe repair preserves expansion, CRC checking and allocation failure points, then uses the same identity precedence before the existing full SHA1 path. Independent focused review finds no identity, security or error-precedence defect. Exact preprocessed production tokens match with and without SDK hooks. The candidate/wrong-SHA1 regressions and existing opaque, legacy, LB2 and ambiguity controls pass. The new regression is registered exactly once in the recurring positive suite after repairing the review's wiring warning. All41 authored threats remain closed, with no accepted risk. The pending unchanged180-second public fuzz gate and actual repaired-source ZIP refresh remain separate acceptance work.

## Documentation-only follow-up — 2026-11-11

The four-document player-guidance correction changes no runtime or harness
mitigation. It narrows current claims to the qualified MSX route and preserves
pending LB2 and publication boundaries. Independent incremental review is clean;
the source/layout/firmware/control and private-path checks pass, followed by
the full current docs/rights gate in
`build/phase08-06/player-docs-ba62058f0d8f4fb28e60f1a76aad1373/`. Exact source
records and immutable blobs match. All 41 authored threats remain closed,
including the player-doc privacy and release-claim boundaries; no risk is
accepted and no publication is authorized by these checks.
