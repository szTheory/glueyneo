/* SPDX-License-Identifier: MIT */
#ifndef GLUEYNEO_LF_ADAPTER_PRIVATE_H
#define GLUEYNEO_LF_ADAPTER_PRIVATE_H

#include "glueyneo/glueyneo.h"
#include "glueyneo/gn_lf.h"

/* One provider-owned wrapper around one native instance. All provider state
 * lives in this record; the provider keeps no mutable globals. The record is
 * allocated through the host callbacks when supplied (otherwise malloc) and is
 * released through the matching deallocator in gn_lf_destroy. */
struct lf_instance {
    gn_instance *native;
    lf_allocate_fn allocate;
    lf_deallocate_fn deallocate;
    void *allocator_context;
};

#if defined(GLUEYNEO_SDK_TEST_HOOKS)
/* Adapter-local test access. Compiled only into test-hook translation units;
 * the installed provider never defines it. */
gn_instance *gn_lf_test_native_instance(const lf_instance *instance);
#endif

#endif /* GLUEYNEO_LF_ADAPTER_PRIVATE_H */
