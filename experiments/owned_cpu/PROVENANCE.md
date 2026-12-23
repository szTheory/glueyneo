# Owned diagnostic source and rights closure

The source manifest is the current distribution inventory. Each record identifies
exact bytes, origin, MIT notice, update owner, compilation and host-call role.
The state inventory is the current field/callback audit and binds both its
top-level and private-record core identities to the exact `cpu.c` bytes. After
reviewed CPU changes, refresh that contract with
`python3 tools/owned_cpu/inventory.py refresh-state-inventory`; this updates the
header identity and existing source-hash entries without rebuilding field
metadata. Regenerate the distribution manifest separately with
`python3 tools/owned_cpu/inventory.py refresh-manifest`, then run `check`
against the actual build closure.
Generated build products are local outputs, not generated runtime source.

Only `cpu.c` enters the owned runtime archive. It uses explicit caller allocator
and bus callbacks and standard C memory operations. Unity is test-only, pinned at
`b6763fbd9cedfacaa89e2ad9fd00d615a234e355`; its three copied source/header files
and MIT notice are retained. No imported CPU, Musashi generator, FPU or SoftFloat
enters this closure. Mechanical source checks are bounded and require independent
review; they are not a complete C parser or a hardware-equivalence proof.

The original MIT guest recipe is `tests/cpu/guest_fixture.c`. Its two four-byte
big-endian stores are `0000000a` and `00000010`; the manifest records their output
digests and recipe identity. No commercial ROM, BIOS, private capture or manual
bytes are distributed. Original test expectations and boundary cases are grounded
in the Motorola/NXP manuals cited with revision, date, sections and limitations
in `ORACLE.md` and `CONTRACT.md`. Instruction shifts, widths and sign extension
use the existing manual-derived semantics boundaries under UBSan.

Musashi and MAME comparison receipts remain historical. SingleStepTests m68000
is generated from MAME; Rocket68 describes Musashi and that corpus as test inputs.
Agreement within this ancestry cannot establish independent hardware truth.
The pinned MIT `SingleStepTests/m68000` subset under
`third_party/singlestep-m68000/` (commit
`64b253116a3de04aaac4346c43680960dc9b67e5`) is a test-only comparison input.
It is not a runtime dependency, an installed-SDK input or a release-archive
input, and no test or CI job fetches it over the network. Its per-file hashes
and selected file set are in `third_party/singlestep-m68000/PROVENANCE.md`; the
harness and exclusions are documented in `docs/testing.md`. The comparison is
MAME-derived: agreement locates disagreements with that model and is not
physical hardware truth.

The pinned Musashi candidate at
`313ebf1bd9f4d0d93341eb5ce21fd8a119e9dbdd` is also a test-only comparison
input. `tests/owned_cpu/musashi_differential.c` builds a separate
non-sanitized executable with its own copies of the owned core, the adapter and
the Musashi core, compares one instruction at a time, and is never linked into
`libglueyneo`, the installed SDK or a release artifact. Its closure, expected
symbols, sanitizer absence and runtime independence are checked by
`tools/owned_cpu/differential_audit.py`. The evidence class is the same:
Musashi-derived comparison; agreement locates a disagreement with that
implementation and is not physical hardware truth. Its pin, compared fields,
explicit exclusions and measured run are documented in `docs/testing.md`.

No physical silicon capture, full instruction-set, board timing, public ABI,
durable-save, gameplay-performance or additional-platform claim is made.

Derived acceptance records, ledger and independent review are excluded from the
source manifest to avoid recursive digests. The collector separately binds these
evidence identities. Build caches, executables and logs remain ignored local
products; their digests and sanitized observations are recorded in run receipts.
