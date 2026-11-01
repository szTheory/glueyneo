# Phase 09: Last Blade 2 and Safe Progress — Pattern Map

**Mapped:** 2026-11-01  
**Files analyzed:** 22 candidate paths  
**Tracked analogs found:** 22 / 22

## Scope extracted

The phase adds the selected LB2 ZIP as a second, explicit MVS profile; preserves MSX/GNFX/GNMV and existing public compatibility identities; proves one bounded P1 match with representative callback PCM; and exercises RetroArch state continuation with an independent witness. Existing MVS/Libretro seams are explicitly MSX-shaped. RESEARCH.md recommends extending those seams in place and adding no general title catalogue or dependency.

The exact files to modify were not frozen by CONTEXT.md/RESEARCH.md. The list below is the smallest likely set inferred from the described changes and existing test/documentation ownership. No new production module is required by the research. Any route or receipt extensions should remain in the existing local qualification harness unless planning identifies a concrete reason to add a file.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| include/glueyneo/glueyneo.h | model / public contract | transform, request-response | same header, current MVS contract | role-match; MSX only |
| src/host/mvs_archive.h | service interface | file-I/O, transform | same header, archive result/status API | role-match |
| src/host/mvs_archive.c | service / importer | file-I/O, transform | same parser, selected-source normalizer | role-match; MSX manifest only |
| tools/mvs/mvs_import.c | CLI utility | file-I/O, request-response | same selected importer entry points | exact role/flow |
| src/instance.c | native model / loader / state service | request-response, event-driven | same candidate loader and MVS state codec | role-match; MSX only |
| src/mvs/mvs_bus.c | native bus and sound service | event-driven, transform | same MVS cartridge map and YM2610 callbacks | role-match |
| src/libretro/libretro_core.c | frontend adapter | request-response, streaming | same ZIP/BIOS admission, frame/audio callbacks, state wrapper | role-match |
| CMakeLists.txt | build/test config | batch | existing MVS and Libretro CTest registration | exact role |
| tests/mvs/test_mvs.c | native contract test | request-response, event-driven | same generated MVS fixture, failure atomicity and board tests | role-match |
| tests/mvs/test_mvs_qualification.py | importer/integration test | file-I/O, transform | synthetic ZIP fixture and importer mutation tests | role-match |
| tests/libretro/state_safety.c | frontend/native state test | request-response, streaming | adapter rejection and independent native witness | role-match |
| tests/sdk/test_state_exchange.py | process test | file-I/O, batch | fresh native exporter/importer process comparison | partial; not RetroArch |
| tests/libretro/retroarch_smoke.py | frontend qualification harness | streaming, request-response, file-I/O | actual ZIP route and live state save/load | partial; state route is one RetroArch process |
| tools/mvs/frontend_replay.py | evidence utility | transform, batch, streaming | bounded callback replay and receipt validation | role-match; native child, not RetroArch |
| tests/libretro/test_frontend_replay.py | evidence test | transform, streaming | replay receipt and exact callback-byte tests | role-match |
| tools/mvs/qualify_local_state.py | private qualification utility | file-I/O, batch | ignored private media/state schedule and report workflow | role-match; current scene is title-specific |
| docs/mvs-media.md | contract documentation | file-I/O, transform | current MVS profile, GNMV, parser/resource contract | role-match; MSX only |
| docs/audio-contract.md | contract documentation | streaming | native PCM and frontend callback limits | role-match |
| docs/native-state.md | contract documentation | request-response | MVS GNST identity, sections, and atomic restore | role-match; MSX only |
| docs/frontend-continuation.md | contract documentation | request-response, streaming | RetroArch state and SRAM policy contract | role-match; measured route differs |
| docs/state-inventory.md | state model documentation | transform | guest/host/rebuild inventory | role-match |
| docs/evidence-schema.md | evidence/privacy documentation | batch | bounded identities, outcome vocabulary, public privacy boundary | partial; SDK evidence schema, not the new private receipt |

## Pattern Assignments

### include/glueyneo/glueyneo.h (model / public contract)

**Analog:** include/glueyneo/glueyneo.h

The public header assigns stable profile, manifest, role and resource values. Preserve existing MSX values and role ordinals. Add only an explicit additive LB2 contract; do not widen an MSX constant or silently repurpose a public format/profile identity.

