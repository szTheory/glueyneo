---
phase: 06-retroarch-continuation-and-save-policies
plan: "04"
subsystem: libretro-frontend
tags: [retroarch, SRAM, save-state, periodic-save, continuation]
requires:
  - phase: "06-03"
    provides: Actual frontend state observation and native witness path
  - phase: "06-01"
    provides: MVS SAVE_RAM and native-backed state callbacks
provides:
  - Actual restore-history and preserve-current SRAM policy evidence
  - Actual Undo Load, normal-exit writeback, and fresh-reader consumption evidence
  - Separate periodic-save-before-exit evidence and fail-closed route matrix
affects: ["06-05", FRONT-02, FRONT-03]
actuals:
  tokens: 71306
  tasks: 2
  commits: 5
commits: 5
plan_head_before: 6284e7746c920901c48a4c347cc6099719123775
plan_head_after: d4a8d72ffe935ec238a6c9a9ec656a137fd8c749
tech-stack:
  added: []
  patterns:
    - Owned stdin command pipe with network command input disabled
    - Shared completed-neutral-frame readiness and frontend cleanup owner
    - State-save completion verified by complete RASTATE file identity
key-files:
  created:
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-04-SUMMARY.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-04-CHECKPOINT.md
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-04-01-red-evidence.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-04-01-red-menu-bounds-order.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-04-01-red-window-geometry-properties.json
    - .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-04-04-red-window-relative-mapping.json
  modified:
    - tests/libretro/retroarch_smoke.py
    - tests/libretro/test_retroarch_smoke.py
key-decisions:
  - "Use the pinned frontend's stdin command input with stdin_cmd_enable=true and network_cmd_enable=false; send one mapped command per poll and require observer or file evidence."
  - "Gate all guest operations on two completed neutral MVS video frames because the pinned content-resume path flushes input for two neutral polls."
  - "Treat the S serialization marker as a save start; require a newly generated, completely parsed RASTATE file before consuming a state capture."
  - "Keep periodic SRAM save in a separate route without state restore, undo, or a second raw writer."
  - "Report preserve-current as historical machine state plus current SRAM, withholding exact historical continuation."
patterns-established:
  - "A shared owned frontend session handles launch identity, VERSION handshake, startup readiness, normal QUIT/reap, and bounded fallback cleanup."
  - "State file identity includes digest, mtime, size, device, and inode; identical state bytes are accepted when a new file generation is observed."
requirements-completed: []
coverage:
  - id: D1
    description: "Both actual SRAM policies load and undo distinguishable A/B states, write the final B save on normal exit, and prove B is consumed before guest writes in a fresh frontend."
    requirement: FRONT-03
    verification:
      - kind: integration
        ref: "retroarch_smoke.py --continuation-route sram-policies at pinned RetroArch/core/content/witness identities"
        status: pass
      - kind: unit
        ref: "python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py"
        status: pass
    human_judgment: false
  - id: D2
    description: "The separate interval-one periodic-save route changes A to B before exit while its owned frontend is alive, then proves a fresh frontend consumes B before writes."
    requirement: FRONT-02
    verification:
      - kind: integration
        ref: "retroarch_smoke.py --continuation-route periodic-save at pinned RetroArch/core/content/witness identities"
        status: pass
      - kind: unit
        ref: "python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py"
        status: pass
    human_judgment: false
duration: "not reconstructable across server restart"
completed: 2026-10-27
status: complete
---

# Phase 06 Plan 04: RetroArch continuation and save policies Summary

**Pinned RetroArch now proves both SRAM state policies, Undo Load, normal-exit writeback, fresh-reader consumption, and a separate periodic-save route.**

## Performance

- **Duration:** Not reconstructable across the server restart; the final recovery checkpoint was recorded at 2026-10-27T22:41:46Z.
- **Started:** Original plan start was not preserved across restart.
- **Completed:** 2026-10-27T22:48:15Z.
- **Tasks:** 2/2.
- **Plan files modified:** 8 (two implementation/test files, four RED records, checkpoint, summary). STATE and ROADMAP are separate execution bookkeeping.
- **Measured commit count:** 5 from `6284e7746c920901c48a4c347cc6099719123775` through `d4a8d72ffe935ec238a6c9a9ec656a137fd8c749`: four preserved RED commits and one integrated implementation commit. The existing ledger pointed to `03dbafdf` from an earlier workstream/plan incarnation and counted 416 unrelated commits; it was corrected to this plan's 06-03 completion base before measuring.

