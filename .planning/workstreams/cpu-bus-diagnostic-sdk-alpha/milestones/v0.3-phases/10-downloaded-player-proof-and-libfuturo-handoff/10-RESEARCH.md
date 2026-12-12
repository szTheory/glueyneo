# Phase 10: Downloaded player proof and libfuturo handoff - Research

**Researched:** 2026-12-12
**Domain:** Release artifact production/verification, installed RetroArch player route, private evidence binding, libfuturo provider handoff
**Confidence:** MEDIUM-HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Delivered artifact and platform
- Prove DEL-08 with the exact macOS arm64 player artifact produced by the existing release pipeline and published as a clearly labeled player prerelease, downloaded anonymously, verified against `SHA256SUMS`, installed per `INSTALL.md`, and run under the already-qualified macOS arm64 RetroArch 1.22.2. The Linux x86_64 player artifact remains the Steam Deck path; its download and installation identity is verified, but Linux RetroArch gameplay is not claimed in this phase. — **Reversibility:** costly — the proof binds published artifact identities and a platform claim; changing the platform later requires a new qualification campaign and a new published artifact, not a local edit.

#### Private commercial-scope evidence
- Bind the retained Phase 08/09 private commercial-media receipts by exact source, configuration and artifact identity and reference them from the phase report. Do not republish private identities, paths or captures, and do not substitute public-fixture results for the private scope. Unavailable outcomes stay explicit.

#### libfuturo handoff
- Add `docs/libfuturo-handoff.md`, linked from `README.md` and the existing integration/testing docs, pinned to libfuturo revision `3986194f` and the current `lf_*` interface. Map artifact acquisition and layout, content and BIOS loading, inputs, errors, lifecycle, cadence and progress/save policies; name the required libfuturo-side extensions (BIOS slot, multi-region media, input ports, cadence, save topology) and scope adapter/registration and paired launch/play/return acceptance as separately scoped consumer work.

#### Public-fixture route
- Use the existing public sound/save guest fixtures and the documented ordinary Load Content route; record exact delivered-artifact, core/info, configuration and frontend identities. Do not use build-tree cores or dynamic-link metadata as a substitute for delivered-artifact startup.

### Claude's Discretion
- Exact plan decomposition, the public-fixture route length, and the handoff document's section ordering.

### Deferred Ideas (OUT OF SCOPE)
- Actual libfuturo adapter/registration implementation, BIOS/multi-region load extension, input-port mapping, cadence and save-topology work, and paired launch/play/return acceptance belong to a separately scoped libfuturo step.
- Linux RetroArch gameplay qualification of the delivered Linux artifact remains the Steam Deck path, not a Phase 10 claim.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| DEL-08 | A maintainer can reproduce the release-to-download-to-install-to-RetroArch path using the exact delivered artifacts, with public-fixture startup/input/audio/progress/exit evidence and separately bound private evidence for the admitted commercial loading scope. | Release pipeline mechanics, macOS player archive build/verify commands, installed-core catalog pattern in `retroarch_smoke.py`, public GNFX/sound fixtures, WAV recorder path, Phase 08/09 receipt binding, docs/rights gates. |
| HOST-01 | A libfuturo integrator can use a source-linked core-side handoff covering artifact acquisition, content/BIOS loading, inputs, errors, lifecycle, cadence and progress/save policies, mapped onto libfuturo's `lf_*` interface, with the required libfuturo-side contract extensions and adapter/registration work identified explicitly; libretro remains the working near-term path. | Pinned `libfuturo@3986194f` header read; 12-function `lf_*` mapping table; native `gn_*` API mapping; required extension list (BIOS/multi-span load, multi-region media, input ports, MVS tick cadence, save topology, XRGB8888 video, error detail, lifecycle policy); adapter registration points. |
</phase_requirements>

## Summary

Phase 10 has two independent deliverables that share one source identity: (1) a fresh, exact delivered-artifact proof of the macOS arm64 player route, and (2) a source-linked libfuturo handoff document. The public-fixture route is feasible with the existing qualified harness, but it is blocked on producing and publishing the first macOS arm64 player artifact. No macOS player asset exists in any published release: every player prerelease from `v0.3.0-player.1` through `v0.4.0-player.1` is Linux x86_64 only, and the `release.yml` macOS player lane was added after the last release workflow run. The established player-prerelease path is a manual squashed public release tree, not a `workflow_dispatch` input.

The macOS player tarball itself is produced by the existing `tools/release_manifest.py build` helper on a macOS arm64 host. The helper builds static and shared SDK installs and packages `core/glueyneo_libretro.dylib`, `info/glueyneo_libretro.info`, `docs/first-play.md`, licenses, and `artifact-manifest.json`. `tests/consumers/check_package.py::verify_player_bundle` verifies the exact layout, member hashes, info identity, real `dlopen` system info, and system-only dylib dependencies. The missing work is the public release-tree choreography (version bump, rights rebinding, public root commit), publication, anonymous download verification, and the actual frontend route.

The actual frontend route can reuse `tests/libretro/retroarch_smoke.py`. It already installs a core/info pair into an isolated `cores/` + `info/` catalog, sets `libretro_directory`/`libretro_info_path`, validates exact bytes, launches RetroArch 1.22.2 with `-L`, captures screenshots, injects input, records frontend audio to WAV, and cleans up owned processes. A new delivered-player route needs to swap the pinned private catalog for the delivered `.dylib`/`.info`, run the public GNFX fixture for startup/input/exit, and run the public sound GNMV fixture with `--max-frames=N` + `--record` for audio/progress/exit. The production core does not emit the observation-build audio logs, but RetroArch's WAV recorder taps the audio callback before the driver, so the recorder path is the right evidence source.

The private commercial scope is already qualified and should be bound, not re-run: Phase 08's final MSX ZIP/BIOS receipt and Phase 09's final LB2 input/route/audio/continuation/policies receipts carry exact source, core, configuration, frontend and receipt identities. The tracked Phase 10 report should record receipt SHA-256s and the non-sensitive identity subset; full media hashes, absolute paths and captures stay in the ignored receipts and an ignored binding manifest. The libfuturo handoff is docs-only and read-only against `libfuturo@3986194f`; the main finding is that the current single-content-span `lf_load_request` cannot carry a game ZIP plus a BIOS, and the current interface also lacks an MVS 12 MHz tick unit, XRGB8888 video, detailed errors, and a durable-save receipt/ack topology.

**Primary recommendation:** Implement a small, auditable delivered-player verifier plus a repeatable player-prerelease runbook/script; publish the macOS arm64 prerelease from a public release tree; then run the public GNFX and sound routes against the installed delivered `.dylib`/`.info`, bind the retained Phase 08/09 receipts by hash, and write the pinned `docs/libfuturo-handoff.md` as docs-only work.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Release tree creation and version selection | Host release tooling (`tools/release_manifest.py` / new runbook) | Git public root commit | The release tree must be public-only and source-bound; the dev branch contains private planning/evidence. |
| macOS player archive build | Host build (macOS arm64, AppleClang, CMake) | `release_manifest.py` | The helper packages the static Release install; no separate player build lane. |
| Player archive verification | Host Python (`tests/consumers/check_package.py`) | `otool`/`ctypes` | Verifies exact layout, hashes, info identity and real core load without a frontend. |
| GitHub publication | GitHub release (external) | `gh` CLI / App token in release workflow | Publication is a distinct authority boundary; the prerelease is manually created for the player shape. |
| Anonymous download and digest verification | Host shell/Python (`curl`/`shasum`) | `release_state.py` for the official manifest | The proof must not use authenticated download paths. |
| Installation | RetroArch config directories | Isolated temp config root | Proves the documented `cores/`, `info/`, `system/` layout without touching the user's real RetroArch. |
| Startup/input/exit | RetroArch macOS arm64 frontend | Production Libretro core | Actual frontend behavior; not a build-tree or dynamic-link probe. |
| Audio/progress | RetroArch WAV recorder | Production Libretro core | Recorder taps callback PCM before driver flush; `--max-frames` bounds progress and exit. |
| Identity recording | Python harness | Phase report | Records release/core/info/config/frontend/fixture hashes and receipt hashes. |
| Private evidence binding | Phase report + ignored receipts | `qualify_local_*` validators | Bind by receipt SHA-256 and non-sensitive identity subset; keep private media hashes/paths/captures ignored. |
| libfuturo handoff | Documentation | Pinned external header/contract | Docs-only; no libfuturo source changes. |
| libfuturo adapter/registration | libfuturo project (out of scope) | — | Separately scoped consumer work. |

## Standard Stack

