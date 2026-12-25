"""The whole plant. What is in plan.py and not here is still to be built."""

import aftermath
import canal
import fences
import land
import mainbuilding
import military
import reactors
import towers


def build(k):
    land.build(k)
    fences.build(k)
    towers.build(k)
    reactors.build(k)
    mainbuilding.build(k)
    canal.build(k)
    military.build(k)
    aftermath.build(k)
