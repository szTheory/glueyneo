# Phase 15: Regression controls and official v0.4 release - Research

**Researched:** 2026-12-15
**Domain:** Release engineering (GitHub Actions + release-please) and fresh private RetroArch regression evidence
**Confidence:** MEDIUM-HIGH for the release workflow contract; MEDIUM for the release-please version override and the branch-merge outcome; LOW-MEDIUM for the hosted first-run behavior of the release workflow on this lineage.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Release vehicle
- **D-01:** Open a PR from `milestone/broad-mvs-compat` to `main`, run the full protected-branch CI at the current revision, merge, and let Release Please and the release workflow produce the official v0.4.0 draft. — **Reversibility:** one-way — the merge and the public release are outward-facing and cannot be undone without a new version; the release workflow is main-only by design.
- **D-02:** Publish the verified draft automatically after the staging job and all three downloaded-consumer jobs pass; unsigned, no notarization, schema-v2 inventory (source archive, three SDK archives, three player archives, three SHA-256 sidecars, release manifest). — **Reversibility:** one-way — a published release is public and permanent; the automated checks are the publication gate.

#### Regression controls
- **D-03:** Fresh full re-proof of the MSX and LB2 controls at HEAD: the foreground routes with RetroArch, plus state/continuation and per-instance isolation, with path-free private receipts under ignored `build/phase15/`. Foreground runs wait for a fresh user confirmation that the host is unlocked and available; the readiness record is freshness-bound. — **Reversibility:** reversible — controls are regenerable evidence.
- **D-04:** Preserve every failed or incomplete control run; do not relabel older receipts as current; do not relax a control threshold to get green.

#### Version and evidence
- **D-05:** The root `.release-please-manifest.json` is the release version source and currently records 0.1.0 while the milestone targets v0.4.0; release prep must make the official version 0.4.0 and prove the tag, manifest and delivered artifacts agree. — **Reversibility:** costly — a wrong version or tag reaches the public release and its consumers.
- **D-06:** Release evidence is path-free and private where it contains media or local paths; only tracked source, docs and path-free receipts enter Git. The release workflow's exact-asset inventory, downloaded-byte verification, source-archive rebuild and installed-SDK consumer runs are the acceptance evidence.

#### Decided autonomously
- [Release] Q: "Which release path?" → Selected by the user: "PR the milestone branch to main."
- [Controls] Q: "How deep?" → Selected by the user: "Fresh full re-proof with foreground routes."
- [Publication] Q: "Automatic or manual?" → Selected by the user: "Publish automatically after the checks."
- [Credentials] The release App ID variable and private key secret are configured; no new credential is requested.
- [Scope] No signing/notarization and no new platform lane; reuse the existing schema-v2 release workflow.

### Claude's Discretion
- The exact order of the control runs, the release-prep version change and the PR/CI timing are frozen at plan time. If a control fails, the plan fixes or defers it with evidence rather than weakening the control. If the release workflow exposes a manifest/version mismatch, the plan resolves it before the PR merge rather than bypassing the release checks.

### Deferred Ideas (OUT OF SCOPE)
- Signing and notarization — out of scope; unsigned release is the established contract.
- New platform lanes or a separate player build lane — not required.
- YM2610 C rewrite and libfuturo consumer implementation — backlog/separate scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| REG-01 | The accepted Metal Slug X and Last Blade 2 routes, state/continuation contracts and per-instance isolation remain valid regression controls. | The existing MSX/LB2 wrappers, fresh private manifests bound to HEAD-built cores, the host-readiness gate, the receipt validators and the native isolation CTests are documented in the regression-controls and validation sections. |
| DEL-09 | An official v0.4 release publishes exact delivered artifacts (macOS arm64 player/core/info plus the existing platform packages) from the tested source, with anonymous-download verification and the bounded public-fixture route re-run against the delivered bytes. | The release workflow's release-control/build/stage/three-downloaded-consumer/publish/three-anonymous-consumer/release-policy jobs, the schema-v2 inventory, the `Release-As: 0.4.0` version override and the recovery inputs are documented in the release-mechanics and validation sections. |
</phase_requirements>

## Summary

Phase 15 has two independent gates that must be planned as one frozen-source sequence. First, the accepted MSX and LB2 routes, state/continuation contracts and per-instance isolation must be re-proved at a frozen HEAD with fresh private manifests whose pinned core hashes match the HEAD-built binaries. Second, the official v0.4.0 release must be produced by the existing schema-v2 release workflow from a protected-branch PR to `main`, with anonymous-download verification and the delivered-byte consumer route.

The release mechanics are already implemented and contract-tested locally. The version is not. The root manifest records `0.1.0`, the last official release on `main` is `v0.2.3`, and the branch carries 404 `feat` commits, so release-please's default bump would not be `0.4.0`. The official version must be forced with a `Release-As: 0.4.0` commit footer (the config `release-as` key is deprecated and sticky), and the release must go through release-please's release PR before the workflow's draft/tag path is exercised.

The largest planning risk is branch topology. `origin/main` is not an ancestor of the milestone branch: the branch is 3366 commits ahead and 16 behind, and a merge of `origin/main` into the branch conflicts in 85 files (including `.github/workflows/release.yml`, `.release-please-manifest.json`, `CMakeLists.txt`, `src/instance.c` and `src/libretro/libretro_core.c`). The merge is resolvable by keeping the branch's newer code and schema-v2 release workflow, accepting main's `CHANGELOG.md`, and resolving the 322 main-only `.planning` files, but it must be done and verified before any control run. The branch has never run hosted CI; the PR is the first CI run on this lineage.

**Primary recommendation:** Treat the phase as two hard gates. Gate A: merge `origin/main`, resolve conflicts in favor of the branch's tested code/release workflow, add the `Release-As: 0.4.0` footer, refresh docs/rights/save identities, freeze HEAD, rebuild and pin the ordinary/observation cores, allocate fresh private manifests, then re-run the MSX route, LB2 route/audio/continuation/policies and the isolation CTests. Gate B: open the PR, get `ci-policy` green, merge, merge release-please's release PR, and let the release workflow stage, run its three downloaded consumers, publish, and run its three anonymous published consumers.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Version and tag authority | GitHub Actions `release-control` (release-please) | Repository `.release-please-manifest.json` + `release-please-config.json` | Release Please is the only version authority; manual tags are rejected by the identity step. |
| Archive build and identity manifest | GitHub Actions `build-release` matrix | `tools/release_manifest.py` | Per-platform runners build source/SDK/player archives; the helper writes the schema-v2 manifest. |
| Draft staging and validation | GitHub Actions `stage-release` (scoped App token) | `tools/release_state.py` | Only the trusted staging job receives the private draft and write token. |
| Delivered-byte verification | GitHub Actions `verify-downloaded-release` (read-only) | `tests/consumers/test_release_consumer.py`, `test_delivery_contract.py` | Three read-only jobs receive the staged bytes, rebuild the source offline and run installed consumers. |
| Publication | GitHub Actions `publish-release` (scoped App token) | `tools/release_state.py validate-draft` | Publication is gated on all three downloaded-consumer jobs and a fresh draft revalidation. |
| Anonymous public verification | GitHub Actions `verify-published-release` (read-only) | `test_delivery_contract.py --mode public-download` | The published tag is downloaded without credentials and revalidated against the protected manifest. |
| Regression controls | Local macOS arm64 host + private qualification wrappers | `tests/libretro/retroarch_smoke.py`, `tools/mvs/qualify_local_*` | Actual RetroArch routes need the private media/BIOS and pinned frontend; public CI cannot run them. |
| Evidence and receipts | Ignored local storage (`build/`, `local/qualification/`) | Workflow artifacts (7-day retention) | Private media/receipts stay ignored; only path-free summaries and workflow artifacts enter Git. |
| Rights and public-content gate | Repository tooling (`public_content.py`, `verify_playable.py`) | CI `public-content` job | Every tracked source/doc change must be rebound before the release source archive is scanned. |