**Current profile and extent pattern** (lines 27–58):

~~~c
#define GN_MVS_MANIFEST_VERSION_LEGACY UINT32_C(1)
#define GN_MVS_MANIFEST_VERSION UINT32_C(2)
#define GN_MVS_MANIFEST_VERSION_ZOOM UINT32_C(3)
#define GN_MVS_PROFILE_MSX UINT32_C(0x4d53584d)
#define GN_MVS_LEGACY_REGIONS 6u
#define GN_MVS_MAX_REGIONS 7u
#define GN_MVS_V3_MAX_REGIONS 8u
#define GN_MVS_MAX_REGION_BYTES ((size_t)48u * 1024u * 1024u)
#define GN_MVS_MAX_MEDIA_BYTES ((size_t)64u * 1024u * 1024u)
#define GN_MVS_SAMPLES_BYTES ((size_t)0xa00000u)
#define GN_MVS_SPRITES_BYTES ((size_t)0x3000000u)
~~~

**Stable role numbering and caller-owned region shape** (lines 237–259):

~~~c
typedef enum {
    GN_MVS_REGION_BIOS = 1,
    GN_MVS_REGION_PROGRAM,
    GN_MVS_REGION_FIXED,
    GN_MVS_REGION_AUDIO_PROGRAM,
    GN_MVS_REGION_SAMPLES,
    GN_MVS_REGION_SPRITES,
    GN_MVS_REGION_AUDIO_BIOS,
    GN_MVS_REGION_Y_ZOOM
} gn_mvs_region_role;

typedef struct {
    gn_mvs_region_role role;
    const uint8_t *source;
    size_t source_size;
    size_t mapped_size;
    gn_mvs_layout layout;
} gn_mvs_region;
~~~

The reference LB2 layout uses the existing role vocabulary. Keep descriptor order/role identity independent of ZIP member names; represent larger sample/media extents by checked profile-specific limits while retaining the current MSX contract.

### src/host/mvs_archive.h and src/host/mvs_archive.c (host importer, file-I/O and transform)

**Analogs:** src/host/mvs_archive.h, src/host/mvs_archive.c

Keep ZIP parsing and decompression host-side. The result owns its normalized bytes until disposed, and the error enum distinguishes malformed, bounded-limit, ambiguity, unsupported profile/set, BIOS, and output failures. Extend the selected profile/mode explicitly; do not infer title from basename, ZIP order, or role names alone.

**Result ownership and error vocabulary** (mvs_archive.h, lines 8–23 and 37–55):

~~~c
typedef enum {
    GN_MVS_ARCHIVE_OK = 0,
    GN_MVS_ARCHIVE_MALFORMED = 1,
    GN_MVS_ARCHIVE_UNSUPPORTED = 2,
    GN_MVS_ARCHIVE_LIMIT = 3,
    GN_MVS_ARCHIVE_PROFILE = 4,
    GN_MVS_ARCHIVE_DECOMPRESS = 5,
    GN_MVS_ARCHIVE_MEMORY = 6,
    GN_MVS_ARCHIVE_AMBIGUOUS = 7,
    GN_MVS_ARCHIVE_MISSING_INPUT = 8,
    GN_MVS_ARCHIVE_UNSUPPORTED_SET = 9,
    GN_MVS_ARCHIVE_BIOS_MISSING = 10,
    GN_MVS_ARCHIVE_BIOS_INCOMPATIBLE = 11,
    GN_MVS_ARCHIVE_OUTPUT = 12,
    GN_MVS_ARCHIVE_ZOOM_INCOMPATIBLE = 13
} gn_mvs_archive_status;

/* Host-only buffer API. A successful result owns bytes until disposed. */
gn_mvs_archive_result gn_mvs_archive_normalize(const gn_mvs_archive_input *input);
void gn_mvs_archive_result_dispose(gn_mvs_archive_result *result);
~~~

The enum is already a distinct stable error surface. Add an error only if existing categories cannot represent the required rejection; keep stable non-sensitive messages.

**Current finite parser caps** (mvs_archive.c, lines 36–50):

