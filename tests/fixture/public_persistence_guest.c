/* SPDX-License-Identifier: MIT; original persistence diagnostic guest. */
#include <stddef.h>
#include <stdint.h>

size_t public_persistence_guest_size(void) {
    return 0u;
}

int public_persistence_guest_build(uint8_t *bundle, size_t capacity) {
    (void)bundle;
    (void)capacity;
    return 0;
}
