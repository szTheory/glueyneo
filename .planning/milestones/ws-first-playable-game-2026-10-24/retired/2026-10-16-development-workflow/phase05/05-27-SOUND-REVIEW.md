# 05-27 Sound WIP Review

**Reviewed source range:** `dec39c78000e0dbed301ab7bd6f7279548416be3..58302351d4b78dbcdadca8b48a932b7a794fd761`
**Review focus:** sound integration hunks and their direct build, identity, and package-consumer seams. Earlier CPU changes were not re-reviewed.
**Result:** 3 BLOCKER findings, 2 WARNING findings. This WIP is not qualified; C45 is unchanged and no C46 qualification is claimed.

## Findings

### BL-01 — Sound catch-up happens after latch accesses

**Severity:** BLOCKER
**Evidence:** `src/instance.c:828,1907`; `src/mvs/mvs_bus.c:310,334,343`
**Issue:** The 68000 command write and reply read callbacks mutate/sample the sound latches immediately, while Z80 time is advanced only after the complete 68000 instruction returns. A command written during an instruction is therefore visible to the Z80 for that instruction's entire catch-up interval, including cycles before the write; a reply read during an instruction cannot observe Z80 work due before that bus access. This violates the 05-21 catch-up contract (05-21-PLAN.md:85-87, 307), and can change NMI/handshake ordering.
**Fix:** Track the main-CPU cycle position at each sound-latch bus access and advance the Z80 to that position before latching or sampling. Continue the instruction's remaining clocks afterward and preserve the per-instance 3:1 remainder. Add a regression that places command write and reply polling within multi-cycle instructions and checks the ordering boundary.

### BL-02 — Main-board audio selection does not reach the Z80 ROM map

**Severity:** BLOCKER
**Evidence:** `src/instance.c:853`; `src/mvs/mvs_bus.c:172,205`
**Issue:** The main-board latch stores `mvs_cart_audio_selected`, and its comment says this output switches the audio program bank, but the sound bus receives only `gn_mvs_sound *`. The fixed `$0000-$7fff` audio window always reads `sound->program[address]`; no selector state is consulted. Thus the implemented latch cannot switch the Z80 fixed bank as required by the selected MAME mapping documented in `docs/mvs-media.md` S25h and the latch comment.
**Fix:** Wire the per-instance audio-select bit into the audio ROM map, with a fetched source row and a test showing the selected source changes while a second instance remains unchanged. If required source bytes are absent from the normalized bundle, take the existing missing-audio-region stop instead of defaulting to the cart program. Keep emulator-default bank assumptions labeled as such.

### BL-03 — Relocated source-package builds omit the new Z80 header tree

**Severity:** BLOCKER
**Evidence:** `CMakeLists.txt:126,146`; `tests/consumers/check_package.py:849-857`
**Issue:** The runtime now compiles `src/chips/z80_candidate.c` and includes `third_party/chips`, but `stage_documentation_project` copies `src/` while omitting `third_party/chips/`. A relocated source consumer therefore has the candidate source without `z80.h` and fails compilation. The WIP run record reports this in the SDK docs static/shared relocated-source checks; this review confirmed the staging omission statically.
**Fix:** In `stage_documentation_project`, copy `third_party/chips` along with the other source dependencies, retaining its `NOTICE.md`, then rerun both relocated static and shared package checks. This helper is outside the current 05-27 15-path ownership set, so the plan must route/authorize that required follow-up before qualification.

### WR-01 — Runtime source identity omits two linked Z80 inputs

**Severity:** WARNING
**Evidence:** `tools/sdk_evidence.py:105-117,439-444`
**Issue:** `RELEVANT_FILES` adds `src/chips/z80_candidate.c` but not `src/chips/z80_candidate.h` or `third_party/chips/z80.h`, both part of the runtime's compile/source closure. Consequently `public_source_identity` neither hashes these inputs nor includes their working-tree changes in `working_tree_dirty`. The 05-21 sound procedure explicitly lists all three paths (05-21-PLAN.md:237, 307).
**Fix:** Add both omitted paths to `RELEVANT_FILES`, regenerate/check the source identity, and add a focused assertion that each dependency appears in the emitted source rows and dirty check.

