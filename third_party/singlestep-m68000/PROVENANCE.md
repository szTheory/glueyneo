# SingleStepTests m68000 test-only comparison fixture

Official source: https://github.com/SingleStepTests/m68000
Pin: `64b253116a3de04aaac4346c43680960dc9b67e5` (2024-08-01).
License: MIT, Copyright (c) 2024 SingleStepTests. The verbatim notice is
retained in `third_party/singlestep-m68000/LICENSE`.

This directory is a bounded, test-only subset. Only the nine named `v1`
`.json.bin` files below, the upstream `decode.py` format reference and the
license are vendored; no other corpus file is copied. The upstream `decode.py`
is retained verbatim as the pinned format reference and provenance. It is not
executed by the test suite; `tools/owned_cpu/singlestep.py` implements its own
bounded in-memory reader for the same binary format.

The corpus is MAME-derived: the upstream SingleStepTests m68000 vectors are
generated from a MAME 68000 model. Agreement with this fixture can locate a
disagreement between the owned core and that model, but it is not physical
hardware truth and cannot establish silicon behavior. See
`experiments/owned_cpu/PROVENANCE.md`, `tests/owned_cpu/ORACLE.md` and
`docs/testing.md` for the evidence class and limits.

The fixture is publication-scanned but is not an input to the release source
archive, the installed SDK, or any runtime closure. No test or CI job fetches
it over the network.

## Vendored files

Every file below is byte-identical to the named upstream path at the pin. The
SHA-256 and byte count bind the exact copied bytes.

| Upstream path | Local path | Bytes | SHA-256 |
|---|---|---:|---|
| `LICENSE` | `LICENSE` | 1072 | `9b9e332ee11019f131e945d40e20ab0c48b52921754dc03fe62cc85b579e6c61` |
| `decode.py` | `decode.py` | 3937 | `ff1302cd475840765c5afa86563c90c42bce47a6684c208b7f2df1efed1e827b` |
| `v1/MOVE.b.json.bin` | `v1/MOVE.b.json.bin` | 1025934 | `b4400d361e6ef1f6dada70c613e95039161ad8142dfcb64b5cfa27bd5ee24959` |
| `v1/MOVE.w.json.bin` | `v1/MOVE.w.json.bin` | 1464661 | `11c25e839789cb3902d12c0901b707fc5d039008424013375a03d6216efdf653` |
| `v1/MOVE.l.json.bin` | `v1/MOVE.l.json.bin` | 1516956 | `5b3c5b8de96ca76bfc2b12033541f31048d12a17172f6f286f59314450e8cc15` |
| `v1/TST.b.json.bin` | `v1/TST.b.json.bin` | 893652 | `289681ae49b0a58b412663488c288bade03748638399aeeb4ed8fdd64d17dc2d` |
| `v1/CLR.b.json.bin` | `v1/CLR.b.json.bin` | 944546 | `7f6d569ed57b5bf3e57e422802bb256884f2290e641ca5e6279376e5ee23170c` |
| `v1/BCHG.json.bin` | `v1/BCHG.json.bin` | 964311 | `a5508b0dda62f57553e7d4d7a4cb6fd2cf1f16c27d8beb883a6978853ed3a285` |
| `v1/BTST.json.bin` | `v1/BTST.json.bin` | 917582 | `085509a4341a447a3b9c83ffd73bda15402ddb409e30e875e507a290ac32b074` |
| `v1/BCLR.json.bin` | `v1/BCLR.json.bin` | 963490 | `2a5ce0b7e656a74c4bf4eb6cf0bf52cf00a3717b34d853cd563545047853902f` |
| `v1/BSET.json.bin` | `v1/BSET.json.bin` | 967851 | `90249455984d1b9fe03f85f4739a7535142653084b472fa8c17246aebdf57bab` |

The selected files cover the Phase 25 instruction families (MOVE, TST, CLR and
the four static/dynamic bit operations) and their immediate neighbors. The
private MVS corpus is unrelated and is not part of this fixture.

## Maintenance

Re-vendoring requires an explicit revision bump, replacement of every file in
one operation, and regeneration of the SHA-256 table and rights-inventory rows
in `docs/rights-inventory.md`. Do not edit a vendored byte in place.
