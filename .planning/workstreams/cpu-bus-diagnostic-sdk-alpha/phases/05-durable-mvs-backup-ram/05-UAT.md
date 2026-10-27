---
status: complete
phase: 05-durable-mvs-backup-ram
source: [05-01-SUMMARY.md, 05-02-SUMMARY.md, 05-03-SUMMARY.md, 05-04-SUMMARY.md]
started: 2026-10-27T11:48:14.134864Z
updated: 2026-10-27T11:53:34.681936Z
evidence_revision: 56c639f2e2fa4165809f8844df72f6fa68fe3a7f
required_human_checks: 0
---

## Current Test

[testing complete]

## Tests

### 1. 05-01 — MVS SRAM uses a caller-owned canonical GNSV transfer with instance-owned lineage and guarded import/ACK behavior.
expected: MVS SRAM uses a caller-owned canonical GNSV transfer with instance-owned lineage and guarded import/ACK behavior.
result: pass
source: automated
coverage_id: 05-01/D1
requirement: SAVE-02
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 2. 05-01 — One immutable guest writes asymmetric input-selected SRAM values that fresh processes read after writer exit; no-import and wrong-value controls fail at save.guest-output.
expected: One immutable guest writes asymmetric input-selected SRAM values that fresh processes read after writer exit; no-import and wrong-value controls fail at save.guest-output.
result: pass
source: automated
coverage_id: 05-01/D2
requirement: SAVE-01
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 3. 05-01 — The extracted first-party guest recipe preserves the pre-extraction media identity and has rights and oracle ancestry recorded.
expected: The extracted first-party guest recipe preserves the pre-extraction media identity and has rights and oracle ancestry recorded.
result: pass
source: automated
coverage_id: 05-01/D3
requirement: SAVE-03
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 4. 05-01 — Native save, state, ownership and error contracts are checked against API declarations, exported bytes, lifecycle observations and the successful host-stage order.
expected: Native save, state, ownership and error contracts are checked against API declarations, exported bytes, lifecycle observations and the successful host-stage order.
result: pass
source: automated
coverage_id: 05-01/D4
requirement: SAVE-04
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 5. 05-02 — Exact receipt ordering, rejection atomicity, and nonwrapping save lineage are exercised through the public save API.
expected: Exact receipt ordering, rejection atomicity, and nonwrapping save lineage are exercised through the public save API.
result: pass
source: automated
coverage_id: 05-02/D1
requirement: SAVE-02
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 6. 05-02 — Reset and restore ownership plus checked load, unload, and destroy preserve a usable machine on rejected transitions.
expected: Reset and restore ownership plus checked load, unload, and destroy preserve a usable machine on rejected transitions.
result: pass
source: automated
coverage_id: 05-02/D2
requirement: SAVE-03
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 7. 05-02 — Native save documentation and its contract checker agree on ownership, host ordering, measured blocks, and error behavior.
expected: Native save documentation and its contract checker agree on ownership, host ordering, measured blocks, and error behavior.
result: pass
source: automated
coverage_id: 05-02/D3
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 8. 05-03 — The private host adapter preserves an uncertain immutable transaction and ACKs only after a complete successful retry protocol.
expected: The private host adapter preserves an uncertain immutable transaction and ACKs only after a complete successful retry protocol.
result: pass
source: automated
coverage_id: 05-03/D1
requirement: SAVE-04
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 9. 05-03 — Eighteen pre/post-rename host fault cases preserve or report disk history and never falsely ACK.
expected: Eighteen pre/post-rename host fault cases preserve or report disk history and never falsely ACK.
result: pass
source: automated
coverage_id: 05-03/D2
requirement: SAVE-04
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 10. 05-03 — Ten writer stages across first-create and A-to-B replacement produce 20 fresh-reader recovery cases; a complete B orphan is never promoted.
expected: Ten writer stages across first-create and A-to-B replacement produce 20 fresh-reader recovery cases; a complete B orphan is never promoted.
result: pass
source: automated
coverage_id: 05-03/D3
requirement: SAVE-01
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 11. 05-03 — Six host barriers reject transitions during publication and post-rename uncertainty; the bypass control independently detects an obsolete A write after B.
expected: Six host barriers reject transitions during publication and post-rename uncertainty; the bypass control independently detects an obsolete A write after B.
result: pass
source: automated
coverage_id: 05-03/D4
requirement: SAVE-02
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 12. 05-03 — Lifecycle and save-scope transitions are rejected while the host transaction is active or unresolved.
expected: Lifecycle and save-scope transitions are rejected while the host transaction is active or unresolved.
result: pass
source: automated
coverage_id: 05-03/D5
requirement: SAVE-03
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 13. 05-03 — The save contract documents the measured interruption scope and keeps broader recovery and physical behavior claims pending.
expected: The save contract documents the measured interruption scope and keeps broader recovery and physical behavior claims pending.
result: pass
source: automated
coverage_id: 05-03/D6
requirement: SAVE-04
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 14. 05-03 — Receipt controls retain the Plan 05-02 stale-clean negative control alongside the new host controls.
expected: Receipt controls retain the Plan 05-02 stale-clean negative control alongside the new host controls.
result: pass
source: automated
coverage_id: 05-03/D7
requirement: SAVE-02
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 15. 05-03 — Fresh readers reject truncated, trailing-byte, bad-digest and media-incompatible authoritative targets before guest work and never treat them as missing.
expected: Fresh readers reject truncated, trailing-byte, bad-digest and media-incompatible authoritative targets before guest work and never treat them as missing.
result: pass
source: automated
coverage_id: 05-03/D8
requirement: SAVE-01
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 16. 05-03 — Retry preserves and republishes the exact immutable envelope, validates the full digest, and succeeds in a fresh reader.
expected: Retry preserves and republishes the exact immutable envelope, validates the full digest, and succeeds in a fresh reader.
result: pass
source: automated
coverage_id: 05-03/D9
requirement: SAVE-04
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 17. 05-04 — The focused save route rejects missing, extra, duplicate, zero-assertion, stale-identity, and failed-control evidence.
expected: The focused save route rejects missing, extra, duplicate, zero-assertion, stale-identity, and failed-control evidence.
result: pass
source: automated
coverage_id: 05-04/D1
requirement: SAVE-01
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 18. 05-04 — Receipt ownership and lifecycle documentation are exact across the native-save, native-state, state-inventory, and ownership/error contracts.
expected: Receipt ownership and lifecycle documentation are exact across the native-save, native-state, state-inventory, and ownership/error contracts.
result: pass
source: automated
coverage_id: 05-04/D2
requirement: SAVE-02
command: `python3 tools/verify_sdk.py --suite save`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Source/rights identities match the measured closure below.

