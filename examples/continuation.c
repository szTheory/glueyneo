/* SPDX-License-Identifier: MIT; original public SDK continuation example. */
#include <glueyneo/glueyneo.h>

#include <stdio.h>

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    FILE *fixture = fopen(argv[1], "rb");
    if (fixture == NULL) return 2;
    if (fclose(fixture) != 0) return 2;
    FILE *trace = fopen(argv[2], "wb");
    if (trace == NULL) return 2;
    if (fclose(trace) != 0) return 2;
    (void)puts("SDK_CONTINUATION {\"schema_version\":1,\"case_id\":\"sdk.continuation.instance\",\"outcome\":\"not_implemented\",\"assertions\":0}");
    return 0;
}
