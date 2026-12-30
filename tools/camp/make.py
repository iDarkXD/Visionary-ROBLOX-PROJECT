"""The whole camp of the Visionaries."""

import numpy as np

import alarms
import chests
import chief
import common  # noqa: F401
import gear
import layout
import palisade
import tents
import vehicles
import yard


def build(k, rise=lambda x, y: 0.0):
    """rise: how high the ground is around, for what is outside."""
    vehicles.props(k.store)
    gear.props(k.store)
    chests.props(k.store)
    palisade.build(k)
    for i, (x, y, yaw, how) in enumerate(layout.TENTS):
        tents.tent(k.of(f"Campamento tienda {i + 1:02d}").to(x, y, 0, yaw), np.random.default_rng(100 + i), **how)
    x, y, yaw = layout.LEADER
    chief.leader(k.of("Campamento tienda del líder").to(x, y, 0, yaw), np.random.default_rng(8))
    yard.build(k)
    alarms.build(k, rise)
