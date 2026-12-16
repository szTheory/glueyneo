---
gsd_state_version: "1.0"
milestone: v0.4
milestone_name: Broad MVS compatibility
current_phase: 15
current_phase_name: Regression controls and official v0.4 release
current_plan: 4
status: executing
stopped_at: Completed 15-03-PLAN.md
last_updated: "2026-12-16T02:36:59.766Z"
last_activity: 2026-12-16
last_activity_desc: Phase 14 complete, transitioned to Phase 15
state_head: 42755605c94330c303472a915cc7ef8cb7f48f93
progress:
  total_phases: 5
  completed_phases: 2
  total_plans: 17
  completed_plans: 15
  percent: 40
---

# Project State

## Project Reference

See shared [PROJECT.md](../../PROJECT.md), retained unchanged under the installed workstream closeout contract. This workstream's current state and [closeout](milestones/v0.2-CLOSEOUT.md) supersede its pre-archive routing for v0.2.

**Core value:** Trustworthy Neo Geo emulation that other software can embed easily.
**Current focus:** Phase 14 — CPU and board coverage for the new titles
**Last completed milestone:** v0.2 — Playable continuation and durable saves, `override_closeout`, 2026-10-30.

## Current Position

Phase: 15 (Regression controls and official v0.4 release) — EXECUTING
Current Plan: 4
Total Plans in Phase: 5
Status: Ready to execute
Last activity: 2026-12-16 — Plan 15-03 complete; LB2 route/audio/continuation/policies and isolation controls pass with known TSan/fuzz limits

### Deferred CI optimization — 2026-12-14

Measured on the last hosted CI run (40959180518, 2026-10-29): total wall clock
31 min, but the longest lane is 15.0 min (linux-clang); windows 12.1, macOS 11.4,
linux-gcc 8.3, sanitizer 4.5, fuzz 0.6. The matrix is capped at
`max-parallel: 2`, so six independent hosted lanes run in three waves. Proposed
follow-up (not applied during Phase 12 because `.github/workflows/ci.yml` and the
rights manifest are covered by the Phase 12 verification fingerprint):
(1) raise ci.yml matrix `max-parallel: 2 -> 6` and update the
`tests/workflow/test_ci_policy.py` contract assertion, expecting PR wall clock
near the 15-min longest lane with no summed-minute increase; (2) measure CTest
`jobs: 2 -> 4` for non-sanitizer presets before changing it; (3) consider
per-lane compiler caching with a preserved cold-build control; (4) raise the
three-lane release matrices from 2 to 3 while keeping publication serialized.
Apply at a boundary where the affected phase verification can be refreshed.

### Deferred CI optimization — 2026-12-16 (PR #19)

Measured on run `49903987977` (head `b13a4bd4`): critical path 1086.5 s
(windows-msvc); lane durations linux-clang 431.7 s, fuzz 143.6 s, sanitizer
576.9 s, linux-gcc 595.5 s, macOS 763.3 s, windows 1086.5 s; 60.0
runner-minutes. With `max-parallel: 2` the six lanes run in three waves, so four
lanes sit queued while two run, and `fail-fast: false` on PRs means every lane
finishes even after a failure. `ci-policy` runs only after all lanes, so the
required aggregate is the last signal (~20 min). Proposed follow-up, applied
after the v0.4 release boundary when verification can be refreshed:
(1) raise the matrix `max-parallel` from 2 to 6 (memory permitting) and update
the `tests/workflow/test_ci_policy.py` contract assertion; expected PR wall
clock approaches the ~18-min Windows lane with no summed-minute increase;
(2) run the `mvs_import_fuzz_corpus` fuzz pass in the dedicated fuzz lane only
and keep a short importer smoke in the general matrix lanes — the same corpus
currently runs in five lanes (four matrix lanes plus fuzz); measure before
removing, and keep the sanitizer corpus;
(3) surface failures earlier with a sub-2-minute static/policy job (classify,
ci-policy controls, public-content) ahead of the matrix, and consider PR-only
fail-fast for non-required lanes;
(4) evaluate per-lane compiler caching (sccache) for the 18-min Windows lane,
preserving a cold-build control;
(5) measure CTest `jobs: 2 -> 4` for non-sanitizer presets before changing it;
(6) raise the three-lane release matrices from 2 to 3 while keeping publication
serialized.
Applied during Phase 15 (not deferred): the ci-policy checkout now fetches full
history (adds ~4 s) so the delta base is present; the sanitizer corpus CTest
bound is 900 s with a 960 s wrapper after a 600.12 s hosted timeout; the normal
corpus keeps its 300 s bound.

### Phase 12 execution complete — 2026-12-14

Plans 12-01 (CMP.W/L An,Dn + native route), 12-02 (replay callback, observation
Release core, bounded driver) and 12-03 (gated actual run + replay) are complete.
The user confirmed the Mac was unlocked and available. The actual RetroArch run
completed 1800 active frames after P1 start at sequence 1383, with five distinct
320x224 captures, measurable movement, valid non-silent 48 kHz stereo PCM and
advancing chip counters over the origin-relative in-game window. The owned
frontend was reaped and the process set is empty. The deterministic 1801-mask
replay reached `schedule-end` with no fault and shared the actual schedule, core
and content hashes. Path-free receipts are under ignored `build/phase12/`;
incomplete attempts are preserved under `build/phase12/failed-attempts/`.
Three harness deviations are recorded in 12-03-SUMMARY.md: the process-local
startup contract replaces the invalid `origin: 1` replay branch, the pause
witness avoids the pinned RetroArch GET_STATUS NULL crash, and chip deltas are
summed over the origin-relative window. `PLAY-03` stays Pending until phase
verification. Next: `/gsd-code-review 12 --ws cpu-bus-diagnostic-sdk-alpha`,
then secure/validate/verify gates.

### v0.4 Phase 11 complete — 2026-12-14

Phase 11 accepted the generic variable-size MVS media profile and the verified
Last Resort, Neo Bomberman and The Last Blade manifests, with the selected MSX
and LB2 profiles retained as controls. `GN_MVS_PROFILE_GENERIC` relaxes only
program/sample/sprite sizes within board capacities; BIOS/fixed/audio/zoom stay
exact. The phase added a loaded-machine preservation regression (full 64 KiB
work-RAM snapshot, unlocked non-zero save-RAM byte, save-RAM ownership identity,
positive replacement control, profile/configuration assertion) and recorded
path-free private real-set import evidence under ignored `build/phase11/`.
Verification passed 7/7 must-haves; code review converged clean after two fix
rounds. Known pre-existing limit: `libretro_frontend_registration` fails under
`owned-debug-isolated` because its expected command hardcodes `build/owned-debug`;
it passes under the `owned-debug` preset and is unrelated to Phase 11.

### 09-06 suffix-deadline repair re-acquisition — 2026-12-11

The bounded suffix-deadline repair (`bb4576c1`, rights rebinds `4dda10b2`/`1fb03578`)
gives the importer's post-restore suffix its own `args.timeout` budget so a slow
restore cannot starve the four `FRAMEADVANCE` waits; the row waiter records
`args_timeout`/`suffix_entry_budget_ms` caller context. Its ordered re-acquisition
ran at source `1fb03578` on 2026-12-11 with `umask 077` and supersedes the
`5a1290eb` section below.

- Isolated `sdk_state_process`/`sdk_save_process` witnesses refreshed with pin
  preflight before and after and validated metadata at `1fb03578` (source
  content `8824a1e4...`, Debug, sanitizer NONE):
  `build/phase09/witness-refresh-09-06-590778c2bb6349ecbf8c413ee9109e8b/`.
- Fresh no-replace manifests/output roots:
  `local/qualification/phase09/current-20261211T194624Z-15be2fa5596a.env`.
- Prelaunch guard passed: session available/on-console/unlocked, zero
  RetroArch processes, strict fresh manifests, empty output roots, immutable
  pins. Record: `build/phase09/prelaunch-guard-09-06-15e18fc974364d2f947db04b3badea89/`.
- Input compatibility passed in 44.882 s with its strict validator (0.351 s):
  `build/phase09/input-compat-strict-bcf85182d85d40feab4ec9f5a11c479d/`.
- Route/audio passed every stage: route 48.503 s, validate-route 0.295 s,
  prepare 0.314 s, audio 140.871 s, finalize 2.141 s, validate-audio 2.062 s:
  `build/phase09/route-audio-2952bb9724e8474ebd8012aa87534cf3/`.
- Continuation passed in 117.041 s and its strict validator passed in 2.341 s;
  exporter exited before the fresh importer, imported container and restored
  payload matched the capture, saved and restored memory were equal, and the
  four-frame suffix plus independent reset-prefix witness completed. Receipt
  `.../lb2-fresh-continuation.json` reports `status: pass`. Wrapper:
  `build/phase09/continuation-policies-sampled-7294966700554abbb8e2796a612cf3d7/`.
- Policies failed after 105.793 s at `continuation-witness`. The public receipt
  `lb2-fresh-policies.json` records `status: fail`, stage `continuation-witness`,
  reason `fresh-state-frontend-route-blocked`; the private result records
  `independent reset-prefix result is missing or duplicated`. The
  `restore-history` importer startup-history native `local-export` with
  `initial_sram` failed at `capture-boundary-has-full-raw-frame observed=0`
  with 0 cycles/video/audio/state bytes. The `audio-frames` stage passed, so the
  sequence-reset repair is validated there; this is a later, separate failure.
  The `preserve-current` policy, the policies strict validator and the five
  final no-launch validators did not run.

All owned frontends are closed. No cap, input, VSync/no-focus rule,
guest-frame bound, admitted identity or strict validator changed. Plan 09-06,
Plan 09-05, FRONT-04 and Phase 09 remain incomplete; Phase 08 publication and
Phase 10 dependencies are unchanged. The next bounded action needs human
authorization: review/repair the `restore-history` importer startup-history
native witness, or justify a re-run under the unchanged schedule and caps; then
run the policies strict validator and the five final validators in dependency
order.

### 09-06 sequence-reset repair re-acquisition — 2026-12-11 (superseded by the suffix-deadline section above)

The sequence-reset repair (`72c47332`, rights rebinds `a2fcccc8`/`5a1290eb`)
removes the `reset == 1` requirement and detects the seed audio epoch restart
from the sequence returning to 1. Its ordered re-acquisition ran at source
`5a1290eb` on 2026-12-11 with `umask 077` and supersedes the `23d9ad5e`
section below.

- Isolated `sdk_state_process`/`sdk_save_process` witnesses refreshed with pin
  preflight before and after and validated metadata at `5a1290eb` (source
  content `21a8a924...`, Debug, sanitizer NONE):
  `build/phase09/witness-refresh-09-06-3c4520c0404d43f8add1a579694c47ee/`.
- Fresh no-replace manifests/output roots:
  `local/qualification/phase09/current-20261211T190345Z-dcb75d9917c8.env`.
- Prelaunch guard passed: session available/on-console/unlocked, zero
  RetroArch processes, strict fresh manifests, empty output roots, immutable
  pins. Record:
  `build/phase09/prelaunch-guard-09-06-c2b7add2385549c0bc4cf65432aedca7/`.
- Input compatibility passed in 43.740 s with its strict validator (0.210 s):
  `build/phase09/input-compat-strict-b39b73d7d7484dcd8a9d2d82adf3a710/`.
- Route/audio passed every stage: route 47.058 s, validate-route 0.241 s,
  prepare 0.278 s, audio 140.147 s, finalize 2.023 s, validate-audio 2.015 s:
  `build/phase09/route-audio-1028d0d7167e4ff6a39da4eaac0a6fae/`.
- Continuation failed after 63.686 s at `observations` with
  `process-local input rows did not reach their fixed boundary`. The exporter
  log had 3,424 complete rows with contiguous sequences 1..3,424 and no reset;
  the fixed 2-second per-step `FRAMEADVANCE` waiter required row 3,425 and did
  not observe it while the process stayed alive. Private result:
  `local/qualification/phase09/current-20261211T190345Z-dcb75d9917c8-audio/fresh-state-private/phase09-continuation-9527328bc7de42e6ae68c41d/result.json`.
  Wrapper:
  `build/phase09/continuation-policies-sampled-76b322713f314d7d81282013400f2096/`.
- Policies and all five final no-launch validators did not run. The
  `72c47332` sequence-reset repair remains unvalidated at the actual policy
  level. The failed receipt, private result, retained exporter log and
  buffered process-output mirror are preserved.

All owned frontends are closed. No cap, input, VSync/no-focus rule,
guest-frame bound, admitted identity or strict validator changed. Plan 09-06,
Plan 09-05, FRONT-04 and Phase 09 remain incomplete; Phase 08 publication and
Phase 10 dependencies are unchanged. The next bounded action needs human
authorization: review/repair the per-step frame-row wait, or justify a re-run
under the unchanged schedule and caps; then re-run policies and all five final
validators in dependency order.

### 09-06 reset-epoch repair re-acquisition — 2026-12-11 (superseded by the sequence-reset section above)

The reset-epoch rebind (`93cdb60e`, rights rebinds `5d44152a`/`23d9ad5e`)
was re-run at source `23d9ad5e` on 2026-12-11 with `umask 077`. This supersedes
the earlier `6e245e30` section, whose results and preserved failure are recorded
in [09-06-SUMMARY.md](phases/09-last-blade-2-and-safe-progress/09-06-SUMMARY.md).

- Isolated `sdk_state_process`/`sdk_save_process` witnesses refreshed with pin
  preflight before and after and validated metadata at `23d9ad5e`:
  `build/phase09/witness-refresh-09-06-51a237c9b76f4979ae6b9055b2fdc058/`.
- Fresh no-replace manifests/output roots:
  `local/qualification/phase09/current-20261211T184646Z-23ccf65fbeb1.env`.
- Prelaunch guard passed: session available/on-console/unlocked, zero
  RetroArch processes, strict fresh manifests, empty output roots, immutable
  pins. Record: `build/phase09/prelaunch-guard-09-06-59c4e21d84a44985a5136524d4237def/`.
- Input compatibility passed in 43.933 s with its strict validator (0.313 s):
  `build/phase09/input-compat-strict-44ab6649e9a84f90ab32e94bcde0c2a5/`.
- Route/audio passed every stage: route 47.857 s, validate-route 0.460 s,
  prepare 0.511 s, audio 141.730 s, finalize 2.885 s, validate-audio 2.646 s:
  `build/phase09/route-audio-d05928ccf0e645448dab44cb4690ef7c/`.
- Continuation passed in 109.198 s and its strict validator passed in 3.336 s.
  The exporter exited before the fresh importer and the imported container and
  restored payload matched the capture.
- SRAM `restore-history` policies failed after 16.838 s at `audio-frames` with
  `inconsistent chip frame record`. Measured cause: the real seed log restarts
  its audio sequence at 1 after `[INFO] [Core] Réinitialisation.`, but the
  post-reset row's `reset` field is `0`; the `93cdb60e` rebind requires
  `reset == 1`, so the restart is not detected. The failed receipt, private
  result and seed log are preserved. No policy validator or final no-launch
  validator ran. Wrapper:
  `build/phase09/continuation-policies-sampled-8d8524f647cb494d9e90f718e660be6a/`.

All owned frontends are closed. No cap, input, VSync/no-focus rule,
guest-frame bound, admitted identity or strict validator changed. Plan 09-06,
Plan 09-05, FRONT-04 and Phase 09 remain incomplete; Phase 08 publication and
Phase 10 dependencies are unchanged. The next bounded repair must detect the
seed audio epoch restart from the observed reset boundary without requiring the
record's reset flag, with a generated regression using the real `reset=0`
ordering and independent review, followed by a fresh ordered campaign from
input compatibility.

### Explicit user-requested pause — 2026-11-12T14:59:51.877Z

User explicitly paused on 2026-11-12. This overrides prior text saying root continues or waits for unlock. Stay paused even if the Mac becomes available; resume only when the user invokes resume/continuation. The last session readback was locked; no new lock-state probe was run during pause. RetroArch is not running and all delegated workers are terminal.

The pause commit changes HEAD. Current native witnesses are stamped5292b45c, so they are stale for post-pause HEAD. Their binaries and metadata are preserved under build/phase09/pause-20261112/. On authorized resume, inspect the scoped HANDOFF.json and .continue-here.md, preserve all old evidence, check immutable core pins, configure/build only isolated sdk_state_process and sdk_save_process (two jobs), and validate the tiny public diagnostic export against then-current HEAD/source-content/Debug/NONE; recheck pins. Required public suite results remain point-in-time evidence at identical source bytes, not new-revision runs. Strictly reload manifests, confirm native and source identities, and allocate fresh no-replace manifests if any bound bytes changed. No broad rebuild or actual campaign belongs to pause.

After the owner resumes and confirms Mac availability, recheck unlocked/on-console session and an empty RetroArch set before background compatibility plus strict validation, route/audio/finalize/strict, continuation/both policies and all five final strict validators. Preserve all original caps, inputs, VSync-on Phase09 profile, no-focus rules and failures. Then complete09-05 summary and installed postgates; Phase09 remains incomplete. Phase08 publication is a separate shipping boundary and Phase10 remains blocked by08+09.

Exact next command: $gsd-resume-work --ws cpu-bus-diagnostic-sdk-alpha. It restores this workstream handoff; it does not authorize automatic app launch while locked or a new phase/shipping. Context may be cleared after handoff verification, keeping this checkout, ignored private media/pins/manifests/raw results/build scripts and retained stash. The structured handoff is workstream-scoped to preserve the pre-existing deletion of root .planning/HANDOFF.json and avoid unrelated workstream state.


### Current locked-session hold — 2026-11-12 UTC

The reviewed ordering/classification/seeded-history source is frozen at
5292b45ccd265a872e7128ea8ca78d250dbfbaed. Isolated configure/build, immutable pin
checks before/after, exact native diagnostic metadata, the required eight-test
public union (74.785s) and docs/rights (28.017s) all pass. Receipt:
build/phase09/private-history-readiness-066841a9749c4fa4bb7434ad0d1f0985/completion.json.
No actual frontend has launched at this source. All old actuals remain historical.

