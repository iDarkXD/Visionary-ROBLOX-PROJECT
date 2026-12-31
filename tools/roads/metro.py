"""The metro from the city to Las Vegas: 7,700 studs in the dark. The city and Las Vegas build their stations; everything between is here.

It is a box of concrete at both ends and a vault in the middle; under the plateau nobody finished it and it is bare rock. Along it there are
stopped trains, a flooded stretch, two falls of the roof, a station that was closed long before the war and where people hid afterwards, a
barricade of the militia and four stairs to the surface. One can always go through on foot, by a side, through a train or over the rubble.
Heights are over the top of the rails.
"""

import math

import numpy as np

import kit
import net as nets
import nets_util as util
import shapes
import trains
from net import Road, net
from ways import tube

STEP = 12.0
TRACK = 9.5  # Where each track is, at both sides of the middle.
WALK = (15.9, 21.0, 3.3)  # The walkway at each side: from, to and its height.
BED = -0.62  # Top of the ballast.
OUT = 22.0
STATION = (3060.0, 3330.0)
TYPES = [(0, "box"), (900, "vault"), (5640, "rock"), (6180, "box")]
FLOOD = (1750.0, 2400.0, 5.0)  # The tunnel goes down there, and the water stayed.
FALLS = [(2620.0, -1), (6980.0, 1)]  # Where the roof came down, and the side that it filled.
EXITS = [620, 1500, 4600, 5180]
NAME = "COPPER CREEK"
CITY_SQUARE = -5.75 + 0.65 + 0.05

_line = None


class Tunnel(Road):
    def __init__(self, points):
        super().__init__("Metro", {"title": "Metro", "class": "road", "points": points, "from": ("end", ""), "to": ("end", ""), "structures": [], "crosses": []})
        self.cls, self.half = "metro", OUT


def line():
    global _line
    if _line is None:
        pts = np.array(net().data["metro"]["points"], float)
        r = Tunnel(pts)
        a, b, deep = FLOOD
        t = np.clip(np.minimum((r.s - a + 130) / 130, (b + 130 - r.s) / 130), 0, 1)
        r.z = r.z - deep * t * t * (3 - 2 * t)
        _line = r
    return _line


def zone(s):
    return f"Metro {int(s // 240) + 1:02d}"


def frame(k, s, lat=0.0, z=0.0, level=False):
    """x to the right, y ahead, over the rails. level: it does not follow the slope."""
    r = line()
    x, y, h = r.at(s, lat)
    f = k.of(zone(s)).to(x, y, h + z, r.yaw(s) - 180)
    if level:
        return f
    c = 1 / math.hypot(1, r.slope(s))
    m = np.eye(4)
    m[1:3, 1:3] = [[c, -r.slope(s) * c], [r.slope(s) * c, c]]
    return f.tilt(m)


def kind(s):
    return [n for a, n in TYPES if s >= a][-1]


NOISE = np.random.default_rng(9).uniform(0, 1, (4096, 16))


def profile(s, way=None):
    """From the right floor to the left one, over the roof."""
    w = way or kind(s)
    if w == "box":
        half = [(21, -2), (21, 3.3), (21, 13), (21, 19), (17.5, 22.3), (9, 22.3), (0, 22.3)]
    else:
        half = [(21, -2), (21, 3.3), (21, 13), (18.8, 18.3), (14, 21.8), (7.5, 23.7), (0, 24)]
    if w == "rock":
        q = NOISE[int(round(s / STEP)) % 4096]
        half = [(x + (q[i] * 3.2 if i > 0 else 1) * (x > 0), z + (q[i + 7] * 3.0 if i > 2 else 0)) for i, (x, z) in enumerate(half)]
    left = [(-x, z) for x, z in half[:-1]][::-1]
    if w == "rock":
        left = [(x - NOISE[(int(round(s / STEP)) + 77) % 4096][i] * 2.5, z) for i, (x, z) in enumerate(left)]
    return half + left


def doors():
    """Where the stairs to the surface begin: (s, side, how far from the middle its shaft is)."""
    if "doors" not in nets._cache:
        out = []
        import sides

        for want in EXITS:
            if want == EXITS[0]:  # In the square that the city keeps for it (METRO_EXIT of tools/city/plan.py).
                out.append((618.0, 1))
                continue
            best = None
            for d in np.arange(-240, 241, STEP):
                s = round((want + d) / STEP) * STEP + STEP / 2
                for side in (-1, 1):
                    x, y, _ = line().at(s, side * 44)
                    if not sides.far_from_roads(x, y, None, 26) or util.wet(x, y):
                        continue
                    v = abs(d) / 60 + util.uneven(x, y, 18) * 2
                    if any(abs(x - q["at"][0]) < q["half"][0] + 40 and abs(-y - q["at"][1]) < q["half"][1] + 40 for q in net().data["villages"].values()):
                        continue
                    if best is None or v < best[0]:
                        best = (v, s, side)
            if best:
                out.append((best[1], best[2]))
            else:
                print("no place for the way out near", want)
        nets._cache["doors"] = out
    return nets._cache["doors"]


