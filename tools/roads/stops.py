"""Where who travelled used to stop: two petrol stations, a motel, a rest area, a diner, a stop for lorries, a control of the militia and the
depot of the snowploughs. One can go into every room of them.

Each one stands on its lot: x along the road, y away from it (the road is at -y), the origin in the middle and on the pavement.
"""

import math

import numpy as np

import kit
import net as nets
import nets_util as util
import shapes
import vehicles2 as cars
from net import net
from ways import crack, jersey, ragged

YAW = {"F": 0, "B": 180, "L": -90, "R": 90}


# ------------------------------------------------------------------------------- Pieces


def props(store):
    rng = np.random.default_rng(8)
    goods = ("goods_red", "goods_blue", "goods_green", "goods_yellow", "goods_white", "goods_brown")
    for v in range(3):  # Shelves of a shop, looted
        p = kit.prop(store, f"ShopShelf{v}")
        g = p.ghost()
        p.box("steel_grey", -5, -1.7, 0, 5, 1.7, 0.7)
        g.box("steel_grey", -5, -0.12, 0.7, 5, 0.12, 5.8)
        for x in (-5, 4.8):
            g.box("steel_grey", x, -0.3, 0.7, x + 0.2, 0.3, 5.8)
        for z in (2.3, 3.9):
            for s in (-1, 1):
                y0, y1 = sorted((s * 0.12, s * 1.5))
                g.box("steel_grey", -4.8, y0, z, 4.8, y1, z + 0.12)
        for z in (0.7, 2.42, 4.02):
            for s in (-1, 1):
                x = -4.6
                while x < 4.2:
                    w = rng.uniform(0.5, 1.1)
                    if rng.random() < (0.2, 0.34, 0.12)[v]:
                        h = rng.uniform(0.5, 1.2)
                        y0, y1 = sorted((s * 0.4, s * 1.25))
                        g.box(rng.choice(goods), x, y0, z, x + w * 0.9, y1, z + h)
                    x += w
        p.collide(-5, -1.5, 0.7, 5, 1.5, 5.8)
    p = kit.prop(store, "Cooler")  # Its back is at y = 0
    g = p.ghost()
    g.box("steel_white_old", -4, -0.3, 0, 4, 0, 9)
    for x in (-4, -0.15, 3.7):
        g.box("steel_white_old", x, -3, 0, x + 0.3, -0.3, 9)
    g.box("steel_white_old", -4, -3, 0, 4, -0.3, 0.8)
    g.box("canopy_red", -4, -3.05, 8, 4, -0.3, 9)
    for z in (2.6, 4.4, 6.2):
        g.box("steel_grey", -3.7, -2.7, z, 3.7, -0.3, z + 0.1)
    g.box("glass_dirty", -3.7, -3, 0.8, -0.15, -2.9, 8)
    for x, z, c in ((1, 0.8, 0), (1.7, 0.8, 1), (2.8, 2.7, 3), (-3, 2.7, 4), (-1, 4.5, 2)):
        g.rod(goods[c], (x, -1.6, z), (x, -1.6, z + 1), 0.28, sides=8)
    p.collide(-4, -3, 0, 4, 0, 9)
    p = kit.prop(store, "Till")
    g = p.ghost()
    p.box("canopy_teal", -7, -1.4, 0, 7, 1.4, 3.3)
    g.box("desk_white", -7.2, -1.6, 3.3, 7.2, 1.6, 3.6)
    g.box("beige_dark", 2, -0.8, 3.6, 4, 0.8, 4.5, 0.15)
    g.box("beige_dark", 2.2, 0.1, 4.5, 3.8, 0.6, 5.5, 0.1)
    g.box("steel_grey", -5.5, -1.2, 3.6, -3.5, -0.2, 4.8)
    p = kit.prop(store, "Booth")  # Two seats and a table; the wall is at y = 0
    g = p.ghost()
    for s in (-1, 1):
        x0, x1 = sorted((s * 2.1, s * 4.1))
        p.box("canopy_red", x0, -5.4, 0, x1, 0, 1.9, 0.12)
        x0, x1 = sorted((s * 3.7, s * 4.3))
        p.box("canopy_red", x0, -5.4, 1.9, x1, 0, 4.8, 0.15)
    p.box("desk_white", -1.6, -5.2, 2.9, 1.6, 0, 3.15, 0.05)
    g.rod("alloy", (0, -3, 0), (0, -3, 2.9), 0.25, sides=8)
    g.rod("alloy", (0, -3, 0), (0, -3, 0.15), 1.1, sides=12)
    p = kit.prop(store, "Stool")
    g = p.ghost()
    g.rod("alloy", (0, 0, 0), (0, 0, 2.5), 0.16, sides=8)
    g.rod("alloy", (0, 0, 0), (0, 0, 0.12), 0.8, sides=12)
    g.rod("canopy_red", (0, 0, 2.5), (0, 0, 2.95), 0.85, sides=12)
    p.collide(-0.7, -0.7, 0, 0.7, 0.7, 2.95)
    p = kit.prop(store, "MotelBed")  # Its head at y = 0
    g = p.ghost()
    p.box("plank", -3.2, -8, 0.3, 3.2, 0, 1.2)
    p.box("goods_white", -3, -7.8, 1.2, 3, -0.3, 2.2, 0.25)
    g.box("canopy_teal", -3.15, -7.9, 1.7, 3.15, -3.4, 2.35, 0.2)
    g.mesh("canopy_teal", [(-3.2, -7.95, 0.5), (3.2, -7.95, 0.5), (3.15, -7.92, 2.2), (-3.15, -7.92, 2.2)], [(0, 1, 2, 3)])
    for x in (-1.5, 1.5):
        g.box("goods_white", x - 1.2, -2.2, 2.2, x + 1.2, -0.6, 2.8, 0.25)
    g.box("plank", -3.4, -0.3, 0, 3.4, 0, 4.4, 0.1)
    p = kit.prop(store, "OldTv")
    g = p.ghost()
    p.box("plank", -2.6, -1.8, 0, 2.6, 0, 2.6, 0.08)
    p.box("beige_dark", -1.5, -1.6, 2.6, 1.5, -0.1, 5.0, 0.15)
    g.box("glass_dark", -1.15, -1.68, 2.95, 0.7, -1.6, 4.7)
    p = kit.prop(store, "Picnic")
    g = p.ghost()
    p.box("plank", -3.6, -1.4, 2.7, 3.6, 1.4, 2.95)
    for s in (-1, 1):
        p.box("plank", -3.6, s * 2.6 - 0.5, 1.5, 3.6, s * 2.6 + 0.5, 1.7)
        for x in (-2.6, 2.6):
            g.beam("plank", (x, s * 1.0, 2.7), (x, s * 2.7, 0), 0.3)
    for x in (-2.6, 2.6):
        g.box("plank", x - 0.15, -2.9, 1.3, x + 0.15, 2.9, 1.5)
    p = kit.prop(store, "IceChest")
    g = p.ghost()
    p.box("steel_white_old", -3.4, -2.2, 0, 3.4, 0, 5.6, 0.15)
    g.box("sign_blue", -3, -2.28, 3.6, 3, -2.2, 5.1)
    g.text("sign_ink", "ICE", 0, -2.28, 3.95, 1.0)
    p = kit.prop(store, "PumpWreck")  # The rest of a pump that someone took with the car
    g = p.ghost()
    p.box("jersey_old", -2.8, -1.8, 0, 2.8, 1.8, 0.7)
    g.box("scrap", -1.2, -0.8, 0.7, 1.2, 0.8, 1.6)
    for x in (-0.6, 0.3, 0.7):
        g.rod("rebar", (x, 0, 1.5), (x * 2, 0.4, 3.1), 0.1, sides=5)
    p = kit.prop(store, "GasSign")
    g = p.ghost()
    for x in (-5, 5):
        p.box("steel_white_old", x - 0.6, -0.6, -3, x + 0.6, 0.6, 33)


