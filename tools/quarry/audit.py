"""Looks for what floats, for what is inside of something else and for places that nobody can reach. audit.py [-- floating resting overlap reach]

reach is to be run with BLOCKS=1, that says where one gets without mining, and with BLOCKS=3, that says if all is reached once everything
is open, and what each block opens: they are closed again, and opened one by one."""

import os
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np
from mathutils.bvhtree import BVHTree

import base
import blocks
import build
import emit
import kit
import mine
import plan
from probe import Probe

store = kit.Store()
base.library(store)
build.build(kit.Kit(store, "Prueba"))
what = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
what = what or ["floating", "resting", "overlap", "reach"]
PIT, MINE = Probe(*store.pit), Probe(*store.mine)


def rock(p):
    """More than zero inside of the rock, whichever it is."""
    out = []
    for f in (PIT, MINE):
        q = (p - f.low) / f.step
        ok = ((q >= 0) & (q <= np.array(f.f.shape) - 1.01)).all(1)
        q = np.clip(q, 0, np.array(f.f.shape) - 1.001)
        i = q.astype(int)
        t = q - i
        v = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    v = v + f.f[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * abs(1 - a - t[:, 0]) * abs(1 - b - t[:, 1]) * abs(1 - c - t[:, 2])
        out.append(np.where(ok, v, 9.0))
    tunnel = (p[:, 0] < mine.START) & (np.abs(p[:, 1] - plan.PORTAL[1]) < 13) & (p[:, 2] < -58)
    out[0] = np.where(tunnel, 9.0, out[0])
    outside = (np.hypot(p[:, 0], p[:, 1]) > plan.EDGE - 6) & (p[:, 2] > -70)
    out[0] = np.where(outside | (p[:, 2] > 6), -p[:, 2], out[0])
    return np.minimum(*out)


def flat(faces):
    return [f for f in faces]


def shape(group):
    """Points and faces of some solids, in one."""
    points, faces, n = [], [], 0
    for _, world, f, _ in group:
        points.append(world)
        faces += [tuple(i + n for i in q) for q in f]
        n += len(world)
    return np.vstack(points), faces


def touching(units, near):
    """Which units are in contact: groups of them. units: (points, faces, tag)"""
    n = len(units)
    low = np.array([u[0].min(0) for u in units]) - near
    high = np.array([u[0].max(0) for u in units]) + near
    root = list(range(n))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    trees = {}

    def tree(i):
        if i not in trees:
            trees[i] = BVHTree.FromPolygons(units[i][0].tolist(), units[i][1], epsilon=near)
        return trees[i]

    order = np.argsort(low[:, 0])
    active = np.empty(0, int)
    for i in order:
        active = active[high[active, 0] >= low[i, 0]]
        hit = active[((low[active] <= high[i]) & (high[active] >= low[i])).all(1)]
        for j in hit:
            a, b = find(i), find(int(j))
            if a == b:
                continue
            if tree(i).overlap(tree(int(j))) or any(tree(int(j)).find_nearest(p, near * 2)[0] is not None for p in units[i][0].tolist()[:200]) or any(tree(i).find_nearest(p, near * 2)[0] is not None for p in units[int(j)][0].tolist()[:200]):
                root[a] = b
        active = np.append(active, i)
    return [find(i) for i in range(n)]


def floating():
    for name, p in sorted(store.props.items()):
        if name not in {i[1] for i in store.instances} or not p["solids"]:
            continue
        units = [(s[1], s[2], mat) for mat, g in p["solids"].items() for s in g]
        if name.startswith("Rubble"):
            continue
        who = touching(units, 0.05)
        groups = defaultdict(list)
        for i, r in enumerate(who):
            groups[r].append(i)
        main = max(groups.values(), key=len)
        for g in groups.values():
            if g is not main:
                q = np.vstack([units[i][0] for i in g])
                if name.startswith("Block"):  # The walls and the roof hold it too.
                    m = next(i[2] for i in store.instances if i[1] == name)
                    if rock(q @ m[:3, :3].T + m[:3, 3]).max() > 0:
                        continue
                if name.startswith("Block") or q[:, 2].min() > 0.15:
                    print("  PROP", name, Counter(units[i][2] for i in g).most_common(2), np.round(q.min(0), 1), np.round(q.max(0), 1))
    units = []
    for zone, mats_ in store.solids.items():
        for mat, group in mats_.items():
            for s in group:
                units.append((s[1], s[2], (zone, mat)))
    for zone, name, m, _ in store.instances:
        p = store.props[name]
        if "meshes" in p:
            pts, faces, n = [], [], 0
            for _, mesh in p["meshes"]:
                v = np.empty(len(mesh.vertices) * 3)
                mesh.vertices.foreach_get("co", v)
                pts.append(v.reshape(-1, 3))
                faces += [tuple(i + n for i in q.vertices) for q in mesh.polygons]
                n += len(mesh.vertices)
            pts = np.vstack(pts)
        else:
            pts, faces = shape([s for g in p["solids"].values() for s in g])
        units.append((pts @ m[:3, :3].T + m[:3, 3], faces, (zone, name)))
    print("units", len(units))
    who = touching(units, 0.06)
    groups = defaultdict(list)
    for i, r in enumerate(who):
        groups[r].append(i)
    seen, where = Counter(), {}
    for g in groups.values():
        q = np.vstack([units[i][0] for i in g])
        extra = [(units[i][0].mean(0), units[i][0].min(0) * (0, 0, 1) + units[i][0].mean(0) * (1, 1, 0)) for i in g]
        q = np.vstack([q, *[np.array(e) for e in extra]])
        if rock(q).max() > -0.3:
            continue
        key = Counter(units[i][2] for i in g).most_common(1)[0][0] + (len(g),)
        seen[key] += 1
        where.setdefault(key, []).append((np.round(q.min(0), 1).tolist(), np.round(q.max(0), 1).tolist(), round(float(rock(q).max()), 2)))
    print("FLOATING", sum(seen.values()))
    for key, c in seen.most_common(60):
        print(" ", c, key, where[key][:2])


def resting():
    """What has nothing under its middle: it may touch something with a side and still hang in the air."""
    units = []
    for zone, mats_ in store.solids.items():
        for mat, group in mats_.items():
            units += [(s[1], s[2], (zone, mat), None) for s in group]
    solid = len(units)
    for zone, name, m, _ in store.instances:
        p = store.props[name]
        if "meshes" in p:
            pts, faces, n = [], [], 0
            for _, mesh in p["meshes"]:
                v = np.empty(len(mesh.vertices) * 3)
                mesh.vertices.foreach_get("co", v)
                pts.append(v.reshape(-1, 3))
                faces += [tuple(i + n for i in q.vertices) for q in mesh.polygons]
                n += len(mesh.vertices)
            pts = np.vstack(pts)
        else:
            pts, faces = shape([s for g in p["solids"].values() for s in g])
        units.append((pts @ m[:3, :3].T + m[:3, 3], faces, (zone, name), m))
    low, high = np.array([u[0].min(0) for u in units]), np.array([u[0].max(0) for u in units])
    trees, seen = {}, defaultdict(list)

    def tree(i):
        if i not in trees:
            trees[i] = BVHTree.FromPolygons(units[i][0].tolist(), units[i][1])
        return trees[i]

    for i in range(solid, len(units)):
        c, h = (low[i] + high[i]) / 2, (high[i] - low[i]) / 2
        least = 99.0
        near = np.flatnonzero((low[:, :2] <= high[i, :2]).all(1) & (high[:, :2] >= low[i, :2]).all(1) & (low[:, 2] <= high[i, 2]) & (high[:, 2] >= low[i, 2] - 12))
        for u in (-0.5, -0.25, 0, 0.25, 0.5):
            for v in (-0.5, -0.25, 0, 0.25, 0.5):
                x, y = c[0] + u * h[0], c[1] + v * h[1]
                hit = tree(i).ray_cast((x, y, low[i, 2] - 1), (0, 0, 1))[0]
                if hit is None:
                    continue
                line = np.array([(x, y, hit.z - t) for t in np.arange(0, 12, 0.1)])
                inside = np.flatnonzero(rock(line) > 0)
                if len(inside):
                    least = min(least, inside[0] * 0.1)
                for j in near:
                    if j != i and least > 0.3:
                        q = tree(int(j)).ray_cast((x, y, hit.z + 0.3), (0, 0, -1), 12)
                        if q[0] is not None:
                            least = min(least, max(0, hit.z - q[0].z))
        if least > 0.3:
            seen[units[i][2][1]].append((round(least, 1), np.round((c[0], c[1], low[i, 2]), 1).tolist()))
    print("HANGING", {n: len(v) for n, v in seen.items()})
    for n, v in sorted(seen.items()):
        print("  HANGS", n, len(v), sorted(v)[-3:])


def depth(ca, ra, ha, cb, rb, hb):
    """How much two boxes are one inside of the other."""
    d, least = cb - ca, 1e9
    axes = [*ra.T, *rb.T] + [np.cross(a, b) for a in ra.T for b in rb.T]
    for x in axes:
        n = np.linalg.norm(x)
        if n < 1e-6:
            continue
        x = x / n
        least = min(least, np.abs(ra.T @ x) @ ha + np.abs(rb.T @ x) @ hb - abs(d @ x))
        if least <= 0:
            return 0
    return least


def overlap():
    """Props whose boxes are inside others, or in the rock."""
    boxes = [(c, r, s / 2, ("pieza", zone), -1) for zone, c, r, s in store.colliders]
    for i, (zone, name, m, tag) in enumerate(store.instances):
        scale = np.linalg.norm(m[:3, 0])
        for c, r, s in store.props[name]["colliders"]:
            boxes.append((m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / scale) @ r, s * scale / 2, (name, zone), i))
    c = np.array([b[0] for b in boxes])
    half = np.array([np.abs(b[1]) @ b[2] for b in boxes])
    seen = {}
    loose = ("Rubble", "Boulder", "Drip", "Ore", "Load", "RubbleGrey", "BoulderGrey")
    for i, b in enumerate(boxes):
        if b[4] < 0:
            continue
        hit = np.flatnonzero((np.abs(c - c[i]) < half + half[i]).all(1))
        for j in hit:
            if boxes[j][4] == b[4] or (boxes[j][4] >= 0 and j < i):
                continue
            if b[3][0].startswith(loose) and boxes[j][3][0].startswith(loose):
                continue
            d = depth(b[0], b[1], b[2], *boxes[j][:3])
            key = (b[4], boxes[j][4] if boxes[j][4] >= 0 else -j - 1)
            if d > 0.35 and d > seen.get(key, (0,))[0]:
                seen[key] = (d, b[3][0], boxes[j][3], np.round(b[0], 1).tolist())
    print("OVERLAPS", len(seen))
    for v in sorted(seen.values(), key=lambda v: -v[0])[:70]:
        print("  %.2f" % v[0], *v[1:])
    deep = []
    for b in boxes:
        if b[4] < 0 or b[3][0].startswith(loose):
            continue
        sample = np.array([[x, y, z] for x in (-0.8, 0, 0.8) for y in (-0.8, 0, 0.8) for z in (-0.3, 0.3, 0.9)]) * b[2]
        v = rock(b[0] + sample @ b[1].T)
        if (v > 0.6).mean() > 0.12:
            deep.append((round(float((v > 0.6).mean()), 2), b[3], np.round(b[0], 1).tolist()))
    print("IN THE ROCK", len(deep))
    for d in sorted(deep, key=lambda d: -d[0])[:40]:
        print(" ", *d)


