---
phase: 14-cpu-and-board-coverage-for-the-new-titles
reviewed: 2026-12-15T20:50:00Z
depth: standard
files_reviewed: 14
files_reviewed_list:
  - tools/mvs/qualify_local_lastblad.py
  - tests/mvs/test_qualify_local_lastblad.py
  - experiments/owned_cpu/cpu.c
  - experiments/owned_cpu/cpu.h
  - tests/owned_cpu/test_semantics.c
  - experiments/owned_cpu/CMakeLists.txt
  - experiments/owned_cpu/SUBSET.md
  - tests/owned_cpu/ORACLE.md
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - CMakeLists.txt
  - tests/owned_cpu/test_timing.c
  - tests/fixture/rights-manifest.json
  - docs/rights-inventory.md
findings:
  critical: 0
  warning: 0
  info: 10
  total: 10
  necessity: 0
status: clean
---

# Phase 14: Code Review Report (post-fix re-review)

**Reviewed:** 2026-12-15T20:50:00Z
**Depth:** standard
**Files Reviewed:** 14
**Status:** clean (info-only)

## Summary

This is the convergence re-review after the review-fix run and the follow-up replay-site fix. All four previously raised warnings are resolved; only ten Info-level items remain, so the status is `clean` for convergence purposes.

- **WR-01 (path-free `decoded_form`) — resolved.** `_validate_form` gates `decoded_form` in both `record_native_fault` (`tools/mvs/qualify_local_lastblad.py:140`) and `set_disposition` (`:238`), rejecting non-strings, empty strings, and absolute paths before any ledger write.
- **WR-02 (duplicate receipt recording) — resolved for the stated retry case.** Exact-byte re-records return `{"recorded": False, "duplicate": True}` before append (`:204-211`). The residual selector-level risk is IN-10.
- **WR-03 (disposition inversion) — resolved.** `set_disposition` refuses an explicitly closed site (`:271`).
- **New WR-01 from the prior pass (replay sites uncloseable) — resolved by `a670258e`.** The guard is now `site.get("disposition", "open") == "open"` (`:268-272`). I probed every disposition shape: a missing key and an explicit `"open"` are allowed; explicit `"fixed"`, `"deferred"`, `None`, `"bogus"`, and `True` are all refused with `"ledger site is already closed"`. A missing key is therefore treated only as open, not as an arbitrary bypass. The new `test_closes_replay_sourced_site_without_disposition` closes a replay-shaped site (no `disposition`/`fixed_here`), asserts `fixed`/`fixed_here`, and confirms a second close raises.

The CPU work and its documentation were not changed by the fix pass. I re-confirmed the new form masks (`0x33FB` exact; `0xFFF8 == 0x0A80`; `0xF1FF == 0xB03B`), the flag helpers (`SR_MOVE_FLAGS` clears N/Z/V/C and preserves X; `set_compare_flags` computes destination-minus-source and preserves X), the EORI.L/CMP.B extension-before-preflight ordering (covered by their atomicity tests), and the dead base-update branches (IN-05).

The refreshed identities are consistent: `tests/fixture/rights-manifest.json` hashes to `f5749ebb…` with `source_revision a521d4e7`; the `tests/mvs/test_qualify_local_lastblad.py` row hashes to `879913c9…` with `source_revision a670258e` (matches current bytes after `97be7185`); `docs/native-save.md` hashes to `773c8336…` with `source_revision 883d0154`; all 39 `experiments/owned_cpu/source-manifest.json` digests match disk. The driver suite passes 29 tests (`python3 -I tests/mvs/test_qualify_local_lastblad.py`).

No necessity findings: the dead base-update branches are unreachable code (category 3), not reachable code defending an impossible state, so `necessity: 0`.

## Narrative Findings (AI reviewer)

### Info

#### IN-01: `record-replay-fault` loses the bounded failure token

**File:** `tools/mvs/qualify_local_lastblad.py:344-356`, `tools/mvs/qualify_local_lastblad.py:410-414`
**Issue:** `record_replay_fault` raises `NeoBombermanError(ValueError)`. The driver's `except (OSError, ValueError)` handler prints only `type(error).__name__`, so a rejected replay receipt reports `{"error":"NeoBombermanError"}` instead of the specific finite token (confirmed via the CLI with a non-fault receipt). The path-free intent is preserved but the diagnostic is lost.
**Fix:** Import `NeoBombermanError` and catch it before the generic handler, printing its bounded message, or translate it to `LastBladeError`.

#### IN-02: TOCTOU between `lstat` and `read_bytes`

**File:** `tools/mvs/qualify_local_lastblad.py:116-126`, `tools/mvs/qualify_local_lastblad.py:144-150`
**Issue:** Both the bounded-JSON reader and the receipt reader call `lstat` to require a regular file, then reopen by path with `read_bytes`. A local actor could replace the path with a symlink between the two calls. Low risk for private, ignored tooling, but the check does not bind the bytes read to the inode inspected.
**Fix:** Open once with `os.open(..., os.O_RDONLY | os.O_NOFOLLOW)`, `os.fstat` the descriptor, then `os.read` from it.

#### IN-03: Ledger writes are non-atomic