def shell(k):
    r = line()
    n = int(r.long // STEP)
    ss = np.append(np.arange(n) * STEP, r.long)
    if ss[-1] - ss[-2] < 3:
        ss = np.delete(ss, -2)
    skins = {"box": ("lining_wet", "lining", "lining", "lining", "lining", "lining"), "vault": ("lining_wet", "lining", "lining", "tunnel_dark", "tunnel_dark", "tunnel_dark"), "rock": ("rock_deep",) * 6}
    holes = {round(s - STEP / 2): side for s, side in doors()}
    for i in range(len(ss) - 1):
        a, b = ss[i], ss[i + 1]
        mid = (a + b) / 2
        if STATION[0] < mid < STATION[1]:
            continue
        w = kind(mid)
        g = k.of(zone(mid)).ghost()
        pa, pb = profile(a, w), profile(b, w)
        mats = skins[w] + skins[w][::-1]
        along = np.cumsum([0] + [math.dist(p, q) for p, q in zip(pa, pa[1:])])
        for j in range(len(pa) - 1):
            side = 1 if j < 6 else -1
            if j in (1, 10) and holes.get(round(a)) == side:
                continue
            c = [tuple(r.at(s, l) + (0, 0, z)) for s, (l, z) in ((a, pa[j]), (b, pb[j]), (b, pb[j + 1]), (a, pa[j + 1]))]
            uv = [(a, along[j]), (b, along[j]), (b, along[j + 1]), (a, along[j + 1])]
            p = np.array(c)
            inside = np.array(r.at(mid) + (0, 0, 9))
            order = [0, 1, 2, 3] if np.cross(p[1] - p[0], p[3] - p[0]) @ (inside - p[0]) > 0 else [3, 2, 1, 0]
            tris = [order] if w != "rock" else [order[:3], [order[0], order[2], order[3]]]
            g.mesh(mats[j], c, [tuple(t) for t in tris], [[uv[q] for q in t] for t in tris])
        f = frame(k, mid)
        h = (b - a) / 2 + 0.1
        for side in (-1, 1):
            if holes.get(round(a)) != side:
                f.collide(min(side * 21, side * 23), -h, -2, max(side * 21, side * 23), h, 19)
            f.collide(min(side * 14, side * 21), -h, 21.5, max(side * 14, side * 21), h, 23)
        f.collide(-14, -h, 23.6, 14, h, 25)
        f.collide(-22, -h, -3, 22, h, BED)
        for side in (-1, 1):
            f.collide(min(side * WALK[0], side * 21), -h, -2, max(side * WALK[0], side * 21), h, WALK[2])
    for _, (s, w) in enumerate(TYPES[1:]):  # Where one kind ends and the other begins there is a thick ring.
        ring(k, s, 3.0, "pier_dark", 1.4)
    for s in np.arange(960, 5600, 96):
        if not (STATION[0] - 10 < s < STATION[1] + 10):
            ring(k, s, 1.2, "lining_wet", 0.7, "vault")
    for s in np.arange(5664, 6170, 24):  # Arches of steel where nobody covered the rock
        ring(k, s, 0.8, "girder_rust", 0.9, "vault")


def ring(k, s, wide, mat, thick, way="vault"):
    r = line()
    inner = [(x * (1 - thick / 24), z if z < 14 else z - thick) for x, z in profile(s, way)]
    outer = [(x * 1.18, z if z < 0 else z * 1.12 + 0.6) for x, z in inner]
    g = k.of(zone(s)).ghost()
    for j in range(len(inner) - 1):
        q = []
        for t in (s - wide / 2, s + wide / 2):
            q += [tuple(r.at(t, l) + (0, 0, z)) for l, z in (inner[j], inner[j + 1], outer[j + 1], outer[j])]
        p = np.array(q)
        faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1)]
        if np.cross(p[1] - p[0], p[3] - p[0]) @ (np.array(r.at(s + wide)) - np.array(r.at(s))) > 0:
            faces = [f[::-1] for f in faces]
        g.mesh(mat, q, faces)


