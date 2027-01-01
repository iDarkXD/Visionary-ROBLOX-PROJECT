"""Reviews Lost Vegas: check.py [sizes] [loose] [clashes] [reach] [module ...] -- without words, all of it.

sizes: the biggest piece. loose: what nothing holds. clashes: things inside of others. reach: that one can walk from the street to every room, every roof and
everything that can be opened."""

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
import importlib
import kit
import loose
import plan as P
import shell

TALL, STEP, HALF, CELL, THIN = 5.4, 1.6, 2, 0.6, 0.75  # Of a person, and of the grid, as in the reviews of the plant.
LOW = 2.6  # Of a person that crawls.
STARTS = {  # Where one stands in the street, and what else to look at besides the lot
    "motel": (-412, 40), "diner": (-365, -38), "signs": (-385, -274), "comet": (-156, 40), "theatre": (39, 40), "coyote": (-184, -45), "bowling": (-39, -45), "shops": (74, -45), "crown": (327, 100), "reef": (277, -45),
    "garage": (430, -72), "wheel": (430, -40), "metro": (-320, 39),
    "lights": (625, -24), "palm": (536, 40), "keep": (536, -40), "arena": (690, 30), "chapel": (690, 200), "station": (690, -200), "motors": (700, -280), "circuit": (506, -500), "fair": (150, -276), "coaster": (150, -276),
    "homes": (-400, -280), "market": (-180, -280), "clinic": (-180, -472), "school": (-400, -472),
    "mall": (-731, -282), "drivein": (-731, -104), "flats": (-731, -465), "studio": (-930, -190), "lagoon": (-930, -370), "waterpark": (-930, -560), "bridge": (5000, 5006), "airfield": (5380, 5000),
}
BOXES = {"bridge": (4970, 4985, 5030, 5345), "airfield": (4680, 4966, 5396, 5122), "diner": (-515, -150, -310, -20), "wheel": (355, -90, 505, 90), "metro": (-405, -52, -165, 52), "garage": (375, -262, 500, -40), "lights": (518, -60, 690, 60), "coaster": (-70, -655, 495, -268)}


class Free(float):
    """A floor, that knows the ceiling over it."""

    over = 1e9


def columns(solids, box, tall=TALL):
    """The floors over each cell that have room for a person."""
    global BOX
    BOX = box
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
        px, py = BOX[0] + (n // ny + 0.5) * CELL, BOX[1] + (n % ny + 0.5) * CELL
        c = sorted(cols.get(n, []))
        free, top = [], -70.0
        for lo, hi in c:
            if lo - top >= tall:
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



def region(name):
    if name in BOXES:
        return BOXES[name]
    x, y, w, d = P.LOTS[name]
    sx, sy = STARTS[name]
    return min(x - 6, sx - 6), min(y - 8, sy - 6), max(x + w + 6, sx + 6), max(y + d + 8, sy + 6)


def ways(store, every, box):
    """The ladders, and whether there is room to go up in front of them."""
    out = []
    for zone, name, m, data in store.marks:
        if name != "Ladder" or not (box[0] < m[0, 3] < box[2] and box[1] < m[1, 3] < box[3]):
            continue
        low = m[:3, 3]
        high = low + np.array([0, 0, data["height"]])
        front = m[:3, :3] @ np.array([0, -1.5, 0])
        c, half = (low + high) / 2 + front, np.array([0.7, 0.7, data["height"] / 2 - 1])
        hits = Counter(n for q, r, s, n in every if over((c, m[:3, :3], half * 2), (q, r, s)) > 0.15)
        print(f"    ladder of {data['height']:.0f} at {np.round(low, 1).tolist()}:", f"BLOCKED by {dict(hits)}" if hits else "free")
        out.append((low + front, high))
    return out


def reach(store, name):
    box = region(name)
    every = []
    for n, c, r, s in named(store):
        if n.startswith("Door"):
            continue
        c, r, s = np.asarray(c), np.asarray(r), np.asarray(s)
        e = np.abs(r) @ (s / 2)
        if c[0] + e[0] > box[0] and c[0] - e[0] < box[2] and c[1] + e[1] > box[1] and c[1] - e[1] < box[3]:
            every.append((c, r, s, n))
    level, nx, ny = columns([e[:3] for e in every], box)
    ladders = ways(store, every, box)
    seen = flood(level, nx, ny, *STARTS[name], 0)
    for _ in range(3):
        for low, high in ladders:
            if has(seen, *low, 5):
                for a in range(0, 360, 45):  # Off the ladder, to any side of its top
                    x, y = high[0] + 3 * math.cos(math.radians(a)), high[1] + 3 * math.sin(math.radians(a))
                    i, j = int((x - box[0]) / CELL), int((y - box[1]) / CELL)
                    z = min(level[i * ny + j], key=lambda q: abs(q - high[2]))
                    if abs(z - high[2]) < 5.5 and (i, j, z) not in seen:
                        seen = {**seen, **flood(level, nx, ny, x, y, z)}
    has(seen, box[0], box[1], 0)
    index = has.index
    good = bad = 0
    lost = []
    for zone, label, m, z, (a, b, c, d) in shell.ALL:
        p, q = (m @ np.array([a + 1, b + 1, 0, 1]))[:2], (m @ np.array([c - 1, d - 1, 0, 1]))[:2]
        x0, x1, y0, y1 = min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])
        if not (box[0] < x0 and x1 < box[2] and box[1] < y0 and y1 < box[3]):
            continue
        h = m[2, 3] + z
        n = sum(any(abs(v - h) < 1.4 for v in index.get((i, j), ())) for i in range(int((x0 - box[0]) / CELL), int((x1 - box[0]) / CELL) + 1) for j in range(int((y0 - box[1]) / CELL), int((y1 - box[1]) / CELL) + 1))
        if n * CELL * CELL > 0.12 * (x1 - x0) * (y1 - y0):
            good += 1
        else:
            bad += 1
            lost.append((zone, label, round(float(h), 1), [round(float(v)) for v in (x0, y0, x1, y1)], n))
    print(name, "rooms reached", good, "NOT", bad)
    for q in lost:
        print("    ROOM", q)
    n = 0
    for zone, what, m, data in store.marks:
        if what == "Container" and box[0] < m[0, 3] < box[2] and box[1] < m[1, 3] < box[3]:
            n += 1
            if not has(seen, *m[:3, 3], 9, 5.4):
                print("    CONTAINER", zone, data.get("prop"), np.round(m[:3, 3], 1).tolist())
    print("    containers", n, "highest place", round(float(max(q[2] for q in seen)), 1), "lowest", round(float(min(q[2] for q in seen)), 1))
    if os.environ.get("TRACE"):
        x, y, z = (float(v) for v in os.environ["TRACE"].split(","))
        at = min(seen, key=lambda q: math.dist((box[0] + q[0] * CELL, box[1] + q[1] * CELL, q[2]), (x, y, z)))
        print("nearest to it:", box[0] + at[0] * CELL, box[1] + at[1] * CELL, float(at[2]))


