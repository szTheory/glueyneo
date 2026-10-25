# Phase 05 Plan 38: Pre-capture review

This is the complete pre-capture report for the fresh 05-38 admission. It records the current helper rebind and the actual preparation evidence. The report is to be committed before parent acceptance. Independent acceptance, capture, publication, and pinning remain pending; no guest observation is authorized by this report.

Branch and baseline: `docs/first-playable-game-milestone` at `76197c02ba1979d3d41368c505548395aeb46370`. The implementation delta in this segment is confined to the ignored existing helper `local/qualification/05-33-control.py`; no production source, preset, budget, golden, requirement status, or acceptance predicate changed. The helper retains its reviewed complete-stream parser and existing CLI and JSON shapes.

## Historical 05-36 Boundaries

The sealed 05-36 attempt remains failed evidence. Its 32 command records had zero exits, but the earlier parser refused five actual CTest streams and one SDK matrix stream. Its five CTest enumerations were 67, 54, 67, 54, and 19 tests; the matrix had eight `MvsLaneTests`. The corrected parser in the retained 05-37 helper accepted the authenticated prior streams. No receipt, command output, reservation, row, or private artifact from 05-33 through 05-37 was rewritten.

The old 05-37 review and the resolved Debug proof remain historical, point-in-time evidence. The narrow 05-38 rebind changed plan/report/entry/state/capture namespace and current-inventory binding while retaining parser implementation and controls. The exact archived current pre-rebind helper is `400706` bytes (`ace93257f925fe4cb711dec4cf05b64443f98c70e16f46785dd9500036a9bc75`); the separately archived published-37 helper is `394483` bytes (`bbdd308181d01395d39160d6d8f0caf85866eaa1a82cdad8569d9f1367aec58a`). The pre-correction 37 helper archive remains `fcb778e3260c21487e68cd122dfab9febe12c6462519acaa744fb752d01678e5`.

Counters remain C47 last; C48 and C49 unspent; original segment, C1–C47 rows, total 50, `MAX_RUN_CHUNKS=256`, and C50 R23 no-run unchanged. C47 cause, private provenance, and both original archive causes remain UNKNOWN. MEDIA-02 is Complete; MEDIA-03, MEDIA-04, and GAME-02 remain Pending; Phase 05 remains incomplete.

## Actual Parser RED/GREEN and Strict Negatives

The retained Debug investigation reproduced six parser red assertions against authenticated 05-36 streams: five CTest refusals and one SDK matrix refusal. Corrected parsing accepted the five current streams plus the separately supplied matrix stdout/stderr streams, with all 64 authenticated stream artifacts reconciled. The focused mutation probe exercised 28 target cases and killed 20 false accepts in the preserved old parser. Its oracle requires unknown, conflicting, malformed, or misplaced output to refuse.

The current receipt reports the actual parser controls: 23 CTest format/identity negatives; three valid complete-stream forms (bare, parallel/footer, and CRLF) plus 27 trailer/order/unknown-line/control-byte negatives and three mixed-stream negatives; and 14 SDK matrix negatives. Exact names remain case-sensitive, punctuation and terminal dots remain part of identity, every row and denominator must reconcile, one consistent passing summary is required, and stderr/exit status are checked.

The current parser code was not edited during this rebind. The current 05-38 self-test below reran the retained parser controls with the current helper identity. The original Debug proof was not replayed against changed administrative STATE bytes.

## Retained Controls and Production Lifecycle

The actual current-source self-test command was `python3 -B local/qualification/05-33-control.py self-test`. It passed 152 unique named controls, with assertions enabled, Python optimization level zero, zero production native calls, and zero production candidate reservations. Receipt: `local/qualification/05-38-self-test-20261016T210447648559Z.json`, 22,971 bytes, SHA-256 `dbb1ae7bb5369cb6fdb141eb69ffed998fd85c69697ff6835789ab36bb044ede`, schema `05-38-self-test-v2`.

The set retains every name in the preceding 151-control receipt, as well as all reviewed 146-, 134-, and 112-control ancestries. The production-shaped lifecycle controls use disposable Git roots and fake child processes: complete capture-to-entry create/verify/finish; duplicate and interrupted publication refusal; exact report/helper/index/inventory/HEAD binding; anchored C1–C47 preservation; C48/C49 audit and conditional source-delta checks; final C50 R23 no-run; symlink/no-follow protections; and a synchronized two-observer race where one synthetic observer reserves/launches and the other receives `candidate_reservation_conflict`. Those synthetic controls exercise the lifecycle only; they are not native calls or selected-game evidence.

The full receipt table below records each exact current control name and its recorded outcome. `PASS` refers to the disposable control result, not an actual gate or guest observation.

