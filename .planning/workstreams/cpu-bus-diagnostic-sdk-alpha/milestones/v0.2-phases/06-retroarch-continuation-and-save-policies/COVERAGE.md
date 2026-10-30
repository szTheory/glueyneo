# API Coverage — pinned libretro consumer surface

The deterministic detector returned detected:true (SDK wiring signal). This phase uses the pinned libretro C interface and actual RetroArch as a consumer. INTEGRATE includes preserved existing callbacks, not a claim of new features outside Phase06.

| capability | decision | reason |
|---|---|---|
| retro_api_version; retro_get_system_info | INTEGRATE | Preserve existing identity/timing path; actual frontend pin/core/config bound in 06-03. |
| retro_get_system_av_info; retro_get_region | INTEGRATE | Preserve existing identity/timing path; actual frontend pin/core/config bound in 06-03. |
| retro_set_environment; retro_set_video_refresh | INTEGRATE | Preserve callbacks and prove transparent raw output/input ordering in 06-03. |
| retro_set_audio_sample; retro_set_audio_sample_batch | INTEGRATE | Preserve callbacks and prove transparent raw output/input ordering in 06-03. |
| retro_set_input_poll; retro_set_input_state | INTEGRATE | Preserve callbacks and prove transparent raw output/input ordering in 06-03. |
| retro_init; retro_deinit; retro_load_game; retro_unload_game | INTEGRATE | Existing MVS lifecycle exercised with state/SRAM retention in 06-01/02/04. |
| retro_reset; retro_run | INTEGRATE | Existing MVS lifecycle exercised with state/SRAM retention in 06-01/02/04. |
| retro_serialize_size; retro_serialize; retro_unserialize | INTEGRATE | Direct native GNST, exact loaded-content capacity and native staged restore in 06-01–03. |
| retro_get_memory_data; retro_get_memory_size for RETRO_MEMORY_SAVE_RAM | INTEGRATE | Private retained 64KiB MVS backing, external writes, policy/restart in 06-01/02/04. |
| Other memory IDs, memory cards and unsupported media profiles | OPT-OUT | D6-01/D6-05 and approved phase exclusions require honest NULL/0 or false/zero; no new medium/profile. |
| retro_set_controller_port_device | INTEGRATE | Preserve current supported controller behavior and observed input alignment. |
| retro_load_game_special | OPT-OUT | Existing special-load unsupported path stays unchanged; no new board/content profiles allocated. |
| retro_cheat_reset; retro_cheat_set | OPT-OUT | Existing no-op cheat surface remains; no cheat feature allocated by FRONT-01–03. |
| Rewind, run-ahead, netplay and frontend network-control protocols | OPT-OUT | Explicit milestone/phase exclusions; this phase qualifies state/load/undo via existing local UI only. |
| Actual frontend save/load/undo-load and state-file undo-save distinction | INTEGRATE | 06-03/04 causal state and two-policy evidence; undo-save is file-history semantics, not a substitute for undo-load. |
| Actual frontend startup/exit raw SRAM and periodic autosave/restart | INTEGRATE | 06-04 proves guest consumption and pre-exit periodic write separately. |
| Threaded autosave concurrent with restore/undo or arbitrary external writes | OPT-OUT | D6-09 source-reviewed operation limit for this pin; no shared restore lock proven and separate passes cannot qualify the combination. |

No alternate frontend, public mutable native ABI, serializer, framework or dependency is added. Source audit is in 06-05-PLAN.md; every opt-out derives from existing locked scope, not a new deferral.