### Core
| Library / Tool | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| `tools/release_manifest.py` | in-repo | Build source/SDK/player archives, deterministic gzip/tar, member validation, player `artifact-manifest.json` | Existing release helper; used by `release.yml` and `PlayerArchiveTests`. |
| `tests/consumers/check_package.py` | in-repo | Verify relocated player bundle, exact member hashes, info fields, real `dlopen` system info, self-contained dylib | Existing player consumer contract; catches wrong platform/stale version/extra members. |
| `tests/libretro/retroarch_smoke.py` | in-repo | Actual RetroArch launch, isolated core/info catalog, screenshots, input injection, WAV recording, cleanup | Existing qualified macOS 1.22.2 route; reuse rather than write a new frontend driver. |
| `tests/libretro/test_retroarch_smoke.py` | in-repo | Unit regressions for the smoke harness | Add delivered-route tests here. |
| `tools/verify_playable.py --check-docs` | in-repo | Player docs/rights/frontend-evidence gate | Existing docs gate; also validates README local links and required claims. |
| `tools/verify_sdk.py --suite frontend` | in-repo | Frontend CTest selection and registration/export gates | Existing frontend suite; measured ~413 s in Phase 08/09. |
| `tools/mvs/qualify_local_boot.py` / `qualify_local_lb2.py` | in-repo | Private retained-receipt validators | Re-validate Phase 08/09 receipts without launching a frontend. |
| `gh` CLI | 2.106.1 | GitHub release create/upload/download | Existing release operations; `repo` scope observed. |
| `curl`, `shasum` | macOS system | Anonymous download and SHA-256 verification | No authenticated API path for the public proof. |
| RetroArch | 1.22.2 (Git 69a4f0ea) | Actual frontend | Pinned and qualified; executable SHA-256 `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65`. |

### Supporting
| Tool | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| CMake | 4.4.3 | Build release/SDK and fixtures | Player archive build and focused tests. |
| Ninja | 1.13.2 | Generator available | Optional; `release_manifest.py` uses raw CMake. |
| AppleClang | 21.0.0 (clang-2100.1.1.101) | macOS arm64 compiler | System-only dylib dependencies. |
| Python | 3.15.2 | Harness/tests/release helper | All Python gates. |
| `otool`, `codesign`, `xattr`, `spctl` | macOS system | Dylib dependency/quarantine inspection | Supporting checks, not the frontend proof. |
| `ffmpeg` / `ffprobe` | Homebrew | Optional media inspection | Not required; RetroArch WAV recorder is used. |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| New frontend driver | Extend `retroarch_smoke.py` | Reuse is safer; the existing route already has cleanup, input, screenshots, WAV parsing and identity checks. |
| New audio capture | RetroArch `--record` WAV | Existing recorder path is already validated by Phase 09 and taps callback PCM before driver flush. |
| Manual release runbook only | `tools/player_prerelease.py` script | A script is repeatable and testable; the manual procedure has already caused rights/rebinding churn. Recommend the script if scope allows. |
| `verify_player_bundle` for Linux artifact on macOS | Digest/archive/member checks | `otool` cannot inspect an ELF `.so`; do not claim Linux runtime loading. |

**Installation:** No new packages. The phase uses the existing Python 3 standard library, CMake/CTest, AppleClang, RetroArch 1.22.2 and `gh`/`curl`/`shasum`.

**Version verification:** Observed locally: CMake 4.4.3, Ninja 1.13.2, Apple clang 21.0.0, Python 3.15.2, `gh` 2.106.1, RetroArch 1.22.2, macOS 26.6.2 arm64. No npm/PyPI/crates install is planned.

## Package Legitimacy Audit

No new external packages are introduced. All work uses existing in-repo tools and system tools. No `npm`/PyPI/crates install is planned, so no registry legitimacy check is required.

**Packages removed due to [SLOP] verdict:** none
**Packages flagged as suspicious [SUS]:** none

## Release Pipeline Mechanics (DEL-08)

### What the workflow actually does

`.github/workflows/release.yml` is the official release pipeline. It runs on `push` to `main` and `workflow_dispatch` with inputs `tag`, `reuse_build_run`, `publish` `[VERIFIED: .github/workflows/release.yml:6-20]`. `release-control` only runs when `github.ref == 'refs/heads/main'` `[VERIFIED: .github/workflows/release.yml:31]`.

The `build-release` matrix includes:

```yaml
- name: linux-x86_64
  runner: ubuntu-24.04
  lane: linux-clang
- name: macos-arm64
  runner: macos-15
  lane: macos-appleclang
- name: windows-x86_64
  runner: windows-2025
  lane: windows-msvc
```

`[VERIFIED: .github/workflows/release.yml:137-151]`

Each runner calls `python3 tools/release_manifest.py build --repo . --commit <commit> --output-dir build/release-assets` `[VERIFIED: .github/workflows/release.yml:194-206]`. `release_manifest.py` builds source, static/shared SDK, and the player archive from the static Release install. The player archive name and platform map are:

```python
PLAYER_PLATFORMS = {
    "linux-x86_64": ("linux", "x86_64", ".so"),
    "macos-arm64": ("macos", "arm64", ".dylib"),
    "windows-x86_64": ("windows", "x86_64", ".dll"),
}
```

`[VERIFIED: tools/release_manifest.py:303-307]`

The player archive contains `core/<core>`, `info/glueyneo_libretro.info`, `docs/first-play.md`, `LICENSE`, dependency notices, and `artifact-manifest.json`; it validates the info `display_version == "<version> (source <commit>)"` and `supported_extensions == "bin|gnmv|zip"` `[VERIFIED: tools/release_manifest.py:330-428]`. The archive is written atomically with a `.sha256` sidecar `[VERIFIED: tools/release_manifest.py:408-427]`.

`stage-release` copies the source archive, three SDK archives, three player archives and three player sidecars into the draft release `[VERIFIED: .github/workflows/release.yml:274-283]`. The release manifest schema v2 expects exactly those names `[VERIFIED: tools/release_manifest.py:238-259]`. `publish-release` requires `commit == workflow_commit`, successful staging/consumer verification, and `(github.event_name == 'push' || inputs.publish)` `[VERIFIED: .github/workflows/release.yml:462]`. The workflow publishes a **normal release**, not a `*-player.1` prerelease.

### What is actually published

Observed `gh release view v0.4.0-player.1` (2026-12-11): prerelease, tag `v0.4.0-player.1`, assets:

- `glueyneo-player-0.4.0-linux-x86_64.tar.gz` + `.sha256`
- `glueyneo-sdk-0.4.0-linux-x86_64.tar.gz` + `.sha256`
- `glueyneo-source-0.4.0.tar.gz` + `.sha256`
- `glueyneo_libretro.so`
- `glueyneo_libretro.info`
- `INSTALL.md`
- `SHA256SUMS`

There is **no macOS arm64 player asset** in this or any earlier player prerelease (`v0.3.0-player.1` through `v0.4.0-player.1` are all titled “(Linux x86_64)”). The tag points to `dd1bf8c7f6115c6cef798e725e07684ca3302c5a`, whose parent is the public root release commit `84833e7f702783eaba0ea92fa7879b1f00fddf17` (“release: player prerelease 0.4.0 source tree”). At that tag, `.release-please-manifest.json` is `{".": "0.4.0"}`; at the development HEAD it is `{".": "0.1.0"}`.

The last Release workflow run was 2026-10-29 (v0.2.3). Player archive support was added later in commit `bcb3a05e` (“feat(08-07): bind player assets to release delivery”). Therefore the `release.yml` macOS player lane has never produced a published macOS player artifact.

### Blocker and viable path

**Blocker:** the macOS arm64 player artifact does not exist in any published release, and the official `release.yml` path cannot produce a `*-player.1` prerelease from the current branch. It requires `main`, a release-please draft for the manifest version, and it publishes a normal release with all three platforms.

**Viable path (matches the established player-prerelease precedent):**

1. Create a public release tree from the accepted source: copy tracked `SOURCE_PATHS` only (`tests/consumers/test_release_consumer.py::copy_release_fixture` already does this), set `.release-please-manifest.json` to the new prerelease version, commit a public root commit, then rebind the release-tree rights inventory and nested fixture rights rows to the release commit. This is the manual “squashed-release-commit” procedure recorded in `.planning/preparation/2026-12-10-player-prerelease.md`.
2. Build on macOS arm64:
   ```sh
   python3 tools/release_manifest.py build \
     --repo <release-repo> --commit <release-commit> \
     --output-dir <out> --workspace-dir <neutral-temp>
   ```
   This produces `glueyneo-source-<version>.tar.gz`, `glueyneo-sdk-<version>-macos-arm64.tar.gz`, `glueyneo-player-<version>-macos-arm64.tar.gz` and the player `.sha256`.
3. Verify the player archive with `tests.consumers.test_release_consumer.PlayerArchiveTests` or a direct `check_package.verify_player_bundle` call.
4. Author a macOS `INSTALL.md`, generate `SHA256SUMS` over the raw `.dylib`, `.info`, player/source/SDK archives and `INSTALL.md`, push the public tag, and create the prerelease:
   ```sh
   gh release create v<version>-player.1 --prerelease \
     --title "Glueyneo player prerelease <version> (macOS arm64)" \
     --notes-file <notes> <assets...>
   ```
5. Download anonymously with `curl -fL` (no `gh` auth) and verify `shasum -a 256 -c SHA256SUMS`.

The prior preparation note explicitly lists “Add a repeatable player-prerelease script or workflow so interim builds do not require the manual squashed-release-commit procedure” as remaining follow-up. Phase 10 can either add a small `tools/player_prerelease.py` (recommended for reproducibility) or document the manual runbook precisely. Either way, the release-tree rights rebinding is the highest-risk chore and must be gated.

## Delivered-Artifact Installation and Route (DEL-08)

### Delivered layout

The published player archive member list (observed from `v0.4.0-player.1`) is:

