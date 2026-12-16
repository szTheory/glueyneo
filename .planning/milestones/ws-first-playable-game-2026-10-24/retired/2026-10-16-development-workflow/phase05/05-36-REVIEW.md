# Phase 05-36 Pre-Capture Review

## TDD RED — prospective snapshot inventory

- **Target:** `test_entry_snapshot_inventory_binds_current_review`
- **Command:** `python3 -I local/qualification/05-36-preflight/test_inventory.py`
- **Expected:** The prospective snapshot inventory includes the current 05-36 review report.
- **Observed:** The prior helper inventory omitted the 05-36 review report; the target unittest failed its assertion (exit 1).
- **Evidence:** The unchanged unittest output and machine-classified record remain in ignored local qualification evidence. `gsd_run check tdd-red-evidence` returned `RED_EVIDENCE_OK` (`target_test_failed`); semantic inspection confirmed the target executed and failed on the missing required member.

## TDD GREEN and Negative Controls

The original prospective-inventory test now passes: `python3 -I local/qualification/05-36-preflight/test_inventory.py` reports one passing test and confirms that the current review report is in the exact 05-36 snapshot inventory. The final helper self-test also passes all 146 required names. Actual `validate_parent_capture` controls reject missing/incomplete/stale acceptance and a wrong external capture digest before capture is accepted. Separate live `validate_review_acceptance` identity-mutation controls reject report/helper/inventory/index drift, a pathless post-review commit, and malformed reviewer provenance. The actual accepted-current-HEAD path reaches disposable entry creation, entry verification, and finish with zero native calls.

## Historical 05-35 Chronology

Plan 05-35 preserved useful lifecycle evidence but halted before accepting any task (0/3). Its 134-control run retained all 112 prior names, and its real entry-check passed before long gates. A fresh independent reviewer then found CR-PRECALL-01: the report committed before publication omitted the required RED/GREEN record, named mutation outcomes, production-path reachability, and planned gate argument review. The old 05-35 entry, sidecar, 79 snapshots, helper, and external pin remain immutable historical evidence. C47 remains the last observation; C48/C49 remain unspent; total 50, MAX_RUN_CHUNKS 256, and C50 R23 no-run remain unchanged. Historical C47 cause/provenance and both archive causes remain UNKNOWN.

## 05-34 Payload RED Limitation

The retained RED receipt records `entry_current_identity_mismatch` from the archived pinned 05-34 payload verifier when a synthetic authenticated C48 suffix is added to the unchanged C1..C47 prefix. This is a payload-validator reproduction; it is not an end-to-end 05-34 guest attempt. The independent lifecycle reviewer read the helper and fixture receipt and did not execute gates or selected calls.

## Control Results

The final helper self-test passed **146 unique named controls** with zero production candidate reservations and zero production native calls. The final set retains all 134 names from the latest passed 05-35 receipt and all 112 names from the latest passed 05-34 receipt. Each outcome below is taken from the latest final helper self-test receipt generated after this report content is frozen; the parallel observer row records the two-process production-path race in a disposable root. The private receipt is bound by the independent acceptance.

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
| `old33_34_candidate_artifacts_block_new35_entry` | an inherited33 or34 reservation/attempt marker prevents a fresh35 baseline from hiding consumed state |
| `old34_snapshot_inventory_preserved` | the prospective 79-key inventory retains every original pinned34 snapshot path byte-for-byte |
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
| `production_create_entry_publishes_35_zero_calls` | legacy isolated entry-builder fixture preserves the 05-35 verifier cases; the actual 05-36 capture-to-create path is separately exercised with a real disposable Git root |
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
| `sdk_tsan_compile_commands_accepted` | selected_sources_have_target_scoped_instrumentation_and_debug_flags |
| `sdk_tsan_disabled_debug_info_rejected` | later_debug_disable_flag_cannot_cancel_selected_compile_symbols |
| `sdk_tsan_disabled_instrumentation_rejected` | negative_sanitizer_flags_cannot_cancel_thread_instrumentation |
| `sdk_tsan_frame_pointer_override_rejected` | later_omit_flag_cannot_cancel_frame_pointer_retention |
| `sdk_tsan_global_c_flags_rejected` | instrumentation_remains_target_scoped |
| `sdk_tsan_last_runtime_cpp_optimization_rejected` | later_O0_or_O2_cannot_override_runtime_CPP_O1 |
| `sdk_tsan_missing_debug_flag_rejected` | selected_compile_commands_must_retain_debug_symbols |
| `sdk_tsan_missing_instrumentation_rejected` | compile_database_must_show_thread_sanitizer_flags |
| `sdk_tsan_runtime_cpp_o1_missing_rejected` | runtime_cpp_keeps_the_configured_o1_compile_evidence |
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

