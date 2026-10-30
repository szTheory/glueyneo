# Phase 07: Usable source-bound SDK delivery - Pattern Map

**Mapped:** 2026-10-28
**Files classified:** 28 planned or conditional paths
**Analogs found:** 28 / 28 by role/data flow; two evidence behaviors need new implementation patterns

All existing analogs below were verified with `git ls-files`; none is a generated mirror. Candidate paths labeled **New** are proposed names because CONTEXT.md leaves sample names to planning.

## File Classification

| Area | New/Modified Files | Role / Data Flow | Closest Analog | Match |
|---|---|---|---|---|
| Installed examples | **New** `examples/continuation.c`, `examples/persistence.c`; **New if split** `examples/persistence_host.c`, `examples/persistence_host.h` | component / request-response, file-I/O | `examples/diagnostic.c`; `tests/sdk/save_process.c`, `tests/sdk/save_host.c` | role-match |
| Installed consumers | `tests/consumers/CMakeLists.txt`, `tests/consumers/header.cpp`, `tests/consumers/check_package.py`, `tests/consumers/test_playable_install.py` | config and test / build-link, file-I/O | `tests/consumers/CMakeLists.txt`, `tests/consumers/sound_consumer.c` | exact / role-match |
| Sanitizer export | `CMakeLists.txt`, `tests/sdk/controls.py`, `tests/consumers/CMakeLists.txt`, `tests/consumers/header.cpp` | config and test / build-link | `CMakeLists.txt`, `tests/consumers/header.cpp` | role-match; final-link behavior is missing |
| Evidence rows | `tools/sdk_evidence.py`, `tests/sdk/test_evidence.py`, `tools/verify_sdk.py` | utility and test / transform, batch | `tools/sdk_evidence.py`, `tests/sdk/test_evidence.py` | exact |
| Release/archive closure | `tools/release_manifest.py`, `tools/release_state.py`, `tests/consumers/test_release_consumer.py`, `tests/consumers/check_package.py`, `.github/workflows/release.yml` (only if routing needs edits) | utility and test / file-I/O, batch | `tools/release_manifest.py`, `tests/consumers/test_release_consumer.py` | exact |
| Rights/source identity | `tools/public_content.py`, `tests/workflow/test_public_content.py`, `tools/sdk_evidence.py`, `tests/fixture/rights-manifest.json`, `docs/rights-inventory.md` | utility and test / batch, transform | `tools/public_content.py`, `tests/workflow/test_public_content.py` | exact |
| Guide and support contracts | `README.md`, `docs/native-state.md`, `docs/native-save.md`, `docs/frontend-continuation.md`, `docs/testing.md`, `docs/releasing.md`, `docs/public-content.md` | utility / request-response | `README.md`, `docs/native-state.md`, `docs/native-save.md`, `docs/frontend-continuation.md` | role-match |

## Pattern Assignments

### Installed C examples and package consumers

**Analogs:** `examples/diagnostic.c`; `tests/consumers/CMakeLists.txt`; `tests/consumers/sound_consumer.c`.

`diagnostic.c` keeps the example self-contained: public header first, standard C headers, bounded exact fixture read, explicit manifest, status checks and fixed machine-readable result. The installed consumer project supplies the tested CMake contract:

```cmake
find_package(Glueyneo "${GLUEYNEO_CONSUMER_VERSION}" EXACT CONFIG REQUIRED)
add_executable(glueyneo-installed-c "${GLUEYNEO_CONSUMER_C_SOURCE}")
target_link_libraries(glueyneo-installed-c PRIVATE Glueyneo::glueyneo)
target_compile_features(glueyneo-installed-c PRIVATE c_std_17)
```

**Source:** `tests/consumers/CMakeLists.txt` lines 11-21. `sound_consumer.c` lines 95-110 is the stronger runtime analog for fixture loading, `gn_create`, MVS load, audio-capacity query and file/trace setup. `header.cpp` lines 6-17 is only a C++ header/lifecycle smoke test; it does not force the YM runtime path. Make the instrumented C and C++ consumers exercise a loaded public-fixture path and compare meaningful outputs. Keep separate C and C++ final executables.

