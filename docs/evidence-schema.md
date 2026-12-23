# SDK evidence schema and local measurement protocol

`evidence/sdk/verification.json` is the current public-safe result for the exact
source inputs and local SDK build recorded in each identity. It is evidence for
the bounded diagnostic SDK only. It does not qualify a supported platform
matrix, game or BIOS compatibility, original-silicon behavior, hosted CI,
release artifacts, gameplay performance, or an enforced speed/memory budget.

## Private LB2 local receipts

Phase 09's RetroArch wrapper uses a separate ignored `local/` receipt set for
the selected private LB2 inputs. The route, matched callback-audio pair,
fresh-process continuation, and each SRAM policy are validated independently
with `--validate-receipt`; a route receipt cannot stand in for the other
channels. Validation reopens raw evidence and checks it against current source
and tool identities. A hash-only summary is insufficient. The wrapper prints
only a fixed channel label and `pass`, `fail`, or `blocked_or_unknown` outcome.
Private media/core/frontend identities, paths, captures, PCM, and failure
detail stay in the owner-only local receipts and are not fields in the public
SDK schema. Generated validator controls establish validator behavior, not
actual RetroArch acceptance. Current-source actual acceptance passed at the
settled source with privately retained receipts; the public schema still
carries only the fixed outcome.

## Libfuturo harness receipt

`evidence/sdk/libfuturo-harness.json` is a tracked, point-in-time receipt for
the Phase 20 public harness lane. It is separate from the aggregate
`evidence/sdk/verification.json` and from the ignored `local/` receipts. It
composes only from the lane's existing `--json` result files through the
`lf_harness_results` CTest fixture; it never re-runs a driver and never needs
the private Last Blade 2 media.

Schema version 1 uses the same canonical UTF-8 JSON rules as the rest of this
document: sorted keys, compact separators, no duplicate keys and one final
newline. The receipt binds:

- `identity`: the canonical public source identity for `build/sdk-debug`,
  including the full source revision, sorted relevant source rows and their
  digest, the dirty flag and the measured build identity.
- `harness_source`: sorted `path`, `bytes` and SHA-256 rows for the harness,
  native reference, drivers, fixture guests, the provider adapter, the
  installed provider header, `CMakeLists.txt`, `tools/verify_sdk.py` and the
  contract diff, plus their canonical digest and a working-tree dirty flag.
- `artifacts`: the provider basename, SHA-256, ABI version and SOVERSION; the
  harness and native-reference basenames and SHA-256; the public fixture
  generator paths and digests and the built bundle digest and byte count; the
  provider XRGB/RGB24 and native trace SHA-256 values; and the contract-diff
  identity.
- `cases`: the exact required inventory (sequence, native reference, mutants,
  link audit, GNST process, GNSV process, two-instance and configurations),
  each with its case and assertion counts.
- `mutants`: the four test-only mutant names and their expected assertion IDs.
- `process_controls`: the distinct-PID and exporter-before-importer booleans.
- `configuration`: both harness configurations and the measured build
  configuration.
- `unknown` and `unsupported`: explicit empty arrays; a non-empty entry would
  require a reason and could not contribute passing assertions.

A passing receipt requires every required case to pass with a positive case
count and a positive assertion count. An all-skipped, zero-assertion, missing,
malformed or non-canonical result fails closed with a named reason; `pass` is
never inferred from a summary.

`tests/sdk/collect_lf_evidence.py --check --receipt
evidence/sdk/libfuturo-harness.json` validates the receipt without current
build artifacts. It binds the recorded `source_revision` in one of two modes:

- **Ancestor history.** When the recorded revision resolves and is an ancestor
  of the checked head, every `identity.relevant_source_files` and
  `harness_source.files` row is verified against `<source_revision>:<path>`
  with `git ls-tree` and `git cat-file`; the byte count and SHA-256 must match
  and the binding records `ancestor`/`verified`.
