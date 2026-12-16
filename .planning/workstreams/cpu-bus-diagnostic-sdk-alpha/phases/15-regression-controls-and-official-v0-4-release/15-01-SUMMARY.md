---
phase: 15-regression-controls-and-official-v0-4-release
plan: 01
subsystem: release
tags: [merge, release-please, schema-v2, rights, history-allowlist, docs]

requires:
  - phase: 14
    provides: Tested milestone head with the admitted CPU/board coverage
provides:
  - milestone branch with origin/main (v0.2.3) as an ancestor
  - branch schema-v2 release workflow retained with three player archives, sidecars and release-manifest.json
  - official v0.4.0 delivery docs and lockstep README/contracts
  - rebound fixture/inventory rights rows and regenerated history allowlist
  - "Release-As: 0.4.0" frozen HEAD for the regression controls
affects: [15-02, 15-03, 15-04, 15-05]

actuals:
  tokens: 129135
  tasks: 3
  commits: 22
  plan_head_before: 63f793ce2b30fb3fa765312b5693bb5c1a20f818
  plan_head_after: c14f7841b01414b13cbc7968aa28b7de9e7dafaa

tech-stack:
  added: []
  patterns:
    - Per-path merge resolution by branch-owned path class
    - Rights fixture -> inventory -> history-allowlist cascade
    - Release-As empty-commit version override

key-files:
  created: []
  modified:
    - .release-please-manifest.json
    - .github/workflows/release.yml
    - CHANGELOG.md
    - README.md
    - docs/first-play.md
    - docs/install-macos.md
    - docs/releasing.md
    - docs/rights-inventory.md
    - docs/history-allowlist.json
    - tests/fixture/rights-manifest.json
    - tests/consumers/check_package.py
    - tools/verify_playable.py

key-decisions:
  - "Take only .release-please-manifest.json from origin/main (0.2.3); keep every branch-owned path and the schema-v2 release workflow."
  - "Drop main's byte-identical v0.1 phase-03 and first-playable-game phase-04 planning copies; the branch already archives them under milestones/."
  - "Force v0.4.0 with an empty Release-As commit; leave the manifest at the last released version 0.2.3."
  - "Restore the user's pre-merge worktree changes from the named stash after the gates; the unrelated older stash stays untouched."

patterns-established:
  - "Merge resolution: resolve each unmerged path, never a blanket side sweep; branch-owned paths keep branch bytes."
  - "Rights cascade: docs commit -> fixture rebind -> inventory rebind -> generated history allowlist."

requirements-completed: []
# DEL-09 is shared by 15-01, 15-04 and 15-05; it stays Pending until 15-05 publishes.

coverage:
  - id: D1
    description: "Milestone branch merged with origin/main as an ancestor and the schema-v2 release workflow retained."
    requirement: DEL-09
    verification:
      - kind: unit
        ref: "tests/workflow/test_release_identity.py (9 tests)"
        status: pass
      - kind: unit
        ref: "tests/workflow/test_release_recovery.py (23 tests)"
        status: pass
      - kind: unit
        ref: "tests/workflow/test_release_build_reuse.py (18 tests)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Official v0.4.0 delivery docs and lockstep README/check_package/verify_playable contracts."
    requirement: DEL-09
    verification:
      - kind: unit
        ref: "python3 tests/consumers/check_package.py --case docs-readme"
        status: pass
      - kind: unit
        ref: "python3 tests/consumers/check_package.py --case capabilities"
        status: pass
      - kind: integration
        ref: "tools.verify_playable.check_player_docs"
        status: pass
    human_judgment: false
  - id: D3
    description: "Rebound rights rows, inventory row and regenerated history allowlist; release-prep gates pass."
    requirement: DEL-09
    verification:
      - kind: integration
        ref: "python3 tools/verify_playable.py --check-docs"
        status: pass
      - kind: integration
        ref: "python3 -c 'import tools.public_content as p; p.validate_repository_inventory()'"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_sdk.py --suite save (7 cases, 2265 assertions)"
        status: pass
      - kind: integration
        ref: "python3 tools/verify_playable.py --history-allowlist ci --base origin/main"
        status: pass
    human_judgment: false
  - id: D4
    description: "Empty Release-As: 0.4.0 commit frozen as the control HEAD."
    requirement: DEL-09
    verification:
      - kind: other
        ref: "git log -1 --format=%B | grep 'Release-As: 0.4.0'"
        status: pass
    human_judgment: false
  - id: D5
    description: "Pre-merge user worktree changes restored from the named stash."
    verification:
      - kind: other
        ref: "build/phase15/stash-restore.json + git stash list consistency"
        status: pass
    human_judgment: false

