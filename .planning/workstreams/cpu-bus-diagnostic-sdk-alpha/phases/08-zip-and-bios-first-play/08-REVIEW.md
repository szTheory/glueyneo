---
phase: 08-zip-and-bios-first-play
reviewed: 2026-12-11T15:28:57Z
depth: standard
files_reviewed: 5
files_reviewed_list:
  - docs/rights-inventory.md
  - tools/public_content.py
  - tools/workflow/phase08_completion.py
  - tests/workflow/test_phase08_completion.py
  - tests/fixture/rights-manifest.json
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
  necessity: 0
status: issues_found
---

# Phase 08: Code Review Report

**Reviewed:** 2026-12-11T15:28:57Z
**Depth:** standard
**Files Reviewed:** 5
**Status:** issues_found

## Summary

Reviewed the complete change set of gap-closure plan 08-16 (`f278a25c`, `d3479f09`, `746e4e7c`, `6fe53bf4`, plus the plan closeout). The changes refresh rights/provenance fingerprints, delete two dead source dispositions, extend the coverage-only plan allowlist through 08-16, and rebind the frontend manifest to current bytes.

I independently re-derived every changed identity rather than trusting the commit messages:

- All 123 rows of `docs/rights-inventory.md` match the checked-head bytes; every non-`third_party/` row's `source_revision` blob holds the recorded SHA-256 and is an ancestor of HEAD (`third_party/` rows correctly cite upstream commits).
- All 20 changed `frontend_continuation.source_files` / `mvs_save_fixture.assertion_sources` rows hold the recorded byte count and digest at their cited revision and at HEAD. The manifest source set is exactly the 70-path `FRONTEND_PHASE_SOURCE_FILES` constant, with `tests/sdk/test_state_exchange.py` removed (a narrowing, not a widening).
- The two deleted `SOURCE_FINDING_DISPOSITIONS` keys are stale (current bytes yield `findings: []`), so removal tightens the scanner; the remaining zlib dispositions still bind their exact bytes.
- The allowlist extension accepts exactly 08-01..08-16 (all 16 canonical plan files exist) and still refuses 08-17/08-99; `reconcile`/`check` keep every Phase 08 requirement Pending and set empty coverage/completion arrays.
- Gate runs: `validate_repository_inventory` passed (123 items); `fixture_source_identity_errors(root, root, "HEAD")` returned `[]`; `validate_frontend_phase_provenance_contract` returned 82; the focused `test_public_content`, `test_phase08_completion` (18 tests) and `RightsRevisionTest` (10 tests) suites passed; `phase08_completion.py check --plan 08-16` passed. All six requirements remain Pending and no requirement was completed.

No acceptance threshold was relaxed and no requirement was completed. One pre-existing data defect remains in the reviewed manifest (below).

## Narrative Findings (AI reviewer)

### WR-01: Stale SHA-256/byte records in nested manifest sections no longer match the committed files

**File:** `tests/fixture/rights-manifest.json:129`, `tests/fixture/rights-manifest.json:188`, `tests/fixture/rights-manifest.json:195`
**Issue:** Three nested source records still carry fingerprints from October 2026 that do not hold the current bytes:

| JSON location | Recorded | Current HEAD |
|---|---|---|
| `sound_fixture.supporting_sources[1]` (`src/mvs/mvs_bus.c`, line 129) | `7ee70aa4…`, 46279 bytes | `d3e049da…`, 47535 bytes |
| `sound_fixture.native_state_witness.fixture_source` (`tests/sdk/state_fixture.h`, line 188) | `72ce83de…`, 15011 bytes | `4c995cd5…`, 19310 bytes |
| `sound_fixture.native_state_witness.assertion_source` (`tests/sdk/test_state.c`, line 195) | `c5f39a73…`, 30641 bytes | `c1d4d7de…`, 47845 bytes |

The recorded blobs were last current at `3dffd011` (2026-10-25), `186754aa` (2026-10-26) and `1c39e1c1` (2026-10-28) respectively. These rows predate this change and were not part of 08-16's enumerated 17+3 stale rows, but they remain in a file this plan exists to refresh.

The reason they survived is that `tools/verify_playable.py::_fixture_source_records` only treats a record as a verifiable "source identity" when it has both `path` and `source_revision`; a row with `path` + `sha256` + `bytes` but no `source_revision` is silently skipped. `validate_frontend_phase_provenance_contract` only reads `frontend_continuation.source_files`, and `fixture_source_identity_errors` returned `[]`, so the gates are green while the manifest records three digests that are false for the checked tree. This is a latent trap: any future consumer that reads these sections as current-source identities, or any reviewer relying on the manifest as the provenance record, gets wrong bytes.

**Fix:** Either rebind the three rows to the current bytes and a holding ancestor revision (as done for the `source_files` rows), or mark them explicitly historical with a `source_revision` so the existing historical-identity path verifies them. For example, for the mixer row:

```json
{
  "path": "src/mvs/mvs_bus.c",
  "sha256": "d3e049dac14a506eef9e689d8e8880d382dacbc6c2d521db9e65f5f8a460c9f9",
  "bytes": 47535,
  "source_revision": "<ancestor commit holding these bytes>",
  "license": "MIT",
  "role": "Glueyneo runtime mixer, fixed-point coefficient table, and streaming converter."
}
```

Do the same for `tests/sdk/state_fixture.h` and `tests/sdk/test_state.c`, or add the missing `source_revision` binding so `_fixture_source_records` checks them. If these are intentionally frozen historical identities, record the holding revision so the gate proves it rather than trusting an unverified digest.

---

### Prior review provenance — retained

The prior version of this canonical report was the 2026-11-11 documentation gate (README.md, docs/first-play.md, docs/mvs-media.md, docs/releasing.md; clean). Earlier runtime/provenance and 47-/63-path reviews remain historical and are not re-presented as re-reviewed by this 08-16 increment. This report's file list and counts refer only to the five 08-16 files above.

---

## Disposition — 2026-12-12

WR-01 is fixed. The three nested records now carry the current bytes and a holding `source_revision` that the gate can verify:

- `src/mvs/mvs_bus.c` — `d3e049da…`, 47,535 bytes, `0c6473ae…` (blob re-hashed and matches).
- `tests/sdk/state_fixture.h` — `4c995cd5…`, 19,310 bytes, `5a5b41db…` (blob re-hashed and matches).
- `tests/sdk/test_state.c` — `c1d4d7de…`, 47,845 bytes, `06d29cef…` (blob re-hashed and matches).

No other finding is open. The Phase 08 verification (43/43) and the docs/rights gates pass on the current tree; the former README consumer-contract advisory is also closed (`test_separate_support_matrices` passes).

---

_Reviewed: 2026-12-11T15:28:57Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Disposition: 2026-12-12_
_Depth: standard_
