# SDK testing

Run these focused checks from the repository root:

```sh
cmake --build --preset sdk-debug
ctest --preset sdk-debug -L sdk-mutation --output-on-failure --no-tests=error
python3 tests/sdk/controls.py --sanitizers
```

The mutation command exercises deterministic hostile media and legal public API
sequences. The sanitizer supervisor configures and builds separate presets,
checks their private compile/link flags and installed consumer export, starts an
instrumented executable, and only then runs the corresponding CTest suite. It
writes stage logs and a machine-readable report under each preset's
`build/<preset>/sanitizer-control/` directory. Configure, build, startup and
runtime status are reported separately. A startup-only pass is not a suite pass.

## Executed sanitizer lanes

Evidence recorded on AppleClang 21.0.0.21000101, Debug, arm64 Darwin 25.6.0.
Both in-tree lanes compiled and linked with lane-private flags. Instrumented
static package exports carry only the selected sanitizer runtime link option;
compile instrumentation and warning, frame-pointer, and recovery policy remain
private. Ordinary `NONE` static and shared exports carry no sanitizer usage.
The C++ ymfm objects compile with `-fno-sanitize=vptr`: the combined ASan
runtime linked by C consumers does not export the C++ vptr cache, so vptr
checks would leave the sanitizer-built shared provider unresolved from a C
linker on ELF platforms. All other ASan and UBSan checks remain enabled.

| Lane | Startup probe | Runtime suite | SDK cases / assertions | Runtime wall time |
| --- | --- | --- | ---: | ---: |
| ASan + UBSan | pass, 17 checks | 8/8 tests passed | 31 cases / 577,077 assertions | 0.49 s |
| TSan | pass, 18 checks including a joined worker thread | 2/2 tests passed | 2 cases / 30 assertions | 2.96 s |

The ASan + UBSan suite ran lifecycle, media, fault, run, diagnostic, both
mutation entrypoints, and the minimizer self-test. The seven SDK result records
reported:

| Suite | Cases | Assertions |
| --- | ---: | ---: |
| Lifecycle | 2 | 42 |
| Media | 3 | 118 |
| Faults | 3 | 476 |
| Run | 6 | 149 |
| Diagnostic | 4 | 119 |
| Mutation media | 11 | 34,739 |
| Mutation sequence | 2 | 541,434 |

The minimizer self-test is the eighth CTest case; it verifies that deterministic
byte deletion reduces a synthetic 25-byte failure to its 2-byte trigger while
preserving the same failure ID. TSan exercised 13 equal-boundary observations,
16 interleaved pairs, 16 barrier-synchronized pairs, 32 concurrent candidate
failure paths, and eight cold processes covering 16 owners, 16 failure paths,
and 16 reset recoveries. No sanitizer finding was reported.

The final supervisor pass took about 0.87 seconds for the ASan + UBSan configure,
incremental build, startup and runtime stages, and 3.68 seconds for TSan. The
first successful full compiles took 0.73 seconds for ASan + UBSan and 0.75
seconds for TSan; configure took 1.23 and 0.91 seconds, respectively. Peak RSS
is **unmeasured**: this host denied process inspection (`ps`: “Operation not
permitted”), so the supervisor records the memory measurement as unsupported.
These timings describe this local diagnostic suite only.

## Installed sanitizer consumer controls (2026-10-28)

`python3 tools/verify_sdk.py --suite sanitizer` also performs actual relocated
static package checks in separate `ADDRESS_UNDEFINED` and `THREAD` build
prefixes. For each mode it builds and installs the package, links a C17 sound
consumer and a separate C++17 loaded-media consumer through
`Glueyneo::glueyneo`, then runs the same public fixture and compares the full
video/PCM trace. Consumer compile commands contain no sanitizer flags; final
link commands inherit only the selected runtime selector. A copied install has
that one exported option removed, after which both language final links must
fail on the corresponding sanitizer runtime symbols.

Each mode also builds and relocates ordinary `NONE` static and shared packages.
Their installed targets, consumer compile commands, and final links contain no
sanitizer usage. Both C/C++ consumer pairs run and produce matching fixture
traces. The existing Linux Clang matrix job continues to run the ordinary
installed consumers; the existing `linux-clang-sanitizer` matrix lane runs the
new two-mode installed checks and requires positive rows when invoked with that
named lane. `build/installed-sanitizer-controls/<MODE>/<run-id>/report.json`
records per-case mode, linkage, compiler/linker identity, duration, assertion
count, and outcome without claiming other operating systems or instrumented
shared-library support.

The direct installed route passed on AppleClang 21.0.0.21000101 / arm64 / Darwin
25.6.0. ASan + UBSan passed 4/4 cases and 158 assertions in 22.63 seconds;
TSan passed 4/4 cases and 158 assertions in 26.36 seconds. Each four-case
inventory includes `ordinary_none_export`, `installed_c_chip`,
`installed_cxx_chip`, and `removed_runtime_usage`. The named Linux Clang CI lane
has not executed for this source revision here, so its required result remains
pending and these local rows do not complete BUILD-05.

## Native state continuation lanes (2026-10-26)

`python3 tools/verify_sdk.py --suite state` is the required, nonzero verification
entrypoint for native save-state continuation. It builds the Debug SDK, selects
the required `sdk_state_tracer`, `sdk_state_identity`, `sdk_state_ym`,
`sdk_state_machine`, `sdk_state_continuation`, `sdk_state_controls`,
`sdk_state_isolation`, `sdk_state_repeat`, `sdk_state_hostile`, `sdk_state_oom`,
`sdk_state_process`, and `sdk_state_registration` CTests, and includes
`sdk_state_exchange` whenever that test is registered. It fails on missing
required names, zero cases or zero assertions; empty test selections fail via
`--no-tests=error`. This route has no human UAT step. On this host it passed
13/13 named tests with 1,673
assertions; the measured CTest critical path was 37.85 seconds. The exchange
test ran eight Debug/Release pairs with 176 assertions. These are local
Darwin arm64 / AppleClang measurements, not a claim about other toolchains.

The required state suite is also part of the existing Linux Clang matrix job,
which already runs on matrix-suite changes. CI keeps a four-lane
parallel limit and fail-closed path classifier: an unavailable or invalid diff
selects every job. Unknown path classification is covered by `ci-policy`.

`python3 tools/verify_sdk.py --suite sanitizer` now includes MVS state hostile
input and allocation-failure cases in ASan + UBSan, plus per-instance state
isolation in TSan. This host passed ASan + UBSan 10/10 tests (578,088
assertions) and TSan 3/3 tests (97 assertions). The sanitizer startup probes
passed; process-tree peak RSS remains unsupported on this host. Those results
are separate from the older diagnostic-only sanitizer counts above.

`python3 tools/mvs/qualify_local_state.py --self-test` exercises the actual
exporter/importer process and comparison path using only the public fixture.
The optional local selected-scene run accepts an explicit existing local
qualification configuration; its private media, state buffers, full traces,
and report stay in ignored local storage. Its comparison includes full raw
video and PCM, guest results, and emulated time, with invalid-import atomicity
and historical save-RAM address checks. Private inputs and their identities
are not CI fixtures or public evidence.

## Frontend continuation and recurring public coverage

Run the public frontend boundary suite with:

```sh
python3 tools/verify_sdk.py --suite frontend
```

This entrypoint configures and builds `owned-debug`, checks the live CTest JSON
for the 14 required callback, state, save-RAM, observer, frontend-smoke, and
registration tests, runs the named registration mutations, selects only those
14 CTests, and verifies the installed public exports. It rejects an empty,
partial, skipped, widened, or failed selection and binds the result to the
current source/build identity. It does not run the broader native campaigns.
The suite runs in the `linux-clang-fuzz` matrix lane and uses its fail-safe
changed-path classifier; it adds no frontend app,
private scene, local qualification input, or GUI action to public CI. The
deterministic import corpus is owned by the fuzz suite in that lane, so the
frontend selection no longer includes `mvs_import_fuzz_corpus`.

The selected private MVS continuation route is a separate local macOS check.
It requires the already-authorized local content and scene contract and keeps
state, captures, and the full report in ignored local storage. For example:

```sh
# The observer target is deliberately opt-in and is not built by the standard
# owned-debug preset. Enable it explicitly for this local private route, then
# build it alongside the native process witness used below:
cmake --preset owned-debug \
  -DGLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS=ON
cmake --build --preset owned-debug \
  --target glueyneo_libretro_observed sdk_state_process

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

The route has a per-invocation timeout capped at 120 seconds. There is no
background watcher and no lifetime observation counter. Run it sequentially with
other work that rebuilds or uses the same adapter artifacts. A missing local
input or unsupported host is reported as a narrow blocked/unknown outcome; it
does not substitute a public fixture or turn the private route into CI
coverage.

## Corpus ownership

The normal deterministic import corpus `mvs_import_fuzz_corpus` has exactly one
owner: the `linux-clang-fuzz` matrix lane, which runs it through `suite fuzz`.
The `linux-clang-sanitizer` lane runs the same corpus through `suite sanitizer`
as a separate instrumented execution; that run is not a second normal payment.
Pull-request matrix `mvs` lanes (`linux-clang`, `linux-gcc`) exclude the corpus
through the PR-only `GLUEYNEO_CI_EXCLUDE_CORPUS` flag, which `suite_matrix` reads
only for the `mvs` lane. Release and platform-regression never set that flag, so
they keep the complete 45-case `mvs` inventory, and the verifier still requires
exact set equality against that inventory when the flag is absent.

## Provider handoff for libfuturo

The [libfuturo provider handoff](libfuturo-handoff.md) maps the native MVS SDK
onto the pinned libfuturo `lf_*` interface at revision
`3986194fecd41c8e45f7cf0e6d9f2b618898d567`. The Phase 17 adapter foundation
(opaque create/query/destroy and both load routes) and the Phase 18 provider
play operations (`lf_set_input` and `lf_advance`) are implemented and tested in
this tree; libfuturo registration and the paired launch/play/return route
remain unimplemented, and no libfuturo compatibility claim is made beyond the
frozen profile and extension contract. libretro remains the working near-term
path. The handoff names the required libfuturo-side extensions and keeps the
native provider contract separate from the Libretro core/info package.

For installed adoption, start from the
[libfuturo integration guide](libfuturo-integration.md). It covers linking
`Glueyneo::libfuturo`, applying `tests/libfuturo/glueyneo-contract.diff`,
choosing `glueyneo-mvs-v1` or `glueyneo-mvs-v1-rgb24`, and building the
packaged provider consumer shipped from `tests/consumers/libfuturo_consumer.c`.
The guide and the linked libfuturo documents ship in the SDK archive `docs/`
directory alongside the consumer under `consumer-example/source/`.

## Provider contract freeze

The frozen provider contract is enforced by `libfuturo_header_contract`,
`libfuturo_abi_drift`, `libfuturo_contract` and `libfuturo_handoff`, which run
on every build with tests enabled. `libfuturo_pin_conformance` is opt-in: set
`GLUEYNEO_LIBFUTURO_PIN` to a pristine checkout or `git archive` extraction of
the pinned libfuturo revision, and it compiles probes against the actual pin.
When the variable is unset the lane is reported as skipped, so CI never needs a
libfuturo checkout. The effective configuration and postcondition table are in
[`docs/libfuturo-profile.md`](libfuturo-profile.md); the patch-ready
libfuturo-side changes are in
[`docs/libfuturo-extension-proposal.md`](libfuturo-extension-proposal.md).

`libfuturo_contract_diff` runs on every build with tests enabled and checks the
committed machine-applicable diff at
`tests/libfuturo/glueyneo-contract.diff`: it must be a non-empty unified diff
against `include/libfuturo/libfuturo.h` at the pin, with no absolute or
parent-relative path, at least one hunk and all eight extension markers.

### Opt-in contract conformance run

`libfuturo_contract_conformance` is opt-in and carries the `opt-in` label, so
`ctest -L libfuturo -LE opt-in` never selects it and CI never depends on a
libfuturo checkout. Set `GLUEYNEO_LIBFUTURO_PIN` to a pristine checkout or
`git archive` extraction of the pinned revision and run:

```sh
GLUEYNEO_LIBFUTURO_PIN=/path/to/pristine/pin \
  ctest --preset sdk-debug -R '^libfuturo_contract_conformance$' --output-on-failure
