---
phase: 15-regression-controls-and-official-v0-4-release
plan: 03
subsystem: regression-controls
tags: [lb2, retroarch, continuation, sram-policy, isolation, sanitizer, private-evidence]

requires:
  - phase: 15-01
    provides: frozen control HEAD c14f7841 and the official-release boundary
  - phase: 15-02
    provides: fresh phase15 LB2 route/audio manifests, the repaired route tool, and the input-compatibility control
  - phase: 09
    provides: accepted LB2 route/audio/continuation/policies contracts
provides:
  - passing LB2 route, matched audio, fresh-process continuation and both SRAM policies at the current HEAD with strict no-launch validation
  - passing dedicated per-instance isolation CTests and the ASan/UBSan sanitizer lane
  - preserved known TSan sdk_isolation and mvs_import_fuzz_corpus bounded-timeout limits
  - path-free public-bound evidence and a consolidated control summary
affects: [15-04, 15-05]

actuals:
  tokens: 5392
  tasks: 3
  commits: 0
  plan_head_before: 42755605c94330c303472a915cc7ef8cb7f48f93
  plan_head_after: 42755605c94330c303472a915cc7ef8cb7f48f93

tech-stack:
  added: []
  patterns:
    - Byte-identical phase09 manifest copy for the task01 audio-binding path contract
    - Rebuild the isolated native witness at the current HEAD before fresh-state controls
    - Re-acquire input-compatibility after a witness-digest change
    - Public-bound path-free scan with private-only tool-contract fields recorded separately

key-files:
  created: []
  modified: []

key-decisions:
  - "Used a byte-identical private copy of the phase15 route manifest under local/qualification/phase09 because the audio binding validator requires the task01 manifest under that root."
  - "Rebuilt build/owned-debug-isolated/sdk_state_process at HEAD 42755605; the 15-02 binary embedded fcdd4824 and failed the source-revision assertion."
  - "Re-acquired input-compatibility in phase15-input-compat-run4 because the runner rebuild changed the receipt's independent_state_runner_sha256."
  - "Accepted the TSan sdk_isolation 60-second timeout and the mvs_import_fuzz_corpus 180-second timeout as known environmental/pre-existing limits; the dedicated isolation CTests and the ASan/UBSan lane are the isolation evidence."
  - "Public-bound evidence is path-free; the audio receipt shared_screenshot_directory and task01 binding path fields are private-only tool-contract fields under ignored local/."

patterns-established:
  - "Witness rebuild ordering: rebuild the isolated runner at the exact control HEAD, then re-acquire every receipt whose source identity binds its digest."
  - "Private-only path fields: scan public-bound evidence; record absolute tool-contract fields in ignored receipts without copying them into any public/tracked sink."

requirements-completed: [REG-01]

coverage:
  - id: D1
    description: "LB2 route passes at the current HEAD with strict no-launch receipt validation."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "python3 tools/mvs/qualify_local_lb2.py --mode route ... (pass 55.71 s; validate 0.25 s)"
        status: pass
    human_judgment: false
  - id: D2
    description: "Matched LB2 audio passes with strict validation."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "phase15-audio-run3/lb2-audio.json (pass; audio 161.58 s; finalize + validate pass)"
        status: pass
    human_judgment: false
  - id: D3
    description: "Fresh-process continuation passes with strict validation."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "phase15-audio-run3/lb2-fresh-continuation.json (pass; 241.44 s; validate 6.60 s)"
        status: pass
    human_judgment: false
  - id: D4
    description: "Both SRAM policies pass with strict validation."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "phase15-audio-run3/lb2-fresh-policies.json (pass; 419.54 s; validate 4.18 s)"
        status: pass
    human_judgment: false
  - id: D5
    description: "Dedicated per-instance isolation CTests and the ASan/UBSan lane pass."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "ctest -R '^(sdk_state_isolation|mvs_lb2_isolation_contract)$' (pass 7.53 s / 12.02 s)"
        status: pass
      - kind: integration
        ref: "build/sdk-asan-ubsan/sanitizer-control/report.json (13/13 pass, 579,646 assertions)"
        status: pass
    human_judgment: false
  - id: D6
    description: "Known bounded-timeout limits and the known sdk_state_process failure are recorded honestly and preserved."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "build/phase15/sanitizer-tsan-first-failure.log (sdk_isolation 60.41 s timeout); build/phase15/sanitizer-asan-fuzz-first-failure.log (mvs_import_fuzz_corpus 180 s timeout); sdk_state_process process-exchange sdk-state"
        status: fail
    human_judgment: true
    rationale: "The two timeouts and the sdk_state_process failure are accepted known environmental/pre-existing limits; the isolation claim rests on the passing dedicated CTests and ASan/UBSan lane, and a human accepted the documented exception."
  - id: D7
    description: "Public-bound evidence is path-free; private-only tool-contract fields are documented and never enter a tracked sink."
    requirement: REG-01
    verification:
      - kind: integration
        ref: "private_paths.scan_public over control-summary, MSX report/state, route/input-compat/continuation/policies receipts"
        status: pass
    human_judgment: false

