"""The blocks that make the bunker solid where the real one is not: blender -b Bunker.blend --python bunker_solids.py -- exporter.py bunker.json out.json

exporter.py is the text visionary_bunker.py of the .blend. Each closed solid of the drawing, without its bevels, gives one box.
The leaves of the doors have none, for only the game opens them; but those of the doors that bunker_door.py added are shut. Writes [x, y, z, size, turn by rows] with the axes of Roblox;
the turn is left out when there is none.
"""

import collections
import importlib.util
import json
import os
import re
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bunker_ramps

exporter, book, path = sys.argv[sys.argv.index("--") + 1 :]
spec = importlib.util.spec_from_file_location("nv", exporter)
nv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nv)
APART = {"00 Exterior/Rocas y árboles", "00 Exterior/Helios en órbita"}
AIR = re.compile(r"\(pantalla\)|\(referencia\)|Hologram|Glow|Curtain|XRays|Cable|Cord|Smoke|Flag|Stencil|Line|Stripe|Agua|Water")

BARS = re.compile("Flight|Landing|Gallery|Deck|Bridge|Grate|Cage|Tower|Platform|Stand|Elevator|Lift")


def volume(p, t):
    p = p - p.mean(0)
    return abs(np.einsum("ij,ij->i", p[t[:, 0]], np.cross(p[t[:, 1]], p[t[:, 2]])).sum()) / 6


def pieces(triangles, count):
    """The number of the solid of each triangle: those that share vertices."""
    up = list(range(count))

    def top(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i

    for a, b, c in triangles:
        a = top(a)
        up[top(b)] = a
        up[top(c)] = a
    return np.array([top(q[0]) for q in triangles])


def axes_of(p, t):
    """The turn of a solid: that of its biggest face and of the longest edge of it."""
    a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]
    n = np.cross(b - a, c - a)
    areas = np.linalg.norm(n, axis=1)
    k = int(areas.argmax())
    if areas[k] < 1e-9:
        return np.eye(3)
    z = n[k] / areas[k]
    edges = [b[k] - a[k], c[k] - b[k], a[k] - c[k]]
    best = None
    for e in edges:
        x = e / np.linalg.norm(e)
        turn = np.column_stack([x, np.cross(z, x), z])
        size = np.prod(np.ptp(p @ turn, axis=0))
        if best is None or size < best[0]:
            best = size, turn
    return best[1]


def tidy(turn):
    """The same box with its axes as near those of the world as they can be: most of them end with no turn."""
    order, left = [], [0, 1, 2]
    for world in range(3):
        k = max(left, key=lambda i: abs(turn[world, i]))
        left.remove(k)
        order.append(k)
    out = turn[:, order] * np.sign(turn[[0, 1, 2], order])
    if np.linalg.det(out) < 0:
        out[:, 2] *= -1
    return out, order


def gratings(own):
    """The treads and decks that are drawn bar by bar: one box for each group of bars at the same height that nearly touch."""
    flat = collections.defaultdict(list)
    for q in own:
        low, high = q.min(0), q.max(0)
        if high[1] - low[1] < 0.7:
            flat[round(high[1] * 10)].append((low, high))
    out = []
    for some in flat.values():
        if len(some) < 5 or len(some) > 3000:
            continue
        low, high = np.array([q[0] for q in some]), np.array([q[1] for q in some])
        left = np.ones(len(some), bool)
        while left.any():
            group = np.zeros(len(some), bool)
            fresh = [int(np.argmax(left))]
            group[fresh[0]] = True
            while fresh:
                i = fresh.pop()
                near = left & ~group & (low[:, ::2] < high[i, ::2] + 0.45).all(1) & (high[:, ::2] > low[i, ::2] - 0.45).all(1)
                group |= near
                fresh.extend(np.nonzero(near)[0].tolist())
            left &= ~group
            a, b = low[group].min(0), high[group].max(0)
            size = b - a
            if group.sum() >= 5 and min(size[0], size[2]) >= 0.9 and max(size[0], size[2]) >= 2:
                covered = np.prod((high - low)[group][:, ::2], axis=1).sum() / (size[0] * size[2])
                if covered > 0.15:
                    out.append(((a + b) / 2, size, np.eye(3)))
    return out


def filled(low, high, parts):
    """Whether the boxes of the parts leave no hole in that of all of them."""
    counts = np.clip((high - low) / 1.5, 2, 110).astype(int)
    if np.prod(counts) > 60000:
        counts = np.minimum(counts, 40)
    q = np.array(np.meshgrid(*(np.linspace(a, b, 2 * n + 1)[1::2] for a, b, n in zip(low, high, counts)), indexing="ij")).reshape(3, -1).T
    inside = np.zeros(len(q), bool)
    for own in parts:
        inside |= (q > own.min(0) - 0.15).all(1) & (q < own.max(0) + 0.15).all(1)
    thin = int(np.argmin(high - low))
    through = ~inside.reshape(counts).any(thin)  # A door is little of a long wall.
    return inside.mean() > 0.985 and through.sum() * np.prod(np.delete((high - low) / counts, thin)) < 14


