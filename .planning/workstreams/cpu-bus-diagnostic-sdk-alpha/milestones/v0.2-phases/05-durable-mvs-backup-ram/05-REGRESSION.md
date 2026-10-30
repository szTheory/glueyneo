# Phase 05 current regression gate — 2026-10-30

The installed regression gate used the configured one-shot command
`ctest --preset owned-debug`, timeout 600 seconds and existing two-worker
bound, after `cmake --preset owned-debug` and `cmake --build --preset owned-debug`.
All 119/119 tests passed in 473.86 seconds at source-identical
`f7d9df40`. It covers the prior Phase 04 suites and current CTest inventory,
including save barriers, original guest/process checks, native state, board
partitions, libretro contracts, installed consumers and qualification controls.

Raw log: ignored `build/phase05-resume-regression.log`.
SHA-256: `a684fd9fa4630d9ecf4ab8d0654f14071922a5fcfd951e4f22631b8dcb5185d9`.
Prior-phase test references were collected from the Phase 04 goal report into
the installed GSD handoff; the explicit configured CTest command selects the
full registered suite. No criterion, timeout, assertion or platform gate was
relaxed. This current aggregate is separate from all preserved earlier failed
aggregates and targeted repairs; it does not rewrite their outcomes.

Standalone `python3 tools/verify_playable.py --check-docs` also passes after
current rights refresh and immutable-origin validation. No hosted CI run was
started; hosted timings and runner-minutes remain unavailable.
