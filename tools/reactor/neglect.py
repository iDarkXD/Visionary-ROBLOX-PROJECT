"""Floors 1 to 4 of the main building after the evacuation, the last stand of the guards and the looters.

It runs over what floors.py built: dust, damp, lamps that died, plates of the ceiling that fell, shelves and lockers
emptied, chairs and beds on the floor. The west, that is the side of reactor 2, is worse than the east.
"""

import math

import numpy as np

import aftermath
import base
import clutter
import floors
import kit
import lib
import mainbuilding
import parts
import plan
import shapes

MX, MY = plan.BUILDINGS["main"][2:4]
UP, CLEAR, FLOOR = floors.UP, floors.CLEAR, floors.FLOOR
WEST, EAST = (-105, 17, -87, 45), (93, 1, 121, 19)  # The stairs.
EMPTY = {  # Shelves that the looters went through: the longest of their things, and how many of them are left.
    "SupplyRack": (2.8, 0.3), "MedShelf": (1.3, 0.18), "MedkitShelf": (2.2, 0.15), "GearShelf": (2.3, 0.3), "AmmoShelf": (2.3, 0.12), "ArchiveRack": (2.4, 0.6), "ClothesRail": (3.4, 0.4),
}

WORN = {  # What years without anybody did to the colour of each surface: at the east, and at the west.
    "two_tone": ("C6BEAB", "A89F8A"), "tile": ("C2BCA6", "9C957D"), "tile_mint": ("DAD6C6", "BDB7A4"), "epoxy": ("ADA795", "8A8371"), "epoxy_white": ("BBB39C", "978E76"), "epoxy_dark": ("BDB5A6", "9D9484"),
    "terrazzo": ("AFA48F", "8C816C"), "ceiling": ("BBB49F", "968E79"), "ceiling_dark": ("B4AB9A", "958B79"), "smooth": ("B3AB98", "8E8572"), "bunker": ("BCB4A1", "968D7A"), "blast": ("BCB4A1", "968D7A"), "tech_floor": ("B9B0A0", "978E7D"),
}
for _name, _dyes in WORN.items():
    for _i, _dye in enumerate(_dyes):
        _t, _, _s = base.mats.TABLE[_name]
        base.mats.TABLE[f"{_name}_worn{_i}"] = (_t, _dye, _s)


def worse(x):
    """From 0.35 at the east end to 1 at the west one, with x from the middle of the building."""
    return float(np.interp(x, (-120, 120), (1, 0.35)))


def _foot():
    """The walls of each room, going around it with the wall at the left. Of the plan of the building."""
    out = {n: [] for n in range(1, 5)}
    for n, _, x0, y0, x1, y1, _ in mainbuilding.ROOMS:
        if n > 4:
            continue
        x0, y0, x1, y1 = x0 + 0.5, y0 + 0.5 * (y0 > 0), x1 - 0.5, y1 - 0.5
        out[n] += [(x1, y1, x0, y1), (x0, y0, x1, y0)]
        out[n] += [(x0, y1, x0, y0), (x1, y0, x1, y1)]
    for n in out:
        some = []
        for ax, ay, bx, by in out[n]:  # The wall has to be at the left: y = 0 of its frame, and the dust goes to -y.
            some.append((bx, by, ax, ay))
        out[n] = [q for q in some if not (min(q[0], q[2]) < WEST[2] and max(q[0], q[2]) > WEST[0] and 17 < q[1] < 20 and abs(q[1] - q[3]) < 1)]
        out[n] += [(-119, 17.5, 92, 17.5), (92, 2.5, -119, 2.5)]
    return out


FOOT = _foot()


