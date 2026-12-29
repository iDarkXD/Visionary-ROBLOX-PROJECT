"""What stands in the quarry: the workshop of the carts, the crusher, the machines, the stairs, the office and the crane of the rim."""

import math

import numpy as np

import gear
import lib
import machines
import parts
import plan
import stone
from probe import Probe

BOTTOM = plan.L1


class Ground:
    """The pit, as somebody sees it who walks around it."""

    def __init__(self, k):
        self.rock = Probe(*k.store.pit)

        f, zs = self.rock.f, self.rock.axes[2]
        n = f.shape[2]
        top = n - 1 - np.argmax((f > 0)[:, :, ::-1], axis=2)  # The highest rock of each column
        up = np.minimum(top + 1, n - 1)
        i, j = np.indices(top.shape)
        a, b = f[i, j, top], f[i, j, up]
        self.map = (zs[top] + np.where(up > top, a / np.maximum(a - b, 1e-6), 0) * self.rock.step).astype(float)

    def at(self, x, y, top=8.0):
        """The height of the ground there."""
        if top < 8.0:
            return top - self.rock.far((x, y, top), (0, 0, -1), 100, 0.2)
        return float(self.heights(x, y))

    def heights(self, x, y):
        u = np.clip((np.asarray(x, float) - self.rock.low[0]) / self.rock.step, 0, self.map.shape[0] - 1.001)
        v = np.clip((np.asarray(y, float) - self.rock.low[1]) / self.rock.step, 0, self.map.shape[1] - 1.001)
        i, j = u.astype(int), v.astype(int)
        s, t = u - i, v - j
        m = self.map
        return (m[i, j] * (1 - s) + m[i + 1, j] * s) * (1 - t) + (m[i, j + 1] * (1 - s) + m[i + 1, j + 1] * s) * t

    def profile(self, degrees):
        """Its height from the middle to the rim, in one direction."""
        a = math.radians(degrees)
        r = np.arange(40, 262, 0.75)
        return r, self.heights(math.cos(a) * r, math.sin(a) * r)

    def ledge(self, degrees, level):
        """Where the flat of a step begins and ends: its edge over the drop, and the foot of the next wall. Level 0 is the rim."""
        r, h = self.profile(degrees)
        z = -plan.RISE * level
        on = np.flatnonzero(np.abs(h - z) < 4.2)
        # The longest stretch
        cuts = np.split(on, np.flatnonzero(np.diff(on) > 2) + 1)
        best = max(cuts, key=len)
        return r[best[0]], r[best[-1]]


def polar(degrees, r):
    a = math.radians(degrees)
    return math.cos(a) * r, math.sin(a) * r


# ------------------------------------------------------------------------------- The rim


def flights(k, land):
    """Stairs of steel down the five steps, for those who go on foot."""
    k = k.of("Escaleras")
    d = plan.STAIRS
    out = []
    for level in range(plan.STEPS):
        edge, _ = land.ledge(d, level)
        x, y = polar(d, edge + 1.6)
        top = land.at(*polar(d, edge + 4.5)) + 0.25
        front = edge - 3.2  # Where the platform ends and the steps begin.
        run = 18.0
        for _ in range(4):
            low = land.at(*polar(d, front - run)) + 0.05
            run = (top - low) * 1.12
        x, y = polar(d, front - run)
        g = k.to(x, y, low, d - 90)
        parts.stairs(g, 5.0, top - low, run, "plate", "rust_dark", "open", rail_mat="mustard_old")
        q = g.ghost()
        long = edge + 5.0 - front
        g.box("plate", -2.7, run, top - low - 0.3, 2.7, run + long, top - low)
        parts.rail(g, [(-2.65, run), (-2.65, run + long - 1.5)], top - low, 3.4, "mustard_old", 2, 4, 0.11)
        parts.rail(g, [(2.65, run), (2.65, run + long - 1.5)], top - low, 3.4, "mustard_old", 2, 4, 0.11)
        for t in (0.45, 0.72, 1.0):  # Legs
            yy = run * t
            for e in (-1, 1):
                px, py = polar(d, front - run + yy)
                b = math.radians(d - 90)
                gx, gy = px + math.cos(b) * e * 2.7, py + math.sin(b) * e * 2.7
                foot = land.at(gx, gy, min(8.0, low + (top - low) * t - 1.0)) - low - 0.8
                q.box("rust_dark", e * 2.7 - 0.22, yy - 0.22, foot, e * 2.7 + 0.22, yy + 0.22, (top - low) * t - 0.4)
            q.box("rust_dark", -2.7, yy - 0.15, (top - low) * t - 0.9, 2.7, yy + 0.15, (top - low) * t - 0.45)
        # Loose stones do not stay in the way.
        out.append((front - run, edge))
        if level == 0:
            parts.sign(q, "HOLD THE RAIL", 2.75, run + 3.0, top - low + 2.6, 3.8, 1.3, 90, "mustard", "paint_black", 0.5)
    return out


