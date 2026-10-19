# Owned CPU timing and exception oracle

## Exception-entry baseline correction — 2026-10-12

This section is the current contract for exception-entry clocks and supersedes
the 2026-10-09 section below. It is an intentional baseline change under
AGENTS.md, taken from a primary source, not a relaxed expectation.

The selected processor is the 16-bit-bus MC68000. The controlling table is
Motorola/NXP M68000 User's Manual Rev. 9.1 Section 8, Table 8-14 "Exception
Processing Execution Times" (printed p. 8-11,
[official PDF](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)):
RESET 40(6/0), interrupt 44(5/3) with the interrupt-acknowledge cycle assumed
to take 4 clocks, address error and bus error 50(4/7), and illegal
instruction, privilege violation, trace and TRAP 34(4/3). Section 7 / Table
7-15 (printed p. 7-11: 64, 72, 94, 62) is the 8-bit-bus (MC68008) table and
was the wrong attribution in the 2026-10-09 section. The owned CPU models
clocks only; the read/write bus-cycle counts in parentheses are not core
counters and no exception-entry bus-count assertion exists.

Implemented constants (`experiments/owned_cpu/cpu.c`): `RESET_EVENT_CYCLES` 40,
`EXCEPTION_IRQ_CYCLES` 44, `EXCEPTION_ADDRESS_ERROR_CYCLES` 50 and
`EXCEPTION_INSTRUCTION_CYCLES` 34. The no-charge candidate rejection still
charges nothing. The stopped-CPU idle path, the reset-request split
(requests 39, 40 and 41) and counter-overflow preflight use the same constants.

Every changed expectation equals its old value minus the Table 8-14 versus
Table 7-15 delta of the event the scenario contains, applied once per event:

| Event | Table 7-15 (old) | Table 8-14 (new) | Delta per event |
|---|---:|---:|---:|
| reset recovery | 64 | 40 | -24 |
| autovector interrupt entry | 72 | 44 | -28 |
| address / bus error | 94 | 50 | -44 |
| illegal instruction, privilege violation, TRAP | 62 | 34 | -28 |

Diagnostic derivations: the 12-instruction run is 40 reset + 132 instruction
clocks = 172 (was 196); cumulative boundaries are 40, 44, 52, 72, 76, 92, 100,
120, 124, 140, 148, 168, 172; reset-only requests 1, 39, 40 and 41 report
elapsed 40, 40, 40 and 44; the cold-start total is 76 (was 100). Diagnostic
output digests and `fixtures/diagnostic/manifest.json` were regenerated only
after the freshly built runner reported the hand-derived 172 tuple. Values
that do not include one of the four events (instruction clocks, frame-clock
positions in the MVS board tests, and the arbitrary seeded total-cycle counter
64 in `independent_counter_boundaries_do_not_block_other_event_kinds`, whose
derived total 68 is unchanged) were not touched, and no budget, allowlist or
golden changed. No MVS board expectation includes an interrupt-entry clock
total; the only board-test changes are the 15 reset-only budget runs (40 instead of 64).

History: the test commits carrying only these expectations failed on the
previous implementation before the CPU constants changed (RED), then the
constant commits made the same expectations pass (GREEN); see the plan 05-18
rows in [retired Phase05 validation](../../.planning/workstreams/first-playable-game/retired/2026-10-16-development-workflow/phase05/05-VALIDATION.md).

### Changed expectations

One row per changed source line in the three `test(05-18)` expectation
commits (reset recovery; exception entry; derived address-error total). "Events" is the number of
Table 8-14 events (reset recovery or exception entry) whose delta the change
equals; a derived total or request that follows one such event counts it once.

