---
phase: 10-downloaded-player-proof-and-libfuturo-handoff
plan: "03"
subsystem: provider-handoff
tags: [host-01, del-08, libfuturo, handoff, contract-test, rights, phase-report]
requires:
  - "10-01"
  - "10-02"
provides:
  - "Pinned libfuturo provider handoff with 12-function mapping and 8 required extensions"
  - "Contract regression protecting the pin, symbols, extensions, save modes and GNSV lifecycle"
  - "Final Phase 10 report covering DEL-08 and HOST-01 with gate results and explicit limits"
affects:
  - "HOST-01"
  - "DEL-08"
tech-stack:
  added: []
  patterns:
    - "Docs-only pinned provider handoff cited as libfuturo@<pin>:<path>"
    - "Contract test parses the handoff for pin, symbols, extensions, constants and save lifecycle"
    - "Rights rows rebound to the source commit before the docs and frontend gates"
key-files:
  created:
    - docs/libfuturo-handoff.md
    - tests/consumers/test_libfuturo_handoff.py
    - 10-PHASE-REPORT.md
  modified:
    - README.md
    - docs/testing.md
    - docs/sdk-examples.md
    - tools/public_content.py
    - tests/consumers/test_phase10_report.py
    - docs/rights-inventory.md
    - tests/fixture/rights-manifest.json
key-decisions:
  - "Pinned the handoff to libfuturo 3986194f and cited only libfuturo@<pin>:<path>, with no repository URL."
  - "Mapped all 12 lf_* functions and named the 8 required libfuturo-side extensions, including the historical-SRAM vs preserve-current distinction and the GNSV receipt/ack lifecycle."
  - "Completed the rights refresh inside task 2, before the task-2 docs gate, per the execution note that the docs/frontend gates must run on the committed rights state."
  - "Extended the report regression to scan both 10-DEL08-REPORT.md and 10-PHASE-REPORT.md for forbidden paths and captures."
actuals:
  tokens: 8124
  tasks: 3
  commits: 5
  plan_head_before: 4426d176e5cbe9ccd9166d2306202ebe33fb5614
  plan_head_after: fd20f91541d4d1308308e941b03ebd47bf6a410c
duration: "~14 min"
completed: 2026-12-12
status: complete
---

# Phase 10 Plan 03: Libfuturo Handoff and Final Report Summary

**Supplied a source-linked libfuturo provider handoff pinned to `3986194f`, protected it with a contract test, and wrote the final Phase 10 report covering DEL-08 and HOST-01 with exact gate results and explicit limits.**

## Performance

- **Duration:** ~14 min (2026-12-12T19:17Z to 2026-12-12T19:31Z)
- **Tasks:** 3
- **Tracked commits:** 5
- **Tracked files modified:** 10

## Accomplishments

- Added `docs/libfuturo-handoff.md`, pinned to
  `3986194fecd41c8e45f7cf0e6d9f2b618898d567`. It maps all twelve `lf_*`
  functions, names the eight required libfuturo-side extensions, records the
  `202752`-cycle `12000000` Hz frame budget, `15625/264` Hz cadence,
  `320x224` XRGB8888 video, 48 kHz stereo S16 audio with `812` frames per
  frame, and the 96-byte plus `65536`-byte durable save envelope.
- Recorded the historical-SRAM (`block_sram_overwrite=false`) versus
  preserve-current (`block_sram_overwrite=true`) distinction and the GNSV v1
  export/receipt/ack lifecycle. A rejected import, restore or ack does not copy
  SRAM or clear the dirty state.
- Added `tests/consumers/test_libfuturo_handoff.py` with nine tests covering the
  exact pin, all twelve symbols, all eight extensions, the cadence and size
  constants, the SRAM-mode distinction, the GNSV lifecycle, the private-URL and
  private-path prohibitions, and the README/testing links. The optional
  `LIBFUTURO_ROOT` checkout check is skipped when the variable is unset.
