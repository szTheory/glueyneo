---
phase: 10-downloaded-player-proof-and-libfuturo-handoff
fixed_at: 2026-12-12T20:29:52Z
review_path: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-REVIEW.md
iteration: 2
findings_in_scope: 3
fixed: 3
skipped: 0
status: all_fixed
---

# Phase 10: Code Review Fix Report

**Fixed at:** 2026-12-12T20:29:52Z
**Source review:** `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-REVIEW.md`
**Iteration:** 2

**Summary:**
- Findings in scope: 3 (all Warning findings; `fix_scope: critical_warning`)
- Fixed: 3
- Skipped: 0

## Fixed Issues

### WR-01: `lf_copy_media` row attributes `load_generation` to the wrong struct

**Files modified:** `docs/libfuturo-handoff.md`
**Commit:** `be9beec0`
**Applied fix:** the mapping row now derives a profile-defined `guest_generation` from
`gn_mvs_save_query_v1`'s `save_id` plus the `load_generation` returned in
`gn_mvs_save_receipt_v1` by `gn_mvs_save_export_v1`. It no longer claims
`gn_mvs_save_info_v1` exposes `load_generation`, and it labels `glueyneo-mvs-sram-v1`
as a provider-defined span identity because the native query exposes only the 32-byte
`media_identity_sha256`.

### WR-02: Docs-gate step still cannot check the release-tree bytes as written

**Files modified:** `docs/releasing.md`
**Commit:** `c1e545ca`
**Applied fix:** step 6 now documents an executable overlay procedure. It creates a
detached worktree at the main commit the release tree was built from, copies the
release-tree `docs/`, `README.md` and `tests/fixture/rights-manifest.json` bytes over
it, runs `python3 tools/verify_playable.py --check-docs` from that worktree, then
restores and removes the worktree. The impossible "copy both tools into the release
tree" option is removed.

### WR-03: Download hardening has no automated regression

**Files modified:** `tests/consumers/test_verify_delivered_player.py`
**Commit:** `52f3b272`
**Applied fix:** added `DownloadSafetyTests`, which mocks `subprocess.run` and
`os.open` and asserts the curl argument list carries `--max-filesize 1024`,
`--proto =https` and `--proto-redir =https`; that the `.part` file is opened with
`O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW` at mode `0o600`; that a pre-existing `.part`
file raises `FileExistsError` before any transfer; and that a group/world-writable or
symlinked download directory is rejected before any transfer.

## Rights rebind ordering

The WR-02 fix changed `docs/releasing.md`, a tracked frontend-phase source row. The
rebind followed the documented order:

1. `c1e545ca` committed the runbook change.
2. `f8a39540` refreshed the `docs/releasing.md` row (bytes 27754, SHA-256) and cited
   `c1e545ca` as its `source_revision`.
3. `923c5b0a` pinned the refreshed manifest digest and commit in the rights-inventory
   outer row.

`docs/libfuturo-handoff.md` is not a rights-manifest source row, so the WR-01 edit
needed no rebind. The retained private evidence was not modified.

## Verification

- Ran in the main checkout: `workflow.use_worktrees` is `false` for this project, so no
  isolated worktree was created (the verification is reproducible from the checked-out
  tree).
- Tier 1: re-read every modified section.
- Tier 2: `python3 -m unittest tests.consumers.test_verify_delivered_player` reports
  `OK` (13 tests); the rights manifest round-trips through `json.load`.
- `python3 tools/verify_playable.py --check-docs` prints `Phase 04 documentation gate passed.`
- `python3 -m unittest tests.consumers.test_libfuturo_handoff tests.consumers.test_phase10_report tests.workflow.test_public_content` reports `OK (46 tests, 1 optional skip)`.

---

_Fixed: 2026-12-12T20:29:52Z_
_Fixer: Claude (gsd-code-fixer)_
_Iteration: 2_
