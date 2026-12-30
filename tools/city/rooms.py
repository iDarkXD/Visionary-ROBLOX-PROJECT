"""What is inside of the rooms. Each kind has a recipe that asks a Room for its things; the Room finds where they fit: nothing before a door, nothing tall
before a window, and one can always walk from each door to the others."""

import math
from collections import deque

import numpy as np

import base  # noqa: F401
import hangars
import house
import shapes

YAW = {"N": 0, "S": 180, "E": -90, "W": 90}
HEAVY = {"Sofa", "Chair", "Locker", "FilingCabinet", "VendingMachine", "Bench", "ToolCart", "MilitaryCrate", "WoodenCrate", "AmmoBox", "WeaponCabinet", "WallMedkit"}  # Of the game: they are opened or used.


def litter(k, rng, x0, y0, x1, y1, n, mats=("paper", "paper_old", "goods_white", "card"), z=0.07):
    """Sheets on the floor. Only their upper face."""
    g = k.ghost()
    for i in range(n):
        x, y, a = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, 3.14)
        w, h = rng.uniform(0.3, 0.55), rng.uniform(0.25, 0.4)
        c, s = math.cos(a), math.sin(a)
        zz = z + 0.004 * (i % 6)
        g.mesh(mats[i % len(mats)], [(x + c * u - s * v, y + s * u + c * v, zz) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))], [(0, 1, 2, 3)])


def debris(k, rng, x, y, r, n=9, mats=("ceiling_tile", "rubble", "core")):
    """What fell from the ceiling."""
    g = k.ghost()
    for i in range(n):
        a, q = rng.uniform(0, 6.28), rng.uniform(0, 1) * r
        shapes.chunk(g, rng, mats[i % len(mats)], x + math.cos(a) * q, y + math.sin(a) * q, 0.05, rng.uniform(0.5, 1.7), sink=0.2)


