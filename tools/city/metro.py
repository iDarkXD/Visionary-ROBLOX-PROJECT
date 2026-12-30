"""The metro: three stations under Meridian Avenue, the tunnels between them and the way out to Las Vegas. In the west the tunnel fell in.

A station, in its own frame: its trains run along x; the mezzanine is under the street, with the gates, and from there one goes down to both platforms.
m = -1 turns it around. The breach of Union Plaza leads to the cellar of the bank.
"""

import math

import numpy as np

import base  # noqa: F401
import bite
import facade as F
import kit
import parts
import plan as P
import rooms
import shapes

R, (HALF, HIGH) = P.RAIL, P.TUNNEL
BED = R - 1  # Under the rails
PLAT = R + 4.2
MEZZ = -18
LONG = 80  # Half of a station
TRACKS = (-7.6, 7.6)
TURN = {"Palm Drive": -1, "Union Plaza": 1, "Eastgate": 1}
HOLES, CLEAR = [], []
for _name, (_x, _y) in P.STATIONS.items():
    _m = TURN[_name]
    for _s in (-1, 1):
        _a, _b = sorted((_x + _m * -36, _x + _m * -7))
        _c, _d = sorted((_s * 29.4, _s * 35.6))
        HOLES.append((_a, _c, _b, _d))
        CLEAR.append((_a - 6, _c - 4, _b + 9, _d + 4))


def props(store):
    if "TrainCar" in store.props:
        return
    for name, skin, seat, state in (("TrainCar", "steel_light", "sign_teal", 0), ("TrainCarBurnt", "soot_wall", "sign_black", 1)):
        p = kit.prop(store, name)  # 56 x 10.4, along x, over the rails. Its floor is at 4.2, as the platforms.
        g = p.ghost()
        rng = np.random.default_rng(5 + state)
        g.box("steel_dark", -27.5, -4.2, 1.2, 27.5, 4.2, 3.6)
        for x in (-19, 19):
            g.box("steel_dark", x - 5, -3.4, 0.5, x + 5, 3.4, 2.4)
            for a in (-3, 3):
                for s in (-1, 1):
                    g.rod("rust", (x + a, s * 2.5, 1.4), (x + a, s * 3.1, 1.4), 1.4, sides=14)
        p.box("rubber" if "rubber" in _table() else "sign_black", -28, -5.2, 3.6, 28, 5.2, 4.2)
        doors = [(-18, 5.6), (0, 5.6), (18, 5.6)]
        for s in (-1, 1):
            holes = []
            for x, w in doors:
                holes.append((x - w / 2 + 28, x + w / 2 + 28, 0, 7.6))
            for x in (-24, -11.8, -6.2, 6.2, 11.8, 24):
                holes.append((x - 2.2 + 28, x + 2.2 + 28, 3, 6.6))
            f = p.to(-28 if s < 0 else 28, s * 5.05, 4.2, 0 if s < 0 else 180)
            f.wall(skin, (0, 0), (56, 0), 0, 8, 0.3, holes)
            f.ghost().box("sign_blue" if not state else "rust", 0, -0.2, 2.0, 56, -0.14, 2.6) if False else None
            for x, w in doors:
                shut = rng.random()
                for q in (-1, 1):
                    e = w / 4 + (0 if shut < 0.25 else 2.2)
                    f.ghost().box(skin, x + 28 + q * e - w / 4, 0.18, 0.05, x + 28 + q * e + w / 4, 0.3, 7.5)
            for x in (-24, -11.8, -6.2, 6.2, 11.8, 24):
                if rng.random() < (0.6 if not state else 0.1):
                    f.ghost().box("glass", x + 28 - 2.2, -0.04, 3, x + 28 + 2.2, 0.04, 6.6)
            for x0, x1 in ((-27, -21.4), (-14.6, -3.4), (3.4, 14.6), (21.4, 27)):  # Benches
                f.ghost().box(seat, x0 + 28, 0.4, 1.5, x1 + 28, 2.0, 1.9, 0.08)
                f.ghost().box(seat, x0 + 28, 0.3, 1.9, x1 + 28, 0.6, 3.0, 0.06)
                f.ghost().box("steel_dark", x0 + 28.3, 0.5, 0, x1 + 27.7, 1.5, 1.5)
                f.collide(x0 + 28, 0.2, 0, x1 + 28, 2.0, 1.9)
        for s in (-1, 1):  # Ends, with their door open
            f = p.to(s * 27.85, -5.2 * -s if False else (5.2 if s < 0 else -5.2), 4.2, -90 if s < 0 else 90)
            f.wall(skin, (0, 0), (10.4, 0), 0, 8, 0.3, [(3.4, 7, 0, 7.4), (0.9, 2.7, 3.2, 6.4), (7.7, 9.5, 3.2, 6.4)])
        g.prism(skin, [(-5.2, 12.1), (5.2, 12.1), (4.4, 13), (2.6, 13.5), (-2.6, 13.5), (-4.4, 13)], "x", -28, 28)
        g.box("cabinet_white" if not state else "soot_wall", -27.8, -4.9, 11.7, 27.8, 4.9, 12.1)
        p.collide(-28, -5.2, 12, 28, 5.2, 13.4)
        for x in (-22, -10, 10, 22):
            g.rod("steel_grey", (x, 0, 4.2), (x, 0, 11.7), 0.11, sides=6)
        for s in (-1, 1):
            g.rod("steel_grey", (-26, s * 2.4, 10.6), (26, s * 2.4, 10.6), 0.09, sides=6)
        p.mark("Loot", 6, 1.6, 4.25, 0, kind="supplies")
    p = kit.prop(store, "Turnstile")  # One gate, along y: 3.6 wide with its post at +x.
    g = p.ghost()
    g.box("steel_light", 1.2, -2, 0, 2.1, 2, 3.4, 0.08)
    for a in (0, 120, 240):
        c, s = math.cos(math.radians(a + 20)), math.sin(math.radians(a + 20))
        g.rod("steel_grey", (1.2, 0.3 * c, 2.7 + 0.3 * s), (-1.3 + 0.8 * abs(s), 1.6 * c, 2.7 + 1.6 * s * 0.8), 0.1, sides=6)
    p.collide(1.2, -2, 0, 2.1, 2, 3.4)
    p = kit.prop(store, "TicketMachine")
    g = p.ghost()
    g.box("sign_blue", -1.5, -1.5, 0, 1.5, 0, 6.4, 0.08)
    g.box("sign_black", -1.1, -1.6, 3.6, 1.1, -1.5, 5.2)
    g.box("steel_light", -1.1, -1.58, 1.2, 0.2, -1.5, 2.0)
    g.text("paint_white", "TICKETS", 0, -1.52, 5.6, 0.5)
    p.collide(-1.5, -1.5, 0, 1.5, 0, 6.4)


