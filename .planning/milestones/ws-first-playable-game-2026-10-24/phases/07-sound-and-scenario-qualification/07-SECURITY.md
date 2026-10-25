---
phase: "07"
slug: "sound-and-scenario-qualification"
status: verified
threats_open: 0
threats_total: 19
asvs_level: 1
block_on: high
register_authored_at_plan_time: true
created: "2026-10-24"
---

# Phase07 — Security

This is the configured execute-phase ASVS1 mitigation audit of the register
already authored in the seven plans. All19 unique threats have implementation
controls and source-bound evidence. The shared T-07-SC is one reserved threat,
not seven independent findings. No risk acceptance or missing-evidence waiver
was used. This is a bounded L1 audit, not a universal security certification.

## Trust Boundaries

| Boundary | Description | Data crossing |
|---|---|---|
| Caller to native core | Opaque per-instance state and borrowed non-overlapping frame buffers | Explicit sizes/capacities, normalized copied media, PCM/pixels/results |
| C runtime to private chip bridge | Approved pinned C++14 ymfm through private C interface | Per-instance context, clocks, callbacks and bounded samples |
| Core to frontend | Frontend owns pacing/devices; callbacks account consumption | Guest video/PCM plus opt-in bounded local observations |
| Private acquisition to public docs/CI | Private media/output remain ignored; public checks use original assets | Finite generic outcomes and public source identities only |
| Build to installed consumer | Relocated packages and source-current comparison | Public C header/target/exports and real PCM/video traces |

## Threat Register

| Threat ID | Category | Component | Severity | Disposition | Mitigation | Status |
|---|---|---|---|---|---|---|
| T-07-01 | Tampering | MVS frame preflight | high | mitigate | src/instance.c checked v1 request/result sizes, resource arithmetic, alignment/overlap and preflight; mvs_board_behavior/mvs_callback_contract canary and rejection tests | closed |
| T-07-02 | Denial of service | execution without sink | high | mitigate | src/mvs/mvs_bus.c per-frame sink/discard path; bounded812-frame capacity and no pending queue; mvs_audio_call_corpus | closed |
| T-07-03 | Information disclosure | sink/error/reset | high | mitigate | Per-call sink cleanup and per-instance lifecycle/reset/partial-prefix tests in tests/mvs/test_mvs.c; public audio contract | closed |
| T-07-04 | Tampering | adapter buffers | high | mitigate | src/libretro/libretro_core.c capacity query and fixed interleaved storage; libretro_audio_contract exact native/adapter PCM/video comparison | closed |
| T-07-05 | Denial of service | callback return handling | high | mitigate | One batch submission, bounded accounting, no retry/re-execution/queue; full/short/zero/over-report/per-sample/absent callback controls | closed |
| T-07-06 | Information disclosure | generated fixture | high | mitigate | Original sound generator/sample formula and assertions; tests/fixture/rights-manifest.json; current61-item public inventory and independent source review | closed |
| T-07-07 | Information disclosure | instance/chip userdata | high | mitigate | Per-image sound/chip/userdata/FIR state; distinct six-frame streams, interleaving and actual overlapping native workers; mutable-state audit | closed |
| T-07-08 | Tampering | teardown/failure continuation | high | mitigate | Peer continuation through reset/failure/reject/reload/unload/destruction; Plan03 focused ASan/UBSan4/4 and TSan1/1 at their recorded identities | closed |
| T-07-09 | Information disclosure | private PCM/projection | high | mitigate | tools/mvs/qualify_local_boot.py ignored bounded PCM/window paths and finite public-result construction; private-path/malformed/stale synthetic controls | closed |
| T-07-10 | Repudiation | stale or unrelated effect evidence | high | mitigate | Frozen native/audio omission and release controls, exact common history/music, actual sample/clock/chip/frame binding; current before/after identities; SDK replay-source mutation regression | closed |
| T-07-11 | Denial of service | local capture/diagnostics | medium | mitigate | Per-invocation clock/window/file/process bounds and first-fault retention; no lifetime guest quota; original malformed/overflow/timeout controls | closed |
| T-07-12 | Spoofing | stale/wrong-stage playback | high | mitigate | Actual recorder metadata and initialized route separated; four current input-bound audio controls and complete callback replay; wrong-stage/format/stale inputs reject; listener claims stay unknown | closed |
| T-07-13 | Information disclosure | frontend captures/logs | high | mitigate | Ignored bounded logs/PCM/captures; generic projections only; source-bound final custom manifest verified owner-only0700/0600;61-item source-rights comparison | closed |
| T-07-14 | Denial of service | frontend process/capture | medium | mitigate | Task-owned process/PID/group cleanup and per-window120s cap; both final host inventories found no RetroArch process; no unrelated process was signaled | closed |
| T-07-15 | Tampering | installed ABI/artifacts | high | mitigate | Real relocated static/shared installed C sound consumers, header/target/export/linkage checks, exact fresh-native trace comparison; final clean public lane | closed |
| T-07-16 | Information disclosure | CI/docs/package inputs | high | mitigate | Complete committed-source clean snapshot at e6c9fa66; original public fixture and actual installed consumers only; no private media in public CI/package inputs | closed |
| T-07-17 | Repudiation | overstated qualification | high | mitigate | Five current docs separate workload/family/source/native/adapter/recorder/route/listener claims; independent46-file review with WR-01/WR-02 repaired and re-reviewed; hearing/recognition pending | closed |
| T-07-18 | Information disclosure | public docs and examples | high | mitigate | Seven literal original installed-consumer commands executed; current private-path/status docs gate; original synthetic BIOS-role wording and rights reviewed; no private data in public docs | closed |
| T-07-SC | Tampering | package installs | high | mitigate | No new dependency, driver or external package selected; existing pinned Z80/ymfm/Unity source/notices and private C/C++ boundary retained; current source/linkage checks pass | closed |

