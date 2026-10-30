---
phase: "07"
slug: usable-source-bound-sdk-delivery
status: verified
threats_open: 0
asvs_level: 1
created: "2026-10-29"
register_authored_at_plan_time: true
threats_total: 31
threats_closed: 31
accepted_risks: 1
---

# Phase 07 — Security

The independent phase auditor checked the authored register at ASVS level 1.
All 31 unique entries are closed: 30 implemented mitigations and one previously
accepted low risk. This is a tooling/native boundary audit, not an ASVS product
conformance claim. No new threats were invented to expand the phase scope.

## Trust Boundaries

| Boundary | Data crossing |
|---|---|
| Sample file to native core | Bounded public fixture, continuation and save bytes |
| Core export to host durable storage | Immutable bytes, receipt, synchronization and ACK |
| Build to installed consumer | Public headers, runtime linkage and generated package metadata |
| Private source to public source | Sanitized source mapping, rights and history evidence |
| Untrusted build to trusted publisher | Exact artifacts and scoped publication authority |
| Published bytes to integrator | Anonymous manifest/archive downloads and consumer results |

## Threat Register

All rows resolve CLOSED. IDs and dispositions come from the nine PLAN threat
registers; T-07-SC is one shared entry, deduplicated across plans.

| Threat ID | Severity | Disposition | Mitigation evidence | Status |
|---|---|---|---|---|
| T-07-01 | high | mitigate | `examples/continuation.c` bounded readers/state/trace/frame execution; continuation supervisor deadline | closed |
| T-07-02 | medium | mitigate | Complete video/PCM/result comparison; omitted-restore, wrong-input and corrupt-trace controls in `test_continuation_install.py` | closed |
| T-07-03 | high | mitigate | Public-only installed sample and relocated source-boundary controls | closed |
| T-07-04 | high | mitigate | `examples/persistence_host.c` ordered sync/publication before ACK; publish-before-ACK, uncertainty and fault-stage controls | closed |
| T-07-05 | high | mitigate | Checked fixture/slot extents and bounded persistence subprocesses | closed |
| T-07-06 | high | mitigate | Exclusive initial publication; invalid/missing distinction; refusal and explicit-reopen tests | closed |
| T-07-07 | medium | mitigate | Actual APFS probe, wrong-host-claim control, explicit Linux/Windows unsupported host-file results | closed |
| T-07-08 | low | accept | Trusted directory and single writer documented in `docs/native-save.md` and `docs/sdk-examples.md` | closed |
| T-07-09 | high | mitigate | `tools/sdk_evidence.py` pre-operation object guards; nonobject and mixed-row controls | closed |
| T-07-10 | high | mitigate | Canonical byte/digest preservation, exact integers/reasons/inventory and duplicate controls | closed |
| T-07-11 | medium | mitigate | Erased-failure and frozen-receipt controls; failed v0.2.2 delivery retained | closed |
| T-07-12 | high | mitigate | CMake private instrumentation and runtime-only static final-link interface; export controls | closed |
| T-07-13 | high | mitigate | Real installed C/C++ loaded workloads; NONE/removed-usage negatives; exact Linux sanitizer producer | closed |
| T-07-14 | medium | mitigate | Bounded sanitizer supervisors, isolated prefixes and explicit unsupported outcomes | closed |
| T-07-15 | high | mitigate | Executed shipped guide, missing-helper controls, installed compile/source boundaries | closed |
| T-07-16 | medium | mitigate | Separate support-matrix owners/fields and unsupported/conflation mutations | closed |
| T-07-17 | medium | mitigate | Independent compatibility identities, frontend ownership/rollback/uncertainty/no-flush tests | closed |
| T-07-18 | high | mitigate | Bounded source/history/log/archive scans and exact dispositions in `tools/public_content.py` | closed |
| T-07-19 | high | mitigate | Downloaded offline source rebuild and relocated consumers; missing helper/recipe/notice negatives | closed |
| T-07-20 | high | mitigate | Archive member/extent/aggregate bounds and scanner limit-adjacency controls | closed |
| T-07-21 | high | mitigate | Fail-safe unknown/runtime/helper/fixture classification in `tools/workflow/ci_policy.py` | closed |
| T-07-22 | high | mitigate | Full commit/digest and exact integer-size validation; altered downloaded-byte controls | closed |
| T-07-23 | high | mitigate | Isolated sanitized source, 223-path immutable source correspondence and bounded public-ref observation | closed |
| T-07-24 | high | mitigate | Read-only untrusted jobs, scoped App publication, protected exact-head checks and independent reviews under PROJECT-D-50 | closed |
| T-07-25 | high | mitigate | Exact manifest/archive hashes and anonymous byte verification; six actual platform consumer rows | closed |
| T-07-26 | high | mitigate | Live producer/API cross-check, unique exact profile/runner names and positive exact case inventory | closed |
| T-07-27 | high | mitigate | Strict rights row shape/path/provenance/notice/digests; missing/stale/malformed controls | closed |
| T-07-28 | medium | mitigate | Final save identity `1c40b6dfcbaa3afd9f19c55b718a9b2b734776c8ad830d105a10dc908c97db78` matches both owning rows; real stale-matrix child rejection and final save/docs checks in 07-09-SUMMARY.md | closed |
| T-07-29 | medium | mitigate | Exact five-test inventory; both policy modes execute bounded contracts child; 14 regression tests cover argv, timeout, fatal child status, redaction and preservation errors; both recurring CLI modes execute six routing/handoff controls and require exactly nine child contracts | closed |
| T-07-30 | high | mitigate | Verifier digest and matching ancestor 35275041; committed harness/document/manifest chain; public-content 27/27, stale/current revision controls 2/2 and --check-docs pass | closed |
| T-07-SC | high | mitigate | No new dependency; retained pinned vendored notices and helper origin/owner/drift controls | closed |

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---|---|---|---|---|
| AR-07-01 | T-07-08 | Host persistence sample requires a trusted directory and one authoritative writer; it makes no hostile-editor or multiwriter guarantee. | Existing 07-02 plan decision | 2026-10-28 |