~~~c
#define SOURCE_ENTRIES_MAX 64u
#define SOURCE_ZIP_MAX (96u * 1024u * 1024u)
#define ZIP_INPUT_MAX (64u * 1024u * 1024u)
#define REGION_MAX (48u * 1024u * 1024u)
#define OUTPUT_MAX (64u * 1024u * 1024u + 16u + SELECTED_ROLE_MAX * 12u)
~~~

The selected normalizer checks input sums before parsing/allocating (mvs_archive.c:878–920). Retain finite per-archive and combined input, entry, member expansion, candidate-comparison, normalized-output and scratch bounds. RESEARCH.md’s 134 MiB expanded-union and 1,920-comparison figures are assumptions to validate in implementation; they are not current limits or measured process RSS.

**Candidate identity and ambiguity pattern** (mvs_archive.c, lines 986–1053):

~~~c
for (size_t candidate = 0u; candidate < candidate_count; ++candidate) {
    if ((candidate_mask & (UINT64_C(1) << candidate)) == 0u) continue;
    const source_member *candidate_member = z == 0u
        ? &selected_sources[candidate] : bios_source_at(candidate);
    if (entries[i].expanded != candidate_member->size) continue;
    if (entries[i].crc != candidate_member->crc ||
        strcmp(digest, candidate_member->sha1) != 0) continue;
    matched[matched_count++] = candidate;
}
if (matched_count == 0u) continue;
/* Distinct geometry or conflicting bytes fail as ambiguous. */
if (!source_geometry_equal(member, candidate_member)) {
    status = IMPORT_AMBIGUOUS;
    goto selected_fail;
}
~~~

Use size/CRC as filters only; a pinned content digest decides identity. Accumulate role matches, reject conflicting role aliases and multiple complete target images, and commit output only after every required role is seen. The current implementation has fixed MSX tables/arrays and writes profile 0x4d53584d at mvs_archive.c:949–955; those values are not reusable for LB2.

### tools/mvs/mvs_import.c (CLI utility, file-I/O)

**Analog:** tools/mvs/mvs_import.c

The memory wrapper transfers the normalizer’s owned result to the caller only after success, nulling the result before disposal (lines 60–78). The selected CLI branch reads bounded inputs, frees source buffers after normalization, and writes output through the atomic writer (lines 144–158). Preserve that ownership transfer and no-partial-output behavior for LB2.

~~~c
const gn_mvs_archive_input input = {
    GN_MVS_ARCHIVE_SELECTED, game_zip, game_size, bios_zip, bios_size
};
gn_mvs_archive_result result = gn_mvs_archive_normalize(&input);
const int status = result.status;
if (status == IMPORT_OK) {
    *out_bundle = result.bytes;
    *out_size = result.size;
    result.bytes = NULL;
    result.size = 0u;
}
gn_mvs_archive_result_dispose(&result);
~~~

### src/instance.c (native profile, bus, identity and state)

**Analog:** src/instance.c

All media must validate into a candidate image before replacing a live image. The current validation checks exact profile/version, region roles, explicit sizes, aggregate limits, layouts and duplicate roles (lines 2777–2843). The candidate owns copies and initializes CPU/sound before returning a complete candidate (lines 2845–2946).

**Profile rejection and checked role bounds** (lines 2781–2824):

~~~c
if ((!is_v3 && version != GN_MVS_MANIFEST_VERSION &&
     version != GN_MVS_MANIFEST_VERSION_LEGACY) ||
    profile != GN_MVS_PROFILE_MSX) {
    return GN_STATUS_UNSUPPORTED_PROFILE;
}
...
if (region->source_size != expected_sizes[(unsigned)region->role - 1u] ||
    region->source_size > GN_MVS_MAX_REGION_BYTES ||
    region->source_size > GN_MVS_MAX_MEDIA_BYTES - total ||
    ...) {
    return GN_STATUS_INVALID_MEDIA;
}
~~~

**Candidate construction and commit ordering** (lines 2922–2956):

~~~c
const owned_cpu_bus bus = {candidate, gn_read16, gn_write16, gn_write8, gn_read8};
...
gn_mvs_media_identity(candidate, candidate->mvs_media_identity);
candidate->mvs_media_identity_valid = 1u;
*out_candidate = candidate;
return GN_STATUS_OK;

static void gn_mvs_candidate_commit(gn_instance *instance,
                                   gn_image *candidate) {
    gn_image *previous = instance->image;
    candidate->save_owner = instance;
    instance->image = candidate;
    gn_mvs_save_load_committed(instance);
    gn_free_image(previous);
}
~~~

