"""What the rooms of the main building have inside. The coordinates are those of the building, and z is over the floor of the room."""

import math

import numpy as np

import antenna
import base
import gear
import kit
import parts
import plan as P
import shapes

N, S, E, W = 0, 180, -90, 90  # Which wall is behind.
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


def on_desk(r, x, y, yaw, *items, top=2.95):
    """Things on a desk whose middle is there: (prop, along it, across it, turn)."""
    d = r.to(x, y, top, yaw)
    for name, u, v, t in items:
        d.put(name, u, v, 0, t)


def fallen(r, seed, x0, y0, x1, y1, papers=3, plates=2, avoid=()):
    """Papers and pieces of the ceiling on the floor."""
    rng = np.random.default_rng(seed)
    for i in range(papers + plates):
        for _ in range(20):
            x, y = rng.uniform(x0 + 3.2, x1 - 3.2), rng.uniform(y0 + 3.2, y1 - 3.2)
            if not any(a - 1 < x < c + 1 and b - 1 < y < d + 1 for a, b, c, d in avoid):
                r.put(f"PaperSpill{i % 2}" if i < papers else f"Plate{i % 2}", x, y, 0.0, rng.uniform(0, 360))
                break


def props(store):
    if "BatteryBank" in store.props:
        return
    p = kit.prop(store, "BatteryBank")  # 8 x 3 x 6, its back at y = 0: three shelves of cells joined with bars.
    g = p.ghost()
    for x in (-3.9, 0, 3.9):
        for y in (-2.8, -0.2):
            g.box("steel_yellow", x - 0.12, y - 0.12, 0, x + 0.12, y + 0.12, 6)
    for j, z in enumerate((0.5, 2.4, 4.3)):
        g.box("steel_yellow", -4, -2.9, z - 0.15, 4, 0, z)
        for i in range(7):
            x = -3.3 + i * 1.1
            if (i, j) in ((2, 2), (5, 1)):
                continue
            g.box(("plastic_dark", "rack_grey")[(i + j) % 5 == 0], x - 0.46, -2.6, z, x + 0.46, -0.5, z + 1.2, 0.05)
            for y, m in ((-2.1, "steel_red"), (-1.0, "steel_dark")):
                g.rod(m, (x, y, z + 1.2), (x, y, z + 1.34), 0.12, sides=8)
            if i < 6 and (i + 1, j) not in ((2, 2), (5, 1)):
                g.box("copper", x, -2.15 if i % 2 else -1.05, z + 1.3, x + 1.1, -2.05 if i % 2 else -0.95, z + 1.36)
    p.collide(-4, -2.9, 0, 4, 0, 6)
    p = kit.prop(store, "PowerCabinet")  # 4 x 2.6 x 8.4
    g = p.ghost()
    g.box("rack_grey", -2, -2.6, 0, 2, 0, 8.4, 0.06)
    for x in (-0.98, 0.98):
        g.box("beige_dark", x - 0.92, -2.68, 0.3, x + 0.92, -2.6, 8.1)
    g.box("vent", -1.7, -2.72, 0.6, -0.3, -2.68, 1.8)
    for i in range(3):
        g.box("paper", -1.7 + i * 1.15, -2.74, 6.4, -0.75 + i * 1.15, -2.68, 7.3)
        g.beam("paint_black", (-1.22 + i * 1.15, -2.76, 6.5), (-1.4 + i * 1.15, -2.76, 7.1), 0.04)
    g.box("steel_red", 0.7, -3.0, 4.2, 1.2, -2.68, 5.6, 0.05)
    g.box("steel_dark", 0.85, -3.25, 5.0, 1.05, -2.95, 6.0)
    for i in range(4):
        g.rod(("glow_amber", "enamel_off", "enamel_off", "glow_red")[i], (-1.5 + i * 0.5, -2.68, 5.6), (-1.5 + i * 0.5, -2.8, 5.6), 0.12, sides=8)
    p.collide(-2, -2.7, 0, 2, 0, 8.4)
    p = kit.prop(store, "StudioTable")  # Eight sides, with felt: 9 x 5.4.
    g = p.ghost()
    o = [(-4.5, -1.4), (-3, -2.7), (3, -2.7), (4.5, -1.4), (4.5, 1.4), (3, 2.7), (-3, 2.7), (-4.5, 1.4)]
    g.prism("wood_studio", o, "z", 2.6, 2.85)
    g.prism("carpet_old", [(x * 0.94, y * 0.92) for x, y in o], "z", 2.85, 2.9)
    for x in (-2.6, 2.6):
        g.box("steel_dark", x - 0.3, -1.4, 0, x + 0.3, 1.4, 2.6)
    p.collide(-4.2, -2.4, 0, 4.2, 2.4, 2.9)
    p = kit.prop(store, "WaterJug").ghost()  # With what is left of the water: 2 x 2.
    p.box("beige", -0.9, -0.9, 0, 0.9, 0.9, 4.2, 0.08)
    p.rod("water", (0, 0, 4.2), (0, 0, 6.0), 0.75, 0.75, 14)
    p.rod("plastic_blue", (0, 0, 4.15), (0, 0, 4.4), 0.8, sides=14)
    for x, m in ((-0.3, "plastic_blue"), (0.3, "plastic_red")):
        p.box(m, x - 0.12, -1.1, 3.1, x + 0.12, -0.9, 3.4)
    p.solid = True
    p.collide(-0.9, -0.9, 0, 0.9, 0.9, 5.5)