- **Checked-head fallback.** When the recorded revision is unavailable (a
  depth-limited CI clone or a squash-merged branch) or resolves but is not an
  ancestor of the checked head, the same recorded paths are verified at the
  checked head and the binding records `checked-head`/`unverifiable` with the
  exact reason. Ancestry and the original commit's contents are never claimed
  in this mode. A missing path or a byte mismatch fails closed.

The receipt is point-in-time. A later phase that changes any recorded source
path must regenerate the receipt or record an explicit supersession, because
the receipt CTest fails closed on a checked-head byte mismatch.

```sh
python3 tests/sdk/collect_lf_evidence.py --check \
  --receipt evidence/sdk/libfuturo-harness.json
ctest --preset sdk-debug -R '^libfuturo_harness_receipt$' --output-on-failure
```

`libfuturo_harness_receipt` is in the always-on `libfuturo` lane and never needs
a private checkout or build artifact.

## MVS qualification receipt

`mvs-qualification-receipt/v1` is the generic headless runner's evidence for
one title. `tools/mvs/qualify_runner.py` drives the existing `mvs_importer`
and `mvs_qualify` processes (import -> load -> bounded run) and publishes one
canonical UTF-8 JSON receipt: sorted keys, compact separators, no duplicate
keys, one final newline. The receipt is path-free, timestamp-free and
point-in-time; a later source change requires regeneration or an explicit
supersession. The rich private qualifier report and any capture bytes remain a
debugging surface and never enter the receipt.

The receipt binds `plan_sha256` (the SHA-256 of the canonical plan bytes),
`set_ref` (`public` with a public set id, or `local` with a non-hash opaque
id), and `identities` (`source_revision` 40 lowercase hex plus the
`core_sha256`, `catalog_sha256`, `importer_sha256` and `qualifier_sha256`
digests). Its records are:

| Record | Fields |
|--------|--------|
| `import` | `status` (a fixed importer class token), `exit_code` |
| `load` | `status` (`ok`, a load token, or `null` when import failed) |
| `run` | `status` (a run token or `null`), `frames_requested`, `frames_completed`, `guest_executed`, `start_observed` |
| `fault` | the raw first-fault tuple or `null`; only valid on a run failure |
| `observations` | `frames_completed`, `video_frames`, `video_nonzero`, `audio_frames_generated`, `audio_frames_delivered`, `start_observed` |
| `classification` | one total class |

The load token set is `normalized_bundle_unavailable`,
`normalized_bundle_out_of_bounds`, `normalized_bundle_read_failed`,
`normalized_bundle_malformed`, `native_instance_unavailable`,
`normalized_profile_rejected` and `missing_audio_region`. The run token set is
`attract_start`, `guest_stopped`, `unsupported_guest_event`,
`native_execution_error`, `active_frames_completed`,
`start_input_not_observed`, `native_video_unavailable`,
`native_video_unsupported`, `native_audio_capture_unavailable`,
`native_sound_observation_unavailable`,
`native_audio_capture_inconsistent`, `guest_instruction_budget_exhausted` and
`mvs_bus_access_fault`. The import token set is `ok` plus the documented
`mvs_importer --selected` classes, including `probe_budget` and
`transform_unsupported`; an exit code
outside that contract is the named `import_failed` fallback.

### Total classification

One table-driven function in `qualify_runner.py` interprets the raw tuple.
Validation recomputes the class and rejects a receipt whose stored
`classification` disagrees; a second interpretation is not permitted.
`unknown` is a named, counted outcome for an unhandled token or combination,
never a silent default.

