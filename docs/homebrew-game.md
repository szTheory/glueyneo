# Star Catch

Star Catch is an original, single-player MVS homebrew game. The [firmware and game sources](../tools/homebrew/) build a self-contained GNMV v3 bundle. You need no external game or BIOS files.

## Play

Press **Start** to play for free. Move one lane with each press of **Left** or **Right**. Press **A** while a falling star is between the two green gate markers in your lane. The catcher turns green for a successful catch. Release A before the next catch.

The stars fall in left, middle, right order. Each drop lasts 60 frames. The gate covers the last eight frames. Three catches win and two misses end the round. The score and misses appear above the lanes. A brief tone marks each resolved drop. Press Start again on the result screen to reset both counters and replay.

## Verify with the public macOS arm64 SDK

Obtain the [public source](https://github.com/szTheory/glueyneo) at the revision containing this guide. Use the pinned compiler, CMake and Ninja in the [game lock](../tools/homebrew/game-lock.json) and Python 3.12 or later. From the source root run the following with a new output directory.

```sh
python3 tools/homebrew/public_sdk.py --measure --output star-catch-public
```

The verifier downloads the [v0.6.2 macOS arm64 package](https://github.com/szTheory/glueyneo/releases/tag/v0.6.2), checks its SHA-256 and manifest, relocates it and builds the consumer in a separate directory. The receipt records the SDK revision, source digests, input identities, role hashes and output observations. The resulting `star-catch.gnmv` has SHA-256 `1cc01df8332da743dbab7ee9bd9d1f6bd9ab812cdaa0ad11d3f11d281a1ca4d7`.

The measurement repeats a 190-frame win and replay twice under ambient load and twice with one bounded background worker. It times provider advances and excludes output serialization, host pacing, presentation and device audio. Compare equal guest ticks and complete RGB24 and PCM digests before interpreting headroom.

## Origin and redistribution

The original game, font, tiles, firmware, audio commands and package builder are covered by the repository [MIT license](../LICENSE). Retain its copyright and permission notice with copies. The [builder](../tools/homebrew/build.c) supplies the main and audio firmware, zero padding, empty sample and sprite regions, unused audio program and zoom table. The [cartridge](../tools/homebrew/game.c) supplies game code and fixed graphics. The firmware reuses the project's original diagnostic patterns. The guest contains no compiler runtime, bundled external library, third-party font, commercial game or BIOS. The [firmware evaluation](homebrew-probe.md) identifies the upstream candidate that was assessed separately.

The public SDK is a separate host dependency. Keep its included license notices and consult the [rights inventory](rights-inventory.md) for the exact release inputs. Use the package manifest and the game source revision together when reproducing results.

## Build and verify locally

From the source checkout, build the SDK and run the automated game check. Use a new output directory outside the checkout.

```sh
cmake --preset sdk-debug
cmake --build --preset sdk-debug
python3 tools/homebrew/game_check.py --sdk build/sdk-debug --output star-catch-result
```

The check requires the [pinned tool versions and identities](../tools/homebrew/game-lock.json). It builds twice, verifies the complete set and uses the installed RGB24 provider. The output contains the game and a receipt. The automated runs check prompts, movement, timing, catches, misses, win, loss and replay. They include an idle round, repeated held input, wrong-lane attempts, one-frame boundary taps and blank and muted controls.

The game is 1,057,264 bytes. The [probe handoff](homebrew-probe.md) describes player registration, input, audio and timing requirements. A production player needs a GNMV intake large enough for the game and must preserve the master tick observations. The current evidence covers the installed provider.
