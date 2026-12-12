---
phase: "10"
slug: "downloaded-player-proof-and-libfuturo-handoff"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-12-12"
---

# Phase 10 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| GitHub release -> local download | Public release assets cross into the verification host | Public archives, core/info binaries, digests |
| Player archive -> filesystem | Untrusted archive members are extracted into a temporary tree | Archive member paths and bytes |
| Downloaded dylib -> RetroArch | A published binary is loaded by the pinned frontend | macOS arm64 dylib, core info |
| Verification host -> public report | Private and host-local data must not enter tracked files | Receipt hashes, non-sensitive identities |
| `gh` token -> GitHub release | A repository-scoped credential can publish assets | Release assets and `SHA256SUMS` |
| Ignored private evidence -> tracked report | Commercial identities are reduced to hashes | Receipt SHA-256s, non-sensitive fields |
| Pinned external interface -> handoff doc | A stale or misread contract would misdirect the consumer | `libfuturo` header and symbol names |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-10-01 | Tampering | Published player assets | high | mitigate | `SHA256SUMS` exact-set, anonymous HTTPS download, `verify_player_bundle` exact member/core/info hashes, installed-catalog re-hash | closed |
| T-10-02 | Tampering | Player archive extraction | high | mitigate | `release_manifest.validate_members` / `safe_extract`: regular files only, reject links/duplicates/traversal/oversize | closed |
| T-10-03 | Information Disclosure | Tracked docs and receipts | high | mitigate | Receipt privacy scan; only SHA-256s and non-sensitive identities tracked; captures/paths stay ignored | closed |
| T-10-04 | Elevation of Privilege | Release publication | high | mitigate | Repository-scoped `gh` auth; staged draft, asset + `SHA256SUMS` verification, then publish; no secrets printed | closed |
| T-10-05 | Spoofing | Unsigned dylib | medium | accept | Unsigned/not-notarized status documented; CLI download; no notarization claim | closed (accepted) |
| T-10-06 | Denial of Service | Archive, fixture and frontend runs | medium | mitigate | Archive/member bounds; `--max-frames` 1..8192; `--timeout` <= 120 s; at most two bounded sound launches; owned process-group cleanup | closed |
| T-10-07 | Information Disclosure | `10-DEL08-REPORT.md` | high | mitigate | Only receipt SHA-256s and the non-sensitive subset; full identities in the ignored binding manifest; report regression rejects private paths/captures | closed |
| T-10-08 | Repudiation | Receipt binding | medium | mitigate | Exact receipt SHA-256s; `ce73ed6d` settled source vs `af8ad9be` earlier provenance, enforced by the report test | closed |
| T-10-09 | Tampering | Retained private evidence | medium | mitigate | Fresh rebound copies under `local/qualification/phase09/phase10-copies-*`; only path-derived fields rewritten; retained dirs never used as `--output-dir`; failures preserved | closed |
| T-10-10 | Information Disclosure | `docs/libfuturo-handoff.md` and `10-PHASE-REPORT.md` | high | mitigate | Only `libfuturo@3986194f:<path>`; contract test rejects URL/SSH forms and scans with `private_paths.scan_public`; both reports scanned | closed |
| T-10-11 | Tampering | Handoff interface mapping | high | mitigate | Full revision pin; contract test requires 12 `lf_*` symbols, 8 extension labels, cadence/size constants, both SRAM modes and the GNSV receipt/ack lifecycle | closed |
| T-10-12 | Tampering | Rights and provenance rows | medium | mitigate | Rows refreshed against the introducing commit, including `tools/public_content.py` and the inventory outer row; gates run on the committed tree | closed |
| T-10-13 | Tampering | Existing `v0.4.0-player.1` Linux assets | medium | mitigate | Verify that release's `SHA256SUMS`, archive manifest and member digests; distinct tag; no runtime loader; `runtime_claim: none` | closed |
| T-10-SC | Tampering | Package installs | high | mitigate | No new packages; existing pinned Python/CMake/CTest/RetroArch tools only | closed |

*Status: open · closed · open — below high threshold (non-blocking)*
*Severity: critical > high > medium > low — only open threats at or above `workflow.security_block_on` count toward `threats_open`*
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

---

## Accepted Risks Log

| Risk ID | Threat Ref | Rationale | Accepted By | Date |
|---------|------------|-----------|-------------|------|
| AR-10-01 | T-10-05 | The macOS player dylib is unsigned and not notarized. The proof downloads it over HTTPS from the project's own release, verifies `SHA256SUMS`, and loads it in the locally qualified RetroArch. No notarization or Gatekeeper claim is made; users may need to clear quarantine manually. | Project owner (context decision D-01) | 2026-12-12 |

*Accepted risks do not resurface in future audit runs.*

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-12-12 | 14 | 14 | 0 | gsd-security-auditor (ASVS L1) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-12-12