## Production Lifecycle and Seams

The active private helper is `local/qualification/05-33-control.py`; its prospective namespace is 05-36. Production `validate_parent_capture`, `create_entry`, `verify_entry`, `closure_manifest`, `run_gates`, `load_pre_call`, `check_candidate`, `observe`, `audit`, C49 readiness, and `finish` own their real ordering and receipt checks. The acceptance validator binds the independently reviewed report, exact HEAD/tree/index, helper bytes, and enumerated snapshot inventory. The external capture path and digest arrive only from the coordinator after acceptance; the helper discovers neither from local artifacts. Disposable controls exercise a real validator in an actual temporary Git root. Gate and qualifier process seams stay synthetic; no real reservation or selected call is authorized here.

The pre-existing 35 helper, entry, sidecar, 79 snapshots, pin, and older 33/34 bindings are byte-checked from the execution-time preservation map. That map covers 305 prior private artifacts, three external references, and four unrelated user/parent paths. It is local-only evidence.

## Planned Gate Commands and Enumerated Test Names

Exact planned cumulative setup and gate argv from the inherited 05-36 full-gate contract:


```sh
cmake --preset owned-debug; cmake --build --preset owned-debug; ctest --preset owned-debug --output-on-failure --no-tests=error; python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug; python3 tools/owned_cpu/inventory.py self-test --build-dir build/owned-debug.
```

```sh
cmake --preset sdk-debug; cmake --build --preset sdk-debug; ctest --preset sdk-debug --output-on-failure --no-tests=error; python3 tests/sdk/test_matrix_evidence.py; python3 tests/sdk/test_evidence.py --all.
```

```sh
python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S25,S25b,S25c,S25d,S25e,S25x,S25y,S25z,S26; python3 tests/chips/check_z80_source.py; python3 tools/mvs/qualify_local_boot.py --check-fresh.
```

```sh
cmake --preset owned-asan-ubsan; cmake --build --preset owned-asan-ubsan; ctest --preset owned-asan-ubsan --output-on-failure --no-tests=error; cmake --preset sdk-asan-ubsan; cmake --build --preset sdk-asan-ubsan; ctest --preset sdk-asan-ubsan --output-on-failure --no-tests=error.
```

```sh
cmake --preset sdk-tsan; cmake --build --preset sdk-tsan; ctest --preset sdk-tsan -R '^(mvs_|z80_admission|ym2610_admission|runtime_writable_storage)' --output-on-failure --no-tests=error. Preserve actual compile-command instrumentation/-g/-O1 evidence, complete affected real-chip closure and unchanged timeouts. Discover names/counts, do not copy20/20.
```

```sh
python3 tools/verify_playable.py --check-docs; python3 tests/tools/check_security_register.py first-playable-game --phase 05; python3 -I tools/public_content.py --root . --history-revision HEAD; unique exact canonical28G3 extracted below.
```

Canonical G3 argv is the unique `<automated>` command in `05-28-PLAN.md` marked `ORIGINAL_G3_START`. The 05-36 verifier extracts that exact command and executes its `shlex.split` result; the independent reviewer must inspect the same source block and verify the planned argv identity. The public report cites this canonical source instead of duplicating its local input paths or media identities. The exact argv digest is retained only in the private acceptance receipt.

Frozen CTest name inventories from the cheap preflight enumeration:

