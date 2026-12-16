# Phase 05-37 Pre-Capture Review — Task 1 BR-01 Repair

This report records the parser correction, the BR-01 optimized-Python refusal repair, and pre-capture evidence for Plan 05-37 Task 1. The original pre-capture snapshot is retained below; the execution addendum at the end supersedes its terminal state and publication checklist.

The native state is Phase 05, Plan 37, `executing`; the coordinator's current-state prerequisite is committed at `370a97f`. The only production code touched is the existing ignored qualification helper named by the plan. Its self-test now refuses optimized Python before installing process/writer guards, running controls, or writing a receipt. No application, hosted, import, release, selected-call, candidate-reservation, capture, publication, or anchor-pin action occurred in this segment. C48 and C49 remain unspent.

## Historical 05-36 Boundaries

The sealed 05-36 C48 gate attempt remains failed evidence. Its 32 commands all returned exit status zero; 26 records were accepted, five CTest records were rejected by the old name parser, and the SDK matrix record was rejected because its test summary was on stderr. The five enumerations contained 67, 54, 67, 54, and 19 tests. The five CTest outputs recorded Passed for every enumerated row; the matrix ran eight cases and printed its two named controls on stdout with its `Ran 8 tests ... OK` summary on stderr. All 64 stdout/stderr artifacts still match the sealed receipt hashes.

The 05-36 gate receipt still has `all_passed: false`. Its C48 check refused the missing complete gate receipt; its audit recorded zero production native calls and no reservation. The receipt, all hash-bound outputs, the old helper, and the 33–36 histories remain unchanged. The pre-correction helper was archived byte-for-byte before edits: 369,794 bytes, SHA-256 `fcb778e3260c21487e68cd122dfab9febe12c6462519acaa744fb752d01678e5`.

C47 remains the last original observation. C48/C49 are unspent; total 50, `MAX_RUN_CHUNKS=256`, and C50 R23 no-run remain unchanged. The exact C47 cause, historical private provenance, and both original archive causes remain UNKNOWN. MEDIA-02 remains complete; MEDIA-03, MEDIA-04, and GAME-02 remain pending; Phase 05 remains incomplete. This parser evidence makes no selected-game, original-hardware, audible-game, or actual-app claim.

## Actual Parser RED/GREEN and Strict Negatives

The RED replay used the archived pre-correction parser against the actual sealed 05-36 stdout bytes and enumerated names. The six target assertions required valid actual CTest/matrix outputs to parse successfully. The five CTest assertions and the matrix assertion each failed as expected; the isolated unittest process returned exit status 1 with six failures and zero errors. The two one-target RED records for the CTest and matrix defects were accepted by the GSD classifier as `RED_EVIDENCE_OK`, then semantically inspected to confirm each target executed and failed on the intended parser assertion. Their captured output and hashes remain private. Separate positive fixtures confirmed that the archived parser also refused valid padded CTest names and the valid two-stream matrix form.

The corrected parser accepts all five actual sealed CTest streams against their exact enumerations and accepts the matrix streams when stdout and stderr are supplied separately. CTest row identity is matched against the exact case-sensitive JSON name after structural progress/test-number parsing; only separator padding is treated as padding. Name bytes are never globally trimmed. Valid punctuation and terminal-dot names pass when exactly enumerated. The summary must be unique and consistent, every row must be Passed, progress and denominator must agree, test numbers must be positive and unique, exit status must be zero, and stderr must be empty.

The current CTest parser self-controls passed a positive punctuation/padding case and rejected 23 malformed, ambiguous, failed, skipped, missing, duplicate, wrong-count, encoding, exit-status, and name-identity mutations. The matrix parser accepted exactly the two expected stdout control lines and the separate eight-case unittest summary on stderr. It rejected 14 duplicate, missing, extra, case-changed, stream-conflicting, failed, skipped, wrong-count, malformed, encoding, and exit-status mutations. Its denominator is the eight discovered `MvsLaneTests` cases; it does not call that number an assertion count. The separate SDK evidence producer reported 28 cases and 66 assertions.

The production `run_gates` path was exercised in a disposable root using external command seams and current enumerations. It generated a complete ordered 32-record receipt; the actual production receipt validator, `load_pre_call`, and `check_candidate` accepted it with a disposable independent review and zero real calls. This is synthetic seam evidence, not a current full build/test run. The immutable 05-36 attempt was not rewritten or promoted.

## Optimized Python Self-Test Guard

The production `self_test()` entry now refuses when `__debug__` is false or `sys.flags.optimize` is nonzero, before it installs process or private-writer guards and before `_self_test_body` can run. New private receipt schema v2 records `assertion_checks_enabled: true` and `python_optimize_level: 0`; `validate_review_acceptance` and `finish` require both values and the v2 schema. The parser controls that determine positive and negative outcomes use explicit condition checks that raise on failure, so their expected results remain enforced even if a future caller removes the entry guard.

The named control `optimized_self_test_refuses_without_receipt` runs the actual helper command under both `python -O` and `PYTHONOPTIMIZE=1`. Each child must exit nonzero with `self_test_requires_assertions_enabled`, omit the passed message, and leave self-test receipts and C48/C49 reservation/result artifacts unchanged. Parent-side production call and reservation counters remain zero. The named control `optimized_control_receipt_rejected` gives the production acceptance validator an otherwise complete v2 control receipt marked as optimization level 1; acceptance must refuse it. These controls run before the outer production self-test receipt is written.

