"""Measures the roads: triangles of each mesh, whether a big vehicle can go along all of them, whether one can walk the metro, and whether the
ground shows through the asphalt.   sh tools/roads/run.sh check.py"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
import numpy as np

import net as nets
import base
import build
import emit
import kit
import mats

WIDE, HIGH = 12.0, 22.0  # A lorry is 10 wide and 14 high.


def passage(r, boxes, half, wide, levels, step=3.0, cell=1.0, floor=None, reach=0):
    """Whether something of that width goes from an end to the other, and where not. levels: heights over the floor that must be free."""
    s = np.arange(r.start + 1, r.end - 1, step)
    lat = np.arange(-half, half + 0.01, cell)
    S, L = np.meshgrid(s, lat, indexing="ij")
    P = r.at(S, L)
    free = np.ones(S.shape, bool)
    t = P[..., :2].reshape(-1, 2)
    for c, m, size in boxes:
        rad = np.linalg.norm(size) / 2
        d = np.hypot(r.p[:, 0] - c[0], r.p[:, 1] - c[1])
        i = int(np.argmin(d))
        if d[i] > half + rad + 12:
            continue
        a, b = np.searchsorted(s, [r.s[i] - rad - 14, r.s[i] + rad + 14])
        if a >= b:
            continue
        q = P[a:b]
        for z in levels:
            u = (q + (0, 0, z) - c) @ m
            free[a:b] &= ~np.all(np.abs(u) < np.array(size) / 2, axis=-1)
    n = int(np.ceil(wide / 2 / cell))
    ok = free.copy()
    for e in range(1, n + 1):
        ok[:, e:] &= free[:, :-e]
        ok[:, :-e] &= free[:, e:]
    ok[:, :n] = ok[:, -n:] = False
    now = ok[0].copy()
    bad = []
    for i in range(1, len(s)):
        grow = now.copy()
        for e in range(1, reach + 2):
            grow[e:] |= now[:-e]
            grow[:-e] |= now[e:]
        now = grow & ok[i]
        if not now.any():
            bad.append(int(s[i]))
            now = ok[i].copy() if ok[i].any() else np.ones_like(now)
    return bad, float((ok.any(1)).mean())


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    store = kit.Store()
    k = kit.Kit(store, "x")
    base.library(store)
    build.build(k)
    report = emit.emit(store, "Red vial")
    print("total", report, "colliders", sum(1 for _ in emit.every_collider(store)), "lights", len(store.lights), "marks", len(store.marks))
    counts = []  # Only what is placed. The export makes a mesh of each material, so that is what has a limit.
    for m in {o.data for o in emit.collection("Red vial").all_objects if o.type == "MESH"}:
        per = {}
        for p in m.polygons:
            per[p.material_index] = per.get(p.material_index, 0) + len(p.vertices) - 2
        counts.append((max(per.values(), default=0), sum(per.values()), m.name))
    counts.sort(reverse=True)
    print("biggest meshes, by material and whole:", counts[:6], "over 20,000:", [c for c in counts if c[0] > 20000])
    wide = [o.name for o in bpy.data.objects if o.type == "MESH" and max(o.dimensions) > 2048]
    print("longer than 2048 studs:", wide[:5])
    lost = [o.name for o in bpy.data.objects if o.type == "MESH" and not np.isfinite(np.array(o.matrix_world)).all()]
    print("without a place:", lost)
    boxes = [(np.array(p), np.array(m), size) for z, p, m, size in emit.every_collider(store)]
    N = nets.net()
    for key, r in N.roads.items():
        bad, _ = passage(r, boxes, r.half, WIDE, (1.6, 5, 10, 16, HIGH))
        if bad:
            print("  blocked for a lorry:", key, bad[:12])
    import metro

    m = metro.line()
    # On foot: over the walkways, the ballast, the trains or the rubble. Free from the height of the walkway up.
    bad, _ = passage(m, boxes, 21, 3.0, (5.6, 8.2), step=2.0, cell=0.5, reach=6)
    print("metro on foot, blocked at", bad[:20])
    for key, r in N.roads.items():  # Ground over the asphalt
        s = np.arange(r.start + 2, r.end - 2, 6.0)
        s = np.array([v for v in s if not any(a - 2 < v < b + 2 for _, a, b in r.structures)])
        worst = (-99, 0)
        for l in np.linspace(-r.half + 0.5, r.half - 0.5, 7):
            p = r.at(s, l)
            h = nets.graded(p[:, 0], p[:, 1])[0]
            i = int(np.argmax(h - p[:, 2]))
            worst = max(worst, (float(h[i] - p[i, 2]), int(s[i])))
        if worst[0] > -0.1:
            print("  ground over the asphalt:", key, worst)
    for (x, y), half, z, turn in nets._pads():
        c, q = np.cos(turn), np.sin(turn)
        u, v = np.meshgrid(np.linspace(-half[0], half[0], 30), np.linspace(-half[1], half[1], 20))
        h = nets.graded(x + u * c - v * q, y + u * q + v * c)[0]
        if h.max() > z - 0.1:
            print("  ground over a lot", round(x), round(y), round(float(h.max() - z), 2))
    used = {a for z in store.solids.values() for a in z}
    print("without material:", [a for a in used if a not in mats.TABLE and a not in mats.GLOW and not a.startswith("pic_")])


main()
