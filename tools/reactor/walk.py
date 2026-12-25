"""Walks through the buildings as a player would, over the real colliders: which places can be reached from the main door.

walk.py [canal | yards] -- the main building, the bridge and the ways out of the canal, or the camps in the open. A person is 5.4 high, needs 2.4 of width and climbs steps of up to 1.6.
"""

import os
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import base  # noqa: F401
import build
import emit
import kit
import plan

BOX, CELL = (60, 5, 596, 218), 0.6
ROOMS = (  # Floor, name, and a place of each room, from the middle of the main building.
    (1, "lobby", 10, -45), (1, "behind the gates", 10, -15), (1, "lockers, hall", -80, -4), (1, "lockers A", -108, -40), (1, "lockers B", -45, -40), (1, "security control", 100, -20), (1, "guards of the control", 58, -44), (1, "interview", 110, -62),
    (1, "decontamination", -70, 30), (1, "dirty clothes", -100, 60), (1, "showers", -36, 46), (1, "clean side", -12, 45), (1, "dosimetry", 30, 36), (1, "counting room", 20, 60), (1, "loading bay", 75, 35),
    (2, "cameras", -90, -55), (2, "servers of the cameras", -110, -6), (2, "guards", 0, -30), (2, "bunks", -24, -55), (2, "briefing", 20, -30), (2, "infirmary", 80, -40), (2, "isolation", 104, -60),
    (2, "armory, counter", -30, 29), (2, "armory, behind the bars", -50, 46), (2, "cells", 40, 40), (2, "cell 1", 7, 60), (2, "cell 3", 37, 60), (2, "archive", 112, 60),
    (3, "turbine hall", 0, -25), (3, "turbine control", -25, -8), (3, "south of the turbines", 0, -65), (3, "pumps", -40, 35), (3, "west of the pumps", -106, 60), (3, "generators", 60, 42),
    (4, "laboratory", 0, -20), (4, "clean room", 90, -20), (4, "samples", 100, -45), (4, "uranium, control", -82, -8), (4, "fuel store", -82, -30), (4, "waste, entrance", -30, 27), (4, "waste", -50, 45), (4, "hot cells", 60, 35), (4, "hot cell 1", 35, 68), (4, "hot cell 3", 105, 68),
    (5, "crisis room", 45, -20), (5, "secretary", 85, -15), (5, "director", 80, -50), (5, "servers, consoles", 50, 25), (5, "servers", 50, 60),
)
TALL, STEP, HALF = 5.4, 1.6, 2


def columns(store, BOX=BOX):
    """What is solid over each cell: lists of (low, high, zone)."""
    nx, ny = int((BOX[2] - BOX[0]) / CELL), int((BOX[3] - BOX[1]) / CELL)
    cols = [[] for _ in range(nx * ny)]
    for zone, c, r, s in emit.every_collider(store):
        c, r, h = np.asarray(c), np.asarray(r), np.asarray(s) / 2
        e = np.abs(r) @ h
        i0, i1 = max(0, int((c[0] - e[0] - BOX[0]) / CELL)), min(nx, int((c[0] + e[0] - BOX[0]) / CELL) + 1)
        j0, j1 = max(0, int((c[1] - e[1] - BOX[1]) / CELL)), min(ny, int((c[1] + e[1] - BOX[1]) / CELL) + 1)
        if i0 >= i1 or j0 >= j1:
            continue
        x, y = np.meshgrid(BOX[0] + (np.arange(i0, i1) + 0.5) * CELL - c[0], BOX[1] + (np.arange(j0, j1) + 0.5) * CELL - c[1], indexing="ij")
        lo, hi = np.full(x.shape, -1e9), np.full(x.shape, 1e9)
        for a in range(3):  # The vertical line of each cell against the three pairs of faces.
            u, d = r[0, a] * x + r[1, a] * y, r[2, a]
            if abs(d) < 1e-6:
                lo[np.abs(u) > h[a]] = 1e9
            else:
                p, q = (-h[a] - u) / d, (h[a] - u) / d
                lo, hi = np.maximum(lo, np.minimum(p, q)), np.minimum(hi, np.maximum(p, q))
        for i, j in zip(*np.nonzero(hi - lo > 1e-3)):
            cols[(i + i0) * ny + j + j0].append((lo[i, j] + c[2], hi[i, j] + c[2]))
    return cols, nx, ny


def floors(cols):
    out = []
    for c in cols:
        c.append((-5.0, 0.0))
        c.sort()
        free, top = [], -5.0
        for lo, hi in c:
            if lo - top >= TALL and top >= 0:
                free.append(top)
            top = max(top, hi)
        free.append(top)
        out.append(free)
    return out


