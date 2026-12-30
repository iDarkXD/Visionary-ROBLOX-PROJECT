"""Nothing in the air, nothing inside another thing, and every place within the reach of a person. Run it with run.sh."""

import os
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: F401  First: it finds the other generators.

sys.path.append(common.TOOLS + "/reactor")
import bpy
import numpy as np

import audit  # Of the plant.
import emit
import kit
import layout
import loose
import make
import walk

bpy.ops.wm.read_factory_settings(use_empty=True)
store = kit.Store()
common.library(store)
k = kit.Kit(store, "Campamento")
make.build(k)
BOX = (-262, -250, 252, 246)
STAIRS, NEAR = walk.STEP, 6.0


def reach():
    cols, nx, ny = walk.columns(store, BOX)
    level = walk.floors(cols)
    cell = lambda x, y: (int((x - BOX[0]) / walk.CELL), int((y - BOX[1]) / walk.CELL))
    H = walk.HALF

    def near(n, z, s):
        return any(abs(q - z) <= s for q in level[n])

    def wide(i, j, z):
        return all(near((i + a) * ny + j + b, z, STAIRS * 1.7) for a, b in ((H, 0), (-H, 0), (0, H), (0, -H)))

    i, j = cell(-200, -14)
    seen, todo = {(i, j, 0.0)}, deque([(i, j, 0.0)])
    while todo:
        i, j, z = todo.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i + a, j + b
            if not (H <= u < nx - H and H <= v < ny - H):
                continue
            for q in level[u * ny + v]:
                if q - z <= STAIRS and z - q <= 4 and (u, v, q) not in seen and wide(u, v, q):
                    seen.add((u, v, q))
                    todo.append((u, v, q))
    where = np.array(sorted(seen), float)
    where[:, 0] = BOX[0] + (where[:, 0] + 0.5) * walk.CELL
    where[:, 1] = BOX[1] + (where[:, 1] + 0.5) * walk.CELL
    print("cells", len(where))
    bad = {}
    total = {}
    for zone, name, m, data in store.marks:
        if name == "Vehicle":
            continue
        p = m[:3, 3]
        near_ = where[np.abs(where[:, 2] - p[2]) < (9 if name == "Fire" else 3.2)]
        d = np.hypot(near_[:, 0] - p[0], near_[:, 1] - p[1]).min() if len(near_) else 99
        most = {"Tent": 3.5, "Lookout": 3, "Outpost": 12, "Guard": 2, "Leader": 2, "Gate": 1.5, "Fire": 12, "Crop": 7, "CapturedZombie": 8, "Alarm": 8}.get(name, NEAR)
        total[name] = total.get(name, 0) + 1
        if d > most:
            bad.setdefault(name, []).append((zone, np.round(p, 1).tolist(), round(float(d), 1), data))
    print("REACHED of each kind", total)
    print("NOT REACHED", sum(map(len, bad.values())))
    for name, some in bad.items():
        for q in some:
            print("  ", name, *q)
    high = where[where[:, 2] > 8.5]
    for title, x, y, z in [("walk of the west wall, north", -152, 60, 9.6), ("walk of the west wall, south", -152, -65, 9.6)] + [(f"tower {i + 1}", x, y, 28) for i, (x, y, *_) in enumerate(layout.TOWERS)]:
        d = high[(np.abs(high[:, 2] - z) < 1.5) & (np.hypot(high[:, 0] - x, high[:, 1] - y) < 9)]
        print("  ", title, "reached" if len(d) else "NOT REACHED", len(d))
    # Whether someone could go out by somewhere that is not a gate, walking.
    return where


def ground():
    g = k.of("Terreno").ghost()
    g.box("soil", -400, -400, -1, 400, 400, 0)
    loose.outside = lambda p: False


def sizes():
    big = []
    names = {n for _, n, _, _ in store.instances}
    count = lambda faces: sum(len(f) - 2 for f in faces)
    for n in names:
        p = store.props[n]
        for mat, group in p["solids"].items():
            big.append((sum(count(f) for _, _, f, _ in group), n, mat))
        for mat, mesh in p.get("meshes", ()):
            big.append((sum(len(q.vertices) - 2 for q in mesh.polygons), n, mat))
    print("biggest pieces of props", sorted(big)[-4:])
    print("props", len(names), "instances", len(store.instances), "chests", sum(1 for m in store.marks if str(m[3].get("prop", "")).startswith("Chest")), "containers", sum(1 for m in store.marks if m[1] == "Container"))


print("PLAN", layout.plan() or "nothing collides")
sizes()
reach()
audit.LOCAL = {n: audit.local(p) for n, p in store.props.items()}
audit.clashes(store)
ground()
audit.floating(store)