Keep all allocations, CPU/YM initialization, role copies, identity and capacity computation inside candidate construction. On any failure free the candidate and leave the prior image, save owner, and state intact. No filesystem or frontend dependency belongs here.

**Profile/media state identity and atomic restore** (lines 1907–1930 and 4080–4088):

~~~c
gn_sha256_update(&sha, domain, sizeof(domain) - 1u);
gn_sha256_u32(&sha, GN_MVS_PROFILE_MSX);
gn_sha256_u32(&sha, UINT32_C(2)); /* MVS native-state configuration v1. */
...
if (gn_read32_be(input + 24u) != GN_MVS_PROFILE_MSX)
    return gn_state_fail(detail, GN_STATE_REASON_PROFILE_IDENTITY, ...);
if (gn_read32_be(input + 28u) != GN_STATE_MVS_CONFIGURATION_V1)
    return gn_state_fail(detail, GN_STATE_REASON_CONFIGURATION_IDENTITY, ...);
if (memcmp(input + 32u, image->mvs_media_identity, 32u) != 0)
    return gn_state_fail(detail, GN_STATE_REASON_MEDIA_IDENTITY, ...);
~~~

Keep title/board profile, normalized media, state configuration, replay, durable-save and public ABI identities separate. Preserve old MSX bytes/configuration IDs. Validate LB2 compatibility before mutation and stage nested CPU/Z80/YM state. The current restore pattern completes parsing, validation, allocations and callback rebind before applying CPU/memory (instance.c:4167–4259).

### src/mvs/mvs_bus.c (native bus and sound, event-driven)

**Analog:** src/mvs/mvs_bus.c

The cartridge bus accepts explicit owned regions, work/save RAM extents, bank and address; it checks address windows before dereferencing and returns a fault when no mapped handler owns the address (lines 148–189). Keep the bank page formula and invalid-page fallback bounded by the loaded program size. Add profile-specific behavior at the native map boundary; do not import host archive logic.

**Banked P2 window** (lines 144–188):

~~~c
#define GN_MVS_P2_WINDOW_START UINT32_C(0x200000)
#define GN_MVS_P2_WINDOW_END UINT32_C(0x2fffff)
#define GN_MVS_PROGRAM_BANK_BYTES UINT64_C(0x100000)
...
const uint64_t offset =
    ((uint64_t)program_bank + UINT64_C(1)) * GN_MVS_PROGRAM_BANK_BYTES +
    ((uint64_t)address - GN_MVS_P2_WINDOW_START);
if (offset < program->size) {
    *value = program->bytes[(size_t)offset];
    return 1;
}
~~~

The bank write is in instance.c:1403–1425 and masks to three bits, falling back to bank zero when the selected base exceeds program extent. Current MSLUGX special protection dispatch is unconditional for its address window (instance.c:1090–1093, 1165–1178); gate it by profile/board while retaining its MSX behavior. The LB2 map/protection comparison is pinned emulator evidence, not silicon truth.

**YM2610 creation and state rebind** (mvs_bus.c, lines 589–613 and 616–650):

~~~c
const ym2610_candidate_callbacks callbacks = {
    gn_mvs_sound_sample_read, NULL, gn_mvs_sound_ym_irq,
    (uint32_t)GN_MVS_SAMPLES_BYTES, (uint32_t)GN_MVS_SAMPLES_BYTES, 0u
};
const ym2610_candidate_status ym_status = ym2610_candidate_create(
    &callbacks, sound, &sound->ym);
~~~

Apply the selected profile’s sample extent in both sound creation and restore-time rebind; the current MSX constant is used in both locations. Bound callback reads by the owned samples role size, not only the callback range. Keep YMFM and its per-instance callback/state ownership; this phase does not justify another chip or a global sample buffer.

### src/libretro/libretro_core.c (adapter, request-response and streaming)

**Analog:** src/libretro/libretro_core.c

The adapter owns only frontend negotiation and buffers. load_content_buffer checks GNMV version/profile/count before constructing native manifests (lines 912–935); raw ZIP loading calls the host normalizer and disposes ZIP buffers before native admission (lines 1166–1185). Add LB2 profile admission without weakening old MSX/GNFX/GNMV contracts.

