"""Reviews the coliseum: check.py [loose] [clashes] [reach] [duel] -- without words, all of it.

loose: what nothing holds. clashes: obstacles inside of others. reach: where the public and the fighters can get to, and that they cannot get where they should
not. duel: whether the field is the same for both teams, what is seen from each place and how far the nearest cover is."""

import math
import os
import sys
import time
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import base  # noqa: F401  First: it finds the kit.
import arena
import build
import emit
import kit
import loose
import plan as P

TALL, STEP, HALF, CELL, THIN = 5.4, 1.6, 2, 0.6, 0.75  # Of a person, and of the grid, as in the reviews of the plant.
LOW = 2.6  # Of a person that crawls.
BOX = (-262, -262, 262, 262)
F = P.FLOOR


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


def reach(store):
    every = [(np.asarray(c), np.asarray(r), np.asarray(s), n) for n, c, r, s in named(store)]
    moves = lambda n: n.startswith(("Rastrillo", "Hoja"))
    # The public, with the doors and the gates of the fighters shut
    level, nx, ny = columns([(c, r, s) for c, r, s, _ in every])
    seen = flood(level, nx, ny, -255, 0, 0)
    places = {"gallery 1": (202, 0, range(80)), "gallery 2": (206, 26, [b for b in range(80) if P.left(b) >= 1]), "gallery 3": (206, 52, [b for b in range(80) if P.left(b) >= 2]),
        "walk between the stands": (153, 26, range(80)), "terrace of the glass": (117, 12, [b for b in range(80) if b % 20 not in (0, 1, 19)]), "first upper row": (162, 36, range(80)),
        "walk over the stands": (193, 52, range(80)), "over the gates": (124, 20, (0, 40)), "boxes": (117, 18, (20, 60)), "desks": (202, 0, (38, 42, 78, 2))}
    for j in range(P.ROWS_LOW):
        places[f"low row {j + 1}"] = (P.LOWER + 4 * j + 2.6, 14 + 2 * j, [b for b in range(80) if j > 2 or b % 20 not in (0, 1, 19)])
    for j in range(1, P.ROWS_HIGH):
        places[f"high row {j}"] = (P.UPPER + 4 * j + 2.6, 36 + 2 * j, range(80))
    print("PUBLIC, from the west:")
    for name, (r, z, bays) in places.items():
        bad = [b for b in bays if not has(seen, *P.polar(r, P.angle(b)), z + F, 5)]
        print(f"    {name}: {len(list(bays)) - len(bad)} of {len(list(bays))}", f"NOT REACHED at {bad}" if bad else "")
    level, nx, ny = columns([(c, r, s) for c, r, s, _ in every], LOW)
    jump = flood(level, nx, ny, -255, 0, 0, up=7.2, wide=False)
    for name, r, a, z in (("sand", 60, 45, 0), ("sand, west", 98, 180, 0), ("room of the west", 151, 184, F), ("room of the east", 151, 4, F), ("hidden, over the passage of the west", 182, 180, 11.9 + F)):
        print(f"    jumping, without passing through doors: {name}:", "REACHED, WRONG" if has(jump, *P.polar(r, a), z) else "not reached, right")
    if os.environ.get("TRACE"):  # The way to a place: TRACE=x,y,z.
        x, y, z = (float(v) for v in os.environ["TRACE"].split(","))
        at = next((q for q in jump if abs(BOX[0] + q[0] * CELL - x) < 1 and abs(BOX[1] + q[1] * CELL - y) < 1 and abs(q[2] - z) < 2), None)
        way = []
        while at:
            way.append((round(BOX[0] + at[0] * CELL, 1), round(BOX[1] + at[1] * CELL, 1), round(float(at[2]), 1), round(float(min(at[2].over, 99)), 1)))
            at = jump[at]
        print("    the way:", way if os.environ.get("ALL") else way[::4])
    # The fighters, with their gates up and the door behind them shut
    level, nx, ny = columns([(c, r, s) for c, r, s, n in every if not n.startswith("Rastrillo")])
    crawl = columns([(c, r, s) for c, r, s, n in every if not n.startswith("Rastrillo")], LOW)[0]
    for name, x in (("west", -128), ("east", 128)):
        seen = flood(level, nx, ny, x, 0, F)
        out = {"own room": (math.copysign(151, x), 6, F), "other gate": (-math.copysign(112, x), 0, F), "dais": (0, 7.5, 4), "north bridge": (0, 52, 10), "south bridge": (0, -52, 10), "wagon 1": (-42, -76, 3.05), "wagon 2": (42, 76, 3.05)}
        print(f"FIGHTERS of the {name}:", {n: "reached" if has(seen, *p) else "NOT REACHED" for n, p in out.items()})
        jumped = flood(crawl, nx, ny, x, 0, F, up=7.2, wide=False)
        far = [q for q in jumped if math.hypot(BOX[0] + (q[0] + 0.5) * CELL, BOX[1] + (q[1] + 0.5) * CELL) > 112 and abs(BOX[1] + (q[1] + 0.5) * CELL) > 18]
        print("    jumping out of the field:", "POSSIBLE, WRONG" if far else "not possible, right")
    return