def clashes(store, zones=None):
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
    words = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    what = [w for w in words if w in ("sizes", "loose", "clashes", "reach")] or ["sizes", "loose", "clashes", "reach"]
    names = [w for w in words if w in build.MODULES] or list(build.MODULES)
    start = time.time()
    if "sizes" in what:
        store = kit.Store()
        base.library(store)
        build.build(kit.Kit(store, "Lost Vegas"))
        tris, wide = [], []
        for zone, m in store.solids.items():
            for mat, g in m.items():
                for part in kit.split(g):
                    p = np.vstack([s[1] for s in part])
                    tris.append((sum(kit.count(s[2]) for s in part), zone, mat))
                    wide.append((round(float((p.max(0) - p.min(0)).max())), zone, mat))
        print("SIZES: blocks", len(tris), "triangles", sum(t[0] for t in tris), "most", sorted(tris)[-3:], "widest", sorted(wide)[-3:])
        for n, q in store.props.items():
            for mat, g in q["solids"].items():
                tris.append((sum(kit.count(s[2]) for s in g), n, mat))
        print("with props, most", sorted(tris)[-2:], "| props put", len(store.instances), "| colliders", len(store.colliders), "| lights", len(store.lights))
        print("containers", dict(Counter(m[3].get("prop") for m in store.marks if m[1] == "Container")))
    bridge, field = P.BRIDGE, P.FIELD
    for name in names:  # These two are turned: here they are looked at straight, and far from the city.
        P.BRIDGE, P.FIELD = ((5000, 5000, 90, bridge[3]) if name == "bridge" else bridge), ((5000, 5000, 0) if name == "airfield" else field)
        shell.ALL.clear()
        store = kit.Store()
        base.library(store)
        k = kit.Kit(store, "Lost Vegas")
        if name != "streets":
            importlib.import_module(name).build(k)
        if "clashes" in what:
            print("==", name)
            if name == "streets":
                importlib.import_module(name).build(k)
            clashes(store)
        if name != "streets":
            importlib.import_module("streets").build(k)
        elif "clashes" not in what:
            importlib.import_module(name).build(k)
        if "reach" in what and name in STARTS:
            print("==", name)
            reach(store, name)
        if "loose" in what:
            store = kit.Store()
            base.library(store)
            importlib.import_module(name).build(kit.Kit(store, "Lost Vegas"))
            n, some = loose.look(store)
            print("==", name, "pieces", n, "FLOATING", len(some))
            for count, tag, gap, under, low, high in sorted(some, key=lambda s: -s[2])[:400]:
                print("   ", tag, count, "gap", round(gap, 2), np.round(low, 1).tolist(), np.round(high, 1).tolist())
        print("    done in", round(time.time() - start), flush=True)


main()
