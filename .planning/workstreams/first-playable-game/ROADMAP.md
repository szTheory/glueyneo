# Roadmap: Glueyneo

## Overview

The `first-playable-game` planning milestone advances the bounded diagnostic SDK toward one playable Metal Slug X MVS scenario in a pinned macOS RetroArch build. An original redistributable fixture provides the first visible native and frontend result and all public CI inputs. The private game and BIOS path is qualified separately. Phase 03 of the sibling diagnostic SDK workstream remains open; this roadmap does not depend on its hosted-release gate or assign a release version.

## Milestones

- 🚧 **first-playable-game** First Playable Game
- 📋 **Next milestone: snapshots and durable saves** — outlined only; define restored continuation, versioning, and recovery contracts after gameplay evidence and user priorities are known.
- 📋 **Longer horizon** — additional board/game profiles, measured optimization, platform qualification, and shared-host integration remain revisable.

## first-playable-game — First Playable Game

**Status:** Approved by the user on 2026-10-07. Phases 4–7; release version unassigned. Plans 04-01 through 04-65 are executed (04-51, 04-56 and 04-57 superseded). Round 8 (04-63..04-65) repaired the six squash-only test failures, re-qualified pinned RetroArch once at 6a15c34aa79b, froze the pre-ship history allowlist (141 rows, frozen at e3a3a62d3828) and recorded G5WR-01, G5WR-02 and G5IN-01 as fixed pending the diff-scoped `/gsd-code-review`. Round-6 gap closure 04-58 repaired G-04-35: the round-4 review findings G4WR-01..04 and G4IN-01..03 test-first, a recurring rights `source_revision` check, an independent in-run review of the repair diff (all judged fixed) and the R3/R4 verdict transcription (no open disposition rows). HOST-02 and frontend QUAL-03 are evidenced from the tracked 04-FRONTEND-RECEIPT.json at the 04-64 clean committed-snapshot receipt for 6a15c34aa79b (pinned RetroArch 1.22.2, all lanes pass, single instance, bound by the post-commit --check-docs). 04-SECURITY.md is verified with threats_open 0 and `check_security_register.py first-playable-game --require-closed --phase 04` exits 0 (the Phase 05 draft register is outside Phase 04 closure). Phase 04 was accepted on 2026-10-12 after the round-9..11 diff-scoped reviews and `/gsd-verify-work 04` (04-VERIFICATION.md passed: 5/5 truths, 8/8 requirements; CTest 63/63). Milestone shipping remains a separate later step. Phase 05 is incomplete: Plan 05-32 completed its repair, gates, and clear independent review, then halted at counted C47 on `native_execution_error` (`sound_cpu / bus_access / bus_failure`). GAME-02 and MEDIA-04 remain incomplete. The C47 debug fixed an independently reproduced YM bus integration defect; exact C47 causality remains UNKNOWN. Fresh verification at26a2644 remains gaps_found (2/5 truths,2/4 criteria) and closes the old source-level adapter gap after14's reviewed completion. Plan33 halted0/3 at a zero-call provenance preflight. 34 halted2/4 after a real valid pin and entry-check exposed CR-POST-01 before C48. Plan35 executed its lifecycle/authentication milestones (134controls and real independently pinned entry-check) but halted beforeC48: the required review report was incomplete at pin time (CR-PRECALL-01). Current closeout does not re-pin or authorize changed publication bytes. No full gates, reservation or guest call occurred. Plan05-36 subsequently completed independent pre-capture acceptance, publication/pin and real entry-check, then halted at its live full gate on six parser refusals. No C48 reservation or native call occurred. Its final review and finish at47bd7f5 support route halt only. Plan05-37 executed to a zero-call halt before full gates: independent review found conflicting CTest failure-trailer acceptance. Plan38 is independently checked and solely ready after completed14. The user authorized one consolidated plan→execute recovery through C48/original conditionalC49, ending after38. Next within this run: `$gsd-execute-phase 05 --gaps-only --wave 15 --ws first-playable-game`. All old halts remain historical. Phases 06–07 have not started.

**Current recovery authorization (2026-10-16):** Plan05-38 is independently
checked,0blockers/0warnings, and the sole native ready owner at wave15 after
completed14. The user authorized one consolidated plan→execute run through
C48/original conditionalC49, with in-scope fixes inside that run, ending after38.
Reuse the repaired152-control parser; complete source/control/full-diff review
before every fresh acceptance/capture/publication/pin. Postgate review verifies
actual receipts/closure. Preserve old33..37publications and every attempt/budget;
proved unused replacement uses fresh acceptance and a distinct pin. No new
research or parser implementation is needed. Native chain38→28→13→15→16→17;
unchanged13criteria govern any future handoff. Security156/112/39high/5medium;
all prior statuses unchanged, no risk accepted. Phase05incomplete, C47last,
C48/C49unspent; other phases stay unstarted. Execute only38 now, then pause.

**Historical debug update (2026-10-16):** the qualification-loop debug at5ae4712
fixed complete CTest-stream validation and passed152controls,28targets,
64authenticated streams and independent CLEAN review. The reviewed recovery
rule and six disposable lifecycle checks support preserving an unused failed
publication and binding a distinct replacement after fresh acceptance. Reuse
this repair; do not create another parser diagnosis/implementation plan.
Native routing still has no ready owner. The next bounded plan consolidates
only fresh accepted publication, inherited gates and the carried C48 work,
with in-scope fixes and re-review inside that run. Plan37's halt is preserved;
C47 remains last and C48/C49unspent. No selected/game acceptance is implied.

**Historical Phase 05 execution boundary (2026-10-16):** Plan05-37 halted before
full gates. Sealed36 parser RED/GREEN and optimized-Python refusal repairs,
151controls, fresh independent acceptance, capture, terminal publisher,
coordinator pin and real entry-check all preceded the fresh pre-gate finding.
G-05-R37-01 confirms contradictory CTest failure-trailer text can be accepted.
No32command full gate, reservation or native call occurred. Actual C48
check/audit and final review/finish support routehalt only; C48/C49unspent.

The continuation prompt's no-republication restriction was orchestration,
not a new user prohibition. The existing37 entry/pin remains point-in-time
history; a corrected replacement procedure must preserve it and obtain fresh
independent acceptance. The concrete helper defect remains actionable.

Plan36 remains its historical zero-call six-parser-refusal halt. All old33..36
bytes, original C1..C47/segment, total50/256/C50no-run and UNKNOWN causes remain
unchanged. No runtime source, selected/import/app/hosted/push/release action.
No native plans ready/runnable;28/13/15/16/17 blocked by halted37 under their
unchanged acceptance predicates. Security153rows/112closed/36highopen/5mediumopen;
no risk accepted. MEDIA02Complete;MEDIA03/04/GAME02Pending; Phase05incomplete,
06/07unstarted. Whole-phase26a2644 remains point-in-time2/5truths/2of4criteria.

Next: `$gsd-plan-phase 05 --gaps --ws first-playable-game`.
Pause at this execution boundary; do not begin the next named step.

## Phases

