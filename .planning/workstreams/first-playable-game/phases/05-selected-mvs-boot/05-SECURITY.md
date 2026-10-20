---
phase: "05"
slug: "selected-mvs-boot"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-10-20"
---

# Phase 05 — Security

> Current Plan 05-04 assessment. Historical statuses are not changed by this register; only still-applicable findings are carried forward.

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Selected archive → host importer | Untrusted ZIP extents, names, lengths and compressed data | Private archive bytes |
| Imported bundle → adapter/native core | Version, role, size, ownership and recovery contracts | Region buffers and guest execution |
| Native frame → frontend | Pixel buffers, geometry, pitch, callback and process lifetime | Guest-derived frames |
| Local evidence → tracked claims | Private media identities, logs, captures and acceptance predicates | Generic outcomes and current-revision evidence |
| Build inputs → runtime artifact | Pinned code, licenses, and exported symbols | Static/shared package and frontend core |

## Threat Register

| Threat ID | Plan | Category | Component | Severity | Disposition | Mitigation | Status |
|---|---|---|---|---|---|---|---|
| T-05-05 | 05-01 | Tampering | Guest boot device responses and MAME-derived expectations | high | mitigate | Current selected native guest completed its bounded run; public MVS/device regressions retain wrong-response controls and identify MAME only as differential evidence, not hardware truth. | closed |
| T-05-12 | 05-03 | Tampering | Guest checkpoint | high | mitigate | Current native guest completed the 600-frame boundary without a fault; source-qualified checkpoint controls remain in the public MVS suite. | closed |
| T-05-13 | 05-03 | Tampering | MVS device state | high | mitigate | Full public suite and current SDK ASan/UBSan MVS/consumer filter passed; per-instance reset/isolation and wrong-value controls remain in the MVS suite. | closed |
| T-05-16 | 05-04 | Tampering | Attract/start classifier | high | mitigate | Classifier and review controls preserve black-frame/title failures as explicit failures; tests reject stale/wrong bindings and prevent manual review from overriding machine failures. The current bounded selected-media acceptance passed its title predicate; earlier black failures remain historical outcomes. | closed |
| T-05-22 | 05-06 | Information disclosure | Private selected qualification and public candidate | high | mitigate | Current worktree and prior task history contain no staged or committed capture/media artifacts; generated evidence remains ignored and tracked docs state only generic outcomes. | closed |
| T-05-40 | 05-13 | Information disclosure | Final selected record | high | mitigate | No final selected record was published; current staged scope and relevant history were checked for private or derived content before commit. | closed |
| T-05-41 | 05-15 | Information disclosure | Frontend screenshots/logs of commercial content | high | mitigate | Current capture/report/JUnit destinations are ignored; staged and prior-history audits found no screenshot, recording, media archive, or private report artifacts. | closed |
| T-05-163 | 05-03 | Tampering | Tile/sprite offsets | high | mitigate | Current SDK ASan/UBSan `mvs_board_behavior` passed with checked addressing and short/extreme/overlap regression controls. | closed |
| T-05-164 | 05-03 | Information disclosure | Frame buffers | high | mitigate | Current MVS board and callback checks passed; frame initialization, guards, reset/isolation and stale-content controls remain in the suite. | closed |
| T-05-165 | 05-03 | Denial of service | Renderer | medium | mitigate | Current SDK ASan/UBSan board test passed; renderer list traversal and visible work remain bounded by board limits. | closed |
| T-05-166 | 05-04 | Tampering | ZIP and bundle parsing | high | mitigate | Current SDK ASan/UBSan importer contract, mutation, failure-diagnostic and fuzz-corpus tests passed, covering roles, sizes, extents, duplicates, CRC and full consumption. | closed |
| T-05-167 | 05-04 | Denial of service | Decompression/render/frontend execution | high | mitigate | Current SDK ASan/UBSan renderer/import-fuzz tests passed; established resource caps and bounded timeout/output remain active. | closed |
| T-05-168 | 05-04 | Information disclosure | Errors/evidence | high | mitigate | Public outcome projection tests passed; current docs and staged scope contain no private identities, raw logs or capture bytes. | closed |
| T-05-169 | 05-04 | Tampering | Acceptance predicates | high | mitigate | Current bounded `--acceptance --frontend` run passed selected import, guest execution, actual pinned frontend, recognizable title and exact identity predicates; its bound evidence remains local. The earlier black capture and intermediate OCR-unknown result remain preserved. | closed |
| T-05-170 | 05-04 | Repudiation | Current security/review scope | high | mitigate | Historical findings were reconciled in this current register; independent review found no actionable implementation findings, and the current 05-04 acceptance result is bound to exact local identities. | closed |
| T-05-SC | 05-03/05-04 | Tampering | Dependency installation | high | mitigate | No dependency was installed or added in this plan; existing pinned components and the established decompressor remain unchanged. | closed |

## Accepted Risks Log

No accepted risks.

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-10-20 | 16 | 16 | 0 | GSD Plan 05-04 executor; independent implementation review |

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** Plan execution evidence verified; Phase 05 acceptance remains pending named verification.

## Security Audit 2026-10-20

| Metric | Count |
|---|---|
| Threats found | 16 |
| Closed | 16 |
| Open | 0 |
