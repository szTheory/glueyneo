# Phase 03 hosted qualification receipts

## Current delivery disposition — 2026-10-25

**The unsigned [v0.2.1 SDK](https://github.com/szTheory/glueyneo/releases/tag/v0.2.1) is published at public source `fdc241e0f554d61c7a270cad141fd51c2aa2b334`.** This section and [03-DELIVERY-RECEIPT.json](03-DELIVERY-RECEIPT.json) supersede dated pending/staffing statements below. Final execute hooks and phase-goal verification remain separate from this delivery outcome.

Final version PR9 head `fbce9f172d4ec8bd836086e427c22e376ed54857` had clean independent exact-head GSD review and passing CI40220831567 before its protected merge. No protection bypass was used. Main CI[40222108429](https://github.com/szTheory/glueyneo/actions/runs/40222108429) at the release source passed7 evidence lanes,1,159,040 matrix assertions plus802 content-input checks, with0 issues. Its downloaded aggregate ZIP hash and internal canonical digest were verified; retain [the exact receipt](03-PUBLISHED-CI-AGGREGATE.json). Matrix command cold maximum42.427865s, critical72.156s and summed3.5422573 runner-minutes exclude checkout/setup/upload/aggregate/queue overhead and billing rounding. These are CI costs, not emulation performance claims.

Release[40222108594](https://github.com/szTheory/glueyneo/actions/runs/40222108594) freshly built all3 SDK archives, staged5 assets, downloaded/hash-verified them in the trusted stage job, then ran offline source rebuild and relocated static/shared diagnostic consumers in read-only jobs on Linux x86_64, macOS arm64 and Windows x86_64. Linux scanned downloaded archives/available selected history/rights before the App publisher re-queried completeness and changed draft=false. Publisher and always-started release-policy passed; effective token scope was exactly this repository and post-job revocation was observed. Actual token expiry and installation-wide grants remain unmeasured.

All5 published asset URLs returned HTTP200 without authentication. Exact bytes matched the independently retained trusted CI manifest (including manifest byte equality); a fresh local macOS offline rebuild and static/shared consumer passed. [Downloads](03-PUBLISHED-DOWNLOADS.json), [local consumer](03-PUBLISHED-LOCAL-CONSUMER.json), [expected manifest](03-PUBLISHED-EXPECTED-MANIFEST.json) and [content scan](03-PUBLISHED-CONTENT.json) retain source/digest identities. The scanner examined167 source files,1,432 available selected-history objects,284 archive files across4archives and1 supplied download receipt;0findings/77rights rows. The usual immutable upstream license-contact dispositions are retained; detector-negative evidence is not proof of universal secret absence or independent legal advice. Archive compiler manifests report GNU13.3.0 on Linux, AppleClang17.0.0.17000013 on macOS and MSVC19.51.36260.0 on Windows; the separate CI matrix includes Linux Clang/GCC and sanitizer/fuzz lanes. CMake3.20 floor and unlisted platform/compiler/hardware/game/performance claims remain unqualified.

Partial-recovery qualification retains the original `v0.2.0`/`be43c513...` draft423492876 with all5 assets, unpublished. A maintainer seeded1of5 expected scanned/digest-verified assets; the App uploaded only4missingassets. This is deliberate partial-state recovery, not an observed mid-upload network interruption. Run[40220803583](https://github.com/szTheory/glueyneo/actions/runs/40220803583), workflow`efb0c6e...`, passed attempts1–3: full held qualification, native stage rerun and native consumer-only rerun using previous successful stage outputs. No asset identities changed and no SDK rebuild occurred. A post-publication dispatch[40222563029](https://github.com/szTheory/glueyneo/actions/runs/40222563029) passed control/policy as a no-op; all build/stage/consumer/publish jobs skipped as intended. All9 failed/preflight outcomes remain in the delivery ledger, including the earlier overall-green run whose consumers never executed.

PROJECT-D-50 was explicitly approved: independent exact-SHA GSD review plus protected green checks satisfy solo-maintainer delivery; no second account or human UAT is required. Configured first-time-fork approval/read-only/no-secret safeguards remain; the first live fork event is deferred/unverified. The old v0.2.0 target has a different workflow tree; it was not published, and no Workflows:write permission was added. The new fixed patch uses the current workflow tree. Installation-token one-hour lifetime is an API contract, not a measured result.

Shipping issue/PR triage found no open issues and one unrelated historical MVS candidate PR2 (`e806728...`), left unchanged. Current public documentation is being reconciled through protected docs PR14, with CR-01 narrowing Windows packaging to the tested neutral local-drive profiles; UNC/custom network workspaces remain unsupported/unqualified. Only isolated public branches were pushed; later private local gameplay/audio and private refs are excluded. Do not repeat accepted gameplay/audio UAT, the retired staffing question, completed release repairs or historical hardware investigations. Physical human evidence is not needed for the remaining Phase03 machine-verifiable checks.


**Current unblock (2026-10-25):** [Draft PR #5](https://github.com/szTheory/glueyneo/pull/5) is a clean public-main SDK repair at `7746619fa4b794e84414b6bbf5474a438f934d0b`, with independent review and all six matrix lanes/public-content/required aggregate passing. Its full public-history scan passes. The technical merge-readiness receipt passes; the proposed replacement of separate-account/live-fork prerequisites remains pending user approval. No merge, release or protection change occurred. See [unblock evidence and pending policy](03-UNBLOCK-2026-10-25.md); earlier [local repair observations](03-EXECUTION-2026-10-25.md) and dated receipts below remain historical.

**Status: exact hosted SDK CI passed; Plan 03-05 Task 2 incomplete.**
These observations qualify the named diagnostic SDK configurations at source
`2c7926383222cee174ede5ddde06374b43002191`. They do not qualify a release, a platform range,
original-silicon behavior or general game compatibility.

## Observed repository controls

The owner authorized creation of the public
[szTheory/glueyneo repository](https://github.com/szTheory/glueyneo) with GitHub CLI.
Setup triage found zero open issues and zero PRs before
[draft PR #1](https://github.com/szTheory/glueyneo/pull/1) was opened. Its base is
sanitized Phase 02 commit `4b2120d57f486ef7561409ff80db109b7494ae5d`.
No merge, tag or release was published.

GitHub API observations on 2026-10-06 establish configuration, not exercised
merge enforcement: `main` requires strict `ci-policy` from GitHub Actions
App ID 15368, one approval, stale-review dismissal, last-push approval,
conversation resolution and linear history; administrators are included;
force push and deletion are disabled. Native auto-merge is enabled, squash is
the only allowed merge method and merged branches are deleted. PR #1 remains
draft with review required. The separate exact-head GSD review remains a
required local merge-readiness condition; a green CI run is insufficient.

Actions default to read permissions and cannot approve PRs. First-time
contributors require workflow approval, but no first-time fork event has been
exercised. Repository secret scanning and push protection are enabled;
non-provider patterns and validity checks are disabled. No live credential
canary has been tested.

On 2026-10-07 the owner reported that release App ID `5217741` is installed
for `szTheory/glueyneo`, and that the repository Actions secret
`RELEASE_APP_PRIVATE_KEY` and variable `RELEASE_APP_ID` are configured. A
read-only GitHub CLI/API check on 2026-10-07 confirmed the secret name exists
and the variable value equals `5217741`; the secret value was never requested
or read. The App installation and its current permission grant were not
directly inspected. Requested permissions, effective token scope, expiration,
revocation, and release-please events remain unqualified. No credential values
are retained. See
[03-RELEASE-APP-SETUP.md](03-RELEASE-APP-SETUP.md).

Read-only repository checks on 2026-10-07 confirmed `main` requires strict
`ci-policy` from Actions App ID 15368, one approving review, dismissal of stale
reviews, approval after the last push, and administrator enforcement; force
pushes and branch deletion are disabled. Actions default workflow permission
is `read`, and workflows cannot approve pull requests. The rulesets endpoint
returned no rulesets; the observed enforcement is classic branch protection.
PR #1 remains draft at head `2c1b40bc27980da6d3d29fd3ef42436ce8e6b8e1`, has
no reviews, and requires review. No open issues were present.

## PR state at read-only observation (2026-10-07)

Immediately after the refreshed verification and handoff were pushed, and
before this receipt correction, read-only GitHub PR metadata reported PR #1
open and draft against `main`, at head
`d5456d519e80a1270bb40d353fa190049ada8616`; it was not merged, had no
submitted reviews, and had no reviewers requested. The repository was public,
auto-merge was enabled, and squash was the only allowed merge method. These
are configuration and PR-state observations, not evidence that protection
allowed a merge.

The local exact-SHA policy regression had passed at `d5456d5` before this
checkpoint addition. The selected revision public-content scan passed on the
local worktree based on that head with this checkpoint present, with no
findings (99 source files, 1,184 history objects available in the checkout,
and 21 rights-inventory items). The scan is detector-negative-only and
inspected no release archives or logs.
No hosted Actions receipt or independent GSD review for `d5456d5` was recorded
at this observation. The previously recorded hosted runs and committed review
bind to earlier SHAs and do not qualify that head. Do not infer current-head
hosted results from the local checks or from historical CI receipts.

## Exact hosted CI evidence

[CI run 37525280735](https://github.com/szTheory/glueyneo/actions/runs/37525280735) passed all six matrix lanes, public-content and the
always-started `ci-policy` aggregate at the exact source above. The independent
GSD review at that source has no open findings; see the dated final section in
[03-REVIEW.md](03-REVIEW.md). Any later PR head needs its own passing checks and
independent review. These dated receipts must not authorize a different SHA.

The later [CI run 37618668537](https://github.com/szTheory/glueyneo/actions/runs/37618668537)
also passed at exact PR head `2c1b40bc27980da6d3d29fd3ef42436ce8e6b8e1` on
2026-10-07. GitHub reports successful `classify`, all six matrix lanes,
`public-content`, and `ci-policy` jobs. Run creation to final update took 108
seconds; the nine job durations sum to 163 seconds (2.72 job-wall minutes).
This establishes the run result at that SHA only. The detailed compiler,
assertion and artifact-digest table below remains bound to run 37525280735 and
its source SHA; no release or published download is qualified by either CI run.

[03-CI-HOSTED-RECEIPT.json](03-CI-HOSTED-RECEIPT.json) retains per-job IDs/times,
compiler/SDK/image/build identities, fixture and binary digests, downloaded
artifact hashes, aggregate result, protection settings and failed attempts.
All primary runtime lanes use Debug/NONE and test installed static/shared
Release consumers. Sanitizer and seeded-fuzz lanes retain their distinct
instrumentation and workload. All rows use Ninja 1.13.2.

| Lane | Exact image / architecture | Compiler / SDK or userspace | CMake / generator | Result / assertion executions | Cold build / verification seconds |
| --- | --- | --- | --- | --- | --- |
| linux-clang | `ubuntu24@20260927.320.1` / x86_64 | Clang 18.1.3 / GNU/Linux userspace glibc 2.39 | 3.31.6 / Ninja 1.13.2 | pass / 1,440 | 7.239 / 10.928 |
| linux-clang-fuzz | `ubuntu24@20260927.320.1` / x86_64 | Clang 18.1.3 / GNU/Linux userspace glibc 2.39 | 3.31.6 / Ninja 1.13.2 | pass / 576,173 | 9.882 / 13.882 |
| linux-clang-sanitizer | `ubuntu24@20260927.320.1` / x86_64 | Clang 18.1.3 / GNU/Linux userspace glibc 2.39 | 3.31.6 / Ninja 1.13.2 | pass / 577,107 | 27.010 / 33.479 |
| linux-gcc | `ubuntu24@20260927.320.1` / x86_64 | GNU 13.3.0 / GNU/Linux userspace glibc 2.39 | 3.31.6 / Ninja 1.13.2 | pass / 1,440 | 1.730 / 4.254 |
| macos-appleclang | `macos15@20260907.0337.1` / arm64 | AppleClang 17.0.0.17000013 / macOS SDK 15.5 | 4.4.3 / Ninja 1.13.2 | pass / 1,440 | 5.193 / 10.722 |
| windows-msvc | `win25-vs2026@20260925.250.1` / AMD64 | MSVC 19.51.36260.0 / Windows SDK 10.0.26100.0 | 4.4.3 / Ninja 1.13.2 | pass / 1,440 | 11.297 / 22.813 |

The six lanes contain **1,159,040 SDK assertion executions**.
The aggregate records seven job/lane entries and 1,159,503 total
checks, including 463 public-content input-file checks; those file checks are
not additional native behavioral assertions. Successful assertions from earlier
failed attempts are not folded into this passing receipt.

Verifier timing sums to 1.601 execution minutes, with a
33.479-second slowest lane and a maximum
27.010-second cold build. The schema's
`critical_path_seconds` is the slowest verifier execution, not the end-to-end
workflow critical path. GitHub timestamps separately show
112 seconds from run creation to final update and
3.083 summed job wall minutes including setup. Queueing,
`max-parallel: 2`, image preparation and aggregate jobs explain the distinction.
These measurements exclude billing rounding and OS cost multipliers and are
not performance budgets or gameplay claims.

## Preserved failed attempts

Each correction used a new source revision; no failed result was converted into
pass or retried away. Initial sanitizer diagnostics did not expose the
underlying first Linux TSan failure; its cause remains unknown. Later exact
instrumented runs pass, without retroactively diagnosing that failure.

| Run | Source | Outcome | Observed failure / uncertainty |
| --- | --- | --- | --- |
| [37518485800](https://github.com/szTheory/glueyneo/actions/runs/37518485800) | `0712ed83b5e0` | failed | Initial hosted failures: GCC C17 array qualifiers; Linux loader identity; MSVC test allocation alignment; sanitizer failure reporting; scanner CLI and aggregate preparation. |
| [37519741337](https://github.com/szTheory/glueyneo/actions/runs/37519741337) | `c262fb92f392` | failed | Platform failures retained; underlying early Linux TSan failure cause remains unknown because initial diagnostics omitted it. |
| [37520769390](https://github.com/szTheory/glueyneo/actions/runs/37520769390) | `4fb54e4b28ca` | failed | MSVC C4457 shadowed index; other five lanes passed. |
| [37521435284](https://github.com/szTheory/glueyneo/actions/runs/37521435284) | `666433537e7b` | failed | Windows runtime/runner artifact suffix lookup omitted .lib/.exe. |
| [37521728540](https://github.com/szTheory/glueyneo/actions/runs/37521728540) | `98a250ee979c` | failed | Windows CRLF checkout changed canonical fixture manifest bytes. |
| [37524266388](https://github.com/szTheory/glueyneo/actions/runs/37524266388) | `a91e98efe1f5` | failed | MSVC diagnostic revision was unknown and rejected by exact-SHA evidence. |
| [37524853015](https://github.com/szTheory/glueyneo/actions/runs/37524853015) | `1c1265a79f2a` | failed | DUMPBIN /? help returned 1100; shared consumer failed, static consumer passed. |

## Publication and rights boundary

Before the first source push, isolated publication history passed the bounded
scan and complementary literal-home check: 351 tracked files and 1,106 unique
historical blobs. See [03-PUBLICATION-AUDIT.json](03-PUBLICATION-AUDIT.json) and
[03-PUBLICATION-COMMIT-MAP.txt](03-PUBLICATION-COMMIT-MAP.txt). The original
private local refs are retained and must never be pushed. Historical receipts
keep original identities; the map links them to sanitized public commits.

The full-depth public-content job inspected all public reachable refs. A
separate shallow-checkout scan inspected the selected source SHA and six
captured matrix receipts. The first complete aggregate retained the older
generic `history_mode` label; subsequent scanner reports name the selected
revision and explicitly limit scope to objects available in that checkout.
The scanner covers only configured patterns,
inputs and limits. Exact benign historical dispositions remain visible.
Item-level redistribution evidence in
[docs/rights-inventory.md](../../../docs/rights-inventory.md) is separate;
no commercial ROM/BIOS or private corpus is admitted. Released archives and
published downloads remain unobserved.

## Pending evidence and resume condition

| Claim | Required actual evidence | External actor |
| --- | --- | --- |
| Release App authority | Owner-reported installation; read-only repository API confirms secret name and App ID variable match, but installation scope/permissions, key validity, token expiry/revocation and Release Please/downstream job events remain unobserved | App owner and repository administrator |
| First-time fork boundary | A first-time fork PR, workflow approval event, effective read-only token and no-secret execution at exact head | Independent contributor; repository administrator approves run |
| Protected merge | Independent GitHub approval after final push, exact-head GSD review and passing aggregate, observed protected merge commit | Reviewer other than author/latest pusher; qualifying maintainer |
| Complete SDK release | Tested tag/commit, staged inventory/digests, no-new-release retry, downloaded platform consumers/source rebuild, publication and verified published downloads | Repository administrator after scoped App setup |

Local policy/recovery fixtures remain valid evidence for rejection behavior;
they do not establish the pending hosted outcomes. BUILD-03/04 and
DEL-01–05 remain pending in phase traceability until their complete acceptance
and phase verification have been satisfied.

## CHECKPOINT REACHED

**Type:** human-verify

**Gate:** blocking-human

**Plan:** 03-05

**Progress:** Task 1 complete; Task 2 stopped at its hosted-evidence gate after owner-reported App setup.

At the time this checkpoint was recorded, Plan 03-05 Task 2's App setup was
owner-reported and the hosted token/event checks and external actors were
unavailable. Plans 03-01–04 were complete; Plan 03-05 was halted with its
remaining evidence explicit. The phase verification gate is now being resumed
with the later read-only repository observations and validation audit above;
Phase 03 remains incomplete until the required external evidence is addressed
and the verifier passes.

## Approved policy and protected merge — 2026-10-25

The user explicitly approved PROJECT-D-50. Independent exact-SHA GSD review
satisfies the review prerequisite; the live first-time fork trial remains
deferred/unverified. No protection or fork-approval setting was changed.

PR #5 merged through native auto-merge after the ready-for-review CI run
`40204880137` passed at exact reviewed head
`7746619fa4b794e84414b6bbf5474a438f934d0b`. The protected main merge is
`d1faa99827f4b707fc31358a7f3a4e3c57989dd2`. This establishes a protected merge
with independent GSD review under the approved policy, not a live fork event.

[Release run 40205154762](https://github.com/szTheory/glueyneo/actions/runs/40205154762)
passed release-control job `121204394959` at that main SHA. Its actual effective
App-token scope check passed with exactly this repository. Downloaded authority
artifact `12603516878` has ZIP SHA-256
`6cbcefa02673c1131a37ea6fb3cb8be487bc583108c42b422b9380538af5edd5`; its
checked canonical observation is [03-APP-SCOPE-MAIN-2026-10-25.json](03-APP-SCOPE-MAIN-2026-10-25.json).
The completed job log contains `Token revoked`. The one-hour maximum remains a
documented API contract, not a measured expiry; installation-wide grant was
not inspected. No credential value was captured. The App updated PR #4 to
`1e2c6695981093597be9f8efc0d663b974a444fe`.

At version 0.1.0 this ordinary main push found no draft and correctly skipped
build/stage/download/publication. No release is qualified yet. A small trusted
manual staging-only dispatch control is being prepared so the actual draft
can be verified once without publication and then recovered/published by a
no-new-release retry at the same versioned commit.

### 2026-10-25 — version merge and first staging failure

Protected PRs #6/#7 merged the staging-only control and compiler-lane repair;
release PR #4's final head `2c7df6b20ea678526c6513c214a6b3b9ff9fd54e`
received independent review and green CI run `40207499748`, then merged as
`be43c51350ba40a91d65c577c6c12bf477f340c1`. Main CI `40207933389` passed.
Only the Release workflow was briefly held during that merge, then restored
and confirmed active; required CI remained enabled.

The staging-only dispatch `40207970322` (`publish=false`) created draft
`423492876`, tag `v0.2.0`, bound to that exact source. Release-control job
`121212905108` then failed: GitHub's by-tag release lookup returned 404, even
though authenticated listing and by-ID lookups found the draft. Snapshot
artifact `12605051033` has ZIP SHA-256
`b8a46a212cdab6969172e68e258663c18c8ee333690f5acafbf4d5f29dd51b63`.
No release assets were uploaded and nothing was published. App token revocation
was observed after the failure. This result is retained, not converted to a
successful release observation.

Repair decision: use bounded authenticated release-list fallback for draft
lookup, and distinguish the trusted workflow revision from the immutable
release source during recovery. Require the source tag to resolve to a full
ancestor commit with the same committed root version; newly created releases
still require workflow/source SHA equality. Build and consumer jobs use the
original tag commit; control/staging/publication helpers use reviewed protected
workflow code. This permits repairing release automation without moving tags
or changing existing assets. A fresh patch version was considered, but would
leave recovery across workflow repairs unqualified. Exact asset inventory,
digests, scope checks and downloaded-consumer publication gates remain required.
The release and Phase03 remain incomplete until those observations pass.

### 2026-10-25 — recovery works; Windows packaging failure retained

Repair PR8 head `96af7607b3862de5585fc4c088660a0f4e40d2d8` passed independent
review and CI `40209011638`, then protected merge produced workflow commit
`5c92964deb3c013908c583193dc175388df69fbf`. The native auto-merge request returned
GitHub's clean-status response; immediate protected expected-head squash merge
succeeded. No protection was bypassed. Release workflow was restored active.

Staging-only retry `40209299835` found existing draft423492876 and selected its
original source `be43c51350ba40a91d65c577c6c12bf477f340c1`. Release Please found
v0.2.0 without creating a new release (and opened follow-on release PR9, left
unmerged). Same-workflow downstream Linux/macOS builds passed. Windows matrix
passed43cases/1440assertions under MSVC/Ninja, but subsequent default Visual
Studio archive packaging failed with `generated build does not provide compiler
identity` in job121217002687. No assets were uploaded; downstream staging,
downloaded checks and publication skipped. The failure remains evidence.

The defect is a FILEPATH-only compiler-cache parser; generated CMake compiler
metadata is the intended source for a generator-independent repair. Selecting
Ninja through an environment variable was considered and rejected because the
packager deliberately removes CMAKE_GENERATOR. The reviewed packaging helper
will come from the trusted workflow revision in a sparse checkout, while its
full `--commit`/`--repo` still archive and build the original tagged source.
Add the actual Windows archive/offline/relocation test to its existing CI job
to catch this seam before the next release event.

PR10 first head `d10590c07091906cfc44aaa01f268031d8a55ff0` introduced the
compiler parser repair, trusted sparse packager checkout and Windows CI seam
check. Run40210182544 retained a Windows failure: the archive build exited0,
but the test merged warning stderr with JSONstdout and raised JSONDecodeError.
The two-line harness repair separates stdout/stderr and includes both on a
failed child process. Full release-consumer suite passes7/7 locally. Final
head `6f16b48fb2bca9a2528c19fcac94c4b7a9527010` received clean independent
rereview; exact-head CI40210653677 is running. No failed run is discarded.

### 2026-10-25 — Windows workspace defect resolved, actual staging resumed

Ninja-only head083f332d4632daf65042c604d67e651df4fc3219 still failed the same
static-library privacy check (CI40211405017/job121223350337). GSD debug retained
that counterexample and identified the profile-based compilation workspace.
Final candidate cf45f6306800e561739122d21c903f16892a7b38 selects explicit
workspace, then RUNNER_TEMP, then system temp, rejecting known Windows profile
roots before compilation. The complete archive scanner remains unchanged.
Independent review's extended-path guard finding was repaired and rereviewed.
CI40212662345 passed at that exact head: Windows archive/scan/relocated consumer
job121227077590 passed11/11; aggregate121227607894 passed7evidence lanes and
1,159,839 checks (matrix assertions plus content input checks), zero issues.
See `.planning/debug/resolved/windows-sdk-profile-path.md` for retained debug
evidence and limits; no raw bad archive/private path was published.

Protected PR10 merged as4caa4b55067c8cd9d90061dd61951c8983078643. Release workflow
was briefly held then restored active; staging-only dispatch40213095675 now
uses this trusted helper and original v0.2.0 sourcebe43c51350ba40a91d65c577c6c12bf477f340c1.
Release-control passed and platform builds started. Final staged/downloaded
bytes and publication remain pending; neither source tag nor existing assets
were changed.

### 2026-10-25 — actual draft snapshot/CLI seam

Run40213095675 passed all3 platform SDK builds. Staging job121229027364 then
failed before upload: `query-api` saves the canonical found/release wrapper,
but `validate-draft` passed that wrapper directly to the inner-object validator.
Expected manifest artifact12606601231 ZIP SHA256 is
`d0c9b3de65c4e75b0546f5685b5a3c749a0ecfe530246fca492b3e955ce40404`.
The stage App scope passed and revocation was observed. No assets or publication.
PR11 candidate57f233b3123619bca12acd61a5029b0335ce979d unwraps only a canonical
found snapshot and rejects malformed/absent state. Actual subprocess CLI tests
first reproduced2failures; release-recovery now passes28controls. Protection,
identity and exact-byte requirements remain unchanged; fresh review/CI pending.

Publication direction: retain the original v0.2.0 tag/draft and failed runs as
qualification history; use the fixed patch release from current reviewed main
for first publication. GitHub's current [Update a release contract](https://docs.github.com/en/rest/releases/releases#update-a-release)
requires Workflows write when the existing target differs in workflow files
from the default branch. The requested App token has Contents write, so the
old target should not be used to infer publication authority after workflow
repairs. A new patch target with the current workflow avoids requesting a
broader account grant and includes the repaired maintainer tools in its source.
This is a documented API constraint, not an observed failed publish request;
actual publication and downloads still must pass.
