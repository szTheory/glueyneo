---
phase: 06-retroarch-continuation-and-save-policies
verified: 2026-10-28T01:25:28Z
status: passed
score: 27/27 must-haves verified
covered_files:
  - ".github/workflows/ci.yml"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-01-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-01-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-02-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-02-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-03-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-03-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-04-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-04-SUMMARY.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-05-PLAN.md"
  - ".planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-05-SUMMARY.md"
  - "CMakeLists.txt"
  - "docs/first-playable-build.md"
  - "docs/frontend-continuation.md"
  - "docs/native-save.md"
  - "docs/native-state.md"
  - "docs/testing.md"
  - "experiments/owned_cpu/source-manifest.json"
  - "src/instance.c"
  - "src/libretro/libretro_core.c"
  - "src/sdk_private.h"
  - "tests/fixture/rights-manifest.json"
  - "tests/libretro/callback_harness.c"
  - "tests/libretro/frontend_observer_test.py"
  - "tests/libretro/retroarch_smoke.py"
  - "tests/libretro/state_safety.c"
  - "tests/libretro/test_frontend_registration.py"
  - "tests/libretro/test_frontend_replay.py"
  - "tests/libretro/test_retroarch_smoke.py"
  - "tests/sdk/state_process.c"
  - "tools/mvs/frontend_replay.py"
  - "tools/verify_sdk.py"
covered_digest: "v3:sha256:442188ad2f14d450335302e3dc68350b5326752f1d5a16b68afc62623aa5cce5"
behavior_unverified: 0
overrides_applied: 0
decision_coverage:
  honored: 16
  total: 16
  not_honored: []
---

# Phase 06: RetroArch Continuation and Save Policies Verification Report

**Phase Goal:** Users of the pinned actual RetroArch configuration can resume the bounded playable machine and retain backup RAM with explicit, independently tested frontend SRAM policies.
**Verified:** 2026-10-28T01:25:28Z
**Status:** passed
**Re-verification:** No — initial verification
**Source revision:** `318e314a`

## Goal Achievement

The four roadmap truths and all 23 additional PLAN `must_haves.truths` were checked against implementation, wiring, and behavior evidence. Behavior-dependent claims have passing automated evidence. The supported frontend observation is limited to the pinned RetroArch 1.22.2 source revision `69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576` on the measured macOS arm64 host.

