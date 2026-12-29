"""What there is in the mine: its timber and its arches of steel, rails, air, light, the veins, and what the miners left."""

import math

import numpy as np

import blocks
import gear
import kit
import lib
import mats
import mine
import ores
import parts
import plan
import stone
from field import Way
from probe import Probe

UP, DOWN = (0, 0, 1), (0, 0, -1)
L1, L2, L3 = plan.L1, plan.L2, plan.L3


class Taken:
    """Places where something is already, for nothing to be put over it."""

    def __init__(self):
        self.list = []
        self.ores = []  # Those of the walls, where no arch can stand.

    def add(self, x, y, z, r):
        self.list.append((x, y, z, r))

    def free(self, x, y, z, r):
        return all(abs(z - c) > 14 or math.hypot(x - a, y - b) > r + q for a, b, c, q in self.list)


# ------------------------------------------------------------------------------- What holds the roof


def section(rock, way, s, half):
    """The walls and the roof there: how far at each side, and how high."""
    p, t = way.at(s)
    left = np.array((-t[1], t[0], 0))
    sides = []
    for e in (1, -1):
        sides.append(min(rock.far(p + (0, 0, h), left * e, half + 7) for h in (1.5, 4.5, 7.5, 9.0)))
    roof = [rock.far(p + left * u + (0, 0, 6), UP, 24) + 6 for u in (-3.5, 0, 3.5)]
    return p, t, left, sides, roof


def timber(k, rock, way, s, half, rng, last=None):
    """Two posts and a cap, wedged against the rock. Gives where its cap is, for the boards that go to the next one."""
    p, t, left, (a, b), roof = section(rock, way, s, half)
    a, b = min(a - 0.55, half - 0.3), min(b - 0.55, half - 0.3)
    if a < 4.2 or b < 4.2 or max(a, b) > half + 5:
        return None
    high = min(min(roof) - 0.7, 11.2)
    if high < 8.4:
        return None
    lean = rng.uniform(-0.25, 0.25, 2)
    feet = [p + left * a - (0, 0, 0.8), p - left * b - (0, 0, 0.8)]
    tops = [p + left * (a - 0.35 + lean[0] * 0.5) + (0, 0, high - 0.5), p - left * (b - 0.35 + lean[1] * 0.5) + (0, 0, high - 0.5)]
    mat = ("timber", "timber_dark", "timber_old")[int(rng.integers(3))]
    g = k.ghost()
    for f, q in zip(feet, tops):
        g.beam(mat, f, q, 0.95, 0.95, solid=True)
    d = tops[0] - tops[1]
    d /= np.linalg.norm(d)
    ends = tops[1] - d * 0.9 + (0, 0, 0.4), tops[0] + d * 0.9 + (0, 0, 0.4)
    g.beam(mat, *ends, 0.95, 1.0)
    for q, e in zip(tops, (-1, 1)):  # Braces
        g.beam("timber_dark", q - (0, 0, 2.4), q + left * e * 2.2 - (0, 0, 0.1), 0.5, 0.45)
    for u in (-a * 0.5, 0, b * 0.5):  # Wedges up to the roof
        q = p - left * u + (0, 0, high + 0.35)
        far = rock.far(q, UP, 9)
        if 0.5 < far < 8:
            g.beam("timber_old", q, q + (0, 0, far + 0.4), 0.55)
    here = (p, left, high + 0.42, a, b)
    if last is not None and abs(last[2] + last[0][2] - here[2] - here[0][2]) < 2.5:
        for u in np.linspace(-0.82, 0.82, 6):
            if rng.random() < 0.22:
                continue
            f = lambda c, u=u: c[0] + c[1] * u * (c[3] if u > 0 else c[4]) + (0, 0, c[2] + 0.04)
            m, n = f(last), f(here)
            e = (n - m) / np.linalg.norm(n - m)
            g.beam("timber_old" if rng.random() < 0.6 else "timber", m - e * 0.8, n + e * 0.8, 0.95, 0.16)
    return here


def steel(k, rock, way, s, half, high, sheet=None):
    """An arch of steel, in three pieces, as in the main gallery."""
    p, t, left, (a, b), roof = section(rock, way, s, half)
    wide = min(a, b, half) - 0.35
    top = min(min(roof) - 0.35, high)
    if wide < 4.6 or top < 8.5 or max(a, b) > half + 5:
        return None
    spring = top - wide * 0.8
    line = [(wide, -0.6), (wide, spring * 0.5)] + [(math.cos(u) * wide, spring + math.sin(u) * wide * 0.8) for u in np.linspace(0, math.pi, 10)] + [(-wide, spring * 0.5), (-wide, -0.6)]
    at = lambda u, v: p + left * u + (0, 0, v)
    g = k.ghost()
    for i, (m, n) in enumerate(zip(line, line[1:])):
        g.beam("rust_dark", at(*m), at(*n), 0.34, 0.5, up=(t[0], t[1], 0))
        if i in (0, len(line) - 2):
            g.beam("rust_dark", at(*m), at(*n), 0.5, 0.3, solid=True, up=(t[0], t[1], 0))
    for e in (-1, 1):  # Where the pieces are clamped, and its feet.
        for q in (spring * 0.55, spring * 0.8):
            c = at(e * wide, q)
            k.to(*c, math.degrees(math.atan2(t[1], t[0]))).ghost().box("steel_dark", -0.4, -0.36, -0.15, 0.4, 0.36, 0.2, 0.04)
        c = at(e * wide, 0)
        k.to(*c, math.degrees(math.atan2(t[1], t[0]))).ghost().box("timber_dark", -0.8, -0.7, -0.5, 0.8, 0.7, 0.2, 0.05)
    here = (p, left, line)
    if sheet is not None and len(sheet[2]) == len(line):
        for i in range(3, len(line) - 4):  # Sheets over the crown.
            q0, q1 = [np.array(c[0] + c[1] * c[2][i][0] * 1.045 + (0, 0, c[2][i][1] + 0.3)) for c in (sheet, here)]
            r0, r1 = [np.array(c[0] + c[1] * c[2][i + 1][0] * 1.045 + (0, 0, c[2][i + 1][1] + 0.3)) for c in (sheet, here)]
            g.mesh("shed_pale" if i % 2 else "shed_dark", [q0, q1, r1, r0], [(0, 1, 2, 3), (3, 2, 1, 0)])
    return here


# ------------------------------------------------------------------------------- Light and air


def lamps(k, rock, way, s0, s1, every, half, rng, taken, broken=0.2, side=2.2, wire=True):
    """Lamps in cages along the roof, and the wire between them."""
    last = None
    for i, s in enumerate(np.arange(s0, s1, every)):
        p, t = way.at(s)
        if any(abs(m[2] - p[2]) < 9 and math.hypot((p[0] - m[0]) / r[0], (p[1] - m[1]) / r[1]) < 1.02 for m, r, _ in plan.ROOMS.values()):
            last = None  # The rooms have their own.
            continue
        if blocks.near(p, 17):
            last = None
            continue
        left = np.array((-t[1], t[0], 0))
        q = p + left * side + (0, 0, 6)
        roof = min(6 + rock.far(q, UP, 40), 15.5)
        hook = p + left * side + (0, 0, roof - 0.9)
        k.ghost().rod("steel_dark", hook, hook + (0, 0, 1.6), 0.05, sides=4)
        k.put("CageLampOff" if rng.random() < broken else "CageLamp", *hook, math.degrees(math.atan2(t[1], t[0])))
        if wire and last is not None:
            line = [last + (hook - last) * u - (0, 0, 1.1 * 4 * u * (1 - u)) + (0, 0, 0.1) for u in np.linspace(0, 1, 6)]
            for m, n in zip(line, line[1:]):
                k.ghost().rod("rubber", m, n, 0.07, sides=4, caps=False)
        last = hook