```

The driver copies the pin into a per-run 0o700 temporary directory (a Git
checkout is exported with `git archive`; an extraction is copied with
`symlinks=False`), applies `tests/libfuturo/glueyneo-contract.diff` with
`git apply --check` before `git apply`, configures the default profile with
`-DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Debug -DLIBFUTURO_ENABLE_MUHTARI=OFF
-DLIBFUTURO_ENABLE_GABBABOY=OFF`, builds with two jobs and runs the pin's full
CTest suite. The time boxes are 600 seconds for configure, 1200 seconds for
build and 900 seconds for CTest (CTest timeout 3000). Bounded network is
permitted only for the pin's own `FetchContent`; the driver never runs
`scripts/check.sh`.

The run never writes into the supplied pin: it verifies the pin header size and
SHA-256 before and after, refuses symlinks anywhere in the pin tree, and refuses
a work directory inside the pin. It writes a canonical receipt to
`build/sdk-debug/libfuturo-contract-conformance/receipt.json` with the pin
revision, diff SHA-256, copied-tree digest, stage durations and outcomes, the
observed test inventory, the exact failed test names and a redacted excerpt.

The outcome vocabulary is exact: `pass` only when configure, build and CTest all
succeed with a positive test inventory; every other result is
`blocked_or_unknown` with the exact stage, reason and preserved output. A
missing or invalid pin exits 77 and is a skip, never a pass. Without the
variable the CTest reports skipped.

## Phase 17 provider lane

The installed `Glueyneo::libfuturo` target provides the Phase 17 adapter
foundation: an opaque create/query/destroy lifecycle, the shared GNMV parser
also used by the libretro core, and both load routes (one self-contained GNMV v3
span through `gn_lf_load`, and a game ZIP plus BIOS ZIP through
`gn_lf_load_multi`). The tree makes no libfuturo compatibility claim beyond the
frozen profile and extension contract.

These CTests run on every build with tests enabled: `libfuturo_lifecycle`,
`libfuturo_load_contract`, `libfuturo_load_multi`,
`libfuturo_failed_load_preservation`, `libfuturo_parser_shared`,
`libfuturo_host_closure` and `libfuturo_writable_storage`. The shared parser
contract `mvs_bundle` belongs to the `mvs` lane, not the provider lane.
`libfuturo_parser_shared` requires the one parser
definition in `src/mvs/mvs_bundle.c`, both consumer call sites and both target
link lines. `libfuturo_host_closure` rejects filesystem, clock, device, network
and environment calls in the provider source and in the linked library;
`libfuturo_writable_storage` rejects any writable or zero-initialized provider
global.

### Provider CTest lane

Every always-on provider test carries the dedicated `libfuturo` label and no
longer carries `sdk-contract`. The `sdk-contract` label is exactly the five SDK
contract tests: `sdk_diagnostic`, `sdk_lifecycle`, `sdk_media`, `sdk_faults` and
`sdk_run`. Select the always-on provider lane with:

```sh
ctest --preset sdk-debug -L libfuturo -LE opt-in
```

`libfuturo_pin_conformance`, and any later opt-in conformance run, carries the
`opt-in` label and is excluded by `-LE opt-in`, so the always-on lane never
needs an external checkout. `mvs_bundle` runs in the `mvs` lane.

## Phase 18 play lane

The installed provider implements the Phase 18 play path: `lf_set_input` holds
the exact 20-bit mask, and `lf_advance` produces one frame for the default
`glueyneo-mvs-v1` XRGB8888 configuration and the opt-in
`glueyneo-mvs-v1-rgb24` configuration, with scalar `int16_t` audio and guest
time summed from the native elapsed cycles. Snapshot capture, media copy and
durable-save operations are implemented by Phase 19; both configurations are
documented in [`docs/libfuturo-profile.md`](libfuturo-profile.md).

The play CTests are `libfuturo_play_smoke`, `libfuturo_play_input`,
`libfuturo_play_advance_limits`, `libfuturo_play_video`,
`libfuturo_play_audio`, `libfuturo_play_time` and `libfuturo_play_status`.
They cover the completed-frame record, the held-mask lifecycle, every advance
preflight rejection, the RGB24 conversion against a native XRGB reference, the
scalar audio and discard paths, exact guest time including a partial fault
frame, and the exhaustive status/reason mapping with the guest-halt result.
`libfuturo_contract` additionally enforces that the profile names both
configurations and the corrected `max_guest_units` value.

## Phase 19 provider save lane

The installed provider implements the Phase 19 snapshot and save topology:
stock snapshot size/capture/restore as raw GNST pass-through, stock media
copy/import with the `glueyneo-mvs-sram-v1` identity, the save-topology
export/ack/baseline-import calls over the native receipt lineage, and the
checked destroy/unload lifecycle. All twelve stock mappings are functional, and
the capability and extension queries advertise exactly that surface with
`behavior_revision` still 1.

The provider save CTests are `libfuturo_save_snapshot`,
`libfuturo_save_topology`, `libfuturo_save_lifecycle` and
`libfuturo_save_stock`. `libfuturo_save_stock` calls every stock mapping with a
valid request, proves the media identity, the 65,632-byte extent and the
payload-change `guest_generation` rule including its saturation, and proves that
a stock copy supersedes a pre-copy receipt. `libfuturo_lifecycle` asserts the
Phase 19 capability and extension tables and the implemented-call argument
contracts.

## Phase 20 harness lane

The Phase 20 public harness is a headless C17 executable, `lf_harness`, linked
against the installed `Glueyneo::libfuturo` provider. It owns a test-only
proposed `lf_*` dispatcher over the installed `gn_lf_*` surface, a deterministic
host model and a canonical `LFTRACE 1` trace. It compiles no adapter source,
includes no provider-private header and calls no provider test hook. One
`lf_harness_sequence` run covers the default `glueyneo-mvs-v1` XRGB8888
configuration and the `glueyneo-mvs-v1-rgb24` configuration: profile and load,
held inputs, six bounded frames, video/audio checks, snapshot capture/restore,
save export/stage/ack and the checked-destroy refusal and discard. The RGB24
instance uses a 992-byte caller stride with 960-byte visible rows and proves
every padding and tail canary byte is untouched; its visible digest is compared
with a harness-local conversion of the XRGB frame, not the adapter's converter.

`lf_native_reference` is a separate executable that links only the native
`Glueyneo::glueyneo` surface. It runs the same six-frame schedule through
`gn_load_mvs_v3`, `gn_set_mvs_inputs` and `gn_mvs_advance_frame_v1` and writes
the same trace schema. `lf_compare.py` parses both files strictly, requires
contiguous records and a positive advance count, and compares the shared guest
visible fields, the XRGB and RGB24 visible digests, the delivered audio digest,
the cumulative elapsed cycles and the SRAM record exactly.

Run the lane with:

```sh
ctest --preset sdk-debug -R '^lf_harness_sequence$' --output-on-failure
ctest --preset sdk-debug -R '^lf_harness_native_reference$' --output-on-failure
```

Both CTests carry the `libfuturo` label and serialize on the `lf_harness_exec`
resource lock. The native reference proves the adapter does not distort native
guest-visible output; it is not a second emulator and it is not a hardware
oracle. It shares the native core by design, so it does not establish hardware
truth.

### Fresh-process continuation

`lf_harness_process` runs a bounded Python supervisor over three distinct child
processes and never treats a same-process comparison as continuation evidence.

For the GNST snapshot channel the exporter loads the public fixture, holds
`P1 A` for two prefix frames and writes `snapshot.bin`; the control runs the
full six-frame schedule into `witness.trace`; the importer loads the fixture,
restores the snapshot before any continuation frame and writes `resumed.trace`.
The supervisor requires distinct PIDs, an importer start at or after the
exporter finish, the exact snapshot size from `meta.json`, and exact equality
of the four resumed advance records against witness records 2-5 on status,
requested/actual/overshoot work units, sampled buttons, video and audio
validity, video extent, audio samples, stop reason and both digests. The
provider resets `units`, `core_ticks` and `core_ticks_valid` on restore, so
those three progress counters are excluded from the projection. The GNST
comparison includes audio continuation.

For the GNSV durable-save channel the exporter holds `P1 A` for one frame,
exports the exact 65,632-byte `GNSV v1` envelope to `save.bin`, stages and reads
it back, acks it and destroys; the control holds `P1 A` for one frame and writes
the four continuation records; the importer calls `lf_save_import` (the native
baseline import) before any guest execution, releases the input and writes the
four continuation records. The supervisor compares only status,
requested/actual/overshoot work units, sampled buttons, stop reason and the six
SRAM bytes observed from the imported payload, the control's export and the
resumed instance. The video digest is recorded as a static-fixture invariant,
not a continuation claim, and audio is never compared for this channel. The
durable save restores the SRAM payload; it does not restore converter history or
a full continuation state.

Every process mode destroys through `gn_lf_destroy_checked_v1` with
`GN_LF_LIFECYCLE_ALLOW_DISCARD` and `host_work_resolved=1`, asserts `LF_OK` and
records `discarded_pending` in `meta.json`. The GNST exporter, control and
importer each write guest SRAM and never ack, so all three report
`discarded_pending == 1`. For GNSV the exporter acks before destroy and reports
`0`, the control writes guest SRAM and reports `1`, and the importer's baseline
import plus zero-input continuation frames report `0`.

```sh
ctest --preset sdk-debug -R '^lf_harness_process$' --output-on-failure
```

The child processes run without a shell under wall, CPU and output limits with
`start_new_session` and process-group kill on timeout. The supervisor owns a
`0o700` temporary directory; snapshot, save and trace files are created
exclusively with `O_CREAT|O_EXCL|O_NOFOLLOW` and mode `0o600`, and a non-regular
or symlinked file is rejected before it is read.

### Two-instance isolation

`lf_harness_two_instance` creates two provider instances in one process. Each
runs three zero-input solo frames; then two fresh instances repeat the first two
frames interleaved, and the driver requires each interleaved trace to equal the
corresponding solo records exactly, including the progress counters, video and
audio digests. The first interleaved instance is destroyed after the shared
prefix, and the surviving instance must still advance and match its solo third
record. Zero input keeps the guest from dirtying SRAM, so the stock destroy is
the correct lifecycle call.

```sh
ctest --preset sdk-debug -R '^lf_harness_two_instance$' --output-on-failure
```

Both CTests carry the `libfuturo` label and serialize on the `lf_harness_exec`
resource lock.

### Exact-failure mutants

`lf_harness_mutants` runs the unmutated harness and four test-only mutant
executables. Each mutant compiles the same harness sources with `adapter.c` and
one `GN_LF_MUTANT_*` macro; the installed provider compiles none of them and is
behaviorally unchanged. The supervisor requires exit 1, exactly one failed
assertion at the named ID, an expected/observed pair that differs, exactly one
`1 Tests 1 Failures 0 Ignored` summary and a positive assertion denominator. A
nonzero exit or `WILL_FAIL` alone is not accepted.

| Mutant | Macro | Required failing assertion |
|--------|-------|----------------------------|
| `swap_rb` | `GN_LF_MUTANT_SWAP_RB` | `lf_harness.rgb24.video-digest` |
| `capacity_samples` | `GN_LF_MUTANT_CAPACITY_SAMPLES` | `lf_harness.advance.short-audio-capacity` |
| `ack_inside_copy` | `GN_LF_MUTANT_ACK_INSIDE_COPY` | `lf_harness.save.pending-after-copy` |
| `ignored_stride` | `GN_LF_MUTANT_IGNORED_STRIDE` | `lf_harness.rgb24.stride-padding` |

The public save fixture renders an all-black frame, so a pure red/blue channel
swap would be unobservable. The `swap_rb` mutant target therefore compiles the
fixture with a mutant-only red palette landmark; the unmutated public bundle
bytes and their recorded identity are unchanged. Run the mutant supervisor with:

```sh
ctest --preset sdk-debug -R '^lf_harness_mutants$' --output-on-failure
```

### Link audit

`libfuturo_link_audit` inspects the built provider library and both harness
executables. It requires the provider's exported symbol set to be exactly the
frozen `gn_lf_*` names, rejects every bare `lf_*`, native `gn_*`, zlib
(`inflate`/`deflate`/`crc32`), `gn_mvs_archive_*`, `gn_test_*` and `owned_cpu_*`
export, and runs synthetic leak sets through the same `check_provider_names`
helper as negative controls. It also requires the harness executable's
undefined `gn_*` imports to be only `gn_lf_*`, and the native reference to
import no `gn_lf_*` name. A comment- and literal-aware source audit rejects
`adapter_private.h`, provider test hooks and `GLUEYNEO_SDK_TEST_HOOKS` in
`tests/libfuturo`, and rejects `gn_lf_` references in the native-reference
sources. When `nm` is unavailable (including Windows), the source half still
runs and the symbol half is recorded as unsupported; the CTest then exits 77.

```sh
ctest --preset sdk-debug -R '^libfuturo_link_audit$' --output-on-failure
```

### Opt-in private Last Blade 2 wrapper

`tests/sdk/run_lf_harness_private.py` is the only route for private Last Blade 2
evidence. It is never a CI dependency and no CI job supplies private media. Both
input ZIP spans must resolve inside the ignored `<root>/local` tree; a symlink,
non-regular file, missing file or file above 64 MiB is refused. The wrapper
creates `<root>/local/qualification/20-lf-harness-<run-id>/` at `0o700` and every
file at `0o600` with exclusive creation and `O_NOFOLLOW` where the platform
provides it. Child output is redacted with `tools/private_paths.py` and scanned
before any write; a surviving private path refuses the write.

The wrapper runs the built `lf_harness` `private-zip` mode, which loads a BIOS
span and a PROGRAM span through the proposed `lf_load_v2` dispatcher (the
installed `gn_lf_load_multi` route), runs a deterministic eight-frame
Coin1/P1 Start/P1 A schedule, captures and restores a snapshot, exports and acks
a save through the host model, and destroys through the checked lifecycle. The
console prints only `lf-harness-private` and `pass`, `fail` or
`blocked_or_unknown`.

The local receipt records the outcome, case inventory, assertion count, source
revision, provider and harness SHA-256, trace SHA-256 and the unadmitted booleans
from `git check-ignore` (must succeed), `git ls-files --error-unmatch` (must
fail) and the bounded
`python3 tools/public_content.py --root . --history-base <compiled revision>`
scan (must pass). The scan is bounded to commits new since the compiled source
revision, matching the lane invocation; the unbounded full-history scan exceeds
the frozen history budget on a full clone. If the compiled revision cannot be
resolved, the history proof is recorded as `blocked_or_unknown` rather than
promoted to a pass. No private path, media hash or media byte enters a tracked
file.

```sh
python3 tests/sdk/run_lf_harness_private.py \
  --root . --run-id local-check \
  --game local/lastblad.zip --bios local/neogeo.zip
```

`libfuturo_harness_private` is the always-on control. It runs without any
private media and proves the refusal, permission, redaction and path-free
console behavior. Windows does not model POSIX group/other permission bits, so
the exact `0o700`/`0o600` assertions and the POSIX symlink control are gated to
hosts that enforce them; exclusive creation is still asserted everywhere and
the private receipt records `posix_mode_bits`.

```sh
ctest --preset sdk-debug -R '^libfuturo_harness_private$' --output-on-failure
```

### Evidence receipt

`libfuturo_harness_evidence` composes `evidence/sdk/libfuturo-harness.json`
from the lane's existing `--json` result files through the `lf_harness_results`
CTest fixture; it never re-runs a driver. `libfuturo_harness_receipt` validates
the tracked receipt without current build artifacts. It verifies the recorded
source revision strictly when that revision is an ancestor of the checked head,
and falls back to checked-head byte verification with an `unverifiable` history
note on a depth-1 clone or a squash-merged branch. A byte mismatch fails closed.
The receipt is point-in-time: a later phase that changes a recorded source path
must regenerate it or record an explicit supersession.

```sh
python3 tests/sdk/collect_lf_evidence.py --root . --build-dir build/sdk-debug \
  --results-dir build/sdk-debug/lf-results \
  --output evidence/sdk/libfuturo-harness.json
python3 tests/sdk/collect_lf_evidence.py --check \
  --receipt evidence/sdk/libfuturo-harness.json
ctest --preset sdk-debug -R '^libfuturo_harness_(evidence|receipt)$' --output-on-failure
```

The always-on `libfuturo` lane is exactly 31 tests: `libfuturo_abi_drift`,
`libfuturo_contract`, `libfuturo_contract_diff`,
`libfuturo_failed_load_preservation`, `libfuturo_harness_evidence`,
`libfuturo_harness_private`, `libfuturo_harness_receipt`,
`libfuturo_header_contract`, `libfuturo_host_closure`, `libfuturo_lifecycle`,
`libfuturo_link_audit`, `libfuturo_load_contract`, `libfuturo_load_multi`,
`libfuturo_parser_shared`, `libfuturo_play_advance_limits`,
`libfuturo_play_audio`, `libfuturo_play_input`, `libfuturo_play_smoke`,
`libfuturo_play_status`, `libfuturo_play_time`, `libfuturo_play_video`,
`libfuturo_save_lifecycle`, `libfuturo_save_snapshot`,
`libfuturo_save_stock`, `libfuturo_save_topology`,
`libfuturo_writable_storage`, `lf_harness_mutants`,
`lf_harness_native_reference`, `lf_harness_process`, `lf_harness_sequence` and
`lf_harness_two_instance`. `libfuturo_pin_conformance` and
`libfuturo_contract_conformance` keep the `opt-in` label and are excluded with
`-LE opt-in`.

## Native MVS durable backup-RAM save suite (2026-10-26)

Run the current focused save checks with:

```sh
python3 tools/verify_sdk.py --suite save
```

The route selects exactly `sdk_save_api`, `sdk_save_receipts`,
`sdk_save_lifecycle`, `sdk_save_restore_modes`, and `sdk_save_registration`
on every supported native build. Darwin additionally runs `sdk_save_process`,
`sdk_save_host_faults`, and `sdk_save_recovery`. A missing, extra, duplicate,
skipped-on-Darwin, or zero-assertion case fails. The route binds its result to the source/build
identity, records the observed host qualification, and runs the existing
four-document checker with measured values plus omission/contradiction
controls. The shared portable and Darwin contract checks cover 13 table
families; registration exercises missing, duplicate, extra, and appended
contradiction mutations for each family (52 negative controls). It requires
no human UAT. Each Python mode and the documentation replay additionally
require their explicit class/method inventory: missing, extra or duplicate
methods fail even when the remaining tests report positive assertions.
The process and documentation checks cover explicit unload/destroy discard
before the first publication, with no file written; active publication and
unresolved outcomes continue to block those transitions.

The historical Phase 05 execution receipt passed 7/7 named tests (CTests) with 2,182 reported
assertions and 881 direct documentation assertions; its measured critical
path was 235.110 seconds, including a 19-test observation replay with 1,308
Python assertion calls. The executed identity was macOS 26.6.2 / Darwin
25.6.0 / APFS, AppleClang 21.0.0.21000101, Debug, with
the SDK sanitizer disabled. The save source identity was
`ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd`; the
separate guest source identity was
`af74e58521d294c324c9510a2fba7432cbfcf57f2489f26c7d7045db5868734d`. The
measured host results cover 18 syscall-fault cases and 20 process-kill cases.
They qualify the tested Darwin/APFS process path only. Physical power-loss
recovery and other host commit protocols remain unqualified.

`python3 tools/verify_sdk.py --suite sanitizer` passed 18/18 lane tests with
579,704 assertions. ASan + UBSan passed 13/13 tests with 579,607 assertions
in 75.874 seconds of CTest runtime. TSan passed 3/3 tests with 97 assertions
in 42.650 seconds, covering state isolation and cold/isolation controls rather
than the host filesystem writer. ASan's
allocator quarantine does not promise exact instance-address reuse, so that
single allocator-address assertion is compiled out there; the ASan receipt
case still checks that a stale receipt is rejected, and the ordinary Debug
save suite retains the address-reuse check. Peak process-tree RSS remains
unsupported because host process inspection is denied. The sanitizer lanes
ran serially where the TSan isolation comparison uses a bounded 60-second
child timeout; the ASan hostile-state CTest has a 120-second outer timeout.
To rerun the focused receipt check:

```sh
ctest --preset sdk-asan-ubsan --no-tests=error -R '^sdk_save_receipts$' --output-on-failure
```

The existing Linux Clang CI lane runs the same route after `--suite state`.
That invocation qualifies the native save subset and reports the Darwin host
protocol as unsupported; it does not promote Linux filesystem behavior to a
qualified result or replace the measured Darwin row.

The final review follow-up and any targeted repairs are recorded in the Phase
05 review report. To rerun the portable evidence controls and sanitizer
timeouts individually:

```sh
ctest --preset sdk-debug --no-tests=error -R '^sdk_save_registration$' --output-on-failure
ctest --preset sdk-tsan --parallel 1 --no-tests=error -R '^sdk_isolation$' --output-on-failure
ctest --preset sdk-asan-ubsan --no-tests=error -R '^sdk_state_hostile$' --output-on-failure
```

## Bounded mutation corpus

Both C harnesses use seeded xorshift64 mutation, with 1,024 iterations each.
This is finite deterministic mutation, not coverage-guided fuzzing. The common
limits are 4,096 input bytes, 64 operations per input, four live instances,
1,000,000 guest-requested cycles per input, two media descriptors, 256 possible
trace events, and the existing 1 MiB mapped-plus-source storage budget.

| Harness | Seed | Named corpus cases | Unique generated inputs | Operations | Max cycles per input | Max input bytes | Peak storage |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Media | `0x6e656f67656f3235` | 10 | 1,024 | 1,034 total | 432 | 64 | within the 1 MiB cap |
| Public call sequence | `0x6e656f67656f3235 XOR 0xa17f00d5` | 2 | 1,017 | 33,169 total | 3,313 | 64 | 20,520 bytes |

The 1,114,212 sequence cycles in the run log aggregate work over all inputs; the
largest individual input requested 3,313 cycles, below the 1,000,000-cycle cap.
The harness checks valid caller-owned storage, exact rejection statuses,
repeat/reset behavior, peer isolation and bounded lifecycle recovery. No trace
events are collected by these public-API harnesses, so the 256-event ceiling is
not exercised. The mutation CTest run passed all three registered cases
(media, sequence, and minimizer), with nonzero assertions in both C entrypoints.

`tests/fuzz/regressions.json` records original diagnostic boundary inputs and
the deterministic seeds. No runtime defect was found in this run; therefore no
real failing input was minimized or promoted. The minimizer self-test validates
exact failure-ID preservation on its synthetic trigger. `findings` remains
empty in the corpus manifest.

## Planning security register gate

`python3 tests/tools/check_security_register.py <workstream> [--require-closed] [--phase NN]`
checks the `phases/*/NN-SECURITY.md` registers of one workstream, or only
`phases/NN-*/NN-SECURITY.md` with `--phase NN`. The CTest names are
`planning_security_register_consistency` and
`planning_security_register_mutations` (the latter runs the mutation suite in
`tests/tools/test_check_security_register.py`). The first is a consistency check
only: a green CTest never means the threats are closed.

The blocking threshold is `workflow.security_block_on` from
`.planning/workstreams/<workstream>/config.json` when that file sets it, and
otherwise from `.planning/config.json` (default `high`). A workstream config is
local GSD runtime state that is not tracked, so it may not lower the gate: a
value less strict than the root value (for example `critical` over `high`) fails
with `weakens security_block_on`; an equal or stricter value is accepted. A
missing or unreadable root config, an unreadable workstream config and an
unknown severity at either level fail with `FAIL:`. The `PASS:` line names the
threshold and its source (`block_on high from .planning/config.json`).

Default mode checks consistency only. The YAML frontmatter (the first `---`
block) is read as a set of top-level keys. Keys are compared after removing
quotes and case-folding for duplicate and guarded-key detection, so
`"threats_open"`, `'threats_open'` and `Threats_Open` are one key, and any
duplicate top-level key in any quoting form fails (T-04-48). The `threats_open`
and `status` declarations themselves must be spelled exactly (bare or quoted, no
case folding): `Threats_Open: 0`, `"THREATS_OPEN": 0` and `Status: verified` fail
with `<key> key must be spelled exactly`, because GSD reads the literal key. The
integer accepts ASCII digits only, so `threats_open: ٣` fails as not a bare
non-negative integer; the `verified` value stays case-insensitive (G4WR-02,
G2IN-01). A commented or indented `threats_open`/`status` key fails.
Unsupported YAML lines (flow mappings, merge keys, complex keys, anchors,
aliases, escaped quoted keys, top-level list items) fail with their line number
instead of being skipped. `threats_open` must be a bare non-negative integer,
optionally followed by a ` # comment`, and must equal the open rows at or above
`workflow.security_block_on` across every GFM table whose header's first cell,
whitespace-collapsed and case-folded, is `Threat ID`. Such a table is indented 0
to 3 spaces, may omit leading and trailing pipes, has a delimiter row with the
same cell count, and runs to the first blank line or the first line that opens
a CommonMark ATX heading (0 to 3 spaces, then 1 to 6 `#` followed by a space, a
tab or the end of the line), a blockquote (`>`) or a code fence (three or more
backticks with no backtick after them on the line, or three or more tildes).
Any other line, such as `#note`, `####### x` or a backtick line whose info
string contains a backtick, is read as a row, as GFM renders it, so a line that
is not a threat row fails as a malformed row instead of hiding the rows after
it (T-04-48, T-04-62; 04-55). Lines GFM may also treat as a table end, such as
list items or thematic breaks, are read as rows too, which fails closed. A row
without a leading pipe still counts (T-04-62). Any other line whose first
cell reads `Threat ID` (4 or more spaces or a tab of indentation, a blockquote,
no delimiter row) fails as `unrecognized threat table form at line N`. Such a table must have `Severity` and `Status` columns; one that
lacks either (for example `Sev` and `State`) is an error naming its line, never
silently skipped (GWR-01). A table that only audits threats, such as the ASVS
result table in a SECURITY.md, uses another first header cell, by convention
`Audited Threat`. The `PASS:` line lists each register's blocking count
(`blocking open: 04-SECURITY.md=6, ...`). A `PASS:` therefore means the
declared count matches the rows; it does not mean the threats are closed.

