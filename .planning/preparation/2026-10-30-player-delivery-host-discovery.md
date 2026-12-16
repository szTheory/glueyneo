# Player delivery and host discovery — 2026-10-30

Status: bounded read-only discovery for the pending player-first milestone. The latest owner steering prioritizes ordinary ZIP/BIOS loading and personal RetroArch gaming as soon as useful, then Playstead. This note recommends requirements and sequencing; it allocates no phase, approves no milestone, authorizes no Playstead changes and reports no new runtime result. No emulator, build, hosted workflow, release or network mutation ran.

## Evidence and ancestry

- Glueyneo source inspected at `689d2e480bd5a5da084e2f8c744c34f4eeaf7754`: `CMakeLists.txt:254–283`, `src/libretro/libretro_core.c:513–530`, `.github/workflows/{ci,release}.yml`, `tools/{release_manifest,verify_sdk}.py`, `docs/releasing.md`. Paths without a sibling prefix refer to Glueyneo.
- [Release-player-path check](2026-10-30-release-player-path-check.md), recorded 2026-10-30, owns fresh read-only GitHub release/CI observations and a separate bounded binary download/dynamic-load check. I read that evidence, without rerunning it. It records public v0.2.3 at `d030ad1125610fb80ed829bdb3157e589289b53b`, successful historical CI/release, archive digest agreement, successful dynamic loading and missing `.info`. These are distinct from RetroArch initialization/gameplay and from the later local source.
- Playstead source inspected read-only at `36830ad3125fd175a7ab8106fe49d9dc326a46e7` (commit dated 2026-10-30 10:49:28 -04:00). Paths below beginning `../playstead/` refer to that sibling. `AGENTS.md`, adapter/catalog/pin/installer/capability/state sources, `GameRowView.swift` and `STATE-SUPPORT.md` have relevant uncommitted edits; additional controller/runtime files are untracked. HEAD does not identify those dirty bytes. Conclusions describe the inspected worktree and must be rechecked before implementation/pinning.
- Reused [Muhtari integration research](2026-10-30-muhtari-integration-lessons.md) and [player research](2026-10-30-muhtari-player-lessons.md); no repeated broad sibling survey. Playstead's `AGENTS.md` and `.planning/seeds/SEED-040-atari-7800-muhtari-play-and-progress.md` explicitly retain the external-host/native-host distinction and require separate scope placement. Its seed is intent, not delivered support.

No private media, local credentials or certificates were inspected. Existing sibling changes were preserved. External URLs in inherited evidence are provenance, not newly repeated live checks.

## The earliest useful deliverable

Recommend a **release-to-RetroArch player slice** alongside the first useful loading improvement. A user should obtain the current core, identify it, install it, provide the selected game ZIP and required BIOS input, receive an actionable rejection or reach supported gameplay, then find controls and save/recovery locations. This should precede broad compatibility and actual Playstead work. The current content boundary is normalized GNFX/GNMV, so ZIP convenience requires implemented normalization/validation rather than merely adding `zip` to metadata. Exact selected inputs and profile limits remain owned by the [readiness report](2026-10-30-commercial-spotcheck-readiness.md).

The downloaded v0.2.3 core is already available inside the macOS SDK's `shared/lib/libretro/` path and dynamically loads; absence of a standalone player archive does not mean absence of a core. It has no `.info`, and reports `library_version="0.1"`. Treat these as discoverability/identity work, not proof of a broken binary. Do not make the user rebuild an SDK solely to obtain the existing release core. [Release-player-path check; source `retro_get_system_info`]

| Acceptance requirement | Cheapest useful proof | Limitation to retain |
| --- | --- | --- |
| Published artifact is identifiable and installable | Consume the exact downloaded archive; verify trusted manifest/digests; extract only expected regular members; install into a disposable RetroArch layout | Build-tree loading does not prove release bytes; metadata version is not an authenticity check |
| Player metadata is present and honest | Ship/install matching core `.info`; check basename/path, supported content and firmware declarations against the loader and README | `.info` presence alone does not prove RetroArch discovery or gameplay; do not imply arbitrary ZIP/AES support |
| Version/source relationship is understandable | Derive package-facing version presentation from the existing release source where appropriate; record source/artifact identity in delivery evidence | API, ABI, behavior, GNST and GNSV compatibility identifiers remain separate; avoid a second version authority |
| Instructions work | Consume the README's exact download/extract/load steps against the candidate archive and test missing/wrong artifact cases | Keep advanced SDK commands in existing guides; no repeated owner setup task |
| Installed core responds | Reuse original public-fixture host smoke with expected output, actual delivered input and orderly unload/exit on the claimed host | Dynamic-link metadata probe and callback harness are supporting evidence, not an actual frontend pass |
| ZIP/BIOS path is useful | Validate the selected loading slice with synthetic malformed/missing-input controls and separately scoped private ordinary play | Public fixture startup cannot qualify the commercial set or provide its BIOS |

A dedicated small player archive containing core, `.info` and notices is a good usability candidate. Its strongest alternative is keeping the SDK archive and giving exact extraction instructions. Choose the smallest packaging change that passes an actual fresh-consumer path; a new installer or package-manager dependency is unnecessary. If adding an asset, update the existing exact asset inventory and manifest checks coherently. Incremental release means shipping a useful tested loading slice before later profile breadth, through the same protected publication process. [Source CMake install target; release workflow stage/consumer/publication jobs; docs/releasing]

