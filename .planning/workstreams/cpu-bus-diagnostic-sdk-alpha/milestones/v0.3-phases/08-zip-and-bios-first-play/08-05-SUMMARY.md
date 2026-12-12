---
phase: 08-zip-and-bios-first-play
plan: "05"
subsystem: libretro identity and player documentation
tags: [libretro, cmake, source-identity, zip, bios, first-play, recovery]
requires:
  - phase: 08-04
    provides: Bounded ZIP loading, deterministic BIOS lookup, actionable load errors, and frontend/native progress boundaries
provides:
  - Generated source-linked Libretro identity shared by runtime, metadata, and adapter variants
  - Installed core/info/guide layout and tested metadata agreement
  - Concise player-first README and source-checked first-play guide
affects: [08-06, 08-07, 08-08, rights-inventory, libretro-packaging]
actuals:
  tokens: 14932
  tasks: 2
  commits: 5
plan_head_before: e3084b496fb77656eac63f7c9c3ea47fa7e07779
plan_head_after: 60e3e254af4f10b864ae342f44d69c1e8cea2940
tech-stack:
  added: []
  patterns: [Generated private CMake identity header, Runtime/info extension parity, Structured source-to-player-document checks]
key-files:
  created: [cmake/glueyneo_build_identity.h.in, src/libretro/glueyneo_libretro.info, docs/first-play.md, .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-05-01-red-evidence.json]
  modified: [CMakeLists.txt, src/libretro/libretro_core.c, tests/libretro/callback_harness.c, tests/fixture/rights-manifest.json, docs/rights-inventory.md, README.md, docs/mvs-media.md, tools/verify_playable.py]
key-decisions:
  - Use the manifest version plus a validated immutable 40-character source identity; show unknown-development when Git and an explicit source identity are unavailable.
  - Keep the firmware metadata optional for diagnostic and self-contained bundle formats while documenting that raw MVS ZIP loading requires all three selected BIOS/board roles.
  - Separate source-level ZIP recognition from private-media acceptance, released package availability, and gameplay claims.
patterns-established:
  - Runtime extension declarations, generated metadata, and player format tables are checked as one source-owned contract.
  - Player install paths, control labels, BIOS fallback, and progress wording are compared with source; deliberate mismatches must fail the documentation gate.
requirements-covered: [DEL-07, DOC-04]
requirements-completed: []
coverage:
  - id: D8-15
    description: "Runtime identity, extension declarations, and firmware metadata describe the same Libretro build."
    requirement: DEL-07
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(libretro_callback|libretro_frontend_registration)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: true
    rationale: "Source metadata agreement passed, but no install archive was staged or published in this plan."
  - id: D8-16
    description: "README and first-play guide explain source install, selected ZIP/BIOS route, controls, saves, and common recovery."
    requirement: DOC-04
    verification:
      - kind: other
        ref: "python3 tools/verify_playable.py --check-docs"
        status: pass
    human_judgment: true
    rationale: "The guide passed source and link checks; no external player performed a manual install/load walkthrough."
duration: 19m
completed: 2026-10-30
status: complete
---

# Phase 08 Plan 05: ZIP and BIOS first play Summary

**Libretro runtime, info metadata, package paths, and player guidance now share one checked source identity and bounded content contract.**

## Performance

- **Duration:** 19 minutes
- **Started:** 2026-10-30T22:49:53Z
- **Completed:** 2026-10-30T23:08:32Z
- **Tasks:** 2
- **Files modified:** 11

## Accomplishments

- Added a generated private build identity using the root release manifest version and an exact Git or explicit source ID. Invalid explicit IDs fail configuration; Gitless development builds use the visible `unknown-development` marker. Production, observed, and directly compiled adapters receive the same generated definitions.
- Replaced the fixed Libretro version with the generated value and added a single info source for `bin|gnmv|zip`, bounded firmware descriptions, and optional `neogeo.zip` metadata. Callback checks compare runtime and info values, including the legacy no-external-BIOS formats.
- Added CMake install destinations for the core, matching info file, and first-play guide. The full owned-debug build and the required callback/frontend-registration CTests passed; the ZIP fixture dependency ran as part of registration verification.
- Reworked README as a short player entry point, added a guide for local build/install, manual metadata placement, BIOS location/order, actual P1 controls, SRAM/state restore differences, archive-path association, and retry behavior, and clarified host-only ZIP handling in the media contract.
- Extended `--check-docs` with structured checks against the current runtime, info template, adapter controls, and CMake install layout. It checks local links and public paths and proves rejection of deliberately mismatched extensions, firmware path, controls, and install destination.

## Verification

