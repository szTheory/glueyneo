/* SPDX-License-Identifier: MIT; original relocated libfuturo provider consumer. */
#include "glueyneo/gn_lf.h"

#include <stdio.h>
#include <string.h>

#define CONSUMER_PROFILE_ID "glueyneo-mvs-v1"

int main(void) {
    lf_instance *instance = NULL;
    lf_profile profile;
    gn_lf_extension_info info;
    uint32_t supported = 99u;
    int code = 0;

    if (gn_lf_create(CONSUMER_PROFILE_ID, NULL, &instance) != LF_OK ||
        instance == NULL) {
        fprintf(stderr, "libfuturo consumer create failed\n");
        return 1;
    }

    memset(&profile, 0, sizeof(profile));
    profile.struct_size = sizeof(profile);
    if (gn_lf_get_profile(CONSUMER_PROFILE_ID, NULL, &profile) != LF_OK ||
        profile.profile_id == NULL ||
        strcmp(profile.profile_id, CONSUMER_PROFILE_ID) != 0 ||
        profile.effective_configuration_id == NULL ||
        strcmp(profile.effective_configuration_id, CONSUMER_PROFILE_ID) != 0) {
        code = 2;
        goto done;
    }

    if (gn_lf_get_capability(CONSUMER_PROFILE_ID, NULL, LF_CAP_LOGICAL_INPUT,
                             &supported) != LF_OK ||
        supported != 1u) {
        code = 3;
        goto done;
    }

    memset(&info, 0, sizeof(info));
    info.struct_size = (uint32_t)sizeof(info);
    if (gn_lf_extension_query(GN_LF_EXTENSION_BIOS_MULTI_SPAN_LOAD, &info,
                              sizeof(info)) != LF_OK ||
        info.supported != 1u || info.version != 1u) {
        code = 4;
        goto done;
    }

    if (gn_lf_destroy(&instance) != LF_OK || instance != NULL) {
        instance = NULL;
        code = 5;
        goto done;
    }

    printf("SDK_LIBFUTURO {\"schema_version\":1,\"case_id\":\"sdk.libfuturo.consumer\","
           "\"outcome\":\"pass\",\"profile\":\"%s\","
           "\"capability\":%u,\"extension\":%u}\n",
           profile.profile_id, (unsigned)supported, (unsigned)info.supported);
    return 0;

done:
    if (instance != NULL) {
        gn_lf_destroy(&instance);
    }
    fprintf(stderr, "libfuturo consumer failed: %d\n", code);
    return code;
}
