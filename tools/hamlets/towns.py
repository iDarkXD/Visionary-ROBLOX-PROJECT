"""The three small towns: Pine Hollow in the snow, Millbrook among its fields and Copper Palms in the jungle, by the quarry.

Each one is 420 x 320, with its middle at the origin and its main street along x, 32 wide, at z = 0: there the road comes in at the west and goes out at the east.
Copper Palms is turned 90 degrees in the map: its street goes from north to south.
"""

import math

import numpy as np

import buildings as B
import furnish
import homes as H
import nature as N
import ruin as R
import shapes
import skin

NAMES = {"snow": "Pine Hollow", "farm": "Millbrook", "mine": "Copper Palms"}


class Town:
    def __init__(self, k, name, seed):
        self.k, self.name, self.seed = k, name, seed
        self.rng = np.random.default_rng(seed)
        self.taken = [(-212, -20, 212, 20)]  # Where nothing grows.
        self.homes = []

    def lot(self, zone, x, y, yaw, w, d, make, front=9, *a, **o):
        """A building whose front looks to the south turned by yaw, with the middle of its front wall at x, y."""
        k = self.k.of(f"{self.name} - {zone}").to(x, y, 0, yaw)
        h = make(k.to(-w / 2, 0), *a, **o)
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        pts = [(x + u * c - v * s, y + u * s + v * c) for u in (-w / 2 - 3, w / 2 + 3) for v in (-front - 2, d + 3)]
        b = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        self.taken.append(b)
        if h is not None and hasattr(h, "rooms"):
            self.homes.append((zone, h, k.to(-w / 2, 0)))
        return h

    def thing(self, zone, x, y, yaw, make, r=4, *a, **o):
        out = make(self.k.of(f"{self.name} - {zone}").to(x, y, 0, yaw), *a, **o)
        self.taken.append((x - r, y - r, x + r, y + r))
        return out

    def put(self, name, x, y, yaw=0, z=0.0, r=0, scale=1, zone="Calle", loot=False):
        k = self.k.of(f"{self.name} - {zone}")
        k.put(name, x, y, z, yaw, scale, "loot" if loot else None)
        if loot:
            k.mark("Container", x, y, z, yaw, prop=name)
        if r:
            self.taken.append((x - r, y - r, x + r, y + r))

    def fence(self, q, path, *a, **o):
        B.fence(q, path, *a, **o)
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            n = max(1, int(math.dist((x0, y0), (x1, y1)) / 3))
            self.taken += [(x0 + (x1 - x0) * i / n - 1, y0 + (y1 - y0) * i / n - 1, x0 + (x1 - x0) * i / n + 1, y0 + (y1 - y0) * i / n + 1) for i in range(n + 1)]

    def free(self, x, y, r=1.0):
        return not any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in self.taken)

    def grow(self, names, n, zone="Plantas", r=1.0, scale=(0.8, 1.25), box=(-208, -158, 208, 158), keep=0):
        done = 0
        for _ in range(n * 6):
            if done >= n:
                break
            x, y = self.rng.uniform(box[0], box[2]), self.rng.uniform(box[1], box[3])
            if self.free(x, y, r):
                self.put(names[int(self.rng.integers(len(names)))], x, y, self.rng.uniform(0, 360), 0, keep, self.rng.uniform(*scale), zone)
                done += 1

    def edge(self, names, n, zone="Plantas"):
        """Along the walls of the buildings, where nobody treads."""
        for b in self.taken[1:]:
            w, d = b[2] - b[0], b[3] - b[1]
            if w < 16 or d < 16:
                continue
            for _ in range(n):
                s = self.rng.integers(4)
                x, y = (self.rng.uniform(b[0], b[2]), (b[1], b[3])[s % 2]) if s < 2 else ((b[0], b[2])[s % 2], self.rng.uniform(b[1], b[3]))
                if abs(y) > 21 and abs(y) < 158 and abs(x) < 208:
                    self.put(names[int(self.rng.integers(len(names)))], x + self.rng.uniform(-1, 1), y + self.rng.uniform(-1, 1), self.rng.uniform(0, 360), 0, 0, self.rng.uniform(0.7, 1.1), zone)

    def poles(self, xs, y=24, gone=(), arms=1):
        k = self.k.of(f"{self.name} - Postes")
        for i, x in enumerate(xs):
            if i in gone:
                continue
            B.pole(k.to(x, y), 34, arms, (0, 0.8, -0.6)[i % 3])
            self.taken.append((x - 2, y - 2, x + 2, y + 2))
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            if i in gone or i + 1 in gone:
                continue
            B.wires(k, (a, y), (b, y), only=None if i % 3 else (0, 2, 3))


