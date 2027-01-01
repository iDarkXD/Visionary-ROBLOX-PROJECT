"""The roads as lines to build along, in the space of the kit: x east, y north, z up, studs from the middle of the town.

A Road knows, for each stud of its length, where it is, its direction and its height; what is at a side of it is given as `lat`, studs to the
right of its middle. It also knows where its slab begins and ends (at a junction it stops at the edge of the other one) and its mouths: the
stretches of its edges that others open. graded() is the ground once the roads have been levelled.
"""

import json
import math
import os

import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import land
import plan
import route

FILE = os.path.join(land.OUT, "trazado.json")
SIDE = 1.6  # Studs away for each one that an embankment goes down,
CUT = 1.1  # and that a cutting goes up.
SHOULDER = 7.0  # Flat ground beside the slab.
UNDER = 0.55  # How much lower than the asphalt the ground is.
RING = 22.0  # Half the width of the ring of a round square.


class Road:
    def __init__(self, key, data):
        self.key, self.title, self.cls = key, data["title"], data["class"]
        self.c = plan.CLASSES[self.cls]
        self.half = self.c["half"]
        q = np.array(data["points"], float)
        self.p = np.column_stack([q[:, 0], -q[:, 2]])
        self.z = q[:, 1]
        self.s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.p, axis=0).T))])
        self.s += data.get("offset", 0.0)  # Those that the city cut go on counting from where they began.
        self.long = float(self.s[-1])
        t = np.gradient(self.p, axis=0)
        self.t = t / np.linalg.norm(t, axis=1)[:, None]
        self.marks = [data["from"], data["to"]]
        self.structures = [(k, float(self.s[i]), float(self.s[j])) for k, i, j in data["structures"]]
        self.crosses = [(c["over"], float(self.s[c["i"]]), c["j"]) for c in data["crosses"]]
        self.ridge = data.get("ridge")
        self.start, self.end = float(self.s[0]), self.long  # Of its slab.
        self.mouths = []  # (from, to, side): side 1 is the right.
        self.water = None

    def at(self, s, lat=0.0):
        """Where it is: x, y, z. s and lat may be lists."""
        s = np.asarray(s, float)
        x, y, z = (np.interp(s, self.s, v) for v in (self.p[:, 0], self.p[:, 1], self.z))
        tx, ty = self.way(s)
        return np.stack(np.broadcast_arrays(x + ty * lat, y - tx * lat, z), -1)

    def way(self, s):
        tx, ty = np.interp(s, self.s, self.t[:, 0]), np.interp(s, self.s, self.t[:, 1])
        n = np.hypot(tx, ty)
        return tx / n, ty / n

    def yaw(self, s):
        """Degrees to turn something whose front looks to -y so that it goes along the road."""
        tx, ty = self.way(s)
        return math.degrees(math.atan2(ty, tx)) + 90

    def slope(self, s):
        return float((np.interp(s + 6, self.s, self.z) - np.interp(s - 6, self.s, self.z)) / 12)

    def near(self, x, y):
        """How far along it, and at which side, a point is."""
        d = np.hypot(self.p[:, 0] - x, self.p[:, 1] - y)
        i = int(np.argmin(d))
        best = None
        for j in (i - 1, i):
            if 0 <= j < len(self.p) - 1:
                a, b = self.p[j], self.p[j + 1]
                u = (b - a) / np.dot(b - a, b - a)
                t = float(np.clip((np.array([x, y]) - a) @ u, 0, 1))
                q = a + (b - a) * t
                e = float(np.hypot(x - q[0], y - q[1]))
                if best is None or e < best[0]:
                    best = (e, self.s[j] + t * (self.s[j + 1] - self.s[j]), (x - q[0]) * (b - a)[1] - (y - q[1]) * (b - a)[0])
        return best[1], math.copysign(best[0], best[2])

    def on(self, kind, s):
        return any(k == kind and a <= s <= b for k, a, b in self.structures)

    def open(self, s, side, more=0.0):
        """Whether its edge is free there: nobody joins it at that side."""
        return not any(a - more < s < b + more and q == side for a, b, q in self.mouths)


