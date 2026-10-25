---
phase: "05"
slug: selected-mvs-boot
status: validated
nyquist_compliant: true
wave_0_complete: true
created: "2026-10-16"
---

# Phase 05 — Validation Strategy

Execution coverage audited against 05-01 through 05-04 (11 tasks, four dependent
waves). All four requirements have automated checks and current execution
evidence. This coverage audit does not substitute for phase-goal verification
or the separate named UAT step.

## Test Infrastructure

| Property | Value |
|----------|-------|
| Framework | Existing CMake/CTest, Unity C tests and Python unittest |
| Config file | `CMakePresets.json` and `CMakeLists.txt` |
| Preparation | `cmake --preset owned-debug && cmake --build --preset owned-debug` |
| Quick run | `ctest --preset owned-debug -R 'mvs_failure_diagnostics|mvs_callback_contract|mvs_media_contract' --output-on-failure --no-tests=error` |
| Integration run | `ctest --preset owned-debug -R 'mvs_|qualification_frontend_smoke|owned_cpu_semantics|owned_cpu_faults|public_guest_|libretro_callback' --output-on-failure --no-tests=error` |
| Full suite | `ctest --preset owned-debug --output-on-failure --no-tests=error` |
| Runtime | Current full suite passed 67/67; SDK ASan/UBSan MVS/public/callback filter passed 15/15 in Plan 05-04 closeout |

## Sampling Rate

- After a behavior change, run its focused regression before related expansion.
- After a runtime repair, rerun the affected local headless scenario with finite
  emulated work, host timeout and output bounds; preserve earlier failures.
- At plan integration boundaries, run affected shared-core/import/frontend tests.
- Before phase acceptance, run the applicable broader public suite, required
  sanitizer/security checks, independent review and actual selected-media
  import/RetroArch boot proof against the tested implementation.
- Select and measure practical feedback latency during implementation. There is
  no lifetime observation count or per-run publication/admission prerequisite.

## Per-Task Verification Map

Every PLAN command has an immediately following `fails_when`. Configure/build
the selected preset before CTest. All CTest commands use `--no-tests=error`.
Synthetic test success cannot close private guest or actual frontend claims.

| Task ID | Wave | Requirement | Behavior / automated check | Evidence boundary |
|---|---|---|---|---|
| 05-01-01 | 1 | MEDIA-04, GAME-02 | `mvs_failure_diagnostics`: main/sound capture → C formatter → Python sanitizer | Existing original driver cases; no private game claim |
| 05-01-02 | 1 | MEDIA-02, MEDIA-04 | `mvs_failure_diagnostics`, `mvs_media_contract`: exact detail, both orders, missing detail, reset/isolation | Add cases before running; planted leak/type controls |
| 05-01-03 | 1 | MEDIA-04, GAME-02 | `mvs_failure_diagnostics`, `mvs_import_contract`, `mvs_import_mutation`: ordinary rerun, timeout/interruption/parallel outputs | Inputs immutable; guest fault cannot become producer success |
| 05-02-01 | 2 | GAME-02 | `owned_cpu_semantics`, `owned_cpu_faults`, `mvs_board_behavior`, `mvs_boot_checkpoint`: evidence-selected repair | Actual maintained private headless continuation also required; public suite alone insufficient |
| 05-02-02 | 2 | GAME-02, MEDIA-02 | Board/boot/attract/failure/media groups: actual guest handshakes and source/value/order controls | BIOS request/entry is diagnostic, not rendered title proof |
| 05-03-01 | 3 | GAME-02, MEDIA-02 | Board/media groups: guest writes → checked native fixed tile pixels | Original source-qualified pixels and wrong tile/palette controls |
| 05-03-02 | 3 | GAME-02 | Board/media/boot/attract groups: needed fixed/sprite rules, clip/order, null/short/overflow, reset/isolation | Private state informs needed behavior, never public golden pixels |
| 05-03-03 | 3 | GAME-02 | `mvs_callback_contract`, `mvs_board_behavior`, `public_guest_contract`, `public_guest_trace`, `libretro_callback`: matching native/callback frames and lifecycle | Same native semantics; actual app proof remains separate |
| 05-04-01 | 4 | MEDIA-03 | Existing frontend unittest and importer/frontend CTest groups: importer output → v2 seven-role validation | Mock launch is harness evidence only |
| 05-04-02 | 4 | MEDIA-02, MEDIA-04 | Media/import/mutation/callback groups: distinct errors, touch/overlap/duplicates, safe valid retry/destroy | Preserve accepted media contract and immutable archives |
| 05-04-03 | 4 | MEDIA-03, MEDIA-04, GAME-02 | Full owned-debug suite; SDK ASan/UBSan MVS/public/adapter groups including existing bounded fuzz corpus; maintained `--acceptance --frontend` | Flags created in task before use; actual pinned app + private import + guest progress + recognizable title required |

