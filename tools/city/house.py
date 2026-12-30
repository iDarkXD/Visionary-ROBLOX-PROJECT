"""How a building of the city is made: its floors, its walls with their holes, its front, its stairs and its rooms.

A House is written in its own frame: its south west corner is 0, 0 and its front looks to the south. Rooms, doors and windows are lists, and
build() makes all from them; what happened to it afterwards is in bite.py. Each floor is a zone of its own, for the game to load only the near ones.
"""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import shapes

SLAB = 1.2  # Thickness of a floor.
OUT = 1.0  # And of the outer skin, that is outside of the lines of the plan. The rooms make the inner one.
_bounds = {}
ALL = []  # Every house that was made, for check.py.


def bounds(store, name):
    """x0, y0, z0, x1, y1, z1 of a prop, and how much of it stands on the floor."""
    if name not in _bounds:
        p = store.props[name]
        pts = [g[1] for group in p["solids"].values() for g in group]
        pts += [np.array([v.co[:] for v in m.vertices]) for _, m in p.get("meshes", ())]
        q = np.vstack(pts)
        _bounds[name] = (*q.min(0), *q.max(0))
    return _bounds[name]


class House:
    def __init__(self, k, name, x, y, yaw, w, d, storeys, skin="stucco_cream", inner="paper_wall", seed=1, floor0=0.7):
        self.k, self.name, self.w, self.d = k.to(x, y, 0, yaw), name, w, d
        self.at, self.yaw = (x, y), yaw
        self.storeys, self.skin, self.inner, self.seed = list(storeys), skin, inner, seed
        self.z = [floor0]
        for s in storeys:
            self.z.append(self.z[-1] + s)
        self.doors, self.windows, self.rooms, self.holes_in, self.stairs = [], [], [], {}, []
        self.rng = np.random.default_rng(seed)
        self.skins = {}  # floor: another material
        self.no_skin = set()  # (floor, side)
        self.roof_mat = "roof_tar"
        self.parapet = 2.6
        self.same = {}  # floor: the one that it repeats, with its same windows and furniture. Their blocks are then the same mesh.
        self.footing, self.capped, self.over = True, False, []  # For a tower in parts: whether it goes to the ground, has another part on top, and where.
        self.blind, self.blind_glass = [], "glass_tower"  # Windows of floors that are shut: (floor, side, c, w, h, sill)
        self.trim = "boards_dark"  # Of its doors.
        ALL.append(self)
        self.lit = 0.35  # How many of its lamps still work.

    @property
    def n(self):
        return len(self.storeys)

    @property
    def top(self):
        return self.z[-1]

    def like(self, n):
        return self.same.get(n, n)

    def zone(self, n):
        return f"{self.name} P{n + 1}" if n >= 0 else f"{self.name} S{-n}"

    def floor(self, n):
        """A kit on that floor."""
        return self.k.of(self.zone(n)).to(0, 0, self.z[n])

    def clear(self, n):
        return self.storeys[n] - SLAB - 0.5

    # ------------------------------------------------------------ What there is

    def door(self, n, axis, line, c, w=5.6, h=9.2, leaf="DoorWood", swing=88, both=False):
        self.doors.append((n, axis, line, c, w, h, leaf, swing, both))

    def open(self, n, axis, line, c, w=8, h=10):
        """A way without a door."""
        self.doors.append((n, axis, line, c, w, h, None, 0, False))

    def window(self, n, side, c, w=6, h=6, sill=3.2, state=None, kind="sash"):
        axis, line = {"S": ("x", 0), "N": ("x", self.d), "W": ("y", 0), "E": ("y", self.w)}[side]
        if state is None:
            state = int(np.random.default_rng([self.seed, self.like(n) + 5, ord(side), int(c * 10)]).choice([0, 1, 1, 2, 2, 3], 1)[0])
        self.windows.append((n, axis, line, c, w, h, sill, state, kind))

    def row(self, floors, side, first, pitch, count=None, w=6, h=6, sill=3.2, kind="sash", skip=()):
        """Windows at the same distance, where there is no door."""
        long = self.w if side in "SN" else self.d
        axis, line = {"S": ("x", 0), "N": ("x", self.d), "W": ("y", 0), "E": ("y", self.w)}[side]
        count = count or int((long - 2 * first) / pitch + 1.01)
        for n in floors:
            for i in range(count):
                c = first + i * pitch
                if i in skip or c + w / 2 > long - 0.8:
                    continue
                if any(m == n and a == axis and l == line and abs(q - c) < (u + w) / 2 + 0.8 for m, a, l, q, u, *_ in self.doors):
                    continue
                if any(m == n and a == axis and l == line and abs(q - c) < (u + w) / 2 + 0.3 for m, a, l, q, u, *_ in self.windows):
                    continue
                self.window(n, side, c, w, h, sill, kind=kind)

    def room(self, n, kind, x0, y0, x1, y1, wall=None, floor="vinyl", ceiling="ceiling_tile", lamps=None, **more):
        self.rooms.append(dict(n=n, kind=kind, box=(x0, y0, x1, y1), wall=wall or self.inner, floor=floor, ceiling=ceiling, lamps=lamps, **more))

    def hole(self, n, x0, y0, x1, y1):
        """In the floor of n: n = 1 is what is over the ground floor."""
        self.holes_in.setdefault(n, []).append((x0, y0, x1, y1))

    def stair(self, x0, y0, x1, y1, first, last, mat="smooth", wall="plaster_worn", blocked=()):
        """Two flights for each floor in a box at least 14 by 21, that begin beside y0. first, last: floors that it joins; last can be the roof.
        blocked: floors whose way out is shut by rubble."""
        self.stairs.append((x0, y0, x1, y1, first, last, mat, wall, blocked))
        for n in range(first + 1, last + 1):
            self.hole(n, x0 + 0.5, y0 + 7, x1 - 0.5, y1 - 0.5)

    # ------------------------------------------------------------ Building

    def openings(self, n, axis, line, start, turned, length):
        out = []
        for m, a, l, c, w, h, *_ in self.doors:
            if (m, a, l) == (n, axis, line):
                q = start - c if turned else c - start
                out.append((q - w / 2, q + w / 2, 0, h))
        for m, a, l, c, w, h, sill, *_ in self.windows:
            if (m, a, l) == (n, axis, line):
                q = start - c if turned else c - start
                out.append((q - w / 2, q + w / 2, sill, sill + h))
        return [q for q in out if q[1] > 0.01 and q[0] < length - 0.01]

    def sides(self):
        w, d = self.w, self.d
        return (("S", "x", 0, (0, 0), (w, 0)), ("E", "y", w, (w, 0), (w, d)), ("N", "x", d, (w, d), (0, d)), ("W", "y", 0, (0, d), (0, 0)))

    def front(self, side, n=0):
        """A frame on a side: x along it to the right as seen from outside... from its left end, outside is -y, z from the floor of n."""
        _, axis, line, a, b = next(s for s in self.sides() if s[0] == side)
        return self.k.of(self.zone(n)).to(a[0], a[1], self.z[n], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))

    def along(self, side, c):
        """From the coordinate of a door or window to the x of front()."""
        return {"S": c, "E": c, "N": self.w - c, "W": self.d - c}[side]

    def build(self, furnish=None):
        self.slabs()
        self.skin_walls()
        for r in self.rooms:
            self.make_room(r)
        for s in self.stairs:
            self.make_stair(*s)
        self.hang_doors()
        if furnish:
            for r in self.rooms:
                furnish(self, r, [self.seed, self.like(r["n"]) + 5, int(r["box"][0] * 10) + 9000, int(r["box"][1] * 10) + 9000])
        return self

    def slabs(self):
        w, d = self.w, self.d
        k = self.floor(0)
        if self.footing:
            k.box("office_grey", -OUT, -OUT, -self.z[0] - 1 if self.z[0] > 0 else -1.5, w + OUT, d + OUT, 0)
        for n in range(1, self.n + 1):
            f = self.k.of(self.zone(min(n, self.n - 1))).to(0, 0, self.z[n])
            parts.plate(f, "office_grey", 0, 0, w, d, -SLAB, 0, self.holes_in.get(n, ()))
        if self.roof_mat:
            f = self.k.of(self.zone(self.n - 1)).to(0, 0, self.z[self.n])
            parts.plate(f.ghost(), self.roof_mat, 0, 0, w, d, 0, 0.1, [*self.holes_in.get(self.n, ()), *self.over])

    def skin_walls(self):
        for side, axis, line, a, b in self.sides():
            turned = side in "NW"
            start = a[0] if axis == "x" else a[1]
            length = math.dist(a, b)
            for n in range(self.n):
                if (n, side) in self.no_skin:
                    continue
                f = self.front(side, n)
                h = [(p + OUT, q + OUT, s, t) for p, q, s, t in self.openings(n, axis, line, start, turned, length)]
                high = self.storeys[n] + (self.parapet if n == self.n - 1 else 0)
                f.to(-OUT, 0, 0).wall(self.skins.get(n, self.skin), (0, -OUT / 2), (length + OUT, -OUT / 2), 0, high, OUT, h)
            for m, where, c, w, h, sill in self.blind:
                if where == side:
                    f = self.front(side, m).to(self.along(side, c), -OUT, sill).ghost()
                    f.box(self.blind_glass, -w / 2, -0.12, 0, w / 2, 0.1, h)
                    f.box("mullion_dark", -0.11, -0.22, 0, 0.11, 0, h)
                    f.box("mullion_dark", -w / 2, -0.22, -0.2, w / 2, 0, 0.1)
            for m, ax, l, c, w, h, sill, state, kind in self.windows:
                if (ax, l) == (axis, line) and kind != "none":
                    f = self.front(side, m).to(self.along(side, c), -0.45, sill)
                    pane(f, w, h, state, int(c * 3 + self.like(m) * 50 + l * 7 + self.seed + 500), kind)

    def make_room(self, r):
        n, (x0, y0, x1, y1) = r["n"], r["box"]
        k = self.floor(n)
        g = k.ghost()
        clear = r.get("clear") or self.clear(n)
        up = [h for h in self.holes_in.get(n + 1, ())]
        down = [h for h in self.holes_in.get(n, ())]
        if r["floor"]:
            parts.plate(g, r["floor"], x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4, 0, 0.06, down)
        if r["ceiling"]:
            parts.plate(g, r["ceiling"], x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4, clear, clear + 0.2, up)
        for axis, line, a, b in (("x", y0, (x0, y0), (x1, y0)), ("y", x1, (x1, y0), (x1, y1)), ("x", y1, (x1, y1), (x0, y1)), ("y", x0, (x0, y1), (x0, y0))):
            turned = a[0] > b[0] or a[1] > b[1]
            start = a[0] if axis == "x" else a[1]
            length = math.dist(a, b)
            h = self.openings(n, axis, line, start, turned, length)
            f = k.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
            high = min(self.storeys[n] - SLAB, clear + 0.2) if r["ceiling"] else self.storeys[n] - SLAB
            f.wall(r["wall"], (0, 0.25), (length, 0.25), 0, high, 0.5, h)
            if r.get("base"):
                f.wall(r["base"], (0.5, 0.56), (length - 0.5, 0.56), 0, r.get("base_high", 0.7), 0.12, [(p - 0.5, q - 0.5, s, t) for p, q, s, t in h if s < 1], solid=False)
        lamps = r["lamps"]
        if lamps is None:
            lamps = (max(1, round((x1 - x0) / 16)), max(1, round((y1 - y0) / 16)))
        rng = np.random.default_rng(int(x0 * 7 + y0 * 3 + self.like(n) * 11 + self.seed + 500))
        if r["ceiling"]:
            for i in range(lamps[0]):
                for j in range(lamps[1]):
                    x, y = x0 + (x1 - x0) * (i + 0.5) / lamps[0], y0 + (y1 - y0) * (j + 0.5) / lamps[1]
                    if any(p - 2 < x < s + 2 and q - 2 < y < t + 2 for p, q, s, t in up):
                        continue
                    k.put("PanelLamp" if rng.random() < r.get("lit", self.lit) else "PanelLampOff", x, y, clear, 0 if x1 - x0 > y1 - y0 else 90)

    def hang_doors(self):
        for n, axis, line, c, w, h, leaf, swing, both in self.doors:
            k = self.floor(n)
            edge = line in ((0, self.d) if axis == "x" else (0, self.w))
            thick, off = (1.5, 0.25 if line == 0 else -0.25) if edge else (1.0, 0)
            f = k.to(c, line - off, 0, 0) if axis == "x" else k.to(line - off, c, 0, 90)
            if leaf is None:
                parts.frame(f, w, h, thick, self.trim, t=0.3, out=0.08)
            elif leaf == "none":
                pass
            else:
                parts.frame(f, w, h, thick, "steel_dark" if edge else self.trim, t=0.35, out=0.12)
                inner, count = w - 0.7, 2 if both else 1
                s = inner / count / 5.0
                for i in range(count):
                    f.put(leaf, -inner / 2 if i == 0 else inner / 2, 0, 0, swing if i == 0 else 180 - swing, 1 if abs(s - 1) < 0.04 else s, tag="door")
                    f.mark("Door", -inner / 2 if i == 0 else inner / 2, 0, 0, 0 if i == 0 else 180, width=inner / count, height=h - 0.4)

    def make_stair(self, x0, y0, x1, y1, first, last, mat, wall, blocked):
        w = (x1 - x0 - 1.8) / 2
        for n in range(first, last + 1):
            on_roof = n == self.n
            if on_roof and self.capped:
                continue
            high = self.storeys[n] if not on_roof else 10.5
            k = self.k.of(self.zone(min(n, self.n - 1))).to(0, 0, self.z[n])
            for axis, line, a, b in (("x", y0, (x0, y0), (x1, y0)), ("y", x1, (x1, y0), (x1, y1)), ("x", y1, (x1, y1), (x0, y1)), ("y", x0, (x0, y1), (x0, y0))):
                turned = a[0] > b[0] or a[1] > b[1]
                start = a[0] if axis == "x" else a[1]
                length = math.dist(a, b)
                h = self.openings(n, axis, line, start, turned, length)
                f = k.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
                f.wall(wall, (0, 0.25), (length, 0.25), 0 if n == first else -SLAB, high - (SLAB if n == last else 0), 0.5, h)
                if on_roof:  # The house over the roof, from outside
                    f.wall(self.skin, (-0.8, -0.4), (length + 0.8, -0.4), 0, high, 0.8, [(p + 0.8, q + 0.8, s, t) for p, q, s, t in h])
            g = k.ghost()
            g.box("smooth", x0 + 0.5, y0 + 0.5, 0, x1 - 0.5, y0 + 7, 0.06)
            if on_roof:
                k.box("office_grey", x0 - 1.4, y0 - 1.4, high, x1 + 1.4, y1 + 1.4, high + 0.8)
                k.put("BunkerLamp", (x0 + x1) / 2, y1 - 0.5, 8)
            if n < last:
                rise = self.storeys[n]
                run = y1 - 0.5 - 6 - (y0 + 7)
                half = rise / 2
                parts.stairs(k.to(x0 + 0.5 + w / 2, y0 + 7, 0), w, half, run, mat, rails=(False, True))
                parts.stairs(k.to(x1 - 0.5 - w / 2, y0 + 7 + run, half, 180), w, half, run, mat, rails=(False, True))
                k.box(mat, x0 + 0.5, y0 + 7 + run, half - 1.0, x1 - 0.5, y1 - 0.5, half)
                k.collide((x0 + x1) / 2 - 0.3, y0 + 7, half, (x0 + x1) / 2 + 0.3, y0 + 7 + run, half + 3)
                k.of(self.zone(0)).text("paint_black", str(n + 1), x0 + 0.52, y0 + 3.5, 6.5, 2.2, 90)
                if n % 2 == 0 or self.n < 6:
                    k.put("BunkerLamp", (x0 + x1) / 2, y1 - 0.5, half + 6.5)
            else:  # The rail at the end of the hole
                m = (x0 + x1) / 2
                parts.rail(k, [(x0 + 0.5, y0 + 7), (m, y0 + 7)], 0, 3.6)
            if n in blocked:
                rng = np.random.default_rng(self.seed)
                for m, a, l, c, dw, *_ in self.doors:
                    if m == n and ((a == "x" and l in (y0, y1) and x0 < c < x1) or (a == "y" and l in (x0, x1) and y0 < c < y1)):
                        ux, uy = {("x", y0): (0, -1), ("x", y1): (0, 1), ("y", x0): (-1, 0), ("y", x1): (1, 0)}[(a, l)]
                        px, py = (c, l) if a == "x" else (l, c)
                        blockage(k, rng, px + ux * 2.4, py + uy * 2.4, dw + 1, high - 3)