def pipes(k, rock, way, s0, s1, half, mat="rust", high=3.0, side=-1, r=0.22):
    """A pipe on the wall."""
    line = []
    for s in np.arange(s0, s1, 7.0):
        p, t = way.at(s)
        left = np.array((-t[1], t[0], 0)) * side
        d = min(rock.far(p + (0, 0, high), left, half + 3), rock.far(p + (0, 0, high + 1), left, half + 3))
        line.append(p + left * (min(d, half + 1) - 0.75) + (0, 0, high))
    for m, n in zip(line, line[1:]):
        k.ghost().rod(mat, m, n, r, sides=8, caps=True)
        k.ghost().rod("steel_dark", n - (n - m) * 0.03, n + (n - m) * 0.03, r * 1.5, sides=8)
    return line


def duct(k, rock, way, s0, s1, side=2.6, high=9.4, r=1.25):
    """The tube of cloth that takes the air."""
    points = []
    for s in np.arange(s0, s1, 3.5):
        p, t = way.at(s)
        left = np.array((-t[1], t[0], 0))
        roof = 5 + rock.far(p + left * side + (0, 0, 5), UP, 20)
        points.append(p + left * side + (0, 0, min(high, roof - r - 0.7)))
    w = Way(points, tight=True)
    gear.sweep(k.ghost(), "duct_yellow", w, 0, w.long, gear.round_(0, 0, r, 12), 3.5, closed=True, wave=lambda i, n: (0, -0.13 * (i % 2)))
    for i, p in enumerate(points[1:-1:2]):
        k.ghost().rod("steel_dark", p + (0, 0, r * 0.9), p + (0, 0, r * 0.9 + min(6, rock.far(p + (0, 0, r), UP, 9)) + 0.3), 0.05, sides=4)


# ------------------------------------------------------------------------------- Veins


def vein(k, rock, taken, name, p, angle, rng, most=60, scale=None, spent=False):
    """A vein on the wall that is seen from a point in that direction."""
    hit = rock.wall(p, angle, most)
    if not hit:
        return False
    q, yaw, _, n = hit
    s = scale or rng.uniform(1.15, 1.45)
    if abs(n[2]) > 0.6 or not taken.free(q[0], q[1], q[2], 3.5 * s):
        return False
    q = q - n * 0.35
    k.put("Ore" + name + ("Spent" if spent else ""), *q, yaw, s)
    k.mark("Ore", *q, yaw, mineral=name, kind="Wall", spent=bool(spent))
    taken.add(q[0], q[1], q[2], 3.3 * s)
    taken.ores.append((q, 3.7 * s))
    return True


def mouth(x, y, z):
    """Whether a big stone there would be in the way of who comes out of a gallery."""
    for name, w in mine.WAYS.items():
        p = w.p[np.abs(w.p[:, 2] - z) < 4]
        for a, b in zip(p, p[1:]):
            d = (b - a)[:2]
            u = np.clip((np.array((x, y)) - a[:2]) @ d / max(d @ d, 1e-9), 0, 1)
            if math.hypot(*(a[:2] + d * u - (x, y))) < plan.WAYS[name][1] + 2.5:
                return True
    return False


def boulder(k, rock, taken, name, x, y, z, rng, scale=None):
    if not taken.free(x, y, z, 3.2) or rock.value((x, y, z + 3)) > -2.6 or mouth(x, y, z):
        return False
    low = rock.floor(x, y, z + 3)
    k.put(f"Ore{name}Rock", x, y, low - 0.25, rng.uniform(0, 360), scale or rng.uniform(0.95, 1.35))
    k.mark("Ore", x, y, low, 0, mineral=name, kind="Rock", spent=False)
    taken.add(x, y, z, 3.0)
    return True


def veins(k, rock, taken, rng):
    k = k.of("Minerales")
    count = {}
    for room, name in plan.VEINS.items():
        middle, radii, high = plan.ROOMS[room]
        many, turn = 0, rng.uniform(0, 6.28)
        for i in range(40):
            a = turn + i * 2.399
            h = rng.uniform(4.2, max(6.0, min(9.0, high * 0.5)))
            if many < 8 and vein(k, rock, taken, name, (middle[0], middle[1], middle[2] + h), a, rng, max(radii) + 3, spent=many == 5):
                many += 1
        few = 0
        for i in range(90):
            a, r = rng.uniform(0, 6.28), rng.uniform(0.45, 0.8)
            if few < (8 if radii[0] > 38 else 6 if radii[0] > 30 else 4) and boulder(k, rock, taken, name, middle[0] + math.cos(a) * r * radii[0], middle[1] + math.sin(a) * r * radii[1], middle[2], rng):
                few += 1
        count[name] = count.get(name, 0) + many + few
    # And some along the galleries, that say what there is at their end.
    for way, name, places in (("Norte", "Coal", (60, 84, 128)), ("Hierro", "Iron", (30, 62, 92)), ("Sur", "Copper", (52, 88, 112)), ("Azufre", "Sulfur", (30, 52)), ("Ronda", "Iron", (52, 108)), ("Ronda", "Coal", (84,)),
        ("Rampa", "Copper", (70, 150)), ("Rampa", "Lead", (205, 246)), ("Plomo", "Lead", (24, 44)), ("Cuarzo", "Quartz", (30, 54)), ("Oro", "Gold", (34,)), ("Derrumbe", "Lead", (42,)), ("Derrumbe", "Gold", (62, 104)), ("Fondo", "Quartz", (54,)), ("Oeste", "Iron", (52,)),
        ("Poniente", "Iron", (62,)), ("Poniente", "Tin", (84,)), ("SalitreW", "Saltpeter", (34, 56)), ("SalW", "Salt", (24, 56)), ("EstanoW", "Tin", (24, 54)), ("BauxitaW", "Bauxite", (36, 64)), ("ZincW", "Zinc", (20, 52)),
        ("ViejaN", "Coal", (24,)), ("ViejaN", "Tin", (60,)), ("Alta", "Zinc", (40,)), ("Alta", "Iron", (64,)), ("Alta", "Coal", (88,)), ("ViejaS", "Copper", (30, 62)), ("Baja", "Sulfur", (26, 60)), ("Baja", "Lead", (78,)),
        ("PlataW", "Silver", (34, 64)), ("Contacto", "Silver", (30,)), ("Contacto", "Amethyst", (78,)), ("Contacto", "Quartz", (54,)), ("AmatistaW", "Amethyst", (34, 64)), ("LitioW", "Lithium", (36, 72)), ("CobaltoW", "Cobalt", (30, 62)),
        ("Hermana", "Cobalt", (36,)), ("Hermana", "Obsidian", (100,)), ("Hermana", "Gold", (68,)), ("Derrumbe", "Obsidian", (124,)), ("Honda", "Cobalt", (60,)), ("Honda", "Silver", (104,)), ("Honda", "Gold", (150,)), ("Honda", "Titanium", (196,)), ("Honda", "Quartz", (236,)),
        ("Levante", "Titanium", (44,)), ("EsmeraldaW", "Emerald", (44, 76)), ("Refugio", "Titanium", (34,)), ("RubiW", "Ruby", (30, 60)), ("DiamanteW", "Obsidian", (56,)), ("DiamanteW", "Diamond", (72, 102)), ("Escala", "Emerald", (32,))):
        w = mine.WAYS[way]
        for s in places:
            p, t = w.at(min(s, w.long - 1))
            a = math.atan2(t[1], t[0]) + math.pi / 2 * (1 if rng.random() < 0.5 else -1)
            for e in (0, math.pi):
                if vein(k, rock, taken, name, p + (0, 0, rng.uniform(4.0, 5.8)), a + e, rng, 12, rng.uniform(0.95, 1.15)):
                    count[name] += 1
                    break
    m, r, h = plan.ROOMS["Catedral"]
    for a, name in ((0.35, "Quartz"), (1.35, "Lead"), (2.3, "Gold"), (4.0, "Quartz"), (5.6, "Iron")):
        count[name] += vein(k, rock, taken, name, (m[0], m[1], m[2] + 6), a, rng, 70, 1.6)
    for room, places in (("Vieja", ((0.4, "Coal"), (1.6, "Tin"), (3.4, "Iron"), (5.0, "Coal"))), ("Polvorin", ((1.2, "Copper"), (2.4, "Sulfur"))), ("Cruce", ((1.9, "Tin"), (4.9, "Iron"))),
        ("Refugio", ((1.45, "Silver"), (2.4, "Cobalt"), (4.4, "Emerald"), (5.1, "Gold"))), ("Cristales", ((0.9, "Quartz"), (1.6, "Titanium"), (2.2, "Lithium"), (4.0, "Quartz"), (4.7, "Ruby"), (5.4, "Amethyst")))):
        m, r, h = plan.ROOMS[room]
        for a, name in places:
            for more in (0, 0.2, -0.2, 0.4):
                if vein(k, rock, taken, name, (m[0], m[1], m[2] + 5.5), a + more, rng, max(r) + 5, 1.3):
                    count[name] += 1
                    break
    print("veins", count)