duration: "~46min"
completed: 2026-12-16
status: complete
---

# Phase 15 Plan 03: Last Blade 2 route, audio, continuation, policies and isolation controls Summary

**The accepted Last Blade 2 route, matched audio, fresh-process continuation and both SRAM policies pass at HEAD 42755605 with strict no-launch validation, alongside passing dedicated isolation CTests and the ASan/UBSan lane; the TSan `sdk_isolation` and `mvs_import_fuzz_corpus` bounded timeouts are preserved as known limits.**

## Performance

- **Duration:** ~46 min
- **Started:** 2026-12-16T01:49:49Z (fresh host-readiness record)
- **Completed:** 2026-12-16T02:35:27Z
- **Tasks:** 3/3
- **Tracked files modified:** 0 (all control evidence is ignored private evidence)

## Accomplishments

- Re-ran the accepted LB2 route at the current HEAD: pass in 55.71 s; the strict no-launch receipt validator passed in 0.25 s.
- Re-ran matched LB2 audio in `phase15-audio-run3`: pass in 161.58 s; finalize and the strict audio validator passed.
- Re-ran fresh-process continuation: pass in 241.44 s; the strict validator passed in 6.60 s.
- Re-ran both SRAM policies (`restore-history`, `preserve-current`): pass in 419.54 s; the strict validator passed in 4.18 s.
- Re-acquired input-compatibility at the current HEAD in `phase15-input-compat-run4` after the isolated witness rebuild: pass in 173.82 s; the strict validator passed.
- Passed the dedicated per-instance isolation CTests: `mvs_lb2_isolation_contract` 12.02 s and `sdk_state_isolation` 7.53 s.
- Passed the ASan/UBSan sanitizer lane: 13/13 tests, 579,646 assertions.
- Wrote a path-free `build/phase15/control-summary.json` covering the MSX and LB2 outcomes, identities, receipts, preserved failures and known limits.
- Preserved every failed or incomplete attempt: the first audio binding preflight, the stale-witness continuation, the superseded input-compatibility receipts, and both sanitizer timeouts.
- Reaped all task-owned frontends; no RetroArch process remains; task-owned archive-lifecycle scratch was removed.

## Task Commits

No tracked task commits: Tasks 1–3 produced only ignored private evidence (`local/qualification/`, `build/phase15/`, `build/owned-debug*`). The plan metadata commit follows this summary.

## Files Created/Modified

No tracked source, tool or test file was modified. Private evidence:

- `local/qualification/phase09/phase15-route/` — route receipt, captures, work tree.
- `local/qualification/phase09/phase15-audio-run3/` — audio, continuation and policies receipts plus the audio binding.
- `local/qualification/phase09/phase15-input-compat-run4/` — re-acquired input-compatibility receipt and report.
- `local/qualification/phase15/` — run2/run3 audio manifests, derived overlays, and the phase09 route-manifest copy.
- `build/phase15/control-summary.json` — path-free consolidated outcomes and identities.
- `build/phase15/sanitizer-*-first-failure.log` — preserved sanitizer failures.
- `build/owned-debug-isolated/sdk_state_process` — rebuilt at HEAD 42755605.

## Decisions Made

- The audio binding validator requires the Task-01 manifest under `local/qualification/phase09/`; used a byte-identical private copy of the 15-02 phase15 route manifest and a derived overlay. The original phase15 overlay and manifest remain unchanged.
- Rebuilt `build/owned-debug-isolated/sdk_state_process` at HEAD 42755605 because the 15-02 binary embedded `fcdd4824` and the fresh-state source-revision assertion rejected it.
- Re-acquired input-compatibility because the witness rebuild changed `independent_state_runner_sha256`, invalidating the 15-02 run3 receipt. The 15-02 run3 receipt remains preserved as historical evidence.
- Used the dedicated isolation CTests and the ASan/UBSan lane as the isolation evidence. The TSan `sdk_isolation` timeout (60.41 s at the unchanged 60 s bound) and the `mvs_import_fuzz_corpus` timeout (180 s, known pre-existing) are recorded as known environmental limits, not as passes.
- The audio receipt `identity.shared_screenshot_directory` and the task01 binding `task01_manifest_path`/`task01_output_dir` fields are absolute by the tracked tool contract. They remain in ignored `local/` evidence and were not copied into any public or tracked sink; the public-bound evidence is path-free.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Audio binding rejected the phase15 manifest path**
- **Found during:** Task 2 (first audio attempt)
- **Issue:** `task01_audio_start_binding` requires the Task-01 manifest under `local/qualification/phase09/`; the 15-02 manifest lives under `local/qualification/phase15/`, so the run failed `task01-route-reference-path-invalid` before launch.
- **Fix:** Created a byte-identical private copy of the route manifest under `local/qualification/phase09/` and a derived run2 overlay; preserved the failed `phase15-audio` receipt and binding.
- **Files modified:** private `local/qualification/` artifacts only.
- **Verification:** prepare returned `ready`; audio and binding finalize passed.

