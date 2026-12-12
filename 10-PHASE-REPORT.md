# Phase 10 final report: downloaded player proof and libfuturo handoff

**Phase:** 10 — Downloaded player proof and libfuturo handoff
**Plans:** 10-01, 10-02, 10-03
**Evidence date:** 2026-12-12
**Requirement owners:** DEL-08 (downloaded player proof) and HOST-01 (libfuturo provider handoff)

This report records identities, gate outcomes and explicit limits. It contains
no commercial media or BIOS hash, no absolute path, no capture path and no raw
private report path. The full private identity set remains in the ignored
manifest named in `10-DEL08-REPORT.md`.

## 1. Phase scope

Phase 10 proved the exact delivered player artifact route end to end and
supplied a source-linked native provider handoff for a libfuturo integrator. It
did not add libfuturo adapter or registration code, extend the libfuturo
interface, or claim Linux gameplay, commercial-media re-runs, or a stable
package. The detailed DEL-08 evidence is in
[10-DEL08-REPORT.md](.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/10-downloaded-player-proof-and-libfuturo-handoff/10-DEL08-REPORT.md); this report summarizes both
requirements and records the final gate results.

## 2. DEL-08: downloaded player proof

### 2.1 Release and download

- The labeled macOS arm64 player prerelease `v0.4.1-player.1` was published
  from release commit `05a0cc83c230a20a9eea181c6b6344bf2202e807` with exactly
  ten assets: the source, SDK and player archives, their three `.sha256`
  sidecars, the raw core and info files, `INSTALL.md` and `SHA256SUMS`.
- The verifier downloaded eight names anonymously with `curl`, not through an
  authenticated API: the six `SHA256SUMS`-covered assets, the player archive's
  `.sha256` sidecar and `SHA256SUMS` itself. The source and SDK sidecars were
  not fetched. `shasum -a 256 -c SHA256SUMS` covered exactly the delivered
  asset set and every digest matched.
- The player bundle passed `check_package.verify_player_bundle` with eight
  assertions, a real core load, the expected system-info identity and a
  self-contained dylib.

### 2.2 Delivered startup, input, audio and exit

- The public GNFX fixture started under the installed delivered core and info
  in an owner-only isolated catalog. The marker moved from `(16, 16, 1)` to
  `(135, 16, 1)` on Right Arrow and stayed at `(16, 16, 1)` on Left Arrow. The
  process exited 0 and left no owned frontend.
- The public sound GNMV fixture ran under a 240-frame bound with the null audio
  driver. The delivered production core produced 194,639 48 kHz stereo sample
  frames with 251,398 nonzero samples, wrote the end screenshot, exited 0 and
  left no owned frontend.
- Identities (core, info, artifact manifest, frontend, configurations and
  fixtures) are recorded in `10-DEL08-REPORT.md`.

### 2.3 Linux identity

The existing `v0.4.0-player.1` Linux x86_64 assets were verified by anonymous
download, `SHA256SUMS`, safe extraction and every member digest. The receipt
records `runtime_claim: none`; the `.so` was never loaded. Linux gameplay
remains the Steam Deck path and is not claimed.

### 2.4 Private commercial-scope evidence

The retained Phase 08 and Phase 09 receipts were bound by receipt SHA-256 and a
non-sensitive identity subset. The full private identity set remains in the
ignored binding manifest. No private commercial scope was re-run for Phase 10.

The settled acceptance source is `ce73ed6d8a2506806e2fab0758ce29a7c95e7e7a`:
the final Phase 09 `--validate-receipt` pass at that commit. The earlier
campaign provenance `af8ad9be1b3c02ad0750795ca8409b1bcd13bed2` is the wrapper
completion's `source_revision`; it is earlier campaign provenance only and is
never the binding.

### 2.5 Phase 08 unavailable outcome

The Phase 08 retained validator is `unavailable`, not a pass. The exact command
exits 1 at `assert core is not None` because
`_current_frontend_core(observations=True)` returns None when
`_frontend_core_build_is_fresh` is false:

- `cmake -P CMakeFiles/VerifyGlobs.cmake` reports `GLOB mismatch!` and changes
  the verify-globs stamp.
- 13 configure inputs are newer than `build.ninja`.
- `experiments/owned_cpu/cpu.c` is newer than the core.
- 15 object dependency edges are newer than their objects.

The retained receipt SHA-256
`16ca937169dd94fef6b483c2b7ab262abaf2231a5e560506d79d8fa84e66deed` and the
unchanged core `c066cf233756eee1ab5cfaea1f14a9a10acef2725f964eb2cc008264a009fb9b`
remain the binding. Rebuilding would change the core hash and break the
retained receipt identity, so the build was not refreshed.

### 2.6 Phase 09 pass outcomes

The five strict Phase 09 validators passed on rebound fresh copies:

| Mode | Outcome |
|---|---|
| `input-compatibility` | `pass` |
| `route` | `pass` |
| `audio` | `pass` |
| `continuation` | `pass` |
| `policies` | `pass` |

The retained receipt SHA-256s remain the binding; the fresh copies are
disposable revalidation evidence.

## 3. HOST-01: libfuturo provider handoff

