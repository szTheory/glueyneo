---
phase: 05-selected-mvs-boot
verified: 2026-10-20T22:32:03Z
status: human_needed
score: "18/18 must-haves verified"
covered_files:
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-01-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-01-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-02-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-02-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-03-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-03-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-04-PLAN.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-04-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-REVIEW-DISPOSITION.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-REVIEW-FOLLOWUP.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-REVIEW.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-SECURITY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/rights-inventory.md
  - experiments/owned_cpu/cpu.c
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/mvs/mvs_bus.c
  - src/mvs/mvs_protocol.c
  - src/sdk_private.h
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/owned_cpu/test_semantics.c
  - tools/mvs/mvs_import.c
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/owned_cpu/acceptance.py
covered_digest: "v3:sha256:73e7ab702581bf4de7fbb49f5dff7332b3d95f693f09d50eb16cdd7336d9feb4"
behavior_unverified: 0
overrides_applied: 0
unverified_prohibitions:
  - statement: "MUST NOT turn private commercial-media qualification into publication of media, private identities, guest PCs/accesses or derived captures."
    status: unverified
    verification: "Descriptor-less prohibition; bounded current-file scan and staged-scope review do not prove universal absence."
  - statement: "MUST NOT present synthetic fixture success, fabricated device responses, or emulator agreement as actual selected-game or original-hardware qualification."
    status: unverified
    verification: "Descriptor-less prohibition; source-qualified claim review cannot establish original-hardware behavior."
human_verification:
  - test: "Review the actual local RetroArch title/attract view for semantic recognizability and presentation."
    expected: "The visible guest-produced view is recognizably the selected title's attract/start path, beyond a classifier result."
    why_human: "Visual meaning and presentation quality remain a human judgment; machine title recognition already passed."
  - test: "Review the exact public phase artifacts and repository change for the unresolved privacy prohibition."
    expected: "No commercial media, BIOS, private identities, guest PCs/accesses, or derived captures enter Git or public CI."
    why_human: "The bounded changed-file scan found no matches, but it cannot prove universal absence; the full-history scan stopped at its existing history byte limit."
  - test: "Review current claim wording against the unresolved provenance prohibition."
    expected: "Synthetic fixtures, fabricated responses, and emulator agreement are not described as selected-game or original-hardware proof."
    why_human: "This is a claim-boundary judgment; no original hardware evidence exists in this phase."
---

# Phase 05: Selected MVS Boot Verification Report

**Phase Goal:** A user can load the selected private MVS media and see the guest-executed game reach its attract/start path with a documented, bounded configuration.

