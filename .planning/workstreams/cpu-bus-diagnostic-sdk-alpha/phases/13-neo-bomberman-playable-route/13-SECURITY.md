---
phase: "13"
slug: "neo-bomberman-playable-route"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-12-15"
---

# Phase 13 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| host session → foreground frontend | The unlocked macOS session grants foreground input and capture authority | Host input/capture authority |
| untrusted guest media → frontend | Private Neo Bomberman media drives the emulated guest | Private game/BIOS bytes (ignored, never committed) |
| untrusted PNG/WAV → predicates | Captured images and audio cross into bounded parsers | Private capture bytes |
| private evidence → ignored output | Private media, captures and receipts stay out of Git | Hashes and counters only in receipts |
| frontend process set → host | A stacked or unowned RetroArch instance can interfere with the run | Process ownership/PID set |
| replay schedule/BSV → core | Untrusted schedule masks drive the deterministic replay | Bounded integer masks |
| CPU opcode → owned CPU state | `ORI.L` and `OR.W` decode guest bytes | Guest instruction bytes |
| rights manifest → release gate | Rebound source identities authorize public publication | SHA-256, byte counts, ancestor revisions |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-13-01 | Tampering | `experiments/owned_cpu/cpu.c` ORI.L #imm,Dn semantics | high | mitigate | All-destination flag/operand/timing tests (51/51 owned CPU), An-direct/PC-relative fail-closed neighbors, corrected 16-clock timing | closed |
| T-13-02 | Denial of Service | native route guest execution | medium | mitigate | Fixed 3600-frame cap and bounded `coin@1,start@600` script; no cap increase | closed |
| T-13-03 | Tampering / Denial of Service | `tools/mvs/qualify_local_neobomberman.py` manifest and schedule parsing | high | mitigate | Bounded sizes, regular-file/symlink checks, fail-closed `_require`, 61 driver unit tests | closed |
| T-13-04 | Information Disclosure | path-free plan and receipt output | high | mitigate | Receipts carry hashes only; verify rejects absolute paths and private names | closed |
| T-13-05 | Denial of Service | stale or crashing Release core | medium | mitigate | Observation and plain Release cores rebuilt from HEAD; short and full replays pass | closed |
| T-13-06 | Tampering | stacked or unowned RetroArch process | high | mitigate | `refuse_stacked_launch` preflight, owned PID/process group, `reap_frontend`/`kill_launched_group`, post-run empty-set check | closed |
| T-13-07 | Denial of Service | unbounded frontend or guest execution | high | mitigate | `--max-frames=8192`, `active_frames=1800`, 120 s wall-clock deadline, process-group cleanup | closed |
| T-13-08 | Information Disclosure | private media, captures and receipts | high | mitigate | Ignored `build/phase13/` and `local/qualification/`; path-free receipts; no media bytes in output | closed |
| T-13-09 | Tampering / Denial of Service | untrusted PNG and WAV parsing | medium | mitigate | Bounded `decode_png`, `parse_frontend_audio_capture` and fail-closed evidence predicates | closed |
| T-13-10 | Tampering | `parse_first_fault_line` and `record_replay_fault` | medium | mitigate | Bounded marker/field parsing, fail-closed rejection of malformed or missing fields, unit regressions | closed |
| T-13-11 | Information Disclosure | replay receipt and path-free summary | high | mitigate | Hashes only; verify rejects absolute paths and private media names | closed |
| T-13-12 | Tampering | rights inventory and fixture identity rebind | medium | mitigate | Committed blob SHA-256, byte counts and ancestor revisions; `validate_repository_inventory` and `fixture_source_identity_errors` pass | closed |
| T-13-SC | Tampering | npm/pip/cargo installs | high | mitigate | No new packages; no lockfile or package-manifest changes in the phase diff | closed |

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
| 2026-12-15 | 13 | 13 | 0 | Claude Code security gate (ASVS L1, plan-time register) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-12-15
