---
phase: 15-regression-controls-and-official-v0-4-release
reviewed_head: 93935191cb9bc7d98098bad630f7935811f7bd43
base: c0281d228bbad90a7c298f1e0ef276031d8d6576
review_type: gsd-code-review
outcome: pass-with-findings
depth: deep
reviewed: 2026-12-16T22:29:56Z
files_reviewed: 33
files_reviewed_list:
  - .github/workflows/ci.yml
  - CMakeLists.txt
  - README.md
  - docs/first-play.md
  - docs/history-allowlist.json
  - docs/install-macos.md
  - docs/native-save.md
  - docs/releasing.md
  - docs/rights-inventory.md
  - docs/testing.md
  - tests/consumers/check_package.py
  - tests/consumers/test_release_consumer.py
  - tests/fixture/rights-manifest.json
  - tests/libretro/callback_harness.c
  - tests/libretro/retroarch_smoke.py
  - tests/libretro/test_lb2_frontend.py
  - tests/libretro/test_retroarch_smoke.py
  - tests/mvs/test_mvs.c
  - tests/mvs/test_mvs_qualification.py
  - tests/mvs/test_qualify_local_lastresort.py
  - tests/mvs/test_qualify_local_neobomberman.py
  - tests/sdk/test_matrix_evidence.py
  - tests/sdk/test_sdk.c
  - tests/sdk/test_state.c
  - tests/workflow/test_ci_policy.py
  - tests/workflow/test_phase08_prohibitions.py
  - tests/workflow/test_public_content.py
  - tools/mvs/qualify_local_lb2.py
  - tools/public_content.py
  - tools/verify_playable.py
  - tools/verify_sdk.py
  - tools/workflow/ci_policy.py
  - tools/workflow/phase08_completion.py
findings:
  critical: 4
  warning: 7
  info: 8
  total: 19
status: issues_found
---

# Phase 15: Code Review Report

**Reviewed head:** `a5337c0ce1229395ce31dedf5d4c7e4342dec71d`
**Base:** `c0281d228bbad90a7c298f1e0ef276031d8d6576`
**Reviewed:** 2026-12-16T22:11:30Z
**Depth:** deep
**Files Reviewed:** 33
**Status:** issues_found
**Outcome:** pass-with-findings

## Summary

This is the final delta re-review at `93935191` after the fix commits
`18e5e96a`, `4ed08ca7`, `ab0bc907`, `a5337c0c` and the sanitizer-bound delta
`a6d237e7`, `9f7a78ea`, `d72230e4`, `a4db0baf`, `93935191`. The three Critical defects from the
`b13a4bd4` review are resolved and verified. The fourth Critical finding
(delta-history scope) is dispositioned as the user-approved bounded
pre-release scope, with the release-time full-history gate as a compensating
control and a stated residual risk. The seven Warnings and eight Info findings
are dispositioned as hardening or documentation clarity; none blocks the merge.

Fix verification performed at this head:

- The `check_public_content_handoff` positive and stale-base cases pass. The
  `--hosted` test passes with the `public_content_control_counts` subprocess
  timeout widened to 180 s; under heavy local load the 33-test suite took 78 s
  and exceeded the harness's 60 s timeout, a pre-existing local-load flake (the
  hosted suite measured ~21 s earlier).
- `tests/workflow/test_public_content.py` passes (33 tests).
- A full-clone ancestry check (`public_content._validate_history_base` with
  `git merge-base origin/main HEAD`) passes.
- The two `os.fchmod` call sites are gated on `POSIX_PERMISSION_BITS`; the
  Python 3.12 docs list `os.fchmod` as Unix-only and the 3.13 docs as
  Unix+Windows, so the gate protects <=3.12 and is a no-op on 3.13+.
- The rights manifest, rights inventory and history allowlist bindings still
  match the current tree; the `--history-allowlist ci` check passes.

The earlier correct observations still hold: the POSIX `owner_only_mode`
conversions are equivalent to the prior mode checks, the `test_sdk.c`
rendezvous loop is bounded and fails closed, the `test_state.c` static storage
is safe for a once-per-process case, and the new LB2 observation bound matches
the core's actual V-row emission logic.