**Verified:** 2026-10-20T22:32:03Z
**Status:** human_needed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|---|---|---|
| 1 | A C integrator supplies normalized, immutable cartridge and BIOS regions for the selected profile with explicit lifetimes, layout, byte order, and bounds. | ✓ VERIFIED | `gn_load_mvs_regions` checks role/count/size/layout limits, copies into candidate-owned regions, and swaps the candidate only after initialization; `check_media_contract` overwrites caller input and checks ownership, failed-load preservation, retry, and release. |
| 2 | A user loads unmodified local game and BIOS archives through the documented RetroArch/import path, with bounded archive work outside the native core. | ✓ VERIFIED | The C importer bounds members and output; the maintained qualifier passes its normalized bundle to the actual pinned frontend. Retained current acceptance passed selected import, guest, frontend, title, and identity predicates. |
| 3 | Missing, incompatible, unsupported, malformed, and limit cases produce distinct actionable errors, and a failed candidate leaves a safe retry/destroy path. | ✓ VERIFIED | Import status mapping, candidate-preserving loader, failure/retry tests, and current importer mutation regression cover these paths, including ZIP64 classification. |
| 4 | The selected guest reaches its attract/start path through the owned 68000 and required MVS banking, protection, timing, interrupts, and sound handshakes, with source-qualified evidence and no canned boot. | ✓ VERIFIED | Native guest tests exercise CPU/board/render paths; current machine acceptance passed the bounded guest and title predicates through the real frontend. This establishes the selected configuration only, not broad hardware or active-play compatibility. |
| 5 | The maintained C runner's first main/sound failure reaches the finite Python sanitizer with a path-free site and underlying status or explicit unknown. | ✓ VERIFIED | The C qualifier emits the bounded typed failure object; `safe_native_failure` validates exact keys/types; `test_failure_driver_diagnostic_reset_isolation` and related `mvs_failure_diagnostics` coverage pass. |
| 6 | Later failure events cannot overwrite the first, reset clears the record, and separate instances stay isolated. | ✓ VERIFIED | Reset/isolation regressions exercise event ordering and independent instances; full current retained CTest passed 67/67 before the isolated importer error-classification fix. |
| 7 | Bounded reruns preserve prior failed evidence and do not require per-run admission or publication accounting. | ✓ VERIFIED | The runner assigns invocation-specific report names and atomically publishes without replacing earlier results; interruption and unique-report tests cover failure retention and ordinary repeats. |
| 8 | Observed evidence selects a coherent legal C17 CPU/addressing slice while the owned CPU remains in use. | ✓ VERIFIED | `gn_load_mvs_regions` installs the maintained owned CPU; the CPU subset/oracle and guest regressions describe the admitted instructions and source evidence. |
| 9 | CPU/board results, flags, bus effects, exceptions, and timing are source-qualified; unsupported neighbors remain fail-closed. | ✓ VERIFIED | `tests/owned_cpu/test_semantics.c`, `tests/mvs/test_mvs.c`, source/oracle tables, and negative controls cover admitted and rejected behavior; full CTest and the retained SDK sanitizer filter passed. |
| 10 | Corrected guest execution uses the maintained native runner with the same semantics consumed by libretro; BIOS handoff remains only a bounded observation. | ✓ VERIFIED | `gn_run_mvs` is shared by the runner and adapter; source and tests distinguish BIOS request/entry from rendered title evidence. |
| 11 | The selected guest produces attract/title video through native state and the actual adapter; a black frame or BIOS P1 indication alone cannot pass. | ✓ VERIFIED | The machine acceptance separately checks guest progress, actual content/frontend, and a finite title-recognition result; board tests assert guest-derived pixels and wrong-value controls. |
| 12 | Native headless rendering and libretro consume the same board, CPU, timing, reset, and pixel semantics. | ✓ VERIFIED | `retro_run` advances `gn_run_mvs` then calls `gn_private_mvs_render_frame`; the native qualifier and MVS tests call that same renderer. |
| 13 | Public video tests use source-qualified expectations and meaningful wrong-behavior controls; private pixels are not tracked. | ✓ VERIFIED | Public MVS test fixtures and oracle references exercise expected tile/sprite behavior and controls; the exact tracked scope contains no private captures. |
| 14 | Null, undersized, or overflowing frame buffers fail safely with zero produced pixels; graphics bytes use explicit ordering. | ✓ VERIFIED | Renderer validates dimensions, pitch, overflow, and capacity before writing; `test_mvs.c` covers null/short/extreme buffers and explicit byte/bit paths. |
| 15 | The selected current v3 bundle includes the source-matched Y-zoom role and loads in the actual pinned RetroArch; compatible v1/v2 behavior remains tested. | ✓ VERIFIED | The current acceptance path validates v3 roles through the shared bundle parser and actual frontend; legacy bundle cases remain in public smoke tests. |
| 16 | Current evidence separately establishes guest progress, real content loading, and recognizable title output; proxies such as non-black pixels or producer exit cannot pass. | ✓ VERIFIED | Independent acceptance predicates and stale/wrong-binding controls reject missing or inconsistent evidence; the derived overall predicate passes only when all required fields agree. |
| 17 | In-scope fixes and an independent review are included while earlier failures and applicable security findings remain visible. | ✓ VERIFIED | The initial 29-file review's two warnings are dispositioned fixed; final focused rereview is clean and resolves two additional parser-edge observations. Earlier black/crash/unknown outcomes and the 156-row historical register remain preserved. |
| 18 | Import interruption/parallelism preserves source bytes and publishes separate complete outputs or errors atomically; overlapping extents and duplicate identities reject. | ✓ VERIFIED | The importer mutation tests cover interruption, concurrent destinations, atomic publication, ZIP extent overlap, duplicates, local-only/central-only ZIP64, malformed trailing fields, and unsupported status. The post-fix mutation test passed in both debug and SDK ASan/UBSan presets. |

**Score:** 18/18 truths verified; 0 behavior-unverified truths.

## Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| `src/sdk_private.h` | Per-instance failure and checked rendering contracts | ✓ VERIFIED | Concrete bounded state and API declarations are consumed by runtime and tests. |
| `tools/mvs/mvs_qualify.c` | Native runner and typed failure output | ✓ VERIFIED | Calls native guest/render path and emits validated finite fields. |
| `tests/mvs/test_mvs_qualification.py` | Capture/sanitizer and importer regressions | ✓ VERIFIED | Substantive tests include concurrency, interruption, typed failure, and ZIP mutations. |
| `tests/owned_cpu/test_semantics.c` | CPU result/flag/bus/timing behavior | ✓ VERIFIED | Large maintained suite with source-qualified controls. |
| `tests/mvs/test_mvs.c` | MVS ownership, protocol, board, and video behavior | ✓ VERIFIED | Contains media contract, guest, render, reset, and isolation tests. |
| `docs/mvs-media.md` | Supported hardware/media contract and evidence limits | ✓ VERIFIED | Describes selected profile, source ancestry, unsupported behavior, and current local output contract. |
| `src/instance.c` | Owned media lifecycle, guest execution, and renderer | ✓ VERIFIED | Validates/copies regions, runs CPU/board state, and renders from guest-backed memory. |
| `tests/libretro/retroarch_smoke.py` | Bounded bundle/frontend validation | ✓ VERIFIED | Reads real selected bundle bytes, validates roles/limits, and records finite frontend predicates. |
| `tools/mvs/qualify_local_boot.py` | Maintained local import/native/frontend acceptance | ✓ VERIFIED | Wires importer, native qualifier, smoke module, and private report isolation. |
| `docs/ownership-and-errors.md` | Public error and retry contract | ✓ VERIFIED | Matches implementation's error classes and candidate replacement behavior. |
| `tools/mvs/mvs_import.c` | Bounded selected archive parser/importer | ✓ VERIFIED | Real ZIP parsing, decompression, role checks, and atomic bundle emission; ZIP64 status fix is covered by focused tests. |
| `src/mvs/mvs_bus.c` | MVS bus and deterministic sound-side behavior | ✓ VERIFIED | Bound to per-instance callbacks and sound execution from the instance path. |

## Key Link Verification

The CLI literal-reference check reported 0/8 because its target-file search does not follow these cross-file call paths. Manual code tracing confirms all eight links are wired:

| From | To | Via | Status | Details |
|---|---|---|---|---|
| `src/mvs/mvs_bus.c` | `src/instance.c` | Per-instance sound advancement/failure ownership | WIRED | `gn_mvs_sound_advance` is called from the instance catch-up path; failure status is copied into the instance-owned record. |
| `tools/mvs/mvs_qualify.c` | `tools/mvs/qualify_local_boot.py` | Typed native failure JSON | WIRED | C emits the finite `native_failure` object; Python's `safe_native_failure` validates the exact key set and field types. |
| `experiments/owned_cpu/cpu.c` | `src/instance.c` | Owned CPU execution through checked MVS callbacks | WIRED | Instance builds CPU callbacks from MVS bus handlers and invokes `owned_cpu_run` for guest work. |
| `src/mvs/mvs_bus.c` | `src/mvs/mvs_protocol.c` | Guest bus events/time through the instance | WIRED | Instance callbacks invoke protocol note functions for guest reads/writes/IRQ/input and advance the sound core from the same deterministic cycle position. |
| `src/instance.c` | `src/libretro/libretro_core.c` | Shared native MVS run/render operation | WIRED | `retro_run` invokes `gn_run_mvs`, then `gn_private_mvs_render_frame`, then the frontend video callback. |
| `src/instance.c` | `tools/mvs/mvs_qualify.c` | Shared native render at bounded guest boundaries | WIRED | The qualifier executes the same MVS runner and calls the same checked frame renderer. |
| `tools/mvs/mvs_import.c` | `tests/libretro/retroarch_smoke.py` | Normalized bundle bytes | WIRED | Importer emits the bundle; smoke reads those bytes and validates bounded v1/v2/v3 structure before launching the core. |
| `tools/mvs/qualify_local_boot.py` | `tests/libretro/retroarch_smoke.py` | Shared validator and actual frontend run | WIRED | The qualifier loads the smoke module, calls its normalized-bundle validator, and runs the frontend acceptance flow. |

## Data-Flow Trace (Level 4)

| Artifact | Data | Source | Real data flows? | Status |
|---|---|---|---|---|
| Selected import | ZIP member bytes → normalized MVS bundle roles | Bounded C ZIP/decompressor path and role table | Yes; exact selected inputs stayed local and the actual app acceptance path loaded the produced bundle. | ✓ FLOWING |
| Native media | Bundle roles → candidate-owned BIOS/program/fixed/sprite/audio regions | `gn_load_mvs_regions` validates and copies each source region, including explicit word-swap layout. | Yes; owned CPU bus reads those regions during guest execution. | ✓ FLOWING |
| Guest video | Guest writes/state → fixed/sprite renderer → libretro frame callback | MVS video RAM/palette and ROM regions feed the shared checked renderer; adapter calls it after guest cycles. | Yes; no static image fallback is used for the selected MVS path. | ✓ FLOWING |
| Diagnostic record | Native first event → finite JSON → Python sanitizer → generic result | C failure recorder/formatter and `safe_native_failure` schema checker. | Yes; private detail stays in local output, generic statuses are the only public projection. | ✓ FLOWING |

## Behavioral Spot-Checks

