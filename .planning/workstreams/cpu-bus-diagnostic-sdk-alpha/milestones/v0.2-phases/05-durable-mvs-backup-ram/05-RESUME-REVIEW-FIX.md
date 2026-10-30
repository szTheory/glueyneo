# Phase 05 Review Repair Evidence — 2026-10-30 Resumption

This note records the bounded repairs for the two findings in the preserved
`05-REVIEW.md`. The original review and its finding counts were not changed.
Neither finding was a false positive.

## WR-01 — explicit discard before publication

**Status:** Fixed.

`save_host_unload` and `save_host_destroy` now permit `ALLOW_DISCARD` for an
active transaction only when publication is not in flight and no outcome is
unresolved. Successful lifecycle transitions clear the transaction's pending
state, immutable byte pointer, byte length, and receipt. Post-rename uncertainty
and live publication remain blocked. The host contract now records the
prepublication choice and its limits.

The regression exercises both unload and destroy before the first publish
attempt. It checks dirty SRAM and the loss report, transaction flags, owner
state, zero publication attempts, no created save file, and that a later commit
cannot publish the discarded bytes.

**RED reproduction:**

```text
cmake --build --preset sdk-debug --target sdk_save_process
python3 -c '... test_explicit_discard_before_first_publication_unloads_or_destroys_safely ...'
```

The RED command exited 1. Both unload and destroy returned status 2
(`GN_STATUS_INVALID_STATE`) while dirty SRAM was pending, `publish_attempts=0`,
and neither in-flight nor unresolved state was set. Full output is retained in
ignored `build/phase05-resume-wr01-red.log`.

**Focused verification:**

- `cmake --build --preset sdk-debug --target sdk_save_process` — pass.
- Direct one-test run of `test_explicit_discard_before_first_publication_unloads_or_destroys_safely` — pass (both lifecycle subtests).
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` — pass, 1/1 CTest, 24.47 s.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_barriers$' --output-on-failure` — pass, 1/1 CTest, 6.36 s; in-flight and unresolved transition barriers remain covered.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_host_faults$' --output-on-failure` — pass, 1/1 CTest, 30.36 s; known pre-rename discard/retry and post-rename fault behavior remain covered.

## WR-02 — exact Python method inventories

**Status:** Fixed.

`tools/verify_sdk.py` now pins class/method IDs for every save Python CTest
mode (process, host faults, recovery, barriers, and registration) and for the
full documentation replay. It compares emitted unittest IDs with those fixed
inventories and rejects missing, extra, or duplicate IDs. The existing
positive `Ran N tests`, successful completion, assertion marker, and
denominator checks remain in force. The docs replay now records its checked
method IDs in the save evidence result.

Registration controls use fixed, truthful method-ID output fixtures. Their
reduced, extra, and duplicate mutations change the emitted method inventory
while keeping a positive denominator; the docs replay has the same controls.

**RED reproduction:**

```text
python3 -c '... test_python_inventory_rejects_a_reduced_process_output ...'
```

The RED command exited 1 because the old verifier accepted a one-method
`sdk_save_process` output with a positive test count and assertion marker. Full
output is retained in ignored `build/phase05-resume-wr02-red.log`.

**Focused verification:**

- `python3 -c '... test_exact_case_and_positive_assertion_inventory; test_python_inventory_rejects_a_reduced_process_output; test_omitted_extra_duplicate_zero_control_and_source_drift_fail ...'` — pass, 3/3 tests.
- The inventory regression checks all five pinned mode inventories, and rejects missing, extra, and duplicate method IDs for each; it also checks the full docs replay inventory and the same three mutations.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_process$' --output-on-failure` — pass; the current process mode selected all pinned methods.
- `ctest --preset sdk-debug --no-tests=error -R '^sdk_save_registration$' --output-on-failure` — 14 of 15 tests passed. The sole error was the parent-owned `test_save_rights_manifest_binds_current_and_immutable_sources`: the manifest still has the pre-repair source identity and awaits the parent’s source/rights refresh. This is recorded as a limitation, not a pass.

The full docs observation replay and full `--suite save` were not rerun here;
they remain for parent integration after source and rights identities settle.
No full CTest, provenance, or state campaign was started.

## Changed files owned by this repair

- `docs/native-save.md`
- `tests/sdk/save_host.c`
- `tests/sdk/save_process.c`
- `tests/sdk/test_save_process.py`
- `tests/sdk/test_save_registration.py`
- `tools/verify_sdk.py`

No rights manifest, project/workstream state, roadmap, or original review file
was changed by this repair. No commit was created.

## Source SHA-256

| File | SHA-256 |
|---|---|
| `docs/native-save.md` | `422672a11d7cdf8fcca6b656e76793e41aa42572dbc400340262defdcb9e67e2` |
| `tests/sdk/save_host.c` | `fee8b64fa32ac0afe81f21bf85971ee77dbd1446dbeca255434853b28474112b` |
| `tests/sdk/save_process.c` | `b9d28e26ed1d85079832ee896de7446e6535c0b696ddbd4f15ad8e2088da3960` |
| `tests/sdk/test_save_process.py` | `0ace7fc04cb68695ac0761fa2c300772932850cdae4a9a767611cb6c9cb60c58` |
| `tests/sdk/test_save_registration.py` | `24e73f70d442b8f1ef3cac8c732ca31372ef088f811e7ebd4257dc3336837d57` |
| `tools/verify_sdk.py` | `053014269d5bbbd25940e78cf4d3636ddf762ac37064ab0aec28d29dcf7967c7` |

`python3` AST parsing of the three edited Python files and `git diff --check`
passed. The retained source hashes are local repair identities; the parent
must refresh the final rights/source-bound evidence after integration.
