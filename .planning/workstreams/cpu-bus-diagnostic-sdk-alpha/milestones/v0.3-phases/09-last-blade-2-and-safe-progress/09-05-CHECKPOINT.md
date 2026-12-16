# Phase 09 Plan 05 Checkpoint

## Fresh re-acquisition at 1b83e438: importer bound measured; continuation still fails at observations — 2026-12-11

Authorized resume ran at source/HEAD
`1b83e438e7c618a8c0d9c4ba1a55b43ab9cea84a` (the owner-approved ceiling repair;
the earlier 256-bound failure remains preserved and is not relabeled). No
tracked source, cap, input, VSync-on Phase09 profile or no-focus rule changed
during this run.

Preparation:

- Immutable pin preflight passed before and after the isolated witness refresh.
  Only `sdk_state_process` and `sdk_save_process` were rebuilt in
  `build/owned-debug-isolated`; the tiny public diagnostic export validated
  `source_revision=1b83e438e7c6`, source-content digest
  `3fb514a0687318df10bf29666a2d7de3129396cf8ea2ccb89948688ce71b2a87`,
  `Debug` and sanitizer `NONE`. Record:
  `build/phase09/witness-refresh-1b83e438-8d16ed1339184ed8a28d197a394920be/`.
- Fresh no-replace route/audio/compatibility manifests were allocated and
  strictly loaded; `build/phase09/current_overlay.txt` now names
  `local/qualification/phase09/current-20261211T035000Z-59768e6e1299.env`.
  Output roots were fresh and empty apart from the allocator's
  `shared-screenshots` directory.
- Prelaunch guard passed: session available/on-console/unlocked, zero
  RetroArch processes, strict manifests, empty output roots, pin check.
  Record:
  `build/phase09/prelaunch-guard-1b83e438-084fcfb4c5784a1ab2ab0c5a7ee1bdef/`.

Results at that source:

- Input compatibility actual passed in 46.538 s and its strict no-launch
  validator passed in 0.259 s. Wrapper:
  `build/phase09/input-compat-strict-fc886f9fdb084ec7850f8d9953522f03/`.
- Route/audio campaign passed every stage: route 48.401 s, validate-route
  0.302 s, prepare 0.322 s, audio 150.718 s, finalize 3.230 s, validate-audio
  2.988 s; owned frontend set empty after each stage. Wrapper:
  `build/phase09/route-audio-12d9befc1ab74238ac62a3ff8f512f40/`. Receipts
  `lb2-route.json` and `lb2-audio.json` report `status: pass`.
- Continuation then failed after 217.579 s with exit code 1 at stage
  `observations`, reason `frontend exited before capture evidence`
  (`drain` -> `_wait_mvs_event` -> `_run_private_state_transaction` ->
  `run_private_state`). Wrapper:
  `build/phase09/continuation-policies-sampled-25d34bb37d844d418cf9369ed70a809f/`.
  Private root:
  `local/qualification/phase09/current-20261211T035000Z-59768e6e1299-audio/fresh-state-private/phase09-continuation-aacdfdfebdc84230947d1594/`
  (`result.json` sha256 `3cc64fe945fccbd9857a4dc89b88656f414394e0cb5d0d57c4b298cad45c8f7e`;
  `continuation-failure.log` sha256
  `619481de69c8a0be007b748cf4ade7d86cfc7b235842f96d145d3b808b656b3f`).

Measured importer bound/exit evidence (recorded in
`build/phase09/continuation-policies-sampled-25d34bb37d844d418cf9369ed70a809f/importer-bound-evidence.json`):

- The live importer process (PID 98833) was observed with the exact launch
  argv ending `--max-frames=3660`; the effective frame limit was 3660, not
  256. The importer ran from about 22:57:52 to 22:58:58 UTC (about 66 s), so
  the full bound was consumed.
- The final importer log contains `continuation S` at lines 92 and 95,
  `continuation R` at line 97, and `continuation X 0` at line 1280, followed
  by a clean unload. The log is 518,786 bytes / 1,288 lines.
- The harness at 1b83e438 does not retain the importer process return code on
  this failure path; cleanup reaps it after the observation failure. The clean
  unload sequence is consistent with a normal `--max-frames` exit, but the
  exact code is not measured and is not claimed.
- The passing input-compatibility importer in the same run wrote a
  3,143,697-byte dense log with `continuation R` at line 102 and observed it
  live. The continuation importer's paused 518,786-byte log exposed `R` only
  at/after exit. This points to frontend log buffering/flush visibility for
  the restore marker, not the frame ceiling: raising 256 to 3,660 delayed the
  same failure but did not make the marker observable live.

No policies or final validators ran; the continuation receipt is a preserved
failure, not acceptance. All owned frontends were closed after the stage. No
09-05 SUMMARY exists.

**Next decision (required before another actual).** The measured bound
evidence disproves the frame-ceiling hypothesis as the sole cause. A bounded
repair must make the fresh importer's restore marker observable while the
process is alive (for example, a flushed observation channel or an equivalent
source-supported wait), with a generated regression and independent review,
before any new manifests or re-acquisition. Do not raise the frame bound
again. Re-acquisition must restart from input compatibility in dependency
order on the repaired source.

Plan 09-05, FRONT-04 and Phase 09 remain incomplete. Phase 08 remains 41/42
at its historical identity with DEL-07 publication open; Phase 10 remains
blocked by both phases.

## Approved bounded repair: fresh importer frame ceiling — 2026-12-11

The owner approved raising only the fresh continuation importer's frontend-frame
allowance from 256 to the established 3,660 ceiling, which the compatibility
importer already uses (`tools/mvs/qualify_local_lb2.py MAX_FRONTEND_FRAMES`).
The prior 256 value is below the observed startup/restore sequence (~8 s at
~59 fps) and is the **leading inferred cause** of the false `frontend exited
before capture evidence` failure; the exact importer exit code and max-frames
marker were not retained. Record them during re-acquisition so the hypothesis is
evidence-backed. No input, VSync, focus, guest-frame or strict-validator
allowance changed.

