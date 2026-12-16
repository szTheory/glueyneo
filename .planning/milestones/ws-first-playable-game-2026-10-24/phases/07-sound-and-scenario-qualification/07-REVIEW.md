---
phase: 07-sound-and-scenario-qualification
reviewed: 2026-10-25T00:08:13Z
depth: deep
files_reviewed: 46
files_reviewed_list:
  - CMakeLists.txt
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - include/glueyneo/glueyneo.h
  - src/chips/ym2610_candidate.cpp
  - src/chips/ym2610_candidate.h
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/audio/test_design_mvs_pcm.py
  - tests/chips/check_ym2610.py
  - tests/chips/test_ym2610.c
  - tests/consumers/CMakeLists.txt
  - tests/consumers/check_package.py
  - tests/consumers/sound_consumer.c
  - tests/consumers/test_exports.py
  - tests/consumers/test_playable_install.py
  - tests/fixture/public_sound_guest.c
  - tests/fixture/rights-manifest.json
  - tests/fixture/test_public_sound_guest.c
  - tests/libretro/callback_harness.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_frontend_replay.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/fuzz_import.c
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/owned_cpu/test_semantics.c
  - tests/sdk/test_matrix_evidence.py
  - tests/sdk/test_sdk.c
  - tests/tools/test_verify_playable.py
  - third_party/ymfm/src/ymfm_opn.cpp
  - third_party/ymfm/src/ymfm_opn.h
  - tools/audio/design_mvs_pcm.py
  - tools/mvs/frontend_replay.py
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/sdk_evidence.py
  - tools/verify_playable.py
  - tools/verify_sdk.py
  - docs/first-playable-build.md
  - docs/ownership-and-errors.md
  - docs/audio-contract.md
  - docs/mvs-media.md
  - docs/rights-inventory.md
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 07: Code Review Report

**Reviewed:** 2026-10-25T00:08:13Z  
**Depth:** deep  
**Files Reviewed:** 46  
**Status:** clean

## Summary

Reviewed the Phase07 runtime, PCM converter, C consumer, callback/replay and qualification paths at source revision `1c6fa1a7`, including deterministic-input repair `50bfdc45` and metadata-only repair `dc8a734a`. Reviewed the first-playable and ownership documentation at `1c6fa1a7`, and the final audio, media-scope and rights-inventory documentation at `2f7e9731`. The ownership/API statements match the reviewed C interface. The historical Phase04 frontend status remains tied to its tracked receipt; the headless procedure explicitly does not refresh it. Re-reviewed the source-identity repair at `d597e9ff` against `72d4f8ed`; the prior WR-01 is resolved. `RELEVANT_FILES` now includes both replay paths and the installed-consumer audio contract, and the new synthetic mutation regression asserts that each changes the identity digest and sets the dirty flag. The test fixture contains no nonexistent header path. The BIOS wording issue in WR-02 is resolved by the current documentation clarification; no remaining reproducible finding was identified in the reviewed scope.

The 11 previously uninventoried candidate test/consumer paths were checked against their contents: they are authored source, generators or synthetic assertions, not copied private captures or game/BIOS payloads. The current rights inventory comparison covers all candidates. No tests were run by this reviewer; verification runs remain with the execute owner. Physical audibility and recognizable-game-sound remain explicitly unknown and pending human evidence.

## Narrative Findings (AI reviewer)

### WR-01: [RESOLVED WARNING] Frontend replay evaluator was absent from the verifier source identity

**Original finding:** `tools/sdk_evidence.py:122-154`, `tools/sdk_evidence.py:463-468`

**Original issue:** `public_source_identity()` hashes the explicit `RELEVANT_FILES` list and asks Git for dirty status only on those paths. The phase-added `tools/mvs/frontend_replay.py`, which evaluates complete RGB/PCM replay evidence, and its regression file `tests/libretro/test_frontend_replay.py` were omitted. A working-tree-only edit to either path could therefore leave the digest and dirty flag unchanged.

**Resolution verified in:** `tools/sdk_evidence.py:146-147`, `tests/sdk/test_matrix_evidence.py:331-365` at `d597e9ff`.

**Disposition:** Resolved. The three actual identity dependencies (replay helper, its tests, and `docs/audio-contract.md`) are included in `RELEVANT_FILES`. The regression creates temporary synthetic files, mutates each path, and asserts both the digest change and dirty-pathspec result. The earlier tentative `tests/fixture/public_sound_guest.h` target was correctly removed; no such header exists. I inspected the regression but did not run it.

### WR-02: [RESOLVED WARNING] BIOS exclusion wording conflicted with the generated sound fixture's BIOS role

**File:** `docs/first-playable-build.md:3`

**Original issue:** The procedure now includes a generated GNMV sound fixture, but the previous sentence said the procedure did not “package a ... BIOS.” The fixture has a BIOS-role region containing original launch code, as documented by `tests/fixture/rights-manifest.json` (`sound_fixture.launch_substitute`).

**Resolution verified:** The current line explicitly says both fixtures come from original source, the GNMV BIOS-role bytes are an original launch substitute, and no commercial game ROM or production/SNK BIOS is used or packaged.

**Disposition:** Resolved. This describes the synthetic fixture accurately while keeping the external-media exclusion precise.

---

_Reviewed: 2026-10-25T00:08:13Z_  
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: deep_
