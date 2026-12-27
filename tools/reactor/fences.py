"""The double fence of the plant with its watchtowers and its gate, and the one that the liquidators put around reactor 2."""

import math

import numpy as np

import base
import kit
import parts
import plan
import shapes

STEP = 20.0


def props(store):
    if "FenceBay" in store.props:
        return
    for name, high, wires, mat in (("FenceBay", 12, True, "steel_light"), ("FenceInner", 10, False, "steel_light"), ("FenceZone", 9.5, True, "rust")):
        p = kit.prop(store, name)  # 20 long along x, from its first post; outside is -y.
        g = p.ghost()
        for x in (0, 10):
            g.block("coping", x, 0, -0.2, 1.3, 1.3, 0.6)
            g.rod(mat, (x, 0, 0.3), (x, 0, high), 0.24, sides=6)
            if wires:
                for s in (-1, 1):
                    g.beam(mat, (x, 0, high - 0.1), (x, s * 1.4, high + 1.8), 0.17)
        g.box("wire_mesh", 0, -0.04, 0.3, 20, 0.04, high - 0.3)
        for z in (0.5, high * 0.52, high - 0.3):
            g.rod(mat, (0, 0, z), (20, 0, z), 0.13, sides=5, caps=False)
        if wires:
            for s in (-1, 1):
                for i in (0.3, 0.65, 1):
                    g.rod(mat, (0, s * 1.4 * i, high + 1.8 * i), (20, s * 1.4 * i, high + 1.8 * i), 0.055, sides=4, caps=False)
            # The coil of razor wire between both arms.
            turns = 14
            pts = [(20 * t / (turns * 7), math.cos(t * 2 * math.pi / 7) * 0.85, high + 1.25 + math.sin(t * 2 * math.pi / 7) * 0.85) for t in range(turns * 7 + 1)]
            for a, b in zip(pts, pts[1:]):
                g.beam("steel_light", a, b, 0.07)
        p.collide(0, -0.25, 0, 20, 0.25, high + (1.6 if wires else 0))
    for name, words, mat, ink in (("SignZone", "RADIATION\nDO NOT ENTER", "steel_yellow", "paint_black"), ("SignFence", "NUCLEAR SITE\nKEEP OUT", "steel_red", "paint_white")):
        p = kit.prop(store, name).ghost()  # On a fence behind it.
        parts.sign(p, words, 0, -0.12, 5.6, 6.4, 3.2, 0, mat, ink)
    p = kit.prop(store, "Watch")  # Watchtower: its cabin looks to -y; the ladder is at +y.
    g = p.ghost()
    for x in (-4.6, 4.6):
        for y in (-4.6, 4.6):
            p.block("coping", x, y, 0, 2.6, 2.6, 1.2, 0.15)
            g.beam("steel_slate", (x, y, 1), (x * 0.92, y * 0.92, 30), 0.9)
            p.collide(x - 0.7, y - 0.7, 0, x + 0.7, y + 0.7, 30)
    for i in range(3):
        z0, z1 = 1 + i * 9.6, 1 + (i + 1) * 9.6
        q = [(-4.4, -4.4), (4.4, -4.4), (4.4, 4.4), (-4.4, 4.4)]
        for a, b in zip(q, q[1:] + q[:1]):
            g.beam("steel_slate", (*a, z0), (*b, z1), 0.35)
            g.beam("steel_slate", (*b, z0), (*a, z1), 0.35)
            g.beam("steel_slate", (*a, z1), (*b, z1), 0.5)
    parts.plate(p, "steel_dark", -8, -8, 8, 8, 30, 30.8, [(-1.8, 4.6, 1.8, 7.6)])
    parts.rail(p, [(-1.9, 7.8), (-7.8, 7.8), (-7.8, -7.8), (7.8, -7.8), (7.8, 7.8), (1.9, 7.8)], 30.8, 3.6, bars=2)
    c = p.to(0, -1, 30.8)
    for a, b, hh in (((-5, -5), (5, -5), [(1, 9, 3.4, 7.6)]), ((5, -5), (5, 5), [(1, 9, 3.4, 7.6)]), ((5, 5), (-5, 5), [(3, 7, 0, 7.6)]), ((-5, 5), (-5, -5), [(1, 9, 3.4, 7.6)])):
        w = c.wall("clad", a, b, 0, 9, 0.5, hh)
        for h in hh:
            if h[2]:
                parts.window(w.to((h[0] + h[1]) / 2, 0, h[2]), h[1] - h[0], h[3] - h[2], 2, 1, glass="glass_armor")
    c.box("steel_slate", -6.4, -6.4, 9, 6.4, 6.4, 9.7)
    g.box("steel", -6.7, -7.7, 39.6, 6.7, 5.7, 40)
    for x in (-5, 5):
        h = p.to(x, -8.2, 36.6).ghost()
        h.rod("steel_dark", (0, 0, 0), (0, -1.5, -0.5), 0.9, 1.1, 12)
        h.rod("glow", (0, -1.5, -0.5), (0, -1.56, -0.52), 0.95, sides=12)
        h.beam("steel_dark", (0, -0.3, 0), (0, 2.4, 0.6), 0.3)
    p.light(0, -10, 36, (1, 0.95, 0.84), 1.8, 60)
    parts_ladder(p)