class Room:
    def __init__(self, h, r, seed=1):
        self.h, self.r, self.n = h, r, r["n"]
        self.k = h.floor(self.n)
        self.rng = np.random.default_rng(seed)
        x0, y0, x1, y1 = r["box"]
        self.x0, self.y0, self.x1, self.y1 = x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5
        self.w, self.d = self.x1 - self.x0, self.y1 - self.y0
        self.cx, self.cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.taken, self.keep, self.gates, self.glass = [], [], [], []
        for n, axis, line, c, w, dh, *_ in h.doors:
            if n != self.n:
                continue
            if axis == "x" and line in (y0, y1) and x0 < c < x1:
                s = 1 if line == y0 else -1
                a, b = sorted((line, line + s * 5.2))
                self.keep.append((c - w / 2 - 0.2, a, c + w / 2 + 0.2, b))
                self.gates.append((c, line + s * 2.0))
            elif axis == "y" and line in (x0, x1) and y0 < c < y1:
                s = 1 if line == x0 else -1
                a, b = sorted((line, line + s * 5.2))
                self.keep.append((a, c - w / 2 - 0.2, b, c + w / 2 + 0.2))
                self.gates.append((line + s * 2.0, c))
        for n, axis, line, c, w, wh, sill, state, kind in h.windows:
            if n == self.n:
                if axis == "x" and line in (y0, y1) and x0 < c < x1:
                    self.glass.append(("S" if line == y0 else "N", c - w / 2, c + w / 2, sill))
                elif axis == "y" and line in (x0, x1) and y0 < c < y1:
                    self.glass.append(("W" if line == x0 else "E", c - w / 2, c + w / 2, sill))
        for a, b, c, d in h.holes_in.get(self.n, ()):
            self.taken.append((a - 0.3, b - 0.3, c + 0.3, d + 0.3))
        for a in r.get("free", ()):
            self.keep.append(a)

    # ---------------------------------------------------------------- Places
    def rect(self, name, x, y, yaw, pad=0.0):
        b = house.bounds(self.h.k.store, name)
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        q = [(x + c * u - s * v, y + s * u + c * v) for u in (b[0], b[3]) for v in (b[1], b[4])]
        xs, ys = [p[0] for p in q], [p[1] for p in q]
        return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad

    def fits(self, a, walk=True):
        e = 0.04
        if a[0] < self.x0 - e or a[1] < self.y0 - e or a[2] > self.x1 + e or a[3] > self.y1 + e:
            return False
        for b in (*self.taken, *self.keep):
            if a[0] < b[2] - e and a[2] > b[0] + e and a[1] < b[3] - e and a[3] > b[1] + e:
                return False
        return not walk or self.walk(a)

    def walk(self, extra=None):
        """That each door is joined with the others."""
        if len(self.gates) < 1:
            return True
        nx, ny = max(1, int(self.w)), max(1, int(self.d))
        grid = np.zeros((nx, ny), bool)
        gx, gy = self.w / nx, self.d / ny
        for b in (*self.taken, *((extra,) if extra else ())):
            i0, i1 = int(math.floor((b[0] - 1.3 - self.x0) / gx + 0.5)), int(math.floor((b[2] + 1.3 - self.x0) / gx + 0.5))
            j0, j1 = int(math.floor((b[1] - 1.3 - self.y0) / gy + 0.5)), int(math.floor((b[3] + 1.3 - self.y0) / gy + 0.5))
            grid[max(0, i0):max(0, i1), max(0, j0):max(0, j1)] = True
        cells = [(min(nx - 1, max(0, int((x - self.x0) / gx))), min(ny - 1, max(0, int((y - self.y0) / gy)))) for x, y in self.gates]
        if any(grid[c] for c in cells):
            return False
        goals, seen, todo = set(cells), {cells[0]}, deque(cells[:1])
        goals.discard(cells[0])
        while todo and goals:
            i, j = todo.popleft()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < nx and 0 <= b < ny and (a, b) not in seen and not grid[a, b]:
                    seen.add((a, b))
                    goals.discard((a, b))
                    todo.append((a, b))
        return not goals

    def put(self, name, x, y, yaw=0, z=0.06, pad=0.0, solid=True, walk=True):
        """In the frame of the house. Returns whether it fitted."""
        a = self.rect(name, x, y, yaw, pad)
        if solid and not self.fits(a, walk):
            return False
        if solid:
            self.taken.append(a)
        if name in HEAVY:
            hangars.loot(self.k, name, x, y, z, yaw)
        else:
            self.k.put(name, x, y, z, yaw)
        return True

    def wall(self, name, sides="NSEW", at=None, n=1, z=0.06, flat=False, gap=0.1, corner=False, turn=0):
        """Against a wall: at a fraction of it, or where there is room. flat: it hangs, nothing is taken from the floor. turn: for what looks another way."""
        b = house.bounds(self.h.k.store, name)
        done = 0
        order = list(sides)
        if len(order) > 1 and at is None:
            self.rng.shuffle(order)
        for side in order:
            long = self.w if side in "NS" else self.d
            low = self.x0 if side in "NS" else self.y0
            half = max(-b[0], b[3])
            if long < b[3] - b[0]:
                continue
            spots = [low + long * at] if at is not None else list(np.arange(low + half + gap, low + long - half - gap + 0.01, 1.0)) or [low + long / 2]
            if at is None and not corner:
                q = int(self.rng.integers(len(spots)))
                spots = spots[q:] + spots[:q]
            for s in spots:
                if done >= n:
                    return done
                if any(g == side and s - half < g1 and s + half > g0 and z + b[5] > sill for g, g0, g1, sill in self.glass):
                    continue
                yaw = YAW[side]
                e = -b[4] - 0.02
                x, y = {"N": (s, self.y1 + e), "S": (s, self.y0 - e), "E": (self.x1 + e, s), "W": (self.x0 - e, s)}[side]
                if flat:
                    a = self.rect(name, x, y, yaw)
                    door = any(a[0] < c[2] and a[2] > c[0] and a[1] < c[3] and a[3] > c[1] for c in self.keep)
                    if door or any(a[0] < c[2] and a[2] > c[0] and a[1] < c[3] and a[3] > c[1] for c in self.taken):
                        continue
                    self.taken.append(a)
                    self.k.put(name, x, y, z, yaw) if name not in HEAVY else hangars.loot(self.k, name, x, y, z, yaw)
                    done += 1
                elif self.put(name, x, y, yaw, z):
                    done += 1
        return done

    def centre(self, name, yaw=None, dx=0, dy=0, pad=0.0):
        yaw = yaw if yaw is not None else (0 if self.w >= self.d else 90)
        for r in (0, 1.5, 3, 4.5):
            for a in range(8 if r else 1):
                if self.put(name, self.cx + dx + r * math.cos(a * 0.785), self.cy + dy + r * math.sin(a * 0.785), yaw, pad=pad):
                    return True
        return False

    def loose(self, name, n=1, yaw=None, margin=1.0, tries=14):
        """Anywhere, turned as it fell."""
        done = 0
        for _ in range(n * tries):
            if done >= n:
                break
            x, y = self.rng.uniform(self.x0 + margin, max(self.x0 + margin + 0.1, self.x1 - margin)), self.rng.uniform(self.y0 + margin, max(self.y0 + margin + 0.1, self.y1 - margin))
            done += self.put(name, x, y, self.rng.uniform(0, 360) if yaw is None else yaw + self.rng.uniform(-9, 9))
        return done

    def rows(self, name, px, py, yaw=0, x=(0, 1), y=(0, 1), miss=0.1, shake=4, limit=99):
        """In lines, as desks. px, py: distances; x, y: which part of the room."""
        a, b = self.x0 + self.w * x[0], self.x0 + self.w * x[1]
        c, d = self.y0 + self.d * y[0], self.y0 + self.d * y[1]
        nx, ny = max(1, int((b - a) / px)), max(1, int((d - c) / py))
        done = 0
        for j in range(ny):
            for i in range(nx):
                if self.rng.random() < miss or done >= limit:
                    continue
                u = (a + b) / 2 + (i - (nx - 1) / 2) * px
                v = (c + d) / 2 + (j - (ny - 1) / 2) * py
                done += self.put(name, u, v, yaw + self.rng.uniform(-shake, shake), walk=False if nx * ny > 12 and i % 3 else True)
        return done

    def loot(self, kind, n=1):
        """Where the game can leave things: over the floor, close to a wall."""
        for _ in range(n):
            for _ in range(20):
                x, y = self.rng.uniform(self.x0 + 1.5, self.x1 - 1.5), self.rng.uniform(self.y0 + 1.5, self.y1 - 1.5)
                if not any(b[0] - 0.8 < x < b[2] + 0.8 and b[1] - 0.8 < y < b[3] + 0.8 for b in self.taken):
                    self.k.mark("Loot", x, y, 0.1, 0, kind=kind)
                    break

    def mess(self, papers=6, fallen=0.3):
        a = self.w * self.d
        n = int(papers * min(4, a / 250) + 0.5)
        if n:
            litter(self.k, self.rng, self.x0 + 1, self.y0 + 1, self.x1 - 1, self.y1 - 1, n)
        if self.rng.random() < fallen:
            debris(self.k, self.rng, self.rng.uniform(self.x0 + 2, self.x1 - 2), self.rng.uniform(self.y0 + 2, self.y1 - 2), 2.2)

    def far(self):
        """The wall that is farthest from the doors."""
        if not self.gates:
            return "N"
        x, y = self.gates[0]
        return max("NSEW", key=lambda s: {"N": self.y1 - y, "S": y - self.y0, "E": self.x1 - x, "W": x - self.x0}[s])


