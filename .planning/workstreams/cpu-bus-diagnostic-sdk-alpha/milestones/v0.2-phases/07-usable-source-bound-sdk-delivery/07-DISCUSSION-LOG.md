# Phase 07: Usable source-bound SDK delivery - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution
> agents. `07-CONTEXT.md` owns the decisions.

**Date:** 2026-10-28
**Phase:** 07-usable-source-bound-sdk-delivery
**Areas discussed:** Native examples and first-run experience; support and
compatibility guidance; instrumented SDK experience and bounded audit repairs;
public delivery and release presentation.

## User direction and discussion method

The initial selection offered all four areas above. The user answered yes to
all and requested broad/deep role analysis, primary-source research, viable
alternatives, pros/cons, patterns, footguns and an adversarial synthesis, with
automatic adoption of coherent recommendations. The user reaffirmed small,
flat dependencies and copying understandable code over importing unnecessary
abstractions. The inline prompt.txt label was checked; no repository file by
that name was found. The supplied text and `.planning/METHODOLOGY.md` provided
the method.

No additional per-option votes were requested. The selections below are the
agent's recommendations under that delegation, not fabricated user answers.
The workflow remains discuss-only and pauses before planning.

Three read-only `gsd-advisor-researcher` specialists covered examples/guidance,
sanitizer/evidence repairs and delivery. A further independent challenge from
the examples specialist examined the combined policy. The parent reconciled
the findings against the current requirements and actual packaging seams.
No runtime code, accepted fixture, release configuration or requirement was
changed; no emulation/build/sanitizer/frontend campaign or publication ran.

## Native examples and first-run experience

Relevant roles: C integrator, emulator output/continuation, API/ABI ownership,
save-data safety, portability, test-oracle ancestry, documentation usability
and maintenance. The public interface and guest-visible behavior matter more
than adopting an unrelated language, graphics framework or GUI pattern.

| Option | Benefit | Cost or failure mode | Selection |
| --- | --- | --- | --- |
| Two focused installed C examples | Separates full-state history from durable medium ownership; each can be copied and run | Small shared setup/helper needs an owner; host commit support must be explicit | Selected |
| One combined host with many modes | Fewer entry points and shared setup | Hides which ownership/version policy applies; invites shipping the supervisor/failpoint surface | Rejected for this small SDK; reconsider only for a concrete combined-host need |
| Documentation or compile-only calls | Smallest source/package surface | Cannot establish actual continuation or fresh-process guest consumption | Insufficient for DOC-03 |
| Reuse a small host helper in sample and tests | Avoids two drifting implementations of the tested commit sequence | Extraction changes source-bound evidence and needs affected regressions | Selected where practical |
| Copy the whole save process harness | Appears to save implementation work | Private bus reads and test hooks cannot be public installed consumer dependencies | Rejected |

Recommendations: D7-01–05. Show capture/restore and unchanged rejection using
meaningful output, and show actual reopened guest-consumed SRAM. Use existing
public recipes and installed targets with no checkout reachback or new
dependency. Prefer a small consumer-side helper over a general host abstraction.

The adversarial pass found that the current persistence witness reads guest
work RAM using `gn_test_mvs_read_bus8`; copying it would fail the public-only
consumer contract. Prefer a supplementary original guest output that exposes
the imported value through existing public observations. A strictly bounded,
documented GNST-schema observation is a version-bound alternative, not a new
public bus/debug API. Existing immutable fixtures/receipts remain unchanged.

Other counterexamples addressed: silently overwriting an ordinary user save,
invalid files treated as missing, ACK before sync completion, generated fixture
cost hidden from the tutorial, and a shared helper extraction claimed to retain
old source identity. Use an explicit fresh scratch directory, deliberate resume
semantics, one trusted writer, clear uncertain outcomes and the affected
save/fault/fresh-reader regressions. The approximately 64 MiB generated fixture
is acceptable within existing bounds; peak memory remains unmeasured.

Confidence: high in the two-example boundary and ownership; medium in the exact
helper/public-oracle seam until installed consumers exercise it. The strongest
alternative is a compact combined CLI, but it provides insufficient benefit
to justify a broader sample surface here.

## Support and compatibility guidance

Relevant roles: product clarity, first-time integrator, compatibility/ABI,
state/media identity, filesystem recovery, frontend policy, build portability
and evidence review.

