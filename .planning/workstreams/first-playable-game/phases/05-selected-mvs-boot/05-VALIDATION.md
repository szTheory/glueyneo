# Phase 05 Validation Map

This map combines earlier phase evidence with the later Plan 05-06 candidate
receipt. The dated Plan 05-01 through 05-05 entries below are historical
snapshots; statements in those entries that G-05-5 has no hosted receipt are
superseded by the exact-candidate evidence recorded at the end of this map.

## Plan 05-04 checkpoint investigation — 2026-10-09

- The existing evidence does not provide an independently observed selected
  attract/start state or a source-qualified guest-write predicate. The only
  selected native result is `guest_instruction_budget_exhausted` after guest
  execution; the current sanitized local report continues to classify the
  frontend observation as `manual-only-unknown`. The observed device-state
  counters in the prior bounded run are not a guest-write transition.
- The required independent observation is unavailable in this checkout. The
  earlier pinned RetroArch launch aborted before a frame in an unchanged app
  launch context. Per the plan gate and project state, that app is not launched
  again until a native checkpoint passes and the launch context materially
  changes. No alternate direct observation of the selected configuration is
  recorded. Without that observation, any candidate derived from private
  program bytes would lack the required independent corroboration; no watched
  address, value, sequence, or acceptance predicate was chosen.
- `cmake --build --preset sdk-debug --target mvs_qualify mvs_test` — passed
  (no rebuild required). `ctest --preset sdk-debug -R
  '^(mvs_boot_checkpoint|mvs_synthetic_trace)$' --output-on-failure
  --no-tests=error` — passed, 2/2. These existing synthetic tests do not
  qualify the selected program.

## Plan 05-04 bounded selected-run result — 2026-10-09

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug --target
  mvs_qualify mvs_test && ctest --preset sdk-debug -R '^mvs_' --output-on-failure
  --no-tests=error` — passed, 7/7.
- `python3 tools/mvs/qualify_local_boot.py --input-root local/roms --report
  local/qualification/phase05.json` — exited 1; generic status
  `guest_instruction_budget_exhausted`, `guest_executed=true`, with no
  checkpoint. Private input, addresses, hashes, traces, and profile details
  remain ignored. No selected RetroArch app launch was attempted.
- G-05-3 remains open. MEDIA-03, MEDIA-04, and GAME-02 remain Pending. No
  independent predicate or behavior review was possible because no predicate
  or behavior change was accepted. Phase 04 status and artifacts were not
  changed.

Phase 05 validation accumulates dated evidence across its execution plans. The
current map below supersedes older routing and denominators. Phase 04 was
accepted on 2026-10-12 for its bounded public fixture; that acceptance does not
qualify selected MVS media, the selected game, or the MVS frontend path.

| Requirement | Status | Evidence and command | Limit / remaining work |
|---|---|---|---|
| MEDIA-02 | Complete | Bounded normalized fixture contract accepted with Phase 04 on 2026-10-12; `ctest --preset sdk-debug -R '^(mvs_synthetic_trace|mvs_media_contract)$' --output-on-failure`; versioned `gn_mvs_manifest`, documented MSX-shaped region map, explicit layout/size limits, owned copies, transform and failure-recovery assertions | Acceptance is limited to the normalized structural fixture contract. It does not authenticate a selected cartridge or BIOS revision. |
| MEDIA-03 | Pending | Current generated-input controls: `ctest --preset sdk-debug -R '^(mvs_import_contract|mvs_import_mutation|mvs_import_fuzz_corpus|mvs_callback_contract|libretro_callback)$' --output-on-failure`; public synthetic importer suite | Synthetic canonical role archives and callback controls do not prove the selected pinned-app import/load/run/input/unload/exit path. 05-15 owns that observation. |
| MEDIA-04 | Pending | Generated-input error/recovery controls and `mvs_failure_diagnostics` cover bounded errors, private first-failure serialization and invocation accounting; the single C47 result is safely classified as a native error | The selected call ended at `sound_cpu` / `bus_access` / `bus_failure`; no consumer recovery or successful selected boot was demonstrated. MEDIA-04 remains pending. |
| GAME-02 | Pending | Synthetic `mvs_synthetic_trace`, `mvs_boot_checkpoint`, `mvs_attract_predicate` and `mvs_board_behavior`; one fresh C47 native diagnostic | The latest counted observation is C47/50: `native_execution_error` after guest execution, with safe `sound_cpu` / `bus_access` / `bus_failure`. No selected attract/start checkpoint or unchanged 05-13 handoff was accepted; Phase 05 remains incomplete. |

### Current MVS CTest inventory — 2026-10-15

`ctest --preset sdk-debug -N -L mvs` and the configured matrix inventory contain these ten cases:

1. `mvs_synthetic_trace`
2. `mvs_media_contract`
3. `mvs_import_contract`
4. `mvs_failure_diagnostics`
5. `mvs_import_mutation`
6. `mvs_callback_contract`
7. `mvs_boot_checkpoint`
8. `mvs_attract_predicate`
9. `mvs_board_behavior`
10. `mvs_import_fuzz_corpus`

The older seven- and nine-test commands below remain dated historical receipts. Fresh planning preflight at `1e331a2` confirmed the ten-case inventory and its omission controls; it ran only the two focused diagnostic/NMI cases, not all ten or the full suites. Phase 04 fixture acceptance does not establish Phase 05 selected-media behavior or close MEDIA-03, MEDIA-04, or GAME-02.

## Executed verification

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --output-on-failure` — passed, 41/41.
- `cmake --preset sdk-asan-ubsan && cmake --build --preset sdk-asan-ubsan --target mvs_test mvs_importer && ctest --preset sdk-asan-ubsan -R '^(mvs_synthetic_trace|mvs_media_contract|mvs_import_contract|mvs_import_mutation|mvs_callback_contract|mvs_boot_checkpoint|mvs_import_fuzz_corpus)$' --output-on-failure` — passed, 7/7.
- `python3 -m unittest discover -s tests/mvs -p 'test_*.py' -v` — passed, including malformed local extra-field and decoy EOCD-in-comment coverage.
- `python3 tools/mvs/qualify_local_boot.py --input-root local/roms --report local/qualification/phase05.json` — completed with a generic unsupported-bundle status. Both paths are ignored; no private identity or derived data entered tracked files.
- `git diff --check` — passed.
- Static/shared installed-consumer and documentation checks ran within full CTest. The first pass exposed missing zlib staging and an outdated public export allowlist; both test harness issues were fixed, then the full 41-test suite passed.

### Plan 05-02 foundation evidence

- `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest --preset sdk-debug --output-on-failure --no-tests=error` — passed, 41/41. The exact MVS label contains seven named tests.
- `cmake --preset sdk-asan-ubsan && cmake --build build/sdk-asan-ubsan --target mvs_qualify mvs_test mvs_importer mvs_import_fuzz && ctest --test-dir build/sdk-asan-ubsan -L mvs --output-on-failure --no-tests=error` — passed, 7/7 with AddressSanitizer and UndefinedBehaviorSanitizer. The full sanitizer preset build also attempted unrelated package-consumer targets and stopped because the Unity static archive's sanitizer runtime symbols were not linked into a consumer executable; those unrelated targets were excluded from the focused MVS build.
- `python3 tools/verify_sdk.py --suite matrix` — passed locally. The focused MVS matrix lane recorded seven exact tests (`mvs_boot_checkpoint`, `mvs_callback_contract`, `mvs_import_contract`, `mvs_import_fuzz_corpus`, `mvs_import_mutation`, `mvs_media_contract`, `mvs_synthetic_trace`) on source revision `7e92926ea291b6663d60bc2a5f152bc89b281e88`; relevant-source SHA-256 `105deb95d946a075ef1586553271579f3983b4e3533062a72a108fb1bf9c8b82`; CTest output SHA-256 `b0f6b89a753b2e11731255bed11cd7db3a31c0a32ad824b3622ef1820ca34218`. The local hosted-platform lane is `unknown` because this machine is not a GitHub-hosted runner; this is not hosted CI evidence.
- `python3 tests/sdk/test_matrix_evidence.py` — passed, including omission, zero/renamed inventory, failed outcome, and stale-source controls.
- `python3 tools/mvs/qualify_local_boot.py` — completed with `no_supported_role_bundle_archive`; no supported private game/BIOS pair was present. Its ignored report records no private identity. This does not establish selected-game compatibility or direct boot behavior.
- `python3 -m py_compile tools/mvs/qualify_local_boot.py tests/mvs/test_mvs_qualification.py` — passed.
- The configured post-wave `owned-debug` gate initially passed 53/54 tests: `owned_cpu_inventory_check` rejected the recorded `CMakeLists.txt` digest, which predated Phase 05-01's MVS target wiring. `python3 tools/owned_cpu/inventory.py refresh-manifest` changed only that exact source identity; `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` then passed, and the full `ctest --preset owned-debug` rerun passed 54/54. Historical acceptance receipts and budget ledgers were not rewritten.

Plan 05-02 remains an intermediate foundation: it claims neither G-05-3 nor
G-05-5 resolved. Plan 05-03 must provide the selected guest's direct attract/start
evidence and hosted seven-test receipt before either gap can close.

## Frontend and security boundaries

The direct pinned RetroArch launch remains manual-only/unknown; no unchanged
launch context was retried. Phase 04 acceptance and its threat dispositions
remain exactly as recorded there. Phase 05's private media identity remains
unqualified and the local report is ignored.

## Plan 05-03 current-revision evidence

- The local qualifier was rerun on 2026-10-09 and reported
  `no_supported_role_bundle_archive` at `archive_to_region_mapping` before the
  BIOS-extra compatibility adjustment. The selected guest did not execute on
  that first run; no CPU, bank, protection, IRQ, or sound behavior was inferred
  or changed from a private trace.
- The pinned RetroArch smoke now has a synthetic GNMV structure-validation
  branch alongside the unchanged exact GNFX fixture identity gate. Its GUI-free
  tests cover a generated valid six-region bundle, malformed and missing
  bundle rejection before launch, and omission of content digest/path from the
  selected-content identity record.
- `python3 tests/libretro/test_retroarch_smoke.py -v` — passed, 31/31,
  including generated selected-bundle, missing, malformed, and sparse oversized
  inputs. `git diff --check` passed.
- `cmake --preset sdk-debug && cmake --build --preset sdk-debug && ctest
  --preset sdk-debug -R '^(mvs_|owned_)' --output-on-failure --no-tests=error`
  — passed, seven registered MVS tests.
- `cmake --build --preset sdk-asan-ubsan --target mvs_qualify mvs_test
  mvs_importer mvs_import_fuzz && ctest --test-dir build/sdk-asan-ubsan -R
  '^mvs_' --output-on-failure --no-tests=error` — passed, 7/7. The full
  sanitizer preset build remains blocked by the inherited Unity static-library
  sanitizer-runtime link failure in the unrelated YM2610 admission target.
- The ignored local qualifier wrote the generic report and exited 1 for
  `no_supported_role_bundle_archive`, as required for a nonaccepted run.
- The actual RetroArch app was not launched. The required selected guest
  attract/start precondition was not met, so the app row remains unknown; the
  earlier Phase 04 abort is not reused as a Phase 05 observation.
- G-05-3 and G-05-5 remain open. No final-SHA hosted seven-test matrix receipt
  was obtained, and no Phase 04 status or UAT resolution field was changed.

## Plan 05-03 continuation: bounded BIOS archive extras

The following continuation evidence supersedes stale 05-03 statements below
that no selected guest executed or no CPU/board behavior was added. It does not
change Phase 04 dispositions or UAT resolution fields.

- The selected importer and local classifier accept flat, safe, bounded BIOS
  extras only after ZIP metadata/extents and decompression/CRC validation. The
  selected BIOS remains exactly one pinned identity; the game archive still
  requires its exact member set. Synthetic tests cover valid extras, corrupt
  extra payloads, unsafe names, duplicates, and DEFLATE option-hint boundaries.
- The classifier checks exact EOCD end/count, central-directory consumption,
  ZIP64 rejection, local/central consistency, and extent overlap. A crafted
  invalid EOCD signature in a valid archive comment can still make Python
  conservatively reject an archive that the C importer accepts after ignoring
  that candidate. This is a classifier false negative only; importer failure
  remains fail-closed.
- Pinned Motorola/NXP sources support the observed `MOVE.B Dn,absolute-long`
  semantics and 12-clock timing (M68000 PRM §4 MOVE; MC68000 User's Manual,
  Table 9-2, p. 9-3). The private CPU bus now has an explicit byte-write
  callback. Public synthetic tests check byte width, an odd byte address,
  unchanged source register, condition flags, exact cycles, and neighboring
  byte preservation.
- The selected MVS bus maps the BIOS high mirror with MAME's documented
  `0xc00000-0xc1ffff` mapping mirrored across `0xc00000-0xcfffff`; boundary
  tests cover every mirror end, preserve the low reset/vector read, and reject
  the next unmapped window. Pinned MAME's map also leaves the low address gap
  unmapped except for its read-only vector handler. Its default unmapped-write
  callback logs and drops writes. The core follows that differential for
  low-gap byte writes only and counts them in the versioned observation. This
  is emulator-source behavior, not a physical-board claim.
- Pinned MAME documents the MVS watchdog mapping at `0x300001` mirrored by
  `0x01fffe`, and configures 3,244,030 master ticks at 24 MHz. Because the main
  CPU is master/2, the selected profile uses 1,622,015 CPU cycles per timeout.
  MAME's watchdog device reloads on reset writes and schedules a soft reset on
  expiry. Synthetic tests cover pet postponement, no-pet expiry, reset-vector
  reload, and work-RAM preservation. CPU-cycle accounting is instruction-boundary
  deterministic; physical hardware behavior remains unverified.
- The later observed `MOVE.W #<data>,absolute-long` is implemented narrowly
  from NXP/Motorola *M68000 User's Manual*, Table 9-2, p. 9-3: 20 clocks. The
  synthetic CPU vector checks one destination word write, flags/PC, exact
  elapsed cycles, and an odd-address error control.
- Focused CPU semantics pass 21/21; focused MVS/import CTest set passes 5/5.
  The latest sanitized local run executes the selected guest through its
  bounded 256-chunk cycle limit (256,000,794 cycles; 32,255,007 instructions)
  and reports `guest_instruction_budget_exhausted`. Its sanitized profile records
  140 stable chunks, 20 output/latch transition chunks, 97 video-state transition
  chunks, 17 bank-transition chunks, 6,472,496 watchdog pets, zero resets, and
  no repeated final chunk-boundary suffix. These are coarse per-chunk state
  transitions, not write counts or a guest acceptance predicate. The fetch ring
  is ignored local output; comparison against the normalized manifest buffer
  matched all 16 captured fetches and the final cursor matches the run boundary.
  No unsupported event or attract/start checkpoint surfaced.
- No actual attract/start was observed, so pinned RetroArch was not launched.
  G-05-3 remains open. No current-revision hosted receipt is available through
  a safe route; the current branch is 288 commits ahead of `origin/main`, so
  G-05-5 remains open. Phase 04 dispositions and UAT resolution fields are
  unchanged.
- No hosted receipt was obtained. An exact-revision hosted route would require
  publishing a branch with the known 288-commit delta, which remains outside
  this plan's safe route. G-05-3 and G-05-5 remain open; no Phase 04 status or
  UAT resolution field was changed.

## Plan 05-03 continued selected-guest evidence (2026-10-09)

- The local BIOS classifier now accepts only bounded, flat-safe extras after
  ZIP metadata/extents and decompression/CRC validation; the exact selected BIOS
  identity is still required once, and game members remain exact. Python/C
  parsing permits DEFLATE option hints only on method 8, while data descriptors
  and other flags remain rejected. The earlier EOCD-comment warning was
  independently reviewed: both parsers reject malformed candidates and accept
  exactly one structurally valid end record; EOCD-like data inside a valid
  comment is covered by the synthetic regression.
- Source-backed CPU changes are limited to the observed instruction families:
  MOVE.B Dn→absolute-long (12 clocks), MOVE.B immediate→absolute-long (20),
  MOVE.W immediate→absolute-long (20), MOVE.W immediate→Dn (8), BSR.W (18),
  RTS (16), and LEA absolute-long (12). Timing uses the exact NXP/Motorola
  *M68000 User's Manual* rows; the immediate-to-Dn vector checks upper-half
  preservation, N/Z/V/C, X, register selection, exact instruction cycles, and
  unsupported neighboring addressing forms.
- Subsequent private local decode added JSR PC-displacement (18 clocks),
  MOVEM.L `(An)+`→register list (`12+8n` clocks), MOVEA.L `(An)+,An` (14 clocks),
  MOVEA.L `An,An` (4 clocks), MOVE.W `Dn,Dn` (4 clocks), and MOVE.B
  `Dn,(An)` (8 clocks, one byte write), plus MOVE.W `Dn,(An)+` (8 clocks,
  one word write), condition-F DBF (10-cycle taken/16-cycle expired paths),
  and MOVE.W `(An),Dn` (8 clocks, two reads).
  Tests cover
  extension/return behavior, mask
  order and base-register override, full-width transfer, source postincrement,
  partial-width destination preservation, N/Z/V/C updates, X preservation,
  unchanged MOVEA flags, register aliases, exact cycles, and unsupported
  neighboring addressing modes, adjacent-byte preservation, word postincrement,
  odd-address exception handling, and DBF low-word decrement/branch/fallthrough.
  Indirect word-load tests cover upper-word preservation, flags, even/odd source
  alignment, and unsupported postincrement.
  Sources are Motorola *M68000 Family Programmer's Reference
  Manual* §4 JSR p. 4-109, §4 MOVEM pp. 4-128–4-129, §4 MOVEA pp. 4-119–4-120;
  §4 DBcc pp. 4-90–4-91;
  NXP/Motorola *M68000 User's Manual* Tables 8-3 p. 8-3, 8-8 p. 8-8, 8-10
  p. 8-8, 9-2 p. 9-3, and 9-15 p. 9-10.
- The MVS delta adds only the observed source-backed vector-bank latch, audio
  source-select observation bit, video offset latch, zero-pending interrupt
  acknowledgement, watchdog/reset accounting, width-bounded MAME dropped-byte
  writes, and per-instance two-channel coin-lockout state. Synthetic guest
  vectors cover set/clear, mapped/wrong-index or wrong-width controls, mirror
  boundaries, watchdog expiry/pet behavior, and instance-scoped observations.
  The audio-select bit makes no audio/handshake claim; vector selection maps one
  configured cartridge slot only. Physical hardware behavior remains unknown.
- Focused validation passed after the latest CPU/vector change:
  `cmake --build --preset owned-debug --target owned_cpu_semantics &&
  build/owned-debug/experiments/owned_cpu/owned_cpu_semantics` (26/26);
  `cmake --build --preset sdk-debug && ctest --preset sdk-debug -L mvs
  --output-on-failure --no-tests=error` (7/7); and the synthetic importer
  commands `python3 tests/mvs/test_mvs_qualification.py --importer
  build/sdk-debug/mvs_importer --mode positive` (6/6) and `--mode mutation`
  (7/7). The unqualified all-tests direct invocation uses the production
  identity table against synthetic identity fixtures and is not the intended
  command; the CTest target supplies the synthetic-identity harness.
- At the time of this earlier validation snapshot, sanitized local qualification exited nonzero with
  `unsupported_guest_event` after guest execution. The report retains the exact
  private fault details only in ignored local storage. No event was accepted as
  attract/start. No actual RetroArch app launch occurred because that
  precondition is unmet. G-05-3 remains open.
- The independent review at that earlier snapshot found no
  blockers. No exact-revision hosted route is safe: the current 288-commit delta
  would be included in a push/PR. No hosted receipt was obtained; G-05-5 remains
  open. Phase 04 dispositions and UAT resolution fields remain unchanged.

## Final Plan 05-03 execution-boundary evidence

- The latest current-source run uses a hard 256-chunk limit and ends at
  `guest_instruction_budget_exhausted` after 32,255,007 instructions and
  256,000,794 cycles. The sanitized per-chunk profile reports 140 stable
  chunks, 20 output/latch transition chunks, 97 video-state transition chunks,
  17 bank-transition chunks, 6,472,496 watchdog pets, zero resets, and no
  repeated final chunk-boundary suffix. These observations do not constitute a
  guest-written attract/start predicate.
- Fetch provenance was checked locally against the exact normalized GNMV
  manifest buffer: all 16 bounded fetch-ring entries matched the bytes fetched
  at their recorded PCs, and the final fetch cursor matched the runner boundary.
  Raw values remain only in ignored local output.
- `cmake --build --preset sdk-debug && ctest --preset sdk-debug
  --output-on-failure` passed 41/41; `cmake --build --preset owned-debug &&
  ctest --preset owned-debug --output-on-failure` passed 54/54, followed by
  `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug`
  passing with 30 fields, 10 compiled sources, and no mutable runtime globals.
- ASan/UBSan focused MVS build and CTest passed 7/7. Wrapper positive and
  mutation modes passed 9/9 and 7/7; GUI-free RetroArch smoke tests passed
  31/31. Independent re-review passed the status allowlist, in-tree runner,
  profile sanitizer, and 256-chunk documentation changes.
- Current `origin/main..HEAD` is 288 commits, with additional uncommitted plan
  changes; no safe exact-current-source hosted receipt route exists. G-05-3,
  G-05-5, and actual-app behavior remain open/unknown.

## MC68000 exception contract correction — 2026-10-09

The selected CPU is MC68000. Exception/reset timing tests and expectations use
the MC68000 column of Motorola/NXP User's Manual Rev. 9.1 Table 7-15 (printed
p. 7-11): reset 64, IRQ 72, address/bus error 94, and illegal instruction,
privilege exception, and TRAP 62 clocks. The earlier Section 8 / MC68010
figures were inconsistent with this contract and are superseded. The bounded
vector-4 implementation is restricted to the observed reserved byte- and
long-EORI destination encodings; unknown valid-but-unimplemented instructions
remain fail-closed. Its regressions check old SR, pre-instruction PC,
supervisor stack/vector behavior, 62 cycles, and no operand write.

## Plan 05-06 execution evidence — 2026-10-09

- Task 1 is complete in shared commit `d8a996f`. The diagnostic oracle wording
  and fixture source identity now agree with the reviewed reset-cycle contract;
  all 13 omitted public test paths have affirmative exact-byte rights rows,
  and the two pinned upstream zlib attribution blobs have narrow history
  dispositions with original notices preserved. Local public-content, focused
  docs/evidence/frontend checks, and the complete SDK matrix passed at the
  reviewed source candidate.
- Task 2 stopped at the plan's narrow evidence gate. Review of the available
  public source and prior validation records found no independently observed
  selected configuration and no sourced guest-written attract/start predicate.
  The existing 256-chunk run ended at the instruction budget without a
  checkpoint; no new 256-chunk run, CPU/board change, or predicate was
  fabricated. Selected compatibility and GAME-02 remain open. The actual
  RetroArch selected-media flow remains unknown/manual-only because its launch
  preconditions did not materially change.
- Task 3's public-safe candidate is
  `e80672845fc60d94d8a44eab416377534c9a99f1` on PR #2. Local
  source-identity/evidence, rights, matrix (1,440 assertions, 43 cases, 10
  lanes), hosted-receipt tests, and public-content/history checks passed.
  Independent review passed that exact SHA. These are candidate-scope results;
  they do not describe the current shared checkout history.
- Hosted PR run `38001400110` passed on the exact candidate SHA: all six matrix
  lanes, public-content, and `ci-policy`. The downloaded event, MVS receipt,
  canonical MVS output, and aggregate from that run were accepted by
  `tools/verify_hosted_mvs.py`; the receipt contains the seven named passing
  MVS CTests with positive denominator and matching source/output digests.
  This closes the candidate's G-05-5 hosted-evidence gate only. PR #2 remains
  unmerged because protected `main` requires one approving PR review and the
  PR has `REVIEW_REQUIRED`; no protection was bypassed.

### Current shared checkout refresh — 2026-10-09

- On shared checkout HEAD `c2a46f1e6735fc2dfe6432a628b47437c2ca3ef6`,
  `python3 tests/sdk/test_matrix_evidence.py` and
  `python3 tools/verify_sdk.py --suite matrix` pass (1,440 assertions, 43
  cases, 10 lanes).
- `python3 tools/public_content.py --root . --history-revision HEAD` fails on
  personal-path findings in this local branch history. Finding details are
  intentionally omitted; this checkout history is not publishable.
- An actual-process smoke using the generated public fixture,
  `python3 tests/libretro/retroarch_smoke.py --retroarch /Applications/RetroArch.app --core build/sdk-debug/glueyneo_libretro.dylib --content build/sdk-debug/public-playable.bin --timeout 20`,
  detected pinned RetroArch 1.22.2 but exited `-6` at `first-screenshot`
  before producing a screenshot. The runner classified it
  `blocked_or_unknown`; this public GNFX fixture attempt does not establish
  selected MVS media behavior or a passing frontend flow.
- A follow-up `--diagnose` comparison with the same fresh temporary config
  tested no-content startup and core-plus-public-GNFX loading. Both probes
  exited `-6` with macOS `EXC_CRASH SIGABRT` before a surviving window or
  screenshot (stages `no-content-startup` and `core-content-load`). The
  result is diagnostic-only: it does not isolate the core or fixture as the
  cause, establish selected-media behavior, or pass HOST-02. Since the launch
  context did not materially change, do not retry these probes.
- The scan failure is distinct from the zero-finding public-content/history
  result for candidate `e80672845fc60d94d8a44eab416377534c9a99f1`. Candidate
  receipts and CI results remain valid only for that exact SHA.

### Current hosted-receipt coverage disposition

