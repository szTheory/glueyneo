---
status: resolved
trigger: "Phase 05 Z80 integration blockers"
created: 2026-10-14
updated: 2026-10-14
workstream: first-playable-game
entry_head: 976e0012d4f863111eb0676a519a9586d2f54989
---

## Current Focus

hypothesis: All five confirmed runtime/build/evidence defects are repaired and independently reviewed; exact public source dispositions close the revision-bound ownership/media metadata findings without changing strict global predicates.
test: Committed repair identity/source/control gates and the exact synchronized owning Plan 27 G3 command.
expecting: Preserve the original strict G3 findings and qualify only the exact reviewed repair paths and immutable public metadata.
next_action: Pause at the resolved debug boundary; the next user-invoked command is $gsd-execute-phase 05 --gaps-only --ws first-playable-game. Manager completes the documentation commit and its final revision controls; no selected execution here.
bug_class: Bohrbug (deterministic missing dependencies and instruction-boundary ordering)
sbfl: skipped; no per-test coverage spectrum is configured
known_pattern_candidate: none; previous knowledge-base entries concern archive tooling rather than runtime sound
reasoning_checkpoint:
  hypothesis: "Sound callbacks expose new latch data to past Z80 time because only instruction completion advances sound; package staging and identity use incomplete dependency lists. The fixed audio window ignores the selector."
  confirming_evidence:
    - "gn_write8 mutates command before gn_mvs_sound_advance runs after gn_run_cpu; reply callbacks likewise sample before that advance."
    - "stage_documentation_project omits third_party/chips; RELEVANT_FILES omits both linked headers."
    - "Fetched pinned MAME init_audio configures distinct BIOS/cart entries and set_use_cart_audio selects them; the normalized bundle supplies no audiobios. neogeo.h defines main master/2 and audio master/6."
  falsification_test: "Regressions must fail with original synchronization, mapping or dependency lists and pass after their individual repairs."
  fix_rationale: "Advance old sound state before the bus transfer mutates/samples it, then advance only remaining instruction clocks; connect source selection without inventing missing bytes; include actual linked dependencies."
  blind_spots: "No physical board timing or selected-media rerun is authorized; only bounded sequential MOVE bus timing is exercised. Public synthetic v2 import and legacy compatibility are verified; staged private input has only read-only identity/metadata readiness evidence, not importer or guest qualification."
  candidate_causes:
    - "code: instruction-only sound catch-up, disconnected selector and hand-maintained dependency omissions"
    - "data: normalized bundle lacks the separate audio BIOS required when the BIOS source is selected"
    - "environment: relocated builds expose a missing include tree hidden by the in-tree build"
  and_gate: "yes for relocated compile failure: linked Z80 plus source staging omission; BIOS selection also requires selected source plus absent normalized bytes. Timing and identity defects are independent."

## Symptoms

expected: The linked per-instance Z80 candidate obeys the source-qualified command/reply bus ordering and audio source map; relocated static/shared source builds include its complete dependency tree and notices; runtime source identity includes every linked input; clock arithmetic has a qualified source and partitioned-boundary evidence.
actual: Candidate 5830235 has a passing synthetic sound handshake but full owned Debug is 63/65, with two relocated documentation package failures, and independent sound review has three blockers and two warnings open.
errors: sdk_package_docs_static and sdk_package_docs_shared cannot compile the staged Z80 candidate because the vendored z80.h tree is omitted. Other review findings concern post-instruction catch-up, an unconnected audio selection latch, two omitted source-identity headers and missing clock-ratio source evidence.
timeline: Sound WIP was committed after C45 at 58302351d4b78dbcdadca8b48a932b7a794fd761, then reviewed and recorded at entry HEAD 976e0012d4f863111eb0676a519a9586d2f54989. Pre-sound passes do not qualify it.
reproduction: Read 05-27-SOUND-REVIEW.md and the current 05-27-SUMMARY.md under the workstream's 05-selected-mvs-boot phase; run the named CTest consumers and focused MVS tests on the owned-debug build. Preserve and inspect existing private failure evidence without publishing its bytes or machine paths.
symptom_source: Captured execution and independent review from the immediately preceding authorized step; no missing user-supplied symptom information or new fix-choice decision remains. User invoked the recommended find-and-fix debug command.

