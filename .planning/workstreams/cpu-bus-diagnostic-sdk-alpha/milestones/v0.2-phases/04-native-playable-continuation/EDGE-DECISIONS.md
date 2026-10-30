# Phase 04 specless edge and prohibition decisions

Planning-time report; no execution proof. The upstream deterministic report had seven applicable unresolved items (three unclassified). No SPEC section exists. Preserve the three unclassified rows as flagged assumptions; explicit criteria below are derived from approved P04-C decisions rather than new product scope.

| Requirement | Category | Probe status → planning treatment | Exact criterion / task |
|---|---|---|---|
| STATE-01 | boundary | unresolved → resolved, explicit | Capacity−1/exact/+1; payload length−1/exact/+1; load/reset/raw/frame/normal STOP and unchanged query/rejection eligibility. 04-01-01; 04-04-02; 04-06-01. |
| STATE-01 | precision | unresolved → resolved, explicit | Exact existing integer guest/cycle/PCM behavior, nonzero clock/filter phases, CPU overshoot/frame carry, near-range relations and checked overflow. No approximate PCM tolerance or invented floating rounding. 04-04-01/02; 04-05-01; 04-06-01. |
| STATE-02 | unclassified | unresolved → FLAGGED unresolved classification | Independent source/media/transfer-buffer lifetimes, serial/interleaved/concurrent distinct-instance witnesses, destroyed exporter/new OS process. 04-05-02; 04-07-01. |
| STATE-03 | unclassified | unresolved → FLAGGED unresolved classification | Outer/nested/mismatch/OOM exact failure and subsequent independent continuation witness, same retained address/host-owner sentinel. 04-04; 04-06-01/02. |
| STATE-04 | idempotency | unresolved → resolved, explicit | Repeat identical restore reproduces identical future effects/time; repeated rejection preserves prior live continuation/identity. 04-05-02. |
| STATE-04 | concurrency | unresolved → resolved, explicit | Distinguishable independent instances with disjoint buffers/query/restore/execution match serial witnesses. One caller per instance; overlapping same-instance calls/callback capture confer no reentrancy. 04-04-02; 04-05-02; 04-08-01 TSan. |
| EVID-05 | unclassified | unresolved → FLAGGED unresolved classification | Every omitted meaningful state family trips intended future-observation assertion; nested cases reach their actual validator, zero counts/crashes/timeouts are failures. 04-05-01; 04-06-01. |

All seven surfaced items equal four explicit must-have/acceptance criteria groups plus three flagged assumptions, carried in plan assumptions; none is dismissed. Unclassified stays unresolved even though substantive acceptance tests are planned.

## Prohibition recall

Stage1 candidates: publish private commercial state as a fixture; equate digest with rights/authenticity; infer silicon accuracy; hidden core disk/device output; silently weaken failed continuation; serialize host addresses; rewind host ownership; broaden game support; publish untested exchange matrix; substitute silent PCM/round-trip hashes for future behavior.

Stage2: ordinary parser/ownership/correctness claims are already locked decisions and engineering checks, not new value prohibitions. Generic memory-safety/security controls refer to each plan threat model instead of duplicating OWASP canon. Keep one project-specific privacy/rights prohibition: commercial media, game-derived snapshots and private captures must not become public continuation fixtures/evidence. This is descriptor-less, flagged-unverified and judgment-tier under installed fallback, not a fabricated mechanical pass. It is projected through installed probe-core projectProhibitions into 04-08 must_haves.prohibitions. Its unresolved disposition does not create mandatory ceremonial human UAT or authorize publication.

## Execution measurements and reopening

Exact encoded maximum, staging peak, bounded decode work and feedback latency remain execution measurements in 04-04/06/08. Existing source-derived mutable-array subtotal is only a lower bound. If private input is unavailable, record a narrow blocked local evidence item and continue independent public work. Unsupported sanitizer/toolchain outcomes and failed assertions remain explicit. Complete nontrivial chip restoration, capture at ordinary raw boundaries and retained-address commit may not be weakened.

