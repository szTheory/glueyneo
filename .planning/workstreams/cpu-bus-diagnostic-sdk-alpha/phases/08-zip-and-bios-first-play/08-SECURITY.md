---
phase: "08"
slug: "zip-and-bios-first-play"
status: blocked
threats_open: 4
asvs_level: 1
created: "2026-10-31"
---

# Phase 08 — Security

Independent authored-threat audit at `ad5c445f450d11fd223b5925ba144cd6a7c3f95d`: 20 closed, four high-severity threat rows open, arising from three distinct findings. No risk has been accepted. Repairs remain inside the authorized execute step; phase advancement is blocked.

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
| T-08-12 | Spoofing | core/version/info | high | mitigate | F3 | open |
| T-08-13 | Information disclosure | player docs | medium | mitigate | 08-05-PLAN.md | closed |
| T-08-14 | Repudiation | scene evidence | high | mitigate | 08-06-PLAN.md | closed |
| T-08-15 | Information disclosure | private runner | high | mitigate | 08-06-PLAN.md | closed |
| T-08-16 | Denial of service | frontend invocation | medium | mitigate | 08-06-PLAN.md | closed |
| T-08-17 | Tampering | player archive | high | mitigate | 08-07-PLAN.md | closed |
| T-08-18 | Elevation of privilege | release jobs | high | mitigate | 08-07-PLAN.md | closed |
| T-08-19 | Repudiation | release identity | high | mitigate | F1 | open |
| T-08-20 | Information disclosure | public source/package | high | mitigate | 08-08-PLAN.md | closed |
| T-08-21 | Elevation of privilege | CI classification | high | mitigate | 08-08-PLAN.md | closed |
| T-08-22 | Repudiation | completion/publication claims | high | mitigate | F1, F2 | open |

## Findings and Required Repairs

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

## Continuation

Repair F1/F2 while preserving historical generic verification, read-only check semantics, unrelated requirement rows, atomic writes and lock safety. Repair F3 while retaining valid explicit identity for Gitless source archives. Add meaningful regressions, rerun affected controls, then obtain independent security recheck. The structured initial disposition is retained in ignored `build/phase08-security-audit-initial.json`.
