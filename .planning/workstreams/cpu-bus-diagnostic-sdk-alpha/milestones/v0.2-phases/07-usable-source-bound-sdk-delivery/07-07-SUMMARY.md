---
phase: 07-usable-source-bound-sdk-delivery
plan: "07"
subsystem: testing
tags: [public-content, rights-provenance, source-archive, bounded-scanning]
requires:
  - phase: 07-usable-source-bound-sdk-delivery
    provides: Source and SDK archive packaging plus consumer checks from Plan 07-06.
provides:
  - Exact current rights and source revision closure for all 114 public source candidates.
  - Source-built persistence guest and sample-helper origin/license/drift provenance.
  - Bounded scanner row, path, file-count, archive-size, and notice regressions.
affects: [07-08 delivery, public-content scanner, rights inventory]
actuals:
  tokens: 28706 # chars/4 over the realized plan diff, excluding this summary itself
  tasks: 1
  commits: 4 # measured: task commits from plan_head_before through plan_head_after
plan_head_before: f018de9966c021d576868c27dc648915e09b67c9
plan_head_after: 02840660c536a9f8c515bd90fbcf4838f3e69791
commits: 4
tech-stack:
  added: []
  patterns:
    - Share one strict validator for inventory shape, canonical paths, affirmative rights, digests, and exact path-set equality.
    - Bind each first-party rights row to a matching current HEAD ancestor; retain immutable upstream revisions for vendored sources.
key-files:
  created: []
  modified:
    - tools/public_content.py
    - tests/workflow/test_public_content.py
    - tests/consumers/test_example_docs.py
    - docs/rights-inventory.md
    - tests/fixture/rights-manifest.json
    - tests/fixture/ORACLE.md
    - docs/public-content.md
    - docs/native-save.md
key-decisions:
  - Keep all 114 current rights candidates in the path set; record exact bytes, notice, and source ancestry for each first-party item.
  - Keep the 512 MiB history bound and local refs unchanged; run final history qualification on the isolated sanitized publication head in 07-08.
  - Bind the example test's unserved localhost port-9 proxy finding to the exact source path and digest; changed bytes and other inputs remain scanned.
patterns-established:
  - Hashes and scan results identify bytes and scanner coverage; they do not establish legal redistribution permission.
  - A sample-owned helper records its pinned origin, current bytes, owner, and drift-review duty without claiming continued implementation identity.
requirements-completed: [] # DEL-06 remains pending until 07-08 actual protected delivery.
coverage:
  - id: D1
    description: Current rights inventory and extracted source/SDK archives have exact path, digest, notice, and source provenance closure.
    verification:
      - kind: unit
        ref: tests/workflow/test_public_content.py (27 tests)
        status: pass
      - kind: integration
        ref: tests/consumers/test_release_consumer.py (22 tests; source and SDK archive checks)
        status: pass
      - kind: other
        ref: python3 tools/verify_playable.py --check-docs
        status: pass
      - kind: integration
        ref: python3 tools/verify_sdk.py --suite save (source dea230a6; 7/7 named CTests)
        status: pass
    human_judgment: false
metrics:
  duration: 35min
  completed: 2026-10-28
status: complete
---

# Phase 07 Plan 07: Usable source-bound SDK delivery Summary

The full 114-path current rights inventory now binds exact bytes, notices, and source provenance, and the source and SDK archive consumers pass.

## Performance

- **Duration:** approximately 35 minutes; the exact pre-RED start time was not persisted.
- **Started:** before the RED evidence commit at `f21b5b4c` (`2026-10-28T17:48:45Z`).
- **Completed:** 2026-10-28.
- **Tasks:** 1.
- **Files modified:** 14 unique project and planning files, including the final summary and active metadata.

## Accomplishments