class Space:
    """What fills the building, solid by solid, to know where there is room."""

    def __init__(self, store, box=((MX - 125, MY - 80, 0), (MX + 125, MY + 80, 90))):
        self.store = store
        box = np.array(box, float)
        low, high, who = [], [], []
        for zone, mats in store.solids.items():
            for mat, group in mats.items():
                if mat in ("grime", "soot", "ash"):
                    continue
                for _, w, _, _ in group:
                    low.append(w.min(0)), high.append(w.max(0)), who.append(-1)
        self.local = {}
        for i, (_, name, m, _) in enumerate(store.instances):
            if (m[:3, 3] < box[0] - 25).any() or (m[:3, 3] > box[1] + 25).any():
                continue
            a, b = self.boxes(name, m)
            low += list(a)
            high += list(b)
            who += [i] * len(a)
        low, high, who = np.array(low), np.array(high), np.array(who)
        near = ((low < box[1]) & (high > box[0])).all(1)
        self.low, self.high, self.who = low[near], high[near], who[near]

    def boxes(self, name, m):
        if name not in self.local:
            p = self.store.props[name]
            some = [(w.min(0), w.max(0)) for g in p["solids"].values() for _, w, _, _ in g]
            for _, mesh in p.get("meshes", ()):
                v = np.array([q.co for q in mesh.vertices])
                for a in np.array_split(np.argsort(v[:, 2]), 5):  # A tall thing is not as wide everywhere.
                    if len(a):
                        some.append((v[a].min(0), v[a].max(0)))
            self.local[name] = np.array([(a + b) / 2 for a, b in some]), np.array([(b - a) / 2 for a, b in some])
        c, h = self.local[name]
        at, half = c @ m[:3, :3].T + m[:3, 3], h @ np.abs(m[:3, :3]).T
        return at - half, at + half

    def free(self, low, high, but=-9):
        low, high = np.atleast_2d(low), np.atleast_2d(high)
        a, b = low.min(0), high.max(0)
        some = ((self.low < b) & (self.high > a)).all(1) & (self.who != but)
        lo, hi = self.low[some], self.high[some]
        return not len(lo) or not ((lo[None] < high[:, None]) & (hi[None] > low[:, None])).all(2).any()

    def solid(self, p):
        return ((self.low <= p) & (self.high >= p)).all(1).any()

    def add(self, low, high, who=-1):
        low, high = np.atleast_2d(low), np.atleast_2d(high)
        self.low, self.high = np.vstack([self.low, low]), np.vstack([self.high, high])
        self.who = np.r_[self.who, np.full(len(low), who)]

    def part(self, z0, z1):
        """Only what is between two heights: it is quicker."""
        out, some = Space.__new__(Space), (self.low[:, 2] < z1) & (self.high[:, 2] > z0)
        out.store, out.local, out.low, out.high, out.who = self.store, self.local, self.low[some], self.high[some], self.who[some]
        return out

    def move(self, i):
        keep = self.who != i
        self.low, self.high, self.who = self.low[keep], self.high[keep], self.who[keep]
        self.add(*self.boxes(self.store.instances[i][1], self.store.instances[i][2]), i)


