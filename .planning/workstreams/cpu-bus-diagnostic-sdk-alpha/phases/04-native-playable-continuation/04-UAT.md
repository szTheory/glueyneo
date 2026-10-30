---
status: complete
phase: 04-native-playable-continuation
source: [04-01-SUMMARY.md, 04-02-SUMMARY.md, 04-03-SUMMARY.md, 04-04-SUMMARY.md, 04-05-SUMMARY.md, 04-06-SUMMARY.md, 04-07-SUMMARY.md, 04-08-SUMMARY.md, 04-09-SUMMARY.md, 04-10-SUMMARY.md, 04-11-SUMMARY.md]
started: 2026-10-26T19:49:51.244777Z
updated: 2026-10-30T12:12:20.203336Z
evidence_revision: 7728404880b46f654d548268c2a339d82f41637d
historical_evidence_revision: 66004aeb25a28aeb3a572865e7097f24cb4da5fc
evidence_mode: affected-reruns-and-retained-source-bound-evidence
human_checks_required: 0
---

## Current Test

[testing complete]

## Tests

### 1. 04-01-D1
expected: Diagnostic CPU/RAM capture, restore, and independent continuation witness
result: pass
source: automated
coverage_id: 04-01-D1
verification: E1, E2
reconciliation: R1

### 2. 04-01-D2
expected: Normalized media identity, independent compatibility IDs, and SHA-256 known-answer vectors
result: pass
source: automated
coverage_id: 04-01-D2
verification: E1, E2
reconciliation: R1

### 3. 04-01-D3
expected: CTest labels/timeouts and inventory of diagnostic and future MVS state fields
result: pass
source: automated
coverage_id: 04-01-D3
verification: E1, E2
reconciliation: R1

### 4. 04-02-legacy-1
expected: Canonical Z80 in-flight microinstruction state resumes on independent buses with ordered traces, memory, pins and cycles preserved.
result: pass
source: automated
coverage_id: 04-02-legacy-1
verification: E2

### 5. 04-02-legacy-2
expected: Malformed Z80 state and staging allocation failures reject without changing live or peer continuation.
result: pass
source: automated
coverage_id: 04-02-legacy-2
verification: E2

### 6. 04-03-legacy-1
expected: YM state restores nonzero PCM, timer and IRQ continuation with callbacks rebound to the destination.
result: pass
source: automated
coverage_id: 04-03-legacy-1
verification: E1, E2
reconciliation: R1, R2

### 7. 04-03-legacy-2
expected: Nested YM malformed data and swept C++ allocation failures reject safely across the C boundary.
result: pass
source: automated
coverage_id: 04-03-legacy-2
verification: E1, E2, E3
reconciliation: R1, R2

### 8. 04-04-D2
expected: Normalized MVS identity and capture boundaries reject mismatched media and malformed nested schemas without changing the prior continuation.
result: pass
source: automated
coverage_id: 04-04-D2
verification: E1, E2
reconciliation: R1

### 9. 04-04-D1
expected: A matching loaded MVS instance resumes the tested guest, video, PCM, and deterministic time future while keeping destination SRAM storage and caller buffer ownership stable.
result: pass
source: automated
coverage_id: 04-04-D1
verification: E1, E2
reconciliation: R1

### 10. 04-05-legacy-1
expected: Meaningful CPU, memory, board, sound and YM omissions fail at their intended future-observation assertions.
result: pass
source: automated
coverage_id: 04-05-legacy-1
verification: E1
reconciliation: R1

### 11. 04-05-legacy-2
expected: Repeated restores and distinguishable interleaved/concurrent instances preserve exact futures, caller buffers and retained SRAM addresses.
result: pass
source: automated
coverage_id: 04-05-legacy-2
verification: E1, E3
reconciliation: R1

### 12. 04-06-D1
expected: Hostile outer/nested state corpus proves bounded rejection, validator reachability and continuation preservation.
result: pass
source: automated
coverage_id: 04-06-D1
verification: E1, E2
reconciliation: R1, R3

### 13. 04-06-D2
expected: C and C++ restore allocations are failed one by one with unwind, retained-owner, peer and eventual-success checks.
result: pass
source: automated
coverage_id: 04-06-D2
verification: E1, E2
reconciliation: R1

### 14. 04-06-D3
expected: State recipe minimizer preserves the exact assertion and rejects clean, unrelated, crashing, sanitizer and timeout controls.
result: pass
source: automated
coverage_id: 04-06-D3
verification: E1, E2
reconciliation: R2

### 15. 04-07-D1
expected: Fresh diagnostic and MVS importers continue exact futures after exporter exit, with independent media and distinguishable peers.
result: pass
source: automated
coverage_id: 04-07-D1
verification: E1, E2
reconciliation: R1