- Reconciled all 114 current rights-candidate paths. The 19 previously missing paths now have affirmative first-party MIT records with exact digests, matching source revisions, and the repository `LICENSE` notice. All current candidate rows match their bytes; vendored notices and upstream source pins remain intact.
- Refreshed the persistence fixture manifest for all 20 save-source inputs and all 20 frontend-phase source fingerprints. Added source and rights provenance for the 6,709-byte original persistence guest and its synthetic base recipe.
- Recorded the example host helper's two exact origin files at `a73a9f543d8743896a5e4b7d2b28d0189f3e94c8`, the two current sample files, Glueyneo Maintainers ownership, MIT notice, and future drift-review duty.
- Hardened inventory and archive row validation before map construction; reject boolean schemas, malformed or mixed rows, unsafe/noncanonical paths, stale digests, duplicate archive rights paths, and limits exceeded. Added source file-count, archive-member, per-file, and aggregate byte boundary controls.
- Documented scanner limits and blind spots, emulator-only oracle scope, the difference between byte identity and rights, and the required final source/history refresh before 07-08 publication.
- Refreshed the active native-save source-identity contract to the current measured identity `004106918669b66db881d97bc86c1823556e1e02c4e535d4f3160013ddcf7976`; retained the earlier accepted `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd` measurement in its Phase 05 records and historical result row.

## Task Commits

1. **RED:** `f21b5b4c` — add the failing complete-current-inventory test and its captured evidence.
2. **GREEN:** `dea230a6` — close the current rights path set, provenance, scanner guards, and documentation.
3. **Source fingerprint reconciliation:** `8883c2fa` — bind the refreshed native-save oracle and frontend documentation fingerprints.
4. **Rights source ancestry:** `02840660` — bind first-party rows to matching commits in the checked `HEAD` ancestry.

The plan metadata commit is separate from the four measured task commits.

## Files Created/Modified

- `tools/public_content.py` — strict shared rights-row validation and explicit source-count bound; refreshed exact-byte source dispositions.
- `tests/workflow/test_public_content.py` — complete path-set, malformed-row, resource-boundary, and original provenance controls.
- `tests/consumers/test_example_docs.py` — explicit local offline proxy test fixture with unchanged unreachable loopback behavior.
- `docs/rights-inventory.md` — complete 114-candidate exact source and notice inventory with ancestor revisions.
- `tests/fixture/rights-manifest.json` — current frontend/save fingerprints and original guest/helper source provenance.
- `tests/fixture/ORACLE.md` — emulator-only persistence fixture ancestry and helper-copy provenance.
- `docs/public-content.md` — scanner bounds, detector limitations, narrow local test canary disposition, and final-refresh duty.
- `docs/native-save.md` — refreshed current source identity after same-command Darwin observation.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-06-SUMMARY.md` — preserved the original D1 failure and added the evidence-backed current pass.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/deferred-items.md` — resolved current archive/save-doc findings and recorded the bounded 07-08 history scan obligation.

## TDD Gate Compliance