## Standard Stack

### Core

| Library / Tool | Version | Purpose | Why Standard |
|----------------|---------|---------|--------------|
| `googleapis/release-please-action` | v4.4.1, pinned `5c625bfb5d1ff62eadeeb3772007f7f66fdcf071` | Manifest-mode version PR, draft tag and release creation | The repo's only version authority; contract-tested in `tests/workflow/test_release_identity.py` and `test_release_recovery.py`. `[VERIFIED: .github/workflows/release.yml:76]` |
| `actions/create-github-app-token` | v3.2.0, pinned `bcd2ba49218906704ab6c1aa796996da409d3eb1` | Short-lived repository-scoped App token for trusted write jobs | Keeps the App private key out of build/consumer jobs. `[VERIFIED: .github/workflows/release.yml:55]` |
| `tools/release_manifest.py` | First-party | Builds source/SDK/player archives and the schema-v2 `release-manifest.json` | Single source of archive naming and hashing; validates the commit's manifest version. `[VERIFIED: tools/release_manifest.py:238-257,330-430]` |
| `tools/release_state.py` | First-party | Queries drafts, validates the exact inventory, verifies downloaded bytes | Fail-closed draft recovery and byte verification. `[VERIFIED: tools/release_state.py:149-163]` |
| `tools/workflow/release_identity.py` | First-party | Binds the workflow commit, tag, version and source commit | Rejects a release whose tag/source/version disagree. `[VERIFIED: tools/workflow/release_identity.py:16-60]` |
| `tools/workflow/app_scope.py` | First-party | Verifies the App token is scoped to exactly this repository | Prevents over-broad installation authority. `[VERIFIED: .github/workflows/release.yml:64-74]` |

### Supporting

| Library / Tool | Version | Purpose | When to Use |
|----------------|---------|---------|-------------|
| `tools/public_content.py` | First-party | Scans source, history, archives and logs for private paths/rights gaps | Before the PR and in the release Linux consumer job. `[VERIFIED: tools/public_content.py:26-28]` |
| `tools/verify_playable.py` | First-party | `--check-docs` rights/fixture/history gate | After any tracked source/doc change. `[VERIFIED: tools/verify_playable.py:2743]` |
| `tools/verify_sdk.py` | First-party | CI suites: `matrix`, `frontend`, `state`, `save`, `sanitizer`, `fuzz`, `release-consumer`, `release-recovery`, `public-content`, `evidence`, `provenance`, `baseline` | CI-equivalent local preflight. `[VERIFIED: tools/verify_sdk.py:3647-3650]` |
| `tests/consumers/test_release_consumer.py` | First-party | Offline rebuild of the downloaded source and installed SDK consumers | Release workflow consumer jobs; local release-consumer suite. `[VERIFIED: tests/consumers/test_release_consumer.py:1730-1739]` |
| `tests/consumers/test_delivery_contract.py` | First-party | Staged/platform/public-download binding and durable receipt validation | Release workflow verification jobs. `[VERIFIED: tests/consumers/test_delivery_contract.py:2008-2019]` |
| `tests/libretro/retroarch_smoke.py` | First-party | Process-local RetroArch harness and MSX continuation route | MSX state/continuation control. `[VERIFIED: tests/libretro/retroarch_smoke.py:12668-12685]` |
| `tools/mvs/qualify_local_lb2.py` | First-party | LB2 route/audio/continuation/policies/input-compatibility runner | LB2 controls. `[VERIFIED: tools/mvs/qualify_local_lb2.py:11417-11424]` |
| `tools/mvs/qualify_local_boot.py` | First-party | MSX ZIP/BIOS frontend campaign and scene/sound evaluation | MSX route control. `[VERIFIED: tools/mvs/qualify_local_boot.py:8669-8729]` |
| `tools/mvs/qualify_local_state.py` | First-party | Native state/continuation self-test and private local route | Optional native state control. `[VERIFIED: tools/mvs/qualify_local_state.py:396-410]` |
| RetroArch | 1.22.2, pinned executable SHA-256 | Actual frontend for the private routes | Only the pinned macOS arm64 frontend is qualified. `[VERIFIED: docs/frontend-continuation.md:14-22]` |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `Release-As: 0.4.0` commit footer | `release-as` config key | The v17.3.0 schema marks `release-as` "[DEPRECATED] Override the next version of this package. Consider using a `Release-As` commit instead." The config is sticky and must be removed after the release; the footer is scoped to the commit range. `[CITED: release-please v17.3.0 config schema]` |
| release-please release PR | Manual `git tag v0.4.0` + manual draft | The identity step requires the release-please outputs to match the tested workflow commit; manual tags bypass the version authority and fail the release contract. `[VERIFIED: tools/workflow/release_identity.py:22-25]` |
| Schema-v2 inventory (source + 3 SDK + 3 player + 3 sidecars + manifest) | Interim prerelease `SHA256SUMS` + raw `.dylib`/`.info` | The official workflow publishes the schema-v2 set; the interim layout is a separate, disposable prerelease path. `[VERIFIED: docs/releasing.md:19-40]` |
| CI-selected suites | Full `ctest --preset owned-debug-isolated` | The full isolated suite has known pre-existing failures; the CI-selected suites are the hosted contract. `[VERIFIED: 14-VALIDATION.md:23]` |

**Installation:** No new external packages. This phase uses the existing pinned GitHub Actions and first-party Python/CMake tooling. No `npm`/`pip`/`cargo` install is required.

**Version verification:** The pinned action versions and first-party tool paths above were read from the checked-in workflows and tools this session. No package registry install is involved.

## Package Legitimacy Audit

**Not applicable — this phase installs no external packages.** All GitHub Actions are already pinned by full commit SHA in `.github/workflows/release.yml` and `.github/workflows/ci.yml`; the Python tooling is first-party. No `package-legitimacy check` is required.

| Package | Registry | Age | Downloads | Source Repo | Verdict | Disposition |
|---------|----------|-----|-----------|-------------|---------|-------------|
| — | — | — | — | — | — | No installs |

## Architecture Patterns

### Release Workflow Data Flow

