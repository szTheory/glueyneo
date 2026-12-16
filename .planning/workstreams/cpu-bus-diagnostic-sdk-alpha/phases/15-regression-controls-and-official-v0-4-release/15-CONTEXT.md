# Phase 15: Regression controls and official v0.4 release - Context

**Gathered:** 2026-12-15
**Status:** Ready for planning

<domain>
## Phase Boundary

Re-prove the accepted Metal Slug X and Last Blade 2 routes, state/continuation
contracts and per-instance isolation as regression controls at HEAD, then
publish the official v0.4 release from the tested source with the exact
schema-v2 delivered artifacts, anonymous-download verification and the
delivered-byte public route.

The release reaches `main` through a protected-branch PR from
`milestone/broad-mvs-compat`, runs the full CI matrix, and publishes
automatically only after the release workflow's staging and three downloaded
consumer jobs pass. No signing or notarization is performed.

The phase does not own new game compatibility, new playable routes, a YM2610 C
rewrite, or libfuturo consumer implementation.

</domain>

<decisions>
## Implementation Decisions

### Release vehicle
- **D-01:** Open a PR from `milestone/broad-mvs-compat` to `main`, run the full
  protected-branch CI at the current revision, merge, and let Release Please and
  the release workflow produce the official v0.4.0 draft. — **Reversibility:**
  one-way — the merge and the public release are outward-facing and cannot be
  undone without a new version; the release workflow is main-only by design.
- **D-02:** Publish the verified draft automatically after the staging job and
  all three downloaded-consumer jobs pass; unsigned, no notarization, schema-v2
  inventory (source archive, three SDK archives, three player archives, three
  SHA-256 sidecars, release manifest). — **Reversibility:** one-way — a published
  release is public and permanent; the automated checks are the publication
  gate.

### Regression controls
- **D-03:** Fresh full re-proof of the MSX and LB2 controls at HEAD: the
  foreground routes with RetroArch, plus state/continuation and per-instance
  isolation, with path-free private receipts under ignored `build/phase15/`.
  Foreground runs wait for a fresh user confirmation that the host is unlocked
  and available; the readiness record is freshness-bound. — **Reversibility:**
  reversible — controls are regenerable evidence.
- **D-04:** Preserve every failed or incomplete control run; do not relabel
  older receipts as current; do not relax a control threshold to get green.

### Version and evidence
- **D-05:** The root `.release-please-manifest.json` is the release version
  source and currently records 0.1.0 while the milestone targets v0.4.0; release
  prep must make the official version 0.4.0 and prove the tag, manifest and
  delivered artifacts agree. — **Reversibility:** costly — a wrong version or
  tag reaches the public release and its consumers.
- **D-06:** Release evidence is path-free and private where it contains media or
  local paths; only tracked source, docs and path-free receipts enter Git. The
  release workflow's exact-asset inventory, downloaded-byte verification,
  source-archive rebuild and installed-SDK consumer runs are the acceptance
  evidence.

### Decided autonomously
- [Release] Q: "Which release path?" → Selected by the user: "PR the milestone branch to main."
- [Controls] Q: "How deep?" → Selected by the user: "Fresh full re-proof with foreground routes."
- [Publication] Q: "Automatic or manual?" → Selected by the user: "Publish automatically after the checks."
- [Credentials] The release App ID variable and private key secret are configured; no new credential is requested.
- [Scope] No signing/notarization and no new platform lane; reuse the existing schema-v2 release workflow.

### Claude's Discretion
- The exact order of the control runs, the release-prep version change and the
  PR/CI timing are frozen at plan time. If a control fails, the plan fixes or
  defers it with evidence rather than weakening the control. If the release
  workflow exposes a manifest/version mismatch, the plan resolves it before the
  PR merge rather than bypassing the release checks.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Release contract
- `docs/releasing.md` — unsigned SDK/player release process, schema-v2 inventory, staging and downloaded-consumer gates.
- `.github/workflows/release.yml` — main-only trigger, Release Please, staging, three consumers, final publication.
- `release-please-config.json` — draft/force-tag configuration.
- `.release-please-manifest.json` — root version source.
- `docs/install-macos.md` — macOS arm64 player/core/info delivery.
- `docs/sdk-examples.md` — installed-SDK consumer route.

### Requirements and state
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md` — REG-01, DEL-09.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md` — Phase 15.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md` — prior phase outcomes and known limits.

### Regression controls
- `docs/frontend-continuation.md` — MSX/LB2 continuation and isolation contracts.
- `docs/native-save.md` — save/continuation evidence and source identity.
- `docs/native-state.md` — state exchange contracts.
- `tools/mvs/qualify_local_lb2.py` — bounded LB2 route/selector/audio runner.
- `tools/mvs/qualify_local_state.py` — state/continuation qualification.
- `tools/mvs/qualify_local_boot.py` — bounded MVS import/guest/frontend qualification.
- `tests/libretro/retroarch_smoke.py` — process-local frontend harness.
- `docs/rights-inventory.md`, `tests/fixture/rights-manifest.json` — rights cascade.

### CI
- `.github/workflows/ci.yml` — full matrix and regression gates.
- `CMakePresets.json` — build/test presets.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `tools/mvs/qualify_local_lb2.py` — bounded RetroArch route/selector/audio runner with strict receipt validation.
- `tools/mvs/qualify_local_state.py` — state/continuation qualification.
- `tools/mvs/qualify_local_boot.py` — MVS import/guest/frontend qualification.
- `tools/mvs/replay_route.py` — deterministic replay for route evidence.
- `tests/libretro/retroarch_smoke.py` — process-local startup, capture, audio and cleanup primitives.
- `docs/releasing.md` — the release workflow's exact contract.

### Established Patterns
- Foreground qualification runs are bounded, private, receipt-based and gated on a fresh host confirmation.
- Private media and receipts stay ignored and path-free; failed runs are preserved.
- Rights/fingerprint cascades are refreshed after any tracked source or doc change.
- Releases are bound to tested commits and exact delivered bytes; no signing.

### Integration Points
- GitHub PR/merge into protected `main`, then the `release.yml` workflow.
- Release Please manifest/config and the schema-v2 inventory.
- Private qualification wrappers under `local/qualification/phase15/`.

</code_context>

<specifics>
## Specific Ideas

- Use the existing MSX/LB2 private inputs and the established LB2/state/boot runners; do not re-admit media.
- Re-run the controls at HEAD, preserve failures, and keep receipts path-free.
- Set the release version to 0.4.0 from the root manifest and prove the tag/manifest/asset agreement before publication.
- Merge only after the full protected-branch CI is green at the current revision.

</specifics>

<deferred>
## Deferred Ideas

- Signing and notarization — out of scope; unsigned release is the established contract.
- New platform lanes or a separate player build lane — not required.
- YM2610 C rewrite and libfuturo consumer implementation — backlog/separate scope.

</deferred>

---

*Phase: 15-Regression controls and official v0.4 release*
*Context gathered: 2026-12-15*