### 19. 05-04 — The measured host protocol identifies tested commit stages, interruption cases, unsupported hosts, and remaining loss boundaries.
expected: The measured host protocol identifies tested commit stages, interruption cases, unsupported hosts, and remaining loss boundaries.
result: pass
source: automated
coverage_id: 05-04/D3
requirement: SAVE-04
command: `python3 tools/verify_sdk.py --suite save`; `python3 tools/verify_sdk.py --suite provenance`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. Provenance 4/4 / 143 assertions. Source/rights identities match the measured closure below.

### 20. 05-04 — The documented save suite, source identity, rights inventory, and existing CI invocation agree with the final measured receipt.
expected: The documented save suite, source identity, rights inventory, and existing CI invocation agree with the final measured receipt.
result: pass
source: automated
coverage_id: 05-04/D4
requirement: SAVE-03
command: `python3 tools/verify_sdk.py --suite save`; `python3 tools/verify_sdk.py --suite state`; `python3 tools/verify_sdk.py --suite ci-policy`
evidence: Fresh save suite 7/7, 2,182 assertions; 881 direct documentation checks and 19 replay tests / 1,308 assertions. State 13/13 / 2,580 assertions; sequential CI policy 2/2. Source/rights identities match the measured closure below.

### 21. Prior-phase regression findings repaired with affected checks passing
expected: Preserve the full configured regression result; diagnose and repair each in-scope failure, then pass the affected checks without skipping a failure or claiming a new aggregate result. Native continuation and earlier CPU/bus/SDK coverage stay intact.
result: pass
source: automated
command: `cmake --preset owned-debug`; `cmake --build --preset owned-debug`; installed `gsd_run run-with-timeout 600 -- bash -c 'ctest --preset owned-debug'`

### 22. Public-evidence prohibition has explicit automated enforcement
expected: The current save rights closure is first-party/current/immutable; forged commercial-byte declarations, uncatalogued assets, unknown rights and privacy canaries are rejected by existing checks, and the failed release-wide inventory prevents publication until Phase 07 repair.
result: pass
source: automated
command: `python3 tests/sdk/test_save_registration.py`; four selected `PublicContentTests` methods listed in 05-01-PLAN.md
evidence: Registration 13/13 / 168 assertions and selected scanner/release controls 4/4; the release-wide scan remains failed and no publication was attempted.

### 23. Rollback and loss-claim prohibition has explicit automated enforcement
expected: Existing real contract mutations reject changed historical-SRAM/host-commit rows and missing or overstated physical-loss limits; process interruptions remain distinct from physical loss.
result: pass
source: automated
command: `python3 tests/sdk/test_save_registration.py`; previously executed save/lifecycle/barrier checks
evidence: Registration 13/13 / 168 assertions, including 52 table mutations, plus direct measured four-document checks and behavioral rollback/barrier witnesses.

## Summary

total: 23
passed: 23
issues: 0
pending: 0
skipped: 0
blocked: 0

## Gaps

No unresolved UAT gaps. The stale source-manifest defect found by regression
was repaired mechanically and its targeted checks pass; the original failure
is preserved below. Canonical goal verification separately owns phase acceptance.

## Evidence and limits

Fresh verification source: `56c639f2e2fa4165809f8844df72f6fa68fe3a7f`.
Save source closure: `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd`.
Rights manifest: `9bd001e9c55035bebe95eeb7e9a8684681d35e34fff717ee80699ae456b484d1`.
Save CTest output SHA-256: `51240b1ea4947d9ddd04201c663982bc8bfded7f130ebe32371555ec707076cb`.
Observation output SHA-256: `22387b9d09b691062136824ea51b7f0ad73de36b90fa32bc1d71ca2110d83a6e`.