def main():
    store = kit.Store()
    base.library(store)
    build.build(kit.Kit(store, "Planta"))
    cols, nx, ny = columns(store)
    level = floors(cols)
    near = lambda n, z, s: next((q for q in level[n] if abs(q - z) <= s), None)

    def wide(i, j, z):
        return all(near((i + a) * ny + j + b, z, STEP * 1.7) is not None for a, b in ((HALF, 0), (-HALF, 0), (0, HALF), (0, -HALF)))

    cell = lambda x, y: (int((x - BOX[0]) / CELL), int((y - BOX[1]) / CELL))
    mx, my = plan.BUILDINGS["main"][2:4]
    start = cell(mx, my - 86)
    z0 = near(start[0] * ny + start[1], 1, 3)
    seen, todo = {(*start, z0)}, deque([(*start, z0)])
    while todo:
        i, j, z = todo.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i + a, j + b
            if not (HALF <= u < nx - HALF and HALF <= v < ny - HALF):
                continue
            for q in level[u * ny + v]:
                if q - z <= STEP and z - q <= 4 and (u, v, q) not in seen and wide(u, v, q):
                    seen.add((u, v, q))
                    todo.append((u, v, q))
    where = {}
    for i, j, z in seen:
        where.setdefault((i, j), []).append(z)
    print("cells", len(seen))
    rx, ry = plan.BUILDINGS["reactor1"][2:4] if "reactor1" in plan.BUILDINGS else (150, 130)
    five = 69
    for title, x, y, z in (
        ("floor 5, corridor", mx - 30, my + 10, five), ("antechamber", mx - 113, my + 8, five), ("gallery of the great window", mx - 104, my - 36, five),
        ("control of reactor 1", mx - 75, my - 36.5, five), ("behind the green panel", mx - 26, my - 36, five), ("ruined control", mx - 66, my + 47, five), ("behind the ruined panel", mx - 20, my + 30, five),
        ("bridge", (rx + 82 + mx - 120) / 2, my + 10, 52), ("ring over the core", rx + 49, ry - 5, 52), ("ring, other side", rx - 49, ry, 52), ("hall", rx + 40, ry - 30, 18), ("over the core", rx + 6, ry + 4, 18.4),
        ("supervision of the hall", rx - 35, ry - 75, 18), ("pumps", rx + 40, ry + 8, 0.5), ("dosimetry", rx - 40, ry - 55, 0.5), ("equipment bay", rx + 40, ry - 60, 0.5),
        *((f"floor {n}, {name}", mx + x, my + y, 1 + 17 * (n - 1)) for n, name, x, y in ROOMS),
    ):
        i, j = cell(x, y)
        ok = any(abs(q - z) < 2 for a in range(-4, 5) for b in range(-4, 5) for q in where.get((i + a, j + b), ()))
        print("   ", title, ":", "reached" if ok else "NOT REACHED", "" if ok else [round(float(q), 1) for q in level[i * ny + j]])
    return where, nx, ny, level, wide


