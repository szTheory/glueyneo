---
project: Glueyneo
kind: learning-discovery-index
updated: "2026-10-30"
tags: [emulator-development, developer-efficiency, cross-project-discovery, workflow-handoff, context-reset]
---

# Glueyneo learning discovery index

This index points to the source-linked records. Phase LEARNINGS files distinguish
verified observations, pending work and transfer limits; they do not replace
current workstream contracts. Other repositories are not automatically indexed or
modified. No external memory service is configured for this record.

| Record | Status | Search terms |
|--------|--------|--------------|
| [GN-WF-01: Plain language and checked handoffs](preparation/2026-10-30-workflow-handoff-LEARNINGS.md) | Adopted user direction; required procedure in METHODOLOGY | clear-context, fresh-chat, next-command, workflow-handoff, plain-language, saved-evidence |
| [Phase07 development efficiency](workstreams/first-playable-game/phases/07-sound-and-scenario-qualification/07-LEARNINGS.md) | Provisional; Phase07 execution incomplete | headless, shared-desktop, deterministic-replay, libretro, audio, frontend-integration, recording-stage, input-event-identity, common-input-prefix, replay-startup, query-fixture, validated-acquisition-reuse, private-manifest, source-closure, test-fixture-closure, atomic-cycle-bounds, developer-efficiency, evidence-provenance |

Cross-project candidates include separating acquisition from evaluation, exercising
real callback interfaces headlessly, delaying foreground work until its missing
claim is explicit, and preserving stage/identity boundaries. They are candidate
patterns to evaluate in sibling emulators, not proof that another core supports
identical timing, formats, APIs or hardware behavior.

For later meta-discovery, search `*LEARNINGS.md` under the selected projects root
for a common tag or stable item ID. Example (replace the quoted placeholder):

```sh
rg --hidden -n --glob '*LEARNINGS.md' --glob '!**/.git/**' \
  'developer-efficiency|deterministic-replay|GN-DEV-' '<projects-root>'
```

Preserve the phase's stable item IDs on regeneration. Add links here for future
extractions; avoid duplicating detailed lessons, private evidence or another
project's unverified implementation claims.