| Condition | Class |
|-----------|-------|
| import `bios_missing`, `bios_incompatible`, `zoom_incompatible` | `bios_mismatch` |
| import `malformed`, `unsupported_feature`, `limit_exceeded`, `decompress_failed`, `ambiguous`, `missing_input`, `unsupported_set`, `probe_budget` | `media_set_mismatch` |
| import `transform_unsupported` (a recognized load-time transform the importer does not implement) | `transform_unsupported` |
| import `memory`, `output_failed`, `import_failed` | `host_fault` |
| load `native_instance_unavailable` | `host_fault` |
| any other non-`ok` load, including `missing_audio_region` | `load_rejected` |
| run `native_video_unavailable`, `native_audio_capture_unavailable`, `native_sound_observation_unavailable`, `native_audio_capture_inconsistent`, `native_execution_error` | `host_fault` |
| run `native_video_unsupported` (a media-admitted profile limitation, not a host failure) | `video_gap` |
| run `mvs_bus_access_fault` | `board_fault` |
| run `guest_instruction_budget_exhausted`, `start_input_not_observed`, `guest_stopped`, `attract_start` | `budget_exhausted` |
| run `unsupported_guest_event` with `component=main_cpu`, `stage=execute`, `underlying_status=owned_cpu_unsupported_opcode` | `unsupported_cpu_encoding` |
| run `unsupported_guest_event` with `component=board` or `reason=bus_failure` | `board_fault` |
| run `unsupported_guest_event` with a host-fault underlying status | `host_fault` |
| run `active_frames_completed` with a declared video predicate that fails | `video_gap` |
| run `active_frames_completed` with a declared audio predicate that fails | `audio_gap` |
| run `active_frames_completed` with the declared predicates passing | `pass` |
| any unhandled token or combination | `unknown` |

The plan schema `mvs-qualification-plan/v1` is a strict allow-list
(`active_frames`, `frame_inputs`, `capture_frames`, `sound_windows`,
`video_advance_frames`, `video_required`, `audio_required`). Unknown plan or
receipt fields, path-like strings, timestamps, non-string statuses, private
media hashes and a `local` set reference without an opaque id are rejected.
A video predicate requires a captured frame witness; an audio predicate
requires declared sound windows.

## MVS corpus baseline

`mvs-corpus-baseline/v1` is the tracked measurement over the frozen private
corpus. `tools/mvs/corpus_run.py` projects it from the path-free aggregate and
publishes one canonical, path-free, timestamp-free JSON record. It is
point-in-time evidence, not a pass/fail gate.

The baseline binds `inventory_id`, `source_revision`, `catalog_sha256`,
`plan_sha256` (the sorted per-title plan multiset), `denominator` and the exact
`media_caps` read from `include/glueyneo/glueyneo.h`. Its records are:

| Record | Fields |
|--------|--------|
| `covered` | number of titles measured |
| `missing` | `count` and a path-free `reason` (or `null` on a full run) |
| `partial` | true exactly when `missing.count > 0` |
| `counts` | `media_rejected`, `load_rejected`, `run_outcome` |
| `by_classification` | the total-class histogram |
| `public_titles` | rows only for the five already-public set ids |
| `anonymous_count` | titles without a public set id |
| `media_rejection_semantics` | the fixed statement that media rejection is not an emulation failure |
| `measurement` | `run_id` and the documented `corpus_run.py --baseline` command |

The invariants are `covered + missing.count == denominator` and
`sum(counts) == covered`; a full run has `missing.count == 0`, `partial ==
false` and `covered == denominator`, while a partial run carries a nonzero
missing count and a reason. A membership change creates a new `inventory_id`
and invalidates comparisons with the previous baseline.

`mvs-corpus-baseline/v2` is the after-admission measurement. It carries every
v1 field unchanged, keeps `media_caps` as the same 12 legacy fields so the
frozen v1 equality test stays meaningful, and adds a six-field
`generic_media_caps` object (`generic_max_media_bytes`,
`generic_max_region_bytes`, `generic_program_bytes`, `generic_fixed_bytes`,
`generic_audio_program_bytes`, `generic_sprites_bytes`) read from the same
`include/glueyneo/glueyneo.h`. Its `measurement.command` names
`corpus_run.py --baseline-v2`. The frozen `corpus/baseline/corpus-v1.json`
stays the v1 provenance record and is never rewritten.

