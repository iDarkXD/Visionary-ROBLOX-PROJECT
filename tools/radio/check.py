"""Reviews the radio station: check.py [sizes] [loose] [clashes] [reach] -- without words, all of it.

loose: what nothing holds. clashes: things inside of others. reach: that one can walk to every room and climb to the platform, and from outside only come in by the
gate and by the breach."""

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
import build
import kit
import loose
import plan as P
import shell

TALL, STEP, HALF, CELL, THIN = 5.4, 1.6, 2, 0.6, 0.75  # Of a person, and of the grid, as in the reviews of the plant.
LOW = 2.6  # Of a person that crawls.
BOX = (-215, -175, 200, 165)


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


def climb(every):
    """The ladders, and whether there is room to go up in front of them."""
    out = []
    for zone, name, m, data in STORE.marks:
        if name != "Ladder":
            continue
        low = m[:3, 3]
        high = low + np.array([0, 0, data["height"]])
        front = m[:3, :3] @ np.array([0, -1.5, 0])
        c, half = (low + high) / 2 + front, np.array([0.7, 0.7, data["height"] / 2 - 1])
        hits = Counter(n for q, r, s, n in every if over((c, m[:3, :3], half * 2), (q, r, s)) > 0.15)
        print(f"    ladder of {data['height']:.0f} at {np.round(low, 1).tolist()}:", f"BLOCKED by {dict(hits)}" if hits else "free")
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


def reach(store):
    every = [(np.asarray(c), np.asarray(r), np.asarray(s), n) for n, c, r, s in named(store) if not n.startswith("Door")]
    level, nx, ny = columns([e[:3] for e in every])
    ladders = climb(every)
    seen = flood(level, nx, ny, 0, -165, 0)
    for _ in range(3):
        for low, high in ladders:
            if has(seen, *low, 5):
                for a in range(0, 360, 45):  # Off the ladder, to any side of its top
                    x, y = high[0] + 3 * math.cos(math.radians(a)), high[1] + 3 * math.sin(math.radians(a))
                    i, j = int((x - BOX[0]) / CELL), int((y - BOX[1]) / CELL)
                    z = min(level[i * ny + j], key=lambda q: abs(q - high[2]))
                    if abs(z - high[2]) < 5.5 and (i, j, z) not in seen:
                        seen = {**seen, **flood(level, nx, ny, x, y, z)}
    x0, y0 = P.MAIN
    places = {name: (x0 + (a + c) / 2, y0 + (b + d) / 2, P.level(n)) for name, n, (a, b, c, d) in rooms_of()}
    for i, (x, y) in enumerate(P.BARRACKS):
        places[f"Barrack {i + 1}"] = (x, y - 50, 0.5)
    places |= {"Garajes": (P.GARAGE[0], P.GARAGE[1] - 30, 0.5), "Taller": (P.WORKSHOP[0], P.WORKSHOP[1] - 20, 0.5), "Techo de la central": (x0 + 100, y0 + 12, P.ROOF), "Garita": (30.6, -127, 0.5)}
    for zone, name, m, data in store.marks:
        if name in ("Stand", "CardIssuer", "Generator", "Batteries", "Rest"):
            places[f"{name} {np.round(m[:3, 3]).tolist()}"] = tuple(m[:3, 3])
    for n, p in places.items():
        r = 14 if n[:2] in ("Co", "Sa", "Of", "Co", "Es") else 9
        print("   ", "reached    " if has(seen, *p, r, 2) else "NOT REACHED", n)
    bad = Counter()
    for zone, name, m, data in store.marks:
        if name == "Container" and not has(seen, *m[:3, 3], 9, 4):
            bad[zone, data.get("prop"), tuple(np.round(m[:3, 3]).tolist())] += 1
    print("containers that one cannot get to:", len(bad))
    for b in bad:
        print("   ", b)
    if os.environ.get("TRACE"):
        x, y, z = (float(v) for v in os.environ["TRACE"].split(","))
        at = min(seen, key=lambda q: math.dist((BOX[0] + q[0] * CELL, BOX[1] + q[1] * CELL, q[2]), (x, y, z)))
        print("nearest to it:", BOX[0] + at[0] * CELL, BOX[1] + at[1] * CELL, float(at[2]))
    # With both ways in shut, jumping: nobody gets inside.
    shut = [(np.array([0.0, -P.Y, 15]), np.eye(3), np.array([2 * P.GATE, 3, 30.0])), (np.array([-P.X, sum(P.BREACH) / 2, 15]), np.eye(3), np.array([44.0, 48, 30]))]
    level, nx, ny = columns([e[:3] for e in every] + shut, LOW)
    jump = flood(level, nx, ny, 0, -165, 0, up=7.2, wide=False)
    print("jumping from outside, with the gate and the breach shut:", "GETS IN, WRONG" if has(jump, 0, -60, 0) else "stays outside, right")


def rooms_of():
    for r in shell.ROOMS:
        yield r[1], r[0], tuple(r[2:6])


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
            d = over(a, b)
            if d > 0.3:
                key = (a[3], a[4], b[3], b[4])
                if d > found.get(key, (0,))[0]:
                    found[key] = d, np.round(a[0], 1).tolist()
    print("CLASHES", len(found))
    for (a, _, b, _), (d, at) in sorted(found.items(), key=lambda q: -q[1][0]):
        print("   ", a, "|", b, round(float(d), 2), at)


def main():
    global STORE
    what = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    what = what or ["sizes", "loose", "clashes", "reach"]
    start = time.time()
    STORE = store = kit.Store()
    base.library(store)
    build.build(kit.Kit(store, "Torre de radio"))
    if "sizes" in what:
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
        print("SIZES: most triangles", sorted(tris)[-2:], "widest", sorted(wide)[-2:])
        print("marks", dict(Counter(m[1] for m in store.marks)), dict(Counter(m[3].get("prop") for m in store.marks if m[1] == "Container")))
    if "clashes" in what:
        clashes(store)
    if "reach" in what:
        reach(store)
    if "loose" in what:
        n, some = loose.look(store)
        print("pieces", n, "FLOATING", len(some))
        for count, tag, gap, under, low, high in sorted(some, key=lambda s: -s[2])[:60]:
            print("   ", tag, count, "gap", round(gap, 2), np.round(low, 1).tolist(), np.round(high, 1).tolist())
    print("done in", round(time.time() - start))


main()