| Control | Recorded outcome |
|---|---|
| `captured_head_tree_uses_raw_listing_sha256` | PASS — 64_character_digest_binds_the_exact_raw_tree_listing_not_the_git_tree_oid |
| `sealed36_actual_parser_failures_reproduced` | PASS — authenticated prior attempt reproduces 5 old CTest refusals and one old matrix refusal; corrected parser accepts all with 64/64 bound logs and enumerations 67,54,67,54,19 |
| `ctest_parser_format_and_negative_matrix` | PASS — exact names and padded punctuation accepted; 23 malformed, ambiguous, failed, skipped, missing, duplicate, wrong-count, encoding and exit mutations refused |
| `ctest_complete_stream_envelope_and_order` | PASS — 3 bare/parallel/footer/CRLF positives accepted; 27 trailer, unknown-line, start, order, footer and control-byte negatives plus 3 mixed-stream negatives refused |
| `sdk_matrix_parser_streams_and_negative_matrix` | PASS — two exact stdout controls and separate 8-case stderr summary accepted; 14 duplicate, missing, extra, case, stream, failure, skip, count, encoding and exit mutations refused |
| `optimized_self_test_refuses_without_receipt` | PASS — python -O and PYTHONOPTIMIZE=1 failed explicitly before receipt or observation creation; parent call and reservation counters remained zero |
| `old34_snapshot_inventory_preserved` | PASS — the prospective 86-key inventory retains every original pinned34 snapshot path byte-for-byte |
| `synthetic_generated_snapshot_artifacts_match_captured_bytes` | PASS — index_and_public_history_snapshots_derive_from_the_same_captured_inputs |
| `synthetic_create_pin_verify_zero_calls` | PASS — exclusive_publication_and_independent_digest_verify_without_guest_calls |
| `entry_zero_boolean_counter_rejected` | PASS — boolean_values_cannot_masquerade_as_zero_integer_counts |
| `duplicate_entry_publication_rejected` | PASS — existing_entry_or_snapshot_directory_is_never_overwritten |
| `coordinated_entry_sidecar_snapshot_rewrite_rejected` | PASS — independent_original_digest_detects_joint_rewrite |
| `coordinated_anchor_rewrite_rejected` | PASS — rewritten_anchor_does_not_match_independently_supplied_digest |
| `current_input_substitution_rejected` | PASS — anchor_binds_exact_input_names_sizes_and_digests |
| `public_history_substitution_rejected` | PASS — anchor_binds_C1_to_C47_rows_and_original_segment_start |
| `unrelated_path_substitution_rejected` | PASS — coordinator_anchor_binds_preexisting_unrelated_bytes |
| `missing_independent_resume_digest_rejected` | PASS — paths_and_self_consistent_sidecars_cannot_establish_trust |
| `stale_helper_identity_rejected` | PASS — coordinator_anchor_binds_final_reviewed_helper_bytes |
| `partial_interrupted_publication_refused` | PASS — incomplete_snapshot_directory_is_preserved_and_never_resumed |
| `production_create_entry_publishes_35_zero_calls` | PASS — legacy isolated entry-builder fixture preserves the 05-35 verifier cases; the actual 05-38 capture-to-create path is separately exercised with a real disposable Git root |
| `production_verify_entry_rejects_mutated_old34_evidence` | PASS — authenticated new35 entry rechecks pinned old34 entry, sidecar and all 74 snapshots |
| `production_verify_entry_rejects_changed_old34_pin` | PASS — retained external old34 anchor remains byte-bound after entry publication |
| `production_audit_rejects_marker_without_reservation` | PASS — a marker-only launch state blocks zero-call audit success |
| `production_finish_rejects_marker_without_pair` | PASS — finish refuses to erase an attempted slot when both reservation and result are absent |
| `production_verify_entry_accepts_receipted_c48_suffix` | PASS — live_verifier authenticates original C1-C47 snapshot separately from one valid C48 suffix row |
| `production_verify_entry_rejects_mutated_baseline` | PASS — live post-append verifier refuses a changed immutable prefix under the original pin |
| `production_verify_entry_rejects_unreceipted_or_reordered_suffix` | PASS — live post-append verifier rejects reordered C48/C49 rows even with a valid terminal C50 row |
| `production_audit_accepts_appended_c48_demand` | PASS — live C48 audit validates archived pre-call receipts, process artifacts, immutable prefix and source-demand row |
| `audit_rederives_result_from_unchanged_reports` | PASS — audit rejects result and row status mutation while original raw and sanitized reports remain unchanged |
| `freshness_rederived_from_bound_launch_and_report_identities` | PASS — coherent result freshness forgery is rejected when it disagrees with immutable prelaunch and post-wrapper identity receipts |
| `post_entry_legacy_candidate_state_rejected` | PASS — new 33/34 C49 artifacts are rechecked after C48 pair exists and block readiness |
| `c49_readiness_rejects_post_audit_zero_call_proof` | PASS — a contradictory C48 not-started receipt added after audit cannot authorize C49 |
| `production_c49_readiness_accepts_material_source_delta` | PASS — live C49 readiness revalidates audited C48 receipts and one exact in-scope runtime source delta |
| `production_audit_accepts_material_c49_after_c48` | PASS — live C49 audit accepts its exact appended row only after the independently audited C48 source demand |
| `finish_revalidates_post_audit_observation_artifacts` | PASS — finish rechecks both candidates after audit and rejects changed report receipts even with a refreshed final-closure digest |
| `production_finish_accepts_audited_c48_c49_terminal_sequence` | PASS — live finish authenticates final closure, both audits, material C49 repair and terminal C50 R23 no-run with zero production calls |
| `capture_before_complete_review` | PASS — actual production capture validation refuses before loading capture without an independent accepted report |
| `optimized_control_receipt_rejected` | PASS — independent acceptance rejects a v2 self-test receipt from optimization level 1 even when control names and passed flag are otherwise valid |
| `incomplete_report_before_capture` | PASS — actual capture validation rejects a report missing its publication checklist before any capture read or call |
| `stale_acceptance_before_capture` | PASS — actual capture validation refuses an acceptance bound to a different HEAD |
| `postreview_helper_change` | PASS — acceptance identity comparison rejects changed helper bytes |
| `postreview_report_change` | PASS — acceptance identity comparison rejects changed report bytes |
| `postreview_inventory_change` | PASS — acceptance identity comparison rejects changed exact snapshot membership |
| `postreview_index_change` | PASS — acceptance identity comparison rejects a post-review index change |
| `wrong_reviewer_identity` | PASS — malformed or missing reviewer provenance is rejected before capture |
| `extra_commit_after_acceptance` | PASS — exact accepted-HEAD binding refuses even a pathless commit after review |
| `wrong_capture_digest` | PASS — actual production validator rejects a capture whose external literal digest does not match its bytes |
| `accepted_exact_HEAD_capture_reaches_production_finish` | PASS — actual Git capture validation, create_entry, entry verification and finish complete in a disposable root with zero native calls |
| `production_parallel_observers_reserve_and_launch_once` | PASS — two processes passed live check/load_pre_call and synchronized at exclusive reservation; one received candidate_reservation_conflict, one synthetic process/result/audit spent one slot, with C1-C47/segment/entry/pin bytes unchanged |
| `entry_directory_symlink_escape_rejected` | PASS — sidecar_base_symlink_cannot_redirect_reads_outside_project |
| `archive_sink_symlink_redirect_rejected` | PASS — diagnostic_capture_requires_the_private_real_directory |
| `private_write_symlink_redirection_rejected` | PASS — private_logs_and_archives_use_rooted_nofollow_directory_handles |
| `private_artifact_symlink_redirection_rejected` | PASS — audit_never_follows_private_artifact_parent_symlinks |
| `private_wrapper_outputs_bind_exact_bytes` | PASS — audit_checks_both_private_process_output_artifacts |
| `private_wrapper_output_mutation_rejected` | PASS — changed_stdout_or_stderr_cannot_remain_audited |
| `source_demand_raw_report_identity_accepted` | PASS — C48_demand_requires_the_exact_private_producer_report |
| `source_demand_missing_raw_report_rejected` | PASS — source_demand_cannot_be_audited_without_its_raw_report |
| `source_demand_raw_report_digest_mismatch_rejected` | PASS — raw_diagnostic_digest_must_match_the_private_artifact |
| `post_reservation_closure_change_blocks_wrapper` | PASS — changed_closure_after_marker_prevents_process_factory |
| `post_reservation_archive_mutation_blocks_wrapper` | PASS — bound_archive_revalidated_after_marker_before_process_factory |
| `invocation_state_call_mapping_accepts_valid_states` | PASS — only_proven_no_start_has_zero_calls |
| `missing_invocation_state_rejected` | PASS — audit_requires_a_recognized_invocation_state |
| `unknown_invocation_state_rejected` | PASS — unrecognized_state_cannot_bypass_native_call_accounting |
| `mismatched_invocation_state_count_rejected` | PASS — attempted_and_uncertain_states_require_one_call |
| `sdk_tsan_compile_commands_accepted` | PASS — selected_sources_have_target_scoped_instrumentation_and_debug_flags |
| `sdk_tsan_missing_instrumentation_rejected` | PASS — compile_database_must_show_thread_sanitizer_flags |
| `sdk_tsan_missing_debug_flag_rejected` | PASS — selected_compile_commands_must_retain_debug_symbols |
| `sdk_tsan_disabled_debug_info_rejected` | PASS — later_debug_disable_flag_cannot_cancel_selected_compile_symbols |
| `sdk_tsan_frame_pointer_override_rejected` | PASS — later_omit_flag_cannot_cancel_frame_pointer_retention |
| `sdk_tsan_runtime_cpp_o1_missing_rejected` | PASS — runtime_cpp_keeps_the_configured_o1_compile_evidence |
| `sdk_tsan_disabled_instrumentation_rejected` | PASS — negative_sanitizer_flags_cannot_cancel_thread_instrumentation |
| `sdk_tsan_last_runtime_cpp_optimization_rejected` | PASS — later_O0_or_O2_cannot_override_runtime_CPP_O1 |
| `sdk_tsan_global_c_flags_rejected` | PASS — instrumentation_remains_target_scoped |
| `g3_zero_commit_count_rejected` | PASS — current_g3_requires_nonempty_segment3_history |
| `incomplete_git_history_rejected` | PASS — shallow_empty_replaced_and_grafted_history_blocked |
| `newest_complete_gate_attempt_selected` | PASS — newer_incomplete_attempt_cannot_hide_latest_complete_pair |
| `immutable_segment_start_anchor` | PASS — one_original_start_row_is_required_and_byte_stable |
| `c48_entry_rejects_later_candidate_reservation` | PASS — any_c48_or_c49_reservation_blocks_first_entry |
| `old33_34_candidate_artifacts_block_new35_entry` | PASS — an inherited33 or34 reservation/attempt marker prevents a fresh35 baseline from hiding consumed state |
| `c49_orphan_attempt_marker_rejected` | PASS — orphan_attempt_marker_consumes_slot_before_any_new_call |
| `c49_orphan_result_rejected` | PASS — orphan_result_blocks_a_second_candidate_entry |
| `c49_orphan_audit_rejected` | PASS — audit_receipt_is_evidence_of_a_prior_candidate_entry |
| `c49_orphan_wrapper_output_rejected` | PASS — candidate_wrapper_output_blocks_a_second_entry |
| `positive_fake_call` | PASS — one_fake_call_after_durable_marker |
| `changed_closure_archive_member_rejected` | PASS — member_mismatch_refused_before_reservation_or_call |
| `missing_gate` | PASS — refused_before_reservation_or_call |
| `failing_gate` | PASS — refused_before_reservation_or_call |
| `stale_closure` | PASS — refused_before_reservation_or_call |
| `removed_expected_test` | PASS — refused_before_reservation_or_call |
| `zero_denominator` | PASS — refused_before_reservation_or_call |
| `mismatched_denominator` | PASS — refused_before_reservation_or_call |
| `absent_review` | PASS — refused_before_reservation_or_call |
| `changed_review_tree` | PASS — refused_before_reservation_or_call |
| `changed_gate_digest` | PASS — refused_before_reservation_or_call |
| `post_review_source_change` | PASS — refused_before_reservation_or_call |
| `post_review_report_change` | PASS — refused_before_reservation_or_call |
| `duplicate_resume` | PASS — refused_by_existing_exclusive_reservation |
| `uncertain_entry_consumes_slot` | PASS — interrupted_marker_recovers_one_fake_slot |
| `dangling_attempt_marker_fails_closed` | PASS — dangling attempted-marker symlink after reservation consumes one uncertain slot |
| `symlinked_not_started_proof_cannot_clear_attempt` | PASS — a symlinked zero-call proof cannot override an attempted marker or reduce the consumed slot |
| `pre_entry_not_started_zero_call` | PASS — no_marker_recovers_zero_calls |
| `valid_not_started_proof_overrides_attempt_marker` | PASS — durable_wrapper_error_proves_child_not_entered |
| `invalid_not_started_proof_consumes_slot` | PASS — mismatched_proof_fails_closed_to_attempted |
| `wrapper_collection_error_consumes_slot` | PASS — only_precreation_oserror_proves_zero_native_entry |
| `report_freshness_rejects_stale` | PASS — unchanged_report_refused |
| `report_freshness_accepts_replacement` | PASS — atomic_replacement_recognized |
| `not_started_attract_refused` | PASS — zero_call_cannot_be_eligible |
| `attempted_attract_eligible` | PASS — optional_user_mode_not_required |
| `uncertain_attract_halted` | PASS — spent_slot_needs_actual_invocation |
| `protection_range_handoff` | PASS — non_attract_exit_one_and_exact_range |
| `report_status_event_pairing_rejected` | PASS — bus-fault and unsupported-opcode statuses require matching event shapes in sanitizer and classifier |
| `out_of_range_source_demand` | PASS — no_protection_handoff_outside_range |
| `c49_new_source_demand_halts` | PASS — no_second_repair_loop_after_c49 |
| `condition_b_short_of_bound_halted` | PASS — budget_status_requires_all_chunks |
| `condition_b_full_bound_handoff` | PASS — 256_chunks_and_forward_progress_required |
| `coarse_c47_halted` | PASS — same_coarse_error_never_retried |
| `candidate_row_reconciles` | PASS — status_owner_route_and_counter_match |
| `candidate_row_wrong_owner_rejected` | PASS — handoff_owner_is_exact |
| `r17_exact13_signal_cell_bound` | PASS — protection_range_signal_required_for_05_13_handoff |
| `r19_exact13_condition_b_signal_bound` | PASS — condition_b_signal_required_for_05_13_handoff |
| `c49_audit_reconciles_both_rows` | PASS — prior_demand_row48_and_current_row49_are_bound |
| `c49_audit_missing_prior_row_rejected` | PASS — C49_cannot_replace_or_skip_C48_row |
| `c49_rechecks_c48_private_diagnostics_after_audit` | PASS — mutated_C48_stdout_stderr_or_raw_report_cannot_authorize_C49 |
| `c49_requires_public_c48_row_and_audit` | PASS — private_source_delta_cannot_replace_public_audited_demand |
| `c48_source_demand_signal_required` | PASS — audited_c48_demand_requires_its_public_signal_cell |
| `c49_source_demand_forgery_rejected` | PASS — task2_source_demand_classification_is_c48_only |
| `c50_r23_no_run_accepted` | PASS — total_bound_row_follows_two_calls_without_eligible_handoff |
| `eligible_c49_handoff_remains_last_without_c50` | PASS — accepted_exact13_row_is_not_shadowed_by_total_bound_stop |
| `c50_cannot_shadow_eligible_handoff` | PASS — 05-13_exact13_requires_c49_to_remain_latest |
| `c50_required_after_counted_halt` | PASS — both_native_calls_reach_total50_even_when_c49_halts |
| `c50_r23_no_run_after_terminal_halt` | PASS — terminal_no_run_does_not_require_successful_c49_handoff |
| `c50_private_launch_state_rejected` | PASS — R23_no_run_never_authorizes_any_c50_attempt_artifact |
| `current_audit_receipt_accepted` | PASS — audit_binds_reservation_result_call_count_and_rows |
| `stale_audit_result_receipt_rejected` | PASS — finish_refuses_audit_for_changed_result |
| `c49_without_post_c48_source_delta_rejected` | PASS — original_entry_delta_is_not_enough |
| `c49_source_demand_delta_accepted` | PASS — one_in_scope_runtime_change_required |
| `c49_over_five_primary_changes_rejected` | PASS — source_scope_limit_enforced |
| `c49_exact_plan_delta_accepted` | PASS — one_board_family_and_declared_evidence_paths_are_allowed |
| `c49_unrelated_tracked_delta_rejected` | PASS — unrelated_changes_cannot_ride_with_a_material_repair |
| `c49_mixed_repair_families_rejected` | PASS — one_cpu_or_board_family_per_repair |
| `c49_board_cpu_contract_change_rejected` | PASS — board_repair_preserves_owned_CPU_contracts |
| `c49_added_path_rejected` | PASS — repair_cannot_create_unplanned_tracked_paths |
| `c49_deleted_path_rejected` | PASS — repair_cannot_delete_existing_tracked_paths |
| `c49_immutable_identities_accepted` | PASS — C48_inputs_tools_entry_sink_and_helper_are_bound |
| `c49_changed_input_identity_rejected` | PASS — private_input_identity_drift_blocks_C49 |
| `c49_changed_helper_identity_rejected` | PASS — helper_drift_after_C48_requires_fresh_scope_review |
| `c49_authenticated_historical_c47_claim_rejected` | PASS — historical_C47_provenance_must_remain_explicitly_UNKNOWN |
| `c49_live_closure_c47_unknown` | PASS — production_closure_preserves_unknown_C47_provenance_without_private_receipt_binding |
| `entry_sidecar_matches_embedded_inventory` | PASS — synthetic_inventory_has_one_consistent_local_checksum_map |
| `entry_sidecar_redefinition_rejected` | PASS — checksum_map_must_match_the_embedded_snapshot_inventory |
| `entry_snapshot_traversal_rejected_before_archive` | PASS — invalid_snapshot_path_fails_before_closure_archive_creation |
| `historical_private_artifacts_are_not_cache` | PASS — only_python_bytecode_cache_paths_are_excluded_from_historical_evidence_identity_checks |

