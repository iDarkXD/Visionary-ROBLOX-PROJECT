"""Walks through the buildings as a player would, over the real colliders: which places can be reached from the main door.

walk.py [canal | yards | zones] -- the main building, the bridge and the ways out of the canal, the camps in the open, or the other buildings and yards. A person is 5.4 high, needs 2.4 of width and climbs steps of up to 1.6.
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
THIN = 0.75  # What is thinner than a cell could fall between two of its middles: rails, fences and glass are taken as this wide.


def columns(store, BOX=BOX):
    """What is solid over each cell: lists of (low, high, zone)."""
    nx, ny = int((BOX[2] - BOX[0]) / CELL), int((BOX[3] - BOX[1]) / CELL)
    cols = [[] for _ in range(nx * ny)]
    for zone, c, r, s in emit.every_collider(store):
        c, r, h = np.asarray(c), np.asarray(r), np.maximum(np.asarray(s), THIN) / 2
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
        ("machines of the roof", mx - 10, my - 4, 86), ("roof, north edge", mx - 10, my + 66, 86),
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


UP2 = 17.36
ZONES = {  # The same, with the height of the place where it is not the ground.
    "control": ((-80, -175, 60, -65), (-70, -140), {"undress": (-46, -140), "showers": (-19, -140), "dress": (4, -140), "measure": (32, -140), "out at the east": (50, -140), "wash, west": (-50, -100), "wash, east": (34, -100)}),
    "medical": ((580, -170, 735, -50), (588, -110), {
        "corridor": (640, -110), "wait": (610, -128), "ward": (662, -130), "pharmacy": (700, -140), "surgery 1": (618, -94), "surgery 2": (640, -96), "wash": (668, -92), "x-ray": (690, -90), "east door": (728, -110),
        "upper corridor": (640, -110, UP2), "isolation": (640, -128, UP2), "doctors": (671, -128, UP2), "director": (714, -128, UP2), "laboratory": (620, -94, UP2), "staff": (655, -96, UP2), "beds": (700, -84, UP2)}),
    "fire": ((605, 20, 750, 172), (612, 61), {"engines": (660, 61), "gear": (716, 36), "alarms": (722, 60), "canteen": (716, 86), "helipad": (700, 146, 2.4)}),
    "fuel": ((80, -155, 260, -25), (90, -114), {"hall": (122, -125), "casks": (126, -78), "deck, north": (190, -50, 5.3), "deck, south": (200, -108, 5.3), "control": (222, -128), "east door": (238, -126)}),
    "workshop": ((365, 215, 640, 355), (372, 275), {"machines": (420, 262), "rotor": (440, 273), "office": (391, 325), "stores": (560, 290), "racks": (612, 296), "south gate": (430, 234)}),
    "substation": ((430, 375, 730, 620), (580, 382), {"transformers": (482, 456), "north": (580, 570), "relays": (478, 580), "pickup": (540, 402)}),
    "tanks": ((435, 612, 690, 705), (684, 632), {"valves": (513, 633), "between": (513, 672), "top of the first": (474, 668, 36)}),
    "pump house 1": ((165, 255, 290, 385), (199, 262), {"pumps": (222, 284), "gate": (252, 298), "behind the pumps": (228, 302), "intake": (205, 350)}),
    "checkpoint": ((-125, -245, -30, -65), (-50, -200), {"the way of the convoy": (-104, -194), "out of the control": (-72, -140), "wash gate": (-84, -100), "beyond the wash gate": (-104, -100)}),
    "service gate": ((-885, -245, -795, -155), (-805, -200), {"out": (-875, -196), "booth": (-816, -228)}),
    "waste": ((-775, -185, -585, -15), (-590, -90), {"vault 1": (-724, -62), "vault 2": (-680, -62), "vault 3": (-630, -64), "between the trenches": (-706, -113), "middle": (-680, -94)}),
    "turbine hall 2": ((-660, -60, -410, 300), (-560, 275), {"north gate": (-559, 222), "shift engineer": (-588, 218), "on the base of TG-4": (-549, 205, 5.5), "west aisle, north": (-592, 185), "rotor": (-588, 128), "breach of the west": (-603, 118),
        "west aisle, south": (-584, 30), "on the base of TG-3": (-560, 5, 5.5), "south gate": (-566, -14), "south door": (-592, -14), "east, south": (-528, 60), "pipes": (-520, 128), "east, north": (-530, 190), "yard at the east": (-480, 120)}),
    "graveyard": ((-770, 505, -510, 670), (-640, 512), {"between the first rows": (-640, 568), "between the last rows": (-640, 612), "west": (-752, 612), "helicopter": (-590, 600)}),
    "parking": ((400, -385, 720, -220), (560, -228), {"middle": (560, -305), "west": (430, -305), "east": (690, -305), "south": (560, -360)}),
}


def yards(YARDS=YARDS):
    """The places in the open: whether each of their corners can be walked to."""
    store = kit.Store()
    base.library(store)
    build.build(kit.Kit(store, "Planta"))
    only = [t for t in YARDS if t in sys.argv]
    for title, (box, start, places) in YARDS.items():
        if only and title not in only:
            continue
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
        print(title, "cells", len(seen))
        for name, (x, y, *up) in places.items():
            i, j = cell(x, y)
            got = {(a, b) for a, b, z in seen if (abs(z - up[0]) < 3 if up else z < 3)}
            if not any((i + a, j + b) in got for a in range(-4, 5) for b in range(-4, 5)):
                print("    NOT REACHED", name, [round(float(q), 1) for q in level[i * ny + j]])
        if "map" in sys.argv:  # Seen from above: . not reached, and the height of what is.
            top = {}
            for i, j, z in seen:
                top[i, j] = max(z, top.get((i, j), -9))
            for j in range(ny - 1, 0, -4):
                print("".join(f"{min(9, int(top[i, j] / 4))}" if (i, j) in top else "." for i in range(0, nx, 2)))


def lake():
    """The toxic lake: whether one walks around it without wetting one's feet, what one reaches there, and where who falls gets out."""
    import basin
    import canal
    import lake as it

    store = kit.Store()
    base.library(store)
    k = kit.Kit(store, "Planta")
    canal.build(k)
    it.build(k)
    B = basin.get()
    box = (-205, -935, 345, -500)
    cols, nx, ny = columns(store, box)
    at = lambda i, j: (box[0] + (i + 0.5) * CELL, box[1] + (j + 0.5) * CELL)
    LEVEL = canal.LAKE
    level, wet = [], []
    for n, c in enumerate(cols):
        x, y = at(n // ny, n % ny)
        bed = canal.ground(x, y) - (B.under(x, y) if basin.inside(x, y) else 0)
        c.append((-60.0, bed))
        c.sort()
        free, top = [], -60.0
        for lo, hi in c:
            if lo - top >= TALL and top > -59:
                free.append(top)
            top = max(top, hi)
        free = free + [top]
        wet.append([LEVEL - 2.2 if q < LEVEL - 2.2 else q for q in free])  # Who swims has the feet there.
        level.append([q for q in free if q > LEVEL - 0.6])
    cell = lambda x, y: (int((x - box[0]) / CELL), int((y - box[1]) / CELL))

    def flood(levels, x, y):
        near = lambda i, j, z: any(abs(q - z) <= STEP * 1.7 for q in levels[i * ny + j])
        i, j = cell(x, y)
        seen, todo = {(i, j, levels[i * ny + j][0])}, deque([(i, j, levels[i * ny + j][0])])
        while todo:
            i, j, z = todo.popleft()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = i + a, j + b
                if HALF <= u < nx - HALF and HALF <= v < ny - HALF:
                    for q in levels[u * ny + v]:
                        if q - z <= STEP and z - q <= 4 and (u, v, q) not in seen and all(near(u + c, v + d, q) for c, d in ((HALF, 0), (-HALF, 0), (0, HALF), (0, -HALF))):
                            seen.add((u, v, q))
                            todo.append((u, v, q))
        return seen

    def has(seen, x, y, z=None, r=4):
        i, j = cell(x, y)
        return any((i + a, j + b, q) in seen for a in range(-r, r + 1) for b in range(-r, r + 1) for q in level[(i + a) * ny + j + b] if z is None or abs(q - z) < 1.5)

    dry = flood(level, 120, -508)
    for name, m, _ in it.PLACES:
        print("   ", name, ":", "reached" if has(dry, *m) else "NOT REACHED")
    line = B.line(20.0, 1.0)
    ring = [p for p in line if B._at(B.canal, *p) < 0.02]
    print("around it, 20 from the water:", sum(has(dry, *p, r=6) for p in ring), "of", len(ring), "places; the west side, from the south:", has(dry, -140, -740, r=8))
    swim = flood(wet, 80, -720)
    out = [has(swim, *(np.array(p) + B.away(*p) * 5), r=2) for p in B.line(0.0, 1.0) if B._at(B.canal, *p) < 0.02]
    print("who falls gets out:", sum(out), "of", len(out), "places of the shore; to the trail:", has(swim, 120, -508))


if __name__ == "__main__":
    lake() if "lake" in sys.argv else trail() if "canal" in sys.argv else yards() if "yards" in sys.argv else yards(ZONES) if "zones" in sys.argv else main()