```
main push (milestone merge or release-PR merge)
        │
        ▼
release-control (ubuntu-24.04, App token)
  release-please (config + manifest)
        │  outputs: release_created / tag_name / version / sha
        ▼
  release_identity.py  ── reads root manifest, queries draft by tag
        │  outputs: should_build / tag / version / commit / workflow_commit
        ▼
  build-origin (normal run: build_run_id=this run; recovery: reuse_build_run)
        │
        ▼
build-release matrix (linux-x86_64, macos-arm64, windows-x86_64; max-parallel 2)
  verify_sdk.py --suite matrix --lane <lane>
  release_manifest.py build --commit <commit> --output-dir build/release-assets
        │  artifacts: release-matrix-<platform>/*.tar.gz + *.sha256
        ▼
stage-release (ubuntu-24.04, scoped App token)
  copy 10 exact archives
  release_manifest.py release-manifest -> release-manifest.json
  validate-draft (missing assets only) -> gh release upload
  validate-draft (require status=ready, publishable)
  gh release download -> verify-download (staged bytes)
        │  artifacts: expected-release-manifest.json, release-downloaded-bytes-*
        ▼
verify-downloaded-release matrix (read-only, 3 platforms)
  verify-download (downloaded bytes)
  test_release_consumer.py --verify-downloaded (rebuild source offline, run SDK consumers)
  test_delivery_contract.py --mode platform --distribution staged
  linux only: public_content.py --history-revision <commit> + archive/log scans
        │
        ▼
publish-release (ubuntu-24.04, scoped App token)
  re-query draft -> validate-draft (status=ready, publishable)
  record release-trigger.json (push-main or workflow-dispatch-publish)
  PATCH release draft=false
        │
        ▼
verify-published-release matrix (read-only, 3 platforms)
  test_delivery_contract.py --mode public-download (no credentials)
  test_release_consumer.py --verify-downloaded (anonymous bytes)
  test_delivery_contract.py --mode platform --distribution published
        │
        ▼
release-policy (always) -> RELEASE_POLICY {outcome, issues, results, ...}
```

### Regression-Control Data Flow

```
frozen HEAD (after merge + release prep)
        │
        ▼
build ordinary + observation cores at HEAD
  cmake --preset owned-debug ... (observation target ON where required)
        │
        ▼
pin cores under ignored private pin dir; record SHA-256
        │
        ▼
allocate fresh private manifests (adapt build/phase09/allocate_fresh_manifests.py)
  route manifest + audio manifest + overlay env
        │  manifest pins: core, observed_core, witness, route_tool,
        │  media identity, frontend identity, fixed route/config constants
        ▼
fresh host-readiness confirmation (unlocked, available, no RetroArch process)
        │
        ▼
MSX route (Phase 08 ZIP/BIOS campaign)
  qualify_local_boot.py --active-scene frontend
    --scene-contract <private> --sound-contract <private>
    --content-route zip --zip-input-manifest <private> --phase08-report <fresh>
        │
        ▼
LB2 route/audio (process-local input)
  qualify_local_lb2.py --mode route  --input-manifest <route> --output-dir <fresh>
  qualify_local_lb2.py --mode audio  --input-manifest <audio> --output-dir <fresh>
  bind_lb2_audio_route.py prepare/finalize
        │
        ▼
LB2 continuation/policies
  qualify_local_lb2.py --mode continuation --input-manifest <audio> --output-dir <fresh>
  qualify_local_lb2.py --mode policies     --input-manifest <audio> --output-dir <fresh>
        │
        ▼
isolation controls
  ctest -R '^(sdk_state_isolation|mvs_lb2_isolation_contract|sdk_state_process)$'
  (plus the sanitizer TSan lane for per-instance isolation)
        │
        ▼
validate every receipt with --validate-receipt; preserve failures; cleanup
```

### Pattern 1: Frozen-source evidence

**What:** Every private manifest pins the exact core, observed core, witness, route tool, media and frontend identities. The core binary embeds the source commit and the manifest version, so any commit or version change invalidates the pin.
**When to use:** Every time the private controls are re-run.
**Example:**

```bash
# After the merge and release-prep commits, freeze HEAD and build the exact cores.
git rev-parse HEAD
cmake --preset owned-debug -DGLUEYNEO_LIBRETRO_CONTINUATION_OBSERVATIONS=ON
cmake --build --preset owned-debug --target glueyneo_libretro glueyneo_libretro_observed sdk_state_process
sha256sum build/owned-debug/glueyneo_libretro.dylib build/owned-debug/glueyneo_libretro_observed.dylib
```

### Pattern 2: Release-please version override

**What:** Force the official version without editing the manifest by hand. Release Please's release PR writes the manifest and changelog; the release workflow reads the manifest at the release-PR merge commit.
**When to use:** Once, on the milestone branch before the PR merge.
**Example:**

```bash
git commit --allow-empty -m "chore(release): prepare v0.4.0" -m "Release-As: 0.4.0"
```

### Pattern 3: Protected-branch PR with a fail-closed aggregate

**What:** The required check is `ci-policy` with strict up-to-date branches and `enforce_admins`. The `ci-policy` job aggregates `classify`, `matrix` and `public-content`; any non-success required job fails the aggregate.
**When to use:** The PR from `milestone/broad-mvs-compat` to `main`.
**Example:**

```bash
gh api repos/:owner/:repo/branches/main/protection \
  --jq '{checks: .required_status_checks.contexts, strict: .required_status_checks.strict, admins: .enforce_admins.enabled}'
# {"checks":["ci-policy"],"strict":true,"admins":true}
```

### Anti-Patterns to Avoid

- **Manual manifest bump to 0.4.0 without `Release-As`:** release-please reads the last released manifest (`0.2.3`) and computes a conventional-commit bump; the tip value is not the normal override. The release PR may set `0.3.0` or reuse an existing tag.
- **Manual `git tag v0.4.0`:** the identity step requires release-please's outputs to match the tested workflow commit; a manual tag bypasses the version authority.
- **Resolving the merge with `--theirs` globally:** main's release workflow is the older schema-v1 variant and lacks the player archives/sidecars. Keep the branch's schema-v2 workflow and code.
- **Running controls before the merge:** the merge changes HEAD and can change `CMakeLists.txt`/runtime bytes; controls run before the merge are stale.
- **Reusing an old private manifest:** the pinned core hashes and the embedded display version change with HEAD and the manifest version.
- **Publishing from a stale draft:** always let `stage-release` revalidate the draft and upload only missing assets; never delete or replace published assets.
- **Treating a skipped consumer matrix as a pass:** `release-policy` fails when a publish is expected and the consumers are skipped.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Version/tag creation | Manual tag + manifest edit | release-please + `Release-As: 0.4.0` footer | The workflow's identity step and the release contract tests require release-please's outputs. |
| Archive naming and hashing | Ad-hoc `tar`/`sha256sum` | `tools/release_manifest.py build` / `release-manifest` | The exact names, member ordering, digest sidecars and schema-v2 manifest are already implemented and tested. |
| Draft query/validation/upload | `gh release create`/`upload` scripting | `tools/release_state.py query-api`, `validate-draft`, `verify-download` | Fail-closed partial-draft recovery, exact asset inventory and byte verification. |
| Manifest allocation | New manifest writer | Adapt `build/phase09/allocate_fresh_manifests.py` | It already validates the strict manifest schema and allocates fresh no-replace roots/overlays. |
| RetroArch control harness | New frontend driver | `tests/libretro/retroarch_smoke.py` + `tools/mvs/qualify_local_*` | Process-local input, cleanup, receipt validation and private-path guards are already implemented. |
| Rights cascade | Hand-edited inventory | Established fixture-then-inventory rebind order + `public_content.py` / `verify_playable.py` | The gates bind exact blobs, revisions and notices; manual edits fail closed. |
| Release recovery | Re-tagging or deleting assets | `workflow_dispatch` with `tag`/`reuse_build_run`/`publish` | The workflow supports bounded recovery without retagging or replacing bytes. |

