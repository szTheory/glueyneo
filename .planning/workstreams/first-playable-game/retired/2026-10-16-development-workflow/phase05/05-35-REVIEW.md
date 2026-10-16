---
phase: 05-selected-mvs-boot
plan: 35
reviewed: 2026-10-16
depth: deep
files_reviewed: 1
files_reviewed_list:
  - local/qualification/05-33-control.py
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
status: findings
---

# Phase 05-35: Lifecycle and Pre-call Review

**Current verdict: halt before C48.** Lifecycle implementation and prospective
entry authentication have useful evidence, but the report committed before
publication did not contain the full required lifecycle review record. A fresh
independent pre-call review rejected that omission. The coordinator accepted
the incomplete record and pinned the entry too early. No full gate receipt,
pre-call authorization, reservation or selected call was produced.

The clean lifecycle-only review in commit485ba40 is a point-in-time result,
superseded for call authorization by this finding. This closeout fills in the
available test details without claiming they were recorded before publication.
The original35entry, sidecar,79snapshots and external pin remain immutable.
The current report is deliberately a closeout change; the old entry cannot
authorize C48 against its changed publication closure. It is not re-pinned.

## CR-PRECALL-01 — Review completeness was checked after entry publication

Severity: Warning; blocking for selected execution. Status: open for recovery.

The pre-publication report named only the helper, described a clean source
review and cited an aggregate134-control pass. It omitted the required RED/GREEN
record, named mutation outcomes, production-path reachability and planned gate
argument review. The independent pre-call reviewer identified these omissions
against35Task1 before any long gate or observation. No private review receipt
was fabricated. A generic human approval cannot establish the missing evidence.

Recovery must prepare and independently check the complete required report and
all cheap publication prerequisites before a fresh prospective publication/pin.
Preserve this unused35entry and pin as evidence; do not authenticate changed
bytes with that pin. Carry the original C48/C49 bounds and unchanged13predicate
forward. No helper change after this pin or historical evidence rewrite occurs.

## Actual lifecycle evidence

The current self-test reports134unique named controls, zero production native
calls and zero production candidate reservations. A direct required-name audit
confirms all112 prior required names remain in the134-name set, with zero
duplicates, missing current controls or empty outcomes. This is synthetic
qualification-tool evidence, not a guest or full runtime-gate result.

The retained RED receipt records `entry_current_identity_mismatch` from the
archived pinned34payload verifier when a synthetic authenticated C48 suffix is
added to the unchanged C1..C47 prefix. It is a payload-validator reproduction;
it must not be described as a newly run end-to-end old34 guest attempt.
The independent lifecycle reviewer read the helper and the fixture receipt;
that reviewer did not execute gates or selected calls.

| Current named control | Recorded outcome |
|---|---|
| production_create_entry_publishes_35_zero_calls | Real create_entry and an independently calculated fixture pin bind79snapshots in a disposable root |
| production_verify_entry_accepts_receipted_c48_suffix | Real verifier authenticates the baseline separately from a receipted synthetic suffix |
| production_audit_accepts_appended_c48_demand | Real C48 audit checks archived pre-call receipts, process artifacts, baseline and source-demand row |
| production_c49_readiness_accepts_material_source_delta | Real readiness revalidates audited C48 and an in-scope synthetic source delta |
| production_audit_accepts_material_c49_after_c48 | Real C49 audit accepts its bound row after audited C48 demand |
| production_finish_accepts_audited_c48_c49_terminal_sequence | Real finish checks both synthetic audits, material delta and terminal C50 no-run accounting |

