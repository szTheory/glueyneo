---
phase: 12-last-resort-playable-route
verified: 2026-12-14T23:17:56Z
status: passed
score: 16/16 must-haves verified
covered_files:
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-01-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-01-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-02-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-02-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-03-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/12-last-resort-playable-route/12-03-SUMMARY.md"
  - "docs/rights-inventory.md"
  - "experiments/owned_cpu/CMakeLists.txt"
  - "experiments/owned_cpu/SUBSET.md"
  - "experiments/owned_cpu/cpu.c"
  - "experiments/owned_cpu/cpu.h"
  - "experiments/owned_cpu/source-manifest.json"
  - "experiments/owned_cpu/state-inventory.json"
  - "tests/fixture/rights-manifest.json"
  - "tests/libretro/retroarch_smoke.py"
  - "tests/libretro/test_retroarch_smoke.py"
  - "tests/mvs/test_qualify_local_lastresort.py"
  - "tests/mvs/test_replay_route.py"
  - "tests/owned_cpu/ORACLE.md"
  - "tests/owned_cpu/test_semantics.c"
  - "tools/mvs/qualify_local_lastresort.py"
  - "tools/mvs/replay_route.py"
covered_digest: "v4:sha256:ab5cbb28693efcf7376dbfe04b195ac93bd3ff620b298fbe0346ae8f7d05a631"
behavior_unverified: 0
overrides_applied: 0
---

# Phase 12: Last Resort playable route Verification Report

