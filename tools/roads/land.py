"""The land of the map, worked out as tools/map/MapGround.lua does, but with numpy: how high it is, of which land, and where there is water.

    grid = land.load()                     # Prepares it the first time (a minute) and keeps it in previews/Carreteras/land.npz
    land.sample(x, z) -> height, land, flat, water (nan: none), ice     # Arrays, in map space: X east, Z south, the town at 0, 0, 0

It reads the tables of MapPlan.lua itself, so it follows it if it changes. land.py run alone checks the noise against that of Luau.
"""

import math
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(os.path.dirname(HERE), "map")
OUT = os.environ.get("ROADS_OUT") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "previews", "Carreteras")

# ------------------------------------------------------------------------------- math.noise of Luau

PERM = np.array([151, 160, 137, 91, 90, 15, 131, 13, 201, 95, 96, 53, 194, 233, 7, 225, 140, 36, 103, 30, 69, 142, 8, 99, 37, 240, 21, 10, 23, 190, 6, 148, 247, 120, 234, 75, 0, 26, 197, 62, 94, 252, 219, 203, 117, 35, 11, 32, 57, 177, 33, 88, 237, 149, 56, 87, 174, 20, 125, 136, 171, 168, 68, 175, 74, 165, 71, 134, 139, 48, 27, 166, 77, 146, 158, 231, 83, 111, 229, 122, 60, 211, 133, 230, 220, 105, 92, 41, 55, 46, 245, 40, 244, 102, 143, 54, 65, 25, 63, 161, 1, 216, 80, 73, 209, 76, 132, 187, 208, 89, 18, 169, 200, 196, 135, 130, 116, 188, 159, 86, 164, 100, 109, 198, 173, 186, 3, 64, 52, 217, 226, 250, 124, 123, 5, 202, 38, 147, 118, 126, 255, 82, 85, 212, 207, 206, 59, 227, 47, 16, 58, 17, 182, 189, 28, 42, 223, 183, 170, 213, 119, 248, 152, 2, 44, 154, 163, 70, 221, 153, 101, 155, 167, 43, 172, 9, 129, 22, 39, 253, 19, 98, 108, 110, 79, 113, 224, 232, 178, 185, 112, 104, 218, 246, 97, 228, 251, 34, 242, 193, 238, 210, 144, 12, 191, 179, 162, 241, 81, 51, 145, 235, 249, 14, 239, 107, 49, 192, 214, 31, 181, 199, 106, 157, 184, 84, 204, 176, 115, 121, 50, 45, 127, 4, 150, 254, 138, 236, 205, 93, 222, 114, 67, 29, 24, 72, 243, 141, 128, 195, 78, 66, 215, 61, 156, 180, 151], np.int32)
GRAD = np.array([(1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0), (1, 0, 1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1), (0, 1, 1), (0, -1, 1), (0, 1, -1), (0, -1, -1), (1, 1, 0), (0, -1, 1), (-1, 1, 0), (0, -1, -1)], np.float32)


def noise(x, y=0.0, z=0.0):
    x, y = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32))
    z = np.float32(z)
    fx, fy, fz = np.floor(x), np.floor(y), np.floor(z)
    xi, yi, zi = fx.astype(np.int64) & 255, fy.astype(np.int64) & 255, int(fz) & 255
    xf, yf, zf = x - fx, y - fy, float(z - fz)
    fade = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    u, v, w = fade(xf), fade(yf), fade(zf)
    p = PERM
    a = (p[xi] + yi) & 255
    b = (p[xi + 1] + yi) & 255
    aa, ab, ba, bb = (p[a] + zi) & 255, (p[a + 1] + zi) & 255, (p[b] + zi) & 255, (p[b + 1] + zi) & 255

    def g(h, dx, dy, dz):
        k = GRAD[h & 15]
        return k[..., 0] * dx + k[..., 1] * dy + k[..., 2] * dz

    lerp = lambda t, a, b: a + t * (b - a)
    la = lerp(u, g(p[aa], xf, yf, zf), g(p[ba], xf - 1, yf, zf))
    lb = lerp(u, g(p[ab], xf, yf - 1, zf), g(p[bb], xf - 1, yf - 1, zf))
    lc = lerp(u, g(p[aa + 1], xf, yf, zf - 1), g(p[ba + 1], xf - 1, yf, zf - 1))
    ld = lerp(u, g(p[ab + 1], xf, yf - 1, zf - 1), g(p[bb + 1], xf - 1, yf - 1, zf - 1))
    return lerp(w, lerp(v, la, lb), lerp(v, lc, ld))


