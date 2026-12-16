---
phase: 05-selected-mvs-boot
plan: 05-14
reviewed: 2026-10-15T23:55:54Z
initial_reviewed: 2026-10-15T23:46:10Z
re_reviewed: 2026-10-15T23:55:54Z
depth: deep
base: 2eeb938084822e70abe003e75cd081377891400e
head: 191c811abc18ae3118d8908a883681e084980e52
files_reviewed: 12
files_reviewed_list:
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/mvs/mvs_protocol.c
  - src/sdk_private.h
  - tests/consumers/check_package.py
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - docs/mvs-media.md
  - docs/rights-inventory.md
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
selected_acceptance: unestablished
initial_review_findings:
  critical: 1
  total: 1
---

# Phase 05 Plan 05-14 Closeout Review

## Summary

The initial review covered the complete tracked diff from `2eeb938084822e70abe003e75cd081377891400e` through `daa722583bf7a2975b47e3a3d99b4d99fee0c4b0`, including the native input API and observer, bus/protocol wiring, Libretro adapter, bounded native script, local wrapper, synthetic controls, source/rights records, and current phase contracts. The first re-review inspected the three worktree deltas in `tools/mvs/qualify_local_boot.py`, `tests/mvs/test_mvs_qualification.py`, and `docs/mvs-media.md`; those exact files were then committed as `9c556c2ee2a46d60b2ef1dd5b619aa1268b33a8e`, followed by the rights-inventory update at final HEAD `191c811abc18ae3118d8908a883681e084980e52`. The 12 unique reviewable implementation, test, and evidence files are listed in the frontmatter. The other 14 changed paths are `.planning/debug/knowledge-base.md`, `.planning/debug/resolved/phase05-input-response-false.md`, workstream `ROADMAP.md` and `STATE.md`, and phase artifacts `05-13-PLAN.md`, `05-14-DEBUG-REVIEW.md`, `05-14-PLAN.md`, historical `05-14-REVIEW.md`, `05-15-PLAN.md`, `05-16-PLAN.md`, `05-17-PLAN.md`, `05-28-PLAN.md`, `05-33-PLAN.md`, and `05-VALIDATION.md`. I read the active plan/status/debug receipts for their contract and completion boundaries and treated these planning/debug/validation/continuity paths as documentation, not runtime implementation.

The historical **CR-01** timeout false positive is repaired for the documented source-semantic BIOS P1 indication contract. The public result requires an accepted attract entry, distinct ordered host coin and P1 Start edges, a BIOS-region guest write setting P1 bit 0 of `BIOS_START_FLAG` at `$10FDB4` after the latest Start edge, and a later guest fetch at `PLAYER_START` `$000128`. The independent timer-only guest polls both status registers but ignores their values, then enters `PLAYER_START` without the BIOS flag; it remains negative. P2-only, stale, cleared, cartridge-written, byte/word-lane, edge-epoch, reset, isolation, and callback controls cover adjacent cases. The source distinguishes the indication from post-return game acceptance and credit deduction; the implementation makes no arbitrary-BIOS causal or physical-board claim. No selected media, frontend, or hosted action was run in this review.

Input bit mapping is consistent with the cited status-register fields and polarity: coin 1 is active-low bit 0 at `$320001`, and P1 Start is active-low bit 0 of the `$380000` high byte. The adapter samples Select/Start, runs one bounded MVS frame, presents its owned black buffer, and emits the fixed indication log once per load. The script parser bounds frames to 1–64 and requires coin before Start. The source, rights, and fixture claims reviewed in the original pass matched their then-current documents; the source gate, rights identities, G3, and public-content receipts cited below apply to the committed revision before the CR-02 worktree delta and must be refreshed for the updated files.