- [x] **Phase 4: Public Playable Tracer** - A first-party guest produces software video and input response through native C and actual RetroArch consumers; early sound admission establishes feasibility. (completed 2026-10-12)
- [ ] **Phase 5: Selected MVS Boot** - Normalized private media can boot the selected BIOS and game to attract/start through guest execution and required board behavior.
- [ ] **Phase 6: Active Title Control** - The selected game reaches an active scene with guest-driven movement, firing, graphics, and scrolling.
- [ ] **Phase 7: Sound and Scenario Qualification** - Public sound and regression evidence and the private RetroArch scenario support a bounded playable claim.

## Phase Details

### Phase 4: Public Playable Tracer

**Goal**: A maintainer can rebuild and run an original guest with visible, input-driven behavior through the ordinary native API and an actual pinned RetroArch build, while resolving the selected sound candidates' admission gates before full integration.
**Depends on**: Phases 01/02 provide only bounded CPU/SDK foundations; no dependency on completing sibling Phase 03's hosted-release gate.
**Requirements**: TRAC-01, TRAC-02, TRAC-03, HOST-02, API-05, SND-01, SND-02, QUAL-03
**Success Criteria** (what must be TRUE):
  1. A maintainer can rebuild the original public fixture from tracked, rights-audited source and assets, run it through a C consumer, and see a guest-produced software frame with checked dimensions, format, pitch, and bounds.
  2. A C integrator can advance a bounded frame with explicit sampled input and owned video/audio buffers, capacities, timing and produced-count semantics, progress/stop information, and actionable errors; a controlled input changes the guest and visible output while a wrong-input control fails.
  3. A user can load, run, control, and unload that fixture in an actual pinned macOS RetroArch build with software video, documented controller mapping, and frontend-owned pacing.
  4. A maintainer can reproduce passing admission evidence for the pinned Z80 and private-interface ymfm YM2610 candidates, including license/source/state audits, cycle or clock and interrupt/bus behavior, deterministic timing, continuation and independent-instance evidence, contained C++ failures, and static/shared C-consumer linkage; a failed gate blocks admission and requires bounded replanning rather than phase completion.
  5. An integrator can follow the clean-tree build/install/load procedure for the native library and libretro adapter on the selected macOS configuration and identify exact dependency, compiler, SDK, OS, architecture, and frontend identities plus untested configurations.