**owned-debug (67 tests):**
`ym2610_admission, public_guest_contract, public_guest_trace, public_guest_negative_left, public_guest_negative_none, libretro_callback, mvs_synthetic_trace, mvs_media_contract, mvs_import_contract, mvs_failure_diagnostics, mvs_import_mutation, mvs_callback_contract, mvs_boot_checkpoint, mvs_attract_predicate, mvs_board_behavior, mvs_import_fuzz_corpus, z80_admission_contract, z80_admission_mutation_cycle, z80_admission_mutation_bus, z80_admission_mutation_irq, z80_admission_mutation_continuation, z80_admission_mutation_instance, sdk_diagnostic, sdk_lifecycle, sdk_media, sdk_faults, sdk_run, sdk_mutation_media, sdk_mutation_sequence, sdk_mutation_minimizer, sdk_controls, sdk_isolation, sdk_cold, sdk_host_closure, sdk_fixture_write, sdk_provenance, sdk_package_build_static, sdk_package_build_shared, sdk_package_consumers_static, sdk_package_consumers_shared, sdk_package_docs_static, sdk_package_docs_shared, sdk_package_docs_readme, sdk_package_capabilities, qualification_private_paths, qualification_runner, qualification_independent_review, qualification_check_package, qualification_frontend_smoke, planning_security_register_consistency, planning_security_register_mutations, runtime_writable_storage, runtime_host_source_audit, runtime_writable_storage_audit, owned_cpu_negative, owned_cpu_isolation_negative, owned_cpu_diagnostic, owned_cpu_semantics, owned_cpu_timing, owned_cpu_timing_negative, owned_cpu_unsupported_negative, owned_cpu_isolation, owned_cpu_cold, owned_cpu_faults, owned_cpu_state, owned_cpu_inventory, owned_cpu_inventory_check`

**sdk-debug (54 tests):**
`ym2610_admission, public_guest_contract, public_guest_trace, public_guest_negative_left, public_guest_negative_none, libretro_callback, mvs_synthetic_trace, mvs_media_contract, mvs_import_contract, mvs_failure_diagnostics, mvs_import_mutation, mvs_callback_contract, mvs_boot_checkpoint, mvs_attract_predicate, mvs_board_behavior, mvs_import_fuzz_corpus, z80_admission_contract, z80_admission_mutation_cycle, z80_admission_mutation_bus, z80_admission_mutation_irq, z80_admission_mutation_continuation, z80_admission_mutation_instance, sdk_diagnostic, sdk_lifecycle, sdk_media, sdk_faults, sdk_run, sdk_mutation_media, sdk_mutation_sequence, sdk_mutation_minimizer, sdk_controls, sdk_isolation, sdk_cold, sdk_host_closure, sdk_fixture_write, sdk_provenance, sdk_package_build_static, sdk_package_build_shared, sdk_package_consumers_static, sdk_package_consumers_shared, sdk_package_docs_static, sdk_package_docs_shared, sdk_package_docs_readme, sdk_package_capabilities, qualification_private_paths, qualification_runner, qualification_independent_review, qualification_check_package, qualification_frontend_smoke, planning_security_register_consistency, planning_security_register_mutations, runtime_writable_storage, runtime_host_source_audit, runtime_writable_storage_audit`

**owned-asan-ubsan (66 tests):**
`ym2610_admission, public_guest_contract, public_guest_trace, public_guest_negative_left, public_guest_negative_none, libretro_callback, mvs_synthetic_trace, mvs_media_contract, mvs_import_contract, mvs_failure_diagnostics, mvs_import_mutation, mvs_callback_contract, mvs_boot_checkpoint, mvs_attract_predicate, mvs_board_behavior, mvs_import_fuzz_corpus, z80_admission_contract, z80_admission_mutation_cycle, z80_admission_mutation_bus, z80_admission_mutation_irq, z80_admission_mutation_continuation, z80_admission_mutation_instance, sdk_diagnostic, sdk_lifecycle, sdk_media, sdk_faults, sdk_run, sdk_mutation_media, sdk_mutation_sequence, sdk_mutation_minimizer, sdk_controls, sdk_isolation, sdk_cold, sdk_host_closure, sdk_fixture_write, sdk_provenance, sdk_package_build_static, sdk_package_build_shared, sdk_package_consumers_static, sdk_package_consumers_shared, sdk_package_docs_static, sdk_package_docs_shared, sdk_package_docs_readme, sdk_package_capabilities, qualification_private_paths, qualification_runner, qualification_independent_review, qualification_check_package, qualification_frontend_smoke, planning_security_register_consistency, planning_security_register_mutations, runtime_writable_storage, runtime_writable_storage_audit, owned_cpu_negative, owned_cpu_isolation_negative, owned_cpu_diagnostic, owned_cpu_semantics, owned_cpu_timing, owned_cpu_timing_negative, owned_cpu_unsupported_negative, owned_cpu_isolation, owned_cpu_cold, owned_cpu_faults, owned_cpu_state, owned_cpu_inventory, owned_cpu_inventory_check`

