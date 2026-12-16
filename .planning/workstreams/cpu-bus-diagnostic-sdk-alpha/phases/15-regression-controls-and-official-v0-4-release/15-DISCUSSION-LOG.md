# Phase 15: Regression controls and official v0.4 release - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-12-15
**Phase:** 15-Regression controls and official v0.4 release
**Areas discussed:** Release path, Controls depth, Publication

---

## Release path

| Option | Description | Selected |
|--------|-------------|----------|
| PR branch to main | Protected-branch PR from milestone/broad-mvs-compat to main, full CI, merge, Release Please + release workflow | ✓ |
| Stage from the milestone branch | Build/stage without merging; requires changing the main-only release workflow guard | |

**User's choice:** PR branch to main.
**Notes:** The milestone branch is based on phase 03 and 3,358 commits ahead of origin/main; the release workflow runs only on main pushes.

---

## Controls depth

| Option | Description | Selected |
|--------|-------------|----------|
| Fresh full re-proof | Re-run MSX/LB2 routes with foreground RetroArch plus state/continuation/isolation at HEAD, with a fresh host confirmation | ✓ |
| Re-verify receipts + automated gates | Re-verify existing private route receipts and rerun only the automated suites; no foreground | |

**User's choice:** Fresh full re-proof.
**Notes:** Foreground runs remain gated on a fresh host-availability confirmation and preserve failures.

---

## Publication

| Option | Description | Selected |
|--------|-------------|----------|
| Publish automatically | Release workflow publishes the verified draft after staging and the three downloaded-consumer jobs pass; unsigned | ✓ |
| Stage draft, pause | Run all checks and leave the verified draft for manual publication | |

**User's choice:** Publish automatically.
**Notes:** Schema-v2 ten-asset inventory; no signing or notarization.

---

## Claude's Discretion

- Exact control-run order, release-prep version change and PR/CI timing are frozen at plan time.
- If a control fails, fix or defer it with evidence rather than weakening the control.

## Deferred Ideas

- Signing/notarization.
- New platform lanes or a separate player build lane.
- YM2610 C rewrite and libfuturo consumer implementation.
