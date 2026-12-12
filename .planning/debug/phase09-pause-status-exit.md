---
status: investigating
trigger: Fresh exporter exits during first FRAMEADVANCE pause acknowledgment
created: 2026-11-12
updated: 2026-11-12
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: investigating
---

## Symptoms

- Frozenf9b2d3f2 fresh compatibility47.908s+strict, route67.587s+strict, paired audio141.655s/finalization/strict all pass. Cleared external-instance hold remains incident history; current cleanup empty.
- Fresh continuation fails after67.217s, statusblocked_or_unknown, stageinput: RetroArch exited before stdin command reply. Trace points to _wait_for_private_paused_mvs_frontend GET_STATUS after first FRAMEADVANCE.
- Retained owned log3,254complete audio rows; target pause3,253 and capture3,433. No saved state/import/SRAM proof. Audio-driver warnings are present but causal link is unknown. No unchanged retry.

## Current Focus

hypothesis: the production GET_STATUS-capable process-local seed/export/import factories omit owned catalog bindings; the reviewed diagnostic with accurate isolated catalog successfully acknowledges pause. Historical NULL source branch stays UNKNOWN.
next_action: parent completes independent production review, freezes source, refreshes witness/strict manifests and reacquires genuine compatibility/route/audio/continuation/both-policy actuals; worker offline repair and required affected suites are finished. No frontend/native launch in worker.
test: verify owned catalog paths, basename lookup, nonempty systemid, byte bounds, core/source/config digests and unchanged config fields; retain VSyncON, capture3433/pause3253, cap3613/wall120 and exact bootstrap prefix.
expecting: production catalog isolation supported by the successful bounded diagnostic; full continuation/SRAM acceptance remains pending parent source freeze and fresh actuals.
bug_class: deterministic private diagnostic loss; confirmed null-copy crash, branch and metadata origin unresolved.
reasoning_checkpoint:
  hypothesis: omitted private catalog paths leave GET_STATUS-dependent sessions reliant on host catalog discovery; verified private core/static metadata and explicit paths remove that reliance.
  falsification_test: real-factory/startup regression fails without catalog preparation or with redirected/missing/mutated catalog and passes with exact owned bytes; future production actuals may still disprove end-to-end effectiveness.
  candidate_causes:
    - config: continuation factory omits catalog bindings present in working route and successful diagnostic
    - environment: frontend metadata lifetime or host catalog/default cache state; historical NULL branch remains unresolved
  and_gate: no for the reproducible isolation-contract defect; omitted explicit catalog config alone causes host dependency. Historical crash may involve multiple conditions and is not fully diagnosed.
  confirming_evidence:
    - parent PID, image UUIDs and completion time positively bind the crash to the owned exporter
    - the return PC identifies one shared copy call, not a distinct source branch
    - matching libc assembly saves caller x21 and reuses x21 for the source before strlen; raw crash x21 therefore cannot recover caller core_info
    - first/second query regression RED on original diagnostic path, GREEN after bounded private schema preservation
    - diagnostic02 retained four PAUSED neogeo status replies, exact3257 prefix and stable complete rows, clean quit and empty frontend set under isolated catalog config
    - real factory regression fails RED because catalog preparation is absent; no native/frontend process starts
  blind_spots: no saved caller register/stack memory in IPS; neither NULL library_name nor intervening metadata teardown is established
  fix_rationale: preserve diagnostic repair and add only the precise accurate catalog isolation supported by diagnostic02; retain all existing pause/input/state/SRAM checks and limits.

### Superseding register interpretation

The original fallback attribution in the historical evidence below is withdrawn.
Exact matching caller/callee assembly in ignored
`build/phase09/pinned-pause-flow-audit.md` shows raw IPS x21 belongs to
`_platform_strlcpy`/`_platform_strlen`: it holds the selected NULL source, not
the caller core-info pointer. The shared return offset+260 and prepared x24
fallback address do not choose a branch. Both unchecked candidate strings stay
possible. Do not investigate teardown as a proven cause or treat omitted
private metadata paths as a proven repair.

## Evidence

