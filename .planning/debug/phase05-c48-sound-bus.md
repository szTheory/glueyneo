---
status: investigating
trigger: "C48 sound-CPU bus failure; preserve spent C48 and unspent C49"
created: 2026-10-16
updated: 2026-10-16
workstream: first-playable-game
---

## Current Focus

hypothesis: The C49 sound-write defect is repaired; the sole C50 reached a valid main-bus fault class whose exact access was suppressed by the private host formatter. No retained causal discriminator establishes its exact cause.
test: Read-only producer/source-chain review; separate prospective synthetic-only first-MAIN-or-SOUND capture with original main read/write, sound failure, no-event and combined-order controls.
expecting: Preserve all selected evidence and demonstrate the capture-loss prevention without another selected invocation.
bug_class: Deterministic synthetic capture omission; exact selected main-fault cause remains unknown.
next_action: Focused prospective-overlay review and preservation checks are complete. Retain the final publication receipt and stop at this debug boundary. All50 calls are spent; any further selected work requires a new explicit scope/budget decision, with no next execution or GSD workflow command authorized now.

reasoning_checkpoint:
  hypothesis: The sound callback converts writes with no mapped device into a fatal bus failure; pinned MAME initializes these ports to a handler that discards writes, so the rejection is incorrect for the chosen differential board model.
  confirming_evidence:
    - The sole admitted C49 first-fault event identifies exactly the unmapped-I/O-write fallthrough; raw address remains private, no YM status applies.
    - The independently reviewed pinned NeoGeo audio map and default dispatch/unmapped-write implementation establish discard semantics.
    - A new original guest regression enumerating the source map complement fails before the repair at sound_advance, before its RAM/reply continuation.
  falsification_test: If the same original map-complement guest already continues on the original source, or pinned default writes can raise the equivalent fatal bus failure, this diagnosis is false.
  fix_rationale: Return success only after the existing mapped write handlers; discard the value with no latch/bank/YM mutation. Keep propagated chip failures, invalid arguments, unsupported reads and unknown bus kinds explicit.
  blind_spots: Source establishes reference-emulator behavior rather than physical board truth. No post-fix selected observation is allowed; C48 exact cause and selected continuation remain UNKNOWN.
  candidate_causes:
    - code: unmapped write fallthrough incorrectly signals transport failure.
    - data: invalid or changed normalized media; original pair and normalized identities were verified before sole C49, and the callback class itself is independently reproducible with original data.
    - config: unsupported-access policy intentionally excluded uncited behavior; newly pinned default-dispatch ancestry now qualifies only this write behavior.
  and_gate: No; the callback rejection alone explains this first-fault class for any write in the map complement. No extra environment or data condition is required for the original synthetic reproduction.

## Symptoms

expected: Supported MVS sound-CPU accesses execute according to source-qualified board behavior; unsupported boundaries remain explicit.
actual: Plan 05-38 passed its32 gates, then its single C48 invocation reached guest execution and stopped with native_execution_error, no verified attract/start, source_demand=null and route halt.
errors: Finite diagnostic sound_cpu / bus_access / bus_failure. Original audit separately failed observation_report_result_mismatch; its JSON-reader defect was repaired and independently reviewed without replay or retroactive admission.
timeline: Captured during the authorized consolidated Plan05-38 recovery on2026-10-16. Prior synthetic chip/board repairs exist but selected-game acceptance has never been established.
reproduction: Retained ignored local/qualification/05-38-C48-* artifacts and original synthetic module/public-API regressions only. No selected-media execution in this debug step.
context_source: User invoked the exact next command from05-38-SUMMARY and current workstream STATE/ROADMAP; these already established symptoms require no repeated capture or questionnaire.

## Scope and Authorization