def here(m):
    """The floor of something of the building, and its place in it. Nothing if it is not of floors 1 to 4."""
    x, y, z = m[0, 3] - MX, m[1, 3] - MY, m[2, 3]
    n = int((z + 0.5 - 1) // FLOOR) + 1
    return (n, x, y) if 1 <= n <= 4 and abs(x) < 121 and abs(y) < 76 else (0, x, y)


def level(n):
    return 1 + FLOOR * (n - 1)


def stairs(x, y, gap=0):
    return any(a - gap < x < c + gap and b - gap < y < d + gap for a, b, c, d in (WEST, EAST))


class Neglect:
    def __init__(self, k):
        self.k, self.store, self.rng = k, k.store, np.random.default_rng(404)
        self.d = aftermath.breakage.Damage(k, 12)
        self.zone = lambda n: k.of(f"Abandono piso {n}").to(MX, MY, level(n))
        self.own = [i for i, q in enumerate(self.store.instances) if here(q[2])[0] and q[0].startswith(("Interior piso", "Edificio principal piso"))]
        self.space = Space(self.store)

    # ---------------------------------------------------------------- What was there

    def shelves(self):
        """Emptied, but two or three that nobody saw."""
        rng, s = self.rng, self.store
        for i in self.own:
            zone, name, m, tag = s.instances[i]
            n, x, y = here(m)
            bad = worse(x)
            if name in EMPTY and rng.random() < 0.55 + 0.45 * bad:
                big, keep = EMPTY[name]
                drop = ("glass",) if name == "MedShelf" else ()
                stay = (lambda lo, hi, mat: mat == "alloy") if name == "MedShelf" else (lambda lo, hi, mat: hi[2] < 0.3) if name == "ClothesRail" else (lambda lo, hi, mat: False)
                new = clutter.emptied(s, name, big, keep, int(rng.integers(1, 4)), drop, stay)
            elif name == "LockerBank" and rng.random() < 0.4 + 0.5 * bad:
                new = f"LockerBankOpen{rng.integers(2)}"
            elif name == "GunWall" and rng.random() < 0.85:
                new = clutter.emptied(s, name, 5.35, 0.12, int(rng.integers(1, 4)), (), lambda lo, hi, mat: lo[2] > 10.9)
            elif name == "GunRack":
                new = clutter.emptied(s, name, 4.0, 0.12, 1)
            else:
                continue
            s.instances[i] = (zone, new, m, tag)
            self.space.move(i)
            self.spill(n, m, {"MedShelf": ("Pills",), "MedkitShelf": ("Pills", "BoxOpen"), "ArchiveRack": (), "SupplyRack": ("BoxOpen", "BoxOpen", "Cans")}.get(name, ("BoxOpen",)), 0.6)

    def spill(self, n, m, names, chance):
        """Something of a shelf on the floor in front of it."""
        rng = self.rng
        for name in names:
            if rng.random() > chance:
                continue
            for _ in range(6):
                p = m @ np.array([rng.uniform(-4, 4), -rng.uniform(4.2, 6.5), 0, 1])
                if self.drop(n, name, p[0] - MX, p[1] - MY, rng.uniform(0, 360)):
                    break

    def drop(self, n, name, x, y, yaw, z=UP, gap=0.12):
        """Leaves a thing on the floor if there is room for it."""
        if abs(x) > 117 or abs(y) > 73 or stairs(x, y, 2):
            return False
        f = self.zone(n)
        m = f.m @ kit.turn(yaw, (x, y, z))
        a, b = self.space.boxes(name, m)
        if not self.space.free(a + (-gap, -gap, 0.12), b + (gap, gap, 0)):
            return False
        f.put(name, x, y, z, yaw)
        self.space.add(a, b, len(self.store.instances) - 1)
        return True

    def topple(self, i, axis, degrees, reach=3.5, tries=14):
        """On the floor, near where it was."""
        s, rng = self.store, self.rng
        old = s.instances[i]
        n, x, y = here(old[2])
        for _ in range(tries):
            to = old[2][:2, 3] + rng.uniform(-reach, reach, 2)
            self.d.lay(i, axis, degrees, rng.uniform(0, 360), to, level(n) + UP, sink=0.02)
            a, b = self.space.boxes(s.instances[i][1], s.instances[i][2])
            c = (a.min(0) + b.max(0)) / 2 - (MX, MY, 0)
            if self.space.free(a + (-0.15, -0.15, 0.25), b + (0.15, 0.15, 0), i) and abs(c[0]) < 116 and abs(c[1]) < 72 and not stairs(c[0], c[1], 3):
                self.space.move(i)
                return True
            s.instances[i] = old
        return False

    def furniture(self):
        rng, s = self.rng, self.store
        axis = {"Chair": (90, 0.42), "Armchair": (90, 0.4), "HospitalBed": (0, 0), "Bench": (90, 0.3), "InstrumentCart": (90, 0.9), "Bin": (90, 0.8), "Monitor": (90, 0.4), "VestStand": (90, 0.6), "Plant": (90, 0.8), "ChangingBench": (90, 0.0), "Locker": (90, 0.4), "FilingCabinet": (90, 0.35), "WasteDrum": (90, 0.0)}
        count = 0
        for i in list(self.own):
            name = s.instances[i][1]
            if name not in axis:
                continue
            n, x, y = here(s.instances[i][2])
            degrees, chance = axis[name]
            r = rng.random()
            if r < chance * worse(x):
                count += self.topple(i, (1, 0, 0), degrees * rng.choice((-1, 1)) if name not in ("Locker", "FilingCabinet") else 90, 2.5 if name != "Plant" else 1.5)
            elif name in ("Chair", "Armchair") and r < 0.85:  # Pushed away by who stood up in a hurry.
                self.topple(i, (1, 0, 0), 0, 1.6, 5)
        for x, y in ((66, -45), (55, -45), (104, -66)):  # Beds on their side, on the floor of the infirmary.
            i = min((i for i in self.own if s.instances[i][1] == "HospitalBed"), key=lambda i: np.hypot(s.instances[i][2][0, 3] - MX - x, s.instances[i][2][1, 3] - MY - y))
            self.topple(i, (0, 1, 0), 90, 9, 60)
        return count

    def surfaces(self):
        """The colours of floors, walls and ceilings, that are no longer those of the first day."""
        s = self.store
        for zone in list(s.solids):
            if not (zone.startswith(("Interior piso", "Edificio principal piso")) and zone[-1] in "1234"):
                continue
            for name in WORN:
                for one in s.solids[zone].pop(name, ()):
                    s.solids[zone][f"{name}_worn{int(one[1][:, 0].mean() < MX - 12)}"].append(one)

    # ---------------------------------------------------------------- Above

    def lamps(self):
        rng, s = self.rng, self.store
        p = s.props["PanelLamp"]  # Those that are left give less light, and yellow.
        s.props["PanelLamp floja"] = {**p, "lights": [(q, (1, 0.87, 0.66), power * 0.62, reach, kind) for q, _, power, reach, kind in p["lights"]]}
        for i in self.own:
            zone, name, m, tag = s.instances[i]
            if name == "PanelLamp":
                s.instances[i] = (zone, "PanelLamp floja", m, tag)
            if name not in ("PanelLamp", "BunkerLamp"):
                continue
            n, x, y = here(m)
            bad, r = worse(x), rng.random()
            if r < 0.6 * bad:
                s.instances[i] = (zone, self.d.dead(name), m, tag)
                if name == "PanelLamp" and rng.random() < 0.45 * bad:  # It hangs from one of its ends.
                    a = math.radians(rng.uniform(14, 34))
                    t = np.eye(4)
                    t[0, 0], t[0, 2], t[2, 0], t[2, 2] = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
                    q = m @ np.block([[np.eye(3), np.array([[-3.0], [0], [0]])], [np.zeros((1, 3)), np.ones((1, 1))]]) @ t @ np.block([[np.eye(3), np.array([[3.0], [0], [0]])], [np.zeros((1, 3)), np.ones((1, 1))]])
                    lo, hi = self.space.boxes(name, q)
                    if self.space.free(lo, hi - (0, 0, 0.35), i):
                        s.instances[i] = (zone, self.d.dead(name), q, tag)
                        self.space.move(i)
            elif r < 0.6 * bad + 0.2:
                s.marks.append((f"Abandono piso {n}", "Flicker", m.copy(), {"prop": name}))

    def ceiling(self, n, many):
        """Plates that fell: what is over them can be seen, some wires hang, and they lie broken below."""
        rng, f = self.rng, self.zone(n)
        g, done = f.ghost(), 0
        for _ in range(many * 12):
            if done >= many:
                break
            x, y = rng.uniform(-116, 114), rng.uniform(-72, 72)
            if rng.random() > worse(x) or stairs(x, y, 4):
                continue
            w, h = rng.choice((1.5, 3.0)), rng.choice((1.5, 3.0))
            a, b = f.m[:3, 3] + (x - w, y - h, CLEAR - 0.6), f.m[:3, 3] + (x + w, y + h, CLEAR - 0.02)
            if not self.space.free(a - (0.3, 0.3, 0), b + (0.3, 0.3, 0)):
                continue
            g.box("pit_dark", x - w, y - h, CLEAR - 0.03, x + w, y + h, CLEAR + 0.01)
            for u in np.arange(-w, w + 0.1, 1.5):
                g.box("steel_dark", x + u - 0.06, y - h, CLEAR - 0.09, x + u + 0.06, y + h, CLEAR - 0.02)
            for s in (-h, h):
                g.box("steel_dark", x - w, y + s - 0.06, CLEAR - 0.09, x + w, y + s + 0.06, CLEAR - 0.02)
            for _ in range(rng.integers(1, 4)):
                p, q, l = x + rng.uniform(-w, w) * 0.7, y + rng.uniform(-h, h) * 0.7, rng.uniform(1.2, 5)
                if self.space.free(f.m[:3, 3] + (p - 1, q - 1, CLEAR - l), f.m[:3, 3] + (p + 1, q + 1, CLEAR - 0.1)):
                    g.pipe("rubber", [(p, q, CLEAR), (p + 0.25, q, CLEAR - l * 0.5), (p + rng.uniform(-0.6, 0.6), q + 0.3, CLEAR - l)], 0.06, 5)
            if w == 3 and rng.random() < 0.4:  # One of them still hangs from a side.
                t = math.radians(rng.uniform(50, 80))
                g.mesh("ceiling_worn1" if n in (1, 4) else "ceiling_dark", [(x - w, y - h, CLEAR), (x - w + math.cos(t) * 1.5, y - h, CLEAR - math.sin(t) * 1.5), (x - w + math.cos(t) * 1.5, y - h + 1.5, CLEAR - math.sin(t) * 1.5), (x - w, y - h + 1.5, CLEAR)], [(0, 1, 2, 3), (3, 2, 1, 0)])
            for _ in range(5):
                if self.drop(n, f"Plate{0 if n in (1, 4) else 1}", x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), rng.uniform(0, 360), gap=0):
                    break
            for _ in range(5):
                shapes.chunk(g, rng, ("rubble", "ceiling_dead")[rng.integers(2)], x + rng.uniform(-3, 3), y + rng.uniform(-3, 3), UP, rng.uniform(0.2, 0.55))
            self.space.add(a, b)
            done += 1

    # ---------------------------------------------------------------- Skins

    def dirt(self, n):
        rng, f = self.rng, self.zone(n)
        for i in range(90):
            x, y, r = rng.uniform(-114, 114), rng.uniform(-70, 70), rng.uniform(3, 11)
            if rng.random() > worse(x) or stairs(x, y, r * 1.3):
                continue
            r = min(r, (119 - abs(x)) / 1.35, (74 - abs(y)) / 1.35)
            if r > 1.6:
                shapes.soot(f, x, y, r, UP + 0.028 + 0.0006 * i, "soot" if i % 7 == 0 else "grime", 700 + n * 1000 + i * 4)
        # Dust gathers at the foot of the walls.
        for ax, ay, bx, by in FOOT[n]:
            long, side = math.hypot(bx - ax, by - ay), f.to(ax, ay, 0, math.degrees(math.atan2(by - ay, bx - ax))).ghost()
            m = max(3, round(long / 3.5))
            for q, z in ((1.0, 0.021), (0.55, 0.024)):
                w = [rng.uniform(1.0, 3.4) * q for _ in range(m + 1)]
                pts = [(long * i / m, -0.02, UP + z) for i in range(m + 1)] + [(long * i / m, -w[i], UP + z) for i in range(m + 1)]
                side.mesh("grime", pts, [(m + 1 + i, m + 2 + i, i + 1, i) for i in range(m)])

    def walls(self, n):
        """Damp that ran down, paint that fell and dirt at the foot, only where there is a wall with nothing before it."""
        rng, f = self.rng, self.zone(n)
        o = f.m[:3, 3]
        done = 0
        part = self.space.part(o[2], o[2] + 17)
        faces = [((-119, y), (119, y), yaw) for y, yaw in ((2.5, 180), (17.5, 0), (1.5, 0), (18.5, 180), (-75, 180), (75, 0))]
        faces += [((x, -74), (x, 74), yaw) for x in (-119.99, -120, -88, -75.4, -74.6, -45.8, -44.6, -44.2, -30.4, -29.6, 0.4, -0.4, 14.2, 14.6, 15.4, 15.8, 44.6, 45.4, 59.6, 60.4, 74.6, 75.4, 119.99) for yaw in (90, -90)]
        for i in range(9000):
            if done > 380:
                break
            (ax, ay), (bx, by), yaw = faces[rng.integers(len(faces))]
            t = rng.random()
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if rng.random() > worse(x):
                continue
            w = f.to(x, y, 0, yaw)  # The wall is at +y.
            kind = rng.integers(5)
            if kind < 2:
                a, b = rng.uniform(0.15, 0.7), rng.uniform(2, 9)
                z0, z1 = CLEAR - b, CLEAR - 0.05
            else:
                a, b = rng.uniform(0.8, 4.2), rng.uniform(0.7, 3.4)
                z = rng.uniform(0.3, 14) if kind < 4 else rng.uniform(0.2, 1.6)
                z0, z1 = max(0.02, z - b), min(CLEAR - 0.1, z + b)
            at = lambda u, v, z: (w.m @ np.array([u, v, z, 1]))[:3]
            if not all(part.solid(at(u, 0.12, q)) for u in (-a * 1.3, 0, a * 1.3) for q in (z0 + 0.03, (z0 + z1) / 2, z1 - 0.03)):
                continue
            p, q = at(-a * 1.3, -0.5, z0 + 0.15), at(a * 1.3, -0.03, z1 - 0.15)
            if not part.free(np.minimum(p, q), np.maximum(p, q)):
                continue
            if kind < 2:
                g = w.ghost()
                g.mesh("grime", [(-a, -0.03, z1), (-a * 0.3, -0.03, z0), (a * 0.35, -0.03, z0 + 0.4), (a, -0.03, z1)], [(0, 1, 2, 3)])
            else:
                shapes.stain(w, ("grime", "stained_dark", "rust_run", "grime")[rng.integers(4)] if n != 4 else ("grime", "rust_run")[rng.integers(2)], 0, (z0 + z1) / 2, a * 1.6, (z1 - z0) * 0.8, n * 3000 + i, -0.028 - 0.0001 * done)
            done += 1
        return done


