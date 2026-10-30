---
phase: "08"
slug: "zip-and-bios-first-play"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-10-30"
---

# Phase 08 — Validation Strategy

Planning contract only. No Phase 08 implementation, test run, frontend run or
new qualification is established here. Research and the final plans own exact
commands; the planner must fill this map with final task/wave/threat references.

## Test Infrastructure

Existing target-based CMake, pinned Unity, CTest presets, Python unittest
consumers and the opt-in local actual-RetroArch runner are the test owners.
No framework installation is needed. Use `CMakePresets.json` and
`08-RESEARCH.md#validation-architecture` for current owners and prerequisite
builds. Future new commands must be implemented before a task depends on them.

- Quick checks: focused built CTests using `--output-on-failure --no-tests=error`.
- Phase checks: affected importer/frontend, sanitizer, native state/save,
  packaging/rights and documentation owners, with actual ZIP-route scene evidence.
- Existing commands include `python3 tools/verify_sdk.py --suite frontend`,
  `python3 tools/verify_sdk.py --suite release-consumer` and
  `python3 tools/verify_playable.py --check-docs`.
- Runtime/feedback latency is unmeasured; record observed cost during execution.
  Keep checks bounded by time, bytes, candidate attempts and per-invocation
  emulated execution. Do not invent finite lifetime observation slots.

## Sampling Rate

Run each task's focused checks after its behavioral changes. Run affected
integration checks after each dependent wave; serialize shared output mutations.
Run consolidated affected phase checks before verify-work. Do not rerun
unchanged unrelated campaigns. No watch mode; no three consecutive tasks may
lack automated verification or an explicit Wave 0 producer dependency.

## Requirement Verification Map

| Requirement | Secure/accepted behavior | Owner | Availability |
|---|---|---|---|
| LOAD-01 | Whole ZIP, unique payload-verified MSX normalization; preserved GNFX/GNMV routes | Importer mutations and frontend callback tests; private actual ZIP runner | Existing owners; ZIP coverage must be added |
| LOAD-03 | System-first fixed BIOS lookup; invalid-present stops; role validation | Synthetic parser and VFS/path callback tests | Wave 0 additions to existing owners |
| LOAD-04 | Bounded rejection; native atomicity; failed-then-valid frontend with save/input sentinels | Mutation, lifecycle, state/receipt retention and notification checks | Existing owners; route coverage must be added |
| PLAY-01 | Existing finite opening movement/actions/release/composition/scroll/music/firing through new ZIP/BIOS route | Existing private scene/sound controls and pinned RetroArch | New route binding; matching private SM1 availability unresolved |
| DEL-07 | Matched core/info/version and source-bound staged player members; protected separately invoked shipping | Existing package/release consumers, manifests and rights scanners | Player member checks must be added; publication is a later named step |
| DOC-04 | Short player README and owning first-play guide agree with runtime/artifacts | Existing documentation checks extended for player route | Wave 0 player doc assertions |

## Wave 0 Requirements

- Add original synthetic public ZIP/firmware-shaped fixtures through test-only
  metadata; no synthetic production profile admission.
- Extend existing owners for alias identity, ambiguity, ignored extras, bounds,
  complete stream consumption, failures/cleanup and separate-call isolation.
- Extend callbacks for fullpath/memory negotiation, VFS/fallback, BIOS lookup,
  failure notification, sentinels and valid-after-failure recovery.
- Add exact player archive/member/info/version/doc checks to existing consumers.
- Bind the existing private scene runner to ZIP/BIOS normalization and accepted
  causal video/audio checkpoints. No planning-time gameplay.
- Record allocation-stage accounting and measured high-water during execution;
  include old/native media, extras, scratch, zlib and frontend buffers.

## Manual-Only Verifications and External Prerequisites

Target zero required human checks for machine-observable behavior. A missing
matching private BIOS is an external prerequisite, not a human UAT checkbox.
The supplied board archive lacks SM1; public fixtures and prior GNMV receipts
cannot close the new private ZIP-play claim. Keep it blocked if matching inputs
are unavailable and continue independent public implementation/checks.

Publication remains a separately invoked shipping step; staging cannot satisfy
the obtain-a-release part of DEL-07. Phase 10's complete delivered-byte route
must neither be claimed here nor delay the useful early release.

## Validation Sign-Off

- [ ] Final per-task map matches executable plan tasks and threat references.
- [ ] All tasks have automated verification or explicit producer dependencies.
- [ ] Every missing check is produced before first consumer; no watch flags.
- [ ] Focused and affected integration evidence is current and failures retained.
- [ ] Private/public evidence and shipping/execute boundaries remain distinct.
- [ ] Nyquist audit has run; only then update compliance/status from evidence.

Approval: pending execution and installed validation workflow.