## Scope and Invariants

- This is the authorized debug step for all five captured sound findings, including their directly required package helper, tests, source records and documentation. The earlier execute plan's fixed 15-path ownership is the reason for this new step, not a prohibition on repairing that helper now.
- Entry revision and WIP must be retained. Do not withdraw or discard candidate work; no destructive cleanup or history rewriting.
- C remains 45/50; no C46, C45 replay, counter reset, selected qualification run, new gap plan, or downstream plan execution in this debug step. The shared rerun table and historical receipts remain unchanged.
- Phase 05 and GAME-02 stay incomplete. Fixing these findings does not establish selected-game compatibility, audible sound or original-silicon truth.
- Preserve the three unrelated config/preparation working-tree changes and stage explicit owned paths only.
- Follow AGENTS.md and METHODOLOGY.md: actual automated evidence, primary immutable sources, independent focused repair review, no gate/test-budget/golden relaxation, no private media, guest PCs or personal paths in Git.
- Do not replace a concrete defect with another request for a failing capture. Available logs already reproduce the package issue; construct rights-safe synthetic timing/selection regressions as needed.
- Validate the audio-selector finding against actual hardware/profile sources and normalized media. Do not invent BIOS bytes, silently select a substitute program, or broaden supported claims beyond available evidence.
- Fresh candidate gates include applicable sanitizers and the now-linked Z80 conditional TSan check; record unsupported outcomes precisely. Original archive failure causes remain independently UNKNOWN.
- No push/release. Pause at this debug workflow boundary with the exact next command derived from the final actual state.

## Evidence

- timestamp: 2026-10-14
  checked: Final integrated v2 gates and focused independent rereview.
  found: Owned Debug 65/65, SDK Debug 52/52, owned ASan 65/65, SDK ASan 52/52, applicable SDK TSan 15/15, matrix 45 cases/1440 assertions all pass without CTest exclusions or timeout changes. The final two-line Libretro missing-source preflight is covered by current full SDK Debug/owned ASan/TSan and affected SDK ASan 4/4 after the full ASan run. Native timing/source omission mutants fail targeted tests, then restored source passes. Independent focused review is CLEAN.
  implication: All five sound findings and direct sanitizer prerequisites are self-verified; manager commit/revision checks remain. This does not complete Plan 27 or selected acceptance.
- timestamp: 2026-10-14
  checked: Reset hold/release qualification and legacy frontend behavior.
  found: Immutable MAME execution-interface reset resumes clocked devices; Z80 reset leaves HALT and sets PC zero; the selected configuration wires NMI/IRQ but no main-controlled reset hold. Source table now refetches 128 rows. Native six-entry allocation tests pass under ASan; Libretro rejects legacy missing audio before instance creation with bounded log and permits subsequent v2 load; qualifier reports missing_audio_region without execution.
  implication: BIOS reset selection is not bypassed or deferred without source evidence; legacy compatibility does not fabricate missing source bytes.
- timestamp: 2026-10-14
  checked: Authorized alternative private input inspection and reversible staging.
  found: A separately supplied input matches the immutable public audio pin and was copied into the verified ignored default discovery root. Original inputs are retained outside discovery; originals unchanged, private directories/files use restrictive modes, exactly one supported pair is discoverable. Generic copied names initially collided with public synthetic fixture names in historical G3; distinct neutral names remove that collision without rule changes. Strict full G3 passes on activated inputs; C45/control and six protected hashes remain unchanged.
  implication: A compatible candidate input is staged for the next authorized execute step. No selected import, guest execution, C46, download, archive mutation or public identity/path disclosure occurred.

