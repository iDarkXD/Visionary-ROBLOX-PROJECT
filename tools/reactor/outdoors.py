"""What the plant has in the open: the substation, the tanks of water, the yard of waste, the vehicles that nobody could
use again and the cars of those who were working that night.
"""

import math

import numpy as np

import base
import clutter
import fences
import houses
import kit
import lib
import parts
import plan
import response
import shapes
import vehicles
from land import SLAB

UP = houses.UP


# ------------------------------------------------------------------------------- 14. Substation


def insulator(g, x, y, z, high, r=0.42, mat="ceramic"):
    """Porcelain, with its skirts."""
    n = max(3, round(high / 0.55))
    pts = [(r * 0.55, z)]
    for i in range(n):
        q = z + high * i / n
        pts += [(r, q + 0.06), (r * 0.95, q + 0.16), (r * 0.5, q + high / n * 0.8)]
    g.lathe(mat, x, y, [(0, z), *pts, (0, z + high)], 10)


def props(store):
    if "Transformer" in store.props:
        return
    p = kit.prop(store, "Transformer")  # 16 x 22, its bushings to +y.
    g = p.ghost()
    g.box("coping", -9, -7, 0, 9, 7, 0.8)
    g.box("steel_grey", -6, -3.6, 1.2, 6, 3.6, 11, 0.25)
    for x in np.arange(-5.4, 5.5, 1.35):
        g.box("steel_dark", x - 0.14, -3.9, 1.6, x + 0.14, 3.9, 10.6)
    for s in (-1, 1):  # Radiators at both ends.
        for y in np.arange(-3, 3.1, 0.75):
            g.box("steel_slate", s * 6.4, y - 0.14, 2, s * 8.6, y + 0.14, 10)
        for z in (2.6, 9.4):  # The pipes of its oil
            g.rod("steel_slate", (s * 5.6, 0, z), (s * 7.6, 0, z), 0.3, sides=8)
            g.rod("steel_slate", (s * 7.5, -3.3, z), (s * 7.5, 3.3, z), 0.3, sides=8)
        for y in (-1.7, 1.7):
            g.rod("steel_dark", (s * 8.6, y, 5.6), (s * 8.95, y, 5.6), 1.4, sides=16)
    g.rod("steel_grey", (-4.6, -1.6, 13.4), (4.6, -1.6, 13.4), 1.3, sides=16)
    for x in (-3.4, 3.4):
        g.box("steel_dark", x - 0.3, -2.2, 11, x + 0.3, -1, 12.4)
    for x in (-3.8, 0, 3.8):
        insulator(g, x, 1.8, 11, 4.6, 0.55, "leather_brown")
        g.rod("copper", (x, 1.8, 15.6), (x, 1.8, 16.4), 0.14, sides=6)
    g.box("control", -2, -4.6, 3, 2, -3.6, 7, 0.1)
    g.box("steel_yellow", 3, -3.68, 5, 5, -3.6, 6.6)
    p.collide(-8.8, -4, 0, 8.8, 4, 11)
    p.collide(-9, -7, 0, 9, 7, 0.8)
    p.collide(-5, -3, 11, 5, 3, 15)
    p = kit.prop(store, "Breaker")  # Three poles over a frame: 14 wide.
    g = p.ghost()
    for x in (-6, 0, 6):
        g.box("coping", x - 1, -1, 0, x + 1, 1, 0.6)
        g.box("steel_light", x - 0.35, -0.35, 0.6, x + 0.35, 0.35, 6)
        insulator(g, x, 0, 6.6, 3.6)
        g.rod("steel_grey", (x, -1.8, 10.8), (x, 1.8, 10.8), 0.55, sides=12)
    g.box("steel_light", -7, -0.4, 6, 7, 0.4, 6.6)
    g.box("steel_grey", -1.2, -1.2, 2, 1.2, -0.35, 4.8, 0.1)
    p.collide(-6.6, -0.8, 0, 6.6, 0.8, 11)
    p = kit.prop(store, "PostInsulator")
    g = p.ghost()
    g.box("coping", -0.9, -0.9, 0, 0.9, 0.9, 0.6)
    g.box("steel_light", -0.3, -0.3, 0.6, 0.3, 0.3, 8)
    insulator(g, 0, 0, 8, 3.6)
    p.collide(-0.6, -0.6, 0, 0.6, 0.6, 11.6)
    p = kit.prop(store, "Gantry")  # 48 wide and 34 high, along x: two lattices and the beam that joins them.
    g = p.ghost()
    for s in (-1, 1):
        shapes.lattice(g.to(s * 24, 0), 2.2, 0.9, 0, 34, 7, ("steel_light", "steel_light"), 0.4, 0.2)
        g.box("coping", s * 24 - 3, -3, -1, s * 24 + 3, 3, 0.7)
        p.collide(s * 24 - 2, -2, 0, s * 24 + 2, 2, 30)
    for y in (-0.9, 0.9):
        for z in (28.6, 30.8):
            g.beam("steel_light", (-24, y, z), (24, y, z), 0.35)
        for i in range(16):
            x = -24 + i * 3
            g.beam("steel_light", (x, y, 28.6 if i % 2 else 30.8), (x + 3, y, 30.8 if i % 2 else 28.6), 0.18)
    for x in (-14, 0, 14):
        for i in range(6):
            g.lathe("ceramic", x, 0, [(0, 24 + i * 0.7), (0.7, 24.1 + i * 0.7), (0.65, 24.25 + i * 0.7), (0, 24.5 + i * 0.7)], 10)
        g.rod("steel_dark", (x, 0, 23.6), (x, 0, 28.6), 0.07, sides=5)
        g.box("steel_light", x - 0.2, -0.95, 28.5, x + 0.2, 0.95, 28.8)  # From one beam to the other: the chain hangs from it.
    p = kit.prop(store, "Pylon")  # Of the line that goes to the city.
    g = p.ghost()
    shapes.lattice(g, 6, 1.2, 0, 86, 12, ("steel_light", "steel_light"), 0.6, 0.28)
    for z, w in ((58, 17), (70, 13), (82, 9)):
        for y in (-1, 1):
            g.beam("steel_light", (-w, 0, z), (0, y * 1.6, z + 2.6), 0.35)
            g.beam("steel_light", (w, 0, z), (0, y * 1.6, z + 2.6), 0.35)
            g.beam("steel_light", (-w, 0, z), (0, y * 1.6, z - 0.4), 0.35)
            g.beam("steel_light", (w, 0, z), (0, y * 1.6, z - 0.4), 0.35)
        for s in (-1, 1):
            insulator(g, s * w, 0, z - 4, 4, 0.5)
    for x in (-6, 6):
        for y in (-6, 6):
            g.box("coping", x - 1.6, y - 1.6, -1, x + 1.6, y + 1.6, 0.8)
            p.collide(x - 1.2, y - 1.2, 0, x + 1.2, y + 1.2, 12)


