# Phase 07: Usable source-bound SDK delivery - Context

**Gathered:** 2026-10-28
**Status:** Ready for planning

<domain>
## Phase Boundary

Deliver usable native continuation/persistence examples and a distributable of
the actual intended public source through the existing protected package/release
workflow. Repair EVID-06 / AUD-02 and BUILD-05 / AUD-03 and satisfy DOC-03 and
DEL-06. The approved requirements and acceptance interpretation are unchanged.

Phases 04–06 remain accepted at their recorded identities and bounded scopes.
This phase exercises their capabilities through real installed consumers; it
does not add games, BIOS/board profiles, memory cards, host durability protocols,
frontend families, hardware-fidelity or performance claims. Public SDK v0.2.1,
planning milestone v0.2 and the next package version have separate meanings.
Discussion does not implement, qualify or publish a new SDK.
</domain>

<decisions>
## Implementation Decisions

The user selected all four discussion areas and delegated broad/deep relevant
role analysis, primary-source research, adversarial challenge and automatic
adoption of the coherent recommendations. Three read-only specialist passes
covered examples/guidance, sanitizer/evidence repairs and delivery; the examples
specialist also challenged the combined synthesis. No separate preference
interview is required for routine choices within these decisions.

### Native examples and first-run experience

- **D7-01:** Ship two focused C17 examples, one for native continuation and one
  for native persistence, alongside the existing diagnostic example. Build them
  out of tree against installed `Glueyneo::glueyneo` using audited original
  public fixture data or its included reproducible recipe. No private ROM/BIOS,
  capture, state or local scene configuration is a first-run prerequisite.
  Keep source small enough to copy and understand; no new runtime dependency,
  general host framework, serializer or CLI library is warranted.
- **D7-02:** The continuation example captures at an accepted completed-call
  boundary, loads matching immutable media into an independent destination,
  restores, supplies the same future inputs and compares meaningful guest
  effects, deterministic time, video and nontrivial PCM for the exercised
  profile. Include a bounded rejection case and demonstrate usable unchanged
  continuation afterward. Example acceptance also runs a genuinely fresh
  process route; a byte roundtrip, successful return or nonzero frame is not
  continuation evidence. Reuse accepted public fixture/witness logic without
  adding public test-only accessors or another private-game campaign.
- **D7-03:** The persistence example demonstrates guest-written SRAM, immutable
  export bytes, one authoritative writer/slot, publication before ACK, teardown
  and fresh-process reopening with guest consumption. Make portable native
  query/export/import/receipt behavior a distinct route from host file commits.
  File-commit success is limited to the actually tested Darwin/APFS protocol;
  another host reports that route unsupported and may still exercise the
  portable API route. A portable API pass never substitutes for a durable-file
  pass, and no GNU/Linux or Windows durability implementation is added by
  implication. Missing first save and malformed/unreadable existing save have
  distinct outcomes; existing invalid data never silently becomes a fresh slot.
  Prove guest consumption through public observations: prefer a small audited
  original guest variant that emits a value-dependent public video/run result
  before new initialization can mask the read. The existing witness uses
  `gn_test_mvs_read_bus8` and cannot simply be copied into an installed sample.
  Add no public bus/debug accessor for this tutorial. If public output cannot
  express the check within existing modeled behavior, a small bounded reader
  of the documented GNST schema is an explicitly version-bound alternative;
  raw SRAM equality alone is never a guest-consumption oracle.
- **D7-04:** Reuse a small consumer-owned authoritative-slot helper derived from
  the accepted save witness, with tests exercising the same production helper
  where practical. Keep test failpoints, fault-control CLI, observers and
  process-supervisor machinery out of installed examples. The helper is sample
  host code, outside the native core and public core ABI. A small justified
  local copy remains preferable to an unnecessary dependency; record origin,
  license, ownership and drift checks if copying instead of sharing. Extraction
  that changes accepted behavior requires the affected Phase 05 regressions;
  a shared writer extraction specifically reruns the save suite, host
  fault/recovery and fresh-reader checks against the resulting source.
  Unchanged acceptance is not reopened merely by moving documentation.