The actual normal production self-test passed 151 controls and wrote a v2 receipt with assertion checks enabled, optimization level 0, and zero production calls and reservations. The current helper is 394,483 bytes with SHA-256 `bbdd308181d01395d39160d6d8f0caf85866eaa1a82cdad8569d9f1367aec58a`. The current self-test receipt SHA-256 is `3db323aa7b1b1e137d98c7114918e57c3872ab3c5b93f39800fb4c80f2118315`; the private optimized-execution regression record SHA-256 is `37796097cc4ad0415eab118ea0b5366c6a286bdd8d93fc80b049442d4aa15375`. That record binds both child exit codes, the unchanged old receipt identity, the 149 preserved names, and the unchanged observation artifact set.

## Retained Controls and Production Lifecycle

The current self-test passed 151 unique named controls with zero production native calls and zero production reservations. It retains all 149 names from the preceding passed set, including all 146 prior names, all 134 names from the preceding set, and all 112 inherited names; it adds the two BR-01 controls above. The table records the current receipt's exact name/outcome pairs.

| Named control | Outcome |
| --- | --- |
| `absent_review` | refused_before_reservation_or_call |
| `accepted_exact_HEAD_capture_reaches_production_finish` | actual Git capture validation, create_entry, entry verification and finish complete in a disposable root with zero native calls |
| `archive_sink_symlink_redirect_rejected` | diagnostic_capture_requires_the_private_real_directory |
| `attempted_attract_eligible` | optional_user_mode_not_required |
| `audit_rederives_result_from_unchanged_reports` | audit rejects result and row status mutation while original raw and sanitized reports remain unchanged |
| `c48_entry_rejects_later_candidate_reservation` | any_c48_or_c49_reservation_blocks_first_entry |
| `c48_source_demand_signal_required` | audited_c48_demand_requires_its_public_signal_cell |
| `c49_added_path_rejected` | repair_cannot_create_unplanned_tracked_paths |
| `c49_audit_missing_prior_row_rejected` | C49_cannot_replace_or_skip_C48_row |
| `c49_audit_reconciles_both_rows` | prior_demand_row48_and_current_row49_are_bound |
| `c49_authenticated_historical_c47_claim_rejected` | historical_C47_provenance_must_remain_explicitly_UNKNOWN |
| `c49_board_cpu_contract_change_rejected` | board_repair_preserves_owned_CPU_contracts |
| `c49_changed_helper_identity_rejected` | helper_drift_after_C48_requires_fresh_scope_review |
| `c49_changed_input_identity_rejected` | private_input_identity_drift_blocks_C49 |
| `c49_deleted_path_rejected` | repair_cannot_delete_existing_tracked_paths |
| `c49_exact_plan_delta_accepted` | one_board_family_and_declared_evidence_paths_are_allowed |
| `c49_immutable_identities_accepted` | C48_inputs_tools_entry_sink_and_helper_are_bound |
| `c49_live_closure_c47_unknown` | production_closure_preserves_unknown_C47_provenance_without_private_receipt_binding |
| `c49_mixed_repair_families_rejected` | one_cpu_or_board_family_per_repair |
| `c49_new_source_demand_halts` | no_second_repair_loop_after_c49 |
| `c49_orphan_attempt_marker_rejected` | orphan_attempt_marker_consumes_slot_before_any_new_call |
| `c49_orphan_audit_rejected` | audit_receipt_is_evidence_of_a_prior_candidate_entry |
| `c49_orphan_result_rejected` | orphan_result_blocks_a_second_candidate_entry |
| `c49_orphan_wrapper_output_rejected` | candidate_wrapper_output_blocks_a_second_entry |
| `c49_over_five_primary_changes_rejected` | source_scope_limit_enforced |
| `c49_readiness_rejects_post_audit_zero_call_proof` | a contradictory C48 not-started receipt added after audit cannot authorize C49 |
| `c49_rechecks_c48_private_diagnostics_after_audit` | mutated_C48_stdout_stderr_or_raw_report_cannot_authorize_C49 |
| `c49_requires_public_c48_row_and_audit` | private_source_delta_cannot_replace_public_audited_demand |
| `c49_source_demand_delta_accepted` | one_in_scope_runtime_change_required |
| `c49_source_demand_forgery_rejected` | task2_source_demand_classification_is_c48_only |
| `c49_unrelated_tracked_delta_rejected` | unrelated_changes_cannot_ride_with_a_material_repair |
| `c49_without_post_c48_source_delta_rejected` | original_entry_delta_is_not_enough |
| `c50_cannot_shadow_eligible_handoff` | 05-13_exact13_requires_c49_to_remain_latest |
| `c50_private_launch_state_rejected` | R23_no_run_never_authorizes_any_c50_attempt_artifact |
| `c50_r23_no_run_accepted` | total_bound_row_follows_two_calls_without_eligible_handoff |
| `c50_r23_no_run_after_terminal_halt` | terminal_no_run_does_not_require_successful_c49_handoff |
| `c50_required_after_counted_halt` | both_native_calls_reach_total50_even_when_c49_halts |
| `candidate_row_reconciles` | status_owner_route_and_counter_match |
| `candidate_row_wrong_owner_rejected` | handoff_owner_is_exact |
| `capture_before_complete_review` | actual production capture validation refuses before loading capture without an independent accepted report |
| `captured_head_tree_uses_raw_listing_sha256` | 64_character_digest_binds_the_exact_raw_tree_listing_not_the_git_tree_oid |
| `changed_closure_archive_member_rejected` | member_mismatch_refused_before_reservation_or_call |
| `changed_gate_digest` | refused_before_reservation_or_call |
| `changed_review_tree` | refused_before_reservation_or_call |
| `coarse_c47_halted` | same_coarse_error_never_retried |
| `condition_b_full_bound_handoff` | 256_chunks_and_forward_progress_required |
| `condition_b_short_of_bound_halted` | budget_status_requires_all_chunks |
| `coordinated_anchor_rewrite_rejected` | rewritten_anchor_does_not_match_independently_supplied_digest |
| `coordinated_entry_sidecar_snapshot_rewrite_rejected` | independent_original_digest_detects_joint_rewrite |
| `ctest_parser_format_and_negative_matrix` | exact names and padded punctuation accepted; 23 malformed, ambiguous, failed, skipped, missing, duplicate, wrong-count, encoding and exit mutations refused |
| `current_audit_receipt_accepted` | audit_binds_reservation_result_call_count_and_rows |
| `current_input_substitution_rejected` | anchor_binds_exact_input_names_sizes_and_digests |
| `dangling_attempt_marker_fails_closed` | dangling attempted-marker symlink after reservation consumes one uncertain slot |
| `duplicate_entry_publication_rejected` | existing_entry_or_snapshot_directory_is_never_overwritten |
| `duplicate_resume` | refused_by_existing_exclusive_reservation |
| `eligible_c49_handoff_remains_last_without_c50` | accepted_exact13_row_is_not_shadowed_by_total_bound_stop |
| `entry_directory_symlink_escape_rejected` | sidecar_base_symlink_cannot_redirect_reads_outside_project |
| `entry_sidecar_matches_embedded_inventory` | synthetic_inventory_has_one_consistent_local_checksum_map |
| `entry_sidecar_redefinition_rejected` | checksum_map_must_match_the_embedded_snapshot_inventory |
| `entry_snapshot_traversal_rejected_before_archive` | invalid_snapshot_path_fails_before_closure_archive_creation |
| `entry_zero_boolean_counter_rejected` | boolean_values_cannot_masquerade_as_zero_integer_counts |
| `extra_commit_after_acceptance` | exact accepted-HEAD binding refuses even a pathless commit after review |
| `failing_gate` | refused_before_reservation_or_call |
| `finish_revalidates_post_audit_observation_artifacts` | finish rechecks both candidates after audit and rejects changed report receipts even with a refreshed final-closure digest |
| `freshness_rederived_from_bound_launch_and_report_identities` | coherent result freshness forgery is rejected when it disagrees with immutable prelaunch and post-wrapper identity receipts |
| `g3_zero_commit_count_rejected` | current_g3_requires_nonempty_segment3_history |
| `historical_private_artifacts_are_not_cache` | only_python_bytecode_cache_paths_are_excluded_from_historical_evidence_identity_checks |
| `immutable_segment_start_anchor` | one_original_start_row_is_required_and_byte_stable |
| `incomplete_git_history_rejected` | shallow_empty_replaced_and_grafted_history_blocked |
| `incomplete_report_before_capture` | actual capture validation rejects a report missing its publication checklist before any capture read or call |
| `invalid_not_started_proof_consumes_slot` | mismatched_proof_fails_closed_to_attempted |
| `invocation_state_call_mapping_accepts_valid_states` | only_proven_no_start_has_zero_calls |
| `mismatched_denominator` | refused_before_reservation_or_call |
| `mismatched_invocation_state_count_rejected` | attempted_and_uncertain_states_require_one_call |
| `missing_gate` | refused_before_reservation_or_call |
| `missing_independent_resume_digest_rejected` | paths_and_self_consistent_sidecars_cannot_establish_trust |
| `missing_invocation_state_rejected` | audit_requires_a_recognized_invocation_state |
| `newest_complete_gate_attempt_selected` | newer_incomplete_attempt_cannot_hide_latest_complete_pair |
| `not_started_attract_refused` | zero_call_cannot_be_eligible |
| `optimized_control_receipt_rejected` | independent acceptance refuses a v2 receipt with optimization level 1 |
| `optimized_self_test_refuses_without_receipt` | `python -O` and `PYTHONOPTIMIZE=1` refuse before receipt, reservation, or production call |
| `old33_34_candidate_artifacts_block_new35_entry` | an inherited33 or34 reservation/attempt marker prevents a fresh35 baseline from hiding consumed state |
| `old34_snapshot_inventory_preserved` | the prospective 86-key inventory retains every original pinned34 snapshot path byte-for-byte |
| `out_of_range_source_demand` | no_protection_handoff_outside_range |
| `partial_interrupted_publication_refused` | incomplete_snapshot_directory_is_preserved_and_never_resumed |
| `positive_fake_call` | one_fake_call_after_durable_marker |
| `post_entry_legacy_candidate_state_rejected` | new 33/34 C49 artifacts are rechecked after C48 pair exists and block readiness |
| `post_reservation_archive_mutation_blocks_wrapper` | bound_archive_revalidated_after_marker_before_process_factory |
| `post_reservation_closure_change_blocks_wrapper` | changed_closure_after_marker_prevents_process_factory |
| `post_review_report_change` | refused_before_reservation_or_call |
| `post_review_source_change` | refused_before_reservation_or_call |
| `postreview_helper_change` | acceptance identity comparison rejects changed helper bytes |
| `postreview_index_change` | acceptance identity comparison rejects a post-review index change |
| `postreview_inventory_change` | acceptance identity comparison rejects changed exact snapshot membership |
| `postreview_report_change` | acceptance identity comparison rejects changed report bytes |
| `pre_entry_not_started_zero_call` | no_marker_recovers_zero_calls |
| `private_artifact_symlink_redirection_rejected` | audit_never_follows_private_artifact_parent_symlinks |
| `private_wrapper_output_mutation_rejected` | changed_stdout_or_stderr_cannot_remain_audited |
| `private_wrapper_outputs_bind_exact_bytes` | audit_checks_both_private_process_output_artifacts |
| `private_write_symlink_redirection_rejected` | private_logs_and_archives_use_rooted_nofollow_directory_handles |
| `production_audit_accepts_appended_c48_demand` | live C48 audit validates archived pre-call receipts, process artifacts, immutable prefix and source-demand row |
| `production_audit_accepts_material_c49_after_c48` | live C49 audit accepts its exact appended row only after the independently audited C48 source demand |
| `production_audit_rejects_marker_without_reservation` | a marker-only launch state blocks zero-call audit success |
| `production_c49_readiness_accepts_material_source_delta` | live C49 readiness revalidates audited C48 receipts and one exact in-scope runtime source delta |
| `production_create_entry_publishes_35_zero_calls` | legacy isolated entry-builder fixture preserves the 05-35 verifier cases; the actual 05-37 capture-to-create path is separately exercised with a real disposable Git root |
| `production_finish_accepts_audited_c48_c49_terminal_sequence` | live finish authenticates final closure, both audits, material C49 repair and terminal C50 R23 no-run with zero production calls |
| `production_finish_rejects_marker_without_pair` | finish refuses to erase an attempted slot when both reservation and result are absent |
| `production_parallel_observers_reserve_and_launch_once` | two processes passed live check/load_pre_call and synchronized at exclusive reservation; one received candidate_reservation_conflict, one synthetic process/result/audit spent one slot, with C1-C47/segment/entry/pin bytes unchanged |
| `production_verify_entry_accepts_receipted_c48_suffix` | live_verifier authenticates original C1-C47 snapshot separately from one valid C48 suffix row |
| `production_verify_entry_rejects_changed_old34_pin` | retained external old34 anchor remains byte-bound after entry publication |
| `production_verify_entry_rejects_mutated_baseline` | live post-append verifier refuses a changed immutable prefix under the original pin |
| `production_verify_entry_rejects_mutated_old34_evidence` | authenticated new35 entry rechecks pinned old34 entry, sidecar and all 74 snapshots |
| `production_verify_entry_rejects_unreceipted_or_reordered_suffix` | live post-append verifier rejects reordered C48/C49 rows even with a valid terminal C50 row |
| `protection_range_handoff` | non_attract_exit_one_and_exact_range |
| `public_history_substitution_rejected` | anchor_binds_C1_to_C47_rows_and_original_segment_start |
| `r17_exact13_signal_cell_bound` | protection_range_signal_required_for_05_13_handoff |
| `r19_exact13_condition_b_signal_bound` | condition_b_signal_required_for_05_13_handoff |
| `removed_expected_test` | refused_before_reservation_or_call |
| `report_freshness_accepts_replacement` | atomic_replacement_recognized |
| `report_freshness_rejects_stale` | unchanged_report_refused |
| `report_status_event_pairing_rejected` | bus-fault and unsupported-opcode statuses require matching event shapes in sanitizer and classifier |
| `sdk_matrix_parser_streams_and_negative_matrix` | two exact stdout controls and separate 8-case stderr summary accepted; 14 duplicate, missing, extra, case, stream, failure, skip, count, encoding and exit mutations refused |
| `sdk_tsan_compile_commands_accepted` | selected_sources_have_target_scoped_instrumentation_and_debug_flags |
| `sdk_tsan_disabled_debug_info_rejected` | later_debug_disable_flag_cannot_cancel_selected_compile_symbols |
| `sdk_tsan_disabled_instrumentation_rejected` | negative_sanitizer_flags_cannot_cancel_thread_instrumentation |
| `sdk_tsan_frame_pointer_override_rejected` | later_omit_flag_cannot_cancel_frame_pointer_retention |
| `sdk_tsan_global_c_flags_rejected` | instrumentation_remains_target_scoped |
| `sdk_tsan_last_runtime_cpp_optimization_rejected` | later_O0_or_O2_cannot_override_runtime_CPP_O1 |
| `sdk_tsan_missing_debug_flag_rejected` | selected_compile_commands_must_retain_debug_symbols |
| `sdk_tsan_missing_instrumentation_rejected` | compile_database_must_show_thread_sanitizer_flags |
| `sdk_tsan_runtime_cpp_o1_missing_rejected` | runtime_cpp_keeps_the_configured_o1_compile_evidence |
| `sealed36_actual_parser_failures_reproduced` | authenticated prior attempt reproduces 5 old CTest refusals and one old matrix refusal; corrected parser accepts all with 64/64 bound logs and enumerations 67,54,67,54,19 |
| `source_demand_missing_raw_report_rejected` | source_demand_cannot_be_audited_without_its_raw_report |
| `source_demand_raw_report_digest_mismatch_rejected` | raw_diagnostic_digest_must_match_the_private_artifact |
| `source_demand_raw_report_identity_accepted` | C48_demand_requires_the_exact_private_producer_report |
| `stale_acceptance_before_capture` | actual capture validation refuses an acceptance bound to a different HEAD |
| `stale_audit_result_receipt_rejected` | finish_refuses_audit_for_changed_result |
| `stale_closure` | refused_before_reservation_or_call |
| `stale_helper_identity_rejected` | coordinator_anchor_binds_final_reviewed_helper_bytes |
| `symlinked_not_started_proof_cannot_clear_attempt` | a symlinked zero-call proof cannot override an attempted marker or reduce the consumed slot |
| `synthetic_create_pin_verify_zero_calls` | exclusive_publication_and_independent_digest_verify_without_guest_calls |
| `synthetic_generated_snapshot_artifacts_match_captured_bytes` | index_and_public_history_snapshots_derive_from_the_same_captured_inputs |
| `uncertain_attract_halted` | spent_slot_needs_actual_invocation |
| `uncertain_entry_consumes_slot` | interrupted_marker_recovers_one_fake_slot |
| `unknown_invocation_state_rejected` | unrecognized_state_cannot_bypass_native_call_accounting |
| `unrelated_path_substitution_rejected` | coordinator_anchor_binds_preexisting_unrelated_bytes |
| `valid_not_started_proof_overrides_attempt_marker` | durable_wrapper_error_proves_child_not_entered |
| `wrapper_collection_error_consumes_slot` | only_precreation_oserror_proves_zero_native_entry |
| `wrong_capture_digest` | actual production validator rejects a capture whose external literal digest does not match its bytes |
| `wrong_reviewer_identity` | malformed or missing reviewer provenance is rejected before capture |
| `zero_denominator` | refused_before_reservation_or_call |