- timestamp: 2026-10-14
  checked: Independent reset review, fetched pinned HC259 device source and MVS callback wiring.
  found: HC259 device_reset clears output5 to zero and drives BIOS selection. Slot-init entry1 does not qualify reset-to-cart. Initial repair's cart reset assumption was wrong and was rejected; manual/watchdog latch and sound selection now reset consistently to BIOS. Private archive metadata includes a correctly sized audio BIOS member; no private bytes or identities were published.
  implication: Extend the versioned media source contract with explicit BIOS bytes; preserve six-entry legacy ABI reads and truthful missing-source stop, never fake a cart fallback.
- timestamp: 2026-10-14
  checked: First complete pre-v2 repair batches and unchanged-budget TSan rerun.
  found: Owned Debug 65/65, owned ASan 65/65, SDK Debug 52/52 and matrix 45 cases/1440 assertions passed. SDK ASan 51/52 failed strict storage audit on compiler-injected metadata. TSan initially 12/15 (two link failures and combined trace timeout), then 14/15 after THREAD fix; the same combined trace timed out at its unchanged 60-second budget.
  implication: These are retained pre-v2 evidence, not final qualification. Repeated timeout disproves a contention-only explanation; no-arg aggregate duplicated the required standalone board workload. Remove only that duplicate invocation, retaining all assertions in required mvs_board_behavior.
- timestamp: 2026-10-14
  checked: Sanitizer storage-audit prerequisite repair.
  found: Strict parser remains unchanged; a same-source production-property archive explicitly disables instrumentation, with actual compile-command source/options equality and final-override validation. Sixteen audit unit tests and actual ASan storage audit pair pass. Missing sources, changed definitions and later sanitizer flags fail closed.
  implication: The audit now tests authored mutable-global storage without treating compiler-generated descriptors as guest state; actual sanitizer execution continues to use instrumented runtime.

- timestamp: 2026-10-14
  checked: Original runtime against new synthetic boundary/source regressions, then repaired runtime.
  found: Original instruction-only catch-up fails sampled reply assertion; original source map fails distinct BIOS/cart reply assertion. Repaired read/write boundary, source mapping, reset and 5,151 clock partitions pass. An independent mutation omitting command catch-up fails the old-command assertion.
  implication: Both directions of latch ordering and the disconnected source map have concrete automated reproductions; no selected media was executed.
- timestamp: 2026-10-14
  checked: Source, identity, relocated package and historical guards.
  found: 122 immutable source rows refetch successfully; Z80 source audit and 31-field/10-source owned inventory pass; seven matrix identity tests pass; relocated static/shared docs tests pass; full G3 and exact C45/control guard pass unchanged.
  implication: Package closure and source/clock identity findings have positive evidence; final current-source gates and independent review remain required.
- timestamp: 2026-10-14
  checked: Fresh full applicable TSan lane, without importer exclusions.
  found: Test-only importer link lacks THREAD flags although the zlib archive is instrumented; unresolved sanitizer symbols reproduce. Helper propagated only ASan flags. Explicit THREAD propagation and NONE/ASan/THREAD command regression now pass focused testing.
  implication: The historical deferred description of uninstrumented zlib was inaccurate. This directly required lane prerequisite is repaired; actual TSan rerun remains pending.

- timestamp: 2026-10-14
  checked: Entry working tree and installed GSD runtime.
  found: HEAD 976e0012d4f863111eb0676a519a9586d2f54989; only the three known unrelated config/preparation paths are dirty. OpenGSD runtime identity is @opengsd/gsd-core 1.16.0; init.debug resolves the debugger model to gpt-6.1-sol and tdd_mode false.
  implication: Start a new find-and-fix session from the captured sound candidate, without redoing the earlier recovery run.
- timestamp: 2026-10-14
  checked: 05-27-SOUND-REVIEW.md and current canonical 05-27-SUMMARY.md.
  found: BL-01 sound bus ordering, BL-02 audio source selection, BL-03 source package staging, WR-01 runtime identity closure, WR-02 clock source/boundary evidence are open; candidate is preserved and Plan 05-27 is blocked 1/3.
  implication: Investigate and reconcile all five findings together within this debug step.

