"""Original synthetic C encoder/Python decoder cross-check and corruptions."""
import ctypes
from pathlib import Path
import subprocess
import tempfile
import unittest
from submission_stamp import decode_submission


class SubmissionStampTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='glueyneo-stamp-test-')
        cls.addClassCleanup(cls.temp.cleanup)
        target = Path(cls.temp.name) / 'stamp.dylib'
        subprocess.run(['/usr/bin/cc', '-std=c17', '-Wall', '-Wextra', '-Wpedantic',
                        '-Werror', '-dynamiclib', str(Path(__file__).with_name('submission_stamp.c')),
                        '-o', str(target)], check=True, timeout=30, capture_output=True)
        cls.encoder = ctypes.CDLL(str(target)).gn_probe_stamp
        cls.encoder.argtypes = [ctypes.POINTER(ctypes.c_uint32), ctypes.c_uint32, ctypes.c_uint16]
        cls.encoder.restype = None

    def image(self, sequence, mask):
        pixels = (ctypes.c_uint32 * (320 * 224))()
        self.encoder(pixels, sequence, mask)
        return bytes(v for pixel in pixels for v in ((pixel >> 16) & 255, (pixel >> 8) & 255, pixel & 255))

    def test_c_encoder_matches_independent_crc_decoder_at_field_boundaries(self):
        for sequence in (1, 255, 256, 65535, 65536, 0xffffffff):
            for mask in (0, 1, 1023):
                self.assertEqual(decode_submission(self.image(sequence, mask)), (sequence, mask))

    def test_invalid_fields_and_geometry_reject(self):
        for sequence, mask in ((0, 0), (1, 1024), (1, 65535)):
            with self.assertRaises(ValueError):
                decode_submission(self.image(sequence, mask))
        for image in (b'', bytes(320 * 224 * 3 - 1)):
            with self.assertRaises(ValueError):
                decode_submission(image)

    def test_copy_mismatch_mixed_cell_and_corrupt_checksum_reject(self):
        original = self.image(257, 1)
        for offsets in ((0,), (0, 3, 960, 963),
                        (0, 3, 960, 963, 3840, 3843, 4800, 4803)):
            changed = bytearray(original)
            for at in offsets:
                changed[at:at + 3] = bytes(255 - v for v in changed[at:at + 3])
            with self.assertRaises(ValueError):
                decode_submission(bytes(changed))

    def test_stale_valid_stamp_remains_observable_as_its_actual_sequence(self):
        self.assertEqual(decode_submission(self.image(10, 0)), (10, 0))
        self.assertNotEqual(decode_submission(self.image(10, 0))[0], 20)


if __name__ == '__main__':
    unittest.main()
