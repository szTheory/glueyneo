# Star Catch

Star Catch is an original, single-player MVS homebrew game. The [firmware and game sources](../tools/homebrew/) build a self-contained GNMV v3 bundle. You need no external game or BIOS files.

## Play

Press **Start** to play for free. Move one lane with each press of **Left** or **Right**. Press **A** while a falling star is between the two green gate markers in your lane. The catcher turns green for a successful catch. Release A before the next catch.

The stars fall in left, middle, right order. Each drop lasts 60 frames. The gate covers the last eight frames. Three catches win and two misses end the round. The score and misses appear above the lanes. A brief tone marks each resolved drop. Press Start again on the result screen to reset both counters and replay.

## Build and verify

From the source checkout, build the SDK and run the automated game check. Use a new output directory outside the checkout.

```sh
cmake --preset sdk-debug
cmake --build --preset sdk-debug
python3 tools/homebrew/game_check.py --sdk build/sdk-debug --output star-catch-result
```

The check requires the [pinned tool versions and identities](../tools/homebrew/game-lock.json). It builds twice, verifies the complete set and uses the installed RGB24 provider. The output contains the game and a receipt. The automated runs check prompts, movement, timing, catches, misses, win, loss and replay. They include an idle round, repeated held input, wrong-lane attempts, one-frame boundary taps and blank and muted controls.

The game is 1,057,264 bytes. The [probe handoff](homebrew-probe.md) describes player registration, input, audio and timing requirements. A production player needs a GNMV intake large enough for the game and must preserve the master tick observations. The current evidence covers the installed provider.
