# Phase 08: ZIP and BIOS first play - Pattern Map

**Mapped:** 2026-10-30  
**Files analyzed:** 18 planned file/module assignments (including two new paths whose names remain open)  
**Analogs found:** 17 / 18; no tracked core-info `.info` file exists

This map uses only tracked source paths. The phase decisions keep ZIP parsing and normalization in a host-side C component, filesystem and frontend negotiation in libretro, and native machine admission behind the existing caller-owned region API. Exact names for the extracted host module and first-play guide are planning choices.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| New host MVS archive/media component (`.c`/`.h`, path TBD) | service / utility | request-response, transform | `tools/mvs/mvs_import.c` | exact algorithm; split boundary |
| `tools/mvs/mvs_import.c` | utility / CLI controller | file-I/O, request-response | `tools/mvs/mvs_import.c` | exact |
| `src/libretro/libretro_core.c` | controller / adapter | request-response, event-driven, file-I/O | `src/libretro/libretro_core.c` | exact role; new file/VFS path has no analog |
| `CMakeLists.txt` | config / build graph | batch | existing host and libretro target definitions | exact |
| `tests/mvs/test_mvs_qualification.py` | test | transform, file-I/O | existing synthetic ZIP contract suite | exact |
| `tests/mvs/test_mvs.c` | test | request-response | native replacement-retention checks | exact |
| `tests/libretro/callback_harness.c` | test | event-driven, request-response | callback contract harness | exact |
| `tests/libretro/test_frontend_registration.py` | test | request-response | current core registration checks | exact |
| `tools/mvs/qualify_local_boot.py` | utility / qualification runner | batch, event-driven | active-scene qualification route | exact |
| `tools/release_manifest.py` | utility / package builder | batch, file-I/O | source-bound SDK archive builder | role-match |
| `tests/consumers/check_package.py` | test / package consumer | batch, file-I/O | installed core and package closure checks | exact |
| `tests/consumers/test_release_consumer.py` | test | batch, file-I/O | tracked-source and release fixture checks | role-match |
| `README.md` | documentation | player workflow | current player-facing entry and linked-guide pattern | role-match |
| New first-play guide (path TBD) | documentation | player workflow | `docs/first-playable-build.md` | role-match only; existing guide is developer qualification |
| `docs/mvs-media.md` | documentation | request-response media contract | `docs/mvs-media.md` | exact |
| `docs/ownership-and-errors.md` | documentation | request-response error contract | `docs/ownership-and-errors.md` | exact |
| `docs/releasing.md` | documentation | batch delivery contract | `docs/releasing.md` | exact |
| `glueyneo_libretro.info` (new tracked source/generator to determine) | config / metadata | request-response | none in tracked tree | none |

`src/instance.c` and `include/glueyneo/glueyneo.h` are boundary references, not expected edits: the approved design preserves the native ABI and its candidate-copy behavior.

## Pattern Assignments

### New host MVS archive/media component and `tools/mvs/mvs_import.c`

**Analog:** `tools/mvs/mvs_import.c` (tracked; current combined parser, normalizer, and CLI)

**ZIP structure validation** (`tools/mvs/mvs_import.c`, lines 438-475, 485-517):

```c
static int parse_source_zip(const uint8_t *zip, size_t size, int bios_archive,
                            zip_entry entries[SOURCE_ENTRIES_MAX], size_t *entry_count) {
    if (zip == NULL || size < 22u) return IMPORT_MALFORMED;
    if (size > SOURCE_ZIP_MAX) return IMPORT_LIMIT;
    ...
    if (!zip_flags_valid(flags, method) || (method != 0u && method != 8u) ||
        get16(record + 34u) != 0u || compressed == UINT32_MAX || expanded == UINT32_MAX)
        { status = IMPORT_UNSUPPORTED; break; }
    if (expanded > 0x800000u || compressed > SOURCE_ZIP_MAX) { status = IMPORT_LIMIT; break; }
    ...
    for (size_t prior = 0u; prior < found; ++prior)
        if (strcmp(parsed[prior].name, entry->name) == 0) status = IMPORT_AMBIGUOUS;
    ...
    if (candidates != 1u) return candidates > 1u ? IMPORT_AMBIGUOUS : candidate_status;
```