**Plans**: 62/62 plans complete (04-51, 04-56 and 04-57 superseded and excluded from the count). Round-8 gap-closure plans 04-63..04-65 (waves 60-62, sequential) follow the 04-62 halt (`scope-split-needed: 6`): 04-63 repairs the six squash-only test failures test-first and completes the squash simulation; 04-64 re-qualifies pinned RetroArch once, records the G5 fixes as fixed pending the diff-scoped `/gsd-code-review` and freezes the pre-ship history allowlist; 04-65 records the register rows and refreshes status after the freeze (all three executed on the pass path; no halt marker). Round-7 gap-closure plans 04-59..04-62 (waves 56-59, sequential) are planned for the round-5 review findings G5WR-01 (history gates fail after a squash merge), G5WR-02 and G5IN-01. Per the user decision of 2026-10-11 ("Scope tolerance"), G5WR-01 uses a per-row allowlist with per-record digest pins (no repository-wide mode) covering pre-ship rows of the first-playable-game milestone branch (cited revision not reachable from `git merge-base HEAD main`; strictly passing rows only): 04-59 adds the gate tolerance, 04-60 the allowlist generator/freshness check and the real-repository squash simulation with a probe-verified suite arbiter, 04-61 repairs G5WR-02/G5IN-01 and documents all three plus the pre-ship regenerate-and-simulate step, and 04-62 records the fix evidence with the G5 rows open pending the independent `/gsd-code-review`, re-qualifies pinned RetroArch once, generates the allowlist current at plan end and refreshes status. Round-6 gap-closure plan 04-58 (wave 55, G-04-35) is executed: R4 warnings and infos repaired test-first, the recurring rights `source_revision` check added, an independent in-run diff review judged the repairs fixed, R3/R4 verdicts transcribed (no open disposition rows) and pinned RetroArch re-qualified because receipt-bound paths changed (superseded by the 04-64 receipt at 6a15c34aa79b). History: round-5 plan 04-55 fixed the register table-end rule; 04-56 and 04-57 were superseded on 2026-10-10 by the round-5 /gsd-secure-phase run, which closed every in-scope row (threats_open 0); round-4 plans 04-43..04-54 repaired T-04-11, T-04-48, T-04-62 and G3WR-01..05/G3IN-01..03 and re-qualified after the 04-50 receipt-halt was debugged (snapshot-inventory-mismatch: 2f5e771, 157b49d, 9ca1fbe); rounds 1-3 (04-24..04-42) repaired the earlier verification gaps and review findings. Phase 04 acceptance awaits the diff-scoped re-review (`/gsd-code-review 04 --ws first-playable-game`) and re-verification (`/gsd-verify-work 04 --ws first-playable-game`).
- [x] 04-59-PLAN.md — G5WR-01 gates: per-row allowlist tolerance (history-absent revision + matching per-record pin + rights working-tree digest; every resolving revision and unlisted or edited row strict; appends void no pin) in the rights, review-provenance and frontend-evidence gates, `unverifiable-history:` lines, squash-merge fixture tests (gap closure, Wave 56)
- [x] 04-60-PLAN.md — G5WR-01 tooling and proof: deterministic `--history-allowlist write|check` generator listing only strictly verified rows not reachable from `git merge-base HEAD main`, real-repository squash simulation with a probe-verified suite arbiter, full-history rehearsal, branch-cut probe, classified simulation-driven repairs (gap closure, Wave 57, depends on 04-59)
- [x] 04-61-PLAN.md — G5WR-02 single-marker lane readiness and G5IN-01 rights path order, test-first; docs contract for all three IDs including the milestone-branch scope, the pre-ship regenerate-and-simulate step and the openly stated permanent tolerance of listed rows (gap closure, Wave 58, depends on 04-60)
- [x] 04-62-PLAN.md — round-7 closeout (executed as a halt closeout: review-halt scope-split-needed: 6): fix-evidence transcription (G5 rows open pending the independent `/gsd-code-review`; no in-run review) and security rows, orchestrator-edit pre-flight, re-qualify pinned RetroArch once, refresh status with the pre-ship allowlist step, generate the history allowlist current at plan end (gap closure, Wave 59, depends on 04-61)
- [x] 04-63-PLAN.md — round-8 G5WR-01 completion part 1: repair the six squash-only test failures (documentation-copy helper omits rights-row files; one test checks out the live receipt revision) test-first, red then green in a squash-simulated clone, plus local-squash, full-history rehearsal and branch-cut probes; bounded halt (gap closure, Wave 60, depends on 04-62)
- [x] 04-64-PLAN.md — round-8 records and freeze: single pinned RetroArch re-qualification, G5WR-01/G5WR-02/G5IN-01 recorded fixed pending the diff-scoped `/gsd-code-review`, freeze the pre-ship history allowlist and prove it with the squash simulation on the committed file, SUMMARY with the requirement-to-lane map; or the halt records (gap closure, Wave 61, depends on 04-63)
- [x] 04-65-PLAN.md — round-8 closeout after the freeze: register rows T-04-107..109 and T-04-SC (04-63..04-65), status refresh with the review-then-verify route and the pre-ship merge gate, or the halt route (gap closure, Wave 62, depends on 04-64)
- [x] 04-58-PLAN.md — G-04-35: fix G4WR-01..04 and G4IN-01..03 test-first, add the recurring rights source_revision check, independent in-run review of the repair diff, transcribe R3/R4 verdicts, re-qualify pinned RetroArch once, then refresh REQUIREMENTS/ROADMAP/STATE status (gap closure, Wave 55)
- [ ] 04-57-PLAN.md — Superseded on 2026-10-10 by the round-5 /gsd-secure-phase run, not executed. Original scope: record round-5 fix evidence and open rows (T-04-SC 04-55..04-57, T-04-101, T-04-102) in 04-SECURITY.md with a recomputed threats_open; derive the route from evidence; point ROADMAP/STATE at /gsd-secure-phase (canonical reviewer prompt), the focused re-review and re-verification, or gap planning (gap closure, Wave 54)
- [ ] 04-56-PLAN.md — Superseded on 2026-10-10 by the round-5 /gsd-secure-phase run, not executed; that run's reviewer prompt carries the Grep output-size rule. Original scope: tools/independent_review.py `system-prompt`: tracked canonical reviewer system prompt with a Grep output-size rule, test-first, containment gate (D-GAP-01) pinned unchanged; docs and rights refresh (gap closure, Wave 53)
- [x] 04-55-PLAN.md — check_security_register.py ends register tables only at CommonMark block starts so `#note`-style lines cannot hide open rows (T-04-48/T-04-62), test-first with docs and rights refresh (gap closure, Wave 52)
- [x] 04-54-PLAN.md — Compute the route from the 04-49/04-52 evidence, the 04-53 outcome, aggregate docs probe, receipt freshness and named requirement lanes/tests; point ROADMAP/STATE at /gsd-secure-phase, the focused re-review and re-verification, or at /gsd-debug and gap planning; replaces superseded 04-51 (gap closure, Wave 51)
- [x] 04-53-PLAN.md — Re-qualify pinned RetroArch 1.22.2 once at the final round-4 code revision (single instance, pgrep empty before/after), record and bind the receipt, prove it fresh against fix(04-52), assert the named requirement lanes pass; halt to 04-53-branch.txt (gap closure, Wave 50)
- [x] 04-52-PLAN.md — verify_playable.py: snapshot verification also compares the directory set (debug follow-up of snapshot-inventory-mismatch), test-first with docs and rights refresh; record the 04-50 debug resolution and open T-04-SC (04-52..04-54) rows in 04-SECURITY.md (gap closure, Wave 49)
- [ ] 04-51-PLAN.md — Superseded by 04-54 on 2026-10-10, not executed (its route input was the debugged 04-50 halt). Original scope: route from the 04-49 evidence and 04-50 outcome (gap closure, Wave 48)
- [x] 04-50-PLAN.md — Refresh rights inventory, then re-qualify pinned RetroArch 1.22.2 once at the final round-4 code revision (single instance, pgrep empty before/after), record and bind the receipt, prove it fresh, assert the named requirement lanes pass (gap closure, Wave 47)
- [x] 04-49-PLAN.md — Re-prove round-4 red/green evidence (assertion failures only) in detached worktrees; HEAD build plus named CTest requirement evidence; record it on T-04-11/48/62 (rows stay open per T-04-48), add open T-04-SC (04-43..04-51) rows, record G3WR-01..05/G3IN-01..03 open with fix evidence (gap closure, Wave 46)
- [x] 04-48-PLAN.md — retroarch_smoke.py: diagnostic probe reports pid-record (G3WR-03), single pid-record diagnostic keeping the error class (G3IN-02), docs (gap closure, Wave 45)
- [x] 04-47-PLAN.md — independent_review.py: generalized reviewable finding IDs with malformed-ID rejection (G3WR-02), leading-$ containment (G3IN-01), docs (gap closure, Wave 44)
- [x] 04-46-PLAN.md — verify_playable.py: per-round review provenance with strict descent (G3WR-05), docs (gap closure, Wave 43)
- [x] 04-45-PLAN.md — verify_playable.py: rollback cleanup guard (G3WR-04), single-copy lane output (G3WR-01), docs (gap closure, Wave 42)
- [x] 04-44-PLAN.md — verify_playable.py: setup/entry guard with typed tokens and no traceback (T-04-11), docs (gap closure, Wave 41)
- [x] 04-43-PLAN.md — check_security_register.py: normalized frontmatter keys fail closed on quoted/duplicate keys (T-04-48), every GFM table form counted with fail-closed sweep (T-04-62), misnamed registers and verified-with-comment (G3IN-03), docs (gap closure, Wave 40)
- [x] 04-42-PLAN.md — Document round-3 contracts (provenance narrowed to ordering, receipt currency), route STATE/ROADMAP to the headless security audit (/gsd-secure-phase), focused re-review and re-verification after the receipt freshness probe, or to /gsd-debug and gap planning on a halt (gap closure, Wave 39)
- [x] 04-41-PLAN.md — Refresh rights inventory, then re-qualify pinned RetroArch 1.22.2 at the final round-3 code revision (single instance, pgrep empty before/after, 04-34 procedure), record and bind the receipt, prove it fresh against every RECEIPT_BOUND path (gap closure, Wave 38)
- [x] 04-40-PLAN.md — Re-prove red/green evidence in detached worktrees; record it on T-04-11/61/38/67 (rows stay open per T-04-48), reopen T-04-48 with G2WR-03 evidence, narrow T-04-38, add open T-04-SC (04-37..04-42) rows, record WR-11 and the eleven R2 findings open with fix evidence (gap closure, Wave 37)
- [x] 04-39-PLAN.md — verify_playable.py: evidence rollback for absent files and failed restores (G2WR-05), lane pipe drain without reaping (G2IN-02), full CTest after both wave-35 plans (gap closure, Wave 36)
- [x] 04-38-PLAN.md — verify_playable.py: receipt-time catch-all with minimal fail receipt (T-04-11), public build reasons (G2IN-03), reviewed_revision window ordering (T-04-38 narrowed, T-04-67, WR-11) (gap closure, Wave 35)
- [x] 04-37-PLAN.md — Review/register/smoke gates: absolute brace/extglob alternatives fail closed (T-04-61), 40-hex revision pin (G2WR-03), decimal-phase registers (G2WR-04), verified case (G2IN-01), launch-window signal (G2WR-06) (gap closure, Wave 35)
- [x] 04-36-PLAN.md — Focused contained re-review of residual, freshness-affected and T-04-SC (04-35)/(04-36) IDs (with re-qualification if receipt-bound code changed), phase-scoped `--require-closed --phase 04`, reconcile SECURITY/VALIDATION/REQUIREMENTS traceability/ROADMAP/STATE (gap closure, Wave 34)
- [x] 04-35-PLAN.md — Classify the 04-34 residual open IDs into fixed file groups and repair them test-first within a 14-file bound, or record them unrepaired with reasons (gap closure, Wave 33)
- [x] 04-34-PLAN.md — Re-qualify pinned RetroArch at the repaired HEAD (single instance), contained tool-scoped independent review of 77 IDs (43 threats, 34 findings) gated by tools/independent_review.py, transcribe verdicts, record D-GAP-01/D-GAP-02 (gap closure, Wave 32)
- [x] 04-33-PLAN.md — Qualification-tool robustness: lane/smoke process-group safety (GWR-04/05, T-04-54), clean docs-check exception path (T-04-11), review provenance binding (T-04-38), all-or-nothing evidence write (GWR-06), storage audit (GWR-02), GIN-01..04 (gap closure, Wave 31)
- [x] 04-32-PLAN.md — Gate hardening: tracked independent-review containment/verdict/transcription tool with the D-GAP-01 boundary, register gate fail-closed on schema drift (GWR-01), consistency CTest rename, phase-scoped closure and no-weakening config (GWR-03), quoted status (gap closure, Wave 30)
- [x] 04-31-PLAN.md — Re-qualify pinned RetroArch with --clean --check-docs at the repaired HEAD (fully automated), bind the fresh summary after commit, tool-scoped verdict-only independent review of all open threats and 22 findings, reconcile register/dispositions/ROADMAP/STATE with the computed next command (gap closure, Wave 29)
- [x] 04-30-PLAN.md — Remaining review findings, part 2: username token narrowed to GitHub Actions service accounts with documented residual (WR-06, T-04-60), dead smoke code (IN-02), core dependency parsing (IN-03), rights inventory rows (gap closure, Wave 28)
- [x] 04-29-PLAN.md — Remaining review findings, part 1: runtime writable-storage audit and documented guard (WR-08), workstream-gated register test and workstream block_on (WR-07), rights inventory rows (gap closure, Wave 27)
- [x] 04-28-PLAN.md — Launch safety: pre-launch single-instance refusal, PID-scoped quit, no orphan on outer timeout, process-group lane timeouts, survivor signalling limited to the lane's recorded child (CR-07, WR-03/04/05; gap closure, Wave 26)
- [x] 04-27-PLAN.md — Outside-block claim gate, guide private-path scan, atomic scanned records, guide prose rewrite (CR-04, WR-01, IN-01, IN-04 prose-claim gap; gap closure, Wave 25)
- [x] 04-26-PLAN.md — Mandatory evidence binding incl. .git-less snapshot, field validation, crosswalk provenance (CR-03/05, WR-02/09, IN-04 binding/scope gaps; gap closure, Wave 24)
- [x] 04-25-PLAN.md — Strict security register gate: frontmatter-only key, all register tables, closure mode, documented in docs/testing.md (CR-06, IN-04 register gap; gap closure, Wave 23)
- [x] 04-24-PLAN.md — Canonical private-path matching and fail-closed sinks, early-failure receipt, redacted CLI errors (CR-01/02/08/09, IN-04 scan/receipt gaps; gap closure, Wave 22)
- [x] 04-23-PLAN.md — Re-qualify pinned RetroArch at the current revision and reconcile Phase 04 traceability (gap closure, Wave 21)
- [x] 04-22-PLAN.md
- [x] 04-21-PLAN.md