def rope_fence(k, land):
    """Posts and two steel ropes along the edge."""
    q = k.of("Borde").ghost()
    for a0, a1 in ((14, 40), (49, 132), (-70, -24)):
        last = None
        for d in np.arange(a0, a1, 2.6):
            edge, _ = land.ledge(d, 0)
            x, y = polar(d, edge + 5.0)
            z = land.at(x, y)
            gear.log(q, "timber_dark", (x, y, z - 1), (x, y, z + 3.6), 0.3, 8)
            here = np.array((x, y, z))
            if last is not None:
                for h in (1.9, 3.2):
                    mid = (last + here) / 2 + (0, 0, h - 0.22)
                    q.rod("rope_steel", last + (0, 0, h), mid, 0.08, sides=5, caps=False)
                    q.rod("rope_steel", mid, here + (0, 0, h), 0.08, sides=5, caps=False)
                c = (last + here) / 2
                yaw = math.degrees(math.atan2(here[1] - last[1], here[0] - last[0]))
                w = float(np.linalg.norm(here - last)) / 2
                k.of("Borde").to(*c, yaw).collide(-w, -0.2, 0, w, 0.2, 3.4)
            last = here


def gate(k, land):
    """Where the road comes in: two posts with the name of the place, and a barrier that is up."""
    k = k.of("Acceso")
    x = 287.0
    g = k.to(x, 0, 0)
    q = g.ghost()
    for e in (-1, 1):
        z = land.at(x, e * 16.5)
        g.box("concrete_old", -1.6, e * 16.5 - 1.6, z - 1, 1.6, e * 16.5 + 1.6, z + 2.4, 0.15)
        gear.log(q, "timber_dark", (0, e * 16.5, z + 2), (0, e * 16.5, 23), 0.85, 12)
        g.collide(-0.8, e * 16.5 - 0.8, z, 0.8, e * 16.5 + 0.8, 23)
        q.beam("timber_dark", (0, e * 16.0, 15.2), (0, e * 10.4, 20.0), 0.7)
    gear.log(q, "timber_dark", (0, -19, 21.4), (0, 19, 21.4), 0.8, 12)
    s = q.to(0.95, 0, 0, 90)
    s.box("timber", -12.5, -0.35, 17.2, 12.5, 0.35, 20.7, 0.08)
    for u in (-10, 10):
        for w in (-0.2, 0.2):
            s.box("rail", u - 0.25, -0.45, 17.0, u + 0.25, 0.45, 21.6)
    s.text("paint_white", "RED HOLLOW QUARRY", 0, -0.4, 18.25, 1.75, font="STENCIL")
    s.to(0, 0, 0, 180).text("paint_white", "DRIVE SAFELY", 0, -0.4, 18.25, 1.75, font="STENCIL")
    # Barrier
    z = land.at(x + 6, 14.2)
    g.box("mustard_old", 5.0, 13.2, z - 0.4, 7.0, 15.2, z + 4.0, 0.12)
    a, b = np.array((6.0, 12.9, z + 3.5)), np.array((6.0, 1.0, z + 25))
    for i in range(8):
        q.beam("paint_white" if i % 2 else "red_paint", a + (b - a) * i / 8, a + (b - a) * (i + 1) / 8, 0.4, 0.55)
    q.beam("steel_dark", a, a - (b - a) * 0.12, 0.7, 1.0)
    # The box of the guard
    bx, by = 14.0, -23.0
    z = land.at(x + bx, by)
    h = k.to(x + bx, by, z)
    o = h.ghost()
    h.box("concrete_old", -4.4, -4.4, -1.5, 4.4, 4.4, 0.3)
    for p0, p1, holes in (((-4, -4), (4, -4), [(1.5, 6.5, 3.6, 7.2)]), ((4, -4), (4, 4), [(1.5, 6.5, 3.6, 7.2)]), ((4, 4), (-4, 4), [(1.6, 6.4, 0.3, 7.8)]), ((-4, 4), (-4, -4), [(1.5, 6.5, 3.6, 7.2)])):
        h.wall("shed_sheet", p0, p1, 0.3, 9.0, 0.3, holes)
    for w0, w1, yaw in ((0, -4, 0), (4, 0, 90), (-4, 0, 90)):
        parts.window(h.to(w0, w1, 3.6, yaw), 5, 3.6, 2, 1, "steel_dark", "glass_dark", 0.25, 0.4, 0.16)
    h.box("rust_dark", -5.2, -5.2, 9.0, 5.2, 5.6, 9.4, 0.08)
    h.put("Chair", 0.4, -1.0, 0.3, 200)
    o.box("timber", -3.8, -3.8, 3.1, 3.8, -2.4, 3.35)
    o.box("timber_dark", -3.6, -3.7, 0.3, -3.3, -2.5, 3.1)
    o.box("timber_dark", 3.3, -3.7, 0.3, 3.6, -2.5, 3.1)
    h.collide(-3.8, -3.8, 0.3, 3.8, -2.4, 3.35)
    h.put("AmmoBox", 2.4, -3.1, 3.35, 10)
    k.mark("Loot", x + bx + 2.4, by - 3.1, z + 3.35, 10, container="AmmoBox")
    h.put("PanelLamp", 0, 0, 9.0)
    parts.sign(q, "ALL VISITORS\nREPORT TO OFFICE", 0.8, 16.5, 7.4, 5.4, 2.6, 90, "steel_green", "paint_white", 0.55)
    parts.sign(q, "DANGER\nDEEP PIT", 0.8, -16.5, 7.4, 4.4, 2.8, 90, "red_paint", "paint_white", 0.8)
    # What is left of the fence.
    for y0, y1 in ((20, 33), (-52, -30)):
        ys = np.arange(y0, y1 + 0.1, 5.5)
        for y in ys:
            z = land.at(x - 1, y)
            q.rod("rust_dark", (-1, y, z - 0.6), (-1, y, z + 8), 0.2, sides=8)
        for y2, y3 in zip(ys, ys[1:]):
            z = land.at(x - 1, (y2 + y3) / 2)
            for h in (0.9, 2.3, 3.7, 5.1, 6.5, 7.7):
                q.rod("rust_dark", (-1, y2, z + h), (-1, y3, z + h), 0.1, sides=5)
            g.collide(-1.2, y2, z, -0.8, y3, z + 8)


