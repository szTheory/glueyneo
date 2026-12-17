# Unsigned SDK release process

The root `.release-please-manifest.json` is the release version source. CMake
reads the same file when configuring the package. The pinned Release Please
configuration creates a draft and forces the version tag to exist so its target
can be checked before any artifact is trusted. The manifest tip value is the
last released version (`0.2.3`); it is not the override. Force the next official
version with an empty commit whose body carries `Release-As: 0.4.0`. Do not add
the deprecated `release-as` config key and do not hand-edit the manifest to
`0.4.0`. Release Please writes `0.4.0` in its release PR; the release workflow
then requires the tag, source commit and manifest version to agree.

On each `main` push, the serialized release workflow runs Release Please and
queries GitHub for the manifest's tag even when the action reports no new
release. An absent release after an ordinary push is a no-op. An existing draft
is treated as a recovery candidate. A newly created release tag must resolve to
the exact commit that the workflow tests; recovery can use an older tagged
ancestor as described below. The version and tag must match the root manifest,
and every already uploaded asset must match the expected name, byte count, and
SHA-256. Matching partial uploads are retained and only missing assets are
uploaded. Extra, replaced, malformed, or published assets stop recovery without
deletion or replacement.

The workflow builds an offline source archive and complete static/shared SDK
archives on Linux x86_64 with GNU 13.3.0, macOS arm64 with AppleClang
17.0.0.17000013, and Windows x86_64 with MSVC 19.51.36260.0. It writes
`release-manifest.json` with the exact source commit and final archive hashes.
The current schema-v2 inventory contains ten distributable files plus the
manifest: the source archive, three SDK archives, three player archives, and
one SHA-256 sidecar for each player archive. Schema-v1 inventories and receipts
remain readable for historical deliveries. Each player archive is assembled
from that platform's existing static Release install tree and includes the
Libretro core, matching `.info` metadata, first-play guide, project license,
dependency notices, and a per-member digest manifest. No separate player build
lane is added. The trusted staging
job downloads those private draft assets with its scoped App token and verifies
all bytes against the expected manifest without extracting or executing them.
It relays the raw downloaded files as an immutable workflow artifact. Three
independent read-only hosted jobs receive and verify those same bytes, then
rebuild the downloaded source archive with
FetchContent disconnected, and run the installed diagnostic consumer against
that platform's downloaded SDK archive. The Linux job also scans the delivered
source tree, the release commit's metadata, the downloaded archives and the
rights inventory; historical blob bodies are out of scope, as in the
pre-release gate. A separate final job
rechecks the complete draft and publishes it only after all three downloaded
consumer jobs pass. No signing or notarization is performed.

The pre-release public-content gate scans the delivered release source
tree/archive and the commit metadata (subjects, authors and changed paths) of
commits new to `main` (`<base>..HEAD`). Historical blob bodies in already-public
commits are out of scope for this pre-release scan: the gate protects the
content the release actually delivers, and the repository's public history is
already public. The existing rights/history allowlist continues to cover known
historical rows. The 512 MiB total bound is unchanged for the scanned set.

The workflow uses a short-lived, repository-scoped GitHub App token only in
trusted release-control, staging, and final publication jobs. Configure the
repository App installation with contents write, pull request write, and issue
write for Release Please; the staging and publication jobs request contents
write only. Configure the nonsecret App ID as the `RELEASE_APP_ID` Actions
variable and store only the private key as the `RELEASE_APP_PRIVATE_KEY`
Actions secret. Build and downloaded-consumer jobs do not receive that secret
or write permissions. Release Please's own action
output does not authorize publication; the API tag target, draft state, exact
asset inventory, downloaded bytes, rebuild, consumers, and content gate are
independent required checks.

The existing Linux Clang CI job also builds an extracted source archive and
relocates its static/shared SDK consumers at a synthetic `9.8.7` release
version. The example carries the root manifest and keeps exact package-version
matching, so a version bump does not rely on rewriting consumer source. The
source archive includes the pinned runtime dependencies; installed SDKs retain
their applicable dependency notices. The current package builder stages the
complete public continuation and persistence examples, their original guest
recipes and host helper, the CMake consumer source, and the guides linked by
those examples. The per-platform bundle keeps these source files under
`consumer-example/source`, with separate static and shared installs beneath
the same bundle. Its `artifact-manifest.json` hashes every shipped file.