def patch(f, mat, x, y, a, b, rng, z=0.05):
    shapes.flat(f.ghost(), mat, [(x + p, y + q) for p, q in ragged(rng, a, b, 11, 0.3)], z - 0.04, z)


def window(f, side, w, d, pos, wide, z0, z1, state, rng, frame="steel_grey"):
    """In its hole. state: whole, broken, boards or empty."""
    at = {"F": (pos, -d / 2), "B": (pos, d / 2), "L": (-w / 2, pos), "R": (w / 2, pos)}[side]
    g = f.to(at[0], at[1], 0, YAW[side]).ghost()
    h = wide / 2
    for x in (-h, h - 0.3):
        g.box(frame, x, -0.55, z0, x + 0.3, 0.55, z1)
    for z in (z0, z1 - 0.3):
        g.box(frame, -h, -0.55, z, h, 0.55, z + 0.3)
    n = max(1, round(wide / 7))
    for i in range(n):
        a, b = -h + wide * i / n + 0.12, -h + wide * (i + 1) / n - 0.12
        if i:
            g.box(frame, a - 0.27, -0.3, z0, a + 0.03, 0.3, z1)
        how = state if state != "mixed" else rng.choice(["whole", "broken", "empty"], p=[0.35, 0.4, 0.25])
        if how == "whole":
            g.box("glass_dirty", a, -0.08, z0 + 0.3, b, 0.08, z1 - 0.3)
            f.to(at[0], at[1], 0, YAW[side]).collide(a, -0.1, z0, b, 0.1, z1)
        elif how == "broken":  # Teeth of glass around
            low, high = z0 + 0.3, z1 - 0.3
            m = 6
            for q in range(m):
                x0, x1 = a + (b - a) * q / m, a + (b - a) * (q + 1) / m
                t = rng.uniform(0.3, 0.42 * (high - low))
                for y, e in ((-0.05, 1), (0.05, -1)):
                    tri = [(x0, y, low), (x1, y, low), ((x0 + x1) / 2 + rng.uniform(-0.3, 0.3), y, low + t)]
                    g.mesh("glass_dirty", tri, [(0, 1, 2) if e > 0 else (2, 1, 0)])
                    if q % 2:
                        tri = [(x0, y, high), (x1, y, high), (x0, y, high - t)]
                        g.mesh("glass_dirty", tri, [(1, 0, 2) if e > 0 else (2, 0, 1)])
        elif how == "boards":
            m = max(2, int((z1 - z0) / 1.7))
            for q in range(m):
                z = z0 + (z1 - z0) * (q + 0.5) / m + rng.uniform(-0.15, 0.15)
                s = rng.uniform(-0.25, 0.25)
                g.beam("plank", (a - 0.5, -0.75, z - s), (b + 0.5, -0.75, z + s), 0.2, 1.15)
            f.to(at[0], at[1], 0, YAW[side]).collide(a, -0.9, z0, b, -0.5, z1)


def building(f, w, d, h, skin, inner, floor, doors=(), windows=(), roof="gravel_grey", hole=None, seed=1, band=None, over=0.0, ceiling="ceiling_old"):
    """A block with rooms: front at -y. doors: (side, pos, width, height, colour of its leaf or None, degrees that it is open)
    windows: (side, pos, width, z0, z1, state). hole: where the roof fell."""
    rng = np.random.default_rng(seed)
    f.box("slab", -w / 2 - 0.4, -d / 2 - 0.4, -1.5, w / 2 + 0.4, d / 2 + 0.4, 0.28)
    f.ghost().box(floor, -w / 2 + 0.6, -d / 2 + 0.6, 0.28, w / 2 - 0.6, d / 2 - 0.6, 0.34)
    top = h + 1.6
    ends = {"F": ((-w / 2, -d / 2), (w / 2, -d / 2), w), "B": ((-w / 2, d / 2), (w / 2, d / 2), w), "L": ((-w / 2, -d / 2), (-w / 2, d / 2), d), "R": ((w / 2, -d / 2), (w / 2, d / 2), d)}
    for side, (a, b, long) in ends.items():
        holes = [(p + long / 2 - q / 2, p + long / 2 + q / 2, 0.3, z) for s, p, q, z, *_ in doors if s == side]
        holes += [(p + long / 2 - q / 2, p + long / 2 + q / 2, z0, z1) for s, p, q, z0, z1, _ in windows if s == side]
        f.wall(skin, a, b, -0.4, top, 0.7, holes)
        i = {"F": (0, 0.55), "B": (0, -0.55), "L": (0.55, 0), "R": (-0.55, 0)}[side]
        cut = 0.35
        a2, b2 = (np.array(a) + i, np.array(b) + i)
        f.ghost().wall(inner, a2, b2, 0.3, h, 0.4, [(p, q, z0, z1) for p, q, z0, z1 in holes], solid=False)
        if band:
            t = f.to(*{"F": (0, -d / 2), "B": (0, d / 2), "L": (-w / 2, 0), "R": (w / 2, 0)}[side], 0, YAW[side]).ghost()
            t.box(band, -long / 2 - 0.45, -0.5, top - 1.9, long / 2 + 0.45, -0.3, top - 0.2)
    for side, p, q, z, mat, turn in doors:
        at = {"F": (p, -d / 2), "B": (p, d / 2), "L": (-w / 2, p), "R": (w / 2, p)}[side]
        g = f.to(at[0], at[1], 0, YAW[side])
        for x in (-q / 2, q / 2 - 0.25):
            g.ghost().box("steel_grey", x, -0.5, 0.3, x + 0.25, 0.85, z)
        g.ghost().box("steel_grey", -q / 2, -0.5, z - 0.25, q / 2, 0.85, z)
        if mat:
            n = 2 if q > 7 and "glass" in mat else 1
            for e in (-1, 1)[:n]:
                leaf = g.to(e * (q / 2 - 0.25), -0.3, 0.32, turn if e < 0 else 180 - turn)
                l = (q - 0.5) / n
                if "glass" in mat:
                    y = 0.12
                    for x0, x1, z0, z1 in ((0, 0.4, 0, z - 0.6), (l - 0.4, l, 0, z - 0.6), (0, l, 0, 0.8), (0, l, z - 1.1, z - 0.6)):
                        leaf.ghost().box("steel_grey", x0, -y, z0, x1, y, z1)
                    leaf.ghost().box("glass_dirty", 0.4, -0.05, 0.8, l - 0.4, 0.05, z - 1.1)
                else:
                    leaf.ghost().box(mat, 0, -0.15, 0, l, 0.15, z - 0.6)
                    for y in (-0.35, 0.35):
                        leaf.ghost().ball("alloy", l - 0.5, y, 3.4, 0.2, 8, 4)
                leaf.collide(0, -0.15, 0, l, 0.15, z - 0.6)
    for side, p, q, z0, z1, state in windows:
        window(f, side, w, d, p, q, z0, z1, state, rng)
    # Roof
    x0, y0, x1, y1 = -w / 2 + 0.3 - over, -d / 2 + 0.3 - over, w / 2 - 0.3 + over, d / 2 - 0.3 + over
    rects = [(x0, y0, x1, y1)]
    if hole:
        a, b, c, e = hole
        rects = [(x0, y0, a, y1), (c, y0, x1, y1), (a, y0, c, b), (a, e, c, y1)]
    for a, b, c, e in rects:
        if c - a > 0.1 and e - b > 0.1:
            f.box("slab", a, b, h, c, e, h + 0.8)
            f.ghost().box(roof, a, b, h + 0.8, c, e, h + 0.95)
            f.ghost().box(ceiling, a, b, h - 0.15, c, e, h)
    if hole:
        a, b, c, e = hole
        for _ in range(int(((c - a) + (e - b)) * 0.8)):
            side = rng.integers(4)
            u = rng.uniform()
            x, y = [(a, b + (e - b) * u), (c, b + (e - b) * u), (a + (c - a) * u, b), (a + (c - a) * u, e)][side]
            v = np.array([(1, 0, -0.5), (-1, 0, -0.5), (0, 1, -0.5), (0, -1, -0.5)][side], float)
            shapes.bar(f.ghost(), rng, np.array([x, y, h + 0.2]), np.array([x, y, h + 0.6]), v, (1.0, 3.4), 0.1)
            shapes.chunk(f.ghost(), rng, "broken", x, y, h - 0.1, rng.uniform(0.9, 2.0), flatness=0.7)
        cx, cy = (a + c) / 2, (b + e) / 2
        for _ in range(3):
            shapes.slab_piece(f, rng, "slab", cx + rng.uniform(-0.2, 0.2) * (c - a), cy + rng.uniform(-0.2, 0.2) * (e - b), 0.34, (c - a) * 0.42, (e - b) * 0.42, 0.8, rng.uniform(8, 26), bars=4)
        for _ in range(22):
            shapes.chunk(f.ghost(), rng, "rubble", rng.uniform(a, c), rng.uniform(b, e), 0.34, rng.uniform(0.4, 1.8))
    return rng