## Accomplishments

- Added a shared `OwnedContinuationFrontend` for identity-checked launch, pinned `VERSION` handshake, one-command stdin writes, common startup readiness, normal `QUIT`/reap, and bounded cleanup. Configuration uses `stdin_cmd_enable=true` and `network_cmd_enable=false`; no network listener is enabled. `GET_STATUS` remains unused because the pinned 1.22.2 process exited `-11` after that query in a preserved diagnostic.
- The shared readiness gate waits for two distinct completed neutral MVS frames before reset or guest operations. Pinned source explains the boundary: content load sends `CMD_EVENT_RESUME`, which calls `retroarch_menu_running_finished(false)` and sets `input_driver_flushing_input=2`; the runloop consumes neutral polls and suppresses hotkeys while flushing. This fixed the fresh-reader reset being consumed before input became ready.
- State capture waits past the observer's `S` marker for a new, fully parsed RASTATE file identity. Identity includes SHA-256, mtime, size, device and inode; a repeated capture with identical bytes is allowed when the file generation changes. The chosen A capture is bound to its file's MEM chunk and the exact R1 payload, rather than to an earlier slot-zero file or an S event alone.
- The final deterministic suite passes: python3 -m py_compile tests/libretro/retroarch_smoke.py tests/libretro/test_retroarch_smoke.py and python3 -m unittest discover -s tests/libretro -p test_retroarch_smoke.py (225 tests, one pre-existing skip).

## Actual frontend evidence

All current-source routes used RetroArch 1.22.2 on macOS 26.6.2 arm64 with these exact identities:

| Artifact | SHA-256 |
|---|---|
| RetroArch executable | `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65` |
| Production core | `ed37df1c62da39259d0922c6a255e487f5237dd6b006bf7c1c4dca126fc514fa` |
| Observed core | `01ec5aaa13d42ac49b35adaf3085f8ca8cf06d06a872b821553ab440c1b63c32` |
| Public save guest content | `9cefb11420e190f5902e8861f5becda1c63c7ccd988118d7d93dc814a1b36690` |
| Native witness | `81a9d49d579de76fc9960d04cab571b81c5f4ffeda22348843e1e76462000ee6` |

The actual command shapes were run sequentially, each with `--timeout 45`; private report and PID paths are intentionally omitted here:

```text
python3 tests/libretro/retroarch_smoke.py --retroarch /Applications/RetroArch.app --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route sram-policies --report <private>/sram-policies-ready2-state-identity-1.json --child-pid-file <private>/sram-policies-ready2-state-identity-1-child.pid --timeout 45
python3 tests/libretro/retroarch_smoke.py --retroarch /Applications/RetroArch.app --core build/owned-debug/glueyneo_libretro.dylib --observed-core build/owned-debug/glueyneo_libretro_observed.dylib --content build/owned-debug/public-save.gnmv --witness build/owned-debug/sdk_state_process --continuation-route periodic-save --report <private>/periodic-save-ready2-1.json --child-pid-file <private>/periodic-save-ready2-1-child.pid --timeout 45
```

### Historical SRAM restoration (`block_sram_overwrite=false`)

- The frontend-produced A state file is container SHA `78347a0853883a9e7f8d3e40a221717457a87b1b442e3f869881b3e616056209`, with MEM SHA `27ef5315e20818c0c0b0e19068242e26a113c82ebbe749d29cc835589f777066`. The exact load R1 payload matches that captured A MEM.
- After load, the complete post-load state file has the same container/MEM content and reports a fresh completed post-load save event. Effective guest readback and SRAM are both A.
- Actual Quick Menu **Undo Load State** (not Undo Save State) restores a distinct non-SRAM history and guest/SRAM B. Normal QUIT writes 65,536 bytes of raw B with SHA `55a6e039637fd5419a67fee81b980a343b134c53befb5295b19c8280ae68fe37`.
- A new frontend PID consumes B before writes: zero input mask, four neutral input observations, then clean exit. The final live state's B SRAM bytes match the on-disk raw SRAM.

### Preserve-current SRAM (`block_sram_overwrite=true`)