def framed(r, picture, x, y, z, w, h, yaw, mat="steel_dark"):
    """A picture on a wall, with its frame."""
    q = r.to(x, y, z, yaw).ghost()
    q.box(mat, -w / 2 - 0.25, -0.14, -0.25, w / 2 + 0.25, 0, h + 0.25)
    q.picture(picture, w, h, (0, -0.06, 0))


def screen(r, picture, x, y, z, w, h, yaw):
    """A big screen on a wall, or a dark one."""
    q = r.to(x, y, z, yaw).ghost()
    q.box("steel_dark", -w / 2 - 0.35, -0.7, -0.35, w / 2 + 0.35, 0, h + 0.35, 0.1)
    if picture:
        q.picture(picture, w, h, (0, -0.64, 0))
        r.to(x, y, z, yaw).light(0, -5, h / 2, (0.5, 1, 0.7), 0.5, 26)
    else:
        q.box("crt", -w / 2, -0.74, 0, w / 2, -0.68, h)
        for i, (a, b, c, d) in enumerate(((0.1, 0.2, 0.32, 0.55), (0.1, 0.2, -0.22, 0.42), (0.1, 0.2, 0.18, -0.12), (0.1, 0.2, -0.05, -0.1))):  # Where something hit it
            q.beam("faceplate", (a * w, -0.76, h * 0.5 + b * h), (c * w, -0.76, h * 0.5 + (d if abs(d) < 0.49 else 0.48) * h), 0.05, 0.05, up=(0, 1, 0))


def lobby(r):
    put(r, ("Reception", 77.4, 13, 0, E), ("Armchair", 80.8, 11, 0, 60), ("Sofa", 54.4, 23.4, 0, W), ("Plant", 54.6, 2.8, 0, 0), ("Plant", 74.6, 28.2, 0, 40), ("FilingCabinet", 82, 3.0, 0, E), ("FilingCabinet", 82, 5.6, 0, E), ("Bin", 62, 28.2, 0, 0),
        ("Suitcase0", 58.4, 21.6, 0, 20), ("SuitcaseOpen", 59.6, 25.6, 0, 200), ("Backpack1", 74, 4, 0, 80))
    on_desk(r, 77.5, 17.4, E, ("Computer0", 0, 0, 180), top=2.62)
    framed(r, "pic_duty_board", 52.58, 23.4, 5, 8, 6, W)
    r.put("Clock", 83.4, 13, 9.6, E)
    parts.sign(r, "WELCOME TO\nFROST RIDGE", 83.45, 13, 6.4, 9, 2.8, E, "steel_navy")
    parts.sign(r, "CANTEEN", 52.5, 12, 11.2, 6, 1.4, W, "steel_navy")
    tip(r, "Chair", 57.6, 13, 1.2, 40, "x", 88)
    fallen(r, 1, 58, 2, 74, 28, 4, 1)