# ------------------------------------------------------------------------------- What tells what happened


def hand(f, words, x, y, z, yaw, size, mat="paint_red"):
    f.to(x, y, 0, yaw).text(mat, words, 0, -0.06, z, size, font="HAND")


def evacuation(v):
    """Floor 1: they were told to leave everything, and it fell from their hands on the way to the door."""
    rng, f = np.random.default_rng(61), v.zone(1)
    drop = v.drop
    for x, y, a, name in ((-9, -48, 0, "BoardEvacuate"), (32, -20, 0, "Stretcher"), (-38, 6.5, 80, "Wheelchair"), (52, 12, 95, "Stretcher"), (-66, 13, 20, "SuitcaseOpen"), (20, -52, 40, "SuitcaseOpen"), (-95, -5.5, 200, "SuitcaseOpen"), (6, 5.4, 10, "RoadBlock")):
        drop(1, name, x, y, a)
    for x0, y0, x1, y1, many in ((-26, -72, 42, -36, 26), (-26, -28, 40, -2, 12), (-84, 3.5, 90, 16.5, 30), (-116, -8, -34, 0, 5), (50, -24, 116, -4, 8), (62, 22, 112, 54, 5), (4, 20, 56, 30, 4)):
        for _ in range(many * 3):
            if many <= 0:
                break
            name = (*clutter.BAGS, "HardHat0", "HardHat1", "HardHat1", "Cone", "BoxOpen", "GasMask")[rng.integers(12)]
            many -= drop(1, name, rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, 360))
        floors.papers(f, rng, x0, y0, x1, y1, 14)
    for x in (-70, -8, 58):  # Arrows to the door, painted in a minute.
        w = f.to(x, 17.5, 0, 0)
        w.text("paint_red", "OUT", 0, -0.06, 5.2, 2.0, font="HAND")
        s = 1 if x < 8 else -1
        g = w.ghost()
        g.beam("paint_red", (-3 * s, -0.05, 4.4), (3 * s, -0.05, 4.4), 0.04, 0.4)
        for e in (-1, 1):
            g.beam("paint_red", (3.1 * s, -0.05, 4.4), (1.7 * s, -0.05, 4.4 + e * 1.1), 0.04, 0.4)


