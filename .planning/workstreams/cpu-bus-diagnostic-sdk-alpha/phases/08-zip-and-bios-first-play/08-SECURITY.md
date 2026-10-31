---
phase: "08"
slug: "zip-and-bios-first-play"
status: blocked
threats_open: 2
asvs_level: 1
created: "2026-10-31"
---

# Phase 08 — Security

Initial independent audit at `ad5c445f450d11fd223b5925ba144cd6a7c3f95d` found four blocking threat rows arising from three distinct findings. The independent recheck at `2b23fe4b0d6fa9d70672249072ccb453c3c52687` confirms all 24 authored threats closed. No risk was accepted. This security result does not complete private ZIP acceptance or publication.

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation / evidence | Status |
|---|---|---|---|---|---|---|
| T-08-01 | Tampering | container parser | high | mitigate | 08-01-PLAN.md | closed |
| T-08-02 | Information disclosure | shared errors | medium | mitigate | 08-01-PLAN.md | closed |
| T-08-23 | Repudiation | execution requirement bookkeeping | high | mitigate | F1, F2 | open |
| T-08-SC | Tampering | dependency linkage | high | mitigate | 08-01-PLAN.md; 08-02-PLAN.md; 08-03-PLAN.md; 08-04-PLAN.md; 08-05-PLAN.md; 08-06-PLAN.md; 08-07-PLAN.md; 08-08-PLAN.md | closed |
| T-08-03 | Spoofing | role resolver | high | mitigate | 08-02-PLAN.md | closed |
| T-08-04 | Denial of service | allocation/expansion | high | mitigate | 08-02-PLAN.md | closed |
| T-08-05 | Tampering | shared parser/zlib state | high | mitigate | 08-02-PLAN.md | closed |
| T-08-06 | Elevation of privilege | filesystem boundary | high | mitigate | 08-03-PLAN.md | closed |
| T-08-07 | Spoofing | firmware selection | high | mitigate | 08-03-PLAN.md | closed |
| T-08-08 | Denial of service | frontend read/ownership | high | mitigate | 08-03-PLAN.md | closed |
| T-08-09 | Information disclosure | notification | high | mitigate | 08-04-PLAN.md | closed |
| T-08-10 | Tampering | replacement/progress | high | mitigate | 08-04-PLAN.md | closed |
| T-08-11 | Denial of service | fault/retry lifecycle | medium | mitigate | 08-04-PLAN.md | closed |
| T-08-12 | Spoofing | core/version/info | high | mitigate | F3 | closed |
| T-08-13 | Information disclosure | player docs | medium | mitigate | 08-05-PLAN.md | closed |
| T-08-14 | Repudiation | scene evidence | high | mitigate | 08-06-PLAN.md | closed |
| T-08-15 | Information disclosure | private runner | high | mitigate | 08-06-PLAN.md | closed |
| T-08-16 | Denial of service | frontend invocation | medium | mitigate | 08-06-PLAN.md | closed |
| T-08-17 | Tampering | player archive | high | mitigate | 08-07-PLAN.md | closed |
| T-08-18 | Elevation of privilege | release jobs | high | mitigate | 08-07-PLAN.md | closed |
| T-08-19 | Repudiation | release identity | high | mitigate | F1 | closed |
| T-08-20 | Information disclosure | public source/package | high | mitigate | 08-08-PLAN.md | closed |
| T-08-21 | Elevation of privilege | CI classification | high | mitigate | 08-08-PLAN.md | closed |
| T-08-22 | Repudiation | completion/publication claims | high | mitigate | F1, F2 | open |

## Initial Findings — Repaired

### F1 — Historical SDK receipt can qualify current player publication

Shipping guard accepts successful generic historical schema-1 proof with no player assets; actual generic validation and guard reproduced acceptance with external observations mocked.

Affected paths: `tools/workflow/phase08_completion.py`, `tests/workflow/test_phase08_completion.py`.

### F2 — Failed shipping proof preserves stale Complete status

Shipping verification happens before locked correction; the existing refusal test starts with all requirements Complete and asserts unchanged bytes after failed proof.

Affected paths: `tools/workflow/phase08_completion.py`, `tests/workflow/test_phase08_completion.py`.

### F3 — Git build identity accepts mismatched and stale source IDs

Real project configuration accepts an explicit all-zero source ID; ordinary builds have no Git revision refresh dependency and retained an earlier configured revision.

Affected paths: `CMakeLists.txt`, `cmake/glueyneo_build_identity.h.in`.

## Verification and Limits

The independent auditor reproduced F1 through the real historical delivery validator and actual shipping guard, substituting only external observations. The historical schema-1 fixture had five public assets and zero player archives. The existing completion refusal test reproduces F2. A real tests-disabled CMake configure with an explicit all-zero source ID reproduces F3.

Completion unit controls and generic delivery controls passed but do not cover these integrated gaps. Current public-content and CI-policy checks fail closed on the already-known six-file fingerprint/disposition drift after later Plan 06 repairs; final source reconciliation is pending.

No GUI input, frontend launch, live receipt verification, network publication, or implementation changes occurred in the security audit. GUIHOLD remains active. Actual private acceptance and publication remain unverified/pending.

## Accepted Risks Log

No accepted risks.

## Security Audit Trail

| Audit date | Threats | Closed | Open | Result |
|---|---|---|---|---|
| 2026-10-31 | 24 | 20 | 4 | Blocking findings; repair and focused recheck required |

## Repairs and Independent Recheck

- F1: the actual delivery verifier now attests the manifest schema it validated; the Phase 08 guard requires an integer schema-2 result. Historical generic verification still passes with schema 1. A receipt swap-and-restore regression confirms that historical proof is rejected, rather than relying on before/after file comparisons.
- F2: failed proof demotes only DEL-07 to Pending under the metadata lock after rereading current paths and documents. Valid shipping changes only DEL-07; unrelated acceptance rows, summaries and read-only check semantics are preserved.
- F3: `cmake/GlueyneoBuildIdentity.cmake` validates the source root's own Git checkout, rejects explicit mismatches, tracks current HEAD/loose/packed/worktree references, and preserves explicit or unknown identity for Gitless archives.

The failing regressions were committed before the fixes. Repair commits are `e80929a7` and `2b23fe4b`; the independent security recheck ran completion (14), generic delivery (34) and real build identity (8) controls successfully. The build tests cover incremental commits, packed refs, detached HEAD, linked worktrees, nested Gitless archives, cache transitions and stable no-op builds. Initial failed evidence remains in Git and ignored `build/phase08-security-repair/`.

The other 20 authored closures remain applicable. Current-source rights refresh and recurring registration of the new regressions remain pending parent integration. GUIHOLD remains active, private scene/recovery/memory acceptance is unknown, and actual publication remains a separate shipping step. No GUI or live network verification occurred in either security audit.

## Security Audit 2026-10-31

| Metric | Count |
|---|---|
| Threats found | 24 |
| Closed | 24 |
| Open | 0 |

## Additional Code Review Finding

The later 47-file code review reopens T-08-22 and T-08-23 for CR-01: missing or malformed execution-summary validation can preempt failed-proof DEL-07 demotion. The recorded prior recheck remains a point-in-time assessment; this additional edge case is not accepted. Repair and focused independent recheck are required before closing the security gate. No GUI or publication claim changes.