# ------------------------------------------------------------------------------- Rooms


def lie(k, rock, name, x, y, z, yaw=0, scale=1, tag=None, sink=0.05):
    """Puts something on the real floor."""
    low = rock.floor(x, y, z + 4)
    k.put(name, x, y, low - sink, yaw, scale, tag)
    return low


def loot(k, rock, taken, name, x, y, z, yaw, kind, r=2.6):
    low = lie(k, rock, name, x, y, z, yaw)
    k.mark("Loot", x, y, low, yaw, container=kind)
    taken.add(x, y, z, r)


def by_wall(k, rock, taken, name, middle, degrees, kind=None, gap=2.0, r=2.4, turn=0):
    """The same, with its back to the wall that is seen from there in that direction, or in the nearest one with a place."""
    radii = next((r for m, r, _ in plan.ROOMS.values() if tuple(m) == tuple(middle)), (60, 60))
    for more in (0, 9, -9, 18, -18, 27, -27, 36, -36, 45, -45, 60, -60, 80, -80):
        a = math.radians(degrees + more)
        most = 1.12 / math.hypot(math.cos(a) / radii[0], math.sin(a) / radii[1]) + 1  # Not down a gallery.
        hit = rock.wall((middle[0], middle[1], middle[2] + 2.2), a, most)
        if not hit:
            continue
        q, yaw, _, n = hit
        flat = np.array((n[0], n[1], 0)) / max(math.hypot(n[0], n[1]), 1e-6)
        low = min(rock.far(q + flat * 0.8 + (0, 0, h), -flat, 8) for h in (-1.2, 0, 1.5))  # Nothing of the wall comes out over it.
        q = q + flat * (gap + max(0, 0.8 - low))
        if taken.free(q[0], q[1], middle[2], r):
            break
    else:
        return None
    if kind:
        loot(k, rock, taken, name, q[0], q[1], middle[2], yaw + turn, kind, r)
    else:
        lie(k, rock, name, q[0], q[1], middle[2], yaw + turn)
        taken.add(q[0], q[1], middle[2], r)
    return q, yaw


def board(k, x, y, z, yaw, words, arrow=0, roof=5.5):
    """A board that says where a gallery goes. Hangs from two chains; it is read from -y."""
    g = k.to(x, y, z, yaw).ghost()
    w = max(5.0, len(words) * 0.86 + (1.6 if arrow else 0.6))
    g.box("timber_dark", -w / 2, -0.12, 0, w / 2, 0.12, 1.7, 0.05)
    for s, u in ((-0.13, 0), (0.13, 180)):
        g.to(0, 0, 0, u).text("paint_white", words, (-0.7 * arrow), -0.13, 0.5, 1.05, font="STENCIL")
        if arrow:
            e = arrow
            m = g.to(0, 0, 0, u)
            e = arrow if u == 0 else -arrow
            tip = e * (w / 2 - 0.35)
            m.prism("paint_white", [(tip, 0.86), (tip - e * 0.85, 1.35), (tip - e * 0.85, 0.37)][:: 1 if e < 0 else -1], "y", -0.2, -0.13)
    for e in (-1, 1):
        g.rod("rail", (e * (w / 2 - 0.4), 0, 1.7), (e * (w / 2 - 0.4), 0, roof), 0.05, sides=4)


def cabin(k, x, y, z, yaw):
    """The shack of the foreman: 13 x 9.5, its door looks to -y."""
    g = k.to(x, y, z, yaw)
    q = g.ghost()
    w, d, h = 6.5, 4.75, 8.6
    g.box("wood_old", -w - 0.3, -d - 0.3, -0.6, w + 0.3, d + 0.3, 0.35)
    holes = {"front": [(1.0, 5.2, 0.35, 7.6), (7.4, 11.6, 3.4, 6.8)], "side": [(2.6, 6.9, 3.4, 6.8)]}
    for a, b, hole in (((-w, -d), (w, -d), holes["front"]), ((w, d), (-w, d), ()), ((w, -d), (w, d), holes["side"]), ((-w, d), (-w, -d), ())):
        g.wall("timber", a, b, 0.35, h, 0.35, hole)
    for x0 in (-w, w):
        for y0 in (-d, d):
            q.box("timber_dark", x0 - 0.35, y0 - 0.35, 0.3, x0 + 0.35, y0 + 0.35, h)
    for a, b, c in ((-w + 7.4, -w + 11.6, -d),):
        parts.window(g.to((a + b) / 2, c, 3.4), b - a, 3.4, 2, 2, "timber_dark", "glass_dark", 0.25, 0.4, 0.16)
    parts.window(g.to(w, -d + 4.75, 3.4, 90), 4.3, 3.4, 2, 2, "timber_dark", "glass_dark", 0.25, 0.4, 0.16)
    q.wavy("shed_sheet", -w - 1.2, w + 1.2, -d - 1.4, d + 0.8, lambda u: h + 0.2, pitch=1.0, deep=0.18, thick=0.06, rise=0.9)
    g.collide(-w - 1.2, -d - 1.4, h, w + 1.2, d + 0.8, h + 0.6)
    leaf = g.to(-w + 1.05, -d, 0.35, 104).ghost()
    leaf.box("timber_dark", 0, -0.12, 0, 4.1, 0.12, 7.2, 0.04)
    for z0 in (1.0, 5.6):
        leaf.box("timber_old", 0.1, -0.24, z0, 4.0, 0.24, z0 + 0.6)
    q.text("paint_white", "FOREMAN", 2.9, -d - 0.2, 7.3, 0.8, font="STENCIL")
    # Inside
    g.put("OfficeDesk", 2.6, 0.5, 0.35, 180)
    g.put("Chair", 2.6, 3.3, 0.35, 0)
    g.put("FilingCabinet", -5.0, 3.1, 0.35, 0)
    k.mark("Loot", *(g.m @ (-5.0, 3.1, 0.35, 1))[:3], yaw, container="FilingCabinet")
    g.put("Locker", -2.3, 3.0, 0.35, 0)
    k.mark("Loot", *(g.m @ (-2.3, 3.0, 0.35, 1))[:3], yaw, container="Locker")
    g.put("Lantern", 5.2, 0.6, 3.35)
    g.put("CageLamp", 0, 0, h + 0.75)


