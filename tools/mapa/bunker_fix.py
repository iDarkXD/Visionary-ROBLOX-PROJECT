"""Changes in Visionary_Bunker.blend, and in the loose pieces, what the moderation of Roblox could mistake once each
material goes up as a mesh of its own: blender -b file.blend --python bunker_fix.py -- new.blend

- Parts of an object with the same look are one mesh. Alone, the bars of the doors were crosses with bent arms.
- The rings of the missile tubes are of the metal of their tubes. Alone, they were linked rings.
- The wheels and the propellers with three arms inside a ring have five.
- The beam that crosses another in the lift of the Genesis laboratory is an object of its own.
- No name of a real weapon.
"""

import re
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
NAMES = {"Ciws": "Hailguard", "Mrap": "Escort", "Patriot": "Skyward"}


def look(m):
    return tuple(str(m.get("roblox_" + k)) for k in ("material", "variant", "color", "transparency", "keep")) if m and "roblox_material" in m else (m.name if m else None)


def slots(me):
    s = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", s)
    return s


def join_same(me):
    seen = [look(m) for m in me.materials]
    to = np.array([seen.index(q) for q in seen], np.int32)
    if len(to) < 2 or (to == np.arange(len(to))).all():
        return False
    s = slots(me)
    new = to[np.minimum(s, len(to) - 1)]
    me.polygons.foreach_set("material_index", new)
    me.update()
    return bool((new != s).any())


def islands(b):
    left, out = set(b.verts), []
    while left:
        some, new = set(), [left.pop()]
        while new:
            v = new.pop()
            some.add(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in left:
                    left.discard(w)
                    new.append(w)
        out.append(list(some))
    return out


def shape(verts):
    q = np.array([v.co for v in verts])
    c = (q.max(0) + q.min(0)) / 2 if len(q) < 8 else q.mean(0)
    _, d, v = np.linalg.svd(q - q.mean(0), full_matrices=False)
    r = np.linalg.norm((q - q.mean(0)) @ v[:2].T, axis=1)
    return q, q.mean(0), d, v, r


def five_arms(me):
    """Of each ring with three arms from its centre, one of them five times."""
    b = bmesh.new()
    b.from_mesh(me)
    rings, bars = [], []
    for some in islands(b):
        q, c, d, v, r = shape(some)
        tall = np.ptp((q - c) @ v[2])
        if len(q) >= 24 and r.min() > 0.55 * r.max() and d[1] > 0.9 * d[0] and tall < 0.5 * r.max():
            rings.append((c, v[2], r.max(), some))
        elif len(q) >= 8:
            bars.append((c, v[0], np.ptp((q - c) @ v[0]), some))
    n = 0
    for c, axis, r, ring in rings:
        slot = ring[0].link_faces[0].material_index
        arms = [q for q in bars if q[3][0].is_valid and q[3][0].link_faces[0].material_index == slot and np.linalg.norm(q[0] - c) < r and abs(q[1] @ axis) < 0.25 and abs((q[0] - c) @ axis) < 0.3 * r and 0.8 * r < q[2] < 0.95 * r]
        if len(arms) != 3:
            continue
        one = arms[0][3]
        faces = list({f for v in one for f in v.link_faces})
        for i in range(1, 5):
            new = bmesh.ops.duplicate(b, geom=one + list({e for f in faces for e in f.edges}) + faces)["geom"]
            turn = Matrix.Rotation(2 * np.pi * i / 5, 3, Vector(axis))
            bmesh.ops.rotate(b, cent=Vector(c), matrix=turn, verts=[g for g in new if isinstance(g, bmesh.types.BMVert)])
        for q in arms[1:]:
            bmesh.ops.delete(b, geom=q[3], context="VERTS")
        n += 1
    if n:
        b.to_mesh(me)
        me.update()
    b.free()
    return n


def rings_to_tube(ob):
    me = ob.data
    names = [m.name if m else "" for m in me.materials]
    iron = next(i for i, m in enumerate(names) if m.startswith("HierroFundido_Negro"))
    zinc = [i for i, m in enumerate(names) if m.startswith("AceroGalvanizado")]
    s = slots(me)
    here = np.isin(s, zinc)
    s[here] = iron
    me.polygons.foreach_set("material_index", s)
    me.update()
    return bool(here.any())


def part_cross(ob):
    """The beam that lies along x, apart from the one that lies along y."""
    me = ob.data
    b = bmesh.new()
    b.from_mesh(me)
    every = islands(b)
    size = lambda q: np.ptp(np.array([v.co for v in q]), axis=0)
    middle = lambda q: (np.array([v.co for v in q]).max(0) + np.array([v.co for v in q]).min(0)) / 2
    long = max(every, key=lambda q: size(q)[1])
    cross = max(every, key=lambda q: size(q)[0])
    print("cruz", size(long).round(1), size(cross).round(1), len(every))
    if long is cross or size(cross)[0] < 8:
        b.free()
        return False
    wide, deep = size(long)[0] / 2 + 0.6, size(cross)[1] / 2 + 0.8
    x, y = middle(long)[0], middle(cross)[1]
    mine = [q for q in every if q is cross or (q is not long and abs(middle(q)[0] - x) > wide and abs(middle(q)[1] - y) < deep)]
    index = [v.index for q in mine for v in q]
    b.verts.ensure_lookup_table()
    other = me.copy()
    c = bmesh.new()
    c.from_mesh(me)
    c.verts.ensure_lookup_table()
    keep = set(index)
    bmesh.ops.delete(c, geom=[v for v in c.verts if v.index not in keep], context="VERTS")
    c.to_mesh(other)
    c.free()
    bmesh.ops.delete(b, geom=[b.verts[i] for i in index], context="VERTS")
    b.to_mesh(me)
    b.free()
    new = ob.copy()
    new.data = other
    new.name = other.name = ob.name + " cross"
    for key in ("nv_pieces", "nv_home"):  # It takes the place of no piece: the first one does.
        if key in new:
            del new[key]
    for c in ob.users_collection:
        c.objects.link(new)
    return True


def main():
    done = dict(same=0, arms=0, rings=0, cross=0, names=0)
    for ob in list(bpy.data.objects):
        if ob.type == "MESH" and ob.name == "GenesisLift Car Genesis B27":
            done["cross"] += part_cross(ob)
    for me in list(bpy.data.meshes):
        if re.match(r"(Accelerator|Drone)\b", me.name):
            done["arms"] += five_arms(me)
    seen = set()
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith("Interceptor") and ob.data.name not in seen:
            seen.add(ob.data.name)
            if any(m and m.name.startswith("HierroFundido_Negro") for m in ob.data.materials):
                done["rings"] += rings_to_tube(ob)
    for me in bpy.data.meshes:
        done["same"] += join_same(me)
    for kind in (bpy.data.objects, bpy.data.meshes, bpy.data.collections):
        for one in list(kind):
            new = re.sub("|".join(NAMES), lambda m: NAMES[m[0]], one.name)
            if new != one.name:
                one.name = new
                done["names"] += 1
    print("HECHO", done)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)


main()