## Accepted Risks Log

No accepted risks. Unsupported hardware/platform breadth and the physical
listening residual are explicit claim limits; neither is used to close a
missing mitigation. Recorder/route evidence does not assert speaker output or
recognizable music/fire, satisfying the no-overstatement controls.

## Evidence and audit trail

- Independent implementation/security review:46 files, no open findings after focused repairs. WR-01 source closure and WR-02 BIOS-role wording remain in the review/disposition history.
- Current owned suite79/79 passes in178.10s; public immutable snapshot e6c9fa66 passes61/61 and real static/shared consumers; chip source/linkage checks pass. Frontend acquisition is explicitly not-run in the headless receipt.
- Actual pinned frontend evidence is separate: four audio controls plus ten fresh visual roles/60 captures, complete current PCM/RGB replay, all visual and music/fire/release predicates pass. Its custom collection provenance and previous-vs-new acquisition boundary are retained privately and described in Plan05.
- Rights inventory:61 exact current candidates, source/digest/notice match; eleven new records independently checked as original authored synthetic sources. Imported provenance/notices unchanged.
- Historical failed receipts, inventory failures, intermediate test-fixture failures and repaired regressions remain preserved. No physical listening/UAT or release acceptance is inferred.

| Audit Date | Threats Total | Closed | Blocking Open | Run By |
|---|---|---|---|---|
|2026-10-24|19|19|0|Execute owner; independent implementation/security review retained|

## Sign-Off

- [x] All threats have a disposition and concrete mitigation evidence.
- [x] No undocumented risk acceptance.
- [x] threats_open:0 at the configured high/critical threshold.
- [x] status:verified at ASVS1; authored register and zero open threats allow the installed L1 short-circuit without a redundant auditor run.

**Audit result:**19/19 closed. Requirement/phase/UAT acceptance and physical
sound judgment remain separate. No further foreground run was performed here.