```
glueyneo-player-<version>/LICENSE
glueyneo-player-<version>/artifact-manifest.json
glueyneo-player-<version>/core/glueyneo_libretro.<ext>
glueyneo-player-<version>/docs/first-play.md
glueyneo-player-<version>/info/glueyneo_libretro.info
glueyneo-player-<version>/licenses/...
```

`check_package.verify_player_bundle` requires exactly these files/directories and rejects missing, extra or wrong-platform members; it also checks the source archive hash, info `display_version`, `supported_extensions`, real `dlopen` `retro_get_system_info`, `need_fullpath`, `block_extract`, and self-contained dylib dependencies `[VERIFIED: tests/consumers/check_package.py:532-620]` `[VERIFIED: tests/consumers/check_package.py:412-431]`.

The delivered `.info` observed from `v0.4.0-player.1` contains:

```
display_name = "Glueyneo"
corename = "Glueyneo"
display_version = "0.4.0 (source dd1bf8c7f6115c6cef798e725e07684ca3302c5a)"
supported_extensions = "bin|gnmv|zip"
firmware0_path = "neogeo.zip"
firmware0_opt = "true"
```

`[VERIFIED: downloaded asset v0.4.0-player.1/glueyneo_libretro.info]`

### Existing harness capability to reuse

`retroarch_smoke.py` already implements the core/info catalog pattern:

- Copies the core to `work/cores/glueyneo_libretro.dylib` and the info to `work/info/glueyneo_libretro.info` `[VERIFIED: tests/libretro/retroarch_smoke.py:9013-9014, 9061-9065]`.
- Writes `libretro_directory = "<work>/cores"` and `libretro_info_path = "<work>/info"` into the config `[VERIFIED: tests/libretro/retroarch_smoke.py:9099-9100]`.
- Validates exact core/info bytes, owner-only paths, no symlinks, and no unrelated catalog entries `[VERIFIED: tests/libretro/retroarch_smoke.py:9005-9044]`.
- Launches `RetroArch --verbose --config <config> -L <core> <content>` `[VERIFIED: tests/libretro/retroarch_smoke.py:9165]`.
- Writes `audio_driver = "null"` when `null_audio=True` `[VERIFIED: tests/libretro/retroarch_smoke.py:6761]`.
- Enables the WAV recorder with `record_driver = "wav"`, `recording_output_directory`, `audio_enable`, `audio_mute_enable` and `--record <wav>` `[VERIFIED: tests/libretro/retroarch_smoke.py:7854-7860, 7876]`.
- Parses and validates the pinned RetroArch WAV layout, nonzero PCM, 48 kHz stereo, and owner/staleness bounds `[VERIFIED: tests/libretro/retroarch_smoke.py:3852-3925]`.
- Selects exactly one complete nonempty recording and rejects empty/silent/missing captures `[VERIFIED: tests/libretro/retroarch_smoke.py:4023-4090]`.

The private catalog helper currently writes a pinned static info (`PRIVATE_CONTINUATION_CORE_INFO`), not the delivered info. The new route should extend the helper (or add a sibling) to accept the delivered core and info bytes plus their SHA-256s, and record those identities.

### New harness work needed

A delivered-player route (new function in `retroarch_smoke.py` or a thin orchestrator such as `tools/verify_delivered_player.py`) should:

1. Validate the release/player artifact manifest: player tarball SHA-256, source archive SHA-256, core SHA-256, info SHA-256, release tag/commit.
2. Extract the player archive with `release_manifest.safe_extract`, or use the already-extracted installed files, and verify the raw `.dylib`/`.info` match the archive members.
3. Create an isolated config root with `cores/glueyneo_libretro.dylib`, `info/glueyneo_libretro.info`, and `system/`; set `libretro_directory`, `libretro_info_path`, `system_directory`, `savefile_directory`, `savestate_directory`, `screenshot_directory`, input bindings and audio settings.
4. Run the public GNFX route for startup/input/exit: launch with the installed core, take no-input and Right-Arrow screenshots, verify the marker moves and Left Arrow does not, then quit through the frontend quit path.
5. Run the public sound GNMV route for audio/progress/exit: launch with `--max-frames=N` and `--record <wav>`, verify nonzero PCM, expected sample-frame range, end screenshot, exit code 0, and no owned frontend remaining.
6. Record release, artifact, core, info, config, frontend, fixture and host identities; write a public-safe receipt.
7. Clean up the owned process group and temp config root.

The existing `run_smoke` public GNFX route already covers startup/input/exit. The existing active-scene audio recorder covers WAV capture, but it depends on the observation core's per-frame logs. The new sound route should not require observer logs; it only needs the recorder and `--max-frames`.

**Bounded probes needed during execution (not run in research):**

- `-L glueyneo_libretro` short-name resolution through `libretro_directory` (the help documents it, but the current catalog uses a full path).
- RetroArch WAV recorder nonzero PCM from the production core with `audio_driver = "null"` and the public sound fixture.
- `--max-frames=N` normal exit finalizes the WAV and returns 0.

If a probe fails, fall back to the full core path plus explicit `libretro_info_path` (still an installed-layout proof, slightly weaker) and record the deviation.

### macOS `INSTALL.md`

The published `v0.4.0-player.1` `INSTALL.md` is Linux/Steam Deck-specific and says “Glueyneo player prerelease 0.4.0 — Linux x86_64”. Phase 10 must produce a macOS arm64 `INSTALL.md` covering:

- `~/Library/Application Support/RetroArch/cores/glueyneo_libretro.dylib`
- `~/Library/Application Support/RetroArch/info/glueyneo_libretro.info`
- `~/Library/Application Support/RetroArch/system/neogeo.zip`
- Restart RetroArch → Load Core → Glueyneo → Load Content → intact game ZIP.
- The three BIOS roles (`sp-s2.sp1`, `sm1.sm1`, `000-lo.lo`) and the system-first/neighbor fallback.
- Supported sets and controls (same as Linux).
- Fault reporting line.
- `shasum -a 256 -c SHA256SUMS`.
- Unsigned/not-notarized note; CLI download avoids quarantine, and `xattr -d com.apple.quarantine` is only a local recovery if a browser download quarantines the dylib.

The Linux artifact identity can be verified by downloading `v0.4.0-player.1` assets and checking `SHA256SUMS` plus archive/member layout. Do not run `verify_player_bundle` for the Linux `.so` on macOS: `core_dependencies` uses `otool` on Darwin and cannot inspect an ELF core `[VERIFIED: tests/consumers/check_package.py:392-410]`.

## Public Fixtures and Gates

### Fixtures

| Fixture | Path / generation | Observed identity | Use |
|---|---|---|---|
| Public GNFX | `build/<preset>/public-playable.bin`, generated by `public_guest_test --write-fixture` `[VERIFIED: CMakeLists.txt:672-682]` | 602 bytes, SHA-256 `59ed3645b156db15e20599ab71f40d416f870472078e8f6751d2174afe7a5cf0` `[VERIFIED: tests/libretro/retroarch_smoke.py:42]` | Startup/input/exit marker route. |
| Public sound GNMV | `build/<preset>/public-sound-mvs.bin`, generated by `public_sound_test --write-fixture` `[VERIFIED: CMakeLists.txt:694-723]` | 67,108,976 bytes, GNMV v3, profile `MSXM`, current build SHA-256 `79c375c69fb18693be07ab1ccfd2eecb84ad045d759db21d438f4327751c7ea4` | Audio/progress/exit route. |

The public sound fixture is a generated 67 MB GNMV v3 bundle; it stays ignored and must be regenerated from the audited C generator. The report must record the generated hash and generator source identity, not commit the fixture.

### CTest / suite coverage

- `public_guest_contract`, `public_guest_trace`, `public_guest_negative_left`, `public_guest_negative_none` cover the GNFX guest/input contract `[VERIFIED: CMakeLists.txt:682-688]`.
- `public_sound_fixture` covers the sound guest contract `[VERIFIED: CMakeLists.txt:723]`.
- `libretro_callback`, `libretro_audio_contract`, `libretro_frontend_observer`, `libretro_mvs_state_contract`, `libretro_mvs_save_ram_contract`, `libretro_mvs_state_rejection`, `libretro_mvs_retention`, `libretro_zip_adapter_contract`, `qualification_frontend_smoke` are selected by `tools/verify_sdk.py --suite frontend` `[VERIFIED: tools/verify_sdk.py:198-210]`.
- `tools/verify_sdk.py --suite frontend` runs the required 9 frontend tests, registration mutations and installed exports; the Phase 08/09 record measured ~413 s for the full frontend lane.
- `tools/verify_playable.py --check-docs` validates the player docs, local links, README claims, rights revisions and the generated frontend evidence block `[VERIFIED: tools/verify_playable.py:2743-2855]`.

### README / docs contract conflict

`verify_playable.py` requires the README substring `"no released Libretro core/info package"` `[VERIFIED: tools/verify_playable.py:1105-1108]`, and `check_package.py` requires the exact phrase `"no released Libretro core/info package."` plus other current-scope claims `[VERIFIED: tests/consumers/check_package.py:1355-1366]`.

