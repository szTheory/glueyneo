---
phase: 08-zip-and-bios-first-play
plan: "16"
subsystem: testing
tags: [rights-inventory, provenance, phase08-gap, coverage-only, source-identity]

# Dependency graph
requires:
  - phase: 08-15
    provides: Current native-save documentation identity and coverage-only plan bookkeeping through 08-15.
provides:
  - Current-tree rights inventory rows for the four stale rights candidates.
  - An audited source-finding disposition set that matches the current source bytes.
  - A frontend-continuation manifest exactly equal to FRONTEND_PHASE_SOURCE_FILES with current fingerprints.
  - Coverage-only execute bookkeeping that accepts plan 08-16 and refuses 08-17.
affects: [phase-08-verification, frontend-consumer, rights-inventory, release-consumer]

# Actuals (#2632), measured from the realized task diff on the chars/4 scale.
actuals:
  tokens: 8555
  tasks: 3
  commits: 4
commits: 4
plan_head_before: edbfdfad2927ba8571a55b0a2d181888ff21359e
plan_head_after: 6fe53bf4fa101386cb0d15d253d75088cae75dd6

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Rights rows bind exact current SHA-256 to an immutable revision whose blob holds those bytes.
    - Dispositions exist only while the current bytes still produce the recorded benign finding class.
    - The frontend source manifest is the exact phase constant; the manifest is corrected, never the constant widened.

key-files:
  created: []
  modified:
    - docs/rights-inventory.md
    - tools/public_content.py
    - tools/workflow/phase08_completion.py
    - tests/workflow/test_phase08_completion.py
    - tests/fixture/rights-manifest.json

key-decisions:
  - Delete the two superseded source dispositions instead of rebinding them; the current bytes produce no finding.
  - Remove tests/sdk/test_state_exchange.py from the frontend source set on recorded Phase 04/09 evidence rather than widening FRONTEND_PHASE_SOURCE_FILES.
  - Set the docs/first-play.md row provenance to the allowed selected-profile player-guide string without changing the file bytes.
  - Exclude the full-history public_content CLI because reachable history exceeds MAX_TOTAL_BYTES; cover the same shipped-bytes check with the direct inventory assertion.
  - Keep plan coverage/completion arrays empty and all six Phase 08 requirements Pending.

requirements-covered: []
requirements-completed: []

# Metrics
duration: 7min
completed: 2026-12-11
status: complete
---

# Phase 08 Plan 16: Current-Tree Rights and Provenance Gap Closure Summary

**Restored the exact source-byte, disposition, and frontend-provenance bindings for G-08-3 without widening the Phase 06/08 source set or changing any requirement outcome.**

## Performance

- **Duration:** ~7 min
- **Started:** 2026-12-11T15:05Z (approx.)
- **Completed:** 2026-12-11T15:13Z
- **Tasks:** 3
- **Files modified:** 5

## Accomplishments

- Refreshed the four stale rights-inventory rows to current SHA-256 and immutable holding revisions.
- Re-audited the two disposition subjects with the real scanner and deleted the two superseded keys.
- Extended execute bookkeeping to accept plan 08-16 while refusing 08-17 and later.
- Rebound every stale frontend/assertion manifest row and removed the out-of-scope `test_state_exchange.py` row.
- Ran all five verifier-facing gates green on the committed tree.

## Task Commits

1. **Task 1: Refresh stale rights rows and remove superseded dispositions** — `f278a25c` (fix)
2. **Task 2: Extend execute bookkeeping through coverage-only plan 08-16** — `d3479f09` (chore)
3. **Task 3a: Rebind manifest source rows** — `746e4e7c` (fix)
4. **Task 3b: Bind manifest inventory row to final manifest commit** — `6fe53bf4` (fix)

## Refreshed Rights-Inventory Rows (Task 1)

| Path | Bytes | SHA-256 | source_revision |
|---|---|---|---|
| tests/libretro/retroarch_smoke.py | 666052 | 3cab9c898858d09196956289889693d3e2f9c8719669c71959d58b0b1e382404 | e8b69aa1c7ed9f35973e2aa30b2d596b10f5404a |
| tests/libretro/test_retroarch_smoke.py | 592510 | 273b71441bbdfa3f6c952f7e62695a56e3f2dc868832d2e0ba2cdf5953dc0210 | 1b83e438e7c618a8c0d9c4ba1a55b43ab9cea84a |
| tests/mvs/test_mvs.c | 392894 | 5ffd9491bca95958daacd0b669e96228b35e98a37422683ebe684167155601ed | 0c4e968fc551bc44652f11e28dbf932d53160d61 |
| tests/owned_cpu/ORACLE.md | — | 31c99d6702e17a13480097fa485f98fa9721fc48a4e26aa4b15864a89f4a80c7 | 338dd8cd343ce9f328de46045096a5b210392e77 |
| tests/fixture/rights-manifest.json (final) | — | ef23a38a318b1a6a00edd659d43c0fa8a122942fbf689a4bda9def80f65133ee | 746e4e7c90440bc0d1c2ac38ae67272f5429ad69 |

