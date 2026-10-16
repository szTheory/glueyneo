---
phase: 05-selected-mvs-boot
reviewed: 2026-10-16T03:50:30Z
depth: deep
files_reviewed: 1
files_reviewed_list:
  - local/qualification/05-33-control.py
findings:
  critical: 0
  warning: 0
  info: 0
  total: 0
status: clean
---

# Plan 05-34 Task 1: Entry Protocol Review

**Scope:** Prospective entry creation, independent pin verification, refusal controls, counter validation, and the zero-call boundary in `local/qualification/05-33-control.py`.

**Final verdict:** The three round-1 warnings are resolved, and the round-4 source review found no remaining Task 1 findings.

## Narrative Findings (AI reviewer)

### Round 1 findings (historical; resolved in round 2)

- **WR-01 — Synthetic pin test was self-consistent.** The first review found that the test built its own entry and generated the anchor through the production `coordinator_anchor_fields`, bypassing the production document producer. The round-2 code now shares `build_entry_document` between the live `create_entry` path and its fake-root fixture, and the fixture computes the anchor fields and canonical bytes independently before calling the production verifier.
- **WR-02 — Self-test did not require mandated controls.** The first review found a count threshold and an inert local call counter. The round-2 code compares names against `SELF_TEST_REQUIRED_CONTROL_NAMES`, rejects duplicates, requires a nonempty outcome for every control, and reports runtime instrumentation for process launches and candidate reservations.
- **WR-03 — Entry counters accepted booleans as zero.** The first review found Python's `False == 0` behavior. The round-2 verifier now requires exact integer types for the entry counters and each field of the exact-key `clean_state_proof`; the synthetic negative control supplies boolean counter values and requires rejection.

### Round 2 assessment

The producer/verifier path is sufficiently separated for the required synthetic control: `create_entry` delegates document construction to `build_entry_document` and publication to `publish_entry_document`; the temporary-root test exercises those same production functions. Its coordinator fixture spells out the anchor fields and computes hashes with `hashlib.sha256` rather than calling the production anchor-field builder. The verifier then checks the anchor digest and bindings before accepting the entry. The paired entry, sidecar, snapshot, and anchor rewrite controls continue to use the original fixture pin.

The self-test now requires the full retained-and-new control set, unique names, populated outcomes, and zero values from wrappers that fail the test if the production process launcher or reservation writer is used. The entry verifier rejects boolean values for both top-level zero counters and the complete set of clean-state counters. The negative control covers both a top-level counter and a clean-state counter.

No remaining Task 1 correctness or security finding was identified by this source review. The actual entry is intentionally still pending the coordinator's separate pin; this review does not authenticate or consume it.

### Round 3 assessment

The parent-capture tree check now hashes the raw bytes from `git ls-tree -r -z <repair_base>` with SHA-256 and validates a 64-character lowercase digest. Its synthetic control independently hashes a fixture listing, rejects a Git tree object ID, and rejects a changed listing. This matches the capture's `head-tree.bin` digest contract and prevents the prior object-ID-versus-file-digest mismatch.

The generated-cache exception is limited to `__pycache__` path components and `.pyc` suffixes. The cache-boundary control classifies those examples as disposable while keeping the legacy entry, checksum sidecar, snapshot, and phase05 receipt examples on the identity-check path. The capture itself remains unchanged.

Preflight incident history: the executor reported that an initial read-only `entry-create` preflight stopped before any writes because the helper compared a 40-character Git tree object ID with the capture's SHA-256 of raw `head-tree.bin` bytes. A subsequent preflight also stopped before writes when a disposable `.pyc` differed. The raw-listing digest check and narrow cache exclusion address those failures; no entry was published during either failed preflight. This review did not run the helper or tests and does not authenticate or consume an entry.

### Round 4 assessment

A subsequent read-only publication preflight exposed that `git-ls-files-stage.z` and `shared-table-C1-C47.md` are generated snapshot artifacts, not source files at the repository root. The helper now derives their bytes from the captured Git index and exact public C1–C47 rows. `build_entry_document` hashes those bytes, and `publish_entry_document` verifies and writes the same byte strings. The synthetic fixture omits these two root files and checks the generated values directly before exercising the production publisher and verifier.

The executor's self-test passed with 112 unique required controls and zero production calls. A separate read-only live preflight verified the generated bytes against current Git/table values and reached the publication boundary without creating the entry, sidecar, or snapshot directory. The fresh round-4 reviewer found zero findings and independently confirmed the generated-byte binding and historical cache boundary: the one excluded captured path was a cache, while all 39 relevant entry, sidecar, snapshot, and receipt paths remain covered. No entry has yet been published or authenticated.

---

_Reviewed: 2026-10-16T03:50:30Z_
_Reviewer: independent fresh-context reviewer_  
_Depth: deep_