def dripstone(store):
    """Stone that water makes, from the roof and from the floor."""
    for i in range(4):
        rng = np.random.default_rng(70 + i)
        long, r = (9, 13, 6, 17)[i], (1.1, 1.6, 0.8, 2.1)[i]
        for tail, s in (("Down", -1), ("Up", 1)):
            p = kit.prop(store, f"Drip{tail}{i}")
            g = p.ghost()
            for j in range(3):
                a, d = rng.uniform(0, 6.28), (0 if j == 0 else r * rng.uniform(0.8, 1.3))
                l, w = long * (1 if j == 0 else rng.uniform(0.35, 0.6)), r * (1 if j == 0 else 0.6)
                line = [(w * 1.5, -1.2), (w, 0.0)]
                for t in np.linspace(0.15, 0.95, 6):
                    line.append((w * (1 - t) ** 0.8 * rng.uniform(0.85, 1.15), l * t * (0.62 if s > 0 else 1)))
                line.append((0, l * (0.62 if s > 0 else 1)))
                if s < 0:
                    line = [(u, -v) for u, v in line][::-1]
                g.lathe("mine_wet", math.cos(a) * d, math.sin(a) * d, line, 9)
            if s > 0:
                p.collide(-r * 0.7, -r * 0.7, 0, r * 0.7, r * 0.7, long * 0.4)


def hub(k, rock, taken, rng):
    m = plan.ROOMS["Distribuidor"][0]
    cabin(k, m[0] - 19.5, m[1] + 15.0, L1 + 0.15, 24)
    taken.add(m[0] - 19.5, m[1] + 15, L1, 8.5)
    lie(k, rock, "Generator", m[0] + 21, m[1] + 14.5, L1, -28, 0.62)
    taken.add(m[0] + 21, m[1] + 14.5, L1, 7)
    for a, name, kind, gap in ((226, "Locker", "Locker", 1.6), (232, "Locker", "Locker", 1.6), (246, "Bench", None, 1.8), (284, "ToolCart", "ToolCart", 1.8), (298, "WoodenCrate", "WoodenCrate", 2.2), (40, "Barrel", None, 1.6), (47, "Barrel", None, 1.6), (54, "Barrel", None, 1.6)):
        by_wall(k, rock, taken, name, m, a, kind, gap, 2.8 if a in (284, 298) else 1.6)
    lie(k, rock, "TimberPile", m[0] + 20, m[1] - 13.5, L1, 32)
    taken.add(m[0] + 20, m[1] - 13.5, L1, 6)
    for x, y, yaw, words, arrow in ((m[0] + 17, m[1] + 6.4, 90, "COAL - IRON", 1), (m[0] + 17, m[1] - 6.6, 90, "COPPER - SULFUR", -1), (m[0] - 14, m[1] - 0.5, 90, "SHAFT", 0)):
        g = k.to(x, y, L1)
        roof = 7 + rock.far((x, y, L1 + 7), UP, 30)
        board(k, x, y, L1 + min(10.4, roof - 5), yaw, words, arrow, roof - min(10.4, roof - 5) + 1.2)
    # The train that was about to leave.
    way = Way(plan.RAILS["Principal"][0])
    for s, name, what in ((202.6, "MineLoco", None), (212.6, "OreCart", "Rock"), (219.9, "OreCartGrey", "Coal"), (227.2, "OreCart", None)):
        p, t = way.at(s)
        yaw = math.degrees(math.atan2(-t[1], -t[0]))
        k.put(name, *p, yaw, tag="train")
        if what:
            k.put("Load" + what, *p, yaw)
        taken.add(p[0], p[1], p[2], 4)


def shaft(k, rock, taken, rng):
    """The well between both levels: its cage, its winch and the ladder at one side."""
    cx, cy, half = plan.SHAFT
    g = k.to(cx, cy)
    q = g.ghost()
    top = L1 + 27
    for x in (-half + 0.6, half - 0.6):  # Guides of timber, the whole way.
        for y in (-3.2, 3.2):
            q.beam("timber_dark", (x, y, L2), (x, y, top - 4), 0.7)
        for z in np.arange(L2 + 6, L1 - 2, 9.0):
            q.beam("timber", (x, -half + 0.2, z), (x, half - 0.2, z), 0.6)
    for x in np.linspace(-3.0, 3.0, 5):  # Boards between the cage and those who climb.
        q.box("timber_old", half - 0.25, x - 0.62, L2 + 9, half - 0.05, x + 0.62, L1 - 0.2)
    g.collide(half - 0.3, -3.8, L2 + 9, half, 3.8, L1)
    for z in np.arange(L2 + 6, L1 - 2, 9.0):
        for y in (-half + 0.6, half - 0.6):
            if y > 0 or z > L2 + 17:
                q.beam("timber", (-half + 0.2, y, z), (half - 0.2, y, z), 0.6)
    # The cage is up, and its cable goes over the wheel to the winch.
    g.put("MineCage", 0, 0, L1 + 0.2, 0, tag="cage")
    k.mark("Cage", cx, cy, L1 + 0.2, 0, low=L2 + 0.3, high=L1 + 0.2)
    wheel = L1 + 19.6
    for e in (-1, 1):
        q.beam("steel_dark", (e * 1.2, -9.5, wheel), (e * 1.2, 7.4, wheel), 0.6, 1.0)
        q.beam("rust_dark", (e * 1.2, -9.0, wheel - 0.4), (e * 6.4, -9.0, L1), 0.7)
        q.beam("rust_dark", (e * 1.2, 7.2, wheel - 0.4), (e * 6.2, 7.2, L1), 0.7)
        g.collide(e * 6.2 - 0.6, -9.5, L1, e * 6.2 + 0.6, -8.5, L1 + 5)
    q.rod("cart_dark", (-0.3, -1.6, wheel + 1.0), (0.3, -1.6, wheel + 1.0), 1.7, sides=22)
    q.rod("rail_top", (-0.18, -1.6, wheel + 1.0), (0.18, -1.6, wheel + 1.0), 1.84, sides=22)
    q.rod("rope_steel", (0, 0, L1 + 14), (0, 0.05, wheel + 1.0), 0.13, sides=6)
    winch = (cx + 14.0, cy - 21)
    q.rod("rope_steel", (0, -3.0, wheel + 2.0), (winch[0] - cx, winch[1] - cy + 1.0, L1 + 4.8), 0.13, sides=6)
    lie(k, rock, "Hoist", winch[0], winch[1], L1, 200)
    taken.add(winch[0], winch[1], L1, 7)
    # A rail around the hole, open in front of the cage.
    for z in (L1,):
        parts.rail(g, [(-half, -half - 0.4), (-half, half + 0.2)], z, 3.6, "mustard_old", 3, 5, 0.13)
        parts.rail(g, [(half, -half - 0.4), (half, half + 0.2)], z, 3.6, "mustard_old", 3, 5, 0.13)
        parts.rail(g, [(-half, -half - 0.4), (-4.6, -half - 0.4)], z, 3.6, "mustard_old", 3, 5, 0.13)
    for a, b, c, d in ((-half - 1, -half - 2.6, half + 1, -4.42),):  # The step up to the cage.
        g.box("plate", a, b, L1 - 0.5, c, d, L1 + 0.3)
    # The way of those who climb: a ladder in its own well, at the east side.
    lx, ly = plan.LADDER[0] - cx, plan.LADDER[1] - cy
    parts.ladder(g, lx + 2.6, ly, L2, L1 + 0.4, -90, False, "rust")
    for e in (-1, 1):
        parts.rail(g, [(half + 0.4, ly + e * 3.5), (lx + 3.6, ly + e * 3.5)], L1, 3.6, "mustard_old", 3, 5, 0.13)
    parts.sign(q, "LADDER", lx + 3.4, ly - 3.65, L1 + 2.4, 3.4, 1.1, 0, "mustard", "paint_black", 0.62)
    for name, z, words in (("Pozo", L1, "SHAFT 2"), ("PozoFondo", L2, "LEVEL 2")):
        m, r, h = plan.ROOMS[name]
        x = m[0] + (15 if z == L1 else 13)
        board(k, x, m[1] - 0.6, z + 8.6, 90, words, 0, rock.far((x, m[1] - 0.6, z + 8.6), UP, 40) + 1.2)
    taken.add(cx, cy, L1, 10)
    taken.add(cx, cy, L2, 9)
    taken.add(plan.LADDER[0] + 2, plan.LADDER[1], L1, 7)
    taken.add(plan.LADDER[0], plan.LADDER[1], L2, 6)
    taken.add(-320, 30, L1, 6)
    m = plan.ROOMS["Pozo"][0]
    for a, name, kind, gap in ((200, "Locker", "Locker", 1.6), (207, "Locker", "Locker", 1.6), (222, "WoodenCrate", "WoodenCrate", 2.2), (146, "ToolRack", None, 1.4)):
        by_wall(k, rock, taken, name, m, a, kind, gap, 1.6 if gap < 2 else 2.4)
    m = plan.ROOMS["PozoFondo"][0]
    for a, name, kind, gap in ((214, "WoodenCrate", "WoodenCrate", 2.2), (228, "Barrel", None, 1.6), (236, "Barrel", None, 1.6)):
        by_wall(k, rock, taken, name, m, a, kind, gap, 1.6)