def _table():
    import mats
    return mats.TABLE


# ------------------------------------------------------------------------------- Tunnels


def section(t):
    """The measures of the tunnel: t = 0 is that of the city, 1 that of the long one to Las Vegas, that is built in tools/roads. Half of its width, top,
    ballast, inner edge and height of the ledge, how much its corners are cut, distance of the tracks to the middle."""
    a, b = (HALF, R + HIGH, BED, HALF - 3.4, PLAT - 1.6, 1.0, TRACKS[1]), (21, R + 22.3, R - 0.62, 15.9, R + 3.3, 0.0, 9.5)
    return [p + (q - p) * t for p, q in zip(a, b)]


def sweep(k, mat, line, outline):
    """An open outline of (across, z), that may change with t, pushed along a line of (x, y, heading, t). Its face looks to the left of how it is drawn."""
    pts, faces = [], []
    for x, y, h, t in line:
        c, s = math.cos(h), math.sin(h)
        some = outline(*section(t))
        n = len(some)
        pts += [(x - s * u, y + c * u, z) for u, z in some]
    for i in range(len(line) - 1):
        for j in range(n - 1):
            a, b = i * n + j, (i + 1) * n + j
            faces.append((a, b, b + 1, a + 1))
    k.mesh(mat, pts, faces)