## Exact 32-Command Gate Contract

The helper's ordered command names and argv construction are bound to the current helper source identity. The ordered exact G3 argv is extracted from the canonical 05-28 plan source at runtime; to avoid duplicating its long private-history scanner in this public report, its canonical identity is recorded as a four-element vector with SHA-256 `9b804556fcfce99c91919460541cb0a9b5b3d4f9a7a3d8bcb549a53dcc729db8`. The full command source remains the unchanged canonical G3 body. `run_gates` sets `GLUEYNEO_ARCHIVE_DIAGNOSTIC_DIR` to the validated private sink. No command below was run as part of this pre-capture segment; each is for the later reserved C48 or justified C49 gate attempt.

| Order | Gate name | Argv / canonical construction |
|---:|---|---|
| 01 | `owned_debug_configure` | `cmake --preset owned-debug` |
| 02 | `owned_debug_build` | `cmake --build --preset owned-debug` |
| 03 | `sdk_debug_configure` | `cmake --preset sdk-debug` |
| 04 | `sdk_debug_build` | `cmake --build --preset sdk-debug` |
| 05 | `owned_asan_ubsan_configure` | `cmake --preset owned-asan-ubsan` |
| 06 | `owned_asan_ubsan_build` | `cmake --build --preset owned-asan-ubsan` |
| 07 | `sdk_asan_ubsan_configure` | `cmake --preset sdk-asan-ubsan` |
| 08 | `sdk_asan_ubsan_build` | `cmake --build --preset sdk-asan-ubsan` |
| 09 | `sdk_tsan_configure` | `cmake --preset sdk-tsan` |
| 10 | `sdk_tsan_build` | `cmake --build --preset sdk-tsan` |
| 11 | `qualifier_freshness` | `python3 tools/mvs/qualify_local_boot.py --check-fresh` |
| 12 | `owned_inventory_check` | `python3 tools/owned_cpu/inventory.py check --build-dir build/owned-debug` |
| 13 | `owned_inventory_self_test` | `python3 tools/owned_cpu/inventory.py self-test --build-dir build/owned-debug` |
| 14 | `owned_debug_ctest_enumeration` | `ctest --preset owned-debug --show-only=json-v1 --no-tests=error` |
| 15 | `owned_debug_ctest` | `ctest --preset owned-debug --output-on-failure --no-tests=error` |
| 16 | `sdk_debug_ctest_enumeration` | `ctest --preset sdk-debug --show-only=json-v1 --no-tests=error` |
| 17 | `sdk_debug_ctest` | `ctest --preset sdk-debug --output-on-failure --no-tests=error` |
| 18 | `sdk_matrix_evidence` | `python3 tests/sdk/test_matrix_evidence.py` |
| 19 | `sdk_evidence_all` | `python3 tests/sdk/test_evidence.py --all` |
| 20 | `source_rows` | `python3 -I tools/mvs/check_sources.py --doc docs/mvs-media.md --require S25,S25b,S25c,S25d,S25e,S25x,S25y,S25z,S26` |
| 21 | `z80_source` | `python3 tests/chips/check_z80_source.py` |
| 22 | `owned_asan_ubsan_ctest_enumeration` | `ctest --preset owned-asan-ubsan --show-only=json-v1 --no-tests=error` |
| 23 | `owned_asan_ubsan_ctest` | `ctest --preset owned-asan-ubsan --output-on-failure --no-tests=error` |
| 24 | `sdk_asan_ubsan_ctest_enumeration` | `ctest --preset sdk-asan-ubsan --show-only=json-v1 --no-tests=error` |
| 25 | `sdk_asan_ubsan_ctest` | `ctest --preset sdk-asan-ubsan --output-on-failure --no-tests=error` |
| 26 | `sdk_tsan_ctest_enumeration` | `ctest --preset sdk-tsan -R '^(mvs_\|z80_admission\|ym2610_admission\|runtime_writable_storage)' --show-only=json-v1 --no-tests=error` |
| 27 | `sdk_tsan_ctest` | `ctest --preset sdk-tsan -R '^(mvs_\|z80_admission\|ym2610_admission\|runtime_writable_storage)' --output-on-failure --no-tests=error` |
| 28 | `sdk_tsan_compile_commands` | `python3 -I -c <runtime helper import; print sdk_tsan_compile_command_evidence as sorted JSON>` |
| 29 | `docs_gate` | `python3 tools/verify_playable.py --check-docs` |
| 30 | `security_consistency` | `python3 tests/tools/check_security_register.py first-playable-game --phase 05` |
| 31 | `public_content` | `python3 -I tools/public_content.py --root . --history-revision HEAD` |
| 32 | `current_g3` | `4-element argv extracted from canonical 05-28 G3 source; sha256=9b804556fcfce99c91919460541cb0a9b5b3d4f9a7a3d8bcb549a53dcc729db8; length=4` |

