"""Reviews the zone of the factories: check.py [sizes] [clashes] [reach] [drive] [loose] -- without words, all of it.

loose: what nothing holds. clashes: things inside of others. reach: that one can walk to every floor of every building and climb what has a ladder.
drive: that a lorry gets from any of the three roads to each gate and to the wharf."""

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
import shells

TALL, STEP, HALF, CELL, THIN = 5.4, 1.6, 2, 0.6, 0.75
BOX = (-280, -410, 350, 410)
NX, NY = int((BOX[2] - BOX[0]) / CELL), int((BOX[3] - BOX[1]) / CELL)


def named(store):
    for zone, c, r, s in store.colliders:
        yield zone, np.asarray(c), np.asarray(r), np.asarray(s)
    for zone, name, m, _ in [*store.instances, *store.joined]:
        scale = np.linalg.norm(m[:3, 0])
        for c, t, s in store.props[name]["colliders"]:
            yield name, m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / scale) @ t, np.asarray(s) * scale


def spans(c, r, s, thin=THIN):
    """The cells that a block is over, and from where to where."""
    h = np.where(np.abs(r[2]) > 0.7, s, np.maximum(s, thin)) / 2
    e = np.abs(r) @ h
    i0, i1 = max(0, int((c[0] - e[0] - BOX[0]) / CELL)), min(NX, int((c[0] + e[0] - BOX[0]) / CELL) + 1)
    j0, j1 = max(0, int((c[1] - e[1] - BOX[1]) / CELL)), min(NY, int((c[1] + e[1] - BOX[1]) / CELL) + 1)
    if i0 >= i1 or j0 >= j1:
        return None
    x, y = np.meshgrid(BOX[0] + (np.arange(i0, i1) + 0.5) * CELL - c[0], BOX[1] + (np.arange(j0, j1) + 0.5) * CELL - c[1], indexing="ij")
    lo, hi = np.full(x.shape, -1e9), np.full(x.shape, 1e9)
    for a in range(3):
        u, d = r[0, a] * x + r[1, a] * y, r[2, a]
        if abs(d) < 1e-6:
            lo[np.abs(u) > h[a]] = 1e9
        else:
            p, q = (-h[a] - u) / d, (h[a] - u) / d
            lo, hi = np.maximum(lo, np.minimum(p, q)), np.minimum(hi, np.maximum(p, q))
    i, j = np.nonzero(hi - lo > 1e-3)
    return i + i0, j + j0, lo[i, j] + c[2], hi[i, j] + c[2]


def columns(solids):
    who, low, high = [], [], []
    for c, r, s in solids:
        got = spans(c, r, s)
        if got:
            who.append(got[0] * NY + got[1])
            low.append(got[2])
            high.append(got[3])
    who, low, high = np.concatenate(who), np.concatenate(low), np.concatenate(high)
    keep = high > -8.9
    who, low, high = who[keep], low[keep], high[keep]
    order = np.lexsort((low, who))
    who, low, high = who[order].tolist(), low[order].tolist(), high[order].tolist()
    level = [(-9.0,)] * (NX * NY)
    n, i = len(who), 0
    while i < n:
        w, top, free = who[i], -9.0, []
        while i < n and who[i] == w:
            if low[i] - top >= TALL:
                free.append(round(top, 2))
            if high[i] > top:
                top = high[i]
            i += 1
        free.append(round(top, 2))
        level[w] = tuple(free)
    return level


def cell(x, y):
    return int((x - BOX[0]) / CELL), int((y - BOX[1]) / CELL)