| # | Truth | Status | Evidence |
|---|---|---|---|
| SC-1 | Actual pinned RetroArch state load resumes the bounded MVS machine at completed callback boundaries, with fixed loaded-content size and checked API buffers. | ✓ VERIFIED | Retained actual `public-state` route saves A/B, restores A from RASTATE `MEM`, and matches four observed future inputs, frame outputs, exact core PCM and cycles against a fresh native witness. Current frontend suite passes the adapter buffer/lifecycle contracts. |
| SC-2 | Backup RAM remains the same native allocation through accepted/rejected loads and external writes, and frontend writeback survives restart into guest reads. | ✓ VERIFIED | Callback alias P/Q and rejection/lifetime tests pass; actual historical/hybrid writeback and separate periodic-save routes each have fresh-process guest-read evidence. |
| SC-3 | Historical SRAM and preserve-current SRAM behave as distinct policies; later disk writes and unsupported durability/concurrency claims are labeled separately. | ✓ VERIFIED | Actual A/B load/undo routes distinguish historical A from preserve-current hybrid B. Periodic save uses a separate route; mixed autosave/restore/undo is rejected by tests. Contracts disclaim ACK, crash atomicity and threaded overlap safety. |
| SC-4 | GNST and RASTATE, raw SRAM and GNSV, emitted callbacks and device queues, tested frontend identity, and public/private evidence scopes remain distinct. | ✓ VERIFIED | Bounded RASTATE parser and mutation tests, callback observer comparisons, current docs/provenance tests, and private report sanitization enforce these distinctions. Private data and paths are omitted here and remain outside Git/public CI. |
| P01-T1 | Supported MVS GNST state delegates to native staged restore; unsupported GNFX remains false/zero. | ✓ VERIFIED | `libretro_core.c` delegates capture/restore to `gn_state_capture_v1` / `gn_state_restore_v1`; callback tests exercise MVS and GNFX paths. |
| P01-T2 | Loaded-content capacity stays fixed through run, reset, restore and capture-blocking faults until unload; state operations have no guest or callback side effects. | ✓ VERIFIED | Cached capacity is set after successful load and cleared on unload; callback lifecycle, capacity and side-effect assertions pass. Fault/recovery assertions pass in `state_safety.c`. |
| P01-T3 | SAVE_RAM exposes the existing 65,536-byte native allocation; external writes reach guest reads and capture without a public mutable API or ACK. | ✓ VERIFIED | `gn_private_mvs_save_ram_view` returns the loaded image-owned allocation; P/Q copy/capture/restore and guest-read assertions pass. Export checks and docs enforce the private/no-ACK boundary. |
| P01-T4 | Repeated capture at one boundary is idempotent; repeated restore and identical future inputs reproduce guest effects and output. | ✓ VERIFIED | `callback_harness.c` compares repeated captures and restored continuation against an independently loaded native witness. |
| P01-T5 | SAVE_RAM pointer and extent remain stable across repeated queries and quiescent same-value frontend copy; no durability claim follows. | ✓ VERIFIED | Registered callback tests assert pointer/size stability and guest visibility; docs and route tests distinguish memory visibility from persistence. |
| P02-T1 | Malformed, nested-invalid, incompatible and OOM restores preserve live effects, output, cycles and SRAM. | ✓ VERIFIED | `state_safety.c` tests rejected nested payloads and reached allocation failures, then compares future behavior with an uninterrupted witness; current frontend CTests pass. |
| P02-T2 | The retained pointer/extent survives reset, accepted/rejected restore and policy/undo copies until quiescent teardown. | ✓ VERIFIED | Registered retention and restore tests keep and recheck the original address, extent and guest-visible bytes across these paths. |
| P02-T3 | A capture-blocking fault does not change cached capacity; reset restores capture eligibility without replacing SRAM. | ✓ VERIFIED | Named fault/recovery assertions verify capacity, pointer and capture state before and after reset. |
| P02-T4 | Native calls use the single-caller contract; independent instances and adapter processes do not contaminate one another. | ✓ VERIFIED | State safety and process-isolation tests exercise separate instances/processes. Documentation does not claim reentrancy for one adapter instance. |
| P02-T5 | External writes occur at quiescent seams; retained-pointer evidence does not imply threaded autosave/restore safety. | ✓ VERIFIED | Tests exercise only quiescent writes; operation-matrix checks and docs reject/withhold mixed threaded autosave/restore guarantees. |
| P03-T1 | Actual RetroArch 1.22.2 source, executable/core/media/config are bound and run only after safe preflight. | ✓ VERIFIED | Actual route records bind the tested pin and artifact/config identities; smoke preflight and failure mutations are included in the required frontend suite. |
| P03-T2 | Actual saved RASTATE `MEM` is restored by a fresh native witness and matches future observed inputs, frames, exact PCM and cycles. | ✓ VERIFIED | Actual `public-state` transaction and `sdk_state_process` witness match the four post-load samples; retained reports are bound to current witness replay. |
| P03-T3 | Continuation alignment uses guest completed-call input/output, excluding displayed frames, device queues and replay cursor. | ✓ VERIFIED | Replay alignment is keyed to observed post-load inputs and callback/cycle boundaries; parser, input-order and boundary mutations fail their intended assertions. |
| P03-T4 | Opt-in observation forwards the same callbacks/guest execution; negative controls detect divergence and production-core bytes are checked separately. | ✓ VERIFIED | Required `libretro_frontend_observer` and `qualification_frontend_smoke` tests pass; raw video/PCM/input/restore mutation controls and production-byte smoke are registered. |
| P04-T1 | Actual A/B load and undo-load under both overwrite settings distinguish historical restore from preserve-current hybrid. | ✓ VERIFIED | Retained actual `sram-policies` route demonstrates A vs B and Undo Load; replays from retained inputs/state match the current witness. |
| P04-T2 | Normal-exit writeback is consumed by a fresh frontend before guest writes can hide a missing save. | ✓ VERIFIED | Actual policy route starts a distinct reader process and asserts guest consumption before new guest stores; missing/wrong-save controls are tested. |
| P04-T3 | Periodic autosave changes the raw file before writer exit and a fresh process consumes it, separately from restore/undo. | ✓ VERIFIED | Actual `periodic-save` route observes A→B while the writer is alive and verifies fresh guest consumption; exit-only and forbidden-combination controls fail closed. |
| P04-T4 | Load/undo and storage lifetime remain ordered; raw writes are quiescent and no ACK, second writer or durable-clean-baseline claim is invented. | ✓ VERIFIED | Retained pointer tests, actual writeback routes, route matrix and owning docs cover the supported boundaries and disclaimers. |
| P04-T5 | The unclassified FRONT-03 edge is mapped to the existing two-policy A/B assertions without dropping or inventing a requirement. | ✓ VERIFIED | Plan coverage and validation map FRONT-03 to actual historical/hybrid, undo, writeback and restart assertions; no new requirement was introduced. |
| P05-T1 | The selected private MVS scene continues through actual frontend state and an independent witness while private evidence stays local. | ✓ VERIFIED | Retained actual private route was replayed using its report-bound state/input against the current native witness and reproduced its trace; no private identity, path, bytes or hash is published. The selected-game production-control classification remains unknown and is not claimed. |
| P05-T2 | Public continuation checks recur in the existing C17/CMake/CTest/Python stack with exact membership, zero-test failure and no new framework/dependency. | ✓ VERIFIED | Current `--suite frontend` passes all nine required CTests; registration and export controls pass; source/dependency-surface mutations are covered. |
| P05-T3 | Owning docs distinguish state/container, SRAM policies, emitted/device output, operation matrix and exact tested platform/source/frontend identity. | ✓ VERIFIED | Current docs and provenance suites pass 88 assertions / 16 mutations and 58 assertions / 26 mutations respectively. |
| P05-T4 | Current automated evidence directly maps to all roadmap criteria and review/security/validation gates while preserving historical failures and narrower prior-phase outcomes. | ✓ VERIFIED | This report, `06-VALIDATION.md`, review/security artifacts and retained regression logs preserve the mapping, accepted risk and separate 5/5 repair result; no 112/112 claim is made. |