Every cited revision was verified to hold exactly the current bytes (`git show <rev>:<path>` SHA-256 match).

## Manifest Rows Refreshed in Task 3

17 pre-existing stale rows plus 3 plan-edited rows, all verified against `git show <rev>:<path>`:

| Path | Bytes | SHA-256 | source_revision | Section |
|---|---|---|---|---|
| CMakeLists.txt | 93838 | ded76e4fdc4438dab2f5abde30fc73887754a5eea3401b2df97f3c4238c94368 | 0c4e968fc551bc44652f11e28dbf932d53160d61 | frontend + assertion |
| docs/first-play.md | 10734 | 422a03bd9dc16660b7d20308bc43206772de097988e440f82c066eb5a7edd50e | 0c4e968fc551bc44652f11e28dbf932d53160d61 | frontend |
| docs/mvs-media.md | 259112 | 6a226e693c67675e1b7efd88c3e42a0ba978f0b2d782edff3bcba6f4879de3af | 0c4e968fc551bc44652f11e28dbf932d53160d61 | frontend |
| docs/ownership-and-errors.md | 21044 | 19f71b758d863e3965346f5a98506e6b12b079f9a87c49602fbae5a0a2898105 | 0c4e968fc551bc44652f11e28dbf932d53160d61 | frontend |
| src/host/mvs_archive.c | 82539 | 7dbe3ad4875271d1b6e5f8ae1bc69dd040b44167e0ed366ebeabed4b04d06c16 | 0c4e968fc551bc44652f11e28dbf932d53160d61 | frontend |
| src/instance.c | 316941 | 0e313adf515389ff1e050e551fdae300f5db94e74b3946d8e3bf51e10fe996cb | 0c4e968fc551bc44652f11e28dbf932d53160d61 | frontend + assertion |
| src/libretro/libretro_core.c | 68415 | d6b065099c0af2a583340b4eb94f4f8ab472c093e09aa2ad871312fc62c768be | 0c4e968fc551bc44652f11e28dbf932d53160d61 | frontend |
| tests/libretro/retroarch_smoke.py | 666052 | 3cab9c898858d09196956289889693d3e2f9c8719669c71959d58b0b1e382404 | e8b69aa1c7ed9f35973e2aa30b2d596b10f5404a | frontend |
| tests/libretro/test_lb2_frontend.py | 506345 | 2e0a1a839d4157f3a1660100749d335b8a4ea42458c32c1cfcd676d67be941b8 | 1d6f4e84855c07cfe2d2a9e78bba8c459ea9f400 | frontend |
| tests/libretro/test_retroarch_smoke.py | 592510 | 273b71441bbdfa3f6c952f7e62695a56e3f2dc868832d2e0ba2cdf5953dc0210 | 1b83e438e7c618a8c0d9c4ba1a55b43ab9cea84a | frontend |
| tests/mvs/test_mvs.c | 392894 | 5ffd9491bca95958daacd0b669e96228b35e98a37422683ebe684167155601ed | 0c4e968fc551bc44652f11e28dbf932d53160d61 | frontend |
| tools/mvs/qualify_local_lb2.py | 634599 | 3cb971a60706c490e40d438c255af55f7ddeb129be1676b9a6ca473a42c8e275 | 1d6f4e84855c07cfe2d2a9e78bba8c459ea9f400 | frontend |
| tools/verify_sdk.py | 215925 | 1e9c598eb1ac2ce8385adc4ab4cf275cf36ef83565920b90c37bf5b0c1d475f6 | 1d6f4e84855c07cfe2d2a9e78bba8c459ea9f400 | frontend + assertion |
| include/glueyneo/glueyneo.h | 25393 | 8501c02d48f1e22cedf12cb3b68beaceef9a115983af9b0db87cf0e831a63bf7 | 0c4e968fc551bc44652f11e28dbf932d53160d61 | assertion |
| tools/public_content.py (Task 1) | 52306 | 5310f97a49fcb6648f8c4d9bfc364bd1ee8fa7ea03160f467bdb89864ca0ddc6 | f278a25c86416e3b1dda3c80c6c081c80f00bd8e | frontend |
| tools/workflow/phase08_completion.py (Task 2) | 27163 | d3f61d79e5c43f5003d915c133c3ae1355abdf5c5f14500c26149577c129637b | d3479f09f175e13e89544e81465ec5803d67a29d | frontend |
| tests/workflow/test_phase08_completion.py (Task 2) | 39286 | 97692f1f2de2caaae47916346e35439eed794c82a5645a53852e433ff1ebab77 | d3479f09f175e13e89544e81465ec5803d67a29d | frontend |