- **D7-05:** Package all sources, fixture recipes/data, notices and build files
  needed by the examples. Build and run them from extracted and relocated
  static/shared installations without source-tree/private-header access,
  test hooks, network fetches or manually repaired runtime link flags. Use
  bounded execution and concise machine-checkable outcomes with nonzero failure
  status. Keep the C host source/API consumable as C despite the private ymfm
  C++ runtime requirement; retain a separate C++ header/link consumer.
  Use a fresh, explicit scratch directory; refuse unexpected existing slots
  by default and make intentional reopening/discard explicit. State the
  trusted-directory/single-writer assumption; do not claim protection from a
  hostile concurrent directory editor. Disclose the existing generated public
  MVS fixture's approximately 64 MiB extent and bound generation/load work;
  do not invent a peak-memory measurement. Do not optimize the fixture into a
  new loader/profile as part of this delivery step.

### Support, compatibility and safe operation guidance

- **D7-06:** Provide one task-oriented entry guide: obtain/build/install, run
  continuation, run persistence, interpret failures and choose supported
  operations. Link to the existing owning native-state, native-save and
  frontend contracts for details; update stale instructions and exact-text
  validators together. Do not duplicate volatile protocol/version tables across
  README, examples and release prose. Compile/run the documented commands from
  the delivered layout so prose cannot rely on an unshipped checkout helper.
- **D7-07:** Present separate named evidence matrices for package consumption
  (source/artifact, OS/architecture, compiler/SDK, configuration and linkage),
  native state exchange (profiles/media/semantic identities and actual build
  pairs), host persistence (OS/filesystem, commit/failure stages and loss
  windows) and frontend policies (exact pin/binary/configuration and allowed
  operations). Link current evidence and distinguish pass, fail, unsupported,
  skipped and unknown. A packaged binary or one passing row does not qualify
  every feature on that OS or cross-platform state exchange.
- **D7-08:** Keep package release, public ABI, snapshot format, replay behavior
  and durable-save compatibility independent. Source/artifact digests establish
  provenance; do not add an exact-source-SHA state import gate or reset semantic
  identities merely because public history or package numbering changes.
  Matching identities are necessary contracts, not proof of every combination.
  Document only actual tested exchange and rejection behavior; no permanent
  cross-version promise, migration system or external format interchange.
- **D7-09:** Make the high-cost mistakes visible at the relevant example step:
  full snapshots rewind guest SRAM; host scopes/ACK ownership never rewind;
  resolve outstanding or uncertain disk work before branch/slot changes and
  teardown; explicit discard accepts loss and performs no hidden flush. Keep
  GNST, RASTATE, raw SAVE_RAM and GNSV distinct. Historical-SRAM and
  preserve-current-SRAM frontend modes have different continuation claims.
  Preserve the qualified pinned frontend matrix: state/load/undo with periodic
  autosave disabled; periodic autosave/restart separately without state/undo.
  No simultaneous-threaded safety or raw-save crash-atomicity claim is added.

### Instrumented SDK experience and bounded audit repairs

- **D7-10:** For an explicitly instrumented static SDK, export the necessary
  sanitizer runtime link usage through the installed target/dependency closure
  so final C and C++ executables link without handwritten repair flags. Keep
  compile instrumentation private to the selected SDK build and preserve the
  existing private ymfm C++ runtime requirement. Propagate only necessary
  runtime-selecting link options, not developer warnings, frame-pointer,
  recovery-policy or consumer compile-instrumentation flags. Use existing
  target-scoped CMake mechanisms compatible with the current 3.20 floor;
  a small conditional local usage target is acceptable, not a new dependency.
- **D7-11:** Keep ordinary `GLUEYNEO_SDK_SANITIZER=NONE` static/shared packages
  uninstrumented with no sanitizer usage requirements. Instrumented developer
  builds use existing ASan+UBSan and separate TSan modes and distinct prefixes;
  do not silently mix them or create a new public sanitizer artifact fleet.
  Qualify named combinations through existing capable Linux Clang CI and
  available local AppleClang routes, publishing support only for actual passing
  installed/relocated final-link and execution rows. Flag acceptance or a
  historical in-tree runtime test alone is insufficient. Unsupported
  compiler/linker/runtime combinations fail clearly or remain explicitly
  unsupported; they never become a passing consumer result.