**Frame input, guest step, video and PCM callback** (lines 1269–1379):

~~~c
input_poll_cb();
...
const gn_mvs_frame_request_v1 request = {
    GN_MVS_FRAME_REQUEST_V1_VERSION, input_mask, GN_PIXEL_XRGB8888,
    GN_FRAME_WIDTH, GN_FRAME_HEIGHT, GN_FRAME_PITCH,
    (uint8_t *)pixels, sizeof(pixels), mvs_audio_samples,
    mvs_audio_capacity_frames
};
const gn_status frame_status = gn_mvs_advance_frame_v1(
    instance, &request, sizeof(request), &result, sizeof(result));
...
video_cb(pixels, GN_FRAME_WIDTH, GN_FRAME_HEIGHT, GN_FRAME_PITCH);
if (audio_batch_cb != NULL) {
    const size_t reported = audio_batch_cb(
        mvs_audio_samples, result.audio_frames_delivered);
}
~~~

Keep input transitions keyed to completed guest frames and release controls explicitly. Core PCM callback submission proves generated/submitted PCM only; follow docs/audio-contract.md lines 170–196 and compare an action route with a matched action-free route. Do not claim device playback.

**State transport size checks** (lines 1451–1477):

~~~c
size_t retro_serialize_size(void) {
    return instance != NULL && instance_is_mvs ? mvs_state_capacity : 0u;
}
bool retro_unserialize(const void *data, size_t len) {
    const size_t capacity = retro_serialize_size();
    if (capacity == 0u || data == NULL || len != capacity) return false;
    return gn_state_restore_v1(instance, data, len, NULL, 0u) == GN_STATUS_OK;
}
~~~

Keep frontend transport exact-size and delegate compatibility/atomicity to native restore. This wrapper is not the state format owner.

### tests/mvs/test_mvs.c and tests/mvs/test_mvs_qualification.py (native and importer regressions)

**Analogs:** tests/mvs/test_mvs.c, tests/mvs/test_mvs_qualification.py

Generate public synthetic members and profile manifests rather than adding private ROM/BIOS fixtures. make_split_archives constructs deterministic ZIP members and allows controlled omission, size, duplicate, wrong-member, and malformed cases (test_mvs_qualification.py:832–920); repackage_zip covers opaque renames, member order, and compression. The renamed-member case reverses ZIP order and changes compression while binding synthetic identity metadata (lines 4100–4113). Extend that matrix for LB2 exact digest transforms, competing complete images, role collisions, checked cap boundaries, candidate allocation failure, and old-format regressions.

A rejected native replacement must preserve the current machine and save owner. Existing MVS regression pattern (test_mvs.c, lines 6789–6851):

~~~c
/* A rejected replacement load leaves the live machine and its history
 * unchanged, including its SRAM owner and an unacknowledged save receipt. */
assert(gn_load_mvs(subject, &invalid_manifest) == GN_STATUS_INVALID_MEDIA);
assert(subject_save_ram_after == subject_save_ram &&
       subject_save_ram_size_after == subject_save_ram_size &&
       memcmp(subject_save_ram_after, save_sram_before,
              subject_save_ram_size) == 0);
~~~

Current cartridge board tests call both the bank guest and MSLUGX protection guest (test_mvs.c:7124–7128). Preserve MSX checks and add LB2-specific bank fallback/profile protection assertions rather than replacing old expectations.

**Importer tests use synthetic input and reject with no output** (test_mvs_qualification.py, lines 4227–4259 and 8710–8751):

~~~python
def test_selected_candidate_requires_digest_after_size_and_crc_match(self):
    ...
    self.assertEqual(checked.returncode, IMPORT_EXIT["bios_missing"])
    self.assertFalse(output_path.exists())
~~~

Use synthetic ZIPs with pinned identity metadata and mutations; never store commercial payload bytes, BIOS, captures, or private-derived output in tracked fixtures.

### tests/libretro/state_safety.c and tests/sdk/test_state_exchange.py (restore safety and process witness)

**Analogs:** tests/libretro/state_safety.c, tests/sdk/test_state_exchange.py

The adapter test captures a valid state against an independent native witness, mutates a nested YM state, confirms retro_unserialize rejects, then compares SRAM pointer/content and future guest/video/PCM/time with the witness (state_safety.c:473–548). Keep the mismatch test before/after no-mutation assertions.

