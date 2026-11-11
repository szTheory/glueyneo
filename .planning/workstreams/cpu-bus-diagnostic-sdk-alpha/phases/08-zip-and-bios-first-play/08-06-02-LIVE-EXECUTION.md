# Phase 08-06-02 Live Execution Notes

Date: 2026-11-10. This is an incomplete diagnostic record; it does not accept
the ZIP route or complete Task 02.

## Latest repaired-source acceptance evidence — 2026-11-11

Fresh source `3eea675d` passes the complete cold campaign (1,359.431 seconds),
all fourteen RSS records, same-source recovery-only notification/retry/sentinels
(total 31.578 seconds with bounded notification foreground), and the exact final
retained validator. Every owned frontend is closed. Full current paths and
limits are recorded in [08-06-SUMMARY.md](08-06-SUMMARY.md#final-repaired-source-evidence-refresh--2026-11-11)
and scoped STATE. Phase 08 still awaits installed goal/UAT and separate
publication admission. The failed `ed85a65a` run and its diagnosis below are
retained unchanged and superseded as current evidence.

## Current resumption and sampled-memory repair — 2026-11-11

The desktop is now unlocked/on console. At source `ed85a65a`, a fresh
background audio probe passes in 93.771 seconds, followed by all ten cold
visual cases and four audio roles in 1,324.878 seconds. Strict saved-scene
validation passes. The approved recovery-only notification check, valid retry
and save/input sentinels pass in 11.161 seconds. Every owned frontend is closed.
Exact new records and the before/after immutable-pin checks are in the scoped
[STATE](../../STATE.md#active-autonomous-resumption--2026-11-11).

Final retained-receipt validation still fails: one of fourteen raw RSS records
is unavailable after 293 positive samples; thirteen measured normally. Its
failure is `invalid_owned_process_readback`. The aggregate reports unknown
memory and the outer receipts remain incomplete. Preserve them unchanged.
The failed validator is retained under
`build/phase08-06/retained-validation-failure-e6d2df6eeab3483385a0efb70d043a1d/`.

A tiny owned-child/direct-ps probe reproduced RSS zero before exit became
waitable once in 120 trials; the historical campaign lacks the timestamps
needed to attribute its exact failure. The reviewed sampler repair checks
start identity before zero handling and allows at most 50 ms for positively
confirmed non-reaping exit. It never counts zero as RSS. Live or late exit,
changed identity and absent prior measurements remain failures. Baseline
class ablation fails both driving regressions; the repaired class passes.
The exact final smoke and LB2 contract suites pass, and independent review
finds no confirmed defect. Repaired real-child probes had no failures but did
not exercise extended grace, so they are diagnostic only.

See [the debug record](../../../../debug/phase08-owned-rss-exit-race.md) and
ignored `build/phase08-06/rss-sampler-diagnosis.md`, `rss-repair-review.md` and
final regression logs. After committing the repair and exact source provenance,
use fresh identities and outputs for the narrow actual check and cold campaign.
The old scene/recovery passes do not complete current acceptance after a shared
source change. No guest schedule, player default, criterion or cap changed.

## First actual process-local attempt

- Source HEAD: `e02a869f`.
- Route: one `--frontend-audio-only` ZIP boot, using the frozen 3,600-frame
  schedule. The command returned `active_scene_frontend_incomplete` after
  10.61 seconds. It reached the frontend startup-ready observation, then
  failed while preparing the first Coin replay, before BSV playback, P1 Start,
  the active origin, capture, or audio evidence.
- Cleanup: RetroArch process count was zero both before and after the attempt.
  No OS permission or setting changed.
- Outer incomplete report: `local/qualification/phase08-zip-4c55dcd6c5af181a5b19e67142521845.json`
- Captured CLI output: `build/phase08-06/first-audio-4c55dcd6c5af181a5b19e67142521845/stdout.log`
- Bounded inner trace: `local/qualification/phase06/run-7800c4f86a13446aa3dc5be37e008c6c/frontend-audio-trace.json`
- Inner failure: `SmokeBlocked`, stage `input`, reason `process-local replay exceeds its private byte limit`.
  The outer report used the generic `frontend_input_authority_unavailable`
  label; this failure was not an OS input-permission problem.

## Cause and repair

The private replay cap remains 2 MiB (`2,097,152` bytes). A two-port BSV
record is 260 bytes, plus its 40-byte header. Coin and Start each currently
request 8,192 callback masks, so their files require
`40 + 8,191 * 260 = 2,129,700` bytes, exceeding the cap by 32,548 bytes.

Build each held startup replay from the existing active-frame horizon instead:
3,600 rows plus the neutral bootstrap. Each file is then
`40 + 3,600 * 260 = 936,040` bytes. Keep the 2 MiB cap, 3,600 active frames,
202,752 frame clocks, requested event rows, and per-boot timeout unchanged.
Add a regression that sends both startup programs and the unchanged 3,600-row
active program through `write_private_bsv_replay`, verifies byte bounds and
mask placement, and confirms the dense L3 observation rows. Also classify
process-local ZIP input failures separately from unavailable host keyboard
authority; the existing inner trace retains the bounded concrete reason.

## Repair and verification status

The new focused regression has valid RED evidence at
`local/qualification/08-06-02-RED-EVIDENCE-startup-bsv-size-2beaced6a61c404b8987659d4c623af2.json`.
The bounded startup-mask producer and process-local failure classification are
now implemented in the working tree. Coin, Start and active schedules each pass
through the real private replay writer in the new serializer regression; the
2 MiB limit and active schedule remain unchanged. The full
`test_retroarch_smoke.py` module passed 310 tests with one existing skip in
12.817 seconds. The legacy authority-label and new process-local-label tests
passed together, and the scoped diff check is clean. Independent review found
no issue. The failed report, CLI log and inner trace above remain unchanged.

## Second actual attempt and origin repair

After source commit `5b6eeb30`, the dedicated observation core was refreshed
and passed the exact Phase 09 pin preflight before and after its build. The
fresh one-boot ZIP audio-only attempt ran for 75.644 seconds and reached the
active observation stage. It failed strict frozen-schedule validation because
the first active transition arrived two guest input samples after its expected
offset from the first neutral origin. No capture or audio evidence was
accepted, and no threshold or event timing changed. RetroArch was absent both
before and after cleanup.

- Outer incomplete report: `local/qualification/phase08-zip-8e7303b993e8234bb7e1ecfa094fb7bc.json`
- Captured CLI output: `build/phase08-06/first-audio-8e7303b993e8234bb7e1ecfa094fb7bc/stdout.log`
- Bounded inner trace: `local/qualification/phase06/run-f7d1e99b6ef04da18121de0350181ba4/frontend-audio-trace.json`

The cause was host work between choosing the neutral origin and registering
the 3,600-row replay while the guest remained unpaused. The in-progress repair
pauses while Start is held, waits for stable paused callbacks, halts Start and
uses one verified neutral frame advance as the origin. It installs and
acknowledges the active replay while paused, checks that core-frame count stays
stable through registration, then resumes. The regression models serialization
and acknowledgement latency that advances two frames unless paused, preserves
the 3,600-frame horizon, and asserts the first frozen event remains at origin
plus 3,002 samples. The focused regression and full
`test_retroarch_smoke.py` module pass; the module ran 310 tests with one
existing skip in 11.975 seconds. Independent focused review found no
substantive issue. Source commit `2c439374` includes this repair.

## Third actual attempt after origin repair

After source commit `2c439374`, the observation core was reconfigured and only
`glueyneo_libretro` was rebuilt. Exact Phase 09 pin preflight passed before and
after the build, and the pinned core/input domains remained outside both build
directories. The fresh ZIP audio-only run returned after 122.829 seconds at
the existing 120-second frontend bound. It observed the first two frozen
active transitions at their exact expected offsets, then failed while waiting
for the next sampled-video observation. RetroArch was absent before and after
cleanup. No capture, audio result, or accepted RSS measurement was produced.

- Outer incomplete report: `local/qualification/phase08-zip-d374b4cffcb34cbfb800211c13a45c40.json`
- Captured CLI output: `build/phase08-06/first-audio-d374b4cffcb34cbfb800211c13a45c40/stdout.log`
- Bounded inner trace: `local/qualification/phase06/run-c2ed53d57391471381228229d9e34f15/frontend-audio-trace.json`

The paused Start-to-active handoff and first two strict input transitions work.
The bounded trace shows a missing sampled-video record at the next odd event
boundary; this is consistent with the logger's prior behavior of honoring a
dense L3 request only on even successful-video sequences. The run also had
high aggregate host load and a read-only process snapshot showed unrelated
CPU-heavy work, but those observations do not establish host contention as the
failure cause. RetroArch was absent after cleanup and no unrelated process was
stopped. The 120-second cap and frozen 3,600-frame schedule were unchanged.

## Fourth actual attempt and video-row diagnosis

After the same-cap retry, the owned trace showed the same sparse
video-observation gap at an odd event boundary while input samples remained
on the frozen schedule. All four transition samples are present in the
bounded trace, but only the first three events were accepted because the
pre-event old-mask video witness for the fourth transition was never emitted.
The input schedule itself reached its frozen terminal row with no mask
mismatch. This distinguishes the failure from the earlier host-load
hypothesis: the observer skipped a requested odd-sequence V row, so the
existing strict pre-event video gate correctly remained unsatisfied.

- Outer incomplete report: `local/qualification/phase08-zip-812859a58dda479b9a790c45528c011d.json`
- Captured CLI output: `build/phase08-06/first-audio-812859a58dda479b9a790c45528c011d/stdout.log`
- Bounded inner trace: `local/qualification/phase06/run-a383eea3cf9c4ce5b78b4750c8fb0042/frontend-audio-trace.json`

The justified repair keeps both old-mask and new-mask video gates, offsets,
input masks, emulated time, replay horizon, and observation caps unchanged. In
the opt-in observer build, each requested L3 callback now emits a V row, and
the active process-local movie requests L3 on its existing event/capture
windows plus the terminal row. No additional input polling or guest frame is
introduced. The frozen visual windows cover 181 merged active rows; a
conservative record estimate under the production 8,192-frame frontend limit
is 501 of 1,024 records and below the 128 KiB log cap.

Verification after this source change:

- `cmake --build build/local-frontend-observations --target mvs_observations_test --parallel 2` completed successfully.
- `ctest --test-dir build/local-frontend-observations -R '^mvs_input_observations$' --output-on-failure` passed in 21.44 seconds, including odd-sequence L3 V rows and the unchanged record-exhaustion guard.
- `python3 -B tests/libretro/test_retroarch_smoke.py InputOnlyReplayTests` passed 9 tests.
- `python3 -B tests/libretro/test_retroarch_smoke.py` passed 311 tests with one existing skip in 15.317 seconds.
- `git diff --check` passed.

Task 02 remains incomplete. The fresh observation core must be committed and
rebuilt with current metadata, pass the exact no-launch Phase 09 pin preflight,
and then pass a fresh bounded ZIP audio-only run plus strict receipt
validation before the authorized visual/control/recovery campaign proceeds.

## Fifth attempt: frontend complete, replay comparison failed

At source `d7e70f06`, exact Phase 09 pin preflight passed before and after
isolated observation-core configure/build. The actual ZIP frontend completed
successfully with exit 0, all four frozen event transitions and 201 bounded
observations. It reached the full horizon without either prior video wait.
The subsequent isolated native replay child failed, leaving the overall
receipt incomplete at binding. Audio and RSS remain unknown in that receipt;
the frontend sampler's local measurement alone cannot promote them.

- Outer incomplete report: `local/qualification/phase08-zip-6ca7543ba88c4e0aacc43138bacfe40e.json`
- Inner trace: `local/qualification/phase06/run-b1e11beba4c04f848f7577e4a4d0a4fe/frontend-audio-trace.json`

The replay wrapper previously discarded stderr, process termination details
and the worker's Python exception. Bounded private diagnostics now distinguish
worker exit, signal, timeout, invalid output and output-budget failure. They
retain a capped stderr tail and the first native callback failure; public
error strings stay finite. The existing 180-second replay, 8,192-frame,
256 KiB combined-output and 1 MiB request limits remain unchanged. Independent
review found no substantive issue in that diagnostic patch.

After a server restart, read-only process checks found no surviving RetroArch
or replay worker, and no completed result for the planned replay. A fresh
diagnostic reused the retained actual invocation, matching read-only preserved
core and hash-checked normalized bundle, without opening RetroArch. It failed
at the first input callback: the replay host rejects valid player-two queries,
while the current adapter polls both pads. The detailed failure stays private:
`local/qualification/phase08-retained-replay-fa26c497cee24f33bb2c068670f43f6b/diagnostic.json`.

The repair answers valid player-two queries neutrally in this P1-only evidence
lane, independently of P1 controls. Unsupported ports/devices/indices/keys
remain rejected, and the diagnostic L3 input remains neutral. The original C
consumer fixture now queries all player-two game keys plus L3. Before the
repair its isolated subprocess failed as expected; after the repair the full
`test_frontend_replay.py` suite passed 19 tests in 1.313 seconds. No core or
frozen schedule changed. A second retained native replay is saved at
`local/qualification/phase08-retained-replay-ffef78898e234a6fb42974db41cad775/`;
the native replay passed in 82.122 seconds, including complete callback PCM
and frame sample counts. Focused independent review found the P2-neutral fix
correct and the compiled consumer regression meaningful. This diagnostic does
not rewrite or accept the earlier failed receipt. Next, commit the settled
harness, safely refresh core metadata and run fresh source-bound qualification.

## Full campaign at 27df7ffe: audio passes, historical config gap

The fresh serial production campaign passed all four audio traces (normal
action, omitted-fire control, muted action and disabled action) and their
paired control checks. The first cold visual case completed its frontend run
and all six captures passed native RGB replay. Its later historical-config
gate rejected the receipt, so the remaining nine visual cases and recovery
did not run. The command ended after 710.44 seconds; the frontend process set
was empty. This remains an incomplete attempt, not Phase 08 acceptance.

- Invocation/preparation/logs: `build/phase08-06/full-campaign-d3402dda102a4927b98d1b4672749c5b/`
- Outer report: `local/qualification/phase08-zip-868bc675103c44afa44752eda07380f8.json`
- Rejected visual record: `local/qualification/phase06/run-2fa583925469495c9ab86fecd0e70d95/frontend-case.json`

Read-only comparison against the hash-verified frozen calibration report
isolated the difference: today's config includes ten exact P2 keyboard
bindings, while the accepted older P1 baseline predates them. Other additions
were already covered by the explicit save-safety/process-local policy. The
compatibility checker now retains its existing comparison and permits one
additional process-local comparison only after verifying every value in that
fixed P2 map. It removes only those ten fields for the legacy comparison;
the complete current configuration identity remains recorded and bound.
Sampled input history, neutral P2 native replay, video, network settings and
every capture predicate retain their checks. No frozen contract was edited.

The regression fails on the legacy config shape before the repair and passes
after it, including changed/missing P2 fields and changed-video rejection.
The first test invocation named the wrong existing class and failed discovery;
that is diagnostic setup, not RED evidence. The corrected test failed its
intended assertion before the implementation change. All 21 affected
config/ZIP/recovery tests then passed, and the retained real visual config
and exact input gates passed read-only reevaluation. Focused independent
review found no unintended acceptance widening. The earlier failed record
was not rewritten or promoted. A new current-source campaign is still needed.

## c7258d60: background throughput and explicit activation assistance

The next fresh campaign passed normal audio, then the omitted-fire frontend
hit its unchanged 120-second deadline after 3,450 callbacks. No runtime fault
or observer-cap exhaustion was logged; the final successful video witness was
3,424. The command returned after 301.348 seconds including the earlier
normal/native trace, and cleanup left no RetroArch process. No outer Phase 08
report was produced at this early control failure; its absence is explicit.

- Invocation/log/completion: `build/phase08-06/full-campaign-46c59088d6174496ac50e63192b7a513/`
- Failed control trace: `local/qualification/phase06/run-9fbbbba29d5a49e69adee4487bc6376d/frontend-audio-trace.json`

Read-only process attribution found unrelated host work; no process was
stopped or priority/OS setting changed. Host load was substantially elevated,
and the owned frontend was backgrounded. These are observations, not proof of
one exclusive cause. A separate diagnostic used the exact saved prefix/core
and the existing guarded native owned-PID activation helper, without keyboard
posting. It completed in 110.293 seconds under the same deadline; activation
was confirmed, and cleanup left no frontend. This is activation-assisted
diagnostic evidence, not a foreground-free result or full qualification:
`local/qualification/phase08-activation-diagnostic-de503d1429424a178a01ec9f71e582ad/diagnostic.json`.

The Phase 08 ZIP caller now explicitly requests this assistance. After the
first observed V, the runner uses the existing exact-PID AppKit helper,
records the method/confirmation in its private result and fails closed if
confirmation fails. The default remains off; the separate Phase 09 no-focus
compatibility launcher is unchanged. Inputs, masks, emulated timing, caps and
all scene/audio predicates remain unchanged. Regression coverage exercises
both cold and replayed paths with assistance off, confirmed and rejected,
including no keyboard owner/preflight and ordered cleanup/RSS handling. Its
intended assertions failed before implementation; the full smoke module then
passed 311 tests with one existing skip in 15.855 seconds. The 21 affected
qualification tests passed in 3.357 seconds. Independent review closed the activation change without further findings; failed confirmation is also retained in the private diagnostic.


## Recovery integration and current native capture backend

A frontloaded review found that recovery still wrote the legacy keyboard config,
which could never equal the complete visual process-local config identity. Its
explicit process-local mode now requires a full SHA-256 config identity and
writes/validates that same config in isolated per-child directories. Standard
input is closed for both recovery children. The missing-SM1 child uses the pinned
frontend's existing `--load-menu-on-error` option before core/content arguments;
it does not add a network content command. Cleanup requests termination only of
the unreaped owned PID before the existing bounded reaper and group sweep.

The installed SDK rejects the retired CGWindowListCreateImage API. A separate
ScreenCaptureKit interpreter experiment compiled but aborted at runtime; the
cause remains unknown and that experiment was retired. Current capture uses a
small synchronous Swift selector to check the existing capture grant, select a
visible regular window for the exact owned PID, and bound its pixel geometry.
The system screencapture tool captures only that returned window ID. Selection
and capture share the original 12-second deadline; no permission request,
interactive capture, clipboard operation or OS keyboard posting was added.
Readiness polling retains distinct attempts inside that same deadline. Existing
PID/start, foreground, fixed-text OCR, PNG geometry/hash and neutral retry guards
remain mandatory. An aggregate retained-PNG limit is checked before success;
over-budget rejected PNGs are removed while a small private failure record keeps
the observed size, bound and reason. Timeout-written oversized files receive the
same disposition. This is bounded failed-data handling, not removal of failed
results to obtain acceptance.

Actual recovery diagnostic at the preserved c7258d60 observation core with the
current host changes passed in 7.546 seconds: fixed SM1 message recognized in the
owned window, distinct valid retry with neutral video, unchanged sentinels, no
service errors and empty frontend set after cleanup. This is component evidence
only, not a Phase 08 receipt or promotion of any failed campaign.

- Passed diagnostic: `local/qualification/phase08-recovery-diagnostic-da37758dcc4645938b081e6d87ac7f71/diagnostic.json`
- Earlier failed diagnostics remain under `local/qualification/phase08-recovery-diagnostic-*`; no failure was rewritten.
- Private native compile/runtime logs remain under `build/phase08-06/`.

Regression coverage includes exact config identity, closed stdin, isolated
savestates, invalid-only menu option ordering, owned termination, delayed and
never-visible notifications, selected-window ownership, SDK compilation guard,
aggregate PNG bounds and success/timeout oversized-output rejection. The final
review and full offline verification are recorded immediately below before the
source freeze. A fresh full campaign must still cover all audio/control roles,
ten cold visuals, recovery, sentinels and sampled RSS at the final source.

Primary reference for the frontend option is the pinned
[RetroArch 1.22.2 source](https://raw.githubusercontent.com/libretro/RetroArch/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/retroarch.c)
(option registration and CLI flag handling). The installed SDK and local
screencapture usage establish this host helper's API/tool shape; no broader
platform support is claimed.

Final affected verification after the last source change: full smoke module
318 tests, one pre-existing skip, passes in 14.542 seconds; affected qualification
29 tests pass in 2.954 seconds. The expected report-write negative test prints its
failure message while the suite succeeds. An initial targeted invocation omitted
the smoke module's import path and failed discovery; the corrected invocation
passed. Independent review closed activation, recovery and capture changes. Its
last evidence-consistency warning is repaired: rejected over-budget attempts
become unknown with no witness, and retained passing attempts must still have
existing hash-matching captures. Completion-contract reconcile/check pass with
no completed requirements. No Phase 08 acceptance claim is made by this commit.


## 22a668e8 full campaign: pre-script input contamination

Fresh full campaign ended incomplete after 517.268 seconds. All four audio
routes passed native replay and paired controls. The first cold visual failed
before readiness/startup input playback: sample 29 changed from neutral to
0x100 (P1 C), while the owned frontend was confirmed foreground. No scripted
input event or screenshot had occurred; the frozen runner correctly rejected
the unexpected mask. The log does not identify the physical source of this
press. Cleanup left no RetroArch process. The failed core and complete private
outputs are preserved; no predicate or mask tolerance was weakened.

- Invocation/log/completion: `build/phase08-06/full-campaign-7624a97d087349adb605174269120673/`
- Incomplete outer receipt: `local/qualification/phase08-zip-36169fc47fac402fba65b80f3efe57e1.json`
- Failed visual: `local/qualification/phase06/run-3e749743c0f94651a316875652cf6f84/frontend-case.json`

The process-local lane retained normal keyboard game bindings, exposing the
unscripted boot interval and replay handoffs to unrelated key state. The narrow
repair unbinds those game/diagnostic keys only in process-local configurations;
ordinary keyboard/player configurations retain their bindings. Historical
comparison reconstructs only the fixed original bindings after verifying the
complete neutral map, and continues binding the full actual current config.
Scripted BSV input still supplies both ports and every observed mask remains
strictly validated. The pinned frontend's input wrapper returns BSV keyed input
before consulting host input state, as seen in the immutable
[input driver source](https://raw.githubusercontent.com/libretro/RetroArch/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/input/input_driver.c).
A cold visual diagnostic is the next bounded integration check before another
full campaign; it does not replace any frozen acceptance run.

The neutral-map RED tests failed their intended assertions before implementation.
After the repair, full smoke passes 320 tests (one existing skip) in 14.613
seconds, affected qualification passes 29 in 1.254 seconds, and the LB2 frontend
module passes 234 in 1.957 seconds. These are host-harness regressions, not fresh
actual-game acceptance. Default config output retains its exact old mapping and
Phase 09's separate no-focus config caller does not enable process-local mode.

Independent review closed the neutral-map change without findings. The exact
frozen historical config also passes a generated-current-config comparison
without launching a frontend. Completion-contract reconcile/check and diff
checks pass; all Phase 08 requirements remain Pending.


## 7872cfcb current campaign (running)

The focused cold right-action diagnostic completed in 78.630 seconds with six
captures, exact input-event validation and empty frontend set. Private result:
`local/qualification/phase06/run-7cd7b08e567f4ec1a88c85247096a5dc/visual-diagnostic.json`.
This exercises startup/handoffs/captures, not the complete native RGB or paired
semantic qualification. Phase 09 exact pin preflight passed before and after the
isolated observation build; earlier core pins remain unchanged.

Fresh full qualification is running at this source; all four audio roles and
paired controls have passed, and the ten cold visuals are in progress. No phase
acceptance is claimed before completion and strict retained validation.

- Durable invocation/PID/source/log/completion location: `build/phase08-06/full-campaign-d9f740e6b3a24ad8962c45cc896f1d08/`
- Monitor helper: `build/phase08-06/monitor_campaign.py` with that directory argument.
- Native outer tool session: 3659 while available. Do not launch another campaign
  if the recorded process/PID/start still exists. Preserve HEAD/source unchanged.


## User correction: background launches by default

The user explicitly reported focus stealing as disruptive while doing other
work, and requested background launches unless a specific check truly requires
foreground. This preference is saved in global working instructions and the
project methodology; it supersedes blanket activation assistance. A timeout
alone does not establish a foreground requirement. No new lifetime run limit,
input tolerance, time cap or acceptance change is introduced.

Root verified the exact qualification PID/start/command and sent SIGINT to that
parent, allowing existing cleanup handlers to run. The campaign ended after
1833.223 seconds with exit -2 and an empty frontend set. Four audio roles and
eight cold visual cases completed at 7872cfcb; the ninth was interrupted and the
tenth/recovery did not run. The outer report is absent explicitly. The original
logs/results/core remain immutable. Private stop record and completion.json are
in the existing campaign directory. No completed campaign or phase is claimed.

The production ZIP caller now sets activation false; the existing explicitly
opted-in native helper remains available only for a particular demonstrated
foreground requirement. An existing argument regression now requires background
by default; all 29 affected qualification checks pass in 0.998 seconds. The next
integration check is one cold visual in the background, preserving the 120-second
cap and all sampled input/capture/cleanup checks. Foreground notification evidence
will need its concrete reason stated before any necessary bounded activation.


Background cold visual diagnostic at e1837ae4 completed in 78.975 seconds with
six captures and clean shutdown. Its result contains no activation request;
a PID/command-bound read-only OS check during execution confirms the frontend
was not foreground. This refutes any blanket need to foreground these bulk
runs under the observed host conditions; the earlier isolated timeout remains
preserved and does not establish a focus requirement.

- Result: `local/qualification/phase06/run-6c649f1966244bbba0c414141bc0b1b5/visual-diagnostic.json`
- Private focus readback: sibling `background-readback.json`.
- Current core preserved under the existing content-addressed private pin tree.

The remaining automatic activation is recovery notification observation. It is
being changed to explicit opt-in, default false, before another bulk campaign.
The existing recovery-only continuation can then consume strictly validated
complete scene evidence and run the specific foreground visibility check
separately after its need is explained. Frozen notification/OCR/PID/start and
all other acceptance guards remain intact; no unknown recovery outcome passes.


Notification activation now defaults false in the owned recovery adapter and
factory. Saved-report continuation explicitly propagates an opt-in, and the
production CLI accepts `--foreground-notification` only with the existing ZIP
recovery-only mode. Its help warns that it may take desktop focus. The normal
bulk path cannot set this option. Without opt-in and owned foreground, the
notification outcome is unknown; it cannot pass or promote the outer receipt.
Its complete scene report can still be strictly validated for the later existing
recovery-only continuation. No stale source or partial scene evidence is reused.
The 30 affected qualification checks pass in 3.087 seconds; full smoke/review
results follow before source freeze.

Final full smoke passes 321 tests (one existing skip) in 15.260 seconds.
Independent review found no defect: default-off applies to every normal path,
opt-in is constrained to recovery-only, and strict saved-report validation runs
before service construction. Diff and completion-contract checks pass. A fresh
full background campaign at the committed source is next; no current-scene or
recovery admission is claimed from these host regression checks.


## ce0fdd50 full background campaign (running)

Both active-scene and default recovery activation are disabled. Exact Phase 09
pin preflight passed before/after the isolated observation build. A new complete
bulk campaign is running serially with all frozen audio/visual predicates and
caps unchanged. No --foreground-notification option was supplied. Background
notification may remain unknown, leaving the outer receipt incomplete; only
strictly validated complete frontend scene/audio evidence can feed the existing
separate recovery-only continuation. Explain its specific frozen foreground
visibility criterion before any explicit bounded opt-in.

- Invocation/PID/start/source/log/completion records: `build/phase08-06/full-campaign-d487630c0130406c9ddd6274d0685406/`
- Native outer tool session: 74676 while available. Inspect durable completion
  and exact PID/start before any further launch; never duplicate a live run.
- Monitor helper: `build/phase08-06/monitor_campaign.py` with that directory.
- HEAD/source must remain stable through acquisition and any saved-evidence
  continuation. No current acceptance is claimed while this campaign runs.


## ce0fdd50 completed background acquisition; relative recovery path repair

The full background campaign ended after 1690.039 seconds, exit 0, with no
RetroArch process left. All ten separate cold visual cases, native RGB replay,
scene/composition/action/control predicates and all four audio routes/paired
controls pass. Before changing source, the plan-derived retained scene/audio
validator reread current identities, captures and PCM and passed. This validates
that covered-source frontend evidence; the outer receipt remains incomplete.
The frontend CLI exit is not a final ZIP acceptance gate.

- Incomplete outer receipt: `local/qualification/phase08-zip-14b5743f34f54fc097d90282a4c7c50c.json`
- Complete raw frontend report: `local/qualification/phase06/run-cbb2a6a38b3948719885beb921768091/frontend-report.json`
- Exact plan-derived scene-only validator: `build/phase08-06/validate_scenes.py`

Recovery launched no child. The actual CLI supplied a relative report root;
recovery built a relative scratch/BIOS directory, while launch destination
validation requires absolute paths. The generated config has the same normalized
settings digest as the visuals but fails the absolute-destination check. Earlier
standalone diagnostics used absolute roots and therefore missed this real CLI
shape. No notification, retry or sentinel outcome is promoted from that attempt.

The regression first fails on the relative production root, then exercises a
real config writer/validator round-trip. The wrapper now rejects a symlink run
entry, resolves the existing owned report directory before creating recovery
subdirectories, and fails closed on resolution/creation errors. Identity and
acceptance checks are unchanged. All 31 affected qualification tests pass in
2.569 seconds and focused independent review is clean. The tested core and all
failed outputs are preserved. A short actual production-wrapper background
recovery probe is required before another full current-source campaign. The
prior complete scenes stay covered-source evidence; no helper hash alias or
stale-report promotion is introduced by the repair.


## cb5feca4 production recovery probes and fresh background campaign

Exact Phase 09 pin preflight passed before/after the isolated observation build.
The short production-wrapper probe used the real relative report-root argument
and launched both children successfully. Neutral valid retry, unchanged
sentinels and cleanup pass in the raw producer; notification remains unknown
with activation disabled. The diagnostic process returned 1 because it requested
final validator pass fields even though no notification was measured; that
failure remains unchanged. A read-only component evaluation preserves the
narrow component pass without promoting final recovery. No unchanged native
rerun was used to relabel the result.

- Background probe: `local/qualification/phase08-recovery-production-f5b2ced8ace646bfbcfa68f604de516d/diagnostic.json`
- Derived narrow evaluation: sibling `component-evaluation.json`.

After explaining the specific foreground notification visibility need, an
explicit opt-in production-wrapper diagnostic passed notification, valid retry,
sentinels and final recovery validation in 6.383 seconds; both children cleaned
up, no service error, empty frontend set. Its first error-window foreground
interval remains inside the original 12-second deadline; neutral retry uses no
activation. This is component evidence at cb5feca4, not a substitute for final
same-campaign recovery linkage.

- Foreground notification probe: `local/qualification/phase08-recovery-production-foreground-047f7e88da5e4d4ab5721707df09441a/diagnostic.json`

A fresh full background campaign is now running at cb5feca4. No foreground opt-in
was supplied. The prior full scene evidence stays immutable at ce0fdd50. After
current scenes/audio validate, use the existing strict recovery-only continuation
to bind current saved frontend evidence and a separately explained bounded
notification check. Keep HEAD/source stable until both finish.

- Durable invocation/PID/start/source/report/log/completion records: `build/phase08-06/full-campaign-26750e22cda3450ca053068b26902881/`
- Native outer tool session: 47282 while available. Inspect durable completion and
  exact PID/start before any further launch; do not duplicate a live campaign.
- Monitor: `build/phase08-06/monitor_campaign.py` with that exact directory.


## cb5feca4 background throughput and measured optimized-build remedy

The next Debug campaign ended after 347.671 seconds: normal audio/native PCM
passed, then omitted-fire hit the unchanged deadline after 4462 callbacks,
52 short of its 4514 callback horizon. No core fault or observation-cap failure
was present, no attributable/frontend process remained, and no outer receipt
was created. A read-only private CPU/elapsed snapshot found host load near
17–20 on 18 logical CPUs. No unrelated process, priority, OS setting or focus
was changed. The timeout remains preserved and does not authorize activation.

- Invocation/log/completion/private process timing snapshot: `build/phase08-06/full-campaign-26750e22cda3450ca053068b26902881/`
- Failed control trace: `local/qualification/phase06/run-586104887f614daeb8175d615cbf2ed9/frontend-audio-trace.json`
- Normal reference trace: `local/qualification/phase06/run-1efb80f782b044d1ae08f04c8ee08be5/frontend-audio-trace.json`

The observation qualifier used the existing unoptimized owned-debug preset.
An isolated prototype uses the existing owned-release preset at
`build/local-frontend-observations-release`: Release, observations ON, owned CPU
optimization RELEASE, sanitizer NONE. It does not overwrite the Debug tree or
Phase 09 pins. Exact pin preflight passed before/after this build. No dependency,
input, frontend setting, guest clock, predicate, deadline or resource limit
changes. Importer/native qualifier stay Debug.

Bounded comparison on the same admitted input and sampled schedule matches
120-frame state bytes, RGB, full prefix PCM and per-frame audio counts. Prefix
CPU time improves about 4x (host-specific diagnostic, not a general performance
claim). The Release core also reproduces the entire retained 4503-frame Debug
PCM stream exactly in 30.293 seconds. A separate raw input/cycle trace extraction
was unavailable because the replay helper retains no such stderr stream; its
failed extraction assertion and limit are recorded, not relabeled as equality.
The compiled observation contract separately passes.

- Comparison workers/summary/trace limit: `local/qualification/phase08-profile-comparison-2b467330e43c4cabb24eb794be628b6d/`
- Nine Release CTests pass in 9.87 seconds: owned CPU semantics/timing/isolation/
  faults/state, MVS observations and libretro ZIP/callback/audio contracts.
  Build/test logs remain in that isolated build tree.

Independent review found no frozen Debug-only acceptance requirement. The
profile switch must use a separate exact build/read path and cache/freshness
checks. Every fresh actual run binds that optimized core hash; Debug reports
must not be mixed with it. Source/ABI/state policy and all frozen criteria stay
unchanged. Profile wiring/regressions are under implementation before a fresh
background one-boot check and complete qualification.


Optimized observation profile wiring is implemented and independently reviewed.
The builder and current-core reader both use the separate existing Release
profile; a bounded cache reader requires the exact four profile facts before
build/current lookup, and duplicate/missing/wrong fields fail closed. Existing
Ninja source/header/configure freshness remains required. Build parallelism is
explicitly two. The non-observation/importer/qualifier path remains Debug.

Five targeted profile/real-CMake freshness regressions pass in 1.322 seconds,
and all 31 affected qualification checks pass in 2.803 seconds. Independent
review found no concrete defect, and diff checks pass. The next current-source
steps are a fresh exact optimized build/compiled contract run and the original
omitted-fire input schedule as one actual bounded background diagnostic. No
Release frontend qualification is claimed from the prototype or unit checks.


## 6f7142e6 optimized current-source control pass and full campaign (running)

The actual production optimized builder and read-only current-core lookup pass
with one identical artifact hash and the guarded profile. Exact Phase 09 pin
preflight passes before/after the isolated build. The exact rebuilt artifact's
nine compiled CPU/protocol/ZIP/audio/observation checks pass in 14.36 seconds.

The original omitted-fire scripted input was then exercised as a new actual
background diagnostic using this optimized core. It completed in 77.535 seconds
under the unchanged 120-second cap, with sampled-input/callback/horizon checks
and clean frontend shutdown. The older Debug normal trace supplied scripted
input data only; no Debug receipt, PCM or capture was admitted as Release evidence.
This diagnoses throughput headroom without focus, priority or OS changes.

- Actual control diagnostic: `local/qualification/phase06/run-5a9a51a43f6d4ca2a14eb02d2e9369f5/optimized-control-diagnostic.json`

A fresh full optimized background campaign is now running. It must independently
acquire every frozen cold visual/audio/control case at this exact source/core;
no prior Debug/prototype/diagnostic receipt substitutes. Recovery activation
remains default-off. After complete current frontend validation, the existing
recovery-only continuation can bind the final required notification evidence
through explicit bounded opt-in explained beforehand.

- Durable invocation/PID/start/source/report/log/completion: `build/phase08-06/full-campaign-59f1655118484bcf9c435e1445d2c251/`
- Native outer tool session: 54543 while available. Check exact PID/start and
  durable completion before any launch; do not duplicate a live campaign.
- Monitor helper: `build/phase08-06/monitor_campaign.py` with that directory.
- Keep HEAD/source stable through acquisition and any saved-evidence recovery.


## 6f7142e6 visual timeout and pending host-pacing decision

The optimized full campaign finished after619.772 seconds, exit1, with all four
audio/native/control routes passing. First visual timed out at4492 callbacks,
lastV4486, five captures, no runtime fault and empty frontend cleanup. Active
replay installation at18.335 seconds and first capture at118.242 seconds place
the dominant delay in active visual progression rather than startup/capture
work. The original receipt and every failed output remain incomplete.

The one-setting private `video_vsync=false` instrumented diagnostic completed
in79.085 seconds with six captures; all six match native RGB replay. Exact core/
source identity, canonical one-setting delta and identical active BSV bytes are
verified. The current frozen-config guard intentionally rejects it. It is not
acceptance evidence and no production policy has changed. Independent review
requires an explicit owner decision before admitting this host-pacing delta.
See [the concrete proposal and source/uncertainty record](08-HOST-PACING-DECISION.md).


## Owner approved the test-only host-pacing exception

At 2026-11-11T02:37:18.186113Z the owner explicitly selected the recommended test-only VSync
exception. Implement only the approved private process-local false setting,
keep normal player defaults true, bind full actual configuration/source/core
identities, retain every original guest/input/image/audio/120-second criterion,
and acquire fresh complete evidence. Approval is not a pass or permission to
rewrite old receipts. No renewed per-field permission is needed for this policy.


Approved VSync policy implementation is complete. Private process-local configs
write/require false; ordinary/Phase09 configs retain true. Missing, duplicate,
true and other private VSync values reject. Historical transfer reconstructs
only the known old true line and existing explicit input/safety policy while
binding the full actual false config. Frozen files/hashes stay unchanged.

Focused RED assertions failed before the repair. After the final source change:
full smoke322 tests (one existing skip) pass in18.361 seconds; affected
qualification31 pass in2.144 seconds; LB2 frontend238 pass in4.202 seconds.
Expected CLI-negative usage/report-write messages remain negative test output.
A real generated production config matches the exact frozen baseline through
only the approved transfer. Independent review is clean, including normal/
Phase09 defaults, strict private values and rejection of unrelated config deltas.
Next: source freeze, exact isolated build/pin checks, one production background
visual/native check, then every fresh original acceptance case. None of these
host regressions or the approval promotes an old receipt.


## 450f88ae approved production profile: full campaign launch (superseded below)

The exact rebuilt optimized artifact passes production builder/readback and nine
compiled CPU/protocol/ZIP/audio/observation checks in7.10 seconds. Exact Phase09
pin preflight passes before/after the isolated build. The genuine production
background visual case, without instrumentation, completes in77.679 seconds,
retains all six captures and cleans up. Strict actual config transfer to the
frozen baseline, input event validation and six cold native RGB matches pass;
native comparison takes18.220 seconds. Normal player defaults remain true.

- Production diagnostic: `local/qualification/phase06/run-75cf9ea2df54457594b11ba1e96b0d26/visual-diagnostic.json`
- Config/input/native validation: sibling `production-native-validation.json`.
- Exact optimized core preserved under the existing content-addressed private pins.

The fresh complete acquisition launched at450f88ae with approved private VSync
false and default-off activation. All original thresholds and120-second boot
caps remained unchanged; no prior prototype/Debug/diagnostic receipt was used.
The final campaign and recovery result appears in the closure section below.

- Durable invocation/PID/start/source/report/log/completion: `build/phase08-06/full-campaign-2a0be30d90944633a7f05925adb3c736/`
- Native outer tool session:82481 (historical launch session; see completion
  records below).
- Monitor helper: `build/phase08-06/monitor_campaign.py` with that exact directory.


## CURRENT450 campaign and recovery closure

At source `450f88ae`, the fresh production full campaign completed in 1,261.133
seconds with exit code 0 and an empty owned-frontend set. All ten visual cases
and four audio routes passed under private process-local `video_vsync=false`;
normal player defaults remain true. The matching recovery-only continuation
completed in 17.792 seconds with exit code 0 and an empty frontend set. The
final receipt
`local/qualification/phase08-zip-0b5664fe9cf54ea188bc98048d45e032.json` reports
complete ZIP routing and passing source/input/core/configuration/capture/audio/
nonce binding, notification, retry, sentinel, recovery and RSS predicates.
The accepted campaign report is
`local/qualification/phase08-zip-35c1ff176e5441198c5321801f0fe679.json`.

RSS evidence is the observed sampled maximum of 335,249,408 bytes for the owned
RetroArch direct child, from 14 process records and 3,994 samples at a 250 ms
target interval. This is a sampled maximum and does not claim the instantaneous
peak. Retained evidence validation passed using the exact plan validator:

```sh
PHASE08_REPORT=local/qualification/phase08-zip-0b5664fe9cf54ea188bc98048d45e032.json PYTHONPATH=. python3.14 -B build/phase08-06/validate_retained.py
```

Output: `Phase08 retained evidence validation: pass; no frontend or core launched`.
The focused replay suite passed 19 tests in 1.690 seconds. These fresh bound
outputs supersede the earlier 450f88ae “full run active” status above; all prior
failure receipts and logs remain preserved and are not counted as passes.
Plan 08-06 execution is complete. All six Phase 08 requirements remain Pending
for phase-level verification, Phase 08 itself remains incomplete, and DEL-07
stays Pending for separate publication evidence.

## Post-campaign lifecycle security repair

The full450f88ae receipt passed its exact retained validator, but current security review then found an exited-unreaped child cleanup defect (T-08-37). The two-file repair always sweeps/reaps registered owned children and requires an actual return code; notification checks no longer reap the leader before cleanup. Four regressions pass independently, focused lifecycle/observation/leader sweep30pass, fullsmoke326pass with one existing skip. See08-SECURITY.md for the original failed check and closure.

The original actual receipt is immutable evidence for450f88ae. Do not reuse it as current evidence after changed helper bytes; complete code review/provenance and the strict source-bound refresh before phase acceptance. No phase requirement or publication is admitted by this repair.

## Current public frontend timeout and measured diagnosis

At093ebc72 the serial public frontend lane failed in720.562 seconds: only mvs_import_fuzz_corpus exceeded180.06 seconds; the other14 registered CTests passed. Full failed LastTest, failed-test index and cost data are preserved alongside invocation/completion/stdout under ignored build/phase08-06/public-frontend-9288c47c94a34910938ca53e0842bce5/. No owned-debug build-tree process remained after the lane. Current docs, exact frontend provenance and public inventory pass; Phase09 immutable pin preflight passes.

A selected-corpus-only diagnostic measured13.155 seconds for the unchanged48 seeded mutations, fixture construction0.059 seconds. A separate lifecycle-only60-second diagnostic timed out and cleaned its owned group. A subsequent20-second profiling wrapper hit its own sample-command timeout before cleanup; root verified the exact recorded child executable, start time and process group, then terminated only that group. The failure and sample remain in build/phase08-06/fuzz-profile-8a2df43356ad4a7aae10d60100a2a079/. No frontend ran. The diagnostic is not acceptance evidence.

The retained sample places669/730 samples in SHA1 during the opposite-profile completeness probe. The synthetic test build selects same-sized candidates before using available private CRC metadata; production already uses size+CRC. A test-only candidate-parity repair is active. Production-token baselines with/without allocation hooks are retained under build/phase08-06/fuzz-production-parity/. Preserve full digest verification, legacy/opaque fixture semantics, all corpus inputs/counts, every allocation failure/recovery, four-thread isolation, Debug profile and180-second CTest cap. Do not claim an optimization until the unchanged gate passes with current identities.

## Synthetic opposite-profile probe repair and focused review

The test-only completeness probe now performs its original expansion/CRC checks and allocation operations before rejecting identity-ineligible candidates without SHA1. Private CRC metadata, exact legacy names and hook-enabled production CRC retain their original precedence; eligible candidates still take full SHA1. Both production preprocessed outputs, with and without SDK allocation hooks, match the preserved baseline byte-for-byte. Production parsing and SHA1 code are unchanged.

The external existing-stats regression failed before the repair at116 candidate attempts and now passes its60-attempt ceiling while checking valid MSXv3 output. Ten focused identity/legacy/opaque/LB2/ambiguity/malformed/allocation/thread controls pass; a fresh two-test candidate+wrong-SHA1 run passes in1.629seconds. No stats schema or public API changed.

Independent review found one recurrence wiring error: root initially inserted the new test into archive-mutation rather than positive mode. It was removed there and registered exactly once in positive; the focused independent recheck is clean and the CTest denominator remains unchanged. Review history preserves this resolved finding. The180-second fuzz gate, original48 mutation seed/count, all allocation failure/recovery points, four-thread assertions and Debug profile remain unchanged. The next public lane is the acceptance measurement; no optimization or full-current-gate pass is claimed yet.

## Unchanged fuzz gate passes; nested CLI fixture repaired

At8b03391c the public lane completed all15 required CTests. The unchanged fuzz test passes in64.45seconds (five Python controls55.163seconds) under the original180-second cap; inputs,48 mutations, allocation failure/recovery and four-thread assertions remain intact. The lane then failed in test_phase08_prohibitions.py because its nested production-main test used fake PIDs without a waitable-child liveness model. The397.716-second failed lane and all relevant logs are preserved at build/phase08-06/public-frontend-bbb8a6feaa2a428cb91cd259f4d84b37/. This is not a full lane pass.

The CLI fixture now maps its synthetic process returncode to `_exited_unreaped` within the fixture scope. All three actual-main fixture tests pass in1.008seconds. Of13 prohibition controls,12pass including the formerly failing nested-main registration check; the sole remaining precommit error correctly detects the changed fixture's stale source pin. Independent fixture-only review is clean: no production guard or assertion was weakened. Refresh exact provenance before the full workflow collector and final public lane. No actual frontend ran.

## Complete recovery-fixture sweep

Thebdde3cc1 workflow collector ran56.987seconds and passed the initial prohibition controls, then found the second direct fake-PID notification fixture in test_visible_notification_reaches_report. Its original failed group log is preserved under build/phase08-06/workflow-controls-816044ad48ce4b90bec92a72d1e1391b/. This is not a full collector pass.

The direct observer fixture now explicitly models its synthetic PID as running through a fixture-local non-reaping liveness result, matching the existing smoke-fixture pattern. All16 tests across both MVS recovery CLI/observation classes pass in1.229seconds, and the focused independent review is clean. All direct MVS/workflow observer call sites were checked. Production code and assertions are unchanged. Refresh provenance, then obtain a complete collector result before the final public lane.

## Settled current public gates pass; actual refresh active

At e11d5684 the complete workflow collector passes in49.031seconds (10groups/62cases). The final public frontend lane passes in493.086seconds with unchanged source: all15CTests, registration/export checks and complete recurring controls. Full receipt and logs are preserved at build/phase08-06/public-frontend-794e3cc7255b42fb8ea51ea426c9c811/. Earlier failures are retained.

The isolated Release observation core passes production builder/current readback and is preserved under the content-addressed private pins. Build record: build/phase08-06/observation-build-b1f71e6f8c604e74b3d9742dd343e89c/. Phase09 immutable pin preflight passes before/after the isolated build. No debug observation pin was overwritten.

Fresh full actual ZIP acquisition is now running at the same settled source with default-off activation and the approved private VSync exception. Native session63099 while available; inspect durable invocation/PID/start/source/report/log/completion under build/phase08-06/full-campaign-ff436cd2af8941cba8fb469b5d42c49d/ before any replacement. All original criteria/caps remain. HoldHEAD and helper source stable until strict saved-scene/recovery validation finishes. Current_frontend_report.txt still points to the historical450f88ae report and must not be used for this run before new strict scene validation. No whole current actual pass is claimed yet.

## Current acquisition pass; notification blocked by locked session

The e11d5684 full background campaign completed1243.403seconds, exit0, no owned frontend left running. All10 cold visual cases and4 audio roles pass. Outer receipt: local/qualification/phase08-zip-5bfeda969b234afeab7da1faf5b63e68.json. Strict validate_scenes.py passes without a frontend/core launch; current bound raw report is local/qualification/phase06/run-95ddaea1cdb54bcd977ca08c519985ae/frontend-report.json. The current_frontend_report.txt pointer is updated only after that validation.

The explained recovery-only visibility attempt failed qualification after14.805seconds, with all owned processes closed. Its receipt is local/qualification/phase08-zip-9870837f3f4647b892585bdc9b9f2ffc.json; durable records are build/phase08-06/recovery-continuation-3ca52b40f2d7466da41c6033a38eb58b/. Identity/scene/audio checks pass. The invalid child logs the fixed missing-SM1 error, valid retry has neutral completed videos, and cleanup/sentinels are retained. Notification has no capture attempt and remains unknown, so final outcomes conservatively remain incomplete. No passing notification is inferred from a log.

A read-only CoreGraphics diagnostic records session_available=true, on_console=true, screen_locked=true. It reads no user identity, changes no setting and activates nothing. The locked session prevents foreground presentation; no retry or relaxed timing follows. A pending async question asks the owner to unlock and indicate convenient timing for the existing12-second foreground scope. Root continues independent background Phase09 readiness while preserving HEAD/helper source e11d5684. Keep the full scene evidence; once availability is explicit, recheck lock and run only original strict recovery-only continuation plus final retained validator. No new source fix or full scene reacquisition is needed for a locked session.


## Shared live-log repair supersedes source hold

Independent Phase09 continuation at e11d5684 failed on a live append-only audio-chip row observed before its newline was written. The final log strictly parses72 complete rows. The failed run and final log are retained under ignored build/phase09/continuation-policies-de35787da4544b45b29fee23e7487ce9/; policies did not start. This is a demonstrated shared harness defect, unrelated to the locked session.

The bounded live-snapshot repair is under independent review. It waits within the original deadline for newline completion, validates complete rows with the existing strict parser, enforces the full byte cap before tail handling and leaves final-file parsing strict. The full smoke suite passes331tests with one existing skip in15.834seconds. A source change requires fresh actual source-bound Phase08/09 evidence; the e11 receipts remain immutable historical results. Complete shorter Phase09 development proofs first, then repeat Phase08 on settled helper bytes. The previous recommendation to retain e11 source was an efficiency hold, now superseded by this concrete defect. The pending owner unlock/availability question still gates the12-second foreground check; no activation follows from this repair. Original limits and the approved test-only VSync policy remain unchanged.

The initial live-snapshot review found a retry could return completed data after its deadline or process exit. The reader now checks both before every read; both new regressions reproduced the failure before repair and pass after it. Independent focused security recheck is SECURED. The full smoke suite passes333tests with one existing skip in14.093seconds, and LB2 contract suite238tests passes in1.529seconds. One synthetic SRAM fixture now mocks the new live-reader boundary rather than its former parser boundary; assertions are unchanged. Final code recheck/commit and fresh source-bound actual proofs remain.


## Current public closure; locked-session reachability hold

At `38f49e27`, the full public frontend lane passes in 413.238 seconds with source unchanged: all 15 CTests, registration/export gates and all recurring workflow controls. Parsed report and full output are retained at `build/phase08-06/public-frontend-e7ed3b01e0f146dfa68845cd5c623f01/`. Current Release observation build/readback/content-addressed pin and immediate before/after Phase 09 pin checks pass; see `build/phase08-06/observation-build-5f0f4772fb314aeba1ace0335c28b876/paired-pin-check.json`.

Phase 09's omission route then exposed an environmental progress constraint. Two diagnostic-only attempts, under unchanged frozen policy and limits, stop near startup before any input command. One exact owned-child sample records AppKit event wait; pinned Cocoa source uses a before-waiting observer for core iteration. CoreGraphics confirms the session is locked. This makes a host wakeup constraint plausible without proving VSync causality or a core deadlock. See `09-05-CHECKPOINT.md` for exact diagnostic roots and the superseded-key diagnostic correction.

To check whether the existing approved Phase 08 VSync-off profile could progress, one original audio-only tracer was run in the background with the original 120-second child cap. It fails with `SmokeBlocked`, stage `observations`, reason `sampled video observation timed out`; total 124.371 seconds, all owned frontends closed. Invocation/log/completion: `build/phase08-06/audio-reachability-38f9b9c401b54f1f9bdb8ae4509890fb/`; incomplete receipt: `local/qualification/phase08-zip-f0eac428b8f34a7e8937b83d678c243f.json`; raw trace: `local/qualification/phase06/run-2be26d3877364ea79fde21a4a536eb25/frontend-audio-trace.json`.

No more native attempts follow until a relevant environment change/unlock. The existing owner availability question remains pending; no foreground remedy, OS setting or limit change was made. Public checks establish their stated boundaries only. Current Phase 08 actual evidence still requires fresh scene/audio acquisition and current recovery/visibility/retained validation before phase gates; all requirements remain Pending. Historical e11 and earlier passes and failures stay immutable. The help labels for the two audio tracer flags still say “foreground” despite the implemented activation-default-off behavior; this informational wording issue is deferred to the next collector-owning edit rather than changing frozen source during the environment hold.