- **D7-12:** Add meaningful instrumented installed C and C++ consumer regressions
  that exercise real loaded runtime/chip paths, force the required archive
  objects into the final link, run successfully and need no manual sanitizer
  flags. Preserve the ordinary static/shared consumers and a negative control
  detecting missing required link usage. Check both relevant language/toolchain
  paths instead of trusting the current C-only probes for private C++ objects.
  Reconcile the blanket no-sanitizer-export statement in `docs/testing.md`,
  sanitizer controls and export validators with the conditional contract.
  An instrumented static library does not promise a fully static executable,
  embedded sanitizer runtimes, arbitrary runtime redistribution or support for
  instrumented shared packages without separate evidence.
- **D7-13:** Repair non-object row handling at the actual evidence/manifest
  boundaries, before sorting, `.get`, hashing, set construction or comparisons
  assume dictionaries. Cover null, array, string, number and boolean entries,
  including mixed valid/invalid lists. Audit source/Unity/artifact rows, importer
  source rows and manifest dependency/file/fixture collections; retain existing
  guarded case/matrix paths. Raise the documented stable `EvidenceError` reason
  for the relevant boundary; preserve valid inputs, ordering, duplicate,
  identity/digest and fail-closed rules. No broad exception wrapper, schema
  dependency, schema migration or rewrite of frozen evidence is justified.
- **D7-14:** Pair AUD-02/03 repairs with focused named boundary/final-consumer
  controls and update the existing verification entrypoints' expected case
  inventory. Preserve first failures and actual outcomes. A rejected null row
  ending in an arbitrary traceback is not the documented error contract;
  archive creation is not proof of final sanitizer runtime linkage. Plan
  machine-checkable prohibitions with explicit test-tier enforcement and
  concrete commands, not a later human disposition placeholder.

### Public delivery and release presentation

- **D7-15:** Extend the existing curated source archive and one ordinary SDK
  bundle per qualified platform containing separate static/shared installs.
  Add the runnable examples and applicable owning guides/notices to that
  layout. Retain Release Please as package-version authority and the existing
  protected draft/stage/recovery/publication flow; discussion does not assign a
  version or create an alternative release system. Clearly describe the new
  bounded continuation/persistence capabilities alongside the separately bound
  old diagnostic v0.2.1 release, without suggesting broad Neo Geo support.
- **D7-16:** Qualify the actual intended clean public tree, not the later private
  development branch or a stale diagnostic receipt. Stage publication through
  the existing isolated sanitized-source route; never push private local
  history/refs. Record local-to-public revision/content correspondence where
  necessary and verify intended source-byte identity. Preserve dated acceptance
  and failed receipts rather than rewriting their SHAs. Release manifests bind
  the exact public source commit and archive/artifact digests; mutable planning
  `state_head` is not the release source identity.
- **D7-17:** Reconcile the complete current rights/provenance and package/source
  inventories before publication, including the historical eleven-path gap
  and every subsequent applicable addition/change. Eleven is an old finding,
  not a fixed repair quota. Retain pinned chips, ymfm, zlib, libretro and test
  dependency notices where applicable, keeping original fixtures and third-party
  authorship distinct. A digest or clean pattern scan establishes no
  redistribution right. Scan the intended publication history, source, supplied
  logs and actual archives; keep scanners bounded, fail closed and explicit
  about uncovered classes/blind spots. Do not add a blanket history/rights
  exception to admit new or changed source.
- **D7-18:** Prove the extracted curated source can build offline and that every
  source/example/verification command advertised as runnable from the package
  has its required shipped closure. The current broad tests directory and
  narrow tools allowlist are a known inspection gap. Include the small public
  helper closure actually needed or narrow unsupported instructions explicitly;
  do not turn this into packaging every private/frontend/development tool or
  claim a full offline repository test suite without exercising it. Use current
  public original fixtures; private-scene qualification remains local evidence.