`--require-closed` additionally exits 1 and prints
`FAIL: <file>: <n> blocking open threats` for each register that still has
blocking open threats. Use it, not the default mode, as the closure check.

`--phase NN` (two digits, optionally `.N`) requires exactly one matching
register, fails otherwise, and appends `scope: phase NN` to the `PASS:` line.
It scopes a closure check to one phase, so a blocking draft row in another
phase does not affect it.

`FAIL:` reasons: missing frontmatter; a missing, commented or indented
`threats_open` key; a `threats_open`/`status` key that is not spelled exactly; a `duplicate frontmatter key`; an `unsupported frontmatter
line`; a `threats_open` that is not a bare integer; an `unrecognized threat
table form`; a `misnamed security register`; a count that differs from the rows; a malformed
row, duplicate threat ID, uncontrolled status or unknown severity; a `Threat ID`
table without Severity and Status; `status: verified` (also `"verified"` or
`'verified'`, optionally followed by a ` # comment`) with a non-zero count; a missing or unreadable
`.planning/config.json` or an unknown `security_block_on`; a workstream config
that weakens `security_block_on`; an invalid `--phase`; and a workstream name
that does not match `^[A-Za-z0-9][A-Za-z0-9._-]*$`. Table cells split on
unescaped pipes only, so `\|` inside a cell is literal.

### Closure gates

Phase acceptance runs
`python3 tests/tools/check_security_register.py <workstream> --require-closed --phase NN`.
The unscoped run counts every `NN-SECURITY.md` and `NN.N-SECURITY.md` register
(names must fully match; G2WR-04). In both the unscoped and the `--phase` run,
every `*.md` file whose name contains `security` in any letter case, directly
under the scoped phase directories (every phase directory when unscoped), is a
candidate (G4IN-01). A candidate that is not a register fails as `misnamed
security register` when it has a `threats_open` key or a `Threat ID` table, so
`4-SECURITY.md`, `SECURITY.md` and `phase-04-security.md` cannot hide open
rows; otherwise it is reported as `SKIP:` and not counted (G3IN-03). `status: verified` is matched
case-insensitively (G2IN-01). Executor-recorded fix evidence never closes a row:
threat closure needs the separate headless security-audit verdict (T-04-48).
Milestone shipping runs it without `--phase`, so every register counts there,
including draft registers of later phases: a blocking draft row blocks milestone
shipping by design. The CTest is a consistency check only. The
`.github/workflows/release.yml` workflow is not wired to this gate because the
first-playable-game workstream assigns no release version (ROADMAP); assigning
one must add the unscoped `--require-closed` to that release gate.

### Review provenance

`python3 tools/verify_playable.py --check-docs` binds review dispositions to a
revision window (T-04-38, T-04-67, WR-11, G2WR-01, G2WR-02). 04-REVIEW.md must
carry exactly one `reviewed_revision` of 40 lowercase hex characters that
resolves to an ancestor of the checked head. Each disposition that is not `open`
must cite a revision, in the form `review (04-NN, <12 to 40 hex>)` or
`` revision `<40 hex>` ``, that resolves, strictly descends from the anchor of the
review round that raised the finding (never equal to it), and is an ancestor of
the head. The anchor is per round (G3WR-05): `CR/WR/IN` findings use 04-REVIEW.md
`reviewed_revision`; `GCR/GWR/GIN` findings use the commit that added
04-REVIEW-GAPS.md; `G<n>CR/G<n>WR/G<n>IN` findings use the commit that added
04-REVIEW-GAPS-R<n>.md. An ID that matches no review round, or a round file that
is not committed at the checked head, fails. Other hexadecimal text, such as
digests, is not a revision. A missing, unresolvable or out-of-window revision
fails the gate, and review crosswalk scope paths may not contain `..`.

The gate proves ordering only, relative to the review round that raised the
finding (T-04-38, G3WR-05). It does not prove that a review ran at the cited
commit, that the verdict covered the cited files, or that they are unchanged
since; that freshness comes from the focused re-review's changed-path rule. A
`--clean --check-docs` failure that is not a reported documentation error is
recorded as `documentation-check-error: <ExceptionType>` with no message text.
After a squash merge the ordering proof above cannot hold for every row; see
"History gates after a squash merge" below.

### History gates after a squash merge

The repository merges by squash only, so the first-playable-game milestone
branch history disappears from `main`. The revision gates (review provenance,
frontend receipt evidence and rights provenance) therefore tolerate selected rows
whose cited revision is gone (G5WR-01, T-04-104). User decision 2026-10-11,
"Scope tolerance": the change is in the tooling; the repository merge settings
are unchanged. There is no repository-wide mode: tolerance is decided per row.

Scope (orchestrator resolution, 2026-10-11): `main` is a single commit, so every
phase of the first-playable-game milestone was built on this branch. The
allowlist covers pre-ship records of that milestone branch. The generator lists
only rows whose cited revision is not reachable from `git merge-base HEAD main`
and that pass strictly; rows citing a revision reachable from main are never
listed and stay strict.

History-absent rule: a cited revision is history-absent when it does not resolve, or when it resolves but is neither an ancestor nor a descendant of the checked head (unrelated history, for example a squashed-away feature branch whose objects a local clone still holds). Ancestor and descendant revisions are always strict, and unlisted rows are strict in every case. A local squashed repository that still holds the branch objects and a fresh clone without them behave identically: both tolerate an allowlisted, pin-matching row, and both are strict for an unlisted row. Rationale: with does-not-resolve alone, every developer checkout that still holds the old feature-branch objects would fail `--check-docs` permanently after the squash merge while fresh clones pass; the protection is the allowlist plus the per-record pin plus (rights) the digest of the file at the checked head, not object presence.

The per-row rule: a row is tolerated only when its revision is history-absent,
the row is listed in `docs/history-allowlist.json` with a matching per-record
pin, and, for a rights row, the committed file at its path in the checked head
(a regular file, read with `git cat-file`, never the working tree) hashes to the
recorded `sha256` and, when the item records `bytes`, has that exact size
(G7WR-03), so untracked, ignored, dirty or hard-linked
working-tree content cannot pass or fail a row differently than a fresh clone.
The result is the same function of the records, the
allowlist and the history on full history, on the squashed main and on any
branch cut from it.

Per-record pins: the 04-REVIEW.md `reviewed_revision` field, the finding's own
04-REVIEW-DISPOSITION.md table row, the canonical digest of the receipt object,
and the canonical digest of each rights item. Appending rows, rounds or prose to
a record voids no pin; editing a pinned row voids that row only, which is then
evaluated strictly. A stale row is reported by `--history-allowlist check`, not
by `--check-docs`.

Commands: `python3 tools/verify_playable.py --history-allowlist write [--base <rev>]`
generates the file (a strict pre-check; it refuses on a squashed history and on
any row that does not verify), and
`python3 tools/verify_playable.py --history-allowlist check [--base <rev>]`
reports whether the committed file is current. `--base` defaults to
`origin/main`, the ref a pull request to main is compared with, and never to the
local `main` branch, which can be arbitrarily stale (G7CR-02); run
`git fetch origin` first, or the commands refuse because the base does not
resolve.

The in-tree anchoring of the allowlist is a consistency check, not a protection
against forged rows (G6WR-01, corrected by G7WR-01). `base_revision` must be a
commit of the repository and an ancestor of the checked head, and a row whose
revision resolves must not be reachable from `base_revision`; otherwise
`--check-docs` fails with the reason and the row is dropped to strict. Dropping
cannot change a gate outcome: tolerance needs a history-absent revision, and a
row reachable from an ancestor of the head is an ancestor itself, so it was
already strict. A real but stale `base_revision` passes, and a row whose
revision does not resolve is accepted on its pin alone, because that is the
squash tolerance itself. Forged or invented rows are therefore caught only by
the CI `--history-allowlist ci` step before merge, which regenerates the file
from the pull request history; after the squash the pins are self-attested,
and signing them would be a policy change and is not done. A repeated (kind, key, revision) row is malformed. The tolerated rights
branch hashes only a normalized path that is a regular file (not a symlink) in
the checked head's tree.

The fixture rights manifest also embeds first-party source identities that are
not individual rights-inventory rows. On full history, `--check-docs`, the
public-content tests, and the SDK save and frontend gates require each cited
source revision to be an ancestor of the checked head and require its blob at
the recorded path to match the manifest's byte count and SHA-256. They require
the manifest itself to match the checked head and its exact affirmative outer
rights row. After squash, if a nested source commit is absent or remains
available but unrelated to the checked head, the outer rights row must match
its exact allowlist pin. An available unrelated commit must also contain the
recorded blob; when the object is absent, the current checked-head path must
match the recorded size and digest. Both cases report ancestry as
`unverifiable-history`; a matching blob or current byte record does not prove
that the source revision is an ancestor. Shallow checkouts perform the same
pinned outer-row check, verify any available cited blob, check current bytes,
and report shallow history separately. The required full-history
public-content job proves source ancestry before merge. A descendant revision,
an available blob with different bytes, an edited or unpinned outer row, and
any nested path, size, or digest mismatch remain errors.

CI runs `--history-allowlist ci --base <pull request base>` on every pull
request, from a full-history checkout (G7WR-02). It runs the full `check`
whenever `docs/history-allowlist.json` differs from the base or any listed
revision is an ancestor of the checked head, which holds for every pull request
from the pre-ship branch whatever it touches: a disposition row, the receipt, a
rights item or a rights file's bytes can each make the allowlist stale without
changing it. So neither a changed nor a stale allowlist can merge from that
branch. After the milestone squash merge an unchanged allowlist none of whose
rows is in the history does not apply (the check refuses on squashed history by
design, and a voided row is strict, so `--check-docs` is the gate there). No
history-independent staleness check was added (G8IN-01): after the squash an
unrefreshed edit to a listed rights file already fails the tolerated branch's
digest check, a refreshed row cites a main commit and is evaluated strictly, and
an orphaned allowlist row is inert. After the squash `ci` mode tolerates
post-squash rebinds of `rights` rows: every changed or added row must name the
current rights-inventory item's `source_revision`, carry that item's canonical
digest as its pin, and the committed bytes at the checked head must hash to the
item's `sha256` and, when recorded, match its `bytes` (CR-01). This covers both
the refreshed rights-manifest row and a listed outer rights row whose cited
branch commit was squashed away. A removed row, a non-rights row, a second row
in one group, a changed scope or `base_revision`, or any revision, pin, digest
or size mismatch still fails closed, and `check` and `write` stay strict. Apart from
those rebinds, the allowlist cannot be edited after the squash because `ci` mode
refuses on squashed history, so a gate that failed on orphaned rows could never
be satisfied. In the sanitized public checkout,
the private review, disposition and frontend receipt records are absent from
both the checked commit and the working tree. There the generator omits those
unavailable records, but still verifies every rights row strictly and emits
only rights rows. Unrelated public `.planning` documents do not change this
mode. If any private evidence record is present or tracked, the full review,
frontend and rights checks apply; a missing tracked record fails closed. The
CTest `qualification_history_allowlist` runs the same
check locally against `-DGLUEYNEO_HISTORY_BASE=<ref>` (default `origin/main`,
which must be fetched) and is registered only with
`-DGLUEYNEO_PRE_SHIP_HISTORY_CHECK=ON`.
It is off by default because the check refuses on a squashed or shallow
checkout, which includes main after the squash merge. `--check-docs` itself also
needs the history back to the allowlist's `base_revision` (a full clone, or
`--shallow-since` reaching it); otherwise it fails first with "history
allowlist base_revision is not a commit of this repository" (G7IN-01). Once squashed, the pins
are an accepted, documented residual (G6WR-01, deferred under the 2026-10-11
squash-tolerance decision): no signing scheme is added, and editing the
allowlist after the squash fails the CI check, because its rows no longer
resolve.

Pre-ship step, required before the milestone squash merge: run
`git fetch origin`, then `--history-allowlist check --base origin/main`; if it
reports stale, run `--history-allowlist write --base origin/main` (which lists
only strictly passing rows), commit the
file alone, run `check` again, then run the squash simulation with the committed
file. The allowlist docs/history-allowlist.json is tracked: plan 04-64
generated it after its last pinned-record change and proved it with the squash
simulation using the committed file. Later steps on this branch (for example
`/gsd-code-review` editing disposition rows, or a new receipt) make it stale
until this step runs.

Stated openly: listed rows are tolerated permanently on a squashed history, and
for them the ordering and ancestry proof is replaced by the digest pins; on full
history they are checked strictly only because their revisions are ancestors of
the checked head there. Ancestor and descendant revisions and unlisted rows
(including an unlisted row whose revision resolves on unrelated history) are
always strict: a row on this branch is strict until a pre-ship `write` lists it,
and rows added after the milestone squash merge are never covered because
`write` refuses on a squashed history.

Every row, tolerated or not, still gets the path-form, 40-hex, recognized-form,
known-round, round-file-committed and receipt-schema checks. Each tolerated row
is printed as `unverifiable-history: <item>` before the pass line (none are
expected on full history). On a tolerated frontend_receipt row the receipt-to-archived-snapshot content binding is not re-verified on squashed history; only the canonical receipt object digest is pinned.

Evidence: `SquashMergeHistoryTest`, and the real-repository squash simulation
(`build/playable-qualification/04-59-squash/` in round 7,
`build/playable-qualification/04-63-squash/` in round 8), which checks that a local
squashed clone and a fresh clone give byte-identical `--check-docs` output. Its
suite arbiter accepts a clone-only failure only for a repository-relative
ignored input under `build/` with a recorded provisioning command, after
verifying the input and showing that adding only that input to a fresh copy of
the squashed clone makes the test pass (a main-checkout pass is not evidence).
A tolerated rights row is checked against the file at the checked head of the
bound repository, so the suite's documentation copies judge it exactly as a
checkout does. No suite test checks out a live receipt revision, so the
qualification suite passes in full on a squash-merged clone; the live receipt's
committed-inventory binding stays pinned on full history by
`test_live_receipt_binds_its_committed_inventory_on_full_history`, which skips
with a recorded reason only when that revision is absent.
The residual, stated honestly: a test that is both history-dependent and
satisfied by supplying an ignored `build/` input cannot be distinguished
mechanically, so the history-dependent or environmental label is
executor-authored and is reviewed by the diff-scoped `/gsd-code-review`.

## Playable qualification tooling contracts

These contracts back the Phase 04 playable-tracer gates. A passing unit test is
evidence for the named behavior only; none of them closes a security register
row (see Closure gates).

- **Review-tool containment** (`tools/independent_review.py`, T-04-61,
  G2CR-01). A glob is not contained when any `{}` or extglob alternative begins
  with `/` or `~`, in relative and absolute patterns; `(` ends an absolute
  pattern's literal prefix. `check --revision` accepts exactly 40 lowercase hex
  characters (exit 2 otherwise, value not echoed) and matches the
  `Reviewed revision:` line as a whole line (G2WR-03). Any `CR/WR/IN`,
  `GCR/GWR/GIN` or `G<n>CR/G<n>WR/G<n>IN` finding ID and `T-NN-NNN` threat
  numbers are reviewable without editing the tool, and a malformed ID in the
  review ID list is rejected (G3WR-02). A pattern or path beginning with `$` is
  not contained, as for a `$` alternative inside a group (G3IN-01).
- **Qualification receipt errors** (T-04-11, G2CR-02, G2IN-03). Any error after
  the build yields stderr `receipt: receipt-error: <ExceptionType>` and a minimal
  fail receipt; if that write also fails the output is
  `receipt: receipt-write-failed`. Build-failure reasons pass through the
  scan-backed reason helper. Setup and entry (T-04-11): if the output directory
  or run directory cannot be created, stderr is
  `qualification: setup-error: <ExceptionType>`, with a minimal fail receipt
  (`reason: setup-error: <ExceptionType>`) when the output directory exists, or
  `receipt: receipt-write-failed` if that write fails. The script entry maps any
  uncaught error to `verify_playable: internal-error: <ExceptionType>` (exit 1)
  and an interrupt to `verify_playable: interrupted` (exit 130); argparse usage
  errors keep exit 2. No path prints a traceback. Limit: an import-time failure
  (a missing standard-library or `tools/private_paths.py` module) happens before
  the entry guard runs.
