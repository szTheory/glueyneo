---
status: resolved
trigger: "Plan03-05 Task2 Windows SDK static library fails the public-content personal-path gate"
created: 2026-10-25
updated: 2026-10-25
---

## Symptoms

- Expected: complete unsigned Windows SDK archive scans clean and runs its relocated consumers before any publication.
- Actual: archive build and JSON parsing pass, but `static/lib/glueyneo.lib` reports `personal-path`; release stays unpublished with zero assets.
- Error: `ReleaseConsumerTests.test_release_archive_rebuilds_offline_and_relocates_consumers` rejects a nonempty archive scan finding.
- Timeline: existing Windows SDK matrix passes. Newly added actual archive CI first found compiler identity parsing, then stderr/JSON mixing; those were repaired. A profile-path leak remains with both Visual Studio and explicit Ninja packaging.
- Reproduction: public PR10 at `083f332d4632daf65042c604d67e651df4fc3219`, CI40211405017, Windows job121223350337. Previous same privacy finding at head6f16b48, run40210653677/job121220986828.
- Scope: isolated public clone `/private/tmp/glueyneo-sdk-public-unblock`; root contains later local gameplay and private refs and must not be pushed. Immutable v0.2.0 source is be43c51350ba40a91d65c577c6c12bf477f340c1. Packaging helper uses reviewed trusted workflow SHA; tag never moves.

## Current Focus

hypothesis: packager creates extracted source/build under Windows default temporary profile directory; library metadata retains that path even with Ninja
test: trace workspace creation and classify redacted archive metadata; test a nonpersonal explicit packaging workspace with unchanged archive scanner and real consumers
expecting: identify the path source and remove personal input paths before compilation, without detector exceptions or runtime source changes
next_action: debug repair complete; parent retains protected merge and release staging inside Phase03 Plan03-05 Task2

## Evidence