### WR-02 — The 3:1 sound clock ratio has no supporting source row

**Severity:** WARNING
**Evidence:** `src/mvs/mvs_bus.c:310-319`; `docs/mvs-media.md:198,789-801`
**Issue:** The scheduler deterministically divides main-CPU cycles by three and carries the remainder, and the sound behavior table claims a 12 MHz to 4 MHz ratio. The cited S25-S25m rows document command/reply, NMI, memory maps and bank ports, but none establishes the audio CPU clock. The arithmetic is deterministic; the selected profile's clock ratio remains unsupported by the cited evidence, so timing correctness is unknown.
**Fix:** Add a fetched, immutable source row for the audio CPU clock ratio (or an applicable primary hardware reference), cite it from the sound timing table and scheduler comment, and add a boundary test proving that partitioned advances produce the same Z80 tick count and remainder as one combined advance. Until then, leave the 3:1 hardware-timing claim unqualified.

## Review evidence and limits

The candidate source audit passed locally: `python3 tests/chips/check_z80_source.py` reports the pinned revision and a source closure of `third_party/chips/z80.h` plus C standard library headers. The current MVS test fixture contains a real Z80 boot program and NMI handler that reads the command and writes the complemented reply (`tests/mvs/test_mvs.c:2027-2043`); its existing test verifies command/reply values, isolation and reset, but waits thousands of main-CPU cycles before sampling and does not cover bus-event ordering or audio-bank selection (`tests/mvs/test_mvs.c:2054-2095`). The review did not run a guest, qualification, or package build. Candidate API/source/counter and G3 pass results are the supplied WIP evidence; they do not close the findings above or qualify the candidate. No finding here requests editing `tests/chips/Z80-ADMISSION.md` during 05-27.

## Current disposition

All five findings remain open. The candidate is preserved as WIP and is not qualified; Task 2/3 of 05-27 remain incomplete. C45 and every existing rerun row are unchanged. Required follow-up must cover the concrete package helper and the runtime/identity/source findings together, then the affected automated gates.

## Authorized debug repair disposition — 2026-10-14

The finding text and reviewed WIP above remain point-in-time evidence. All five
repairs are implemented and pass focused integrated regressions, full applicable
gates and CLEAN independent rereview. Manager commit/revision checks remain.
BL-02 required a larger correction than
the initial fix: pinned HC259 reset selects BIOS, so slot-init cart entry 1 is
not a reset oracle. The version-2 contract carries a separate audio BIOS and
tests source switching, watchdog/manual reset, instance isolation and the
legacy six-entry ABI boundary. Missing legacy source bytes stop explicitly.
BL-01 remains bounded to the documented sequential MOVE transfer model;
prefetch, internal-idle placement, wait states and physical timing are not
qualified. The debug session owns current evidence and retains initial failures.

| Finding | Repair evidence |
|---|---|
| BL-01 | Read/write transfer-boundary tests; targeted omissions fail, restored implementation passes |
| BL-02 | v2 explicit BIOS/cart source, reset/watchdog/isolation and exact legacy-prefix ASan tests; bounded frontend/qualifier missing-source stops |
| BL-03 | Relocated static/shared documentation consumers pass |
| WR-01 | Both headers hashed and queried for dirty identity; matrix evidence passes |
| WR-02 | Immutable ratio row, 5,151 partition boundaries and fetched reset/hold sources; 128 source rows pass |

Current repair evidence is committed at `4c99656`; final TSan is 15/15. The earlier uninstrumented-zlib premise is superseded: the test-only importer helper omitted THREAD flags while the archive was instrumented. Historical findings and failed batches remain above. Plan 27 remains incomplete 1/3; selected acceptance has not been rerun.