- `tests/libretro/retroarch_smoke.py`: added
  `CONTINUATION_IMPORT_FRAME_CEILING = 3660` and passed it to the fresh
  importer; the exporter's existing bounded `min(8192, capture_sequence +
  PROCESS_LOCAL_PAUSE_LEAD_FRAMES)` path is unchanged.
- `tests/libretro/test_retroarch_smoke.py`: the generated regression binds the
  ceiling to the route's `MAX_FRONTEND_FRAMES`; the two transaction assertions
  pin the actual importer call site. The re-acquisition, not the unit test,
  proves the bound covers the real startup/restore/suffix work.
- Full `test_retroarch_smoke` suite: 390 tests pass (1 skipped).
- Independent review: APPROVE WITH NOTES; the path-dependence and
  over-specified source-text checks were fixed in this commit, and this
  section now records the cause as inferred rather than measured.

Next: refresh the isolated `sdk_state_process`/`sdk_save_process` witnesses at
this commit, re-allocate fresh no-replace manifests, and re-acquire in
dependency order: compatibility -> route/audio/finalize -> continuation/both
policies -> all five strict validators. The earlier failed continuation receipt
remains preserved and is not relabeled. If re-acquisition still fails at
observations, do not raise the bound again without the exit-code/frame-limit
evidence.

## Fresh continuation stopped at the importer frame bound — 2026-12-10

Authorized resume ran at current source `8a9d0cf90ccbd5cb023e7fa50510f9ed169fd0a1`
(the pause commit; source content unchanged from `5292b45c`). Native
`sdk_state_process`/`sdk_save_process` witnesses were rebuilt only in
`build/owned-debug-isolated` after pin preflight, and their diagnostic export
validated `source_revision=8a9d0cf90ccb`, the unchanged source-content digest,
`Debug` and sanitizer `NONE`; pin preflight passed again afterward. Record:
`build/phase09/witness-refresh-pause-8a9d0cf9-3a9183108044440386f54711997d06ec/`.
The pre-pause binaries remain preserved under `build/phase09/pause-20261112/`.

Session readback immediately before launch was available/on-console/unlocked and
no RetroArch was running. Results at that source:

- Input compatibility actual passed in 45.248 s and its strict no-launch
  validator returned `LB2_INPUT_COMPATIBILITY {"outcome":"pass"}`.
  Wrapper: `build/phase09/input-compat-1ae9d297e57640f18f676eb88c240f08/`.
- Route/audio campaign passed every stage: route 52.489 s, validate-route
  0.762 s, prepare 0.941 s, audio 143.646 s, finalize 3.232 s, validate-audio
  2.734 s; owned frontend set empty after each stage.
  Wrapper: `build/phase09/route-audio-3c79265b89ee4e4f95a31f1c360bc762/`.
  Receipts `lb2-route.json` and `lb2-audio.json` both report `status: pass`.
- Continuation then failed after 105.089 s. Receipt
  `local/qualification/phase09/current-20261112T051556Z-e8c49da44d4b-audio/lb2-fresh-continuation.json`
  records `status: fail`, `stage: observations`, reason
  `fresh-state-frontend-route-blocked`; private result
  `fresh-state-private/phase09-continuation-66fe8a96f8af44759815058b/result.json`
  records `reason: "frontend exited before capture evidence"` with frames
  `drain -> _wait_mvs_event -> _run_private_state_transaction -> run_private_state`.
  Wrapper: `build/phase09/continuation-policies-6c3cc880ed6b47799b943bd2c3cab91c/`.

The exporter completed and the fresh importer loaded the copied state: the
importer log emits `continuation R 224113 6 1216516`, then the complete state
memory dump, then a clean unload. File times show the importer launched about
22:28:07, saved its startup state at 22:28:11, and exited at 22:28:15. The
harness created that importer with `frame_limit=256`
(`tests/libretro/retroarch_smoke.py`, `_run_private_state_transaction`), while
the exporter uses `min(8192, capture_sequence + PROCESS_LOCAL_PAUSE_LEAD_FRAMES)`
(about 3,613) and the input-compatibility importer uses the established 3,660
frontend allowance. Display frames run at the measured ~59 fps, so 256 frames is
about 4.3 s; the importer's own startup/restore sequence takes about 8 s and
exhausts the bound before the harness observes the restore event. The exact
importer exit code and a max-frames marker were not retained, so this cause is
inferred from the clean unload, the emitted R event, the file timings and the
code path; it is not proven by a recorded exit code.

No source, cap, input, VSync profile or focus behavior was changed. Policies and
the five final validators did not run; the continuation receipt is a preserved
failure, not acceptance. No owned frontend remains. All old receipts and failed
roots are untouched.

**Next decision (required before another actual).** The plan requires a separate
decision for a cap change and the resume instructions require preserving the
original caps. The leading repair is to raise only the fresh importer's frontend
frame allowance from 256 to the existing 3,660 ceiling (not a new allowance),
add a generated regression that proves the bounded startup/restore/suffix work
fits and never exceeds the accepted allowance, obtain independent review, then
re-allocate fresh no-replace manifests and re-acquire in dependency order:
input compatibility -> route/audio/finalize -> continuation/both policies -> all
five strict validators. A bounded diagnostic that first records the importer exit
code/frame-limit marker is the alternative if the cause must be proven before
authorizing the repair. Neither action is authorized by this checkpoint.

Plan 09-05, FRONT-04 and Phase 09 remain incomplete; no 09-05 SUMMARY exists.
Phase 08 remains 41/42 at its historical identity with DEL-07 publication open,
and Phase 10 remains blocked by both phases.

## Explicit user-requested pause — 2026-11-12T14:59:51.877Z

User explicitly paused on 2026-11-12. This overrides prior text saying root continues or waits for unlock. Stay paused even if the Mac becomes available; resume only when the user invokes resume/continuation. The last session readback was locked; no new lock-state probe was run during pause. RetroArch is not running and all delegated workers are terminal.

The pause commit changes HEAD. Current native witnesses are stamped5292b45c, so they are stale for post-pause HEAD. Their binaries and metadata are preserved under build/phase09/pause-20261112/. On authorized resume, inspect the scoped HANDOFF.json and .continue-here.md, preserve all old evidence, check immutable core pins, configure/build only isolated sdk_state_process and sdk_save_process (two jobs), and validate the tiny public diagnostic export against then-current HEAD/source-content/Debug/NONE; recheck pins. Required public suite results remain point-in-time evidence at identical source bytes, not new-revision runs. Strictly reload manifests, confirm native and source identities, and allocate fresh no-replace manifests if any bound bytes changed. No broad rebuild or actual campaign belongs to pause.

After the owner resumes and confirms Mac availability, recheck unlocked/on-console session and an empty RetroArch set before background compatibility plus strict validation, route/audio/finalize/strict, continuation/both policies and all five final strict validators. Preserve all original caps, inputs, VSync-on Phase09 profile, no-focus rules and failures. Then complete09-05 summary and installed postgates; Phase09 remains incomplete. Phase08 publication is a separate shipping boundary and Phase10 remains blocked by08+09.

Exact next command: $gsd-resume-work --ws cpu-bus-diagnostic-sdk-alpha. It restores this workstream handoff; it does not authorize automatic app launch while locked or a new phase/shipping. Context may be cleared after handoff verification, keeping this checkout, ignored private media/pins/manifests/raw results/build scripts and retained stash. The structured handoff is workstream-scoped to preserve the pre-existing deletion of root .planning/HANDOFF.json and avoid unrelated workstream state.


## Current locked-session hold — 2026-11-12 UTC

Reviewed source5292b45ccd265a872e7128ea8ca78d250dbfbaed is frozen. Current isolated
build/metadata/pins, required eight-test public union and docs/rights pass;
source-copy causal controls and full affected Python tests pass, independent
ordering review clean. Fresh strictly bound overlay:
local/qualification/phase09/current-20261112T051556Z-e8c49da44d4b.env.
No actual has launched at5292 and none of these output roots has actual results.
The Swift prelaunch readback reports screen_locked=true, so launches are held.
No frontend is running. Preserve all old failures without relabeling acceptance.

Owner acts next: unlock and confirm available when convenient. Root rechecks
unlocked/on-console availability and an empty frontend set before continuing
background compatibility→strict→route/audio/finalize/strict→continuation/both
policies→all five strict validators, keeping exact source and limits. The
previous Phase08 brief foreground approval is fulfilled, not Phase09 authority.
Current STATE owns exact readiness/binding/readback paths and postgates.
Resume `$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha` after availability;
it resumes unfinished09-05, not another phase or publication. Context may be
cleared after the saved handoff check, retaining this checkout and ignored
private evidence/builds/pins/stash. Plan09-05, FRONT04 and Phase09 are incomplete.
All earlier current-position sections below are superseded historical records.

## Current autonomous position — 2026-11-12 UTC

STATE.md's current importer ordering repair section owns routing. Source5f6 has
committed classification/seeded-history repair, independent clean reviews and
current-source public readiness. No5f6 actuals have launched. Root is removing
independent native validation from the live importer interval before freezing
again and allocating fresh strict manifests. No frame/time/tail limit or oracle
is relaxed. Existing overlay is historicalca2; never reuse as current acceptance.
All owned frontends are closed. Worker owns only smoke/tests/proof; root owns
source/pin/SDK/manifest refresh and ordered actual campaign, then installed gates.
No user action needed while root continues. Keep checkout and ignored evidence.
All sections below are historical and do not reopen environment/approval holds.

## Current autonomous resumption — 2026-11-11

The Mac is now available/on console/unlocked. The fresh Phase 08 background
reachability probe, full cold scene/audio campaign, strict saved-scene checks
and approved bounded notification/retry/sentinel recovery all pass at source
`ed85a65a`; owned frontend cleanup is complete. Phase 08 final receipt remains
incomplete because one of fourteen RSS records reports an invalid readback,
while thirteen measured normally. Isolated diagnosis reproduced an exit/RSS
readback race; a narrow bounded repair passes its regressions and independent
focused review and is being integrated before fresh acquisition. The original
receipt remains incomplete. No new Phase 09 frontend or build has run. This supersedes the unchanged locked-
session hold below, without accepting either phase or changing its limits.

Before Phase 09 actuals, settle/review any shared source repair, finish the
Phase 08 report commits, refresh only the isolated `sdk_state_process` witness
to that HEAD and check its tiny public diagnostic-export metadata, then
allocate fresh no-replace manifests/outputs. The manifest allocator does not
update `build/phase09/current_overlay.txt`; update that pointer explicitly only
after strict loading. Recheck immutable pins around the isolated build.
Run compatibility/validation → route/validation → audio prepare/acquire/finalize/
validation → continuation/both policies → all five no-launch validators.
The existing failed audio/omission output is immutable and is not current
acceptance. Root is continuing; no owner action is currently needed. The scoped
STATE owns exact new paths and current diagnosis.

## Current environment hold after reviewed repair — 2026-11-11

The live-tail/deadline/liveness repair is committed at `ff58eeff`; nested and outer provenance is complete through `38f49e27`. Full smoke and LB2 contract suites pass, focused code review is clean and security recheck is secured. No guest runtime, format, frozen input, criterion or resource limit changed.

At that source, fresh input/state compatibility and fixed route/strict validation/preparation pass. The action audio child passes, but omission stops during neutral readiness and hits the original deadline. Finalize, continuation and policies did not run. All owned frontends closed. Failed records: `build/phase09/route-audio-d53c93fb99904a1db60447a193a59003/`; settings pointer: `build/phase09/current_overlay.txt`. Earlier results are not relabeled as current acceptance.

Read-only diagnosis: `build/phase09/omission-timeout-diagnosis.md`. One diagnostic preparation failed before frontend launch because the wrapper supplied a relative workspace; its failure is preserved. After resolving that path, two omission-only diagnostic runs preserved frozen VSync-on/config/BSV/180-second/3,600-guest/3,660-frontend bounds. Both stop near guest frame 509 before any input command, time out and clean all owned frontends. Roots under `local/qualification/phase09/`: `omission-diagnostic-167ccfeea51349eaa81f0090e882bf01/` and `omission-diagnostic-0b33c65b871243c8b8f61f375b6287de/`. The first sampler threshold missed the early stall; the second retains one owned-child sample with start identity preserved under a shared sample/reaping lock. All sampling/preparation subprocesses are bounded; results are diagnostic only.

The sampled main thread waits in AppKit. Pinned Cocoa source runs the core through a before-waiting observer; a host wakeup constraint is plausible, while VSync causality and a core deadlock remain unproven. Boolean-only CoreGraphics readback confirms session available/on console/screen locked. Use `session-correct-key.json` in the second root; the earlier literal-key diagnostic's false on-console value is invalid and retained as superseded. No focus, OS setting or permission changed.

One original Phase 08 audio tracer using its approved VSync-off profile also reaches the original 120-second child limit; total 124.371 seconds, all owned frontends closed. Records: `build/phase08-06/audio-reachability-38f9b9c401b54f1f9bdb8ae4509890fb/`. Native attempts now wait for a relevant environment change/unlock. The existing owner availability question remains pending; no foreground fallback or frozen-policy change follows from a timeout.

All six required affected isolated CTests pass in 52.731 seconds with pin checks before/after: `build/phase09/affected-21fd6736351c4cbf8898efe8bc0c018f/`. The docs/rights gate passes in 23.684 seconds: `build/phase09/docs-rights-a748511b82f74e90938e3e31ecfea181/`. The full current public frontend lane passes in 413.238 seconds: `build/phase08-06/public-frontend-e7ed3b01e0f146dfa68845cd5c623f01/result.json`. Its source-stamped importer build can invalidate earlier raw bindings; strictly revalidate exact identities before reuse and allocate fresh outputs when bytes changed. Current observation build/readback/pin checks also pass. These public checks do not establish actual frontend continuation or policy behavior.

Plan 09-05, FRONT-04 and Phase 09 remain incomplete. Resume the original ordered actual modes only after the environment is available, followed by the exact five no-launch validators and installed gates. Keep the checkout and ignored private pins/raw results. See the workstream STATE for the saved `$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha` handoff; no Phase 10 or publication admission follows.

## Earlier ordered refresh — retained

At helper source e11d5684, isolated readiness, actual input/state compatibility, fixed route, state preparation, matched action/omission callback audio, and finalize/audio validation all passed in order. The owned frontend set was empty afterward. These results preserve the admitted core pair, selected inputs, schedules, channels, and caps. Callback evidence makes no acoustic-output or broad hardware claim.

The actual continuation/policies run failed after 18.405 seconds at the `audio-frames` check, before policy execution. Its failure and process-output evidence remain preserved under `build/phase09/continuation-policies-de35787da4544b45b29fee23e7487ce9/`. The final exporter output contains 72 consecutive complete chip rows; the unchanged strict parser accepts them, and each row is newline terminated. The failure was caused by a live read observing an append-only log's incomplete final line.

A narrow two-file harness repair now buffers/retries only an unterminated final line in live snapshots. Newline-terminated rows still use the original strict parser; final audio parsing, guest/audio equality checks, and frozen criteria remain strict. The focused security recheck passes; commit remains pending. The e11d5684 receipts remain valid for that source revision, but the harness source change makes them stale for the repaired revision.

After the repair is independently reviewed and committed, refresh source-bound evidence in order: readiness, input/state compatibility, route/state preparation/audio/finalize, then continuation and all policies, with strict validation at each stage. Preserve this failed attempt. Plan 09-05, FRONT-04, and Phase 09 remain incomplete until the refreshed requirements and gates pass.

Phase 08 scene/audio passed separately. Its error-visibility continuation remains unknown because the Mac was locked during the read-only visibility check. The pending availability question remains relevant before another foreground check. No Phase 10 or publication admission follows here.

## Historical checkpoint — retained

## Task 09-05-01 stopped at pinned build identity

The process-local input/replay implementation and focused generated checks are
in place. `cmake --build --preset owned-debug` passed. The four planned
focused CTest suites also passed:

```text
ctest --preset owned-debug -R '^(qualification_frontend_smoke|libretro_lb2_route_contract|libretro_lb2_fresh_process_contract|qualification_frontend_replay)$' --output-on-failure --no-tests=error
```

The actual input-compatibility command was run with the configured private
manifest and fresh output directory:

```text
python3 tools/mvs/qualify_local_lb2.py --mode input-compatibility --input-manifest "$PHASE09_TASK01_MANIFEST" --output-dir "$PHASE09_INPUT_COMPAT_OUTPUT_DIR"
```

It stopped during manifest validation at stage `identity`, reason
`build-identity-mismatch`: the rebuilt ordinary and observed core digests do
not match the preserved private Task-01 manifest. The typed failure receipt
records outcome `fail`. The command stopped before launching RetroArch or
opening the game. No input mapping, callback progression, state transport, or
suffix playback has been proven. No manual activation, keyboard injection,
Accessibility change, or Task 02/03 execution occurred.

The manifest names exact bytes for two macOS shared libraries (`.dylib` files):
the standard emulator core and an instrumented copy used to observe callbacks.
"Pinned" means those exact files are the accepted test inputs; a checksum can
detect a change but cannot reconstruct overwritten bytes.

## Focused regression and verification

- `python3 -m unittest tests.libretro.test_lb2_frontend.LB2FrontendContractTests.test_input_compatibility_identity_failure_writes_typed_receipt` failed with the prior `UnboundLocalError` when the manifest-initialization fix was temporarily absent, then passed after restoring the fix.
- `python3 -m unittest tests.libretro.test_lb2_frontend` passed: 182 tests.
- `python3 tests/libretro/test_retroarch_smoke.py` passed: 266 tests, with one existing skipped test.
- `git diff --check` passed.
- The initial combined command `python3 -m unittest tests.libretro.test_lb2_frontend tests.libretro.test_retroarch_smoke` failed to import `retroarch_smoke` because that suite is configured for direct script execution. The supported separate invocations above passed; the failed invocation is retained here.

## Root cause and prevention

The failure came from the planned build command, not from a new input result.
The private Task-01 manifest pins both cores at
`build/owned-debug/glueyneo_libretro.dylib` and
`build/owned-debug/glueyneo_libretro_observed.dylib`. Plan 09-05 instructed
`cmake --build --preset owned-debug`, whose binary directory is that same
location. CMake resolves the source revision from Git when the cache pin is
empty and embeds it in each core's build identity. After test-only commit
`9a7883f5`, the generated identity header recorded that revision; both pinned
core files were rewritten immediately afterward. The strict manifest check
then correctly rejected the changed bytes before RetroArch launched. Since
the test commit changed no C runtime source, this strongly points to embedded
revision metadata as the cause rather than changed emulation sources. The
overwritten originals' exact embedded revision is not recorded in the
manifest, so it cannot be reconstructed from these files alone.

No exact digest-matching copy of either core was found among the build
artifacts, repo-local qualification backups, same-size workspace files, or Git
objects. Local snapshots and Time Machine backups were unavailable. The
original pair is not currently recoverable from this checkout. No manifest
digest or input identity was changed.

Prevention is now encoded in the workflow:

- `owned-debug-isolated` builds and runs CTest from
  `build/owned-debug-isolated`, separate from manifest-pinned cores.
- `--preflight-only --build-preset owned-debug-isolated` checks the original
  manifest and resolves that preset's actual binary directory. It refuses a
  directory that contains either core and rejects inherited output overrides
  or CMake code hooks that could redirect artifacts, without creating output
  or launching a frontend. Plan 09-05 runs it before and after isolated builds.
- The plan and `.planning/METHODOLOGY.md` now require qualification artifacts
  named by manifests to remain immutable and treat any identity mismatch as a
  stop.

Reconstruction attempts used source revisions `78975cf7`, `5a5b41db`, and
`09fb6c32`, nearest the manifest and earlier CMake-cache timestamp. None
produced both expected digests. The bytes currently at the manifest-pinned
paths were checked unchanged during those attempts; they still fail the
original manifest identity check.

The new preflight reports `core-identity-mismatch` against the current
manifest and did not launch RetroArch. The updated frontend contract suite
passed 189 tests; CMake listed the isolated configure/build/test presets and
`git diff --check` passed. No build ran in the pinned or project build
directory, and no CTest run was started in this follow-up.

## Resume condition

Under the current authorization, resume Task 01 only after the exact standard
core and instrumented core files are restored from an external copy and match
the preserved manifest. Do not refresh core or content identities. If the
exact files cannot be recovered, a new identity requires separate user
authorization plus matching source and independent witness evidence. Once the
identity gate is satisfied, rerun the task with the preflight and isolated
preset; Tasks 02/03 remain blocked until the actual compatibility tracer
passes. Phase 09 and FRONT-04 remain incomplete.

## Saved evidence

- This checkpoint: `09-05-CHECKPOINT.md`
- Private failure receipt: `local/qualification/phase09/input-compatibility-wave5-20261109/`

## Task 09-05-02 stopped at the fixed route deadline (2026-11-09)

The isolated no-launch preflight and current-source input-compatibility receipt
passed. The route then launched with the pinned frontend/core/content and
retained five semantic captures through P2 character confirmation. The last
capture was bound to guest frame 1208; the process continued producing guest
frames until the fixed 180-second route deadline. Its receipt records
`fixed-route-deadline-exceeded`, exit code -9, and 2,290 completed guest rows
out of the 3,660-frame ceiling. The retained process log ends at guest frame
2290. This is a timeout, not a passing route. No audio binding or Task 03
continuation/SRAM run followed it.

The most recent comparable route took 61.3 seconds to reach 3,432 guest rows,
but its source/witness identity is stale and it is timing context only. During
post-run inspection, the host reported 18 logical processors and one-minute
load samples ranging from 17 to 39; five- and fifteen-minute averages were also
above processor count in several samples. The five-minute window overlapped the
route run, but there was no simultaneous sample. Host contention may explain
the slowdown, but this does not establish the cause. Process listing, `top`,
and `sysctl` were denied by the OS sandbox, so no competing process was
identified or stopped. The failed receipt and all private outputs remain
preserved.

Do not run audio or continuation from this failed route, change the deadline,
or repeat the full route while host load remains elevated. Resume with a fresh
no-replace output root after load settles, then rerun only the route under the
same frozen cap. If the route still falls behind, keep that result and seek
attributable timing evidence before another full attempt. Tasks 02 and 03,
Plan 09-05, FRONT-04, and Phase 09 remain incomplete.

The code-side fixes have passing focused evidence: 216 frontend contract tests,
281 smoke tests with one existing skip, and the four planned isolated CTest
suites. Independent review found no remaining issue in the paused-frame or
private-workspace handoffs. These checks do not override the failed actual
route.

## Current private receipts

- Input compatibility: `local/qualification/phase09/phase09-final-433079937c92-compat/`
- Timed-out route: `local/qualification/phase09/phase09-final-433079937c92-route/lb2-route.json`

## Task 09-05 process-local transport repair and current stop (2026-11-10)

The earlier keyboard/focus failure came from an incomplete transport migration:
the input-compatibility and production-control smokes used owned stdin/BSV, but
the fresh-state exporter/importer and SRAM seed nested calls still reached
keyboard preflight or `HeldMVSKeys`. Removing only the preflight would have
exposed the next host-key call. Docker is not a runtime substitute here: the
pinned RetroArch and core are Cocoa/Mach-O binaries and the same acceptance
requires the host's macOS runtime.

The pending process-local flows now use one owned stdin/BSV path. Exporter BSV
replays the exact route prefix and neutral capture row before atomic
pause/halt/save; a fresh importer changes slots and loads through stdin, then
plays a separate sampled suffix. SRAM seeding pauses before starting its BSV,
frame-steps and observes the held mask before reset, waits for the reset epoch,
then frame-steps the held mask again. The reset counter restarts at 1, so the
reset-frame wait uses a fresh-epoch baseline instead of the pre-reset video
counter. It confirms the paused status before retiring/replacing BSV. The seed
regression fails if keyboard preflight or `HeldMVSKeys` returns and checks the
frame, reset, pause-query, retirement, and neutral-replay order.

The independent read-only transport audit first found the seed replay could
outrun reset and then found the reset counter restart and missing pause-order
assertions. Both were fixed; the final follow-up audit found no remaining timing
or API issue. Current focused evidence passes: the smoke suite (282 tests, one
pre-existing skip), frontend contract suite (225 tests), Python compilation,
and `git diff --check`.

Source hashes were frozen after review and tests in fresh retry11 route/audio
manifests. Both strict manifest loads and the no-launch pinned-build preflight
pass. The first current-source compatibility launch is preserved under
`local/qualification/phase09/phase09-final-433079937c92-retry11-compat/`; its
strict receipt validation passes as a well-formed failure. The production core
reached 480 of the required 720 guest frames before the fixed 120-second
deadline. No keyboard/focus failure occurred. During the run, host load was
about 15.8 on 18 logical CPUs; process inspection found two unrelated
CPU-bound test jobs and macOS XProtect activity. Those processes were left
alone. Do not raise the time limit, run route/audio from this failed
compatibility parent, or stop unrelated work. Once load settles, allocate new
no-replace outputs/manifests and rerun only current-source compatibility.
Route/audio and Task 03 remain gated on that pass; Phase 09 remains incomplete.

## Task 09-05 actual recovery placement correction (2026-11-10)

The next current-source Task-01 run retained a real failure before the BSV
tracer started. The ordinary production-core control logged video checkpoints
through 480 frames, then timed out at the existing 120-second cap. The saved
failure receipt validates. Its recovery trace shows that 240 `FRAMEADVANCE`
commands were written after `PAUSE_TOGGLE`, but the ordinary core emitted no
new video checkpoint. Command writes did not establish that any frame advanced.
The failed output remains preserved at
`local/qualification/phase09/phase09-final-retry22b-d8c83889-compat/`.

The fallback was attached to the wrong process. The plan uses the ordinary
production core for a process-local load/unload control, then reserves
`PAUSE_TOGGLE`/`FRAMEADVANCE` recovery for a stalled actual BSV tracer. The
ordinary core has only coarse 120-frame markers; the observed BSV process has
per-frame video and sampled-input evidence. The current correction keeps the
ordinary-core check at a real video marker plus clean quit and moves recovery
to the observed BSV path. It acknowledges each frame and checks its scheduled
input mask before continuing. A regression now rejects command writes without
matching video/input evidence.

The ordinary-core checkpoint now rejects a runtime-failure marker anywhere in
the same log, and the pass receipt requires the claimed checkpoint to match a
retained hash-bound production-control log. The observed-video recovery now
distinguishes a transient callback from sustained progress; after a stall it
re-pauses and only advances frames with exact video and scheduled-input
acknowledgments. A new regression covers the transient-then-stall case.

The frontend contract suite passes (238 tests); Python compilation and diff
checks pass. The isolated configure/build pass, its four focused CTest gates
pass, and the pinned-core no-launch preflight passes before and after those
checks. The host's current load was moderate (one-minute average 4.65 on 18
logical CPUs); process listing remains denied by the OS sandbox. At the time
of this checkpoint entry, no corrected actual tracer run had occurred yet.
After independent review, refresh only
current tool hashes and fresh output roots in a new private manifest, then
retry Task-01 input compatibility under the unchanged 120-second cap. Task
02/03, plan completion and Phase 09 remain gated on a passing compatibility
receipt.

## Task 09-05-01 current-source BSV progression failure (2026-11-10)

The corrected process-local recovery ran once on a fresh retry manifest and
fresh private outputs. Strict current manifest loading, pinned ordinary and
observed core digests, current qualification-code digests, isolated build
preflight, the 238-test frontend contract suite, and all four focused isolated
CTest gates passed before launch. The original manifest and prior retry
receipts were left unchanged. The current failed receipt reopens successfully
with the no-launch receipt validator.

The pinned RetroArch 1.22.2 process started. Its ordinary-core control reached
the 120-frame checkpoint and unloaded cleanly. The actual observed BSV
exporter then stalled before applying any scheduled selector input. Its
retained observation log contains the neutral bootstrap sample and 149 video
records through successful-video sequence 296; no later scheduled input mask
was observed. The bounded process-local recovery sent `PAUSE_TOGGLE`, then one
`FRAMEADVANCE`; neither produced a new video acknowledgment. The receipt
records `FRAMEADVANCE had no matching video acknowledgment`. BSV playback and
slot consumption remain unproven, and no state save/load, importer, suffix,
route, audio, or Task 03 work ran.

The failed output and its hash-bound raw files remain private and untouched at
`local/qualification/phase09/phase09-final-retry23-20261110-d7ee6dd3-compat/`.
The matching manifest and route output root use the same `retry23` stem. The
previous ignored settings are saved under `execution.env.before-` with that
stem; the active `execution.env` points to this retry. Do not repeat this
attempt unchanged or move forward to route/audio. Docker Desktop is available
on the host, but its Linux VM cannot execute the pinned native macOS/Cocoa
RetroArch application, so it cannot supply the missing frontend evidence.

The task is stopped at input compatibility. Plan 09-05, FRONT-04 and Phase 09
remain incomplete. The existing plan permits a single bounded visible/manual
activation only after process-local recovery fails, and requires approval
before changing that interaction model. The next useful action is to decide
whether to authorize one such activation test; if authorized, use the same
pinned input identities and fixed cap with a new no-replace output, then stop
again unless actual scheduled input/video progression is observed.

The read-only OpenGSD initialization query confirms Phase 09 Plan 09-05 is the
only incomplete plan; phase verification and closeout have not started. No
commits were created during this stop. The source and planning edits remain in
the shared working tree, and existing user/phase changes were not reset. A
fresh session can recover the exact state from this checkpoint and
`cpu-bus-diagnostic-sdk-alpha/STATE.md`; after the requested approval, resume
with `$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`.

## Task 09-05-01 approved visible activation diagnostic (2026-11-10)

The user authorized one bounded visible activation diagnostic. A fresh retry24
manifest/output used the same pinned core and frontend identities and the fixed
120-second per-process limit. The no-launch preflight passed. The ordinary
production-core control reached frame 120 and unloaded cleanly. During the
observed BSV exporter, the macOS CUA bound `/Applications/RetroArch.app` and
raised its window once. No gameplay input or OS permission change was made.

The exporter now has affirmative evidence for the complete fixed prefix:
1,214 of 1,214 scheduled input samples matched in order, the exact neutral
capture frame was saved, the replay halted before the next scheduled guest
input, and the exporter exited cleanly. This is useful evidence that the BSV
path can progress through its earlier stall point. It is not a passing Task-01
receipt: before importer launch, the safety guard found another RetroArch
process and refused to start a second instance. The importer never started, so
state restoration and fresh suffix playback remain unproven. The receipt is
`blocked_or_unknown` and its direct no-launch validator passed.

After the run, one separate `/Applications/RetroArch.app` PID remained even
though the recorded exporter PID had exited. The extra app was closed, and the
computer-use inventory then showed RetroArch stopped. The separate PID appeared
after the UI binding/action; this suggests the macOS CUA app lookup launched or
resolved a helper process instead of binding to the subprocess-owned frontend,
but the tool did not expose a PID mapping, so that cause is not proven. The
visible action therefore cannot be credited to the owned process, and the
activation result is diagnostically contaminated. The exact receipt and raw
evidence remain private under
`local/qualification/phase09/phase09-final-retry24-20261110-25ab5158-compat/`;
the manifest is
`local/qualification/phase09/phase09-final-retry24-20261110-25ab5158-manifest.json`.
The ignored `execution.env` points to retry24; its prior settings backup is
`local/qualification/phase09/execution.env.before-phase09-final-retry24-20261110-25ab5158`.

Do not run Tasks 02/03 or reuse the failed output. The one authorized visible
activation has been used; do not repeat that CUA app/path binding. Before any
future visible diagnostic, use AppKit's PID-based `NSRunningApplication`
initializer and `activate(options:)`, then verify the frontmost PID through
`NSWorkspace`; also compare the frontend process set before and after. This is
a documented platform API path, not yet implemented or tested in this
qualification. The durable rule is in
`.planning/METHODOLOGY.md#evidence-first-delivery-and-bounded-repair`. No Docker
image can execute the pinned native macOS/Cocoa RetroArch application.

