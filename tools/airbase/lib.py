"""What is reused of the bunker: its vehicles and its interactive props, each as a prop of the kit.

VISIONARY_LIB is a folder with vehicles.blend and furniture.blend, whose objects are called LIB_<name>. They are made
from the files of the bunker by harvest_vehicles.py and harvest_props.py.
"""

import os
from collections import defaultdict

import bpy
import numpy as np

import kit
import mats
from brackets import TIES

FOLDER = os.environ.get("VISIONARY_LIB", "")
# Those that the game opens: Studio clones them from InteractiveProps, so their meshes are not exported again.
INTERACTIVE = {"Locker", "WeaponCabinet", "VendingMachine", "FilingCabinet", "ToolCart", "MilitaryCrate", "WoodenCrate", "AmmoBox", "WallMedkit", "Chair", "Bench", "Sofa", "KeypadPost", "Lever", "Console", "LaunchPanel", "KeypadWall", "BigConsole"}
# Materials of the bunker that the base does not use: see mats.PLAIN.
SWAP = {"CobrePatina": "copper", "MallaTitanio_Negra": "mesh", "RejillaMetalica_Galvanizada": "grate", "RejillaMetalica_Negra": "grate_dark"}
_objects = {}
# The files of the bunker call some by the name of a real weapon: Roblox does not see those.
NAMES = {"Ciws": "Hailguard", "Patriot": "Skyward", "Mrap": "Escort"}


def _neutral(name):
    kind, _, rest = name.partition("_")
    return NAMES.get(kind, kind) + (_ + rest)


def _open(file):
    path = os.path.join(FOLDER, file)
    with bpy.data.libraries.load(path, link=False) as (source, target):
        target.objects = [n for n in source.objects if n.startswith("LIB_")]
    from mathutils import Matrix

    for o in target.objects:  # On the floor, for nothing to float.
        o.data.transform(Matrix.Translation((0, 0, -min(v.co.z for v in o.data.vertices))))
        o.data.update()
    return {_neutral(o.name[4:].split(".")[0]): o for o in target.objects}


def _no_cross(b):
    """The wall medkit of the bunker had a red cross, that is a protected emblem: of its two bars only the one that lies
    is left, as a green label. Gives its material."""
    import bmesh

    left = set(b.verts)
    while left:
        some, new = set(), [left.pop()]
        while new:
            v = new.pop()
            some.add(v)
            near = {e.other_vert(v) for e in v.link_edges} - some
            new += near
            left -= near
        if max(v.co.y for v in some) < -0.45:  # On the door.
            if max(v.co.z for v in some) - min(v.co.z for v in some) > 1:
                bmesh.ops.delete(b, geom=list(some), context="VERTS")
            else:
                for v in some:
                    v.co.y -= 0.03
    return mats.get("first_aid")


def _pieces(ob):
    """One mesh for each material of an object."""
    mesh = ob.data
    index = np.empty(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("material_index", index)
    out = []
    for i in np.unique(index):
        material = mesh.materials[i]
        if material is None:
            continue
        new = next((v for q, v in SWAP.items() if material.name.startswith(q)), None)
        if new:
            material = mats.get(new)
        one = mesh.copy()
        import bmesh

        b = bmesh.new()
        b.from_mesh(one)
        bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != i], context="FACES")
        for f in b.faces:
            f.material_index = 0
        if ob.name == "LIB_WallMedkit" and "B3261E" in material.name:
            material = _no_cross(b)
        b.to_mesh(one)
        b.free()
        one.materials.clear()
        one.materials.append(material)
        one.name = f"{_neutral(ob.name[4:])} {i + 1}"
        out.append((material.name, one))
    return out


def _boxes(mesh, cell):
    """Blocks around a mesh, by columns of a grid."""
    mesh.calc_loop_triangles()
    p = np.array([v.co for v in mesh.vertices])
    t = np.array([l.vertices[:] for l in mesh.loop_triangles])
    a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]
    cloud = [p]
    rng = np.random.default_rng(1)
    for _ in range(12):
        u, v = rng.random((2, len(t), 1))
        flip = u + v > 1
        u, v = np.where(flip, 1 - u, u), np.where(flip, 1 - v, v)
        cloud.append(a + (b - a) * u + (c - a) * v)
    p = np.vstack(cloud)
    low, high = p.min(0), p.max(0)
    n = np.maximum(1, np.round((high - low)[:2] / cell)).astype(int)
    step = (high - low)[:2] / n
    where = np.minimum(((p[:, :2] - low[:2]) / step).astype(int), n - 1)
    out = []
    for i in range(n[0]):
        for j in range(n[1]):
            q = p[(where[:, 0] == i) & (where[:, 1] == j)]
            if len(q) < 12:
                continue
            s, e = q.min(0), q.max(0)
            if min(e - s) < 0.3 and max(e - s) < 2:
                continue
            out.append((s, np.maximum(e, s + 0.2)))
    return out


def load(store, *names):
    """Puts in the store those that are asked for."""
    if not _objects:
        for file in ("vehicles.blend", "furniture.blend"):
            _objects.update(_open(file))
    for name in names:
        if name in store.props:
            continue
        ob = _objects[name]
        size = max(ob.data.vertices[0].co.length, *[abs(c) for v in ob.bound_box for c in v[:2]]) * 2
        cell = 40 if name in INTERACTIVE else 7 if size < 60 else 11
        entry = {"solids": defaultdict(list), "colliders": [], "lights": [], "meshes": _pieces(ob)}
        for s, e in _boxes(ob.data, cell):
            entry["colliders"].append(((s + e) / 2, np.eye(3), e - s))
        if name in INTERACTIVE:
            entry["interactive"] = name
        store.props[name] = entry
        g = kit.Kit(store, None, None, entry).ghost()
        for a, b in TIES.get(name, ()):
            a, b = np.array(a), np.array(b)
            far = np.linalg.norm(b - a)
            e = (b - a) / max(far, 1e-6) * 0.1
            g.rod("steel_dark", a - e, b + e, 0.11 if far > 0.2 else 0.07, sides=6)
