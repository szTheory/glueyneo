---
phase: 07-sound-and-scenario-qualification
plan: "07"
subsystem: qualification
tags: [C17, installed-consumer, documentation, provenance, source-identity, headless, review]
requires: [07-05, 07-06]
provides:
  - Executable installed C sound recipe bound to existing real consumer and relocated package checks
  - Exact workload, conversion, ownership, oracle, route and unresolved listening scope
  - Current61-item original/dependency rights inventory with immutable source bindings
  - Independently reviewed repairs for SDK source identity and BIOS-role wording
affects: [phase-verification, verify-work]
actuals:
  tokens: 16564
  tasks: 2
  commits: 7
plan_head_after: 06a69855
tech-stack:
  added: []
  patterns:
    - Share one recipe validator across docs, installed-consumer and relocated-package checks
    - Check actual source-byte mutations and dirty pathspec coverage for evidence dependencies
key-files:
  created: []
  modified:
    - docs/audio-contract.md
    - docs/first-playable-build.md
    - docs/ownership-and-errors.md
    - docs/mvs-media.md
    - docs/rights-inventory.md
    - tests/consumers/test_playable_install.py
    - tests/consumers/check_package.py
    - tools/verify_playable.py
    - tools/sdk_evidence.py
    - tests/tools/test_verify_playable.py
    - tests/sdk/test_matrix_evidence.py
key-decisions:
  - Reuse the existing installed sound consumer and compare its real PCM/video traces; no duplicate consumer or dependency.
  - Bind the literal documented commands and API sequence, then execute all seven commands on the selected configuration.
  - Preserve the generated historical Phase04 frontend status block and the current private listening residual.
  - Retain failed and intermediate runs; repair evidence/source closure rather than relaxing a gate.
requirements-completed: []
requirements-contributed: [API-06, SND-03, SND-04, QUAL-01, QUAL-02, QUAL-04]
coverage:
  - id: D1
    description: The documented installed C create/load/query/frame/reset/destroy path reaches signal-qualified PCM through the real original sound consumer and relocated static/shared packages.
    requirement: QUAL-01
    verification:
      - kind: integration
        ref: "Seven literal documented commands executed; SDK_SOUND four frames and tone/fire/release pass; package/reference selection5/5 in9.15s"
        status: pass
      - kind: unit
        ref: "InstalledSoundRecipeTest5/5; missing command/source, stale API and changed executable sequence reject"
        status: pass
    human_judgment: false
  - id: D2
    description: Current docs distinguish source/native/adapter/recorder/route/physical-listener evidence and original fixture/private-game scope, with exact original-only source rights.
    requirement: QUAL-04
    verification:
      - kind: integration
        ref: "tools/verify_playable.py --check-docs pass; public_content.validate_repository_inventory pass61items; independent46-file review clean"
        status: pass
    human_judgment: false
  - id: D3
    description: SDK identity changes with replay/recipe dependency mutations and reports their dirty pathspec; current documented procedures run from a complete committed snapshot.
    requirement: QUAL-04
    verification:
      - kind: unit
        ref: "test_matrix_evidence.py:11 tests plus standalone matrix/sanitizer controls pass; reviewed repaird597e9ff"
        status: pass
      - kind: e2e
        ref: "--clean --headless at e6c9fa66:pass;61/61 public CTests, real installed static/shared sound consumers and chip linkage; frontend not-run"
        status: pass
      - kind: integration
        ref: "owned-debug full suite79/79 in178.10s; five original doc-fixture failures repaired"
        status: pass
    human_judgment: false
  - id: D4
    description: Physical audibility and recognizable selected-scene music/firing are preserved as unresolved instead of inferred from machine receipts.
    requirement: SND-04
    verification:
      - kind: other
        ref: "Plan05 D3 remains unknown; docs and independent review retain that residual"
        status: unknown
    human_judgment: true
    rationale: "The actual recorder is upstream of device output/mute; the exact physical/semantic listening claim still requires the narrow later observation. Documentation and byte equality cannot supply it."
duration: current execute continuation
completed: 2026-10-24
status: complete
---

# Phase07 Plan07: Installed sound instructions and reviewed claims

**The existing real installed C sound consumer now has an executed, automatically bound recipe and exact reviewed evidence limits.**

## Accomplishments