def office(k, land):
    """The house of the quarry, 40 x 30. Its door looks to the pit."""
    k = k.of("Oficina")
    ox, oy, yaw, long, wide, high = plan.OFFICE
    ground = min(land.at(ox + u, oy + v) for u in (-14, 0, 14) for v in (-14, 0, 14))
    f = ground + 1.6
    g = k.to(ox, oy, f, yaw)
    q = g.ghost()
    w, d, h = long / 2, wide / 2, 11.0
    g.box("concrete_old", -w - 0.5, -d - 0.5, -3.4, w + 0.5, d + 0.5, -0.12)
    g.box("wood_old", -w, -d, -0.12, w, d, 0.0)
    door = (10.0, 15.2)  # Along the front, from its left corner.
    fronts = [(door[0], door[1], 0, 8.7), (18.5, 25.5, 3.4, 7.8), (29, 36, 3.4, 7.8)]
    back = [(5, 12, 3.4, 7.8), (28, 35, 3.4, 7.8)]
    left = [(8, 15, 3.4, 7.8), (18, 25, 3.4, 7.8)]
    right = [(4.0, 9.2, 0, 8.7), (19, 25, 3.4, 7.8)]
    for a, b, holes, windows in (((-w, -d), (w, -d), fronts, 1), ((w, d), (-w, d), back, 1), ((-w, d), (-w, -d), left, 1), ((w, -d), (w, d), right, 1)):
        o = g.wall("shed_sheet", a, b, 0, h, 0.5, holes)
        for h0, h1, z0, z1 in holes:
            if z0 > 0:
                parts.window(o.to((h0 + h1) / 2, 0, z0), h1 - h0, z1 - z0, 3, 2, "timber_dark", "glass", 0.3, 0.7, 0.18)
            else:
                parts.doorway(o.to((h0 + h1) / 2, 0, 0), h1 - h0, z1, 0.5, "DoorWood", 84, "timber_dark")
    for x in (-w, w):
        for y in (-d, d):
            q.box("timber_dark", x - 0.5, y - 0.5, -0.2, x + 0.5, y + 0.5, h)
    for y in (-d - 0.32, d + 0.02):
        q.box("timber_dark", -w, y, h - 0.8, w, y + 0.3, h)
    # Roof with two slopes
    for e in (-1, 1):
        slope = lambda u, e=e: 0.0
        m = _slope(e, d + 2.4, h - 0.55, 4.6, w + 1.8)
        q.tilt(m).wavy("shed_dark", 0, math.hypot(d + 2.4, 4.6), 0, 2 * w + 3.6, slope, pitch=1.4, deep=0.2, thick=0.08)
    for x in (-w, w):
        for s in (1, -1):
            q.mesh("timber", [(x, -d, h - 0.02), (x, d, h - 0.02), (x, 0, h + 3.55)], [(0, 1, 2)[::s]])
    g.collide(-w - 1.5, -d - 2, h + 0.1, w + 1.5, d + 2, h + 1.0)
    g.collide(-w - 1.5, -6, h + 1.0, w + 1.5, 6, h + 3.4)
    q.box("ceiling", -w + 0.25, -d + 0.25, h - 0.2, w - 0.25, d - 0.25, h - 0.04)
    q.rod("rust_dark", (10, 6, h + 1), (10, 6, h + 7.2), 0.55, sides=12)
    q.rod("rust_dark", (10, 6, h + 7.15), (10, 6, h + 7.8), 1.0, 0.2, sides=12)
    # Porch with its steps
    px = -w + (door[0] + door[1]) / 2
    g.box("wood_old", px - 6, -d - 6.4, -0.4, px + 6, -d - 0.25, -0.05)
    for x in (px - 5.7, px + 5.7):
        gear.log(q, "timber_dark", (x, -d - 6.1, -3), (x, -d - 6.1, 8.7), 0.35, 8)
        g.collide(x - 0.3, -d - 6.4, 0, x + 0.3, -d - 5.8, 8.7)
    q.tilt(_lean(px - 6.8, -d - 7.2, 8.6, 13.6, 7.2, 1.3)).wavy("shed_dark", 0, 7.35, 0, 13.6, lambda u: 0.0, pitch=1.4, deep=0.2, thick=0.08)
    parts.rail(g, [(px - 5.7, -d - 0.4), (px - 5.7, -d - 6.1), (px - 2.6, -d - 6.1)], -0.05, 3.2, "timber_dark", 2, 6, 0.16)
    parts.rail(g, [(px + 5.7, -d - 0.4), (px + 5.7, -d - 6.1), (px + 2.6, -d - 6.1)], -0.05, 3.2, "timber_dark", 2, 6, 0.16)
    drop = f - 0.05 - land.at(*(g.m @ (px, -d - 8.5, 0, 1))[:2])
    parts.stairs(g.to(px, -d - 6.4 - drop * 1.5, -0.05 - drop), 5.0, drop, drop * 1.5, "timber", "timber_dark", "open", (False, False))
    bx, by = w, -d + 6.6  # And those of the back door.
    drop = f - land.at(*(g.m @ (w + 6, by, 0, 1))[:2])
    g.box("wood_old", w + 0.25, by - 3.2, -0.4, w + 4.2, by + 3.2, -0.05)
    for y in (by - 2.8, by + 2.8):
        q.box("timber_dark", w + 3.6, y - 0.25, -3.4, w + 4.1, y + 0.25, -0.4)
    parts.stairs(g.to(w + 4.2 + drop * 1.5, by, -drop, 90), 5.0, drop - 0.05, drop * 1.5, "timber", "timber_dark", "open", (False, False))
    parts.sign(q, "SITE OFFICE", px, -d - 6.4, 7.85, 11.9, 1.5, 0, "steel_green", "paint_white", 1.0)
    # Rooms: that of everybody, that of the boss, and that of the clothes.
    g.wall("wood_light", (6, -d + 0.25), (6, d - 0.25), 0, h - 0.2, 0.4, [(6.0, 11.2, 0, 8.7), (20.5, 25.7, 0, 8.7)])
    g.wall("wood_light", (6.2, 1), (w - 0.25, 1), 0, h - 0.2, 0.4)
    for y in (-d + 0.25 + 8.6, -d + 0.25 + 23.1):
        parts.doorway(g.to(6, y, 0, 90), 5.2, 8.7, 0.4, "DoorWood", 80, "timber_dark")

    def loot(name, x, y, turn, z=0.0):
        g.put(name, x, y, z, turn)
        p = (g.m @ (x, y, z, 1))[:3]
        k.mark("Loot", *p, yaw + turn, container=name)

    for x, y, turn in ((-14.5, 9.2, 0), (-5.2, 9.2, 0)):
        g.put("OfficeDesk", x, y, 0, turn)
        g.put("Chair", x, y - 3.4, 0, 180)
    for x in (-18.0, -15.4):
        loot("FilingCabinet", -w + 1.7, x + 16.0, 90)
    # The table with the plan of the pit
    g.box("timber", -7.6, -6.4, 3.0, 1.2, -0.8, 3.3, 0.05)
    for x in (-7.2, 0.8):
        for y in (-6.0, -1.2):
            q.box("timber_dark", x - 0.3, y - 0.3, 0, x + 0.3, y + 0.3, 3.0)
    q.box("linen", -6.8, -5.8, 3.3, -0.2, -1.6, 3.33)
    for i, r in enumerate((1.9, 1.55, 1.2, 0.85, 0.5)):  # The five steps, drawn.
        ring = [(math.cos(a) * r * 1.35 - 3.5, math.sin(a) * r - 3.7, 3.345) for a in np.linspace(0, 2 * math.pi, 22, endpoint=False)]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            q.beam("paint_black", a, b, 0.05, 0.02)
    q.box("red_paint", -5.6, -3.5, 3.33, -5.3, -3.2, 3.42)
    g.put("Helmet", 0.4, -5.2, 3.3, 30)
    g.put("Lantern", 0.4, -1.8, 3.3)
    g.put("Whiteboard", -9.8, d - 0.27, 3.4)
    g.put("Bookcase", 2.2, d - 0.3, 0, 0)
    g.put("Bin", 4.2, -d + 2.0, 0)
    loot("WallMedkit", 5.35, -1.2, -90, 4.6)
    g.put("Extinguisher", -w + 0.3, -d + 4.6, 0.6, 90)
    # The boss
    g.put("ChiefDesk", 13.2, 8.4, 0, 0)
    g.put("Armchair", 13.2, 11.8, 0, 0)
    g.put("Chair", 11.4, 4.6, 0, 180)
    loot("FilingCabinet", w - 1.8, 12.9, 0)
    loot("Locker", 8.0, 13.2, 0)
    # The clothes
    g.put("LockerBank", 13.4, 0.75, 0, 0)
    loot("Locker", 7.6, -13.0, 180)
    loot("Locker", 10.2, -13.0, 180)
    g.put("Bench", 13.2, -6.6, 0, 0)
    loot("WoodenCrate", 14.0, -12.6, 180)
    for x in (-13, -2):
        g.put("PanelLamp", x, 2, h - 0.2)
    g.put("PanelLamp", 13, 8, h - 0.2)
    g.put("PanelLamp", 13, -7, h - 0.2)
    g.put("BunkerLamp", px + 4.4, -d - 0.28, 7.6, 0)
    # Beside it: water, and what keeps the light on.
    x, y = (g.m @ (-w + 6.5, d + 8.0, 0, 1))[:2]
    k.put("Generator", x, y, land.at(x, y) - 0.05, yaw + 180, 0.7)
    return g


