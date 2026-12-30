"""The skyscrapers. Most of their floors are shut (their doors are welded and there is nothing behind), but there is always a way to the top: the stairs that go
on change side at some floors, that have to be crossed. Everything of a floor that repeats is the same mesh.

Around the core, 44 by 24, there are the two stairs with the lifts between them; the corridor goes along its south.
"""

import math

import numpy as np

import base  # noqa: F401
import bite
import facade as F
import generic as G
import house
import parts
import rooms
import shapes

CORE = (44, 24)
GLASS = {"glass_tower": "spandrel", "glass_tower_green": "spandrel_green", "glass_tower_bronze": "spandrel_bronze"}
WET = dict(floor="tile_floor", wall="tile_old")
# What there can be in an open floor: rooms of the south (kind, part of the width), west wing, east wing, north
PLANS = {
    "company": ((("open_office", 2), ("meeting", 1)), "office", "books", "breakroom"),
    "bosses": ((("office", 1), ("meeting", 1), ("office", 1)), "meeting", "office", "lobby"),
    "machines": ((("server", 1), ("open_office", 1.4)), "storage", "server", "storage"),
    "homes": ((("living", 1.2), ("bedroom", 1), ("studio", 1.2)), "studio", "kitchen", "living"),
    "camp": ((("refuge", 1), ("empty", 1)), "storage", "refuge", "refuge"),
    "labs": ((("lab", 1.4), ("office", 1)), "lab", "storage", "lab"),
    "diner": ((("cafe", 1),), "kitchen", "toilets", "cafe"),
    "hotel": ((("studio", 1), ("studio", 1), ("studio", 1)), "bedroom", "bedroom", "lobby"),
    "ruin": ((("empty", 1), ("empty", 1)), "empty", "empty", "empty"),
}
FLOOR = {"kitchen": "vinyl", "breakroom": "vinyl", "cafe": "checker", "toilets": "tile_floor", "lab": "tile_store", "server": "lino_dark", "storage": "smooth", "empty": "smooth", "refuge": "carpet_sand"}


def plan(h, m, kinds, carpet="carpet_blue", wall="paper_white", balcony=False):
    """The rooms of an open floor. Returns the core: x of its two stairs, y of its front and back."""
    w, d = h.w, h.d
    wing, c1 = (w - CORE[0]) / 2, (d - 32) / 2 + 8
    c0, c2 = c1 - 8, c1 + CORE[1]
    south, west, east, north = PLANS[kinds]
    f = lambda kind: dict(floor=FLOOR.get(kind, carpet), wall="tile_old" if kind == "toilets" else wall)
    h.room(m, "corridor", 0, c0, w, c1, floor="lino", wall=wall)
    total, x = sum(q for _, q in south), 0
    for i, (kind, q) in enumerate(south):
        x1 = x + w * q / total
        h.room(m, kind, x, 0, x1, c0, **f(kind))
        h.door(m, "x", c0, (x + x1) / 2, leaf="DoorWhite")
        x = x1
    h.room(m, west, 0, c1, wing, d, **f(west))
    h.door(m, "x", c1, wing / 2, leaf="DoorWhite")
    h.room(m, east, w - wing, c1, w, d, **f(east))
    h.door(m, "x", c1, w - wing / 2, leaf="DoorWhite")
    h.room(m, north, wing, c2, w - wing, d, **f(north))
    h.door(m, "y", wing, (c2 + d) / 2, leaf="DoorWhite")
    h.door(m, "y", w - wing, (c2 + d) / 2, leaf="DoorWhite")
    for s in (-4.5, 4.5):
        h.floor(m).put("ElevatorDoors", w / 2 + s, c1 - 0.52, 0.06, 0)


