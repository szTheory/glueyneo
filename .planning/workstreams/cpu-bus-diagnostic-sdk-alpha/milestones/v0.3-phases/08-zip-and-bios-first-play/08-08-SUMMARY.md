---
phase: 08-zip-and-bios-first-play
plan: "08"
subsystem: public-source-rights-ci
tags: [zip, provenance, rights, ci, sanitizer, release-consumer]
requires:
  - phase: 08-07
    provides: Extracted player/source/SDK archives and their existing consumer checks.
provides:
  - Current public frontend, archive parser, documentation, test and CI-policy source paths bound to exact provenance and affirmative rights records.
  - Existing frontend, sanitizer, save, CI-policy, documentation and offline archive consumers pass against the final current source.
  - Public implementation, blocked private acceptance and pending publication recorded as separate claims.
affects: [08-phase-verification, shipping, release-consumer]
actuals:
  tokens: 22926
  tasks: 3
  commits: 30
commits: 30
plan_head_before: ee5833b2cbf70b52260f483d77bd159ccfb3df03
plan_head_after: 151ce6d044a9c242bb2a4fd93b82ccf284a3dc4c
tech-stack:
  added: []
  patterns:
    - Keep current source and assertion pins exact while preserving immutable historical receipts and third-party dependency rows.
    - Route new public sources through existing fail-safe CI, sanitizer, and extracted-archive consumers.
    - Require the staged player example to include the same first-play guide used by installed consumers.
key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-08-SUMMARY.md
  modified:
    - README.md
    - docs/native-save.md
    - docs/releasing.md
    - docs/rights-inventory.md
    - tests/consumers/check_package.py
    - tests/consumers/test_check_package.py
    - tests/fixture/rights-manifest.json
    - tests/libretro/test_frontend_registration.py
    - tests/sdk/test_matrix_evidence.py
    - tests/workflow/test_ci_policy.py
    - tests/workflow/test_public_content.py
    - tools/public_content.py
    - tools/sdk_evidence.py
    - tools/verify_sdk.py
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md
key-decisions:
  - Public coverage in this plan does not accept the private actual-ZIP test or complete a Phase 08 requirement.
  - Plan 08-06 uses status blocked so generic progress excludes its partial summary; its task-level result remains one complete and one blocked, with the plan incomplete.
  - Reuse existing CI lanes and sanitizer consumers; do not add a job, dependency, hosted run, or commercial runner.
  - Keep publication pending until a separate shipping step verifies sanitized intended-source history and an anonymous published download.
requirements-covered: [LOAD-01, LOAD-03, LOAD-04, PLAY-01, DEL-07, DOC-04]
requirements-completed: []
duration: 63min
completed: 2026-10-30
status: complete
---

# Phase 08 Plan 08: Public ZIP, Rights, and CI Closure Summary

**Current public ZIP sources, rights records, CI routing, sanitizer coverage, and offline release consumers now pass; actual private playback and publication remain unverified.**

## Outcome

| Claim | Result |
|---|---|
| Public implementation | Complete for this plan; ready for separate Phase 08 verification after the parent review. |
| Private actual-ZIP acceptance | Incomplete. Plan 08-06 stopped before launch when macOS event-posting authority and process enumeration were unavailable; zero events and no child process. |
| Publication | Pending. No hosted workflow, release dispatch, push, tag, or merge was performed. |
| Phase 08 requirements | All six remain Pending; this plan records coverage only. |

Plan 08-06 remains a real partial execution: Task 1 public route and regression coverage are complete, Task 2 actual frontend acceptance is blocked before launch. The exact accepted BIOS/SM1/zoom roles are available in the matching baseline; no firmware request or private retry is needed. The 08-06 summary frontmatter now says `status: blocked`, which is how installed GSD progress tools exclude a partial plan from completed-plan counts. Its task table still says 1 of 2 tasks complete and the plan-level acceptance remains incomplete.

## Performance

- **Duration:** 63 minutes 26 seconds.
- **Started:** 2026-10-31T00:38:49Z.
- **Completed:** 2026-10-31T01:42:15Z.
- **Tasks:** 3.
- **Files changed:** 15, including the scoped 08-06 progress-status correction.
- **Observed local sanitizer CTest duration:** 499.21 seconds, serial run. Hosted duration and runner cost remain unmeasured.

## Accomplishments

