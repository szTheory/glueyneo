---
phase: 07-sound-and-scenario-qualification
plan: "01"
subsystem: audio
tags: [C17, MVS, YM2610, PCM, FIR, CTest, TDD]
requires:
  - phase: 04-public-playable-tracer
    provides: pinned YM2610 candidate and native MVS execution foundation
  - phase: 06-active-title-control
    provides: exercised MVS machine path and synthetic guest-test conventions
provides:
  - additive versioned caller-owned native MVS PCM frame API
  - independent 80-tap PCM conversion and routing qualification
  - proved 812-frame per-frame output capacity and bounded discard/lifecycle behavior
affects: [07-02, SND-03, QUAL-01, native-libretro-audio-parity]
actuals:
  tokens: 28390
  tasks: 3
  commits: 6
commits: 6
plan_head_before: 2a7d2cc4306b128da974e6db2a54d98a04946d45
plan_head_after: 4b7896af254a9c0f381143a48ec770c51e616efe
tech-stack:
  added: []
  patterns:
    - instance-owned converter history, phase, and caller sink
    - standard-library analytic signal reference independent of runtime convolution
key-files:
  created:
    - tools/audio/design_mvs_pcm.py
    - tests/audio/test_design_mvs_pcm.py
  modified:
    - include/glueyneo/glueyneo.h
    - src/instance.c
    - src/sdk_private.h
    - src/mvs/mvs_bus.c
    - tests/mvs/test_mvs.c
    - docs/audio-contract.md
    - third_party/ymfm/src/ymfm_opn.cpp
    - third_party/ymfm/src/ymfm_opn.h
key-decisions:
  - "Select the 80-tap, 12-phase Q1.30 FIR as the shortest passing candidate among six evaluated lengths; keep thresholds fixed before native PCM acceptance."
  - "Use 812 output frames as the safe per-frame capacity from the supported instruction/event overshoot and all retained clock remainders; keep the converter online with no pending queue."
  - "Keep native PCM caller-owned and per-instance, with NULL/zero as bounded discard and no claim of private-game or device playback."
patterns-established:
  - "Freeze independent response, headroom, timing, rounding, and delay criteria before accepting production PCM."
  - "Reject malformed or overlapping buffers before changing guest, converter, result, or caller-buffer state."
requirements-completed: []
requirements-contributed: [SND-03, QUAL-01]
coverage:
  - id: D1
    description: "A synthetic original guest command reaches the Z80/YM2610 path and returns bounded 48 kHz native PCM; wrong-command and key-off controls are distinct."
    requirement: SND-03
    verification:
      - kind: integration
        ref: "ctest --preset owned-debug -R '^(mvs_board_behavior|mvs_callback_contract)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
  - id: D2
    description: "The independently derived 80-tap converter meets fixed passband, rejection, count, routing, impulse-delay, partition, and arithmetic expectations."
    requirement: SND-03
    verification:
      - kind: unit
        ref: "python3 tests/audio/test_design_mvs_pcm.py"
        status: pass
      - kind: integration
        ref: "ctest --preset owned-debug -R '^mvs_board_behavior$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: false
  - id: D3
    description: "Native preflight, exact/short/oversized capacity, discard, partial error progress, reset, reload, and instance isolation obey the documented contract."
    requirement: QUAL-01
    verification:
      - kind: integration
        ref: "ctest --preset sdk-asan-ubsan -R '^(mvs_board_behavior|mvs_callback_contract|mvs_import_contract|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error"
        status: pass
    human_judgment: true
    rationale: "This plan verifies the native consumer and lifecycle portion. Native/libretro equivalence and clean consumer handoff remain in Plan 07-02, so the full phase requirement must not auto-close here."
duration: 42m46s
completed: 2026-10-23
status: complete
---

# Phase 07 Plan 01: Native PCM and Scenario Qualification Summary

**An original guest command now drives bounded native 48 kHz stereo PCM through a versioned C API, with an independently qualified 80-tap conversion path.**

## Performance

- **Duration:** 42m 46s
- **Started:** 2026-10-23T22:04:28Z
- **Completed:** 2026-10-23T22:47:14Z
- **Tasks:** 3
- **Files modified:** 17 plan artifacts and implementation files

## Accomplishments