## Current CTest Inventories and SDK Denominators

Current read-only `ctest --show-only=json-v1 --no-tests=error` enumeration produced these exact ordered names and identities. Owned Debug and owned ASAN/UBSAN both contain 67 names with digest `cdb465c4e0963e6da7d0d12e598bb2e09dcc5ba9bf7c80f7e3c088456b4bd37f`; SDK Debug and SDK ASAN/UBSAN both contain 54 names with digest `b67a5b56de946bf726262b7d45020620006d884ab71b9247d17a495bf66cffe5`. SDK TSAN's exact filtered inventory contains 19 names with digest `03c7cbe909b52b515245860d984a28203eb7cbad5ed04c6fcc26bf76141d04d6`. The sanitizer variants match their respective Debug name order exactly.

Owned Debug and owned ASAN/UBSAN names (67):

`ym2610_admission`, `public_guest_contract`, `public_guest_trace`, `public_guest_negative_left`, `public_guest_negative_none`, `libretro_callback`, `mvs_synthetic_trace`, `mvs_media_contract`, `mvs_import_contract`, `mvs_failure_diagnostics`, `mvs_import_mutation`, `mvs_callback_contract`, `mvs_boot_checkpoint`, `mvs_attract_predicate`, `mvs_board_behavior`, `mvs_import_fuzz_corpus`, `z80_admission_contract`, `z80_admission_mutation_cycle`, `z80_admission_mutation_bus`, `z80_admission_mutation_irq`, `z80_admission_mutation_continuation`, `z80_admission_mutation_instance`, `sdk_diagnostic`, `sdk_lifecycle`, `sdk_media`, `sdk_faults`, `sdk_run`, `sdk_mutation_media`, `sdk_mutation_sequence`, `sdk_mutation_minimizer`, `sdk_controls`, `sdk_isolation`, `sdk_cold`, `sdk_host_closure`, `sdk_fixture_write`, `sdk_provenance`, `sdk_package_build_static`, `sdk_package_build_shared`, `sdk_package_consumers_static`, `sdk_package_consumers_shared`, `sdk_package_docs_static`, `sdk_package_docs_shared`, `sdk_package_docs_readme`, `sdk_package_capabilities`, `qualification_private_paths`, `qualification_runner`, `qualification_independent_review`, `qualification_check_package`, `qualification_frontend_smoke`, `planning_security_register_consistency`, `planning_security_register_mutations`, `runtime_writable_storage`, `runtime_host_source_audit`, `runtime_writable_storage_audit`, `owned_cpu_negative`, `owned_cpu_isolation_negative`, `owned_cpu_diagnostic`, `owned_cpu_semantics`, `owned_cpu_timing`, `owned_cpu_timing_negative`, `owned_cpu_unsupported_negative`, `owned_cpu_isolation`, `owned_cpu_cold`, `owned_cpu_faults`, `owned_cpu_state`, `owned_cpu_inventory`, `owned_cpu_inventory_check`

