"""Reviews the city: check.py [sizes] [walk] [metro] [drive] [clashes] [loose] [only=Name] -- without words, all but loose, that is slow.

walk: that from the street one can get to every room of every building, to its crates and to its roof. metro: from a street to every station, and along the tunnel.
drive: that a car gets from each way into the city to all its crossings. clashes: things inside of others. loose: what nothing holds.
ONLY=police,fire: only those modules, as in build.py."""

import math
import os
import sys
import time
from collections import Counter, defaultdict, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import base
import build
import house
import kit
import plan as P
import things
import tidy

TALL, STEP, CELL, THIN = 5.2, 1.6, 0.7, 0.8  # Of a person, and of the grid.
SIDE = 1  # Cells free to each side of a person: some 2 studs wide.
LEAVES = ("Door", "DoorGrey", "DoorWhite", "DoorWood", "GlassDoorSlim")


class Grid:
    """The floors over each cell of a window that have room for a person."""

    def __init__(self, solids, box, cell=CELL, ground=-40):
        self.box, self.cell = box, cell
        self.nx, self.ny = nx, ny = int((box[2] - box[0]) / cell), int((box[3] - box[1]) / cell)
        cols = [[] for _ in range(nx * ny)]
        for c, r, s in solids:
            h = np.where(np.abs(r[2]) > 0.7, s, np.maximum(s, THIN)) / 2
            e = np.abs(r) @ h
            i0, i1 = max(0, int((c[0] - e[0] - box[0]) / cell)), min(nx, int((c[0] + e[0] - box[0]) / cell) + 1)
            j0, j1 = max(0, int((c[1] - e[1] - box[1]) / cell)), min(ny, int((c[1] + e[1] - box[1]) / cell) + 1)
            if i0 >= i1 or j0 >= j1:
                continue
            x, y = np.meshgrid(box[0] + (np.arange(i0, i1) + 0.5) * cell - c[0], box[1] + (np.arange(j0, j1) + 0.5) * cell - c[1], indexing="ij")
            lo, hi = np.full(x.shape, -1e9), np.full(x.shape, 1e9)
            for a in range(3):
                u, d = r[0, a] * x + r[1, a] * y, r[2, a]
                if abs(d) < 1e-6:
                    lo[np.abs(u) > h[a]] = 1e9
                else:
                    p, q = (-h[a] - u) / d, (h[a] - u) / d
                    lo, hi = np.maximum(lo, np.minimum(p, q)), np.minimum(hi, np.maximum(p, q))
            ii, jj = np.nonzero(hi - lo > 1e-3)
            for n, a, b in zip(((ii + i0) * ny + jj + j0).tolist(), (lo[ii, jj] + c[2]).tolist(), (hi[ii, jj] + c[2]).tolist()):
                cols[n].append((a, b))
        self.level = []
        for c in cols:
            c.sort()
            free, top = [], ground
            for lo, hi in c:
                if lo - top >= TALL and top > -900:
                    free.append(top)
                if hi > top:
                    top = hi
            free.append(top)
            self.level.append(free)

    def at(self, x, y):
        return int((x - self.box[0]) / self.cell), int((y - self.box[1]) / self.cell)

    def flood(self, starts, seen=None):
        level, nx, ny = self.level, self.nx, self.ny
        seen = set() if seen is None else seen
        todo = deque()
        for x, y, z in starts:
            i, j = self.at(x, y)
            if 0 <= i < nx and 0 <= j < ny:
                q = min(level[i * ny + j], key=lambda q: abs(q - z))
                if abs(q - z) < 3 and (i, j, q) not in seen:
                    seen.add((i, j, q))
                    todo.append((i, j, q))
        m = SIDE
        while todo:
            i, j, z = todo.popleft()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = i + a, j + b
                if not (m <= u < nx - m and m <= v < ny - m):
                    continue
                for q in level[u * ny + v]:
                    if -4 <= q - z <= STEP and (u, v, q) not in seen:
                        n = u * ny + v
                        for k in (n + m * ny, n - m * ny, n + m, n - m):
                            if not any(abs(p - q) < 2.8 for p in level[k]):
                                break
                        else:
                            seen.add((u, v, q))
                            todo.append((u, v, q))
        return seen


def index(seen):
    out = defaultdict(list)
    for i, j, z in seen:
        out[i, j].append(z)
    return out


def near(g, idx, x, y, z, r, off=2.0):
    i, j = g.at(x, y)
    m = int(r / g.cell)
    return any(abs(q - z) < off for a in range(-m, m + 1) for b in range(-m, m + 1) for q in idx.get((i + a, j + b), ()))


