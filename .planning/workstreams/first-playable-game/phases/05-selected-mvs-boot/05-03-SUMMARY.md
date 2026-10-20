---
phase: 05-selected-mvs-boot
plan: "03"
subsystem: emulation-video
tags: [mvs, neo-geo, video, libretro, 68000, gnmv]

requires:
  - phase: 05-selected-mvs-boot
    provides: bounded selected-game guest execution and native MVS board state
provides:
  - Source-qualified native fixed-layer and bounded sprite rendering from guest-written board state
  - Additive GNMV v3 role 8 and a versioned native loader for the exact Y-zoom table, retaining v1/v2 behavior
  - Shared headless/libretro rendering semantics and invocation-bound selected-title evidence
affects: [05-04-plan, 06-active-title-control]

actuals:
  tokens: 2719821
  tasks: 3
  commits: 1499
plan_head_before: c1f26c23a5cf387ad50516ddcfc26c7ad36818db
plan_head_after: 07d8a44b9ee9e6723f03a6f8393f877cb5ce2d1b

tech-stack:
  added: []
  patterns: [per-instance guest-derived video, additive versioned media loading, width-safe CPU instruction families]

key-files:
  created: [.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-03-SUMMARY.md]
  modified: [src/instance.c, src/sdk_private.h, include/glueyneo/glueyneo.h, src/libretro/libretro_core.c, tools/mvs/mvs_import.c, tools/mvs/mvs_qualify.c, experiments/owned_cpu/cpu.c, tests/mvs/test_mvs.c, tests/owned_cpu/test_semantics.c, docs/mvs-media.md, tests/owned_cpu/ORACLE.md]

key-decisions:
  - "Use additive GNMV v3 role 8 for the exact 0x20000-byte Y-zoom table and a versioned native load path; retain the legacy six/seven-role v1/v2 contracts and their existing loader behavior."
  - "Use the pinned MAME implementation only as labeled differential evidence; use original synthetic tables and pixel expectations in public tests, and keep private media and captures local."
  - "Count selected-title evidence only from a visually recognized, invocation-bound guest frame; BIOS entry status and non-black pixels alone do not qualify."

patterns-established:
  - "Headless qualification and libretro submit the same per-instance native MVS renderer after guest execution."
  - "Versioned media extensions add an explicit role and loader while legacy format behavior stays independently tested."
  - "Observed CPU blockers receive width/source-bounded regressions, exact manual timing evidence, and atomic TDD commits."

requirements-completed: [MEDIA-02]
coverage:
  - id: D1
    description: "Original guest-written fixed and sprite state renders through the checked native MVS frame contract, with source-qualified pixel and boundary controls."
    verification:
      - kind: integration
        ref: "ctest owned-debug: mvs_board_behavior and mvs_media_contract"
        status: pass
    human_judgment: false
  - id: D2
    description: "GNMV v3 carries the exact Y-zoom table through the additive native/import path while GNMV v1/v2 behavior remains compatible."
    requirement: MEDIA-02
    verification:
      - kind: integration
        ref: "ctest owned-debug: mvs_import_contract and mvs_media_contract"
        status: pass
    human_judgment: false
  - id: D3
    description: "Headless and libretro consumers use the same guest-derived MVS pixel semantics at matching boundaries."
    verification:
      - kind: integration
        ref: "ctest owned-debug: mvs_callback_contract and libretro_callback"
        status: pass
    human_judgment: false
  - id: D4
    description: "The bounded native-renderer prerequisite now visibly shows the selected Metal Slug X title logo and insert-coin prompt in a guest-derived frame."
    verification:
      - kind: other
        ref: "Invocation-bound local qualification: --run --frames 600 followed by --inspect-capture; 600 requested/completed, no runtime failure; frame inspected directly."
        status: pass
    human_judgment: true
    rationale: "Recognizing the selected game's title in the private frame requires visual judgment; the frame and report remain local and are not redistributed."