Fresh no-replace manifests strictly load and match all shared frozen identities.
Current build/phase09/current_overlay.txt now names
local/qualification/phase09/current-20261112T051556Z-e8c49da44d4b.env.
Binding and previous pointer preservation:
build/phase09/reviewed-overlay-f1370c67738a4c609fc16fc895b4cf7c/fresh-overlay.json.
The latest host-compatible Swift readback reports on-console=true,
session_available=true, screen_locked=true. This blocks frontend launch;
no focus/permission workaround or actual retry is authorized by elapsed time.
Readback is saved in the readiness root as pre-actual-session-readback.json.
Owner availability question is pending: unlock the Mac and confirm available,
or keep frontend tests stopped. Existing Phase08 brief-foreground approval is
already fulfilled and grants no Phase09 focus. No frontend is running.

Next actor: owner unlocks/confirms availability; root then rechecks session and
empty frontend set, keeps5292 source/HEAD fixed, runs background compatibility
plus strict validator, route/audio plus finalize/strict, continuation/both
policies and all five final strict validators. Use current overlay, not oldca2.
No actuals have run in these fresh output roots. After success, write09-05
summary and run installed aggregate/Nyquist/security/whole-phase review/
workstream-aware regression/goal verification gates. No09-05 summary or Phase09
completion claim yet. Phase08 publication remains a separate shipping boundary;
Phase10 depends on both08 and09 and remains unstarted.

Resume command after the Mac is available:
`$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`.
It resumes only the unfinished09-05 actual campaign and later authorized gates;
it does not grant foreground access or shipping. Context can be cleared once
this handoff is checked, preserving this checkout, ignored media/pins/raw
results/build evidence and the retained stash. Required current witnesses and
manifest identities must not be rebuilt or relabeled casually.

### Current reviewed ordering freeze — 2026-11-12 UTC

Frozen source5292b45ccd265a872e7128ea8ca78d250dbfbaed includes reviewed importer
ordering82372d02, nested source records413bac90 and outer rights binding5292b45c.
All actual subject observations remain live; zero quit, positive death, empty
frontend set and cleanup precede independent startup/suffix/raw comparisons.
Every acceptance predicate remains. Source-copy reversions reject and final
632 affected Python tests pass24.979s (existing skip1). Independent review:
build/phase09/importer-ordering-independent-review.md; causal/evidence report:
build/phase09/importer-ordering-repair.md. Actual helper costs/effects unknown.
Tracked debug: .planning/debug/phase09-importer-validation-order.md.

Current isolated build/metadata/pin/public-union/docs readiness is running at
build/phase09/private-history-readiness-066841a9749c4fa4bb7434ad0d1f0985/.
No actual has launched at5292. Source/HEAD must stay fixed. Prior5f6 witness,
metadata and overlay are preserved under
build/phase09/importer-ordering-source-refresh-91ae6e75fed64577b1857861fca60b14/.
Current_overlay still names historicalca2 and must not be used for current
acceptance. After readiness, allocate fresh no-replace manifests and strictly
bind only those to5292. Fresh host/empty-process checks precede compatibility,
route/audio, full continuation/both policies and all five strict validators.
No frontend is running. Root continues; no user action needed. Phase09 remains
incomplete, with Phase08 publication/Phase10 boundaries unchanged.

### Current importer ordering repair — 2026-11-12 UTC

The private classification and independent seeded-history repair is committed
through 5f6bbbdc6412b8adc1b2469c44d8997f3077f68d. Both independent reviews are
clean. Full affected Python tests and causal native/history controls pass.
Current-source isolated configure/build, exact SDK diagnostic metadata, immutable
pin guards, required eight-test public union and docs/rights pass; receipt:
build/phase09/private-history-readiness-1ae87cf727cf42de86f218ca589750d8/completion.json.
No actual frontend has run at this revision. Current overlay still names ca2
historical receipts and MUST be replaced with genuinely fresh strict bindings.

Before fresh acquisition, read-only critical-path review confirmed independent
startup and suffix native witnesses execute while the importer is alive. Their
current duration is unknown; source ordering unnecessarily spends fixed live
frame/time/tail budgets. Audit: build/phase09/importer-critical-path-audit.md.
Root authorized only deferring this independent computation/comparison until
QUIT/reap and positive owned-process death, preserving all evidence, checks,
limits, protocols, oracle independence and failure retention. Alignment debugger
owns smoke orchestration/tests and ignored proof; root owns global records,
rights/Git/source freeze, native identity refresh, manifests and actuals. No
runtime/native code change or frontend launch is authorized to this worker.
No app is running. Root continues; no user action needed. Plan09-05/FRONT04 and
Phase09 remain incomplete; Phase08 publication and Phase10 remain separate.

The earlier classification repair description below is historical: its statement
that source is uncommitted is superseded by this section. Keep all failed raw
results and prior witness preservation; do not relabel them as current acceptance.

### Current private-state/history repair — 2026-11-12 UTC

Atca2cfcff, fresh compatibility97.57s+strict, route65.093s+strict and paired
audio159.574s+finalization+strict pass. Full continuation then failed115.357s,
stage state-container: genuine private capture inherited the public A/B save-
fixture classifier. All owned frontends closed; no unchanged retry, importer,
SRAM policies or final validators followed. Wrapper:
build/phase09/continuation-policies-ae191693d6464f48b7378486123534d0/.
Private result is under current audio/fresh-state-private/
phase09-continuation-d251b2ae8ad743f3b4b149ff/result.json (not directly audio/).
The saved uncompressed RASTATE/MEM has complete structural GNST, LB2 config3 and
saveframe3433; native payload/restore/suffix validity remains unproved. Private
bytes/hash stay ignored. No acceptance follows from structural parsing.

Read-only audit/proof: build/phase09/private-state-classification-audit.md/.py/.json.
It confirms three private save calls omit explicit private classification; public
seed writer also incorrectly receives selected LB2 instead of its A/B guest.
Independent reset-prefix lacks initial SRAM, and old hybrid construction patches
SRAM after executing a suffix. These are harness/proof defects, not permission
or player API decisions. Existing known-SRAM invariance checks must be replaced
with equally strong independently executed histories, not removed.

Root authorized integrated repair within existing09-05 scope. Two nonoverlapping
workers under alignment_debug own native test witness/codec/tests versus frontend
orchestration/strict validator/tests; manager owns docs/newdebug/coordination.
Native optional initial SRAM installs exact65536bytes BEFORE first prefixframe;
optional final snapshots afterfixed4suffix/boundedexisting local-import neutral
recovery rows preserve legacy requests/publicSDK/GNST/BSV and allcaps. Public
synthetic guest-consumption/suffix-write/latepatch controls pass; no private
native replay or frontend launch by workers. Frontend auxiliary writer uses
owned firstparty publicGNMV undercontrolledbasename, separately binds generator/
media/core/config/transport and lets ONLYfrontend write private scratch SRAM.
No host SRAMcopy/rename/patch. Public strict A/B/read-beforewrite paths remain.
InitialA→independentprivateprefix; knownB→independentimportstartup; historical/
hybrid constructed ATrestoreboundary thenfixed4suffix; legitimate guest SRAM
changes and declaredneutralrecovery/writeback rows independently modeled.

Source/SDK development files are now intentionally uncommitted; no actuals until
integration/tests/independentreview/newsourcefreeze. Current native witness before
this repair preserved at
build/phase09/classification-source-refresh-ac39bd19de144dc0976fdbb8abadd8f6/.
Root owns globalSTATE/checkpoint/rights/Git/finalwitness/manifests/actuals. Keep
allca2/08c/f9 receipts historical. Plan09-05/FRONT04/Phase09 incomplete; root is
continuing, no user action needed. Phase08 shipping and Phase10 remain separate.

### Earlier interruption-safe actual refresh — superseded by current repair above

Current frozen source is `ca2cfcffc8b67605b09a8fdd82d5d1cec5d5612e`. Cleanup source9de72db3,
workflow guard08da7dbb, nested source recordsea9cd32e and outerpinca2cfcff are
committed. Real caller/owner/handler regressions and isolated original/prior-gap
RED, fixedGREEN and unsafe mutants pass; full affected620 tests pass41.604s
(one existing skip), source/test/docs hashes match independent clean review.
Evidence: build/phase09/cleanup-interruption-repair-evidence.md and
cleanup-interruption-independent-review.md. New debug record is
.planning/debug/phase09-cleanup-interruption.md. Original failures/audit corrections
are preserved. No native C/frontend/core bytes or actual emulation bounds changed.

Current-source isolated full build/witness metadata, both immutable pin guards,
union of both required public CTest sets (8 tests,103.723s), and docs/rights
(52.54s) all pass at
build/phase09/cleanup-readiness-4b9356f3d8064031a389ec6cc601f9a6/completion.json.
The union avoids repeating the two overlapping tests and retains both required
sets/CTest environment. Previous native witness and pointer plus new strict
binding saved under build/phase09/cleanup-production-source-refresh-ed5a71e8345540958cfbbed578d9bacb/.
Canonical current_overlay.txt now points to
local/qualification/phase09/current-20261112T033620Z-b3a89d103f0e.env.
No prior08c/f9 actual is relabeled as current acceptance.

Fresh host-compatible probe is available/on-console/unlocked. Root started
only background input/state compatibility at
build/phase09/input-compat-25381c4c805c4c6f860fcb70bfd377cd/.
Do not change source/HEAD or launch another actual while it runs. On restart,
inspect its child/result before repeating. Root owns strict validation, then
fresh route/audio, full continuation and both SRAM policies, plus all five final
validators. Plan09-05/FRONT04/Phase09 remain incomplete. No user action needed.

Postgates still required after actuals: aggregate/summary, Nyquist/security,
whole-phase review/disposition, selected regression, goal verification. Installed
1.20.0 flat regression discovery misses workstreams: use active-workstream
predecessor reports explicitly; see postgate-readiness-audit.md and
regression-critical-path-audit.md in build/phase09. The full configured CTest
command remains unchanged with preset jobs2. Its host watchdog is now1800s,
measured prior serial1184.94s;600 was only an absent-key watcher fallback. All
actual child/frame/input/acceptance limits stay fixed. Phase08 DEL07 publication
is separate; Phase10/milestone closeout remain unstarted.

### Earlier interrupted-cleanup repair — superseded by source freeze above

At frozen08c3203c, fresh compatibility53.054s+strict, route83.372s+strict and
paired audio171.568s+finalization+strict all PASS; every owned frontend closed,
HEAD unchanged. Wrappers are
build/phase09/input-compat-eed83c46746c46bc9c13671cd0e38aef/ and
build/phase09/route-audio-ec490c176f5a4040b2bfa5e7fe43d098/.
Full continuation/policies have NOT started.

Parent held the longer actual while checking the production equivalent of the
ignored runner's cleanup interruption edge case. Fake-only real-main/caller/
owner/signal-handler proof CONFIRMS a defect: first termination-handler exception
at initial liveness or fallback log preservation skips original-child group
cleanup; the caller reports blocked/unknown with child still live/unreaped/stdin
open. Normal baseline sweeps/reaps that same fake child. No OS signal, child,
tracked edit or actual failure was used to establish it. Production higher-level
caller has no guaranteed retry. Independent audit is under
build/phase09/production-cleanup-interruption-audit.md.

Root authorizes an in-scope least-disruptive cleanup repair with regressions and
independent review, preserving original failure, original unreaped Popen group
ownership and exact resource limits. All actual frontends remain stopped during
source edits. Old08c normal passes stay preserved, not new-source acceptance.
After repair/source records/freeze, refresh native witness metadata and strict
manifests and acquire fresh parents, continuation/both policies/all validators.
Root continues; no user approval/action needed. Plan09-05/FRONT04/Phase09 remain
incomplete; Phase08 shipping and Phase10 remain separate unresolved boundaries.

### Earlier source-bound actual refresh — superseded by cleanup repair above

Production catalog repair is independently reviewed and frozen at
08c3203c354852f3f4fb66008689e1aa9b3acaf8. Source repair b6ad2504, nested records
d9a8ff58, outer pin08c3203c. Source/test/docs frozen hashes match615 passing
Python tests (one existing skip), isolated baseline RED/four unsafe mutants
killed/reapply GREEN, and clean independent production review. Exact evidence:
build/phase09/catalog-production-repair-review.md and
build/phase09/catalog-production-independent-review.md. The saved diagnostic
patch is now integrated; original stash4051c922693340320de5ae5e00c126c6d4f91065
is retained. No native C/runtime or pinned frontend/core bytes changed.

Current-source isolated witness metadata/CTest, immutable before/after pins,
and docs/rights pass in
build/phase09/post-repair-readiness-23b60b0081ec4ad7b30f00e80bb9ff83/completion.json.
Previous native witness is preserved under
build/phase09/catalog-production-source-refresh-37413f7270704675a6b0790b75adec50/.
Fresh strict overlay is
local/qualification/phase09/current-20261112T025333Z-a73215251753.env,
with binding/previous pointer in that source-refresh directory; canonical
build/phase09/current_overlay.txt now points there. All output directories
are fresh/no-replace. F9 passing parents remain historical only.

Host-compatible fresh probe is available/on-console/unlocked. Root launched
only authorized background input/state compatibility at
build/phase09/input-compat-eed83c46746c46bc9c13671cd0e38aef/,
with owned child invocation/completion records there. No source/HEAD commit
while actuals run. On restart inspect process/receipts before repeating any run.
After compatibility passes, strict validation, route/audio, then continuation
and both SRAM policies plus all five final strict validators remain. Original
VSyncON/per-process frame/time/resource limits and no-foreground rules remain.
Root continues; no user action needed. Phase09/FRONT04/09-05 remain incomplete.
Phase08 DEL07 publication remains separately held; Phase10 has not started.

### Earlier production catalog repair — superseded by source freeze above

The isolated catalog diagnostic02 passed pause assurance in46.765s: exact
prefix3257rows, stable PAUSED neogeo replies through the unchanged two-query/
complete-owned-row helper, clean quit0 and empty frontend set. Record:
local/qualification/phase09/catalog-diagnostic-strict-20261112-02/runner-record.json.
No save/import/SRAM/acceptance proof. Historical NULL source branch stays UNKNOWN.
Failed01 remains preserved (prequery collector-order wrapper error, now repaired
and regression-tested/reviewed); see the active debug record and ignored runner
review. No frontend remains running.

Parent reapplied reviewed diagnostic stash4051c922693340320de5ae5e00c126c6d4f91065;
stash remains retained. The two tracked Python files now intentionally differ
from frozen f9. Production private catalog repair/tests/docs are in progress,
with independent review before commits/source freeze. Never use old f9 parent
receipts as changed-source acceptance or relax identities. After source freeze,
refresh isolated witness and genuinely new manifests, then all actual parent,
continuation and both SRAM policy runs plus strict final validators. No native
actual during source edits. Root continues authorized work; no user action needed.
Keep checkout, ignored evidence, current overlay and retained stash. Phase08
publication, Phase10 and milestone closeout remain separately incomplete.

### Earlier catalog diagnostic preparation — superseded by production repair above

Plan09-05 remains incomplete. At frozen HEAD `f9b2d3f27891166b1e922e236722fba093381266`,
fresh compatibility47.908s+strict, route67.587s+strict and paired audio141.655s+
finalization+strict pass. Continuation then failed67.217s at first GET_STATUS
following FRAMEADVANCE; the owned macOS SIGSEGV is positively bound to NULL
strlcpy source. The historical selected branch is UNKNOWN; raw callee x21 does
not recover caller core_info. No save/import/SRAM proof or unchanged retry.
See [active debug record](../../debug/phase09-pause-status-exit.md).

The private failure-diagnostic repair is reviewed/tested but temporarily saved
as exact local stash `4051c922693340320de5ae5e00c126c6d4f91065`; do not lose it or
blindly pop another stash. Both owned source/test files genuinely match f9 so
the already passing strict parent evidence stays valid. No source override or
relaxed validator was used. Strict offline catalog preparation/readback passes
at `local/qualification/phase09/catalog-diagnostic-strict-20261112-01/catalog-plan.json`.
It copies the byte-identical pinned observed core and static tracked minimal
info, adding only private core/info paths. Optional stale version/extensions
are omitted. Cache audit confines cache/refresh to explicit info_dir; no added
cache setting. Historical assets-only failed-source prototype remains retained.

Ignored builder/tests and review notes are under `build/phase09/catalog-diagnostic*`.
Independent prototype review and a separate owned diagnostic runner with fake
lifecycle tests are in progress. No frontend launched during this preparation.
Parent must review actual runner and guards before one diagnostic-only attempt;
exact prefix/capture3433/pause3253/framecap3613/wall120/VSyncON remain fixed.
No save/import/SRAM or qualification receipt in this diagnostic. Keep selected
source branch UNKNOWN even if catalog isolation changes behavior.

The previously locked desktop now reports available/on-console/unlocked in a
host-compatible read-only probe at about01:49UTC. Fresh host/process/pin guards
remain mandatory immediately before any launch; never close an unowned process.
Root continues offline preparation and review, then the authorized background
diagnostic if guards pass. No user action currently needed. The delayed user
answer approves the Phase08 final visible error check up to12s; that check was
already completed in its bound recovery evidence. It grants no new Phase09
foreground action; background-only Phase09 limits remain in force.

Keep checkout, ignored build/private evidence, current overlay pointer and exact
local stash. Do not make an administrative HEAD commit that stales the witness.
Phase08 remains incomplete only for separate DEL07 shipping/public-download;
Phase10 and milestone closeout remain unstarted. Remaining Phase09 actuals and
formal post-gates (including selected regression) still precede acceptance.

### Earlier recovered process guard — superseded by current preparation above

**Hold cleared before handoff:** root's final host-compatible read-only check
at2026-11-12 00:07 UTC found zero RetroArch instances. No process was stopped.
Continue the existing authorized run after a fresh session/process guard,
preserving the failed compatibility receipt and allocating a fresh no-replace
compatibility output. No source/HEAD/witness change occurred; do not rebuild
or repeat unchanged prep solely for this resolved guard. The hold description
below remains incident history, not an unresolved user action.

Phase09 Plan09-05 remains incomplete. Current frozen source is
`f9b2d3f27891166b1e922e236722fba093381266`; the reviewed paired setup repair is
`842dd20c`, with nested/outer source bindings `ef340478`/`f9b2d3f2`.
Full affected tests, independent repair review and the36.463s docs/rights gate
passed. The isolated state witness was preserved/refreshed, its source/content/
Debug/NONE metadata passed, and immutable pins/fresh manifests passed. Keep
`build/phase09/current_overlay.txt` and its referenced private manifests/outputs.