| Behavior | Command/evidence | Result | Status |
|---|---|---|---|
| Local-only and central-only ZIP64, malformed-tail classification, and importer recovery | `ctest --preset owned-debug -R '^mvs_import_mutation$' --output-on-failure --no-tests=error` after the final parser/test change | 1/1 passed (6.46 s); the same test passed 1/1 under SDK ASan/UBSan (24.08 s). | ✓ PASS |
| Media ownership, import contract, mutation, and callback integration | Executor's focused four-test current CTest run; mutation case then rerun after its final fixture additions | 4/4 passed; latest mutation rerun passed. | ✓ PASS |
| Full public regression suite | Retained executor run before this isolated malformed-archive status hardening | 67/67 passed; phase 04 native runtime files were not modified here. | ✓ PASS |
| SDK ASan/UBSan MVS, public guest, and callback checks | Retained executor run before this isolated malformed-archive status hardening | 15/15 passed; current importer mutation was separately rerun under the same sanitizer preset. | ✓ PASS |
| Selected media and actual pinned frontend | Retained local `--acceptance --frontend` run; exact identities and captured data remain local | All five predicates and the derived overall predicate passed. It was not rerun for this narrow invalid-ZIP64 classification fix; the changed path has focused debug and sanitizer coverage. | ✓ PASS (retained) |

## Probe Execution

No phase-declared `probe-*.sh` path or conventional script probe was found; this phase did not require probe execution.

## Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|---|---|---|---|---|
| MEDIA-02 | 05-01, 05-02, 05-03, 05-04 | Immutable normalized cartridge/BIOS regions with explicit ownership and limits | SATISFIED | Media contract, v3 role/boundary tests, owned-copy/retry checks, and runtime validation. |
| MEDIA-03 | 05-01, 05-04 | Documented bounded local archive/import path through actual frontend | SATISFIED | Current importer/frontend acceptance and v2/v3 bundle checks; exact media identities stay local. |
| MEDIA-04 | 05-01, 05-04 | Distinct errors and safe retry/destroy after invalid loads | SATISFIED | Import contract and mutation cases; latest ZIP64/malformed distinction tested after the source fix. |
| GAME-02 | 05-01, 05-02, 05-03, 05-04 | Owned CPU/MVS guest reaches selected attract/start with source-qualified regressions | SATISFIED | Guest/board/video tests and retained current selected-title acceptance; no active-play, audible, or original-hardware claim. |

No Phase 05 requirement mapped in the active workstream REQUIREMENTS.md is orphaned from its plans.

## Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|---|---:|---|---|---|
| `src/instance.c` and `docs/mvs-media.md` | 784, 941 | References an upstream pinned-source TODO for calendar commands 12–14 | Info | This records an upstream unsupported behavior, not an unfinished Glueyneo TODO; commands are documented as no effect and unsupported test mode remains a recorded bus fault. |

No implementation stub, unreferenced debt marker, or disconnected data path was found in the reviewed scope. `return NULL` sites are error/lookup paths, not user-visible placeholders.

## Additional Gate Outcomes and Limits

- Security short-circuit passed: the authored ASVS L1 register has 16/16 rows closed, 0 open; both normal and `--require-closed` register validators pass. Historical 156-row dispositions were preserved.
- The independent 29-file code review reported two warnings. Both are fixed and dispositioned; its final focused rereview is clean. The extra malformed-tail and central-only ZIP64 observations were also fixed and regression-tested.
- `tools/verify_playable.py --check-docs` passes. The bounded changed-source privacy scan found 0 findings, and the public rights inventory validates all 50 candidate records against the current source tree.
- The repository-wide public-content scanner's all-history and HEAD modes stop at the existing `history-total-limit`. No scanner cap or assertion was relaxed; the changed source files were scanned separately.
- The pre-existing public-content unit failures and their fixed 47-versus-50 history-byte assumptions remain baseline issues; they were not altered to create a green result.
- The current claim is limited to selected-title boot/attract in the tested profile. It does not establish active play, audible output, physical hardware behavior, or broad MVS/AES compatibility.

## Human Verification Required

1. **Semantic visual review** — Review the actual local RetroArch title/attract view for a person-recognizable selected-game path. The automated title predicate passed, but it cannot fully judge visual meaning and presentation.
2. **Privacy prohibition** — Review only the exact public phase artifacts and repository change for private commercial media, BIOS, identities, guest PCs/accesses, or derived captures. Current changed-file scanning is clean, but automated detection is bounded and full-history scanning hit its existing byte limit.
3. **Provenance prohibition** — Review current claims to confirm synthetic fixtures, fabricated responses, and emulator agreement are not presented as selected-game or original-hardware evidence. The source-qualified limits are documented; original hardware was not tested.

## Gaps Summary

No failed truths or missing artifacts were found. All 18 merged roadmap/plan must-haves are verified from code, tests, and retained current-run evidence. Three human items remain: semantic visual review and explicit resolution of the two descriptor-less prohibitions. Phase acceptance and named UAT remain separate from this internal execution verification.

---

_Verified: 2026-10-20T22:32:03Z_
_Verifier: the agent (gsd-verifier)_
