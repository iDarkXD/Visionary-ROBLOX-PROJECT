"""The whole plant. What is in plan.py and not here is still to be built."""

import aftermath
import camp
import canal
import details
import fences
import houses
import land
import mainbuilding
import military
import outdoors
import reactors
import response
import towers


def build(k):
    land.build(k)
    fences.build(k)
    towers.build(k)
    reactors.build(k)
    mainbuilding.build(k)
    canal.build(k)
    military.build(k)
    response.build(k)
    camp.build(k)
    houses.build(k)
    outdoors.build(k)
    houses.age(k)
    aftermath.build(k)
    details.settle(k.store)
