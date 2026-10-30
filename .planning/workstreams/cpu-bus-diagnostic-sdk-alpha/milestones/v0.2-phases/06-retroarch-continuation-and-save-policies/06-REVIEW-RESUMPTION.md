---
phase: 06-retroarch-continuation-and-save-policies
reviewed: 2026-10-30T15:14:21Z
depth: standard
review_type: targeted-rereview
reviewed_commit: 68fca67d9274e3b117e74c1b01b8257dfc1f527e
diff_base: 55b1983ae4bf06aaf24ede7ccd1a34cfb7d93a7c
frontend_source_identity_sha256: 7bf5184feae422d1d799ec8d03a9ef8ca5c09a22aa3ac883a0cfad98dcd87cba
files_reviewed: 5
files_reviewed_list:
  - tools/verify_sdk.py
  - tests/libretro/test_frontend_registration.py
  - docs/frontend-continuation.md
  - tests/fixture/rights-manifest.json
  - docs/rights-inventory.md
findings:
  critical: 2
  warning: 0
  info: 0
  total: 2
status: issues_found
---

# Phase 06: Targeted Review Resumption

**Reviewed:** 2026-10-30T15:14:21Z
**Reviewed commit:** `68fca67d9274e3b117e74c1b01b8257dfc1f527e`
**Diff:** `55b1983ae4bf06aaf24ede7ccd1a34cfb7d93a7c..68fca67d9274e3b117e74c1b01b8257dfc1f527e`
**Files reviewed:** 5
**Verdict:** issues_found

## Summary

The repair closes the original ordinary-dictionary cases: selected-private-scene fields now have fixed keys, types, and values; provenance mutations call the phase contract validator and check rule-specific errors; and the live validator still applies the checked-HEAD binding. The fixture and rights-inventory pins match the repaired source revision. Two private-metadata bypasses remain: unrecognized fields elsewhere in the frontend record are ignored, and duplicate JSON keys are discarded before the exact nested-row check. The focused frontend/provenance/owned-debug suites were already running in the parent session and were not started or repeated here.

The original `WR-03` mutation short-circuit is closed by the contract/pin split and explicit rejection-message checks. The original `CR-02` nested-field case is repaired for ordinary parsed objects, but the broader privacy guarantee still has the bypasses below.

## Inspected Source Identity

The current frontend identity function returned SHA-256 `7bf5184feae422d1d799ec8d03a9ef8ca5c09a22aa3ac883a0cfad98dcd87cba` at the reviewed commit. The five changed file digests were:

| File | SHA-256 |
|---|---|
| `tools/verify_sdk.py` | `e99da315e59241cee8e840f5283f8185470166e12721732d834f83bf30e7b82c` |
| `tests/libretro/test_frontend_registration.py` | `612dc953fbfc615d274950d8485960b181137beed4f1a6515ca5c32b96992254` |
| `docs/frontend-continuation.md` | `49c8161f74cab2afa2db6f5bd7f8066ffe512200058655d8b28cab74be7f3f5b` |
| `tests/fixture/rights-manifest.json` | `7a602c36ac5ca525a0c910ed61eb72e614877db343b02943b6df94f4113ce62f` |
| `docs/rights-inventory.md` | `49918bb6eb6c4aab4c4e37a6bb9767d262813b7f0fa1635d5ee1327436d176d6` |

## Remaining Critical Issues

### CR-04: Unrecognized frontend-record fields can carry private identifiers

**Classification:** BLOCKER
**File:** `tools/verify_sdk.py:1242-1248`

**Issue:** The contract validator checks known keys and values in `frontend_continuation`, but does not require an exact key set for that object or its other nested records. Adding `frontend_continuation.private_scene_identifier = "synthetic-private-identifier"` leaves the contract valid; a focused call returned the positive assertion count `33`. The live wrapper pins the manifest bytes to HEAD, but a committed manifest with refreshed rights pins would contain the identifier and pass both checks. The new exact schema only constrains the `selected_private_scene` child.

**Fix:** Enforce exact allowed key sets for the full `frontend_continuation` record and nested metadata objects that can contain free-form values. Add a section-level private-identifier mutation and assert the specific schema rejection.

```python
if set(section) != FRONTEND_CONTINUATION_FIELDS:
    raise VerificationError("frontend continuation metadata schema changed")
```

### CR-05: Duplicate JSON keys bypass the private-scene allowlist

**Classification:** BLOCKER
**File:** `tools/verify_sdk.py:1363-1367`

**Issue:** The manifest loader uses `json.loads`, which keeps the last value for a duplicate object key and drops earlier values. A raw `selected_private_scene` object with a first private `rights_basis` value followed by the required fixed public value parses to the allowed dictionary; the private-scene guard returns `True`. The discarded private value remains in the committed manifest bytes. The checked-HEAD helper also parses both the file and candidate with ordinary `json.loads`, so its object equality check does not reject this representation. A focused duplicate-key reproduction retained the public value and passed the guard.

**Fix:** Reject duplicate keys while parsing the raw fixture manifest, including in the checked-HEAD binding path. Add a raw JSON duplicate-key control; dictionary-only mutations cannot exercise this case.

```python
def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise VerificationError("duplicate manifest key")
        value[key] = item
    return value

manifest = json.loads(raw_manifest, object_pairs_hook=unique_object)
```

---

_Reviewed: 2026-10-30T15:14:21Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