def _slope(e, run, low, rise, half):
    """The slope of a roof with its ridge on x: u goes down from the ridge."""
    down = np.array((0, e * run, -rise))
    down /= np.linalg.norm(down)
    along = np.array((1.0, 0, 0)) * (-e)
    up = np.cross(down, along)
    if up[2] < 0:
        along, up = -along, -up
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = down, along, up
    m[:3, 3] = (-half if along[0] > 0 else half, 0, low + rise)
    return m


def _lean(x, y, z, wide, run, rise):
    """The slope of a porch: from its low edge up to the wall."""
    up_ = np.array((0, run, rise))
    up_ /= np.linalg.norm(up_)
    along = np.array((-1.0, 0, 0))
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = up_, along, np.cross(up_, along), (x + wide, y, z)
    return m


# ------------------------------------------------------------------------------- The bottom


def shed(k, land):
    """Where the carts are mended: the rails go through it."""
    k = k.of("Taller")
    cx, cy, long, wide, high = plan.SHED
    g = k.to(cx, cy, BOTTOM)
    q = g.ghost()
    w, d, h = long / 2, wide / 2, high - 3.2
    for i in range(5):
        x = -w + i * long / 4
        for e in (-1, 1):
            g.box("concrete_old", x - 0.9, e * d - 0.9, -1.5, x + 0.9, e * d + 0.9, 0.5, 0.1)
            q.steel("rust_dark", (x, e * d, 0.4), (x, e * d, h), 0.8, 0.9)
            g.collide(x - 0.4, e * d - 0.4, 0, x + 0.4, e * d + 0.4, h)
            q.steel("rust_dark", (x, e * (d + 0.3), h), (x, 0, h + 3.0), 0.5, 0.8)
            q.beam("rust_dark", (x, e * d, h - 2.6), (x, e * (d - 3), h - 0.1), 0.35)
        q.beam("rust_dark", (x, -d, h - 0.1), (x, d, h - 0.1), 0.35, 0.45)
        q.beam("rust_dark", (x, 0, h), (x, 0, h + 2.9), 0.3)
    for e in (-1, 1):
        for t in (0.05, 0.5, 0.95):
            q.beam("rust_dark", (-w - 1, e * d * (1 - t), h + 3.0 * t + 0.35), (w + 1, e * d * (1 - t), h + 3.0 * t + 0.35), 0.3, 0.35)
        sheet = q.tilt(_slope(e, d + 1.4, h + 0.22, 3.3, w + 1.4))
        for i in range(8):
            if (e, i) in ((1, 2), (-1, 6)):  # The wind took two.
                continue
            sheet.wavy(("shed_sheet", "shed_dark", "shed_pale")[(i * 5 + (e > 0)) % 3], 0, d + 1.9 + 0.2 * (i % 2), i * 4.35, i * 4.35 + 4.5, lambda u, i=i: 0.05 * (i % 2), pitch=1.2, deep=0.18, thick=0.07)
        # Side walls, in sheets that do not all reach the floor.
        for i in range(8):
            if (e, i) in ((-1, 3),):
                continue
            x = -w + i * 4
            low = (0.1, 0.1, 0.6, 0.1)[i % 4]
            g.box(("shed_sheet", "shed_pale", "shed_dark")[(i * 7 + (e < 0)) % 3], x + 0.02, e * (d + 0.45) - 0.1 + 0.06 * (i % 2), low, x + 3.98, e * (d + 0.45) + 0.1 + 0.06 * (i % 2), h - 0.2)
        for z in (3.0, 8.0):
            q.beam("rust_dark", (-w, e * (d + 0.25), z), (w, e * (d + 0.25), z), 0.25, 0.3)
    g.collide(-w - 1, -d - 1, h + 0.5, w + 1, d + 1, h + 1.4)
    g.box("concrete_old", -w - 0.6, -d - 0.6, -1.2, w + 0.6, -4.2, 0.16)
    g.box("concrete_old", -w - 0.6, 4.2, -1.2, w + 0.6, d + 0.6, 0.16)
    f = 0.16

    def loot(name, x, y, turn, z=f):
        g.put(name, x, y, z, turn)
        k.mark("Loot", cx + x, cy + y, BOTTOM + z, turn, container=name)

    # North side: benches and tools. South side: wheels, iron and boxes.
    g.put("PartsWall", -9.6, d - 0.1, f)
    g.put("Lathe", 1.0, d - 2.2, f)
    g.put("DrillPress", 7.0, d - 2.0, f, 10)
    loot("ToolCart", 10.8, d - 2.2, 0)
    loot("Locker", 14.2, d - 1.6, 0)
    g.put("SupplyRack", -9.8, -d + 0.1, f, 180)
    loot("WoodenCrate", 4.6, -d + 2.6, 178)
    loot("ToolCart", 9.8, -d + 2.2, 180)
    g.put("Barrel", 13.0, -d + 1.9, f)
    g.put("Barrel", 14.4, -d + 4.2, f, 50)
    g.put("Jerrycan", 12.2, -d + 4.1, f, 40)
    for i in range(3):  # Wheels of carts against the wall
        a = 0.22
        q.rod("cart_dark", (-3.2 + i * 1.5, -d + 1.5, f + 0.95), (-3.2 + i * 1.5 + 0.3, -d + 1.5, f + 0.98), 0.95, sides=18)
        q.rod("rail_top", (-3.25 + i * 1.5, -d + 1.5, f + 0.95), (-3.2 + i * 1.5 + 0.35, -d + 1.5, f + 0.98), 0.25, sides=10)
    # A cart on the rails, with a chain hoist over it.
    k.put("OreCartGrey", cx - 3, cy, BOTTOM, 0, tag="cart")
    k.put("OreCart", cx + 9, cy, BOTTOM, 180, tag="cart")
    q.steel("rust_dark", (-8.2, 0, h - 0.4), (0.2, 0, h - 0.4), 0.5, 0.6)
    q.box("mustard_old", -3.6, -0.6, h - 1.7, -2.4, 0.6, h - 0.35, 0.1)
    q.rod("rail", (-3, 0, 7.6), (-3, 0, h - 1.7), 0.09, sides=5)
    q.box("cart_dark", -3.25, -0.25, 7.0, -2.75, 0.25, 7.7, 0.06)
    for x in (-8, 8):
        for y in (-7.5, 7.5):
            g.put("CageLamp", x, y, h + 0.9)
            q.rod("steel_dark", (x, y, h + 0.8), (x, y, h + 1.55), 0.05, sides=4)
    s = q.to(-w - 0.15, 0, 0, -90)
    parts.sign(s, "CART SHOP 1", 0, 0, h + 0.9, 8.4, 1.8, 0, "steel_green", "paint_white", 1.05)
    parts.sign(q.to(w + 0.15, 0, 0, 90), "CART SHOP 1", 0, 0, h + 0.9, 8.4, 1.8, 0, "steel_green", "paint_white", 1.05)


