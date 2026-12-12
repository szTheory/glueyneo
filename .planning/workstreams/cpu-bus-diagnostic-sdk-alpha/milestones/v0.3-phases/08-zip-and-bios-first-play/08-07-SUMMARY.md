---
phase: 08-zip-and-bios-first-play
plan: "07"
subsystem: packaging-release
tags: [libretro, release-manifest, github-actions, python, source-identity]
requires:
  - phase: 08-05
    provides: Existing optimized static install, source/archive identity, matching core information, guide, and dependency notices.
provides:
  - Three platform player archives from the existing static Release install tree, with exact member digests and archive sidecars.
  - Schema-v2 source/SDK/player release inventory, exact staged and downloaded asset checks, and schema-v1 historical receipt compatibility.
  - Real relocated player-core system-info evidence bound to the platform archive, source archive, version, and source commit.
affects: [08-08, release-workflow, downloaded-consumer, delivery-receipt]
actuals:
  tokens: 16814
  tasks: 2
  commits: 4
commits: 4
plan_head_before: 6878f6383da39209cd8e81ec5e852cf026a3dd94
plan_head_after: bcb3a05e073b8e79bf6f27d137d33edc3a4dd493
tech-stack:
  added: []
  patterns:
    - Reuse the existing platform static Release install to package the player core without another build lane.
    - Select exact release inventory by manifest schema and bind downloaded sidecars to their player archive bytes.
key-files:
  created: []
  modified:
    - tools/release_manifest.py
    - tests/consumers/check_package.py
    - tests/consumers/test_check_package.py
    - tests/consumers/test_release_consumer.py
    - tools/release_state.py
    - .github/workflows/release.yml
    - tests/consumers/test_delivery_contract.py
    - tests/workflow/test_release_identity.py
    - tests/workflow/test_release_recovery.py
    - docs/releasing.md
key-decisions:
  - Current player releases use the schema-v2 manifest; schema-v1 inventories and historical receipts retain their original validation contract.
  - A staged manifest and draft prove preparation only; DEL-07 stays Pending until the separate protected publication and anonymous-download evidence.
patterns-established:
  - The player consumer loads the extracted core and checks runtime system-info against the matching installed metadata.
  - Delivery evidence binds player archive, core, source archive, source commit, version, and platform identities.
requirements-covered: [DEL-07, DOC-04]
requirements-completed: []
coverage:
  - id: D1
    description: Platform player archive contains the exact optimized install files and loads its relocated real core with matching system-info.
    requirement: DEL-07
    verification:
      - kind: integration
        ref: "python3 tests/consumers/test_release_consumer.py PlayerArchiveTests -v"
        status: pass
    human_judgment: true
    rationale: Local archive and core checks do not establish an actual published release or anonymous public download.
  - id: D2
    description: Existing protected release inventory and consumer evidence carry player archives and digest sidecars while preserving historical receipts.
    requirement: DEL-07
    verification:
      - kind: unit
        ref: "python3 tests/consumers/test_delivery_contract.py --mode unit"
        status: pass
      - kind: unit
        ref: "python3 -m unittest discover -s tests/workflow -p test_release_identity.py"
        status: pass
    human_judgment: true
    rationale: Hosted staging, publishing, and anonymous download were not run; the plan keeps those claims pending.
  - id: D3
    description: Release documentation explains the player archive contents, source binding, and separate publication boundary.
    requirement: DOC-04
    verification:
      - kind: other
        ref: "docs/releasing.md review"
        status: pass
    human_judgment: true
    rationale: This plan documents the package contract; complete player-facing BIOS, ZIP, controls, SRAM/state, and recovery guidance remains broader phase work.
duration: 16min
completed: 2026-10-30
status: complete
---

# Phase 08 Plan 07: Source-Bound Player Packaging Summary

**Three platform player bundles now derive from existing static installs and enter the release contract without claiming publication.**

## Performance

- **Duration:** 16 min (start-to-summary estimate)
- **Started:** 2026-10-31T00:18:12Z
- **Completed:** 2026-10-31T00:34:04Z
- **Tasks:** 2
- **Files modified:** 10

## Accomplishments

- Packaged each platform's Libretro core, matching `.info`, first-play guide, project license, dependency notices, and member digest manifest from the existing optimized static Release install. The source identity is passed into both extracted-source SDK builds; no new build lane was added.
- Extended the current exact release inventory with three player archives and three SHA-256 sidecars. Schema-v2 validation checks every downloaded byte and sidecar; schema-v1 historical release receipts and recovery fixtures retain their previous inventory.
- Added a downloaded-player consumer that extracts the named platform bundle, loads the actual core, verifies runtime system-info against the metadata, and records archive/source/version/platform/core identities for staged and anonymous-published evidence.
- Extended the existing protected workflow's artifact staging and public content scan while keeping consumers read-only and preserving the separate publication gate.