def dining(r):
    rng = np.random.default_rng(6)
    for j, y in enumerate((6.4, 16.4, 26.4)):
        for i, x in enumerate((8, 19.4, 30.8, 42.2)):
            if (i, j) == (1, 0):
                tip(r, "CanteenTable0", x, y - 1.4, 3.3, 8, "x", 91)
                continue
            if (i, j) == (3, 1):  # The way from the lobby.
                continue
            r.put(f"CanteenTable{(i + j) % 2}", x, y, 0, rng.uniform(-3, 3))
    put(r, ("ServingLine", 23, 39.8, 0, N), ("VendingMachine", 35.8, 40, 0, N), ("VendingMachine", 40.4, 40, 0, N), ("Bin", 3, 39.6, 0, 0), ("Bin", 44.6, 40, 0, 0), ("Plant", 2.6, 2.6, 0, 0), ("WaterJug", 50.4, 27, 0, E), ("WallMedkit", 50.9, 20, 5, E),
        ("Duffel", 46.4, 17.2, 0, 70), ("Cans", 12, 35.6, 0, 0), ("BoxOpen", 47.6, 39, 0, 12))
    framed(r, "pic_drop_poster", 51.45, 23.4, 4, 4.4, 5.9, E, "wood_old")
    parts.sign(r, "TAKE YOUR TRAY BACK", 23, 41.4, 10.2, 13, 1.6, N, "steel_navy")
    r.put("Clock", 40, 41.4, 10.6, N)
    fallen(r, 2, 0, 0, 52, 42, 4, 4)
    antenna.snow(r, 21, [(3.6, 21, 2.4, 3.4, 0), (8, 2.4, 3.6, 1.8, 0)])


def kitchen(r):
    put(r, ("Range", 33.4, 65, 0, E), ("SteelCounter", 25, 69.4, 0, N), ("Fridge", 33.4, 57.6, 0, E), ("SteelCounter", 19.4, 42.6, 0, S), ("SteelCounter", 27.6, 42.6, 0, S), ("KitchenSink", 7.6, 69.4, 0, N),
        ("SteelCounter", 16.6, 69.4, 0, N), ("SteelCounter", 17, 56.1, 0, N), ("SteelCounter", 17, 56.1, 0, S), ("PantryShelf", 0.6, 47, 0, W), ("Bin", 2.6, 57.4, 0, 0), ("BoxOpen", 11, 50, 0, 30), ("Extinguisher", 33.4, 53.2, 3, E))
    for x, y, a in ((26, 52, 20), (10.4, 61, 70)):
        r.put("Cans", x, y, 0, a)
    g = r.ghost()
    for x, y, m in ((22.6, 48.4, "alloy"), (12.6, 65, "alloy")):  # Pots on the floor
        g.rod(m, (x, y, 0.5), (x + 0.9, y + 0.2, 0.55), 0.5, sides=14)
    fallen(r, 3, 4, 44, 30, 68, 0, 3, [(12, 52, 22, 60)])


def pantry(r):
    put(r, *[("PantryShelf", 51.4, y, 0, E) for y in (47.2, 56, 64.8)], ("PantryShelf", 34.6, 60.4, 0, W), ("CratePile", 43, 67.2, 0, 0), ("WoodenCrate", 38, 67.4, 0, 8), ("BoxOpen", 43.4, 52, 0, 40), ("BoxOpen", 40, 56, 0, 5), ("Cans", 44.6, 58, 0, 90))
    fallen(r, 4, 36, 44, 48, 64, 1, 1)


def corridor(r, n):
    if n == 1:
        put(r, ("Bench", 111, 31.8, 0, S), ("Bench", 121, 31.8, 0, S), ("Extinguisher", 80, 39.4, 3, N), ("Extinguisher", 130, 39.4, 3, N), ("Bin", 95.4, 31.9, 0, 0), ("Locker", 94, 38, 0, N), ("Locker", 96.4, 38, 0, N), ("CotField", 111.5, 37.6, 0, 90))
        framed(r, "pic_relay_map", 116, 30.58, 5.6, 10.5, 7, S, "wood_old")
        for x, w, side in ((74, "WASHROOM", N), (86, "WASHROOM", N), (102, "BATTERIES", N), (124, "STORE", N), (90, "OFFICES", S), (60, "STAIRS", N)):
            parts.sign(r, w, x, 39.4 if side == N else 30.6, 10.6, 5.6, 1.1, side, "steel_navy")
        fallen(r, 5, 64, 30.5, 134, 39.5, 5, 4)
    else:
        put(r, ("LockerBank", 107.6, 39.4, 0, N), ("Bench", 128.6, 38.2, 0, N), ("Bench", 100, 31.8, 0, S), ("Bin", 93.4, 32, 0, 0), ("Extinguisher", 91, 39.4, 3, N), ("WaterJug", 133.8, 31.9, 0, S), ("WallMedkit", 104, 31.1, 5, S), ("Suitcase2", 112, 32.4, 0, 100))
        for x, w, side in ((74, "ON AIR ROOM", S), (86, "MEETING ROOM", S), (122, "DIRECTOR", S), (84, "RADIO ROOM", N), (118, "OFFICES", N), (60, "STAIRS", N)):
            parts.sign(r, w, x, 39.4 if side == N else 30.6, 10.6, 6.4, 1.1, side, "steel_navy")
        r.put("OnAir", 68.4, 30.6, 9.4, S)
        # A plate of the ceiling hangs from its wires
        m = np.eye(4)
        t = math.radians(28)
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(t), math.sin(t), -math.sin(t), math.cos(t)
        m[:3, 3] = (96, 35, P.CLEAR - 0.05)
        r.tilt(m).ghost().box("ceiling_tile", 0, -2.2, -0.15, 5.6, 2.2, 0)
        fallen(r, 6, 60, 30.5, 134, 39.5, 5, 5)


