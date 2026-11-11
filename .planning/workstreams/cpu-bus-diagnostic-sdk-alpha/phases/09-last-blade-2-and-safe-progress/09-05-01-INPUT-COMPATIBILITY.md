# Phase 09 Plan 05 Task 01: Input Compatibility Evidence

## Latest development refresh — 2026-11-11

At38f49e27 the fresh actual input/state transport proof passes47.696seconds and strict raw validation passes; readiness/four CTests pass28.022seconds with pin checks before/after. Records: build/phase09/input-compat-1225543f0ffa451ba1cde64f482f8ef4/ and readiness-6629cd44f0554fd1b6ccbd7a029ad734/. The overlay pointer build/phase09/current_overlay.txt identifies this fresh run's private settings. No foreground or OS keyboard input was used.

Task02 fixed route passes75.033seconds; action audio passes, but omission stalls before its action program and times out. Follow09-05-CHECKPOINT.md for the preserved failure, two diagnostic-only attempts, locked-session evidence and current environment hold. Both actual09 continuation/policies remain unrun at this repaired source. The separate public frontend build now passes and can change bound importer bytes; current-source reuse requires strict raw identity validation, never relabeling an old pass. Native retries wait for an unlocked session after both frozen Phase 09 and approved Phase 08 profiles stalled. This Task01 result is evidence for its recorded identities, not Phase09/FRONT04 completion.

Current refresh: 2026-11-11. Historical evidence below is retained.

## Latest ordered refresh

At helper source e11d5684, readiness and the actual no-focus input/state compatibility proof passed, followed by the fixed route, state preparation, matched action/omission callback audio, and finalize/audio validation. Strict receipt validators passed, and the owned frontend set was empty after the run. The original core pair, selected inputs, configuration, schedules, and caps were preserved. No foreground activation or OS keyboard input was used.

The later actual continuation/policies run failed after 18.405 seconds at the `audio-frames` check, before policy execution. The failed output remains preserved at `build/phase09/continuation-policies-de35787da4544b45b29fee23e7487ce9/`. Its final exporter output contains 72 consecutive complete chip rows that pass the unchanged strict parser and are newline terminated. Diagnosis found a live read of the append-only log could end at a partial final row.

A two-file harness repair now buffers/retries only an unterminated final line for live reads; newline-terminated rows still go through the original strict parser. Final audio parsing and all source-bound gates remain strict. The focused security recheck passes; commit remains pending. The e11d5684 compatibility receipt is valid for that revision only; the shared harness source change requires a fresh ordered source-bound run after commit. Plan 09-05, FRONT-04, and Phase 09 remain incomplete.

## Earlier refresh details (superseded by the ordered refresh above)

The earlier 2026-11-11 input/state run completed in 45.941 seconds, with strict saved-receipt validation. Its actual invocation/source/PID/start/log/completion records are retained at `build/phase09/input-compat-95247bacca6d4b9d846a707c7a2d4708/`. The no-focus run checked scheduled P1/P2 samples, distinct-process state transport, a separate suffix, and independent guest/video/PCM/time comparisons.

The associated isolated configure/build, four required CTests, pin preflight, and LB2 frontend contract suite also passed. Their records remain at `build/phase09/readiness-953658501ab6453f8636f9f3bf9883ee/`; no compatibility identity or cap was changed.

### Retained November10 result

The actual input-compatibility tracer passed on the pinned Last Blade 2 ZIP,
BIOS, frontend and ordinary/observed core pair at source revision
`5a4fcae54be7`. The strict no-launch receipt validator also passed. This is a
source-bound Task 01 result; it does not finish Plan 09-05, FRONT-04 or Phase
09. The result must be refreshed if Phase 08 changes the shared frontend helper
or other evidence-owning source before Task 02 begins.

## Preparation and verification

- The older retry24 manifest and output were preserved. A new ignored,
  owner-only manifest records the current `retroarch_smoke.py` digest
  `852bd897980dfccad690344c7a5802f61ae11ba5c7f44b7296fa759d499c1402` and
  route-tool digest
  `95c86ab11854807a1bb68c8c30b491c917ad912af412bf9316a5c66091a194ec`:
  `local/qualification/phase09/task01-input-compat-20261110T180403Z-380665bf49-manifest.json`.
- The ordinary and observed core, game ZIP and system BIOS hashes were
  independently checked against the manifest. The isolated preset preflight
  passed before and after build and before each actual attempt. The pinned
  frontend/core/media identities were not changed.
- `owned-debug-isolated` configure took 0.84 s; only `sdk_state_process` was
  built, with two workers, in 0.52 s. The pinned core directory was not a build
  output.
- The four focused CTest suites passed in 27.65 s total. The native LB2 profile
  admission check passed for eight regions with seven assertions.
- A 0.017 s native diagnostic export reported source revision
  `5a4fcae54be7`, source-content digest
  `171dbd080b97daab0cf992972e1218212c65cbc7a915e96eb92d8cd7f29ca08d`,
  `Debug`, and sanitizer `NONE`. These matched the current Git revision and
  the CMake source-content identity recomputed from its configured file set.
  Its payload, trace and bounded log are private under
  `local/qualification/phase09/task01-native-metadata-20261110-dcf8ab060e/`.
  The first probe parser expected the local-result tag; the raw export used the
  regular state-result tag. The log was parsed correctly without rerunning the
  export.

## AppKit launch failure and bounded retry

The first fresh no-focus attempt used the sandboxed launch path and retained a
`blocked_or_unknown` receipt in
`local/qualification/phase09/task01-input-compat-20261110T180403Z-380665bf49/`.
RetroArch exited with `SIGABRT` (`-6`) during AppKit application registration,
before guest execution; it produced no frontend log or process output, and the
owned RetroArch process set was empty after cleanup. The matching macOS crash
record showed the faulting thread through `_RegisterApplication`,
`GetCurrentProcess` and AppKit's aggregate UI mode check. The failure receipt
was kept unchanged.

Using that evidence, the same no-focus command, configuration, inputs, pins and
120-second per-process / 3,600 guest-frame / 3,660 frontend-frame limits were
run through a narrowly scoped process-launch escalation with a new output
directory. No activation, keyboard posting, CUA binding or OS permission change
was used. The actual invocation passed in 50.86 s:

`local/qualification/phase09/task01-input-compat-escalated-20261110T185049Z-0dd76a54b0/`

The exact 1,214 scheduled two-port samples matched in order. RetroArch 1.22.2
confirmed BSV playback and replay-slot support. The process-local pause/frame
progression recovery was confirmed; capture was neutral, replay halted before
the next guest frame, and the exporter was reaped after saving. A distinct
importer process completed state load. The four requested suffix masks
`[32, 0, 64, 0]` matched exactly. Independent reset-prefix and restored
callback comparisons agreed on 811,008 emulated cycles, 6,487 nonzero audio
samples and 666,492 nonzero video bytes. The strict no-launch validator passed
against all retained raw files. The post-run owned RetroArch process set was
empty.

## Next action

After the live-snapshot repair passes independent review and is committed,
refresh the source-bound evidence in order: readiness, input/state
compatibility, route/state preparation/audio/finalize, then continuation and
all policies, with strict validation at each stage. Do not reuse the preserved
failure as a pass or mark the plan or phase complete before all gates pass.