duration: "34h 42m elapsed across sessions"
completed: 2026-10-20
status: complete
---

# Phase 05 Plan 03: Native Selected-Title Video Summary

**Guest-written MVS fixed and sprite state now produces the selected Metal Slug X title through the shared native/libretro renderer, with a compatible GNMV v3 Y-zoom table path.**

## Performance

- **Duration:** 34h 42m elapsed across sessions, from the first fixed-layer tracer commit through final title evidence.
- **Started:** 2026-10-19T07:34:26Z
- **Completed:** 2026-10-20T18:16:46Z
- **Tasks:** 3
- **Files modified:** 390 in the persisted plan commit ledger.

## Accomplishments

- Completed the guest-write-to-pixel fixed-layer tracer and bounded sprite renderer using original, independently calculated patterns and checked native output buffers.
- Added GNMV v3 role 8 for the exact 0x20000-byte board Y-zoom table and a versioned native loader. Existing v1/v2 parsing and the original `gn_load_mvs` contract remain supported; no zoom data is synthesized.
- Routed headless and libretro video through the same native MVS renderer and retained lifecycle, capacity, instance-isolation, reset, and wrong-behavior controls.
- Added source-backed CPU forms as the actual guest progressed. Each observed blocker received a focused regression and a corresponding implementation; the final 600-frame no-input run completed and its bound frame visibly showed the Metal Slug X logo and insert-coin prompt.

## Task Commits

The plan's persisted commit ledger records 1,499 commits since its original 05-02 base, reflecting its retained multi-session execution and recovery history. Representative functional commits for the three tasks are:

1. **Task 1: Original guest-written fixed-layer tracer** — `7ed982b` (RED), `4e347bf` (renderer).
2. **Task 2: Selected-screen sprite behavior and zoom-table contract** — `86488c8` (sprite renderer), `0743427` (approved versioned Y-zoom loading).
3. **Task 3: Shared native/libretro submission** — `5ecb275` (same native renderer in libretro), `5fc1118` (preserve bounded guest failure evidence).

Source-backed guest progression repairs were committed as separate RED/GREEN slices, including `03f1128`/`92ae05a` (SUB memory destinations), `28be3fa`/`b8539fe` (MOVE.L memory-to-memory), `f6e75e8`/`3e3653b` (OR register widths), `37dc484`/`157b930` (DIVS.W register form), `19192b9`/`fc807b3` (MOVEA.W immediate), `a9e5db8`/`918b3d4` (CMP.L register compare), `d802602`/`5bf67ae` (ANDI.L immediate to Dn), `38106d1`/`54ca884` (ORI/EORI memory forms), and `d42c5ac`/`07d8a44` (ADDI.B/W/L immediate to Dn). `07d8a44` is the code head used for the measured ledger fields above; the final documentation commit is recorded separately by GSD.

## Source and Oracle Identity

- `docs/mvs-media.md` source rows S38/S38a/S38b pin MAME revision `31e52312c59e4d60d70235118bcbccd220f5232e`, including `neogeo.cpp` and `neogeo_spr.cpp` blob identities. Those rows establish differential implementation evidence for the distinct `000-lo.lo` 0x20000-byte table, its metadata, and `(zoom_y << 8) | zoom_line` indexing; they are not asserted as measured hardware truth.
- The cited SNK MVS Hardware Specification p. 4 and Software Development Manual p. 5 document vertical-reduction levels but do not specify the exact lookup algorithm. The implementation consumes the exact supplied board table rather than inventing values.
- `tests/mvs/test_mvs.c` uses original synthetic graphics/table data and independent pixel expectations. `tests/owned_cpu/ORACLE.md` records the primary M68000 Programmer's Reference Manual and User's Manual Rev. 9.1 rows for guest-triggered instruction semantics and timing. No MAME/GPL code, commercial ROM, BIOS, private zoom-table bytes, private save state, or private capture is tracked.