def lobby(h, words_in=None):
    w, d = h.w, h.d
    wing, c1 = (w - CORE[0]) / 2, (d - 32) / 2 + 8
    c0, c2 = c1 - 8, c1 + CORE[1]
    m = dict(floor="marble_floor", wall="travertine", ceiling="ceiling_tile")
    h.room(0, "hall_office", 0, 0, w, c0, base="granite_black", base_high=1.2, **m)
    h.room(0, "corridor", 0, c0, w, c1, **m)
    h.door(0, "x", 0, w / 2, 12, 10, "Door", both=True)
    h.open(0, "x", c0, w * 0.3, 14, 13)
    h.open(0, "x", c0, w * 0.7, 14, 13)
    h.room(0, "cafe", 0, c1, wing, d, floor="checker", wall="paper_white")
    h.door(0, "x", c1, wing / 2, leaf="DoorWhite")
    h.room(0, "storage", w - wing, c1, w, d, floor="smooth", wall="brick_paint")
    h.door(0, "x", c1, w - wing / 2, leaf="DoorGrey")
    h.room(0, "meeting", wing, c2, w - wing, d, floor="carpet_sand", wall="paper_white")
    h.door(0, "y", wing, (c2 + d) / 2, leaf="DoorWhite")
    h.door(0, "y", w - wing, (c2 + d) / 2, leaf="DoorWhite")
    h.door(0, "x", d, w - wing / 2, leaf="DoorGrey")
    for s in (-4.5, 4.5):
        h.floor(0).put("ElevatorDoors", w / 2 + s, c1 - 0.52, 0.06, 0)


def sealed(h, m, x, y):
    """The door of a floor that is shut, from the stairs."""
    k = h.floor(m).to(x, y + 0.5, 0)
    g = k.ghost()
    g.box("steel_dark", -3, 0, 0, 3, 0.12, 9.4)
    g.box("cabinet_grey" if False else "steel_grey", -2.6, 0.1, 0.1, 2.6, 0.26, 9)
    for s in (-1, 1):
        g.beam("steel_dark", (-3.2, 0.4, 5 - 2.4 * s), (3.2, 0.4, 5 + 2.4 * s), 0.9, 0.2, up=(0, 1, 0))
    k.of(h.zone(0)).text("paint_red" if "paint_red" in base_table() else "paint_white", "CLOSED", 0, 0.52, 7.7, 0.8, 180)


def base_table():
    import mats
    return mats.TABLE


def walls(h, opened, glass, pitch=9.0, state=None, ground=True):
    """Windows all around: of the open floors, true ones; of the rest, only their glass."""
    h.blind_glass = glass
    for side in "SENW":
        long = h.w if side in "SN" else h.d
        n = round(long / pitch)
        p = long / n
        for m in range(h.n):
            high = h.storeys[m]
            if m == 0 and ground:
                h.row([0], side, p / 2, p, n, p - 1.6, 13, 1.2, "shop")
            elif m in opened:
                h.row([m], side, p / 2, p, n, p - 1.4, high - 4.4, 2.0, "office")
            else:
                for i in range(n):
                    h.blind.append((m, side, p * (i + 0.5), p - 1.4, high - 4.4, 2.0))


