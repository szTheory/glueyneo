# Release rights inventory

This inventory applies to public source and release archives. An affirmative row
records the project's basis for distribution; scanner findings do not determine
whether that basis is legally sufficient. Every listed path is bound to its
current SHA-256 digest and must retain the named notice. Unknown items are
excluded from release inputs and block the gate.

The Unity source is the four-file subset copied from upstream commit
`b6763fbd9cedfacaa89e2ad9fd00d615a234e355`. Its upstream MIT license is retained
in `third_party/unity/LICENSE.txt`. Diagnostic and public playable fixture
recipes, manifests, guest source, and assertion contracts are original
Glueyneo work under the repository MIT license. The experimental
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
History-absent rule: a cited revision is history-absent when it does not resolve, or when it resolves but is neither an ancestor nor a descendant of the checked head (unrelated history, for example a squashed-away feature branch whose objects a local clone still holds). Ancestor and descendant revisions are always strict, and unlisted rows are strict in every case. A local squashed repository that still holds the branch objects and a fresh clone without them behave identically: both tolerate an allowlisted, pin-matching row, and both are strict for an unlisted row. A listed pre-ship row of the first-playable-game milestone branch (cited revision not reachable from `git merge-base HEAD main`) whose revision is history-absent (as after a squash merge, in a fresh clone or in a local clone still holding the branch objects) is instead accepted, permanently, when the committed file at the checked head hashes to the recorded sha256 and the row's own pin (the canonical digest of this item) matches, and is reported as `unverifiable-history`; editing the item voids that pin until the pre-ship `--history-allowlist write` runs; see docs/testing.md "History gates after a squash merge". By convention
the refresh procedure writes the last commit that changed the file; that is a
convention, not part of the definition, and the gate does not check it.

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
    {"path":"fixtures/diagnostic/manifest.json","sha256":"ebb879930846d354e36991d30dc4ba09bf37be8410bd1e2e490330b5183432ce","kind":"fixture-manifest","license":"MIT","rights":"affirmative","source_revision":"9e2be4ce4bbf987f599a97199cfc1917b63ee782","provenance":"Original Glueyneo diagnostic fixture metadata at the bound repository revision","notice":"LICENSE"},
    {"path":"tests/cpu/fixture-manifest.json","sha256":"015cbbca8b6898228164ca768629c39ccaa5c2f624c79f0206a0ac0d62ae3bba","kind":"fixture-manifest","license":"MIT","rights":"affirmative","source_revision":"5ed70a61abbfef82e9cea9a68369cac9a34f629c","provenance":"Original Glueyneo CPU fixture inventory at the bound repository revision","notice":"LICENSE"},
    {"path":"tests/cpu/guest_fixture.c","sha256":"3a85140f2c50f0958d15b4d028108539a84486016c6931f8304b533f8889a83d","kind":"fixture-source","license":"MIT","rights":"affirmative","source_revision":"6ecfa4b98032478bb8f84730d9e8123bfebb5aee","provenance":"Original Glueyneo diagnostic fixture recipe at the bound repository revision","notice":"LICENSE"},
    {"path":"tests/cpu/guest_fixture.h","sha256":"12b0156be07ff491870da8be98ae9b4b853e883f0b52f8f52917deaff2e7381c","kind":"fixture-source","license":"MIT","rights":"affirmative","source_revision":"6ecfa4b98032478bb8f84730d9e8123bfebb5aee","provenance":"Original Glueyneo diagnostic fixture interface at the bound repository revision","notice":"LICENSE"},
    {"path":"tests/cpu/isolation_fixture.h","sha256":"f53554e48a270accd9cdba59e7fbd588f2097afe1d9f961f7d4ab02606acfab8","kind":"fixture-source","license":"MIT","rights":"affirmative","source_revision":"fc45d7d9d7113412cac82f483be35cb6ce41e3e5","provenance":"Original Glueyneo CPU isolation fixture at the bound repository revision","notice":"LICENSE"},
    {"path":"tests/owned_cpu/isolation_fixture.h","sha256":"d937309249e972d274fe865fb7666e87207423db4f6d51b9326d65ef51a159ba","kind":"fixture-source","license":"MIT","rights":"affirmative","source_revision":"6dee7250da17a958f504608f907dafa4c06df97b","provenance":"Original Glueyneo owned CPU isolation fixture at the bound repository revision","notice":"LICENSE"},
    {"path":"tests/sdk/guest_fixture.c","sha256":"bf647458d5bb8e362d66876432f30c774924600de44c7ac97a4110d57174d8cb","kind":"fixture-source","license":"MIT","rights":"affirmative","source_revision":"73ef17d28012a80eea845ca9b014566bc4b88f25","provenance":"Original Glueyneo SDK diagnostic fixture recipe at the bound repository revision","notice":"LICENSE"},
    {"path":"tests/sdk/guest_fixture.h","sha256":"09811d20d1556a2a356ee0ee86afeb1b811ff8b3f764a160e76c2de94f1865a1","kind":"fixture-source","license":"MIT","rights":"affirmative","source_revision":"73ef17d28012a80eea845ca9b014566bc4b88f25","provenance":"Original Glueyneo SDK diagnostic fixture interface at the bound repository revision","notice":"LICENSE"},
    {"path":"third_party/unity/PROVENANCE.md","sha256":"c6666a2ed5b5f44efc9bc5553a0485fd49a23cdf1e64c33da8810d67362c03ce","kind":"dependency-provenance","license":"MIT","rights":"affirmative","source_revision":"b6763fbd9cedfacaa89e2ad9fd00d615a234e355","provenance":"ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355","notice":"third_party/unity/LICENSE.txt"},
    {"path":"third_party/unity/LICENSE.txt","sha256":"ec6cf55f05ba2aa538b9677b2481b9ac14a87c63594fce8a0677d4f71c583980","kind":"dependency-notice","license":"MIT","rights":"affirmative","source_revision":"b6763fbd9cedfacaa89e2ad9fd00d615a234e355","provenance":"ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355","notice":"third_party/unity/LICENSE.txt"},
    {"path":"third_party/unity/src/unity.c","sha256":"a6cc4b143075a03317d72c760b5ed67a4a12eeda1242f575464ad23f34042275","kind":"dependency-source","license":"MIT","rights":"affirmative","source_revision":"b6763fbd9cedfacaa89e2ad9fd00d615a234e355","provenance":"ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355","notice":"third_party/unity/LICENSE.txt"},
    {"path":"third_party/unity/src/unity.h","sha256":"b30ba4db1e0be1a1f6c862d359d73c91025a114977e41d3dad17103363804334","kind":"dependency-source","license":"MIT","rights":"affirmative","source_revision":"b6763fbd9cedfacaa89e2ad9fd00d615a234e355","provenance":"ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355","notice":"third_party/unity/LICENSE.txt"},
    {"path":"third_party/unity/src/unity_internals.h","sha256":"35bffad23ebc533977291e7a848c646027513572268fbfa9bd03d5ec21ee818a","kind":"dependency-source","license":"MIT","rights":"affirmative","source_revision":"b6763fbd9cedfacaa89e2ad9fd00d615a234e355","provenance":"ThrowTheSwitch/Unity immutable commit b6763fbd9cedfacaa89e2ad9fd00d615a234e355","notice":"third_party/unity/LICENSE.txt"},
    {"path":"tests/cpu/ORACLE.md","sha256":"8a1f9c113ea4fe7608a41b2fedd856c69533a1009b07f9dda6dafd276dc93ade","kind":"test-oracle-documentation","license":"MIT","rights":"affirmative","source_revision":"14e7be15b8c9490157435a831efd32e07bee5ace","provenance":"Original Glueyneo CPU diagnostic oracle documentation","notice":"LICENSE"},
    {"path":"tests/cpu/audit-red-evidence.json","sha256":"e07a691f294baca90d0d1ff916cd65bb02551a2ffea15f965cfd5411476df62d","kind":"test-evidence-metadata","license":"MIT","rights":"affirmative","source_revision":"165022876f9bdb612c6b8841a04b8e112880c9d9","provenance":"Original Glueyneo CPU audit regression metadata; contains no ROM or BIOS bytes","notice":"LICENSE"},
    {"path":"tests/cpu/faults-red-evidence.json","sha256":"f4abb74a45b6566b26b72306de585b8a66bbc169c4e7b4f3140144cbd6f2f520","kind":"test-evidence-metadata","license":"MIT","rights":"affirmative","source_revision":"d5a535579f81b5e58f1d877d350b93786d50f387","provenance":"Original Glueyneo CPU fault regression metadata; contains no ROM or BIOS bytes","notice":"LICENSE"},
    {"path":"tests/cpu/isolation-red-evidence.json","sha256":"2f2fe2cace4fd274e8ba3c21317592e208f000d1b260cffeff2b06011e57f940","kind":"test-evidence-metadata","license":"MIT","rights":"affirmative","source_revision":"fc45d7d9d7113412cac82f483be35cb6ce41e3e5","provenance":"Original Glueyneo CPU isolation regression metadata; contains no ROM or BIOS bytes","notice":"LICENSE"},
    {"path":"tests/cpu/red-evidence.json","sha256":"948ac3d908b41d1b1a71724a5cd78896f554738ae8c7e6077c6f0f02839b1d78","kind":"test-evidence-metadata","license":"MIT","rights":"affirmative","source_revision":"6ecfa4b98032478bb8f84730d9e8123bfebb5aee","provenance":"Original Glueyneo CPU diagnostic regression metadata; contains no ROM or BIOS bytes","notice":"LICENSE"},
    {"path":"tests/fuzz/regressions.json","sha256":"a382aa1a124b6a5afce716b8be69c25053a4cbbc009b264ec94e39edac5386ac","kind":"fuzz-regression-metadata","license":"MIT","rights":"affirmative","source_revision":"615a6ac8bf678d1f9434ee769095f6eaf0df327e","provenance":"Original Glueyneo seeded SDK mutation regression inputs","notice":"LICENSE"},
    {"path":"tests/owned_cpu/ORACLE.md","sha256":"91a05830bc4662e5a3562c8296249c5440d6342fa70e3b5f4877294da18f067d","kind":"test-oracle-documentation","license":"MIT","rights":"affirmative","source_revision":"979d1da6d77bf8892a8c53ece66704cc644e34bc","provenance":"Original Glueyneo owned CPU acceptance oracle documentation, including the exact two guest instruction forms used by the playable fixture and the later guest-observed encodings with their Motorola citations","notice":"LICENSE"},
    {"path":"tests/sdk/ORACLE.md","sha256":"95778d8c4e37bac6c220aac47f32480b67284509cd4895176eece6755fd530a0","kind":"test-oracle-documentation","license":"MIT","rights":"affirmative","source_revision":"9e2be4ce4bbf987f599a97199cfc1917b63ee782","provenance":"Original Glueyneo SDK diagnostic oracle documentation","notice":"LICENSE"},
    {"path":"tests/fixture/ORACLE.md","sha256":"7e8a9e3321b6850ec1906f8a62f33578e3271e8c91ae9f4ea9b1d0cde3f508e2","kind":"test-oracle-documentation","license":"MIT","rights":"affirmative","source_revision":"b096b985c1b278ffb2d5ca4c35761f76ab72172c","provenance":"Original Glueyneo public fixture oracle, with primary CPU-manual and community board-reference ancestry; no hardware-truth claim","notice":"LICENSE"},
    {"path":"tests/fixture/public_guest.c","sha256":"597b3e01b9fc0d58328e37573d945a3b067e55604017683a084ffc1028788555","kind":"fixture-source","license":"MIT","rights":"affirmative","source_revision":"ca25ed4ce7ef3bf4b6c4c311c62f3bb1e0e8442e","provenance":"Original Glueyneo BIOS-free GNFX v1 guest, seed, bitmap, and deterministic output writer","notice":"LICENSE"},
    {"path":"tests/fixture/test_public_guest.c","sha256":"7c5c7a0e87cd339f885b7c8092737c13322462c1c352a66b1ce66f3c919981e1","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"59af51f76902cce1347a5f466ab027af0461827e","provenance":"Original Glueyneo native public-fixture assertions and generator entry point; contains no game or BIOS bytes","notice":"LICENSE"},
    {"path":"tests/fixture/rights-manifest.json","sha256":"d4de53c4359964180d2dbbeb05480bc022d721155947b4f80292341d4ad1b4ac","kind":"fixture-rights-manifest","license":"MIT","rights":"affirmative","source_revision":"6a5977cd7bab59f64ff83ae25cb252100c147a69","provenance":"Original Glueyneo public fixture source, assertion, generated artifact identity, and affirmative rights record","notice":"LICENSE"},
    {"path":"tests/fixture/check_fixture.py","sha256":"af07eafd0d387dd33beb4b890305895b97022bce967942597486c337953fba38","kind":"test-tool","license":"MIT","rights":"affirmative","source_revision":"4c55ac2e9b764a2b9f8251c61f6f450e29fe3569","provenance":"Original Glueyneo standard-library checker for fixture identity, CMake producer, deterministic rebuild, and rights metadata","notice":"LICENSE"},
    {"path":"tests/libretro/callback_harness.c","sha256":"3de23e9aabe2588b101d6ebdf5db39ba8a0200ccffee22e1d840660aeea584fb","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"ddcae18f595d12edf9f8c27ae1260cfca0488d80","provenance":"Original Glueyneo Libretro callback contract harness; no game or BIOS data","notice":"LICENSE"},
    {"path":"tests/libretro/retroarch_smoke.py","sha256":"8dc29ec29b2db4e8b66da9322fe8f16af63d952880a6552623bea7b7d13e6d00","kind":"test-tool","license":"MIT","rights":"affirmative","source_revision":"c31014f8dc026be33c1cf3b039b3ac47da5b22da","provenance":"Original Glueyneo bounded RetroArch smoke automation; no private media identifiers or bytes","notice":"LICENSE"},
    {"path":"tests/chips/Z80-ADMISSION.md","sha256":"3a6c332b872fd254ae27afee974e737f3d8a4b475eb5353df74b6befa8d61548","kind":"test-document","license":"MIT","rights":"affirmative","source_revision":"d9400b6152a1c08ed3a98f6f8c023e6283f36ca7","provenance":"Original Glueyneo qualification record; original prose and evidence table under the project MIT license.","notice":"LICENSE"},
    {"path":"tests/chips/check_ym2610.py","sha256":"a5782cd88d910a76b5dc74769b595a050ff776c90635b906026b5ec9e7acf9ef","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"d8d7437c029e07772560a0a058d519a05728ea94","provenance":"Original Glueyneo source-provenance check for the pinned YM2610 candidate; no third-party implementation is copied into this script.","notice":"LICENSE"},
    {"path":"tests/chips/check_z80_source.py","sha256":"b86187a26f3641b2dd69303d4bcf9948e9703eba02e8280a081b03e1b2a7d57c","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"21c6241b883595bd47d97761273738fb20b65b45","provenance":"Original Glueyneo source-provenance and inventory check for the pinned Z80 candidate.","notice":"LICENSE"},
    {"path":"tests/chips/test_ym2610.c","sha256":"0f35cd4ded2ce67f2081a6873e1feec34b55cf9b0060312afaaa283612d740c1","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"d8d7437c029e07772560a0a058d519a05728ea94","provenance":"Original Glueyneo test harness for the isolated YM2610 adapter; no commercial media or third-party test vector payload is included.","notice":"LICENSE"},
    {"path":"tests/chips/test_z80.c","sha256":"55a899b4ff040105b24ac4b27a74c02e65bf1b2ead9b9ebcc834409b13e1b327","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"d9400b6152a1c08ed3a98f6f8c023e6283f36ca7","provenance":"Original Glueyneo test harness for the isolated Z80 adapter; no commercial media or third-party test vector payload is included.","notice":"LICENSE"},
    {"path":"tests/consumers/test_playable_install.py","sha256":"f79e82969c82966082a3ab817560d75cd2d64a18f3268374a5254c8c347d077f","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"12ed41c9a8137805b0e289ebc5ad73b7c1514e2f","provenance":"Original Glueyneo installed-consumer qualification script.","notice":"LICENSE"},
    {"path":"tests/libretro/test_retroarch_smoke.py","sha256":"be7938025ce09cda6669040715d6682514eb61f63d252cd5c1d23f8542d70d4a","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"c31014f8dc026be33c1cf3b039b3ac47da5b22da","provenance":"Original Glueyneo structural Libretro smoke tests; they do not include private media or assert actual frontend behavior.","notice":"LICENSE"},
    {"path":"tests/mvs/fuzz_import.c","sha256":"9a7020e785dd061c1fb171d1fec472005b833d056c15ae0a4f3a6afdf87cb99e","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"a141dbb96b62a6883a681baeadae801f78f7fc1f","provenance":"Original Glueyneo bounded MVS importer fuzz harness and synthetic inputs.","notice":"LICENSE"},
    {"path":"tests/mvs/qualification_failure_driver.c","sha256":"a4930e8fa98fce3366e43311e670d68ddfbf0da913420915afc1c28e5a830157","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"893c5caeae1b81bb5e6e6ab6ba4683420f1360ee","provenance":"Original Glueyneo synthetic native MVS diagnosis driver; no commercial game or BIOS bytes are included.","notice":"LICENSE"},
    {"path":"tests/mvs/test_mvs.c","sha256":"ac6a699098347db1178b87a77e1b597e9bcf5f445bb527e4d07aaf84a31db997","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"1b2df260ac065f3fb8077d9344a88eeb4b343c34","provenance":"Original Glueyneo MVS contract and synthetic guest tests; unmapped audio-write fixtures derive from the pinned public map/default-handler sources, with no commercial game or BIOS bytes or private capture ancestry.","notice":"LICENSE"},
    {"path":"tests/mvs/test_mvs_qualification.py","sha256":"460d681bf54c7799e7f2d536f1b4a563f61f08801eee4b3e729955781c2f97d5","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"293da7d2396536149b858cddb765e26961fc3f66","provenance":"Original Glueyneo public synthetic MVS archive qualification tests.","notice":"LICENSE"},
    {"path":"tests/tools/test_verify_playable.py","sha256":"6f40e399ed1b1bc691c80d1838cea576b6c7a99b3b53456326a0afc97b8ddf0a","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"63c1d2c217887c35de68f847ed0db59de6c6250e","provenance":"Original Glueyneo behavioral tests for the playable qualification verifier.","notice":"LICENSE"},
    {"path":"tests/tools/test_private_paths.py","sha256":"e50ae059b984acd6b1300754c990ff64b34ede8c113b0c89c53da64e9e3b889a","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"060ce42429c4e167a76309cc9a3e7405ba149920","provenance":"Original Glueyneo regression tests for private-path redaction and public-sink scans.","notice":"LICENSE"},
    {"path":"tests/tools/check_security_register.py","sha256":"12a1204e03f899bc5465ce259db6ee11ea0eabd048ff13b5fea4d83272a21340","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"856592e5ae89c9ec2a56c6651c59ffacc778e836","provenance":"Original Glueyneo security register blocking-count invariant.","notice":"LICENSE"},
    {"path":"tests/tools/test_check_security_register.py","sha256":"fe8de1328a6d623a7184d9635cd01ca9ab72cf62a47c9f826f19c9afc0fcb4d3","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"138a8676471f16333c2118c017c616e9a0e587dd","provenance":"Original Glueyneo mutation tests for the security register invariant.","notice":"LICENSE"},
    {"path":"tests/tools/test_independent_review.py","sha256":"47d0f065d17fc5ba86e17810a0763bb4df139ba97b1ed3bb15833df9f341ba60","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"d5a41a4f0b9fc36c56869c4961d7d88cdd571fe4","provenance":"Original Glueyneo tests for the independent-review containment, verdict and transcription gate","notice":"LICENSE"},
    {"path":"tests/tools/check_runtime_storage.py","sha256":"13dd5b9b63c1703fed1450ccb874d709ab2cd0e8282fe2600dba03336e72f519","kind":"test-tool","license":"MIT","rights":"affirmative","source_revision":"4c99656605781aea7eedec72502d495c3567d136","provenance":"Original Glueyneo writable-storage audit for the runtime library; standard library only","notice":"LICENSE"},
    {"path":"tests/tools/test_g3_source.py","sha256":"d7fc5210e6a8a908100dd15e6a37d6ea6dc020ac9ec03956ad8416a8e25a566b","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"282a2bf34ec18249ad0c1f3f4fdf7f68ded5f3f9","provenance":"Original Glueyneo specified-oracle regressions for the immutable Phase05 historical G3 source disposition; synthetic controls contain no commercial input data","notice":"LICENSE"},
    {"path":"tests/tools/test_check_runtime_storage.py","sha256":"b19bfcd11dd48341c2609e9778b7b05472ccdc856959ca793b40a70d5ed4e4ae","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"4c99656605781aea7eedec72502d495c3567d136","provenance":"Original Glueyneo canned nm-output tests for the runtime writable-storage audit","notice":"LICENSE"},
    {"path":"tests/consumers/test_check_package.py","sha256":"f8876125f35eb246bbae9ba36d86b1fc615488b69405a9e9ce799eb535e1f83f","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"d17ec0aa0a6a6b828599f6483ada82a073491cf9","provenance":"Original Glueyneo tests for installed-core dependency parsing and the macOS system-path allowlist","notice":"LICENSE"},
    {"path":"tests/tools/check_runtime_host.py","sha256":"f0cd40161c82f444adc3b8d1d880ba325f020bb7d846ba539ec6fd4a28d923e1","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"2a642ed75bfdf8e6809cad14b9f0e537cbb6b401","provenance":"Original Glueyneo runtime host-call source audit and exact pinned-source controls; no commercial media or third-party implementation is copied into this script.","notice":"LICENSE"},
    {"path":"tests/tools/test_check_runtime_host.py","sha256":"7c45f3418555428d056322b167d760bd524755d3eb1c9c97de5447118f72a9e9","kind":"test-source","license":"MIT","rights":"affirmative","source_revision":"2a642ed75bfdf8e6809cad14b9f0e537cbb6b401","provenance":"Original Glueyneo synthetic regressions for runtime host-call classification and immutable source mutation rejection; no commercial media is included.","notice":"LICENSE"}
  ]
}
```

## Unknown and excluded material

There is no affirmative record for game ROMs, BIOS images, private save states,
capture files, or external test corpora; none may be included. The experimental
Musashi candidate and its source history are also excluded from the release
archive. No item with unresolved ownership or redistribution rights is treated
as permitted. A specific new item requires written rights confirmation from its
rights holder, tied to its exact immutable bytes, before it can be added.

## Evidence boundary

The scanner checks path, digest, immutable provenance fields, affirmative record
status, and notice presence. It does not provide legal advice or establish that
the cited license applies. GitHub secret scanning and push protection are an
additional backstop. On 2026-10-06, the GitHub repository API reported secret
scanning and push protection enabled for `szTheory/glueyneo`. No seeded live
credential was used to test the detectors.