def awning(f, x0, y0, x1, y1, z, mat, posts, thick=2.6, fallen=None):
    """The roof over the pumps. fallen: the corner that came down, as (sx, sy)."""
    g = f
    drop = lambda x, y: 0.0
    if fallen:
        sx, sy = fallen
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        drop = lambda x, y: max(0.0, sx * (x - cx) / ((x1 - x0) / 2) + sy * (y - cy) / ((y1 - y0) / 2) - 0.25) * (z / 1.75) * 0.94
    n, m = 8, 5
    X, Y = np.linspace(x0, x1, n + 1), np.linspace(y0, y1, m + 1)
    under, top = {}, {}
    pts = []
    for lift in (0, thick):
        for y in Y:
            for x in X:
                pts.append((x, y, z - drop(x, y) + lift))
    w = n + 1
    base_ = w * (m + 1)
    lower, upper, rim = [], [], []
    for j in range(m):
        for i in range(n):
            a = j * w + i
            lower += [(a, a + w, a + 1), (a + 1, a + w, a + w + 1)]
            upper += [(base_ + a, base_ + a + 1, base_ + a + w), (base_ + a + 1, base_ + a + w + 1, base_ + a + w)]
    for i in range(n):
        rim += [(i, i + 1, base_ + i + 1, base_ + i), (m * w + i + 1, m * w + i, base_ + m * w + i, base_ + m * w + i + 1)]
    for j in range(m):
        rim += [((j + 1) * w, j * w, base_ + j * w, base_ + (j + 1) * w), (j * w + n, (j + 1) * w + n, base_ + (j + 1) * w + n, base_ + j * w + n)]
    g.ghost().mesh("steel_white_old", pts, lower)
    g.ghost().mesh("gravel_grey", pts, upper)
    g.ghost().mesh(mat, pts, rim)
    for i in range(0, n, 2):  # What stops
        for j in range(m):
            a = min(z - drop(X[q], Y[r]) for q in (i, i + 2) for r in (j, j + 1))
            b = max(z - drop(X[q], Y[r]) for q in (i, i + 2) for r in (j, j + 1))
            g.collide(X[i], Y[j], (a + b) / 2, X[i + 2], Y[j + 1], (a + b) / 2 + thick)
    for i, (x, y) in enumerate(posts):
        gone = drop(x, y)
        if gone > 2.5:  # It bent
            g.ghost().beam("steel_white_old", (x, y, 0), (x + fallen[0] * 2, y + fallen[1] * 2, z - gone + 0.1), 1.0)
        else:
            g.box("steel_white_old", x - 0.75, y - 0.75, 0, x + 0.75, y + 0.75, z - gone + 0.2)
        g.box("jersey_old", x - 1.3, y - 1.3, 0, x + 1.3, y + 1.3, 1.1)
    for x in np.linspace(x0 + 7, x1 - 7, 4):
        for y in ((y0 + y1) / 2 - 7, (y0 + y1) / 2 + 7):
            if drop(x, y) < 0.05:
                g.ghost().box("radome_old", x - 1.6, y - 0.8, z - 0.12, x + 1.6, y + 0.8, z - 0.01)


def totem(f, x, y, lines, back, ink, h=30.0, wide=17.0, low=-3, prices=None):
    """The big sign that is seen from the road, at both sides."""
    g = f.to(x, y, 0)
    for q in (-wide / 2 + 1.5, wide / 2 - 1.5):
        g.box("steel_white_old", q - 0.6, -0.6, low, q + 0.6, 0.6, h)
    g.box(back, -wide / 2, -1, h - 9, wide / 2, 1, h, 0.15)
    size = min(3.6, wide * 0.85 / (max(len(l) for l in lines) * 0.62))
    for yaw in (0, 180):
        q = g.to(0, 0, 0, yaw).ghost()
        for i, l in enumerate(lines):
            q.text(ink, l, 0, -1, h - 9 + (len(lines) - 1 - i) * 4.2 + (1.1 if len(lines) > 1 else 3.2), size, font="IMPACT")
        if prices:
            q.box("sign_black", -wide / 2 + 0.5, -0.85, h - 16, wide / 2 - 0.5, -0.1, h - 9.6)
            for i, l in enumerate(prices):
                q.text("sign_ink", l, 0, -0.85, h - 12.4 - i * 2.7, 1.6)