The fresh f9 compatibility actual failed after46.185s at unload:
`input-compatibility-route-unload`, because the final process set contained a
RetroArch process that matched neither recorded child, pinned executable path
nor unique run config. Production control unloaded and exporter reaped; fresh
importer state load occurred, but the failed receipt is not acceptance. The
unowned process was not stopped. Root's host-compatible read-only recheck at
2026-11-12 00:04 UTC still found one instance. No further native launch, strict
compatibility validation, route/audio/continuation/policy actual or final
validator is authorized while that unresolved process guard remains.

Next actor is the user if that instance is still in use: finish with it and
close it normally. Then resume this run with
`$gsd-autonomous --from 9 --ws cpu-bus-diagnostic-sdk-alpha`.
The next executor must first recheck the process set and session. A natural
exit clears this guard without a new permission or risk acceptance; never
terminate an unowned process merely to resume. Assess the failed compatibility
receipt, preserve its output, and allocate the necessary fresh no-replace
compatibility output before a justified retry. The latest route/audio output
roots are unused. Keep source/witness/manifest identities aligned and original
VSyncON/input/frame/time/resource limits; do not repeat source-only preparation
or unchanged tests just for this administrative handoff.

All runtime/tool/test repairs and source bindings are committed. Only this
STATE and the current09-05 checkpoint are intentionally uncommitted continuity
notes, preserving frozenHEAD/witness identity. Original unrelated user dirt
remains untouched. Keep this checkout plus ignored `build/phase09` and private
`local/qualification` evidence; a fresh clone alone loses those receipts.
Context can be cleared after the handoff check. Phase08 local verification is
still41/42 with onlyDEL07's separate shipping/public-download gate open; no
publication, Phase10, milestone closeout or999.1 work started. After09-05 actuals
pass, execute the installed phase09 post-gates, including selected regression
gate, before any phase acceptance. Do not generate an implementation gap plan
for Phase08's publication obligation or move that obligation toPhase10.

### Active Phase 09 continuation — 2026-11-11

At `f3ee8962`, compatibility actual67.613s completed before a server restart;
recovery validated its saved receipt without repeating the run. Fresh route
53.729s and strict validation passed; paired audio failed on whole-dictionary
baseline equality. Both children had identical complete pre-active rows1..3,392
(masks, cycles, chip counters and sample counts) and2,750,938stereo PCM frames.
Continuous BSV fixes their inputs; pause/step commands do not HALT that route.
Only host pause acknowledgment/step history differed by one row. The repair
keeps every per-child schema/arithmetic/neutral-row check, compares invariant
guest baseline fields, and additionally requires exact complete setup-row and
PCM equality before the first active row. Causal actual-orchestration/independent
BSV-decoder regression proves baseline RED/fixed GREEN; START/timing/chip/count/
PCM drift controls and gate-deletion/selector-HALT mutations fail closed.
Full affected LB2/smoke suites pass. Audio contract text now distinguishes this
continuous-BSV path from generic active-scene START/HALT setup. See
[paired alignment debug record](../../debug/phase09-paired-start-alignment.md).
Independent three-file repair review is clean at
`build/phase09/paired-start-alignment-repair-review.md`; parent full LB2 checks pass.
No actual was retried; source bindings/fresh actuals remain next. Phase09,
FRONT-04, continuation, SRAM policies and final validators remain incomplete.

At `c34bed43`, input compatibility and route strictly passed. After an unrelated
RetroArch instance closed naturally, a new no-replace resume record finalized
and strict-validated the saved audio output without rewriting the original
wrapper failure. Fresh continuation then timed out before pause: target3,253,
complete rows2,731, entry budget116,048ms and15,105reads; frontend remained live.
Cleanup completed. Reader benchmarking measured8.093s overhead; representative
native run48.907s had a one-row bootstrap mismatch and is not an exact
continuation reproduction. A separately identified diagnostic-only frontend
run with the exact profile/prefix and1Hz observer reached target3,253 at74.63s
and3,434rows at80.75s; owned samples were dominated by guest execution, and
all pins/session/cleanup checks passed. It produced no qualification receipt.
These measurements do not establish the historical timeout cause.

The confirmed watcher cost was repeated full-history detachment below target.
The narrow repair validates the same bounded file, inode, every prior byte and
every new complete row on each poll, returns validated count/last sequence
while waiting, and creates one full detached snapshot only at target. It keeps
overshoot visible and isolates row/chip mutation. Real15,105-read target-wait
benchmark15.099s to1.358s with identical complete rows; causal/mutation/negative
controls and full smoke/LB2 pass. No poll, guest schedule, core, VSync or cap
change. See [progress-budget debug record](../../debug/phase09-export-progress-budget.md).
Independent incremental review is clean at
`build/phase09/deferred-row-snapshot-repair-review.md`; parent replay/snapshot checks pass.
Fresh continuation, both SRAM policies and final validators remain required.

At `89f8c782`, compatibility/route/paired audio passed strict actuals. The
flushed owned-log snapshot succeeded; a later frame-step row wait timed out
while the frontend remained alive. Its exact target and entry budget were not
retained. Exporter timestamps span about120s, supporting inherited overall
deadline exhaustion as a candidate, not establishing a two-second lost step.
Pinned source and asynchronous model contradict the naive normal-path lost-key
edge hypothesis. The audit independently confirmed that sparse V gaps could
falsely certify pause. Current process-local pauses now require two distinct
PAUSED query polls and unchanged complete owned-audio snapshots. An exporter-
local reader rechecks file identity and all previous bytes while avoiding
repeated numeric parsing: retained-log benchmark11.486s to0.567s with identical
rows; this is an offline measurement, not frontend performance acceptance.
New private diagnostics retain last valid target/count/sequence, entry budget
and read count without a post-deadline read. Exact row/mask/capture/sentinel,
corruption/replacement/partial/overshoot and privacy guards remain intact.
Full smoke/LB2 and source-faithful async exporter/suffix/seed models pass. See
[frame-wait debug record](../../debug/phase09-frameadvance-edge.md). Historical
timeout cause remains unproven; fresh actual state/SRAM proof is still next.
Independent incremental review is clean at
`build/phase09/acknowledged-pause-repair-review.md`; parent replay/snapshot checks pass.

At `f97e1061`, compatibility/route/paired audio passed strict actuals. Fresh
continuation again held special pause; its new private diagnostic positively
identified an incomplete core audio row (55 pending bytes, three numeric
fields), so the conservative reader correctly blocked. Pinned RetroArch
`69a4f` logger source establishes that its macOS stdout mirror does not flush
per message, while its owned log does. This continuation path redirects output
directly rather than using the nonblocking pump. The repair binds eight exact
audio snapshot/wait sites in seed/exporter/importer to the same owned log as
the MVS collector; command replies stay on process output. No additional guest
step, input/capture/sentinel change, parser weakening, cap or native change.
Real exporter/parser/save/sentinel/importer-suffix, seed, buffered-file and
eight independent source-binding mutation controls plus full smoke/LB2 pass.
See [core audio flush debug record](../../debug/phase09-core-audio-flush.md).
Independent incremental review is clean at
`build/phase09/core-audio-flush-repair-review.md`; parent combined recheck passes.
Historical pause-time owned row count is unavailable; fresh actual state and
both SRAM-policy proof remain required. Every failed actual stays unchanged.

At `7712c408`, compatibility/route/paired audio passed strict actuals. The
exporter held special FRAMEADVANCE pause, then its exact-baseline audio snapshot
timed out waiting for a final log newline. No state save/import or SRAM policy
ran. The historical pending tail bytes were not captured, so its type remains
unknown. A conservative reader repair accepts validated completed rows only
when a pending tail has pinned frontend subsystem framing, positively distinct
from core/audio logging. Ambiguous or incomplete audio rows still wait and
cannot establish counts. The real exporter/real-parser lifecycle, seed, active
count and suffix controls cover the remaining consumers; baseline RED, fixed
GREEN, incomplete-row negatives and unsafe-acceptance mutation are recorded in
[paused-tail debug record](../../debug/phase09-paused-log-tail.md). Full smoke/LB2
pass. Future timeouts retain bounded tail evidence privately, with a public
receipt privacy regression. Fresh actual proof remains necessary; an ambiguous
tail can still correctly block and will then have diagnostic evidence.
Independent incremental review is clean at
`build/phase09/paused-log-tail-repair-review.md`; parent combined recheck passes.

At `906cc1a2`, compatibility/route/paired audio again passed strict actuals.
Continuation cleared the observation cap and reached manual frame advancement,
then the owned frontend exited at guest sequence3,296 before capture3,433.
The localized playback-completion line does not prove causal replay EOF:
the pinned frontend emits it during unconditional teardown. Its source shows
ordinary pause redraws cached video against `--max-frames` without advancing
guest/BSV time; frame-advance pause polls/sleeps without those redraws. The
retained actual lacks the final display-frame counter, so attributing its exit
to that budget remains an inference. The offline lifecycle regression drives
the real exporter/waiters/atomic save-and-halt helper against that source-derived
model: delayed baseline fails, repaired initial FRAMEADVANCE passes, and deleting
final pause recovery fails. Initial step accounting is explicit; full smoke/LB2
pass. See [lifetime debug record](../../debug/phase09-replay-lifetime.md).
Independent incremental review is clean at
`build/phase09/replay-lifetime-repair-review.md`; parent combined recheck passes.
The next actual still must establish exact state save/import and both SRAM
policies. Original inputs, capture/sentinel, VSync and every cap remain fixed.

The next source-bound run at `01c61b47` passed compatibility, route and paired
audio with strict validation, then reached the pause collector. It failed
closed on the core's explicit observation exhaustion marker: the exporter
inherited full-prefix dense L3 video requests and filled the unchanged
1,024-record budget. No state save/import or SRAM mode ran. The reviewed row
waiter repair remains intact. The new minimal exporter schedule requests dense
video only at exact capture and fail sentinel, retaining every two-port game
input and complete independent per-frame audio. Real transaction/writer
regressions cover long-prefix/budget/capture boundaries and both SRAM callers;
baseline RED and fixed GREEN plus root smoke/LB2 passes are recorded in
[budget debug record](../../debug/phase09-observation-budget.md).
Independent two-file review is clean at
`build/phase09/observation-budget-repair-review.md`; parent focused recheck passes.
Other directly affected importer/seed replays are short and fit the same cap.
Fresh actual proof remains required; no core/log/frame/time cap is increased.

At frozen `06104553`, fresh input compatibility, route and paired audio passed
their actual runs and strict validators. Fresh continuation failed before state
export: the target-row waiter could withhold completed rows behind a partial
later log append, delaying PAUSE until finite replay EOF. The exact historical
interleaving was not captured; a deterministic regression reproduced this
mechanism and failed again on runtime-only revert. The minimal waiter repair
returns validated complete rows while preserving visible overshoot, strict
malformed-row rejection, exit guards and deadlines. It changes no replay input,
capture boundary, VSync policy, frame/time cap or native core. Focused and full
offline smoke/LB2 suites passed; independent two-file review is clean.
See [debug record](../../debug/phase09-replay-pause-eof.md) and
`build/phase09/replay-pause-repair-review.md`. Failed actual root is
`build/phase09/continuation-policies-e45b5257d0a54019aefdfe2b8f802741/`;
`current_task03_run.txt` was stale and must not identify the new attempt.
Fresh source bindings/witness/manifests and source-bound actuals are next.
No state import or SRAM policy ran; Plan09-05/FRONT-04/Phase09 remain incomplete.

Phase 08's current nonstale goal report is committed at `11e4bf7d`: 41/42
must-haves verified, DOC-04 repaired, only Phase 08 DEL-07 qualifying publication
and anonymous download proof unmet. It is a separate shipping obligation;
Phase 10 owns DEL-08 and cannot retroactively satisfy it. No new implementation
gap plan, publication, requirement promotion or phase completion is performed.
The report's generic runtime route suggests `plan-phase --gaps`; follow the
project's explicit shipping boundary instead for this non-code obligation.

The roadmap now records the concrete independence needed to continue approved
Phase 09 Plan 09-05 while Phase 08 publication remains open. Its existing local
ZIP loader and preserved pins are usable without a published player archive.
Installed Phase 09 init finds only Plan 09-05 incomplete/runnable; use_worktrees
is false and the existing branch is retained. Phase 10's real prerequisites
remain unsatisfied; backlog 999.1 is excluded.

Before native tests: confirm unlocked/on-console and no owned frontend, preserve
any overwritten isolated state witness, refresh only `sdk_state_process` and
check its tiny diagnostic metadata against frozen HEAD/source content/Debug/
NONE. Do not repeat unchanged CTests after administrative-only commits. Strict-
load fresh no-replace route/audio/compatibility roots and update the overlay
pointer explicitly; preserve all prior failed roots. Exact ordinary/observed
core, media, config, BSV and per-mode bounds stay fixed. Phase 09 VSync stays on.
Run the original ordered compatibility/route/matched-audio/continuation/policies
modes with strict validation at every stage, ending with all five no-launch
validators. No foreground fallback, OS input, permission change or larger cap.

Root/assigned executor continues this already authorized local work; no user
action is needed now. All source/report commits precede acquisition, and HEAD
must remain fixed through actual modes. On an in-scope failure, preserve it and
diagnose the earliest cause before a justified repair/retest. Keep Phase 08's
exact `3eea675d` qualified artifacts unchanged; do not rebuild them to restamp
administrative HEAD or relabel a failed receipt. Separate shipping stays held.


### Active autonomous resumption — 2026-11-11

**Latest gate follow-up:** the first fresh goal report confirmed the runtime
proof and found DOC-04 stale/misdirected public guidance plus absent DEL-07
publication. Its broad pass was interrupted after about 40 minutes; its already
written schema-valid report and accepted `gaps_found` owner status are preserved
in ignored `build/phase08-06/goal-verification-before-docs.*`. Its proposal to
defer DEL-07 to Phase 10 is rejected: DEL-07 remains Phase 08's separate shipping
obligation; Phase 10 owns DEL-08. No ownership or scope change was approved.

README, first-play, media and release guides now lead with the qualified local
MSX opening and keep LB2/publication limitations explicit. Independent four-doc
review is clean. Source/layout/control/firmware negative controls pass; the full
docs/rights gate passes in 25.141 seconds after exact provenance refresh through
`b099c462`. Record: `build/phase08-06/player-docs-ba62058f0d8f4fb28e60f1a76aad1373/`.
The original stale-fingerprint failure is preserved. Runtime/harness bytes and
the qualified `3eea675d` artifacts are unchanged; no campaign is repeated.
A bounded verifier recheck will cover only DOC-04 and the publication ownership
correction, then refresh the current fingerprint. No source edit, new gap plan
or human UAT is needed for this documentation repair.


**Latest active run:** the reviewed sampler fix is committed at `d430cb90`,
with nested/outer provenance through `3eea675d`. At that settled source the
isolated witness build, exact public diagnostic metadata, witness CTest and
docs/rights checks pass:
`build/phase09/post-repair-readiness-aa01ec76012d44aeb6681c1d2e63e9a3/`.
The previous observation artifact is preserved and the current build/readback/
pin passes in `build/phase08-06/observation-build-b0bece1dd56345138e186e9d1370830f/`.

The fresh repaired-source background audio probe passes in 97.809 seconds,
with actual sampled memory measured (295 samples, no sampler failure), unchanged
source and all owned frontends closed:
`build/phase08-06/audio-reachability-1a1e4b2f248d42c0bd4aa0046d023e6a/`;
raw trace `local/qualification/phase06/run-d1f898e459c04d65be368bc9b8cccf6c/frontend-audio-trace.json`.
Exact Phase 09 pins still pass, most recently
`build/phase09/immutable-pin-check-a4a19b0f72bd447ba313f87d4435f8f5.json`;
the desktop is still unlocked/on console.

Fresh full cold acquisition at `3eea675d` completes in 1,359.431 seconds:
`build/phase08-06/full-campaign-ab9299789c584d7c88d1a6dbb5d15f67/`.
All ten visual cases and four audio roles pass; all fourteen owned child memory
records are measured without failure. Raw report:
`local/qualification/phase06/run-56b6c0f476764099b0e5502fd78f53ce/frontend-report.json`.
Strict saved-scene validation passes. Approved recovery-only notification,
valid retry and save/input sentinels pass, with complete process cleanup:
`build/phase08-06/recovery-continuation-1ee66c3de6a34d1b91c58e30b1fdd813/`
(total 31.578 seconds; foreground remains limited to its notification interval).
The complete final receipt is
`local/qualification/phase08-zip-3c86a36a3c1745db8c0a089fc4c5d5c9.json`;
its exact no-launch strict validator passes in
`build/phase08-06/retained-validation-93d2ba591eae4ade878a66780932128b/`.
Final pin postflight passes in
`build/phase09/immutable-pin-check-cc1387be6bbf43c4a316f7cf720087c3.json`.
All fifteen execution-metadata checks pass in
`build/phase08-06/aggregation-check-22d461b6978a43739ab7737dd15b7bea/`.
No task frontend remains running.

The installed phase gates are now active in order: Nyquist coverage, security,
code review/disposition, fresh goal verification and UAT routing. The validation
refresh separates complete automated test coverage from still-Pending DEL-07
live publication/download acceptance. It promotes no requirement or phase.
All six Phase 08 requirements remain Pending at execution aggregation.

Fresh Phase 09 no-replace manifests strictly load and their pointer is updated;
preparation only, no new actual Phase 09 mode has run. Record:
`build/phase09/fresh-overlay-126719796e6f4dfcb741d482c3835497.json`.
After Phase 08 report commits settle, refresh the isolated state witness's HEAD
metadata (no duplicate CTest needed for administrative-only changes), confirm
its tiny diagnostic export/source content/configuration, then allocate/recheck
manifests before actual modes. Keep HEAD fixed across those modes. The five
ordered raw validators and both SRAM policies remain mandatory.

Root continues; no user action is needed for these authorized local gates.
Publication retains its distinct shipping boundary. Keep this checkout and all
ignored private pins/raw proofs. The old `ed85a65a` failure remains unchanged.

#### Earlier resumption at `ed85a65a` — retained evidence and authority

The owner re-invoked `$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`.
The existing read-only Swift session diagnostic now reports session available,
on console and unlocked; the relevant frontend/process set was empty before
launch. This supersedes the locked-environment hold below for background tests.
The original per-invocation limits, pins, inputs and criteria remain unchanged.