def parts_ladder(p):
    g = p.ghost()
    for s in (-1, 1):
        g.box("steel", s * 1.1 - 0.12, 6.0, 0, s * 1.1 + 0.12, 6.4, 34)
    for i in range(26):
        g.rod("steel", (-1.1, 6.2, 0.7 + i * 1.3), (1.1, 6.2, 0.7 + i * 1.3), 0.1, sides=6, caps=False)
    for z in (9, 18.5, 28):
        for s in (-1, 1):
            g.box("steel", s * 1.1 - 0.1, 4.2, z, s * 1.1 + 0.1, 6.2, z + 0.25)


def around(k, rect, name, gaps, rng=None, broken=0.0, signs=None, flip=False):
    """Bays along the four sides. gaps: (x, y, how wide), where there is none. broken: how many are down, near reactor 2."""
    x0, y0, x1, y1 = rect
    for ax, ay, bx, by in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        long = math.hypot(bx - ax, by - ay)
        n = round(long / STEP)
        s = long / n / STEP
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        for i in range(n):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            mx, my = ax + (bx - ax) * (i + 0.5) / n, ay + (by - ay) * (i + 0.5) / n
            if any(max(abs(mx - g[0]), abs(my - g[1])) < g[2] for g in gaps):
                continue
            far = math.hypot(mx - plan.BLAST[0], my - plan.BLAST[1])
            down = rng is not None and rng.random() < broken * max(0, 1.15 - far / 560)
            down = down and not (name == "FenceZone" and mx > plan.EXCLUSION[2] - 1 and my < 30)  # By the control it stands, or nobody would go in there.
            f = k.to(x, y, 0, yaw)
            if down:  # The wave laid it on the ground, away from the reactor.
                d = np.array([mx - plan.BLAST[0], my - plan.BLAST[1]])
                e = np.array([math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))])  # Its outer side.
                t = math.radians(rng.uniform(58, 84)) * (1 if d @ e > 0 else -1)
                m = np.eye(4)
                m[1:3, 1:3] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
                f = f.tilt(m)
            store = k.store
            m = f.m.copy()
            m[:3, 0] *= s
            store.instances.append((k.zone, name, m if abs(s - 1) > 0.002 else f.m, None))
            if signs and i % 6 == 3 and not down:
                f.put(signs, STEP / 2 * s, 0, 0)
                if signs == "SignZone":
                    f.put(signs, STEP / 2 * s, 0, 0, 180)