The SDK exchange harness shows how to require exporter termination before a distinct importer process, independently loaded media identity, bounded payloads, and exact future observation bytes (test_state_exchange.py:551–620). Its local mode additionally compares raw video, PCM and guest time across fresh native processes (lines 811–908). Reuse this process identity/witness discipline, but actual RetroArch state transport requires a separate frontend-process route.

### tests/libretro/retroarch_smoke.py, tools/mvs/frontend_replay.py, and tests/libretro/test_frontend_replay.py (actual frontend and observers)

**Analogs:** tests/libretro/retroarch_smoke.py, tools/mvs/frontend_replay.py, tests/libretro/test_frontend_replay.py

prepare_zip_frontend_inputs validates explicit bounded ZIP paths, copies only the selected BIOS to a fresh isolated system directory, and rechecks its digest (retroarch_smoke.py:5211–5237). Preserve ordinary Load Content of the untouched game ZIP and an isolated BIOS path. The existing state route saves and loads within the same owned RetroArch process (lines 8683–8708); it is not proof of D9-03's fresh-process route.

The frontend harness binds core/content/frontend/config/schedule identities and stores private continuation data in a mode-0700 workspace (retroarch_smoke.py:8579–8648). Its state capture records RASTATE and GNST, then aligns only post-restore frames and asks an independent native witness to compare outputs (lines 8683–8738). A new LB2 flow must explicitly exit and relaunch RetroArch between capture and restore, preserve the bounded configuration/content identity, and compare guest, video, audio callback and emulated-time suffix against an independent run.

frontend_replay.py binds receipts to core, bundle, configuration and collector/evaluator identities (lines 58–97, 188–247). It replays bounded input in an isolated child and checks exact audio callback bytes/frame counts (lines 359–419, 738–769). It is a callback/native replay aid, not a substitute for the actual RetroArch process route. test_frontend_replay.py:367–408 is the test analog for exact PCM at frame boundaries, invalid audio, and bounded child failures.

### tools/mvs/qualify_local_state.py (private evidence utility)

**Analog:** tools/mvs/qualify_local_state.py

The utility requires an ignored non-symlink output directory (lines 169–185), validates an explicit ignored scene contract and exact local media pair identity (lines 198–231), and derives a bounded input schedule from an approved contract (234–268). It records private identities in local ignored evidence while printing only stable outcomes (271–358). Reuse its privacy and fail-closed patterns if extending local LB2 evidence. Its current scene, sound contract, media selection, and schedule are title-specific; do not inherit those values for LB2.

~~~python
require_ignored_directory(private_root)
...
report.update({
    "outcome": "pass",
    "configuration_sha256_private": config_digest,
    "media_identity_private": [
        {"size": item["size"], "sha256": item["sha256"]}
        for item in scene["media_identity"]
    ],
    "schedule_identity_private": schedule_identity,
})
~~~

### CMakeLists.txt (test registration)

**Analog:** CMakeLists.txt

MVS CTest suites are split by contract area and invoke the production importer or bounded Python harness (lines 974–1069); the frontend observer/replay suites are separately registered (1885–1900). Keep the new importer/profile/state/route checks narrow and named, link the production C17 target where possible, and retain independent MSX/GNFX/GNMV regressions. Do not change tests or run them during planning.

~~~cmake
add_test(NAME mvs_media_contract COMMAND mvs_test --media-contract)
add_test(NAME mvs_import_contract
  COMMAND ${Python3_EXECUTABLE}
          ${CMAKE_CURRENT_SOURCE_DIR}/tests/mvs/test_mvs_qualification.py
          --importer $<TARGET_FILE:mvs_importer>
          --failure-driver $<TARGET_FILE:mvs_failure_driver> --mode positive)
add_test(NAME mvs_import_mutation
  COMMAND ${Python3_EXECUTABLE}
          ${CMAKE_CURRENT_SOURCE_DIR}/tests/mvs/test_mvs_qualification.py
          --importer $<TARGET_FILE:mvs_importer> --mode mutation)
~~~

### Documentation analogs

These contracts are likely update sites if the implementation changes their owned behavior. Keep one current contract per subject and do not promote Phase 08’s incomplete result or any private output to general support.