- checked: saved actual result, owned log and stdout mirror
  found: failure is first GET_STATUS at line11080; owned log ends at3254 complete audio rows, stdout ends inside3252; no retained GET_STATUS, EOF, shutdown or exhaustion marker
  implication: stdout buffering exists; logs do not establish normal exit versus signal/crash, and audio warnings alone are not causal evidence
- checked: export owner construction and retained configuration
  found: source calculates capture3433 plus lead180 = max-frames3613; config has video_vsync=true, audio_driver=null, pause_nonactive=false; actual launch argv and effective poll setting are not retained
  implication: calculated cap is a hypothesis input, not proof of the executed exit branch
- checked: knowledge base/common patterns and fault localization availability
  found: no matching prior resolution; swallowed error/data-contract mismatch matches deterministic diagnostic loss; no per-test coverage spectrum available
  implication: use direct integrated RED/GREEN reproduction; SBFL skipped, no new dependency
- checked: integrated synthetic failure through OwnedContinuationFrontend.query and run_private_state
  found: first and second GET_STATUS cases both fail RED with KeyError diagnostic; repair preserves schema/exit/protocol/request/query/launch facts and fixed public receipt, both cases GREEN
  implication: deterministic observability defect confirmed independently of actual exit cause
- checked: macOS crash report against failed invocation and immutable loaded-image UUIDs
  found: report capture time matches exporter logfile final mtime and continuation completion within milliseconds; parentPid23144 equals wrapper current-child qualification PID; observed-core and frontend arm64 UUIDs exactly match pinned binaries; fault is SIGSEGV11 null pointer in strlen -> strlcpy -> command_get_status -> stdin poll -> core_input_state_poll_late -> retro_joypad_pressed -> retro_run
  implication: actual exit was a crash inside GET_STATUS, not normal frame-cap/replay EOF exit; exact nullable source argument remains under independent pinned-source investigation
- checked: first full affected Python suite invocation from tests/libretro cwd
  found: 608 tests in32.206s; one Phase08 report-write test failed because its relative local/qualification output assumes repository-root cwd; no acceptance inference made
  implication: rerun identical suites from repository root with PYTHONPATH=tests/libretro; preserve original failed invocation as diagnosis evidence
- checked: affected Python suites from repository root
  found: PYTHONPATH=tests/libretro python3.14 -B -m unittest test_retroarch_smoke test_lb2_frontend passed608 tests in23.616s with one existing skip
  implication: diagnostic preservation has no observed adjacent Python regression; frontend actual behavior remains untested
- checked: precise source revert/reapply and allowlist mutation
  found: reverting only owned source repair to HEAD makes integrated test RED; restoring makes it GREEN; deleting exit_code allowlist key makes test RED; restore GREEN; logs in ignored build/phase09/pause-exit-offline-checks
  implication: regression detects the actual diagnostic-loss mechanism, not merely an asserted status
- checked: installed pinned arm64 binary disassembly and crash callee-saved registers
  found: command_get_status starts0x1012ed14c; crash offset260 is return PC0x1012ed250 after strlcpy at0x1012ed24c. The argument setup selects runloop_state system.info.library_name when x21 core_info is zero; crash x21 is zero, so the null source is library_name, not core_info system_id. Frontend source command.c1054-1059 agrees.
  implication: actual crash mechanism confirmed; parent owns investigating metadata initialization/lifetime in native/frontend source. A new frontend launch is unnecessary to establish the crash branch.
- checked: parent-reported owned core metadata implementation and callback harness
  found: parent inspected retro_get_system_info and reports library_name is unconditionally set to Glueyneo after the null-info guard; callback_harness checks metadata
  implication: no core-null or conditional core metadata repair is supported; pinned frontend initialization/lifetime remains the investigation target, and any workaround must preserve real pause assurance without fabricated metadata
