"""Reviews what was built: check.py snow|farm|mine|1..14 [...] -- sizes, what floats, what is inside of something else, and that one can walk to every room and to all that can be searched.

From the review of the radio station (tools/radio/check.py)."""

import math
import os
import sys
import time
from collections import Counter, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import base  # First: it finds the kit.
import kit
import loners
import loose
import towns

TALL, STEP, HALF, CELL, THIN = 5.4, 1.6, 2, 0.6, 0.75  # Of a person, and of the grid.
LOW = 2.6
TOWN, LOT = (-216, -164, 216, 164), (-52, -62, 52, 52)
BOX = TOWN
OK = [{"PewFallen", "Pew"}]
FLAT = ("Litter", "Rug")


class Free(float):
    """A floor, that knows the ceiling over it."""

    over = 1e9


def columns(solids, tall=TALL):
    """The floors over each cell that have room for a person."""
    nx, ny = int((BOX[2] - BOX[0]) / CELL), int((BOX[3] - BOX[1]) / CELL)
    cols = {}
    for c, r, s in solids:
        h = np.where(np.abs(r[2]) > 0.7, s, np.maximum(s, THIN)) / 2
        e = np.abs(r) @ h
        i0, i1 = max(0, int((c[0] - e[0] - BOX[0]) / CELL)), min(nx, int((c[0] + e[0] - BOX[0]) / CELL) + 1)
        j0, j1 = max(0, int((c[1] - e[1] - BOX[1]) / CELL)), min(ny, int((c[1] + e[1] - BOX[1]) / CELL) + 1)
        if i0 >= i1 or j0 >= j1:
            continue
        x, y = np.meshgrid(BOX[0] + (np.arange(i0, i1) + 0.5) * CELL - c[0], BOX[1] + (np.arange(j0, j1) + 0.5) * CELL - c[1], indexing="ij")
        lo, hi = np.full(x.shape, -1e9), np.full(x.shape, 1e9)
        for a in range(3):
            u, d = r[0, a] * x + r[1, a] * y, r[2, a]
            if abs(d) < 1e-6:
                lo[np.abs(u) > h[a]] = 1e9
            else:
                p, q = (-h[a] - u) / d, (h[a] - u) / d
                lo, hi = np.maximum(lo, np.minimum(p, q)), np.minimum(hi, np.maximum(p, q))
        for i, j in zip(*np.nonzero(hi - lo > 1e-3)):
            cols.setdefault((i + i0) * ny + j + j0, []).append((lo[i, j] + c[2], hi[i, j] + c[2]))
    level = [None] * (nx * ny)
    for n in range(nx * ny):
        c = sorted(cols.get(n, []) + [(-9.0, 0.0)])
        free, top = [], -9.0
        for lo, hi in c:
            if lo - top >= tall and top >= 0:
                free.append(Free(top))
                free[-1].over = lo
            top = max(top, hi)
        free.append(Free(top))
        level[n] = free
    return level, nx, ny


def flood(level, nx, ny, x, y, z, up=STEP, wide=True):
    near = lambda i, j, z: any(abs(q - z) <= STEP * 1.7 for q in level[i * ny + j])
    room = lambda i, j, z: any(p - z <= STEP * 1.7 and min(p.over, z.over) - max(p, z) >= LOW for p in level[i * ny + j])
    i, j = int((x - BOX[0]) / CELL), int((y - BOX[1]) / CELL)
    z0 = min(level[i * ny + j], key=lambda q: abs(q - z))
    seen, todo = {(i, j, z0): None}, deque([(i, j, z0)])
    while todo:
        i, j, z = todo.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i + a, j + b
            if not (HALF <= u < nx - HALF and HALF <= v < ny - HALF):
                continue
            for q in level[u * ny + v]:
                if q - z <= up and z - q <= (4 if wide else 90) and (u, v, q) not in seen and (wide or min(z.over, q.over) - max(z, q) >= LOW):
                    if wide:
                        fits = all(near(u + c, v + d, q) for c, d in ((HALF, 0), (-HALF, 0), (0, HALF), (0, -HALF)))
                    else:  # Not in a crack, with walls on both sides.
                        fits = all(any(room(u + s * c, v + s * d, q) for s in (1, -1)) for c, d in ((1, 0), (0, 1)))
                        if abs(z - q) > STEP * 1.7:  # Up or down by a hole: it has to be as wide as a person.
                            low, high, (m, n) = (q, z, (u, v)) if q < z else (z, q, (i, j))
                            fits = fits and all(any(p - low <= STEP * 1.7 and p.over >= high + LOW for s in (1, -1) for p in level[(m + s * c) * ny + n + s * d]) for c, d in ((1, 0), (0, 1)))
                    if fits:
                        seen[u, v, q] = i, j, z  # Where one comes from.
                        todo.append((u, v, q))
    return seen


