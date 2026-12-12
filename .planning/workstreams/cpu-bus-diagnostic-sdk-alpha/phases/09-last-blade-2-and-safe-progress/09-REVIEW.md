---
phase: 09-last-blade-2-and-safe-progress
reviewed: 2026-12-12T03:18:39Z
depth: standard
files_reviewed: 4
files_reviewed_list:
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/sdk/state_process.c
  - tests/sdk/test_state_exchange.py
findings:
  critical: 0
  warning: 6
  info: 6
  total: 12
  necessity: 1
status: issues_found
---

# Phase 09: Code Review Report

**Reviewed:** 2026-12-12T03:18:39Z
**Depth:** standard
**Files Reviewed:** 4
**Status:** issues_found

## Summary

Reviewed the Phase 09 repair set at standard depth: the unrendered reset-prefix witness admission in the native local export/import path (`state_process.c`), the public-writer first-masked-frame readback and early exit, the observation-collector epoch rebase, the first-masked-frame selector, and the exporter/suffix exact-row deadlines (`retroarch_smoke.py`), plus their host supervisors and unit tests.

The core native admission logic is sound: `state_local_advance_common` keeps the advance/observation contract and only drops the rendered-output post-conditions under `--allow-unrendered`; the exporter and importer both use the same relaxation, so the byte-exact future-trace equality still binds them. The first-masked-frame selection and early exit are logically consistent with the continuing BSV replay. The strongest defects are (a) two deadline fixes that do not cover the waits they were meant to unblock, so the stated slow-host scenario still fails immediately after the loop, (b) an observation-collector rebase that is provably inert in its only call site, and (c) a test-oracle gap: the new `--allow-unrendered` branch is only exercised against a rendered boundary, so it would pass even if the flag were ignored.

No source was modified; this was a read-only review. No tests were run.

## Narrative Findings (AI reviewer)

### WR-01: Exporter prefix deadline leaves the save and neutral-row waits on the exhausted launch deadline

**File:** `tests/libretro/retroarch_smoke.py:12052` (and `12079`, `12091-12093`)
**Issue:** `f7f0e3d9` introduced `prefix_deadline = time.monotonic() + args.timeout` for the exact-row prefix loop, but the immediately following operations still use the original launch deadline (`deadline = export_owner.deadline`, line 12023):
- `save_private_process_local_state(...)` (line 12079) internally waits with `owner.deadline` (`_wait_continuation_event_count` and `_wait_for_private_rastate`, lines 3450/3456-3457).
- `wait_for_private_frontend_frame_rows(..., deadline, ...)` for `export_neutral_rows` (lines 12091-12093) uses `deadline`.

The commit's premise is "a loaded host can exhaust the frontend's original launch budget before the full fixed prefix is captured." In exactly that state, the prefix loop now succeeds past `deadline`, then the save fails immediately (`while time.monotonic() < deadline` is already false) and the neutral-row wait fails likewise. The fix therefore does not achieve its stated goal.
**Fix:** Give the post-prefix stage a fresh deadline and pass it through, e.g.:
```python
stage_deadline = time.monotonic() + args.timeout
saved_state = save_private_process_local_state(
    export_owner, export_log, export_state_path,
    state_started_ns, after_frame_advance=True, require_public_sram=False,
    deadline=stage_deadline)   # add a deadline parameter that overrides owner.deadline
...
export_neutral_rows = wait_for_private_frontend_frame_rows(
    export_log, export_process, capture_sequence + 1, stage_deadline,
    frame_reader=export_frame_reader)
```

### WR-02: Suffix deadline leaves the post-suffix save on the exhausted import deadline

**File:** `tests/libretro/retroarch_smoke.py:12286` (and `12273-12276`, `12310-12312`)
**Issue:** `bb4576c1` added `suffix_deadline = time.monotonic() + args.timeout` for the four `FRAMEADVANCE`/row waits, but the post-suffix save still calls `save_private_process_local_state(...)` (line 12310), which waits with `owner.deadline` (`import_deadline`, line 12227). The pre-suffix `effective_state` save (lines 12273-12276, when `sram_policy` is set) has the same problem. The commit's premise — "the restore can consume most of the importer's original deadline" — leaves `import_deadline` in the past, so the loop now succeeds and the save fails right after it.
**Fix:** Thread a fresh stage deadline into `save_private_process_local_state` (or refresh `import_owner.deadline`) for the `effective_state` and `post_suffix_state` saves, mirroring the prefix fix.