- Find and fix confirmed repository defects within this named debug step, with proportionate automated evidence, primary-source grounding and focused independent review. Pause after debug; do not start plan, execute, whole-phase verify, shipping or another phase.
- C48 and the sole diagnostic C49 are spent. The explicit C50 approval below permits at most one separately admitted post-repair observation, superseding only its historical no-run eligibility. Total50, original13 and256chunks remain; no retry/reset/replay, C51, automatic app launch, acceptance relaxation, push or release.
- Preserve C1..C48 rows, all old executed plans/receipts, original helper/entry/snapshots/capture/pin and observation bytes. Existing observation-preservation.json records170 immutable original artifacts. Historical publication proofs bind the pre-closeout STATE and are not current-state tests; never change their baselines or bypass guards.
- Exact C47 cause/private provenance and both historical archive causes remain independently UNKNOWN. Do not label an independently reproduced synthetic defect the exact C48 cause without retained causal evidence.
- Preserve all three unrelated config/preparation changes byte-for-byte. Entry branch docs/first-playable-game-milestone at7d11e30; do not stage unrelated files.
- Private media, guest PCs/opcodes, access traces, paths and raw captures stay ignored. Read raw receipts without dumping private fields. Original public synthetic programs must have independent source-qualified ancestry.
- Reuse current modules, tests and generators. Update affected current source/state/rights identities through genuine generators as needed; no generic qualification helper rewrite or another gap-plan cycle.
- Apply METHODOLOGY.md to evidence, alternatives and adversarial review. Routine in-scope fixes and machine-verifiable tests are already authorized; no repeated fix permission or machine-only confirmation.
- Phase05 and MEDIA03/04/GAME02 stay incomplete. No native ready owner currently exists. Derive one concrete next command from the result; do not invent readiness, new ownership or phase admission.

## Evidence

- timestamp: 2026-10-16
  checked: Entry preservation and local knowledge base.
  found: Excluded config/preparation hashes captured privately before changes; no MemPalace tool is available. Prior sound integration fixes are present. No per-test failing/passing coverage spectrum exists for this incident, so SBFL is skipped.
  implication: Historical fixes are candidate context rather than a new diagnosis; do not regenerate historical baselines.
- timestamp: 2026-10-16
  checked: Complete sound-bus implementation, Z80 service_bus adapter, YM wrapper, pinned neogeo.cpp audio maps and bank selector.
  found: Explicit latch/YM/NMI/reply/bank ports, mirrors, bank defaults and cartridge window arithmetic agree with pinned differential source. Bus failure can also arise from unavailable fixed BIOS, ROM bounds or propagated YM errors; raw C48 reports only the coarse native failure.
  implication: The receipt does not distinguish these branches. Blanket unmapped-port success would weaken the unsupported boundary without a demonstrated defect.
- timestamp: 2026-10-16
  checked: Pinned ymfm YM2610 register dispatch versus SSG external-I/O callbacks.
  found: YM2610 reads registers 0e/0f as ff and discards their writes before the generic SSG external-I/O callbacks; board io_size zero therefore does not demonstrate a failure on these registers.
  implication: Reject the apparent absent-SSG-I/O-callback hypothesis before changing code.
- timestamp: 2026-10-16
  checked: Original temporary C harness including current mvs_bus.c, linked against current SDK test library.
  found: All65536 I/O read/write pairs match source-derived supported masks (17664 mapped reads and2048 mapped writes); all2048 bank-window edges across4regions and256banks match pinned arithmetic; all65536 memory read/write pairs succeed with valid synthetic BIOS/cart/RAM. Unsupported neighboring I/O remains explicit. Initial compile attempts lacked the third-party include directory; corrected invocation compiled and passed.
  implication: No mismatch was found in current mapped callback coverage. This direct-callback matrix does not qualify guest instruction timing or selected media.
- timestamp: 2026-10-16
  checked: Current Debug mvs_test build, --sound-sources and --sound-boundary; source checker applied to all26 S25 rows.
  found: Build reports no work; both original guest test modes pass. All26 source rows pass live immutable-byte and excerpt verification. Cached neogeo.cpp digest equals its recorded pin.
  implication: Existing guest-driven source-selection/YM/timing evidence remains green; neither this nor the direct matrix identifies C48.
- timestamp: 2026-10-16
  checked: Raw C48 failure schema, gn_mvs_failure storage and qualifier native-error serializer.
  found: Native failure stores/serializes component,stage,reason only. There is no retained rejected bus address/kind/site or propagated YM status. Multiple different callback branches collapse to sound_cpu/bus_access/bus_failure. Retained C48 native_failure has exactly those three fields.
  implication: Exact C48 access cannot be reconstructed from the raw report; prospective instrumentation would only support a future observation and is not a material emulator repair satisfying C49.
- timestamp: 2026-10-16
  checked: Original preservation map by direct read-only hashing and excluded entry hashes.
  found: All170 originals remain byte-identical; all3 excluded user files retain their entry digests. No selected media execution, capture, reset, replay, helper mutation or publication occurred. Runtime/tests/generators/rights and executed plans are unchanged.
  implication: C1..C48 accounting and unspent C49 remain intact. No runtime repair exists to review or accept; no whole-phase or all32gate rerun is justified.