- Added `gn_mvs_advance_frame_v1` and `gn_mvs_audio_capacity_v1` without changing legacy frame layouts. A synthetic 68000 command reaches the existing Z80/YM2610 route and produces caller-owned S16 interleaved stereo at 48 kHz. The wrong command stays silent and key-off becomes silent after the causal history drains; legacy GNFX behavior remains covered by the existing MVS suite.
- Froze the independent response contract before accepting native PCM, then selected an 80-tap, 12-phase Q1.30 Kaiser-windowed sinc design. Across six evaluated lengths, the selected candidate measured 0.248329 dB worst passband deviation through 12 kHz and 51.349654 dB worst-phase rejection at 30 kHz. The 48-, 64-, and 72-tap candidates failed at least one frozen limit; 96 and 224 taps also passed. “Shortest” is limited to those six candidates.
- Proved the 812-frame bound from the 202,752-clock budget plus the maximum supported single-event excess of 131 clocks. The resulting bounds are 202,883 main clocks, 67,628 Z80 ticks, 135,256 YM clocks, 8,454 chip samples, and 812 converted frames, including the stored clock and conversion remainders. The converter emits online and retains no pending output.
- Added preflight, discard, canary, error-prefix, reset, replacement-load, unload/reload, peer-instance, and continuation-equivalence cases. No-sink execution advances the same bounded converter without retaining a queue.
- Documented the public ownership, capacity, alignment, overlap, count, failure, and lifecycle rules, plus coefficient recipe, response measurement, arithmetic bounds, group delay, source lineage, and limitations.

## Task Commits

1. **07-01-01: Original guest command to bounded native PCM** — RED `db60bc6d`; GREEN `c9ad164e`.
2. **07-01-02: Independently qualified conversion and routing** — RED `0ca4d816`; GREEN `33ed84cb`.
3. **07-01-03: Failure atomicity, discard and lifecycle contract** — RED `79874cd4`; GREEN `4b7896af`.

The six task commits are measured from plan base `2a7d2cc4306b128da974e6db2a54d98a04946d45` through Task 3 GREEN. The separate summary/state metadata commit follows this file and is reported by the executor.

## RED / GREEN Evidence

