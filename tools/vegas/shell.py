"""What all the buildings are made of: floors with rooms, walls with doors and windows, stairs, and how something is put against a wall.

A Shell is a building in the frame of its south west corner, with its front to -y. It is told which rooms, doors and windows it has, and every room
makes its own side of the walls. Lines of wall: "x" runs along x (at that y) and "y" along y (at that x).
"""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import shapes

STOREY = 14  # Of the floors over the ground one, from floor to floor.
SLAB = 1.2
ALL = []  # Every room, for the review: zone, name, frame, height of its floor, box.
WELL = (12, 23)  # Of the room of the stairs.


class Door:
    """leaf None: only the hole. shut: "boards" at its south (or east) side, "inside" at the other one, or "" if it can be opened."""

    def __init__(self, n, axis, line, at, w=5.6, h=9.2, leaf="DoorWood", swing=88, both=False, shut="", trim="wood_dark"):
        self.n, self.axis, self.line, self.at, self.w, self.h, self.leaf, self.swing, self.both, self.shut, self.trim = n, axis, line, at, w, h, leaf, swing, both, shut, trim


class Window:
    """state: 0 whole, 1 broken, 2 without glass, 3 boarded up, 4 blind (dark behind: the floor cannot be entered), 9 only the hole."""

    def __init__(self, n, axis, line, at, w=8, h=6, sill=4, state=1, cols=3, rows=2, frame="steel_white"):
        self.n, self.axis, self.line, self.at, self.w, self.h, self.sill, self.state, self.cols, self.rows, self.frame = n, axis, line, at, w, h, sill, state, cols, rows, frame


class Room:
    def __init__(self, n, name, x0, y0, x1, y1, wall="paper_cream", floor="carpet_wine", ceiling="ceil", lamps=(2, 2), lamp="Downlight", clear=None, skirt="wood_dark", dark=0.35, sides="NESW", dado=None):
        self.n, self.name, self.box, self.wall, self.floor, self.ceiling, self.lamps, self.lamp, self.clear = n, name, (x0, y0, x1, y1), wall, floor, ceiling, lamps, lamp, clear
        self.skirt, self.dark, self.sides, self.dado = skirt, dark, sides, dado


def glazing(k, win, seed):
    """A window in its hole, standing on z = 0 with its outer side to -y."""
    rng = np.random.default_rng(seed)
    w, h, g = win.w, win.h, k.ghost()
    t = 0.32
    for a, b, c, d in ((-w / 2, 0, -w / 2 + t, h), (w / 2 - t, 0, w / 2, h), (-w / 2 + t, 0, w / 2 - t, t), (-w / 2 + t, h - t, w / 2 - t, h)):
        g.box(win.frame, a, -0.28, b, c, 0.28, d)
    a, b = w / win.cols, h / win.rows
    for i in range(1, win.cols):
        g.box(win.frame, i * a - w / 2 - 0.11, -0.16, t, i * a - w / 2 + 0.11, 0.16, h - t)
    for j in range(1, win.rows):
        g.box(win.frame, -w / 2 + t, -0.15, j * b - 0.1, w / 2 - t, 0.15, j * b + 0.1)
    if win.state == 0:
        g.box("glass", -w / 2 + t * 0.6, -0.05, t * 0.6, w / 2 - t * 0.6, 0.05, h - t * 0.6)
    elif win.state == 4:
        g.box("window_dark", -w / 2 + t * 0.6, 0.02, t * 0.6, w / 2 - t * 0.6, 0.12, h - t * 0.6)
    else:
        for i in range(win.cols):
            for j in range(win.rows):
                x0, z0 = -w / 2 + i * a + 0.12, j * b + 0.12
                x1, z1 = x0 + a - 0.24, z0 + b - 0.24
                dice = rng.random()
                if win.state == 1 and dice < 0.4:
                    g.box("glass", x0, -0.05, z0, x1, 0.05, z1)
                    continue
                for cx, cz, sx, sz in ((x0, z0, 1, 1), (x1, z0, -1, 1), (x1, z1, -1, -1), (x0, z1, 1, -1)):
                    if rng.random() < (0.55 if win.state == 1 else 0.3):
                        u, v = rng.uniform(0.25, 0.9) * (x1 - x0), rng.uniform(0.2, 0.75) * (z1 - z0)
                        g.prism("glass", [(cx, cz), (cx + sx * u, cz), (cx + sx * u * 0.35, cz + sz * v * 0.45), (cx, cz + sz * v)], "y", -0.05, 0.05)
    if win.state == 3:
        boards(g, w, h, rng)
    if win.state != 2 or win.sill > 1:
        k.collide(-w / 2, -0.2, 0, w / 2, 0.2, h)