class Net:
    def __init__(self):
        with open(FILE, encoding="utf-8") as f:
            self.data = json.load(f)
        self.roads = {k: Road(k, v) for k, v in self.data["roads"].items()}
        self.rotaries = {n: {"at": np.array([v["at"][0], -v["at"][1]]), "r": v["radius"], "z": v["height"], "arms": []} for n, v in self.data["rotaries"].items()}
        self.joins = []  # (road, end 0 or 1, main road, s on it, side)
        for r in self.roads.values():
            for e, m in enumerate(r.marks):
                if m[0] == "T":
                    main = self.roads[m[1]]
                    end = r.p[0] if e == 0 else r.p[-1]
                    off = r.at(60 if e == 0 else r.long - 60)
                    s, _ = main.near(*end)
                    side = 1 if main.near(off[0], off[1])[1] > 0 else -1
                    corner = self.corner(r, main)
                    if e == 0:
                        r.start = main.half + corner
                    else:
                        r.end = r.long - main.half - corner
                    main.mouths.append((s - r.half - corner, s + r.half + corner, side))
                    self.joins.append((r, e, main, s, side, corner))
                elif m[0] == "@":
                    q = self.rotaries[m[1]]
                    corner = 14.0
                    d = (r.at(0) if e == 0 else r.at(r.long))[:2] - q["at"]
                    q["arms"].append((r, e, math.atan2(d[1], d[0]), corner))
                    if e == 0:
                        r.start = RING + corner
                    else:
                        r.end = r.long - RING - corner
        r = self.roads["R19"]  # The way to the quay of the factories, that is theirs: at its north, from the bridge to the edge of their land.
        r.mouths.append((r.long - 13.0, r.long, 1))
        self.stops = {}  # name: (road, side, [(from, to) of each entry])
        for n, v in self.data.get("lots", {}).items():
            if v["kind"] == "stop":
                r = self.roads[v["road"]]
                s, lat = r.near(v["at"][0], -v["at"][1])
                side = 1 if lat > 0 else -1
                wide = 62 if r.cls == "highway" else 44
                gates = [(s + e * (v["half"][0] - 26) - wide / 2, s + e * (v["half"][0] - 26) + wide / 2) for e in (-1, 1)]
                r.mouths += [(a, b, side) for a, b in gates]
                self.stops[n] = (r, side, gates)
        self.ramps()

    def ramps(self):
        """Those of the crossings at two levels: from the edge of the highway up to the road."""
        for key, (on, sides, far, ways_) in plan.DIAMONDS.items():
            r, main = self.roads[key], self.roads[on]
            sr = next(s for o, s, _ in r.crosses if o == on)
            s0, _ = main.near(*r.at(sr)[:2])
            for side in sides:
                along = 1 if main.near(*r.at(sr + 60)[:2])[1] * side > 0 else -1  # Which way of r is at that side.
                top = sr + along * 128
                for way in ways_:
                    us = [far, far - 60, far - 130, far - 200, far - 270]
                    lats = [32, 38, 54, 70, 88]
                    path = [main.at(s0 + way * u, side * l)[:2] for u, l in zip(us, lats)]
                    end = r.at(top)[:2]
                    path += [main.at(s0 + way * 72, side * 124)[:2], end]
                    # It arrives square to the road.
                    n = np.array([r.way(top)[1], -r.way(top)[0]])
                    n = n if n @ (path[-2] - end) > 0 else -n
                    path[-2] = end + n * 74
                    path.insert(-1, end + n * 30)
                    p = route.rounded(np.array(path), 58, 14)
                    p = route.even(p, 8.0)
                    s = route.along(p)
                    lat = np.array([abs(main.near(*q)[1]) for q in p])
                    joined = lat - 9 < main.half + 3
                    level = np.array([main.at(main.near(*q)[0])[2] for q in p])
                    z1 = float(r.at(top)[2])
                    fixed = {i: level[i] for i in np.where(joined & (s < 260))[0]}
                    fixed.update({i: z1 for i in np.where(s > s[-1] - 46)[0]})
                    last = max(i for i in fixed if s[i] < 260)
                    z = np.interp(s, [s[last], s[-1] - 46], [level[last], z1])
                    z[: last + 1] = level[: last + 1]
                    z = route.blur(z, 22, 8.0)
                    for i, v in fixed.items():
                        z[i] = v
                    name = f"{on}{key}{'D' if side > 0 else 'I'}{1 if way < 0 else 2}"
                    q = Road(name, {"title": "Ramal", "class": "ramp", "points": np.column_stack([p[:, 0], z, -p[:, 1]]), "from": ("ramp", on), "to": ("T", key), "structures": [], "crosses": []})
                    q.clip = np.maximum(0, main.half - (lat - 9))  # What the highway already covers.
                    q.clip_side = 1 if self.toward(q, main) else -1
                    first = int(np.argmax(lat + 9 > main.half + 0.5))
                    q.start = float(q.s[first])
                    corner = 16.0
                    q.end = q.long - r.half - corner
                    self.roads[name] = q
                    away = 1 if r.near(*q.at(q.long - 60)[:2])[1] > 0 else -1
                    r.mouths.append((top - 9 - corner, top + 9 + corner, away))
                    a, b = main.near(*q.at(q.start)[:2])[0], main.near(*q.at(q.s[last])[:2])[0]
                    main.mouths.append((min(a, b), max(a, b), side))
                    self.joins.append((q, 1, r, top, away, corner))

    @staticmethod
    def toward(q, main):
        """Whether the highway is at the right of a ramp."""
        m = q.at(120)
        s, _ = main.near(m[0], m[1])
        d = main.at(s)[:2] - m[:2]
        t = q.way(120)
        return d[0] * t[1] - d[1] * t[0] > 0

    @staticmethod
    def corner(r, main):
        return 26.0 if r.cls == "road" else 14.0 if r.cls == "track" else 30.0


