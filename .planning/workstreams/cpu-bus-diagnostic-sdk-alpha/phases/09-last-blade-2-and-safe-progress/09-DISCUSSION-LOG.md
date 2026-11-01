# Phase 09: Last Blade 2 and safe progress - Discussion Log

> **Audit trail only.** Decisions are captured in `09-CONTEXT.md`; this log
> preserves the alternatives considered.

**Date:** 2026-11-01
**Phase:** 09-Last Blade 2 and safe progress
**Areas discussed:** bounded P1 fight route, representative match sound,
fresh-process progress checkpoint

---

The user selected all three areas and requested role-based subagent research,
adversarial comparison, and automatic application of coherent recommendations.
Accordingly, choices below are delegated decisions, not user-selected answers.
Three specialist reviews covered the route, restore contract, and merged-media
identity; an additional focused review considered match audio. No code changes,
tests, private game/BIOS inspection, or frontend sessions were performed.

## Bounded P1 fight route

| Option | Description | Selected |
|--------|-------------|----------|
| Controlled first exchange | Reach the first active match, demonstrate P1 movement, an attack, and release, then stop. | ✓ Agent recommendation applied |
| First round result | Continue until a KO or round-result transition. | |

**User's choice:** The user delegated the recommendation. The first controlled
exchange was selected because it satisfies the approved active-match and P1
control scope without adding an outcome requirement.

**Notes:** A fixed fighter/opponent and repeatable input sequence remain for
research and planning. No roster or stage coverage is implied.

---

## Representative match sound

| Option | Description | Selected |
|--------|-------------|----------|
| Match music only | Show sustained in-match audio during the route. | |
| Music plus one P1 action/impact sound | Capture match music and at least one P1-triggered sound, using a matched omitted-action control where practical. | ✓ Agent recommendation applied |
| Broad sound coverage | Cover multiple effects, voices, and sample banks. | |

**User's choice:** The user delegated the recommendation. Require music plus an
action-linked sound in actual RetroArch callback PCM; do not claim physical
audibility or broad sound coverage.

**Notes:** The existing MSX audio route is an oracle pattern, not Last Blade 2
evidence.

---

## Fresh-process progress checkpoint

| Option | Description | Selected |
|--------|-------------|----------|
| Menu/character-select state | Test state-file loading without proving active-match continuation. | |
| Active match after a short P1 sequence | Capture at neutral input and a completed frame, relaunch RetroArch, restore, and replay a fixed input suffix. | ✓ Agent recommendation applied |
| Later sustained mid-fight state | Add longer gameplay before capture. | |

**User's choice:** The user delegated the recommendation. Capture a meaningful
active-match position and compare subsequent guest, video, audio-callback, and
emulated-time behavior after a fresh process.

**Notes:** Historical-SRAM and preserve-current-SRAM remain separate outcomes;
periodic autosave stays disabled during state operations.

---

## Related media identity review

This was reviewed as a cross-cutting constraint under the selected scope, not
as a new capability. Keep one selected, explicitly identified Last Blade 2
revision; accept verified renamed members and unambiguous extra revisions, and
reject multiple distinct complete candidates. Do not add a revision catalogue
or choose by ZIP order or basename.

## the agent's Discretion

- Choose exact fighter/opponent, input sequence, frame/cycle bounds, and
  capture thresholds from current source and verified target metadata.
- Research the title's profile, bus/protection behavior, media extents, and
  state inventory before implementation; keep resource ceilings profile
  specific and checked.
- Use the existing C/archive/state seams where they fit; preserve MSX,
  GNFX/GNMV, state, save, and ABI contracts.

## Deferred Ideas

- Round-result/KO acceptance, full-game completion, all fighters/stages, P2,
  and a broad revision catalogue.
- Physical-audibility, original-silicon, broad platform, new durable-save, and
  generalized save-migration claims.
