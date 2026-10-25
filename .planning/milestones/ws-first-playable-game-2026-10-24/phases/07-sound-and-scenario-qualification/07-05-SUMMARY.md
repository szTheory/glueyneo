---
phase: 07-sound-and-scenario-qualification
plan: "05"
subsystem: audio
tags: [libretro, RetroArch, PCM, deterministic-replay, shared-desktop, headless, evidence-provenance]
requires: [07-03, 07-04]
provides:
  - Actual pinned frontend recorder, adapter totals and enabled-route observations
  - Common-history fire omission, mute and disabled-route controls with complete PCM replay
  - Fresh ten-role visual integration and passing music, fire and release predicates
  - Explicit unresolved physical audibility and recognizable-sound residual
affects: [07-07, phase-verification]
actuals:
  tasks: 2
  commits: 50
plan_head_after: 50bfdc45
tech-stack:
  added: []
  patterns:
    - Revalidate immutable actual audio observations before fresh visual integration
    - Keep acquisition, callback transfer, route and human sound judgments separate
key-files:
  created: []
  modified:
    - tests/libretro/retroarch_smoke.py
    - tests/libretro/test_retroarch_smoke.py
    - tools/mvs/qualify_local_boot.py
    - tests/mvs/test_mvs_qualification.py
    - tools/mvs/frontend_replay.py
    - tests/libretro/test_frontend_replay.py
key-decisions:
  - Replay the complete acquired boot/menu input history; omit only the intended firing interval.
  - Use explicit tracer/control modes for diagnosis and retain the full affected integration gate.
  - Reuse the four source-current actual audio traces through strict readers before ten fresh visual roles, with separate custom provenance.
  - Recorded PCM and an initialized route do not establish heard or recognizable music and effects.
requirements-completed: []
requirements-contributed: [SND-04, QUAL-02, QUAL-04]
coverage:
  - id: D1
    description: Actual frontend audio capture, adapter delivery, chip/input alignment and full PCM/RGB replay are bound to the selected normal content path.
    requirement: QUAL-02
    verification:
      - kind: e2e
        ref: "Pinned RetroArch1.22.2: normal/action trace; complete callback PCM/RGB replay; current-source receipt and route pass"
        status: pass
    human_judgment: false
  - id: D2
    description: Four actual audio roles preserve common input history and exact common music, with stage-appropriate omission, mute and disabled-route evidence; fresh visuals support causal fire and release.
    requirement: SND-04
    verification:
      - kind: e2e
        ref: "--frontend-audio-controls-only: exit0, four traces/pass and input-prefix/pass; independently reviewed custom continuation: ten fresh roles/60 captures, eight visual predicates/pass, music/fire/release/pass"
        status: pass
      - kind: integration
        ref: "qualification_runner; qualification_frontend_smoke; qualification_frontend_replay:3/3 in148.62s; frontend replay units15/15"
        status: pass
    human_judgment: false
  - id: D3
    description: Representative music and firing effects are physically audible and recognizable in the selected scene.
    requirement: SND-04
    verification:
      - kind: other
        ref: "Built-in pre-device recorder, current CoreAudio route and mute/disable controls attempted; no process-scoped physical speaker capture or bound listening judgment"
        status: unknown
    human_judgment: true
    rationale: "The recorder is upstream of device output and mute. Route initialization and byte-perfect transfer cannot prove physical audibility or semantic recognition. A brief normal-route listening observation identifying both music and firing effects remains useful."
  - id: D4
    description: Retained diagnostic evaluation is separate from new frontend observations and stale or mis-staged evidence is rejected.
    requirement: QUAL-04
    verification:
      - kind: integration
        ref: "Current affected CTest3/3; current frontend replay units15/15; exact rejected historical calibration probe preserved"
        status: pass
    human_judgment: false
duration: multiple resumptions; final visual continuation 21m52.904s
completed: 2026-10-24
status: complete
---

# Phase07 Plan05: Frontend sound and scenario evidence

**Pinned frontend audio controls and fresh visual integration pass, with physical audibility and recognizable sound explicitly unresolved.**

## Accomplishments

- Both tasks are complete within their evidence/classification scope. The actual normal content path has nonempty recorder PCM, separately checked adapter submitted/processed/discarded totals, initialized enabled-route evidence and complete callback PCM/RGB replay.
- The repaired paired input history passes: every required sampled mask matches; only the intended firing interval differs. Exact pre-action common music passes before additional route controls. Normal/action, normal/omission, muted/action and disabled/action each pass their stage-appropriate checks. A pre-device recorder may remain non-silent under mute or disabled output; no physical silence claim follows.
- Ten fresh visual roles produce60 bound captures, complete successful exits and passing scene, composition, RIGHT, LEFT, projectile, release, combined and scrolling predicates plus aggregate. The existing frozen sound evaluator reports music, fire, release and aggregate pass.
- All detailed media identities, input traces, chip rows, PCM, captures and reports remain ignored locally. No dependency, driver, permission setting, runtime API or emulation timing was added by this continuation.

## Task commits