def ladders(g, store, seen):
    """Up the ladders whose foot one gets to."""
    marks = [(m[:3, 3], m, data) for zone, name, m, data in store.marks if name == "Ladder"]
    for _ in range(3):
        idx = index(seen)
        for low, m, data in marks:
            if not (g.box[0] < low[0] < g.box[2] and g.box[1] < low[1] < g.box[3]) or not near(g, idx, *low, 4, 3):
                continue
            z = low[2] + data["height"]
            for a in range(0, 360, 45):
                x, y = low[0] + 3 * math.cos(math.radians(a)), low[1] + 3 * math.sin(math.radians(a))
                g.flood([(x, y, z)], seen)
    return seen


def groups():
    """The houses, those that share their ground together: the parts of a tower."""
    out = []
    for h in house.ALL:
        p = np.array([(h.k.m @ np.array([u, v, 0, 1]))[:2] for u in (0, h.w) for v in (0, h.d)])
        b = [*p.min(0), *p.max(0)]
        for g in out:
            c = g[0]
            if min(b[2], c[2]) - max(b[0], c[0]) > 4 and min(b[3], c[3]) - max(b[1], c[1]) > 4:
                g[0] = [min(b[0], c[0]), min(b[1], c[1]), max(b[2], c[2]), max(b[3], c[3])]
                g[1].append(h)
                break
        else:
            out.append([b, [h]])
    return out


def walk(store, every, only):
    lost = Counter()
    for box, hs in groups():
        name = hs[0].name
        if only and only.lower() not in name.lower():
            continue
        own = [m[:3, 3] for zone, n, m, data in store.marks if n in ("Loot", "Container") and zone and any(zone.startswith(h.name + " ") for h in hs)]
        w = [min([box[0], *(p[0] for p in own)]) - 14, min([box[1], *(p[1] for p in own)]) - 14, max([box[2], *(p[0] for p in own)]) + 14, max([box[3], *(p[1] for p in own)]) + 14]  # With its courts
        solids = [e[1:4] for e in every if e[0] not in LEAVES and w[0] - 60 < e[1][0] < w[2] + 60 and w[1] - 60 < e[1][1] < w[3] + 60]
        g = Grid(solids, w)
        edge = [(x, y, 0.6) for x in np.arange(w[0] + 2, w[2] - 2, 6) for y in (w[1] + 2, w[3] - 2)] + [(x, y, 0.6) for y in np.arange(w[1] + 2, w[3] - 2, 6) for x in (w[0] + 2, w[2] - 2)]
        seen = ladders(g, store, g.flood(edge))
        idx = index(seen)
        miss, total = [], 0
        if os.environ.get("TRACE"):  # How high each stair is climbed, and what stands where it ends
            for h in hs:
                for st in h.stairs:
                    a = [h.k.m @ np.array([u, v, 0, 1]) for u, v in ((st[0], st[1]), (st[2], st[3]))]
                    x0, x1 = sorted((a[0][0], a[1][0]))
                    y0, y1 = sorted((a[0][1], a[1][1]))
                    got = [(i, j, z) for i, j, z in seen if x0 < w[0] + (i + 0.5) * CELL < x1 and y0 < w[1] + (j + 0.5) * CELL < y1]
                    if got:
                        i, j, z = max(got, key=lambda q: q[2])
                        x, y = w[0] + (i + 0.5) * CELL, w[1] + (j + 0.5) * CELL
                        by = Counter(e[0] for e in every if (np.abs(e[2].T @ (e[1] - (x, y, z + 3))) < e[3] / 2 + 1.5).all())
                        local = np.linalg.inv(h.k.m) @ np.array([x, y, z, 1])
                        print("     stair", h.name, st[:4], "up to", round(z, 1), "of", round(h.top, 1), "at", np.round(local[:3], 1).tolist(), dict(by))
                        at = g.at(x, y)
                        for b in range(3, -4, -1):
                            print("        ", *(",".join(f"{q:.1f}" for q in g.level[(at[0] + a) * g.ny + at[1] + b] if abs(q - z) < 9) or "-" for a in range(-3, 4)))
                    else:
                        print("     stair", h.name, st[:4], "never")
        for h in hs:
            for r in h.rooms:
                if r["kind"] == "nothing" and r["n"]:  # The empty height of a hall
                    continue
                x0, y0, x1, y1 = r["box"]
                total += 1
                ok = False
                for u in np.linspace(x0 + 2.5, x1 - 2.5, 7):
                    for v in np.linspace(y0 + 2.5, y1 - 2.5, 7):
                        q = h.k.m @ np.array([u, v, h.z[r["n"]], 1])
                        i, j = g.at(q[0], q[1])
                        ok = ok or any(abs(z - q[2]) < 1.6 for z in idx.get((i, j), ()))
                if not ok:
                    miss.append(f"{h.zone(r['n'])[len(name) - len(name):]}/{r['kind']}")
        top = max(h.top for h in hs)
        roof = sum(1 for c in idx.values() for z in c if abs(z - top) < 2.4)
        crates = [(m[:3, 3], zone, data) for zone, n, m, data in store.marks if n in ("Loot", "Container") and zone and any(zone.startswith(h.name + " ") for h in hs)]
        far = [(zone, data.get("prop") or data.get("kind"), np.round(p, 1).tolist()) for p, zone, data in crates if not near(g, idx, *p, 5.5, 5)]
        lost["rooms"] += len(miss)
        lost["crates"] += len(far)
        print(f"{name}: rooms {total - len(miss)}/{total}, roof {'yes' if roof > 40 else 'NO'} ({top:.0f}), crates {len(crates) - len(far)}/{len(crates)}", flush=True)
        by = defaultdict(list)
        for q in miss:
            z, kind = q.rsplit("/", 1)
            by[z].append(kind)
        for z, kinds in by.items():
            print("     no way to", z, dict(Counter(kinds)))
        for q in far[:6]:
            print("     crate", *q)
    print("WALK lost", dict(lost))


