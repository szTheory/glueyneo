---
phase: 12-last-resort-playable-route
reviewed: 2026-12-14T21:45:00Z
depth: standard
files_reviewed: 16
files_reviewed_list:
  - docs/rights-inventory.md
  - experiments/owned_cpu/CMakeLists.txt
  - experiments/owned_cpu/SUBSET.md
  - experiments/owned_cpu/cpu.c
  - experiments/owned_cpu/cpu.h
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - tests/fixture/rights-manifest.json
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/test_qualify_local_lastresort.py
  - tests/mvs/test_replay_route.py
  - tests/owned_cpu/ORACLE.md
  - tests/owned_cpu/test_semantics.c
  - tools/mvs/qualify_local_lastresort.py
  - tools/mvs/replay_route.py
findings:
  critical: 3
  warning: 4
  info: 7
  total: 14
  necessity: 1
status: issues_found
---

# Phase 12: Code Review Report

**Reviewed:** 2026-12-14T21:45:00Z
**Depth:** standard
**Files Reviewed:** 16
**Status:** issues_found

## Summary

The CMP.W/L An,Dn core addition is correct and well covered: the masks (`0xf1f8 == 0xb048`/`0xb088`) do not overlap the Dn-direct or CMPA forms, the flag helper computes standard 16/32-bit subtract flags with X preserved, and the two new semantics tests exercise all 64 register pairs, one opcode read, zero writes and exact 4/6 clocks (the owned CTest log shows 43/43 passing). The `_capture_core_log` repair is sound: it treats `fmt` as bytes, avoids the `string_at(fmt)` crash, and the new `nonlocal fault_line` prevents `UnboundLocalError`.

The blocking problems are in the rights inventory refresh, not the runtime code. `tools/public_content.py`'s repository scan (`validate_repository_inventory`) now fails with `rights-path-set`, and would then fail with `rights-digest`, because the Phase 12 rights refresh missed the new test file and left two stale digests/revisions. This is the same gate the CI `produce-public-content` job runs, so the phase cannot ship green.

The new Last Resort driver is fail-closed on paths, bounds, readiness and session state, but its receipt's `attract_non_black` predicate is dead for the real RGB captures, and its top-level error handling does not catch `SmokeBlocked`, so several realistic failure modes produce a traceback instead of a finite failure token. The new unit-test module is also not registered in CTest, so it never runs in CI.

## Critical Issues

### CR-01: New test source missing from the rights inventory (fail-closed gate)

**File:** `docs/rights-inventory.md:85-213` (items block), `tools/public_content.py:445-451`, `tools/public_content.py:599-600`
**Issue:** `tests/mvs/test_qualify_local_lastresort.py` is a new tracked file under `tests/` that is not in `TEST_SOURCE_PATHS`, so `_is_rights_candidate()` classifies it as a rights candidate. It has no affirmative row in `docs/rights-inventory.md`. Running `tools.public_content.validate_repository_inventory()` against HEAD raises `ContentError: shipped content differs from the exact rights inventory`; the candidate-vs-declared diff is exactly `['tests/mvs/test_qualify_local_lastresort.py']`. This is the gate the CI `produce-public-content` job (`ci.yml:181-187`) and the release archive inventory check enforce, so the PR/release is red. The sibling `tests/mvs/test_replay_route.py` already has a `test-tool` row, so this is an omission, not a policy exemption.
**Fix:** Add an affirmative item, matching the `test_replay_route.py` row shape, e.g.:
```json
{"path":"tests/mvs/test_qualify_local_lastresort.py","sha256":"de21789874ae97cc0d3903726c39fa4c15321ac57e2d0237631daa310893a5d3","kind":"test-tool","license":"MIT","rights":"affirmative","source_revision":"221de48dcb33026bbcff9d5316a1e346cd1091e1","provenance":"Original Glueyneo private Last Resort route driver tests; no commercial media, BIOS payloads, private captures, or local receipt bytes.","notice":"LICENSE"}
```
(or add the path to `TEST_SOURCE_PATHS` in `tools/public_content.py` if the project prefers that exemption; the row is the sibling-consistent fix).

### CR-02: Stale rights digest/revision for `tests/owned_cpu/ORACLE.md`

**File:** `docs/rights-inventory.md:146`
**Issue:** The inventory records `sha256: 31c99d6702e17a13480097fa485f98fa9721fc48a4e26aa4b15864a89f4a80c7` at `source_revision: 338dd8cd...`, but Phase 12 changed the file in `5fc8dc08` and the committed blob hashes to `837c1b870126651b8566a0cb6ac364da853d505977aa0ad470dd5f17eb3b2171` (the same digest was correctly written to `experiments/owned_cpu/source-manifest.json:203`). `validate_inventory()` compares checked-head bytes against the recorded digest (`public_content.py:607-609`), so once CR-01 is fixed this raises `rights-digest`. The recorded `source_revision` is also stale.
**Fix:** Update the row to `"sha256":"837c1b870126651b8566a0cb6ac364da853d505977aa0ad470dd5f17eb3b2171"` and `"source_revision":"5fc8dc083d86c34c3c9d1d69c55e427c450948f5"`.

