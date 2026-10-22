---
phase: "06"
status: in_progress
threats_open: 1
review_scope: active-title-control
---

# Phase 06 security register

Execution register, not phase admission. Current public tests and private local
outcomes are separate. Plans 01–03 have committed evidence; Plan 04 review and
actual frontend integration remain incomplete at the execution checkpoint. No new dependency is admitted.

| Threat ID | Category | Component | Severity | Status | Evidence and disposition |
|---|---|---|---|---|---|
| T-06-01 | Tampering | P1 input decode | medium | closed | Plan 01 original guest and exact lane/mirror/width tests validate masks before mutation; invalid masks preserve prior state. |
| T-06-02 | Information Disclosure | instance input state | medium | closed | Plan 01 hold/release/reset/load/unload and independent-instance regressions; no global guest input state. |
| T-06-03 | Tampering | callback evidence | medium | closed | Plans 01/03 execute original input-reading guests and compare native/callback pixels, including both directions and composition. Callback counts alone are insufficient. |
| T-06-04 | Tampering | schedule parsing | high | closed | Plan 02 checked decimal/mask/order/event bounds and malformed/overflow regressions in mvs_import_contract. |
| T-06-05 | Denial of Service | native execution/captures | high | closed | Plan 02 bounded active execution, captures, report bytes and host timeout; partial/fault/error progress retained. Accepted native scene uses the explicitly calibrated local horizon. |
| T-06-06 | Information Disclosure | private output projection | high | closed | Plan 02 strict public token projection and private path/identity mutations; raw reports and captures stay ignored. |
| T-06-07 | Tampering | native causal verdict | medium | closed | Plan 02 frozen current source/media/configuration and fresh pairs; actor/trajectory/release/combined/coherent-scroll controls. Plan 03 reran current native acceptance after timing repair. |
| T-06-08 | Tampering | renderer arithmetic | high | closed | Plan 03 original scenery/player/projectile/fixed overlay/transparent-hole assertions, native/callback equality, clipping/wrap/zoom and output boundaries. Final affected ASan/UBSan board/callback checks passed. |
| T-06-09 | Denial of Service | conditional event buffer | high | closed | No event buffer was introduced: original composition and private scene evidence did not establish a required temporal-renderer defect. Existing traversal/output limits remain covered. |
| T-06-10 | Tampering | frame clocks and AV transitions | medium | closed | Plan 03 repeated-frame independent budget assertions, actual executed-prefix errors, carry/reset/isolation, crossed raster events and content/AV transitions. Independent repair review found no remaining actionable defect. |
| T-06-11 | Information Disclosure | adapter diagnostics/frontend reports | high | closed | Current full public checks74/74, the CLI non-pass regression, strict public projection/private payload mutations and independent current source review cover finite diagnostic projection and ignored captures. No private media/capture identities enter this register. |
| T-06-12 | Tampering | actual frontend observation binding | high | open | The current frontend contract is frozen after a ten-role/sixty-capture calibration passed. A fresh ten-role/sixty-capture acceptance passed seven predicates but failed combined movement and aggregate; the projectile track passed while only one of two required actor-translation observations qualified. Captures and callback evidence remain bound and locally replayable, but this repeated causal ambiguity leaves frontend acceptance unestablished. Preserve both failed attempts and use focused capture-binding/actor-correspondence debugging; do not adjust thresholds or promote calibration to acceptance. |
| T-06-13 | Denial of Service | frontend lifecycle/logs | medium | closed | Owned process cleanup, timeout, record/protocol bounds and active stderr16MiB write cap are covered by original and noisy-child regressions. Mirrored stdout goes to DEVNULL; retention streams capped prefixes. Exact/+1, early exit, inherited writer and coincident-fault tests pass; independent repair re-review has no open finding. Current actual calibration also completed within bounds. |
| T-06-SC | Tampering | dependency surface | high | accepted | No dependency install, copied runtime or pin change in this phase. Existing licensed pins and provenance retained. Diagnostics use the existing libretro log/input callbacks and remain opt-in. |

`threats_open` counts the one open high-severity row under the configured
high threshold. The validator checks consistency; a passing consistency check
does not close the remaining actual frontend acceptance requirement.

Adapter record allowance is per content/reset epoch. The host collector caps
the entire owned invocation and rejects a second begin record; reset/reload
cannot replenish the host allowance. Private failed runs remain preserved.

Evidence: [06-01-SUMMARY.md](06-01-SUMMARY.md),
[06-02-SUMMARY.md](06-02-SUMMARY.md),
[06-03-SUMMARY.md](06-03-SUMMARY.md), and the corresponding committed repair
reviews. Plan 04 final source-bound verification will update its pending rows.

Current incomplete execution route: [06-04-CHECKPOINT.md](06-04-CHECKPOINT.md).
The consistency validator reports the remaining blocking open row;
the require-closed gate remains a non-pass. Current independent source review
and fixed findings are in [06-REVIEW.md](06-REVIEW.md) and
[06-REVIEW-DISPOSITION.md](06-REVIEW-DISPOSITION.md).