- checked: continuation configuration versus route preparation and tracked owned core-info
  found: _continuation_work_tree never sets libretro_directory or libretro_info_path; failed exporter config confirms both absent. Route prepare_invocation copies a core as glueyneo_libretro.dylib beside matching info/glueyneo_libretro.info and binds both paths, but fresh-state uses the manifest pinned glueyneo_libretro_observed.dylib and ignores that prepared route config. Tracked info truthfully declares Glueyneo/neogeo; generated info includes a build-source version requiring provenance care before reuse.
  implication: explicit isolated metadata/basename wiring is a supported candidate to avoid absent core_info; exact pinned directory/lookup rules are pending the source investigator before a repair is selected, and this does not explain why fallback library_name is NULL.
- checked: generated info version versus embedded pinned binary version, and source investigator lookup findings relayed by parent
  found: generated/route-copied info display_version uses source38f49e while both pinned dylibs embed source9b5f449b. Source investigator reports observed basename normalizes to glueyneo_libretro.info and a nonempty core directory is needed for discovery; successful dynamic LOAD_CORE_PERSIST also requires core_info_load/current object. Missing info fields alone would enter the core_info branch, unlike the observed NULL fallback.
  implication: do not copy stale version metadata or claim absent directory bindings explain the crash. Startup alternate branch or intervening CORE_INFO_DEINIT/lifetime event must be established before a metadata repair; explorer owns that remaining source analysis.
- checked: source investigator's completed pinned direct -L startup/default-path and metadata lifetime trace
  found: direct -L plain-core startup runs CORE_INIT -> CORE_INFO_INIT -> LOAD_CORE_PERSIST; HAVE_DYNAMIC rejects failed core_info_load. Missing explicit config directories can be supplied by frontend defaults or LIBRETRO_DIRECTORY. Missing info fields alone do not null the current object. System info is populated at core init with a nonnull fallback even for null core metadata; owned callback returns Glueyneo. The only identified system-info free/reset is shutdown cleanup.
  implication: omitted prepared metadata bindings do not causally explain a successful core run with both current core_info and fallback library_name NULL. Actual crash mechanism remains confirmed; intervening teardown/reset or memory overwrite is unresolved and returns to parent ownership. No functional metadata wiring repair or invented wiring regression is justified.

- checked: ignored offline isolated catalog builder and real owner-only prototype readback
  found: build/phase09/build_catalog_diagnostic.py and 12 synthetic offline cases pass; local/qualification/phase09/catalog-diagnostic-assets-20261112-01 has the byte-identical pinned observed core under glueyneo_libretro.dylib, exact tracked static minimal info with nonempty systemid neogeo, and only libretro_directory/libretro_info_path added to the unchanged factory config. Unchanged production config validator and independent exact-delta/readback validation pass. Optional templated version/extensions omitted; no native metadata child or frontend was launched.
  implication: nonsecurity-changing diagnostic variation is reviewable, not a repair or qualification. Full strict prepare rejects build-identity-mismatch before creating its work directory; parent owns genuine frozen-source restoration/strict parent binding, remaining cache review and actual launch. Invocations, retained identities and limitations are in ignored build/phase09/catalog-diagnostic-review.md. Historical selected source remains UNKNOWN.

## Resolution

Production-isolation evidence (2026-11-12):
- Real `_continuation_work_tree` and `OwnedContinuationFrontend.start` regression
  was RED before repair. The original diagnostic-preserving module is retained
  ignored at `build/phase09/catalog-production-before.py`; no Git/stash/source
  overwrite was used for worker causal checks.
- Seven new catalog regressions cover canonical pinned bytes and tracked static
  metadata, digest equality across distinct owned workspaces, real seed factory,
  26 hostile startup mutations, byte-bound neighbors, missing POSIX UID API
  handling (no Windows ACL/support claim), and clean-quit output validation.
  Existing exporter/importer lifecycle tests use real synthetic source artifacts
  and assert each catalog requirement while retaining exact frame/pause/input gates.
- `build/phase09/catalog-production-causality.log` records isolated baseline RED,
  all four gate/hash/metadata mutants killed, and final reapply GREEN. Script
  verifies tracked source hash unchanged; no native/frontend child executes.