### 16. 04-07-D2
expected: Distinct full-SDK Debug and Release processes exchange and continue diagnostic and MVS state in both directions.
result: pass
source: automated
coverage_id: 04-07-D2
verification: E1, E2
reconciliation: R1

### 17. 04-07-D3
expected: The complete full-SDK Debug suite and named support matrix pass with explicit platform and source limits.
result: pass
source: automated
coverage_id: 04-07-D3
verification: E1, E2

### 18. 04-08-D1
expected: Public native-state tests are required, measurable, dispatched through existing CI lanes, and included in sanitizer routes.
result: pass
source: automated
coverage_id: 04-08-D1
verification: E1, E3, E4
reconciliation: R1, R6, R7

### 19. 04-08-D2
expected: A public fixture exercises the local qualifier subprocess and comparison path without private game media.
result: pass
source: automated
coverage_id: 04-08-D2
verification: E2
reconciliation: R4

### 20. 04-08-D3
expected: The already selected private MVS scene continues across independent processes with exact future observations and retained host ownership.
result: pass
source: automated
coverage_id: 04-08-D3
verification: E1, E5
reconciliation: R5

### 21. 04-08-D4
expected: Debug, release, hostile-input, invalid-restore, and instance-isolation evidence passes on the recorded Darwin arm64 toolchain.
result: pass
source: automated
coverage_id: 04-08-D4
verification: E1, E2
reconciliation: R1, R7

### 22. 04-08-D5
expected: State import rejects unsupported register and payload details atomically while preserving arbitrary byte state and compatibility identity checks.
result: pass
source: automated
coverage_id: 04-08-D5
verification: E1, E5
reconciliation: R1, R5

### 23. 04-09-D1
expected: Forged MVS sound YM IRQ mismatch is rejected before live mutation with the existing CPU_STATE/MVS_SOUND error and section-relative offset.
result: pass
source: automated
coverage_id: 04-09-D1
verification: E1, E2
reconciliation: R1, R3

### 24. 04-09-D2
expected: The admission test bypass is active once, consumed even when its stage allocation fails, and absent from the production archive.
result: pass
source: automated
coverage_id: 04-09-D2
verification: E2, E7
reconciliation: R1, R3

### 25. 04-09-D3
expected: Rights digests and project-owned source revisions match the six changed shipped files.
result: pass
source: automated
coverage_id: 04-09-D3
verification: E6
reconciliation: R3

### 26. 04-10-D1
expected: Forged YM timer and busy relations are rejected while boundary-valid states remain accepted.
result: pass
source: automated
coverage_id: 04-10-D1
verification: E1, E2
reconciliation: R1, R2, R3

### 27. 04-10-D2
expected: All five controls prove the active validator and fail only at the intentional expected-rejection assertion.
result: pass
source: automated
coverage_id: 04-10-D2
verification: E1, E2
reconciliation: R1, R3

### 28. 04-10-D3
expected: Rights rows match the recorded fixture, recipe corpus, and reporter test bytes.
result: pass
source: automated
coverage_id: 04-10-D3
verification: E6
reconciliation: R3

### 29. 04-11-D1
expected: The capture boundary and YM relation claims match the implementation, with a five-row check-to-recipe map.
result: pass
source: automated
coverage_id: 04-11-D1
verification: E8
reconciliation: R8

### 30. 04-11-D2
expected: Public-fixture continuation, hostile-input, sanitizer and policy checks pass; the selected private scene also passes in the current runtime.
result: pass
source: automated
coverage_id: 04-11-D2
verification: E1, E2, E3, E4, E5
reconciliation: R1, R2, R3, R4, R5, R6, R7

### 31. 04-11-D3
expected: The historical rights-digest failure is corrected without rewriting 04-08, and current source-tree rights and identity checks pass.
result: pass
source: automated
coverage_id: 04-11-D3
verification: E6
reconciliation: R3

## Summary

total: 31
passed: 31
issues: 0
pending: 0
skipped: 0
blocked: 0

## Gaps

None. The initial phase-goal WR-02 failure is closed by the independent current
[verification](04-VERIFICATION.md); its original failed report remains in history.

## Historical evidence ledger — 2026-10-26

The original acceptance execution used source `66004aeb25a28aeb3a572865e7097f24cb4da5fc`,
Darwin arm64, AppleClang 21.0.0.21000101, CMake 4.4.3 and Ninja 1.13.2.
No runtime/test/build source changed during verification. Later administrative
planning changes do not broaden these results.