def offices(r):
    parts.glazed(r, (118, 0.6), (118, 29.4), ((20, "SUPERVISOR"),), -80)
    put(r, ("ChiefDesk", 127.4, 12, 0, 90), ("Armchair", 131.4, 12, 0, -70), ("Bookcase", 124, 29.4, 0, N), ("FilingCabinet", 129.6, 27.8, 0, N), ("FilingCabinet", 132.2, 27.8, 0, N), ("Plant", 121, 3, 0, 0), ("Chair", 122.6, 12, 0, 80))
    for i, (x, y, yaw) in enumerate(((92, 8, 0), (101.4, 8, 0), (110.8, 8, 0), (101.4, 18.4, 180), (110.8, 18.4, 180))):
        put(r, ("OfficeDesk", x, y, 0, yaw))
        if i == 2:
            tip(r, "Armchair", x + 1, y + 4.6, 1.22, 30, "x", 86)
        else:
            c = math.cos(math.radians(yaw))
            r.put("Armchair", x + 0.4, y + 3.4 * c, 0, yaw + (14, -30, 0, 22, -12)[i])
    put(r, ("FilingCabinet", 98, 27.8, 0, N), ("FilingCabinet", 100.6, 27.8, 0, N), ("FilingCabinet", 103.2, 27.8, 0, N), ("Bookcase", 108, 29.4, 0, N), ("Whiteboard", 84.6, 15, 4.4, W), ("Bin", 115.8, 28, 0, 0), ("Plant", 115.6, 2.8, 0, 0), ("BoxOpen", 88, 21, 0, 60), ("Backpack0", 95.4, 13.2, 0, 10))
    fallen(r, 7, 85, 1, 117, 28, 6, 2, [(88, 5, 114, 21)])
    fallen(r, 8, 119, 1, 135, 26, 2, 0, [(122, 6, 133, 18)])


def washrooms(r):
    for s, x in ((1, 68.6), (-1, 91.4)):
        for i in range(3):
            r.put("ToiletStallOpen" if (i + (s > 0)) % 2 else "ToiletStall", x, 58.6 + i * 4.2, 0, W if s > 0 else E)
        w = 79.4 if s > 0 else 80.6
        r.put("Sinks", w, 48.6, 0, E if s > 0 else W)
        r.put("Bin", x + s * 1.8, 42.6, 0, 0)
    fallen(r, 9, 69, 42, 79, 56, 1, 1)
    # A pipe broke here, and the water froze.
    shapes.disc(r, "ice", 85.4, 50, 3.6, 0.03, 4, 0.3, 26, 1.4)


def power(r):
    put(r, ("BatteryBank", 92.6, 51.6, 0, W), ("BatteryBank", 92.6, 60.4, 0, W), ("PowerCabinet", 111.4, 47, 0, E), ("PowerCabinet", 111.4, 51.4, 0, E), ("PowerCabinet", 111.4, 55.8, 0, E), ("Workbench", 105.6, 67.6, 0, N), ("ToolCart", 98, 67.8, 0, N), ("Barrel", 110, 60.6, 0, 0))
    r.mark("Batteries", 95.8, 51.6, 0, W)
    r.mark("Batteries", 95.8, 60.4, 0, W)
    parts.sign(r, "BATTERIES\nFOR THE TOWER", 92.55, 56, 9.4, 9, 2.4, W, "steel_yellow", "paint_black")
    g = r.ghost()
    for y in (46.4, 48, 57):
        g.rod("steel_light", (110.2, y, 8.4), (110.2, y, P.CLEAR), 0.22, sides=8)
    g.box("steel_light", 92.8, 45, 12.4, 94, 69, 12.8)
    for y in (47, 54, 61, 68):
        g.rod("steel_dark", (93.4, y, 12.7), (93.4, y, P.CLEAR), 0.1, sides=6)
    fallen(r, 10, 97, 43, 108, 64, 1, 1)


