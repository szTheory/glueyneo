# Phase 07: Usable source-bound SDK delivery — Research

**Researched:** 2026-10-28
**Domain:** Native C SDK examples, CMake static consumer linkage, evidence validation, source-bound packaging
**Confidence:** MEDIUM — the current seams and decisions are grounded; new consumer behavior, archive closure and host/toolchain support remain execution checks.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions (verbatim)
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

### the agent's Discretion (verbatim)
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

### Deferred Ideas (OUT OF SCOPE, verbatim)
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
</user_constraints>


<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|---|---|---|
| EVID-06 | A maintainer gets the documented evidence-validation error for null and other non-object rows, covered by boundary regressions, while invalid evidence continues to fail closed (AUD-02). [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:56] | Repair object guards at evidence/manifest collection boundaries before row operations; retain stable EvidenceError and add type/mixed-row regressions. |
| BUILD-05 | An integrator can install and link an instrumented static SDK consumer on explicitly supported sanitizer toolchains without manually repairing missing sanitizer-runtime link requirements; ordinary packages remain uninstrumented (AUD-03). [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:57] | Export only needed runtime-link usage for instrumented static package; test relocated C and C++ final links and NONE controls. |
| DOC-03 | An integrator can build and run native continuation and persistence examples and inspect the supported boundaries, lifecycle/rollback policy, compatibility matrix, save-slot ownership and tested host durability/loss-window limits. [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:61] | Add two public-only C17 installed examples, guest-level fresh-process oracles, a task guide and separate support matrices. |
| DEL-06 | An integrator can obtain and consume a source-bound distributable containing the new capabilities through the existing protected release/package workflow, with current-source static/shared consumer evidence and explicit platform/frontend support limits. [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/REQUIREMENTS.md:62] | Extend the curated archive and existing protected build/stage/download checks with command closure, notices and exact source/artifact identity. |
</phase_requirements>

## Summary

Phase 07 is a delivery and evidence phase around accepted Phase 04–06 behavior. It adds no new core runtime architecture. The current public v0.2.1 package remains bound to its recorded diagnostic commit, and the active project says later continuation/save work is not yet in a new release. Therefore plan qualification against the exact intended public source and do not use the old release or accepted receipts as current-source proof. [VERIFIED: .planning/PROJECT.md:5,13,19-34; .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/ROADMAP.md:128-145,160-164]

**Primary recommendation:** keep C17, target-based CMake, CTest, Python standard-library tooling, pinned Unity, and the existing sanitized-source/protected release path. Plan four linked workstreams: (1) guard evidence and manifest rows before sort/dereference/hash/set operations; (2) propagate only necessary sanitizer runtime link usage through the instrumented static export; (3) ship two installed public-only examples that prove continuation and persistence through guest-visible fresh-process behavior; and (4) close guide-command/archive/rights inventories and validate downloaded source and artifact consumers. No package or runtime dependency is warranted. [VERIFIED: CMakeLists.txt:58-117,154-178; tools/sdk_evidence.py:165-205,335-354,542-615,851-912; tools/release_manifest.py:22-47,301-389]