duration: "~45min"
completed: 2026-12-15
status: complete
---

# Phase 15 Plan 01: Merge, official-release boundary, and frozen v0.4.0 HEAD Summary

**origin/main v0.2.3 merged into the milestone branch with the schema-v2 release workflow intact, official v0.4.0 delivery docs and lockstep contracts updated, rights/history identities rebound, and an empty `Release-As: 0.4.0` commit frozen as the control HEAD.**

## Performance

- **Duration:** ~45 min (including two full save-suite runs at ~200 s critical path each)
- **Started:** 2026-12-15T19:11Z (first task commit)
- **Completed:** 2026-12-15
- **Tasks:** 3/3
- **Files modified:** 12 tracked plan files plus the merge-only planning additions

## Accomplishments

- Merged `origin/main` (`d030ad11`, v0.2.3) into `milestone/broad-mvs-compat`; `origin/main` is now an ancestor of the branch head.
- Kept the branch's schema-v2 release workflow (three player archives, three SHA-256 sidecars, `release-manifest.json`) and took only `.release-please-manifest.json` = `0.2.3` from main.
- Replaced the obsolete "no released Libretro core/info package" boundary with the official v0.4.0 delivery in README, first-play and install-macos, and updated `check_package.py`/`verify_playable.py` in lockstep.
- Added the `Release-As: 0.4.0` version-override rule to `docs/releasing.md` and marked the interim player runbook historical.
- Rebound the five fixture rights rows to the docs commit, the inventory fixture row to the fixture commit, and regenerated the history allowlist against `origin/main` (207 rows, base `d030ad11`).
- Froze `c14f7841` (empty `chore(release): prepare v0.4.0` / `Release-As: 0.4.0`) as the control HEAD and restored the user's pre-merge worktree changes cleanly.

## Task Commits

Each task was committed atomically:

1. **Task 1: Merge origin/main and prove the release identity path** - `c0281d22` (merge)
2. **Task 2: Official-release boundary docs and lockstep contracts** - `58be0b8e` (docs)
3. **Task 3a: Rebind fixture rights rows** - `dd3b65a4` (chore)
4. **Task 3b: Rebind rights inventory row** - `8429443a` (chore)
5. **Task 3c: Regenerate history allowlist** - `29053a46` (chore)
6. **Task 3d: Freeze Release-As HEAD** - `c14f7841` (chore/release)

**Plan metadata:** committed after the frozen HEAD; touches only `.planning/`.

_Measured `git rev-list --count 63f793ce..c14f7841` = 22; this includes the 16 `origin/main` commits integrated by the merge plus the six plan-owned commits above._

## Files Created/Modified

- `.release-please-manifest.json` — main's `0.2.3` (last released version, not the override).
- `.github/workflows/release.yml` — branch schema-v2 workflow retained byte-identically.
- `CHANGELOG.md` — accepted from main.
- `README.md` — official v0.4.0 player delivery; private media/general compatibility remain pending.
- `docs/first-play.md` — official `glueyneo-player-0.4.0-<platform>.tar.gz` + `.sha256` + `release-manifest.json` route.
- `docs/install-macos.md` — official v0.4.0 archive, sidecar, manifest; install/BIOS/control sections retained.
- `docs/releasing.md` — `Release-As: 0.4.0` rule; interim runbook marked historical.
- `tests/consumers/check_package.py` — official-delivery and pending-boundary claims.
- `tools/verify_playable.py` — official-delivery README assertion.
- `tests/fixture/rights-manifest.json` — five rows rebound to the docs commit.
- `docs/rights-inventory.md` — fixture-manifest row rebound.
- `docs/history-allowlist.json` — regenerated against `origin/main`.

## Decisions Made

