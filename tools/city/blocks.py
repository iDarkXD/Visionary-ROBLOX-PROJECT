"""To Blender, as emit.emit() does, but the blocks that are the same share one mesh: a tower repeats its floors, and Roblox gets each one once."""

import hashlib

import bpy
import numpy as np
from mathutils import Matrix, Vector

import base  # noqa: F401
import emit
import kit


def emit_shared(store, root):
    emit.join_small(store)
    import mats
    bad = {m for z in store.solids.values() for m in z if m not in mats.TABLE and m not in mats.GLOW} | {m for p in store.props.values() for m in p["solids"] if m not in mats.TABLE and m not in mats.GLOW}
    bad = {m for m in bad if not m.startswith("pic_")}
    if bad:
        raise SystemExit("There are no materials called " + ", ".join(sorted(bad)))
    top = emit.collection(root)
    report = {"objects": 0, "meshes": 0, "triangles": 0, "drawn": 0}
    seen = {}
    for zone in sorted(store.solids):
        where = emit.collection(zone, top)
        for mat in sorted(store.solids[zone]):
            for i, group in enumerate(kit.split(store.solids[zone][mat])):
                pts = np.vstack([g[1] for g in group])
                middle = (pts.min(0) + pts.max(0)) / 2
                key = hashlib.md5()
                key.update(mat.encode())
                key.update((np.round((pts - middle) * 50) + 0.0).astype(np.int32).tobytes())
                key.update(np.array([v for g in group for f in g[2] for v in f], np.int32).tobytes())
                key = key.hexdigest()
                if key not in seen:
                    name = f"{zone} {mat}" + (f" {i + 1}" if i else "")
                    mesh = kit.make_mesh(name, group, mat)
                    mesh.transform(Matrix.Translation(Vector((-middle).tolist())))
                    seen[key] = mesh, sum(len(p.vertices) - 2 for p in mesh.polygons)
                    report["meshes"] += 1
                    report["triangles"] += seen[key][1]
                mesh, tris = seen[key]
                ob = bpy.data.objects.new(f"{zone} {mat}" + (f" {i + 1}" if i else ""), mesh)
                ob.location = Vector(middle.tolist())
                ob["zone"], ob["alias"] = zone, mat
                where.objects.link(ob)
                report["objects"] += 1
                report["drawn"] += tris
    solids, store.solids = store.solids, {}
    store.instances, rest = store.instances, None
    joined = store.joined
    more = emit.emit(store, root)  # The props; join_small finds nothing new.
    store.solids, store.joined = solids, joined if rest is None else joined
    return {a: report[a] + more[a] for a in report}