def tunnel(k, name, line, seed=1):
    """line: points (x, y, heading, t), some 20 apart. A block for each four of them."""
    rng = np.random.default_rng(seed)
    line = [p if len(p) == 4 else (*p, 0) for p in line]
    for part, i0 in enumerate(range(0, len(line) - 1, 4)):
        some = line[i0 : i0 + 5]
        q = k.of(f"{name} {part + 1}")
        g = q.ghost()
        wall = lambda H, top, bed, e, z, c, tr: [(-H, bed), (-H, top - 7 * c), (-H + 2.5 * c, top - 2.5 * c), (-H + 7 * c, top), (H - 7 * c, top), (H - 2.5 * c, top - 2.5 * c), (H, top - 7 * c), (H, bed)][::-1]
        sweep(g, "ballast" if "ballast" in _table() else "gravel", some, lambda H, top, bed, *_: [(-H, bed), (H, bed)])
        sweep(g, "smooth_old" if "smooth_old" in _table() else "office_grey", some, wall)
        for s in (-1, 1):  # A ledge to walk on, with its pipes
            o = 1 if s > 0 else -1
            sweep(g, "smooth", some, lambda H, top, bed, e, z, *_: [(s * e, bed), (s * e, z), (s * H, z)][::o])
            sweep(g, "line_yellow", some, lambda H, top, bed, e, z, *_: [(s * e, z + 0.02), (s * (e + 0.5), z + 0.02)][::o])
        for x0, x1 in zip(some, some[1:]):
            (ax, ay, ah, at), (bx, by, bh, bt) = x0, x1
            length = math.dist((ax, ay), (bx, by))
            t = q.to(ax, ay, 0, math.degrees(math.atan2(by - ay, bx - ax)))
            H, top, bed, inner, ledge, cut, tr = section((at + bt) / 2)
            m0, m1 = section(at), section(bt)
            e = 1.5 if abs(ah - bh) > 0.01 else 0
            t.collide(-e, -H - 1, bed - 2, length + e, H + 1, bed)
            t.collide(-e, -H - 1, top, length + e, H + 1, top + 2)
            for s in (-1, 1):
                a, b = sorted((s * H, s * (H + 2)))
                t.collide(-e, a, bed, length + e, b, top)
                a, b = sorted((s * inner, s * H))
                t.collide(-e, a, bed, length + e, b, ledge)
                for z, m, r in ((-30, "rust", 0.5), (-28.6, "steel_grey", 0.3), (-27.7, "sign_black", 0.22)):
                    t.ghost().rod(m, (-e * 0.3, s * (m0[0] - 0.7), z), (length + e * 0.3, s * (m1[0] - 0.7), z), r, sides=7, caps=False)
                track(t, 0, length, s * m0[6], s * m1[6], e, m0[2], m1[2])
            f = t.to(length / 2, 0, 0).ghost()  # A rib
            if cut > 0.7:
                for u0, z0, u1, z1 in ((-H + 0.5, bed, -H + 0.5, top - 7), (-H + 0.6, top - 7, -H + 3, top - 2.6), (-H + 3, top - 2.6, -H + 7, top - 0.4), (H - 0.5, bed, H - 0.5, top - 7), (H - 0.6, top - 7, H - 3, top - 2.6), (H - 3, top - 2.6, H - 7, top - 0.4), (-H + 7, top - 0.4, H - 7, top - 0.4)):
                    f.beam("smooth", (0, u0, z0), (0, u1, z1), 1.4, 1.0, up=(1, 0, 0))
        x, y, h, _ = some[len(some) // 2]
        t = q.to(x, y, 0, math.degrees(h))
        s = 1 if rng.random() < 0.5 else -1
        if rng.random() < 0.6:
            t.put("BunkerLamp", 3, s * (section(some[len(some) // 2][3])[0] - 0.2), -31.5, 0 if s > 0 else 180)
        if rng.random() < 0.5:
            rooms.debris(t.to(0, 0, BED), rng, rng.uniform(-14, 14), rng.uniform(-15, 15), 4, 14, ("rubble", "core"))
        t.mark("Zombies", 0, 0, BED, 0, count=3, dark=True)
        if rng.random() < 0.5:
            t.mark("Loot", rng.uniform(-10, 10), s * (HALF - 3), PLAT - 1.6, 0, kind="supplies")


def track(t, x0, x1, c, c1=None, e=0, bed=BED, bed1=None):
    """Two rails on their sleepers from x0 to x1, at c from the middle, that go over to c1."""
    c1, bed1 = c if c1 is None else c1, bed if bed1 is None else bed1
    g = t.ghost()
    n = max(1, round((x1 - x0) / 4))
    for i in range(n):
        u = (i + 0.5) / n
        x, v, z = x0 + u * (x1 - x0), c + (c1 - c) * u, bed + (bed1 - bed) * u
        g.box("wood_old", x - 0.55, v - 4, z - 0.1, x + 0.55, v + 4, z + 0.35)
    for s in (-1, 1):
        g.beam("rust", (x0 - e * 0.3, c + s * 2.6, R - 0.35), (x1 + e * 0.3, c1 + s * 2.6, R - 0.35), 0.36, 0.7)


def straight(x0, y0, x1, y1, step=20):
    n = max(1, round(math.dist((x0, y0), (x1, y1)) / step))
    h = math.atan2(y1 - y0, x1 - x0)
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, h) for i in range(n + 1)]


# ------------------------------------------------------------------------------- Stations


def station(k, name, seed, colour, tile):
    x, y = P.STATIONS[name]
    m = TURN[name]
    rng = np.random.default_rng(seed)
    zone = "Metro " + name
    out = k.to(x, y, 0, 0 if m > 0 else 180)
    a = out.of(zone + " andenes")
    b = out.of(zone + " vestíbulo")
    H, W, top = HALF, 37, MEZZ - 2
    edge = 13.2
    g = a.ghost()
    L = LONG
    # The hall
    a.box("office_grey", -L, -W - 2, BED - 2, L, W + 2, BED - 0.02)
    g.box("ballast" if "ballast" in _table() else "gravel", -L, -edge, BED - 0.02, L, edge, BED + 0.02)
    for c in TRACKS:
        track(a, -L, L, c)
    for s in (-1, 1):
        u, v = sorted((s * edge, s * W))
        a.box("smooth", -L, u, BED, L, v, PLAT - 0.02)
        g.box("tile_floor", -L, u, PLAT - 0.02, L, v, PLAT + 0.04)
        q = sorted((s * edge, s * (edge + 1.1)))
        g.box("line_yellow", -L, q[0], PLAT + 0.04, L, q[1], PLAT + 0.08)
        f = a.to(-s * L, s * (W + 0.5), PLAT, 0 if s > 0 else 180) if False else a.to(-L if s > 0 else L, s * (W + 0.5), PLAT, 0 if s > 0 else 180)
        f.wall(tile, (0, 0), (2 * L, 0), 0, top - PLAT, 1.0)
        f.ghost().box(colour, 0, -0.56, 8.5, 2 * L, -0.5, 11)
        f.ghost().box(colour, 0, -0.56, 0, 2 * L, -0.5, 1)
        for i in range(4):
            f.ghost().text("paint_white", name.upper(), 20 + i * 40, -0.58, 9.1, 1.5)
        for e in (-1, 1):  # The ends of the platforms
            w = a.to(e * (L - 0.5), s * (H + W) / 2, BED, 90)
            w.wall(tile, (-(W - H) / 2 - 0.6, 0), ((W - H) / 2 + 0.6, 0), 0, top - BED, 1.0)
        for i in range(7):
            c = -66 + i * 22
            a.box(tile, c - 1.3, s * 18.5 - 1.3, PLAT, c + 1.3, s * 18.5 + 1.3, top)
            g.box(colour, c - 1.4, s * 18.5 - 1.4, PLAT + 8.5, c + 1.4, s * 18.5 + 1.4, PLAT + 10)
        for i in range(5):
            t = a.to(-62 + i * 30, s * (W - 0.2), PLAT + 0.05, 0 if s > 0 else 180)
            if not (10 < -62 + i * 30 < 52):
                if rng.random() < 0.8:
                    rooms.hangars.loot(t, "Bench", 0, -1.6, 0, 0)
                else:
                    t.put("TrashBin", 0, -1.6, 0)
    for e in (-1, 1):  # Over the mouth of the tunnel
        a.box("office_grey", e * L - 0.5, -H, R + HIGH, e * L + 0.5, H, top + 1)
    # The ceiling of the platforms: the floor of the mezzanine and, at both sides, what is under the street
    stairs = [(12, s * 24.6, 48.5, s * 33.4) for s in (-1, 1)]
    holes = [(p, min(q, r_), r, max(q, r_)) for p, q, r, r_ in stairs]
    parts.plate(b, "office_grey", -L, -W - 2, L, W + 2, MEZZ - 2, MEZZ, holes)
    parts.plate(b.ghost(), "tile_floor", -52, -W, 52, W, MEZZ, MEZZ + 0.05, holes)
    # Mezzanine
    door = [(0, 0, 0, 0)]
    ins = [(-36, s * 29.4, -7, s * 35.6) for s in (-1, 1)]
    ins = [(p, min(q, r_), r, max(q, r_)) for p, q, r, r_ in ins]
    parts.plate(b, "office_grey", -54, -W - 2, 54, W + 2, -3.6, -2.0, ins)
    parts.plate(b.ghost(), "ceiling_tile", -52, -W, 52, W, -3.8, -3.6, ins)
    breach = name == "Union Plaza"
    for p, q, r_, l, hh in (((-53, W + 0.5), (53, W + 0.5), 0, 106, ()), ((53, -W - 0.5), (-53, -W - 0.5), 180, 106, [(14, 22, 0, 9)] if breach else ()), ((-52.5, -W - 1), (-52.5, W + 1), 90, 2 * W + 2, ()), ((52.5, W + 1), (52.5, -W - 1), -90, 2 * W + 2, ())):
        f = b.to(p[0], p[1], MEZZ, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
        f.wall(tile, (0, 0), (l, 0), 0, 14.6, 1.0, hh)
        f.ghost().wall(colour, (0.6, -0.54), (l - 0.6, -0.54), 9.6, 11, 0.08)
        f.ghost().text("paint_white", name.upper(), l / 2, -0.6, 9.75, 1.1)
    v = b.to(0, 0, MEZZ + 0.05)
    for i in range(12):  # The gates
        yy = -22 + i * 4
        if i != 7 and not -7 < yy < 1:
            v.put("Turnstile", 5.5, yy, 0, 0)
    for yy in (-30, 30):
        v.box("steel_dark", 5.2, yy - 6.8, 0, 5.8, yy + 5.6 if yy < 0 else yy + 6.8, 3.6)
    v.box("cabinet_white", 2, -4.5, 0, 9, -1.0, 3.2)  # The booth
    v.box("glass", 2, -4.6, 3.2, 9, -4.5, 7)
    v.box("glass", 2, -1.0, 3.2, 9, -0.9, 7)
    v.box("steel_dark", 1.8, -4.8, 7, 9.2, -0.7, 7.6)
    for i in range(4):
        v.put("TicketMachine", -51.9, -9 + i * 6, 0, 90)
    v.put("Newsstand", -24, -6, 0, 90)
    rooms.hangars.loot(v, "Bench", -24, 6, 0, 0)
    v.put("Planter", -14, 0, 0, 90)
    for i in range(3):
        rooms.hangars.loot(v, "VendingMachine", 51, -6 + i * 6, 0, -90)
    for i in range(6):
        v.put("PanelLamp" if rng.random() < 0.55 else "PanelLampOff", -40 + (i % 3) * 38, -14 + 28 * (i // 3), 14.15, 0)
    rooms.litter(v, rng, -48, -24, 48, 24, 26, z=0.02)
    rooms.debris(v, rng, -38, 18, 5, 16)
    v.mark("Loot", 46, 20, 0, 0, kind="supplies")
    v.mark("Zombies", 30, 0, 0, 0, count=4)
    # Down to the platforms: 24 studs, with a landing
    for s in (-1, 1):
        c = s * 29
        parts.stairs(b.to(48.4, c + s * 2.1, PLAT, 90), 4.4, MEZZ - PLAT, 36, "smooth", rails=(True, True))
        parts.stairs(b.to(48.4, c - s * 2.3, PLAT, 90), 3.6, MEZZ - PLAT, 36, "steel_grey", rails=(True, True), rail_mat="rubber")
        w0, w1 = sorted((s * 24.4, s * 33.6))
        parts.rail(b, [(12.2, w0), (48.7, w0), (48.7, w1), (12.2, w1)], MEZZ, 3.6, "steel_grey")
        b.text(colour, "PLATFORM 1" if s < 0 else "PLATFORM 2", 9.7, c, MEZZ + 9, 1.1, -90)
        g2 = b.ghost()
        g2.box("sign_black", 9.6 - 0.02, c - 5, MEZZ + 8.4, 9.9, c + 5, MEZZ + 10.6)
        # And up to the street
        t = b.to(-7, s * 32.5, MEZZ, 90)
        parts.stairs(t, 5.4, 0.6 - MEZZ, 28, "smooth", rails=(False, False))
        u0, u1 = sorted((s * 29.4, s * 35.6))
        for u in (u0, u1):
            b.box(tile, -36, u - (0.7 if u == u0 else 0), MEZZ, -7, u + (0 if u == u0 else 0.7), 0.6)
        for u in (u0, u1):
            b.ghost().rod("steel_grey", (-7, u + (0.3 if u == u0 else -0.3), MEZZ + 3.2), (-35, u + (0.3 if u == u0 else -0.3), 3.8), 0.12, sides=6)
        o = out.of(zone + " entradas").to(0, 0, 0.6)
        for i, (p, q) in enumerate((((-7, u0 - 0.35), (-36, u0 - 0.35)), ((-7, u1 + 0.35), (-36, u1 + 0.35)), ((-6.6, u0 - 0.7), (-6.6, u1 + 0.7)))):
            o.wall("granite_black", p, q, 0, 2.4, 0.7) if i < 2 else o.box("granite_black", -7, u0 - 0.7, 0, -6.3, u1 + 0.7, 2.4)
        parts.rail(o, [(-36, u0 - 0.35), (-6.65, u0 - 0.35), (-6.65, u1 + 0.35), (-36, u1 + 0.35)], 2.4, 1.6, "steel_dark", bars=2, solid=False)
        for u in (u0 - 0.35, u1 + 0.35):
            o.box("steel_dark", -36.6, u - 0.3, 0, -36, u + 0.3, 11)
        o.box(colour, -36.8, u0 - 0.9, 9, -35.8, u1 + 0.9, 11.6)
        o.text("paint_white", "METRO", -36.82, s * 32.5, 9.5, 1.7, -90)
        o.text("paint_white", name.upper(), -35.78, s * 32.5, 9.9, 0.75, 90)
    # Lamps of the platforms
    for i in range(6):
        for s in (-1, 1):
            a.put("TubeLamp" if rng.random() < 0.35 else "TubeLampOff", -66 + i * 26, s * 24, top - 0.1, 0)
    rooms.litter(a.to(0, 0, PLAT), rng, -70, 20, 70, 33, 18)
    rooms.litter(a.to(0, 0, PLAT), rng, -70, -33, 70, -20, 18)
    for s in (-1, 1):
        a.mark("Zombies", -30, s * 26, PLAT, 0, count=4, dark=True)
        a.mark("Loot", -70, s * 32, PLAT, 0, kind="supplies")
    return a, b


def build(k):
    props(k.store)
    ends = sorted((x - LONG, x + LONG) for x, _ in P.STATIONS.values())
    # Tunnels
    tunnel(k, "Túnel oeste", straight(-540, 0, ends[0][0], 0), 3)
    tunnel(k, "Túnel centro", straight(ends[0][1], 0, ends[1][0], 0), 5)
    tunnel(k, "Túnel este", straight(ends[1][1], 0, ends[2][0], 0), 7)
    jx, jy = P.JUNCTION
    B = P.BEND
    line = straight(ends[2][1], 0, jx - B, 0, 10) if ends[2][1] < jx - B else [(jx - B, 0, 0)]
    curve = [(jx - B + B * math.sin(t), -B + B * math.cos(t), -t) for t in np.linspace(0, math.pi / 2, 10)]
    tunnel(k, "Túnel curva", line[:-1] + curve, 9)
    way = straight(jx, -B, jx, jy)
    tunnel(k, "Túnel a Las Vegas", [(*p, max(0, min(1, (i - len(way) + 6) / 5))) for i, p in enumerate(way)], 11)
    # Where the west one fell in
    q = k.of("Túnel derrumbe")
    q.box("office_grey", -544, -HALF - 2, BED - 2, -540, HALF + 2, R + HIGH + 2)
    slope = lambda x, y: max(0.0, min(HIGH + 0.4, (HIGH + 2) * (1 - (x + 540) / 44) ** 0.8 if x < -496 else 0)) + 1.2 * math.sin(x * 0.7 + y * 0.4) * (1 if x < -500 else 0)
    shapes.heap(q.ghost(), "rubble", (-540, -HALF + 0.2, -494, HALF - 0.2), slope, 4.0, 5, 0.7, z=BED)
    for i in range(5):
        q.collide(-540 + i * 9, -HALF, BED, -531 + i * 9, HALF, BED + max(0.5, slope(-535 + i * 9, 0)))
    rng = np.random.default_rng(8)
    for i in range(16):
        x = rng.uniform(-530, -496)
        shapes.chunk(q, rng, "core" if i % 2 else "rubble", x, rng.uniform(-18, 18), BED + max(0, slope(x, 0)) * 0.9, rng.uniform(2, 5))
    # Palm Drive: people lived here
    a, b = station(k, "Palm Drive", 21, "sign_teal", "tile_metro")
    a.put("TrainCarBurnt", -30, TRACKS[0], R, 0)
    a.put("TrainCar", 27.5, TRACKS[0], R, 0)
    p = a.to(0, 0, PLAT + 0.05)
    for i, (u, v, yaw) in enumerate(((-60, 27, 80), (-52, 32, 95), (-38, 25, 60), (-20, 31, 90), (-60, -28, 90), (-40, -31, 80))):
        p.put("CotField", u, v, 0, yaw)
        p.put("Backpack0" if i % 2 else "Suitcase0", u + 4, v + 1.5, 0, yaw * 2)
    for u, v in ((-46, 28.5), (-30, -27)):
        p.put("FireBarrel", u, v, 0, 0)
    p.put("CratePile", -72, 27, 0, 20)
    p.put("Cans", -44, 24, 0, 0)
    rooms.hangars.loot(p, "MilitaryCrate", -72, -28, 0, 90)
    a.mark("Loot", -50, 30, PLAT, 0, kind="survivor")
    # Union Plaza: the ceiling fell, and there is the hole to the bank
    a, b = station(k, "Union Plaza", 22, "sign_red", "tile_metro")
    a.put("TrainCar", 40, TRACKS[1], R, 0)
    a.put("TrainCar", -17, TRACKS[1], R, 0)
    a.put("TrainCar", -40, TRACKS[0] - 0.6, R - 0.3, 3)
    x0, y0 = P.STATIONS["Union Plaza"]
    q = k.of("Metro boquete")
    u = x0 + 53 - 18  # The middle of the hole in the wall
    for s in (-1, 1):
        q.box("rubble", u + s * 5.2 - 1.2, -45, MEZZ - 1, u + s * 5.2 + 1.2, -37.4, MEZZ + 10)
    q.box("rubble", u - 6.4, -45, MEZZ + 9, u + 6.4, -37.4, MEZZ + 12)
    q.box("rubble", u - 6.4, -45, MEZZ - 1.5, u + 6.4, -37.4, MEZZ)
    for i in range(18):
        s = -1 if i % 2 else 1
        shapes.chunk(q, rng, "rubble" if i % 3 else "brick_old" if "brick_old" in _table() else "core", u + s * rng.uniform(3.6, 5), rng.uniform(-43.5, -34), MEZZ, rng.uniform(0.8, 2.2))
    for z, y1 in ((4.5, -39), (7.5, -41.5)):
        q.ghost().beam("wood_old", (u - 4.2, y1, MEZZ + z + 1), (u + 4.2, y1, MEZZ + z + 1.3), 0.6)
    q.box("rubble", u - 4.4, -42.6, MEZZ - 0.5, u + 4.4, -40.2, MEZZ + 0.85)  # A step up to the floor of the bank
    rooms.hangars.loot(k.of("Metro boquete"), "ToolCart", u + 8, -33, MEZZ + 0.05, 30)
    # Eastgate: flooded
    a, b = station(k, "Eastgate", 23, "sign_yellow", "tile_metro")
    a.put("TrainCar", 30, TRACKS[0], R, 0)
    a.ghost().box("water_film" if "water_film" in _table() else "water", -LONG, -13.1, BED + 2.6, LONG, 13.1, BED + 2.75)
    a.mark("Water", 0, 0, BED, 0, long=160, wide=26, deep=2.7)


def _unused():
    return F, bite