**2. [Rule 3 - Blocking] Stale isolated witness invalidated continuation**
- **Found during:** Task 2 (continuation, `phase15-audio-run2`)
- **Issue:** `build/owned-debug-isolated/sdk_state_process` embedded `fcdd4824e4db` while HEAD is `42755605`; the independent reset-prefix supervisor failed `sdk.state.local.exporter-source-configuration-evidence`, reported as `independent reset-prefix result is missing or duplicated`.
- **Fix:** Rebuilt the isolated runner at HEAD 42755605 (digest `c230ac8f…`) and retried the full sequence in `phase15-audio-run3`.
- **Files modified:** private build artifact only.
- **Verification:** the native supervisor reported `outcome: pass`, `source_revision: 42755605c943`; continuation and both policies passed with strict validation.

**3. [Rule 3 - Blocking] Witness rebuild invalidated the input-compatibility receipt**
- **Found during:** Task 3 (five-validator revalidation)
- **Issue:** the 15-02 `phase15-input-compat-run3` receipt bound `independent_state_runner_sha256: 14653170…`; the rebuild changed it to `c230ac8f…`, so the strict validator rejected the receipt contract.
- **Fix:** Re-ran input-compatibility at the current HEAD in `phase15-input-compat-run4` (173.82 s, pass) and validated it strictly. The 15-02 run3 receipt remains preserved.
- **Files modified:** private evidence only.
- **Verification:** all five validators pass: input-compatibility, route, audio, continuation, policies.

### Accepted Known Limits (human-approved)

- **TSan `sdk_isolation`:** timed out at 60.41 s against the unchanged 60 s child bound, twice (full suite and focused retry). The signature is the bounded timeout, not an assertion or correctness failure. The dedicated `sdk_state_isolation` and `mvs_lb2_isolation_contract` CTests pass, as does the ASan/UBSan lane; the TSan lane is recorded as a known environmental limit and is not used as isolation evidence. Log: `build/phase15/sanitizer-tsan-first-failure.log`.
- **`mvs_import_fuzz_corpus`:** timed out at 180 s in the sanitizer audio-call aggregate, matching the project's recorded pre-existing limit. Log: `build/phase15/sanitizer-asan-fuzz-first-failure.log`.
- **`sdk_state_process`:** failed with the known `process-exchange sdk-state` signature (`sdk.state.seeded.supervisor-forwards-initial-sram-and-retains-paired-proof`). It is not used as isolation evidence.
- **Private-only absolute fields:** the audio receipt `identity.shared_screenshot_directory` and the task01 binding path fields are tool-contract fields in ignored private receipts. The public-bound scan (control summary, MSX report/state, route, input-compat, continuation, policies receipts) is path-free.

---

**Total deviations:** 3 auto-fixed (all blocking, private-evidence/setup only) plus the human-approved known-limit disposition. No tracked contract, receipt schema, golden or threshold changed; the 15-02 harness repair was not reopened.

## Issues Encountered

- The first audio attempt failed before launch on the task01 manifest path contract; preserved under `phase15-audio/`.
- The first continuation attempt failed on the stale isolated witness; preserved under `phase15-audio-run2/`.
- The 15-02 input-compatibility receipt went stale after the witness rebuild; the re-acquired run4 receipt is current.
- The TSan and fuzz bounded timeouts are recorded above and preserved. The dedicated isolation CTests and ASan/UBSan lane are the isolation evidence.

## Known Stubs

None.

## Threat Flags

None. The controls add no network endpoint, auth path, file-access pattern or schema change; the private receipts and media remain ignored and path-free on the public-bound evidence.

## Next Phase Readiness

- REG-01 evidence is complete: LB2 route/audio/continuation/policies, MSX route/state from 15-02, and dedicated per-instance isolation CTests plus the ASan/UBSan lane.
- 15-04 can proceed with the protected PR and CI at the tested head. The known TSan/fuzz bounded timeouts and `sdk_state_process` failure are recorded for the CI/known-limit disposition; no bound was relaxed.
- The private-only absolute fields in the audio receipt/binding remain ignored; do not copy them into any public or tracked sink.

---

*Phase: 15-regression-controls-and-official-v0-4-release*
*Completed: 2026-12-16*

## Self-Check: PASSED

- SUMMARY.md exists.
- No tracked task commits are expected; all control evidence is ignored private evidence.
- All five LB2 strict validators pass.
- The dedicated isolation CTests and ASan/UBSan lane pass; TSan and fuzz timeouts are preserved and documented.
- Public-bound evidence is path-free; no task-owned RetroArch process remains.
