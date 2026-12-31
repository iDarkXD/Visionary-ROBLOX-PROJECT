"""To Blender, as emit.emit() does, but lighter: what is small goes to the palettes (see palette.py), and the blocks that are the same share one mesh. A tower
repeats its floors and a suburb its houses, and Roblox gets each one once. store.frames has the place and turn of the zones that are the same turned."""

import hashlib
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import base  # noqa: F401
import emit
import kit
import palette


def emit_shared(store, root):
    emit.join_small(store)
    import mats
    bad = {m for z in store.solids.values() for m in z if m not in mats.TABLE and m not in mats.GLOW} | {m for p in store.props.values() for m in p["solids"] if m not in mats.TABLE and m not in mats.GLOW}
    bad = {m for m in bad if not m.startswith("pic_")}
    if bad:
        raise SystemExit("There are no materials called " + ", ".join(sorted(bad)))
    light = os.environ.get("PALETTE", "1") == "1"
    if light:
        palette.materials()
    top = emit.collection(root)
    report = {"objects": 0, "meshes": 0, "triangles": 0, "drawn": 0}
    seen, frames = {}, getattr(store, "frames", {})
    for zone in sorted(store.solids):
        where = emit.collection(zone, top)
        frame = frames.get(zone)
        back = np.linalg.inv(frame) if frame is not None else None
        solids = palette.sort(store.solids[zone]) if light else store.solids[zone]
        store.solids[zone] = None
        for mat in sorted(solids):
            for i, group in enumerate(kit.split(solids[mat])):
                if back is not None:
                    group = [(g[0], g[1] @ back[:3, :3].T + back[:3, 3], g[2], g[3]) for g in group]
                pts = np.vstack([g[1] for g in group])
                middle = (pts.min(0) + pts.max(0)) / 2
                key = hashlib.md5()
                key.update(mat.encode())
                key.update((np.round((pts - middle) * 50) + 0.0).astype(np.int32).tobytes())
                key.update(np.array([v for g in group for f in g[2] for v in f], np.int32).tobytes())
                if mat in palette.SHINE:  # The square of each piece
                    key.update(np.array([(g[3][0][0] * (palette.SIDE // palette.SQUARE)).astype(int) for g in group], np.int32).tobytes())
                key = key.hexdigest()
                name = f"{zone} {mat}" + (f" {i + 1}" if i else "")
                if key not in seen:
                    mesh = kit.make_mesh(name, group, mat)
                    mesh.transform(Matrix.Translation(Vector((-middle).tolist())))
                    seen[key] = mesh, sum(len(p.vertices) - 2 for p in mesh.polygons)
                    report["meshes"] += 1
                    report["triangles"] += seen[key][1]
                mesh, tris = seen[key]
                ob = bpy.data.objects.new(name, mesh)
                if frame is None:
                    ob.location = Vector(middle.tolist())
                else:
                    ob.matrix_world = emit.matrix(frame) @ Matrix.Translation(Vector(middle.tolist()))
                ob["zone"], ob["alias"] = zone, mat
                where.objects.link(ob)
                report["objects"] += 1
                report["drawn"] += tris
    store.solids = {}
    if light:
        for name in {q[1] for q in store.instances}:
            p = store.props[name]
            store.props[name] = {**p, "solids": palette.sort(p["solids"])}
    more = emit.emit(store, root)  # The props; join_small finds nothing new.
    if light:
        palette.paint()
    return {a: report[a] + more[a] for a in report}
