# Phase 05: Durable MVS backup RAM - Pattern Map

**Mapped:** 2026-10-26  
**Files analyzed:** 15 planned or modified paths/boundaries  
**Analogs found:** 12 / 15 (some only partial; no current durable writer or save receipt API)

Research suggests a 96-byte envelope header and a 56-byte receipt record, but those are implementation proposals within D5-01–19, not locked layouts. New private module paths below are candidate names where research leaves the boundary open. All analog paths named here were verified with `git ls-files` as tracked source; build outputs are not source analogs.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `include/glueyneo/glueyneo.h` | public API/config | request-response, caller-buffer transform | same file's state v1 API, lines 356–386 | exact for ABI shape; role-match for save contract |
| `src/instance.c` | core service/lifecycle | transform, guest writes, restore/load | same file, `gn_write8`/`gn_write16`, `gn_state_restore_mvs`, `gn_load_mvs_regions` | exact seams; no receipt analog |
| `src/sdk_private.h` | model/private declarations | per-instance state | same file, `gn_image`/`gn_instance` types in `src/instance.c:102–192` | role-match |
| `src/mvs_save.c` (candidate new module; path not fixed) | codec/utility | bounded transform | fixed state codec in `src/instance.c` | role-match |
| `tests/sdk/test_save.c` (new; explicitly suggested) | test | API/CRUD-like lifecycle and receipt transitions | `tests/sdk/test_state.c`, `tests/sdk/state_fixture.h` | role-match |
| `tests/sdk/save_host.c` (candidate new C reference host) | service | file-I/O transaction | no transactional writer exists; `tests/sdk/state_process.c` is process/harness only | no direct analog |
| `tests/sdk/save_process.c` (new or extend `state_process.c`) | test harness | subprocess/file-I/O | `tests/sdk/state_process.c` | role-match |
| `tests/sdk/test_save_process.py` (new or extend `test_state_exchange.py`) | test supervisor | subprocess/stage events | `tests/sdk/test_state_exchange.py` | exact for bounded process supervision; partial for commit recovery |
| `tests/fixture/public_save_guest.c` (new or extend the existing public MVS guest) | fixture emitter | deterministic transform/build | `tests/fixture/public_sound_guest.c` | role-match |
| `tests/fixture/test_public_save_guest.c` (new or extend existing consumer) | fixture test/consumer | guest execution and observable assertion | `tests/fixture/test_public_sound_guest.c` | role-match |
| `tests/fixture/rights-manifest.json`, `tests/fixture/ORACLE.md` | config/evidence | provenance | same files' `sound_fixture` entry and fixture oracle | exact convention |
| `tests/fuzz/state_oom.c`, `tests/fuzz/state_mutation.c`, `tests/fuzz/verify_state_controls.py` | tests | fault injection, malformed input, negative controls | same files' state restore cases | role-match |
| `docs/native-state.md`, `docs/ownership-and-errors.md`, `docs/testing.md`; new `docs/native-save.md` if split | docs | contract/report | existing docs named in CONTEXT.md | role-match |
| `CMakeLists.txt`, `tools/verify_sdk.py`, `.github/workflows/ci.yml` | config/test integration | build/batch/CI | existing state test registration, suite, CI lane | exact |

The core API, codec, and host-writer module boundaries are not prescribed by context/research. If adding `src/mvs_save.c` or `tests/sdk/save_host.c`, keep the core module filesystem-free and the host implementation outside `src/`; callers should transfer bytes and receipt records across the public API. The named `save_*` paths are planning candidates, not existing files.

## Pattern Assignments

### Public API and core ownership: `glueyneo.h`, `sdk_private.h`, `instance.c`

**Analog:** `include/glueyneo/glueyneo.h:356–386`; `src/instance.c:102–123,181–192,1436–1443,1620–1625,2708–2813,4075–4175,4308–4329`.

**Public ABI pattern** (`glueyneo.h:365–386`): document exact record sizes, caller-buffer lifetime, overlap/alias rejection, output-on-failure behavior, and that calls neither execute guest nor do I/O. Follow the additive sized v1 entry-point style:

```c
GN_API gn_status gn_state_capture_v1(gn_instance *instance, void *buffer,
                                     size_t capacity, size_t *out_written,
                                     gn_state_detail_v1 *detail,
                                     size_t detail_size);
GN_API gn_status gn_state_restore_v1(gn_instance *instance, const void *bytes,
                                     size_t length,
                                     gn_state_detail_v1 *detail,
                                     size_t detail_size);
```

