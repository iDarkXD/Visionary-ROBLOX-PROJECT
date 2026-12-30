"""Builds some of the modules and takes pictures: view.py -- modules name:eye:target:lens[:exposure] ...
A lens that starts with o is a drawing without perspective, that many studs wide. A name that ends in ! is taken without sun.
A lens as s420/16 is a plan: what there is in the 16 studs under the eye.
OUT: where they go. SAVE: also keeps the model there. AROUND=1: with the land around, that is only for the pictures."""

import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import base
import emit
import field
import kit
import sight

args = sys.argv[sys.argv.index("--") + 1 :]
store = kit.Store()
base.library(store)
k = kit.Kit(store, "Prueba")
start = time.time()
for name in args[0].split(","):
    name, _, only = name.partition(".")
    module = importlib.import_module(name)
    (getattr(module, only) if only else module.build)(k)
    print("built", name, round(time.time() - start, 1))
report = emit.emit(store, "Cantera y mina")
report["rock"] = sum(r.emit(emit.collection("Cantera y mina")) for r in field.Rock.made)
report["colliders"] = sum(1 for _ in emit.every_collider(store))
report["lights"] = sum(1 for _ in emit.every_light(store))
report["largest"] = max(sum(len(p.vertices) - 2 for p in m.polygons) for m in {o.data for o in bpy.context.scene.objects if o.type == "MESH"})
print(report, "in", round(time.time() - start, 1))
emit.add_lights(store, float(os.environ.get("LAMPS", "1")))
if os.environ.get("AROUND", "0") == "1":
    sight.around()
sun = sight.sky()
emit.setup(int(os.environ.get("W", "1500")), int(os.environ.get("H", "850")), int(os.environ.get("SAMPLES", "24")))
sight.tune()
if "water_lake" in str(args[0]) or any(o.name.startswith("Laguna") for o in bpy.data.collections):
    sight.water()
sight.hide()
for shot in args[1:]:
    name, eye, target, lens, *more = shot.split(":")
    point = lambda s: tuple(float(v) for v in s.split(","))
    sight.inside(name.endswith("!"), sun)
    if lens[0] == "s":  # s420/16: a cut from above, 420 studs wide, that shows 16 studs of depth.
        wide, deep = lens[1:].split("/")
        if name.endswith("!"):
            sight.label(next(l for l in (sight.plan.L1, sight.plan.L2, sight.plan.L3) if point(eye)[2] > l), point(eye)[2])
        sight.section(os.path.join(os.environ["OUT"], name.strip("!") + ".jpg"), point(eye), float(wide), float(deep), float(more[0]) if more else 0)
        continue
    ortho = float(lens[1:]) if lens[0] == "o" else None
    emit.shoot(os.path.join(os.environ["OUT"], name.strip("!") + ".jpg"), point(eye), point(target), 28 if ortho else float(lens), ortho, float(more[0]) if more else 0)
    print("shot", name, round(time.time() - start, 1))
if os.environ.get("SAVE"):
    sight.save(os.environ["SAVE"])