def has(seen, x, y, z, r=4, off=1.6):
    i, j = int((x - BOX[0]) / CELL), int((y - BOX[1]) / CELL)
    if not hasattr(has, "index") or has.of is not seen:
        has.of, has.index = seen, {}
        for a, b, q in seen:
            has.index.setdefault((a, b), []).append(q)
    return any(abs(q - z) < off for a in range(-r, r + 1) for b in range(-r, r + 1) for q in has.index.get((i + a, j + b), ()))


def named(store):
    """Each collider with the prop, or the zone, that it belongs to."""
    for zone, c, r, s in store.colliders:
        yield zone, c, r, s
    for zone, name, m, _ in [*store.instances, *store.joined]:
        scale = np.linalg.norm(m[:3, 0])
        for c, t, s in store.props[name]["colliders"]:
            yield name, m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / scale) @ t, s * scale


def climb(every, store):
    """The ladders, and whether there is room to go up in front of them."""
    out = []
    for zone, name, m, data in store.marks:
        if name != "Ladder":
            continue
        low = m[:3, 3]
        high = low + np.array([0, 0, data["height"]])
        front = m[:3, :3] @ np.array([0, -1.5, 0])
        c, half = (low + high) / 2 + front, np.array([0.7, 0.7, data["height"] / 2 - 1])
        hits = Counter(n for q, r, s, n in every if over((c, m[:3, :3], half * 2), (q, r, s)) > 0.15)
        if hits:
            print(f"    ladder of {data['height']:.0f} at {np.round(low, 1).tolist()} in {zone}: BLOCKED by {dict(hits)}")
        out.append((low + front, high))
    return out


def over(a, b):
    """How deep two boxes are one inside the other: 0 if they do not touch."""
    d = b[0] - a[0]
    axes = [*a[1].T, *b[1].T, *(np.cross(u, v) for u in a[1].T for v in b[1].T)]
    deep = 1e9
    for u in axes:
        n = np.linalg.norm(u)
        if n < 1e-3:
            continue
        u = u / n
        x = np.abs(a[1].T @ u) @ a[2] / 2 + np.abs(b[1].T @ u) @ b[2] / 2 - abs(d @ u)
        if x <= 0:
            return 0
        deep = min(deep, x)
    return deep


def reach(store, t, start):
    every = [(np.asarray(c), np.asarray(r), np.asarray(s), n) for n, c, r, s in named(store) if not n.startswith("Door")]
    level, nx, ny = columns([e[:3] for e in every])
    ladders = climb(every, store)
    seen = flood(level, nx, ny, *start, 0)
    for _ in range(4):
        for low, high in ladders:
            if has(seen, *low, 5):
                for a in range(0, 360, 45):
                    x, y = high[0] + 3 * math.cos(math.radians(a)), high[1] + 3 * math.sin(math.radians(a))
                    i, j = int((x - BOX[0]) / CELL), int((y - BOX[1]) / CELL)
                    if not (0 <= i < nx and 0 <= j < ny):
                        continue
                    z = min(level[i * ny + j], key=lambda q: abs(q - high[2]))
                    if abs(z - high[2]) < 1.5 and (i, j, z) not in seen:
                        seen = {**seen, **flood(level, nx, ny, x, y, z)}
    for low, high in ladders:
        if not has(seen, *high, 8, 1.5):
            print("    NOBODY gets to the top of the ladder at", np.round(high, 1).tolist())
    rooms = bad = 0
    for zone, h, k in t.homes:
        for r in h.rooms:
            x0, y0, x1, y1 = r["box"]
            rooms += 1
            p = k.m[:3, :3] @ np.array([(x0 + x1) / 2, (y0 + y1) / 2, h.level(r["n"])]) + k.m[:3, 3]
            size = int(min(x1 - x0, y1 - y0) / 2 / CELL)
            if not has(seen, *p, max(3, size - 1), 1.2):
                bad += 1
                print("    NOT REACHED", zone, r["name"], r["n"], np.round(p, 1).tolist())
    print("rooms", rooms, "not reached", bad)
    lost = Counter()
    n = 0
    for zone, name, m, data in store.marks:
        if name == "Container":
            n += 1
            if not has(seen, *m[:3, 3], 8, 5.2):
                lost[zone, data.get("prop"), tuple(np.round(m[:3, 3], 1).tolist())] += 1
    print("containers", n, "that one cannot get to", len(lost))
    for b in lost:
        print("   ", b)


