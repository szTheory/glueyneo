# Phase 07 — External Integration Coverage

Planning matrix only; no row asserts execution or acceptance. The external integration is the pinned libretro C ABI in third_party/libretro/libretro.h, sourced at the revision in third_party/libretro/NOTICE.md. Native audio is an owned public C API, not an external service. Actual pinned RetroArch observation is separate from callback acceptance.

| capability | decision | reason |
|---|---|---|
| Interleaved S16 stereo, frame units, 48 kHz AV metadata | INTEGRATE | 07-02-01/02: libretro_audio_contract and native parity; D7-02 shared PCM contract and actual elapsed-clock counts. |
| retro_set_audio_sample_batch and returned consumed-frame count | INTEGRATE | 07-02-01/02: full/short/zero callback cases; D7-05 bounded delivery without unbounded retries or extra execution. |
| retro_set_audio_sample fallback and absent consumers | INTEGRATE | 07-02-02: retain supported fallback and test discard; frontend owns device pacing. |
| retro_run, video refresh and input poll/state | INTEGRATE | 07-02: retain/extend existing libretro_callback/public_guest integration with same-boundary sound parity; GNFX remains silent. |
| retro_get_system_av_info timing and sample rate | INTEGRATE | 07-02-01/02: callback/AV assertions report the shared format without a constant 800-frame assumption. |
| retro_load_game, reset, unload and deinit lifecycle | INTEGRATE | 07-02-02 and native 07-01/03: retain/extend existing lifecycle coverage, prevent stale PCM; no reentrancy claim. |
| Environment, pixel format, controllers and content metadata | INTEGRATE | 07-02/06 retain the existing bounded integration and libretro_callback/public_guest regressions; no unrelated environment-command expansion. |
| Serialization/snapshots and replay compatibility API | OPT-OUT | No new integration: explicitly outside native-instance/continuation claims per API-06 and D7-13. |
| Optional frontend extensions | OPT-OUT | Cheats, disks, netplay, achievements, hardware rendering, VFS and other optional environment commands are outside phase requirements; preserve existing behavior and core host independence. |
| Libretro concurrent/shared-instance frontend execution | OPT-OUT | D7-13 excludes libretro reentrancy; 07-03 qualifies separate native instances only. |
| RetroArch application, recorder and active audio route observation | INTEGRATE | 07-05: actual frontend acquisition plus synthetic runner/smoke/replay checks; inspect runtime availability and distinguish recording from playback. |
| Heard/recognizable selected-scene music and effects acceptance | INTEGRATE | 07-04/05 and 07-07: retain SND-04, attempt machine evidence first, and leave any unheard residual unknown/human-needed. |
| New native device API or device-rate/pacing control | OPT-OUT | D7-03/05 assign devices and pacing to the frontend; native emulated time stays deterministic. |

All integration rows require passing evidence during execution; opt-outs do not disable existing accepted behavior. Original fixtures alone run in public CI. Selected-game PCM/features/media identities/captures and reports remain ignored/local. 07-06 clean-source checks retain integration regressions, and 07-07 reconciles final claims without closing requirements during planning.
