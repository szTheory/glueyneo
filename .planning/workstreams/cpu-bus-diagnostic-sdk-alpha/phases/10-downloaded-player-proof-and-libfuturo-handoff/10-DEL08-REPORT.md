# DEL-08 delivered-player evidence report

**Phase:** 10 — Downloaded player proof and libfuturo handoff
**Plan:** 10-02
**Evidence date:** 2026-12-12
**Scope:** DEL-08 delivered artifact route and separately bound private commercial-scope evidence. This report separates three evidence classes and makes no claim outside them.

This report records identities, not payloads. It contains no commercial media or BIOS
hash, no absolute path, no capture path and no raw private report path. The full private
identity set is held in the ignored manifest named under "Private evidence binding".

## 1. public-fixture delivered-artifact route

This class is fresh Phase 10 evidence from the exact published macOS arm64 player
prerelease, downloaded anonymously, verified against `SHA256SUMS`, installed into an
isolated owner-only catalog, and run under the pinned RetroArch 1.22.2 frontend with
the public synthetic fixtures.

### 1.1 macOS arm64 release: `v0.4.1-player.1`

- Release tag: `v0.4.1-player.1` (published prerelease, macOS arm64 assets only).
- Release commit: `05a0cc83c230a20a9eea181c6b6344bf2202e807`.
- Anonymous download verification: `SHA256SUMS` covered exactly the delivered asset
  set and every digest matched. The tool never used an authenticated `gh` path.

| Asset | SHA-256 |
|---|---|
| `glueyneo-source-0.4.1.tar.gz` | `cf9714b87aebcec7a79ca3ccd733f333879a8dfe7b26dc35d40a81c2f8689577` |
| `glueyneo-sdk-0.4.1-macos-arm64.tar.gz` | `b1872155251532a25285aeb4f1b4bdd11cf5c0eb5f3e53814d5c49bb3e706fd3` |
| `glueyneo-player-0.4.1-macos-arm64.tar.gz` | `9a00d9315f062e5069bd255b9d2f5231538da095660fbb3442d10eda489f34f0` |
| `glueyneo_libretro.dylib` | `30e876a79a8e897aedeede50e308989e4cde43bd15fbaaec7104c63da7e0e63e` |
| `glueyneo_libretro.info` | `78aacf9cbafa543157f17f44667e2b0da0eeb231bc893fd00ecc2406c57b0fb0` |
| `INSTALL.md` | `b13be546dfe580870c6588faeadac37a5af5e93293d78719f8dad7ec5e1264b7` |

Delivered identity:

| Identity | Value |
|---|---|
| Core | `30e876a79a8e897aedeede50e308989e4cde43bd15fbaaec7104c63da7e0e63e` |
| Info | `78aacf9cbafa543157f17f44667e2b0da0eeb231bc893fd00ecc2406c57b0fb0` |
| Artifact manifest | `88c847ad3dc1382e03d145c5e9b230470d002fd3aeee1fdb916d672853b720b2` |
| Frontend | RetroArch `1.22.2`, `com.libretro.dist.RetroArch`, executable `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65` |
| GNFX configuration | `88f99909199e3b984ba533064025d0cd1ed10a84eb7ae3dc1e425ca53ed08b13` |
| Sound configuration | `8a8979944d02b42c6867bb68a224639a45f16a6c8b0abc11902238d3b19bab00` |

### 1.2 Public GNFX startup/input/exit

- Fixture: `public-playable.bin`, 602 bytes, `59ed3645b156db15e20599ab71f40d416f870472078e8f6751d2174afe7a5cf0`.
- Catalog mode: installed short-name `glueyneo_libretro` resolved through the isolated
  `cores/` + `info/` catalog.
- Neutral marker: `(16, 16, 1)`. Right-Arrow marker: `(135, 16, 1)`. Left-Arrow
  control stayed at `(16, 16, 1)`.
- Startup screenshot `5a15d6104ffcbcc7f69306690e98dfc404957fd05bb15befe42fa86c3e6c9be8`;
  post-input screenshot `d290e1006098e9d26b8d7e48aaa00ba94b388fc96d96083fb870344a11555649`;
  wrong-input screenshot `5a15d6104ffcbcc7f69306690e98dfc404957fd05bb15befe42fa86c3e6c9be8`.