### WR-03: Impossible-state guard — `collector.rebase_epoch()` is inert in its only call site

**File:** `tests/libretro/retroarch_smoke.py:10691`
**Category:** necessity
**Issue:** `5b6fac9a` added `collector.rebase_epoch()` so "the new epoch parses without a duplicate begin." The guarded failure (a later `drain()` re-parsing the pre-reset protocol and raising `duplicate or reset observation begin`) cannot occur in this flow: after the rebase the local `collector` is never used again. The only references in `_run_sram_seed_frontend` are lines 10658 (construct), 10669 (`process =`), 10670 (`drain()`), 10672 (pause wait), and 10691 (rebase). The early-exit branch exits via `owner.quit` and the `else` branch uses `wait_for_mvs_completed_mask`/`wait_for_private_frontend_frame_rows`/`save_private_process_local_state`, none of which touch the collector. (Separately, if a later drain were ever added, `rebase_epoch` would drop a trailing partial line: it sets `self.pending = b""` and `self.offset = len(data)`, unlike `drain`, which preserves `self.pending`.)
**Fix:** Remove the rebase call (the collector has no remaining consumer), or — if a later drain is intended — add that drain plus a test that the new epoch parses, and preserve any partial trailing line.

### WR-04: `state_local_import` can memset/memcmp a zero save-RAM address

**File:** `tests/sdk/state_process.c:1527` (and `1554`, `1570`)
**Issue:** The export path explicitly treats a zero save-RAM address as a failure (`process_check("sdk.state.local.save-ram-owner-present", save_ram != 0)`, lines 1420-1422). The import path does not: it sets `save_ram = ok ? gn_test_mvs_save_ram_address(instance) : 0u` and then, while `ok` is still true, executes `memset((uint8_t *)save_ram, 0xa5, sram_size)` (64 KiB) at line 1554 and `memcmp((const uint8_t *)save_ram, saved_sram, sram_size)` at line 1570. If the address is ever zero (the exact condition the export path guards), this is a null-pointer write/crash rather than a clean assertion failure. The `gn_test_mvs_save_ram_address` contract currently returns zero only for an unloaded instance, so this is defense-in-depth rather than a proven live crash, but the asymmetry is real.
**Fix:** Mirror the export guard before line 1553:
```c
ok = process_check("sdk.state.local.save-ram-owner-present",
                   save_ram != (uintptr_t)0) && ok;
```

### WR-05: `main` dereferences `argv[1]` when no arguments are given

**File:** `tests/sdk/state_process.c:1664`
**Issue:** Every earlier dispatch is guarded by an `argc` test, but line 1664 is unconditional:
```c
const int exported = strcmp(argv[1], "local-export") == 0;
```
With `argc == 1`, `argv[1]` is `NULL` and `strcmp(NULL, ...)` is undefined behavior (segfault), so the binary crashes instead of reaching the usage message at lines 1708-1716.
**Fix:** Add a guard before line 1664:
```c
if (argc < 2) {
    (void)fprintf(stderr, "usage: sdk_state_process <mode> ...\n");
    return 2;
}
```

### WR-06: The `--allow-unrendered` admission is never exercised against a boundary that would fail strict checks

**File:** `tests/sdk/test_state_exchange.py:785-800` (and `1247`; `tests/libretro/retroarch_smoke.py:3580-3581`)
**Issue:** The new admission path's distinguishing behavior (skipping the rendered-output checks) is not proven. In `verify_seeded_native_history` the unrendered export uses the same rendered boundary as the strict export and only asserts byte-equality of state/SRAM/trace, which would still pass if `--allow-unrendered` were a no-op. `run_local_state` reports `"unrendered_boundary": allow_unrendered` unconditionally (line 1247), and `invoke_independent_reset_prefix_state` merely checks that echoed flag (lines 3580-3581). So a regression that ignored the flag, or that broke the pre-first-frame path, would not be caught by these tests.
**Fix:** Add a case whose capture boundary is genuinely pre-first-rendered-frame (or a native unit test that stubs `gn_mvs_advance_frame_v1` to report `video_pixels_produced == 0`) and assert the strict path rejects it while the unrendered path accepts it. Do not derive `unrendered_boundary` from the request flag alone.