The fresh background-only audio reachability probe passes in 93.771 seconds,
with source unchanged and all owned frontends closed:
`build/phase08-06/audio-reachability-ce10bd57e4054c9a8ca1ca6468c05fd8/`.
Its stdout records actual frontend audio, private identity bound, audio pass.
Audio-only mode produces no complete Phase 08 outer receipt and does not
establish full scene/recovery acceptance. Two earlier new attempts stopped at
build preparation before launch; preserve
`audio-reachability-99411de0818642f38805ebcf694650ec/` and
`audio-reachability-6a15d75de633453093536066a7e6e1d6/` under the same build
parent. Direct observation-profile configure/build checks then passed using
the established Homebrew Python/CMake toolchain; no runtime source changed.

Immediately before the full campaign, the exact Phase 09 immutable-pin
preflight passed (`build/phase08-06/resume-pin-preflight-20261111.json`).
Current cold acquisition finished at source `ed85a65a` in 1,324.878 seconds under
`build/phase08-06/full-campaign-a48d09bead904ab7b6fdab8c4875b36c/`.
All ten cold visual cases and four audio roles complete with all scene/sound
predicates passing; cleanup leaves no owned frontend. Strict saved-scene
validation passes. The new raw report is
`local/qualification/phase06/run-f67a0af692ee4b1d973bf2c030cf2531/frontend-report.json`;
outer scene receipt is
`local/qualification/phase08-zip-dfa040b9e06f446eb3515341d080a0a8.json`.
Postflight exact Phase 09 immutable-pin check passes:
`build/phase08-06/resume-pin-postflight-0bba7d8e0f2d4908a686b283dcf850b1.json`.
The current frontend-report pointer now names this strictly validated raw run.
Do not reuse the historical pointer or relabel old evidence.

The owner answered **yes** to the specific final error-message foreground
check for **up to 12 seconds once the background campaign finishes**. That
approval is recorded here so it need not be requested again. It applies only
to the existing strictly validated recovery-only notification route, after
the full current raw scene/audio report passes identity and evidence checks.
All bulk acquisition remains background-only. The approved recovery-only check
then ran in 11.161 seconds with actual notification, valid retry and unchanged
save/input sentinels all passing, followed by complete owned-process cleanup.
Records: `build/phase08-06/recovery-continuation-a2d0a30f8ecd43f2af96c3ee4cc93b8d/`;
receipt `local/qualification/phase08-zip-ea9f3d07e9c34bb5bda3998a92c177e7.json`.

**Current blocker:** the exact final retained-receipt validator fails because
the outer status is still `incomplete`: sampled memory remains unknown.
Raw inspection finds 13 measured RSS records and one
`unavailable / invalid_owned_process_readback` record, with substantial prior
samples. The aggregate's zero sample count is its fail-closed summary, not a
statement that all samplers collected zero samples. Scene, sound, identities
and recovery cannot substitute for this missing memory acceptance. Preserve
the failed validation and both incomplete outer receipts unchanged.

The isolated debugger reproduced a same-start RSS-zero/exit-notification race
with a tiny owned child (one of 120 trials). Historical campaign timing remains
unknown. A narrow sampler repair now waits at most 50 ms for positively
confirmed same-child exit; zero is never counted, and live/late/changed-start/
no-prior-measurement controls still fail. Both driving regressions fail against
the original class and pass repaired. The exact final smoke suite and LB2
contract suite pass; independent focused review finds no confirmed defect.
See [the debug record](../../debug/phase08-owned-rss-exit-race.md) and ignored
`build/phase08-06/rss-sampler-diagnosis.md`, `rss-repair-review.md` and final
regression logs. Repaired real-child probes report no failure but did not
exercise an extended grace wait, so do not claim actual race-window acceptance.
The strict original final-validator failure is preserved in
`build/phase08-06/retained-validation-failure-e6d2df6eeab3483385a0efb70d043a1d/`.

Root is integrating the reviewed repair and its nested/outer source provenance.
No task frontend remains running. Keep the reviewed source fixed before a
fresh narrow actual check and new cold campaign. The old raw report/outer
receipts remain incomplete and must not be relabeled or rebound to repaired
source. No criterion, guest schedule, normal player config or resource cap changed.

Root continues the authorized autonomous run; no user action is currently
needed. Phase 08 and 09 acceptance and Phase 10 remain incomplete. The dated
hold and failed attempts below remain historical evidence.

### Previous locked-session handoff — superseded by the active resumption above

Phase (historical): 10
Current Plan: Not started
Total Plans in Phase: 3
Status: v0.3 milestone complete

The bounded live audio-log repair is committed at `ff58eeff`; nested and outer source provenance is complete through `38f49e27`. Live snapshots wait for newline completion, reject expired/dead-child retries and retain strict final-file parsing. The full smoke suite passes (333 tests, one existing skip), the LB2 contract suite passes, independent code review is clean, and focused security recheck is secured. See ignored `build/phase09/live-tail-review.md` and `live-tail-security.md`, including the repaired deadline finding.

Current public checks pass at that source: the full frontend lane in 413.238 seconds (all 15 CTests, registration/export gates and workflow controls), the six required isolated Phase 09 state/retention/rejection/isolation checks in 52.731 seconds, and the docs/rights gate in 23.684 seconds. Exact reports: `build/phase08-06/public-frontend-e7ed3b01e0f146dfa68845cd5c623f01/result.json`, `build/phase09/affected-21fd6736351c4cbf8898efe8bc0c018f/`, and `build/phase09/docs-rights-a748511b82f74e90938e3e31ecfea181/`. The current Release observation core readback/content-addressed pin and immediate before/after Phase 09 immutable-pin checks pass: `build/phase08-06/observation-build-5f0f4772fb314aeba1ace0335c28b876/paired-pin-check.json`.

Phase 09's fresh input/state compatibility and fixed route pass, but its paired audio run fails because the omission child stops during neutral readiness and reaches its original deadline. Finalize, fresh continuation and policies did not run. Records: `build/phase09/route-audio-d53c93fb99904a1db60447a193a59003/`. Two diagnostic-only omission runs then stop near startup before any input command; both time out at 180 seconds and clean all owned frontends. The second retains an owned-process sample showing the main thread waiting in AppKit. Pinned Cocoa code runs the core from a before-waiting observer, making a host wakeup constraint plausible; no VSync causality or core deadlock is established. CoreGraphics confirms session available/on console/screen locked. Read-only diagnosis and exact roots are in [the Phase 09 checkpoint](phases/09-last-blade-2-and-safe-progress/09-05-CHECKPOINT.md); use `session-correct-key.json` rather than its superseded literal-key diagnostic.

One original Phase 08 audio-only reachability probe using the already approved VSync-off profile also fails at its original 120-second child limit (`sampled video observation timed out`), returning in 124.371 seconds with all owned frontends closed. No full scenario or requirement passes. Records: `build/phase08-06/audio-reachability-38f9b9c401b54f1f9bdb8ae4509890fb/`; receipt `local/qualification/phase08-zip-f0eac428b8f34a7e8937b83d678c243f.json`; raw trace `local/qualification/phase06/run-2be26d3877364ea79fde21a4a536eb25/frontend-audio-trace.json`. No longer native campaign follows in the unchanged locked environment. No focus, OS setting, permission, frozen input, guest timing or resource limit changed.

All six Phase 08 requirements remain Pending for installed phase verification; DEL-07 retains its separate publication gate. FRONT-04 and Phase 09 remain incomplete. The earlier e11 Phase 08 scene/audio pass remains historical after the shared collector change; do not reuse raw report 95ddaea1 as current evidence or run recovery directly against its stale pointer. Phase 09 settings at `build/phase09/current_overlay.txt` likewise identify a preserved failed attempt. The public build can change bound importer bytes: revalidate exact identities before any reuse, allocate fresh outputs for invalidated proofs, and never relabel old receipts.

Next actor: the owner unlocks the Mac when convenient and answers the existing availability question. Root is waiting for that environment change. No additional approval is needed for the already authorized background tests or approved VSync-off policy. Only the genuine visible-error check may use its separately explained, bounded 12-second foreground interval; do not activate while locked or before the availability reply.

Resume command: `$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`. After a read-only session/owned-process check establishes the relevant environment change, run a narrow background reachability check, then reacquire invalidated Phase 08 scene/audio evidence on settled identities and strictly validate it. Run recovery/visibility only from that current report when timing is available, then the exact retained validator. Refresh Phase 09 modes in dependency order (input compatibility → route → matched audio → continuation → both policies), followed by the exact five no-launch validators and installed phase gates. Preserve failed results. Do not infer phase acceptance from the completed historical summaries or public-only checks.

Context can be cleared: these instructions and the linked phase notes own the handoff. Keep this checkout and ignored `build/phase08-06/`, `build/phase09/` and `local/qualification/` evidence; a fresh clone lacks private pins and raw proofs. Original unrelated dirt remains the deleted root HANDOFF, the preparation note edit and the three pre-existing untracked notes; do not stage or revert them.

Autonomous queue: only approved current-milestone Phases 08, 09 and 10. The manager also projects 999.1, but it is explicit future BACKLOG outside v0.3; do not execute the YM2610 rewrite or treat it as a current closeout prerequisite. Phase 10 remains dependent on both current phases; shipping/publication retain their separate gates.

Progress: [████░░░░░░] 40%

## Performance Metrics

Current milestone: 20 plans are allocated across Phases 08 and 09. Phase 08 Plans 01–15, including completed Plan 06, have execution summaries; Phase 08 requirements remain Pending until phase-level gates. Phase 09 has five plans, four complete (09-03 offline only; 09-04 docs/validator only); Phase 10 stays blocked by Phases 08 and 09 and its planning remains TBD.
Plan 08-10 took at least 16 minutes from its first task commit through final verification; earlier preparation was not timed. Broader velocity is not established. Phase 09 estimates remain low-confidence and Phase 10 has no plan count yet; plan allocations are not measured velocity.
Historical metrics and accepted evidence remain in the v0.1/v0.2 archives.
**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 08 P01 | 19min | 3 tasks | 10 files |
| Phase 08 P02 | 90min+ (first recorded task commit to closeout; exact start timer unavailable) | 2 tasks | 10 files |
| Phase 08 P03 | 36min+ | 2 tasks | 8 files |
| Phase 08 P04 | 21min | 2 tasks | 6 files |
| Phase 08 P05 | 19m | 2 tasks | 11 files |
| Phase 08 P06 | 67min + resumed continuation (full acquisition 1,261.133s; recovery 17.792s) | 2/2 tasks complete; Phase 08 requirements remain Pending | 13 files |
| Phase 08 P07 | 16min | 2 tasks | 10 files |
| Phase 08 P08 | 63min | 3 tasks | 15 files |
| Phase 08 P10 | 16min+ | 2 tasks | 4 files |
| Phase 08 P09 | 30min | 3 tasks | 4 files |
| Phase 08 P11 | 14m | 2 tasks | 8 files |
| Phase 08 P12 | 12m | 2 tasks | 5 files |
| Phase 08 P13 | 1h+ | 2 tasks | 7 files |
| Phase 08 P14 | 6m30s | 3 tasks | 7 files |
| Phase 08 P15 | 14m | 2 tasks | 3 files |
| Phase 08 P16 | 7m | 3 tasks | 5 files |
| Phase 09 P01 | multi-session, about 23h15m elapsed from first task commit; active time unmeasured | 3 tasks | 34 files |
| Phase 09 P02 | 30m | 3 tasks | 14 files |
| Phase 09 P04 | 395min | 2 tasks | 22 files |
| Phase 09 P06 | 75m | 3 tasks | 5 files |
| Phase 10 P01 | 40 | 3 tasks | 9 files |
| Phase 10 P02 | 19m | 3 tasks | 6 files |
| Phase 10 P03 | 14m | 3 tasks | 10 files |
| Phase 11 P01 | 6min | 3 tasks | 1 files |
| Phase 12 P01 | ~10min | 3 tasks | 8 files |
| Phase 12 P02 | ~35min | 3 tasks | 5 files |
| Phase 13 P01 | ~30min | 3 tasks | 8 files |
| Phase 13 P02 | ~15min | 2 tasks | 3 files |
| Phase 13 P03 | ~25min | 2 tasks | 4 files |
| Phase 13 P04 | ~8min | 3 tasks | 0 files |
| Phase 14 P01 | ~12min | 3 tasks | 11 files |
| Phase 14 P02 | 14min | 2 tasks | 11 files |
| Phase 14 P03 | 4min | 3 tasks | 0 files |
| Phase 14 P04 | 5min | 3 tasks | 3 files |
| Phase 15 P01 | ~45min | 3 tasks | 12 files |
| Phase 15 P02 | ~44min | 3 tasks | 4 files |
| Phase 15 P03 | ~46min | 3 tasks | 0 files |

## Accepted Baseline Evidence and Limits

[Closeout](milestones/v0.2-CLOSEOUT.md), [audit](milestones/v0.2-MILESTONE-AUDIT.md), [requirements](milestones/v0.2-REQUIREMENTS.md), [archive index](milestones/README.md) and [pre-closeout state](milestones/v0.2-STATE.md) preserve scope, dispositions, failures and source identities. The [manifest](milestones/v0.2-ARCHIVE-MANIFEST.json) records moved-file hashes and the three files changed only by approved acknowledgment writers.

Public package v0.2.3 remains bound to `d030ad1125610fb80ed829bdb3157e589289b53b`. The local planning tag v0.2 identifies archival only. It does not publish private local history, rebuild or qualify current HEAD as that package. No tag push or release occurs in this initialization step. Future useful releases follow the existing authorized shipping/publication workflow. Native exchange remains one Darwin arm64 compiler pair; host persistence is the tested local Darwin/APFS process protocol; frontend behavior is pinned RetroArch 1.22.2 macOS arm64. Physical power loss, broad hardware/game/platform behavior and performance remain unqualified. Unknown original-silicon saved PC and the historical v0.1 overrides remain unknown/explicit.

## Accumulated Baseline Context

Full decisions and resolved blockers are retained in the [pre-closeout state](milestones/v0.2-STATE.md) and unchanged phase evidence. Do not reopen settled checks without affected source/input/environment/criteria changes or a concrete regression. Guest snapshots rewind SRAM; native ACK ownership does not. Native ordered persistence and frontend raw SAVE_RAM have separate contracts. No new runtime defect or required human evidence blocks this completed bounded milestone.

## Retained Deferred Items

Phase 07 WR-01: pre-existing `validate_case_record` boolean-as-integer scalar validation, deferred with source-base proof in `07-REVIEW-DISPOSITION.md`. Completion-tool warnings misread verification command strings as file paths; all referenced files exist, as recorded in `07-COMPLETION-NOTES.md`.

