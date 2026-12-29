"""Builds some of the modules, or everything, and takes pictures: shots.py -- modules name:eye:target:lens[:exposure] ...
modules: "make" for the whole camp, or module.function. A name that ends in ! is taken without sun. NIGHT=1: at night. ALERT=1: the zombies have noticed someone. OUT, SAVE, W, H, SAMPLES, LAMPS as in the plant."""

import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import common
import emit
import kit
import stage

args = sys.argv[sys.argv.index("--") + 1 :]
store = kit.Store()
common.library(store)
k = kit.Kit(store, "Prueba")
start = time.time()
for name in args[0].split(","):
    name, _, only = name.partition(".")
    module = importlib.import_module(name)
    (getattr(module, only) if only else module.build)(k, *([stage.height] if name == "make" else []))
    print("built", name, round(time.time() - start, 1))
report = emit.emit(store, "Campamento de los Visionarios")
report["colliders"] = sum(1 for _ in emit.every_collider(store))
report["lights"] = sum(1 for _ in emit.every_light(store))
report["largest"] = max(sum(len(p.vertices) - 2 for p in m.polygons) for m in {o.data for o in bpy.context.scene.objects if o.type == "MESH"})
print(report, "in", round(time.time() - start, 1))
for m in bpy.data.materials:  # As Roblox: a face is only seen from its front.
    m.use_backface_culling = True
if os.environ.get("ZOMBIES"):  # Only for the pictures: those of tools/creatures, standing where the game would put them.
    stage.zombies(store, os.environ["ZOMBIES"])
whole = "make" in args[0]
emit.add_lights(store, float(os.environ.get("LAMPS", "1")))
sun = stage.sky(os.environ.get("NIGHT", "0") == "1")
stage.ground(whole)
if whole:
    stage.forest()
emit.setup(int(os.environ.get("W", "1600")), int(os.environ.get("H", "900")), int(os.environ.get("SAMPLES", "24")))
stage.tune()
for shot in args[1:]:
    name, eye, target, lens, *more = shot.split(":")
    point = lambda s: tuple(float(v) for v in s.split(","))
    sun.hide_render = name.endswith("!")
    ortho = float(lens[1:]) if lens[0] == "o" else None
    emit.shoot(os.path.join(os.environ["OUT"], name.strip("!") + ".jpg"), point(eye), point(target), 28 if ortho else float(lens), ortho, float(more[0]) if more else 0)
    print("shot", name, round(time.time() - start, 1))
if os.environ.get("SAVE"):
    for ob in [o for o in bpy.data.objects if o.name.startswith("LIB_")]:
        mesh = ob.data
        bpy.data.objects.remove(ob)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"], compress=True)