Use a separate save-specific reason type/record if needed; do not overload snapshot identity or change legacy signatures. `gn_state_compatibility_v1` currently sets `durable_save_id = 0u` (`instance.c:4310–4329`); add a nonzero semantic save ID only for implemented supported media, keeping snapshot, replay, public ABI, and durable IDs separate.

**State placement / mutation pattern:** `gn_image` owns `mvs_save_ram` and its size (`instance.c:120–123`); `gn_instance` is the per-instance wrapper (`181–192`). Keep SRAM in its existing backing, but put nonrewinding scope/load/restore/mutation/export lineage on `gn_instance`, outside snapshot image data. Instrument both unlocked paths: word write stores high and low bytes at `1436–1443`; byte write stores at `1620–1625`. Compare effective bytes before advancing mutation lineage; locked and same-value stores may remain clean, while A→B→A remains changed. This is a new rule, not behavior already implemented.

**Load/reset/restore seams:** MVS candidate memory is allocated and zeroed before final swap (`instance.c:2712–2739`); only after candidate initialization/identity succeeds does `gn_load_mvs_regions` replace `instance->image` and free the old image (`2810–2813`). Preserve this staged-failure property in checked replacement: resolve old host work, complete fallible candidate work, then change owner. `gn_reset` delegates to candidate initialization (`2834–2838`) and must retain SRAM and save ownership. Restore parses/stages first, then commits bounded memory copies (`4075–4096`) and returns success after the commit (`4172–4175`); advance restore branch/dirty state only on successful completion. Rejected restore must leave receipts eligible. Existing restore copies SRAM in place, which is the backing-address continuity precedent.

**Identity/hash:** Reuse the owned SHA-256 and domain-separated media identity approach (`instance.c:1800–1847`, especially `gn_mvs_media_identity`); `tests/sdk/test_sdk.c:721–765` is the known-answer-test analog. Encode fields explicitly; never hash a dumped struct. Existing MVS media identity is based on immutable media (`gn_mvs_media_identity`), while save-slot association remains distinct host policy.

### Save API/codec and ownership tests: `tests/sdk/test_save.c`, optional `src/mvs_save.c`

**Analogs:** `tests/sdk/test_state.c`; `tests/sdk/state_fixture.h:12–15,36–48,85–107`; `tests/fuzz/state_mutation.c:1134–1193`; `tests/fuzz/state_oom.c` (restore allocation sweeps).

The state fixture builds original MVS bytes from a tracked recipe, validates descriptor bounds, and captures independent observations. Reuse that pattern for saved-data tests, but add checks for API status/reason **and** continuation, SRAM bytes, backing pointer, and receipt eligibility after each failed baseline import/state restore/candidate replacement. Exercise write-after-export, A→B→A, repeated export, duplicate/reordered/foreign ACK, new branch after equal-byte restore, reset/watchdog, discard, scope renewal/exhaustion, and relevant OOM points. Add test-only counter seeding like existing state failpoints/counter hooks; never let test hooks alter guest writes.

Keep malformed size/version/identity/reserved/digest/alias cases bounded, following state mutation recipes. A rejection is meaningful only if the intended assertion (for example, dirty state or continuation) detects the negative control; reuse `tests/fuzz/verify_state_controls.py` conventions instead of treating process failure or timeout as success.

### Reference host transaction: candidate `tests/sdk/save_host.c`

**Analog:** no current file transaction writer. `tests/sdk/state_process.c:90–129` has bounded process test file helpers; `tests/sdk/test_state_exchange.py:551–620` has fresh process sequencing. Neither is an atomic durable commit implementation.

Implement the reference C host as a distinct layer that owns checked paths, slot/media association, the immutable exported byte buffer, and host outcome (`not committed`, `committed`, `outcome uncertain` plus failed stage). Borrow the existing host/test C style, but implement and test the D5 sequence independently: exclusive same-directory temporary, complete short-write/EINTR loop, tested file sync, checked close, atomic replacement, namespace sync, then ACK. Serialize disk operations per slot and resolve old work before branch/slot/scope/teardown barriers. Keep this code out of the native core; the core gets only versioned buffers/receipt records and never owns a path or file descriptor. No current analog establishes durability guarantees, so report actual Darwin execution evidence and leave other platforms/power-loss unclaimed.