def named(store):
    """Each collider with the prop, or the zone, that it belongs to."""
    for zone, c, r, s in store.colliders:
        yield zone, c, r, s
    for zone, name, m, _ in [*store.instances, *store.joined]:
        scale = np.linalg.norm(m[:3, 0])
        for c, t, s in store.props[name]["colliders"]:
            yield name, m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / scale) @ t, s * scale


def duel(store):
    """Seen from above, on a grid of one stud."""
    n = 2 * P.FIELD
    x, y = np.meshgrid(np.arange(n) - P.FIELD + 0.5, np.arange(n) - P.FIELD + 0.5, indexing="ij")
    high, foot = np.zeros((n, n)), np.zeros((n, n), bool)
    see = np.zeros((n, n), bool)  # What stops a look at the height of the eyes, 4.6.
    for name, c, r, s in named(store):
        if name in ("Arena",) or not (abs(c[0]) < 125 and abs(c[1]) < 125):
            continue
        u, v = (x - c[0]) * r[0, 0] + (y - c[1]) * r[1, 0], (x - c[0]) * r[0, 1] + (y - c[1]) * r[1, 1]
        on = (np.abs(u) < s[0] / 2 + 0.2) & (np.abs(v) < s[1] / 2 + 0.2)
        lo, hi = c[2] - s[2] / 2, c[2] + s[2] / 2
        high[on & (lo < 5)] = np.maximum(high, hi)[on & (lo < 5)]
        foot |= on & (lo < 4.8) & (hi > 1.6)
        see |= on & (lo < 4.6) & (hi > 4.6)
    field = np.hypot(x, y) < P.FIELD - 1.5
    walk = field & ~foot
    turned = lambda a: a[::-1, ::-1]
    print("SAME FOR BOTH: cells that differ between a half and the other:", int((foot != turned(foot))[field].sum()), "of", int(field.sum()))
    print(f"the field: {field.sum()} square studs, {100 * (foot & field).sum() / field.sum():.0f}% taken by obstacles")
    # From points of the sand, how far one sees to each side
    rng = np.random.default_rng(1)
    some = np.argwhere(walk & (np.hypot(x, y) < 104))
    some = some[rng.choice(len(some), 700, replace=False)]
    dirs = [(math.cos(a), math.sin(a)) for a in np.arange(72) * math.pi / 36]
    far = np.zeros((len(some), 72))
    for d, (dx, dy) in enumerate(dirs):
        alive = np.ones(len(some), bool)
        for t in range(1, 220):
            i, j = (some[:, 0] + dx * t).astype(int), (some[:, 1] + dy * t).astype(int)
            inside = (i >= 0) & (j >= 0) & (i < n) & (j < n)
            i, j = i.clip(0, n - 1), j.clip(0, n - 1)
            alive &= inside & field[i, j] & ~see[i, j]
            if not alive.any():
                break
            far[alive, d] = t
    print(f"how far one sees: middle value {np.median(far):.0f} studs, one look in ten over {np.quantile(far, 0.9):.0f}, one in a hundred over {np.quantile(far, 0.99):.0f}, the longest {far.max():.0f}")
    tall = see & field
    cover = np.argwhere(tall)
    d = np.array([np.hypot(*(cover - s).T).min() for s in some])
    print(f"nearest full cover: middle {np.median(d):.0f}, nine in ten under {np.quantile(d, 0.9):.0f}, the farthest {d.max():.0f}")
    worst = some[np.argsort(d)[-6:]] - P.FIELD
    print("    the most open places:", [tuple(int(v) for v in w) for w in worst])
    def line(a, b):
        t = np.linspace(0, 1, 500)[:, None]
        p = (np.array(a) * (1 - t) + np.array(b) * t + P.FIELD).astype(int).clip(0, n - 1)
        return not see[p[:, 0], p[:, 1]].any()
    doors = [(line((-104, a), (104, b))) for a in range(-5, 6) for b in range(-5, 6)]
    print("looks from gate to gate that nothing cuts:", sum(doors), "of", len(doors))
    seen = [tuple(int(v) for v in s - P.FIELD) for s in some if line((-104, 0), s - P.FIELD)]
    print(f"of the field, seen from a gate: {100 * len(seen) / len(some):.0f}%")
    # How long until the first meeting, by the shortest way
    steps = np.full((n, n), 1e9)
    todo = deque()
    for j in range(-4, 5):
        steps[5, P.FIELD + j] = 0
        todo.append((5, P.FIELD + j))
    while todo:
        i, j = todo.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            u, v = i + a, j + b
            c = steps[i, j] + math.hypot(a, b)
            if 0 <= u < n and 0 <= v < n and walk[u, v] and c < steps[u, v] - 1e-6:
                steps[u, v] = c
                todo.append((u, v))
    print(f"from gate to gate: {steps[n - 6, P.FIELD]:.0f} studs; the teams meet after {steps[n - 6, P.FIELD] / 2 / 16:.1f} s walking or {steps[n - 6, P.FIELD] / 2 / 24:.1f} s running")