- **D7-19:** At delivery, run current-public-source static/shared consumer checks
  on the existing named platform profiles, then stage the complete release and
  verify actual downloaded bytes/manifests, notices and offline/relocated
  consumers/examples. Package consumption and host-file example support remain
  separate rows: another platform must exercise the portable native path and
  report the narrower host route unsupported. Retain protected exact-head checks,
  independent exact-SHA review and the scoped trusted release job; no second
  account or ceremonial approval is required under PROJECT-D-50. The first live
  fork trial remains deferred/unverified and is not fabricated by an owner PR.
- **D7-20:** Reuse existing local CI, package/source scanners, installed-consumer
  tests and capable runner lanes. Preserve fail-safe change classification,
  cold/relocated checks and bounded parallelism; add new example/helper paths to
  source identities and routing. Serialize commands that rebuild the same
  output tree, avoid duplicate preparation and measure critical path and
  runner-minutes before expanding CI. Target zero required human UAT for
  machine-observable claims. Fix/review in-scope defects within the authorized
  later development step; reopen only affected behavior/evidence after a
  relevant change or concrete regression. No lifetime run quota, per-run
  publication permission or replay of unchanged accepted campaigns.

### Agent discretion, confidence and reopening

Research/planning choose exact sample names, small helper extraction versus
audited copy, result-record layout, focused error vectors, conditional CMake
usage representation and proportionate test registration. No new dependency or
runtime architecture is needed. Prefer understandable local code and existing
seams; copied code retains ownership/provenance duties.

Confidence is high in ownership, semantic-identity separation, explicit row
validation and retaining the release format. Confidence is medium in the
precise example extraction seam, instrumented installed consumer combinations,
source-archive command closure and public-source inventory until executed.
These are validation needs, not runtime passes. Reopen the affected decision
if a required consumer cannot work without widening host/ABI scope, source or
rights identity cannot be established, necessary sanitizer runtime linkage
cannot be represented on a required named toolchain, or an actual frontend
configuration requirement contradicts the accepted operation matrix. Keep a
real credential/external blocker narrow and continue independent work.

Only discussion is authorized by this invocation. Pause before planning,
execution, verification and shipping; no release or next named step starts here.
</decisions>

<canonical_refs>
## Canonical References

Downstream agents MUST read current scope and the applicable owning references.
Historical receipts qualify only their recorded identities. There is no phase
SPEC, prior Phase 07 context/plan or matching pending todo at initialization.
The user's prompt.txt label referred to the inline discussion method; no
repository file of that name was found. Apply the supplied instruction and
the current methodology below, not an invented file reference.

### Scope, decisions and accepted inputs

- `AGENTS.md`, `.planning/PROJECT.md` and `.planning/METHODOLOGY.md` — core/host,
  language, dependency, privacy, research, automated acceptance and step pauses.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md`,
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md` and
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md` — Phase 07
  scope, EVID-06/BUILD-05/DOC-03/DEL-06 and acceptance/exclusions.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-CONTEXT.md`,
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-VERIFICATION.md`
  and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/04-native-playable-continuation/04-UAT.md`
  — accepted native continuation decisions and covered identities.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-CONTEXT.md`,
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-VERIFICATION.md`,
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/05-UAT.md`
  and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/05-durable-mvs-backup-ram/deferred-items.md`
  — host protocol/ownership, current acceptance and old global inventory gap.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-CONTEXT.md`,
  `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-VERIFICATION.md`
  and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-UAT.md`
  — pinned actual frontend policies, evidence and reopening limits.
- `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-CLOSEOUT.md`
  and `.planning/workstreams/cpu-bus-diagnostic-sdk-alpha/milestones/v0.1-phases/03-distributable-release-qualification/03-DELIVERY-RECEIPT.json`
  — AUD-02/03 provenance and existing delivery identity; not new-source evidence.