## Eliminated

- hypothesis: MAME slot-init audio entry 1 establishes reset-to-cart behavior.
  evidence: Pinned HC259 device_reset clears output5 and drives BIOS selection; generic execution reset resumes the clocked Z80 at PC zero. Independent review rejected the initial reset assumption.
  timestamp: 2026-10-14
- hypothesis: The combined synthetic TSan timeout is caused only by concurrent heavy lanes.
  evidence: The unchanged 60-second timeout recurred after other heavy lanes ended; the required standalone board workload took 87.39 seconds. Removing only its duplicate aggregate invocation retained assertions and produced a final 2.81-second aggregate pass.
  timestamp: 2026-10-14

- hypothesis: Editing Z80-ADMISSION.md is required before implementing the sound seam in Plan 05-27.
  evidence: P27-R20-01 rejected that earlier stop; transcription is explicitly deferred to Plan 05-28. Current actual package and runtime defects supersede that stop.

## Resolution

root_cause: instruction-only sound catch-up; disconnected fixed audio source selector plus absent normalized BIOS source; omitted staging/header identity dependencies; missing fetched ratio evidence; test-only importer omitted THREAD compiler/link flags
fix: callback-safe sequential transfer position and before-transfer sound catch-up with remaining-clocks accounting; explicit version-2 BIOS source and consistent reset/watchdog selector with safe legacy prefix and missing-source stops; vendored tree staging and header identity closure; immutable clock/reset rows and partition tests; configured THREAD importer flags; strict compile-closure storage audit; remove duplicated aggregate board call while retaining required standalone assertions
oracle_type: specified (bounded sequential MOVE bus contract and explicit source map), derived (integer 3:1 clock partition invariance)
verification:
  target_test: {result: pass, scope: synthetic sound boundary/source/clock and source identity regressions}
  mutation_check: {result: pass, reason: targeted native omission mutation used instead of unavailable Stryker, mutant_killed: command catch-up omission}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, rationale: only the duplicate board invocation was removed from the aggregate; identical assertions remain required in standalone mvs_board_behavior}
  adjacent_tests: {result: pass, suites_run: [full-owned-debug-65/65, full-sdk-debug-52/52, full-owned-asan-ubsan-65/65, full-sdk-asan-ubsan-52/52, post-review-sdk-asan-4/4, applicable-sdk-tsan-15/15, matrix-45-cases-1440-assertions]}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true}
  guardrail_verdict: accepted
  independent_review: clean
  commit_revision_checks: repair 4c99656605781aea7eedec72502d495c3567d136 identity clean, source 128 rows, inventory 31 fields/10 sources, exact C45 control pass; owning G3 exact reviewed disposition pass over 148 commits; final documentation commit checks manager-owned
files_changed:
  - .planning/debug/phase05-z80-integration.md
  - .planning/workstreams/first-playable-game/ROADMAP.md
  - .planning/workstreams/first-playable-game/STATE.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-SOUND-REVIEW.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-SUMMARY.md
  - .planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-GAP-LEDGER.md
  - CMakeLists.txt
  - docs/mvs-media.md
  - docs/ownership-and-errors.md
  - docs/testing.md
  - experiments/owned_cpu/cpu.c
  - experiments/owned_cpu/cpu.h
  - experiments/owned_cpu/source-manifest.json
  - experiments/owned_cpu/state-inventory.json
  - include/glueyneo/glueyneo.h
  - src/instance.c
  - src/libretro/libretro_core.c
  - src/mvs/mvs_bus.c
  - src/sdk_private.h
  - tests/consumers/check_package.py
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/sdk/test_matrix_evidence.py
  - tests/tools/check_runtime_storage.py
  - tests/tools/test_check_runtime_storage.py
  - tools/mvs/mvs_import.c
  - tools/mvs/mvs_qualify.c
  - tools/mvs/qualify_local_boot.py
  - tools/sdk_evidence.py