def metro(store, every):
    w = (-440, -522, 640, 70)
    solids = [e[1:4] for e in every if e[0] not in LEAVES and e[1][2] - (np.abs(e[2]) @ e[3])[2] / 2 < 9 and w[0] - 100 < e[1][0] < w[2] + 100 and w[1] - 100 < e[1][1] < w[3] + 100]
    g = Grid(solids, w, 0.9, ground=-999)
    starts = [(x, y, 0.6) for x in range(-420, 620, 12) for y in (-30, 30)]
    idx = index(g.flood(starts))
    for name, (x, y) in P.STATIONS.items():
        print("   station", name, "platform", near(g, idx, x, y + 16, -42.3, 14, 4), near(g, idx, x, y - 16, -42.3, 14, 4), "tracks", near(g, idx, x + 40, y, -52, 14, 8))
    g2 = Grid([*solids, (np.array([97.0, -52, 2]), np.eye(3), np.array([200.0, 90, 5]))], w, 0.9, ground=-999)  # Without the street over the bank
    deep = index({q for q in g2.flood([(62, -30, -16), (90, -30, -16)]) if q[2] < -10})
    print("   from Union Plaza to the vault of the bank, by the breach:", near(g2, deep, 101, -75, -16.2, 14, 3) if "bank" in sys.modules else "without the bank")
    if os.environ.get("TRACE"):
        for y in np.arange(-32, -58, -0.9):
            line = []
            for x in np.arange(91, 104, 0.9):
                i, j = g2.at(x, y)
                line.append(",".join(f"{q:.1f}{'*' if q in deep.get((i, j), ()) else ''}" for q in g2.level[i * g2.ny + j] if -20 < q < -8) or "-")
            print(f"{y:.1f}", *line)
    for x, y in ((-200, 0), (200, 0), (450, 0), (560, -200), (560, -400), (560, -512)):
        print("   tunnel", (x, y), near(g, idx, x, y, -52, 20, 12))


