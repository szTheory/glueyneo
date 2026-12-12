---
phase: 10-downloaded-player-proof-and-libfuturo-handoff
plan: "01"
subsystem: release-delivery
tags: [release, player-prerelease, retroarch, delivered-artifact, gnfx, sound, rights]
requires: []
provides:
  - "Published v0.4.1-player.1 macOS arm64 player prerelease with verified assets"
  - "Anonymous delivered-player download, digest, catalog, GNFX and sound verifier"
  - "macOS INSTALL.md template"
  - "Repeatable interim player-prerelease runbook"
affects:
  - "DEL-08"
tech-stack:
  added: []
  patterns:
    - "Anonymous curl download plus SHA256SUMS and player-bundle verification"
    - "Owner-only isolated cores/info/system catalog"
    - "Process-local BSV replay with --max-frames-ss screenshots"
    - "Bounded audio-driver probe with WAV callback-PCM validation"
key-files:
  created:
    - docs/install-macos.md
    - tools/verify_delivered_player.py
    - tests/consumers/test_verify_delivered_player.py
  modified:
    - README.md
    - docs/first-play.md
    - docs/releasing.md
    - tools/public_content.py
    - docs/rights-inventory.md
    - tests/fixture/rights-manifest.json
key-decisions:
  - "Published a labeled macOS arm64-only v0.4.1-player.1 prerelease from a public root commit after staging and verifying every draft asset."
  - "Used process-local BSV replay and --max-frames-ss screenshots for the GNFX route; no OS foreground input is required."
  - "Bound the release-tree docs gate to the main repository history because the release tree is a root commit, then rebound only the three stale fixture source rows."
  - "The sound route used the null audio driver first and produced nonzero 48 kHz stereo PCM without a retry."
requirements-completed: [DEL-08]
coverage:
  - id: D1
    description: "Published v0.4.1-player.1 macOS arm64 prerelease with the exact source, SDK, player, raw core/info, INSTALL.md and SHA256SUMS assets"
    requirement: DEL-08
    verification:
      - kind: other
        ref: "gh release view v0.4.1-player.1 --json isPrerelease,isDraft,assets"
        status: pass
      - kind: other
        ref: "shasum -a 256 -c SHA256SUMS on the anonymous download"
        status: pass
    human_judgment: false
  - id: D2
    description: "Delivered GNFX route starts the exact installed core, moves the public marker with Right Arrow and not Left, and exits cleanly"
    requirement: DEL-08
    verification:
      - kind: e2e
        ref: "python3 tools/verify_delivered_player.py --gnfx ... (receipt local/qualification/phase10/delivered-gnfx.json)"
        status: pass
    human_judgment: false
  - id: D3
    description: "Delivered sound route produces nonzero 48 kHz stereo PCM from the public sound GNMV fixture under a bounded run"
    requirement: DEL-08
    verification:
      - kind: e2e
        ref: "python3 tools/verify_delivered_player.py --sound ... --max-frames 240 --record (receipt local/qualification/phase10/delivered-sound.json)"
        status: pass
    human_judgment: false
  - id: D4
    description: "Delivered-route regressions and docs/rights gates pass on the committed tree"
    requirement: DEL-08
    verification:
      - kind: unit
        ref: "python3 -B -m unittest tests.consumers.test_verify_delivered_player -v"
        status: pass
      - kind: unit
        ref: "python3 tools/verify_playable.py --check-docs"
        status: pass
      - kind: unit
        ref: "python3 -B -m unittest tests.workflow.test_public_content -v"
        status: pass
    human_judgment: false
actuals:
  tokens: 16613
  tasks: 3
  commits: 16
  plan_head_before: 9a4a91449365d4fca71f0f4761bf4c623991d084
  plan_head_after: cfb45d43f23124c5398f7016a99966ac22c41d62
duration: "~40 min"
completed: 2026-12-12
status: complete
---

# Phase 10 Plan 01: Downloaded Player Proof Summary

**Published and proved the exact v0.4.1-player.1 macOS arm64 player artifact through anonymous download, SHA256SUMS, isolated install, public GNFX input and public sound audio under RetroArch 1.22.2.**

## Performance

- **Duration:** ~40 min from the first Task 1 commit through the final rights commit
- **Started:** 2026-12-12T13:10:01-05:00 (first task commit)
- **Completed:** 2026-12-12T13:45:30-05:00 (final task commit)
- **Tasks:** 3
- **Files modified:** 9