**Key insight:** This phase is almost entirely orchestration of existing, contract-tested tooling. New code should be limited to release-prep docs, the version-override commit, private wrapper adaptations, and any test needed to bind the new version/evidence.

## Common Pitfalls

### Pitfall 1: The version bump is not 0.4.0 by default
**What goes wrong:** The manifest records `0.1.0`, the last official release is `v0.2.3`, and the branch has 404 `feat` commits. Release Please's default bump is a minor bump, not `0.4.0`. A `0.2.0` result would collide with the existing draft `v0.2.0`; a `0.3.0` result is the wrong version.
**Why it happens:** Release Please derives the next version from the last released manifest and conventional commits. The tip manifest is not the normal override.
**How to avoid:** Add a `Release-As: 0.4.0` footer in the commit body on the milestone branch and let the release PR write the manifest. Do not rely on a manual tip edit or the deprecated `release-as` config key.
**Warning signs:** The release PR's manifest diff shows `0.3.0`, `0.2.0` or `0.1.1`; the release workflow's tag is not `v0.4.0`.

### Pitfall 2: Tag and draft collisions
**What goes wrong:** `v0.2.0` and `v0.2.2` exist as draft releases; `v0.3` exists as a planning tag; `v0.4.0-player.1` and `v0.4.1-player.1` exist as published prereleases. A wrong computed version can collide with an existing tag or resurrect an old draft.
**Why it happens:** The repo has a mix of release-please drafts, planning tags and manual player prereleases.
**How to avoid:** Force `0.4.0`; do not delete or retag existing releases; let the direct-tag lookup and exact-tag list fallback handle the draft. Release Please excludes prereleases from its latest-tag calculation, so the player prereleases are not the base. `[CITED: release-please PR #427 "fix: don't include pre-release in latestTag calculation"]`
**Warning signs:** The workflow queries an unexpected tag; the draft list shows a reused old tag; the release PR is based on `0.2.3` but targets `0.2.0`.

### Pitfall 3: The branch merge is not clean
**What goes wrong:** `origin/main` is not an ancestor of the branch. The merge is 3366 commits ahead / 16 behind with 85 conflicted files, including the release workflow, manifest, `CMakeLists.txt`, `src/instance.c` and `src/libretro/libretro_core.c`. The branch also lacks 322 main-only `.planning` files and `CHANGELOG.md`.
**Why it happens:** The milestone branch diverged from `main` before the v0.2 release-workflow lineage and evolved the release workflow independently to schema v2.
**How to avoid:** Merge `origin/main` into the branch before the controls. Resolve code/release-workflow conflicts in favor of the branch (it is the newer tested state), accept `CHANGELOG.md`, and resolve `.planning` conflicts in favor of the branch. Verify the merged runtime/release bytes against the pre-merge branch.
**Warning signs:** The merge drops the player archive/sidecar steps from `release.yml`; the merged `tools/release_manifest.py` loses schema-v2 support; the merged `CMakeLists.txt` loses the version/manifest parsing.

### Pitfall 4: Core identity and manifest freshness
**What goes wrong:** The private LB2 manifest pins the ordinary/observed core SHA-256 and the witness/route-tool hashes. Rebuilding at HEAD changes the embedded source revision; changing the manifest version changes the embedded display version. An old manifest fails the strict preflight.
**Why it happens:** CMake embeds `"{version} (source {commit})"` in the generated header and `.info`; the core bytes change with every commit/version change.
**How to avoid:** Freeze HEAD after the merge and release prep, build the exact cores, pin them under an ignored private pin directory, and generate fresh manifests bound to those hashes. Do not commit or change HEAD while the controls run.
**Warning signs:** `build-identity-mismatch`, `input-manifest-contract-mismatch`, or a core hash that differs from the manifest.

### Pitfall 5: The branch has never run hosted CI
**What goes wrong:** The branch's 3366 commits have no `pull_request` CI history. The first PR run executes the full six-lane matrix, including suites with known pre-existing failures (`sdk_state_process`, `sdk_state_exchange`, `mvs_import_fuzz_corpus` timeout, `libretro_frontend_registration` under the isolated preset). `ci-policy` is the required check and fails on any non-success required job.
**Why it happens:** CI only runs on `pull_request` and `push` to `main`; milestone-branch pushes do not trigger it.
**How to avoid:** Run the CI-equivalent suites locally before opening the PR, and open the PR (or a draft PR) early enough to absorb a repair round. Do not use the full `owned-debug-isolated` preset as the gate; use the CI-selected suites. `[VERIFIED: 14-VALIDATION.md:23]`
**Warning signs:** `ci-policy` fails on `matrix` or `public-content`; a known-failure test appears in the CI-selected set.

### Pitfall 6: The release workflow's hosted schema-v2 path is unproven on this lineage
**What goes wrong:** The workflow contract tests pass locally, but the hosted path (App token scope, Windows packaging, artifact retention, history/archive scan, anonymous download) has not run on this branch. A failure leaves a draft but no publication.
**Why it happens:** The interim player prereleases used a separate manual flow, not the official `release.yml` schema-v2 path.
**How to avoid:** Treat the first release run as a staging exercise. If it fails, preserve the draft and use `workflow_dispatch` with the existing tag and `reuse_build_run` to recover without rebuilding or replacing assets. `[VERIFIED: docs/releasing.md:354-413]`
**Warning signs:** `stage-release` or a downloaded-consumer job fails; the draft is partial; the `release-policy` outcome is `fail`.

### Pitfall 7: Docs and delivery inventory are stale for the official release
**What goes wrong:** `docs/install-macos.md`, `README.md`, `docs/first-play.md` and `docs/releasing.md` describe the interim `v0.4.1-player.1` prerelease and its `SHA256SUMS`/raw `.dylib`/`.info` inventory. The official schema-v2 inventory has source + three SDKs + three player archives + three sidecars + `release-manifest.json`.
**Why it happens:** The interim prerelease used a different, disposable layout.
**How to avoid:** Update the player/install/release docs for the official schema-v2 delivery (extract the player archive, verify the sidecar/manifest, copy `core/` and `info/`), and rebind the rights rows for every changed tracked doc.
**Warning signs:** The install guide tells users to verify a `SHA256SUMS` that the official release does not publish; the docs still call `0.4.1-player.1` current.