- **Snapshot integrity** (04-52). The clean qualification materializes the
  committed Git archive, and `verify_snapshot` runs before and after every
  lane. It compares the file and symlink rows (type, mode, size, SHA-256,
  symlink target) and the directory set, which must equal the parent
  directories of those rows. An added file, an added empty directory (for
  example `build/playable-qualification`) or a changed byte fails with
  `snapshot-inventory-mismatch` at the lane that caused it. Symlinked
  directories are rows, not directories. The receipt inventory schema and
  `inventory_sha256` are unchanged (directories are checked but not recorded).
  Limit: this proves the snapshot was not mutated between checks, not that a
  lane wrote nothing outside the snapshot.
- **Archive completeness diagnostics.** `_archive_members` rejects any differing
  committed-tree and tar-member path/type map with `incomplete-archive`. Its
  public error reports missing, extra and changed-type counts without source
  paths. For private investigation, the original `SnapshotError.archive_mismatch`
  retains expected/archived totals and up to five sorted differing relative
  paths with expected/archived types. Each path is capped at 160 characters;
  `path_truncated` identifies truncation. For a normal Python/CTest recurrence,
  set `GLUEYNEO_ARCHIVE_DIAGNOSTIC_DIR` to an existing private directory outside
  the repository before directly running Python/unittest or CTest from that
  shell (for example, `ctest --preset owned-debug -R '^qualification_runner$'
  --output-on-failure --no-tests=error`). Capture is off by default. The setting
  is stripped from Git/build/frontend children launched through
  `clean_environment`, including qualification Runner children; it applies to
  the directly invoked diagnostic process, not those nested lanes.
  On this rejection, `create_snapshot` writes a unique mode-0600
  `glueyneo-archive-mismatch-*.json` with the immutable commit, archive SHA-256
  and bounded mismatch metadata. Reports appear only after a complete write;
  stdout, stderr and public receipts contain no diagnostic directory or source
  paths. An invalid/unavailable sink preserves the original rejection and
  reports only that private capture was unavailable. Keep these files outside
  Git and retain the failed archive separately when available. Wrapped
  documentation errors retain the original exception as their cause. Unsafe archive paths
  still fail before mismatch metadata is collected. These diagnostics do not
  establish a cause or clear an earlier failure when a later run passes.
- **Phase 05 historical G3 source disposition.** The three 05-27 content gates
  use `tools/g3_source.py` only for the private-root predicate. Commit
  `63c1d2c217887c35de68f847ed0db59de6c6250e`, path `tools/verify_playable.py`,
  and the SHA-256 of its complete added-line text must all match before the
  exact generic temporary suffix is substituted for root scanning. The rest
  of that text is still root-scanned; identity detection and every other G3
  rule scan the original bytes. Unknown revisions, paths and byte changes
  receive the original fail-closed detection. Binary, ownership and diagnostic
  commit provenance gates retain their separate checks. This disposition does
  not change `tools/private_paths.py`, authorize a file or commit exemption,
  diagnose archive-completeness failures, or authorize a private scenario run.
  Run `python3 -B tests/tools/test_g3_source.py` for the source-disposition and
  embedded-gate regressions; historical cases are explicitly skipped in a
  source archive without Git history. The oracle is the reviewed source
  literal and exact immutable addition, not output from a reference emulator.
  Admitting this original MIT regression source adds one affirmative rights
  inventory item, intentionally increasing the exact repository-inventory
  assertion from 46 to 47; byte, path, notice and provenance checks remain
  unchanged.
- **Frontend receipt currency.** The tracked receipt is current only while no
  receipt-bound path has changed since its `source_revision`: anything under
  `src/`, `include/`, `third_party/`, `tests/fixture/` or `tests/libretro/`, or
  `tools/verify_playable.py`, `tools/private_paths.py`, `CMakeLists.txt` and
  `CMakePresets.json`. `--check-docs` binds a receipt to its own committed
  snapshot inventory and does not detect later changes, so a gap round that
  changes a receipt-bound path re-qualifies pinned RetroArch before citing the
  receipt.
- **Evidence recording** (G2WR-05, G4IN-02). First-time generation with absent
  files works. Rollback unlinks files that did not exist before, continues past
  a failed restore and raises `evidence rollback incomplete: <names>` (base
  names only) for files whose content was not restored. A failure removing a
  `.restore` or `.tmp` file never aborts the rollback or replaces the original
  error. Such leftover files are reported apart from unrestored files: after a
  full restore the error is `evidence rollback complete; could not remove:
  <names>`, and with unrestored files the `incomplete` message gains a
  `; could not remove: <names>` clause (G3WR-04). Any surviving `.tmp` file is
  named, and the original failure is always the `__cause__`. A write that
  succeeded returns normally even if a temporary could not be removed. An
  interrupt or exit is never replaced by that error: it is re-raised unchanged
  with the leftover report on stderr.
