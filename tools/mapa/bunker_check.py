"""Puts the packs of bunker_pack.py together again and compares them with the .blend: blender -b Bunker.blend --python bunker_check.py -- exporter.py folder cuts"""

import collections
import glob
import importlib.util
import json
import os
import sys

import bpy
import numpy as np

exporter, folder, cuts = sys.argv[sys.argv.index("--") + 1 :]
spec = importlib.util.spec_from_file_location("nv", exporter)
nv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nv)
for ob in bpy.data.objects:
    bevel = ob.modifiers.get("Bisel")
    if bevel:
        bevel.show_viewport = int(cuts) > 0
        bevel.segments = max(int(cuts), 1)
data = json.load(open(os.path.join(folder, "bunker.json"), encoding="utf-8"))
graph = bpy.context.evaluated_depsgraph_get()
R = nv.TO_ROBLOX


def place(f, p):
    return p @ np.array(f[3:]).reshape(3, 3).T + np.array(f[:3])


was = {}
for key, room in nv.rooms().items():
    meshes, items, mine, made = nv.collect(room, graph)
    some = []
    for item in items:
        for name in item.get("n", ()):
            p = place(item["f"], made[name][0] @ R.T)
            look = {k: v for k, v in meshes[name].items() if k in "mvkt"}
            some.append((len(made[name][1]), json.dumps(look, sort_keys=True), *p.min(0), *p.max(0)))
    was[key] = some
solids = {}
for path in sorted(glob.glob(os.path.join(folder, "*.fbx"))):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    for ob in set(bpy.data.objects) - before:
        p = np.empty(len(ob.data.vertices) * 3)
        ob.data.vertices.foreach_get("co", p)
        p = p.reshape(-1, 3)  # The points of the file are already with the axes of Roblox.
        solids[ob.name] = (p, sum(len(q.vertices) - 2 for q in ob.data.polygons))
        mesh = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(mesh)
print("MALLAS", len(solids), "de", len(data["meshes"]), "mayor", max(q[1] for q in solids.values()))
bad = total = 0
worst = 0
for key, room in data["rooms"].items():
    now = collections.defaultdict(list)
    for item in room["items"]:
        for name, look in item.get("n", ()):
            p = place(item["f"], solids[name][0])
            now[solids[name][1], json.dumps(data["looks"][look], sort_keys=True)].append((*p.min(0), *p.max(0)))
    now = {k: np.array(v) for k, v in now.items()}
    for n, look, *box in was[key]:
        total += 1
        far = np.abs(now[n, look] - box).max(1).min() if (n, look) in now else 99
        worst = max(worst, far if far < 99 else 0)
        bad += far > 0.05
    assert sum(map(len, now.values())) == len(was[key]), key
print("COMPARADAS", total, "mal", bad, "mayor error", round(float(worst), 4))
