"""Compiled C protocol tests; callbacks and producer/worker ownership are explicit."""
import ctypes as c
from pathlib import Path
import subprocess
import tempfile
import unittest


class Metadata(c.Structure):
    _fields_ = [(name, c.c_uint32) for name in ('version', 'size', 'sequence', 'mask')]


class Request(c.Structure):
    _fields_ = [(name, c.c_uint32) for name in
               ('version', 'size', 'mode', 'target_sequence', 'transition_mask',
                'offset', 'deadline_sequence')]


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='glueyneo-snapshot-')
        cls.addClassCleanup(cls.temp.cleanup)
        target = Path(cls.temp.name) / 'snapshot.dylib'
        subprocess.run(['/usr/bin/cc', '-std=c17', '-Wall', '-Wextra', '-Wpedantic',
                        '-Werror', '-dynamiclib', str(Path(__file__).with_name('submission_snapshot.c')),
                        '-o', str(target)], check=True, timeout=30, capture_output=True)
        cls.lib = c.CDLL(str(target))
        for name in ('reset', 'enabled', 'request', 'ready'):
            getattr(cls.lib, 'gn_snapshot_' + name).restype = c.c_bool
        cls.lib.gn_snapshot_metadata_set.argtypes = [c.POINTER(Metadata)]
        cls.lib.gn_snapshot_metadata_set.restype = c.c_bool
        cls.lib.gn_snapshot_submit.argtypes = [c.c_void_p, c.c_uint, c.c_uint, c.c_size_t]
        cls.lib.gn_snapshot_submit.restype = c.c_bool
        cls.lib.gn_snapshot_begin_encode.argtypes = [c.POINTER(Metadata)]
        cls.lib.gn_snapshot_begin_encode.restype = c.POINTER(c.c_uint32)
        cls.lib.gn_snapshot_release.argtypes = [c.c_void_p]
        cls.lib.gn_snapshot_release.restype = c.c_bool
        cls.lib.gn_snapshot_target.restype = c.c_uint32
        cls.lib.gn_snapshot_arm.argtypes = [c.POINTER(Request)]
        cls.lib.gn_snapshot_arm.restype = c.c_bool
        cls.render_type = c.CFUNCTYPE(None, c.c_void_p, c.c_uint, c.c_uint, c.c_size_t)
        cls.capture_type = c.CFUNCTYPE(None)
        cls.lib.gn_snapshot_dispatch.argtypes = [c.c_void_p, c.c_uint, c.c_uint,
            c.c_size_t, c.c_bool, cls.render_type, cls.capture_type]
        cls.lib.gn_snapshot_dispatch.restype = None

    def setUp(self):
        self.assertTrue(self.lib.gn_snapshot_reset())
        self.pixels = (c.c_uint32 * (320 * 224))(*([0x123456] * (320 * 224)))

    def metadata(self, seq=1, mask=0, **changes):
        m = Metadata(1, c.sizeof(Metadata), seq, mask)
        for key, value in changes.items():
            setattr(m, key, value)
        return self.lib.gn_snapshot_metadata_set(c.byref(m))

    def submit(self, pixels='default', width=320, height=224, pitch=1280):
        return self.lib.gn_snapshot_submit(self.pixels if pixels == 'default' else pixels,
                                           width, height, pitch)

    def capture(self, seq=1, mask=0):
        self.assertTrue(self.metadata(seq, mask))
        self.assertTrue(self.lib.gn_snapshot_request())
        self.assertTrue(self.submit())
        m = Metadata()
        p = self.lib.gn_snapshot_begin_encode(c.byref(m))
        self.assertTrue(bool(p))
        self.addCleanup(lambda: self.lib.gn_snapshot_release(p))
        return p, m

    def test_delayed_encoding_survives_producer_overwrite_and_next_submission(self):
        p, m = self.capture(mask=1)
        self.pixels[0] = self.pixels[-1] = 0xabcdef
        self.assertTrue(self.metadata(2, 0))
        self.assertFalse(self.submit())  # valid later submission is not selected
        self.assertEqual((p[0], p[320 * 224 - 1]), (0x123456, 0x123456))
        self.assertEqual((m.sequence, m.mask), (1, 1))

    def test_one_pending_snapshot_and_worker_release(self):
        p, _ = self.capture()
        self.assertFalse(self.lib.gn_snapshot_request())
        self.assertFalse(self.lib.gn_snapshot_reset())
        self.assertFalse(self.lib.gn_snapshot_release(self.pixels))
        self.assertTrue(self.lib.gn_snapshot_release(p))
        self.assertFalse(self.lib.gn_snapshot_release(p))
        self.assertTrue(self.lib.gn_snapshot_request())

    def test_cached_redraw_does_not_call_core_submission_boundary(self):
        self.assertTrue(self.metadata())
        self.assertTrue(self.lib.gn_snapshot_request())
        # Frontend cached redraw bypasses submit; pending metadata stays intact.
        self.assertFalse(self.lib.gn_snapshot_ready())
        self.assertTrue(self.submit())

    def test_blank_failed_or_wrong_geometry_fails_closed(self):
        for args in ({'pixels': None}, {'width': 319}, {'height': 225}, {'pitch': 1279}):
            self.assertTrue(self.lib.gn_snapshot_reset())
            self.assertTrue(self.metadata())
            self.assertTrue(self.lib.gn_snapshot_request())
            self.assertFalse(self.submit(**args))
            self.assertFalse(self.lib.gn_snapshot_ready())
            self.assertFalse(self.metadata(2))

    def test_version_size_mask_sequence_boundaries_and_stale_duplicate_reject(self):
        for changes in ({'version': 0}, {'version': 2}, {'size': 15}, {'size': 17},
                        {'sequence': 0}, {'sequence': 2}, {'mask': 1024}):
            self.assertTrue(self.lib.gn_snapshot_reset())
            self.assertFalse(self.metadata(**changes))
            self.assertFalse(self.lib.gn_snapshot_request())
        self.assertTrue(self.lib.gn_snapshot_reset())
        self.assertTrue(self.metadata(mask=1023))
        self.assertFalse(self.metadata())  # unconsumed duplicate
        self.assertFalse(self.submit())

    def test_missing_metadata_is_not_a_new_submission_or_implicit_capture(self):
        self.assertFalse(self.lib.gn_snapshot_request())
        self.assertFalse(self.submit())
        self.assertTrue(self.metadata())
        self.assertFalse(self.submit())  # no request
        self.assertFalse(self.submit())  # enabled, missing next metadata: sticky rejection
        self.assertFalse(self.metadata(2))

    def test_actual_dispatch_copies_before_render_overwrite_then_queues_exact_metadata(self):
        events, encoded = [], []
        self.assertTrue(self.metadata(mask=1))
        self.assertTrue(self.lib.gn_snapshot_request())
        self.assertEqual(self.lib.gn_snapshot_target(), 1)
        @self.render_type
        def render(pixels, width, height, pitch):
            events.append('render')
            self.pixels[0] = 0xabcdef
        @self.capture_type
        def capture():
            events.append('queue')
            m = Metadata()
            p = self.lib.gn_snapshot_begin_encode(c.byref(m))
            encoded.append((p, m.sequence, m.mask, p[0]))
        self.lib.gn_snapshot_dispatch(self.pixels, 320, 224, 1280, True, render, capture)
        self.assertEqual(events, ['render', 'queue'])
        self.assertEqual(encoded[0][1:], (1, 1, 0x123456))
        self.assertTrue(self.lib.gn_snapshot_release(encoded[0][0]))

    def test_dispatch_wrong_pixel_format_rejects_without_queue(self):
        events = []
        self.assertTrue(self.metadata())
        self.assertTrue(self.lib.gn_snapshot_request())
        render = self.render_type(lambda *args: events.append('render'))
        capture = self.capture_type(lambda: events.append('queue'))
        self.lib.gn_snapshot_dispatch(self.pixels, 320, 224, 1280, False, render, capture)
        self.assertEqual(events, ['render'])
        self.assertFalse(self.lib.gn_snapshot_ready())

    def tick(self, seq, mask=0):
        self.assertTrue(self.metadata(seq, mask))
        return self.submit()

    def arm(self, mode=2, target=4, mask=0, offset=0, deadline=4, **changes):
        request = Request(1, c.sizeof(Request), mode, target, mask, offset, deadline)
        for name, value in changes.items():
            setattr(request, name, value)
        return self.lib.gn_snapshot_arm(c.byref(request))

    def decoded(self):
        metadata = Metadata()
        pixels = self.lib.gn_snapshot_begin_encode(c.byref(metadata))
        self.assertTrue(bool(pixels))
        self.assertTrue(self.lib.gn_snapshot_release(pixels))
        return metadata.sequence, metadata.mask

    def test_absolute_prearm_captures_exact_future_target_not_next_callback(self):
        self.assertFalse(self.tick(1))
        self.assertTrue(self.arm())
        self.assertFalse(self.arm(target=5, deadline=5))  # one pending
        self.assertFalse(self.tick(2))
        self.assertFalse(self.tick(3))
        self.assertTrue(self.tick(4))
        self.assertEqual(self.decoded(), (4, 0))
        self.assertTrue(self.lib.gn_snapshot_request())
        self.assertEqual(self.lib.gn_snapshot_target(), 5)  # old F8-next mode
        self.assertTrue(self.tick(5))
        self.assertEqual(self.decoded(), (5, 0))

    def test_transition_requires_future_successful_edge_and_continuous_hold(self):
        self.assertFalse(self.tick(1, 1))  # already held at arm is not an edge
        self.assertTrue(self.arm(3, 0, 1, 2, 8))
        for seq, mask in ((2, 1), (3, 0), (4, 1), (5, 1)):
            self.assertFalse(self.tick(seq, mask))
        self.assertEqual(self.lib.gn_snapshot_target(), 6)
        self.assertTrue(self.tick(6, 1))
        self.assertEqual(self.decoded(), (6, 1))

    def test_transition_offset_zero_at_deadline_captures_same_callback(self):
        self.assertFalse(self.tick(1))
        self.assertTrue(self.arm(3, 0, 1, 0, 2))
        self.assertTrue(self.tick(2, 1))
        self.assertEqual(self.decoded(), (2, 1))

    def test_deadline_missing_edge_or_late_latch_never_falls_back(self):
        for offset, masks in ((0, (0, 0)), (1, (0, 1))):
            self.assertTrue(self.lib.gn_snapshot_reset())
            self.assertFalse(self.tick(1))
            self.assertTrue(self.arm(3, 0, 1, offset, 3))
            self.assertFalse(self.tick(2, masks[0]))
            self.assertFalse(self.tick(3, masks[1]))
            self.assertFalse(self.lib.gn_snapshot_ready())
            self.assertFalse(self.metadata(4, 1))

    def test_transition_hold_break_and_offset_overflow_reject(self):
        self.assertFalse(self.tick(1))
        self.assertTrue(self.arm(3, 0, 1, 2, 8))
        self.assertFalse(self.tick(2, 1))
        self.assertFalse(self.tick(3, 0))
        self.assertFalse(self.metadata(4, 1))
        self.assertTrue(self.lib.gn_snapshot_reset())
        self.assertFalse(self.tick(1))
        self.assertTrue(self.arm(3, 0, 1, 0xfffffffd, 0xffffffff))
        self.assertFalse(self.tick(2, 0))
        self.assertFalse(self.tick(3, 1))  # late edge addition would wrap
        self.assertFalse(self.lib.gn_snapshot_ready())

    def test_malformed_stale_request_and_missed_video_fail_closed(self):
        cases = ({'target': 1, 'deadline': 1}, {'deadline': 5}, {'version': 0},
                 {'size': 27}, {'size': 29}, {'mode': 0}, {'mask': 1},
                 {'mode': 3, 'target': 0, 'mask': 1024},
                 {'mode': 3, 'target': 0, 'offset': 3},
                 {'mode': 3, 'target': 0, 'offset': 0xffffffff})
        for changes in cases:
            self.assertTrue(self.lib.gn_snapshot_reset())
            self.assertFalse(self.tick(1))
            self.assertFalse(self.arm(**changes))
            self.assertFalse(self.metadata(2))
        self.assertTrue(self.lib.gn_snapshot_reset())
        self.assertFalse(self.tick(1))
        self.assertTrue(self.arm(target=2, deadline=2))
        self.assertFalse(self.metadata(3))  # missing target callback cannot be replaced
        self.assertFalse(self.lib.gn_snapshot_ready())


if __name__ == '__main__':
    unittest.main()