def store(r):
    put(r, ("SupplyRack", 112.6, 51, 0, W), ("SupplyRack", 112.6, 62, 0, W), ("Workbench", 133.4, 47.2, 0, E), ("CratePile", 133, 61.6, 0, 90), ("CratePile", 133, 67, 0, 90), ("MilitaryCrate", 128.6, 41.9 + 0.6, 0, S), ("WoodenCrate", 133.4, 56, 0, E), ("Barrel", 115, 42.6, 0, 0), ("Barrel", 117.6, 42.4, 0, 0), ("Pallet", 120.6, 53, 0, 6), ("Jerrycan", 119.6, 52.6, 0.6, 20), ("Jerrycan", 121.4, 53.4, 0.6, 100))
    g = r.ghost()
    g.rod("wood_old", (126.6, 56, 2), (127, 56, 2), 2, sides=18)  # A drum of cable, standing against the pile
    g.rod("wood_old", (129.2, 56, 2), (129.6, 56, 2), 2, sides=18)
    g.rod("cable", (127, 56, 2), (129.2, 56, 2), 1.4, sides=18)
    r.collide(126.6, 54.4, 0, 129.6, 57.6, 4)
    fallen(r, 11, 116, 45, 130, 68, 1, 1, [(117, 50, 131, 60)])


def hall(r):
    """The room of the communications: the network on the wall, and two curved lines of desks that look at it."""
    screen(r, "pic_screen_relay", 0.6, 20, 3.6, 17, 8.5, W)
    screen(r, None, 0.6, 33, 4.4, 7, 6.2, W)
    screen(r, "pic_screen_log", 0.6, 7.2, 4.4, 8, 6, W)
    cx, cy = -5, 20
    for radius, angles in ((20, (-44, -22, 0, 22, 44)), (31.6, (-28, -14, 0, 14, 28))):
        for i, a in enumerate(angles):
            t = math.radians(a)
            x, y = cx + math.cos(t) * radius, cy + math.sin(t) * radius
            r.put(f"CommDesk{(i + (radius > 25)) % 3}", x, y, 0, a + 90)
            q = radius + 4.2
            if (radius, a) == (20, -22):
                tip(r, "Armchair", cx + math.cos(t) * (q + 0.6), cy + math.sin(t) * (q + 0.6), 1.22, a + 110, "x", 87)
            elif (radius, a) != (31.6, 28):
                r.put("Armchair", cx + math.cos(t) * q, cy + math.sin(t) * q, 0, a - 90 + (i * 37) % 50 - 25)
            on_desk(r, x, y, a + 90, *(((("Phone", -2.9, -1.2, 0), ("Notebook", -1.6, -1.0, 6)), (("Papers0", -2.7, -0.9, 0), ("Mug", 0.2, -1.3, 0)), (("PhoneOff", -1.7, -1.0, 0), ("Headset", 0.2, -1.1, 30)), (("Notebook", -2.2, -1.0, -8), ("Papers1", -0.8, -0.8, 0)))[(i + int(radius)) % 4]))
    # The place of who is in charge, on a step
    r.box("carpet_old", 38, 14, 0, 50, 26, 0.75)
    r.ghost().box("steel_dark", 37.9, 13.9, 0.6, 50.1, 26.1, 0.72)
    put(r, ("ChiefDesk", 42.4, 20, 0.75, E), ("Armchair", 46.6, 20, 0.75, -76))
    on_desk(r, 42.4, 20, E, ("PhoneOff", 3.4, 0.4, 0))
    put(r, ("RadioRack0", 4.2, 39.4, 0, N), ("RadioRack3", 15.8, 39.4, 0, N), *[(f"RadioRack{(i * 2 + 1) % 4}", 31.4 + i * 3.06, 39.4, 0, N) for i in range(3)], ("TapeRack", 55.4, 27, 0, E), ("TapeRack", 55.4, 23.5, 0, E), ("RadioRack3", 55.4, 20.2, 0, E), ("RadioRack1", 55.4, 17.1, 0, E), ("Teletype", 53.6, 11, 0, E), ("Teletype", 53.6, 6.6, 0, E), ("Plant", 52.8, 2.6, 0, 0), ("Bin", 50, 2.2, 0, 0), ("Duffel", 37.4, 3, 0, 20))
    g = r.ghost()
    for y in (12, 28):  # Trays of cable under the ceiling
        for s in (-1, 1):
            g.box("steel_dark", 0.6, y + s * 0.9 - 0.08, 12.2, 55.4, y + s * 0.9 + 0.08, 12.7)
        for i in range(5):
            g.rod("cable", (0.6, y - 0.6 + i * 0.3, 12.4), (55.4, y - 0.6 + i * 0.3, 12.4), 0.13, sides=6)
        for x in range(4, 56, 8):
            g.box("steel_dark", x - 0.1, y - 0.95, 12.1, x + 0.1, y + 0.95, 12.25)
            g.rod("steel_dark", (x, y, 12.7), (x, y, P.CLEAR), 0.07, sides=5)
            g.rod("steel_dark", (x, y, 12.2), (x, y, 12.75), 0.07, sides=5)
    fallen(r, 12, 1, 1, 54, 38, 7, 3, [(37, 13, 51, 27)])
    antenna.snow(r, 22, [(8, 2.4, 4.4, 1.8, 0), (20, 2.2, 3, 1.5, 0)])


