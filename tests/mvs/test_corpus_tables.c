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

#define COUNT(table) (sizeof(table) / sizeof((table)[0]))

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

static void expect_count(const char *label, size_t actual, size_t expected) {
    if (actual != expected) {
        fprintf(stderr, "%s: count %zu != %zu\n", label, actual, expected);
        ++failures;
    }
}

/* The test-only identity seam indexes candidates by the concatenated global
 * table order. Pin it: MSX 0, LB2 13, lresort 27, neobombe 36, lastblad 45. */
static void check_candidate_numbering(void) {
    const size_t msx = COUNT(gn_generated_selected_sources);
    const size_t lb2 = COUNT(gn_generated_selected_lb2_sources);
    const size_t lresort = COUNT(gn_generated_selected_lresort_sources);
    const size_t neobombe = COUNT(gn_generated_selected_neobombe_sources);
    const size_t lastblad = COUNT(gn_generated_selected_lastblad_sources);
    expect_count("msx", msx, 13);
    expect_count("lb2", lb2, 14);
    expect_count("lresort", lresort, 9);
    expect_count("neobombe", neobombe, 9);
    expect_count("lastblad", lastblad, 14);
    expect_count("msx base", 0, 0);
    expect_count("lb2 base", msx, 13);
    expect_count("lresort base", msx + lb2, 27);
    expect_count("neobombe base", msx + lb2 + lresort, 36);
    expect_count("lastblad base", msx + lb2 + lresort + neobombe, 45);
    expect_count("bios", gn_generated_selected_bios.role, 1);
    expect_count("audio_bios", gn_generated_selected_audio_bios.role, 7);
    expect_count("y_zoom", gn_generated_selected_y_zoom.role, 8);
}

int main(void) {
    compare_table("msx", golden_selected_sources, COUNT(golden_selected_sources),
                  gn_generated_selected_sources, COUNT(gn_generated_selected_sources));
    compare_table("lb2", golden_selected_lb2_sources,
                  COUNT(golden_selected_lb2_sources),
                  gn_generated_selected_lb2_sources,
                  COUNT(gn_generated_selected_lb2_sources));
    compare_table("lresort", golden_selected_lresort_sources,
                  COUNT(golden_selected_lresort_sources),
                  gn_generated_selected_lresort_sources,
                  COUNT(gn_generated_selected_lresort_sources));
    compare_table("neobombe", golden_selected_neobombe_sources,
                  COUNT(golden_selected_neobombe_sources),
                  gn_generated_selected_neobombe_sources,
                  COUNT(gn_generated_selected_neobombe_sources));
    compare_table("lastblad", golden_selected_lastblad_sources,
                  COUNT(golden_selected_lastblad_sources),
                  gn_generated_selected_lastblad_sources,
                  COUNT(gn_generated_selected_lastblad_sources));
    compare_table("bios", &golden_selected_bios, 1, &gn_generated_selected_bios, 1);
    compare_table("audio_bios", &golden_selected_audio_bios, 1,
                  &gn_generated_selected_audio_bios, 1);
    compare_table("y_zoom", &golden_selected_y_zoom, 1,
                  &gn_generated_selected_y_zoom, 1);
    check_candidate_numbering();

    if (failures != 0) {
        fprintf(stderr, "%d generated-table mismatch(es)\n", failures);
        return 1;
    }
    printf("corpus tables match: msx=%zu lb2=%zu lresort=%zu neobombe=%zu "
           "lastblad=%zu shared=3\n",
           COUNT(gn_generated_selected_sources),
           COUNT(gn_generated_selected_lb2_sources),
           COUNT(gn_generated_selected_lresort_sources),
           COUNT(gn_generated_selected_neobombe_sources),
           COUNT(gn_generated_selected_lastblad_sources));
    return 0;
}
