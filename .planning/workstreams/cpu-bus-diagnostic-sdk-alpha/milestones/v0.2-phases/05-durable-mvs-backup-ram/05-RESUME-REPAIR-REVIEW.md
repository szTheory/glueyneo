---
phase: 05-durable-mvs-backup-ram
reviewed: 2026-10-30T12:46:51Z
reviewed_head: 416cf8603f4ff8675e5c3cf787510b6df78b171d
diff_base: e5ca49f9b573291eafb8bd69e38af9a3101d9c66
depth: standard
files_reviewed: 14
files_reviewed_list:
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-PROVENANCE-REPAIR.md
  - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-RESUME-REVIEW-FIX.md
  - docs/native-save.md
  - docs/rights-inventory.md
  - docs/testing.md
  - tests/fixture/rights-manifest.json
  - tests/sdk/save_host.c
  - tests/sdk/save_process.c
  - tests/sdk/test_save_process.py
  - tests/sdk/test_save_registration.py
  - tests/tools/test_verify_playable.py
  - tests/workflow/test_public_content.py
  - tools/verify_playable.py
  - tools/verify_sdk.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 05: Focused Repair Review

**Reviewed:** 2026-10-30T12:46:51Z
**Reviewed HEAD:** `416cf8603f4ff8675e5c3cf787510b6df78b171d`
**Repair diff base:** `e5ca49f9b573291eafb8bd69e38af9a3101d9c66`
**Depth:** standard, repair diff only
**Files Reviewed:** 14
**Status:** clean for the repair scope

## Summary

Reviewed each file changed by the repair and integration commits, the preserved original review, both repair notes, and the stated commits. The two original findings are fixed in this diff, with regressions that exercise the reported states. The sample-helper history exception is limited to the intended origin record pointers and helper paths; it checks available historical blobs and reports unavailable origin bytes as unverified under the exact outer manifest pin. Other current source rows remain checked against current bytes. The original `05-REVIEW.md` was not changed.

The supplied focused evidence reports passing process, barriers, and host-fault CTests; portable docs 3/3; inventory controls 3/3; and 49 `SquashMergeHistoryTest` methods passing. The earlier 14/15 registration run retained its stale-rights-identity failure; the subsequent manifest and rights-inventory commits update the affected identities. This review did not rerun campaigns. A read-only hash comparison confirmed the current MVS assertion-source and sample-source rows match their current files, and the `origin_sources` rows are unchanged from the repair base.

## Repair Verdicts

| Original finding | Verdict | Review evidence |
|---|---|---|
| WR-01 — explicit discard blocked before first publication | **FIXED** | `save_host_explicit_discard_allowed` requires explicit `ALLOW_DISCARD` and refuses both an in-flight publication and an unresolved outcome. Successful unload/destroy clears retained pending bytes and receipt. The new regression covers both lifecycle operations at zero publication attempts, checks the pending-data loss report and absent file, and verifies the cleared transaction cannot publish later. Supplied host-fault and barrier checks remain passing. |
| WR-02 — Python evidence accepted a reduced method inventory | **FIXED** | The verifier pins method IDs for each save mode and the complete docs replay, checks emitted IDs against the exact expected set, and rejects missing, extra, duplicate, or unparsed IDs. Registration controls exercise these mutations with positive denominators. The docs replay inventory includes the barrier methods. |

## Historical Sample Helper Provenance Verdict

**Verdict:** No repair regression found.

The exception is activated only for `/sample_owned_helper/origin_sources/N` pointers and only for `tests/sdk/save_host.c` or `tests/sdk/save_host.h`. A resolving cited commit must contain the regular-file blob with the recorded byte count and SHA-256; an available but unordered commit also requires the exact outer rights-manifest pin. An unavailable commit is accepted only under that pin and emits an explicit note that the historical helper bytes are not verified. The other fixture identity rows still undergo checked-head byte validation. The manifest's two origin rows at `a73a9f543d8743896a5e4b7d2b28d0189f3e94c8` are unchanged, and the integration regression covers altered digest, size, path, revision, and a historical row incorrectly placed in `sample_sources`.

## Narrative Findings (AI reviewer)

No repair regressions or evidence, security, or release gate weakenings found in the reviewed diff.

---

_Reviewed: 2026-10-30T12:46:51Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