## Prevention and final handoff

why_not_caught: The original handshake test waited thousands of clocks, masking transfer ordering. The selector test observed only the board bit, not fetched bytes. Manually maintained source-staging and identity lists omitted the newly linked vendor tree/headers. The prior six-role media contract could not express the BIOS source. Clock arithmetic had synthetic behavior without its fetched clock oracle. TSan helper flags and instrumented-symbol audits had not been completed for the linked candidate; an aggregate duplicated a separately required long board workload.

recurrence_guards:
  - tests/mvs/test_mvs.c:check_sound_bus_boundary observes a reply during the 16-clock absolute-long read and old command during a 20-clock immediate absolute-long write, after the bounded backend's 40-clock reset event; targeted omission mutants fail both ordering oracles.
  - tests/mvs/test_mvs.c:check_sound_clock_and_sources checks all 5,151 partitions of total clocks 0..100, exact ticks total/3 and remainder total%3, continuation pins/state, distinct original sources and absent-source failure.
  - tests/mvs/test_mvs.c:check_sound_selector_reset uses actual mapped selection, independent instances, watchdog and manual resets; the exact legacy six-entry allocation is exercised under ASan by check_sound_bus_boundary.
  - tests/mvs/test_mvs.c:check_callbacks checks unsupported version 3, explicit legacy missing-audio rejection/log and subsequent v2 recovery; all required standalone board assertions remain after removing only the duplicate aggregate invocation.
  - tests/sdk/test_matrix_evidence.py:test_z80_headers_are_hashed_and_in_dirty_pathspec; relocated static/shared documentation consumers retain the full vendor tree and notice.
  - tests/mvs/test_mvs_qualification.py:test_identity_importer_links_configured_sanitizer covers NONE/ASan/THREAD; current conditional TSan runs all 15 applicable tests without exclusions.
  - tests/tools/test_check_runtime_storage.py rejects differing sources/options and sanitizer flags after the override; unchanged strict nm parsing still rejects every writable symbol in the same-source audit archive.

private_input_readiness: Initial size-only availability was insufficient to establish the public audio pin. A separately supplied compatible candidate is now staged with original bytes retained outside discovery, restrictive permissions, ignored/untracked checks and exactly one pair. No identity/path is published here, and no selected import or execution was performed.

remaining: Manager commits the reviewed terminal documentation and checks its exact revision. The resolved session stays at this path; no deletion or future archive authorization is added. Plan 27 remains incomplete 1/3, C45 and protected histories are unchanged. The next user-invoked command is `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`; it is not run here.

## Revision-bound closure — 2026-10-14

Repair commit `4c99656605781aea7eedec72502d495c3567d136` has clean runtime identity, 128 fetched source rows, 31-field/10-source inventory and exact C45/control evidence. Original strict postcommit G3 rejected the new authorized debug paths and added public BIOS metadata; that failure is retained and is not called a strict pass. Active Plans 25/27/28 now carry eight identical owning G3 commands with an exact commit/path/entire-added-text disposition ledger and freshly fetched hash-pinned immutable primary source. The exact owning Plan 27 command passes over 148 commits, 196 media digests, 49 media names and zero guest PCs. Forty-one positive/negative controls retain original provenance, deletion and binary predicates, reject changed ledger/source bytes, wrong commit/path/text/token, raw private roots and guest PCs. Independent contract review and final documentation revision gates are manager-owned.

Final TSan was 15/15 in 177.49 seconds. The earlier description of an uninstrumented zlib archive was incorrect: the archive was instrumented, while the test-only importer helper omitted THREAD compile/link flags. The repeated aggregate timeout was separately reproduced at the unchanged budget and repaired by removing only the duplicate required standalone workload. Initial failures remain evidence.

MemPalace is unavailable in this session; the append-only knowledge base is the durable fallback. Resolved-in-place retention follows the authorized terminal summary contract and avoids creating an archive deletion exception.