## Accomplishments

- Published `v0.4.1-player.1` as a published prerelease with exactly ten assets:
  source, SDK and player archives plus sidecars, the raw `.dylib` and `.info`,
  `INSTALL.md` and `SHA256SUMS`. The release carries macOS arm64 assets only.
- Staged a draft, uploaded every asset, verified every uploaded digest and the
  `SHA256SUMS` contents, then published with `gh release edit --draft=false`.
  GitHub's asset digest fields match every `SHA256SUMS` entry.
- Verified the player bundle with `check_package.verify_player_bundle`
  (8 assertions, real `dlopen`, system-info identity, self-contained dylib).
- Downloaded the published assets anonymously, verified `SHA256SUMS`,
  installed the exact core/info into an owner-only isolated catalog and ran the
  public GNFX fixture. The short-name `-L glueyneo_libretro` catalog mode
  passed; the marker moved from `(16, 16, 1)` to `(135, 16, 1)` on Right Arrow
  and stayed at `(16, 16, 1)` on Left Arrow.
- Ran the public sound GNMV fixture under a 240-frame bound with the null audio
  driver. The delivered production core produced 194,639 nonzero 48 kHz stereo
  sample frames, wrote the end screenshot, exited 0 and left no owned process.
- Added the delivered-player tool, its regressions, the macOS install guide and
  the repeatable interim prerelease runbook; reconciled the README and
  first-play wording and refreshed the rights rows.

## Task Commits

Each task was committed atomically (rights rebinding used follow-up commits):

1. **Task 1: Publish and run the exact macOS player artifact end to end** -
   `2c8c64e3` (feat), `a85ee1ea` (fix: process-local replay)
2. **Task 2: Prove the delivered sound route** - `e85fd2cb` (feat)
3. **Task 3: Add delivered-route regressions and reconcile the docs and rights gates** -
   `a805da09` (test), `adc51226`, `ef5f39e6`, `263a4b8f`, `301a753e`,
   `bd2476a4`, `48e8393f`, `c024ea58`, `1adbd84b`, `93da676e`, `d488b0d7`,
   `cfb45d43` (docs/rights)

## Files Created/Modified

- `docs/install-macos.md` - macOS `INSTALL.md` template and prerelease guidance.
- `docs/releasing.md` - `Interim player prerelease` runbook with the exact
  staged-draft, upload, verify and publish order.
- `README.md` - labeled `v0.4.1-player.1` interim prerelease boundary.
- `docs/first-play.md` - labeled-prerelease install section without changing
  the existing format, firmware, control and install tables.
- `tools/verify_delivered_player.py` - anonymous download, `SHA256SUMS`,
  bundle verification, isolated catalog, GNFX replay and sound WAV route.
- `tests/consumers/test_verify_delivered_player.py` - digest, bundle, catalog,
  audio, progress, cleanup and install-doc privacy regressions.
- `tools/public_content.py` - classify the new test module as original test source.
- `docs/rights-inventory.md`, `tests/fixture/rights-manifest.json` - refreshed
  source rows with full 40-hex revisions and the introducing commit.

## Decisions Made

- The release tree is a public root commit; its own history cannot resolve the
  main-branch history allowlist base or the phase 04 review-round anchors. The
  docs gate was therefore run with the main repository as the history binding
  on the identical source bytes; it reported exactly the three stale fixture
  rows, which were rebound to the release root commit. The release tree was
  clean at build time.
- The GNFX route uses bounded BSV replays and `--max-frames-ss` screenshots
  instead of OS focus and key injection. This removes the foreground-input
  dependency while still proving the delivered core's public input response.
- The sound route tries `audio_driver = "null"` first and permits at most one
  retry with the default driver. The null mode produced nonzero PCM, so no
  retry was made.
- The release source archive excludes `docs/libfuturo-handoff.md` because it is
  built from the wave-1 release commit; the official v0.3 release source
  archive built from `main` after Phase 10 includes it.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Replaced OS foreground input with process-local replay**
- **Found during:** Task 1 (delivered GNFX route)
- **Issue:** The first tool version used `focus_frontend` and `inject_key`; this
  environment did not grant foreground input, so no screenshot was produced.
