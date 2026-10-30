---
phase: "04"
slug: native-playable-continuation
status: verified
threats_open: 0
asvs_level: 1
register_authored_at_plan_time: true
audited_head: 37743c0144b3c9430c1b79d9aec751b930b56327
runtime_evidence_revision: 37743c0144b3c9430c1b79d9aec751b930b56327
created: 2026-10-26
---

# Phase 04 — Security

Independent plan-register reconciliation: **29/29 closed**, including Plans 04-09 through 04-11. No risk acceptance. The original 20-threat audit and repairs remain below.

## Trust Boundaries

Caller bytes cross the native/nested decoder boundary; staged guest state crosses the no-fail live-commit boundary; fixture, process and local-scene evidence cross host and public-content boundaries. Core device/filesystem/network services remain excluded.

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|-----------|----------|-----------|----------|-------------|------------|--------|
| T-04-01 | Tampering | native state envelope | high | mitigate | Checked exact lengths/required sections and private staging before commit; 04-01-01. | closed |
| T-04-02 | Spoofing | media and behavior identity | high | mitigate | Canonical role-labelled SHA-256 with KAT and independent semantic IDs; 04-01-01/02. | closed |
| T-04-03 | Information disclosure | capture buffers and diagnostics | high | mitigate | Named fixed-width fields, zero reserved bytes, bounded numeric diagnostics and no partial output; 04-01-01/02. | closed |
| T-04-SC | Tampering | dependency source/installation | high | mitigate | No package-manager installs planned. Retain pinned licenses/notices and source checks; any new install requires research legitimacy audit and blocking human review for ASSUMED/SUS packages before installation. | closed |
| T-04-04 | Tampering | Z80 decoder state | high | mitigate | Source-derived admissible state/relationship validator before candidate apply; 04-02-01. | closed |
| T-04-05 | Denial of service | Z80 staging | high | mitigate | Trusted fixed schema size, bounded decode and injected calloc cleanup; 04-02-02. | closed |
| T-04-06 | Tampering | YM traversal and lookup fields | high | mitigate | Checked big-endian scalar reader, enum/range/relationship validation and exact consumed size before staged execution; 04-03-01. | closed |
| T-04-07 | Denial of service | C++ allocation/exception boundary | high | mitigate | Trusted bounded vector sizes, all-path failure injection and C-boundary exception mapping; 04-03-02. | closed |
| T-04-08 | Tampering | whole-machine commit and ownership | high | mitigate | Stage complete graph then no-fail commit into retained backup-RAM allocation; witness/address assertions; 04-04-01. | closed |
| T-04-09 | Spoofing | normalized MVS identity | high | mitigate | Hash effective role-labelled transformed media and configuration once at load; precommit mismatch tests; 04-04-02. | closed |
| T-04-10 | Information disclosure | host bindings in state | high | mitigate | Explicit field encoding excludes caller sinks, pointers and host ownership; independently rebind destination callbacks; 04-04-01. | closed |
| T-04-11 | Tampering | continuation oracle | high | mitigate | Independent uninterrupted witnesses and assertion-specific omission controls distinguish real future effects; 04-05-01. | closed |
| T-04-12 | Information disclosure | concurrent instance boundaries | high | mitigate | Distinct media/owners, disjoint caller buffers and separate per-instance witnesses; 04-05-02. | closed |
| T-04-13 | Tampering | nested hostile payload | high | mitigate | Coherent envelope mutations target actual Z80/YM semantics, with reached-validator counters and negative controls; 04-06-01. | closed |
| T-04-14 | Denial of service | import resource limits and OOM | high | mitigate | Trusted fixed-schema caps, bounded work, all-site C/C++ failpoints and partial cleanup; 04-06-02. | closed |
| T-04-15 | Information disclosure | restore failure details | medium | mitigate | Numeric bounded diagnostics, synthetic recipes only and no private bytes in logs; 04-06-01. | closed |
| T-04-16 | Tampering | exchange test provenance | medium | mitigate | Require distinct real executable/configuration identities, terminated exporter and full future observations; 04-07-01/02. | closed |
| T-04-17 | Information disclosure | host subprocess artifacts | medium | mitigate | Public fixtures only, bounded temporary host files and sanitized provenance, no payload dumping; 04-07-01. | closed |
| T-04-18 | Information disclosure | private MVS files/results | high | mitigate | Explicit local-only media/output configuration, redacted failure summaries and public self-test; 04-08-02. | closed |
| T-04-19 | Tampering | CI evidence omission | high | mitigate | Exact required test-name/assertion set, fail-safe classification and no-tests failure; 04-08-01. | closed |