def equipment(r):
    """Where the sets of the net are. Its roof fell."""
    put(r, *[(("ServerRack", "RadioRack0", "RadioRack2", "ServerRack")[i % 4], 33.4, 43.4 + i * 3.3, 0, E) for i in range(8)], *[(("RadioRack1", "ServerRack", "RadioRack3")[i % 3], 14 + i * 3.1, 48.6, 0, N) for i in range(3)], ("RadioRack2", 14, 48.7, 0, S), ("ServerRack", 17.1, 48.7, 0, S), ("RadioRack1", 20.2, 48.7, 0, S), ("ToolCart", 3, 42.4, 0, S))
    tip(r, "ServerRack", 21.6, 57.0, 3.2, 60, "x", 82)
    tip(r, "RadioRack3", 27, 61, 2.7, 200, "x", 84)
    g = r.ghost()
    for i in range(5):
        g.rod("cable", (12 + i * 0.35, 41.2, 12.4), (12 + i * 0.35, 52, 12.4), 0.14, sides=6)
        g.rod("cable", (12 + i * 0.35, 52, 12.4), (12.4 + i * 0.5, 53.6 + i * 0.2, 6 + i), 0.12, sides=6)
    for y in (43, 48):
        g.box("steel_dark", 11.6, y - 0.1, 12.1, 13.9, y + 0.1, 12.3)
        for x in (11.7, 13.8):
            g.rod("steel_dark", (x, y, 12.2), (x, y, P.CLEAR - 0.1), 0.07, sides=5)


def archive(r):
    put(r, *[("Bookcase", 34.6, y, 0, W) for y in (44.6, 51, 57.4, 63.8)], *[("Bookcase", 51.4, y, 0, E) for y in (51, 57.4, 63.8)], ("FilingCabinet", 42, 54, 0, W), ("FilingCabinet", 42, 56.6, 0, W), ("FilingCabinet", 42, 59.2, 0, W), ("FilingCabinet", 44.9, 54, 0, E), ("FilingCabinet", 44.9, 56.6, 0, E), ("OfficeDesk", 43.4, 66.4, 0, 180), ("Chair", 43.6, 63, 0, 190), ("BoxOpen", 47.6, 47, 0, 20), ("BoxOpen", 49.4, 45, 0, 60))
    on_desk(r, 43.4, 66.4, 180, ("Lamp", 2.8, -0.6, 0))
    fallen(r, 13, 37, 43, 49, 62, 6, 0, [(40, 52, 47, 61)])