| # | File | Scope | Old -> New | Event (Table 8-14 row) | Events |
|--:|---|---|---|---|---:|
| 1 | `examples/diagnostic.c` | `main` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 2 | `examples/diagnostic.c` | `main` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 3 | `examples/diagnostic.c` | `main` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 4 | `examples/diagnostic.c` | `main` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 5 | `examples/diagnostic.c` | `main` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 6 | `tests/consumers/check_package.py` | `parse_diagnostic_record` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 7 | `tests/fuzz/sdk_mutation.c` | `execute_wrap_sign_regressions` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 8 | `tests/fuzz/sdk_mutation.c` | `execute_wrap_sign_regressions` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 9 | `tests/fuzz/sdk_mutation.c` | `execute_wrap_sign_regressions` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 10 | `tests/fuzz/sdk_mutation.c` | `execute_wrap_sign_regressions` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 11 | `tests/fuzz/sdk_mutation.c` | `start_media_instances` | `68u -> 44u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 12 | `tests/fuzz/sdk_mutation.c` | `start_media_instances` | `68u -> 44u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 13 | `tests/fuzz/sdk_mutation.c` | `start_media_instances` | `136 -> 88` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 2 |
| 14 | `tests/fuzz/sdk_mutation.c` | `run_media_input` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 15 | `tests/fuzz/sdk_mutation.c` | `run_media_input` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 16 | `tests/fuzz/sdk_mutation.c` | `run_media_input` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 17 | `tests/fuzz/sdk_mutation.c` | `run_media_input` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 18 | `tests/fuzz/sdk_mutation.c` | `run_media_input` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 19 | `tests/fuzz/sdk_mutation.c` | `run_media_input` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 20 | `tests/fuzz/sdk_mutation.c` | `audit_sequence_owners` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 21 | `tests/fuzz/sdk_mutation.c` | `audit_sequence_owners` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 22 | `tests/fuzz/sdk_mutation.c` | `audit_sequence_owners` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 23 | `tests/fuzz/sdk_mutation.c` | `audit_sequence_owners` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 24 | `tests/fuzz/sdk_mutation.c` | `audit_sequence_owners` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 25 | `tests/fuzz/sdk_mutation.c` | `audit_sequence_owners` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 26 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 27 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 28 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 29 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 30 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 31 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 32 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 33 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 34 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 35 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 36 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 37 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 38 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 39 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 40 | `tests/mvs/test_mvs.c` | `check_mvs_bus_fault_observation` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 41 | `tests/owned_cpu/test_cold.c` | `concurrently_create_run_and_destroy_two_fresh_instances` | `100u -> 76u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 42 | `tests/owned_cpu/test_diagnostic.c` | `assert_scenario` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 43 | `tests/owned_cpu/test_diagnostic.c` | `assert_scenario` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 44 | `tests/owned_cpu/test_semantics.c` | `reset_with_program` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 45 | `tests/owned_cpu/test_state.c` | `prepare_checkpoint` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 46 | `tests/owned_cpu/test_state.c` | `reentrant_capture_and_restore_reject_while_active` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 47 | `tests/owned_cpu/test_timing.c` | `run_reset_event` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 48 | `tests/owned_cpu/test_timing.c` | `reset_debt_is_consumed_once_and_nop_executes` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 49 | `tests/owned_cpu/test_timing.c` | `reset_debt_is_consumed_once_and_nop_executes` | `63u -> 39u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 50 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `65u -> 41u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 51 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 52 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `136u -> 112u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 53 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `140u -> 116u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 54 | `tests/owned_cpu/test_timing.c` | `stopped_cpu_idles_to_the_exact_request_without_bus_access` | `77u -> 53u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 55 | `tests/owned_cpu/test_timing.c` | `reset_request_boundaries_never_split_the_reset_event` | `63u -> 39u`, `64u -> 40u`, `65u -> 41u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 56 | `tests/owned_cpu/test_timing.c` | `reset_request_boundaries_never_split_the_reset_event` | `64u -> 40u`, `68u -> 44u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 57 | `tests/owned_cpu/test_timing.c` | `reset_request_boundaries_never_split_the_reset_event` | `reset_and_four_named_guest_instructions_total_one_hundred_cycles -> reset_and_four_named_guest_instructions_total_seventy_six_cycles` | identifier follows renamed value | 1 |
| 58 | `tests/owned_cpu/test_timing.c` | `reset_and_four_named_guest_instructions_total_one_hundred_cycles` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 59 | `tests/owned_cpu/test_timing.c` | `reset_and_four_named_guest_instructions_total_one_hundred_cycles` | `100u -> 76u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 60 | `tests/owned_cpu/test_timing.c` | `main` | `reset_and_four_named_guest_instructions_total_one_hundred_cycles -> reset_and_four_named_guest_instructions_total_seventy_six_cycles` | identifier follows renamed value | 1 |
| 61 | `tests/sdk/controls.py` | `CONTROL_CASES = {` | `196 -> 172`, `197 -> 173` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 62 | `tests/sdk/controls.py` | `ISOLATION_CONTROL_CASES = {` | `64 -> 40`, `65 -> 41` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 63 | `tests/sdk/controls.py` | `diagnostic_records` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 64 | `tests/sdk/test_evidence.py` | `valid_baseline_record` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 65 | `tests/sdk/test_sdk.c` | `original_guest_computes_named_results` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 66 | `tests/sdk/test_sdk.c` | `original_guest_computes_named_results` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 67 | `tests/sdk/test_sdk.c` | `original_guest_computes_named_results` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 68 | `tests/sdk/test_sdk.c` | `failed_replacement_and_reset_preserve_owned_media` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 69 | `tests/sdk/test_sdk.c` | `scenario_b_has_distinguishable_named_results` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 70 | `tests/sdk/test_sdk.c` | `scenario_b_has_distinguishable_named_results` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 71 | `tests/sdk/test_sdk.c` | `original_instruction_boundaries_match_manual_recipe` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 72 | `tests/sdk/test_sdk.c` | `original_instruction_boundaries_match_manual_recipe` | `64u -> 40u`, `68u -> 44u`, `76u -> 52u`, `96u -> 72u`, `100u -> 76u`, `116u -> 92u`, `124u -> 100u`, `144u -> 120u`, `148u -> 124u`, `164u -> 140u`, `172u -> 148u`, `192u -> 168u`, `196u -> 172u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 73 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `64u -> 40u`, `63u -> 39u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 74 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `63 -> 39` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 75 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `63 -> 39`, `63u -> 39u`, `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 76 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `64 -> 40` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 77 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `64 -> 40`, `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 78 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `65 -> 41` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 79 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `65 -> 41`, `65u -> 41u`, `68u -> 44u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 80 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 81 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `196 -> 172`, `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 82 | `tests/sdk/test_sdk.c` | `bounded_run_reports_actual_progress_and_preserves_invalid_requests` | `197 -> 173`, `197u -> 173u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 83 | `tests/sdk/test_sdk.c` | `stopped_guest_consumes_idle_budget_without_dispatches` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 84 | `tests/sdk/test_sdk.c` | `reset_debt_overflow_is_rejected_before_any_event_mutation` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 85 | `tests/sdk/test_sdk.c` | `reset_debt_overflow_is_rejected_before_any_event_mutation` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 86 | `tests/sdk/test_sdk.c` | `unsupported_instruction_exposes_only_bounded_fault_details` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 87 | `tests/sdk/test_sdk.c` | `unsupported_instruction_exposes_only_bounded_fault_details` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 88 | `tests/sdk/test_sdk.c` | `host_fault_is_sticky_until_reset_and_can_recover` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 89 | `tests/sdk/test_sdk.c` | `host_fault_is_sticky_until_reset_and_can_recover` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 90 | `tests/sdk/test_sdk.c` | `expected_result_integer_boundaries_match_original_encodings` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 91 | `tests/sdk/test_sdk.c` | `expected_result_integer_boundaries_match_original_encodings` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 92 | `tests/sdk/test_sdk.c` | `named_observations_and_bounded_functional_trace_match_fixture` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 93 | `tests/sdk/test_sdk.c` | `named_observations_and_bounded_functional_trace_match_fixture` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 94 | `tests/sdk/test_sdk.c` | `controlled_wrong_behavior_fails_its_exact_assertion` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 95 | `tests/sdk/test_sdk.c` | `controlled_wrong_behavior_fails_its_exact_assertion` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 96 | `tests/sdk/test_sdk.c` | `static const uint64_t sdk_boundary_requests[SDK_BOUNDARY_COUNT] = {` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 97 | `tests/sdk/test_sdk.c` | `static const uint64_t sdk_boundary_cycles[SDK_BOUNDARY_COUNT] = {` | `64u -> 40u`, `68u -> 44u`, `76u -> 52u`, `96u -> 72u`, `100u -> 76u`, `116u -> 92u`, `124u -> 100u`, `144u -> 120u`, `148u -> 124u`, `164u -> 140u`, `172u -> 148u`, `192u -> 168u`, `196u -> 172u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 98 | `tests/sdk/test_sdk.c` | `sdk_repeated_and_single_calls_match` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 99 | `tests/sdk/test_sdk.c` | `sdk_repeated_and_single_calls_match` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 100 | `tests/sdk/test_sdk.c` | `sdk_concurrent_owner_thread` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 101 | `tests/sdk/test_sdk.c` | `cold_concurrent_instances_create_fail_recover_and_teardown` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 102 | `tests/sdk/test_sdk.c` | `swapped_owner_control_fails_exact_owner_assertion` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 103 | `tests/sdk/test_sdk.c` | `altered_split_progress_control_fails_equal_boundary_assertion` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 104 | `tests/sdk/test_sdk.c` | `altered_split_progress_control_fails_equal_boundary_assertion` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 105 | `tests/sdk/test_sdk.c` | `unload_reload_and_repeated_reset_reproduce_results` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 106 | `tests/sdk/test_sdk.c` | `unload_reload_and_repeated_reset_reproduce_results` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 107 | `tests/sdk/test_sdk.c` | `successful_replacement_owns_source_and_reset_seed` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 108 | `tests/sdk/test_sdk.c` | `peer_start_at_first_instruction` | `64u -> 40u` | reset recovery request or charge (RESET 40(6/0), p. 8-11) | 1 |
| 109 | `tests/sdk/test_sdk.c` | `assert_named_result` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 110 | `tests/sdk/test_sdk.c` | `guest_fault_reset_and_invalid_requests_allow_recovery` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 111 | `tests/sdk/test_sdk.c` | `guest_fault_reset_and_invalid_requests_allow_recovery` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 112 | `tools/diagnostic/main.c` | `run_scenario` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 113 | `tools/diagnostic/main.c` | `run_scenario` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 114 | `tools/diagnostic/main.c` | `run_scenario` | `196u -> 172u` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 115 | `tools/diagnostic/main.c` | `run_scenario` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 116 | `tools/sdk_evidence.py` | `BASELINE_SCHEMA_VERSION = 1` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 117 | `tools/sdk_evidence.py` | `BASELINE_EXPECTED_OUTPUT = {` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 118 | `tools/sdk_evidence.py` | `BASELINE_EXPECTED_OUTPUT = {` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 119 | `tools/sdk_evidence.py` | `validate_baseline_record` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 120 | `tools/sdk_evidence.py` | `validate_baseline_record` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 121 | `tools/sdk_evidence.py` | `validate_manifest_document` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 122 | `tools/sdk_evidence.py` | `build_manifest` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 123 | `tools/sdk_evidence.py` | `build_manifest` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 124 | `tools/verify_sdk.py` | `suite_baseline` | `196 -> 172` | total or request derived from reset recovery (RESET 40(6/0), p. 8-11) | 1 |
| 125 | `tests/owned_cpu/negative_timing.py` | `main` | `94 -> 50` | address / bus error (94 -> 50) | 1 |
| 126 | `tests/owned_cpu/test_faults.c` | `stopped_cpu_wakes_on_a_level_seven_edge` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 127 | `tests/owned_cpu/test_semantics.c` | `move_word_data_register_to_postincrement_writes_and_increments` | `94 -> 50` | address / bus error (94 -> 50) | 1 |
| 128 | `tests/owned_cpu/test_semantics.c` | `move_word_data_register_to_postincrement_writes_and_increments` | `94u -> 50u` | address / bus error (94 -> 50) | 1 |
| 129 | `tests/owned_cpu/test_semantics.c` | `move_word_address_indirect_to_data_register_uses_8_cycles` | `94 -> 50` | address / bus error (94 -> 50) | 1 |
| 130 | `tests/owned_cpu/test_semantics.c` | `move_word_address_indirect_to_data_register_uses_8_cycles` | `94u -> 50u` | address / bus error (94 -> 50) | 1 |
| 131 | `tests/owned_cpu/test_semantics.c` | `move_word_data_register_to_address_indirect_uses_8_cycles` | `94 -> 50` | address / bus error (94 -> 50) | 1 |
| 132 | `tests/owned_cpu/test_semantics.c` | `move_word_data_register_to_address_indirect_uses_8_cycles` | `94u -> 50u` | address / bus error (94 -> 50) | 1 |
| 133 | `tests/owned_cpu/test_semantics.c` | `odd_reset_vectors_and_odd_store_are_explicit` | `94 -> 50` | address / bus error (94 -> 50) | 1 |
| 134 | `tests/owned_cpu/test_semantics.c` | `odd_reset_vectors_and_odd_store_are_explicit` | `94u -> 50u` | address / bus error (94 -> 50) | 1 |
| 135 | `tests/owned_cpu/test_state.c` | `prepare_checkpoint` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 136 | `tests/owned_cpu/test_state.c` | `continue_scenario` | `94u -> 50u`, `62u -> 34u` | address / bus error (94 -> 50) | 1 |
| 137 | `tests/owned_cpu/test_timing.c` | `trap_stacks_next_pc_then_addq_rte_resumes_stop` | `62u -> 34u` | illegal / privilege / TRAP (62 -> 34) | 1 |
| 138 | `tests/owned_cpu/test_timing.c` | `trap_stacks_next_pc_then_addq_rte_resumes_stop` | `62u -> 34u` | illegal / privilege / TRAP (62 -> 34) | 1 |
| 139 | `tests/owned_cpu/test_timing.c` | `illegal_eori_byte_reserved_ea_enters_vector_four` | `62u -> 34u` | illegal / privilege / TRAP (62 -> 34) | 1 |
| 140 | `tests/owned_cpu/test_timing.c` | `illegal_eori_byte_reserved_ea_enters_vector_four` | `61u -> 33u` | illegal / privilege / TRAP (1-clock request overshoot) (61 -> 33) | 1 |
| 141 | `tests/owned_cpu/test_timing.c` | `illegal_eori_byte_reserved_ea_enters_vector_four` | `62u -> 34u` | illegal / privilege / TRAP (62 -> 34) | 1 |
| 142 | `tests/owned_cpu/test_timing.c` | `illegal_eori_long_reserved_ea_enters_vector_four` | `62u -> 34u` | illegal / privilege / TRAP (62 -> 34) | 1 |
| 143 | `tests/owned_cpu/test_timing.c` | `illegal_eori_long_reserved_ea_enters_vector_four` | `61u -> 33u` | illegal / privilege / TRAP (1-clock request overshoot) (61 -> 33) | 1 |
| 144 | `tests/owned_cpu/test_timing.c` | `illegal_eori_long_reserved_ea_enters_vector_four` | `62u -> 34u` | illegal / privilege / TRAP (62 -> 34) | 1 |
| 145 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `73u -> 45u` | autovector interrupt entry (request = charge + 1) (73 -> 45) | 1 |
| 146 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 147 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 148 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `112u -> 84u` | autovector interrupt entry after reset (112 -> 84) | 1 |
| 149 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `116u -> 88u` | autovector interrupt entry after reset (116 -> 88) | 1 |
| 150 | `tests/owned_cpu/test_timing.c` | `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 151 | `tests/owned_cpu/test_timing.c` | `odd_word_source_stacks_manual_derived_address_error_frame` | `94u -> 50u` | address / bus error (94 -> 50) | 1 |
| 152 | `tests/owned_cpu/test_timing.c` | `odd_word_source_stacks_manual_derived_address_error_frame` | `94u -> 50u` | address / bus error (94 -> 50) | 1 |
| 153 | `tests/owned_cpu/test_timing.c` | `odd_long_destination_stacks_a_write_address_error` | `94u -> 50u` | address / bus error (94 -> 50) | 1 |
| 154 | `tests/owned_cpu/test_timing.c` | `odd_instruction_fetch_enters_group_zero_without_an_odd_bus_read` | `94u -> 50u` | address / bus error (94 -> 50) | 1 |
| 155 | `tests/owned_cpu/test_timing.c` | `irq3_stays_masked_until_move_to_sr_then_enters_as_its_own_event` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 156 | `tests/owned_cpu/test_timing.c` | `irq3_stays_masked_until_move_to_sr_then_enters_as_its_own_event` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 157 | `tests/owned_cpu/test_timing.c` | `irq7_edge_is_unmasked_and_held_level_waits_for_mask_change` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 158 | `tests/owned_cpu/test_timing.c` | `irq7_edge_is_unmasked_and_held_level_waits_for_mask_change` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 159 | `tests/owned_cpu/test_timing.c` | `irq7_edge_is_unmasked_and_held_level_waits_for_mask_change` | `72u -> 44u` | autovector interrupt entry (72 -> 44) | 1 |
| 160 | `tests/owned_cpu/test_timing.c` | `user_mode_privileged_instructions_raise_vector_eight` | `62u -> 34u` | illegal / privilege / TRAP (62 -> 34) | 1 |
| 161 | `tests/owned_cpu/test_semantics.c` | `odd_reset_vectors_and_odd_store_are_explicit` | `98u -> 54u` | address error after MOVEQ (98 -> 54) | 1 |

## MC68000 exception timing correction — 2026-10-09 (superseded 2026-10-12, see above)

Superseded: Table 7-15 is the 8-bit-bus table; the values in force are in
the section above. The text below is preserved as provenance only.


The selected processor is MC68000. The controlling source is the MC68000
column of the Motorola/NXP User's Manual Rev. 9.1 Table 7-15 (printed p. 7-11,
[official PDF](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf)):
reset 64, autovector IRQ 72, address/bus error 94, and illegal instruction,
privilege violation, and TRAP 62 clocks. Older table entries in this ledger
are superseded by those corrected expectations. Vector 4 is separately tested
for its short supervisor frame, pre-instruction PC, old SR, vector fetch, and
absence of operand writes; only the specifically classified reserved byte and
long EORI destination encodings are promoted to that exception path.

This ledger covers only the named `owned_cpu_timing` fixture. Expected
architectural state and frame contents come from the cited primary manuals;
the callback order below is an explicit functional-bus contract checked by the
original fixtures. Neither kind of evidence establishes per-pin timing or
Neo Geo board behavior.

## Finding 2026-10-12 — exception table selection (plan 05-11)

Re-reading the same Rev. 9.1 manual contradicts the attribution in the section
above. UM Section 7 is "8-Bit Instruction Execution Times" (MC68008 and the
MC68HC001/MC68EC000 in 8-bit mode); Table 7-15 (printed p. 7-11) is that
8-bit-bus table and has no MC68000 column. UM Section 8 covers the MC68000,
MC68HC000, MC68HC001 and MC68EC000 in 16-bit mode, and Table 8-14 (printed
p. 8-11) lists reset 40(6/0), interrupt 44(5/3) with the acknowledge assumed to
take 4 clocks, address/bus error 50(4/7), and illegal instruction, privilege
violation, TRAP and trace 34(4/3). Section 9 is the MC68010. The 16-bit
MC68000 values are therefore the later "Timing table" rows (reset 40, IRQ 44,
address error 50, TRAP/privilege 34), and the implemented charges (reset 64,
IRQ 72, address error 94, illegal/privilege/TRAP 62) are the 8-bit-bus numbers.

Status: resolved by plan 05-18 (2026-10-12). The CPU constants and every
dependent expectation moved together to the Table 8-14 values; see
"Exception-entry baseline correction — 2026-10-12" above. This paragraph
records the open state at plan 05-11 and is preserved as provenance. The
entries added by plan 05-11 use Section 8 only.

## Section 8 citation audit — 2026-10-12

Plan 05-19 re-read every owned-CPU instruction-timing citation against the
MC68000 tables of the *M68000 8-/16-/32-Bit Microprocessors User's Manual*,
Rev. 9.1, Section 8 (Tables 8-1 .. 8-14, printed pp. 8-2 .. 8-11; Section 8 is
the MC68000, MC68HC000, MC68HC001 and MC68EC000 in 16-bit mode). Section 9 is
the MC68010 and Section 7 the 8-bit bus, so neither applies. The old citations
below are recorded only here; `cpu.c`, `SUBSET.md` and `docs/mvs-media.md`
now name Section 8 tables and printed pages.

Printed pages (from the footer after each table): Tables 8-1 and 8-2 p. 8-2,
Table 8-3 p. 8-3, Table 8-4 p. 8-4, Table 8-5 p. 8-5, Tables 8-6 and 8-7
p. 8-6, Tables 8-8 and 8-9 p. 8-7, Table 8-10 p. 8-8, Table 8-11 p. 8-9,
Tables 8-12 and 8-13 p. 8-10, Table 8-14 p. 8-11.

Bus-count method: the implemented read/write counts are the callback tallies of
the counting `memory_bus` fixture in `test_semantics.c` (word reads =
delta of `memory.reads`, byte reads = `memory.byte_reads`, writes =
`memory.write_attempts`); the core has no bus-cycle counter. The core has no
prefetch queue (see "Timing table and accounting limits"), so a Section 8 read
that is a control-transfer target refill or a sequential refill of the next
instruction is not a callback, as in the plan 05-11 JSR (An) precedent (Section
8 16(2/2), fixture 1 word read and 2 writes). `not asserted` means no fixture
regression tallies that column for the site, so the site is judged on clocks
(and, where a column is stated, on that column) alone.

| # | Site | Old citation | New citation | Section 8 clocks (reads/writes) | Implemented clocks | Fixture bus tallies | Prefetch note | Outcome |
|---|---|---|---|---|---|---|---|---|
| 1 | JMP (An) | Table 9-16, p. 9-10 | Table 8-10, p. 8-8 | 8(2/0) | 8 | not asserted | target refill not a callback | agrees |
| 2 | DBcc cc false, count not expired (DBF) | Table 9-15, p. 9-10 | Table 8-9, p. 8-7 | 10(2/0) | 10 | reads 2 / writes 0 | none | agrees |
| 3 | DBcc cc false, counter expired (DBF) | Table 9-15, p. 9-10 (16, 3 reads) | Table 8-9, p. 8-7 | 14(3/0) | 14 (was 16) | reads 2 / writes 0 | third read is the sequential refill of the fall-through instruction, not a callback | corrected |
| 4 | Bcc byte, taken | Table 9-15, p. 9-10 | Table 8-9, p. 8-7 | 10(2/0) | 10 | reads 1 / writes 0 | second read is the target refill, not a callback | agrees |
| 5 | Bcc byte, not taken | Table 9-15, p. 9-10 (6, 1 read) | Table 8-9, p. 8-7 | 8(1/0) | 8 (was 6) | reads 1 / writes 0 | none | corrected |
| 6 | Bcc word, taken | Table 9-15, p. 9-10 | Table 8-9, p. 8-7 | 10(2/0) | 10 | reads 2 / writes 0 | none | agrees |
| 7 | Bcc word, not taken | Table 9-15, p. 9-10 (10, 2 reads) | Table 8-9, p. 8-7 | 12(2/0) | 12 (was 10) | reads 2 / writes 0 | none | corrected |
| 8 | MOVE.L #<data>,(An)+ | Table 9-4, p. 9-4 | Table 8-3, p. 8-3 | 20(3/2) | 20 | writes 2 | none (the old comment said 4 reads) | agrees |
| 9 | MOVE.L #<data>,(xxx).L | Table 9-4, p. 9-4 | Table 8-3, p. 8-3 | 28(5/2) | 28 | writes 2 | none | agrees |
| 10 | MOVE.L #<data>,(d16,An) | Table 9-4, p. 9-4 | Table 8-3, p. 8-3 | 24(4/2) | 24 | writes 2 | none | agrees |
| 11 | MOVE.L #<data>,Dn | Table 9-4, p. 9-4 | Table 8-3, p. 8-3 | 12(3/0) | 12 | writes 0 | none | agrees |
| 12 | MOVEA.L Dn,An | Table 9-2, p. 9-3 | Table 8-3, p. 8-3 | 4(1/0) | 4 | writes 0 | none | agrees |
| 13 | JSR (xxx).L | Table 9-16, p. 9-10 | Table 8-10, p. 8-8 | 20(3/2) | 20 | writes 2 | none | agrees |
| 14 | MOVE.B #<data>,(xxx).L | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 20(4/1) | 20 | writes 1 | none | agrees |
| 15 | LEA (d16,An),An | Table 9-16, p. 9-10 | Table 8-10, p. 8-8 | 8(2/0) | 8 | not asserted | none | agrees |
| 16 | MOVE.B Dn,(An) | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(1/1) | 8 | writes 1 | none | agrees |
| 17 | MOVE.B Dn,(xxx).L | Table 9-2, p. 9-3 (12) | Table 8-2, p. 8-2 | 16(3/1) | 16 (was 12) | reads 5 and writes 1 for the MOVEQ+ADDQ.L+MOVE.B program (S8 4(1/0)+8(1/0)+16(3/1)) | none | corrected |
| 18 | ADDQ.W #q,Dn | Table 9-8, p. 9-6 | Table 8-5, p. 8-5 | 4(1/0) | 4 | not asserted | none | agrees |
| 19 | ADDQ/SUBQ.B #q,(d16,An) | Tables 9-8 (p. 9-6) and 9-1 (p. 9-2), 8(1/2) plus 8(2/0) | Tables 8-5 (p. 8-5) 8(1/1) and 8-1 (p. 8-2) 8(2/0) | 16(3/1) | 16 | byte reads 1 / writes 1 | none (the old comment's 8(1/2) write count was wrong; the total agrees) | agrees |
| 20 | ADDQ.B #q,Dn | Table 9-8, p. 9-6 | Table 8-5, p. 8-5 | 4(1/0) | 4 | not asserted | none | agrees |
| 21 | MOVE.W Dn,(An)+ | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(1/1) | 8 | writes 1 | none | agrees |
| 22 | MOVE.W (An),Dn | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(2/0) | 8 | not asserted | none | agrees |
| 23 | MOVE.B (xxx).L,Dn | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 16(4/0) | 16 | byte reads 1 | none | agrees |
| 24 | MOVE.W Dn,(An) | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(1/1) | 8 | writes 1 | none | agrees |
| 25 | MOVE.W Dn,(d16,An) | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 12(2/1) | 12 | writes 1 | none | agrees |
| 26 | MOVE.W An,Dn | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 4(1/0) | 4 | not asserted | none | agrees |
| 27 | MOVE.W Dn,Dn | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 4(1/0) | 4 | writes 0 | none | agrees |
| 28 | MOVE.W #<data>,(d16,An) | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 16(3/1) | 16 | writes 1 | none | agrees |
| 29 | MOVE.W #<data>,Dn | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(2/0) | 8 | not asserted | none | agrees |
| 30 | MOVE.W #<data>,(xxx).L | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 20(4/1) | 20 | writes 1 | none | agrees |
| 31 | ADDQ.L #q,An | Table 9-8, p. 9-6 | Table 8-5, p. 8-5 | 8(1/0) | 8 | not asserted | none | agrees |
| 32 | CMP.W Dn,Dn | Table 9-6, p. 9-5 | Table 8-4, p. 8-4 | 4(1/0) | 4 | writes 0 | none | agrees |
| 33 | MOVEA.L (An)+,An (Section 8 site found during the audit) | Table 8-3, p. 8-4 (14, 3 reads) | Table 8-3, p. 8-3 | 12(3/0) | 12 (was 14) | reads 6 and writes 0 for the LEA (xxx).L 12(3/0) + MOVEA.L program | none | corrected |
| 34 | Illegal-instruction exception comment (EORI.B/L reserved encodings) | Table 7-15, p. 7-11 (62, 8-bit bus; Section 7, not 9) | Table 8-14, p. 8-11 | 34(4/3) | 34 (charged since plan 05-18) | covered by plan 05-18 exception tests | none | agrees |
| 35 | docs/mvs-media.md: MOVE.B Dn,(xxx).L and companions | Table 9-2, p. 9-3 (12 clocks) | Table 8-2, p. 8-2 (16) | 16(3/1) | 16 (was 12) | see the MOVE.B Dn,(xxx).L row | none | corrected |
| 36 | docs/mvs-media.md: MOVE.W Dn,Dn | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 4(1/0) | 4 | see the MOVE.W Dn,Dn row | none | agrees |
| 37 | docs/mvs-media.md: MOVE.B Dn,(An) | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(1/1) | 8 | see the MOVE.B Dn,(An) row | none | agrees |
| 38 | docs/mvs-media.md: MOVE.W Dn,(An)+ | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(1/1) | 8 | see the MOVE.W Dn,(An)+ row | none | agrees |
| 39 | docs/mvs-media.md: MOVE.W Dn,(An) | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(1/1) | 8 | see the MOVE.W Dn,(An) row | none | agrees |
| 40 | docs/mvs-media.md: DBF taken / expired | Table 9-15, p. 9-10 (10/16) | Table 8-9, p. 8-7 (10/14) | 10(2/0) / 14(3/0) | 10 / 14 (was 16) | see the DBcc rows | none | corrected |
| 41 | docs/mvs-media.md: MOVE.W (An),Dn | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 8(2/0) | 8 | see the MOVE.W (An),Dn row | none | agrees |
| 42 | docs/mvs-media.md: MOVE.W #<data>,(d16,An) / Dn,(d16,An) | Table 9-2, p. 9-3 | Table 8-2, p. 8-2 | 16(3/1) / 12(2/1) | 16 / 12 | see the (d16,An) rows | none | agrees |
| 43 | docs/mvs-media.md: MOVEA.L (An)+,An | Table 8-3, p. 8-4 (14 clocks) | Table 8-3, p. 8-3 (12) | 12(3/0) | 12 (was 14) | see the MOVEA.L (An)+,An row | none | corrected |

Outcome counts: 43 rows, of which 9 are `docs/mvs-media.md` mirror rows. The
34 `cpu.c` rows have 29 `agrees` and 5 `corrected`; each correction is
listed once under "Intentional baseline changes". The docs rows repeat the
three docs-visible corrections.

### Intentional baseline changes

Each correction has a `test(05-19)` commit that failed against the old
value, then the `fix(05-19)` commit. Section 8 is the cited reason for all
five; the old values were the MC68010 Section 9 numbers (or, for the last row,
a Section 8 misreading).

| Instruction | Old clocks | New clocks | Citation | Regression |
|---|---|---|---|---|
| Bcc byte, not taken | 6 | 8 | Table 8-9, p. 8-7: 8(1/0) | `bcc_byte_uses_taken_and_not_taken_timing` |
| Bcc word, not taken | 10 | 12 | Table 8-9, p. 8-7: 12(2/0) | `bcc_word_uses_condition_flags_and_exact_timing` |
| DBcc cc false, counter expired | 16 | 14 | Table 8-9, p. 8-7: 14(3/0) | `dbf_word_decrements_and_branches_or_expires_with_exact_timing` |
| MOVE.B Dn,(xxx).L | 12 | 16 | Table 8-2, p. 8-2: 16(3/1) | `move_byte_data_register_to_absolute_long_writes_one_byte`; MVS synthetic expectations in `tests/mvs/test_mvs.c` (20 for MOVEQ+MOVE.B, 36 for two stores, 24 for MOVEQ+MOVE.B+STOP) |
| MOVEA.L (An)+,An | 14 | 12 | Table 8-3, p. 8-3: 12(3/0) | `movea_long_postincrement_loads_address_register_in_12_cycles` |

The last row was not on the Section 9 citation list: the code cited Table 8-3
at p. 8-4 and charged 14, but Table 8-3 gives (An)+ to An 12(3/0) on p. 8-3.
It was found while re-reading Table 8-3 and is corrected under the same rule.

Taken-branch rows (Bcc taken 10, DBcc not expired 10) already equalled
Section 8 and did not change. No other `tests/mvs/test_mvs.c` expectation
changed: only derivations containing MOVE.B Dn,(xxx).L moved.

### Stack-bank regression record

`write_address_register()` keeps the banked pointer of the active mode equal
to A7 after every A-register write. The table-driven regression
`address_register_writes_keep_the_active_stack_bank_consistent` runs each
admitted A-register writer with A7 and with A3 as the written register, in
supervisor and user mode, and checks the active and inactive banks, then
restores the captured state into a fresh owner. JSR, BSR and RTS use the active
(user or supervisor) stack; exception frames run after SR.S is set and still
push on the supervisor stack.

## Primary references

- Motorola, *M68000 8-/16-/32-Bit Microprocessors User's Manual*, MC68000UM,
  Rev. 9.1 (NXP-hosted copy, 2006-01-25). [Official PDF](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf).
  Section 6.2.4 / Fig. 6-5 describes the ordinary SR16/PC32 frame; §6.3.2
  describes interrupt masking and level 7; §6.3.9.1 and §6.3.10 / Fig. 6-7
  describe odd-address exceptions and the extended frame. Section 6.3.1
  distinguishes the RESET instruction's external signal from reset recovery.
- Motorola, *M68000 Family Programmer's Reference Manual*, M68000PRM
  (NXP-hosted copy of the 1992 manual). [Official PDF](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf).
  Instruction entries and opcode tables define the exact encodings for NOP,
  RESET, RTE, STOP, MOVE, TRAP, ILLEGAL and MOVE to SR.

The User's Manual is the behavior and timing source for MC68000 exception
frames and clock totals. The PRM is the encoding and operation source. Existing
emulator outputs and the historic adapter timing tests are comparison oracles
only. No original silicon capture is available. The implementation's choice to
use the faulting instruction PC in its address-error fixture is local and
deterministic; the manual calls that saved PC unpredictable, so it is not a
restart guarantee.

For the bounded guest arithmetic path added in Plan 04-01, PRM §4-4 defines
`ADD <ea>,Dn` operation, encoding fields, and X/N/Z/V/C behavior; its opmode
table assigns word Dn-to-Dn to opmode `001`. The selected subset now admits that
word-sized, data-register-direct form across all source/destination register
pairs, while byte/long sizes and other effective-address forms remain
unsupported. UM Rev. 9.1 Table 8-4 gives 4 clocks for register-direct ADD.W.
The separate `MOVE.W D1,(abs.L)` fixture remains limited to its tested form.

## Current private continuation profile — Plan 01-24

The current `owned-p01-c14-continuation-2` profile adds two guest-reachable
ready boundaries to the historical 13/78 profile. Each restored instance has
separately cloned guest memory and fresh bus/allocator ownership; its source
instance is destroyed and overwritten. For six subsequent run calls, tests
compare run results, whole-event cycle/overshoot values, CPU fields, guest
memory and ordered callback traces against an uninterrupted baseline. These are
project continuation expectations, not independent silicon restart oracles.

| Boundary and following event | Expected result and frame | Functional callback sequence and clocks |
|---|---|---|
| `RTE_odd_PC`: restored PC `$101`; odd instruction fetch selects vector 3 | Result reason `OWNED_CPU_BUDGET`, PC `$180`, requested 1 / elapsed 50 / overshoot 49, zero completed instructions. Increasing-address frame at `$2ff2`: SSW `$0016`, fault address `$00000101`, IR `$0000`, SR `$2700`, saved PC `$00000101`. The local saved-PC value is not a hardware restart claim. | Seven frame writes at `$2ffc,$2ffe,$2ffa,$2ff8,$2ff4,$2ff6,$2ff2` in that callback order; vector high/low reads at `$000c,$000e`. No odd-address bus callback. Address-error event 50 clocks. |
| `SR_switch_odd_USP`: restored user SR `$0000`, USP/A7 `$2801`, SSP `$3000`, PC `$104`; next instruction is privileged MOVE-to-SR and selects vector 8 | Result reason `OWNED_CPU_BUDGET`, PC `$180`, requested 1 / elapsed 34 / overshoot 33, one completed privileged dispatch. Short frame at `$2ffa`: old SR `$0000`, saved PC `$00000104`; odd USP remains preserved. | Opcode/immediate reads at `$0104,$0106`; frame writes PC high/low then SR at `$2ffc,$2ffe,$2ffa`; vector reads at `$0020,$0022`. Privilege event 34 clocks using the even supervisor stack. This tested path does not raise an address error or host fault from the inactive odd USP. |

The test requires the uninterrupted and restored owners to match across each
whole event and the six-call continuation sequence. For `RTE_odd_PC`, exact
frame values and callback addresses are asserted directly. For
`SR_switch_odd_USP`, exact vector/frame state and event duration are asserted,
while callback order is compared between the two owners; it is not a separate
silicon trace oracle. The normal hardware uncertainty for saved fault PCs still
applies, and P01-C-13 retains original-silicon saved PC as unknown.

The validator's removed alignment-only rejection admits values reachable by
guest execution. Invalid size/version/core hash/field mask, unknown bits,
invalid booleans and IRQ range, active stack mismatch, inconsistent counter
invariants and null inputs remain negative cases that must reject atomically
without destination bus calls. The record remains private, fixed-size and
same-build only; callers clone memory and restore retains destination bindings.

Historical profile `owned-p01-c14-1` remains 13 checkpoints / 78 calls; older
receipts without a named profile retain their original interpretation. The
current profile is 15 / 90 and does not mutate those historical counts.

## Timing table and accounting limits

| Fixture operation | Expected clocks | Primary source |
|---|---:|---|
| `TST.W (xxx).L` | 16 (4 word reads: opcode, two address words, operand; 0 writes) | UM Rev. 9.1 Table 8-6, printed p. 8-6: TST memory 4(1/0), plus Table 8-1, printed p. 8-2: absolute-long word EA 12(3/0); PRM section 4 TST pp. 4-192 to 4-193 defines N/Z from the word, V/C cleared and X preserved. UM §6.3.10 p. 6-19 requires vector 3 for an odd word operand. Regressions `tst_word_absolute_long_reads_and_sets_flags_in_16_cycles`, `tst_word_absolute_long_odd_address_takes_vector_three_before_read`; `tst_neighbors_stay_unsupported` keeps long size and absolute-short mode closed. Sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.W (d16,An),(d16,An)` | 20 (4 word reads: opcode, source and destination displacements, source operand; 1 word write) | UM Rev. 9.1 Table 8-2, printed p. 8-2: displacement source to displacement destination is 20(4/1); PRM section 4 MOVE pp. 4-116 to 4-118 sets N/Z from the word, clears V/C and preserves X. UM §6.3.10 p. 6-19 specifies vector 3 for odd word accesses; regressions `move_word_displacement_to_displacement_covers_all_register_pairs_in_20_cycles`, `move_word_displacement_to_displacement_alignment_errors_preserve_bus_order`, and `move_word_displacement_to_displacement_neighbors_stay_unsupported` exercise transfer, fault ordering, and unsupported byte size. Sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.W (d8,An,Xn),(d16,An)` | 22 (4 word reads: opcode, source brief extension, destination displacement and source operand; 1 word write) | UM Rev. 9.1 Table 8-2, printed p. 8-2: indexed source to displacement destination is 22(4/1). PRM §2.2.7 p. 2-9 defines base + signed d8 + word/long index, §2.4 p. 2-21 the MC68000 brief extension (bits 10–8 reserved), and section 4 MOVE pp. 4-116 to 4-118 the word flags: N/Z from the result, V/C clear and X preserved. UM §6.3.10 p. 6-19 specifies vector 3 for odd word accesses. Regressions `move_word_indexed_to_displacement_covers_all_base_and_index_variants_in_22_cycles`, `move_word_indexed_to_displacement_distinguishes_word_and_long_indexes`, `move_word_indexed_to_displacement_alignment_errors_preserve_bus_order`, and `move_word_indexed_to_displacement_rejects_nonbrief_extensions` check transfers, signed/scoped index forms, ordered exceptions, and reserved bits; `move_word_indexed_to_displacement_neighbors_stay_unsupported` keeps adjacent sizes/modes closed. Sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.L (An),(An)` | 20 (3 word reads: opcode and two source words; 2 word writes) | UM Rev. 9.1 Table 8-3, printed p. 8-3: `(An)` to `(An)` long is 20(3/2); PRM section 4 MOVE, pp. 4-116 to 4-118, sets N/Z from the long value, clears V/C and preserves X. `move_long_address_indirect_to_address_indirect_covers_all_register_pairs_in_20_cycles` checks all A0–A7 source/destination pairs and ordered transfers; `move_long_address_indirect_alignment_errors_order_source_reads` checks source and destination address-error boundaries; `move_long_address_indirect_to_address_indirect_neighbors_stay_unsupported` keeps other sizes and update modes closed. Sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| reset recovery event | 40 | UM Table 8-14, printed p. 8-11 |
| NOP | 4 | UM Table 8-12, printed p. 8-10 |
| RESET instruction | 132 | UM Table 8-12, printed p. 8-10 |
| RTE | 20 | UM Table 8-12, printed p. 8-10 |
| STOP | 4 | UM Table 8-12, printed p. 8-10 |
| MOVE.W absolute-long to Dn | 16 | UM Table 8-2, absolute-long source / data-register destination |
| `ADD.W Dm,Dn` (register direct) | 4 | UM Table 8-4, register-direct `ADD/ADDA`, word; PRM ADD pp. 4-4 to 4-6; all-pairs regression `add_word_data_register_to_data_register_adds_all_pairs_in_4_cycles` |
| Exact `MOVE.W D1,(abs.L)` | 16 | UM Table 8-2, data-register source / absolute-long destination |
| TRAP, privilege exception | 34 | UM Table 8-14, printed p. 8-11 |
| Exact `0x4afc` candidate rejection | 0 | P01-C-14 owner-defined capability boundary, not hardware timing |
| autovector IRQ | 44 | UM Table 8-14, printed p. 8-11 |
| address error | 50 | UM Table 8-14, printed p. 8-11 |
| MOVE.W immediate to SR | 12 | UM Table 8-12, printed p. 8-10 |
| `MOVE.L An,(d16,An)` (plan 05-11, guest-observed) | 16 (2 reads, 2 writes) | UM Table 8-3 (Move Long), printed p. 8-3: An source, (d16,An) destination; operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118 |
| `MOVE.L (d8,An,Xn),(d8,An,Xn)` (plan 05-02 task 2, guest-observed) | 32 (5 word reads: opcode, source/destination brief extensions, source longword; 2 word writes) | UM Rev. 9.1 Table 8-3, printed p. 8-3: indexed source to indexed destination is 32(5/2); PRM §2.2.7 defines signed d8 and sign-extended word/full long index, while §2.4 p. 2-21 defines the MC68000 brief extension; MOVE copies the longword, sets N/Z, clears V/C and preserves X (PRM section 4 MOVE, pp. 4-116 to 4-118). Source odd address enters vector 3 before data read; destination odd address enters vector 3 after both source words and before writes. Regression `move_long_indexed_to_indexed_reads_source_then_writes_destination_in_32_cycles`, alignment controls `move_long_indexed_to_indexed_source_and_destination_alignment_errors`, neighbor control `move_long_indexed_to_indexed_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.L (An)+,(d8,An,Xn)` (plan 05-02 task 2, guest-observed) | 26 (4 word reads: opcode, destination brief extension, source longword; 2 word writes) | UM Rev. 9.1 Table 8-3, printed p. 8-3: (An)+ source to indexed destination is 26(4/2); PRM §2.2.4 p. 2-6 defines the four-byte source postincrement and §2.2.7/§2.4 the MC68000 brief indexed form; the source register advances after its longword read before the destination EA is used, including when it aliases the destination base/index (PRM section 4 MOVE, pp. 4-116 to 4-118). Source odd address enters vector 3 without operand read/update; destination odd address enters after source read/update and before writes. Regressions `move_long_postincrement_to_indexed_covers_registers_and_index_sizes`, `move_long_postincrement_to_indexed_alignment_errors_order_source_effects`, `move_long_postincrement_to_indexed_uses_updated_alias_registers`, `move_long_postincrement_to_indexed_rejects_full_extension_without_access`, and neighbor control `move_long_postincrement_to_indexed_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CMPI.W #imm,(d8,An,Xn)` (plan 05-02 task 2, guest-observed) | 18 (4 word reads: opcode, immediate, brief extension, operand; 0 writes) | UM Rev. 9.1 Table 8-5, printed p. 8-5: CMPI word to memory 8(2/0)+, plus Table 8-1, printed p. 8-2: indexed word EA 10(2/0), totaling 18(4/0); the no-prefetch core reads opcode, immediate, brief index extension and operand. PRM §2.2.7 p. 2-9 defines the signed d8 and word/long index; §2.4 p. 2-21 defines the MC68000 brief format. Destination word minus immediate sets N/Z/V/C and preserves X without writing memory (PRM section 4 CMPI, pp. 4-79 to 4-80); odd effective addresses take vector 3 before operand read. Regressions `cmpi_word_immediate_to_indexed_memory_compares_register_and_index_variants`, `cmpi_word_immediate_to_indexed_memory_odd_address_takes_vector_three_before_operand_read`, and `cmpi_word_indexed_rejects_scaled_or_full_extension_without_operand_read`; neighbor controls are in `cmpi_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CMPI.B #imm,(d8,An,Xn)` (plan 05-02 task 2, guest-observed) | 18 (3 word fetches for opcode, immediate, and brief extension; one byte operand read; 0 writes) | UM Rev. 9.1 Table 8-5, printed p. 8-5: CMPI byte to memory 8(2/0)+, plus Table 8-1, printed p. 8-2: indexed byte EA 10(2/0), totaling 18(4/0). The no-prefetch core records three word fetches and one odd-capable byte data read. PRM §2.2.7 p. 2-9 defines the signed d8 plus word/long index; §2.4 p. 2-21 defines the MC68000 brief extension; section 4 CMPI pp. 4-79 to 4-80 specifies operand-minus-immediate flags and unchanged destination. Regressions `cmpi_byte_immediate_to_indexed_memory_compares_register_and_index_variants`, `cmpi_byte_indexed_rejects_scaled_and_unobserved_neighbors`, and `cmpi_byte_indexed_rejects_scaled_and_full_extensions_without_operand_read`; ancestry is the Motorola manuals hosted by NXP, not a differential ROM: [PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf), [User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `TST.B (d16,An)` (plan 05-02 task 2, guest-observed) | 12 (2 word reads for opcode and displacement, then 1 byte read; 0 writes) | UM Rev. 9.1 Table 8-6, printed p. 8-6: TST byte memory 4(1/0), plus Table 8-1, printed p. 8-2: byte (d16,An) EA 8(2/0), totaling 12(3/0); the no-prefetch core has two word fetches and one byte operand read. PRM section 4 TST, pp. 4-192 to 4-193: N/Z from the byte, V/C clear and X unchanged. Byte access is legal at odd addresses; regression `tst_byte_displacement_reads_all_address_registers_and_allows_odd_addresses`, neighbor controls `tst_word_displacement_neighbors_stay_unsupported` and `tst_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CLR.B (d16,An)` (plan 05-11, guest-observed) | 16 (3 reads including the pre-clear destination read, 1 write) | UM Table 8-6 (Single Operand), printed p. 8-6: CLR byte memory 8(1/1), plus Table 8-1, printed p. 8-2: (d16,An) byte 8(2/0); operation, condition codes and the read-before-clear note from PRM section 4 CLR, pp. 4-73 to 4-74 |
| `TST.B (xxx).W` (plan 05-02, guest-observed) | 12 (2 word reads for opcode and address extension; 1 byte operand read; 0 writes) | UM Table 8-6 (Single Operand), printed p. 8-6: TST byte memory 4(1/0), plus Table 8-1, printed p. 8-2: (xxx).W byte 8(2/0); operation and condition codes from PRM section 4 TST, pp. 4-192 to 4-193; regression `tst_byte_absolute_short_reads_and_sets_flags_in_12_cycles` |
| `TST.W (d16,An)` (plan 05-02, guest-observed) | 12 (3 word reads: opcode, displacement extension, operand; 0 writes) | UM Rev. 9.1 Table 8-6 (Single Operand), printed p. 8-6: TST word memory 4(1/0), plus Table 8-1, printed p. 8-2: (d16,An) word 8(2/0); operation and condition codes from PRM section 4 TST, pp. 4-192 to 4-193; odd effective addresses take vector 3 before operand access; regressions `tst_word_displacement_addressing_covers_all_address_registers`, `tst_word_displacement_odd_address_takes_vector_three_without_operand_read`, and `tst_word_displacement_neighbors_stay_unsupported` |
| `TST.B (An)` (plan 05-02 task 2, guest-observed) | 8 (1 opcode-word read, 1 byte operand read; 0 writes) | UM Rev. 9.1 Table 8-6, printed p. 8-6: TST byte memory 4(1/0), plus Table 8-1, printed p. 8-2: byte `(An)` EA 4(1/0), totaling 8(2/0). PRM section 4 TST, pp. 4-192 to 4-193: N/Z from byte, V/C clear and X preserved; address-indirect byte access permits odd addresses. Regression `tst_byte_address_indirect_reads_all_bases_and_allows_odd_addresses`; `tst_word_address_indirect_neighbors_stay_unsupported` retains TST.L and other unlisted mode controls; primary sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User’s Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `TST.W (An)` (plan 05-02 task 2, guest-demanded) | 8 (2 word reads: opcode and operand; 0 writes) | UM Rev. 9.1 Table 8-6, printed p. 8-6: TST word memory 4(1/0), plus Table 8-1, printed p. 8-2: address-indirect EA 4(1/0), totaling 8 clocks; PRM section 4 TST, pp. 4-192 to 4-193, requires N/Z from the operand, V/C cleared and X preserved. UM §6.3.10 requires an odd word operand access to take address error before the operand transfer. Regressions `tst_word_address_indirect_register_variants_use_8_cycles`, `tst_word_address_indirect_odd_address_takes_vector_three_before_read`, and `tst_word_address_indirect_neighbors_stay_unsupported`; sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 Users Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `JMP (d16,PC)` (plan 05-02 task 2, guest-demanded) | 10 (2 word reads: opcode and displacement; 0 writes) | UM Rev. 9.1 Table 8-10, printed p. 8-8: JMP `(d16,PC)` is 10(2/0); PRM §2.2.11 p. 2-13 adds the signed displacement to the extension-word address, and §4 JMP p. 4-108 sets the destination address into PC without changing condition codes. This no-prefetch core performs only the opcode and extension reads and does not fetch the jump target. Regression `jmp_pc_displacement_uses_extension_word_base_and_10_cycles` covers positive and negative displacements, flags/registers, bus counts, and unsupported JMP neighbors; source ancestry is the Motorola manuals hosted by NXP: [PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf), [User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `JMP (xxx).W` (plan 05-02 task 2, guest-demanded) | 10 (2 word reads: opcode and address extension; 0 writes) | UM Rev. 9.1 Table 8-10, printed p. 8-8: absolute-short JMP is 10(2/0); PRM §2.2.10 sign-extends the 16-bit address to the logical address, and §4 JMP p. 4-108 changes PC without changing condition codes. The no-prefetch core reads only opcode and extension, with no target fetch. Regression `jmp_absolute_short_sign_extends_target_in_10_cycles` checks negative-address sign extension, flags/registers, bus count/order, and no writes; `jmp_pc_displacement_uses_extension_word_base_and_10_cycles` retains address-register displacement and PC-indexed neighbors as unsupported. Sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `BRA.W` (plan 05-02 task 2, guest-demanded) | 10 (2 word reads: opcode and displacement; 0 writes) | UM Rev. 9.1 Table 8-9, printed p. 8-7: BRA word taken is 10(2/0); PRM §4 BRA pp. 4-55 to 4-56 adds the signed word displacement to the opcode+2 PC and leaves condition codes unaffected. The no-prefetch core reads opcode and extension only and does not fetch the target. Regression `bra_word_uses_signed_extension_and_10_cycles` covers both displacement signs, flags/registers and read/write totals; `bra_unobserved_neighbors_stay_unsupported_without_side_effects` retains the unsupported BSR byte controls. Sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `SWAP Dn` (plan 05-02 task 2, guest-demanded) | 4 (1 word read: opcode; 0 writes) | PRM §4 SWAP, pp. 4-185 to 4-186, exchanges Dn[31:16] and Dn[15:0], sets N/Z from the 32-bit result, clears V/C and preserves X; UM Rev. 9.1 Table 8-12, printed p. 8-10, gives 4(1/0). Regression `swap_data_registers_exchanges_words_and_sets_long_flags` checks every data register, zero/sign results, all condition-code classes, opcode-only read count and no writes. `PEA (An)` remains a rejected mode control. Source ancestry is the Motorola manuals hosted by NXP: [PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf), [User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `TST.W (d8,An,Xn)` (plan 05-02, guest-observed) | 14 (3 word reads: opcode, brief-index extension, operand; 0 writes) | UM Rev. 9.1 Table 8-6 (Single Operand), printed p. 8-6: TST word memory 4(1/0), plus Table 8-1, printed p. 8-2: indexed word EA 10(2/0), totaling 14(3/0); PRM §2.2.7 defines signed d8 plus word/long index and §4 TST pp. 4-192 to 4-193 defines flags; UM Rev. 9.1 address-error description §6.3.10 requires an odd word operand to abort before the operand access. Regressions `tst_word_address_index_covers_registers_and_index_sizes`, `tst_word_address_index_odd_effective_address_takes_vector_three_before_read`, and `tst_word_address_index_neighbors_stay_unsupported`; oracle ancestry is the NXP-hosted Motorola MC68000 User's Manual Ninth Edition and M68000 Family Programmer's Reference Manual, not a differential ROM |
| `MOVE.W (d8,An,Xn),Dn` (plan 05-02, guest-observed) | 14 (3 word reads: opcode, brief extension, operand; 0 writes) | UM Rev. 9.1 Table 8-2, printed p. 8-2: indexed source to Dn 14(3/0); PRM §2.2.7 p. 2-9 defines An + signed d8 + word/long index, and §2.4 p. 2-21 identifies the MC68000 brief format; PRM section 4 MOVE pp. 4-116 to 4-118 defines low-word destination, N/Z/V/C and X behavior; odd addresses take vector 3 before operand read; regressions `move_word_address_index_to_data_register_covers_registers_and_index_sizes`, `move_word_address_index_aliases_base_register_without_scaling`, `move_word_address_index_odd_address_takes_vector_three_before_operand_read`, and `move_word_address_index_neighbors_stay_unsupported` |
| `MOVE.B (d8,An,Xn),Dn` (plan 05-02 task 2, guest-observed) | 14 (2 word reads: opcode and brief extension; 1 byte operand read; 0 writes) | UM Rev. 9.1 Table 8-2, printed p. 8-2: indexed source to Dn 14(3/0). PRM §2.2.7 p. 2-9 defines An + signed d8 + word/long index; §2.4 p. 2-21 defines the MC68000 brief extension; MOVE pp. 4-116 to 4-118 preserves Dn's upper 24 bits, sets N/Z from the byte, clears V/C and preserves X. Byte operands allow odd addresses. Regressions `move_byte_address_index_to_data_register_loads_in_14_cycles`, `move_byte_address_index_rejects_nonbrief_extensions`, and `move_byte_address_index_neighbors_stay_unsupported` cover all base/data/index choices, index sizes, flags, odd-byte reads and closed neighbors; sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.B (d8,PC,Xn),Dn` (existing guest-observed form) | 14 (2 word reads: opcode and brief extension; 1 byte operand read; 0 writes) | UM Rev. 9.1 Table 8-2, printed p. 8-2: PC-indexed source to Dn is 14(3/0). PRM §2.2.12 p. 2-14 uses the extension-word address as PC and adds signed d8 plus word/long index; §2.4 p. 2-21 defines the brief format. MOVE pp. 4-116 to 4-118 preserves Dn's upper 24 bits, sets N/Z, clears V/C and preserves X; odd byte addresses are valid. Regressions `move_byte_pc_indexed_to_data_register_loads_in_14_cycles` and `move_byte_pc_indexed_neighbors_stay_unsupported` cover destination/index choices and reject other sizes and extension formats; sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CMP.W (d8,An,Xn),Dn` (plan 05-02, guest-observed) | 14 (3 word reads: opcode, brief extension, operand; 0 writes) | UM Rev. 9.1 Table 8-4, printed p. 8-4: CMP word op<ea>,Dn 4(1/0), plus Table 8-1 indexed word source 10(2/0); PRM §2.2.7 p. 2-9 defines An + signed d8 + word/long index; CMP subtract flags N/Z/V/C while preserving X and both registers (section 4 CMP, pp. 4-75 to 4-76); odd addresses take vector 3 before operand read; regressions `cmp_word_address_index_to_data_register_covers_registers_and_index_sizes`, `cmp_word_address_index_aliases_base_register_without_scaling`, `cmp_word_address_index_odd_address_takes_vector_three_before_operand_read`, and `cmp_word_address_index_neighbors_stay_unsupported`; sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CMP.B (d16,An),Dn` (plan 05-02 task 2, guest-observed) | 12 (2 word fetches for opcode and displacement, one byte operand read; 0 writes) | UM Rev. 9.1 Table 8-4, printed p. 8-4: CMP byte op<ea>,Dn 4(1/0)+; Table 8-1, printed p. 8-2: byte (d16,An) 8(2/0), totaling 12(3/0). The no-prefetch core records two word fetches and an odd-capable byte data read. PRM section 4 CMP, pp. 4-75 to 4-76 defines destination-minus-source flags and unchanged operands. Regressions `cmp_byte_displacement_to_data_register_compares_all_register_pairs` and `cmp_byte_displacement_neighbors_stay_unsupported`; source ancestry is Motorola manuals hosted by NXP, not a differential ROM: [PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf), [User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CLR.W (d8,An,Xn)` (plan 05-02, guest-observed) | 18 (3 word reads: opcode, brief extension, operand; 1 word write) | UM Rev. 9.1 Table 8-6, printed p. 8-6: CLR word memory 8(1/1), plus Table 8-1 indexed word EA 10(2/0); PRM §2.2.7 p. 2-9 defines An + signed d8 + word/long index; CLR clears N/V/C, sets Z, preserves X, and reads the location before clearing on MC68000 (section 4 CLR, pp. 4-73 to 4-74); odd addresses take vector 3 before operand access; regressions `clr_word_address_index_reads_then_clears_for_register_and_index_sizes`, `clr_word_address_index_aliases_base_register_without_scaling`, `clr_word_address_index_odd_effective_address_takes_vector_three_before_operand_access`, and `clr_word_address_index_neighbors_stay_unsupported`; sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CLR.L (An)+` (plan 05-02, guest-observed) | 20 (3 word reads: opcode and two operand words; 2 word writes) | UM Rev. 9.1 Table 8-6, printed p. 8-6: CLR long memory 12(1/2), plus Table 8-1 long `(An)+` EA 8(2/0); PRM §2.2.4 p. 2-6 defines postincrement by operand size and section 4 CLR pp. 4-73 to 4-74 specifies N/V/C clear, Z set, X unaffected, and read-before-clear on MC68000; odd addresses take vector 3 before operand access; regressions `clr_long_postincrement_reads_both_words_then_clears_for_all_address_registers`, `clr_long_postincrement_odd_address_takes_vector_three_without_operand_access`, and `clr_long_postincrement_neighbors_stay_unsupported`; sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `SUBQ.W #1..8,Dn` (plan 05-02, guest-observed) | 4 (1 word read: opcode; 0 operand reads or writes) | UM Rev. 9.1 Table 8-5, printed p. 8-5: register-direct SUBQ word 4(1/0); operation, low-word result, and X/N/Z/V/C from PRM section 4 SUBQ, pp. 4-181 to 4-182; regressions `subq_word_data_register_updates_all_registers_and_flags` and `subq_word_data_register_neighbors_stay_unsupported` |
| `TST.B (xxx).L` (plan 05-11, guest-observed) | 16 (4 reads: opcode, two address words, operand byte; 0 writes) | UM Table 8-6 (Single Operand), printed p. 8-6: TST byte memory 4(1/0), plus Table 8-1, printed p. 8-2: (xxx).L byte 12(3/0); operation and condition codes from PRM section 4 TST, pp. 4-192 to 4-193 |
| `ADDQ.B #n,(xxx).L` (plan 05-11, guest-observed) | 20 (4 reads: opcode, two address words, operand byte; 1 write) | UM Table 8-5 (Immediate), printed p. 8-5: ADDQ byte memory 8(1/1), plus Table 8-1, printed p. 8-2: (xxx).L byte 12(3/0); operation and condition codes from PRM section 4 ADDQ, pp. 4-11 to 4-12 |
| `CMPA.L (xxx).L,An` (plan 05-11, guest-observed) | 22 (5 reads: opcode, two address words, two operand words; 0 writes) | UM Table 8-4 (Standard), printed p. 8-4: CMP/CMPA long to An 6(1/0), plus Table 8-1, printed p. 8-2: (xxx).L long 16(4/0); operation and condition codes from PRM section 4 CMPA, pp. 4-77 to 4-78 |
| `CMP.B Dm,Dn` (plan 05-02, guest-observed) | 4 (one opcode-word read, no operand accesses or writes) | UM Rev. 9.1 Table 8-4, printed p. 8-4: byte CMP op<ea>,Dn 4(1/0) plus zero clocks for Dn effective address; PRM CMP pp. 4-75 to 4-76 (Dn minus Dm, N/Z/V/C set from result, X unaffected, registers unchanged); regression `cmp_byte_data_register_to_data_register_compares_all_pairs_in_4_cycles` and `cmp_byte_data_register_neighbors_stay_unsupported`; primary references: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CMP.W (xxx).L,Dn` (plan 05-02, guest-observed) | 16 (4 reads: opcode, two address words, source word; 0 writes) | UM Rev. 9.1 Table 8-4, printed p. 8-4: CMP word op<ea>,Dn 4(1/0); Table 8-1, printed p. 8-2: absolute-long word EA 12(3/0); PRM section 4 CMP, pp. 4-75 to 4-76: low-word Dn minus source sets N/Z/V/C and preserves X; odd source enters vector 3 before the data read; regressions `cmp_word_absolute_long_to_data_register_compares_all_destinations`, `cmp_word_absolute_long_odd_address_takes_vector_three_before_read`, `cmp_word_absolute_long_neighbors_stay_unsupported`; primary references: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `BTST #imm,(xxx).L` (plan 05-02 task 2, guest-observed) | 20 (4 word reads: opcode, bit extension, two address words; one byte operand read; 0 writes) | UM Rev. 9.1 Table 8-8, printed p. 8-7: static BTST memory 8(2/0)+; Table 8-1 p. 8-2 adds absolute-long byte EA 12(3/0); PRM §4 BTST pp. 4-61 to 4-63 defines modulo-eight memory bit numbers and only Z changes; odd byte addresses are legal; regression `btst_static_immediate_absolute_long_tests_modulo_eight_and_odd_bytes`; primary references: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CMPA.L Ay,Ax` (plan 05-02 task 2, guest-demanded) | 6 (1 read: opcode; 0 writes) | UM Rev. 9.1 Table 8-4, printed p. 8-4: CMP/CMPA long to An 6(1/0); operation and condition codes from PRM section 4 CMPA, pp. 4-77 to 4-78 (Ax minus Ay, N/Z/V/C from 32-bit subtraction, X unaffected, Ax not written); bus-tally reconciliation: opcode word only (1 read, 0 writes), equal to Section 8 with no refill read; regression `cmpa_long_address_registers_compares_all_register_pairs_in_6_cycles`, neighbor controls `cmpa_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.L An,Dn` (plan 05-11, guest-observed) | 4 (1 read: opcode; 0 writes) | UM Table 8-3 (Move Long), printed p. 8-3: An source, Dn destination 4(1/0); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118 |
| `MOVE.B (An)+,Dn` (plan 05-11, guest-observed) | 8 (2 reads: opcode, operand byte; 0 writes) | UM Table 8-2 (Move Byte and Word), printed p. 8-2: (An)+ source, Dn destination 8(2/0); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118; byte postincrement of A7 by two from PRM section 2.2.4, p. 2-6 |
| `CMPI.B #imm,Dn` (plan 05-11, guest-observed) | 8 (2 reads: opcode, immediate word; 0 writes) | UM Table 8-5 (Immediate), printed p. 8-5: CMPI byte to Dn 8(2/0); operation and condition codes from PRM section 4 CMPI, pp. 4-79 to 4-80 |
| `CMPI.B #imm,(An)` (plan 05-02, guest-observed) | 12 (2 word fetches: opcode and immediate; 1 byte operand read; 0 writes) | UM Rev. 9.1 Table 8-5, printed p. 8-5: byte CMPI to memory is 8(2/0)+; Table 8-1, printed p. 8-2: byte/word `(An)` EA calculation and read is 4(1/0), totaling 12(3/0). Byte access permits odd addresses. PRM section 4 CMPI, pp. 4-79 to 4-80: memory byte minus immediate sets N/Z/V/C, preserves X and does not write the operand. Regressions `cmpi_byte_address_indirect_compares_all_bases_in_12_cycles` and `cmpi_byte_address_indirect_extension_fault_precedes_operand_read`; unsupported size/mode controls in `cmpi_neighbors_stay_unsupported` and `cmpi_byte_displacement_memory_neighbors_stay_unsupported`; primary sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `CMPI.W #imm,Dn` (plan 05-02, guest-observed) | 8 (2 word reads: opcode, immediate; 0 writes) | UM Rev. 9.1 Table 8-5, printed p. 8-5: CMPI byte/word to Dn 8(2/0); operation and condition codes from PRM section 4 CMPI, pp. 4-79 to 4-80 (Dn word minus immediate; N/Z/V/C updated, X preserved, Dn unchanged); regression `cmpi_word_immediate_to_data_register_compares_all_registers`, unsupported size and destination cases `cmpi_neighbors_stay_unsupported`; sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `LSL.W #n,Dn` (plan 05-11, guest-observed) | 6+2n (1 read: opcode; 0 writes) | UM Table 8-7 (Shift/Rotate), printed p. 8-6: byte/word register 6+2n(1/0), n = 1..8; operation and condition codes from PRM section 4 LSL, pp. 4-113 to 4-115 |
| `ROR.W #n,Dn (count field 1-8)` (plan 05-02 task 2, guest-demanded) | 6+2n (1 read: opcode; 0 writes) | UM Rev. 9.1 Table 8-7 (Shift/Rotate), printed p. 8-6: byte/word register form 6+2n(1/0), n = 1..8; PRM section 4 ROL/ROR, pp. 4-160 to 4-161 (right rotation stays within the operand, X is unaffected, N/Z from the word, V clears, C is the last bit rotated out; immediate count field zero means 8); bus tally is the opcode word only, with no operand access; regression `ror_word_immediate_count_rotates_in_6_plus_2n_cycles`, neighbor control `ror_word_immediate_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `ADDA.L Dm,An` (plan 05-02 task 2, guest-demanded) | 8 (1 read: opcode; 0 writes) | UM Rev. 9.1 Table 8-4, printed p. 8-4: `ADDA.L` Dn-direct uses 6 clocks plus the register-direct footnote adjustment to 8(1/0); PRM section 4 ADDA, pp. 4-7 to 4-8, defines the full 32-bit sum and unchanged condition codes. Regression `adda_long_data_register_to_address_register_covers_all_pairs_in_8_cycles` tests every register pair, wraparound/sign-boundary values, A7 stack-bank synchronization, no writes, unchanged SR and only the opcode read; `adda_long_data_register_to_address_register_neighbors_stay_unsupported` keeps word, An-source, memory-source and neighboring arithmetic forms closed. Sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE SR,-(An)` (plan 05-02 task 2, guest-demanded) | 14 (1 read: opcode; 1 write: status word at An-2) | UM Rev. 9.1 Table 8-12, printed p. 8-10: memory MOVE from SR is 8(1/1)+; Table 8-1, printed p. 8-2, predecrement word EA adds 6(1/0), totaling 14 clocks. The candidate callback count is one opcode read and one word write; the manual's extra read is the next-instruction prefetch omitted by this bounded core. PRM section 4 MOVE from SR, pp. 4-125 to 4-126, specifies a word destination, unaffected condition codes, and zero for unimplemented SR bits; UM §6.3.7 says MOVE from SR is privileged on 68010 only. Regressions `move_status_register_predecrement_stores_for_all_address_registers`, `move_status_register_predecrement_odd_destination_enters_address_error`, and `move_status_register_predecrement_neighbors_stay_unsupported` cover all An, user/supervisor operation, reserved-bit masking, vector 3 before an odd write and closed neighbors. Sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.W (An)+,SR` (plan 05-02 task 2, guest-observed) | 16 (2 candidate reads: opcode and operand word; 0 writes) | UM Rev. 9.1 Table 8-12, printed p. 8-10, gives 12(2/0)+; Table 8-1, printed p. 8-2, adds 4 clocks for postincrement, totaling 16. Section 8's three reads include one next-instruction prefetch omitted by this core; the candidate bus trace is opcode then source word. PRM `MOVE to SR`, p. 6-19, requires supervisor state and loads implemented SR bits; user mode takes vector 8 before operand access. PRM §2.2.4 p. 2-6 defines the two-byte increment; an odd supervisor-mode source takes vector 3 before read/update. Regressions `move_status_register_postincrement_loads_word_for_all_address_registers`, `move_status_register_postincrement_odd_source_enters_vector_three`, `move_status_register_postincrement_user_mode_traps_before_operand_access`, and `move_status_register_postincrement_neighbors_stay_unsupported` cover all An, flags/SR, A7 bank switching, bus order, privilege/alignment and closed neighbors. Sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVEA.L (d8,PC,Xn),An` (plan 05-11, guest-observed) | 18 (4 reads: opcode, extension word, two operand words; 0 writes) | UM Table 8-3 (Move Long), printed p. 8-3: (d8,PC,Xn) source, An destination 18(4/0); operation from PRM section 4 MOVEA, pp. 4-119 to 4-120; effective address from PRM section 2.2.12, p. 2-14 |
| `MOVEA.L (xxx).W,An` (plan 05-02 task 2, guest-demanded) | 16 (4 reads: opcode, address extension, two operand words; 0 writes) | UM Rev. 9.1 Table 8-3, printed p. 8-3: absolute-short source to An is 16(4/0); operation and unchanged condition codes from PRM section 4 MOVEA, pp. 4-119 to 4-120; absolute-short sign extension from PRM section 2.2.10; odd word/long source address raises address error (UM §6.3.10). Bus-tally reconciliation: opcode, extension and two data words (4 reads, 0 writes), equal to Section 8; regressions `movea_long_absolute_short_loads_all_address_registers`, `movea_absolute_short_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `JSR (An)` (plan 05-11, guest-observed) | 16 (2 reads, 2 writes: opcode and target prefetch; return PC pushed high then low) | UM Table 8-10 (JMP, JSR, LEA, PEA, MOVEM), printed p. 8-8: JSR (An) 16(2/2); operation from PRM section 4 JSR, p. 4-109 |
| `MOVE.W (An)+,Dn` (plan 05-11, guest-observed) | 8 (2 reads: opcode, operand word; 0 writes) | UM Table 8-2 (Move Byte and Word), printed p. 8-2: (An)+ source, Dn destination 8(2/0); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118; postincrement from PRM section 2.2.4, p. 2-6 |
| `MOVE.L (An)+,Dn` (plan 05-02 task 2, guest-observed) | 12 (3 word reads: opcode and two operand words; 0 writes) | UM Rev. 9.1 Table 8-3, printed p. 8-3: (An)+ source to Dn is 12(3/0); PRM section 2.2.4, p. 2-6, defines four-byte postincrement, and section 4 MOVE, pp. 4-116 to 4-118, specifies full-long copy, N/Z from the result, V/C cleared and X preserved. An odd source enters vector 3 before operand reads or postincrement. Regressions `move_long_postincrement_to_data_register_covers_all_register_pairs`, `move_long_postincrement_to_data_register_odd_source_enters_vector_three`, and `move_long_postincrement_to_data_register_neighbors_stay_unsupported` cover registers, A7 stack synchronization, bus order/count, flags, alignment and the still-unsupported indirect source. Sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `BRA.B` nonzero displacement (plan 05-20, guest-observed) | 10 (fixture: 1 word read, the opcode; 0 byte reads; 0 writes; Section 8 reads 2 less one target-refill read the no-prefetch core does not perform) | UM Table 8-9 (Bcc, BRA, BSR, DBcc, Scc, TST), printed p. 8-7: BRA byte 10(2/0); operation and condition codes (not affected) from PRM section 4 BRA, printed p. 4-55 (official Motorola PRM, local ignored copy); regression `bra_byte_branches_unconditionally_in_10_cycles_and_leaves_flags`, neighbor control `bra_unobserved_neighbors_stay_unsupported_without_side_effects` (BRA.W and BSR.B) |
| `MOVE.B Dn,Dn` (plan 05-20, guest-observed) | 4 (1 read: opcode; 0 byte reads; 0 writes) | UM Table 8-2 (Move Byte and Word), printed p. 8-2: Dn source, Dn destination 4(1/0); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118; regression `move_byte_data_register_to_data_register_uses_4_cycles`, neighbor control `move_byte_data_register_to_data_register_neighbors_stay_unsupported` |
| `ADDI.W #imm,Dn` (plan 05-20, guest-observed) | 8 (2 reads: opcode, immediate word; 0 writes) | UM Table 8-5 (Immediate), printed p. 8-5: ADDI byte/word to Dn 8(2/0); operation and condition codes from PRM section 4 ADDI, pp. 4-9 to 4-10; regression `addi_word_immediate_to_data_register_adds_in_8_cycles`, neighbor control `addi_word_immediate_neighbors_stay_unsupported` |
| `ANDI.W #imm,Dn` (plan 05-20, guest-observed) | 8 (2 reads: opcode, immediate word; 0 writes) | UM Table 8-5 (Immediate), printed p. 8-5: ANDI byte/word to Dn 8(2/0); operation and condition codes from PRM section 4 ANDI, pp. 4-18 to 4-19; regression `andi_word_immediate_to_data_register_ands_in_8_cycles`, neighbor control `andi_word_immediate_neighbors_stay_unsupported` |
| `OR.L Dm,Dn` (plan 05-20, guest-observed) | 8 (1 read: opcode; 0 writes) | UM Table 8-4 (Standard), printed p. 8-4: OR long op<ea>,Dn 6(1/0)+**; footnote ** raises the base time of six to eight for register direct, so 8(1/0); operation and condition codes from PRM section 4 OR, pp. 4-150 to 4-151; regression `or_long_data_register_to_data_register_uses_8_cycles`, neighbor control `or_long_data_register_neighbors_stay_unsupported` |
| `MOVE.L #imm,(An)` (plan 05-20, guest-observed) | 20 (3 reads: opcode and two immediate words; 2 writes) | UM Table 8-3 (Move Long), printed p. 8-3: immediate source, (An) destination 20(3/2); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118; regression `move_long_immediate_to_address_indirect_writes_two_words_in_20_cycles`, neighbor control `move_long_immediate_to_address_indirect_neighbors_stay_unsupported` |
| `CLR.B (xxx).L` (plan 05-20, guest-observed) | 20 (4 reads: opcode, two address words, operand byte; 1 write) | UM Table 8-6 (Single Operand), printed p. 8-6: CLR byte memory 8(1/1), plus Table 8-1, printed p. 8-2: (xxx).L byte 12(3/0) = 20(4/1); operation and condition codes from PRM section 4 CLR, pp. 4-73 to 4-74; regression `clr_byte_absolute_long_reads_then_clears_in_20_cycles`, neighbor control `clr_byte_absolute_long_neighbors_stay_unsupported` |
| `BCLR #imm,(d16,An)` (plan 05-02 task 2, guest-observed) | 20 (3 word reads: opcode, bit extension, displacement; 1 byte operand read and 1 byte write) | UM Rev. 9.1 Table 8-8, printed p. 8-7: static memory BCLR is 12(2/1)+; Table 8-1, printed p. 8-2: (d16,An) EA adds 8(2/0), totaling 20(4/1). PRM §4 BCLR, pp. 4-30 to 4-33, defines byte memory operation, modulo-eight bit index, Z from the prior bit, and preservation of X/N/V/C; regression `bclr_static_immediate_displacement_clears_byte_for_all_address_registers`. Sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `BCLR #imm,(xxx).L` (plan 05-02 task 2, guest-demanded) | 24 (4 word reads: opcode, bit extension, and address words; 1 byte operand read; 1 byte write) | UM Rev. 9.1 Table 8-8, printed p. 8-7: static memory BCLR 12(2/1)+; Table 8-1, printed p. 8-2: absolute-long byte EA adds 12(3/0), totaling 24(5/1). PRM §4 BCLR pp. 4-30 to 4-33 specifies modulo-eight bit numbering, read/test/clear order, and that Z reflects the old bit while X/N/V/C are unaffected. Regression `bclr_static_immediate_absolute_long_clears_byte_and_uses_24_cycles` covers modulo-eight values, both old bit states, flag preservation, fetch/byte-access order and no unrelated register changes; absolute-short BCLR, BTST absolute-short, and neighboring BCHG/BSET absolute-long controls stay unsupported. Sources: [NXP M68000 Family PRM](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `LEA (d16,PC),An` (plan 05-21 rerun 1, guest-demanded) | 8 (2 reads: opcode, extension word; 0 writes; 0 byte reads) | UM Table 8-10 (JMP, JSR, LEA, PEA, MOVEM), printed p. 8-8: LEA (d16 PC) 8(2/0); operation and condition codes (unaffected) from PRM section 4 LEA, p. 4-110; PC-relative base is the extension-word address (PRM section 2); bus-tally reconciliation: opcode and extension word are 2 word reads, equal to Section 8 (extension read plus next-instruction prefetch), 0 writes, 0 byte reads; regression `lea_pc_displacement_address_to_register_uses_8_cycles`, neighbor control `lea_pc_displacement_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `CMPM.B (Ay)+,(Ax)+` (plan 05-21 rerun 2, guest-demanded) | 12 (3 reads: opcode and two operand bytes; 0 writes) | UM Table 8-11, printed p. 8-9: CMPM byte 12(3/0); operation and condition codes from PRM section 4 CMPM, pp. 4-80 to 4-81 (destination minus source, neither written, X unaffected, C is the borrow); byte postincrement one, two for A7 (PRM section 2); bus-tally reconciliation: opcode word plus two operand byte reads equal Section 8 (3 reads, 0 writes); regression `cmpm_byte_postincrement_compares_memory_in_12_cycles`, neighbor control `cmpm_byte_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `CMPM.W (Ay)+,(Ax)+` (plan 05-02 task 2, guest-demanded) | 12 (3 reads: opcode and two operand words; 0 writes) | UM Rev. 9.1 Table 8-11, printed p. 8-9: CMPM word 12(3/0); operation and condition codes from PRM section 4 CMPM, pp. 4-80 to 4-81 (destination minus source, neither written, X unaffected, C is the borrow); word postincrement by two and same-register source-before-destination ordering from the PRM CMPM/postincrement definitions; odd word accesses raise address error (UM §6.3.10). The test asserts an odd source errors before operand access and an odd destination errors after the successful source read, including its postincrement; this partial exception state is inferred from the successful postincrement access because the manuals do not specify it for CMPM. Bus-tally reconciliation: opcode word plus two operand word reads equal Section 8 (3 reads, 0 writes); regression `cmpm_word_postincrement_compares_all_register_pairs_in_12_cycles`, neighbor control `cmpm_word_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.W (xxx).W,(d8,An,Xn)` (plan 05-02 task 2, guest-demanded) | 22 (4 reads: opcode, source address, destination index extension, source operand; 1 word write) | UM Rev. 9.1 Table 8-2, printed p. 8-2: absolute-short source to indexed destination is 22(4/1), including instruction fetch and operand accesses; PRM section 4 MOVE, pp. 4-116 to 4-118 (N/Z from word, V/C cleared, X unaffected) and section 2.2.7 (brief indexed EA, signed d8 and word/long index); UM §6.3.10 for odd word accesses. Regression checks source then destination extension, source operand read then destination write, odd-source/destination exception paths, flags, and D/A word/long index forms; regression `move_word_absolute_short_to_indexed_memory_uses_22_cycles`, neighbor control `move_word_absolute_short_to_indexed_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.L Dm to Dn (register direct)` (plan 05-21 rerun 3, guest-demanded) | 4 (1 read: opcode; 0 writes) | UM Table 8-3 (Move Long), printed p. 8-3: Dn to Dn long 4(1/0); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118 (all 32 bits copied, N/Z from the long, V/C cleared, X unaffected); bus-tally reconciliation: opcode word only (1 read, 0 writes), equal to Section 8 with no refill read; regression `move_long_data_register_to_data_register_uses_4_cycles`, neighbor control `move_long_data_register_to_data_register_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `MOVEM.L <list>,-(An)` (plan 05-21 rerun 4, guest-demanded) | 8+8n (2 reads: opcode and register mask; 2n word writes) | UM Table 8-10 (JMP, JSR, LEA, PEA, MOVEM), printed p. 8-8: MOVEM register to memory long -(An) 8+8n(2/2n); operation and condition codes from PRM section 4 MOVEM, pp. 4-127 to 4-130 (predecrement mask bit 0 is A7 and bit 15 is D0; An decremented by four before each long store; the MC68000 stores the initial An if listed; condition codes unaffected); bus-tally reconciliation: opcode and mask word (2 reads) and 2n word writes, equal to Section 8 with no refill read; the manuals do not order the two word writes of one register, so the core writes the high word at the lower address first as JSR/BSR pushes do; regression `movem_long_registers_to_predecrement_stores_downward_in_8_plus_8n_cycles`, neighbor control `movem_register_to_memory_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `MOVE.B (Ay)+,(Ax)+` (plan 05-21 rerun 5, guest-demanded) | 12 (2 reads: opcode and source byte; 1 byte write) | UM Table 8-2 (Move Byte and Word), printed p. 8-2: (An)+ to (An)+ byte 12(2/1); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118 (N/Z from the byte, V/C cleared, X unaffected); source read and Ay postincremented before the destination address is formed, byte postincrement two for A7 (PRM section 2); bus-tally reconciliation: opcode word and source byte (2 reads) and one byte write, equal to Section 8 with no refill read; regression `move_byte_postincrement_to_postincrement_uses_12_cycles`, neighbor control `move_byte_postincrement_to_postincrement_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `MOVE.L Dn,(An)+` (plan 05-21 rerun 6, guest-demanded) | 12 (1 read: opcode; 2 word writes) | UM Table 8-3 (Move Long), printed p. 8-3: Dn to (An)+ long 12(1/2); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118 (high word then low word, N/Z from the long, V/C cleared, X unaffected); long postincrement four, also for A7 (PRM section 2); odd destination takes the address-error exception with no write; bus-tally reconciliation: opcode word (1 read) and two word writes, equal to Section 8 with no refill read; regression `move_long_data_register_to_postincrement_writes_and_increments`, neighbor control `move_long_data_register_to_postincrement_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `MOVE.L Dn,-(An)` (plan 05-02 task 2, guest-demanded) | 12 (1 read: opcode; 2 word writes) | UM Rev. 9.1 Table 8-3 (Move Long), printed p. 8-3: Dn to -(An) is 12(1/2); PRM section 4 MOVE, pp. 4-116 to 4-118, specifies high-word then low-word storage and N/Z from the long with V/C clear and X preserved; the predecrement is four bytes, including A7 (PRM section 2). An odd destination enters vector 3 before either store. Regressions `move_long_data_register_to_predecrement_covers_all_register_pairs` and `move_long_data_register_to_predecrement_odd_address_enters_address_error` cover every Dn/An pair, write order, A7 stack-bank synchronization, flags, timing and alignment; the revised `move_long_data_register_to_postincrement_neighbors_stay_unsupported` keeps non-admitted neighbors closed. Sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `ANDI.B #imm,Dn` (plan 05-21 rerun 7, guest-demanded) | 8 (2 reads: opcode, immediate word; 0 writes) | UM Table 8-5 (Immediate), printed p. 8-5: ANDI byte to Dn 8(2/0); operation and condition codes from PRM section 4 ANDI, pp. 4-18 to 4-19 (low byte ANDed with the low byte of the extension word, Dn[31:8] preserved, N/Z from the byte, V/C cleared, X unaffected); bus-tally reconciliation: opcode and immediate word (2 reads, 0 writes), equal to Section 8 with no refill read; regression `andi_byte_immediate_to_data_register_ands_in_8_cycles`, neighbor control `andi_byte_immediate_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `ORI.B #imm,Dn` (plan 05-21 rerun 9, guest-demanded) | 8 (2 reads: opcode, immediate word; 0 writes) | UM Table 8-5 (Immediate), printed p. 8-5: ORI byte to Dn 8(2/0); operation and condition codes from PRM section 4 ORI, pp. 4-152 to 4-153 (low byte ORed with the low byte of the extension word, Dn[31:8] preserved, N/Z from the byte, V/C cleared, X unaffected); bus-tally reconciliation: opcode and immediate word (2 reads, 0 writes), equal to Section 8 with no refill read; regression `ori_byte_immediate_to_data_register_ors_in_8_cycles`, neighbor control `ori_byte_immediate_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `EORI.B #imm,Dn (also moved three controls to still-unsupported neighbors: the valid_but_unimplemented array of illegal_eori_byte_reserved_ea_enters_vector_four in tests/owned_cpu/test_timing.c and the EORI.B #1,D0 entries of the ANDI.B and ORI.B neighbor tables, each to an EORI memory-destination or word form)` (plan 05-22 rerun 10, guest-demanded) | 8 (2 reads: opcode, immediate word; 0 writes) | UM Table 8-5 (Immediate), printed p. 8-5: EORI byte to Dn 8(2/0); operation and condition codes from PRM section 4 EORI, pp. 4-101 to 4-102 (low byte exclusive-ORed with the low byte of the extension word, Dn[31:8] preserved, N/Z from the byte, V/C cleared, X unaffected); bus-tally reconciliation: opcode and immediate word (2 reads, 0 writes), equal to Section 8 with no refill read; regression `eori_byte_immediate_to_data_register_xors_in_8_cycles`, neighbor control `eori_byte_immediate_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `LSR.B #n,Dn (count field 1-8)` (plan 05-22 rerun 11, guest-demanded) | 6+2n (1 read: opcode; 0 writes) | UM Table 8-7 (Shift/Rotate), printed p. 8-6: byte/word register shift 6+2n(1/0), n = 1..8; operation and condition codes from PRM section 4 LSL/LSR, pp. 4-113 to 4-115 (zero fill, X and C receive the last bit shifted out, N/Z from the byte, V cleared, Dn[31:8] preserved, count field 0 means 8); bus-tally reconciliation: opcode word only (1 read, 0 writes), equal to Section 8 with no refill read; regression `lsr_byte_immediate_count_shifts_in_6_plus_2n_cycles`, neighbor control `lsr_byte_immediate_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `LSL.B #n,Dn (count field 1-8)` (plan 05-02 task 2, guest-demanded) | 6+2n (1 read: opcode; 0 writes) | UM Rev. 9.1 Table 8-7 (Shift/Rotate), printed p. 8-6: byte/word register shift 6+2n(1/0), n = 1..8; operation and condition codes from PRM section 4 LSL, pp. 4-113 to 4-115 (zero fill, X and C receive the last bit shifted out, N/Z from the byte, V cleared, Dn[31:8] preserved, count field 0 means 8); bus-tally reconciliation: opcode word only (1 read, 0 writes), equal to Section 8 with no refill read; regressions `lsl_byte_immediate_count_shifts_in_6_plus_2n_cycles`, `lsl_byte_immediate_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `NEGX.W (An)` (plan 05-02 task 2, guest-demanded) | 12 (2 reads: opcode and operand; 1 word write) | UM Rev. 9.1 Table 8-6 (printed p. 8-6): NEGX word memory 8(1/1)+; Table 8-1 (printed p. 8-2): (An) word adds 4(1/0), total 12(2/1); this no-prefetch core reads only opcode and operand and writes once. PRM section 4 NEGX, p. 4-145: result 0-destination-X; X=C, N from result, V on signed overflow, Z sticky on zero; odd word address raises address error before operand access (UM §6.3.10). Regressions `negx_word_address_indirect_register_variants_use_12_cycles`, `negx_word_address_indirect_odd_address_takes_vector_three_before_operand_read`, neighbor control `negx_word_address_indirect_neighbors_stay_unsupported`; sources: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `LSR.W #n,Dn (count field 1-8)` (plan 05-02 task 2, guest-demanded) | 6+2n (1 read: opcode; 0 writes) | UM Rev. 9.1 Table 8-7, printed p. 8-6: word register shift 6+2n(1/0), n = 1..8; operation and condition codes from PRM section 4 LSL/LSR, pp. 4-113 to 4-115 (logical zero fill, X and C receive the last bit shifted out, N/Z from the word, V cleared, Dn[31:16] preserved, count field 0 means 8); bus-tally reconciliation: opcode word only (1 read, 0 writes), equal to Section 8 with no refill read; regression `lsr_word_immediate_count_shifts_in_6_plus_2n_cycles`, neighbor control `lsr_word_immediate_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `EOR.W Dn,(xxx).W` (plan 05-02 task 2, guest-demanded) | 16 (3 reads in this no-prefetch core: opcode, address extension, operand; 1 word write) | UM Rev. 9.1 Table 7-5 (printed p. 7-4) gives EOR word Dn,<M> 8(2/1)+; Table 7-1 (printed p. 7-2) absolute-short word EA adds 8(2/0), totaling 16(4/1). Section 7.3 says table counts include the next-instruction read; this core does not prefetch, so its regression observes three reads and one write. PRM section 4 EOR, pp. 4-100 to 4-101: source Dn XOR destination to memory, X unaffected, N/Z from result, V/C cleared; odd destination word access raises address error (UM §6.3.10). Regressions `eor_word_data_to_absolute_short_updates_word_in_16_cycles`, `eor_word_absolute_short_odd_destination_enters_address_error`, neighbor control `eor_word_absolute_short_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.W (xxx).W,Dn` (plan 05-02 task 2, guest-demanded) | 12 (3 reads: opcode, absolute-short address, operand; 0 writes) | UM Rev. 9.1 Table 8-2, printed p. 8-2: absolute-short source to Dn is 12(3/0); PRM section 4 MOVE, pp. 4-116 to 4-118 (word result preserves Dn[31:16], N/Z from word, V/C clear, X unaffected); odd word source raises address error (UM §6.3.10). Bus-tally reconciliation: opcode, address extension and operand word (3 reads, 0 writes), equal to Section 8; regression `move_word_absolute_short_to_data_register_uses_12_cycles`, neighbor control `move_word_absolute_short_to_data_register_neighbors_stay_unsupported`; source: [NXP M68000 Family Programmer's Reference Manual](https://www.nxp.com/docs/en/reference-manual/M68000PRM.pdf) and [NXP MC68000 User's Manual Rev. 9.1](https://www.nxp.com/docs/en/reference-manual/MC68000UM.pdf) |
| `MOVE.B #imm,Dn` (plan 05-22 rerun 12, guest-demanded) | 8 (2 reads: opcode, immediate word; 0 writes) | UM Table 8-2 (Move Byte and Word), printed p. 8-2: immediate to Dn byte 8(2/0); operation and condition codes from PRM section 4 MOVE, pp. 4-116 to 4-118 (low byte replaced by the low byte of the extension word, Dn[31:8] preserved, N/Z from the byte, V/C cleared, X unaffected); bus-tally reconciliation: opcode and immediate word (2 reads, 0 writes), equal to Section 8 with no refill read; regression `move_byte_immediate_to_data_register_loads_in_8_cycles`, neighbor control `move_byte_immediate_to_data_register_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `EOR.B Dm,Dn` (plan 05-22 rerun 14, guest-demanded) | 4 (1 read: opcode; 0 writes) | UM Table 8-4 (Standard), printed p. 8-4: EOR byte Dn,<ea> with <ea> a data register 4(1/0); operation and condition codes from PRM section 4 EOR, pp. 4-99 to 4-100 (destination Dn in mode 000 exclusive-ORed with the low byte of Dm in bits 11-9, Dn[31:8] preserved, N/Z from the byte, V/C cleared, X unaffected); bus-tally reconciliation: opcode word only (1 read, 0 writes), equal to Section 8 with no refill read; regression `eor_byte_data_register_to_data_register_xors_in_4_cycles`, neighbor control `eor_byte_data_register_to_data_register_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `AND.B Dm,Dn` (plan 05-22 rerun 15, guest-demanded) | 4 (1 read: opcode; 0 writes) | UM Table 8-4 (Standard), printed p. 8-4: AND byte <ea>,Dn with a data-register source 4(1/0); operation and condition codes from PRM section 4 AND, pp. 4-15 to 4-17 (destination Dn in bits 11-9 ANDed with the low byte of Dm, Dn[31:8] preserved, N/Z from the byte, V/C cleared, X unaffected); bus-tally reconciliation: opcode word only (1 read, 0 writes), equal to Section 8 with no refill read; regression `and_byte_data_register_to_data_register_ands_in_4_cycles`, neighbor control `and_byte_data_register_to_data_register_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `SUBI.B #imm,Dn (also moved the SUBI.B #1,D0 entry of the EORI.B neighbor table to SUBI.W #1,D0, still unsupported)` (plan 05-22 rerun 16, guest-demanded) | 8 (2 reads: opcode, immediate word; 0 writes) | UM Table 8-5 (Immediate), printed p. 8-5: SUBI byte to Dn 8(2/0); operation and condition codes from PRM section 4 SUBI, pp. 4-181 to 4-182 (immediate byte from the low byte of the extension word subtracted from the low byte of Dn, Dn[31:8] preserved, X and C are the borrow, N/Z from the byte, V on signed overflow); bus-tally reconciliation: opcode and immediate word (2 reads, 0 writes), equal to Section 8 with no refill read; regression `subi_byte_immediate_to_data_register_subtracts_in_8_cycles`, neighbor control `subi_byte_immediate_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `CMPI.L #imm,(xxx).L` (plan 05-22 rerun 17, guest-demanded) | 28 (7 reads: opcode, two immediate words, two address words, two operand words; 0 writes) | UM Table 8-5 (Immediate), printed p. 8-5: CMPI long to memory 12(3/0)+, plus Table 8-1, printed p. 8-2: (xxx).L long 16(4/0) = 28(7/0); operation and condition codes from PRM section 4 CMPI, pp. 4-79 to 4-80 (operand minus immediate, N/Z/V/C from the subtraction, X unaffected, operand not written); odd operand address is a word-access address error; bus-tally reconciliation: 7 reads, 0 writes, equal to Section 8; regression `cmpi_long_absolute_long_compares_without_writing_in_28_cycles`, neighbor control `cmpi_long_absolute_long_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `LEA (xxx).W,An` (plan 05-22 rerun 18, guest-demanded) | 8 (2 reads: opcode, extension word; 0 writes; 0 byte reads) | UM Table 8-10 (JMP, JSR, LEA, PEA, MOVEM), printed p. 8-8: LEA (xxx).W 8(2/0); operation and condition codes (unaffected) from PRM section 4 LEA, p. 4-110; the absolute short address is the sign-extended extension word (PRM section 2); bus-tally reconciliation: opcode and extension word (2 reads, 0 writes), equal to Section 8 with no refill read; regression `lea_absolute_short_address_to_register_uses_8_cycles`, neighbor control `lea_absolute_short_neighbors_stay_unsupported`; transcribed from the regression's citation comment |
| `ADD.B (An)+,Dn` (plan 05-22 rerun 19, guest-demanded) | 8 (2 reads: opcode, source byte; 0 writes) | UM Table 8-4 (Standard), printed p. 8-4: ADD byte <ea>,Dn 4(1/0)+, plus Table 8-1, printed p. 8-2: (An)+ byte 4(1/0) = 8(2/0); operation and condition codes from PRM section 4 ADD, pp. 4-3 to 4-5 (source byte added to the low byte of Dn, Dn[31:8] preserved, X and C are the carry, N/Z from the byte, V on signed overflow); An advances by 1, by 2 for A7 (PRM section 2.2.4, p. 2-6); bus-tally reconciliation: one opcode read and one byte read (2 reads, 0 writes), equal to Section 8; regression `add_byte_postincrement_to_data_register_adds_in_8_cycles`, neighbor control `add_byte_postincrement_neighbors_stay_unsupported`; transcribed from the regression's citation comment |

Those per-operation expectations are checked as separate completed events.
The core intentionally accounts reset, IRQ, exception, instruction, and STOP
idle events independently. It has no instruction-prefetch queue or
cycle-by-cycle bus model; consequently this ledger does not claim an arbitrary
whole-program run total is a hardware pin trace. The qualified 76-cycle
reset-plus-four-instruction result is specifically the declared event policy:
reset40 + MOVEQ4 + ADDQ.L8 + MOVE.L20 + STOP4.

## Named fixture outcomes

| Test case | Expected architectural result | Bus/frame assertions | Cycle/count assertion |
|---|---|---|---|
| `reset_debt_is_consumed_once_and_nop_executes` | Reset debt remains pending through zero work, then PC remains `$100`; NOP advances to `$102` | Zero-work/reset-debt events call no bus; NOP reads `$100` | Reset40 once; NOP4 for a request1, overshoot3 |
| `reset_and_four_named_guest_instructions_total_seventy_six_cycles` | MOVEQ gives D0=10, ADDQ gives16, stored long is `$00000010`, STOP PC `$10e` | MOVE.L writes high word then low word | reset40 + instruction36 = total76; four dispatches |
| `reset_instruction_is_distinct_and_observable` | RESET advances PC `$100` to `$102`, SR stays `$2700` | Only opcode fetch; one reset-signal event is observed without a device callback | RESET132, one dispatch |
| `trap_stacks_next_pc_then_addq_rte_resumes_stop` | TRAP vector32 to `$180`; handler increments D1, RTE restores PC `$102` and supervisor SP | Short frame at `$2ffa`: SR `$2700`, PC `$102`; exception entry writes PC high/low then SR, reads vector high/low | TRAP34, ADDQ8, RTE20, STOP4 |
| `canonical_unsupported_has_only_opcode_fetch` | Exact `$4afc` returns unsupported with logical PC/fault PC `$100` and fetched IR | Exactly one successful opcode read; all observation fields and memory unchanged, even with failing vector/stack and odd stack; repeatable | Zero clocks, overshoot and completed dispatches |
| `canonical_rejection_retains_prior_reset_irq_and_instruction_charges` | Rejection after reset, IRQ and NOP retains their completed work | IRQ frame/vector effects belong to the preceding IRQ; rejection has only its fetch | reset40, IRQ44, NOP4 remain separately charged |
| `canonical_failed_opcode_fetch_remains_a_host_fault` | Inaccessible opcode remains terminal host fault | One failed read; later run adds no callback | Zero clocks |
| `move_to_sr_switches_to_user_stack` | MOVE.W `#$0000,SR` switches S=1 to S=0 and activates USP `$3800` | Immediate word follows opcode; SSP `$3000` retained | 12 clocks |
| `rte_restores_user_stack_bank_from_short_frame` | RTE restores user SR0/PC`$200`, switches to USP `$3800`, retains SSP`$3006` | Reads opcode `$100`, then SR/PC words at `$3000/$3002/$3004` | 20 clocks |
| `move_word_absolute_long_loads_every_data_register` | All D0–D7 retain their high word and receive low word `$8001`; N set, V/C clear, X retained | Opcode, two address extension words, then one data word at `$200` | 16 clocks and one dispatch each |
| `sampled_words_add_into_marker_and_store_with_word_semantics` | Sample `$fff0` into D0 and `$0020` into D1 after seeding high words; exact ADD produces D1 `$ffff0010`, with C/X set; following MOVE.W stores `$0010`, clears N/Z/V/C and preserves X | Reads the two absolute-long source addresses; one word write records marker address/value | MOVEQ 4 each, loads 16 each, ADD.W 4, MOVE.W absolute-long 16; total 60 clocks |
| `odd_word_source_stacks_manual_derived_address_error_frame` | Vector3; deterministic local saved PC`$100` | SSW `$001d` (supervisor data read), fault address `$201`, IR`$3039`, SR`$2700`, PC`$100`; final increasing-address layout: SSW, address, IR, SR, PC | 50 clocks, zero completed dispatches |
| `odd_long_destination_stacks_a_write_address_error` | Vector3 before any destination write | SSW `$000d` (supervisor data write), destination `$201`, IR`$23c0` | 50 clocks, zero completed dispatches |
| `odd_instruction_fetch_enters_group_zero_without_an_odd_bus_read` | Odd PC`$101` selects vector3 | No callback uses an odd address; SSW `$0016` (supervisor program read), address`$101`, IR0 | 50 clocks, zero completed dispatches |
| `irq3_stays_masked_until_move_to_sr_then_enters_as_its_own_event` | IRQ3 stays masked at reset SR`$2700`, then unmask instruction allows vector27; handler returns to STOP | Frame saves SR`$2000`, PC`$106`; handler ADDQ/RTE runs as later events | NOP4, MOVE SR12, IRQ44 with zero completed instructions, ADDQ8, RTE20, STOP4 |
| `irq7_edge_is_unmasked_and_held_level_waits_for_mask_change` | Rising level7 selects vector31 despite mask7; held level7 does not immediately retrigger at mask7, then does after handler lowers mask; deasserting a later edge does not cancel it | Vector31 frame and handler PC`$180` are observed | Each IRQ44, zero dispatches; named handler instructions are charged separately |
| `user_mode_privileged_instructions_raise_vector_eight` | User STOP, RESET, RTE, and MOVE-to-SR each select vector8 before taking effect | Old user SR0/PC`$100` saved on SSP; USP`$3800` retained; supervisor stack becomes active | Each privilege exception34 and one dispatch |
| `stopped_cpu_idles_to_the_exact_request_without_bus_access` | STOP remains set | No callback during nine idle clocks | STOP4; idle9; total53 including reset40 |
| `reset_request_boundaries_never_split_the_reset_event` | Requests39/40/41 yield PC`$100`/`$100`/`$102` | Reset callback debt is consumed only once | Elapsed40/40/44; overshoot1/0/3 |
| `event_limits_and_counter_overflow_are_explicit` | Zero and oversize requests preserve state; maximum budget is accepted; overflow does not wrap counters or commit PC | Invalid requests issue no callback; counter overflow may fetch exactly the next opcode before refusing dispatch | Request range0..1,000,000; a STOP fixture consumes exactly1,000,000 including idle |
| `inaccessible_rte_frame_read_is_terminal_without_return_commit` | A failed read of the saved PC does not commit RTE's new PC or stack pointer | Opcode and SR read succeed; PC high-word callback fails; later run makes no callback | No instruction or cycle event is committed |
| `independent_counter_boundaries_do_not_block_other_event_kinds` | NOP remains executable when exception-cycle counter is already `UINT64_MAX` | No wrapping or spurious counter mutation | Instruction cycles reach `UINT64_MAX`; exception cycles remain there; total advances to44 |
| `twenty_four_bit_bus_address_wrap_is_explicit` | D0 `$aabbccdd` is written through absolute address `$01000000` | Bus sees `$000000` then `$000002`, high word first | MOVE.L20 |
| `failed_second_word_write_keeps_first_word_and_becomes_terminal` | Host fault is terminal | Successful high word remains; failed low word is not fabricated; later run adds no callback | No instruction/event counter is committed for failed host work |
| `nested_vector_callback_failure_is_terminal_without_recursion` | Failed vector32 fetch returns host fault | Trap frame writes already completed remain; failed vector read does not start another exception | Subsequent run is terminal without more callbacks |
| `odd_exception_stack_fault_is_terminal_without_recursive_entry` | Odd stack blocks exception entry and returns host fault | Opcode fetch is the only aligned bus callback; no recursive vector/frame attempt | No guest exception event is committed |

## Deliberate wrong-cycle control

P01-C-14 supersedes the historical canonical ILLEGAL frame assertion and its
local fault-PC choice, preserved through Git. P01-C-13 and Plan 01-17 retain
unknown original-silicon saved PC; this candidate exclusion does not resolve it.
The frozen CONTRACT and additive amendment define candidate scope. Current
timing tests do not qualify downstream semantic fixtures, continuation or the
full backend. Plans 01-19–01-21 own that remaining evidence.

`--mutate-unsupported` runs only `canonical_unsupported_wrong_status_expectation`,
which deliberately expects the former `OWNED_CPU_BUDGET` success status. It must
fail exactly the named result-status assertion, with one case and one failure.
Plan 01-19 supplies the consequential-control verifier.

The C harness's `--mutate-cycle` branch expects 49 instead of the documented
address-error 50 clocks. `negative_timing.py` requires the exact
`address_error_wrong_cycle_expectation` assertion, one Unity failure, a
nonzero test exit, and a one-case denominator. A crash, timeout, missing
assertion, extra failure, or zero denominator does not qualify.