### Pitfall 8: Rights/save identity drift
**What goes wrong:** Any tracked source/doc change invalidates the rights inventory and, for `SAVE_SOURCE_PATHS`, the `save_source_identity_sha256` in `docs/native-save.md`. The merge may change `CMakeLists.txt`; the release prep changes docs.
**Why it happens:** The gates bind exact blobs, byte counts, revisions and a computed save identity.
**How to avoid:** Follow the established cascade: fixture rebind commit first, then inventory rebind citing that commit and the new manifest digest; refresh the save identity after any `SAVE_SOURCE_PATHS` change; run both rights gates and the save suite. `[VERIFIED: tools/verify_sdk.py:144-156]`
**Warning signs:** `public_content.validate_repository_inventory()` fails; `verify_playable.py --check-docs` fails; the save registration test rejects the measured identity row.

### Pitfall 9: Stale host readiness
**What goes wrong:** The existing host-readiness record (`build/phase12/host-readiness.json`) is from 2026-12-14 and is not a fresh confirmation for this phase. The MSX route needs macOS event-posting access; the LB2 route needs an unlocked/available host and an empty RetroArch process set.
**Why it happens:** Readiness is freshness-bound; a prior record cannot authorize a new foreground run.
**How to avoid:** Record a fresh user confirmation immediately before the controls, recheck the session and the empty process set, and stop if either fails.
**Warning signs:** `CGPreflightPostEventAccess` denied; a non-owned RetroArch process present; the screen locked.

### Pitfall 10: Path-free evidence and history limits
**What goes wrong:** Tracked receipts or test literals can leak absolute personal paths or private media names; the public-content scanner fails. The release history scan has a 512 MiB / 50,000-object bound.
**Why it happens:** The release source archive and workflow logs are public; private evidence must stay ignored.
**How to avoid:** Keep all media/captures/receipts under ignored paths, scan tracked files and receipts for absolute paths before commit, and verify the history/object counts before the release. The current `.git` is ~39 MiB with ~34k in-pack objects, under the bounds. `[VERIFIED: tools/public_content.py:26-28; git count-objects]`
**Warning signs:** `public_content.py` reports a private path; the history scan reports `history-total-limit`; a tracked `.zip`/`.gnmv`/`.bin` appears.

## Code Examples

### Release prep: force v0.4.0 without a manual manifest edit

```bash
# On milestone/broad-mvs-compat, after the merge and doc/rights updates.
git commit --allow-empty \
  -m "chore(release): prepare v0.4.0" \
  -m "Release-As: 0.4.0"

# Confirm the release-please config still creates a draft and forces the tag.
python3 -c 'import json; c=json.load(open("release-please-config.json")); p=c["packages"]["."]; assert p["draft"] is True and p["force-tag-creation"] is True'
```

Source: `[VERIFIED: release-please-config.json:1-12]`; footer syntax `[CITED: googleapis/release-please README/docs]`.

### Merge main into the branch and verify the resolution

```bash
git merge origin/main
# Resolve .github/workflows/release.yml, .release-please-manifest.json,
# CMakeLists.txt, src/instance.c, src/libretro/libretro_core.c and the
# .planning conflicts in favor of the branch's tested state.
# Accept main's CHANGELOG.md; the release PR will update it.
git diff --stat HEAD^1 -- src include CMakeLists.txt .github/workflows/release.yml
python3 tests/workflow/test_release_identity.py
python3 tests/workflow/test_release_recovery.py
```

### Release workflow contract tests (fast, local)

```bash
python3 tests/workflow/test_release_identity.py      # 9 tests
python3 tests/workflow/test_release_recovery.py      # 23 tests
python3 tests/workflow/test_release_build_reuse.py   # 18 tests
python3 tests/consumers/test_check_package.py ConsumerVersionTest
```

These passed at the current HEAD this session. `[VERIFIED: local run 2026-12-15]`

### CI-equivalent preflight (the suites the hosted matrix runs)

```bash
python3 tools/verify_sdk.py --suite matrix --lane linux-clang
python3 tools/verify_sdk.py --suite matrix --lane macos-appleclang
python3 tools/verify_sdk.py --suite matrix --lane windows-msvc
python3 tools/verify_sdk.py --suite frontend
python3 tools/verify_sdk.py --suite state
python3 tools/verify_sdk.py --suite save
python3 tools/verify_sdk.py --suite sanitizer
python3 tools/verify_sdk.py --suite fuzz
python3 tools/verify_sdk.py --suite release-recovery
python3 tools/verify_sdk.py --suite release-consumer
```

The Linux `linux-clang` lane runs `frontend`, `state`, `save`, `release-recovery` and `release-consumer`; the sanitizer and fuzz lanes run their own suites. `[VERIFIED: .github/workflows/ci.yml:50-169]`

### MSX route control (Phase 08 ZIP/BIOS campaign)

```bash
# The maintained wrapper is the Phase 08 launcher under the ignored local tree.
# It builds the observation-enabled core, checks macOS event access, then runs:
python3 tools/mvs/qualify_local_boot.py \
  --active-scene frontend \
  --scene-contract local/qualification/phase06-contract.json \
  --sound-contract local/qualification/phase07-sound-contract.json \
  --content-route zip \
  --zip-input-manifest local/qualification/phase08-inputs.json \
  --phase08-report <fresh-private-report>
```

The launcher is `local/qualification/phase08-zip-terminal-run.zsh` (ignored). It requires an unlocked host and macOS event-posting access. `[VERIFIED: tools/mvs/qualify_local_boot.py:8669-8729; local/qualification/phase08-zip-terminal-run.zsh]`

### LB2 route/audio and continuation/policies controls

```bash
# Fresh manifests and output roots are allocated first (adapt the phase-09 allocator).
python3 tools/mvs/qualify_local_lb2.py --mode route \
  --input-manifest <fresh-route-manifest> --output-dir <fresh-route-output>
python3 tools/mvs/qualify_local_lb2.py --mode route \
  --input-manifest <fresh-route-manifest> --output-dir <fresh-route-output> --validate-receipt
python3 tools/mvs/bind_lb2_audio_route.py --mode prepare
python3 tools/mvs/qualify_local_lb2.py --mode audio \
  --input-manifest <fresh-audio-manifest> --output-dir <fresh-audio-output>
python3 tools/mvs/bind_lb2_audio_route.py --mode finalize
python3 tools/mvs/qualify_local_lb2.py --mode audio \
  --input-manifest <fresh-audio-manifest> --output-dir <fresh-audio-output> --validate-receipt
python3 tools/mvs/qualify_local_lb2.py --mode continuation \
  --input-manifest <fresh-audio-manifest> --output-dir <fresh-audio-output>
python3 tools/mvs/qualify_local_lb2.py --mode continuation \
  --input-manifest <fresh-audio-manifest> --output-dir <fresh-audio-output> --validate-receipt
python3 tools/mvs/qualify_local_lb2.py --mode policies \
  --input-manifest <fresh-audio-manifest> --output-dir <fresh-audio-output>
python3 tools/mvs/qualify_local_lb2.py --mode policies \
  --input-manifest <fresh-audio-manifest> --output-dir <fresh-audio-output> --validate-receipt
```