The retained production controls exercise exclusive entry creation and verification, capture/report/helper/index/inventory freshness, pre-call gate validation, C48 append/audit, material C49 readiness/audit, terminal finish, source and compile-evidence validation, exact 13-predicate signal binding, and conservative C50 R23 handling. A disposable two-process race sent both observers through live `check_candidate`/`load_pre_call` to the exclusive reservation boundary: one received `candidate_reservation_conflict`, one made one synthetic launch/result/audit, and the shared slot was counted once. The race preserved the original C1–C47 prefix, segment start, entry, and pin bytes. The production-path tests used synthetic roots and fake process seams; they are not native qualification calls.

## Exact 32-Command Gate Contract

The full ordered command vector, per-command argv hashes, exact enumerations, and aggregate argv identity are retained in the ignored machine contract for independent inspection. The public report omits machine-local absolute paths and private media/diagnostic values. The exact aggregate argv SHA-256 is `6c27fd8d46b3041270ef4cc8343761b9d6730b6a85687078c9e0d4b50dc80b21`. The canonical G3 vector is extracted from the unique `ORIGINAL_G3_START` automated block in `05-28-PLAN.md`; its source and hash checks remain the same.

The ordered record names are:

| Ordered record | Public vector / source |
| --- | --- |
| `owned_debug_configure` | `cmake --preset owned-debug` |
| `owned_debug_build` | `cmake --build --preset owned-debug` |
| `sdk_debug_configure` | `cmake --preset sdk-debug` |
| `sdk_debug_build` | `cmake --build --preset sdk-debug` |
| `owned_asan_ubsan_configure` | `cmake --preset owned-asan-ubsan` |
| `owned_asan_ubsan_build` | `cmake --build --preset owned-asan-ubsan` |
| `sdk_asan_ubsan_configure` | `cmake --preset sdk-asan-ubsan` |
| `sdk_asan_ubsan_build` | `cmake --build --preset sdk-asan-ubsan` |
| `sdk_tsan_configure` | `cmake --preset sdk-tsan` |
| `sdk_tsan_build` | `cmake --build --preset sdk-tsan` |
| `qualifier_freshness` | `python3 tools/mvs/qualify_local_boot.py --check-fresh` |
| `owned_inventory_check` | `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` |
| `owned_inventory_self_test` | `python3 tools/owned_cpu/inventory.py self-test --build-dir build/owned-debug` |
| `owned_debug_ctest_enumeration` | `ctest --preset owned-debug --show-only=json-v1 --no-tests=error` |
| `owned_debug_ctest` | `ctest --preset owned-debug --output-on-failure --no-tests=error` |
| `sdk_debug_ctest_enumeration` | `ctest --preset sdk-debug --show-only=json-v1 --no-tests=error` |
| `sdk_debug_ctest` | `ctest --preset sdk-debug --output-on-failure --no-tests=error` |
| `sdk_matrix_evidence` | `python3 tests/sdk/test_matrix_evidence.py` |
| `sdk_evidence_all` | `python3 tests/sdk/test_evidence.py --all` |
| `source_rows` | `python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S25,S25b,S25c,S25d,S25e,S25x,S25y,S25z,S26` |
| `z80_source` | `python3 tests/chips/check_z80_source.py` |
| `owned_asan_ubsan_ctest_enumeration` | `ctest --preset owned-asan-ubsan --show-only=json-v1 --no-tests=error` |
| `owned_asan_ubsan_ctest` | `ctest --preset owned-asan-ubsan --output-on-failure --no-tests=error` |
| `sdk_asan_ubsan_ctest_enumeration` | `ctest --preset sdk-asan-ubsan --show-only=json-v1 --no-tests=error` |
| `sdk_asan_ubsan_ctest` | `ctest --preset sdk-asan-ubsan --output-on-failure --no-tests=error` |
| `sdk_tsan_ctest_enumeration` | `ctest --preset sdk-tsan -R '^(mvs_|z80_admission|ym2610_admission|runtime_writable_storage)' --show-only=json-v1 --no-tests=error` |
| `sdk_tsan_ctest` | `ctest --preset sdk-tsan -R '^(mvs_|z80_admission|ym2610_admission|runtime_writable_storage)' --output-on-failure --no-tests=error` |
| `sdk_tsan_compile_commands` | `python3 -I -c` compile-evidence probe bound to the active helper; the machine-local helper argument remains in the bound contract. |
| `docs_gate` | `python3 tools/verify_playable.py --check-docs` |
| `security_consistency` | `python3 tests/tools/check_security_register.py first-playable-game --phase 05` |
| `public_content` | `python3 -I tools/public_content.py --root . --history-revision HEAD` |
| `current_g3` | Exact vector from the unique `ORIGINAL_G3_START` block in `05-28-PLAN.md`; its private inputs remain in the bound machine contract. |