def pave(k, name, v):
    """The pavement of the lot, its kerb and its two entries. Gives the kit of the lot."""
    r, side, gates = net().stops[name]
    hx, hy = v["half"]
    turn = nets.pad_turn(v)
    f = k.of(name).to(v["at"][0], -v["at"][1], v["height"], math.degrees(turn))
    rng = np.random.default_rng(int(hx * 7 + v["index"]))
    nx, ny = 6, 4
    for i in range(nx):
        for j in range(ny):
            x0, x1 = -hx + 2 * hx * i / nx, -hx + 2 * hx * (i + 1) / nx
            y0, y1 = -hy + 2 * hy * j / ny, -hy + 2 * hy * (j + 1) / ny
            f.ghost().mesh("tar_3" if (i * 3 + j * 5) % 7 < 3 else "tar_2", [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)])
    f.collide(-hx, -hy, -2, hx, hy, 0)
    m = np.linalg.inv(f.m)
    local = lambda p: (m @ np.array([*p, 1.0]))[:3]
    holes = []
    for a, b in gates:
        out = local(r.at((a + b) / 2, side * r.half))
        w = (b - a) / 2
        cx = float(np.clip(out[0], -hx + w * 0.72, hx - w * 0.72))
        holes.append((cx - w * 0.72, cx + w * 0.72))
        n = 10
        rows = []
        ss = np.linspace(a, b, n + 1)
        edge = [local(r.at(s, side * (r.half - 0.15)) - (0, 0, 0.03)) for s in ss]
        if edge[0][0] > edge[-1][0]:
            edge = edge[::-1]
        inner = [np.array([x, -hy, 0.0]) for x in np.linspace(*holes[-1], n + 1)]
        M = 5
        for t in np.linspace(0, 1, M):
            u = t * t * (3 - 2 * t)
            rows.append([np.array([e[0] + (i[0] - e[0]) * math.sin(t * math.pi / 2), e[1] + (i[1] - e[1]) * t, e[2] + (i[2] - e[2]) * u]) for e, i in zip(edge, inner)])
        pts = [tuple(p) for row in rows for p in row]
        faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(M - 1) for i in range(n)]
        f.ghost().mesh("tar_2", pts, faces)
        for i in (0, n):  # Its sides
            q = [rows[j][i] for j in range(M)]
            p = [tuple(c) for c in q] + [tuple(c - (0, 0, 2.5)) for c in q]
            fs = [(j, j + 1, M + j + 1, M + j) for j in range(M - 1)]
            f.ghost().mesh("tar_edge", p, fs if i else [c[::-1] for c in fs])
            f.ghost().mesh("tar_edge", p, [c[::-1] for c in fs] if i else fs)
        for j in range(M - 1):
            c = np.array(rows[j] + rows[j + 1])
            top = c[:, 2].mean()
            f.collide(c[:, 0].min() + 3, c[:, 1].min(), top - 2, c[:, 0].max() - 3, c[:, 1].max(), top)
    # Kerb around, but at the entries
    x = -hx
    for a, b in sorted(holes) + [(hx, hx)]:
        if a - x > 1:
            f.box("kerb", x, -hy - 0.5, -2, a, -hy + 0.7, 0.55)
        x = b
    f.box("kerb", -hx - 0.5, hy - 0.7, -3, hx + 0.5, hy + 0.5, 0.55)
    for s in (-1, 1):
        f.box("kerb", min(s * hx, s * (hx + 0.5)) - 0.35, -hy, -3, max(s * hx, s * (hx + 0.5)) + 0.35, hy, 0.55)
    for _ in range(5):
        patch(f, rng.choice(["patch_new", "patch_old", "soot", "tar_edge"]), rng.uniform(-hx + 12, hx - 12), rng.uniform(-hy + 10, 0), rng.uniform(3, 9), rng.uniform(2, 6), rng, 0.05)
    return f, rng


def bays(f, x0, x1, y, long, n, mat="line_white"):
    """The lines of a car park; the cars go along y."""
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        f.ghost().box(mat, x - 0.25, y, 0.01, x + 0.25, y + long, 0.05)


def scatter(f, names, spots, z=0.0):
    for n, x, y, w in spots:
        f.put(names.get(n, n) if isinstance(names, dict) else n, x, y, z, w)


def shop(f, w, d, rng, skin, band, seed, state="mixed", hole=None):
    """The shop of a petrol station: hall, store room, office and toilet."""
    h = 12.0
    building(f, w, d, h, skin, "plaster_old", "tile_floor", [("F", 0, 8, 9, "glass", 62), ("B", -w / 2 + 8, 4.4, 8.4, "steel_dark", 74)], [("F", -w / 4 - 2.5, w / 2 - 12, 2.6, 9.4, state), ("F", w / 4 + 2.5, w / 2 - 12, 2.6, 9.4, state), ("R", -6, 9, 4, 8.6, "boards")], hole=hole, seed=seed, band=band)
    y = d / 2 - 14  # The wall at the back
    f.wall("plaster_old", (-w / 2 + 0.7, y), (w / 2 - 0.7, y), 0.3, h, 0.6, [(9, 13.4, 0.3, 8.4), (w - 12, w - 8, 0.3, 8.4)])
    f.wall("plaster_old", (w / 2 - 17, y), (w / 2 - 17, d / 2 - 0.7), 0.3, h, 0.6)
    z = 0.34
    for i, x in enumerate(np.arange(-w / 2 + 14, w / 2 - 15, 7.4)):
        f.put(f"ShopShelf{i % 3}", x, y - 11 + (i % 2), z, 90 + rng.uniform(-3, 3))
    for i, x in enumerate(np.arange(-w / 2 + 19, w / 2 - 18, 8.2)):
        f.put("Cooler", x, y - 0.35, z)
    f.put("Till", w / 2 - 10, -d / 2 + 8, z)
    f.put("Chair", w / 2 - 9, -d / 2 + 12, z, 160)
    f.put("IceChest", -w / 2 + 6, -d / 2 - 0.4, 0)
    for i in range(12):
        f.put(rng.choice(["Cans", "BoxOpen", "Pills"]), rng.uniform(-w / 2 + 4, w / 2 - 16), rng.uniform(-d / 2 + 4, y - 4), z, rng.uniform(0, 360))
    # Store and toilet
    for x in np.arange(-w / 2 + 16, w / 2 - 22, 9.4):
        f.put("PantryShelf", x, d / 2 - 0.8, z)
    f.put("WoodenCrate", -w / 2 + 4, y + 4, z, 20)
    f.put("ToiletStallOpen", w / 2 - 4, d / 2 - 0.8, z)
    f.put("ToiletStall", w / 2 - 8.4, d / 2 - 0.8, z)
    f.put("Sinks", w / 2 - 16.6, d / 2 - 7, z, 90)
    f.mark("Loot", 0, y + 6, z, 0, kind="shop")
    f.put("AirUnit", -w / 4, d / 4, h + 0.95)
    return h


# ------------------------------------------------------------------------------- Each stop


def gas_main(k, name, v):
    """On the highway, big: eight pumps, the shop and a workshop. A lorry took one corner of the roof with it."""
    f, rng = pave(k, name, v)
    awning(f, -44, -34, 26, 0, 17, "canopy_red", [(-34, -27), (-34, -7), (-9, -27), (-9, -7), (16, -27), (16, -7)], fallen=(1, -1))
    for i, x in enumerate((-34, -9, 16)):
        for j, y in enumerate((-27, -7)):
            f.box("jersey_old", x - 8, y - 2.4, 0, x + 8, y + 2.4, 0.6, 0.1)
            for q in (-5, 5):
                f.put("PumpWreck" if (i, j, q) in ((2, 0, 5), (0, 1, -5)) else "FuelPump", x + q, y, 0.6, 0)
    s = f.to(-22, 34)
    shop(s, 62, 38, rng, "steel_white_old", "canopy_red", 5)
    s.to(0, -19.4, 13.6 - 0.6).ghost().text("sign_ink", "COYOTE GAS", 0, -0.1, -0.9, 1.5, font="IMPACT")
    g = f.to(50, 34)  # Workshop
    building(g, 44, 36, 15, "jersey_old", "plaster_worn", "slab", [("F", -10.5, 15, 12, None, 0), ("F", 10.5, 15, 12, None, 0), ("L", 8, 4.4, 8.4, "steel_dark", 60)], [("B", 0, 18, 7, 11, "broken")], hole=(2, 2, 16, 13), seed=9, band="canopy_red")
    for x, z in ((-10.5, 8.6), (10.5, 3.4)):  # Its shutters, half way
        g.ghost().box("shutter_old", x - 7.3, -17.9, z, x + 7.3, -17.6, 12)
        g.collide(x - 7.3, -17.9, z, x + 7.3, -17.6, 12)
    z = 0.34
    g.put("Car2Rusty", -10.5, -1, z, 4)
    for n, x, y, w in (("Workbench", -14, 16.4, 0), ("ToolCart", -2, 4, 70), ("EngineStand", -3, -6, 20), ("Tyres", -19, 9, 0), ("Tyres", -18.6, 4.6, 40), ("DrillPress", -4, 15, 0), ("PartsRack", 19, 15.4, 0), ("Barrel", 19.5, -14, 0), ("Barrel", 17, -15, 0)):
        g.put(n, x, y, z, w)
    totem(f, -78, -46, ["COYOTE", "GAS"], "canopy_red", "sign_ink", 32, 17, prices=["REGULAR  9.99", "DIESEL  SOLD OUT"])
    f.put("Car0Burnt", 29, -40, 0, 70)
    patch(f, "soot", 29, -38, 13, 9, rng, 0.06)
    f.put("Wagon1", -27, -17, 0, 90)
    f.put("Pickup0Rusty", 0, -17, 0, 86)
    f.put("Jerrycan", -22, -12.4, 0, 30)
    for x, y, n, w in ((-60, 26, "Bin", 0), (-86, 40, "Container1", 90), (76, 20, "Tyres", 0), (78, 25, "Tyres", 30), (24, 10, "Barrel", 0), (-88, 6, "Pallet", 20)):
        f.put(n, x, y, 0, w)
    bays(f, -88, -58, 6, 20, 3)
    f.put("Car4Rusty", -73, 17, 0, 183)