# ------------------------------------------------------------------------------- Homes


def living(p):
    side = p.far()
    across = {"N": "S", "S": "N", "E": "W", "W": "E"}[side]
    p.wall("TvStand", side, 0.5) or p.wall("TvStand", "NSEW")
    x, y = {"N": (p.cx, p.cy - 2.5), "S": (p.cx, p.cy + 2.5), "E": (p.cx - 2.5, p.cy), "W": (p.cx + 2.5, p.cy)}[side]
    b = p.rng.integers(3)
    p.put(f"Rug{b}", p.cx, p.cy, 0 if side in "NS" else 90, solid=False)
    if not p.put("Couch", x, y, YAW[across] + p.rng.uniform(-8, 8)):
        p.wall("Couch", "NSEW")
    p.centre("CoffeeTable", dx=0, dy=0)
    p.wall("Bookcase", "NSEW")
    p.wall("Plant", "NSEW", corner=True)
    p.mess(4, 0.35)
    p.loot("home")


def kitchen(p):
    side = p.far()
    p.wall("KitchenRun", side, corner=True) or p.wall("KitchenRun", "NSEW", corner=True)
    p.wall("Stove", side, corner=True) or p.wall("Stove", "NSEW", corner=True)
    p.wall("HomeFridge", side + "NSEW", corner=True)
    if p.w * p.d > 190:
        p.centre("DiningTable")
    p.mess(2, 0.3)
    p.loot("food")


