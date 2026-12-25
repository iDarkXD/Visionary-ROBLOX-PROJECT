"""That a truck gets from the main gate to every place that needs it, and that the boss has room to move. Run with run.sh

Flat, over the ground: what stands between 1.7 and 9 studs high stops a vehicle. A vehicle is a circle as wide as it (11), so
where it turns there may be less room than this says: what turns in a tight place has to be looked at one by one."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import base
import build
import emit
import kit
import plan

X0, Y0, X1, Y1 = -880, -560, 800, 790
LOW, HIGH = 1.7, 9
PLACES = {
    "crossroads": (334, -207), "loading dock": (598, 204), "fire station": (618, 61), "medical": (580, -110), "workshop": (430, 225), "workshop, west": (368, 285), "fuel store": (92, -90), "reactor 1, gate": (182, 38), "substation": (580, 384),
    "substation, inside": (580, 400), "tanks": (560, 615), "wash, clean side": (48, -100), "waste": (-592, -90), "pump house 2": (-105, -330), "graveyard": (-640, 515), "staff parking": (560, -310), "visitors": (200, -320), "helipad": (636, 134), "main door": (470, 20), "ring, north": (200, 735),
    "ring, west": (-815, 300), "service gate": (-845, -200), "camp": (-790, 360), "zone of the boss": (-330, -120), "tower 1": (130, 340), "pump house 1": (252, 330), "out by the service gate": (-868, -193), "beyond the checkpoint": (-108, -193),
}


def blocked(store, low=LOW, high=HIGH):
    nx, ny = X1 - X0, Y1 - Y0
    out = np.zeros((nx, ny), bool)
    xs, ys = np.arange(nx) + X0 + 0.5, np.arange(ny) + Y0 + 0.5
    for _, c, r, s in emit.every_collider(store):
        c, r = np.asarray(c), np.asarray(r)
        h = np.maximum(np.asarray(s), 1.5) / 2
        e = np.abs(r) @ h
        if c[2] - e[2] > high or c[2] + e[2] < low:
            continue
        i0, i1 = max(0, int(c[0] - e[0] - X0)), min(nx, int(c[0] + e[0] - X0) + 2)
        j0, j1 = max(0, int(c[1] - e[1] - Y0)), min(ny, int(c[1] + e[1] - Y0) + 2)
        if i0 >= i1 or j0 >= j1:
            continue
        x, y = np.meshgrid(xs[i0:i1] - c[0], ys[j0:j1] - c[1], indexing="ij")
        lo, hi = np.full(x.shape, -1e9), np.full(x.shape, 1e9)
        for a in range(3):  # Where a line straight up goes through the box.
            u, q = r[0, a] * x + r[1, a] * y, r[2, a]
            if abs(q) < 1e-6:
                lo[np.abs(u) > h[a]] = 1e9
            else:
                p, w = (-h[a] - u) / q, (h[a] - u) / q
                lo, hi = np.maximum(lo, np.minimum(p, w)), np.minimum(hi, np.maximum(p, w))
        out[i0:i1, j0:j1] |= (hi - lo > 1e-3) & (lo + c[2] < high) & (hi + c[2] > low)
    return out


def grown(b, r):
    out = b.copy()
    nx, ny = b.shape
    n = int(r)
    for a in range(-n, n + 1):
        for c in range(-n, n + 1):
            if a * a + c * c <= r * r:
                out[max(0, a) : nx + min(0, a), max(0, c) : ny + min(0, c)] |= b[max(0, -a) : nx - max(0, a), max(0, -c) : ny - max(0, c)]
    return out


def flood(free, x, y):
    seen = np.zeros_like(free)
    todo = [(int(x - X0), int(y - Y0))]
    if not free[todo[0]]:
        print("  the start is blocked", x, y)
        return seen
    seen[todo[0]] = True
    while todo:
        i, j = todo.pop()
        for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= u < free.shape[0] and 0 <= v < free.shape[1] and free[u, v] and not seen[u, v]:
                seen[u, v] = True
                todo.append((u, v))
    return seen


def near(seen, x, y, n=3):
    i, j = int(x - X0), int(y - Y0)
    return seen[i - n : i + n + 1, j - n : j + n + 1].any()


def arena(b):
    ax, ay = plan.BUILDINGS["arena"][2:4]
    for wide in (10, 14, 18):
        free = ~grown(b, wide / 2)
        seen = flood(free, ax, ay)
        ways = {n: near(seen, ax + x, ay + y, 6) for n, x, y in (("south", 0, -85), ("east", 72, 6), ("west", -78, 10), ("north", 0, 62))}
        x, y = np.meshgrid(np.arange(X0, X1) + 0.5 - ax, np.arange(Y0, Y1) + 0.5 - ay, indexing="ij")
        inside = np.hypot(x, y) < 70
        print(f"  a boss {wide} wide: {round(100 * (seen & inside).sum() / inside.sum())} % of the circle of 70, ways out", ways)
    # How far one is from something to hide behind.
    y, x = np.meshgrid(np.arange(-60, 61, 10), np.arange(-60, 61, 10))
    at = np.argwhere(b[int(ax - 100 - X0) : int(ax + 100 - X0), int(ay - 100 - Y0) : int(ay + 100 - Y0)]) - 99.5
    d = [np.hypot(*(at - (u, v)).T).min() for u, v in zip(x.ravel(), y.ravel()) if np.hypot(u, v) < 60]
    print("  to the nearest cover, of 60 around the middle: mean", round(float(np.mean(d)), 1), "most", round(float(np.max(d)), 1))


if __name__ == "__main__":
    store = kit.Store()
    base.library(store)
    build.build(kit.Kit(store, "Planta"))
    b = blocked(store)
    if os.environ.get("RASTER"):
        np.save(os.environ["RASTER"], b)
    for wide in (8, 11, 14):
        seen = flood(~grown(b, wide / 2), 332, -500)
        print(f"a vehicle {wide} wide does not get to:", [n for n, (x, y) in PLACES.items() if not near(seen, x, y)] or "it gets to all")
    print("zone of the boss")
    arena(b)