Publishing a player prerelease makes a bare “no released core/info package” statement misleading. The plan must update the README and both checks together, or preserve the exact substring with a qualifier such as “There is no released Libretro core/info package for stable use. The interim `<tag>` prerelease is labeled and separate from the SDK.” The same applies to `docs/first-play.md` (“there is no released Libretro core/info pair”), which is packaged in the player archive.

### Source/rights lists

`tools/verify_sdk.py` enumerates the frontend phase source paths (`FRONTEND_PHASE_SOURCE_FILES`, `FRONTEND_SOURCE_PATHS`) including `README.md`, `docs/first-play.md`, `docs/testing.md`, `tests/libretro/retroarch_smoke.py`, `tests/consumers/check_package.py`, `tools/verify_playable.py`, `tools/verify_sdk.py` `[VERIFIED: tools/verify_sdk.py:211-245, 349-380]`. Editing those files changes the frontend phase source identity and requires the standard rights/provenance refresh (`docs/rights-inventory.md`, `tests/fixture/rights-manifest.json`, and the related gates). `tests/workflow/test_public_content.py` also has an explicit docs list `[VERIFIED: tests/workflow/test_public_content.py:29-32]`; add the new handoff doc there if it should be content-scanned.

## Private Evidence Binding

The retained private receipts are present in the ignored `local/qualification/` tree. The tracked Phase 10 report should bind them by receipt SHA-256 and a non-sensitive identity subset. Do **not** copy absolute paths, commercial media hashes, BIOS hashes, captures or raw reports into tracked files.

### Phase 08 (Metal Slug X ZIP/BIOS scope)

Final receipt (relative ignored path):

`local/qualification/phase08-zip-3c86a36a3c1745db8c0a089fc4c5d5c9.json`

| Field | Observed value |
|---|---|
| Receipt SHA-256 | `16ca937169dd94fef6b483c2b7ab262abaf2231a5e560506d79d8fa84e66deed` |
| `status` | `complete` |
| `identity_binding_status` | `pass` |
| Source revision | `3eea675d42ee137c2b53173a9ea3c81b415b600b` (from `08-06-SUMMARY.md` / `08-VERIFICATION.md`) |
| `frontend_identity.core_sha256` | `c066cf233756eee1ab5cfaea1f14a9a10acef2725f964eb2cc008264a009fb9b` |
| `frontend_identity.retroarch_executable_sha256` | `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65` |
| `configuration_identity` | `828248da137901f991055bf155df6d8c6699f9fe75dc7604cdb10f2108abefb4` |
| `run_nonce` | `921f888103d0f1850be604f57f7ec531` |
| Memory limitation | Fixed-interval RSS samples; observed sampled maximum, not true peak; 14 processes, 4063 samples, 250 ms target |

`[VERIFIED: local/qualification/phase08-zip-3c86a36a3c1745db8c0a089fc4c5d5c9.json]`

The receipt's `input_identity` contains absolute private paths and the commercial game/BIOS hashes. The tracked report must not copy them; the receipt SHA-256 binds the full set.

### Phase 09 (Last Blade 2 ZIP/BIOS, continuation and SRAM policies)

Final receipt set (relative ignored paths), all `status: pass`:

