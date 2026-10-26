# Deferred items — Phase 04

- Full `sdk-debug` configure reports `planning_security_register_consistency` as not registered because `.planning/workstreams/first-playable-game` is absent. This check was outside plan 04-01's diagnostic tracer scope and did not run in CTest; the same warning recurred in plan 04-03, and the shared config was preserved. Reconcile its workstream path in the workflow/configuration that owns it.