User accepted all six milestone-audit dispositions on 2026-10-25; original findings are preserved. Zero scanner acknowledgment markers were needed. [Detailed dispositions](milestones/v0.1-CLOSEOUT.md#debt-disposition).

| Category | Item | Status | Deferred At | Milestone |
|----------|------|--------|-------------|-----------|
| uat_gaps | 05/05-UAT-RECONCILIATION.md | unknown | 2026-10-30 | v0.2 |
| deferred_items | 05/deferred-items.md: Deferred Items  - 2026-10-26: CMake configure emits the pre-existing nonfatal warning `planning_security_register_consistency not registered: .planning/workstreams/first-playable-game does not exist`. This is outside Plan 05-01's scope and was left unchanged.  - 2026-10-27 verification: The standalone release-wide `python3 tools/public_content.py --json build/phase05-verification-public-content.json` exits 2 with `rights-path-set`: `docs/rights-inventory.md` has not yet admitted eleven Phase 05 source paths (public_save_guest.c and the ten save harness/test files). No inventoried path is absent. The current phase-specific `tests/fixture/rights-manifest.json` closure passes 139 rights assertions and binds all 20 implementation/assertion inputs. Reconcile the release-wide source inventory in **Phase 07 / DEL-06**, before publication of the new source/package; this is not a public-content pass or a rights waiver. Preserve the failed local JSON. No publication occurs in this verification step. A limited scan of the six new/edited verification-planning files reports zero content findings, without claiming repository-wide or history coverage. | acknowledged | 2026-10-30 | v0.2 |
| deferred_items | 07/deferred-items.md: Broad save-doc provenance reconciliation  - **Found during:** Phase 07 Plan 05, Task 07-05-02. - **Observation:** `tools/verify_sdk.py::_portable_save_docs_counts()` stops in `verify_save_fixture_rights()` because the Phase 06 rights manifest's immutable source fingerprints do not match current first-party files. The required Phase 07-05 CMake test registration makes the manifest's `CMakeLists.txt` row stale; temporarily rebinding that row exposed an already-stale `include/glueyneo/glueyneo.h` fingerprint as the next mismatch. - **Handling:** Kept the broad validator failure visible and left the cross-phase rights manifest unchanged. The focused `check_save_contract_docs()` owner check and frontend documentation check pass for this plan. Reconcile the full first-party rights inventory before the 07-07 publication checks; do not treat this as a new package, state, or host-support result. - **Resolution (2026-10-28):** Refreshed current first-party fingerprints and source revisions without exemptions. The exact deferred command, `python3 tools/verify_sdk.py --suite save`, passed at source `dea230a6`: 7/7 save CTests, 2,182 assertions, 881 contract assertions, and 19 regenerated Darwin documentation observations with 1,308 assertions. Its observed current save source identity is `004106918669b66db881d97bc86c1823556e1e02c4e535d4f3160013ddcf7976`. The prior accepted `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd` identity remains in Phase 05 validation, review, summary, and evidence records; it is not relabeled as current. **Active status: resolved.** | acknowledged | 2026-10-30 | v0.2 |
| deferred_items | 07/deferred-items.md: Source archive rights-path inventory  - **Found during:** Phase 07 Plan 06, Task 07-06-01. - **Observation:** The extracted source archive built offline; the documented static/shared example routes passed 28 commands, 12 result records, and 143 assertions; the packaged SDK closure, relocated consumers, and SDK archive content scan passed. The source archive content scan fails with `rights-path-set`: `release archive contains unknown or missing fixture/dependency paths`. - **Handling:** Kept `public_content.scan_archive()` fail-closed and did not edit or synthesize rights records. The source-package inventory reconciliation belongs to 07-07; public publication remains blocked until that plan provides affirmative current-source rights closure. - **Resolution (2026-10-28):** Recomputed the full current candidate set as 114 paths and added the 19 absent first-party rows with exact current digests, ancestor source revisions, affirmative MIT records, and `LICENSE` notice. The final rerun `python3 tests/consumers/test_release_consumer.py` passed 22/22, including source archive and SDK archive content checks; `tests/workflow/test_public_content.py` passed 27/27, and `python3 tools/verify_playable.py --check-docs` passed. The 07-06 failure remains preserved above and in its SUMMARY. **Active status: resolved for this source identity.** | acknowledged | 2026-10-30 | v0.2 |
| deferred_items | 07/deferred-items.md: Final sanitized source and history refresh  - **Found during:** Phase 07 Plan 07, Task 07-07-01. - **Observation:** `python3 tools/verify_sdk.py --suite public-content` and a direct `tools/public_content.py --history-revision HEAD` scan both failed closed with `history-total-limit`: reachable local history exceeds the scanner's 512 MiB aggregate-byte bound. Neither report found a content finding before the bound was reached. Local refs and the limit remain unchanged. - **Handling:** The current source tree and actual source/SDK archive scans pass. 07-08 must scan the exact isolated sanitized intended-publication revision, supplied logs, and final source/SDK archives after its last source edits, recording the revision and denominators. Do not expand scanner bounds, prune local refs, or publish private local history. **Historical status: pending 07-08 at discovery.**  - **Resolution (2026-10-30 reconciliation):** Executed 07-08 and the immutable `07-DELIVERY-RECEIPT.json` bind the selected sanitized public source `d030ad1125610fb80ed829bdb3157e589289b53b`, public-ref scan and source/SDK archives. UAT rows 19/20 plus resolved G-07-2 distinguish current local rights closure from immutable publication. The local all-ref history-limit failure remains retained and is not relabeled as passed. **Active status: resolved for the recorded intended-publication identity.** No repeat full-history campaign. | acknowledged | 2026-10-30 | v0.2 |
| milestone_audit | AUD-01 frozen trace prose | Deferred; existing correction retained | 2026-10-25 | v0.1 |
| milestone_audit | AUD-02 null evidence rows | Reconciled by Phase 07 / EVID-06 | 2026-10-25 | v0.1 |
| milestone_audit | AUD-03 sanitizer static-package linkage | Reconciled by Phase 07 / BUILD-05 | 2026-10-25 | v0.1 |
| milestone_audit | AUD-04 runner labels | Reconciled by Phase 07 / DEL-06 receipt evidence | 2026-10-25 | v0.1 |
| milestone_audit | AUD-05 summary metadata | Reconciled; historical omission retained | 2026-10-25 | v0.1 |
| milestone_audit | AUD-06 stale phase/source identities | Explicit archival override | 2026-10-25 | v0.1 |


## Historical Handoff — v0.3 Initialization (superseded for routing)

Completed command: `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha`.

The owner approved ordinary ZIP/BIOS loading for personal RetroArch gaming as
priority, then Playstead. Last Blade 2 is the explicit second commercial target;
Metal Slug X is the accepted baseline. Do not silently replace the selected new
title or gate first useful play on a collection workbench or complete library.

The installed `state.milestone-switch` started **v0.3 — Ordinary ZIP play and
Playstead readiness**, resetting frontmatter and current position together.
Outgoing version was read as v0.2 before the switch; scoped `phases.clear` with
that archive version cleared zero directories. v0.2 remains complete and
archived; final completed phase/plan was 07 / 07-09. Three v0.3 roadmap phases
are now approved (08–10); no phase directories, plans or implementation exist.
Shared PROJECT.md was excluded from milestone writes by the installed manifest;
its Evolution section already exists. Use this workstream for current scope.

[REQUIREMENTS.md](REQUIREMENTS.md) contains 12 user-approved, unchecked
requirements, confirmed 2026-10-30 and saved at local commit `054d9a27`.
[ROADMAP.md](ROADMAP.md) was approved on 2026-10-30 and allocates
all 12 requirements exactly once: Phase 08 ZIP/BIOS first play (6), Phase 09
Last Blade 2 and safe progress (4), Phase 10 downloaded-player proof and
Playstead provider handoff (2). No phase is approved as complete or started.
Phase 08 includes real MSX ZIP/BIOS play, useful matched artifacts/metadata,
first-play docs and an early qualifying release at a separately invoked
shipping boundary. Phase 09 owns the final both-games layout requirement;
Phase 10's full delivered-byte evidence cannot postpone first useful gaming.
Preserve earlier contracts as later phases extend them; final ownership does
not duplicate requirement allocation. [PRODUCT-ROADMAP.md](PRODUCT-ROADMAP.md) owns rolling horizons,
preferred follow-on, alternatives and promotion triggers. Three focused
upstream reports own design evidence:

- [ZIP/profile discovery](../../preparation/2026-10-30-zip-profile-discovery.md)
- [Delivery/Playstead discovery](../../preparation/2026-10-30-player-delivery-host-discovery.md)
- [Independent gaming-scope review](../../preparation/2026-10-30-gaming-scope-review.md)

The earlier Muhtari research, original proposal, fresh release/core download
check and feedback are source provenance. The user has since supplied a media
folder and selected gaming-first scope; earlier absent-folder/unselected-scope
statements must not be used as current routing. The
[methodology](../../METHODOLOGY.md#player-feedback-sibling-lessons-and-rolling-direction)
retains the user's plain feedback, early delivery and rolling-roadmap preferences.

## Current Prerequisites and Unknowns

The accepted Phase 06 baseline pair contains the pinned main BIOS, SM1, and
zoom roles; it remains the only source for this ZIP attempt. No additional
firmware or media is needed. Input manifest, frozen frontend evidence, Phase 07
sound binding, current importer, and the rebuilt observation-enabled core all
passed preflight.

The pre-resume actual ZIP attempt reached RetroArch, then timed out waiting for
sampled video after foreground ownership was lost. It remains potentially
interfered, not a proven native/core fault. Its scene, sound, notification,
retry/sentinel, and actual memory outcomes remain unknown; its receipt and
interruption log are preserved.

The user explicitly resumed GUIHOLD. The earlier attempt stopped before
audio/video acquisition because macOS denied keyboard posting; its ignored
receipt records `frontend_input_authority_unavailable`. Enabling `Python.app`
did not authorize the assistant shell process, so that entry is off again.
The user then ran the guarded script in Terminal; its no-input event-access
preflight passed. The runner stopped before frontend launch with
`active_scene_frontend_build_failed` because the observation-enabled core's
generated CMake/Ninja graph was stale. Its log is retained under
`build/phase08-06/phase08-zip-terminal-<nonce>.log`; the requested JSON path was
not created before this failure. Reconfigured and rebuilt
`build/local-frontend-observations/glueyneo_libretro.dylib`; the current-core
freshness check now passes. The local launcher now passes its unique report
path to `--phase08-report` as well as the outer report option. The user should
rerun it from Terminal; its guarded preflight will prevent launch if access is
no longer available. The subsequent Terminal attempt passed that preflight, but
the qualifier rejected the uppercase, hyphenated UUID report filename before
launching RetroArch. No JSON receipt was created; the usage error is preserved
in `build/phase08-06/phase08-zip-terminal-E936EC01-64B8-4922-B73C-7F8434969283.log`.
The ignored helper now generates `phase08-zip-<32 lowercase hex>.json`, which
matches the path guard; its shell syntax and a sample path check pass. No actual
scene, sound, notification, retry/sentinel, memory, or Phase 08 requirement
outcome is accepted yet. The next Terminal run passed event preflight and the
report-path guard, then returned `active_scene_frontend_build_failed` again.
The fast freshness probe isolated the cause: the docs commit advanced
`.git/refs/heads/docs/playable-continuation-milestone`, a tracked CMake
configure input, after `build.ninja`; actual target inputs and compiler
depfiles were current. Reconfiguring and rebuilding restored freshness. The
ignored launcher now configures and builds the observation-enabled core before
its event preflight, and appends output to the attempt log. This attempt's JSON
receipt was not created. No actual scene or sound result is accepted.

## Latest Terminal Campaign and Recovery Handoff (2026-10-31)

The user ran one bounded campaign from Terminal. All ten actual ZIP visual
frontend runs and replay transfers completed; scene, composition, movement,
projectile, release, combined input, scroll, sound, and temporal alignment
passed in the ignored Phase06 frontend report. The Phase08 receipt was not
written because the ten detailed child rows were duplicated inside the nested
recovery observation and exceeded the one-megabyte output limit. Notification,
valid retry, sentinel comparison, recovery, and accepted memory measurement
remain unknown. No Phase08 receipt exists for that campaign.

The writer now serializes detailed child rows once and validates ordered ID
links. A recovery-only CLI mode revalidates retained pixels, audio traces,
inputs, importer, core, frontend, configuration, contracts, and the original
run nonce before starting only the recovery stage. It fails closed for
malformed, symlinked, out-of-tree, stale, or identity-changed reports. The
preserved frontend report is not eligible now: its recorded core differs from
the current observation-core build, and no retained copy of the old core is
available. Recovery exits before any frontend launch. Its prepared command
would only write an incomplete refusal, so it cannot complete Task 08-06-02
from this report.

At that point, a new full visual campaign was awaiting a decision because it
would repeat ten completed boots. The user then authorized one campaign to
repair the concrete receipt-size failure and asked for runtime optimization
first; the current pause below records the completed optimization and exact
next action. All six Phase 08 requirements remain Pending, and Plan 06 remains
at one of two tasks complete.

The supplied folder reference and private Last Blade 2 feedback remain only in
ignored `build/player-feedback/2026-10-30-input.json`. Last Blade 2 payload
integrity, exact launched core, frontend rejection and gameplay remain
unverified. No new release was created; publication is separate. Actual
Playstead implementation remains a separately scoped consumer project.

## Next Action and Resume

Plans 08-01 through 08-05 and 08-07 through 08-15 have complete summaries; only
Task 08-06-02 remains. The Phase 08 UAT is saved in
[08-UAT.md](phases/08-zip-and-bios-first-play/08-UAT.md). Its machine gaps are
resolved; actual frontend acceptance and publication remain separate and
incomplete. Do not repeat completed gap plans or create a duplicate plan from
the stale [08-VERIFICATION.md](phases/08-zip-and-bios-first-play/08-VERIFICATION.md).

The preserved report still cannot support recovery because its core identity is
stale. The current runner now has measured native replay-prefix reuse, and the
one repair campaign is ready. See the current pause at the end of this file for
the exact Terminal command and handoff. All six requirements remain Pending,
Phase 08 remains incomplete, and publication stays a later shipping step.

## Historical Session Continuity (Superseded Below)

Plans 08-14 and 08-15 repair G-08-1 and G-08-2. Their focused checks and the
current save, CI-policy and frontend suites passed. This continuation also
passed the RetroArch smoke, MVS qualification, frontend replay, and callback
contract checks. The current UAT preserves the earlier failures and automated
resolutions; the latest visual and sound evidence passes, but no Phase08
receipt exists and recovery is blocked by the changed core identity. No
GitHub Actions run was found for current HEAD. The standing zero-human-first
and CI-efficiency preferences are recorded in [METHODOLOGY.md](../../METHODOLOGY.md).

The phase-goal report is stale relative to the completed gap plans. Do not
repeat the closed machine checks or create another gap plan until a refreshed
goal assessment establishes remaining repository work. The prior GUIHOLD has
been lifted, but the saved frontend report cannot be continued with the current
core identity. At the time of this note, a fresh Terminal-context visual run
awaited the user's decision. The separate shipping check is not started.

Context can be cleared **in this checkout**; both gap summaries, the clean
incremental code review, current state, roadmap, plans, UAT, diagnosis reports,
save/CI-policy/frontend results and execute-stage rights/reconciliation checks
were checked from disk. The
ignored private evidence listed below remains preserved for any later 08-06
resume.
The checked receipt is
`build/phase08-cli-gap-planning/handoff.json`. Retain
`local/qualification/phase08-inputs.json`, Phase 06/07 contracts, their accepted
inputs, the incomplete ZIP receipt, interruption classification, host
preflight records and final gate logs named in execution validation. A fresh
clone or deleting ignored local/build output loses that evidence.

The UAT and STATE handoff was committed as `fc4d06fa`, containing only those
two records. The plain UAT completion writer could update them but could not
stage `.git`; one narrowly scoped `require_escalated` GSD commit succeeded.
This Codex behavior and the efficient first-call route are recorded in
[METHODOLOGY.md](../../METHODOLOGY.md#codex-git-metadata-access). No global
Codex settings were changed. Existing unrelated edits, the HANDOFF deletion
and other untracked notes were left untouched.

Unrelated existing config/preparation edits, root HANDOFF deletion and older
untracked notes remain outside this planning commit. Branch identity is
unchanged; no public push, release or sibling-project edit occurred.

Prior session handoff (superseded by the current execution handoff below):
2026-10-31T20:27:13Z
Stopped at: Phase 08 strategy discussion complete
Resume file: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-CONTEXT.md
Historical next action: user release of GUIHOLD, followed by execute-phase. This was superseded when the user explicitly resumed GUIHOLD and Phase 08 execution continued in the current session. Do not repeat verify-work or plan the already resolved G-08-1/G-08-2 gaps.

## Decisions

- [Phase 08 CLI gap replan]: Preserve the selected two-child same-run design and completed 09-01/02; add production default factory/owned lifecycle as 09-03, with real-main non-GUI regressions and exact downstream registration in 13. Independent review passes; actual acceptance and GUIHOLD remain separate.

- [Phase 08 planning]: Eight plans independently checked; explicit evidence-based completion guard prevents private or unpublished claims from summary-only completion. Exact next command is execute-phase above; preserve separate named boundaries.
- [Phase 08 historical discussion]: Discussion complete: all relevant decisions delegated, researched and independently reviewed; use phases/08-zip-and-bios-first-play/08-CONTEXT.md as the decision contract and 08-DISCUSSION-VALIDATION.md as the checked handoff. Reuse the existing bounded parser/zlib at the host seam, deterministic system-first BIOS, whole-ZIP frontend loading, stable normalized identity, actionable errors, small matched player archive and proportional automated/private actual-frontend evidence. Phase 08 remains incomplete; no plan completed, last executed plan is archived 07-09. ZIP loading is not implemented and missing SM1 still blocks its affected private sound-ready claim. Context can be cleared after saved checks pass; retain ignored private feedback and earlier downloaded core/receipt. Next is $gsd-plan-phase 08 --ws cpu-bus-diagnostic-sdk-alpha; stop before execution/shipping or Phase 09. Context commit title: docs(08): capture phase context; state commit title: docs(state): record phase 08 context session. Earlier initialization routing is historical, not current. Existing unrelated user edits/older checkpoints are outside this work.
- **Execution supersession (2026-10-30):** The historical planning note that SM1 was missing is superseded for the existing MSX baseline: its exact accepted input pair contains the pinned roles. Plan 08-06's actual attempt instead stopped before launch because macOS event posting and process enumeration were unavailable. See [Current Prerequisites and Unknowns](#current-prerequisites-and-unknowns); do not request firmware or retry before the host preflight succeeds.
- **GUIHOLD (2026-10-31, released later that day):** Managed host preflights passed, but the post-fix actual ZIP run timed out after foreground ownership was lost; possible user interaction makes the evidence inconclusive. The owned child was cleaned up and no RetroArch process remained after that attempt. The user explicitly selected GUIHOLD; the hold ended when the user later resumed. See the current prerequisites for the latest Terminal report-path guard failure and corrected helper.
- [Phase 08]: Keep archive parsing and pinned zlib in a private host target; native runtime targets remain independent.
- [Phase 08]: Refuse ZIP data descriptors and validate full structure before selected-member policy; half-open touching extents remain valid.
- [Phase 08]: Plan coverage does not complete Phase 08 requirements; shipping evidence remains a separate operation.
- [Phase 08]: Selected ZIP imports require validated Europe BIOS, SM1 audio BIOS, and Y-zoom data; legacy normalized formats retain their contracts.
- [Phase 08]: Synthetic identity and allocation instrumentation remain private to test builds; production still checks pinned payload identities.
- [Phase 08]: Keep sanitizer assertions and timeouts unchanged; separate the expensive diagnostic workloads across existing CTest modes.
- [Phase 08]: Resolve system neogeo.zip before the actual content-parent candidate; stop on present invalid or unreadable firmware.
- [Phase 08]: Keep legacy negotiated-memory and bounded fullpath content routes when optional frontend callbacks are unsupported.
- [Phase 08]: Compile synthetic ZIP identity metadata only in private test targets; production uses pinned real identity checks.
- [Phase 08]: 08-04: Libretro load errors prefer negotiated extended notifications, then ordinary messages, with fixed error logging retained.
- [Phase 08]: 08-04: Native rejected replacement preserves live ownership; frontend replacement can fail after unload and cannot resurrect the prior machine.
- [Phase 08]: 08-05: Join the manifest version to an exact Git or explicit source ID; mark Gitless development unknown.
- [Phase 08]: 08-05: neogeo.zip is optional for diagnostic and self-contained GNMV formats, but raw MVS ZIP requires all three selected firmware/board roles.
- [Phase 08]: 08-05: Distinguish source-level ZIP recognition from private-media acceptance, release availability, and gameplay claims.
- [Phase 08]: Current release manifests use schema v2; schema v1 historical inventories remain verifiable.
- [Phase 08]: Player staging binds bytes and runtime consumer proof to exact source identity; publication remains separate.
- [Phase 08]: Plan 08-06 summary frontmatter is blocked so installed progress tooling excludes its partial run; the task-level evidence remains one complete and one blocked, with plan acceptance incomplete.
- [Phase 08]: Plan 08-09: The ordinary ZIP CLI uses two distinct owned children under one run nonce; only the shared validator promotes captured notification, retry, and sentinel evidence.
- [Phase 08]: Keep each Phase 08 prohibition target independent; foreign-key failures cannot satisfy its fail-first evidence.
- [Phase 08]: Reuse existing production validators through bounded Node-to-Python adapters and synthetic clean/violation subjects.
- [Phase 08]: Leave original projection wiring to 08-12 and preserve actual acceptance and publication as pending.
- [Phase 08]: Keep every original prohibition statement unchanged and map it to one distinct flat target, key and fixture pair.
- [Phase 08]: Resolve a prohibition only from its installed producer's selected named clean pass and matching fail-first evidence.
- [Phase 08]: Keep actual ZIP acceptance, all six Phase 08 requirements and publication pending after enforcement evidence.
- [Phase 08]: Plan 08-13: Require exact gap test identities with positive, no-skip recurring evidence.
- [Phase 08]: Plan 08-13: Refresh only current Phase 08 byte/rights identities; preserve historical qualification evidence.
- [Phase 08]: Plan 08-13: Keep GUIHOLD, all six Phase 08 requirements Pending, and publication separate from non-GUI repair.
- [Phase 08]: Plan 08-16: Closed G-08-3 by refreshing stale rights/provenance rows on the committed tree; removed the out-of-scope test_state_exchange.py row rather than widening FRONTEND_PHASE_SOURCE_FILES; kept requirements arrays empty and all six Phase 08 requirements Pending.
- [Phase 08]: Revalidated existing task commits and resumed at the remaining provenance task; did not duplicate the already-committed implementation.
- [Phase 08]: Updated only the parent rights-inventory row required by the existing repository-inventory control after refreshing the nested manifest.
- [Phase 08]: Kept plan coverage empty and all six Phase 08 requirements Pending.
- [Phase 08]: Strategy review supersedes the prior pause: keep every frozen actual RetroArch ZIP/BIOS case cold; use ReplayCheckpointSession only for post-hoc direct-core visual replay; do not use a new actual-frontend branch route without cold-parity proof. Next: $gsd-plan-phase 08 --ws cpu-bus-diagnostic-sdk-alpha. — The actual runner launches each RetroArch case before the direct-core GNMV verifier. The current cache shortens only verifier replay, not the actual frontend schedule. See D8-21 in 08-CONTEXT.md.
- [Phase 09]: Use cumulative callback sample-count boundaries while retaining exact shared-prefix PCM, nonempty music blocks and a differing action suffix; per-row counts remain diagnostic.
- [Phase 09]: LB2 uses configuration 3 while GNST format, replay, and public ABI identities remain 1; MSX stays at configuration 2.
- [Phase 09]: LB2 uses checked SRAM through existing GNSV v1 identity 1 with profile and media gates.
- [Phase 09]: Native process evidence does not close actual RetroArch fresh-process acceptance; Plan 09-03 owns that proof.
- [Phase 09]: Generated offline evidence does not close live route, receipt or FRONT-04 acceptance.
- [Phase 09]: Plan 09-04 is offline-only; clear its public suite and independent implementation review before completing Wave 4. Actual receipt acceptance remains owned by 09-05.
- [Phase 09]: 09-06: the pinned RetroArch macOS stdout mirror is buffered; live restore observation reads the flushed owned logfile and keeps process-output.log as final evidence.
- [Phase 09]: 09-06: the paused importer restore boundary is the synchronous continuation R marker plus the last pre-pause MVS video record; no post-restore video callback is required.
- [Phase 10]: Published v0.4.1-player.1 as a labeled macOS arm64-only prerelease from a public root commit; staged draft assets were digest-verified before publication and the exact published bytes were downloaded anonymously for the proof.
- [Phase 10]: The delivered GNFX route uses process-local BSV replay and --max-frames-ss screenshots instead of OS foreground input; the sound route uses the null audio driver first and permits one retry.
- [Phase 10]: Bound the retained Phase 08/09 receipts by SHA-256 and revalidated all five Phase 09 strict validators on rebound fresh copies; recorded Phase 08 as truthfully unavailable without rebuilding.
- [Phase 10]: Verified the existing v0.4.0-player.1 Linux x86_64 identity by SHA256SUMS, archive and member digests with runtime_claim none and no runtime load.
- [Phase 10]: Pinned the libfuturo handoff to 3986194f and cited only libfuturo@<pin>:<path>, with no repository URL.
- [Phase 10]: Mapped all 12 lf_* functions and named the 8 required libfuturo-side extensions, including historical-SRAM vs preserve-current and the GNSV receipt/ack lifecycle.
- [Phase 10]: Completed the rights refresh before the docs/frontend gates so those gates compare committed rights rows and source bytes.
- [Phase 11]: Phase 11 Plan 01 re-verified the generic v3 media contract and added the MVS-02 rejected-replacement preservation regression; private real-set imports recorded in a path-free ignored receipt.
- [Phase 12]: Admitted CMP.W/L An,Dn (0xB048/0xB088); native Last Resort route now completes 3600 frames. Byte An-direct and unadmitted sources stay fail-closed.
- [Phase 12]: Treat the core log format as bytes and record the first fault instead of calling c.string_at(fmt).
- [Phase 12]: Accept the generic GNMV v3 profile additively with per-role size checks; keep MSX/LB2 exact-size checks and ZIP behavior unchanged.
- [Phase 12]: Admit the self-contained .gnmv bundle to process-local BSV replay alongside ZIP via one route predicate.
- [Phase 12]: Keep one deterministic 1801-mask schedule as the source for the offline replay and the prepared frontend route.
- [Phase 13]: Admit only the measured ORI.L #imm,Dn and OR.W (d8,PC,Xn),Dn route-blocking forms; invalid and unadmitted neighbors stay fail-closed.
- [Phase 13]: Added a self-contained Neo Bomberman driver rather than parameterizing the verified Last Resort driver; the Last Resort driver and its rights rows stay byte-identical to HEAD.
- [Phase 13]: Kept the frozen route offsets (coin@1-8, start@599-606, right+bomb@900-939, left+bomb@1150-1189, right+bomb@1400-1439) and named the masks RIGHT_BOMB_MASK/LEFT_BOMB_MASK.
- [Phase 13]: Rebuilt both Release cores from HEAD; the observation core replays the generic bundle to schedule-end in 120 frames with a null fault line.
- [Phase 13]: Full 1801-mask replay reached schedule-end with no fault, so no bounded CPU/board fix-forward was needed and the 13-01 first-fault ledger is unchanged.
- [Phase 13]: parse_first_fault_line maps numeric component/stage/reason codes to native tokens and fails closed on valid=0, unknown codes and malformed fields.
- [Phase 13]: Rights cascade: fixture rebind commit first, then inventory rebind whose manifest self-row cites that commit and the new manifest digest.
- [Phase 13]: The actual run and deterministic replay both bind to the one prepared 1801-mask schedule and the HEAD-built observation core; no calibration run or calibration schedule was used.
- [Phase 13]: The prepare-time neobombe-plan.json core hash predates the 13-02 rebuild; the driver recomputes receipt identities at run time, so actual and replay agree on core 115b40ad.
- [Phase 13]: The non-empty PCM is the padded56 RIFF/WAVE recording under captures/recordings despite its .mkv name; the 56-byte frontend-audio-callback.wav is the allowed empty startup segment.
- [Phase 14]: Admitted exact MOVE.W (d8,PC,Xn),(xxx).L (0x33FB) through a dedicated 26-clock executor; is_data_alterable_memory_ea is not widened and the five neighbor/boundary CTests stay fail-closed.
- [Phase 14]: The bounded native The Last Blade schedule now starts and completes 314 active frames before a new open site at PC 0x4A44E / opcode 0x0A80, recorded in the path-free build/phase14/first-fault-ledger.json for plan 14-02.
- [Phase 14]: Phase 14 Plan 02: admitted EORI.L #imm,Dn (0x0A80 family, observed at D0) with all Dn destinations and CMP.B (d8,PC,Xn),Dn (0xBC3B family, observed at D6) with a dedicated brief PC-index source path; unobserved EAs and sizes stay fail-closed.
- [Phase 14]: Phase 14 Plan 02: bounded discovery used 3 of 8 native rounds and 2 of 4 additional forms; round 04 completed 3600/3600 The Last Blade active frames with no fault, so no site was deferred and the ledger is fully closed.
- [Phase 14]: Phase 14 Plan 02: added set_disposition/set-disposition for single-site path-free ledger closure; stale unsupported-neighbor assertions were replaced by still-closed neighbors without removing any admitted row or CTest.
- [Phase 14]: Phase 14 Plan 03: all three titles completed 3600/3600 bounded native active frames with start_observed true and no unsupported event; The Last Blade is recorded as bounded coverage only with playable_route_claim false.
- [Phase 14]: Phase 14 Plan 03: the all-title coverage summary is path-free with per-title content digests, ledger and core-source digests, 3 fixed forms and 0 deferred sites; the Last Blade driver and tests stay byte-identical because no helper was needed.
- [Phase 14]: Phase 14 Plan 03: the native deterministic schedule replays satisfy the D-07 replay clause; the optional replay_route receipt was not produced because no prepared Last Blade schedule file existed.
- [Phase 14]: Phase 14 Plan 04: rebound the fixture CMakeLists and rights inventory rows in cascade order; the Last Blade test row cites the last-change commit whose blob holds the recorded digest; both rights gates and the owned-CPU/MVS/regression gates pass with no waiver.
- [Phase 15]: 15-01: took only .release-please-manifest.json (0.2.3) from origin/main; kept every branch-owned path and the schema-v2 release workflow.
- [Phase 15]: 15-01: dropped main's byte-identical v0.1 phase-03 and first-playable-game phase-04 planning copies; the branch archives them under milestones/.
- [Phase 15]: 15-01: froze c14f7841 with an empty Release-As: 0.4.0 commit; the root manifest stays at 0.2.3.
- [Phase 15]: 15-02: kept the fixed 1024-record budget and bounded dense L3 to the pause/capture checkpoints; the bound now tracks one V row per dense frame
- [Phase 15]: 15-02: rebuilt the isolated native state runner and the owned-release observation core at the frozen HEAD; both are private build artifacts, not tracked changes
- [Phase 15]: 15-02: the MSX recovery-only stage supplies notification/retry/sentinel/recovery; the full campaign alone writes an incomplete report
- [Phase 15]: 15-02: REG-01 stays Pending because 15-03 owns the LB2 route/audio/continuation/policies and isolation controls
- [Phase 15]: 15-03: used a byte-identical private phase09 copy of the phase15 route manifest because the audio binding validator requires the task01 manifest under local/qualification/phase09; the original phase15 manifest and overlay are unchanged.
- [Phase 15]: 15-03: rebuilt build/owned-debug-isolated/sdk_state_process at HEAD 42755605 and re-acquired input-compatibility in phase15-input-compat-run4 because the 15-02 receipt bound the older runner digest.
- [Phase 15]: 15-03: accepted the TSan sdk_isolation 60.41 s timeout at the unchanged 60 s bound and the mvs_import_fuzz_corpus 180 s timeout as known environmental/pre-existing limits; dedicated isolation CTests and the ASan/UBSan lane are the isolation evidence.
- [Phase 15]: 15-03: public-bound evidence is path-free; the audio receipt shared_screenshot_directory and task01 binding path fields are private-only tool-contract fields under ignored local/ and never enter a tracked sink.

### Blockers

- Plan 08-06 actual ZIP acceptance remains incomplete at 1/2 tasks. The preserved report has a stale core identity, and no Phase08 receipt exists. The current Terminal launcher refreshes the observation core and checks keyboard event access. The assistant's CUA surface cannot drive Terminal; the user must run the bounded campaign. Until then, new scene, sound, notification, retry/sentinel, recovery and memory outcomes remain unaccepted.
- Plan 09-04 offline execution is complete: all 140 public CTests pass after the measured timeout adjustment and current-source runner rebuilds; independent review is clear. Plan 09-05 remains deferred until explicit live resume and changed usable access, and owns actual current-source route/audio and continuation/policy acceptance. Phase 09 and FRONT-04 remain incomplete.
- Phase 09 Plan 09-05 Task 01 stopped before frontend launch: input-compatibility manifest validation failed at identity/build-identity-mismatch because rebuilt ordinary and observed core binaries do not match the preserved pinned manifest. Do not proceed to Tasks 02/03 or refresh pinned identities; resume only after the original binaries match the manifest, or after separate user authorization supplies new evidence.
- 09-06 halted at actual continuation: the fresh importer emits two pre-restore continuation S records at the same guest boundary (startup save plus RetroArch undo-load capture); the strict post-exit parser rejects the duplicate as 'continuation records are malformed' (invalid capture boundary). The observation repair itself advanced past the prior frontend-exited failure. No SRAM policy or final validator ran; FRONT-04 and Phase 09 remain incomplete.

## Current Pause After Replay Optimization (2026-11-01)

The previous Terminal campaign passed the ten visual ZIP cases and sound/
temporal checks, but its Phase08 receipt exceeded the report limit. The receipt
writer fix is committed. Its saved frontend report cannot be used for recovery
because it records a different core identity, so the repaired runner needs one
fresh campaign.

The visual cases replayed the same effective input prefix through frame 4,369.
A real-core benchmark measured 78.661 seconds for a cold replay and 4.466
seconds for a restored branch with the same later inputs and captures. The
runner now keeps an ephemeral, private native checkpoint bound to the core,
normalized bundle, implementation hashes, frame and effective input prefix.
Every branch still runs in a fresh child and validates the ordinary capture
receipt; rejected or mismatched state falls back to cold replay. Audio remains
cold. The observed branch saves 4,369 frames; projected savings across ten
visual cases are about 11 minutes. A new full campaign is estimated at about
9–14 minutes, based on the earlier 20–25-minute run and the measured replay
reduction. These total-run numbers are estimates.

The full MVS suite ran 179 tests in 193.5 seconds and found two errors because
its fake replay module did not implement the new checkpoint-session interface.
The fixture now mocks that interface; the affected Phase08 recovery CLI class
and frontend replay suite pass together (21 tests), and Python compilation and
`git diff --check` pass. The full MVS suite was not repeated after this
test-fixture correction.

The phase acceptance schedule remains unchanged: ten actual frontend cases,
the scripted start, and the full 3,600 active frames remain required. The
assistant cannot drive Terminal through CUA. **Next actor: user.** From the
repository root in Terminal, run
`zsh local/qualification/phase08-zip-terminal-run.zsh` once and keep the Mac
idle until it exits. The guarded script checks event access and refreshes the
observation-enabled core before launching. Share its final status line so the
assistant can continue with saved evidence. Keep this checkout and preserve
ignored `local/qualification/` and `build/` evidence. Context can be cleared
after the scoped commit and Phase08 reconcile/check below.


**Execution handoff supersession (2026-10-31):** Earlier notes saying ZIP loading
is absent, SM1 missing, host preflight unavailable, parent review pending or
Plan 08 public work unstarted are historical. Plan 08-09 now has its tested
production CLI recovery implementation and summary. Plans 08-14 and 08-15 are
also complete, and their UAT reconciliation is recorded above. The old
gap-execution command in this historical handoff is no longer current. The
installed phase route still reflects the stale 08-VERIFICATION report;
reconcile it against current evidence before planning. The prior GUIHOLD was
released, Terminal event access passed, and actual acceptance is waiting on a
fresh run after making the launcher refresh the observation core and using the
correct report-path format.
Publication remains separate.

**Current pause (2026-10-31):** Commits `19726a9a` and `96f29628` record the
config-policy and pre-launch recovery fixes. RetroArch smoke (255 tests, one
existing skip), MVS qualification (173, 21 existing skips), frontend replay
(16), and `mvs_callback_contract` passed. The observation-enabled core is
reconfigured, rebuilt and fresh. The earlier actual receipt is
`local/qualification/phase08-zip-9cf5cea494ab4dc4b153e360a6357f6c.json`; it is
incomplete because macOS denied `CGPreflightPostEventAccess` before audio or
visual acquisition. The first Terminal attempt passed input preflight but
stopped at the stale core build; the core was reconfigured, rebuilt and checked
fresh. The next attempt passed preflight but the CLI rejected its uppercase,
hyphenated UUID report filename before frontend launch. Its log remains at
`build/phase08-06/phase08-zip-terminal-E936EC01-64B8-4922-B73C-7F8434969283.log`;
no JSON receipt was created. The ignored helper now emits the accepted
`phase08-zip-<32 lowercase hex>.json` format, and direct path-guard plus shell
syntax checks pass. A later Terminal attempt then failed the freshness guard
because the latest docs commit updated
`.git/refs/heads/docs/playable-continuation-milestone`, a CMake configure input
newer than `build.ninja`; target objects and depfiles were current. Reconfigure/
build fixed it, and the launcher now performs that refresh itself. Its log is
retained at
`build/phase08-06/phase08-zip-terminal-56f8a369d8d74191b68f6beef0d8fb1a.log`;
no JSON receipt was created. No local qualification evidence was deleted.
Python.app access is off; Terminal's pre-existing permission was not changed.
The user acts next by rerunning
`zsh local/qualification/phase08-zip-terminal-run.zsh` from the repository
root in Terminal and sharing its printed result. Phase 08 and all six
requirements remain incomplete/Pending. Keep this checkout and its ignored
evidence.

## Phase 08 Planning Handoff (2026-11-01)

The strategy review is complete. Per D8-21 in
[`08-CONTEXT.md`](phases/08-zip-and-bios-first-play/08-CONTEXT.md), keep all ten
actual RetroArch ZIP/BIOS action/control cases separate and cold at the frozen
3,600-frame horizon. `ReplayCheckpointSession` accelerates only the separate
post-hoc direct-core visual verifier; audio stays cold. The proposed actual
frontend seed/branch route remains deferred until a bounded prototype proves
identity-bound cold/branch parity. No NCI endpoint is added. The measured
78.661-second cold versus 4.466-second restore result is only for the direct-core
verifier; the full campaign time remains an estimate.

No new Plan 08-16 was added. The existing 08-06 task already owns the unfinished
actual acceptance; a new plan would duplicate it and require expanding the
Phase08 completion helper's fixed plan-ID allowlist. Instead, 08-06-PLAN now
contains only the two remaining 08-06-02 stages. Completed Task 08-06-01 remains
in the summary history and cannot be re-dispatched. First, the executor presents
a blocking-human checkpoint for the owner to run the existing guarded Terminal
launcher. Then it validates or diagnoses the returned attempt. Its final gate
revalidates the current frontend/core/source/configuration and frozen contracts,
all ten bound cold invocations, retained captures and audio, recovery/sentinels,
notification and sampled memory through existing production validators. The
retained evaluation writes only ignored private derived evidence and launches no
frontend or core.

The previous actual report is incomplete and stale against the refreshed core;
it cannot close acceptance. The current Phase 08 index identifies 08-06 as the
only incomplete runnable plan, although `init.execute-phase` reports zero
incomplete plans because the blocked summary is counted differently there. The
executor's `phase-plan-index` route is the authoritative dispatch view. No GUI,
emulator, build or runtime test ran during this planning step. All six Phase 08
requirements and the phase itself remain incomplete/Pending.

Next command:
`$gsd-execute-phase 08 --ws cpu-bus-diagnostic-sdk-alpha`

That step will enter the saved Terminal checkpoint. The owner then runs
`zsh local/qualification/phase08-zip-terminal-run.zsh` from the repository
root in Terminal and returns its exit status and relative report/log paths. The
continuation validates the attempt, preserves failures, and repairs only an
attributable in-scope defect before another bounded Terminal action. No context
from this chat is required to proceed; the current plan, summary, context,
discussion log and private ignored evidence are saved in this checkout.

## Current Pause (2026-11-01): RSS Cleanup-Order Repair Committed

The user's latest Terminal run is preserved at
`local/qualification/phase08-zip-d0e0643c93cd48b0ae817802c6937108.json`, its
full output at
`build/phase08-06/phase08-zip-terminal-d0e0643c93cd48b0ae817802c6937108.log`,
and the retained raw frontend report at
`local/qualification/phase06/run-ceef4ebe63c849fea525eced7eec995b/frontend-report.json`.
It exited zero. All ten main scene/sound invocations have measured RSS and
their predicates pass. The receipt remains incomplete because the supplemental
disabled-audio trace has one unavailable RSS readback after 233 valid samples;
notification, retry, sentinel and recovery outcomes are also unknown.

The first RSS repair caught zero-RSS shutdowns when a follow-up liveness check
observed the child exit. This run showed a remaining race because the normal
runner stopped sampling after requesting quit and killing the process group.
The latest fix stops sampling before normal quit and before error cleanup. Its
ordering regression was observed red then green. The production/test fix is
committed as `c76c10c9`. The full RetroArch smoke suite passed (259 tests, one
existing skip), the focused Phase08 recovery CLI classes passed (8 tests), and
Python compilation plus `git diff --check` passed. The wrapper already retains
full output and final status/report/log markers; no wrapper logging change is
needed.

The cleanup-order change updates a source bound into the frontend report, so
this run cannot be used for recovery with the current-source guard. One fresh
bounded ten-case Terminal campaign is required; its retained report can then
continue through recovery-only checks. **Next actor: user.** From the repository
root in Terminal, run
`zsh local/qualification/phase08-zip-terminal-run.zsh`, keep the Mac idle
until it exits, and return its final `qualification_exit`, `report`, and `log`
lines. The current 08-06 task will then revalidate and continue. All six Phase
08 requirements remain Pending. The plan, evidence pointers, reason and exact
command are saved here and in `08-06-SUMMARY.md`; context can be cleared before
running the command.

## Session

**Last session:** 2026-12-16T02:36:58.943Z
**Stopped at:** Completed 15-03-PLAN.md
**Resume file:** None

## Phase 08 Safety Stop (2026-11-01): Current-Source Guest-Run Fault

The latest Terminal attempt and its preserved evidence are:

- Receipt: `local/qualification/phase08-zip-32b6743a99724ce386f76d8e62e66d7d.json` (exit 1)
- Full Terminal log: `build/phase08-06/phase08-zip-terminal-32b6743a99724ce386f76d8e62e66d7d.log`
- Identity-bound audio trace: `local/qualification/phase06/run-e38f51b4caeb4eff8015626a206da24b/frontend-audio-trace.json`
- Private frontend log: `local/qualification/phase06/run-e38f51b4caeb4eff8015626a206da24b/captures/frontend-process-private.log`

Terminal event-access preflight and observation-core build passed. The initial
normal-action audio trace ended after 928 successful video callbacks with the
generic `MVS guest run fault`. No current-source scene/control child rows were
started. The two earlier ten-case campaigns are bound to older source
identities; they cannot close current-source recovery. Notification, retry,
sentinels, accepted memory, and recovery remain unknown.

The guarded wrapper already saves all command output and final markers. Its log
does not include the latched MVS fault PC/opcode or failure stage. The existing
native importer cannot reproduce the user-supplied split game-ZIP and system-
BIOS route; the diagnostic attempt stopped at import and ran no emulator. No
test, core, wrapper, or acceptance change was made in this continuation.

**Owner decision:** Defer further Phase 08 diagnostics and Terminal campaigns.
Keep the plan incomplete and all six requirement rows Pending.

**Roadmap change applied:** The owner authorized the recommendation. Phase 09
now starts from the ZIP/BIOS loader already in the repository, without waiting
for Phase 08 acceptance. Phase 08's actual MSX scene/recovery acceptance remains
pending and all six Phase 08 requirements remain Pending. Phase 10 must require
both Phase 08 and Phase 09.

**Phase 10 dependency edit complete.** Phase 10 now depends on both Phases 08
and 09. Its goal, requirements, success criteria, and position are unchanged.
Phase 09 planning is now complete with four plans ready to execute. Phase 08
remains incomplete and stopped; Phase verification and shipping have not
started.

## Current Pause (2026-11-01): Phase 09 Plan Ready

Phase 09's research, four execution plans, source audit, pattern map,
validation strategy, and independent plan-check report are saved in
`phases/09-last-blade-2-and-safe-progress/`. The independent checker passed;
the roadmap maps all four plans to four ordered waves. The bounded route target
is fixed in planning, while media admission, selector reachability, gameplay,
audio, resource limits, and old-snapshot continuation remain unverified.
Planning used no builds, tests, RetroArch, ROMs, or BIOS assets.

Phase 08's current-source fault and owner stop remain in force. Its actual
acceptance and six requirements remain incomplete/Pending; Phase 09 does not
admit Phase 08 evidence or change its stop.

**Next actor: user.** Context can be cleared; the plans, checker report, and
this handoff are saved in the workstream. Run
`$gsd-execute-phase 09 --ws cpu-bus-diagnostic-sdk-alpha` to begin the four
Phase 09 plans. That execution step will handle its own private-media and
frontend checkpoints and stop at its defined workflow boundary.

## Historical Pause (2026-11-01): Phase 09 Plan 09-01 Input Gate — Superseded

Execution began and stopped before Task 09-01-01 edits because its blocking
precondition is not met in the executor environment. The environment did not
provide `PHASE09_INPUT_MANIFEST` or `PHASE09_OUTPUT_DIR`, and no private input
manifest was available through its configured input. The task requires the
selected private LB2/BIOS inputs, pinned RetroArch, and display/input access.
No tests, frontend launch, plan edits, commits, SUMMARY, or qualification
receipt exist for this attempt. Plans 09-02 through 09-04 remain blocked by the
plan dependency chain. Phase 08's owner stop remains unchanged.

**Next actor: user.** Make those private inputs and frontend access available
to the execution environment, set the two Phase 09 variables locally without
sharing their values, then rerun
`$gsd-execute-phase 09 --ws cpu-bus-diagnostic-sdk-alpha`. It will retry
09-01 from the beginning. Details are in
[`09-01-CHECKPOINT.md`](phases/09-last-blade-2-and-safe-progress/09-01-CHECKPOINT.md).
Context can be cleared; STATE, the checkpoint, and the plan preserve the stop
and resume action.

## Completed Plan Handoff (2026-11-02): Phase 09 Plan 09-01

The earlier Phase 09 input-gate and strict per-row audio entries are
superseded. Task 09-01-01's current-identity route passed with the fixed target
and input schedule, the 3,600 guest-row cap, 3,660 frontend allowance and
180-second wall limit. Its receipt binds selector provenance, a fresh active
HUD, readiness, the 40-row exchange and post-exchange visual evidence.

Task 09-01-02's selected archive-layout and bounded candidate-resolver work
has generated boundary, ambiguity, allocation-failure and concurrency
coverage. Task 09-01-03's two saved audio children passed their individual
checks on aligned 120-row windows. The original strict per-row comparison
failure remains preserved. A separate identity-bound offline comparison now
passes equal cumulative totals at the shared pre-action prefix, each 30-row
block, action suffix and full window; exact prefix PCM, nonempty blocks, and a
nonempty differing action suffix also pass. Per-row counts remain diagnostic.
No emulator rerun was needed.

Plan verification passed the up-to-date owned-debug build, selected MVS
import and route/replay CTests, selected owned-CPU tests, all 143 frontend
contract tests, Python syntax validation and `git diff --check`. The known
CMake provenance lane remains a preserved unrelated failure; it was not
rewritten to manufacture a green result. No emulator process remains running.
Private media, captures, PCM, digests and output paths remain in the ignored
local evidence tree.

This was the handoff immediately after Plan 09-01 and is superseded by the
Plan 09-02 completion and the current Plan 09-03 checkpoint below.

## Accumulated Context

### Roadmap Evolution

- Phase 09 edited: edited fields: depends_on
- Phase 10 edited: edited fields: depends_on

## Active Execution (2026-11-06): Phase 09 Plan 09-03 Offline Work

Plan 09-02 passed its native, adapter, ASan/UBSan, process-continuation and
instance-isolation checks. `STATE-05` is complete; `FRONT-04` still requires
actual fresh-process RetroArch evidence. The user asked to continue without a
computer or terminal restart. Offline implementation, generated-data checks,
public builds/tests, and review are complete; actual route and SRAM-policy
commands remain a hard live-evidence gate.

The ignored runner settings remain in
`local/qualification/phase09/execution.env`. The first route attempt remains
preserved as `blocked_or_unknown` before frontend launch. Codex UI can inspect
and navigate System Settings, so display and mouse control are available in
this session. Terminal.app was enabled under
Accessibility and, with user authorization, Python.app was enabled as well.
Despite that change, a fresh Python 3.13 process still fails
`CGPreflightPostEventAccess`, and `CGRequestPostEventAccess()` returned false.
No keyboard event was posted, no RetroArch process was launched, and no
synthetic result was promoted to actual acceptance. The Phase 09 scene no
longer depends on a Phase 07 scene/sound contract or a separate
private-scene environment value:
it is derived from the current manifest and validated Task-01 route/audio
receipts. It requires exact equality with the observed 40-row active route,
captures at its final neutral frame, and binds an explicit RIGHT, neutral, A,
neutral suffix plus current importer identity.

The fresh continuation and separate historical/preserve-current SRAM flows
are implemented. The generated Python frontend suite passes 176 tests under
Python 3.13; the owned-debug build passes; five planned public state CTests
passed, followed by focused task-01/task-02 CTest reruns. Review found and
fixed a stale importer identity gap, with a generated report-rejection
regression. A separate generated control rejects any route row after the exact
final-neutral capture boundary. These results establish offline behavior only.

This execution history is superseded for routing by the offline/live replan
below. The saved checks establish offline behavior only; actual FRONT-04
remains open in 09-05.

## Current Handoff (2026-11-07): Wave 4 Complete; Wave 5 Deferred

Plan 09-04 is complete for offline documentation, validator controls, rights
provenance, full public CTest and independent review. The final suite passed
140/140; the earlier timeout and stale executable identities remain recorded
as resolved failures in `09-04-SUMMARY.md`. No live RetroArch run, private
receipt review, keyboard preflight or phase verification occurred.

The next work is actual acceptance owned by 09-05: refresh current-source
route/audio evidence, then prove fresh-process continuation under both SRAM
policies. The user acts next only when ready to explicitly resume live
acceptance after access conditions change and usable keyboard/display/input
access is available. At that point run only:

`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`.

The read-only GSD status query confirms 09-05 is the only incomplete runnable
plan. It also reports that the pre-existing `.planning/config.json` changed
after Codex agent files were last baked; the current static-frontmatter runtime
ignores its new `model_overrides` until `gsd install --codex` runs. That config
edit was not changed or rebaked in this Wave 4 step. If those model overrides
are intended for Wave 5, the user should run `gsd install --codex` before the
Wave 5 execute command.

Do not retry unchanged access, launch RetroArch or start phase verification/UAT
from this handoff. Phase 09 and FRONT-04 remain incomplete; Phase 08 GUIHOLD
and Phase 10's dependencies are unchanged. The optional host-pacing seed
remains unstarted and outside this milestone. Context can be cleared while
preserving this checkout, ignored settings, private evidence and existing
build evidence. No user action is needed now beyond keeping them in place.

## Current Handoff (2026-11-08): Phase 09 Input Strategy Discussed

The owner asked for simulated controls wherever they preserve the tested
behavior, and to avoid recurring OS Accessibility changes and computer
foreground takeover. The decision is recorded as D9-07 in
`phases/09-last-blade-2-and-safe-progress/09-CONTEXT.md`; the same preference
was added to `AGENTS.md`. The current continuation route still uses macOS
CoreGraphics for gameplay controls, while RetroArch state commands already use
a private stdin pipe. Existing core-side replay is not proof that the pinned
RetroArch process received those controls.

The value of FRONT-04 remains a supported Last Blade 2 match continuing after
a real RetroArch state-file restore in a distinct new process, with guest,
video, audio-callback PCM, emulated-time, and both SRAM-policy witnesses
matching independent runs. FRONT-04 and Phase 09 remain incomplete. The user
reported that access changed, but no preflight or RetroArch launch has occurred
since then; the new OS permission state and an actual-frontend simulated input
path are both unverified.

Plan 09-05 is still incomplete and retains its old keyboard-event/access gate.
Do not execute it or run its old preflight before the plan is revised. Reconcile
the stale private-scene-contract wording in `docs/frontend-continuation.md`
against Plan 09-05 as part of that revision.

Next command:

`$gsd-plan-phase 09 --research --ws cpu-bus-diagnostic-sdk-alpha`

This planning step should research a deterministic input route through the
pinned RetroArch/core path, revise the pending Wave 5 plan, and preserve the
actual frontend state-file and SRAM acceptance criteria. The user acts next by
running that command. No tests, preflight, or frontend launch were run in this
discussion. Context can be cleared while preserving this checkout, its
unrelated working-tree edits, and ignored private evidence.

## Current Handoff (2026-11-09): Wave 5 Stopped at Pinned Core Identity

Plan 09-05 Task 01's source and generated checks passed, then the actual input
compatibility tracer stopped during manifest validation before launching
RetroArch. The cause and evidence are in
`phases/09-last-blade-2-and-safe-progress/09-05-CHECKPOINT.md`: the plan built
in `build/owned-debug`, which contains the two core files pinned by the private
manifest. CMake embeds the current Git revision, so the test-only commit
changed the rebuilt core identities and the strict manifest check rejected
them. The manifest was preserved.

No exact copies of the original core pair were found in this checkout. The
workflow now uses `owned-debug-isolated`, plus a no-output preflight that
checks both core identities, the selected preset's output directory, and
inherited output overrides or CMake code hooks before and after builds. Candidate
rebuilds did not reproduce the saved digests. The bytes currently at the
manifest-pinned paths were unchanged during those attempts and still fail the
manifest identity check. The preflight's current failure is preserved; no
frontend or Task 02/03 run followed it. The 189-test frontend contract suite
and preset parsing passed, and independent review found no writer to the
pinned build directory.

The user acts next by making an exact external copy of the standard and
instrumented core files available. I will restore them to their manifest
paths, verify their identities, and run:

`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`

If those exact files cannot be recovered, stop for a separate decision about
changing the evidence identity; that requires matching source and independent
witness evidence. Do not edit the manifest or substitute a newly built core.
Phase 09 and FRONT-04 remain incomplete, and phase verification must not run.
Context can be cleared while preserving this checkout, the ignored execution
settings, the failed receipt, and the prior private evidence.

## Current Handoff (2026-11-09): Wave 5 Route Timed Out

Plan 09-05 Task 01 passed its current-source actual input-compatibility run.
Task 02 launched the pinned route and retained five captures through P2
confirmation, but the run reached only 2,290 of 3,660 guest rows before its
fixed 180-second deadline. The preserved receipt says
`fixed-route-deadline-exceeded`; this is a failure. Details and the distinction
from older, stale timing data are in
`phases/09-last-blade-2-and-safe-progress/09-05-CHECKPOINT.md`.

Post-run host samples reported 18 logical processors and one-minute load
varying between 17 and 39. This may explain the slowdown but does not prove
its cause. OS process inspection was denied, so no unrelated process was
touched. Do not increase the deadline or run audio/Task 03 from this failed
route. Wait until host load is materially lower, allocate a fresh private route
output, and retry the same fixed route when conditions support its existing
budget. No additional core, ROM, BIOS, or user action is needed.

Plan 09-05, Phase 09, and FRONT-04 remain incomplete. After host load settles,
resume with:

`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`

This resumes only Wave 5; Task 02 must pass before audio binding or Task 03
starts. Keep this checkout, ignored settings, and all private route and
compatibility evidence. Context can be cleared.

## Current Handoff (2026-11-10): Wave 5 Activation Diagnostic Blocked

The single approved visible activation diagnostic ran from fresh retry24
outputs. The ordinary-core 120-frame control passed. BSV playback matched all
1,214 scheduled prefix samples, saved the neutral capture state, halted before
the next scheduled input, and exited cleanly. Importer startup was refused by
the duplicate-frontend guard after a separate RetroArch PID appeared following
the CUA app/path binding. The exact PID target was not exposed, so the visible
action cannot be attributed to the owned process. The separate app was closed;
RetroArch is no longer running. The receipt validates as `blocked_or_unknown`.

The checkpoint contains the evidence, the remaining Task-01 requirements and
the process-identity lesson. Do not reuse retry24 outputs, start Tasks 02/03,
or repeat the same CUA binding. A future visible run needs the documented
AppKit PID activation method and before/after process-set checks; that helper
is not implemented or tested yet. Docker cannot run this pinned native
macOS/Cocoa frontend. The active ignored settings point to retry24, with the
previous version preserved beside it. No user action is needed to preserve the
stop; when work resumes, run:

`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`

That command returns to the unfinished Wave 5 Task 01. Keep this checkout and
private evidence; context can be cleared.

## Autonomous v0.3 Run (2026-11-10): Invocation Authorization (historical)

The user authorized an autonomous run for the rest of v0.3. After context is
cleared, run exactly:

`$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`

With no `--from` filter, OpenGSD discovers the first incomplete phase in
roadmap order: Phase 08, then 09, then 10. This avoids skipping Phase 08, which
is an explicit dependency of Phase 10. The run may auto-chain each phase's
discuss, plan, execute and verify steps, apply useful machine verification,
review CI efficiency, and proceed through the milestone audit/closeout without
ceremonial continue prompts. Follow the fan-out, primary-source, adversarial
synthesis, zero-human-UAT and CI-cost preferences in
`.planning/METHODOLOGY.md`.

This authorization does not lift Phase 08's unresolved GUIHOLD, authorize
another visible activation, change pinned qualification identities, or bypass
shipping/publication gates. Do all useful non-GUI work and automated evidence
that stays inside those boundaries; stop at a real hold and state the one
minimum human action needed. The latest Phase 09 retry24 receipt and exact
remaining work are in `phases/09-last-blade-2-and-safe-progress/09-05-CHECKPOINT.md`.
Context can be cleared; the user's next action is to run the command above in
this checkout.

## Current Handoff (2026-11-10): Autonomous Run Stopped at Preserved Holds

The requested autonomous invocation discovered v0.3 and the incomplete 08-06
and 09-05 plans. Independent Phase 08 triage found no evidenced offline repair
left: fault logging was added after the last failed campaign, but the owner
deferred further diagnostics and GUIHOLD remains. Phase 10 cannot start because
it depends on both actual phase acceptances. No phase was skipped or completed.

Within independent Phase 09 work, the existing AppKit PID fallback now confirms
the native frontmost PID, and the new opt-in `activate_owned_frontend_pid`
requires the same live sole frontend before and after the action, including
failed activation attempts. Focused mocked checks and the full smoke module
pass; the exact generated Swift source typechecks without execution. Independent
review's one mock error was corrected and rechecked. No core build, actual
frontend/emulator, keyboard check, CUA action or live activation ran. This is
safety preparation, not Task 01, FRONT-04 or Phase 09 acceptance.

[The offline report](phases/09-last-blade-2-and-safe-progress/09-AUTONOMOUS-OFFLINE.md)
records checks, review and limits. The saved private failure receipts and
execution settings exist and were preserved. Existing unrelated source and
planning edits remain in the working tree; preserve this checkout along with
ignored `local/qualification/` and referenced `build/` evidence. Context can be
cleared. No user action is required to preserve either hold.

Commit `bd8f16e6` contains only the offline helper, its tests and the new report.
This STATE/checkpoint supplement remains saved in the existing modified working
tree. Fresh installed initialization confirms Phase 09 Wave 5 routes to the
single incomplete 09-05 plan; no next workflow or actual campaign was started.

**Recommended next actor: user**, only to authorize one bounded PID-verified
Phase 09 activation diagnostic; this does not resume Phase 08. After that
separate authorization, run
`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha` to return to
unfinished Task 01. The helper must be explicitly invoked by that diagnostic;
it has no automatic production call site. Keep retry24 historical, allocate
fresh source-bound outputs and preserve unchanged pins/caps. Another autonomous
invocation alone does not authorize a visible action. The agent is waiting at
this safety boundary, not continuing a campaign.

## Explicit Diagnostic Authorization (2026-11-10): Historical Authorization

The user accepted the recommendation for one bounded PID-verified Phase 09
activation diagnostic. This resolves only that action gate. The agent may run
the existing compatibility orchestration with one explicit activation of its
owned BSV exporter after no-launch identity/process checks. Preserve the fixed
120-second per-process limit, existing input/core/frontend identities and all
acceptance predicates. No CUA app/name/path binding, keyboard posting, OS
permission change or additional activation is authorized by this action.

The invocation uses fresh private manifests/outputs and records the runner's
source identity plus activation/process snapshots separately from normal
qualification. If ownership changes or activation cannot be confirmed, stop
before any next frontend launch. The ordinary control and importer may run
serially through the existing process-local path only after their respective
guards; there is no implicit permission for a second visible activation.
Phase 08 GUIHOLD is unchanged. An activated run is diagnostic evidence and
cannot by itself satisfy the pending foreground-free Task 01 truth or close
FRONT-04. The agent is continuing; the user need not act again while this
bounded diagnostic is prepared and run.

## Current Handoff (2026-11-10): PID Diagnostic Complete, Acceptance Incomplete

[09-PID-DIAGNOSTIC.md](phases/09-last-blade-2-and-safe-progress/09-PID-DIAGNOSTIC.md)
records the one approved live action and the separate native follow-up.
Native readback confirmed the sole owned exporter PID before/after activation;
all 1,214 fixed prefix samples, exact neutral save and exporter cleanup passed.
The attempt stopped before importer on the isolated witness's stale revision
stamp. Content/configuration matched; refresh plus a tiny public metadata probe
resolved that build issue. A separate 13.880-second native reset-prefix exchange
passed and exactly matched the saved frontend GNST. It does not relabel the
original failed receipt or prove frontend importer/suffix or foreground-free
behavior. No further frontend launch or activation ran; zero RetroArch processes
remain. Phase 08 GUIHOLD and Phase 10 dependencies are unchanged.

Preserve `local/qualification/phase09/pid-diagnostic-20261110-60bb57eb/`, including
the before-refresh binary, prefix-proof binary, source copy, original failed
receipt and separate native result. Prior retry24 evidence/settings remain
unchanged. This checkout still holds existing in-progress source/planning edits;
STATE/checkpoint updates are saved in that working tree. Context can be cleared.

The concrete next command is
`$gsd-execute-phase 09 --wave 5 --ws cpu-bus-diagnostic-sdk-alpha`.
It returns to unfinished 09-05 Task 01. Keep the foreground-free acceptance
contract; inspect the unresolved stall before repeating an unchanged path.
The current diagnostic authorization grants no additional activation or Phase 08
resume. The diagnostic is finished; no user confirmation is needed to preserve
those stops or the evidence.

The isolated report commit is `e090a432`; it includes no private artifacts or
existing in-progress changes. After that metadata-only commit, the isolated
witness was refreshed again and its tiny public probe confirmed current
revision/content/Debug/unsanitized metadata. Pin preflight still passes and the
frontend process set remains empty. The binary used for the passing private
native prefix proof was preserved before this final refresh. These checks and
the saved working-tree handoff were read back; no additional actual campaign
ran. STATE, checkpoint and the methodology lesson remain in this modified
checkout alongside the earlier user/phase edits.

## Current Resume Request (2026-11-10): Autonomous Through v0.3 Closeout

The user reaffirmed the full autonomous milestone objective and supplied the
standing discussion/verification boilerplates again. Their intent is now
explicitly recorded in METHODOLOGY: use independent relevant-role subagents to
diminishing returns, research primary sources where useful, challenge the
recommendation adversarially, synthesize one coherent project-specific decision
set and follow it automatically. Prefer small flat dependencies and local
audited code where adequate. Automate useful seam/integration/end-to-end/smoke
verification early, target zero human UAT, use throwaway checks where appropriate,
add CI only for recurring fault value, inspect active/completed CI/CD timings,
and retain dispositions/reopening triggers to prevent repeated work/interviews.

After context reset, the requested command is exactly:

`$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`

It covers the remaining phases of the current v0.3 milestone and its installed
audit/completion/cleanup lifecycle. Do not substitute a single-phase command or
pause after a routine named step/diagnostic within that run. This request does
not start a new run in the present chat; the user requested the command to use
after clearing context.

Phase 08 remains incomplete because actual current-source guest behavior and
recovery have not passed; Phase 09 still lacks actual importer/suffix and
foreground-free evidence, and Phase 10 depends on both phases. The user has now
explicitly resumed Phase 08 diagnostics/tests and authorized bounded Phase 08/09
frontend testing and PID-verified activation when needed. The former GUIHOLD,
diagnostic deferral and one-activation restriction are superseded within this
scope. Failed evidence and acceptance criteria remain unchanged. Continue
authorized work without asking for each launch, repair or bounded retest.

Keep this checkout, its pending source/planning changes and ignored private
evidence described in the diagnostic handoff above. Context can be cleared after
this routing/authority record is checked; a fresh clone is not equivalent.

After the concrete scope was explained (RetroArch can open/take foreground;
existing caps, private-progress isolation and acceptance criteria retained;
OS permission changes separately gated), the user explicitly answered yes and
directed the agent not to ask again for those actions. No scope question remains
pending. This is a saved authorization, not new evidence that any phase passed.

## Active Frontend Authority (2026-11-10): Explicitly Resumed

The user's explicit approval covers bounded diagnostic/test work for Phases 08
and 09 in the requested autonomous v0.3 run, including owned-PID activation as
needed. It resumes Phase 08 GUIHOLD and the owner's diagnostic deferral, and
supersedes the prior single-activation limit for future fresh bounded tests.
Do not let historical hold/one-action wording in older plans, summaries or
reports cause another authorization loop. Those records retain their dated
failed/incomplete results; none is promoted to passed by this approval.

Keep exact resource limits, pinned inputs, no-replace private outputs,
progress isolation, acceptance predicates, PID ownership checks and cleanup.
The consumed private wrapper/output must not be reused. Preserve the prohibition
on CUA app/path binding; use the reviewed owned-PID method. Do not claim
foreground-free behavior from an activated run. Investigate failures, fix
in-scope code/harness issues and rerun justified bounded checks without another
permission request. Resolve technical feasibility of the old Terminal-dependent
route through the installed planning/execution workflow, favoring deterministic
process-local automation; ask the user only for a genuinely unavailable human
action or a materially new authority/risk/acceptance decision.

The user acts next by clearing context and running:
`$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha`.
It starts with incomplete Phase 08, retains the independent Phase 09 route,
then proceeds through Phase 10 and milestone lifecycle when evidence passes.
The current request is to prepare that fresh-chat continuation; no frontend
campaign is being started in this handoff chat.

## Autonomous Run In Progress (2026-11-10): Same-loader CPU Diagnostics

The requested autonomous v0.3 run is active. Phase 08 Task 08-06-02 is
explicitly resumed despite the installed plan index treating its partial
SUMMARY filename as completed execution. No requirement or phase was promoted.
The old receipt/log remain failed/incomplete; the referenced raw audio trace
is missing. The desktop event-posting preflight is denied in the agent process
context, so no keyboard-driven campaign launched or permission changed.

A new owner-only throwaway C libretro host uses the exact supplied game ZIP
and isolated system BIOS through the same core loader. Its 3,600-frame and
120-second bounds are diagnostic only. It reproduced the unsupported-instruction
fault, then progressed further after narrow, synthetic-test-backed CPU repairs:
absolute-short TST.W, register-direct BCHG and memory-predecrement ABCD.
Their focused CPU tests pass and independent reviews found no correctness
issue. A later address-indirect TST.L repair also passes; the final fresh headless
run completes 3,600 callbacks in 73.22 seconds without a guest fault. The
[CPU repair report](phases/08-zip-and-bios-first-play/08-CPU-REPAIR.md) records
all four reviewed repairs, preserved failures, scope and verification.
All failed runs stay in ignored build/phase08-06/headless-zip-fault-* roots.
The CPU repair slice is committed as 5a4fcae5; other shared changes remain
uncommitted. No current-source full scene, audio, RSS, recovery,
notification or actual frontend acceptance is established.

The private first-fault logger was enabled on the existing opt-in observation
core, with a CTest-selected regression and independent review. One CPU test
build used build/owned-debug before switching to owned-debug-isolated; only the
CPU semantics target was built. Independent hashes/preflights confirm both
pinned Phase 09 core binaries and media remain unchanged. Further builds use
separate observation/isolated directories.

Phase 09 Plan 09-05 has independent roadmap scope and is prepared offline.
Its stale manifest witness entry names the Python smoke helper, not the native
state executable. The old manifest is preserved; a fresh owner-only manifest
and overlay under local/qualification/phase09/task01-input-compat-* pass strict
no-launch preflight. No Phase 09 frontend launched. After runtime fixes and
review settle, commit only scoped repairs, refresh/probe the isolated native
witness metadata, then continue the fresh actual compatibility/import/suffix
route. Preserve all pinned inputs and foreground-free acceptance.

No user action is needed while these authorized in-scope repairs continue.
Root owns global state/roadmap; the CPU diagnostic executor has returned.
The Phase 08 process-local input executor owns the remaining harness repair.
Phase 10 and shipping/closeout have not started. Continue this autonomous run
until a real authority, resource, scope or acceptance decision remains.

## Autonomous Run Update (2026-11-10): Actual No-focus Compatibility Passed

[Task 09-05-01 evidence](phases/09-last-blade-2-and-safe-progress/09-05-01-INPUT-COMPATIBILITY.md)
records a fresh actual pass at CPU repair source 5a4fcae5 and its frozen helper
digest: all 1,214 inputs, exact neutral save/halt, distinct-process import and
independent suffix/state/video/audio/time comparisons. The no-focus run took
50.86 seconds under existing per-process caps, used no activation, and left no
owned frontend process. Its strict no-launch receipt validator passed. The
first sandboxed launch aborted in AppKit registration before guest execution;
its failed receipt/crash evidence remain preserved. The identical bounded
command passed through scoped unsandboxed execution, matching the existing
Cocoa sandbox lesson. This does not identify every older progression stall.

The current compatibility receipt remains valid at its recorded source/helper
identity. The source/helper freeze is released for Phase 08's process-local
input repair; those upcoming helper edits will require fresh Task 01 evidence
AFTER review and final source freeze, before route/audio and SRAM Tasks 02/03.
Do not rerun Task 01 repeatedly while shared helper edits are still pending.
Plan 09-05/FRONT-04/Phase 09 remain incomplete, and Phase 10 has not started.

The Phase 08 input executor owns qualify_local_boot.py, retroarch_smoke.py and
related tests; CPU source remains settled and committed. Its offline prototype
round-trips frozen active masks for all ten cold case roles. The implementation
must preserve the actual frontend's ready-relative coin/start and observed
neutral origin, and retain the established observed-input-prefix audio control
replay. Native script row one and frontend readiness are separate epochs.
No source or acceptance change is authorized merely by an equivalent-looking
mask array: actual observed sample/frame, capture, common-history and cleanup
gates still apply. A read-only host-compatible CoreGraphics screen-capture preflight reports
access granted; no OS permission was requested or changed. Recovery still
needs its actual owned-window notification/OCR result. No keyboard injection
is used by its two-child load/retry path. No user action is needed while
implementation continues.


## Continuity after host-pacing approval (historical; superseded below)

The active named step remains Phase08 execute, Plan08-06, Task08-06-02. Task01
and every other completed plan stay completed; Phase08 itself is not complete.
The installed summary-presence index reports no missing summaries, but the
08-06 summary is partial/blocked, but the owner has approved the exact private
VSync exception. Implement and validate that policy without asking again. Do not
skip Task02 or start phase acceptance solely from that index.

No frontend process remains (scoped read-only PID check passed). Global
background preference, live/failed/prototype files, original input bindings,
optimized core pin and decision proposal were read and checked. Context may be
cleared if this checkout and ignored local qualification/core/media/capture
files are kept; a fresh clone lacks the private evidence. Native tool sessions
listed historically are complete and must not be resumed as live work.

During the previous decision pause, Phase09 read-only preparation identified that the base saved
execution.env does not match the latest Task01 manifest. Use the matching
same-stem overlay or a fresh overlay, never silently mix roots. A draft
`build/phase09/allocate_fresh_manifests.py` is syntax checked but NOT executed;
it allocates new route/audio/input-compat roots and source-bound manifests from
the established input template only after final shared-helper freeze. It does
not replace old manifests, inputs, pins, outputs or execution.env. Strict-load
both new route/audio manifests before launch. Task01 no-focus actual export/
import/suffix and its strict validator precede Task02 route→binding prepare→
audio→binding finalize, then Task03 continuation/policies and strict validators.
Preserve all previously approved caps/source/selector/state/PCM predicates and
first-call scoped Cocoa context; never repeat a known sandbox abort first.

Continue the approved policy in this chat or run
`$gsd-autonomous --ws cpu-bus-diagnostic-sdk-alpha` to continue the same
Task08-06-02 branch and Phases08–10 only (999.1 remains excluded). The explicit approval
covers only the exact conditional proposal followed by fresh evidence; it does
not pass unknowns. The earlier decision wait is resolved.
After actual completion, reconcile/check all Phase08 summaries, then installed
aggregation → verify:post validate-phase/Nyquist and secure-phase/security gate
→ execute:post code review/disposition → manifest-gated regression step → fresh
verifier/fingerprint/status → roadmap. Current manifest excludes regression,
partial-wave and gap-closure steps; requery installed hooks when resuming.
The separate DEL-07 actual published/downloaded delivery gate remains Pending
through phase verification and has no circular dependency on phase acceptance.


## Plan 08-06 execution complete; Phase 08 gates remain

At current source `450f88ae`, Task 08-06-02 completed its fresh production
campaign and same-source recovery continuation. The full campaign exited 0 in
1,261.133 seconds with all ten visual cases, four audio routes, and an empty
owned-frontend set. Recovery exited 0 in 17.792 seconds and also left no owned
frontend. The final recovery receipt is
`local/qualification/phase08-zip-0b5664fe9cf54ea188bc98048d45e032.json`;
the full campaign report and receipt details are in the linked Plan 08-06
summary and live execution record. The exact retained-evidence validator passed
with output `Phase08 retained evidence validation: pass; no frontend or core
launched`. The focused replay suite passed 19 tests in 1.690 seconds. Older
failed results remain unchanged.

The Plan 08-06 completion `reconcile` and `check` both pass with an empty
`requirements-completed` list. Read-only execute-stage checks pass for all 15
Phase 08 plans, and the installed plan index sees 15 summaries with no
incomplete plans.

Task 08-06-01 and Task 08-06-02 are complete; Plan 08-06 execution is complete.
This does not complete Phase 08: all six requirements remain Pending until
installed phase-level verification, and DEL-07 remains Pending for separate
publication evidence. Keep milestone state executing with 19/20 plans complete
and zero completed phases.

Next: run the installed Phase 08 aggregate/reconciliation, then validate-phase
for Nyquist, secure-phase for security, execute:post code review/disposition,
the applicable manifest-gated regression, and a fresh verifier/fingerprint/
status check. Refresh Phase 09 Task 01 only after the shared helper source is
frozen and reviewed. The authorized autonomous scope is Phases 08, 09 and 10;
future backlog 999.1 is excluded. No user action is needed while root continues
this run. Keep this checkout and its ignored qualification/build evidence; a
fresh clone does not contain the private fixtures, receipts, captures and pins.

## Deferred Items

| Item | Category | Status | Disclosed |
|------|----------|--------|-----------|
| Phase 08 UAT partial (`08-UAT.md`, 0 pending scenarios) | uat_gaps | deferred | 2026-12-12 |
| Phase 08 vendored YMFM unused-parameter warnings | deferred_items | deferred | 2026-12-12 |
| Phase 08 Plan 13 full-suite identity-context failure | deferred_items | deferred | 2026-12-12 |

## Operator Next Steps

- Start the next milestone with /gsd-new-milestone
