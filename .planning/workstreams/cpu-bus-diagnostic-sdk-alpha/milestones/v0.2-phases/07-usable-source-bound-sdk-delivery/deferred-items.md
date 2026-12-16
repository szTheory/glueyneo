# Deferred items

## Broad save-doc provenance reconciliation

- **Found during:** Phase 07 Plan 05, Task 07-05-02.
- **Observation:** `tools/verify_sdk.py::_portable_save_docs_counts()` stops in `verify_save_fixture_rights()` because the Phase 06 rights manifest's immutable source fingerprints do not match current first-party files. The required Phase 07-05 CMake test registration makes the manifest's `CMakeLists.txt` row stale; temporarily rebinding that row exposed an already-stale `include/glueyneo/glueyneo.h` fingerprint as the next mismatch.
- **Handling:** Kept the broad validator failure visible and left the cross-phase rights manifest unchanged. The focused `check_save_contract_docs()` owner check and frontend documentation check pass for this plan. Reconcile the full first-party rights inventory before the 07-07 publication checks; do not treat this as a new package, state, or host-support result.
- **Resolution (2026-10-28):** Refreshed current first-party fingerprints and source revisions without exemptions. The exact deferred command, `python3 tools/verify_sdk.py --suite save`, passed at source `dea230a6`: 7/7 save CTests, 2,182 assertions, 881 contract assertions, and 19 regenerated Darwin documentation observations with 1,308 assertions. Its observed current save source identity is `004106918669b66db881d97bc86c1823556e1e02c4e535d4f3160013ddcf7976`. The prior accepted `ce644f7208a34527d22075858b31b0f13a8b5f64187225de7c5a8be5c1458ccd` identity remains in Phase 05 validation, review, summary, and evidence records; it is not relabeled as current. **Active status: resolved.**
  status: acknowledged

## Source archive rights-path inventory

- **Found during:** Phase 07 Plan 06, Task 07-06-01.
- **Observation:** The extracted source archive built offline; the documented static/shared example routes passed 28 commands, 12 result records, and 143 assertions; the packaged SDK closure, relocated consumers, and SDK archive content scan passed. The source archive content scan fails with `rights-path-set`: `release archive contains unknown or missing fixture/dependency paths`.
- **Handling:** Kept `public_content.scan_archive()` fail-closed and did not edit or synthesize rights records. The source-package inventory reconciliation belongs to 07-07; public publication remains blocked until that plan provides affirmative current-source rights closure.
- **Resolution (2026-10-28):** Recomputed the full current candidate set as 114 paths and added the 19 absent first-party rows with exact current digests, ancestor source revisions, affirmative MIT records, and `LICENSE` notice. The final rerun `python3 tests/consumers/test_release_consumer.py` passed 22/22, including source archive and SDK archive content checks; `tests/workflow/test_public_content.py` passed 27/27, and `python3 tools/verify_playable.py --check-docs` passed. The 07-06 failure remains preserved above and in its SUMMARY. **Active status: resolved for this source identity.**
  status: acknowledged

## Final sanitized source and history refresh

- **Found during:** Phase 07 Plan 07, Task 07-07-01.
- **Observation:** `python3 tools/verify_sdk.py --suite public-content` and a direct `tools/public_content.py --history-revision HEAD` scan both failed closed with `history-total-limit`: reachable local history exceeds the scanner's 512 MiB aggregate-byte bound. Neither report found a content finding before the bound was reached. Local refs and the limit remain unchanged.
- **Handling:** The current source tree and actual source/SDK archive scans pass. 07-08 must scan the exact isolated sanitized intended-publication revision, supplied logs, and final source/SDK archives after its last source edits, recording the revision and denominators. Do not expand scanner bounds, prune local refs, or publish private local history. **Historical status: pending 07-08 at discovery.**

- **Resolution (2026-10-30 reconciliation):** Executed 07-08 and the immutable
  `07-DELIVERY-RECEIPT.json` bind the selected sanitized public source
  `d030ad1125610fb80ed829bdb3157e589289b53b`, public-ref scan and source/SDK
  archives. UAT rows 19/20 plus resolved G-07-2 distinguish current local rights
  closure from immutable publication. The local all-ref history-limit failure
  remains retained and is not relabeled as passed. **Active status: resolved for
  the recorded intended-publication identity.** No repeat full-history campaign.
  status: acknowledged
