# RetroArch frontend continuation and save policies

## Scope and tested route

This contract describes the current Libretro adapter and the local selected
MVS continuation route. The native state codec supports the diagnostic
`GN_PROFILE_DIAGNOSTIC` and MVS MSX profiles; the tested selected-scene
frontend continuation route is MVS MSX only. The GNFX v1 public tracer remains a diagnostic content fixture;
it is not the MVS continuation route and its startup screenshot does not prove
saved-state continuation.

The local acceptance path saves a state through the pinned RetroArch
frontend, advances the loaded MVS guest, restores through the frontend's
actual load path, and compares the restored native payload and future behavior
against a separate native witness. The route passed on source revision
`c045d4805a14983b5222e71d4ec6b560b7e4ee0e` with the pinned RetroArch
1.22.2 executable SHA-256
`ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65`, built
from upstream revision
[`69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576`](https://github.com/libretro/RetroArch/tree/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576).
That run was on the local macOS arm64 host. Its ignored local report retains
the exact core, observed-core, private content, scene-configuration, build,
and input identities. Private content and configuration hashes remain in
that report only; this document does not publish them.

The `private-state` CLI prints only a fixed receipt containing its route and
`pass`, `fail`, or `blocked_or_unknown` status. The owner-only local report
retains the full private result, including source bindings, media, scene,
state and capture identities and nested witness evidence. The receipt omits
those fields, failure diagnostic text and exception identities from stdout
and stderr. It is a reporting boundary, not additional continuation evidence.

Private continuation owner cleanup closes the original child's stdin and
attempts the existing bounded owned-group sweep and reap before propagating
an interruption or cleanup failure. If the first installed termination handler
interrupts that final teardown, cleanup retries the same bounded helper; the
handler has already ignored subsequent termination signals. An existing
failure retains its exception object, stage and reason, and interruption on an
otherwise clean cleanup path remains a failure. Fake-process regressions cover
the real CLI, transaction and owner path at initial liveness, fallback log
preservation and final teardown boundaries without launching a frontend or
delivering OS signals. These checks do not establish that a real signal occurred
in an actual continuation run or qualify the changed source on the frontend.

## Four distinct byte formats

| Bytes | Owner and meaning | Boundary |
|---|---|---|
| `GNST` | Native continuation envelope for the loaded supported profile | `retro_serialize` emits the native payload; `retro_unserialize` accepts exactly the loaded MVS capacity. The capacity is fixed for that loaded image. The public MVS sound fixture measures 224,113 bytes; that value is not asserted for every possible image. |
| `RASTATE` | RetroArch state-file container | The tested file has the `RASTATE` version-1 header and one complete uncompressed `MEM` block containing the `GNST` bytes, followed by its end marker. The bounded local parser validates block order, sizes, padding, and trailing bytes. This outer container is not the native payload. |
| raw `SAVE_RAM` | The Libretro memory interface's 65,536-byte MVS backup-RAM view | RetroArch reads or writes these raw bytes through `RETRO_MEMORY_SAVE_RAM`. They have no `GNSV` header and are not a continuation envelope. |
| `GNSV` v1 | Native durable-save envelope for supported MVS backup RAM | This separate 65,632-byte envelope consists of its 96-byte header and 65,536-byte SRAM payload. It belongs to the native save API and its host receipt protocol, not to a RetroArch state file or raw SRAM file. |

MVS memory inside `GNST` is 217,088 bytes in the current public fixture. The
backup-RAM window begins at offset `0x10000` and is exactly 65,536 bytes.
Capture uses caller-owned storage sized for the loaded image's exact capacity;
success writes the exact envelope length. Restore requires that exact length,
validates and stages the payload before changing live state, and does not keep
the caller's buffer. A changed image may have a different capacity; run,
reset, capture, and restore do not change the capacity of an already loaded
image. See [native state](native-state.md) and [native save](native-save.md)
for the complete native API contracts.

## Safe capture, restore, and retained SRAM

The adapter's `retro_serialize_size` is nonzero only for a loaded MVS image.
The current route captures after a completed frame or normal `STOP` boundary.
Native capture and restore do not run the guest, poll input, call video or
audio callbacks, perform file I/O, write output, or read host time. The current
instance retains its media and fixed working allocations; the frontend owns
the serialized bytes.

`retro_get_memory_data(RETRO_MEMORY_SAVE_RAM)` returns a direct pointer to the
core's retained 65,536-byte backup-RAM allocation for the loaded MVS image.
An external frontend write through that pointer changes the core's live SRAM
immediately; it is not a staged copy. The pointer remains tied to that loaded
image through frames, reset, state capture, and state restore, and is no
longer valid after unload, successful image replacement, or instance
destruction. The retention tests cover the actual Libretro endpoint and the
native save tests cover their separate `GNSV` envelope.

## Failed loads and frontend progress files

Many frontends unload the current core content before attempting to load a
replacement. If that replacement has a malformed ZIP, missing firmware, or
another admission error, this adapter returns false with no machine loaded;
it cannot restore the frontend's earlier machine. The frontend can retry with
valid content in the same process, and the adapter reports fixed recovery text
through the extended message interface, the ordinary message interface, or
its existing error log.

The core does not own or write the frontend's SRAM, state, or input archive
files. Local regression tests use isolated temporary directories and verify
sentinel bytes across load errors, allocation failures, unload, retry, and both
existing SRAM state-load policies. A frontend may name its SRAM and state files
from the selected archive path, so renaming or moving an archive can change
which frontend progress files it associates with that game. Native media
identity remains content based; there is no automatic save migration or
universal save-game promise. Native callers retain their loaded instance when
they submit an invalid replacement directly to the native load API.

## State load, undo, and SRAM policy

The two `block_sram_overwrite` settings intentionally produce different
results when an older state is loaded after the live SRAM has changed:

| Setting | Loaded machine state | Claim supported by the measured route |
|---|---|---|
| `block_sram_overwrite=false` | `GNST` restores the historical SRAM bytes with the historical machine state. | Historical continuation when the actual restored payload and future witness match. |
| `block_sram_overwrite=true` | RetroArch preserves the current SRAM while it restores other machine state, producing a hybrid of historical machine state and current SRAM. | Preserve-current SRAM only; this is not an exact historical whole-machine restore. |

The preserve-current result depends on RetroArch allocating its SRAM backup
copy. At the pinned upstream revision, failure to allocate the block array
leaves the copy count at zero and does not abort state loading; therefore this
frontend option has an upstream out-of-memory limit and is not an unconditional
core guarantee. The behavior is visible in the pinned
[`task_save.c`](https://github.com/libretro/RetroArch/blob/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/task_save.c).

Quick Menu **Undo Load State** restores the frontend's in-memory snapshot from
before the last load. In this pinned RGUI route, Undo Load State dispatches
`CMD_EVENT_RESUME` and closes the menu automatically; automation waits for
neutral guest callbacks and does not toggle the menu again. **Undo Save State**
restores the prior state-file bytes from RetroArch's one-use save backup. It is
a file operation, not a live machine restore, and the selected continuation
route does not use it. These behaviors are source-pinned to the same
[RetroArch revision](https://github.com/libretro/RetroArch/tree/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576).

Startup SRAM import, clean-exit writeback, and nonzero periodic autosave are
separate operations. The measured periodic route uses
`autosave_interval=1` without state operations. State-load and undo routes use
`autosave_interval=0`, so a threaded periodic writer is not interleaved with
restore. The combined threaded-autosave and state-operation case is
unsupported by the tested operation matrix. A normal frontend exit or an
autosave interval does not establish crash atomicity, power-loss durability,
or a native `GNSV` acknowledgement.

## Frontend operation support matrix

This matrix is owned by the pinned RetroArch/core operation checks. The
frontend executable identity, upstream source revision, Glueyneo source
revision, host/configuration, and allowed operation set travel together.
Outcomes are exactly `pass`, `fail`, `unsupported`, `skipped`, and `unknown`;
a failed or skipped route is not counted as pass, and unknown means no matching
operation set was observed. The public callback/registration suite is separately
listed in the [SDK testing guide](testing.md#frontend-continuation-and-recurring-public-coverage).

| Frontend/core source identity | Host / configuration | Allowed operation set | Outcome | Claim or limit |
|---|---|---|---|---|
| Glueyneo source `c045d4805a14983b5222e71d4ec6b560b7e4ee0e`; RetroArch 1.22.2 executable SHA-256 `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65`; upstream source `69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576` | macOS arm64; `block_sram_overwrite=false`; `autosave_interval=0`; selected MVS MSX scene | State save, guest advance, state load, future callback comparison, and Undo Load State | `pass` | Exact historical continuation for the measured route; private core/content identities remain in the ignored local report |
| Same pinned frontend/core identity | macOS arm64; `block_sram_overwrite=true`; `autosave_interval=0` | State load after live SRAM changes | `pass` | Preserve-current SRAM only; not exact historical whole-machine continuation |
| Same pinned frontend/core identity | macOS arm64; `autosave_interval=1`; no state load or undo | Periodic save and restart | `pass` | Separate periodic route; no concurrent state operation |
| Same pinned frontend/core identity | `autosave_interval=1` with state load or undo | Threaded periodic autosave concurrent with state operations | `unsupported` | Not part of the measured operation set |
| Other RetroArch binaries, core source revisions, hosts, or operation combinations | No matching pinned identities/configuration | Not executed by this matrix | `unknown` | The one local selected-scene result is not general frontend support |
| Phase 09 LB2 selected match; current matched frontend/core and private route inputs | macOS arm64; fresh exporter/importer; `autosave_interval=0` | Exit exporter, load its state in a distinct importer, then compare the restored checkpoint and fixed suffix against an independent reset-prefix witness | `pass` | Private-evidence pass at the settled `ce73ed6d` source (fresh-process continuation, 126.083 s + 2.380 s); the public matrix does not execute this route, and the receipts remain ignored |
| Phase 09 LB2 selected match; current matched frontend/core and private route inputs | macOS arm64; `block_sram_overwrite=false`; `autosave_interval=0` | Fresh-process historical-SRAM restore with an independent witness | `pass` | Exact historical continuation for the measured route; private-evidence pass at the settled `ce73ed6d` source (251.367 s + 2.297 s); the public matrix does not execute this route and the receipts remain ignored |
| Phase 09 LB2 selected match; current matched frontend/core and private route inputs | macOS arm64; `block_sram_overwrite=true`; `autosave_interval=0` | Fresh-process preserve-current-SRAM restore with an independent witness | `pass` | Preserve-current SRAM only; not exact historical whole-machine continuation; private-evidence pass at the settled `ce73ed6d` source |

Here `fail` denotes a run that failed, `skipped` a route that did not execute,
and `unknown` the absence of matching evidence; none of those outcomes can be
promoted to pass. The selected-scene binary and private inputs are not copied
into the public matrix. Package consumption, native `GNST`, and native `GNSV`
have separate identity owners in [testing](testing.md), [native state](native-state.md),
and [native save](native-save.md).

Phase 05's original 105/106 regression and the affected targeted manifest
repair 2/2 remain separate historical results; neither is relabelled as a
Phase 06 frontend result.

The public fixture manifest's selected-private-scene row contains only the
fixed public policy fields and values. Extra metadata fields, identifiers,
free-form rights text, and duplicate JSON keys are rejected. Provenance controls check each phase rule and its
specific rejection separately from the checked-HEAD manifest/source binding;
both checks are required for the live manifest.

## What output comparison establishes

The actual route compares emitted core callbacks: raw video callback pixels,
delivered core PCM, emulated cycles, and sampled MVS input transitions against
the independent native witness after restore. These values describe output
produced by this core and sampled input. They do not identify what the display
compositor showed, what an audio device queue played, or a frontend replay
position. A screenshot, menu message, or documentation check is not evidence
of guest continuation, durable-save behavior, or physical hardware truth.

## Private content and independently seeded policy histories

The public save fixture and the selected private LB2 guest have different
roles. Public fixture saves must retain their documented A/B writes and
read-before-write checks. Private LB2 saves are classified by their actual
profile, complete native payload and exact completed-frame boundary; they are
not required to contain public fixture signatures. This distinction does not
relax the container, input, native state, guest, video, PCM or emulated-time
checks.

The policy harness uses a separately identified first-party public GNMV guest
to write known A/B data through RetroArch into an owned policy scratch save.
Its controlled content basename selects that scratch filename; the receipt
identifies it as public fixture content rather than LB2. The harness does not
copy, rename or patch a raw SRAM file into the frontend. The auxiliary writer's
media, core, configuration and transport are bound separately. Its complete
incoming SRAM, documented writes, raw read-before-write values and final guest
and frontend SRAM must agree. Existing public writer checks remain required.

An independent private reset-prefix history receives the exact known initial
SRAM before its first guest frame. LB2 may legitimately change those bytes;
the expected capture and clean-exit writeback follow the independently executed
history rather than an assumption that the original marker remains unchanged.
The importer startup is independently reproduced from the known current seed
and its declared neutral input history. Its effective snapshot is an observed
subject to compare, not the source of the expected current SRAM.
A frontend startup history can end before the BIOS completes its first full
raw frame. That startup witness therefore admits an unrendered capture
boundary: it still requires a successful frame advance, complete native
observation reads, exact state capture and the paired export/import future
trace equality, but it does not require nonzero raw video or PCM at a boundary
that precedes the first rendered frame. The main capture boundary and the
four-frame continuation witness remain strict.
The importer records its startup, restore and four-frame suffix observations,
then quits and is confirmed dead before independent native reconstruction and
full comparisons run. Those comparisons remain required for acceptance; their
host cost does not consume the live frontend's frame or recovery budgets.

Historical and current SRAM must differ. The historical or preserve-current
hybrid state is constructed at the restore boundary, then independently
executed through the fixed four-frame suffix. Any declared neutral recovery
rows used for frontend writeback are reproduced separately and compared as
part of that history. Replacing SRAM after suffix execution cannot establish
the same result because the guest may consume or modify SRAM during the suffix.
The bounded initial-SRAM input and final-state output belong only to the
internal test witness; public SDK, native state, replay and save formats remain
unchanged. Public synthetic checks establish harness behavior only. Actual LB2
continuation and both policies passed the bounded settled-source frontend
qualification with privately retained receipts; private-media publication
remains pending.

## Fresh-importer restore observation channel

The core emits its synchronous `continuation R <size> <completed_frames>
<executed_cycles>` marker from `retro_unserialize`, followed by the raw state
chunks, independent of pause or frame progress. The MVS `R` record is a
successful-video callback marker; a paused importer cannot produce it. The fresh
importer therefore waits for the continuation R marker instead of an MVS video
event.

The live wait reads the owned logfile, which the pinned RetroArch 1.22.2 build
flushes after each log message (`verbosity.c` writes and flushes the owned
logfile). Its macOS stdout mirror is written through `printf` with no explicit
flush and is fully buffered, so it can strand a paused tail. That mirror
(`process-output.log`) is retained as final evidence, not used as the live wait
channel; a marker present only in it does not satisfy the live wait. The restore
boundary is the continuation R record plus the last MVS video record observed
before the pause; no post-restore video callback is required. The wait requires
a new R record after `LOAD_STATE` (the prior-restore count is captured first),
and its payload size must match the restored native GNST bytes. The pre-suffix
completed-frame guard reads the same flushed logfile.

This observation repair changes no cap, input, VSync/no-focus rule, guest-frame
bound, admitted media/BIOS/core identity or strict validator. The importer keeps
the established 3,660 frontend-frame ceiling, the 3,600 guest-frame cap and the
180-second child deadline. The measured 2026-12-11 `frontend exited before
capture evidence` failure at source `1b83e438` remains preserved and is not
relabeled.

The ordered actual re-acquisition on the repaired source ran at `5eca318c` on
2026-12-11. Isolated witness refresh and its public diagnostic metadata passed;
input compatibility (44 s), route (48 s) and matched audio (141 s) passed with
their strict validators. The continuation stage then progressed past the
previous observation failure and reached the post-exit parser, which rejected
the retained log with `continuation records are malformed` (`invalid capture
boundary`): the importer emits two pre-restore `continuation S` records at the
same guest boundary, the explicit startup save and RetroArch's undo-load
capture. This is a pre-existing post-exit parser limitation exposed by the
repaired live observation, not a failure to observe the restore marker. The
failed receipt, private result and retained log are preserved; no SRAM policy or
final no-launch validator ran. A first attempt under a permissive process umask
was rejected by the existing owner-only catalog check; that receipt is preserved
and the re-run used owner-only artifacts.

The next bounded repair is to recognize the duplicate same-boundary pre-restore
capture in the post-exit parser (or avoid the undo-load capture) with a
generated regression and independent review, then re-run in dependency order.
No requirement, FRONT-04 or Phase 09 acceptance is claimed; both remain
incomplete.

After that bounded post-exit parser repair (commit `c6746028`, generated
regression `2524a856`, provenance rebinds `03f399d9`/`5a6094d9`/`8a351d7f`/
`6e245e30`), the ordered actual re-acquisition re-ran at repaired source
`6e245e30` on 2026-12-11. Isolated witness refresh and its public diagnostic
metadata passed with immutable pin preflight before and after; fresh no-replace
manifests and empty output roots were allocated. Input compatibility (43.9 s),
route (47.6 s) and matched audio (139.8 s) passed with their strict validators.
The continuation stage then passed in 105.6 s and its strict validator passed in
2.3 s: the repaired parser accepted the single identical pre-restore load-undo
capture at the same boundary, the exporter exited before the fresh importer, and
the imported container and restored payload matched the capture.

The SRAM `restore-history` policy stage then failed after 15.5 s at
`audio-frames` with `inconsistent chip frame record`. The seed frontend's owned
log contains seven pre-reset audio-frame records, then `[Core] Réinitialisation`,
then a second audio-frame sequence beginning at 1. The live snapshot reader
parses from sequence 1 and rejects the restart. This is a harness parsing
limitation in the SRAM seed path, not a continuation or emulator witness
failure. The failed receipt, private result and retained seed log are preserved;
no policy strict validator and none of the five final no-launch validators ran.
No cap, input, VSync/no-focus rule, guest-frame bound, admitted identity or
strict validator changed.

The next bounded repair was to make the SRAM seed live audio-frame snapshot
handle the guest-reset sequence restart. The first attempt (`93cdb60e`) keyed
the restart on the record's `reset` flag and was re-run at source `23d9ad5e`:
the seed log restarts its audio sequence at 1 after `[INFO] [Core]
Réinitialisation.`, but the first post-reset row carries `reset = 0`, so the
restart was not detected and the same `audio-frames` / `inconsistent chip frame
record` failure was preserved. The sequence-reset repair (`72c47332`) then
detected the epoch restart from the sequence returning to 1, without requiring
the `reset` flag, and updated the generated regression; full-log evidence
callers remain strict.

The ordered actual re-acquisition at source `5a1290eb` on 2026-12-11 refreshed
the isolated `sdk_state_process`/`sdk_save_process` witnesses with immutable
pin preflight before and after and validated their public diagnostic metadata,
then allocated fresh no-replace manifests and empty output roots. The prelaunch
guard passed (available, on-console, unlocked session; zero RetroArch
processes; strict manifests; empty roots; pins). Input compatibility passed in
43.740 s with its strict validator (0.210 s). Route passed in 47.058 s with its
strict validator (0.241 s); audio binding preparation took 0.278 s, matched
audio passed in 140.147 s, finalization took 2.023 s, and the strict audio
validator passed in 2.015 s. Every stage reported an empty frontend process set.

The continuation stage then failed after 63.686 s at `observations` with
`process-local input rows did not reach their fixed boundary`. The fresh
exporter's owned log contains 3,424 complete audio-frame rows with contiguous
sequences 1 through 3,424 and no reset; the per-step `FRAMEADVANCE` waiter
required row 3,425 and did not observe it within its fixed 2-second step budget
(1,999 ms, 281 reads, last complete sequence 3,424). The process was still
alive during the wait and cleanup reaped it; the frontend set was empty after
the stage. This is a timing miss in the existing per-step wait, not the
sequence-reset parser: no reset occurred in this exporter log. The failure
receipt, private result, retained exporter log and buffered process-output
mirror are preserved. Policies and all five final no-launch validators did not
run. The `72c47332` sequence-reset repair therefore remains unvalidated by an
actual policy run, because the campaign stopped earlier in the ordered
sequence.

No cap, input, VSync/no-focus rule, guest-frame bound, admitted identity or
strict validator changed. That failed campaign did not claim acceptance; the
current-source acceptance below supersedes its "incomplete" status.

## Current-source acceptance (2026-12-12)

After the bounded observation, writer-timing, startup-witness and deadline
repairs, the final settled-source campaign at `ce73ed6d` passed every stage on
the pinned macOS arm64 RetroArch 1.22.2 route. Input compatibility took 43.289 s
with a 0.220 s strict validation; the fixed route took 76.026 s with a 0.230 s
validation; matched audio took 139.423 s, finalization 2.075 s and validation
2.121 s. Fresh-process continuation then passed in 126.083 s with a 2.380 s
validation, and both SRAM policies passed in 251.367 s with a 2.297 s
validation. All five no-launch validators revalidated the raw receipts, the
focused isolated CTest passed 6/6, and every stage ended with an empty
owned-frontend set.

The continuation receipt records the exporter exiting before the distinct fresh
importer, the imported container and restored payload matching the capture,
saved and restored memory equal, the four-frame suffix, and the independent
reset-prefix witness. The policies receipt records `restore-history` restoring
the historical SRAM and `preserve-current` retaining the current SRAM with its
hybrid witness, with autosave disabled. The acceptance is bounded to this route
and these callback/video/SRAM claims: it is emulator continuation, not the
game's own durable save or crash durability, and it makes no broad hardware,
platform or whole-game claim.

## Local command and evidence limits

The public recurring callback and registration suite is
[`python3 tools/verify_sdk.py --suite frontend`](testing.md#frontend-continuation-and-recurring-public-coverage).
It uses public fixtures only. The separate actual selected-scene command is
local-only and uses existing authorized environment inputs:

The Phase 09 `qualify_local_lb2.py --mode continuation` and `--mode policies`
wrapper uses the manifest and output settings, then derives its owner-only
scene workspace from the current Task 01 route and audio bindings. It does not
require `GLUEYNEO_PRIVATE_SCENE_CONTRACT`. The new
`qualify_local_lb2.py --mode input-compatibility` tracer separately checks
two-port BSV playback, process-local state save/load, replay-slot selection,
and the exact four-frame suffix. These transport claims remain unknown until a
fresh typed receipt passes against the installed pinned build. The lower-level
`retroarch_smoke.py --continuation-route private-state` command retains its
standalone contract and `GLUEYNEO_FRONTEND_WORK` requirements.

The Phase 09 macOS actual-frontend qualification path requires Python 3.11 or
newer for process-local launches. This narrow harness requirement allows Cocoa
to stay in the login session while the child uses an isolated process group; it
does not establish a project-wide Python version floor.

GET_STATUS-dependent process-local seed, exporter and importer sessions prepare
fresh owner-only `cores/` and `info/` directories before calculating their
configuration identities. They execute a byte-identical copy of the pinned
observed core as `glueyneo_libretro.dylib`, with the matching
`glueyneo_libretro.info` static tracked fields and nonempty `systemid = "neogeo"`.
The optional generated version/extensions are omitted. Both catalog paths are
explicit in the supplied configuration; the pinned frontend keeps its catalog
cache and refresh file in that private info directory. No user catalog or cache
is used as an input. Startup rechecks core bytes, exact metadata, paths and
ownership before launch; the original observed-core pin remains independently
checked. Exporter/importer config comparison normalizes their private workspace
prefix, including these two catalog paths.

This isolation follows a successful bounded first-pause diagnostic with the
owned catalog and unchanged pause helper. The historical NULL-string
GET_STATUS crash's selected source branch remains unknown. The diagnostic did
not save or import state or prove SRAM behavior; production continuation and
policy acceptance were subsequently proven at the settled source with
privately retained receipts. The existing exact
input prefix, two-query pause assurance, complete-row equality, state/guest/SRAM
checks, VSync setting and time/frame limits remain in force.

```sh
# Enable the local observation target (production defaults keep it off), then
# build it, the independent witness and public fixture writer before the route:
cmake --preset owned-debug \
  -DGLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS=ON
cmake --build --preset owned-debug \
  --target glueyneo_libretro_observed sdk_state_process sdk_save_process

python3 tests/libretro/retroarch_smoke.py \
  --retroarch "$GLUEYNEO_RETROARCH_APP" \
  --core build/owned-debug/glueyneo_libretro.dylib \
  --observed-core build/owned-debug/glueyneo_libretro_observed.dylib \
  --content "$GLUEYNEO_PRIVATE_MVS_BUNDLE" \
  --private-contract "$GLUEYNEO_PRIVATE_SCENE_CONTRACT" \
  --witness build/owned-debug/sdk_state_process \
  --continuation-route private-state \
  --report "$GLUEYNEO_FRONTEND_WORK/private-state.json" \
  --timeout 120
```

This invocation ran with the selected local content and passed its actual
frontend-save, load, restored-payload, and native-witness comparisons. It is a
local macOS arm64 observation for the exact identities retained in the ignored
report, not a general platform, renderer, device, or game-save claim. The
route has one per-invocation timeout capped at 120 seconds, no background
watcher, and no lifetime observation counter. Missing host access or local
inputs produces a narrow blocked/unknown result; it cannot be replaced by a
public fixture or treated as a pass. The route requires no human UAT; its GUI
actions are automated and screenshots are not acceptance evidence.