def bedroom(p):
    double = p.w * p.d > 150
    p.wall("Bed2" if double else "Bed1", p.far(), 0.5) or p.wall("Bed2" if double else "Bed1", "NSEW", corner=True) or p.wall("Bed1", "NSEW", corner=True)
    p.wall("Nightstand", "NSEW", corner=True)
    p.wall("Wardrobe", "NSEW", corner=True)
    p.wall("Dresser", "NSEW")
    if p.rng.random() < 0.5:
        p.loose(("SuitcaseOpen", "Suitcase1", "Duffel")[p.rng.integers(3)])
    p.mess(2, 0.3)
    p.loot("home")


def bath(p):
    p.wall("Bathtub", p.far() + "NSEW", corner=True)
    p.wall("Toilet", "NSEW", corner=True)
    p.wall("BathSink", "NSEW", corner=True)
    p.mess(0, 0.2)
    p.loot("medical")


def studio(p):
    """A home of one room."""
    p.wall("KitchenRun", "NSEW", corner=True)
    p.wall("HomeFridge", "NSEW", corner=True)
    p.wall("Bed1", "NSEW", corner=True)
    p.wall("Wardrobe", "NSEW", corner=True)
    p.wall("Couch", "NSEW")
    p.centre("DiningTable")
    p.mess(4, 0.4)
    p.loot("home", 2)


def corridor(p):
    for _ in range(max(1, int(max(p.w, p.d) / 40))):
        if p.rng.random() < 0.5 and min(p.w, p.d) > 7.5:
            p.wall(("Plant", "Suitcase0", "BoxOpen", "Bin")[p.rng.integers(4)], "NSEW")
    p.wall("Extinguisher", "NSEW", z=3.2, flat=True)
    p.mess(8, 0.6)


def lobby(p):
    """Of a block of flats."""
    p.wall("Mailboxes", "EWN", flat=True)
    p.wall("Bench", "NSEW")
    p.wall("Plant", "NSEW", corner=True)
    p.wall("Bin", "NSEW", corner=True)
    p.mess(10, 0.6)
    p.loot("home")


def laundry(p):
    side = "N" if p.w >= p.d else "E"
    p.wall("WasherStack", side, n=int(max(p.w, p.d) / 3.4), corner=True)
    p.wall("Washer", {"N": "S", "E": "W"}[side], n=int(max(p.w, p.d) / 3.6), corner=True)
    p.centre("LaundryTable")
    p.wall("KitchenSink", "NSEW")
    p.mess(3, 0.6)
    p.loot("home")


# ------------------------------------------------------------------------------- Work


def open_office(p):
    p.rows("Cubicle", 11.5, 11.5, 0, (0.04, 0.96), (0.08, 0.92), 0.12, 3)
    p.wall("Copier", "NSEW")
    p.wall("WaterCooler", "NSEW")
    for _ in range(2):
        p.wall("FilingCabinet", "NSEW", corner=True) if p.rng.random() < 0.5 else p.wall("Plant", "NSEW", corner=True)
    p.mess(12, 0.7)
    p.loot("office", 2)


def office(p):
    p.centre("ChiefDesk" if p.w * p.d > 170 else "OfficeDesk")
    p.wall("Bookcase", "NSEW")
    p.wall("FilingCabinet", "NSEW", corner=True)
    p.wall("Plant", "NSEW", corner=True)
    if p.w * p.d > 230:
        p.wall("Couch", "NSEW")
    p.mess(6, 0.35)
    p.loot("office")


def meeting(p):
    if p.centre("MeetingTable"):
        a = p.taken[-1]
        wide = a[2] - a[0] > a[3] - a[1]
        for i in range(4):
            for s in (0, 1):
                t = (i + 0.5) / 4 + p.rng.uniform(-0.04, 0.04)
                far = p.rng.uniform(1.0, 2.2)
                x, y = (a[0] + (a[2] - a[0]) * t, (a[3] + far, a[1] - far)[s]) if wide else ((a[2] + far, a[0] - far)[s], a[1] + (a[3] - a[1]) * t)
                p.put("SwivelChair", x, y, ((0, 180) if wide else (-90, 90))[s] + p.rng.uniform(-40, 40))
    else:
        p.centre("DiningTable")
    p.wall("Whiteboard", "NSEW", z=3, flat=True)
    p.wall("Plant", "NSEW", corner=True)
    p.wall("WaterCooler", "NSEW", corner=True)
    p.mess(6, 0.35)
    p.loot("office")