**Raw DEFLATE and CRC** (`tools/mvs/mvs_import.c`, lines 520-535):

```c
z_stream stream; memset(&stream, 0, sizeof(stream));
if (inflateInit2(&stream, -MAX_WBITS) != Z_OK) return IMPORT_DECOMPRESS;
stream.next_in = (Bytef *)(zip + entry->data_offset); stream.avail_in = entry->compressed;
stream.next_out = output; stream.avail_out = entry->expanded;
const int rc = inflate(&stream, Z_FINISH);
const int valid = rc == Z_STREAM_END && stream.total_in == entry->compressed &&
                  stream.total_out == entry->expanded;
(void)inflateEnd(&stream);
if (!valid) return IMPORT_DECOMPRESS;
return (uint32_t)crc32(0L, output, (uInt)entry->expanded) == entry->crc
    ? IMPORT_OK : IMPORT_DECOMPRESS;
```

**Selected-media transform and cleanup** (`tools/mvs/mvs_import.c`, lines 612-635, 664-684):

```c
uint8_t *regions[SELECTED_ROLE_MAX + 1u] = {NULL};
uint8_t *temporary = (uint8_t *)malloc(0x800000u);
if (temporary == NULL) { status = IMPORT_MEMORY; goto selected_fail; }
/* Verify BIOS before game so the first error is useful and stable. */
for (size_t pass = 0u; pass < 2u; ++pass) {
    const size_t z = 1u - pass;
    ...
    status = source_expand(zip, &entries[i], temporary);
    if (status != IMPORT_OK) { free(temporary); goto selected_fail; }
    ...
selected_fail:
    free(bundle);
    return status;
```

Copy the structural bounds, per-call parsing state, zlib stream cleanup, exact consumption, CRC, fixed-size scratch, normalized-output ownership, and one-exit cleanup. Split pure buffer parsing/normalization from `read_bounded`, `write_atomic`, `status_message`, and `main` (lines 688-814) so the importer and libretro adapter call the same host API. Extend membership to validated aliases only after full byte identity; current `find_source` and selected-set checks are name-driven and do **not** meet the new alias/unique-normalized-image decision by themselves. Preserve the explicit refusal policy and add no archive dependency.

### `src/libretro/libretro_core.c`

**Analog:** `src/libretro/libretro_core.c` (tracked adapter lifecycle and content admission)

**Frontend metadata and current memory-only guard** (lines 513-520, 555-568):

```c
info->valid_extensions = "bin|gnmv";
info->need_fullpath = false;
info->block_extract = false;
...
if (instance != NULL || game == NULL || game->data == NULL ||
    environment_cb == NULL) return false;
const uint8_t *content = (const uint8_t *)game->data;
if (game->size >= 16u && memcmp(content, "GNMV", 4u) == 0) {
```

Keep the established format-to-native admission path and alter the initial handoff only after implementing both negotiated memory and fullpath cases. In fullpath mode, take bytes from the bounded host reader and ignore `data`/`size`; in memory mode, allow a null path. Register the whole-archive and per-extension content-info requests in `retro_set_environment` before advertising ZIP. `retro_set_environment` currently only stores the callback (lines 464-466); no VFS, directory lookup, or content-info override flow exists in this adapter yet.

**Fixed error/log fallback and teardown** (lines 322-324, 429-460):

```c
static void log_mvs_outcome(enum retro_log_level level, const char *message) {
    if (log_cb != NULL) log_cb(level, "%s\n", message);
}
static bool reject_mvs(const char *message) {
    log_mvs_outcome(RETRO_LOG_ERROR, message);
    return false;
}
...
if (instance != NULL) {
    (void)gn_unload(instance);
    gn_destroy(instance);
    instance = NULL;
}
```

Reuse fixed messages and a single cleanup path; add supported frontend notification with the existing logger as fallback. Keep messages independent of archive strings and local paths. The adapter is a singleton with process-global callbacks/state (lines 27-50), so any extracted parser state must be call-local and must not make a reentrancy claim based on module naming.

**BIOS candidate resolution:** no current adapter implementation is analogous. Add only the fixed system-directory `neogeo.zip` then real content-parent lookup, deduplicating the same location. An absent/unavailable system candidate may fall back; an existing unreadable or incompatible candidate must stop. The pinned header is available at `third_party/libretro/libretro.h`; do not copy semantics from an unpinned frontend or infer behavior from `.info` metadata.