**Wave 1**
- [x] 04-01-PLAN.md

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 04-02-PLAN.md
- [x] 04-03-PLAN.md

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 04-04-PLAN.md

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 04-05-PLAN.md

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 04-06-PLAN.md

**Wave 6** *(gap closure; blocked on Wave 5 completion)*
- [x] 04-07-PLAN.md — Bind qualification to a complete immutable source snapshot

**Wave 7** *(gap closure; follows Wave 6)*
- [x] 04-08-PLAN.md — Diagnose actual RetroArch exit and regenerate final qualification receipt

**Wave 8** *(gap closure; follows Wave 7)*
- [x] 04-09-PLAN.md — Normalize HOST coverage metadata while preserving human frontend handoff
- [x] 04-10-PLAN.md — Repair diagnostic path redaction, fixture identity, and pinned app quit target

**Wave 9** *(gap closure; blocked on Wave 8 completion)*
- [x] 04-11-PLAN.md — Bind receipt rows to committed archive bytes and reconcile the validation map

**Wave 10** *(gap closure; blocked on Wave 9 completion)*
- [x] 04-12-PLAN.md — Repair receipt types, complete path redaction, validation-map state and CPU inventory evidence

**Wave 11** *(gap closure; blocked on Wave 10 completion)*
- [x] 04-13-PLAN.md — Close escaped-quote path disclosure and reconcile review evidence

**Wave 12** *(gap closure; blocked on Wave 11 completion)*
- [x] 04-14-PLAN.md — Redact raw-quoted diagnostic paths, parse Info findings, and reconcile bounded sound-admission statuses

**Wave 13** *(actual frontend evidence; follows Wave 12)*
- [x] 04-15-PLAN.md — Observe pinned RetroArch only in a materially changed, functioning launch context

**Wave 14** *(gap closure; follows Waves 12 and 13)*
- [x] 04-16-PLAN.md — Repair newline-path diagnostic disclosure and contradictory review-state acceptance

**Wave 15** *(gap closure; follows Wave 14)*
- [x] 04-17-PLAN.md — Reject contradictory frontend closure claims and reconcile WR-06 evidence

**Wave 16** *(gap closure; follows Wave 15)*
- [x] 04-18-PLAN.md — Repair security-count, current evidence-map, and frontend claim gates

**Wave 17** *(bounded gap closure; follows Wave 16)*
- [x] 04-19-PLAN.md — Independently review and reconcile security/review dispositions with direct regressions

**Wave 18** *(bounded gap closure; follows Wave 17)*
- [x] 04-20-PLAN.md — Repair current review/evidence reconciliation and independently review the frontend sanitizer

**UI hint**: no

### Phase 5: Selected MVS Boot

**Goal**: A user can load the selected private MVS media and see the guest-executed game reach its attract/start path with a documented, bounded configuration.
**Depends on**: Phase 4's verified native API and fixture foundation, accepted 2026-10-12 for its bounded public fixture and candidate workloads. Game boot, required sound handshakes and selected frontend/hosted evidence remain Phase 5 responsibilities.
**Requirements**: MEDIA-02, MEDIA-03, MEDIA-04, GAME-02
**Success Criteria** (what must be TRUE):
  1. A C integrator can supply immutable normalized cartridge and BIOS regions for the selected MVS profile under explicit lifetimes, layout, byte order, and resource limits.
  2. A user can load the selected unmodified local game and BIOS archives through a documented RetroArch/import path whose bounded archive handling stays outside the native core.
  3. A user gets distinct, actionable missing, incompatible, unsupported, malformed, and limit errors; after a rejected load, valid media can load or the instance can be destroyed safely.
  4. In the selected configuration, the guest reaches the game's attract/start path through the owned 68000 and required MVS banking, protection, timing, interrupts, and sound-CPU handshakes, with source-qualified regression evidence and no canned boot or fabricated handshake.

