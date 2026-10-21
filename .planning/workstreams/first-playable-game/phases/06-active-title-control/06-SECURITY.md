---
phase: "06"
status: in_progress
threats_open: 2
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
| T-06-11 | Information Disclosure | adapter diagnostics/frontend reports | high | open | Fixed numeric opt-in records and ignored captures implemented; final public projection/privacy review and current integration checks pending. |
| T-06-12 | Tampering | actual frontend observation binding | high | open | Parser/collector and original guest chain implemented and independently reviewed. Actual foreground loss and config serialization remain open execution findings; no ten-case frozen frontend acceptance exists. No gameplay acceptance inferred. |
| T-06-13 | Denial of Service | frontend lifecycle/logs | medium | open | Owned process cleanup, invocation timeout, record/byte caps and repeated-begin/exhaustion rejection implemented; focused source review is clean, but complete final private integration remains pending. |
| T-06-SC | Tampering | dependency surface | high | accepted | No dependency install, copied runtime or pin change in this phase. Existing licensed pins and provenance retained. Diagnostics use the existing libretro log/input callbacks and remain opt-in. |

`threats_open` counts the two currently open high-severity rows under the
configured high threshold. Medium T-06-13 remains visibly open as well. The
validator checks consistency; a passing consistency check is not closure.

Adapter record allowance is per content/reset epoch. The host collector caps
the entire owned invocation and rejects a second begin record; reset/reload
cannot replenish the host allowance. Private failed runs remain preserved.

Evidence: [06-01-SUMMARY.md](06-01-SUMMARY.md),
[06-02-SUMMARY.md](06-02-SUMMARY.md),
[06-03-SUMMARY.md](06-03-SUMMARY.md), and the corresponding committed repair
reviews. Plan 04 final source-bound verification will update its pending rows.

Current incomplete execution route: [06-04-CHECKPOINT.md](06-04-CHECKPOINT.md).
The consistency validator passes while reporting the two blocking open rows;
it does not satisfy the require-closed gate.