No other source row, provenance string, license, notice, role, private-scene, pinned-frontend, ancestry or historical-result field was altered.

## Disposition Re-Audit (Task 1)

Ran the real scanner on the two disposition subjects:

- `tests/libretro/retroarch_smoke.py` → findings `[]`, dispositions `[]`
- `tests/consumers/test_example_docs.py` → findings `[]`, dispositions `[]`

Both stale keys (`804e015c…` and `5dcfdcf1…`) were deleted rather than rebound. zlib entries, `HISTORY_FINDING_DISPOSITIONS`, third-party rows and unrelated source rows were untouched.

## docs/first-play.md Provenance Choice

The row now carries exactly: "Original Glueyneo selected-profile player guide for bounded LB2 loading, controls, and save/state boundaries; no commercial media, BIOS payloads, or private captures." This is an allowed string in `tools/verify_sdk.py`'s `validate_frontend_phase_provenance_contract` and truthfully describes the guide (bounded Last Blade 2 profile alongside build/install, BIOS roles, ordinary ZIP loading, controls, SRAM-vs-state and recovery). Only the manifest provenance text changed; the file bytes are unchanged at 10734 bytes / `422a03bd…`.

## tests/sdk/test_state_exchange.py Removal Decision

Removed from `frontend_continuation.source_files` on recorded evidence:

- Created by Phase 04 commit `22c7acff` as the native SDK fresh-process state-exchange witness.
- Used by `tools/mvs/qualify_local_state.py`; modified by Phase 09 plans 09-02 and 09-05.
- Its provenance describes native-witness seed-placement, suffix-memory and malformed-request controls, not Phase 06/08 frontend continuation.
- Its provenance string is not in verify_sdk's allowed `public_provenance` set.

The manifest is therefore the superset to remove; `FRONTEND_PHASE_SOURCE_FILES` stays un-widened. The frontend source set now exactly equals the 70-path constant.

## Gate Results (committed tree)

| Gate | Result |
|---|---|
| `fixture_source_identity_errors(root, root, "HEAD")` | `[]` |
| `validate_frontend_phase_provenance_contract` | 82 |
| `validate_repository_inventory` | passed, 123 items |
| `python3 tests/workflow/test_public_content.py` | 31 tests OK |
| `python3 -m unittest tests.workflow.test_phase08_prohibitions` | 13 tests OK |
| release-consumer archive rebuild/relocate test | 1 test OK |
| `tests.tools.test_verify_playable.RightsRevisionTest` | 10 tests OK |

The full-history `python3 tools/public_content.py --root .` CLI was intentionally not run: its default scan uses `_git_history(root, "--all")`, and this repository's reachable blob bytes (~1.12 GB) exceed `public_content.MAX_TOTAL_BYTES` (512 MiB), so it raises `history-total-limit` and exits 2 on any correct tree. The direct `validate_repository_inventory` call performs the same shipped-bytes check without the unbounded history scan; no depth-1 clone or limit widening was used to force the CLI green.

## Deferred Advisory: README Release-Status Sentence

The README release-status wording is stale against player prereleases v0.3.0-player.1 through v0.4.0-player.1. It is deferred because it is a live documentation contract: `tools/verify_playable.py` and `tests/consumers/check_package.py` require exact phrases. A correct follow-up must update `README.md`, `docs/first-play.md`, `tools/verify_playable.py`, `tests/consumers/check_package.py`, their tests, and the four frontend-manifest rows. Exact intended claim: source-bound player prereleases v0.3.0-player.1 through v0.4.0-player.1 with matching core/info files, clearly labeled prereleases; Linux/DEL-08 gameplay unverified; source build supported; no game/BIOS files included; full-package publication remains a separate shipping gate. This does not block DOC-04 and is not a Phase 08 gap.

## Deviations from Plan

None. Plan executed exactly as written. The stale-row enumeration at execution matched the plan's expected 17 pre-existing plus 3 plan-edited rows (20 total).

## Phase Status

All six Phase 08 requirements remain Pending. DEL-07 remains verified by its published prerelease evidence and its separate shipping boundary is unchanged. Publication is untouched. Phase 09 Plan 09-05 remains incomplete; Phase 10 remains blocked.

## Self-Check: PASSED

- `docs/rights-inventory.md`, `tools/public_content.py`, `tools/workflow/phase08_completion.py`, `tests/workflow/test_phase08_completion.py`, `tests/fixture/rights-manifest.json` all exist.
- Commits `f278a25c`, `d3479f09`, `746e4e7c`, `6fe53bf4` are ancestors of HEAD.