def breakroom(p):
    p.wall("KitchenRun", p.far() + "NSEW", corner=True)
    p.wall("HomeFridge", "NSEW", corner=True)
    p.wall("VendingMachine", "NSEW", corner=True)
    p.centre("BarrackTable") or p.centre("DiningTable")
    p.wall("Couch", "NSEW")
    p.mess(4, 0.4)
    p.loot("food")


def toilets(p):
    side = p.far()
    n = int((p.w if side in "NS" else p.d) / 4.4)
    for i in range(n):
        p.wall("ToiletStall" if p.rng.random() < 0.6 else "ToiletStallOpen", side, (i + 0.5) / n)
    p.wall("Sinks", "NSEW")
    p.wall("Bin", "NSEW", corner=True)
    p.mess(1, 0.3)


def storage(p):
    for _ in range(max(2, int((p.w + p.d) / 11))):
        p.wall(("SupplyRack", "EvidenceShelf", "GearShelf", "PantryShelf")[p.rng.integers(4)], "NSEW", corner=True)
    p.loose("CratePile")
    p.loose("BoxOpen")
    p.wall("WoodenCrate", "NSEW")
    p.mess(3, 0.4)
    p.loot("supplies", 2)


def server(p):
    p.wall("ServerRack", "N" if p.w > p.d else "E", n=int(max(p.w, p.d) / 3.4), corner=True)
    p.centre("Workstation")
    p.wall("Conduit", "NSEW", z=2.5, flat=True)
    p.mess(3, 0.3)
    p.loot("office")


def hall_office(p):
    """The entrance of a building of offices."""
    p.centre("Reception", 0, dy=p.d * 0.18)
    for s in "EW":
        p.wall("Couch", s)
        p.wall("Plant", s, corner=True)
    p.wall("Bin", "NSEW")
    p.mess(14, 0.8)
    p.loot("office")


# ------------------------------------------------------------------------------- Shops


def store(p):
    """A convenience store: its counter beside the door, the coolers at the back."""
    side = p.far()
    long = p.w if side in "NS" else p.d
    for i in range(int(long / 8.4)):
        p.wall("Cooler", side, corner=True)
    p.wall("CashCounter", "SWEN" if side == "N" else "NSEW")
    yaw = 90 if side in "NS" else 0
    p.rows(f"Gondola{p.rng.integers(3)}", 8.6 if yaw else 17, 17 if yaw else 8.6, yaw, (0.12, 0.88), (0.12, 0.8) if side == "N" else (0.12, 0.88), 0.05, 3)
    for _ in range(3):
        p.wall("WallShelf", "NSEW")
    p.wall("Atm", "NSEW", corner=True)
    p.loose("BoxOpen", 2)
    p.mess(10, 0.8)
    p.loot("food", 3)


def shop(p):
    """Clothes, tools, whatever was sold there."""
    p.wall("CashCounter", "NSEW")
    kind = p.rng.integers(3)
    names = (("ClothesRail", "ClothesRail"), ("Gondola0", "Gondola1"), ("CoffeeTable", "Gondola2"))[kind]
    p.rows(names[0], 13, 9, 0, (0.06, 0.94), (0.2, 0.9), 0.15, 6)
    for _ in range(4):
        p.wall("WallShelf", "NSEW")
    p.loose("BoxOpen", 2)
    p.mess(10, 0.8)
    p.loot(("clothes", "supplies", "home")[kind], 2)


def cafe(p):
    p.wall("CashCounter", p.far() + "NSEW")
    p.wall("Cooler", "NSEW")
    p.rows("DiningTable", 11, 11, 0, (0.05, 0.95), (0.05, 0.8), 0.15, 25)
    p.mess(5, 0.6)
    p.loot("food", 2)


# ------------------------------------------------------------------------------- Health


def waiting(p):
    p.centre("Reception", dy=p.d * 0.2)
    p.wall("Bench", "NSEW", n=3)
    p.wall("VendingMachine", "NSEW", corner=True)
    p.wall("Plant", "NSEW", corner=True)
    p.loose("Wheelchair")
    p.loose("Stretcher")
    p.mess(10, 0.6)
    p.loot("medical")


def exam(p):
    p.wall("HospitalBed", p.far() + "NSEW")
    p.wall("MedShelf", "NSEW", corner=True)
    p.wall("OfficeDesk", "NSEW")
    p.loose("InstrumentCart")
    p.wall("WallMedkit", "NSEW", z=3.6, flat=True)
    p.mess(4, 0.3)
    p.loot("medical")