The original public fixture is generated from tracked C source. The exited
writer/fresh reader and guest-consumed output checks provide native cold-start
smoke and persistence evidence; snapshot position restoration is distinct.
No private media or user saves are used for this phase's persistence claim.
The measured host is macOS 26.6.2 / Darwin 25.6.0 / APFS, arm64,
AppleClang 21.0.0.21000101, Debug, SDK sanitizer NONE. Save critical path was
164.003864 seconds; state was 44.611479 seconds. The fault/recovery denominator
is 18 syscall cases and 20 actual process interruptions. Other host commit
protocols, memory cards, broad game compatibility, physical power-loss survival
and original-silicon behavior remain unqualified. These excluded claims are
not skipped acceptance rows or required human work.

The 31-file clean independent review at `7ab1d59e` matches HEAD byte for byte.
Fresh export-contract tests passed 14/14; registration's 13 methods / 168
assertions and 52 exact-table mutations are already included in the save suite.
Sanitizer results in the execution summaries remain historical; this session
does not claim a fresh sanitizer run.

## Preserved failures and orchestration limits

The configured full owned-debug regression gate finished **105/106**, exit 8,
370.12 seconds. Its sole failure was `owned_cpu_inventory_check`: stale
`CMakeLists.txt` source-manifest SHA-256. Comparing the recorded baseline to
HEAD showed the already-reviewed Phase 05 CTest registrations and sanitizer
timeouts. `python3 tools/owned_cpu/inventory.py refresh-manifest` changed only
that manifest hash, from `76f5caf3667bb5ec609f55f5ff2b6953b59f7a49c92b24a8b9dec50c96c4513b`
to `3837f123c46032248f72cccb67035e2868a69d206794b9a988a50deeecbf6386`.
The affected `ctest --preset owned-debug --no-tests=error -R
'^owned_cpu_inventory(_check)?$' --output-on-failure` then passed **2/2**
in 0.29 seconds. Existing manifest corruption controls remain enabled.
The original log is `build/phase05-owned-regression.log`; this is a repaired
aggregate with a passing affected rerun, not a claim of a fresh 106/106 run.
No runtime/test/assertion bytes or baseline output were changed. The evidence
identity is the recorded revision plus this single-entry provenance repair.

The initial CI-policy attempt failed while the orchestrator concurrently ran
shared-build suites. `ensure_debug_build` removes/rebuilds the importer; the
CI-policy collector observed that temporary absence. Sequential CI policy passed
2/2 after build completion. The initial receipt/log remains local at
`build/phase05-verify-ci-policy.json` and the verifier's failed logs. This is
an orchestration failure, not a weakened assertion or a new runtime gap.

The successful `--output` option is lane-specific in the installed SDK script;
missing save/state/provenance output files were a collector assumption error.
Actual `SDK_VERIFY` output and raw preserved logs establish their outcomes.
Historical development failures remain in the plan summaries and history.

An additional release-wide publication scan failed with `rights-path-set`: the
older `docs/rights-inventory.md` omits eleven new save fixture/harness paths.
The phase-specific 20-source manifest passes current/immutable rights checks.
The failed JSON is retained at `build/phase05-verification-public-content.json`;
`deferred-items.md` assigns global source-delivery inventory reconciliation to
Phase 07 / DEL-06 before publication. No global publication or history-scan
pass is claimed here. A limited scan of six verification-planning files has
zero content findings; it does not substitute for that delivery gate.

## Automation disposition and reopening

PROJECT-D-45 and METHODOLOGY.md apply: zero required human UAT; machine-covered
rows close from measured assertions without ceremonial confirmation. Reaffirmed
by the user on 2026-10-27. The existing `tools/verify_sdk.py --suite save`, state,
provenance and CI-policy routes, plus existing bounded public CI, cover recurring
faults. No additional lane or framework is justified. Darwin host qualification
stays local; portable CI cannot upgrade unsupported host protocols.

Do not replay unchanged campaigns or reopen this UAT solely for planning edits,
a summary confirmation or a later phase invocation. Reopen only the affected
claims after relevant implementation, assertion/input, platform/filesystem,
compatibility/ownership/commit policy or acceptance-criteria changes, or a concrete
regression. Serialize verification commands that rebuild the same output tree.
Phase 06 needs its own actual frontend retained-buffer and state/save policy
evidence; native ACK and disk guarantees do not transfer automatically.

## Focused goal-verification reconciliation

The initial independent report verified 7/7 positive truths but returned
`human_needed` because two planning placeholders lacked a verification tier.
It is preserved unchanged in `history/05-VERIFICATION-initial-2026-10-27-56c639f2.md`.
The authoring reconciliation in 05-01-PLAN.md assigns `verification: test`
with named existing enforcement and fresh controls; neither prohibition is
waived. Rows 22–23 record the evidence. Row 21's earlier overbroad wording
was corrected to the actual aggregate-plus-repair result; it never establishes
a fresh 106/106 run. Independent focused re-verification owns the new verdict.