plan.grown = True
_net = None


def net():
    global _net
    if _net is None:
        _net = Net()
    return _net


# ------------------------------------------------------------------------------- The ground


def _beds():
    """Every stretch that lies on the ground: segments with half their width and height."""
    out = []
    for i, r in enumerate(net().roads.values()):
        for j in range(len(r.p) - 1):
            m = lambda n: "" if not 0 <= n < len(r.p) - 1 else next((k for k, a, b in r.structures if a <= (r.s[n] + r.s[n + 1]) / 2 <= b), "")
            if m(j) or r.s[j + 1] < r.start - 1:
                continue
            kinds = {"": 0, "bridge": 1, "tunnel": 2}
            ends = []
            for way in (-1, 1):  # The bridge or tunnel that begins near each of its ends, and how far.
                found, n, gap = 0, j + way, 0.0
                while gap < 84 and 0 <= n < len(r.p) - 1:
                    if m(n):
                        found = kinds[m(n)]
                        break
                    gap += float(r.s[n + 1] - r.s[n])
                    n += way
                ends.append((found, gap if found else 0.0))
            out.append((*r.p[j], *r.p[j + 1], r.z[j], r.z[j + 1], r.half, i, ends[0][0], ends[1][0], ends[0][1], ends[1][1]))
    return np.array(out)


_cache = {}
WALL = 8.0


def native(x, y, fine=True):
    h, water = route.ground(np.asarray(x, float), -np.asarray(y, float), fine)
    return h, water