**Plans**:38 total plans;32 execution receipts include historical halts.
Plan38 is solely ready, wave15 after completed14;37 remains a truthful halt.
This user-authorized consolidated run stops after38 and retains original C48/
conditionalC49, source/rights/gates/predicates and all13preconditions. Reuse the
reviewed parser; no repeated diagnosis/research. 28/13/15/16/17 remain held until
actual eligible38 evidence, and are not executed in this bounded authorization.
Next `$gsd-execute-phase 05 --gaps-only --wave 15 --ws first-playable-game`.

Historical planning provenance (superseded for current counts/routing): 23 physical current receipts, 22/29 countable completion records plus reopened incomplete 05-27; historical designed halts remain provenance; 05-26 is a historical halt; 05-29 closed its actionable repair ledger, and the original 05-27 halt before C27 is preserved byte-identically in history/05-27-2026-10-14-halt.md; current 05-27 is reopened incomplete with 0/3 tasks; 05-11 and 05-12 are executed but each stopped `replan-required` without closing G-05-3, so neither is complete in substance (six recorded plus eleven gap-closure plans 05-07..05-17 planned 2026-10-12 and split on plan-check revision so each plan stays under 15 files, plus three round-2 gap-closure plans 05-18..05-20 planned 2026-10-12 after 05-11 recorded replan-required; 05-18 exceeds 15 files by an explained atomic baseline change; plus round-3 gap-closure plan 05-21 planned 2026-10-12 after 05-12 stopped `replan-required` at `LEA (d16,PC),An`, owning the whole CPU/I/O/board/calendar/sound demand loop so it cannot dead-end on owner alternation, split on plan-check revision by time rather than by class into loop segments 05-21 (14 files) and 05-22 (15 files, at the threshold, after its 2026-10-13 revision declared `tests/owned_cpu/test_timing.c` for the 05-21 R20 stop), with one shared 20-rerun counter, and documentation/rights closeout 05-23; plus round-4 gap-closure plans 05-24..05-28 planned 2026-10-13 after 05-22 stopped at the R23 total bound (`SUBQ.L #n,Dn`) and 05-23 halted on a five-object history finding: loop prerequisites 05-24 (fresh-qualifier guarantee, audited plan-text history dispositions, MOVEM.L odd-address fix), demand-loop segment 3 split by time into 05-25 and 05-27 with a fresh, in-table-recorded bound of 30 more counted reruns (cumulative C 21-50, never reset), the independent review and test-first repairs at the 3a/3b boundary in 05-26 (added on plan-check revision to reserve review room inside the bound; segment plans revised to 14 files by placing any sound-handshake map in `src/mvs/mvs_bus.c` instead of a conditional new file), and closeout 05-28 ending in the re-review checkpoint). Recorded: 05-01, 05-02, and 05-04 complete; 05-03 halted without a selected guest checkpoint; 05-05 halted at local candidate gates; and 05-06 halted at Task 2 because independent selected configuration and sourced guest-predicate evidence are unavailable. Plan 05-06 cleared the diagnostic oracle/rights gates and passed exact-SHA hosted MVS qualification for PR #2, but the selected boot requirement remains open. Phase 05 remains incomplete; selected-media compatibility, attract/start, and actual RetroArch behavior remain unqualified.
**Wave 1**
- [x] 05-01-PLAN.md — MVS media path and guest-driven selected boot

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 05-02-PLAN.md — Split selected game/BIOS mapping and exact seven-test current-revision CI evidence

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 05-03-PLAN.md — Source-qualified selected-guest boot to direct attract/start and pinned-app smoke (halted)
- [x] 05-04-PLAN.md — Source-justified guest-write checkpoint, bounded selected run and conditional pinned-app smoke

**Wave 4** *(05-05 and 05-06 halted; 05-06 hosted candidate gate passed)*
- [x] 05-05-PLAN.md — Reviewed public-safe revision and exact-SHA hosted seven-test MVS receipt
- [x] 05-06-PLAN.md — Reconcile oracle/rights gates, establish bounded selected-guest evidence, and bind hosted results to the final SHA

**Gap closure (planned 2026-10-12; 05-07..05-11 executed in waves 1-5)**
- [x] 05-07-PLAN.md — Fetched, digest-verified predicate sources (halt gate), cartridge P1 fixed window and executing-instruction PC accessor
- [x] 05-08-PLAN.md — Tracer: source-verified BIOS-protocol attract/start predicate, stall diagnosis and one diagnosed selected run
- [x] 05-09-PLAN.md — Distinct selected-media import/load errors, recovery and local negative controls
- [x] 05-10-PLAN.md — Demand-driven VBlank/timing, line counter and cartridge banking (shared mvs_board_behavior CTest)
- [x] 05-11-PLAN.md — Demand-driven owned-68000 encodings, bounded to observed encodings (executed; stopped replan-required, superseded by 05-20)

**Gap closure round 2 (planned 2026-10-12 after the 05-11 replan-required stop; runs before 05-12, sequential waves 6-8)**
- [x] 05-18-PLAN.md — Owned-68000 exception-entry baseline corrected to UM Table 8-14 (reset 40, IRQ 44, address error 50, TRAP 34) across CPU, SDK diagnostic oracle and MVS tests, as an explained intentional baseline change
- [x] 05-19-PLAN.md — A7 stack-bank mirror helper and Section 8 (MC68000) timing-citation audit with test-first corrections
- [x] 05-20-PLAN.md — Demand-driven owned-68000 encodings continued from BRA (byte displacement), bounded to 16 reruns with handoff/replan stop rule

**Remaining gap closure (historical executed-wave numbers remain provenance; current recovery schedule revised 2026-10-13)**

Historical 05-24 depends on completed non-halted 05-22. Halted 05-23/25/26 PLAN/SUMMARY/stop records remain unchanged required provenance. The retained recovery schedule begins with 05-29 after the frozen whole-phase batch/ledger and completed 05-24, never halted 05-25/26. 05-29 completed; 05-27 originally halted before C27 and is reopened incomplete, then its fresh Task 1 continuation stopped at full G3 with one `private-root` finding attributed to existing commit 63c1d2c. Retained sequential waves are 13:05-29 → 14:05-27 → 15:05-28 → 16:05-13 → 17:05-14 → 18:05-15 → 19:05-16 → 20:05-17. The concrete G3 classification blocker is corrected by focused debug; 05-27 remains incomplete pending fresh Task 1 gates; later waves remain unready until actual dependency closeout. Shared-tree/document coupling prevents parallel plan execution.

Recovery routing disposition 2026-10-14: the original diagnostic checkpoint and both original archive causes remain UNKNOWN. One deliberate capture-enabled required owned Debug gate at 330f88d passed65/65 (161.61s), qualification_runner177/177 (152.174s), both named cases, no skips/mismatch captures. This establishes present readiness only. The byte-identical historical27 halt is retained; current canonical SUMMARY records blocked incomplete work (0/3), which installed OpenGSD1.16.0 natively excludes from completion pairing. The canonical file remains present for safe-resume provenance. Native initial ready_plans is exactly[05-27]. No scheduler patch, CLI selector, alias or plan change is needed.