## Final Delta Re-Review at 93935191

The `a6d237e7`..`93935191` delta changes the sanitizer timeout, the measured
save identity and the provenance cascade. Verification:

- **Sanitizer timeout pairing.** `CMakeLists.txt:1141` sets the sanitizer
  `mvs_import_fuzz_corpus` CTest bound to 900 s; `tools/verify_sdk.py:3135`
  sets the sanitizer wrapper to 960 s, so the wrapper outlives the corpus
  bound by 60 s and a CTest timeout still yields the bounded diagnostic. The
  normal bound remains 300 s (`CMakeLists.txt:1131`) and the normal wrapper
  remains 300 s (`tools/verify_sdk.py:3135`). The corpus command, labels,
  members, expected CTest names and `MVS_AUDIO_CALLS` assertion checks are
  unchanged; no corpus member or assertion is reduced. No stale 600 s
  sanitizer-corpus bound remains: the other 600 s CTest bounds are unrelated
  (`sdk_state_exchange`, examples, package-docs), and `controls.py` uses 900 s
  for the sanitizer SDK tests (not the corpus).
- **Is the timeout change masking a real slowdown?** The evidence is a
  sanitizer suite at 576.9 s on one hosted run and 600.12 s on the next (run
  `49913811352`), i.e., a ~4% run-to-run variance at the old 600 s bound.
  Raising to 900 s gives ~56% headroom over 576.9 s; it does not reduce
  coverage. It does defer detection of a >50% sanitizer slowdown, but no
  measured regression beyond that variance is recorded. The change is
  defensible; if the project wants to detect sanitizer slowdowns, add a
  measured trend/threshold rather than relying on the CTest timeout.
- **Residual pairing margin.** 960 s equals 900 s (fuzz corpus) + 60 s
  (`mvs_audio_call_corpus` CTest bound), so the wrapper has zero margin at the
  exact worst case; the measured 576.9 s suite leaves ample practical margin.
  This is the sanitizer counterpart of WR-04; the normal lane still has the
  sharper 300 s wrapper == 300 s CTest equality.
- **Save identity.** `verify_sdk.save_source_identity(ROOT)` at this head is
  `717a30b1e6bf212be60abbbd2451cbb10ee20d7d19abb10ff88485bd2a78c6f7`, matching
  both updated `docs/native-save.md` rows (`:312` and `:356`). `verify_sdk.py`
  is part of the save source identity, so the timeout change correctly
  invalidated the prior `67a511...` value.
- **Provenance cascade.** `verify_playable.py --history-allowlist ci` reports
  the allowlist current (207 rows). All 108 current-byte rows in
  `tests/fixture/rights-manifest.json` and all 126 inline rows in
  `docs/rights-inventory.md` match the current file bytes at this head.
- **Prior findings.** CR-01..CR-03 fixes are untouched by this delta and
  remain verified (fetch-depth 0 at `.github/workflows/ci.yml:225`; delta-base
  binding at `tools/workflow/ci_policy.py:633-661`; `os.fchmod` gates at
  `tools/mvs/qualify_local_lb2.py:256-257` and `:6915-6916`). CR-04 and the
  Warnings remain validly dispositioned; this delta does not change the
  public-content scan or the release-time history gate.

## Critical Issues

### CR-01: `ci-policy` job checks out shallow, so the new `--history-base` matrix-log scan always fails

**Status:** resolved at `a5337c0c`.

**File (pre-fix):** `.github/workflows/ci.yml:220-223` (ci-policy checkout), `.github/workflows/ci.yml:250` (matrix-log scan), `tools/public_content.py:614-625`

**Issue (pre-fix):** The `ci-policy` checkout had no `fetch-depth`, so it was depth 1. The new matrix-log scan invokes `tools/public_content.py --history-base "$HISTORY_BASE"`, and `_validate_history_base` runs `git merge-base --is-ancestor <base> HEAD`. In a depth-1 checkout the base commit object is absent, `git merge-base` exits 128, and the scanner raises `ContentError("history-base", "history base is not an ancestor of the scanned head")`. The step runs under `set -euo pipefail` (`.github/workflows/ci.yml:244`), so the job failed before `prepare`/`aggregate`.