def powder(k, rock, taken, rng):
    """Where the explosives are, by the room of the copper."""
    m, r, _ = plan.ROOMS["Cobre"]
    for x, y, yaw, name in ((8, -12, 20, "PowderBox"), (11.6, -9.6, 48, "PowderBox"), (6.5, -16.0, 5, "PowderOpen")):
        low = lie(k, rock, name, m[0] + x, m[1] + y, L1, yaw)
        k.mark("Loot", m[0] + x, m[1] + y, low, yaw, container=name)
        taken.add(m[0] + x, m[1] + y, L1, 2.2)
    low = rock.floor(m[0] + 9.8, m[1] - 10.9, L1 + 4)
    k.put("PowderBox", m[0] + 9.8, m[1] - 10.8, low + 1.9, 36)


def cathedral(k, rock, taken, rng):
    """The great cave that the miners found: its lake, its stone and a walk of planks."""
    dripstone(k.store)
    m, r, h = plan.ROOMS["Catedral"]
    (lx, ly), radii, level = plan.LAKE
    g = k.of("Catedral")
    line = []
    for a in np.linspace(0, 2 * math.pi, 40, endpoint=False):
        line.append((lx + math.cos(a) * radii[0] * 1.32, ly + math.sin(a) * radii[1] * 1.32))
    g.ghost().prism("water_mine", line, "z", level - 0.3, level)
    k.mark("Water", lx, ly, level, 0, radius_x=radii[0], radius_y=radii[1])
    many = 0
    for i in range(200):
        a, d = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0.02, 0.9))
        x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
        if many >= 34:
            break
        up = rock.far((x, y, m[2] + 8), UP, 50)
        if up > 45 or up < 6:
            continue
        n = int(rng.integers(4))
        g.put(f"DripDown{n}", x, y, m[2] + 8 + up + 0.2, rng.uniform(0, 360), rng.uniform(0.7, 1.15))
        many += 1
    many = 0
    for i in range(300):
        a, d = rng.uniform(0, 6.28), rng.uniform(0.72, 0.96)
        x, y = m[0] + math.cos(a) * d * r[0], m[1] + math.sin(a) * d * r[1]
        near = min(math.hypot(x - ex, y - ey) for ex, ey in ((-155, 24), (-150, 26), (-238, 31), (-256, 28), (-172, 48), (-172, 10), (-160, 66)))
        if many < 13 and near > 12 and taken.free(x, y, m[2], 2.6) and rock.value((x, y, m[2] + 5)) < -1.5:
            lie(g, rock, f"DripUp{int(rng.integers(4))}", x, y, m[2], rng.uniform(0, 360), rng.uniform(0.7, 1.2), sink=0.4)
            taken.add(x, y, m[2], 2.2)
            many += 1
    # The walk: over the lake, from the shaft to the gold and to the sealed gallery.
    walk = Way([(m[0] - 34, m[1] + 1, L2 + 1.0), (m[0] - 12, m[1] - 1, L2 + 1.1), (lx, ly + 2, L2 + 1.1), (lx + 20, ly + 2, L2 + 1.1), (lx + 29, ly + 2, L2 + 1.0)])
    for s in np.arange(0, walk.long - 0.5, 1.15):
        p, t = walk.at(s + 0.5)
        yaw = math.degrees(math.atan2(t[1], t[0]))
        if rng.random() < 0.05:
            continue
        g.to(p[0], p[1], p[2], yaw + rng.uniform(-2, 2)).ghost().box(("timber", "timber_old", "timber_dark")[int(rng.integers(3))], -0.5, -3.1 + rng.uniform(-0.2, 0.2), -0.26, 0.5, 3.1 + rng.uniform(-0.2, 0.2), 0, 0.03)
    for e in (-1, 1):
        gear.sweep(g.ghost(), "timber_dark", walk, 0, walk.long, gear.block(e * 2.3, -0.75, 0.4, 0.55), 5, closed=True)
    for s in np.arange(1, walk.long, 7.5):
        p, t = walk.at(s)
        left = np.array((-t[1], t[0], 0))
        for e in (-1, 1):
            q = p + left * e * 2.75
            low = rock.floor(q[0], q[1], q[2] + 2)
            gear.log(g.ghost(), "timber_dark", (q[0], q[1], low - 0.8), (q[0], q[1], q[2] + (3.4 if e > 0 else 0.1)), 0.36, 8)
        n, _ = walk.at(min(s + 7.5, walk.long))
        a, b = p + left * 2.75 + (0, 0, 3.0), n + left * 2.75 + (0, 0, 3.0)
        if np.linalg.norm(b - a) > 2:
            g.ghost().beam("timber", a, b, 0.3, 0.45)
        yaw = math.degrees(math.atan2(n[1] - p[1], n[0] - p[0]))
        g.to(*p, yaw).collide(-0.4, -3.1, -0.5, float(np.linalg.norm(n - p)) + 0.4, 3.1, 0)
        if int(s / 7.5) % 2 == 0:
            g.put("Lantern", *(p + left * 2.75 + (0, 0, 3.4)))
    for w0, w1 in ((0.0, -1), (walk.long, 1)):  # A ramp at each end.
        p, t = walk.at(w0)
        low = rock.floor(p[0] + t[0] * w1 * 5, p[1] + t[1] * w1 * 5, p[2] + 4)
        b = np.array((p[0] + t[0] * w1 * 5.4, p[1] + t[1] * w1 * 5.4, low - 0.05))
        g.ghost().beam("timber_old", p - (0, 0, 0.12), b, 5.6, 0.24, solid=True)
    lie(g, rock, "Pump", lx - 18, ly - 19, L2, 40)
    taken.add(lx - 18, ly - 19, L2, 3)
    for a, name in ((232, "MilitaryCrate"), (240, "WoodenCrate"), (112, "WoodenCrate")):
        by_wall(g, rock, taken, name, m, a, name, 2.3)
    for x, y, z, c, power, reach in ((lx, ly, level + 7, (0.45, 0.85, 0.8), 2.4, 60), (m[0] - 26, m[1] + 14, L2 + 20, (1, 0.78, 0.5), 3.0, 70), (m[0] + 24, m[1] + 16, L2 + 22, (0.7, 0.85, 1), 2.2, 66)):
        g.light(x, y, z, c, power, reach)


