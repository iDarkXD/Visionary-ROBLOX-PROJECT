"""A house from its plan: rooms, doors, windows, what covers it and what broke.

Its origin is its south west corner, on the ground; its front looks to the south (-y). The outer walls grow from the lines of the plan to outside, and each room
makes its own side of the inner ones. In the lists of doors and windows a line is ("x", y) if the wall runs along x, or ("y", x) if it runs along y.
"""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import shapes
import skin

LOOKS = {
    "white": dict(kind="lap", mat="lap_white", old="lap_old", trim="trim_white", roof=("shingle", "shingle_grey")),
    "yellow": dict(kind="lap", mat="lap_yellow", old="lap_old", trim="trim_white", roof=("shingle", "shingle")),
    "blue": dict(kind="lap", mat="lap_blue", old="lap_old", trim="trim_white", roof=("shingle", "shingle_grey")),
    "green": dict(kind="lap", mat="lap_green", old="lap_old", trim="trim_white", roof=("shingle", "shingle_green")),
    "pink": dict(kind="lap", mat="lap_pink", old="lap_old", trim="trim_white", roof=("shingle", "shingle")),
    "grey": dict(kind="lap", mat="lap_grey", old="lap_dark", trim="trim_dark", roof=("shake", "shake")),
    "brown": dict(kind="lap", mat="lap_brown", old="lap_dark", trim="trim_green", roof=("shingle", "shingle_green")),
    "burnt": dict(kind="lap", mat="lap_burnt", old="lap_dark", trim="trim_burnt", roof=("shingle", "shingle_burnt")),
    "barn": dict(kind="batten", mat="lap_barn", trim="trim_white", roof=("sheet", "tin_old")),
    "shed": dict(kind="batten", mat="lap_grey", trim="trim_dark", roof=("sheet", "tin_rust")),
    "log": dict(kind="log", mat="log", trim="trim_dark", roof=("shake", "shake")),
    "log_grey": dict(kind="log", mat="log_grey", trim="trim_green", roof=("shingle", "shingle_green")),
    "brick": dict(kind="flat", mat="brick", trim="trim_white", roof=("shingle", "shingle_grey")),
    "brick_old": dict(kind="flat", mat="brick_old", trim="trim_green", roof=("sheet", "tin_old")),
    "stucco": dict(kind="flat", mat="stucco", trim="trim_blue", roof=("tile", "roof_tile")),
    "stucco_yellow": dict(kind="flat", mat="stucco_yellow", trim="trim_green", roof=("sheet", "tin_rust")),
    "stucco_blue": dict(kind="flat", mat="stucco_blue", trim="trim_white", roof=("sheet", "tin_old")),
    "stucco_pink": dict(kind="flat", mat="stucco_pink", trim="trim_blue", roof=("sheet", "tin_rust")),
    "adobe": dict(kind="flat", mat="adobe", trim="trim_dark", roof=("tile", "roof_tile_old")),
    "block": dict(kind="flat", mat="block", trim="trim_dark", roof=("sheet", "tin_old")),
    "stone": dict(kind="flat", mat="stone", trim="trim_dark", roof=("shake", "shake")),
}
OUT = {"lap": 0.5, "batten": 0.5, "log": 1.15, "flat": 0.7}  # How far the outer face is from the line, without its boards.


