---
status: verifying
trigger: Independent native comparisons overlap the bounded live importer
created: 2026-11-12
updated: 2026-11-12
audit_acknowledged:
  milestone: v0.3
  at: 2026-12-12
  status: verifying
---

## Finding

At source `5f6bbbdc`, independent startup reconstruction runs while the
importer is ordinarily paused. Independent suffix reconstruction and full
comparisons run after post-suffix save recovery and before quit. Neither helper
controls the frontend. Ordinary pause permits cached redraws to spend its frame
allowance; after recovery the guest can execute neutral frames. Native loading
and comparison time therefore unnecessarily overlaps fixed live budgets.

This is a source-ordering hazard. No actual importer failure is attributed to
it, and current helper duration is unmeasured. An older long-prefix native
measurement does not predict the duration of these shorter helpers.

## Repair and constraints

Record the actual startup, restore, effective-policy and post-suffix states,
startup masks, collector records and four-frame raw observations while live.
Quit, reap, require zero exit, positively confirm death and an empty frontend
set, and complete owned cleanup. Then reconstruct independent startup and
historical/hybrid suffix histories and perform full comparisons. Every existing
acceptance check remains before CLI success. Deferred failures preserve the
importer log.

No runtime/native code, protocol, guest input, frame/deadline/tail limit,
pause/save/replay semantics, dependency, public format or permission changes.
Expected histories still derive from independently known seeds and replay;
measured subject snapshots do not become oracle inputs. Exporter ordering is
unchanged. No frontend or private native run occurred during this repair.

## Development evidence

Ignored detailed records:

- `build/phase09/importer-critical-path-audit.md`: read-only ordering and pinned
  frontend source review, with uncertainty and the bounded repair proposal.
- `build/phase09/importer-ordering-repair.md`: real-transaction synthetic
  regression, preserved failed attempts and frozen source identities.
- `build/phase09/importer-ordering-controls-final/results.json`: isolated
  startup/suffix ordering reversions fail; repaired ordering passes. Hostile
  callbacks model cached-frame exhaustion or nine neutral tail rows only when
  invoked while live. No actual native process is used.

Lifecycle failures prevent deferred work. Post-exit state, raw output, input,
cycle and count mismatches still reject and retain failure evidence. Tail
boundaries zero, one and eight pass; nine rejects in both policy models.
The full affected smoke/LB2 Python suites pass after the final source and fake
updates. Three older protocol fakes now model multiple actual save markers and
stop at quit; the report maps each original protected assertion to its retained
or strengthened assertion. Their earlier failures remain recorded.

## Remaining work

Independent delta review is clean at the frozen source identities; report:
`build/phase09/importer-ordering-independent-review.md`. Source/provenance
freeze, current native witness identity refresh and genuinely fresh manifests
precede actual acquisition.
Compatibility, route/audio, continuation and both SRAM policies must then pass
their original checks and strict validators. Offline evidence establishes only
harness behavior. Plan 09-05, FRONT-04 and Phase 09 remain incomplete.
Root continues within the authorized autonomous run; no user action is needed.
