# Phase 04 Plan 04-06 resource-bound repair

Date: 2026-10-26. In-scope repair after all eight plans executed; this is not
a new phase/plan or a phase acceptance verdict. The original partial
[04-VALIDATION.md](04-VALIDATION.md) is preserved for independent recheck.

## Finding and decision

STATE-03 / 04-06-02 had measured the two Z80 and 38 YM allocation sites, but
omitted aggregate stack guest staging and deterministic per-import work.
No runtime defect was reported. Source inspection confirms both admitted
profiles already use fixed shapes and exact trusted lengths before staging.

The selected repair exposes component `sizeof` bounds privately, counts each
entered fixed restore stage once with conservative schema/bulk-byte charges,
and checks actual component requested peaks and YM span consumption. The
strongest alternative was introducing an allocator/work-limiter framework;
that would add machinery without a guest-controlled allocation/loop to limit.
No public API, serializer bytes, acceptance precedence, emulated time, imported
dependency source, media scope or host services changed. A pre-existing test
assertion that printed a retained address now reports boolean equality.

## Derived bounds and units

The authoritative equations and complete loop/constructor inventory are in
[native-state.md](../../../../../docs/native-state.md#per-import-derived-bounds).
The named Darwin arm64 / AppleClang 21.0.0.21000101 Debug build reports:

| Resource | Diagnostic | MVS MSX |
| --- | ---: | ---: |
| Exact input bytes | 4,336 | 224,113 |
| Conservative stack guest/visitor object bytes | 4,576 | 6,353 |
| Requested heap graph bytes | 0 | 6,840 |
| Conservative aggregate staging object bytes | 4,576 | 13,193 |
| Schema/bulk-byte work charges per import | 9,152 | 253,099 |
| Nonrepeatable fixed stages per import | 4 | 9 |
| Public entry-guard invocations | 1 | 1 |
| C / C++ allocation attempts | 0 / 0 | 2 / 38 |

The storage sum includes CPU decode **and** CPU apply's second guest copy;
board/protocol and sound RAM/filter arrays; Z80 decoder guest copies; the YM
clock/latch copies and span reader; both Z80 heap objects; the YM candidate,
six FM channels, 24 FM operators, six ADPCM-A channels and one ADPCM-B channel.
Measured requested-byte peaks are 208 C and 6,632 C++ bytes, exactly their
derived graph sizes, with no import vector. Some summed stack objects do not
coexist, so their sum is a conservative guest-storage envelope.

One schema/bulk-byte unit reserves one byte in a whole admitted wire pass or
bulk-object initialization/copy. Early failure still receives the full stage
charge. The byte total is a conservative **charge**, not observed machine
instructions, exact memory-bus traffic, elapsed time or a deadline. Each fixed
stage contains only the explicitly inventoried bounded loops/scalar work.
Independent allocation-point and consumed-span measurements check actual
constructor and reader work. The source proof establishes one traversal and
one fixed constructor graph, even for semantic failure followed by unwind.
There is no recursion, guest execution, media rehash or imported-count loop
outside checked fixed extents. The entry guard precedes charged stages: at
most two scans of eight loaded regions plus ten fixed owner ranges per scan
(36 comparisons); it never inspects region contents. Early rejection may have
no byte charge but still has this fixed prefix allowance. Every fallible
operation precedes commit;
CPU apply validates before writing, followed by retained-memory copies/swaps
and fixed destruction with no rejection path.

These are requested **staging object** bounds, not total native-stack or
process-memory limits. They exclude already-loaded instances/media, caller
transfer buffers, allocator metadata/size classes, exception runtime storage,
compiler frames/spills/alignment and small fixed parser/cache-map bookkeeping.
Those costs and RSS remain unmeasured. Schema/constructor or toolchain/layout
changes require deriving and rechecking the bound; no broad platform claim is
made. The fixed MVS schemas make media size irrelevant to restore iteration
counts; new profiles do not inherit this proof.

## Executed evidence

- Focused initial Debug `sdk_state_tracer`, `sdk_state_hostile`,
  `sdk_state_oom`: 3/3, followed by the strengthened malformed-peak checks:
  3/3 again in 6.57 seconds.
- `python3 tools/verify_sdk.py --suite state`: **13/13, 2,372 assertions**,
  final repeat **37.32 seconds** after both Debug and Release were rebuilt
  (initial passing run: 39.91 seconds). Includes fresh
  process and bidirectional configuration exchange, complete future outputs,
  nested validator/omission controls, hostile imports and all-site OOM.
- ASan+UBSan affected checks (`sdk_state_tracer`, `sdk_state_hostile`,
  `sdk_state_oom`, `sdk_state_continuation`, `sdk_state_isolation`): **5/5**,
  final source **26.85 seconds**, zero sanitizer findings (initial run also
  passed 5/5 in 31.07 seconds).
- TSan different-instance state isolation: **1/1**, final source 10.13 seconds.
- Full Debug regression suite: **74/74**, 293.21 seconds, including the repaired
  `qualification_runner` (161.04 seconds, 184 Python cases), chip admission,
  source/host closure, hostile/OOM, packages, fresh-process and configuration
  exchange checks.
- `python3 tests/chips/check_z80_source.py`: pass; unchanged pinned decoder
  closure and GZ80 schema. YM source/admission is covered by full CTest.
- `git diff --check`: pass. Scoped repair content scan: 15 files, 803,051 bytes,
  zero findings; current repository rights inventory: 94 items, pass. These
  bounded detector checks do not prove absence of all sensitive content or
  independently establish legal rights.

The hostile corpus measures actual C/C++ requested peaks for all 32 existing
early/late outer and nested malformed recipes; every import checks stage,
byte-charge and YM consumed-span bounds. Every C/C++ OOM point is checked
against derived graph/aggregate bounds and retains its existing future
continuation, peer, fault-recovery and retained-owner witnesses. Success
requires the full charge and all nine stages, exact component peaks and the
derived 38-constructor count. Diagnostic success/truncation/format rejection
check its zero-heap and stack/byte/stage budget. No lifetime counters exist.

## Negative control and preserved failures

An intentional missing-YM-work mutant replaced only its work charge with
zero. The OOM regression failed at
`sdk.state.resources.full-success-byte-charge`: expected 253,099, observed
238,649. Restoring the charge and rebuilding passed the focused and state
suites. This directly checks the accounting rather than accepting a quiet
counter. No behavioral deletion or weakened acceptance assertion is present.
Stryker is not configured for this C/C++ project; this bounded manual mutant
provides the relevant negative control.

The first full state-entrypoint attempt failed 1/13 at source-freshness during
ongoing source/test edits; an isolated exchange retry confirmed the same
freshness rejection while future output hashes matched. Both failures remain
in ignored build `state-exchange-failures` receipts. Rebuilding both named
configurations after the final source edit passed the unchanged freshness
gate; neither output goldens nor acceptance checks were relaxed. An attempted
direct `check_ym2610.py` call lacked its required subcommand (usage error);
the registered admission test supplies the supported invocation.

The first full Debug attempt exposed six stale current rights source pins in
`qualification_runner`: 184 Python cases, two failures/four errors. These were
unchanged by the resource repair. The parent explicitly authorized source-bound
reconciliation within the execute step. Every replacement pin was selected
from existing history and checked against the recorded/current SHA-256; no
fixture bytes, rights grant, expected digest or old commit changed:

| Files | Immutable commit containing exact bytes |
| --- | --- |
| `tests/fixture/ORACLE.md`, `tests/fixture/rights-manifest.json` | `ec63a04be767b950ed7bcb33cef80e75c01e816c` |
| `tests/chips/check_ym2610.py` | `fcf54e73abd4b396044ae38bb657483df73e471a` |
| `tests/chips/check_z80_source.py`, `tests/chips/test_z80.c` | `4319f727fbd0284b0004957b19d0c2cbc5dc073a` |
| `tests/mvs/test_mvs.c` | `fc9ba641c4efee322fd0c335f8f0f8eb4ab6fa3f` |

The fresh `rights_revision_errors` result is empty (zero errors). The initial
fixture-header assertion-macro edit also triggered its pinned-source digest
guard; moving the helper into the existing private test seam restored that
fixture header byte-for-byte. Two interim full invocations were interrupted
to avoid continuing against known stale/moving acceptance evidence; they are
not reported as completed suites. The original failed qualification output
remains in ignored local logs. The final required full suite is recorded above.
The separate full reachable-history content scan still rejects at its existing
512 MiB total-byte cap; that cap was not raised, suppressed or counted as pass.

No private scene was rerun: this repair changes resource evidence and test
output only. Existing source-bound private continuation is historical and
not requalified by these public runs. Phase/requirement status and the partial
audit remain unchanged pending the parent's independent Nyquist/security/code
review and phase-goal verdict.
