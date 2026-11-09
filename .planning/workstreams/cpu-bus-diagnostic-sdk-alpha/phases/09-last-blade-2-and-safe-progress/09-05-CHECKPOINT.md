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

## Resume condition

Under the current authorization, resume Task 01 only after the original
pinned ordinary and observed core binaries are re-established and match the
preserved manifest. Do not refresh pinned core or content identities. If the
original binaries cannot be re-established, the evidence owner must obtain
separate user authorization for any new identity and provide matching source
and independent witness evidence before a revised Task 01 run. Once the
identity gate is satisfied, rerun Task 01; Tasks 02/03 remain blocked until
the actual compatibility tracer passes. Phase 09 and FRONT-04 remain
incomplete.

## Saved evidence

- This checkpoint: `09-05-CHECKPOINT.md`
- Private failure receipt: `local/qualification/phase09/input-compatibility-wave5-20261109/`