## CI and publication: extend the existing consumer

Current CI already classifies changes fail-safe, tests exact PR/source revisions, bounds matrix parallelism, runs release archives/relocated consumers and attaches `verify_sdk.py --suite frontend` once to the existing Linux Clang lane. That frontend suite includes callback, registration and smoke-harness tests; it is not an actual hosted RetroArch GUI run. Reuse it for loader/metadata/README contract regressions and recurring negative controls. [`.github/workflows/ci.yml:20–165`; `verify_sdk.py` frontend registration/CI checks]

The existing release route builds source and platform SDK archives, assembles an exact manifest, stages the complete draft, downloads/hashes staged bytes, runs read-only platform consumers, revalidates before publication, and verifies anonymous published downloads. Trusted staging/publishing authority is separate from untrusted consumer execution. Preserve those controls and retained failure evidence. Update existing consumer code to exercise player members and metadata; do not create a parallel manifest, duplicate build matrix or bypass staged verification to publish sooner. [`release.yml` stage-release, verify-downloaded-release, publish-release, verify-published-release; `docs/releasing.md`]

First implement artifact/dynamic-load/metadata/fixture checks using existing local entrypoints and source-bound consumers. Add actual frontend smoke to an existing suitable lane only after proving input/display access and bounded recurring cost; leave an unavailable lane explicitly unknown. Reuse artifacts instead of rebuilding to answer the same question. No new timing observation was made here, so this note claims no CI speedup. Muhtari's failed actual-input history is the warning against equating local semantics with host delivery; its finite-attempt protocol is not transferred to Glueyneo.

## Playstead: minimal provider handoff, separate consumer work

Current Playstead remains more specific than a general emulator host:

- `AdapterPin.json` pins mGBA 0.10.5, a standalone DMG and mGBA argument/save contracts. `AdapterInstaller.defaultExpand` mounts read-only and copies one app. RetroArch plus a core requires two independently verified artifacts, not a renamed mGBA pin.
- `AdapterCatalog` derives one adapter's content/capability posture from its pin and cartridge declarations. Its current BIOS posture assumes the existing adapter can boot without external firmware; that cannot be copied to Neo Geo.
- `AdapterHost` rechecks executable integrity, renders pin-controlled ROM/save/BIOS arguments and owns child/session cleanup. Input mapping uses mGBA-specific bridges. `GameRowView.play()` currently challenges when a controller **is assigned**, then evaluates readiness and materializes content; older claims that every launch requires an assigned controller should not be repeated.
- `StateSupportMatrix` and `STATE-SUPPORT.md` qualify one managed GB MBC1/8 KiB row, not Neo Geo. `ContinueShelfView` labels the shelf “Recently Played”; manual state history is separate. `CONTINUATION-PROTOCOL.md` retains its own blocked-capability result. None establishes Glueyneo Continue.

These findings come from the dirty Playstead files listed above, not accepted fresh runtime evidence.

Glueyneo's testable core-side handoff should state: exact platform/core/release identities and extraction layout; actual accepted content/profile and ZIP-to-GNMV/BIOS preparation; supported input mapping and frame/audio contract; fixed privacy-safe load/runtime failures; isolated configuration/save/state directories; raw SRAM versus GNST/GNSV/container ownership; supported state operations and limits; graceful quit versus forced-stop uncertainty. Reuse existing docs/header/examples, with a short handoff linking their owners. Do not mint a generalized launch protocol for one consumer. [Glueyneo `ownership-and-errors.md`, `audio-contract.md`, `native-save.md`, `frontend-continuation.md`; prior integration research]

Actual Playstead acceptance requires a separately authorized consumer implementation and paired source/artifact/config identities: library action → supported content preparation → RetroArch/core → expected guest/input response → orderly return, plus the chosen fresh-process persistence/state behavior. Installer/cache/readiness UI, device bindings/focus, process lifecycle and progress custody belong to Playstead. Direct RetroArch success or a written handoff does not close this dependency.

## Adversarial choice and rolling direction

| Route | Value | Cost / decision |
| --- | --- | --- |
| ZIP/BIOS → RetroArch first | Meets immediate personal gaming priority and isolates core/loading faults | Requires real supported profiles and honest errors; recommend now |
| Playstead launches RetroArch/core | Reuses an interactive host and provider artifacts | Composite install and real input/storage/lifecycle integration remain; recommend next, separately owned |
| Native Playstead libretro host | Potential one-app flow and direct state UX | Adds rendering/audio/pacing/input/crash responsibilities; promote on measured external friction or explicit product requirement |
| Native SDK/helper architecture | May improve instance/save custody or crash isolation | Per-core binding/IPC and maintenance cost; retain alternative only for a demonstrated missing capability |

Near direction: useful ZIP/BIOS current-title play, short README, release consumer and incremental delivery; then bounded profile expansion informed by actual inputs. Next: core-side Playstead readiness followed by separately scoped consumer implementation. Later: native one-app hosting, broader boards/accuracy/platforms and measured performance/energy as evidence demands. Refresh the workstream-owned rolling roadmap at milestone boundaries and material player findings, retain alternatives/triggers and promote only approved scope. This preserves the gaming priority without making broad compatibility or a new host prerequisite to the first useful release.