- **docs/mvs-media.md** — current host/native split, profile table, ownership, and memory accounting (lines 9–48, 50–99, 201–245). Extend with a distinct LB2 profile and limits; retain the existing MSX table and old loader behavior.
- **docs/audio-contract.md** — frontend batch callback acceptance and its distinction from device playback (lines 170–196). Preserve raw callback claim limits; LB2 thresholds belong to the phase-specific evidence contract after authorized execution.
- **docs/native-state.md** — MSX GNST profile/config/media digest and staged atomic restore (lines 98–143). Add LB2 identity without reinterpreting old IDs or calling continuation a durable save.
- **docs/frontend-continuation.md** — separate formats, two SRAM policies, autosave disabled during state operations, and raw callback comparison limits (lines 33–46, 90–123, 160–167). Keep both policy outcomes separate.
- **docs/state-inventory.md** — identity and role-owned memory versus guest state and host-owned pointers (lines 39–52, 55–72). Add any LB2 guest-affecting field to the inventory only if implementation introduces one.
- **docs/evidence-schema.md** — public records exclude usernames, private paths/media/corpus hashes and raw logs; outcomes preserve fail/skipped/unsupported/unknown (lines 11–35, 97–102). Use this as the privacy model, but keep private-derived LB2 receipts in ignored local storage rather than extending the public SDK receipt with private identities.

## Shared Patterns

### Profile bounds and compatibility
- Preserve the MSX constants, manifest v1/v2 meanings, region ordinals, GNMV/GNFX and state/save/ABI identity domains.
- Use a distinct profile/config/media identity and checked per-profile extents; avoid a global cap increase that also changes MSX.
- Keep all core state per instance. A context pointer alone does not demonstrate isolation.

### Candidate atomicity and validation
- Host normalization accepts only pinned member identity and exactly one complete target. Reject ambiguity and finite-limit overflow with stable status.
- Native load builds and validates a complete candidate before swapping instance->image.
- State restore validates profile/config/media and every nested section, stages allocations/callbacks, then applies in one bounded no-failure commit path. Rejection preserves live guest, SRAM ownership, identity and prior state.

### Deterministic bus/audio/frontend boundary
- Native core owns deterministic guest cycles, per-instance bank/protection/audio state, and caller-owned buffers. It does not open ZIP/BIOS/files, call RetroArch, use host pacing as guest time, or access an audio device.
- Keep LB2’s 16 MiB sample role bounded through both YM2610 callback creation and state restore rebind.
- The frontend submits one completed guest frame of video and PCM through Libretro callbacks. Callback PCM is not physical-audio evidence.

### Private media and evidence
- Use generated synthetic fixtures in public tests. Verify commercial content only in the authorized local execution workflow.
- Keep ROM/BIOS bytes, exact private media identities, state payloads, saves, captures, and private-derived PCM/receipts outside Git/public CI. Public logs should use fixed non-sensitive reasons and repository-relative sources only.
- Bind local evidence to current source, importer, core, RetroArch, configuration, content, input schedule and independent witness. Preserve failures and unknowns; a hash is identity, not rights or hardware truth.

## No Analog Found

| Behavior | Closest tracked analog | Gap |
|---|---|---|
| LB2-specific media manifest, per-profile capacity, 16 MiB sample map, and native profile state IDs | Current MSX header/archive/instance/bus implementation | There is no second native cartridge profile. Use the same ownership shape, not its MSX identifiers, 10 MiB sample extent, or 64 MiB media cap. |
| Fresh-process restore through actual RetroArch | tests/libretro/retroarch_smoke.py plus tests/sdk/test_state_exchange.py | The RetroArch route saves/restores in one process; the SDK harness has fresh processes but no frontend. This phase needs a new two-process RetroArch scenario and an independent suffix witness. |

## Metadata

**Analog search scope:** include/, src/host/, src/mvs/, src/libretro/, tools/mvs/, tests/mvs/, tests/libretro/, tests/sdk/, docs/, and CMakeLists.txt.  
**Tracked-source gate:** all analog paths above were checked with git ls-files; no ignored install/runtime mirror paths are named.  
**Evidence limitation:** no tests/builds or RetroArch session were run, and no ROM/BIOS assets were opened. Pinned emulator metadata remains a reference-emulator oracle, not hardware truth.