def flood(level, starts, seen):
    lim = STEP * 1.7
    todo = deque()
    for x, y, z in starts:
        i, j = cell(x, y)
        q = min(level[i * NY + j], key=lambda q: abs(q - z))
        if abs(q - z) < 5.5 and (i * NY + j, q) not in seen:
            seen.add((i * NY + j, q))
            todo.append((i * NY + j, q))
    around = (HALF * NY, -HALF * NY, HALF, -HALF)
    while todo:
        n, z = todo.popleft()
        for a in (NY, -NY, 1, -1):
            m = n + a
            if not (HALF * NY <= m < (NX - HALF) * NY and HALF <= m % NY < NY - HALF):
                continue
            for q in level[m]:
                if -4 <= q - z <= STEP and (m, q) not in seen:
                    for b in around:
                        for p in level[m + b]:
                            if -lim <= p - q <= lim:
                                break
                        else:
                            break
                    else:
                        seen.add((m, q))
                        todo.append((m, q))
    return seen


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
    every = [(c, r, s, n) for n, c, r, s in named(store) if not n.startswith("Door")]
    level = columns([e[:3] for e in every])
    seen = flood(level, [(-255, 0, 0)], set())
    print("REACH: on foot from the west", len(seen))
    ladders = []
    for zone, name, m, data in store.marks:
        if name == "Ladder":
            low = m[:3, 3]
            high = low + np.array([0, 0, data["height"]])
            front = m[:3, :3] @ np.array([0, -1.5, 0])
            c, half = (low + high) / 2 + front, np.array([0.7, 0.7, data["height"] / 2 - 1])
            size = np.linalg.norm(half)
            hits = Counter(n for q, r, s, n in every if np.linalg.norm(q - c) < size + np.linalg.norm(s) / 2 and over((c, m[:3, :3], half * 2), (q, r, s)) > 0.15)
            print(f"    ladder of {data['height']:.0f} at {np.round(low, 1).tolist()}:", f"BLOCKED by {dict(hits)}" if hits else "free")
            ladders.append((low + front, high))
    index = None
    for _ in range(3):
        for low, high in ladders:
            i, j = cell(*low[:2])
            if any(((i + a) * NY + j + b, q) in seen for a in range(-5, 6) for b in range(-5, 6) for q in level[(i + a) * NY + j + b] if abs(q - low[2]) < 1.8):
                flood(level, [(high[0] + 3 * math.cos(t), high[1] + 3 * math.sin(t), high[2]) for t in np.arange(0, 6.2, 0.785)], seen)
    print("    with the ladders", len(seen))
    for name, b in shells.ALL:
        m = b.k.m
        for n in range(1, b.floors + 1):
            z = b.level(n)
            yes, no = 0, []
            for x in np.arange(1.5, b.w - 1, 1.2):
                for y in np.arange(1.5, b.d - 1, 1.2):
                    p = m @ np.array([x, y, z, 1])
                    i, j = cell(p[0], p[1])
                    for q in level[i * NY + j]:
                        if abs(q - p[2]) < 0.5:
                            if not all(any(abs(o - q) < STEP * 1.7 for o in level[i * NY + j + e]) for e in (HALF * NY, -HALF * NY, HALF, -HALF)):
                                continue  # Too near of a wall or of a thing
                            if (i * NY + j, q) in seen:
                                yes += 1
                            else:
                                no.append((x, y))
            total = yes + len(no)
            share = yes / total if total else 0
            text = f"    {name} {n}: {share:.0%} of its floor"
            if share < 0.97:
                text += "  <<<<  not at " + str([tuple(np.round(q).astype(int).tolist()) for q in no[:: max(1, len(no) // 8)]])
            print(text)
    # What is high and free, and nobody gets to: only as a number of cells
    if os.environ.get("AT"):
        for t in os.environ["AT"].split(";"):
            x, y, z = (float(v) for v in t.split(","))
            i, j = cell(x, y)
            near = [q for a in range(-4, 5) for b in range(-4, 5) for q in level[(i + a) * NY + j + b] if ((i + a) * NY + j + b, q) in seen]
            print("   at", t, level[i * NY + j], "reached around:", sorted(set(near))[:12])
    return level, seen


def drive(store):
    """A lorry 9 wide and 13 high: where its middle can go, on the ground."""
    c2 = 1.2
    nx, ny = int((BOX[2] - BOX[0]) / c2), int((BOX[3] - BOX[1]) / c2)
    bad = np.zeros((nx, ny), bool)
    for n, c, r, s in named(store):
        if n in ("Cone", "Bench", "Bin"):
            continue
        got = spans(c, r, s, 0.3)
        if got is None:
            continue
        i, j, lo, hi = got
        k = (hi > 0.95) & (lo < 13)
        bad[np.minimum(i[k] // 2, nx - 1), np.minimum(j[k] // 2, ny - 1)] = True
    bad[int((306 - BOX[0]) / c2) :, :] = True
    bad[int((270 - BOX[0]) / c2) :, : int((16 - BOX[1]) / c2)] = True
    grown = bad.copy()
    n = 4  # 4.8 to each side
    for a in range(-n, n + 1):
        for b in range(-n, n + 1):
            if a * a + b * b <= n * n:
                grown |= np.roll(np.roll(bad, a, 0), b, 1)
    at = lambda x, y: (int((x - BOX[0]) / c2), int((y - BOX[1]) / c2))
    seen = np.zeros_like(bad)
    todo = deque([at(-262, -2)])
    seen[todo[0]] = True
    while todo:
        i, j = todo.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i + a, j + b
            if 0 <= u < nx and 0 <= v < ny and not seen[u, v] and not grown[u, v]:
                seen[u, v] = True
                todo.append((u, v))
    spots = {"Bridge": (266, 0), "South": (0, -392), "Steel gate": (182, 180), "Steel hall": (78, 60), "Steel yard": (150, 150), "Cars gate": (-62, 45), "Arms gate": (-172, 248), "Cement gate": (120, 252), "Chemical gate": (154, -44), "Mill gate": (-76, -44),
             "Cannery gate": (86, -248), "Cannery docks": (212, -246), "Sawmill gate": (-158, -250), "Sawmill shed": (-34, -282), "Wharf": (290, 110), "Wharf north": (285, 176), "Kiln Street west": (-240, 212), "Kiln Street east": (240, 212), "Cannery Street west": (-240, -212), "Cannery Street east": (240, -212), "Mill Street north": (0, 370)}
    print("DRIVE, a lorry from the west road:")
    for n, (x, y) in spots.items():
        i, j = at(x, y)
        ok = seen[i - 4 : i + 5, j - 4 : j + 5].any()
        print("   ", "arrives    " if ok else "NOT ARRIVED", n)
    if os.environ.get("MAP"):
        im = np.zeros((ny, nx, 4), np.float32)
        im[..., 3] = 1
        im[bad.T] = (0.8, 0.2, 0.1, 1)
        im[(seen & ~bad).T] = (0.2, 0.8, 0.3, 1)
        i = bpy.data.images.new("m", nx, ny)
        i.pixels = im.ravel()
        i.filepath_raw, i.file_format = os.environ["MAP"], "PNG"
        i.save()


def clashes(store):
    """Props that are more than a little inside of others or of the buildings."""
    things = []
    for n, (zone, name, m, _) in enumerate([*store.instances, *store.joined]):
        scale = np.linalg.norm(m[:3, 0])
        for c, t, s in store.props[name]["colliders"]:
            things.append((m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / scale) @ t, np.asarray(s) * scale, name, n))
    every = things + [(np.asarray(c), np.asarray(r), np.asarray(s), zone, -1) for zone, c, r, s in store.colliders]
    mid = np.array([e[0] for e in every])
    size = np.array([np.linalg.norm(e[2]) / 2 for e in every])
    found = {}
    for i, a in enumerate(things):
        for j in np.nonzero(((mid - mid[i]) ** 2).sum(1) < (size + size[i]) ** 2)[0]:
            b = every[j]
            if b[4] == a[4] or (j < len(things) and j < i):
                continue
            d = over(a, b)
            if d > 0.35:
                key = (a[3], a[4], b[3], b[4])
                if d > found.get(key, (0,))[0]:
                    found[key] = d, np.round(a[0], 1).tolist(), "other", np.round(b[0], 1).tolist(), np.round(np.abs(b[1]) @ b[2], 1).tolist()
    print("CLASHES", len(found))
    for (a, _, b, _), (d, *at) in sorted(found.items(), key=lambda q: -q[1][0]):
        print("   ", a, "|", b, round(float(d), 2), *at)


def main():
    what = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    what = what or ["sizes", "clashes", "reach", "drive", "loose"]
    start = time.time()
    store = kit.Store()
    base.library(store)
    build.build(kit.Kit(store, "Fábricas"))
    if "sizes" in what:
        tris = []
        for zone, m in store.solids.items():
            for mat, g in m.items():
                for part in kit.split(g):
                    tris.append((sum(kit.count(s[2]) for s in part), zone, mat))
        used = {n for _, n, _, _ in [*store.instances, *store.joined]}
        for n in used:
            for mat, g in store.props[n]["solids"].items():
                tris.append((sum(kit.count(s[2]) for s in g), n, mat))
        print("SIZES: most triangles", sorted(tris)[-3:], "props in use", len(used), "marks", dict(Counter(m[1] for m in store.marks)))
    if "clashes" in what:
        clashes(store)
    if "reach" in what:
        reach(store)
    if "drive" in what:
        drive(store)
    if "loose" in what:
        n, some = loose.look(store)
        print("LOOSE: pieces", n, "FLOATING", len(some))
        same = {}
        for s in some:
            same.setdefault((s[1], s[0]), []).append(s)
        for (tag, count), g in sorted(same.items(), key=lambda q: -max(s[2] for s in q[1])):
            print("   ", len(g), "x", *tag, count, "gaps", sorted({round(s[2], 2) for s in g})[-6:], *[np.round([*s[4], *s[5]], 1).tolist() for s in g[:3]])
    print("done in", round(time.time() - start))


main()