def works(k, land):
    """The end of the rails, the crusher and its piles."""
    m = k.of("Trituradora")
    # Carts are tipped into a hopper under the floor, and a belt takes the stone up.
    tx, ty = plan.TIP + 5.5, 18.0
    g = m.to(tx, ty, BOTTOM)
    q = g.ghost()
    for x0, y0, x1, y1 in ((-4.6, -4.6, -3.8, 4.6), (3.8, -4.6, 4.6, 4.6), (-4.6, -4.6, 4.6, -3.8), (-4.6, 3.8, 4.6, 4.6)):
        g.box("concrete_old", x0, y0, -2, x1, y1, 1.0, 0.1)
    for x in np.arange(-3.6, 3.7, 0.9):
        q.box("rail", x - 0.12, -3.9, 0.55, x + 0.12, 3.9, 0.95)
    g.collide(-3.9, -3.9, 0, 3.9, 3.9, 0.95)
    q.box("coal", -3.8, -3.8, -0.4, 3.8, 3.8, 0.1)
    rng = np.random.default_rng(4)
    for i in range(26):
        s = rng.uniform(0.7, 1.7)
        stone.put(q, ("rock_red", "ore_host", "hematite_red")[i % 3], stone.chip(rng, (s, s, s * 0.8), 11), (rng.uniform(-3, 3), rng.uniform(-3, 3), 0.95 + s * 0.25), stone.turned(rng))
    cx, cy, turn = plan.CRUSHER
    a = np.array((tx, ty + 5.4, BOTTOM + 1.6))
    b = np.array((cx, cy, BOTTOM + 19.6))
    d = (b - a)[:2] / np.linalg.norm((b - a)[:2])
    b[:2] -= d * 2.2
    machines.belt(m, a, b, 3.2, feet=BOTTOM)
    machines.crusher(m.to(cx, cy, 0, turn), BOTTOM)
    # From under it, two belts: broken stone and dust.
    c = m.to(cx, cy, 0, turn)
    for (x0, y0), (x1, y1), top, mat, stones, r, h, seed in (((3.4, 1.2), (24.5, 3.5), 12.5, "stock_red", "rock_red", 9.0, 9.2, 5), ((-3.4, 1.2), (-23.5, -2.5), 11.5, "stock_grey", "wall_pale", 8.2, 8.0, 9)):
        p0, p1 = (c.m @ (x0, y0, 0, 1))[:2], (c.m @ (x1, y1, 0, 1))[:2]
        machines.belt(m, (*p0, BOTTOM + 3.6), (*p1, BOTTOM + top), 2.6, feet=BOTTOM)
        e = (p1 - p0) / np.linalg.norm(p1 - p0)
        q0 = p1 + e * 1.6
        machines.heap(m, mat, *q0, BOTTOM, r, h, seed, stones)