def litter(t, n):
    """Rubbish against the walls, and papers in the street."""
    r = np.random.default_rng(t.seed + 5)
    for b in list(t.taken[1:]):
        if b[2] - b[0] > 26 and b[3] - b[1] > 26 and r.random() < 0.8:  # Beside a building, near its front
            south = b[1] > 0
            x, y = (b[0] - 0.5 if r.random() < 0.5 else b[2] + 0.5), (b[1] + 16 if south else b[3] - 16) + r.uniform(-2, 4)
            if r.random() < 0.95:
                name = ("Trash0", "Trash1", "Trash2", "Planks0", "Planks1", "Bricks0", "Tyres")[int(r.integers(7))]
                if all(not (c[0] - 2 < x < c[2] + 2 and c[1] - 2 < y < c[3] + 2) for c in t.taken[1:] if c is not b):
                    t.put(name, x, y, r.uniform(0, 360), 0, 3, zone="Basura")
    for i in range(n):
        x, y = r.uniform(-200, 200), r.uniform(-22, 22)
        t.put(f"Litter{i % 3}", x, y, r.uniform(0, 360), 0.03, zone="Basura")
    for i in range(n // 3):
        x, y = r.uniform(-195, 195), r.choice([-1, 1]) * r.uniform(12, 18)
        if not any(c[0] - 1 < x < c[2] + 1 and c[1] - 1 < y < c[3] + 1 for c in t.taken[1:]):
            t.put(("Trash1", "Barrel", "Tyres", "Planks2", "Trash0")[i % 5], x, y, r.uniform(0, 360), 0.02, 3, zone="Basura")


def snow(k):
    """Pine Hollow: the shop, the lodge, the chapel, the sawmill and the cabins."""
    t = Town(k, NAMES["snow"], 11)
    N.street(t.k.of(f"{t.name} - Calle"), seed=3, kind="snow")
    f = 29  # From the middle of the street to the porches: their stairs come down before it.
    a = 0.75  # How much snow
    t.lot("Tienda", -165, f + 6, 0, 50, 42, B.store, 9, "GENERAL STORE", "green", 3, 0.35, a)
    t.lot("Taberna", -92, f + 7, 0, 60, 42, B.bar, 10, "THE FROSTY ELK", "log", 2, 0.35, a, wall="plank_wall")
    t.lot("Capilla", -24, f, 0, 34, 58, B.chapel, 6, "white", 4, 0.35, a, hurt=2)
    t.lot("Guardabosques", 34, f + 5, 0, 46, 34, B.office, 8, "RANGER STATION", "brown", 5, 0.3, a, kind="ranger")
    t.lot("Casa 1", 101, f + 5, 0, 44, 32, H.cottage, 8, "blue", 7, 0.35, a, tall=13)
    t.lot("Casa 2", 165, f + 5, 0, 40, 34, H.two_floors, 8, "white", 9, 0.4, a, hurt=2)
    t.lot("Taller", -150, -f - 2, 180, 62, 38, B.garage, 4, "REPAIR & TIRES", "brick_old", 6, 0.35, a, car="Pickup0")
    t.thing("Taller", -96, -30, 0, B.pumps, 12, 2, a)
    t.lot("Clínica", -52, -f - 5, 180, 46, 34, B.office, 8, "CLINIC", "white", 8, 0.35, a, kind="clinic")
    t.lot("Cabaña 1", 4, -f - 6, 180, 34, 26, H.cabin, 8, "log", 3, 0.2, a)
    t.lot("Aserradero", 102, -58, 0, 72, 36, lambda q, s, v: B.sawmill(q, s, v), 6, 5, a)
    t.lot("Cabaña 2", 176, -f - 6, 180, 34, 26, H.cabin, 8, "log_grey", 4, 0.3, a, flip=True, hurt=2)
    t.lot("Cabaña 3", -130, -146, 0, 34, 26, H.cabin, 8, "log", 6, 0.25, a, flip=True)
    t.lot("Cabaña 4", -60, -140, 0, 34, 26, H.cabin, 8, "log_grey", 5, 0.4, a)
    t.lot("Casa 3", 14, -146, 0, 44, 32, H.cottage, 8, "burnt", 10, 0.9, 0.35, hurt=3)
    t.lot("Cabaña 5", 168, 118, 0, 34, 26, H.cabin, 8, "log", 8, 0.3, a)
    t.lot("Cobertizo", -178, 112, 90, 24, 20, H.shack, 5, "shed", 3, 0.4, a, kind="shed")
    t.lot("Cobertizo", 92, 122, 0, 24, 20, H.shack, 5, "shed", 5, 0.4, a, kind="shed")
    t.lot("Letrina", -92, -112, 0, 6.4, 6.4, B.outhouse, 3, 3, a)
    t.thing("Tanque", -110, 122, 20, B.tank, 9, 2, 24, snow=1)
    g = t.k.of(f"{t.name} - Patio del aserradero")
    r = np.random.default_rng(5)
    for x, y, yaw, rows, n in ((66, -84, 0, 4, 6), (66, -104, 4, 3, 6), (134, -88, -3, 4, 6), (112, -112, 2, 3, 5), (160, -100, 90, 3, 5)):
        B.logpile(g.to(x, y, 0, yaw), r, rows, 20, n, snow=a)
        t.taken.append((x - 12, y - 8, x + 12, y + 8))
    for x, y, yaw in ((-117, 88, 0), (16, -84, 0), (-20, 98, 10), (190, 92, 90), (-150, -110, 0)):
        t.put("FirewoodStack", x, y, yaw, r=3)
    t.thing("Pozo", -20, -112, 0, B.well, 4, 0.8)
    q = t.k.of(f"{t.name} - Cercas")
    t.fence(q, [(76, 80), (76, 108), (130, 108), (130, 80)], r, "rail", 0.2)
    t.fence(q, [(138, 88), (138, 104), (204, 104)], r, "rail", 0.15)
    t.fence(q, [(-16, -154), (-16, -104), (44, -104), (44, -154)], r, "rail", 0.35)
    t.fence(q, [(-160, -154), (-160, -112), (-104, -112)], r, "rail", 0.2)
    t.poles([-204, -160 + 24, -58, 7, 68, 134, 202], 23.5, (4,))
    for x, y, yaw, name in ((-120, -9, 84, "Car0"), (48, 10, 96, "Wagon1"), (118, -8, 60, "Pickup0"), (-32, 12, -80, "Car3")):
        t.put(name, x, y, yaw, 0.02, r=9)
        N.drift(t.k.of(f"{t.name} - Nieve"), x + 2, y - 6, 9, 4, 1.8, int(x + 300))
    for i, x in enumerate((-190, -130, -62, 60, 128, 190)):
        t.put("StreetLamp", x, -21.5 if i % 2 else 21.5, 0 if i % 2 else 180, r=1.5) if "StreetLamp" in k.store.props else None
    t.thing("Barricada", 146, 0, 90, R.barricade, 9, 1, 26)
    t.thing("Restos", 62, 126, 0, R.rubble, 10, 0, 0, 9, 6, 2.6, 5)
    t.thing("Campamento", -8, 118, 0, R.camp, 10, 1)
    for x, y, yaw, i in ((-14, 7, 20, 1), (84, -6, 100, 0), (-176, 8, 200, 5), (190, -8, 30, 3)):
        t.put(f"Wreck{i}", x, y, yaw, 0.02, r=8)
    shapes.soot(t.k.of(f"{t.name} - Calle"), -14, 7, 10, 0.06)
    litter(t, 22)
    ways = t.k.of(f"{t.name} - Suelo")
    for path, w in (([(150, -16), (150, -52), (152, -96), (128, -100)], 13), ([(-20, -16), (-26, -60), (-28, -112), (-60, -148)], 11), ([(-28, -112), (-126, -154)], 9), ([(68, 16), (66, 70), (90, 116)], 10), ([(134, 18), (136, 74), (160, 110)], 10), ([(-128, 18), (-128, 96), (-150, 112)], 10)):
        N.strip(ways, "snow_dirty", path, w, 0.02, 1.4, int(path[0][0] + 500))
        for s in (-0.22, 0.22):  # What the cars left
            N.strip(ways, "dirt_dark", [(x + w * s, y) for x, y in path], 1.5, 0.035, 0.35, int(path[0][0] + 700 + s * 9))
    d = t.k.of(f"{t.name} - Nieve")
    r = np.random.default_rng(8)
    for s in (-1, 1):  # What the plough left at the sides of the street
        x = -206
        while x < 200:
            l = r.uniform(6, 15)
            y = s * r.uniform(18.4, 20.4)
            if not any(b[0] - 1 < x + l and b[2] + 1 > x and b[1] < y + 2 and b[3] > y - 2 for b in t.taken[1:]) and r.random() < 0.75:
                N.drift(d, x + l / 2, y, l / 2 + 1.5, r.uniform(1.8, 2.8), r.uniform(0.8, 2.2), int(r.integers(9999)))
            x += l + r.uniform(1, 7)
    for i in range(26):
        x, y, q = r.uniform(-200, 200), r.uniform(-150, 150), r.uniform(4, 9)
        if t.free(x, y, q + 1):
            N.drift(d, x, y, q, q * r.uniform(0.5, 0.9), r.uniform(0.9, 2.0), i + 50)
    for x, y in ((-60, 14), (20, -13), (90, 12), (170, 4), (-180, -8)):
        N.patch(d, "snow_dirty", x, y, r.uniform(5, 9), 0.05, int(x + 900), 0.22, 0.6)
    t.grow(["PineSnow0", "PineSnow1", "PineSnow2"], 64, "Pinos", 4.5, (0.75, 1.2), keep=5)
    t.grow(["Bush0", "Tuft0"], 40, scale=(0.6, 1))
    return t


def farm(k):
    """Millbrook: the diner, the feed store, the sheriff, the school, a petrol station and a farm with its corn."""
    t = Town(k, NAMES["farm"], 23)
    N.street(t.k.of(f"{t.name} - Calle"), seed=7, kind="farm")
    f = 29
    t.lot("Cafetería", -162, f + 5, 0, 64, 32, B.diner, 10, "ROSIE'S DINER", "stucco", 3, 0.4)
    t.lot("Tienda de granos", -90, f + 6, 0, 50, 42, B.store, 9, "FEED & SEED", "barn", 4, 0.4)
    t.lot("Comisaría", -28, f + 5, 0, 46, 34, B.office, 8, "SHERIFF", "brick", 5, 0.35, kind="sheriff")
    t.lot("Casa 1", 34, f + 5, 0, 32, 46, H.long_house, 8, "blue", 2, 0.35)
    t.lot("Gasolinera", -166, -f - 14, 180, 62, 38, B.garage, 4, "GAS & REPAIR", "stucco_blue", 7, 0.4, car="Wagon0")
    t.thing("Gasolinera", -170, -29, 180, B.pumps, 13, 4)
    t.lot("Escuela", -92, -f - 2, 180, 38, 56, B.school, 6, "yellow", 6, 0.45, hurt=2)
    t.lot("Capilla", -36, -f - 1, 180, 34, 58, B.chapel, 6, "white", 9, 0.3)
    t.lot("Casa 2", 24, -f - 5, 180, 44, 32, H.cottage, 8, "pink", 12, 0.4, hurt=1)
    t.lot("Casa 3", 88, -f - 5, 180, 44, 32, H.cottage, 8, "green", 14, 0.6, hurt=3, flip=True)
    t.lot("Casa 4", 156, -f - 5, 180, 40, 34, H.two_floors, 8, "yellow", 16, 0.35, flip=True)
    t.lot("Granja", 100, f + 9, 0, 40, 34, H.two_floors, 8, "white", 20, 0.4, hurt=2)
    t.lot("Granero", 168, f + 9, 0, 48, 64, B.barn, 4, "barn", 3, 0.35)
    t.thing("Silo", 148, 122, 0, B.silo, 10, 8, 40, 3)
    t.thing("Silo", 170, 126, 90, B.silo, 9, 7, 30, 5, "galva")
    t.thing("Molino", 100, 108, 0, B.windmill, 11, 4)
    t.thing("Tanque", -192, 112, 0, B.tank, 9, 5, 30)
    t.lot("Cobertizo", 54, 112, 0, 24, 20, H.shack, 5, "shed", 9, 0.5, kind="shed")
    t.lot("Letrina", 128, 88, 0, 6.4, 6.4, B.outhouse, 3, 5)
    t.lot("Cobertizo", 178, -112, 0, 24, 20, H.shack, 5, "barn", 12, 0.4, kind="shed")
    t.thing("Granero", 128, 66, 20, B.tractor, 7)
    t.thing("Campo", -20, 128, -160, B.tractor, 7, "red_paint")
    r = np.random.default_rng(12)
    corn = t.k.of(f"{t.name} - Maizal")
    for j, y in enumerate(np.arange(98, 154, 4.4)):  # The corn: one gets lost in it
        N.strip(corn, "dirt", [(-168, y), (24, y)], 2.6, 0.02, 0.3, j, 12)
        for x in np.arange(-166, 24, 5.8):
            trod = ((x + 20) / 13) ** 2 + ((y - 126) / 9) ** 2 < 1 or abs(y - 112 - (x + 70) * 0.18) < 2.6 or abs(x + 104) < 3 and y < 140
            if trod or r.random() < 0.08:
                if r.random() < 0.3:
                    corn.put("Corn2", x, y, 0, r.uniform(-8, 8), 1)
                continue
            corn.put(f"Corn{int(r.integers(2))}", x, y, 0, r.uniform(-7, 7), r.uniform(0.9, 1.2))
    t.taken.append((-172, 94, 30, 158))
    q = t.k.of(f"{t.name} - Cercas")
    t.fence(q, [(-174, 92), (-108, 92)], r, "rail", 0.15)
    t.fence(q, [(-100, 92), (30, 92), (30, 158)], r, "rail", 0.2)
    t.fence(q, [(-174, 92), (-174, 158)], r, "rail", 0.12)
    t.fence(q, [(112, 156), (112, 136), (204, 136), (204, 40)], r, "wire", 0.1)
    for a, b, gate in ((2, 46, 24), (66, 110, 88), (136, 178, 156)):
        t.fence(q, [(a, -22.4), (gate - 5, -22.4)], r, "picket", 0.15)
        t.fence(q, [(gate + 5, -22.4), (b, -22.4)], r, "picket", 0.2)
        t.fence(q, [(b, -22.4), (b, -60)], r, "picket", 0.15)
        t.taken.append((a, -23, b, -22))
        B.mailbox(q.to(gate + 6.6, -21, 0, 180), a)
    B.mailbox(q.to(44, 21.4), 2)
    B.mailbox(q.to(110, 21.4), 3)
    t.poles([-204, -126, -58, 4, 62, 134, 200], 23.5, (2,), 1)
    for x, y, yaw, name in ((-104, 9, 92, "Car1"), (62, -9, 70, "Pickup0"), (-8, -10, -94, "Wagon1"), (140, 8, 120, "Car4")):
        t.put(name, x, y, yaw, 0.02, r=9)
    from vehicles import charred
    t.put(charred(k.store, "Car2"), 16, 7, 40, 0.02, r=9)
    shapes.soot(t.k.of(f"{t.name} - Calle"), 16, 7, 11, 0.06)
    t.thing("Barricada", -196, 0, -90, R.barricade, 9, 2, 26)
    for x, y, yaw, i in ((96, 7, 150, 0), (-62, -8, 75, 4), (186, -7, 10, 5), (-150, 6, 100, 2)):
        t.put(f"Wreck{i}", x, y, yaw, 0.02, r=8)
    R.shell(t.k.of(f"{t.name} - Casa quemada").to(-10, -146), 40, 28, 7)
    t.taken.append((-14, -154, 34, -112))
    t.thing("Campamento", 80, -134, 0, R.camp, 10, 5, "tarp_blue")
    litter(t, 26)
    t.put("HayRound", 124, 118, 30, r=4)
    t.put("HayRound", 134, 104, 80, r=4)
    t.put("HayBales", 196, 60, 90, r=5)
    for i, x in enumerate((-196, -128, -60, 66, 120, 190)):
        t.put("StreetLamp", x, -21.5 if i % 2 else 21.5, 0 if i % 2 else 180, r=1.5) if "StreetLamp" in k.store.props else None
    ways = t.k.of(f"{t.name} - Suelo")
    for path, w in (([(134, 16), (134, 60), (120, 90), (130, 128)], 12), ([(168, 16), (168, 36)], 15), ([(-126, 16), (-120, 84), (-104, 96)], 10), ([(-166, -16), (-166, -42)], 34), ([(-64, -16), (-62, -100), (120, -108), (166, -104)], 10), ([(66, 16), (68, 90), (62, 108)], 9)):
        N.strip(ways, "dirt", path, w, 0.03, 1.4, int(path[0][0] + 500))
        N.strip(ways, "lane_gravel", path, w * 0.4, 0.045, 0.8, int(path[0][0] + 900)) if w < 20 else None
    t.grow(["Oak0", "Oak1", "Oak0"], 15, "Árboles", 9, (0.8, 1.25), keep=9)
    t.grow(["Tuft0", "Tuft1", "Tuft2", "Tuft1", "Bush0"], 260, scale=(0.7, 1.3))
    t.edge(["Tuft0", "Tuft1", "Grass0"], 6)
    return t


def mine(k):
    """Copper Palms: where those of the quarry lived."""
    t = Town(k, NAMES["mine"], 37)
    N.street(t.k.of(f"{t.name} - Calle"), seed=9, kind="mine")
    f = 29
    t.lot("Cantina", -160, f + 7, 0, 60, 42, B.bar, 10, "LA CANTINA", "stucco_yellow", 5, 0.4, wall="paper_mustard")
    t.lot("Tienda de la mina", -92, f + 6, 0, 50, 42, B.store, 9, "COMPANY STORE", "stucco_blue", 6, 0.45)
    t.lot("Casa 1", 40, f + 6, 0, 40, 28, H.tin_house, 9, "stucco_pink", 1, 0.4)
    t.lot("Casa 2", 98, f + 6, 0, 40, 28, H.tin_house, 9, "stucco_blue", 2, 0.5, hurt=2, flip=True)
    t.lot("Capilla", 160, f, 0, 34, 58, B.chapel, 6, "adobe", 7, 0.4, hurt=3)
    t.lot("Oficina de minerales", -168, -f - 5, 180, 46, 34, B.office, 8, "ASSAY OFFICE", "brick_old", 4, 0.4, kind="assay")
    t.lot("Barracas", -98, -f - 5, 180, 64, 30, B.bunkhouse, 8, "BUNKHOUSE", "block", 3, 0.45)
    t.lot("Taller", -20, -f - 2, 180, 62, 38, B.garage, 4, "MACHINE SHOP", "block", 8, 0.45, car="Pickup0", flip=True)
    t.lot("Casa 3", 46, -f - 6, 180, 40, 28, H.tin_house, 9, "stucco_yellow", 4, 0.4, flip=True)
    t.lot("Casa 4", 104, -f - 6, 180, 40, 28, H.tin_house, 9, "adobe", 3, 0.5, hurt=1)
    t.lot("Casa 5", 164, -f - 6, 180, 40, 28, H.tin_house, 9, "stucco_pink", 5, 0.6, hurt=3)
    t.lot("Choza 1", 150, 124, 0, 24, 20, H.shack, 5, "shed", 7, 0.5)
    t.lot("Choza 2", 104, 118, 0, 24, 20, H.shack, 5, "barn", 8, 0.5, flip=True)
    t.lot("Choza 3", 62, 128, 0, 24, 20, H.shack, 5, "shed", 11, 0.5)
    t.lot("Choza 4", 150, -124, 180, 24, 20, H.shack, 5, "shed", 14, 0.5)
    t.lot("Choza 5", 92, -104, 180, 24, 20, H.shack, 5, "barn", 15, 0.6, flip=True)
    t.lot("Letrina", 128, 104, 0, 6.4, 6.4, B.outhouse, 3, 7)
    t.thing("Tanque", -26, 122, 0, B.tank, 9, 8, 30)
    r = np.random.default_rng(15)
    sq = t.k.of(f"{t.name} - Mercado")
    N.patch(sq, "dirt_dry", -28, 56, 36, 0.03, 5, 0.18, 0.85)
    for x, y, yaw, c in ((-48, 40, 90, "tarp_blue"), (-48, 60, 82, "cloth_mustard"), (-30, 78, 0, "tarp_green"), (-8, 66, -90, "cloth_red"), (-8, 44, -96, "tarp_blue")):
        t.thing("Mercado", x, y, yaw, B.stall, 8, int(x + y + 200), c)
    t.thing("Mercado", -28, 54, 0, B.well, 5)
    for x, y in ((-34, 40), (-18, 34)):
        t.put("Bench", x, y, r.uniform(-20, 20), r=3)
    w = t.k.of(f"{t.name} - Vía de la mina")  # The rails that came from the quarry
    B.rails(w, (-206, -108), (-40, -108))
    B.rails(w, (-40, -108), (20, -128))
    t.taken += [(-208, -112, -38, -104), (-42, -132, 22, -104)]
    for x, load in ((-170, "ore"), (-163, "ore"), (-156, None), (-84, "ore")):
        B.wagon(w.to(x, -108, 0.28), load)
    B.wagon(w.to(-60, -118, 1.9).tilt(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])), None)
    t.taken.append((-66, -126, -54, -108))
    shapes.heap(w, "rubble", (-140, -142, -98, -114), lambda x, y: max(0, 9 * (1 - ((x + 119) / 20) ** 2 - ((y + 128) / 13) ** 2)), 3, 4, 0.5)
    t.taken.append((-142, -144, -96, -112))
    q = t.k.of(f"{t.name} - Cercas")
    t.fence(q, [(20, 94), (20, 74), (62, 74), (62, 94)], r, "rail", 0.3)
    t.fence(q, [(76, 74), (120, 74)], r, "wire")
    t.fence(q, [(24, -76), (68, -76)], r, "rail", 0.3)
    t.fence(q, [(84, -76), (126, -76)], r, "wire")
    t.poles([-202, -128, -60, 10, 70, 129, 200], 23.5, (5,))
    for x, y, yaw, name in ((-134, -9, 88, "Pickup0"), (8, 9, 100, "Car0"), (72, -9, 76, "Wagon0"), (134, 9, 50, "Car2")):
        t.put(name, x, y, yaw, 0.02, r=9)
    t.thing("Barricada", 186, 0, 90, R.barricade, 9, 3, 26)
    for x, y, yaw, i in ((-44, 8, 160, 1), (100, 8, 80, 3), (-184, 7, 95, 4), (40, -10, 12, 0)):
        t.put(f"Wreck{i}", x, y, yaw, 0.02, r=8)
    shapes.soot(t.k.of(f"{t.name} - Calle"), -44, 8, 10, 0.06)
    R.shell(t.k.of(f"{t.name} - Casa quemada").to(20, -150), 36, 28, 9)
    t.taken.append((16, -158, 60, -118))
    t.thing("Campamento", -160, 122, 0, R.camp, 10, 7)
    litter(t, 26)
    for i, x in enumerate((-196, -128, -58, 70, 130, 196)):
        t.put("StreetLamp", x, -21.5 if i % 2 else 21.5, 0 if i % 2 else 180, r=1.5) if "StreetLamp" in k.store.props else None
    ways = t.k.of(f"{t.name} - Suelo")
    for path, w_ in (([(130, 16), (130, 78), (118, 100), (70, 116)], 10), ([(118, 100), (150, 114)], 8), ([(-124, -16), (-126, -100)], 10), ([(74, -16), (76, -84), (92, -96)], 9), ([(76, -84), (140, -96), (150, -118)], 8), ([(-124, 16), (-126, 96), (-40, 104)], 9), ([(-20, 16), (-20, 36)], 16)):
        N.strip(ways, "dirt_dark", path, w_, 0.02, 1.6, int(path[0][0] + 500))
        N.strip(ways, "dirt", path, w_ * 0.5, 0.035, 0.9, int(path[0][0] + 900))
    v = t.k.of(f"{t.name} - Hiedra")
    i = 0
    for zone, h, q in t.homes:  # The jungle takes the walls
        for side in (0, 1, 2, 3):
            i += 1
            axis, line, a, b = h.sides()[side]
            if side == 0 or t.rng.random() < 0.2 or h.w < 10:
                continue
            long = math.dist(a, b)
            s0 = t.rng.uniform(0, long * 0.45)
            l = min(long - s0, t.rng.uniform(10, 24))
            open_ = [(p - 0.4, u + 0.4) for p, u, z0, z1 in h.holes(1, axis, line, a[0] if axis == "x" else a[1], side in (2, 3), h.base) if z0 < h.base + 1]
            cuts = [(s0, s0 + l)]
            for p, u in open_:  # Not over the doors
                cuts = [c for x0, x1 in cuts for c in ((x0, min(x1, p)), (max(x0, u), x1)) if c[1] - c[0] > 2]
            for x0, x1 in cuts:
                f_ = q.of(f"{t.name} - Hiedra").to(a[0], a[1], 0, (0, 90, 180, -90)[side]).to(x0, 0)
                N.ivy(f_, x1 - x0, h.top - 0.5, i * 7 + int(x0), "ivy", 0.8, -1.0)
    t.grow(["Palm0", "Palm1", "Palm2"], 46, "Palmeras", 4, (0.8, 1.2), keep=4)
    t.grow(["Fern0", "Fern1", "Fern2", "Grass0", "Grass1", "Bush1", "Bush2"], 330, scale=(0.8, 1.6))
    t.edge(["Fern0", "Fern1", "Grass1", "Bush1", "Fern2"], 9)
    return t


def build(k, which="snow"):
    skin.leaves(k.store)
    furnish.props(k.store)
    N.props(k.store)
    R.props(k.store)
    return {"snow": snow, "farm": farm, "mine": mine}[which](k)
