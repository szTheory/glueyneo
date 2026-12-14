---
phase: "12"
slug: "last-resort-playable-route"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-12-14"
---

# Phase 12 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| host session → foreground frontend | The unlocked macOS session grants foreground input and capture authority | Host input/capture authority |
| untrusted guest media → frontend | Private Last Resort media drives the emulated guest | Private game/BIOS bytes (ignored, never committed) |
| untrusted PNG/WAV → predicates | Captured images and audio cross into bounded parsers | Private capture bytes |
| private evidence → ignored output | Private media, captures and receipts stay out of Git | Hashes and counters only in receipts |
| frontend process set → host | A stacked or unowned RetroArch instance can interfere with the run | Process ownership/PID set |
| replay schedule/BSV → core | Untrusted schedule masks drive the deterministic replay | Bounded integer masks |
| CPU opcode → owned CPU state | `CMP.W/L An,Dn` decodes guest bytes | Guest instruction bytes |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-12-01 | Tampering | `experiments/owned_cpu/cpu.c` CMP.W/L An,Dn semantics | high | mitigate | Exhaustive 64-pair flag/operand/timing tests; An-direct byte forms remain unadmitted; owned CPU CTest passes | closed |
| T-12-02 | Denial of Service | native route guest execution | medium | mitigate | Fixed 3600-frame cap (`MAX_ACTIVE_FRAMES`) and bounded `coin@1,start@600` script; no cap increase | closed |
| T-12-03 | Tampering / Denial of Service | `tools/mvs/replay_route.py` and driver BSV/schedule parsing | high | mitigate | `MAX_SCHEDULE_FRAMES`/`MAX_BSV_BYTES`, `_require` fail-closed, and the review-fixed lstat/regular/size-bound schedule read | closed |
| T-12-04 | Information Disclosure | path-free replay and plan receipts | high | mitigate | Receipts carry hashes/counters only; the summary check rejects absolute paths and private names | closed |
| T-12-05 | Denial of Service | stale or crashing Release core | medium | mitigate | Observation core rebuilt from HEAD; short replay and actual-run exit checks | closed |
| T-12-06 | Tampering | stacked or unowned RetroArch process | high | mitigate | `refuse_stacked_launch` preflight, owned PID/process group, `reap_frontend`/`kill_launched_group`, post-run empty-set check | closed |
| T-12-07 | Denial of Service | unbounded frontend or guest execution | high | mitigate | `--max-frames=8192`, `active_frames=1800`, 120 s wall-clock deadline, process-group cleanup | closed |
| T-12-08 | Information Disclosure | private media, captures and receipts | high | mitigate | Ignored `build/phase12/` and `local/qualification/`; path-free receipts; no media bytes in output | closed |
| T-12-09 | Tampering / Denial of Service | untrusted PNG and WAV parsing | medium | mitigate | Bounded `decode_png`, `parse_frontend_audio_capture` and fail-closed evidence predicates; decoded channel count validated | closed |
| T-12-SC | Tampering | npm/pip/cargo installs | high | mitigate | No new packages; no lockfile or package-manifest changes in the phase diff | closed |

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
| 2026-12-14 | 10 | 10 | 0 | Claude Code security gate (ASVS L1, plan-time register) |

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-12-14