def gas_jungle(k, name, v):
    """The small one of the jungle: the plants have taken it."""
    f, rng = pave(k, name, v)
    awning(f, -30, -30, 12, -4, 15, "canopy_teal", [(-22, -17), (4, -17)], fallen=(-1, 1))
    for x in (-22, 4):
        f.box("jersey_old", x - 6, -19.4, 0, x + 6, -14.6, 0.6, 0.1)
        f.put("FuelPump", x - 3.6 if x > 0 else x + 3.6, -17, 0.6)
    f.put("PumpWreck", 8, -17, 0.6)
    s = f.to(20, 28)
    shop(s, 52, 34, rng, "plaster_green", "canopy_teal", 21, "broken", hole=(-18, -10, -4, 1))
    s.to(0, -17.4, 13).ghost().text("sign_ink", "RIVERSIDE GAS", 0, -0.1, -0.9, 1.4, font="IMPACT")
    totem(f, -58, -36, ["RIVERSIDE"], "canopy_teal", "sign_ink", 26, 18, prices=["REGULAR  12.50", "CASH ONLY"])
    for _ in range(26):
        x, y = rng.uniform(-70, 70), rng.uniform(-44, 46)
        if abs(x - 20) < 30 and y > 8:
            continue
        patch(f, "moss" if rng.random() < 0.6 else "leaves_wet", x, y, rng.uniform(3, 9), rng.uniform(2, 6), rng, 0.05 + rng.uniform(0, 0.03))
        if rng.random() < 0.5:
            f.put("Shrub", x, y, -0.05, rng.uniform(0, 360), rng.uniform(0.7, 1.5))
    for _ in range(5):
        s.put("Shrub", rng.uniform(-17, -5), rng.uniform(-9, 0), 0.3, rng.uniform(0, 360), rng.uniform(0.6, 1.0))
    f.put("Truck_2Burnt", -44, 8, 0, 200)
    f.put("Car1Rusty", 56, 0, 0, 160)
    f.put("Container2", -52, 34, 0, 90)
    f.put("Barrel", -26, 26, 0)
    f.put("Barrel", -28.6, 27.4, 0)


def room(f, i, rng, state):
    """One of the motel: 20 wide and 24 deep, with its bathroom at the back. Its door is at -y."""
    z = 0.34
    f.wall("plaster_worn", (-9.6, 4), (9.6, 4), z, 11, 0.5, [(13.4, 17.4, z, 8.2)])
    f.put("ToiletStallOpen" if i % 2 else "ToiletStall", -6.5, 11.2, z)
    f.put("Shower", 0.5, 11.0, z) if "Shower" in f.store.props else None
    if state == "burnt":
        f.box("burnt_dark", -8.5, -7, z, -1.5, 2, 1.6)
        for _ in range(16):
            shapes.chunk(f.ghost(), rng, "burnt_dark", rng.uniform(-9, 9), rng.uniform(-11, 3), z, rng.uniform(0.5, 2))
        patch(f, "soot", 0, -4, 8.5, 6.5, rng, z + 0.05)
        return
    f.put("MotelBed", -5, 3.6, z, 0)
    f.put("Nightstand", -0.4, 3.6, z)
    f.put("OldTv", -4, -11.0, z, 180) if i % 2 else f.put("OldTv", 9.2, -4, z, 90)
    f.put("Armchair", 6.6, 1.0, z, rng.uniform(-30, 30))
    if rng.random() < 0.7:
        f.put(rng.choice(["SuitcaseOpen", "Suitcase0", "Duffel", "Backpack1"]), 3, -5, z, rng.uniform(0, 360))
    f.ghost().box("carpet_old", -9.4, -11.3, z, 9.4, 3.6, z + 0.03)


def motel(k, name, v):
    """Ten rooms on one floor in an L, the reception, and a pool where nobody swims."""
    f, rng = pave(k, name, v)
    word = {3: "burnt"}
    n = 6
    x0 = -62.0
    b = f.to(x0 + n * 10, 42)
    doors = [("F", -n * 10 + 20 * i + 14.5, 4.4, 8.4, ("canopy_teal" if i != 3 else None), (0, 70, 20, 0, 88, 5)[i]) for i in range(n)]
    wins = [("F", -n * 10 + 20 * i + 6, 8, 3, 8.4, ("whole", "broken", "boards", "empty", "broken", "whole")[i]) for i in range(n)]
    building(b, n * 20, 26, 11, "plaster_old", "plaster_green", "carpet_old", doors, wins, seed=31, band="canopy_teal", hole=(5, -9, 15, 3))
    for i in range(n):
        q = b.to(-n * 10 + 20 * i + 10, 0)
        if i:
            b.wall("plaster_green", (-n * 10 + 20 * i, -12.3), (-n * 10 + 20 * i, 12.3), 0.34, 11, 0.6)
        room(q, i, rng, word.get(i))
        q.to(1.6, -13.4, 6).ghost().text("sign_ink", str(101 + i), 0, -0.06, 0, 1.1)
        q.mark("Loot", 6, 8, 0.34, 0, kind="motel")
    for i in range(n * 2 + 1):  # Porch
        x = -n * 10 + 10 * i
        b.box("steel_white_old", x - 0.3, -20.3, 0, x + 0.3, -19.7, 10)
    b.box("slab", -n * 10, -20.6, 0, n * 10, -13.4, 0.3)
    b.box("roof_sheet", -n * 10 - 0.6, -21, 10, n * 10 + 0.6, -13.3, 10.5)
    r = f.to(70, 22)  # Reception
    building(r, 26, 34, 12, "plaster_old", "wood_studio", "parquet", [("L", -6, 7.6, 8.8, "glass", 60), ("B", 5, 4.4, 8.4, "plank", 80)], [("F", 0, 14, 3, 9, "broken"), ("L", 8, 8, 3, 8.6, "whole")], seed=33, band="canopy_teal")
    z = 0.34
    r.put("Reception", 3, 4, z, 0)
    r.put("Sofa", 3, -13.4, z, 180)
    r.put("Plant", 10, -13, z)
    r.put("Bookcase", 11.8, -4, z, 90) if "Bookcase" in k.store.props else None
    r.put("VendingMachine", -10.6, 14.4, z, 0)
    r.wall("wood_studio", (-1, 9.4), (12.4, 9.4), z, 12, 0.5, [(2, 6, z, 8.2)])
    r.put("OfficeDesk", 6, 14, z)
    r.mark("Loot", 9, 12, z, 0, kind="office")
    # Pool: over the pavement, so that no ground has to be dug
    p = f.to(16, -16)
    for a, b_, c, d in ((-24, -13, 24, -10.6), (-24, 10.6, 24, 13), (-24, -10.6, -21.6, 10.6), (21.6, -10.6, 24, 10.6)):
        p.box("slab", a, b_, 0, c, d, 3.2, 0.1)
    p.ghost().box("tile_old", -21.6, -10.6, 0.05, 21.6, 10.6, 0.12)
    for a, b_, c, d in ((-21.75, -10.6, -21.55, 10.6), (21.55, -10.6, 21.75, 10.6), (-21.6, -10.75, 21.6, -10.55), (-21.6, 10.55, 21.6, 10.75)):
        p.ghost().box("tile_old", a, b_, 0, c, d, 3.0)
    p.ghost().mesh("water_deep", [(-21.6, -10.6, 0.8), (21.6, -10.6, 0.8), (21.6, 10.6, 0.8), (-21.6, 10.6, 0.8)], [(0, 1, 2, 3)])
    for q in range(3):
        p.box("slab", -27 + q, -4, 0, -26 + q, 4, 1.05 * (q + 1))
    p.put("Suitcase1", 4, 2, 0.6, 30)
    p.put("Chair", -8, -4, 0.1, 100)
    for x in (-14, -4, 9):
        p.put("Bench", x, 17, 0, rng.uniform(-14, 14))
    totem(f, -72, -50, ["MESA", "MOTEL"], "canopy_teal", "sign_yellow", 34, 19, prices=["POOL   TV   AIR", "NO VACANCY"])
    bays(f, -60, -12, -2, 20, 5)
    for x, n_, w in ((-55, "Car3Rusty", 180), (-36, "Car1", 176), (-17, "Wagon0Burnt", 184)):
        f.put(n_, x, 8, 0, w)
    f.put("Caravan", 62, -30, 0, 70)