**Phase Goal:** Actual RetroArch bounded boot/attract/start route to a controllable first playable state with video and representative sound.
**Verified:** 2026-12-14T23:17:56Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
| --- | --- | --- | --- |
| 1 | `CMP.W An,Dn` (`0xB048`) and `CMP.L An,Dn` (`0xB088`) compute Dn−An at width, set N/Z/V/C, preserve X and both operands, take 4/6 clocks, read one opcode word and write nothing | ✓ VERIFIED | Dispatch branches at `experiments/owned_cpu/cpu.c:10276-10300` call `preflight_event(...,4/6,1,0)` then `set_compare_flags(destination, address_register, width)`. 64-pair word/long tests exist (`tests/owned_cpu/test_semantics.c:29527,29608`) and `owned_cpu_cmp_word_an_to_dn`/`owned_cpu_cmp_long_an_to_dn` pass. |
| 2 | `CMP.B An,Dn` (`0xB008`) and other unadmitted CMP sources stay fail-closed | ✓ VERIFIED | No `0xB008` branch exists; `cmp_an_direct_neighbors_stay_unsupported` (`test_semantics.c:36878`) keeps the byte form and an unadmitted source unsupported; `owned_cpu_cmp_an_direct_neighbors` passes. |
| 3 | The native Last Resort route no longer stops at PC `0x9D42` with opcode `0xB088`; it reaches 3600 active frames | ✓ VERIFIED | Re-ran `build/owned-debug-isolated/mvs_qualify build/phase11/lresort.gnmv --input-script coin@1,start@600 --active-frames 3600`: exit 0, `status: active_frames_completed`, `start_observed: true`, `active_frames_completed: 3600`. |
| 4 | Every observed first-fault site is recorded path-free for Phase 14 | ✓ VERIFIED | `build/phase12/first-fault-ledger.json` records the pre-fix site (component `main_cpu`, stage `execute`, reason `internal_failure`, pc 40258, opcode 45192, 1600 frames, `fixed_here: true`) and a `final_route` with `first_unsupported_event: null`; receipt is path-free. |
| 5 | SUBSET.md, ORACLE.md, source-manifest.json and state-inventory.json match the implementation, and no tracked document mislabels `0xB088` | ✓ VERIFIED | `SUBSET.md:228` admits `CMP.W/L An,Dn` and keeps byte invalid; `ORACLE.md:542` adds the Phase 12 row; `inventory.py check` prints `PASS: 32 owned fields; 10 compiled source files; runtime mutable globals=0; callback owner mutation=0`; mislabel grep finds only correct `CMP.L An,Dn` text. |
| 6 | `replay_route.py` treats the core-log format as bytes, records a first-fault line instead of crashing, and the old `string_at(fmt)` defect is regression-covered | ✓ VERIFIED | `_capture_core_log` (`tools/mvs/replay_route.py:162-183`) compares `fmt` to `b"%s\n"`/`b"%s"` and reads only `argument`; `nonlocal fault_line` at `:272`; `CoreLogCaptureTests` passes 5/5. |
| 7 | A HEAD-built observation Release core loads the generic bundle and replays a bounded schedule without a frontend or segfault | ✓ VERIFIED | Fresh `replay_route.py replay` on `build/local-frontend-observations-release/glueyneo_libretro.dylib` + `build/phase11/lresort.gnmv` + 1801-mask schedule: exit 0, `stop_reason: schedule-end`, `fault_line: null`. |
| 8 | The generic GNMV v3 bundle passes frontend input validation; MSX/LB2 exact-size checks and the ZIP route stay unchanged | ✓ VERIFIED | `is_normalized_mvs_bundle(lresort.gnmv)` is `True`; `normalized_mvs_bundle_limit(GENERIC)==GNMV_GENERIC_MAX_BYTES`; generic handling is a separate `elif` branch (`retroarch_smoke.py:4479-4497,4527-4528`); `SelectedMVSContentTests` passes 13/13. |
| 9 | The process-local replay admits the self-contained `.gnmv` route as well as ZIP, and the bounded driver validates manifest/schedule fail-closed without launching during preparation | ✓ VERIFIED | `_process_local_route_supported` admits `("zip",True)`/`("gnmv",True)` (`:7799-7802`); `prepare` writes a plan with `launch_authorized: false` and `status: prepared`; driver unit suite passes 42/42. |
| 10 | The full 1801-mask schedule produces a deterministic receipt (`stop_reason`, `frames_executed`, `fault_line`, 64-hex `final_state_sha256`) and reproduces exactly | ✓ VERIFIED | `build/phase12/lastresort-replay.json`: `schedule-end`, 1801/1801, `fault_line: null`, `final_state_sha256 a924a00b…`. A fresh re-run reproduced every field byte-identically (4.7 s). |
| 11 | No receipt contains an absolute path, private media name or media bytes | ✓ VERIFIED | All eight receipts (`lastresort-actual-receipt`, `lastresort-replay`, `lastresort-evidence-summary`, `lresort-plan`, `lresort-replay`, `lresort-replay-summary`, `native-route-summary`, `first-fault-ledger`) scan clean for `/(Users\|home\|private\|tmp\|Applications)/`. |
| 12 | One actual RetroArch run advances Last Resort through boot, attract/title, coin/start into a controllable in-game state | ✓ VERIFIED | `build/phase12/lastresort-actual-receipt.json`: `status: pass`, `start_observed: true`, `active_frames: 1800`, active origin video/sample sequence 1383; the retained `frontend-process-private.log` shows a real RetroArch session (recording, CoreAudio driver, per-frame chip lines). |
| 13 | Video evidence is coherent: 320x224 XRGB8888, a non-black attract/title frame, distinct in-game frames and a measurable movement change after input | ✓ VERIFIED | All five captures decode to 320x224 RGB; all are non-black; five distinct SHA-256 digests; reproduced `_movement_changed` = True with 153,334 differing playfield bytes vs a 1,766 threshold between frames 1000 and 1400. |
| 14 | Sound evidence is representative: non-silent 48 kHz stereo PCM plus advancing chip observation counters during the in-game window; no human listen | ✓ VERIFIED | The retained recording (`captures/recordings/lresort-…mkv`, a RIFF/WAV) is 2,581,438 frames, 48 kHz stereo s16le, 2,757,923 nonzero samples, peak 8249; reproduced chip window (601 rows) totals exactly 81,235,968 clocks, 49 FM key-ons, 14 SSG writes, 591 ADPCM-A writes, 4,862,349 native nonzero frames. |
| 15 | The actual-run and replay receipts are path-free and bound to the same schedule, core and content; the replay reaches schedule-end with no first fault | ✓ VERIFIED | Both receipts share `schedule_sha256 8c0a6b26…`, `core_sha256 8d786573…`, `content_sha256 f3c05921…`; these equal the on-disk schedule canonical digest, the core dylib and `lresort.gnmv`. |
| 16 | The host session was user-confirmed unlocked/available before launch, the owned process group was reaped, and no stacked/unowned RetroArch remains | ✓ VERIFIED | `build/phase12/host-readiness.json` records `unlocked/available/confirmed_by_user: true` at `2026-12-14T20:55:33Z`; the first capture is at 20:56:00Z (local EST), within the 10-minute freshness bound; receipt has `owned_process_reaped: true`, `owned_set_empty: true`. |

**Score:** 16/16 truths verified (0 present, behavior-unverified)

### Deferred Items

None.

### Advisory (New Scope, Unevidenced)

None.

### Required Artifacts