The isolated build and focused regression checks from before this run remain
valid for their source identities; the actual frontend evidence is limited to
the passed production control and BSV prefix above. Phase 09 Plan 09-05,
FRONT-04, and the phase remain incomplete. No commit was made. A fresh session
can recover from this checkpoint, the retry24 receipt, and STATE.md; keep the
checkout and private qualification evidence. Resume only through
`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`, which returns
to the unfinished Wave 5 Task 01 and its remaining importer/suffix evidence.

## Autonomous continuation: offline PID safety preparation (2026-11-10)

The requested autonomous run preserved both safety stops. Independent read-only
Phase 08 triage found no evidenced offline repair remaining; its actual campaign
and further diagnostics remain held. No Phase 10 work starts before both phase
acceptances.

The complete PID activation method missing from retry24 is now implemented as
an opt-in helper in `retroarch_smoke.py`. It checks the sole live owned PID
before/after an attempted activation, including failed dispatches, and requires
native NSWorkspace frontmost-PID confirmation. The exact Swift source was
typechecked without execution. Focused tests and the full offline smoke module
pass, and independent review's mock-error finding is corrected and rechecked.
See [09-AUTONOMOUS-OFFLINE.md](09-AUTONOMOUS-OFFLINE.md) for commands, timings,
source scope and the remaining native-evidence limit.

