---
phase: 10-downloaded-player-proof-and-libfuturo-handoff
plan: "02"
subsystem: evidence-binding
tags: [del-08, private-evidence, linux-identity, rights, report]
requires:
  - "10-01"
provides:
  - "Tracked DEL-08 report with public-fixture, private-bound and unverified evidence classes"
  - "Ignored private-evidence binding manifest and Phase 09 fresh-copy revalidation"
  - "Linux x86_64 artifact identity receipt for v0.4.0-player.1 without a gameplay claim"
  - "Truthful Phase 08 unavailable outcome with the exact freshness reason"
affects:
  - "DEL-08"
tech-stack:
  added: []
  patterns:
    - "Bind retained private receipts by SHA-256 and a non-sensitive identity subset"
    - "Rebind fresh copies by path-derived fields and their derived hashes only"
    - "Verify a non-macOS artifact by SHA256SUMS, archive and member digests without loading it"
key-files:
  created:
    - 10-DEL08-REPORT.md
    - tests/consumers/test_phase10_report.py
  modified:
    - tools/verify_delivered_player.py
    - tools/public_content.py
    - docs/rights-inventory.md
    - tests/fixture/rights-manifest.json
key-decisions:
  - "Bound the retained Phase 08/09 receipts by SHA-256 and the non-sensitive identity subset; kept full media/BIOS hashes, absolute paths and captures in an ignored binding manifest."
  - "Recorded the Phase 08 retained validator as unavailable with the exact _frontend_core_build_is_fresh evidence rather than rebuilding and changing the core hash."
  - "Rebased copied process logs and audio savestate override configs to the fresh paths because the strict validators compare RetroArch's logged absolute redirect path to the output directory."
  - "Verified the existing v0.4.0-player.1 Linux assets by SHA256SUMS, archive and member digests with runtime_claim none."
requirements-completed: [DEL-08]
coverage:
  - id: D1
    description: "Retained Phase 08/09 private evidence is bound by SHA-256 and revalidated without launching a frontend or core"
    requirement: DEL-08
    verification:
      - kind: other
        ref: "python3 -B local/qualification/phase10/check_phase08_outcome.py"
        status: pass
      - kind: other
        ref: "five qualify_local_lb2.py --validate-receipt runs on local/qualification/phase09/phase10-copies-*"
        status: pass
    human_judgment: false
  - id: D2
    description: "Existing v0.4.0-player.1 Linux x86_64 download/archive/member identity is verified without a runtime load"
    requirement: DEL-08
    verification:
      - kind: e2e
        ref: "python3 tools/verify_delivered_player.py --release-tag v0.4.0-player.1 --version 0.4.0 --platform linux-x86_64 --verify-platform-identity"
        status: pass
      - kind: unit
        ref: "python3 -B -m unittest tests.consumers.test_verify_delivered_player -v"
        status: pass
    human_judgment: false
  - id: D3
    description: "Tracked DEL-08 report separates three evidence classes and passes its privacy/completeness and rights gates"
    requirement: DEL-08
    verification:
      - kind: unit
        ref: "python3 -B -m unittest tests.consumers.test_phase10_report -v"
        status: pass
      - kind: unit
        ref: "python3 tools/verify_playable.py --check-docs"
        status: pass
      - kind: unit
        ref: "python3 -B -m unittest tests.workflow.test_public_content -v"
        status: pass
    human_judgment: false
actuals:
  tokens: 18600
  tasks: 3
  commits: 4
  plan_head_before: 6b59b63246a978660e94d3aeadd2793624b89bc6
  plan_head_after: 9c2a87a331d0bbc5767b50d95de34ad0cceaa8c6
duration: "~19 min"
completed: 2026-12-12
status: complete
---

# Phase 10 Plan 02: Retained Private Evidence and Linux Identity Summary

**Bound the retained Phase 08/09 commercial-scope receipts by exact identity, revalidated the five Phase 09 strict validators on rebound fresh copies, verified the existing v0.4.0-player.1 Linux artifact identity without loading it, and wrote the tracked three-class DEL-08 report.**

## Performance

- **Duration:** ~19 min (2026-12-12T18:53Z to 2026-12-12T19:11Z)
- **Tasks:** 3
- **Tracked commits:** 4
- **Tracked files modified:** 6

## Accomplishments

- Wrote the ignored `local/qualification/phase10/private-evidence-binding.json`
  (SHA-256 `80a5bf2fe4706ecf2528bfdddcc8334f33f946c9da7fe78ee932272b53575e9f`)
  with each retained receipt's relative path, SHA-256 and status, the full private
  identity set, and every validator outcome.
- Recorded the Phase 08 retained validator truthfully as `unavailable` with the exact
  `_frontend_core_build_is_fresh` evidence, the retained receipt SHA-256
  `16ca937169dd94fef6b483c2b7ab262abaf2231a5e560506d79d8fa84e66deed` and the unchanged
  core `c066cf233756eee1ab5cfaea1f14a9a10acef2725f964eb2cc008264a009fb9b`. No pass was
  claimed and nothing was rebuilt.