| ID | Automated route | Observed result |
|---|---|---|
| E1 | `python3 tools/verify_sdk.py --suite state` | 13/13 named cases; 2,580 assertions; 48.98 s; includes fresh-process and actual bidirectional Debug/Release exchange |
| E2 | `ctest --preset sdk-debug --no-tests=error --output-on-failure` | 74/74 passed; zero skipped; 357.33 s; includes chip admission, qualifier self-test, metadata and compiled SDK consumers |
| E3 | `python3 tools/verify_sdk.py --suite sanitizer` | ASan+UBSan 10/10; TSan 3/3; 579,076 aggregate assertions; 91.69 s |
| E4 | `python3 tools/verify_sdk.py --suite ci-policy` | 2/2 policy checks passed; existing CI dispatch retained |
| E5 | `python3 tools/mvs/qualify_local_state.py --run-local --config local/qualification/phase06-contract.json` | 31 assertions; four future frames; independent processes, exact future traces, atomic invalid import and historical SRAM restoration all true |
| E6 | `PublicContentTests.test_repository_inventory_matches_recorded_fixture_and_dependency_bytes`; `public_content.scan_inputs(history_text='')` | Inventory passed; current-source scan passed with zero findings; no full-history scan pass claimed |
| E7 | `nm build/sdk-debug/libglueyneo.a` filtered for `test_bypass` | Zero production bypass symbols; independent verifier checked admission-only one-shot behavior |
| E8 | Independent verifier cross-check of the five-row relation map against validators and executing hostile recipes | IRQ, both timer-running directions, active-deadline maximum and busy-window checks match the docs; explicit unenforced relations remain named |

State evidence: relevant source SHA-256
`0d5f69f832bde2aad000b168ed2997c4d1d48c6a44cfddf4651085b226947918`;
state log SHA-256
`66add647a7105ddcd7ab764f277bfca0c6ada362431e1e80043b937d2264c3ff`.
The independent report owns the covered-file fingerprint and requirement verdict.

## Automation disposition and reopening rule

PROJECT-D-45, reaffirmed by the user on 2026-10-26, governs this session and
future work. Zero human checks remain for the accepted native scope. No
confirmation summary or optional gameplay is an acceptance prerequisite.

The installed classifier found 25 structured deliverables with no errors and
three legacy summaries; six prose-derived checks cover those legacy outcomes.
04-04 D1 historically requested human judgment because staging bounds were
unmeasured. The later object/work-bound proof and current hostile/OOM tests
close that machine claim; the historical summary is preserved unchanged.
04-11 recorded an unavailable private configuration in its earlier runtime.
One current preflight found it readable; the current local process check passed.
Neither a historical green flag nor an old unavailable context alone was used
as current pass evidence. All eleven bounded plan commit windows matched Git.

The recurring public tests already run through the existing CI/local entrypoints
and sanitizer routes. No new lane or dependency was needed. Private inputs,
states, traces, media/configuration identities and reports remain ignored/local.
This session ran local checks; it does not assert a new hosted CI run.

Do not reopen these rows for unchanged implementation, environment and criteria,
or for administrative planning edits. Rerun affected rows only when their
covered implementation, input, environment or acceptance criteria change, or
when a concrete regression appears. Preserve prior results and create a new
finding for a regression. An unchanged unavailable external input remains a
narrow blocker rather than a new gap plan or manual testing campaign.

Limits retained: one tested Darwin arm64 Debug/Release toolchain pair; no
hardware-fidelity, broad compatibility or performance claim. The full-history
content scan remains deferred at `history-total-limit`. Object/work bounds do
not measure allocator metadata, compiler stack frames or RSS. WR-01 is a
nonblocking range-hardening advisory assessed by the independent verifier.
Durable persistence and actual RetroArch save policies remain later phases.


## Current affected reconciliation — 2026-10-30

This section supersedes the historical ledger only for the affected checks
listed below. All 31 acceptance rows remain satisfied with **zero human
checks**. It is not a fresh 74/74 or 112/112 full-suite result. The original UAT
is retained byte-for-byte in [history/04-UAT-accepted-2026-10-26.md](history/04-UAT-accepted-2026-10-26.md).
The current goal report passes 5/5 and owns its unchanged covered fingerprint.

Fresh execution used `7728404880b46f654d548268c2a339d82f41637d`, Darwin arm64,
AppleClang 21.0.0.21000101, Debug, with the named full-SDK Release exchange
partner. No runtime, harness or test source changed in this verify-work step.
WR-04/WR-05 were repaired and independently reviewed in the preceding execution
step; [04-REVIEW-FIX.md](04-REVIEW-FIX.md) preserves their original failures.

