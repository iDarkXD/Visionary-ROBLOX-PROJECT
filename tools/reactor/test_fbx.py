"""Reads back the files of export.py and compares each mesh with that of the model: test_fbx.py -- folder"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import base
import build
import emit
import kit

OUT = sys.argv[sys.argv.index("--") + 1]
numbers = json.load(open(os.path.join(OUT, "numeros.json"), encoding="utf-8"))
store = kit.Store()
base.library(store)
build.build(kit.Kit(store, "Planta"))
emit.emit(store, "Central nuclear")


def corners(mesh, m=None):
    """The place and the texture of each corner of each face."""
    v = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    if m is not None:
        v = v @ m[:3, :3].T + m[:3, 3]
    loops = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    uv = np.zeros(len(mesh.loops) * 2)
    if mesh.uv_layers:
        mesh.uv_layers[0].data.foreach_get("uv", uv)
    return v[loops], uv.reshape(-1, 2), len(mesh.polygons)


worst = worst_uv = 0
seen, bad = set(), []
for file, (count, triangles, _) in numbers["files"].items():
    old = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, "mallas", file))
    new = [ob for ob in bpy.data.objects if ob not in old]
    total = 0
    for ob in new:
        mine = bpy.data.meshes.get(numbers["names"].get(ob.name, ""))
        if ob.type != "MESH" or mine is None or ob.name in seen or len(ob.data.materials) != 1:
            bad.append((file, ob.name))
            continue
        seen.add(ob.name)
        a, b = corners(ob.data, np.array(ob.matrix_world)), corners(mine)
        if a[0].shape != b[0].shape or a[2] != b[2]:
            bad.append((file, ob.name, a[0].shape, b[0].shape))
            continue
        far, away = abs(a[0] - b[0]).max(), abs(a[1] - b[1]).max()
        worst, worst_uv = max(worst, far), max(worst_uv, away)
        if far > 0.01 or away > 0.01:
            bad.append((file, ob.name, mine.name, far, away))
        ob.data.calc_loop_triangles()
        total += len(ob.data.loop_triangles)
    if len(new) != count or total != triangles:
        bad.append((file, "count", len(new), count, total, triangles))
    for ob in new:
        mesh = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(mesh)
print(f"{len(numbers['files'])} files, {len(seen)} meshes of {numbers['meshes']}; the worst corner is {worst:.5f} studs away, and its texture {worst_uv:.5f}")
print("WRONG", len(bad), *bad[:20], sep="\n  ")