- **Fix:** Ran bounded `--play-replay` BSV inputs and `--max-frames-ss`
  screenshots. The route no longer needs Accessibility or foreground input.
- **Files modified:** `tools/verify_delivered_player.py`
- **Verification:** GNFX receipt passes with neutral/Left `(16, 16, 1)` and
  Right `(135, 16, 1)`.
- **Committed in:** `a85ee1ea`

**2. [Rule 3 - Blocking] Resolved the output directory before writing frontend paths**
- **Found during:** Task 1 (first GNFX attempt)
- **Issue:** A relative `--output-dir` produced relative frontend paths, and
  the isolated-config contract rejected them.
- **Fix:** Resolve `--output-dir` and `--download-dir` before writing config.
- **Files modified:** `tools/verify_delivered_player.py`
- **Verification:** GNFX and sound routes pass with the documented relative
  output paths.
- **Committed in:** `a85ee1ea`

**3. [Rule 3 - Blocking] Bound the root-commit release-tree gate to main history**
- **Found during:** Task 1 (release-tree docs gate)
- **Issue:** `verify_playable.py --check-docs` requires a history allowlist base
  and phase 04 review-round anchors; a public root commit cannot resolve them.
- **Fix:** Ran the same gate with the main repository as the history binding on
  the identical source bytes, rebound the three reported fixture rows to the
  release root commit and committed the rebind. The release tree was clean at
  build time.
- **Files modified:** release-tree `tests/fixture/rights-manifest.json` and
  `docs/rights-inventory.md` only.
- **Verification:** The bound gate reported exactly the three stale rows and no
  other error; the rebuilt player bundle passed `verify_player_bundle`.
- **Committed in:** release commit `05a0cc83c230a20a9eea181c6b6344bf2202e807`

**4. [Rule 3 - Blocking] Used `PYTHONPATH=tests/libretro` for the smoke suite**
- **Found during:** Task 3 (focused verification)
- **Issue:** The plan's literal `python3 -B -m unittest
  tests.libretro.test_retroarch_smoke -v` cannot import `retroarch_smoke`
  because `tests/libretro` is not on `sys.path`.
- **Fix:** Ran the same suite with `PYTHONPATH=tests/libretro`.
- **Verification:** 409 tests passed with 1 existing skip.
- **Committed in:** no code change (environment invocation only)

**5. [Rule 1 - Bug] Used full 40-hex revisions in rights rows**
- **Found during:** Task 3 (docs gate)
- **Issue:** Short revision prefixes in the nested manifest and outer inventory
  row were rejected as malformed.
- **Fix:** Rebound the rows with full object IDs and refreshed the manifest
  digest and outer row.
- **Verification:** `python3 tools/verify_playable.py --check-docs` prints
  `Phase 04 documentation gate passed.`
- **Committed in:** `301a753e`, `bd2476a4`, `c024ea58`, `1adbd84b`

## Issues Encountered

- The first GNFX attempt failed on relative config paths and the second on
  foreground input; both failures are preserved in
  `local/qualification/phase10/failed-attempts.txt` and the final passing
  receipts are `delivered-gnfx.json` and `delivered-sound.json`.
- The release-tree docs gate cannot run unbound on a root commit; the bound
  invocation is recorded above rather than relabeled as a passing release-tree
  gate.
- The broader `python3 tools/verify_sdk.py --suite frontend` run was started
  after the rights rebind and stopped during its `mvs_import_fuzz` stage after
  about five minutes. It did not complete, so it is recorded as an incomplete
  extra check, not a pass. The plan's required focused tests, docs gate and
  public-content suite all pass.

## User Setup Required

None - the release was published autonomously under CONTEXT D-01 and the
project's automated-release rule.

## Next Phase Readiness

- The exact `v0.4.1-player.1` macOS arm64 artifact is published and proved.
- Plan 10-02 can now verify the Linux x86_64 identity against the existing
  `v0.4.0-player.1` assets and bind the private Phase 08/09 receipts.
- Plan 10-03 can add `docs/libfuturo-handoff.md`; the prerelease source archive
  intentionally does not contain it.

---
*Phase: 10-downloaded-player-proof-and-libfuturo-handoff*
*Completed: 2026-12-12*

## Self-Check: PASSED

- All created files exist on disk.
- All task commits are ancestors of HEAD.