| Evidence | Receipt | Receipt SHA-256 |
|---|---|---|
| Input compatibility | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-input-compat/lb2-input-compatibility.json` | `6edfd1f5d162ff4a48cf0cfb04df6584e30c6f4c759b87d45106ec7adec01fe8` |
| Route | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-route/lb2-route.json` | `38ead26be2e27af6d37bf535a742df10911cc865768129028cff21ae00adc0dc` |
| Audio | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-audio/lb2-audio.json` | `4edeac8e50d79a168e662f96fec770e619963d9b3a2713d480b39e8a23365a3c` |
| Continuation | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-audio/lb2-fresh-continuation.json` | `654e5634c5b20af5d0cabfaacf0f028b62e88485918c61b4a4059026306d1655` |
| Policies | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-audio/lb2-fresh-policies.json` | `59ae2f037acbdd58ff11e6146904c4e61a7560ce6261ba11f3dcb83de15e5624` |

Non-sensitive identity subset observed in the receipts:

| Field | Observed value |
|---|---|
| `witness_sha256` | `09524ad521fbfec9b9f663e1acaf9ac7aa66d53e2d7b8edd3d921e0e1ed742d0` |
| `ordinary_core_sha256` | `5b625aae58b2a4e138a7781140f35408735281c44ab518fd974d301d98c174ff` |
| `observed_core_sha256` | `b9d97b75cf0a241abdf904ad0b4781797d0d63923e0065e7c53c21b6ec4a310d` |
| `frontend_sha256` | `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65` |
| `importer_sha256` | `b4a717202d18b9b1304cd64615c94d575927f8e1f2eb4aec093dc1b3f730ce81` |
| `route_tool_sha256` | `3cb971a60706c490e40d438c255af55f7ddeb129be1676b9a6ca473a42c8e275` |
| Route `config_sha256` | `a739b6ea0b62900790a6c8f157d83811edd3451801008fd15982c6806797db3e` |
| Audio `config_sha256` | `a6772af1e342f10cca49480237b995f43cc8e2a07fab0c89d1b1665dcb690d2a` |

`[VERIFIED: local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-*/...]`

The receipts' `source_identity` also contains the commercial game/BIOS hashes and manifest hashes. The tracked report must not copy those. The `lb2-fresh-continuation.json` and `lb2-fresh-policies.json` records contain `private_report` paths and `private_report_sha256`; the tracked report can cite the public receipt SHA-256 and state that the private report remains ignored.

**Open binding detail:** the final Phase 09 evidence has three related identifiers: the overlay `current-20261212T154046Z-4ba4fb87a244` (a campaign nonce), the wrapper completion at `build/phase09/continuation-policies-sampled-bb3bb06789de456abc56bc4a17a01d02/completion.json` with `source_revision: af8ad9be1b3c02ad0750795ca8409b1bcd13bed2`, and the docs commit `ce73ed6d` that records the acceptance. The receipts themselves do not embed a commit. The plan must bind the receipt hashes and witness/core/config identities, and cite the wrapper/summary source revision without inventing a new commit.

### Re-validation commands

- Phase 08 retained validator (ignored script): `PHASE08_REPORT=local/qualification/phase08-zip-3c86a36a3c1745db8c0a089fc4c5d5c9.json PYTHONPATH=. python3 -B build/phase08-06/validate_retained.py`; expected output `Phase08 retained evidence validation: pass; no frontend or core launched`.
- Phase 09 strict validators: `python3 tools/mvs/qualify_local_lb2.py --mode <input-compatibility|route|audio|continuation|policies> --input-manifest <manifest> --output-dir <output> --validate-receipt` for each final receipt.
- These are no-launch validators. Do not substitute their output for the fresh delivered-artifact public-fixture route.

### Tracked vs ignored binding

Recommended pattern:

- Ignored full binding manifest: `local/qualification/phase10/private-evidence-binding.json` containing the full identity set (including media/BIOS hashes, absolute paths, capture/report paths). Record its SHA-256 in the tracked report.
- Tracked `10-DEL08-REPORT.md` section: receipt relative paths, receipt SHA-256s, source/build/frontend/config hashes, status, and a statement that the full private identities remain in the ignored binding manifest. This satisfies “bind by exact source, configuration and artifact identity” without republishing private identities, paths or captures.

## libfuturo Handoff (HOST-01)

### Pinned interface

Pinned revision: `3986194fecd41c8e45f7cf0e6d9f2b618898d567` (`include/libfuturo/libfuturo.h`, read-only).

The interface has 12 functions:

```c
lf_get_profile, lf_get_capability,
lf_get_snapshot_size, lf_capture_snapshot, lf_restore_snapshot,
lf_create, lf_destroy, lf_set_input, lf_load, lf_advance,
lf_copy_media, lf_import_media
```

`[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:207-349]`

Key current-shape facts:

- `lf_load_request` carries one in-memory content span plus a `configuration_id`; there is no BIOS slot `[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:96-109]`.
- `lf_input.buttons` is one `uint32_t` mask with profile-defined bit meanings `[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:82-94]`.
- `lf_time_unit` has synthetic step, frame, and NES half-master tick; no MVS 12 MHz tick `[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:34-42]`.
- `lf_video_format` has GRAY8, RGB24, INDEX8; no XRGB8888 `[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:48-52]`.
- `lf_status` has six coarse statuses `[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:14-21]`.
- `lf_profile` declares cadence via `frame_rate_numerator/denominator`, input mask, bounds, media extent, max content bytes, and effective configuration `[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:169-204]`.
- `lf_run_result` reports requested/actual/overshoot units, sampled buttons, video/audio validity, cumulative units, core ticks, time units, formats, dimensions, audio rate/channels, strides and produced samples `[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:127-155]`.
- `lf_copy_media`/`lf_import_media` carry one persistent media span with identity, extent and `guest_generation`; the host owns durable I/O `[VERIFIED: libfuturo@3986194f include/libfuturo/libfuturo.h:157-167, 332-349]`.

The shared contract confirms: device discovery/physical mapping are host responsibilities (`LC-INPUT-01`), frame cadence is exact only when both numerator/denominator are positive (`LC-TIME-01`), and the host owns save serialization/durability (`LC-HOST-01`) `[CITED: libfuturo@3986194f docs/contract.md#lc-input-01, #lc-time-01, #lc-host-01]`.

### Glueyneo native provider surface

The native SDK is the libfuturo provider surface, not the Libretro core. Key mappings from `include/glueyneo/glueyneo.h`:

- `gn_load_mvs_v3` takes up to 8 role-tagged regions: BIOS, program, fixed, audio program, samples, sprites, audio BIOS, Y-zoom `[VERIFIED: include/glueyneo/glueyneo.h:257-266, 326-332]`.
- `gn_set_mvs_inputs` takes a 20-bit mask: Coin1/P1 Start/P1 directions/A-D in bits 0-9, Coin2/P2 Start/P2 directions/A-D in bits 10-19 `[VERIFIED: include/glueyneo/glueyneo.h:36-63, 533-541]`.
- `gn_mvs_advance_frame_v1` advances one frame, outputs 320x224 XRGB8888 video and 48 kHz interleaved stereo S16 audio, and reports generated/delivered/discarded frames `[VERIFIED: include/glueyneo/glueyneo.h:401-437, 597-602]`.
- The MVS frame budget is `202752` cycles at a `12000000` Hz machine clock; cadence is `15625/264` Hz (59.185606…) `[VERIFIED: src/sdk_private.h:17]` `[VERIFIED: src/instance.c:34-37]` `[VERIFIED: src/libretro/libretro_core.c:639]`.
- Audio capacity per frame is `812` sample frames (`GN_MVS_AUDIO_CAPACITY_FRAMES_V1`) `[VERIFIED: include/glueyneo/glueyneo.h:406]`.
- The durable save envelope is 96-byte header + 65,536-byte payload (`GN_MVS_SAVE_ENVELOPE_V1_BYTES`) `[VERIFIED: include/glueyneo/glueyneo.h:145-150]`.
- `gn_state_capture_v1`/`gn_state_restore_v1` are GNST machine snapshots with separate compatibility IDs; `gn_mvs_save_*` is the durable SRAM receipt/ack API `[VERIFIED: include/glueyneo/glueyneo.h:131-143, 453-532]`.
- Checked lifecycle: `gn_unload_checked_v1`/`gn_destroy_checked_v1` require host work resolution and a `REQUIRE_RESOLVED`/`ALLOW_DISCARD` policy `[VERIFIED: include/glueyneo/glueyneo.h:212-215, 518-532]`.

### `lf_*` mapping table

| libfuturo | Glueyneo provider mapping | Required extension / note |
|---|---|---|
| `lf_get_profile` | New `glueyneo-mvs-v1` profile descriptor from static constants | Declare `input_mask=0x000FFFFF`, `time_unit=LF_TIME_FRAME`, `input_sampling=LF_INPUT_AT_ADVANCE_START`, `video 320x224`, `audio 48000/1 stereo`, `max_audio_samples_per_call=1624`, `frame_rate=15625/264`, `max_content_bytes=70 MiB (LB2) / 64 MiB (generic)`, `media_extent_bytes=0` (content-dependent; `lf_copy_media` reports 65,536). |
| `lf_get_capability` | Static capability table | Provider declares `LF_CAP_LOGICAL_INPUT`, `LF_CAP_BOUNDED_EXECUTION`, `LF_CAP_SOFTWARE_VIDEO`, `LF_CAP_AUDIO`, `LF_CAP_IN_MEMORY_MEDIA_COPY`, `LF_CAP_SNAPSHOT`; do not claim concurrent use beyond per-instance isolation. |
| `lf_load` | `gn_load_mvs_v3` after provider-side ZIP/BIOS parsing | **BIOS slot + multi-span load extension**: current one-span request cannot carry game ZIP plus `neogeo.zip`. Add role-tagged spans (game, BIOS) or a provider-specific load request; the adapter owns ZIP parsing and fills the 8 native regions. |
| `lf_set_input` | `gn_set_mvs_inputs` | **Input-port extension**: the 20-bit MVS mask fits `uint32_t`, but the contract has no port/device metadata. Document the profile-specific bit layout and add per-port records or a port count if libfuturo wants generic ports. |
| `lf_advance` | Loop `gn_mvs_advance_frame_v1` for `work_units` frames | Map `requested_units=work_units`, `actual_units`, `cumulative_units`, `core_ticks`=elapsed 12 MHz cycles. Recommend `atomic_quantum_units=1`, `max_overshoot_units=0`. |
| `lf_run_result` | Native frame result | Map video/audio validity, format, dimensions, audio rate/channels, produced samples. **Video-format extension**: native output is XRGB8888, absent from `lf_video_format`; add `LF_VIDEO_XRGB8888` or document a provider-side RGB24 conversion and its cost. **Cadence extension**: add an MVS 12 MHz tick unit for `core_ticks`, or set `core_ticks_valid=0` and use frames only. |
| `lf_get_snapshot_size` / `lf_capture_snapshot` / `lf_restore_snapshot` | `gn_state_capacity_v1` / `gn_state_capture_v1` / `gn_state_restore_v1` | Map GNST opaque bytes; validate `gn_state_compatibility_info_v1` (format/replay/durable-save/public-ABI/profile/configuration/media identity). The libfuturo snapshot envelope is opaque; the provider must carry or re-derive the compatibility identity. |
| `lf_copy_media` / `lf_import_media` | `gn_mvs_save_export_v1` / `gn_mvs_save_import_baseline_v1` | Map the 65,536-byte battery SRAM span, identity `glueyneo-mvs-sram-v1`; `guest_generation` from save query dirty/generation. **Save-topology extension**: no durable-save receipt/ack lifecycle, no historical-vs-preserve-current SRAM policy, no native GNSV envelope in libfuturo. The host owns the envelope/ack; add a receipt/ack API if the consumer needs the same durability guarantee. |
| `lf_create` / `lf_destroy` | `gn_create` / `gn_destroy_checked_v1` | **Lifecycle-policy extension**: checked destroy requires host work resolution; libfuturo `lf_destroy` has no policy parameter. Document the host precondition or add a policy. |
| `lf_status` | `gn_status` / `gn_mvs_save_reason` / `gn_state_reason` | Map coarse statuses (`OK`, `INVALID_ARGUMENT`, `UNSUPPORTED`, `LIMIT_EXCEEDED`, `BUFFER_TOO_SMALL`, `RESOURCE_EXHAUSTED`); **error-detail extension** for actionable save/state reasons. |

### Required libfuturo-side extensions (name explicitly)

1. **BIOS slot / multi-span load** — the current `lf_load_request` carries one content span and no BIOS; Glueyneo's raw MVS ZIP route needs `neogeo.zip` plus the game ZIP.
2. **Multi-region media** — the native core expects up to 8 role-tagged regions; the provider adapter can own ZIP parsing, but libfuturo must express the role set or explicitly delegate it to the adapter.
3. **Input ports** — 20-bit MVS mask fits, but port/device identity is absent; document the profile layout or add per-port records.
4. **Cadence / MVS tick** — `frame_rate_numerator/denominator` can carry `15625/264`; `lf_time_unit` lacks a 12 MHz tick for `core_ticks`.
5. **Save topology** — one media span is not enough to express GNST snapshots, GNSV durable-save receipt/ack, raw SRAM, and historical-vs-preserve-current policies.
6. **Video format** — XRGB8888 is absent; add it or document a provider-side conversion.
7. **Error detail** — coarse `lf_status` cannot carry Glueyneo's save/state reasons.
8. **Lifecycle policy** — checked unload/destroy host-work resolution has no `lf_*` equivalent.

### Out of scope (separately scoped libfuturo work)

- Actual adapter implementation (`src/glueyneo_adapter.c`), profile dispatch in `src/synthetic.c`, `src/libfuturo_internal.h` declarations, CMake option/source registration, installed consumer/fixture, and `cmake/ExpectGlueyneo*.cmake` acceptance.
- BIOS/multi-region load extension implementation, input-port mapping, cadence, save-topology extension, and paired launch/play/return acceptance.
- Any libfuturo source change; Phase 10 is read-only there.
- Commercial-media qualification through libfuturo; Linux/browser/hardware claims.

### Existing libfuturo docs/adapters to link

- `docs/contract.md` — shared lifecycle/input/time/host/snapshot obligations.
- `docs/coordination/next-milestone-ecosystem-context.md` — already names GlueyNeo as a sibling with package-consumer/continuation evidence and lists BIOS+ROM, richer input/ports, indexed color and regional-rate gaps (lines 25, 33).
- `docs/nesturbator-profile.md` and `src/nesturbator_adapter.c` — closest adapter/profile pattern.
- `docs/muhtari-profile.md` — BIOS/optional-media and richer-device input example.
- `src/libfuturo_internal.h` and `src/synthetic.c` — exact registration points.
- `include/libfuturo/libfuturo.h` — pinned interface.

Do not add a private libfuturo repository URL to the handoff; cite `libfuturo@3986194f:<path>` unless the repository is confirmed public.

## Architecture Patterns

### System Architecture Diagram

```
Release source (accepted dev commit)
        |
        v
Public release tree (tracked SOURCE_PATHS + version bump + rights rebind)
        |
        v
release_manifest.py build (macOS arm64, static Release install)
        |
        +--> glueyneo-source-<v>.tar.gz
        +--> glueyneo-sdk-<v>-macos-arm64.tar.gz
        +--> glueyneo-player-<v>-macos-arm64.tar.gz
                 |
                 v
        check_package.verify_player_bundle (layout/hashes/dlopen/deps)
                 |
                 v
        GitHub prerelease (raw .dylib/.info + archives + INSTALL.md + SHA256SUMS)
                 |
                 v
        anonymous curl download -> shasum -c SHA256SUMS
                 |
                 v
        isolated RetroArch config root (cores/, info/, system/)
                 |
                 +--> public GNFX route: startup/input/screenshot/exit
                 +--> public sound route: --max-frames + --record WAV -> audio/progress/exit
                 |
                 v
        public-safe DEL-08 receipt (release/core/info/config/frontend/fixture identities)
                 |
                 +--> tracked 10-DEL08-REPORT.md
                 +--> ignored private-evidence binding manifest (Phase 08/09 receipt hashes)
```

### Recommended Project Structure (new/changed files)

```
docs/
├── libfuturo-handoff.md          # NEW: pinned provider handoff
├── releasing.md                  # UPDATE: interim player-prerelease procedure
├── first-play.md                 # UPDATE: labeled prerelease + current install wording
└── testing.md                    # UPDATE: link to handoff
tools/
├── player_prerelease.py          # NEW (recommended): public release tree/build/verify/publish
└── verify_delivered_player.py    # NEW (optional): download/install/run orchestrator
tests/
├── consumers/
│   ├── check_package.py          # UPDATE: README claims/lists if prerelease wording changes
│   └── test_release_consumer.py  # EXISTING: PlayerArchiveTests gate
├── libretro/
│   ├── retroarch_smoke.py        # UPDATE: delivered-player route + delivered info catalog
│   └── test_retroarch_smoke.py   # UPDATE: delivered-route tests
└── workflow/
    └── test_public_content.py    # UPDATE: include new doc if content-scanned
```

### Pattern 1: Public release tree from tracked source paths

**What:** Copy only tracked files under `release_manifest.SOURCE_PATHS` into a fresh repo, set the prerelease version, commit a public root commit, rebind rights/provenance rows, then build from that commit.
**When to use:** Every interim player prerelease that must not publish private planning/evidence history.
**Example:**
```python
# Source: tests/consumers/test_release_consumer.py:34-61 (existing helper)
copy_release_fixture(ROOT, release_repo, include_git_attributes=True)
# then set .release-please-manifest.json to the chosen version
# then rebind docs/rights-inventory.md and tests/fixture/rights-manifest.json
```

### Pattern 2: Isolated installed-core catalog

**What:** Copy the exact delivered core/info into `work/cores` and `work/info`, set `libretro_directory`/`libretro_info_path`, validate exact bytes, and launch RetroArch with that config.
**When to use:** Proving the installed layout without touching the user's real RetroArch directories.
**Example:**
```python
# Source: tests/libretro/retroarch_smoke.py:9013-9044, 9099-9100
core = work / "cores/glueyneo_libretro.dylib"
info = work / "info/glueyneo_libretro.info"
config.write_text(
    f'libretro_directory = "{core.parent}"\n'
    f'libretro_info_path = "{info.parent}"\n',
    encoding="utf-8",
)
```

### Pattern 3: Frontend WAV capture for audio/progress

**What:** Enable RetroArch's WAV recorder, run a bounded frame count, and validate the recorded callback PCM.
**When to use:** Audio/progress evidence for the delivered production core, which has no observation logs.
**Example:**
```python
# Source: tests/libretro/retroarch_smoke.py:7854-7876, 8189-8215
config.write_text('record_driver = "wav"\n'
                  f'recording_output_directory = "{captures / "recordings"}"\n'
                  'audio_enable = "true"\n'
                  'audio_mute_enable = "false"\n', encoding="utf-8")
command = [retroarch, "--verbose", "--config", config, "-L", core, content,
           "--max-frames=240", "--record", wav_path]
```

### Anti-Patterns to Avoid

- **Publishing from the dev branch:** exposes private planning/evidence history and fails the release-tree rights closure.
- **Treating `release.yml` as the player-prerelease publisher:** it publishes a normal three-platform release from `main`; it is not the `*-player.1` shape.
- **Using `-L <full core path>` without the info path:** does not prove the installed `cores/` + `info/` layout.
- **Using `verify_player_bundle` as the frontend proof:** it is a dynamic-link/metadata check, not actual RetroArch startup.
- **Using the observation core for delivered audio:** the delivered artifact is the production core; use the WAV recorder instead.
- **Copying private media hashes/paths into tracked docs:** bind receipt SHA-256s and the non-sensitive identity subset instead.
- **Running `verify_player_bundle` for the Linux `.so` on macOS:** `otool` cannot inspect ELF.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Release archive packaging | New tar/gzip code | `tools/release_manifest.py` | Deterministic archives, safe extraction, member validation, player manifest. |
| Player bundle verification | New dlopen/metadata checks | `tests/consumers/check_package.py::verify_player_bundle` | Exact layout, hashes, info identity, self-contained dependencies. |
| Frontend launch/cleanup | New RetroArch driver | `tests/libretro/retroarch_smoke.py` | Qualified pinned frontend, input, screenshots, WAV, cleanup. |
| WAV parsing | New RIFF parser | `parse_frontend_audio_capture` | Pinned RetroArch 56-byte header, nonzero PCM, bounds, ownership. |
| Input injection | New CGEvent code | `inject_key` / `preflight_keyboard_posting` | Existing macOS event-access handling and key bindings. |
| Private receipt validation | New receipt checker | `qualify_local_boot.py` / `qualify_local_lb2.py --validate-receipt` | Existing source/config/artifact identity checks. |
| Docs/rights gate | New scanner | `tools/verify_playable.py --check-docs`, `tools/public_content.py`, `tools/verify_sdk.py` | Existing rights/provenance/link checks. |
| GitHub release API | New HTTP client | `gh` CLI / `tools/release_state.py` | Existing auth, download, draft validation. |
| libfuturo adapter | Implement it here | Docs-only handoff | Out of scope; libfuturo owns the adapter/registration. |

**Key insight:** The hard parts of this phase are identity and provenance, not new emulation or new frontend code. Reuse the existing release, harness, audio and receipt validators; add only the thin delivered-artifact orchestration and the handoff document.

## Common Pitfalls

### Pitfall 1: No macOS player artifact exists yet
**What goes wrong:** The plan assumes a published macOS player tarball can be downloaded and verified; none exists.
**Why it happens:** All player prereleases are Linux x86_64; the macOS player lane in `release.yml` was added after the last release run.
**How to avoid:** Make macOS artifact production/publication an explicit first wave; gate the DEL-08 route on the published tag/assets.
**Warning signs:** `gh release view <tag>` shows only Linux assets; the player tarball name is `*-linux-x86_64.tar.gz`.

### Pitfall 2: Release-tree rights closure fails after squash
**What goes wrong:** A public root commit’s `docs/rights-inventory.md` rows cite dev commits that do not exist in the release history.
**Why it happens:** The public release tree is a root commit; the rights inventory was written for the dev history.
**How to avoid:** Rebind first-party rows and nested fixture rows to the release commit(s); run the release-tree public-content/docs gate before publishing.
**Warning signs:** `history-absent`/`unresolved revision`/`rights-path-set` failures in the release tree.

### Pitfall 3: README/`--check-docs` contract conflict
**What goes wrong:** Updating the README to mention the prerelease breaks `verify_playable.py --check-docs` or `check_package.py`.
**Why it happens:** Both require the exact phrase “no released Libretro core/info package.”
**How to avoid:** Update the README and the two checks together, or preserve the exact substring with a stable-use qualifier.
**Warning signs:** `player documentation` / `README is missing a current scope or publication claim`.

### Pitfall 4: Installed core/info not actually exercised
**What goes wrong:** The route launches a full-path core and never uses the installed `cores/`/`info/` layout.
**Why it happens:** `-L <path>` bypasses cores-dir discovery; the info file may be ignored.
**How to avoid:** Use the isolated catalog with `libretro_directory`/`libretro_info_path`; prefer `-L glueyneo_libretro` if the bounded probe passes; verify exact info bytes.
**Warning signs:** No `[Core info]`/`libretro_info_path` evidence; the core path is outside the installed `cores/` dir.

### Pitfall 5: Silent audio capture
**What goes wrong:** The WAV file is empty or silent; audio/progress evidence fails.
**Why it happens:** Audio disabled, wrong driver, recorder not finalized, or the fixture produced no PCM.
**How to avoid:** Reuse the recorder config; require nonzero PCM; let the process exit normally; parse with `parse_frontend_audio_capture`.
**Warning signs:** `frontend audio capture is silent` / `one complete nonempty recording is required`.

### Pitfall 6: Private identity leakage
**What goes wrong:** Tracked docs/receipts contain commercial media hashes, absolute paths, or captures.
**Why it happens:** Copying receipt fields wholesale.
**How to avoid:** Record receipt SHA-256s and the non-sensitive source/build/frontend/config subset; keep the full binding manifest ignored.
**Warning signs:** Absolute `/Users/...` paths, game/BIOS hashes, or capture paths in tracked files.

### Pitfall 7: Rights/provenance drift
**What goes wrong:** Editing `README.md`, docs, harness or checks changes the frontend phase source identity; the rights gate fails.
**Why it happens:** `tools/verify_sdk.py` enumerates the frontend phase source paths and `tests/fixture/rights-manifest.json` binds them.
**How to avoid:** Refresh the rights/provenance rows after the final source edits; run the gates on the committed tree.
**Warning signs:** `rights-path-set`, stale digest, or source identity mismatch.

### Pitfall 8: macOS dylib non-system dependency
**What goes wrong:** The delivered dylib links a Homebrew library and fails `verify_player_bundle`.
**Why it happens:** Building with a non-system toolchain or environment.
**How to avoid:** Use AppleClang/system libraries; run `check_core_self_contained`; inspect `otool -L`.
**Warning signs:** `/opt/homebrew/...` or `/usr/local/...` in the dylib dependencies.

### Pitfall 9: Quarantine/unsigned dylib
**What goes wrong:** A browser-downloaded dylib is quarantined and may not load.
**Why it happens:** The core is unsigned/not notarized.
**How to avoid:** Download via CLI for the proof; document `xattr -d com.apple.quarantine` as a local recovery; do not claim notarization.
**Warning signs:** Gatekeeper/quarantine messages on first load.

### Pitfall 10: Linux artifact verified with macOS tooling
**What goes wrong:** `verify_player_bundle` on the Linux `.so` fails or gives meaningless results on macOS.
**Why it happens:** `core_dependencies` uses `otool` on Darwin.
**How to avoid:** Verify Linux download/install identity via `SHA256SUMS`, archive layout and member hashes; do not claim Linux runtime.
**Warning signs:** `otool` errors or non-ELF assumptions.

## Code Examples

### Verified release asset shape
```text
# Source: gh release view v0.4.0-player.1 (observed 2026-12-12)
glueyneo_libretro.so
glueyneo_libretro.info
glueyneo-player-0.4.0-linux-x86_64.tar.gz
glueyneo-player-0.4.0-linux-x86_64.tar.gz.sha256
glueyneo-source-0.4.0.tar.gz
glueyneo-sdk-0.4.0-linux-x86_64.tar.gz
INSTALL.md
SHA256SUMS
```

### Verified player archive build call
```python
# Source: tools/release_manifest.py:517-520
player_name, player_sha256 = build_player_archive(
    repo, sdk_root / "static", output_dir, work / "player-tree", commit=commit,
    version=version, source_archive=source_archive,
    platform_name=f"{system}-{machine}")
```

### Verified installed catalog config
```python
# Source: tests/libretro/retroarch_smoke.py:9099-9100
stream.write(f'libretro_directory = "{work / "cores"}"\n'
             f'libretro_info_path = "{work / "info"}"\n')
```

### Verified audio recorder config
```python
# Source: tests/libretro/retroarch_smoke.py:7854-7860
configuration.write('record_driver = "wav"\n')
configuration.write(f'recording_output_directory = "{captures / "recordings"}"\n')
configuration.write(f'recording_config_directory = "{work}"\n')
configuration.write('audio_enable = "true"\n')
configuration.write('audio_mute_enable = "false"\n')
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Build-tree core as delivered proof | Exact published artifact downloaded/verified/installed | Phase 10 | Requires a public macOS artifact and release-tree choreography. |
| Linux-only player prereleases | macOS arm64 player prerelease | Phase 10 | First macOS player publication; binds platform claim. |
| Manual squashed release tree | Repeatable player-prerelease script/runbook | Recommended Phase 10 | Reduces rights/rebinding churn and makes reproduction credible. |
| Dynamic-link metadata as delivery proof | Actual RetroArch startup/input/audio/progress/exit | Phase 10 | `verify_player_bundle` becomes supporting evidence only. |
| libfuturo not mapped | Pinned `lf_*` handoff with explicit extensions | Phase 10 | Makes consumer work explicit without implementing it. |

**Deprecated/outdated:**
- “There is no released Libretro core/info package” as an unqualified README statement: the labeled prerelease changes the context; update the wording and checks together.
- Using the observation core for delivered audio: the delivered artifact is the production core; use the WAV recorder.
- Treating `release.yml` as the player-prerelease publisher: it is the normal release pipeline.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | The macOS arm64 player archive builds cleanly with `release_manifest.py` on this host and passes `verify_player_bundle`. | Release Pipeline Mechanics | First macOS player build may reveal platform/dependency issues; add a focused build/verify gate. |
| A2 | RetroArch 1.22.2 resolves `-L glueyneo_libretro` through `libretro_directory` and loads the installed info. | Delivered-Artifact Route | If it fails, use the full core path + explicit info path (weaker but still installed-layout proof). |
| A3 | RetroArch's WAV recorder captures nonzero production-core PCM with `audio_driver = "null"` and the public sound fixture. | Delivered-Artifact Route | If silent, use the default audio driver or a bounded alternative; do not substitute observer logs. |
| A4 | The release-tree rights rebinding can be executed/automated without changing source bytes or weakening the gate. | Release Pipeline Mechanics | Manual choreography is error-prone; may need a script and independent review. |
| A5 | The CONTEXT publication decision authorizes the Phase 10 `gh release create` step. | Release Pipeline Mechanics | If not, add an explicit `checkpoint:human-verify` before publication. |
| A6 | The final Phase 09 evidence source revision is `af8ad9be`/`ce73ed6d`; the receipts do not embed a commit. | Private Evidence Binding | Binding ambiguity; verify the wrapper/summary and record receipt hashes. |
| A7 | The libfuturo repository is not publicly URL-linkable; cite `libfuturo@3986194f:<path>`. | libfuturo Handoff | If public, add exact blob URLs; if private, do not publish a URL. |
| A8 | The public sound fixture (67 MB) is deterministic and acceptable for the delivered route. | Public Fixtures | Record its generated hash; do not commit it; allow enough disk/time. |
| A9 | The Linux artifact can be verified by digest/archive/member checks on macOS without runtime loading. | Delivered-Artifact Route | `verify_player_bundle` cannot inspect ELF; use alternative checks and do not claim Linux gameplay. |

## Open Questions (RESOLVED)

1. **Exact prerelease version** — RESOLVED: `0.4.1-player.1`. It is the next patch over the latest published `0.4.0-player.1`, does not collide, and is recorded in the release tree and receipts.
2. **Publication authority/checkpoint** — RESOLVED: autonomous publication is authorized for this run by CONTEXT D-01 and the project rule that automated releases are authorized within the selected step. No separate human checkpoint is added. The publish sequence is staged: create a draft release, upload and verify every asset plus `SHA256SUMS`, then publish the prerelease; a failure leaves the draft unpublished.
3. **Script vs runbook** — RESOLVED: a tracked repeatable runbook in `docs/releasing.md`; no new `tools/player_prerelease.py` in this phase. The runbook records the exact commands and the rights-rebind ordering.
4. **`-L` short name vs full path** — RESOLVED: bounded probe first; if short-name resolution fails, fall back to the full installed core path plus explicit info path, and record `catalog_mode` in the receipt.
5. **Production-core WAV capture** — RESOLVED: bounded probe with the delivered core and `audio_driver=null`; if the recorder produces no nonzero PCM, retry with the default audio driver and record the mode. A silent WAV fails the route.
6. **Handoff packaging** — RESOLVED: include `docs/libfuturo-handoff.md` in the source archive and link it from README, `docs/testing.md`, and `docs/sdk-examples.md`; do not extend the SDK archive guide tuple in this phase.
7. **README contract wording** — RESOLVED: preserve the exact `no released Libretro core/info package.` substring with a stable-use qualifier that names the labeled interim prerelease; change the checks only if the wording cannot satisfy both.
8. **Final Phase 09 source binding** — RESOLVED: cite the `ce73ed6d` settled acceptance source and the receipt SHA-256s. `af8ad9be` remains the earlier campaign and is not the final binding.
9. **Video-format extension** — RESOLVED: name XRGB8888 as a required libfuturo extension for fidelity, and note the provider-side RGB24 conversion as the fallback if the interface is not extended.
10. **New release script in `SOURCE_PATHS`** — RESOLVED: not applicable because no script is added. If a helper is introduced later, it must be added to the source archive and rights inventory.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| macOS arm64 | DEL-08 platform | ✓ | macOS 26.6.2 arm64 | — |
| RetroArch | Actual frontend | ✓ | 1.22.2 (Git 69a4f0ea) | — |
| CMake | Release/SDK build | ✓ | 4.4.3 | — |
| Ninja | Optional generator | ✓ | 1.13.2 | CMake default generator |
| AppleClang | macOS build | ✓ | 21.0.0 (clang-2100.1.1.101) | — |
| Python | Harness/tests | ✓ | 3.15.2 | — |
| `gh` CLI | Publish/download | ✓ | 2.106.1; `repo` scope observed | `curl` for anonymous download |
| `curl` | Anonymous download | ✓ | system | — |
| `shasum` | SHA-256 verification | ✓ | 6.02 | `python3 hashlib` |
| `otool`, `codesign`, `xattr`, `spctl` | Dylib/quarantine checks | ✓ | macOS system | — |
| `ffmpeg`/`ffprobe` | Optional media inspection | ✓ | Homebrew | Not required |
| Disk space | Release build/temp | ✓ | ~33 GiB free | Clean temp dirs |
| CPU/RAM | Build | ✓ | 18 CPUs / 64 GB | — |
| GitHub network | Release download/publish | ✓ | observed | — |
| Linux RetroArch | Linux gameplay | ✗ | — | Not required; Linux gameplay not claimed |
| Phase 08/09 private receipts | Private evidence binding | ✓ | present in ignored `local/qualification/` | — |
| libfuturo checkout | HOST-01 source read | ✓ | `3986194fecd41c8e45f7cf0e6d9f2b618898d567` | — |

**Missing dependencies with no fallback:** none for the public route.
**Missing dependencies with fallback:** Linux RetroArch (not required); `ffmpeg` (not required).

## Validation Architecture

> Included because `workflow.nyquist_validation` is not explicitly false.

### Test Framework
| Property | Value |
|----------|-------|
| Framework | Python 3.15.2 `unittest` + CTest/CMake 4.4.3 |
| Config file | `CMakePresets.json`, `CMakeLists.txt` |
| Quick run command | `python3 -B -m unittest tests.libretro.test_retroarch_smoke -v` (or the new delivered-route test class) |
| Full suite command | `python3 tools/verify_sdk.py --suite frontend` + `python3 tools/verify_playable.py --check-docs` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| DEL-08 | macOS player archive builds, contains exact layout/hashes, loads real core | integration | `python3 -B -m unittest tests.consumers.test_release_consumer.PlayerArchiveTests` | ✅ existing |
| DEL-08 | Release asset set + `SHA256SUMS` covers all delivered files | unit/contract | new `tests/workflow/test_player_prerelease.py` or `tests/consumers/test_player_prerelease.py` | ❌ Wave 0 |
| DEL-08 | Anonymous download + digest verification | manual/automated | `curl -fL ... && shasum -a 256 -c SHA256SUMS` | ❌ Wave 0 evidence step |
| DEL-08 | Installed core/info catalog exact bytes and config | unit | new `test_delivered_route_installs_exact_core_and_info` in `test_retroarch_smoke.py` | ❌ Wave 0 |
| DEL-08 | Public GNFX startup/input/exit | actual frontend | new delivered-player GNFX route + receipt | ❌ Wave 0 |
| DEL-08 | Public sound audio/progress/exit | actual frontend | new delivered-player sound route (`--max-frames`, `--record`) + WAV receipt | ❌ Wave 0 |
| DEL-08 | Private Phase 08/09 receipts bound and re-validated | no-launch validation | `validate_retained.py` + `qualify_local_lb2.py --validate-receipt` | ✅ existing |
| DEL-08 | Docs/rights/frontend gates | gate | `python3 tools/verify_playable.py --check-docs`; `python3 tools/verify_sdk.py --suite frontend`; `python3 tests/workflow/test_public_content.py` | ✅ existing |
| HOST-01 | Handoff exists, links resolve, pinned revision | unit/contract | new `tests/consumers/test_libfuturo_handoff.py`; `verify_playable.py --check-docs` | ❌ Wave 0 |
| HOST-01 | Every `lf_*` function mapped; required extensions named | unit | new handoff contract test (parse doc for symbols/sections) | ❌ Wave 0 |
| HOST-01 | No libfuturo source changes | manual/read-only | `git -C <libfuturo> status --short` (expect empty); record `3986194f` | ✅ read-only |

### Sampling Rate
- **Per task commit:** focused unit tests (`python3 -B -m unittest tests.libretro.test_retroarch_smoke -v`, new release/handoff tests).
- **Per wave merge:** `python3 tools/verify_sdk.py --suite frontend` + `python3 tools/verify_playable.py --check-docs`.
- **Phase gate:** full actual delivered route + private no-launch validators + `PlayerArchiveTests` + docs/rights gates; all green before `/gsd-verify-work`.

### Wave 0 Gaps
- [ ] `tests/libretro/retroarch_smoke.py` — delivered-player route (installed catalog, GNFX input/exit, sound `--max-frames`/`--record`).
- [ ] `tests/libretro/test_retroarch_smoke.py` — delivered-route unit tests (exact bytes, wrong core/info, silent audio, missing progress, cleanup).
- [ ] `tools/player_prerelease.py` (recommended) or a tracked release runbook — public release tree, rights rebind, build, verify, publish.
- [ ] `docs/libfuturo-handoff.md` + contract test.
- [ ] `docs/releasing.md` (or new doc) — interim player-prerelease procedure.
- [ ] `README.md`, `docs/first-play.md`, `docs/testing.md` — prerelease/handoff links and current wording.
- [ ] Rights/provenance refresh for changed files (`docs/rights-inventory.md`, `tests/fixture/rights-manifest.json`).
- [ ] Ignored `local/qualification/phase10/private-evidence-binding.json` + tracked report section.

## Security Domain

### Applicable ASVS Categories
| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | No auth surface. |
| V3 Session Management | no | No session surface. |
| V4 Access Control | no | No access-control surface. |
| V5 Input Validation | yes | Bounded ZIP/BIOS parsing, release manifest validation, safe archive extraction, exact SHA-256 checks. |
| V6 Cryptography | yes | SHA-256 via `hashlib`/`shasum`; no hand-rolled crypto. |
| V7 Error Handling/Logging | yes | Bounded error messages; no private paths/media bytes in public logs. |
| V12 Files and Resources | yes | Safe extraction, path containment, size bounds, no symlinks. |
| V14 Configuration | yes | Isolated RetroArch config, no user-directory mutation. |

### Known Threat Patterns for this stack
| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Tampered release asset | Tampering | `SHA256SUMS`, release manifest, anonymous download verification. |
| Path traversal in archive | Tampering | `release_manifest.validate_members`/`safe_extract`. |
| Private data leakage in docs/logs | Information Disclosure | `private_paths.scan_public`, rights gate, no absolute paths/captures. |
| Malicious ZIP/BIOS input | Tampering | Existing bounded parser, pinned identities, public fixtures only. |
| Unsigned/quarantined dylib | Spoofing/Tampering | Document unsigned status; CLI download; no notarization claim. |
| Release publication misuse | Elevation of Privilege | Short-lived token/`gh` auth; explicit checkpoint; no secrets printed. |
| Dependency confusion | Tampering | No new packages; existing pinned tools. |

## Sources

### Primary (HIGH confidence)
- `.github/workflows/release.yml` — triggers, matrix, player asset staging, publish conditions.
- `tools/release_manifest.py` — player archive build, platform map, manifest schema.
- `tests/consumers/check_package.py` — player bundle verification, self-contained dylib check, README claims.
- `tests/libretro/retroarch_smoke.py` — installed catalog, config, `-L`, WAV recorder/parser, cleanup.
- `tests/libretro/test_retroarch_smoke.py` — harness tests.
- `tools/verify_playable.py` — docs/rights/frontend gate.
- `tools/verify_sdk.py` — frontend suite and source lists.
- `CMakeLists.txt` — fixture/CTest registration.
- `include/glueyneo/glueyneo.h`, `src/sdk_private.h`, `src/instance.c`, `src/libretro/libretro_core.c` — native API, timing, audio, video, save topology.
- `libfuturo@3986194f:include/libfuturo/libfuturo.h`, `docs/contract.md`, `docs/coordination/next-milestone-ecosystem-context.md`, `src/libfuturo_internal.h`, `src/synthetic.c` — pinned interface and adapter pattern.
- Observed GitHub release `v0.4.0-player.1` — asset set, tag/commit, `SHA256SUMS`, `INSTALL.md`, player tarball layout, `.info`.
- Observed local environment — macOS 26.6.2 arm64, RetroArch 1.22.2, CMake 4.4.3, AppleClang 21.0.0, Python 3.15.2, `gh` 2.106.1.

### Secondary (MEDIUM confidence)
- `.planning/preparation/2026-12-10-player-prerelease.md` — manual player-prerelease procedure and follow-up.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/08-zip-and-bios-first-play/08-06-SUMMARY.md`, `08-VERIFICATION.md` — Phase 08 source/evidence identities.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/09-last-blade-2-and-safe-progress/09-05-SUMMARY.md`, `09-06-SUMMARY.md` — Phase 09 final acceptance identities.

### Tertiary (LOW confidence)
- Bounded probes for `-L` short-name resolution, production-core WAV capture, and release-tree rights automation are not yet run; treat them as execution checkpoints.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all tools/versions observed locally; no new packages.
- Release pipeline mechanics: HIGH — workflow/helper/source read; published asset set observed.
- Delivered-artifact route: MEDIUM-HIGH — existing harness capabilities verified; three bounded probes remain (short-name `-L`, production-core WAV, release-tree automation).
- Private evidence binding: HIGH — receipt files read and SHA-256s computed; source-revision shorthand ambiguity noted.
- libfuturo handoff: HIGH — pinned header read; mapping and gaps derived from exact structs/enums.
- Pitfalls: HIGH — derived from the existing gates and the macOS artifact gap.

**Research date:** 2026-12-12
**Valid until:** 2027-01-11 for the pinned libfuturo revision and RetroArch 1.22.2; re-check the release tag/asset set and `release.yml` if either changes.
