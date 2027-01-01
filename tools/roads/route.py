"""From the network of plan.py to lines: where each road goes, its height, and what it crosses. Writes previews/Carreteras/trazado.json.

Each road looks for the cheapest way over the land (steep, wet or built ground is dear), it is rounded, and its height follows the land
within the slope of its class. The later ones leave from the former ones, at their height.
"""

import heapq
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw  # noqa: E402
import land  # noqa: E402
import plan  # noqa: E402

CELL = 32
STEP = 12.0  # Between the points of a line.
OUT = land.OUT


def heading(d):
    a = math.radians(d)
    return np.array([math.sin(a), -math.cos(a)])


def ground(x, z, fine=False):
    """Height, and level of the water or nan, with what the cities and the bases level."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    h, _, _, water, _ = land.sample(x, z, fine=fine)
    for at, half, level, margin in plan.works():
        d = np.hypot(np.maximum(np.abs(x - at[0]) - half[0], 0), np.maximum(np.abs(z - at[1]) - half[1], 0))
        t = 1 - land.smoothstep(0, margin, d)
        t = np.where(~np.isnan(water), 0, t)
        h = h + (level - h) * t
    return h, water


# ------------------------------------------------------------------------------- The cheapest way

_field = {}


def field():
    if not _field:
        x, z = np.meshgrid(np.arange(land.LOW[0], land.HIGH[0] + 1, CELL), np.arange(land.LOW[1], land.HIGH[1] + 1, CELL), indexing="ij")
        h, water = ground(x, z)
        wet = ~np.isnan(water) & (h < np.nan_to_num(water, nan=-1e9))
        gx, gz = np.gradient(h, CELL)
        _field.update(x=x, z=z, h=np.where(wet, np.nan_to_num(water) + 2, h), wet=wet, steep=np.hypot(gx, gz))
    return _field


def blocked(skip):
    f = field()
    out = np.zeros(f["x"].shape)
    for name, (at, half, margin) in plan.BLOCKS.items():
        dx, dz = np.abs(f["x"] - at[0]), np.abs(f["z"] - at[1])
        d = np.hypot(dx, dz) - half if np.isscalar(half) else np.maximum(dx - half[0], dz - half[1])
        out[d < (margin if name not in skip else 0)] = 1
    return out > 0


def way(a, b, grade, half, skip=()):
    f = field()
    wall = blocked(skip)
    cell = lambda p: (int(round((p[0] - land.LOW[0]) / CELL)), int(round((p[1] - land.LOW[1]) / CELL)))
    s, e = cell(a), cell(b)
    H, W, S = f["h"], f["wet"], f["steep"]
    nx, nz = H.shape
    moves = [(i, j, math.hypot(i, j) * CELL) for i in range(-2, 3) for j in range(-2, 3) if (i or j) and math.gcd(i, j) == 1]
    rough = 1 + (np.clip(S, 0, 2) / 0.35) ** 2 * (half / 16) ** 0.5 + W * 3.0
    rough = np.where(wall, 400, rough)
    best, came, heap = {s: 0.0}, {}, [(0.0, s)]
    while heap:
        g, n = heapq.heappop(heap)
        if n == e:
            break
        if n[1] < 0 or g > best[n] + math.dist(n, e) * CELL + 1e-6:
            continue
        real = best[n]
        for i, j, l in moves:
            m = (n[0] + i, n[1] + j)
            if not (0 <= m[0] < nx and 0 <= m[1] < nz):
                continue
            q = abs(H[m] - H[n]) / l / grade
            cost = real + l * (rough[m] * 0.5 + rough[n] * 0.5 + (q * q * 2 if q < 1 else 2 + (q - 1) * 10))
            if cost < best.get(m, 1e18):
                best[m], came[m] = cost, n
                heapq.heappush(heap, (cost + math.dist(m, e) * CELL, m))
    path = [e]
    while path[-1] != s:
        path.append(came[path[-1]])
    path = [(land.LOW[0] + i * CELL, land.LOW[1] + j * CELL) for i, j in path[::-1]]
    path[0], path[-1] = tuple(a), tuple(b)
    return path


# ------------------------------------------------------------------------------- The city that grew


def fit(done, places):
    """Cuts the roads where the city ends now. Their length goes on being counted from where they began before: "offset"."""
    plan.grown = True
    for key, (at, look, reach, climb, same) in plan.CUTS.items():
        r = done[key]
        p, s = r["p"], along(r["p"])
        at, d = np.array(at), heading(look)
        i0 = int(np.argmin(np.hypot(*(p[:, :2] - at).T)))
        s0 = s[i0] + float((at - p[i0, :2]) @ d)
        keep = np.where(s > s0 + 5)[0]
        cut = int(keep[0]) - 1  # The point before it is where it begins now.
        t = land.smoothstep(0, reach, s[keep] - s0)[:, None]
        line = (at + d * (s[keep] - s0)[:, None]) * (1 - t) + p[keep, :2] * t
        q = np.vstack([at, line])
        u = np.concatenate([[s0], s[keep]])
        marks = [(s0, plan.CITY["height"]), *climb]
        old = lambda v: np.interp(v, s, p[:, 2])
        v = np.arange(s0, same + 120, 4.0)
        marks += [(same, float(old(same)))] if same > marks[-1][0] else []
        want = blur(np.where(v < same, np.interp(v, *zip(*marks)), old(v)), 11, 4.0)
        z = np.where(u < same + 60, np.interp(u, v, want), old(u))
        z[0] = plan.CITY["height"]
        r["p"] = np.column_stack([q, z])
        w = along(r["p"])
        k = int(np.argmin(np.abs(u - max(same, s0 + reach))))
        r["offset"] = float(u[k] - w[k])  # From there on, each thing is as far along it as it was.
        r["marks"][0] = ("end", "City " + {"A1b": "E", "R3": "N", "R23": "S", "R25": "SW"}[key])
        for o in done.values():
            for m, v in o["marks"].items():
                if v[0] == "T" and v[1] == key:
                    o["marks"][m] = ("T", key, v[2] - cut)
        for n, v in places.items():
            if v["road"] == key:
                v["index"] -= cut
        g = np.abs(np.diff(z) / np.diff(w))
        print(f"{key} begins at {at}, {s0:.0f} studs further on; slope {g[: k + 6].max():.3f}, radius {radii(r['p'])[: k + 6].min():.0f}")
    for n, (z, away) in plan.LOWERED.items():
        a = math.radians(places[n]["looks"])
        x, y = places[n]["at"]
        places[n].update(height=z, at=[round(x - math.sin(a) * away, 1), round(y + math.cos(a) * away, 1)])
    places[plan.HOUSE_IN_CITY].update(road="Willow Street", index=None, height=plan.CITY["height"] + 0.6)
    for key in ("A1a", *plan.CUTS):
        r = done[key]
        r["ground"], water = ground(r["p"][:, 0], r["p"][:, 1])
        r["water"] = np.where(r["ground"] < np.nan_to_num(water, nan=-1e9), water, np.nan)


def straighten(done):
    """The roads of Las Vegas come in straight with its streets: the last of each is a soft bend that ends with the heading of the street."""
    for key, reach in plan.STRAIGHT.items():
        r = done[key]
        p = r["p"]
        end, look = plan.ENDS[r["marks"][1][1]][:2]
        d = heading(look)  # It goes out of the city.
        side = np.array([-d[1], d[0]])
        u, w = (p[:, :2] - end) @ d, (p[:, :2] - end) @ side
        i = int(np.where(u > reach)[0][-1])  # The last point that stays.
        slope = (w[i] - w[i - 1]) / (u[i] - u[i - 1])
        t = u[i:] / u[i]
        w_ = w[i] * t * t * (3 - 2 * t) + slope * u[i] * (t**3 - t * t)
        p[i:, :2] = np.array(end) + np.outer(u[i:], d) + np.outer(w_, side)
        r["ground"], water = ground(p[:, 0], p[:, 1])
        r["water"] = np.where(r["ground"] < np.nan_to_num(water, nan=-1e9), water, np.nan)
        g = np.abs(np.diff(p[:, 2]) / np.diff(along(p)))
        print(f"{key} comes in straight over {len(p) - i} points; radius {radii(p)[i - 3 :].min():.0f}, slope {g[i - 3 :].max():.3f}, moved up to {np.abs(w_ - w[i:]).max():.0f}")


# ------------------------------------------------------------------------------- Lines


def along(pts):
    return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T[:2]))])


def even(pts, step=STEP):
    pts = np.asarray(pts, float)
    keep = np.concatenate([[True], np.hypot(*np.diff(pts, axis=0).T[:2]) > 1e-6])
    pts = pts[keep]
    s = along(pts)
    n = max(2, int(round(s[-1] / step)) + 1)
    t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, pts[:, k]) for k in range(pts.shape[1])])


def blur(v, sigma, step=STEP):
    """Rounds a line, with its ends fixed and in their direction."""
    r = max(1, int(3 * sigma / step))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) * step / sigma) ** 2)
    k /= k.sum()
    v = np.asarray(v, float)
    v2 = v if v.ndim == 2 else v[:, None]
    n = min(r, len(v2) - 1)
    pre, post = 2 * v2[0] - v2[1 : n + 1][::-1], 2 * v2[-1] - v2[-n - 1 : -1][::-1]
    while len(pre) < r:
        pre, post = np.vstack([pre[:1] * 2 - pre[1:2], pre]), np.vstack([post, post[-1:] * 2 - post[-2:-1]])
    w = np.vstack([pre, v2, post])
    out = np.column_stack([np.convolve(w[:, i], k, "valid") for i in range(w.shape[1])])
    out[0], out[-1] = v2[0], v2[-1]
    return out if v.ndim == 2 else out[:, 0]


def radii(p):
    a, b = np.diff(p[:-1, :2], axis=0), np.diff(p[1:, :2], axis=0)
    l = np.hypot(*a.T)
    turn = np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1)))
    return np.concatenate([[1e9], l / np.maximum(turn, 1e-9), [1e9]])


def rounded(pts, radius, soft):
    """Rounds until no curve is tighter than the radius: more where it is needed."""
    p = even(pts)
    if soft:
        p = even(blur(p, soft))
    for _ in range(6000):
        r = radii(p)
        bad = r < radius
        if not bad.any():
            break
        near = np.convolve(bad, np.ones(13), "same") > 0
        near[0] = near[-1] = False
        q = p.copy()
        q[1:-1] = (p[:-2] + p[2:]) / 2
        q[1:-1] = q[1:-1] * 0.5 + p[1:-1] * 0.5
        p[near] = q[near]
    return even(p)


def limit(z, s, grade, fixed, hug=0.5):
    """The nearest thing to z that is not steeper than the slope, and goes through what is fixed: {index: height}."""
    n = len(z)
    up, low = z.copy(), z.copy()
    ds = np.diff(s) * grade
    for i in range(1, n):
        up[i] = max(up[i], up[i - 1] - ds[i - 1])
        low[i] = min(low[i], low[i - 1] + ds[i - 1])
    for i in range(n - 2, -1, -1):
        up[i] = max(up[i], up[i + 1] - ds[i])
        low[i] = min(low[i], low[i + 1] + ds[i])
    out = up * hug + low * (1 - hug)
    for i, h in fixed.items():
        out = np.clip(out, h - np.abs(s - s[i]) * grade, h + np.abs(s - s[i]) * grade)
    return out


def profile(p, grade, fixed, least=None, soft=90, hug=0.5):
    s = along(p)
    h, water = ground(p[:, 0], p[:, 1])
    level = np.nan_to_num(water, nan=-1e9)
    wet = h < level
    want = np.where(wet, level + 13, h + 0.6)
    if least is not None:
        want = np.maximum(want, least)
    z = limit(want, s, grade * 0.93, fixed, hug)
    z = blur(z, soft)
    if least is not None:
        z = np.maximum(z, np.where(least > -1e8, least, z))
        z = blur(z, 30)
    z = blur(limit(z, s, grade, fixed), 14)
    for i, v in fixed.items():
        z[i] = v
    return z, h, np.where(wet, level, np.nan)


# ------------------------------------------------------------------------------- The network


def nearest(road, p):
    d = np.hypot(road["p"][:, 0] - p[0], road["p"][:, 1] - p[1])
    d[:3] = d[-3:] = 1e9
    return int(np.argmin(d))


def solve():
    done = {}
    arms = {n: [] for n in plan.ROTARIES}
    heights = {}
    for n, (at, r) in plan.ROTARIES.items():
        x, z = np.meshgrid(np.linspace(-r, r, 9) + at[0], np.linspace(-r, r, 9) + at[1])
        heights[n] = float(land.raw(x, z).mean()) + 0.8
    for key, title, kind, a, b, via, over in plan.ROADS:
        c = plan.CLASSES[kind]
        marks = {}
        ends = []
        skip = set()
        for which, e, other in ((0, a, via[0] if via else None), (1, b, via[-1] if via else None)):
            if isinstance(e, tuple):
                main = done[e[1]]
                i = nearest(main, e[2])
                t = main["p"][min(i + 1, len(main["p"]) - 1), :2] - main["p"][i - 1, :2]
                t /= np.linalg.norm(t)
                side = np.array([-t[1], t[0]])
                far = other
                if far is None:
                    o = b if which == 0 else a
                    far = plan.ENDS[o][0] if isinstance(o, str) and o in plan.ENDS else done[o[1]]["p"][nearest(done[o[1]], o[2]), :2]
                if side @ (np.array(far) - main["p"][i, :2]) < 0:
                    side = -side
                ends.append((main["p"][i, :2].copy(), side, float(main["p"][i, 2]), plan.CLASSES[main["class"]]["half"] + 30))
                marks[which] = ("T", e[1], i)
            elif e.startswith("@"):
                at, r = plan.ROTARIES[e[1:]]
                o = other
                if o is None:
                    q = b if which == 0 else a
                    o = plan.ENDS[q][0] if q in plan.ENDS else plan.ROTARIES[q[1:]][0]
                d = np.array(o, float) - at
                d /= np.linalg.norm(d)
                ends.append((np.array(at) + d * r, d, heights[e[1:]], 60))
                arms[e[1:]].append((key, d))
                marks[which] = ("@", e[1:])
            else:
                at, h, level = plan.ENDS[e]
                if level is None:
                    level = float(land.raw(*at)) + 0.6
                ends.append((np.array(at, float), heading(h), level, 70 if kind != "highway" else 120))
                marks[which] = ("end", e)
                skip.add(e.split()[0])
        (p0, d0, z0, l0), (p1, d1, z1, l1) = ends
        gap = np.linalg.norm(p1 - p0)
        l0, l1 = min(l0, gap * 0.3), min(l1, gap * 0.3)
        stops = [p0 + d0 * l0, *[np.array(v, float) for v in via], p1 + d1 * l1]
        path = [tuple(p0)]
        for s, e in zip(stops, stops[1:]):
            path += way(s, e, c["grade"], c["half"], ())
        path.append(tuple(p1))
        if gap < 420 and not via:
            path = [tuple(p0), tuple(p0 + d0 * l0), tuple(p1 + d1 * l1), tuple(p1)]
        p = rounded(path, c["radius"], c["round"] * 0.6)
        # Where it goes over others
        least = np.full(len(p), -1e9)
        crossing, low = [], {}
        for other, main in done.items():
            q = main["p"]
            d = np.hypot(p[:, None, 0] - q[None, :, 0], p[:, None, 1] - q[None, :, 1])
            i, j = np.unravel_index(np.argmin(d), d.shape)
            if d[i, j] < STEP and other not in {m[1] for m in marks.values()} and not (i < 5 or i > len(p) - 6) and not (j < 5 or j > len(q) - 6):
                h = plan.CLASSES[main["class"]]["half"]
                r = h + c["half"] * 0 + 14
                s = along(p)
                if over.get(other) == "under":  # The other one is on a high bank there: it gets the bridge.
                    level = q[j, 2] - plan.CLEAR - 5
                    low.update({int(v): level for v in np.where(np.abs(s - s[i]) < h + 2)[0]})
                    main.setdefault("bridges", []).append((int(j), c["half"]))
                else:
                    least[np.abs(s - s[i]) < r] = q[j, 2] + plan.CLEAR + 4
                crossing.append({"over": other, "at": [float(v) for v in p[i]], "i": int(i), "j": int(j), "how": over.get(other, "bridge")})
        grade = c["grade"]
        fixed = {**low, 0: z0, len(p) - 1: z1}
        for which, level in ((0, z0), (1, z1)):  # Level where it joins another one.
            m = marks[which]
            flat = 40 if m[0] == "@" else plan.CLASSES[done[m[1]]["class"]]["half"] + 24 if m[0] == "T" else 0
            for q in range(int(min(flat, gap * 0.25) / STEP) + 1):
                fixed[q if which == 0 else len(p) - 1 - q] = level
        z, ground, water = profile(p, grade, fixed, least if crossing else None, 90 if kind == "highway" else 55 if kind == "road" else 30, 0.3 if kind == "highway" else 0.5)
        p = np.column_stack([p, z])
        done[key] = {"title": title, "class": kind, "p": p, "ground": ground, "water": water, "marks": marks, "crossing": crossing}
        s = along(p)
        slope = np.abs(np.diff(z) / np.diff(s))
        print(f"{key:4} {title:24} {kind:8} {s[-1]:6.0f} studs  slope {slope.max():.3f}/{grade}  radius {radii(p).min():5.0f}/{c['radius']}  fill {np.max(z - ground):5.0f}  cut {np.max(ground - z):5.0f}  wet {int((~np.isnan(water)).sum() * STEP)}", *[f"over {q['over']}" for q in crossing])
    return done, arms, heights


def structures(road):
    """Where it is a bridge or a tunnel: [kind, from, to], indexes of its points."""
    z, g = road["p"][:, 2], road["ground"]
    n = len(z)
    kind = np.full(n, "", dtype=object)
    s = along(road["p"])
    c = plan.CLASSES[road["class"]]
    deep = z - g
    most = 9 if road["title"].endswith("elevado") else 45  # Up to there it goes on earth.
    kind[deep > most] = "bridge"
    wet = ~np.isnan(road["water"])
    kind[wet] = "bridge"
    for q in road["crossing"]:
        if q["how"] == "under":
            continue
        kind[np.abs(s - s[q["i"]]) < plan.CLASSES[plan_class(q["over"])]["half"] + 16] = "bridge"
    for j, half in road.get("bridges", ()):
        kind[np.abs(s - s[j]) < half + 18] = "bridge"
    if "ridge" in road:  # The tunnel of the metro climbs inside the earth that carries it.
        kind[(s > road["ridge"]) & (kind == "bridge")] = ""
    kind[-deep > 38] = "tunnel"
    out = []
    i = 0
    while i < n:
        j = i
        while j + 1 < n and kind[j + 1] == kind[i]:
            j += 1
        if kind[i]:
            out.append([kind[i], i, j])
        i = j + 1
    joined = []
    for q in out:  # Short gaps between two bridges are bridge too.
        if joined and joined[-1][0] == q[0] and (q[1] - joined[-1][2]) * STEP < 70:
            joined[-1][2] = q[2]
        else:
            joined.append(q)
    out = []
    for k, i, j in joined:
        if k == "bridge":
            i, j = max(i - (1 if road.get("offset", 0) and road["title"] == "Puente Sur" else 2), 0), min(j + 2, n - 1)
        if (j - i) * STEP >= (30 if k == "bridge" else 90):
            out.append([k, i, j])
    return out


def lots(done):
    """Flat ground beside the roads: for each one of the plan, the best near where it asks. Its front looks at the road."""
    out = {}
    cloud = np.vstack([r["p"][:, :2] for r in done.values()])
    owner = np.concatenate([np.full(len(r["p"]), plan.CLASSES[r["class"]]["half"]) for r in done.values()])
    asked = [(n, "stop", *v) for n, v in plan.STOPS.items()] + [(f"Casa {i + 1}", "house", k, t, 0, (45, 45)) for i, (k, t) in enumerate(plan.HOUSES)]
    for name, kind, key, t, which, (w, d) in asked:
        r = done[key]
        p, s, half = r["p"], along(r["p"]), plan.CLASSES[r["class"]]["half"]
        away = np.ones(len(p), bool)
        for _, i, j in structures(r):
            away[max(0, i - 12) : j + 13] = False
        best = None
        for i in np.where(away & (np.abs(s / s[-1] - t) < 0.12))[0]:
            if s[i] < w + 60 or s[-1] - s[i] < w + 60:
                continue
            u = p[min(i + 4, len(p) - 1), :2] - p[max(i - 4, 0), :2]
            u /= np.linalg.norm(u)
            for side in (1, -1):
                if which and side != which:
                    continue
                v = np.array([-u[1], u[0]]) * side  # To the right of who goes along it.
                c = p[i, :2] + v * (half + 10 + d)
                a, b = np.meshgrid(np.linspace(-w, w, 7), np.linspace(-d, d, 7))
                q = c + a.reshape(-1, 1) * u + b.reshape(-1, 1) * v
                h, wet = ground(*q.T)
                rel = cloud - c
                over = (np.abs(rel @ u) < w + owner + 4) & (np.abs(rel @ v) < d + owner + 4)
                hit = any((np.hypot(*(c - at)) < size + max(w, d) + 20) if np.isscalar(size) else (abs(c[0] - at[0]) < size[0] + max(w, d) + 20 and abs(c[1] - at[1]) < size[1] + max(w, d) + 20) for at, size, _ in plan.BLOCKS.values())
                hit = hit or any(np.hypot(*(c - o["at"])) < 330 for o in out.values()) or not np.isnan(wet).all() or over.any()
                if hit:
                    continue
                score = np.ptp(h) + np.abs(h - p[i, 2]).max() + abs(s[i] / s[-1] - t) * 30
                if best is None or score < best[0]:
                    best = (score, c, v, p[i, 2], np.ptp(h), i)
        if best is None:
            print("no ground for", name, key)
            continue
        _, c, v, z, rough, i = best
        look = math.degrees(math.atan2(-v[0], v[1])) % 360  # Towards the road.
        out[name] = {"kind": kind, "road": key, "at": [round(float(q), 1) for q in c], "height": round(float(z), 2), "looks": round(look, 1), "half": [w, d], "index": int(i)}
        print(f"{name:28} {key:4} at {c.round()} level {z:.1f}, ground moves {rough:.1f}, looks {look:.0f}")
    return out


def plan_class(key):
    return next(r[2] for r in plan.ROADS if r[0] == key)


def write(done, arms, heights, extra=None):
    out = {
        "units": "map space of tools/map/MapPlan.lua: X east, Z south, Y height; studs from the middle of the town",
        "classes": plan.CLASSES, "clear": plan.CLEAR,
        "city": [{"at": list(a), "half": list(b), "height": plan.CITY["height"]} for a, b in plan.CITY_NOW],
        "ends": {n: {"at": list(map(float, e[0])), "heading": e[1], "height": e[2] if e[2] is not None else round(float(land.raw(*e[0])) + 0.6, 2)} for n, e in {**plan.ENDS, **plan.ends_now()}.items()},
        "rotaries": {n: {"at": list(at), "radius": r, "height": round(heights[n], 2), "arms": [k for k, _ in arms[n]]} for n, (at, r) in plan.ROTARIES.items()},
        "roads": {
            k: {
                "title": r["title"], "class": r["class"], "length": round(float(along(r["p"])[-1])),
                "from": r["marks"][0], "to": r["marks"][1], "crosses": r["crossing"], "structures": structures(r),
                "ridge": r.get("ridge"), **({"offset": round(r["offset"], 2)} if "offset" in r else {}), "points": [[round(float(x), 1), round(float(y), 2), round(float(z), 1)] for x, z, y in r["p"]],
            } for k, r in done.items()
        },
    }
    out.update(extra or {})
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "trazado.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"), default=float)
    return out


def metro(done):
    """The tunnel from the city to Las Vegas: middle of its two tracks and height of the rail. It cannot come out of the ground."""
    m = plan.METRO
    (a, ha, za), (b, hb, zb) = m["from"], m["to"]
    a, b = np.array(a), np.array(b)
    key, where = m["joins"]
    main = done[key]["p"]
    j = nearest(done[key], where)
    tail = np.vstack([main[j:, :2], [b]])
    done[key]["ridge"] = float(along(main)[j])
    path = [a, a + heading(ha) * 260, *[np.array(v) for v in m["via"]], *main[j - 24 : j : 8, :2], main[j, :2]]
    p = rounded(np.vstack([rounded(path, m["radius"], 220), tail[1:]]), 400, 0)
    s = along(p)
    k = int(np.argmin(np.hypot(*(p - main[j, :2]).T)))
    under = main[np.argmin(np.hypot(p[:, None, 0] - main[None, :, 0], p[:, None, 1] - main[None, :, 1]), axis=1), 2] - 46
    z = np.where(s < s[k], za, np.maximum(under, za))
    z[s > s[-1] - 60] = zb
    z = limit(z, s, 0.085, {0: za, len(s) - 1: zb}, 0.3)
    z = blur(z, 60)
    side = np.gradient(p, axis=0)
    side = np.column_stack([-side[:, 1], side[:, 0]]) / np.linalg.norm(side, axis=1)[:, None]
    low = np.min([ground(*(p + side * q).T)[0] for q in (-24, 0, 24)], axis=0)
    low[k:] = np.maximum(low[k:], under[k:] + 46)
    print(f"metro {s[-1]:.0f} studs, slope {np.abs(np.diff(z) / np.diff(s)).max():.3f}, radius {radii(p).min():.0f}, least cover {np.min(low - z - m['high']):.0f}, under the highway from {s[k]:.0f}")
    return np.column_stack([p, z]), low


LOOK = {"highway": (9, (250, 190, 40)), "road": (5, (245, 245, 235)), "track": (4, (150, 96, 52))}


def sheet(done, path, step=6, metro=None):
    s = draw.Sheet(step)
    for name, (at, half, _) in plan.BLOCKS.items():
        if np.isscalar(half):
            a = np.linspace(0, 2 * np.pi, 60)
            s.line(np.column_stack([at[0] + half * np.cos(a), at[1] + half * np.sin(a)]), 2, (190, 30, 30))
        else:
            q = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]
            s.line(np.array([(at[0] + i * half[0], at[1] + j * half[1]) for i, j in q]), 2, (190, 30, 30))
    for at, half in (*plan.CITY_NOW, plan.VEGAS_NOW):
        s.line(np.array([(at[0] + i * half[0], at[1] + j * half[1]) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]]), 2, (255, 120, 40))
    ax, az = plan.VEGAS["at"]
    (fx, fy, turn), strips = plan.VEGAS_FIELD
    bx, by, angle, long = plan.VEGAS_BRIDGE
    for (px, py, t), (x0, y0, x1, y1) in [((0, 0, 0), plan.VEGAS_WEST), *[((fx, fy, turn), q) for q in strips], ((bx, by, angle), (0, 0, long, 0))]:
        c, d = np.cos(np.radians(t)), np.sin(np.radians(t))
        s.line(np.array([(ax + px + u * c - v * d, az - py - u * d - v * c) for u, v in [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]]), 2, (255, 120, 40))
    if metro is not None:
        s.line(metro[:, :2], 5, (170, 60, 200), 22)
    for r in sorted(done.values(), key=lambda r: LOOK[r["class"]][0]):
        w, color = LOOK[r["class"]]
        s.line(r["p"][:, :2], w + 3, (30, 30, 30))
        s.line(r["p"][:, :2], w, color)
        for k, i, j in structures(r):
            s.line(r["p"][i : j + 1, :2], w * 0.6, (220, 40, 40) if k == "bridge" else (40, 60, 220))
    for n, (at, r) in plan.ROTARIES.items():
        a = np.linspace(0, 2 * np.pi, 60)
        s.line(np.column_stack([at[0] + r * np.cos(a), at[1] + r * np.sin(a)]), 7, (250, 190, 40))
    for k, r in done.items():
        m = r["p"][len(r["p"]) // 2]
        s.text(k, m[0], m[1], (255, 255, 120), 2)
    for name, (at, half, _) in plan.BLOCKS.items():
        s.text(name, *at, (255, 255, 255), 2)
    s.save(path)


if __name__ == "__main__":
    done, arms, heights = solve()
    for k, r in done.items():
        r["key"] = k
    line, low = metro(done)
    places = lots(done)
    fit(done, places)
    straighten(done)
    write(done, arms, heights, {"lots": places, "villages": {n: {"at": v[0], "half": v[1], "in": v[2], "out": v[3]} for n, v in plan.VILLAGES.items()}, "metro": {**{k: plan.METRO[k] for k in ("half", "high")}, "points": [[round(float(x), 1), round(float(y), 2), round(float(z), 1)] for x, z, y in line]}})
    for k, r in done.items():
        q = structures(r)
        if q:
            print(k, r["title"], [(n, round(i * STEP), round((j - i) * STEP), "high %d" % np.max(np.abs(r["p"][i : j + 1, 2] - r["ground"][i : j + 1]))) for n, i, j in q])
    sheet(done, os.path.join(OUT, "trazado.png"), metro=line)
    np.savez(os.path.join(OUT, "trazado.npz"), metro=line, metro_ground=low)