The CTest `--show-only=json-v1 --no-tests=error` enumerations precede each CTest execution. The SDK TSAN lanes use the existing exact filter `^(mvs_|z80_admission|ym2610_admission|runtime_writable_storage)`. No argv, gate order, timeout, owner, or candidate allowance was broadened. Actual long configure/build/CTest gates remain downstream of independent acceptance, capture, publication, pin, and a passing zero-call entry check.

## Current CTest Inventories and SDK Denominators

Fresh current-build-directory enumeration produced 67 owned-debug tests, 54 SDK-debug tests, 67 owned-asan-ubsan tests, 54 SDK-asan-ubsan tests, and 19 SDK-TSAN tests. The debug and sanitizer inventories match within their owned and SDK groups; the SDK-TSAN filter yields its own exact 19-name set. These are enumeration results only; the five full CTest lanes were not run in this handoff.

**owned-debug and owned-asan-ubsan (67 each):**

`ym2610_admission, public_guest_contract, public_guest_trace, public_guest_negative_left, public_guest_negative_none, libretro_callback, mvs_synthetic_trace, mvs_media_contract, mvs_import_contract, mvs_failure_diagnostics, mvs_import_mutation, mvs_callback_contract, mvs_boot_checkpoint, mvs_attract_predicate, mvs_board_behavior, mvs_import_fuzz_corpus, z80_admission_contract, z80_admission_mutation_cycle, z80_admission_mutation_bus, z80_admission_mutation_irq, z80_admission_mutation_continuation, z80_admission_mutation_instance, sdk_diagnostic, sdk_lifecycle, sdk_media, sdk_faults, sdk_run, sdk_mutation_media, sdk_mutation_sequence, sdk_mutation_minimizer, sdk_controls, sdk_isolation, sdk_cold, sdk_host_closure, sdk_fixture_write, sdk_provenance, sdk_package_build_static, sdk_package_build_shared, sdk_package_consumers_static, sdk_package_consumers_shared, sdk_package_docs_static, sdk_package_docs_shared, sdk_package_docs_readme, sdk_package_capabilities, qualification_private_paths, qualification_runner, qualification_independent_review, qualification_check_package, qualification_frontend_smoke, planning_security_register_consistency, planning_security_register_mutations, runtime_writable_storage, runtime_host_source_audit, runtime_writable_storage_audit, owned_cpu_negative, owned_cpu_isolation_negative, owned_cpu_diagnostic, owned_cpu_semantics, owned_cpu_timing, owned_cpu_timing_negative, owned_cpu_unsupported_negative, owned_cpu_isolation, owned_cpu_cold, owned_cpu_faults, owned_cpu_state, owned_cpu_inventory, owned_cpu_inventory_check`