def barricade(v):
    """Floor 2: the guards began to close the corridor, with what there was in their rooms. It was never finished."""
    f, s = v.zone(2), v.store
    lib.load(s, "FilingCabinet", "Locker", "Bench", "MilitaryCrate", "AmmoBox", "Sofa")
    at = level(2) + UP

    def lay(name, x, y, axis, degrees, yaw, z=0.0):
        f.put(name, x, y, UP, 0)
        i = len(s.instances) - 1
        v.d.lay(i, axis, degrees, yaw, (MX + x, MY + y), at + z, sink=0.02)
        a, b = v.space.boxes(name, s.instances[i][2])
        c = (a.min(0) + b.max(0)) / 2  # Its middle, and not its origin, goes there.
        m = s.instances[i][2].copy()
        m[:2, 3] += (MX + x - c[0], MY + y - c[1])
        s.instances[i] = (*s.instances[i][:2], m, "")
        v.space.move(i)

    X = -30
    lay("OfficeDesk", X, 6.2, (1, 0, 0), 90, 90)
    lay("FilingCabinet", X + 0.6, 11.2, (1, 0, 0), 0, 90)
    f.put("Sandbags", X - 4.4, 7.6, UP, 90)
    f.put("Sandbags", X - 6.4, 7.9, UP, 90)
    lay("Locker", X + 4.6, 6.8, (1, 0, 0), 90, 0)
    lay("Locker", X + 7.4, 6.6, (1, 0, 0), 90, 4)
    lay("Bench", X + 11.6, 6.4, (1, 0, 0), 90, 90)
    for x, y, a, name in ((X - 9.6, 4.2, 0, "AmmoBox"), (X - 9.4, 6.4, 25, "AmmoBox"), (X - 10, 9.6, 90, "MilitaryCrate"), (X - 9.2, 13.2, 0, "Helmet"), (X - 8.6, 15.2, 40, "GasMask"), (X + 12, 14.6, 70, "Helmet"), (X + 17, 4.4, 0, "Sandbags"), (X + 27, 4, 0, "Pallet"), (X + 27, 12, 8, "Flare"), (X - 14, 11, 100, "Flare")):
        v.drop(2, name, x, y, a, gap=0)
    g = f.ghost()  # Cases of the shots, behind it.
    rng = np.random.default_rng(5)
    for _ in range(70):
        x, y = X - 12 + rng.normal(0, 3), rng.uniform(3, 17)
        q = g.to(x, y, UP + 0.07, rng.uniform(0, 360))
        q.rod("brass", (-0.16, 0, 0), (0.16, 0, 0), 0.06, sides=6)
    for x, y, yaw, side in ((X - 6, 17.5, 0, 1), (X + 24, 17.5, 0, 1), (X + 20, 2.5, 180, 1)):
        w = f.to(x, y, 6.5, yaw)
        t = np.eye(4)
        t[:3, 0], t[:3, 1], t[:3, 2] = (1, 0, 0), (0, 0, 1), (0, -1, 0)
        v.d.bullets("piso 2", w.m @ t, -3, 0, 9, 0.8, 0.05, 0.5)
    hand(f, "HOLD THE LINE", X - 22, 17.5, 6.4, 0, 1.7)