- Required repository-root affected Python suites pass615 tests in31.935s with
  one existing skip; final log `build/phase09/catalog-production-full.log`.
  Earlier full-run failure was a legacy `object.__new__` fixture missing the new
  default `catalog_required=false` field, preserved in
  `catalog-production-full-fixture-failure.log`; targeted fixture repair passed
  before the full rerun. Parent UID review finding was fixed with the established
  guarded API pattern, then final full and causal checks reran.
- No acceptance threshold, pin, cap, VSync, exact-row pause helper, state/SRAM/
  input rule or public receipt changed. No native/frontend/OS input/focus/permission
  operation occurred. Production actuals and independent review remain parent-owned.

root_cause: bound GET_STATUS SIGSEGV from NULL strlcpy source; branch between core_info->system_id and fallback system.info.library_name is unknown because raw callee registers do not restore caller context. Separate private diagnostic loss is a producer/report schema mismatch. Confirmed production isolation defect is omission of explicit owned catalog config in GET_STATUS-capable seed/export/import factories; diagnostic02 supports the catalog remedy without proving the entire historical crash cause.
fix: retained failure-only diagnostic preservation; GET_STATUS-dependent process-local seed/export/import factories now prepare byte-identical pinned core and exact static tracked neogeo metadata in fresh owner-only dirs, bind paths before config digests, launch the verified canonical copy and validate catalog before launch/after clean quit. No command order, pause behavior, limits, masks or acceptance predicate changed.
files_changed: [tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, docs/frontend-continuation.md]
oracle_type: specified isolated owned catalog/config/core contract; derived pinned frontend normalized basename and cache-path semantics; full continuation actual acceptance pending
verification:
  target_test: {result: pass, production_cases: seven catalog tests plus real seed/export/import factory and startup seams, boundary_neighbors: zero/one/max-1/max/max+1 core bytes; missing/empty/corrupt core and metadata; config redirects; prelaunch cache input; owner/mode/symlink and post-quit cache output checks}
  mutation_check: {result: pass, mutant_killed: startup gate deletion; copied-core hash comparison deletion; static-info comparison deletion; post-quit gate deletion, method: isolated in-memory candidate modules; no Stryker configured}
  no_op_deletion: {result: pass, deletion_justified_by_rca: false, note: adds verified private assets and identity gates; existing pause/state/SRAM/input/limit/receipt acceptance unchanged}
  adjacent_tests: {result: pass, suites_run: [test_retroarch_smoke, test_lb2_frontend], tests: 615, duration_seconds: 31.935, skip_note: one existing platform skip; initial legacy object.__new__ fixture failure preserved and repaired}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true, method: isolated original diagnostic-preserving baseline module; tracked source unchanged throughout}
  guardrail_verdict: accepted for offline production catalog isolation and retained diagnostic repair; historical crash branch and full continuation/SRAM acceptance remain pending parent-owned fresh actuals

## Current parent decision — debugger preflight and metadata experiment

The pinned frontend is hardened-runtime signed without Get task allow. The
read-only LLDB preflight launched no frontend and changed no settings. Apple's
[debugging entitlement documentation](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.security.cs.debugger)
explains why ordinary task-port debugging is unavailable for this target under
the existing security boundary. Root canceled attach before launch; no signing,
permission or security setting will change in this diagnostic.

Instead, prepare an ignored, reviewable catalog variation using a byte-identical
pinned observed core in a fresh owned directory and matching normalized
`glueyneo_libretro.info`. Bind the core and info directories explicitly, avoid
host catalog/cache inputs, and retain VSyncON, exact bootstrap/input/capture/
sentinel and all existing time/frame limits. Canonical tracked metadata fields
are authoritative for labels; optional display_version must come from the
actual pinned core or remain omitted, never from stale generated metadata.
A separate static-info-only metadata query may run within5s if required, without
retro_init, media load or guest frames. No frontend experiment is authorized
until the prototype/config delta is reviewed. This tests a candidate isolation
remedy; it does not prove which historical NULL branch was selected.

The pre-copy debugger proposal below remains an unexecuted historical option,
not the current launch plan.

## Parent diagnostic recommendation