## Evidence and limits

- Independent typed `gsd-security-auditor` found all 28 entries closed, no open
  blocking/nonblocking threats and no unregistered summary flags. Its fresh
  `python3 -B tests/consumers/test_delivery_contract.py --mode unit` passed 29/29.
- `07-DELIVERY-RECEIPT.json` binds published v0.2.3 to public commit
  `d030ad1125610fb80ed829bdb3157e589289b53b`, release run 40959180494 and main CI
  40959180518. Six staged/published platform rows contain 78 cases; five public
  assets are verified. The separate private verifier repair is `3527504`.
- The archive correspondence has 223 paths; broader repository scanning has
  227 source files and 116 rights rows. These denominators are distinct.
- PROJECT-D-50 approves independent exact-SHA review with protected current-head
  checks and zero GitHub account approvals. Review origins remain content-only
  (`origin_authenticated: false`), not cryptographic attestations.
- The phase code review records WR-01, a pre-existing boolean-as-integer gap in
  generic case-record scalar validation. Its function is unchanged at the phase
  base; the disposition defers it to a scoped schema repair. AUD-02's selected
  collection guards and manifest integer precision checks are covered. This
  report does not claim rejection of every malformed scalar evidence value.
- Public-ref enumeration is a bounded observation. Existing unrelated public
  branches and old tags are recorded separately; they were not rewritten here.
- Native host-file durability is tested on local macOS/APFS only. Portable
  continuation/persistence passes on the three named profiles. No broad hardware,
  physical power-loss or gameplay qualification is inferred.

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|---|---:|---:|---:|---|
| 2026-10-29 | 28 | 28 | 0 | Independent phase auditor; orchestrator report owner |

## Sign-Off

- [x] All registered threats have a disposition and evidence.
- [x] The existing accepted risk is recorded.
- [x] `threats_open: 0` confirmed; `status: verified`.

Approval: verified 2026-10-29. Phase goal verification remains separate.

## Security Audit 2026-10-29

| Metric | Count |
|---|---|
| Threats found | 28 |
| Closed | 28 |
| Open | 0 |

## Gap Repair 07-09 — Current Local Evidence

L1 re-audit checked the three newly authored threats against the committed repair,
focused clean review and actual passing task routes. T-07-27 is retained unchanged;
T-07-SC stays deduplicated. No dependency, scanner exception, publishing authority
or release artifact changed. All 31 authored threats have resolved dispositions.
Prior audit evidence above retains its recorded identity. New local source and
metadata commits are listed in 07-09-SUMMARY.md; the public release commit object
is unavailable in this local checkout, so no fresh local-public ancestry claim
is made. The immutable receipt digest is unchanged.

## Security Audit 2026-10-30

| Metric | Count |
|---|---|
| Threats found | 31 |
| Closed | 31 |
| Open | 0 |
