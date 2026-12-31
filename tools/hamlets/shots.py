"""Builds one of the modules and takes pictures: shots.py -- module name:eye:target:lens[:exposure] ...
A module gives build(k); names after a dot are its arguments: towns.snow. A lens that starts with o is a drawing without perspective, that many studs wide; s300/20 is a cut:
what there is in the 20 studs under the eye. A name that ends in ! is taken without sun. Points are x,y,z.
OUT, W, H, SAMPLES. STAGE: snow, farm, jungle or none. LAMPS. SAVE: keeps the model there. LIST: a file with one picture by line."""

import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
import base
import emit
import kit
import stage

args = sys.argv[sys.argv.index("--") + 1 :]
TOWNS = []
start = time.time()
store = kit.Store()
k = kit.Kit(store, "Prueba")
base.library(store)
print("library", round(time.time() - start, 1))
for name in args[0].split(","):
    mod, *rest = name.split(".")
    made = importlib.import_module(mod).build(k, *rest)
    TOWNS += list(made.values()) if isinstance(made, dict) else [made] if hasattr(made, "homes") else []
    print("built", name, round(time.time() - start, 1))
report = emit.emit(store, os.environ.get("NAME", "Pueblo"))
report["colliders"] = sum(1 for _ in emit.every_collider(store))
report["lights"] = sum(1 for _ in emit.every_light(store))
report["largest"] = max(sum(len(p.vertices) - 2 for p in m.polygons) for m in {o.data for o in bpy.context.scene.objects if o.type == "MESH"})
print(report, "in", round(time.time() - start, 1))
for m in bpy.data.materials:  # As Roblox: a face is only seen from its front.
    m.use_backface_culling = True
emit.add_lights(store, float(os.environ.get("LAMPS", "1")))
where = os.environ.get("STAGE", "none")
sun = stage.sky(where)
stage.land(where, store)
if os.environ.get("SAVE"):
    bpy.context.preferences.filepaths.save_version = 0  # Without a .blend1 beside it
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"], compress=True)
emit.setup(int(os.environ.get("W", "1500")), int(os.environ.get("H", "850")), int(os.environ.get("SAMPLES", "16")))
bpy.context.scene.eevee.volumetric_end = 4000
shots = args[1:]
if os.environ.get("LIST"):
    shots += [s.strip() for s in open(os.environ["LIST"], encoding="utf8") if s.strip() and s[0] != "#"]
point = lambda s: tuple(float(v) for v in s.split(","))


def corner(spec):
    """@zone/room[/corner]: from a corner (0 SW, 1 SE, 2 NE, 3 NW of its plan) of a room to the other one."""
    zone, room, *c = spec[1:].split("/")
    c = int(c[0]) if c else 0
    h, q = next((h, q) for t in TOWNS for z, h, q in t.homes if z == zone and any(r["name"] == room for r in h.rooms))
    r = next(r for r in h.rooms if r["name"] == room)
    x0, y0, x1, y1 = r["box"]
    a = [(x0 + 1.1, y0 + 1.1), (x1 - 1.1, y0 + 1.1), (x1 - 1.1, y1 - 1.1), (x0 + 1.1, y1 - 1.1)]
    z = h.level(r["n"])
    (ax, ay), (bx, by) = a[c], a[(c + 2) % 4]
    at = lambda *p: tuple(float(v) for v in (q.m @ np.array([*p, 1.0]))[:3])
    return at(ax, ay, z + 7.2), at(ax + (bx - ax) * 0.7, ay + (by - ay) * 0.7, z + 2.6)


for shot in shots:
    name, eye, target, lens, *more = shot.split(":")
    if eye[0] == "@":  # name:@Taberna/bar/2::16
        eye, target = corner(eye)
    else:
        eye, target = point(eye), point(target)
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
    if deep:  # emit.shoot sets the far limit: it is changed right before the picture.
        bpy.app.handlers.render_pre.append(lambda *_, d=deep: setattr(bpy.context.scene.camera.data, "clip_end", d))
    emit.shoot(path, eye, target, 28 if ortho else float(lens), ortho, float(more[0]) if more else 0)
    bpy.app.handlers.render_pre.clear()
    print("shot", name, round(time.time() - start, 1))
