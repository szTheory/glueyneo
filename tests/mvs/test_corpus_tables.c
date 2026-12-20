/* Compiled field-equality proof for the generated MVS compatibility tables.
 *
 * The generated include is produced by tools/mvs/make_corpus.py from the
 * pinned public MAME metadata. The golden header is a verbatim capture of the
 * pre-refactor legacy `source_member` arrays. Every field of every row is
 * compared, including the member name and SHA-1 text, so the engine's table
 * bytes cannot drift silently.
 *
 * A raw memcmp is not a valid oracle because `source_member` contains
 * `const char *` pointers; this test compares the pointed-to text and every
 * numeric field instead.
 */

#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    const char *name;
    uint32_t size;
    uint32_t role;
    uint32_t destination;
    uint32_t transform;
    uint32_t crc;
    const char *sha1;
} source_member;

enum { TRANSFORM_COPY, TRANSFORM_WORD_SWAP, TRANSFORM_EVEN, TRANSFORM_ODD };

#include "golden_set_tables_v1.h"
#include "mvs_set_tables_v1.inc"

static int failures;

static void compare_row(const char *table, size_t index,
                        const source_member *golden, const source_member *generated) {
    if (strcmp(golden->name, generated->name) != 0) {
        fprintf(stderr, "%s[%zu]: name %s != %s\n", table, index, golden->name,
                generated->name);
        ++failures;
    }
    if (golden->size != generated->size) {
        fprintf(stderr, "%s[%zu]: size 0x%08x != 0x%08x\n", table, index,
                golden->size, generated->size);
        ++failures;
    }
    if (golden->role != generated->role) {
        fprintf(stderr, "%s[%zu]: role %u != %u\n", table, index, golden->role,
                generated->role);
        ++failures;
    }
    if (golden->destination != generated->destination) {
        fprintf(stderr, "%s[%zu]: destination 0x%08x != 0x%08x\n", table, index,
                golden->destination, generated->destination);
        ++failures;
    }
    if (golden->transform != generated->transform) {
        fprintf(stderr, "%s[%zu]: transform %u != %u\n", table, index,
                golden->transform, generated->transform);
        ++failures;
    }
    if (golden->crc != generated->crc) {
        fprintf(stderr, "%s[%zu]: crc 0x%08x != 0x%08x\n", table, index,
                golden->crc, generated->crc);
        ++failures;
    }
    if (strcmp(golden->sha1, generated->sha1) != 0) {
        fprintf(stderr, "%s[%zu]: sha1 mismatch\n", table, index);
        ++failures;
    }
}

static void compare_table(const char *label, const source_member *golden,
                          size_t golden_count, const source_member *generated,
                          size_t generated_count) {
    if (golden_count != generated_count) {
        fprintf(stderr, "%s: row count %zu != %zu\n", label, golden_count,
                generated_count);
        ++failures;
        return;
    }
    for (size_t index = 0; index < golden_count; ++index) {
        compare_row(label, index, &golden[index], &generated[index]);
    }
}

#define COUNT(table) (sizeof(table) / sizeof((table)[0]))

int main(void) {
    compare_table("lresort", golden_selected_lresort_sources,
                  COUNT(golden_selected_lresort_sources),
                  gn_generated_selected_lresort_sources,
                  COUNT(gn_generated_selected_lresort_sources));
    compare_table("bios", &golden_selected_bios, 1, &gn_generated_selected_bios, 1);
    compare_table("audio_bios", &golden_selected_audio_bios, 1,
                  &gn_generated_selected_audio_bios, 1);
    compare_table("y_zoom", &golden_selected_y_zoom, 1,
                  &gn_generated_selected_y_zoom, 1);

    if (failures != 0) {
        fprintf(stderr, "%d generated-table mismatch(es)\n", failures);
        return 1;
    }
    printf("corpus tables match: lresort=%zu shared=3\n",
           COUNT(gn_generated_selected_lresort_sources));
    return 0;
}