The accepted Phase 09 order is input-compatibility → route → audio prepare → audio → finalize → continuation → policies, followed by the five no-launch validators. `[VERIFIED: tools/mvs/qualify_local_lb2.py:11417-11424; 09-05-SUMMARY.md:56-71]`

### Isolation controls

```bash
ctest --test-dir build/owned-debug -R '^(sdk_state_isolation|mvs_lb2_isolation_contract|sdk_state_process)$' --output-on-failure --no-tests=error
python3 tools/verify_sdk.py --suite sanitizer   # includes the TSan per-instance lane
```

`sdk_state_isolation` and `mvs_lb2_isolation_contract` are registered with `LABELS "sdk-state;sdk-isolation"` and `"mvs;state;synthetic"`. `[VERIFIED: CMakeLists.txt:1496-1509]`

### Rights and save-identity gates

```bash
python3 tools/verify_playable.py --check-docs
python3 -c 'import tools.public_content as p; p.validate_repository_inventory()'
python3 tools/verify_sdk.py --suite save
python3 tests/consumers/test_release_consumer.py
```

The save suite and the release consumer both bind the current source/doc identities. `[VERIFIED: tools/verify_sdk.py:144-156; docs/testing.md:194-210]`

### Release recovery dispatch (only if the first run fails)

```bash
gh workflow run release.yml \
  -f tag=v0.4.0 \
  -f reuse_build_run=<qualified-build-run-id> \
  -f publish=true
```

A trusted manual dispatch defaults `publish` to false; `reuse_build_run` retains already staged bytes and re-runs every verification gate. `[VERIFIED: .github/workflows/release.yml:6-20; docs/releasing.md:354-364]`

### Anonymous delivered-byte verification

```bash
python3 tests/consumers/test_delivery_contract.py \
  --mode public-download \
  --directory <fresh-download-dir> \
  --manifest <expected-release-manifest.json> \
  --tag v0.4.0 --version 0.4.0
python3 tests/consumers/test_release_consumer.py \
  --verify-downloaded --directory <fresh-download-dir> \
  --manifest <expected-release-manifest.json> \
  --commit <release-commit> --version 0.4.0 --platform macos-arm64
```

The `verify-published-release` job runs these without credentials; the `release-policy` job requires them to pass when publication is expected. `[VERIFIED: .github/workflows/release.yml:571-652]`

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Manual tag + manual draft | release-please manifest mode + `Release-As` footer | Already in the repo's v0.2 lineage | The release workflow's identity step requires release-please's outputs; manual tags fail. |
| Schema-v1 inventory (source + 3 SDK + manifest) | Schema-v2 inventory (source + 3 SDK + 3 player + 3 sidecars + manifest) | The branch's schema-v2 workflow | The player archive is a first-class delivered artifact; the staging/consumer jobs validate it. |
| `SHA256SUMS` + raw `.dylib`/`.info` (interim prerelease) | Player archive with `core/`, `info/`, guide, license, notices and `artifact-manifest.json`; per-player `.sha256` sidecar; release manifest | Interim prerelease runbook vs official flow | The install guide and docs must describe the official schema-v2 layout. |
| Local full-suite gate | CI-selected suites + private controls + delivered-byte consumers | Phase 12–14 practice | Known pre-existing failures are excluded from phase gates but remain risks for the first hosted CI run. |

**Deprecated/outdated:**
- `release-as` config key: marked `[DEPRECATED]` in the pinned v17.3.0 schema; prefer the `Release-As` commit footer.
- Manual manifest editing as a version override: release-please reads the last released manifest; the tip edit is only a bootstrap mechanism.
- The interim `v0.4.1-player.1` `SHA256SUMS`/raw-asset layout: historical; do not present it as the official release layout.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | The pinned release-please action honors a `Release-As: 0.4.0` commit footer in manifest mode. | Version override | The release PR could set `0.3.0` or collide with an existing tag; the official version is wrong. |
| A2 | Release Please excludes the published player prerelease tags (`v0.4.0-player.1`, `v0.4.1-player.1`) from its latest non-prerelease calculation. | Tag/draft collisions | The base could be `0.4.1`, making `0.4.0` a downgrade and blocking the release. |
| A3 | The user's chosen official version `0.4.0` is acceptable even though the interim `v0.4.1-player.1` prerelease is numerically higher. | Version/docs | The docs/version ordering may confuse consumers; the user may prefer a higher official version. |
| A4 | The branch's schema-v2 release workflow is the correct merge resolution against main's older schema-v1 workflow. | Branch merge | A main-only release fix could be lost; the hosted release could fail. |
| A5 | The private controls at the PR head are sufficient source evidence; the release workflow's delivered-byte consumers are the DEL-09 acceptance. | Regression controls / DEL-09 | If the user expects the controls bound to the release commit, the evidence chain is incomplete. |
| A6 | The host will be unlocked/available and macOS event-posting access granted for the MSX route. | Environment | The MSX route cannot run; REG-01 cannot be fully re-proved. |
| A7 | The full protected-branch CI will pass after the merge, with known pre-existing failures not surfacing in the CI-selected suites. | CI | `ci-policy` blocks the merge; a repair round is needed. |

**If this table is not empty:** A1–A3 and A5–A7 need confirmation or a first-run observation before they become locked planning facts.

## Open Questions (RESOLVED)

1. **Which merge method should the PR use?**
   - What we know: The branch is 3366 ahead / 16 behind; after merging `origin/main` into the branch, main becomes an ancestor of the branch head.
   - What's unclear: GitHub's merge button always creates a new merge/rebase/squash commit, so the tested PR head and the release source commit will differ in SHA even when the tree is identical.
   - Recommendation: Use a normal merge commit (preserve history), record both the tested PR head and the merge commit, and state that the release workflow's delivered-byte consumers are the release-commit acceptance. Do not claim the private controls bind the released core hash.
   - Resolution: Adopted — 15-04 merges normally and records both SHAs; 15-05 uses the delivered-byte consumers as release acceptance.

2. **Should the manifest be `0.1.0` or `0.2.3` before the release PR?**
   - What we know: Release Please reads the last released manifest (`0.2.3`) for the base; the tip value is only a bootstrap fallback. The `Release-As` footer forces `0.4.0`.
   - What's unclear: Which tip value keeps the milestone-merge release-control no-op deterministic.
   - Recommendation: Resolve the merge conflict to main's `0.2.3` (the last released version), keep `Release-As: 0.4.0`, and let the release PR write `0.4.0`. Do not pre-set `0.4.0`.
   - Resolution: Adopted — 15-01 resolves the manifest to 0.2.3 and creates the Release-As tip; 15-05 merges the Release Please 0.4.0 PR.