def sealed(k, rock, taken, rng):
    """The gallery of the uranium: a door of lead that was left half open."""
    k = k.of("Zona sellada")
    w = mine.WAYS["Sellada"]
    s = 27.0
    p, t = w.at(s)
    yaw = math.degrees(math.atan2(t[1], t[0]))
    g = k.to(p[0], p[1], p[2], yaw)
    q = g.ghost()
    # A wall of concrete with its hole, across the gallery.
    for e in (-1, 1):
        g.box("concrete_old", -1.1, e * 3.6, -1, 1.1, e * 11, 15)
    g.box("concrete_old", -1.1, -3.6, 9.0, 1.1, 3.6, 15)
    for y0, y1, z0, z1 in ((-4.3, -3.6, 0, 9.7), (3.6, 4.3, 0, 9.7), (-4.3, 4.3, 9.0, 9.7)):
        q.box("steel_dark", -1.4, y0, z0, 1.4, y1, z1, 0.08)
    for i in range(9):  # Stripes on the frame.
        q.box("mustard" if i % 2 else "paint_black", -1.46, 3.62, i * 1.07, -1.38, 4.28, i * 1.07 + 1.07)
        q.box("mustard" if i % 2 else "paint_black", -1.46, -4.28, i * 1.07, -1.38, -3.62, i * 1.07 + 1.07)
    q.box("steel_dark", -2.3, -12 + 1.6, 9.6, -1.4, 5.4, 10.3)
    if "LeadDoor" not in k.store.props:
        d = kit.prop(k.store, "LeadDoor")
        o = d.ghost()
        o.box("armor", -0.35, -3.8, 0, 0.35, 3.8, 9.3, 0.12)
        for z in (1.0, 4.4, 7.8):
            o.box("steel_dark", -0.5, -3.7, z, 0.5, 3.7, z + 0.7, 0.06)
        for y in (-2.6, 2.6):
            o.rod("steel_light", (-0.5, y, 9.2), (-0.5, y, 9.9), 0.35, sides=10)
        o.rod("mustard", (-0.8, 0, 5.4), (-0.3, 0, 5.4), 0.9, sides=16)
        o.rod("steel_dark", (-0.9, 0, 5.4), (-0.6, 0, 5.4), 0.6, sides=16)
        d.collide(-0.4, -3.8, 0, 0.4, 3.8, 9.3)
    g.put("LeadDoor", -1.95, -5.2, 0.12, 0, tag="door")
    k.mark("LeadDoor", *(g.m @ (-1.95, -5.2, 0.12, 1))[:3], yaw, slide=5.2)
    parts.sign(q, "DANGER\nRADIATION", -1.12, 7.0, 5.6, 5.4, 3.0, -90, "mustard", "paint_black", 1.0)
    g.put("RedLamp", -1.12, 0, 11.6, -90)
    m, r, h = plan.ROOMS["Uranio"]
    for a in (238, 246, 254):
        by_wall(k, rock, taken, "Barrel", m, a, None, 1.6, 1.4)
    by_wall(k, rock, taken, "MilitaryCrate", m, 40, "MilitaryCrate", 2.3)
    k.light(m[0], m[1], L2 + 9, (0.45, 1, 0.3), 0.8, 40)


def fallen(k, rock, taken, rng):
    """Where the roof came down at one side of a gallery. What closes a whole one is in blocks.py."""
    k = k.of("Derrumbes")
    w = mine.WAYS["Ronda"]
    for s, e in ((66, 1), (118, -1)):
        p, t = w.at(s)
        left = np.array((-t[1], t[0], 0)) * e
        for i in range(7):
            q = p + left * rng.uniform(3.2, 6) + np.array((t[0], t[1], 0)) * rng.uniform(-5, 5)
            low = rock.floor(q[0], q[1], L1 + 5)
            k.put(f"BoulderGrey{int(rng.integers(6))}", q[0], q[1], low - 0.4 + (1.1 if i > 4 else 0), rng.uniform(0, 360), rng.uniform(0.55, 0.9))
        k.put(f"RubbleGrey{int(s) % 3}", *(p + left * 2.6), 0, 1)
        taken.add(*(p + left * 5), 5)