- `.planning/preparation/README.md`, `.planning/preparation/DECISIONS.md`,
  `.planning/preparation/2026-10-25-continuation-persistence-direction.md` and
  `.planning/preparation/2026-10-25-continuation-frontend-research.md` — dated
  retrieval/source ancestry; current contracts supersede proposals.

### Examples, runtime and contract integration

- `README.md`, `include/glueyneo/glueyneo.h`, `docs/native-state.md`,
  `docs/native-save.md`, `docs/frontend-continuation.md`,
  `docs/ownership-and-errors.md`, `docs/evidence-schema.md` and `docs/testing.md`
  — existing public API, owning contracts and exact-text test interfaces.
- `examples/diagnostic.c`, `tests/consumers/CMakeLists.txt`,
  `tests/consumers/check_package.py`, `tests/consumers/test_check_package.py`,
  `tests/consumers/test_playable_install.py`,
  `tests/consumers/test_release_consumer.py` and `tests/consumers/test_exports.py`
  — installed, extracted, relocated and public-header consumer patterns.
- `tests/sdk/state_process.c`, `tests/sdk/save_process.c`,
  `tests/sdk/save_host.c`, `tests/sdk/save_host.h`,
  `tests/sdk/test_save_process.py`, `tests/fixture/public_save_guest.c`,
  `tests/fixture/public_sound_guest.c`, `tests/fixture/rights-manifest.json` and
  `tests/fixture/ORACLE.md` — reusable behavioral witnesses, helper seam,
  original recipe rights and emulator-only oracle limits.
- `CMakeLists.txt`, `CMakePresets.json`, `cmake/GlueyneoConfig.cmake.in`,
  `tools/sdk_evidence.py`, `tests/sdk/test_evidence.py`,
  `tests/sdk/controls.py` and `tools/verify_sdk.py` — conditional instrumentation,
  installed exports, row boundaries, negative controls and verification routing.

### Public source and delivery gates

- `docs/releasing.md`, `docs/public-content.md`, `docs/rights-inventory.md`,
  `tools/public_content.py`, `tools/release_manifest.py`,
  `tools/release_state.py`, `tools/workflow/release_identity.py`,
  `tools/workflow/release_build_reuse.py`, `tools/workflow/ci_policy.py`,
  `.github/workflows/ci.yml`, `.github/workflows/release.yml` and
  `.release-please-manifest.json` — existing protected flow, archive closure,
  manifests, rights/privacy checks, version ownership and classification.
- `third_party/ymfm/NOTICE.md`, `third_party/ymfm/LICENSE`,
  `third_party/chips/NOTICE.md`, `third_party/libretro/NOTICE.md`,
  `third_party/zlib/LICENSE` and `third_party/unity/PROVENANCE.md` — selected
  dependency ancestry, retained licenses and private-interface boundaries.

### External primary sources inspected 2026-10-28

These support design reasoning about the named upstream interfaces. They do
not prove any new Glueyneo build, sanitizer runtime, durability or release pass.

