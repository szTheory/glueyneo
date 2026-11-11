# Background qualification: host display synchronization decision

Status: owner approved the test-only exception at 2026-11-11T02:37:18.186113Z.
The user explicitly selected “Allow test-only VSync exception (Recommended)”.
This approves only the concrete conditional implementation below. Player defaults
remain VSync on; all original guest/input/image/audio/120-second criteria and
fresh source-bound validation remain required. No requirement is admitted by
the approval or prototype, and no further per-field approval is needed within
this policy. Production implementation is complete and passes regression/independent review;
fresh production acquisition is now required.

The proposed exception is exactly `video_vsync = "false"` for private
process-local automated qualification. Ordinary player/default frontend configs
keep `true`. The optimized core, all guest clocks/frames, input masks, capture
intervals/native RGB/semantics, four audio/control/PCM routes, source/media/core/
configuration/nonce binding, resource limits and 120-second boot deadline remain
mandatory. This proposal does not pass any requirement or admit a prototype.

## Evidence and limits

At source 6f7142e6 the optimized full background campaign passed all four audio
routes and native PCM. Its first visual timed out after 4492 callbacks with five
captures, no core fault and empty cleanup. Active BSV registration was at
18.335 seconds; the first capture arrived at118.242 seconds. Later capture gaps
were below0.6 seconds, so capture setup was not the dominant cost.

A separate instrumented run changed only the private VSync value. It completed
in79.085 seconds, retained six valid captures, and all six matched bounded cold
native RGB replay (34.858 seconds). Canonical config comparison verifies exactly
one setting delta, the core/source identities match, and active BSV bytes are
identical. The current historical-config validator still rejects this delta.
Host workload was not controlled between runs; this supports a viable candidate
profile, not a claim that VSync is the sole cause of the earlier timeout.

- Original attempt: `build/phase08-06/full-campaign-59f1655118484bcf9c435e1445d2c251/`
- Incomplete receipt: `local/qualification/phase08-zip-f66d6e6339ca4eed9510e76cdedea631.json`
- Prototype, native comparison and exact-delta evaluation: `local/qualification/phase06/run-30932c5fcf81481abd7143d90ec24ae8/`

Pinned [RetroArch graphics initialization source](https://raw.githubusercontent.com/libretro/RetroArch/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/gfx/video_driver.c)
passes the configured VSync value into host video initialization. Its
[runloop source](https://raw.githubusercontent.com/libretro/RetroArch/69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576/runloop.c)
also uses it in host throttling. The owned core's explicit per-callback guest
clock contract does not read this host setting. Inference: the candidate can
preserve guest-frame semantics while changing host presentation cadence, but
that still changes a frozen frontend config value. It can affect presentation
smoothness/tearing and host delivery; no real-time presentation or physical
listening claim is added. Fresh complete audio and visual checks are required.

Independent review identified a material frozen-config exception; the owner
explicitly approved it as recorded above. The implemented strict reconstruction
and unchanged default behavior passed independent review. A prototype success
still cannot substitute for fresh complete acquisition.

## Concrete implementation if approved

1. Private process-local configs write VSync false; ordinary defaults stay true.
2. Config validation requires this exact private value. Historical comparison
   permits only this named host-pacing delta, reconstructs the frozen true value
   for comparison, and separately binds the full actual current config identity.
   Missing/duplicate/altered fields and every unrelated delta remain rejected.
3. Add meaningful positive/negative/default-preservation regressions, review the
   patch, freeze source, and acquire every required cold visual/audio/control
   case afresh. No old-profile receipt mixing or hash relabeling.
4. Strict current-source native/PCM/scene/recovery/sentinel/RSS validation and
   installed phase gates still decide acceptance. Foreground remains default
   off; only a separately explained genuine visibility check can opt in.

Owner decision: approve this test-only exception subject to the unchanged
checks above. The earlier alternative was to keep VSync true and qualification
incomplete until a background run fit the existing cap.
Do not compensate with foreground, higher priority, longer deadlines or a
machine restart. Independent read-only Phase09 preparation can continue, but
its actual fresh receipts wait for the shared helper source to settle.
