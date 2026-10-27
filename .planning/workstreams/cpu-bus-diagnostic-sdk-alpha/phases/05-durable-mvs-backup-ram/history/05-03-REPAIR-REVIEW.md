---
phase: 05-durable-mvs-backup-ram
plan: "03"
reviewed: 2026-10-27T01:29:13Z
review_base: 4b90efb0cde20e84f09457444913699ea6c49797
review_head: 2680a5b4f72ed5c11657c15595be3637852703f6
status: repaired_with_nonblocking_warning
prior_findings_closed: [CR-01, WR-01, WR-02, WR-03]
new_findings:
  blocker: 0
  warning: 1
---

# Plan 05-03 Repair Re-review

## Scope

Reviewed repair diff `4b90efb0cde20e84f09457444913699ea6c49797..2680a5b4f72ed5c11657c15595be3637852703f6` at current HEAD `2680a5b4f72ed5c11657c15595be3637852703f6`. Focused on the four findings in `05-03-REVIEW.md`, their regressions and gates, CTest partitioning, and repair-introduced defects. This was a source review; I did not rerun suites because the parent is running affected checks.

## Prior finding dispositions

- **CR-01 — CLOSED.** The updated `05-03-SUMMARY.md` retains platform/filesystem and `F_FULLFSYNC` evidence without the previous device or mount identifiers. A scan of the updated summary found no personal absolute paths or device paths.
- **WR-01 — CLOSED.** After an uncertain post-rename result, `save_host_commit` clears `active` and `publication_in_flight` while retaining `unresolved` (`tests/sdk/save_host.c:330-342`). The new gate runs after that transition (`tests/sdk/save_process.c:817-820`); the test asserts this state, all six barrier bits, and owner preservation after destroy (`tests/sdk/test_save_process.py:814-843`).
- **WR-02 — CLOSED.** The retry test captures the pre-failure export and compares all bytes and SHA-256 with the final target, checks the embedded envelope digest, and imports via a distinct reader process (`tests/sdk/test_save_process.py:536-589`). The added stdout dump is bounded: the 65,632-byte envelope is hex-encoded to about 128 KiB, below the existing 1 MiB per-stream cap.
- **WR-03 — CLOSED.** Fresh-reader cases cover truncated, trailing-byte, bad-digest, and media-incompatible targets. They assert explicit invalid diagnostics, no missing classification, no guest output, and no save observation (`tests/sdk/test_save_process.py:489-534`). Exact-size corrupt envelopes are separately reported as host-readable and rejected by core import.

## Gate and partition audit

No repair weakened a tested gate. The new cases are partitioned as follows: malformed-target and exact-retry checks remain in `process`; the interrupted-writer matrix is in `recovery`; unresolved and in-flight barriers plus the obsolete-publication control are in `barriers`; syscall-fault cases remain in `host-faults`. The relevant methods are included in those explicit suites or remain in the process-mode discovery set (`tests/sdk/test_save_process.py:1911-1944`). All four CTest targets retain `TIMEOUT 60`, `PROCESSORS 1`, and the shared resource lock (`CMakeLists.txt:1207-1259`). The repair also isolates the barrier methods from the 20-case recovery matrix.

## New finding

### RR-01: Startup outcome table overlaps host-read and core-validation outcomes (WARNING)

**File:** `docs/native-save.md:163-168,263-268`  
**Issue:** In the startup outcomes table, bad-digest and media-incompatible files appear under both `readable` and `invalid`. The new malformed-target table resolves the actual behavior as host read `Readable exact-size file` followed by core import rejection. The first table's `Outcome` and `File condition` labels leave unclear whether `invalid` means a host-reader result or the overall validated startup result, despite the two being distinct in the tested path.
**Fix:** State the two-stage distinction in the first table: host read is `readable` for exact-size regular files, then core validation may reject the envelope; reserve `invalid` for host-level read failures, or rename the column to make overall startup outcome explicit and keep the rows mutually exclusive.

This is a documentation clarity warning, not a code-gate regression. No new blocker was found. The parent-owned build, source-manifest refresh, and affected test reruns remain outside this review.