**Evidence (pre-fix):** Reproduced with a real depth-1 clone: the base object was missing (`git cat-file -e` rc 128), `git merge-base --is-ancestor` rc 128, and `public_content._validate_history_base` raised the ContentError above. The `classify` job (`.github/workflows/ci.yml:29`) and `public-content` job (`.github/workflows/ci.yml:181`) already used `fetch-depth: 0`.

**Fix and verification:** `.github/workflows/ci.yml:225` now sets `fetch-depth: 0` on the `ci-policy` checkout, with an explanatory comment at `:222-224`. A full clone has the base object; `public_content._validate_history_base` with `git merge-base origin/main HEAD` passes on the real repository, and `tests/workflow/test_ci_policy.py --hosted` passes. Residual test gap: the hosted workflow assertions do not yet check this `fetch-depth: 0` line (IN-08).

### CR-02: `prepare_workflow_inputs` still requires the retired "selected revision" mode, so the aggregate always fails

**Status:** resolved at `a5337c0c`.

**File (pre-fix):** `tools/workflow/ci_policy.py:644-645` (mode check), `tools/workflow/ci_policy.py:496-503` (error and evidence zeroing), `.github/workflows/ci.yml:250` (new delta scan)

**Issue (pre-fix):** The workflow scans the matrix logs with `--history-base`, which makes `public_content.scan_inputs` report `history_mode: "new since base (metadata only)"` and `history_revision: "<base>..HEAD"` (`tools/public_content.py:849-857`). `prepare_workflow_inputs` still required `coverage["history_mode"] == "selected revision"` and `coverage["history_revision"] == results["source_revision"]`, so `matrix_logs_verified` was always `False`. `assemble_aggregate` then appended "successful matrix logs were not scanned and bound to the current source", zeroed the public-content lane/assertion counts, and `validate_aggregate` returned `outcome: fail`.

**Evidence (pre-fix):** A direct `prepare_workflow_inputs` call with a delta-mode `matrix-logs.json` returned `matrix_logs_verified = False`. The handoff fixture still used the old mode at `tests/workflow/test_ci_policy.py:623`.

**Fix and verification:** `tools/workflow/ci_policy.py:633-661` now extracts the validated producer receipt's `coverage.history_base` and requires the matrix-log coverage to match it exactly, with `history_mode == "new since base (metadata only)"`, `history_revision == f"{base}..HEAD"`, and `history_blob_bodies_scanned is False`. The fixture at `tests/workflow/test_ci_policy.py:620-626` is updated, and a stale-base negative case is added at `tests/workflow/test_ci_policy.py:676-686`. The direct handoff and stale-base cases pass; the full file can exceed the harness's 60 s control-count subprocess timeout under heavy local load (78 s suite observed), a pre-existing local-load flake.

Adversarial note: the stale-base negative case would also have passed on the pre-fix code because the old mode check rejected the delta-mode fixture; it is the positive `matrix_success` case (`tests/workflow/test_ci_policy.py:670-675`) that discriminates the mode fix. The stale-base case does guard the new base-equality check on the fixed code (removing that equality would make the stale case pass and the test fail).

### CR-03: Windows LB2 route tests crash on `os.fchmod` after the new Darwin-platform patch makes them reachable

**Status:** resolved at `a5337c0c`.

**File (pre-fix):** `tools/mvs/qualify_local_lb2.py:254`, `tools/mvs/qualify_local_lb2.py:6912`, `tools/mvs/qualify_local_lb2.py:270`; `tests/libretro/test_lb2_frontend.py:6161`; `CMakeLists.txt:1955-1961`; `tools/verify_sdk.py:2071-2076`