No actual frontend, CUA action or live activation ran. The helper is not wired
into LB2's foreground-free process-local input; a future explicitly authorized
diagnostic must opt in. Retry24 is preserved unchanged and cannot be relabeled
after the helper-source change. Task 01 still lacks importer/restoration/suffix
evidence; Tasks 02/03, FRONT-04 and Phase 09 remain incomplete.

The autonomous run is stopped, waiting only for a narrow user decision if
continuing: recommend authorizing one bounded PID-verified Phase 09 activation
diagnostic, with the same core/frontend pins and per-process cap. That does not
lift Phase 08 GUIHOLD. Following that authorization, resume with
`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha` in this checkout,
preserving all ignored private evidence and existing in-progress changes.
Context can be cleared; no confirmation is needed to keep work stopped.

The isolated offline repair/report commit is `bd8f16e6`. Existing in-progress
files, including this checkpoint and STATE additions, remain preserved in the
modified working tree. Installed read-only initialization confirms the resume
command still selects the single incomplete 09-05 plan.

## Authorized PID diagnostic result (2026-11-10)

The user explicitly authorized one PID-verified activation. The actual private
attempt at `local/qualification/phase09/pid-diagnostic-20261110-60bb57eb/`
confirmed the live sole exporter PID through AppKit frontmost readback, with
the same singleton process set before/after. The ordinary 120-frame control,
all 1,214 fixed exporter input samples, exact neutral save/halt and exporter
reaping passed. Cleanup left no frontend process. Only one activation ran.

The invocation stopped before importer startup because the independent witness
binary carried a stale Git revision stamp; its content/configuration matched.
The original failed receipt was strictly validated and preserved. The old
binary and qualifier source were saved before refreshing only the isolated
`sdk_state_process` target. A public metadata probe now passes. A separate
native reset-prefix exchange then passed in 13.880 seconds and exactly matched
the saved frontend GNST; it ran no frontend and does not rewrite the failure.

See [09-PID-DIAGNOSTIC.md](09-PID-DIAGNOSTIC.md) for evidence, commands and
limits. Actual importer/load/suffix, both SRAM policies and foreground-free
behavior remain unproven; 09-05/FRONT-04/Phase 09 stay incomplete. The used
wrapper cannot run again, and no extra activation or Phase 08 resume is
authorized. Preserve this checkout and private evidence; context can be cleared.
Next execution remains
`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`, returning to
Task 01 under the existing contract and witness-metadata freshness check.

Report commit: `e090a432`. Only the new diagnostic report was committed;
existing modifications and this checkpoint remain in the working tree. The
post-report isolated witness refresh/public metadata probe passes, pinned core
identities remain unchanged, and no frontend process remains. The binary used
by the separate passing native prefix proof was preserved before that refresh.

## Authority update (2026-11-10): Autonomous bounded frontend work approved

The user explicitly authorized resuming Phase 08 diagnostics/tests and bounded
Phase 08/09 frontend tests, including PID-verified activation when needed, and
instructed the agent not to ask again for those actions. This supersedes this
checkpoint's historical single-activation restriction for future fresh tests;
the used wrapper/output and original failed receipts must not be rerun or
relabeled. No acceptance criterion or resource cap changed. Keep owned-PID
before/after checks, private-progress isolation, no-replace outputs and cleanup;
CUA app/path binding remains prohibited. Activated diagnostics still do not
prove foreground-free behavior. OS permission changes and materially new
scope/risk/acceptance decisions remain separate boundaries.

