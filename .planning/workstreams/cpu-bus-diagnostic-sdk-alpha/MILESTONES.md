# Milestones: Glueyneo

## v0.2 Playable continuation and durable saves (Shipped: 2026-10-30)

**Delivered:** Accepted native continuation and durable MVS SRAM, pinned actual RetroArch policies, runnable installed examples and source-bound SDK delivery. Public SDK v0.2.3 retains its immutable source/artifact identity.

**Closeout type:** `override_closeout`, explicitly approved by the user on 2026-10-30. **Known audit debt:** ten accepted nonblocking items. **Known verification overrides:** 5 newly acknowledged, 0 carried forward from a prior close (see [STATE.md Deferred Items](STATE.md#deferred-items)). All four phase gates pass; no unsatisfied requirement or phase-verification override.

**Phases completed:** 04–07; **29 plans / 63 tasks**. Final executed plan: **07-09**. The installed archive rollup reports 55 tasks; plan XML and SUMMARY metrics independently establish 63. Historical summaries remain unchanged.

**Key accomplishments:**

- Captured/restored the bounded native machine across independent instances and fresh processes, with exact future guest/video/PCM/time observations and independent compatibility identities.
- Added bounded nested state validation, staged atomic restore, hostile-input controls and swept allocation-failure evidence.
- Retained guest-written MVS SRAM across fresh processes with nonrewinding ACK ownership and a measured ordered Darwin/APFS host protocol.
- Exercised actual pinned RetroArch state restore, both SRAM policies, Undo Load, normal-exit writeback and a separate periodic-save route.
- Shipped runnable relocated static/shared examples; repaired evidence object-row rejection and installed sanitizer runtime linkage; delivered protected source-bound SDK v0.2.3.

**Stats:** Four phases, 29 plans, 63 tasks; five elapsed days, 2026-10-25 → 2026-10-30. The local `v0.1..` pre-closeout envelope contains 567 commits and 374 changed files (91,188 insertions / 922 deletions), including planning and delivery work; it is not isolated runtime churn. Local owned C/header inventory: 21,689 physical lines in 11 tracked files. [Exact accounting](milestones/v0.2-CLOSEOUT.md#plan-task-and-history-accounting).

**Debt and limits:** [Ten dispositions](milestones/v0.2-CLOSEOUT.md#debt-disposition). Native exchange is one Darwin arm64 Debug/Release pair; host durability is the tested local Darwin/APFS process protocol; actual frontend evidence is pinned RetroArch 1.22.2 macOS arm64. Physical power loss, broad hardware/game/platform support and performance remain unqualified.

**What's next:** `$gsd-new-milestone --ws cpu-bus-diagnostic-sdk-alpha` selects fresh scope and requirements after the user continues. No new milestone or phase allocated here.

[Roadmap](milestones/v0.2-ROADMAP.md) · [Requirements](milestones/v0.2-REQUIREMENTS.md) · [Audit](milestones/v0.2-MILESTONE-AUDIT.md) · [Closeout](milestones/v0.2-CLOSEOUT.md).

---

## v0.1 CPU/bus diagnostic SDK alpha (Shipped: 2026-10-25)

**Delivered:** An offline installable C diagnostic SDK, headless runner and qualified unsigned distribution; public package v0.2.1 is bound to `fdc241e0f554d61c7a270cad141fd51c2aa2b334`.

**Closeout type:** `override_closeout`, explicitly authorized by the user on 2026-10-25. Known audit debt: **6 accepted items**, none silently repaired. Known verification overrides: **2 stale phase projections**, **0 newly acknowledged scanner items**, **0 carried forward**. See [closeout](milestones/v0.1-CLOSEOUT.md).

**Phases:** 01–03, complete at recorded acceptance identities. **Plans:** 40 summaries; 39 execution-complete plus answered, incomplete checkpoint 01-17. **Recorded tasks:** 95 allocations (93 on execution-complete plans, 2 on checkpoint 01-17); the CLI's 52-task rollup is incomplete.

**Key accomplishments:**

- Admitted the owned C17 68000 backend for the bounded diagnostic subset, retaining rejected Musashi history, exact 0x4AFC exclusion and unknown original-silicon saved PC.
- Ran the original two-scenario CPU/bus diagnostic through an opaque native API and headless runner, with transactional media ownership, bounded progress and independent-instance evidence.
- Delivered offline static/shared CMake packages with relocated C/C++ consumers and compiled ownership, recovery and capability guides.
- Retained source-bound boundary, mutation, sanitizer and diagnostic-cost evidence with explicit failures, unsupported outcomes and oracle limits.
- Qualified protected exact-head review/CI and App-driven draft recovery, retries, downloaded-byte consumers and unsigned v0.2.1 publication at its exact public source.

**Stats:** 24 elapsed days, 2026-10-01 → 2026-10-25. The inclusive local Git envelope has 2,170 commits and 906 changed files; it includes later gameplay/planning work and cannot be claimed as SDK-only churn. Local owned C/header inventory: 17,852 lines / 11 files, also including later work. [Accounting and exact range](milestones/v0.1-CLOSEOUT.md#plan-task-and-history-accounting).

**Known gaps / debt:** AUD-01 frozen trace prose, AUD-02 null evidence rows, AUD-03 sanitizer static-package linkage, AUD-04 runner labels, AUD-05 summary metadata, AUD-06 current-tree fingerprint/source identities. [Dispositions](milestones/v0.1-CLOSEOUT.md#debt-disposition). No unsatisfied v1 requirement was established at the recorded acceptance identities.

**What's next:** Fresh requirements for a new milestone; consider continuation/persistence and bounded evidence/package debt. First Playable Game already completed separately. No next phase or version is assigned.

[Roadmap archive](milestones/v0.1-ROADMAP.md) · [Requirements archive](milestones/v0.1-REQUIREMENTS.md) · [Audit](milestones/v0.1-MILESTONE-AUDIT.md)