Use one fresh owner-only background exporter diagnostic with the original
prefix, VSyncON, pins, framecap3613 and120-second wall limit. If locally
available without permission/security changes, attach a debugger only after
positive owned PID/start/executable/core/config checks; resolve the matching
frontend UUID and command_get_status+256 using its actual ASLR slide. Record
caller x21, selected x1 and x24 before the shared copy call. A NULL selected
source can then be assigned to its actual branch. Keep observations private,
terminate/reap only the owned diagnostic after capture, and produce no
qualification receipt. Do not patch process code, fabricate metadata, alter
pacing or infer caller state from callee registers. If scoped debugger access
is unavailable, preserve the exact limitation rather than widening access.

Independent diagnostic review WR-01 was resolved by separating monotonic
request/failure ordering from wall-clock crash-correlation timestamps. The
regression deliberately steps wall time backward; its targeted run passes.
Private field domains are explicit, and public receipt keys remain unchanged.
The prior whole affected suites passed; fresh actual acceptance remains pending.

## Scope and authority

Offline harness/test diagnosis/repair is authorized. Worker owns tests/libretro/retroarch_smoke.py, tests/libretro/test_retroarch_smoke.py, directly necessary tools/mvs/qualify_local_lb2.py/tests/libretro/test_lb2_frontend.py and this record/ignored diagnostics. Parent owns commits/provenance/global planning/witness/frontend actuals/C runtime. No frontend/native launch, focus/OS input/permissions/CUA, pacing/profile/pin/cap change or weakening validators. Preserve all accepted fixes and failures; shared codebase, no revert of others. A separate root-dispatched read-only explorer owns exact pinned frontend C control-flow analysis; coordinate rather than duplicate its source tour. No user action needed.


## Actual catalog diagnostic result and production decision — 2026-11-12 UTC

Strict prepare genuinely used frozen f9 source and unrelaxed current parent
receipts. Independent builder review findings were resolved by an explicit
catalog/config/source-only validation label and dated current status; separate
runner full prelaunch validation checks replay/media/scene/argv. Independent
runner review repaired exception-safe original-owned-child cleanup, preservation
of late QUIT readback failure, and host probe freshness at launch. Reports are
ignored build/phase09/catalog-diagnostic-independent-review.md and
catalog-runner-independent-review.md. No security/permission/signing change.

Actual01 preserved in local/qualification/phase09/catalog-diagnostic-strict-20261112-01/runner-record.json
stopped after VERSION, before any GET_STATUS, because the wrapper constructed
MVSObservationCollector after log startup. Its4.995s lifecycle cleaned up0 with
empty after-set and no postcheck error. This is wrapper failure, no catalog
hypothesis result. Parent fixed constructor ordering to match production's
prelaunch(None) / process assignment after start; fake execute now uses real
collector with nonempty fake startup log.22tests pass; precise in-memory revert
returns RED, retained build/phase09/catalog-collector-order-red.log. Independent
delta review is clean. Fresh no-replace02 preparation retains failed01.

Actual02 preserved in local/qualification/phase09/catalog-diagnostic-strict-20261112-02/runner-record.json
PASSES diagnostic pause assurance:46.765s owned lifecycle, exact observed input
prefix3257rows, four separately requested GET_STATUS PAUSED neogeo,lastbld2
replies until the unchanged two-query/identical-complete-rows helper converges.
VERSION1.22.2; pre-cleanup child live(None), clean quit0, empty after-set; all
immutable input/config/core/private catalog/cache postchecks pass. No save,
import, SRAM policy, acceptance receipt or foreground action occurred.

This supports explicit accurate owned catalog availability as a bounded harness
remedy; it does not identify the historical selected NULL branch or prove full
continuation/guest semantics. Parent reapplied exact reviewed diagnostic stash
4051c922693340320de5ae5e00c126c6d4f91065 (stash retained) after this frozen-source
experiment. Production repair now owns private catalog isolation before config
identity binding for affected pause users, tests/negatives/docs and independent
review. All old strict parent receipts remain bound to f9; changed source must
get a real new freeze/witness/manifests and fresh compatibility/route/audio/
continuation/both-policy actuals, not current-source overrides. Plan09-05,
FRONT-04 and Phase09 remain incomplete. No user action needed during repair.