### CR-03: Stale rights digest/revision for `tests/mvs/test_replay_route.py`

**File:** `docs/rights-inventory.md:211`
**Issue:** The inventory records `sha256: 8e899b349e91ba8e75e71b146268943c55583815fa3d1e71841b5bc1bffe7653` at `source_revision: f1da58b0...`, but Phase 12 added `CoreLogCaptureTests` in `b369d1ac`; the committed blob hashes to `dfbc95b78c966e3bdf0c6638eead254a8384b57e74cde53c41974f83d1250de1`. This is a second `rights-digest` failure hidden behind CR-01's path-set failure (verified with the same scanner).
**Fix:** Update the row to `"sha256":"dfbc95b78c966e3bdf0c6638eead254a8384b57e74cde53c41974f83d1250de1"` and `"source_revision":"b369d1ac892a6d9c21180fc1fc8b904cfc28cf6c"`.

## Warnings

### WR-01: `attract_non_black` is a dead check for the real RGB captures

**File:** `tools/mvs/qualify_local_lastresort.py:337-345`, `tools/mvs/qualify_local_lastresort.py:389-393`
**Issue:** `_capture_pixels()` stores only `image[3]` (the pixel bytes) and discards the decoded channel count. `_build_receipt()` then reconstructs `(CAPTURE_WIDTH, CAPTURE_HEIGHT, 4, value)` with a hardcoded 4 channels. The pinned RetroArch screenshots in this route are RGB (`color_type 2`, 3 channels): the actual Phase 12 captures decode as `320, 224, 3`, and `len(pixels) == 215040`, not `320*224*4`. `capture_is_black()` rejects the length mismatch and returns `False`, so `attract_non_black` is unconditionally `True` for real captures. Proven: `capture_is_black((320,224,3, bytes(215040)))` is `True` (black), while `capture_is_black((320,224,4, bytes(215040)))` is `False`. The receipt field therefore certifies nothing and cannot reject a black attract frame.
**Fix:** Keep the decoded image tuple (or its channel count) and pass it through:
```python
pixels[row["target_frame"]] = image          # (w, h, channels, bytes)
...
"attract_non_black": any(not smoke.capture_is_black(image)
                         for image in pixels.values()),
```

### WR-02: `run()` raises `SmokeBlocked` (RuntimeError) that `main()` does not catch

**File:** `tools/mvs/qualify_local_lastresort.py:441-470`, `tools/mvs/qualify_local_lastresort.py:508-513`
**Issue:** `run()` calls `smoke.refuse_stacked_launch()` and `smoke.run_mvs_active_scene()`, both of which raise `retroarch_smoke.SmokeBlocked`, a `RuntimeError` subclass (`retroarch_smoke.py:828`). `main()` only catches `(LastResortError, OSError, ValueError)`. `_build_receipt()` also calls `smoke.parse_frontend_audio_frames()`, which raises `SmokeBlocked`. Any of these common failure paths — stale capture/work directories (the smoke requires fresh/absent dirs), a core that emits no audio rows, an invalid bundle, the boundary bug in WR-03 — escapes as an unhandled traceback. That bypasses the module's finite-token contract and prints absolute source paths to stderr, contradicting the tool's stated privacy posture.
**Fix:** Catch the smoke failure explicitly and re-raise a finite token:
```python
except smoke.SmokeBlocked as error:
    raise LastResortError(f"frontend route failed: {error.stage}") from error
```
(or add `RuntimeError` to the `main()` catch and print only `type(error).__name__`/`error.stage`).

### WR-03: Valid `active_frames` boundary values produce an event at the horizon

**File:** `tools/mvs/qualify_local_lastresort.py:87-121`, `tools/mvs/qualify_local_lastresort.py:173-175`, `tools/mvs/qualify_local_lastresort.py:450-469`
**Issue:** `load_manifest()` accepts `active_frames` in `1..3600`, but `route_events()` can emit a transition whose frame equals `active_frames` when the fixed window boundary lands exactly on the horizon. Verified: for `active_frames` in `{900, 940, 1150, 1190, 1400, 1440}`, the last event is `(active_frames, mask)`. `_run_mvs_active_scene_impl()` rejects that with `SmokeBlocked("input", "process-local event has no post-target sample inside the frozen horizon")` (`retroarch_smoke.py:7857-7858`), which then hits WR-02's traceback. A manifest that passes the driver's own validation can therefore crash the run.
**Fix:** Either require a minimum in `load_manifest()`/`build_route_masks()` (`active_frames > 1440`, the last release window end) or clip `route_events()` to `frame < active_frames` so no transition targets the horizon.

### WR-04: New unit-test module is not registered with CTest/CI