SDK Debug and SDK ASAN/UBSAN names (54):

`ym2610_admission`, `public_guest_contract`, `public_guest_trace`, `public_guest_negative_left`, `public_guest_negative_none`, `libretro_callback`, `mvs_synthetic_trace`, `mvs_media_contract`, `mvs_import_contract`, `mvs_failure_diagnostics`, `mvs_import_mutation`, `mvs_callback_contract`, `mvs_boot_checkpoint`, `mvs_attract_predicate`, `mvs_board_behavior`, `mvs_import_fuzz_corpus`, `z80_admission_contract`, `z80_admission_mutation_cycle`, `z80_admission_mutation_bus`, `z80_admission_mutation_irq`, `z80_admission_mutation_continuation`, `z80_admission_mutation_instance`, `sdk_diagnostic`, `sdk_lifecycle`, `sdk_media`, `sdk_faults`, `sdk_run`, `sdk_mutation_media`, `sdk_mutation_sequence`, `sdk_mutation_minimizer`, `sdk_controls`, `sdk_isolation`, `sdk_cold`, `sdk_host_closure`, `sdk_fixture_write`, `sdk_provenance`, `sdk_package_build_static`, `sdk_package_build_shared`, `sdk_package_consumers_static`, `sdk_package_consumers_shared`, `sdk_package_docs_static`, `sdk_package_docs_shared`, `sdk_package_docs_readme`, `sdk_package_capabilities`, `qualification_private_paths`, `qualification_runner`, `qualification_independent_review`, `qualification_check_package`, `qualification_frontend_smoke`, `planning_security_register_consistency`, `planning_security_register_mutations`, `runtime_writable_storage`, `runtime_host_source_audit`, `runtime_writable_storage_audit`