The current fresh-context command is
`$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`, through remaining v0.3 work
and closeout. Follow saved discussion/verification defaults; no routine named
step, launch, repair or bounded retest requires another continuation prompt.

## Task 09-05-01 source-bound input-compatibility pass (2026-11-10)

The fresh no-focus input-compatibility tracer passed in 50.86 seconds under
the unchanged limits. All 1,214 two-port samples matched; process-local state
save/halt, distinct importer load and the four-frame suffix passed independent
guest/video/audio/time comparison. The strict no-launch validator also passed.
No foreground activation, keyboard posting, CUA path binding or permission
change was used. The passing identity, preparation checks, exact private
evidence roots and remaining invalidation rule are in
[09-05-01-INPUT-COMPATIBILITY.md](09-05-01-INPUT-COMPATIBILITY.md).

An earlier fresh attempt remains an unchanged `blocked_or_unknown`: RetroArch
aborted with SIGABRT in AppKit application registration before guest execution
under the workspace sandbox. Its crash evidence matched the existing Cocoa
startup sandbox failure mode. The same bounded no-focus command then passed
using a narrowly scoped launch escalation and a distinct no-replace output
root; this changed only the execution context. No acceptance predicate or pin
changed.

The pass is source-bound at revision `5a4fcae54be7` and the currently recorded
helper/tool digests. Phase 08 still has a pending shared-helper change and
review, so Task 01 must be rerun after that source freeze before Tasks 02/03.
Plan 09-05, FRONT-04 and Phase 09 remain incomplete. No Task 02/03 campaign,
summary, global STATE/ROADMAP update, commit or HEAD move was made.

## Autonomous source reconciliation (2026-11-10)

The existing Phase 09 harness/test changes received a read-only independent
review with no concrete defect found. The established offline Python 3.14
`tests.libretro.test_lb2_frontend` suite passed in 3.996 seconds after those
changes. No frontend, C test or build ran in this review.

Four retained passing audio receipts reproduce the documented historical
route/window/block totals. Reopening them through the current strict validator
fails closed with `identity/build-identity-mismatch` in the nested Task 01
manifest because the recorded helper/tool bytes differ from current source.
The historical passes remain intact; they do not qualify today's source.
`docs/audio-contract.md` now states this limit explicitly. After Phase 08
source settles, refresh Task 01 and the actual route/audio evidence before
Task 03. No requirement, plan or phase was promoted by this reconciliation.

## Source-bound Plan 09-05 actuals checkpoint (2026-11-11)

The current frozen source revision is `06104553b1d19f364f825a831ced283cca57ce2a`.
The isolated `sdk_state_process` target build and tiny public diagnostic export
passed after pin preflight; preflight and postflight preserved the pinned
debug cores. The fresh input-compatibility run passed in 60.729 seconds and
its strict no-launch validator passed. The current fresh route/audio sequence
also passed: route in 69.666 seconds, strict route validation, audio binding
preparation, matched-action/omission audio in 148.407 seconds, binding
finalization, and strict audio validation. A first route attempt was
interrupted by an error in the outer progress relay before evidence was
produced; it was preserved, and the actual sequence was rerun with a fresh
manifest/output root.

Task 03 stopped at the fresh continuation actual. Its public receipt is `fail`
at `observations`; the private report says the frontend exited before the live
audio-frame snapshot was accepted. The retained exporter logs contain 3,434
complete audio-frame rows, then show replay EOF, replay completion, and core
unload. The scheduled pause checkpoint was sequence 3,253 and capture was
sequence 3,433. The finite replay therefore reached EOF before the live
snapshot observer accepted the rows. This was an orderly replay completion,
not the fixed 120-second timeout. No pause, state save, importer, continuation
comparison, or SRAM policy was reached. The failure evidence and output root
remain preserved; no retry was made.

The policies mode and the five final no-launch validators remain gated and
were not run. Cleanup reaped the owned frontend, and no unrelated process was
stopped. No source or test files were changed, no commit was made, and HEAD
remained fixed during actual acquisition. Plan 09-05, FRONT-04, and Phase 09
remain incomplete; no summary or global state/roadmap/requirements update is
appropriate yet.

Next action: the parent executor owns the harness/test diagnosis and any
in-scope repair. The process-local replay must stay available long enough for
the pause observer to accept its checkpoint without changing the VSync policy
or any existing time/frame caps. After a reviewed repair, refresh the frozen
witness and allocate fresh manifests/output roots, then rerun the
source-bound actual sequence and the gated validators. Context can be cleared;
the next actor is the parent executor, continuing the already-authorized
debugging scope.

## Post-repair Plan 09-05 retry checkpoint (2026-11-11)

The reviewed replay-pause repair is frozen at source revision
`01c61b4798791a5d07602faae3d59a145c3264fb`. The prior isolated
`sdk_state_process` binary was preserved before overwrite. The isolated
configure and target-only build passed with immutable pin checks before and
after; the public diagnostic metadata matched this source revision, the test
source identity, Debug configuration, and sanitizer `NONE`. Fresh post-build
route/audio/input-compatibility manifests strict-loaded with core, media, and
configuration bindings aligned. The active overlay pointer targets that fresh
allocation.

Input compatibility passed in 61.892 seconds with its strict validator. The
route/audio sequence passed: route in 58.762 seconds, strict route validation,
audio binding preparation, matched-action/omission audio in 166.496 seconds,
finalization, and strict audio validation. Each wrapper stage reported an
empty RetroArch process set and the source revision remained fixed.

The continuation actual reached the pause wait, then failed closed at
`observations` with `observation emission budget exhausted`. The retained
exporter log contains 1,024 MVS observation records: one begin marker, 15
sampled-input changes, 1,005 video observations, one attract-ready marker, one
player-start marker, and the explicit exhaustion marker. Exhaustion occurred
at sample/video sequence 1,972 while 3,286 audio-frame rows were recorded.
The replay writer's default dense L3 range covers the full callback prefix;
L3 requests a video observation on every frame, which reaches the core's
intentional 1,024-record evidence cap. The collector correctly rejected the
explicit exhaustion marker. No state save/import, continuation comparison, or
SRAM policy was reached. This is a separate failure from the previous
replay-EOF failure; no retry was made.

Cleanup reaped the owned frontend, confirmed by host process enumeration. No
source/test files were changed and no commit was made. Plan 09-05, FRONT-04,
and Phase 09 remain incomplete. Continuation strict validation, both SRAM
policies, and all five final no-launch validators remain gated and were not
run. The earlier pre-build manifest allocation is unused; the active overlay
and actuals use the fresh post-build manifests.

Next action: the parent executor owns the source/test repair and review. Keep
the long per-frame audio/control evidence, but restrict diagnostic L3 bursts
to bounded event/capture windows so the fixed observation cap is not exceeded;
do not raise the cap. After a reviewed fix, freeze a new source revision,
refresh the isolated witness, and allocate fresh no-replace manifests before
rerunning source-bound actuals. Context can be cleared; the next actor is the
parent executor, continuing the already-authorized debugging scope.

## Sparse-observation repair actuals checkpoint (2026-11-11)

The reviewed sparse-observation repair is frozen at source revision
`906cc1a28c1a27bf3fa33b976ad5ccc26fb2cfd6`; the docs/rights gate passed at
that revision. The prior isolated state-witness binary was preserved before
overwrite. Configure and target-only `sdk_state_process` build passed with
immutable pin checks before and after. The tiny public diagnostic matched the
current revision, test-source identity, Debug configuration, and sanitizer
`NONE`. Fresh route/audio/input-compatibility manifests strict-loaded with
core, media, and configuration bindings aligned, and the active overlay points
to the post-build allocation.

Input compatibility passed in 63.530 seconds with its strict validator. The
route/audio sequence passed: route in 83.775 seconds, strict route validation,
audio binding preparation, matched-action/omission audio in 185.943 seconds,
finalization, and strict audio validation. Every wrapper stage reported an
empty frontend process set and the source revision remained fixed.

The continuation passed the sparse observation cap and reached manual frame
advancement, then failed at `input` while sending `FRAMEADVANCE`: the private
report says RetroArch had exited before the stdin command. The last recorded
guest sequence was 3,296; the pause target was 3,253, capture was 3,433, and
the BSV schedule contained 3,434 rows. There was no MVS exhaustion marker.
The retained log records replay completion followed by content/core unload,
after the pause wait had returned but before state save. This is a replay
lifetime failure, separate from the earlier dense-observation failure. No
state save/import, continuation comparison, or SRAM policy ran; no retry was
made.

Cleanup reaped the owned frontend, confirmed by host process enumeration. No
source/test files were changed and no commit was made. Plan 09-05, FRONT-04,
and Phase 09 remain incomplete. Continuation strict validation, both SRAM
policies, and the five final no-launch validators remain gated and were not
run.

Next action: the parent executor owns the harness/test diagnosis and reviewed
repair. The still-playing BSV stream must not reach its EOF while the paused
exporter is awaiting manual advancement; address that lifecycle while keeping
the established masks, timing, and frame/time caps intact. Then freeze the
repaired source, refresh the witness, allocate fresh manifests, and rerun the
ordered actuals. Context can be cleared; the next actor is the parent
executor, continuing the already-authorized debugging scope.

## Pause-lifetime repair actuals checkpoint (2026-11-11)

The reviewed pause-lifetime repair is frozen at source revision
`7712c408960a2e646c2da469c37491cc5eb1562c`; the docs/rights gate passed at
that revision. The prior isolated state-witness binary was preserved before
overwrite. Configure and target-only `sdk_state_process` build passed with
immutable pin checks before and after. The tiny public diagnostic matched the
current revision, test-source identity, Debug configuration, and sanitizer
`NONE`. Fresh route/audio/input-compatibility manifests strict-loaded with
core, media, and configuration bindings aligned, and the active overlay points
to the post-build allocation.

Input compatibility passed in 46.153 seconds with its strict validator. The
route/audio sequence passed: route in 50.307 seconds, strict route validation,
audio binding preparation, matched-action/omission audio in 143.963 seconds,
finalization, and strict audio validation. Every wrapper stage reported an
empty frontend process set and the source revision remained fixed.

The continuation actual reached the repaired `FRAMEADVANCE` pause and the
waiter confirmed a stable paused runloop. It then failed at `observations` in
`read_live_frontend_audio_frame_snapshot` with `live audio frame snapshot
exceeded its fixed boundary`. The collector retained 3,297 per-frame audio
rows and 149 MVS observations with no exhaustion marker. The snapshot helper
waits for the entire append-only log's final line to complete; while the guest
is stably paused, no later frame arrives to complete a pending tail, so the
helper reaches its deadline. Replay-completion and core-unload lines were
written during teardown after that timeout, not as the causal failure. No
state save/import, continuation comparison, or SRAM policy ran; no retry was
made.