**sdk-asan-ubsan (54 tests):**
`ym2610_admission, public_guest_contract, public_guest_trace, public_guest_negative_left, public_guest_negative_none, libretro_callback, mvs_synthetic_trace, mvs_media_contract, mvs_import_contract, mvs_failure_diagnostics, mvs_import_mutation, mvs_callback_contract, mvs_boot_checkpoint, mvs_attract_predicate, mvs_board_behavior, mvs_import_fuzz_corpus, z80_admission_contract, z80_admission_mutation_cycle, z80_admission_mutation_bus, z80_admission_mutation_irq, z80_admission_mutation_continuation, z80_admission_mutation_instance, sdk_diagnostic, sdk_lifecycle, sdk_media, sdk_faults, sdk_run, sdk_mutation_media, sdk_mutation_sequence, sdk_mutation_minimizer, sdk_controls, sdk_isolation, sdk_cold, sdk_host_closure, sdk_fixture_write, sdk_provenance, sdk_package_build_static, sdk_package_build_shared, sdk_package_consumers_static, sdk_package_consumers_shared, sdk_package_docs_static, sdk_package_docs_shared, sdk_package_docs_readme, sdk_package_capabilities, qualification_private_paths, qualification_runner, qualification_independent_review, qualification_check_package, qualification_frontend_smoke, planning_security_register_consistency, planning_security_register_mutations, runtime_writable_storage, runtime_host_source_audit, runtime_writable_storage_audit`

**sdk-tsan (19 tests):**
`ym2610_admission, mvs_synthetic_trace, mvs_media_contract, mvs_import_contract, mvs_failure_diagnostics, mvs_import_mutation, mvs_callback_contract, mvs_boot_checkpoint, mvs_attract_predicate, mvs_board_behavior, mvs_import_fuzz_corpus, z80_admission_contract, z80_admission_mutation_cycle, z80_admission_mutation_bus, z80_admission_mutation_irq, z80_admission_mutation_continuation, z80_admission_mutation_instance, runtime_writable_storage, runtime_writable_storage_audit`

Current helper gate-command order:

`owned_debug_configure, owned_debug_build, sdk_debug_configure, sdk_debug_build, owned_asan_ubsan_configure, owned_asan_ubsan_build, sdk_asan_ubsan_configure, sdk_asan_ubsan_build, sdk_tsan_configure, sdk_tsan_build, qualifier_freshness, owned_inventory_check, owned_inventory_self_test, owned_debug_ctest_enumeration, owned_debug_ctest, sdk_debug_ctest_enumeration, sdk_debug_ctest, sdk_matrix_evidence, sdk_evidence_all, source_rows, z80_source, owned_asan_ubsan_ctest_enumeration, owned_asan_ubsan_ctest, sdk_asan_ubsan_ctest_enumeration, sdk_asan_ubsan_ctest, sdk_tsan_ctest_enumeration, sdk_tsan_ctest, sdk_tsan_compile_commands, docs_gate, security_consistency, public_content, current_g3`

The next fresh continuation uses `python3 local/qualification/05-33-control.py entry-check --anchor-path "$GN_P0536_ANCHOR_PATH" --anchor-sha256 "$GN_P0536_ANCHOR_SHA256"` before any long gate. C48/C49 commands retain both existing anchor arguments. The exact CTest names are checked against fresh `--show-only=json-v1` enumeration at gate time; this list is planning evidence, not a full gate result.

Cheap preflight outcomes: 141 source rows; inventory check and inventory self-test passed; docs, security consistency, qualifier freshness, Z80 source, public-content/history, and canonical 28-G3 passed. The five CTest enumerations yielded 67/54/66/54/19 names. These checks do not establish runtime/sanitizer, selected-game, hardware, app, or audible-game acceptance.

## Inventory and Mutation Graph

Prospective entry snapshot inventory explicitly enumerates 82 members, including the current 05-36 plan, check, and report while retaining the old 05-35 plan/report and prior 33/34 evidence. Its sorted keyset identity is `181bdb90b13a36f4d067b8c6f0d4393751e57f4d224082b1d25b70b71bb2aef8`. The entry sidecar binds each exact member and the entry document.

Publication order: complete report and helper → commit → fresh independent acceptance of exact HEAD/tree/index/report/helper/inventory/control receipt/argv → coordinator capture with no intervening mutation → publisher’s exclusive entry/sidecar/snapshot publication → terminal publisher return → independent coordinator verification/pin → fresh continuation with literal external capture and anchor values → real zero-call entry-check.

