reviewed_commit: 69755898ecd5557a3cc7bc712c6fca02e4a5ee4e
verdict: SECURED
threats_open: 0

# Phase 07-08 source-bound delivery security review

This recovery review was performed after PRs #15 and #16 merged. It covers the
final release-source tree and the delivery controls; it does not claim successful
publication while the release workflow is still running.

PR #15 candidate `2174d48042a9484de7f10e5d24b353ab12871b17` and squash merge
`691b3cada9041e6e24006a4089916717c995a1df` have identical tree
`9b1150bb83ed688a43b4fa33adb5575745cd1e77`. PR #16 head
`69755898ecd5557a3cc7bc712c6fca02e4a5ee4e` and merge `f3806e7b907908fcaf82382a959c72030d110ffc`
have identical tree `bfa825653a8356cbc62628d5b7a1ac67c053a952`; its delta changes
the Release Please version manifest and changelog only.

| Threat | Result | Evidence |
|---|---|---|
| T-07-23 — public source/history | Closed for observed source and refs | The isolated sanitized-source route was used; current source, supplied logs, and archives are scanned by the release workflow. Anonymous `git ls-remote --refs` observed 23 public refs (3 heads, 3 tags, 17 pull refs); the sorted output SHA-256 is `3f379a638794050ff5954af141b59d3c08d06149c0edce1162fb928c987247a9`. Main and `v0.2.2` resolve to `f3806e7b`. A comparison across current local branch history and enumerated public-ref history found the local worktree head absent; 1,688 of 2,693 local-reachable commits were absent from all public-ref histories, while the 1,005 shared commits were already-public ancestry. The isolated public checkout remained clean. This is bounded observed ref/history evidence, not a cryptographic attestation. |
| T-07-24 — authority and review | Closed under PROJECT-D-50 | The user-approved contract accepts independent exact-SHA GSD review with protected current-head checks and does not require a GitHub approving review. Release jobs use repository-scoped App tokens; consumer jobs are read-only and receive no publishing secret. Current review evidence is explicitly content-only and unauthenticated, consistent with that contract. |
| T-07-25 — downloaded bytes | Closed by controls; publication pending | The release route validates complete asset inventory and digests, rebuilds downloaded source offline, and executes static/shared consumers on named platform jobs before and after publication. The running workflow must still complete successfully for delivery acceptance. |
| T-07-26 — receipt producer evidence | Closed by controls; receipt pending | The verifier binds staged and published platform records to workflow artifacts, live GitHub identities, manifests, and anonymous downloaded bytes, with exact row membership and positive denominators. The actual receipt remains to be created and verified from producer output. |
| T-07-SC — dependency provenance | Closed by controls; publication scan pending | The release archive uses an explicit source closure. Rights checks require exact candidate coverage, immutable revisions, digests, and retained notices; the release path adds no package-manager installation. |

## Disposition and limits

The earlier concern about approval enforcement is withdrawn: PROJECT-D-50 makes
the zero-approving-review configuration intentional. The reported ref comparison
is an observed, bounded corroboration; it does not claim cryptographic proof or
an installation-wide grant. The first live fork remains deferred and unverified.
No tests were run for this audit. This report does not establish successful
publication, completion of the current release jobs, or Phase 07 completion.

_Reviewer: gsd-security-auditor (independent recovery review, 2026-10-29)_