- Bound the current frontend/provenance inventory to 56 exact source paths, including the host ZIP parser/header, info/template files, and current test/checker inputs. Added 74 omission, malformed-inventory, and private-data mutation controls. Current global rights inventory records 116 candidate hashes/notices; all 36 third-party rows and their pins remain unchanged.
- Kept the archive source builder and public scanner aligned, added the archive parser to current SDK identity and the existing fail-safe CI path classifier, and preserved unknown-path/full-verification behavior, the two-job compile cap, serialized shared builds, and the opt-in-only private commercial runner policy.
- Updated the source package consumer to stage and require `docs/first-play.md`, with positive and missing-guide regression cases. Updated README contract checks to match the current concise guide and link to release instructions.
- Updated only current first-party rights rows and exact pins. Historical results, receipts, fixture payloads, and third-party notices were preserved.
- Separated local public source/package evidence from Plan 06 private acceptance and future shipping evidence in `docs/releasing.md`.
- Corrected the installed progress-count mismatch for Plan 08-06 by marking its partial summary `blocked`; this keeps total completed plans at seven after this plan is recorded.

## Task Results

| Task | Result |
|---|---|
| 08-08-01: Current frontend and archive provenance | Complete. Exact source closure, rights records, frontend inventory, and public-content controls pass. |
| 08-08-02: Existing CI and sanitizer routes | Complete. New paths select existing lanes; unknown-path fallback and current evidence controls remain intact. |
| 08-08-03: Final source/package rights and shipping boundary | Complete. Extracted source/SDK/player consumers and documentation pass; private acceptance and publication remain pending. |

## Verification

- `python3 tools/verify_sdk.py --suite frontend` — passed: 15 exact CTests, 56 provenance paths, 74 mutation controls, 107 cases and 432 assertions.
- `python3 tests/workflow/test_public_content.py` — passed: 31 tests.
- `python3 tools/verify_sdk.py --suite ci-policy` — passed: 2 policy tests; new source paths route into existing required lanes.
- `cmake --preset sdk-asan-ubsan` and `cmake --build --preset sdk-asan-ubsan` — passed; all 71 build steps completed.
- `ctest --preset sdk-asan-ubsan --parallel 1 -R '^(mvs_import_contract|mvs_failure_diagnostics|mvs_import_fuzz_corpus|libretro_callback|libretro_mvs_retention)$' --output-on-failure --no-tests=error` — passed: 6/6, including the expected ZIP-adapter fixture setup for `libretro_callback`. The required regex and sanitizer limits were unchanged; compilation remains capped at two jobs.
- `python3 tools/verify_sdk.py --suite save` — passed after refreshing the current verifier-source identity: 7 CTests, 2,265 assertions, 20 Darwin observation tests, and the documentation assertions. Local critical path was 256.62 seconds.
- `python3 tools/verify_sdk.py --suite release-consumer` — passed: 34/34 cases across extracted offline source, SDK, and player consumers.
- `python3 tools/verify_playable.py --check-docs` — passed: Phase 04 documentation gate.
- Final cheap rights audit — passed for every current fixture/global-rights source blob, byte count, digest, ancestor commit, outer manifest pin, and the 18 save-assertion pins. It verified all 36 third-party rows remained unchanged.

The first save-suite attempt exposed a stale current-source fingerprint; its failed report was preserved, the exact pin was refreshed, and the suite passed. Early documentation and release-consumer runs also exposed stale README/content denominators and the missing staged first-play guide; the checker and package closure were repaired and their final suites passed. Failed reports and TDD RED evidence remain in ignored `build/phase08-08` and `build/sdk-debug/verify-sdk/logs` paths. No full-history scan was repeated; the known 512 MiB limitation remains recorded. No hosted CI duration or cost was measured.

## TDD Gate Compliance

- Task 08-08-01: a failing current-provenance inventory test was committed as `99176442`; the source inventory and exact rights records were then implemented, and the end-to-end frontend/public-content checks passed.
- Task 08-08-02: the failing archive-source routing and identity assertion was committed as `5f1d158c`; the existing classifier and current SDK identity were extended, and the CI-policy suite passed.
- Task 08-08-03 is not marked as a formal TDD cycle. Its release consumer produced real failures for the missing guide and stale rights row; the helper, tests, and current pins were repaired, and the complete consumer suite passed.

## Deviations from Plan