Cleanup reaped the owned frontend, confirmed by the wrapper's process-set
check. No source/test files were changed and no commit was made. Plan 09-05,
FRONT-04, and Phase 09 remain incomplete. Continuation strict validation, both
SRAM policies, and the five final no-launch validators remain gated and were
not run.

Next action: the parent executor owns the diagnosis and reviewed repair. At
the stable pause boundary, accept a validated complete audio-row prefix while
handling any incomplete final log line safely; preserve the fixed evidence
caps and pause schedule. Then freeze the repair, refresh the witness, allocate
fresh manifests, and rerun the ordered actuals. Context can be cleared; the
next actor is the parent executor, continuing the already-authorized
debugging scope.

## Conservative paused-tail repair actuals checkpoint (2026-11-11)

The reviewed conservative snapshot repair is frozen at source revision
`f97e10615f42afcc8362bccfac0cf66911aec24e`; the docs/rights gate passed at
that revision. The prior isolated state-witness binary was preserved before
overwrite. Configure and target-only `sdk_state_process` build passed with
immutable pin checks before and after. The tiny public diagnostic matched the
current revision, test-source identity, Debug configuration, and sanitizer
`NONE`. Fresh route/audio/input-compatibility manifests strict-loaded with
core, media, and configuration bindings aligned, and the active overlay points
to the post-build allocation.

Input compatibility passed in 87.444 seconds with its strict validator. The
route/audio sequence passed: route in 133.746 seconds, strict route
validation, audio binding preparation, matched-action/omission audio in
150.633 seconds, finalization, and strict audio validation. Every wrapper
stage reported an empty frontend process set and the source revision remained
fixed.

The continuation reached the special `FRAMEADVANCE` pause and the waiter
confirmed a stable paused runloop. Its bounded private diagnostic recorded an
incomplete `glueyneo: MVS audio frame` tail: 55 pending bytes with only three
numeric fields, alongside 3,291 complete audio rows and 149 MVS observations.
The conservative reader correctly refused to treat this core/audio tail as
safe frontend framing, then hit the fixed snapshot boundary because no further
frame arrived while paused. No state save/import, continuation comparison, or
SRAM policy ran; no retry was made. The failure output remains preserved, and
the public receipt does not contain the raw tail or its private digest.

Cleanup reaped the owned frontend, confirmed by the wrapper's process-set
check. No source/test files were changed and no commit was made. Plan 09-05,
FRONT-04, and Phase 09 remain incomplete. Continuation strict validation, both
SRAM policies, and the five final no-launch validators remain gated and were
not run.

Next action: the parent executor owns the diagnosis and reviewed repair. Make
the pending audio record complete and validate it through controlled frame
advancement before accepting a paused snapshot; preserve the existing evidence
limits and never drop the partial core/audio record. Then freeze the repair,
refresh the witness, allocate fresh manifests, and rerun the ordered actuals.
Context can be cleared; the next actor is the parent executor, continuing the
already-authorized debugging scope.

## Owned-log repair actuals checkpoint (2026-11-11)

The reviewed owned-log repair is frozen at source revision
`89f8c7821e45529a38c46a6123314eec364509c8`; the docs/rights gate passed at
that revision. The prior isolated state-witness binary was preserved before
overwrite. Configure and target-only `sdk_state_process` build passed with
immutable pin checks before and after. The tiny public diagnostic matched the
current revision, test-source identity, Debug configuration, and sanitizer
`NONE`. Fresh route/audio/input-compatibility manifests strict-loaded with
core, media, and configuration bindings aligned, and the active overlay points
to the post-build allocation.

Input compatibility passed in 77.387 seconds with its strict validator. The
route/audio sequence passed: route in 88.223 seconds, strict route
validation, audio binding preparation, matched-action/omission audio in
249.660 seconds, finalization, and strict audio validation. Every wrapper
stage reported an empty frontend process set and the source revision remained
fixed.

The continuation passed the stable-pause audio snapshot using the owned
`retroarch.log`, then failed in the next per-step
`wait_for_private_frontend_frame_rows`. The fixed two-second waiter did not
observe the expected next audio row after `FRAMEADVANCE`; the process remained
alive during that wait. The preserved post-cleanup log contains 3,357 complete
audio rows and 150 MVS observations, with no exhaustion marker. No state
save/import, continuation comparison, or SRAM policy ran; no retry was made.
This is distinct from the prior incomplete audio-tail failure, and no private
diagnostic was attached to this timeout.

Cleanup reaped the owned frontend, confirmed by the wrapper's process-set
check. No source/test files were changed and no commit was made. Plan 09-05,
FRONT-04, and Phase 09 remain incomplete. Continuation strict validation, both
SRAM policies, and the five final no-launch validators remain gated and were
not run.

Next action: the parent executor owns diagnosis and any reviewed repair. The
special pause accepted its audio snapshot, but the following controlled frame
advance did not produce the next row within its existing wait boundary.
Investigate that transition while preserving the masks, guest timing, and
fixed per-step limit. Then freeze the repair, refresh the witness, allocate
fresh manifests, and rerun the ordered actuals. Context can be cleared; the
next actor is the parent executor, continuing the already-authorized
debugging scope.

## Source-bound actuals checkpoint after owned-log repair (2026-11-11)

The owned-log repair and documentation gate were frozen at the same source
revision for this acquisition. The previous isolated state-witness binary was
preserved before overwrite. Immutable pin checks passed before and after the
configure and target-only `sdk_state_process` build. The public diagnostic
matched the frozen source revision, test-source identity, Debug configuration,
and sanitizer `NONE`. Fresh route/audio/input-compatibility manifests
strict-loaded with core, media, and configuration bindings aligned.

Input compatibility passed in 80.779 seconds with strict validation. Route
qualification passed in 137.809 seconds, followed by strict route validation
and audio binding preparation. The matched-action/omission audio command
exited successfully in 158.587 seconds, but its post-stage frontend process-set
check was nonempty. The wrapper stopped before audio finalization and strict
audio validation. Its private output remains preserved.

Read-only process inspection found one running RetroArch process. Its config is
outside the qualification output roots, its loaded core matches neither frozen
manifest core, and its PID differs from the wrapper's recorded child. It was
not stopped because ownership could not be established. No further frontend
mode was launched. Continuation, both SRAM policies, and all five final
no-launch validators remain unrun; Plan 09-05, FRONT-04, and Phase 09 remain
incomplete.

Next action: hold further frontend launches while this unowned process remains.
Once the process set is empty, the parent executor can resume from audio
finalization and strict validation using the preserved successful audio output,
then continue the remaining ordered modes and validators if that output still
passes their identity and freshness checks. If its evidence is stale, allocate
new no-replace roots before a bounded retry. Context can be cleared; the next
actor is the parent executor, continuing the already-authorized debugging
scope. No user action is requested by this checkpoint.

## Reused audio and continuation actuals checkpoint (2026-11-11)

The external RetroArch process exited naturally. Before resuming, the console
session was available and unlocked, the frontend process set was empty, the
frozen source revision and current overlay matched, and the immutable pin check
passed. The original route/audio wrapper remains recorded as failed at its
post-audio process-set check; it was not relabeled or overwritten.

A new no-replace resume record reused the saved matched-action/omission audio
output. Audio binding finalization and the strict audio validator both passed
with an empty frontend process set. The continuation actual then failed in its
initial fresh-exporter input-row wait, before pause, state save/import, or SRAM
policy execution. The fixed waiter entered with 116,048 ms remaining, made
15,105 reads, and saw 2,731 complete rows against its target of 3,253 while
the owned frontend remained alive. The preserved post-cleanup owned log has
2,733 complete rows. It showed no exhaustion marker or incomplete-tail
diagnostic; the exact failure was that process-local input rows did not reach
the fixed boundary.

The owned frontend was cleaned up and the post-stage process set is empty. No
unchanged retry was made. Strict continuation validation, both SRAM policies,
and all five final no-launch validators remain unrun. Plan 09-05, FRONT-04, and
Phase 09 remain incomplete.

Next action: the parent executor owns offline diagnosis and any reviewed
repair. Investigate why the exporter produced only 2,731 of 3,253 required
rows within its unchanged entry budget while remaining alive; preserve the
existing schedule, caps, and VSync setting. Then refresh only artifacts made
stale by a repair and rerun the ordered actuals. Context can be cleared; the
next actor is the parent executor. No user action is requested by this
checkpoint.

## Bounded frontend exporter profiling diagnostic (2026-11-11)

One profiling-wrapper preflight stopped before any frontend launch because it
looked up the pinned RetroArch bundle helper on the wrong module. That ignored
diagnostic output remains preserved. The wrapper binding was corrected, then
one background frontend diagnostic ran with a fresh private config, log, and
replay. It reused the current strictly bound scene and exact continuation input
prefix, including the neutral bootstrap row. VSync remained ON; the existing
120-second frontend deadline and calculated frame limit were unchanged. No
pause, state save/import, qualification receipt, foreground activation, OS
input, or permission change occurred.

The owned frontend reached the 3,253-row pause target at about 74.6 seconds
after readiness, then emitted 3,434 complete rows before stopping at about
80.8 seconds. The monitored prefix masks matched the prepared schedule. Guest
row pace was about 60 rows/second through the first 30 seconds, then about 35
rows/second from roughly 31 to 70 seconds. Frontend CPU time rose from 3.58
seconds at observation start to 64.54 seconds at 69.7 seconds: approximately
61 CPU seconds over 69.7 wall seconds, or 0.88 of one CPU core. A later CPU
sample at 77.7 seconds was 69.56 seconds. The observer used one reader pass per
second; its process consumed about 1.7 CPU seconds.

Two read-only 2-second stack samples succeeded near 30 and 70 seconds. Their
main-thread samples repeatedly showed the frontend event loop invoking
`retro_run`; 172/181 and 169/184 samples were in that core call. The
`gn_mvs_advance_frame_v1` path appeared in 113/181 and 137/184 samples. A GL
flush appeared in 6 and 12 main-thread samples. This supports substantial guest
execution cost during this run. The outer AppKit event-loop frame is not proof
of a blocking wait, and these snapshots do not measure GL wait time or explain
the earlier slower actual by themselves. The stack tool took 2.839 and 2.737
seconds wall time; sampling overhead may affect observed throughput.