# ------------------------------------------------------------------------------- MapPlan.lua


class T(list):
    """A table of Lua: a list with names."""

    def __init__(self, *a, **k):
        super().__init__(a)
        self.__dict__.update(k)

    def has(self, k):
        return k in self.__dict__


def _plan():
    s = open(os.path.join(MAP, "MapPlan.lua"), encoding="utf-8").read()
    s = re.sub(r"--\[\[.*?\]\]", "", s, flags=re.S)
    s = re.sub(r"--[^\n]*", "", s)
    size = np.array([float(v) for v in re.search(r"SIZE = Vector2.new\(([\d.]+), ([\d.]+)\)", s).groups()])
    town = np.array([float(v) for v in re.search(r"TOWN = Vector2.new\(([\d.]+), ([\d.]+)\)", s).groups()])
    drawing = np.array([float(v) for v in re.search(r"DRAWING = Vector2.new\(([\d.]+), ([\d.]+)\)", s).groups()])
    scale = size / drawing
    space = {"T": T, "V": lambda x, y: np.array([x, y], float), "at": lambda x, y: (np.array([x, y], float) - town) * scale, "true": True}
    m = re.search(r"local PLANT, CAVE_HILL, BUNKER = (.*)", s)
    space["PLANT"], space["CAVE_HILL"], space["BUNKER"] = eval(m[1], space)
    out = {"SCALE": scale, "GROWTH": math.sqrt(scale[0] * scale[1]) / 3, "at": space["at"]}
    for name in ("PLACES", "LANDS", "SPOTS", "AROUND_TOWN", "PASSES", "RANGES", "CLIFFS", "HILLS", "PEAKS", "RIVERS", "LAKES"):
        a = s.index(f"Plan.{name} = ") + len(f"Plan.{name} = ")
        depth, b = 0, a
        while True:
            depth += {"{": 1, "}": -1}.get(s[b], 0)
            b += 1
            if depth == 0:
                break
        body = s[a:b].replace("Vector2.new", "V").replace("{", "T(").replace("}", ")")
        out[name] = eval(body, space)
    snap = lambda p: np.round(p / 16) * 16
    out["LOW"], out["HIGH"] = snap(out["at"](0, 0)), snap(out["at"](*drawing))
    g = out["GROWTH"]
    wider, higher = g**0.75, g**0.35
    out["SPOTS"] = {n: [(*out["at"](p[0], p[1]), (p[2] if len(p) > 2 else 0) * g) for p in v] for n, v in out["SPOTS"].__dict__.items()}
    for c in out["CLIFFS"]:
        c.width, c.height = c.width * wider, c.height * higher
    for h in out["HILLS"]:
        if not h.has("isFixed"):
            h[2], h[3] = h[2] * higher, h[3] * wider
    return out


PLAN = _plan()
PLACES = PLAN["PLACES"].__dict__
at = PLAN["at"]
GATES = {"North": 24, "East": 91, "South": 180, "West": 268}  # TownGround.GATES
TOWN_RADIUS, TOWN_EDGE = 420, 425
STEP = 16
LOW, HIGH = PLAN["LOW"], PLAN["HIGH"]
COLUMNS, ROWS = int((HIGH[0] - LOW[0]) / STEP) + 1, int((HIGH[1] - LOW[1]) / STEP) + 1
FAR = 1e6
RIM_WIDTH = 720
BANK, BANK_HEIGHT = 170, 2.5
PASS_HALF, PASS_REACH, PASS_ROUNDS = 28, 90, 400


def toward(degrees, distance):
    return np.array([math.sin(math.radians(degrees)), -math.cos(math.radians(degrees))]) * distance


def edge_of(place, d):
    reach = place.radius if place.has("radius") else min(place.half[0] / max(abs(d[0]), 1e-3), place.half[1] / max(abs(d[1]), 1e-3))
    return place.at + d * reach


def route(line):
    pts = []
    for i, v in enumerate(line):
        if isinstance(v, T):
            pts.append(at(v[0], v[1]))
        elif v in PLACES:
            near = line[i + 1] if i + 1 < len(line) and isinstance(line[i + 1], T) else line[i - 1]
            d = at(near[0], near[1]) - PLACES[v].at
            pts.append(edge_of(PLACES[v], d / np.linalg.norm(d)))
        else:
            pts.append(toward(GATES[v], TOWN_EDGE))
    return np.array(pts)