### Fresh-process guest proof and fixture rights

**Analogs:** `tests/fixture/public_sound_guest.c:1–69`; `tests/fixture/test_public_sound_guest.c:60–110`; `tests/fixture/rights-manifest.json:59–90`; `tests/sdk/state_process.c`; `tests/sdk/test_state_exchange.py:551–620`.

Use original C guest-emitter conventions (explicit big-endian instruction emission) and the existing build-generated GNMV approach. Add/extend the rights manifest with source/assertion identities, MIT provenance, generator command, output size/hash, and no committed binary; update `ORACLE.md` to record source, rights, guest’s unlocked SRAM store/read behavior, the checked observable, and oracle limits. New media stays generated in the build tree. Keep the same immutable guest for at least two input-selected saved values, with asymmetric bytes, distinct offsets, and boundary coverage.

The process harness pattern creates a temp directory, runs an exporter, waits for it to terminate, then launches a different PID reader and verifies both bounds and a named observation (`test_state_exchange.py:551–620`). Adapt that into writer → ordered host commit → exit → fresh reader that loads media plus only the save envelope, then assert the guest-derived output **before** subsequent guest writes can mask an absent import. Add no-import and other-valid-value controls that fail this exact guest output assertion. Host byte equality alone is insufficient. For interruption tests, reuse child supervision/bounds from `test_state_exchange.py:370–470`, but use deterministic stage handshakes, not sleeps.

### Build, verification, CI, and docs

**Analogs:** `CMakeLists.txt:1045–1089`; `tools/verify_sdk.py:33–56,1245–1266`; `.github/workflows/ci.yml:140–143`.

Register Unity/API and C host cases as ordinary CTest entries with the existing `sdk-state`/focused labels, explicit timeouts, and bounded processor counts (see `sdk_state_process`). Add required save cases to the local verifier’s named state/save suite and validate the exact expected test set; the current state suite uses CTest labels and captures source identity/output. Reuse the Linux clang CI verification step and current matrix classification; do not add a runner framework or duplicate general SDK setup. Reuse `sdk-debug` preset; no preset change is implied. Update the native save, ownership/error, and testing contracts with the actual API boundaries, failure outcome vocabulary, private fixture policy, and platform evidence.

## Shared Patterns

- **Core ownership:** image owns guest SRAM; instance owns nonrewinding receipts. Reset is not ACK; successful restore creates a new branch; failed restore/import/replacement changes neither bytes nor receipt lineage.
- **Public transfer:** sized v1 ABI, caller-owned aligned buffers, exact bounds, overflow-safe alias checks, bounded numeric errors, no retained pointers, no guest execution or host I/O. Keep durable-save identity separate from snapshot/replay/public ABI identities.
- **Failure atomicity:** stage/validate/allocate before mutation or owner swap (`gn_load_mvs_regions`; native state restore). Mutate existing SRAM backing in place after full validation; no rollback of ownership from a failed operation.
- **Evidence and rights:** first-party generated fixtures remain build artifacts, rights/oracle ancestry is tracked, private media and outputs remain local, and negative controls fail at their intended observable assertion.
- **Host durability boundary:** one synchronous ordered writer per authoritative slot; distinguish file history from ACK state. After replacement, later sync/ACK failure is uncertain, not “old file preserved.”

## No Analog Found

| File/Boundary | Role | Data Flow | Reason |
|---|---|---|---|
| Durable-save envelope and receipt lineage | codec/service | bounded transform and acknowledgment | Existing `gn_state_*` is a different snapshot protocol; `durable_save_id` remains zero and there is no dirty/ACK state. |
| Reference host atomic commit/recovery | C host service | synchronous file-I/O | No tracked implementation performs exclusive temp + sync + replacement + namespace sync + ACK. Reuse only process supervision and test conventions, not durability claims. |
| MVS backup-RAM causal guest | fixture | guest write → persisted import → observable read | Existing public MVS fixture is sound-focused; it supplies layout/generator style but no SRAM persistence contract. |

## Metadata

**Analog search scope:** `include/glueyneo`, `src`, `tests/sdk`, `tests/fixture`, `tests/fuzz`, `docs`, root CMake/verifier, and current CI workflow.  
**Files scanned:** 15 analog/reference paths and relevant current call sites.  
**Pattern extraction date:** 2026-10-26.