class House:
    def __init__(self, k, w, d, look, seed=1, floors=1, high=11.5, base=1.4, broken=0.35, snow=0.0, footing="footing", flip=False):
        """broken: from 0 to 1, how bad the time was with it: windows, boards and shingles."""
        self.k, self.w, self.d, self.seed, self.floors, self.high, self.base = k, w, d, seed, floors, high, base
        self.look = {**LOOKS[look]} if isinstance(look, str) else look
        self.rng = np.random.default_rng(seed)
        self.broken, self.snow, self.footing = broken, snow, footing
        self.rooms, self.doors, self.windows, self.wounds, self.sky, self.floor_holes, self.gaps = [], [], [], [], [], [], []
        self.casing, self.leaf = self.look["trim"], "DoorHome0"
        self.storey = high + 1.2
        self.top = base + (floors - 1) * self.storey + high + 0.4  # Where the roof rests.
        self.taken = {}  # What stands in each room: furnish.py.
        self.curtain = None
        self.shutters = None
        self.flip = flip  # Its plan as in a mirror: the east is where the west was.

    def X(self, *x):
        """Where something of the plan is along x."""
        out = [self.w - v if self.flip else v for v in x]
        return out[0] if len(out) == 1 else tuple(sorted(out))

    def _turned(self, axis, line, at):
        """A place on a wall of the plan."""
        if not self.flip:
            return line, at
        return (line, self.w - at) if axis == "x" else (self.w - line, at)

    # ------------------------------------------------------------------ Its plan

    def level(self, n):
        return self.base + (n - 1) * self.storey

    def room(self, name, x0, y0, x1, y1, wall="paper_cream", floor="floor_oak", ceiling="ceiling_home", n=1, kind=None, wains=None):
        x0, x1 = self.X(x0, x1)
        self.rooms.append(dict(name=name, box=(x0, y0, x1, y1), wall=wall, floor=floor, ceiling=ceiling, n=n, kind=kind or name, wains=wains))
        return self

    def door(self, axis, line, at, leaf="DoorRoom0", swing=None, w=5.4, h=8.8, both=False, n=1, trim=None):
        """Outside, a positive swing opens inwards; inside, to the north or to the west."""
        line, at = self._turned(axis, line, at)
        if swing is None:
            swing = self.rng.uniform(66, 91)
        self.doors.append(dict(axis=axis, line=line, at=at, leaf=leaf, swing=swing, w=w, h=h, both=both, n=n, trim=trim))
        return self

    def window(self, axis, line, at, w=4.4, h=5.2, sill=3.2, state=None, n=1, cols=2):
        if state is None:
            r, b = self.rng.random(), self.broken
            state = 0 if r > b * 1.5 + 0.12 else 1 if r > b * 0.95 else 2 if r > b * 0.45 else 3
        for a in at if isinstance(at, (tuple, list)) else (at,):
            line2, a = self._turned(axis, line, a)
            self.windows.append(dict(axis=axis, line=line2, at=a, w=w, h=h, sill=sill, state=state if not isinstance(state, (tuple, list)) else state[0], n=n, cols=cols))
            r, b = self.rng.random(), self.broken
            state = 0 if r > b * 1.5 + 0.12 else 1 if r > b * 0.95 else 2 if r > b * 0.45 else 3
        return self

    def gap(self, axis, line, a, b, z0=0.0, z1=9.4, n=1):
        """Where two rooms are one."""
        if axis == "x":
            a, b = self.X(a, b)
        else:
            line = self.X(line)
        self.gaps.append((n, axis, line, a, b, z0, z1))
        return self

    def tear(self, axis, line, a, b, z0, z1, low=True):
        """Part of an outer wall that is gone; heights from the ground."""
        if axis == "x":
            a, b = self.X(a, b)
        else:
            line = self.X(line)
        self.wounds.append((axis, line, a, b, z0, z1, low))
        return self

    def open_sky(self, x0, y0, x1, y1):
        """A hole through the roof and the ceiling under it."""
        x0, x1 = self.X(x0, x1)
        self.sky.append((x0, y0, x1, y1))
        return self

    def sides(self):
        """axis, line, start, end: seen from outside, from left to right."""
        w, d = self.w, self.d
        return (("x", 0, (0, 0), (w, 0)), ("y", w, (w, 0), (w, d)), ("x", d, (w, d), (0, d)), ("y", 0, (0, d), (0, 0)))

    def holes(self, n, axis, line, start, turned, zero=0.0):
        out = []
        for q, low in ((self.doors, True), (self.windows, False)):
            for o in q:
                if (o["n"], o["axis"], o["line"]) == (n, axis, line):
                    s = start - o["at"] if turned else o["at"] - start
                    a = zero if low else zero + o["sill"]
                    out.append((s - o["w"] / 2, s + o["w"] / 2, a, a + o["h"]))
        return out

    def torn(self, axis, line, start, turned, by=0.0):
        out = []
        for i, (ax, l, a, b, z0, z1, low) in enumerate(self.wounds):
            if (ax, l) == (axis, line):
                s = sorted((start - a, start - b) if turned else (a - start, b - start))
                out += skin.wound(self.seed * 7 + i, s[0] - by, s[1] + by, z0, z1 + by, low=low)
        return out

    # ------------------------------------------------------------------ What is built

    def build(self):
        self.ground()
        self.outside()
        for r in self.rooms:
            self.inside(r)
        self.between()
        self.openings()
        self.roof()
        return self

    def ground(self):
        k, w, d, o = self.k, self.w, self.d, OUT[self.look["kind"]]
        if self.base < 0.3:
            k.box("slab_new", -o, -o, -0.8, w + o, d + o, self.base)
            return
        e = o + 0.05
        if self.footing == "stilts":  # Over the water: one can go under it.
            g = k.ghost()
            for x in np.linspace(0.4, w - 0.4, max(2, round(w / 9) + 1)):
                for y in np.linspace(0.4, d - 0.4, max(2, round(d / 9) + 1)):
                    k.rod("bark_dead", (x, y, -2.5), (x, y, self.base - 1.7), 0.5, 0.42, 8)
                g.box("stud_old", x - 0.35, -e, self.base - 1.7, x + 0.35, d + e, self.base - 0.95)
            for y in np.arange(0.4, d, 2.6):
                g.box("stud_old", -e, y - 0.15, self.base - 1.0, w + e, y + 0.15, self.base - 0.85)
            g.beam("stud_old", (0.4, 0, 0.5), (w - 0.4, 0, self.base - 1.6), 0.3)
            g.beam("stud_old", (0, d - 0.4, 0.5), (0, 0.4, self.base - 1.6), 0.3)
            g.beam("stud_old", (w, 0.4, 0.5), (w, d - 0.4, self.base - 1.6), 0.3)
            k.box("deck_wood", -e, -e, self.base - 0.9, w + e, d + e, self.base - 0.06)
            return
        for a in ((-e, -e, w + e, 0.4), (-e, d - 0.4, w + e, d + e), (-e, 0.4, 0.4, d - 0.4), (w - 0.4, 0.4, w + e, d - 0.4)):
            k.box(self.footing, a[0], a[1], -1.2, a[2], a[3], self.base - 0.35)
        k.box("deck_wood", 0.2, 0.2, self.base - 0.9, w - 0.2, d - 0.2, self.base - 0.06)
        if self.footing != "piles":
            k.collide(0.2, 0.2, -0.5, w - 0.2, d - 0.2, self.base - 0.9)

    def outside(self):
        L, o = self.look, OUT[self.look["kind"]]
        top = self.top
        for i, (axis, line, a, b) in enumerate(self.sides()):
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            turned = i in (2, 3)
            start = a[0] if axis == "x" else a[1]
            long = math.dist(a, b)
            f = self.k.to(a[0], a[1], 0, yaw)
            h = [q for n in range(1, self.floors + 1) for q in self.holes(n, axis, line, start, turned, self.level(n))]
            hurt = self.torn(axis, line, start, turned)
            wide = self.torn(axis, line, start, turned, 1.2)
            e = o if axis == "x" else 0  # The corners belong to the walls along x.
            z0, z1 = self.base - 0.35, top
            rise = self.gable_rise(axis)
            if L["kind"] == "flat":
                f.wall(L["mat"], (-e, -o / 2), (long + e, -o / 2), z0, z1, o, [(p + e, q + e, r, s) for p, q, r, s in h + hurt])
                if self.footing != "stilts":
                    f.ghost().box(self.footing, -e, -o - 0.18, -1.0, long + e, -o, self.base - 0.3)
            else:
                f.wall("sheath", (-e, -0.25), (long + e, -0.25), z0, z1, 0.5, [(p + e, q + e, r, s) for p, q, r, s in h + hurt])
                skin.studs(f, hurt, 0, long, self.base, z1, self.rng, -0.2)
                if L["kind"] == "lap":
                    skin.lap(f, L["mat"], -e, long + e, z0, z1, h + wide, self.rng, -0.5, 0.015 + 0.1 * self.broken**2, None, L.get("old"))
                elif L["kind"] == "batten":
                    skin.batten(f, L["mat"], -e, long + e, z0, z1, h + wide, self.rng, -0.5, 0.01 + 0.05 * self.broken)
                else:
                    skin.logs(f, L["mat"], 0, long, z0, z1, h + wide, self.rng, -0.5, odd=i % 2)
            g = f.ghost()
            if L["kind"] in ("lap", "batten"):  # Boards at the corners
                for c, s in ((-e, 1), (long + e, -1)):
                    p, q = sorted((c - s * (0.38 if axis == "x" else 0.0), c + s * 0.75))
                    if not any(u[0] < q and u[1] > p for u in wide):
                        g.box(self.look["trim"], p, -0.9, z0 - 0.1, q, -0.5, z1)
            if rise:
                self.gable(f, axis, long, rise, e)

    def gable_rise(self, axis):
        kind = self.look.get("shape", "gable-x")
        return self.look.get("rise", 8) if (kind, axis) in (("gable-x", "y"), ("gable-y", "x")) else 0

    def gable(self, f, axis, long, rise, e):
        """The triangle over the wall of an end."""
        L, z0 = self.look, self.top
        o = OUT[L["kind"]]
        half = long / 2 + OUT[L["kind"]]
        mid = long / 2
        slack = 0.0
        at = lambda z: (mid - half * (1 - (z - z0) / (rise + slack)), mid + half * (1 - (z - z0) / (rise + slack)))
        g = f.ghost()
        ends = at(z0)
        tri = [(ends[0], z0), (ends[1], z0), (mid, z0 + rise)]
        vent = [(mid - 1.3, mid + 1.3, z0 + rise * 0.42, z0 + rise * 0.42 + 2.6)] if rise > 6.5 else []
        g.prism(L["mat"] if L["kind"] == "flat" else "sheath", tri, "y", -o if L["kind"] == "flat" else -0.5, 0)
        if L["kind"] == "lap":
            skin.lap(f, L["mat"], *ends, z0, z0 + rise, vent, self.rng, -0.5, 0.01 + 0.08 * self.broken**2, at, L.get("old"))
        elif L["kind"] in ("batten", "log"):
            skin.batten(f, L["mat"] if L["kind"] == "batten" else "lap_brown", *ends, z0, z0 + rise, vent, self.rng, -0.5 if L["kind"] == "batten" else -0.55, 0.02, lambda s: z0 + rise * (1 - abs(s - mid) / half))
        for a, b, c, d in vent:
            y = -(0.6 if L["kind"] == "log" else o) - (0.3 if L["kind"] in ("lap", "batten") else 0.05)
            g.box("trim_dark", a, y + 0.28, c, b, y + 0.34, d)
            for p, q, r, s in ((a - 0.4, a, c - 0.4, d + 0.4), (b, b + 0.4, c - 0.4, d + 0.4), (a, b, d, d + 0.4), (a, b, c - 0.4, c)):
                g.box(L["trim"], p, y - 0.1, r, q, y + 0.35, s)
            for i in range(5):
                z = c + 0.1 + i * 0.5
                g.hexa(L["trim"], [(a, y, z), (b, y, z), (b, y + 0.28, z + 0.3), (a, y + 0.28, z + 0.3)], [(a, y, z + 0.08), (b, y, z + 0.08), (b, y + 0.28, z + 0.38), (a, y + 0.28, z + 0.38)])
        if L["kind"] in ("lap", "batten"):
            g.box(L["trim"], ends[0], -0.95, z0 - 0.45, ends[1], -0.5, z0 + 0.15)

    def inside(self, r):
        x0, y0, x1, y1 = r["box"]
        n, high = r["n"], self.high
        f0 = self.k.to(0, 0, self.level(n))
        g = f0.ghost()
        floor_holes = [h for m, *h in self.floor_holes if m == n]
        if r["floor"]:
            parts.plate(g, r["floor"], x0, y0, x1, y1, -0.06, 0.06, floor_holes)
        above = [h for m, *h in self.floor_holes if m == n + 1]
        if n == self.floors:
            for i, (a, b, c, d) in enumerate(self.sky):
                above += [(p, q, s, t) for p, q, s, t in skin.torn(self.seed * 3 + i, a - 0.8, b - 0.8, c + 0.8, d + 0.8, 1.5, 0.9)]
        if r["ceiling"]:
            parts.plate(g, r["ceiling"], x0, y0, x1, y1, high, high + 0.3, above)
        for i, (axis, line, a, b) in enumerate((("x", y0, (x0, y0), (x1, y0)), ("y", x1, (x1, y0), (x1, y1)), ("x", y1, (x1, y1), (x0, y1)), ("y", x0, (x0, y1), (x0, y0)))):
            turned = i in (2, 3)
            start = a[0] if axis == "x" else a[1]
            long = abs(b[0] - a[0]) + abs(b[1] - a[1])
            h = [q for q in self.holes(n, axis, line, start, turned) if q[1] > 0 and q[0] < long]
            outer = (axis, line) in (("x", 0), ("x", self.d), ("y", 0), ("y", self.w))
            hurt = []
            if outer:
                hurt = [(p, q, s - self.level(n), t - self.level(n)) for p, q, s, t in self.torn(axis, line, start, turned, 0.7) if q > 0 and p < long and t > self.level(n)]
                hurt = [(p, q, max(0, s), t) for p, q, s, t in hurt]
            for (m, ax, l, p, q, s, t) in self.gaps:  # Where two rooms are one.
                if (m, ax, l) == (n, axis, line):
                    u = sorted((start - p, start - q) if turned else (p - start, q - start))
                    h.append((*u, s, t))
            f = f0.to(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
            f.wall(r["wall"], (0, 0.25), (long, 0.25), 0, high + 0.05, 0.5, h + hurt, solid=not outer)
            trim = self.casing
            f.wall(trim, (0.5, 0.57), (long - 0.5, 0.57), 0.05, 0.7, 0.14, [(p - 0.5, q - 0.5, s, t) for p, q, s, t in [*h, *hurt] if s < 0.5], solid=False)
            if r["wains"]:
                low = [(p - 0.5 - 0.55, q - 0.5 + 0.55, s, t) for p, q, s, t in h] + [(p - 0.5, q - 0.5, s, t) for p, q, s, t in hurt]
                f.wall(r["wains"], (0.5, 0.55), (long - 0.5, 0.55), 0.7, 3.4, 0.1, low, solid=False)
                f.wall(trim, (0.5, 0.6), (long - 0.5, 0.6), 3.4, 3.62, 0.24, low, solid=False)
            elif r["ceiling"] and r["wall"].startswith(("paper", "plaster")):
                f.wall(trim, (0.5, 0.6), (long - 0.5, 0.6), high - 0.4, high, 0.2, [(p - 0.5, q - 0.5, s, t) for p, q, s, t in hurt], solid=False)

    def between(self):
        """The floors over the first one."""
        for n in range(2, self.floors + 1):
            z = self.level(n)
            holes = [h for m, *h in self.floor_holes if m == n]
            parts.plate(self.k, "deck_wood", 0, 0, self.w, self.d, z - 0.9, z - 0.06, holes)
            for a, b, c, d in holes:
                g = self.k.ghost()
                for p in ((a - 0.12, b, a, d), (c, b, c + 0.12, d), (a, b - 0.12, c, b), (a, d, c, d + 0.12)):
                    g.box(self.casing, p[0], p[1], z - 1.25, p[2], p[3], z + 0.08)

    def openings(self):
        L = self.look
        o = OUT[L["kind"]]
        lines = {(ax, l): (i, a, b) for i, (ax, l, a, b) in enumerate(self.sides())}
        for q in self.doors:
            here = lines.get((q["axis"], q["line"]))
            z = self.level(q["n"])
            if here:
                f = self.k.to(q["at"] if q["axis"] == "x" else q["line"], q["line"] if q["axis"] == "x" else q["at"], z, (0, 90, 180, -90)[here[0]])
                skin.doorway(f, 0, q["w"], q["h"], q["leaf"], q["swing"], q["trim"] or L["trim"], -o, 0.5, q["both"])
                f.ghost().box("counter_wood", -q["w"] / 2, -o - 0.4, -0.35, q["w"] / 2, 0.5, 0.1)
            else:
                f = self.k.to(q["at"] if q["axis"] == "x" else q["line"], q["line"] if q["axis"] == "x" else q["at"], z, 0 if q["axis"] == "x" else 90)
                skin.doorway(f, 0, q["w"], q["h"], q["leaf"], q["swing"], q["trim"] or self.casing, -0.5, 0.5, q["both"], out=False)
                f.ghost().box("counter_wood", -q["w"] / 2, -0.5, -0.02, q["w"] / 2, 0.5, 0.09)
        for q in self.windows:
            here = lines.get((q["axis"], q["line"]))
            yaw = (0, 90, 180, -90)[here[0]] if here else (0 if q["axis"] == "x" else 90)
            z = self.level(q["n"])
            zz = (z + q["sill"], z + q["sill"] + q["h"])
            if any((ax, l) == (q["axis"], q["line"]) and a - 1 < q["at"] + q["w"] / 2 and b + 1 > q["at"] - q["w"] / 2 and z0 < zz[1] and z1 > zz[0] for ax, l, a, b, z0, z1, _ in self.wounds):
                continue  # It went with the wall.
            f = self.k.to(q["at"] if q["axis"] == "x" else q["line"], q["line"] if q["axis"] == "x" else q["at"], z, yaw)
            small = q["w"] < 3.4 or q["h"] < 4
            skin.sash(f, 0, q["sill"], q["w"], q["h"], q["state"], self.rng, L["trim"], -o, 0.5, shutters=None if small or not here else self.shutters, curtain=None if small else self.curtain, cols=q["cols"], snow=bool(self.snow))

    # ------------------------------------------------------------------ The roof

    def roof(self):
        L, w, d, o = self.look, self.w, self.d, OUT[self.look["kind"]]
        shape, rise = L.get("shape", "gable-x"), L.get("rise", 8)
        kind, mat = L["roof"]
        over = L.get("over", 1.8)
        opts = dict(kind=kind, mat=mat, miss=0.01 + 0.12 * self.broken**2, snow=self.snow, frame="lap_burnt" if "burnt" in L["mat"] else "stud_old", deck="lap_burnt" if "burnt" in L["mat"] else "deck_wood")
        z = self.top + 0.35
        if shape == "flat":
            return self.flat()
        if shape == "gable-y":
            k, a, b = self.k.to(w, 0, 0, 90), d, w  # In it x goes to the north and y to the west.
            sky = [(y0, w - x1, y1, w - x0) for x0, y0, x1, y1 in self.sky]
        else:
            k, a, b = self.k, w, d
            sky = self.sky
        if shape == "shed":  # High in front, low behind.
            t, long = skin.slope_frame(k.to(w, d, 0, 180), -over - o, -o, z, rise, b + 2 * o)
            hs = [q for i, (x0, y0, x1, y1) in enumerate(sky) for q in skin.torn(self.seed + i, w - x1 + over + o, (d - y1 + o) * long / (b + 2 * o), w - x0 + over + o, (d - y0 + o) * long / (b + 2 * o))]
            skin.slope(t, 0, a + 2 * over + 2 * o, -over, long + over, self.rng, holes=hs, **opts)
            self.shed_ends(rise)
            return None
        half = b / 2 + o
        g = k.ghost()
        for side in (0, 1):
            f = k if side == 0 else k.to(a, b, 0, 180)
            e = 0 if shape == "hip" else 1
            t, long = skin.slope_frame(f, 0, -o, z, rise, half)
            grow = long / half
            hs, bare = [], []
            for i, (x0, y0, x1, y1) in enumerate(sky):
                if side:
                    x0, y0, x1, y1 = a - x1, b - y1, a - x0, b - y0
                if y0 < b / 2:
                    hs += skin.torn(self.seed * 5 + i, x0, (y0 + o) * grow, x1, min(long, (y1 + o) * grow) if y1 < b / 2 else long + 0.05)
            for i in range(int(self.broken * 4.4)):
                u, v = self.rng.uniform(0, a - 5), self.rng.uniform(0, long * 0.8)
                bare += skin.torn(self.seed * 11 + i + side * 50, u, v, u + self.rng.uniform(4, 9), v + self.rng.uniform(2.5, 5))
            bare += [(p - 1.2, q, r + 1.2, s) for p, q, r, s in hs]
            if e:
                u0, u1, clip = -over - o, a + over + o, None
            else:
                u0, u1 = -over - o, a + over + o
                run = lambda v: half * v / long  # How far from the eaves, seen from above.
                clip = lambda v, run=run: (-o + run(v), a + o - run(v))
            skin.slope(t, u0, u1, -over, long, self.rng, holes=hs, bare=bare, clip=clip, **opts)
            q = t.ghost()
            if e:  # Boards at its edges
                q.box(L["trim"], u0, -over - 0.12, -0.95, u1, -over + 0.05, 0.02)
                for x in (u0 - 0.12, u1 - 0.1):
                    q.box(L["trim"], x, -over - 0.12, -1.0, x + 0.22, long, 0.1)
            else:
                c = clip(-over)
                q.box(L["trim"], c[0], -over - 0.12, -0.95, c[1], -over + 0.05, 0.02)
        if shape == "hip":
            for side in (0, 1):
                f = k.to(0, b, 0, -90) if side == 0 else k.to(a, 0, 0, 90)
                t, long = skin.slope_frame(f, 0, -o, z, rise, half)
                run = lambda v: half * v / long
                clip = lambda v, run=run: (-o + run(v), b + o - run(v))
                skin.slope(t, -over - o, b + over + o, -over, long, self.rng, clip=clip, **opts)
                c = clip(-over)
                t.ghost().box(L["trim"], c[0], -over - 0.12, -0.95, c[1], -over + 0.05, 0.02)
            apex, m = z + rise, "snow" if self.snow else mat
            for x, y, c in ((-o, -o, half - o), (-o, b + o, half - o), (a + o, -o, a - half + o), (a + o, b + o, a - half + o)):
                s, u = (1 if x < 0 else -1), (1 if y < 0 else -1)
                v = -over * half / math.hypot(rise, half)
                g.beam(m, (x + s * v, y + u * v, z + v * rise / half + 0.15), (c, b / 2, apex + 0.1), 0.7, 0.35)
            if a - 2 * half + 2 * o > 0.5:
                g.box(m, half - o, b / 2 - 0.45, apex - 0.1, a - half + o, b / 2 + 0.45, apex + 0.3)
            return None
        # The ridge
        u0, u1 = -over - o, a + over + o
        cut = [(min(x0, x1), max(x0, x1), 0, 9) for x0, y0, x1, y1 in sky if y0 < b / 2 < y1]
        for p, q in skin.spans(u0, u1, 1, 2, cut):
            m = "snow" if self.snow else mat if kind != "shake" else "shake"
            y, r = b / 2, rise / half
            g.prism(m, [(y - 0.7, z + rise - 0.7 * r + 0.3), (y, z + rise + 0.32), (y + 0.7, z + rise - 0.7 * r + 0.3), (y + 0.7, z + rise - 0.7 * r + 0.1), (y, z + rise + 0.1), (y - 0.7, z + rise - 0.7 * r + 0.1)], "x", p, q)
        return None

    def shed_ends(self, rise):
        """The walls over the low line of a roof with one slope."""
        L, w, d, o = self.look, self.w, self.d, OUT[self.look["kind"]]
        z = self.top
        g = self.k.ghost()
        m = L["mat"] if L["kind"] == "flat" else "sheath"
        for x in (0, w):
            a, b = (x - o, x) if x == 0 else (x, x + o)
            g.prism(m, [(-o, z), (d + o, z), (-o, z + rise)], "x", a, b)
        g.box(m, -o, -o, z, w + o, 0, z + rise)
        if L["kind"] != "flat":
            skin.batten(self.k, L["mat"] if L["kind"] == "batten" else "lap_brown", -o, w + o, z, z + rise, [], self.rng, -0.5)
            for i in (1, 3):
                axis, line, a, b = self.sides()[i]
                f = self.k.to(a[0], a[1], 0, 90 if i == 1 else -90)
                top = (lambda s: z + rise * (1 - (s + o) / (d + 2 * o))) if i == 1 else (lambda s: z + rise * (1 - (d - s + o) / (d + 2 * o)))
                skin.batten(f, L["mat"] if L["kind"] == "batten" else "lap_brown", -o, d + o, z, z + rise, [], self.rng, -0.5, 0.01, top)

    def flat(self):
        """A flat roof with a low wall around it; that of the front can be higher, for the name."""
        L, w, d, o = self.look, self.w, self.d, OUT[self.look["kind"]]
        z, k = self.top, self.k
        front, edge = L.get("front", 3.0), 2.2
        sky = [q for i, (a, b, c, e) in enumerate(self.sky) for q in skin.torn(self.seed + i, a, b, c, e)]
        parts.plate(k, "deck_wood", 0, 0, w, d, z - 0.1, z + 0.35, sky)
        parts.plate(k.ghost(), "tar", 0, 0, w, d, z + 0.35, z + 0.5, [(a - 0.4, b, c + 0.4, e) for a, b, c, e in sky])
        for x in np.arange(3, w, 4):
            for a, b in skin.spans(0, d, x - 0.2, x + 0.2, [(b, e, a, c) for a, b, c, e in sky if self.rng.random() < 0.6]):
                if b - a > 2 and (a < 0.5 or b > d - 0.5):
                    k.ghost().box("stud_old", x - 0.2, a, z - 1.1, x + 0.2, b, z - 0.1)
        for i, (axis, line, a, b) in enumerate(self.sides()):
            f = k.to(a[0], a[1], 0, (0, 90, 180, -90)[i])
            long, e = math.dist(a, b), o if axis == "x" else 0
            high = z + (front if i == 0 else edge)
            if L["kind"] == "flat":
                f.box(L["mat"], -e, -o, z, long + e, 0, high)
            else:
                f.box("sheath", -e, -0.5, z, long + e, 0, high)
                if L["kind"] == "batten":
                    skin.batten(f, L["mat"], -e, long + e, z, high, [], self.rng, -0.5, 0.02)
                else:
                    skin.lap(f, L["mat"], -e, long + e, z, high, [], self.rng, -0.5, 0.03, None, L.get("old"))
                f.ghost().box(L["trim"], -e, 0, z + 0.4, long + e, 0.1, high)
                for c, s in ((-e, 1), (long + e, -1)):
                    p, q = sorted((c - s * (0.38 if axis == "x" else 0.0), c + s * 0.75))
                    f.ghost().box(L["trim"], p, -0.9, z, q, -0.5, high)
            f.ghost().box(L["trim"] if L["kind"] != "flat" else "footing", -e - 0.35, -o - 0.4, high, long + e + 0.35, 0.3, high + 0.4)
            if self.snow:
                f.ghost().box("snow", -e - 0.3, -o - 0.3, high + 0.4, long + e + 0.3, 0.2, high + 0.8, 0.15)
        if self.snow:
            noise = shapes.Noise(self.seed, (11, 0.6), (5, 0.4))
            shapes.heap(k, "snow", (0.1, 0.1, w - 0.1, d - 0.1), lambda x, y: 0 if any(a - 1 < x < c + 1 and b - 1 < y < e + 1 for a, b, c, e in self.sky) else 0.7 + noise(x + y + 100) * 0.4, 3.0, self.seed, 0.05, z + 0.5)


# ------------------------------------------------------------------------------- What goes with a house


def stairs(k, w, rise, run, mat="floor_oak", side="trim_white", rails=(True, True), solid_below=False):
    """A wooden flight that goes up to +y from the origin, centred in x."""
    n = max(2, round(rise / 1.05))
    h, d = rise / n, run / n
    g = k.ghost()
    for i in range(n):
        g.box(side, -w / 2 + 0.1, i * d + 0.02, max(0, i * h - (0 if solid_below else 0.5)), w / 2 - 0.1, i * d + 0.14, (i + 1) * h - 0.14)
        g.box(mat, -w / 2, i * d - 0.12, (i + 1) * h - 0.14, w / 2, (i + 1) * d + 0.1, (i + 1) * h)
    for s in (-1, 1):
        x = s * w / 2
        a, b = sorted((x, x - s * 0.16))
        low = [(0, 0), (d, 0), (run, rise - h - 0.9), (run, rise)] if not solid_below else [(0, 0), (run, 0), (run, rise)]
        g.prism(side, [*low, (0, h)], "x", a, b)
        if rails[0 if s < 0 else 1]:
            c = x - s * 0.2
            for i in range(0, n, 2):
                g.box(side, c - 0.09, (i + 0.5) * d - 0.09, (i + 1) * h, c + 0.09, (i + 0.5) * d + 0.09, (i + 1) * h + 2.9)
            g.beam("cab_wood", (c, 0.3 * d, h + 2.9), (c, run - 0.4 * d, rise + 2.75), 0.28, 0.24)
            g.box(side, c - 0.22, -0.05, 0, c + 0.22, 0.39, h + 3.4)
    a = math.atan2(rise, run)
    m = np.eye(4)
    c, s = math.cos(a), math.sin(a)
    m[1:3, 1:3] = [[c, -s], [s, c]]
    k.collide(-w / 2, 0, -0.8, w / 2, math.hypot(rise, run), 0, m)


def steps(k, x, y, yaw, w, high, mat="deck_wood", rails=False, deep=1.2):
    """Some steps against a floor that is at `high`: its edge is at y = 0 and one comes from -y."""
    f = k.to(x, y, 0, yaw)
    n = max(1, math.ceil(high / 0.8))
    for i in range(n):
        z = high * (n - i) / (n + 1) if n > 0 else high
        f.box(mat, -w / 2, -(i + 1) * deep, -0.5, w / 2, -i * deep, z, 0 if mat.startswith(("slab", "footing")) else 0.05)
    if rails:
        for s in (-1, 1):
            g = f.ghost()
            q = s * (w / 2 - 0.2)
            g.box("trim_white", q - 0.15, -n * deep + 0.2, 0, q + 0.15, -n * deep + 0.5, 3.6)
            g.beam("trim_white", (q, -n * deep + 0.35, 3.5), (q, 0, high + 3.4), 0.2, 0.3)


def railing(k, a, b, z, mat="trim_white", rng=None, high=3.4, solid=True, gone=0.08):
    """Balusters between two rails."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    long = float(np.hypot(*d))
    f = k.to(a[0], a[1], z, math.degrees(math.atan2(d[1], d[0])))
    g = f.ghost()
    g.box(mat, 0, -0.18, high - 0.25, long, 0.18, high)
    g.box(mat, 0, -0.1, 0.35, long, 0.1, 0.6)
    n = max(2, round(long / 0.95))
    for i in range(1, n):
        if rng is not None and rng.random() < gone:
            continue
        x = long * i / n
        g.box(mat, x - 0.09, -0.09, 0.6, x + 0.09, 0.09, high - 0.25)
    if solid:
        f.collide(0, -0.15, 0, long, 0.15, high)


def porch(h, side=0, a=None, b=None, deep=7, gate=None, roof=True, rail=True, posts=None, mat="deck_wood", high=None, wide=7, steps_mat=None, kind=None):
    """A porch along a side (0 south, 1 east, 2 north, 3 west), from a to b of it; gate: where its steps are, along it."""
    side = {1: 3, 3: 1}.get(side, side) if h.flip else side
    axis, line, p, q = h.sides()[side]
    long = math.dist(p, q)
    a, b = 0 if a is None else a, long if b is None else b
    if h.flip:
        a, b, gate = long - b, long - a, None if gate is None else long - gate
    gate = (a + b) / 2 if gate is None else gate
    o = OUT[h.look["kind"]] + (0.3 if h.look["kind"] != "flat" else 0)
    f = h.k.to(p[0], p[1], 0, (0, 90, 180, -90)[side])
    z, trim, rng = h.base, h.look["trim"], h.rng
    y0 = -o - deep
    under = min(h.top - z - 1.6, 11.2)  # Its roof goes under the eaves.
    rise = 1.5
    high = high or under - rise - 1.0
    g = f.ghost()
    n = max(1, round((b - a) / 1.0))
    for i in range(n):  # Its boards
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        if rng.random() < 0.05 * h.broken * 2 and abs((x0 + x1) / 2 - gate) > 4:
            continue
        g.box(mat, x0 + 0.03, y0 - 0.2, z - 0.35, x1 - 0.03, -o + 0.1, z - 0.05 + rng.uniform(0, 0.05))
    stilts = h.footing == "stilts"
    f.collide(a, y0 - 0.2, z - 1 if stilts else -0.4, b, -o + 0.3, z)
    g.box("stud_old", a, y0, z - 1.1, b, y0 + 0.5, z - 0.35)
    for c in (a, b - 0.4):
        g.box("stud_old", c, y0, z - 1.1, c + 0.4, -o, z - 0.35)
    m = posts or max(2, round((b - a) / 9) + 1)
    at = [a + 0.45 + (b - a - 0.9) * i / (m - 1) for i in range(m)]
    if min(abs(x - gate) for x in at) < wide / 2 + 0.3:  # None of them where one goes in.
        at = [x for x in at if abs(x - gate) > wide / 2 + 0.3] + [gate - wide / 2 - 0.4, gate + wide / 2 + 0.4]
        at = sorted(x for x in at if a <= x <= b)
    for x in at:
        if stilts:
            f.rod("bark_dead", (x, y0 + 0.5, -2.5), (x, y0 + 0.5, z - 0.4), 0.45, 0.4, 8)
        else:
            g.box("footing", x - 0.6, y0 - 0.1, -0.8, x + 0.6, y0 + 1.1, z - 1.1)
        if roof:
            f.box(trim, x - 0.32, y0 + 0.18, z, x + 0.32, y0 + 0.82, z + high, 0.05)
            g.box(trim, x - 0.5, y0, z, x + 0.5, y0 + 1, z + 0.5)
            g.box(trim, x - 0.5, y0, z + high - 0.6, x + 0.5, y0 + 1, z + high)
            for s in (-1, 1):
                g.beam(trim, (x + s * 0.2, y0 + 0.5, z + high - 2.2), (x + s * 1.7, y0 + 0.5, z + high - 0.2), 0.22, 0.3)
        else:
            f.box(trim, x - 0.3, y0 + 0.2, z, x + 0.3, y0 + 0.8, z + 3.8)
    if rail:
        ends = sorted([*at, gate - wide / 2, gate + wide / 2])
        for u, v in zip(ends, ends[1:]):
            if v - u > 1.2 and not (abs((u + v) / 2 - gate) < wide / 2):
                railing(f, (u, y0 + 0.5), (v, y0 + 0.5), z, trim, rng, gone=0.05 + 0.2 * h.broken)
        for x in (a + 0.45, b - 0.45):
            railing(f, (x, y0 + 0.8), (x, -o), z, trim, rng, gone=0.05 + 0.2 * h.broken)
    steps(f, gate, y0 - 0.2, 0, wide, z, steps_mat or mat)
    if roof:
        f.box(trim, a, y0 + 0.2, z + high, b, y0 + 0.8, z + high + 0.7)
        run = deep - 0.4
        kd, mt = kind or h.look["roof"]
        t, l = skin.slope_frame(f, a - 0.8, y0 + 0.2, z + high + 1.0, rise, run)
        skin.slope(t, 0, b - a + 1.6, -1.2, l + 0.35, rng, kind=kd, mat=mt, miss=0.02 + 0.1 * h.broken**2, snow=h.snow, rafters=3, frame="stud_old")
        t.ghost().box(trim, 0, -1.32, -0.9, b - a + 1.6, -1.15, 0.02)
    return f, y0


def chimney(k, x, y, w, d, z1, mat="brick_old", z0=-0.8, broken=False, seed=1):
    k.box(mat, x - w / 2, y - d / 2, z0, x + w / 2, y + d / 2, z1)
    if broken:
        rng = np.random.default_rng(seed)
        for _ in range(5):
            shapes.chunk(k.ghost(), rng, mat, x + rng.uniform(-w, w) * 0.35, y + rng.uniform(-d, d) * 0.35, z1, rng.uniform(0.7, 1.3))
        return
    g = k.ghost()
    g.box("footing", x - w / 2 - 0.25, y - d / 2 - 0.25, z1, x + w / 2 + 0.25, y + d / 2 + 0.25, z1 + 0.4)
    g.box("iron_old", x - w / 4, y - d / 4, z1 + 0.4, x + w / 4, y + d / 4, z1 + 1.3)


def stovepipe(k, x, y, z0, z1, r=0.32):
    g = k.ghost()
    g.rod("iron_old", (x, y, z0), (x, y, z1), r, sides=10)
    g.rod("iron_old", (x, y, z1 + 0.1), (x, y, z1 + 0.6), r * 2, 0.1, 10)
    for i in range(3):
        a = 2.1 * i
        g.beam("iron_old", (x + math.cos(a) * r, y + math.sin(a) * r, z1 - 0.1), (x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5, z1 + 0.15), 0.06)