def track(k):
    """Its bed, sleepers and rails, and the walkway of each side."""
    r = line()
    n = int(r.long // STEP)
    ss = np.append(np.arange(n) * STEP, r.long)
    if ss[-1] - ss[-2] < 3:
        ss = np.delete(ss, -2)
    rng = np.random.default_rng(4)
    strip = [(-15.9, -0.95), (-14.6, BED), (-4.6, BED), (-1.4, -1.25), (1.4, -1.25), (4.6, BED), (14.6, BED), (15.9, -0.95)]
    for i in range(0, len(ss) - 1):
        a, b = ss[i], ss[i + 1]
        mid = (a + b) / 2
        g = k.of(zone(mid)).ghost()
        for (l0, z0), (l1, z1) in zip(strip, strip[1:]):
            c = [tuple(r.at(s, l) + (0, 0, z)) for s, l, z in ((a, l0, z0), (a, l1, z1), (b, l1, z1), (b, l0, z0))]
            g.mesh("lining_wet" if z0 == z1 == -1.25 else "ballast", c, [(0, 1, 2, 3)], [[(a, l0), (a, l1), (b, l1), (b, l0)]])
        broken = any(abs(mid - s) < 26 for s, _ in FALLS)
        for t in (-1, 1):
            for x in (-2.6, 2.6):
                p, q = (np.array(r.at(s, t * TRACK + x)) for s in (a, b))
                g.beam("rail_steel", p + (0, 0, -0.3), q + (0, 0, -0.3), 0.32, 0.6)
            for y in (-3, 3):
                if rng.random() < 0.06:
                    continue
                f = frame(k, mid + y, t * TRACK).ghost()
                f.box("sleeper", -4.4, -0.75, BED - 0.4, 4.4, 0.75, BED + 0.1 + rng.uniform(0, 0.05))
        if STATION[0] < mid < STATION[1]:
            continue
        for t in (-1, 1):
            w0, w1, h = WALK
            c = [tuple(r.at(s, t * l) + (0, 0, z)) for s in (a, b) for l, z in ((w0, -1.2), (w0, h), (21.0 + 3 * (kind(mid) == "rock"), h))]
            uv = [(a, 0), (a, 4.5), (a, 9.6), (b, 0), (b, 4.5), (b, 9.6)]
            faces = [(0, 3, 4, 1), (1, 4, 5, 2)]
            p = np.array(c)
            if np.cross(p[4] - p[1], p[2] - p[1])[2] * 1 < 0:
                faces = [q[::-1] for q in faces]
            up = np.cross(*(np.array(c)[list(faces[1])][[1, 2]] - np.array(c)[faces[1][0]]))
            if up[2] < 0:
                faces = [q[::-1] for q in faces]
            g.mesh("walkway", c, faces, [[uv[q] for q in f] for f in faces])
            if i % 20 == 10:  # Steps down to the track
                f = frame(k, mid, 0)
                for q in range(3):
                    x0, x1 = sorted((t * (w0 - 0.0), t * (w0 - 1.3 * (3 - q))))
                    f.box("walkway", x0, -2.4, BED, x1, 2.4, BED + (q + 1) * 0.95)


def fittings(k):
    """Cables, pipes, lamps, niches, numbers, and what who passed by wrote on the walls."""
    r = line()
    rng = np.random.default_rng(12)
    gone = lambda s, m=8: STATION[0] - m < s < STATION[1] + m
    exits = [s for s, _ in doors()]
    for s in np.arange(12, r.long - 24, 24.0):
        if gone(s, 24) or gone(s + 24, 0):
            continue
        g = k.of(zone(s)).ghost()
        rock = kind(s) == "rock"
        near = any(abs(s + 12 - e) < 20 for e in exits)
        for i, z in enumerate((9.4, 10.1, 10.8)):
            sag = rng.uniform(0.2, 1.0) if rng.random() > 0.08 else 4.5
            if near and sag > 2:
                sag = 0.4
            p, q = (np.array(r.at(t, -20.6)) + (0, 0, z + 4 * near) for t in (s, s + 24))
            m = (p + q) / 2 - (0, 0, sag if not near else 0.1)
            g.beam("cable", p, m, 0.28)
            g.beam("cable", m, q, 0.28)
        if not rock and not near:
            for z, w, mat in ((15.2, 0.95, "guard_old"), (13.4, 0.5, "steel_red")):
                g.rod(mat, tuple(r.at(s, 20.3 if z < 14 else 19.4) + (0, 0, z)), tuple(r.at(s + 24, 20.3 if z < 14 else 19.4) + (0, 0, z)), w / 2, sides=8, caps=False)
        f = frame(k, s).ghost()
        f.box("guard_old", -21, -0.2, 9, -20.4, 0.2, 11.4)
        f.box("guard_old", 19.2, -0.2, 12.9, 21, 0.2, 13.1)
    lit = 0
    for i, s in enumerate(np.arange(36, r.long - 20, 48.0)):
        if gone(s):
            continue
        for t in (-1, 1):
            if (i + (t > 0)) % 2:
                continue
            f = frame(k, s).ghost()
            on = rng.random() < 0.13
            z = 16.2 if t < 0 else 17.4
            x0, x1 = sorted((t * 20.6, t * 19.2))
            f.box("steel_dark", x0, -1.7, z, x1, 1.7, z + 0.9, 0.1)
            f.box("glow_emergency" if on else "radome_old", min(t * 19.6, t * 19.15), -1.5, z + 0.12, max(t * 19.6, t * 19.15), 1.5, z + 0.75)
            if on:
                lit += 1
                f.light(t * 17, 0, z - 1, (0.6, 1, 0.75), 0.8, 44)
    for i, s in enumerate(np.arange(130, r.long - 60, 240.0)):  # Niches where the workers waited for a train to pass.
        if gone(s, 20) or kind(s) == "rock" or any(abs(s - e) < 24 for e in exits):
            continue
        t = 1 if i % 2 else -1
        x0, x1 = sorted((t * 21.05, t * 20.75))
        f = frame(k, s)
        f.ghost().box("steel_grey", x0, -2.6, 3.3, x1, 2.6, 11.0)
        f.ghost().box("steel_dark", min(t * 20.7, t * 20.9), -2.2, 3.4, max(t * 20.7, t * 20.9), 2.2, 10.6)
        f.to(t * 20.7, 0, 0, 90 if t < 0 else -90).ghost().text("sign_yellow", str(i + 1), 0, 0, 7.6, 1.6)
    for i, s in enumerate(np.arange(420, r.long - 200, 480.0)):  # How much is left to each end
        if gone(s, 30) or any(abs(s - e) < 24 for e in exits):
            continue
        f = frame(k, s, 20.7).to(0, 0, 0, -90)
        f.ghost().box("sign_road", -4.2, -0.1, 7.2, 4.2, 0.2, 11.2)
        f.ghost().text("sign_ink", f"VEGAS {round((r.long - s) / 100) * 100}", 0, -0.12, 9.6, 1.05)
        f.ghost().text("sign_ink", f"CITY {round(s / 100) * 100}", 0, -0.12, 7.9, 1.05)
    words = ["DO NOT RUN", "THEY HEAR YOU", "WALK LEFT", "NO LIGHT FROM HERE", "KEEP QUIET", "4 WENT IN  1 CAME OUT", "WATER AHEAD", "SLEEP IN THE TRAIN", "VEGAS IS NOT SAFE", "TURN BACK", "WE WAITED 9 DAYS", "MA  I WENT EAST"]
    where = [300, 840, 1290, 1690, 2480, 2890, 3420, 4060, 4480, 5000, 6340, 6830, 7300]
    for i, s in enumerate(where):
        w = words[i % len(words)]
        t = -1 if i % 2 else 1
        if any(abs(s - e) < 20 for e in exits):
            continue
        f = frame(k, s, t * 20.92).to(0, 0, 0, 90 if t < 0 else -90)
        f.ghost().text(("sign_red", "sign_ink", "sign_yellow")[i % 3], w, 0, 0, 4.6 + (i % 3) * 0.5, 1.9 - (len(w) > 14) * 0.4, font="IMPACT", deep=0.05)
    for s in np.arange(40, 890, 48):  # Pillars between both tracks where it is a box
        pillar(k, s, rng)
    for s in np.arange(6210, r.long - 30, 48):
        if abs(s - FALLS[1][0]) > 30:
            pillar(k, s, rng)
    return lit


def pillar(k, s, rng):
    f = frame(k, s)
    f.box("lining", -1.2, -1.8, -1.3, 1.2, 1.8, 22.4, 0.2)
    if rng.random() < 0.3:
        for x in (-0.6, 0.2, 0.8):
            f.ghost().rod("rebar", (x, -1.86, rng.uniform(3, 6)), (x, -1.86, rng.uniform(9, 13)), 0.09, sides=5)


# ------------------------------------------------------------------------------- What happened in it


def train(k, s, side, names, way=1, gap=1.6, burnt=False):
    """In a row from s on. way 1: it was going to Las Vegas, and its head is the last."""
    s += trains.HALF
    for n in names:
        f = frame(k, s, side * TRACK)
        f.put(n, 0, 0, 0, 180 if way > 0 else 0)
        s += trains.HALF * 2 + gap
    return s


def clutter(k, s0, s1, rng, n, lat=(-14, 14), names=("Suitcase0", "Suitcase1", "SuitcaseOpen", "Backpack0", "Duffel", "Backpack1", "Jerrycan", "Cans")):
    for _ in range(n):
        s, l = rng.uniform(s0, s1), rng.uniform(*lat)
        frame(k, s, l).put(rng.choice(names), 0, 0, BED if abs(l) < 15 else WALK[2], rng.uniform(0, 360))


def fall(k, s, side, rng):
    """The roof came down at a side: earth and slabs up to the hole. By the other one there is a way."""
    f = frame(k, s)
    lat = side * 13

    def high(x, y):
        u = (x * side + 3) / 17.0  # 0 near the middle, 1 at the wall
        v = 1 - (y / 34.0) ** 2
        return max(0.0, min(1.0, u) ** 0.8 * max(0, v) ** 0.7 * 27)

    x0, x1 = sorted((side * -3, side * 22))
    shapes.heap(f, "crater_earth", (x0, -36, x1, 36), high, 3.4, int(s), 0.8, BED)
    for y in np.arange(-26, 27, 6.5):  # Whoever climbs it stands on it
        for x in np.arange(2, 21, 4.75):
            h = high(side * x, y) - 0.8
            if h > 0.8:
                f.collide(min(side * (x - 2.4), side * (x + 2.4)), y - 3.3, -1, max(side * (x - 2.4), side * (x + 2.4)), y + 3.3, h + BED)
    for _ in range(20):
        x, y = side * rng.uniform(-2, 19), rng.uniform(-34, 34)
        if high(x, y) > 17:
            continue
        shapes.chunk(f.ghost(), rng, "rubble" if rng.random() < 0.7 else "rock", x, y, BED + high(x, y) - 0.6, rng.uniform(1.4, 5), flatness=0.8)
    for y in (-15, 4, 17):
        x = side * rng.uniform(5, 11)
        shapes.slab_piece(f, rng, "lining", x, y, BED + high(x, y) - 0.5, rng.uniform(7, 11), rng.uniform(6, 9), 1.3, rng.uniform(18, 34), bars=6)
    for _ in range(26):  # Where the earth comes out of the roof: broken edges, and bars that hang.
        t = rng.uniform(0, 2 * math.pi)
        x, y = side * (13 + math.cos(t) * 8.5), math.sin(t) * 21
        top = np.interp(abs(x), [0, 7.5, 14, 18.8, 21], [24, 23.7, 21.8, 18.3, 13]) if kind(s) != "box" else np.interp(abs(x), [0, 17.5, 21], [22.3, 22.3, 19])
        shapes.chunk(f.ghost(), rng, "lining_wet", x, y, top - 1.1, rng.uniform(2, 4.5), flatness=0.6)
        shapes.bar(f.ghost(), rng, np.array([x, y, top + 0.2]), np.array([x, y, top - 0.5]), (0, 0, -1), (1.5, 5.0), 0.11)


def flood(k, rng):
    """The water has one level: it covers the rails and part of the way it goes down and up."""
    r = line()
    a, b, deep = FLOOD
    top = float(r.at((a + b) / 2)[2]) + 2.6
    s0 = next(s for s in np.arange(a - 160, b, 2) if r.at(s)[2] - 1.25 < top)
    s1 = next(s for s in np.arange(b + 160, a, -2) if r.at(s)[2] - 1.25 < top)
    ss = np.linspace(s0, s1, int((s1 - s0) / 12) + 1)
    for p, q in zip(ss, ss[1:]):
        c = [tuple(r.at(s, l)[:2]) + (top,) for s, l in ((p, -15.95), (p, 15.95), (q, 15.95), (q, -15.95))]
        k.of(zone((p + q) / 2)).ghost().mesh("water_deep", c, [(0, 1, 2, 3)], [[(p, 0), (p, 32), (q, 32), (q, 0)]])
        f = frame(k, (p + q) / 2)
        f.mark("Water", 0, 0, 0, half=(16, (q - p) / 2), level=round(top, 2))
    names = ["Pallet", "Barrel", "Suitcase0", "Suitcase1", "WoodenCrate"]
    for i in range(16):  # What floats
        s, l = rng.uniform(s0 + 40, s1 - 40), rng.uniform(-14, 14)
        x, y, _ = r.at(s, l)
        k.of(zone(s)).to(x, y, top - 0.35).put(names[i % 5] if names[i % 5] in k.store.props else "Pallet", 0, 0, 0, rng.uniform(0, 360))
    frame(k, 1700, -18.5).put("Generator", 0, 0, WALK[2], 90)
    g = k.of(zone(1740)).ghost()
    pts = [tuple(r.at(s, l) + (0, 0, z)) for s, l, z in ((1702, -17, 4.2), (1712, -14.5, 1), (1760, -13, 0), (1800, -13.5, -0.4))]
    for p, q in zip(pts, pts[1:]):
        g.rod("cable", p, q, 0.42, sides=8)


def barricade(k, s, rng):
    """The militia closed the tunnel here, and it did not hold: at the left it is open."""
    f = frame(k, s)
    for x in (4, 9.5, 15):
        f.put("Sandbags", x, 0, BED, 0)
        f.put("Sandbags", x, 0, BED + 2.6, 0) if x > 5 else None
    f.put("RoadBlock", -5, 2, BED, 14)
    f.put("Barrier", -12.5, -5, BED, 62)
    f.put("GunNest_0", 9, 12, BED, 180) if "GunNest_0" in k.store.props else None
    for x, y in ((12, 24), (6, 30), (14, 34)):
        f.put(rng.choice(["MilitaryCrate", "AmmoBox", "WoodenCrate", "CratePile"]), x, y, BED, rng.uniform(0, 90))
    f.put("FloodMast", 3.5, 20, BED, 180)
    f.put("Generator", 11, 40, BED, 90)
    f.put("WireCoil", -9, 8, BED, 20)
    g = f.to(0, -1, 13.5)
    g.ghost().box("sign_yellow", -8, 0, 0, 8, 0.3, 5)
    for x in (-6.5, 6.5):
        g.ghost().rod("wire", (x, 0.15, 5), (x, 0.15, 9.6), 0.09, sides=4)
    g.ghost().text("sign_black", "LINE CLOSED", 0, 0, 2.7, 1.7)
    g.ghost().text("sign_black", "MILITIA ORDER 7", 0, 0, 0.9, 1.1)
    for i in range(24):
        shapes.chunk(f.ghost(), rng, "rubble", rng.uniform(-15, 15), rng.uniform(-30, 10), BED, rng.uniform(0.5, 1.6))


def stairs_up(f, z0, z1, x0, x1, y0, run=1.35, mat="slab"):
    """Steps along +y from z0 to z1. Gives where they end."""
    n = max(1, round((z1 - z0) / 0.95))
    rise = (z1 - z0) / n
    for i in range(n):
        f.ghost().box(mat, x0, y0 + i * run, z0 + i * rise - 0.7, x1, y0 + (i + 1) * run + 0.25, z0 + (i + 1) * rise)
    long = n * run
    m = math.atan2(z1 - z0, long)
    c, s = math.cos(m), math.sin(m)
    t = np.eye(4)
    t[1:3, 1:3] = [[c, -s], [s, c]]
    f.to(0, y0, z0 + rise * 0.5).tilt(t).collide(x0, 0, -1, x1, math.hypot(long, z1 - z0), 0)
    return y0 + long


def way_out(k, s, side, rng, i):
    """A door, a shaft with its stairs and a hut above."""
    r = line()
    f = frame(k, s, 0, 0, level=True).to(0, 0, 0, 0 if side > 0 else 180)  # x goes away from the tunnel.
    z = WALK[2]
    # The wall with the door, and the passage
    f.box("lining", 21, -6.1, -2, 23, -2.4, 13.2)
    f.box("lining", 21, 2.4, -2, 23, 6.1, 13.2)
    f.box("lining", 21, -2.4, z + 7.8, 23, 2.4, 13.2)
    f.box("lining", 21, -2.4, -2, 23, 2.4, z)
    f.ghost().box("steel_yellow", 20.8, -2.8, z, 21, -2.4, z + 8.2)
    f.ghost().box("steel_yellow", 20.8, 2.4, z, 21, 2.8, z + 8.2)
    f.ghost().box("steel_yellow", 20.8, -2.8, z + 7.8, 21, 2.8, z + 8.2)
    sign = f.to(20.8, 0, z + 9.2, -90)
    sign.ghost().box("glow_emergency", -2.6, -0.2, 0, 2.6, 0.1, 1.6)
    sign.ghost().text("sign_black", "WAY OUT", 0, -0.2, 0.4, 1.0)
    f.light(18, 0, z + 9, (0.6, 1, 0.75), 0.9, 40)
    f.to(23, 2.3, z, 70).box("steel_grey", 0, -0.15, 0, 4.5, 0.15, 7.6)
    f.box("slab", 23, -3, z - 1, 34, 3, z)
    f.box("lining", 23, -4, z - 1, 34, -3, z + 9)
    f.box("lining", 23, 3, z - 1, 34, 4, z + 9)
    f.box("lining", 23, -4, z + 8.4, 34, 4, z + 9.4)
    # The shaft: 34..54 away from the middle and 11 to each side
    x, y = (f.m[:3, :3] @ np.array([44.0, 0, 0]) + f.m[:3, 3])[:2]
    ring_ = np.linspace(0, 2 * math.pi, 8, endpoint=False)
    top = max(util.heights(x + np.cos(ring_) * 13, y + np.sin(ring_) * 13)[0]) + 0.35 - f.m[2, 3]
    if i == 0:  # The square is paved, a little over the ground.
        top = CITY_SQUARE - f.m[2, 3]
    X0, X1, Y = 34.0, 54.0, 11.0
    wall = "lining"
    roof = top + 11
    f.wall(wall, (X0, -Y), (X0, Y), z - 1, top, 1.2, [(Y - 2.4, Y + 2.4, z, z + 7.8)])
    f.wall(wall, (X1, -Y), (X1, Y), z - 1, top, 1.2)
    f.wall(wall, (X0, -Y), (X1, -Y), z - 1, top, 1.2)
    f.wall(wall, (X0, Y), (X1, Y), z - 1, top, 1.2)
    f.box("slab", X0, -Y, z - 1.2, X1, Y, z)
    # Flights along y: up at the far half, back at the near one, with landings at both ends
    turns = math.ceil((top - z) / 2 / 7.2) * 2
    rise = (top - z) / turns
    mid = (X0 + X1) / 2
    level = z
    n = max(1, round(rise / 0.95))
    long = n * 1.2
    for q in range(turns):
        e = 1 if q % 2 == 0 else -1
        g = f.to(mid, 0, 0, 0 if e > 0 else 180)  # Its flight is at its right.
        stairs_up(g, level, level + rise, 0.4, X1 - mid - 0.6, -long / 2, 1.2)
        level += rise
        if q < turns - 1:
            g.box("slab", -(X1 - mid) + 0.6, long / 2, level - 0.8, X1 - mid - 0.6, Y - 0.6, level)
        g.ghost().beam("guard_old", (0.2, -long / 2, level - rise + 3.2), (0.2, long / 2, level + 3.2), 0.22)
        for t in (0, 0.5, 1):
            g.ghost().beam("guard_old", (0.2, -long / 2 + long * t, level - rise + rise * t - 0.4), (0.2, -long / 2 + long * t, level - rise + rise * t + 3.2), 0.18)
        if q % 2 == 0:
            on = q % 4 == 0
            g.ghost().box("glow_emergency" if on else "radome_old", -1, Y - 0.9, level + 6.2, 1, Y - 0.6, level + 6.8)
            if on:
                g.light(0, Y - 3, level + 6, (0.6, 1, 0.75), 0.7, 26)
    # turns is even: the last one ends at -y. Up there, a landing and the hut
    f.box("slab", X0, -Y, top - 0.8, X1, -long / 2, top)
    hut = f.to(0, 0, top)
    low = -4.5
    wall = "jersey_old"
    hut.wall(wall, (X0 - 0.6, -Y - 0.6), (X1 + 0.6, -Y - 0.6), low, 11, 1.2, [(11 - 3, 11 + 3, 0, 8.2)])
    hut.wall(wall, (X0 - 0.6, Y + 0.6), (X1 + 0.6, Y + 0.6), low, 11, 1.2, [(5, 15, 5, 8.4)])
    hut.wall(wall, (X0 - 0.6, -Y), (X0 - 0.6, Y), low, 11, 1.2)
    hut.wall(wall, (X1 + 0.6, -Y), (X1 + 0.6, Y), low, 11, 1.2, [(6, 16, 5, 8.4)])
    hut.box("slab", X0 - 2.4, -Y - 2.4, 11, X1 + 2.4, Y + 2.4, 12.2, 0.2)
    hut.box("slab", mid - 5, -Y - 8, low, mid + 5, -Y - 1.2, 0)
    if low < -1:
        for q in range(5):
            hut.box("slab", mid - 5, -Y - 8 - 1.4 * (q + 1), low, mid + 5, -Y - 8 - 1.4 * q, -0.9 * (q + 1))
    hut.to(mid - 3, -Y - 1.4, 0, -118).box("steel_yellow", 0, -0.15, 0, 5.8, 0.15, 8)
    g = hut.to(mid, -Y - 1.2, 8.7)
    g.ghost().box("sign_blue", -5.4, -0.25, 0, 5.4, 0, 1.9)
    g.ghost().text("sign_ink", f"METRO  EXIT {i + 1}", 0, -0.25, 0.55, 1.1)
    for _ in range(10):
        shapes.chunk(f.ghost(), rng, "rubble", rng.uniform(X0 + 2, X1 - 2), rng.uniform(-9, 9), z, rng.uniform(0.4, 1.3))
    f.mark("MetroExit", 44, -Y - 6, top, 0, number=i + 1)
    import sides

    sides.BUSY.append((x, y, 26))


# ------------------------------------------------------------------------------- The closed station


def station(k, rng):
    a, b = STATION
    r = line()
    mid = (a + b) / 2
    H = (b - a) / 2
    f = frame(k, mid, 0, 0, level=True)
    f = f.of("Estacion")
    p0 = f.m[:3, :3].T @ (np.array(r.at(a)) - f.m[:3, 3])
    print("station: its line leaves the middle by", np.round(p0, 2))
    W, T, Z = 50.0, 31.0, WALK[2]  # Half its width, its height, level of the platforms.
    E = 15.7  # Edge of the platforms
    for s in (-1, 1):
        q = lambda u, v: tuple(sorted((s * u, s * v)))
        x0, x1 = q(E + 0.6, W)
        f.box("slab", x0, -H, Z - 1.2, x1, H, Z - 0.02, solid=False)
        g = f.ghost()
        g.box("tile_floor", x0, -H, Z - 0.02, x1, H, Z)
        x0, x1 = q(E, E + 2.6)
        g.box("sign_yellow", x0, -H, Z - 0.6, x1, H, Z + 0.03)
        x0, x1 = q(E + 0.6, E + 1.4)
        g.box("lining_wet", x0, -H, -1.4, x1, H, Z - 0.6)
        x0, x1 = q(E, W)
        f.collide(x0, -H, -1.4, x1, H, Z)
        # Back wall: tiles to 12, plaster above. At the right side there is the way out.
        holes = [(H - 9, H + 9, Z, Z + 11)] if s > 0 else [(40, 48, Z, Z + 8.5)]
        w0, w1 = (s * W, -H), (s * W, H)
        f.wall("tunnel_tile", w0, w1, Z - 1.4, Z + 12, 1.4, holes)
        f.wall("lining", w0, w1, Z + 12, T, 1.4)
        x0, x1 = q(W - 0.9, W - 0.7)
        for a0, b0 in ((-H, -9), (9, H)):
            g.box("canopy_teal", x0, a0, Z + 7.6, x1, b0, Z + 9.6)
        for y in (-104, -62, -24, 24, 62, 104):  # Its name
            n = f.to(s * (W - 0.9), y, Z + 4.6, -90 if s > 0 else 90).ghost()
            n.box("sign_black", -10, -0.2, 0, 10, 0.1, 2.8)
            n.text("sign_ink", NAME, 0, -0.2, 0.7, 1.7)
        for y in np.arange(-H + 18, H - 10, 29.25):  # Columns
            f.box("tunnel_tile", s * 24 - 1.5, y - 1.5, Z, s * 24 + 1.5, y + 1.5, T - 2.4, 0.25)
            g.box("canopy_teal", s * 24 - 1.62, y - 1.62, Z + 7.6, s * 24 + 1.62, y + 1.62, Z + 9.6)
            g.box("lining", s * 24 - 2.6, y - 2.6, T - 4.6, s * 24 + 2.6, y + 2.6, T - 2.4)
        f.box("lining", *[v for v in (min(s * 22.6, s * 25.4),)], -H, T - 2.4, max(s * 22.6, s * 25.4), H, T, solid=False)
        # The end walls beside the mouths of the tunnel
        for e in (-1, 1):
            y = e * H
            x0, x1 = q(20.6, W)
            f.box("lining", x0, y - 0.7, -2, x1, y + 0.7, T)
        for y in (-120, 14, 40, 124) if s > 0 else (-84, -20, 10, 120):
            f.put("Bench", s * 44.5, y, Z, 90 if s > 0 else -90)
        for y in np.arange(-H + 33, H - 10, 58.5):
            on = rng.random() < 0.4
            g.box("steel_dark", s * 34 - 0.7, y - 5, T - 0.7, s * 34 + 0.7, y + 5, T)
            g.box("glow_emergency" if on else "radome_old", s * 34 - 0.5, y - 4.7, T - 0.85, s * 34 + 0.5, y + 4.7, T - 0.7)
            if on:
                f.light(s * 34, y, T - 4, (0.65, 1, 0.8), 1.0, 60)
    for e in (-1, 1):  # Over both mouths
        f.box("lining", -20.6, e * H - 0.7, 22.4, 20.6, e * H + 0.7, T)
        for q in (-1, 1):  # The corners that the round vault leaves open
            for tri in (((21, 12), (18.6, 18.2), (21, 22.6)), ((18.6, 18.2), (13.6, 21.7), (21, 22.6)), ((13.6, 21.7), (12, 22.6), (21, 22.6))):
                f.ghost().prism("lining", [(q * x, z) for x, z in tri][:: q], "y", e * H - 0.6, e * H + 0.6)
    f.box("lining", -W - 0.7, -H - 0.7, T, W + 0.7, H + 0.7, T + 2)
    # A camp of those who came down here
    for i, (x, y, w) in enumerate(((36, -100, 12), (39, -76, -8), (35, -50, 20), (-38, 96, 8), (-36, 70, -14))):
        f.put("TentSmall" if i % 2 == 0 else "TentSleep" if "TentSleep" in k.store.props and i == 3 else "TentSmall", x, y, Z, 90 + w)
    for x, y in ((30, -88), (-30, 84), (31, 58)):
        f.rod("burnt_dark", (x, y, Z), (x, y, Z + 3.2), 1.25, sides=12)
        f.collide(x - 1.1, y - 1.1, Z, x + 1.1, y + 1.1, Z + 3.2)
        f.ghost().ball("crater_burnt", x, y, Z + 3.1, 1.1, 10, 4, 0, 90, 0.4)
    f.ghost().ball("glow_fire", 30, -88, Z + 3.2, 0.9, 8, 4, 0, 90, 0.5)
    f.light(30, -88, Z + 6, (1, 0.55, 0.25), 1.6, 46)
    for x, y, n, w in ((42, -28, "CotField", 0), (42, -20, "CotField", 0), (-43, 40, "CotField", 90), (-43, 30, "CotField", 90), (33, -30, "FieldTable", 10), (-33, 56, "FieldTable", 80), (44, 64, "VendingMachine", -90), (44, 58, "VendingMachine", -90), (-46, -60, "VendingMachine", 90), (-30, -40, "Suitcase0", 20), (-34, -44, "SuitcaseOpen", 50), (28, 100, "Duffel", 0), (33, 108, "Backpack0", 0), (-29, -96, "Stretcher", 90), (-38, -100, "MedkitShelf", 90), (36, 96, "WoodenCrate", 12), (39, 101, "WoodenCrate", 40), (-42, 112, "CratePile", 0), (30, -112, "Jerrycan", 0), (28, 74, "Wheelchair", 130)):
        if n in k.store.props:
            f.put(n, x, y, Z, w)
        else:
            print("no prop", n)
    for i, (y, w) in enumerate(((-34, "NO ROOM LEFT"), (12.5, "THE STAIRS ARE OPEN"), (70, "DAY 31  STILL HERE"))):
        f.to(-W + 0.75, y, Z + 1.6, 90).ghost().text(("sign_red", "sign_yellow", "sign_red")[i], w, 0, 0, 0, 1.7, font="IMPACT", deep=0.05)
    # Behind the left wall, the room of the staff: it is where the door is
    g = f.to(-W - 0.7, -H + 44, Z)
    g.box("slab", -22, -12, -1, 0, 12, 0)
    g.wall("plaster_green", (-22, -12), (-22, 12), 0, 11, 0.8)
    g.wall("plaster_green", (-22, -12), (0, -12), 0, 11, 0.8)
    g.wall("plaster_green", (-22, 12), (0, 12), 0, 11, 0.8)
    g.box("ceiling_old", -22, -12, 11, 0, 12, 11.6)
    for x, y, n, w in ((-19, 6, "OfficeDesk", 90), (-19, -5, "FilingCabinet", 90), (-19, -8, "FilingCabinet", 90), (-8, -10, "LockerBankOpen0", 180), (-10, 9.6, "Sofa", 0), (-4, -9, "WallMedkit", 180)):
        if n in k.store.props:
            g.put(n, x, y, 0, w)
    g.ghost().box("glow_emergency", -11, -0.3, 10.75, -8, 0.3, 11)
    g.light(-10, 0, 9, (0.65, 1, 0.8), 0.8, 26)
    g.mark("Loot", -14, 2, 0, 0, kind="staff")
    way_up(k, f, W, Z, rng)


def way_up(k, f, W, Z, rng):
    """From the platform of the right to the hall of the tickets, and from there to the street."""
    x0 = W + 0.7
    z1 = Z + 23
    g = f.to(x0, 0, 0, -90)  # Its y goes away from the tunnel, its x along it.
    h = 9.0
    stair_end = stairs_up(g, Z, z1, -h, h, 8, 1.4)
    g.box("slab", -h, 0, Z - 1, h, 8, Z)
    tilt_top = lambda y: Z + (y - 8) / (stair_end - 8) * (z1 - Z)
    for s in (-1, 1):  # Its walls and its sloping roof
        pts = [(0, Z - 1), (8, Z - 1), (stair_end, z1 - 1), (stair_end, z1 + 12), (8, Z + 12), (0, Z + 12)]
        g.ghost().prism("tunnel_tile", pts, "x", *sorted((s * h, s * (h + 1.2))))
        for i in range(5):
            y0, y1 = 0 + stair_end * i / 5, stair_end * (i + 1) / 5
            g.collide(min(s * h, s * (h + 1.2)), y0, Z - 1, max(s * h, s * (h + 1.2)), y1, max(Z, tilt_top(y1)) + 12)
        g.ghost().beam("alloy", (s * (h - 0.6), 8, Z + 3.2), (s * (h - 0.6), stair_end, z1 + 3.2), 0.3)
    g.ghost().prism("lining", [(0, Z + 11.6), (8, Z + 11.6), (stair_end, z1 + 11.6), (stair_end, z1 + 13), (8, Z + 13), (0, Z + 13)], "x", -h - 1.2, h + 1.2)
    g.ghost().beam("alloy", (0, 8, Z + 3.2), (0, stair_end, z1 + 3.2), 0.3)
    # Hall
    y0, y1, w = stair_end, stair_end + 52, 34.0
    g.box("slab", -w, y0, z1 - 1.2, w, y1, z1 - 0.02)
    g.ghost().box("tile_floor", -w, y0, z1 - 0.02, w, y1, z1)
    g.wall("tunnel_tile", (-w, y0), (w, y0), z1 - 1, z1 + 14, 1.2, [(w - h, w + h, z1, z1 + 12)])
    g.wall("tunnel_tile", (-w, y1), (w, y1), z1 - 1, z1 + 14, 1.2, [(w - 8, w + 8, z1, z1 + 11)])
    g.wall("tunnel_tile", (-w, y0), (-w, y1), z1 - 1, z1 + 14, 1.2)
    g.wall("tunnel_tile", (w, y0), (w, y1), z1 - 1, z1 + 14, 1.2)
    g.box("ceiling_old", -w - 0.6, y0 - 0.6, z1 + 14, w + 0.6, y1 + 0.6, z1 + 15.2)
    for x in (-20, 20):
        for y in (y0 + 14, y0 + 38):
            g.box("tunnel_tile", x - 1.4, y - 1.4, z1, x + 1.4, y + 1.4, z1 + 14, 0.2)
    m = y0 + 20
    for i, x in enumerate(np.arange(-30, 31, 6)):  # The gates for the tickets
        if abs(x) < 4 and i % 2:
            continue
        g.box("steel_grey", x - 0.6, m - 3, z1, x + 0.6, m + 3, z1 + 3.4, 0.15)
        if i not in (3, 5, 6):
            g.ghost().beam("alloy", (x + 0.6, m, z1 + 2.8), (x + 3.4, m, z1 + 2.8), 0.22)
    b = g.to(-w + 12, y0 + 40, z1)  # The booth
    b.box("canopy_teal", -8, -5, 0, 8, 5, 3.6)
    b.ghost().box("glass_dirty", -7.9, -4.9, 3.6, 7.9, 4.9, 8.6)
    b.box("canopy_teal", -8.4, -5.4, 8.6, 8.4, 5.4, 10)
    b.collide(-8, -5, 3.6, 8, 5, 8.6)
    b.ghost().text("sign_ink", "TICKETS", 0, -5.4, 8.9, 0.9)
    for x, y, n, a in ((26, y0 + 47, "VendingMachine", 0), (20, y0 + 47.5, "VendingMachine", 0), (28, y0 + 8, "Bench", 90), (-12, y0 + 9, "SuitcaseOpen", 40), (9, y0 + 30, "Wheelchair", 200), (-27, y0 + 7, "Tyres", 0)):
        if n in k.store.props:
            g.put(n, x, y, z1, a)
    for x, y, on in ((-12, y0 + 12, 0), (12, y0 + 12, 1), (-12, y0 + 40, 1), (12, y0 + 40, 0)):
        g.ghost().box("glow_emergency" if on else "radome_old", x - 3, y - 0.5, z1 + 13.8, x + 3, y + 0.5, z1 + 14)
        if on:
            g.light(x, y, z1 + 11, (0.65, 1, 0.8), 0.9, 46)
    # To the street
    q = g.m[:3, :3]
    at = lambda x, y: (q @ np.array([x, y, 0.0]) + g.m[:3, 3])[:2]
    far = y1 + 40
    x, y = at(0, far + 8)
    ang = np.linspace(0, 2 * math.pi, 10, endpoint=False)
    top = float(max(util.heights(x + np.cos(ang) * 12, y + np.sin(ang) * 12)[0])) + 0.4 - g.m[2, 3]
    n = max(1, round((top - z1) / 0.95))
    end = stairs_up(g, z1, top, -8, 8, y1 + 4, 1.4)
    print("street of the station: level", round(top + g.m[2, 3], 1), "at", np.round(at(0, end), 1), "steps", n)
    g.box("slab", -8, y1, z1 - 1, 8, y1 + 4, z1)
    line_ = lambda y: z1 + (y - y1 - 4) / (end - y1 - 4) * (top - z1)
    ground = lambda y: float(util.heights([at(0, y)[0]], [at(0, y)[1]])[0][0]) - g.m[2, 3]
    cover = next((y for y in np.arange(y1 + 4, end, 1.4) if line_(y) + 13 > ground(y) - 0.5), end)
    for s in (-1, 1):
        pts = [(y1, z1 - 1), (y1 + 4, z1 - 1), (end, top - 1.2), (end, top + 3.6), (cover, max(ground(cover), line_(cover)) + 3.6), (cover, line_(cover) + 11.6), (y1 + 4, z1 + 11.6), (y1, z1 + 11.6)]
        g.ghost().prism("tunnel_tile", pts, "x", *sorted((s * 8, s * 9.2)))
        for i in range(6):
            a, b2 = y1 + (end - y1) * i / 6, y1 + (end - y1) * (i + 1) / 6
            g.collide(min(s * 8, s * 9.2), a, z1 - 1, max(s * 8, s * 9.2), b2, max(line_(b2), z1) + (12 if b2 < cover else 3.6))
    g.ghost().prism("lining", [(y1, z1 + 11.4), (y1 + 4, z1 + 11.4), (cover, line_(cover) + 11.4), (cover, line_(cover) + 13), (y1 + 4, z1 + 13), (y1, z1 + 13)], "x", -9.2, 9.2)
    # What is seen in the street: a roof of glass and steel, half of it down, and its sign
    base = top
    g.box("jersey_old", -9.2, end, base - 5, 9.2, end + 12, base)
    for i, y in enumerate((end - 14, end - 4, end + 6)):
        for s in (-1, 1):
            if (i, s) != (0, 1):
                g.box("canopy_teal", s * 9.6 - 0.5, y - 0.5, base - 5, s * 9.6 + 0.5, y + 0.5, base + 12)
        if i:
            g.ghost().beam("canopy_teal", (-9.6, y, base + 12), (9.6, y, base + 12), 0.9)
    for s in (-1, 1):
        g.ghost().beam("canopy_teal", (s * 9.6, end - 4, base + 12), (s * 9.6, end + 6, base + 12), 0.9)
    g.ghost().beam("canopy_teal", (-9.6, end - 14, base + 12), (-9.6, end - 4, base + 12), 0.9)
    g.ghost().beam("canopy_teal", (9.6, end - 4, base + 12), (7.4, end - 14, base + 3.8), 0.9)
    g.ghost().box("glass_dirty", -9.2, end - 3.6, base + 12.1, 9.2, end + 5.6, base + 12.35)
    g.collide(-9.6, end - 4, base + 12, 9.6, end + 6, base + 12.6)
    n = g.to(0, end + 6.6, base + 12.6, 180)
    n.ghost().box("sign_blue", -8.5, 0, 0, 8.5, 0.5, 3.2)
    n.ghost().text("sign_ink", NAME, 0, 0, 0.85, 1.7)
    import sides

    for d in (0, 20, 40):
        sides.BUSY.append((*at(0, end - 10 + d - 20), 16))


def story(k):
    rng = np.random.default_rng(77)
    trains.props(k.store)
    train(k, 1000, 1, ["MetroCar0", "MetroCar1", "MetroCar0", "MetroHead"])
    clutter(k, 1000, 1290, rng, 14, (1, 21))
    # Two trains that met: the first burnt, and the head of the other is across.
    train(k, 3880, -1, ["MetroBurnt", "MetroBurnt", "MetroRust"], -1)
    s = 4094
    f = frame(k, s, -TRACK + 1.5)
    f.put("MetroHead", 0, 0, 0.4, 11)
    for i in range(26):
        x, y = rng.uniform(-14, 6), rng.uniform(-36, -26)
        shapes.chunk(frame(k, s), rng, "scrap" if i % 2 else "burnt_dark", x, y, BED, rng.uniform(0.6, 2.2), flatness=0.4)
    clutter(k, 3860, 4180, rng, 16, (3, 21))
    train(k, STATION[0] + 26, -1, ["MetroRust", "MetroRust", "MetroHead"], -1)
    f = frame(k, 4760, TRACK)
    f.put("MetroFlat", 0, 0, 0, 180)
    train(k, 6420, 1, ["MetroCar1", "MetroRust", "MetroCar0"])
    train(k, 7280, -1, ["MetroHead", "MetroCar1"], -1)
    clutter(k, 6420, 6620, rng, 10, (1, 21))
    clutter(k, 7200, 7440, rng, 12)
    clutter(k, 200, 900, rng, 16)
    flood(k, rng)
    for s, side in FALLS:
        fall(k, s, side, rng)
    barricade(k, 5420, rng)
    for i in range(46):  # Bare rock: what fell from it
        s = rng.uniform(5650, 6170)
        l = rng.uniform(-15, 15)
        shapes.chunk(frame(k, s), rng, "rock_deep", l, 0, BED, rng.uniform(0.6, 3.4) * (0.5 if abs(l) < 6 else 1), flatness=0.8)
    for s in (5710, 5860, 6040):  # Props of wood
        f = frame(k, s)
        for x in (-14.9, 14.9):
            f.box("pole_wood", x - 0.7, -0.7, -1, x + 0.7, 0.7, 17.4)
        f.ghost().box("pole_wood", -16.4, -0.8, 17.4, 16.4, 0.8, 19)
    for s in np.arange(260, line().long - 100, 170):  # Where the dead walk
        frame(k, s, float(rng.uniform(-12, 12))).mark("ZombieSpawn", 0, 0, 0, 0, group=int(rng.integers(2, 6)), place="metro")


def build(k):
    rng = np.random.default_rng(5)
    for i, (s, side) in enumerate(doors()):
        way_out(k, s, side, rng, i)
    shell(k)
    track(k)
    lit = fittings(k)
    station(k, rng)
    story(k)
    print("metro: exits", doors(), "lamps lit", lit)