def vehicles(k, land):
    k = k.of("Maquinas")
    machines.library(k.store)
    k.put("HaulTruck", 10, -15, BOTTOM + 0.1, 172, tag="vehicle")
    k.put("HaulLoad", 10, -15, BOTTOM + 0.1, 172)
    k.put("Excavator", 36, -1, BOTTOM + 0.05, 3, tag="vehicle")
    machines.heap(k, "scree", 62, 0.5, BOTTOM - 0.4, 9, 6, 21, "rock_red")
    a, b = land.ledge(128, 2)
    x, y = polar(128, (a + b) / 2)
    k.put("DrillRig", x, y, land.at(x, y) + 0.05, 128, tag="vehicle")
    for i in range(6):  # The holes it made, with their stakes.
        u, v = polar(128 + 5 + i * 1.6, b - 6)
        z = land.at(u, v)
        k.ghost().rod("timber_old", (u, v, z - 0.4), (u, v, z + 2.6), 0.12, sides=5)
        k.ghost().box("red_paint", u - 0.05, v, z + 1.9, u + 0.05, v + 1.0, z + 2.6)
    cx, cy, turn = plan.CRANE
    k.of("Grua").put("QuarryCrane", cx, cy, land.at(cx, cy), turn)
    for x, y, yaw in ((44, -20, 118), (-31, 45, 205), (-40, -10, 60)):
        k.put("LightTower", x, y, land.at(x, y), yaw)
        a = math.radians(yaw - 90)
        k.light(x + math.cos(a) * 3, y + math.sin(a) * 3, land.at(x, y) + 20, (1, 0.93, 0.8), 1.6, 60)
    for d, level, yaw in ((64, 1, 0), (170, 1, 0)):
        a, b = land.ledge(d, level)
        x, y = polar(d, a + 7)
        k.put("LightTower", x, y, land.at(x, y), d - 90)