| ID | Route / evidence | Result and scope |
|---|---|---|
| R1 | `python3 tools/verify_sdk.py --suite state` | Fresh 13/13 CTests, 2,619 assertions, 43.465 s including 2.213 s preparation. Hostile 48 cases / 1,085 assertions; OOM 856; actual bidirectional Debug/Release exchange 176. |
| R2 | `ctest --test-dir build/sdk-debug --no-tests=error -R '^(ym2610_admission\|sdk_state_minimizer)$' --output-on-failure` | Fresh 2/2, 0.69 s; timer overflow LIMIT/reset recovery and representable maximum deadline, plus bounded minimizer controls. |
| R3 | `python3 -m unittest tests.fuzz.test_state_controls tests.workflow.test_public_content`; `public_content.scan_inputs(history_text='')` | Fresh 31/31 tests in 12.841 s, including reporter denominator/fail-closed controls and exact rights/provenance. Source scan: zero findings. No all-history scan pass claimed. |
| R4 | `python3 tools/mvs/qualify_local_state.py --self-test` | Fresh public process-seam check: one case / 30 assertions, two future frames, independent processes, exact traces, historical SRAM and invalid-import atomicity. |
| R5 | Current [04-VERIFICATION.md](04-VERIFICATION.md), truth 1 and behavioral spot-check | Retained prior-step selected local-scene result at `728a5ed8`: 31 assertions / four future frames. `728a5ed8..77284048` changes only five planning/report files; no relevant implementation/input/environment changed. No repeated private campaign or new private observation claimed. |
| R6 | `python3 tools/verify_sdk.py --suite ci-policy` | Fresh 2/2 policy entrypoints, 12.820 s, including real documentation-contract handoff and fail-safe routing. |
| R7 | Retained `build/phase04-resumption/sanitizer-stable-summary.json` | Pass at `cee23b84`: 26 lane executions / 580,059 assertions. Rechecked all 119 recorded relevant source SHA-256 values: zero mismatches. This is retained stable-source evidence, not a fresh sanitizer campaign. |
| R8 | Current goal report's required-artifact, key-link and decision coverage | Retained verifier inspection of the relation map, supported boundaries and all 20 decisions. No covered file changed during this step. |

The state report's relevant-source SHA-256 is
`4bf291dd2a0491d84ffed7aa4106e79a63868ff2a2b1e9aeae35b0266d273499`;
its preserved CTest output SHA-256 is
`55fbbc3767c2c1a8a1ed8459bedc8b072c518106ecc15345682948ecc81b7446`.
The retained sanitizer summary SHA-256 is
`3db57dbfb767c8ecdf7d06e6e3a121f541b58c583aff4495692298008252455f`.
Fresh logs and classifier JSON are ignored under
`build/phase04-uat-2026-10-30-*`; no private media/configuration/output is copied
into this UAT.

The installed classifier reports 24 automatically covered structured entries,
one historical human-judgment entry and three legacy summaries, with no parse
errors. The existing 31-row mapping retains all six legacy outcomes. The
historical staging-bounds flag is resolved by the later object/work-bound proof
and executing OOM/hostile tests, as recorded in the original disposition; it
is not a new human checkpoint. Eight summaries with declared top-level commit
counts match their bounded Git windows; three later summaries omit that
optional scalar and retain their existing bounded commit evidence. No count
was invented. The verify-pre API gate passes using the phase's reasoned
no-external-integration declaration. Existing security has zero open threats;
validation/security post-hooks are already produced. The current-phase artifact
scan has no open UAT, verification gap or context question.

### CI/CD efficiency disposition

PROJECT-D-45 and [METHODOLOGY](../../../../METHODOLOGY.md#cicd-efficiency-review)
are reaffirmed for future execution, verification, shipping and release work.
Existing local/CTest entrypoints and Linux Clang state/sanitizer lanes already
provide recurring public coverage; no new dependency, job, cache or lane was
needed. The local state route spent 2.213 s preparing and about 41.25 s running
its substantive checks. Retain the preparation because it establishes the
separate Release process partner; retain fresh processes where isolation is
the assertion. Existing CI cancels obsolete runs, caps matrix parallelism at
two and selects full verification for unknown paths or diff failures.

The GitHub connector returned no PR-triggered runs for this exact local source;
its query does not enumerate all event types. No hosted timing/runner-minute
measurement or new hosted CI/CD run is claimed. No duplicate run was launched
for metrics. Revisit job/step critical path, queue/dependency waits and runner
cost at the next available real CI/release run; apply demonstrated low-risk
savings while preserving cold/package/downloaded-consumer checks and trust
boundaries. Do not make speculative tuning an acceptance gate.

Remaining required human observation: **none**. Reopen only affected checks for
relevant source/assertion/input/environment/criteria changes or a concrete
regression; administrative edits alone do not reopen acceptance. The next named
step is `$gsd-execute-phase 05 --ws cpu-bus-diagnostic-sdk-alpha` for that phase's
stale verification, after user continuation. Phase 05 is not started here, and
no milestone closeout or release is implied by Phase 04's completion.
