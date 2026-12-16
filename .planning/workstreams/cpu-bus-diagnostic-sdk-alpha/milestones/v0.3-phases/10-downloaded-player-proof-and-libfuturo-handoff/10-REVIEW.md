---
phase: 10-downloaded-player-proof-and-libfuturo-handoff
reviewed: 2026-12-12T20:37:37Z
depth: standard
files_reviewed: 14
files_reviewed_list:
  - docs/install-macos.md
  - tools/verify_delivered_player.py
  - tests/consumers/test_verify_delivered_player.py
  - README.md
  - docs/first-play.md
  - docs/releasing.md
  - tools/public_content.py
  - docs/rights-inventory.md
  - tests/fixture/rights-manifest.json
  - docs/libfuturo-handoff.md
  - tests/consumers/test_libfuturo_handoff.py
  - tests/consumers/test_phase10_report.py
  - docs/testing.md
  - docs/sdk-examples.md
findings:
  critical: 0
  warning: 0
  info: 5
  total: 5
  necessity: 0
status: clean
---

# Phase 10: Code Review Report

**Reviewed:** 2026-12-12T20:37:37Z
**Depth:** standard
**Files Reviewed:** 14
**Status:** clean

## Summary

Final `--auto` re-review (iteration 3) after the second fix pass. All three prior
Warning findings are genuinely resolved and no Critical or Warning regression was
introduced.

- **WR-01 resolved** (`docs/libfuturo-handoff.md:189`). The `lf_copy_media` row now
  derives `guest_generation` from `gn_mvs_save_query_v1`'s `save_id` and the
  `load_generation` returned in `gn_mvs_save_receipt_v1` by
  `gn_mvs_save_export_v1`, and it labels `glueyneo-mvs-sram-v1` as a
  provider-defined span identity. The cited fields exist:
  `gn_mvs_save_info_v1.save_id` (`include/glueyneo/glueyneo.h:193`),
  `gn_mvs_save_receipt_v1.load_generation` (`:184`),
  `media_identity_sha256` (`:195`), and `gn_mvs_save_export_v1` populates the
  receipt (`src/instance.c:4902-4906`). The earlier false attribution of
  `load_generation` to `gn_mvs_save_info_v1` is gone.
- **WR-02 resolved** (`docs/releasing.md:190-218`). Step 6 now documents an
  executable overlay-into-main-worktree procedure and removes the impossible
  copy-tools-into-the-release-tree option. I ran the exact command sequence in a
  detached worktree at `HEAD` (`git worktree add --detach`, `cp -R docs/.`,
  `cp README.md`, `cp tests/fixture/rights-manifest.json`,
  `python3 tools/verify_playable.py --check-docs`, `git restore .`,
  `git worktree remove --force`). The gate printed
  `Phase 04 documentation gate passed.` and the worktree was removed cleanly.
- **WR-03 resolved** (`tests/consumers/test_verify_delivered_player.py:92-155`).
  `DownloadSafetyTests` now mocks `subprocess.run`/`os.open` and asserts the curl
  argument list (`--max-filesize 1024`, `--proto =https`,
  `--proto-redir =https`), `O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW` at mode `0o600`,
  the `.part` destination, a pre-existing `.part` raising `FileExistsError`
  before any transfer, and symlinked / group-or-other-permission download
  directories being rejected before any transfer.

No regression was found. The three touched rights records still bind:
`README.md` `198bc4c4…`, `docs/first-play.md` `15725706…`,
`docs/releasing.md` `08e30609…` and `docs/testing.md` `76df578a…` match their
`tests/fixture/rights-manifest.json` rows byte-for-byte (4471, 11406, 27754 and
79574 bytes); `docs/releasing.md` at `c1e545ca` and the manifest at `f8a39540`
hold the recorded blobs; and the manifest digest `f172c8ad…` matches its
`docs/rights-inventory.md` outer row.

Verification run on this tree: `tests/consumers/test_verify_delivered_player.py`
13 tests OK; `test_libfuturo_handoff.py` 9 tests OK (1 optional skip);
`test_phase10_report.py` 6 tests OK; `tests/workflow/test_public_content.py`
31 tests OK; `python3 tools/verify_playable.py --check-docs` passes in both the
main checkout and the overlaid detached worktree.

Status is `clean` under the re-review rule (no Critical or Warning remains). The
five Info observations below are non-blocking and were not part of the
`critical_warning` fix scope.

## Narrative Findings (AI reviewer)

### Info

#### IN-01: Rebind remediation conflicts with the gate's checked-head byte equality

**File:** `docs/releasing.md:218-219`
**Issue:** Step 6 says "Rebind only the rights rows that the gate reports to the
release commit." The overlay procedure copies the release tree's
`docs/rights-inventory.md` and `tests/fixture/rights-manifest.json` into the
worktree, but the gate requires both overlaid files to be byte-identical to the
worktree's checked head (`tools/verify_playable.py:2092-2098` and
`:2247-2268`). Any rebinding changes those bytes, so a rebound manifest or
inventory would be rejected as "differs from the checked head" if the gate were
re-run. The instruction also says "the release commit", although
`<release-commit>` does not exist until step 7 and the only revision the gate can
resolve is a main-history ancestor.
**Fix:** State that any rights rebinding must happen in the source/main tree
before the release tree is created (or cite `<release-source-commit>`
explicitly), and say that the gate must be re-run on the rebound bytes.

#### IN-02: Test name says "group-writable" but the fixture mode is `0o755`

**File:** `tests/consumers/test_verify_delivered_player.py:139-142`
**Issue:** The case is named `group-writable` and creates the directory with
`chmod(0o755)`, which is not group-writable. The production check rejects any
group or other permission bit (`info.st_mode & 0o077`), so the test is valid and
would still catch a narrowed check, but the name misdescribes the specific
condition exercised.
**Fix:** Rename the case to `non-owner-only` (or use `0o775` if the intent is
specifically group write).

#### IN-03: Unused imports remain in the delivered-player verifier

**File:** `tools/verify_delivered_player.py:22-27`
**Issue:** `shutil`, `signal` and `tempfile` are imported but never referenced
(carried from the prior review's IN-01; the test module's `os` import is now
used).
**Fix:** Remove the three dead imports.

#### IN-04: Missing space in the rights-inventory prose

**File:** `docs/rights-inventory.md:16`
**Issue:** "The generated67108976-byte GNMV sound artifact" is missing a space
(carried from the prior review's IN-10).
**Fix:** "The generated 67,108,976-byte GNMV sound artifact".

#### IN-05: `docs/testing.md` still understates the rights inventory

**File:** `docs/testing.md:965-969`
**Issue:** The paragraph says the inventory contains affirmative records for "the
shipped original diagnostic material and pinned Unity subset", while it also has
affirmative rows for zlib, ymfm, chips, libretro and the public fixture/test
sources (carried from the prior review's IN-11).
**Fix:** Say the inventory covers the original diagnostic material, the public
fixture/test sources, and the pinned third-party dependencies with their retained
notices.

---

_Reviewed: 2026-12-12T20:37:37Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