def studio(r):
    """The live room and, behind the glass, the room of the desk: dark, with the light of the sign."""
    put(r, ("StudioTable", 71, 5.6, 0, 0), ("Chair", 67.4, 1.9, 0, 170), ("Chair", 74, 1.9, 0, 186), ("Chair", 78, 6, 0, 80), ("Speaker", 79.4, 11, 3, E), ("Bookcase", 56.6, 5, 0, W))
    r.ghost().box("steel_dark", 78, 10.2, 2.8, 79.5, 11.8, 3)
    on_desk(r, 71, 5.6, 0, ("Microphone", -2.6, -0.4, 180), ("Microphone", 2.4, -0.4, 180), ("Headset", -0.4, -1.4, 0), ("Papers0", 0.8, -1.2, 10), ("Mug", 3.4, 0.4, 0), ("Notebook", -3.2, 1.0, 0), top=2.9)
    r.put("OnAir", 71, 12.4, 10.4, N)
    r.put("OnAir", 71, 13.6, 10.4, S)
    put(r, ("MixDesk", 71, 17.4, 0, 180), ("Armchair", 70.2, 21.6, 0, 12), ("RadioRack0", 56.6, 28, 0, W), ("RadioRack2", 56.6, 24.9, 0, W), ("RadioRack1", 56.6, 21.8, 0, W), ("TapeRack", 79.4, 27.4, 0, E), ("TapeRack", 79.4, 23.9, 0, E), ("PatchBay", 66, 29.4, 4.6, N), ("OfficeDesk", 63.6, 27.4, 0, 180), ("Bin", 58, 17, 0, 0), ("Plant", 78.2, 15.4, 0, 0), ("Chair", 63, 23.9, 0, 200))
    r.ghost().box("steel_dark", 63.6, 13.6, 9.8, 65.6, 15.2, 10)
    r.ghost().box("steel_dark", 76.4, 13.6, 9.8, 78.4, 15.2, 10)
    put(r, ("Speaker", 64.6, 13.6, 10, S), ("Speaker", 77.4, 13.6, 10, S))
    d = r.to(65.0, 17.6, 0, 180)  # A small table at each side of the desk: one with the computer, the other with the telephones
    for x, items in ((0, (("ComputerBand", 0, 0.1, 0),)), (-10.3, (("PhoneOff", 0.4, 0.4, 0), ("Notebook", 0, -0.9, 8), ("Papers1", 0.6, -0.3, 0), ("Lamp", -0.6, 0.8, 20)))):
        q = d.to(x, 0, 0)
        if x < 0:
            q = r.to(77.5, 19.4, 0, 200)
        q.box("desk_white", -1.2, -1.7, 2.75, 1.4, 1.4, 2.95)
        for a in (-1.1, 1.2):
            for b in (-1.6, 1.2):
                q.ghost().box("steel_dark", a, b, 0, a + 0.12, b + 0.12, 2.75)
        for n, u, v, t in items:
            q.put(n, u, v, 2.95, t)
    fallen(r, 14, 57, 14, 79, 29, 5, 0, [(65, 14, 78, 20)])
    r.light(71, 24, 10, (1, 0.72, 0.45), 0.7, 22)


def meeting(r):
    put(r, ("MeetingTable", 95, 15.4, 0, 0), ("Whiteboard", 107.4, 15, 4.4, E), ("Plant", 105.6, 2.8, 0, 0), ("WaterJug", 105.8, 27.8, 0, N), ("Bookcase", 98, 29.4, 0, N))
    framed(r, "pic_relay_map", 80.58, 15, 4, 10.5, 7, W, "wood_old")
    rng = np.random.default_rng(4)
    for i in range(4):
        for s in (-1, 1):
            x, y = 87.8 + i * 4.8, 15.4 + s * 5.0
            if (i, s) in ((1, 1), (3, -1)):
                continue
            r.put("Chair", x, y, 0, (0 if s > 0 else 180) + rng.uniform(-16, 16))
    tip(r, "Chair", 91.4, 21.6, 1.2, 200, "x", 88)
    on_desk(r, 95, 15.4, 0, ("Papers0", -6, 1.6, 0), ("Papers1", -2, -2, 180), ("Notebook", 3, 1.8, 0), ("Mug", 6.5, -1.8, 0), ("Phone", 0.4, 0.2, 0), ("Lamp", 8, 1, 0), top=3.08)
    # Those who stayed slept in this corner
    put(r, ("CotField", 83, 6, 0, 0), ("CotField", 86.8, 4.7, 0, 3), ("Backpack0", 85.2, 10.6, 0, 40), ("Cans", 90.4, 3.6, 0, 0), ("Jerrycan", 81.8, 11.4, 0, 90), ("Suitcase1", 90.6, 8.2, 0, 100))
    fallen(r, 15, 81, 1, 107, 28, 4, 1, [(83, 10, 107, 21)])


