# Phase 04 source coverage and planning decisions

No external API integration: this phase adds the owned native SDK snapshot contract and private codecs over already admitted, pinned chip implementations; it integrates no new external API/service capability.

Status: planning only. Eight plans, seventeen tasks, seven waves. No runtime, sanitizer, exchange or private-scene pass is claimed.

## Dependency and ownership graph

| Wave | Plan | Needs | Creates / user capability |
|---|---|---|---|
| 1 | 04-01 | Existing diagnostic runtime | Real public diagnostic snapshot/continue tracer; canonical bytes, SHA-256 identity, production CPU seam, contract/inventory |
| 2 | 04-02 | 04-01 format/CPU principles | Exact safe Z80 microstate continuation and allocation cleanup |
| 2 | 04-03 | 04-01 format/CPU principles | Exact safe YM traversal and wrapper continuation; C++ allocation cleanup |
| 3 | 04-04 | Both chip seams and diagnostic tracer | Complete public-fixture/MVS native capture/transaction with stable backup-RAM backing |
| 4 | 04-05 | Complete machine transaction | Public observation-sensitive witness, omission controls, repeated/concurrent independent instances |
| 5 | 04-06 | Public witness | Nested hostile-state corpus, all-path OOM and bounded minimization |
| 6 | 04-07 | Complete parser and evidence | Destroyed-exporter fresh-process continuation, real SDK Debug↔Release exchange |
| 7 | 04-08 | Public evidence/process routes | Existing CI integration, sanitizers, separate selected local MVS extension and measured claim closure |

Each task needs the previous task in its plan; no checkpoints. Plans 04-02 and 04-03 have disjoint modified files, including distinct chip inventory documents. Other shared CMake/runtime/test/doc ownership is serialized by depends_on. Phase05/06/07 deferred work is excluded.

## Multi-source coverage audit

| Source | ID | Item | Plan/task | Status |
|---|---|---|---|---|
| GOAL | Phase04 | Safely resume the complete bounded playable machine in independent instances/processes | 04-01 tracer; 04-04; 04-05; 04-07; 04-08 | COVERED |
| REQ | STATE-01 | Same future guest/video/PCM/time after exact completed-call capture | 04-01/02/03/04/05/07/08 | COVERED |
| REQ | STATE-02 | Independent owners, fresh processes, repeated/interleaved/concurrent instances | 04-04/05/07/08 | COVERED |
| REQ | STATE-03 | Bounded actionable atomic rejection, including nested semantics and OOM | 04-01/02/03/04/06/08 | COVERED |
| REQ | STATE-04 | Independent compatibility identities and precommit gates | 04-01/04/05/06/07/08 | COVERED |
| REQ | EVID-05 | Observable omission controls and actual nested coverage | All plans, especially 04-05/06 | COVERED |
| CONTEXT | P04-C-01 | Healthy load/reset/raw/frame/STOP capture, exact carry/microstate | 04-01-01; 04-04-01/02; 04-05-01 | COVERED |
| CONTEXT | P04-C-02 | Explicit fault/active/callback capture rejection with no execution | 04-01-01; 04-04-02 | COVERED |
| CONTEXT | P04-C-03 | Fresh matching instance and safe faulted-target replacement or untouched rejection | 04-04-01/02; 04-06-02 | COVERED |
| CONTEXT | P04-C-04 | Every field classified; rebuild bindings, preserve future effects | 04-01-03; 04-02/03; 04-04-01/02 | COVERED |
| CONTEXT | P04-C-05 | Caller contiguous buffers, compact additive C API, no hidden I/O | 04-01-01/02; 04-07-01 host-only files | COVERED |
| CONTEXT | P04-C-06 | Stable content maximum, exact initialized payload, no partial failure | 04-01-01/02; 04-04-02 | COVERED |
| CONTEXT | P04-C-07 | Exact restore length, alias/null/zero/oversize contract | 04-01-01/02; 04-04-02; 04-06-01 | COVERED |
| CONTEXT | P04-C-08 | Small compatibility metadata and authoritative restore parser | 04-01-01/02; 04-04-02 | COVERED |
| CONTEXT | P04-C-09 | Canonical fixed-width BE bytes, private ancestry, no struct dumps | 04-01-01/03; 04-02-01; 04-03-01; 04-04-01 | COVERED |
| CONTEXT | P04-C-10 | Separate format/replay/save/ABI identities; no invented save format | 04-01-01/02; 04-04-02; 04-07-02 | COVERED |
| CONTEXT | P04-C-11 | Cached canonical normalized role/length/presence/extent SHA-256 and KAT | 04-01-01/02; 04-04-02 | COVERED |
| CONTEXT | P04-C-12 | Provenance separate from semantic gate; required schemas fail closed | 04-01-01/02; 04-04-02; 04-06-01; 04-07-02 | COVERED |
| CONTEXT | P04-C-13 | Same-build new process then named actual bidirectional Debug/Release | 04-07-01/02 | COVERED |
| CONTEXT | P04-C-14 | Stable reasons/detail offsets/static text and deterministic precedence | 04-01-01/02; 04-04-02; 04-06-01 | COVERED |
| CONTEXT | P04-C-15 | Checked exact outer/nested structure, semantics and trusted resource limits | 04-01-01; 04-02/03; 04-04; 04-06 | COVERED |
| CONTEXT | P04-C-16 | Pinned Z80 admissibility and checked YM exhaustion/enum/timing semantics | 04-02-01/02; 04-03-01/02; 04-06-01 | COVERED |
| CONTEXT | P04-C-17 | Complete private staging, no-fail commit, stable backing and host ownership | 04-01-01; 04-04-01/02; 04-06-02 | COVERED |
| CONTEXT | P04-C-18 | Actual C calloc / C++ new/vector partial-construction OOM | 04-02-02; 04-03-02; 04-06-02 | COVERED |
| CONTEXT | P04-C-19 | Earliest useful witness, meaningful phases/omissions/processes/isolation | 04-01 tracer; 04-04/05/07/08 | COVERED |
| CONTEXT | P04-C-20 | Bounded mutations/minimization, independent rejection witness, local privacy | 04-05/06/08 | COVERED |
| RESEARCH | A1 | BE recommendation and explicit field/component layout | 04-01-01/03; 04-03-01 | COVERED |
| RESEARCH | A2 | Small owned C SHA-256; provenance/license/KAT/update owner | 04-01-01/02 | COVERED |
| RESEARCH | A3 | Private production CPU seam and no-fail staged graph rebind | 04-01-01; 04-04-01; 04-06-02 | COVERED |
| RESEARCH | A4 | 219136-byte mutable-array lower bound is not a measured cap | 04-04-02; 04-06-02; 04-08-02 execution measurements | COVERED |
| RESEARCH | A5 | Existing owned-release is insufficient; no sdk-release preset exists | 04-07-02 creates full SDK Release | COVERED |
| RESEARCH | Nested safety | Z80 decoder holes/relations; YM checked canonical traversal, wrapper state | 04-02/03/06 | COVERED |
| RESEARCH | Diagnostics/caches | Trace overflow/public-observation effects; state versus reconstructible cache | 04-01-03; 04-02/03 inventories; 04-04-01/02 | COVERED |
| RESEARCH | Ownership pitfall | Whole-image replacement frees backup RAM; allocator hooks miss nested paths | 04-04-01; 04-02-02; 04-03-02; 04-06-02 | COVERED |
| RESEARCH | Evidence architecture | Rights-audited public guest/oracle, raw pixels/exact PCM/time, fresh-process pair | 04-05/07/08 | COVERED |
| RESEARCH | Security | Hostile native bytes; exact parsing, resources, C++ boundary, safe diagnostics | Each threat_model; 04-06; 04-08-01 sanitizers | COVERED |
| RESEARCH | Responsibility map | Core owns state/identity/parser; host owns transfer files/device/persistence I/O | 04-01/04 core; 04-07/08 host harness only | COVERED |