def clashes(store):
    """Props that are more than a little inside of others or of the building."""
    things = []
    for n, (zone, name, m, _) in enumerate([*store.instances, *store.joined]):
        scale = np.linalg.norm(m[:3, 0])
        for c, t, s in store.props[name]["colliders"]:
            things.append((m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / scale) @ t, np.asarray(s) * scale, name, n))
    walls = [(np.asarray(c), np.asarray(r), np.asarray(s), zone, -1) for zone, c, r, s in store.colliders]
    every = things + walls
    mid = np.array([e[0] for e in every])
    size = np.array([np.linalg.norm(e[2]) / 2 for e in every])
    found = {}
    for i, a in enumerate(things):
        for j in np.nonzero(np.linalg.norm(mid - mid[i], axis=1) < size + size[i])[0]:
            b = every[j]
            if b[4] == a[4] or (j < len(things) and j < i):
                continue
            if {a[3], b[3]} in OK or a[3].startswith(FLAT) or b[3].startswith(FLAT):
                continue
            d = over(a, b)
            if d > 0.4 and not (a[3].startswith("Wreck") and b[3].endswith("Calle")):
                key = (a[3], a[4], b[3], b[4])
                if d > found.get(key, (0,))[0]:
                    found[key] = d, np.round(a[0], 1).tolist()
    print("CLASHES", len(found))
    zone = [q[0] for q in [*store.instances, *store.joined]]
    for (a, n, b, _), (d, at) in sorted(found.items(), key=lambda q: -q[1][0])[:70]:
        print("   ", a, "|", b, round(float(d), 2), at, "in", zone[n])


def main():
    global BOX
    what = sys.argv[sys.argv.index("--") + 1 :] or ["snow", "farm", "mine"]
    parts = os.environ.get("ONLY", "sizes,loose,clashes,reach").split(",")
    for name in what:
        start = time.time()
        store = kit.Store()
        base.library(store)
        k = kit.Kit(store, "Prueba")
        lot = name.isdigit()
        BOX = LOT if lot else TOWN
        t = loners.build(k, name)[int(name)] if lot else towns.build(k, name)
        print("=====", name)
        if "sizes" in parts:
            tris, wide = [], []
            for zone, m in store.solids.items():
                for mat, g in m.items():
                    for part in kit.split(g):
                        p = np.vstack([s[1] for s in part])
                        tris.append((sum(kit.count(s[2]) for s in part), zone, mat))
                        wide.append((float((p.max(0) - p.min(0)).max()), zone, mat))
            for n, q in store.props.items():
                for mat, g in q["solids"].items():
                    tris.append((sum(kit.count(s[2]) for s in g), n, mat))
            print("SIZES: most triangles", sorted(tris)[-2:], "widest", sorted(wide)[-1:])
        if "clashes" in parts:
            clashes(store)
        if "reach" in parts:
            reach(store, t, (0, -56) if lot else (3, 0))
        if "loose" in parts:
            n, some = loose.look(store)
            print("pieces", n, "FLOATING", len(some))
            some = [s for s in some if s[2] > 0.25 and not str(s[1][2]).startswith(("Litter", "Bricks", "Planks")) and not str(s[1][1]).startswith(("shingle", "snow"))]
            print("that show", len(some))
            for count, tag, gap, under, low, high in sorted(some, key=lambda s: -s[2])[:25]:
                print("   ", tag, count, "gap", round(gap, 2), np.round(low, 1).tolist(), np.round(high, 1).tolist())
        print("done in", round(time.time() - start), flush=True)


main()