Before C48, the accepted report, helper, report publication bytes, HEAD/index, source/input identities, historical rows, segment start, and unrelated-path map are frozen. Candidate gate and independent receipt files are exact private exclusions to avoid digest recursion. C49 is permitted only after one material source-qualified repair, with only the declared primary and consequence paths. Final review is a single exact excluded private receipt created after all tracked closeout and self-test work.

## Scope and Consequences

Task1 owns only the ignored helper and this report. The plan declares 14 paths in `files_modified`: five possible primary source/test paths, five source/state/oracle/subset/rights consequences, and four current evidence paths, including this review. The standard 05-36-SUMMARY is separately required by the output contract and is outside that 14-path declaration. Zero-call/no-repair execution does not touch conditional source paths. No second repair, new module, ABI, dependency, schema, or additional optional path is authorized. MEDIA-02 remains Complete; MEDIA-03, MEDIA-04, and GAME-02 remain Pending under their existing owners. No selected-game acceptance is inferred from synthetic evidence.

## Independence and Limitations

The final helper self-test passed 146 controls, including live actual-capture validation in a disposable Git root and the synchronized two-observer exclusive-reservation race. The named race produced one synthetic reservation, launch, result, audit and spent-slot append, plus an independently observed loser refusal; no production reservation or native call occurred. A fresh independent reviewer accepted the complete report and helper identities before the coordinator captured them. The publisher returned terminal, the coordinator independently verified and pinned the publication, and the fresh continuation passed the actual zero-call entry-check. The live C48 full-gate attempt later failed closed; no C48 pre-call review receipt, reservation, or native call was created. See the dated execution disposition below.

## Publication Checklist

- [x] All 146 named controls pass with unique outcomes; all 134 05-35 and 112 05-34 names remain.
- [x] Actual `validate_parent_capture` Git-root controls reject missing/incomplete/stale acceptance and an incorrect external capture digest before capture is accepted. Separate live `validate_review_acceptance` identity-mutation controls reject helper/report/inventory/index drift, pathless post-review commits, and malformed reviewer identity.
- [x] Actual disposable production entry and finish path succeeds with zero calls/reservations; two production observers race at the exclusive reservation boundary with exactly one reservation/launch/spent slot and an explicit loser refusal.
- [x] A fresh independent reviewer accepted the exact committed HEAD, raw tree, index, report, helper, inventory, control receipt, and planned argv before capture.
- [x] Coordinator captured only after acceptance; publisher returned terminal before independent pin; fresh continuation received the literal capture/anchor values and passed entry-check.
- [x] Historical C1..C47, segment, prior entries/pins, C48/C49 budget, C50 R23 no-run, and unrelated user/parent edits remain unchanged in the preservation checks.

## Plan 05-36 execution disposition — C48 pre-call gate stop — 2026-10-16

The real C48 full-gate attempt ran all 32 required commands against the pinned
closure and left that closure unchanged. Twenty-six gate records passed. Six
records were rejected by the helper's result parsers despite successful
underlying test processes: the five Debug/ASan/UBSan/TSan CTest runs exited 0
and marked every enumerated test Passed, but the helper retained CTest's
right-padding dots in parsed names and then rejected the exact-name set. The
SDK matrix evidence script ran eight unittest cases and printed its passing
controls; its unittest summary was on stderr while the helper's producer-summary
parser left the summary null. These are concrete gate-tooling failures. They do
not establish a fully passing gate receipt and were not waived or rerun away.

The immediate helper `check C48` refused before reservation with
`complete_gate_receipt_missing`. The subsequent actual helper audit reported
`C48 audit: no reservation; native calls: 0`. No pre-call review was written,
no candidate reservation or attempt marker exists, and no native qualifier
process started. C1..C47, the segment start, input identities, entry, pin,
budget, and unrelated parent edits remain unchanged. C48 is unspent; C49 and
C50 were not attempted. No source or runtime repair is supported by this
pre-call result.

The gate records still include passing inventory, source-row and Z80-source
checks, SDK evidence, docs, security consistency, public-content, compile-command
identity, and canonical 28 G3 checks. Their success does not substitute for the
six failed aggregate records. The captured preflight report remains historical
publication evidence; this final section records the later gate refusal and is
covered by the final closeout review.