- timestamp: 2026-10-16
  checked: Authorized prospective private diagnostic preparation, local/qualification/c48-diagnostic/recipe.py.
  found: Source-pinned ephemeral overlay intercepts all9 original callback-failure sites without changing production code; records first bus kind/address/original source line and immediate YM read/write status only on relevant failures. Five original synthetic controls pass: unmapped first-only, missing BIOS, invalid YM instance on read/write, and valid no-event. Private raw/overlay/binary/source/library/recipe hashes are retained in hashes.private.json. Stdout is an allowlisted synthetic-only summary without raw access values. No selected runner or owner is created.
  implication: Preparation supplies the missing discriminator prospectively but cannot recover C48, prove a material emulator repair, authorize a call, or qualify C49. Exact reproducible preparation command: python3 -B local/qualification/c48-diagnostic/recipe.py. Focused independent read-only review requested before the decision boundary.
- timestamp: 2026-10-16
  checked: Focused independent read-only diagnostic review and strengthened self-checks.
  found: Reviewer independently matched exact callback enums, addresses, source lines and YM statuses; confirmed original failure return/record behavior, first-only capture, source pin, ignored artifacts and redacted allowlist. Agent added exact per-case event dictionaries; reviewer reran all5 cases and verified every recorded artifact hash. No blocking findings. Recipe SHA256 a52b781ff879cb0e7f4652885430d6b8781ebdbf9f69e614d17408921c42ca4b; complete identity map retained privately. Capture globals are suitable only for the one-instance, separate-process synthetic harness, not an admitted concurrent native qualifier.
  implication: Synthetic diagnostic preparation is reviewed and reproducible. Production instrumentation/native-owner admission remains separate work requiring the stated decision; no repair or selected acceptance claim follows.
- timestamp: 2026-10-16
  checked: Exact extracted canonical current05-28 G3 command only, without executing28 or any other gates.
  found: Exit0;255segment3 commits,196media digests,49media names,0guest PCs; zero findings. Both current28 G3 occurrences are byte-identical. Production source/test diff is empty; all3 excluded entry hashes still match.
  implication: Historical public-source guard remains strict and green. No G3 owner/disposition change, rights-generator refresh or runtime inventory change is needed because production bytes are unchanged; untracked debug text still needs its own current-byte publication scan before any commit.
- timestamp: 2026-10-16
  checked: Concrete ignored private proposal and disabled command, current debug text privacy.
  found: PROPOSAL.md states the exact proposed C49 eligibility change, one-call/no-retry/total50/C48immutable/C50no-run terms, missing native integration/owner/gates, capture allowlist and stop condition. c49-disabled.py has no emulator invocation path; its exact proposal invocation exits2 with disabled/native_calls0. Current debug text has zero public-content findings and no private-root redaction difference.
  implication: Required user decision is the changed C49 observation contract only, not permission for routine preparation. No current guard, owner, eligibility or budget changed.
- timestamp: 2026-10-16
  checked: Final proposal review and complete diagnostic identity generator.
  found: Independent reviewer reports no blocking proposal/marker findings and confirms disabled exit2/native_calls0. Recipe now includes proposal/marker identities in its own generated private hash map; fresh5case run passes. Final recipe SHA256919212e0dbf930ca72c44ce5179934ed6224b98047bce1e59d81764c1926ed44; proposal b8be5cd8c6aa15461582d619967585aba74628f72958309b01769841e52d16d6; disabled marker b0cc089a9c3c6a6e953627e657c3ee6d1e2b79178613d57f9568b1c20d44c05b. Earlier recipe digest above identifies its reviewed pre-proposal-manifest version; final change only adds those two hash-map inputs.
  implication: Preparation is concrete and reviewable; C49 contract decision remains the only requested approval. No resolved/archive/commit/selected-run claim is made.

- timestamp: 2026-10-16
  checked: Workstream STATE, REQUIREMENTS, ROADMAP,05-38-SUMMARY and installed OpenGSD runtime.
  found: Plan38 halted after one spent C48; C49 unspent; runtime @opengsd/gsd-core1.16.0; native routing has no ready plans. Three unrelated user files are the only entry dirt.
  implication: Investigate directly from existing C48 evidence. Parser repair and process receipts do not establish game progress.

