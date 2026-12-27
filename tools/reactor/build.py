"""The whole plant. What is in plan.py and not here is still to be built."""

import aftermath
import camp
import canal
import details
import fences
import gates
import houses
import lake
import land
import mainbuilding
import military
import outdoors
import pumps
import reactors
import remedy
import response
import ruinhall
import steady
import towers


def build(k):
    land.build(k)
    fences.build(k)
    towers.build(k)
    reactors.build(k)
    mainbuilding.build(k)
    ruinhall.build(k)
    canal.build(k)
    lake.build(k)
    military.build(k)
    response.build(k)
    camp.build(k)
    houses.build(k)
    outdoors.build(k)
    pumps.build(k)
    gates.build(k)
    houses.age(k)
    aftermath.build(k)
    steady.tie(k.store)
    details.settle(k.store)
    remedy.build(k)
