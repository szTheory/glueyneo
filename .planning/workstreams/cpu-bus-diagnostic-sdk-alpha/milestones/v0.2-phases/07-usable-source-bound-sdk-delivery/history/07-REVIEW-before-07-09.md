---
phase: 07-usable-source-bound-sdk-delivery
reviewed: 2026-10-30T00:19:55Z
depth: standard
files_reviewed: 43
files_reviewed_list:
  - .github/workflows/ci.yml
  - .github/workflows/release.yml
  - CMakeLists.txt
  - README.md
  - docs/evidence-schema.md
  - docs/frontend-continuation.md
  - docs/native-save.md
  - docs/native-state.md
  - docs/public-content.md
  - docs/releasing.md
  - docs/rights-inventory.md
  - docs/sdk-examples.md
  - docs/testing.md
  - examples/continuation.c
  - examples/persistence.c
  - examples/persistence_host.c
  - examples/persistence_host.h
  - include/glueyneo/glueyneo.h
  - tests/consumers/CMakeLists.txt
  - tests/consumers/check_package.py
  - tests/consumers/sanitizer_runtime.cpp
  - tests/consumers/test_check_package.py
  - tests/consumers/test_continuation_install.py
  - tests/consumers/test_delivery_contract.py
  - tests/consumers/test_example_docs.py
  - tests/consumers/test_exports.py
  - tests/consumers/test_persistence_install.py
  - tests/consumers/test_release_consumer.py
  - tests/fixture/ORACLE.md
  - tests/fixture/public_persistence_guest.c
  - tests/fixture/rights-manifest.json
  - tests/sdk/controls.py
  - tests/sdk/test_evidence.py
  - tests/sdk/test_matrix_evidence.py
  - tests/workflow/test_ci_policy.py
  - tests/workflow/test_public_content.py
  - tools/public_content.py
  - tools/release_manifest.py
  - tools/release_state.py
  - tools/sdk_evidence.py
  - tools/verify_sdk.py
  - tools/workflow/ci_policy.py
  - tools/workflow/release_identity.py
findings:
  critical: 0
  warning: 1
  info: 0
  total: 1
status: issues_found
---

# Phase 07: Code Review Report

**Reviewed:** 2026-10-30T00:19:55Z
**Depth:** standard
**Files Reviewed:** 43
**Status:** issues_found

## Summary

Reviewed the 43 scoped source, workflow, consumer, and documentation files. The evidence validator accepts boolean values in integer fields, so one malformed passing receipt can pass schema validation. No critical or informational findings were confirmed.

## Narrative Findings (AI reviewer)

## Warnings

### WR-01: Boolean values satisfy numeric evidence fields

**Classification:** WARNING
**File:** `tools/sdk_evidence.py:731, 760, 768-770`
**Issue:** Python treats `bool` as a subclass of `int`, and `True == 1`. As a result, `validate_case_record` accepts a passing record with `schema_version: true`, `case_count: true`, `assertion_count: true`, and a passing case with `assertions: true`. I reproduced this with the existing valid-record fixture; the validator returned successfully. These fields are required to be integer schema values, but malformed evidence is accepted as valid.
**Fix:** Require exact integer types for the schema and count fields (or explicitly reject booleans), including the per-case assertion count. For example:

```python
require(type(record.get("schema_version")) is int and record["schema_version"] == 1,
        "schema-version", "unsupported evidence schema version")
require(type(count) is int and count >= 0,
        "invalid-count", "case assertion count must be a nonnegative integer")
require(type(record.get("case_count")) is int and record["case_count"] == len(cases),
        "count-mismatch", "case_count does not match executed named cases")
require(type(record.get("assertion_count")) is int and record["assertion_count"] == assertions,
        "count-mismatch", "assertion_count does not match named cases")
```

---

_Reviewed: 2026-10-30T00:19:55Z_
_Reviewer: the agent (gsd-code-reviewer)_
_Depth: standard_