**Score:** 27/27 truths verified (0 present, behavior-unverified)

### Decision Coverage

The installed checker reported all 16 trackable `06-CONTEXT.md` decisions honored by shipped artifacts (`honored: 16`, `total: 16`, `not_honored: []`).

### Required Artifacts

The installed artifact queries passed all 12 declared artifacts for existence and substantive content. Wiring was then checked through production call sites, build/test registrations and consumers.

| Artifact | Expected | Status | Details |
|---|---|---|---|
| `src/libretro/libretro_core.c` | Cached native state capacity and state/SRAM callbacks | ✓ VERIFIED | Real adapter callbacks call native capacity/capture/restore and expose the loaded retained view; compiled by current build and exercised by required CTests. |
| `src/sdk_private.h` | Private typed retained SRAM view | ✓ VERIFIED | Private declaration is consumed by adapter and native implementation; no public export. |
| `tests/libretro/callback_harness.c` | MVS state/SRAM callback paths and fixture writer | ✓ VERIFIED | Real callback tests cover state, buffers, side effects, pointer identity and guest reads; registered in CTest. |
| `tests/libretro/state_safety.c` | Restore/OOM/lifetime/instance regressions | ✓ VERIFIED | Compiled against test runtime and adapter; rejection and retention CTests pass. |
| `tests/libretro/retroarch_smoke.py` | Bounded RASTATE extraction and actual state/policy routes | ✓ VERIFIED | Drives pinned frontend operations and raw output/input collection; its required smoke and observer paths are registered. |
| `tests/sdk/state_process.c` | Fresh native frontend-import witness | ✓ VERIFIED | Separate process consumes restored state and observed future inputs; actual route uses it as the comparison witness. |
| `tests/libretro/test_retroarch_smoke.py` | Parser, policy, observer, input and causal negative controls | ✓ VERIFIED | Current CTest enables the environment-guarded observer path; smoke unit and mutation controls pass. |
| `tests/libretro/test_frontend_registration.py` | Required tests/routes and prohibition/docs/provenance enforcement | ✓ VERIFIED | Current registration 16 tests / 148 assertions; docs and provenance modes pass separately. |
| `docs/frontend-continuation.md` | Current frontend operation/policy contract | ✓ VERIFIED | Current docs contract and mutation checks pass. |
| `tools/verify_sdk.py` | Bounded recurring `--suite frontend` entrypoint | ✓ VERIFIED | Current invocation builds, checks exact registration, and runs the nine selected tests sequentially. |
| `tests/libretro/test_frontend_replay.py` | Replay alignment and mutation coverage | ✓ VERIFIED | Replayed observed continuation alignment and mismatch controls; actual route does not use initial-load replay as restore evidence. |
| `tools/mvs/frontend_replay.py` | Observed input/output alignment helpers | ✓ VERIFIED | Used by both private and public continuation paths and current witness reconciliation. |