- Exit code 0 with no owned frontend left behind.

### 1.3 Public sound audio/progress/exit

- Fixture: generated GNMV v3 public sound bundle, 67,108,976 bytes,
  `79c375c69fb18693be07ab1ccfd2eecb84ad045d759db21d438f4327751c7ea4`.
- Bounded run: 240 frames with the null audio driver; no audio-driver retry was needed.
- Recorded PCM: 48 kHz stereo, 194,639 sample frames, 251,398 nonzero samples, peak
  sample 2911.
- PCM `6d3be676e1761473df74c24ee607d6621103211a9819dc7d46b87d1b8532fdcf`;
  WAV `8470aaa987f5f8a4250d5507aaf1d8d979c7ae35876c5506df466f71cc6836b1`
  (778,612 bytes); end screenshot
  `4ab604e37f4ed0a46c3a833d357d32b63c4ffdeaf8c95f12967c913028835c18`.
- Exit code 0 with no owned frontend left behind.

### 1.4 Linux x86_64 identity: `v0.4.0-player.1`

The Linux identity is verified against the distinct existing published
`v0.4.0-player.1` release, not the macOS `v0.4.1-player.1` release. This host published
no Linux assets for `v0.4.1-player.1`; the Linux x86_64 artifact remains the Steam Deck
path.

- Release tag: `v0.4.0-player.1`; version `0.4.0`; release commit
  `dd1bf8c7f6115c6cef798e725e07684ca3302c5a`.
- `runtime_claim`: `none`. The `.so` was never loaded; no runtime loader, `otool` or
  gameplay claim was made. The receipt records `unverified: Linux runtime loading and
  gameplay are not claimed`.

| Linux asset | SHA-256 |
|---|---|
| `glueyneo-source-0.4.0.tar.gz` | `f7e2b0fa2a44254249de6aa0a157336b856fad845e8dcf2904a1a8818023e24d` |
| `glueyneo-sdk-0.4.0-linux-x86_64.tar.gz` | `6c6f017fd07cc888f4fc123f7a9532a048d2975f100e28458d1fbf927b0807be` |
| `glueyneo-player-0.4.0-linux-x86_64.tar.gz` | `7541fd83082f33c574a6119f936d6ae09eb15d903325ef4406aea886d37475a1` |
| `glueyneo_libretro.so` | `9a520d383f0825dedd55b31697f4030015c8cf908ed8539071ae970339e428cc` |
| `glueyneo_libretro.info` | `57f5fc22655acb2d177d6e02cbf58ae05985a67d4fedc3df924acb5a410a6ecb` |
| `INSTALL.md` | `2c4fb5c4747537f8db19ef5952406fb6db94fe7969d652f2965293551e1a058b` |

Linux archive/member identity:

| Identity | Value |
|---|---|
| Core | `9a520d383f0825dedd55b31697f4030015c8cf908ed8539071ae970339e428cc` |
| Info | `57f5fc22655acb2d177d6e02cbf58ae05985a67d4fedc3df924acb5a410a6ecb` |
| Artifact manifest | `0e54fe14e25f9f6161ddae8ef1730be2e4584be77e9311653f4cb43da277f7e0` |

The archive manifest declared `platform: linux`, `architecture: x86_64`,
`configuration: Release`, version `0.4.0`, the exact source archive identity and ten
members; every member digest matched. The raw `.so` and `.info` downloads matched their
archive members.

## 2. private commercial-scope evidence

This class binds the retained Phase 08 and Phase 09 private commercial-media receipts by
exact identity. It is not a public-fixture result and it is not a re-run. The receipts
themselves, with their media/BIOS hashes, absolute paths and captures, remain ignored.

### 2.1 Phase 08 retained receipt