`mvs-corpus-delta/v1` is the before/after comparison. Its `before` and `after`
blocks each bind the five identities (`source_revision`, `catalog_sha256`,
`plan_sha256`, `inventory_id`, `denominator`), and both blocks must name one
inventory and denominator. `counts` records each of `media_rejected`,
`load_rejected` and `run_outcome` as a `before`/`after` pair, while
`by_classification_delta` records the after-minus-before difference for every
class present in either baseline. The sum of the count differences equals the
sum of the classification differences. The delta is canonical JSON, path-free
and scanner-clean: a free-form field, a private path, a bare digest or a
per-title row for an anonymous title is rejected. The v2 baseline, v2 aggregate
and delta are tracked under `corpus/baseline` and `corpus/coverage`, with the
schema under `corpus/schema`; all three directories are in the publication and
release source paths, so the existing scanners cover the new files.

## Identity and result records

Schema version 1 uses canonical UTF-8 JSON: object keys sorted lexically,
compact separators, no duplicate keys, and one final newline. File and case
arrays are sorted by their relative `path` or stable `case_id`. Digests are
lowercase SHA-256. Identity includes the full Git source revision, a digest of
the sorted relevant source-file inventory, an explicit relevant-tree dirty
flag, the owned CPU source digest, every pinned Unity source and MIT notice
digest, fixture-manifest and generated-input/output digests, built runtime and
runner digests, compiler, CMake, generator, SDK status, OS class, architecture,
build configuration, and public-safe host class. Filesystem paths in published
records are repository-relative or artifact basenames; usernames, hostnames,
serial numbers, environment dumps, private media and private corpus hashes are
excluded.

Every suite/case preserves one of `pass`, `fail`, `skipped`, `unsupported`, or
`unknown`. A passing behavioral lane requires at least one named case and a
positive assertion denominator. Each pass record carries expected and observed
values. `skipped`, `unsupported`, and `unknown` require a specific reason and
cannot increase passing-case or assertion counts. Required lanes must pass;
an all-skipped/empty aggregate fails closed. Failure records are retained
instead of being replaced by a later favorable rerun. Controls exercise named
rejection reasons for malformed, zero-count, stale, mismatched, duplicate,
noncanonical, privacy-contaminated, erased-failure, and spoofed-pass records.
The process-heavy ThreadSanitizer CTest lane runs one test at a time; its receipt
retains the earlier parallel timeout and the serial diagnostic that identified
host process/thread contention.

Current SDK identities also carry an `mvs_importer` proof: the platform
executable basename and SHA-256, sorted source rows and their digest, and a
dirty flag for the exact importer closure. That closure includes the importer,
the CMake build inputs and zlib provenance documentation, every vendored zlib
implementation/header, and its license. The MVS CTest receipt copies the
importer basename, artifact digest and source digest. Before and after the named
MVS tests, the collector checks that generated CTest commands point to the
identity's importer and that its artifact and source proof still match. MVS
receipts without this proof fail validation. The field stays optional for
legacy non-MVS evidence records. Before capturing the SDK identity, the Debug
build removes any existing importer at that configured path and requires the
build to recreate it, so a pre-capture same-path substitute cannot establish
its own expected digest.

`fixtures/diagnostic/manifest.json` records the MIT original C fixture recipe,
source identities, build-local 522-byte ROM+RAM-prefix outputs, rights and
notices, no-firmware requirement, Unity pin/file notices, independent Motorola
manual references, explicit oracle ancestry, and limitations. Expected output
digests serialize fields as `>IIIQQQQII`: arithmetic, initialized-data, BSS,
requested cycles, elapsed cycles, overshoot, instruction count, terminal PC,
and stop reason. This avoids C-struct padding and host byte-order dependence.
The manuals support the selected CPU instructions and timing, not board timing
or physical bus behavior. The source fixture binaries are generated locally;
they are not committed.

