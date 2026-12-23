# Release rights inventory

This inventory applies to public source and release archives. An affirmative row
records the project's basis for distribution; scanner findings do not determine
whether that basis is legally sufficient. Every listed path is bound to its
current SHA-256 digest and must retain the named notice. Unknown items are
excluded from release inputs and block the gate.

The Unity source is the four-file subset copied from upstream commit
`b6763fbd9cedfacaa89e2ad9fd00d615a234e355`. Its upstream MIT license is retained
in `third_party/unity/LICENSE.txt`. Diagnostic and public playable fixture
recipes, manifests, guest source, generated sound assets, installed C sound
consumer and assertion contracts are original Glueyneo work under the repository
MIT license. The sound recipe and immutable source/asset identities are recorded
in `tests/fixture/rights-manifest.json`; its original BIOS-role launch substitute
is not SNK firmware. The generated67108976-byte GNMV sound artifact stays ignored
and is reproducible from the audited C generator. Its SSG/ADPCM-B program and
sample formula contain no game, commercial BIOS, private capture or imported
guest bytes. The private C interface does not transfer ymfm authorship: its
pinned third-party BSD notice and source provenance remain separate. The experimental
Musashi tree is excluded from the SDK source archive because the candidate was
not admitted. Its permissively licensed experimental source and notices remain
in repository history; `third_party/musashi/PROVENANCE.md` and
`tools/cpu/source-manifest.json` record the immutable origin, adapted/generated
bytes and retained grants. Repository publication preserves those notices.
This does not admit that candidate into the SDK runtime.

`source_revision` has one definition. For `third_party/` rows it is the upstream
commit the bytes were copied from. For every other row, `path` is a
relative POSIX path (non-empty, not starting with `/`) with
no `..` segment and no leading `-`, and `source_revision` is a commit of this
repository, written as 40 lowercase hex, that resolves, is an
ancestor of the checked head, and whose blob at `path` has exactly the
recorded sha256. Those five parts (path form, 40 lowercase hex, resolves,
ancestor of the checked head, digest equals the recorded sha256) are the whole
definition for every row whose revision is an ancestor or descendant of the
checked head and for every row not listed in `docs/history-allowlist.json`, and
are exactly what `tools/verify_playable.py --check-docs` and the
`qualification_runner` CTest check for those rows.
History-absent rule: a cited revision is history-absent when it does not resolve, or when it resolves but is neither an ancestor nor a descendant of the checked head (unrelated history, for example a squashed-away feature branch whose objects a local clone still holds). Ancestor and descendant revisions are always strict, and unlisted rows are strict in every case. A local squashed repository that still holds the branch objects and a fresh clone without them behave identically: both tolerate an allowlisted, pin-matching row, and both are strict for an unlisted row. A listed pre-ship row of the first-playable-game milestone branch (cited revision not reachable from `git merge-base HEAD main`) whose revision is history-absent (as after a squash merge, in a fresh clone or in a local clone still holding the branch objects) is instead accepted, permanently, when the committed file at the checked head hashes to the recorded sha256, its recorded `bytes` (when present) equals the checked-head size, and the row's own pin (the canonical digest of this item) matches, and is reported as `unverifiable-history`; editing the item voids that pin until the pre-ship `--history-allowlist write` runs; see docs/testing.md "History gates after a squash merge". By convention
the refresh procedure writes the last commit that changed the file; that is a
convention, not part of the definition, and the gate does not check it.

The nested first-party source identities in `tests/fixture/rights-manifest.json`
are additionally checked against their cited source commits and blobs on full
history. After squash, an absent or available-but-unrelated cited commit is
tolerated only under the exact canonical pin of the manifest's affirmative
outer rights row. If its object remains available, the cited path blob and the
checked-head path, byte count, and SHA-256 must all match; if absent, the
checked-head bytes must match. Either state reports ancestry as
`unverifiable-history` and does not prove ancestor status. A full-history
public-content check is required before merge. Descendant revisions, unpinned
or changed outer rows, and mismatching blobs still fail.

The current frontend source rows bind the Phase 08 ZIP/BIOS loading path,
Phase 09 LB2 no-launch validator and player/evidence contracts, first-party
host/archive sources, public release inputs, and owning verification tools and
consumers, including the original MIT CMake build-identity helper and its
original MIT build regression tests. Their exact size, digest, and committed
ancestor blobs are recorded under the affirmative first-party frontend source
section of `tests/fixture/rights-manifest.json`. Phase 04/05 historical results,
pinned frontend identity, public fixture ancestry, and third-party source
records retain their original entries.

The additive `libfuturo_abi_transcription` section of
`tests/fixture/rights-manifest.json` records the provenance of the private,
never-installed ABI mirror `tests/support/libfuturo_abi_mirror.h` at pin
`3986194fecd41c8e45f7cf0e6d9f2b618898d567`. Only the public type, constant and
signature facts published in the pin's installed header
`include/libfuturo/libfuturo.h` are transcribed; the mirror's prose is original
Glueyneo text. No libfuturo source file, test, build system or repository URL
is copied into this tree. The record is an interface-fact provenance statement,
not a Glueyneo license claim over libfuturo's interface. Phase 21 provenance: the
installed integration guide `docs/libfuturo-integration.md` and the claims matrix
in `docs/libfuturo-profile.md` are original Glueyneo text; they cite only the pin
and repository-relative paths and add no third-party source, private content or
libfuturo support claim.

The two `sample_owned_helper.origin_sources` records are immutable derivation
identities for `tests/sdk/save_host.c` and `.h`, as documented in the fixture
oracle. Their digest and size bind the cited historical blobs; repairing the
live helper does not rewrite those origins or assert sample/helper parity.
The same revision, regular-file and exact-blob checks apply. Missing historical
objects require the existing exact outer-manifest pin and report the origin
bytes as unverified. All current source records, including `sample_sources`,
still require the checked-head bytes as well as their cited source blobs.

The machine-readable list below is the scanner's canonical item-level record.
Update it only with exact source revision, digest, license/permission evidence,
and a notice that is present in each applicable package. Adding a fixture,
dependency, BIOS, ROM, or corpus file without an affirmative record fails closed.
Test source files are classified by exact repository-relative paths in the
scanner. Every other path under `tests/` requires its own affirmative row with
exact bytes, provenance, and notice, regardless of extension or whether its
bytes appear textual. Unknown and extensionless test paths fail closed. This
inventory includes each existing oracle document and test-evidence metadata
file, in addition to fixture recipes with separate provenance.