- **RED:** `test_complete_current_inventory_matches_current_candidate_paths` ran and failed on the intended exact-set assertion: 95 declared rows versus 114 current candidates, with the 19 missing paths identified. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK`; semantic inspection confirmed the target executed and failed only on the planned missing-inventory behavior. Evidence is committed at `07-07-01-RED-EVIDENCE.json`.
- **GREEN:** the inventory and scanner implementation followed in `dea230a6`; the final public-content controls pass 27/27 and release-consumer integration passes 22/22.
- **REFACTOR:** no separate refactor commit was needed. Two later documentation commits bind the changed source bytes to exact committed revisions; final controls still pass.

## Verification

- **Pass:** `NO_COLOR=1 python3 tests/workflow/test_public_content.py` — 27/27.
- **Pass:** `NO_COLOR=1 python3 tests/consumers/test_release_consumer.py` — 22/22; the run rebuilt and scanned the actual source and SDK archives.
- **Pass:** `NO_COLOR=1 python3 tools/verify_playable.py --check-docs` — Phase 04 documentation/source revision gate passed with the final rights rows bound to current `HEAD` ancestors.
- **Pass:** `NO_COLOR=1 python3 tools/verify_sdk.py --suite save` at source `dea230a6` — 7/7 named CTests, 2,182 assertions, 881 save contract assertions, and 19 regenerated Darwin documentation observations with 1,308 assertions. The measured source identity is the value now in the active native-save contract.
- **Historical failures preserved:** the initial release-consumer run was 21/22 with `rights-path-set`; two subsequent runs were 21/22 with a source `private-url` canary in the example test and then a literal URL in scanner documentation. The exact test canary is now path-and-digest-bound, its documentation avoids a complete URL, and the final run is 22/22. The first public-content test run also exposed the stale `retroarch_smoke.py` source disposition; its exact current digest is now bound and the final suite passes.
- **Historical failure resolved:** the first broad save run found `docs/native-save.md` still named source identity `ce644f72…` while the same-command current Darwin observation computed `00410691…`. The active row was refreshed only after rerunning the full save suite successfully. The prior accepted identity remains preserved in Phase 05 records.
- **Historical failure resolved:** the first strict docs check selected a matching but non-ancestor local source revision for `tests/chips/Z80-ADMISSION.md`. All 78 first-party rows now use matching `HEAD` ancestors; the 36 vendored rows retain their upstream pins, and the strict docs check passes.
- **Bounded history outcome:** `python3 tools/verify_sdk.py --suite public-content` and direct `tools/public_content.py --history-revision HEAD` fail closed with `history-total-limit` because reachable local history exceeds the existing 512 MiB aggregate byte limit. No content finding was reported before the bound stopped scanning. The limit and local refs were left unchanged. This is not a full-history pass.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Correctness] Rebound the stale current-source false-positive fingerprint.**

- **Found during:** final scanner regression run.
- **Issue:** the `retroarch_smoke.py` source disposition referred to older bytes and no longer matched its current source.
- **Fix:** updated the exact current digest; other paths and changed bytes remain scanned.
- **Files modified:** `tools/public_content.py`.
- **Verification:** `test_current_source_dispositions_bind_path_bytes_and_rule` passes in the 27-test suite.
- **Committed in:** `dea230a6`.

**2. [Rule 1 - Blocking source scan] Bound the offline test proxy canary to its exact source bytes.**

- **Found during:** source archive integration.
- **Issue:** the offline guide test's unreachable loopback proxy was correctly detected as a private-network URL in source.
- **Fix:** retained the explicit unserved localhost port, added one exact path-and-digest disposition with a clear reason, and documented that changed bytes or another input remain scanned.
- **Files modified:** `tests/consumers/test_example_docs.py`, `tools/public_content.py`, `docs/public-content.md`, `docs/rights-inventory.md`.
- **Verification:** final source/SDK archive scan passes in the 22-test release-consumer run; detector controls still reject changed bytes and other locations.
- **Committed in:** `dea230a6`, `02840660`.

**3. [Rule 3 - Blocking documentation validator] Refreshed the active save-source identity from current observed inputs.**

- **Found during:** `python3 tools/verify_sdk.py --suite save`.
- **Issue:** native-save docs recorded an identity for older save-source bytes, so the broad shared documentation validator rejected the current observation.
- **Fix:** updated the active identity after the same-command Darwin run regenerated its current source identity and documentation observations; kept the earlier accepted record in Phase 05 evidence.
- **Files modified:** `docs/native-save.md`, `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`.
- **Verification:** the rerun passed 7/7 CTests and the full save documentation observation gate.
- **Committed in:** `8883c2fa`.

**Total deviations:** 3 directly related corrections. No dependency, release path, or scanner bound was added.

## Issues Encountered

- The all-local-ref scanner and the explicit local `HEAD` scanner stop at the configured 512 MiB history byte limit. The current source archive and source/SDK archive checks pass; 07-08 must run a fresh scan at the exact isolated sanitized intended-publication head, including final archives and supplied logs after all later edits. Private local history remains outside publication.
- The source digest and inventory record are evidence about bytes and provenance; neither proves legal permission. No legal-rights conclusion is made here.
- BUILD-05 and DEL-06 remain pending. This plan closes current source/archive rights closure but does not claim final delivery or a complete Phase 07.

## Next Phase Readiness

Plan 07-07 is complete and committed. Phase 07 remains incomplete; BUILD-05 and DEL-06 remain pending. After the user continues, execute Plan 07-08 with `$gsd-execute-phase 07 --ws cpu-bus-diagnostic-sdk-alpha`. Its final sanitized-history/source scan and actual protected delivery remain outstanding; no public push or release occurred in this plan.

---
*Phase: 07-usable-source-bound-sdk-delivery*
*Completed: 2026-10-28*

## Self-Check: PASSED

- Summary and RED evidence files exist at the required workstream phase path.
- The RED, GREEN, save-provenance, and exact-ancestry commits are ancestors of the current plan head.
- The final rights inventory and strict source-revision check passed; current archive and scanner-control results are recorded above.
- No implementation stubs were found; the `placeholder` strings are intentional constructed privacy-detector canaries.
