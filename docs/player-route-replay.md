# Private route replay for player builds

This guide describes how to record a private Neo Geo route once on the Steam
Deck and replay it locally against each Glueyneo build, so a build can be
checked without a full hands-on pass. The replay is deterministic input, not a
frontend or hardware claim.

Keep the BSV, normalized bundle, save states and receipts in the ignored
`local/` tree. They contain private media identities. Do not commit them or
paste them into public reports.

## 1. Record the route on the Deck

1. Enable RetroArch's replay recording before loading the game. In RetroArch
   1.22 this is under **Settings → Recording → Replay**, or the **Quick Menu →
   Replay** entry; the exact label depends on the build.
2. Load Metal Slug X and play the route through the point you want covered.
   Start recording before **Load Content** so the schedule covers the route
   from content load; a recording that starts mid-game needs a matching
   checkpoint.
3. Stop recording after the fault or the point to confirm. RetroArch writes a
   BSV file. Find the replay directory in **Settings → Directory**.
4. Copy the BSV to the checkout under `local/playtest/`. Keep the filename
   private and relative in notes.

If you also have a save state at the recording start, copy it too; it lets the
local replay start from a checkpoint instead of boot.

## 2. Prepare private content

Use the same game and BIOS files as the Deck. Copy them under
`local/playtest/` (ignored) and normalize them with the built importer:

```sh
cmake --preset owned-release
cmake --build --preset owned-release --target mvs_importer glueyneo_libretro

build/owned-release/mvs_importer --selected \
  local/playtest/mslugx.zip local/playtest/neogeo.zip \
  local/playtest/mslugx.gnmv
```

The normalized bundle is private. The importer rejects unsupported or
incomplete sets; use the same complete set the Deck used.

## 3. Convert the BSV to a schedule

```sh
python3 tools/mvs/replay_route.py parse-bsv \
  --input local/playtest/route.bsv \
  --output local/playtest/route.json
```

The schedule is a JSON list of per-frame P1/P2 masks. The parser accepts
bounded BSV version 1 input-only replays, rejects keyboard events, and stops at
200,000 frames.

## 4. Replay locally

Use the macOS release core for local replay; the CPU and board code is shared
with the Linux player build.

```sh
python3 tools/mvs/replay_route.py replay \
  --core build/owned-release/glueyneo_libretro.dylib \
  --content local/playtest/mslugx.gnmv \
  --schedule local/playtest/route.json \
  --output local/playtest/receipt.json
```

The command prints the stop reason, last frame, frames executed, the first
`glueyneo: MVS first fault:` line and checkpoint status. The receipt binds the
run to the core, content and schedule digests. Compare the stop frame and fault
line with the Deck log; a match means the local replay is a useful proxy for
that build.

## 5. Checkpoints and compatibility

A checkpoint saves the core state after one frame and restores it in a later
process. It is an acceleration aid, not a compatibility claim. Verify it for
each build before relying on it:

```sh
python3 tools/mvs/replay_route.py verify-checkpoint \
  --core build/owned-release/glueyneo_libretro.dylib \
  --content local/playtest/mslugx.gnmv \
  --schedule local/playtest/route.json \
  --checkpoint-frame 4000 \
  --output local/playtest/verify.json
```

The verifier runs a cold replay and a checkpoint-restored replay in separate
processes, then compares the stop reason, last frame, fault line and final
state digest. `checkpoint_compatible: true` means the checkpoint is usable for
that core and content. A state-size change, a restore rejection or a divergent
final state means the checkpoint is stale; replay cold.

Checkpoints require MVS content. The small GNFX diagnostic fixture does not
serialize and fails closed.

## 6. Batch workflow

For each build:

1. Run the cold replay or the verified checkpoint replay locally.
2. If it stops at a known fault, fix and rebuild; repeat until the replay
   clears the known stops.
3. Use the Deck for one short confirmation with the same build, then record a
   new BSV if the route goes further.

The replay is input-only and deterministic. It does not model frontend input
latency, host pacing, audio device behavior or video output; those still need a
short hands-on check.