def diner(k, name, v):
    """A dining car of steel by the road."""
    f, rng = pave(k, name, v)
    b = f.to(4, 14)
    W, D = 74, 34
    building(b, W, D, 12, "alloy", "plaster_old", "tile_floor", [("F", 0, 8, 9, "glass", 50), ("B", 24, 4.4, 8.4, "steel_dark", 70), ("R", -10, 4.4, 8.4, "steel_dark", 0)], [("F", -20, 26, 3.6, 9, "mixed"), ("F", 20, 26, 3.6, 9, "mixed"), ("L", -8, 13, 3.6, 9, "broken")], seed=41, band="canopy_red", hole=(-34, 3, -22, 14))
    z = 0.34
    for x in np.arange(-32, 33, 9.2):  # Booths by the windows
        if abs(x) > 6:
            b.put("Booth", x, -D / 2 + 0.9, z, 180)
    y = 3.0
    b.box("canopy_red", -20, y - 1.3, z, 26, y + 1.3, 3.4)
    b.box("desk_white", -20.3, y - 1.7, 3.4, 26.3, y + 1.6, 3.75)
    for x in np.arange(-18, 25, 4.4):
        if rng.random() < 0.84:
            b.put("Stool", x, y - 3.4, z)
    b.wall("tile_old", (-20, 8), (W / 2 - 0.7, 8), z, 12, 0.6, [(8, 18, 4, 7.4), (40, 44.4, z, 8.4)])
    b.wall("tile_old", (-20, 8), (-20, D / 2 - 0.7), z, 12, 0.6)
    for x, n in ((-15, "Range"), (-6.4, "SteelCounter"), (1.8, "SteelCounter"), (10, "KitchenSink"), (17.6, "Fridge"), (31, "PantryShelf")):
        b.put(n, x, D / 2 - 0.9, z)
    for x in (-15, -9, 8):
        b.put(rng.choice(["Plate0", "Plate1", "Cans"]), x, y, 3.75, rng.uniform(0, 90))
    b.put("VendingMachine", 34.6, 5.6, z, 0)
    b.to(0, -D / 2 - 1, 13.6).box("sign_red", -15, -0.4, 0, 15, 0.4, 5, 0.2)
    b.to(0, -D / 2 - 1.4, 14.7).ghost().text("sign_ink", "DOTTIE'S DINER", 0, 0, 0, 2.9, font="IMPACT")
    b.mark("Loot", 20, 12, z, 0, kind="kitchen")
    totem(f, 58, -40, ["EAT"], "sign_red", "sign_ink", 28, 12, prices=["OPEN", "24 HOURS"])
    bays(f, -52, -12, -32, 20, 4)
    f.put("Pickup0", -47, -22, 0, 3)
    f.put("Car2Burnt", -27, -22, 0, 0)
    f.put("Bus0Rusty", 30, -30, 0, 84)
    f.put("Container0", -58, 34, 0, 90)
    f.put("Bin", 40, 36, 0)


def rest(k, name, v):
    """Tables under a roof, toilets and a map of the highway: families slept here, waiting."""
    f, rng = pave(k, name, v)
    b = f.to(0, 34)
    building(b, 56, 26, 11, "bridge_stone", "tile_old", "tile_floor", [("F", -20, 5, 8.6, None, 0), ("F", 20, 5, 8.6, None, 0)], [("L", 0, 10, 7, 9.6, "empty"), ("R", 0, 10, 7, 9.6, "empty")], seed=51, band="sign_brown", hole=(12, 0, 24, 9))
    z = 0.34
    b.wall("tile_old", (0, -12.3), (0, 12.3), z, 11, 0.6)
    for s, w in ((-1, "WOMEN"), (1, "MEN")):
        b.to(s * 12, -13.4, 6).ghost().box("sign_brown", -4, -0.1, -0.6, 4, 0.1, 1.6)
        b.to(s * 12, -13.5, 6).ghost().text("sign_ink", w, 0, 0, 0, 1.2)
        for i in range(4):
            if s > 0 and i == 1:
                continue
            b.put("ToiletStallOpen" if (i + s) % 3 == 0 else "ToiletStall", s * 5 + (4.4 * i if s > 0 else -4.4 * i), 11.9, z)
        b.put("Sinks", s * 5.6, -11.9, z, 180)
    for i, x in enumerate((-66, -40, 40, 66)):  # Shelters
        p = f.to(x, 26, 0, (4, -8, 0, 10)[i])
        for a in (-7, 7):
            for c in (-5, 5):
                p.box("pole_wood", a - 0.4, c - 0.4, 0, a + 0.4, c + 0.4, 10)
        for s in (-1, 1):
            if (i, s) == (2, 1):
                continue
            pts = [(-9, s * 7.4, 9.2), (9, s * 7.4, 9.2), (9, 0, 13), (-9, 0, 13)]
            low = [(a, c, e - 0.4) for a, c, e in pts]
            fs = [(0, 1, 2, 3)] if s < 0 else [(3, 2, 1, 0)]
            p.ghost().mesh("roof_sheet", pts + low, fs + [tuple(q + 4 for q in t[::-1]) for t in fs] + [(4, 5, 1, 0) if s < 0 else (0, 1, 5, 4)])
        p.ghost().beam("pole_wood", (-8.6, 0, 12.5), (8.6, 0, 12.5), 0.6)
        for a in (-7, 7):
            p.ghost().beam("pole_wood", (a, -5, 9.8), (a, 0, 12.3), 0.5)
            p.ghost().beam("pole_wood", (a, 5, 9.8), (a, 0, 12.3), 0.5)
        p.put("Picnic", 0, 0, 0)
    g = f.to(-14, 12)  # The map
    for x in (-5, 5):
        g.box("pole_wood", x - 0.4, -0.4, 0, x + 0.4, 0.4, 10)
    g.box("sign_brown", -5.6, -0.7, 3, 5.6, -0.4, 9.6)
    g.ghost().text("sign_ink", "YOU ARE HERE", 0, -0.7, 8.3, 0.9)
    h = g.ghost()
    trail = [(-4.6, 7.2), (-2.4, 6.4), (-0.2, 5.2), (1.6, 4.4), (4.4, 3.8)]
    for a, c in zip(trail, trail[1:]):
        h.beam("sign_yellow", (a[0], -0.74, a[1]), (c[0], -0.74, c[1]), 0.08, 0.22)
    for (x, y), w in zip((trail[0], trail[-1]), ("CITY", "VEGAS")):
        h.text("sign_ink", w, x + (0.6 if w == "CITY" else -0.7), -0.7, y - 1.0 if w == "CITY" else y + 0.6, 0.6)
    h.ball("sign_red", 0.5, -0.8, 4.9, 0.25, 8, 4)
    totem(f, 84, -44, ["REST", "AREA"], "sign_brown", "sign_ink", 24, 14)
    bays(f, -70, 20, -22, 20, 9)
    for x, n, w in ((-65, "Wagon1Rusty", 0), (-45, "Car0", 184), (-25, "Car3Burnt", 2), (5, "Wagon0", 176), (15, "Car4Rusty", -4)):
        f.put(n, x, -12, 0, w)
    f.put("Caravan", 58, -16, 0, 96)
    for x, y, n, w in ((-54, 14, "TentSmall", 20), (28, 10, "TentSmall", -30), (54, 8, "TentSmall", 74), (-30, 8, "SuitcaseOpen", 0), (22, 0, "Suitcase0", 40), (-58, 4, "Duffel", 0), (46, 0, "Stretcher", 30), (34, 2, "Backpack0", 0), (-84, 30, "VendingMachine", 90), (-84, 36, "VendingMachine", 90)):
        f.put(n, x, y, 0, w)
    f.rod("burnt_dark", (12, 6, 0), (12, 6, 3.2), 1.25, sides=12)
    f.collide(10.9, 4.9, 0, 13.1, 7.1, 3.2)