### Key Link Verification

The plan links use function/mode names rather than file paths, so the installed file-pattern key-link query is not evidence here. Each link below was traced manually in source, build registration and the named tests.

| From | To | Via | Status | Details |
|---|---|---|---|---|
| `retro_load_game` | `gn_state_capacity_v1` | Successful native-admitted MVS load caches exact loaded-content capacity | ✓ WIRED | Adapter caches capacity after load and rejects/cleans up when capacity or retained view cannot be established. |
| `retro_unserialize` | `gn_state_restore_v1` | Exact logical length then native staged restore | ✓ WIRED | Adapter validates cached size and passes payload to native restore; rejection and continuation tests exercise the path. |
| `retro_get_memory_data/size` | Image-owned MVS SRAM | Loaded-only private view | ✓ WIRED | Native view returns the existing image allocation and size; P/Q tests verify guest-visible aliasing. |
| Test adapter | Test runtime/fault hooks | Direct test build | ✓ WIRED | CMake builds the test adapter against existing test runtime; failpoint tests reach the native allocation/error paths. |
| Actual UI save/load | RASTATE `MEM` | Bounded container extraction after observed operation completion | ✓ WIRED | Actual route parses the saved payload; mutation tests reject malformed, wrong-boundary and missing-load cases. |
| RASTATE `MEM` + future inputs | Fresh native witness | Separate process and frontend-import path | ✓ WIRED | `state_process.c` restores native GNST then compares callback observations at aligned inputs. |
| Guest SRAM A/B writes | Actual raw save | Frontend load/undo policy and later writeback | ✓ WIRED | `sram-policies` and `periodic-save` routes verify actual files and guest reads, not native state output. |
| Private actual state | Independent native witness | Same retained local media/state/input bundle, separate witness execution | ✓ WIRED | The current witness reproduced the retained trace; private bytes remain outside repository/public output. |
| `--suite frontend` | Exact selected CTest membership | Registration JSON and omission/empty-command mutations | ✓ WIRED | Current command passes exact nonempty nine-test membership and executes all nine. |
| Frontend claims | Tested source/core/frontend/config | Docs and provenance assertions | ✓ WIRED | Current docs and provenance tests pass their mutation suites; unknown classification is preserved. |

### Data-Flow Trace (Level 4)