| T-04-20 | Tampering | MVS sound/YM IRQ relation | medium | mitigate | Pre-rebind gn_state_mvs_ym_irq_relation_valid; state.sound.ym-irq-mismatch recipe and persistent ym-irq-relation control. | closed |
| T-04-21 | Denial of service | wrapper/chip timer relation | medium | mitigate | check_wrapper_chip_relation requires running/active equality and source-derived deadline windows; three hostile recipes, boundaries and timer control. | closed |
| T-04-22 | Elevation of privilege | YM validation-bypass hook | high | mitigate | Matching test-only guards; std::exchange consumes flag before allocation; single-use/OOM admission regression and production nm gate. | closed |
| T-04-23 | Denial of service | genuine-capture false rejection | medium | mitigate | Current registered continuation/isolation/process/exchange suite passes; private scene remains conditional and latest attempt blocked, not passed. | closed |
| T-04-24 | Tampering | ymfm accessor patch provenance | medium | mitigate | Read-only accessors, dated NOTICE, pinned byte/license checks and current rights inventory/revision gates. | closed |
| T-04-25 | Denial of service | wrapper busy deadline | medium | mitigate | Overflow-safe 192-cycle source-derived window; busy-end-beyond-window recipe, boundary cases and busy control. | closed |
| T-04-26 | Elevation of privilege | relation-bypass hooks | high | mitigate | Test-guarded instance/thread-local fields consumed once at entry; production archive has zero bypass symbols. | closed |
| T-04-27 | Repudiation | relation-enforcement documentation | low | mitigate | Five-row symbol/recipe/native-contract map checked against source and executed hostile output; explicit non-enforcement statements retained. | closed |
| T-04-28 | Information disclosure | RED records, notices and docs | low | mitigate | Current source-only public-content and rights scans cover added records; full-history limitation stays separate. | closed |

## Initial Blocking Findings

### T-04-01 — Reject alias before writing detail

`gn_state_restore_v1` initializes detail before checking overlap with input. A memory-only public-call probe supplied an aligned sentinel as both input and detail: return `INVALID_ARGUMENT`, but 20 caller bytes changed. Move overlap rejection ahead of every detail write, with an untouched-buffer regression. See `src/instance.c:4165` and `docs/native-state.md` alias contract.

### T-04-06 — Validate held SSG sample ranges

The GYM1 resampler traversal accepts arbitrary signed held samples. The public-fixture probe set sample index (relative offset 917) to 1 and held lanes (921/925/929) to `INT32_MAX`; restore returned `OK`. MAX-fidelity odd-index resampling consumes those lanes before refresh; the signed sum and multiply in `write_to_output` can overflow. Add source-derived held-sample bounds and a coherent nested regression under UBSan. Held FM board mixing was inspected and widens to int64; no additional FM defect was established.

## Repairs and Re-audit (2026-10-26)

- **T-04-01, closed by `9bb65a33`.** `gn_state_restore_v1` now rejects input/detail overlap before the first detail write (`src/instance.c` around line 4166). The regression `sdk.state-identity.restore-input-detail-alias-*` passes one valid state buffer as both input and detail, then requires byte-for-byte equality. It failed on the pre-fix source. An independent probe confirmed partial and one-byte overlaps are rejected with detail untouched.
- **T-04-06, closed by `7bff1e76`.** `ssg_resampler::save_restore` requires each held lane in `0..16382`, the full range of `ssg_engine::output()`'s amplitude table. That table is the only writer of `m_last`; an SSG override selects the no-op resampler. The re-audit computed worst-case MixTo1 sums of 884,628 (2:9) and 98,292 (2:1), and found that the wrapped `uint32_t` sample index only selects phase. The nested recipe `state.ym.ssg-held-range` and the per-lane boundary checks (16382 accepted; 16383 and `0xffffffff` rejected) failed without the bound.
- **Verification.** `tools/verify_sdk.py --suite state` passed (13 named tests, 2403 assertions) and `--suite sanitizer` passed. Admission, identity, YM and hostile tests passed under ASan/UBSan on Darwin arm64 / AppleClang.
- **Non-blocking observations.** (1) A wrapping input range such as `length = SIZE_MAX` returns `INVALID_ARGUMENT` through detail, whereas capture rejects an invalid range without writing. Such a range is outside the documented valid-pointer contract and is not an alias defect. (2) No execution test restores a state with every lane at 16382 and runs it forward under UBSan; only the arithmetic bound covers that case.

## Closed Mitigation Evidence

