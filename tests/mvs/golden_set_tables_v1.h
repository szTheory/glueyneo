/* Verbatim legacy compatibility tables captured from src/host/mvs_archive.c
 * at the pre-refactor revision (main 041d27c3). These initializers are the
 * byte-content oracle for plan 23-01; do not edit them. Plan 23-02 replaces the
 * compiled-in arrays with the generated catalog, and this golden copy stays as
 * the proof that the generated rows are identical. */

static const source_member golden_selected_lresort_sources[] = {
    {"024-p1.p1", 0x080000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0x89c4ab97u, "3a1817c427185ea1b44fe52f009c00b0a9007c85"},
    {"024-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0x5cef5cc6u, "9ec305007bdb356e9f8f279beae5e2bcb3f2cf7b"},
    {"024-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0xcec19742u, "ab6c6ba7737e68d2420a0617719c6d4c89039c45"},
    {"024-v1.v1", 0x100000u, 5u, 0x000000u, TRANSFORM_COPY, 0xefdfa063u, "e4609ecbcc1c820758f229da5145f51285b50555"},
    {"024-v2.v2", 0x100000u, 5u, 0x100000u, TRANSFORM_COPY, 0x3c7997c0u, "8cb7e8e69892b19d318978370dbc510d51b06a69"},
    {"024-c1.c1", 0x100000u, 6u, 0x000000u, TRANSFORM_EVEN, 0x3617c2dcu, "8de2643a618272f8aa1c705363edb007f4a5f5b7"},
    {"024-c2.c2", 0x100000u, 6u, 0x000000u, TRANSFORM_ODD, 0x3f0a7fd8u, "d0c9c7a9dde9ce175fb243d33ec11fa719d0158c"},
    {"024-c3.c3", 0x080000u, 6u, 0x200000u, TRANSFORM_EVEN, 0xe9f745f8u, "bbe6141da28b0db7bf5cf321d69b7e613e2414d7"},
    {"024-c4.c4", 0x080000u, 6u, 0x200000u, TRANSFORM_ODD, 0x7382fefbu, "e916dec5bb5462eb9ae9711f08c7388937abb980"},
};

static const source_member golden_selected_bios = {
    "sp-s2.sp1", 0x20000u, 1u, 0u, TRANSFORM_WORD_SWAP,
    0x9036d879u, "4f5ed7105b7128794654ce82b51723e16e389543"
};

static const source_member golden_selected_audio_bios = {
    "sm1.sm1", 0x20000u, 7u, 0u, TRANSFORM_COPY,
    0x94416d67u, "42f9d7ddd6c0931fd64226a60dc73602b2819dcf"
};

static const source_member golden_selected_y_zoom = {
    "000-lo.lo", 0x20000u, 8u, 0u, TRANSFORM_COPY,
    0x5a86cff2u, "5992277debadeb64d1c1c64b0a92d9293eaf7e4a"
};
