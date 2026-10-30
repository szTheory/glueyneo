# Release and player path check — 2026-10-30

## Owner steering

During next-milestone scoping, the owner clarified that they already have
RetroArch and want to load the existing core now. They also want GitHub releases,
CI/CD, download/install and ordinary play pathways exercised and made easy to
use. First-play access must not wait for broad compatibility expansion. Carry
this priority into requirements: release/download/install/load/feedback is a
product path with observable consumer evidence, not merely configured automation.
This does not auto-start a later named GSD step or publish another release.

## Fresh checks

Connected GitHub read-only API queries on 2026-10-30 confirmed:

- [Latest release v0.2.3](https://github.com/szTheory/glueyneo/releases/tag/v0.2.3)
  was published 2026-10-29 at 22:02:15 UTC, not draft/prerelease. Its source is
  `d030ad1125610fb80ed829bdb3157e589289b53b`. It has Linux x86_64, macOS arm64
  and Windows x86_64 SDK archives, the source archive and release manifest.
- The latest [CI run](https://github.com/szTheory/glueyneo/actions/runs/40959180518)
  and [Release run](https://github.com/szTheory/glueyneo/actions/runs/40959180494)
  both completed successfully at that public source. Earlier cancellations
  remain history. These statuses are fresh observations; no workflow was rerun.
- Local `docs/releasing.md` and `.github/workflows/release.yml` describe/build
  the existing source-bound staging, downloaded-consumer and final publication
  path. The documentation contains historical pre-publication prose; the live
  release and current closeout own publication status. Do not rebuild this
  machinery from scratch or infer that installing the player core is already
  the qualified downloaded SDK consumer check.

The GitHub connector cannot download binary assets. A bounded anonymous HTTPS
download obtained the exact public macOS SDK archive into ignored
`build/player-release-v0.2.3/`. Its 983,124 bytes matched the release API digest
`45a6ec090b50d6f073b470ba8d9aad0c88cceda87f151675a017c0a2d36afbf8`.
Only the chosen regular archive member was copied to the convenient core path:

```text
build/player-release-v0.2.3/glueyneo_libretro.dylib
```

Original member:
`glueyneo-sdk-0.2.3/shared/lib/libretro/glueyneo_libretro.dylib`.
Core SHA-256:
`a06bdc8c9abad8acfa08afa7e68e6259a98a2ecb5e7f19a80bcbaae25df7b86f`.
The archive also contains the static-install core, but no `.info` file.

The downloaded core loaded successfully through the local dynamic linker.
`retro_get_system_info` reports Glueyneo, version `0.1`, extensions `bin|gnmv`.
This metadata version is distinct from the release tag; reconcile identity
presentation during delivery work without treating the string alone as a broken
binary. The installed RetroArch executable exists and contains arm64 and
x86_64 architectures. A separate existing Release build core also passed the
same dynamic-loading/metadata probe; its freshness was not established as a
replacement for the public artifact.

## What the user can do now

Install the downloaded `.dylib` through RetroArch's Load Core → Install or Restore
a Core flow, then select it under Load Core. The alternative is copying it into
the Cores directory shown in Settings → Directory. See the primary
[Libretro core-installation guide](https://docs.libretro.com/guides/download-cores/),
inspected 2026-10-30. This is a manual core install; presence in the Online
Updater is not established.

Loading this core does not require a game. Playing the selected commercial game
still requires the matching normalized `.gnmv` content described in the
[readiness report](2026-10-30-commercial-spotcheck-readiness.md). No media folder
has been supplied. Do not silently select or search earlier private inputs.

## Remaining work and evidence limits

No RetroArch GUI, game or core initialization/session ran in these fresh checks.
The dynamic-load/metadata probe is not a frontend startup or gameplay pass.
No CI rerun, new release, installation into the user's RetroArch directories,
runtime change or commercial-media operation occurred.

The private local receipt is
`build/player-release-v0.2.3/download-check.json`; the archive and convenient core
are ignored build outputs. This note retains public asset/member/digest identities
so the download can be reproduced after deleting build output. The core must be
downloaded again if the file is absent; do not point a user at a missing file.

The next milestone proposal remains pending in
[the recommendation](2026-10-30-player-first-milestone-recommendation.md).
Prioritize a tested release-to-RetroArch happy path and concise instructions
early, then the selected commercial cohort and core-side Playstead handoff.
Keep the active GSD command and workstream; no additional approval is needed to
retain this explicit steering during requirements work.