### `CMakeLists.txt`

**Analog:** existing host zlib/importer and libretro targets (lines 32-42, 253-281, 831-856)

```cmake
add_library(glueyneo_mvs_zlib STATIC
  third_party/zlib/adler32.c
  third_party/zlib/crc32.c
  third_party/zlib/inflate.c
  third_party/zlib/inffast.c
  third_party/zlib/inftrees.c
  third_party/zlib/zutil.c
)
...
add_library(mvs_import_lib STATIC tools/mvs/mvs_import.c)
target_compile_definitions(mvs_import_lib PRIVATE MVS_IMPORT_NO_MAIN)
target_compile_features(mvs_import_lib PRIVATE c_std_17)
target_include_directories(mvs_import_lib PRIVATE third_party/zlib)
target_link_libraries(mvs_import_lib PRIVATE glueyneo_mvs_zlib)
```

Use the same target-based C17, warnings-as-errors, and sanitizer application for the extracted host library; link it to importer and libretro only. Keep `glueyneo_runtime_static` and the native runtime independent of zlib/filesystem. Extend the existing test targets and CTest registrations near lines 858-965 instead of adding a second test lane.

### Native admission, state, and save retention (reference only)

**Analog:** `src/instance.c` candidate validation/commit (lines 2777-2819, 2949-2968); `tests/mvs/test_mvs.c` replacement-retention regression (lines 6455-6470)

```c
static void gn_mvs_candidate_commit(gn_instance *instance, gn_image *candidate) {
    gn_image *previous = instance->image;
    candidate->save_owner = instance;
    instance->image = candidate;
    gn_mvs_save_load_committed(instance);
    gn_free_image(previous);
}
```

```c
/* A rejected replacement load leaves the live machine and its history unchanged. */
gn_mvs_manifest invalid_manifest = media.manifest;
invalid_manifest.region_count--;
assert(gn_load_mvs(subject, &invalid_manifest) == GN_STATUS_INVALID_MEDIA);
memset(audio_a, 0x5a, storage_frames * 2u * sizeof(int16_t));
memset(audio_b, 0x5a, storage_frames * 2u * sizeof(int16_t));
request = pcm_test_request(0u, pixels_a, pixel_bytes, audio_a, capacity);
assert(gn_mvs_advance_frame_v1(subject, &request, sizeof(request), &first,
                               sizeof(first)) == GN_STATUS_OK);
request = pcm_test_request(0u, pixels_b, pixel_bytes, audio_b, capacity);
assert(gn_mvs_advance_frame_v1(fresh, &request, sizeof(request), &second,
                               sizeof(second)) == GN_STATUS_OK);
pcm_test_same_execution(&first, &second);
assert(memcmp(audio_a, audio_b,
              storage_frames * 2u * sizeof(int16_t)) == 0);
```

Host normalization should provide validated caller-owned region descriptions to this unchanged API. The native candidate is copied and committed only after validation; preserve media/state/SRAM/receipt identities and use the existing native rejection test seam rather than teaching the native layer ZIP or filesystem behavior. `tests/libretro/state_safety.c` lines 425-520 is the closer pointer/SRAM regression for rejected state restores, not for content replacement.

### Parser and callback tests

**Analogs:** `tests/mvs/test_mvs_qualification.py`; `tests/libretro/callback_harness.c`; `tests/libretro/test_frontend_registration.py`

**Synthetic ZIP construction** (`tests/mvs/test_mvs_qualification.py`, lines 111-145):

```python
def make_split_archives(...):
    game, bios = io.BytesIO(), io.BytesIO()
    with zipfile.ZipFile(game, "w", compression=zipfile.ZIP_STORED,
                         allowZip64=False) as archive:
        for index, (name, size) in enumerate(GAME_MEMBERS.items()):
            ...
            payload = bytearray([0x11 + index]) * size
```

