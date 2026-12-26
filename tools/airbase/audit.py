"""Looks for pieces that float, and for rooms that nobody can reach. Run with Blender: audit.py"""

import os
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import build
import emit
import hq
import kit
import parts


def boxes(store):
    """The bounds of each solid: low, high, what it is."""
    low, high, tag = [], [], []
    for zone, mats in store.solids.items():
        for mat, group in mats.items():
            for _, world, _, _ in group:
                low.append(world.min(0)), high.append(world.max(0)), tag.append((zone, mat, ""))
    for zone, name, m, _ in store.instances:
        p = store.props[name]
        for mat, group in p["solids"].items():
            for _, world, _, _ in group:
                w = world @ m[:3, :3].T + m[:3, 3]
                low.append(w.min(0)), high.append(w.max(0)), tag.append((zone, mat, name))
        if "meshes" in p:
            pts = []
            for _, mesh in p["meshes"]:
                v = np.empty(len(mesh.vertices) * 3)
                mesh.vertices.foreach_get("co", v)
                pts.append(v.reshape(-1, 3))
            w = np.vstack(pts) @ m[:3, :3].T + m[:3, 3]
            low.append(w.min(0)), high.append(w.max(0)), tag.append((zone, "", name))
    return np.array(low), np.array(high), tag


def groups(low, high, near=0.07):
    n = len(low)
    root = np.arange(n)

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    order = np.argsort(low[:, 0])
    a, b = low[order] - near, high[order]
    active = np.empty(0, int)
    for i in range(n):
        active = active[b[active, 0] >= a[i, 0]]
        hit = active[(a[active, 1] <= b[i, 1]) & (b[active, 1] >= a[i, 1]) & (a[active, 2] <= b[i, 2]) & (b[active, 2] >= a[i, 2])]
        r = find(order[i])
        for j in hit:
            q = find(order[j])
            if q != r:
                root[q] = r
        active = np.append(active, i)
    return np.array([find(i) for i in range(n)])


def floating(store):
    low, high, tag = boxes(store)
    print("solids", len(low))
    who = groups(low, high)
    ground = Counter(who[i] for i, t in enumerate(tag) if t[0] == "Terreno").most_common(1)[0][0]
    loose = defaultdict(list)
    for i, r in enumerate(who):
        if r != ground:
            loose[r].append(i)
    seen = Counter()
    where = {}
    for some in loose.values():
        l, h = low[some].min(0), high[some].max(0)
        t = Counter(tag[i] for i in some).most_common(1)[0][0]
        key = (t[0], t[2] or t[1], len(some))
        seen[key] += 1
        where.setdefault(key, []).append((np.round(l, 1).tolist(), np.round(h, 1).tolist()))
    print("FLOATING", sum(seen.values()))
    for key, c in seen.most_common(70):
        print(c, key, where[key][:2])


def reach(store):
    """Fills each level with a walker of 2 x 2 x 5 from its door or stairs."""
    store.props["VaultLeaf"]["colliders"].clear()  # As when the command room has opened it.
    solid = [(c, t, s) for _, c, t, s in emit.every_collider(store)]
    centre = np.array([s[0] for s in solid])
    half = np.array([np.abs(s[1]) @ (s[2] / 2) for s in solid])
    low, high = centre - half, centre + half
    step = 0.5

    def level(z, x0, y0, x1, y1, starts, goals, title):
        nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
        shut = np.zeros((nx, ny), bool)
        near = (low[:, 2] < z + 5.4) & (high[:, 2] > z + 1.3) & (high[:, 0] > x0) & (low[:, 0] < x1) & (high[:, 1] > y0) & (low[:, 1] < y1)
        pad = 0.9
        gx, gy = x0 + (np.arange(nx) + 0.5) * step, y0 + (np.arange(ny) + 0.5) * step
        for i in np.nonzero(near)[0]:
            t, h, c = solid[i][1], solid[i][2] / 2, solid[i][0]
            a0, a1 = np.searchsorted(gx, low[i, 0] - pad), np.searchsorted(gx, high[i, 0] + pad)
            b0, b1 = np.searchsorted(gy, low[i, 1] - pad), np.searchsorted(gy, high[i, 1] + pad)
            if a0 >= a1 or b0 >= b1:
                continue
            X, Y = np.meshgrid(gx[a0:a1] - c[0], gy[b0:b1] - c[1], indexing="ij")
            u, v = X * t[0, 0] + Y * t[1, 0], X * t[0, 1] + Y * t[1, 1]
            shut[a0:a1, b0:b1] |= (np.abs(u) < h[0] + pad) & (np.abs(v) < h[1] + pad) if abs(t[2, 2]) > 0.9 else True
        seen = np.zeros_like(shut)
        for x, y in starts:
            seen[int((x - x0) / step), int((y - y0) / step)] = True
        seen &= ~shut
        while True:
            more = seen.copy()
            more[1:] |= seen[:-1]
            more[:-1] |= seen[1:]
            more[:, 1:] |= seen[:, :-1]
            more[:, :-1] |= seen[:, 1:]
            more &= ~shut
            if (more == seen).all():
                break
            seen = more
        for name, (a, b, c, d) in goals.items():
            s = (slice(int((a - x0) / step), int((c - x0) / step)), slice(int((b - y0) / step), int((d - y0) / step)))
            free, got = (~shut[s]).sum(), seen[s].sum()
            flag = "" if got > 0.6 * free else "   <<<<<<"
            if got < 0.95 * free:  # Where it does not get to.
                i, j = np.nonzero(~shut[s] & ~seen[s])
                flag += f"   shut off: x {gx[s[0]][i].min():.0f} to {gx[s[0]][i].max():.0f}, y {gy[s[1]][j].min():.0f} to {gy[s[1]][j].max():.0f}"
            print(f"  {title}: {name}: {got * step * step:.0f} of {free * step * step:.0f}{flag}")

    for n in (1, 2, 3, 4, 0):
        goals = {r[1]: (r[2] + 1, r[3] - 89, r[4] - 1, r[5] - 91) for r in hq.ROOMS if r[0] == n}
        starts = [(0, -90 - 60)] if n == 1 else [(-87, -94), (87, -86)] if n else [(0, -94)]
        level(hq.level(n), -112, -158, 112, -22, starts, goals, f"HQ {n}")
    goals = {f"Barrack {i + 1}": (-502 + i * 62 - 20, -125, -502 + i * 62 + 20, -40) for i in range(6)}
    goals.update({"Hangar 1": (-535, 35, -425, 125), "Hangar 2": (-395, 35, -285, 125), "Heli 1": (285, 35, 365, 125), "Heli 2": (395, 35, 475, 125), "Tanks 1": (170, -105, 280, -20), "Tanks 2": (310, -105, 420, -20)})
    goals.update({"Arena": (-40, 40, 40, 115), "Fuel": (320, -400, 530, -335), "Skywards": (-560, -425, -330, -270), "Motor pool": (60, -425, 290, -270), "Tower": (-228, 66, -202, 82), "Runway": (-560, 295, 560, 385), "Lobby": (-38, -150, 38, -100)})
    level(0, -700, -560, 600, 440, [(0, -550)], goals, "Ground")


store = kit.Store()
parts.library(store)
start = time.time()
build.build(kit.Kit(store, "Base"))
what = sys.argv[sys.argv.index("--") + 1 :] or ["floating", "reach"]
if "floating" in what:
    floating(store)
if "reach" in what:
    reach(store)
print("audit in", round(time.time() - start))
