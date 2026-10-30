---
phase: "05"
slug: durable-mvs-backup-ram
status: verified
threats_open: 0
asvs_level: 1
created: "2026-10-27"
register_authored_at_plan_time: true
---

# Phase 05 — Security

ASVS L1 review of the four plan-authored threat registers at source
`56c639f2e2fa4165809f8844df72f6fa68fe3a7f`. There are 17 distinct threats;
the common T-05-SC entry is consolidated across the four plans. No new threat
acceptance or dependency installation is required. This is mitigation-presence
verification, supported by the fresh automated save/provenance checks, rather
than an original-hardware or physical-loss qualification.

## Trust Boundaries

| Boundary | Description | Data crossing |
|---|---|---|
| Caller → opaque core | Sized, aligned, nonaliasing buffers and instance ownership | Untrusted envelopes, scopes and receipts |
| Guest rollback → host ownership | Guest SRAM rewinds; host lineage stays outside snapshots | Historical guest state and current pending work |
| Candidate → live machine | Fallible construction precedes commit | Media, allocations and retained SRAM |
| Host → filesystem | Trusted directory, one synchronous authoritative writer | Immutable exported envelope |
| Dead writer → fresh reader | Only the exact authoritative target is imported | Validated durable-save bytes |
| Tests → public claims | Exact cases, positive assertions and source/rights identity | Original public fixture and sanitized results |

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation / evidence | Status |
|---|---|---|---|---|---|---|
| T-05-01 | Tampering | Save codec/import | high | mitigate | `gn_mvs_save_check_envelope` checks exact lengths, IDs, reserved bytes, media identity and digest before copy; `sdk_save_api` | closed |
| T-05-02 | Spoofing | ACK provenance | high | mitigate | Instance-owned scope/load/branch/mutation/export tuple and latest unconsumed receipt in `gn_mvs_save_ack_v1`; `sdk_save_receipts` | closed |
| T-05-03 | Repudiation | Host completion | high | mitigate | `save_host_publish` ACKs after checked file sync/close, rename and directory sync/close; uncertain publication blocks transitions | closed |
| T-05-04 | Denial of service | Process/file surface | medium | mitigate | Exact 65,632-byte envelope, bounded transaction, child time/output ceilings and reaping in `test_save_process.py` | closed |
| T-05-05 | Tampering | Receipt replay/exhaustion | high | mitigate | Exact receipt checks, consumed flag, nonwrapping counters and renewal; A-B-A/recreated-address/exhaustion cases in `test_save.c` | closed |
| T-05-06 | Tampering | Import/lifecycle commit | high | mitigate | `gn_build_mvs_candidate` completes before `gn_mvs_candidate_commit`; checked transitions and restore preserve rejection witnesses; `sdk_save_lifecycle` | closed |
| T-05-07 | Elevation of privilege | Test hooks | high | mitigate | Private `GLUEYNEO_SDK_TEST_HOOKS` guards, per-instance one-shot stale-clean hook consumed at ACK entry; public export allowlist tests | closed |
| T-05-08 | Denial of service | Envelope/candidate input | medium | mitigate | Fixed envelope, checked pointer ranges/aliasing and bounded candidate/restore OOM sweeps; API/lifecycle tests | closed |
| T-05-09 | Tampering | Obsolete disk publication | high | mitigate | `save_host_before_transition` and six transition wrappers, retained immutable bytes; obsolete-publication control requires `save.disk-latest-branch` | closed |
| T-05-10 | Repudiation | Uncertain commit/ACK | high | mitigate | Explicit outcome/stage vocabulary, failed/unresolved barriers and full-protocol `save_host_reconcile`; false-ACK control | closed |
| T-05-11 | Tampering | Authoritative startup | high | mitigate | Exact target-only read, missing/error distinction, validation before guest execution and no orphan promotion; invalid-target/recovery tests | closed |
| T-05-12 | Denial of service | Host faults/stage children | medium | mitigate | Bounded exclusive-create attempts, process deadlines/output limits, deterministic stage handshakes, terminated children reaped | closed |
| T-05-13 | Information disclosure | Host evidence | medium | mitigate | First-party public guest, build-local generated fixture/temp saves and bounded sanitized failure output; provenance rights checks | closed |
| T-05-14 | Repudiation | Verification route | high | mitigate | `suite_save` exact seven-case inventory, positive per-case assertions, controls and before/after source/rights checks; registration mutation tests | closed |
| T-05-15 | Information disclosure | Fixture/evidence/docs | medium | mitigate | Exact current/immutable 20-source rights closure; no private game or user-save inputs in acceptance | closed |
| T-05-16 | Tampering | Qualification claims | high | mitigate | Shared exact four-document validator, 52 table mutations, additive measured Darwin evidence, unsupported-host/loss limits and clean independent review | closed |
| T-05-SC | Tampering | Package installs | high | mitigate | No dependency or package installation added by this phase; existing pinned Unity and owned C/Python tooling | closed |