| Artifact | Expected | Status | Details |
| -------- | -------- | ------ | ------- |
| `experiments/owned_cpu/cpu.c` | `CMP.W/L An,Dn` implementation in the CMP dispatch | ✓ VERIFIED | `0xB048`/`0xB088` branches call `set_compare_flags` with An-direct source; byte form absent. |
| `tests/owned_cpu/test_semantics.c` | 64-pair positive tests, flag/timing/no-write assertions, fail-closed neighbors | ✓ VERIFIED | Word/long 64-pair tests plus neighbor control; `--test` dispatch and full-suite registration present. |
| `experiments/owned_cpu/CMakeLists.txt` | Named CTest registrations | ✓ VERIFIED | `owned_cpu_cmp_word_an_to_dn`, `owned_cpu_cmp_long_an_to_dn`, `owned_cpu_cmp_an_direct_neighbors`; all pass. |
| `experiments/owned_cpu/SUBSET.md` | Updated admitted subset | ✓ VERIFIED | Line 228 admits word/long An-direct, keeps byte invalid. |
| `tests/owned_cpu/ORACLE.md` | Updated timing/flag oracle row | ✓ VERIFIED | Line 542 cites UM Rev. 9.1 Table 8-4 and PRM §4 CMP. |
| `experiments/owned_cpu/source-manifest.json` | Refreshed source hashes | ✓ VERIFIED | `inventory.py check` PASS. |
| `experiments/owned_cpu/state-inventory.json` | Refreshed core identity and hashes | ✓ VERIFIED | `inventory.py check` PASS. |
| `tools/mvs/replay_route.py` | Fixed core-log callback and first-fault capture | ✓ VERIFIED | Module-level `_capture_core_log`, bytes format, `nonlocal fault_line`. |
| `tests/mvs/test_replay_route.py` | Focused regression for the bytes-format callback | ✓ VERIFIED | `CoreLogCaptureTests` 5/5 pass. |
| `tests/libretro/retroarch_smoke.py` | Generic GNMV v3 acceptance plus gnmv process-local route guard | ✓ VERIFIED | `GNMV_PROFILE_GENERIC`, `_gnmv_generic_region_size_valid`, `_process_local_route_supported`; 13 selected tests pass. |
| `tools/mvs/qualify_local_lastresort.py` | Bounded Last Resort driver with prepare/run and path-free receipt | ✓ VERIFIED | `prepare` writes a non-launching plan; `run` gated by `--ready`, freshness, session-lock and stacked-launch checks; 42 tests pass. |
| `tests/mvs/test_qualify_local_lastresort.py` | Unit coverage for schedule, manifest, readiness and route guard | ✓ VERIFIED | 42 tests pass. |

### Key Link Verification