def wire(g, a, b, sag=2.0, r=0.09):
    a, b = np.array(a, float), np.array(b, float)
    pts = [tuple(a + (b - a) * t - (0, 0, 4 * sag * t * (1 - t))) for t in np.linspace(0, 1, 9)]
    g.pipe("rubber", pts, r, 5)


def substation(k):
    k = k.of("Subestación")
    x0, y0, x1, y1 = 440, 390, 720, 610
    fences.around(k.to(0, 0, SLAB), (x0, y0, x1, y1), "FenceInner", [(580, y0, 13), (x0, 500, 13)], signs=None)
    k = k.to(0, 0, SLAB)
    g = k.ghost()
    for x in (482, 548, 614, 680):  # Four bays, from the plant, at the south, to the line, at the north.
        k.put("Transformer", x, 440, 0, 0)
        k.box("coping", x - 12, 429, -1, x + 12, 430, 1.6)
        for s in (-1, 1):  # Between one and the next, a wall against fire.
            k.box("bunker", x + s * 14 - 0.6, 428, 0, x + s * 14 + 0.6, 452, 17)
        k.put("Breaker", x, 472, 0, 0)
        k.put("Gantry", x, 488, 0, 0, 1)
        k.put("Breaker", x, 508, 0, 0)
        for i in (-1, 0, 1):
            k.put("PostInsulator", x + i * 6, 530 + 2 * i, 0)  # Each phase under its own bar.
            wire(g, (x + i * 3.8, 441.8, 16.4), (x + i * 6, 470.4, 11), 0.6)
            wire(g, (x + i * 6, 473.6, 11), (x + i * 14, 488, 23.6), -0.4)
            wire(g, (x + i * 14, 488, 23.6), (x + i * 6, 506.4, 11), -0.4)
            wire(g, (x + i * 6, 509.6, 11), (x + i * 6, 530 + 2 * i, 11.9), 0.8)
    for i, y in enumerate((528, 530, 532)):  # The bars that join them all.
        g.rod("alloy", (470, y, 12.2), (692, y, 12.2), 0.22, sides=8)
    for n, x in enumerate((520, 640)):
        k.put("Gantry", x, 552, 0, 0)
        for i in (-1, 0, 1):
            wire(g, (x + i * 6, 530 + 2 * i, 12.2), (x + i * 14, 552, 23.6), 0.6)
        k.put("Pylon", x, 586, 0, 0)
        for i, (z, w) in enumerate(((58, 17), (70, 13), (82, 9))):
            wire(g, (x + (i - 1) * 14, 552, 23.6), (x + w * (1 if n else -1), 586, z - 4), 2)
            for s in (-1, 1):  # Towards the city: over the ring road, and lost behind the mountains.
                wire(g, (x + s * w, 586, z - 4), (x + s * w + 30, 900, z + 6), 13)
    for x in (468, 500, 660, 692):  # Trenches of the cables, with their lids.
        for y in np.arange(456, 466, 3.2):
            k.box("coping_old", x - 1.6, y, -0.4, x + 1.6, y + 3, 0.22)
    # The hut of the relays.
    h = houses.house(k, 480, 582, 44, 26, 15, {"s": [(-10, 6, 0, 9.4, "door"), (4, 7, 5, 4, "win"), (14, 7, 5, 4, "win")], "w": [(0, 7, 5, 4, "win")], "e": [(0, 7, 5, 4, "win")]}, "two_tone", "steel_white", {"s": "RELAY ROOM"}, ())
    houses.floor(h, "tech_floor", -21.2, -12.2, 21.2, 12.2, None, 14.9, (2, 1), 0.4, 201)
    houses.row(h, "Switchgear", ((-14, 11.6), (-2, 11.6), (10, 11.6)), 0)
    h.put("Extinguisher", 21.18, -8, 3.4, -90)
    h.put("Lever", 18, 10.4, UP, 0)
    h.mark("Lever", 18, 10.4, UP, 0, does="substation")
    h.put("OfficeDesk", 12, -7.6, UP, 0)
    h.put("Chair", 12, -4, UP, 170)
    h.put("Locker", 1, -11, UP, 180)
    houses.worn(h, 202, -18, -9, 17, 5, 3, 4, ("HardHat1", "BoxOpen", "HardHat0"))
    # One of them blew up when everything went off at once.
    shapes.soot(k, 482, 440, 15, 0.05, "soot", 210)
    shapes.disc(k, "sludge", 486, 431, 8, 0.03, 211, 0.4, 26)
    for x, y, yaw in ((553, 389.78, 0), (439.78, 470, -90)):
        s = k.to(x, y, 5.6, yaw)
        s.ghost().box("steel_yellow", -3, -0.12, -1.6, 3, 0, 1.6)
        s.text("paint_black", "DANGER\nHIGH VOLTAGE", 0, -0.14, 0.2, 0.8)
    k.put("Pickup0", 530, 408, 0, 84)
    k.mark("Vehicle", 530, 408, 0, 84, model="Pickup0", state="ok")
    k.put("ToolCart", 517, 404, 0, 30)
    for x, y in ((700, 470), (706, 474), (703, 466)):
        k.put("CableDrum", x, y, 0, 80 + x % 7)