def smoothstep(a, b, v):
    t = np.clip((np.asarray(v) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ridged(x, z, seed):
    r = 1 - np.abs(noise(x, z, seed)) * 2
    return r * np.abs(r)


def to_line(x, z, pts, extra=None):
    """How far a line is and, if extra is given, its value (one for each point) in the nearest place."""
    best, level = np.full(np.shape(x), FAR), np.zeros(np.shape(x))
    for i in range(len(pts) - 1):
        a, d = pts[i], pts[i + 1] - pts[i]
        dx, dz = x - a[0], z - a[1]
        t = np.clip((dx * d[0] + dz * d[1]) / max(d @ d, 1), 0, 1)
        r = np.hypot(dx - d[0] * t, dz - d[1] * t)
        if extra is not None:
            level = np.where(r < best, extra[i] + (extra[i + 1] - extra[i]) * t, level)
        best = np.minimum(best, r)
    return (best, level) if extra is not None else best


HEIGHTS = {
    "Desert": lambda x, z: 4 + 26 * noise(x / 430, z / 430, 1.1) + 13 * ridged(x / 230, z / 140, 4.7),
    "Forest": lambda x, z: 10 + 70 * noise(x / 470, z / 470, 2.6) + 18 * noise(x / 150, z / 150, 8.2),
    "Jungle": lambda x, z: 4 + 48 * noise(x / 360, z / 360, 3.4) + 17 * noise(x / 115, z / 115, 6.9),
    "Snow": lambda x, z: 42 + 84 * noise(x / 560, z / 560, 5.8) + 40 * ridged(x / 300, z / 300, 9.3),
    "Plains": lambda x, z: 3 + 18 * noise(x / 480, z / 480, 7.7),
    "Toxic": lambda x, z: -2 + 9 * noise(x / 240, z / 240, 4.1),
    "Canyon": lambda x, z: _canyon(x, z),
    "Savanna": lambda x, z: 6 + 30 * noise(x / 520, z / 520, 10.4) + 5 * noise(x / 120, z / 120, 2.7),
    "Meadow": lambda x, z: 9 + 44 * noise(x / 420, z / 420, 13.6) + 8 * noise(x / 130, z / 130, 4.4),
    "Burnt": lambda x, z: 6 + 36 * noise(x / 380, z / 380, 15.2) + 10 * noise(x / 110, z / 110, 7.3),
    "Swamp": lambda x, z: 1 + 6 * noise(x / 190, z / 190, 16.8),
}


def _canyon(x, z):
    n = noise(x / 460, z / 460, 12.3) + 0.3 * noise(x / 130, z / 130, 3.9)
    return 4 + 8 * noise(x / 300, z / 300, 1.8) + 52 * smoothstep(0.09, 0.14, n) + 46 * smoothstep(0.22, 0.27, n) + 44 * smoothstep(0.36, 0.41, n)


def _spots():
    out = []
    for name in PLAN["LANDS"]:
        own = list(PLAN["SPOTS"][name])
        own += [(*toward(d, 640), 0) for d in PLAN["AROUND_TOWN"].__dict__.get(name, ())]
        out.append(own)
    return out


def _lands_at(x, z):
    away = np.array([np.min([np.hypot(x - s[0], z - s[1]) - s[2] for s in spots], axis=0) for spots in _spots()])
    near = away.min(0)
    height = total = 0
    for i, name in enumerate(PLAN["LANDS"]):
        w = np.maximum(1 - (away[i] - near) / 380, 0) ** 2
        height = height + HEIGHTS[name](x, z) * w
        total = total + w
    return height / total, away


def outside(place, x, z):
    dx, dz = np.abs(x - place.at[0]), np.abs(z - place.at[1])
    if place.has("radius"):
        return np.maximum(np.hypot(dx, dz) - place.radius, 0)
    return np.hypot(np.maximum(dx - place.half[0], 0), np.maximum(dz - place.half[1], 0))


def _place_heights():
    for p in PLACES.values():
        if not p.has("height"):
            p.height = float(_lands_at(p.at[0], p.at[1])[0])
    PLACES["ToxicLake"].height = PLACES["PowerPlant"].height
    for lake in PLAN["LAKES"]:
        if not lake.has("level"):
            lake.level = float(_lands_at(lake.at[0], lake.at[1])[0]) - 4


_place_heights()


def prepare():
    x, z = np.meshgrid(LOW[0] + np.arange(COLUMNS) * STEP, LOW[1] + np.arange(ROWS) * STEP, indexing="ij")
    height, away = _lands_at(x, z)
    river, level = np.full(x.shape, FAR), np.zeros(x.shape)
    for r in PLAN["RIVERS"]:
        d, l = to_line(x, z, route(r), [p[2] for p in r])
        d = d - r.half
        level = np.where(d < river, l, level)
        river = np.minimum(river, d)
    way = np.min([to_line(x, z, route(p)) for p in PLAN["PASSES"]], axis=0)
    centre = np.hypot(x, z)
    open_ = np.minimum(np.minimum(smoothstep(50, 480, way), smoothstep(40, 420, river)), smoothstep(TOWN_RADIUS + 75, TOWN_RADIUS + 475, centre))
    flat, flat_height = np.zeros(x.shape), np.zeros(x.shape)
    town = T(at=np.zeros(2), radius=TOWN_RADIUS + 10, margin=190, height=0)
    for name, p in [*PLACES.items(), ("Town", town)]:
        out = outside(p, x, z)
        if name not in ("Cave", "RadioTower"):
            open_ = np.minimum(open_, smoothstep(40, 500, out))
        amount = 1 - smoothstep(0, p.margin, out)
        flat_height = np.where(amount > flat, p.height, flat_height)
        flat = np.maximum(flat, amount)
    for lake in PLAN["LAKES"]:
        open_ = np.minimum(open_, smoothstep(0, 400, np.hypot(x - lake.at[0], z - lake.at[1]) - lake.radius))
    rock = np.zeros(x.shape)
    for r in PLAN["RANGES"]:
        raw = to_line(x, z, route(r))
        d = raw + noise(x / 300, z / 300, 3.8) * r.width * 0.4
        peaks = 0.62 + 0.3 * ridged(x / 520, z / 520, 6.6) + 0.22 * ridged(x / 210, z / 210, 2.9) + 0.35 * noise(x / 700, z / 700, 9.8)
        more = np.where(raw > r.width * 1.3, 0, np.maximum(r.height * (1 - smoothstep(0, r.width, d)) * peaks, 0)) * open_
        height = height + more
        rock = np.maximum(rock, smoothstep(30, 120, more))
    pass_ = smoothstep(16, 72, way)
    for c in PLAN["CLIFFS"]:
        raw = to_line(x, z, route(c))
        d = raw + noise(x / 90, z / 90, 3.8) * c.width * 0.45
        amount = np.where(raw < c.width * 1.4, 1 - smoothstep(c.width * 0.35, c.width * 0.85, d), 0)
        height = height + c.height * amount * (1 + noise(x / 170, z / 170, 6.6) * 0.8) * pass_
        rock = np.maximum(rock, amount * pass_)
    for h in PLAN["HILLS"]:
        c = at(h[0], h[1])
        d = np.hypot(x - c[0], z - c[1]) / h[3] + noise(x / 120, z / 120, 2.9) * 0.3
        amount = np.where(d < 1, 1 - smoothstep(0, 1, d), 0)
        height = height + h[2] * amount * (0.2 + 0.8 * smoothstep(0, 220, way))
        if h[2] > 90:
            rock = np.maximum(rock, np.minimum(amount * 1.6, 1) * smoothstep(30, 130, way))
    for p in PLAN["PEAKS"]:
        d = np.hypot(x - p.at[0], z - p.at[1]) / p.radius + noise(x / 270, z / 270, 8.4) * 0.16
        shape = 1 + 0.26 * ridged(x / 320, z / 320, 4.2) + 0.2 * noise(x / 140, z / 140, 10.7)
        more = np.where(d < 1, p.height * np.clip(1 - np.maximum(d, 0), 0, 1) ** 1.25 * shape * smoothstep(10, 150, way), 0)
        height = height + more
        rock = np.maximum(rock, smoothstep(40, 140, more))
    edge = np.minimum(np.minimum(x - LOW[0], HIGH[0] - x), np.minimum(z - LOW[1], HIGH[1] - z)) + noise(x / 190, z / 190, 1.9) * 130
    more = (1 - smoothstep(60, RIM_WIDTH, edge)) * (200 + 110 * ridged(x / 300, z / 300, 7.1) + 120 * noise(x / 500, z / 500, 3.3))
    height = height + more
    rock = np.maximum(rock, smoothstep(40, 120, more))
    height = height + (flat_height - height) * flat
    rock = rock * (1 - flat)
    # levelPasses. In Luau each point is averaged with those already done in the same round; here with a sweep of two colors, that
    # ends in nearly the same.
    ways = way < PASS_REACH
    moves = ways & (flat < 0.95)
    h = height.copy()
    count = sum(np.roll(ways, s, a).astype(float) for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
    moves &= count > 0
    parity = np.add.outer(np.arange(COLUMNS), np.arange(ROWS)) % 2
    colors = [moves & (parity == c) for c in (0, 1)]
    for _ in range(PASS_ROUNDS):
        for c in colors:
            total = sum(np.roll(np.where(ways, h, 0), s, a) for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
            h[c] = total[c] / count[c]
    share = np.where(moves, 1 - smoothstep(PASS_HALF, PASS_REACH, way), 0)
    height = height + (h - height) * share
    rock = rock * (1 - share)
    return {"height": height, "flat": flat, "rock": rock, "river": river, "level": level, "lands": away, "way": way}


_grid = {}


def load():
    if not _grid:
        path = os.path.join(OUT, "land.npz")
        if os.path.exists(path) and os.path.getmtime(path) > max(os.path.getmtime(__file__), os.path.getmtime(os.path.join(MAP, "MapPlan.lua"))):
            with np.load(path) as f:
                _grid.update({k: f[k] for k in f.files})
        else:
            _grid.update(prepare())
            os.makedirs(OUT, exist_ok=True)
            np.savez_compressed(path, **{k: v.astype(np.float32) for k, v in _grid.items()})
    return _grid


def _locate(x, z):
    c, r = (x - LOW[0]) / STEP, (z - LOW[1]) / STEP
    i, j = np.clip(np.floor(c), 0, COLUMNS - 2).astype(int), np.clip(np.floor(r), 0, ROWS - 2).astype(int)
    return i, j, np.clip(c - i, 0, 1), np.clip(r - j, 0, 1)


def _between(v, i, j, u, w):
    a, b, c, d = v[..., i, j], v[..., i, j + 1], v[..., i + 1, j], v[..., i + 1, j + 1]
    near, far = a + (b - a) * w, c + (d - c) * w
    return near + (far - near) * u


def _carve(height, edge, level, depth, reach):
    bank = level + BANK_HEIGHT
    return np.where(edge > 0, bank + (height - bank) * smoothstep(0, BANK, edge), bank - (BANK_HEIGHT + depth) * smoothstep(0, reach, -edge))


def _quarry(x, z):
    d = np.hypot(x, z) + noise(x / 60, z / 60, 2.2) * 16
    share = np.clip((240 - d) / (240 - 62), 0, 1)
    level = share * 5
    whole = np.floor(level)
    depth = np.minimum((whole + smoothstep(0, 0.4, level - whole)) / 5, 1)
    ramp = np.where(x > 0, 1 - smoothstep(18, 30, np.abs(z)), 0)
    return 80 * (depth + (share - depth) * ramp)


def sample(x, z, fine=True):
    """The height of the town itself (TownGround.HeightAt) is not worked out: there it is 0. fine: with the small bumps."""
    grid = load()
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    spot = _locate(x, z)
    height, flat, rock = (_between(grid[k], *spot).astype(float) for k in ("height", "flat", "rock"))
    water, ice = np.full(x.shape, np.nan), np.zeros(x.shape, bool)
    if fine:
        height += (1 - flat) * (noise(x / 31, z / 31, 2.3) * 2.6 + noise(x / 13, z / 13, 8.1))
        height += rock * (noise(x / 39, z / 39, 5.5) * 22 + ridged(x / 88, z / 88, 11.2) * 26)
    river = _between(grid["river"], *spot).astype(float)
    near = (river < BANK + 20) & (flat < 1)
    river = river + noise(x / 60, z / 60, 9.1) * 16
    level = _between(grid["level"], *spot)
    carved = _carve(height, river, level, 9 + noise(x / 110, z / 110, 5.2) * 4, 24)
    height = np.where(near, height + (carved - height) * (1 - flat), height)
    is_river = near & (river < 0) & (flat == 0)
    water = np.where(is_river, level, water)
    for lake in PLAN["LAKES"]:
        edge = np.hypot(x - lake.at[0], z - lake.at[1]) - lake.radius
        near = (edge < BANK + 60) & (flat < 1)
        if not near.any():
            continue
        edge = edge + noise(x / 130, z / 130, 6.7) * 110 + 30
        if lake.has("isSwamp"):
            carved = _carve(height, edge, lake.level, lake.depth, 60)
            carved = carved + np.where(edge < 0, (noise(x / 62, z / 62, 8.8) * 14 + noise(x / 23, z / 23, 3.1) * 3) * smoothstep(0, 60, -edge), 0)
        else:
            carved = _carve(height, edge, lake.level, lake.depth, lake.radius * 0.5)
        carved = height + (carved - height) * (1 - flat)
        height = np.where(near, np.where(is_river, np.minimum(height, carved), carved), height)
        wet = near & (edge < 0) & (flat == 0)
        water = np.where(wet, lake.level, water)
        ice = np.where(wet, lake.has("isFrozen"), ice)
    ice = ice & (height < water)
    height = np.where(ice, water, height)
    water = np.where(ice, np.nan, water)
    p = PLACES["Quarry"].at
    d = np.hypot(x - p[0], z - p[1])
    height = np.where(d < 270, height - _quarry(x - p[0], z - p[1]), height)
    p = PLACES["ToxicLake"].at
    dx, dz = x - p[0], z - p[1]
    height = np.where(dx * dx + dz * dz < 240 * 240, height - 13 * (1 - smoothstep(120, 195, np.sqrt(dx * dx * 0.7 + dz * dz * 1.6) + noise(x / 70, z / 70, 3.3) * 60)), height)
    p = PLACES["Ruins"]
    d = np.maximum(np.abs(x - p.at[0]), np.abs(z - p.at[1]))
    inside = d < 170
    height = np.where(inside, height - (7 + noise(x / 40, z / 40, 1.4) * 5) * (1 - smoothstep(148, 166, d)), height)
    water = np.where(inside, p.height - 1.6, water)
    wx = x + noise(x / 90, z / 90, 11.5) * 85 + noise(x / 15, z / 15, 2.4) * 26
    wz = z + noise(x / 90, z / 90, 14.5) * 85 + noise(x / 15, z / 15, 7.9) * 26
    land = np.argmin(_between(grid["lands"], *_locate(wx, wz)), axis=0)
    return height, land, flat, water, ice


def raw(x, z):
    """Without the small bumps."""
    return sample(x, z, fine=False)[0]


COLORS = np.array([(222, 194, 140), (92, 122, 66), (66, 108, 62), (232, 236, 240), (150, 156, 92), (164, 176, 62), (200, 138, 98), (196, 172, 98), (128, 158, 80), (98, 90, 84), (92, 104, 66)], float)


def paint(x, z, step):
    """What is seen from above, shaded, 0 to 255: for a grid of points, rows from the north and columns from the west."""
    height, land, _, water, ice = sample(x, z)
    color = COLORS[land]
    gz, gx = np.gradient(height, step)
    shade = np.clip(0.95 - (gx + gz) * 0.55, 0.45, 1.3)
    steep = np.clip((np.hypot(gx, gz) - 0.5) / 0.5, 0, 1)[..., None]
    color = color * (1 - steep) + np.array((138, 128, 118)) * steep
    color = np.where((height > 235)[..., None], (240, 242, 246), color) * shade[..., None]
    wet = ~np.isnan(water) & (height < np.nan_to_num(water, nan=-1e9))
    color[wet] = (74, 128, 160)
    color[ice] = (186, 216, 230)
    return np.clip(color, 0, 255)


if __name__ == "__main__":
    # From the tests of Luau (tests/conformance/math.luau).
    print("noise", float(noise(0.5)), float(noise(0.5, 0.5)), float(noise(455.7204209769105, 340.80410508750134, 121.80087666537628)), "should be 0, -0.25, 0.5010709762573242")
    import time

    t = time.time()
    load()
    print("grid", COLUMNS, ROWS, round(time.time() - t, 1), "s")
    for n, p in PLACES.items():
        print(n, np.round(p.at), "height", round(p.height, 1), "sample", round(float(sample(p.at[0], p.at[1])[0]), 1))