The principal failure modes are false inference: decoded JSON is not guaranteed to contain object rows; a static archive build does not link a downstream executable; byte equality does not establish guest continuation/consumption; archive hashes do not establish release identity, rights or shipped command closure. Keep each matrix and claim scoped to the identity and oracle that produced it. [CITED: https://docs.python.org/3.14/library/json.html; https://cmake.org/cmake/help/v3.20/command/target_link_options.html; VERIFIED: context D7-02..19]

## Architectural Responsibility Map

| Capability | Primary owner | Secondary | Rationale |
|---|---|---|---|
| Installed examples and guide | Native consumer | SDK package | Consumer code owns arguments, process lifecycle and host paths; package supplies public API. |
| Snapshot and guest continuation | Native core/API | Consumer | Core owns state capture/restore; consumer owns matching media, same future inputs and observed outputs. |
| Save slot and file commit | Consumer plus host filesystem | Native core/API | Core export/query/import is portable; example host code owns writer, commit and ACK sequence. |
| Evidence validation | Python evidence tooling | Test entrypoint | Guard untrusted JSON at the collection boundary before dictionary-only operations. |
| Sanitizer consumer link | Exported CMake target | Final executable | Static archive has no final link step; exported usage must reach the consuming executable. |
| Source/artifact delivery | Protected release workflow | Curated archive | Existing workflow owns source staging, build, manifests, review and publication. |

These boundaries follow the project rule that the core remains independent of host filesystem, frontend, devices, network and wall clock. [VERIFIED: AGENTS.md:7-13; context D7-03,D7-10,D7-15..19]

## Project Constraints (from AGENTS.md)

- Keep owned runtime and selected dependencies in C by default; use C17, target-based CMake and CTest; retain the narrowly approved private C++14 ymfm exception. [VERIFIED: AGENTS.md:7-10; CMakeLists.txt:66-67]
- Keep core independent of host I/O/services and use explicit ownership, buffers, errors, deterministic time and per-instance state. [VERIFIED: AGENTS.md:8,11-13]
- Use primary sources, record exact revision/oracle/uncertainty, pair behavior changes with automated evidence and docs, preserve failures, and avoid broad unqualified platform/game/performance claims. [VERIFIED: AGENTS.md:15-21; ROADMAP.md:141-164]
- Preserve dependency and fixture licenses/notices. Do not publish commercial ROMs, BIOS, private states/captures or private outputs without established rights; hashes are not rights. Avoid personal paths, machine identifiers, private URLs and secret output. [VERIFIED: AGENTS.md:36-42]
- Honor GSD workflow pauses and current methodology; this research does not implement, qualify, publish, switch branches or advance the named workflow step. [VERIFIED: AGENTS.md:23-34; METHODOLOGY.md:19-46,66-97,99-216]

## Standard Stack

| Technology | Existing seam | Recommendation |
|---|---|---|
| C17 / CMake | Root requires CMake 3.20 and defines C17 library. [VERIFIED: CMakeLists.txt:1,169-178] | Keep examples public C17 consumers and extend current target exports. |
| CMake / CTest | Installed consumer project and package CTests exist. [VERIFIED: tests/consumers/CMakeLists.txt:1-31; CMakeLists.txt:1635-1670] | Extend package build/docs/consumer checks; run from extracted and relocated install. |
| Python stdlib | Evidence validator and release manifest are existing Python tools. [VERIFIED: tools/sdk_evidence.py:165-170; tools/release_manifest.py:1-20] | Add local guards and mutation cases; do not add schema dependency. |
| Unity | Existing pinned test dependency and notice are packaged. [VERIFIED: tools/sdk_evidence.py:19-27,82-100; tools/release_manifest.py:356-367] | Keep pin and notice; add no testing dependency. |
| GitHub Actions | Existing workflow separates build lanes and scoped release control. [VERIFIED: .github/workflows/release.yml:22-38,126-176,185-211] | Extend existing flow and its source/artifact evidence, not a new publisher. |

Current selector values are exactly “NONE”, “ADDRESS_UNDEFINED” and “THREAD”; current sanitizer option strings include “-fsanitize=address,undefined” and “-fsanitize=thread”. [VERIFIED: CMakeLists.txt:58-106] Compile flags are private and static target link options are skipped. [VERIFIED: CMakeLists.txt:109-117] CMake documents that static libraries have no linker step and target usage requirements can propagate to dependents. Use an exportable conditional usage requirement for only the runtime selector, then prove installed/relocated final C and C++ links. [CITED: https://cmake.org/cmake/help/v3.20/command/target_link_options.html; https://cmake.org/cmake/help/v3.20/manual/cmake-buildsystem.7.html#transitive-usage-requirements]

No external package is proposed or installed. Package legitimacy audit is not applicable. [VERIFIED: context D7-01,D7-10..20; existing dependency/configuration inspection]

### Alternatives considered

| Instead of | Recommendation |
|---|---|
| Manual sanitizer flags in integrator instructions | Reject; BUILD-05 requires installed static consumer link requirements without manual repair. Clang documents sanitizer options on final program link. [VERIFIED: context D7-10..12; CITED: https://clang.llvm.org/docs/AddressSanitizer.html; https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html; https://clang.llvm.org/docs/ThreadSanitizer.html] |
| Broad try/except or JSON schema dependency | Reject; validate locally and preserve named EvidenceError at each boundary. [VERIFIED: context D7-13; tools/sdk_evidence.py:165-170,357-359] |
| New general host framework/serializer/CLI | Reject; explicitly out of scope. [VERIFIED: context D7-01,D7-04,D7-09] |
| Whole repository/history archive or new release workflow | Reject; extend current curated source and protected staging; GitHub source archives themselves are selected-ref snapshots without repository history. [VERIFIED: tools/release_manifest.py:22-47,301-389; context D7-15..19; CITED: https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives] |
| Core persistence extraction for tutorial | Prefer sample-owned helper/copy; extract shared code only if justified and rerun affected Phase 05 save/fault/fresh-reader checks. [VERIFIED: context D7-03..05] |

## Architecture Patterns

### System flows

~~~mermaid
flowchart LR
  F[Original public fixture source or recipe] --> P[Installed SDK]
  P --> C[Continuation consumer]
  C --> B[Capture at accepted completed-call boundary]
  B --> I[Independent instance and matching immutable media]
  I --> R[Fresh-process restore]
  R --> U[Same future inputs]
  U --> O[Compare guest effects, time, video and nontrivial PCM]
  R --> X[Bounded rejection]
  X --> K[Unchanged usable continuation]
~~~

Continuation oracle is same future guest behavior after fresh-process restore; an API return, byte roundtrip or nonzero frame is insufficient. [VERIFIED: context D7-02]

~~~mermaid
flowchart LR
  G[Guest writes SRAM] --> E[Core exports immutable bytes and receipt]
  E --> W[Single consumer writer and slot]
  W --> D[Darwin/APFS commit route]
  D --> A[Publish before ACK]
  A --> T[Teardown then fresh process]
  T --> Q[Reopen and distinguish absent from invalid save]
  Q --> V[Guest consumes before initialization masks read]
  V --> O[Public value-dependent observation]
  E --> P[Portable query/export/import route]
  P --> N[Other host: portable route; file commit unsupported]
~~~

Keep portable API results separate from host durability. Preserve the pinned frontend matrix and distinct state/load/undo versus autosave/restart operation rows. [VERIFIED: context D7-03,D7-07,D7-09; Phase 06 context:114-132]

~~~mermaid
flowchart LR
  S[Intended public source commit] --> A[Existing sanitized source route]
  A --> R[Curated source archive]
  R --> B[Static and shared builds]
  B --> M[Manifest, digests and notices]
  M --> D[Protected staged release]
  D --> X[Downloaded exact artifacts]
  X --> C[Offline extracted and relocated consumers]
~~~

GitHub archives omit history; Glueyneo uses a curated custom archive, so check its own allowlist, command closure and exact intended source binding. [CITED: https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives; VERIFIED: tools/release_manifest.py:22-47,301-389]

### File and command seams

| Area | Current source of truth | Planning action |
|---|---|---|
| Malformed rows | tools/sdk_evidence.py:335-354,542-615,871-912 | Guard at source, importer, identity, dependency/file and fixture collections before sort, .get, hashing or set construction. Keep case/matrix paths already guarded. |
| Error tests | tests/sdk/test_evidence.py:123-150 | Cover null, array, string, number, boolean and mixed lists at each relevant boundary; assert exact error.reason; update verifier case inventory. |
| Sanitizer flags/export | CMakeLists.txt:58-117,154-165; cmake package config/export | Add conditional static consumer link usage, keep compile flags private and NONE untouched; check exported dependency closure after relocation. |
| Installed examples | examples/, tests/consumers/CMakeLists.txt:1-31 | Build two small public C17 consumers against Glueyneo::glueyneo; do not copy test-only bus hooks. |
| Package closure | tools/release_manifest.py:22-47,301-389 | Include examples, recipe/data, notices, and small helper closure; run guide commands offline from extracted layout. |
| Release/test entrypoints | tools/verify_sdk.py:2395-2405; CMakeLists.txt:1635-1670; release/CI workflows | Extend existing tests/scanners and exact-text validators, keeping protected source/artifact route. |

Existing installed consumer contract includes “find_package(Glueyneo ... EXACT CONFIG REQUIRED)”, target “Glueyneo::glueyneo”, and language feature “c_std_17”. [VERIFIED: tests/consumers/CMakeLists.txt:11-21] The installed examples should follow that existing route.

### Evidence and validation patterns

The current stable error type is “class EvidenceError(ValueError)” with a named reason property. [VERIFIED: tools/sdk_evidence.py:165-170] Existing matrix validation guards rows with “require(isinstance(row, dict), "matrix-lane-malformed", "each lane must be an object")” before row.get. [VERIFIED: tools/sdk_evidence.py:186-194] By contrast, the aggregator currently does “rows = sorted(lanes, key=lambda row: row.get("lane", ""))” before validation. [VERIFIED: tools/sdk_evidence.py:335-354] Apply the guard ordering at the actual aggregation and manifest boundaries; choose collection-appropriate stable reasons without wrapping arbitrary exceptions. [VERIFIED: context D7-13..14]

Python’s JSON decoder maps object to dict, array to list, string to str, numbers to int/float, booleans to bool and null to None; successful decoding does not imply row shape. [CITED: https://docs.python.org/3.14/library/json.html]

For sanitizer evidence, build an installed relocated consumer and force real runtime/chip archive objects into the final executable; test C and C++ final links, actual execution, missing-usage negative control and ordinary static/shared controls. Static archive creation is not a final-link test. [VERIFIED: context D7-10..12; CMakeLists.txt:109-115; CITED: CMake and Clang docs above]

### Anti-patterns

- Copy test-only gn_test_mvs_read_bus8 into a sample or publish a bus/debug accessor. [VERIFIED: context D7-03]
- Use raw state/SRAM equality or a successful return as guest continuation/consumption oracle. [VERIFIED: context D7-02..03]
- Let sanitizer flags be manual integrator repair or leak sanitizer usage into NONE. [VERIFIED: context D7-10..12]
- Catch every exception, validate only after sort/hash/dereference, or alter valid evidence ordering/digests. [VERIFIED: context D7-13..14]
- Ship source commands without their helper/data closure, package all private tools, or infer rights from digest/scan. [VERIFIED: context D7-17..18; tools/release_manifest.py:22-47]
- Treat local tool availability, one platform row, stale accepted receipts, state_head, or v0.2.1 as new release support. [VERIFIED: context D7-07..08,D7-15..19; ROADMAP.md:160-164]

## Don't Hand-Roll

| Problem | Do not build | Reuse |
|---|---|---|
| State/save encoding | Tutorial serializer, raw memory dump | Existing public state/save APIs and accepted identity semantics |
| Host persistence | Core filesystem framework | Portable core operations plus narrow consumer-owned writer |
| JSON schema | New schema dependency | Local checks and EvidenceError |
| Sanitizer integration | Consumer manual flags or sanitizer artifact fleet | Conditional exported CMake usage and installed final-link tests |
| Release management | Alternate publisher/history archive | Existing sanitized-source and protected release workflow |
| Fixture content | Private game/BIOS media | Audited original fixture or bounded public recipe |

## Common Pitfalls

| Pitfall | Prevention |
|---|---|
| Static sanitizer package “builds” but consumer fails to link | Link/run relocated C and C++ installed consumers; assert runtime/chip objects are present and no manual flags are needed. [CITED: CMake/Clang docs; VERIFIED: context D7-10..12] |
| JSON produces traceback instead of documented error | Exercise all five non-object JSON value types and mixed lists at each boundary; assert stable EvidenceError.reason. [CITED: Python JSON docs; VERIFIED: tools/sdk_evidence.py:335-354,871-912] |
| Save is reopened but not consumed by guest | Observe a value-dependent public guest output before initialization masks it; fresh process; GNST reader is only the approved version-bound fallback. [VERIFIED: context D7-03] |
| Example works only from checkout | Execute shipped commands offline from the extracted curated source against extracted/relocated static and shared installs. [VERIFIED: context D7-05..06,D7-18; tools/release_manifest.py:301-389] |
| Digest or scanner mistaken for rights/source proof | Reconcile current full source/dependency/fixture rights and bind intended public commit to artifacts; describe scanner blind spots. [VERIFIED: AGENTS.md:38-41; context D7-16..19] |
| One host/compiler treated as cross-platform support | Publish only exact tested rows; separate package, state exchange, host save and frontend matrices. [VERIFIED: context D7-07,D7-11,D7-19] |
| Shared writer extraction shifts save semantics | Prefer sample-owned helper unless sharing has clear value; rerun affected Phase 05 save, fault/recovery and fresh-reader evidence. [VERIFIED: context D7-04] |

## Validation Architecture

Nyquist validation is enabled; configured commands are “cmake --preset owned-debug && cmake --build --preset owned-debug” and “ctest --preset owned-debug”. [VERIFIED: .planning/config.json:20-25,54-55]

| Property | Current value |
|---|---|
| Test framework | CMake/CTest and Python standard-library evidence tests. [VERIFIED: CMakeLists.txt:1635-1670; tests/sdk/test_evidence.py:123-150] |
| Focused evidence command | python3 tools/verify_sdk.py --suite evidence |
| Full configured suite | ctest --preset owned-debug |
| Public content command | python3 tools/verify_sdk.py --suite public-content |
| Release consumer command | python3 tools/verify_sdk.py --suite release-consumer |
| Sanitizer lane command | python3 tools/verify_sdk.py --suite sanitizer --lane linux-clang-sanitizer |

Suite values “evidence”, “public-content”, “release-consumer”, “sanitizer” and lane “linux-clang-sanitizer” are existing parser/lane values. [VERIFIED: tools/verify_sdk.py:2395-2405; tools/sdk_evidence.py:82-95] Existing package tests include “sdk_package_build_static”, “sdk_package_build_shared”, “sdk_package_consumers_static”, “sdk_package_consumers_shared”, “sdk_package_docs_static”, “sdk_package_docs_shared”, “sdk_package_docs_readme” and “sdk_package_capabilities”. [VERIFIED: CMakeLists.txt:1635-1670]

| Requirement | Test type and target |
|---|---|
| EVID-06 | Focused Python row mutations through evidence suite; all affected row collections and five non-object types; exact named reason and valid-input preservation. Existing: tests/sdk/test_evidence.py; update evidence case inventory. |
| BUILD-05 | Installed/relocated instrumented static C and C++ final links and runs with real archive objects; negative missing-usage control; NONE static/shared controls. Existing: consumer CMake plus sanitizer suite/lane, but C++ final-link coverage is a gap. |
| DOC-03 | Compile/run both examples from delivered layout; fresh-process continuation, bounded rejection, guest-consumed persistence reopening; exact guide commands work offline against static and shared install. Existing package docs/consumer harness needs extension. |
| DEL-06 | Current intended public source, complete rights/notices and shipped command closure; source and artifact exact identities; downloaded static/shared package consumers and explicit support rows. Extend existing public-content/release-consumer workflow. |

No new test framework, configuration or package is needed. Wave 0 consists only of adding these focused cases/consumer registrations and command/archive closure. Do not run qualification at research stage. Target zero required human UAT for machine-observable claims under methodology. [VERIFIED: METHODOLOGY.md:99-105,204-216; context D7-14,D7-20]

## Environment Availability

This is an availability snapshot, not platform qualification. [VERIFIED: host probes, 2026-10-28]

| Dependency | Available / observed | Limit |
|---|---|---|
| Darwin arm64, Xcode 26.6, SDK 26.5 | Available | Does not establish CMake/sanitizer/APFS result for the future exact source. |
| CMake / CTest | 4.4.3 / 4.4.3 | Declared project floor is CMake 3.20; verify supported CI generators. |
| Ninja | 1.13.2 | Availability only. |
| Apple clang / clang++ | 21.0.0 | Runtime and C/C++ final-link support must be measured. |
| Python | 3.14.4 | Existing tools use standard library. |
| Git / GitHub CLI | 2.41.0 / 2.101.0 | No credentials/account/remote operation checked. |
| Linux Clang/GCC and Windows MSVC | Workflow profiles defined | Definitions are not current execution results; use existing CI. |

## Security Domain

Security enforcement is enabled at ASVS level 1. [VERIFIED: .planning/config.json:48-50] ASVS 5.0.0 is for web applications/services; scope it to evidence and release tooling, and do not claim ASVS conformance for the native core. Current v5 chapter names differ from older template labels. [CITED: https://asvs.owasp.org/; https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en]

| ASVS 5.0.0 chapter | Applicability |
|---|---|
| V2 Validation and Business Logic | JSON evidence row validation |
| V5 File Handling | Archive extraction, bounded members and fixture paths |
| V8 Authorization | Protected workflow permissions and exact-head checks |
| V11 Cryptography | SHA-256 identifies bytes; it does not grant rights or authenticate release |
| V13 Configuration | Explicit sanitizer modes, clear unsupported toolchains, no NONE leakage |
| V14 Data Protection | Exclude private media, states, paths, identifiers and logs |
| V15 Secure Coding and Architecture | Preserve core/host and untrusted-PR/publish boundaries |
| V16 Secure Logging and Error Handling | Stable named errors and non-sensitive public outcomes |
| V6 Authentication / V7 Session Management | Workflow token scope/lifetime only; no SDK user authentication/session |

Threat checks: malformed row and archive resource exhaustion; path traversal; untrusted PR crossing into release credentials; private material leak; provenance digest conflated with rights. Keep existing safe extraction limits and least-privilege workflow split. [VERIFIED: tools/release_manifest.py:45-47,392-425; CITED: https://docs.github.com/en/actions/reference/security/secure-use]

## Assumptions Log

| # | Assumption | Risk |
|---|---|---|
| A1 | A sample-owned helper/copy is the narrowest save-example path unless planning identifies a clearly reusable accepted seam. | Duplication or unnecessary extraction; inspect accepted Phase 05 helper first. |
| A2 | New collection-specific EvidenceError reason strings can be selected while preserving the stable named-error contract. | Existing validators may assert a reason vocabulary; inspect exact-text checks during planning. |
| A3 | Existing installed export can propagate a conditional sanitizer interface requirement across supported CMake generators. | If not, narrow supported rows or adjust export representation; verify on named toolchains. |
| A4 | An original guest variant can expose SRAM-dependent output before initialization masks the read. | If not, use the explicitly allowed version-bound GNST reader. |

## Open Questions / execution checks

1. Inspect original guest/witness code to choose the smallest public value-dependent observation before startup masks SRAM. If unavailable, use the approved GNST-version-bound fallback. [VERIFIED: context D7-03]
2. Measure exact sanitizer/compiler/generator combinations for installed C and C++ final-link/run; AppleClang availability and Linux lane definitions do not constitute passes. [VERIFIED: CMakeLists.txt:71-106; ci.yml:78-83; context D7-11..12]
3. Confirm whether exported usage target requires package-config changes beyond current static C++ runtime linkage. Validate after install and relocation. [VERIFIED: CMakeLists.txt:154-165; tests/consumers/CMakeLists.txt:11-17]
4. Reconcile full current source/rights inventory and shipped command closure against intended public source and actual archives; the historical eleven-path gap is not a repair quota. [VERIFIED: release_manifest.py:22-47; ROADMAP.md:160-164; context D7-17..18]

## Sources

### Primary in-repository evidence
- [VERIFIED: AGENTS.md:7-42] Engineering, evidence, workflow and public-hygiene directives.
- [VERIFIED: .planning/PROJECT.md:5,13,19-34; .planning/METHODOLOGY.md:19-46,66-97,99-216] Project/release boundaries and evidence-first validation.
- [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/STATE.md:138-145; REQUIREMENTS.md:56-62; ROADMAP.md:128-164] Active phase status, requirements, goal and preserved accepted outcomes.
- [VERIFIED: .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/07-usable-source-bound-sdk-delivery/07-CONTEXT.md:22-254,421-436] Locked D7 decisions and discretion/deferred scope copied verbatim above.
- [VERIFIED: CMakeLists.txt:1,58-117,154-178,1635-1670; tests/consumers/CMakeLists.txt:1-31] Build/export and package test seams.
- [VERIFIED: tools/sdk_evidence.py:82-100,165-205,335-354,542-615,851-912; tests/sdk/test_evidence.py:123-150; tools/verify_sdk.py:2395-2405] Evidence types, unsafe collection operations, error tests and verifier suites.
- [VERIFIED: tools/release_manifest.py:22-47,301-389,392-425; ci.yml:78-83; release.yml:22-38,126-176,185-211,330-388] Archive allowlist/limits and existing build/release checks.
- [VERIFIED: .planning/config.json:20-25,48-55; .planning/workstreams/cpu-bus-diagnostic-sdk-alpha/phases/06-retroarch-continuation-and-save-policies/06-CONTEXT.md:114-132] Validation/security configuration and accepted frontend boundary.

### Official references
- [CITED: https://cmake.org/cmake/help/v3.20/command/target_link_options.html; https://cmake.org/cmake/help/v3.20/manual/cmake-buildsystem.7.html#transitive-usage-requirements] CMake final-link and transitive usage requirements.
- [CITED: https://clang.llvm.org/docs/AddressSanitizer.html; https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html; https://clang.llvm.org/docs/ThreadSanitizer.html] Sanitizer compiler-driver usage; not Glueyneo-specific qualification.
- [CITED: https://docs.python.org/3.14/library/json.html] JSON decoded value types.
- [CITED: https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives; https://docs.github.com/en/actions/reference/security/secure-use] Source snapshot and workflow security boundaries.
- [CITED: https://asvs.owasp.org/; https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en] ASVS purpose, version and v5 chapter taxonomy.

## Metadata

**Confidence breakdown:** Stack HIGH (existing code read, no new dependency); architecture MEDIUM (guest-output and exported-target details need execution checks); pitfalls HIGH (current unsafe row ordering, static link gap and narrow archive allowlist directly observed).
**Validation performed:** source and official-document research only; no build, test, qualification, publication or branch operation performed.
**Research date:** 2026-10-28
**Valid until:** 2026-11-27, or sooner if CMake/Clang/workstream contracts change.