def director(r):
    put(r, ("ChiefDesk", 125, 14, 0, 90), ("Armchair", 129.2, 14, 0, -100), ("Chair", 119.8, 11.4, 0, 100), ("Chair", 119.8, 16.8, 0, 70), ("Bookcase", 128.4, 29.4, 0, N), ("Bookcase", 113, 29.4, 0, N), ("WeaponCabinet", 134, 26.6, 0, E), ("Sofa", 110.3, 9, 0, W), ("Plant", 110.4, 26.2, 0, 0), ("Plant", 133.6, 2.8, 0, 0), ("FilingCabinet", 110.2, 17, 0, W))
    q = r.to(122, 14, 0)
    q.ghost().box("carpet_red", -9, -7.4, 0.0, 8, 7.4, 0.06)
    on_desk(r, 125, 14, 90, ("Phone", -3.6, -0.6, 180), top=3.0)
    framed(r, "pic_drop_poster", 108.58, 17, 6.4, 3.8, 5.1, W, "wood_old")
    fallen(r, 16, 111, 1, 134, 28, 4, 1, [(118, 8, 131, 20)])


def radio(r):
    """The room where the operators listened."""
    for i, x in enumerate((75.4, 83, 90.6)):
        r.put(f"CommDesk{i}", x, 54.4, 0, 0)
        r.put(f"CommDesk{(i + 1) % 3}", x, 57.7, 0, 180)
        for s, y in ((1, 50.6), (-1, 61.5)):
            if (i, s) == (1, -1):
                tip(r, "Armchair", x + 1.4, y + 1.6, 1.22, 200, "x", 86)
            else:
                r.put("Armchair", x + 0.5, y, 0, (180 if s > 0 else 0) + (i * 31 % 40) - 20)
        on_desk(r, x, 54.4, 0, ("Notebook", -2.2, -1.0, 4), ("Headset", 0.1, -1.0, 40))
        on_desk(r, x, 57.7, 180, ("Phone", -2.7, -1.2, 0), ("Papers0", -1.2, -0.9, 0), ("Mug", 0.1, -1.3, 0))
    put(r, ("Teletype", 70.6, 65, 0, W), ("Teletype", 70.6, 60.4, 0, W), *[(f"RadioRack{(3 * i + 2) % 4}", 99.4, 44.4 + i * 3.06, 0, E) for i in range(4)], *[(f"TapeRack", 99.4, 63 + i * 3.6, 0, E) for i in range(2)], ("PatchBay", 68.6, 50, 4, W), ("FilingCabinet", 70.2, 45.4, 0, W), ("Bin", 70.4, 42.4, 0, 0), ("Plant", 91.6, 67.4, 0, 90))
    framed(r, "pic_duty_board", 84, 69.44, 4.2, 6, 4.5, N)
    fallen(r, 17, 69, 41, 97, 69, 5, 2, [(71, 49, 95, 63)])


def offices_two(r):
    for i, (x, y, yaw) in enumerate(((108, 62, 0), (117.4, 62, 0), (126.8, 62, 0), (108, 51, 180), (126.8, 51, 180))):
        r.put("OfficeDesk", x, y, 0, yaw)
        c = math.cos(math.radians(yaw))
        if i == 1:
            tip(r, "Armchair", x - 1, y + 4.0, 1.22, 160, "x", 88)
        else:
            r.put("Armchair", x, y + 3.4 * c, 0, yaw + (18, 0, -26, 14, -8)[i])
    put(r, ("LockerBankOpen0", 100.6, 58, 0, W), ("FilingCabinet", 102.4, 46.6, 0, W), ("FilingCabinet", 102.4, 44, 0, W), ("Bookcase", 135.4, 62, 0, E), ("Bookcase", 128, 40.6, 0, S), ("Plant", 133.4, 42.8, 0, 0), ("BoxOpen", 118, 46, 0, 15), ("Bin", 121.4, 68.4, 0, 0), ("WallMedkit", 109, 41.1, 5, S))
    fallen(r, 18, 104, 42, 134, 69, 6, 3, [(104, 48, 131, 66)])


def build(k):
    gear.build_props(k.store)
    props(k.store)
    b = k.to(*P.MAIN)
    for n, name, f in ((1, "Vestíbulo", lobby), (1, "Comedor", dining), (1, "Cocina", kitchen), (1, "Despensa", pantry), (1, "Pasillo 1", lambda r: corridor(r, 1)), (1, "Oficinas", offices), (1, "Baños", washrooms), (1, "Baterías", power), (1, "Almacén", store),
            (2, "Sala de comunicaciones", hall), (2, "Sala de equipos", equipment), (2, "Archivo", archive), (2, "Pasillo 2", lambda r: corridor(r, 2)), (2, "Estudio", studio), (2, "Sala de reuniones", meeting), (2, "Dirección", director), (2, "Radio", radio), (2, "Oficinas 2", offices_two)):
        f(b.of(f"Central {name} Muebles").to(0, 0, P.level(n) + 0.06))