**File:** `tools/mvs/qualify_local_lastblad.py:214`, `tools/mvs/qualify_local_lastblad.py:285`
**Issue:** `write_text` truncates the ledger before writing. An interruption leaves a partial file, and every subsequent bounded read then fails `"first-fault ledger is not a bounded regular file"`, blocking all further ledger commands.
**Fix:** Write to a sibling temp file and `os.replace` it into place.

#### IN-04: `note`/`decoded_form` length is unbounded relative to the ledger cap

**File:** `tools/mvs/qualify_local_lastblad.py:140-142`, `tools/mvs/qualify_local_lastblad.py:235-238`
**Issue:** `note` and `decoded_form` are written without a length bound. A note large enough to push the ledger past `MAX_LEDGER_BYTES` (4 MiB) is written successfully, after which every read rejects the ledger as oversized. The `str(error)[:256]` truncation in `main` only affects error output, not stored values. `_validate_form` checks content, not size.
**Fix:** Bound both strings (e.g., a few hundred bytes) before writing, with a finite failure token.

#### IN-05: Dead base-update branches in the new MOVE.W executor

**File:** `experiments/owned_cpu/cpu.c:1829-1830`, `1838-1839`, `1867-1870`, `1877-1880`
**Issue:** `execute_move_word_pc_indexed_source_to_absolute_long` copies the `source.has_base_update` / `destination.has_base_update` commit blocks from the shared memory-to-memory executor. For this exact form they never run: the PC-indexed source resolver (`cpu.c:917-950`) and the absolute-long destination resolver (`cpu.c:836-910`, mode 7/reg 1) both `memset` the EA and never set `has_base_update`. Harmless symmetry but unreachable code in a new function.
**Fix:** Drop the four branches, or add a one-line comment stating they are retained for parity with the shared executor.

#### IN-06: The path-free regex misses embedded absolute paths under unlisted roots

**File:** `tools/mvs/qualify_local_lastblad.py:48-49`, `tools/mvs/qualify_local_lastblad.py:61-62`
**Issue:** `_ABSOLUTE_PATH` rejects a leading `/`, a drive prefix, a UNC prefix, or an embedded path only when the root is one of `Users|home|private|tmp|var|etc|opt|Volumes`. `"copied from /srv/data/rom.zip"`, `"see /mnt/games/x"` and `"from /root/x"` all pass (confirmed). Note the earlier example `"/srv/private/rom.zip"` is actually caught because it contains `/private/`; use an unlisted-root example instead. This weakens the WR-01 guarantee.
**Fix:** Reject any token that begins with `/` or matches `(?<!\w)/[A-Za-z0-9_.-]+/`, rather than enumerating roots.

#### IN-07: Duplicate no-op and clean no-op are indistinguishable on the CLI

**File:** `tools/mvs/qualify_local_lastblad.py:159-161`, `tools/mvs/qualify_local_lastblad.py:204-211`, `tools/mvs/qualify_local_lastblad.py:304-305`
**Issue:** `record_native_fault` returns `{"recorded": False}` for a clean `active_frames_completed` receipt and `{"recorded": False, "duplicate": True}` for an already-recorded receipt, but `_record_native_command` collapses both to `{"status": "no-op", "recorded": false}`. An operator cannot tell whether the bounded run completed or the receipt was already recorded.
**Fix:** Include `"duplicate": True` in the printed result when `result.get("duplicate")` is set.

#### IN-08: `record_native_fault` docstring no longer matches its behavior

**File:** `tools/mvs/qualify_local_lastblad.py:131-138`
**Issue:** The docstring says every non-clean receipt "is mapped into the shared ledger site schema and appended to `sites`", but the WR-02 fix now returns before appending when the receipt is a duplicate.
**Fix:** Document the idempotent duplicate no-op in the docstring.

#### IN-09: `PHASE14_ROOT` is unused

**File:** `tools/mvs/qualify_local_lastblad.py:39`
**Issue:** No code or test references `PHASE14_ROOT`; `prepare` uses the caller's `output` path. It is a dead module-level constant (not in `__all__`).
**Fix:** Remove it or use it as the default output root.

#### IN-10: WR-02's dedupe key includes the receipt digest, so a same-selector re-observation with different bytes still creates an ambiguous duplicate

**File:** `tools/mvs/qualify_local_lastblad.py:204-211`
**Issue:** The exact-byte retry case is fixed, but the dedupe requires `receipt_sha256` equality. If a discovery rerun reaches the same `pc`/`opcode` and any receipt field changes (for example `active_frames_completed`, `emulated_cycle`, `completed_main_instructions`, or the MAME watchdog counters), the digest differs, a second site is appended, and `set_disposition(pc, opcode)` again fails `"ledger site is ambiguous"` (confirmed by recording two receipts with the same pc/opcode but different `active_frames_completed`). The same applies to a deferred site re-observed in a later round. The exact-byte scenario named in WR-02 is resolved; this is the residual selector-level risk.
**Fix:** Dedupe or fail closed on the selector (`pc`/`opcode`/`source`) and update the existing site's evidence, or raise a distinct token when a selector already exists instead of appending a second site.

---

_Reviewed: 2026-12-15T20:50:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