- Receipt: `local/qualification/phase08-zip-3c86a36a3c1745db8c0a089fc4c5d5c9.json`.
- Receipt SHA-256: `16ca937169dd94fef6b483c2b7ab262abaf2231a5e560506d79d8fa84e66deed`.
- Status `complete`; `identity_binding_status` `pass`; `content_route` `zip`.
- Source revision `3eea675d42ee137c2b53173a9ea3c81b415b600b`.
- Core `c066cf233756eee1ab5cfaea1f14a9a10acef2725f964eb2cc008264a009fb9b`.
- Frontend `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65`.
- Configuration `828248da137901f991055bf155df6d8c6699f9fe75dc7604cdb10f2108abefb4`.
- Run nonce `921f888103d0f1850be604f57f7ec531`.

### 2.2 Phase 09 retained receipts

| Evidence | Receipt (relative, ignored) | SHA-256 |
|---|---|---|
| Input compatibility | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-input-compat/lb2-input-compatibility.json` | `6edfd1f5d162ff4a48cf0cfb04df6584e30c6f4c759b87d45106ec7adec01fe8` |
| Route | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-route/lb2-route.json` | `38ead26be2e27af6d37bf535a742df10911cc865768129028cff21ae00adc0dc` |
| Audio | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-audio/lb2-audio.json` | `4edeac8e50d79a168e662f96fec770e619963d9b3a2713d480b39e8a23365a3c` |
| Continuation | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-audio/lb2-fresh-continuation.json` | `654e5634c5b20af5d0cabfaacf0f028b62e88485918c61b4a4059026306d1655` |
| Policies | `local/qualification/phase09/current-20261212T154046Z-4ba4fb87a244-audio/lb2-fresh-policies.json` | `59ae2f037acbdd58ff11e6146904c4e61a7560ce6261ba11f3dcb83de15e5624` |

Shared non-sensitive identity subset:

| Field | Value |
|---|---|
| Witness | `09524ad521fbfec9b9f663e1acaf9ac7aa66d53e2d7b8edd3d921e0e1ed742d0` |
| Ordinary core | `5b625aae58b2a4e138a7781140f35408735281c44ab518fd974d301d98c174ff` |
| Observed core | `b9d97b75cf0a241abdf904ad0b4781797d0d63923e0065e7c53c21b6ec4a310d` |
| Frontend | `ed90b54434a2899de0ddbfed59f335255fb462c8691bd970a1a761ebb5656d65` |
| Importer | `b4a717202d18b9b1304cd64615c94d575927f8e1f2eb4aec093dc1b3f730ce81` |
| Route tool | `3cb971a60706c490e40d438c255af55f7ddeb129be1676b9a6ca473a42c8e275` |
| Route configuration | `a739b6ea0b62900790a6c8f157d83811edd3451801008fd15982c6806797db3e` |
| Audio configuration | `a6772af1e342f10cca49480237b995f43cc8e2a07fab0c89d1b1665dcb690d2a` |

### 2.3 Binding source

The settled acceptance source is `ce73ed6d8a2506806e2fab0758ce29a7c95e7e7a`: the
final `--validate-receipt` pass at that commit. The earlier campaign provenance
`af8ad9be1b3c02ad0750795ca8409b1bcd13bed2` is the wrapper completion's
`source_revision`; it is earlier campaign provenance only and is never the binding. The
receipts do not embed a commit, so this report does not invent one.

### 2.4 Fresh-copy revalidation

The five strict Phase 09 validators ran on rebound fresh copies under
`local/qualification/phase09/phase10-copies-*`, not on the retained directories. The
rebinding rewrote only path-derived fields and their derived hashes: the manifest
`output_dir`/`shared_screenshot_directory`, the receipt screenshot/route-manifest
references, the Task-01 binding paths and manifest hash, the copied log/override absolute
path prefixes, and the fresh-state scene/report identities. Media, core, frontend,
configuration, route, status and outcome identities were not altered. All five validators
exited 0:

| Mode | Outcome |
|---|---|
| `input-compatibility` | `pass` |
| `route` | `pass` |
| `audio` | `pass` |
| `continuation` | `pass` |
| `policies` | `pass` |

The retained receipt SHA-256s above remain the binding; the fresh copies are disposable
private revalidation evidence.

## 3. unverified

This class records what was not proven.

### 3.1 Phase 08 retained validator is unavailable