def tower(k, name, cx, cy, segs, skin, glass, seed, opened, ways, words=None, ruin=(), fins="mullion", lit=0.2, yaw=0, floor=13.0, first=20.0, pitch=9.0):
    """segs: (width, depth, floors) from below. opened: {floor: plan}. ways: for each of the two stairs, from which floor to which it goes on; the last
    floor + 1 is the roof. Returns its parts."""
    total = sum(s[2] for s in segs)
    opened = {0: "lobby", **opened}
    a = math.radians(yaw)
    out, g, z = [], 0, 0.7
    for i, (w, d, n) in enumerate(segs):
        x, y = -w / 2, -d / 2
        storeys = [first if g + m == 0 else floor for m in range(n)]
        h = house.House(k, f"{name} {'ABCDE'[i]}", cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a), yaw, w, d, storeys, skin, "paper_white", seed + i, floor0=z)
        h.lit, h.trim, h.footing, h.capped = lit, "steel_grey", i == 0, i < len(segs) - 1
        h.parapet = 3.4
        wing, c1 = (w - CORE[0]) / 2, (d - 32) / 2 + 8
        here = {m - g: q for m, q in opened.items() if g <= m < g + n}
        if h.capped:
            u, v, _ = segs[i + 1]
            h.over = [((w - u) / 2 - 0.9, (d - v) / 2 - 0.9, (w + u) / 2 + 0.9, (d + v) / 2 + 0.9)]
        if i == 0:
            lobby(h)
        models = {}
        for m, q in here.items():
            if q != "lobby":
                plan(h, m, q, ("carpet_blue", "carpet_sand", "carpet_plain", "carpet_wine")[(seed + m) % 4])
        for m in range(n):  # The shut ones are all the same.
            if m not in here:
                h.same[m] = models.setdefault("shut", m)
        for side, way in enumerate(ways):
            sx = wing if side == 0 else w - wing - 14
            for f, l in way:
                if f >= g + n or l < g:
                    continue
                lo, hi = max(f, g) - g, min(l, g + n) - g
                h.stair(sx, c1, sx + 14, c1 + CORE[1], lo, hi)
                for m in range(lo, hi + 1):
                    if m in here or (m == n and not h.capped):
                        h.door(m, "x", c1, sx + 7, leaf="DoorGrey")
                    elif m < n:
                        sealed(h, m, sx + 7, c1)
                if l < total and g <= l < g + n:  # Where one has to change
                    s = 1 if side == 0 else -1
                    h.floor(l - g).text("paint_yellow", "STAIRS UP >" if s > 0 else "< STAIRS UP", w / 2, c1 - 0.55, 10, 1.1)
        if i and 0 in here:  # To the terrace
            h.door(0, "x", 0, w * 0.22, leaf="DoorGrey")
        walls(h, here, glass, pitch, ground=i == 0)
        h.build(rooms.furnish)
        for side in "SENW":
            long = w if side in "SN" else d
            c = round(long / pitch)
            F.pilasters(h, side, [long * j / c for j in range(c + 1)], fins, 0.9, 0.9, range(1 if i == 0 else 0, n))
        F.bands(h, GLASS[glass], range(1 if i == 0 else 0, n), 0.3, 2.2, z=-0.7)
        if h.capped:
            t = k.of(h.zone(n - 1)).to(cx, cy, h.top + 0.1, yaw)
            u, v = segs[i + 1][:2]
            if w - u > 14:
                t.put("Planter", -w / 2 + 4, -d / 4, 0, 90)
                t.put("Planter", w / 2 - 4, d / 4, 0, 90)
                t.put("WoodenCrate" if False else "CratePile", -w / 4, -d / 2 + 4, 0, 20)
                t.mark("Loot", w / 4, -d / 2 + 4, 0, 0, kind="supplies")
        else:
            F.cornice(h, fins, 0.6, 1.4)
            F.roof(h, seed, 2)
        out.append(h)
        g += n
        z = h.top
    if words:
        F.letters(out[0], "S", out[0].w / 2, 15.6, words, 2.2, "mullion_dark", 0)
    for r in ruin:
        G.ruins(out[r[0]], (r[1:],), seed)
    return out


def spire(h, high=120):
    """On the roof, over the lifts: a mast with its ladder and its platform."""
    k = h.k.of(h.name + " Aguja").to(h.w / 2, (h.d - 32) / 2 + 8 + 12, h.top)
    k.box(h.skin, -7.5, -10, 0, 7.5, 10, 18)
    k.box("mullion_dark", -9, -11.5, 18, 9, 11.5, 18.8)
    parts.rail(k, [(-1.6, -11.2), (-8.7, -11.2), (-8.7, 11.2), (8.7, 11.2), (8.7, -11.2), (1.6, -11.2)], 18.8, 3.6, "steel")
    parts.ladder(k, 0, -11.9, 0, 18.8, 0, True)
    r0, r1, step = 4.0, 0.7, 10
    n = high // step
    leg = lambda i, a: ((r0 + (r1 - r0) * i / n) * a[0], (r0 + (r1 - r0) * i / n) * a[1], 18.8 + i * step)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    g = k.ghost()
    for j, a in enumerate(corners):
        b = corners[(j + 1) % 4]
        g.beam("steel_dark", leg(0, a), leg(n, a), 0.5)
        for i in range(n):
            g.beam("steel_dark", leg(i, a), leg(i + 1, b), 0.22)
            g.beam("steel_dark", leg(i + 1, a), leg(i + 1, b), 0.22)
    g.rod("steel_grey", leg(n, (0, 0)), (0, 0, 18.8 + high + 34), 0.45, 0.12, 8)
    g.ball("lamp_red" if "lamp_red" in base_table() else "sign_red", 0, 0, 18.8 + high + 34, 0.7)
    k.light(0, 0, 18.8 + high + 34, (1, 0.15, 0.1), 2, 60)
    k.collide(-4, -4, 18.8, 4, 4, 18.8 + high)
    k.mark("Loot", 5.5, 5, 18.8, 0, kind="rare")
    k.mark("Top", 0, -8, 18.8, 0)