- `build_archives` uses `tempfile.TemporaryDirectory(prefix="glueyneo-release-")`; all extracted source and build paths derive from it. Windows default temporary directory is under the runner profile; RUNNER_TEMP is a separate CI-owned workspace.
- Owned runtime source search found no `__FILE__` usage. Neither archive member names nor object-body origin has been directly observed; avoid claiming one without evidence.
- Both generator configurations fail the same static library detector. Ninja is not a proven privacy repair; keep failed attempts.
- Exact-head review has no Critical/Warning implementation findings, but hosted privacy gate is failing and overrides any completion claim.
- timestamp: 2026-10-25 — Investigator confirmed the packager's unqualified default temporary workspace is the configuration input that allows a Windows profile path into compiler inputs. Candidate selection: explicit workspace parent, otherwise RUNNER_TEMP, otherwise platform temporary default; reject profile-rooted Windows workspaces before compilation. Binary metadata origin remains unobserved, so this is a tested candidate direction pending actual Windows archive evidence.
- timestamp: 2026-10-25 — Initial local candidate checks passed release consumers 10/10, release identity 5/5 and public-content scanner 19/19. Independent review found a Windows extended-drive-prefix bypass in the new pre-build profile guard. The investigator normalized that prefix, added a boundary regression, and requested re-review; these initial results do not cover the final revision.
- timestamp: 2026-10-25 — Current trusted helper successfully built the immutable original release source on macOS using an explicit neutral workspace. Source archive SHA256: 7877791d15a8124df2a7ec90aed5c1408040ec73be7ec19b97fd3fd3e3d39079; SDK SHA256: b79802cbbc78f772dd9d52e4cb7bc9848fe73a87247e70cbd62fc725bab8d68b. This is macOS evidence only; Windows archive privacy remains pending.
- timestamp: 2026-10-25 — Candidate cf45f6306800e561739122d21c903f16892a7b38 narrowly committed three owned public files. Final-diff and post-commit local release consumers passed 11/11; workspace boundary tests 4/4; adjacent release identity 5/5 and scanner 19/19. Strict root/history and both immutable-source macOS archives scan passed with findings [] and 77 rights items. A default-only selector mutant was rejected by the precedence regression. Actual Windows scan remains pending parent CI.
- timestamp: 2026-10-25 — Exact-head hosted CI52 run [40212662345](https://github.com/szTheory/glueyneo/actions/runs/40212662345) completed success at cf45f6306800e561739122d21c903f16892a7b38. [Windows job121227077590](https://github.com/szTheory/glueyneo/actions/runs/40212662345/job/121227077590) passed the actual archive strict scan, offline rebuild and relocated consumer step, 11 cases/11 assertions, 25.375 seconds, output SHA256 08493e52a755e3cea2c533202c584239a1ce387f7f0901b68f20321beed88055. Checkout and SDK_SOURCE_REVISION matched cf45. Windows matrix separately passed 43 cases/1,440 assertions across 10 internal lane executions.
- timestamp: 2026-10-25 — [Required aggregate job121227607894](https://github.com/szTheory/glueyneo/actions/runs/40212662345/job/121227607894) passed at the same source revision, 7 lanes/1,159,839 assertions, issues []. All six matrix jobs and public-content passed. Isolated clone remained clean at cf45; only the existing PR10 branch was pushed. No merge, release or tag writes occurred.

## Specialist Review

Python specialist mapping is `python-expert-best-practices-code-review`; that skill is unavailable in the current installed skill catalog. Focused independent candidate review will cover workspace precedence, cleanup, privacy fail-closed behavior and regression evidence instead. No scanner exceptions or binary rewriting are proposed.

Focused independent review found one Warning: extended Windows drive paths bypassed the initial guard. Repair and regression were added. Re-review passed all four workspace tests and found no newly introduced blocking defects. Exact-head Windows archive qualification subsequently passed.

## Eliminated

- Generator selection alone does not remove the profile path (actual Ninja failure).

## Resolution

root_cause: unqualified default temporary workspace selection exposed Windows profile paths to compiler inputs, retained in the static library; changing generator alone did not remove them. Exact archive-member/object metadata location remains unobserved and is not claimed.

fix: cf45f6306800e561739122d21c903f16892a7b38 adds explicit workspace parent selection, defaults to RUNNER_TEMP when present, rejects known Windows drive profile roots (including extended prefixes) before compiling, preserves temporary cleanup and leaves the archive scanner unchanged. Docs describe known guard limits and the final scanner gate.

verification: exact-head Windows archive scan, offline rebuild, relocated consumers and required CI aggregate pass at cf45. guardrail_verdict: accepted. No publication, tag movement, scanner relaxation or private archive upload was performed. User direction PROJECT-D-45 and the delegated automated qualification replace ceremonial human confirmation; no human UAT was requested. Parent retains merge/release responsibility; Phase03 Plan03-05 Task2 remains in progress beyond this repaired defect.

## Prevention

- Code/configuration branch: the helper delegated workspace choice to tempfile without constraining compiler input paths. Neutral RUNNER_TEMP default plus an explicit parent option removes the demonstrated CI profile input; the known-drive profile precondition fails before compilation, including extended path syntax.
- Environment branch: Windows temporary defaults can be profile-rooted. Generator changes preserved the same underlying workspace and therefore did not repair the leak. The successful neutral-workspace run distinguishes this cause while leaving exact binary metadata origin unknown.
- Why not caught: SDK matrix success covered build/consumer behavior but did not establish the strict full release archive was clean; the newly exercised actual archive gate caught the defect and remained blocking throughout repair.
- Recurrence guard: tests/consumers/test_release_consumer.py covers parent precedence, invalid parents, Windows profile/extended-path rejection and neutral boundaries. Its test_release_archive_rebuilds_offline_and_relocates_consumers scans the complete actual archive and runs relocated consumers in Windows CI; no scanner exemptions were added.
- Cycles: 1 bounded investigation + 2 candidate fix iterations (initial guard, extended-path review repair); earlier generator failure retained as prior evidence.