## Accepted Risks Log

No accepted risks. Trusted single-writer directories, caller-provided fresh
nonzero scopes and the measured Darwin/APFS process protocol are explicit
contract assumptions, not security waivers. Physical power-loss survival,
adversarial concurrent directory mutation and untested host protocols remain
outside acceptance.

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|---|---|---|---|---|
| 2026-10-27 | 17 | 17 | 0 | Verification orchestrator, plan-authored ASVS L1 mitigation review |

Fresh `python3 tools/verify_sdk.py --suite save` passed 7/7 named CTests /
2,182 assertions, 881 direct documentation assertions and 19 replay tests /
1,308 assertions. `--suite provenance` passed 4/4 / 143 assertions. Source
inspection covered the parser, ACK checks, checked lifecycle, host commit and
reconciliation paths, process supervisor, guards and recurring verifier.
The final independent 31-file review in `05-04-REVIEW.md` has zero findings;
`git diff` confirms those files match its reviewed source at current HEAD.
Under the installed secure-phase workflow, a complete plan-authored register
with no open threats at ASVS L1 requires no deeper auditor dispatch.

## Sign-Off

- [x] All 17 distinct threats have implemented mitigation evidence.
- [x] No risk acceptance required.
- [x] `threats_open: 0` confirmed, including below-threshold threats.
- [x] `status: verified` set.

**Approval:** verified 2026-10-27 for the bounded Phase 05 contract.

## Current mitigation reconciliation — 2026-10-30

Rechecked the 17 distinct plan-authored threats at `a5df3c039033dd71a6814a0571941a87c8c17433`.
The bounded envelope parser validates before import; the exact current/latest
receipt tuple and consumed flag guard ACK; candidate staging precedes commit;
private hooks remain guarded. The host retains immutable bytes through
uncertainty, blocks all six transitions, retries the whole sync/close/rename
protocol and ACKs last. Startup accepts only the exact authoritative regular
file; child supervision bounds time/output and reaps processes. The recurring
route checks exact cases, positive assertions, source stability and rights.
Current save/provenance checks pass 7/7 / 2,184 assertions and 4/4 / 124
assertions, including 18 host faults, 20 interruptions and the direct docs
controls. No new dependency/install or accepted risk is introduced.
All 17 mitigations remain present, zero threats open. Under the installed
ASVS L1 short-circuit, no deeper security agent is required. This is
mitigation-presence evidence within the existing trusted single-writer
contract, not physical power-loss qualification.

## Security Audit 2026-10-30

| Metric | Count |
|---|---|
| Threats found | 17 |
| Closed | 17 |
| Open | 0 |

## Post-repair mitigation evidence — 2026-10-30

The independent repair review is clean at `416cf860`. Explicit discard is
permitted only outside in-flight publication and unresolved outcomes;
successful checked teardown clears retained bytes and receipt. Exact per-mode
method inventories strengthen T-05-14 without reducing the seven-CTest route.
The sample-origin correction preserves immutable derivation records and all
strict current-source checks; forged origin/strict-current controls pass.
Fresh save checks pass 7/7 / 2,265 assertions with 18 syscall faults and
20 writer interruptions; provenance passes 4/4 / 124 assertions. All 17 planned
mitigations remain present, no accepted risk or new dependency, zero open
threats. Tested host scope remains the same local Darwin/APFS process protocol.
