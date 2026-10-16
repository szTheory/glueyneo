# Phase 05 Review Preflight

**Frozen source:** `bd8736b1b0e06ea25392916d1c58d6c0ea090ab5`
**Purpose:** Supplemental source-coverage and finding ledger for gap planning. This artifact does not replace or edit `05-REVIEW.md`.

## Review ancestry and coverage

The current `05-REVIEW.md` round records a 15-file source review at `95ee7a04ada1`, for the phase delta `5322a20a0bbb..004dd065be10`. Its reviewed files are:

`experiments/owned_cpu/SUBSET.md`, `experiments/owned_cpu/cpu.c`, `experiments/owned_cpu/cpu.h`, `experiments/owned_cpu/source-manifest.json`, `experiments/owned_cpu/state-inventory.json`, `src/instance.c`, `src/sdk_private.h`, `tests/mvs/test_mvs.c`, `tests/mvs/test_mvs_qualification.py`, `tests/owned_cpu/ORACLE.md`, `tests/owned_cpu/test_semantics.c`, `tests/owned_cpu/test_timing.c`, `tests/workflow/test_public_content.py`, `tools/mvs/qualify_local_boot.py`, and `tools/public_content.py`.

The only later source change is the field-wise calendar equality repair in `tests/mvs/test_mvs.c` (`5784c9b..4ca685e`), independently re-reviewed as a source-only repair. The focused MVS tests and padding controls are recorded in the 05-26 evidence. There are no source changes from `4ca685e` through the frozen source.

The earlier exact candidate review at `e80672845fc60d94d8a44eab416377534c9a99f1` documents the public receipt/CI route, not a file-by-file review of the later MVS and CPU implementation deltas. The 05-01/05-02/05-03 historical reviews describe importer, native MVS, CPU, API, and smoke-runner scopes, but do not bind those reviews to an immutable source SHA; the 05-02 review explicitly describes an uncommitted checkout. Treat those as historical evidence, not exact-revision coverage.

I directly reviewed the additional source deltas after `e80672845fc60d94d8a44eab416377534c9a99f1` and before the current review base, at the frozen source: `src/mvs/mvs_bus.c`, `src/mvs/mvs_protocol.c`, `tests/owned_cpu/negative_timing.py`, `tests/owned_cpu/test_cold.c`, `tests/owned_cpu/test_diagnostic.c`, `tests/owned_cpu/test_faults.c`, `tests/owned_cpu/test_state.c`, `tools/mvs/check_sources.py`, `tools/mvs/mvs_import.c`, and `tools/mvs/mvs_qualify.c`. `docs/mvs-media.md` was checked as the behavioral and source-table contract. The only additional defects established in this pass are WR-03 and WR-04 below.

The earlier review ancestry did not bind every pre-e806 path to a per-file source identity. The supplemental review below closes that coverage gap at the frozen source. It does not claim that the historical prose reviews themselves covered the files where their exact scope did not list them.

## Supplemental coverage at frozen source

I inspected the following current source paths at `bd8736b1b0e06ea25392916d1c58d6c0ea090ab5`. The final column records the exact current Git blob and the ancestry used; source identities are included so the gap plan can select only later changes.

