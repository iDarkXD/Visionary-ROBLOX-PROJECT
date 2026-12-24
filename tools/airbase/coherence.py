"""Looks for things that make no sense: props inside others or inside walls, in the way of doors, or over windows. Run with Blender: coherence.py"""

import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np

import build
import hq
import kit
import parts

HQY = -90
FIXED = {"HqWindow", "HqShutter", "PanelLamp", "BunkerLamp"}


def local(p):
    """The box of each solid of a prop, in its own axes: centre, half."""
    out = []
    for group in p["solids"].values():
        for _, world, _, _ in group:
            out.append((world.min(0), world.max(0)))
    if "meshes" in p:
        for _, mesh in p["meshes"]:
            v = np.empty(len(mesh.vertices) * 3)
            mesh.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            out.append((v.min(0), v.max(0)))
    return np.array([(a + b) / 2 for a, b in out]), np.array([(b - a) / 2 for a, b in out])


def depth(ca, ra, ha, cb, rb, hb):
    """How far two boxes are inside each other (the least of the axes), by the axes of both."""
    d = cb - ca
    least = 1e9
    for axis in (*ra.T, *rb.T):
        reach = np.abs(axis @ ra) @ ha + np.abs(axis @ rb) @ hb
        least = min(least, reach - abs(d @ axis))
        if least <= 0:
            return 0
    return least


store = kit.Store()
parts.library(store)
build.build(kit.Kit(store, "Base"))
props = {n: local(p) for n, p in store.props.items()}
things = []
for zone, name, m, tag in store.instances:
    if name not in props or not len(props[name][0]):
        continue
    c, h = props[name]
    s = np.linalg.norm(m[:3, 0])
    r = m[:3, :3] / s
    world = c @ m[:3, :3].T + m[:3, 3]
    ext = np.abs(r) @ (h * s).T
    things.append({"n": name, "z": zone, "m": m, "r": r, "c": world, "h": h * s, "lo": (world - ext.T).min(0), "hi": (world + ext.T).max(0)})
lo, hi = np.array([t["lo"] for t in things]), np.array([t["hi"] for t in things])


def where(t):
    p = t["m"][:3, 3]
    for n, title, x0, y0, x1, y1, *_ in hq.ROOMS:
        z = hq.level(n)
        if x0 <= p[0] <= x1 and y0 <= p[1] - HQY <= y1 and z - 0.5 <= p[2] < z + 16.5:
            return f"{n} {title} ({p[0]:.1f},{p[1] - HQY:.1f},{p[2] - z:.1f})"
    return f"{t['z']} ({p[0]:.1f},{p[1]:.1f},{p[2]:.1f})"


def inside(a, b):
    worst = 0
    for i in range(len(a["c"])):
        near = np.nonzero((np.abs(b["c"] - a["c"][i]) < np.linalg.norm(a["h"][i]) + np.linalg.norm(b["h"], axis=1)[:, None]).all(1))[0]
        for j in near:
            worst = max(worst, depth(a["c"][i], a["r"], a["h"][i], b["c"][j], b["r"], b["h"][j]))
    return worst


LIMIT = 0.2
found = defaultdict(list)
for i in np.argsort(lo[:, 0]):
    t = things[i]
    if t["n"] in FIXED:
        continue
    for j in np.nonzero(((lo < hi[i] - LIMIT) & (hi > lo[i] + LIMIT)).all(1))[0]:
        if j <= i or things[j]["n"] in FIXED:
            continue
        d = inside(t, things[j])
        if d > LIMIT:
            found[tuple(sorted((t["n"], things[j]["n"])))].append((round(float(d), 2), where(t)))
print("PROPS INSIDE PROPS")
for key, some in sorted(found.items(), key=lambda q: -len(q[1])):
    print(" ", len(some), " + ".join(key), max(some)[0], [s[1] for s in some[:3]])

print("PROPS INSIDE WALLS AND BLOCKS")
walls = []
for zone, mats in store.solids.items():
    for mat, group in mats.items():
        for _, world, _, _ in group:
            a, b = world.min(0), world.max(0)
            if np.prod(b - a) > 6 and min(b - a) > 0.15 and len(world) == 8:
                walls.append((a, b, zone, mat, world))
wa, wb = np.array([w[0] for w in walls]), np.array([w[1] for w in walls])
square = np.array([all(np.isclose(np.abs(w[4] - w[0]).min(1), 0, atol=0.01) | True) and all(np.isclose(v, a, atol=0.02) or np.isclose(v, b, atol=0.02) for p in w[4] for v, a, b in zip(p, w[0], w[1])) for w in walls])
found = defaultdict(list)
for i, t in enumerate(things):
    if t["n"] in FIXED:
        continue
    for j in np.nonzero(square & ((wa < hi[i] - 0.3) & (wb > lo[i] + 0.3)).all(1))[0]:
        w = {"c": np.array([(wa[j] + wb[j]) / 2]), "h": np.array([(wb[j] - wa[j]) / 2]), "r": np.eye(3)}
        d = inside(t, w)
        if d > 0.3:
            found[t["n"], walls[j][3], walls[j][2]].append((round(float(d), 2), where(t)))
for key, some in sorted(found.items(), key=lambda q: -len(q[1])):
    print(" ", len(some), key, max(some)[0], [s[1] for s in some[:3]])

print("IN THE WAY OF DOORS")
for n, axis, line, mid, w, high, leaf, *_ in hq.DOORS:
    z = hq.level(n)
    a = np.array([mid - w / 2 + 0.5, line - 5, z + 1]) if axis == "x" else np.array([line - 5, mid - w / 2 + 0.5, z + 1])
    b = np.array([mid + w / 2 - 0.5, line + 5, z + 7]) if axis == "x" else np.array([line + 5, mid + w / 2 - 0.5, z + 7])
    a[1] += HQY
    b[1] += HQY
    for i in np.nonzero(((lo < b) & (hi > a)).all(1))[0]:
        if not things[i]["n"].startswith("Door") and things[i]["n"] not in FIXED:
            print("  door", n, axis, line, mid, ":", things[i]["n"], where(things[i]))

print("OVER WINDOWS")
pw, ph, sill = hq.PANE
for n, axis, line, mid, glass in hq.WINDOWS:
    if not glass:
        continue
    z = hq.level(n)
    s = 1 if line > 0 else -1
    a, b = sorted((line - s * 0.6, line - s * 4))
    A = np.array([mid - pw / 2 + 0.3, a, z + sill + 0.6]) if axis == "x" else np.array([a, mid - pw / 2 + 0.3, z + sill + 0.6])
    B = np.array([mid + pw / 2 - 0.3, b, z + sill + ph]) if axis == "x" else np.array([b, mid + pw / 2 - 0.3, z + sill + ph])
    A[1] += HQY
    B[1] += HQY
    for i in np.nonzero(((lo < B) & (hi > A)).all(1))[0]:
        if things[i]["n"] not in FIXED:
            print("  window", n, axis, line, round(mid, 1), ":", things[i]["n"], where(things[i]), "top", round(float(hi[i][2] - z), 1))