`test_selected_import_output_reaches_frontend_bundle_validator` (lines 510-535) writes only synthetic game/BIOS archives, invokes `mvs_importer --selected`, then checks normalized GNMV framing/version/roles. Extend this test owner for descriptor/alias/duplicate/CRC/identity/bounds and packaging-equivalence cases; keep test identities out of production tables. `CMakeLists.txt` lines 901-929 is the registration pattern for focused importer contract and mutation modes.

**Frontend callback seam** (`tests/libretro/callback_harness.c`, lines 89-98, 490-510):

```c
static bool environment_callback(unsigned command, void *data) {
    if (command == RETRO_ENVIRONMENT_GET_LOG_INTERFACE && data != NULL) {
        ((struct retro_log_callback *)data)->log = capture_log;
        return true;
    }
    if (command != RETRO_ENVIRONMENT_SET_PIXEL_FORMAT || data == NULL) return false;
    ...
}
```

The current helper loads an owned in-memory GNMV fixture. Extend the fake environment here to model negotiated overrides, system directory, VFS success/failure, notifications, and retry after failed load. The callback harness currently asserts `need_fullpath == false` and validates malformed then valid content (`callback_harness.c`, lines 1516-1535); revise its expectations with the new global-fullpath/extension-override contract.

If adding CTests to the required frontend lane, keep its exact command inventory in `tests/libretro/test_frontend_registration.py` (lines 27-47):

```python
EXPECTED_COMMANDS = {
    "libretro_callback": ("libretro_callback_test", "public-playable.bin"),
    ...
    "libretro_frontend_registration": (
        "test_frontend_registration.py", "--build-dir", "build/owned-debug",
        "--mode", "registration",
    ),
}
REQUIRED_CASES = frozenset(EXPECTED_COMMANDS)
```

### `tools/mvs/qualify_local_boot.py`

**Analog:** active-scene frontend route (`run_active_scene_frontend`, lines 6049-6099, 6162-6222)

```python
with tempfile.TemporaryDirectory(prefix="glueyneo-active-import-") as temporary:
    normalized = Path(temporary) / "selected.gnmv"
    selected = find_pairs(input_root)
    command = checked_importer_command(
        importer, identity=contract["code_identity"]["importer"])
    if (len(selected) != 1 or command is None or
            [_file_identity(path) for path in selected[0]] != contract["media_identity"]):
        raise ValueError("identity")
    imported = subprocess.run(
        [command, "--selected", *map(str, selected[0]), str(normalized)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        timeout=IMPORT_TIMEOUT_SECONDS, check=False)
    if imported.returncode != 0 or not _selected_v3_bundle_has_zoom_role(normalized, smoke):
        raise ValueError("import")
```

Keep this bounded active-scene oracle and its causal action/control comparisons. Bind the new ZIP and BIOS route, normalized-media equivalence, core/frontend/configuration, and audio evidence into this route; do not substitute the separate simple load smoke. Existing command validation and private report handling are not permission to include local identities or captures in tracked files.

### Release, package, and documentation consumers

**Analogs:** `tools/release_manifest.py`; `tests/consumers/check_package.py`; `tests/consumers/test_release_consumer.py`; `docs/releasing.md`; `README.md`; existing media/error guides.

Current release asset inventory is explicit (`tools/release_manifest.py`, lines 238-257):

```python
names = sorted((f"glueyneo-source-{version}.tar.gz",
                f"glueyneo-sdk-{version}-linux-x86_64.tar.gz",
                f"glueyneo-sdk-{version}-macos-arm64.tar.gz",
                f"glueyneo-sdk-{version}-windows-x86_64.tar.gz"))
...
manifest = {"schema_version": 1, "tag": f"v{version}",
            "source_commit": resolved, "version": version, "assets": assets}
```

`build_archives` builds both SDK variants from the exact source commit, copies README/docs/notices, and hashes each packaged member into `artifact-manifest.json` (`tools/release_manifest.py`, lines 301-405). Extend that inventory/build/staging path for the player bundle and matching metadata; do not introduce a parallel release lane. `docs/releasing.md` lines 19-33 and 47-67 describes the current source/SDK artifacts and their existing consumer checks.

**Installed core and docs checks** (`tests/consumers/check_package.py`, lines 412-424, 1033-1056, 1128-1175):

