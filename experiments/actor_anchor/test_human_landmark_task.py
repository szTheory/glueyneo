import tempfile
import unittest
from pathlib import Path
from human_landmark_task import controls, prepare, validate_png, allowed_asset

class HumanTaskTests(unittest.TestCase):
    def test_png_crc_rejects_changed_bytes(self):
        for _, data, _ in controls():
            validate_png(data)
            changed=bytearray(data);changed[-5]^=1
            with self.assertRaises(ValueError):validate_png(changed)
    def test_assets_frozen_and_private_routes_denied(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"prepared";m=prepare(root,ui_test=True);task=root/"task"
            self.assertEqual(5,len(m["images"]))
            for name in ("../private-map.json","private-map.json","images/","ui/"):
                self.assertIsNone(allowed_asset(task,name))
            self.assertEqual((root/"protocol-preregistration.md").read_bytes(),allowed_asset(task,"protocol.txt")[0].read_bytes())
            for image in m["images"]:self.assertIsNotNone(allowed_asset(task,image["path"]))
            with self.assertRaises(FileExistsError):prepare(root,ui_test=True)
    def test_toy_truth_distinguishes_art_offset_from_anchor(self):
        c={name:truth for name,_,truth in controls()}
        self.assertEqual(c["figure"][0]["toy_anchor"],c["art_offset"][0]["toy_anchor"])
        self.assertNotEqual(c["figure"][0]["head_center"],c["art_offset"][0]["head_center"])
        self.assertEqual([],c["empty"])
        self.assertIsNone(c["occluded"][0]["pelvis_midline"])
        self.assertEqual(2,len(c["two_unmarked"]))
        self.assertTrue(all(x["identity"]=="unknown" for x in c["two_unmarked"]))