| Task / requirement | Test type | Candidate command and artifact | Result and scope |
|---|---|---|---|
| 05-06 Task 3 / G-05-5 — reject malformed or mismatched hosted MVS receipts | Unit (receipt validator) | `python3 tests/sdk/test_hosted_mvs_receipt.py` (`tools/verify_hosted_mvs.py`) | Passed 11 tests on candidate `e80672845fc60d94d8a44eab416377534c9a99f1`; validates event eligibility and SHA, lane/test inventory, positive denominator, source/output digests, and aggregate. The test and checker were absent from shared checkout HEAD `9666b049ee4af65158e12421b5a25563b696e945` and remain absent from current shared checkout HEAD `c2a46f1e6735fc2dfe6432a628b47437c2ca3ef6`, so this command is candidate evidence and is not runnable or asserted as a HEAD test. |
| 05-06 Task 3 / G-05-5 — hosted MVS lane and aggregate | Hosted CI receipt | Run `38001400110`, PR event for candidate SHA `e80672845fc60d94d8a44eab416377534c9a99f1`; artifacts accepted by `tools/verify_hosted_mvs.py` on that candidate | Passed for the exact candidate: seven named MVS CTests, positive denominator, matching source/output digests, and passing aggregate. This does not qualify shared checkout HEAD, selected-game boot, merge, release, or frontend behavior. |
| 05-06 Task 2 / G-05-3, GAME-02 | Manual/source evidence gate | No executable selected-game predicate command is justified yet | Open/unknown. Required before running the bounded private qualification: an independently observed selected configuration and an independently sourced guest-written attract/start predicate with source-flow evidence and oracle ancestry. Without those, do not invent a predicate or interpret coarse device-state activity as acceptance. |
| Selected-media RetroArch flow / MEDIA-03 frontend observation | Manual | No command; launch preconditions did not materially change | Unknown/manual-only. Required evidence is direct observation in the functioning pinned RetroArch setup of selected-media import/load, stable presentation, input response, unload, and normal exit. Existing synthetic callback tests do not establish this flow. |

The candidate's 11-test receipt-validator command and hosted artifacts are
recorded from Plan 05-06's candidate history. They must not be presented as
tests of `9666b049ee4af65158e12421b5a25563b696e945`; the checker and test are
absent from that shared checkout. G-05-5 is resolved only for the stated
candidate evidence. The selected guest compatibility/checkpoint requirement
and the actual frontend flow remain open/unknown.

Phase 05 remains incomplete: selected guest compatibility/checkpoint evidence
is still missing. Phase 04 status, its threat dispositions, and `05-UAT.md` were
not changed.

## Plan 05-07 predicate source gate — 2026-10-12

- predicate source gate: passed — S1, S2, S3, S4, S5, S6, S7 (rows S1b, S2b, S2c,
  S3b, S4b, S5b, S5c, S6b, S7b, S7c carry address and ordering excerpts),
  fetched 2026-10-12: NeoGeo Development Wiki "BIOS RAM locations" oldid=9321,
  "68k program header" oldid=9154, and pinned MAME
  `31e52312c59e4d60d70235118bcbccd220f5232e` `src/mame/snk/neogeo.cpp`.
  No element was contradicted. GAME-02 stays Pending: the gate only sources the
  predicate contract in `docs/mvs-media.md`; no predicate code exists yet.
- `python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require
  S1,S2,S3,S4,S5,S6,S7` — exit 0 (17 rows re-fetched live; digest and excerpt
  reproduced). Negative controls (fabricated S2 excerpt, zeroed S4 digest)
  were each rejected with `excerpt_absent` and `digest_mismatch`.
- Limit: the wiki is community documentation and MAME is a differential
  reference; neither is hardware truth.

## Plan 05-08 selected-run diagnosis — 2026-10-12

One bounded run of `python3 tools/mvs/qualify_local_boot.py` against the ignored
local pair, from a freshly deleted report (exit 1; the wrapper wrote a runner
status, not a wrapper-failure status). Tracked content below is public register
names, enum values and counts only (D-03); no PCs, fetched words, ROM bytes,
hashes or paths. The predicate and diagnosis were built in this plan (commits
for Tasks 1 and 2), so the run measures the code at that revision.

- status: `guest_instruction_budget_exhausted`, 256 of 256 chunks, so the
  `attract_start` branch was reachable but not reached. GAME-02 stays Pending.
- profile: watchdog pets 6,472,496, watchdog soft resets 0, no repeated boundary
  suffix; output-latch transitions in 20 chunks, video-register in 97, palette
  bank in 17.
- `interrupts_taken` 0. `irq_ack_writes` ($3C000C REG_IRQACK) 10.
- `sr_mask_histogram`: all 32,255,007 executed instructions at mask 7 (buckets
  0-6 are 0). `pc_region_histogram`: all in the BIOS region (cartridge fixed,
  banked, work RAM and other are 0).
- `polled_registers`: $3C0002 REG_VRAMRW 1,012,774 reads; $300001 REG_DIPSW (byte
  read) 29 reads; nothing else, untracked 0. REG_SOUND $320000, REG_STATUS_A
  $320001, REG_STATUS_B $380000 and REG_LSPCMODE $3C0006 were not read.
- `low_program_window_reads` 0 (the BIOS never read the cartridge P1 window);
  `unmapped_read_count` 0.
- BIOS variables at the end: BIOS_SYSTEM_MODE 253, BIOS_USER_REQUEST 253,
  BIOS_USER_MODE 174. `attract_rejection`: `TRACE_OVERFLOW`.
- Trace, measured once with a scratch driver on the same bundle (counts only):
  the 64-event ring filled with BIOS-region writes in repeating groups of three
  (one per variable, no value 2 or 3 for BIOS_USER_REQUEST), with 24 further
  writes dropped. The groups recur about every 25.7 million CPU cycles, about
  ten times in the run, and the ring held no USER-entry event, so no valid
  request preceded the overflow. The overflow is a consequence of the stall,
  not its cause; see item 1 below.

Ordered demanded-behavior list (observed = read from the counters above,
inferred = a reasoned reading of them, not confirmed against the BIOS):

1. Observed, for later plans: a stuck BIOS pass eventually saturates the
   64-event trace, after which the documented rejection rule keeps the verdict
   at `TRACE_OVERFLOW` even if the BIOS later progresses. Plans 05-10..05-13
   should re-read `attract_rejection` first; if it shows `TRACE_OVERFLOW`
   before a USER entry, the run, not the cartridge, ran out of trace. Changing
   the overflow rule would change the sourced contract in `docs/mvs-media.md`
   and is left to a decision; this plan did not change it.
2. Observed: the BIOS repeats the same sequence about every 25.7 million cycles
   and never lowers the interrupt mask or takes an interrupt. Inferred demand:
   frame/vertical-blank timing and interrupt generation, so the BIOS can leave
   its early pass. Owner 05-10 (timing/banking).
3. Observed: about 1.01 million REG_VRAMRW reads, roughly 100 thousand per
   pass, close to three passes over the 34,816-word video RAM. Inferred: a
   video-RAM read-back self-test whose result may be judged wrong by the
   current VRAM read path (read buffer, modulo and address behavior). Owner
   05-10, to be settled with the timing work or a focused video-register fix.
4. Observed: REG_DIPSW (byte read at $300001, 29 reads) is served from the
   cartridge program through this profile's existing bank-window model, so it
   does not fault but returns program data, not an I/O register value.
   Inferred: the $300000 input/DIP block needs a real mapping before any I/O
   based decision can be trusted. Owner 05-12 (sound/I/O/calendar).
5. Observed absence, so not yet demanded: REG_SOUND, REG_STATUS_A, REG_STATUS_B
   and REG_LSPCMODE reads, any read of the cartridge P1 window and any
   unsupported-opcode stop (CPU encodings, owner 05-11) and protection reads
   (owner 05-13). They are expected to appear only after items 2-4.

Plans 05-10..05-13 must re-run the qualifier after their changes and record
either `attract_start` (chunk, user_request) or this same kind of diagnosis;
"no further behavior demanded" may be recorded only after `attract_start`.

## Plan 05-09 import/load error taxonomy and selected-pair controls — 2026-10-12

Scope: MEDIA-02/03/04 gap G-05-3. Code at commits `bc0f7f9`, `beb2191` (red),
`2230db2` and `6837ed7`. Contract and per-class actions are in
`docs/ownership-and-errors.md` "MVS import and load errors".

Automated public evidence (synthetic archives, no commercial bytes):

| Command | Result |
| --- | --- |
| `ctest --preset sdk-debug -R '^(mvs_\|libretro_callback$)'` | 9 of 9 passed, including `mvs_import_mutation` (13 selected-class cases plus recovery, the memory and output classes, wrapper token table and negative-control derivation) and `mvs_callback_contract` (rejection log lines, next-load recovery) |
| RED evidence | Before the importer/adapter change, the new mutation cases failed on the planned assertions (shared status for set/BIOS causes, ZIP64 reported as a limit, no allocation seam) and the callback contract aborted at the first expected log line; the first-task case failed on exit code 1 versus the new missing-input code |

Local selected-pair negative controls (ignored `local/qualification/phase05-negative.json`,
tokens only; derived copies are created under the ignored local directory and
removed after each control; originals are never modified):

| Control | Class token |
| --- | --- |
| positive import of the selected pair | `imported` |
| BIOS archive absent | `missing_input` |
| game archive copy with one member removed | `unsupported_set` |
| BIOS archive rebuilt with the selected member zero-filled at the right size | `bios_incompatible` |
| BIOS archive with one payload byte flipped | `decompress_failed` |
| game archive copy padded beyond the 96 MiB source limit | `limit_exceeded` |
| game archive copy with a truncated end-of-central-directory record | `malformed` |

`python3 tools/mvs/qualify_local_boot.py --negative-controls` exited 0 with six
pairwise-distinct control classes. The report holds no paths, member names or
digests.

Limits stated plainly: MEDIA-04's selected-pair consumer evidence is local-only
automated evidence (importer plus native loader); the actual pinned RetroArch
import/load observation remains pending plan 05-15. The adapter's
`allocation failed` log line has no automated fault-injection test; the
importer's `memory` class is covered through a test-only build seam that is not
compiled into the shipping importer. Memory exhaustion of the real pair was not
exercised. The MEDIA-03 and MEDIA-04 rows above stay Pending.

## Plan 05-10 reruns — 2026-10-12

Scope: GAME-02 gap G-05-3, board timing/interrupt/banking increment. Tracked
content is public register names, enum values, encoding classes and counts only
(D-03): no PCs, fetched words, ROM bytes, hashes or paths. Evidence class of
every added behavior is the pinned MAME differential cross-checked against the
NeoGeo Development Wiki; see `docs/mvs-media.md` "Interrupts and timing"
(source rows S8-S17, `check_sources.py` reproduced 46 rows live).

### Rerun 1 — after the VBlank producer (Task 1)

One bounded `python3 tools/mvs/qualify_local_boot.py` run from a freshly deleted
report (exit 1, runner status written):

| Field | Value | Delta vs 05-08 |
|---|---|---|
| status | `guest_instruction_budget_exhausted`, 256 of 256 chunks | none |
| executed instructions | 32,255,007 | none |
| `interrupts_taken` / `irq_ack_writes` | 0 / 10 | none |
| `sr_mask_histogram` | all instructions at mask 7 | none |
| `pc_region_histogram` | all in the BIOS region | none |
| polled | `$3C0002` REG_VRAMRW 1,012,774 reads; `$300001` REG_DIPSW 29 reads | none |
| `attract_rejection` | `TRACE_OVERFLOW` (read first, per the 05-08 note) | none |
| watchdog pets / resets | 6,472,496 / 0 | none |

The result is byte-for-byte the 05-08 profile. The guest never lowers the mask,
so a correct VBlank source cannot change its path: the inferred 05-08 demand
(item 2, frame/vblank timing) is **not confirmed**. The behavior stays because
the plan named it, pinned sources fix it and `mvs_board_behavior` covers it, but
it is not what stops this run. `TRACE_OVERFLOW` here is still a consequence of
the stall, not a hidden acceptance (no USER-entry event precedes it).

### Classification of the first blocking signal (handoff, not an edit)

Method (scratch driver on the same bundle, nothing committed, counts and
encoding classes only): (a) sampling the boundary PC every million cycles shows
the BIOS repeating one pass of about 25.7 million cycles that ends with a
re-entry through the illegal-instruction vector at the BIOS reset slots, after
which its startup code performs the single `$3C000C` acknowledge of the next pass
(the 10 acknowledges are the 10 restarts, not a progress signal); the BIOS thus
reboots itself about ten times per run;
(b) the last instruction before each re-entry is a `MOVE.L An,(d16,An)` store
(source an address register, destination mode 101); (c) `gn_run_mvs` executes it
as `MOVEA.L An,An` (the decode mask of that branch ignores the destination mode
bits), overwrites A5 and advances the PC by two, so the displacement word is
fetched as an opcode; it falls in the reserved `EORI.L` destination class that an
earlier plan routes to vector 4, and the BIOS restarts; (d) with that one mask
corrected in a throwaway edit, the same run no longer restarts and instead
stops at the first unsupported-opcode fault on exactly that `MOVE.L An,(d16,An)`
encoding after 649,473 watchdog pets. The edit was reverted (`git diff` of
`experiments/` is clean). A scratch read counter over the same 256 chunks found
0 reads in `$200000-$2FFFFF`.

| Item | Owner | Row type | Reason |
|---|---|---|---|
| First blocking event: `MOVE.L An,(d16,An)` is mis-decoded as `MOVEA.L An,An` (silent wrong execution, contradicting the fail-closed rule in `docs/mvs-media.md`); once decoded strictly it is an unsupported encoding | 05-11 | handoff | owned-CPU encoding, file `experiments/owned_cpu/cpu.c`, not a declared file of this plan |
| 05-08 item 2, VBlank/frame timing | 05-10 (done) | implemented, unconfirmed | no effect on the selected run until the CPU item clears |
| 05-08 item 3, VRAM read-back path | 05-10 | not evidenced | the VRAM scan sections run on to the pass tail before each restart and the read path equals pinned `neosprite_base` `set_videoram_offset`/`get_videoram_data`; no change made |
| 05-08 item 4, `$300000` input block mapping | 05-12 | unchanged | 29 byte reads served from program bytes, still pending |
| Banked P2 window, LSPC line counter, timer interrupt, power-on IRQ3 | 05-10 (only if demanded) | not demanded | 0 window reads, `$3C0006` never read, no timer programming observed; the BIOS restarts before it could demand them, so this is a statement about this run only |
| Owned CPU interrupt-entry charge | 05-11 | finding | CPU charges 72 clocks (UM Table 7-15 per SUBSET.md) while `tests/owned_cpu/ORACLE.md` lists 44 (Table 8-14); `interrupts_taken` no longer depends on the number |

Next round: `/gsd-execute-phase 05 --ws first-playable-game` continues with plan
05-11, which must repair the decode, support the real encoding with a manual
timing citation and rerun the qualifier. GAME-02 stays Pending. This is a
handoff row, not `replan-required`: 05-11 is a later plan and owns the event.

### Task 2 closeout — demand-gated banking, line counter, timer interrupt

The loop ended after rerun 1 of the allowed 12: the first blocking signal is
owned by plan 05-11 (handoff row above), so no item of this plan's scope was
demanded and none was added. Specifically no banked P2 window or bank-select
behavior (0 reads in `$200000-$2FFFFF`), no LSPC mode/line-counter read
(`$3C0006` never read), no display-position interrupt programming and no
power-on IRQ3 handling (the guest never leaves mask 7) was demanded. Their
sources are pinned as rows S11, S12b, S16-S17 in `docs/mvs-media.md` so the
first run that demands one has its citation ready; the linear `$200000` mapping
and its known divergence from MAME's initial bank base are documented under
"Cartridge program windows". `MAX_RUN_CHUNKS 256u` in `tools/mvs/mvs_qualify.c`
is unchanged. Last row status: not `attract_start`; first blocking event is the
`MOVE.L An,(d16,An)` decode owned by 05-11 (handoff, not replan-required).

### Task 3 closeout — sanitizer, matrix, rights (2026-10-12)

| Command | Result |
|---|---|
| `ctest --preset sdk-asan-ubsan -R '^mvs_'` | 9 of 9 passed (includes `mvs_board_behavior`); no `runtime error` or AddressSanitizer output |
| `ctest --preset sdk-debug -R '^mvs_'` | 9 of 9 passed |
| `python3 tests/sdk/test_matrix_evidence.py` | passed (MVS lane inventory and the 9-test lane count updated with the new CTest) |
| `python3 tools/verify_sdk.py --suite matrix` | outcome pass: 1,440 assertions, 45 cases, 10 lanes; MVS lane lists the nine named tests |
| `python3 tools/verify_sdk.py --suite evidence` | outcome pass: 18 cases |
| `ctest --preset sdk-debug -R '^(qualification_runner\|runtime_writable_storage\|runtime_writable_storage_audit)$'` | 3 of 3 passed |
| `python3 tools/verify_playable.py --check-docs` | passed |
| `python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S1..S17` | exit 0, 46 rows re-fetched live; fabricated-excerpt and zeroed-digest controls rejected (`excerpt_absent`, `digest_mismatch`) |

Rights: the `tests/mvs/test_mvs.c` row now carries the committed sha256 and the
last-changing commit (`9dbb5a37f6d4...`), committed alone. The history allowlist
is untouched (plan 05-17 regenerates it once). `docs/mvs-media.md` describes the
program-window mapping in force and its divergence from MAME, and its claim
table keeps attract/start Not established (plan 05-13 owns the final claim).

## Plan 05-11 reruns — 2026-10-12

Scope: GAME-02 gap G-05-3, owned 68000 encodings demanded by the selected
guest (D-07, P05-C-08). Tracked content is mnemonic, size, effective-address
class, citations and counts only (D-03/T-05-48): no PCs, fetched words, ROM
bytes, hashes or paths. Each encoding below was implemented only after a rerun
stopped at it, test-first, with a Motorola citation, a flag/clock/bus-count
regression and an unobserved-neighbor control; see `docs/mvs-media.md` "Owned
68000 encodings added for the selected boot" and `tests/owned_cpu/ORACLE.md`.

Reading order note: when the runner status is `unsupported_guest_event` there
is no stall diagnosis block, so `diagnosis.attract_rejection` does not exist for
these reruns; the 05-10 `TRACE_OVERFLOW` reading is not carried over.
`MAX_RUN_CHUNKS 256u` was not changed and no PC was special-cased.

### Decode defect repair (before rerun 1)

The 05-10 handoff defect is confirmed and fixed: the `MOVEA.L An,An` branch
matched with a mask that ignored the destination mode, so `MOVE.L An,(d16,An)`
ran as a register copy (silent wrong execution). Regression first: the
reproduction stopped at the displacement word as an unsupported opcode instead
of storing; the mask now covers the full destination field.

### Rerun table (12 of the allowed 12)

| Rerun | Added encoding (mnemonic, size, EA class) | Citation (PRM / UM page) | Status after | Next first blocking signal | Owner |
|---:|---|---|---|---|---|
| 1 | `MOVE.L` An to `(d16,An)` | MOVE pp. 4-116 to 4-118 / Table 8-3 p. 8-3 | `unsupported_guest_event` | `CLR.B (d16,An)` | 05-11 |
| 2 | `CLR.B` `(d16,An)`, read before write | CLR pp. 4-73 to 4-74 / Table 8-6 p. 8-6 + Table 8-1 p. 8-2 | `unsupported_guest_event` | `TST.B (xxx).L` | 05-11 |
| 3 | `TST.B` `(xxx).L` | TST pp. 4-192 to 4-193 / Table 8-6 p. 8-6 + 8-1 p. 8-2 | `unsupported_guest_event` | `ADDQ.B #n,(xxx).L` | 05-11 |
| 4 | `ADDQ.B #1..8` `(xxx).L` | ADDQ pp. 4-11 to 4-12 / Table 8-5 p. 8-5 + 8-1 p. 8-2 | `unsupported_guest_event` | `CMPA.L (xxx).L,An` | 05-11 |
| 5 | `CMPA.L` `(xxx).L` to An | CMPA pp. 4-77 to 4-78 / Table 8-4 p. 8-4 + 8-1 p. 8-2 | `unsupported_guest_event` | `MOVE.L An,Dn` | 05-11 |
| 6 | `MOVE.L` An to Dn | MOVE pp. 4-116 to 4-118 / Table 8-3 p. 8-3 | `unsupported_guest_event` | `MOVE.B (An)+,Dn` | 05-11 |
| 7 | `MOVE.B` `(An)+` to Dn | MOVE; section 2.2.4 p. 2-6 / Table 8-2 p. 8-2 | `unsupported_guest_event` | `CMPI.B #imm,Dn` | 05-11 |
| 8 | `CMPI.B` immediate to Dn | CMPI pp. 4-79 to 4-80 / Table 8-5 p. 8-5 | `unsupported_guest_event` | `LSL.W #n,Dn` | 05-11 |
| 9 | `LSL.W #1..8` Dn | LSL pp. 4-113 to 4-115 / Table 8-7 p. 8-6 | `unsupported_guest_event` | `MOVEA.L (d8,PC,Xn),An` | 05-11 |
| 10 | `MOVEA.L` `(d8,PC,Xn)` to An | MOVEA pp. 4-119 to 4-120; section 2.2.12 p. 2-14 / Table 8-3 p. 8-3 | `unsupported_guest_event` | `JSR (An)` | 05-11 |
| 11 | `JSR` `(An)` | JSR p. 4-109 / Table 8-10 p. 8-8 | `unsupported_guest_event` | `MOVE.W (An)+,Dn` | 05-11 |
| 12 | `MOVE.W` `(An)+` to Dn | MOVE; section 2.2.4 p. 2-6 / Table 8-2 p. 8-2 | `unsupported_guest_event` | `BRA` with an 8-bit displacement | 05-11 |

Each rerun was one `python3 tools/mvs/qualify_local_boot.py` run (exit 1,
runner status written to the ignored report). Every added encoding also has a
row in `ORACLE.md` and an entry in `SUBSET.md`. Two older neighbor controls were
moved because their encodings became admitted (`MOVE.L An,Dn`, `MOVE.W (An)+,Dn`).
The watchdog pet count stayed at the value of the 05-10 throwaway run through
reruns 1-12, i.e. the guest executes a long straight-line stretch of the
BIOS between pets; nothing in these reruns touched sound, I/O, calendar or
protection regions.

### Stop condition and classification

The 12-rerun bound is spent with the first blocking signal still an
`unsupported_guest_event` owned by this plan (owned-CPU encoding: `BRA` with a
byte displacement, unsupported because the owned branch guard admits only
conditions 2-15). This is recorded as the exact first unsupported event, not as
`attract_start`.

| Item | Owner | Row type | Reason |
|---|---|---|---|
| Continuing owned-CPU encoding demand (next: `BRA` byte displacement, then whatever follows) | next gap plan (`/gsd-plan-phase 05 --ws first-playable-game --gaps`) | replan-required (superseded by the plan 05-20 outcome, see "Plan 05-20 reruns") | the CPU loop bound of this plan is spent; 05-12 (sound/I/O/calendar) and 05-13 (protection) have no demand of their own to react to until the guest gets past the CPU gaps, so their preconditions will read unmet |
| Non-CPU demands (sound/I/O/calendar, protection) | 05-12 / 05-13 | none observed | no rerun reached a bus access outside the already-modeled windows |
| Exception-entry timing table | 05-18 | resolved by 05-18 | the implemented 8-bit-bus Table 7-15 charges (reset 64, IRQ 72, address error 94, illegal/privilege/TRAP 62) were replaced by the MC68000 Table 8-14 values (40, 44, 50, 34) as one test-first baseline change; see the "Plan 05-18 baseline correction" section below, `ORACLE.md` "Exception-entry baseline correction" and `docs/mvs-media.md` "Exception-entry timing table selection" |
| `interrupts_taken` detection | 05-10 (consistent) | unchanged | it keys on the autovector, not on the charge, so a later charge correction cannot break it |
| Stack-bank mirror after A7-writing instructions | 05-19 | resolved by 05-19 | `write_address_register()` mirrors every A7 write into the active bank (SSP when SR.S is set, USP otherwise); `JSR`/`BSR`/`RTS` use the active stack; table-driven regression `address_register_writes_keep_the_active_stack_bank_consistent` plus the `test_state.c` MOVEA-to-A7 capture/restore case. Original finding: `MOVEA`-style and `LEA` writes to A7 left the banked `ssp`/`usp` stale |
| Older instruction-timing citations | 05-19 | resolved by 05-19 | every owned-CPU timing citation now names its MC68000 Section 8 table and printed page; the audit in `tests/owned_cpu/ORACLE.md` "Section 8 citation audit" found 5 clock differences, corrected test-first (Bcc byte/word not taken, DBcc expired, `MOVE.B Dn,(xxx).L`, `MOVEA.L (An)+,An`). Original finding: many comments cited UM Section 9 (MC68010) tables |
| Brief extension word with bits 10-8 set | 05-11 | rejected, documented | scale and full-format extension words are not MC68000 encodings; `MOVEA.L (d8,PC,Xn),An` returns unsupported for them |

GAME-02 stays Pending. No test, golden, budget or allowlist was relaxed.

### Task 3 closeout — sanitizer, docs, rights (2026-10-12)

