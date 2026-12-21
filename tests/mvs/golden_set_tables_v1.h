/* Verbatim legacy compatibility tables captured from src/host/mvs_archive.c
 * at the pre-refactor revision (main 041d27c3). These initializers are the
 * byte-content oracle for plan 23-01; do not edit them. Plan 23-02 replaces the
 * compiled-in arrays with the generated catalog, and this golden copy stays as
 * the proof that the generated rows are identical. */

static const source_member golden_selected_sources[] = {
    {"250-p1.p1", 0x100000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0x81f1f60bu, "4c19f2e9824e606178ac1c9d4b0516fbaa625035"},
    {"250-p2.ep1", 0x400000u, 2u, 0x100000u, TRANSFORM_WORD_SWAP, 0x1fda2e12u, "18aaa7a3ba8da99f78c430e9be69ccde04bc04d9"},
    {"250-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0xfb6f441du, "2cc392ecde5d5afb28ddbaa1030552b48571dcfb"},
    {"250-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0xfd42a842u, "55769bad4860f64ef53a333e0da9e073db483d6a"},
    {"250-v1.v1", 0x400000u, 5u, 0x000000u, TRANSFORM_COPY, 0xc79ede73u, "ebfcc67204ff9677cf7972fd5b6b7faabf07280c"},
    {"250-v2.v2", 0x400000u, 5u, 0x400000u, TRANSFORM_COPY, 0xea9aabe1u, "526c42ca9a388f7435569400e2f132e2724c71ff"},
    {"250-v3.v3", 0x200000u, 5u, 0x800000u, TRANSFORM_COPY, 0x2ca65102u, "45979d1edb1fc774a415d9386f98d7cb252a2043"},
    {"250-c1.c1", 0x800000u, 6u, 0x0000000u, TRANSFORM_EVEN, 0x09a52c6fu, "c3e8a8ccdac0f8bddc4c3413277626532405fae2"},
    {"250-c2.c2", 0x800000u, 6u, 0x0000000u, TRANSFORM_ODD, 0x31679821u, "554f600a3aa09c16c13c625299b087a79d0d15c5"},
    {"250-c3.c3", 0x800000u, 6u, 0x1000000u, TRANSFORM_EVEN, 0xfd602019u, "c56646c62387bc1439d46610258c755beb8d7dd8"},
    {"250-c4.c4", 0x800000u, 6u, 0x1000000u, TRANSFORM_ODD, 0x31354513u, "31be8ea2498001f68ce4b06b8b90acbf2dcab6af"},
    {"250-c5.c5", 0x800000u, 6u, 0x2000000u, TRANSFORM_EVEN, 0xa4b56124u, "d41069856df990a1a99d39fb263c8303389d5475"},
    {"250-c6.c6", 0x800000u, 6u, 0x2000000u, TRANSFORM_ODD, 0x83e3e69du, "39be66287696829d243fb71b3fb8b7dc2bc3298f"},
};

static const source_member golden_selected_lb2_sources[] = {
    {"243-pg1.p1", 0x100000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0xaf1e6554u, "bd8526f60c2472937728a5d933fbd19d899f2cba"},
    {"243-pg2.sp2", 0x400000u, 2u, 0x100000u, TRANSFORM_WORD_SWAP, 0xadd4a30bu, "7db62564db49fe0218cbb35b119d62582a24d658"},
    {"243-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0xc9cd2298u, "a9a18b5347f9dbe29a2ccb63fd4c8fd19537bf8b"},
    {"243-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0xacf12d10u, "6e6b98cc1fa44f24a5168877559b0055e6957b60"},
    {"243-v1.v1", 0x400000u, 5u, 0x000000u, TRANSFORM_COPY, 0xf7ee6fbbu, "55137bcabeeb590e40a9b8a7c07dd106e4d12a90"},
    {"243-v2.v2", 0x400000u, 5u, 0x400000u, TRANSFORM_COPY, 0xaa9e4df6u, "a0b91f63e2552a8ad9e0d1af00e2c38288637161"},
    {"243-v3.v3", 0x400000u, 5u, 0x800000u, TRANSFORM_COPY, 0x4ac750b2u, "585a154acc67bd84ea5b944686b78ed082b768d9"},
    {"243-v4.v4", 0x400000u, 5u, 0xc00000u, TRANSFORM_COPY, 0xf5c64ba6u, "2eac455def8c27090862cc042f65a3a8aad88283"},
    {"243-c1.c1", 0x800000u, 6u, 0x0000000u, TRANSFORM_EVEN, 0x5839444du, "0616921c4cce20422563578bd0e806d359508599"},
    {"243-c2.c2", 0x800000u, 6u, 0x0000000u, TRANSFORM_ODD, 0xdd087428u, "ca27fdb60425664956a18c021ea465f452fb1527"},
    {"243-c3.c3", 0x800000u, 6u, 0x1000000u, TRANSFORM_EVEN, 0x6054cbe0u, "ec2f65e9c930250ee25fd064ee5ae76a7a9c61d9"},
    {"243-c4.c4", 0x800000u, 6u, 0x1000000u, TRANSFORM_ODD, 0x8bd2a9d2u, "0935df65cd2b0891a708bcc0f1c188148058d4b5"},
    {"243-c5.c5", 0x800000u, 6u, 0x2000000u, TRANSFORM_EVEN, 0x6a503dcfu, "23241b16d7e20f923d41186b29487ab922c7f530"},
    {"243-c6.c6", 0x800000u, 6u, 0x2000000u, TRANSFORM_ODD, 0xec9c36d0u, "e145e9e359000dda6e1dfe95a996bc6d29cfca21"},
};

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

static const source_member golden_selected_neobombe_sources[] = {
    {"093-p1.p1", 0x100000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0xa1a71d0du, "059284c84f61a825923d86d2f29c91baa2c439cd"},
    {"093-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0x4b3fa119u, "41cb0909bfb017eb6f2c530cb92a423319ed7ab1"},
    {"093-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0xe81e780bu, "c56c53984e0f92e180e850c60a75f550ee84917c"},
    {"093-v1.v1", 0x400000u, 5u, 0x000000u, TRANSFORM_COPY, 0x02abd4b0u, "6bf33ebc9b01cd4a029f6a555694a9835e30ca1b"},
    {"093-v2.v2", 0x200000u, 5u, 0x400000u, TRANSFORM_COPY, 0xa92b8b3du, "b672c97b85d2f52eba3cb26025008ebc7a18312a"},
    {"093-c1.c1", 0x400000u, 6u, 0x000000u, TRANSFORM_EVEN, 0xd1f328f8u, "ddf71280c2ce85225f15fe9e973f330609281878"},
    {"093-c2.c2", 0x400000u, 6u, 0x000000u, TRANSFORM_ODD, 0x82c49540u, "5f37c1bc0d63c98a13967b44da3d2c85e6dbbe50"},
    {"093-c3.c3", 0x080000u, 6u, 0x800000u, TRANSFORM_EVEN, 0xe37578c5u, "20024caa0f09ee887a6418dd02d02a0df93786fd"},
    {"093-c4.c4", 0x080000u, 6u, 0x800000u, TRANSFORM_ODD, 0x59826783u, "0110a2b6186cca95f75225d4d0269d61c2ad25b1"},
};

static const source_member golden_selected_lastblad_sources[] = {
    {"234-p1.p1", 0x100000u, 2u, 0x000000u, TRANSFORM_WORD_SWAP, 0xe123a5a3u, "a3ddabc00feeb54272b145246612ad4632b0e413"},
    {"234-p2.sp2", 0x400000u, 2u, 0x100000u, TRANSFORM_WORD_SWAP, 0x0fdc289eu, "1ff31c0b0f4f9ddbedaf4bcf927faaae81892ec7"},
    {"234-s1.s1", 0x020000u, 3u, 0u, TRANSFORM_COPY, 0x95561412u, "995de272f572fd08d909d3d0af4251b9957b3640"},
    {"234-m1.m1", 0x020000u, 4u, 0u, TRANSFORM_COPY, 0x087628eau, "48dcf739bb16699af4ab8ed632b7dcb25e470e06"},
    {"234-v1.v1", 0x400000u, 5u, 0x000000u, TRANSFORM_COPY, 0xed66b76fu, "8a05ff06d9b6f01c6c16b3026282eaabb0e25b44"},
    {"234-v2.v2", 0x400000u, 5u, 0x400000u, TRANSFORM_COPY, 0xa0e7f6e2u, "753ff74fa9294f695aae511ae01ead119b114a57"},
    {"234-v3.v3", 0x400000u, 5u, 0x800000u, TRANSFORM_COPY, 0xa506e1e2u, "b3e04ba1a5cb50b77c6fbe9fe353b9b64b6f3f74"},
    {"234-v4.v4", 0x400000u, 5u, 0xc00000u, TRANSFORM_COPY, 0x0e34157fu, "20a1f4833e5e29ba0073c1712d7a17ab7a2a035c"},
    {"234-c1.c1", 0x800000u, 6u, 0x0000000u, TRANSFORM_EVEN, 0x9f7e2bd3u, "2828aca0c0f5802110f10453c1cf640f69736554"},
    {"234-c2.c2", 0x800000u, 6u, 0x0000000u, TRANSFORM_ODD, 0x80623d3cu, "ad460615115ec8fb25206f012da59ecfc8059b64"},
    {"234-c3.c3", 0x800000u, 6u, 0x1000000u, TRANSFORM_EVEN, 0x91ab1a30u, "e3cf9133784bef2c8f1bfe45f277ccf82cc6f6a1"},
    {"234-c4.c4", 0x800000u, 6u, 0x1000000u, TRANSFORM_ODD, 0x3d60b037u, "78a50233bcd19e92c7b6f7ee1a53417d9db21f6a"},
    {"234-c5.c5", 0x400000u, 6u, 0x2000000u, TRANSFORM_EVEN, 0x1ba80ceeu, "0c59057183b5279b747e73213b4cd3c6d7ad9eb1"},
    {"234-c6.c6", 0x400000u, 6u, 0x2000000u, TRANSFORM_ODD, 0xbeafd091u, "55df9cc128eb0f00856de3996c946e3efe8f09a5"},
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