# ------------------------------------------------------------------------------- 15. Tanks


def tanks(k):
    """Three of steel, joined at their foot, with the stairs around the first; the last one leaks."""
    k = k.of("Tanques de agua").to(0, 0, SLAB)
    g = k.ghost()
    r, h = 30, 34
    for i, x in enumerate((474, 552, 630)):
        y = 665
        k.drum("coping", x, y, -1, r + 2.5, 1.8, 48)
        g.lathe("tank_plate", x, y, [(r, 0.8), (r, h), (r - 0.6, h + 0.4), (r * 0.55, h + 4), (0, h + 5.4)], 56)
        for z in (0.9, 9, 17.4, 25.8, h - 0.4):
            g.lathe("steel_grey", x, y, [(r, z), (r + 0.35, z), (r + 0.35, z + 0.5), (r, z + 0.5)], 56)
        for a in range(8):  # What stops who walks: a ring of boxes.
            q = k.to(x, y, 0, a * 22.5)
            q.collide(-r, -r * 0.2, 0, r, r * 0.2, h)
        shapes.round_rail(k, x, y, r - 1, h + 0.3, 3.4, 9, gaps=[(4, 14)] if i == 0 else ())  # Open where the stairs arrive.
        k.text("steel_navy", f"W-{i + 1}", x, y - r - 0.34, 15, 6.4)
        q = k.to(x, y).ghost()
        rng = np.random.default_rng(220 + i)
        for j in range(16):  # Rust that runs down.
            a = rng.uniform(0, 2 * math.pi)
            e = k.to(x + math.cos(a) * (r + 0.05), y + math.sin(a) * (r + 0.05), 0, math.degrees(a) + 90)
            shapes.stain(e, ("rust_run", "bank_damp")[j % 2], 0, rng.choice((8.6, 17, 25.4, 33)), rng.uniform(1, 2.6), rng.uniform(4, 13), 2200 + i * 20 + j, -0.1 - 0.2)
        n = 34
        for j in range(n if i == 0 else 0):  # The stairs, up along the wall.
            a = math.radians(-150 + j * 5.0)
            z = 0.9 + (h - 0.5) * j / (n - 1)
            t = k.to(x + math.cos(a) * (r + 2), y + math.sin(a) * (r + 2), z, math.degrees(a))
            t.box("grate_dark", -2.0, -1.5, -0.2, 2.4, 1.5, 0)
            t.ghost().rod("steel_yellow", (2.4, 0, 0), (2.4, 0, 3.4), 0.08, sides=5)
            if j:
                b = math.radians(-150 + (j - 1) * 5.0)
                for up in (1.8, 3.4):
                    g.rod("steel_yellow", (x + math.cos(b) * (r + 4.4), y + math.sin(b) * (r + 4.4), z - (h - 0.5) / (n - 1) + up), (x + math.cos(a) * (r + 4.4), y + math.sin(a) * (r + 4.4), z + up), 0.09, sides=5)
    for a, b in ((474, 552), (552, 630)):  # What makes them one.
        for y in (640, 645):
            g.pipe("pipe_white" if y == 640 else "steel_grey", [(a + 14, y, 3), (b - 14, y, 3)], 1.1, 14)
        m = (a + b) / 2
        k.box("coping", m - 2, 637, -0.5, m + 2, 648, 1.6)
        g.rod("steel_dark", (m - 1, 640, 3), (m + 1, 640, 3), 1.7, sides=16)
        g.rod("steel_red", (m, 640, 4), (m, 640, 6.4), 0.2, sides=6)
        shapes.spokes(g, "steel_red", m, 640, 6.33, 1.3)
        g.lathe("steel_red", m, 640, [(1.3, 6.2), (1.5, 6.35), (1.3, 6.5), (1.1, 6.35), (1.3, 6.2)], 18)
        k.collide(a + 14, 638.6, 0, b - 14, 646.2, 4.2)
    g.pipe("pipe_white", [(460, 641, 3), (460, 628, 3), (400, 628, 3), (400, 628, -1)], 1.1, 14)  # To the plant, under the ground.
    k.collide(399, 626.8, 0, 461, 629.2, 4.2)
    for i, (x, y, r_) in enumerate(((640, 626, 11), (655, 633, 7), (628, 622, 6))):
        shapes.disc(g, "water_film", x, y, r_, 0.05 + 0.004 * i, 230 + i, 0.4, 30)
    e = k.to(630 + 6, 665 - math.sqrt(r * r - 36), 0)
    g.pipe("water_fall", [(636, 665 - 29.6, 5), (636, 634.4, 4.4), (636, 633.2, 2.4), (636, 632.8, 0.1)], 0.35, 8)
    k.mark("Water", 636, 632, 0, 0)
    for i in range(3):
        k.put("Barrel", 590 + 2.6 * i, 628, 0)


