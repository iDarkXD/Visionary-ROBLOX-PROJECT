"""The buildings that fill the city: blocks of flats, offices and shops, each with its own front and its own ruin. All of them have all of their rooms."""

import numpy as np

import base  # noqa: F401
import bite
import facade as F
import house
import kit
import parts
import rooms

CLEAR = []


def lifts(h, n, x, y, count=2, side="N"):
    """The doors of the lifts, shut, on the wall of a corridor."""
    f = h.floor(n)
    for i in range(count):
        f.put("ElevatorDoors", x + i * 9, y - 0.52 if side == "N" else y + 0.52, 0.06, 0 if side == "N" else 180)


def repeat(h, first, kinds):
    """From `first` up the floors take turns between so many models."""
    for n in range(first + kinds, h.n):
        h.same[n] = first + (n - first) % kinds


def flats(k, name, x, y, yaw, w, d, storeys, skin="brick_red", style="brick", seed=1, homes=2, shops=("store",), ruin=(), stairs_at=0.5, words=None, lit=0.25):
    """Homes at both sides of a corridor; on the ground floor the hall, the laundry and one or two shops to the street."""
    n = len(storeys)
    h = house.House(k, name, x, y, yaw, w, d, storeys, skin, "paper_wall", seed)
    h.lit = lit
    mid = d / 2
    c0, c1 = mid - 4.5, mid + 4.5
    repeat(h, 1, 3)
    sw = 16
    sx = 0 if stairs_at < 0.5 else w - sw
    left = stairs_at < 0.5
    h.stair(sx, c1, sx + sw, d, 0, n)
    floor = ("carpet_wine", "carpet_sand", "carpet_blue")[seed % 3]
    wall = ("paper_rose", "paper_green", "paper_white")[seed % 3]
    row = [("flat", 0)] * homes
    back = [("flat", 0)] * max(1, homes - (1 if w / homes < 36 else 0))
    for m in range(1, n):
        house.corridor_floor(h, m, c0, c1, row, [("stair", sw), *back] if left else [*back, ("stair", sw)], floor, wall)
    h.door(n, "x", c1, sx + sw / 2, leaf="DoorGrey")  # On the roof
    # The ground floor: hall in the middle of the front
    hall = 20
    a, b = w / 2 - hall / 2, w / 2 + hall / 2
    h.room(0, "lobby", a, 0, b, c0, floor="checker", wall="paper_white")
    h.door(0, "x", 0, w / 2, 10.5, 9.4, "DoorWood", both=True)
    h.open(0, "x", c0, w / 2, 9, 10)
    h.room(0, "corridor", 0, c0, w, c1, floor="checker", wall=wall)
    h.door(0, "x", c1, sx + sw / 2, leaf="DoorGrey")
    r0, r1 = (sw, w) if left else (0, w - sw)
    m = r0 + (r1 - r0) * 0.55
    h.room(0, "laundry", r0, c1, m, d, floor="tile_floor", wall="tile_old")
    h.door(0, "x", c1, (r0 + m) / 2)
    h.room(0, "storage", m, c1, r1, d, floor="smooth", wall="brick_paint")
    h.door(0, "x", c1, (m + r1) / 2, leaf="DoorGrey")
    h.door(0, "x", d, (m + r1) / 2 + 4, leaf="DoorGrey")
    for i, (p, q) in enumerate(((0, a), (b, w))):
        kind = shops[i % len(shops)] if shops else "studio"
        h.room(0, kind, p, 0, q, c0, floor="tile_store" if shops else "boards", wall="paper_white")
        if shops:
            c = p + 5.5 if i else q - 5.5
            h.door(0, "x", 0, c, 5.8, 9.2, "DoorWhite")
            h.door(0, "x", c0, (p + q) / 2, leaf="DoorGrey")
            u, v = (p + 1.5, c - 4) if not i else (c + 4, q - 1.5)
            m2 = max(1, round((v - u) / 13))
            for j in range(m2):
                h.window(0, "S", u + (v - u) * (j + 0.5) / m2, (v - u) / m2 - 1.2, 8, 1.6, kind="shop")
        else:
            h.door(0, "x", c0, (p + q) / 2)
            h.row([0], "S", p + 6, 9, max(1, int((q - p) / 10)), 5.4, 6.4, 3)
    ups = range(1, n)
    pitch = w / max(2, round(w / 10.5))
    h.row(ups, "S", pitch / 2, pitch, None, 5.4, 6.8, 3)
    h.row(ups, "N", pitch / 2, pitch, None, 5.4, 6.8, 3, skip=[i for i in range(20) if sx - 1 < w - 0 and sx - 2 < pitch / 2 + i * pitch < sx + sw + 2])
    for s in "EW":
        h.window(0, s, mid, 5, 5, 4)
        for m in ups:
            h.window(m, s, mid, 5, 6.4, 3)
            for c in (d * 0.13, d * 0.87):
                if not (sx - 1 < (w if s == "E" else 0) < sx + sw + 1 and c > c1):
                    h.window(m, s, c, 5.4, 6.8, 3)
    h.build(rooms.furnish)
    dress(h, style, seed, words)
    if shops:
        names = {"store": ("QUICK MART", "sign_green"), "shop": (("SUNSET THRIFT", "HARDWARE", "RECORDS")[seed % 3], "sign_red"), "cafe": ("ROSIE'S DINER", "sign_teal")}
        for i, (p, q) in enumerate(((0, a), (b, w))):
            t, m = names.get(shops[i % len(shops)], ("FOR RENT", "sign_white"))
            F.board(h, "S", (p + q) / 2, 11.6, (q - p) - 4, 2.4, t, m, "paint_white" if m != "sign_white" else "sign_black", tilt=(seed * 7 + i * 5) % 9 - 4 if (seed + i) % 3 == 0 else 0)
            if (seed + i) % 2:
                F.awning(h, "S", (p + q) / 2, (q - p) - 6, 10.2, ("awning_red", "awning_green", "awning_tan")[seed % 3], torn=0.3)
    ruins(h, ruin, seed)
    return h


