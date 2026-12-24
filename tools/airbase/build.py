"""The whole base."""

import barracks
import defenses
import grounds
import hangars
import hq
import perimeter


def build(k):
    grounds.build(k)
    perimeter.build(k)
    hangars.build(k)
    barracks.build(k)
    hq.build(k)
    defenses.build(k)