def boards(g, w, h, rng, y=-0.62):
    n = max(3, round(h / 1.6))
    for i in range(n):
        z = 0.15 + (h - 1.0) * i / (n - 1)
        t = math.radians(rng.uniform(-3, 3))
        m = np.eye(4)
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(t), -math.sin(t), math.sin(t), math.cos(t)
        m[2, 3] = z
        g.tilt(m).box("ply" if i % 2 else "wood_old", -w / 2 - 0.7, y - 0.12 - 0.05 * (i % 2), 0, w / 2 + 0.6, y + 0.14, 0.95)


class Shell:
    def __init__(self, k, w, d, floors, skin, thick=1.0, seed=1, inner="paper_white"):
        """floors: height of each floor over the ground, from floor 1, and then that of the roof. skin: material of the front of each
        floor, or one for all, or a function of (floor, side, x along it)."""
        self.k, self.w, self.d, self.z, self.skin, self.t, self.seed = k, w, d, list(floors), skin, thick, seed
        self.rooms, self.doors, self.windows, self.gaps = [], [], [], {}  # gaps: holes in the slab of each floor (x0, y0, x1, y1).
        self.outline = {}  # Of a floor that is not the whole rectangle: x0, y0, x1, y1.
        self.inner = inner
        self.opened = set()  # (floor, side) without a wall: side 0 south, 1 east, 2 north, 3 west.

    # --------------------------------------------------------------- Data

    def room(self, *a, **q):
        self.rooms.append(Room(*a, **q))
        r = self.rooms[-1]
        ALL.append((self.k.zone, r.name, self.k.m, self.level(r.n), r.box))
        return self.rooms[-1]

    def door(self, *a, **q):
        self.doors.append(Door(*a, **q))

    def window(self, *a, **q):
        self.windows.append(Window(*a, **q))

    def row(self, n, axis, line, start, end, count, states=(1, 0, 2, 1, 3), **q):
        """Windows at the same distance from each other."""
        for i in range(count):
            self.window(n, axis, line, start + (end - start) * (i + 0.5) / count, state=states[(i * 7 + n * 3) % len(states)], **q)

    def level(self, n):
        return self.z[n - 1]

    def high(self, n):
        return self.z[n] - self.z[n - 1]

    def at(self, n, x=0, y=0, yaw=0):
        """The frame of a point of a floor."""
        return self.k.to(x, y, self.level(n), yaw)

    def stairwell(self, x, y, first, last, wall="paper_white", name="Escalera", roof=True, turns=None, cut=(), skin="wall_old", closed=False):
        """A room of stairs from one floor to another, or to the roof: its corner is at x, y and it is entered from its south side. turns: how many times the
        stairs go around in the high floors. cut: floors from which one cannot go up, because the flights fell. closed: without a hut on the roof."""
        a, b = WELL
        turns = turns or {}
        up = last + (1 if roof else 0)
        k = self.k
        for n in range(first, last + 1):
            self.room(n, f"{name} {n}", x, y, x + a, y + b, wall, "epoxy_dark", "ceil" if n == last and not roof else None, (1, 1), "WallLamp", self.high(n), "steel_dark", 0.4)
        for n in range(first + 1, up + 1):
            self.gaps.setdefault(n, []).append((x + 0.5, y + 6, x + a - 0.5, y + b - 0.5))
        for n in range(first, up):
            t = turns.get(n, 1)
            rise = self.high(n) / t
            f = k.to(x, y, self.level(n))
            if n in cut:
                rng = np.random.default_rng(n * 7 + int(x))
                w = (a - 1.8) / 2
                parts.stairs(f.to(0.5 + w / 2, 6), w, rise * 0.22, (b - 11.5) * 0.44, "core", rails=(False, False))
                for i in range(4):
                    shapes.slab_piece(f, rng, "core", rng.uniform(2.6, 3.8), 7.6 + i * 1.3, 0.9 + i * 0.75, rng.uniform(3, 4), rng.uniform(2.4, 3.6), 0.8, solid=False)
                debris(f, 1.2, 1.5, a / 2, 5.4, 12, n, "core", (0.5, 1.5))
                for i in range(9):  # Bars of the flights that were there.
                    q = f.to(rng.uniform(1, a - 1), b - 5.4, rise / 2 + rng.uniform(-0.3, 0))
                    q.ghost().rod("rusty", (0, 0, 0), (rng.uniform(-0.6, 0.6), -rng.uniform(1.5, 3.5), -rng.uniform(0, 1.6)), 0.09, sides=5)
                f.box("core", 0.5, b - 5.4, rise / 2 - 0.8, a - 0.5, b - 0.5, rise / 2)
                continue
            for i in range(t):
                q = f.to(0, 0, i * rise)
                if i:
                    q.box("core", 0.5, 0.5, -0.8, a - 0.5, 6, 0)
                flight(q, a, b, rise)
        if roof and not closed:
            z, q = self.z[up - 1], skin
            f = k.to(x, y, z)
            for u, v, holes in (((0, 0.5), (a, 0.5), [(3.2, 8.8, 0, 9)]), ((a - 0.5, 1), (a - 0.5, b), []), ((a, b - 0.5), (0, b - 0.5), []), ((0.5, b - 1), (0.5, 1), [])):
                f.wall(q, u, v, 0, 11, 1, holes)
            f.box("roof_tar", -0.6, -0.6, 11, a + 0.6, b + 0.6, 12)
            parts.frame(f.to(6, 0.5), 5.6, 9, 1, "steel_dark", t=0.35)
            f.put("DoorGrey", 3.55, 0.3, 0, -100, tag="door")
            f.put("WallLamp", 6, b - 1, 8.5, 0)
            self.hut = (x, y, x + a, y + b)

    # --------------------------------------------------------------- Building

    def holes(self, n, axis, line, start, turned):
        out = []
        for q in self.doors + self.windows:
            if (q.n, q.axis) == (n, axis) and abs(q.line - line) < 0.01:
                c = start - q.at if turned else q.at - start
                sill = getattr(q, "sill", 0)
                if getattr(q, "state", 0) == 4:
                    continue
                out.append((c - q.w / 2, c + q.w / 2, sill, sill + q.h))
        return out

    def build(self, roof="roof_tar", parapet=3.0, coping="coping", slabs=True, outer=True):
        k = self.k
        floors = len(self.z) - 1
        for n in range(1, floors + 2):
            x0, y0, x1, y1 = self.outline.get(n, (0, 0, self.w, self.d)) if n <= floors else self.outline.get(floors, (0, 0, self.w, self.d))
            if n > 1:  # What is the roof of a floor that is wider than this one.
                a = self.outline.get(n - 1, (0, 0, self.w, self.d))
                x0, y0, x1, y1 = min(x0, a[0]), min(y0, a[1]), max(x1, a[2]), max(y1, a[3])
            z = self.z[n - 1]
            holes = self.gaps.get(n, [])
            if n == 1:
                parts.plate(k, "slab", x0, y0, x1, y1, z - KERB_DEEP, z, holes)
            elif slabs:
                parts.plate(k, roof if n == floors + 1 else "core", x0, y0, x1, y1, z - SLAB, z, holes)
            if n <= floors and outer:
                self.facade(n)
        if parapet and outer:
            x0, y0, x1, y1 = self.outline.get(floors, (0, 0, self.w, self.d))
            z, t = self.z[-1], self.t
            top = self.skin_of(floors, 0)
            for side, (a, b) in enumerate((((x0 - t, y0 - t / 2), (x1 + t, y0 - t / 2)), ((x1 + t / 2, y0), (x1 + t / 2, y1)), ((x1 + t, y1 + t / 2), (x0 - t, y1 + t / 2)), ((x0 - t / 2, y1), (x0 - t / 2, y0)))):
                if (floors, side) in self.opened:
                    continue
                k.wall(top, a, b, z - SLAB, z + parapet, t)
                k.ghost().wall(coping, a, b, z + parapet, z + parapet + 0.4, t + 0.5)
        for r in self.rooms:
            self.lining(r)
        for i, d in enumerate(self.doors):
            self.put_door(d, i)
        for i, q in enumerate(self.windows):
            self.put_window(q, i)

    def skin_of(self, n, side):
        if callable(self.skin):
            return self.skin(n, side)
        return self.skin if isinstance(self.skin, str) else self.skin[min(n, len(self.skin)) - 1]

    def sides(self, n):
        x0, y0, x1, y1 = self.outline.get(n, (0, 0, self.w, self.d))
        return ("x", y0, (x0, y0), (x1, y0)), ("y", x1, (x1, y0), (x1, y1)), ("x", y1, (x1, y1), (x0, y1)), ("y", x0, (x0, y1), (x0, y0))

    def facade(self, n):
        k, t = self.k, self.t
        z, h = self.level(n), self.high(n)
        low = -KERB_DEEP if n == 1 else -SLAB
        for side, (axis, line, a, b) in enumerate(self.sides(n)):
            if (n, side) in self.opened:
                continue
            turned = a[0] > b[0] or a[1] > b[1]
            start = a[0] if axis == "x" else a[1]
            length = abs(b[0] - a[0]) + abs(b[1] - a[1])
            f = k.to(a[0], a[1], z, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
            grow = t if side % 2 == 0 else 0  # The corners belong to the front and the back.
            f.wall(self.skin_of(n, side), (-grow, -t / 2), (length + grow, -t / 2), low, h - SLAB, t, [(p + grow, q + grow, u, v) for p, q, u, v in self.holes(n, axis, line, start, turned)])

    def lining(self, r):
        n, (x0, y0, x1, y1) = r.n, r.box
        clear = r.clear or self.high(n) - SLAB
        f = self.k.to(0, 0, self.level(n))
        g = f.ghost()
        gaps = self.gaps.get(n, [])
        if r.floor:
            parts.plate(g, r.floor, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, 0, 0.06, gaps)
        if r.ceiling:
            parts.plate(g, r.ceiling, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, clear - 0.2, clear, self.gaps.get(n + 1, []))
        top = clear
        for name, (axis, line, a, b) in zip("SENW", (("x", y0, (x0, y0), (x1, y0)), ("y", x1, (x1, y0), (x1, y1)), ("x", y1, (x1, y1), (x0, y1)), ("y", x0, (x0, y1), (x0, y0)))):
            if name not in r.sides:
                continue
            turned = a[0] > b[0] or a[1] > b[1]
            start = a[0] if axis == "x" else a[1]
            length = abs(b[0] - a[0]) + abs(b[1] - a[1])
            holes = [q for q in self.holes(n, axis, line, start, turned) if q[1] > 0 and q[0] < length]
            e = f.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
            if r.dado:
                e.wall(r.dado, (0, 0.25), (length, 0.25), 0, 3.4, 0.5, [q for q in holes if q[2] < 3.4])
                e.wall(r.wall, (0, 0.25), (length, 0.25), 3.4, top, 0.5, [(p, q, max(u, 3.4), v) for p, q, u, v in holes if v > 3.4])
                e.ghost().wall(r.skirt, (0.5, 0.56), (length - 0.5, 0.56), 3.2, 3.6, 0.14, [(p - 0.5, q - 0.5, 3.2, 3.6) for p, q, u, v in holes if u < 3.6 and v > 3.2])
            else:
                e.wall(r.wall, (0, 0.25), (length, 0.25), 0, top, 0.5, holes)
            if r.skirt:
                e.ghost().wall(r.skirt, (0.5, 0.55), (length - 0.5, 0.55), 0, 0.6, 0.12, [(p - 0.5, q - 0.5, u, v) for p, q, u, v in holes if u == 0])
        rng = np.random.default_rng(int(x0 * 7 + y0 * 3 + n * 11 + self.seed))
        for i in range(r.lamps[0]):
            for j in range(r.lamps[1]):
                x, y = x0 + (x1 - x0) * (i + 0.5) / r.lamps[0], y0 + (y1 - y0) * (j + 0.5) / r.lamps[1]
                off = "Off" if rng.random() < r.dark else ""
                if r.lamp == "WallLamp":
                    f.put("WallLamp" + off, x1 - 0.5, y, min(9.5, clear - 2), -90)
                elif r.ceiling and not any(a - 1 < x < c + 1 and b - 1 < y < d + 1 for a, b, c, d in self.gaps.get(n + 1, [])):
                    f.put(r.lamp + off, x, y, clear - 0.2, 0 if x1 - x0 > y1 - y0 else 90)

    def frame_at(self, n, axis, line, at, sill=0):
        """On the middle of a wall, looking to it from its south or its west: +x goes along the wall and its -y is the south or, in "y", the east."""
        return self.k.to(at, line, self.level(n) + sill) if axis == "x" else self.k.to(line, at, self.level(n) + sill, 90)

    def put_door(self, d, i):
        f = self.frame_at(d.n, d.axis, d.line, d.at)
        edge = self.on_edge(d)
        mid = (-self.t / 2 + 0.25 if d.axis == "x" and edge == "S" or d.axis == "y" and edge == "E" else self.t / 2 - 0.25 if edge else 0)
        if d.axis == "y" and edge == "E":
            mid = -self.t / 2 + 0.25
        thick = 0.5 + self.t if edge else 1.0
        f = f.to(0, mid)
        if d.trim is None:  # Only the hole: another building has the door.
            return
        if d.leaf:
            parts.doorway(f, d.w, d.h, thick, d.leaf, d.swing, d.trim, d.both)
        else:
            parts.frame(f, d.w, d.h, thick, d.trim, t=0.35)
        if d.shut:
            rng = np.random.default_rng(i + 40)
            y = -thick / 2 - 0.3 if d.shut != "inside" else thick / 2 + 0.3
            boards(f.ghost(), d.w, d.h, rng, y)
            f.collide(-d.w / 2, y - 0.3, 0, d.w / 2, y + 0.3, d.h)

    def on_edge(self, q):
        x0, y0, x1, y1 = self.outline.get(q.n, (0, 0, self.w, self.d))
        if q.axis == "x":
            return "S" if abs(q.line - y0) < 0.01 else "N" if abs(q.line - y1) < 0.01 else ""
        return "W" if abs(q.line - x0) < 0.01 else "E" if abs(q.line - x1) < 0.01 else ""

    def put_window(self, q, i):
        if q.state == 9:
            return
        edge = self.on_edge(q)
        f = self.frame_at(q.n, q.axis, q.line, q.at, q.sill)
        yaw = {"S": 0, "N": 180, "E": 0, "W": 180, "": 0}[edge]
        f = f.to(0, 0, 0, yaw)
        if q.state == 4:
            glazing(f.to(0, -self.t - 0.12).ghost(), q, i * 3 + self.seed)
            return
        glazing(f.to(0, -self.t * 0.55), q, i * 3 + self.seed)
        g, t = f.ghost(), self.t
        s = 0.18  # The lining of the hole, that would show the inside of the wall.
        for a, b, c, d in ((-q.w / 2, 0, -q.w / 2 + s, q.h), (q.w / 2 - s, 0, q.w / 2, q.h), (-q.w / 2, 0, q.w / 2, s), (-q.w / 2, q.h - s, q.w / 2, q.h)):
            g.box(q.frame, a, -t - 0.05, b, c, 0.55, d)
        g.box("coping", -q.w / 2 - 0.4, -t - 0.45, -0.35, q.w / 2 + 0.4, -t + 0.1, 0)

    # --------------------------------------------------------------- Furnishing

    def side(self, r, wall, along, off=0.0):
        """The frame of something that has its back at y = 0, against a wall of a room. along: studs from the west or from the south end of it."""
        x0, y0, x1, y1 = r.box
        g = 0.56 + off
        x, y, yaw = {"N": (x0 + along, y1 - g, 0), "S": (x0 + along, y0 + g, 180), "E": (x1 - g, y0 + along, -90), "W": (x0 + g, y0 + along, 90)}[wall]
        return self.k.to(x, y, self.level(r.n) + 0.06, yaw)

    def inside(self, r):
        """The frame of the south west corner of a room, on its floor."""
        return self.k.to(r.box[0], r.box[1], self.level(r.n) + 0.06)

    def named(self, name, n=None):
        return next(r for r in self.rooms if r.name == name and n in (None, r.n))


KERB_DEEP = 1.6


def flight(k, a, b, rise, mat="walk", rail="steel"):
    """Two flights and a landing in a room of a by b: up by the west side, down by the east one."""
    w, run, land = (a - 1.8) / 2, b - 6 - 5.5, 5
    left, right = 0.5 + w / 2, a - 0.5 - w / 2
    half = rise / 2
    parts.stairs(k.to(left, 6), w, half, run, mat, rails=(False, True), rail_mat=rail)
    k.box(mat, 0.5, 6 + run, half - 0.8, a - 0.5, 6 + run + land, half)
    parts.stairs(k.to(right, 6 + run, half, 180), w, half, run, mat, rails=(False, True), rail_mat=rail)


def loot(k, name, x, y, z=0, yaw=0):
    k.put(name, x, y, z, yaw)
    k.mark("Container", x, y, z, yaw, prop=name)


def both(k, mat, points, faces):
    """A thin skin that is seen from its two sides."""
    points, n = list(points), len(points)
    k.ghost().mesh(mat, points + points, list(faces) + [tuple(i + n for i in f[::-1]) for f in faces])


def debris(k, x0, y0, x1, y1, n, seed=0, mat="rubble_sand", size=(0.6, 2.4), z=0):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        s = rng.uniform(*size)
        shapes.chunk(k, rng, mat, rng.uniform(x0, x1), rng.uniform(y0, y1), z, s, solid=False)


def dune(k, x0, y0, x1, y1, high, lean=(0, 1), seed=0, step=None, mat="sand", z=0.0):
    """Sand that the wind left against something. lean: towards which side it goes up."""
    lx, ly = lean
    n = shapes.Noise(seed, (14, 0.5), (5, 0.25))
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2

    def height(x, y):
        u, v = (x - cx) / hx, (y - cy) / hy
        along = u * lx + v * ly  # -1 .. 1, from its foot to the wall
        across = abs(u * ly) + abs(v * lx) if lx * ly == 0 else math.hypot(u, v)
        if lx == ly == 0:
            t = max(0, 1 - math.hypot(u, v))
        else:
            t = max(0, (along + 1) / 2) ** 1.6 * max(0, 1 - across**2.2)
        return max(0, high * t * (1 + 0.45 * n(x + y * 1.7)))

    step = step or max(2.2, min(x1 - x0, y1 - y0) / 5)
    shapes.heap(k, mat, (x0, y0, x1, y1), height, step, seed, 0.12, z)
    k.mark("Sand", cx, cy, z, 0, size=(x1 - x0, y1 - y0, high))


def shutdown(k, w, h, rng, mat="shutter_old"):
    """A roller shutter half way down, in a hole of w by h, that looks to -y."""
    low = h * rng.uniform(0.45, 0.7)
    n = int((h - low) / 0.7)
    for i in range(n):
        z = low + i * (h - low) / n
        k.ghost().box(mat, -w / 2, -0.16, z, w / 2, 0.1, z + (h - low) / n - 0.1)
    k.collide(-w / 2, -0.2, low, w / 2, 0.2, h)


def slope(k, mat, x0, x1, y0, z0, y1, z1, thick=1.2):
    """A slab that goes up or down along y, with a collider that has its same slope: that of a hexa is a whole box."""
    k.ghost().hexa(mat, [(x0, y0, z0 - thick), (x1, y0, z0 - thick), (x1, y1, z1 - thick), (x0, y1, z1 - thick)], [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)])
    a = math.atan2(z1 - z0, y1 - y0)
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    m[:3, 3] = (0, y0, z0)
    k.collide(x0, 0, -thick * math.cos(a), x1, math.hypot(y1 - y0, z1 - z0), 0, m)