Run `docs/sdk-examples.md` from the extracted source archive root to build and
execute both static and shared example routes. The repository verification
command `python3 tools/verify_sdk.py --suite release-consumer` and the focused
guide regression `python3 tests/consumers/test_example_docs.py --mode commands`
are development tools; they require the extracted source archive or a full
checkout. The installed SDK bundle contains only the example sources, required
recipes/helpers, CMake consumer project, linked guides and notices. It does not
claim that the broad repository test tree is an offline consumer suite. These
local archive checks are not evidence of a new hosted or public release. The
07-06 source archive rights-path failure was reconciled in 07-07; the current
inventory now also includes this plan's delivery-contract test source. A
schema-v2 staged and anonymously downloaded platform consumer must verify the
player archive against the manifest, relocate the extracted bundle, and load
the real core to check Libretro system-info. Its producer record binds the
player archive and core digests to the source archive, commit, version, and
platform. Missing or extra assets, altered sidecars, wrong-platform bundles,
stale identity, or missing player consumer evidence fail closed. A prepared
manifest or staged draft does not establish publication. The public source,
build, and consumer checks do not qualify the private game/BIOS combination.
Separate local qualification covers the selected MSX opening ZIP route,
including movement, firing/release, scrolling/composition and representative
sound in pinned macOS arm64 RetroArch. The current-source Last Blade 2 route,
audio, fresh-process restore and both SRAM policies pass the bounded local
macOS arm64 qualification with privately retained receipts. The official v0.4.0
release delivers the schema-v2 player archives, their SHA-256 sidecars and
`release-manifest.json` through the same staging and downloaded-consumer gates.
Private media acceptance and general game compatibility remain pending. The
published v0.2.1 package remains diagnostic-only. See the aggregate hosted CI
measurements in [the testing guide](testing.md#current-platform-and-cost-evidence).

For a failed staging or verification run, rerun that workflow run or dispatch
the workflow with the existing tag. Recovery still reads the root manifest and
requires its tag and version to match. The workflow does not depend on an event
triggered by the App token. It serializes by workflow ref and does not cancel an
in-progress release. Every publish attempt creates a fresh short-lived App token
and revalidates the draft after the consumer jobs finish. Matrix verification
keeps full command output only in the runner's private build logs. On failure it
prints and uploads a bounded diagnostic after path, identity, and credential
redaction plus a detector-negative check; the uploaded receipt records the
failed stage and exact source revision without adding successful counts.

## Draft lookup on recovery

The direct `Get a release by tag` lookup is retained for published releases. If
it returns 404, recovery makes read-only `List releases` requests and selects
only a case-sensitive exact `tag_name` match. GitHub documents that the list
includes draft releases only for accounts with push access. This fallback reads at
most five pages of 100 releases, uses a 10-second timeout per page request, and
rejects a response body larger than 8 MiB. Malformed entries, duplicate exact
tags, an unavailable list endpoint, or a full five-page result fail closed;
they are never treated as an absent release. The API lookup itself performs no
mutations. See GitHub's [Get a release by tag name](https://docs.github.com/en/rest/releases/releases?apiVersion=2022-11-28#get-a-release-by-tag-name)
and [List releases](https://docs.github.com/en/rest/releases/releases?apiVersion=2022-11-28#list-releases)
documentation.

On recovery, the tag must identify a full commit that is an ancestor of the
trusted workflow revision, and that tagged source's committed root manifest
must carry the expected version. Build and downloaded-consumer jobs check out
that tagged source; the trusted control, staging, and publication helpers run
from the workflow revision. A newly created release still requires the tag
commit to equal the tested workflow revision. Recovery does not retag commits. Packaging also uses the reviewed
workflow revision's helper through a separate sparse checkout; its `--repo`
and full `--commit` still select the immutable tagged source. This permits a
packager repair without substituting runtime or archive source. Windows CI
runs the archive, offline rebuild and relocated-consumer regression in its
existing MSVC job, alongside the installed SDK matrix. Compiler identity is
read from CMake's generated compiler metadata. Windows SDK packaging selects
Ninja explicitly inside the configured Visual Studio environment; MSVC remains
the compiler/librarian. The complete archive content scan and relocated
consumers qualify the output. The Visual Studio packaging attempt that exposed
a temporary profile path and the subsequent Ninja attempt that retained the
same finding remain failed results. Generator selection alone did not remove
the path.

Packaging now creates its extracted source, static/shared build trees and
install trees inside one automatically cleaned temporary child. Its parent is
the existing absolute `--workspace-dir` when supplied, otherwise `RUNNER_TEMP`
when nonempty, otherwise the system temporary directory. Windows packaging
rejects resolved drive paths beneath the known `Users` and
`Documents and Settings` profile roots (including extended drive paths) before
compilation: compiler or librarian metadata can retain source/build paths even
in Release libraries.
Use the CI runner's neutral local-drive temporary parent or provide an existing
neutral local-drive directory with `--workspace-dir` for a local Windows build.
Relative parents are rejected to avoid selecting different workspaces from
different invocation directories. Output archives still use `--output-dir`;
workspace cleanup never removes that parent directory. No finished binary is
rewritten and the complete archive content scan remains required. The published
v0.2.1 archives used the hosted runners' neutral `RUNNER_TEMP`; the Windows
workspace was on a local drive. The Windows archive passed the content scan and
relocated consumer in [release run
40222108594](https://github.com/szTheory/glueyneo/actions/runs/40222108594),
bound to source revision `fdc241e`. No artifact leak was observed in that run.
UNC and custom/network-profile workspaces remain unsupported and unqualified:
the current guard and archive scanner do not cover every such layout, and a
clean scan does not qualify an unrecognized workspace. Separate path coverage
and artifact validation are required before claiming those workspace profiles.

## Historical interim player prerelease (superseded by the official v0.4.0 release)

An interim player prerelease published the exact player artifact for an
in-progress milestone without using the official `main`-based release flow. The
official v0.4.0 release supersedes this interim path; the runbook below is kept
as historical provenance.
`.github/workflows/release.yml` remains the official release flow and is not
changed by this interim path. The prerelease is disposable and clearly labeled;
it is not a stable release. Autonomous publication is authorized by the
workstream context decision D-01 and the project rule that automated releases
are authorized within the selected step, so this runbook adds no separate human
checkpoint.

The last interim version was `0.4.1`, published as `v0.4.1-player.1` with
macOS arm64 assets only. The historical steps were:

1. Commit the player documentation changes (`docs/install-macos.md`,
   `docs/releasing.md`, `README.md`, `docs/first-play.md`) in the main
   repository **before** creating the release tree. `copy_release_fixture`
   copies only `git ls-files` entries, so uncommitted docs are absent from the
   release source.
2. Create a fresh public release tree from the tracked
   `release_manifest.SOURCE_PATHS`. Reuse
   `tests/consumers/test_release_consumer.py::copy_release_fixture` or
   `git archive`; do not copy private planning, evidence or capture paths.
3. Set `.release-please-manifest.json` in the release tree to the single value
   `0.4.1`.
4. Copy `docs/install-macos.md` to the release-tree root as `INSTALL.md`.
5. Commit one public root commit in the release tree.
6. Run the Phase 04 documentation gate against the release-tree bytes with the
   main repository history as its binding. `tools/verify_playable.py` resolves
   its source root from its own location, has no source-root argument, and reads
   the `.planning` review anchors, so it cannot run inside the release tree.
   `release_manifest.SOURCE_PATHS` also omits `tools/verify_playable.py` and its
   `tools/private_paths.py` dependency, and the release tree is a separate root
   commit that cannot resolve the main-branch history allowlist base or the
   Phase 04 review anchors. Overlay the release-tree bytes into a clean
   main-history worktree and run the gate there, then restore the worktree:

   ```sh
   # <release-source-commit> is the main-repository commit the release tree was
   # built from; its rights rows cite that history.
   git worktree add --detach <gate-worktree> <release-source-commit>
   cp -R <release-repo>/docs/. <gate-worktree>/docs/
   cp <release-repo>/README.md <gate-worktree>/README.md
   cp <release-repo>/tests/fixture/rights-manifest.json \
      <gate-worktree>/tests/fixture/rights-manifest.json
   (cd <gate-worktree> && python3 tools/verify_playable.py --check-docs)
   # Restore the worktree and remove it; the main checkout is untouched.
   git -C <gate-worktree> restore .
   git worktree remove --force <gate-worktree>
   ```

   The gate binds the overlaid manifest and inventory to the worktree's checked
   head, so check out the exact main commit the release tree was built from; a
   later main commit with different rights rows fails that binding. Rebind only
   the rights rows that the gate reports to the release commit; do not widen the
   rebinding to unrelated rows.
7. Commit that rebinding and use the resulting final commit as
   `<release-commit>`. The release tree must be clean before the build.
8. Build on a macOS arm64 host:

   ```sh
   python3 tools/release_manifest.py build \
     --repo <release-repo> --commit <release-commit> \
     --output-dir <out> --workspace-dir <neutral-temp>
   ```

9. Verify the player archive with
   `tests/consumers/check_package.py::verify_player_bundle` against the exact
   source commit, version, platform and source-archive digest.
10. Write `SHA256SUMS` over the raw `.dylib`, `.info`, the player, source and
    SDK archives, and `INSTALL.md`. It does not cover the `.sha256` sidecar or
    itself.
11. Push the release commit and tag, then create a staged draft:

    ```sh
    gh release create --draft --prerelease \
      --title "Glueyneo player prerelease 0.4.1 (macOS arm64)" \
      --notes-file <notes> v0.4.1-player.1 <assets...>
    ```

12. Upload every asset plus `SHA256SUMS`, verify every uploaded asset digest
    and the `SHA256SUMS` contents, then publish the prerelease:

    ```sh
    gh release edit --draft=false v0.4.1-player.1
    ```

The historical `v0.4.1-player.1` source archive was built from the wave-1
release commit and therefore excludes `docs/libfuturo-handoff.md`, which is
added in wave 3. The official v0.3 release source archive, built from `main`
after Phase 10 merges, includes it because `docs` is in
`release_manifest.SOURCE_PATHS`. Do not claim the prerelease source archive
contains the handoff.

The interim release carried macOS arm64 assets only. The Linux x86_64 identity
check used the existing published `v0.4.0-player.1` assets and published no new
Linux artifacts. The official v0.4.0 release uses the schema-v2 three-platform
player inventory above.

## Current qualification boundary

The local recovery fixtures cover exact and partial drafts, retry lookup when
Release Please reports no new output, wrong tag targets, version disagreement,
published state, duplicate/extra/missing/replaced assets, unordered responses,
and downloaded-byte tampering. Local consumer tests also rebuild a source
archive offline and relocate installed packages. These checks qualify the
local release logic only. The official v0.4.0 release is prepared from the
merged milestone head with the root manifest at `0.2.3` and a `Release-As:
0.4.0` override commit; the tag, source commit and manifest version must agree
before publication. The v0.2.1 delivery below remains historical evidence. The
v0.2.1 delivery is qualified at source revision
`fdc241e0f554d61c7a270cad141fd51c2aa2b334`: [main CI run
40222108429](https://github.com/szTheory/glueyneo/actions/runs/40222108429)
passed, and [release run
40222108594](https://github.com/szTheory/glueyneo/actions/runs/40222108594)
published [v0.2.1](https://github.com/szTheory/glueyneo/releases/tag/v0.2.1)
after all three downloaded platform consumers, the publisher, and release-policy
job passed. Exact observed job outcomes are preserved in the linked run records.
Recovery evidence also includes a one-of-five-asset partial-draft resume and two
native job reruns in [workflow run
40220803583](https://github.com/szTheory/glueyneo/actions/runs/40220803583),
across attempts 1–3. Those controlled recovery exercises passed; no actual
network interruption is claimed.
After publication, [no-new-release run
40222563029](https://github.com/szTheory/glueyneo/actions/runs/40222563029)
passed release control and policy with the other release jobs skipped and no
asset mutation.
The approved PROJECT-D-50 GSD review was bound to PR head
`fbce9f172d4ec8bd836086e427c22e376ed54857`. PR #9 then merged to main as
`fdc241e0f554d61c7a270cad141fd51c2aa2b334`; the main CI and release outcomes
above are separately bound to that merge commit. Under PROJECT-D-50, this review
satisfied the independent review prerequisite without a second GitHub account.
The first-time
fork approval and execution remain deferred and unverified. The held v0.2.0 tag
`be43c51350ba40a91d65c577c6c12bf477f340c1` remains unpublished. The one-hour
installation-token lifetime is an API contract, not a measured expiry; hosted
job logs observed the pinned token action's revocation. The effective job-token
scope was checked against this repository, but that check does not inspect the
App's installation-wide grant.
A clean scanner result
is detector evidence; the affirmative item-level records in
[`rights-inventory.md`](rights-inventory.md) remain the distribution-rights
authority, and any unresolved rights question blocks publication.

## Protected merge policy

Configure `main` as protected and require the `CI / ci-policy` aggregate with
strict up-to-date branches. The independent GSD code review is a separate
current-head gate: every proposed PR head needs a review bound to its full
commit SHA, and every finding must be fixed or have a written disposition
supported by evidence. Any head change invalidates both the review and checks
for merge readiness; rerun the review and require checks for the new SHA. Keep
security-review threat dispositions separate from code-review findings.

Use GitHub's native auto-merge after these controls are configured and observed.
Add a merge queue only if measured merge contention shows that strict branch
protection causes repeated integration failures. Triage relevant open issues and
PRs when repository authority is configured and again before shipping. Local
workflow tests establish parser and policy behavior only; they do not establish
protection, required-check, App, or event settings in GitHub.

The local policy receipt can be checked with:

```sh
python3 tools/workflow/ci_policy.py merge-readiness \
  --receipt merge-readiness.json --head-sha <full-pr-head-sha> \
  --output merge-readiness-result.json
```

The receipt uses `schema_version: 1`, `pr_head_sha`, `required_aggregate`, and
`independent_review`. The aggregate includes `sha`, `outcome`, `lane_count`,
and `assertion_count`; the review includes `sha`, `review_type` set to
`gsd-code-review`, `outcome`, and an explicit `findings` list. Each finding must
be `resolved` with resolution evidence, or `dispositioned` with both a
nonempty disposition and evidence reference. Both SHAs must equal the proposed
head, the aggregate and review must pass, and lane/assertion counts must be
positive. This local validator does not fetch GitHub receipts or grant merge
authority. The exact current-run and GSD review evidence for v0.2.1 is recorded
in the qualification boundary below.

## Effective release-token scope

Every trusted App-token job queries `GET /installation/repositories` and fails
unless exactly this repository is accessible. It records a small authority
receipt bound to source SHA, workflow run, job and installation ID, without
credential values or unexpected repository names. Redirects are refused before
forwarding authorization. The existing Linux Clang CI job exercises rejection
of broader/mismatched scope, malformed responses and missing job identities.

The receipt names the documented one-hour maximum installation-token lifetime
as an API contract, not a measured expiry. The pinned token action revokes its
token in its post-job step; actual revocation is checked in hosted job logs.
This effective job-token check does not inspect the App's installation-wide
grant. See the [installation-token API](https://docs.github.com/en/rest/apps/installations#list-repositories-accessible-to-the-app-installation)
and [pinned token action](https://github.com/actions/create-github-app-token/tree/bcd2ba49218906704ab6c1aa796996da409d3eb1).

## Staging-only recovery runs

A trusted manual dispatch defaults `publish` to false: it builds, stages and
checks the complete draft through all three downloaded consumers, then leaves
publication skipped. For an already staged current target, dispatch with
`reuse_build_run` pointing to its qualified build run and `publish=true`; all
verification gates run again before publication. A target whose workflow tree
differs from current main may require a broader GitHub App grant to publish;
prefer a fixed patch target with the current workflow tree instead of silently
expanding authority. Normal `main` push behavior remains automated. The input
cannot skip artifact identity, rights, scope or consumer checks.

Under user-approved PROJECT-D-50 (2026-10-25), independent GSD review of the
exact commit satisfies the review prerequisite without a second GitHub account.
Strict protected current-head checks and all trust/artifact gates remain
required. The live first-time fork approval/run stays unverified and deferred
until a contributor exists; the read-only/no-secret workflow and GitHub
first-time-contributor approval setting remain in place.

## Rerun staged verification without rebuilding archives

For an interrupted staging or downloaded-consumer job, rerun that job (or failed
jobs and dependents) within the original workflow run. Keep its successful build
jobs and their immutable archive artifacts; the current retention is three days.
A full new dispatch rebuilds archives and is not a promise of byte reproducibility
across host images or temporary build identities. Existing-asset digest mismatches
continue to reject replacement.

Authority and stage-manifest artifacts use attempt-specific names. Consumers and
publication download the manifest name emitted by the successful staging job,
which also supports rerunning a later consumer while staging remains completed.
A complete draft has no uploads to repeat. No-new-release control is qualified
with a fresh held dispatch; native job reruns exercise artifact reuse separately.

## Recover a held draft after a workflow repair

A fresh dispatch can pass `reuse_build_run` to retain already staged SDK bytes.
The read-only control validates that the initial-attempt origin is this repo's
completed main release workflow, with successful control, all three builds and
staging. Overall consumer failure is allowed because new consumers must run.
It rejects PR/fork origins, wrong workflow/version, nonancestor revisions,
changed packaging-helper bytes, duplicate or missing artifacts, expired
artifacts and malformed metadata. API reads are bounded; no artifact content
or token values are included in the metadata result. This is an immutable
origin contract, not a limit on development or verification runs.

Staging retrieves the three archive artifacts and the original trusted manifest
using a read-only Actions token. Its newly assembled source/tag/version/digest
manifest must match the original bytes exactly before any release asset write.
The scoped stage App token handles private-draft visibility, then the raw
hash-verified download goes to read-only consumer jobs. Downloaded SDK code
never receives the App private key or a write token. Both current manifest and
download artifact names come from the successful stage job and are unique per
attempt; later reruns can retain prior successful outputs.

The current origin adapter supports initial attempts with at most 100 jobs and
100 artifacts per metadata response, and the artifact retention is three days.
Missing/expired or unsupported origins fail closed; they do not authorize asset
replacement or a tag change. Native job reruns and fresh recovery dispatches
remain separate observed scenarios.

## Release path status

The always-started `release-policy` job checks the intended path, including a
qualified reused-build skip, successful staging and consumer jobs, and expected
publication or held publication. An active draft cannot pass solely because its
consumer matrix was skipped. A legitimate no-new-release path is reported as a
no-op without claiming a newly tested artifact source. Consumer and publication
jobs use `!cancelled()` with explicit dependency-result gates so cancellation
is honored and a deliberately skipped build matrix
does not suppress verification of reused archives.

## Source-bound producer evidence and final public downloads

Release control records both the workflow commit and the selected versioned
source commit. A newly created version must identify the exact workflow commit;
the manifest, build archives, staged consumers and published consumers all bind
to that immutable source SHA. Release Please remains the only version authority.

Each staged and post-publication platform job retains a producer record with
the exact manifest rows, observed downloaded asset digests, source and SDK
digests, compiler/CMake configuration, linkage, and exact workflow/job URLs.
Historical schema-v1 records retain their original 13 consumer cases. Current
schema-v2 records also require player-core system-info evidence tied to the
matching platform archive and source bytes. The evidence job queries only its own read-only
Actions job metadata after the consumer processes have exited. It never gives
that token or publisher credentials to downloaded examples. A second read-only
matrix anonymously downloads the actual public tag assets after publication,
revalidates them against the staged manifest, then rebuilds the source offline,
repeats the static/shared relocated examples, and loads each downloaded player
core on Linux x86_64, macOS arm64, and Windows x86_64. The always-run release policy requires this final matrix to
pass whenever publication is expected.

`tests/consumers/test_delivery_contract.py --mode verify --receipt PATH`
validates the durable delivery receipt against exact source, manifest, rights,
current-head check, run, job, and positive-case evidence. It verifies supplied
code-review and security-review report content and declared outcomes, but it
does not authenticate those reports' origin. Independent review must be
observed separately during the authorized delivery workflow. Local unit
controls alone do not establish a hosted release, an anonymous public
download, or any platform result.