## Collection row validation and stable errors

Decoded JSON proves only that a value is valid JSON. It does not prove that a
collection member is an object. Validators check collection members before
sorting by a row field, reading a member, building path dictionaries, or
comparing fixture scenarios. This order makes malformed-input reasons stable
and keeps `AttributeError` or `TypeError` from escaping as the public result.

| Evidence collection | Container / cardinality | Non-object member | Order or duplicate failure |
| --- | --- | --- | --- |
| Matrix `lanes` | `matrix-lanes-missing` for a non-array; an empty array continues to `matrix-revision-missing` | `matrix-lane-malformed` | Unknown or duplicate lane names use `matrix-lane-duplicate`; missing required lanes use `matrix-missing-lane` |
| Identity `relevant_source_files` | `identity-order` for empty or non-array rows | `identity-malformed` | Unsorted rows use `identity-order`; duplicate paths use `duplicate-identity-row` |
| Identity `unity_files` | `identity-order` for a non-array | `identity-malformed` | Unsorted rows use `identity-order`; a changed or incomplete pinned inventory uses `identity-mismatch` |
| Identity `runtime_artifacts` | `identity-order` for empty or non-array rows | `identity-malformed` | Unsorted rows use `identity-order`; duplicate paths use `duplicate-identity-row` |
| Importer `source_files` | `importer-identity-order` for empty or non-array rows | `importer-identity-malformed` | Unsorted rows use `importer-identity-order`; duplicate paths use `duplicate-identity-row` |
| Importer comparison `relevant_rows` | `identity-malformed` for a non-array | `identity-malformed` | A missing or changed importer proof uses `importer-identity-mismatch` |
| Manifest `source_inputs` | `manifest-empty` for empty or non-array rows | `manifest-identity` | Unsorted rows retain `manifest-empty`; duplicate or incomplete source inventories use `manifest-identity` |
| Manifest `dependencies` | `manifest-dependency` for a non-array or a count other than one | `manifest-dependency` | The single dependency must retain its immutable Unity pin and MIT declaration (`manifest-dependency`) |
| Manifest dependency `files` | `manifest-order` for a non-array | `manifest-dependency` | Unsorted rows use `manifest-order`; duplicate, incomplete, or unexpected files use `manifest-dependency` |
| Manifest `fixtures` | `manifest-empty` for an empty or non-array collection; exactly two scenarios are required | `manifest-fixture` | Wrong count or noncanonical A-then-B order uses `manifest-order` |

For manifest `source_inputs`, malformed members take precedence over sorting,
path uniqueness and inventory comparison. Dependency members are checked before
the exactly-one cardinality check; dependency file members are checked before
sorting and inventory comparison; fixture members are checked before the
two-row count and scenario comparison. Existing empty, order, cardinality,
duplicate, and mismatch reasons remain in effect for object-shaped rows.

Source-size fields remain positive JSON integers with their exact canonical
decimal representation. Values around `2**53` are not rounded or converted
through floating point; zero and negative sizes keep the `manifest-identity`
rejection. Validation does not rewrite canonical valid input or retained
failure evidence. The generated verifier suite binds every test case key to a
unique CTest name and case ID, and fails when a case is missing or duplicated.

The privacy scan rejects personal absolute paths, email addresses, and obvious
serial/host identifier fields in public records. It is a conservative text
scan, not a general secret detector: it does not inspect arbitrary binary
artifacts or infer whether an unlabelled string is private. The aggregate
therefore records only allowlisted identities and summaries rather than raw
process logs or environment contents.

## Cost protocol