Next command: `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`. Focused G3 debug corrected the exact historical-source false positive and verified the amended full gate with actual local private inputs, retaining every other predicate. Include [05-27-RESUME.md](phases/05-selected-mvs-boot/05-27-RESUME.md) as fresh Pattern C input, verify preparatory567a732 ancestry, and resume all Task 1 gates before C27. The canonical failed G3 receipt remains blocked 0/3; no owned Debug/SDK or counted guest run followed in this debug step. Enable existing private capture for directly invoked required CTest. Do not replay29 or reset/rebase C. Both original archive causes remain UNKNOWN; no phase acceptance or later plan execution occurred.

05-29 owns every current actionable ledger repair with regression/schema/source/rights reconciliation and automatic same-run independent focused review. No selected qualification/count occurs there; the historical table and C26 stay unchanged. 05-27 requires successful 05-29 recovery, starts from actual R20/C26 with a counted resume confirmation at C27, then consumes only the remaining C27..50 (24 slots). No nonexistent C35 handoff, counter reset/rebase or second segment-start is manufactured; the C50 R23 no-run total-bound stop remains exact. 05-28 classifies the actual result and automatically reviews the combined repair/continuation diff from retained RR_BASE 5784c9b. 05-13 retains exact protection/Condition B/attract_start preconditions; R20/other stops/unconsumed bounds cannot run it, and the media sentinel halts downstream. 05-14 retains bridge ownership; 05-15 remains agent-runnable pinned-app work. These plans are unexecuted; Phase 05 remains incomplete.

- [x] 05-12-PLAN.md — Demand-driven Z80 sound handshake, I/O status and calendar (executed; REG_DIPSW added, then stopped replan-required at `LEA (d16,PC),An`; Z80 handshake not demanded)
- [x] 05-21-PLAN.md — Demand loop segment 1 from `LEA (d16,PC),An`: owned-68000 encodings, I/O/status/DIP, board registers and interrupt sources, calendar and Z80 sound handshake, counted reruns 1-10, handing off to 05-22 at its bound and otherwise stopping only at the 05-13 precondition or an architectural/environment stop — executed 2026-10-12; stopped `replan-required` (R20) after counted rerun 9 at `EORI.B #imm,Dn` (undeclared `tests/owned_cpu/test_timing.c` control); GAME-02 Pending
- [x] 05-22-PLAN.md — Demand loop segment 2 (same classes and counter, plus declared `tests/owned_cpu/test_timing.c`; revised 2026-10-13 for the 05-21 R20 stop): runs from the R23 handoff (counted reruns 11-20) or from the recorded R20 stop row (counted reruns 10-20, first `EORI.B #imm,Dn` with its test_timing.c control moved test-first), otherwise pass-through
- [x] 05-23-PLAN.md — Loop closeout: ORACLE.md/SUBSET.md transcription, Z80 runtime claim boundary, media claim table, stop classification and rights refresh (executed; R23 classified, halted on a history-scan finding)
- [x] 05-24-PLAN.md — Loop prerequisites: qualifier rebuild and `--check-fresh` staleness check, audited dispositions for five plan-text history objects plus a plan-text privacy guard, MOVEM.L odd-address exception fix and neighbor-label correction
- [x] 05-25-PLAN.md — Segment 3a executed to R20 at C26: five CPU forms and REG_STATUS_B high byte admitted; existing MVS output-3 fault control blocks the next demand, attempted RED reverted, no C35 handoff; independent review at 05-26 and GAME-02 Pending
- [x] 05-26-PLAN.md — Review and bounded repairs executed, halted at `replan-required (WR-01)`: independent review 95ee7a04ada1 (0 Critical, 2 Warnings, 0 Info), outcome / RR_BASE 5784c9b, calendar test-text repair 4ca685e and routing f3ebce3; halted summary b8a2bcb. Importer freshness repair needs undeclared wrapper/test files; C26 unchanged, R20 and 25-SR-06 retained. 05-27 and all later plans stay blocked.

**Wave 13**
- [x] 05-29-PLAN.md — One bounded ledger repair: executable/source/receipt identity, calendar no-ops, recorded output-3 control ownership, coverage/validation reconciliation, archive UNKNOWN investigation and same-run focused independent review

**Wave 14** *(05-32 was the only ready plan after completed nonhalted 05-29; halted 05-27/30/31 receipts are preserved)*
- [x] 05-27-PLAN.md — Historical 3/3 execution receipt at C46/R22; halted output preserves unresolved selected execution error
- [x] 05-30-PLAN.md — Halted execution receipt, 2/3 tasks: diagnostics, disabled-NMI control and independent repair review; owned Debug inventory failure blocks remaining gates and C47, which was not attempted
- [x] 05-31-PLAN.md — Halted execution receipt, three executed tasks: wrapper fixes and CMake identity implemented; required self-test and aggregate gates unaccepted; noC47
- [x] 05-32-PLAN.md — Real inventory self-test regression/repair, exact five-path identity/docs cascade, current gates, same-run independent review, and one C47 diagnostic halted at a sound-CPU bus-access error

**Wave 14 — independent implementation**
- [x] 05-14-PLAN.md — Complete3/3 bounded synthetic bridge and reviewed CR-01/CR-02 repairs; no selected check

**Wave 15 — bounded post-debug continuation**
- [x] 05-33-PLAN.md — Halted before Task1 at zero-call entry provenance preflight; independent review blocked on missing external private-evidence anchor; no C48 reservation or selected call

**Wave 15 — prospective entry recovery and inherited continuation** *(executed; halted2/4)*
- [x] 05-34-PLAN.md — Halted2/4 after prospective coordinator pin and real entry-check; synthetic append rejects audit/finish/C49; no full gates, C48 reservation or guest call; historical33halt preserved

**Wave 15 — lifecycle repair and bounded continuation** *(executed; halted before C48)*
- [x] 05-35-PLAN.md — Halted0/3 accepted tasks beforeC48:134controls and real independently pinned entry-check passed; incomplete pre-publication review report blocks full gates/calls; central security reconciled

**Wave 15 — complete prepublication review and bounded continuation** *(executed; halted at the C48 full-gate boundary)*
- [x] 05-36-PLAN.md — Executed to zero-call halt:146controls, independent pre-capture acceptance, pin and entry-check passed; full gate rejected five CTest name-padding parses and one SDK-matrix stderr-summary parse; C48 unspent; final review/finish route halt;35halt preserved

**Wave 15 — live gate parser repair and bounded continuation** *(executed; halted before full gates)*
- [x] 05-37-PLAN.md — Independent pre-gate review found conflicting CTest failure-trailer acceptance; actual C48 check/audit confirmed no reservation and zero native calls; C48 unspent; preserve36halt
- [ ] 05-38-PLAN.md — Reviewed-parser recovery, fresh accepted publication, inherited full gates and bounded C48/conditionalC49; user-authorized plan→execute run ends after38