At the first CR-02 re-review snapshot, the logged CTest 34/34, SDK matrix, 141-row source gate, exact G3 (216 segment-3 commits / 196 media digests / 49 media names / zero guest PCs), 23/23 mutation suite, and HEAD-scoped public-content scan covered the committed implementation at `daa7225`, not the wrapper repair. That snapshot's updated CTest was still at 1/2. The final committed repair's evidence and the remaining owned-debug gate are recorded in the final binding addendum below. Repository checks do not establish selected-media response, Phase 05 completion, or requirement completion.

The current worktree also contains three unrelated pre-existing changes, excluded from this review and from the implementation scope: `.planning/config.json`, `.planning/preparation/2026-10-04-gsd-verification-loop.md`, and untracked `.planning/preparation/2026-10-09-sibling-lessons.md`. The source/documentation changes are parent-owned commits; I changed only this report.

## Initial Review Finding (Historical; repaired in re-review)

### Critical Issues

#### CR-02: The freshness gate does not bind the native qualifier executable

**Severity:** BLOCKER

**File:** `tools/mvs/qualify_local_boot.py:653-676, 746-770`

**Issue:** `ensure_fresh_qualifier` removes and hashes the configured `mvs_importer`, but it does not bind the bytes of `build/sdk-debug/mvs_qualify`. The qualifier is trusted based on the incremental build and Ninja no-work result, which depend on output timestamps. `run_selected_qualification` then executes the fixed qualifier path without an identity check, and `safe_result` validates only the JSON shape and token values. A same-path stale qualifier from the pre-repair implementation at commit `72cfef9` supports `--input-script` and emits `input_response: observed` from host-edge ordering plus a `PLAYER_START` transfer, without requiring the BIOS P1 flag. If that older executable is restored with a newer timestamp, the freshness check can accept it and the wrapper can reproduce the exact historical CR-01 false positive.

**Fix:** Include `mvs_qualify` in the freshness identity: remove its configured build artifact before the rebuild or capture its resolved path and SHA-256 after the rebuild, then recheck both immediately before invoking it. Fail closed if it changed. Add a same-path stale-runner substitution regression using the pre-repair behavior and assert that no scripted positive result is accepted.

## Re-review Addendum

**Re-reviewed:** 2026-10-15T23:50:37Z  
**Scope at that review snapshot:** The three worktree deltas later committed as `9c556c2ee2a46d60b2ef1dd5b619aa1268b33a8e`, re-read in the context of the full original base-to-HEAD implementation and the historical CR-01 contract. At that snapshot, HEAD remained `daa722583bf7a2975b47e3a3d99b4d99fee0c4b0` and the source repair was uncommitted.

**Current verdict:** CR-02 is closed for the reviewed worktree state. No additional in-scope finding remains, so the current finding counts in the frontmatter are zero. The original CR-02 record above is retained as the accurate finding against the initial review state, not as an open finding against this re-review state.

The wrapper now deletes both configured executables before rebuilding both targets, captures each rebuilt executable's resolved path and SHA-256, and checks that the qualifier identity remains unchanged after the Ninja no-work check and at the selected-run boundaries. `run_selected_qualification` refuses a missing or changed qualifier identity before media discovery, checks again before selected import, and checks once more after import immediately before guest invocation; execution uses the verified resolved path. `--check-fresh` also verifies the qualifier identity before it reports freshness. These checks close the reproduced same-path stale-runner case: newer timestamps do not restore trust in replaced bytes.

The added regression exercises replacement before selected import and after import, both with a newer timestamp; a missing qualifier identity; and the unchanged identity path. The replacement cases return `qualifier_stale`, preserve `qualification_invocation_state: not_started`, and do not accept the simulated old host-edge-only positive output. The unchanged case verifies the resolved runner path reaches execution. The build test also checks both old artifacts are absent when the rebuild starts and that both new identities are captured. I found no additional defect in those changes or a conflicting documentation claim. The documented residual limitation is a concurrent hostile writer replacing the executable in the interval between the final identity check and process launch; this re-review does not extend the contract to that race.