- Allocated the fresh owner-only root
  `local/qualification/phase09/phase10-copies-20261212T190226Z-1876cac5`, copied the
  retained route/input/audio directories, and rebound only path-derived fields and their
  derived hashes. All five strict validators passed: `input-compatibility`, `route`,
  `audio`, `continuation` and `policies`.
- Added `--verify-platform-identity` and verified the existing `v0.4.0-player.1` Linux
  x86_64 assets by anonymous download, `SHA256SUMS`, safe extraction and every member
  digest. The receipt records `release_tag: v0.4.0-player.1`, `version: 0.4.0`,
  `platform: linux-x86_64`, `runtime_claim: none` and the Linux core/info hashes. The
  `.so` was never loaded.
- Wrote `10-DEL08-REPORT.md` with the three evidence classes, both release tags and the
  exact receipt SHA-256s; added `tests/consumers/test_phase10_report.py`; classified the
  test as original test source; and refreshed the rights rows.

## Task Commits

1. **Task 1: Collect and validate the retained private evidence** — no tracked commit
   (all outputs are ignored private evidence under `local/`).
2. **Task 2: Verify the Linux artifact identity** — `b712d881` (feat).
3. **Task 3: Write the tracked DEL-08 report** — `9d415a1f` (feat/source),
   `a8c09087` (rights manifest row), `9c2a87a3` (inventory outer row).

## Files Created/Modified

- `10-DEL08-REPORT.md` — tracked three-class DEL-08 evidence report.
- `tests/consumers/test_phase10_report.py` — report completeness and privacy regression.
- `tools/verify_delivered_player.py` — `--verify-platform-identity` mode.
- `tools/public_content.py` — classify the report test as original test source.
- `docs/rights-inventory.md`, `tests/fixture/rights-manifest.json` — refreshed
  `tools/public_content.py` row and manifest outer row.
- Ignored evidence retained: `local/qualification/phase10/private-evidence-binding.json`,
  `delivered-linux.json`, `phase09-copy-root.txt`, `rebind_phase09_copies.py`,
  `check_phase08_outcome.py`, and
  `local/qualification/phase09/phase10-copies-20261212T190226Z-1876cac5/`.

## Decisions Made

- The Phase 08 retained validator is an explicit unavailable outcome, not a pass. The
  observation build is stale against current sources; rebuilding would change the core
  hash and break the retained receipt identity, so the build was left untouched.
- The fresh copies retain the private receipts as revalidation evidence; the retained
  receipt SHA-256s remain the binding and the copies are disposable.
- The Linux identity is bound to the distinct `v0.4.0-player.1` release, not the macOS
  `v0.4.1-player.1` release, and makes no runtime or gameplay claim.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Rebased copied logs and override configs to the fresh paths**
- **Found during:** Task 1 (first fresh-copy validation)
- **Issue:** The route and audio strict validators compare RetroArch's logged absolute
  savestate redirect path (`[Override] ... "*.state"`) and the audio child's
  `audio-savestate-override.cfg` savestate directory to the fresh output directory.
  Copying the receipts and manifests alone left those embedded absolute paths pointing at
  the retained evidence, so the route validator failed at the transport check.
- **Fix:** Extended the ignored rebinding helper to rewrite only the retained output path
  prefix inside copied process logs and override configs and to refresh the derived
  `audio_savestate_override.config_sha256`. Media, core, frontend, configuration, route,
  status and outcome identities were not altered. The route receipt itself was left
  unchanged, as planned.
- **Files modified:** `local/qualification/phase10/rebind_phase09_copies.py` (ignored)
- **Verification:** All five strict validators exit 0 on the rebound fresh copies.
- **Committed in:** no tracked change (ignored helper).

**2. [Rule 3 - Blocking] Task 1 has no tracked commit**
- **Found during:** Task 1 completion
- **Issue:** Every Task 1 output is ignored private evidence; the plan forbids committing
  the copies and keeps the binding manifest ignored.
- **Fix:** Recorded the ignored evidence disposition instead of creating an empty commit.
  The tracked outcomes are committed in Task 3.
- **Verification:** `git status` shows no uncommitted tracked Task 1 changes.
- **Committed in:** not applicable.

## Issues Encountered

- The first rebind run failed because the copied process logs still named the retained
  absolute savestate path; the failure is preserved in the ignored workspace and the
  fresh copy was discarded and recreated cleanly before the final passing validators.
- `build/phase10/delivered-linux` download/extract scratch was removed after the receipt
  was written; the ignored receipt is the retained evidence.

## User Setup Required

None — the Linux identity check is autonomous and the publication authorization was
recorded in Plan 10-01 under CONTEXT D-01.

## Next Phase Readiness

- Plan 10-03 can add `docs/libfuturo-handoff.md`; the prerelease source archive
  intentionally does not contain it.
- The tracked report and its privacy regression are in place for the phase gate.
- No frontend or core was launched by this plan; all owned processes are closed.

---

*Phase: 10-downloaded-player-proof-and-libfuturo-handoff*
*Completed: 2026-12-12*

## Self-Check: PASSED

- All created tracked files exist on disk.
- All four task commits are ancestors of HEAD.
- The ignored binding manifest, Linux receipt and fresh copy root exist.