- The same captured A state and exact R1 A MEM are loaded. The completed post-load RASTATE has container SHA `81cc5b25082a5a7c5f58627094e56ba81c4f1978569b9c70fe1fc5cbff07d47c`, MEM SHA `617e7c9dca9b48e11c5ac5516af8bf0d6633d57949332848851ee2cadb79fad6`, guest readback A and SRAM B. The hybrid oracle is unchanged.
- Actual Undo Load produces distinct non-SRAM history while guest/SRAM stay B. The final 65,536-byte normal-exit B save has SHA `f6e73cb4eb932712f0e665d722636f5c98537bd904b1e942e539ed01e9172824`; a new frontend consumes that exact B before writes with zero input mask and four neutral observations.
- This is machine-history continuation with current SRAM retained. It is not exact historical continuation.

### Separate periodic save

`periodic-save-ready2-1.json` used autosave interval 1, no state operation, no Undo, and no external raw writer. The same owned writer PID changed the 65,536-byte raw file from A SHA `5a792691d249f640e4ad827b119298215cd7c358e302b223127eee46a2bbc198` to B SHA `55a6e039637fd5419a67fee81b980a343b134c53befb5295b19c8280ae68fe37` before exit while its PID was alive. The fresh reader (a distinct PID) consumed B with mask 0 and four input observations before writes. The A seed file remained unchanged; normal exit also wrote B.

### Focused control and witness limits

The development-only `focused-undo-control` route passed in 3.336 seconds with one owned process and no remaining RetroArch process. It performed actual load and Quick Menu Undo Load, then waited for three distinct neutral MVS audio callbacks after the menu-close/resume point before a fresh state save. The pre-QUIT state and raw writeback both contain B. This focused route skipped producer, both policy cases and fresh readers; it is control-loop evidence only.

The native witness at source revision `a452e880031d` passed 10 assertions over four frames and 811,012 cycles for a 224,113-byte state. This public save guest emits zero nonzero video bytes and zero nonzero PCM samples in that witness; no visual or audio output claim is made here.

## Coordinate mapping RED and correction

The retained window-mapping RED failed because `window_relative_point_to_global` did not exist. Its original traceback is preserved privately; the committed public copy redacts the personal checkout path. Manual oracle review found the record's wording “scales” was inaccurate: `kAXPositionAttribute` reports global screen coordinates with `(0,0)` at the menu-bar display's top-left, while `CGEventCreateMouseEvent` accepts global coordinates; Core Graphics documents the same top-left origin for global display points. The correct mapping adds the captured AX window origin to a window-local point and uses window size only for bounds validation. The unit examples check `(400,120)+(300,100)=(700,220)` and, after moving the window, `(400,120)+(500,250)=(900,370)`. No scale factor is warranted.

