---
phase: "06"
plan: "04"
status: source_review_complete_execution_blocked
actual_frontend_acceptance: pending
---

# Plan 06-04 independent repair review

Independent reviewers inspected adapter diagnostics, original guest coverage,
frontend lifecycle/collection and the qualification binding separately. This
records source-review dispositions, not gameplay acceptance. Private failed
and exploratory frontend invocations remain ignored. Full current integration
and frozen paired acceptance are recorded separately in the execution summary.

| Finding | Repair and regression | Disposition |
|---|---|---|
| Diagnostic option enabled the shared core without matching its callback test definition | Conditional test definition matches the selected core; ordinary OFF and explicit ON configurations both exercise their real linked library | Closed after reproduction, repair and focused checks |
| Readiness could follow a changed sample without a successful callback for that sample | R/P must match the latest successful V, including sample/mask/video/clocks; stale-ready mutations reject | Closed by independent re-review |
| Repeated F8 captures could overwrite the same second-resolution filename or miss a release | Fresh complete PNG moves to a unique retained name; F8 release crosses two observed successful callbacks before another press; retry and immutable-file regressions | Closed by independent re-review |
| Merged macOS stdout/stderr repeated prior records | Authoritative flushed stderr is isolated; mirrored stdout remains separate private diagnosis; single-channel probe and command regression | Closed; parser duplicate-begin rejection retained |
| Full PNG decoding and cleanup callbacks inflated capture windows | Busy path validates bounded IHDR/signature/CRC/geometry and snapshots the post-completion V; full decode/geometry/hash occurs after clean exit before completion. Late files retain a conservative wider bound | Closed by independent re-review; temporal admission remains separate |
| Two early checks missed asynchronous PNG creation, followed by blocking release cleanup | A bounded profile isolated the polling order; the request now polls fresh/stable PNG completion before release cleanup, with an eight-callback attempt bound and existing retry/deadline guards. Pinned frontend hotkey code dispatches on the press edge. Late detections keep the original conservative bound | Closed after classified asynchronous-file regression and independent re-review |
| Fixed stable-file dwell widened intervals, while moving the producer inode did not prove immutable bytes | Active-only capture uses a bounded no-follow regular-file snapshot, unchanged descriptor/path identity, chunk framing/CRCs and exact IEND/EOF, then copies/hashes owned bytes before its post-copy callback. Unknown critical and split IDAT chunks reject; post-exit pixel decode checks complete zlib stream and retained hash. Ordinary screenshot selector is unchanged | Closed after classified mutation regressions, registered frontend check and independent review; pinned-writer subset, not general PNG conformance or task-completion acknowledgment |
| Sparse observations consumed the short control/capture windows | Diagnostic-only L3 requests two-frame V checkpoints. Shorter ordinary transition bursts fund that rate within the same 256-record allowance; normal 32-frame cadence remains. Original guest asserts unchanged masks, pixels and actual clocks, default-OFF isolation and cap behavior | Closed after classified RED, focused configuration/sanitizer checks and independent review |
| RetroArch saved defaults over the temporary configuration on exit | Active-only configuration disables exit saving, snapshots exact launch bytes/hash before starting, and compares a bounded read after clean exit; rewrite/missing/truncated/extended contents fail closed | Source repair reviewed and synthetic checks passed; actual config serialization still rejects and requires focused follow-up |
| Frontend branch lacked a validated freeze route | Explicit local review binds the calibration report, current identities, reviewed capture and actual cropped patch digests before writing the frozen contract | Closed by binding review |
| Native or frontend schedule changes could reuse stale calibration | Complete native-contract projection and originating native schedule/configuration identity are checked. Explicit bounded translation retains entry/masks/model/horizon/T0 and pair alignment; event/hold divergence is capped and tested at its boundary | Closed by independent re-review; execution deviation documented |
| Event validator checked listed events without reconciling every sampled transition | Full S sequence must equal neutral/coin/release/start/release plus the deduplicated scheduled mask changes; extra/missing/wrong samples and missing successful video reject | Closed by independent re-review |
| Pixel comparisons discarded interval uncertainty | Before pixel verdicts, all ten actual interval records must be complete, correctly placed around actual observed action/release, mutually ordered, within horizon and compatible across paired boots. Wide/nonoverlapping/release-crossing controls remain unknown | Closed by focused binding review; no exact-frame claim |
| Malformed evidence types could raise or compare booleans as integers | Dictionary/type checks, exact integer fields, safe containment and complete calibration-chain revalidation; malformed-root and boolean-as-zero paths reject | Closed by binding review |

The adapter allowance is per content/reset epoch. The host allowance covers
the entire invocation and rejects another B, so resetting cannot replenish
accepted evidence. This distinction is documented rather than imposing a
lifetime guest-run quota. Existing source/dependency pins remain unchanged.

Review limits: reviewers used source and synthetic tests; they did not observe
the private game or claim actual frontend acceptance. The original C trace is
mandatory in the registered frontend CTest; some reviewers' standalone Python
commands lacked that executable and explicitly skipped the optional standalone
case. Current registered checks supply it. All unresolved requirement probes
and descriptor-less prohibitions remain for named verification.

Actual execution follow-up: a config/focus trace confirms foreground loss before
a missing scheduled mask, and expansion of the temporary config before quit
while its exit-save flag remained false. All requested non-path settings were
preserved. The screenshot path is an equivalent home abbreviation; history
path isolation and the exact writer remain unresolved. No reviewed guard was
relaxed. See [06-04-CHECKPOINT.md](06-04-CHECKPOINT.md).

Focused debug follow-up supersedes the unresolved writer diagnosis above. The
pinned frontend's asset-extraction completion callback saves configuration even
with exit saving disabled. A fresh bounded startup A/B reproduces expansion when
enabled and byte preservation when disabled. Explicit playlist and built-in
directories prevent the source-defined legacy history migration; a separate
throwaway serialization observes all 38 requested settings preserved after
path expansion. Normal invocations retain the exact-byte guard and validate
each destination against the owned work/capture roots before hash projection.

Active events now target the owned live child PID, check foreground before
presses and reassert held state after reacquisition. Readback failure is distinct
from another foreground owner. A development diagnostic intentionally displaced
foreground before a later mask and completed all requested masks and six bounded
captures after recovery. This is host-repair evidence, not frontend scene
acceptance or Plan04 completion. Final focused diff review is recorded in the
debug session; frozen paired acceptance remains in the resumed execution step.

The manager's subsequent fresh check retained a3-pass/1-fail result from a timeout
test whose fixture had not started. A delayed-start reproduction showed its
operational deadline could expire before fixture readiness; the original child
startup delay versus early exit cannot be reconstructed. The test-only repair
separates bounded startup from its unchanged cleanup timeout and requires
deliberately slow startup, a real timeout and no surviving frontend. Removing the
readiness barrier fails; the repaired case passes. Independent review accepted
the readiness design. The final fresh affected CTest passed4/4 in32.56 seconds;
the failure remains preserved separately. Host diagnostic source is unchanged.


## Execute continuation focused review

The bounded foreground-readback poll and deferred initial activation have
independent source review. No confirmed runtime defect was found in
`03dbafdf..23c1d836`. Review identified a stale `HeldMVSKeys` docstring that still
claimed context entry activated the frontend; closeout corrected it to describe
preflight and post-readiness first-key activation. Missing direct tests of
child exit during polling and persistent readback failure were noted as
nonblocking coverage gaps. These reviews do not establish actual focus success:
the latest current-source frontend calibration still failed input acquisition
after READY. See the current checkpoint; no acceptance or security disposition
is closed by source review alone.