SDK TSAN filtered names (19):

`ym2610_admission`, `mvs_synthetic_trace`, `mvs_media_contract`, `mvs_import_contract`, `mvs_failure_diagnostics`, `mvs_import_mutation`, `mvs_callback_contract`, `mvs_boot_checkpoint`, `mvs_attract_predicate`, `mvs_board_behavior`, `mvs_import_fuzz_corpus`, `z80_admission_contract`, `z80_admission_mutation_cycle`, `z80_admission_mutation_bus`, `z80_admission_mutation_irq`, `z80_admission_mutation_continuation`, `z80_admission_mutation_instance`, `runtime_writable_storage`, `runtime_writable_storage_audit`

Last accepted 05-37 evidence records the SDK matrix denominator as eight `MvsLaneTests`, the SDK evidence producer as 28 cases/66 assertions, and the source checker as 141 rows. These are inherited identities rather than fresh C48 gate results; the corresponding real commands are still required. The Z80 source remains pinned by the previously accepted review to revision `9e88298ce56319953ac7a43213a1120359f7a3a6` and source SHA-256 `6ca70ffd91b1bdbaf00f7a41e7092b326145fd1c95dcdd7bb01183370de734f3`.

## Build Instrumentation and Source/Claim Evidence

The existing SDK Debug cache has `CMAKE_EXPORT_COMPILE_COMMANDS:UNINITIALIZED=ON`; its compile database contains 49 entries, 32,538 bytes, SHA-256 `a25b8075a84cf17f5415126965ae60207adda726ee20e6ca5b47d5a52b8cc998`. This is current cache evidence, not a tracked preset change or a substitute for later gates.

The current SDK TSAN compile database independently passes the helper's targeted compile-command validator: 58 records, SHA-256 `d7d2b0875065dcde4b9ee2baa39572ebbdfab6b1140d9106fd0eb5b2c50094ac`, 12 runtime C++ optimized entries. Target record counts are `glueyneo.dir=9`, `glueyneo_test.dir=9`, `glueyneo_storage_audit.dir=9`, `mvs_test.dir=1`, `z80_admission_test.dir=2`, and `ym2610_admission_test.dir=1`. These static compile-command facts do not establish a TSAN configure/build/CTest pass.

The following ten source/contract/rights files have the same bytes as their accepted 05-37 entry identities and remain unchanged in this segment:

| Path | Current SHA-256 |
|---|---|
| `docs/rights-inventory.md` | `a7fa07436cd75cab3aa5d520af42274310050b61f41984705260ff29ab7bfbbc` |
| `experiments/owned_cpu/SUBSET.md` | `69a89f425209f14c618a274144bdbd3ea2547bcd2dcfcd25d81e1ffe2e423a96` |
| `experiments/owned_cpu/cpu.c` | `39095e238540842c1b02c38e9b9735b92f05c3f52c9d23db9ef2987d978d7345` |
| `experiments/owned_cpu/source-manifest.json` | `e0c16e8a7133ace4901b4db617e2567a1c06d629bc7f4eef2c7713f3231eecf0` |
| `experiments/owned_cpu/state-inventory.json` | `1ecc8a243336ef1f154b98290f87a7c1f3ddc16f9f344d325ef634b0c2539297` |
| `src/instance.c` | `69381418990b3b6ab6ebc2bf74e095085f7a940e6f522321905248a3d5c4a78a` |
| `src/mvs/mvs_bus.c` | `d526897b9d728ebafdf627761147239718744a44025f7909c0b4ebff431ce641` |
| `tests/mvs/test_mvs.c` | `bcd57855c88587791a04682b948a1f201bec19b673b0da0a4fb126c1e5f16088` |
| `tests/owned_cpu/ORACLE.md` | `fee5328e5afdaef3ec3f9724f49b6face686099a361d7e4b39f6e6c28a4c353c` |
| `tests/owned_cpu/test_semantics.c` | `2fff832aba7ab6e729838b73fe32abbdb29a9bf05d88778c8792e9dd82b0e57a` |