**Wave 16** *(only actual accepted37 R17/R18/R19 and unchanged13 predicate unlock acceptance; synthetic14 alone does not)*
- [ ] 05-28-PLAN.md — Actual recovered-loop closeout and automatic independent combined recovery/continuation review from RR_BASE 5784c9b before any eligible 05-13 branch

**Wave 17**
- [ ] 05-13-PLAN.md — Demand-driven protection, conditional user decision and final two-run selected boot result

**Wave 18**
- [ ] 05-15-PLAN.md — Actual pinned RetroArch selected load with scripted coin/start response and malformed rejection

**Wave 19**
- [ ] 05-16-PLAN.md — Salvaged hosted MVS receipt route, CI permissions/secrets gate and independent outgoing-diff review

**Wave 20**
- [ ] 05-17-PLAN.md — Phase 04 receipt re-qualification at the final code revision, history allowlist, PR, exact-SHA hosted receipt, PR #2 closure

### Phase 6: Active Title Control

**Goal**: A user can enter and control one stated active Metal Slug X scene with the required visible board behavior.
**Depends on**: Phase 5
**Requirements**: GAME-03, GAME-04
**Success Criteria** (what must be TRUE):
  1. A user can enter the selected active scene in RetroArch and use the documented mapping to move and fire; the effects come from guest execution and emulated input, not title-specific canned output.
  2. A user can see the scene's required graphics, layering, palettes, and scrolling, with the supported scene and unresolved raster/timing behavior stated precisely and original slowdown preserved where modeled.

**Plans**: TBD

### Phase 7: Sound and Scenario Qualification

**Goal**: The selected scene has representative guest-driven sound, and clean-tree public checks plus a separate private local run establish the exact native, libretro, and game claims.
**Depends on**: Phase 6 and the sound admission evidence from Phase 4
**Requirements**: API-06, SND-03, SND-04, QUAL-01, QUAL-02, QUAL-04
**Success Criteria** (what must be TRUE):
  1. A maintainer can run a public guest-driven sound fixture through Z80/YM2610 and reproduce non-silent, signal-qualified output with meaningful controls, identifying native chip output separately from resampling and device behavior.
  2. In the pinned RetroArch setup, a user hears representative music and action-triggered effects while moving and firing in the selected scene; machine-observable steps of the exact local boot-to-play scenario are reproducible by automated checks, with only residual subjective or unavailable evidence requiring a human, and missing sound behavior is stated.
  3. A maintainer can repeat and partition the supported fixture workload and interleave or concurrently run distinguishable native instances while matching isolated-baseline guest, video, and audio results at equal emulated boundaries.
  4. A maintainer can run clean-tree, proportionate local and public-CI checks on the public fixture through native and real libretro consumers, comparing frame, input, and audio observations at matching emulated boundaries with documented conversion, and covering lifecycle, malformed inputs, relevant fuzz/sanitizer, and retained diagnostic SDK regressions.
  5. A consumer can identify the exact qualified private scenario, public fixture coverage, oracle ancestry, and unknown or unsupported behavior in current documentation; private media identities and derived evidence stay local, and fixture success, emulator agreement, or BIOS/archive integrity is not presented as broader hardware or game compatibility.

**Plans**: TBD

## Sequencing and Evidence Boundaries

The Phase 4 frame contract may expose an initially silent audio buffer, but API-06 and native/libretro audio equivalence remain open until Phase 7. Phase 5 must implement any Z80/sound-CPU handshakes that the real boot path requires; deferring audible YM2610 output does not license a fake handshake. A failed sound admission or unexpectedly large CPU/board gap triggers explicit bounded replanning, not reduced acceptance. Public fixture CI and private game qualification are separate claims. Private archives, identities, captures, traces, and logs remain outside Git, public CI, and releases. An implementation-reference match is not original-hardware proof.

Each phase includes the automated evidence and independent review appropriate to its new behavior, including isolation and determinism checks as the relevant machine state is added. Phase 7 owns the final combined audio/video/input and consumer qualification; it does not defer earlier regression testing. Phase 4's first vertical result is visible fixture/input behavior before the bounded sound admission work. Guest framebuffers and the existing RetroArch interface do not require a new core-owned application UI or a separate UI-design workflow.

## Progress

**Execution Order:** Phase 4's verified native API/fixture foundation → Phase 5 MVS boot engineering → Phase 6 → Phase 7. Phase 4 was accepted on 2026-10-12 for its bounded public-fixture and candidate workloads; its verification owns that acceptance. Phase 5 remains incomplete, with Plan37 halted before full gates and C48 unspent; replan the parser correction and fresh publication boundary before execution. The downstream guest, app and hosted owners remain held under their unchanged predicates. Fixture acceptance does not establish selected-game boot.

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 4. Public Playable Tracer | 62/62 | Complete    | 2026-10-12 |
| 5. Selected MVS Boot | 32/38 | Incomplete:38ready, authorized bounded execution; C48/C49unspent; downstreamheld; C47retained | - |
| 6. Active Title Control | 0/TBD | Not started | - |
| 7. Sound and Scenario Qualification | 0/TBD | Not started | - |

### Historical Phase 05 Routing Notes

The dated notes below are retained provenance, superseded by the current Phase 05 plan list and current boundary.

Current execution routing correction (2026-10-14): P27-R20-01 independently rejected the premature C45 documentation-ownership stop. Plan 05-27 is reopened at its existing sound-command demand; C45 and the shared table remain unchanged, next eligible observation C46 after required implementation/gates. Admission-document updates remain assigned to 05-28. Continue the current execute step; do not start new planning for that deferred document. This supersedes earlier C45 R20/completion routing above; Phase 05 remains incomplete.

Current execution boundary (2026-10-14): 05-27 remains incomplete at C45. The authorized Z80 debug repair passes full applicable gates and CLEAN focused review; repair commit identity/source/control and exact source-disposition G3 pass; final documentation revision checks are manager-owned. Candidate WIP5830235 and initial failures are preserved. An alternate compatible private input is staged with originals retained; no selected import or C46 occurred. This debug step advances no named workflow. Plan28 and later runtime plans await actual resumed27 closeout. This supersedes earlier immediate-continuation or admission-document planning routes.

2026-10-14 terminal debug boundary: repair `4c99656` is committed and independently reviewed. Plan 05-27 remains incomplete 1/3 at C45; Phase 05 and GAME-02 remain incomplete. Exact owning G3 uses the reviewed public-source disposition, preserving original strict findings and every other predicate. No selected import or execution occurred. Next user-invoked command: `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`.

Current plan boundary (2026-10-14): 05-27 is complete, 3/3 tasks, with the fresh C46 `native_execution_error` classified as R22 replan-required. The 05-27 checklist and 23/29 summary count reflect that closeout; the earlier C45 continuation text above is historical. Phase 05 and GAME-02 remain incomplete. Next command: `$gsd-plan-phase 05 --ws first-playable-game --gaps`; do not start 05-28 before the R22 replan.

Historical planning boundary before05-30 execution (2026-10-15 UTC): Plan 05-30 was planned, three tasks, Wave 14; independent plan check passed after one revision. No selected run occurred, C46/50 and MAX_RUN_CHUNKS 256 unchanged. Only 05-30 is ready. Phase 05 remains incomplete. Next `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`; pause before execution.

