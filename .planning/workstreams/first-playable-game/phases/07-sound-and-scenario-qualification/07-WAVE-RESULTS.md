# Phase07 wave integration evidence

## Wave1 initial gate

After Plan07-01 and metadata correction `e4e0ad2b`, the configured owned-debug
build passed. Full CTest ran75 tests in156.18 seconds:70 passed,5 failed.
The failed result remains in local CTest logs. No failure was discarded.

- `sdk_package_build_shared`, `sdk_package_consumers_shared`: exact export
  allowlist omitted the two intentionally additive MVS audio API symbols.
- `ym2610_admission`, `sdk_host_closure`, `runtime_host_source_audit`: the
  source gate correctly rejected the local SSG reset patch because its exact
  digest inventory still described original upstream bytes.

Repair: add only the two declared public symbols to the exact export contract
and its parser fixture; document the reviewed local reset patch and original
upstream identities, then pin the exact patched source bytes. Negative controls
still reject unknown/private exports and altered third-party source. This is an
intentional source baseline change with a lifecycle regression, not a relaxed
gate. Follow-up verification passed: the source gate verifies all9 pinned files;
export controls pass12/12 and host-source controls pass4/4. A fresh full
`ctest --preset owned-debug --output-on-failure --no-tests=error` passes75/75
in160.82 seconds. Both exact export and third-party mutation rejection remain
enforced. No runtime code changed in this wave-gate repair.

The schema drift gate returns block=false; the codebase drift gate skips
because no structure map exists. Plan07-02 is DAG-ready. Phase07 remains
incomplete at1/7 plans.
