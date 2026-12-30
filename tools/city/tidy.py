"""Last of all: takes away what ended inside of something else, such as a car of the street in a lamp. What is fixed stays, what is loose goes."""

import math
from collections import defaultdict

import numpy as np

FIRST = ("CratePile", "FireBarrel", "Barrier", "Cone", "Cart", "Pallet", "TrashBin", "Bin", "Plant", "Planter", "Newsstand", "Dumpster", "Sandbags", "TentSmall", "Tarp0", "ToolCart", "PantryShelf", "FilingCabinet",
         "Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0", "Taxi", "LampPost", "Palm0", "Palm1", "Palm2", "BusStop", "Workbench", "Wardrobe", "Sinks")
LEAVE = ("Autopista caída", "Obra", "Manzana")  # Zones where it is meant to be so.


def over(a, b):
    """How deep two boxes are one inside the other: 0 if they do not touch."""
    d = b[0] - a[0]
    deep = 1e9
    for u in (*a[1].T, *b[1].T, *(np.cross(u, v) for u in a[1].T for v in b[1].T)):
        n = math.sqrt(u @ u)
        if n < 1e-3:
            continue
        u = u / n
        x = np.abs(a[1].T @ u) @ a[2] / 2 + np.abs(b[1].T @ u) @ b[2] / 2 - abs(d @ u)
        if x <= 0:
            return 0
        deep = min(deep, x)
    return deep


def pairs(every, least=0.7, size=24.0):
    """every: (name, centre, turn, size, number of its prop or -1). Gives (depth, i, j) of what crosses, i always a prop."""
    cells = defaultdict(list)
    half = [np.abs(e[2]) @ e[3] / 2 for e in every]
    lows, highs = [e[1] - h for e, h in zip(every, half)], [e[1] + h for e, h in zip(every, half)]
    for n in range(len(every)):
        a, b = np.floor(lows[n] / size).astype(int), np.floor(highs[n] / size).astype(int)
        for i in range(a[0], b[0] + 1):
            for j in range(a[1], b[1] + 1):
                for q in range(a[2], b[2] + 1):
                    cells[i, j, q].append(n)
    done = set()
    for some in cells.values():
        for i in some:
            if every[i][4] < 0:
                continue
            for j in some:
                if every[j][4] == every[i][4] or (every[j][4] >= 0 and j < i) or (i, j) in done:
                    continue
                if (lows[i] + least > highs[j]).any() or (lows[j] + least > highs[i]).any():
                    continue
                done.add((i, j))
                d = over(every[i][1:4], every[j][1:4])
                if d > least:
                    yield d, i, j


def named(store):
    for zone, c, r, s in store.colliders:
        yield zone or "", np.asarray(c), np.asarray(r), np.asarray(s), -1
    for n, (zone, name, m, _) in enumerate([*store.instances, *store.joined]):
        scale = np.linalg.norm(m[:3, 0])
        for c, t, s in store.props[name]["colliders"]:
            yield name, m[:3, :3] @ c + m[:3, 3], (m[:3, :3] / scale) @ t, np.asarray(s) * scale, n


def tidy(store):
    every = list(named(store))
    base = lambda n: n.split(" ")[0]
    rank = lambda n: FIRST.index(base(n)) if base(n) in FIRST else 999
    gone = set()
    for d, i, j in sorted(pairs(every), key=lambda q: -q[0]):
        a, b = every[i], every[j]
        if a[4] in gone or b[4] in gone or b[0].startswith(LEAVE):
            continue
        k = i if b[4] < 0 or rank(a[0]) <= rank(b[0]) else j
        if rank(every[k][0]) < 999 and every[k][4] < len(store.instances):
            gone.add(every[k][4])
    at = [store.instances[n][2][:3, 3] for n in gone]
    store.instances[:] = [q for n, q in enumerate(store.instances) if n not in gone]
    store.marks[:] = [m for m in store.marks if not (m[3].get("prop") and any(np.abs(m[2][:3, 3] - p).max() < 0.1 for p in at))]
    print("taken away, for being inside of something:", len(gone))