| Path | Frozen blob | Coverage and ancestry |
|---|---|---|
| `CMakeLists.txt` | `81988aaeb3f2421b678c2eda58de0cc654b63da4` | Inspected current runtime-source, MVS test, importer/zlib, sanitizer, and platform target wiring. Phase 04 exact CMake coverage reaches `d638d3ef086e957af7d40b2e64767af7e5c492d4` (`f0c9bfab606316f9173491dc3914e5bf30f05b44`); Phase 05 hunks are reviewed here. |
| `include/glueyneo/glueyneo.h` | `a7c48d2fa0c3857518e18c2030f903e5252d9214` | Directly inspected the current versioned MVS manifest and bus-fault observation declarations, including the caller-sized prefix contract. The blob is unchanged from the 867f3177 source tree, but was not in that review's file list. |
| `src/libretro/libretro_core.c` | `f7a54ab233a901cbe7a7e842e01105742fb567e4` | Directly inspected the complete current adapter and its MVS parsing/logging delta, including fixed generic messages, callback lifecycle, bounds checks, and load cleanup. |
| `tests/mvs/fuzz_import.c` | `3f07934ddb9d29a0948908f8473f33c7b4582409` | Directly inspected the current bounded file reader and deterministic mutation loop. The current blob is unchanged from the reviewed 867f3177 tree. |
| `tests/consumers/check_package.py` | `1bf3b46be839ad08f77c640375c452ce3a667bed` | The file is in Phase 04's exact 867f3177 review scope. Inspected the later Phase 05 consumer-oracle adjustment and confirmed its expected 172-cycle output agrees with the current SDK evidence oracle. |
| `tests/libretro/retroarch_smoke.py` | `27ca3454eec20bd9e72dabfebc580d540e72caf0` | Exact Phase 04 R6 `reviewed_head` is `983533dacf8488c36dbf14a6f212d03f7eaef031`, with the same blob. The Phase 05 selected-bundle validation delta and the current generic/unknown reporting path were checked. |
| `tests/libretro/test_retroarch_smoke.py` | `cfd52d4665af1256d57b269fc54a946bc66fe2d5` | Exact Phase 04 R6 `reviewed_head` is `983533dacf8488c36dbf14a6f212d03f7eaef031`, with the same blob. The Phase 05 synthetic valid, malformed, missing, oversized, and no-content-digest controls were checked. |
| `tools/sdk_evidence.py` | `b76bd761eb371b757b93cd5fd8a7dd87f1efef2b` | Directly inspected the current relevant-source inventory, filtered dirty check, runtime-artifact identity construction, and MVS evidence identity. This is the source of WR-05. |
| `tools/verify_sdk.py` | `1ec20e375c890d96d211aa007c71df7dcd94aaf2` | Directly inspected current MVS lane collection/validation and the nine-name inventory wiring, plus the matching 172-cycle baseline field. |
| `tests/sdk/test_matrix_evidence.py` | `dee71150c571e4a1daeb845b3d0fefc3729b927e` | Directly inspected current MVS count/name/staleness controls and relevant-source/artifact identity tests. The existing controls do not detect WR-05. |
| `third_party/zlib/` | tree `d6c7f5ac88fc1ffb880511e4804b199bcf53d9db` | Provenance and isolation only, as scoped: the tree is unchanged from `40e59364794a1d6ce71a61be08efa57ba76ae8fa`; `CMakeLists.txt` and `docs/mvs-media.md` identify upstream zlib 1.3.2 at `da607da739fa6047df13e66a2af6b8bec7c2a498`, retain `third_party/zlib/LICENSE`, and link the static target only from importer targets. I did not rereview unchanged zlib implementation internals. |

The two Libretro smoke paths have exact Phase 04 reviewed-source ancestry at R6 and are unchanged through the frozen revision. Other entries above were directly inspected at their frozen blob identities, including all Phase 05 deltas where their prior exact review scope did not cover them. No source files were changed and no runtime/test/private-media/hosted action was run in this supplemental pass.

## Findings for the reconciled ledger

### WR-03: Required source IDs accept suffix-only rows

**Severity:** WARNING
**File:** `tools/mvs/check_sources.py:142-149`
**Status:** Open

**Issue:** The checker reduces each row ID to its `S<digits>` prefix before testing `--require`. A supplemental row such as `S1b` therefore satisfies `--require S1` even when the primary `S1` claim row is missing. The table uses suffix rows for distinct subclaims, so this can produce a false-green source gate without validating the required primary excerpt.

**Source proof:** `ROW_RE` explicitly accepts an optional letter suffix at line 25. The evidence table distinguishes `S1`'s value-meaning claim from `S1b`'s address claim in `docs/mvs-media.md:673-674`.

**Reproduced probe:** With a mocked successful fetch and one valid `S1b` row only, invoking the checker with `--require S1` printed `sources ok: 1 rows` and returned exit 0. No network fetch or repository source mutation was used.

**Fix:** Track exact row IDs when satisfying `--require` (and reject duplicate IDs if uniqueness is part of the table contract). Add a regression where `S1` is absent but `S1b` is valid; the required check must fail.

### WR-04: Calendar no-op commands restart a stopped clock

**Severity:** WARNING
**File:** `src/instance.c:461-467`; missing control in `tests/mvs/test_mvs.c:1750-1769`
**Status:** Open

**Issue:** Before command dispatch, `command >= GN_CAL_TP_64HZ` sets `clock_running`. That includes commands 12-14, which the public contract says have no effect. After TIME_SET stops the clock, any of these documented no-op commands silently resumes timekeeping. The switch's `default` then leaves the newly changed state in place.

