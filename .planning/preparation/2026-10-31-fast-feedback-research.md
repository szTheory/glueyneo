# Fast emulator feedback research

**Date:** 2026-10-31  
**Scope:** Read-only review of the sibling `nesturbator` NES emulator and primary-source precedents for diagnostic ROMs, deterministic replay/checkpoint iteration, and MVS scene selection.

## Verified findings

### The NES suite is AccuracyCoin

The remembered name is almost certainly **AccuracyCoin**. The sibling runner has explicit `--accuracycoin-*` modes, a parser for its pinned in-ROM inventory, and two fixture entries in `tests/roms/manifest.txt`.

At the retained commit [`6bee919529289c555803b612b8c9e4f7eaaeeabb`](https://github.com/100thCoin/AccuracyCoin/tree/6bee919529289c555803b612b8c9e4f7eaaeeabb), the author's [README](https://github.com/100thCoin/AccuracyCoin/blob/6bee919529289c555803b612b8c9e4f7eaaeeabb/README.md) describes one NROM test cartridge for NTSC RP2A03G/RP2C02G, 146 scored tests plus five informational `DRAW` entries, PASS/FAIL and error-code display, test-by-test/page/all-suite controls, and debug RAM display. The pages cover CPU behavior and addressing, unofficial opcodes, interrupts, APU, PPU, DMA/controller interactions, and sprite behavior; the [commented assembly](https://github.com/100thCoin/AccuracyCoin/blob/6bee919529289c555803b612b8c9e4f7eaaeeabb/AccuracyCoin.asm) is the implementation-level oracle trail. The same repository's [`LICENSE`](https://github.com/100thCoin/AccuracyCoin/blob/6bee919529289c555803b612b8c9e4f7eaaeeabb/LICENSE) is MIT; it permits redistribution subject to retaining the copyright and permission notice. Nesturbator records the same commit, `MIT`, and ROM SHA-256 `8ac8904a3cf26fbdfa6be501e414d45886ff4478d30dee8e58fa436cf5fd5adc` in `tests/roms/manifest.txt`.

**Pin matters:** upstream [main](https://github.com/100thCoin/AccuracyCoin/blob/main/README.md) now describes 147 tests, while the retained commit above says 146. For reproducible results, pin the source commit and ROM hash rather than following the moving branch. Nesturbator's `README.md` still says AccuracyCoin acceptance is pending; its `docs/testing.md` treats the full-suite results as measured observations, not universal correctness. This is a useful diagnostic corpus, not an independent hardware oracle for every test.

The sibling's local usage/examples are in `docs/testing.md`, `docs/runner.md`, and `runner/accuracycoin.c`. From the `nesturbator` checkout, assuming its normal `dev` build exists, the current runner interface is:

```sh
build/dev/runner/nesturbator-run --accuracycoin-inventory --rom tests/roms/accuracycoin.nes
mkdir -p "${TMPDIR:-/tmp}/accuracycoin/page3"
build/dev/runner/nesturbator-run --accuracycoin-observe 3 --rom tests/roms/accuracycoin.nes \
  --frames 1800 --accuracycoin-output "${TMPDIR:-/tmp}/accuracycoin/page3"
```

Observation writes bounded TSV/metadata evidence. The full suite is 22 cold page attempts with separate child and guest-frame bounds; the project distinguishes guest fail/skip/timeout from infrastructure failure. These commands are examples only; this research pass did not execute them or write to `nesturbator`.

### Useful iteration patterns in Nesturbator

The source already separates three speeds of feedback:

- `tests/runner/save_rom.c` generates tiny synthetic cartridge images in test scratch, including battery-RAM markers and a deliberate JAM case. This is a concrete pattern for small owned diagnostic programs and explicit failure controls.
- `tests/runner/game_movie.c` emits fixed two-port, per-frame input scripts. It keeps neutral, attract/menu, start-only, and gameplay runs as separate controls. Its comments document how inputs were found by searching feasible start/hold windows, selecting a point with timing margin, then shifting inputs around the chosen values to check sensitivity.
- `docs/runner.md` documents `--movie` deterministic frame-by-frame hashes and native `--state-at-frame` / `--load-state` checkpoints. It explicitly disallows `--movie` together with `--load-state`; a checkpoint iteration therefore cannot be treated as a scripted-input replay. `docs/reproduction.md` uses cold movie replays for route repeatability and a separate native-state suffix test for continuation.

These are primary implementation precedents in `nesturbator`, not claims that Glueyneo already has identical runner options. The relevant local paths are `tests/runner/save_rom.c`, `tests/runner/game_movie.c`, `runner/movie.c`, `runner/main.c`, `docs/runner.md`, and `docs/reproduction.md`.

### Neo Geo/MVS diagnostic precedent and limits

SNK's MVS operation/service documentation provides a useful system-level test vocabulary: crosshatch and color patterns, I/O switches/indicators, sound channels, memory-card operation, and backup RAM. The [MVS-4 Operation Manual scan](https://www.videogameconsolelibrary.com/images/Manuals/91_Neo_Geo_MVS_US-Manual.pdf) describes these hardware-test pages; the [MV-1FZ Service Manual archive](https://wiki.retrotechcollection.com/SNK_Neo-Geo_MV-1FZ_Service_Manual) identifies the same family of tests. These are scanned manufacturer documents hosted by archives, so cite them as documentation evidence, not as freely redistributable material.

A community [Neo Geo Diagnostics BIOS description](https://wiki.neogeodev.org/index.php/Diagnostics_BIOS) and [source repository](https://github.com/jwestfall69/neogeo-diag-bios) show an existing diagnostic BIOS for cartridge/system checks, including optional Z80-side audio diagnostics. The repository describes itself as a disassembly of another author's BIOS; its top-level file list exposes no explicit license. Treat it as a research lead only: do not copy, build into public CI, or redistribute its ROM/code without a clear grant. Glueyneo's no-BIOS-distribution rule also applies.

### Where the current Phase 08 time goes

The existing active-scene qualifier runs four frontend audio/control traces and then five visual action/control pairs: ten separate frontend launches, each on the 3,600-frame horizon. Recovery-only qualification adds two more owned frontend children. That is up to sixteen frontend launches across the full Phase 08 acceptance path, split between the main scene campaign and the recovery continuation. The earlier campaign took about 20–25 minutes. Current end-to-end time after native replay-prefix reuse is estimated at 9–14 minutes; that is a projection, not a new measurement.

The recent measured optimization shortens only the **native comparison replay**. It does not shorten the ten actual frontend visual runs. The dominant repeated work left is playing the same active prefix to frame 3,470 for each action/control case. By comparison, the `ready_video + 600` startup wait is 600 guest frames, nominally about ten seconds per frontend run at 60 Hz. Removing that wait from the fourteen audio/visual launches would save at most roughly 2.3 minutes under real-time pacing, before accounting for any UI-dependent delay; it would still leave the duplicated 3,600-frame visual prefixes. An early Start at the controls screen and a faster parachute drop are useful for reaching a scene in a **diagnostic** route, but changing them in the frozen acceptance route requires a controlled calibration and fresh identity-bound observations.

The highest-value next optimization to assess is a **same-run actual-ZIP branch checkpoint** near the first action frame:

- One cold RetroArch run proves normal ZIP/BIOS boot, scripted startup and the common scene prefix through frame 3,470, then captures an ephemeral state before the first tested action.
- Branch action/control traces from the same state with isolated children or a proven reset/restore seam. Keep the existing exact frame inputs, captures, predicates and 3,600-frame end point for every branch.
- Reuse the zero-input control across right, left, fire and scroll comparisons, and reuse the right-action trace as the combined-input control. That needs six distinct visual tails rather than ten full visual prefixes.
- Bind every branch to the seed's core, ZIP/BIOS, frontend/configuration, state bytes, frame and prior input history. If restore is rejected, use the current cold path. Preserve one cold end-to-end branch as a check that the seeded route has not hidden a startup regression.

Under those assumptions, one cold prefix to frame 3,470 plus six 130-frame tails (zero control, right, left, fire, combined, scroll) would process about 4,250 visual frames instead of 36,000—roughly 88% fewer guest frames. The zero-input branch is shared across four comparisons, and the right-action branch is reused as the combined-input control. This is an **opportunity estimate only**; process launch, serialization, state compatibility and real frontend timing still need a small measured prototype. The current `ReplayCheckpointSession` does not provide this optimization: it accelerates the separate native comparison only. The actual frontend runner currently launches each action/control independently. Do not change the accepted Phase 08 schedule until a planning step proves the route preserves the existing claims.

## Inferences

- AccuracyCoin is the likely word the user recalled: it matches both the sound of “coin” and the sibling's existing pinned suite. It is NES-specific and cannot validate Neo Geo behavior.
- A custom Neo Geo diagnostic fixture is a better fast-feedback target than importing an uncertain-rights BIOS: it can isolate one owned 68k/bus/video/audio/input behavior, report a compact machine-readable marker, and carry an independent expected result plus a deliberately wrong control.
- Deterministic replay and save-state iteration answer different questions. Cold scripted input checks that setup and transitions remain reachable; a checkpoint shortens iteration after setup. Re-run the bug once from cold input before accepting a checkpoint-only fix.

## Recommended feedback strategy for Glueyneo

1. **Use owned, minimal diagnostics for component faults.** For each reproduced issue, reduce it to one small guest fixture or native test with explicit inputs, a bounded guest-time budget, a visible/result marker, and a negative control. Keep the expected outcome tied to a hardware document or independently derived condition. The MVS service-menu categories offer an initial coverage checklist: display, input/output, sound, and progress/storage.
2. **Use deterministic frame/input scripts for integration.** Record cold-start conditions, exact per-frame port masks, content/build identities, and selected frame/audio checkpoints. Hashes establish repeatability only; use guest state markers, a test-specific image predicate, or an independent source for correctness.
3. **Use snapshots to shorten setup, with cold replay as the check.** Keep states local and bound to exact content/core identity. Preserve the original cold script; after a repair, compare its cold route and the checkpoint suffix. Keep save-RAM and emulator-state behavior separate.
4. **Prioritize already-approved scenes before adding titles.** The current Glueyneo v0.3 contract already selects Metal Slug X as the baseline and Last Blade 2 as the second target. Prefer the smallest scenes that meet those requirements and add distinct paths: title/attract and startup, the approved Metal Slug X opening, then Last Blade 2's start/character-select transition into an early active match. Add another title only when it exercises an uncovered approved hardware/profile path. The user explicitly lifted GUIHOLD and completed a Terminal campaign; one current-identity campaign remains because the saved receipt is tied to an older core and recovery evidence is still outstanding.

5. **Optimize the repeated frontend prefix before polishing the menu delay.** Keep the frozen exact route as a cold fallback and first prototype checkpoint seeding/branching against saved evidence or a private test fixture. If a checkpointed actual-frontend branch cannot preserve the same route and result identities, keep the 9–14 minute projected campaign as a one-time acceptance cost and use headless diagnostic guests for later fixes. Do not generate a new standalone MVS diagnostic ROM until a concrete bug is not isolated by the existing native guest/test harness; make the first diagnostic a small C guest or generated bundle with a fixed pass marker, error code, bounded frame budget and negative control.

A practical prioritization score is: **unmet approved requirement × new subsystem/path coverage × ability to reach and observe the scene reproducibly**, then discount for setup/runtime cost and weak oracle quality. Keep commercial ROM captures, saves, and raw logs local; turn repeatable gameplay discoveries into owned fixtures rather than adding private media to CI.

There is not enough current Glueyneo evidence to rank commercial games by failure rate: the active Phase 08 evidence centers on Metal Slug X, while Last Blade 2 is the already-approved second target. For later candidates, build a private title/profile table from the supplied inventory, then map each candidate to unique board/protection, graphics, sound and input paths using primary implementation metadata such as the [MAME Neo Geo driver](https://github.com/mamedev/mame/blob/master/src/mame/snk/neogeo.cpp) and its [Metal Slug X protection device](https://github.com/mamedev/mame/blob/master/src/devices/bus/neogeo/prot_mslugx.cpp). Treat those records as feature-selection clues, not evidence that Glueyneo fails or proof of hardware behavior. Run a title only when it adds a missing approved path; record its first fault and narrow to a short, reproducible scene.

## Local sources checked

Nesturbator files read without modification: `AGENTS.md`, `README.md`, `ASSET_POLICY.md`, `docs/testing.md`, `docs/runner.md`, `docs/reproduction.md`, `docs/progress.md`, `runner/accuracycoin.c`, `runner/movie.c`, `tests/runner/save_rom.c`, `tests/runner/game_movie.c`, and `tests/roms/manifest.txt`.

Glueyneo scope cross-check: `.planning/PROJECT.md` and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/{STATE.md,ROADMAP.md,REQUIREMENTS.md}`. The recommendation follows that current scope and does not authorize a new phase, frontend run, or public-media addition.