## Design rationale and adversarial review

The small API follows existing caller-owned sized C contracts. A fixed-section BE encoding keeps host layout out and allows nested traversal exactness; stronger alternative general schema/compression/migration frameworks add unneeded dependency and compatibility surface. Owned RFC-derived SHA-256 avoids another runtime dependency; a copied primitive is allowed only with immutable provenance/notices and KAT. Staged replacement is chosen over mutate-and-rollback because rejection must preserve future behavior and addresses. The strongest risk is that chip apply/rebind or cache construction still allocates/calls live bindings; fault injection and no-fail-commit assertions explicitly challenge it.

First implementation uses existing instance.c ownership locality for codec/hash helpers rather than introducing a framework or exposing gn_image. A future extraction can be a private refactor. Private Z80/YM state seams are preparatory expansion capabilities exercised end-to-end at their real chip bus/PCM output; the first public tracer already uses production parsing/identity/staging. No private chip seam alone seals whole-machine acceptance.

Initial unpublished API/identity/layout choices are costly coordinated contracts, within approved discretion, and are not public publication or a new unanswered irreversible choice. Exact schema fields/offsets and limits become documented implementation artifacts; named exchange support depends on actual measurements. Reopen the narrow context trigger if full safe restoration or retained-memory commit cannot be achieved.

## Capability contributions in supplied order

1. API coverage: no new external integration, reasoned declaration above; parent runs detector over completed scope.
2. Assumption-delta scan returned detected:false on Phase04 scope; no new identity question is required. Native semantic IDs remain independent per locked decisions.
3. Schema gate: no ORM/database schema paths or database installation; binary state format is not an ORM push trigger.
4. Security: ASVS level1/high blocking; T-04-01 through T-04-19 unique, T-04-SC reserved/repeated. Each high threat has explicit mitigation/tasks. No package-manager install planned.

## Exclusions

Only approved deferred ideas are excluded: Phase05 save ACK/epoch/disk writer; Phase06 actual RetroArch serialization/container/SRAM policies; Phase07 examples/packages/releases and AUD-02/03; generalized migration, compression/frameworks and broader platforms/profiles. This is not a phase split or scope reduction.

