# First Playable Game archive

Archived on 2026-10-24 by the installed `workstream.complete` operation.
All four phases and 77 plans are complete; all 20 requirements are accepted.
The final phase is Phase07, Plans07-01 through07-07, accepted by its
[goal verification](phases/07-sound-and-scenario-qualification/07-VERIFICATION.md)
and [UAT](phases/07-sound-and-scenario-qualification/07-UAT.md).

The 405 local files present at archive time were preserved byte for byte.
Only previously tracked workstream files are added to Git; existing ignored
runtime files and untracked Phase06 handoffs remain local and untracked.
The preserved STATE and ROADMAP describe the checkpoint before this archive;
this record supersedes their pending archive command. Historical absolute
repository-relative paths retain their original meaning in Git history.

This operation does not perform a milestone audit, publish a release, start
snapshots/durable saves, or complete the separate CPU/bus diagnostic SDK alpha.
The remaining active workstream is `cpu-bus-diagnostic-sdk-alpha`, Phase03.
Next workflow command, when continuing that work:
`$gsd-resume-work --ws cpu-bus-diagnostic-sdk-alpha`.

The shift-left policy remains in `.planning/METHODOLOGY.md` and PROJECT-D-45.
Closed UAT is durable for its covered implementation, environment and criteria;
archiving alone does not reopen verification or require another listening run.

## Archive checks

All 405 original local files match their pre-archive SHA-256 manifest; all 20
relocated links in current documents resolve. The review-provenance selection
passes 17/17 tests, including original-anchor preservation across the archive;
the historical G3 selection passes 9/9. The new exact-blob archive disposition
test passes, including rejection of changed bytes and unrelated locations.
An initial Git rename heuristic confused identical review rounds; the focused
suite caught two failures, and exact historical-path lookup repaired them.

The unqualified full local publication-history scan fails its existing 512 MiB
bound: the pre-archive branch already contains 721,347,330 reachable blob bytes.
The publication suite also retained a stale 47-item inventory assertion; the
current inventory contains 61 audited entries, so that assertion was updated
to the actual existing denominator. No history was deleted and no scanner
limit was relaxed. This is a retained
publication-tooling limitation, not a new runtime or gameplay acceptance gap.
Two exploratory verifier-suite runs were interrupted while reconciling the
archive paths and rights inventory; they are not passing test evidence.

Current evidence lookups use this archive. Historical review ancestry and
content dispositions remain tied to original paths, exact immutable blobs and
rule sets. Local runtime files remain ignored after the move. The rights
inventory records the deliberate test/oracle documentation updates at their
committed source identity.

Final affected verification: review/rights provenance 27/27 passed, historical
G3 9/9 passed, and the remaining publication controls 19/19 passed with the
separate full-history resource error retained above. The documentation gate
passes against the archive and refreshed rights inventory. These checks
validate the archive/tooling transition; they do not assert a fresh gameplay
or runtime qualification campaign.
