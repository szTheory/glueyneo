"""The autonomous runner reuses this owned selector for second-resolution names."""
import hashlib
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.mvs import qualify_local_boot


def png(color):
    def chunk(kind, data):
        return (struct.pack('>I', len(data)) + kind + data +
                struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff))
    raw = (b'\0' + bytes(color) * 320) * 224
    return (b'\x89PNG\r\n\x1a\n' +
            chunk(b'IHDR', struct.pack('>IIBBBBB', 320, 224, 8, 2, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


class PngRetentionTests(unittest.TestCase):
    def test_same_producer_filename_preserves_first_owned_capture(self):
        smoke = qualify_local_boot._load_retroarch_smoke()
        with tempfile.TemporaryDirectory(prefix='glueyneo-png-retention-') as td:
            directory = Path(td)
            producer = directory / 'same-second.png'
            first_bytes, second_bytes = png((0, 0, 0)), png((255, 0, 0))
            producer.write_bytes(first_bytes)
            first, first_hash = smoke.select_active_scene_png(directory, {})
            prior = smoke.screenshot_snapshot(directory)
            producer.write_bytes(second_bytes)
            stamp = max(producer.stat().st_mtime_ns, prior[producer] + 1)
            os.utime(producer, ns=(stamp, stamp))
            second, second_hash = smoke.select_active_scene_png(directory, prior)
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_bytes(), first_bytes)
            self.assertEqual(second.read_bytes(), second_bytes)
            self.assertEqual(first_hash, hashlib.sha256(first_bytes).hexdigest())
            self.assertEqual(second_hash, hashlib.sha256(second_bytes).hexdigest())