The rights inventory excludes game ROMs, BIOS, private save states/captures, and external corpora. This report makes no selected-game, original-hardware, actual-app, or audible-game claim. Source-row, Z80, inventory, SDK matrix, documentation, security, public-content, and G3 gates must still run in the full C48 sequence.

## 05-38 Snapshot Inventory

The current dynamic snapshot membership contains 86 paths. Its sorted path-keyset SHA-256 is `8bf30efab2d6652afac4e8426fedea7ad2103576fc0278679dac5f64996eb3b0`. This count is a current inventory observation, not a fixed denominator for later closures. The exact paths are:

- `.planning/METHODOLOGY.md`
- `.planning/PROJECT.md`
- `.planning/config.json`
- `.planning/debug/resolved/phase05-c47-sound-cpu-bus.md`
- `.planning/workstreams/first-playable-game/REQUIREMENTS.md`
- `.planning/workstreams/first-playable-game/ROADMAP.md`
- `.planning/workstreams/first-playable-game/STATE.md`
- `.planning/workstreams/first-playable-game/config.json`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-13-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-CLOSEOUT-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-DEBUG-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-14-SUMMARY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-SOUND-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-STOP-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-27-SUMMARY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-28-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-29-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-29-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-29-SUMMARY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-30-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-30-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-30-SUMMARY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-31-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-31-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-31-SUMMARY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-32-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-32-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-32-SUMMARY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-34-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-34-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-34-SUMMARY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-35-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-35-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-36-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-36-CHECK.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-36-REVIEW.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-CONTEXT.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-GAP-LEDGER.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-PATTERNS.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-RESEARCH.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-SECURITY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VALIDATION.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-VERIFICATION.md`
- `AGENTS.md`
- `CMakeLists.txt`
- `docs/mvs-media.md`
- `docs/rights-inventory.md`
- `docs/testing.md`
- `experiments/owned_cpu/SUBSET.md`
- `experiments/owned_cpu/acceptance-results.json`
- `experiments/owned_cpu/cpu.c`
- `experiments/owned_cpu/cpu.h`
- `experiments/owned_cpu/source-manifest.json`
- `experiments/owned_cpu/state-inventory.json`
- `git-ls-files-stage.z`
- `include/glueyneo/glueyneo.h`
- `local/qualification/05-32-entry-checksums.json`
- `local/qualification/05-32-entry-pointer-resolution.json`
- `local/qualification/05-32-entry.json`
- `local/qualification/05-32-observation-process.json`
- `local/qualification/05-35-history-pre-edit/old-helper.py`
- `local/qualification/05-35-history-pre-edit/old34-identities.json`
- `local/qualification/phase05.json`
- `shared-table-C1-C47.md`
- `src/instance.c`
- `src/mvs/mvs_bus.c`
- `src/sdk_private.h`
- `tests/mvs/test_mvs.c`
- `tests/owned_cpu/ORACLE.md`
- `tests/owned_cpu/test_semantics.c`
- `tests/owned_cpu/test_timing.c`
- `tests/tools/check_security_register.py`
- `tools/g3_source.py`
- `tools/mvs/check_sources.py`
- `tools/mvs/mvs_qualify.c`
- `tools/mvs/qualify_local_boot.py`
- `tools/owned_cpu/inventory.py`
- `tools/private_paths.py`
- `tools/public_content.py`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-36-SUMMARY.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-38-PLAN.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-38-CHECK.md`
- `.planning/workstreams/first-playable-game/phases/05-selected-mvs-boot/05-38-REVIEW.md`

The current inventory includes the planned 05-38 report itself as a key. Snapshot membership is path-based; its content identity will be captured only after the report is committed and accepted.

## Mutation Graph and Conditional Scope

C48 has no production change scope. If its one actual result demonstrates one supported, source-qualified existing CPU behavior, allowed primary paths are `experiments/owned_cpu/cpu.c` and `tests/owned_cpu/test_semantics.c`. If it demonstrates one existing-board behavior, the allowed primary set is `src/instance.c`, `src/mvs/mvs_bus.c`, and `tests/mvs/test_mvs.c`. One family only, within the exact five-primary ceiling; no new module, ABI, state layout, dependency, preset, build, or second repair loop.

The five exact atomic consequence paths are `experiments/owned_cpu/state-inventory.json`, `experiments/owned_cpu/source-manifest.json`, `tests/owned_cpu/ORACLE.md`, `experiments/owned_cpu/SUBSET.md`, and `docs/rights-inventory.md`. The four current evidence paths are the phase's `05-VALIDATION.md`, `05-GAP-LEDGER.md`, `05-SECURITY.md`, and this `05-38-REVIEW.md`. Any excluded or source-unavailable consequence halts with evidence. The original 13 acceptance predicates remain unchanged. C49 is permitted only after a material C48 source delta, exact atomic consequences, full new-closure review, and the inherited full gate and publication sequence.

No production source or consequence file changed during this preparation. The source hashes above are the baseline evidence for this claim. The full conditional source/rights/claims review remains part of the parent’s independent acceptance before any capture or publication.

## Preservation and Limitations

The current helper is 400750 bytes with SHA-256 `d1b1afa22357c3d61843454dddf0aefb94efcc234b56303094275590db877829`. The exact preservation map for the narrow rebind is `local/qualification/05-38-history-pre-edit/preservation-map.json`, 149930 bytes, SHA-256 `414f382877621c18132aef18f62596bc22aef949524ee4c0623abba8b5674640`. Fresh parent recheck after extending membership passed all152 controls, zero calls/reservations, in `local/qualification/05-38-self-test-20261016T211105734377Z.json` (SHA-256 `e1f635cc096fcb4d7411d5e41ddf35b814accf8f0cf7267b8704af4edb81a95d`). The existing preservation verifier passed; all 666 inventoried historical paths and 10 external evidence references remain bound. Parent integration extended the carried-forward inventory to include the complete prior37 publication, source archives, Debug proof, tracked37 receipts and external capture/pin; the initial map is retained read-only. This repairs incomplete historical membership before independent acceptance. The no-observation-state check returned true for the existing candidate history. Three unrelated user files remain byte-for-byte preserved: `.planning/config.json`, `.planning/preparation/2026-10-04-gsd-verification-loop.md`, and `.planning/preparation/2026-10-09-sibling-lessons.md`.