**Issue (pre-fix):** `os.fchmod` was called unconditionally. The delta's `mock.patch.object(route.sys, "platform", "darwin")` at `tests/libretro/test_lb2_frontend.py:6161` makes the startup-poll tests reach `os.fchmod` on Windows, and the `mvs` CTest label includes `libretro_lb2_route_contract` on every platform. The function's `except (OSError, ValueError, TypeError)` at line 270 did not catch `AttributeError`.

**Corrected premise:** The hosted Windows lane was green at the prior head because its Python 3.13 provides `os.fchmod` on Windows (the 3.13 docs list availability as "Unix, Windows"; the 3.12 docs list "Unix"). The crash scenario therefore applies to Python <=3.12, not the hosted 3.13 runner. The fix is still a valid portability hardening and is harmless on 3.13+.

**Fix and verification:** `tools/mvs/qualify_local_lb2.py:254-257` and `:6915-6916` now gate both `os.fchmod` calls on `POSIX_PERMISSION_BITS`. `grep` confirms there are no other `os.fchmod` calls in the tool. The POSIX path is unchanged.

### CR-04: Delta history scan misses new-commit blob bodies and commit bodies that the retired `--all` scan caught

**Status:** dispositioned — user-approved bounded pre-release scope, with a release-time compensating control.

**File:** `tools/public_content.py:628-649` (`_git_history_metadata`), `tools/public_content.py:810-814` (delta branch), `docs/releasing.md:47-53`

**Issue:** The delta scan reads only commit subjects, authors/committers, and changed paths (`--format=...%s` plus `--name-only`). It does not read commit bodies (`%b`) or any blob body reachable from `base..HEAD`. The retired `--all` scan read every reachable blob and commit body. A private file added and then deleted within the delta, or a private path/token in a commit body, therefore passes the PR gate.

**Evidence:** Reproduced in temporary repositories: a `notes.txt` blob containing `/Users/synthetic/private`, added and deleted within the delta, gave `scan_inputs(..., history_base=base)` → `outcome: pass`, `findings: []`, while `scan_inputs(..., history_revision="--all")` gave `outcome: fail`, `findings: [["personal-path"]]`; a commit body containing `/Users/synthetic/private` gave the same delta-pass/all-fail result.

**Compensating control (confirmed):** `.github/workflows/release.yml:422-441` runs `tools/public_content.py --root . --history-revision "$RELEASE_COMMIT"` over the downloaded archives. `tools/public_content.py:815-819` dispatches to `_git_history`, which uses `git rev-list --objects "$RELEASE_COMMIT"` and `cat-file` to scan every reachable blob body before publication. The release gate therefore still scans the delta blobs and commit bodies.

**Residual risk (precise):** The PR gate no longer detects this content at PR time. A blob added and then deleted in a PR, or a private path in a commit body, is already public in the PR's git history before the release-time gate runs. The release gate blocks publication but cannot unpublish the PR history; remediation requires a history rewrite, which is not guaranteed to remove already-fetched copies. The release-time gate is a backstop, not an equivalent PR-time control. This is accepted as the user-approved bounded scope; the residual risk should be recorded in the phase evidence and the PR body.

## Warnings

### WR-01: `base.sha` is the base-branch tip, not the merge-base; a stale PR branch fails `public-content`

**Status:** dispositioned.

**File:** `tools/workflow/ci_policy.py:391-394`, `tools/public_content.py:614-625`, `.github/workflows/ci.yml:186-190`

**Issue:** `github.event.pull_request.base.sha` is the tip of the base branch, not the merge-base. The new code requires it to be an ancestor of the PR head. A PR branch that has not merged the latest `main` fails the `public-content` job even though its delivered source is clean.

**Evidence:** Simulated `main` advancing after the branch point: `git merge-base --is-ancestor <main-tip> <feature-head>` rc 1; `_validate_history_base` raised `ContentError`. The local `suite_public_content` correctly uses `git merge-base origin/main HEAD` (`tools/verify_sdk.py:3641`).

