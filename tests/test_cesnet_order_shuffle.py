"""Packet-order perturbations must preserve complete valid tuples and padding."""
import unittest
import numpy as np

from research.reliability_reset.experiments.communication_telemetry.cesnet_order_shuffle import shuffle_packet_events


class OrderShuffleTests(unittest.TestCase):
    def test_valid_tuples_preserved_and_reproducible(self):
        events = np.array([[[1, 10], [2, 20], [3, 30], [0, 0]], [[4, 40], [0, 0], [0, 0], [0, 0]]])
        mask = np.array([[1, 1, 1, 0], [1, 0, 0, 0]], dtype=bool)
        original = events.copy()
        result = shuffle_packet_events(events, mask, np.random.default_rng(12))
        again = shuffle_packet_events(events, mask, np.random.default_rng(12))
        np.testing.assert_array_equal(result, again)
        np.testing.assert_array_equal(events, original)
        self.assertEqual(sorted(map(tuple, result[0, :3])), sorted(map(tuple, original[0, :3])))
        np.testing.assert_array_equal(result[~mask], original[~mask])