def control(k, name, v):
    """The militia stopped everyone here: canopy over the road that turns in, huts, tents and those who did not pass."""
    f, rng = pave(k, name, v)
    awning(f, -26, -40, 26, -14, 20, "sign_yellow", [(-22, -36), (-22, -18), (22, -36), (22, -18), (0, -18), (0, -36)], 2.0)
    f.to(0, -40.1, 20.3).ghost().text("sign_black", "CONTROL 4   ALL VEHICLES STOP", 0, 0, 0, 1.4)
    for i, x in enumerate((-11, 11)):
        g = f.to(x, -27)
        building(g.to(-5 if x < 0 else 5, 0), 9, 11, 9.4, "steel_white_old", "plaster_worn", "lino", [("R" if x < 0 else "L", 0, 3.8, 8, "steel_dark", 78)], [("F", 0, 6, 3.6, 7.6, "broken"), ("B", 0, 6, 3.6, 7.6, "whole")], seed=61 + i)
        g.to(-5 if x < 0 else 5, 0).put("FieldTable", 0, 0, 0.34, 90)
    for s in (-1, 1):
        f.box("steel_yellow", s * 28 - 0.7, -27.7, 0, s * 28 + 0.7, -26.3, 4.4)
        f.ghost().beam("sign_red", (s * 28, -27, 3.8), (s * 28 + s * 3, -27 + 15 * (s > 0) - 14 * (s < 0), 3.8 + 9 * (s > 0)), 0.5)
    b = f.to(-46, 30)  # Barracks of the control
    building(b, 48, 28, 11, "steel_white_old", "plaster_worn", "lino", [("F", 14, 4.6, 8.4, "steel_dark", 66), ("R", 5, 4.4, 8.4, "steel_dark", 20)], [("F", -12, 10, 4, 8.4, "boards"), ("B", 0, 10, 4, 8.4, "broken")], seed=65, band="sign_yellow")
    b.wall("plaster_worn", (4, -13.3), (4, 13.3), 0.34, 11, 0.5, [(12, 16.4, 0.34, 8.4)])
    z = 0.34
    for i, y in enumerate((-4, 3, 10)):
        b.put("MilitaryBed", -14.6, y, z, 90)
    for n, x, y, w in (("Locker", -4, 12.6, 0), ("Locker", -1.6, 12.6, 0), ("MapSheet", 12, 2, 0), ("OfficeDesk", 14, 9, 0), ("FieldRadio", 21, 9, 90), ("GunRack", 21.6, -4, 90), ("FilingCabinet", 8, 12.4, 0), ("BunkChest", -8, -10, 0)):
        if n in k.store.props:
            b.put(n, x, y, z, w)
    b.mark("Loot", 18, -8, z, 0, kind="militia")
    f.put("TentMedical", 22, 26, 0, 0)
    f.put("TentSmall", 56, 34, 0, 0)
    f.put("Mrap_1", 62, -4, 0, 200)
    f.put("Truck_2", -66, -18, 0, 172)
    f.put("Carrier_0Burnt", 44, -36, 0, 80)
    patch(f, "soot", 44, -36, 14, 8, rng, 0.06)
    for x, n in ((-6, "Car1"), (4, "Wagon0Rusty")):
        f.put(n, x * 1.0, -4, 0, 90 if n == "Car1" else 94) if n == "Car1" else f.put(n, 18, -4, 0, 92)
    for x, y, w in ((-40, -46, 0), (-52, -46, 0), (40, -48, 0), (52, -48, 0), (70, 20, 90), (70, 30, 90)):
        f.put("Sandbags", x, y, 0, w)
    for x, y, n, w in ((66, -44, "GunNest_0", 0), (-74, 8, "FloodMast", 90), (72, 40, "FloodMast", -90), (-14, 10, "Generator", 0), (-12, 40, "CratePile", 0), (2, 46, "MilitaryCrate", 10), (0, 6, "RoadBlock", 0), (40, 6, "Stretcher", 20), (36, 4, "Stretcher", -14), (-20, 2, "Cone", 0), (28, -8, "Cone", 0), (34, -20, "SuitcaseOpen", 40), (-34, -4, "WireCoil", 0)):
        f.put(n, x, y, 0, w)