The independent auditor matched framing and semantic identity to `src/instance.c`; Z80 decoder/staging to `src/chips/z80_candidate.c`; C++ exception/fixed-graph cleanup to `src/chips/ym2610_candidate.cpp`; retained-address commit/rebind to `src/instance.c` and `src/mvs/mvs_bus.c`; future-output/isolation controls to `tests/sdk/test_state.c` and `state_controls.py`; hostile/OOM/resource proofs to `tests/fuzz/state_mutation.c`, `state_oom.c`, `verify_state_controls.py` and `04-06-BOUNDS.md`; process/build identity to `test_state_exchange.py`; local privacy to `tools/mvs/qualify_local_state.py`; and exact-name CI evidence to `tools/verify_sdk.py` and `.github/workflows/ci.yml`. These matches close only the declared mitigations, not an exhaustive hardware or input-validity claim.

Fresh direct continuation (20 assertions), identity (164 assertions), isolation, Z80 source and nine-file YM source checks passed during audit. Those checks did not cover the two findings. The overflow acceptance and source path were reproduced; the exact malformed-vector UBSan execution remains part of the required repair.

## Accepted Risks Log

No accepted risks.

## Security Audit Trail

| Audit Date | Threats Total | Closed | Open | Run By |
|------------|---------------|--------|------|--------|
| 2026-10-26 | 20 | 18 | 2 | Independent gsd-security-auditor |
| 2026-10-26 | 20 | 20 | 0 | Independent gsd-security-auditor re-audit of 9bb65a33 / 7bff1e76 |

## Limits

Object/work bounds are limited to the documented fixed-profile staging envelope, excluding allocator metadata, compiler frames and RSS. Prior private-scene and sanitizer results were reviewed as recorded evidence, not newly qualified. The separate full-history content scan remains incomplete at its unchanged 512 MiB cap. This report is not web-ASVS compliance or a publication authorization.

## Sign-Off

- [x] All 29 unique plan-authored threats have a disposition.
- [x] No risk acceptance was inferred.
- [x] `threats_open: 0` confirmed.
- [x] `status: verified` set.

## Current Reconciliation — 2026-10-30

Independent `gsd-security-auditor` inspected current source at
`37743c0144b3c9430c1b79d9aec751b930b56327` against all plan-authored
threats (T-04-01 through T-04-28 plus the shared T-04-SC). All 29 declared
mitigations exist; no accepted risks or transfers. L1 register verification,
not an exhaustive new vulnerability scan or web-ASVS qualification.

Current execution evidence reused from this run: 13 state CTests / 2,580
assertions; hostile matrix and controls 48 cases / 1,046 assertions; YM
admission and minimizer 1/1 each; rights/source checks; zero production
bypass symbols; five relation-map rows with no missing mapping. The audit
freshly inspected source and did not duplicate those test campaigns.
Full CTest and sanitizer results remain historical. The latest private
selected-scene attempt remains blocked; no private-run pass is inferred.

## Security Audit 2026-10-30

| Metric | Count |
|---|---|
| Threats found | 29 |
| Closed | 29 |
| Open | 0 |

## Repair security reconciliation — 2026-10-30

The focused independent repair review at `cea9fd6c` verifies the timer LIMIT
latch is fail-stop until reset and cannot be captured as valid continuation.
The added boundary regression strengthens T-04-23 without weakening any
import validation. The report denominator repair requires exactly the named
expected failure and matching emitted case/assertion counts, strengthening
T-04-13/19. Current integrated state evidence is 13 CTests / 2,619 assertions;
hostile controls are 48 cases / 1,085 assertions. The first sanitizer attempt
was refused by its source-identity guard and is not a sanitizer pass. All 29
planned threat mitigations remain closed; no new risk acceptance.

## Stable-source sanitizer result — 2026-10-30

`python3 tools/verify_sdk.py --suite sanitizer` returned exit 0 and an SDK_VERIFY
pass at source `cee23b84b828840857235c0ee051651668c3d9c1`, in 164.47 seconds.
ASan+UBSan passed 13 tests, TSan passed three, and all eight installed consumer
cases passed; two additional native-audio call checks passed. The aggregate
records 26 lane executions / 580,059 assertions, no failed or unsupported
sanitizer lanes. This supersedes the refused changing-identity attempt without
discarding it. The local display wrapper then tried to read an output file
that this CLI writes only for lane receipts/failures, and raised FileNotFoundError;
that postprocessing error is separate from the underlying successful command.
The preserved SDK_VERIFY stdout was parsed and checked directly; its local
summary is `build/phase04-resumption/sanitizer-stable-summary.json`. No test
rerun or acceptance relaxation was used to repair the display error.