The exact source, manifest, frontend, core, witness, config, replay, process
start identity, row timeline, and raw stack samples are retained only in
ignored private diagnostics. The post-run source/pin checks passed, the current
overlay pointer remained unchanged, the console session remained available and
unlocked, the owner marker was released, and the frontend process set was
empty. No source/test file changed. This is a diagnostic profile, not
continuation acceptance. The earlier 2,731-row continuation failure remains
preserved, and strict continuation validation, both SRAM policies, and the
five final no-launch validators remain unrun.

Next action: the parent executor owns interpreting the profile alongside the
earlier slow failure. The samples point toward material guest CPU work but do
not establish that it caused the earlier deadline miss; choose any remedy from
the combined evidence without changing the frozen schedule, caps, VSync, or
pins. Context can be cleared; the next actor is the parent executor. No user
action is requested by this checkpoint.

## Restart-recovery actuals and paired-audio alignment failure (2026-11-11)

After the execution host restarted, the saved input-compatibility actual was
strictly revalidated without launching RetroArch and passed. The fresh
prelaunch guard then confirmed the source-bound route/audio manifests, pinned
inputs, available unlocked console session, and empty RetroArch process set.

The ordered route actual passed in 53.729 seconds, its strict no-launch
validator passed in 0.538 seconds, and audio binding preparation passed in
0.636 seconds. The matched action/omission audio actual ran for 147.197 seconds
and failed closed. Its wrapper verified an empty RetroArch process set after
each stage, and the frozen source revision remained unchanged. The private
`lb2-audio.json` records the earliest failure as `stage=audio`,
`reason=task01-parent-baseline-alignment-differs`. Both child route receipts
passed and share active input start 3393 and parent baseline guest sequence
3032. Their neutral alignment diverges: action uses eight frame advances,
starting at guest sequence 3025, and confirms pause/video at 3024; omission uses
nine frame advances, starting at 3024, and confirms pause at 3023 with video
sequence 3022. The action and omission receipts otherwise reached `status=pass`;
the pair comparator rejected them before audio finalization.

The wrapper stopped before audio binding finalization or strict audio
validation. No continuation, SRAM policy, or final no-launch validator ran.
The failed receipt and child outputs remain preserved; no unchanged actual was
retried, and no source or test changes were made. Plan 09-05, FRONT-04, and
Phase 09 remain incomplete.

Next action: the parent executor owns diagnosis of the one-frame extra omission
advance and the two-frame earlier pause-video sample against the action run.
Keep the selector/active masks, guest schedule, VSync, limits, and pins fixed;
refresh only artifacts made stale by any justified repair before a new actual.
Context can be cleared; the next actor is the parent executor continuing the
authorized Phase 09 diagnosis. No user action is requested by this checkpoint.

## Paired-start repair acquisition stopped at an unowned frontend (2026-11-11)

The paired-start alignment repair was frozen at
`f9b2d3f27891166b1e922e236722fba093381266`; the parent docs/rights gate passed
at that identity in 36.463 seconds. Before replacing the isolated native state
witness, its previous binary was copied to an owner-only private directory and
matched the earlier compatibility receipt. A fresh set of no-replace
route/audio/input-compatibility outputs and manifests was allocated, strictly
loaded, and bound through `build/phase09/current_overlay.txt`.

The isolated `owned-debug-isolated` configure and `sdk_state_process`-only
build passed. Immutable pin checks before and after, post-build preset
preflight, and the tiny diagnostic metadata check all passed; metadata matched
the frozen source, test-source identity, Debug, and sanitizer `NONE`. No CTest
or source edit occurred. The fresh prelaunch guard confirmed strict manifests,
pins, an available unlocked console session, and an empty RetroArch process
set.

The fresh input/state compatibility actual then exited 1 after 46.185 seconds.
Its private receipt records `stage=unload` and
`reason=input-compatibility-route-unload`, with detail that a RetroArch process
remained after stdin `QUIT`. Production-core control was unloaded and the
exporter was reaped; the importer completed its fresh-process load, but the
process-set guard failed during final unload. The source remained unchanged.

Read-only ownership checks found one live RetroArch process, but it did not
match the recorded exporter/importer PIDs, the pinned executable path, or the
unique configuration for this run. Although its start time fell within the
actual's interval, that does not establish ownership. It was left running; no
further frontend mode or strict receipt validation ran. The compatibility
failure and all private output remain preserved. Plan 09-05, FRONT-04, and
Phase 09 remain incomplete.

Next action: the parent executor owns the host-process hold and decides whether
the surviving frontend can be shown to belong to an authorized process before
cleanup or further acquisition. Do not stop it based on basename, timing, or
process group alone. Keep the frozen limits and failed evidence; no unchanged
actual was retried. Context can be cleared because the witness preservation,
fresh manifests, guard results, and failure diagnosis are recorded here and in
ignored Phase 09 outputs. The parent executor acts next; no user action is
requested unless ownership cannot be established and the process remains.

## Fresh compatibility and paired route/audio pass (2026-11-12)

The previously unowned RetroArch process exited naturally; no process was
stopped. The failed compatibility output remains unchanged. A new no-replace
compatibility output was allocated while retaining the unused fresh route/audio
manifests and roots. Strict manifest loading passed, the overlay pointer was
updated, and the fresh prelaunch guard confirmed an unlocked on-console
session, empty RetroArch set, and passing immutable pin checks.

The one authorized fresh-output input/state compatibility actual passed in
47.908 seconds. Its strict no-launch validator passed, and the wrapper
confirmed source unchanged and an empty frontend set. A second fresh host/pin
guard passed before route/audio acquisition.

The retained route/audio roots then passed the ordered acquisition: route in
67.587 seconds, strict route validation, audio binding preparation, paired
action/omission audio in 141.655 seconds, binding finalization, and strict
audio validation. All six wrapper stages returned zero and confirmed the
frontend process set empty. The earlier paired-alignment and unowned-process
failures remain preserved as failures; neither receipt was relabeled.

No continuation or SRAM policy actual has run at this identity yet. Plan
09-05, FRONT-04, and Phase 09 remain incomplete.

Next action: the parent executor continues with a fresh host/pin guard, then
actual continuation plus strict validation, both separate SRAM policies plus
strict validation, and the five final no-launch validators. Keep VSync and all
original bounds, inputs, pinned cores, and source identity fixed. Context can
be cleared with this checkpoint and the ignored private receipts preserved;
the parent executor acts next, and no user action is needed.

## Continuation actual stopped at exporter pause acknowledgement (2026-11-12)

After the compatibility and route/audio passes above, the fresh host/pin guard
passed and the ordered continuation/policies wrapper started at the frozen
source. The continuation actual exited with code 1 after 67.217 seconds; its
wrapper confirmed the RetroArch process set empty and unchanged source. The
saved `lb2-fresh-continuation.json` is `status=blocked_or_unknown`,
`stage=input`, `reason=RetroArch exited before the stdin command reply`.
The preserved failure stack places the exit in
`_wait_for_private_paused_mvs_frontend` after `FRAMEADVANCE`, while requesting
`GET_STATUS` to confirm the exporter pause. The retained exporter log has
3,254 complete MVS audio rows and video checkpoints through 720. It also
contains RetroArch audio-driver initialization warnings; causality is
unproven.

The pause was not confirmed, so no capture/save/import transaction or SRAM
policy ran. The wrapper stopped before strict continuation validation and
before all five final no-launch validators. The actual receipt/logs remain
preserved, with no retry or source/test changes. Plan 09-05, FRONT-04, and
Phase 09 remain incomplete.

Next action: the parent executor owns offline diagnosis of the exporter exit
before its `GET_STATUS` pause reply. Preserve the exact schedule, input masks,
VSync, frontend/core pins, and all fixed limits; do not retry unchanged. The
compatibility and route/audio receipts above remain valid at this source.
Context can be cleared; the parent executor acts next, and no user action is
needed.

### Parent handoff recheck — 2026-11-12 UTC

Root's host-compatible read-only check at00:04 UTC still found one RetroArch
instance. The positive ownership mismatch remains unresolved, so launches stay
stopped without a confirmation request. The user acts next if this instance is
still in use: finish with it and close it normally, then run
`$gsd-autonomous --from 9 --ws cpu-bus-diagnostic-sdk-alpha`.
That command resumes the unfinished09-05 acquisition; first verify an empty
process set and available session. A natural exit clears this guard under the
existing authorization. Do not terminate an unowned process, promote the failed
compatibility output or relabel a historical pass. Preserve the failed root;
use a fresh no-replace compatibility output if a retry is justified. Keep the
unused current route/audio roots and all source/pin/cap identities intact.

All code/test/contract repairs and source bindings are committed at frozenHEAD
`f9b2d3f27891166b1e922e236722fba093381266`. Only currentSTATE/checkpoint
continuity notes are intentionally uncommitted, preserving the witness's HEAD
stamp. Preserve this checkout and ignored `build/phase09` and
`local/qualification` evidence when clearing context. Phase09 remains
incomplete, and the separate Phase08 publication obligation remains open.

### Guard cleared before final handoff — 2026-11-12 00:07 UTC

Root's final host-compatible read-only check found an empty RetroArch process
set. The unowned instance exited naturally; no process was stopped. The run
continues under its existing authorization after a fresh session guard.
Preserve the failed compatibility output and allocate a fresh no-replace
compatibility root; do not relabel the failure or rebuild the unchanged
source/witness. Source remains frozen atf9b2d3f2; only continuity notes changed.
No user action is needed while this cleared guard remains satisfied.

### GET_STATUS caller-branch debugger preflight — 2026-11-12 UTC

The authorized next diagnostic was limited to one background exporter and a
caller-register capture at `command_get_status+256`. No RetroArch process was
launched and LLDB did not attach. The private preflight record is
`local/qualification/phase09/pause-get-status-preflight-6e174f87461246bd9ba1dce5b717b129/preflight.json`;
the matching ignored runner record and LLDB lookup logs are under
`build/phase09/pause-get-status-preflight-6e174f87461246bd9ba1dce5b717b129/`.
The record binds the worktree diff/file hashes and diagnostic tool hashes to
frozen HEAD `f9b2d3f27891166b1e922e236722fba093381266`. It retains the fixed
capture sequence 3433, pause target 3253, frame cap 3613, and 120-second wall
limit. The static disassembly confirms `x21==0` selects the fallback
`runloop_st->system.info.library_name`; otherwise it selects
`core_info->system_id`.

The target RetroArch binary is hardened-runtime signed and has no
`Get task allow` entitlement; the installed LLDB has no debugger entitlement.
The read-only `DevToolsSecurity -status` query returned
`Failed to get right definition for: system.privilege.taskport.debug`, and the
taskport authorization database read failed with exit 255. The fresh session
probe also reported no available on-console session. Under the no-permission-
change constraint, the parent directed stopping before launch rather than
triggering a debugger authorization prompt. The no-init LLDB option, symbol
lookup, and helper import passed; a caller breakpoint was not armed and no
caller registers were captured. Two earlier UUID-recorder setup errors were
preserved as tool-preflight failures; they did not launch a frontend.