### IN-01: First-masked-frame selector and epoch rebase have no unit coverage

**File:** `tests/libretro/retroarch_smoke.py:2715-2729`, `5363-5384`
**Issue:** `wait_for_mvs_completed_mask(..., first=True)` and `MVSObservationCollector.rebase_epoch` were added by `d18de18e`/`5b6fac9a`, but `test_retroarch_smoke.py` has no test that `first=True` returns `videos[0]` rather than `videos[-1]`, and no test for the rebase. The existing epoch tests only exercise `reset_guest_under_mask`, which uses the default (last) selection.
**Fix:** Add a unit test with two matching `V` records and assert `first=True` returns the earlier one; add a collector test that rebases across a second `B` record.

### IN-02: `state_frontend_read_inputs` accepts a narrower mask than the core supports

**File:** `tests/sdk/state_process.c:1259`
**Issue:** The frontend-import input validator rejects anything outside `0x3ff`, but `GN_MVS_INPUT_SUPPORTED_MASK` (`include/glueyneo/glueyneo.h:56-63`) includes P2 directions/buttons up to `0x00080000`. A continuation window containing P2 input would be rejected as invalid by `frontend-import` even though the core supports it. Current scenes use neutral/P1 masks, so this is latent.
**Fix:** Validate against `GN_MVS_INPUT_SUPPORTED_MASK`, or document the deliberate P1-only restriction.

### IN-03: `--allow-unrendered` is not gated to the reset-prefix schedule

**File:** `tests/sdk/state_process.c:1410` (and `1425-1429`)
**Issue:** The parser accepts `--allow-unrendered` for any admitted start mode, including `STATE_LOCAL_SCHEDULE_BOOT_TO_PLAYER_START` and `STATE_LOCAL_SCHEDULE_PUBLIC_FIXTURE` (`state_local_start_mode_admitted`, lines 860-865). A caller can therefore pair the relaxed boundary checks with a schedule that was meant to keep the strict rendered-output oracle.
**Fix:** Reject `--allow-unrendered` unless `schedule.flags == STATE_LOCAL_SCHEDULE_RESET_PREFIX`.

### IN-04: The unrendered relaxation applies to every suffix frame, not just the boundary

**File:** `tests/sdk/state_process.c:1215-1224`
**Issue:** `state_local_trace_future` forwards `allow_unrendered` to all future frames. For a startup history that ends before the first full raw frame this may be intended, but it also means the exported/importer witness no longer requires any rendered video or nonzero audio for the whole suffix, weakening the continuation oracle beyond the single boundary frame.
**Fix:** If only the boundary should be relaxed, keep `state_local_advance` (strict) for `capture_frame + 1 ..` and use `state_local_advance_unrendered` only for the capture boundary; otherwise document that the entire suffix may be unrendered.

### IN-05: Outer supervisor timeout equals the inner per-child timeout

**File:** `tests/sdk/test_state_exchange.py:883-888`, `895-901` (constant at `31`)
**Issue:** The supervisor is run via `run_child(..., timeout=MAX_LOCAL_CHILD_SECONDS)` (180 s), but it then runs two children each with their own `MAX_LOCAL_CHILD_SECONDS` budget. The outer bound can kill the supervisor before its children each get their full budget, producing a timeout diagnosis that does not reflect the child work.
**Fix:** Give the outer call a budget at least the sum of the inner waits, or reduce the inner per-child timeout.

### IN-06: Usage text omits the actual subcommands

**File:** `tests/sdk/state_process.c:1712-1716`
**Issue:** The usage message lists only `export|import <profile>`, but `main` also accepts `frontend-import`, `local-export`, `local-import`, `local-lb2-profile-admission`, and `local-seeded-history-fixture`. Misuse is harder to diagnose, and the message is what a no-argument invocation should print (see WR-05).
**Fix:** List the supported modes, including the local and frontend-import forms.

---

_Reviewed: 2026-12-12T03:18:39Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
