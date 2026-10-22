/* SPDX-License-Identifier: MIT
 * Synthetic-only diagnostic stamp. Never part of production/private acceptance.
 */
#include <stdint.h>
#include <stddef.h>

static uint16_t probe_crc16(const uint8_t *bytes, size_t count) {
    uint16_t crc = UINT16_C(0xffff);
    for (size_t i = 0u; i < count; ++i) {
        crc ^= (uint16_t)((uint16_t)bytes[i] << 8);
        for (unsigned bit = 0u; bit < 8u; ++bit)
            crc = (uint16_t)((uint16_t)(crc << 1) ^
                             ((crc & UINT16_C(0x8000)) ? UINT16_C(0x1021) : 0u));
    }
    return crc;
}

void gn_probe_stamp(uint32_t pixels[320u * 224u], uint32_t sequence, uint16_t mask);
void gn_probe_stamp(uint32_t pixels[320u * 224u], uint32_t sequence, uint16_t mask) {
    uint8_t bytes[10] = {0x47u, 0x4eu,
        (uint8_t)(sequence >> 24), (uint8_t)(sequence >> 16),
        (uint8_t)(sequence >> 8), (uint8_t)sequence,
        (uint8_t)(mask >> 8), (uint8_t)mask, 0u, 0u};
    const uint16_t crc = probe_crc16(bytes, 8u);
    bytes[8] = (uint8_t)(crc >> 8);
    bytes[9] = (uint8_t)crc;
    for (size_t copy = 0u; copy < 2u; ++copy)
        for (size_t bit = 0u; bit < 80u; ++bit) {
            const uint32_t color = (bytes[bit / 8u] & (0x80u >> (bit % 8u)))
                ? UINT32_C(0x00ffffff) : 0u;
            for (size_t dy = 0u; dy < 2u; ++dy)
                for (size_t dx = 0u; dx < 2u; ++dx)
                    pixels[(copy * 4u + dy) * 320u + bit * 2u + dx] = color;
        }
}