def clashes(store):
    """Obstacles that are inside of others, or of the wall."""
    some = []
    for name, px, py, t, number in arena.placed():
        pts = np.vstack([w for g in store.props[name]["solids"].values() for _, w, _, _ in g])
        m = kit.turn(t, (px, py, 0))
        pts = pts @ m[:3, :3].T + m[:3, 3]
        some.append((name + " " + number, pts))
    print("OBSTACLES", len(some))
    for name, p in some:
        r = np.hypot(p[:, 0], p[:, 1]).max()
        if r > P.FIELD - 3:
            print("    near the wall:", name, round(float(r), 1))
    grids = [{(int(a // 1.5), int(b // 1.5)) for a, b, _ in dense(p)} for _, p in some]
    for i in range(len(some)):
        for j in range(i):
            both = grids[i] & grids[j]
            if both:
                print("    CLASH", some[i][0], some[j][0], len(both))


def dense(p):
    return p


def main():
    what = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    what = what or ["sizes", "loose", "clashes", "reach", "duel"]
    start = time.time()
    store = kit.Store()
    build.build(kit.Kit(store, "Coliseo"))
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
        names = {}
        for m in store.marks:
            names[m[1]] = names.get(m[1], 0) + 1
        print("marks", names)
        print("seats:", sum(int(2 * math.pi * (P.LOWER + 4 * j) / 2.6 * (0.93 if j > 2 else 0.8)) for j in range(P.ROWS_LOW)) + sum(int(2 * math.pi * (P.UPPER + 4 * j) / 2.6 * 0.9) for j in range(1, P.ROWS_HIGH + 1)))
    if "clashes" in what:
        clashes(store)
    if "duel" in what:
        duel(store)
    if "reach" in what:
        reach(store)
    if "loose" in what:
        n, some = loose.look(store)
        print("pieces", n, "FLOATING", len(some))
        for count, tag, gap, under, low, high in sorted(some, key=lambda s: -s[2])[:40]:
            print("   ", tag, count, "gap", round(gap, 2), np.round(low, 1).tolist(), np.round(high, 1).tolist())
    print("done in", round(time.time() - start))


main()