- **Lane timeouts** (G2IN-02, G4WR-01, G4WR-03). Output is drained during the
  SIGTERM grace without reaping the leader; the no-signal-after-reap invariant
  (T-04-54) is unchanged. The lane pipe is binary: the first segment, the
  drained chunks and the genuinely new tail are kept as bytes, joined in
  emission order and decoded once as UTF-8 with replacement, with one newline
  translation, so each segment is recorded once, CRLF written during the grace
  is translated and a character split across segments is whole. The earlier
  segment survives a detached descendant that keeps the pipe open (the second
  collection is bounded by `LANE_AFTER_KILL_SECONDS`, then the leader is reaped
  and the parent's pipe end closed). A lane that closed its own stdout and kept
  running is still signalled, because a closed stream no longer stops the group
  signals. Non-UTF-8 output is recorded with U+FFFD on both the normal and the
  timeout path, and no decode error escapes `Runner.command`. The lane-signalling
  regression tests wait (bounded, 30 s) for a single child ready marker,
  `lane.ready`, before the lane timeout starts, so a slow interpreter start
  cannot turn into an output failure (G5WR-02).
- **Smoke harness** (G2WR-06). A signal deferred in the launch window is always
  raised as `interrupted`, even when launch raises; a child-PID record failure is
  reported as `pid-record`, not `launch`, by both paths. The actual smoke
  (`run_smoke`) builds one diagnostic whose detail keeps the error class
  (G3IN-02). The diagnostic launch probes record `survived_window` as unknown,
  still kill the started frontend, and the probe comparison reports the finding
  `diagnostic-pid-record-failed` (G3WR-03). The diagnostic runner
  (`run_diagnostics`) stops after a `pid-record` failure of the first probe: it
  does not launch the second probe, which could not trust the PID file, and
  records it as `{"status": "not-run", "reason": "skipped-after-pid-record"}`
  (G4IN-03).
- **Rights provenance** (G4WR-04, T-04-103). `rights_revision_errors` in
  `tools/verify_playable.py` checks every `docs/rights-inventory.md` row whose
  path is not under `third_party/` (those cite an upstream pin and are exempt).
  The rule has five parts: `path` is a relative POSIX path (non-empty, not
  starting with `/`, no `..` segment, no leading `-`); `source_revision` is 40
  lowercase hex; it resolves to a commit; it is an ancestor of the checked head;
  and the blob at `path` in that commit hashes to the recorded `sha256`. The path
  form and the hex form are checked before any Git call, so no unvalidated
  inventory value becomes a Git argument. The path-form check precedes the
  `third_party/` exemption, so `third_party/../x` is rejected, and an `items`
  value that is not a list is a malformed inventory (G5IN-01). Rows of the
  milestone branch whose revision is history-absent after a squash merge follow
  "History gates after a squash merge". `--check-docs` raises on the first
  error whenever a repository is available, and the `qualification_runner` CTest
  runs the same check on the real repository. A source archive without `.git`
  skips that CTest case visibly. The refresh writes the last commit that
  changed the file by convention; the gate does not require it.

### CTest registration

`planning_security_register_consistency` is registered when
`.planning/workstreams/<name>` exists. The cache variable
`GLUEYNEO_PLANNING_WORKSTREAM` defaults to the empty string, meaning auto: the
`first-playable-game` workstream when present, with no test and a status message
in a source archive. An explicitly set name that names no
`.planning/workstreams` directory fails configure with
`GLUEYNEO_PLANNING_WORKSTREAM=<name> names no .planning/workstreams directory`.
The mutation suite stays registered unconditionally.

## Phase 05 MVS lane evidence (2026-10-14)

The configured SDK MVS lane is this exact ten-case inventory:

- `mvs_synthetic_trace`
- `mvs_media_contract`
- `mvs_import_contract`
- `mvs_failure_diagnostics`
- `mvs_import_mutation`
- `mvs_callback_contract`
- `mvs_boot_checkpoint`
- `mvs_attract_predicate`
- `mvs_board_behavior`
- `mvs_import_fuzz_corpus`

`mvs_synthetic_trace` imports the original synthetic bundle and executes its
boot checkpoint once. Callback checks run in `mvs_callback_contract`; P1 and
bus-fault checks in `mvs_boot_checkpoint`; attract/stall checks in
`mvs_attract_predicate`; and media/zoom checks in `mvs_media_contract`.
These dedicated cases retain the full assertions without repeating their
content loads in the smoke test. The smoke test retains its 60-second limit.

Historical nine-case receipts remain dated evidence and are not the current
inventory. At source revision
`e3cdebb395ca1ace8a6a54fe1fb4b309372c18c5`, the configured owned Debug run
executed 66 cases: 65 passed and `owned_cpu_inventory_check` failed because
the `CMakeLists.txt` source-manifest record was stale. All ten MVS-labeled
cases, including `mvs_failure_diagnostics`, passed. The run's private
mode-0700 archive-capture directory produced zero mismatch reports. This is a
measured partial gate, not an owned Debug pass; later SDK and sanitizer gates
and a selected-media observation were stopped at that failure.

### Plan 05-31 source-manifest reconciliation — 2026-10-15

The 05-30 CTest registration changed the authored `CMakeLists.txt` blob, so the
owned CPU source manifest correctly rejected its old file identity. Plan 05-31
used the existing `inventory.py refresh-manifest` generator; the only changed
manifest record is `CMakeLists.txt`. Its SHA-256 changed from
`25cc6cf4216e374b032e8a37215e3f00f9fefbb7d4bee0a393f9ec66330ed465` to
`fa9d01ea9081cb3c475a68253b6e64ad51ea91c51b58bedf16c2cb4864648540`. All 38
closure paths and other manifest fields are unchanged. The owned CPU source,
header, state inventory, timing tests and historical `acceptance-results.json`
remain byte-identical to the pre-refresh capture. The current manifest check
passes for 31 fields and 10 compiled sources. This reconciles source identity;
it does not qualify additional CPU behavior or rewrite the historical
acceptance receipt.

The separate `inventory.py self-test` currently fails before reaching its
mutation controls: it removes the final `bus_cycles` field and receives that
correct missing-field error, but its expected message is still hard-coded as
`reset_signal_events`. The generator and its rules remain unchanged; see
Phase 05 `deferred-items.md` for the preserved out-of-scope gate defect.

## Runtime writable-storage audit

`libretro_callback_test` intentionally links two runtime copies: the core's
private copy and the independent native reference. The CTest
`runtime_writable_storage` (label `qualification-tools`) runs
`tests/tools/check_runtime_storage.py` with the configured `nm` over the
runtime library and fails on any object symbol in writable data or
zero-initialized storage, so the two copies provably share no mutable global
state. There is no allowlist: a never-written table is made `const`. The audit
reports Mach-O sections `__DATA,__data`, `__DATA,__bss`, `__DATA,__common` and
the thread-local `__DATA,__thread_data`, `__DATA,__thread_bss` and
`__DATA,__thread_vars`, whatever the symbol binding (`external`, `private
external`, `weak external`, `non-external`), and unlinked `(common)` symbols
(T-04-56, WR-08), and ELF symbol types `D d B b G g V v` plus common
(`C c`) and small-data (`S s`). It cannot pass vacuously: `nm` output in which no
line parses as a symbol fails with `no symbols parsed`. On Windows, or with an
empty `--nm`, it reports `unsupported` (CTest skip code 77) instead of passing; a
failing `nm` still fails. The unit tests (`runtime_writable_storage_audit`) cover
canned Mach-O and ELF `nm` output.

Sanitizer builds retain the same strict symbol parser and build a storage-audit
archive from the production runtime source list with the production compile
properties and a final `-fno-sanitize=all`. The audit compares actual compile
commands: source closure and all options except output filenames and that final
override must match. Missing sources, changed definitions, or a later inherited
sanitizer option fail. `nm` still rejects every writable symbol, including any
remaining instrumentation metadata. Sanitizer execution uses the instrumented
runtime; this separate archive establishes the source's mutable-global property,
not absence of compiler-generated storage in an instrumented binary.

The configure-time `sdk_private.h` guard in `CMakeLists.txt` stays heuristic and
is an accepted residual: it inspects direct `.c`/`.cpp` sources only, top-level
targets only, ignores generator-expression links, and is enforced in static
builds as the early warning for the shared-build link failure. The storage
audit, not the guard, is the isolation control.

## Private-path scan limits

Receipts, smoke output and the artifact inventory pass through
`tools/private_paths.py` before they are written. Generic roots (`/tmp/`,
`/Users/` and the rest) match only at a path start (04-24), so repository
relative paths such as `.planning/tmp/notes.md` and `tmp/home/x` pass. Full home
paths are rejected in every canonical form (separator, percent and Unicode
variants, including composed and decomposed spellings of the same accented
character, which are normalized together, T-04-11). The bare home-directory name is also rejected as a token, with one
documented exception: when the casefolded name is a generic service-account
name (`runner`, `build`, `admin` and the rest of `SERVICE_ACCOUNT_NAMES`) and
`GITHUB_ACTIONS` equals `true`, the bare name in prose is not rejected, because
it is not a personal identifier on a hosted runner. Personal usernames are
rejected everywhere and a developer host is never relaxed, even with a generic
account name. Exporting `GITHUB_ACTIONS=true` on a host whose account has a
generic name disables only that bare-token check. This residual is accepted as
register row T-04-60 (low).

A specific root (the checkout, the temporary directory, the home directory)
matches anywhere inside a value, so unrelated text that merely embeds one is also
rejected. This over-matching is a deliberate fail-closed limit (GIN-01): matching
is never narrowed to avoid it. A structure that cannot be serialized to JSON fails
closed as `unscannable-value` (GIN-02).

## Unsupported coverage

The matching AppleClang libFuzzer archive is absent on this host, so no
coverage-guided libFuzzer lane was built or run locally. The hosted workflow
selects only the exact compiler/runtime combinations listed below. Other
operating systems, compilers, hardware profiles, arbitrary hostile host
pointers, and real-game compatibility are not qualified by these finite
diagnostic checks. A hash, bounded mutation pass, or reference-emulator result
does not establish hardware truth.

## Current platform and cost evidence

### Package consumption support matrix

This matrix is owned by the SDK package and downloaded-consumer checks. Its
identity fields are the published source/artifact, OS and architecture,
compiler and SDK, build configuration and linkage. The only outcome values are
`pass`, `fail`, `unsupported`, `skipped`, and `unknown`. A failure is retained;
skipped means the row did not execute, and unknown means no matching
observation exists. Neither state is promoted to pass. Native exchange,
durable host publication, and frontend operation evidence have their own
matrices in [native state](native-state.md), [native save](native-save.md),
and [frontend continuation](frontend-continuation.md).

| Source/artifact identity | OS / architecture | Compiler / SDK | Configuration / linkage | Outcome | Result identity |
|---|---|---|---|---|---|
| v0.2.1, source `fdc241e0f554d61c7a270cad141fd51c2aa2b334`; `glueyneo-sdk-0.2.1-linux-x86_64.tar.gz`, SHA-256 `c596341c0d83829e1112b35fc92fb255590a0df87258da22717c9476d25b3c7e` | `ubuntu24@20260927.320.1`, Linux x86_64, glibc 2.39 | GNU 13.3.0; CMake 3.31.6; Ninja 1.13.2 | Release package; downloaded C17 consumer in Release against both static and shared packages | `pass` | CI run 40222108429; release run 40222108594 |
| v0.2.1, same source commit; `glueyneo-sdk-0.2.1-macos-arm64.tar.gz`, SHA-256 `4ed8cfcb60e51f6046a23e4340478107aa5dd64c112b22854b63b3fe81cd11c6` | `macos15@20260907.0337.1`, macOS arm64, SDK 15.5 | AppleClang 17.0.0.17000013; CMake 4.4.3; Ninja 1.13.2 | Release package; downloaded C17 consumer in Release against both static and shared packages | `pass` | CI run 40222108429; release run 40222108594 |
| v0.2.1, same source commit; `glueyneo-sdk-0.2.1-windows-x86_64.tar.gz`, SHA-256 `6aefffd47053667262da7a610a1813041010fc7a04022b950dd46664e1e70dd0` | `win25-vs2026@20260925.250.1`, Windows x86_64, Windows SDK 10.0.26100.0 | MSVC 19.51.36260.0; CMake 4.4.3; Ninja inside the Visual Studio environment | Release package; downloaded C17 consumer in Release against both static and shared packages | `pass` | CI run 40222108429; release run 40222108594 |
| Local source guide at `197810eb4c4b971020f593685795ebb343b8f2c6`; manifest version `0.1.0`; no published artifact | Darwin 25.6.0 arm64 | AppleClang 21.0.0.21000101; CMake 4.4.3; Apple SDK identity not recorded by this guide run | Staged Release source build; static and shared installed targets; C17 consumer | `pass` | `sdk.docs.runnable-entry-guide`: 28 commands, 12 result records, 143 assertions |
| Current Phase 07 Linux Clang sanitizer consumer gate at source `197810eb4c4b971020f593685795ebb343b8f2c6`; no Linux artifact was built by the local guide run | Linux x86_64 hosted Clang lane; exact runner/compiler result for this source is not observed | Compiler / SDK identity `unknown` for this source revision | Installed sanitizer consumer check; hosted result remains required | `unknown` | BUILD-05 remains pending until the exact hosted result in 07-08 |

The v0.2.1 rows qualify that release's bounded diagnostic package. They do not
place the later continuation/persistence examples in that older artifact. The
local row is the exact command run for the current source guide, not a hosted
or published package result. The archive names and digests are retained in the
[published expected manifest](../.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-phases/03-distributable-release-qualification/03-PUBLISHED-EXPECTED-MANIFEST.json).

The current hosted qualification is bound to source revision
`fdc241e0f554d61c7a270cad141fd51c2aa2b334`. [CI run
40222108429](https://github.com/szTheory/glueyneo/actions/runs/40222108429)
passed its seven-lane aggregate with 1,159,842 total checks: 1,159,040 matrix
assertions and 802 public-content input checks. Its maximum cold-build duration
was 42.427865 seconds. The measured matrix-command critical path was 72.156
seconds, and summed matrix-command execution was 3.5422573167 runner-minutes.
These command measurements exclude checkout, upload, aggregate, and other job
overhead; they are not the workflow's end-to-end critical path or GitHub billing.

The same commit is published as [SDK v0.2.1](https://github.com/szTheory/glueyneo/releases/tag/v0.2.1).
[Release run 40222108594](https://github.com/szTheory/glueyneo/actions/runs/40222108594)
passed the archive checks and all three downloaded consumers before publishing.
The archive compiler profiles were GNU 13.3.0 on Linux x86_64 (`ubuntu-24.04`),
AppleClang 17.0.0.17000013 on macOS arm64 (`macos-15`), and MSVC 19.51.36260.0
on Windows x86_64 (`windows-2025`, Windows SDK 10.0.26100.0); the Windows
archive build uses Ninja inside the Visual Studio environment. Pull-request CI
exercises the four Linux lanes (Clang, GNU, sanitizer and fuzz). The scheduled
platform workflow exercises macOS AppleClang and Windows MSVC when `main` has
changed, and the release workflow builds and verifies all three platforms
before publication. This evidence qualifies only these named
profiles. The declared CMake 3.20 floor, other compiler/platform combinations,
original hardware behavior, and general game compatibility remain unqualified.

The `mvs_import_fuzz_corpus` CTest carries a 2700-second allowance. Its cost is
`O(allocations per normalize)` because the lifecycle control probes every
allocation point, and one normalize currently expands the archive once per
catalog set. Phase 24 grew the catalog from roughly seven sets to 21, which
tripled allocations per normalize (60 to 185): the test measured 159.6 seconds
before that phase and 600.2 seconds after on an M-series macOS host, and it
exceeded the former 900-second bound on a hosted `linux-clang` runner. The
sanitizer build of the same corpus shares the allowance; it previously needed
900 seconds after one hosted run completed its whole suite in 576.9 seconds and
the next hit the former 600-second bound at 600.12 seconds (run `49913811352`).
The hosted macOS `mvs` CTest lane inherits the same 2760-second lane timeout
because it wraps this corpus. No corpus member, assertion, or individual test
bound is reduced. The durable fix is to expand once and match every catalog set
against the already-expanded bytes; until then the allowance covers the
measured cost rather than the intended one.

The exact local profile recorded by the committed-head Phase 03 matrix is
AppleClang 21.0.0.21000101, macOS arm64 (`Darwin-26`), Apple SDK 26.5, CMake
4.4.3, Ninja 1.13.2, Debug, with the SDK sanitizer disabled. At source revision
`2054c3d6d07427d0e4a045b2388bcc933478bec9`, its local diagnostic and installed
consumer checks passed 36 cases and 1,440 assertions in nine lane executions.
The measured local lane duration was 9.374 seconds and one clean configure/build
took 1.636 seconds. These are measurements of that local invocation only; they
do not establish a supported platform range, hosted critical path, or GitHub
runner-minutes.

The first complete hosted matrix passed at source
`2c7926383222cee174ede5ddde06374b43002191` in [CI run 37525280735](https://github.com/szTheory/glueyneo/actions/runs/37525280735).
It exercised these exact combinations with nonzero SDK assertions:

| Lane | Exact compiler and SDK/userspace | Image / architecture | Result |
| --- | --- | --- | --- |
| linux-clang | Clang 18.1.3; GNU/Linux userspace glibc 2.39 | `ubuntu24@20260927.320.1` / x86_64 | pass |
| linux-clang-fuzz | Clang 18.1.3; GNU/Linux userspace glibc 2.39 | `ubuntu24@20260927.320.1` / x86_64 | pass |
| linux-clang-sanitizer | Clang 18.1.3; GNU/Linux userspace glibc 2.39 | `ubuntu24@20260927.320.1` / x86_64 | pass |
| linux-gcc | GNU 13.3.0; GNU/Linux userspace glibc 2.39 | `ubuntu24@20260927.320.1` / x86_64 | pass |
| macos-appleclang | AppleClang 17.0.0.17000013; macOS SDK 15.5 | `macos15@20260907.0337.1` / arm64 | pass |
| windows-msvc | MSVC 19.51.36260.0; Windows SDK 10.0.26100.0 | `win25-vs2026@20260925.250.1` / AMD64 | pass |

Primary runtime checks use Debug/NONE with static/shared installed Release
consumers; the sanitizer and seeded-fuzz jobs retain separate instrumentation.
Linux uses CMake 3.31.6; macOS/Windows use 4.4.3; all use Ninja 1.13.2.
The matrix recorded 1,159,040 SDK assertion executions, 33.479 seconds for the
slowest verifier lane, 27.010 seconds maximum cold build and 1.601 summed
verification minutes. GitHub timestamps show 112 seconds run elapsed and
3.083 summed job wall minutes including setup. Verifier execution, workflow
elapsed time and billed cost are distinct; no billing multiplier or rounding
is included. The schema's slowest-lane “critical path” excludes queue/setup and
is not the workflow's end-to-end critical path.

The [hosted receipt](../.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-phases/03-distributable-release-qualification/03-CI-HOSTED-RECEIPT.json)
retains exact job/build/fixture/binary identities and seven previous failed
attempts. Those results apply to their recorded source revision and do not
establish a broader platform range, original-silicon behavior, or general-game
compatibility. The v0.2.1 evidence above supersedes the earlier statement that
publication and downloaded-archive checks were pending. Failed, skipped,
unsupported, and unknown outcomes remain distinct and cannot contribute passing
assertions.

A new SHA requires new evidence for claims about that SHA; documentation-only
planning edits do not invalidate the retained exact-source release qualification.
The release App's scoped authority, recovery and publication observations are
recorded separately from compiler and diagnostic correctness.

The later PR head `2c1b40bc27980da6d3d29fd3ef42436ce8e6b8e1` also passed all six
matrix lanes, `public-content`, and `ci-policy` in [CI run
37618668537](https://github.com/szTheory/glueyneo/actions/runs/37618668537).
That run extends the pass outcome to that exact revision. The detailed
compiler, SDK, assertion, and artifact table above remains bound to
`2c7926383222cee174ede5ddde06374b43002191`; the later run's timings do not
replace those measurements. At that time the protected merge and release
evidence were pending; v0.2.1's later exact-source results are listed above.
First-time fork approval and execution remain deferred and unverified.

The rights inventory currently contains affirmative records for the shipped
original diagnostic material and pinned Unity subset. No commercial game ROM,
BIOS, private corpus, or private capture is licensed into the release. Any new
item without an affirmative record tied to exact bytes remains excluded and its
rights status unknown; a clean content scan cannot resolve that question.

## Required CI aggregate

The focused selectors are `matrix` (SDK diagnostic CTest groups and installed
static/shared consumers), `release-consumer`, `ci-policy`, `public-content`,
`sanitizer`, and `fuzz`; `all` retains the full local verification path. The
`public-content` selector first runs bounded scanner regression fixtures, then
scans the actual selected source/history and rights inventory. Disposition
fixtures retain exact available audited blobs without scanning unrelated local
refs; the actual scan keeps its existing limits and fails closed. Release
consumer setup copies only tracked distributable source paths, so ignored local
qualification data cannot inflate fixture setup or enter its source tree.
The matrix command is `python3 tools/verify_sdk.py --suite matrix`. It records
compiler, SDK, runner image, architecture, build and fixture identities from
the active runner. Sanitizer and seeded mutation controls run as separate Linux
Clang lanes in `.github/workflows/ci.yml`.

The local MVS CTest lane additionally binds the importer executable selected by
the generated CTest commands to its artifact digest and complete source closure,
including the vendored zlib sources, headers, license, and CMake build inputs.
The collector checks that proof immediately before and after the named MVS test
run and rejects a missing, substituted, or stale importer identity. Before the
SDK Debug build, it removes the existing importer artifact and requires the
build to recreate it before the expected digest is captured. This rejects a
same-path substitute present before collection begins. Existing non-MVS
evidence records may omit this MVS-specific field.

CI always starts the `ci-policy` aggregate for pull requests and pushes to
`main`; branch protection should require the current `CI / ci-policy` check.
The workflow has no path filters. Its internal classifier sends recognized
documentation-only changes through the public-content gate and sends source,
build, package, release, unknown, and unclassifiable changes through the full
matrix. Missing or failed jobs, cancelled or empty lanes, zero assertion counts,
stale source revisions, and absent receipts fail the aggregate. Pull request
jobs use the workflow's read-only `contents: read` token, contain no secrets,
and use `pull_request`; GitHub's first-time contributor workflow-approval
safeguard remains active where repository settings require it. There is no
privileged PR job that consumes or executes an uploaded PR artifact.

Successful hosted runs retain per-lane receipts and an aggregate under
`evidence/sdk/ci-aggregate.json`. Failed matrix commands upload a bounded
failure receipt. CTest failures and outer CTest timeouts preserve the named
failed test's redacted `LastTest.log` block when it is fresh, regular, and still
has the same file identity when opened. For failed cases missing from a partial
log, and when that log is missing, stale, unsafe, or oversized, the collector
selects output from the captured verbose CTest stream when it can bind it to a
non-passing result row, including an exception. If no failed-case block can be
bound safely, unrelated verbose output is withheld. The collector rejects symbolic links, substituted
files, stale logs, and oversized logs. Each receipt also records the captured
CTest output SHA-256, byte count, and truncation status. The
sanitizer lane carries parsed per-test diagnostics into the aggregate. A local
artifact-path fixture verifies that a failed assertion survives redaction and
canonical JSON serialization, and that a substituted log cannot expose its
target; it does not establish a hosted result. GitHub Actions run
`37618668537` passed the six named matrix lanes and `ci-policy` at exact PR head
`2c1b40bc27980da6d3d29fd3ef42436ce8e6b8e1`; the detailed toolchain and
assertion receipt above belongs to the earlier exact source revision. A
read-only API check at that earlier qualification observed the strict
`CI / ci-policy` check and one approval, with stale reviews dismissed and
approval required after the last push. That dated configuration observation
did not itself establish a protected merge. PROJECT-D-50, approved on
2026-10-25, now accepts independent exact-SHA GSD review with strict protected
current-head checks and zero GitHub-account approvals. The v0.2.1 delivery
receipt records actual protected expected-head merges, required checks and
release App publication. First-time fork approval and execution remain deferred
and unverified; an owner PR does not establish a live fork event.
These receipts establish only the named outcomes at their recorded revisions,
not a broader platform range. Runner execution minutes and matrix critical path
are computed from measured verification command durations after checkout; they
exclude checkout/upload overhead and GitHub's billing rounding. They describe
those observed lane commands only.
Public-content scanning is detector coverage, not proof
that every private value is absent, and it cannot establish redistribution
rights.

## Phase 22 measured CI throughput

Measured 2026-12-20 from real hosted GitHub Actions runs. Three bases are
recorded and are never interchanged:

- **workflow wall clock** — the run's API `created_at` to `updated_at`,
  including checkout, setup, and queue time.
- **runner-minutes** — the sum of each job's API `started_at` to `completed_at`,
  divided by 60; it includes job setup and checkout and is not a cost figure.
- **verifier command durations** — the per-lane `duration_seconds` and
  `critical_path_seconds` recorded inside each lane receipt; they exclude
  checkout/upload and describe only the observed verification commands.

| Event | Phase | Run | Date | Source revision | Workflow wall clock | Pole lane | Pole lane duration | Summed runner-minutes |
|-------|-------|-----|------|-----------------|---------------------|-----------|--------------------|-----------------------|
| pull_request | before | 50112657121 | 2026-12-17 | `d0dba9af9324` | 1258 s (recorded baseline) | linux-clang | 1221 s | 48.98 |
| pull_request | after | 50576116903 | 2026-12-20 | `d04c83982c61` | 783 s | linux-gcc | 729 s | 46.3 |
| release | before | 50127904851 | 2026-12-17 | `0f8fdc5e8b4c` | 1809 s | Windows queue wait 780 s | — | 43.45 |
| release | after | pending at milestone close | — | — | pending at milestone close | — | — | — |

The after pull-request per-lane workflow wall times were linux-gcc 729 s,
linux-clang-sanitizer 701 s, linux-clang-fuzz 644 s, and linux-clang 627 s;
classify 8 s, public-content 30 s, and ci-policy 39 s. The pull-request pole
moved from linux-clang (1221 s before) to linux-gcc (729 s after), and
linux-clang fell from 1221 s to 627 s once the frontend callback/registration
suite moved to the fuzz lane. The release after row is pending at milestone
close because the Release workflow only runs from `main`; its first measured
run waits for Phase 22 to merge. The release before row carries the recorded
~13-minute (780 s) Windows queue wait; the exact `started_at` delta for that run
was 792 s.

The measured after pull-request matrix lanes were all green. Its required
`ci-policy` aggregate initially failed only because the post-squash history
allowlist freshness check applies when the rights manifest changes and cannot
regenerate on a squashed history. CR-01 is resolved by a CI-only tolerance that
accepts post-squash rebinds of `rights` rows when the row revision and pin match
the current rights inventory item and the checked-head bytes hash to that item's
`sha256` and, when recorded, match its `bytes`; every other delta still fails
closed, and `check` and `write` stay strict. Exact numbers are in the private
`22-CI-THROUGHPUT.json` receipt.

## Phase 05 Plan 05-32 inventory self-test repair

On 2026-10-15, before the first source or test repair, Plan 05-32 froze its
immutable entry at `3e537838f556edbe93bb2400efaf6bd213677668` (tree
`68a0f3bc48a1bf2dd685cd591f0efbb14d2869ba`). The SHA-256 of the complete
`git ls-files --stage -z` index inventory was
`34b04960678952d13f6a7623af92e7c6c8228b05b7719cbd4396526cd9d5d612`.
All five declared repair paths were clean in both index and worktree. The
ignored, mode-0700 `local/qualification/05-32-entry/` contains 46 read-only
source and history snapshots: five repair sources, 21 unchanged source,
contract, timing, acceptance, oracle, budget, scanner and rights files, and 20
Phase 05 validation, ledger and 05-27/05-30/05-31 plan, summary, review and
history files. The separately checksum-bound entry manifest records all five
repair blob/content identities, unchanged-path identities and the snapshot
inventory. Its SHA-256 is
`e2dea4cbc88378833dd757e6735eb64535d375f5cb85830af45a2b58d35b3092`; the
checksums manifest SHA-256 is
`589d117ffe9b0d39cd7f6ae1c0df129a5a9c9ae24c451d3af1f0f3ec27dda65c`.
Together the snapshot files and entry manifest have 47 checksummed items. All
private payloads and the raw test report remain ignored local evidence.

| Repair path at entry | Git blob | SHA-256 |
|---|---|---|
| `tools/owned_cpu/inventory.py` | `a5b474e83eb4ea4086c527e8f533747e8ad865bf` | `8d5be1ea3abc0dc51f1e1c7ef756798feae545d9a06fd2d8ead42d71961dff5b` |
| `tests/owned_cpu/test_inventory.py` | `03ff58e023304996d6bcc46a2553c1da9966d6a2` | `1e7de1d4866eea31ce22d168bf714b1b4f5e7a74c4aa030335c36f950d487c74` |
| `experiments/owned_cpu/state-inventory.json` | `9af5bc735c712d683a6aad32c7dcfed223b7acf8` | `49d5eedcc5570d29f1ff6f76b37e44a5c8805164d584e5c93a5ea8aa9cc30d01` |
| `experiments/owned_cpu/source-manifest.json` | `ee990337695b9932a0655fd9ba38a603705c14d7` | `745bc9a23c1f3b4fbf80843cb9709de266012b6e559b981fc2c84d6cd467ca50` |
| `docs/testing.md` | `b6d7a72c44a1b038ac70f89738afe1b7c02c0e00` | `d181dbc9ed6063d9b8a4d123143543927ec69f8fd401998c4db4947813739253` |

The test-first command
`python3 tests/owned_cpu/test_inventory.py InventoryControls.test_self_test_reaches_every_mutation_control InventoryControls.test_self_test_rejects_suppressed_named_control -v`
ran two tests and exited 1. The target test failed because the actual
`run_self_test` removes the final `bus_cycles` row while asking for the named
`reset_signal_events` rejection, so it stops before the later named and
manifest controls. `gsd_run check tdd-red-evidence` classified the unchanged
captured unittest report as `RED_EVIDENCE_OK`; the complete report remains in
ignored local evidence. This records the original failure before the
implementation changed. The dated 05-31 failure above remains historical
evidence and is not rewritten by this repair.

After GREEN, the two new entry-point regressions passed (2/2), the complete
owned inventory Python suite passed (13 tests), and the actual inventory
self-test passed. The inventory check reports 31 owned fields and 10 compiled
sources. The committed repair source identities are
`tools/owned_cpu/inventory.py` SHA-256
`576a0a5a37cacf441f56daa2aa292f7d507f3da9fa0e648c9c7677c047659250` and
`tests/owned_cpu/test_inventory.py` SHA-256
`526e09b25d292a87f6fc3b857e24b1ae671df0068580ef6176d68cd82c34465f`.
Only these two `source_hashes` entries changed in `state-inventory.json`.
After that commit, the existing generator updated exactly three manifest
records (`inventory.py`, `test_inventory.py`, and `state-inventory.json`),
changing only their `sha256` values. The manifest still has 38 paths in the
same order; every other record and top-level value is equal to the immutable
entry copy, including the `CMakeLists.txt` record
`fa9d01ea9081cb3c475a68253b6e64ad51ea91c51b58bedf16c2cb4864648540`.
The immutable CPU, header, private-state, timing, acceptance, oracle, budget,
scanner and rights identities remain unchanged. The owned Debug configured
denominator remains 66 pending the complete current gate; no CMake test
registration changed.

## Phase 05 Plan 05-32 current gates — 2026-10-15

The repaired inventory entry point is green on the real current document: the
two targeted regressions pass, the complete owned inventory suite passes 13
tests, `inventory.py self-test` reaches every named and four manifest control,
and `inventory.py check` reports 31 fields and 10 compiled sources with zero
mutable globals or callback-owner mutation. The full owned Debug CTest suite
passes 66/66 (126.92 seconds) with the existing private archive-capture sink
enabled; it produced no mismatch capture. This does not explain either
historical archive failure.

| Gate | Actual result | Evidence boundary |
|---|---|---|
| SDK Debug MVS/Z80/storage | 18/18 CTests pass; SDK matrix controls 8/8; evidence 28 cases and 62 assertions pass; qualifier freshness passes | Synthetic/build/identity controls only; no selected boot claim |
| Pinned sources | MVS S25, S25b, S25c, S25d and S25e pass; the pinned Z80 source/state/license check passes | Exact existing source identities; no pin or dependency changes |
| Owned ASan/UBSan | 66/66 CTests pass (132.38 seconds) | Current owned Debug target |
| SDK ASan/UBSan | 53/53 CTests pass | Current SDK target |
| SDK MVS/Z80 TSan | 16/16 CTests pass (136.65 seconds), with no exclusions or unsupported cases | Required MVS/Z80 selection |
| Phase 04 docs and public content/history | Pass; 48 rights rows, 136 current source files, 3,724 history files and zero findings | Detector coverage only; no redistribution-rights claim |

The task-2 G3 run passed after commit `19367c7` (188 segment-3 commits,
196 local media digests, 49 media names, zero guest PCs). Task-3 G3 is rerun
after each task-3 commit and its final result is recorded in the execution
summary. Full logs and raw private reports remain in ignored local qualification
storage. Before the required fresh review, the shared validation table still
ends at C46/R22 and the single carried C47 observation remains unattempted.


## Phase 05 Plan 05-32 independent review and diagnostic outcome — 2026-10-15

The same-run full-entry-base repair review is CLEAR with zero open findings. The immutable entry's two original snapshot pointer strings remain unresolved; the separate checksum-bound alias mapping was independently verified against the fixed base, and all 47 protected items match.

After all required current gates and the immediate post-review exact G3 pass, the one carried diagnostic invocation returned exit 1. The ignored safe receipt records a fresh qualifier build, native invocation attempted, guest execution, and `native_execution_error`, with the bounded discriminator `sound_cpu` / `bus_access` / `bus_failure`. This consumes C47 and is not a selected-game acceptance result. The existing C1-C46 history remains unchanged; the new C47 row routes halted with no retry.

## Phase 05 C47 synthetic YM integration repair — 2026-10-15

The retained C47 discriminator does not identify the exact rejected access.
Inspection and an original synthetic program independently reproduced the
missing chip connection: YM writes were discarded and mapped reads failed.
The SSG register round-trip regression failed before repair, then passed with
real per-instance register state. No selected-media execution was repeated;
C47 and both original archive causes retain their existing unknown limits.

`build/sdk-debug/mvs_test --sound-sources` exercises that round trip, a
mirrored-port public `gn_run_mvs` reply with reset and two-instance controls,
timer-A expiry at 216 main clocks with adjacent boundaries and all 220
partitions through 219 clocks, IRQ clear/isolation, actual Z80 IM1 handler
execution, and ADPCM-A/B checked-sample failure/recovery boundaries. Oracles
derive from the immutable MAME mapping/clock/IRQ/fallback rows S25x-S26 and
the pinned ymfm timer/register logic. They establish emulator-differential
synthetic behavior, not selected-driver or physical-hardware fidelity.

The initial full SDK Debug and ASan/UBSan runs passed 54/54 each (the added
runtime host-source audit accounts for the increase from 53). The initial
affected TSan selection passed 19/20 and timed out `mvs_board_behavior` at
180.20 seconds. That failure is retained. The instrumented C++ runtime now
uses `-O1`, retaining `-g`, full TSan instrumentation, all tests and the
unchanged 180-second bound, following [Clang's TSan usage guidance](https://clang.llvm.org/docs/ThreadSanitizer.html#usage).
Fresh results after that correction and review repairs are recorded below.

The source host-call audit now runs the existing exact pinned ymfm source,
license and inventory gate before treating those immutable C++ sources as
audited. Owned member calls are distinguished from global host calls;
global, `::` and `std::` calls remain rejected. Mutated upstream bytes fail
the pin, and the complete linked-symbol and writable-storage gates remain
mandatory. This lexical check is not a general C++ parser or whole-program
call-graph proof. All runtime copies contain the same admitted C++14 closure,
also when separate admission tests are disabled; packages retain its notices.
Chip-native samples are discarded internally. Audible output, public state
compatibility and Windows/MinGW execution remain unqualified.

Final affected checks after the allocator/linkage review repairs:

| Check | Measured result | Scope |
|---|---|---|
| SDK Debug affected board/admission/package/host/storage | 13/13, 21.99 seconds | Current repair source |
| SDK ASan/UBSan same affected selection | 13/13, 62.96 seconds | No sanitizer findings |
| SDK TSan complete MVS/Z80/YM/host/storage selection | 20/20, 182.85 seconds total; board test 132.63 seconds | Full instrumentation, no exclusions, unchanged per-test limits |
| Candidate installed static and shared C consumers | Five tests each pass, ten expected C exports, no unexpected C++ exports | Private candidate interface; native shared runtime symbols remain hidden |
| Matrix and evidence controls | Eight matrix tests; 28 evidence cases / 66 assertions | Full linked YM source and private-header identity controls |
| Pinned source and owned inventory | 132 source rows; 31 owned fields / ten compiled sources; self-test pass | Generated owned manifest changes only the current CMake record; CPU state inventory unchanged |

Four isolated repair-site mutants (missing read, discarded write, wrong clock,
missing IRQ) fail the driving assertions. Compiling the entry-original board
source against the same regression fails; recompiling repaired source passes.
These checks touch no selected workload. Independent re-review cleared the
compiler-runtime linkage and nested-allocation findings. Committed rights,
history/content/security and owning-G3 evidence is recorded by the debug
closeout separately; the earlier executed plan receipts remain immutable.

## Corpus data lane

Phase 23 adds the corpus CTests to the `mvs` lane. The data cases are labelled
`mvs;corpus` with a 180-second bound:

- `corpus_tables` compiles `tests/mvs/test_corpus_tables.c` against the verbatim
  golden capture and the generated `corpus/generated/mvs_set_tables_v1.inc`,
  then compares every field of all five compatibility tables plus the three
  shared BIOS rows and pins the legacy candidate numbering.
- `corpus_manifest` runs `tests/mvs/test_corpus_manifest.py`, which validates
  every manifest against the versioned schema, checks canonical bytes and
  byte-identical regeneration, runs the compiled table test, pins both `GNSET`
  digests and headers, cross-checks the public docs tables, enforces
  `fixed = 0x20000`, and rejects path-like manifest content.
- `mvs_catalog_contract` compiles `tests/mvs/test_mvs_catalog.c` with the
  synthetic identity seam. It derives the built-in catalog's set/member/index
  counts and region sizes from the generated v2 include, pins the five oracle
  candidate bases and sorted index, exercises the named transform table, then
  normalizes one public lresort fixture through `gn_mvs_archive_normalize()`,
  `gn_mvs_archive_normalize_with_catalog()` and the `--set`-equivalent filtered
  entry point and requires identical bytes. Synthetic catalogs prove a
  two-placement continue split (chunk A to destination X, chunk B to 0), the
  implicit single-placement fallback and out-of-bounds source/span rejection
  through `gn_mvs_archive_normalize_with_catalog()`.
- `mvs_catalog_loader` compiles the same test with the production resolver. It
  loads both tracked `corpus/generated/gnset-v1.bin` and
  `corpus/generated/gnset-v2.bin`, rejects wrong magic, version, flags, header
  size, each count bound, string and record overflows, truncated bodies,
  body-digest mismatches, unsorted/duplicate index rows, invalid member
  geometry, and the v2 placement/fill controls (unknown member, out-of-range
  source, destination or size, unknown transform, unknown fill role, nonzero
  fill value), resolves a 307-set synthetic catalog through the sorted index,
  and proves the probe budget boundary and the distinct `probe_budget`
  (exit 14) rejection.

`corpus_receipt` (label `mvs;corpus`, 300-second bound) runs
`tests/mvs/test_corpus_receipt.py`. The test compiles the existing synthetic
identity importer, drives the built `mvs_qualify` over public synthetic MSX
archives through `tools/mvs/qualify_runner.py`, and asserts one valid canonical
receipt with `import`, `load`, `run`, `observations` and a recomputed
classification. It also proves byte-identical receipts across two runs, rejects
unknown fields, paths, timestamps, private hashes, tampered classifications and
malformed plans, and exercises the one total classifier over every known import,
load and run token with mutation controls. No private media, capture bytes or
rich qualifier report enters the receipt.

`corpus_run` (label `mvs;corpus`, 300-second bound) runs
`tests/mvs/test_corpus_run.py`. The test validates the tracked
`mvs-corpus-inventory/v1` fixture and the private `mvs-corpus-overlay/v1`
fixture, then drives the built `mvs_qualify` and the synthetic identity
importer through `tools/mvs/corpus_run.py`. It asserts one path-free aggregate,
a private matrix receipt for every indexed title, and that every per-task
temporary directory is removed. It also proves that a missing, extra, duplicate
or unknown overlay entry and a changed denominator are rejected, that workers
default to two and never read the host CPU count, that faults collapse by the
full decode-cell key with counts and deterministic ordering, and that a
simulated child failure cancels the remaining work and leaves no scratch
behind.

The aggregate allow-list is proven by negative controls. A valid synthetic
aggregate passes both `tools/public_content.py` and
`tools/private_paths.py:scan_public_value`; a local path, a private set name, an
archive SHA-256 and a per-title row for an anonymous title are each rejected,
as are the named private fields at the top level and inside a decode cell. A
tracked index containing a path-like opaque id, a private hash or a `local_path`
field is rejected. `public_titles` accepts rows only for the five public set
ids, and every fault row carries only tokens, the decode cell and counts.

`corpus_baseline` (label `mvs;corpus`, 300-second bound) runs
`tests/mvs/test_corpus_baseline.py`. It drives one synthetic frozen title end
to end, projects the 3-way baseline and asserts the denominator invariants, the
exact caps read from `include/glueyneo/glueyneo.h`, the media/load/run class
mapping, the partial-run contract and the identity binding. It also validates
the tracked `corpus/inventory/corpus-v1.json`, `corpus/coverage/corpus-v1-aggregate.json`
and `corpus/baseline/corpus-v1.json` against both privacy scanners.

`corpus_breadth` (label `mvs;corpus`, 120-second bound) runs
`tests/mvs/test_breadth_ladder.py` with no build inputs. It validates the
tracked `mvs-corpus-breadth/v1` record `corpus/coverage/corpus-28-breadth.json`
and proves the five-rung predicate truth table, the previous-observed
denominator chain, the eight deferred classes, the public-row allow-list and
the privacy controls; a changed rung count or a reordered rung is rejected.

The `corpus_manifest` case runs both `tests/mvs/test_corpus_manifest.py` and
`tests/mvs/test_corpus_protection.py`, so the v3 manifest/schema, the generated
v3 include and catalog, the region descriptors and the fail-closed generation
controls are one registered check. Regenerate and verify the data artifacts and
the independent CMC reference with:

```sh
python3 tools/mvs/make_corpus.py generate
python3 tools/mvs/make_corpus.py verify --oracle-config corpus/sets-oracle-v1.json
python3 tools/mvs/make_cmc_tables.py --check corpus/generated/neogeo_cmc_tables.h
python3 tools/mvs/cmc_reference.py --check tests/mvs/cmc_vectors.h
python3 tools/mvs/cmc_reference.py --self-test
```

The measured Phase 27 baseline is `corpus/baseline/corpus-27.json`, projected
from `corpus/coverage/corpus-27-aggregate.json` with the frozen inventory
`09b8fa52407275fa509e8dc79fbf0b0cc1f9d5a347811316a5832b9461be24a7` (denominator
19, no missing titles) and the v3 catalog SHA-256
`a149086de0feca2aa249e66c2a82da83ca3c62e022398ed698a9fecd85f065be`. Its counts
are `media_rejected` 4, `load_rejected` 0 and `run_outcome` 15; the
classification split is `pass` 7, `transform_unsupported` 4, `board_fault` 3 and
`unsupported_cpu_encoding` 5. The four `transform_unsupported` titles are the
deferred protected boards, each an import-stage exit-15 rejection.
`corpus/coverage/corpus-delta-v2-27.json` records the change from the frozen
before-baseline (catalog SHA-256
`0a5308150bffba018d3f3121676889232846bcca78dad4a230ca91242eb38974`, source
revision `2459b89b9aac33ae65dd211f864c911021403fae`) to the Phase 27 source
revision `ff913bb6b4be2be12e3d942375cb5cac7088d976`.

The real Sengoku 3 bounded receipt and fixed-layer permutation check are
preserved as private, path-free phase evidence; they are not tracked in this
repository and no per-title result row enters a tracked aggregate. The public
evidence records only the path-free aggregate, baseline and delta.

### Frozen index and baseline workflow

The tracked index is frozen by `inventory_id`; a membership change creates a
new `corpus-v2` index and invalidates comparisons with v1. To refresh the
baseline, count the private game archives first: the denominator is the
measured count, and a count that differs from the frozen index stops the run
rather than silently changing the denominator. Time one title before the full
run, then run the orchestrator with two workers:

```sh
python3 tools/mvs/corpus_run.py --inventory corpus/inventory/corpus-v1.json \
  --overlay local/corpus/index.json --catalog corpus/generated/gnset-v1.bin \
  --importer build/owned-debug-isolated/mvs_importer \
  --qualifier build/owned-debug-isolated/mvs_qualify \
  --core build/owned-debug-isolated/libglueyneo.a \
  --matrix-dir local/qualification/corpus/<run-id> \
  --aggregate corpus/coverage/corpus-v1-aggregate.json \
  --baseline corpus/baseline/corpus-v1.json --workers 2
```

The baseline is point-in-time evidence: regenerate it when the runner, the
catalog or a bound source changes, or record an explicit supersession. If a
title cannot be covered, pass `--allow-partial --missing-reason <text>`; the
baseline then records `missing.count`, `missing.reason` and `partial: true` and
is never presented as the full baseline. `media_rejected` is a media-capacity
or identity result, not an emulation failure, and is never counted as one.

The Phase 28 measured run adds the `--breadth` output to the same invocation,
so the v2 baseline, v2 aggregate, milestone before/after delta and breadth
record all share one source, core, catalog, inventory, plan and run identity:

```sh
python3 tools/mvs/corpus_run.py --inventory corpus/inventory/corpus-v1.json \
  --overlay local/corpus/index.json --catalog corpus/generated/gnset-v3.bin \
  --importer build/owned-debug-isolated/mvs_importer \
  --qualifier build/owned-debug-isolated/mvs_qualify \
  --core build/owned-debug-isolated/libglueyneo.a \
  --family-map corpus/generated/opcode-families-v1.json \
  --matrix-dir local/qualification/corpus/<run-id> \
  --aggregate-v2 corpus/coverage/corpus-28-aggregate.json \
  --baseline-v2 corpus/baseline/corpus-28.json \
  --delta corpus/coverage/corpus-delta-v1-28.json \
  --delta-before corpus/baseline/corpus-v1.json \
  --breadth corpus/coverage/corpus-28-breadth.json --workers 2
```

The breadth record's five rungs are media-admitted, boots, attract,
start-observed and input-driven playable, each measured only over the previous
rung's observed titles. Input-driven playable additionally requires a completed
600-frame active run, an observed start and a non-empty input schedule. Attract
is `unknown` where the receipt cannot distinguish a fault before the start
handoff from one after it. Per-title rows name only the already-public set IDs;
the private matrix stays outside Git and CI.

### Timed one-title slice before a full run

Before the full rerun, time the largest admitted set through import, load and a
bounded run. Supply the private media and output paths as local shell
variables; never commit or echo them. Build the owned-debug-isolated targets,
then:

```sh
IMPORTER=build/owned-debug-isolated/mvs_importer
QUALIFIER=build/owned-debug-isolated/mvs_qualify
/usr/bin/time -p "$IMPORTER" --selected \
  --catalog corpus/generated/gnset-v2.bin --set mslug3 \
  "$GAME_ZIP" "$BIOS_ZIP" "$OUT_BUNDLE"
/usr/bin/time -p "$QUALIFIER" "$OUT_BUNDLE" \
  --input-script "coin@1,start@600" --active-frames 600
```

`--active-frames` requires `--input-script`; the runner's fixed
`coin@1,start@<horizon>` schedule is the bounded form. A nonzero import exit or
a `probe_budget` token (exit 14) means the generated catalog budget needs a
regeneration with headroom; a load rejection is a media result, not an
emulation failure. Record the measured wall clocks, the bundle size and the run
status token.

Local observation, 2026-12-21, on this host with the private overlay (mslug3,
the 90.75 MiB class): import 2.82 s, qualify 20.49 s, bundle 95,158,384 bytes
(90.75 MiB + 112 bytes), run status `guest_instruction_budget_exhausted` with
exit 0 and no `probe_budget` signal. The generated probe budget (256) and the
120 s import / 300 s qualifier timeouts are sufficient for this host's slice;
these are host measurements, not acceptance thresholds.

After admission, write the after-measurement as a new v2 baseline and compute
the before/after delta from the same measured aggregate:

```sh
python3 tools/mvs/corpus_run.py --inventory corpus/inventory/corpus-v1.json \
  --overlay local/corpus/index.json --catalog corpus/generated/gnset-v2.bin \
  --importer build/owned-debug-isolated/mvs_importer \
  --qualifier build/owned-debug-isolated/mvs_qualify \
  --core build/owned-debug-isolated/libglueyneo.a \
  --matrix-dir local/qualification/corpus/<run-id> \
  --aggregate corpus/coverage/corpus-v2-aggregate.json \
  --baseline-v2 corpus/baseline/corpus-v2.json \
  --delta corpus/coverage/corpus-delta-v1-v2.json \
  --delta-before corpus/baseline/corpus-v1.json --workers 2
```

`--baseline` still writes the v1-shaped record for compatibility; the v2 path
is additive. `corpus/baseline/corpus-v1.json` stays frozen and is never
rewritten. The v2 baseline keeps the 12 legacy `media_caps` fields and adds the
six `generic_media_caps`; `mvs-corpus-delta/v1` binds both records' five
identities and reconciles its count and classification differences. Both
records are path-free and scanner-clean under `private_paths.scan_public_value`
and the public-content scanner. The v2 baseline, aggregate and delta live under
the already-registered `corpus/baseline`, `corpus/coverage` and `corpus/schema`
publication and release paths, so no new rights-inventory row or test file is
needed for them.

Local observation, 2026-12-21, on this host with the private overlay and the
full v2 catalog (denominator 19, no missing titles): the full rerun took 177.72
s with two workers. Media rejections fell from 15 to 0 and run outcomes rose
from 4 to 19. The measured classification counts were 5 `pass`, 9
`unsupported_cpu_encoding`, 3 `budget_exhausted` and 2 `board_fault`;
`anonymous_count` stayed 15 and the four public titles stayed `pass` at 600
frames. These are measurements of this source revision, catalog and inventory,
not acceptance thresholds.

### Phase 25 family projection and per-batch fault delta

The family map is generated from the compiled registry, never hand-written:

```sh
cmake --build --preset owned-debug-isolated --target owned_cpu_families
build/owned-debug-isolated/experiments/owned_cpu/owned_cpu_families \
  --emit-family-map corpus/generated/opcode-families-v1.json
```

The first Phase 25 measured rerun writes the additive v2 aggregate and freezes
the baseline:

```sh
python3 tools/mvs/corpus_run.py --inventory corpus/inventory/corpus-v1.json \
  --overlay "$PRIVATE_OVERLAY" --catalog corpus/generated/gnset-v2.bin \
  --importer build/owned-debug-isolated/mvs_importer \
  --qualifier build/owned-debug-isolated/mvs_qualify \
  --core build/owned-debug-isolated/libglueyneo.a \
  --family-map corpus/generated/opcode-families-v1.json \
  --matrix-dir "$PRIVATE_MATRIX_DIR" \
  --aggregate-v2 corpus/coverage/corpus-25-aggregate.json --workers 2
```

`--aggregate` and `--aggregate-v2` are mutually exclusive and exactly one is
required; the v2 path writes only `--aggregate-v2`. Each later family batch
reruns the corpus and records a path-free `mvs-corpus-family-delta/v1` record:

```sh
python3 tools/mvs/corpus_run.py ... \
  --family-map corpus/generated/opcode-families-v1.json \
  --aggregate-v2 corpus/coverage/corpus-25-NN-aggregate.json \
  --family-delta corpus/coverage/corpus-family-delta-25-NN.json \
  --family-delta-before corpus/coverage/corpus-25-baseline-aggregate.json \
  --batch 25-NN --workers 2
```

The family delta recomputes every count from the two v2 aggregates and records
`by_family_delta`, `by_classification_delta`, `closed_families` and
`new_families`; it never trusts a caller-supplied count. The tracked artifacts
remain path-free and scanner-clean; the private matrix stays outside Git and CI.

Local observation, 2026-12-22 (batch `25-02`, the measured
`move_pc_indexed_to_displacement` family): the rerun moved that family from 4
faults to 0 and recorded `closed_families: ["move_pc_indexed_to_displacement"]`.
Two titles that had faulted on it surfaced the new `shift_rotate` and `tst`
families, and the classification counts moved from 9 to 7
`unsupported_cpu_encoding` with `board_fault` rising from 2 to 4; `pass` stayed
at 5. This is a fault-count delta, not a title-pass claim: a title that stops
faulting on one family may fault on a new opcode or reach a different boundary,
and the private matrix behind this observation stays outside Git and CI.

Local observation, 2026-12-22 (batch `25-03`, the measured
`test_byte_data_alterable_memory` family): the rerun moved that family from 2
faults to 0 and recorded `closed_families:
["test_byte_data_alterable_memory"]` with no newly surfaced family. The
classification counts moved from 7 to 6 `unsupported_cpu_encoding` and `pass`
rose from 5 to 6, while `board_fault` stayed at 4; one title that had faulted on
`TST.B (An)+` surfaced a `clear_byte_data_alterable_memory` fault (1 to 2), so
the newly surfaced opcode is recorded as an open family, not silently treated as
closed. This is again a fault-count delta, not a title-pass claim, and the
private matrix behind this observation stays outside Git and CI.

Local observation, 2026-12-22 (batch `25-05`, the measured
`bit_static_to_data_register` family): the rerun moved that family from 1 fault
to 0 and recorded `closed_families:
["bit_static_to_data_register"]` with no newly surfaced family. The single
remaining fault had been `BCHG #imm,Dn` (opcode `0x0845`); the classification
counts moved from 6 to 5 `unsupported_cpu_encoding` and `pass` rose from 6 to 7,
while `board_fault` stayed at 4 and `budget_exhausted` stayed at 3. No title
reached a new unsupported family, so `new_families` is empty; a newly surfaced
opcode would be recorded here rather than silently treated as closed. This is
again a fault-count delta, not a title-pass claim, and the private matrix behind
this observation stays outside Git and CI.

Local observation, 2026-12-22 (batch `25-04`, the measured
`clear_byte_data_alterable_memory` family): the rerun moved that family from 2
faults to 0 and recorded `closed_families:
["clear_byte_data_alterable_memory"]`. Two titles that had faulted on
`CLR.B (An)+` advanced: one surfaced `TST.W (An)+` (the `tst` family rose from 1
to 2) and one surfaced a `system` opcode, recorded as a new family. The
classification totals were unchanged at 4 `board_fault`, 3 `budget_exhausted`,
6 `pass` and 6 `unsupported_cpu_encoding`, because both titles remain
`unsupported_cpu_encoding` faults on a different opcode. The newly surfaced
opcodes are recorded as open families, not silently treated as closed. This is
again a fault-count delta, not a title-pass claim, and the private matrix behind
this observation stays outside Git and CI.

Local observation, 2026-12-22 (batch `25-06`, the measured
`move_word_address_register_to_memory` family): the rerun moved that family from
1 fault to 0 and recorded `closed_families:
["move_word_address_register_to_memory"]`. The single remaining fault had been
`MOVE.W A1,(xxx).L` (opcode `0x33c9`); the title that had faulted on it advanced
to a `movea` opcode, so `new_families: ["movea"]` records the newly surfaced
family rather than silently treating it as closed. The classification totals
were unchanged at 4 `board_fault`, 3 `budget_exhausted`, 7 `pass` and 5
`unsupported_cpu_encoding`, because the title remains an
`unsupported_cpu_encoding` fault on a different opcode. This is again a
fault-count delta, not a title-pass claim, and the private matrix behind this
observation stays outside Git and CI.

Local observation, 2026-12-22 (batch `25-09`, the final reconciliation at source
revision `f32f4c05590cd8dd1af709e78b6f1ddfe6499e0d`): plans 25-07 and 25-08
changed only tests and documentation, so the rerun's before and after family
counts are identical. `closed_families` and `new_families` are both empty, and
`by_classification_delta` is all zeros. The final measured histogram is 4
`board_fault`, 3 `budget_exhausted`, 7 `pass` and 5
`unsupported_cpu_encoding` across the 19-title denominator; the five remaining
unsupported CPU faults are classified as 4 `immediate_logic`, 2 `tst`, 1
`movea`, 1 `shift_rotate` and 1 `system`. The five Phase 25 measured families
(`move_pc_indexed_to_displacement`, `test_byte_data_alterable_memory`,
`clear_byte_data_alterable_memory`, `bit_static_to_data_register` and
`move_word_address_register_to_memory`) each record zero faults and are the
closed family set; the remaining non-CPU classifications are 4 `board_fault`
and 3 `budget_exhausted`. The final 64K reconciliation delta
`opcode-classification-delta-25-09.txt` is empty, so the current classification
equals the baseline plus every committed delta and no invalid form was widened
or aliased. The family delta chain keeps the denominator at 19 and each batch's
before block equals the previous batch's after block. This is a measured
fault-count and closed-family observation, not a title-pass or playability
claim, and the private matrix behind it stays outside Git and CI.

### Phase 26 timing-citation audit

`tools/owned_cpu/timing_citations.py` is a named, fail-closed audit over three
bounded regions: the ORACLE timing table, the ORACLE Phase 25 instruction family
registry, and the SUBSET supported-operations table up to its user-execution
paragraph. Each markdown table data row is one citation row, identified by its
first cell. A row may not take a clock value from the MC68000's 8-bit-bus
execution-time material or from the later processor; four canonical tokens in
the tool name those sources. A prohibited mention passes only through an exact
record in `experiments/owned_cpu/timing-citation-exclusions.json`, keyed by
document, normalized row label and canonical token, with a primary-source
reason. A missing region heading, a malformed or duplicated exclusion file, an
unmatched mention or a record that matches no row all fail closed.

Run the audit and its controls with:

```sh
python3 tools/owned_cpu/timing_citations.py check \
  --oracle tests/owned_cpu/ORACLE.md \
  --subset experiments/owned_cpu/SUBSET.md \
  --exclusions experiments/owned_cpu/timing-citation-exclusions.json
python3 tools/owned_cpu/timing_citations.py --list
ctest --preset owned-debug-isolated --no-tests=error \
  -R '^owned_cpu_timing_citations(_controls)?$' --output-on-failure
```

The `owned_cpu_timing_citations` case runs the check and the
`owned_cpu_timing_citations_controls` case runs the self-test, which copies the
committed documents into a temporary tree and proves failure for each prohibited
source, both directions of the exclusion path, the stale-record failure and the
malformed-file exit code. The audit changes no admitted form, clock, flag or bus
count; the ten committed exclusions are all rejections or superseded-provenance
mentions of a source the row does not use.

### Phase 26 preservation gate

`tools/owned_cpu/preservation_gate.py` binds the Phase 25 admitted set and the
65536-opcode classification to one canonical, path-free receipt,
`experiments/owned_cpu/preservation-gate-26.json`. The receipt is never trusted:
`check` recomputes every field from the tree and the built binaries on each run.
It derives the admitted-form denominator and label digest from the SUBSET
supported-operations table, the owned-CPU CTest inventory from
`ctest -N -L owned-cpu`, the closed-neighbor control inventory from
`RUN_TEST` registrations in `tests/owned_cpu/*.c` whose name contains
`stay_unsupported`, the classification digest from
`owned_cpu_families --matrix-emit` in a per-invocation temporary file, the
baseline and ordered delta digests, and the core digest of
`experiments/owned_cpu/cpu.c`. A control counts only when it is live source
text: comments and disabled `#if 0` regions are removed before matching, so a
commented-out control leaves the denominator. The recorded `source_revision`
must hold the recorded `core_sha256` bytes, so a dirty `cpu.c` is not
certified. A mismatch is reported as one line naming the receipt field with the
observed and recorded values. `check` also runs `family_matrix.py check`, so
the receipt cannot certify a classification the union checker rejects.

The `owned_cpu_preservation_gate` case runs the recomputing check and
`owned_cpu_preservation_gate_controls` runs the self-test, which copies the
small inputs into a temporary tree and proves failure for a removed CTest case,
a renamed neighbor control, a commented-out neighbor control, a changed SUBSET
row label, a mutated matrix emit, a working-tree core that differs from its
recorded revision, an unreadable core at that revision, an unknown receipt
field, a non-canonical receipt number and a missing baseline or delta. Run them
with:

```sh
python3 tools/owned_cpu/preservation_gate.py check \
  --build-dir build/owned-debug-isolated \
  --receipt experiments/owned_cpu/preservation-gate-26.json
python3 tools/owned_cpu/preservation_gate.py --list \
  --build-dir build/owned-debug-isolated
python3 tools/owned_cpu/preservation_gate.py --self-test
ctest --preset owned-debug-isolated --no-tests=error \
  -R '^owned_cpu_preservation_gate(_controls)?$' --output-on-failure
```

The gate adds no admitted form, clock value, flag, bus count or closed
neighbor; it only proves the existing set at the current source identity.

### Phase 26 ordering matrix

`tools/owned_cpu/ordering_matrix.py` binds the four TIME-02 ordering and
fault-chronology dimensions to exact `RUN_TEST` registrations in
`experiments/owned_cpu/ordering-matrix-26.json`: `auto_update_chronology`,
`preflight_placement`, `a7_stack_bank` and `maximum_instruction_length`. `check`
resolves every name in its declared source's live text (comments and disabled
`#if 0` regions are removed first), requires the declared source to be compiled
into the declared executable according to the build's `compile_commands.json`,
enforces a per-dimension minimum, runs each owning executable, recomputes the
160-clock maximum and 159-clock excess from the SUBSET run policy, scans the
ORACLE timing table for a clock expression above the bound, and discloses the
rows whose expected-clock cell begins with prose. A variable-length term such as
`8+2n` is evaluated at the maximum count the row documents (`Dm[5:0]` modulo 64
reaches 63; an explicit `n = a..b` range or a count field states its own upper
bound); a row that states such a term without a count range is disclosed as
unbounded rather than scanned at its constant. `check` also requires the record
itself to be canonical JSON. `write` may change only the observed maximum and
the scanned and unbounded counts.

Run the matrix and its controls with:

```sh
python3 tools/owned_cpu/ordering_matrix.py check \
  --matrix experiments/owned_cpu/ordering-matrix-26.json \
  --build-dir build/owned-debug-isolated \
  --oracle tests/owned_cpu/ORACLE.md \
  --subset experiments/owned_cpu/SUBSET.md
python3 tools/owned_cpu/ordering_matrix.py --self-test
python3 tools/owned_cpu/ordering_matrix.py --list \
  --matrix experiments/owned_cpu/ordering-matrix-26.json \
  --build-dir build/owned-debug-isolated
ctest --preset owned-debug-isolated --no-tests=error \
  -R '^owned_cpu_ordering_matrix(_controls)?$' --output-on-failure
```

The `owned_cpu_ordering_matrix` case runs the check and
`owned_cpu_ordering_matrix_controls` runs the self-test, which proves the clean
case plus an unknown test name, a test moved to the wrong source, a
commented-out registration, a registration under `#if 0`, a test bound to the
wrong executable, a missing compile database, a shrunk dimension, a bound above
the documented one, a wrong excess, a row above the bound, a variable-length row
above the bound, a register-count term evaluated at 63, a variable row without a
stated count disclosed as unbounded, a missing excess value, a duplicate
dimension id, a non-canonical number and a failing executable.

### Phase 26 state-continuity gate

`tools/owned_cpu/state_gate.py` binds the four TIME-03 state-continuity
channels to the dedicated suites that already prove them, in
`experiments/owned_cpu/state-continuity-26.json`:
`fresh_process_continuation` (`sdk_state_process`, `sdk_state_continuation`,
`sdk_cold`, `owned_cpu_cold`), `two_instance_isolation` (`sdk_state_isolation`,
`mvs_lb2_isolation_contract`, `owned_cpu_isolation`), `gnst_snapshot`
(`mvs_lb2_state_contract`, `sdk_state_tracer`, `sdk_state_identity`,
`owned_cpu_state`) and `gnsv_save` (`sdk_save_process`, `sdk_save_api`,
`sdk_save_lifecycle`, `sdk_save_receipts`, `sdk_save_restore_modes`,
`sdk_save_registration`, `libfuturo_save_snapshot`,
`libfuturo_save_topology`, `libfuturo_save_lifecycle`, `libfuturo_save_stock`
and `sdk_state_machine`).

`write` runs the bound suites once with `ctest --output-junit` into a
per-invocation temporary directory, reads each case's status from that report
and deletes it. The report carries the machine hostname and absolute source
paths, so it is never copied into the repository and never printed. A passed
case is `pass`; a skipped case is `unsupported` and needs a reason in the
receipt's `unsupported` array; a failed case stops the write and leaves the
receipt untouched. On a non-Darwin host the save-process case reports CTest's
skip return code and is recorded as unsupported with that reason, never as a
pass.

`check` re-runs the bound suites in the same discarded-report way and compares
every observed outcome with the recorded one, so a recorded `pass` cannot
certify a suite that now fails or is skipped. It recomputes the owned core
digest from `experiments/owned_cpu/cpu.c`, recomputes the Phase 25 core digest
from the receipt's `phase_base_revision` (pinned to the Phase 25 close revision
`5cb2aaa3`), recomputes the SDK source identity by importing `source_identity`
from `tests/sdk/test_state_exchange.py`, requires `source_revision` to equal the
last commit that changed an identity-bearing source and the identity paths to be
clean, requires the recorded `core_sha256` to be the `cpu.c` blob at that
revision, requires every bound name to exist in the CTest inventory, requires
each channel to be non-empty, requires the revision to be an ancestor of the
checked head, and rejects a non-canonical receipt. A mismatch is one line naming
the field with the observed and recorded values.

Run the gate and its controls with:

```sh
python3 tools/owned_cpu/state_gate.py check \
  --build-dir build/owned-debug-isolated \
  --receipt experiments/owned_cpu/state-continuity-26.json
python3 tools/owned_cpu/state_gate.py --list \
  --receipt experiments/owned_cpu/state-continuity-26.json
python3 tools/owned_cpu/state_gate.py --self-test
ctest --preset owned-debug-isolated --no-tests=error \
  -R '^owned_cpu_state_gate(_controls)?$' --output-on-failure
```

`owned_cpu_state_gate` runs the rerunning check and
`owned_cpu_state_gate_controls` runs the self-test, which proves the clean case
plus an unknown suite name, a suite absent from the CTest inventory, an empty
channel, a suite bound to the wrong channel, skipped and failed outcomes, an
unsupported outcome without a reason, a reason on a passing suite, a rerun
outcome that fails or is skipped, a bound suite with no rerun result, a changed
core digest, a changed Phase 25 digest, a changed recorded Phase 25 digest, a
different phase base revision, a changed SDK identity, a non-ancestor revision,
a revision other than the identity revision, a dirty identity tree, a core digest
that does not match its revision, an unknown field, a duplicate suite name, a
non-canonical receipt and malformed JSON. The gate adds no new state contract;
it proves the existing fresh-process, two-instance, GNST and GNSV suites at this
head.

### Phase 27 protected-board gate

Measured at source revision `f35fd64c` on 2026-12-22; the only later change is
this documentation subsection and its rights rebind, which do not touch runtime
or generated code. The gate set and outcomes:

- `ctest --preset owned-debug-isolated --no-tests=error -L mvs
  --output-on-failure`: 44 of 44 cases passed (822.25 s of case time, 431.88 s
  wall clock). The label inventory still has exactly 44 names.
- `python3 -m unittest tests.mvs.test_corpus_manifest
  tests.mvs.test_corpus_protection tests.mvs.test_corpus_run`: 92 tests passed.
- `python3 tests/sdk/test_matrix_evidence.py`: 24 tests passed. It is run as a
  script because it imports the adjacent `tests/sdk/controls.py`.
- `python3 tools/mvs/make_corpus.py verify --oracle-config
  corpus/sets-oracle-v1.json`: pass; the v3 catalog digest is
  `a149086de0feca2aa249e66c2a82da83ca3c62e022398ed698a9fecd85f065be` and the
  frozen v2 catalog digest is
  `0a5308150bffba018d3f3121676889232846bcca78dad4a230ca91242eb38974`.
- `python3 tools/mvs/make_cmc_tables.py --check
  corpus/generated/neogeo_cmc_tables.h`, `python3 tools/mvs/cmc_reference.py
  --check tests/mvs/cmc_vectors.h` and `--self-test`: pass.
- `python3 tools/public_content.py --root . --history-base <origin/main>`:
  pass, 186 inventory items, zero findings.
- `python3 -m unittest tests.workflow.test_public_content`: 39 tests passed.
- `python3 tools/verify_playable.py --check-docs`: pass, with the documented
  `unverifiable-history` notes for pre-squash rows.
- `python3 tools/verify_playable.py --history-allowlist ci --base origin/main`:
  pass; it tolerates the rights-manifest row rebind against the current
  inventory item. The plain `check` form cannot regenerate the allowlist in this
  checkout because an unrelated history-absent row needs the existing allowlist
  (the same limitation recorded for plan 27-03); the pin is still proven by the
  `ci` delta and by `--check-docs`.
- `python3 -m unittest tests.consumers.test_release_consumer`: 43 tests passed.
- `git rev-list --count 93f64970..HEAD -- src/mvs src/instance.c
  include/glueyneo`: 0. The native core, instance code and public media caps are
  unchanged in this phase.

The phase proves: both CMC42 and CMC50 graphics decrypts and the generated fixed
layer match an independent reference on synthetic vectors; Sengoku 3 imports,
loads and runs through the generic pipeline with the v3 catalog, with its
bounded receipt and fixed-layer check preserved privately; the four deferred
boards fail closed with `transform_unsupported`; the runtime has no set-id
branch; and the existing regressions are unchanged.

Explicit limits: agreement with MAME is source provenance, not hardware truth;
this phase makes no breadth or playability claim; KOF98, SMA/Garou/Metal Slug 3
and K2K2 remain unadmitted; CMC50 M1, 512 KiB fixed-layer banking and the two
special CMC region sizes remain recognized-unimplemented; and no new instruction
family or title outcome beyond the admitted protected board is claimed.

### Phase 28 breadth closeout gate

Measured at source revision `93756839` on 2026-12-22; the gate outcomes below
are that measurement. Later review-fix passes changed
`tools/mvs/breadth_ladder.py`, `tests/mvs/test_breadth_ladder.py` and
`tests/workflow/test_ci_policy.py`, and this subsection; the post-fix checks at
the review-fix head are recorded at the end of this subsection. The gate set
and outcomes:

- `ctest --preset owned-debug-isolated --no-tests=error -L mvs
  --output-on-failure`: 45 of 45 cases passed (452.54 s wall clock). The label
  inventory has exactly 45 names, including `corpus_breadth`.
- `python3 -m unittest tests.mvs.test_corpus_manifest
  tests.mvs.test_corpus_protection tests.mvs.test_corpus_run
  tests.mvs.test_corpus_baseline tests.mvs.test_breadth_ladder
  tests.sdk.test_matrix_evidence tests.workflow.test_ci_policy`: 217 tests
  passed. `tests.sdk.test_matrix_evidence` runs in module form because it puts
  the adjacent `tests/sdk` directory on `sys.path`; the script form also passes.
  The module form collects the `tests.workflow.test_ci_policy` test cases but
  never executes its `main()`, so it does not run the policy checks; the script
  form below is the recorded gate for those checks.
- `python3 tests/workflow/test_ci_policy.py --hosted`: runs `main()`, including
  `check_public_content_handoff`, which asserts the public-content controls
  report the current 39 cases and exercises the serialized handoff.
- `python3 tools/public_content.py --root . --history-base <origin/main>`:
  pass, 486 source files, 187 inventory items, zero findings.
- `python3 tools/verify_playable.py --check-docs`: pass, with the documented
  `unverifiable-history` notes for pre-squash rows.
- `python3 tools/verify_playable.py --history-allowlist ci --base origin/main`:
  pass; it tolerates the rights-manifest row rebind against the current
  inventory item. The plain `check` form cannot regenerate the allowlist in this
  checkout (the plan-27-03 limitation); the `ci` delta and `--check-docs` prove
  the pin.
- `python3 -m unittest tests.workflow.test_public_content`: 39 tests passed.
- `python3 -m unittest tests.consumers.test_release_consumer`: 43 tests passed.
- `git rev-list --count 98224843..HEAD -- src/mvs src/instance.c
  include/glueyneo`: 0. The native core, instance code and public media caps are
  unchanged in this phase.

The phase proves the claims ladder as five separate predicates with a
previous-observed denominator chain: media-admitted 19 (15 observed, 4 not
observed), boots 15 (15/0/0), attract 15 (7 observed, 8 unknown), start-observed
7 (7/0/0) and input-driven playable 7 (7/0/0). The tracked record
`corpus/coverage/corpus-28-breadth.json` is path-free and binds the inventory,
source, core, catalog, plan and run identities. The close report
`docs/breadth-coverage.md` states those counts, the measured v1→28 delta
(`media_rejected` 15→4, `run_outcome` 4→15) and all eight deferred classes. The
four public corpus titles (`lastblad`, `lresort`, `mslugx`, `neobombe`) remain
`pass` at 600 frames; the four deferred protected boards remain
`transform_unsupported`.

Explicit limits: no hardware truth follows from reference-emulator agreement;
full ISA, AES, Universe BIOS, ADPCM-B and raster IRQ2 support remain unqualified;
KOF98, SMA, K2K2 and the 512 KiB fixed-layer transforms remain unadmitted; no
per-title private result is published; attract is `unknown` where the receipt
cannot distinguish a fault before the start handoff from one after it; and
playable means a completed 600-frame active run with an observed start and a
non-empty input schedule, not general gameplay fidelity.

Post-fix verification at the review-fix head (the fix commits after
`c65e6131`). The review-fix pass changed `tools/mvs/breadth_ladder.py`,
`tests/mvs/test_breadth_ladder.py` and `tests/workflow/test_ci_policy.py`, so
the rights rows and the fixture source identity for those files are stale until
the rights rebind chain runs. Recorded results:

- `python3 -m unittest tests.mvs.test_breadth_ladder
  tests.mvs.test_corpus_run tests.workflow.test_ci_policy -v`: 100 tests
  passed.
- `python3 tests/workflow/test_ci_policy.py --hosted`: the `main()` checks run
  and `check_public_content_handoff` sees the current 39 public-content cases.
  The child `tests.workflow.test_public_content` suite reports 6 stale rights
  rows for the changed files (1 failure, 5 errors), so the command is red until
  the rebind updates `tests/fixture/rights-manifest.json`.
- `python3 tools/verify_playable.py --check-docs`: red on a stale fixture source
  identity under `/frontend_continuation/source_files/` for the changed files
  until the rebind.
- `python3 -m unittest tests.workflow.test_public_content`: 39 tests, 1 failure
  and 5 errors, all stale-rights rows for the changed files; the tracked record
  `corpus/coverage/corpus-28-breadth.json` still validates unchanged.

### SingleStepTests/m68000 comparison (test-only, MAME-derived)

The pinned MIT `SingleStepTests/m68000` subset under
`third_party/singlestep-m68000/` is a test-only comparison input. It is pinned
at `64b253116a3de04aaac4346c43680960dc9b67e5` and vendors exactly nine `v1`
files (`MOVE.b`, `MOVE.w`, `MOVE.l`, `TST.b`, `CLR.b`, `BCHG`, `BTST`, `BCLR`,
`BSET`), the upstream `decode.py` format reference and the MIT notice;
per-file SHA-256 and byte counts are in
`third_party/singlestep-m68000/PROVENANCE.md`. No test or CI job fetches it
over the network. The fixture is publication-scanned, but it is not a release
source-archive input, an installed-SDK input or a runtime dependency.

Run the bounded comparison with:

```sh
cmake --build --preset owned-debug-isolated --target owned_cpu_singlestep
ctest --preset owned-debug-isolated --no-tests=error \
  -R '^(owned_cpu_singlestep|owned_cpu_singlestep_controls)$' --output-on-failure
```

`tools/owned_cpu/singlestep.py` decodes one fixture file at a time into a
compact vector in a per-task temporary directory; it never materializes the
decoded JSON corpus in memory or in the tree. The vendored `decode.py` is kept
as the pinned format reference and is not executed.
`tests/owned_cpu/singlestep_runner.c` creates a fresh owned CPU over a sparse
RAM bus, consumes reset debt, seeds the architectural state, runs exactly one
instruction and compares the final D0-D7, A0-A6, USP, SSP, SR, PC and RAM. The
fixture PC points four bytes past the opcode because two words are prefetched;
the runner starts at the opcode address and re-adds that offset when comparing
PC.

Compared fields are registers, SR, PC, RAM and total instruction clocks.
Excluded fields are recorded with reasons in
`tests/owned_cpu/singlestep_exclusions.json`: prefetch, UDS/LDS, function code
and bus-transaction sequence (the owned core models callbacks, not pins), and
the address-error/privilege frame (the owned SSW/IR encoding and Table 8-14
clock are the owned-core contract, not the fixture's MAME frame encoding). The
file also lists each opcode whose clock differs from the MAME-derived fixture
because the owned model charges a documented Table 8-8 maximum or Table 8-2
total; every listed exclusion must fire at least once or the driver fails.
Cases the owned CPU rejects as `OWNED_CPU_UNSUPPORTED_OPCODE` are counted as
not-admitted; cases that enter an address-error or privilege exception are
counted separately and their frame fields are not compared.

The harness labels the evidence class explicitly: this is a MAME-derived
comparison; agreement locates disagreements and is not hardware truth.

Local observation, 2026-12-22, on this host: the comparison covered 22,500
cases across the nine files, admitted 18,180, compared 15,996, counted 4,320
not-admitted and 2,184 exception-entry cases, and reported zero mismatches.
The `owned_cpu_singlestep` CTest case completed in about 1.0 s. These are
measurements of this pinned fixture and source revision, not acceptance
thresholds.

The sanitizer lanes select an explicit `sdk_*` regex and do not collect any
corpus case, so `SANITIZER_EXPECTED_TESTS` stays at its current 13/3. The generator
itself (`python3 tools/mvs/make_corpus.py verify`) is offline and reads only the
tracked pinned snapshot. `corpus/source` is scanned for publication but is
excluded from the release source archive; the generated outputs are shipped.

### Musashi differential link-closure audit (test-only, non-sanitized)

The `owned_cpu_musashi_differential` executable is built as a separate target in
`experiments/owned_cpu/CMakeLists.txt`. It compiles its own copies of
`experiments/owned_cpu/cpu.c` (with `OWNED_CPU_TEST_HOOKS`),
`experiments/cpu/cpu_adapter.c`, the pinned Musashi `m68kcpu.c` and `m68kops.c`,
and the harness. It deliberately does not inherit `OWNED_CPU_SANITIZER_FLAGS` or
any preset sanitizer flag, so the same source can be compared without
instrumentation changing the cycle model.

`tools/owned_cpu/differential_audit.py` is a bounded, read-only audit:

- the differential's compile database rows name exactly those five sources and
  carry no `-fsanitize=` flag;
- the executable defines the expected Musashi (`m68k_*`, `m68ki_*`) and owned
  (`owned_cpu_*`) symbols, contains no AddressSanitizer, UndefinedBehaviorSanitizer
  or ThreadSanitizer runtime symbol, and links no Unity or other test framework;
- `libglueyneo`, `glueyneo_runtime_static` when a separate archive exists, and
  the installed provider when `--install-dir` is supplied carry no Musashi or
  differential symbol (the owned `owned_cpu_*` backend is expected there);
- `GLUEYNEO_RUNTIME_SOURCES` names `experiments/owned_cpu/cpu.c` and no Musashi,
  differential, test or adapter source.

When `nm` is unavailable the symbol half records `unsupported` and the CTest
exits 77 (the same skip convention as the libfuturo host-closure audit); the
source half still runs. The self-test controls reject a Musashi or differential
symbol in the runtime, a sanitizer symbol in the differential, an unlisted
framework, an extra or missing differential source, and a widened or missing
runtime source list.

Run the audit with:

```sh
cmake --build --preset owned-debug-isolated --target owned_cpu_musashi_differential
ctest --preset owned-debug-isolated --no-tests=error \
  -R '^(owned_cpu_differential_audit|owned_cpu_differential_audit_controls)$' \
  --output-on-failure
```

The audit proves closure and non-instrumentation only. It does not establish
hardware truth and does not admit Musashi as a runtime backend.

### Musashi one-instruction differential (test-only, evidence-class labelled)

The pinned Musashi candidate at
`313ebf1bd9f4d0d93341eb5ce21fd8a119e9dbdd` (provenance and per-file hashes in
`third_party/musashi/PROVENANCE.md`) is compared one instruction at a time by
`tests/owned_cpu/musashi_differential.c`. The harness compiles its own
non-sanitized copies of the owned core, the adapter and the Musashi core; it
never links `libglueyneo`, Unity or the owned runtime archive, and no Musashi
object or header enters the runtime, installed SDK or release artifact.

Run the bounded comparison with:

```sh
cmake --build --preset owned-debug-isolated --target owned_cpu_musashi_differential
ctest --preset owned-debug-isolated --no-tests=error \
  -R '^owned_cpu_musashi_differential$' --output-on-failure
```

The harness seeds both CPUs from the same D0-D7, A0-A6, A7/stack banks, SR and
PC after each side's 40-clock reset debt is consumed, executes exactly one
instruction over identical sparse RAM, and compares D0-D7, A0-A7, PC, SR and
every RAM word. It covers the five Phase 25 families
(`move_pc_indexed_to_displacement`, `test_byte_data_alterable_memory`,
`clear_byte_data_alterable_memory`, `bit_static_to_data_register`,
`move_word_address_register_to_memory`) with their widths, addressing modes and
the fixed operand seeds, plus a legacy sample of MOVE, ADD, SUB, logic, shift,
control-flow, BCD and multiply/divide forms. A family with no compared case
fails the run, and zero compared cases is an error.

Cycle comparison is exclusion-driven. `tests/owned_cpu/musashi_differential_exclusions.json`
is a sorted allowlist of opcode, field and reason; each entry must fire at least
once. The current entries record the owned model's documented Table 8-2
`MOVE.W An,-(An)` total, the Table 8-4 long register-direct footnote maximum,
the Table 8-10 MULS/DIVU/DIVS timing-report values, and the undefined N/Z/V
flags of ABCD/SBCD (X and C are still compared). Architectural fields are not
excluded for any measured form. A stale entry prints `EXCLUSION_UNUSED` and
fails; removing a required cycle entry surfaces a named `MISMATCH ... cycles`
line. `tests/owned_cpu/test_differential.py` proves those paths, including a
deliberately mutated owned SR.

The evidence class is explicit: this is a **Musashi-derived comparison**.
Agreement locates a disagreement with that implementation and is not physical
hardware truth. The manual citations in `tests/owned_cpu/ORACLE.md` remain the
controlling expectations. The differential is not a runtime dependency, is not
an installed-SDK input, is not a release source, and no CI job fetches it over
the network.

Local observation, 2026-12-22, on this host: the comparison covered 322 cases,
compared all 322, admitted all 322, counted zero exceptions, reported zero
architectural and cycle mismatches outside the 40 explicit exclusions, and
reported every exclusion used. The executable completed in about 0.29 s and the
CTest case in about 0.30 s. These are measurements of this pinned source and
build revision, not acceptance thresholds.

The corpus-ownership `mvs` inventory is the final 45 names: the 37 names before
Phase 23 plus the seven corpus and catalog cases registered by plans 23-01
through 23-05, plus `corpus_breadth` registered by plan 28-02. Both
exact-inventory consumers (`tests/sdk/test_matrix_evidence.py`
and `tests/workflow/test_ci_policy.py`) assert 45, and the PR-only exclusion
derives its 44 from the filtered set rather than a stale literal.