| Command | Result |
|---|---|
| `ctest --preset owned-asan-ubsan` (cold configure and build) | 65 of 65 passed; no `runtime error` or AddressSanitizer output |
| `ctest --preset sdk-asan-ubsan -R '^mvs_'` | 9 of 9 passed |
| `ctest --preset owned-debug` / `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` | passed (30 fields, 10 compiled sources, 0 mutable globals) |
| `ctest --preset sdk-debug -R '^mvs_'` | 9 of 9 passed (matches `len(CTEST_CASES["mvs"])`) |
| `ctest --preset sdk-debug -R '^(qualification_runner\|runtime_writable_storage\|runtime_writable_storage_audit)$'` | 3 of 3 passed |
| `python3 tools/verify_playable.py --check-docs` | passed |
| `python3 -I tools/public_content.py --root . --history-revision HEAD` | outcome pass, no findings |

Rights: the `tests/owned_cpu/ORACLE.md` row is bound to the committed digest and
its last-changing commit, committed alone. The history allowlist is untouched
(plan 05-17 regenerates it once).

Tracer feedback gate: `<verify>` for Task 1 was re-run end to end after the
first demanded encoding (owned-debug build and tests, inventory check, MVS
lane); it passed, so expansion continued.

TDD evidence note: `workflow.tdd_mode` is false for this project and the Unity
reporter is not one of the formats `gsd check tdd-red-evidence` parses, so RED
evidence is the unmodified Unity failure line of the named test plus a manual
semantic assessment: each RED failed at the first status assertion (the run
ended at the unsupported opcode instead of completing the instruction), which
is exactly the planned behavior gap.

## Plan 05-18 baseline correction — 2026-10-12

Scope: GAME-02 gap G-05-3. The owned CPU exception-entry clocks moved from the
8-bit-bus Table 7-15 numbers to the MC68000 Table 8-14 numbers of M68000 User's
Manual Rev. 9.1 Section 8 (printed p. 8-11): reset 64 -> 40, autovector
interrupt 72 -> 44, address/bus error 94 -> 50, illegal instruction /
privilege violation / TRAP 62 -> 34. Both tables were re-read from a locally
fetched copy of the official PDF (ignored `local/sources/`, not committed)
before any edit. This is an intentional, cited baseline change per AGENTS.md;
no other expectation, budget, golden or allowlist changed.

### Changed-expectation summary

The full per-line table (161 rows) is in `tests/owned_cpu/ORACLE.md`, section
"Exception-entry baseline correction — 2026-10-12". Row counts by event:

| Event | Delta per event | Rows |
|---|---:|---:|
| reset recovery (request, charge, or total/request derived from it) | -24 | 124 (2 are renamed identifiers) |
| autovector interrupt entry | -28 | 13 |
| illegal instruction / privilege violation / TRAP | -28 | 9 |
| address / bus error | -44 | 15 |

Regenerated, not hand-edited: the diagnostic output digests in
`tools/sdk_evidence.py` (computed from the hand-derived 172 tuple after the
freshly built runner reported it) and `fixtures/diagnostic/manifest.json`
(`"values":[10,4663,1,172,172,0,12,302,1]`). MVS board tests: only the 15
reset-only budget runs changed (64 -> 40); no board expectation containing an
interrupt-entry total changed.

### RED and GREEN evidence

Step 1a RED (test commit with reset expectations only, previous CPU):
`ctest --preset sdk-debug -R '^sdk_diagnostic$'` failed with
`tests/sdk/test_sdk.c:123:original_guest_computes_named_results:FAIL: Expected 12 Was 10:sdk.run.instructions`
(the 172-cycle request ended before the final STOP), followed by
`...:failed_replacement_and_reset_preserve_owned_media:FAIL: Expected 1 Was 0:sdk.reset.restored-bss`,
`...:scenario_b_has_distinguishable_named_results:FAIL: Expected 1 Was 0:sdk.scenario-b.bss` and
`...:original_instruction_boundaries_match_manual_recipe:FAIL: Expected 40 Was 64:sdk.boundary.elapsed-this-call`.
`ctest --preset owned-debug -R 'timing|semantics'` failed 3 of 3 (the helper
`reset_with_program()` returned a host fault on the 64-cycle reset).

Step 2a RED (exception expectations only, reset already 40): owned-debug failed
`address_error_wrong_cycle_expectation` ("Expected 49 Was 94" instead of
"Was 50"), `trap_stacks_next_pc_then_addq_rte_resumes_stop` (Expected 34 Was 62),
`odd_word_source_stacks_manual_derived_address_error_frame` (Expected 50 Was 94),
`irq3_stays_masked_until_move_to_sr_then_enters_as_its_own_event` (Expected 44
Was 72), `stopped_cpu_wakes_on_a_level_seven_edge` (Expected 44 Was 72) and the
state-restore baseline setup, among others. The first RED run missed one
derived total (`odd_reset_vectors_and_odd_store_are_explicit`, 4 + 50 = 54,
found only after the constants changed); it was corrected as a separate
`test(05-18)` commit before the GREEN commit, and the correction is a row in the
ORACLE table.

GREEN: `RESET_EVENT_CYCLES` 40 (own commit, identity refreshed), then
`EXCEPTION_IRQ_CYCLES` 44, `EXCEPTION_ADDRESS_ERROR_CYCLES` 50 and
`EXCEPTION_INSTRUCTION_CYCLES` 34 at every preflight and charge site (own
commit, identity refreshed); no literal 72/94/62 remains in `cpu.c`.

TDD evidence note: `workflow.tdd_mode` is false and the Unity reporter is not
a format `gsd check tdd-red-evidence` parses, so RED evidence is the
unmodified Unity failure lines above plus manual assessment: each failure is a
status or elapsed-cycle assertion that differs only by the cited delta.

### Verification

| Command | Result |
|---|---|
| `ctest --preset owned-debug` | 65 of 65 passed |
| `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` | passed (30 fields, 10 compiled sources, 0 mutable globals) |
| `ctest --preset sdk-debug` | 52 of 52 passed (includes `mvs_board_behavior`) |
| `python3 tools/sdk_evidence.py --verify-manifest`; `python3 tools/verify_sdk.py --suite evidence`; `--suite matrix` | outcome pass |
| `ctest --preset owned-asan-ubsan` | 65 of 65 passed; no `runtime error` or AddressSanitizer output |
| `ctest --preset sdk-asan-ubsan` | 51 of 52 passed; the one failure is `runtime_writable_storage`, see below |
| `python3 tools/verify_playable.py --check-docs` | passed |

`runtime_writable_storage` fails only in the AddressSanitizer lane because the
audit lists ASan's own instrumentation symbols (`____asan_globals_registered`,
`l___unnamed_*`) as writable runtime storage; it passes in sdk-debug, and the
05-11 closeout ran that lane as `-R '^mvs_'` only. It does not
touch this plan's files and is logged in `deferred-items.md`, not fixed here.

### Selected rerun after the correction

| Rerun | Status | First blocking signal (class only) | Owner |
|---:|---|---|---|
| 1 | `unsupported_guest_event` | `BRA` with an 8-bit displacement (owned-CPU encoding, unchanged from the end of 05-11) | next gap plan (05-20 encoding demand) |

One `python3 tools/mvs/qualify_local_boot.py` run on the ignored local media; no
PCs, fetched words, paths or media hashes are recorded. The correction did not
move the first blocking signal; it only changes the interleaving of guest
execution against the 05-10 frame-clock positions. No encoding was added by
this plan, `MAX_RUN_CHUNKS` stays 256 and no PC was special-cased. GAME-02
stays Pending.

## Plan 05-19 correctness closeout

Plan 05-19 (2026-10-12) closed the two remaining 05-11 owned-CPU correctness
findings: the A7 stack-bank mirror and the Section 9 (MC68010) timing
citations. `workflow.tdd_mode` is false and the Unity reporter is not a format
`gsd check tdd-red-evidence` parses, so RED evidence is the unmodified Unity
failure lines below plus manual assessment (each failure differs only by the
cited stack-bank or Section 8 delta).

### RED evidence

| Step | Commit | Failure observed before the change |
|---|---|---|
| 1 stack bank, tracer | `12f2d30` | `movea_to_a7_keeps_active_bank_for_capture_and_restore:FAIL: Expected 0 Was 1` (capture rejects the stale banked pointer after `MOVEA.L Dn,A7`) |
| 2 every A-register writer | `d847577` | `address_register_writes_keep_the_active_stack_bank_consistent:FAIL: Expected 0 Was 1:MOVE.L #imm,(An)+` (first writer; capture rejected) |
| 3 Section 8 clocks | `0ab8c79` | `movea_long_postincrement...in_12_cycles:FAIL: Expected 24 Was 26`; `dbf_word...:FAIL: Expected 14 Was 16`; `bcc_word...:FAIL: Expected 12 Was 14`; `bcc_byte...:FAIL: Expected 8 Was 6`; `move_byte_data_register_to_absolute_long...:FAIL` (28-cycle budget ran past the program) |
| 3 MVS synthetic | `8b0386c` | `Assertion failed: (run.reason == GN_RUN_BUDGET && run.elapsed_cycles == 20u)` in `check_mvs_bus_fault_observation` against the 12-clock `MOVE.B Dn,(xxx).L` |

GREEN commits: `5c40a7f` (helper and `MOVEA.L Dn,An`), `3ed3c9d` (every other
A-register writer and the push/pop helpers), `3068814` (Section 8 clocks and
citations), then `c289134` (documentation). The mechanical check that no
decode/execute function assigns `address_registers[...]` directly prints
nothing; the only direct writers are the bank helpers, reset, state copy and
restore, and the test seeding entry point.

### Audit counts

43 audit rows (34 `cpu.c` rows plus 9 `docs/mvs-media.md` mirror rows). The 34
`cpu.c` rows: 29 `agrees`, 5 `corrected`. The 35 grep lines at planning time
map to the first 32 rows (several comments span two lines, and the Bcc and DBcc
comments cover more than one timing case); the audit also adds the `MOVEA.L
(An)+,An` Section 8 misreading found while re-reading Table 8-3 and the stale
Table 7-15 comment on the illegal-instruction path. Corrected values: Bcc byte
not taken 6 to 8, Bcc word not taken 10 to 12, DBcc counter expired 16 to 14
(Table 8-9, p. 8-7); `MOVE.B Dn,(xxx).L` 12 to 16 (Table 8-2, p. 8-2);
`MOVEA.L (An)+,An` 14 to 12 (Table 8-3, p. 8-3). Only `MOVE.B Dn,(xxx).L`
changed `tests/mvs/test_mvs.c` expectations (20, 36 and 24 for the three
synthetic derivations that contain it).

### Verification

| Command | Result |
|---|---|
| `ctest --preset owned-debug` | 65 of 65 passed |
| `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` | passed (30 fields, 10 compiled sources, 0 mutable globals) |
| `ctest --preset sdk-debug` | 52 of 52 passed |
| `ctest --preset owned-asan-ubsan` | 65 of 65 passed; no `runtime error` or AddressSanitizer output |
| `ctest --preset sdk-asan-ubsan -R '^mvs_'` | 9 of 9 passed; no `runtime error` or AddressSanitizer output (full lane 51 of 52, the one failure being the pre-existing `runtime_writable_storage`) |
| `python3 tools/verify_playable.py --check-docs` | passed |
| `python3 -I tools/public_content.py --root . --history-revision HEAD` | outcome pass (run after the rights-row commit) |

`runtime_writable_storage` still fails under the full `ctest --preset
sdk-asan-ubsan` lane for the ASan instrumentation symbols; this is the
pre-existing item in `deferred-items.md`, confirmed at the commit before 05-18,
and is not touched here.

### Selected rerun after the correctness closeout

| Rerun | Status | First blocking signal (class only) | Owner |
|---:|---|---|---|
| 1 | `unsupported_guest_event` | `BRA` with an 8-bit displacement (owned-CPU encoding, unchanged from 05-18) | next gap plan (05-20 encoding demand) |

One `python3 tools/mvs/qualify_local_boot.py` run on the ignored local media; no
PCs, fetched words, paths or media hashes are recorded. Correcting the
conditional-branch, DBcc, byte-store and `MOVEA.L (An)+,An` clocks did not move
the first blocking signal. No encoding was added by this plan, `MAX_RUN_CHUNKS`
stays 256 and no PC was special-cased. GAME-02 stays Pending.


## Plan 05-20 reruns — 2026-10-12

Scope: GAME-02 gap G-05-3, continued owned 68000 encoding demand on the
corrected Section 8 baseline (D-07, P05-C-08). Tracked content is mnemonic, size,
effective-address class, citations, status, owner and counts only (D-03/T-05-66):
no PCs, fetched words, ROM bytes, hashes or paths. Bound: rerun 0 (not counted)
plus at most 16 counted reruns; `C` is the counted total after each row.
`MAX_RUN_CHUNKS 256u` is unchanged and no PC is special-cased.

| Rerun | Added encoding (mnemonic, size, EA class) | Citation (PRM / UM page) | Status after | Next first blocking signal | Owner | C |
|---:|---|---|---|---|---|---:|
| 0 | none (plan-start rerun) | n/a | `unsupported_guest_event` | `BRA` with an 8-bit displacement (owned-CPU encoding, unchanged from 05-19) | 05-20 | 0 |
| 1 | `BRA.B` with a nonzero 8-bit displacement | PRM BRA p. 4-55 / Table 8-9 p. 8-7 | `unsupported_guest_event` | `MOVE.B` Dn to Dn (register direct) | 05-20 | 1 |
| 2 | `MOVE.B` Dn to Dn | PRM MOVE pp. 4-116 to 4-118 / Table 8-2 p. 8-2 | `unsupported_guest_event` | `ADDI.W #imm,Dn` | 05-20 | 2 |
| 3 | `ADDI.W #imm,Dn` | PRM ADDI pp. 4-9 to 4-10 / Table 8-5 p. 8-5 | `unsupported_guest_event` | `ANDI.W #imm,Dn` | 05-20 | 3 |
| 4 | `ANDI.W #imm,Dn` | PRM ANDI pp. 4-18 to 4-19 / Table 8-5 p. 8-5 | `unsupported_guest_event` | `OR.L` Dn to Dn (register direct source) | 05-20 | 4 |
| 5 | `OR.L` Dm to Dn (register direct) | PRM OR pp. 4-150 to 4-151 / Table 8-4 p. 8-4 (footnote **) | `unsupported_guest_event` | `MOVE.L #imm,(An)` (address register indirect destination) | 05-20 | 5 |
| 6 | `MOVE.L #imm,(An)` | PRM MOVE pp. 4-116 to 4-118 / Table 8-3 p. 8-3 | `unsupported_guest_event` | `CLR.B (xxx).L` | 05-20 | 6 |
| 7 | `CLR.B (xxx).L` | PRM CLR pp. 4-73 to 4-74 / Table 8-6 p. 8-6 + Table 8-1 p. 8-2 | `guest_instruction_budget_exhausted` (256 of 256 chunks, no unsupported event; `attract_rejection` `TRACE_OVERFLOW`, `interrupts_taken` 0, mask 7 throughout) | `$300001` REG_DIPSW input/DIP read (served from cartridge program bytes): the BIOS repeats its work-RAM and backup-RAM hardware memory-test routine instead of leaving it (handoff, I/O/status/DIP) | 05-12 | 7 |

Each rerun is one `python3 tools/mvs/qualify_local_boot.py` run on the ignored
local media (rerun 0 uncounted; reruns 1-7 counted, C = 7 of the allowed 16).
Rerun 1 to 6 ended `unsupported_guest_event`; rerun 7 ended
`guest_instruction_budget_exhausted` with no unsupported event.

### RED evidence and neighbor controls

Each added encoding has a `test(05-20): rerun <k> RED ...` commit before its
`feat(05-20): rerun <k> ...` commit. The unmodified Unity failure lines at the
RED commits were `Expected 8 Was 6` on the new regression for every row (the
runner returned unsupported opcode where the budget stop was expected); the
unobserved-neighbor tables (`BRA.W` and `BSR.B`; `MOVE.B An,Dn`, `MOVE.B Dn,-(An)`,
`MOVEA.B`, `MOVE.B Dn,(An)+`; `ADDI.B/.L`, `ADDI.W` to memory or An, `SUBI.W`;
`ANDI.B/.L`, `ANDI.W` to memory or SR, `ORI.W`; `OR.B/.W`, `OR.L` from memory,
`OR.L Dn,<ea>`, `DIVU`; `MOVE.W/.B #imm,(An)`, `MOVE.L #imm,-(An)`; `CLR.W/.L
(xxx).L`, `CLR.B (xxx).W`) all returned `OWNED_CPU_UNSUPPORTED_OPCODE` with no
write before and after the implementation. The inventory identity check reports
a stale test-source record at every RED commit (the test source changed before
the identity refresh); it passes again at each GREEN commit. Two older controls
were moved without weakening them because their encodings became admitted:
`MOVE.B D2,D2` in the `MOVE.W Dn,Dn` test (now `MOVE.B D2,-(A2)`) and `CLR.B
(xxx).L` in the CLR neighbor table (now `CLR.B (xxx).W`).

### Classification of the first blocking signal

Method (scratch driver on the same bundle, nothing committed, class and counts
only): per-chunk boundary sampling showed the BIOS alternating its work-RAM and
backup-RAM test passes (64 KB words, five fill/verify loops each) for all 256
chunks after one pass over the palette and video RAM tests, with the status mask
at 7 and no interrupt taken. The only polled input was `$300001` REG_DIPSW (46
reads, served from cartridge program bytes) besides the already-modeled VRAM data
register. A scratch run that answered that single byte with all ones left the
repeat after the work-RAM pass and stopped at an unsupported `LEA (d16,PC),An`,
so the repeat is caused by the unmodeled DIP/input read, not by CPU timing, an
interrupt source or banking.

| Item | Owner | Row type | Reason |
|---|---|---|---|
| Continuing owned-CPU encoding demand | 05-20 | none observed | rerun 7 stopped at no unsupported encoding; seven encodings were added within the bound (C = 7 of 16) |
| `$300001` REG_DIPSW input/DIP read served from program bytes (BIOS repeats its hardware memory test) | 05-12 | handoff | I/O/status/DIP signal; `src/instance.c` read handlers are 05-12 files, not declared by this plan |
| Next owned-CPU encoding after the DIP read is modeled | 05-20 loop continues (not run) | recorded | scratch evidence only: `LEA (d16,PC),An`; it is not a recorded rerun stop and is not implemented |
| Protection range | 05-13 | none observed | no access in `$200000-$2FFFFF` demanded by the stall |
| Sound latch/reply, calendar | 05-12 | none observed | no `$320000`/`$380000` or calendar access in the repeat |
| 05-11 CPU-demand `replan-required` row | 05-20 | superseded | the CPU loop continued on the Section 8 baseline and ended at a non-CPU handoff |

Last row: not `attract_start`; the first blocking signal is a handoff to 05-12.
GAME-02 stays Pending. `MAX_RUN_CHUNKS 256u` is unchanged, no PC was
special-cased and no test, golden, budget or allowlist was relaxed. Next:
`/gsd-execute-phase 05 --gaps-only --ws first-playable-game` continues with plan
05-12 (precondition branch (b)).

### Task 3 closeout — sanitizer, docs, rights (2026-10-12)

| Command | Result |
|---|---|
| `ctest --preset owned-asan-ubsan` | 65 of 65 passed; no `runtime error` or AddressSanitizer output |
| `ctest --preset sdk-asan-ubsan -R '^mvs_'` | 9 of 9 passed |
| `ctest --preset owned-debug` / `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` | 65 of 65 passed; inventory check passed |
| `ctest --preset sdk-debug -R '^mvs_'` | 9 of 9 passed |

`runtime_writable_storage` still fails under the full `ctest --preset
sdk-asan-ubsan` lane (ASan instrumentation symbols); this is the pre-existing item
in `deferred-items.md`, not touched here.

## Plan 05-12 reruns — 2026-10-12

Scope: GAME-02 gap G-05-3, sound-CPU handshake and I/O/status/calendar demand
(D-07, D-08, P05-C-08). Tracked content is register names, addresses, citations,
status, owner and counts only (D-03/T-05-37): no PCs, fetched words, ROM bytes,
hashes or paths. Bound: rerun 0 (not counted) plus at most 12 counted reruns; `C`
is the counted total after each row. `MAX_RUN_CHUNKS 256u` is unchanged and no PC
is special-cased.