| Option | Benefit | Cost or failure mode | Selection |
| --- | --- | --- | --- |
| Task-oriented guide linked to owning contracts and component-specific matrices | Clear first run and truthful feature boundaries; avoids duplicate volatile protocol tables | Links and documented commands need package-layout checks | Selected |
| One broad supported-platform table | Easy to scan | A binary build row is mistaken for state exchange, durability or frontend support | Rejected as the whole support contract |
| Contract documents alone | Avoids another entry document | Buries the runnable sequence and recovery path in protocol detail | Keep as canonical detail, with an entry guide |
| Exact source-SHA state gate | Simple-looking compatibility rule | Confuses provenance with independent semantic identities and sanitized-history mapping | Rejected |

Recommendations: D7-06–09. Separate package, state-exchange, host-durability and
frontend rows. Preserve package/ABI/snapshot/replay/save identities and actual
named exchange pairs. Show full-state SRAM rollback, nonrewinding host
ownership, unresolved disk-work barriers and explicit discard at the relevant
step. Distinguish GNST/RASTATE/raw SAVE_RAM/GNSV and the two SRAM policies.

Adversarial counterexamples: Linux/Windows package success presented as a
Darwin commit guarantee; equal schema IDs presented as a universal migration
promise; semantic configuration inferred from filenames; or the pinned
autosave and state/undo routes combined into an untested race-safety claim.
Separate matrices and operation-specific claims prevent those inferences.

Primary sources: official CMake 3.20 package/import/export documentation and
the already pinned native/frontend contracts, with URLs and limits in context.
The SQLite corruption guidance was used only for the transferable lesson about
writer and transaction ownership; it supplies no Glueyneo durability proof or
dependency recommendation.

Confidence: high. Reopen only for an actual consumer/operation requirement
that contradicts the accepted boundaries, not a desire to fill empty matrix
cells with unsupported claims.

## Instrumented SDK experience and bounded audit repairs

Relevant roles: C/C++ linking and toolchain maintenance, memory/race testing,
installed consumer usability, schema/error stability, security/fail-closed
validation, CI cost and runtime dependency ownership.

| Option | Benefit | Cost or failure mode | Selection |
| --- | --- | --- | --- |
| Conditional installed target final-link usage | Consumers receive the runtime required by instrumented static objects | Must test C/C++ drivers, relocation and the real runtime closure | Selected |
| All sanitizer flags PRIVATE | Leaves exports simple | Repeats AUD-03 at the final executable link | Rejected for instrumented static installs |
| Global or PUBLIC compile instrumentation policy | Simple to apply everywhere | Leaks warnings/instrumentation/recovery choices into ordinary consumers | Rejected |
| Explicit dictionary-row checks before use | Stable named errors and direct fault-local reasoning | Every unsafe collection needs a focused vector | Selected |
| Broad AttributeError wrapper or schema library | Small superficial wrapper, or declarative validation | Hides programming faults, changes failure distinctions or adds needless dependency cost | Rejected |

Recommendations: D7-10–14. Carry only required sanitizer runtime link options
through the instrumented static target. Keep compile policy private and
ordinary NONE static/shared packages clean. Use separate existing ASan+UBSan
and TSan modes/prefixes and actual installed/relocated C and C++ link/run
evidence without manual repair flags. Preserve private ymfm C++ runtime linkage;
zlib belongs to the host importer rather than this exported core runtime closure.

The sanitizer specialist suggested starting with the existing Linux Clang CI
lane. The synthesis retains that lane and available local AppleClang as
qualification candidates, admitting only combinations whose actual installed
consumer passes. This neither inherits historical in-tree AppleClang tests as
package evidence nor requires a new hosted lane or Windows sanitizer support.
Probe acceptance alone is not runtime qualification. A static library is not
a promise of a fully static sanitized executable.

Fix row-type assumptions in identity source/Unity/artifact rows, importer
source rows and manifest source/dependency/file/fixture collections before
sorting, dereferencing or hashing. Existing guarded case/matrix paths remain.
Test null, arrays, strings, numeric and boolean values, mixed rows and valid
controls through the actual validator entrypoints, preserving stable reasons,
digest/order/duplicate checks and historical failures. Reconcile the blanket
no-sanitizer-export prose and its exact-text/test consumers.

Adversarial counterexamples: a trivial version-only consumer never pulls the
instrumented archive paths; a link test accidentally supplies manual flags;
runtime flags leak to NONE exports; C-only probes mask a C++ problem; and a
traceback is counted as the intended evidence rejection. Require loaded
runtime/chip exercises, missing-link-usage negative control and named error
assertions. No broad schema/parser rewrite is allocated.

Primary sources: CMake 3.20 transitive usage/link options and official Clang
ASan/UBSan/TSan guidance; official Python JSON types support the row-shape
distinction. These are interface facts, not fresh package results.