The first re-review did not execute selected media, a frontend, or a hosted action. Its inspected updated CTest was incomplete. The selected-media acceptance and Phase 05/requirement completion remain unestablished.

## Final Revision Binding Addendum

**Verified:** 2026-10-15T23:55:54Z  
**Final HEAD:** `191c811abc18ae3118d8908a883681e084980e52`  
**Verdict:** The committed source repair, rights identity, and completed evidence gates do not reopen CR-02 or add another review finding. Current review counts remain zero.

`git show` confirms that source commit `9c556c2ee2a46d60b2ef1dd5b619aa1268b33a8e` changes exactly the three re-reviewed paths: `tools/mvs/qualify_local_boot.py`, `tests/mvs/test_mvs_qualification.py`, and `docs/mvs-media.md`. The `tests/mvs/test_mvs_qualification.py` rights row at final HEAD records that exact source revision and SHA-256 `7c1208992de704a547f38c13052bf2923bcfe73855a469efbf935f1bed1e2735`, which matches the committed test blob. The subsequent commit `191c811abc18ae3118d8908a883681e084980e52` updates the rights inventory.

The completed repair evidence is consistent: `cr02-ctest-final.log` records both affected CTests passing (2/2; 170.30 seconds), and the matching `LastTest.log` records `qualification_runner` at 177/177. That CTest log finished just before source commit `9c556c2`; it ran against the repair worktree whose three changed paths are exactly those captured by that commit. The source repair adds no C/C++ changes after the earlier 34/34 CTest receipt. `cr02-mutation-final.log` reports 23/23; the final positive run `cr02-positive-v3.log` reports 40/40; `cr02-matrix-final.log` reports pass with 46 cases, 1,440 assertions, 10 lane executions and 27.594825 seconds; `cr02-fresh.log` contains `qualifier fresh`. The initial `cr02-positive-final.log` is a superseded failed run; the later `cr02-positive-v3.log` is the successful rerun and is the applicable receipt.

The saved `p14-sources.log` reports 141 source rows but predates commit `9c556c2`. That commit changes only the qualifier-freshness prose in `docs/mvs-media.md`, outside the S-row table, and the rights commit does not alter that document; the source rows gated by that receipt are unchanged at final HEAD. The post-commit `cr02-g3-final.log` reports 218 segment-3 commits, 196 media digests, 49 media names and zero guest PCs. The post-commit `cr02-public-final.log` has no findings and reports 50 passing rights items at `history_revision: HEAD`. I also reran `python3 tools/verify_playable.py --check-docs` at final HEAD; it exited 0 with “Phase 04 documentation gate passed.”

The required post-wave owned-debug CTest completed in `p14-owned-final.log`: 67/67 tests passed with zero failures in 156.23 seconds, including `qualification_runner` at 156.22 seconds. No selected media, frontend, or hosted action was run; selected-media acceptance and phase/requirement completion remain unestablished.

## Evidence and limits

The S29/S29b source contract says the System ROM can call `PLAYER_START` on title timeout and that `BIOS_START_FLAG` identifies the player(s) who pushed Start, active high, with P1 in bit 0. The observed API field and adapter log are therefore bounded to that BIOS indication and transfer. They do not claim that a game accepts the start, consumes credits, or that arbitrary BIOS code could not set the flag on another path.

The selected-media qualifier, RetroArch application, private archives, and hosted workflows were not invoked. The `--scripted-start` evidence remains synthetic, and `GAME-02`, `MEDIA-03`, `MEDIA-04`, Plan 05-14, and Phase 05 remain incomplete. No phase or requirement completion is implied by this review.

---

_Initial review: 2026-10-15T23:46:10Z_  
_Re-reviewed: 2026-10-15T23:50:37Z_  
_Final revision binding: 2026-10-15T23:55:54Z_  
_Reviewer: independent focused reviewer_  
_Depth: deep_