- **Task 1 RED:** `07-01-01-red-evidence.json` records `mvs_board_behavior` failing on the deliberate “API is not declared yet” assertion. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK`; semantic inspection confirmed the intended assertion executed. **GREEN:** the exact `owned-debug` build and `mvs_board_behavior` plus `mvs_callback_contract` verification passed.
- **Task 2 RED:** the Python record captures three intended unittest assertion failures against the unimplemented response/count/coefficient model; the C record captures the incomplete production-converter seam assertion. Both classifiers returned `RED_EVIDENCE_OK` and both targets executed. **GREEN:** `python3 tests/audio/test_design_mvs_pcm.py` passed all 4 tests, and the exact `owned-debug` build plus `mvs_board_behavior` verification passed.
- **Task 3 RED:** `07-01-03-red-evidence.json` records the intended assertion showing that a misaligned `int16_t` sink was accepted. The classifier returned `RED_EVIDENCE_OK`; semantic inspection confirmed an API preflight failure, not setup or discovery failure. **GREEN:** the exact `sdk-asan-ubsan` configure/build and focused matrix passed 4/4 tests: `mvs_board_behavior`, `mvs_callback_contract`, `mvs_import_contract`, and `mvs_failure_diagnostics` (92.11 seconds wall time, no sanitizer diagnostics).
- The normalized Task 2 public records preserve test names, assertions, failure outcomes, timestamps, and exit codes; only repository-root absolute path strings were normalized. Exact raw JSON records and the raw CTest report are retained under ignored `build/private-plan-evidence/07-01/`; SHA-256 bindings are in those records and the ignored local integrity manifest. The raw CTest XML contains no personal path and remains byte-identical in the repository.

## TDD Gate Compliance

PASS. Each of the three TDD tasks has a committed `test(07-01)` RED commit before its corresponding `feat(07-01)` GREEN commit. All four RED evidence records returned `RED_EVIDENCE_OK`, and semantic inspection confirmed that each named target failed on the planned behavioral assertion. No REFACTOR commit was required.

## Files Created/Modified

- `include/glueyneo/glueyneo.h` — additive v1 request/result types and public native PCM entry points, preserving old layouts.
- `src/instance.c` — validated caller buffers, exact frame progress, output/discard counts, and error-prefix reporting.
- `src/sdk_private.h`, `src/mvs/mvs_bus.c` — instance-owned YM sample capture, rational phase, fixed-history FIR, mixer, and bounded sink.
- `tests/mvs/test_mvs.c` — guest tracer, wrong-command/key-off controls, independent converter seam, and preflight/discard/lifecycle/failure regressions.
- `tools/audio/design_mvs_pcm.py`, `tests/audio/test_design_mvs_pcm.py` — standard-library coefficient and analytic-response reference plus 4 tests.
- `docs/audio-contract.md` — signal, arithmetic, caller ownership, error, reset, load, and discard contract.
- `third_party/ymfm/src/ymfm_opn.h`, `third_party/ymfm/src/ymfm_opn.cpp` — reset the YM2610 SSG resampler’s retained index and held sample.
- The seven `07-01-*-red-evidence.json` / `.xml` records preserve the TDD RED sequence. The Task 2 JSON records are currently path-normalized as described above.

## Decisions Made

- Use the 80-tap candidate because it is the shortest passing filter among the six documented lengths under the response contract frozen before production PCM acceptance.
- Count capacity from supported CPU/event bounds and every retained remainder; do not infer capacity from the nominal fractional frame count.
- Treat discarded output as a per-call count while continuing chip, phase, and history state, with no hidden queue.
- Keep public evidence native/source-derived. This plan does not claim private-game playback, SNK BIOS compatibility, physical YM2610 equivalence, adapter submission, device output, or that a listener heard audio.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing critical validation] Reject misaligned PCM sinks during preflight**
- **Found during:** Task 3 RED regression.
- **Issue:** A non-null pointer not aligned for `int16_t` could reach typed sample stores, making the public C call invalid on strict-alignment targets.
- **Fix:** Check natural `int16_t` alignment before any guest or caller state changes; added the failing case and unchanged-state checks.
- **Files modified:** `src/instance.c`, `tests/mvs/test_mvs.c`, `include/glueyneo/glueyneo.h`, `docs/audio-contract.md`.
- **Verification:** focused ASan/UBSan matrix passed 4/4.
- **Committed in:** `4b7896af`.

**2. [Rule 1 - Reset-state bug] Clear YMFM SSG resampler state on YM2610 reset**
- **Found during:** Task 3 lifecycle comparison after an injected partial-frame failure.
- **Issue:** After `gn_reset`, the first PCM sample differed from a fresh instance because pinned `ym2610::reset()` reset the SSG engine but left `ssg_resampler::m_sampindex` and `m_last` intact.
- **Fix:** Added a small resampler reset method and invoked it from `ym2610::reset()`; retained reset-versus-fresh PCM equality as a regression.
- **Files modified:** `third_party/ymfm/src/ymfm_opn.h`, `third_party/ymfm/src/ymfm_opn.cpp`, `tests/mvs/test_mvs.c`.
- **Verification:** `mvs_board_behavior` and the focused ASan/UBSan matrix passed.
- **Committed in:** `4b7896af`.

**3. [Rule 3 - Blocking test implementation] Replace a non-standard test VLA and correct a test buffer type**
- **Found during:** Tasks 2 and 3.
- **Issue:** A variable-length test array was rejected by the project’s C17 build, and a lifecycle test initially passed a byte pointer where the fixture builder requires a pixel pointer.
- **Fix:** Use fixed-size arrays derived from the test constants and pass typed pixel storage with a byte view only for byte-level canary checks.
- **Files modified:** `tests/mvs/test_mvs.c`.
- **Verification:** `owned-debug` build and focused CTest pass; sanitizer matrix passed 4/4.
- **Committed in:** `33ed84cb` and `4b7896af`.

**4. [Evidence hygiene] Normalize host paths while preserving raw RED records locally**
- **Found during:** final repository-hygiene review.
- **Issue:** Task 2’s raw unittest traceback and original CTest invocation contained the local checkout path in already committed RED evidence.
- **Fix:** Copied exact raw JSON and report into ignored local evidence, added SHA-256 bindings, and normalized only absolute repository-root strings in the tracked public records with an explicit disclosure. Failure content and outcomes were retained.
- **Verification:** all four tracked RED evidence records reclassified as `RED_EVIDENCE_OK`; current Task 2 records contain no `/Users` path.
- **Disposition:** commit `0ca4d816` already contains the original path. Do not publish this branch until the public-history cleanup is handled in the appropriate later workflow; this plan does not rewrite history.

**Total deviations:** 4 auto-fixed (1 Rule 2, 1 Rule 1, 1 Rule 3 across two test fixes, and evidence normalization for repository hygiene).
**Impact on plan:** Changes remain within the public API, native conversion, buffer safety, lifecycle, tests, documentation, and required evidence. No dependency or platform boundary was added.

## Issues Encountered

- The reset regression isolated stale YMFM resampler state after partial progress; the upstream-pinned component’s local reset path was repaired and verified.
- The test’s first sanitizer run exposed the same reset mismatch; the original failed result was retained during diagnosis and the regression now passes.
- No packages were installed. No private ROM, BIOS, save state, capture, or frontend device output was used.

## User Setup Required

None — no external service or local secret configuration is required.

## Next Phase Readiness

Plan 07-01 is complete. Phase 07 remains incomplete: Plan 07-02 must add same-fixture native/libretro observations and callback-consumption coverage before the broader SND-03/QUAL-01 phase evidence is complete. No private playback or SND-04 claim is made. Recommended next workflow command after this plan boundary: `$gsd-execute-phase 07 --ws first-playable-game`.

---
*Phase: 07-sound-and-scenario-qualification*
*Completed: 2026-10-23*

## Self-Check: PASSED

- Summary, all 7 RED evidence/report artifacts, public API/converter source, tests, and documentation exist.
- All 6 task commits are ancestors of the current plan HEAD.
- The two current Task 2 public evidence records contain no repository-root absolute path; their raw copies and integrity manifest remain ignored locally.