Confidence: high in the repair contract; medium in particular toolchain rows
until execution. Instrumented shared packages, runtime redistribution and a
sanitizer release-asset fleet remain outside this phase.

## Public delivery and release presentation

Relevant roles: native integrator, release/CI operations, source provenance,
privacy, licensing/supply chain, product/version clarity and independent review.

| Option | Benefit | Cost or failure mode | Selection |
| --- | --- | --- | --- |
| Existing curated source plus per-platform combined static/shared bundles | Reuses protected build/stage/recovery/download gates and one manifest identity | Must include new examples, notices and actual shipped-command closure | Selected |
| Separate linkage-specific assets | Smaller individual downloads | More naming, partial-draft recovery and mismatched variant sets without demonstrated need | Rejected pending measured distributor need |
| Source only | Simplest public artifact set | Loses existing ready-to-install consumer workflow and does not prove supported binaries | Rejected for DEL-06 |
| Push current private development history | Preserves local ancestry | Violates publication privacy/source-boundary policy | Prohibited; use the existing isolated sanitized-source route |

Recommendations: D7-15–20. Bind intended public source, exact public commit,
actual artifacts and downloaded consumers; retain Release Please version
authority and protected exact-head review/checks. Do not substitute mutable
STATE metadata or the old v0.2.1 receipt. Reconcile the entire current rights
inventory; the historical eleven missing entries are a starting finding,
not a lifetime quota or proof that exactly eleven files need changes now.

The source archive currently includes tests with only a narrow tools allowlist.
Prove offline builds and every package-advertised command's shipped dependency
closure. Include the small public closure or clearly exclude unshipped commands;
do not silently claim a full offline repository test checkout, and do not
expand packaging to all private/frontend development tooling. Verify new
examples in actual extracted/relocated static/shared bundles. Host-file support
remains its own narrower row on non-Darwin platforms.

Adversarial counterexamples: clean private-tree checks used for different
public bytes; regenerated source with a different identity; omitted ymfm/chip
notices; scanner-negative mistaken for legal rights; private refs pushed along
with a clean head; a complete draft with untested download bytes; and replacing
protected review with a second-account ceremony. Use existing explicit source
mapping, rights/content gates, complete staging, artifact digests, actual
downloaded consumers and PROJECT-D-50. No protection bypass, token workflow
change or public network write is authorized by discussion itself.

Primary sources: official GitHub draft release/source archive, protected branch
and secure Actions documentation; CMake 3.20 package/relocation guidance.
Configured token behavior and repository settings still need current workflow
evidence at delivery; documentation is not that evidence.

Confidence: high in retaining the release format, medium in new-source rights
and archive closure until checked. A real missing credential, legal right or
artifact prerequisite remains a narrow blocker; an unperformed live fork trial
retains its accepted deferred status and does not block a qualifying release.

## Agent discretion and stopping rule

Choose exact example names, small helper layout or audited copy, public guest
output mechanism, result format, conditional target representation and focused
case registrations during research/planning. Preserve explicit caller ownership,
C17 and the admitted private ymfm C++ exception. No new dependency is selected.

Use existing local/CI lanes and bounded processes; serialize rebuilds that share
outputs. Add recurring controls where they prevent a real fault and measure CI
cost before expanding it. Target zero mandatory human UAT. A reproducible
in-scope defect is repaired/tested/reviewed within the authorized development
step. Historical failures stay intact; unchanged campaigns and administrative
continuity edits do not reopen accepted machine claims.

The remaining uncertainties are implementation evidence needs rather than
unanswered user preferences. The fan-out stops after the three specialist
passes, parent synthesis and independent adversarial refinements because the
remaining work belongs to planning/execution. No perfect one-shot correctness
claim is made.

## Document verification notes

The first document check passed the twenty sequential decisions, six context
sections, all 71 named local reference files, completed-area checkpoint and
private-path/email/noreply-identity checks. The first installed-parser check
incorrectly expected `parseDecisions` to return a status envelope; this runtime
returns the decision array directly. That check failed in its verification
adapter, not in context parsing. The adapter was corrected and rerun without
changing decisions. An initial log-note patch matched no lines and made no
change; the corrected insertion preserved this note. No runtime test outcome
is inferred from document checks.

## Deferred Ideas

No new requirement was introduced. Broader hardware/game support, other host
durability protocols, shared-host integration, multi-writer/cloud saves,
migrations, combined threaded frontend autosave/state behavior, performance,
instrumented shared packages and new release infrastructure remain outside
Phase 07. AUD-01/04 and frozen AUD-05/06 dispositions retain their owners.