```json
{
  "schema": 1,
  "items": [
    {
      "path": "fixtures/diagnostic/manifest.json",
      "sha256": "ebb879930846d354e36991d30dc4ba09bf37be8410bd1e2e490330b5183432ce",
      "kind": "fixture-manifest",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "9e2be4ce4bbf987f599a97199cfc1917b63ee782",
      "provenance": "Original Glueyneo diagnostic fixture metadata at the bound repository revision",
      "notice": "LICENSE"
    },
    {
      "path": "tests/audio/test_design_mvs_pcm.py",
      "sha256": "5ffaca43b8b0169709cf30f515eabf7a0c052c15d2e4c042f2f30e507200ebc0",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "33ed84cb2e8c8b42ed29ac3386977731d6db6650",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/chips/Z80-ADMISSION.md",
      "sha256": "3a6c332b872fd254ae27afee974e737f3d8a4b475eb5353df74b6befa8d61548",
      "kind": "test-document",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "d9400b6152a1c08ed3a98f6f8c023e6283f36ca7",
      "provenance": "Original Glueyneo qualification record; original prose and evidence table under the project MIT license.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/chips/check_ym2610.py",
      "sha256": "323c2b9da7938d89cd0489e2c3aa63f8bd1de9e677541419f7a45090a861be12",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "aa8deb65a24ae49da6ea2b1bf176d241336b80cd",
      "provenance": "Original Glueyneo source-provenance check for the pinned YM2610 candidate; no third-party implementation is copied into this script.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/chips/check_z80_source.py",
      "sha256": "a9ed04f8f5504dd4478bfb54b3b5e638659bab4d37aa66eb3e488d4b06658a22",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4319f727fbd0284b0004957b19d0c2cbc5dc073a",
      "provenance": "Original Glueyneo source-provenance and inventory check for the pinned Z80 candidate.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/chips/test_ym2610.c",
      "sha256": "80f2bda0bfd8ac59131f9d1be9fa4e8eb36651238bf18e8e2746c20f6a6ce43f",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "aa8deb65a24ae49da6ea2b1bf176d241336b80cd",
      "provenance": "Original Glueyneo test harness for the isolated YM2610 adapter; no commercial media or third-party test vector payload is included.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/chips/test_z80.c",
      "sha256": "e5a97a8ee57a6afa3f52a637a09aa54195f071c031aa540d1b6ab435365f2f1a",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "cf24209e33f6eb05fdcaa467a8f1d8c80a37ec04",
      "provenance": "Original Glueyneo test harness for the isolated Z80 adapter; no commercial media or third-party test vector payload is included.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/libfuturo_consumer.c",
      "sha256": "f61d2a263261f528341b086e8f71c1425b9ad1af86772f1853c73c9973c0dfd6",
      "bytes": 2074,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6b8a60ce759a31549c3153e9c8371099a74990ca",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; the relocated provider consumer checks the implemented Phase 18 logical-input capability and emits its canonical SDK_LIBFUTURO result record (schema_version 1, case_id sdk.libfuturo.consumer); no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/sanitizer_runtime.cpp",
      "sha256": "85400dfa166b9e260a7d56433d2a26d0e4b5620dd7faac3e05d581a98de92c91",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "9941e0e8cc4bfd445f9d83a0d7d395c2c9618808",
      "provenance": "Original Glueyneo installed-consumer and package qualification source; no commercial media or production firmware.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/sound_consumer.c",
      "sha256": "7ec96e500f3bf39cce161ada30a8b31d8b5e6dfa8673314ef1f7a575ca48a9f4",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "3ee98902e2e9d4f2fb3298cd80f7908ea4584dee",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/test_check_package.py",
      "sha256": "95d8b8da617e6d12e52cb2b994893ad8a49d5c41f42af92bef5cd1a86bf95b2a",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "8e6a818702c71070cf5b225757d39aa516d3fbd5",
      "provenance": "Original Glueyneo installed-core dependency controls, relocated exact-version consumer, and offline first-play guide closure regressions; synthetic release versions only.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/test_continuation_install.py",
      "sha256": "283ceeb42234bf163e58a53ad1a65aa11eca210f5ff5a49b828bd9b319483f07",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "3cbf4cf141e7a8ad27f395204b97ad7b8a165bd8",
      "provenance": "Original Glueyneo installed-consumer and package qualification source; no commercial media or production firmware.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/test_delivery_contract.py",
      "sha256": "46a379f8b162d320b0805912b2e3ccbe8d6cc876c9d36ce34b9ad0b861a1768a",
      "bytes": 131271,
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "fd9d73e92a305ef1fdddcbdc3f7131dbc79410c0",
      "provenance": "Original Glueyneo public-source delivery contract, fail-closed live receipt verifier with exact immutable SOURCE_PATHS closure, per-path source/archive byte and Git-tree binding, current-source workflow controls with unique lane-row and checkout-job-bound history-depth enforcement, the variant-prefixed static-libfuturo-consumer and shared-libfuturo-consumer provider case ids, plus negative moved-expression mutation coverage. Independent code/security reports are explicitly verified as content-only; report origin is not authenticated by the receipt verifier. Contains no commercial media, production firmware, private captures, or credentials.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/test_example_docs.py",
      "sha256": "cd8275164fb0981d2f2cd5d99cfdbc2a4de6d2b34509e16dad538736d3ae62d8",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "899cc4ca09aa23f5731a5709165dc288f4d2ca43",
      "provenance": "Original Glueyneo installed-consumer and package qualification source; no commercial media or production firmware.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/test_libfuturo_contract.py",
      "sha256": "fd4d5beb335ed428e235d1e6a0a74c90091c3636b4f950f9bbf32536b36d2b16",
      "bytes": 19319,
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "3778775820f2da3fead144376eb06957bf805ad2",
      "provenance": "Original Glueyneo text contract regression for the provider header, mirror include isolation, profile (including both configurations and the corrected max_guest_units), proposal, the stock media copy/import mapping, identity and generation rule, the installed integration guide and claims-matrix assertions, and non-claims; no private URL or path is included.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/test_persistence_install.py",
      "sha256": "aca972c36409d3b3f6add8bf1375b71a9180506352a7deb3e75010b3ec86ba6e",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "3cbf4cf141e7a8ad27f395204b97ad7b8a165bd8",
      "provenance": "Original Glueyneo installed-consumer and package qualification source; no commercial media or production firmware.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/consumers/test_playable_install.py",
      "sha256": "6dd59b4c4e6f2c68c123541182163ec81fa06ed3cfa112c2f335398d5554e848",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "1c6fa1a743939dd28d1ed543d5930106ee648e0a",
      "provenance": "Original Glueyneo installed-consumer qualification script.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/ORACLE.md",
      "sha256": "8a1f9c113ea4fe7608a41b2fedd856c69533a1009b07f9dda6dafd276dc93ade",
      "kind": "test-oracle-documentation",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "14e7be15b8c9490157435a831efd32e07bee5ace",
      "provenance": "Original Glueyneo CPU diagnostic oracle documentation",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/audit-red-evidence.json",
      "sha256": "e07a691f294baca90d0d1ff916cd65bb02551a2ffea15f965cfd5411476df62d",
      "kind": "test-evidence-metadata",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "165022876f9bdb612c6b8841a04b8e112880c9d9",
      "provenance": "Original Glueyneo CPU audit regression metadata; contains no ROM or BIOS bytes",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/faults-red-evidence.json",
      "sha256": "f4abb74a45b6566b26b72306de585b8a66bbc169c4e7b4f3140144cbd6f2f520",
      "kind": "test-evidence-metadata",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "d5a535579f81b5e58f1d877d350b93786d50f387",
      "provenance": "Original Glueyneo CPU fault regression metadata; contains no ROM or BIOS bytes",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/fixture-manifest.json",
      "sha256": "015cbbca8b6898228164ca768629c39ccaa5c2f624c79f0206a0ac0d62ae3bba",
      "kind": "fixture-manifest",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "5ed70a61abbfef82e9cea9a68369cac9a34f629c",
      "provenance": "Original Glueyneo CPU fixture inventory at the bound repository revision",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/guest_fixture.c",
      "sha256": "3a85140f2c50f0958d15b4d028108539a84486016c6931f8304b533f8889a83d",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6ecfa4b98032478bb8f84730d9e8123bfebb5aee",
      "provenance": "Original Glueyneo diagnostic fixture recipe at the bound repository revision",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/guest_fixture.h",
      "sha256": "12b0156be07ff491870da8be98ae9b4b853e883f0b52f8f52917deaff2e7381c",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6ecfa4b98032478bb8f84730d9e8123bfebb5aee",
      "provenance": "Original Glueyneo diagnostic fixture interface at the bound repository revision",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/isolation-red-evidence.json",
      "sha256": "2f2fe2cace4fd274e8ba3c21317592e208f000d1b260cffeff2b06011e57f940",
      "kind": "test-evidence-metadata",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "fc45d7d9d7113412cac82f483be35cb6ce41e3e5",
      "provenance": "Original Glueyneo CPU isolation regression metadata; contains no ROM or BIOS bytes",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/isolation_fixture.h",
      "sha256": "f53554e48a270accd9cdba59e7fbd588f2097afe1d9f961f7d4ab02606acfab8",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "fc45d7d9d7113412cac82f483be35cb6ce41e3e5",
      "provenance": "Original Glueyneo CPU isolation fixture at the bound repository revision",
      "notice": "LICENSE"
    },
    {
      "path": "tests/cpu/red-evidence.json",
      "sha256": "948ac3d908b41d1b1a71724a5cd78896f554738ae8c7e6077c6f0f02839b1d78",
      "kind": "test-evidence-metadata",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6ecfa4b98032478bb8f84730d9e8123bfebb5aee",
      "provenance": "Original Glueyneo CPU diagnostic regression metadata; contains no ROM or BIOS bytes",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/ORACLE.md",
      "sha256": "0ba1e71d438e794d3647a013ba7ff01ef6bce1351e4734dd2f5bd41741e8f871",
      "kind": "test-oracle-documentation",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "dea230a6d84910a7f96e5a88c35bcc949a5d85c4",
      "provenance": "Original Glueyneo public fixture oracle, with primary CPU-manual and community board-reference ancestry; no hardware-truth claim",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/msx-state-parent-ae4a3f9.gnst",
      "sha256": "85680a041f73c7801c00ad548b719d12689505ac68b5f1a104fffec2063dec73",
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "5a5b41dbd3a96a8073646b1ae943379abdca7444",
      "provenance": "Generated historical MSX GNST snapshot from the original public_sound_guest synthetic fixture and five neutral frames; no commercial media, production BIOS payloads, or private state",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/parent_msx_state/CMakeLists.txt",
      "sha256": "735f3badda4903f8367c89c0b88c3b4d22d9ebd25e59aae64c88c5c53398c9cf",
      "kind": "test-fixture-build",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "5a5b41dbd3a96a8073646b1ae943379abdca7444",
      "provenance": "Original Glueyneo standalone build recipe for regenerating the synthetic parent-revision MSX state fixture",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/parent_msx_state/generate_parent_msx_state.c",
      "sha256": "2797ffa30b6e4dc60e3facf5a2cf57397ab61b4b6f3bfb19016c56808ceda000",
      "kind": "test-fixture-generator",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "5a5b41dbd3a96a8073646b1ae943379abdca7444",
      "provenance": "Original Glueyneo C generator that captures five neutral frames from the public synthetic MSX guest into the parent GNST format",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/check_fixture.py",
      "sha256": "af07eafd0d387dd33beb4b890305895b97022bce967942597486c337953fba38",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4c55ac2e9b764a2b9f8251c61f6f450e29fe3569",
      "provenance": "Original Glueyneo standard-library checker for fixture identity, CMake producer, deterministic rebuild, and rights metadata",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/public_guest.c",
      "sha256": "2da2be7f99ca9587e4a5198edfe8063d305fd35d11afd588b37a95cdc00c46ff",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "918ee84c064c58be10e88f424fcf0657a877a0b1",
      "provenance": "Original Glueyneo BIOS-free GNFX v1 guest, seed, bitmap, and deterministic output writer",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/public_persistence_guest.c",
      "sha256": "d937eec43c4ca9d205b1993e768c92ddbbc16b5cdec21abda514750fbbe944c0",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "ff2a136bc9226580bd4476272ca902555de8ac1d",
      "provenance": "Original source-defined Glueyneo persistence diagnostic guest; no imported guest payload, commercial media, production firmware, or private capture.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/public_save_guest.c",
      "sha256": "a5e9845d412d912dd1cc43a662ac77f0754d920562526599f42abdb3d7a45689",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "86750d773edd22dbfb44f3e538bd653e33c24b6b",
      "provenance": "Original Glueyneo synthetic MVS save guest extracted from its documented fixture recipe; no commercial game or production BIOS bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/public_sound_guest.c",
      "sha256": "db13f2dbeee318f4cb4d1da77a9e2f37e89461a8df0551bae42f77ac3c7404a0",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "918ee84c064c58be10e88f424fcf0657a877a0b1",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/rights-manifest.json",
      "sha256": "c11b33c065eee229e0e96b9a5d4798673496d29261e27ac86a21789d5445b894",
      "bytes": 63298,
      "kind": "fixture-rights-manifest",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "876bef7152f95e720a5a89a351f5f8ec537f25e1",
      "provenance": "Original Glueyneo public fixture source, assertion, generated artifact identity, and affirmative rights record, with current save, Phase 08 ZIP adapter/loading-matrix, Phase 09 LB2 validator/docs, Phase 10 README, docs/first-play, docs/releasing, docs/testing and public-content rows, CI, source-documentation fingerprints, the Phase 17 provider load-route source rows, the Phase 18 provider play-path and rebound identity rows, the Phase 19 provider snapshot, save-topology, checked-lifecycle and stock-media source rows, the Phase 21 installed delivery, integration guide and claims-matrix rows, the Phase 21 sanitizer-control and provider-link rows, the additive libfuturo ABI transcription provenance section, and the Phase 22 frontend fuzz-lane and 14-case inventory rows, and the Phase 22 corpus-ownership and PR-only exclusion rows, and the Phase 22 release-concurrency, cancellation, and synthetic-lane contract rows, and the Phase 22 measured-throughput documentation row, and the Phase 22 review-repair source rows, and the Phase 22 pin-only post-squash history-allowlist tolerance, and the Phase 22 outer-rights checked-head fallback, and the Phase 23 corpus inventory, aggregate, baseline and 44-name lane rows, the Phase 24 v2 baseline, generic-cap and delta evidence rows, the Phase 24 plan-08 timed-slice measurement row, and the plan-08 rerun baseline record, and the Phase 27 v3 manifest, protected-board and CMC-source rows",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/synthetic_zip.c",
      "sha256": "d3c95a267ea89352da5417aa802dee7560cecec2866222defd55293770dfb368",
      "bytes": 6337,
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "529c61e27af81e1eda771a9aeeb171439c5c5713",
      "provenance": "Original Glueyneo synthetic stored-ZIP32 builder for the buffer-only MVS normalizer tests; the selected member names mirror the verified MSX manifest and every payload is a synthetic fill, not game or production BIOS bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/synthetic_zip.h",
      "sha256": "4ca9ad7843623cc616534d49ceb99f44406a35ad9581738d4803508d708a44f1",
      "bytes": 1142,
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "3f8aff4f26208c5513613ac4577a32ab35ca3506",
      "provenance": "Original Glueyneo synthetic ZIP fixture interface for the provider load tests; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/test_public_guest.c",
      "sha256": "a8300be5806237e8424ee9c55763857e1b4f697a32d5b19efb7b3d8ca504bd4a",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "918ee84c064c58be10e88f424fcf0657a877a0b1",
      "provenance": "Original Glueyneo native public-fixture assertions and generator entry point; contains no game or BIOS bytes",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fixture/test_public_sound_guest.c",
      "sha256": "9662f817bcc191e8aafbc452720a0714fc64ef0d9c49ac25833379e3d78f4a9e",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "918ee84c064c58be10e88f424fcf0657a877a0b1",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fuzz/regressions.json",
      "sha256": "a382aa1a124b6a5afce716b8be69c25053a4cbbc009b264ec94e39edac5386ac",
      "kind": "fuzz-regression-metadata",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "615a6ac8bf678d1f9434ee769095f6eaf0df327e",
      "provenance": "Original Glueyneo seeded SDK mutation regression inputs",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fuzz/state_regressions.json",
      "sha256": "22aabb8d9156ad1885b93ecaec1ff1ada5c468a76dc4be1cf88ba9bded22b7e2",
      "kind": "fuzz-regression-metadata",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "186754aae34a134df4f924d2291556ec6b9ef980",
      "provenance": "Original Glueyneo deterministic native-state hostile-input recipes; contains no ROM, BIOS or private capture bytes",
      "notice": "LICENSE"
    },
    {
      "path": "tests/fuzz/test_state_controls.py",
      "sha256": "fd8470654ba581eb6d86a5b08e8e1123eaf4ec99b041367ce9cccdec6af03bff",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "06c29b5d953d356967927d078f1c5307d798e363",
      "provenance": "Original Glueyneo unittest reporter harness for the native YM IRQ relation negative control",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/callback_harness.c",
      "sha256": "e0be188ea13931781f0d52b0710f9ca5a36e1ed7aa26159cb15f62ae52dd9673",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "c9106adea239e70bc958757431a2f3bac5e17250",
      "provenance": "Original Glueyneo Libretro ZIP adapter and callback matrix tests; synthetic firmware and game data only",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/frontend_observer_test.py",
      "sha256": "eb3e6b532b7652653f34da48385a6d9d7134e9322fcada4df8a1fbeba554add7",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "60a711ed48b1808039fb7a474ee2d929ed8456ce",
      "provenance": "Original Glueyneo Libretro callback, registration, and state-safety test source; no private media or captured output.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/retroarch_smoke.py",
      "sha256": "09b9ba536235c1c968f38e050ac2874cda7fc7182e05866731fd165ad8c73f32",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "5672166261c1d05f895ae262f4123a762c6e1a61",
      "provenance": "Original Glueyneo bounded RetroArch smoke automation; no private media identifiers or bytes",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/state_safety.c",
      "sha256": "6d5a96ce44a39f9d0d80c7fe5a7a1a0f3d2a15ef44c7c67a36371c0664009495",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "5a5b41dbd3a96a8073646b1ae943379abdca7444",
      "provenance": "Original Glueyneo Libretro callback, registration, and state-safety test source; no private media or captured output.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/test_frontend_registration.py",
      "sha256": "214c66623e937070cbb9e6685d6b19ff1ac612e220c7bf4fb714885f8aebbd1e",
      "bytes": 37894,
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "a47cabf2c7e8628c3cc3b715b9e2538642a18e64",
      "provenance": "Original Glueyneo Libretro callback, registration, and state-safety test source; no private media or captured output.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/test_frontend_replay.py",
      "sha256": "bb1f55c189b5566247fbcd1b31fcee88417014892450c2b4a9d4139d95865a61",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "27df7ffec909479622319155ca0e658e082e3bac",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/test_lb2_frontend.py",
      "sha256": "dd6bb583c13283b1f28a47507c71759e9a56f7f53eca6af0cbc22545a708bd99",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "5672166261c1d05f895ae262f4123a762c6e1a61",
      "provenance": "Original Glueyneo generated-only LB2 receipt, privacy, lifecycle, and no-launch validator controls; no commercial media, BIOS payloads, private captures, or local receipt bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/test_manual_gameplay.py",
      "sha256": "c014203fdaded6a11f9d76d877ae66303e5708a8618fe4365322d9e70c3bf5cb",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "48d431b3571a93186b7026191e7d57310db7d598",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libretro/test_retroarch_smoke.py",
      "sha256": "d6d4140d2a8a770723e0ebda0b004c2dd64955f0d1672d90e00cafc967998983",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "abf2dca966097faceee65cbf584493e5a21ec4df",
      "provenance": "Original Glueyneo structural Libretro smoke tests; they do not include private media or assert actual frontend behavior.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/fuzz_import.c",
      "sha256": "0a0b3f4da524b69bcda2362c9870f1aa2357659aaaf93a38b7549828a39f25fe",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "62e50dc89774e4e3270a8b440b2d4de4ef81a67a",
      "provenance": "Original Glueyneo bounded MVS importer fuzz harness and synthetic inputs.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/qualification_failure_driver.c",
      "sha256": "9bc743e5d7b93cc79698ac954bd450ab4f6b9548714d4d4c7398b7dba039c1dd",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "918ee84c064c58be10e88f424fcf0657a877a0b1",
      "provenance": "Original Glueyneo synthetic native MVS diagnosis driver; no commercial game or BIOS bytes are included.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_hybrid_acceptance.py",
      "sha256": "ac12b3e14e92e13253c59c22004f22e3e3ae6efd01ff231563827e4d6da52d4e",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "48d431b3571a93186b7026191e7d57310db7d598",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_hybrid_qualification.py",
      "sha256": "9f8a3034c391fb538a1c04c1b2bffb0ab4823af594244db2c0dc43a2699b2557",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "48d431b3571a93186b7026191e7d57310db7d598",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_hybrid_revalidation.py",
      "sha256": "eb61dc0ce8406f7a722c4a69d229895710d15f1f6433c6242d9aac5d33114645",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "48d431b3571a93186b7026191e7d57310db7d598",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_mvs.c",
      "sha256": "9e84b8d02edb7e7f3e8fdf98501b113077854a0ccb12927e1eac37c7290ae4dc",
      "bytes": 410502,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "23ba968061f6faee02a60a42c47ef22c49290eee",
      "provenance": "Original Glueyneo MVS contract and synthetic guest tests; adds the legacy GNMV fullpath callback route. Existing unmapped audio-write fixtures derive from pinned public map/default-handler sources. Width-specific input-mask constants and portable test parsers keep cross-compiler-only test changes semantic-equivalent; no commercial game or BIOS bytes or private capture ancestry.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/cmc_vectors.h",
      "sha256": "6b54255763e860089d4eec9dba580bc1f516bab81cf49532aff00795ce16c110",
      "bytes": 104978,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "e885f693e68adb415037d803360639b007cfa5b1",
      "provenance": "Generated CMC42/CMC50 synthetic vector header written by tools/mvs/cmc_reference.py; every input byte follows the documented formula, with no game ROM, BIOS, capture or private media bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_mvs_catalog.c",
      "sha256": "4b835175474911eaf77da62f30c2c48307cb000df757f54d13ee95606e7eb72e",
      "bytes": 99577,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "26837436878f6fb7a71c8bb357d2dfc907ffec82",
      "provenance": "Original Glueyneo catalog contract, bounded GNSET loader and whole-region transform controls; synthetic public fixtures only, no game or production BIOS bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_mvs_qualification.py",
      "sha256": "be3aadf06ce79a39b58fe22568f32232b657b13699b5dc06a86a6883517b2522",
      "bytes": 593928,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "21f1fa3dec21929de8953beddac389c7fb21896e",
      "provenance": "Original Glueyneo public synthetic MVS archive qualification tests, including catalog equivalence, set filtering, descriptor rejection, probe-budget contracts and the synthetic importer's CMC module source.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_strict_producer_proof.py",
      "sha256": "86070f01da546e491d0c12755d9151ba104ed8ad9e8c89972f082e22432b701a",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4af01f91033379c9f4040f39ce4f84ed32d6808b",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_strict_receipt.py",
      "sha256": "10c19700850b77b00d82e805dd41e6ea498973b39fad1a1948cc6928245cbc79",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4af01f91033379c9f4040f39ce4f84ed32d6808b",
      "provenance": "Original Glueyneo authored public synthetic test/consumer source and assertions; no commercial media, BIOS payload or private capture-derived input bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/owned_cpu/ORACLE.md",
      "sha256": "0ad7eb0e66b963e0ae220d9f4703604a4fc84c86696b770868fe299894a23f8b",
      "bytes": 305886,
      "kind": "test-oracle-documentation",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "281eaf7022bead7eac2e300e9f342afbb66215a7",
      "provenance": "Original Glueyneo owned CPU acceptance oracle documentation, including the exact two guest instruction forms used by the playable fixture and the later guest-observed encodings with their Motorola citations",
      "notice": "LICENSE"
    },
    {
      "path": "tests/owned_cpu/isolation_fixture.h",
      "sha256": "d937309249e972d274fe865fb7666e87207423db4f6d51b9326d65ef51a159ba",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6dee7250da17a958f504608f907dafa4c06df97b",
      "provenance": "Original Glueyneo owned CPU isolation fixture at the bound repository revision",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/ORACLE.md",
      "sha256": "95778d8c4e37bac6c220aac47f32480b67284509cd4895176eece6755fd530a0",
      "kind": "test-oracle-documentation",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "9e2be4ce4bbf987f599a97199cfc1917b63ee782",
      "provenance": "Original Glueyneo SDK diagnostic oracle documentation",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/guest_fixture.c",
      "sha256": "bf647458d5bb8e362d66876432f30c774924600de44c7ac97a4110d57174d8cb",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "73ef17d28012a80eea845ca9b014566bc4b88f25",
      "provenance": "Original Glueyneo SDK diagnostic fixture recipe at the bound repository revision",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/guest_fixture.h",
      "sha256": "09811d20d1556a2a356ee0ee86afeb1b811ff8b3f764a160e76c2de94f1865a1",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "73ef17d28012a80eea845ca9b014566bc4b88f25",
      "provenance": "Original Glueyneo SDK diagnostic fixture interface at the bound repository revision",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/save_controls.py",
      "sha256": "06552b5e744986a2a81ca5c0293bd7822e0221a8f570cdf8ae88d2101bf0a37f",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "18a57d7e7a7eb1794c9ab80cb4fd7defb8111010",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/save_fixture.c",
      "sha256": "613a419b05983a3f5262c2d3f7092a0ab95906446372c59c3b1e85c045abe868",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "971028a1f8550b486489a696ca0a13cecbecfb5e",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/save_fixture.h",
      "sha256": "42cf67e19f5b1a1e44e20a0cfe58d35db1aeeafc29fcef179a4bce66b843d60e",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "971028a1f8550b486489a696ca0a13cecbecfb5e",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/save_host.c",
      "sha256": "fee8b64fa32ac0afe81f21bf85971ee77dbd1446dbeca255434853b28474112b",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4ebe84eebb5442a53832abd439ed27c19667452b",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/save_host.h",
      "sha256": "28c2daa9309ac7fbdaa93206a72c2d765658749e47d384c5fb215461931accf0",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "a73a9f543d8743896a5e4b7d2b28d0189f3e94c8",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/save_process.c",
      "sha256": "b9d28e26ed1d85079832ee896de7446e6535c0b696ddbd4f15ad8e2088da3960",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4ebe84eebb5442a53832abd439ed27c19667452b",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/state_fixture.h",
      "sha256": "4c995cd5a77978239697b0490e41d88ea9ddff284a557936e673fc234a743164",
      "kind": "fixture-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "5a5b41dbd3a96a8073646b1ae943379abdca7444",
      "provenance": "Original Glueyneo native-state test fixture interface at the bound repository revision; no game, BIOS or private capture bytes are included",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_abi.c",
      "sha256": "5315db0d7bc6292d0d0121ddbfedda6bc54457fd9b46d5f8d365d361447a1761",
      "bytes": 34304,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "b8727c6a5ba2e8ac511b25565cca00ee7d6b378a",
      "provenance": "Original Glueyneo always-on compile-time drift test comparing the provider header, the private mirror and the committed expectations table; no third-party source is copied.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_header_contract.c",
      "sha256": "6692cbc7fb358a078c820993c7d5e2a144f9c7d81369f746525fef12ad8d42a3",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "89018a02e760ca911c9d552f5b7e6d847184e021",
      "provenance": "Original Glueyneo compile-only provider header contract test; it restates public interface facts and contains no third-party source.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_host_closure.py",
      "sha256": "745d2aec82440889003b3e90a62d216b98ee680afc1659df2f2b07fbdd7401a7",
      "bytes": 7262,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "949e968f0a0334b3eabd57bcf5e9a61ba7aecdb7",
      "provenance": "Original Glueyneo always-on provider host-closure audit; it scans the provider sources and the linked library for filesystem, clock, device, network and environment calls, copies no third-party source, and uses no private media or capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_load.c",
      "sha256": "b48d718ac172e1c0b20d24084e0bee474d0323b78b82fab9bff0633fb06a9a25",
      "bytes": 35323,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "eb7c92cf46d181f213010737b25d046ad956cb86",
      "provenance": "Original Glueyneo provider load-route test for the single GNMV span, game ZIP plus BIOS ZIP, the RGB24 configuration, failed-load preservation suites, and the dirty multi-span replacement refusal; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_parser_shared.py",
      "sha256": "4db7591e237b9cdf3753a1a7565514b26e1b8db2d56f972d0ee45e78b8b39a41",
      "bytes": 6173,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "0d248b27574e45e6b238151120e31b1922f2263d",
      "provenance": "Original Glueyneo always-on shared-parser audit; it requires one GNMV parser definition and both consumer call sites, rejects a second parser and leftover inline parsing, copies no third-party source, and uses no private media or capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_pin_conformance.py",
      "sha256": "395329b86b4a00aec273484643a140d76a269c07627556a7a3451b01dbdae28a",
      "bytes": 20853,
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "e04ac7e31797d4bfa092550de8cee883a3b9c23b",
      "provenance": "Original Glueyneo opt-in two-probe pin-conformance driver; compiles disposable probes against a caller-supplied pristine pin, resolves the provider header from this repository, bounds probe and git output, verifies the pinned header size and digest on both the checkout and archive paths, never writes into the pin, and copies no libfuturo source.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_play.c",
      "sha256": "da9ca94d8a30f382a9688366c0624b474fdf2c3e5ab843df2fcee6c7ab47221a",
      "bytes": 90612,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "eb7c92cf46d181f213010737b25d046ad956cb86",
      "provenance": "Original Glueyneo provider play-path test source for input, advance limits, RGB24 video, scalar audio, exact guest time and status mapping, with an asserted destroy status in every audited cleanup; uses only the public synthetic fixture and no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_provider.c",
      "sha256": "878324554262ecf8606bfb8ec06a1b5020b3a7483163e1da1d3b281bca5916e1",
      "bytes": 27658,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "66c48e5a067390861c44e56b7ae3a33df6adaa91",
      "provenance": "Original Glueyneo shared-provider lifecycle, profile, capability, extension and allocator contract test, including the explicit Phase 18 and Phase 19 capability and extension tables, the implemented checked lifecycle assertions and the implemented-call argument contracts; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_save.c",
      "sha256": "6a909e6bd894ec944f170e88c9dff1eb156a54aa138597e084d73d30d7d8b93d",
      "bytes": 118975,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "2f145dfcd8d2482f4cf59bcd7fd9a925735f8a51",
      "provenance": "Original Glueyneo provider save-topology test source for snapshot size, raw GNST capture, atomic rejected restore, alias rejection, provider progress reset, post-fault capture rejection, GNSV export/ack with the host stage/readback/commit model, every stale/duplicate/reordered/restore-invalidated/foreign/reload-invalidated receipt rejection, the guest-generation payload-change rule, the startup-only baseline import with the malformed no-copy rule, the checked lifecycle suite covering stock destroy refusal, explicit discard and unload, and replacement refusal with an unchanged image, and the stock media copy/import suite covering the twelve mappings, the exact identity and extent, short-capacity no-write and the copy-as-export stale-receipt lineage; uses only the public synthetic fixture and no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_mvs_bundle.c",
      "sha256": "0b6accc5dc52678e31abdc6665edd1e211e32e56d1edf60df6c6a1c910f52221",
      "bytes": 24395,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "f4ba1e52e0178f52dce2efc2ccb70619caf8b75d",
      "provenance": "Original Glueyneo zero-copy GNMV parser contract test; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_save.c",
      "sha256": "71c158a7c0baa83f74cf4f27f8b3ce42b97fbc1b3d4c8e0fee6ac63c4860f5cf",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "cd26dd4dc0249bc5c00a645b8b6c51794def7728",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_save_lifecycle.c",
      "sha256": "61bb6299bcc6b73e8a863f17642a413f789b06708262e1870e04f87eef8c867c",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "d35df8940452060f408033b08185e6d559738804",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_save_process.py",
      "sha256": "36644c5c4b0c8ae43115d5c8458fa15fb3ef8a667b2cd00b2bc75f8036959a75",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "989eb9be40a855870d859e00ef29ba7d0d366cfb",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_save_registration.py",
      "sha256": "5297ff59626f4d98441e5d5099550414a179a9886d53dcb94085a37d2b31e436",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "65fdd5c7d6f9054ac3dd2bc334e2af346996fc7a",
      "provenance": "Original Glueyneo native SDK save test source and helper; no game, production BIOS, or private capture bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/support/libfuturo_abi_expectations.h",
      "sha256": "b13fb4107b2d92ed8e0332c98194e08b8a82282eef49459efd75133ca5843927",
      "bytes": 16279,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "b8727c6a5ba2e8ac511b25565cca00ee7d6b378a",
      "provenance": "Original Glueyneo hand-transcribed expectations table for the pinned libfuturo ABI facts; original prose and no libfuturo source text.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/support/libfuturo_abi_mirror.h",
      "sha256": "360d81a0f3219a728d55369db3029458f4c038035cbeec08f3593eef67e46542",
      "bytes": 8921,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "163674914978442757a06f786902a6a4b4133cb5",
      "provenance": "Original Glueyneo private ABI mirror restating only the public type, constant and signature facts of the pinned libfuturo installed header; original prose, never installed, and no libfuturo source text, test, build system or repository URL.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/support/portable_stdio.h",
      "sha256": "56efd4de7698020d7fbce4ad571c34e4ac0416069139927050f24762ae4f7705",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "918ee84c064c58be10e88f424fcf0657a877a0b1",
      "provenance": "Original Glueyneo host-side portability helper for first-party tests and tools.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/check_runtime_host.py",
      "sha256": "f0cd40161c82f444adc3b8d1d880ba325f020bb7d846ba539ec6fd4a28d923e1",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "2a642ed75bfdf8e6809cad14b9f0e537cbb6b401",
      "provenance": "Original Glueyneo runtime host-call source audit and exact pinned-source controls; no commercial media or third-party implementation is copied into this script.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/check_runtime_storage.py",
      "sha256": "13dd5b9b63c1703fed1450ccb874d709ab2cd0e8282fe2600dba03336e72f519",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4c99656605781aea7eedec72502d495c3567d136",
      "provenance": "Original Glueyneo writable-storage audit for the runtime library; standard library only",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/check_security_register.py",
      "sha256": "12a1204e03f899bc5465ce259db6ee11ea0eabd048ff13b5fea4d83272a21340",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "856592e5ae89c9ec2a56c6651c59ffacc778e836",
      "provenance": "Original Glueyneo security register blocking-count invariant.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/test_check_runtime_host.py",
      "sha256": "7c45f3418555428d056322b167d760bd524755d3eb1c9c97de5447118f72a9e9",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "2a642ed75bfdf8e6809cad14b9f0e537cbb6b401",
      "provenance": "Original Glueyneo synthetic regressions for runtime host-call classification and immutable source mutation rejection; no commercial media is included.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/test_check_runtime_storage.py",
      "sha256": "b19bfcd11dd48341c2609e9778b7b05472ccdc856959ca793b40a70d5ed4e4ae",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4c99656605781aea7eedec72502d495c3567d136",
      "provenance": "Original Glueyneo canned nm-output tests for the runtime writable-storage audit",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/test_check_security_register.py",
      "sha256": "fe8de1328a6d623a7184d9635cd01ca9ab72cf62a47c9f826f19c9afc0fcb4d3",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "138a8676471f16333c2118c017c616e9a0e587dd",
      "provenance": "Original Glueyneo mutation tests for the security register invariant.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/test_g3_source.py",
      "sha256": "9b63b86ce9da464007d3f62faa98e16cd384529d94fb8d40f2e3e0105efbfaf1",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "411df7505394592cef0e497658fc2d78b2f34622",
      "provenance": "Original Glueyneo specified-oracle regressions for the immutable Phase05 historical G3 source disposition; synthetic controls contain no commercial input data",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/test_independent_review.py",
      "sha256": "47d0f065d17fc5ba86e17810a0763bb4df139ba97b1ed3bb15833df9f341ba60",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "d5a41a4f0b9fc36c56869c4961d7d88cdd571fe4",
      "provenance": "Original Glueyneo tests for the independent-review containment, verdict and transcription gate",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/test_private_paths.py",
      "sha256": "bdf3dd45114592d72509e3ffdd8ae84b4b516a715c0f375de3988bda9b67721f",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "7e1d40a57e94c91194eac42539de15f8b3b97724",
      "provenance": "Original Glueyneo regression tests for private-path redaction and public-sink scans.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/tools/test_verify_playable.py",
      "sha256": "e85a315ee97e1e74215297208eff3e7e6deb678bf8c6aeb4d7581f4e9f42f773",
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "bbf87603d9dcdfd5773b75ae1a035f209557ca2c",
      "provenance": "Original Glueyneo behavioral tests for the playable qualification verifier.",
      "notice": "LICENSE",
      "bytes": 278062
    },
    {
      "path": "tests/workflow/fixtures/phase08-prohibitions-clean.json",
      "sha256": "a58ad8208f9845a946ada80639d8069e0ae9d333381fb5ecd60e9e3928bbc3cb",
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "0c93ddbc0f0255739b38286e3c127f09939e866c",
      "provenance": "Original Glueyneo synthetic Phase 08 prohibition control data; no commercial game, production firmware, or captured media bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/workflow/fixtures/phase08-prohibitions-violation.json",
      "sha256": "5df5851cd8d5f4ccff125a21f4619eba25de6840de6f91c1e10505fc29bbebaf",
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "0c93ddbc0f0255739b38286e3c127f09939e866c",
      "provenance": "Original Glueyneo synthetic Phase 08 prohibition control data; no commercial game, production firmware, or captured media bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "third_party/chips/NOTICE.md",
      "sha256": "4d0ae584b0c546f3e58e8bce9c4153c11e79d423dc39e4d54f1110f0c16d78c2",
      "kind": "dependency-notice",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "4319f727fbd0284b0004957b19d0c2cbc5dc073a",
      "provenance": "floooh/chips; unchanged z80.h and retained upstream grant in third_party/chips/NOTICE.md",
      "notice": "third_party/chips/NOTICE.md"
    },
    {
      "path": "third_party/chips/z80.h",
      "sha256": "6ca70ffd91b1bdbaf00f7a41e7092b326145fd1c95dcdd7bb01183370de734f3",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "floooh/chips; unchanged z80.h and retained upstream grant in third_party/chips/NOTICE.md",
      "notice": "third_party/chips/NOTICE.md"
    },
    {
      "path": "third_party/libretro/NOTICE.md",
      "sha256": "982e1e5cdb844c1c98cd3073228f49226edd67a64e26536e9a518cc31b532880",
      "kind": "dependency-notice",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "libretro/libretro-common; immutable source and retained MIT grant in third_party/libretro/NOTICE.md and libretro.h",
      "notice": "third_party/libretro/libretro.h"
    },
    {
      "path": "third_party/libretro/libretro.h",
      "sha256": "c928d8f176b4e4bc45ee2a41ef236d25cc19e9bc2abc2e2e4c32cf08d6423801",
      "kind": "dependency-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "libretro/libretro-common; immutable source and retained MIT grant in third_party/libretro/NOTICE.md and libretro.h",
      "notice": "third_party/libretro/libretro.h"
    },
    {
      "path": "third_party/unity/LICENSE.txt",
      "sha256": "ec6cf55f05ba2aa538b9677b2481b9ac14a87c63594fce8a0677d4f71c583980",
      "kind": "dependency-notice",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6ecfa4b98032478bb8f84730d9e8123bfebb5aee",
      "provenance": "ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355",
      "notice": "third_party/unity/LICENSE.txt"
    },
    {
      "path": "third_party/unity/PROVENANCE.md",
      "sha256": "c6666a2ed5b5f44efc9bc5553a0485fd49a23cdf1e64c33da8810d67362c03ce",
      "kind": "dependency-provenance",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6ecfa4b98032478bb8f84730d9e8123bfebb5aee",
      "provenance": "ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355",
      "notice": "third_party/unity/LICENSE.txt"
    },
    {
      "path": "third_party/unity/src/unity.c",
      "sha256": "a6cc4b143075a03317d72c760b5ed67a4a12eeda1242f575464ad23f34042275",
      "kind": "dependency-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6ecfa4b98032478bb8f84730d9e8123bfebb5aee",
      "provenance": "ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355",
      "notice": "third_party/unity/LICENSE.txt"
    },
    {
      "path": "third_party/unity/src/unity.h",
      "sha256": "b30ba4db1e0be1a1f6c862d359d73c91025a114977e41d3dad17103363804334",
      "kind": "dependency-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6ecfa4b98032478bb8f84730d9e8123bfebb5aee",
      "provenance": "ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355",
      "notice": "third_party/unity/LICENSE.txt"
    },
    {
      "path": "third_party/unity/src/unity_internals.h",
      "sha256": "35bffad23ebc533977291e7a848c646027513572268fbfa9bd03d5ec21ee818a",
      "kind": "dependency-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "6ecfa4b98032478bb8f84730d9e8123bfebb5aee",
      "provenance": "ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355",
      "notice": "third_party/unity/LICENSE.txt"
    },
    {
      "path": "third_party/ymfm/LICENSE",
      "sha256": "2d2e9213c170a9866c616fa85b6da993a6724e10befc61f468ed9bfb84c4691c",
      "kind": "dependency-notice",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes and Glueyneo reset and checked continuation patches in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/NOTICE.md",
      "sha256": "e324bc90f809fc78ea86a2c2e5131ffac81a69e636397d9ec8d713ab4ce5005e",
      "kind": "dependency-notice",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "aa8deb65a24ae49da6ea2b1bf176d241336b80cd",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes and Glueyneo reset, checked continuation, and 04-09 read-only relation accessors in third_party/ymfm/NOTICE.md; existing documented continuing SSG envelope counter restore-range repair recorded in the same notice and commit aa8deb65; upstream revision and license unchanged",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm.h",
      "sha256": "cfee36f433c6ddb705e33448f58b4792634f99f3702c3b56618727e6c871dc9b",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "3dffd011e815ec4c376caecb4d4ee55a1aaac0bb",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes, Glueyneo lifecycle/checked-state patches, and 04-06 test-only allocation instrumentation in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm_adpcm.cpp",
      "sha256": "c02fee503f12472e8450b24a4869dc1f4430575d9343cce7c3abdee2394b2a37",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "3dffd011e815ec4c376caecb4d4ee55a1aaac0bb",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes, Glueyneo lifecycle/checked-state patches, and 04-06 test-only allocation instrumentation in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm_adpcm.h",
      "sha256": "7f60f28e358265f878fa82381d61779f39a74392eea538e0a5d89ef50feb7f47",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "6a72a014262d0bf5edfe1313215fd746ac880777",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes and Glueyneo reset and checked continuation patches in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm_fm.h",
      "sha256": "ea4e9d89f16208b878d70d7015ae7e2adbd01a24323d3ca3208040f78475a8e3",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "3c4f97f53be11a0f6750dd17cc40e836fc142785",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes, Glueyneo reset/checked continuation patches, and 04-09 read-only relation accessors in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm_fm.ipp",
      "sha256": "46a31435d24393d15f0a3c78a6c37e80e7b92f39c48f9f80b91f21f4ec86610c",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "3dffd011e815ec4c376caecb4d4ee55a1aaac0bb",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes, Glueyneo lifecycle patches and 04-06 test-only allocation instrumentation in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm_opn.cpp",
      "sha256": "7ff2a907be4af34e3422f16569b591184f93d44e682d46b2f34e91be36a56af4",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "7bff1e7660aab6e4917c3f1c6b5a233fec51203a",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes, checked continuation and 04-08 EOS-range correction in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm_opn.h",
      "sha256": "8b5881221fa0f26712421d34454cba942a68b85e6e394c7b4cc71c8cbe09af84",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "3c4f97f53be11a0f6750dd17cc40e836fc142785",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes, Glueyneo reset/checked continuation patches, and 04-09 read-only relation accessors in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm_ssg.cpp",
      "sha256": "65a6572eb7dde4ea77c1eacc9918b3993be964350343d506837f01a9d480d3b9",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "aa8deb65a24ae49da6ea2b1bf176d241336b80cd",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes and Glueyneo reset and checked continuation patches in third_party/ymfm/NOTICE.md; existing documented continuing SSG envelope counter restore-range repair recorded in the same notice and commit aa8deb65; upstream revision and license unchanged",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/ymfm/src/ymfm_ssg.h",
      "sha256": "27966b0887fe98f2d06a96be2776c911107e2f2a13a64f9a349e1ffc19cf7584",
      "kind": "dependency-source",
      "license": "BSD-3-Clause",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "aaronsgiles/ymfm selected closure; source ancestry, exact hashes and Glueyneo reset and checked continuation patches in third_party/ymfm/NOTICE.md",
      "notice": "third_party/ymfm/LICENSE"
    },
    {
      "path": "third_party/zlib/LICENSE",
      "sha256": "e32ff4e00d9d94930537635291da39e7e612703334bf6fde8c7f1686fe8a45a2",
      "kind": "dependency-notice",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/adler32.c",
      "sha256": "9cd1443a24ff2a3053961695bd432035c58347386a420d3388232376ebabe211",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/crc32.c",
      "sha256": "da37f3483e77c20f64c28cf55d62d7bed9d62af33eb401be906835d84539b9c9",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/crc32.h",
      "sha256": "9a2223575183ac2ee8a247f20bf3ac066e8bd0140369556bdbdffc777435749e",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/gzguts.h",
      "sha256": "db7690315cda93c0742701365d5218932ff0e2e6b8713c95019553502ada7d2b",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/inffast.c",
      "sha256": "f96787a11bb7131ffd2221fb40db27f6a5a1dfb12f59c0bc388807010749c34a",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/inffast.h",
      "sha256": "05cc5dc9ff1da7b8b52a4bd8bda0d8a5c236a2f39efe84b941516ea13857e6c5",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/inffixed.h",
      "sha256": "fd7c4b1dbdacb283421d0675744aaecda44e840e183b5131448bac94564f6adb",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/inflate.c",
      "sha256": "90221ea7d762e7044057f6ad5013e969086c6ba3d3051716b7aa786d7a6362ec",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/inflate.h",
      "sha256": "e6a43bd0e24ab2cf5fa1dca630859e9a2f6a721f033f75faf179f5c0299e4fe2",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/inftrees.c",
      "sha256": "f7ee9ce5925fc9d1579c76e574feed85f5ca4ccddc446a7795578854bbc65743",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/inftrees.h",
      "sha256": "d3a7ea301d8ec514823d052a2e42af4636bc81a0cf07052f526030f208068fb8",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/zconf.h",
      "sha256": "cb7c2c84211473b4699223edd363d3207b43b9578e739b5bf638f42204ea6e0f",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/zlib.h",
      "sha256": "818667d6ab6a37fe7469cb06a7f0cb2c2cb2f2c948a03e5accf1a4a74bf3020a",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/zutil.c",
      "sha256": "1279908a15580224a2c1f377555ffdd150327fed71801aa77fc35978dcb741c8",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "third_party/zlib/zutil.h",
      "sha256": "a12243cc6d338ffad0c8e3500fbc05bc7fdcdc25a469393b1c2f7e5df307fff3",
      "kind": "dependency-source",
      "license": "Zlib",
      "rights": "affirmative",
      "source_revision": "88c4e8514f5f734e418b25b9fb3777353f12e12e",
      "provenance": "madler/zlib 1.3.2 inflater/CRC closure; immutable origin in docs/mvs-media.md and CMakeLists.txt; upstream grant retained",
      "notice": "third_party/zlib/LICENSE"
    },
    {
      "path": "tests/mvs/test_replay_route.py",
      "sha256": "dfbc95b78c966e3bdf0c6638eead254a8384b57e74cde53c41974f83d1250de1",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "b369d1ac892a6d9c21180fc1fc8b904cfc28cf6c",
      "provenance": "Original Glueyneo private route replay tool tests; no commercial media, BIOS payloads, private captures, or local receipt bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_qualify_local_lastresort.py",
      "sha256": "1f7eca87462f8a346479a443a99021d369dcee8a386ca90f56032e59eb3293bd",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "8fdde265622e7aedcb38761a66ecd4bbbdd4c59f",
      "provenance": "Original Glueyneo private Last Resort route driver tests; no commercial media, BIOS payloads, private captures, or local receipt bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_qualify_local_neobomberman.py",
      "sha256": "21a1cb4a97d7531bc2160a4a2aefcc3075862a8f9807e33a0eda7cd14f3193e7",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "8fdde265622e7aedcb38761a66ecd4bbbdd4c59f",
      "provenance": "Original Glueyneo private Neo Bomberman route driver tests; no commercial media, BIOS payloads, private captures, or local receipt bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_qualify_local_lastblad.py",
      "sha256": "056ed25e7e3e18986c3a4b19e254d5bd9732d51c4f4e6fa244958c6ffb75f66b",
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "36cb89ea364744a43a3b6a5fe81933a95155ee08",
      "provenance": "Original Glueyneo private Last Blade coverage driver tests with no commercial media, BIOS payloads, private captures or local receipt bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/glueyneo-contract.diff",
      "sha256": "15895aaa43748186e3e481664ec485c8247dd2f374f37f253a4bf677364e4816",
      "bytes": 6163,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "edbfa9e5ffd2e7034a4d8c385cf52b10e5c22e43",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_bundle.c",
      "sha256": "6fac4a18cccaf7379e1b7b22bfc23ddd4d6bc6f2ab01ab8af6dc36707e36602c",
      "bytes": 2295,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "41b08e3ef8894c43a877f6755f76445af2843b48",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_bundle.h",
      "sha256": "f1e3c18c268cd619db89256ef12751ba36b69306e1c00e7658f78b2d5e081820",
      "bytes": 974,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "41b08e3ef8894c43a877f6755f76445af2843b48",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_compare.py",
      "sha256": "80304a91dc9c8acd1a4faf87994cdb5abd400c0d5e396f21ccfde45da3a4c64c",
      "bytes": 16323,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "c86e54796d6fd1aac1bd0bb3faf531e3d1f8dc7c",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_dispatch.c",
      "sha256": "2fba3a9f691344c7717614d5601b907f53f352d0c48cfb391554b16bc766ea1d",
      "bytes": 4242,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "33c3cfe6215a91b1956df1769672c467632234b9",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_dispatch.h",
      "sha256": "41b37d9dd3536829fc3718d3faded51ca5109fbdefec5e7d7cc1e217c3ee290d",
      "bytes": 3106,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "33c3cfe6215a91b1956df1769672c467632234b9",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_harness.c",
      "sha256": "562793f8d26934b296ea29595ed2dee83858be82603610e8983b2186b7b97444",
      "bytes": 76710,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "2dbd67995a5259eab8338705277067ae8ae5b294",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_host.c",
      "sha256": "2b16422625da50cd9b186e75c4d4659d65def12b3adb154de64bd56ee0c510f5",
      "bytes": 14029,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "261515f9dd76a8bd96c1945b0219b6d4c4cc7c68",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_host.h",
      "sha256": "09699c129ddb000cb3777154bb95375d9fa6bd225bac3f2c0aab88edd1d38e72",
      "bytes": 4684,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "261515f9dd76a8bd96c1945b0219b6d4c4cc7c68",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_native_reference.c",
      "sha256": "ba8d46d3b15c881352da16628f16f7bc9afb3ab580d290c358b7f11599a9e261",
      "bytes": 11961,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "41b08e3ef8894c43a877f6755f76445af2843b48",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_trace.c",
      "sha256": "e9495abb9378eb1338916ea6e51a61e18d1c505da61c9226c8abbe64c1f6fd84",
      "bytes": 16774,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "c86e54796d6fd1aac1bd0bb3faf531e3d1f8dc7c",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/libfuturo/lf_trace.h",
      "sha256": "cf039ea658bb52448c9543c62c166f58ebd7d72b960da66a23022ba056cd2e1e",
      "bytes": 4633,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "8f3791162b931709357895e5e274890799e11685",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/collect_lf_evidence.py",
      "sha256": "9db2ef195fcfa6988958461444d93a4cb9f1674c5e77e8b440a02fb27bd5164a",
      "bytes": 38205,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "c86e54796d6fd1aac1bd0bb3faf531e3d1f8dc7c",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/run_lf_harness_private.py",
      "sha256": "2e916856bea97b9a77d158947268930cd74dbf85a1d51028b1e812cd1e7312d0",
      "bytes": 16202,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "1c649c2c3a2d306d08457d6a9116a3bb65ea34fc",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_lf_harness.py",
      "sha256": "9e219d608d0b97f0bdfcfac2b1bf14c16c1f019ca87a4097e516fcc331535fa4",
      "bytes": 23567,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "c86e54796d6fd1aac1bd0bb3faf531e3d1f8dc7c",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_lf_harness_controls.py",
      "sha256": "d9c3b5f7e8cae8ccf23fe5fb0982ef6ccb188076ebf8cfd66f4745eb0a556869",
      "bytes": 12935,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "3778775820f2da3fead144376eb06957bf805ad2",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_lf_harness_private.py",
      "sha256": "f27809e1edd3a275bc6f2aab61f5c9b08802def700fda86a20d9cecbbdf0251b",
      "bytes": 7040,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "1c649c2c3a2d306d08457d6a9116a3bb65ea34fc",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_lf_harness_process.py",
      "sha256": "3d57d9ce7b72854ad78d03123aca7437693af9fdd41b9b8e7492f12e3eb24cb3",
      "bytes": 26924,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "3778775820f2da3fead144376eb06957bf805ad2",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_contract_conformance.py",
      "sha256": "b143968744bcc7f67e4225a6972c12ecc60bbee42fe6e8aa89d521e433626686",
      "bytes": 22226,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "431ef40f0d99df6ff28bf8c5cd875293741b6f85",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_contract_diff.py",
      "sha256": "d08a27a14b8e627b353586faac79c2a6082045fbd9ddc7970cdefe0fcb66b52b",
      "bytes": 6668,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "0175d7326d0fa653ceac635a4c9032c671efe5b4",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/sdk/test_libfuturo_link_audit.py",
      "sha256": "549e71e7180ada3c6b26d99895ea27d363edf89861f93c5ab3e94f900547a484",
      "bytes": 11150,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "11303e05edc33f038c3cbe213befeee274ba6417",
      "provenance": "original Glueyneo test and harness work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/golden_set_tables_v1.h",
      "sha256": "16a3737d4d8078f6d6b1f3e76faa259ea77531b9d0def1220013bbdc5378fef9",
      "bytes": 8158,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "2d9d3b60db43f704ce223bd6ecd79fd2283d84a9",
      "provenance": "original Glueyneo corpus compatibility golden capture",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_corpus_tables.c",
      "sha256": "757aa56c53568e46d3d5b6d3eb4b7b4494cfa88b941f8192bc7ed5e1c048987c",
      "bytes": 6533,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "2d9d3b60db43f704ce223bd6ecd79fd2283d84a9",
      "provenance": "original Glueyneo test work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_corpus_manifest.py",
      "sha256": "6bea9530f880dc8f829190dbe15f8bd786413609b6ac5b9e82da900143bb4fee",
      "bytes": 44585,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "10a865c20ce70276a9d2abc2cc29bc9ee48ff064",
      "provenance": "original Glueyneo test work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_corpus_protection.py",
      "sha256": "6a60cb0f1792e996415dc82c4532c3b73565c6f66c27a2e7b1f2abc4909b1a7e",
      "bytes": 31164,
      "kind": "test-source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "4f1499e244a0c0a685c2e3a8a56ec3994ab8bf38",
      "provenance": "Original Glueyneo generation, catalog-agreement, Sengoku 3 declaration, deferred protected-board declaration and CMC table/vector protection tests; synthetic formula-derived vectors only, no game, BIOS, capture or private media bytes.",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_corpus_receipt.py",
      "sha256": "c328488a23c064ad17821aee17d00c4fcf684e42a6abd42d0912c54d46064ad6",
      "bytes": 56219,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "bfea9d191bcbe9132d9657117db9cfd7b84477ec",
      "provenance": "original Glueyneo test work",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_corpus_run.py",
      "sha256": "0d969b2e17b4992a48eee64905145b74b88651626061f147d63f836c9091175f",
      "bytes": 39934,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "906a14a8927f6a60e2ca8cf588f58c173869ca24",
      "provenance": "original Glueyneo corpus orchestrator, partial-run, dedup, cleanup and privacy tests",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_corpus_baseline.py",
      "sha256": "98be96946ee08aeb8e2fc43dc3ebc1c8bec72c231d079d4bc009e7ec4af3d8fe",
      "bytes": 36346,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "500f13267c8a7812b70ffe78cbdd4ac23c1dc38e",
      "provenance": "original Glueyneo 3-way baseline, denominator, caps, partial-run and identity-binding tests",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/test_breadth_ladder.py",
      "sha256": "dc5b6c1aadb345a483b0cd752d912c8221f2b5ba5f3b73658248ba84cece8467",
      "bytes": 28643,
      "kind": "source",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "406137f8573c18707df7c836769e33ed8b476ae2",
      "provenance": "original Glueyneo claims-ladder predicate, projection, privacy, tracked-artifact and report tests",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/fixtures/corpus-inventory-synthetic.json",
      "sha256": "76d6c1b3d564103b8cac02bd6bd2b10599d1fa204ce2d5bf0bf04a8b8d89d03c",
      "bytes": 339,
      "kind": "fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "af9895272b256278b90a72db43d5db049f2d3073",
      "provenance": "original Glueyneo corpus test fixture",
      "notice": "LICENSE"
    },
    {
      "path": "tests/mvs/fixtures/corpus-overlay-synthetic.json",
      "sha256": "7543ccbbef531e522f41a3bf8e335aa2288a694988f1b04682d18ecef0e1cfe8",
      "bytes": 346,
      "kind": "fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "af9895272b256278b90a72db43d5db049f2d3073",
      "provenance": "original Glueyneo corpus test fixture",
      "notice": "LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/LICENSE",
      "sha256": "9b9e332ee11019f131e945d40e20ab0c48b52921754dc03fe62cc85b579e6c61",
      "bytes": 1072,
      "kind": "dependency-notice",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/PROVENANCE.md",
      "sha256": "268dc9cb6d38d0d88ab4bbe001cb48bea6186c216fd2fabe9d24dd1fe100195e",
      "bytes": 3333,
      "kind": "dependency-provenance",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "a7034c6ae57cf369efb32b10a8a9600cd9cf9430",
      "provenance": "original Glueyneo provenance for SingleStepTests/m68000 commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/decode.py",
      "sha256": "ff1302cd475840765c5afa86563c90c42bce47a6684c208b7f2df1efed1e827b",
      "bytes": 3937,
      "kind": "test-tool",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/MOVE.b.json.bin",
      "sha256": "b4400d361e6ef1f6dada70c613e95039161ad8142dfcb64b5cfa27bd5ee24959",
      "bytes": 1025934,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/MOVE.w.json.bin",
      "sha256": "11c25e839789cb3902d12c0901b707fc5d039008424013375a03d6216efdf653",
      "bytes": 1464661,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/MOVE.l.json.bin",
      "sha256": "5b3c5b8de96ca76bfc2b12033541f31048d12a17172f6f286f59314450e8cc15",
      "bytes": 1516956,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/TST.b.json.bin",
      "sha256": "289681ae49b0a58b412663488c288bade03748638399aeeb4ed8fdd64d17dc2d",
      "bytes": 893652,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/CLR.b.json.bin",
      "sha256": "7f6d569ed57b5bf3e57e422802bb256884f2290e641ca5e6279376e5ee23170c",
      "bytes": 944546,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/BCHG.json.bin",
      "sha256": "a5508b0dda62f57553e7d4d7a4cb6fd2cf1f16c27d8beb883a6978853ed3a285",
      "bytes": 964311,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/BTST.json.bin",
      "sha256": "085509a4341a447a3b9c83ffd73bda15402ddb409e30e875e507a290ac32b074",
      "bytes": 917582,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/BCLR.json.bin",
      "sha256": "2a5ce0b7e656a74c4bf4eb6cf0bf52cf00a3717b34d853cd563545047853902f",
      "bytes": 963490,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    },
    {
      "path": "third_party/singlestep-m68000/v1/BSET.json.bin",
      "sha256": "90249455984d1b9fe03f85f4739a7535142653084b472fa8c17246aebdf57bab",
      "bytes": 967851,
      "kind": "test-fixture",
      "license": "MIT",
      "rights": "affirmative",
      "source_revision": "64b253116a3de04aaac4346c43680960dc9b67e5",
      "provenance": "SingleStepTests/m68000 immutable commit 64b253116a3de04aaac4346c43680960dc9b67e5",
      "notice": "third_party/singlestep-m68000/LICENSE"
    }
  ]
}
```