| From | To | Via | Status | Details |
| ---- | -- | --- | ------ | ------- |
| `tests/owned_cpu/test_semantics.c` | `experiments/owned_cpu/cpu.c` | CMP.W/L An,Dn dispatch and `set_compare_flags` | ✓ WIRED | Named CTests execute the new branches and pass. |
| `build/owned-debug-isolated/mvs_qualify` | `experiments/owned_cpu/cpu.c` | `owned_cpu_run` first-fault reporting at PC `0x9D42` | ✓ WIRED | Re-run completes 3600 active frames with no fault. |
| `tools/mvs/qualify_local_lastresort.py` | `tests/libretro/retroarch_smoke.py` | `run_mvs_active_scene` with process-local BSV input | ✓ WIRED | Actual-run receipt produced by the real frontend launch. |
| `tools/mvs/replay_route.py` | `build/local-frontend-observations-release/glueyneo_libretro.dylib` | ctypes replay of the generic bundle | ✓ WIRED | Fresh replay reaches schedule-end; `core_sha256` binds the dylib. |
| `tools/mvs/qualify_local_lastresort.py` | `build/phase12/lresort-schedule.json` | Deterministic 1801-mask (1800 active-frame) schedule | ✓ WIRED | Canonical schedule digest `8c0a6b26…` shared by plan, actual receipt and replay. |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
| -------- | ------------- | ------ | ------------------ | ------ |
| Actual-run receipt video | capture PNG bytes | Real RetroArch screenshots (`captures/*.png`) | Yes — 320x224, 5 distinct, movement 153,334 bytes | ✓ FLOWING |
| Actual-run receipt audio | PCM callback features | Retained frontend recording (`recordings/lresort-…mkv`, RIFF/WAV) | Yes — 2.58M frames, nonzero samples, peak 8249 | ✓ FLOWING |
| Actual-run receipt chip counters | per-frame `chip` deltas | Retained `frontend-process-private.log` | Yes — 601 rows reproduce the exact totals | ✓ FLOWING |
| Replay receipt | ctypes core replay | Observation Release core + generic bundle + schedule | Yes — `final_state_sha256` reproducible | ✓ FLOWING |
| Native-route receipt | CPU first-fault events | `mvs_qualify` guest execution | Yes — 3600 frames completed, no fault | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
| -------- | ------- | ------ | ------ |
| CMP word/long/neighbor CTests | `ctest --test-dir build/owned-debug-isolated -R '^owned_cpu_cmp_'` | 3/3 passed | ✓ PASS |
| Replay core-log regression | `python3 tests/mvs/test_replay_route.py CoreLogCaptureTests` | 5/5 OK | ✓ PASS |
| Bounded driver unit suite | `python3 tests/mvs/test_qualify_local_lastresort.py` | 42/42 OK | ✓ PASS |
| Generic bundle frontend acceptance | `python3 tests/libretro/test_retroarch_smoke.py SelectedMVSContentTests` | 13/13 OK | ✓ PASS |
| Pause-helper contract | `python3 tests/libretro/test_retroarch_smoke.py InputOnlyReplayTests.test_private_pause_uses_version_and_stable_exact_audio` | 1/1 OK | ✓ PASS |
| Native route clears `0x9D42` | `mvs_qualify … --active-frames 3600` | exit 0, 3600 frames, start observed | ✓ PASS |
| Deterministic replay | `replay_route.py replay … --schedule lresort-schedule.json` | schedule-end, 1801/1801, final state matches | ✓ PASS |
| Generic bundle validation | `is_normalized_mvs_bundle(lresort.gnmv)` | `True`, generic limit correct | ✓ PASS |
| Owned-CPU inventory | `inventory.py check --build-dir build/owned-debug-isolated` | PASS (32 fields, 10 sources) | ✓ PASS |
| Rights inventory | `public_content.validate_repository_inventory()` | `passed: True, items: 124` | ✓ PASS |
| Fixture source identities | `verify_playable.fixture_source_identity_errors(..., "HEAD")` | `[]` | ✓ PASS |
| Chip-window totals | driver `_chip_window_totals` over retained log | matches receipt exactly | ✓ PASS |
| Video predicates | driver `_movement_changed`/`capture_is_black` over captures | non-black, 5 distinct, movement True | ✓ PASS |
| Receipt path-free scan | JSON scan of 8 receipts | all path-free | ✓ PASS |

### Probe Execution

No probe scripts are declared or implied by this phase. Step 7c: N/A.

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
| ----------- | ----------- | ----------- | ------ | -------- |
| PLAY-03 | 12-01, 12-02, 12-03 | In actual RetroArch, Last Resort advances through a bounded boot/attract/start route to a controllable first playable state with coherent video and representative sound | ✓ SATISFIED | Truths 1–16; actual-run receipt `status: pass` with video/audio/chip evidence, deterministic replay `schedule-end`, and the CPU blocker cleared. `REQUIREMENTS.md:17` still reads Pending — promotion is a separate workflow step, not a verification gap. |

No orphaned requirements: only PLAY-03 maps to Phase 12.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
| ---- | ---- | ------- | -------- | ------ |
| — | — | None | — | No `TBD`/`FIXME`/`XXX` markers, empty implementations or stub returns in the phase-modified files. The `return None` statements in `_session_screen_locked` are fail-closed session checks, not stubs. |

### Human Verification Required

None. The only manual action — confirming the host was unlocked and available — is recorded complete in `build/phase12/host-readiness.json` and bounded by the driver's freshness check. No human listen is required by the phase contract; the audio claim rests on measured PCM and chip-counter evidence.

### Gaps Summary

No gaps. The measured CPU blocker (`CMP.L A0,D0`, opcode `0xB088`) is implemented with exhaustive positive and fail-closed neighbor tests; the native route completes all 3600 active frames; the replay log callback is repaired; the generic GNMV v3 bundle is admitted; the bounded driver prepared a deterministic schedule without launching; the gated actual RetroArch run reached a controllable in-game state with coherent 320x224 video and non-silent 48 kHz stereo PCM plus advancing chip counters; and the frontend-free replay reproduced the route with identical schedule/core/content identities. The two documented full-suite failures (`libretro_frontend_registration` under the isolated preset and the pre-existing `qualification_runner` `ProcessGroupTest` failures) are unrelated to this phase and were not introduced by it.

---

_Verified: 2026-12-14T23:17:56Z_
_Verifier: Claude (gsd-verifier)_
