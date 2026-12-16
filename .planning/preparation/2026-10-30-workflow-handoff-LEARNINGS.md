---
project: Glueyneo
date: "2026-10-30"
kind: lessons-learned
status: adopted
tags: [workflow-handoff, clear-context, fresh-chat, plain-language, saved-evidence]
---

# GN-WF-01 — A next command needs a checked handoff

## What happened

The Phase 05 closing message said "after your continuation" and gave the next
OpenGSD command. The user had to ask what that meant. Explaining it as waiting
for "go ahead" still failed to say whether they could clear the chat first,
or whether the next agent would lose important information.

## Lesson

A software engineer needs a concrete result and a reliable next action.
Workflow jargon and an extra approval phrase add uncertainty. The pause is
useful only when the work is saved well enough to review, change models, or
start a fresh chat without reconstructing the previous conversation.

The user explicitly requested this as a lasting lesson. The required checks
and closing-message example live in the single current procedure:
[METHODOLOGY — Workflow handoffs](../METHODOLOGY.md#workflow-handoffs).
AGENTS.md points to that procedure at every workflow boundary.

## What counts as applying it

Before recommending a context reset, read the saved state and required
evidence, check the installed command resolves the intended phase/workstream,
and save any missing decisions or unfinished work. Explain the command's
purpose and explicitly say whether clearing context is safe. The next command
itself is enough to start the next step in a fresh chat.

For this incident, Phase 05's repairs, failed runs, passing results, review,
current goal report, local evidence paths/hashes and next command are recorded
under the CPU/bus SDK workstream. Its STATE.md is the entry point. This does
not qualify another checkout where the ignored local evidence is absent.

## Revisit trigger

If a fresh agent cannot recover a decision, result, blocker or next action
from the saved files, repair the missing record and the handoff procedure.
Do not make the user repeat the conversation to fill the gap.