def water(k, land):
    """The water of the pit, and the pump that takes it to a tank."""
    k = k.of("Sumidero")
    x, y, r = plan.SUMP
    level = BOTTOM - 0.75
    k.ghost().prism("water_mine", [(x + math.cos(a) * r, y + math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], "z", level - 0.2, level)
    k.mark("Water", x, y, level, 0, radius_x=r * 0.8, radius_y=r * 0.8)
    px, py = x + 12.5, y + 9
    z = land.at(px, py)
    k.put("Pump", px, py, z, 30)
    q = k.ghost()
    q.pipe("rust", [(px - 1.5, py - 1.0, z + 1.2), (px - 4.5, py - 3.4, z + 1.0), (x + 3, y + 3, BOTTOM - 1.6)], 0.32)
    tx, ty = px + 7.2, py + 3.2  # Tank, lying on two feet.
    z = land.at(tx, ty)
    g = k.to(tx, ty, z, 62)
    for u in (-3.4, 3.4):
        g.box("concrete_old", u - 0.6, -2.4, -1, u + 0.6, 2.4, 2.0)
    g.ghost().rod("rust", (-5.6, 0, 4.3), (5.6, 0, 4.3), 2.7, sides=22)
    for u in (-3.4, 0, 3.4):
        g.ghost().rod("rust_dark", (u - 0.15, 0, 4.3), (u + 0.15, 0, 4.3), 2.78, sides=22)
    g.collide(-5.6, -2.4, 1.8, 5.6, 2.4, 7)
    e = (g.m @ (-3.0, 0, 7.0, 1))[:3]
    q.pipe("rust", [(px + 1.8, py + 0.6, z + 1.5), (px + 3.2, py + 1.4, z + 1.5), (px + 3.2, py + 1.4, z + 8.4), (e[0], e[1], z + 8.4), (e[0], e[1], z + 6.6)], 0.28)


def odds(k, land, stairs):
    """Containers, cut stone, veins in the walls, and stones that fell."""
    rng = np.random.default_rng(31)
    c = k.of("Contenedores")
    lib.load(k.store, "WoodenCrate", "MilitaryCrate")
    for x, y, yaw, name in ((-4, -55, 4, "Container1"), (255, -100, 25, "Container2")):
        c.put(name, x, y, land.at(x, y) + 0.05, yaw)
    # Cut stone by the crane
    g = k.of("Piedra cortada")
    for x, y, z, yaw in ((243, -78, 0, 12), (247.5, -87, 0, 9), (245, -82.5, 6.0, 14), (257, -80, 0, 60)):
        low = land.at(x, y) if z == 0 else land.at(245, -82.5) + 6.0
        b = g.to(x, y, low, yaw)
        b.box("cut_stone", -5, -3.2, -0.3 if z == 0 else 0.05, 5, 3.2, 6.0 if z == 0 else 6.05, 0.25)
    # Ore that can be seen in the walls
    v = k.of("Minerales")
    many = 0
    for level, d, name in ((1, 20, "Iron"), (1, 112, "Coal"), (1, -110, "Iron"), (2, 60, "Copper"), (2, 150, "Iron"), (2, -62, "Coal"), (3, 100, "Iron"), (3, 26, "Coal"), (4, 118, "Copper"), (4, 60, "Iron"), (4, 200, "Coal"), (5, 105, "Iron"), (5, 27, "Copper"), (5, 248, "Coal"), (5, 335, "Iron")):
        a, b = land.ledge(d, level) if level < 5 else (0, 56)
        x, y = polar(d, max(a + 6, b - 9))
        z = land.at(x, y)
        for more in (0, 6, -6, 12, -12):
            hit = land.rock.wall((x, y, z + 4.6), math.radians(d + more), 34)
            if hit and abs(hit[3][2]) < 0.6:
                q, yaw, _, n = hit
                q = q - n * 0.35
                s = rng.uniform(0.95, 1.25)
                v.put("Ore" + name, *q, yaw, s)
                v.mark("Ore", *q, yaw, mineral=name, kind="Wall", spent=False)
                many += 1
                break
    print("veins of the pit", many)
    # Fallen stones: at the foot of the walls, never in the road, the stairs or by what is built.
    s = k.of("Rocas")
    busy = [(50, -28, 10), (plan.OFFICE[0], plan.OFFICE[1], 34), (plan.CRANE[0], plan.CRANE[1], 14), (250, -86, 20), (301, -23, 10), (287, 0, 24), (255, -100, 13)]
    count = 0
    for i in range(900):
        if count >= 120:
            break
        level = int(rng.integers(0, 6))
        d = rng.uniform(0, 360)
        if level == 0:
            r = rng.uniform(plan.RIM + 12, plan.EDGE - 6)
        elif level < 5:
            a, b = land.ledge(d, level)
            r = b - abs(rng.normal()) * 6 - 1
            if r < a + 2:
                continue
        else:
            r = rng.uniform(52, 66)
        x, y = polar(d, r)
        side, along, high = plan.HAUL.beside(np.array([x]), np.array([y]))
        z = land.at(x, y)
        if abs(side[0]) < plan.HALF + 5 and abs(z - high[0]) < 9:
            continue
        away = abs((d - plan.STAIRS + 180) % 360 - 180) * math.pi / 180 * r
        if away < 9 or any(math.hypot(x - a, y - b) < c for a, b, c in busy) or x > 262 and abs(y) < 19:
            continue
        if level == 5 and (abs((d - 167 + 180) % 360 - 180) < 36 or math.hypot(x - plan.SUMP[0], y - plan.SUMP[1]) < 24 or 35 < d < 130 or math.hypot(x + 4, y + 55) < 15 or x > 40 and abs(y) < 14):
            continue
        n = land.rock.out((x, y, z - 0.2))
        if n[2] < 0.75:
            continue
        if rng.random() < 0.62:
            s.put(f"Boulder{int(rng.integers(6))}", x, y, z - 0.45, rng.uniform(0, 360), rng.uniform(0.5, 1.5))
        else:
            s.put(f"Rubble{int(rng.integers(3))}", x, y, z - 0.1, rng.uniform(0, 360), rng.uniform(0.7, 1.3))
        count += 1
    for i in range(400):  # Dry bushes on the rim
        d, r = rng.uniform(0, 360), rng.uniform(plan.RIM + 9, plan.EDGE - 5)
        x, y = polar(d, r)
        if i > 60 or any(math.hypot(x - a, y - b) < c for a, b, c in busy) or x > 250 and abs(y) < 19 or abs((d - plan.STAIRS + 180) % 360 - 180) < 3:
            continue
        s.put("Shrub", x, y, land.at(x, y) - 0.2, rng.uniform(0, 360), rng.uniform(0.5, 1.0))
    # Boards along the way down
    for d, r, words, mat, ink in ((-20, None, "LOW GEAR", "mustard", "paint_black"), (-95, None, "TRUCKS\nHAVE PRIORITY", "mustard", "paint_black")):
        x, y = polar(d, 100)
        best = min((np.hypot(*(plan.HAUL.at(u)[0][:2] - np.array(polar(d, np.hypot(*plan.HAUL.at(u)[0][:2]))))), u) for u in np.arange(40, plan.HAUL.long - 30, 2))
        p, t = plan.HAUL.at(best[1])
        left = np.array((-t[1], t[0], 0))
        q = p + left * (plan.HALF - 1.2)
        z = land.at(q[0], q[1], p[2] + 9)
        yaw = math.degrees(math.atan2(-t[1], -t[0])) + 90
        b = k.of("Acceso").to(q[0], q[1], z, yaw).ghost()
        b.rod("rust_dark", (0, 0, -0.8), (0, 0, 7.6), 0.16, sides=6)
        parts.sign(b, words, 0, -0.08, 5.6, 5.0, 2.6, 0, mat, ink, 0.62)


def build(k):
    machines.library(k.store)
    lib.load(k.store, "Locker", "WoodenCrate", "MilitaryCrate", "ToolCart", "FilingCabinet", "AmmoBox", "Chair", "Bench", "WallMedkit")
    land = Ground(k)
    stairs = flights(k, land)
    rope_fence(k, land)
    gate(k, land)
    office(k, land)
    shed(k, land)
    works(k, land)
    vehicles(k, land)
    water(k, land)
    odds(k, land, stairs)