def drive(store, every):
    cell = 2.0
    x0, y0, x1, y1 = -P.X, min(g[1] for g in P.GROUNDS.values()), max(g[2] for g in P.GROUNDS.values()), max(g[3] for g in P.GROUNDS.values())
    nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
    bad = np.zeros((nx, ny), bool)
    for name, c, r, s, _ in every:
        e = np.abs(r) @ s / 2
        if c[2] + e[2] < 2.4 or c[2] - e[2] > 9:
            continue
        m = 4.4  # Half of a car, and a bit.
        i0, i1 = int((c[0] - e[0] - m - x0) / cell), int((c[0] + e[0] + m - x0) / cell) + 1
        j0, j1 = int((c[1] - e[1] - m - y0) / cell), int((c[1] + e[1] + m - y0) / cell) + 1
        i0, j0 = max(i0, 0), max(j0, 0)
        if i1 <= 0 or j1 <= 0:
            continue
        x, y = np.meshgrid(x0 + (np.arange(i0, min(i1, nx)) + 0.5) * cell - c[0], y0 + (np.arange(j0, min(j1, ny)) + 0.5) * cell - c[1], indexing="ij")
        near_ = np.ones(x.shape, bool)
        for a in range(3):
            if abs(r[2, a]) < 0.7:
                near_ &= np.abs(r[0, a] * x + r[1, a] * y) < s[a] / 2 + m
        bad[i0 : min(i1, nx), j0 : min(j1, ny)] |= near_
    cell_of = lambda x, y: (min(nx - 1, max(0, int((x - x0) / cell))), min(ny - 1, max(0, int((y - y0) / cell))))
    si, sj = cell_of(x1 - 3, 8)
    free = [(i, j) for i in range(si - 3, si + 1) for j in range(sj - 14, sj + 14) if not bad[i, j]]
    seen, todo = set(free), deque(free)
    while todo:
        i, j = todo.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i + a, j + b
            if 0 <= u < nx and 0 <= v < ny and not bad[u, v] and (u, v) not in seen:
                seen.add((u, v))
                todo.append((u, v))
    import streets
    goals = [(f"{n1} / {n2}", x, y) for part in (P.STREETS, P.OUTER, {**P.STREETS, **P.OUTER}) for x, y, _, _, n1, n2, *_ in streets.crossings(part)]
    goals += [(f"way out {n}", *at) for part in (P.ENTRIES, P.OUTER_ENTRIES) for n, (at, *_) in part.items()]
    goals += [(f"lane {i}", x, y) for i, (x, y) in enumerate(((340, -600), (50, -670), (630, -670), (50, -804), (630, -804), (130, -740), (550, -740), (630, -1022), (820, -738), (124, -990), (181, 605), (424, 620), (686, 620), (555, 800), (780, -72), (880, -120), (922, -70), (808, 66), (780, 260)))]
    for name, x, y in dict((g[0], g) for g in goals).values():
        i, j = cell_of(min(x1 - 4, max(x0 + 4, x)), min(y1 - 4, max(y0 + 4, y)))
        if not any((i + a, j + b) in seen for a in range(-14, 15) for b in range(-14, 15)):
            print("   NO CAR gets to", name, round(x), round(y))
    print("   places reviewed", len(goals))
    print("DRIVE done, cells", len(seen))


def clashes(store, every, least=0.7):
    found = {}
    for d, i, j in tidy.pairs(every, least):
        key = every[i][4], every[j][4] if every[j][4] >= 0 else every[j][0]
        if d > found.get(key, (0,))[0]:
            found[key] = d, every[i][0], every[j][0], np.round(every[i][1], 1).tolist()
    kinds = defaultdict(list)
    for d, a, b, at in found.values():
        kinds[a, b].append((round(float(d), 1), at))
    print("CLASHES", len(found), "kinds", len(kinds))
    for (a, b), v in sorted(kinds.items(), key=lambda q: (-len(q[1]), -max(q[1])[0]))[: int(os.environ.get("TOP", "90"))]:
        print("  ", len(v), a, "|", b, *(f"{d}@{p}" for d, p in sorted(v, reverse=True)[:2]))


def sizes(store):
    tris = []
    for zone, m in store.solids.items():
        for mat, g in m.items():
            for part in kit.split(g):
                tris.append((sum(kit.count(s[2]) for s in part), zone, mat))
    for n, q in store.props.items():
        tris.append((sum(kit.count(s[2]) for g in q["solids"].values() for s in g), n, "prop"))
    print("SIZES most triangles", sorted(tris)[-3:], "pieces", len(tris), "zones", len(store.solids), "props placed", len(store.instances))
    print("marks", dict(Counter(m[1] for m in store.marks)))


def main():
    words = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    only = next((w[5:] for w in words if w.startswith("only=")), None)
    what = [w for w in words if not w.startswith("only=")] or ["sizes", "walk", "metro", "drive", "clashes"]
    start = time.time()
    store = kit.Store()
    base.library(store)
    base.dark_lamps(store)
    things.props(store)
    build.build(kit.Kit(store, "Ciudad"))
    every = list(tidy.named(store))
    print("built in", round(time.time() - start), "solids", len(every), "houses", len(house.ALL), flush=True)
    if "sizes" in what:
        sizes(store)
    if "walk" in what:
        walk(store, every, only)
    if "metro" in what:
        metro(store, every)
    if "drive" in what:
        drive(store, every)
    if "clashes" in what:
        clashes(store, every)
    if "loose" in what:
        import loose
        n, some = loose.look(store)
        print("pieces", n, "FLOATING", len(some))
        kinds = defaultdict(list)
        for count, (zone, mat, prop), gap, under, low, high in some:
            kinds[prop or (zone or "").rsplit(" P", 1)[0], mat].append((round(gap, 2), np.round(low, 1).tolist(), np.round(high, 1).tolist()))
        for (what_, mat), v in sorted(kinds.items(), key=lambda q: -max(q[1])[0]):
            print("   ", len(v), what_, mat, "gap", *max(v))
    print("done in", round(time.time() - start))


main()