**sdk-debug and sdk-asan-ubsan (54 each):**

`ym2610_admission, public_guest_contract, public_guest_trace, public_guest_negative_left, public_guest_negative_none, libretro_callback, mvs_synthetic_trace, mvs_media_contract, mvs_import_contract, mvs_failure_diagnostics, mvs_import_mutation, mvs_callback_contract, mvs_boot_checkpoint, mvs_attract_predicate, mvs_board_behavior, mvs_import_fuzz_corpus, z80_admission_contract, z80_admission_mutation_cycle, z80_admission_mutation_bus, z80_admission_mutation_irq, z80_admission_mutation_continuation, z80_admission_mutation_instance, sdk_diagnostic, sdk_lifecycle, sdk_media, sdk_faults, sdk_run, sdk_mutation_media, sdk_mutation_sequence, sdk_mutation_minimizer, sdk_controls, sdk_isolation, sdk_cold, sdk_host_closure, sdk_fixture_write, sdk_provenance, sdk_package_build_static, sdk_package_build_shared, sdk_package_consumers_static, sdk_package_consumers_shared, sdk_package_docs_static, sdk_package_docs_shared, sdk_package_docs_readme, sdk_package_capabilities, qualification_private_paths, qualification_runner, qualification_independent_review, qualification_check_package, qualification_frontend_smoke, planning_security_register_consistency, planning_security_register_mutations, runtime_writable_storage, runtime_host_source_audit, runtime_writable_storage_audit`