- Only `.release-please-manifest.json` takes main's side; every branch-owned path keeps branch bytes. The manifest stays at `0.2.3`, not `0.4.0`; the version override is an empty `Release-As` commit.
- Main's v0.1 phase-03 files and the first-playable-game phase-04 workstream copy were dropped because the branch already archives byte-identical copies under `.planning/milestones/`. Keeping them duplicated the CI hosted receipt and shifted the history-allowlist review anchor to main's squash merge, breaking the pre-ship review ordering gate.
- The save suite confirmed `save_source_identity_sha256 = 15b256df…`; `docs/native-save.md` was left unchanged.
- DEL-09 remains Pending: 15-01 prepares the release, but publication and anonymous-download verification belong to 15-04/15-05.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Dropped duplicate planning copies from the merge**
- **Found during:** Task 1 / Task 3 (history allowlist regeneration)
- **Issue:** The merge auto-added main's `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/03-*` (15 files) and `.planning/workstreams/first-playable-game/phases/04-*` (157 files). The branch archives byte-identical copies under `.planning/milestones/`. The phase-03 duplicate broke the CI-policy "exactly one hosted receipt" check; the phase-04 duplicate changed `_review_round_anchor` to main's squash merge, so the pre-ship review citations no longer descended from their round and `--history-allowlist write` refused.
- **Fix:** Rebuilt the merge with those duplicate paths excluded from the start (the merge commit itself no longer adds them), keeping the branch archives and the genuinely main-only phase-05 planning.
- **Files modified:** `.planning/workstreams/...` (157 + 15 duplicate paths not added)
- **Verification:** `git log --diff-filter=A HEAD -- .../04-REVIEW-GAPS.md` anchors at `eeeffaf`; history allowlist writes 207 rows; CI policy passes.
- **Committed in:** `c0281d22` (merge)

**2. [Rule 1 - Bug] Rebased the rights cascade onto the rewritten merge**
- **Found during:** Task 3
- **Issue:** Rewriting the merge changed the Task 2 and fixture commit SHAs; the rebind rows still cited the old (now orphaned) revisions.
- **Fix:** Re-applied the docs commit, rebound the fixture rows to the new docs commit `58be0b8e`, then rebound the inventory row to the new fixture commit `dd3b65a4`.
- **Verification:** History allowlist write and CI check pass; the final tree is byte-identical to the pre-rewrite tree (`git diff d15ec784 HEAD` empty).
- **Committed in:** `dd3b65a4`, `8429443a`

### Ordering note (not a failure)

- Task 2's automated `python3 tests/workflow/test_ci_policy.py` reaches the public-content control suite, which reads the fixture rights rows. Those rows are necessarily stale until Task 3's rebind, so the Task 2 run reported the three rights-provenance failures while the substantive Task 2 signals (README claims, config, protected-merge phrases, player-docs contract) all passed. The full CI-policy suite passes after Task 3.

---

**Total deviations:** 2 auto-fixed (both merge-resolution correctness fixes). No scope creep.

## Issues Encountered

- The history allowlist generator's review anchor depends on the first commit that added the round's review file; main's squash merge re-added the first-playable-game phase-04 tree and shifted that anchor. Excluding the duplicate from the merge restored the original branch anchor (`eeeffaf`).
- The save suite ran twice (~200 s each) because the release freeze requires a clean-tree result and a final verify-chain result; both reported the same 7 cases / 2,265 assertions / `15b256df…` identity.

## User Setup Required

None — no external service configuration was required. The user's pre-merge worktree changes were restored from the named stash; the unrelated older stash `4051c922` remains untouched.

## Next Phase Readiness

- The frozen control HEAD is `c14f7841b01414b13cbc7968aa28b7de9e7dafaa` (`build/phase15/frozen-head.txt`).
- 15-02 can build the MSX route/state controls at that HEAD; only `.planning/` changes since the freeze are allowed.
- `origin/main` is an ancestor, the manifest is `0.2.3`, and the tip history carries `Release-As: 0.4.0`.
- No branch release assets were dropped; the schema-v2 workflow is byte-identical to the branch head.

---

*Phase: 15-regression-controls-and-official-v0-4-release*
*Completed: 2026-12-15*

## Self-Check: PASSED

- SUMMARY.md exists.
- All task commits (`c0281d22`, `58be0b8e`, `dd3b65a4`, `8429443a`, `29053a46`, `c14f7841`) are ancestors of HEAD.
- `origin/main` is an ancestor of HEAD; the root manifest is `0.2.3`; the frozen HEAD is `c14f7841`.
- The metadata commit is the current HEAD and touches only `.planning/`; the user's restored worktree changes remain uncommitted.