Primary references: [Apple `kAXPositionAttribute`](https://developer.apple.com/documentation/applicationservices/kaxpositionattribute), [Apple `CGEventCreateMouseEvent`](https://developer.apple.com/documentation/coregraphics/cgevent/init%28mouseeventsource%3Amousetype%3Amousecursorposition%3Amousebutton%3A%29?language=objc), and [Apple `CGGetDisplaysWithPoint`](https://developer.apple.com/documentation/coregraphics/cggetdisplayswithpoint%28_%3A_%3A_%3A_%3A%29?changes=_6&language=objc). This is a coordinate-contract correction, not proof that an HID click was delivered; the successful actual frontend routes use stdin command input.

## TDD Gate Compliance

The preserved RED records for menu dismissal ordering, owned-process click posting, global click posting, and moved-window mapping all return `RED_EVIDENCE_OK`; manual inspection confirmed the named target assertion failed for the intended behavior. The public copies preserve the test failure and redact personal paths; unmodified originals are retained privately. The corrected mapping record changes only the inaccurate expected-behavior description, not the captured failing output or exit code.

The implementation and focused suite were committed together in `d4a8d72f`. This is one integrated GREEN commit for both plan tasks because they share the frontend owner, startup boundary, file-generation waiter, and route validator; an intermediate half-route would not provide a usable or independently verified seam. Earlier RED commits are `edf0890d`, `8674c174`, `5beffa18`, and `705774f0`.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Drain the pinned startup input flush before guest control**
- **Found during:** Task 1, fresh-reader acceptance.
- **Issue:** One neutral frame allowed RESET to be consumed while the pinned frontend still had two input-flush polls active.
- **Fix:** Centralized readiness in `OwnedContinuationFrontend.ready()` and require two distinct completed neutral MVS video frames before guest commands or keyboard input.
- **Verification:** 225-test suite and both fresh-reader acceptance paths pass.
- **Files modified:** `tests/libretro/retroarch_smoke.py`, `tests/libretro/test_retroarch_smoke.py`.
- **Committed in:** `d4a8d72f`.

**2. [Rule 1 - Bug] Wait for completed state-file generation after serialization**
- **Found during:** Task 1, policy post-load/final-state assertions.
- **Issue:** The `S` observer marker precedes RetroArch's asynchronous chunked RASTATE file write, and an existing slot-zero file could be stale.
- **Fix:** Snapshot complete file identities before save and require a new bounded, parseable RASTATE/MEM afterward; bind the initial A file to the exact R1 payload. Identical payload bytes remain valid when file generation changes.
- **Verification:** Deterministic save-waiter tests and both policy routes pass.
- **Files modified:** `tests/libretro/retroarch_smoke.py`, `tests/libretro/test_retroarch_smoke.py`.
- **Committed in:** `d4a8d72f`.

**3. [Rule 1 - Bug] Correct the window-local mapping evidence oracle**
- **Found during:** Task 1, recovery from the original mapping RED.
- **Issue:** The evidence description said the local point should scale, while the expected tuples and Apple coordinate contracts require translation only.
- **Fix:** Corrected only the `expected` description to specify origin translation and local-bounds validation; preserved the original failing test output privately and the sanitized RED record publicly.
- **Verification:** The red-evidence classifier still returns `RED_EVIDENCE_OK`; arithmetic checked independently against Apple's primary API docs.
- **Files modified:** `06-04-04-red-window-relative-mapping.json`.
- **Committed in:** `d4a8d72f`.

### Plan recovery bookkeeping

The persisted `gsd-plan-head-before-06-04` ledger was stale from an earlier workstream/plan incarnation and included completed 06-01..03 plus unrelated history. It was corrected to the active plan start at 06-03 completion (`6284e774`) before measuring this plan's five commits. This does not change source history.

**Total deviations:** 3 auto-fixed correctness issues and 1 recovery bookkeeping correction.
**Impact on plan:** All task acceptance criteria pass at the pinned frontend identity. The two route tasks share one integrated GREEN commit; policy, undo and periodic acceptance evidence remain separate.

## Issues Encountered

- Earlier attempts exposed missing post-load and post-Undo save events, reader reset before startup readiness, and state-file completion races. All failed reports remain preserved privately; the route was rerun only after the source-backed fixes and passed at current code.
- Pinned RetroArch 1.22.2 terminated with exit `-11` after a diagnostic `GET_STATUS` query. The command is not used by the successful path.
- Focused route deadlines were bounded (15 seconds for the Undo handoff, 45 seconds for acceptance routes). No host capability blocker remains for the covered routes.

## Known Limits

- The actual frontend claim is limited to this macOS arm64 host and exact RetroArch 1.22.2/core/content/witness identities above.
- The preserve-current policy proves a hybrid machine/SRAM state and does not prove exact historical continuation.
- The plan covers the copy-allocation-success path; no guarantee is claimed for the upstream allocation-failure path.
- RetroArch's conventional raw SRAM file is not the native ACK protocol and does not establish crash-atomic persistence.
- Periodic save was exercised separately from state restore/undo. No concurrent autosave/state-operation race safety is claimed; the validator rejects the unsupported combination.
- The state-route native witness's future video and audio output is black/silent for this fixture; this run makes no nonzero audiovisual output claim.
- No actual HID-delivery claim relies on the coordinate helper. The frontend acceptance commands use the pinned stdin path with network commands disabled.

## Next Phase Readiness

Plan 06-04 is complete. Phase 06 remains incomplete: Plan 06-05 and whole-phase verification have not started, and no Phase 06 or release acceptance is claimed.

## Self-Check: PASSED

- Implementation files and all four path-sanitized RED JSON files exist.
- RED commits `edf0890d`, `8674c174`, `5beffa18`, `705774f0` and GREEN commit `d4a8d72f` are ancestors of the recorded plan head.
- Current-source Python suite passed 225 tests with one existing skip; bytecode compilation passed.
- Both actual SRAM policy routes and the separate periodic-save route passed with the identities and outcomes recorded above.