The first task in every plan is an executable tracer. Plans are sequential due
to shared runtime/test/tool files, not due to new permission gates. Private
availability is checked only for the tasks needing it; unavailable media/app
does not become passing evidence. Focused CTest groups target rapid feedback;
measure latency during execute. Full-suite/sanitizer/fuzz checks run at the
integration boundary, where their timeouts may exceed a focused check.

If CPU code changes, additionally configure/build `owned-asan-ubsan` and run
`owned_cpu_semantics|owned_cpu_faults` with `--output-on-failure --no-tests=error`;
any sanitizer diagnostic or failed/absent tests fails that check. The SDK preset
is needed for SDK sanitizer instrumentation; an owned-only green does not prove
runtime rendering/import memory safety.

Independent review and current security assessment occur inside execute at
the integration boundary. Applicable high-or-higher findings block acceptance
under ASVS L1. The historical 156 rows/37 high-open are not closed by planning.
Retain the historical assessment; reconcile still-applicable findings against
the changed identity and run installed supported security/register validators.
No new full historical preflight applies to each development rerun.

Spec-less probe accounting: all seven items are mapped in 05-04's audit. The
planning-time MEDIA-02/unclassified item is classified here as the existing
resource ownership/lifetime contract, not a new feature or missing test.
`check_media_contract` in `tests/mvs/test_mvs.c` overwrites the caller's source
after loading and checks the owned bytes, checks failed-load preservation and
valid retry, and verifies that destruction releases allocations.
`check_zoom_manifest_contract` covers additive v3 loading and invalid role,
count, version and source-size boundaries. These run in `mvs_media_contract`;
the current full and focused suites pass. No ownership acceptance criterion
was relaxed and the original plan remains unchanged as provenance.

The two descriptor-less privacy/provenance prohibitions remain explicitly
flagged-unverified at the schema level; neither has a fabricated wired-check
descriptor. Bounded content scans, exact staged-file review, private-only
evidence storage, and independent claim review inform them but cannot prove
universal absence or original-hardware correctness. They are limitations of
automated prohibition coverage, not missing tests for MEDIA-02/03/04 or GAME-02.

## Current Requirement Coverage

| Requirement | Status | Evidence |
|---|---|---|
| MEDIA-02 | COVERED | `mvs_media_contract`, v3/legacy loading and copy-lifetime controls; 67/67 full public suite and 15/15 sanitizer filter |
| MEDIA-03 | COVERED | Importer-produced v2/v3 frontend validation, immutable/interrupted/parallel import tests; current actual pinned-app acceptance passed |
| MEDIA-04 | COVERED | Import contract/mutation/fuzz and callback recovery tests; distinct errors and safe retry/destroy |
| GAME-02 | COVERED | Owned CPU/board/render controls, native and callback consumers, current actual selected-title acceptance; no active-play or audible claim |

The current private `--acceptance --frontend` invocation passed all five
independent predicates and derived overall acceptance. Initial sandbox process
enumeration failure, earlier black/crash outcomes and the second debug OCR
unknown remain retained. Exact input/app/core/capture identities stay local;
the screenshot frame is known only to be at or beyond 720 successful callbacks.

## Wave 0 Requirements

Existing test infrastructure needs no new framework. Extend the existing failure
driver and Python checks for main/sound first-event reporting, ordering, missing
detail and isolation. Add current GNMV v2 smoke coverage and guest-driven video
checks with meaningful wrong-behavior controls in the relevant implementation
tasks; no separate setup-only plan is required.

## Private and Frontend Evidence

Use the maintained local runner and actual pinned RetroArch at the planned
integration boundary. Retain media/input/build/configuration identities, captures
and raw fault details locally. Publish only permitted generic results. Producer
exit, non-black pixels, a BIOS handoff or a mock frontend alone cannot establish
the selected game's attract/start result.

Machine-observable checks belong in the implementation. Residual subjective
visual judgment or unavailable local inputs/app remain explicitly unknown or
human-needed; do not fabricate a pass. Phase06 retains active-scene movement,
firing and scrolling; Phase07 retains audible qualification.

## Validation Sign-Off

- [x] Every task maps to an automated check or a specific residual human need.
- [x] Sampling continuity: no three consecutive tasks lack automated verification.
- [x] Plans create new tests and command paths before their dependent checks.
- [x] No watch mode; plans require finite invocation and output limits.
- [x] Relevant public, private, frontend, review and security outcomes stay distinct.
- [x] Execution evidence supports the automated requirement coverage above.

Independent plan check passed 2026-10-16, including the corrected public guest
test selector. Execution coverage was audited 2026-10-20 after the Plan 05-04
closeout. Current security has 16 applicable rows closed; historical findings
retain their prior dispositions. Phase-goal verification and named UAT are
separate from Nyquist coverage compliance.

## Validation Audit 2026-10-20

| Metric | Count |
|---|---|
| Gaps found | 0 |
| Resolved | 0 |
| Escalated | 0 |
