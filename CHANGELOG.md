# Changelog

## [0.7.0](https://github.com/szTheory/glueyneo/compare/v0.6.2...v0.7.0) (2026-12-24)


### Features

* add Star Catch and an original MVS firmware integration check ([#45](https://github.com/szTheory/glueyneo/issues/45)) ([216ceef](https://github.com/szTheory/glueyneo/commit/216ceef2a927bab0384f8b0a8eb3c507cf61a830))

## [0.6.2](https://github.com/szTheory/glueyneo/compare/v0.6.1...v0.6.2) (2026-12-24)


### Bug Fixes

* **release:** give the published-release Windows verifier an MSVC environment ([efcc93d](https://github.com/szTheory/glueyneo/commit/efcc93d9102eedf5f9160c16758c4c9b31e3330d))

## [0.6.1](https://github.com/szTheory/glueyneo/compare/v0.6.0...v0.6.1) (2026-12-24)


### Bug Fixes

* **mvs:** stop the catalog loader shadowing its size parameter ([ddc1fe9](https://github.com/szTheory/glueyneo/commit/ddc1fe9dbc7343a59dc7a1c155593290371fa51a))

## [0.6.0](https://github.com/szTheory/glueyneo/compare/v0.5.0...v0.6.0) (2026-12-24)


### Features

* milestone v0.6 — breadth-first MVS coverage (phases 22-28) ([cd1441b](https://github.com/szTheory/glueyneo/commit/cd1441b1ab74a06a7eca2513ae55857694bfb770))


### Bug Fixes

* **22:** repair squash-merge outer rights-row provenance ([#35](https://github.com/szTheory/glueyneo/issues/35)) ([041d27c](https://github.com/szTheory/glueyneo/commit/041d27c336c00dac7e1baa5d86a358eb0e729bd6))
* tolerate squash-absent rights rows at checked-head bytes ([#38](https://github.com/szTheory/glueyneo/issues/38)) ([c98d0e2](https://github.com/szTheory/glueyneo/commit/c98d0e264225db3bf2c9166734d8784d1f23a315))

## [0.5.0](https://github.com/szTheory/glueyneo/compare/v0.4.0...v0.5.0) (2026-12-19)


### Features

* release the v0.5 libfuturo-ready provider adapter ([#32](https://github.com/szTheory/glueyneo/issues/32)) ([259d510](https://github.com/szTheory/glueyneo/commit/259d510ab85416a0ba23cc1fe866f12acf974268))

## [0.4.0](https://github.com/szTheory/glueyneo/compare/v0.2.3...v0.4.0) (2026-12-17)


### Features

* **10-01:** document and verify the delivered player route ([2c8c64e](https://github.com/szTheory/glueyneo/commit/2c8c64e3d5ad3b4b019bcbeb5fe8f6d1deeac457))
* **10-02:** bound and record the delivered sound route ([e85fd2c](https://github.com/szTheory/glueyneo/commit/e85fd2cb12e816d80d7df10463a751674f8b1a69))
* **10-02:** verify the published Linux player artifact identity ([b712d88](https://github.com/szTheory/glueyneo/commit/b712d88187ef69b98fc41b40fe59b53308bb2e57))
* **10-02:** write the tracked DEL-08 evidence report ([9d415a1](https://github.com/szTheory/glueyneo/commit/9d415a1f0a13c116c20df65096c65e07e7c0394e))
* **10-03:** add the pinned libfuturo provider handoff ([3313855](https://github.com/szTheory/glueyneo/commit/33138557b2b7baed524f394bb35d612193421ea2))
* **10-03:** protect the handoff with a contract test and link it ([c4661fe](https://github.com/szTheory/glueyneo/commit/c4661fe1a1a180d144b80f72a74b17321758dacb))
* **10-03:** write the final Phase 10 report ([fd20f91](https://github.com/szTheory/glueyneo/commit/fd20f91541d4d1308308e941b03ebd47bf6a410c))
* **12-01:** implement CMP.W/L An,Dn and clear Last Resort fault ([5fc8dc0](https://github.com/szTheory/glueyneo/commit/5fc8dc083d86c34c3c9d1d69c55e427c450948f5))
* **12-02:** admit gnmv process-local route and add Last Resort driver ([3b14b9e](https://github.com/szTheory/glueyneo/commit/3b14b9e99ef02233a80b54eb7c5f08ba009f5094))
* **13-01:** admit OR.W (d8,PC,Xn),Dn for the movement/bomb probe ([2c97be7](https://github.com/szTheory/glueyneo/commit/2c97be7c8c00eb552e5d556ac89a28295dab25d5))
* **13-01:** admit ORI.L #imm,Dn and clear the Neo Bomberman route fault ([855f681](https://github.com/szTheory/glueyneo/commit/855f681f1cf2701de926b7eb918c95a0d94d9691))
* **13-02:** add bounded Neo Bomberman route driver and CTest ([3e081e9](https://github.com/szTheory/glueyneo/commit/3e081e9c71f96cefc9f2f2f22fef0d7ff9b4e6e5))
* **13-03:** parse replay first faults and expand driver tests ([d55fdfc](https://github.com/szTheory/glueyneo/commit/d55fdfcde00347a9924cd7dffe9adf095f4a787b))
* **14-01:** add bounded Last Blade driver and seed phase-14 ledger ([837f568](https://github.com/szTheory/glueyneo/commit/837f568cc007d3e493b6d396ed14b68d11fceaba))
* **14-01:** admit MOVE.W (d8,PC,Xn),(xxx).L end-to-end ([bcebd04](https://github.com/szTheory/glueyneo/commit/bcebd04882f2681b3bd628622886d3477fd1912d))
* **14-02:** admit EORI.L and CMP.B PC-indexed boot forms ([39c92b9](https://github.com/szTheory/glueyneo/commit/39c92b9f04ebbcf5dbc47b07859d3f71bf27d6d7))
* **14-02:** close first-fault ledger sites without hand edits ([e66a22f](https://github.com/szTheory/glueyneo/commit/e66a22f490fe1949857d94e6bec5dae863cbf037))
* **15-04:** bound the public-content gate to delivered source and delta metadata ([a17c74f](https://github.com/szTheory/glueyneo/commit/a17c74fecbeee4ed560790269aa9af8645b6d2c4))
* **mvs:** add generic variable-size profile and verified ordinary-set manifests ([0c4e968](https://github.com/szTheory/glueyneo/commit/0c4e968fc551bc44652f11e28dbf932d53160d61))
* **replay:** add private deterministic route replay ([f1da58b](https://github.com/szTheory/glueyneo/commit/f1da58b0fa70674f6a8b00f6ebfe6eef9f5a752f))


### Bug Fixes

* **08-16:** bind nested manifest records to current bytes ([b6f0133](https://github.com/szTheory/glueyneo/commit/b6f0133048a136e763543309e17b73d6dd50c388))
* **08-16:** bind rights manifest inventory row to final manifest commit ([6fe53bf](https://github.com/szTheory/glueyneo/commit/6fe53bf4fa101386cb0d15d253d75088cae75dd6))
* **08-16:** rebind frontend and assertion manifest source rows ([746e4e7](https://github.com/szTheory/glueyneo/commit/746e4e7c90440bc0d1c2ac38ae67272f5429ad69))
* **08-16:** rebind rights inventory row to nested manifest fix ([9672b4f](https://github.com/szTheory/glueyneo/commit/9672b4f7bf5941b1bc8f539e5ec26cbd2e8b3cfc))
* **08-16:** refresh stale rights rows and drop superseded dispositions ([f278a25](https://github.com/szTheory/glueyneo/commit/f278a25c86416e3b1dda3c80c6c081c80f00bd8e))
* **08:** rebind native-save manifest row ([e34bbaa](https://github.com/szTheory/glueyneo/commit/e34bbaa6277d4ff75ed2ef82bbc57648018d87fc))
* **08:** rebind native-save measured source identity ([e67e516](https://github.com/szTheory/glueyneo/commit/e67e516e00910c6efbf727dd933812e9774c9bc1))
* **08:** rebind rights inventory row to native-save manifest ([3583594](https://github.com/szTheory/glueyneo/commit/358359473b2e158b20ae18dc1106e519c0331b17))
* **08:** revise 08-16 for allowed provenance and bounded gate chain ([edbfdfa](https://github.com/szTheory/glueyneo/commit/edbfdfad2927ba8571a55b0a2d181888ff21359e))
* **09-05:** align fresh importer frame ceiling with the accepted allowance ([1b83e43](https://github.com/szTheory/glueyneo/commit/1b83e438e7c618a8c0d9c4ba1a55b43ab9cea84a))
* **09-06:** accept the load-undo capture at the same restore boundary ([c674602](https://github.com/szTheory/glueyneo/commit/c674602897de7dd0c2d4d1d7034a2e62d870ab39))
* **09-06:** address review findings and document the restore observation channel ([1d23ef3](https://github.com/szTheory/glueyneo/commit/1d23ef3b65a0bed3406f5dc64b522035f4a81957))
* **09-06:** address the phase code-review warnings ([1166afd](https://github.com/szTheory/glueyneo/commit/1166afd1c5af43a9a6dab6acae19f658cd62bdb0))
* **09-06:** admit unrendered reset-prefix startup witnesses ([37d7ea7](https://github.com/szTheory/glueyneo/commit/37d7ea7cfa9ab620e0151e659748c328026f839e))
* **09-06:** bind live reads to one verified logfile identity ([4eaa8f9](https://github.com/szTheory/glueyneo/commit/4eaa8f96079ffc9ae9fe2be7907c0dc56eed9254))
* **09-06:** bind the restore payload to the same marker ordinal ([64329a1](https://github.com/szTheory/glueyneo/commit/64329a1fcfec829d9d67f5cf046ce5c934881ea3))
* **09-06:** capture the public writer readback at the first masked frame ([2bc19a7](https://github.com/szTheory/glueyneo/commit/2bc19a78ab6f70b6cf3c081ce79101bb827eb290))
* **09-06:** detect the seed audio epoch from the sequence reset ([72c4733](https://github.com/szTheory/glueyneo/commit/72c473327dd34cb6a610897c6ca10faba8f4e0cf))
* **09-06:** exit the public writer before its unlock probe persists ([65b019a](https://github.com/szTheory/glueyneo/commit/65b019a948b83b49b7ebd9140b90199248a8d672))
* **09-06:** give the bounded suffix stage its own deadline ([bb4576c](https://github.com/szTheory/glueyneo/commit/bb4576c1d8eed2e366f22ba8ec2c86584ca2884f))
* **09-06:** give the exporter prefix its own exact-row deadline ([f7f0e3d](https://github.com/szTheory/glueyneo/commit/f7f0e3d90fe0bd4c883f332bf1db7a567499cd85))
* **09-06:** keep the public writer readback at its first masked boundary ([8fe7c30](https://github.com/szTheory/glueyneo/commit/8fe7c30ac72022b9ed274abfe9c58e141d5338b4))
* **09-06:** observe the paused importer restore marker without a post-restore video ([a93bd06](https://github.com/szTheory/glueyneo/commit/a93bd06eeccb22d7aeb01003cabb79175b890b6d))
* **09-06:** rebase the observation collector after the seed reset ([5b6fac9](https://github.com/szTheory/glueyneo/commit/5b6fac9a1b7571849ec4267092bb74ee333c216a))
* **09-06:** rebind live audio snapshot to the current reset epoch ([93cdb60](https://github.com/szTheory/glueyneo/commit/93cdb60e29684b3de9f1458c42e4e6090b09ad60))
* **09-06:** rebind rights inventory rows to the bound-channel repair ([1e7b2b6](https://github.com/szTheory/glueyneo/commit/1e7b2b65b3ce77fad94210d8c937fe5dde11e894))
* **09-06:** rebind rights inventory rows to the marker-ordinal repair ([4b80335](https://github.com/szTheory/glueyneo/commit/4b8033565c11ad407f5e88e4367525f6489d0a6a))
* **09-06:** rebind rights inventory rows to the observation repair ([7e3e0fe](https://github.com/szTheory/glueyneo/commit/7e3e0fe0e09ac45e3e8f2082a1badd48a46e9eef))
* **09-06:** rebind rights inventory rows to the read-identity repair ([1909e62](https://github.com/szTheory/glueyneo/commit/1909e62b35634927917507c9ec91312255214538))
* **09-06:** rebind rights inventory rows to the verified-identity repair ([2fdbe24](https://github.com/szTheory/glueyneo/commit/2fdbe24644546dc8b8b72259d1c78bf07357412e))
* **09-06:** rebind the docs rights row to the actual-outcome record ([dd7655c](https://github.com/szTheory/glueyneo/commit/dd7655c55f6576cbd2e8774e158ebe152d2e22c9))
* **09-06:** rebind the outer rights row to the updated fixture manifest ([4921f53](https://github.com/szTheory/glueyneo/commit/4921f53d1e6806a9cc280939111b8b036d0e8938))
* **09-06:** rebind the outer rights row to the updated fixture manifest ([5eca318](https://github.com/szTheory/glueyneo/commit/5eca318c0d85c338e6e84897d4e1e33919bc755b))
* **09-06:** rebind the outer rights row to the updated fixture manifest ([71ab160](https://github.com/szTheory/glueyneo/commit/71ab16097092ea992a0a539d1534ecb15e045146))
* **09-06:** rebind the outer rights row to the updated fixture manifest ([6514fa8](https://github.com/szTheory/glueyneo/commit/6514fa839665940e1c6bd89cafe116d544e2926b))
* **09-06:** rebind the outer rights row to the updated fixture manifest ([19eefb2](https://github.com/szTheory/glueyneo/commit/19eefb2bd73419744abb47cabb9ca4ae1a48f49f))
* **09-06:** rebind the outer rights row to the updated fixture manifest ([0c1f02a](https://github.com/szTheory/glueyneo/commit/0c1f02a49af2c7a53d8a59c48f7688d4d3fc8515))
* **09-06:** reject a missing bound channel and require a verified identity ([40f9555](https://github.com/szTheory/glueyneo/commit/40f9555c72d35383c61b63e13a3779d1db45e252))
* **09-06:** return the verified identity from the read that supplied the marker ([5c33e16](https://github.com/szTheory/glueyneo/commit/5c33e16ccb905972aa19a125dd8fa49e59cc5468))
* **09-06:** select the first masked frame for the public writer readback ([d18de18](https://github.com/szTheory/glueyneo/commit/d18de18e68fcdfb37752f67dc737747cf691fadd))
* **09-06:** start the released seed replay with its neutral bootstrap row ([bb50374](https://github.com/szTheory/glueyneo/commit/bb5037409894e05c6ff9df4f4eede7edd74dd5cf))
* **09-06:** use the exporter timeout for exact prefix rows ([d5669c4](https://github.com/szTheory/glueyneo/commit/d5669c431893978b52c81cfd7bc0f3604d11d24a))
* **09:** revise 09-06 plan for gap-closure dispatch and verify gates ([3bc59ab](https://github.com/szTheory/glueyneo/commit/3bc59ab8e0375064a465c587adcb01593b015d24))
* **10-01:** drive the delivered GNFX route with process-local replay ([a85ee1e](https://github.com/szTheory/glueyneo/commit/a85ee1eafd09a17cecc46b7121e39b12edc2959b))
* **10:** revise plans based on checker feedback ([5d6a4bf](https://github.com/szTheory/glueyneo/commit/5d6a4bf2abdc9974a83e6310e61c9f5a984e7ef6))
* **10:** revise plans based on second checker pass ([0ef0c54](https://github.com/szTheory/glueyneo/commit/0ef0c54939373ba7387b4d533c41eaf70d9687fc))
* **10:** WR-01 correct the save-field attribution in the handoff ([be9beec](https://github.com/szTheory/glueyneo/commit/be9beec04389b6a95a9819261519ce443725fba4))
* **10:** WR-01/WR-02/WR-03 harden verifier failure and download paths ([dc638e8](https://github.com/szTheory/glueyneo/commit/dc638e89b56b5f3dcb3ecea39f49328b458c94af))
* **10:** WR-02 make the release-tree docs-gate procedure executable ([c1e545c](https://github.com/szTheory/glueyneo/commit/c1e545ca1ad3cc5f9fc11e9bbb454fde474deeea))
* **10:** WR-03 add download-hardening regressions ([52f3b27](https://github.com/szTheory/glueyneo/commit/52f3b2729e29d4c4273e98b588c70840ec3cf7ca))
* **10:** WR-04 correct the lf_copy_media export extent ([158766a](https://github.com/szTheory/glueyneo/commit/158766a8e73db57f6ec79ad25013b4841e1b418c))
* **10:** WR-05 document the release-tree docs gate binding ([02154a8](https://github.com/szTheory/glueyneo/commit/02154a8d44f4a83fa3991c0c0c57cda5e0f29540))
* **10:** WR-06/WR-07 cite receipts by digest only ([17b7512](https://github.com/szTheory/glueyneo/commit/17b7512c03c9888a4246b58dd08f056b2cc112da))
* **10:** WR-08/WR-09 correct phase report asset and sound counts ([7bc7d89](https://github.com/szTheory/glueyneo/commit/7bc7d8909dda9b6d12045915b6916190f7b460cd))
* **10:** WR-10 correct the rights-inventory provenance claim ([4ca8970](https://github.com/szTheory/glueyneo/commit/4ca8970601db357187185bd07ed1e6bcd1d84c32))
* **10:** WR-11 make delivered-player bundle tests non-vacuous ([b906cc2](https://github.com/szTheory/glueyneo/commit/b906cc2019faca0069ed17e250ff7fdb26767a6a))
* **11:** IN-01..IN-05 harden generic replacement preservation test ([2283a96](https://github.com/szTheory/glueyneo/commit/2283a9620d333dae41f31bc03c01c0a403833d25))
* **11:** revise plan per checker feedback ([d29dee3](https://github.com/szTheory/glueyneo/commit/d29dee3a4d7886d95fb57e7d515250bc74af2886))
* **11:** WR-01 replace vacuous audio-capacity assertion with save-RAM ownership witness ([667b8a8](https://github.com/szTheory/glueyneo/commit/667b8a804c258e79032917d10c41ec66070c45d4))
* **11:** WR-02 strengthen live-machine preservation witness ([e7a7bb1](https://github.com/szTheory/glueyneo/commit/e7a7bb122474eaaee3f1d897c3b99282c8d89012))
* **12-02:** treat core log format as bytes and record first fault ([b369d1a](https://github.com/szTheory/glueyneo/commit/b369d1ac892a6d9c21180fc1fc8b904cfc28cf6c))
* **12-03:** drive the process-local Last Resort route past the pinned pause crash ([221de48](https://github.com/szTheory/glueyneo/commit/221de48dcb33026bbcff9d5316a1e346cd1091e1))
* **12:** CR-01 rebind the owned CPU CMakeLists digest ([ba0091b](https://github.com/szTheory/glueyneo/commit/ba0091bf1c2bf440ed257f0014f167d60d4bd70b))
* **12:** CR-01 record the Last Resort driver tests in the rights inventory ([5d78dd3](https://github.com/szTheory/glueyneo/commit/5d78dd3e031b3553118a50f79e84b825a6490248))
* **12:** CR-02 rebind the fixture CMakeLists identities ([e0a6f70](https://github.com/szTheory/glueyneo/commit/e0a6f7047035cfcbe5e4dea47ad9ccc3e5440644))
* **12:** CR-02 rebind the owned CPU oracle digest and revision ([785d3ed](https://github.com/szTheory/glueyneo/commit/785d3ed259c02c1976305c8fa41bae141777e6cb))
* **12:** CR-02 rebind the rights-manifest outer rights row ([91cebf1](https://github.com/szTheory/glueyneo/commit/91cebf19fca53c8cfc5fec1b48bd44491d5e99c9))
* **12:** CR-03 rebind the replay route test digest and revision ([35801fb](https://github.com/szTheory/glueyneo/commit/35801fb1795990f85b13fe0834293efbf9417636))
* **12:** IN-01 drop the dead MANIFEST_ROOT constant ([b4cebf9](https://github.com/szTheory/glueyneo/commit/b4cebf98e38e408616c5ba10c4261c5d64027fcf))
* **12:** IN-01 remove unused re import ([e04b54d](https://github.com/szTheory/glueyneo/commit/e04b54dc6a9ea62c0e9e496e12296a1f6037b060))
* **12:** IN-02 drop unused default path constants ([e3ba4a5](https://github.com/szTheory/glueyneo/commit/e3ba4a550fd81ea1ece498c32042e254d409d825))
* **12:** IN-02 re-bound the schedule read against a TOCTOU swap ([b12c443](https://github.com/szTheory/glueyneo/commit/b12c44335c2df175c5958168f1d593f043c3e798))
* **12:** IN-03 bound movement to the playfield with a real threshold ([f66fb3a](https://github.com/szTheory/glueyneo/commit/f66fb3ab8cf1a8fd7a7ea1b95f8334feb25e28a9))
* **12:** IN-03 document the unreachable movement byte floor ([bf719a0](https://github.com/szTheory/glueyneo/commit/bf719a07eedb627f663937853e517e36f5bd6e0d))
* **12:** IN-04 assert exact route events per horizon boundary ([89620e1](https://github.com/szTheory/glueyneo/commit/89620e122a67c9fee009404e22c462daaa055a72))
* **12:** IN-04 verify the manifest schedule against route masks ([394ca36](https://github.com/szTheory/glueyneo/commit/394ca369c6970e35aaf50e6f8e0ee65cf7f8e1a3))
* **12:** IN-05 pin the manifest tests to a temporary frontend bundle ([dfa1a73](https://github.com/szTheory/glueyneo/commit/dfa1a73486659ff43b36cd65f8acd05dac20e512))
* **12:** IN-06 keep OSError paths out of the failure token ([6dc0bbd](https://github.com/szTheory/glueyneo/commit/6dc0bbdd6410d22d3cdf37974ee381fc32a16a60))
* **12:** IN-07 assert the prepared artifact instead of a vacuous mock ([0e6a6dd](https://github.com/szTheory/glueyneo/commit/0e6a6ddc11b33e53b90167b4bedeec8fc632f1ce))
* **12:** rebind the Last Resort driver test rights row ([47b4572](https://github.com/szTheory/glueyneo/commit/47b45724233aa81c13297efd267fde5ef9771e48))
* **12:** WR-01 keep decoded capture channels for the black gate ([fc180c6](https://github.com/szTheory/glueyneo/commit/fc180c6bcd9194573d07ffe22fb5072cfea6901f))
* **12:** WR-02 map smoke failures to a finite failure token ([f3d027d](https://github.com/szTheory/glueyneo/commit/f3d027db1d75a00a6c1f80db9c87d3e40a478f10))
* **12:** WR-03 clip route events before the active-frame horizon ([8575d6a](https://github.com/szTheory/glueyneo/commit/8575d6aad6e2d8bc237249dda8f1f849f02848ad))
* **12:** WR-04 register the Last Resort driver tests with CTest ([41064c7](https://github.com/szTheory/glueyneo/commit/41064c73097e639eef7a8f585cec39b663bb6a24))
* **13:** CR-01 time ORI.L #imm,Dn at 16 MC68000 clocks ([dce8e88](https://github.com/szTheory/glueyneo/commit/dce8e88196e41b5d04fee0291317ec6f0ee1737b))
* **13:** CR-02 refresh the owned-CPU source and state inventories ([60d48d9](https://github.com/szTheory/glueyneo/commit/60d48d9c2771e73a6362c7a00fd930bf541fcea8))
* **13:** extend the route schedule into the playfield ([16b110b](https://github.com/szTheory/glueyneo/commit/16b110be8d9828c2c4ecd79b8367c4b7afd4fbee))
* **13:** IN-01 require an integer schema in manifest and schedule ([faaafd1](https://github.com/szTheory/glueyneo/commit/faaafd185b5878e104a609c40dfeeb3880cb96f7))
* **13:** IN-02 require 3-6 capture frames in the route manifest ([1720043](https://github.com/szTheory/glueyneo/commit/17200432f57180790831525a2d22a5e69b2a75c5))
* **13:** IN-02 set OR.W odd-address fault context before preflight ([604db86](https://github.com/szTheory/glueyneo/commit/604db866d206f9204d5d0ba35c630f2adad066fb))
* **13:** IN-03 cover ORI.L and OR.W fault boundaries ([eeb8af6](https://github.com/szTheory/glueyneo/commit/eeb8af6d589def0502f242a15de6246dbac19227))
* **13:** IN-04 create the test temp parent when build/ is absent ([1fb5592](https://github.com/szTheory/glueyneo/commit/1fb55928f45a88804038733020972dce57c574c7))
* **13:** WR-01 exercise the real OR.W fail-closed neighbors ([65f7fae](https://github.com/szTheory/glueyneo/commit/65f7fae30b529503f821c9f2022cebaff7e09133))
* **13:** WR-02 reject non-ASCII digits and lone surrogates in fault lines ([92a4407](https://github.com/szTheory/glueyneo/commit/92a4407fc69178846f858c50e1585e774df64cc8))
* **13:** WR-03 keep unexpected driver failures path-free ([80edb82](https://github.com/szTheory/glueyneo/commit/80edb82b8e2228abcceb07d55e66e424cfb77542))
* **14:** close replay-sourced ledger sites with no disposition ([a670258](https://github.com/szTheory/glueyneo/commit/a670258e439722bf940749abf3551901e04a4d84))
* **14:** keep the driver tests and planning docs path-free ([36cb89e](https://github.com/szTheory/glueyneo/commit/36cb89ea364744a43a3b6a5fe81933a95155ee08))
* **14:** renumber colliding threat IDs ([2e34046](https://github.com/szTheory/glueyneo/commit/2e340464a7ba1e54a83e04f05ea588fdd0a353ba))
* **14:** revise plans based on checker feedback ([32999e9](https://github.com/szTheory/glueyneo/commit/32999e9131c1a6fd1279ad4d60762fe429b285b7))
* **14:** WR-01 reject absolute paths in decoded_form ([d36bb69](https://github.com/szTheory/glueyneo/commit/d36bb69bcbc105f4ba1366bd3b6897534ea86c27))
* **14:** WR-02 make duplicate receipt recording a no-op ([c249944](https://github.com/szTheory/glueyneo/commit/c249944c9888d61c84a29a44232a18acc925d11e))
* **14:** WR-03 refuse to rewrite an already-closed ledger site ([db6b510](https://github.com/szTheory/glueyneo/commit/db6b51090691cbeacafc2cc857023df03355ab3b))
* **15-02:** bound LB2 input-compatibility observations to the dense cadence ([85393bc](https://github.com/szTheory/glueyneo/commit/85393bc5d779d0f3bdce9f5f65bf4102886de4f1))
* **15-04:** accept the delivered-source scan scope in the aggregate ([288cd73](https://github.com/szTheory/glueyneo/commit/288cd739dfa140b3aeb82f4e97800e851bf775fd))
* **15-04:** avoid the MSVC C4310 warning in the callback harness ([c9106ad](https://github.com/szTheory/glueyneo/commit/c9106adea239e70bc958757431a2f3bac5e17250))
* **15-04:** bind the matrix-log scan to the delta base ([18e5e96](https://github.com/szTheory/glueyneo/commit/18e5e96afa199ee247f0cdc47abb3045f46a1da2))
* **15-04:** bound cross-platform CI timeouts and mock the Darwin guard ([a39fa1a](https://github.com/szTheory/glueyneo/commit/a39fa1aa7e7344ba33e98ab6d285aadaf6dcbb4f))
* **15-04:** bound synthetic audio windows for coarse Windows clocks ([3d19748](https://github.com/szTheory/glueyneo/commit/3d197489cf8169469bd393e0df59ccf30feed228))
* **15-04:** cast both save reason operands for MSVC ([a899acf](https://github.com/szTheory/glueyneo/commit/a899acf368294b9fafdff5e2a2ae761f80c378dc))
* **15-04:** create the private directory chain with owner-only modes ([1e096ce](https://github.com/szTheory/glueyneo/commit/1e096ced610a9abd4e6c7c59bffc8e68c083959a))
* **15-04:** create the private report and workspace parents in smoke tests ([abf2dca](https://github.com/szTheory/glueyneo/commit/abf2dca966097faceee65cbf584493e5a21ec4df))
* **15-04:** create the private workspace parent in the LB2 contract test ([2c9bee4](https://github.com/szTheory/glueyneo/commit/2c9bee41ac80d2e3a053060b9a5bd6f34dea5bf7))
* **15-04:** enable MSVC C11 atomics for the MVS archive test targets ([3aef2e8](https://github.com/szTheory/glueyneo/commit/3aef2e8343e0226e796fab1595e3990f6e2f3493))
* **15-04:** enable MSVC C11 atomics for the MVS test targets ([e465e72](https://github.com/szTheory/glueyneo/commit/e465e72b5670a597dd4d54c60caf3f04ecc9e903))
* **15-04:** gate the remaining POSIX mode checks and stabilize log fixtures ([5672166](https://github.com/szTheory/glueyneo/commit/5672166261c1d05f895ae262f4123a762c6e1a61))
* **15-04:** give the sanitizer corpus headroom for runner variance ([a6d237e](https://github.com/szTheory/glueyneo/commit/a6d237e7a8750f6da65cb93c3102c82877c1a3f0))
* **15-04:** keep synthetic personal-path redaction tests source-clean ([8fdde26](https://github.com/szTheory/glueyneo/commit/8fdde265622e7aedcb38761a66ecd4bbbdd4c59f))
* **15-04:** link zlib into the frontend callback test targets ([586f2c8](https://github.com/szTheory/glueyneo/commit/586f2c8f960ba9d55e9addbbd0d3cad290473995))
* **15-04:** link zlib into the Windows libretro callback test ([e048d65](https://github.com/szTheory/glueyneo/commit/e048d6527f2b4a65289cfaadf17636194c6da676))
* **15-04:** make the LB2 contracts portable and the state case fit the MSVC stack ([dbfdb79](https://github.com/szTheory/glueyneo/commit/dbfdb798cc823a441201be937213ab9931144b7e))
* **15-04:** outlive the sanitizer corpus bound and enable MSVC test-importer atomics ([d9cda4f](https://github.com/szTheory/glueyneo/commit/d9cda4f1364fdbcdb90f86134b0f049534ad524b))
* **15-04:** read archived v0.3 Phase 08 plans from their current location ([179d433](https://github.com/szTheory/glueyneo/commit/179d433851622fda5737ca2ca5cb5c0f1b527824))
* **15-04:** read binary evidence in binary mode and bind portable capture identity ([23b284d](https://github.com/szTheory/glueyneo/commit/23b284d23fe3a0f2fcd541fae668ee166165969e))
* **15-04:** refresh the MVS CTest inventory and save identity ([2cf5344](https://github.com/szTheory/glueyneo/commit/2cf534459c05ed458d764117a6c0527abedfa27a))
* **15-04:** register the system-latch subcheck in the matrix oracle ([dea7203](https://github.com/szTheory/glueyneo/commit/dea720304d1d81e142f39620fb0e7ba0b2ea279f))
* **15-04:** rendezvous the concurrent MVS isolation owners ([e92fb16](https://github.com/szTheory/glueyneo/commit/e92fb16e9d79640a21807f01fe46efffd2429855))
* **15-04:** scan commit subjects, authors and paths only ([f6fbc9d](https://github.com/szTheory/glueyneo/commit/f6fbc9d9715a1a59dfbf8fb052169fa4a7346646))
* **15-04:** stage the player archive test outside Windows user profiles ([5af9dd2](https://github.com/szTheory/glueyneo/commit/5af9dd2bfbdb187555599d4875be98c6926a0472))
* **15-04:** update the public-content control case count ([f2dc6c6](https://github.com/szTheory/glueyneo/commit/f2dc6c6b7d1af1dc3e742db912c17964300d94b3))
* **15-04:** widen the fuzz-corpus normal bound and allow a bounded diagnostic excerpt ([7abcae6](https://github.com/szTheory/glueyneo/commit/7abcae6343bf3946e90e70e46aa0a413ebee27fa))
* **15:** apply the history allowlist to post-merge pull requests ([#21](https://github.com/szTheory/glueyneo/issues/21)) ([f7e2071](https://github.com/szTheory/glueyneo/commit/f7e2071d621a56dbdd138e1ac09db523e8c11d77))
* **15:** bind post-squash provenance rows to the merged commit ([a85ec56](https://github.com/szTheory/glueyneo/commit/a85ec56014b070f135b76cc079a94773db567ddc))
* **15:** bind the allowlist tool row to the merged commit ([9fd6103](https://github.com/szTheory/glueyneo/commit/9fd6103dcdeb4951dff0c9a2139e2b6949fdd380))
* **15:** bind the rights inventory self-row to the manifest commit ([6983113](https://github.com/szTheory/glueyneo/commit/6983113b0344c0ac484bf13bafc2b6282aeac899))
* **15:** bound the release-time public-content scan ([4cda3f9](https://github.com/szTheory/glueyneo/commit/4cda3f9934249b88d18b87101cd0f1b43c594933))
* **15:** bound the release-time public-content scan ([076f00f](https://github.com/szTheory/glueyneo/commit/076f00f8900e781aceb856387c5cf0decc9531fb))
* **15:** repair rights provenance after the squash merge ([f4c8be1](https://github.com/szTheory/glueyneo/commit/f4c8be1e01de565f4c3b7ac09fd1cf74d6882db2))
* **15:** revise plans based on checker feedback ([38e320b](https://github.com/szTheory/glueyneo/commit/38e320b6a2cd17aacd156eef1837cd24030007e3))
* **15:** revise plans based on checker feedback ([b71d865](https://github.com/szTheory/glueyneo/commit/b71d8654b8d63d314e482c01f9169241337f54e7))
* **cpu:** implement ASL.B immediate-count register form ([2a4bbe2](https://github.com/szTheory/glueyneo/commit/2a4bbe2ff507befaf5d78ec12b52a8acfcaec961))
* **cpu:** implement MOVE.W Dn,SR for the broad-MVS Last Resort route ([338dd8c](https://github.com/szTheory/glueyneo/commit/338dd8cd343ce9f328de46045096a5b210392e77))
* **cpu:** implement MOVEA.W Dn,An for the broad-MVS route ([1dd5824](https://github.com/szTheory/glueyneo/commit/1dd58245c0f4e3ed767c5cc20d5ea0444e447258))
* **cpu:** implement ROXR.W immediate-count register form ([b1168db](https://github.com/szTheory/glueyneo/commit/b1168db18363b599abfc974d2f399c7997e756c0))
* **cpu:** implement SUBA.L #imm,An for Neo Bomberman ([571d0cc](https://github.com/szTheory/glueyneo/commit/571d0cc29fe17bd187d88729176cc535e8aac41b))
* **cpu:** implement SUBA.W Dm,An ([d1f603b](https://github.com/szTheory/glueyneo/commit/d1f603bb7eba69c309a00c621eefda4dd19a80b5))
* **player:** surface guest fault context and name supported sets ([1d6f4e8](https://github.com/szTheory/glueyneo/commit/1d6f4e84855c07cfe2d2a9e78bba8c459ea9f400))
* **v0.3:** split the LB2 policy matrix rows and complete the sanitized doc fixture ([899cc4c](https://github.com/szTheory/glueyneo/commit/899cc4ca09aa23f5731a5709165dc288f4d2ca43))


### Miscellaneous Chores

* **release:** prepare v0.4.0 ([c14f784](https://github.com/szTheory/glueyneo/commit/c14f7841b01414b13cbc7968aa28b7de9e7dafaa))

## [0.2.3](https://github.com/szTheory/glueyneo/compare/v0.2.2...v0.2.3) (2026-10-29)


### Bug Fixes

* **release:** read compiler identity from generated CMake metadata ([#17](https://github.com/szTheory/glueyneo/issues/17)) ([1f9db03](https://github.com/szTheory/glueyneo/commit/1f9db03c67f1bc52cabb3adf0c4ac1c3f22baeb6))

## [0.2.2](https://github.com/szTheory/glueyneo/compare/v0.2.1...v0.2.2) (2026-10-29)


### Bug Fixes

* **release:** bind delivery evidence to source and public downloads ([#15](https://github.com/szTheory/glueyneo/issues/15)) ([691b3ca](https://github.com/szTheory/glueyneo/commit/691b3cada9041e6e24006a4089916717c995a1df))

## [0.2.1](https://github.com/szTheory/glueyneo/compare/v0.2.0...v0.2.1) (2026-10-25)


### Bug Fixes

* **release:** keep Windows SDK packaging outside profile directories ([#10](https://github.com/szTheory/glueyneo/issues/10)) ([4caa4b5](https://github.com/szTheory/glueyneo/commit/4caa4b55067c8cd9d90061dd61951c8983078643))
* **release:** recover draft lookup without changing tagged source ([#8](https://github.com/szTheory/glueyneo/issues/8)) ([5c92964](https://github.com/szTheory/glueyneo/commit/5c92964deb3c013908c583193dc175388df69fbf))
* **release:** relay private draft downloads to read-only consumers ([#12](https://github.com/szTheory/glueyneo/issues/12)) ([0a2630b](https://github.com/szTheory/glueyneo/commit/0a2630b8e103790575b19ffd8158712e3b4b4949))
* **release:** require consumer results after reused build skips ([#13](https://github.com/szTheory/glueyneo/issues/13)) ([efb0c6e](https://github.com/szTheory/glueyneo/commit/efb0c6e83f19bf694bec5e3e18cd39cfc1180a32))
* **release:** validate snapshots and preserve native staging retries ([#11](https://github.com/szTheory/glueyneo/issues/11)) ([858b82f](https://github.com/szTheory/glueyneo/commit/858b82f6f0966d1ded0da05f806806320e5d2416))

## [0.2.0](https://github.com/szTheory/glueyneo/compare/4b2120d57f486ef7561409ff80db109b7494ae5d...v0.2.0) (2026-10-25)


### Features

* **01-01:** execute original guest through bounded explicit CPU instance ([7f55bd1](https://github.com/szTheory/glueyneo/commit/7f55bd1417e28b2da09b4acf8a66743c77ba5553))
* **01-01:** reproduce CPU source closure and cumulative admission budgets ([1bb0047](https://github.com/szTheory/glueyneo/commit/1bb0047eecf7717de7d9c39aa9c1828fe1c99b8f))
* **01-02:** prove cold and concurrent CPU instance isolation ([fbc1ce0](https://github.com/szTheory/glueyneo/commit/fbc1ce06d70bc3acd306398e0f4a7aba39e994e3))
* **01-03:** qualify signed budgets reset and exception timing ([8c71731](https://github.com/szTheory/glueyneo/commit/8c71731bb355b8dd79473d4398a0db68f3ca102b))
* **01-03:** restore explicit guest state into fresh CPU instances ([14e7be1](https://github.com/szTheory/glueyneo/commit/14e7be15b8c9490157435a831efd32e07bee5ace))
* **01-04:** collect bounded current-source CPU acceptance evidence ([5ed70a6](https://github.com/szTheory/glueyneo/commit/5ed70a61abbfef82e9cea9a68369cac9a34f629c))
* **01-04:** record complete non-admitting CPU qualification ([6be55c2](https://github.com/szTheory/glueyneo/commit/6be55c2fd1ea402fe36f55774ed5226e968908b3))
* **01-04:** seal reviewed CPU candidate acceptance ([9c57316](https://github.com/szTheory/glueyneo/commit/9c57316a751432fcc0fe5cfdebbe737c70ae390f))
* **01-07:** add owned CPU contract validator ([22499eb](https://github.com/szTheory/glueyneo/commit/22499eb352d6715c51e3c5e4070220c23a811733))
* **01-08:** execute owned CPU diagnostic slice ([49c6ba9](https://github.com/szTheory/glueyneo/commit/49c6ba93f719ea3785f382d53a9be7d939c7df9e))
* **01-09:** qualify owned CPU timing and exception events ([0d4f1e3](https://github.com/szTheory/glueyneo/commit/0d4f1e3d9cb1d421d61b317cc16be1de064eeb47))
* **01-10:** qualify owned CPU instance safety and inventory ([79f36c8](https://github.com/szTheory/glueyneo/commit/79f36c8b57db30fef2b4b1f382023e44efe2890f))
* **01-11:** add private CPU state continuation ([9fb59a1](https://github.com/szTheory/glueyneo/commit/9fb59a1cd4ed0e7b80f837f8eab6e7743f374aec))
* **01-13:** collect exact preset qualification evidence ([dfd2810](https://github.com/szTheory/glueyneo/commit/dfd281091626b05c40c4e90789442e7c19fd97c2))
* **01-13:** inventory owned source and rights closure ([078a481](https://github.com/szTheory/glueyneo/commit/078a481395a7870fa0cba0d4f87d4e7900a8a187))
* **01-18:** reject exact 4AFC without guest exception effects ([0bbcbf7](https://github.com/szTheory/glueyneo/commit/0bbcbf7a67f05ce5a3d0d3e1703558747d60422f))
* **01-18:** validate exact additive candidate contract amendment ([06d7001](https://github.com/szTheory/glueyneo/commit/06d700108a2fb910779db7b1669734ebfe9d1483))
* **01-19:** bind amended receipts and defer admission behind independent audits ([4edcd12](https://github.com/szTheory/glueyneo/commit/4edcd12b30ec97682de4c76acd33fbd83ea18e33))
* **01-19:** classify exact unsupported-status assertion failures ([1b3e0d0](https://github.com/szTheory/glueyneo/commit/1b3e0d08190c1bc5c1e5087cef4c2a10af092ca9))
* **01-29:** validate admission terminal records ([c33f189](https://github.com/szTheory/glueyneo/commit/c33f1893dec5e3f956748df9b9ab4d4eab84f45c))
* **02-01:** freeze original diagnostic fixture and oracle ([73ef17d](https://github.com/szTheory/glueyneo/commit/73ef17d28012a80eea845ca9b014566bc4b88f25))
* **02-01:** implement executable diagnostic instance path ([5e2faf9](https://github.com/szTheory/glueyneo/commit/5e2faf930b87236fd9578ce7bd816361f65d3b70))
* **02-02:** harden instance lifecycle errors ([a626c93](https://github.com/szTheory/glueyneo/commit/a626c93dd389964d2e410fe5d154b8d9ce53f032))
* **02-03:** expose bounded run progress ([dcb1a41](https://github.com/szTheory/glueyneo/commit/dcb1a4153bbe14991ac18539ec51a801bb3024b8))
* **02-04:** install offline static and shared SDK packages ([9319c5f](https://github.com/szTheory/glueyneo/commit/9319c5f7c38d601416a8aaffc3ce4314adb86457))
* **02-06:** add fail-closed SDK evidence and provenance controls ([43f6e27](https://github.com/szTheory/glueyneo/commit/43f6e2724eaac4c8d195b0453146ecb6a898f98f))
* **02-06:** add measured SDK baseline evidence ([a5d353e](https://github.com/szTheory/glueyneo/commit/a5d353ec2bd9a7b765384339984385330eda65af))
* **02-06:** close current-revision SDK aggregate ([9106488](https://github.com/szTheory/glueyneo/commit/9106488ebd189fad19abc7ffad1602670a931996))


### Bug Fixes

* **01-02:** contain IRQ faults and qualify instrumented CPU isolation ([fc45d7d](https://github.com/szTheory/glueyneo/commit/fc45d7d9d7113412cac82f483be35cb6ce41e3e5))
* **01-04:** parse the executed audit control receipt ([5d4d25d](https://github.com/szTheory/glueyneo/commit/5d4d25d48eba70bfc3b77dcfb02ca1b50eac343a))
* **01-04:** retain complete bounded CTest evidence ([fbf41a0](https://github.com/szTheory/glueyneo/commit/fbf41a032c6dbda2021ea4aa098e4f1554a1772f))
* **01-07:** refine level-7 and MOVE contract ([c92b86b](https://github.com/szTheory/glueyneo/commit/c92b86bcbcfa06d2c54751f09f93001d46356437))
* **01-08:** count committed reverted churn ([fce061c](https://github.com/szTheory/glueyneo/commit/fce061c6d95ac7c35dc9ab54a19e984ede5fd114))
* **01-08:** parse current CTest log receipts ([d8c5450](https://github.com/szTheory/glueyneo/commit/d8c5450ff40fc5121605d8429773098caac29f2c))
* **01-12:** validate private state instruction counters ([8678438](https://github.com/szTheory/glueyneo/commit/8678438ec414a46101b83c662df019299dc0d0f6))
* **01-14:** bind qualification receipts to exact lane execution ([ca79b00](https://github.com/szTheory/glueyneo/commit/ca79b00f368120a4087705d669eaa10de7e930ab))
* **01-15:** consolidate F14-03 closure into four tasks ([67d02d9](https://github.com/szTheory/glueyneo/commit/67d02d961ee19f2a7dadc581f17f819e6ae585c5))
* **01-19:** reject ambiguous negative-control summaries and status text ([7195b76](https://github.com/szTheory/glueyneo/commit/7195b76010b604f1aa8399cf5cd88aaf447f17e7))
* **01-22:** add expanded continuation receipt profile ([3932594](https://github.com/szTheory/glueyneo/commit/3932594df7556398e514422a8ebe5c81af8877a5))
* **01-22:** preserve guest-reachable odd continuation state ([7f55bf7](https://github.com/szTheory/glueyneo/commit/7f55bf75842d5056a6efd885472913f076214065))
* **01-23:** align seal budget and contributor status ([306500a](https://github.com/szTheory/glueyneo/commit/306500a99152b7b62db06464dafc9711365461ea))
* **01-23:** reject cumulative churn decreases ([7861217](https://github.com/szTheory/glueyneo/commit/7861217ecd62855677be5071928b8a08b86a89bb))
* **01-28:** restore admission gate and canonical contributor navigation ([be6cfdd](https://github.com/szTheory/glueyneo/commit/be6cfddfd121d1bf4331f9ce815b74af2d279b46))
* **01-29:** exercise preservation closeout path ([3cee20d](https://github.com/szTheory/glueyneo/commit/3cee20df895746c6fe4ffb03e72c256250664da3))
* **01:** declare admission plan failure signals and summary output ([2eb9fb1](https://github.com/szTheory/glueyneo/commit/2eb9fb166a5ebd9e3fcf7bef520ce8a362bbb7f1))
* **01:** require evidence-backed gap UAT reconciliation ([9ffc944](https://github.com/szTheory/glueyneo/commit/9ffc944a090a2e7cfefa7e05f2490e4babd3dcae))
* **01:** state gap plan verification failure signals ([0bedea2](https://github.com/szTheory/glueyneo/commit/0bedea2e3c3cfa4d0a84651580b264f02454eca9))
* **01:** validate both plan 29 terminal dispositions ([4aac243](https://github.com/szTheory/glueyneo/commit/4aac243fdacd7ab0ea6806186bab7943c1e25399))
* **02-02:** validate diagnostic media transactionally ([1e83589](https://github.com/szTheory/glueyneo/commit/1e83589b9d780cbcfc4d292182252e820c0fd16d))
* **02:** revise SDK plans from checker feedback ([82aa674](https://github.com/szTheory/glueyneo/commit/82aa6744a0dd0e8e21a175094a1adad6947f0bea))
* **03-05:** support staging-only release recovery ([#6](https://github.com/szTheory/glueyneo/issues/6)) ([7ae2acd](https://github.com/szTheory/glueyneo/commit/7ae2acd02ad07ac0b9a971aca0173923bfa17159))
* **03:** name public-content plan analogs ([ac5b75e](https://github.com/szTheory/glueyneo/commit/ac5b75e81681a141a0573130b759766ef8a9e983))
* **03:** revise plans based on checker feedback ([3084793](https://github.com/szTheory/glueyneo/commit/308479347a4ed7bee6f3ccc4c148ebe0148aa2a5))
* build SDK archives at the manifest version ([#5](https://github.com/szTheory/glueyneo/issues/5)) ([d1faa99](https://github.com/szTheory/glueyneo/commit/d1faa99827f4b707fc31358a7f3a4e3c57989dd2))
* **release:** map platform jobs to SDK lanes ([#7](https://github.com/szTheory/glueyneo/issues/7)) ([6eb6252](https://github.com/szTheory/glueyneo/commit/6eb6252e85b520bc38494a0a90c5b09e43e407bf))