def graded(x, y, fine=True):
    """The ground with the roads: under them it is flat, and it goes back to what it was by slopes. Also the level of the water or nan."""
    if "beds" not in _cache:
        _cache["beds"] = _beds()
    beds = _cache["beds"]
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    shape = x.shape
    x, y = x.ravel(), y.ravel()
    h, water = native(x, y, fine)
    h, water = h.ravel().copy(), water.ravel()
    x0, x1, y0, y1 = x.min() - 330, x.max() + 330, y.min() - 330, y.max() + 330
    some = beds[(np.maximum(beds[:, 0], beds[:, 2]) > x0) & (np.minimum(beds[:, 0], beds[:, 2]) < x1) & (np.maximum(beds[:, 1], beds[:, 3]) > y0) & (np.minimum(beds[:, 1], beds[:, 3]) < y1)]
    fill, cut, bed = np.full(len(x), -1e9), np.full(len(x), 1e9), np.full(len(x), np.nan)
    inside, lid = np.full(len(x), 1e9), np.full(len(x), 1e9)
    for k in np.unique(some[:, 7]) if len(some) else ():
        b = some[some[:, 7] == k]
        wide = b[0, 6] + SHOULDER
        near, level, off = np.full(len(x), 1e9), np.zeros(len(x)), np.full(len(x), 1e9)
        roof = np.zeros(len(x), bool)
        for i in range(0, len(b), 60):
            q = b[i : i + 60]
            ax, ay, dx, dy = q[:, 0], q[:, 1], q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]
            l2 = dx * dx + dy * dy
            free = ((x[:, None] - ax) * dx + (y[:, None] - ay) * dy) / l2
            t = np.clip(free, 0, 1)
            d = np.hypot(x[:, None] - ax - t * dx, y[:, None] - ay - t * dy)
            # Beyond the end of a stretch, where a bridge or a tunnel begins, there is no flat ground.
            long = np.sqrt(l2)
            before = np.where(q[:, 8] > 0, np.maximum(-free * long - q[:, 10], 0), 0)
            after = np.where(q[:, 9] > 0, np.maximum((free - 1) * long - q[:, 11], 0), 0)
            over = before + after
            across = np.abs((x[:, None] - ax) * dy - (y[:, None] - ay) * dx) / long
            e = np.where(over > 0, np.hypot(np.maximum(across - wide, 0), over), np.maximum(d - wide, 0))
            tunnel = ((q[:, 8] == 2) & (before > 0)) | ((q[:, 9] == 2) & (after > 0))
            j = np.argmin(e + d * 1e-4, 1)
            r = np.arange(len(x))
            better = e[r, j] + d[r, j] * 1e-4 < off + near * 1e-4
            off[better], near[better] = e[r, j][better], d[r, j][better]
            level[better] = (q[j, 4] + (q[j, 5] - q[j, 4]) * t[r, j])[better]
            roof[better] = (tunnel[r, j] & (across[r, j] < 500))[better]
        some_near = near < 400
        fill = np.maximum(fill, np.where(some_near & ~roof, level - UNDER - off / SIDE, -1e9))
        cut = np.minimum(cut, np.where(some_near & ~roof, level - UNDER + off / CUT, 1e9))
        lid = np.where((off <= 0) & (near <= b[0, 6] + 1), np.minimum(lid, level - UNDER), lid)  # It never comes out of the asphalt of any of them.
        better = (off <= 0) & (near - b[0, 6] < inside)
        inside[better], bed[better] = (near - b[0, 6])[better], level[better] - UNDER
    for at, r, z in _rings():
        d = np.hypot(x - at[0], y - at[1])
        off = np.maximum(d - r - RING - SHOULDER, 0)
        fill, cut = np.maximum(fill, z - UNDER - off / SIDE), np.minimum(cut, z - UNDER + off / CUT)
        better = (off <= 0) & (inside > -3)
        inside[better], bed[better] = 0, z - UNDER
    for at, half, z, turn in _pads():
        c, s = math.cos(turn), math.sin(turn)
        u, v = (x - at[0]) * c + (y - at[1]) * s, -(x - at[0]) * s + (y - at[1]) * c
        off = np.hypot(np.maximum(np.abs(u) - half[0], 0), np.maximum(np.abs(v) - half[1], 0))
        fill, cut = np.maximum(fill, z - UNDER - off / SIDE), np.minimum(cut, z - UNDER + off / CUT)
        better = (off <= 0) & (inside > 0)
        inside[better], bed[better] = 0, z - UNDER
    h = np.minimum(np.maximum(h, fill), np.maximum(cut, -1e9))
    h = np.minimum(np.where(np.isnan(bed), h, bed), lid)
    for at, half in plan.CITY_NOW:  # The city is flat up to the motorway that comes down in it, that stands between walls.
        z = plan.CITY["height"]
        inner = (np.abs(x - at[0]) < half[0]) & (np.abs(-y - at[1]) < half[1])
        h = np.where(inner & ~(bed > z + 0.3), z, h)
    at, half = plan.VEGAS_NOW  # And so is Las Vegas, up to the last of the motorway.
    inner = (np.abs(x - at[0]) <= half[0]) & (np.abs(-y - at[1]) <= half[1])
    h = np.where(inner & np.isnan(bed), plan.VEGAS["height"], h)
    west, field = vegas_far(x, y)
    for d, room in ((field - 9, 34), (west, 70)):  # Its west and its airfield, as stage.py of tools/vegas levels them.
        t = np.clip(d / room, 0, 1)
        t = t * t * (3 - 2 * t)
        h = np.where((t < 1) & np.isnan(bed) & ~inner, h * t + plan.VEGAS["height"] * (1 - t), h)
    for r, a, b in _tunnels():  # The mountain covers them, also where its side was thin.
        m = (r.s > a - 60) & (r.s < b + 60)
        q = r.p[m]
        d = np.hypot(x[:, None] - q[:, 0], y[:, None] - q[:, 1])
        j = np.argmin(d, 1)
        off = np.where((j > 0) & (j < len(q) - 1), d[np.arange(len(x)), j], 1e9)
        inner = (r.s[m][j] > a + 5) & (r.s[m][j] < b - 5)
        h = np.where(inner, np.maximum(h, r.z[m][j] + 36 - np.maximum(off - r.half - 12, 0) * 0.9), h)
    for cx, cy, r, z in pits():
        d = np.hypot(x - cx, y - cy) / r
        h = np.where(d < 1.1, np.minimum(h, z - r * 0.55), h)
    return h.reshape(shape), water.reshape(shape)