# ------------------------------------------------------------------------------- The round one


def round_tower(k, name, cx, cy, n, opened, ways, seed=1, r=47.0, floor=12.0, words=None):
    """The hotel: a square of rooms with a round balcony at each floor."""
    s = 32
    h = house.House(k, name, cx - s, cy - s, 0, 2 * s, 2 * s, [18.0] + [floor] * (n - 1), "stucco_white", "paper_white", seed)
    h.lit, h.parapet = 0.2, 0
    wing, c1 = (h.w - CORE[0]) / 2, (h.d - 32) / 2 + 8
    lobby(h)
    here = {0, *opened}
    for m, q in opened.items():
        plan(h, m, q, ("carpet_wine", "carpet_sand")[m % 2], ("paper_rose", "paper_white", "paper_green")[m % 3])
        for x in (h.w * 1 / 6, h.w / 2, h.w * 5 / 6):  # To the balcony
            h.door(m, "x", 0, x + 4, leaf="DoorWhite")
    shut = None
    for m in range(1, n):
        if m not in here:
            shut = shut or m
            h.same[m] = shut
    for side, way in enumerate(ways):
        sx = wing if side == 0 else h.w - wing - 14
        for f, l in way:
            h.stair(sx, c1, sx + 14, c1 + CORE[1], f, l)
            for m in range(f, l + 1):
                if m in here or m == n:
                    h.door(m, "x", c1, sx + 7, leaf="DoorGrey")
                else:
                    sealed(h, m, sx + 7, c1)
            if l < n:
                h.floor(l).text("paint_yellow", "STAIRS UP >" if side == 0 else "< STAIRS UP", h.w / 2, c1 - 0.55, 9.6, 1.1)
    for side in "SENW":
        for m in range(n):
            if m == 0:
                h.row([0], side, 8, 16, 4, 11, 11, 1.4, "shop")
            elif m in here:
                h.row([m], side, 4, 8, 8, 6, 6.6, 3, "office")
            else:
                for i in range(8):
                    h.blind.append((m, side, 4 + 8 * i, 6, 6.6, 3))
    h.build(rooms.furnish)
    arc = lambda a0, a1, q, rr=r: [(s + rr * math.cos(a0 + (a1 - a0) * i / q), s + rr * math.sin(a0 + (a1 - a0) * i / q)) for i in range(q + 1)]
    e = math.asin((s + 0.98) / r)
    for m in range(1, n + 1):
        f = h.k.of(h.zone(min(m, n - 1))).to(0, 0, h.z[m])
        for q in range(4):
            mid = math.pi / 2 * q
            half = math.pi / 2 - e if False else math.acos((s + 0.98) / r)
            pts = arc(mid - half, mid + half, 12)
            low = 0.02 if q % 2 else 0
            f.ghost().prism("stucco_white", pts, "z", -1.2 - low, -low)
            f.ghost().prism("smooth", [((x - s) * 0.985 + s, (y - s) * 0.985 + s) for x, y in pts], "z", -low, 0.04 - low)
        for q, (x0, y0, x1, y1) in enumerate(((s + s, 2, r + s - 1.5, 2 * s - 2), (2, s + s, 2 * s - 2, r + s - 1.5), (s - r + 1.5, 2, 0, 2 * s - 2), (2, s - r + 1.5, 2 * s - 2, 0))):
            f.collide(x0, y0, -1.2, x1, y1, 0)
        rng = np.random.default_rng(seed * 7 + (h.like(m) if m < n else 999))
        ring = arc(0, 2 * math.pi, 40, r - 0.5)
        for i in range(40):
            a, b = ring[i], ring[i + 1]
            if m in here and rng.random() < 0.09 and m < n:
                continue
            t = f.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
            long = math.dist(a, b)
            t.box("stucco_white", 0, -0.3, 0, long, 0.3, 3.2)
            if i % 5 == 0 and m < n:  # Fins between the balconies
                t.box("stucco_sand", -0.4, -0.2, 0, 0.4, 3.4, floor - 1.2)
    f = h.k.of(h.zone(0)).to(0, 0, h.z[0])  # Its columns, in the street
    for i in range(16):
        a = math.pi / 8 * i
        f.drum("stucco_white", s + (r - 3) * math.cos(a), s + (r - 3) * math.sin(a), 0, 1.3, 16.8, 12)
    shapes.disc(f.ghost(), "granite_rose", s, s, r, 0.03, seed, 0.0, 40)
    F.roof(h, seed, 2)
    if words:
        t = h.k.of(h.zone(n - 1)).to(s, s - r + 1, h.top + 3.2)
        t.text("sign_red", words, 0, -0.4, 5.2, 7, 0, deep=0.8)
        t.box("steel_dark", -len(words) * 2.5, -0.3, 0, len(words) * 2.5, 0.1, 1)
        t.ghost().box("steel_dark", -len(words) * 2.5, -0.45, 6.5, len(words) * 2.5, -0.05, 7.1)
        for i in range(5):
            x = (i - 2) * len(words) * 1.15
            t.ghost().beam("steel_dark", (x, 0, 0), (x, 0, 8), 0.4)
            t.ghost().beam("steel_dark", (x, 0, 7), (x, 6, -3), 0.3)
    return h