def reach():
    """A walker of 2 x 2 x 5 that starts at the gate. It goes up two studs at most, and down four."""
    x0, y0, z0 = -700, -306, -250
    nx, ny, nz = 1006, 626, 286
    shut = np.zeros((nx, ny, nz), bool)
    gx, gy, gz = x0 + np.arange(nx) + 0.5, y0 + np.arange(ny) + 0.5, z0 + np.arange(nz) + 0.5
    X, Y = np.meshgrid(gx, gy, indexing="ij")
    for k in range(nz):
        shut[:, :, k] = (rock(np.stack([X.ravel(), Y.ravel(), np.full(X.size, gz[k])], 1)) > 0).reshape(nx, ny)
    wall = np.zeros_like(shut)
    for zone, c, r, s in emit.every_collider(store):
        h = s / 2
        e = np.abs(r) @ h + 0.5
        a = np.maximum(np.floor(c - e - (x0, y0, z0)).astype(int), 0)
        b = np.minimum(np.ceil(c + e - (x0, y0, z0)).astype(int) + 1, (nx, ny, nz))
        if (a >= b).any():
            continue
        g = np.stack(np.meshgrid(gx[a[0] : b[0]], gy[a[1] : b[1]], gz[a[2] : b[2]], indexing="ij"), -1) - c
        u = np.abs(g @ r)
        wall[a[0] : b[0], a[1] : b[1], a[2] : b[2]] |= (u < np.maximum(h, 0.45) + 0.05).all(-1)
    shut |= wall
    # Where the body is: five free cells over the feet, a bit away from walls from the third stud up.
    free = ~shut
    stand = free.copy()
    for h in range(1, 5):
        stand[:, :, :-h] &= free[:, :, h:]
        stand[:, :, -h:] = False
    high = shut.copy()
    for a in (-1, 1):
        high |= np.roll(shut, a, 0) | np.roll(shut, a, 1)
    for h in (2, 3, 4):
        stand[:, :, :-h] &= ~high[:, :, h:]
    stand[:, :, 1:] &= shut[:, :, :-1]  # On something
    seen = np.zeros_like(stand)

    def near(x, y, z, r, up=3):
        i, j, k = int(x - x0), int(y - y0), int(z - z0)
        r = int(r)
        return slice(max(i - r, 0), i + r + 1), slice(max(j - r, 0), j + r + 1), slice(max(k - up, 0), k + up + 1)

    gates, whole = {}, stand.copy()
    if blocks.STAGE == 3 and "ladders" not in what:
        for name in plan.BLOCKS:  # The place of each one, across its gallery.
            p, t, half = blocks.where(name)
            s = near(*p, half + 9, 17)
            gu, gv = np.meshgrid(gx[s[0]] - p[0], gy[s[1]] - p[1], indexing="ij")
            cut = (np.abs(gu * t[0] + gv * t[1]) < 2.5) & (np.abs(gv * t[0] - gu * t[1]) < half + 6)
            stand[s] &= ~cut[:, :, None]
            gates[name] = (s, cut, p, t)
    at = near(280, 0, 0, 3)
    seen[at] = stand[at]
    ladders = [(m[:3, 3], d) for _, n, m, d in store.marks if n == "Ladder"]
    links = [((p[0], p[1], p[2]), (p[0], p[1], p[2] + d.get("height", 0))) for p, d in ladders if d.get("height")]
    print("ladders", len(links), "start", int(seen.sum()))
    used = set()

    def flood(front):
        while len(front):
            new = []
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = front + (dx, dy, 0)
                q = q[(q[:, 0] >= 0) & (q[:, 0] < nx) & (q[:, 1] >= 0) & (q[:, 1] < ny)]
                for dz in (2, 1, 0, -1, -2, -3, -4):
                    w = q + (0, 0, dz)
                    w = w[(w[:, 2] >= 0) & (w[:, 2] < nz)]
                    w = w[stand[w[:, 0], w[:, 1], w[:, 2]] & ~seen[w[:, 0], w[:, 1], w[:, 2]]]
                    if len(w):
                        seen[w[:, 0], w[:, 1], w[:, 2]] = True
                        new.append(np.unique(w, axis=0))
            front = np.vstack(new) if new else np.empty((0, 3), int)
            if not len(front):  # And by the ladders.
                for i, (a, b) in enumerate(links):
                    for p, q in ((a, b), (b, a)):
                        if (i, p) not in used and seen[near(*p, 3)].any():
                            used.add((i, p))
                            s = near(*q, 5, 4)
                            add = stand[s] & ~seen[s]
                            seen[s] |= add
                            o = np.array([s[0].start, s[1].start, s[2].start])
                            front = np.vstack([front, np.argwhere(add) + o])

    def rooms():
        return {n for n, (m, r, h) in plan.ROOMS.items() if seen[near(*m, min(r) * 0.6, 5)].any()}

    flood(np.argwhere(seen))
    had = rooms()
    print("WITHOUT MINING", sorted(had))
    while gates:
        for name, (s, cut, p, t) in gates.items():
            sides = [seen[near(*(p + np.array((t[0], t[1], 0)) * u), 3, 6)].any() for u in (-6, 6)]
            if any(sides):
                break
        else:
            print("NOBODY OPENS", list(gates))
            break
        del gates[name]
        add = whole[s] & cut[:, :, None]
        stand[s] |= add
        o = np.array([s[0].start, s[1].start, s[2].start])
        ring = near(*p, 14, 12)
        flood(np.argwhere(seen[ring]) + [q.start for q in ring])
        now = rooms()
        print("  opened", name, "from", ("both sides" if all(sides) else "the front" if sides[0] else "THE BACK"), "->", sorted(now - had))
        had = now
    print("walked", int(seen.sum()), "of", int(stand.sum()))
    for name, (m, r, h) in plan.ROOMS.items():
        s = near(*m, min(r) * 0.6, 5)
        print("  %-14s %5d of %5d" % (name, seen[s].sum(), stand[s].sum()))
    out = Counter()
    for zone, name, m, d in store.marks:
        if name not in ("Ore", "Loot", "Door", "Container", "LeadDoor", "Cage"):
            continue
        x, y, z = m[:3, 3]
        ok = seen[near(x, y, z - (2 if d.get("kind") == "Wall" else 0), 5, 7)].any()
        out[(name, ok)] += 1
        if not ok:
            print("  NOBODY REACHES", zone, name, d.get("mineral") or d.get("container"), np.round((x, y, z), 1))
    print(dict(out))
    np.savez_compressed(os.path.join(os.environ["OUT"], "walk.npz"), seen=seen, stand=stand, at=(x0, y0, z0))


for name in ("floating", "resting", "overlap", "reach"):
    if name in what:
        t = time.time()
        globals()[name]()
        print(name, "in", round(time.time() - t))