## Verification

- `python3 tests/consumers/test_release_consumer.py PlayerArchiveTests -v` — 5 passed, including a real relocated core load and wrong-platform, stale-identity, missing/extra, duplicate, and traversal controls.
- `python3 tests/consumers/test_check_package.py` — 13 passed.
- `python3 tests/consumers/test_delivery_contract.py --mode unit` — 34 passed, including schema-v1 receipt compatibility and schema-v2 player proof requirements.
- `python3 -m unittest discover -s tests/workflow -p test_release_identity.py` — 9 passed; assembly/recovery fixture verified all seven archives and three player sidecars.
- `python3 -m unittest discover -s tests/workflow -p test_release_recovery.py` — 23 passed.
- `python3 -m unittest tests.consumers.test_release_consumer.ReleaseManifestBoundaryTests -v` — 6 passed, including sidecar/archive digest binding.
- `python3 -m py_compile ...` on changed Python files and `git diff --check` — passed.

Full release-consumer and public-content suites remain sequenced after Plan 08-08 rights closure, as the plan requires. No hosted workflow, public release, tag, push, or shipping action was run. Local checks establish the package and delivery contract, not published availability.

The integration fixture builds from an isolated synthetic source snapshot and proves the packaging/consumer path locally; that fixture is not an intended-publication candidate. The production workflow remains source-bound through its release commit input and manifest identity, but no candidate workflow was launched. Added hosted runtime and runner cost is unmeasured because hosted execution was not started.

## Task Commits

1. **08-07-01: Install and consume a player archive from the existing optimized tree** — `962555e2` (RED test), `22cdcabb` (implementation).
2. **08-07-02: Carry player assets through the protected staged/downloaded release contract** — `d4951af8` (RED test), `bcb3a05e` (implementation).

Plan bookkeeping is committed separately from the task commits.

## Files Created/Modified

- `tools/release_manifest.py` — builds player archives from the static install and writes schema-v2 release inventory.
- `tests/consumers/check_package.py`, `tests/consumers/test_check_package.py`, and `tests/consumers/test_release_consumer.py` — exact player bundle checks and real relocated-core consumer evidence.
- `tools/release_state.py` — schema-aware exact archive inventory, download verification, and player-sidecar checks.
- `.github/workflows/release.yml` — carries all player assets through existing staging and scans all player archives and sidecars.
- `tests/consumers/test_delivery_contract.py`, `tests/workflow/test_release_identity.py`, and `tests/workflow/test_release_recovery.py` — current player evidence and preserved historical receipt/recovery controls.
- `docs/releasing.md` — current asset inventory, package contents, consumer proof, and publication boundary.

## Decisions Made

- The current writer emits schema-v2 inventory, while historical schema-v1 receipts retain their original exact SDK/source contract.
- DEL-07 and DOC-04 are covered by this preparation work, but no Phase 08 requirement is completed from staging or summary evidence.

## Deviations from Plan

### Compatibility test extension

The plan named the release-identity workflow test but not `tests/workflow/test_release_recovery.py`. That recovery suite used a schema-v1 fixture with the current helper's default inventory; it now specifies schema 1 explicitly so historical draft recovery remains tested after current inventory defaults moved to schema 2. The 23-test recovery suite passed.

## Issues Encountered

A newly added consumer proof test initially landed inside the preceding archive test method; the focused player test caught the placement error. The test was moved to its own method and the complete `PlayerArchiveTests` class passed on rerun.

## User Setup Required

None for the local packaging and contract changes. Hosted credentials, dispatch, and publication were not needed or used.

## Next Phase Readiness

Plan 08-07 is complete; Phase 08 is not complete. Independent Plan 08-08 can continue with rights closure. Actual Phase 06 ZIP acceptance remains blocked before launch because macOS keyboard-event authority and process enumeration are unavailable; its accepted firmware baseline is present and no new firmware is needed. DEL-07 remains Pending until the separate protected shipping step proves publication and anonymous downloads.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-30*

## Self-Check: PASSED

- Summary file exists at the required workstream phase path.
- All four task commits are ancestors of the current branch head.
- Plan commit ledger records four plan commits from the pre-plan base `6878f638` through task commit `bcb3a05e`.
- Requirements coverage is recorded without marking any Phase 08 requirement complete.
- Player publication and hosted cost remain explicitly unclaimed/unmeasured.