**File:** `tests/mvs/test_qualify_local_lastresort.py:1`, `CMakeLists.txt:1064-1069`
**Issue:** The sibling replay tests are wired as CTest (`add_test(NAME mvs_replay_route ...)` runs `tests/mvs/test_replay_route.py`), but the new `tests/mvs/test_qualify_local_lastresort.py` is not added anywhere in `CMakeLists.txt`, and the `unittest discover` tests are scoped to `tests/libretro` with specific patterns. The 27 new tests only run when invoked by hand, so a regression in the driver or the gnmv route guard will not fail CI.
**Fix:** Add a CTest entry analogous to `mvs_replay_route`:
```cmake
add_test(NAME mvs_qualify_local_lastresort
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/mvs/test_qualify_local_lastresort.py)
set_tests_properties(mvs_qualify_local_lastresort PROPERTIES
  LABELS "mvs;qualification-tools" TIMEOUT 60)
```

## Info

### IN-01: Unused `import re`

**File:** `tools/mvs/qualify_local_lastresort.py:20`
**Issue:** `re` is imported but never referenced (no `re.` use in the module). Dead import.
**Fix:** Remove `import re`.

### IN-02: Unused module constants

**File:** `tools/mvs/qualify_local_lastresort.py:32-35`
**Issue:** `DEFAULT_MANIFEST`, `DEFAULT_SCHEDULE`, `DEFAULT_PLAN`, and `DEFAULT_RECEIPT` are defined but never referenced; only `DEFAULT_READINESS` is used. The CLI requires explicit `--manifest`/`--output`, so these defaults are dead.
**Fix:** Remove the unused constants, or wire them into the CLI defaults if they were intended.

### IN-03: Weak movement predicate

**File:** `tools/mvs/qualify_local_lastresort.py:59`, `tools/mvs/qualify_local_lastresort.py:348-357`
**Issue:** `movement_changed` requires only 64 differing bytes between the last two captures out of 215,040 bytes (0.03%), with no region restriction. A blinking cursor or status flicker can satisfy it, weakening the "playable movement" evidence.
**Fix:** Raise the threshold substantially or compare a bounded playfield region (excluding status/HUD rows) so the predicate tracks actual scene motion.

### IN-04: Manifest `schedule` field is validated but never consumed (necessity)

**File:** `tools/mvs/qualify_local_lastresort.py:61-64`, `tools/mvs/qualify_local_lastresort.py:192-198`, `tools/mvs/qualify_local_lastresort.py:310-334`, `tools/mvs/qualify_local_lastresort.py:441-470`
**Category:** necessity
**Issue:** `load_manifest()` requires a bounded, regular `schedule` path, and `run(..., require_schedule=True)` additionally requires it to exist, but neither `prepare()` nor `run()` ever opens or reads `manifest["schedule"]`. `prepare()` writes its own `output/lresort-schedule.json`, `run()` rebuilds masks from `active_frames`, and the receipt hash is recomputed from the masks via `_schedule_digest()`. The required file is a phantom input that adds a failure mode with no effect. Evidence: no read of `manifest["schedule"]` exists in the module, and `run()` passes only `route_events(masks)`/`active_frames` to the smoke.
**Fix:** Either consume the schedule file (e.g., read and cross-check its masks/digest against `build_route_masks(active_frames)`) or drop the field and the `require_schedule` check.

### IN-05: Manifest negative tests pass for the wrong reason without the pinned bundle

**File:** `tests/mvs/test_qualify_local_lastresort.py:117-149`
**Issue:** `load_manifest()` resolves the `retroarch` field first (`qualify_local_lastresort.py:188-189`). On a host without `/Applications/RetroArch.app`, every negative test in `ManifestTests` (outside the skipped happy path) raises `LastResortError` from the missing pinned bundle before it ever reaches the path/bounds condition under test, so the tests pass without exercising their named behavior. They do run correctly on this host, but they are not hermetic.
**Fix:** Patch `qll.RETROARCH_BUNDLE`/the retroarch resolution to a temporary directory (or assert the specific failure token) so each test isolates the condition it claims to test.

### IN-06: `OSError` messages can carry absolute paths to stderr

**File:** `tools/mvs/qualify_local_lastresort.py:510-512`
**Issue:** `main()` catches `OSError` and prints `json.dumps(str(error)[:256])`. `OSError` strings routinely include the offending absolute path (e.g., a failed `write_schedule` or receipt write), which conflicts with the tool's "never include private paths" posture even though this is local stderr rather than a receipt.
**Fix:** Print a fixed token plus the error class for `OSError`, or redact with `tools/private_paths.redact` before printing.

### IN-07: `PrepareTests` patch and no-launch assertion are vacuous

**File:** `tests/mvs/test_qualify_local_lastresort.py:299-313`
**Issue:** The test patches `qll._load_smoke` and asserts `fake_smoke.run_mvs_active_scene.assert_not_called()`, but `prepare()` never calls `_load_smoke` or `run_mvs_active_scene`, so the assertion cannot fail and the test does not prove the no-launch property it claims.
**Fix:** Assert on the observable artifact (no frontend subprocess/process record created, plan `launch_authorized is False`) or remove the vacuous mock.

---

_Reviewed: 2026-12-14T21:45:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