The current self-test and read-only inventory checks do not establish that any long gate passed. No native production call, reservation, entry-create, entry-check, capture, publication, external pin, C48, C49, or guest observation occurred in this segment. No private media bytes, private guest diagnostics, account identity, or machine-absolute path is included. UNKNOWN historical causes remain unknown. MEDIA-02 remains Complete; MEDIA-03/04/GAME-02 remain Pending; Phase 05 remains incomplete.

## Pre-Capture Publication Checklist

- [x] Archive the reviewed current helper and published 05-37 helper separately before the 05-38 namespace rebind.
- [x] Preserve the previous history/pin inventory and bind the dynamic current 86-path keyset.
- [x] Run the current-source self-test: 152/152 named controls, assertions on, optimize level zero, zero production calls and reservations.
- [x] Record actual enumerated CTest names/counts, current helper identity, compile database evidence, mutation graph, limitations, and exact ordered 32-command contract.
- [ ] Parent independently reviews the exact committed report, helper, full source/control/rights/claims diff, current inventory, argv contract, and retained 13-predicate contract; acceptance must bind the exact committed HEAD, raw tree, full index, report/helper identities, keyset, and actual reviewer identity with zero blockers.
- [ ] After independent acceptance, the coordinator captures that accepted closure and supplies literal `GN_P0538_CAPTURE_PATH` and `GN_P0538_CAPTURE_SHA256` values.
- [ ] A foreground publisher runs `python3 local/qualification/05-33-control.py entry-create` with exactly those two environment variables, returns terminally, and does not wait for the parent.
- [ ] Parent independently validates the entry and publishes the canonical external nine-field anchor; a fresh continuation receives literal capture and anchor values and runs `python3 local/qualification/05-33-control.py entry-check --anchor-path "$GN_P0538_ANCHOR_PATH" --anchor-sha256 "$GN_P0538_ANCHOR_SHA256"` at zero calls before the 32 long gates.
- [ ] Only after that zero-call entry-check may the full gate sequence and one C48 observation proceed; conditional C49 remains governed by the original source-qualified route.

Expected foreground publisher argv is exactly `python3 local/qualification/05-33-control.py entry-create`. Expected environment names are `GN_P0538_CAPTURE_PATH` and `GN_P0538_CAPTURE_SHA256`; their literal values do not yet exist. No capture, publication, or anchor digest is recorded here.

## Terminal Handoff State

`READY_FOR_INDEPENDENT_ACCEPTANCE`. This report is complete for the current pre-capture boundary and awaits the parent’s independent review of the exact committed bytes. Once committed, the accepted handoff must bind the commit/HEAD, raw tree, full index, report, helper, inventory keyset, and reviewer identity. Parent performs acceptance and capture/publication/pin; a fresh continuation then performs zero-call `entry-check`. No further covered bytes may be appended after acceptance. C48/C49 remain unspent, downstream 05-28/13/15/16/17 remain held, and Phase 05 remains incomplete.


## Plan 05-38 actual outcome — 2026-10-16

The user-authorized consolidated recovery passed fresh source/control/report acceptance, exclusive publication, independent parent pin, and the real zero-call entry check. All32 real gates passed at the accepted closure; the receipt reports closure_unchanged=true, and the fresh independent receipt review was clear (32 ordered command rows and64 matching log identities). The old parser refusal is no longer the live blocker. These are tooling/build/test results, not selected-game acceptance.

C48 executed exactly once after the immediate pre-call check. It consumed one native call and one shared slot. The public-safe result is native_execution_error; guest execution was reported, but no verified attract/start checkpoint. Its finite failure tuple is sound_cpu / bus_access / bus_failure. No source_demand candidate, R17/R18/R19 route, or material existing CPU/board repair was established. Exact cause remains unknown. C49 is unspent and was not authorized by this result; no C50 launch occurred. Original C1..C47, segment, total50, MAX_RUN_CHUNKS256, C50 R23 no-run and all13 acceptance predicates remain unchanged. C47's cause/private provenance and both historical archive causes remain UNKNOWN. This run ends after38;28/13/15/16/17 remain held.

The original C48 audit failed closed with observation_report_result_mismatch: observe parsed the producer's valid JSON, while audit required the helper's canonical serialization. A RED reproduction against immutable C48 bytes proved the mismatch. The published helper, entry, all receipts,64 logs, raw/sanitized reports, snapshot bytes and external pin are preserved. The narrow same-run tooling repair uses the existing strict_json(canonical=False) at both producer boundaries, retains canonical private receipts and exact raw-byte/digest/freshness/result checks, rejects duplicate keys and nonfinite JSON constants, and changes no native source/classification/budget. No real call or new publication followed the repair.

Focused zero-call controls pass: unchanged C48 report re-derivation, six valid JSON serializations, eight malformed/duplicate/encoding/nonfinite negatives, six forged-result refusals, changed-raw-byte refusal and a killed canonical-reader omission mutant. All170 original observation/publication identities and the three user-file hashes remain unchanged. The pre-call152-control receipt remains immutable point-in-time evidence. A post-observation full self-test intentionally refuses preexisting_c48_or_c49_reservation_or_result; this guard is retained, not bypassed or represented as a new152-control pass. The repaired helper has not been admitted under a new entry. The original failed audit is not retroactively green; the old pin cannot authorize the changed helper or any further call. Independent focused/final review and the actual blocked finish are recorded at closeout.

Phase05 remains incomplete; MEDIA-02 Complete; MEDIA-03, MEDIA-04 and GAME-02 Pending. The point-in-time whole-phase26a2644 verdict remains2/5 truths and2/4 criteria. Do not generate another generic gap plan or replay C48. Next named step is targeted debugging of the actual C48 sound-CPU bus-access failure, using the retained private evidence and preserving C48 spent/C49 unspent; any future call needs its own valid source-qualified authorization and entry.

Current post-observation helper: 401066 bytes, SHA-256 `35609fbb3eba66d1371a9a333975c106f8f1e96a5ecc5ab71d049b8ead1a4d36`. Focused proof: `local/qualification/05-38-post-observation/controls.json`; original helper and observation preservation are retained alongside it.