# ------------------------------------------------------------------------------- The one that was not finished


def unfinished(k, name, x, y, w, d, n, seed=1, floor=12.5):
    h = house.House(k, name, x, y, 0, w, d, [16.0] + [floor] * (n - 1), "office_grey", "plaster_worn", seed)
    h.no_skin = {(m, s) for m in range(n) for s in "SENW"}
    h.roof_mat, h.parapet = None, 0
    h.stair(w - 18, d - 30, w - 2, d - 4, 0, n - 1, wall="brick_block" if "brick_block" in base_table() else "smooth")
    for m in range(n):
        h.door(m, "x", d - 30, w - 10, 6, 9.4, None)
    for m in range(n):
        h.same[m] = m % 3
    h.hole(n, 0, 0, w, d)  # It has no roof
    h.build()
    rng = np.random.default_rng(seed)
    xs, ys = np.linspace(3, w - 3, 5), np.linspace(3, d - 3, 5)
    for m in range(n):
        f = h.floor(m)
        high = h.storeys[m] - 1.2 if m < n - 1 else 9
        inside = lambda u, v: w - 20 < u < w and d - 32 < v < d - 2
        for i, u in enumerate(xs):
            for j, v in enumerate(ys):
                if inside(u, v):
                    continue
                if m == n - 1:
                    if (i + j) % 2:
                        f.box("office_grey", u - 1.1, v - 1.1, 0, u + 1.1, v + 1.1, rng.uniform(3, 9))
                    for a in (-0.8, 0.8):
                        for b in (-0.8, 0.8):
                            f.ghost().rod("rebar", (u + a, v + b, 0), (u + a * 1.2, v + b * 1.2, 12), 0.09, sides=5)
                    continue
                f.box("office_grey", u - 1.1, v - 1.1, 0, u + 1.1, v + 1.1, high)
        t = m % 3
        q = np.random.default_rng(seed * 10 + t)
        for a, b in (((0.4, 0.4), (w - 0.4, 0.4)), ((w - 0.4, 0.4), (w - 0.4, d - 0.4)), ((w - 0.4, d - 0.4), (0.4, d - 0.4)), ((0.4, d - 0.4), (0.4, 0.4))):
            for i in range(6):  # Orange nets, with some gone
                if q.random() < 0.28 or m == 0:
                    continue
                p0, p1 = np.array(a) + (np.array(b) - a) * i / 6, np.array(a) + (np.array(b) - a) * (i + 1) / 6
                parts.rail(f, [tuple(p0), tuple(p1)], 0, 3.4, "sign_orange" if "sign_orange" in base_table() else "sign_red", bars=2, every=20)
        if m < n - 1:
            things = ("CratePile", "FireBarrel", "WoodenCrate", "ToolCart", "BoxOpen", "CratePile")
            for i in range(4):
                u, v = q.uniform(8, w - 26), q.uniform(8, d - 36)
                name2 = things[int(q.integers(len(things)))]
                if min(abs(u - c) for c in xs) < 4 and min(abs(v - c) for c in ys) < 4:
                    continue
                (rooms.hangars.loot(f, name2, u, v, 0, q.uniform(0, 360)) if name2 in rooms.HEAVY else f.put(name2, u, v, 0, q.uniform(0, 360)))
            u = q.uniform(10, w - 30)
            for i in range(5):  # Beams and planks that were to be used
                f.box("wood_old", u, 12.4 + i * 1.1, 0, u + 14, 13.3 + i * 1.1, 0.5 + 0.5 * (i % 2))
            if m % 3 == 1:
                f.mark("Loot", 12, d - 12, 0, 0, kind="tools")
        for i in range(3):  # Walls that were begun
            if m < n * 0.6 and q.random() < 0.7:
                u = (0, 0.5, 0.25)[i] * w
                shapes.broken_wall(f, "brick_block" if "brick_block" in base_table() else "brick_paint", (4 + u * 0.8, d * (0.35 + 0.1 * i)), (18 + u * 0.8, d * (0.35 + 0.1 * i)), 0, lambda c: 3 + 5 * abs(math.sin(c * 0.4 + i)), 0.7)
    # The scaffold of the front, to the seventh floor
    f = h.k.of(h.zone(0)).to(0, -5.6, 0.6)
    top = h.z[7]
    for i in range(9):
        u = 2 + (w - 4) * i / 8
        for v in (0, 4.4):
            f.ghost().rod("steel_grey", (u, v, 0), (u, v, top + 3), 0.16, sides=6)
    for m in range(1, 8):
        z = h.z[m] - 0.6
        for i in range(8):
            if rng.random() < 0.8:
                u = 2 + (w - 4) * i / 8
                f.box("wood_old", u, 0.2, z - 0.35, u + (w - 4) / 8, 4.3, z)
        for v in (0,):
            f.ghost().rod("steel_grey", (2, v, z + 3), (w - 2, v, z + 3), 0.12, sides=6)
            f.ghost().rod("steel_grey", (2, v, z), (w - 2, v, z), 0.12, sides=6)
        for i in range(0, 8, 2):
            u = 2 + (w - 4) * i / 8
            f.ghost().rod("steel_grey", (u, 0, h.z[m - 1] - 0.6), (u + (w - 4) / 8, 0, z), 0.1, sides=6)
    return h


