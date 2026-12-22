# Pinned MAME metadata provenance

This directory vendors the immutable public MAME metadata used to generate the
versioned MVS corpus manifests and the `GNSET` catalog. It contains no game
ROMs, BIOS images, private saves or local paths.

## Pin

- Upstream project: MAME (`https://github.com/mamedev/mame`)
- Revision: `31e52312c59e4d60d70235118bcbccd220f5232e`

## Files

| Repository path | Upstream path | Bytes | SHA-256 | License |
|---|---|---:|---|---|
| `corpus/source/mame-31e52312/hash/neogeo.xml` | `hash/neogeo.xml` | 861653 | `7a5336c9d4f337f2cc41a1171ac2a5fa9464662e59b2c1d1133bdbc27fe42402` | CC0-1.0 |
| `corpus/source/mame-31e52312/neogeo-shared-rows.txt` | `src/mame/snk/neogeo.cpp` (declaration extraction) | 4997 | `2b632bcbe9b3c7ebf75705cd59c8272acf1485613a10d99080cbbcc87f61cd76` | BSD-3-Clause |
| `corpus/source/mame-31e52312/prot_cmc.cpp` | `src/devices/bus/neogeo/prot_cmc.cpp` | 42245 | `f6b618e70a1e6dcdcbbed1ee9c3fbc352dd195a895baf2fbb2e22ee413e3bf84` | BSD-3-Clause |
| `corpus/source/mame-31e52312/prot_cmc.h` | `src/devices/bus/neogeo/prot_cmc.h` | 2432 | `928fdf1f6c546d57dd3f69b6bf02d413ba6d95f84dba442b65a66321bdcf29ca` | BSD-3-Clause |
| `corpus/source/mame-31e52312/cmc.cpp` | `src/devices/bus/neogeo/cmc.cpp` | 10495 | `f45fc473278ca055cd606cc6f45776096d2dec8f06a35812ec5b82d0e7878e4f` | BSD-3-Clause |
| `corpus/source/mame-31e52312/cmc.h` | `src/devices/bus/neogeo/cmc.h` | 7587 | `8b0a7afc0576dd47c7f62d84a54c69c7f1925e5c9ad6576d2f11f6b3ebd0a6dd` | BSD-3-Clause |
| `corpus/source/mame-31e52312/BSD-3-Clause.txt` | `docs/legal/BSD-3-Clause` | 1481 | `a27554938d3dd6569931e5e18b93214a57f47bc1bb8b75fc32fdd18abe042a07` | BSD-3-Clause |

The pinned full `src/mame/snk/neogeo.cpp` is 795545 bytes with SHA-256
`77324df687d4cf49c6874a9f83d6253a69f7db59404b878a51685850207afc97`; it is not
tracked. `tools/mvs/make_corpus.py` records the extraction's own byte count and
SHA-256 above and asserts both before generation, so a hand edit to the
extraction fails closed rather than changing the shared member identities.

`neogeo-shared-rows.txt` is a verbatim extraction of the `NEOGEO_BIOS`,
`NEO_BIOS_AUDIO_128K` and `ROM_Y_ZOOM` declarations from the pinned
`src/mame/snk/neogeo.cpp` (lines 2253-2293, 2304-2310 and 2368-2370). The full
file contains an upstream author contact address that this repository's
`private-identity` publication rule rejects, so only the declarations are
tracked. The extraction retains no author line and no local path.

The full `hash/neogeo.xml` is copied verbatim, byte for byte, without
reformatting or re-serialization. It has 307 `software` entries and encodes each
cartridge member's `loadflag`, `offset`, `size`, `crc` and `sha1`.

The five CMC files are copied verbatim, byte for byte, from the pinned revision.
`prot_cmc.cpp` and `prot_cmc.h` are the algorithm, table and key source for the
reimplemented host CMC module. `cmc.cpp` and `cmc.h` are call-order provenance:
they show that Sengoku 3 decrypts the sprite region with the CMC42 tables before
generating the fixed layer from that region's tail. `BSD-3-Clause.txt` retains
the upstream license text. The reimplemented runtime module keeps the MAME
copyright-holder line and points at this file; MAME is not linked as a
dependency.

None of these files grants redistribution rights for game media, BIOS images,
captures or saves. A hash identifies bytes; it does not establish
redistribution permission.

## Regeneration

The snapshot is reproducible from a local MAME checkout at the pin:

```sh
python3 tools/mvs/make_corpus.py extract-source \
  --from-upstream /path/to/mame \
  --out corpus/source/mame-31e52312
```

`extract-source` asserts both full-file SHA-256 digests before writing anything
and never fetches from the network. It is a development command; CI reads only
the tracked snapshot.

## Rights boundary

The XML is released under CC0-1.0 and the `.cpp` under BSD-3-Clause. These are
metadata licenses. Neither file grants redistribution rights for game media,
BIOS images, captures or saves. A hash identifies bytes; it does not establish
redistribution permission.