def gate(k):
    """The main entrance: canopy over both lanes, the booth of the guards, and the gates, pushed open."""
    x, y = plan.GATES["main"]
    k = k.of("Entrada principal").to(x, y)
    g = k.ghost()
    for sx in (-1, 1):
        for yy in (-3, 21):
            k.box("smooth", sx * 21 - 1.6, yy - 1.6, 0, sx * 21 + 1.6, yy + 1.6, 19, 0.25)
            g.box("stained_dark", sx * 21 - 2, yy - 2, 0, sx * 21 + 2, yy + 2, 3.6, 0.2)
            g.box("plate_yellow", sx * 19.35 - 0.1, yy - 1.5, 3.8, sx * 19.35 + 0.1, yy + 1.5, 8)
    k.box("wall", -26, -7, 19, 26, 25, 22.6)
    g.box("clad", -26.3, -7.3, 19.5, 26.3, 25.3, 22.2)
    g.box("coping", -26.6, -7.6, 22.6, 26.6, 25.6, 23.3)
    k.box("steel_navy", -24, -6.6, 23.3, 24, -5.8, 29.5)
    g.text("paint_white", "VISIONARY", 5, -6.6, 26.3, 2.6, font="STENCIL")
    g.text("paint_white", "NUCLEAR POWER PLANT", 5, -6.6, 24.2, 1.6)
    shapes.plaque(k, -17.6, -6.6, 26.4, 0, 2.5)
    for u in (-12, 12):
        for v in (3, 15):
            k.put("PanelLamp", u, v, 19)
    for s in (-1, 1):
        for q, yy in ((-1, 0), (1, 14)):  # Leaves of both fences, folded against the inner side.
            f = k.to(s * 19.45, yy - 1.3, 0.12, 90)
            w = f.ghost()
            for z in (0.4, 5, 10.4):
                w.beam("steel_light", (0, 0, z), (13.4, 0, z), 0.4)
            for u in (0.2, 6.7, 13.2):
                w.beam("steel_light", (u, 0, 0.2), (u, 0, 10.6), 0.4, up=(1, 0, 0))
            w.box("wire_mesh", 0.2, -0.04, 0.4, 13.2, 0.04, 10.4)
            f.collide(0, -0.3, 0, 13.4, 0.3, 10.6)
    # The barrier of each lane: that of the entrance was broken by the convoy, and hangs.
    for s, up in ((-1, True), (1, False)):
        b = k.to(s * 16, 17, 0)
        b.block("steel_yellow", 0, 0, 0, 1.8, 1.8, 4)
        tip = np.array([s * -4.6, 0, 14.6]) if up else np.array([s * 1.5, -5, 0.5])
        a = np.array([0, 0, 3.6])
        for i in range(6):
            b.ghost().beam("paint_red" if i % 2 else "paint_white", a + (tip - a) * i / 6, a + (tip - a) * (i + 1) / 6, 0.5, 0.7)
    # The booth.
    x, y = (a - b for a, b in zip(plan.BUILDINGS["gatehouse"][2:4], plan.GATES["main"]))
    h = k.to(x, y)
    h.box("coping", -20, -15, 0, 20, 15, 0.7, 0.15)
    b = h.to(0, 0, 0.7)
    for a, c, hh in (((-16, -11), (16, -11), [(3, 13, 3.4, 9), (18, 29, 3.4, 9)]), ((16, -11), (16, 11), [(6, 16, 3.4, 9)]), ((16, 11), (-16, 11), [(4, 14, 3.4, 9), (22, 27.6, 0, 9)]), ((-16, 11), (-16, -11), [(2, 20, 3.4, 9)])):
        w = b.wall("wall", a, c, 0, 12, 1.0, hh)
        for u, v, z0, z1 in hh:
            if z0:
                parts.window(w.to((u + v) / 2, 0, z0), v - u, z1 - z0, 3 if v - u > 9 else 2, 1, glass="glass_armor")
            else:
                parts.doorway(w.to((u + v) / 2, 0, 0), v - u, z1, 1.0, "Door", 70)
        w.ghost().wall("clad", (0, -0.6), (math.dist(a, c), -0.6), 0.6, 2.8, 0.2, [q for q in hh if q[2] < 3], solid=False)
    b.box("steel_slate", -18, -13, 12, 18, 13, 13)
    b.ghost().box("clad", -18.3, -13.3, 12.2, 18.3, 13.3, 14)
    b.ghost().box("epoxy_dark", -15.5, -10.5, 0, 15.5, 10.5, 0.06)
    b.ghost().box("ceiling", -15.5, -10.5, 11.8, 15.5, 10.5, 12)
    for u in (-8, 8):
        b.put("PanelLamp", u, 0, 11.8)
    parts.sign(b, "SECURITY", 0, -11.5, 10.5, 9, 1.8, 0, "steel_navy")
    k.mark("Guard", 12, 26, 0.1, 0)


def build(k):
    props(k.store)
    rng = np.random.default_rng(9)
    x0, y0, x1, y1 = plan.FENCE
    gaps = [(*plan.GATES["main"], 26), (*plan.GATES["service"], 22), (*plan.GATES["breach"], 24)]
    f = k.of("Cerca doble")
    around(f, plan.FENCE, "FenceBay", gaps, rng, 0.0, "SignFence")
    around(f, (x0 + 14, y0 + 14, x1 - 14, y1 - 14), "FenceInner", [(g[0] + (14 if g[0] < -800 else 0), g[1] + (14 if g[1] < -400 else 0), g[2]) for g in gaps])
    z = k.of("Cerca de exclusión")
    around(z, plan.EXCLUSION, "FenceZone", [*[(*q, 22) for q in plan.OPENINGS], (*plan.WASH_GATE, 11)], rng, 0.55, "SignZone")
    t = k.of("Torres de vigilancia")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for x, y, a in ((x0 + 7, y0 + 7, -45), (cx, y0 + 7, 0), (x1 - 7, y0 + 7, 45), (x1 - 7, cy, 90), (x1 - 7, y1 - 7, 135), (cx, y1 - 7, 180), (x0 + 7, y1 - 7, -135), (x0 + 7, cy + 40, -90)):
        t.put("Watch", x, y, 0, a)
        t.mark("Guard", x, y, 30.8, a)
        t.to(x, y, 0, a).mark("Ladder", 0, 6.2, 0, 180, height=30.8, width=2.2)
    gate(k)