- Committed RED evidence for the stale fixed runtime identity failed as expected; the installed TDD evidence classifier returned `RED_EVIDENCE_OK` before implementation.
- `cmake --preset owned-debug` and the complete `cmake --build --preset owned-debug` passed after wiring generated identity into every directly compiled adapter target.
- Explicit truncated and non-hex source identities were rejected during CMake configuration.
- `ctest --preset owned-debug -R '^(libretro_callback|libretro_frontend_registration)$' --output-on-failure --no-tests=error` passed all three tests, including the ZIP adapter fixture dependency.
- `python3 tools/verify_playable.py --check-docs` passed with source parity, mismatch controls, link checks, and private-path scanning. `git diff --check` also passed.
- The install layout is declared and documented; package staging, release publication, selected private-media acceptance, and actual gameplay were not performed or claimed.

## Task Commits

1. **Task 1 RED evidence:** `227742f3` — `test(08-05): add RED runtime identity assertion`
2. **Task 1 implementation:** `ea962409` — `feat(08-05): add source-linked libretro build identity`
3. **Task 1 current-source provenance update:** `12d7eafc` — `docs(08-05): refresh current source provenance rows`
4. **Task 1 outer inventory pin:** `817f6f8c` — `docs(08-05): pin updated fixture rights manifest`
5. **Task 2 docs and checks:** `60e3e254` — `docs(08-05): add player first-play guide and source checks`

## Files Created/Modified

- `CMakeLists.txt`, `cmake/glueyneo_build_identity.h.in`, `src/libretro/libretro_core.c`, and `src/libretro/glueyneo_libretro.info` — generated identity, metadata parity, and install destinations.
- `tests/libretro/callback_harness.c` — runtime/info identity and firmware optionality checks.
- `README.md`, `docs/first-play.md`, and `docs/mvs-media.md` — current player install and media-loading contract.
- `tools/verify_playable.py` — source-owned structured checks and deliberate mismatch controls.
- `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`, and the scoped RED evidence file — focused provenance bookkeeping and TDD proof.

## TDD Gate Compliance

Task 1 committed and ran the runtime identity assertion before the implementation. The failure reproduced the stale fixed version. The supported RED evidence check passed, then the implementation commit made the assertion pass. Task 2 changed documentation and its source checker only; its intentional mismatch controls provide negative evidence without fabricating a runtime RED test.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking verification] Refresh the minimal current-source identity rows required by the frontend registration gate**

- **Found during:** Task 1 verification.
- **Issue:** The required `libretro_frontend_registration` gate rejected stale current first-party source rows and the outer inventory pin.
- **Fix:** Refreshed only current first-party rows for the touched adapter/build/callback/save assertion sources and the outer pin for `tests/fixture/rights-manifest.json`. Historical receipts, third-party rows, and fixture payloads were left intact. Remaining broad rights reconciliation stays with plan 08-08.
- **Files modified:** `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md`.
- **Verification:** The full required registration gate passed after the pin refresh.
- **Committed in:** `12d7eafc`, `817f6f8c`.

**2. [Execution bookkeeping] Store plan-base ledger under ignored build output**

- **Found during:** Plan setup.
- **Issue:** The default sandbox did not permit creating the plan ledger under `.git`.
- **Fix:** Recorded the plan base at ignored `build/phase08-05/plan_head_before` and measured the five plan commits from that base. No generated test output or unrelated working-tree edit was staged.
- **Verification:** `git rev-list --count` returned five commits from the recorded base to `plan_head_after`.
- **Committed in:** Not applicable; ignored checkout-local bookkeeping only.

**Total deviations:** 2 (one blocking verification repair and one ledger location adjustment).
**Impact on plan:** The required gate passed; final broad rights reconciliation remains in 08-08.

## Issues Encountered

The first full build found that a directly compiled observation test adapter also needed the generated include directory. CMake was corrected before the green build. The documentation checker then exposed missing explicit wording for the optional metadata flag and system-first fallback; the guide was clarified and the required gate passed.

## Known Stubs

None introduced. The existing source-mapped RTC table still quotes a pinned upstream TODO for an unmodeled command; it is an evidence note, not a new implementation placeholder.

## Threat Flags

None. The documentation checker reads source and Markdown files, validates local links, and scans player-facing text for private absolute paths. It adds no runtime filesystem, network, or trust-boundary behavior.

## Self-Check: PASSED

- Summary exists at the scoped Phase 08 path.
- All five plan task commits are ancestors of the recorded `plan_head_after`.
- The measured plan commit count is five from `plan_head_before` to `plan_head_after`.
- All six Phase 08 requirement rows remain Pending; this summary records coverage for DEL-07 and DOC-04 only.

---
*Phase: 08-zip-and-bios-first-play*
*Completed: 2026-10-30*