def corridor_floor(h, n, y0, y1, front, back, floor="carpet_wine", wall="paper_rose", kind="corridor", leaf="DoorWood", trim=0):
    """A corridor along the building from y0 to y1, with rooms at both sides. front, back: lists of (kind, width or 0 for what is left, more); a kind
    "stair" leaves that place for the stairs, "flat" is a home and None takes it from nobody. Returns where each one begins."""
    h.room(n, kind, 0, y0, h.w, y1, floor=floor, wall=wall)
    places = []
    for side, row in (("S", front), ("N", back)):
        left = h.w - sum(r[1] for r in row)
        many = sum(1 for r in row if not r[1])
        x = 0
        for r in row:
            w = r[1] or left / many
            more = dict(r[2]) if len(r) > 2 else {}
            a, b = (0, y0) if side == "S" else (y1, h.d)
            line = y0 if side == "S" else y1
            places.append((side, r[0], x, x + w))
            if r[0] == "stair":
                h.door(n, "x", line, x + w / 2, leaf="DoorGrey")
            elif r[0] == "flat":
                flat(h, n, x, w, side, a, b)
            elif r[0]:
                dx = more.pop("door", 0.5)
                h.door(n, "x", line, x + w * dx, leaf=more.pop("leaf", leaf))
                h.room(n, r[0], x, a, x + w, b, **more)
            x += w
    return places


