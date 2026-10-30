---
phase: "06"
slug: "retroarch-continuation-and-save-policies"
status: verified
threats_open: 0
threats_total: 18
threats_closed: 18
asvs_level: 1
block_on: high
register_authored_at_plan_time: true
created: "2026-10-28"
initial_audited_source: 7b9338f0f787b69edbc62b68ac60286ee6a86492
audited_source: cc391358630674145ec3f5316ae0abf9618703a1
repair_commit: 5a986979ad546ddda3053100862c65a82e50aa36
verified: "2026-10-28"
---

# Phase 06 — Security

The initial independent audit found one blocking implementation gap. A focused
repair and independent re-verification close it; all eighteen planned threats
are now closed. This report does not accept the phase. Existing accepted limits
retain their original provenance; no new risk acceptance was inferred.

## Trust Boundaries

| Boundary | Data crossing |
|---|---|
| Caller → libretro → native staging | Buffers, lengths, canonical state and failure atomicity |
| Frontend → retained SRAM | Raw writes, lifecycle and quiescent allocation ownership |
| RASTATE/logs → parser → native witness | Bounded containers, output and deterministic inputs |
| Automation → owned frontend | Process, input, local files and cleanup authority |
| Receipts → claims | Capture/load identity, exact output and live persistence observations |
| Private scene → reports/stdout/Git/CI | Media, scene/state/capture identities and raw artifacts |
| Provenance → build/contracts | Original source, dependency pins and limited guarantees |

## Threat Register

Evidence references below were independently checked at the audited source.
T-06-SC deduplicates the same dependency threat in all five plans.

| Threat ID | Category | Component | Severity | Disposition | Mitigation / evidence | Status |
|---|---|---|---|---|---|---|
| T-06-01 | Tampering | State input | high | mitigate | Exact callback length and native staged validation; `src/libretro/libretro_core.c`, `src/instance.c`, callback/safety boundary tests | closed |
| T-06-02 | Information disclosure | Capture buffer | high | mitigate | Canonical explicit fields, zeroed envelope, written-length/suffix canaries; callback state contract | closed |
| T-06-03 | Tampering | SRAM alias | high | mitigate | Loaded-only private view and retained P→capture→Q→restore-P/guest/native witness regression | closed |
| T-06-04 | Tampering | Nested restore/OOM | high | mitigate | Native staging before mutation; safety tests reach C 2/2 and YM 38/38 allocation sites and compare unchanged continuation | closed |
| T-06-05 | Information disclosure | Pointer lifetime | high | mitigate | Restore copies into retained allocation; success/reject/reset/canary/quiescent-teardown tests | closed |
| T-06-06 | Tampering | Instances/policy copy | high | mitigate | Distinguishable native instances, fresh adapter processes and ordered copy tests; no race-safety claim | closed |
| T-06-07 | Denial of service | Containers/logs/witness | high | mitigate | Checked single-MEM size/count/order/padding, stable no-follow reads, bounded child/trace/input windows | closed |
| T-06-08 | Tampering | Operation identity | high | mitigate | Pinned executable/core/content/config, exact capture→file→restore and raw input/frame/cycle comparison; wrong-load mutations | closed |
| T-06-09 | Elevation of privilege | Automation | high | mitigate | Fail-closed preflight, owned stdin allowlist/session, network disabled, normal QUIT/reap and bounded owned fallback | closed |
| T-06-10 | Repudiation | Observer/production output | medium | mitigate | Default-off separate observer, nonzero sound fixture, exact native/production transparency and mutation tests | closed |
| T-06-11 | Tampering | Policy/writeback | high | mitigate | Actual A/B historical/hybrid/undo evidence, live-versus-disk equality and fresh neutral guest read-before-write | closed |
| T-06-12 | Denial of service | Operation overlap | high | mitigate | Prelaunch matrix rejects mixed threaded autosave/state/undo/second writer; separate periodic route | closed |
| T-06-13 | Repudiation | Periodic-save claim | medium | mitigate | Same live writer PID, changed pre-exit A→B file, fresh consumption and exit-only/missing/wrong-save controls | closed |
| T-06-14 | Tampering | Raw-save guarantees | medium | accept | Existing D6-07/08/09 acceptance, recorded below; conventional raw interface has explicit weaker guarantees | closed |
| T-06-15 | Information disclosure | Private reporting | high | mitigate | Constant mode/validated-status-only CLI receipt in every private main branch; full private report retained; seven synthetic real-main persistence/output regressions independently pass | closed |
| T-06-16 | Repudiation | Membership/receipts | high | mitigate | Exact CTest JSON membership and selected passing run; omission/rename/empty/source-drift/blocked controls | closed |
| T-06-17 | Tampering | Contracts/provenance | high | mitigate | Docs mislabel controls, phase-specific source/fixture ancestry, immutable notices and explicit Phase 07 debt | closed |
| T-06-SC | Tampering | Packages/dependencies | high | mitigate | No new package/serializer/writer framework; retained pins, unchanged third-party diff, acquisition/link/export mutation checks | closed |