3. **Does the official release need a `SHA256SUMS` asset?**
   - What we know: The schema-v2 inventory has three player `.sha256` sidecars and `release-manifest.json`, not a `SHA256SUMS`.
   - What's unclear: Whether the install docs/consumers expect the interim `SHA256SUMS` convention.
   - Recommendation: Use the schema-v2 inventory and update `docs/install-macos.md` to verify the player sidecar and `release-manifest.json`; do not add an extra asset outside the workflow's exact inventory.
   - Resolution: Adopted — 15-01 updates the install docs; 15-05 verifies the exact eleven-asset schema-v2 inventory.

4. **Which MSX controls are in scope?**
   - What we know: The accepted MSX route is the Phase 08 ZIP/BIOS first-play campaign; the accepted MSX state/continuation route is the `retroarch_smoke.py --continuation-route private-state` route.
   - What's unclear: Whether REG-01's "Metal Slug X route" means only the opening route or also the MSX continuation contract.
   - Recommendation: Run both if the host/time allows: the Phase 08 campaign for the route and the private-state route for the continuation contract. If time is constrained, the Phase 08 campaign is the required route control and the LB2 continuation/policies cover the continuation contract.
   - Resolution: Adopted — 15-02 runs the Phase 08 MSX route and the private-state continuation; 15-03 runs the LB2 continuation and policies.

5. **What if the first hosted release run fails?**
   - What we know: A failed staging/consumer run leaves a draft; `workflow_dispatch` supports `tag`, `reuse_build_run` and `publish`.
   - What's unclear: Whether the failure is a workflow defect or an environment/credential issue.
   - Recommendation: Preserve the draft, inspect the failed job, fix only in-scope workflow/tooling defects, and recover with `reuse_build_run` if the build artifacts are still valid. Do not delete or replace assets.
   - Resolution: Adopted — 15-05 preserves the draft and uses `reuse_build_run` recovery without replacing assets.

6. **Should the stale draft `v0.2.0`/`v0.2.2` releases be cleaned up?**
   - What we know: They are drafts on `main`, unrelated to `v0.4.0`.
   - What's unclear: Whether the user wants them removed.
   - Recommendation: Leave them; they do not affect the `v0.4.0` lookup. Cleanup is a separate decision.
   - Resolution: Adopted — 15-05 leaves the unrelated stale drafts untouched.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| macOS arm64 host | MSX/LB2 foreground controls | ✓ (expected) | Darwin 25.6.0 | None — the controls are macOS-only. |
| RetroArch 1.22.2 app | MSX/LB2 controls | ✓ (pinned executable) | 1.22.2 | None — the private routes are pinned to this frontend. |
| Python 3.11+ | Private frontend harness | ✓ | 3.14 via Homebrew (launcher) | Use an existing 3.11+ interpreter. |
| CMake + Ninja + AppleClang | Core builds/CTests | ✓ | CMake 3.20+ | None. |
| `gh` CLI + authenticated repo access | PR, releases, variables/secrets check | ✓ | — | GitHub web UI for the PR/merge. |
| `RELEASE_APP_ID` variable | Release workflow trusted jobs | ✓ | — | None — publication requires it. |
| `RELEASE_APP_PRIVATE_KEY` secret | Release workflow trusted jobs | ✓ | — | None — publication requires it. |
| Private MSX/LB2 media + BIOS | Regression controls | ✓ (ignored local tree) | — | None — do not substitute public fixtures. |
| Private scene/sound contracts + manifests | Regression controls | ✓ (ignored local tree) | — | Allocate fresh manifests from the existing base. |
| Hosted runners (`ubuntu-24.04`, `macos-15`, `windows-2025`) | CI/release workflows | ✓ (GitHub-hosted) | — | None. |
| Network access to GitHub API/releases | CI/release | ✓ | — | None. |