# ------------------------------------------------------------------------------- 17. Waste


def waste(k):
    """Vaults of concrete, trenches open to the sky and what the explosion did with both."""
    k = k.of("Residuos")
    x0, y0, x1, y1 = plan.rect("waste")
    rng = np.random.default_rng(240)
    fences.around(k, (x0, y0, x1, y1), "FenceZone", [(x1, -90, 14), ((x0 + x1) / 2, y0, 14)], rng, 0.6, "SignZone")
    g = k.ghost()
    k.box("coping_old", x0 + 8, y0 + 8, -1, x1 - 8, y1 - 8, 0.08)
    # Three vaults at the north, half under a bank of earth: open at the south. The one of the middle was full.
    for i, x in enumerate((-724, -680, -636)):
        v = k.to(x, -56, 0.08)
        for s in (-1, 1):
            v.box("bunker", s * 18 - 1.4, -14, 0, s * 18 + 1.4, 16, 14)
        v.box("bunker", -19.4, 14, 0, 19.4, 17, 14)
        v.box("bunker", -20.4, -16, 14, 20.4, 18, 17)
        v.ghost().box("steel_yellow", -20.4, -16.1, 14.2, 20.4, -16, 14.8)
        parts.sign(v, f"VAULT {i + 1}", 0, -16.0, 15.9, 12, 1.8, 0, "steel_yellow", "paint_black")
        for j in range(5 if i != 2 else 3):
            for z in (0, 3.6):
                if rng.random() < 0.86 or z == 0:
                    v.put("WasteDrum", -14 + j * 3, 11, z, rng.uniform(0, 360))
                    if z == 0:
                        v.put("WasteDrum", -14 + j * 3, 7.8, 0, rng.uniform(0, 360))
        for j in range(2):
            v.put("WasteCube", 6 + j * 6.6, 10, 0, rng.uniform(-4, 4))
        v.put("BunkerLamp", 0, 14, 11, 0)
        if i == 2:
            d = v.to(-9, -15, 0, 14)  # Its door, off its rails.
            t = np.eye(4)
            t[:3, :3] = base.breakage.rotation((1, 0, 0), -16)
            d.tilt(t).box("steel_yellow", -7, -0.5, 0, 7, 0.5, 13)
        else:
            v.box("steel_yellow", -17.6 if i else 2, -15.4, 0, -4 if i else 17.6, -14.4, 13.4)
    for x in (-702, -658):
        shapes.heap(k, "land_burnt", (x - 4.4, -72, x + 4.4, -36), lambda u, w, x=x: max(0, 10 * (1 - ((u - x) / 5.4) ** 4) * min(1, (-38 - w + 2) / 12 + 0.5) * min(1, (w + 74) / 10)), 2.4, 3, 0.3)
    # Two trenches at the south: walls that come out of the ground, full of drums under a net that burnt.
    for i, y in enumerate((-124, -102)):
        a, b = x0 + 18, -696
        for s in (-1, 1):
            k.box("bank", a, y + s * 6.4 - 0.6, 0, b, y + s * 6.4 + 0.6, 4)
        k.box("bank", a - 0.6, y - 7, 0, a + 0.6, y + 7, 4)
        g.box("sludge", a, y - 5.8, 0.1, b, y + 5.8, 0.5)
        for j in range(12):
            for u in (-3.6, 0, 3.6):
                if rng.random() < 0.72:
                    k.put("WasteDrum", a + 3.4 + j * 3.4, y + u + rng.uniform(-0.3, 0.3), 0.1, rng.uniform(0, 360))
        for x in np.arange(a + 2, b, 12):
            for s in (-1, 1):
                g.box("rust", x - 0.2, y + s * 6.4 - 0.2, 4, x + 0.2, y + s * 6.4 + 0.2, 7)
        for z in (5.4, 6.8):
            for s in (-1, 1):
                g.rod("rust", (a + 2, y + s * 6.4, z), (b - 4, y + s * 6.4, z), 0.12, sides=6)
    # Those that the wave threw: on their side, with what they had inside.
    lay = base.breakage.Damage(k, 241)
    there = [(-640, -104), (-630, -101)]
    for i in range(30):
        x, y = rng.uniform(-676, -616), rng.uniform(-138, -84)
        if abs(y + 90) < 9:
            y -= 18
        if any(math.hypot(x - u, y - w) < 5.4 for u, w in there):
            continue
        there.append((x, y))
        name = "WasteDrum"
        k.put(name, x, y, 0.08, 0)
        lay.lay(len(k.store.instances) - 1, (1, 0, 0), 90, rng.uniform(0, 360), (x, y), 0.08)
        if i % 3 == 0:
            shapes.disc(g, "glow_toxic", x + 2.4, y, rng.uniform(1.6, 3.2), 0.12 + 0.002 * i, 250 + i, 0.5, 22)
            k.light(x + 2, y, 2.4, (0.65, 1, 0.3), 0.6, 14)
            k.mark("Spill", x + 2.4, y, 0.1, 0, radiation="high")
    lib.load(k.store, "Truck_1")
    k.put("Forklift", -690, -88, 0.08, 120)
    k.put("Cask", -640, -104, 0.08, 0)
    k.put("Cask", -630, -101, 0.08, 40)
    for x, y, a in ((x1 + 5, -106, 90), (-664, y0 - 5, 0)):
        k.put("BoardRadiation", x, y, 0, a)
    response.dropped(k, rng, ("GasMask", "HardHat0", "Dosimeter", "HardHat1"), -690, -140, -606, -80, 12, 0.08)
    k.mark("Waste", (x0 + x1) / 2, (y0 + y1) / 2, 0, 0)