def plough(k, name, v):
    """Two ploughs, salt and a stove: the last place with heating before the pass."""
    f, rng = pave(k, name, v)
    b = f.to(-20, 24)
    building(b, 84, 44, 20, "scrap", "plaster_worn", "slab", [("F", -28, 17, 15, None, 0), ("F", -8, 17, 15, None, 0), ("F", 12, 17, 15, None, 0), ("F", 34, 4.6, 8.4, "steel_yellow", 60)], [("B", -10, 40, 13, 17, "mixed"), ("F", 27, 6, 4, 8, "boards")], roof="snow", hole=(-24, 2, -8, 15), seed=71, band="steel_yellow")
    for x, z in ((-28, 14), (-8, 11), (12, 1.4)):
        b.ghost().box("shutter_old", x - 8.3, -21.8, z, x + 8.3, -21.5, 15)
        b.collide(x - 8.3, -21.8, z, x + 8.3, -21.5, 15)
    b.wall("plaster_worn", (23, -21.3), (23, 21.3), 0.34, 20, 0.6, [(8, 12.4, 0.34, 8.4)])
    z = 0.34
    for x, y, yaw, where in ((12, -4, 0, b), (30, -30, 24, f)):
        g = where.to(x, y, z if where is b else 0, yaw)
        g.put("Tractor1", 0, 0, 0)
        blade = g.to(0, -14, 0)
        for i, (y0, z0, y1, z1) in enumerate(((0, 0.3, -0.7, 1.6), (-0.7, 1.6, -0.7, 3), (-0.7, 3, 0, 4.4))):
            blade.ghost().prism("steel_yellow", [(y0, z0), (y1, z1), (y1 + 0.35, z1), (y0 + 0.35, z0)], "x", -7.5, 7.5)
        blade.collide(-7.5, -0.8, 0.2, 7.5, 0.4, 4.4)
        for s in (-1, 1):
            blade.ghost().beam("steel_dark", (s * 2.6, 0.2, 2), (s * 2.6, 4.4, 2.6), 0.6)
    for n, x, y, w in (("Workbench", 0, 19.6, 0), ("ToolCart", 6, 12, 30), ("HeavyRack", 16, 21, 0), ("Tyres", -38, 16, 0), ("Tyres", -34, 17, 40), ("Barrel", -39, -14, 0), ("Barrel", -39, -10, 0), ("Forklift", -34, 0, 150), ("Sofa", 32, 19, 0), ("OfficeDesk", 38, 6, 90), ("Locker", 25, 20.4, 0), ("Locker", 27.4, 20.4, 0), ("CotField", 38, -8, 0), ("Fridge", 40.4, 20.4, 0)):
        b.put(n, x, y, z, w)
    b.rod("burnt_dark", (26, 2, z), (26, 2, 4.4), 1.5, sides=12)  # Stove
    b.rod("steel_dark", (26, 2, 4.4), (26, 2, 21.6), 0.45, sides=8)
    b.collide(24.6, 0.6, z, 27.4, 3.4, 4.4)
    b.ghost().ball("glow_fire", 26, 0.5, 2.0, 0.55, 8, 4)
    b.light(26, -2, 3.4, (1, 0.55, 0.25), 1.2, 30)
    b.mark("Loot", 34, 12, z, 0, kind="depot")
    s = f.to(52, 26)  # Salt, under a roof
    for x0, y0, x1, y1 in ((-17, 14, 17, 16), (-17, -14, -15, 14), (15, -14, 17, 14)):
        s.box("jersey_old", x0, y0, 0, x1, y1, 8)
    shapes.heap(s, "snow_dirty", (-14.8, -16, 14.8, 13.8), lambda x, y: max(0, 7.4 - 0.32 * abs(x) - 0.36 * abs(y - 5)), 3.2, 7, 0.3, 0)
    for x in (-10, 0, 10):
        for y in (2, 9):
            h = max(0, 7.4 - 0.32 * abs(x) - 0.36 * abs(y - 5)) - 0.4
            s.collide(x - 5, y - 3.5, 0, x + 5, y + 3.5, h)
    for x in (-16, 16):
        for y in (-13, 15):
            s.box("steel_grey", x - 0.4, y - 0.4, 0 if y < 0 else 8, x + 0.4, y + 0.4, 15)
    s.box("roof_sheet", -19, -16, 15, 19, 18, 15.6)
    s.ghost().box("snow", -18.6, -15.6, 15.6, 18.6, 17.6, 16.4, 0.3)
    totem(f, -66, -44, ["ROAD", "SERVICE"], "steel_yellow", "sign_black", 24, 17)
    for _ in range(16):
        x, y = rng.uniform(-72, 72), rng.uniform(-50, -2)
        patch(f, "snow_dirty" if rng.random() < 0.4 else "snow", x, y, rng.uniform(5, 13), rng.uniform(3, 8), rng, 0.09)
    f.put("Car0", -40, -34, 0, 95)
    f.put("Container1", 66, -20, 0, 0)
    f.put("Generator", 30, 6, 0, 0)


def trucks(k, name, v):
    """For lorries: a high canopy, a hall with beds, showers and a canteen, and those who never left."""
    f, rng = pave(k, name, v)
    awning(f, -62, -36, -14, -4, 24, "sign_blue", [(-54, -30), (-54, -10), (-22, -30), (-22, -10)], 3.0)
    for x in (-54, -38, -22):
        f.box("jersey_old", x - 2, -30, 0, x + 2, -10, 0.6, 0.1)
        f.put("FuelPump", x, -20, 0.6, 90)
    b = f.to(-34, 34)
    building(b, 92, 38, 12, "jersey_old", "plaster_old", "lino", [("F", -8, 8, 9, "glass", 58), ("B", -36, 4.4, 8.4, "steel_dark", 76), ("R", -10, 4.6, 8.4, "steel_dark", 40)], [("F", -28, 26, 3, 9, "mixed"), ("F", 16, 22, 3, 9, "boards"), ("B", 20, 24, 7, 10, "broken")], seed=81, band="sign_blue", hole=(-40, -14, -28, -4))
    z = 0.34
    b.wall("plaster_old", (6, -18.3), (6, 18.3), z, 12, 0.6, [(9, 13.4, z, 8.4)])
    b.wall("plaster_old", (6, 0), (45.3, 0), z, 12, 0.6, [(4, 8.4, z, 8.4), (26, 30.4, z, 8.4)])
    b.wall("tile_old", (28, 0), (28, 18.3), z, 12, 0.6)
    b.wall("plaster_old", (-45.3, 7), (-12, 7), z, 12, 0.6, [(6, 10.4, z, 8.4)])
    for i, x in enumerate((-22, -13)):
        b.put("Booth", x, -17.9, z, 180)
    b.box("canopy_teal", -26, -1, z, 0, 1.4, 3.4)
    b.box("desk_white", -26.3, -1.4, 3.4, 0.3, 1.7, 3.75)
    for x in np.arange(-24, 0, 4.4):
        b.put("Stool", x, -3.2, z)
    for x, n in ((-40, "Fridge"), (-26, "Range"), (-18, "KitchenSink")):
        b.put(n, x, 17.9, z)
    for i, x in enumerate((-8, -3, 2.4)):
        b.put("VendingMachine", x, 17, z, 0 if i != 1 else 8)
    for i in range(4):  # Beds
        b.put("MilitaryBed", 11 + i * 9.4, -0.6, z)
    b.put("LockerBankOpen0", 40, -17, z, 180)
    for i in range(4):
        b.put("Shower", 32 + i * 3.8, 17.7, z)
    for i in range(3):
        b.put("ToiletStall" if i != 1 else "ToiletStallOpen", 10 + i * 4.4, 17.7, z)
    b.put("Sinks", 23, 1, z, 180)
    b.mark("Loot", -30, 13, z, 0, kind="kitchen")
    b.mark("Loot", 36, -8, z, 0, kind="beds")
    b.to(0, -19.6, 12.1).ghost().text("sign_ink", "BIG RIG STOP   BEDS   SHOWERS   FOOD", 0, 0, 0, 1.3, font="IMPACT")
    totem(f, -84, -46, ["BIG RIG", "STOP"], "sign_blue", "sign_yellow", 36, 20, prices=["DIESEL  0.00", "SHOWER FREE"])
    # The lorries, side by side
    for i, (x, t, tr, w) in enumerate(((36, "Tractor0", "TrailerBox0", 0), (54, "Tractor1", "TrailerTank", 0), (74, "Tractor2", "TrailerBox1", 6))):
        cars.truck(f.to(x, -26, 0, w), t, tr, 0, 0, 0, 0, 0)
    f.put("Tractor0Burnt", 20, -34, 0, 100)
    patch(f, "soot", 20, -34, 14, 8, rng, 0.06)
    for x, y, n, w in ((-86, 14, "Container0", 90), (24, 40, "Pallet", 10), (26, 47, "CratePile", 0), (-40, -46, "Tyres", 0), (16, 8, "Barrel", 0), (18.6, 9, "Barrel", 0), (86, 46, "Container2", 0)):
        f.put(n, x, y, 0, w)


HOW = {"Gasolinera de la Autopista": gas_main, "Motel del Desierto": motel, "Área de descanso": rest, "Gasolinera de la Jungla": gas_jungle, "Restaurante de Carretera": diner, "Control de la Milicia": control, "Depósito de Quitanieves": plough, "Parada de Camiones": trucks}


def build(k, only=None):
    props(k.store)
    for name, v in net().data["lots"].items():
        if v["kind"] == "stop" and (only is None or name in only):
            HOW[name](k, name, v)
