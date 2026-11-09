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

No exact digest-matching copy of either pinned core was found among the build
artifacts, repo-local qualification backups, or same-size files in the
workspace. The original pair is not currently recoverable from this checkout.
No manifest digest or input identity was changed.

Prevention is now encoded in the workflow:

- `owned-debug-isolated` builds and runs CTest from
  `build/owned-debug-isolated`, separate from manifest-pinned cores.
- `--preflight-only` checks the original manifest without creating output or
  launching a frontend. Plan 09-05 runs it before and after isolated builds.
- The plan and `.planning/METHODOLOGY.md` now require qualification artifacts
  named by manifests to remain immutable and treat any identity mismatch as a
  stop.

The new preflight returned its fixed failure outcome against the current
manifest and did not launch RetroArch. The updated frontend contract suite
passed 186 tests; CMake listed the isolated preset successfully and
`git diff --check` passed. No build or CTest run was started in this follow-up.

## Resume condition

Under the current authorization, resume Task 01 only after the original
pinned ordinary and observed core binaries are re-established and match the
preserved manifest. Do not refresh pinned core or content identities. The
checkout contains no exact originals, so recovery requires an external exact
copy. If one cannot be supplied, the evidence owner must obtain separate user
authorization for a new identity and provide matching source and independent
witness evidence before revising Task 01. Once the identity gate is satisfied,
rerun the task with the preflight and isolated preset; Tasks 02/03 remain
blocked until the actual compatibility tracer passes. Phase 09 and FRONT-04
remain incomplete.

## Saved evidence

- This checkpoint: `09-05-CHECKPOINT.md`
- Private failure receipt: `local/qualification/phase09/input-compatibility-wave5-20261109/`
