"""Pictures of the Casa 11 in its lot of the main city, whose model is only read: incity.py -- name:eye:target:lens ... Points are those of the city, or @x,y,z of the lot.
CITY: the .blend; REACH: how far from the lot its things are taken. It also says what of the city lies inside of the lot."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
import base
import emit
import kit
import loners
import stage

here = os.path.dirname(os.path.abspath(__file__))
AT, FLOOR = (-389, -803), 0.6  # HOUSE_11 of tools/city/plan.py; it looks to the north
store = kit.Store()
k = kit.Kit(store, "Prueba")
base.library(store)
import furnish
import nature
import ruin
import skin

for p in (skin.leaves, furnish.props, nature.props, ruin.props):
    p(store)
loners.eleven(k.to(*AT, FLOOR, 180))
emit.emit(store, "Casa 11")
emit.add_lights(store, 1)
stage.sky("farm")
mine = [o for o in bpy.context.scene.objects if o.type == "MESH"]
reach = float(os.environ.get("REACH", "420"))
path = os.environ.get("CITY", os.path.join(here, "../../previews/Ciudad_Principal/Ciudad_Principal.blend"))
with bpy.data.libraries.load(os.path.abspath(path), link=True) as (a, b):
    b.collections = [c for c in a.collections if c != "Collection"]
n = 0
seen = set()
for c in b.collections:
    for o in c.objects:
        if o.type != "MESH" or o.name in seen:
            continue
        seen.add(o.name)
        q = [o.matrix_basis @ Vector(v) for v in o.bound_box]
        lo, hi = [min(v[i] for v in q) for i in range(3)], [max(v[i] for v in q) for i in range(3)]
        if lo[2] < -40 or lo[0] > AT[0] + reach or hi[0] < AT[0] - reach or lo[1] > AT[1] + reach or hi[1] < AT[1] - reach:
            continue
        bpy.context.scene.collection.objects.link(o)
        n += 1
        if hi[2] > FLOOR + 0.3 and hi[0] - lo[0] < 60 and lo[0] < AT[0] + 45 and hi[0] > AT[0] - 45 and lo[1] < AT[1] + 56 and hi[1] > AT[1] - 45:
            print("IN THE LOT", o.name, "model x", round(AT[0] - hi[0], 1), round(AT[0] - lo[0], 1), "y", round(AT[1] - hi[1], 1), round(AT[1] - lo[1], 1), "z", round(lo[2], 1), round(hi[2], 1))
print("taken from the city", n)
emit.setup(int(os.environ.get("W", "1200")), int(os.environ.get("H", "760")), int(os.environ.get("SAMPLES", "16")))
bpy.context.scene.eevee.volumetric_end = 4000


def point(s):
    if s[0] == "@":
        x, y, z = (float(v) for v in s[1:].split(","))
        return AT[0] - x, AT[1] - y, z + FLOOR
    return tuple(float(v) for v in s.split(","))


for shot in sys.argv[sys.argv.index("--") + 1 :]:
    name, eye, target, lens = shot.split(":")
    wide = float(lens[1:]) if lens[0] == "o" else None
    emit.shoot(os.path.join(os.environ["OUT"], name + ".jpg"), point(eye), point(target), 28 if wide else float(lens), wide, 0)
    print("shot", name)