| Artifact | Data variable | Source | Produces real data | Status |
|---|---|---|---|---|
| `src/libretro/libretro_core.c` | State capacity and GNST bytes | Loaded native instance and `gn_state_capture_v1` | Yes; bounded native state for current loaded content | ✓ FLOWING |
| `src/sdk_private.h` / `src/instance.c` | SAVE_RAM pointer and extent | Existing loaded MVS image allocation | Yes; guest reads and external writes share the allocation | ✓ FLOWING |
| `retroarch_smoke.py` | Saved `MEM`, observed inputs and callbacks | Actual pinned RetroArch transaction | Yes; parsed actual state and raw callback output | ✓ FLOWING |
| `state_process.c` | Restored state and comparison trace | Separate native process consuming actual GNST and observed inputs | Yes; independently executed future continuation | ✓ FLOWING |
| `retroarch_smoke.py` SRAM routes | Raw save file and restarted guest reads | Actual frontend startup/writeback and fresh frontend process | Yes; actual A/B bytes consumed before guest initialization stores | ✓ FLOWING |

### Behavioral Spot-Checks

| Behavior | Command/evidence | Result | Status |
|---|---|---|---|
| Current bounded frontend regression suite | `python3 tools/verify_sdk.py --suite frontend` at HEAD `318e314a` | PASS; 9/9 required CTests, 16 registration tests / 148 assertions, 14 export tests | ✓ PASS |
| Current frontend documentation claims | `python3 tests/libretro/test_frontend_registration.py --build-dir build/owned-debug --mode docs` | PASS; 88 assertions / 16 mutations | ✓ PASS |
| Current frontend source provenance | Same command with `--mode provenance` | PASS; 58 assertions / 26 mutations across 20 sources | ✓ PASS |
| Actual pinned state continuation | Retained `public-state` route in `06-VALIDATION.md` | PASS; actual RASTATE payload restored, four post-load input masks matched current native witness; production-core smoke completed | ✓ PASS |
| Actual historical/preserve-current policy | Retained `sram-policies` route and current-witness reconciliation | PASS; A and hybrid B are distinguished; undo, writeback and fresh guest consumption observed | ✓ PASS |
| Actual periodic save | Retained `periodic-save` route | PASS; raw file changed A→B while writer process remained alive, and a fresh process consumed B | ✓ PASS |
| Actual private-scene continuation | Retained local route and replay against current witness | PASS; exact trace reproduced; private identities, bytes and paths omitted | ✓ PASS |

The route campaigns preceded the final metadata/provenance-only repairs; the current source/observer/witness identities were reconciled in validation, and the final focused suite was freshly run at HEAD `318e314a`. No runtime behavior changed after the actual campaigns. The actual output is evidence of this emulator's continuation consistency, not an independent hardware-accuracy oracle. The save guest's measured continuation is silent/black; nonzero raw video/PCM observer transparency is independently checked with the supplementary sound fixture.

The broader historical configured CTest run is preserved as **107 passed, 5 failed out of 112** (`build/phase06-regression.log`). Those five metadata-related failures were rerun after repairs and passed **5/5** (`build/phase06-regression-repair.log`, 20.50 seconds). The original failure record remains intact. No 112/112 result is claimed and the full suite was not rerun for this verification.

### Probe Execution

No phase-declared or conventional `probe-*.sh` was found for this phase; probe execution is not applicable.

### Requirements Coverage

| Requirement | Source plans | Description | Status | Evidence |
|---|---|---|---|---|
| FRONT-01 | 06-01, 06-02, 06-03, 06-05 | Resume actual pinned frontend state through bounded native continuation | ✓ SATISFIED | Actual save/load and current witness; state, buffer, fault, observer and replay controls pass. |
| FRONT-02 | 06-01, 06-02, 06-04, 06-05 | Retain backup RAM across frontend lifecycle, external writes and restart | ✓ SATISFIED | Pointer/restore tests and actual historical/hybrid/periodic fresh-reader routes. |
| FRONT-03 | 06-02, 06-04, 06-05 | Independently define and test frontend SRAM policies and limits | ✓ SATISFIED | A/B actual policy routes, undo/writeback/periodic separation, negative matrix controls and current owning docs. |

No additional Phase 06 requirement is mapped outside the five plans. Release-wide inventory/documentation requirements are owned by Phase 07 and are not treated as Phase 06 failures.

### Test Quality Audit