**Disposition:** The protected branch requires strict up-to-date branches, so the final merge-time run is produced after an update-branch merge/rebase, which makes the then-current `base.sha` an ancestor of the PR head; the `public-content` job passes on that run. `fetch-depth: 0` fixes object availability in `ci-policy` (CR-01) and does not change the `public-content` ancestry semantics. Residual impact: intermediate CI runs on a stale branch fail with a misleading privacy error. Recommended follow-up: compute `git merge-base "$HISTORY_BASE" HEAD` in `produce_public_content`, as the local suite already does.

### WR-02: Merge-readiness counts are not bound to the aggregate artifact

**Status:** dispositioned (hardening).

**File:** `tools/workflow/ci_policy.py:65-68`

**Issue:** `validate_merge_readiness` only checks that `lane_count` and `assertion_count` are positive integers. It never reads or hashes the actual `ci-aggregate.json`, so a receipt with the correct SHA but stale or hand-edited counts passes. The independent-review block is likewise a self-attestation.

**Disposition:** The tool is a local self-attestation; the actual CI aggregate is the merge gate. Concrete impact: an operator error or stale counts can pass the local `merge-readiness` check without detection. Recommended follow-up: require the aggregate's `receipt_sha256`/`source_revision` (or a digest of the downloaded `ci-aggregate.json`) and bind the counts to it.

### WR-03: `suite_public_content` reports `assertion_count: 0`

**Status:** dispositioned.

**File:** `tools/verify_sdk.py:3653`

**Issue:** `suite_public_content` computes `assertion_count` as `sum(value for value in counts.values() if isinstance(value, int))`, but `counts` maps category names to dicts (`{"files": ..., "bytes": ...}`), so the sum is always 0.

**Evidence:** `python3 tools/verify_sdk.py --suite public-content` prints `"assertion_count":0,"control_cases":33`.

**Disposition:** The CI aggregate reads the producer receipt's `assertion_count`, which `produce_public_content` computes via `public_content_control_counts` and which the `test_ci_policy.py` output shows as `1765`; the 0 is confined to the local suite summary. Impact: the local preflight receipt under-reports assertions, but the hosted gate is unaffected. Recommended follow-up: use `public_content_control_counts` in the suite or sum the correct numeric fields.

### WR-04: Normal fuzz-corpus wrapper timeout equals the new CTest bound

**Status:** dispositioned (deferrable).

**File:** `tools/verify_sdk.py:3129-3134`; `CMakeLists.txt:1131`

**Issue:** `collect_audio_call_lane("sdk-debug")` uses a 300-second `run` timeout, equal to the new `mvs_import_fuzz_corpus` CTest `TIMEOUT 300`. A corpus that approaches the CTest bound is killed by the Python wrapper first, producing "native call corpus omitted successful/rejected calls" instead of a CTest timeout.

**Disposition:** The normal corpus measured 108.2 seconds (`docs/testing.md:907`), so the normal 300-second wrapper has roughly 2.8x headroom today. The sanitizer lane has since moved to a 900 s CTest bound and a 960 s wrapper (`CMakeLists.txt:1141`, `tools/verify_sdk.py:3135`), so the sanitizer wrapper outlives its CTest bound by 60 s; 960 s equals 900 s + the 60 s audio-corpus bound, leaving zero margin at the exact worst case but ample margin against the measured 576.9 s suite. The normal 300 s wrapper == 300 s CTest equality remains the sharper residual. This is deferrable; the residual risk is a slow normal runner approaching 300 seconds. Recommended follow-up: raise the normal wrapper to 360-400 seconds and update the stale 180-second comments.

### WR-05: The 512 MiB history-metadata bound is enforced after full buffering

**Status:** dispositioned (hardening).

**File:** `tools/public_content.py:638-648`

**Issue:** `_git_history_metadata` calls `subprocess.run(..., stdout=PIPE)` and only then checks `len(result.stdout) > MAX_TOTAL_BYTES`. A PR with many commits or very large commit subjects can allocate more than 512 MiB before the check.

**Disposition:** The bound limits acceptance, not runner memory; the public-content job's 15-minute timeout bounds runtime but not memory. An adversarial PR could cause memory pressure. Recommended follow-up: stream with `Popen` and cap the read, or use bounded `git log` options.