**sdk-tsan (19):**

`ym2610_admission, mvs_synthetic_trace, mvs_media_contract, mvs_import_contract, mvs_failure_diagnostics, mvs_import_mutation, mvs_callback_contract, mvs_boot_checkpoint, mvs_attract_predicate, mvs_board_behavior, mvs_import_fuzz_corpus, z80_admission_contract, z80_admission_mutation_cycle, z80_admission_mutation_bus, z80_admission_mutation_irq, z80_admission_mutation_continuation, z80_admission_mutation_instance, runtime_writable_storage, runtime_writable_storage_audit`

`MvsLaneTests` currently contains these eight discovered cases: `test_debug_build_rebuilds_mvs_importer_before_identity_capture`, `test_mvs_collector_rejects_importer_substitution_during_ctest`, `test_mvs_importer_source_closure_is_in_sdk_identity`, `test_mvs_lane_registered_exact_inventory`, `test_mvs_lane_rejects_omitted_failure_diagnostics`, `test_mvs_lane_requires_matching_importer_identity`, `test_public_identity_binds_windows_importer_and_zlib_mutations`, and `test_z80_headers_are_hashed_and_in_dirty_pathspec`. The all-evidence producer's observed denominator was 28 cases / 66 assertions.

## Build Instrumentation and Source/Claim Evidence