def offices(k, name, x, y, yaw, w, d, storeys, skin="office_wall", style="office", seed=1, ruin=(), words=None, lit=0.25, blocked=(), kinds=3, window=("office", 8.4, 7.4, 2.6)):
    """Offices, with their hall, lifts, stairs, meeting rooms and all that a company has."""
    n = len(storeys)
    h = house.House(k, name, x, y, yaw, w, d, storeys, skin, "paper_white", seed)
    h.lit, h.trim = lit, "steel_grey"
    repeat(h, 1, kinds)
    c0 = round(d * 0.5) - 1
    c1 = c0 + 10
    sw, tw = 16, 16
    h.stair(0, c1, sw, d, 0, n, blocked=blocked)
    plans = (
        ([("open_office", 0), ("meeting", 28)], [("stair", sw), ("toilets", tw, dict(floor="tile_floor", wall="tile_old")), ("breakroom", 0, dict(floor="vinyl")), ("office", 22)]),
        ([("office", 0), ("office", 0), ("office", 0), ("meeting", 30)], [("stair", sw), ("toilets", tw, dict(floor="tile_floor", wall="tile_old")), ("open_office", 0)]),
        ([("open_office", 0)], [("stair", sw), ("storage", tw), ("server", 0, dict(floor="lino_dark")), ("office", 0)]),
        ([("meeting", 32), ("open_office", 0), ("office", 20)], [("stair", sw), ("toilets", tw, dict(floor="tile_floor", wall="tile_old")), ("books", 0), ("breakroom", 0, dict(floor="vinyl"))]),
    )
    carpet = ("carpet_sand", "carpet_blue", "carpet_plain", "carpet_wine")
    for m in range(1, n):
        front, back = plans[(h.like(m) + seed) % 4]
        add = lambda row: [(r[0], r[1], {"floor": carpet[(seed + h.like(m)) % 4], **(r[2] if len(r) > 2 else {})}) for r in row]
        house.corridor_floor(h, m, c0, c1, add(front), add(back), "lino", "paper_white", leaf="DoorWhite")
        lifts(h, m, sw + 6, c1)
    h.door(n, "x", c1, sw / 2, leaf="DoorGrey")
    h.room(0, "hall_office", 0, 0, w * 0.62, c0, floor="marble_floor", wall="travertine", base="granite_black", base_high=1)
    h.door(0, "x", 0, w * 0.31, 11, 9.6, "Door", both=True)
    h.open(0, "x", c0, w * 0.31, 11, 11)
    h.room(0, "cafe", w * 0.62, 0, w, c0, floor="checker")
    h.door(0, "x", 0, w * 0.62 + 6, leaf="DoorWhite")
    h.door(0, "y", w * 0.62, c0 * 0.5, leaf="DoorWhite")
    h.room(0, "corridor", 0, c0, w, c1, floor="marble_floor", wall="travertine")
    for kind, a, b, more in (("toilets", sw, sw + tw, dict(floor="tile_floor", wall="tile_old")), ("server", sw + tw, (sw + tw + w) / 2, dict(floor="lino_dark")), ("storage", (sw + tw + w) / 2, w, dict(floor="smooth"))):
        h.room(0, kind, a, c1, b, d, **more)
        h.door(0, "x", c1, (a + b) / 2, leaf="DoorGrey")
    h.door(0, "x", c1, sw / 2, leaf="DoorGrey")
    h.door(0, "x", d, w - 8, leaf="DoorGrey")
    lifts(h, 0, sw + 6 + tw * 0 - 1, c1) if False else None
    kind, ww, wh, sill = window
    for s in "SENW":
        long = w if s in "SN" else d
        c = max(2, round(long / (ww + 1.6)))
        p = long / c
        h.row(range(1, n), s, p / 2, p, c, ww, wh, sill, kind, skip=[i for i in range(40) if s == "N" and p / 2 + i * p > w - sw - 2] if False else [i for i in range(40) if (s == "N" and p / 2 + i * p < sw + ww / 2) or (s == "W" and p / 2 + i * p > c1 - ww / 2)])
    c = max(2, round(w / 13))
    h.row([0], "S", w / c / 2, w / c, c, 10, 9, 1.2, "shop")
    h.build(rooms.furnish)
    dress(h, style, seed, words)
    ruins(h, ruin, seed)
    return h