The baseline is one fixed workload: the original scenario A fixture, unsanitized
Release SDK configuration, one private-test-allocator create/load/run/destroy
path around the public load/run/observe calls, exactly 172 guest cycles, output
tuple `10, 0x1237, 1`, twelve instructions, PC `0x012e`, STOP. The collector
performs exactly three warmups, retains 31 paired load and diagnostic-execution
samples, and records three clean local builds in distinct temporary build
directories with at most two build workers. Each load sample times 32
precreated independent instances, and each run sample times 32 separate
preloaded instances, in separate monotonic-clock intervals. The collector
retains each batch total and reports its integer per-operation average. This
avoids publishing a false zero when one short operation falls within a host
clock tick. Retained raw nanosecond samples, clock resolution, median, minimum,
maximum, range and normalized spread are recorded and checked against the raw
arrays. No outlier is silently discarded; every discarded observation would
need its original value and explanation, and a passing baseline currently
permits none.

Private test allocator counters identify owned allocation count and bytes for
every retained sample. The recorded peak is the maximum measured live count and
bytes after successful first load. All allocations remain live after candidate
publication and the run path makes no owned allocations, so this boundary
measurement covers the fixed workload. Process RSS is explicitly unsupported
in this record because the helper did not measure it; it is never used to infer
owned bytes. Cold-build samples include configure and build wall time and use
separate cleaned temporary directories. These three observations are low-count
and environment-sensitive. They are reproducibility data, not calibrated
budgets, tail-latency estimates, hosted runner-minutes, or gameplay throughput.

The baseline identity names the Release runtime/test library/runner hashes,
compiler identity read from generated CMake metadata, fixture and output
digests, source revision and relevant-file inventory, helper source/binary
digests, build flags, host class and exact workload. Host timing uses
`CLOCK_MONOTONIC`; guest-cycle time remains the fixed 172 cycles and is not
mixed into host nanoseconds. Reported ranges describe these samples only; they
do not establish independent-run variance or rare latency tails.

The supported local gate is `python3 tools/verify_sdk.py`. It has named focused
suite selectors and finite child-command timeouts. Unsupported optional tool
lanes remain explicit with zero pass/assertion contribution. Phase 03 owns
hosted CI, branch protection, release authority, and support-matrix qualification.

## Platform matrix evidence

The platform matrix is a separate schema from the local SDK receipt. Each
required row names one exact compiler/SDK/OS-image/architecture/configuration
combination, the full source revision, the actual CMake/compiler and fixture
identities, a runner identifier, outcome, positive behavioral assertion count,
and measured job and cold-build durations. The required rows are Linux x64
Clang and GCC, macOS arm64 AppleClang, Windows x64 MSVC, plus Linux Clang
sanitizer and seeded-fuzz controls. A green parser fixture does not execute any
of these lanes.

The sanitizer command's per-lane JSON artifact may include a `failure_diagnostics`
array when a sanitizer lane fails. It carries only allowlisted test names and
counts, failure stage and source digests, a redacted failure summary bounded to
8 KB, and, when runtime CTest ran, the original CTest-output SHA-256, byte
count, truncation flag, and redacted excerpt bounded to 16 KB. These CTest
fields may be null for configure or build failures. The producer scans the
complete report for private paths and identifiers before writing the lane
artifact. Passing sanitizer lanes and other matrix lanes omit this optional
field; raw logs and environment values are not included.

Local runs may record the actual host and successful diagnostic results, but
remain `unknown` as platform-matrix evidence unless the run supplies the
GitHub Actions job ID and exact hosted image name/version. This prevents a
developer workstation observation from qualifying a hosted runner lane.

Outcomes remain `pass`, `fail`, `skipped`, `unsupported`, or `unknown`. Only an
observed `pass` with a positive assertion denominator can qualify a support
row. Unknown, skipped, unsupported and failed rows require a reason and never
contribute passing assertions. The aggregate requires every named row at the
same source revision. It records the slowest measured required job as critical
path and computes runner minutes from the retained per-job elapsed durations;
cold-build duration comes from a measured clean configure/build. These values
are evidence for that runner image and commit, not a generalized platform or
cost guarantee.