Task 1 precondition: the last row of "Plan 05-20 reruns" is a `handoff` to 05-12
for the `$300001` REG_DIPSW input/DIP read (branch (b)). No `$320000` access, no
sound-reply polling pattern and no calendar access was observed in that stall.
Recorded: **sound handshake not demanded at this point** (row "Plan 05-20 reruns",
classification table, items "`$300001` REG_DIPSW ..." and "Sound latch/reply,
calendar"). Task 1 is therefore not run: no `src/mvs/mvs_sound.c`, no Z80 link into
the runtime, no `z80_candidate` change.

| Rerun | Added register (name, address) | Citation | Status after | Next first blocking signal | Owner | C |
|---:|---|---|---|---|---|---:|
| 0 | none (plan-start rerun) | n/a | `guest_instruction_budget_exhausted` (256 of 256 chunks, `TRACE_OVERFLOW`, `interrupts_taken` 0, mask 7 throughout) | `$300001` REG_DIPSW read served from cartridge program bytes (BIOS repeats its memory test); polled registers `$3c0002` and `$300001` (46 reads) | 05-12 | 0 |
| 1 | REG_DIPSW `$300001` (mask `0x01ff7e`) default `0xff`; program window bounded to `$200000-$2fffff` so other `$300000+` reads fault | pinned MAME `neogeo.cpp` DSW port defaults, `in0_edge_r`, read mirror (S19-S20b); wiki "Memory mapped registers" oldid 9288 (S18, S18b) | `unsupported_guest_event` (the BIOS left the memory-test repeat) | `LEA (d16,PC),An` (owned-CPU encoding, not implemented; same encoding class as the scratch observation in "Plan 05-20 reruns") | 05-20 loop (owned-CPU encoding) | 1 |

One counted rerun (C = 1 of the allowed 12). The `$300001` poll is gone from the
stall: the guest no longer repeats its memory test and reaches an owned-CPU
encoding. This confirms the 05-20 scratch diagnosis with a cited value (the DSW
default, not a guessed all-ones answer) and a regression.

### Classification of the first blocking signal

| Item | Owner | Row type | Reason |
|---|---|---|---|
| `LEA (d16,PC),An` unsupported (owned-CPU encoding) | 05-11 / 05-20 owned-CPU encoding loop (earlier in this round than 05-12; its plans are complete) | `replan-required` | not a sound, I/O, status or calendar signal, so 05-12 does not own it; no plan after 05-12 owns CPU encodings and 05-12 must not edit `experiments/owned_cpu/` superseded by the 05-21/05-22 outcome (plan 05-23): `LEA (d16,PC),An` was added by 05-21 rerun 1 and the loop continued to a later stop; see the '### Stop classification' table at the end of the Plan 05-21 reruns section. |
| Sound latch/reply (`$320000`), system status (`$380000`), P1/P2 inputs, calendar | 05-12 | none observed | no access reached in the rerun; not implemented (D-07 demand rule) |
| Protection range | 05-13 | none observed | no access in `$200000-$2fffff` demanded |

Last row: not `attract_start`. Plan 05-12 stops at an owner outside its scope:
`replan-required`, GAME-02 stays Pending, plan 05-13 and later plans are not
started in this run (their preconditions read the latest row). `MAX_RUN_CHUNKS
256u` is unchanged and no PC was special-cased. Next:
`/gsd-plan-phase 05 --ws first-playable-game --gaps` (an owned-CPU encoding plan
that adds `LEA (d16,PC),An` and continues the loop; later rounds then return to
sound/status/calendar demand when the guest reaches it).

### Task 3 closeout — sanitizer, matrix, rights (2026-10-12)

| Command | Result |
|---|---|
| `ctest --preset sdk-debug -R '^(mvs_\|z80_admission\|qualification_runner\|runtime_writable_storage\|runtime_writable_storage_audit)'` | 18 of 18 passed |
| `ctest --preset sdk-asan-ubsan -R '^(mvs_\|z80_admission)'` | 15 of 15 passed; no `runtime error` or AddressSanitizer output |
| `ctest --preset sdk-tsan -R '^(mvs_\|z80_admission)'` | 13 of 15 passed; `mvs_import_contract` and `mvs_import_mutation` fail to link their test importer (`___tsan_func_entry` undefined in the prebuilt zlib archive); this is an importer test-build/toolchain problem in files this plan did not touch, `mvs_board_behavior` and the Z80 lanes pass; recorded, not fixed here |
| `python3 tools/verify_sdk.py --suite matrix` / `tests/sdk/test_matrix_evidence.py` | pass (9 MVS ctest cases, installed static and shared package consumers pass) |
| `python3 tools/verify_playable.py --check-docs`, `public_content.py --history-revision HEAD` | pass (rights row for `tests/mvs/test_mvs.c` refreshed) |
| `python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S1,S18,S19,S20` | `sources ok: 58 rows` |
| grep for host clock calls under `src/` | none |

`runtime_writable_storage` still fails under the full `ctest --preset sdk-asan-ubsan`
lane (ASan instrumentation symbols); the pre-existing item in `deferred-items.md`,
not touched. `tests/chips/Z80-ADMISSION.md` is unchanged: Task 1 did not run.

## Plan 05-21 reruns — 2026-10-12

Scope: GAME-02 gap G-05-3, segment 1 of the sequential two-segment demand loop
(this plan, counted reruns 1-10; plan 05-22 owns counted reruns 11-20 in the same
table), D-07/P05-C-08/D-08. Tracked content is kind, mnemonic/size/EA class or
register name/address, citations, status, owner, row type and counts only
(D-03/T-05-72): no PCs, fetched words, ROM bytes, hashes or paths. Shared bound:
rerun 0 (not counted) plus at most 20 counted reruns across 05-21 and 05-22; `C`
is the counted total after each row. `MAX_RUN_CHUNKS 256u` is unchanged and no PC
is special-cased.

### Rerun table

| Rerun | Plan | Kind | Added item | Citation | Status after | Next first blocking signal | Owner | Row type | C |
|---:|---|---|---|---|---|---|---|---|---:|
| 0 | 05-21 | none (plan-start rerun) | none | n/a | `unsupported_guest_event` | `LEA (d16,PC),An` (owned-68000 encoding, R1; unchanged from the 05-12 stop) | 05-21 | continue (kind `cpu`) | 0 |
| 1 | 05-21 | cpu | `LEA (d16,PC),An` | PRM LEA p. 4-110 / Table 8-10 p. 8-8 (8(2/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `CMPM.B (Ay)+,(Ax)+` (owned-68000 encoding, R1) | 05-21 | continue (kind `cpu`) | 1 |
| 2 | 05-21 | cpu | `CMPM.B (Ay)+,(Ax)+` | PRM CMPM pp. 4-80 to 4-81 / Table 8-11 p. 8-9 (12(3/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `MOVE.L` Dm to Dn (register direct, owned-68000 encoding, R1) | 05-21 | continue (kind `cpu`) | 2 |
| 3 | 05-21 | cpu | `MOVE.L` Dm to Dn (register direct) | PRM MOVE pp. 4-116 to 4-118 / Table 8-3 p. 8-3 (4(1/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `MOVEM.L <list>,-(An)` (register-to-memory predecrement, owned-68000 encoding, R1) | 05-21 | continue (kind `cpu`) | 3 |
| 4 | 05-21 | cpu | `MOVEM.L <list>,-(An)` | PRM MOVEM pp. 4-127 to 4-130 / Table 8-10 p. 8-8 (8+8n(2/2n)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `MOVE.B (Ay)+,(Ax)+` (owned-68000 encoding, R1) | 05-21 | continue (kind `cpu`) | 4 |
| 5 | 05-21 | cpu | `MOVE.B (Ay)+,(Ax)+` | PRM MOVE pp. 4-116 to 4-118 / Table 8-2 p. 8-2 (12(2/1)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `MOVE.L Dn,(An)+` (owned-68000 encoding, R1) | 05-21 | continue (kind `cpu`) | 5 |
| 6 | 05-21 | cpu | `MOVE.L Dn,(An)+` | PRM MOVE pp. 4-116 to 4-118 / Table 8-3 p. 8-3 (12(1/2)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `ANDI.B #imm,Dn` (owned-68000 encoding, R1) | 05-21 | continue (kind `cpu`) | 6 |
| 7 | 05-21 | cpu | `ANDI.B #imm,Dn` | PRM ANDI pp. 4-18 to 4-19 / Table 8-5 p. 8-5 (8(2/0)); RED `Expected 8 Was 6` | `mvs_bus_access_fault` | byte write at `$380051` (uPD4990A control/data lines, R10, kind `calendar`) | 05-21 | continue (kind `calendar`) | 7 |
| 8 | 05-21 | calendar | uPD4990A control byte at `$380051` (data/clock/strobe lines, serial command register, shift register, timers; seed `GN_MVS_CALENDAR_EPOCH`) | S21 (pinned MAME neogeo.cpp, upd1990a.cpp, dirtc; seed is an emulator choice, not hardware-derived); RED guest write faulted (`gn_run_mvs == GN_STATUS_OK` assertion) | `unsupported_guest_event` | `ORI.B #imm,Dn` (owned-68000 encoding, R1) | 05-21 | continue (kind `cpu`) | 8 |
| 9 | 05-21 | cpu | `ORI.B #imm,Dn` | PRM ORI pp. 4-152 to 4-153 / Table 8-5 p. 8-5 (8(2/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `EORI.B #imm,Dn` (owned-68000 encoding, R1) | 05-21 | continue (kind `cpu`) | 9 |
| stop after 9 (R20, no run) | 05-21 | cpu | none: `EORI.B #imm,Dn` not implemented (RED written, then withdrawn) | PRM EORI pp. 4-101 to 4-102 / Table 8-5 p. 8-5 (8(2/0)) would apply | `unsupported_guest_event` (unchanged; no qualification run) | `EORI.B #imm,Dn` (owned-68000 encoding, R1 demand) is blocked: admitting it flips the valid-but-unimplemented control `EORI.B #imm,D0` in `tests/owned_cpu/test_timing.c` (test `illegal_eori_byte_reserved_ea_enters_vector_four`), a file this plan does not declare | none | `replan-required` (R20: a plan that declares `tests/owned_cpu/test_timing.c` must move that control to a still-unsupported neighbor, for example `EORI.B #imm,(An)`, without weakening it, then add `EORI.B #imm,Dn` test-first) | 9 |
| resume confirmation after rerun 9 | 05-22 | none | none: counted run made against the unrebuilt `sdk-debug` qualifier (pre-GREEN build) after `feat(05-22): rerun 10`; it observed the entry item again and is not an observation of the post-implementation state | n/a | `unsupported_guest_event` | `EORI.B #imm,Dn` (owned-68000 encoding, R1; unchanged because the qualifier binary predates the decode entry) | 05-22 | continue (kind `cpu`) | 10 |
| 10 | 05-22 | cpu | `EORI.B #imm,Dn` (also moved three controls to still-unsupported neighbors: the `valid_but_unimplemented` array of `illegal_eori_byte_reserved_ea_enters_vector_four` in `tests/owned_cpu/test_timing.c` and the `EORI.B #1,D0` entries of the ANDI.B and ORI.B neighbor tables, each to an `EORI` memory-destination or word form) | PRM EORI pp. 4-101 to 4-102 / Table 8-5 p. 8-5 (8(2/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `LSR.B #1,Dn` (owned-68000 shift encoding, R1) | 05-22 | continue (kind `cpu`) | 11 |
| 11 | 05-22 | cpu | `LSR.B #n,Dn` (count field 1-8) | PRM LSL/LSR pp. 4-113 to 4-115 / Table 8-7 p. 8-6 (6+2n(1/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `MOVE.B #imm,Dn` (owned-68000 encoding, R1) | 05-22 | continue (kind `cpu`) | 12 |
| 12 | 05-22 | cpu | `MOVE.B #imm,Dn` | PRM MOVE pp. 4-116 to 4-118 / Table 8-2 p. 8-2 (8(2/0)); RED `Expected 8 Was 6` | `mvs_bus_access_fault` | byte read at `$320001` (REG_STATUS_A: coin, service and uPD4990A output bits; R3, kind `io`) | 05-22 | continue (kind `io`) | 13 |
| 13 | 05-22 | io | REG_STATUS_A byte read at `$320001` (coin, service and sense bits constant; uPD4990A time pulse and data out read live from the calendar pins; mirror `0x01fffe`) | S22 (pinned MAME neogeo.cpp AUDIO_COIN port and upd1990a.cpp get_data_out; continuation rows b-j; reference-emulator differential); RED `Assertion failed: (gn_test_mvs_read_bus8(instance, address, &value) == GN_STATUS_OK)` | `unsupported_guest_event` | `EOR.B Dm,Dn` (owned-68000 encoding, R1) | 05-22 | continue (kind `cpu`) | 14 |
| 14 | 05-22 | cpu | `EOR.B Dm,Dn` | PRM EOR pp. 4-99 to 4-100 / Table 8-4 p. 8-4 (4(1/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `AND.B Dm,Dn` (owned-68000 encoding, R1) | 05-22 | continue (kind `cpu`) | 15 |
| 15 | 05-22 | cpu | `AND.B Dm,Dn` | PRM AND pp. 4-15 to 4-17 / Table 8-4 p. 8-4 (4(1/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `SUBI.B #imm,Dn` (owned-68000 encoding, R1) | 05-22 | continue (kind `cpu`) | 16 |
| 16 | 05-22 | cpu | `SUBI.B #imm,Dn` (also moved the `SUBI.B #1,D0` entry of the `EORI.B` neighbor table to `SUBI.W #1,D0`, still unsupported) | PRM SUBI pp. 4-181 to 4-182 / Table 8-5 p. 8-5 (8(2/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `CMPI.L #imm,(xxx).L` (owned-68000 encoding, R1) | 05-22 | continue (kind `cpu`) | 17 |
| 17 | 05-22 | cpu | `CMPI.L #imm,(xxx).L` | PRM CMPI pp. 4-79 to 4-80 / Table 8-5 p. 8-5 plus Table 8-1 p. 8-2 (28(7/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `LEA (xxx).W,An` (owned-68000 encoding, R1) | 05-22 | continue (kind `cpu`) | 18 |
| 18 | 05-22 | cpu | `LEA (xxx).W,An` | PRM LEA p. 4-110 / Table 8-10 p. 8-8 (8(2/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `ADD.B (An)+,Dn` (owned-68000 encoding, R1) | 05-22 | continue (kind `cpu`) | 19 |
| 19 | 05-22 | cpu | `ADD.B (An)+,Dn` | PRM ADD pp. 4-3 to 4-5 / Table 8-4 p. 8-4 plus Table 8-1 p. 8-2 (8(2/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `SUBQ.L #n,Dn` (owned-68000 encoding, R1) | 05-22 | continue (kind `cpu`) | 20 |
| stop after 19 (R23, no run) | 05-22 | cpu | none: `SUBQ.L #n,Dn` not implemented (total bound reached; no qualification run started at C 20) | PRM SUBQ and UM Table 8-5 p. 8-5 would apply (long to Dn 8(1/0)) | `unsupported_guest_event` (unchanged; no qualification run) | `SUBQ.L #n,Dn` (owned-68000 encoding, R1 demand, kind `cpu`) is the first blocking signal when the total bound was reached | none | `replan-required` (R23: the shared bound of 20 counted reruns across 05-21 and 05-22 is spent while a continue row, R1 kind `cpu` for `SUBQ.L #n,Dn`, is still first) | 20 |
| 0 (segment 3 start, bound C 50) | 05-25 | none | none | n/a | `unsupported_guest_event` | `SUBQ.L #n,Dn` (owned-68000 encoding, R1) | 05-25 | continue (kind `cpu`) | 20 |
| 20 | 05-25 | cpu | `SUBQ.L #n,Dn` | PRM SUBQ pp. 4-181 to 4-182 / Table 8-5 p. 8-5 (8(1/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `CMP.B (xxx).L,Dn` (owned-68000 encoding, R1) | 05-25 | continue (kind `cpu`) | 21 |
| 21 | 05-25 | cpu | `CMP.B (xxx).L,Dn` | PRM CMP pp. 4-75 to 4-76 / Table 8-4 p. 8-4 plus Table 8-1 p. 8-2 (16(4/0)); RED `Expected 8 Was 6` | `unsupported_guest_event` | `CLR.W (xxx).L` (owned-68000 encoding, R1) | 05-25 | continue (kind `cpu`) | 22 |
| 22 | 05-25 | cpu | `CLR.W (xxx).L` | PRM CLR pp. 4-73 to 4-74 / Table 8-6 p. 8-6 plus Table 8-1 p. 8-2 (20(4/1)); RED `Expected 8 Was 6`; control moved from CLR.W (xxx).L to CLR.W (xxx).W | `unsupported_guest_event` | `PEA (d16,PC)` (owned-68000 encoding, R1) | 05-25 | continue (kind `cpu`) | 23 |
| 23 | 05-25 | cpu | `PEA (d16,PC)` | PRM PEA p. 4-159 and PC-relative addressing p. 2-13 / Table 8-10 p. 8-8 (16(2/2)); RED `Expected 8 Was 6`; control moved from PEA (d16,PC) to PEA (xxx).W | `unsupported_guest_event` | `MOVE.B #imm,(d16,An)` (owned-68000 encoding, R1) | 05-25 | continue (kind `cpu`) | 24 |
| 24 | 05-25 | cpu | `MOVE.B #imm,(d16,An)` | PRM MOVE pp. 4-116 to 4-118 / Table 8-2 p. 8-2 (16(3/1)); RED `Expected 8 Was 6`; control moved from MOVE.B #imm,(d16,An) to MOVE.W #imm,(An) | `mvs_bus_access_fault` | `REG_STATUS_B high byte at $380000 (read, width 1)` (R3, kind `io`) | 05-25 | continue (kind `io`) | 25 |
| 25 | 05-25 | io | `REG_STATUS_B high byte at $380000` | S23-S23i (pinned MAME, reference-emulator differential); RED `check_status_b` successful-byte-read assertion failed | `mvs_bus_access_fault` | `System latch output 3 at $3a0007` (write, width 1, R3) | 05-25 | continue (kind `io`) | 26 |
| stop after 25 (R20, no run) | 05-25 | io | none: `System latch output 3 at $3a0007` not implemented; rerun 26 RED withdrawn with git revert | S24-S24e (pinned MAME, reference-emulator differential); no selected qualification run after rerun 25 | `mvs_bus_access_fault` (unchanged; no qualification run) | `System latch output 3 at $3a0007` (write, width 1) requires relocating the `wrong_saveram_latch_output` control in tests/mvs/test_mvs.c; its existing guest-write assertion expects GN_STATUS_CPU_FAILURE and would become GN_STATUS_OK | none | `replan-required` (R20: existing test expectation; CPU control-move exception does not cover this MVS control) | 26 |
| resume confirmation after rerun 25 | 05-27 | io | none (counted C27 confirmation; no item added) | S24-S24g (pinned MAME, reference-emulator differential; confirmation only) | `mvs_bus_access_fault` (fresh qualifier; guest executed) | `System latch output 2 at $3a0015` (write, width 1, R3, kind `io`) | 05-27 | continue (kind `io`) | 27 |
| 26 | 05-27 | io | system latch output 2 | S24f, S24g (pinned MAME system-latch behavior) | `unsupported_guest_event` (fresh qualifier; guest executed) | `CMPI.B #imm,(xxx).L` (owned CPU encoding; absolute-long effective address) | 05-27 | continue (kind `cpu`) | 28 |
| 27 | 05-27 | cpu | `CMPI.B #imm,(xxx).L` | PRM CMPI p. 4-79; UM Rev 9.1 Table 8-5 p. 8-5 + Table 8-1 p. 8-2 (8(2/0) + 12(3/0) = 20 cycles) | `unsupported_guest_event` (fresh qualifier; guest executed) | `MOVE.L Dn,d16(An)` (owned CPU encoding; displacement effective address) | 05-27 | continue (kind `cpu`) | 29 |
| 28 | 05-27 | cpu | `MOVE.L Dn,(d16,An)` | PRM MOVE pp. 4-116 to 4-118; UM Rev 9.1 Table 8-3 p. 8-3 Dn to (d16,An): 16(2/2) | `unsupported_guest_event` (fresh qualifier; guest executed) | `MOVE.B Dn,(An)+` (owned CPU encoding; postincrement address mode) | 05-27 | continue (kind `cpu`) | 30 |
| 29 | 05-27 | cpu | `MOVE.B Dn,(An)+` | PRM MOVE pp. 4-116 to 4-118; PRM §2.2.4; UM Rev 9.1 Table 8-2 p. 8-2 Dn to (An)+ byte: 8(1/1) | `unsupported_guest_event` (fresh qualifier; guest executed) | `OR.B Dn,Dn` (owned CPU encoding; data-register direct OR) | 05-27 | continue (kind `cpu`) | 31 |
| 30 | 05-27 | cpu | `OR.B Dn,Dn` | PRM OR pp. 4-150 to 4-151; UM Rev 9.1 Table 8-4 p. 8-4 OR byte op<ea>,Dn: 4(1/0)+ (Dn EA time zero) | `unsupported_guest_event` (fresh qualifier; guest executed) | `MOVE.B Dn,(d16,An)` (owned CPU encoding; register-to-displacement byte store) | 05-27 | continue (kind `cpu`) | 32 |
| 31 | 05-27 | cpu | `MOVE.B Dn,(d16,An)` | PRM MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2 Dn to (d16,An) byte: 12(2/1) | `unsupported_guest_event` (fresh qualifier; guest executed) | `MOVE.L (d16,An),(d16,An)` (owned CPU encoding; memory-to-memory displacement) | 05-27 | continue (kind `cpu`) | 33 |
| 32 | 05-27 | cpu | `MOVE.L (d16,An),(d16,An)` | PRM MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-3 p. 8-3: 28(5/2); RED accepted: expected budget, observed unsupported opcode | `unsupported_guest_event` (fresh qualifier; guest executed) | `MOVE.B (d16,An),(An)` (owned CPU encoding; memory displacement to address indirect) | 05-27 | continue (kind `cpu`) | 34 |
| 33 | 05-27 | cpu | `MOVE.B (d16,An),(An)` | PRM MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2 (d16,An) to (An) byte: 16(3/1); RED accepted: expected budget, observed unsupported opcode | `unsupported_guest_event` (fresh qualifier; guest executed) | `MOVE.B (d16,An),Dn` (owned CPU encoding; memory displacement to data register) | 05-27 | continue (kind `cpu`) | 35 |
| 34 | 05-27 | cpu | `MOVE.B (d16,An),Dn` | PRM MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2 (d16,An) to Dn byte: 12(3/0); RED accepted: expected budget, observed unsupported opcode | `unsupported_guest_event` (fresh qualifier; guest executed) | `MOVE.L Dn,(d8,An,Xn)` (owned CPU encoding; brief indexed destination) | 05-27 | continue (kind `cpu`) | 36 |
| 35 | 05-27 | cpu | `MOVE.L Dn,(d8,An,Xn)` | PRM §2.2.7 p. 2-9 and MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-3 p. 8-3 (Dn to indexed destination: 18(2/2)); RED accepted | `unsupported_guest_event` (fresh qualifier after rerun 35; guest executed) | `MOVE.L (d16,A4),(d8,A0,Xn)` (owned CPU encoding; displacement source to brief-indexed destination) | 05-27 | continue (kind `cpu`) | 37 |
| 36 | 05-27 | cpu | `MOVE.L (d16,An),(d8,An,Xn)` | PRM §2.2.7 p. 2-9 and MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-3 p. 8-3 (30(5/2)); RED accepted | `unsupported_guest_event` (fresh qualifier after rerun 36; guest executed) | `LEA (d8,A0,Xn),A0` (owned CPU encoding; brief indexed source to address register) | 05-27 | continue (kind `cpu`) | 38 |
| 37 | 05-27 | cpu | `LEA (d8,An,Xn),An` | PRM §2.2.7 p. 2-9 and LEA p. 4-110; UM Rev. 9.1 Table 8-10 p. 8-8 (12(2/0)); RED accepted; controls retained via indexed PEA/JMP and unsupported full-format LEA | `unsupported_guest_event` (fresh qualifier after rerun 37; guest executed) | `CMP.B (A5),D0` (owned CPU encoding; byte compare from address-indirect source) | 05-27 | continue (kind `cpu`) | 39 |
| 38 | 05-27 | cpu | `CMP.B (An),Dn` | PRM CMP pp. 4-75 to 4-76; UM Rev. 9.1 Table 8-4 p. 8-4 (4(1/0)+) and Table 8-1 p. 8-2 ((An) byte 4(1/0)): 8(2/0); RED accepted | `unsupported_guest_event` (fresh qualifier after rerun 38; guest executed) | `MOVE.B (d8,PC,Xn),D0` (owned CPU encoding; brief indexed PC-relative source to data register) | 05-27 | continue (kind `cpu`) | 40 |
| 39 | 05-27 | cpu | `MOVE.B (d8,PC,Xn),Dn` | PRM §2.2.12 p. 2-14; MOVE pp. 4-116 to 4-118; UM Rev. 9.1 Table 8-2 p. 8-2 ((d8,PC,Xn) to Dn: 14(3/0)); RED accepted; word/long and full/scaled controls retained | `unsupported_guest_event` (fresh qualifier after rerun 39; guest executed) | `SUBQ.B #1,D0` (owned CPU encoding; byte quick subtraction to data register) | 05-27 | continue (kind `cpu`) | 41 |
| 40 | 05-27 | cpu | `SUBQ.B #1,D0` | PRM SUBQ p. 4-181; UM Rev. 9.1 Table 8-5 p. 8-5 (byte quick subtraction to Dn: 4(1/0)); RED accepted (planned budget 8, observed unsupported) | `unsupported_guest_event` (fresh qualifier after rerun 40; guest executed) | `CLR.L (d16,A0)` (owned CPU encoding; long clear using address-register displacement) | 05-27 | continue (kind `cpu`) | 42 |
| 41 | 05-27 | cpu | `CLR.L (d16,An)` | PRM CLR pp. 4-73 to 4-74; UM Rev. 9.1 Table 8-6 p. 8-6 (12(1/2)+) + Table 8-1 p. 8-2 ((d16,An) long: 12(3/0)) = 24(4/2); RED accepted; long indirect, byte and word controls retained | `mvs_bus_access_fault` (fresh qualifier after rerun 41; guest executed) | `TEST` port byte read at `$300081` (MAME `TEST` input decode, S20c; kind `io`) | 05-27 | continue (kind `io`) | 43 |
| 42 | 05-27 | io | TEST input port low-byte read at `$300081` (MAME TEST decode; mirror `0x01ff7e`) | S20c-S20d (pinned MAME; emulator-source differential); RED `check_io_status` successful read assertion failed | `unsupported_guest_event` (fresh qualifier; guest executed; wrapper exit 1) | `BTST #imm,D0` (owned 68000 instruction; static bit test in data register) | 05-27 | continue (kind `cpu`) | 44 |
| 43 | 05-27 | cpu | `BTST #imm,Dn` (static immediate bit test in Dn, modulo-32 bit number) | PRM BTST p. 4-60; UM Rev. 9.1 Table 8-4 p. 8-4 (static long-to-Dn: 10(2/0)); RED accepted: expected `OWNED_CPU_BUDGET`, observed `OWNED_CPU_UNSUPPORTED_OPCODE`; flag, modulo, bus-count and neighbor controls passed | `mvs_bus_access_fault` (fresh qualifier after rerun 43; guest executed; wrapper exit 1) | sound command byte write at `$320000` (pinned MAME audio-command map, S25; kind `sound`) | 05-27 | continue (kind `sound`) | 45 |
| stop after 43 (R20, no run) | 05-27 | sound | none: serving the `$320000` command write requires updating `tests/chips/Z80-ADMISSION.md`, outside this plan's 15-path allowance | S25-S25g (pinned MAME command, reply and NMI map; emulator differential only) | `mvs_bus_access_fault` (C45 preserved; no further qualification run) | `$320000` sound command byte write remains first; successor plan must update the Z80 runtime claim boundary for the named synthetic handshake before runtime integration | none | replan-required (R20: declare and update `tests/chips/Z80-ADMISSION.md`; replace its test-target-only status with the exact rights-clear synthetic command/NMI/reply workload boundary, retaining private-driver and physical-board uncertainty) | 45 |
| 44 | 05-27 | sound | Source-qualified sound command/NMI/reply handshake for the observed sound-command demand (synthetic audio-program controls only) | S25-S25g (pinned MAME command, reply and NMI map; emulator differential only); RED sound-command regression accepted; repaired sound tests and current Debug gates pass | `native_execution_error` (fresh qualifier; no first-event detail in the safe report) | `native_execution_error` (R22 producer/run status; no further guest signal is classified) | none | replan-required (R22: native runner returned `native_execution_error` with media present; diagnose before any further observation) | 46 |
| 45 | 05-32 | sound | One carried C47 diagnostic after all gates and clear review | Current gates and same-run review pass; exact post-review G3 passed | `native_execution_error` (qualifier exit 1; native invocation attempted; guest executed; `sound_cpu` / `bus_access` / `bus_failure`) | No accepted R17/R18/R19 or unchanged 05-13 handoff | 05-32 | halted/blocked; C47 consumed; Routing: halt; next discriminator: source/debug the sound CPU bus-access failure; no retry | 47 |
| 46 | 05-38 | sound | One authorized C48 after fresh qualification entry | All32 actual gates passed; independent receipt review clear | `native_execution_error` (one attempted native invocation; guest executed) | Source-unqualified sound-CPU bus-access failure; no R17/R18/R19 handoff | 05-38 | halted/blocked; C48 spent; original audit failed; C49 unspent; Routing: halt | 48 |
| 47 | debug-C49 | sound diagnostic | One explicitly approved diagnostic exception before material repair; owner `phase05-c48-sound-bus-diagnostic`, independent of halted05-38 | Reviewed native/control closure and applicable gates; unchanged151file admission immediately before the sole call | One attempted native invocation, exit1; first rejected sound callback captured privately | C49 reached unmapped sound-I/O write rejection; exact C48 cause remains UNKNOWN; no acceptance or R17/R18/R19 handoff | debug-C49 | C49 spent; halt for source-qualified synthetic diagnosis/repair only; no selected retry or C50 | 49 |
| 48 | debug-C50 | post-repair observation | User-approved final observation; owner `phase05-c50-post-repair-observation`, separate from historical owners/pins | Fresh affected checks, independent current-source review and135file admission immediately reverified | One attempted native invocation, exit0; producer status `mvs_bus_access_fault`; no sound-callback fault captured | Valid main-bus access-fault class; exact access/cause not retained; exit0 is not acceptance or an R17/R18/R19 handoff | debug-C50 | C50 spent; total50 exhausted; no retry/reset/C51; stop at the debug boundary | 50 |


### Stop classification (plan 05-21, segment 1)

| Item | Owner | Row type | Reason |
|---|---|---|---|
| `EORI.B #imm,Dn` (owned-68000 encoding, the first blocking signal after rerun 9) | none until replanned | `replan-required` (R20) | admitting it flips the valid-but-unimplemented control `EORI.B #imm,D0` in `tests/owned_cpu/test_timing.c`, which this plan does not declare; the regression and decode were written and verified (only that control failed), then withdrawn |
| Calendar status bits at `$320001` (data out, time pulse) | 05-22 or the next loop owner | none observed | no read demanded yet; the output pins are kept as state |
| Sound latch pair at `$320000` | 05-22 or the next loop owner | none observed | no access reached |
| Protection range | 05-13 | none observed | no access in `$2fffe0-$2fffef` demanded |
| Counted reruns | n/a | C = 9 of 10 for this segment | the R23 handoff did not trigger; the R20 stop came first |

### Plan 05-21 in-plan review

Verdict: no open correctness defect found in the committed changes; one
procedural gap stays open. A fresh-context reviewer subagent could not be
spawned from the executor's tool set, so the review below was done by the
executor against the plan's checklist and is recorded as `open: independent
reviewer` for the orchestrator or plan 05-23 to cover (for example with
`/gsd-code-review 05`).

| # | Finding | Disposition |
|---|---|---|
| 1 | Uncited values: every owned-68000 addition cites a PRM page and a User's Manual Rev. 9.1 Section 8 table with its printed page in the code comment and the regression comment; the calendar behavior cites S21 and its lettered continuation rows, re-fetched by `check_sources.py` (79 rows ok); the power-on seed is labeled an emulator choice | none open |
| 2 | Widened decode guards: each guard names one size and one EA class (`LEA` source mode 111/010 only, `CMPM.B`, `MOVE.L` Dn to Dn and Dn to (An)+, `MOVEM.L` list to -(An), `MOVE.B` (An)+ to (An)+, `ANDI.B`/`ORI.B` to Dn); each has a table of unobserved neighbors that still return unsupported with no side effect | none open |
| 3 | Per-instance and global state: the calendar lives in `gn_image`; the only statics added are `const` arrays; the epoch check and the host-clock scan over `src/` pass | none open |
| 4 | Timing sections: only Section 8 tables are cited; none of Section 7 or 9 | none open |
| 5 | Test-first deviations: the rerun 3 RED regression encoded one case with the wrong destination mode (corrected together with its GREEN); the rerun 8 RED commit carried the two test-only hook scaffolds in `src/` so that the regression could compile; the rerun 8 GREEN corrected the timing expectation to the free-running chip tick phase (the RED expectation ignored the carried remainder) | recorded; the failing RED lines are the ones kept in the rows |
| 6 | Controls moved because an encoding became admitted (not weakened): `MOVE.L D1,D4`, `MOVE.L D1,(A2)+`, `ANDI.B #1,D0`, the old `LEA` mode control and the plan's own neighbor tables | recorded |
| 7 | `MOVEM.L` register-to-memory at an odd address returns the address-error status like the existing postincrement form instead of entering the exception; `MOVE.L Dn,(An)+` does enter it | open, not demanded; revisit if a run reaches it |
| 8 | Calendar approximations: sub-second divider phase after time set, first-pulse phase, test mode (fault), leap day and the weekday encoding are not hardware-established | documented in `docs/mvs-media.md`; test mode is a recorded fault, not a sink |
| 9 | `EORI.B #imm,Dn` blocked by the undeclared `tests/owned_cpu/test_timing.c` control | open: needs `tests/owned_cpu/test_timing.c` (R20); 05-23 lists it in the stop classification |
| 10 | PCs, fetched words, ROM bytes, digests or paths in tracked files: none found; content gate G exits 0 over all loop commits | none open |

Sanitizer and closeout lanes (all at the final code revision of this plan):

| Command | Result |
|---|---|
| `ctest --preset owned-asan-ubsan` | 65 of 65 passed; no `runtime error` or AddressSanitizer output |
| `ctest --preset sdk-asan-ubsan -E '^runtime_writable_storage$'` | 51 of 51 passed; `runtime_writable_storage` is the known `deferred-items.md` ASan exclusion, not run |
| `ctest --preset sdk-tsan` | not required: the sound handshake and the Z80 link were not integrated |
| `ctest --preset owned-debug` and `inventory.py check` | 65 of 65 passed; inventory check passed |
| `ctest --preset sdk-debug` (full) | 52 of 52 passed |
| `ctest --preset sdk-debug -R '^(qualification_runner\|runtime_writable_storage\|runtime_writable_storage_audit)$'` and `verify_sdk.py --suite matrix` | passed |
| `check_sources.py --require S1,S21,S9,S20` and the host-clock scan over `src/` | `sources ok: 79 rows`; no host clock call |

`MAX_RUN_CHUNKS 256u` is unchanged, no PC was special-cased and no test,
golden, budget or allowlist was relaxed. GAME-02 stays Pending.

### Plan 05-22 precondition

Entry: E2 (run). The last '### Rerun table' row is plan 05-21's R20 stop row:
Rerun `stop after 9 (R20, no run)`, Plan 05-21, row type `replan-required` (R20,
naming `EORI.B #imm,Dn` and `tests/owned_cpu/test_timing.c`), owner none, C 9.
Plan 05-22 declares that file, so the cause is removed. Run Plan 05-22: run from
iteration k = 10 with `EORI.B #imm,Dn`. Resume state (c): the local report is not
newer than the 05-21 stop-row commit, so no counted run precedes iteration 10.
PLAN_HEAD_BEFORE = 301eb6010775 (abbreviated to 12 hex digits so the closeout hex scan stays clean).

### Plan 05-22 in-plan review

Verdict: no open correctness defect found in the committed changes; the total
bound stopped the loop (R23) while a continue row is still first. A
fresh-context reviewer subagent could not be spawned from the executor's tool
set, so this review was done by the executor against the plan's checklist and
stays recorded as `open: independent reviewer` (carried from 05-21) for the
orchestrator or plan 05-23 to cover (for example with `/gsd-code-review 05`).

| # | Finding | Disposition |
|---|---|---|
| 1 | Uncited values: each owned-68000 addition cites a PRM page and a User's Manual Rev. 9.1 Section 8 table with its printed page in the code and regression comments (EORI Table 8-5, LSR Table 8-7, MOVE.B immediate Table 8-2, EOR and AND Table 8-4, SUBI and CMPI Table 8-5, LEA Table 8-10, ADD Table 8-4; EA times from Table 8-1). REG_STATUS_A cites S22 and its continuation rows, re-fetched by `check_sources.py` (89 rows ok) | none open |
| 2 | Widened decode guards: every guard names one size and one EA class (`EORI.B`/`SUBI.B`/`MOVE.B #imm` to Dn, `LSR.B #n,Dn`, `EOR.B`/`AND.B Dm,Dn`, exact `CMPI.L #imm,(xxx).L`, `LEA (xxx).W`, `ADD.B (An)+,Dn`); each has a neighbor table that still returns unsupported with no side effect | none open |
| 3 | Per-instance and global state: the status register is read live from the per-instance calendar pins; the only added statics are none; no host clock, input or file call under `src/` (scan and epoch check pass) | none open |
| 4 | Timing sections: only Section 8 tables are cited; none of Section 7 or 9 | none open |
| 5 | Controls moved because an encoding became admitted, with old and new encoding class: `EORI.B #imm,D0` array of `illegal_eori_byte_reserved_ea_enters_vector_four` in test_timing.c to `EORI.B #imm,(A0)`; the two `EORI.B #1,D0` entries of the ANDI.B and ORI.B tables to `EORI.W #1,(A0)`; the `SUBI.B #1,D0` entry of the EORI.B table to `SUBI.W #1,D0`. Each is still unsupported and no assertion changed (control check ok) | recorded |
| 6 | Test-first deviations: the rerun 13 RED test had a stray first strobe that executed REGISTER HOLD; corrected in the GREEN together with its citation comment | recorded |
| 7 | Process: `tools/mvs/qualify_local_boot.py` runs the already built `build/sdk-debug/mvs_qualify` and does not rebuild it. One counted run after the rerun 10 GREEN used the stale binary, so it is recorded as the `resume confirmation after rerun 9` row (it re-observed the entry item) and cost one of the 20 counted reruns. Every later run was preceded by a build of the sdk-debug preset | recorded; 05-23 or a later loop owner should rebuild before each run |
| 8 | Label mismatch carried from the plan: `move_byte_postincrement_neighbors_stay_unsupported` entry `{0x14, 0x99}` is labelled `MOVE.B (A1)+,(A2)+` but encodes `MOVE.B (A1)+,(A2)` | open, label only, not demanded |
| 9 | 05-21 finding 9 (`open: needs tests/owned_cpu/test_timing.c`) | resolved by rerun 10 (control moved, `EORI.B #imm,Dn` admitted) |
| 10 | 05-21 finding 7 (`MOVEM.L` register-to-memory at an odd address returns the address-error status) | still open, not demanded |
| 11 | REG_STATUS_A approximations: bit 5 (4-slot sense) reads 0 from the pinned source and the physical board sense is not established; coin and service bits are constant because no host input exists; the sound reply byte at `$320000` is not served | documented in `docs/mvs-media.md`; reply read stays a recorded fault until a run demands it (R11) |
| 12 | PCs, fetched words, ROM bytes, digests or paths in tracked files: none found. Synthetic regression programs carry the encoding of the instruction under test, which is not a fetched word | none open |

Sanitizer and closeout lanes (all at the final code revision of this plan):

| Command | Result |
|---|---|
| `ctest --preset owned-asan-ubsan` | 65 of 65 passed; no `runtime error` or AddressSanitizer output |
| `ctest --preset sdk-asan-ubsan -E '^runtime_writable_storage$'` | 51 of 51 passed; `runtime_writable_storage` is the known `deferred-items.md` ASan exclusion, not run |
| `ctest --preset sdk-tsan` | not required: the sound handshake and the Z80 link were not integrated |
| `ctest --preset owned-debug` and `inventory.py check` | 65 of 65 passed; inventory check passed |
| `ctest --preset sdk-debug -R '^(mvs_\|z80_admission\|runtime_writable_storage\|qualification_runner\|runtime_writable_storage_audit)'` | 18 of 18 passed |
| `verify_sdk.py --suite matrix`, `test_matrix_evidence.py`, `check_z80_source.py` | passed |
| `check_sources.py --require S1,S20,S21,S22,S9` and the host-clock and epoch scans over `src/` | `sources ok: 89 rows`; no host clock call; epoch check passed |

`MAX_RUN_CHUNKS 256u` is unchanged, no PC was special-cased and no test,
golden, budget or allowlist was relaxed. Counted reruns used: 20 of 20 (9 in
05-21; in 05-22 reruns 10-19 plus one stale-binary confirmation). GAME-02 stays
Pending.

### Stop classification

Plan 05-23 classification of the two-segment demand loop (05-21 counted reruns 1-9, 05-22 counted reruns 10-19 plus one resume confirmation; C 20 of 20). Rows follow the numbered stop table of plan 05-21 (R1-R25). Tracked content is class names, mnemonics, register names, rerun numbers and owners only. The segment-1 table above ('### Stop classification (plan 05-21, segment 1)') stays as provenance; this table is the current classification. No '### Rerun table' row was changed.

| Row | Signal class | Observed (rerun numbers) | Owner | Row type | Reason |
|---|---|---|---|---|---|
| R1 | `unsupported_guest_event` on an owned-68000 encoding | rerun 0 through 6, 8 through 11, 13 through 19 and the resume confirmation row (`LEA (d16,PC),An` first, `SUBQ.L #n,Dn` last) | 05-21 / 05-22 | continue (kind `cpu`) | 17 encodings were added test-first (rerun rows 1-7, 9-12, 14-19); the final R1 signal `SUBQ.L #n,Dn` was first when the bound was reached |
| R2 | `unsupported_guest_event` on an unmodeled exception or trap path | none observed | 05-21 | continue (kind `cpu`) | no exception or TRAP path was demanded |
| R3 | `mvs_bus_access_fault` in `$300000-$3fffff`, other than the sound latch pair and the calendar lines | rerun 12 (byte read at `$320001`, REG_STATUS_A) | 05-22 | continue (kind `io`) | implemented at rerun 13 from the S22 family |
| R4 | `mvs_bus_access_fault` in a device window outside `$300000-$3fffff` with a cited, additive source | none observed | 05-21 | continue (kind `board`) | no such window was demanded |
| R5 | same window with no fetched source or a changed mapping | none observed | none | `replan-required` | not reached |
| R6 | `mvs_bus_access_fault` at an address no pinned source maps | none observed | none | `replan-required` | not reached |
| R7 | interrupt or timer demand pinned in S8-S17, or a STOP wait | none observed | 05-21 | continue (kind `board`) | no interrupt was taken and no STOP wait was reached |
| R8 | interrupt, timer or STOP wait with a new source | none observed | 05-21 | continue (kind `board`, new S-row) | not reached |
| R9 | R8 demand with no fetchable source or needing the clock architecture changed | none observed | none | `replan-required` | not reached |
| R10 | uPD4990A calendar line access | rerun 7 (byte write at `$380051`) | 05-21 | continue (kind `calendar`) | implemented at rerun 8 from the S21 family |
| R11 | `$320000` sound command write, reply read or reply-polling pattern | none observed | 05-21 | continue (kind `sound`) | no access to the sound latch pair was demanded; the reply byte at `$320000` remains a recorded fault |
| R12 | Z80-side access to a non-YM2610 audio-map function | none observed | 05-21 | continue (kind `sound`) | the Z80 was not linked into the runtime |
| R13 | Z80 read of a YM2610 status port with a cited value | none observed | 05-21 | continue (kind `sound`, new S-row) | not reached |
| R14 | Z80 write to a YM2610 port needing no guest-visible effect | none observed | 05-21 | continue (kind `sound`, new S-row) | not reached |
| R15 | YM2610 access with an uncited value or needing timer, IRQ or audible state | none observed | none (Phase 07) | `replan-required` | not reached |
| R16 | missing or wrong Z80 result traced to a Z80 instruction | none observed | none | `replan-required` | not reached |
| R17 | read or write in `$2fffe0-$2fffef` (cartridge protection device) | none observed | 05-13 | `handoff` | no access in the protection range was demanded before the stop |
| R18 | `attract_start` | none observed | 05-13 | `attract_start` | not reached |
| R19 | `guest_instruction_budget_exhausted` with sustained forward progress | none observed | 05-13 (Condition B) | `handoff` | every counted run ended at an unsupported encoding or a bus fault, never at a budget exhaustion |
| R20 | a demand that changes an existing behavior, test expectation, golden, budget or contract | stop after 9 (`EORI.B #imm,Dn` would flip a control in `tests/owned_cpu/test_timing.c`, a file 05-21 did not declare) | none, then 05-22 | `replan-required`, resolved | 05-22 declared that file and ran its E2 entry: rerun 10 admitted `EORI.B #imm,Dn` and moved three controls to still-unsupported neighbors without weakening an assertion; no later R20 stop occurred |
| R21 | `guest_stopped`, repeating stall or undiagnosable exhaustion | none observed | none | `replan-required` | not reached |
| R22 | wrapper failure with media present | none observed | none | `replan-required` | not reached; one stale qualifier binary cost a counted run (resume confirmation row), which is a process finding, not a wrapper failure |
| R23 | segment or total bound reached while a continue row is first | stop after 19 (shared bound of 20 counted reruns spent; `SUBQ.L #n,Dn`, R1 kind `cpu`, still first); segment 1 did not trigger it (C 9 of 10) | none (no later loop segment) | `replan-required` | the last '### Rerun table' row; this is the loop's final stop |
| R24 | catch-all: status or address class not matched above | none observed | none | `replan-required` | not reached |
| R25 | local media absent | none observed | environment | sentinel row | media was present for every counted run |

Classification of the loop's stop: the last '### Rerun table' row is `stop after 19 (R23, no run)`, row type `replan-required` (R23), owner none, C 20, naming `SUBQ.L #n,Dn` (an owned-68000 encoding, R1, kind `cpu`) as the first blocking signal. It is a total-bound stop, not an undiagnosable stall and not a design obstruction: the guest advanced through 17 encodings, the calendar control byte and the REG_STATUS_A byte without a new class of demand. The 05-12 `replan-required` row for `LEA (d16,PC),An` is superseded by this outcome (see the note in '## Plan 05-12 reruns').

Plan 05-13 precondition: not met. The last row is neither a protection-range `handoff` to 05-13, an `attract_start` row, a Condition B `handoff` nor the media sentinel, so 05-13 takes its branch (c) and does not start. No protection-range access and no `attract_start` was observed. GAME-02 stays Pending.

Open review findings of both segments:

| Finding | Source | Disposition |
|---|---|---|
| `open: independent reviewer` | 05-21 in-plan review, carried by 05-22 | open; no fresh-context reviewer could be spawned by the executors of 05-21, 05-22 or 05-23. Cover with `/gsd-code-review 05 --ws first-playable-game` before the phase is verified |
| `MOVEM.L` register-to-memory at an odd address returns the address-error status instead of entering the exception (05-21 finding 7, 05-22 finding 10) | 05-21 / 05-22 | open, not demanded; revisit if a run reaches it |
| 05-21 finding 9 (`open: needs tests/owned_cpu/test_timing.c`) | 05-21 | resolved by 05-22 rerun 10 (control moved, `EORI.B #imm,Dn` admitted) |
| Label mismatch: `move_byte_postincrement_neighbors_stay_unsupported` entry labelled `MOVE.B (A1)+,(A2)+` encodes `MOVE.B (A1)+,(A2)` (05-22 finding 8) | 05-22 | open, label only, not demanded |
| `tools/mvs/qualify_local_boot.py` runs the already built qualifier and does not rebuild it (05-22 finding 7) | 05-22 | open process finding; rebuild `build/sdk-debug` before every qualification run (it cost one counted rerun) |
| Calendar approximations (sub-second phase, first-pulse phase, test mode, leap day, weekday encoding) and REG_STATUS_A approximations (bit 5 sense, constant coin and service bits) | 05-21 finding 8, 05-22 finding 11 | open uncertainty, documented in `docs/mvs-media.md` as not established |
| Plan 05-23 transcription | 05-23 | no disagreement found between a regression's citation comment and the implemented expectation for any of the 17 transcribed encodings. The source manifest records the sha256 of `tests/owned_cpu/ORACLE.md` and `experiments/owned_cpu/SUBSET.md`, so documenting the encodings needed a manifest record refresh (commit `chore(05-23)`); no identity field changed |

Next command, derived from the last '### Rerun table' row (`replan-required`, R23): `/gsd-plan-phase 05 --ws first-playable-game --gaps`. The replan continues the demand loop from `SUBQ.L #n,Dn` with a fresh shared bound (an owned-68000 encoding plan, as 05-20 and 05-21 were), keeps the qualifier rebuild rule above, and then returns to 05-13 once a row is `attract_start`, a protection `handoff` or a Condition B `handoff`. `/gsd-execute-phase 05 --gaps-only --ws first-playable-game` is for the 05-13 branches or for the media sentinel and does not apply to this row.

### Plan 05-25 precondition

Entry: run. The last rerun row is Plan 05-22's R23 stop row `stop after 19
(R23, no run)`, C 20, naming `SUBQ.L #n,Dn`; 05-24-SUMMARY.md exists and
`qualify_local_boot.py --check-fresh` is available. PLAN_HEAD_BEFORE =
d2c9166969c9 (abbreviated to 12 hex digits so the closeout hex scan stays clean).


### Plan 05-25 in-plan review

Executor checklist self-review of PLAN_HEAD_BEFORE d2c9166969c9 through the
segment-3a changes. This is not an independent review. The loop ended at R20,
C 26, with output 3 unimplemented and its RED withdrawn; no selected rerun is
needed for the coverage and fixture-only closeout changes.

| Finding | Class | Disposition |
|---|---|---|
| 25-SR-01 | SUBQ neighbor label and encoding disagree: the long-indirect label had a byte-indirect fixture | Corrected the fixture to the stated still-unsupported long-indirect form, preserving the assertion and entry count; focused semantics passed |
| 25-SR-02 | Supplemental operand/control coverage | Added all eight SUBQ quick values across all eight data registers, and CLR word-neighbor PC/flag/register/bus checks; focused semantics passed; these test changes add no guest behavior |
| 25-SR-03 | Status-byte source comment omitted the card-bit placement row | Corrected the test comment to S23-S23i; all 103 fetched source rows reproduced |
| 25-SR-04 | PEA stack-word order and odd-stack preflight evidence limits | Test comment identifies the existing push helper's order as an implementation choice; no silicon write-order or fault-restart claim is made |
| 25-SR-05 | Existing MVS save-RAM control conflicts with output 3 | R20 stop recorded. Latch implementation and private getter withdrawn, RED reverted, existing control unchanged; only fetched S24 source ancestry retained |

The changed code adds no mutable global, host clock/input/file access, public
ABI change or dependency. Decode guards admit only the observed sizes and EA
forms; operand register/quick fields remain general. CPU regression comments
and rerun rows cite PRM entries and UM Rev. 9.1 Section 8. Moved controls remain
unsupported, their assertions and entry counts are preserved. The cumulative
counter remains 26. G3 passed after every retained commit.

open: independent reviewer (05-26 checkpoint)

Verification at closeout: owned-debug 65/65; sdk-debug MVS/Z80/storage
17/17 (nine MVS cases); owned inventory passed (30 fields, ten compiled source
files, no mutable runtime globals); 103 source rows reproduced; matrix evidence
passed; sdk-debug qualification/storage checks 3/3; freshness, control and G3
checks passed. Current owned-asan-ubsan passed 65/65 and sdk-asan-ubsan passed
51/51 with only the known runtime_writable_storage exclusion. No ASan/UBSan
runtime diagnostic occurred. TSan is not required: the sound handshake was not
linked into the runtime.

25-SR-06 (open: unexplained test instability): the first owned-asan-ubsan run
passed 64/65, failing qualification_runner's existing
ConsumerInputTest.test_tracked_receipt_must_match_its_committed_inventory. A
clone archive was rejected as incomplete before the test reached its expected
forged-inventory rejection. The unchanged test passed in isolation; a clone
probe had all 661 expected archive entries with matching types; an instrumented
full qualification suite passed 170/170 with zero incomplete-archive outcomes;
and the fresh complete sanitizer command passed 65/65 and 51/51. The original
failure is retained, not classified as fixed or skipped. Root cause remains
unknown and is carried to 05-26; investigating a reproduced tooling defect
would need tools/verify_playable.py and tests/tools/test_verify_playable.py,
which are outside this plan's file set. No assertion, budget, gate or test
exclusion changed.

The last rerun row remains stop after 25 (R20, no run), C 26. No guest rerun
was taken during closeout.



### Plan 05-26 independent review and repairs

Scope: LOOP_BASE = 5322a20a0bbb; REVIEW_HEAD = 004dd065be10 (the current revision
before the scope commit). This covers every loop-code change of plans 05-21,
05-22, 05-24 and 05-25. All four still require their first independent review.
05-25 stopped at R20, C26; preparing this review adds no qualification run and
changes no rerun row or count.

Repository-relative code paths in LOOP_BASE..REVIEW_HEAD:

- experiments/owned_cpu/SUBSET.md
- experiments/owned_cpu/cpu.c
- experiments/owned_cpu/cpu.h
- experiments/owned_cpu/source-manifest.json
- experiments/owned_cpu/state-inventory.json
- src/instance.c
- src/sdk_private.h
- tests/mvs/test_mvs.c
- tests/mvs/test_mvs_qualification.py
- tests/owned_cpu/ORACLE.md
- tests/owned_cpu/test_semantics.c
- tests/owned_cpu/test_timing.c
- tests/workflow/test_public_content.py
- tools/mvs/qualify_local_boot.py
- tools/public_content.py

Review classes: correctness; uncited values; widened decode guards; per-instance
and global-state leaks; timing citations outside UM Rev. 9.1 Section 8;
citation/implementation disagreement; weakened or misplaced controls; neighbor
labels that disagree with their encoding; private identities, paths, guest PCs,
fetched words or media data in tracked material. Inspect primary PRM/UM
citations and the fetched S-row ancestry, and retain the hardware-unverified
limits. Carry 25-SR-06 (the original unexplained archive-test failure) and the
unresolved R20 MVS control expectation explicitly.

Pre-review gate: owned-debug 65/65; SDK MVS/Z80/storage 17/17; inventory passed.
The 05-25 current sanitizer gate passed 65/65 and 51/51, with its initial archive
failure separately preserved. Post-wave schema gate found no drift; the codebase
drift advisory skipped because no STRUCTURE.md exists.

Routing rule after review/repairs: continue only when no Critical, loop repair
regression or gate-weakening finding remains open; otherwise replan-required
with finding numbers. A review cannot add a new guest-demanded item. The R20
stop remains the last rerun-table row, so routing alone cannot supply 05-27's
missing C35 handoff or satisfy 05-13's guest precondition.

Review outcome: the blocking-human checkpoint resumed with
`reviewed: .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-REVIEW.md`.
The independent fresh-context review report is committed at 95ee7a04ada1 and
covers the recorded LOOP_BASE..REVIEW_HEAD, 15 files, at standard depth.
Current counts: 0 Critical, 2 Warnings, 0 Info. The historical reports appended
to that file are outside the current scope and counts. WR-01 is a Warning in
evidence freshness / executable identity and weakens the selected-qualification
evidence gate. WR-02 is a Warning in test reliability / portability: whole-struct
calendar comparisons observe unspecified padding bytes. The first independent
review ran; per-finding repair dispositions and routing are recorded below
after Task 3. No selected qualification or hardware test ran during review.
The original 25-SR-06 archive-test failure remains unexplained, and R20 at C26
remains the unresolved output-3 demand/control-ownership blocker.


Findings:

| Number | Severity | Class | Disposition |
|---|---|---|---|
| WR-01 | Warning | Evidence freshness / executable identity; gate-weakening | open: needs tools/mvs/qualify_local_boot.py and tests/mvs/test_mvs_qualification.py, both outside the 05-26 declared repair files. The independent mocked reproduction establishes the unchecked custom-importer path. No override is accepted as safe and no gate is relaxed. |
| WR-02 | Warning | Loop-introduced test reliability / portability | fixed: `fix(05-26): review finding WR-02` (4ca685e). Test-text-only exception: one commit replaces the two whole-struct comparisons with a helper checking both complete arrays and all 15 scalar members. No runtime change or RED/GREEN runtime pair is required for this test-text repair. |

WR-02 evidence: the fresh SDK focused lane passed 2/2 (`mvs_board_behavior`
and `mvs_synthetic_trace`). A separately compiled C17 probe using the exact
calendar type and helper accepted objects whose padding differs while every
defined member is equal; all 28 scalar/array-element mutation controls were
rejected. The probe is local diagnostic evidence, not a hardware oracle or a
claim that the original compiler-dependent flake was reproduced. Both original
bus-access invariants still compare every calendar field; no assertion or
control was narrowed. No CPU timing control, neighbor table or runtime identity
changed. The independent reviewer inspected 5784c9b..4ca685e for
tests/mvs/test_mvs.c against the calendar definition: PASS, no findings, source
inspection only. This focused repair review does not execute 05-28.

Fresh Task 3 closeout at repair revision 4ca685e: owned-debug 65/65 (117.33 s),
inventory PASS (30 fields, 10 compiled sources, no runtime mutable globals or
callback owner mutation); SDK debug MVS/Z80/storage 17/17 (6.64 s); matrix
evidence controls and pinned Z80 source check PASS; MAX_RUN_CHUNKS remains 256.
Owned ASan/UBSan 65/65 and SDK ASan/UBSan 51/51 passed. The SDK sanitizer lane
excludes only the recorded `runtime_writable_storage` instrumentation-symbol
failure in deferred-items.md. No new exclusion, budget, golden or expectation
baseline was introduced. 25-SR-06 remains UNKNOWN: this fresh pass does not
explain the retained first archive-test failure. R20 at C26 remains an unresolved
demand/control-ownership blocker, with no output-3 implementation admitted.

Counter/control checks: C26 within the unchanged bound; 361 timing assertions;
39 neighbor tables intact. The rerun table is byte-identical to the review-scope
commit. Schema drift: no drift. Codebase drift advisory: skipped because no
STRUCTURE.md exists. Content gate G3 passed after the outcome and repair commits
and is rerun after this routing commit.

repair changes guest behavior: no

C unchanged; no rerun row added

independent reviewer: first round done (05-26), re-review at 05-28

Routing: replan-required (WR-01)

Stop 05-26 with a halted summary; do not start 05-27 or any later plan in this
execute run. GAME-02 remains Pending and Phase 05 remains incomplete. Next:
`$gsd-plan-phase 05 --ws first-playable-game --gaps`. Before creating another gap
plan, METHODOLOGY requires a fresh whole-phase goal assessment and one reconciled
gap ledger covering WR-01, R20 and carried uncertainties; an unchanged stale
verification report cannot authorize another repair plan. The missing C35
handoff and 05-13 guest precondition remain unmet.


### Plan 05-27 precondition — 2026-10-14

Entry is **E4 (run)**. The last row of the one shared rerun table remains the
actual `stop after 25 (R20, no run)` from Plan 05-25: kind `io`, status
`mvs_bus_access_fault`, first blocker `System latch output 3 at $3a0007` (write,
width 1), row type `replan-required` (R20), owner `none`, and C 26. The halted
05-25 and 05-26 summaries remain historical records.

Plan 05-29 completed its bounded repairs, its summary routes **continue**, and
its focused repair review is recorded as clean. That plan changed guest
behavior, so this recovery begins with exactly one fresh, rebuilt and
executable-bound resume confirmation at C 27. The confirmation adds no demand;
it consumes one of the remaining 24 slots, C 27 through C 50. There is no
counter reset, additional segment-start row, or counted run at C 50. The
qualification media precondition was checked as present; no private media
identity or path is recorded here.

`PLAN_HEAD_BEFORE`: `9ad6858aacd6`. C remains 26
before the confirmation, `MAX_RUN_CHUNKS` remains 256, and the established
budget and goldens are unchanged. This entry records routing and execution
state only; it does not change the earlier stop row or establish selected-media
acceptance.


## Plan 05-24 loop prerequisites

- Qualification now rebuilds `mvs_importer` and `mvs_qualify` before each selected run, then confirms freshness with Ninja; `--check-fresh` performs only the dry run and reports fresh/stale. Non-fresh outcomes are recorded and refuse import/guest execution.
- The five history dispositions are bound to `01c43d2ff4a4` (05-21-PLAN.md), `016eafeba35b` (05-22-PLAN.md), `167aa3a8021e` (05-22-PLAN.md), `a39d0178b83c` (05-22-PLAN.md), and `fe678bd5cf7d` (05-22-PLAN.md). A value-free audit found five matches across five objects and an empty user component for every match. New plan text must not contain a literal personal-path pattern; construct patterns from parts or reuse `public_content.PRIVACY_RULES`.
- `MOVEM.L (An)+,<list>` and `MOVEM.L <list>,-(An)` odd first-transfer addresses are correctness defects in admitted encodings, fixed test-first. Evidence cites the 1992 M68000 Family Programmer’s Reference Manual MOVEM pp. 4-127–4-130 and MC68000 User’s Manual Rev. 9.1 §§6.3.9.1/6.3.10, Fig. 6-7, Table 8-14 printed p. 8-11. The predecrement frame records the first candidate write at An−4; the manuals do not establish the two word-write order, so that address remains an implementation choice. Empty-list odd-address behavior is unchanged and not claimed as established.
- The `{0x14, 0x99}` neighbor label is corrected to `MOVE.B (A1)+,(A2)`; the table still has five entries and its assertions are unchanged.
- Carried findings: 05-21 finding 7 / 05-22 finding 10 fixed; 05-22 finding 8 fixed; 05-22 finding 7 fixed by the freshness gate; 05-23 history finding resolved with object-bound dispositions. `open: independent reviewer` remains open, routed to the 05-26 boundary-review checkpoint and the 05-28 re-review.
- C unchanged at 20; no rerun row added.

## Plan 05-29 recovery — 2026-10-14

Plan 05-29 completed the bounded repairs from the reconciled gap ledger at code revision `af5aacf136237c989ba585e6b7366fe3deef23c5`. The plan changes guest behavior: **yes**, for stopped-calendar command handling and source-qualified output-3 ownership. No selected-media qualification, app launch, hosted action, private-media inspection, or counted rerun occurred. The shared run table remains byte-identical to its captured base; C remains 26 and `MAX_RUN_CHUNKS` remains 256.

- Production importer identity binds the configured executable path and SHA-256 across fresh-build checks, selected qualification, and every negative-control launch. SDK matrix evidence removes the existing importer before its incremental build and requires the build to recreate it before identity capture. Exact source IDs and duplicate rejection retain the 103-row inventory.
- Calendar commands 12–14 preserve TIME_SET-stopped state across emulated time; positive resume/pulse controls 4–11, reset, and instance controls pass. The output-3 unlock latch is per instance and source-qualified; lane/address/value, reset/reload, isolation, and unsupported-neighbor controls remain. This does not establish selected-game behavior or hardware truth.
- MVS receipts bind the rebuilt importer artifact and complete source closure, including pinned zlib inputs. Dirty-source, stale/substituted/missing-artifact, wrong-receipt, and legacy non-MVS controls pass. No zlib source bytes changed.
- The single retained `ConsumerInputTest.test_tracked_receipt_must_match_its_committed_inventory` archive diagnostic passed **1/1**, but did not explain the preserved earlier failure. 25-SR-06 remains **UNKNOWN**; no speculative fix, exclusion, narrowed assertion, or rerun claim is made.
- Coverage classifiers for 05-07 and 05-09 returned `errors: []` with nonzero deliverables. Historical outcomes and human judgment remain; MEDIA-02 remains accepted, while MEDIA-03, MEDIA-04, and GAME-02 remain Pending. The current validation map retains all nine configured MVS tests and distinguishes synthetic coverage from selected-media acceptance.
- Rights rows for `tests/mvs/test_mvs.c` and `tests/mvs/test_mvs_qualification.py` match their reviewed bytes at source revision `73fb534a133fc1db73c95b6cd33cda9e2ad5f010`. `python3 tools/verify_playable.py --check-docs` passed; public-content tests passed **19/19**; the current/history scan returned `outcome=pass`, `rights.passed=true`, and 46 inventory items.
- Final Debug gates: owned-debug passed **65/65**, inventory check passed (30 owned fields, 10 compiled source files, no runtime mutable globals or callback-owner mutation); SDK Debug selected MVS/Z80/storage tests passed **17/17**, and `tools/verify_sdk.py --suite matrix` passed **45 cases / 1,440 assertions** across 10 lanes with nine MVS CTests. ASan/UBSan passed owned **65/65** and SDK **51/51**, with only the documented `runtime_writable_storage` sanitizer exclusion. These results are bound to code revision `af5aacf136237c989ba585e6b7366fe3deef23c5`.
- The fresh-context focused repair review is recorded in [05-29-REVIEW.md](05-29-REVIEW.md), including its exact code scope and clean result. Its documentation addendum covers the rights and execution-disposition records. The review closes the 05-29 review gate, not phase-level selected-media or hardware claims.

All eight G-05-R29 ledger items are dispositioned in the dated ledger section. **Routing: continue** to revised 05-27 from the real R20/C26 stop; its first post-repair observation is the counted C27 resume confirmation within C27–C50. Phase 05 remains In Progress and incomplete.

### Plan 05-27 pre-sound in-plan review — historical, superseded

Historical pre-sound checklist and sanitizer receipt: superseded as the current disposition by P27-R20-01 and the sound WIP record below. Its recorded passes qualify its earlier source only.

Verdict: no new correctness defect was found in the plan-owned changes. This is
the executor's checklist review; it is not an independent review. The last
shared rerun row remains `stop after 43 (R20, no run)` at C45. The demand is
blocked by the undeclared Z80 claim-boundary file, not by an implementation
failure; no source repair or guest run followed it.

| Review class | Finding and disposition |
|---|---|
| Correctness and decode scope | Admitted 68000 handlers and neighboring controls were reviewed for exact opcode size/effective-address scope, extension consumption, register/flag effects, and bus counts. The owned semantic and timing suites pass; unsupported neighbors retain their no-side-effect checks. No open implementation finding. |
| Source values and timing | CPU semantics and cycle/bus values cite the M68000 PRM and MC68000 User's Manual Rev. 9.1 Section 8 tables. MVS I/O and sound mappings cite pinned MAME rows S20 and S25-S25g, explicitly as emulator-source differential evidence rather than hardware truth. No uncited value found. |
| State ownership | Owned CPU inventory and SDK isolation checks pass; the current inventory reports 30 owned fields across 10 compiled sources and no runtime mutable globals or callback-owner mutation. No new shared state or host dependency found. |
| Controls and labels | Neighbor controls remain present and unsupported where required. The indexed MOVE neighbor correction is preserved in its existing commit. No assertion was weakened in this closeout. |
| Evidence and privacy | C45's one fresh report is preserved privately and the table records only the safe event class/address and status. The prescribed rerun-section check first caught a full plan-head commit ID in older precondition prose; it was shortened to a unique 12-character Git ID and verified to resolve. The rerun-section privacy check passes. G3 passed after review commit `c0f5181` (141 segment-3 commits, 120 media digests, 30 media names, zero guest-PC candidates); no guest PC, fetched word, private media identity, personal path, or binary content was admitted to tracked changes. |
| Row-to-commit history | Actual table rows and commits do not always share a rerun number in their subject. For example, row 35 is the C37 observation recorded by `d9bfa10`, whose subject says rerun 35; older `record rerun 31/32` subjects likewise map to the table rows by their added row contents. The summary records the audited crosswalk and commit subjects as written; no historical commit was rewritten or fabricated. |
| Ownership boundary | `tests/chips/Z80-ADMISSION.md` must change before the demanded sound command can be served. It is outside this plan's declared files, so the exact next dependency remains the R20 no-run row and is open for the next plan. |

Sanitizer and final closeout results:

| Command | Result |
|---|---|
| `ctest --preset owned-asan-ubsan --output-on-failure --no-tests=error` | 65/65 passed; no AddressSanitizer or UBSan diagnostic. |
| `ctest --preset sdk-asan-ubsan -E '^runtime_writable_storage$' --output-on-failure --no-tests=error` | 51/51 passed; only the existing `runtime_writable_storage` instrumentation-symbol failure is excluded per `deferred-items.md`. The runtime storage audit remained included and passed. |
| `ctest --preset sdk-debug -R '^(qualification_runner|runtime_writable_storage|runtime_writable_storage_audit)$' --output-on-failure --no-tests=error` | 3/3 passed against the rebuilt Debug tree. |
| `python3 tools/verify_sdk.py --suite matrix` | Passed: 45 cases, 1,440 assertions across 10 lanes. |
| Rerun-section privacy check | Passed after shortening the plan-head ID; no finding or 40+ hex/archive token remains in the checked section. |
| `sdk-tsan` MVS/Z80 lane | Not required: `z80_candidate.c` is absent from `GLUEYNEO_RUNTIME_SOURCES`, so the sound handshake is not linked into runtime. |
| Independent review | `open: independent reviewer (05-28 automatic focused review)` carried. |

The C45 report remains the terminal observation. GAME-02 and Phase 05 remain
open; route to `/gsd-plan-phase 05 --ws first-playable-game --gaps` to declare
the sound claim-boundary file before any later runtime integration.

### Plan 05-27 sound WIP disposition — 2026-10-14

Current C is 45/50; the shared rerun table and C45 report are unchanged, and no C46 run occurred. Independent stop review rejected the earlier Z80-admission-document R20: 05-28 owns that deferred transcription. The sound attempt then established a concrete package dependency outside the 15 paths: `stage_documentation_project` in `tests/consumers/check_package.py` omits `third_party/chips`, causing `sdk_package_docs_static` and `sdk_package_docs_shared` to fail. Full owned Debug is 63/65; the focused sound board test passes 1/1, but the candidate is not qualified.

RED `4155acb` and candidate WIP `5830235` preserve the work. `05-27-SOUND-REVIEW.md` independently records three blockers (bus-access catch-up ordering, audio selection, package staging) and two warnings (runtime identity closure and clock-source/partition evidence), all open. This is a focused candidate review, not the pending combined 05-28 review. Current candidate sanitizer/conditional TSan closeout remains incomplete; the historical 65/65 and 51/51 passes above must not be attributed to it.

No runtime source outside the declared set was changed. A private bundle retains both patches, accepted RED evidence and failed gate logs; a rejected withdrawal was not retried through a different route. The WIP commit preserves the implementation without discarding it. Phase 05 and GAME-02 remain incomplete. Next workflow: $gsd-debug "Phase 05 Z80 integration blockers" --ws first-playable-game. Keep the existing C45 demand, repair/recheck before C46, and leave later plans unstarted.

### Plan 05-27 resumed sound classification — 2026-10-14

Correction P27-R20-01: retain the historical C45 no-run R20 row byte-for-byte,
but supersede its ownership conclusion. The existing sound-command demand is a
05-27 continue item; the runtime, private-state, build, evidence and MVS-test
seams are in the declared 15-path allowance. `tests/chips/Z80-ADMISSION.md`
remains read-only for 05-28. The repaired candidate passed the current owned
Debug, focused SDK Debug, source, counter/control, inventory, Z80-source and
freshness gates. C remains 45 until the next eligible fresh observation at C46;
no C45 replay or new qualification run has occurred.

C46 post-GREEN qualification was fresh and returned `native_execution_error`.
The safe report supplied no first-event detail, so this result does not identify
another guest demand or establish selected-game audio or gameplay progress. The
table records the counted C46 result as the R22 replan-required stop. C is 46/50;
`MAX_RUN_CHUNKS` remains 256 and no later run was started.

The C45 sound WIP disposition above records the candidate before the terminal
debug repair. That repair resolved the five captured sound findings and passed
its focused independent repair review; the earlier failure counts remain
historical and are not current-candidate results.

### Plan 05-27 in-plan review

Final executor checklist review for 2026-10-14; this is not an independent
phase review. The next independent focused review remains assigned to 05-28.

| Review class | Current result |
|---|---|
| Entry and ownership | P27-R20-01 corrected the premature C45 ownership stop without changing any C27-C45 table row. The existing sound demand was implemented within the declared allowance; `tests/chips/Z80-ADMISSION.md` remains owned by 05-28. The fresh C46 run is recorded as rerun 44 at C46. |
| Sound behavior | The source-qualified synthetic command/NMI/reply test passes, including instance and reset controls. This does not establish selected-game audio. C46 returned `native_execution_error` with a fresh qualifier; its safe report has no first-event detail. R22 therefore stops further observations, with no PC, opcode, or next guest demand inferred. |
| CPU and board controls | Owned Debug passed 65/65; SDK Debug MVS/Z80/storage passed 17/17. Inventory passed with 31 owned fields across 10 compiled sources and no runtime mutable globals or callback-owner mutation. Source check passed for 128 rows; timing control passed 361 assertions and all 51 neighbor tables. `MAX_RUN_CHUNKS` remains 256. |
| Sanitizers | Owned ASan/UBSan passed 65/65. After consulting the terminal debug repair evidence, current SDK ASan/UBSan passed 52/52 with no exclusion, including `runtime_writable_storage`; linked-Z80 SDK TSan passed 15/15 with no exclusion. The plan's older named exclusions were superseded by those repaired lane prerequisites. |
| Final Debug and evidence | Rebuilt SDK Debug `qualification_runner`, `runtime_writable_storage`, and `runtime_writable_storage_audit` passed 3/3. Matrix evidence passed 45 cases/1,440 assertions; rerun-section privacy scan passed. G3 passed after the C46 recording commit with 152 segment-3 commits, 196 local media digests, 49 local names, and zero guest-PC matches; it is rerun after this closeout commit. |
| Remaining scope | GAME-02 and Phase 05 remain incomplete. The actual run ended at R22; no selected-media acceptance, attract/start, audible-output, or hardware-truth claim is made. The original archive-test cause remains UNKNOWN. |

## Plan 05-30 Execution Disposition — 2026-10-15

Repair base: `3e724e76e04e9522c23865acbcb32ce8dc0daefb`. Task commits through this disposition: `c81785e`, `c95d1bf`, `497e975`, `e3cdebb`, `22ffe6c`, `e6aaa6a`, `d32a24e`, and `9fdf082`. The frozen pre-execution validation bytes remain an exact prefix (138,998 bytes; SHA-256 `66ea3dc4ec8756d826540145b4537f8a14e668d84fda1e6b2c8f9c04bc75ef55`); the old C1–C46 rows and the 05-27 halted summary were not edited.

| Scope | Current evidence and disposition |
|---|---|
| G-05-R30-01 — native diagnosis and progress | The production producer/wrapper path, private first-error categories, completed-main-instruction accounting, exact safe schema, reset/isolation controls, and synthetic failures pass their focused regressions. The wrapper owns attempt accounting. A review-discovered non-object JSON result is now rejected as `native_qualification_failed` while preserving `attempted`; four shapes (`[]`, `null`, number, string) pass the correction regression and configured `mvs_import_contract` is 1/1. This is not a selected-media result. |
| G-05-R30-02 — disabled NMI | The source-mapped synthetic pending/disabled/no-handler/no-reply then guest-I/O-enable/reply control passes `mvs_board_behavior` 1/1; reset and instance/timing controls remain. `check_sources.py` reports 128 source rows. The evidence is S25b–S25e emulator-source mapping, not hardware truth. |
| G-05-R30-03 — preserved handoff | The C46/R22 supersession notice precedes the unchanged historical 05-27 resume body. The independent review confirmed the old summary and resume ancestry remain intact. |
| Exact SDK MVS inventory | The configured lane and matrix regression name exactly ten cases, adding `mvs_failure_diagnostics` to the prior nine. `test_matrix_evidence.py` passes 8 tests; `test_evidence.py --all` passes 28 cases / 62 assertions. Existing historical nine-case denominators remain dated. |
| Rights and source records | Four stale pre-existing rows were refreshed from matching committed blobs; the new original failure driver has an affirmative MIT row. After the review-driven test correction, its rights row was refreshed to SHA-256 `ad22a9e1b1c71abcb993aebc4fdbe42bd652d3af22d69247c40f38e9ef707642` at source revision `e6aaa6a5f50ddc1086218e82c14d396d01768acd`. `verify_playable.py --check-docs` passed its Phase 04 documentation gate; the reviewer independently confirmed the row’s current digest. The full Phase 05 public-content/history gate was not run. |
| Independent repair review | [05-30-REVIEW.md](05-30-REVIEW.md) reviewed exact HEAD `9fdf0826100de03b492d4e234ff3e767f8d0c18d` from the immutable base. CR-01 (malformed non-object runner result) and WR-03 (stale test-rights digest) are fixed; WR-01/WR-02 and G-05-R30-01/02/03 were reviewed. There are zero open repair findings. This does not clear the external owned-Debug failure. |
| Required current-source owned Debug gate | Configure/build succeeded. CTest ran 66 cases: 65 passed and `owned_cpu_inventory_check` failed with `FAIL: stale source manifest record: CMakeLists.txt`. All ten MVS-labelled cases passed in that run. The new CMake test registration changes the file bound by the owned CPU source manifest, whose refresh is prohibited/outside Plan 05-30 ownership. No manifest was edited or waived. This first required gate failed, so later aggregate gates were stopped. |
| Later aggregate gates | The required SDK/MVS/storage aggregate, owned and SDK ASan/UBSan, SDK MVS/Z80 TSan, CPU inventory CLI follow-up, and full `public_content.py --history-revision HEAD` gate were not run after the first required failure. Focused tests and the source-bound documentation check above do not substitute for them. |
| G3 and privacy | The exact unchanged G3 guard was rerun after each task/evidence commit through `7c95f2e`; latest task-receipt result: `content gate: 166 segment-3 commits; 196 media digests, 49 media names, 0 guest pcs`. It passed again after execution-metadata commit `5a92480`: `content gate: 167 segment-3 commits; 196 media digests, 49 media names, 0 guest pcs`. No media, BIOS, private identity, private report, guest PC or raw diagnostic was added to Git. |

The selected-call precondition was present locally and the retained table still ended at C46/R22, but the mandatory owned Debug failure preceded the observation gate. **No selected launcher call occurred in Plan 05-30; no attempt was consumed, no C47 row was added, and C remains 46/50 at R22.** `MAX_RUN_CHUNKS` and the 05-13 acceptance predicate are unchanged. Both original archive-test causes remain independently **UNKNOWN**. Phase 05 and GAME-02 remain incomplete. **Routing: halt**; no 05-28 readiness or handoff is asserted.

Concrete follow-up discriminator: determine the authorized owner and intended contract for the `CMakeLists.txt` identity held by the owned CPU source manifest when a test-only CTest registration is added. Do not refresh or relax the manifest inside this halt receipt. A later user-invoked planning step can declare the cross-owner repair before resuming current-source gates.


## Frozen pre-planning validation / Nyquist batch — 2026-10-15

Acceptance source: `1e331a206e86f908119bb1048513ac1d228f93e3`. The independent read-only coverage auditor reconciled all 24 SUMMARY files: 75 entries, 47 `auto_passed`, 28 `present`, zero schema errors. Classification is evidence metadata, not a fresh run or phase acceptance. Plan 05-30 has three entries: two auto-covered synthetic deliverables and one `verification_not_passing`; its required gate remains failed.

| Check actually run in this planning preflight | Result | Scope / limit |
|---|---|---|
| SDK Debug configure and existing `mvs_test`, `mvs_qualify`, `mvs_importer`, `mvs_failure_driver` targets | Pass | Current source/build targets; no selected import or guest invocation. |
| `ctest --preset sdk-debug -R '^(mvs_board_behavior|mvs_failure_diagnostics)$' --output-on-failure --no-tests=error` | 2/2 pass, 5.82 seconds wall | Synthetic diagnostic/NMI controls; no selected-game claim. |
| `ctest --test-dir build/sdk-debug -N -L mvs` | Exact ten-case list | Enumeration only; not ten fresh executions. |
| `python3 tests/sdk/test_matrix_evidence.py` | Eight tests pass | Exact inventory and omission/identity/count controls. |
| `python3 tests/sdk/test_evidence.py --all` | 28 cases / 62 assertions pass | Correct CLI, not zero-test unittest discovery. |
| `python3 tools/verify_playable.py --check-docs` | Pass | Accepted Phase 04 documentation contract only. |
| `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` | **Fail**, stale `CMakeLists.txt` record | Reproduced metadata blocker; no refresh or waiver during planning. |
| `python3 -I tools/public_content.py --root . --history-revision HEAD` | Pass, 48 rights rows, zero findings | At frozen HEAD; does not waive the inventory failure. |
| Exact 05-30 G3 command | Pass, 171 segment-3 commits | Same predicates, source disposition and ownership; no private data publication. |

The independent reviewer reproduced CR-31-01 (nonzero native exit with valid positive JSON falsely accepts attract/start) and CR-31-02 (invalid UTF-8 escapes after launch before the receipt). Existing nearby tests do not cover either; both need test-first wrapper regressions in the configured positive/importer suite. Its current 36 cases should become 38 when the two tests are registered; CTest registration remains ten MVS cases. Require zero exit for positive acceptance while preserving valid exit-1 `native_execution_error` diagnostics/progress. Decode failure must yield generic failure, `uncertain` invocation state, conservative slot consumption and no raw output. Exercise the durable report path with synthetic inputs before any selected call.

The source-manifest repair must explicitly own `experiments/owned_cpu/source-manifest.json`, justify the CMake identity delta, and prove only expected records changed. Existing inventory mutation controls and a fresh required owned Debug run decide the repair. Do not edit CPU behavior, state manifests, oracle baselines or historical acceptance receipts to obtain green.

The prior full owned Debug result is still **65/66**; all ten MVS cases passed within that failed run. No full owned rerun, SDK/storage aggregate, ASan/UBSan or TSan aggregate ran in this planning batch. Those current-source prerequisites and same-run independent repair review remain required before at most one C47 observation. C46/50, R22 and MAX_RUN_CHUNKS 256 remain unchanged. Both original archive causes remain independently UNKNOWN. Existing 05-28 and 05-13..17 retain their conditional product/evidence ownership; no external-only blocker or human confirmation replaces these machine checks.

## Plan 05-31 Task 1 RED evidence — 2026-10-15

Immutable plan entry: `REPAIR_BASE=7cc236495c5da51fbf70b759b1b08bc807cbb33a`; entry JSON SHA-256 `2fd9cc2b5c1ddd6853c974eb2097794cc1f72711f9b42d7923410e1e699e75df`; checksum-record SHA-256 `18ab9dffa6dee4eaef8182d444af8ce0f1e3f7ebe783531dff35bbca61d6c65e`. The six declared repair paths were clean at entry. Historical table and plan snapshots remain private, immutable, and checksum-bound under ignored `local/qualification/`.

The two new positive-suite regressions were run individually before implementation. `test_nonzero_native_positive_is_rejected` failed its exit-9 and signal-termination subcases because valid positive JSON was accepted independent of process status; its exit-0 control passed. `test_invalid_utf8_preserves_durable_uncertain_receipt` reached the synthetic launcher with invalid stdout and stderr bytes, then failed because `UnicodeDecodeError` escaped before `main()` returned or wrote a report. Both machine evidence records returned `RED_EVIDENCE_OK`; complete synthetic reporter output remains in ignored local qualification evidence. The existing exit-1 native diagnostic test was extended to retain both zero-progress and completed-progress `native_execution_error` cases.

## Plan 05-31 Task 2 manifest evidence — 2026-10-15

The pre-refresh `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` reproduced the expected stale `CMakeLists.txt` source-manifest record and was preserved in ignored local evidence. The immutable pre-refresh manifest and baseline were captured at `f3b48b1c423747be9435c0e058e5da15471c1d20` before running the existing generator. Parsed comparison found exactly one changed file record: `CMakeLists.txt`, whose source hash now matches the generator's current record. The manifest file SHA-256 changed from `d2146ce52d4b1711eb7daaa1cd84e23eb891aaedeb049d58cc4e80f297212bd1` to `745bc9a23c1f3b4fbf80843cb9709de266012b6e559b981fc2c84d6cd467ca50`; all 38 closure paths and every other top-level field/record are unchanged. Captured `cpu.c`, `cpu.h`, state inventory, acceptance results and timing test files remain byte-identical. Current `inventory.py check` passes: 31 fields, 10 compiled sources, zero mutable globals, zero callback-owner mutation.

The requested inventory self-test remains a failed gate, not a pass: its missing-field control correctly detects removed `bus_cycles`, but expects the obsolete `reset_signal_events` message and stops before later mutation controls. `inventory.py` and the state inventory were not changed because they are outside this plan's ownership and Task 2 prohibits changing the generator or its rules. The issue is recorded in `deferred-items.md`; no CPU or acceptance evidence was waived or rewritten.

## Plan 05-31 Task 3 current-source gates — 2026-10-15

The immutable entry and all 14 checksum-bound entry/history snapshots still verify. `REPAIR_BASE` remains `7cc236495c5da51fbf70b759b1b08bc807cbb33a`, which predates the first repair commit; all six declared repair paths were clean at entry. The original C1-C46 table, executed 05-27 and 05-30 receipts, and both original archive causes remain unchanged. The current last shared row remains C46/R22, `native_execution_error`, replan-required. No selected launcher ran, no C47 row was appended, and no observation was counted.

| Gate | Current result | Durable evidence |
|---|---|---|
| Owned Debug | 65/66; failed only `planning_security_register_consistency`. The private archive-capture directory contains zero archive files; the actual failure remains in the captured CTest log. | `local/qualification/05-31-owned-debug.log` and `.result.json` |
| Owned CPU inventory | `inventory.py check` passes 31 fields and 10 sources with zero mutable globals/callback-owner mutation. The required self-test fails because its missing-field control detects removed `bus_cycles`, then expects obsolete `reset_signal_events`; this is recorded as a deferred pre-existing gate defect. | `local/qualification/05-31-task2-self-test.json` |
| SDK Debug / MVS / Z80 / storage | 18/18 selected CTests pass; positive importer suite has 38 tests, failure diagnostics 8, mutation controls 23; SDK matrix and evidence checks pass (28 cases, 62 assertions), and qualifier freshness passes. | `local/qualification/05-31-sdk-debug.log` and `.result.json` |
| SDK Z80 source check and MVS source check | Both pass; required S25, S25b, S25c, S25d and S25e sources are present. | `local/qualification/05-31-source-check.log` and `.result.json` |
| Owned ASan/UBSan | 65/66; failed only the same security-register consistency check. | `local/qualification/05-31-asan-ubsan.log` and `.result.json` |
| SDK ASan/UBSan | 52/53; failed only the same security-register consistency check. | `local/qualification/05-31-sdk-asan-ubsan.log` and `.result.json` |
| SDK MVS/Z80 TSan | 16/16 pass, no skipped tests, no unsupported signal; the configured selection includes MVS and Z80 admission tests without exclusions. | `local/qualification/05-31-sdk-tsan.log` and `.result.json` |
| Documentation, current rights and public-content checks | Pass; all 48 rights rows validate, including the committed qualification-test blob/revision binding. | `local/qualification/05-31-docs-content.log` and `.result.json` |
| Strict G3 | Pass after the gate-record commit: 177 segment-3 commits, 196 media digests, 49 media names, zero guest PCs. | `local/qualification/05-31-g3-task3-evidence.log` |

The unchanged `05-SECURITY.md` reports 28 open threats while 27 rows satisfy `block_on`; this register mismatch accounts for the full-suite and sanitizer failures and is outside this plan's six repair paths. Both that mismatch and the inventory self-test expectation are preserved in `deferred-items.md`. The same-run independent review at source revision `b764c223533ddb5467551486f4cddb6c497ad9fc` is clean (0 critical, 0 warning, 0 info): G-05-R31-01 is clear for the CMake-only manifest delta but its required self-test remains blocked; G-05-R31-02 and G-05-R31-03 are clear with no actionable source finding. No accepted R17/R18/R19 outcome can be inferred from diagnostic tests or source checks.

**Routing: halt.** C remains 46 and R remains 22; no C47 attempt was made. The next discriminator is a separately authorized correction to the security-register count and inventory self-test's expected missing field, followed by a fresh run of every required gate and review. Until then, preserve the current table and do not route to 05-28 or 05-13..17.


## Fresh pre-planning coverage audit — 2026-10-15, after 05-31

Frozen acceptance source: `770f6164d60da61d14744f9fcfd8f55c38440a3e`.
The installed `query uat.classify-coverage --summary <file>` was run against
all 25 current phase summaries: **78 entries, 48 auto-passed, 30 present,
zero classifier errors**. The three Plan 05-31 entries classify as one
auto-passed wrapper integration claim and two present claims whose required
verification did not pass. Executed tasks and receipt self-check integrity do
not establish plan acceptance. This audit changes no prior coverage outcome.

Current focused SDK configure/build and `mvs_failure_diagnostics`,
`mvs_board_behavior`, `mvs_import_contract` passed **3/3** (7.28 seconds).
SDK matrix controls passed **8 tests**; evidence controls passed **28 cases,
62 assertions**; pinned Z80 source and qualifier freshness checks passed.
Owned inventory check passed **31 fields / 10 compiled sources**, while its
separate self-test failed on the stale named missing-field expectation.
Phase 04 documentation, current public-content/history (48 rights rows, zero
findings), and unchanged exact owning G3 (182 segment-3 commits) passed.
The full Debug/ASan/TSan matrices were not repeated in this planning batch;
Plan 05-31's passing and failing aggregate receipts remain dated evidence.

Coverage gaps still have their existing delivery owners: central CPU/admission
and combined review in 05-28, exact selected boot/protection acceptance in
05-13, adapter frame/coin/start integration in 05-14, selected pinned-app and
actual adapter malformed rejection in 05-15, outgoing/hosted receipts in
05-16/17. The immediate new executable gap is the inventory self-test and
its atomic source/test/identity reconciliation. The fresh security audit owns
all threat-row/table/count reconciliation. Passing synthetic controls do not
qualify selected boot. C46/R22, MAX_RUN_CHUNKS 256 and every historical table
row remain unchanged; C47 is unspent, and both original archive causes remain
independently UNKNOWN. No selected media or app was invoked.

## Plan 05-32 pre-review execution checkpoint — 2026-10-15

The immutable entry remains bound to REPAIR_BASE
`3e537838f556edbe93bb2400efaf6bd213677668`; all 47 private snapshot/checksum
items verify, and the C1-C46 validation history remains unchanged. The repaired
inventory regressions, complete 13-test Python suite, real self-test, and
31-field/10-source current inventory check pass. Current owned Debug is 66/66;
SDK Debug is 18/18, with 8 matrix controls and 28 evidence cases/62 assertions;
owned and SDK ASan/UBSan are 66/66 and 53/53; SDK MVS/Z80 TSan is 16/16.
Pinned MVS S25/S25b/S25c/S25d/S25e and Z80 source checks, qualifier freshness,
Phase 04 documentation, and rights/content/history checks pass. The security
register consistency check passes with 28 true blocking high-open rows; its
`--require-closed` check correctly fails with those open downstream owners.

The same-run independent review and final one-observation decision remain
pending. At this checkpoint the shared row still ends C46/R22; no selected
launcher call or C47 row exists. Both original archive causes remain UNKNOWN.
No current gate or historical result is waived. The execution summary records
the later review verdict and the actual C46/C47 route.


## Plan 05-32 execution disposition — 2026-10-15

The immutable entry remains bound to REPAIR_BASE `3e537838f556edbe93bb2400efaf6bd213677668`; its manifest and checksum identities are unchanged, all 47 protected items verify, and the two unresolved embedded snapshot pointers are covered by the independently checked supplemental mapping. The same-run independent review is CLEAR with zero open findings.

After the current required gates, review, freshness check and immediate exact G3 pass, the single authorized diagnostic invocation returned process exit 1. The ignored receipt records a fresh qualifier build, native invocation `attempted`, `guest_executed=true`, and status `native_execution_error`. Its finite safe native failure discriminator is `sound_cpu` / `bus_access` / `bus_failure`. No raw output, private identity, guest address or media data is recorded here.

The attempted native error consumes C47. The appended row 45 is the only table change; the pinned C1-C46 rows remain byte-identical. No accepted R17/R18/R19 outcome or unchanged 05-13 handoff was observed, so the result is halted/blocked with **Routing: halt**. The next discriminator is a focused source/debug investigation of the safe sound-CPU bus-access failure; do not make another selected-media attempt without a new authorized plan. C remains 47/50, `MAX_RUN_CHUNKS` remains 256, GAME-02 and MEDIA-04 remain pending, both original archive causes remain UNKNOWN, and Phase 05 is incomplete.


### Plan 05-32 orchestrator closeout reconciliation (2026-10-15)

Fresh phase verifier at d799e67: gaps_found,2/5 truths,2/4 roadmap criteria;
self-test/identity/current-aggregate gaps closed. Native index after correcting
32SUMMARY to status:halted:32plans,26summaries,zero ready,all six downstream
plans blocked_by05-32. Root reran13inventorytests and actual self-test:PASS.
Classifier over all26summaries:81entries,51auto-passed,30present,zero errors.
The three32entries cover the tooling repair, identity delta and safe diagnostic
halt only; GAME-02 remains unaccepted. No human-only test is created.
Schema drift reports no drift; codebase drift is explicitly skipped because
no STRUCTURE.md exists. Both original archive causes remain independentlyUNKNOWN.
Only administrative continuity evidence changed after the point-in-time report;
no additional selected run or runtime change occurred.

### Plan 05-14 input source gate (2026-10-15)

input source gate: passed — immutable Wiki revisions S27/S27b (REG_STATUS_A
coin 1 bit and active-low polarity), S28/S28b (REG_STATUS_B P1 Start bit and
active-low polarity), and S29 (System ROM PLAYER_START call conditions) were
fetched and digest-checked; pinned MAME differential rows S30/S30b/S30c were
also fetched. `tools/mvs/check_sources.py --require
S5,S27,S27b,S28,S28b,S29,S30,S30b,S30c` passed with 140 rows. The pre-existing
S8-S11 IDs already belong to plan 05-10 timing/banking evidence and remain
unchanged; plan 05-14 uses the new append-only S27-S30c rows instead.

### Plan 05-14 scripted-start implementation evidence (2026-10-15)

The native scripted path was exercised only with generated, rights-clear
synthetic archives. Its current `observed` token proves only that a
PLAYER_START fetch followed the scheduled coin/start host edges; it does not
prove that the guest acted on those edges. Source S29 also documents a
title-timeout call to PLAYER_START, so this temporal ordering cannot establish
an input response. The independent review found this as CR-01 BLOCKER, and the
response is recorded as **unestablished**; stop plan 05-14 under D-07 rather
than treating the synthetic token as acceptance. The wrapper freshness test
proves `stale` and `build_failed` refuse before import or guest execution,
while the fresh mocked result retains `qualifier_build` beside the whitelisted
token. The positive MVS qualifier suite passed 39/39, the mutation suite
passed 23/23, and `ctest --preset sdk-debug -R
'^(mvs_|qualification_runner$)'` passed 11/11. `tools/verify_playable.py
--check-docs` passed and the HEAD-scoped public-content scan passed with 50
rights rows, 3,798 history objects and zero findings.

native scripted start not attempted: GAME-02 Pending. No selected-media
qualifier or RetroArch application was invoked; no accepted 05-13 owner is
recorded. This plan leaves C1-C47 unchanged, both original archive-test causes
UNKNOWN, and GAME-02, MEDIA-03 and MEDIA-04 pending.

### Plan 05-14 input-response debug repair (2026-10-15)

The preceding implementation receipt remains historical evidence. CR-01 was
reproduced with an independently authored synthetic timer guest: it reads coin
and Start, ignores their values, and enters PLAYER_START on DBRA expiry after
the host edges. The original observer failed its negative assertion (0/1).
Removing only the new semantic flag guard reproduced the same failure; exact
reapplication passed (1/1, 10.56s). This manual C predicate mutant was killed;
Stryker is not configured for this C project.

input source gate: passed — the exact retained command now additionally
requires S27/S27b/S28/S28b/S29/**S29b**/S30/S30b/S30c without removing its
previous S5/S8-S11 requirements; live fetch/digest/excerpt verification passes
141 rows. S29b binds BIOS_START_FLAG $10FDB4.b, active-high P1 bit0, to the
same immutable revision9009 digest. The repaired predicate requires a fresh
BIOS-written P1 indication after the latest ordered coin/Start edges and before
PLAYER_START; clears, cartridge writes and stale Start epochs cannot qualify.
The public pre-release field and generic adapter log now name the P1
indication. The `input_response` token retains its exact observed/not_observed
contract for this bounded source-semantic BIOS response, not game acceptance,
credit deduction or arbitrary-BIOS/physical causality. See current
`docs/mvs-media.md` and `05-14-DEBUG-REVIEW.md` for scope and limitations.

Final source worktree checks: full SDK Debug build passed; affected Debug
CTest34/34 passed (147.05s), including qualification_runner177/177 (144.742s
internal; 147.04s CTest), positive importer39/39 and mutation23/23. Affected
ASan/UBSan CTest4/4 passed (69.31s): board behavior, callback contract, importer
positive contract and failure diagnostics. Tests cover input-dependent
positives and polling-but-ignored timer negatives through native, qualifier
and callback consumers; P2-only/word lanes/stale/clear/cart writes, host-write
exclusion, new Start epoch, reset and instance isolation. No skip or selected
guest run establishes these synthetic results. Source identities, committed
rights and final exact G3/public-content/docs receipts follow in this debug
record after commit coordination.

native scripted start not attempted: GAME-02 Pending. This debug step does not
complete Plan05-14, Phase05 or any requirement; no completion SUMMARY is added.
The original D-07 halt rule and security predicates remain, selected
acceptance is unestablished, both original archive causes and exact C47 cause
remain UNKNOWN, C1..C47 unchanged, total50/MAX_RUN_CHUNKS256/C50 R23 no-run
unchanged. No C48+, frontend or hosted action occurred.

Final debug identities and gates: source
`fb5078a25b29b232aa619a3bcdeeb94ccd737e4b`, rights-only commit
`800e49f8385203a08fc56c09faa073c59314e6eb`. The first local source candidate
was rejected by exact G3 for a duplicated existing fixture-member literal;
the amended source reuses identical synthetic auxiliary members instead.
Independent re-review proved member/payload equivalence, and final affected
positive39/39 plus mutation23/23 tests passed2/2 (8.85s). Both rights rows
were independently checked against final committed and worktree bytes.
The original failed receipt remains in the debug/review provenance.

At committed rights revision800e49f, `python3 tools/verify_playable.py
--check-docs` passed; the exact unchanged G3 command extracted from owning
`05-14-PLAN.md` passed214segment-3commits/196media-digests/49media-names/0guest-PCs.
`python3 tools/public_content.py --root . --history-revision HEAD` passed
with zero findings, 50rights rows,3817historyobjects and138sourcefiles. The
default all-ref scan's unrelated historical findings are not a negative
HEAD-history result; this receipt uses the owning command's exact HEAD scope.
Independent focused review and fixture/rights re-review have zero Critical,
Warning or Info findings. CR-01's host-ordering-only runtime defect is closed
for the documented BIOS P1-indication contract; selected acceptance remains
unestablished and the retained Plan05-14/Phase05 completion boundary is unchanged.


## Plan 05-14 resumed closeout — 2026-10-15

Entry `daa722583bf7a2975b47e3a3d99b4d99fee0c4b0`; retained original
implementation base `2eeb938084822e70abe003e75cd081377891400e`.
Tasks 1/2 and the native script were resumed from their existing commits.
The historical CR-01 repair remains source-semantic BIOS P1 indication plus
PLAYER_START transfer, with no game acceptance or credit claim.

Same-run independent full-entry review found CR-02: importer-only byte identity
allowed a stale same-path native qualifier to restore the obsolete positive
token. The new substitution regression was RED against that implementation
and GREEN after repair. Source `9c556c2ee2a46d60b2ef1dd5b619aa1268b33a8e`
forces both executable artifacts to rebuild and binds both resolved paths and
SHA-256 values. It rechecks the qualifier before selected import and immediately
before guest launch, executes the verified path, and refuses changed/missing
runner identity as qualifier_stale with no guest invocation. Tests cover newer
timestamps, replacement before/after import, absent identity and unchanged
bytes. The rights-only commit `191c811abc18ae3118d8908a883681e084980e52` binds the changed synthetic test source.
The complete review and final identity addendum are in 05-14-CLOSEOUT-REVIEW.md;
zero current findings. Historical review outcomes are preserved.

| Check | Actual outcome and boundary |
|---|---|
| Initial affected SDK CTest | 34/34, 171.53 s, before Python-only CR-02 repair |
| Repaired positive suite | 40/40; later affected importer CTest also passed |
| Repaired mutation suite | 23/23, 5.741 s |
| Repaired affected CTest | 2/2, 170.31 s; qualification_runner 177/177 |
| SDK matrix after repair | 46 cases, 1,440 assertions, 10 lane executions, 27.594825 s |
| Real default-path freshness | qualifier fresh; no selected import or guest |
| Post-wave owned Debug at committed source/rights | 67/67, 156.23 s; private archive capture enabled, no mismatch captures |
| Fetched source rows | 141 verified; receipt predates CR-02 narrative-only documentation edit, source rows unchanged |
| Exact G3 at source/rights HEAD | 218 segment-3 commits; 196 media digests, 49 media names, zero guest PCs; no findings |
| HEAD-scoped public-content | pass, zero findings, 50 rights rows |
| Documentation gate | exit zero; existing Phase 04 documentation gate only |

native scripted start not attempted: GAME-02 Pending

No selected-media launcher, RetroArch application, hosted check, PR, push or
release occurred. C1..C47, total50/MAX_RUN_CHUNKS256/C50 R23 no-run remain.
Exact C47 cause and both original archive causes remain independently UNKNOWN.
Plan14's synthetic implementation and explicit non-attempt closeout are complete;
Phase05 and MEDIA-03/04/GAME-02 remain incomplete. No security threat or
whole-phase acceptance is closed by this receipt. Three pre-existing unrelated
configuration/preparation edits remain outside these commits.

## Plan 05-33 pre-call halt — 2026-10-16

Plan05-33 stopped before Task1 with zero production native calls and no
reservation. Its current entry/checksum pair has no independent pre-dispatch
trust anchor for the retained private C47 report, process receipt, and input
identities. The coordinator receipt binds the original tracked HEAD and three
unrelated paths, but not this pair or those private receipts. The pair is
internally consistent against its embedded inventory; that proves only its
current bytes. The currently observed private receipts cannot be described as
historically bound, and this execution did not recapture or replace their
baseline.

The tracked C1..C47 table and immutable history remain unchanged. C47 remains
the last shared observation at47/50; no C48 row, reservation, or selected
launch exists. Total50, MAX_RUN_CHUNKS256, and C50 R23 no-run remain unchanged.
The exact cause for C47 and both original archive causes remain UNKNOWN.

The helper compiled and its synthetic self-test passed 98/98 controls with zero
production native calls. Read-only history verification found a complete
non-shallow segment-3 range. The independent original-entry review remains
BLOCKED on the missing private-evidence trust anchor. The exact current full
gate suite and observation gates were not run because the entry could not be
authenticated. No source or runtime paths changed.

Next route: `$gsd-plan-phase 05 --gaps --ws first-playable-game` to plan a
trust-anchor recovery that establishes provenance at exclusive entry creation.
Do not treat the current pair as historically authenticated or unlock 05-28.
Phase05 remains incomplete; MEDIA-02 stays Complete and MEDIA-03/04/GAME-02
stay Pending.


## Plan 05-34 planned validation strategy — 2026-10-16

Planning only; no new runtime/test/helper implementation, selected import,
reservation, call, app or hosted evidence. Historical33 remains halted0/3
with98 synthetic controls and zero production calls. All existing C1..C47
rows and original segment-start remain unchanged. Current source14 is
complete for bounded synthetic BIOS P1 indication plus PLAYER_START only;
fresh verifier26a2644 remains gaps_found2/5 truths,2/4 criteria.

Plan34 carries prospective authentication and only original33 unexecuted
continuation. Task1's real tracer checks exclusive durable zero-call entry
publication, and synthetic controls exercise the full create/pin/check path.
Task2 explicitly returns the executor checkpoint before trusting the entry.
Only after that return does the parent directly capture/pin outside the child
baseline; its fresh continuation message supplies the actual private anchor
pathname and SHA256, completed Task1 state and resume point2. The fresh child
initializes its parameters from that message and passes entry-check before
Task3. Missing independent retained capture/delivery halts at zero calls.
No inherited environment, generic approval, user UAT or auto-advance change
can substitute for machine evidence. Retain98 controls;
paired entry/sidecar/snapshot rewrite including rewritten anchor must refuse
against the original independent pin. Changed current inputs and partial/
duplicate/interrupted entry or missing resume pin refuse before reservation/
guest process creation. Historical private C47 provenance remains UNKNOWN
and is not a prerequisite or source of new observation authenticity.

Tasks3/4 retain every original33 full-gate command, exact actual test names/
denominators, TSan instrumentation, current canonical28G3, immutable closure,
independent pre-call review, durable reservation and audit/finish control.
Only C48 and material-repair-conditionalC49 remain eligible under existing
total50/MAX_RUN_CHUNKS256/C50R23no-run. No replay/reset/new segment or
orchestration-attempt budget is introduced. At most one source-qualified
family and five primary source/test paths; exact derived contracts/identity/
rights/docs and automatic independent review/fixes/rerun/re-review remain
in the same execution. The maximum tracked surface is14 files; existing
headers/state layout, timing test file and generic media/testing docs stay
read-only and accurate. New cycle assertions are in semantics/MVS tests;
behavior/source contracts and current VALIDATION/review carry exact evidence.
All full/timing gates, atomic identities/rights, completed14 central security
reconciliation and28-owned historical transcription remain. Existing14receipt does not qualify selected-game success.

Central security reconciliation remains assigned in34Task4, including actual
completed14 evidence and proposed34 threats112..114/SC34; closure requires
direct evidence and independent review, never a proposed action. Existing
28/13/15/16/17 risks and require-closed phase gate remain. Accepted34 plus
unchanged13predicate readies28; any other outcome native halted/blocked.
Native chain14→34→28→13→15→16→17 preserves33zero-call halt as history.

Actual execution evidence, counts and reviewer outcomes must be appended
after they exist. This strategy does not create a C48 row or acceptance claim.

## Plan 05-34 execution disposition — 2026-10-16

Task 1 completed in commit e8f57a2: the prospective entry, checksum sidecar,
and 74 current snapshots were exclusively published; the required self-test
reported 112 unique controls and zero production calls. Task 2 completed after
the coordinator independently captured and delivered the pin. The real
entry-check exited 0 before any gate or observation, retaining C47 as the last
row and historical private C47 provenance as UNKNOWN.

A focused, zero-call lifecycle check found a deterministic append bug. With
the pinned entry accepted against its original C1–C47 history, a synthetic
current table containing one C48 row is rejected by the immutable entry
identity check with entry_current_identity_mismatch. The verifier derives
public-history identity from all current rows and compares it to the original
anchored history before its later append-only prefix check. Independent
read-only review confirmed that C48 audit, finish, and the C49 check/gate path
all reach this failing verification before completing their work. This was a
synthetic verifier call and source-path review, not an audit/finish CLI run.

Execution halted before Task 3. No full gates, selected observation, C48
reservation, C48 row, C49 attempt, or guest call was made. C1–C47, the
original segment start, the total-50/MAX_RUN_CHUNKS-256/C50-no-run boundary,
and both original archive-cause UNKNOWN outcomes remain unchanged. The helper
and independently delivered pin were not edited or replaced. Repairing this
immutable lifecycle contract requires a separately planned helper change and
fresh coordinator pin before resuming the continuation.

The focused security reconciliation closes T-05-112 for prospective entry
authentication. T-05-113, T-05-114, and SC34 remain open; completed14 central
security closure and the full Task 4 security/gate obligations remain
unfinished. MEDIA-03, MEDIA-04, GAME-02, and Phase 05 remain incomplete.

## Plan 05-35 planned validation strategy — 2026-10-16

Planning only;35 is unexecuted. Preserve34halt2/4 and33halt0/3 exactly.
CR-POST-01 is the fresh actionable lifecycle finding; whole-phase26a2644
remains a point-in-time gaps_found2/5truths,2/4criteria. Completed14 remains
bounded synthetic evidence; no selected/app/hosted acceptance is inferred.

35Task1 must first fail at the production append-lifecycle assertion, then
pass real create/pin/check/authenticated-synthetic-append/audit/finish and
material-repairC49 continuation in disposable synthetic roots. Keep all112
unique meaningful controls and instrument zero real reservations/calls.
Wrong prefix/segment/suffix order/duplicate/extra/missing/forged/stale receipt,
changed process/input/report/helper/pin/unrelated bytes must fail closed.
Archive exact old pinned34helper before editing; keep oldentry/sidecar/
74snapshots/pin immutable. After lifecycle fixes and independent review,
fresh35baseline/publication → explicit executor return → coordinator direct
independent capture/pin → literal private pathname/SHA256 in fresh continuation
→ real entry-check before long gates. Pin final helper once; postpin edits halt.

35Tasks2/3 preserve every unexecuted34Task3/4 gate and consequence. Full owned
Debug/inventory and SDKDebug/matrix/evidence, requiredS25/S25b/c/d/e/x/y/z/S26,
Z80/source/freshness, fullASanUBSan, affectedSDKTSan/effectiveinstrumentation,
docs/security/currentcanonical28G3/publichistory, exactclosure pre-call/final
independent original-base review all remain mandatory.112synthetic controls
are not these gates. At most one actual source-qualified existingCPU/board
repair, five primary/ten nonplanning paths; atomic source/state/inventory/
rights/oracle/claim docs and completed14 T-05-49..52 central reconciliation
remain.14tracked execution paths retain ten nonplanning plus four evidence
records. Five exactG3 consumer PLAN guard/scheduling updates are complete
in planning and read/verify-only in execution; no source-classification
or scanner exception or further consumer PLAN edit is authorized.

Six classified native edges resolve to explicit35truths and test expectations:
MEDIA03concurrency/interruption;MEDIA04adjacency,ordering,empty;
GAME02empty,encoding. MEDIA02unclassified stays flagged/unresolved; no7/7pass.
Three descriptorless prohibition judgments remain flagged-unverified.
All four requirements/eight decisions retain owners; requirement statuses stay.

The shared ledger remainsC47. NoC48reservation,row,call orC49attempt exists.
OnlyC48 and material-repair-conditionalC49 under total50/MAX_RUN_CHUNKS256/
C50R23no-run; attempted/uncertain entry consumes a slot even at zero instructions.
Only provennot_started/zero calls consumes none. Historicalprivateprovenance,
exactC47cause and both originalarchivecauses remain UNKNOWN. Only actual
R17/R18/R19 plus unchanged13predicate and clear review permits continuing35
and28; otherwise nativehalt/blocked and all downstreamheld.

### Plan35 planning-time canonical G3 preflight

Initial fullG3 found ownership-only paths .planning/METHODOLOGY.md at exact
7f1255ffd2acd4d4cd805a9edeea62d8ff547612 and .planning/WINDOWS.md at exact
3e120640b9ff6506f38fdf68839148256d6121e3. Both actual diffs are public
documentation; no private-evidence or source-classification exemption.
The six current guard copies add exactly their complete2path/8path immutable
DA declarations (full sets in35plan), retaining existing exactset/nonmerge/
noDelete checks and all scanner/privacy predicates.
Fresh canonical28G3 passes225segment3commits with zero findings. ProductionDE
expression controls reject wrongcommit,wrongpath,extra-path and omitted-path;
wrongowner/unknownpath remain rejected. Removing just the two newDA entries
and reversing AL35→AL34 plus3[0-5]→3[0-4] gives byte-identical originalHEAD
guards in all six copies. AL35 stays exactly10nonplanning paths.
Planning completes these guard updates now;35execution reads/verifies only
and retains14tracked paths. No full runtime/sanitizer/selected/app/hosted
gate or phase acceptance is claimed from this focused content preflight.

### Plan35 final planning checks and disposition

Independent plan check passed with override after exact guard declarations
were rechecked; the user accepted the bounded14-file scope warning for
planning only. Native structure:3tasks/errors0/warnings0; all4requirements
and8decisions covered;40 active command path/failure-direction probes have
0blockers/0warnings. Current exactG3 preflight:exit0,225commits,0findings;
its wrongcommit/wrongpath/extra/omittedpath controls reject. Security register
consistency passes with145rows/104closed/34highopen/7mediumopen; this is not
require-closed. Existing112helper controls pass at zero production calls;
no production lifecycle repair or broad runtime gates ran in planning. Old
33/34 receipts, pinned34helper/entry/sidecar/74snapshots and public rerun
rows remain unchanged.35 is sole ready;28 waits on actual successful35.


## Plan 05-35 execution — zero-call pre-call review halt (2026-10-16)

The lifecycle helper was repaired and independently reviewed; current self-test
passes134unique named controls, retaining all112 prior required names without
duplicates or empty outcomes. Disposable-root production create_entry,
verify_entry, synthetic appended-C48 audit, material-C49 readiness/audit and
finish controls pass. The retained RED reproduction is the archived pinned34
payload verifier rejecting a synthetic C48 suffix with
entry_current_identity_mismatch; it is not a new old34guest execution.
Named baseline/suffix/old34pin/report/freshness/interruption/gate/review controls
and their limits are recorded in05-35-REVIEW.md. No synthetic fixture pass is
promoted to a full runtime gate or selected-game result.

The coordinator archived the exact old pinned34helper before editing; all
old33/34evidence and all74old34snapshots remain unchanged. After final lifecycle
review, a fresh independently captured baseline bound the helper,79prospective
snapshot keys and727current file identities. A fresh publisher exclusively
published the entry and returned terminal. The coordinator directly verified
its bytes and retained an external canonical anchor/digest; a fresh executor
received literal pin values and passed the actual entry-check before long
gates. A coordinator corroboration also passed before closeout edits. Both
entry-checks reported zero production native calls.

Fresh independent pre-call review then found CR-PRECALL-01: the tracked report
lacked the required RED/GREEN detail, named negative outcomes, production-path
reachability and gate-argument review. The coordinator accepted that incomplete
report before publication. No gate receipt, independent pre-call receipt,
reservation or selected invocation was created. The current report repairs its
documentary omissions for closeout; the original pin/snapshots remain immutable
and cannot authorize calls against the changed report. No silent re-pin or
postpin helper repair occurs.

C1..C47 rows and the original segment-start remain unchanged. No observation
row is appended for this zero-call halt. C48/C49 remain unspent; total50,
MAX_RUN_CHUNKS256 and C50R23no-run remain. C47cause, historical private C47
provenance and both originalarchivecauses remain UNKNOWN. Runtime source,
contracts, source manifests and rights records are unchanged; no guest behavior
advanced. Full Debug/ASan/UBSan/TSan gates, actual selected C48/C49, actual app,
hosted and whole-phase acceptance verification are unrun at this boundary.

The parent completed the assigned focused security and zero-call closeout
checks; their exact current counts/results are recorded in35SUMMARY and
SECURITY. Helper audit/finish and final independent closure review retain their
actual result; no missing authorization is relabeled clear. Native outcome is
halted, Routing:halt, holding28/13/15/16/17. Phase05 remains incomplete and no
requirement is newly completed. Next `$gsd-plan-phase 05 --gaps --ws first-playable-game`.

## Plan 05-36 planned validation and cheap preflight — 2026-10-16

Planning only;36unexecuted. The35halt and entire existing validation prefix,
C1..C47 and original segment stay unchanged. New36owns CR-PRECALL-01 complete
prepublication report acceptance and inherited bounded continuation. Reuse
the existing helper/134controls; do not infer guest progress from tooling.
All broad runtime/sanitizer gates, independent exact-closure reviews, atomic
source/state/rights/oracle/claim consequences and retained28/13/15/16/17
acceptance remain mandatory under the exact36contract.

Production audit found hardcoded35capture/namespace/inventory, one-review-commit
capture rule, tracked report/HEAD/index freeze beforeC48, report digest in
load_pre_call and exact private candidate/final receipt exclusions. Plan36
requires complete independent source/control/argv/report acceptance BEFORE
EVERY prospective capture/publication/pin. The execution-time helper correction
replaces its incompatible postcapture-report-commit rule with exact accepted
current HEAD/tree/index/report/helper/inventory equality and zero intervening
commit/path allowance; capture digest arrives externally without helper/report
rewrite or digest recursion. Actual disposable Git roots must exercise the real
validate_parent_capture plus named missing/incomplete/stale-review, changed
helper/report/inventory/index, extra-commit, wrong-reviewer and wrong-capture
controls before real capture. Publisher terminal return precedes coordinator
pin, real fresh-child entry-check precedes long gates, with read-only
post-gate reviews without tracked report edits, and self-test before final
closure seal. Actual disposable gate/receipt generation and materialC49/check/
audit/finish must prove reachability; constructor-only agreement is insufficient.
Revision2 adds planned production_parallel_observers_reserve_and_launch_once
to Task1's existing self-test: two synchronized production check/observe
processes contend for one disposable exclusive reservation, with exactly one
synthetic launch/shared spent slot and an explicit losing refusal. Zero/dual
launch, missing loser outcome, duplicate accounting, timeout, baseline/pin
mutation or any real reservation/call fails. Only external gate/process seams
are injected; production reservation/validation/accounting stay exercised.
All original134unique controls and112prior names remain required. This new
control is execution work and has not run; no prospective total is asserted.
Revision2 planning checks pass: gap-plan schema, three-task structure with
zero errors/warnings, all eight36failure-direction rows and git diff --check.
The phase probe retains14legacy blockers; all eight automated argv remain
byte-identical. No runtime/helper/private evidence or guest call was run.

Current36 scope disposition retains the actual optional-branch maximum14tracked
paths, fiveprimary/tennonplanning, three tasks65000/100000 including16000review
reserve. It does not inherit35approval. Runtime and source/state/rights/oracle/
security consequences are one reviewed closure before conditionalC49; branches
omit unnecessary changes and excluded paths/families or budget overruns halt.

Revision1 planning checks: gap-plan frontmatter and three-task structure pass;
all eight36failure-direction rows pass. Phase-wide failure-direction probe
retains14legacy blockers in executed plans; no new36blocker. Command-path
probe reports not_applicable with zero findings, not semantic verification.
Exact automated command sets for36and all five consumer files match the saved
pre-revision probe after entity normalization, preserving every current G3
guard and its prior inverse-check evidence. No guard changes, broad runtime
rerun, helper/private mutation or prospective capture occurred in this revision.

Cheap actual preflight: production helper self-test through imported unchanged
bytes passes134unique named controls, zero real nativecalls/reservations;
all134current required names have nonempty outcomes. Only its final production
self-test receipt was captured in memory; synthetic fixture writes remained
real in disposable roots, so no persistent private receipt/helper/entry/pin
change occurred. Initial overly broad interception suppressed a synthetic
receipt and failed with self_test_receipt_missing; restricting interception to
actualROOT corrected the harness without changing helper/tests/assertions.
This initial harness failure is retained, not a claimed production defect.

Current inventory check passes31fields/10compiledsources/no mutableglobals or
callback-owner mutation; its actual mutation self-test passes. Retained04docs
gate passes. Phase05security consistency passes30highopen, not require-closed.
Required source check passes141rows withS25/S25b/c/d/e/x/y/z/S26. Canonical28G3
passes228segment3commits with196media-digest candidates,49media-name candidates,
zero guest-PC candidates and zero findings; these are scanner denominators,
not published private input identities. No new immutableDA declaration needed.
All six AL36/owner extensions invert byte-for-byte to originalHEADguard,
each AL36 has exactly10nonplanningpaths; all13preconditions unchanged.
Native gap schema and structure pass with3tasks/errors0/warnings0. Native
ready set exactly[05-36],28 immediate dependency36; consumerplan conditions
still require actualR17/R18/R19/unchanged13/clear reviews.

At the planning-time snapshot, new118/119/120/SC36 models were proposed and
not mitigation closure. Execution later closes only118 andSC36 on their
specific evidence;119/120 remain open. The six classified spec-less edges
become explicit36must_haves/controls; unclassifiedMEDIA02 remains flagged
unresolved and descriptorless prohibitions remain flagged-unverified. No7/7
executed edge claim.

C48/C49 remain unspent. Total50/MAX_RUN_CHUNKS256/C50R23no-run and conservative
attempt accounting unchanged; no reset/segment/replay. Historical provenance,
exactC47cause and both originalarchivecauses remain UNKNOWN. Phase05 incomplete,
MEDIA02Complete;MEDIA03/04/GAME02Pending. Next named step only after user
continuation: `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`.

## Plan 05-36 execution — C48 pre-call gate stop — 2026-10-16

The fresh continuation passed the bound `entry-check` at zero calls before
starting long gates. The first gate invocation failed closed because the
`sdk-debug` compile-command database was absent. Enabling
`CMAKE_EXPORT_COMPILE_COMMANDS` in the ignored local SDK Debug cache supplied
that build identity without editing a tracked preset or source file; the
second gate attempt then ran the complete ordered 32-command contract and
sealed its closure/archive identities without changing the closure.

That attempt recorded 26 passing and six rejected gate results. All five CTest
commands exited 0 and enumerated the expected counts (owned Debug 67, SDK
Debug 54, owned ASan/UBSan 67, SDK ASan/UBSan 54, SDK TSan 19). Their captured
CTest output marked every test `Passed`, but the helper parsed each padded row
name with trailing dots and compared those strings to the unpadded JSON names;
all five aggregate records therefore failed exact-name equality. The SDK
matrix command ran eight unittest cases and printed its passing controls, but
the unittest summary was emitted on stderr while the helper's summary parser
reported `producer_summary: null`; that aggregate was also rejected. No
failing test case, sanitizer finding, source-row error, or content/security
finding was reported. The helper nevertheless returned a failed full gate, so
the result was not waived.

The immediate bound `check C48` returned
`control failed closed: complete_gate_receipt_missing`; the actual bound
`audit C48` reported `no reservation; native calls: 0`. No candidate review,
reservation, attempt marker, validation row, or native qualifier process was
created. C48 remains unspent; C49/C50 remain unattempted. The C1..C47 prefix,
segment, unchanged13 predicate, entry, pin and current inputs remain intact.
No source-demand candidate, selected boot, C48/C49 repair, or continuing
R17/R18/R19 outcome was established. Routing is halt; 28/13/15/16/17 remain
held. MEDIA-02 is Complete; MEDIA-03, MEDIA-04, GAME-02 and Phase05 remain
incomplete.

## Plan 05-37 planning allocation — 2026-10-16

Planning only at ea39990c5c6b3b8593ceb7cf19cd731489677b3d. G-05-R36-01
comes from actual36sealed output: all32commands returncode0;26passing records/
six parser refusals, five CTest lanes67/54/67/54/19allPassed and8matrix cases
with unittestsummary on stderr. Read-only source inspection confirms CTEST_ROW/
parse_ctest_result captures separator dots and run_gates.command discards
run_logged stderr before metric_python. The actual36receipt remains failed;
checkC48refused complete_gate_receipt_missing and audit proved no reservation/
nativecalls0. Final review/finish47bd7f5 remains point-in-time routehalt/noC50.

| Planned check | Owner | Acceptance and failing direction | Threat Ref |
|---|---|---|---|
| Actual sealed36parser RED, strict production GREEN/negative self-tests |37Task1 | Correct CTest structural separator versus exact literal names and matrix bothstream summary collection; failures/skips/duplicate/unexpected/missing names, malformed/conflicting output, nonzero exit or wrong denominator refuse; all146prior names/134previous/112inherited and production lifecycle/race remain; absent outcomes or real sinks fail | T-05-121,T-05-122 |
| Complete report and independent fresh publication |37Task1 | Persist controls and commit complete report before every capture/publication/pin; exact independently accepted helper/report/control/argv/inventory, terminal publisher return→parent validation/pin→fresh child real entry-check; drift/order violation fails | T-05-122 |
| Unchanged full32-command current gate and independent pre-call review |37Tasks2/3 | Debug/SDK/source/inventory/ASanUBSan/affectedTSan compile instrumentation/docs/security/public/currentcanonical28G3, exact logs/names/positive denominators/closure; any refused/missing gate holds candidate | T-05-121,T-05-123,T-05-SC-37 |
| Actual C48 audit, at most one eligible source-qualified repair, conditionalC49 |37Tasks2/3 | Original accounting and exact13predicate; meaningful RED/GREEN/wrong-result/neighbor controls, atomic source/state/manifest/oracle/subset/rights/claim consequences and same-run independent review/fixes/re-review; unsupported/ambiguous/secondrepair/C50halts | T-05-123 |
| Actual final checks, independent excluded receipt and finish |37Task3 | Self-test/current checks persisted before seal; exact excluded private final-review receipt then finish without covered writes; stale closure or continue without actual sourcedR17/R18/R19/all13criteria/clear reviews fails | T-05-122,T-05-123 |

37wave15dependscompleted14;28depends37/wave16 then13/15/16/17waves17..20.
All13preconditions remain byte-identical. Six currentG3 plan copies add exact
AL37tennonplanningpaths/owner37 only, preserving AL36and every historical
declaration/predicate by inverse comparison. No newDA or scanner waiver.

Current37scope assessment: actual conditional14tracked paths/fiveprimary/
tennonplanning, three tasks65000/100000 including16000reviewreserve;
calibrationfactor1/sample_count0/confidencelow. Prior35/36dispositions are not
37approval. Runtime and exact source/state/rights/oracle/security consequences
need one reviewed closure; no-repair/board-only omits unrelated branches.
Excluded path/family/secondrepair/contextoverrun halts with concrete evidence.

Security adds only four proposed high-open37rows: all149existing statuses
remain112closed/32highopen/5mediumopen; new153total/112closed/36highopen/
5mediumopen. No mitigation executes from planning. Deterministic spec-less
fallback7items retain six explicit native truths/controls or unchanged owners;
MEDIA02unclassified stays flaggedunresolved. Canonical projectProhibitions
emits three descriptorless unresolved items without verification/check_*fields;
each remains flagged-unverified. No7/7executed claim or invented descriptor.

Actual36failed gate and every executedPLAN/entry/helper/archive/snapshot/
capture/pin remain immutable. OriginalC1..C47/segment/total50/
MAX_RUN_CHUNKS256/C50R23no-run unchanged; attempted/uncertain consumes a slot,
only provennot_started/zero-call consumesnone. ExactC47cause/historicalprivate
provenance/bothoriginalarchivecauses UNKNOWN. No runtime/helper/private-receipt
mutation, selected/import/app/hosted/release action or whole-phase rerun here.
26a2644keeps point-in-time gaps_found2/5truths,2/4criteria;14closed sourceadapter
gap not reopened. MEDIA02Complete;MEDIA03/04/GAME02Pending;Phase05incomplete.

## Plan 05-37 execution halt — blocking parser review before full gates — 2026-10-16

The publisher returned, parent-side publication verification and external pinning completed, and the fresh continuation's bound `entry-check` passed with zero calls. Before the full 32-command gate, a fresh independent review found that the live CTest parser ignores unmatched trailer text. Passing rows plus a 100-percent summary followed by `The following tests FAILED:` and a failure listing can therefore be accepted, contrary to 05-37's conflicting-output rejection requirement. The review verdict is BLOCK. No new helper publication or pin is authorized, so no long gate was started.

The actual bound `check C48` exited 1 with `complete_gate_receipt_missing`. The actual `audit C48` reported no reservation and zero native calls; no C48 artifact or table row was created. C48 remains unspent; C49/C50 were not attempted. No source demand, R17/R18/R19 outcome, repair, or unchanged13 acceptance was established. Routing is halt and 28/13/15/16/17 remain held. C1..C47, the original segment and budgets, all13 predicates, and existing private/history artifacts remain unchanged. MEDIA-02 remains Complete; MEDIA-03, MEDIA-04, GAME-02, and Phase05 remain incomplete.

The review finding is the unresolved owner for a future authorized plan: reject CTest failure/skipped/not-run trailers and malformed or contradictory result-like output through the production parser and receipt path, then obtain fresh independent acceptance and a new prospective publication before retrying any full gate. Next GSD step after user continuation: `$gsd-plan-phase 05 --gaps --ws first-playable-game`.

## Plan 05-38 consolidated recovery ownership — 2026-10-16

Resolved qualification-loop Debug supplies the reviewed complete-stream parser and152controls; no new parser implementation or game result is claimed. Only38is prospective native-ready after completed14. Historical37halt and all old33..37publications/receipts remain immutable. Fresh source/control/full-diff/rights/claim/argv/inventory review and in-scope fixes precede every acceptance/capture/publication/pin; postgate review checks actual receipt/closure/current state only. Proved unused replacement preserves old bytes and uses a distinct exclusive publication/pin; attempted/uncertain history carries its slot and stops replay. Tasks1..3 own fresh admission, unchanged32gates/C48, one source-qualified existing CPU-or-board repair and original conditionalC49, atomic consequences and final review/finish. C1..C47/segment/50/256/C50no-run and13criteria remain unchanged;28/13/15/16/17 stay held until actual sourcedR17/R18/R19 and clear reviews. This authorized run ends after38. Phase05 incomplete; MEDIA02Complete;MEDIA03/04/GAME02Pending. MEDIA02unclassified remains unresolved; other six spec-less edges are explicit plan obligations, not executed passes.

## Plan 05-38 actual outcome — 2026-10-16

The user-authorized consolidated recovery passed fresh source/control/report acceptance, exclusive publication, independent parent pin, and the real zero-call entry check. All32 real gates passed at the accepted closure; the receipt reports closure_unchanged=true, and the fresh independent receipt review was clear (32 ordered command rows and64 matching log identities). The old parser refusal is no longer the live blocker. These are tooling/build/test results, not selected-game acceptance.

C48 executed exactly once after the immediate pre-call check. It consumed one native call and one shared slot. The public-safe result is native_execution_error; guest execution was reported, but no verified attract/start checkpoint. Its finite failure tuple is sound_cpu / bus_access / bus_failure. No source_demand candidate, R17/R18/R19 route, or material existing CPU/board repair was established. Exact cause remains unknown. C49 is unspent and was not authorized by this result; no C50 launch occurred. Original C1..C47, segment, total50, MAX_RUN_CHUNKS256, C50 R23 no-run and all13 acceptance predicates remain unchanged. C47's cause/private provenance and both historical archive causes remain UNKNOWN. This run ends after38;28/13/15/16/17 remain held.

The original C48 audit failed closed with observation_report_result_mismatch: observe parsed the producer's valid JSON, while audit required the helper's canonical serialization. A RED reproduction against immutable C48 bytes proved the mismatch. The published helper, entry, all receipts,64 logs, raw/sanitized reports, snapshot bytes and external pin are preserved. The narrow same-run tooling repair uses the existing strict_json(canonical=False) at both producer boundaries, retains canonical private receipts and exact raw-byte/digest/freshness/result checks, rejects duplicate keys and nonfinite JSON constants, and changes no native source/classification/budget. No real call or new publication followed the repair.

Focused zero-call controls pass: unchanged C48 report re-derivation, six valid JSON serializations, eight malformed/duplicate/encoding/nonfinite negatives, six forged-result refusals, changed-raw-byte refusal and a killed canonical-reader omission mutant. All170 original observation/publication identities and the three user-file hashes remain unchanged. The pre-call152-control receipt remains immutable point-in-time evidence. A post-observation full self-test intentionally refuses preexisting_c48_or_c49_reservation_or_result; this guard is retained, not bypassed or represented as a new152-control pass. The repaired helper has not been admitted under a new entry. The original failed audit is not retroactively green; the old pin cannot authorize the changed helper or any further call. Independent focused/final review and the actual blocked finish are recorded at closeout.

Phase05 remains incomplete; MEDIA-02 Complete; MEDIA-03, MEDIA-04 and GAME-02 Pending. The point-in-time whole-phase26a2644 verdict remains2/5 truths and2/4 criteria. Do not generate another generic gap plan or replay C48. Next named step is targeted debugging of the actual C48 sound-CPU bus-access failure, using the retained private evidence and preserving C48 spent/C49 unspent; any future call needs its own valid source-qualified authorization and entry.