def boxes(p, t, barred):
    """The boxes of a mesh: middle, size and turn of each solid, or one for all when they are the tiles of a slab."""
    whole = np.ptp(p, axis=0)
    solid = pieces(t.tolist(), len(p))
    order = np.argsort(solid, kind="stable")
    parts = np.split(t[order], np.nonzero(np.diff(solid[order]))[0] + 1)
    volumes = [volume(p, q) for q in parts]
    solids = [p[np.unique(q)] for q in parts]
    if len(parts) > 1 and sum(volumes) > 0.9 * np.prod(whole) and np.prod(whole) > 0 and filled(p.min(0), p.max(0), solids):
        return [((p.max(0) + p.min(0)) / 2, whole, np.eye(3))], 0
    out, bad = gratings(solids) if barred else [], 0
    for own, q, v in zip(solids, parts, volumes):
        best = None
        for turn in (np.eye(3), axes_of(p, q)):
            local = own @ turn
            size = np.ptp(local, axis=0)
            if best is None or np.prod(size) < best[0] * 0.98:
                best = np.prod(size), turn, size, (local.max(0) + local.min(0)) / 2
        room, turn, size, middle = best
        order = np.sort(size)
        if not (order[1] >= 0.9 and order[2] >= 2 or order[1] >= 0.3 and order[2] >= 6):
            continue  # Too small to stop anybody.
        if room > 0 and v / room < 0.45 and order[0] > 0.6:
            bad += 1  # Hollow or bent: a box would fill what is empty.
            continue
        out.append((turn @ middle, size, turn))
    return out, bad


def outer(blocks):
    """Without those that are whole inside another one with no turn."""
    q = np.array([b[:6] for b in blocks])
    half = np.array([np.abs(np.array(b[6:]).reshape(3, 3)) @ b[3:6] / 2 if len(b) > 6 else np.array(b[3:6]) / 2 for b in blocks])
    low, high = q[:, :3] - half, q[:, :3] + half
    straight = np.array([len(b) == 6 for b in blocks])
    room = half.prod(1)
    keep = []
    for i, b in enumerate(blocks):
        inside = straight & (room > room[i]) & (low <= low[i] + 0.02).all(1) & (high >= high[i] - 0.02).all(1)
        if not inside.any():
            keep.append(b)
    return keep


def changes(blocks):
    """Those of bunker_door.py: the wall that it ends before, and the leaves of its door."""
    data = json.load(open(book, encoding="utf-8"))
    for one in data.get("shorter", ()):
        at, to = np.array(one["at"]), np.array(one["to"])
        for b in blocks:
            m = np.array(b[6:] or np.eye(3).ravel(), float).reshape(3, 3)
            c, s = np.array(b[:3]), np.array(b[3:6])
            q = m.T @ (at - c)
            if (np.abs(q) > s / 2 + 0.1).any() or s[1] < 4:
                continue
            end = m.T @ (to - c)
            k = int(np.argmax(s * [1, 0, 1]))
            side = np.sign(q[k])
            low, high = sorted((end[k], -side * s[k] / 2))
            c = c + m[:, k] * (low + high) / 2
            s[k] = high - low
            b[:6] = [round(float(v), 2) for v in (*c, *s)]
            print("SHORTER", b)
    for room in data["rooms"].values():
        for item in room["items"]:
            if item.get("l", 0) >= 100000:
                m = np.array(item["f"][3:]).reshape(3, 3)
                low, high = np.full(3, 1e9), np.full(3, -1e9)
                for name, _ in item["n"]:
                    q = data["meshes"][name]
                    c, e = np.array(item["f"][:3]) + m @ q["c"], np.abs(m) @ q["s"] / 2
                    low, high = np.minimum(low, c - e), np.maximum(high, c + e)
                blocks.append([round(float(v), 2) for v in (*(low + high) / 2, *(high - low))])
                print("LEAF", blocks[-1])
    return blocks


def main():
    out, count, hollow, seen, cache = [], collections.Counter(), collections.Counter(), set(), {}
    for key, room in nv.rooms().items():
        if key in APART:
            continue
        print("ROOM", key, len(out), flush=True)
        for ob in room.all_objects:
            if ob.type != "MESH" or ob.get("nv_reference") or ob.get("nv_leaf") or AIR.search(ob.name):
                continue
            f, scale = nv.frame_of(ob.matrix_world)
            at = ob.data.name, tuple(np.round(scale, 4))
            if at not in cache:
                mesh = ob.data
                mesh.calc_loop_triangles()
                p = np.empty(len(mesh.vertices) * 3)
                mesh.vertices.foreach_get("co", p)
                t = np.empty(len(mesh.loop_triangles) * 3, dtype=int)
                mesh.loop_triangles.foreach_get("vertices", t)
                cache[at] = boxes((p.reshape(-1, 3) * scale) @ nv.TO_ROBLOX.T, t.reshape(-1, 3), BARS.search(ob.name)) if len(t) else ([], 0)
            some, bad = cache[at]
            if bad:
                hollow[ob.name.split(".")[0]] += bad
            base, place = np.array(f[3:]).reshape(3, 3), np.array(f[:3])
            for middle, size, turn in some:
                world, order = tidy(base @ turn)
                one = [round(float(q), 2) for q in (*(place + base @ middle), *size[order])]
                if np.abs(world - np.eye(3)).max() > 1e-3:
                    one += [round(float(q), 4) for q in world.ravel()]
                if tuple(one) not in seen:
                    seen.add(tuple(one))
                    out.append(one)
                    count[key] += 1
    out = bunker_ramps.tidy(changes(outer(out)))
    json.dump({"blocks": out}, open(path, "w", encoding="utf-8"), separators=(",", ":"))
    print("SOLIDS", len(out), "turned", sum(len(q) > 6 for q in out), "hollow", hollow.most_common(60))
    print("ROOMS", dict(count))


main()