- timestamp: 2026-10-16
  checked: Approved C49 integration, source/control reviews and targeted current gates.
  found: Native host overlays preserve the original non-scripted qualifier's load/run/predicate/return behavior and256chunk bound, remove diagnostic host PC/opcode/boundary bookkeeping and terminal trace export, and capture only the first callback kind/address/site/relevant YM status. Three original native differential fixtures pass. Shared no-follow exclusive accounting fences every retained historical observer alias33..38; all12retained helper sources are inventoried. Partial/uncertain attempts stay spent. MacOS executable-descriptor launch failed synthetically before admission; supported executable pathname plus pinned bundle descriptor, immediate inode/hash checks and documented trusted-host boundary replace it. SystemPython portability and resource cleanup were repaired before admission.
  implication: No production source or old helper changes; no C49 reservation/launch occurred during preparation. A real-OS synthetic controller test now covers the launch mechanism.
- timestamp: 2026-10-16
  checked: Final applicable evidence and immutable payload preparation.
  found: Native3/3; controller14/14 on both interpreters including real-OS synthetic execution and original170preservation negative; Debug6/6; ASan2/2; inventory31fields/10compiled sources/no mutable globals;26pinned sound rows; strict current G3 and current debug privacy pass. Same retained C48 archive pair hashes pass before/after import; normalized private bundle is bound. Original170 and excluded3 remain unchanged. Complete payload149files includes all tracked runtime/header/thirdparty/build/CMake identities and private code, inputs, owner, original contract snapshot and actual gate receipts. Independent source/control review is clean; final payload review pending. Gate-runner counts were inspected independently, not inferred from exit0.
  implication: Reuse current unchanged runtime receipts; no repeated all32/historical152/fullphase run. One approved C49 remains the only selected invocation allowed, after exact final admission and unchanged-closure check.

- timestamp: 2026-10-16
  checked: Independent final payload review and manager primary admission review.
  found: Independent reviewer verified all149payload identities, complete70required tracked source/build files, original170 and12historical helpers; no blockers. Final admission binds151files including the exact reviewed payload and accepted review receipt. Manager separately verified both digests, C49-only/onecall/256chunks/120second limits, explicit entry flags and absence of real shared reservation. Admission SHA256691351c1edffd1ad01d07e7a5c1b9cc677b014b2bca721647958e59a9c4d6b35; review SHA2560fde34603d4f796e95a481ed0322f0b58625336acdc690103e8021a007b52a94.
  implication: Approved source/control/closure conditions are satisfied; proceed with only the one counted diagnostic C49 after freezing payload and immediate unchanged-closure check. No gate rerun, old helper, historical pin, readiness fabrication or selected retry is authorized.

- timestamp: 2026-10-16
  checked: Sole C49 result and pinned source-backed original synthetic reproduction.
  found: Native_calls1/returncode1/attempted; one instance and first-fault capture present. The private record identifies the unmapped-I/O-write rejection, not a YM/source/bank failure. Pinned MAME31e52312 audio map/default dispatch/unmapped handler source was fetched and independently reviewed: unmapped writes optionally log and return without device mutation. Original public synthetic map-complement guest fails on unmodified code before RAM/reply continuation.
  implication: Confirmed C49 mechanism and independently reproducible repository defect. C49 is spent permanently; C48 exact cause stays UNKNOWN. Append-only validation row records the distinct debug-C49 owner and shared counter49 without changing old rows or acceptance predicates.

## Eliminated

- hypothesis: YM2610 registers 0e/0f trigger a missing board external-I/O callback.
  evidence: Pinned ymfm_opn.cpp ym2610 read_data/write_data explicitly intercept these registers; generic ssg_engine callback branches are unreachable through them.
  timestamp: 2026-10-16

## Resolution