`test_playable_install.py` lines 28-59 binds the documented shell commands to the real consumer source and required API call order; lines 93-118 use bounded subprocesses, structured outcomes and trace parity. Reuse this command-to-executable pattern for the new guide. `check_package.py` lines 1002-1024 explicitly stages the source files used by the README test, so add new examples, fixture recipe and helper there as well as to the release SDK bundle.

### Persistence host seam and guest oracle

**Analogs:** `tests/sdk/save_host.h`; `tests/sdk/save_host.c`; `tests/sdk/save_process.c`; `tests/fixture/public_save_guest.c`.

The accepted host witness keeps immutable export bytes, receipt, owner, slot and unresolved state in a caller-owned transaction (`save_host.h` lines 53-74). It publishes first and acknowledges only after the filesystem protocol succeeds:

```c
transaction->publication_in_flight = 1;
transaction->outcome = save_host_publish(transaction, 0);
transaction->publication_in_flight = 0;
transaction->unresolved =
    transaction->outcome == SAVE_HOST_OUTCOME_UNCERTAIN;
transaction->active = transaction->commit_failed;
return transaction->outcome;
```

**Source:** `tests/sdk/save_host.c` lines 335-349; the final ACK is in lines 258-270. Derive the sample helper from this ownership/ordering seam, but omit `save_host_faults`, stage callbacks, barriers, CLI controls and test-only supervisor machinery. Preserve distinct `missing`, `invalid`, `committed`, `not committed`, `uncertain`, and `unsupported` results. Existing file-commit behavior is Darwin/F_FULLFSYNC only; portable core export/import remains a separate example route.

`public_save_guest.c` lines 50-67 and 98-131 show the small first-party guest recipe and SRAM accesses. The process witness at `save_process.c` lines 108-125 observes guest writes by calling `gn_test_mvs_read_bus8`; that hook is private and cannot be copied into an installed sample. Build the example around a public video or run-result oracle that varies with reopened SRAM. A bounded GNST reader is the approved fallback if public output cannot expose it.

### Conditional sanitizer link usage

**Analogs:** `CMakeLists.txt`; installed consumer targets in `tests/consumers/CMakeLists.txt`; sanitizer supervisor in `tests/sdk/controls.py`.

Current compiler instrumentation is `PRIVATE`; static targets deliberately skip `target_link_options` because archives have no final link. The existing private C++ runtime uses an exported language-conditioned interface link item:

```cmake
if(_runtime_type STREQUAL "STATIC_LIBRARY")
  if("stdc++" IN_LIST CMAKE_CXX_IMPLICIT_LINK_LIBRARIES)
    target_link_libraries(${target} INTERFACE "$<$<LINK_LANGUAGE:C>:stdc++>")
  elseif("c++" IN_LIST CMAKE_CXX_IMPLICIT_LINK_LIBRARIES OR APPLE)
    target_link_libraries(${target} INTERFACE "$<$<LINK_LANGUAGE:C>:c++>")
  endif()
endif()
```

**Source:** `CMakeLists.txt` lines 154-167. Use this target-scoped/exported usage pattern for only the sanitizer runtime selector on explicitly instrumented static builds. Keep compile instrumentation private, exclude warning/frame-pointer/recovery flags from consumer usage, and make `NONE` produce no sanitizer requirement. `cmake/GlueyneoConfig.cmake.in` lines 1-5 includes the exported targets; `CMakeLists.txt` lines 437-455 installs that config/export. Test the installed, relocated C and C++ executable links and runs, a missing-usage negative control, and ordinary static/shared consumers. `tests/sdk/controls.py` lines 331-378 is the current private-flag/export check; extend it rather than treating archive creation as final-link evidence.

### Evidence and manifest row guards

**Analogs:** `tools/sdk_evidence.py`; `tests/sdk/test_evidence.py`; `tools/release_state.py`.

The stable error boundary is `EvidenceError(reason, message)` (`sdk_evidence.py` lines 165-170). `validate_matrix_report` guards each lane before `.get` (lines 186-194), but `build_matrix_report` currently sorts and dereferences before validation (lines 335-354). Validate list shape and every element as an object at each collection boundary before sorting, `.get`, hashing, or set construction. Keep collection-specific stable reasons and preserve order, duplicate and digest checks.

```python
for row in lanes:
    require(isinstance(row, dict), "matrix-lane-malformed",
            "each lane must be an object")
    name = row.get("lane")
```