The current SDK-TSAN compiler database has 58 entries and passed the production instrumentation validator. Its required target counts are `glueyneo.dir=9`, `glueyneo_storage_audit.dir=9`, `glueyneo_test.dir=9`, `mvs_test.dir=1`, `ym2610_admission_test.dir=1`, and `z80_admission_test.dir=2`. The selected entries retain thread sanitizer flags, debug symbols, and frame pointers; runtime C++ entries retain the configured `-O1` evidence (12 entries). The SDK-debug compiler database currently has 49 entries.

The `sdk-tsan` and `sdk-asan-ubsan` presets set `CMAKE_EXPORT_COMPILE_COMMANDS=ON`; `CMakeLists.txt` also enables it when the SDK sanitizer mode is not `NONE`. The `sdk-debug` preset does not set that variable. Its current local cache records `CMAKE_EXPORT_COMPILE_COMMANDS:UNINITIALIZED=ON` and the 49-entry database exists. This segment made no tracked build-configuration change and does not claim that a fresh SDK-debug build directory exports a compiler database. The exact current compiler database identities are private machine evidence.

Current cheap source/claim preflight checks passed on pre-report base HEAD `bb3d2c0b89f1ed2c3739e58b46a90cfeac6c808a`: qualifier freshness; owned inventory check and self-test; SDK matrix evidence; SDK all-evidence producer; source-row validation (141 rows); Z80 source admission; documentation checks; security-register consistency; public-content scan; and canonical G3. The Z80 input remains pinned to revision `9e88298ce56319953ac7a43213a1120359f7a3a6`, source SHA-256 `6ca70ffd91b1bdbaf00f7a41e7092b326145fd1c95dcdd7bb01183370de734f3`, with its declared source closure and notice/state inventory present. The refreshed G3 aggregate was 241 segment-3 commits, 196 media digests, 49 media names, and zero guest PCs, with no findings. Per-command stdout/stderr identities remain in current private evidence. No private media values or guest diagnostics are reproduced here.

The security checker passed without changing security rows or statuses. The 149 inherited rows retain 112 closed, 32 high-open, and five medium-open statuses; four proposed 05-37 high threats remain open, for 153 total rows, 112 closed, 36 high-open, and five medium-open. Prose in this report does not close a threat. All 13 existing 05-13 acceptance predicates and their route-specific signal controls remain unchanged.

## 05-37 Snapshot Inventory

The current prospective snapshot enumeration contains 86 exact keys with keyset SHA-256 `36dc75db41faaf45685ad125b2e7fb05a65ed5311a0d191e4b9c7e497a37d26b`. It retains the prior 05-34 inventory and includes the current 05-37 plan, check, and this review report. This is the current enumerated count; it does not reuse a historical asserted count. The full key list remains in private machine evidence so local/private members are not exposed in this tracked report.

The pre-correction preservation map passed its read-only verification and records 528 prior private artifacts, three external references, and four preexisting unrelated paths, including the prior state snapshot. The three unrelated initial workspace files still match their supplied SHA-256 map (3/3). The coordinator's committed state transition sets Plan 37 to `executing`; no further state or roadmap edits were made in this handoff.

## Mutation Graph and Conditional Scope

The publication and observation graph remains: complete helper/report/control/argv/inventory evidence → fresh independent acceptance bound to committed HEAD/tree/index and exact report/helper/inventory → coordinator capture → foreground publisher terminal return → parent-side independent publication verification and pin → fresh continuation with literal anchor path/digest → zero-call `entry-check` → actual full gates and independent gate review → C48 check/observe/audit once → only a material source-qualified repair may enable C49 → C49 audit and final independent review/finish. Missing or stale acceptance, incomplete report, changed identity, failed gate, or uncertain publication stops before the dependent action. This segment stopped before the first arrow's independent acceptance.

The plan retains its 14 tracked-path ceiling. The five conditional primary repair paths are `experiments/owned_cpu/cpu.c`, `tests/owned_cpu/test_semantics.c`, `src/instance.c`, `src/mvs/mvs_bus.c`, and `tests/mvs/test_mvs.c`. The five nonplanning consequences are `experiments/owned_cpu/state-inventory.json`, `experiments/owned_cpu/source-manifest.json`, `tests/owned_cpu/ORACLE.md`, `experiments/owned_cpu/SUBSET.md`, and `docs/rights-inventory.md`. The four current evidence paths are `05-VALIDATION.md`, `05-GAP-LEDGER.md`, `05-SECURITY.md`, and `05-37-REVIEW.md`. The five primaries and five consequences are conditional on one demonstrated CPU or board demand; zero-call or no-repair branches omit unused paths. No source or consequence path changed in this handoff. An excluded path, second repair, new module, dependency, or widened allowance is a halt condition.

## Preservation and Limitations

All previous 33–36 entries, helpers, snapshots, receipts, pins, and failed attempts remain preserved. The helper correction is limited to the demonstrated CTest parsing seam, matrix stdout/stderr plumbing, the 37 namespace binding, and the optimized self-test refusal and receipt contract. No dependency, public API, ABI, source behavior, timing behavior, requirement status, or selected-game claim changed. The private self-test receipt advanced to schema v2. The active helper and machine evidence remain ignored and local; no private path, media identity, ROM/BIOS content, or raw diagnostic enters this report.

Evidence limits are explicit: the RED replay uses actual sealed 05-36 output bytes; GREEN uses the corrected parser against those bytes and the production collector with synthetic command seams; production lifecycle/race controls use disposable roots and fake process execution; current source/claim probes are read-only; and no actual long 32-command gate run has happened. Capture, publication, pin, full gates, native calls, C48/C49 reservation, and observed guest progress are all still pending their later gates.