def crane(k, name, x, y, high, yaw=30, jib=120, drop=-14):
    """A tower crane, whose arm hangs broken. Its ladder goes up inside to the cab."""
    k = k.of(name).to(x, y, 0.6, yaw)
    g = k.ghost()
    m, r, step = "sign_yellow", 3.0, 11
    n = int(high // step)
    k.box("smooth", -7, -7, -0.4, 7, 7, 2.2)
    c = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for j, a in enumerate(c):
        b = c[(j + 1) % 4]
        g.beam(m, (a[0] * r, a[1] * r, 2), (a[0] * r, a[1] * r, 2 + n * step), 0.6)
        for i in range(n):
            z = 2 + i * step
            p, q = (a, b) if i % 2 else (b, a)
            g.beam(m, (p[0] * r, p[1] * r, z), (q[0] * r, q[1] * r, z + step), 0.28)
            g.beam(m, (a[0] * r, a[1] * r, z + step), (b[0] * r, b[1] * r, z + step), 0.28)
    top = 2 + n * step
    parts.ladder(k, 0, 1.6, 2.2, top + 0.6, 0, False, "steel_grey")
    k.box("steel_dark", -4.4, -4.4, top, 4.4, -0.9, top + 0.6)
    k.box("steel_dark", -4.4, 2.2, top, 4.4, 4.4, top + 0.6)
    k.box("steel_dark", -4.4, -0.9, top, -1.6, 2.2, top + 0.6)
    k.box("steel_dark", 1.6, -0.9, top, 4.4, 2.2, top + 0.6)
    parts.rail(k, [(-4.3, -4.3), (-4.3, 4.3), (4.3, 4.3), (4.3, -4.3)], top + 0.6, 3.4, m)
    t = k.to(0, 0, top + 0.6)
    t.box("cabinet_white", 4.6, -4, 0, 9.2, 2, 0.4)  # The cab
    for q in ((4.6, -4, 9.2, -3.7), (4.6, 1.7, 9.2, 2), (8.9, -4, 9.2, 2)):
        t.box("glass", q[0], q[1], 3, q[2], q[3], 7)
        t.box("cabinet_white", q[0], q[1], 0.4, q[2], q[3], 3)
    t.box("cabinet_white", 4.4, -4.2, 7, 9.4, 2.2, 7.6)
    t.mark("Loot", 6.5, -1, 0.4, 0, kind="rare")

    def arm(a, b, wide, high_, count):
        a, b = np.array(a, float), np.array(b, float)
        up = np.array([0, 0, high_])
        side = np.array([wide / 2, 0, 0])
        for s in (-1, 1):
            g.beam(m, a + side * s, b + side * s, 0.45)
        g.beam(m, a + up, b + up, 0.45)
        for i in range(count):
            p, q = a + (b - a) * i / count, a + (b - a) * (i + 1) / count
            for s in (-1, 1):
                g.beam(m, p + side * s, (p + q) / 2 + up, 0.2)
                g.beam(m, (p + q) / 2 + up, q + side * s, 0.2)
            g.beam(m, p - side, p + side, 0.2)

    z = 9
    for a in c:
        g.beam(m, (a[0] * r, a[1] * r, top + 0.6), (a[0] * 0.8, a[1] * 0.8, top + 26), 0.45)
    arm((0, -3, top + z), (0, -jib * 0.55, top + z), 4, 4, 9)
    arm((0, -jib * 0.55, top + z), (0, -jib * 0.72, top + z - jib * 0.36), 4, 4, 5)  # From here it hangs
    arm((0, 3, top + z), (0, 40, top + z), 4, 3, 5)
    k.box("smooth", -2.6, 30, top + z - 7, 2.6, 39, top + z + 0.5)
    g.rod("steel_dark", (0, 0, top + 26), (0, -jib * 0.5, top + z + 4), 0.14, sides=6)
    g.rod("steel_dark", (0, 0, top + 26), (0, 36, top + z + 3), 0.14, sides=6)
    k.collide(-2, -jib * 0.55, top + z - 0.3, 2, -3, top + z + 0.3)


def build(k):
    # Meridian Tower: 44 floors in three parts, with its spire
    N = 44
    opened = {1: "company", 2: "bosses", 6: "camp", 9: "machines", 15: "diner", 16: "company", 21: "ruin", 25: "labs", 30: "bosses", 31: "camp", 36: "homes", 41: "homes", 42: "bosses", 43: "diner"}
    t = tower(k, "Torre Meridian", 97, 107, ((100, 100, 15), (84, 84, 15), (68, 68, 14)), "stone", "glass_tower", 31, opened, (((0, 15), (30, N)), ((15, 30),)), "MERIDIAN TOWER",
              ruin=((1, "hole", "S", 60, 6, 15), (0, "hole", "E", 40, 9, 12), (2, "fire", "S", 6, 20)))
    spire(t[-1])
    # The hotel, round
    N = 32
    round_tower(k, "Hotel Aurora", 207, 98, N, {1: "diner", 2: "hotel", 7: "hotel", 12: "hotel", 13: "camp", 18: "hotel", 22: "homes", 23: "ruin", 27: "hotel", 31: "diner"}, (((0, 12), (22, N)), ((12, 22),)), 33, words="HOTEL AURORA")
    # The green slab
    N = 28
    opened = {1: "company", 5: "labs", 9: "company", 10: "camp", 14: "machines", 18: "bosses", 19: "company", 23: "ruin", 27: "bosses"}
    tower(k, "Torre Pacífico", 206, 262, ((94, 72, N),), "office_grey", "glass_tower_green", 35, opened, (((0, 10), (19, N)), ((10, 19),)), "PACIFIC TRUST", yaw=90 if False else 0,
          ruin=((0, "corner", "NE", 21, 30, 0), (0, "hole", "S", 60, 12, 12)), fins="mullion_dark")
    # The one that lost its top, in the south
    N = 24
    opened = {1: "company", 4: "company", 8: "labs", 9: "camp", 13: "bosses", 17: "homes", 18: "company", 22: "ruin", 23: "ruin"}
    tower(k, "Torre Orion", 206, -92, ((92, 88, N),), "travertine", "glass_tower_bronze", 37, opened, (((0, 9), (17, N)), ((9, 17),)), "ORION GROUP",
          ruin=((0, "corner", "SE", 18, 40, 34), (0, "hole", "W", 40, 10, 13)), fins="mullion_dark")
    unfinished(k, "Obra", 44, 224, 76, 78, 18, 39)
    crane(k, "Grúa", 134, 214, 262, 200)