root_cause: C49 causally identified unmapped sound-I/O-write rejection. The callback used a fatal transport failure where the chosen pinned reference-emulator model discards writes. Exact C48 cause remains UNKNOWN because its access was not retained.
fix: Source commit00eeed49f5c5e67c3aef744a37024d8873fc75c0 changes only the unmapped sound-I/O-write fallthrough to discard/success; mapped handlers, chip errors and unsupported reads remain intact. Original source-derived regression and five immutable source rows accompany it. Rights commit e33b6e981d417fc45a712dfd25cb312ba525e518 binds the actual committed test blob.
oracle_type: derived (pinned audio map plus generic default-dispatch/unmapped-write source, independently reviewed; original synthetic instruction sequences)
verification:
  target_test: {result: pass, cases: 744 write continuations and558 unsupported-read negatives, command: mvs_test --sound-sources}
  mutation_check: {result: pass, engine: targeted C branch mutation, mutant_killed: true, detail: returning the original failure at the fix site restores the guest continuation assertion failure}
  no_op_deletion: {result: pass, deletion_justified_by_rca: true, detail: source-qualified no-target writes discard data; mapped effects/error checks and reads preserved}
  adjacent_tests: {result: pass, suites_run: [Debug8, ASan2, sound-boundary, sound-sources, pinned-source146, current-byte privacy, exact committed rights binding]}
  revert_and_reconfirm: {result: pass, bug_returned_on_revert: true, fixed_on_reapply: true}
  guardrail_verdict: accepted for the independently reproduced write defect; no post-repair selected or physical-board qualification
files_changed: [src/mvs/mvs_bus.c, tests/mvs/test_mvs.c, docs/mvs-media.md, docs/rights-inventory.md, current debug/STATE/ROADMAP/validation and precise unexecuted G3 provenance]; ignored private diagnostic owner/control/native/capture artifacts remain private.
prevention: Earlier synthetic coverage asserted the implementation's rejection boundary without tracing the generic source default handler. The map-complement regression now derives its oracle from the complete pinned dispatch chain and checks continuation plus unchanged board state and read negatives. Future first-fault evidence must be captured at rejection and redacted by an allowlist before a separately authorized observation. C49 is spent; Phase05/MEDIA03/MEDIA04/GAME02 remain incomplete.

## Decision Checkpoint

The requested decision changes only the C49 eligibility condition. Plan05-38
currently permits an "original one material source-qualified repair/conditionalC49";
no such repair was found. Its spent C48 and original failed audit stay intact.

Proposed exception: permit at most one counted C49 observation solely to
capture the first rejected sound-bus access and relevant YM failure status,
after native integration, exact ownership, applicable gates and independent
review. No retries, resets or C50 call. Retain total50, original segment,
MAX_RUN_CHUNKS256 and all13 acceptance predicates. Raw details stay private;
the observation supplies diagnosis rather than game or phase acceptance.

The ignored proposal and synthetic prototype are prepared and reviewed. Native
integration, an admitted owner and a real selected-run command are not present;
approval does not make the disabled marker runnable. Preparation itself needs
no additional permission. No exception or selected execution is implied by
elapsed time or by this checkpoint. Retaining the current rule leaves C49
unspent and this investigation causally unresolved.

Resume the existing session with the user's explicit decision:
`$gsd-debug continue phase05-c48-sound-bus --ws first-playable-game`.
STATE and ROADMAP now point at this checkpoint; no new plan was created.

## Approved C49 Diagnostic Exception

The user replied "yes" to the explicit request to approve one counted
diagnostic C49, with no retries, after native integration and required checks.
The preceding question expressly replaced only C49's material-repair-first
condition. This approval supersedes the earlier pending decision for this
debug invocation; it does not admit the prototype, mark Plan38 ready, or
rewrite an executed plan or old pin.

Proceed within this named debug step to finish and review native first-fault
capture, bind an explicit diagnostic entry and one-shot accounting, perform
the applicable gates and execute at most one counted C49. Preserve total50,
C1..C48, original segment, MAX_RUN_CHUNKS256, C50R23no-run and all13 acceptance
predicates. Raw access/site/YM details stay private. No selected retry follows,
including after a repair; uncertain or attempted execution spends C49.

Continue causal analysis and any confirmed in-scope repair with original
synthetic regressions and independent review, then pause at the debug boundary.
No named plan, execute-phase, whole-phase verification, shipping or another
phase starts. No further permission is needed for this approved preparation,
checks, one diagnostic call or in-scope repair.

## C49 Outcome and Debug Boundary

The approved exception is consumed: exactly one C49 native invocation occurred
under the separate admitted diagnostic owner. It exited1 and captured the
unmapped sound-I/O-write rejection privately. The map/default-handler defect is
repaired at00eeed4 and independently reviewed; original synthetic RED/GREEN,
revert/reapply,744write/558read-negative cases, Debug8, ASan2 and146source rows
pass. C48 exact cause and post-repair selected continuation remain UNKNOWN.
Neither a human machine-check confirmation nor an unchanged gap plan is needed.