def clutter(k, rock, taken, rng):
    """Small things along the galleries, always by a wall."""
    k = k.of("Objetos de la mina")
    for name, w in mine.WAYS.items():
        half = plan.WAYS[name][1]
        if name in ("Principal", "Sellada"):
            continue
        for s in np.arange(16, w.long - 12, 15.0):
            s = s + rng.uniform(-4, 4)
            p, t = w.at(s)
            e = 1 if rng.random() < 0.5 else -1
            left = np.array((-t[1], t[0], 0)) * e
            d = rock.far(p + (0, 0, 1.4), left, 14)
            if d > half + 3:
                continue
            q = p + left * (d - 1.7)
            if not taken.free(q[0], q[1], q[2], 1.6):
                continue
            what = rng.random()
            yaw = rng.uniform(0, 360)
            if what < 0.5:
                lie(k, rock, f"RubbleGrey{int(rng.integers(3))}", q[0], q[1], q[2], yaw, rng.uniform(0.5, 0.85))
            elif what < 0.66:
                lie(k, rock, f"BoulderGrey{int(rng.integers(6))}", q[0], q[1], q[2], yaw, rng.uniform(0.4, 0.7), sink=0.3)
            elif what < 0.76:
                lie(k, rock, "PickLying", q[0], q[1], q[2], yaw)
            elif what < 0.86:
                lie(k, rock, "Lantern", q[0], q[1], q[2], yaw)
            elif what < 0.93:
                lie(k, rock, "Helmet", q[0], q[1], q[2], yaw)
            else:
                lie(k, rock, "Barrel", q[0], q[1], q[2], yaw)
            taken.add(q[0], q[1], q[2], 1.5)
    for room, a, name, kind in (("Carbon", 215, "RockDrill", None), ("Hierro", 45, "RockDrill", None), ("Plomo", 290, "RockDrill", None), ("Oro", 25, "RockDrill", None), ("Azufre", 60, "Compressor", None),
        ("Carbon", 278, "WoodenCrate", 1), ("Hierro", 236, "WoodenCrate", 1), ("Azufre", 244, "ToolCart", 1), ("Plomo", 155, "WoodenCrate", 1), ("Cuarzo", 330, "WoodenCrate", 1), ("Oro", 135, "MilitaryCrate", 1), ("Cuarzo", 220, "AmmoBox", 1)):
        by_wall(k, rock, taken, name, plan.ROOMS[room][0], a, name if kind else None, {"Compressor": 4.0, "RockDrill": 7.6}.get(name, 2.6), 4 if name in ("Compressor", "RockDrill") else 2.2, 90 if name == "Compressor" else 0)
    for room, dx, dy, yaw, words in (("Carbon", -20, -8, 60, "COAL"), ("Hierro", 22, -9, 118, "IRON"), ("Cobre", -18, 11, 134, "COPPER"), ("Azufre", 19, 5, 105, "SULFUR"), ("Plomo", -2, 14, 10, "LEAD"), ("Cuarzo", 3, -18, 15, "QUARTZ"), ("Oro", -6, -14, 35, "GOLD"),
        ("Sal", 17, -20, 135, "SALT"), ("Salitre", -4, -14, 15, "SALTPETER"), ("Estano", 14, 9, 40, "TIN"), ("Bauxita", 1, 15, 5, "BAUXITE"), ("Zinc", 0, -15, 0, "ZINC"), ("Plata", -6, -14, -30, "SILVER"), ("Amatista", 6, -16, 25, "AMETHYST"), ("Litio", 15, -2, 95, "LITHIUM"), ("Cobalto", 8, 13, -40, "COBALT"),
        ("Titanio", -10, 14, 45, "TITANIUM"), ("Manto", -20, -17, -20, "COAL SEAM"), ("Tajo", 24, -9, 60, "IRON CUT"), ("Taller", 20, -6, 90, "WORKSHOP"), ("Bombas", -18, -5, 90, "PUMPS"), ("HierroHondo", -18, -12, 70, "IRON"), ("CarbonHondo", -14, 12, 45, "COAL"), ("Madre", -18, -4, 90, "MOTHER LODE")):
        m = plan.ROOMS[room][0]
        x, y = m[0] + dx, m[1] + dy
        roof = 6 + rock.far((x, y, m[2] + 6), UP, 30)
        if rock.value((x, y, m[2] + 7)) < 0:
            board(k, x, y, m[2] + max(7.0, min(8.6, roof - 4)), yaw, words, 0, roof - max(7.0, min(8.6, roof - 4)) + 1.2)


# ------------------------------------------------------------------------------- All


def rails(k, taken, rng):
    k = k.of("Rieles")
    for name, (points, start) in plan.RAILS.items():
        w = Way(points)
        gear.track(k, w, start, w.long, rng, missing=0.03)
        for s in np.arange(0, w.long, 4):
            p, _ = w.at(s)
            taken.add(p[0], p[1], p[2], 2.6)
        gear.stopper(k, w, w.long - 0.3, True)
    gear.stopper(k, Way(plan.RAILS["Principal"][0]), 0.3, False)
    for name in ("Fondo", "Poniente", "Levante", "Taller", "Bombas"):
        gear.stopper(k, Way(plan.RAILS[name][0]), 0.3, False)
    for name, s, what, cart in (("Norte", -14.6, "Coal", "OreCart"), ("Hierro", -6.6, "Iron", "OreCartGrey"), ("Sur", -14.6, "Copper", "OreCart"), ("Sur", -6.6, None, "OreCartGrey"), ("Fondo", 40, "Quartz", "OreCart"), ("Fondo", 47.5, "Gold", "OreCartGrey"), ("Norte", -6.6, None, "OreCart"), ("Fondo", 14, None, "OreCart"),
        ("Poniente", 46, "Iron", "OreCart"), ("Poniente", 122, "Tin", "OreCartGrey"), ("Poniente", 129.5, None, "OreCart"), ("Poniente", -7, "Salt", "OreCart"), ("Levante", 20, "Quartz", "OreCartGrey"), ("Levante", 112, "Titanium", "OreCart"), ("Bombas", 46, "Coal", "OreCartGrey"), ("Bombas", 53.5, None, "OreCart"), ("Bombas", -8, "Iron", "OreCart")):
        w = Way(plan.RAILS[name][0])
        p, t = w.at(s if s > 0 else w.long + s)
        yaw = math.degrees(math.atan2(t[1], t[0]))
        k.put(cart, *p, yaw, tag="cart")
        if what:
            k.put("Load" + what, *p, yaw)
        taken.add(p[0], p[1], p[2], 4)