## Corpus metadata

The versioned MVS corpus manifests, generated C tables and `GNSET` descriptor
are derived from pinned public MAME metadata vendored under
`corpus/source/mame-31e52312/`. `hash/neogeo.xml` is CC0-1.0 at revision
`31e52312c59e4d60d70235118bcbccd220f5232e`; `neogeo-shared-rows.txt` is a
verbatim BSD-3-Clause declaration extraction from the same revision's
`src/mame/snk/neogeo.cpp`, with the upstream author contact removed to satisfy
the publication rules. `corpus/source/PROVENANCE.md` records the full-file
`hash/neogeo.xml` digest, the tracked extraction's own byte count and SHA-256,
and the pinned full `neogeo.cpp` digest; `tools/mvs/make_corpus.py` asserts the
extraction identity before generation. Neither file is
a redistribution grant for game or BIOS media. The generated manifests and
catalog contain only public member identities (name, size, CRC-32, SHA-1) and
the pinned source digests; they contain no private paths, archive bytes or
private media hashes. `corpus/source` is scanned for publication but excluded
from the release source archive; the generated outputs are shipped. The seven
new `tests/mvs/` files are original Glueyneo work under the repository MIT
license and are recorded in the inventory below.

The CMC42/CMC50 protected-board work adds a pinned source snapshot under
`corpus/source/mame-31e52312/`: `prot_cmc.cpp`, `prot_cmc.h`, `cmc.cpp`,
`cmc.h` and `BSD-3-Clause.txt` are verbatim copies from the same MAME revision
(`src/devices/bus/neogeo/` and `docs/legal/BSD-3-Clause`), with their byte
counts and SHA-256 recorded in `corpus/source/PROVENANCE.md`. The host module
`src/host/neogeo_cmc.c` is an original C reimplementation derived from that
BSD-3-Clause snapshot; it keeps the upstream copyright-holder notice and is not
a copy of MAME source, and MAME is not linked. The generated header
`corpus/generated/neogeo_cmc_tables.h` is extracted from the same snapshot and
is a third-party derived work: its notice is retained in the header, and the
pinned snapshot is excluded from the release source archive while the generated
header is shipped. None of these files grants redistribution rights for game or
BIOS media.

## Unknown and excluded material

There is no affirmative record for game ROMs, BIOS images, private save states,
capture files, or external test corpora; none may be included. The experimental
Musashi candidate and its source history are also excluded from the release
archive. No item with unresolved ownership or redistribution rights is treated
as permitted. A specific new item requires written rights confirmation from its
rights holder, tied to its exact immutable bytes, before it can be added.

## Evidence boundary

Current installed verification includes the original sound consumer through real
relocated static/shared packages, with tone/fire/release and exact current-native
PCM/video comparison. Public source and private selected-game evidence remain
separate; no private media/output enters source archives or CI.

The scanner checks path, digest, immutable provenance fields, affirmative record
status, and notice presence. It does not provide legal advice or establish that
the cited license applies. GitHub secret scanning and push protection are an
additional backstop. On 2026-10-06, the GitHub repository API reported secret
scanning and push protection enabled for `szTheory/glueyneo`. No seeded live
credential was used to test the detectors.
