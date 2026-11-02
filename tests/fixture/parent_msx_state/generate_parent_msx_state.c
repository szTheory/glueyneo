/* SPDX-License-Identifier: MIT */
#include "state_fixture.h"

#include <stdio.h>

int main(int argc, char **argv) {
    if (argc != 2) {
        (void)fprintf(stderr, "usage: parent_msx_state_fixture <output.gnst>\n");
        return 2;
    }

    gn_instance *instance = NULL;
    if (!state_fixture_load(&instance, 0u) || instance == NULL) return 3;
    state_fixture_observation observation;
    for (unsigned frame = 0u; frame < 5u; ++frame) {
        if (!state_fixture_advance(instance, 0u, &observation)) {
            gn_destroy(instance);
            return 4;
        }
    }

    uint8_t *state = NULL;
    size_t state_size = 0u;
    if (!state_fixture_capture(instance, &state, &state_size)) {
        gn_destroy(instance);
        return 5;
    }
    FILE *output = fopen(argv[1], "wb");
    const int wrote = output != NULL &&
        fwrite(state, 1u, state_size, output) == state_size;
    const int closed = output == NULL || fclose(output) == 0;
    (void)printf("parent_revision=ae4a3f98746fee9c6942235cd44a5762939f840e\n");
    (void)printf("profile=MSX configuration=2 format=1 replay=1 frames=5\n");
    (void)printf("state_bytes=%zu\n", state_size);
    memset(state, 0xa5, state_size);
    free(state);
    gn_destroy(instance);
    return wrote && closed ? 0 : 6;
}
