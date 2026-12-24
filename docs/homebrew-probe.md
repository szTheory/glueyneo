# Original MVS firmware probe for futuroplayer

Run this integration check with an installed-capable local SDK build. The probe covers reset, cartridge execution, control mapping and sound. It is a diagnostic for the player owner. The game and production qualification follow separately.

```sh
cmake --preset sdk-debug
cmake --build --preset sdk-debug
python3 tools/homebrew/check.py --sdk build/sdk-debug --handoff --tool-lock tools/homebrew/probe-lock.json --output probe-result
```

Use a new output directory outside the checkout. The script installs the SDK into a temporary prefix, compiles two isolated C17 consumers and compares their generated role manifests and whole bundles. It records the C compiler, CMake and Ninja versions, source digests, provider build ID, role identities and frame observations. The reference build used Apple clang 21.0.0 (clang-2100.1.1.101), CMake 4.4.3 and Ninja 1.13.2. Keep these versions for exact reproduction.

## Firmware inventory

The [builder](../tools/homebrew/build.c) emits original MIT-licensed code and data. The 68k reset vector enters firmware at $c00100. Firmware writes $5a to work RAM at $100100 and jumps to cartridge address $100. The cartridge checks the marker before drawing a solid tile. The Z80 starts in the audio BIOS, enables command NMI and handles silence and tone requests with a command reply. A separate negative build changes the marker and must stay black and silent for six frames.

The program, fixed tile, main BIOS and audio BIOS are generated from the source. Audio program, samples, sprites, zoom and unused padding are zero-filled. This probe uses fixed graphics and SSG only. No external assets are needed.

We evaluated [ngdevkit nullbios](https://github.com/dciabrin/ngdevkit/tree/6962480b4aaab53c85235a383ff6ab8d59330bc1/nullbios) as a candidate. Its MVS build requires 68k and Z80 tools, and its service stubs and linked inputs need additional compatibility and provenance checks. The original firmware provides the narrow reset and audio contract with the existing C17 toolchain. The upstream build remains untested.

## Player integration check

1. Verify the exact GNMV v3 generic bundle against the independently built reference. Size 1053168 bytes. SHA-256 `f7883378c899531dbff7a43bb1f05494009e55c1f78a7f8ae698c06745b39158`. Reject any mismatch before load. The probe compares the same bytes it passes to the provider. The generic parser checks structure. The consumer owns this identity policy.
2. At libfuturo revision `4a18756d88d672eab9c97fd28cc2d1150afc8178`, the macOS route needs provider registration and profile dispatch. Compare installed headers and ABI with the replacement build. Link `Glueyneo::libfuturo`, create `glueyneo-mvs-v1` and request `glueyneo-mvs-v1-rgb24` when loading the single span. Use normal content-open. The generic 1,048,704-byte bound in LFHostSession.m is 4,464 bytes short. Give GNMV its own bounded intake, respecting the advertised 73,400,320-byte provider maximum. Test oversized, truncated and substituted inputs.
3. Advance one frame per call at the nominal 15625/264 Hz cadence. Accept valid increasing MVS master ticks (unit 4). The inspected non-NES check expects zero ticks. Preserve the initial timing and distinguish it from steady state. Allocate RGB24 320×224 with stride 960 and stereo native S16 at 48 kHz with capacity 1,624 scalar samples. Use the actual counts.
4. Map normal player controls to two idle frames, two P1 A frames (mask 0x40), then two released frames. Observe presented video at pixel (1,0) turning white, red and white. Observe mixed audio during the press and silence by the second released frame. The provider reference produced 1,622 scalar samples per frame in this short run. Record the actual sampled inputs, tick sequence, presentation times, audio counts and underruns. Check clean exit and reopening.
5. Supply the build identity, registration and normal input route, captured output and timings for the same bundle. Keep missing observations explicit. The installed probe establishes the provider behavior. Production admission requires the later playable set and real player evidence.

The first 64 KiB fixed-layer candidate loaded but returned LF_UNSUPPORTED at the first advance with zero ticks. The generic loader accepts that size, while the renderer requires 128 KiB. The probe uses the full layer.
