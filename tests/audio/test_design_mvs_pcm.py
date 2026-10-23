#!/usr/bin/env python3
"""Independent mathematical checks for the native MVS PCM design."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY / "tools/audio"))

import design_mvs_pcm as design


class MvsPcmDesignTests(unittest.TestCase):
    def test_derived_filter_bank_matches_owned_q30_coefficients(self) -> None:
        expected = design.derive_q30_bank()
        actual = design.read_runtime_q30_bank()
        self.assertEqual(len(expected), 12)
        self.assertTrue(all(len(phase) == 80 for phase in expected))
        self.assertEqual(expected, actual)

    def test_selected_80_tap_candidate_meets_frozen_response_contract(self) -> None:
        selected = design.evaluate_candidate(80)
        self.assertLessEqual(selected["passband_deviation_db"], 1.0)
        self.assertGreaterEqual(selected["stopband_rejection_db"], 40.0)
        self.assertEqual(selected["macs_per_stereo_frame"], 160)
        shorter = design.evaluate_candidate(48)
        self.assertFalse(
            shorter["passband_deviation_db"] <= 1.0
            and shorter["stopband_rejection_db"] >= 40.0
        )

    def test_rational_count_and_ties_away_channel_mix(self) -> None:
        self.assertEqual(design.output_frame_count(500_000), 48_000)
        self.assertEqual(design.output_frame_count(125), 12)
        self.assertEqual(design.mix_channels(10_000, -10_000, 4_000), (6_000, -4_000))
        self.assertEqual(design.mix_channels(1, -1, 0), (1, -1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
