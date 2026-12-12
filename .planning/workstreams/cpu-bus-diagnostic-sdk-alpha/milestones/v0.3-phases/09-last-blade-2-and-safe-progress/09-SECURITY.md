---
phase: "09"
slug: "last-blade-2-and-safe-progress"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-12-11"
---

# Phase 09 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.
> Verified against the settled source and the actual acceptance campaign at
> `af8ad9be`.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Private schedule/BSV to actual frontend input callback | Both port mappings, ordered samples and bounded file consumption on the exact pinned build. | Private input masks and owned replay bytes |
| Owned stdin/replay/state files to frontend processes | Explicit command allowlist, isolated slot destinations, observed effects and exporter/importer lifecycle ownership. | Owned commands, private state and capture files |
| Raw captures/state/PCM to current acceptance/public report | Strict bounded private files, raw channel/source identity reopening and fixed non-sensitive public outcomes. | Private raw evidence and fixed public statuses |
| Historical state to current SRAM | Separate policy configs, differing proven bytes, independent historical/hybrid witnesses and protected progress roots. | Historical/current SRAM and state payloads |
| Private media/BIOS and local receipts to public source/CI | Rights inventory, public-content scan and excluded commercial media. | Public source and fixed reports only |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-09-01 | Tampering | ZIP structural metadata, names and digest selection | high | mitigate | Bounded whole-container validation, unique complete image selection and mutation/rejection controls (`09-01-SUMMARY.md`; `mvs_lb2_import_contract`, `mvs_import_mutation`). | closed |
| T-09-02 | Denial of service | Expansion, candidate work and owned allocations | high | mitigate | Fixed expansion/candidate/allocation ceilings and bounded failure diagnostics (`09-01-SUMMARY.md`; `mvs_media_contract`, `mvs_failure_diagnostics`). | closed |
| T-09-03 | Tampering | Board/sample ownership and profile dispatch | high | mitigate | Genuine LB2 profile admission, per-instance ownership and profile-specific caps (`09-01-SUMMARY.md`; `mvs_lb2_profile_contract`). | closed |
| T-09-04 | Information disclosure | Private manifest, process logs, callback PCM and captures | high | mitigate | Owner-only no-replace roots, bounded private outputs and fixed public statuses (`09-01-SUMMARY.md`, `09-05-SUMMARY.md`). | closed |
| T-09-05 | Spoofing | Actual route/audio acceptance | medium | mitigate | Actual pinned-frontend route/audio with strict receipt reopening; no source-only claim (`09-05-SUMMARY.md`; route 48.871 s, audio 140.210 s). | closed |
| T-09-06 | Tampering | State/profile/config/media envelopes | high | mitigate | Exact state header/section/media bounds and roundtrip controls (`09-02-SUMMARY.md`; `mvs_lb2_state_contract`). | closed |
| T-09-07 | Elevation of privilege | Nested CPU/Z80/YM pointers, sample callbacks and apply | high | mitigate | Per-instance ownership, callback isolation and state apply validation (`09-02-SUMMARY.md`; `sdk_state_isolation`). | closed |
| T-09-08 | Tampering | SRAM/receipt lineage and foreign GNSV | high | mitigate | Separate native GNSV receipt ownership, SRAM sidecar equality and foreign receipt rejection (`09-02-SUMMARY.md`). | closed |
| T-09-09 | Information disclosure | Cross-instance/global chip state | high | mitigate | No mutable cross-instance chip state; isolation regressions (`09-02-SUMMARY.md`; `mvs_lb2_isolation_contract`). | closed |
| T-09-10 | Spoofing | Old-snapshot and process witness evidence | medium | mitigate | Old-writer snapshot continuation and independent process witnesses (`09-02-SUMMARY.md`; `libretro_mvs_retention`). | closed |
| T-09-11 | Tampering | RASTATE/GNST and stale captures | high | mitigate | Bounded RASTATE/GNST parsing and fresh no-replace capture controls (`09-03-SUMMARY.md`; `libretro_lb2_fresh_process_contract`). | closed |
| T-09-12 | Spoofing | Fresh-process/output witness | high | mitigate | Exporter death before a distinct importer, independent reset-prefix and suffix witnesses (`09-05-SUMMARY.md`; continuation 151.039 s). | closed |
| T-09-13 | Information disclosure | Local logs/state/PCM/report paths | high | mitigate | Owner-only roots, bounded retention and fixed public outcomes (`09-03-SUMMARY.md`). | closed |
| T-09-14 | Tampering | SRAM policy and concurrent ownership | high | mitigate | Separate historical/preserve-current configs, differing proven SRAM and exclusive invocation roots (`09-05-SUMMARY.md`; policies 230.381 s). | closed |
| T-09-15 | Denial of service | Owned frontend children and capture streams | medium | mitigate | Fixed child/timeout ceilings, bounded streams and targeted cleanup (`09-03-SUMMARY.md`). | closed |
| T-09-16 | Information disclosure | Public docs/tests/receipts/CI | high | mitigate | Rights inventory/public-content scan, no private media in public CI (`09-04-SUMMARY.md`; `tests/workflow/test_public_content.py`). | closed |
| T-09-17 | Spoofing | Completion/current-source evidence | high | mitigate | Current-source identities, strict receipt validation and preserved failures (`09-04-SUMMARY.md`, `09-05-SUMMARY.md`). | closed |
| T-09-18 | Repudiation | Failed/older-source records and provenance | medium | mitigate | Failed/older evidence preserved and not relabeled; ancestry-bound rights rows (`09-04-SUMMARY.md`, `09-06-SUMMARY.md`). | closed |
| T-09-19 | Tampering | Shared CI/build and source inventory | high | mitigate | Isolated qualification build, pinned identities and source inventory checks (`09-04-SUMMARY.md`). | closed |
| T-09-24 | Spoofing | BSV delivery and compatibility evidence | high | mitigate | Installed-feature proof, both-port sampled callbacks and forbidden-host-call controls (`09-05-SUMMARY.md`; input compatibility 47.602 s). | closed |
| T-09-25 | Tampering | Stdin/replay-slot/state transport | high | mitigate | Explicit command allowlist, bounded input-only replay files and measured halt/load/start ordering (`09-05-SUMMARY.md`). | closed |
| T-09-26 | Tampering | Actual continuation and SRAM witnesses | high | mitigate | Neutral checkpoint, independent reset-prefix/hybrid witnesses, exact guest/video/PCM/time and autosave zero (`09-05-SUMMARY.md`). | closed |
| T-09-27 | Information disclosure | Private outputs, progress and source/rights closure | high | mitigate | Owner-only no-replace roots, fixed public statuses and current rights/public-content checks (`09-05-SUMMARY.md`). | closed |
| T-09-28 | Denial of service | Owned frontend/observation execution | medium | mitigate | Fixed child/timeout ceilings, bounded streams and serialized owned runs (`09-05-SUMMARY.md`). | closed |
| T-09-29 | Tampering | Unbuffered observation channel and restore boundary | high | mitigate | Flushed owned-logfile restore marker, pre-pause video boundary and ordinal binding (`09-06-SUMMARY.md`; `ContinuationRestoreBoundaryTests`). | closed |
| T-09-30 | Denial of service | Live wait and process lifecycle | medium | mitigate | Bounded waits, normal-death confirmation and targeted cleanup (`09-06-SUMMARY.md`). | closed |
| T-09-SC | Tampering | Packages and systemic controls | high | mitigate | No new dependencies or pin changes; licenses/rights, Phase 08 GUIHOLD and publication authority retained (`09-01..09-06` plans and summaries). | closed |

*Status: open · closed · open — below high threshold (non-blocking)*
*Severity: critical > high > medium > low — only open threats at or above workflow.security_block_on count toward threats_open*
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

---

## Accepted Risks Log

No accepted risks.

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-12-11 | 27 | 27 | 0 | gsd-secure-phase |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-12-11