1. **Rule 1 — stale current save-source identity:** the changed verifier is itself an input to the save identity. The docs and nested/global current-source pins were refreshed from the exact current bytes; the failing report was retained and the save suite passed on rerun.
2. **Rule 3 — stale README and public-content assertions:** current README guidance no longer duplicates all details from older docs, and the public-content denominator had grown from 27 to 31. The contract checker now asserts the current guide links and publication claims; the denominator matches the 31 current cases.
3. **Rule 3 — incomplete staged example closure:** the extracted package consumer omitted `docs/first-play.md`, which the installed example requires. The package helper now stages/requires it, and positive/missing-guide regressions cover the behavior.
4. **Progress bookkeeping correction:** installed GSD counts a summary with `status: incomplete` as completed; it excludes `status: blocked`. Plan 08-06's frontmatter was changed to `blocked` while retaining the accurate 1/2 task result and incomplete private acceptance in its body.

No new network, authentication, filesystem, or schema trust boundary was added. No product stubs were found; placeholder literals in changed tests/tools are synthetic privacy canaries or parser checks.

## Requirements Coverage

The requirement IDs below represent plan coverage. They do not mark Phase 08 requirements complete.

| ID | Coverage evidence | Status |
|---|---|---|
| LOAD-01 | Current public archive/frontend source and package consumers | Pass; private actual frontend acceptance remains incomplete |
| LOAD-03 | Exact current source and rights records with private-data controls | Pass for public inventory; phase acceptance remains Pending |
| LOAD-04 | Existing consumer and documentation checks | Pass for public artifacts; phase acceptance remains Pending |
| PLAY-01 | ZIP adapter and public synthetic integration checks | Pass for synthetic route; actual private playback remains blocked |
| DEL-07 | Current package members and publication boundary checks | Pass for local staging/consumers; anonymous publication remains pending |
| DOC-04 | Current README, release guide, and documentation gate | Pass for this plan; phase requirement remains Pending |

## Task Commits

Task 08-08-01:

- `99176442` test(08-08): add failing Phase 08 provenance inventory regression
- `12f3fc5f` feat(08-08): bind current frontend and rights inputs
- `03505546` docs(08-08): pin current frontend source rows
- `120c7a32` docs(08-08): refresh current first-party rights pins
- `dd14ac38` docs(08-08): refresh current verifier fixture fingerprint
- `74998a4f` docs(08-08): pin refreshed fixture manifest
- `2c8a65be` fix(08-08): extend frontend CTest assertion inventory
- `94e56f70` docs(08-08): pin frontend registration test source
- `b764e45d` docs(08-08): pin updated frontend source inventory
- `2db690f1` fix(08-08): refresh exact current source scan pins
- `dc5da776` docs(08-08): pin current content scanner source
- `83d608db` docs(08-08): pin current scanner source manifest

Task 08-08-02:

- `5f1d158c` test(08-08): require Phase 08 archive sources in CI identity
- `f41b5183` feat(08-08): bind archive parser into existing CI identity
- `d0840854` docs(08-08): pin current archive policy sources
- `5c5fe533` docs(08-08): pin current rights manifest

Task 08-08-03 and progress correction:

- `22db6bce` fix(08-08): align README checks with owned guides
- `bc86d110` docs(08-08): pin current README contract inputs
- `73aab69e` docs(08-08): pin current rights-manifest update
- `608822b3` fix(08-08): refresh public content case denominator
- `d680a937` docs(08-08): pin current CI policy assertions
- `c8fc8f15` docs(08-08): pin refreshed CI rights manifest
- `dd9948c4` docs(08-08): separate private and publication acceptance
- `6d52d598` docs(08-08): pin final release source wording
- `fbbf04c1` docs(08-08): refresh final rights manifest pin
- `9ff772f7` fix(08-08): stage required first-play guide
- `fe262aa0` docs(08-08): pin consumer guide closure
- `5822aa73` docs(08-08): pin consumer rights refresh
- `824a4b65` docs(08-08): refresh changed consumer rights pin
- `151ce6d0` docs(08-08): exclude blocked partial plan from progress

## Next Step

The parent executor's independent Phase 08 review is pending. After that review is integrated and affected checks are refreshed, the next named workflow step is `$gsd-verify-work 08 --ws cpu-bus-diagnostic-sdk-alpha`. Phase 08 verification must keep Plan 08-06 and the six requirement rows incomplete as long as the private frontend gate is blocked. Qualifying shipping remains a separate later step requiring an isolated sanitized source/history scan, protected current-head evidence, complete staged/download consumers, and an anonymous published-download check.

No user setup is required for the work completed in this plan. A fresh checkout will not contain ignored private acceptance inputs or local failed-run reports.

## Self-Check: PASSED

- Summary file exists at the required workstream phase path.
- All 30 task commits after `plan_head_before` are ancestors of the measured `plan_head_after`.
- Requirements-covered and requirements-completed arrays match the Phase 08 execute contract.
