"""Compile the actual patched task-allocation guard with injected failure."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class AllocationFailureTests(unittest.TestCase):
    def test_task_allocation_failure_frees_state_and_caller_releases_snapshot(self):
        here = Path(__file__).resolve().parent
        patch = (here / 'snapshot_frontend.patch').read_text(errors='surrogateescape')
        # Reconstruct the exact post-patch statements, not a duplicate guard.
        lines = [line[1:] for line in patch.splitlines()
                 if line.startswith((' ', '+')) and not line.startswith('+++')]
        text = '\n'.join(lines)
        start = text.index('      retro_task_t *task = task_init();')
        end = text.index('      task->type', start)
        guard = text[start:end]
        program = r'''
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include "submission_snapshot.h"
typedef struct { int type; } retro_task_t;
typedef struct { void *out_buffer; } screenshot_state;
static unsigned frees;
static retro_task_t *task_init(void) { return NULL; }
static void counted_free(void *p) { assert(p); ++frees; }
#define free counted_free
static bool enqueue(screenshot_state *state) {
GUARD
    (void)task;
    return true;
}
int main(void) {
    uint32_t pixels[GN_SNAPSHOT_PIXELS] = {0};
    gn_snapshot_metadata m = {1, sizeof(m), 1, 0}, captured;
    screenshot_state state = {pixels};
    const uint32_t *owned;
    assert(gn_snapshot_reset());
    assert(gn_snapshot_metadata_set(&m));
    assert(gn_snapshot_request());
    assert(gn_snapshot_submit(pixels, 320, 224, 1280));
    owned = gn_snapshot_begin_encode(&captured);
    assert(owned);
    assert(!enqueue(&state));
    assert(frees == 2);
    /* Exact raw-path caller transition after screenshot_dump returns false. */
    assert(gn_snapshot_release(owned));
    assert(gn_snapshot_request());
    return 0;
}
'''.replace('GUARD', guard)
        with tempfile.TemporaryDirectory(prefix='glueyneo-allocation-test-') as td:
            source, binary = Path(td) / 'test.c', Path(td) / 'test'
            source.write_text(program)
            subprocess.run(['/usr/bin/cc', '-std=c17', '-Wall', '-Wextra', '-Werror',
                            '-I', str(here), str(source), str(here / 'submission_snapshot.c'),
                            '-o', str(binary)], check=True, timeout=30, capture_output=True)
            subprocess.run([str(binary)], check=True, timeout=5, capture_output=True)