### WR-06: `suite_public_content` fails on an empty delta (e.g., on `main`)

**Status:** dispositioned.

**File:** `tools/verify_sdk.py:3641-3645`, `tools/public_content.py:645-646`

**Issue:** The suite derives its base with `git merge-base origin/main HEAD`. When the branch is `main` (or otherwise equals `origin/main`), the delta is empty, `git log HEAD..HEAD` produces zero bytes, and `_git_history_metadata` raises "publishable history is empty or unavailable", failing the suite.

**Disposition:** This is a local-suite edge case. The hosted `public-content` job uses `produce_public_content` with a non-empty push/PR delta, so the gate is unaffected. Impact: `python3 tools/verify_sdk.py --suite public-content` on `main` fails. Recommended follow-up: treat an empty delta as a clean zero-commit result, or skip the scan when `base == HEAD`.

### WR-07: `docs/releasing.md` scope statement is ambiguous between the PR gate and the release-time history scan

**Status:** dispositioned (documentation clarity).

**File:** `docs/releasing.md:42-53`; `.github/workflows/release.yml:422-441`

**Issue:** The document says the Linux release job "scans the repository history", then says "historical blob bodies in already-public commits are out of scope for this pre-release scan". The first sentence describes the release-time Linux job (full history scan); the second describes the delta-metadata PR gate. The two are adjacent and both called "pre-release", so the scope boundary is easy to misread.

**Disposition:** This is not a functional conflict: the release-time job still scans reachable blob bodies, and the PR gate is the bounded delta scan. Recommended follow-up: explicitly name the PR gate and the release-time Linux job in separate sentences.

## Info

### IN-01: Stale "180-second" comments after the CMake bound changed to 300

**Status:** dispositioned. `tools/verify_sdk.py:2073-2075` and `:3131-3133` still say 180 seconds; `CMakeLists.txt:1131` is 300. Update the comments in a follow-up.

### IN-02: Docs say the 900-second lane timeout is macOS-specific; the code applies it to every `mvs` lane

**Status:** dispositioned. `docs/testing.md:911-912` vs `tools/verify_sdk.py:2076`. Documentation clarification only.

### IN-03: `validate_merge_readiness` accepts a boolean `schema_version`

**Status:** dispositioned. `tools/workflow/ci_policy.py:52` accepts `True` because `True == 1`; use `type(...) is int` in a follow-up.

### IN-04: Tests create ignored `local/...` directories without cleanup

**Status:** dispositioned. `tests/libretro/test_lb2_frontend.py:9054-9057`, `tests/libretro/test_retroarch_smoke.py:1361-1364`, `:1638-1642`. Test hygiene only; no product impact.

### IN-05: Capture-inventory type annotations assume a 5-tuple on every host

**Status:** dispositioned. `tools/mvs/qualify_local_lb2.py:5677`, `:5741`; `capture_identity` returns a 4-tuple on Windows. Type-only.

### IN-06: Cross-module call to the private `_bounded_replay_dense_ranges`

**Status:** dispositioned. `tools/mvs/qualify_local_lb2.py:8898`, `:10949`. Maintainability follow-up.

### IN-07: Unused `SOURCE_REVISION` env in the matrix-log scan step

**Status:** dispositioned. `.github/workflows/ci.yml:241`; the command now uses `HISTORY_BASE`. Remove or use it to bind the scan head.

### IN-08: Tests do not cover the two new CI failure modes

**Status:** dispositioned. `tests/workflow/test_ci_policy.py:620-626` was updated for CR-02, but the hosted workflow assertions at `:894-897` still do not check the `ci-policy` checkout `fetch-depth: 0`. Add that assertion to guard CR-01.

---

## Disposition Summary

| Status | Count |
|---|---|
| Resolved | 3 (CR-01, CR-02, CR-03) |
| Dispositioned | 16 (CR-04, WR-01..WR-07, IN-01..IN-08) |

The per-finding disposition table is in
`15-REVIEW-DISPOSITION.md`.

_Reviewed: 2026-12-16T22:29:56Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: deep_
