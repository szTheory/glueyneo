# Phase 09: Code Review Disposition

| Finding | Severity | Disposition | Source |
|---------|----------|-------------|--------|
| WR-01 | warning | deferred | The prefix row loop and neutral sentinel now use `prefix_deadline`. The following save still uses the frontend's 120 s lifetime cap, which `test_fresh_exporter_pause_advance_save_lifetime_preserves_frontend_cap` requires; extending the owner deadline would weaken that guard. The actual campaign passes at the current caps. A future change should add an explicit stage deadline parameter to the save helper rather than mutating the cap. |
| WR-02 | warning | deferred | The suffix FRAMEADVANCE waits use `suffix_deadline`. The effective/post-suffix saves remain under the importer's 120 s lifetime cap for the same guard reason. Actual policies pass; a future save-helper deadline parameter is the correct fix. |
| WR-03 | warning | fixed | Removed the inert `collector.rebase_epoch()` call and its unused method; the collector is not drained after the seed reset in the final writer/seed paths. |
| WR-04 | warning | fixed | Added `sdk.state.local.save-ram-owner-present` to `state_local_import` before the capture/memset/memcmp path, matching the export guard. |
| WR-05 | warning | fixed | Added an `argc < 2` usage guard before any `argv[1]` access in `main`. |
| WR-06 | warning | deferred | The unrendered branch is exercised by the live startup-history witness at capture frame 5, which the strict rendered checks would reject; the live evidence is the acceptance oracle. A synthetic unrendered fixture remains desirable but was not added in this closeout. |
| IN-01 | info | deferred | The first-masked-frame selector is covered by the live seed path; the removed rebase no longer needs unit coverage. |
| IN-02 | info | skipped | `state_frontend_read_inputs`' narrower mask is pre-existing and outside the Phase 09 repair scope; the core-side mask remains the production contract. |
| IN-03 | info | skipped | `--allow-unrendered` is only passed by the reset-prefix startup helper; gating it further is defense-in-depth, not a current acceptance path. |
| IN-04 | info | skipped | Applying the relaxation to all suffix frames keeps the paired trace equality; the boundary rendered checks remain strict. |
| IN-05 | info | skipped | The outer/inner timeout equality is pre-existing; the inner child has its own bounded execution. |
| IN-06 | info | skipped | The usage text is a diagnostic string; the documented commands remain in the phase docs and plans. |