def trail():
    """The bridge of the canal: whether people and trucks go over it, and whether who falls to the water gets out."""
    import canal

    store = kit.Store()
    base.library(store)
    build.build(kit.Kit(store, "Planta"))
    box = (-215, -539, -95, -430)
    cols, nx, ny = columns(store, box)
    at = lambda i, j: (box[0] + (i + 0.5) * CELL, box[1] + (j + 0.5) * CELL)
    hx0, hy0, hx1, hy1 = canal.HOLE
    level = []
    for n, c in enumerate(cols):
        x, y = at(n // ny, n % ny)
        c.append((-20.0, -12.0) if hx0 < x < hx1 and hy0 < y < hy1 else (-20.0, 0.0))
        c.sort()
        free, top = [], -20.0
        for lo, hi in c:
            if lo - top >= TALL and top > -12:
                free.append(top)
            top = max(top, hi)
        level.append(free + [top])
    near = lambda i, j, z, s: next((q for q in level[i * ny + j] if abs(q - z) <= s), None)
    wide = lambda i, j, z: all(near(i + a, j + b, z, STEP * 1.7) is not None for a, b in ((HALF, 0), (-HALF, 0), (0, HALF), (0, -HALF)))
    cell = lambda x, y: (int((x - box[0]) / CELL), int((y - box[1]) / CELL))

    def flood(x, y, keep):
        i, j = cell(x, y)
        z = level[i * ny + j][-1] if keep else level[i * ny + j][0]
        seen, todo = {(i, j, z)}, deque([(i, j, z)])
        while todo:
            i, j, z = todo.popleft()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = i + a, j + b
                if HALF <= u < nx - HALF and HALF <= v < ny - HALF:
                    for q in level[u * ny + v]:
                        if q - z <= STEP and z - q <= 4 and (not keep or q > -1) and (u, v, q) not in seen and wide(u, v, q):
                            seen.add((u, v, q))
                            todo.append((u, v, q))
        return seen

    def has(seen, x, y, z):
        i, j = cell(x, y)
        return any((i + a, j + b, q) in seen for a in range(-3, 4) for b in range(-3, 4) for q in level[(i + a) * ny + j + b] if abs(q - z) < 1.7)

    dry = flood(-205, canal.BRIDGE, True)
    print("trail, from west to east without wetting one's feet:", has(dry, -110, canal.BRIDGE, 0))
    runs = []
    for i in range(cell(-192, 0)[0], cell(-128, 0)[0]):
        best = run = 0
        for j in range(cell(0, canal.BRIDGE - 10)[1], cell(0, canal.BRIDGE + 10)[1]):
            run = run + 1 if level[i * ny + j][-1] < 1.4 and level[i * ny + j][-1] > -0.3 else 0
            best = max(best, run)
        runs.append(best * CELL)
    print("narrowest free width over the bridge:", round(min(runs), 1), "(a truck is 9 wide)")
    for y in (-470, -530):
        wet = flood(canal.X, y, False)
        x = canal.T.at(canal.T.where(canal.X, y)[0])[0][0]
        print("from the bed at y =", y, ": out by the west", has(wet, x - 30, y, 0), ", by the east", has(wet, x + 30, y, 0))
    for name, m, d in ((n, m, d) for z, n, m, d in store.marks if n == "Ladder" and z == "Canal"):
        print("    ladder at", [round(float(v), 1) for v in m[:3, 3]], d)


YARDS = {  # A box, where one starts, and the places to reach.
    "camp": ((-800, 265, -545, 455), (-560, 360), {
        "west gate": (-775, 360), "fire": (-680, 353), "chief": (-672, 415), "seat of the chief": (-672, 421), "north-west shack": (-748, 416), "second shack": (-724, 418), "north-east shack": (-614, 416), "south-west shack": (-750, 304),
        "south shack": (-656, 300), "loot": (-686, 304), "truck": (-701, 318), "workshop": (-610, 302), "kitchen": (-632, 369), "generator": (-622, 326), "foot of the west post": (-749, 336), "foot of the east post": (-610, 384)}),
    "command": ((-90, -315, 80, -205), (-2, -212), {"tent of the command": (0, -262), "radios": (-12, -262), "tent to sleep": (33, -266), "generator": (-46, -280), "armored car": (40, -248)}),
    "evacuation": ((60, -380, 280, -215), (170, -222), {"first tent": (124, -330), "second tent": (146, -330), "bus at the front": (166, -256), "far cars": (240, -325), "luggage": (150, -300)}),
    "triage": ((480, -185, 595, -25), (541, -30), {"tent 1": (520, -158), "tent 2": (520, -122), "tent 3": (520, -86), "immediate": (560, -160), "delayed": (560, -122), "walking": (560, -84), "ambulances": (552, -60)}),
}


def yards():
    """The places in the open: whether each of their corners can be walked to."""
    store = kit.Store()
    base.library(store)
    build.build(kit.Kit(store, "Planta"))
    for title, (box, start, places) in YARDS.items():
        cols, nx, ny = columns(store, box)
        level = floors(cols)
        cell = lambda x, y: (int((x - box[0]) / CELL), int((y - box[1]) / CELL))
        near = lambda i, j, z: any(abs(q - z) <= STEP * 1.7 for q in level[i * ny + j])
        i, j = cell(*start)
        seen, todo = {(i, j, level[i * ny + j][0])}, deque([(i, j, level[i * ny + j][0])])
        while todo:
            i, j, z = todo.popleft()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = i + a, j + b
                if HALF <= u < nx - HALF and HALF <= v < ny - HALF:
                    for q in level[u * ny + v]:
                        if q - z <= STEP and z - q <= 4 and (u, v, q) not in seen and all(near(u + c, v + d, q) for c, d in ((HALF, 0), (-HALF, 0), (0, HALF), (0, -HALF))):
                            seen.add((u, v, q))
                            todo.append((u, v, q))
        got = {(i, j) for i, j, z in seen if z < 3}
        print(title, "cells", len(seen))
        for name, (x, y) in places.items():
            i, j = cell(x, y)
            if not any((i + a, j + b) in got for a in range(-4, 5) for b in range(-4, 5)):
                print("    NOT REACHED", name, [round(float(q), 1) for q in level[i * ny + j]])


if __name__ == "__main__":
    trail() if "canal" in sys.argv else yards() if "yards" in sys.argv else main()