# ------------------------------------------------------------------------------- Fronts and ruins


def dress(h, style, seed, words=None):
    rng = np.random.default_rng(seed)
    top = h.n - 1
    ups = range(1, h.n)
    if style == "brick":
        F.plinth(h, "stone_base", 2)
        F.cornice(h, "stone", 1.7, 1.7)
        F.bands(h, "stone", (1,), 0.5, 1.4)
        F.lintels(h, "S", ups, "stone", 0.8, 0.3)
        if h.n > 2:
            F.fire_escape(h, "S" if seed % 2 else "N", h.w * (0.27 if seed % 2 else 0.5), list(range(1, min(h.n, 7))))
        for m, ax, l, c, w, wh, sill, state, kind in h.windows:
            if m and ax == "x" and rng.random() < 0.18:
                side = "S" if l == 0 else "N"
                h.front(side, m).put("AcUnit", h.along(side, c) + 0.8, -F.OUT, sill + 0.05 - 1.6, 0)
        F.roof(h, seed, 1, h.n > 3)
    elif style == "stucco":  # Los Angeles: balconies and tiles
        F.plinth(h, "stone_base", 1.6)
        z = h.storeys[-1] + h.parapet
        for s in "SENW":
            f = h.front(s, top).ghost()
            long = h.w if s in "SN" else h.d
            f.hexa("tile_roof", [(-3.4, -3.4, z - 1.6), (long + 3.4, -3.4, z - 1.6), (long + 1, 0.4, z + 0.6), (-1, 0.4, z + 0.6)], [(-3.4, -3.4, z - 1.2), (long + 3.4, -3.4, z - 1.2), (long + 1, 0.4, z + 1.1), (-1, 0.4, z + 1.1)])
        done = set()
        for m, ax, l, c, w, wh, sill, state, kind in h.windows:
            if m and ax == "x" and l == 0 and (int(c) // 7) % 2 == 0:
                f = h.front("S", m).to(c, -F.OUT, 0)
                f.box("stucco_white", -4, -3.4, -0.6, 4, 0, 0)
                parts.rail(f, [(-3.9, 0), (-3.9, -3.3), (3.9, -3.3), (3.9, 0)], 0, 3.4, "steel_dark", bars=4, r=0.08)
        F.roof(h, seed, 2)
    elif style == "deco":
        F.plinth(h, "granite_black", 3)
        for s in "SEW":
            long = h.w if s in "SN" else h.d
            n = max(2, round(long / 21))
            F.pilasters(h, s, [long * i / n for i in range(n + 1)], "deco_green", 2.0, 0.7, range(h.n))
        F.bands(h, "deco_gold", (1,), 0.8, 0.8)
        z = h.storeys[-1] + h.parapet
        f = h.front("S", top)
        for i, (a, q) in enumerate(((0.3, 5), (0.2, 9), (0.1, 13))):  # The stepped crest
            f.ghost().box("deco_green" if i == 1 else h.skin, h.w * (0.5 - a), -F.OUT - 0.2 - 0.25 * i, z - 2, h.w * (0.5 + a), 0.2, z + q)
        F.cornice(h, "deco_green", 0.6, 1.0)
        F.roof(h, seed, 2)
    elif style == "office":
        F.plinth(h, "granite_black", 1.2)
        F.cornice(h, h.skin, 0.5, 1.2)
        for m in ups:
            F.bands(h, ("spandrel", "spandrel_green", "spandrel_bronze")[seed % 3], (m,), 0.25, 2.9, z=-0.6)
        F.roof(h, seed, 3)
    elif style == "stone":
        F.plinth(h, "granite_rose", 3)
        F.cornice(h, "stone", 2, 2)
        F.bands(h, "stone", (1, top), 0.7, 1.4)
        F.lintels(h, "S", ups, "stone")
        F.roof(h, seed, 2)
    F.dirt(h, "S", seed, 4)
    if words:
        F.letters(h, "S", h.w / 2, h.storeys[top] + 0.2, words, 2.0 if len(words) < 22 else 1.6, "mullion_dark", top, gone=(seed % max(3, len(words)),))


def ruins(h, ruin, seed):
    """ruin: ("corner", which of SW SE NE NW, floor where it begins, reach), ("hole", side, along it, floor, radius), ("fire", side, floor, along)"""
    for i, r in enumerate(ruin):
        if r[0] == "corner":
            x = 0 if "W" in r[1] else h.w
            y = 0 if "S" in r[1] else h.d
            bodies = bite.corner(seed * 10 + i, x, y, h.z[r[2]] + 4, r[3], h.top + 6 - h.z[r[2]] - 4, 9)
            bite.bite(h.k, [h.name + " P"], bodies, seed + i)
            sx, sy = (-1 if x == 0 else 1), (-1 if y == 0 else 1)
            if len(r) > 4 and r[4]:
                bite.rubble(h.k.of(h.zone(0)).to(0, 0, 0.6), seed + i, x + sx * 2, y + sy * 2, r[4], r[4], r[4] * 0.24)
        elif r[0] == "hole":
            _, side, c, n, rad = r
            p = {"S": (c, 0), "N": (c, h.d), "E": (h.w, c), "W": (0, c)}[side]
            bite.bite(h.k, [h.name + " P"], bite.crater(seed * 10 + i, *p, h.z[n] + 7, rad), seed + i)
        elif r[0] == "fire":
            _, side, n, c = r
            F.soot(h, side, n, c)
            F.soot(h, side, min(h.n - 1, n + 1), c, 6, 8, 7)


def spot(side, x0, y0, w, d):
    """x, y and yaw of a building of w by d whose front looks to that side, from the south west corner of its place."""
    return {"S": (x0, y0, 0), "N": (x0 + w, y0 + d, 180), "E": (x0 + d, y0, 90), "W": (x0, y0 + w, -90)}[side]


def bungalow(k, name, x, y, yaw, skin="stucco_yellow", seed=1, hole=None, garage=True, garden=True):
    """A house of the suburbs with its porch, its garage and its garden. 46 by 38, in a lot of 70 by 90; its front looks to the south."""
    w, d = 46, 38
    h = house.House(k, name, x, y, yaw, w, d, (12.4,), skin, "paper_wall", seed)
    h.parapet, h.roof_mat, h.lit = 0, None, 0.2
    walls = ("paper_blue", "paper_rose", "paper_green", "paper_white")
    h.room(0, "living", 0, 0, 24, 21, floor="boards", wall=walls[seed % 4])
    h.door(0, "x", 0, 19, 5.8, 9.2)
    h.room(0, "kitchen", 0, 21, 24, d, floor="vinyl", wall=walls[(seed + 1) % 4])
    h.open(0, "x", 21, 8, 8, 10)
    h.door(0, "x", d, 18, leaf="DoorWhite")
    h.room(0, "corridor", 24, 16, 38, 23, floor="boards", wall=walls[seed % 4], lamps=(1, 1))
    h.open(0, "y", 24, 18.8, 4.6, 9)
    h.room(0, "bath", 38, 14, w, 25, floor="tile_floor", wall="tile_old")
    h.door(0, "y", 38, 19.5, leaf="DoorWhite")
    h.room(0, "bedroom", 24, 0, w, 14, floor="carpet_sand", wall=walls[(seed + 2) % 4])
    h.room(0, "bedroom", 24, 25, w, d, floor="carpet_sand", wall=walls[(seed + 3) % 4])
    h.rooms[3]["box"], h.rooms[4]["box"] = (38, 14, w, 25), (24, 0, w, 14)
    h.rooms[2]["box"] = (24, 14, 38, 25)
    h.door(0, "x", 14, 31)
    h.door(0, "x", 25, 31)
    for s, c in (("S", 8), ("S", 35), ("N", 7), ("N", 35), ("W", 10), ("W", 30), ("E", 7), ("E", 32)):
        h.window(0, s, c, 6, 5.6, 3.4)
    h.build(rooms.furnish)
    z = 12.4
    f = h.k.of(h.zone(0)).to(0, 0, h.z[0])
    e, rise = 3.4, 9.5
    for s in (0, 1):  # Two slopes, along x
        y0, y1 = (-e, d / 2) if s == 0 else (d + e, d / 2)
        a, b = z - 1.0, z + rise - 0.4
        q = [(-e, y0, a), (w + e, y0, a), (w + e, y1, b), (-e, y1, b)]
        if s:
            q = [q[1], q[0], q[3], q[2]]
        f.ghost().hexa("tile_roof", q, [(p[0], p[1], p[2] + 0.7) for p in q])
        m = np.eye(4)
        ang = np.arctan2(b - a, abs(y1 - y0))
        long = float(np.hypot(b - a, y1 - y0))
        t = f.to(0 if s == 0 else w, y0, a + 0.7, 180 * s)
        m[1:3, 1:3] = [[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]
        t.collide(-e, 0, -0.7, w + e, long, 0, m)
    for x0 in (-0.9, w + 0.1):
        f.ghost().prism(skin, [(-1, z - 0.4), (d + 1, z - 0.4), (d / 2, z + rise - 0.4)], "x", x0, x0 + 0.8)
    # The porch
    f.box("smooth", 8, -9, -h.z[0], 30, -1, -0.02)
    f.box("tile_roof", 7, -10, 9.8, 31, -1, 10.4)
    for u in (8.6, 29.4):
        f.box("cabinet_white", u - 0.5, -9, 0, u + 0.5, -8, 9.8)
    f.put("Couch" if seed % 2 else "Plant", 12, -2.4, 0, 0)
    if garage:
        g = h.k.of(h.zone(0)).to(w + 1, 6, 0.6)
        g.wall(skin, (0, 0.5), (20, 0.5), 0, 11, 1, [(2, 18, 0, 9)])
        g.wall(skin, (19.5, 1), (19.5, 26), 0, 11, 1)
        g.wall(skin, (20, 25.5), (0, 25.5), 0, 11, 1, [(1.4, 7, 0, 9.2)])
        parts.doorway(g.to(15.8, 25.5, 0), 5.6, 9.2, 1, "DoorGrey", 80)
        g.box("roof_tar", -0.2, -1.5, 11, 21.5, 27.5, 11.8)
        g.ghost().box("smooth", 0, -15, 0, 20, 26, 0.1)
        F.roll_door(g.to(10, 0.5, 0), 16, 9, (0.7, 0.15, 0.95)[seed % 3], "cabinet_white", "cabinet_white")
        if seed % 2:
            g.put(("Wagon0", "Car2", "Pickup0")[seed % 3], 10, 13, 0.1, 180)
        else:
            g.put("Workbench", 7, 23, 0.1, 0)
            g.put("CratePile", 4, 15, 0.1, 20)
            g.mark("Loot", 14, 12, 0.1, 0, kind="tools")
    if hole:
        bite.bite(h.k, [h.name + " P"], bite.crater(seed, *hole, 8), seed)
    if not garden:
        return h
    # Its garden, with what is left of the fence
    q = h.k.of(h.zone(0)).to(0, 0, 0.62)
    rng = np.random.default_rng(seed)
    for a, b, c, e2 in ((-7, d + 1, w + 23, d + 26), (-7, -14, 7, -1.2), (-7, -1.2, -1.2, d + 1)):
        q.ghost().box("lawn", a, b, -0.02, c, e2, 0.05)
    for (ax, ay), (bx, by) in (((-7, -14), (-7, d + 26)), ((-7, d + 26), (w + 23, d + 26)), ((w + 23, d + 26), (w + 23, 6))):
        length = float(np.hypot(bx - ax, by - ay))
        t = q.to(ax, ay, 0, float(np.degrees(np.arctan2(by - ay, bx - ax))))
        for i in range(int(length / 7)):
            if rng.random() < 0.8:
                t.ghost().box("cabinet_white", i * 7 + 0.1, -0.1, 0.3, i * 7 + 6.9, 0.1, 5, 0)
                t.collide(i * 7, -0.15, 0, i * 7 + 7, 0.15, 5)
            t.box("cabinet_white", i * 7 - 0.2, -0.25, 0, i * 7 + 0.2, 0.25, 5.5)
    q.put("StreetTree" if seed % 3 else "Palm1", 6, d + 15, 0, seed * 50)
    q.put("Shrub", -4, -6, 0, seed * 70)
    q.put("TrashBin", w + 3, -10, 0)
    return h