Named negative controls reject altered baseline, reordered or unreceipted
suffix, changed old34evidence/pin, marker-only interrupted state, missing raw
report, changed report digest, forged result classification/freshness and C50
launch state. These include
`production_verify_entry_rejects_mutated_baseline`,
`production_verify_entry_rejects_unreceipted_or_reordered_suffix`,
`production_verify_entry_rejects_mutated_old34_evidence`,
`production_verify_entry_rejects_changed_old34_pin`,
`production_audit_rejects_marker_without_reservation`,
`production_finish_rejects_marker_without_pair`,
`audit_rederives_result_from_unchanged_reports`, and
`freshness_rederived_from_bound_launch_and_report_identities`.
The required `missing_gate`, `failing_gate`, `absent_review`,
`changed_review_tree`, `changed_gate_digest`, `post_review_source_change` and
`post_review_report_change` controls report refusal before reservation or call.
No count-only assertion substitutes for these named outcomes.

The inspected fixture reaches production create_entry, verify_entry, audit,
material C49 readiness and finish through disposable roots. Its external
process/gate inputs remain synthetic. This record does not claim an accepted
real C48, execution of every positive branch, or complete Task1 acceptance
merely from those controls; the late report review and any remaining coverage
limitations remain explicit.

## Prospective entry and preservation

After the lifecycle executor returned, the coordinator independently captured
the final reviewed helper and exact79-key prospective inventory. A separate
publisher exclusively created the new entry/sidecar/snapshots and returned.
Only then did the coordinator directly verify the publication against its
baseline, all727current file identities and modes, index, HEAD/tree, inputs,
C1..C47/originalsegment, unrelated paths and historical preservation. The
canonical external nine-field anchor and digest were retained outside the
executor baseline and delivered literally to a fresh continuation.

That continuation's real entry-check passed before long gates. A subsequent
coordinator entry-check independently passed before any closeout document
change. Both report zero production native calls. The exact old pinned34helper
was archived before editing, and all old34entry/sidecar/74snapshots/pin and old33
evidence remain byte-identical. Historical private C47 provenance and exact
C47 cause remain UNKNOWN; current provenance does not authenticate old bytes.

## Planned gate arguments — static closeout inspection only

The coordinator inspected setup_commands, run_gates, ctest_argv and the current
canonical28G3 extractor after the halt. The code contains the following planned
commands; none of this table is a fresh full-gate pass or an independent
pre-publication command-review receipt.

| Planned closure | Arguments retained in the helper |
|---|---|
| Build setup | cmake --preset and cmake --build --preset for owned-debug, sdk-debug, owned-asan-ubsan, sdk-asan-ubsan and sdk-tsan before their CTests |
| Owned/SDK Debug and ASan/UBSan | Full ctest --preset selection with --output-on-failure --no-tests=error; matching --show-only=json-v1 enumeration and actual-name/count reconciliation |
| Inventory | inventory.py check and self-test --build-dir build/owned-debug |
| SDK Python evidence | test_matrix_evidence.py and test_evidence.py --all |
| Source and qualifier | check_sources.py requires S25,S25b,S25c,S25d,S25e,S25x,S25y,S25z,S26; pinned Z80 source check; qualifier --check-fresh |
| SDK TSan | Complete ^(mvs_|z80_admission|ym2610_admission|runtime_writable_storage) filter, matching enumeration and instrumentation/-g/-O1 evidence |
| Public/current documents | verify_playable.py --check-docs; security-register consistency; public_content.py --root . --history-revision HEAD; unique exact canonical28G3 command |

The existing private archive-diagnostic opt-in is used by the gate runner.
Full runtime/sanitizer gates, content-bound pre-call gate/review receipts,
selected observation, material runtime repair and conditional C49 did not run.
Focused zero-call closeout checks are recorded separately in35SUMMARY and
VALIDATION; they cannot authorize a selected observation.

## Current review disposition

CR-PRECALL-01 remains the actionable call-authorization blocker. The report now
records the available detail, but that late repair does not make the frozen
publication closure current. The helper, entry and pin are preserved rather
than replaced. All downstream acceptance owners remain held; Phase05,
MEDIA-03, MEDIA-04 and GAME-02 remain incomplete. No risk acceptance,
physical-hardware claim, app evidence or audible-game acceptance is inferred.