- [CMake 3.20 link options](https://cmake.org/cmake/help/v3.20/command/target_link_options.html)
  and [transitive usage](https://cmake.org/cmake/help/v3.20/manual/cmake-buildsystem.7.html#transitive-usage-requirements)
  — distinguish private build options from consumer link requirements; a static
  archive has no executable link step. Exact generator expressions need tests.
- [CMake 3.20 packages](https://cmake.org/cmake/help/v3.20/manual/cmake-packages.7.html)
  and [import/export guide](https://cmake.org/cmake/help/v3.20/guide/importing-exporting/index.html)
  — config/imported target and relocatable layout mechanisms available at the
  retained floor; not Glueyneo toolchain qualification.
- [Clang ASan](https://clang.llvm.org/docs/AddressSanitizer.html),
  [UBSan](https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html) and
  [TSan](https://clang.llvm.org/docs/ThreadSanitizer.html) — runtime selection,
  separate sanitizer constraints and final executable linkage. A static SDK
  archive differs from a fully static executable; developer runtimes are not
  ordinary production package requirements. Compiler/runtime pins remain
  execution evidence, not these moving documentation URLs.
- [Python JSON documentation](https://docs.python.org/3/library/json.html)
  — decoded JSON can contain null, booleans, scalars and arrays; successful JSON
  decoding does not establish dictionary-shaped evidence rows. The project owns
  its schema/error categories; no new JSON library is needed.
- [GitHub protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
  and [secure Actions use](https://docs.github.com/en/actions/reference/security/secure-use)
  — required checks and least-privilege/untrusted-code separation. Current
  configured protections and token/event behavior need their own evidence;
  PROJECT-D-50 owns this project's independent review policy.
- [GitHub releases](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository?tool=cli)
  and [source archives](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives)
  — draft publication and ref/commit archive behavior; the existing curated
  package manifests and downloaded consumer checks remain authoritative here.
- [SQLite corruption lessons](https://www.sqlite.org/howtocorrupt.html) —
  reinforces writer ownership and unresolved-transaction cautions as an analogy
  only. Glueyneo adds no SQLite dependency and inherits none of its recovery or
  durability guarantees.
</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets

- Installed diagnostic/sound consumers, public original save/sound guest recipes,
  native state/save process witnesses and the checked Darwin host-save helper.
- Existing GNST/GNSV APIs, separate compatibility metadata, staged atomic
  rejection and retained SRAM; no new codec or persistence framework is needed.
- Existing source/per-platform combined bundles, manifest digests, downloaded
  consumers, release recovery and rights/content scanners.

### Established Patterns

- C17 callers with opaque instances and explicit ownership; private C++ ymfm,
  host-owned files/pacing and deterministic guest time.
- Target-scoped CMake/CTest and exact installed consumer checks; public fixtures
  recur while private scene payloads remain local.
- Exact-source evidence with failures/unknowns retained and current contracts
  separated from historical receipts.

### Integration Points and Inspection Gaps

- Only `examples/diagnostic.c` exists; installed consumer packaging currently
  copies diagnostic, header and sound examples rather than continuation/save.
- `tests/sdk/save_host.c` is a Darwin/F_FULLFSYNC witness with test fault/stage
  surfaces; extract the small safe host seam instead of distributing the harness.
- Instrumentation compile/link options are currently private; static final-link
  runtime propagation and C++ probe coverage need the bounded AUD-03 repair.
- Evidence row collections can sort/dereference non-objects before the intended
  named error; existing case/matrix checks show a reusable guard pattern.
- The source archive includes tests with only selected tools, and the old global
  rights inventory omits Phase 05 additions. Both need current closure checks;
  neither inspection establishes a newly passing package.
</code_context>

<specifics>
## Specific Ideas

Use distinct sample outcomes for capture/restore/rejection, guest-consumed
reopened SRAM, committed/not-committed/uncertain publication and unsupported
host commits. Show the user where an intentional snapshot rollback can replace
newer SRAM and where host work must be resolved. A small copying-friendly
example is useful only if its safe default, failure path and packaged build are
executable; avoid turning a tutorial into a configurable emulator host.

The discussion log records alternatives, role tradeoffs and the adversarial
refinements for human review. Downstream planning consumes this context and
its canonical references rather than treating that log as another contract.
</specifics>

<deferred>
## Deferred Ideas

- New game/board/BIOS/memory-card support, a real shared-host/FFI product,
  performance work, rewind/netplay and hardware-fidelity qualification.
- Additional OS/filesystem durability protocols, multi-writer/cloud saves,
  general migrations or external state/save interoperability.
- Combined threaded autosave/restore qualification, new frontend pins/families,
  queued physical output rollback and universal power-loss guarantees.
- Instrumented shared-package qualification, a sanitizer artifact fleet or a
  new CI/release/dependency framework without a demonstrated consumer need.
- AUD-01/04 retain their accepted deferred dispositions; AUD-05/06 and frozen
  evidence identities are not reopened by these two selected repairs.

No additional requirement or pending todo was folded into Phase 07.
</deferred>

---

*Phase: 07-usable-source-bound-sdk-delivery*
*Context gathered: 2026-10-28*