| Dimension | Evidence | Result |
|---|---|---|
| Deterministic oracle | Callback state and SRAM paths compare against a separately loaded native instance/process with explicitly replayed inputs; A/B policy tests use distinguishable bytes. | Adequate for frontend transfer/continuation consistency; not presented as hardware truth. |
| Negative controls | State/input/output mutations, malformed payloads, allocation failures, wrong/missing save, forbidden route combinations, omitted/empty CTest membership, docs/provenance mislabels and private-output injection are covered. | All current named suites and focused mutations pass. |
| Linked tests omitted or skipped | Required CTest membership is exactly nine and all nine execute in the current suite. A direct smoke unittest invocation has one environment-guarded skip; the required CTest supplies the environment and runs the observer case. The POSIX shell-expansion regression ran and passed on this macOS host; Windows process creation remains unexercised. | No required current-host CTest was omitted. |
| Circular expected values | Expected A/B inputs are explicit; adapter continuation is compared to a separately executed witness, and actual route bytes are parsed from frontend saves. | No circular-output blocker found. The witness shares the native implementation, so it proves state-transfer consistency only. |

### Prohibition Verification

All six plan prohibitions are test-tier and have wired enforcement with passing mutation controls; none is silently treated as a judgment-tier pass.

| Prohibition | Enforcement and evidence | Status |
|---|---|---|
| Seam/UI success or transformed/replayed output must not masquerade as actual causal continuation. | Actual `MEM` extraction and fresh witness alignment; parser, observed-input, restore-boundary and output mutations fail. | ✓ VERIFIED |
| Do not claim concurrent threaded autosave and state restore/undo safety. | Route/config matrix rejects the combined operation; docs explicitly limit the guarantee to separate/quiescent routes. | ✓ VERIFIED |
| Preserve-current is not exact history; raw SRAM is not native ACK/crash-atomic persistence. | Actual A/B controls distinguish historical and hybrid results; docs and mutation checks enforce the guarantee labels. | ✓ VERIFIED |
| Private media, states, captures, personal paths and outputs stay outside Git, public CI and public reports. | Private manifest/report sanitization rejects injected private paths/identifiers/raw values; actual private evidence remains local. | ✓ VERIFIED |
| Missing tests, omitted routes, skipped host access or historical receipts cannot silently satisfy current acceptance. | Exact nine-test registration, nonempty command checks, omission/stale/empty mutations, and current-route receipt validation. | ✓ VERIFIED |
| No second serializer/dependency/public mutable API/save writer or per-run permission machinery. | Payload/export, CMake target/package surface, route matrix and command/provenance checks have clean and violating controls. | ✓ VERIFIED |

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---:|---|---|---|
| `src/instance.c` | 959 | Pre-existing TODO about RTC serial commands 12–14 | Info | Outside state/SRAM scope and not a debt marker (`TBD`/`FIXME`/`XXX`); no goal impact. |

No phase-owned stub, empty implementation, unresolved `TBD`/`FIXME`/`XXX`, or current-host required-test skip was found. Windows process creation remains unverified on this host and is not a phase-goal failure.

### Human Verification Required

None. The goal's claims are machine-observable and actual frontend operations are automated; no subjective gameplay-quality or physical-hardware claim is part of this phase goal.

### Scope Limits and Gaps Summary

No goal gaps remain. Qualification covers the tested macOS arm64 host, RetroArch 1.22.2 source pin, listed core/configuration and bounded public/private inputs. It does not establish other platforms, broad game/hardware fidelity, game-recognition, crash-atomic durability, native save acknowledgments, or safety for simultaneous threaded autosave and state restore/undo. The selected game's production-control classification remains unknown; this is not claimed as a pass. Conventional preserve-current raw SRAM remains subject to frontend allocation/write behavior. Phase 07 release-wide rights inventory and SDK delivery remain separate work.

The original 112-test regression result remains 107/112 with five recorded failures; the exact five were repaired and passed in the separate 5/5 run. This does not change the phase verdict because the failure causes were metadata identities repaired without runtime changes, the targeted rerun passed, and the focused frontend suite passes at current HEAD.

---

_Verified: 2026-10-28T01:25:28Z_
_Verifier: the agent (gsd-verifier)_
