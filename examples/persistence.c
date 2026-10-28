/* SPDX-License-Identifier: MIT; installed native persistence example. */
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    const char *role = "unknown";
    for (int index = 1; index + 1 < argc; ++index) {
        if (strcmp(argv[index], "--role") == 0) {
            role = argv[index + 1];
            break;
        }
    }
    printf("SDK_PERSISTENCE {\"schema_version\":1,\"role\":\"%s\","
           "\"outcome\":\"not_implemented\"}\n", role);
    return 0;
}
