# GSD Debug Knowledge Base

Resolved debug sessions. Used by `gsd-debugger` to surface known-pattern hypotheses at the start of new investigations.

---

## snapshot-inventory-mismatch — test children mutate the clean qualification snapshot during full-sdk-ctest
- **Date:** 2026-10-10
- **Error patterns:** snapshot-inventory-mismatch, materialized source inventory differs from archived member bytes, materialized source inventory changed after archive creation, generated-output-path-conflict, verify_snapshot, full-sdk-ctest, ym2610-installed-linkages, __pycache__, .pyc, python -I, PYTHONDONTWRITEBYTECODE, not a committed ancestor of the checked head, not committed at the checked head
- **Root cause(s):** run_script_entry ran `python -I -c`, and -I ignores PYTHONDONTWRITEBYTECODE, so the child wrote tools/__pycache__ into the snapshot; eight ReviewProvenanceTest cases read ROOT's Git history, which a snapshot does not have (no .git); run_script_entry ran the real snapshot verify_playable.py main(), whose OUTPUT.mkdir created empty build/playable-qualification dirs that the file-only inventory_tree missed, so the later overlay raised generated-output-path-conflict
- **Fix:** add -B to the entry child; add a skipUnless((ROOT / ".git").exists()) guard to the eight provenance tests; run_script_entry copies verify_playable.py and private_paths.py into a test-owned temporary root and runs that copy; refresh the rights inventory
- **Files changed:** tests/tools/test_verify_playable.py, docs/rights-inventory.md
- **Why not caught:** no gate existed for this class. Tool tests ran only inside the Git checkout, and verify_snapshot compares files only, not directories.
- **Recurrence guard:** tests/tools/test_verify_playable.py:test_entry_child_writes_nothing_into_the_source_tree; open follow-up to add a directory-set check to verify_snapshot. Pattern: the raise site of a shared reason token (create_snapshot vs verify_snapshot) can be misattributed, so check which lane the receipt last recorded.
---

## archive-recovery-deadlock — Capture prerequisite and halted receipt exclude recovery
- **Date:** 2026-10-14
- **Error patterns:** waiting for unavailable capture; no ready plans; halted recovery SUMMARY
- **Root causes:** capture required before its producing run; current halted completion record excluded the unfinished plan from discovery.
- **Fix:** preserve byte-identical halt history, record native blocked incomplete work (0/3), and supply fresh Pattern C context at strict required gates before C27.
- **Files changed:** active STATE/ROADMAP; 05-27 receipt/history/RESUME; readiness review and dated ledger/closeout dispositions; debug session/current focus.
- **Why not caught:** no gate connected the intended recovery command to native ready-plan output.
- **Recurrence guard:** 05-27-RESUME.md, independent readiness review and exact native ready_plans [05-27] proof. Unknown archive causes remain in the separate investigating session; a passing gate is not causal resolution.
---

## g3-private-root-recovery — Generic source suffix misclassified by diagnostic root heuristic
- **Date:** 2026-10-14
- **Error patterns:** G3 private-root; historical added Python source; generic temporary suffix
- **Root cause:** unstructured diagnostic punctuation canonicalization treats a reviewed generic source suffix as a path root.
- **Fix:** exact immutable commit/path/entire added-text binding dispositions only the proven suffix for the root predicate; original text remains every other rule input. Global redactor unchanged.
- **Files changed:** tools/g3_source.py; tests/tools/test_g3_source.py; docs/testing.md; rights inventory; all three 05-27 G3 copies and current recovery docs.
- **Why not caught:** no source-disposition oracle covered diagnostic heuristics applied to historical source.
- **Recurrence guard:** tests/tools/test_g3_source.py and actual private-input full G3; immutable ownership qualifications remain mandatory. Historical failed 05-27 receipt and unknown archive causes remain unchanged; no C27 or phase acceptance.
---

## phase05-z80-integration — Sound transfer ordering, media source and dependency closure
- **Date:** 2026-10-14
- **Error patterns:** Z80 post-instruction latch timing; disconnected BIOS selector; relocated source package compile failure; omitted header identity; sanitizer importer link
- **Root cause(s):** instruction-only sound catch-up; disconnected source selector plus absent normalized BIOS bytes; incomplete staging/header identity lists; missing fetched clock oracle; omitted test-helper THREAD flags.
- **Fix:** advance old sound state before bus callbacks; versioned explicit BIOS region and consistent source reset with safe legacy reads; complete source packaging/identity; immutable clock/reset evidence; strict compile-closure audit and configured helper sanitizer flags.
- **Files changed:** src/mvs/mvs_bus.c; src/instance.c; src/libretro/libretro_core.c; include/glueyneo/glueyneo.h; experiments/owned_cpu; tools/mvs; tools/sdk_evidence.py; tests/consumers/check_package.py; tests/mvs; tests/tools; active G3 plans and exact disposition ledger.
- **Why not caught:** long-delay handshake masked transfer order; latch-only tests did not inspect fetched source; manually maintained dependency lists omitted newly linked inputs; conditional sanitizer prerequisites were not qualified.
- **Recurrence guard:** check_sound_bus_boundary omission mutants; check_sound_clock_and_sources 5,151 partitions; reset/watchdog/isolation and exact legacy-prefix ASan checks; relocated static/shared consumers; header identity regression; strict storage compile-closure tests; final full Debug/ASan and applicable TSan gates. Resolved session retained in place; Plan 27 acceptance remains incomplete.
---

## phase05-input-response-false — Timeout entry falsely attributed to host input
- **Date:** 2026-10-15
- **Error patterns:** input_response observed, PLAYER_START timeout, host-edge ordering, false-positive response, CR-01
- **Root cause(s):** Host-edge-only observer ignored the source-documented title-timeout alternate entry; the native positive fixture also entered PLAYER_START without depending on input.
- **Fix:** Require a fresh BIOS-origin P1 BIOS_START_FLAG indication after ordered host coin/Start before the entry; invalidate clear/cart/stale-epoch candidates. Public field/log explicitly name the indication; selected input acceptance and game/credit acceptance are not inferred. Source fb5078a, rights800e49f.
- **Files changed:** include/glueyneo/glueyneo.h; src/instance.c; src/sdk_private.h; src/mvs/mvs_protocol.c; src/libretro/libretro_core.c; tools/mvs/mvs_qualify.c; tests/mvs/test_mvs.c; tests/mvs/test_mvs_qualification.py; docs/mvs-media.md; docs/rights-inventory.md; active05-14/15 interfaces and continuity/evidence.
- **Why not caught:** Board/import tests mirrored the observer assumption and lacked a timer-only negative; source fetch gates verify citation identity, not semantic sufficiency. Independent review identified the mismatch.
- **Recurrence guard:** tests/mvs/test_mvs.c:check_start_input timer-negative, check_start_flag_controls and callback timer-negative; tests/mvs/test_mvs_qualification.py:test_synthetic_handoff_reaches_attract_start_through_real_qualifier uses real positive and timeout paths. Removing the semantic flag conjunct fails the timer assertion; exact reapply passes. Final Debug34/34, ASan4/4, fixture cleanup2/2, source141 and exact committed G3/public/docs pass. Plan05-14/Phase05 remain incomplete, C47/50 retained and no selected run.
---