```python
cores = [path for path in prefix.rglob("glueyneo_libretro.*")
         if path.is_file() and path.suffix in {".dylib", ".so", ".dll"}]
if len(cores) != 1:
    raise CheckError(f"Expected one installed Libretro core; found {cores}", code="missing-core")
own_name = cores[0].name
needed = [name for name in core_dependencies(cores[0])
          if "glueyneo" in Path(name).name.lower() and Path(name).name != own_name]
if needed:
    raise CheckError(f"Installed Libretro core depends on package libraries: {needed}",
                     code="core-not-self-contained")
```

Reuse exact staged-member and self-contained-core checks; add player archive closure for core, matching `.info`, guide, notices, and source/artifact identity. The release consumer tests copy only Git-tracked release inputs (`tests/consumers/test_release_consumer.py`, lines 29-56), a useful source-inventory test pattern.

`README.md` lines 14-20 routes first-run readers to one focused guide and gives detailed commands/contracts their owning documents. `docs/mvs-media.md` lines 66-76 records the native region/bundle boundary and candidate retention; `docs/ownership-and-errors.md` lines 142-173 sets stable, generic CLI error classes/actions; `docs/first-playable-build.md` lines 5-23 shows a bounded qualification procedure, but is a developer build guide rather than the requested player guide. Follow these ownership/link patterns and replace stale player-facing scope rather than adding competing current contracts.

## Shared Patterns

### Host/core boundary

**Sources:** `CMakeLists.txt:32-42,253-281,831-856`; `src/instance.c:2777-2819,2949-2968`; `include/glueyneo/glueyneo.h`

Only the adapter and new host component read paths or ZIP bytes. Pass exact region spans through the current native C API; it validates and copies them into a candidate. Keep runtime time, state, SRAM and public ABI independent of archive storage and frontend filesystems.

### Stable, sanitized errors and cleanup

**Sources:** `tools/mvs/mvs_import.c:23-31,688-725`; `src/libretro/libretro_core.c:322-324,423-460`; `docs/ownership-and-errors.md:140-173`

Preserve numeric CLI exit values, append new error classes, return fixed player messages, and clean all temporary buffers on every failure. The adapter has logging fallback but no current frontend notification; add it through the pinned libretro interface without exposing paths, payload text, or local content identity.

### Public synthetic evidence and private scene evidence

**Sources:** `tests/mvs/test_mvs_qualification.py:111-145,510-535`; `tools/mvs/qualify_local_boot.py:6049-6222`; `docs/first-playable-build.md:19-23`

Use generated fixtures to test parser/callback boundaries. Keep the existing finite local MSX scene runner as the actual ZIP-path behavior oracle, with private inputs and detailed identities in ignored local output only. A parser pass, metadata check, or GNMV reference does not establish PLAY-01.

### Package and documentation closure

**Sources:** `tools/release_manifest.py:238-257,301-405`; `tests/consumers/check_package.py:412-424,1059-1120`; `tests/consumers/test_release_consumer.py:29-56`

Extend the exact source-bound artifact inventory, staged file manifest, and consumers together. Keep core, metadata, notices, first-play guide, and artifact/source relationship coherent; package documentation remains checked against the actual staged tree.

## No Analog Found

| File / behavior | Role | Data Flow | Reason |
|---|---|---|---|
| `glueyneo_libretro.info` | config / metadata | request-response | No tracked `.info` source or generator exists in the repository. |
| Libretro fullpath/override negotiation, VFS reads, system/content-parent BIOS resolution, and player notifications | adapter | file-I/O, request-response | `src/libretro/libretro_core.c` currently has memory loading, callback storage, and log fallback only; no implementation of these APIs was found in `src/` or `tests/`. Use the pinned local header and new focused callback cases. |
| Player archive | package artifact | batch | Existing release archives are source plus platform SDKs; no existing player-specific archive is a direct package analog. Extend the current release manifest and consumers if the staged tree closes coherently. |

## Metadata

**Analog search scope:** `src/`, `include/`, `tools/mvs/`, `tests/mvs/`, `tests/libretro/`, `tests/consumers/`, `docs/`, `CMakeLists.txt`, and release workflow inputs.  
**Tracked-source gate:** all named source analogs were checked with `git ls-files -- <path>`; no ignored install/runtime mirror paths are used.  
**Pattern extraction date:** 2026-10-30
