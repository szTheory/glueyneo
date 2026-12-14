---
phase: "11"
slug: "generic-mvs-media-admission-and-verified-manifests"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-12-14"
---

# Phase 11 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Untrusted ZIP bytes → host parser | All offsets, flags, names, extents and lengths are attacker controlled | Archive bytes |
| Host normalized bundle → native loader | The native loader copies validated region bytes and owns the machine image | Normalized GNMV v3 bundle |
| Private media → local receipt | Set labels and status may be recorded; paths, source hashes, member names and bytes must not escape | Private media metadata |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-11-01 | Tampering | `src/host/mvs_archive.c` ZIP parser | high | mitigate | Bounded central/local/extra/extent validation, ZIP64/encryption/descriptor refusal, 3,968-comparison ceiling, `mvs_import_fuzz_corpus`; failed imports write no output | closed |
| T-11-02 | Tampering | Selected manifest resolver | high | mitigate | Stable MSX, LB2, lresort, neobombe, lastblad order; any later complete set returns `ambiguous` with no output regardless of ZIP order; merged-archive test | closed |
| T-11-03 | Tampering | `src/instance.c` generic role-size admission | high | mitigate | `gn_mvs_region_size_valid` bounds program to `1..0x500000` even, samples to `1..0x1000000`, sprites to `1..0x3000000`, with exact BIOS/fixed/audio/zoom; 48 MiB per-region and 64 MiB total limits; loaded-machine preservation regression | closed |
| T-11-04 | Information disclosure | Private real-set verification | medium | mitigate | Path-free receipt under ignored `build/phase11/`; no absolute paths, source archive names or hashes, member names or private identifiers; verified with the receipt privacy check | closed |
| T-11-05 | Denial of service | Decompression and expansion | medium | mitigate | 96 MiB/128 MiB raw, 134 MiB expanded, 8 MiB per-entry, 64-entry and 3,968-comparison ceilings; no sweep harness or unbounded batch added | closed |
| T-11-SC | Tampering | Dependency linkage | high | mitigate | No package added; pinned zlib 1.3.2 source set and retained license; no package-manager install | closed |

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
| 2026-12-14 | 6 | 6 | 0 | Claude Code (orchestrator, ASVS L1 short-circuit) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-12-14