# ------------------------------------------------------------------------------- 19. Vehicles of the liquidators


def graveyard(k):
    """They were so contaminated that they were left in rows, in the open, as they came back."""
    k = k.of("Vehículos de los liquidadores")
    x0, y0, x1, y1 = plan.rect("graveyard")
    rng = np.random.default_rng(260)
    s = k.store
    fences.around(k, (x0, y0, x1, y1), "FenceZone", [((x0 + x1) / 2, y0, 14)], rng, 0.5, "SignZone")
    lib.load(s, "Truck_0", "Truck_1", "Truck_2", "Truck_3", "Truck_4", "Truck_5", "Carrier_0", "Carrier_1", "Van_1", "Escort_0", "Helicopter_0", "Tug_0")
    d = base.breakage.Damage(k, 261)
    rows = (
        (y0 + 26, 180, ("Truck_1", "Truck_2", "Truck_5", "Truck_1", "FireEngine", None, "FireEngine", "FireEngine calcinado", "Truck_5", "Truck_2", "Truck_1")),
        (y0 + 70, 0, ("Carrier_0", "Carrier_1", "Carrier_0", None, "Escort_0", "Van_1", "Ambulance", "Ambulance", "Van_1", None, None)),
        (y0 + 110, 0, ("Bus1", None, "Bus1", "Bus0", "Bus0", "Bus0 calcinado", None, None, None, None, None)),
    )
    vehicles.charred(s, "FireEngine"), vehicles.charred(s, "Bus0")
    for y, yaw, some in rows:
        for i, name in enumerate(some):
            if not name:
                continue
            x = x0 + 22 + i * 19.6
            if name.startswith(("Truck", "Carrier", "Escort", "Van")) and rng.random() < 0.25:
                name = d.burnt(name)
            k.put(name, x + rng.uniform(-0.8, 0.8), y + rng.uniform(-1.5, 1.5), 0, yaw + rng.uniform(-3, 3))
            k.mark("Vehicle", x, y, 0, yaw, model=name, state="contaminated")
    k.put("Helicopter_0", x1 - 44, y1 - 36, 0, 196)
    k.mark("Vehicle", x1 - 44, y1 - 36, 0, 196, model="Helicopter_0", state="contaminated")
    for i in range(7):
        k.put("Tyres", x0 + 9 + (i % 2) * 4.4, y1 - 12 - i * 3.6, 0, i * 20)
    for i in range(34):  # Weeds, and dust under them.
        x, y = rng.uniform(x0 + 10, x1 - 10), rng.uniform(y0 + 8, y1 - 8)
        if i % 2:
            shapes.disc(k, "ashes", x, y, rng.uniform(4, 11), 0.06 + 0.001 * i, 270 + i, 0.4, 24)
    for x in (x0 + 100, x0 + 140):
        k.put("BoardRadiation", x, y0 - 5, 0, 0)