- Linked the handoff from `README.md`, `docs/testing.md` and
  `docs/sdk-examples.md` without claiming actual libfuturo support, and
  classified the new test as original test source in `tools/public_content.py`.
- Wrote `10-PHASE-REPORT.md` covering DEL-08 and HOST-01, the release and
  delivered-route identities, the Phase 08 unavailable outcome, the five Phase
  09 pass outcomes, the settled-source versus earlier-campaign distinction, the
  source-archive handoff exclusion, the gate results and the explicit limits.
- Extended `tests/consumers/test_phase10_report.py` so both reports are scanned
  for forbidden paths and captures, and so the final report's limits,
  settled-source label and archive exclusion are asserted.

## Task Commits

1. **Task 1: Write the pinned libfuturo provider handoff** — `33138557` (feat).
2. **Task 2: Pin the handoff with a contract test and link it** — `c4661fe1`
   (feat), `6946c500` (rights manifest rows), `8c501d4a` (inventory outer row).
3. **Task 3: Refresh rights and provenance and write the final phase report** —
   `fd20f915` (feat/report; the rights refresh was completed in Task 2 before
   the docs gate).

## Files Created/Modified

- `docs/libfuturo-handoff.md` — pinned provider handoff and extension list.
- `tests/consumers/test_libfuturo_handoff.py` — handoff contract regression.
- `10-PHASE-REPORT.md` — final Phase 10 report.
- `README.md`, `docs/testing.md`, `docs/sdk-examples.md` — handoff links and
  provider routing.
- `tools/public_content.py` — classify the new test as original test source.
- `tests/consumers/test_phase10_report.py` — dual-report privacy and final
  report completeness checks.
- `docs/rights-inventory.md`, `tests/fixture/rights-manifest.json` — refreshed
  rows for `README.md`, `docs/testing.md`, `tools/public_content.py` and the
  manifest outer row.

## Decisions Made

- The handoff cites only `libfuturo@<pin>:<path>` and carries no repository URL
  or SSH remote; the contract test rejects all URL forms.
- The rights refresh was split into a source commit, a manifest-row commit and
  an inventory-outer-row commit so each row cites a commit that holds its
  recorded bytes.
- The final report names the earlier Phase 09 campaign hash once, in the
  provenance paragraph, and refers back to it elsewhere, so the strict
  single-occurrence regression stays meaningful for both reports.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Completed the rights refresh inside Task 2**
- **Found during:** Task 2 gate preparation
- **Issue:** Task 2's `python3 tools/verify_playable.py --check-docs` compares
  the refreshed `README.md`, `docs/testing.md` and `tools/public_content.py`
  bytes against the nested frontend rights rows. Without the refresh the gate
  fails with stale fingerprints.
- **Fix:** Committed the source changes, then the manifest rows, then the
  inventory outer row, and ran the task-2 gates on that committed state, as the
  execution note directs. Task 3 then had no remaining rights changes.
- **Files modified:** `tests/fixture/rights-manifest.json`,
  `docs/rights-inventory.md`
- **Verification:** `verify_playable.py --check-docs` prints
  `Phase 04 documentation gate passed.`
- **Committed in:** `6946c500`, `8c501d4a`

## Issues Encountered

- The optional `LIBFUTURO_ROOT` checkout check is skipped because the variable
  is unset; the pinned revision is still asserted from the handoff text.
- The full frontend suite took about 396 seconds and ran in the background; it
  exited 0 with 15 CTest cases, 1,941 assertions and no `FAILED` line.

## User Setup Required

None.

## Next Phase Readiness

- HOST-01 is covered by the pinned handoff and its contract regression.
- DEL-08 is summarized in `10-PHASE-REPORT.md` and fully evidenced in
  `10-DEL08-REPORT.md`.
- All final gates pass on the committed tree. No libfuturo support, Linux
  gameplay or stable package publication is claimed.

---

*Phase: 10-downloaded-player-proof-and-libfuturo-handoff*
*Completed: 2026-12-12*

## Self-Check: PASSED

- All created files exist on disk.
- All five task commits are ancestors of HEAD.