## Verification

- Plan-scoped debug build and eight required CTest groups: **8/8 passed** (`mvs_board_behavior`, `mvs_callback_contract`, `mvs_media_contract`, `mvs_boot_checkpoint`, `mvs_attract_predicate`, `public_guest_contract`, `public_guest_trace`, and `libretro_callback`). The v3 importer contract also passed separately: **1/1**.
- Focused owned-CPU semantics target passed in debug and ASan/UBSan configurations: **1/1 CTest target each**. The v3/CPU independent review findings were closed, including the ADDI long-immediate preflight control; the reviewer confirmed no remaining ADDI issue.
- Owned-CPU source/inventory check passed for 31 state fields and 20 source identities; inventory self-test passed, rejecting stale hashes, hidden globals, and callback-owner mutation. `git diff --check` passed.
- The maintained local guest run requested and completed 600 emulated frames with no runtime failure. `--inspect-capture` revalidated the exact invocation/report/frame binding. Direct inspection identifies the selected Metal Slug X title logo and insert-coin prompt. This is bounded native guest-title evidence only; it makes no claim about active gameplay, later stability, or the actual selected-media RetroArch path.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1/3 — Guest-progression correctness] Implemented source-backed CPU forms exposed by the selected guest.**
- **Found during:** Task 2, while continuing the already-running selected guest after the v3 table extension.
- **Issue:** The guest encountered legal but unsupported operations before it could reach a recognizable title frame.
- **Fix:** Added coherent SUB/MOVE, arithmetic, compare, divide, and logical instruction forms in the existing owned CPU implementation, with width/EA, flags, access-order, fault/preflight, timing, and unsupported-neighbor regressions. Existing opcode- and frame-specific qualification failures were retained as local evidence.
- **Files modified:** `experiments/owned_cpu/cpu.c`, `experiments/owned_cpu/cpu.h`, `experiments/owned_cpu/SUBSET.md`, `experiments/owned_cpu/source-manifest.json`, `experiments/owned_cpu/state-inventory.json`, `tests/owned_cpu/test_semantics.c`, `tests/owned_cpu/ORACLE.md`.
- **Verification:** Focused debug and ASan/UBSan semantics target passed; source inventory and self-test passed; the changed-runtime 600-frame guest invocation reached the recognized title frame.
- **Committed in:** the source-backed RED/GREEN pairs listed under Task Commits.

**Total deviations:** 1 coherent guest-progression repair set. The approved GNMV v3 extension was an explicit user decision and is part of the plan's required versioned-media behavior.
**Impact on plan:** Required to progress the real selected guest to the planned title-rendering evidence; no separate host renderer or fabricated pixel/table data was introduced.

## Issues Encountered

- Earlier changed-runtime invocations stopped at distinct unsupported CPU forms; their exact failures remain local and were not reclassified as successful title evidence. The successful 600/600 invocation followed the ADDI implementation and reviewer-closed test addition.
- A guessed inventory-script path was incorrect; the existing local inventory refresh helper was used instead and the check/self-test passed. This did not alter runtime behavior or require a new execution.

## User Setup Required

None. Existing local media is used only for private qualification and remains outside Git and public CI.

## Next Phase Readiness

Plan 05-03 is complete. Its native guest-derived title frame is a rendering milestone, not Phase05 acceptance; GAME-02 remains pending until Plan05-04 establishes the actual selected-media frontend/title predicates and the named verification is run. The 600-frame observation does not establish active-scene movement/firing or post-boundary stability; those remain in their planned later scope.

## Self-Check: PASSED

The summary exists at the expected workstream path, all 24 task commit
references listed above are reachable from the recorded plan head, the coverage
classifier accepts all four entries, and the protected user edits retain their
recorded SHA-256 hashes.

---
*Phase: 05-selected-mvs-boot*
*Completed: 2026-10-20*