def vegas_far(x, y):
    """How far each point is from the west of Las Vegas and from its airfield, 0 or less inside. Before its walls the land is as it was, and the
    flat ground begins WALL behind them: so that, drawn with a grid of 8, no slope comes out before the wall."""
    u, v = x - plan.VEGAS["at"][0], y + plan.VEGAS["at"][1]
    far = lambda u, v, q: np.maximum.reduce([q[0] - u, u - q[2], q[1] - v, v - q[3]])
    q = plan.VEGAS_WEST
    west = np.where((v > q[3] - WALL) | (u < q[0] + WALL) & (v > plan.WALL_END), 1e9, far(u, v, q))
    (a, b, turn), parts = plan.VEGAS_FIELD
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    fu, fv = (u - a) * c + (v - b) * s, (v - b) * c - (u - a) * s
    return west, np.minimum.reduce([far(fu, fv, p) for p in parts])


def _tunnels():
    return [(r, a, b) for r in net().roads.values() for k, a, b in r.structures if k == "tunnel"]


def _rings():
    return [(q["at"], q["r"], q["z"]) for q in net().rotaries.values()]


def _pads():
    """The lots of the stops, level with their road."""
    if "pads" not in _cache:
        out = []
        for v in net().data.get("lots", {}).values():
            if v["kind"] == "stop":
                out.append(((v["at"][0], -v["at"][1]), v["half"], v["height"], pad_turn(v)))
        _cache["pads"] = out
    return _cache["pads"]


def pad_turn(v):
    """Radians that a lot is turned: in its frame the road is at -y."""
    a = math.radians(v["looks"])
    fx, fy = math.sin(a), math.cos(a)  # Where its front looks, in the kit.
    return math.atan2(fy, fx) + math.pi / 2


def pits():
    """The craters: under them the ground is dug."""
    import ways

    if "pits" not in _cache:
        _cache["pits"] = [(*map(float, net().roads[k].at(s, lat)[:2]), r, float(net().roads[k].at(s)[2])) for k, v in ways.CRATERS.items() for s, lat, r in v]
    return _cache["pits"]


LANDS = None


def biome(x, y):
    """The name of the land there."""
    global LANDS
    if LANDS is None:
        LANDS = list(land.PLAN["LANDS"])
    i = land.sample(np.asarray(x, float), -np.asarray(y, float), fine=False)[1]
    return LANDS[int(i)] if np.ndim(i) == 0 else [LANDS[int(v)] for v in np.ravel(i)]


if __name__ == "__main__":
    n = net()
    print(list(land.PLAN["LANDS"]))
    for r in n.roads.values():
        q = r.at(np.linspace(0, r.long, 9))
        b = biome(q[:, 0], q[:, 1])
        print(r.key, r.cls, round(r.start), round(r.end), "of", round(r.long), [(round(a), round(b), s) for a, b, s in r.mouths], " ".join(dict.fromkeys(b)))
    for k, v in n.rotaries.items():
        print(k, [(r.key, round(math.degrees(a))) for r, _, a, _ in v["arms"]])
    print(graded(*np.meshgrid([0, 500, 1000], [-700, -705, -760])))