# ------------------------------------------------------------------------------- 20. Car park


def parking(k):
    """Those of the night shift are still here. Nobody came back for them."""
    k = k.of("Parqueadero").to(0, 0, SLAB)
    a, b, c, e = plan.rect("parking")
    rng = np.random.default_rng(280)
    n, rows = 20, 4
    step = (c - a - 8) / n
    for j in range(rows):
        y = b + (j + 0.5) * (e - b) / rows
        for i in range(n):
            if rng.random() > (0.42, 0.6, 0.66, 0.5)[j]:
                continue
            x = a + 4 + (i + 0.5) * step
            name = (*vehicles.CARS, "Car0", "Car2")[rng.integers(len(vehicles.CARS) + 2)]
            yaw = (0 if j % 2 else 180) + (180 if rng.random() < 0.25 else 0)
            k.put(name, x + rng.uniform(-1, 1), y + rng.uniform(-1.6, 1.6), 0, yaw + rng.uniform(-4, 4))
            k.mark("Vehicle", x, y, 0, yaw, model=name, state="left")
    for j in range(rows - 1):  # Lamps and planters between rows.
        y = b + (j + 1) * (e - b) / rows
        if j == 1:
            for x in np.arange(a + 30, c - 20, 60):
                k.put("StreetLamp", x, y, 0, 0)
    k.put("Car1", a + 118, b + 34.8, 0, 62)  # Two of them met on the way out.
    k.put("Wagon1", a + 136, b + 37, 0, -84)
    response.dropped(k, rng, ("Suitcase1", "Backpack0", "HardHat0", "GasMask", "SuitcaseOpen", "BoxOpen"), a + 10, b + 10, c - 10, e - 10, 16)
    for x in (a + 20, c - 20):
        k.put("Bin", x, e - 3.4, 0)
    s = k.to(a + 60, e - 3)
    for x in (-5, 5):
        s.box("steel_light", x - 0.2, -0.2, 0, x + 0.2, 0.2, 9)
    parts.sign(s.to(0, 0, 0, 180), "STAFF CAR PARK", 0, -0.25, 7.6, 14, 2.6, 0, "steel_navy")


def build(k):
    vehicles.props(k.store)
    clutter.props(k.store)
    response.props(k.store)
    houses.big_props(k.store)
    props(k.store)
    substation(k)
    tanks(k)
    waste(k)
    graveyard(k)
    parking(k)
