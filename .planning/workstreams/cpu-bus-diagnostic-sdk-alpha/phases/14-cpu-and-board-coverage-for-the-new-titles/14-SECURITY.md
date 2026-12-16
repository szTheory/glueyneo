---
phase: "14"
slug: "cpu-and-board-coverage-for-the-new-titles"
status: verified
threats_open: 0
asvs_level: 1
created: "2026-12-15"
---

# Phase 14 — Security

> Per-phase security contract: threat register, accepted risks, and audit trail.

---

## Trust Boundaries

| Boundary | Description | Data Crossing |
|----------|-------------|---------------|
| Guest opcode/extension bytes → owned CPU | The guest supplies every opcode, extension word and address; the owned CPU must decode exactly, bound every EA, and fail closed on unadmitted forms | Untrusted guest bytes and addresses |
| Native qualifier → first-fault ledger | `mvs_qualify` JSON receipts become ledger sites; fields must be bounded, typed and path-free | Private receipt fields (PC/opcode/component/stage) |
| Private media/receipts → tracked repository | Commercial bundles, captures and receipts stay under ignored paths; only path-free summaries and tracked source enter Git | Private media and evidence |
| Fixture/rights manifests → build | Committed-blob digests, byte counts and ancestor revisions gate the public source inventory | Committed source identities |

---

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-14-01 | Tampering | `experiments/owned_cpu/cpu.c` `0x33FB` decode/execute | high | mitigate | Exact `opcode == 0x33FB`, brief-extension guard, resolver bounds, odd-EA vector 3 before/after read, positive/neighbor/boundary CTests | closed |
| T-14-02 | Elevation of privilege | unadmitted MOVE source/destination encodings | high | mitigate | Neighbor tests assert `OWNED_CPU_UNSUPPORTED_OPCODE` with zero cycles, instructions and writes; `is_data_alterable_memory_ea` not widened | closed |
| T-14-03 | Tampering | cycle/counter accounting | high | mitigate | `preflight_event` before architectural mutation; counter-overflow atomicity tests | closed |
| T-14-04 | Tampering | extension-fetch fault | medium | mitigate | Extension failure is terminal with `fault_pc`/`instruction_register` preserved; no partial write; fault-context tests | closed |
| T-14-05 | Tampering | new C code memory safety | high | mitigate | `owned-asan-ubsan` preset, `owned-safety` CTests; new code indexes only masked 3-bit fields | closed |
| T-14-11 | Tampering | further CPU forms: `EORI.L #imm,Dn`, `CMP.B (d8,PC,Xn),Dn` | high | mitigate | Exact predicates (`0xFFF8 == 0x0A80`, `0xF1FF == 0xB03B`), resolver bounds, positive/neighbor/boundary tests | closed |
| T-14-12 | Elevation of privilege | unadmitted neighboring encodings | high | mitigate | Neighbor tests assert `OWNED_CPU_UNSUPPORTED_OPCODE` with zero side effects; EORI.L neighbor test asserts unsupported + zero writes (dispatch rejects before mutation) | closed |
| T-14-13 | Tampering | new C code memory safety | high | mitigate | Same evidence as T-14-05 | closed |
| T-14-14 | Denial of service | bounded discovery loop | high | mitigate | Declared four-form/eight-run/300-second caps; `MAX_ACTIVE_FRAMES = 3600`; no cap increase | closed |
| T-14-15 | Tampering | first-fault ledger and dispositions | high | mitigate | Bounded JSON reads, exact schema, single-site match, path-free validation, receipt digests; residual info items IN-02/03/04/06 recorded in the review disposition | closed |
| T-14-06 | Denial of service | native control and final runs | high | mitigate | Fixed 3600-frame cap, `timeout 300` per run; receipts show 3600/3600 | closed |
| T-14-07 | Information disclosure | receipts and coverage summary | high | mitigate | Path-free assertions; no media names, bytes or absolute paths; evidence under ignored `build/phase14/` | closed |
| T-14-08 | Tampering | final fault-to-ledger match | high | mitigate | Final receipt is clean (3600 frames, no event); ledger closed 3/3 fixed; selector match logic tested | closed |
| T-14-09 | Tampering | fixture and rights identities | high | mitigate | `validate_repository_inventory()` passes (126 items); `fixture_source_identity_errors(..., "HEAD")` returns `[]`; no waiver | closed |
| T-14-16 | Information disclosure | tracked files and private receipts | high | mitigate | Path-free scan of tracked phase files and `build/phase14/*.json` passes at HEAD after the synthetic user-root literals were replaced (`36cb89ea`) and the test row rebound (`f0d3b7cb`); no tracked media binary | closed |
| T-14-10 | Denial of service | leftover task-owned processes and scratch | medium | mitigate | `pgrep -x mvs_qualify` empty; evidence preserved under ignored `build/phase14/`; only regenerable scratch removed | closed |
| T-14-SC | Tampering | npm/pip/cargo installs | high | mitigate | No packages added; only the existing C17/CMake toolchain and vendored Unity | closed |

*Status: open · closed · open — below high threshold (non-blocking)*
*Severity: critical > high > medium > low — only open threats at or above `workflow.security_block_on` count toward threats_open*
*Disposition: mitigate (implementation required) · accept (documented risk) · transfer (third-party)*

---

## Accepted Risks Log

No accepted risks.

---

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-12-15 | 17 | 17 | 0 | gsd-security-auditor (ASVS L1) |

**Follow-up during the audit:** T-14-16 was initially open because the WR-01 review fix had added synthetic `/Users/...` negative-case literals to `tests/mvs/test_qualify_local_lastblad.py`, which tripped the phase's own path-free scan. The literals were replaced with a non-matching absolute path that still exercises the leading-`/` refusal (`36cb89ea`), the test row was rebound (`f0d3b7cb`), and the path-free scan, driver suite (29 tests) and both rights gates pass. No implementation behavior changed.

---

## Sign-Off

- [x] All threats have a disposition (mitigate / accept / transfer)
- [x] Accepted risks documented in Accepted Risks Log
- [x] `threats_open: 0` confirmed
- [x] `status: verified` set in frontmatter

**Approval:** verified 2026-12-15