**Source proof:** `docs/mvs-media.md:607` records commands 12-14 as no-effect based on pinned MAME differential rows S21l-S21q; the implementation comment at `src/instance.c:459-460` says the same. This is reference-emulator evidence, not independent hardware proof. Existing calendar tests establish TIME_SET stopping and TIME_READ resuming at `tests/mvs/test_mvs.c:1750-1769`, but do not exercise 12-14.

**Fix:** Resume the counter only for REGISTER_HOLD and defined pulse commands 4-11. Add a negative-control test that TIME_SET is followed by each command 12-14 and enough emulated time to show the counter remains stopped.

### WR-05: MVS receipt identity omits its importer dependency and executable

**Severity:** WARNING
**Files:** `tools/sdk_evidence.py:83-105, 392-416`; `tools/verify_sdk.py:511-518`; missing controls in `tests/sdk/test_matrix_evidence.py:208-217, 229-256` and `tests/sdk/test_evidence.py:17-42, 206-210`
**Status:** Open

**Issue:** The MVS CTest receipt copies the source revision and relevant-source digest into the lane, but the source inventory omits every vendored zlib file even though the importer links that dependency. The dirty check is restricted to the same list. The collected artifact hashes cover the SDK runtime libraries and diagnostic runner, not `mvs_importer`. Therefore a locally modified zlib source or a substituted/stale importer can run the MVS tests without making the recorded source identity dirty or binding the tested importer bytes to the receipt. This is separate from WR-01's custom-importer freshness mismatch, though both need executable-identity coverage.

**Source proof:** `tools/sdk_evidence.py:83-105` includes `CMakeLists.txt` and `tools/mvs/mvs_import.c`, but no `third_party/zlib` paths. `public_source_identity()` hashes only those rows and filters `git status` through that same list at lines 392-396. Its artifact list at lines 406-416 excludes `mvs_importer`. `validate_mvs_lane()` at `tools/verify_sdk.py:511-518` checks CTest names/count, source revision, relevant digest, and output digest only. The existing matrix test asserts the included MVS source subset and expects only runtime libraries plus the diagnostic runner; the evidence schema accepts an identity containing only `libglueyneo.a`.

**Fix:** Bind the MVS lane to the actual importer: include the pinned zlib source/license (or an equivalent immutable dependency manifest) in relevant-source hashing and dirty detection, record the exact `mvs_importer` artifact digest, and require both identities in MVS-lane validation. Add negative controls for a changed zlib input and a missing/mismatched importer digest.

**Evidence status:** Source inspection only; no mutation probe or test was run in this supplemental audit. This finding reopens the `T-05-11` closure in `05-SECURITY.md`, whose mitigation requires the MVS relevant-source digest to identify the committed source. `T-05-SC` zlib pin/license/isolation rows remain supported by the current pin, retained license, importer-only linkage, and unchanged vendored tree; the concern is that the evidence inventory misses dirty dependency changes. Existing open `T-05-43` is also affected by the incomplete source digest.

## Carried gates and evidence

- **WR-01 remains open:** importer freshness is checked against default `sdk-debug` targets while a caller-supplied importer can be executed. Keep the finding and its regression requirement from `05-REVIEW.md`; the parent-reported positive/mutation importer CTest pass (2/2) does not close the executable-identity gap.
- **WR-02 is fixed:** the calendar snapshot test now compares fields, and the focused repair review passed. Do not carry WR-02 as open.
- **WR-05 reopens T-05-11:** the nine-test inventory and stale-digest checks remain useful, but they do not bind the vendored importer dependency or importer binary. The zlib dependency-scope mitigation remains independently intact.
- **R20 remains a control-ownership blocker:** output 3 is unimplemented and the existing wrong-behavior control expects failure. This is not evidence authorizing implementation; a recovery plan must move/retain a valid unsupported-neighbor control before any such change.
- **25-SR-06 remains UNKNOWN:** the original archive-test first failure has no established cause. The parent-reported retained-singlecase pass (1/1) does not explain that failure; later green runs must not be recorded as its fix.
- GAME-02, selected-media compatibility, actual RetroArch behavior, and the missing C35 handoff remain unqualified.

## Evidence attribution

The source-gate issue is supported by a fresh synthetic mocked probe. The calendar issue is supported by source inspection and a documented contract mismatch; no runtime test was run in this preflight. WR-05 is supported by direct evidence-path inspection; no mutation probe or test was run. No full repository suite, private-media qualification, hardware test, GUI launch, or hosted action was performed here. Test counts above are carried from the identified review/validation records or parent-reported current-turn checks, not fresh runs by this reviewer.