**Missing dependencies with no fallback:**
- A fresh user confirmation that the host is unlocked/available (the existing readiness record is from 2026-12-14 and is stale for this phase).
- macOS event-posting access for the MSX route (the launcher's `CGPreflightPostEventAccess` gate).

**Missing dependencies with fallback:**
- A fresh `phase15` private qualification tree does not yet exist; adapt the existing `phase09` allocator/wrappers into fresh `local/qualification/phase15/` and `build/phase15/` roots.

## Validation Architecture

> `workflow.nyquist_validation` is `true` in `.planning/config.json`; this section is required.

### Test Framework

| Property | Value |
|----------|-------|
| Framework | CTest + Unity (C), Python `unittest`, GitHub Actions |
| Config file | `CMakePresets.json`, root `CMakeLists.txt`, `.github/workflows/ci.yml`, `.github/workflows/release.yml` |
| Quick run command | `python3 tests/workflow/test_release_identity.py && python3 tests/workflow/test_release_recovery.py` |
| Full suite command | `python3 tools/verify_sdk.py --suite matrix --lane linux-clang` plus `--suite frontend`, `state`, `save`, `sanitizer`, `fuzz`, `release-recovery`, `release-consumer` (the CI-equivalent set) |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| REG-01 | MSX accepted route remains valid at frozen HEAD | actual frontend receipt | `python3 tools/mvs/qualify_local_boot.py --active-scene frontend ... --phase08-report <fresh>` + receipt validation | ✅ wrapper exists; fresh report is Wave 0 |
| REG-01 | LB2 route + matched audio remain valid | actual frontend receipt | `qualify_local_lb2.py --mode route/audio` + `--validate-receipt` | ✅ wrapper exists; fresh manifests are Wave 0 |
| REG-01 | LB2 state/continuation + both SRAM policies remain valid | actual frontend receipt | `qualify_local_lb2.py --mode continuation/policies` + `--validate-receipt` | ✅ wrapper exists; fresh manifests are Wave 0 |
| REG-01 | MSX state/continuation contract remains valid | actual frontend receipt | `retroarch_smoke.py --continuation-route private-state --report <fresh>` | ✅ wrapper exists; private contract is Wave 0 |
| REG-01 | Per-instance isolation remains valid | native CTest + sanitizer | `ctest -R '^(sdk_state_isolation|mvs_lb2_isolation_contract|sdk_state_process)$'`; `verify_sdk.py --suite sanitizer` | ✅ existing |
| DEL-09 | Official v0.4.0 draft built/staged/published from tested source | hosted workflow | `release-control` → `build-release` → `stage-release` → `publish-release` | ✅ workflow exists; first hosted run is Wave 0 |
| DEL-09 | Three downloaded-consumer jobs pass | hosted workflow | `verify-downloaded-release` ×3 | ✅ workflow exists; first hosted run is Wave 0 |
| DEL-09 | Anonymous download + delivered-byte public route | hosted workflow | `verify-published-release` ×3 (`--mode public-download`, `--verify-downloaded`) | ✅ workflow exists; first hosted run is Wave 0 |
| DEL-09 | Tag/manifest/asset agreement | workflow + local | `release_state.py validate-draft` / `verify-download`; `release-policy` outcome | ✅ existing |

### Sampling Rate

- **Per control run:** validate the receipt with `--validate-receipt`; preserve failures; do not relabel older receipts.
- **Per merge/release-prep commit:** run the fast release contract tests and the rights/save gates.
- **Before the PR:** run the CI-equivalent suites locally and record the results.
- **Before publication:** the release workflow's staging and three downloaded consumers must pass.
- **After publication:** the three anonymous published consumers and `release-policy` must pass.
- **Phase gate:** all control receipts and the hosted release evidence are present and path-free.

### Wave 0 Gaps

- [ ] Fresh `local/qualification/phase15/` private manifests and overlay (route + audio + input-compat), bound to the frozen HEAD cores.
- [ ] Fresh `build/phase15/` receipt/output roots and a host-readiness record.
- [ ] A release-prep commit carrying `Release-As: 0.4.0` and the updated docs.
- [ ] A merge of `origin/main` into the branch with the conflict resolution verified.
- [ ] A first hosted CI run (the PR) and a first hosted release run (the release PR merge).
- [ ] No new test framework or fixture is required; the existing release/CI contract tests cover the workflow.

## Security Domain

> `workflow.security_enforcement` is `true`, `security_asvs_level` is `1`, `security_block_on` is `high`.

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | yes | GitHub App installation token (`actions/create-github-app-token`), repository-scoped; `app_scope.py` verifies scope. |
| V3 Session Management | yes (token lifecycle) | Short-lived installation tokens; the pinned action revokes its token post-job; no user sessions. |
| V4 Access Control | yes | Write tokens only in trusted `release-control`/`stage-release`/`publish-release` jobs; build/consumer jobs are read-only and receive no App key. |
| V5 Input Validation | yes | Bounded JSON reads, exact manifest schemas, duplicate-key rejection, bounded API pages, fail-closed draft validation. |
| V6 Cryptography | yes (digests only) | SHA-256 over archives/manifests; no hand-rolled crypto; TLS via `urllib`/`gh`. |
| V7 Error Handling/Logging | yes | Fixed failure tokens; path/credential redaction; no secret values in logs. |
| V8 Data Protection | yes | Private media/receipts stay ignored; public archives exclude `.planning` and private inputs. |
| V9 Communications | yes | HTTPS GitHub API; redirects refused in the token-scope check. |
| V10 Malicious Code | yes | Pinned action SHAs; no untrusted PR execution with signing/publishing authority. |
| V11 Business Logic | yes | Publication gated on all consumers; no asset replacement/deletion. |
| V12 Files/Resources | yes | Bounded archive members/sizes; temp-dir cleanup; artifact retention. |
| V13 API/Web Service | yes | Exact-tag lookup, bounded list fallback, no mutation on lookup. |
| V14 Configuration | yes | Branch protection `ci-policy`, strict up-to-date, enforce admins; required variables/secrets. |

### Known Threat Patterns for this stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| App private-key/token leakage to build or consumer jobs | Information disclosure / Elevation | App token only in trusted jobs; read-only consumer jobs; no `secrets.` in verification jobs; `app_scope.py`. |
| Draft asset substitution or replacement | Tampering | Exact asset names/sizes/SHA-256; `validate-draft` rejects extra/replaced/published assets; staging uploads only missing assets. |
| Wrong tag/version/source identity | Tampering / Spoofing | `release_identity.py` requires the tag target, source commit and manifest version to agree; a new release must equal the workflow commit. |
| Unauthorized publication | Elevation | `publish-release` requires all three downloaded consumers, a fresh draft revalidation, `commit == workflow_commit`, and a push or `publish=true`. |
| Anonymous-download tampering | Tampering | Post-publication jobs download without credentials and revalidate against the protected manifest; `release-policy` requires them. |
| Private media/path disclosure | Information disclosure | Path-free receipts; ignored media; `public_content.py` scans source, history, archives and logs; tracked-file path-free audit. |
| Stale/incorrect rights basis | Repudiation / Legal | Affirmative rights rows bound to exact blobs/revisions; both rights gates fail closed; no waiver. |
| Stale host/foreground state | Denial of service / Integrity | Fresh readiness confirmation; empty process set; bounded timeouts; owned-process cleanup. |
| Artifact retention/expiry during recovery | Denial of service | 3-day artifact retention; `reuse_build_run` only for a qualified origin; fail closed on expired artifacts. |

## Sources

### Primary (HIGH confidence)
- `.github/workflows/release.yml` — triggers, inputs, jobs, identity, staging, consumers, publication, policy.
- `.github/workflows/ci.yml` — matrix lanes, `public-content`, `ci-policy`.
- `docs/releasing.md` — official process, draft recovery, protected merge, staging-only recovery, interim prerelease.
- `release-please-config.json`, `.release-please-manifest.json` — version authority and draft/tag settings.
- `tools/release_manifest.py`, `tools/release_state.py`, `tools/workflow/release_identity.py`, `tools/workflow/app_scope.py` — release tooling.
- `tests/workflow/test_release_identity.py`, `test_release_recovery.py`, `test_release_build_reuse.py`, `test_build_identity.py` — workflow contract tests.
- `CMakeLists.txt` — manifest-to-package version binding.
- `tools/mvs/qualify_local_lb2.py`, `tools/mvs/qualify_local_boot.py`, `tools/mvs/qualify_local_state.py`, `tests/libretro/retroarch_smoke.py` — control wrappers.
- `docs/testing.md`, `docs/frontend-continuation.md`, `docs/native-save.md` — control commands and identity rows.
- `tools/verify_sdk.py` — suite definitions and required cases.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.3-phases/09-last-blade-2-and-safe-progress/09-05-SUMMARY.md` — accepted LB2 evidence order.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/14-cpu-and-board-coverage-for-the-new-titles/14-VALIDATION.md`, `14-VERIFICATION.md` — known pre-existing limits.
- `git merge-base` / `git rev-list` / `git merge-tree` / `gh api` / `gh release list` — branch topology, branch protection, releases, variables/secrets presence.

### Secondary (MEDIUM confidence)
- release-please v17.3.0 config schema — `release-as` deprecation, `force-tag-creation`, `draft`, `prerelease`.
- release-please manifest-releaser docs — last-released manifest, release PR flow, `release-as` behavior.
- release-please PR #427 — prereleases excluded from latest-tag calculation.
- release-please README — `Release-As: x.y.z` commit footer syntax.

### Tertiary (LOW confidence)
- Web search results for release-please footer syntax and prerelease handling; these were not executed against the pinned action in this session.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all tools/actions were read from the checked-in workflows and tools; no new dependencies.
- Release workflow contract: HIGH — the workflow, helpers and contract tests were read and the fast tests pass locally.
- Release-please version override: MEDIUM — the footer mechanism and prerelease exclusion are documented, but the pinned action was not executed.
- Branch merge outcome: MEDIUM — the conflict set is measured; the resolution policy is clear, but the merged result must be verified.
- Regression controls: HIGH for the wrapper commands/contracts; MEDIUM for the fresh manifest/host execution (not run in this research).
- Hosted first-run behavior: LOW-MEDIUM — the branch has no CI history and the schema-v2 release path has not run on this lineage.

**Research date:** 2026-12-15
**Valid until:** 2027-01-14 for the repository facts; re-check release-please behavior if the pinned action version changes.