T-06-SC ancestry: `06-01-PLAN.md:100`, `06-02-PLAN.md:95`,
`06-03-PLAN.md:105`, `06-04-PLAN.md:102`, `06-05-PLAN.md:128`.

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By / provenance | Date |
|---|---|---|---|---|
| R-06-01 | T-06-14 | Conventional raw SAVE_RAM does not supply strict malformed-file rejection, native receipt/ACK ownership or crash-atomic/power-loss durability. Preserve-current depends on upstream allocation success. Claims remain limited to the tested pinned routes. | Existing approved Phase 06 D6-07/08/09 scope; `06-CONTEXT.md:94`, `06-CONTEXT.md:102`, `06-04-PLAN.md:101`; current limits in `docs/frontend-continuation.md` | 2026-10-27 |

This records the original accepted disposition; it is not a new acceptance of
the private-reporting implementation gap.

## Initial Blocking Finding — T-06-15 (Repaired)

At the audited source, `run_private_state` persists the full owner-only
report, then returns the same private result to `main`, which prints it via
`public_json`. That serializer rejects personal paths/raw bytes but has no
private-field projection. A synthetic-only real-main probe exits successfully
while retaining private media/scene/state and video/audio capture hashes in
stdout. The public contract requires those identities to stay only in the
ignored local report.

Evidence locations at the audited source: `retroarch_smoke.py:1966`,
`:7023`, `:7319`, `:7353`, `:7466`; existing tests at
`test_retroarch_smoke.py:232` and `:240` do not test serializable private
identifiers. No real private data was used in the reproducer.

Repair `5a986979` preserves the full private report and emits a new constant
mode/validated-status-only public receipt. Synthetic real-main tests cover
success, blocked/failure, internal exceptions, untrusted status values and
nested/unexpected private fields, while checking private report persistence
and mode 0600. No native behavior, controller, parser, transport, dependency
or private persistence logic changed.

Independent focused re-verification at `cc391358` passed 7/7 tests in 0.012 s,
docs 76 assertions/10 mutation controls and provenance 32 assertions/7
controls. Receipt construction is at `retroarch_smoke.py:1981`, main branches
at `:7466`, `:7481` and `:7504`; private persistence remains at `:7352`.
The four repaired files match the reviewed repair commit. No real private
data, GUI run or scene replay was required for this reporting-only repair.

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open blocking | Run By |
|---|---|---|---|---|
| 2026-10-28 | 18 | 17, including existing accepted T-06-14 | 1 | Independent GSD security auditor; accepted-risk log recorded by orchestrator |
| 2026-10-28 | 18 | 18 | 0 | Same independent auditor, focused re-verification of `5a986979` at `cc391358` |

Audit checks: registration 15 tests/106 assertions; docs 76 assertions/10
mutation controls; provenance 32 assertions/7 controls; exports 14 tests;
synthetic main-level leak reproduction; unchanged third-party diff. The
executed validation map supplies the current frontend suite/public route and
reconciled native witnesses; those campaigns were not repeated by this audit.

## Sign-Off

- [x] All threats retain their planned dispositions.
- [x] Existing accepted risk has provenance in the log.
- [x] T-06-15 repaired and independently reverified.
- [x] `threats_open: 0` confirmed and `status: verified` set.

**Approval:** security gate verified 2026-10-28; phase goal acceptance remains pending.

## Subsequent Code Review Hardening

Code review identified a separate shell-expansion defect in the fresh-process
test launcher (CR-01). Commit `89252154` replaces the shell with direct process
creation, bounded pipe output and checked child status. The actual executable
path regression containing literal shell metacharacters passes on macOS arm64;
the Windows branch was inspected but not run. Independent focused repair review
closes CR-01. Commits `b3ddb9f2` and `61bfea85` also extend phase provenance and
identity coverage to all twenty contributing sources and enforce both local
build recipes. `06-REVIEW-CLOSURE.md` is clean, with zero open review findings.
These changes add no native runtime behavior or private-data output.

## Security Audit 2026-10-28

| Metric | Count |
|---|---|
| Threats found | 18 |
| Closed | 18 |
| Open | 0 |

## Resumption mitigation check — 2026-10-30

The level-1 hook retained all eighteen planned dispositions after checking
plan/summary flags, current mitigation entry points and fresh public checks.
No new risk was accepted. Current review then found provenance/privacy
implementation gaps within T-06-17; their failed reproducers and residual
bypasses remain in `06-REVIEW.md` and `06-REVIEW-RESUMPTION.md`.
The settled repair closes those paths with fixed public metadata schemas,
strict raw JSON duplicate-key rejection, mandatory outer Git/source binding
and guard-specific negative controls. Independent targeted closure is clean
in `06-REVIEW-RESUMPTION-CLOSURE.md` at source `be1bf0f6`.
Fresh provenance: 70 assertions / 37 mutations; full provenance: 124 assertions;
frontend: 9/9 CTests. Receipt and log hashes are in
`06-RESUMPTION-EVIDENCE.json`. T-06-15's original private CLI receipt repair
remains unchanged. Zero planned threats are open; original accepted raw SRAM
limits and measured-platform scope remain unchanged.
