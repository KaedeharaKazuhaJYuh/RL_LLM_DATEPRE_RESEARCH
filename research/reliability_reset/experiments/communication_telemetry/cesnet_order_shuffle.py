"""Reorder whole valid packet tuples, preserving padded positions and their mask."""
import numpy as np


def shuffle_packet_events(events, mask, rng):
    keys = rng.random(mask.shape)
    keys[~mask] = 2.0
    order = np.argsort(keys, axis=1, kind='stable')
    return np.take_along_axis(events, order[:, :, None], axis=1)
