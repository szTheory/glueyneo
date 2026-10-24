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


## Wave2 initial gate

At `16de823c`, build passed; full CTest ran77 tests in128.52 seconds:
74 passed,3 failed. `mvs_input_observations` and its downstream
`qualification_frontend_smoke` regression exposed truncated audio delivery
across internal watchdog reset. The API generated811 frames but delivered1
in one observed call; the adapter correctly rejected that unequal accounting,
which interrupted the successful-video sequence. Separately,
`owned_cpu_inventory_check` rejected a stale `CMakeLists.txt` manifest digest.

A direct native regression deliberately positions watchdog expiry inside the
next output block, then checks exact generated/delivered counts, zero discard,
bounded capacity/canaries and at least two actual watchdog resets across18
frames. It fails at the expected generated/delivered assertion before repair.
The exact raw RED log remains ignored local evidence. Temporary diagnostic
prints were removed. No observer assertions were weakened.


Wave2 repair preserves the active sink/capacity across internal sound reset,
with chip/filter state reset and generated/delivered prefixes retained. An
external reset remains sink-free because no capture call is active. The direct
watchdog regression and existing observer sequence now pass unchanged.

Fresh repair checks pass6/6 in12.62 seconds; selected ASan/UBSan checks pass3/3
in66.43 seconds without diagnostics. The full wave rerun passes77/77 in142.46
seconds. Source manifest regeneration changed only the root `CMakeLists.txt`
digest, reflecting the intentional fixture/CTest integration; owned CPU code,
state and behavioral acceptance are unchanged. Schema/codebase drift hooks
remain nonblocking. Plan07-03 and07-04 are ready; they serialize under the
project's disabled-worktree configuration. Phase07 remains incomplete at2/7.


## Wave3 integration gate

After Plans07-03/04 (`1d945c73`), the configured owned-debug build passes;
fresh full CTest passes77/77 in127.86 seconds. Plan03 includes native
actual-boundary/overlap/lifecycle evidence (debug2/2, ASan/UBSan4/4,
focused TSan1/1). Plan04 repaired compact sound-program bank translation,
then fresh frozen native qualification passed the nine retained visual
predicates and native music/fire/release. Its failed/silent/stale receipts stay
local and remain failed/unknown history. See individual summaries for exact
coverage and TSan broader-target build limitation. No actual frontend sound or
heard/recognizable claim follows. Schema drift returns block=false; codebase
drift skips without a structure map. Phase07 incomplete at4/7; Plan07-05 ready.


## Wave4 partial — public Plan06 complete after scheduling recovery

The user requested an efficient recovery. Plan06's false dependency on a desktop
observation was replaced by its actual completed02/03 API/instance prerequisites.
It shares Wave4 with05;07 joins both in Wave5. Installed plan structures and DAG
readiness checks pass. Plan06 is2/2 and summarized;05 remains1/2 resource-waiting.
Wave4 and Phase07 are not complete. Total plans complete5/7.

Final code727c60fb: owned-debug79/79 in151.54seconds; committed-source headless
public CTest61/61 in127.753seconds; sequential clean lane timings148.35seconds.
Fresh static/shared C sound consumers and both installed chip-linkage gates pass.
Final ASan/UBSan corpora2/2 in10.46seconds. Earlier77/79 documentation staging,
clean scratch-directory and stale chip-gate failures are retained with repairs
in the Plan06 summary and ignored raw receipts. No GUI, playback, new device
observation, new dependency, hosted matrix result or emulator speedup is claimed.
Schema drift block=false; codebase drift skipped because no structure map exists.
Do not mark phase acceptance or start named verify-work/UAT/shipping here.


## Wave4 partial — bounded sound controls and current-model bound repair

The user made the desktop available for bounded audio controls. Two windows ran:
normal/action passed recording, route and complete PCM/RGB/chip replay; normal/
control completed recording but exposed the stale131-clock CPU excess check.
RED2dd4208c and repair77b40d33 prove current immediate DIVS160 and correct the
analytical excess to159 while retaining812-frame capacity. No emulated timing or
frozen signal criterion changed. Current CPU semantics1/1, focused alignment1/1,
smoke155 tests (one existing skip), affected CTest3/3 in142.07seconds, inventory
and documentation gates pass. Scoped independent review has no blocker.

Retained-data diagnosis exposes unequal menu input history despite matching active
origin and music window frame/sample boundaries; complete common music differs.
No acceptance receipt was reconstructed. Muted/disabled and graphics runs were
skipped, all owned frontend processes stopped, and private failures remain ignored.
Plan05 remains1/2, Phase07 incomplete5/7, Wave4 incomplete. Next named step is
focused debug of deterministic frontend input history; no unchanged GUI retry,
named phase verification/UAT, shipping or release was started.