## Pre-Capture Publication Checklist

| Requirement | Result at this handoff |
| --- | --- |
| Actual sealed 05-36 parser RED, with assertion-level nonzero evidence | Reproduced: six target failures (five CTest, one matrix), exit 1 |
| Corrected parser accepts actual sealed CTest and matrix streams | Passed for all five CTest lanes and the matrix; all 64 source stream hashes verified |
| Strict parser mutations | Passed: 23 CTest and 14 matrix negative controls |
| Retained control set | Passed: 149/149 names from the preceding receipt preserved, including 146/134/112 ancestry; two BR-01 controls added; 151 total |
| Production 32-record collector/receipt/load/check lifecycle and race controls | Passed through disposable production paths; zero real calls/reservations |
| Exact argv, enumerations, denominators, compiler instrumentation, source/claim probes | Captured in current private machine evidence; results and nonprivate counts recorded above |
| Prior artifacts and unrelated workspace identities | Passed read-only preservation verification; unrelated set matches 3/3 |
| Independent acceptance/capture/publication/pin/entry-check | Pending parent coordinator actions; none occurred in this segment |
| Actual full gate run and selected observation | Pending downstream Task 2/3 gates; C48/C49 remain unspent |

Before any capture/publication/pin, a fresh independent reviewer must inspect this complete committed report, the exact helper bytes, the private control and RED evidence, the exact planned argv vectors, the 86-key inventory, and the retained 05-13 contract. Acceptance must bind the exact accepted HEAD, raw tree, full index, report, helper, inventory, private controls, and reviewer provenance with zero blocking findings. The coordinator then captures those exact identities. A fresh foreground publisher must return terminally before the coordinator independently verifies the publication and creates the external anchor. A fresh continuation receives literal anchor values and runs `entry-check` with zero calls before any full gate or observation. A changed report, helper, index, inventory, or extra commit requires fresh complete review and acceptance before a replacement capture.

## Terminal Handoff State

`READY_FOR_FRESH_REVIEW` — Task 1 parser and BR-01 repairs, preserved-history controls, current enumeration/source probes, and the complete pre-capture report are ready for a fresh independent review after this report is committed. No acceptance, capture, entry, pin, or anchor value exists from this segment. C48/C49 remain unspent; downstream 05-28/13/15/16/17 remain held; Phase 05 remains incomplete.

## Execution Addendum — Independent Pre-Gate Block and Zero-Call Halt — 2026-10-16

The foreground publisher returned terminally, the coordinator independently verified the published entry and delivered the literal external anchor to this fresh continuation, and the bound `entry-check` passed with zero calls. Before any full gate, a fresh independent review of the exact accepted helper/report/argv/inventory found one blocking parser gap: `parse_ctest_result` ignores unmatched trailer lines, so otherwise passing rows and a 100-percent summary can still be accepted when followed by `The following tests FAILED:` and a failed-test listing. That contradicts the plan's requirement to reject conflicting output. The independent verdict is **BLOCK**. No helper, report, pin, or historical artifact was changed to mask or republish this finding.

Because the current authorization forbids a new helper publication or pin, the 32-command full gate was not started. The actual bound `check C48` failed closed with `complete_gate_receipt_missing`; the subsequent actual `audit C48` reported no reservation and zero native calls. No candidate artifacts or ledger row were created. C48 remains unspent; C49 and C50 remain unattempted. The pre-call stop is auditable and the only supported route is `halt`, with 28/13/15/16/17 held.

| Execution check | Actual result |
| --- | --- |
| Publisher → parent verification/pin → fresh continuation | Completed in the required order; literal external anchor was used without repeating its private value here |
| Bound zero-call `entry-check` | Passed; historical C47 provenance remains UNKNOWN |
| Fresh independent pre-gate review | BLOCK: contradictory CTest failure trailer can pass despite successful rows and summary |
| Full 32-command gate | Not run because the accepted helper failed the required review and no new publication/pin is authorized |
| Actual `check C48` / `audit C48` | `complete_gate_receipt_missing`; then `no reservation; native calls: 0` |
| C48/C49/C50, guest result, repair | C48 unspent; C49/C50 unattempted; no guest result or repair |
| Final disposition | Halt; no route to 05-28 and no requirement completion |

This finding requires a narrowly corrected helper, meaningful production-parser regression coverage, fresh independent report acceptance, and a newly authorized prospective publication before any future full gate. The existing accepted entry and pin remain immutable. No selected-game, original-hardware, audible-game, or app acceptance is inferred.

### Post-halt closeout checks

After the halt records were committed, the final closeout checks passed before this independent final review:

| Command | Result |
| --- | --- |
| `python3 local/qualification/05-33-control.py self-test` | Passed 151 controls; zero production native calls; the standard ignored self-test receipt was written |
| `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` | Passed: 31 owned fields, 10 compiled source files, zero runtime mutable globals, zero callback owner mutations |
| `python3 tools/owned_cpu/inventory.py self-test --build-dir build/owned-debug` | Passed missing/extra fields, stale hashes, hidden globals, and callback-owner mutation refusals |
| `python3 tools/verify_playable.py --check-docs` | Passed the Phase 04 documentation gate |
| `python3 tests/tools/check_security_register.py first-playable-game --phase 05` | Passed register consistency; 36 blocking open threats remain; no require-closed acceptance claimed |
| `python3 -I tools/public_content.py --root . --history-revision HEAD` | Passed with no findings |

These checks validate the recorded halt and current source/documentation state only. They do not replace the unrun 32-command full gate, independent pre-call acceptance, or any selected observation.