def flat(h, n, x, w, side, a, b):
    """A home: its hall is the kitchen, then the living room with its windows; at the other side the bathroom and the bedroom."""
    flip = (int(x) // 7 + (side == "N")) % 2
    s = 1 if side == "N" else -1  # Away from the corridor
    at = a if side == "N" else b
    d = b - a
    v = lambda t: at + s * d * t
    m = x + w * (0.45 if flip else 0.55)
    (l0, l1), (r0, r1) = ((x, m), (m, x + w)) if not flip else ((m, x + w), (x, m))
    wall = ("paper_wall", "paper_blue", "paper_green", "paper_rose", "paper_white")[(int(x) + h.like(n) * 3 + h.seed) % 5]

    def room(kind, x0, x1, t0, t1, floor, w=wall, **more):
        p, q = sorted((v(t0), v(t1)))
        h.room(n, kind, x0, p, x1, q, floor=floor, wall=w, **more)

    k = 0.42
    h.door(n, "x", at, (l0 + l1) / 2)
    room("kitchen", l0, l1, 0, k, "vinyl")
    h.open(n, "x", v(k), (l0 + l1) / 2, min(9, l1 - l0 - 3), 10)
    room("living", l0, l1, k, 1, "boards")
    room("bath", r0, r1, 0, 0.36, "tile_floor", "tile_old")
    h.door(n, "y", m, v(0.2))
    room("bedroom", r0, r1, 0.36, 1, "boards")
    h.door(n, "y", m, v(0.56))


def blockage(k, rng, x, y, r, high):
    """What fell from the ceiling shuts the way."""
    g = k.ghost()
    for i in range(12):
        t = i / 12
        s = rng.uniform(1.8, 3.4) * (1.25 - t * 0.6)
        shapes.chunk(g, rng, "rubble" if i % 3 else "core", x + rng.uniform(-1, 1) * r * 0.5 * (1.1 - t), y + rng.uniform(-1, 1) * r * 0.5 * (1.1 - t), t * high * 0.75, s, sink=0.25)
    for _ in range(3):
        a = rng.uniform(0, 6.28)
        g.beam("rebar", (x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, 0.2), (x - math.cos(a) * r * 0.3, y - math.sin(a) * r * 0.3, high), 0.16)
    k.collide(x - r / 2, y - r / 2, 0, x + r / 2, y + r / 2, high)


def pane(k, w, h, state, seed, kind="sash"):
    """A window in its hole, standing on z = 0, with outside at -y. state: 0 whole, 1 some of its panes, 2 empty, 3 with boards."""
    rng = np.random.default_rng(seed)
    cols, rows, frame, glass, bar = {
        "sash": (2 if w < 5 else 3, 2, "cabinet_white", "glass", 0.18), "office": (max(2, round(w / 4)), 1, "mullion_dark", "glass_dark", 0.22), "shop": (max(1, round(w / 6)), 1, "mullion_dark", "glass", 0.25),
        "steel": (max(2, round(w / 2)), max(2, round(h / 2)), "steel_dark", "glass", 0.12), "tall": (2, 3, "steel_dark", "glass", 0.2),
    }[kind]
    g = k.ghost()
    t = 0.28
    for a, b, c, d in ((-w / 2, 0, w / 2, t), (-w / 2, h - t, w / 2, h), (-w / 2, t, -w / 2 + t, h - t), (w / 2 - t, t, w / 2, h - t)):
        g.box(frame, a, -0.22, b, c, 0.22, d)
    for i in range(1, cols):
        x = -w / 2 + w * i / cols
        g.box(frame, x - bar / 2, -0.14, t, x + bar / 2, 0.14, h - t)
    for j in range(1, rows):
        g.box(frame, -w / 2 + t, -0.14, h * j / rows - bar / 2, w / 2 - t, 0.14, h * j / rows + bar / 2)
    if state in (0, 3) or w < 1.5:
        k.collide(-w / 2, -0.2, 0, w / 2, 0.2, h)
    a, b = w / cols, h / rows
    for i in range(cols):
        for j in range(rows):
            x0, z0 = -w / 2 + i * a + 0.1, j * b + 0.1
            x1, z1 = x0 + a - 0.2, z0 + b - 0.2
            dice = rng.random()
            if state == 0 or (state == 1 and dice < 0.45):
                g.mesh(glass, [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [(0, 1, 2, 3), (3, 2, 1, 0)])
                continue
            if state == 3 and dice < 0.6:
                continue
            for cx, cz, sx, sz in ((x0, z0, 1, 1), (x1, z0, -1, 1), (x1, z1, -1, -1), (x0, z1, 1, -1)):  # What is left of the glass, in the corners
                if rng.random() < 0.45:
                    u, v = rng.uniform(0.2, 0.9) * (x1 - x0), rng.uniform(0.15, 0.7) * (z1 - z0)
                    p = [(cx, 0, cz), (cx + sx * u, 0, cz), (cx + sx * u * 0.35, 0, cz + sz * v * 0.4), (cx, 0, cz + sz * v)]
                    g.mesh(glass, p, [(0, 1, 2, 3), (3, 2, 1, 0)])
    if state == 3:
        n = max(3, round(h / 1.5))
        for i in range(n):
            z = 0.1 + (h - 1.1) * i / (n - 1)
            tilt = math.tan(math.radians(rng.uniform(-4, 4))) * w / 2
            m = "ply" if rng.random() < 0.5 else "wood_old"
            y = -0.5 - 0.06 * (i % 2)
            g.hexa(m, [(-w / 2 - 0.5, y - 0.16, z - tilt), (w / 2 + 0.5, y - 0.16, z + tilt), (w / 2 + 0.5, y, z + tilt), (-w / 2 - 0.5, y, z - tilt)], [(-w / 2 - 0.5, y - 0.16, z - tilt + 1), (w / 2 + 0.5, y - 0.16, z + tilt + 1), (w / 2 + 0.5, y, z + tilt + 1), (-w / 2 - 0.5, y, z - tilt + 1)])
