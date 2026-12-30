"""The buildings: walls with their holes, rooms, frames and roofs, that can be broken. A building has its south west corner at 0, 0; its outer skin goes one stud
beyond its lines and the inner one half a stud within, as in the radio station."""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import shapes

F = 0.3  # The ground floors, over the ground: trucks go in.
LOOT = ("Locker", "WoodenCrate", "ToolCart", "FilingCabinet", "WallMedkit", "WeaponCabinet", "MilitaryCrate", "AmmoBox")


def put(r, *items):
    """(prop, x, y, z, yaw)"""
    for name, x, y, z, yaw in items:
        loot = name in LOOT
        r.put(name, x, y, z, yaw, tag="loot" if loot else None)
        if loot:
            r.mark("Container", x, y, z, yaw, prop=name)


def tip(r, name, x, y, z, yaw, about, degrees):
    """A prop that fell: turned around the x or the y axis of its own."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    t = np.eye(4)
    if about == "x":
        t[1:3, 1:3] = [[c, -s], [s, c]]
    else:
        t[0, 0], t[0, 2], t[2, 0], t[2, 2] = c, s, -s, c
    r.store.instances.append((r.zone, name, r.m @ kit.turn(yaw, (x, y, z)) @ t, None))


def shutter(k, w, h, up, bent=0, mat="shutter"):
    """A door that rolls up, in a hole with its middle at x = 0; outside is -y. up: how much of it is up."""
    g = k.ghost()
    low = h * up
    for s in (-1, 1):
        g.box("machine_yellow", s * w / 2, -0.7, 0, s * (w / 2 - 0.5), 0.7, h)
    g.rod("shutter_old", (-w / 2, 1.6, h + 0.6), (w / 2, 1.6, h + 0.6), 0.55 + 0.7 * up, sides=12)
    for s in (-1, 1):
        g.box("steel_dark", s * w / 2, 0, h + 0.3, s * (w / 2 + 0.3), 1.9, h + 0.9)
    n = max(1, round((h - low) / 1.4))
    if h - low > 0.4:
        pts = []
        for i in range(n + 1):
            z = low + (h - low) * i / n
            out = bent * math.sin(math.pi * min(1, i / n * 1.4)) if bent and i < n else 0
            for x in (-w / 2 + 0.4, -w * 0.12, w * 0.2, w / 2 - 0.4):
                o = out * (1 if abs(x) < w * 0.3 else 0.1)
                pts += [(x, -0.1 + o, z), (x, 0.12 + o + (0.16 if i % 2 else 0), z)]
        faces = []
        for i in range(n):
            for j in range(3):
                a, b = i * 8 + j * 2, i * 8 + j * 2 + 2
                faces += [(a, b, b + 8, a + 8), (b + 1, a + 1, a + 9, b + 9)]
        g.mesh("shutter_old" if bent else mat, pts, faces)
        g.box("steel_dark", -w / 2 + 0.4, -0.25 + bent * 0.05, max(0, low - 0.35), w / 2 - 0.4, 0.3 + bent * 0.05, low + 0.1)
        k.collide(-w / 2, -0.3, low, w / 2, 0.3, h)
    k.mark("Gate", 0, 0, 0, 0, width=w, height=h, open=float(up))


def glazing(k, w, h, state, seed, cols=4, rows=2, frame="steel_white", glass="glass"):
    """A window in its hole, standing on z = 0; outside is -y. state: 0 whole, 1 with holes, 2 almost empty, 3 boarded up, 4 bricked up"""
    rng = np.random.default_rng(seed)
    if state == 4:
        k.box("block_old", -w / 2, -0.45, 0, w / 2, 0.2, h)
        return
    parts.window(k, w, h, cols, rows, frame, glass, solid=state in (0, 3))
    if state == 0:
        return
    s = k.prop["solids"] if k.prop is not None else k.store.solids[k.zone]
    s[glass].pop()
    if not s[glass]:
        del s[glass]
    g = k.ghost()
    a, b = w / cols, h / rows
    for i in range(cols):
        for j in range(rows):
            x0, z0 = -w / 2 + i * a + 0.1, j * b + 0.1
            x1, z1 = x0 + a - 0.2, z0 + b - 0.2
            dice = rng.random()
            if state == 1 and dice < 0.45:
                g.box(glass, x0, -0.05, z0, x1, 0.05, z1)
            elif dice < 0.85:
                for cx, cz, sx, sz in ((x0, z0, 1, 1), (x1, z0, -1, 1), (x1, z1, -1, -1), (x0, z1, 1, -1)):  # What is left of the glass, in the corners
                    if rng.random() < (0.6 if state == 1 else 0.3):
                        u, v = rng.uniform(0.25, 0.95) * (x1 - x0), rng.uniform(0.2, 0.8) * (z1 - z0)
                        g.prism(glass, [(cx, cz), (cx + sx * u, cz), (cx + sx * u * rng.uniform(0.2, 0.5), cz + sz * v * rng.uniform(0.3, 0.6)), (cx, cz + sz * v)], "y", -0.05, 0.05)
    if state == 3:
        n = max(3, round(h / 1.4))
        for i in range(n):
            z, t = 0.2 + (h - 1.0) * i / (n - 1), math.radians(rng.uniform(-2.5, 2.5))
            m = np.eye(4)
            m[0, 0], m[0, 2], m[2, 0], m[2, 2], m[2, 3] = math.cos(t), -math.sin(t), math.sin(t), math.cos(t), z
            g.tilt(m).box("ply" if i % 3 else "plank", -w / 2 - 0.7, -0.85 - 0.06 * (i % 2), 0, w / 2 + 0.6, -0.6 - 0.06 * (i % 2), 0.95)
        for s in (-1, 1):  # What they are nailed to
            g.box("plank", s * (w / 2 + 0.2) - 0.3, -0.68, 0.1, s * (w / 2 + 0.2) + 0.3, -0.1, h)


ALL = []  # Every building, for the reviews.


class Building:
    """Says first what is open in its walls, and then builds. floors: how many; storey: from one to the next; clear: from a floor to its ceiling."""

    def __init__(self, k, w, d, storey=16, floors=1, clear=None, seed=1, base_z=F, name="Edificio"):
        self.k, self.w, self.d, self.storey, self.floors, self.seed, self.base, self.name = k, w, d, storey, floors, seed, base_z, name
        self.clear = clear or storey - 2.4
        self.open = []
        self.rng = np.random.default_rng(seed)
        self.dark = 0.55  # How many of the lamps are out
        ALL.append((name, self))

    def level(self, n):
        return self.base + (n - 1) * self.storey

    @property
    def top(self):
        return self.level(self.floors + 1)

    # ------------------------------------------------ Holes. axis "x": the wall runs along x, at y = line; c is the middle of the hole

    def _add(self, kind, n, axis, line, c, w, low, high, **data):
        self.open.append(dict(kind=kind, n=n, axis=axis, line=line, c=c, w=w, low=low, high=high, **data))
        return self

    def door(self, n, axis, line, c, w=5.6, h=9.2, leaf="DoorGrey", swing=90, both=False, trim=None):
        return self._add("door", n, axis, line, c, w, 0, h, leaf=leaf, swing=swing, both=both, trim=trim)

    def gap(self, n, axis, line, c, w, h, low=0):
        return self._add("gap", n, axis, line, c, w, low, h)

    def gate(self, axis, line, c, w=20, h=16, up=1.0, bent=0, mat="shutter"):
        return self._add("gate", 1, axis, line, c, w, 0, h, up=up, bent=bent, mat=mat)

    def window(self, n, axis, line, c, w=8, h=6, sill=4, state=None, cols=None, rows=None, frame="steel_white", glass="glass"):
        state = int(self.rng.choice(4, p=(0.18, 0.4, 0.3, 0.12))) if state is None else state
        return self._add("window", n, axis, line, c, w, sill, sill + h, state=state, cols=cols or max(2, round(w / 2.6)), rows=rows or max(1, round(h / 3)), frame=frame, glass=glass)

    def windows(self, n, axis, line, where, **data):
        for c in where:
            self.window(n, axis, line, c, **data)
        return self

    def breach(self, n, axis, line, c, w, h, seed=0):
        """What something blew open: from the floor, with an uneven edge."""
        return self._add("breach", n, axis, line, c, w, 0, h, seed=seed or int(c) + 5)

    def holes(self, n, axis, line, start=0, turned=False, z=None):
        out = []
        for o in self.open:
            if o["n"] == n and o["axis"] == axis and abs(o["line"] - line) < 0.01:
                q = start - o["c"] if turned else o["c"] - start
                out.append((q - o["w"] / 2, q + o["w"] / 2, o["low"] + (z or 0), o["high"] + (z or 0)))
        return out

    # ------------------------------------------------ Walls

    SIDES = ("S", "E", "N", "W")

    def side(self, s, out=1.0):
        """axis, line, start point, yaw and length of an outer side, as it is seen from outside."""
        w, d = self.w, self.d
        axis, line, a, b = {"S": ("x", 0, (-out, 0), (w + out, 0)), "E": ("y", w, (w, 0), (w, d)), "N": ("x", d, (w + out, d), (-out, d)), "W": ("y", 0, (0, d), (0, 0))}[s]
        return axis, line, a, {"S": 0, "E": 90, "N": 180, "W": -90}[s], math.dist(a, b)

    def outside(self, mat, top=None, inner=None, plinth=("concrete_dark", 3), upper=None, broken=None, pillars=None, band=None, coping=None, skip=()):
        """The outer skin. mat: its material, or one for each floor. top: its height. upper: (height, material) of the sheets that begin over a wall.
        broken: {side: height at each distance from its start, seen from outside}. pillars: (material, every, width, deep). band, coping: materials."""
        top = self.top if top is None else top
        broken = broken or {}
        for s in self.SIDES:
            if s in skip:
                continue
            axis, line, a, yaw, long = self.side(s)
            f = self.k.to(*a, 0, yaw)
            turned, start = s in "NW", a[0] if axis == "x" else a[1]
            all_holes = [h for n in range(1, self.floors + 1) for h in self.holes(n, axis, line, start, turned, self.level(n))]
            if s in broken:
                m = mat if isinstance(mat, str) else mat[0]
                shapes.broken_wall(f, m, (0, -0.5), (long, -0.5), 0, lambda q: min(top, broken[s](q)), 1.0, all_holes, inner or m, rebar=0.2)
            else:
                for n in range(1, self.floors + 1):
                    z0, z1 = 0 if n == 1 else self.level(n), top if n == self.floors else self.level(n + 1)
                    m = mat if isinstance(mat, str) else mat[n - 1]
                    h = self.holes(n, axis, line, start, turned, self.level(n))
                    if upper and n == self.floors:
                        part = lambda lo, hi: [(p, q, max(lo, a), min(hi, c)) for p, q, a, c in h if a < hi - 0.01 and c > lo + 0.01]  # The holes of each strip
                        f.wall(m, (0, -0.5), (long, -0.5), z0, upper[0], 1, part(z0, upper[0]))
                        f.wall(upper[1], (0, -0.4), (long, -0.4), upper[0], z1, 0.5, part(upper[0], z1))
                        lo, hi = upper[0] - 0.3, upper[0] + 0.15
                        f.ghost().wall("steel_dark", (0, -0.75), (long, -0.75), lo, hi, 0.5, part(lo, hi), solid=False)
                    else:
                        f.wall(m, (0, -0.5), (long, -0.5), z0, z1, 1, h)
            g = f.ghost()
            cut = broken.get(s)
            whole = lambda q: not cut or min(cut(q), cut(max(0, q - 3)), cut(min(long, q + 3))) > top - 0.5
            grounded = [(p - 0.3, q + 0.3, 0, 99) for p, q, z, _ in all_holes if z < self.base + 2]
            if plinth:
                g.wall(plinth[0], (0, -1.05), (long, -1.05), 0, plinth[1], 0.16, grounded, solid=False)
            if pillars:
                m, every, wide, deep = pillars
                n = max(1, round(long / every))
                for i in range(n + 1):
                    c = min(max(long * i / n, wide / 2), long - wide / 2)
                    if whole(c) and not any(p - wide / 2 < c < q + wide / 2 for p, q, *_ in all_holes):
                        g.box(m, c - wide / 2, -1 - deep, 0, c + wide / 2, -1, top - 0.4)
            spans = [(0, long)]
            if cut:
                on = [i for i in range(int(long) + 1) if whole(i)]
                spans = []
                for i in on:
                    if spans and i - spans[-1][1] <= 1:
                        spans[-1][1] = i
                    else:
                        spans.append([i, i])
            for p, q in spans:
                if q - p < 3:
                    continue
                if coping:
                    g.box(coping, p, -1.35, top, q, 0.35, top + 0.5)
                if band:
                    g.box(band, p, -1.12, top - 3, q, -1, top - 0.8)
            for o in self.open:
                if o["axis"] == axis and abs(o["line"] - line) < 0.01 and o["kind"] == "window" and o["state"] != 4:
                    x = start - o["c"] if turned else o["c"] - start
                    if not cut or cut(x) > self.level(o["n"]) + o["high"] + 1:
                        g.box("concrete_old", x - o["w"] / 2 - 0.5, -1.4, self.level(o["n"]) + o["low"] - 0.45, x + o["w"] / 2 + 0.5, 0, self.level(o["n"]) + o["low"])

    def finish(self, broken=None):
        """The leaves, the frames, the glass and the gates in the holes."""
        broken = broken or {}
        for i, o in enumerate(self.open):
            axis, line, c = o["axis"], o["line"], o["c"]
            out = axis == "x" and line in (0, self.d) or axis == "y" and line in (0, self.w)
            x, y = (c, line) if axis == "x" else (line, c)
            # Looks outwards at the outer walls
            yaw = (180 if line == self.d and out else 0) if axis == "x" else (90 if line == self.w and out else -90 if out else 90)
            side = {0: "S", 180: "N", 90: "E", -90: "W"}[yaw] if out else None
            z = self.level(o["n"])
            if side in broken:
                a = self.side(side)
                s = (a[2][0] - c if side == "N" else c - a[2][0]) if axis == "x" else (a[2][1] - c if side == "W" else c - a[2][1])
                if min(broken[side](max(0, s + t)) for t in (-o["w"] / 2, 0, o["w"] / 2)) < z + o["high"] + 0.8:
                    continue
            r = self.k.to(x, y, z, yaw)
            thick = 1.5 if out else 1.0
            r = r.to(0, -0.25 if out else 0, 0)
            if o["kind"] == "door":
                if o["leaf"]:
                    parts.doorway(r, o["w"], o["high"], thick, o["leaf"], o["swing"], o["trim"] or ("steel_grey" if out else "steel_white"), o["both"])
                else:
                    parts.frame(r, o["w"], o["high"], thick, o["trim"] or "steel_white", t=0.4)
            elif o["kind"] == "gate":
                shutter(r, o["w"], o["high"], o["up"], o["bent"], o["mat"])
                if out:
                    g = r.ghost()
                    for t in (-1, 1):  # Bollards at both sides
                        q = t * (o["w"] / 2 + 1.1)
                        r.drum("machine_yellow", q, -2.0, -z, 0.45, 4.2 + z, 10)
                        g.rod("paint_black", (q, -2.0, 1.6), (q, -2.0, 2.6), 0.47, sides=10)
            elif o["kind"] == "window":
                glazing(r.to(0, -0.1, o["low"]), o["w"], o["high"] - o["low"], o["state"], int(c * 3 + o["n"] * 50 + line + self.seed), o["cols"], o["rows"], o["frame"], o["glass"])
            elif o["kind"] == "breach":
                self.torn(r, o)

    def torn(self, r, o):
        """The uneven edge of a breach, and what fell from it."""
        w, h = o["w"], o["high"]
        noise = shapes.Noise(o["seed"], (5, 1.0), (2.2, 0.7))
        n = max(6, round(w / 1.4))
        ss = np.linspace(-w / 2 - 0.02, w / 2 + 0.02, n + 1)
        low = np.array([min(h - 0.4, max(0, h * (1 - (abs(s) / (w / 2)) ** 5) - 1.3 + noise(s + 40) * 1.3)) for s in ss])
        low[0] = low[-1] = -self.base
        r = r.to(0, 0, 0)
        mat = o.get("mat", self.breach_mat)
        shapes.sheet(r, mat[0], mat[1], "core", lambda s, z, side: (s, (-0.75 if side == 0 else 0.75), z), ss, low, np.full(n + 1, h + 0.02))
        rng = np.random.default_rng(o["seed"])
        for _ in range(int(w * 1.6)):
            a, q = rng.uniform(-w / 2 - 1, w / 2 + 1), rng.normal(0, 4.5)
            if abs(a) > w * 0.22 or abs(q) > 4:
                shapes.chunk(r.ghost(), rng, mat[2], a, q, -self.base if q < -1 else 0, rng.uniform(0.4, 1.7))

    breach_mat = ("concrete_bad", "concrete_old", "rubble")

    # ------------------------------------------------ Inside

    def room(self, n, x0, y0, x1, y1, wall, floor=None, ceiling=None, lamps=(0, 0), clear=None, gaps=None, floor_holes=(), ceiling_holes=(), skirt="steel_dark", dark=None, lamp="PanelLamp", zone=None):
        """The inner side of the walls of a room, its floor and its ceiling. Gives its kit, with z = 0 on its floor. gaps: {side: (from, to)} without wall."""
        clear = clear or self.clear
        k = self.k.of(zone) if zone else self.k
        r = k.to(0, 0, self.level(n))
        g = r.ghost()
        if floor:
            parts.plate(g, floor, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, 0, 0.06, floor_holes)
        if ceiling:
            parts.plate(g, ceiling, x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, clear, clear + 0.2, ceiling_holes)
        sides = (("x", y0, (x0, y0), (x1, y0)), ("y", x1, (x1, y0), (x1, y1)), ("x", y1, (x1, y1), (x0, y1)), ("y", x0, (x0, y1), (x0, y0)))
        for i, (axis, line, a, b) in enumerate(sides):
            if wall is None or gaps and gaps.get(i) == "all":
                continue
            turned = a[0] > b[0] or a[1] > b[1]
            start = a[0] if axis == "x" else a[1]
            length = abs(b[0] - a[0]) + abs(b[1] - a[1])
            h = [q for q in self.holes(n, axis, line, start, turned) if q[1] > 0 and q[0] < length]
            if gaps and i in gaps:
                h.append((*gaps[i], 0, 99))
            f = r.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
            f.wall(wall, (0, 0.25), (length, 0.25), 0, clear + (0.2 if ceiling else 0), 0.5, h)
            if skirt:
                f.wall(skirt, (0.5, 0.55), (length - 0.5, 0.55), 0, 0.7, 0.14, [(s - 0.5, e - 0.5, z, t) for s, e, z, t in h if z == 0], solid=False)
        rng = np.random.default_rng(int(abs(x0 * 7 + y0 * 3) + n + self.seed))
        for i in range(lamps[0]):
            for j in range(lamps[1]):
                x, y = x0 + (x1 - x0) * (i + 0.5) / lamps[0], y0 + (y1 - y0) * (j + 0.5) / lamps[1]
                if any(a - 2 < x < c + 2 and b - 2 < y < d + 2 for a, b, c, d in ceiling_holes):
                    continue
                r.put(lamp + ("Off" if rng.random() < (self.dark if dark is None else dark) else ""), x, y, clear - (7 if lamp == "TubeLamp" else 0), 0 if x1 - x0 > y1 - y0 else 90)
        return r.to(0, 0, 0.06 if floor else 0)

    def slab(self, n, mat="concrete_old", holes=(), box=None, thick=1.4):
        """The floor n, or the roof. box: only that part."""
        z = self.level(n)
        x0, y0, x1, y1 = box or (0, 0, self.w, self.d)
        parts.plate(self.k, mat, x0, y0, x1, y1, z - thick, z, holes)

    def footing(self, mat="slab", floor=None):
        self.k.box(mat, -1, -1, -1.2, self.w + 1, self.d + 1, self.base - 0.02)
        if floor:
            self.k.ghost().box(floor, 0, 0, self.base - 0.02, self.w, self.d, self.base)

    def flat_roof(self, mat="gravel_grey", holes=(), broken=(), thick=1.4, edge="wall_old", seed=3):
        """A slab with its cover. broken: outlines, as those of shapes.ragged, that the slab leaves out: (box of the hole, corners of what is left in it)."""
        z = self.top
        every = [*holes, *[b for b, _ in broken]]
        parts.plate(self.k, edge, 0, 0, self.w, self.d, z - thick, z, every)
        parts.plate(self.k.ghost(), mat, 0, 0, self.w, self.d, z, z + 0.12, every)
        for i, (box, corners) in enumerate(broken):
            if corners:
                rag = shapes.ragged(seed + i, corners, 2.2, 2.2)
                shapes.flat(self.k.ghost(), edge, rag, z - thick, z + 0.1, under="broken")


# ------------------------------------------------------------------------------- Roofs of sheets. The ridge runs along y; w is their span


def panel(k, mat, x0, z0, x1, z1, y0, y1, pitch=2.2, deep=0.28, thick=0.1, solid=True):
    """A corrugated sheet that goes up from x0, z0 to x1, z1, with its waves down the slope."""
    n = max(1, round((y1 - y0) / pitch))
    step = (y1 - y0) / n
    line = []
    for i in range(n):
        y = y0 + i * step
        line += [(y, 0), (y + step * 0.35, 0), (y + step * 0.5, deep), (y + step * 0.85, deep)]
    line.append((y1, 0))
    m = len(line)
    pts = [(x0, y, z0 + h) for y, h in line] + [(x1, y, z1 + h) for y, h in line] + [(x0, y, z0 + h - thick) for y, h in line] + [(x1, y, z1 + h - thick) for y, h in line]
    faces = []
    for i in range(m - 1):
        faces += [(m + i, m + i + 1, i + 1, i), (2 * m + i, 2 * m + i + 1, 3 * m + i + 1, 3 * m + i)]
    faces += [(i, i + 1, 2 * m + i + 1, 2 * m + i) for i in range(0, m - 1)] + [(m + i + 1, m + i, 3 * m + i, 3 * m + i + 1) for i in range(0, m - 1)]
    if x1 < x0:
        faces = [f[::-1] for f in faces]
    k.ghost().mesh(mat, pts, faces)
    if solid:
        a, l = math.atan2(z1 - z0, x1 - x0), math.hypot(x1 - x0, z1 - z0)
        t = np.eye(4)
        t[0, 0], t[0, 2], t[2, 0], t[2, 2] = math.cos(a), -math.sin(a), math.sin(a), math.cos(a)
        t[:3, 3] = (x0, 0, z0)
        s = 1 if x1 > x0 else -1
        k.collide(0, y0, -0.3 if s > 0 else -0.3, l, y1, 0.3, t)


def gable(k, w, d, z, rise, bays, strips=2, mat="sheet_zinc", old="sheet_zinc_old", out=2.0, lost=(), hanging=(), clear=(), seed=1, end="sheet_zinc", ends=(True, True), hole=None):
    """A roof of two slopes over a hall, with its sheets one by one. lost: (slope, strip, bay) that are not there; hanging: that hang by one end; clear: those that let light in.
    end: the material of the triangles of its ends."""
    rng = np.random.default_rng(seed)
    half = w / 2
    lost, hanging, clear = set(lost), set(hanging), set(clear)
    for s in (0, 1):
        for i in range(strips):
            a, b = i / strips, (i + 1) / strips
            xa, xb = -out + (half + out) * a, -out + (half + out) * b
            za, zb = z + rise * (xa / half), z + rise * (xb / half)
            if s:
                xa, xb = w - xa, w - xb
            for j in range(bays):
                key = (s, i, j)
                y0, y1 = -out * 0.7 if j == 0 else d * j / bays, d + out * 0.7 if j == bays - 1 else d * (j + 1) / bays
                if key in lost:
                    continue
                m = "sheet_clear" if key in clear else old if rng.random() < 0.4 else mat
                if key in hanging:  # It holds by its upper edge
                    panel(k, "sheet_rust", xb + (xa - xb) * 0.45, zb - (zb - za) * 0.4 - 6 - rng.uniform(0, 3), xb, zb + 0.05, y0 + 0.3, y1 - 0.3, solid=False)
                    continue
                panel(k, m, xa, za, xb, zb + 0.03, y0, y1)
    g = k.ghost()
    runs, j = [], 0
    while j < bays:  # The ridge, where there are sheets under it
        if (0, strips - 1, j) in lost and (1, strips - 1, j) in lost:
            j += 1
            continue
        e = j
        while e < bays and not ((0, strips - 1, e) in lost and (1, strips - 1, e) in lost):
            e += 1
        runs.append((j, e))
        j = e
    for a, b in runs:
        y0, y1 = -out * 0.7 if a == 0 else d * a / bays, d + out * 0.7 if b == bays else d * b / bays
        t = rise / half * 1.6
        g.prism(old, [(half - 1.6, z + rise - t + 0.42), (half, z + rise + 0.42), (half + 1.6, z + rise - t + 0.42), (half + 1.6, z + rise - t + 0.3), (half, z + rise + 0.3), (half - 1.6, z + rise - t + 0.3)], "y", y0, y1)
    for on, y in zip(ends, (-0.9, d + 0.4)):
        if on:
            k.prism(end, [(-0.9, z - 0.1), (w + 0.9, z - 0.1), (half, z + rise - 0.1)], "y", y, y + 0.5)
            for i in range(6):
                u, v = i / 6, (i + 1) / 6
                m = min((u + v) / 2, 1 - (u + v) / 2) * 2
                k.collide(w * u, y, z, w * v, y + 0.5, z + rise * m)


def trusses(k, w, d, z, rise, bays, mat="girder", deep=3.2, columns=True, foot=0, lost=(), fallen=(), purlins=2, col=(1.1, 1.8), panels=4, inset=0.55):
    """The frames of a hall: columns against its walls and a truss over them at every bay, with the purlins that carry the sheets."""
    g = k.ghost()
    half = w / 2
    for j in range(bays + 1):
        y = min(max(d * j / bays, 1.3), d - 1.3)
        if columns:
            for x in (inset + col[1] / 2, w - inset - col[1] / 2):
                k.collide(x - col[1] / 2, y - col[0] / 2, foot, x + col[1] / 2, y + col[0] / 2, z)
                g.steel(mat, (x, y, foot), (x, y, z - deep * 0.2), col[0], col[1], up=(1, 0, 0))
                g.box(mat, x - 1.3, y - 1.0, foot, x + 1.3, y + 1.0, foot + 0.35)
        if j in lost:
            continue
        low = z - deep
        up = lambda x: z + rise * (1 - abs(x - half) / half) - 0.45
        x0, x1 = inset, w - inset
        g.beam(mat, (x0, y, low), (x1, y, low), 0.55, 0.6)
        g.beam(mat, (x0, y, up(x0)), (half, y, up(half)), 0.6, 0.7)
        g.beam(mat, (x1, y, up(x1)), (half, y, up(half)), 0.6, 0.7)
        for i in range(2 * panels + 1):
            x = x0 + (x1 - x0) * i / (2 * panels)
            g.beam(mat, (x, y, low), (x, y, up(x)), 0.36)
            if i < 2 * panels:
                e = x0 + (x1 - x0) * (i + 1) / (2 * panels)
                p, q = ((x, low), (e, up(e))) if i < panels else ((x, up(x)), (e, low))
                g.beam(mat, (p[0], y, p[1]), (q[0], y, q[1]), 0.3)
    for s in (0, 1):
        for i in range(purlins + 1):
            x = half * i / purlins * 0.97 + 0.4
            h = z + rise * x / half - 0.28
            x = w - x if s else x
            g.beam(mat, (x, -0.4, h), (x, d + 0.4, h), 0.35, 0.42)


def sawtooth(k, w, d, z, teeth, rise=9, mat="sheet_zinc_old", glass="glass_wire", frame="girder", seed=1, lost=(), broken=0.45, wall="brick_old", gone=()):
    """A roof of teeth that run along x: each goes up to the north, and there its glass looks to the north. lost: (tooth, bay) without sheet. gone: whole teeth that fell."""
    rng = np.random.default_rng(seed)
    step, bays = d / teeth, max(1, round(w / 22))
    g = k.ghost()
    turned = k.to(0, 0, 0, 90)  # Its x is our y, and its y our -x
    for t in range(teeth):
        y0, y1 = t * step, (t + 1) * step
        if t in gone:
            continue
        for b in range(bays):
            xa, xb = w * b / bays, w * (b + 1) / bays
            if (t, b) not in lost:
                panel(turned, mat, y0 - (0.8 if t == 0 else 0), z, y1 - 0.6, z + rise, -xb - (0.9 if b == bays - 1 else 0), -xa + (0.9 if b == 0 else 0))
            # The glass, by panes
            n = 6
            for i in range(n + 1):
                x = xa + (xb - xa) * i / n
                g.box(frame, x - 0.13, y1 - 0.75, z + 1.2, x + 0.13, y1 - 0.45, z + rise)
            for h in (1.2, (rise + 1.2) / 2, rise - 0.3):
                g.box(frame, xa, y1 - 0.75, z + h, xb, y1 - 0.45, z + h + 0.3)
            for i in range(n):
                for j in range(2):
                    if rng.random() > broken:
                        x, h = xa + (xb - xa) * i / n, z + 1.4 + (rise - 1.6) / 2 * j
                        g.box(glass, x + 0.12, y1 - 0.64, h, x + (xb - xa) / n - 0.12, y1 - 0.56, h + (rise - 1.6) / 2 - 0.05)
            k.collide(xa, y1 - 0.8, z, xb, y1 - 0.4, z + rise)
        g.box("girder_rust", 0, y1 - 0.9, z, w, y1 - 0.3, z + 1.2)  # The gutter
        for e in (-0.9, w + 0.1):
            k.prism(wall, [(y0, z - 0.02), (y1, z - 0.02), (y1, z + rise + 0.2)], "x", e, e + 0.8)
        for b in range(bays + 1):
            x = min(max(w * b / bays, 0.6), w - 0.6)
            g.beam(frame, (x, y0 + 0.2, z - 0.35), (x, y1 - 0.7, z + rise - 0.4), 0.4, 0.7)
            g.beam(frame, (x, y0 + 0.2, z - 0.5), (x, y1 - 0.4, z - 0.5), 0.5, 0.8)
            g.beam(frame, (x, y1 - 0.6, z - 0.5), (x, y1 - 0.6, z + rise), 0.45)
            g.beam(frame, (x, (y0 + y1) / 2, z - 0.4), (x, (y0 + y1) / 2, z + rise * 0.45), 0.3)


def posts(k, where, h, mat="girder", foot=0, size=1.3, guard=True):
    """Columns in the middle of a hall."""
    g = k.ghost()
    for x, y in where:
        g.steel(mat, (x, y, foot), (x, y, h), size, size, up=(1, 0, 0))
        k.collide(x - size / 2, y - size / 2, foot, x + size / 2, y + size / 2, h)
        g.box(mat, x - size, y - size, foot, x + size, y + size, foot + 0.35)
        if guard:
            for i in range(2):
                g.box("machine_yellow" if i == 0 else "paint_black", x - size / 2 - 0.08, y - size / 2 - 0.08, foot + 2.5 + i * 1.2, x + size / 2 + 0.08, y + size / 2 + 0.08, foot + 3.7 + i * 1.2)


def debris(k, seed, box, mat="rubble", n=30, size=(0.4, 1.8), avoid=(), z=0):
    rng = np.random.default_rng(seed)
    g = k.ghost()
    for _ in range(n):
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        if not any(a < x < c and b < y < d for a, b, c, d in avoid):
            shapes.chunk(g, rng, mat, x, y, z, rng.uniform(*size))


def mound(k, seed, x, y, r, h, mat="rubble", z=0, solid=True, stretch=1.0, step=2.4):
    """A heap that spills on the floor: of rubble, coal, sand or grain."""
    noise = shapes.Noise(seed, (r * 0.8, 0.12), (r * 0.3, 0.06), around=2 * math.pi * r)

    def height(u, v):
        a = math.atan2((v - y) / stretch, u - x)
        q = math.hypot(u - x, (v - y) / stretch) / (r * (1 + noise((a % (2 * math.pi)) * r)))
        return max(0, h * (1 - q ** 1.25))

    shapes.heap(k, mat, (x - r * 1.35, y - r * 1.35 * stretch, x + r * 1.35, y + r * 1.35 * stretch), height, step, seed, 0.25, z)
    if solid:
        for f, t in ((0.72, 0.28), (0.45, 0.55), (0.2, 0.85)):
            k.collide(x - r * f, y - r * f * stretch, z, x + r * f, y + r * f * stretch, z + h * t)


def sheets_on_floor(k, seed, box, n, mats=("sheet_zinc_old", "sheet_rust"), z=0, size=(7, 5), avoid=()):
    """Sheets of a roof that lie where they fell."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        if any(a < x < c and b < y < d for a, b, c, d in avoid):
            continue
        a, b = size[0] * rng.uniform(0.7, 1.2) / 2, size[1] * rng.uniform(0.7, 1.2) / 2
        q = k.to(x, y, z + 0.12, rng.uniform(0, 360))
        panel(q, mats[i % len(mats)], -a, 0, a, rng.uniform(0.0, 0.9), -b, b, solid=False)


def offices(r, seed, x0, y0, x1, y1, kind="desks"):
    """Furniture for a room that measures that, against its walls and in its middle, with some of it out of place."""
    rng = np.random.default_rng(seed)
    w, d = x1 - x0, y1 - y0
    if kind == "desks":
        nx, ny = max(1, int((w - 6) // 9.5)), max(1, int((d - 7) // 9))
        for i in range(nx):
            for j in range(ny):
                x, y = x0 + w * (i + 0.5) / nx, y0 + 4.5 + (d - 8) * (j + 0.5) / ny
                put(r, ("OfficeDesk", x, y, 0, rng.uniform(-4, 4)), ("Chair", x + rng.uniform(-1, 1), y + 3.4, 0, rng.uniform(-50, 50)))
        for i in range(int((w - 6) // 2.8)):
            if i % 4 != 3 and rng.random() < 0.75:
                put(r, ("FilingCabinet", x0 + 2.4 + i * 2.8, y0 + 2.2, 0, 180))