- Documented the public create/load/capacity/frame/reset/destroy sequence, v1 sizes, buffers, generated/delivered/discarded counts and cleanup. All seven literal commands ran on the selected macOS/Ninja setup; the installed original consumer reported four frames and passing tone/fire/release checks.
- One validator in `test_playable_install.py` binds the commands and API sequence to the same C source used by the actual installed-consumer and relocated static/shared package paths. Existing diagnostic consumers, installed target/export checks and native-reference comparisons remain intact.
- Reconciled native clock/conversion/capacity, callback consumption, fixture family scope, private scene and actual recorder/route outcomes. Source ancestry stays distinct from hardware truth. Physical audibility and recognition remain unknown. The old generated Phase04 frontend status block remains pinned to its own historical receipt.
- Audited current public rights candidates: eleven missing original test/consumer sources were independently checked and added; twelve stale first-party records were refreshed to exact committed blobs. Imported dependencies/notices were unchanged. The source inventory passes61items.
- Independent implementation/security review covers46 files and is clean after two resolved warnings. The required whole-phase coverage/security/goal assessment is the following execution gate, not named UAT or shipping.

## Task commits

1. Task01 documented installed-consumer tracer: RED `f5e542e7`, implementation `1c6fa1a7`.
2. Task02 exact claims/rights: `2f7e9731`; source-identity RED `72d4f8ed`, repair `d597e9ff`, refreshed proof `e6c9fa66`; narrowly re-reviewed wording repair `06a69855`.

The [review](07-REVIEW.md) preserves WR-01/WR-02 and their dispositions. No external dependency, public ABI, chip/core timing or game-specific runtime path changed in this plan.

## Verification

- Executed all seven literal documented commands using the existing real C sound consumer: exit0, four frames, tone/fire/release pass. This exposed and repaired an initial incorrect diagnostic source path; the failed log remains retained.
- Recipe regressions5/5 pass, including missing source and baseline-valid mutation fixtures.
- Relocated static/shared package build/consumer selection plus reference fixture5/5 passes in9.15s. Full C17 install/consumer checks use actual output and exact current native trace comparison.
- Ten affected documentation tests pass in48.867s after completing their temporary source fixtures.
- SDK matrix script passes11 tests and its standalone identity/outcome/count/timing/cost/sanitizer controls. Its positive MVS case requires the exact current16-test inventory; negative controls exercise current denominators.
- Final owned-debug configure/build and CTest pass79/79 in178.10seconds. This includes current qualification-runner183 tests. The initial full suite's five documentation-fixture errors are preserved.
- Clean committed-source `--clean --headless` at `e6c9fa66` passes:61 completed passing public CTest records,156.147s CTest lane, real installed consumers, candidate source/linkage gates and immutable source snapshot checks. Receipt explicitly says `qualification_scope:public-core-headless` and frontend `not-run`. It precedes only the subsequent wording clarification and planning/review records; runtime/validator code is the same. Current docs gate passes after that wording change.
- Current rights path/digest/notice coverage passes61items. No private capture/media data or personal absolute path was added to public docs.

## Repairs and preserved failures

The first recipe execution used a staged-only relative diagnostic name, which does not exist in the repository consumer source directory. The command now names the repository example, and validation checks that exact source exists. Completing the temporary documentation fixture with that same example repairs five errors without changing any predicate or runtime.

WR-01 identified omitted replay helper/test paths in SDK aggregate identity. The repair adds both and the directly consumed audio contract. The mutation test changes real temporary source bytes, verifies the digest changes and checks the collector includes each path in its Git dirty query. Its synthetic identity-only artifacts are not runtime correctness evidence. An initial extra header assumption failed the missing-source guard and was removed because no such header exists; the final test covers three actual dependencies. The standalone matrix positive control also exposed its older ten-test denominator after the prior sixteen-test expansion; exact current inventory and boundary negatives were corrected.

WR-02 identified ambiguous exclusion of all BIOS while the generated GNMV fixture has original launch code in its BIOS role. The guide now names that synthetic role and excludes commercial game ROM/production-SNK BIOS explicitly. Independent focused re-review resolved both warnings. No original failure was changed into success, no golden or acceptance threshold was adjusted, and no GUI ran in Plan07.

The first clean snapshot at `2f7e9731` failed the same incomplete documentation fixtures and remains retained separately from the passing run. Tests are tied to their actual identities, rather than treated as evidence for uncommitted future changes.

## Remaining scope and next action

Plan07-07 is complete2/2; all seven plans/17 tasks are executed. Phase07 acceptance remains incomplete pending its configured final gates and the actual listening residual. All six Phase07 requirements remain Pending; this summary does not mark requirement/UAT/phase acceptance or a release.

Proceed only with the configured execution coverage, security, review-disposition, regression and goal-verification gates. Pause before named verify-work/UAT, shipping or the next phase. No game window is queued.

## Self-Check: PASSED

The documented C tracer was executed before broader claims were reconciled. Current installed/package, source-identity, docs, full owned and immutable public headless checks pass at the identities above; independent review has no open finding. The unproved physical/semantic claim remains explicitly unknown.
