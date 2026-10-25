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