def build(k):
    import deep  # They use what is here.
    import far

    gear.library(k.store)
    lib.load(k.store, "Locker", "WoodenCrate", "MilitaryCrate", "ToolCart", "FilingCabinet", "AmmoBox", "Chair", "Bench")
    rock = Probe(*k.store.mine)
    taken, rng = Taken(), np.random.default_rng(12)
    rails(k, taken, rng)
    blocks.build(k, rock, taken)
    hub(k.of("Distribuidor"), rock, taken, rng)
    shaft(k.of("Pozo"), rock, taken, rng)
    powder(k.of("Objetos de la mina"), rock, taken, rng)
    cathedral(k, rock, taken, rng)
    sealed(k, rock, taken, rng)
    deep.build(k, rock, taken, rng)
    far.build(k, rock, taken, rng)
    far.seams(k, rock, taken, rng)
    fallen(k, rock, taken, rng)
    veins(k, rock, taken, rng)
    deep.rough(k, rock, taken, rng)
    clutter(k, rock, taken, rng)
    # What holds the roof
    w = mine.WAYS
    for name, how, every, s0, s1, high in (
        ("Principal", "steel", 6.5, 36, 104, 12.6), ("Oeste", "steel", 7.5, 32, 98, 12.4), ("Rampa", "steel", 9.5, 24, 300, 12.0), ("Fondo", "steel", 8.0, 22, 66, 12.0),
        ("Norte", "timber", 8.0, 20, 152, 0), ("Hierro", "timber", 8.0, 12, 100, 0), ("Sur", "timber", 8.0, 22, 128, 0), ("Azufre", "timber", 9.0, 10, 64, 0), ("Ronda", "timber", 13.0, 28, w["Ronda"].long - 30, 0),
        ("Plomo", "timber", 9.0, 12, 48, 0), ("Cuarzo", "timber", 9.0, 18, 62, 0), ("Oro", "timber", 9.0, 16, 48, 0), ("Derrumbe", "timber", 9.0, 26, 146, 0),
        ("Poniente", "steel", 8.0, 26, 122, 12.0), ("SalitreW", "timber", 9.0, 22, 60, 0), ("SalW", "timber", 9.0, 20, 60, 0), ("EstanoW", "timber", 9.0, 20, 56, 0), ("BauxitaW", "timber", 9.0, 16, 72, 0), ("ZincW", "timber", 9.0, 14, 60, 0),
        ("ViejaN", "timber", 10.0, 14, 74, 0), ("Alta", "timber", 13.0, 20, 104, 0), ("ViejaS", "timber", 9.0, 18, 88, 0), ("Baja", "timber", 11.0, 16, 90, 0),
        ("PlataW", "timber", 10.0, 16, 68, 0), ("Contacto", "timber", 13.0, 22, 88, 0), ("AmatistaW", "timber", 10.0, 16, 66, 0), ("LitioW", "timber", 10.0, 22, 82, 0), ("CobaltoW", "timber", 10.0, 18, 78, 0), ("Hermana", "timber", 13.0, 22, 118, 0),
        ("Honda", "steel", 9.0, 54, 268, 12.0), ("Levante", "steel", 9.0, 24, 72, 11.6), ("EsmeraldaW", "timber", 12.0, 18, 88, 0), ("Refugio", "timber", 11.0, 24, 70, 0), ("RubiW", "timber", 12.0, 18, 62, 0), ("DiamanteW", "timber", 14.0, 24, 112, 0), ("Escala", "timber", 12.0, 28, 92, 0),
        ("MantoW", "timber", 9.0, 12, 52, 0), ("TajoW", "timber", 9.0, 14, 68, 0), ("TajoS", "timber", 9.0, 14, 64, 0), ("TallerW", "timber", 9.0, 18, 106, 0), ("FrenteN", "timber", 9.0, 14, 60, 0), ("BombasW", "steel", 9.0, 18, 100, 11.8),
        ("HierroH", "timber", 9.0, 14, 66, 0), ("CarbonH", "timber", 9.0, 14, 64, 0), ("Vuelta", "timber", 12.0, 18, 94, 0), ("LagunaW", "timber", 12.0, 18, 84, 0), ("MadreW", "timber", 12.0, 18, 88, 0),
    ):
        g = k.of("Entibado")
        half, last = plan.WAYS[name][1], None
        for i, s in enumerate(np.arange(s0, min(s1, w[name].long - 4), every)):
            if blocks.near(w[name].at(s)[0], 9.5):
                last = None
                continue
            if how == "steel":
                p, t = w[name].at(s)
                if any(math.hypot(p[0] - t[1] * e * half - q[0], p[1] + t[0] * e * half - q[1]) < far + 0.4 and abs(p[2] + 5 - q[2]) < 8 for e in (-1, 1) for q, far in taken.ores):
                    last = None
                    continue
                last = steel(g, rock, w[name], s, half, high, last if (i // 3) % 2 == 0 or name == "Principal" else None)
            else:
                p, t = w[name].at(s)
                if not all(taken.free(p[0] - t[1] * e * half * 0.85, p[1] + t[0] * e * half * 0.85, p[2], 0.2) for e in (-1, 1)):
                    last = None  # Not over a vein, nor over stones.
                    continue
                last = timber(g, rock, w[name], s, half, rng, last)
    # Light
    g = k.of("Luces de la mina")
    for name, s0, every, broken in (("Principal", 30, 17, 0.0), ("Oeste", 24, 17, 0.1), ("Norte", 16, 17, 0.1), ("Hierro", 14, 17, 0.12), ("Sur", 16, 17, 0.1), ("Azufre", 14, 17, 0.1), ("Ronda", 26, 21, 0.3), ("Rampa", 24, 19, 0.15), ("Fondo", 20, 17, 0.05), ("Plomo", 12, 16, 0.1), ("Cuarzo", 16, 17, 0.2), ("Oro", 14, 16, 0.15), ("Sellada", 10, 26, 0.0), ("Derrumbe", 24, 22, 0.3),
        ("Poniente", 24, 17, 0.15), ("SalitreW", 18, 18, 0.2), ("SalW", 18, 18, 0.15), ("EstanoW", 18, 18, 0.2), ("BauxitaW", 18, 18, 0.2), ("ZincW", 16, 18, 0.2), ("ViejaN", 16, 20, 0.3), ("Alta", 24, 24, 0.4), ("ViejaS", 18, 19, 0.25), ("Baja", 20, 22, 0.35),
        ("PlataW", 18, 18, 0.25), ("Contacto", 24, 24, 0.4), ("AmatistaW", 18, 18, 0.25), ("LitioW", 20, 18, 0.25), ("CobaltoW", 18, 18, 0.25), ("Hermana", 26, 24, 0.4), ("Honda", 20, 21, 0.3), ("Levante", 22, 19, 0.3), ("EsmeraldaW", 20, 22, 0.35), ("Refugio", 24, 20, 0.3), ("RubiW", 20, 20, 0.35), ("DiamanteW", 24, 24, 0.4), ("Escala", 24, 22, 0.3),
        ("MantoW", 12, 16, 0.2), ("TajoW", 14, 18, 0.2), ("TajoS", 14, 18, 0.25), ("TallerW", 18, 18, 0.25), ("FrenteN", 14, 18, 0.25), ("BombasW", 16, 18, 0.2), ("HierroH", 12, 18, 0.25), ("CarbonH", 12, 18, 0.25), ("Vuelta", 18, 22, 0.35), ("LagunaW", 18, 22, 0.3), ("MadreW", 18, 22, 0.35)):
        lamps(g, rock, w[name], s0, w[name].long - 5, every, plan.WAYS[name][1], rng, taken, broken, 2.4 if name != "Principal" else -2.4)
    for name, (m, r, h) in plan.ROOMS.items():
        spots = {"Distribuidor": ((-18, 0), (0, 9), (0, -9), (18, 0)), "Pozo": ((-12, -8), (12, -4)), "Catedral": (), "Cristales": (), "Sal": ((-14, -4), (4, 6), (18, -14), (-2, 20)), "Laguna": (), "Manto": ((-30, -4), (-2, -2), (28, 2), (2, 20), (-2, -22)), "Tajo": ((-20, 6), (4, -8), (22, 8)), "Taller": ((-18, 9), (4, -9), (18, 9)), "HierroHondo": ((-12, 4), (12, -6)), "Madre": ((-14, 6), (12, -8), (10, 12))}.get(name, ((-9, 3), (9, -3)))
        for dx, dy in spots:
            x, y = m[0] + dx, m[1] + dy
            roof = 6 + rock.far((x, y, m[2] + 6), UP, 40)
            z = min(roof - 0.2, 13.5)
            g.ghost().rod("steel_dark", (x, y, m[2] + z), (x, y, m[2] + roof + 0.3), 0.05, sides=4)
            g.put("CageLamp", x, y, m[2] + z)
            g.light(x, y, m[2] + z - 4, gear.WARM, 1.3, 46)
    # Air and water
    g = k.of("Tuberias de la mina")
    duct(g, rock, w["Principal"], 34.5, 100, 4.0, 9.6)
    pipes(g, rock, w["Principal"], 36, 108, 8, "rust", 2.4, -1)
    pipes(g, rock, w["Principal"], 36, 108, 8, "steel_dark", 3.4, -1, 0.14)
    pipes(g, rock, w["Oeste"], 34, 104, 7.4, "rust", 2.6, 1)
    pipes(g, rock, w["Fondo"], 18, 70, 7, "rust", 2.6, -1)
    pipes(g, rock, w["Sur"], 24, 120, 6.6, "steel_dark", 2.6, 1, 0.16)
    pipes(g, rock, w["Norte"], 24, 140, 6.6, "steel_dark", 2.6, -1, 0.16)
