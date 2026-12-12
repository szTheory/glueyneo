# Phase 08 same-loader CPU repair

Date: 2026-11-10. Development repair complete for the bounded headless
diagnostic below; Task 08-06-02 and Phase 08 acceptance remain incomplete.

## Result and limits

An owner-only throwaway C libretro host loaded the exact supplied game ZIP
and an isolated copy of the supplied BIOS through the existing libretro
loader. It drove a neutral prefix without RetroArch, desktop input or an OS
permission change. The final fresh run completed 3,600 video callbacks and
input polls in 73.22 seconds, within the unchanged 120-second bound, without
a guest fault. It delivered 2,919,628 audio frames; that count is not a sound
quality or semantic qualification.

This is a loader/core development diagnostic, not the frozen scripted
frontend campaign. Scene, causal input, sound, RSS, notification, recovery,
fresh-process continuation and release requirements are not promoted.

## Repairs and automated evidence

Commit `5a4fcae5` adds only the reached legal forms:

- `TST.W (xxx).W`: signed absolute-short address, word flags, 12 clocks and
  odd-address exception handling before the operand read.
- `BCHG Dm,Dn`: modulo-32 selection, original-bit Z, register alias handling
  and the documented 8-clock maximum used by the bounded model.
- `ABCD -(Ay),-(Ax)`: source-then-destination predecrement, A7 byte alignment,
  decimal correction, sticky Z and X/C, defined host-fault commit points and
  18 clocks. Undefined N/V retain the existing deterministic policy; invalid
  BCD digits and hardware-exact bus chronology are not qualified.
- `TST.L (An)`: ordered aligned word reads, long flags, 12 clocks and the
  odd-address boundary. Neighboring unimplemented forms remain explicit.

Synthetic regressions in `tests/owned_cpu/test_semantics.c` exercise register
combinations, value boundaries, addressing, flags, timing and relevant fault
boundaries. `tests/owned_cpu/ORACLE.md` cites the NXP/Motorola primary manuals.
Independent read-only reviews found no substantive correctness issue in the
four additions. The final root verification rebuilt the isolated semantics
target with no outstanding work and ran
`ctest --preset owned-debug-isolated -R '^owned_cpu_semantics$' --output-on-failure`:
the selected test passed in 0.06 seconds. The scoped diff check passed.

The first long-indirect test accidentally cleared reset vectors after CPU
creation. Its 16-cycle result was preserved as a fixture failure; the
manual-derived 12-cycle expectation was retained. The corrected fixture
creates and destroys an instance after each memory clear and passes. No
expectation was relaxed to match the failed result.

## Preserved private evidence and build safety

Raw media, fault coordinates and process logs remain ignored. Success and
failure roots are under `build/phase08-06/headless-zip-fault-*`; the final
success is `headless-zip-fault-b27c0be434a84d9dbe2b102253fba923` with
`result.log` and `diagnostic-summary.md`. Earlier fresh runs stopped after
957, 1,067, 1,113 and 1,799 callbacks. Their failures remain unchanged.
The successful binary was built from the reviewed working-tree code before
the CPU repair commit; it is not a post-commit package qualification.

The first CPU-only semantics build used `build/owned-debug`; it did not build
a frontend target. Subsequent builds use `owned-debug-isolated` or
`local-frontend-observations`. Before/after preflights and independent rehashes
confirm the pinned Phase 09 frontend cores and media remain unchanged. Root
repeated the no-launch pin preflight before and after its final isolated check.

The existing opt-in observation core also gained private first-fault logging.
Its CTest-selected build-gate regression and independent review pass; default
production builds keep that option off. That separate build/test change remains
in the working tree while the input-transport repair settles.

## Continuing work

The agent process cannot post desktop keyboard events. The existing Phase 08
initial action trace still requires that path; later control replays alone
already use process-local input. A separate executor is implementing and
checking an equivalent initial frozen-schedule path without OS input. It must
retain exact observed input, ten separate cold frontend cases, audio controls,
caps, privacy and recovery predicates. No actual frontend campaign has run in
this autonomous session.

Phase 09 has a fresh strictly validated helper-source manifest and settings
overlay, with original pins preserved. After shared helper/source edits and
commits settle, refresh and publicly probe the isolated native witness metadata
before its fresh compatibility/importer/suffix run. Keep foreground-free
acceptance separate from activation-assisted diagnostics. No user action is
needed while these authorized repairs continue.
