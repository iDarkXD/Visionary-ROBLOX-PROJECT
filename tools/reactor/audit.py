"""Looks for pieces that float, for props inside others or inside walls, and for blocks that are too big. Run with run.sh"""

import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import base
import build
import details
import kit
import plan
import shapes

FIXED = {"FenceBay", "FenceInner", "FenceZone", "SignFence", "SignZone", "PlantWindow", "SlitWindow", "TurbineLouver", "GasMask", "Flare"}
WET = {"scum", "murk", "toxic_water", "glow_lake", "soot", "grime", "crack"}  # Skins over something else.


def bounds(store):
    """Low and high of each solid, and whose it is."""
    low, high, tag = [], [], []
    for zone, mats in store.solids.items():
        for mat, group in mats.items():
            for _, world, _, _ in group:
                low.append(world.min(0)), high.append(world.max(0)), tag.append((zone, mat, ""))
    for zone, name, m, _ in store.instances:
        c, h = LOCAL[name]
        if not len(c):
            continue
        r = np.abs(m[:3, :3])
        at, half = c @ m[:3, :3].T + m[:3, 3], h @ r.T
        low.append((at - half).min(0)), high.append((at + half).max(0)), tag.append((zone, "", name))
    return np.array(low), np.array(high), tag


def local(p):
    out = [(w.min(0), w.max(0)) for group in p["solids"].values() for _, w, _, _ in group]
    for _, mesh in p.get("meshes", ()):
        v = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        out.append((v.min(0), v.max(0)))
    return np.array([(a + b) / 2 for a, b in out]), np.array([(b - a) / 2 for a, b in out])


def floating(store):
    low, high, tag = bounds(store)
    who = shapes.groups(low, high)
    ground = Counter(who[i] for i, t in enumerate(tag) if t[0] == "Terreno").most_common(1)[0][0]
    loose = defaultdict(list)
    for i, r in enumerate(who):
        if r != ground:
            loose[r].append(i)
    print("solids", len(low), "FLOATING", len(loose))
    for some in sorted(loose.values(), key=len, reverse=True)[:60]:
        t = Counter(tag[i] for i in some).most_common(1)[0][0]
        if t[1] in WET:
            continue
        print("  ", len(some), t, np.round(low[some].min(0), 1).tolist(), np.round(high[some].max(0), 1).tolist())


def depth(ca, ra, ha, cb, rb, hb):
    d, least = cb - ca, 1e9
    for axis in (*ra.T, *rb.T):
        least = min(least, np.abs(axis @ ra) @ ha + np.abs(axis @ rb) @ hb - abs(d @ axis))
        if least <= 0:
            return 0
    return least


def things(store):
    out = []
    for zone, name, m, _ in store.instances:
        c, h = LOCAL[name]
        if not len(c) or name.split(" roto")[0] in FIXED:
            continue
        s = np.linalg.norm(m[:3, :3], axis=0)
        r = m[:3, :3] / s
        at, half = c @ m[:3, :3].T + m[:3, 3], h * s
        e = half @ np.abs(r).T
        out.append((name, zone, at, r, half, (at - e).min(0), (at + e).max(0)))
    return out


def inside(a, b):
    worst = 0
    for i in range(len(a[2])):
        for j in np.nonzero((np.abs(b[2] - a[2][i]) < np.linalg.norm(a[4][i]) + np.linalg.norm(b[4], axis=1)[:, None]).all(1))[0]:
            worst = max(worst, depth(a[2][i], a[3], a[4][i], b[2][j], b[3], b[4][j]))
    return worst


def clashes(store):
    some = things(store)
    lo, hi = np.array([t[5] for t in some]), np.array([t[6] for t in some])
    found = defaultdict(list)
    for i, t in enumerate(some):
        for j in np.nonzero(((lo < hi[i] - 0.25) & (hi > lo[i] + 0.25)).all(1))[0]:
            if j > i:
                d = inside(t, some[j])
                if d > 0.25:
                    found[t[0], some[j][0]].append((round(float(d), 2), np.round((lo[i] + hi[i]) / 2, 0).tolist()))
    print("PROPS INSIDE PROPS", sum(map(len, found.values())))
    for key, q in sorted(found.items(), key=lambda q: -len(q[1]))[:40]:
        print("  ", len(q), key, q[:3])
    walls = [(w.min(0), w.max(0), z, m) for z, mats in store.solids.items() for m, g in mats.items() for _, w, _, _ in g if len(w) == 8 and z not in ("Terreno", "Canal") and m not in WET]
    walls = [w for w in walls if np.prod(w[1] - w[0]) > 6 and min(w[1] - w[0]) > 0.15]
    a, b = np.array([w[0] for w in walls]), np.array([w[1] for w in walls])
    found = defaultdict(list)
    for i, t in enumerate(some):
        for j in np.nonzero(((a < hi[i] - 0.4) & (b > lo[i] + 0.4)).all(1))[0]:
            d = inside(t, ("", "", (a[j] + b[j])[None] / 2, np.eye(3), (b[j] - a[j])[None] / 2))
            if d > 0.4:
                found[t[0], walls[j][3], walls[j][2]].append((round(float(d), 2), np.round((lo[i] + hi[i]) / 2, 0).tolist()))
    print("PROPS INSIDE BLOCKS", sum(map(len, found.values())))
    for key, q in sorted(found.items(), key=lambda q: -len(q[1]))[:50]:
        print("  ", len(q), key, q[:3])


def ways(store):
    """That one can walk along the free lane, to the doors and around the zone of the boss: nothing that stops a person."""
    blocks = []
    for zone, name, m, _ in store.instances:
        for c, r, s in store.props[name]["colliders"]:
            at = m[:3, :3] @ c + m[:3, 3]
            h = np.abs(m[:3, :3] @ r) @ (np.array(s) / 2)
            blocks.append((at - h, at + h, name))
    for q in store.colliders:
        c, r, s = q[-3:] if len(q) > 3 else q
        h = np.abs(r) @ (np.array(s) / 2)
        blocks.append((c - h, c + h, q[0] if len(q) > 3 else ""))
    lo, hi = np.array([b[0] for b in blocks]), np.array([b[1] for b in blocks])
    ax, ay = plan.BUILDINGS["arena"][2:4]
    for title, x0, y0, x1, y1 in (
        ("free lane of the avenue", 328, -540, 340, -190), ("free lane to the zone", -76, -212, 300, -201), ("by the rammed gate", -108, -198, -76, -188), ("free lane to reactor 2", -300, -212, -92, -201), ("road inside", 285, -180, 295, 715),
        ("walk to the main door", 460, -180, 480, 20), ("middle of the boss zone", ax - 60, ay - 50, ax + 60, ay + 50), ("way into the boss zone", ax - 9, -190, ax + 9, ay),
    ):
        hit = np.nonzero((lo[:, 0] < x1) & (hi[:, 0] > x0) & (lo[:, 1] < y1) & (hi[:, 1] > y0) & (lo[:, 2] < 9) & (hi[:, 2] > 1.2))[0]
        print("  ", title, ":", "clear" if not len(hit) else [(blocks[i][2], np.round((lo[i] + hi[i]) / 2, 1).tolist()) for i in hit[:8]])


if __name__ == "__main__":
    store = kit.Store()
    base.library(store)
    details.watch()
    build.build(kit.Kit(store, "Planta"))
    LOCAL = {n: local(p) for n, p in store.props.items()}
    print("plan:", plan.check() or "nothing collides")
    floating(store)
    clashes(store)
    print("WAYS")
    ways(store)
    world = details.World(store)
    details.walls(store, world)
    details.resting(store, world)