`docs/libfuturo-handoff.md` is pinned to libfuturo revision
`3986194fecd41c8e45f7cf0e6d9f2b618898d567` and maps all twelve `lf_*`
functions: `lf_get_profile`, `lf_get_capability`, `lf_get_snapshot_size`,
`lf_capture_snapshot`, `lf_restore_snapshot`, `lf_create`, `lf_destroy`,
`lf_set_input`, `lf_load`, `lf_advance`, `lf_copy_media` and `lf_import_media`.

The handoff records that `lf_load_request` carries one in-memory content span
and no BIOS slot; that `lf_input.buttons` is one `uint32_t` mask; that
`lf_time_unit` has no MVS 12 MHz tick; that `lf_video_format` has no XRGB8888;
and that `lf_status` has six coarse statuses.

It maps artifact acquisition and layout, content and BIOS loading, inputs,
errors, lifecycle, cadence and progress, and the save modes. The MVS frame
budget is `202752` cycles at `12000000` Hz, cadence is `15625/264` Hz, video is
`320x224` XRGB8888, audio is 48 kHz interleaved stereo S16 with `812` sample
frames per frame, and the durable save envelope is a 96-byte header plus
`65536` payload bytes.

The handoff distinguishes historical SRAM (`block_sram_overwrite=false`), which
restores the historical SRAM bytes with the historical machine state for exact
continuation, from preserve-current SRAM (`block_sram_overwrite=true`), which
restores machine state while preserving current SRAM and is not an exact
historical whole-machine restore. It documents the GNSV v1 lifecycle:
`gn_mvs_save_export_v1` writes one canonical GNSV v1 envelope and issues the
latest receipt only after success; the host publishes the exact bytes; and
`gn_mvs_save_ack_v1` consumes only that exact latest unconsumed receipt after
the host commit completes. A rejected import, restore or ack does not copy SRAM
or clear the dirty state.

### 3.1 Required libfuturo-side extensions

The handoff names these eight extensions explicitly:

1. BIOS slot or multi-span load.
2. Multi-region media.
3. Input ports.
4. Cadence or MVS 12 MHz tick.
5. Save topology.
6. XRGB8888 video format.
7. Error detail.
8. Lifecycle policy.

### 3.2 Out of scope

The handoff scopes out adapter and registration implementation, BIOS and
multi-region load extension implementation, input-port mapping, cadence and
save-topology work, paired launch/play/return acceptance, commercial-media
qualification through libfuturo, and any libfuturo source change. libretro
remains the working near-term path. This report does not claim actual libfuturo
support.

## 4. Gate commands and results

All final gates ran on the committed tree after the rights refresh.

| Command | Result |
|---|---|
| `python3 -B -m unittest tests.consumers.test_libfuturo_handoff -v` | `OK` (9 tests, 1 optional skip) |
| `python3 -B -m unittest tests.workflow.test_public_content -v` | `OK` (31 tests) |
| `python3 tools/verify_playable.py --check-docs` | `Phase 04 documentation gate passed.` (exit 0) |
| `python3 tools/verify_sdk.py --suite frontend` | exit 0, no failed CTest |
| `python3 -B -m unittest tests.consumers.test_release_consumer -v` | `OK` |
| `python3 -B -m unittest tests.consumers.test_verify_delivered_player tests.consumers.test_libfuturo_handoff tests.consumers.test_phase10_report -v` | `OK` |

The rights refresh was committed before the docs and frontend gates, because
those gates compare rights rows and source bytes against the checked head.

## 5. Source identities and commits

- macOS player prerelease: `v0.4.1-player.1`, release commit
  `05a0cc83c230a20a9eea181c6b6344bf2202e807`.
- Linux identity: `v0.4.0-player.1`, release commit
  `dd1bf8c7f6115c6cef798e725e07684ca3302c5a`.
- Phase 09 settled acceptance source: `ce73ed6d8a2506806e2fab0758ce29a7c95e7e7a`.
- Phase 09 earlier campaign provenance (never the binding): recorded in
  section 2.4.
- libfuturo pin: `3986194fecd41c8e45f7cf0e6d9f2b618898d567`.
- Plan 10-03 source and rights commits: `33138557` (handoff), `c4661fe1`
  (contract test and links), `6946c500` (frontend rights rows), `8c501d4a`
  (rights-manifest outer row).

## 6. Explicit limits and unavailable outcomes

- macOS arm64 only for the delivered-artifact gameplay proof.
- No Linux gameplay; only download, archive and member identity were verified.
- No commercial-media re-run; the private receipts are bound by identity only.
- The Phase 08 retained validator is `unavailable`, as recorded in section 2.5.
- No Windows, browser, hardware or notarization claim is made.
- No libfuturo adapter implementation, registration, paired launch/play/return
  acceptance, or actual libfuturo support is claimed.
- No stable package publication is claimed; `v0.4.1-player.1` is a labeled
  interim prerelease.
- The `v0.4.1-player.1` source archive excludes `docs/libfuturo-handoff.md`
  because it was built before the document existed. The official v0.3 release source archive includes `docs/libfuturo-handoff.md` because `docs` is in
  `release_manifest.SOURCE_PATHS`. This report does not claim the prerelease
  source archive contains the handoff.

## 7. Rights and provenance

`docs/rights-inventory.md` and `tests/fixture/rights-manifest.json` were
refreshed for every changed frontend-phase source row: `README.md`,
`docs/testing.md` and `tools/public_content.py`. The refreshed rows cite the
commit that introduced the new bytes, and the inventory outer row cites the
commit that holds the refreshed manifest. No unrelated row was rebound.