def looters(v):
    """Later on, others came: they left their sign in the walls and what they ate on the floor."""
    for n, x0, x1, y, yaw, z, r in ((1, 60, 90, 17.5, 0, 7.0, 2.4), (2, 45, 75, 17.5, 0, 7.2, 2.4), (3, -30, 14, 75, 0, 9, 3.0), (3, 70, 110, -75, 180, 9.4, 3.4), (4, -40, 10, 17.5, 0, 7.2, 2.4), (4, -20, 28, 2.5, 180, 7.2, 2.4)):
        f = v.zone(n)
        part = v.space.part(f.m[2, 3], f.m[2, 3] + 17)
        for x in np.arange(x0, x1, 1.5):  # The first place of the wall with nothing before it.
            w = f.to(x, y, 0, yaw)
            at = lambda u, e, q: (w.m @ np.array([u, e, q, 1]))[:3]
            a, b = at(-r, -0.6, z - r * 0.6), at(r, -0.03, z + r)
            if all(part.solid(at(u, 0.12, z + q)) for u in (-r, 0, r) for q in (-r * 0.7, 0, r)) and part.free(np.minimum(a, b), np.maximum(a, b)):
                clutter.eye(w, 0, z, r, y=-0.07)
                if n == 3 and yaw == 180:
                    hand(f, "THEY KNEW", x, y, 4.4, 180, 1.8)
                break
        else:
            print("no wall for the eye", n, x0, y)
    rng = np.random.default_rng(9)
    for n, x0, y0, x1, y1, names, many in (
        (3, -110, -72, 110, -60, ("Cans", "BoxOpen", "Backpack0", "Duffel", "Jerrycan"), 10), (3, -112, -34, 100, -16, ("BoxOpen", "HardHat1", "Cone", "HardHat0"), 12), (3, -80, 20, 10, 50, ("BoxOpen", "HardHat1", "Cans", "Jerrycan"), 9),
        (4, -40, -72, 58, -8, ("BoxOpen", "Pills", "Pills", "GasMask", "HardHat0"), 18), (4, -84, 36, 6, 68, ("BoxOpen", "GasMask", "HardHat1", "Cone"), 9), (4, 64, -28, 116, -6, ("Pills", "BoxOpen"), 4), (4, 20, 20, 116, 48, ("BoxOpen", "Pills", "HardHat0"), 7),
        (2, 48, -70, 116, -8, ("Pills", "Pills", "DripStand", "BoxOpen", "GasMask"), 20), (2, -42, -70, 42, -4, ("Cans", "BoxOpen", "Backpack0", "Helmet", "Duffel"), 14), (2, -84, 20, -4, 70, ("BoxOpen", "Helmet", "Duffel"), 9), (2, 3, 22, 72, 50, ("Cans", "BoxOpen", "Helmet"), 6), (2, 8, 3.5, 90, 16.5, ("Pills", "BoxOpen", "Helmet", "Backpack0"), 7),
    ):
        for _ in range(many * 4):
            if many <= 0:
                break
            many -= v.drop(n, names[rng.integers(len(names))], rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, 360))
    for n, x, y, a in ((2, 70, 9, 80), (2, 88, -14, 30), (1, -20, 12, 95)):
        v.drop(n, "Stretcher", x, y, a)
    v.drop(2, "Wheelchair", 90, -28, 210)


def build(k):
    clutter.props(k.store)
    lib.load(k.store, "Bench", "Chair")
    v = Neglect(k)
    barricade(v)
    v.surfaces()
    v.shelves()
    v.furniture()
    v.lamps()
    for n, many in ((1, 26), (2, 24), (3, 22), (4, 20)):
        v.ceiling(n, many)
    evacuation(v)
    looters(v)
    for n in range(1, 5):
        v.dirt(n)
        v.walls(n)