All authorized selected calls are now spent. The default action is to retain
the no-run boundary. If the user wants selected post-repair evidence, the
concrete separate decision is whether to replace the existing C50R23no-run
restriction with permission for exactly one C50 post-repair observation within
total50, after a new reviewed native owner and fresh applicable admission.
No retry, reset, second call, acceptance relaxation or reuse of either old pin
or spent C49 entry would follow. This is a proposal only: no budget/owner/ready
set changed and no C50 command is staged. Explicit continuation is required
before any such future scope, with original13 and256chunks preserved.

At this debug boundary Phase05 and MEDIA03/04/GAME02 remain incomplete;
Plan05-38 remains halted,28/13/15/16/17 remain held, and the point-in-time whole
phase verdict remains2/5 truths and2/4 criteria. The exact continuation command,
only to carry a new decision or inspect this retained repair, is:
`$gsd-debug continue phase05-c48-sound-bus --ws first-playable-game`.

## Approved C50 Observation Exception

The user explicitly answered "- Approve one C50" to the question approving
replacement of C50R23no-run with exactly one post-repair game observation,
after a new independently reviewed current-source owner and fresh admission.
This is the answered policy checkpoint; routine preparation, applicable gates,
the one observation and confirmed in-scope repairs need no repeated approval.

Only the historical C50 no-run eligibility/accounting restriction is superseded
for this separately admitted debug observation. Historical owners, pins, plans,
receipts and predicates remain immutable; the runtime's original13 acceptance
criteria, MAX_RUN_CHUNKS256 and total50 remain unchanged. Preserve C1..C49,
original170 artifacts, frozen C49 payload/review/admission/results and fences,
all historical helpers and the three excluded user files. Do not reuse or
mutate the spent C49 entry or frozen c48-diagnostic payload.

Any attempted or uncertain C50 launch spends the final slot. No retry, reset,
post-fix selected call or C51 is authorized. Perform fresh affected checks and
independent admission, freeze and immediately verify the accepted closure,
then execute at most one C50. Continue source-grounded analysis and synthetic
repairs within this debug step, then pause; no named plan, execute, whole-phase
verification, shipping or another phase starts automatically.

## C50 Outcome and Final Debug Boundary

Exactly one newly admitted C50 invocation occurred after immutable closure verification.
The diagnostic producer exited0, while its allowlisted producer_status was
mvs_bus_access_fault and first_fault_captured was false. Source-chain review
establishes a valid main read/write fault observation in that branch. It does
not establish the address, width, operation or exact rejected device: the host
formatter suppressed those variadic values, and the sound-only capture hook
had no matching event. Producer success is not game acceptance. No selected
retry, reset, reconstruction run or C51 occurred or is authorized.

The frozen C50 owner, admission, review, accepted-before-launch receipt and
results remain immutable. All50 calls are spent. C48 exact cause remains
unknown; C49's separately confirmed write-discard repair remains verified by
its original source-derived synthetic regression. No speculative production
repair follows the underdetermined C50 result.

A separate ignored prospective tool repairs the demonstrated capture omission:
`python3 -B local/qualification/first-fault-prospective/recipe.py` builds only
original synthetic fixtures. It reuses the frozen generator read-only, adding
a host-only instance overlay at the actual main fault recorder and a shared
first-event latch with sound rejection hooks. Typed operation/address/width
and source site are retained privately; YM status applies only to relevant
sound failures. It exports no PC, opcode or full trace. There is no selected
entry, owner, admission or budget change. Four requested original controls
(main read, main write, sound failure, no event), one combined ordering control
and a direct first-only check pass with baseline return/status preservation.
The instance-site hook avoids a delayed-report ordering ambiguity raised by
independent review; that ambiguity was a prospective risk, not an established
selected runtime defect.

Phase05 remains incomplete, Plan05-38 halted, downstream acceptance held and
native ready owners empty. The retained whole-phase verdict is still2/5 truths
and2/4 criteria. No executable next GSD command follows under the exhausted
current contract. Any further selected investigation requires a separate,
explicit new scope/budget decision with fresh ownership and admission; this
session does not propose or authorize another counted call.

- Final independent prospective review: no blockers; all5 original cases and
  first-only check pass, all12 identities verify. Recipe SHA256
  964d5395cfc70a4f3e399d4af6b4ab2382db0475f02b6a19465f057a0b3ef5d9;
  private verification SHA256
  b4dc4d9dbeeb1d59b98297f0e11a1821553a11895b4b699a9eb49283536d11ac.
  This is prospective synthetic capture prevention, not retroactive recovery.