def ward(p):
    a, b = ("N", "S") if p.w >= p.d else ("E", "W")
    long = max(p.w, p.d)
    n = int(long / 9.5)
    for i in range(n):
        for s in (a, b):
            if p.wall("HospitalBed", s, (i + 0.5) / n) and p.rng.random() < 0.6:
                p.wall(("Monitor", "DripStand", "Nightstand")[p.rng.integers(3)], s, min(0.97, (i + 0.93) / n))
    p.mess(5, 0.5)
    p.loot("medical", 2)


def surgery(p):
    p.centre("OperatingTable")
    p.k.put("SurgeryLamp", p.cx, p.cy, p.h.clear(p.n))
    p.loose("InstrumentCart", 2)
    p.wall("Monitor", "NSEW")
    p.wall("OxygenTanks", "NSEW", corner=True)
    p.wall("SteelCounter", "NSEW")
    p.wall("MedShelf", "NSEW")
    p.mess(3, 0.3)
    p.loot("medical", 2)


def pharmacy(p):
    p.wall("MedShelf", "NSEW", n=max(2, int((p.w + p.d) / 9)), corner=True)
    p.wall("MedkitShelf", "NSEW")
    p.centre("CashCounter")
    p.mess(6, 0.4)
    p.loot("medical", 3)


def lab(p):
    p.rows("LabBench", 13, 9, 0, (0.05, 0.95), (0.15, 0.9), 0.05, 0)
    for _ in range(2):
        p.wall("FumeHood", "NSEW")
    p.wall("MedShelf", "NSEW")
    p.wall("Fridge", "NSEW", corner=True)
    p.mess(8, 0.5)
    p.loot("medical", 2)


# ------------------------------------------------------------------------------- School


def classroom(p):
    side = "N" if p.w >= p.d else "E"
    p.wall("Blackboard", side, 0.5, z=3, flat=True)
    if side == "N":
        p.put("OfficeDesk", p.cx, p.y1 - 5, 0)
        p.rows("SchoolDesk", 5.4, 6.4, 180, (0.04, 0.96), (0.04, 0.72), 0.15, 9)
    else:
        p.put("OfficeDesk", p.x1 - 5, p.cy, -90)
        p.rows("SchoolDesk", 6.4, 5.4, 90, (0.04, 0.72), (0.04, 0.96), 0.15, 9)
    p.wall("Bookcase", "NSEW")
    p.mess(12, 0.5)
    p.loot("school")


def books(p):
    yaw = 0 if p.w >= p.d else 90
    p.rows("Bookcase", 7.5 if not yaw else 9, 9 if not yaw else 7.5, yaw, (0.3, 0.96), (0.1, 0.9), 0.08, 2)
    p.wall("Bookcase", "NSEW", n=5)
    p.loose("DiningTable", 2)
    p.mess(16, 0.5)
    p.loot("school", 2)


# ------------------------------------------------------------------------------- Those who lived there afterwards


def refuge(p):
    """Survivors shut themselves in here."""
    p.loose("CotField", 3)
    p.loose("Suitcase0")
    p.loose("Backpack0", 2)
    p.loose("Cans", 2)
    p.loose("CratePile")
    p.wall("WoodenCrate", "NSEW")
    for _ in range(2):
        x, y = p.rng.uniform(p.x0 + 2, p.x1 - 2), p.rng.uniform(p.y0 + 2, p.y1 - 2)
        p.put("Candle", x, y, 0)
    p.wall("MilitaryCrate", "NSEW", corner=True)
    p.mess(6, 0.4)
    p.loot("survivor", 3)


def empty(p):
    p.mess(8, 0.9)
    p.loose("BoxOpen")
    p.loot("supplies")


RECIPES = {f.__name__: f for f in (living, kitchen, bedroom, bath, studio, corridor, lobby, laundry, open_office, office, meeting, breakroom, toilets, storage, server, hall_office, store, shop, cafe, waiting, exam, ward, surgery, pharmacy, lab, classroom, books, refuge, empty)}


def furnish(h, r, seed):
    """For House.build(): the rooms whose kind has no recipe are furnished by their building."""
    if r["kind"] in RECIPES:
        RECIPES[r["kind"]](Room(h, r, seed))
