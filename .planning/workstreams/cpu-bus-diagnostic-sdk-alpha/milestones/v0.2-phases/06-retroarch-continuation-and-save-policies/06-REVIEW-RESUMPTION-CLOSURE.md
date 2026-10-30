---
phase: 06-retroarch-continuation-and-save-policies
reviewed: 2026-10-30T15:18:23Z
depth: standard
review_type: targeted-rereview-closure
reviewed_commit: be1bf0f65336412cb2c8841017941665be1d16b5
diff_base: 68fca67d9274e3b117e74c1b01b8257dfc1f527e
frontend_source_identity_sha256: 848e958fdc8f0524908f785c4e05e772554180722a6918eb35171a2a6c17a5b3
files_reviewed: 5
files_reviewed_list:
  - tools/verify_sdk.py
  - tests/libretro/test_frontend_registration.py
  - docs/frontend-continuation.md
  - tests/fixture/rights-manifest.json
  - docs/rights-inventory.md
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Phase 06: Targeted Review Resumption Closure

**Reviewed:** 2026-10-30T15:18:23Z  
**Reviewed commit:** `be1bf0f65336412cb2c8841017941665be1d16b5`  
**Diff:** `68fca67d9274e3b117e74c1b01b8257dfc1f527e..be1bf0f65336412cb2c8841017941665be1d16b5`  
**Files reviewed:** 5  
**Verdict:** clean for the targeted CR-04/CR-05 rereview

## Summary

The two remaining privacy-contract bypasses recorded in `06-REVIEW-RESUMPTION.md` are closed in the inspected source. This is a targeted closure verdict for CR-04 and CR-05; the original `06-REVIEW.md` and prior resumption report remain unchanged as failure evidence. The current frontend source identity is `848e958fdc8f0524908f785c4e05e772554180722a6918eb35171a2a6c17a5b3`.

The validator now requires the exact `frontend_continuation` section keys, rejects unknown fields in its rights, pinned frontend, public ancestry, and historical result records, and checks each record's fixed public values. Source inventory rows have a closed field allowlist, fixed public provenance strings, validated optional revisions, and byte/hash checks against current source. The RetroArch record also requires the pinned host scope and measured status. These checks keep public source/rights statements distinct from private-scene identifiers.

Raw manifest parsing now rejects duplicate keys through `object_pairs_hook`. The recurring provenance loader uses that parser, and the live checked-HEAD wrapper reparses the raw manifest bytes before comparing them with the supplied object, so a caller that previously collapsed duplicates cannot bypass the raw check. The added regression cases cover unknown top-level and sibling metadata, nested duplicate keys, and the live wrapper. The parent reports the focused strict-schema and outer-binding checks pass; this review did not launch the broader suites already running there.

The current fixture provenance contract returned 33 assertions on direct validation. The fixture and rights-inventory pins identify the final repair revisions (`1416735163e0ef7dc0616b7b1112d6dc9b2e2cbd` for the source change and `055bc80960a844421fbdc02434174ad2912807a6` for the fixture pin update), and their recorded file digests match the inspected files.

## Narrative Findings (AI reviewer)

No remaining findings in the targeted CR-04/CR-05 scope.

---

_Reviewed: 2026-10-30T15:18:23Z_  
_Reviewer: the agent (gsd-code-reviewer)_  
_Depth: standard_

## Metadata-Only Addendum

**Reviewed:** 2026-10-30T15:28:28Z  
**Reviewed commit:** `a172dbcfcf99133588031c20276a27b16f3fceb4`  
**Diff:** `be1bf0f65336412cb2c8841017941665be1d16b5..a172dbcfcf99133588031c20276a27b16f3fceb4`

This addendum is limited to `docs/native-save.md`, `tests/fixture/rights-manifest.json`, and `docs/rights-inventory.md`. The diff updates the measured save source identity in the two existing documentation rows, adds a dated note explaining the verifier-only identity change and retained prior evidence, and refreshes the native-save fixture fingerprint plus the outer rights-manifest fingerprint. No implementation, test function, host scope, or acceptance threshold changed in this diff. No new finding was identified in this metadata-only scope.

I recalculated the identities against the current tree. `save_source_identity()` returns `ff91ad57ef9c948d3a67c3dcabc63d59d7582bc941f0cbed75fbc4a65bc5bbbd`, matching the updated native-save rows. The frontend source identity is now `ca4ed538dc5493fcc5f7b927b7bb58a9295fb1a2df071c67013adbb5e940595b`; it differs from the earlier reviewed value because `docs/native-save.md` is an input to `FRONTEND_SOURCE_PATHS` and its recorded save identity/note changed. The frontend implementation and test sources did not change in this diff. The current fixture's phase provenance contract validates with 33 assertions, and its SHA-256 `c0a6de8bb8a6ad2c329a95727ed4f6e66243672c154a1e5c330fadab98c73c8b` matches the outer entry in `docs/rights-inventory.md`.

The parent reports the save-route remeasurement and exact documentation-consumer reruns are in progress. This addendum does not claim those pending runs passed.
