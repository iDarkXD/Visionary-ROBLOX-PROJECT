"""Builds some of the modules, or everything, and takes pictures: shots.py -- modules name:eye:target:lens[:exposure] ...
modules: "build" for the whole, or module names. A lens that starts with o is a drawing without perspective, that many studs wide; s300/20 is a cut: what
there is in the 20 studs under the eye. A name that ends in ! is taken without sun. Points are x,y,z, or r@degrees@z.
OUT, W, H, SAMPLES. NIGHT=1: at night. LAMPS: strength of the lamps. STAGE=0: without the land. SAVE: keeps the model there."""

import importlib
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import base
import emit
import kit
import stage
import things

args = sys.argv[sys.argv.index("--") + 1 :]
store = kit.Store()
k = kit.Kit(store, "Prueba")
base.library(store)
base.dark_lamps(store)
things.props(store)
start = time.time()
for name in args[0].split(",") if args[0] != "build" else ["build"]:
    importlib.import_module(name).build(k)
    print("built", name, round(time.time() - start, 1))
report = emit.emit(store, "Ciudad principal")
report["colliders"] = sum(1 for _ in emit.every_collider(store))
report["lights"] = sum(1 for _ in emit.every_light(store))
report["largest"] = max(sum(len(p.vertices) - 2 for p in m.polygons) for m in {o.data for o in bpy.context.scene.objects if o.type == "MESH"})
print(report, "in", round(time.time() - start, 1))
for m in bpy.data.materials:  # As Roblox: a face is only seen from its front.
    m.use_backface_culling = True
night = os.environ.get("NIGHT", "0") == "1"
emit.add_lights(store, float(os.environ.get("LAMPS", "1")))
sun = stage.sky(night)
if os.environ.get("STAGE", "1") == "1":
    stage.ground(os.environ.get("HOLE", "1") == "1")
    if float(os.environ.get("HAZE", "1")) > 0:
        stage.haze(0.00042 * float(os.environ.get("HAZE", "1")))
if os.environ.get("SAVE"):  # Before the pictures: the camera and the size are of no use there.
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"], compress=True)
emit.setup(int(os.environ.get("W", "1500")), int(os.environ.get("H", "850")), int(os.environ.get("SAMPLES", "20")))
stage.tune()


def point(s):
    if "@" in s:
        r, a, z = (float(v) for v in s.split("@"))
        return r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z
    return tuple(float(v) for v in s.split(","))


for shot in args[1:]:
    name, eye, target, lens, *more = shot.split(":")
    sun.hide_render = name.endswith("!")
    path = os.path.join(os.environ["OUT"], name.strip("!") + ".jpg")
    ortho = deep = None
    if lens[0] == "o":
        ortho = float(lens[1:])
    elif lens[0] == "s":
        ortho, deep = (float(v) for v in lens[1:].split("/"))
    camera = bpy.context.scene.camera
    if deep and not camera:
        camera = bpy.data.objects.new("Cámara", bpy.data.cameras.new("Cámara"))
        bpy.context.scene.collection.objects.link(camera)
        bpy.context.scene.camera = camera
    shoot = emit.shoot
    if deep:  # emit.shoot sets the far limit: it is changed right before the picture.
        def cut(*_):
            bpy.context.scene.camera.data.clip_end = deep
        bpy.app.handlers.render_pre.append(cut)
    shoot(path, point(eye), point(target), 28 if ortho else float(lens), ortho, float(more[0]) if more else 0)
    bpy.app.handlers.render_pre.clear()
    print("shot", name, round(time.time() - start, 1))