Both preflight process-set checks were empty. No permission, security,
codesigning, source, or binary setting changed; the one-use runner now fails
closed before launch when the hardened target lacks `Get task allow`. This is
diagnostic readiness only and does not resolve the exporter exit or qualify
the pause. Plan 09-05, FRONT-04, and Phase 09 remain incomplete.

Next action: the parent executor selects a non-security-changing in-repo way
to identify or avoid the null status query. Keep the existing failure and
preflight records, and preserve the source, core, prefix, VSync, and process
limits. Context can be cleared with this checkpoint and ignored evidence; the
parent executor acts next, and no user action is requested.


## Strict isolated catalog diagnostic preparation — 2026-11-12 UTC

Frozen source remains f9b2d3f27891166b1e922e236722fba093381266. Current compatibility,
route and paired audio pass with strict parent validation; continuation fails
at the positively bound GET_STATUS NULL-copy crash. Historical selected source
branch remains UNKNOWN (matching libc destroys raw caller-x21 inference).
Debugger attach was canceled before launch under hardened/no-get-task-allow;
no signing, permission or security setting changed.

Reviewed failure-diagnostic source/test patch is preserved in exact local stash
4051c922693340320de5ae5e00c126c6d4f91065. Do not drop it or blindly pop stash@0.
Both owned files genuinely match frozen HEAD so existing strict parent identity
checks stay intact; no current-source bypass or validator relaxation. The
ignored builder successfully prepared the real strict catalog at
local/qualification/phase09/catalog-diagnostic-strict-20261112-01/catalog-plan.json.
Fresh parent validate plus12 offline mutation/boundary tests pass. Static
tracked minimal info omits optional stale version/extensions. Config adds only
libretro_directory/libretro_info_path, leaving VSyncON and baseline fields
unchanged. Pinned cache audit confines cache/refresh to explicit info_dir.

Independent builder review and ignored diagnostic runner/fake lifecycle tests
are in progress under build/phase09. No frontend launched in this stage. The
runner must retain exact prefix/capture3433/pause3253/framecap3613/wall120,
positively owned process lifecycle, two distinct PAUSED replies plus identical
complete owned audio rows, and stop without saving/importing/SRAM/acceptance.
Parent reviews before any actual and rechecks host/pins/empty process set. Last
host-compatible probe at about01:49UTC is available/on-console/unlocked; this
clears the earlier lock hold only at that instant, not future prelaunch checks.

Retained comparison bundle (no new importer):
local/qualification/phase09/current-20261111T235432Z-0feeeb91bd9a-audio/work-2833c27f95384375ba42ec7c4561a89d/comparison.gnmv,
73400432bytes, SHA25671eac17963c03151e412d51b73afa9b05f911e631032e901dc2a6418b0a7c83c.
Delayed user reply approves the Phase08 <=12s visible error check already
completed in its bound recovery evidence. No additional Phase09 foreground
permission, action or qualification follows from that answer.

Root continues authorized offline work and, if all guards clear, the bounded
background diagnostic. No user action presently needed. Keep checkout, ignored
build/phase09 and local/qualification evidence, current overlay pointer and exact
local stash. Do not create an administrative HEAD commit merely for continuity;
it would stale the valid witness. Plan09-05/FRONT-04/Phase09 remain incomplete;
Phase08 DEL07 shipping remains separately held and Phase10 has not started.


## Production catalog repair frozen; fresh actuals started — 2026-11-12 UTC

Current source08c3203c354852f3f4fb66008689e1aa9b3acaf8 includes reviewed production
catalog isolation for seed/export/import and restored private exit diagnostics.
Sourceb6ad2504 / nested recordsd9a8ff58 / outerpin08c3203c.615 affected Python
tests pass31.935s (one existing skip); causal baseline/four mutants detect missing
or unsafe gates, reapply passes; independent review clean. Evidence in
build/phase09/catalog-production-repair-review.md and
catalog-production-independent-review.md. Historical NULL branch stays UNKNOWN;
diagnostic02 is pause assurance only, not full continuation/SRAM acceptance.

Current isolated witness metadata/CTest and docs/rights/pins pass:
build/phase09/post-repair-readiness-23b60b0081ec4ad7b30f00e80bb9ff83/completion.json.
Old native witness/previous pointer and new strict binding saved in
build/phase09/catalog-production-source-refresh-37413f7270704675a6b0790b75adec50/.
Current pointer references fresh strict overlay
local/qualification/phase09/current-20261112T025333Z-a73215251753.env.
No old f9 parent is relabeled as new-source acceptance. Core/frontend/media pins
and guest/time/frame limits unchanged; no foreground action.

After host unlocked/on-console probe, fresh compatibility started in
build/phase09/input-compat-eed83c46746c46bc9c13671cd0e38aef/.
Root owns monitoring/strict validation, route/audio then full continuation and
both policies with all final strict validators. Inspect saved child/result before
any restart retry. No user action needed; plan/FRONT04/Phase09 incomplete and
Phase08 publication/Phase10 remain separate holds. STATE/checkpoint continuity
notes remain intentionally uncommitted to avoid administrative HEAD drift.


## Fresh normal parents pass; interrupted cleanup defect confirmed — 2026-11-12 UTC

At08c3203c fresh compatibility53.054s+strict, route83.372s+strict and paired
audio171.568s+finalization+strict pass. Wrappers:
build/phase09/input-compat-eed83c46746c46bc9c13671cd0e38aef/ and
build/phase09/route-audio-ec490c176f5a4040b2bfa5e7fe43d098/.
No frontend remains; source unchanged. No full continuation/policy run began.

Root checked production equivalent of wrapper cleanup interruption before a
longer actual. Fake-only causal real main/caller/owner/first signal-handler proof
CONFIRMS child can remain live/unreaped with stdin open if cleanup's initial
liveness or fallback log preservation is interrupted; no higher cleanup retry.
Normal baseline sweeps/reaps same fake child. No OS signal/native/frontend/
tracked edit occurred in proof; audit artifact:
build/phase09/production-cleanup-interruption-audit.md.

Root authorizes bounded in-scope repair preserving original interrupted/failed
outcome and only original unreaped child group, with meaningful caller regressions,
causal checks/fullaffectedtests/independentreview. Keep apps stopped during edits.
After sourcefreeze/witness metadata/newstrictmanifests, fresh all actuals required;
08c passes remain historical, no identityoverride/relabel. Root continues; user
has no action. Plan09-05/FRONT04/Phase09 incomplete; shipping/Phase10 separate.


## Interruption-safe source frozen; fresh actuals — 2026-11-12 UTC

Sourceca2cfcffc8b67605b09a8fdd82d5d1cec5d5612e; cleanup9de72db3, workflow08da7dbb,
nestedea9cd32e/outerca2cfcff.620 affected tests pass41.604s/oneexisting skip,
causal original/priorgapRED/fixedGREEN/unsafe mutants killed, independentreview
clean. Evidence build/phase09/cleanup-interruption-repair-evidence.md and
cleanup-interruption-independent-review.md. No native C/core/frontend/input or
per-actual frame/time bound changed. Root holds source/HEAD fixed through actuals.

Current isolated full build/witness metadata/pins/public union8CTests103.723s/
docsrights52.54s pass:
build/phase09/cleanup-readiness-4b9356f3d8064031a389ec6cc601f9a6/completion.json.
Both prescribed public sets are covered once, retaining all8 unique names.
Old witness/pointer and newstrictbinding: build/phase09/cleanup-production-source-refresh-ed5a71e8345540958cfbbed578d9bacb/.
Current strict overlay:local/qualification/phase09/current-20261112T033620Z-b3a89d103f0e.env.

Fresh available/onconsole/unlocked host guard; backgroundcompatibility started
build/phase09/input-compat-25381c4c805c4c6f860fcb70bfd377cd/.
Inspect owned child/result before restart retry. Root continues strictcompat,
route/audio, continuation/bothpolicies/all5strictvalidators. No user action;
plan/FRONT04/Phase09 incomplete. Keep all08c/f9 results as historical, no source
identity override/relabel. No adminHEAD commit during current actuals.

Hostregression default600watchguard replaced by measured1800setting, full CTest
command/presetjobs2 unchanged. Workstreamdiscovery adapter/explicitprevious08
files needed before claiming regression gate; see ignored postgate and critical
path audits. No frontendemulation limits changed. Phase08 publication/Phase10
remain distinct unresolved boundaries; no shipping/closeout started.


## Private capture classification failure and seeded-history repair — 2026-11-12 UTC

ca2freshparents PASS:compat97.57s+strict, route65.093s+strict,
audio159.574s/finalize/strict. Continuation failed115.357s at publicA/B
save-guest classifier applied to real private capture; no importer/policies/final
validators ran. Allownedfrontendsclosed. Wrapper:
build/phase09/continuation-policies-ae191693d6464f48b7378486123534d0/.
Rawprivate result lives under current-audio/fresh-state-private/
phase09-continuation-d251b2ae8ad743f3b4b149ff/result.json.
Complete RASTATE/MEM/structuralGNST config3/saveframe3433 observed; native
payload/load/suffix stillunknown. No privatebytes/hash in trackedrecord.

Audit build/phase09/private-state-classification-audit.md/.py/.json confirms
three private calls inherit publicclassifier, privatepolicies misbind LB2 to
publicA/B seeder, initialSRAM missing from nativeprefix, and hybridpatch after
suffix invalidfor guest SRAMconsumption. Root authorized integratedin-scope
harness/oracle repair; publicSDK/GNST/BSV and actualcaps stayunchanged.
AuxiliaryactualpublicGNMV writer getscontrolledtruthful basename/destination
and separatelybound identity; onlyFRONTENDwrites scratch, nohostSRAMcopy/rename.
KnownA/B+observedguestmutation histories independently replayed frombeforeframe1;
hybrid formedatrestoreboundary then4suffix; existing boundedneutralrecovery
rows/writeback modeled withoutpaddingaccepted4window.

Nativepublicsynthetic tests exercise initialconsumption, nonSRAMeffects,
suffixwrites/latepatchcounterexample andbadoption/size/mode/legacyrequests.
Workers ownexplicitnonoverlapping native/frontend files; noactualprivate/native
replay/frontend/focus/signals/Git. DevelopmentSDK/uncommittedsources notacceptance.
Preservedca2nativewitness:
build/phase09/classification-source-refresh-ac39bd19de144dc0976fdbb8abadd8f6/.
Rootownscommit/sourcefreeze/metadata/manifests/newallactuals. No useraction;
plan/FRONT04/Phase09incomplete; no shipping/Phase10/closeout started.