Current planning boundary (2026-10-15): 05-31 is planned, three tasks, sole ready plan; independent recheck passed after one revision. 05-30 remains halted2/3, Phase05 incomplete, C46/R22 unchanged, noC47. Next `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`; pause before execution.

Current planning boundary after05-31 (2026-10-15): Plan05-32 is planned with three tasks, sole ready wave14 owner after completed29. Exactly five nonplanning paths cover actual inventory self-test regression/repair, two source_hashes and three generated manifest records, dated testing evidence, current gates and same-run independent review/fixes/re-review. Security table repair is already measured; new32 threat statuses remain proposed until execution/audit. At most one conditional diagnosticC47 follows all gates/review; every unaccepted result uses native halted/blocked and holds28/13..17. C46/R22 and256chunks unchanged; both archive causes UNKNOWN. Phase05 remains incomplete. Next user-invoked command: `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`; pause before execution.

Current debug boundary (2026-10-15): independently reproduced missing YM port/clock/timer/IRQ integration repaired in d8d7437, rights bound in a4a9de6, exact current-guard declarations in61ed03d. Independent re-review has no open findings; final Debug/ASan affected13/13 and TSan20/20 pass. Exact C47 cause and both original archive causes remain independently UNKNOWN. No selected rerun or C48+ occurred. Fresh whole-phase verification at61ed03d is gaps_found,2/5 truths and2/4 criteria; current ledger retains frame/input, selected, hosted and security owners. Phase05/GAME-02/MEDIA-04 remain incomplete;05-28 stays unexecuted and held. Next user-invoked command: `$gsd-plan-phase 05 --gaps --ws first-playable-game`. Do not auto-start planning or another observation.

Current planning boundary after C47 debug (2026-10-15): new 05-33 has three tasks;
retained 05-14 is the only initially ready plan for synthetic frame/input work.
Fresh independent plan recheck passed after one revision resolved two blockers
and one warning. The approved chain is 14 → 33 → 28 → 13 → 15 → 16 → 17;
selected acceptance keeps the unchanged 13 predicate. C47 remains immutable,
C48/C49 require exact-tree gate/review receipts, total50/256 and C50 no-run
remain. Phase05 is incomplete. Next user-invoked command:
`$gsd-execute-phase 05 --gaps-only --ws first-playable-game`. Pause before execution.

Current execution checkpoint after 05-14 (2026-10-15): Tasks1/2 and the bounded
qualifier implementation are committed, but independent CR-01 remains open.
S29 permits PLAYER_START on title timeout; the current response token/log prove
only temporal ordering. D-07 requires the response to remain unestablished.
No completion SUMMARY or requirement completion is recorded; resume these
commits after a source-supported fix rather than re-executing Tasks1/2.
Plans33/28/13/15..17 remain held; C1..C47 and the50/256/C50 no-run bounds are
unchanged. No selected-media, app or hosted action occurred. Next user-invoked
command: `$gsd-debug "Phase 05 input-response false positive" --ws first-playable-game`.

Current debug boundary after05-14 (2026-10-15): CR-01 is repaired for the
source-semantic fresh BIOS P1 Start indication plus PLAYER_START transfer,
with polling-but-ignored timer negatives and independent clean re-review.
Source fb5078a and rights800e49f pass affected Debug34/34, ASan4/4, source141,
manual predicate mutation/revert/reapply and committed exactG3/public/docs
gates; fixture-only cleanup passed2/2 and preserves payloads. No game/credit
acceptance, arbitrary-BIOS causality or selected-media result is inferred.
Plan05-14 and Phase05 remain incomplete; no SUMMARY or requirement completion
was created. The earlier debug-command checkpoint is superseded: resume
retained14closeout via `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`.
Do not redo Tasks1/2 or advance before user continuation. C1..C47,
total50/MAX_RUN_CHUNKS256/C50 R23 no-run and all selected acceptance predicates
remain unchanged; exactC47 and both original archive causes remain UNKNOWN.

Current execution continuation after05-14 closeout: Plan14 is complete3/3 with
committed SUMMARY, zero current independent findings, owned Debug67/67 and
reviewed byte-bound qualifier freshness. Source9c556c2 and rights191c811 preserve
the bounded BIOS P1 indication contract. No selected call occurred; C47 remains
the last observation. Phase05 is incomplete,27/33 execution receipts; requirements
and security acceptance remain pending. Within this authorized execute step the
sole next ready owner is05-33, gated by its own full tests, exclusive durable
reservation and exact-tree review. If interrupted resume with
`$gsd-execute-phase 05 --gaps-only --ws first-playable-game`.

2026-10-16 final planning boundary:05-35 is planned3tasks, sole native-ready
plan. Independent check passed with override; the user accepted its bounded
14-file scope warning for planning only. All4 requirements/8decisions are
covered. Exact documentation ownership preflight passes without changing
scanner predicates. Phase05 remains incomplete; C47 last, no selected call.
Next `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`; pause here.

2026-10-16 current execution boundary:35 is halted beforeC48. Lifecycle134
controls and real independent35entry-check passed, but fresh pre-call review
rejected missing required report content at publication. The coordinator
pinned too early. Current closeout records available details and retires the
unused entry for calls; its helper/entry/pin and old33/34evidence remain
unchanged. No full gates, reservation, selected call, runtime repair, app or
hosted action occurred. Security reconciliation passes30highopen/5mediumopen;
Phase05 incomplete. Next `$gsd-plan-phase 05 --gaps --ws first-playable-game`.
Do not resume halted35 or start28; no later named step has started.

2026-10-16 historical planning boundary:05-36 is planned3tasks, final independent
check0blockers/0warnings. Only36ready,28/13/15/16/17held;35halted evidence and
C47last remain. No implementation or selected action in planning. Next:
`$gsd-execute-phase 05 --gaps-only --ws first-playable-game`. Pause here.

2026-10-16 historical execution boundary:05-36 halted at the full-gate parser
refusals; its original accepted entry/pin and final47bd7f5receipt remain
point-in-time evidence. C48 unspent, zero native calls, no ready plans;
28/13/15/16/17 held. Next `$gsd-plan-phase 05 --gaps --ws first-playable-game`.
Do not begin that named step before the user continues.

2026-10-16 historical planning boundary (superseded by37halt):05-37 planned3tasks and independently
rechecked with0blockers/0warnings after correcting the28source-label warning.
Only37ready, all downstream ownersheld; Phase05incomplete. C47last,
C48/C49unspent. Next `$gsd-execute-phase 05 --gaps-only --ws first-playable-game`.
Pause before execution.

2026-10-16 current execution boundary:05-37 halted before full gates after
independent review found that the pinned CTest parser accepts contradictory
failure trailers. The actual C48 check/audit confirmed no reservation or native
call. C48 remains unspent; Phase05 is incomplete and downstream owners held.
Next `$gsd-plan-phase 05 --gaps --ws first-playable-game` to replan the parser
correction and fresh publication boundary. Pause before planning.
