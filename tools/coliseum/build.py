"""The whole coliseum."""

import arena
import crown
import facade
import hall
import outside
import ruin
import stands
import wrecks


def build(k):
    wrecks.props(k.store)
    for part in (facade, stands, hall, crown, outside, arena, ruin):
        part.build(k)
