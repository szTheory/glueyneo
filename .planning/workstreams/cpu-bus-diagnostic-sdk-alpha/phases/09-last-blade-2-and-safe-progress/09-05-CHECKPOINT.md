# Phase 09 Plan 05 Checkpoint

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
