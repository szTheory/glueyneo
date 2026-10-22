"""Original synthetic specified-oracle cases; no media or emulator goldens."""
import unittest
from probe import Anchor, allocation_delta, associate, movement_window_failure


class AssociationTests(unittest.TestCase):
    def test_stationary_animation_does_not_move_allocation_anchor(self):
        first = {(10, 10), (11, 10), (11, 11)}
        animated = {(12, 9), (13, 9), (13, 10), (14, 10)}
        anchor = Anchor(7, 8, 16)
        a = associate(first, dict.fromkeys(first, anchor))
        b = associate(animated, dict.fromkeys(animated, anchor))
        self.assertEqual(allocation_delta(a, b), (0, 0))

    def test_translated_and_facing_changed_shape_preserves_specified_anchor_delta(self):
        first = {(10, 10), (11, 10), (11, 11)}
        second = {(22, 9), (21, 9), (21, 10), (20, 10)}
        self.assertEqual(allocation_delta(
            associate(first, dict.fromkeys(first, Anchor(7, 8, 16))),
            associate(second, dict.fromkeys(second, Anchor(7, 18, 16)))), (10, 0))

    def test_missing_fixed_backdrop_or_multi_chain_support_rejects(self):
        for points, owners in [
            (set(), {}), ({(1, 1)}, {}), ({(1, 1)}, {(1, 1): None}),
            ({(1, 1), (2, 1)}, {(1, 1): Anchor(7, 8, 16),
                               (2, 1): Anchor(8, 24, 16)}),
        ]:
            self.assertIsNone(associate(points, owners))

    def test_projectile_overlap_or_distinct_anchor_within_one_chain_rejects(self):
        points = {(1, 1), (2, 1)}
        self.assertIsNone(associate(points, {
            (1, 1): Anchor(7, 8, 16), (2, 1): Anchor(7, 9, 16)}))

    def test_allocation_change_rejects_instead_of_nearest_neighbor_guess(self):
        self.assertIsNone(allocation_delta(Anchor(7, 8, 16), Anchor(8, 18, 16)))

    def test_nine_bit_wrap_and_half_period_ambiguity(self):
        for before, after, expected in [(511, 0, 1), (0, 511, -1),
                                         (0, 255, 255), (0, 256, None),
                                         (0, 257, -255), (0, 0, 0)]:
            result = allocation_delta(Anchor(7, before, 16), Anchor(7, after, 16))
            self.assertEqual(result, None if expected is None else (expected, 0))

    def test_invalid_descriptor_bounds_reject(self):
        for bad in [Anchor(-1, 0, 0), Anchor(381, 0, 0), Anchor(0, -1, 0),
                    Anchor(0, 512, 0), Anchor(0, 0, -1), Anchor(0, 0, 512)]:
            self.assertIsNone(associate({(1, 1)}, {(1, 1): bad}))

    def test_semantic_reuse_counterexample_is_not_detectable_from_ownership(self):
        # Two worlds produce identical probe inputs: the same actor moved, or
        # the slot was recycled to a different actor with the selected color.
        # A positive allocation result is explicitly NOT semantic identity.
        selected = {(20, 10), (21, 10)}
        moved_actor = dict.fromkeys(selected, Anchor(7, 18, 16))
        recycled_actor = dict.fromkeys(selected, Anchor(7, 18, 16))
        self.assertEqual(associate(selected, moved_actor), associate(selected, recycled_actor))
        self.assertEqual(allocation_delta(Anchor(7, 8, 16),
                                          associate(selected, recycled_actor)), (10, 0))

    def test_animation_compensated_placement_counterexample_is_not_semantic_motion(self):
        # An art-offset change compensates a descriptor's +2 placement change.
        # The visible selected pixels stay put, yet the raw anchor moves. No
        # hardware placement rule guarantees a title's semantic pivot convention.
        selected = {(20, 10), (21, 10)}
        first = associate(selected, dict.fromkeys(selected, Anchor(7, 16, 16)))
        compensated = associate(selected, dict.fromkeys(selected, Anchor(7, 18, 16)))
        self.assertEqual(allocation_delta(first, compensated), (2, 0))


class MovementWindowTests(unittest.TestCase):
    def test_requires_every_cross_frame_combination_not_only_equal_frame_pairs(self):
        a, b = {0: (10, 0), 1: (20, 0)}, {0: (11, 0), 1: (21, 0)}
        self.assertIsNone(movement_window_failure([(a, b)], 0, 0, 2, 3))
        self.assertIsNone(movement_window_failure([(a, b)], 1, 0, 2, 3))
        self.assertEqual(movement_window_failure([(a, b)], 0, 1, 2, 3), 'paired_tolerance')

    def test_missing_or_ambiguous_frame_inside_window_rejects(self):
        for a in [{0: (10, 0)}, {0: (10, 0), 1: None}]:
            self.assertEqual(movement_window_failure([(a, {0: (11, 0), 1: (11, 0)})],
                                                     0, 1, 2, 3), 'ambiguous_or_low_overlap')

    def test_all_recorded_histories_must_qualify(self):
        passing = ({0: (10, 0)}, {0: (11, 0)})
        failed = ({0: None}, {0: (11, 0)})
        self.assertEqual(movement_window_failure([passing, failed], 0, 0, 2, 3),
                         'ambiguous_or_low_overlap')

    def test_minimum_displacement_and_tolerance_boundary_neighbors(self):
        for dx, expected in [(1, 'insufficient_movement'), (2, None), (3, None)]:
            self.assertEqual(movement_window_failure([({0: (dx, 0)}, {0: (2, 0)})],
                                                     0, 0, 2, 3), expected)
        for error, expected in [(2, None), (3, None), (4, 'paired_tolerance')]:
            self.assertEqual(movement_window_failure([({0: (10, 0)}, {0: (10 + error, 0)})],
                                                     0, 0, 2, 3), expected)

    def test_no_vacuous_empty_history_or_negative_window_pass(self):
        self.assertIsNotNone(movement_window_failure([], 0, 0, 2, 3))
        self.assertIsNotNone(movement_window_failure([({}, {})], 0, -1, 2, 3))


if __name__ == '__main__':
    unittest.main()