**Source:** `tools/sdk_evidence.py` lines 186-194. Apply the same guard ordering to identity source/Unity/artifact rows, importer source rows, and fixture manifest source/dependency-file/fixture rows (lines 542-615 and 871-895). `tests/sdk/test_evidence.py` lines 123-131 has the named-reason assertion helper; add null/list/string/number/boolean and mixed-list mutations to `cases()` and its returned inventory, then retain the `--case`/`--all` result contract (lines 362-384). `tools/verify_sdk.py` lines 1321-1329 consumes and records named evidence cases.

Release asset manifests use `ReleaseStateError` and already guard object rows before name/size/digest operations (`tools/release_state.py` lines 226-245, 265-278, 327-340); keep those guards and add any missing boundary vectors in `tests/consumers/test_release_consumer.py`.

### Curated source and protected delivery

**Analogs:** `tools/release_manifest.py`; `tools/release_state.py`; `tools/workflow/release_identity.py`; `.github/workflows/release.yml`.

`release_manifest.py` owns the curated `SOURCE_PATHS` allowlist (lines 22-44), resolves a full immutable Git commit and its manifest version (lines 260-272), then archives that commit and builds static/shared installs (lines 301-355). It explicitly copies the consumer CMake project, README, diagnostic and sound fixture inputs into the SDK bundle (lines 356-367). Extend this existing closure for both examples and any helper/recipe; the broad `examples`/`tests` source roots already enter the source archive, but runnable package commands need their helper and fixture files copied into the SDK consumer layout.

The source-bound identity pattern is `release_identity.resolve_identity`: compare workflow SHA, release tag/version, immutable tagged commit and ancestry before choosing a build (`tools/workflow/release_identity.py` lines 16-59). The protected release workflow checks out the selected commit, runs its package matrix, stages through the existing draft gate, verifies downloaded bytes and rebuilds the downloaded source with `test_release_consumer.py` (`.github/workflows/release.yml` lines 126-195, 337-388). Keep this workflow and its token boundary; no alternate publisher or source identity based on mutable planning state.

`test_release_consumer.py` lines 275-363 is the local analog for extracted offline source builds, archive/artifact digest checks, notices, and static/shared SDK contents. Lines 381-431 verify consumers after relocating the SDK and hiding the source/build trees. Add example command closure and current source identity assertions to these existing controls.

`public_content.py` lines 30-71 keeps release paths and the separate test-source inventory explicit; `test_public_content.py` lines 42-46 enforces equality between source-archive and scanner path policy. Update `TEST_SOURCE_PATHS`, the fixture rights manifest and `docs/rights-inventory.md` for each shipped original recipe/helper/test. A digest does not establish redistribution rights.

## Shared Patterns

- **Public consumer contract:** exact installed `find_package`, `Glueyneo::glueyneo`, C17/C++17 targets, no source/private include paths, bounded run and machine-readable pass/fail.
- **Save ownership:** one authoritative writer/slot; retain immutable bytes and receipt until resolved; publish before ACK; block branch/slot/teardown while disk work is uncertain; explicit discard never flushes implicitly.
- **Evidence validation:** reject non-object rows at the collection boundary with a stable named error; do not catch broadly or relax valid-input canonicalization.
- **Source/release identity:** bind artifacts to the exact tested public commit, archive and artifact digests; preserve notices and exact-source static/shared/downloading consumers through the existing protected route.

## No Analog Found

| File / behavior | Role / Data Flow | Reason |
|---|---|---|
| New public guest-consumption oracle for `examples/persistence.c` (use a new fixture only if needed) | utility / transform | Existing save witness observes SRAM with private `gn_test_mvs_read_bus8`; no installed public-output oracle currently proves the re-opened value was consumed. Prefer value-dependent public video/run output; otherwise use the context-approved bounded GNST reader. |
| Instrumented installed C++ consumer that forces private YM objects into the final executable | test / build-link | Existing `tests/consumers/header.cpp` only creates/destroys an instance. `sound_consumer.c` is a useful real C path but does not supply a C++ final-link/run control. |

## Metadata

**Analog search scope:** CMake/export, examples/consumers, native save witnesses, evidence tooling, source/archive tooling, and protected release workflow.
**Pattern extraction date:** 2026-10-28