Task01's production work is preserved through the existing tracer, recorder and adapter-total commits, including `2cf07c26`, `13483f67`, `b6cfbb9c`, `e49840bc` and `f0b9a560`. Task02's causal/replay work includes `dcd2fbb8`, `580ba07e`, `28d29ac6`, `77b40d33` and the focused debug repair `50bfdc45`. The plan-scoped evaluation resolver finds the prior task commits on this branch. This close-out does not repeat or relabel their earlier failed observations.

## Acquisition and provenance

The maintained audio-controls-only CLI completed successfully with four actual foreground roles. The subsequent visual acquisition used an independently reviewed private one-time orchestration driver. It substituted only the audio acquisition leaf with those exact four trace objects; the unchanged full runner re-read each through its current-source, contract, schedule, replay, capture-byte, PCM and chip-frame validators before acquiring all ten fresh visual roles. Source files, runtime, frozen criteria and schedules remained unchanged throughout acquisition.

This is a custom composition of previously acquired actual audio and fresh actual visual observations. It is not represented as a single simultaneous campaign or as a fresh canonical fourteen-window invocation. The private manifest binds the driver, input aggregate/traces, current sources/contracts and final report; owner-only0700/0600 permissions were verified. Final visual continuation elapsed1312.904seconds. No four audio windows were repeated. The post-run host inventory found no RetroArch process.

## Verification

- Maintained audio-controls-only command: exit0; four traces pass, input-prefix/branch pass, exact common music pass, capture/route/control status pass.
- Independent current trace-reader review: all four revalidate; normal pair and muted/disabled action histories match their required scenario inputs.
- Reviewed custom fresh visual continuation: exit0;10/10 roles complete,60 captures, eight predicates and aggregate pass; music/fire/release/aggregate pass.
- `ctest --preset owned-debug -R '^(qualification_runner|qualification_frontend_smoke|qualification_frontend_replay)$' --output-on-failure --no-tests=error`:3/3 pass in148.62seconds.
- `python3 tests/libretro/test_frontend_replay.py`:15/15 pass in0.731seconds.
- `python3 tools/verify_playable.py --check-docs`: passes at this close-out source; it retains its historical diagnostic gate name.
- Schema drift: no drift. Codebase drift: explicitly skipped, no STRUCTURE.md. Wave-wide integration initially passed78/79 in201.25s; the sole failed provenance gate and its repair are recorded below.

## Repairs and preserved failures

The detailed [checkpoint](07-05-CHECKPOINT.md) preserves failed recorder/focus, predicate, adapter-total, window-selection, clock-bound and unequal-input attempts. Source-qualified recorder parsing/finalization, complete output accounting and headless byte comparison repaired their respective harness faults. No failed recording was edited into success.

The current CPU event proof required159 rather than131 excess clocks; capacity remains812. The input debug proved the pinned frontend's neutral bootstrap and bounded zero-state replay, then the actual selected-game pair passed here. See the [resolved debug record](../../../../debug/resolved/phase07-frontend-input-prefix.md).

The frozen calibration-report retained-capture probe was rejected; it was not used as current visual acceptance. Two initial private-driver preflights rejected an over-strict comparison extending to unequal optional shutdown tails. The driver was corrected to compare the existing required scenario horizon, while the maintained reader still validates every captured callback, PCM byte and chip row. Current preflight passes. These were private orchestration changes, not evaluator or threshold changes.

Independent review found no criteria/freshness blocker. Its manifest-permission warning was resolved by running under umask077; the produced directory/file permissions were verified. Independent final outcome review passed20/20 manifest, permission, trace, source/contract and final-result checks. It remains distinct from the later phase-wide implementation/security review.

The full wave gate exposed a stale semantics-test source hash in the separate CPU state inventory. That entry still matched the pre-clock-repair test at `727c60fb`; exactly one inventory source hash differed, while runtime/core identity matched. Repair `dc8a734a` changes only that test hash and the source-manifest hash for the changed state-inventory file. The initial78/79 gate and the intermediate state-only repair failure remain preserved. The final inventory/mutation/semantics selection passed3/3 in0.29s. No oracle, test behavior, runtime or frontend source changed.

## Remaining physical/subjective evidence

Actual audio recording, callback transfer, initialized route and causal guest/chip/visual correlation are machine-supported. Physical audibility and recognition remain unknown. The existing recorder is upstream of device output; no new virtual driver or broad system recording was installed. If the later phase assessment still requires it, the minimum useful observation is brief normal-route listening that identifies both scene music and firing effects. A generic earlier statement that sound was heard is not upgraded into that exact judgment.

Plan completion does not close SND-04, requirement acceptance or named UAT. All six Phase07 requirements remain Pending for phase assessment and the preserved residual.

## Next action

Plan07-05 is complete2/2. Phase07 is incomplete6/7. Plan07-07 now has its required frontend and installed-consumer evidence and can execute inside the currently authorized execute-phase step. Named verify-work/UAT, shipping, publication and the next phase remain separate user-directed boundaries.

## Self-Check: PASSED

Both task criteria are covered by current actual machine evidence and honest residual classification. The exact custom acquisition route and all unsuccessful probes are distinguished from canonical CLI and acceptance evidence. Existing production commits are reachable; private evidence is not staged or published.
