"""Builds some of the modules and takes pictures: view.py -- modules name:eye:target:lens[:exposure] ...
A name that ends in ! is taken without sun. FLOOR=1 puts a plain floor, for a module alone."""

import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import base  # noqa: F401
import emit
import kit
import mats
import parts

args = sys.argv[sys.argv.index("--") + 1 :]
store = kit.Store()
base.library(store)
k = kit.Kit(store, "Prueba")
start = time.time()
for name in args[0].split(","):
    name, _, only = name.partition(".")
    module = importlib.import_module(name)
    (getattr(module, only) if only else module.build)(k)
print("built", round(time.time() - start, 1))
report = emit.emit(store, "Central nuclear")
report["colliders"] = sum(1 for _ in emit.every_collider(store))
report["lights"] = sum(1 for _ in emit.every_light(store))
report["largest"] = max(sum(len(p.vertices) - 2 for p in m.polygons) for m in {o.data for o in bpy.context.scene.objects if o.type == "MESH"})
print(report, "in", round(time.time() - start, 1))
if os.environ.get("FLOOR", "0") == "1":
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -0.05))
    bpy.context.object.data.materials.append(mats.get("yard"))
    for loop in bpy.context.object.data.uv_layers[0].data:
        loop.uv *= 200
emit.add_lights(store, float(os.environ.get("LAMPS", "1")))
import weather

if os.environ.get("AROUND", "0") == "1":
    weather.around()

sun = weather.sky()
if os.environ.get("STEAM", "0") == "1":
    weather.steam(store)
emit.setup(int(os.environ.get("W", "1500")), int(os.environ.get("H", "850")), int(os.environ.get("SAMPLES", "20")))
weather.tune()
for shot in args[1:]:
    name, eye, target, lens, *more = shot.split(":")
    point = lambda s: tuple(float(v) for v in s.split(","))
    sun.hide_render = name.endswith("!")
    ortho = float(lens[1:]) if lens[0] == "o" else None
    emit.shoot(os.path.join(os.environ["OUT"], name.strip("!") + ".jpg"), point(eye), point(target), 28 if ortho else float(lens), ortho, float(more[0]) if more else 0)
    print("shot", name, round(time.time() - start, 1))
if os.environ.get("SAVE"):
    for ob in [o for o in bpy.data.objects if o.name.startswith("LIB_")]:  # What the library was made from: it is in no scene.
        mesh = ob.data
        bpy.data.objects.remove(ob)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"], compress=True)