The Phase 08 retained validator is recorded as `unavailable`, not a pass. Running the
exact command
`PHASE08_REPORT=local/qualification/phase08-zip-3c86a36a3c1745db8c0a089fc4c5d5c9.json PYTHONPATH=. python3 -B build/phase08-06/validate_retained.py`
exits 1 at `assert core is not None` because
`_current_frontend_core(observations=True)` returns None when
`_frontend_core_build_is_fresh(build/local-frontend-observations-release)` is false:

- `cmake -P CMakeFiles/VerifyGlobs.cmake` reports `GLOB mismatch!` and changes the
  verify-globs stamp.
- 13 configure inputs are newer than `build.ninja`, including `CMakeLists.txt`,
  `include/glueyneo/glueyneo.h`, `src/instance.c` and
  `src/libretro/libretro_core.c`.
- `experiments/owned_cpu/cpu.c` is newer than the core.
- 15 object dependency edges are newer than their objects.

The retained receipt remains bound by SHA-256
`16ca937169dd94fef6b483c2b7ab262abaf2231a5e560506d79d8fa84e66deed` and the unchanged
core `c066cf233756eee1ab5cfaea1f14a9a10acef2725f964eb2cc008264a009fb9b`. Rebuilding at
the current source would change the core hash and break the retained receipt identity, so
the build was not refreshed. The Phase 09 validators carry the Last Blade 2 revalidation.

### 3.2 Unavailable or unqualified outcomes

- No Phase 08 pass is claimed; the retained validator is `unavailable` as recorded above.
- No private commercial scope was re-run for Phase 10. The receipts are bound by
  identity only.
- Linux x86_64 gameplay, Linux runtime loading and Steam Deck qualification remain
  unqualified. Only download, archive and member identity were verified.
- The `v0.4.1-player.1` release published macOS arm64 assets only; no Linux asset exists
  for that tag.
- The public-fixture route is not a substitute for the private commercial scope, and the
  private scope is not a substitute for the public-fixture route.
- No Windows, browser, hardware or notarization claim is made.

### 3.3 Source archive handoff exclusion

The `v0.4.1-player.1` source archive excludes `docs/libfuturo-handoff.md` because that
archive was built in wave 1 from the release commit before the handoff document existed.
The official v0.3 release source archive includes `docs/libfuturo-handoff.md` because
`docs` is in `release_manifest.SOURCE_PATHS`; this report does not claim the prerelease
source archive contains the handoff.

## Private evidence binding

The full private identity set — commercial media and BIOS hashes, absolute paths,
capture paths and raw private report paths — is held in the ignored manifest
`local/qualification/phase10/private-evidence-binding.json`, whose SHA-256 is
`80a5bf2fe4706ecf2528bfdddcc8334f33f946c9da7fe78ee932272b53575e9f`.

That manifest also records each retained receipt's relative path, SHA-256 and status, the
Phase 08 `unavailable` outcome, and each of the five Phase 09 validator outcomes with its
copy root, manifest SHA-256 and output directory. None of those private values appears in
this tracked report.

## Reproduction

```sh
# macOS delivered-artifact route (fresh evidence)
python3 tools/verify_delivered_player.py --release-tag v0.4.1-player.1 --version 0.4.1 \
  --platform macos-arm64 --gnfx <public-playable.bin> \
  --output-dir <fresh-dir> --receipt <ignored-receipt>

# Linux x86_64 identity only (no runtime load, no gameplay claim)
python3 tools/verify_delivered_player.py --release-tag v0.4.0-player.1 --version 0.4.0 \
  --platform linux-x86_64 --verify-platform-identity \
  --output-dir <fresh-dir> --receipt local/qualification/phase10/delivered-linux.json

# Phase 09 strict validators on rebound fresh copies
ROOT=$(cat local/qualification/phase10/phase09-copy-root.txt)
for mode in input-compatibility route audio continuation policies; do
  python3 tools/mvs/qualify_local_lb2.py --mode "$mode" \
    --input-manifest "$ROOT/$mode-manifest.json" --output-dir "$ROOT/$mode" \
    --validate-receipt
done
```
