"""What each room of the main building holds. See hq.ROOMS for where they are."""

import math

import numpy as np

import furniture
import hangars
import kit
import lib
import parts
from hangars import loot
from hq import CLEAR, HATCH, level

N, S = 64.5, -64.5  # Inner side of the outer walls,
CN, CS = 8.5, -8.5  # and of those of the corridor.


def row(k, names, x, y, yaw, gap=0.6, step=None, sizes={}):
    """Things in a row along a wall, from x."""
    at = x
    for name in names:
        w = sizes.get(name, 10)
        if name:
            k.put(name, at + w / 2, y, 0.06, yaw)
        at += w + gap
    return at


def column(k, names, x, y, yaw, widths, gap=0.6):
    at = y
    for name, w in zip(names, widths):
        if name:
            k.put(name, x, at + w / 2, 0.06, yaw)
        at += w + gap


def big_screen(k, picture, x, y, z, w, h, yaw=0):
    furniture.screen(k.ghost(), picture, w, h, x, y, z, yaw, 0, "steel_dark", 0.5)


def chairs(k, spots, name="Armchair"):
    for x, y, yaw in spots:
        k.put(name, x, y, 0.06, yaw)


def duct(k, y, x0, x1):
    """A run of duct under the ceiling, from wall to wall."""
    g = k.to(0, y, CLEAR).ghost()
    g.box("duct", x0, -1.1, -2.4, x1, 1.1, -0.6)
    n = max(1, round((x1 - x0) / 6.6))
    for i in range(n + 1):
        x = min(max(x0 + (x1 - x0) * i / n, x0 + 0.1), x1 - 0.1)
        g.box("steel_light", x - 0.1, -1.25, -2.55, x + 0.1, 1.25, -0.45)
        if 0 < i < n:
            g.rod("steel_dark", (x, 0, -0.6), (x, 0, 0), 0.08, sides=5)
        if i % 2 and i < n:
            m = x + (x1 - x0) / n / 2
            g.box("vent", m - 1, -0.8, -2.46, m + 1, 0.8, -2.38)


def cables(k, y, x0, x1, z, yaw=0):
    """Pipes along a whole wall. Yaw 0: the wall is at the north."""
    s = 1 if yaw == 0 else -1
    g = k.ghost()
    for i, (mat, r) in enumerate((("steel_red", 0.28), ("steel_light", 0.2), ("steel_light", 0.2), ("copper", 0.14))):
        g.rod(mat, (x0, y - s * 0.5, z - i * 0.75), (x1, y - s * 0.5, z - i * 0.75), r, sides=8, caps=False)
    n = round((x1 - x0) / 8)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        g.box("steel_dark", x - 0.12, min(y, y - s * 0.85), z - 2.6, x + 0.12, max(y, y - s * 0.85), z + 0.4)


def stalls(r, x, y, yaw, n, open_=(1,)):
    """Toilets in a row, from (x, y) along their wall. Yaw as that of the props."""
    a = math.radians(yaw)
    for i in range(n):
        u = 2.1 + i * 4.2
        r.put("ToiletStallOpen" if i in open_ else "ToiletStall", x + math.cos(a) * u, y + math.sin(a) * u, 0.06, yaw)


def washroom(r, box, door, title, trim="steel"):
    """A small room apart in a corner: two toilets and sinks. box: the lines of its two new walls; door: where on the one of the west."""
    x, y, north = box
    x1, y1 = (109.5, CN) if north else (109.5, CS)
    s = 1 if north else -1
    lo, hi = sorted((y, y1))
    q = r.to(x, hi, 0.06, -90)  # Along it one goes to the south; the room is at its left, the east.
    c = hi - door
    q.wall("tile_mint" if north else "two_tone", (0, 0), (hi - lo, 0), 0, CLEAR, 0.5, [(c - 2.8, c + 2.8, 0, 9)])
    r.wall("tile_mint" if north else "two_tone", (x - 0.25, y), (x1, y), 0.06, CLEAR, 0.5)
    parts.doorway(q.to(c, 0), 5.6, 9, 0.5, "DoorWhite" if north else "DoorWood", -70, trim)
    parts.sign(r.to(x - 0.25, door, 0, -90), title, 0, 0, 9.8, 5.6, 1.1, 0, "steel_navy")
    g = r.ghost()
    parts.plate(g, "tile", x + 0.25, lo + 0.25 * (s > 0), x1, hi, 0.06, 0.08)
    stalls(r, x + (0.4 if s < 0 else 8.8), y1, 180 if north else 0, 2, (0,))
    r.put("Sinks", x1 - 5.1, y - s * 0.25, 0.06, 0 if north else 180)
    r.put("Bin", x1 - 1.6, y1 + s * 1.8, 0.06)


def low_table(k, x, y, w, d):
    """A coffee table, with a folder and two cups."""
    k.box("wood_dark", x - w / 2, y - d / 2, 1.4, x + w / 2, y + d / 2, 1.7, 0.05)
    g = k.ghost()
    for a in (-1, 1):
        for b in (-1, 1):
            g.block("wood_dark", x + a * (w / 2 - 0.4), y + b * (d / 2 - 0.4), 0.06, 0.4, 0.4, 1.4)
    g.box("linen", x - 0.8, y - 0.5, 1.7, x + 0.1, y + 0.6, 1.76)
    for a in (0.9, 1.5):
        g.rod("steel_white", (x + a, y - 0.2, 1.7), (x + a, y - 0.2, 2.1), 0.2, sides=10)


def floor_one(k):
    r = k.of("HQ piso 1").to(0, 0, level(1))
    g = r.ghost()
    # ---------------------------------------------------------------- Lobby: x -40..40, y -65..-8
    r.put("Reception", 25, -36, 0.06, -90)
    chairs(r, [(27.5, -32, 90), (27.5, -39, 90)])
    lib.load(k.store, "Bench", "Sofa", "VendingMachine", "Chair", "FilingCabinet")
    for y in (-23, -32):
        r.put("Bench", -37.6, y, 0.06, 90)
    loot(r, "VendingMachine", -37.6, -14, 0.06, 90)
    for x in (-36.67, -22, 22, 36.67):  # In front of the pillars, not of the windows.
        r.put("Plant", x, -62, 0.06)
    for x, y in ((-24, CS), (24, CS)):
        r.put("FlagStand", x - 1.5, y - 2, 0.06, 0)
    big_screen(r, "plan", -39.4, -27.5, 9.6, 9.6, 8, 90)
    g.box("steel_green", 39.2, -44, 4, 39.5, -28, 13)
    q = r.to(39.2, -36, 8.6, -90).ghost()
    q.mesh("pic_emblem", [(-3.6, -0.02, -3.6), (3.6, -0.02, -3.6), (3.6, -0.02, 3.6), (-3.6, -0.02, 3.6)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]])
    parts.sign(r, "INFORMATION", 39.45, -17, 9, 9, 1.8, -90, "steel_navy")
    parts.sign(r, "WEST WING", -39.45, -50, 11, 8, 1.6, 90, "steel_navy")
    parts.sign(r, "EAST WING", 39.45, -50, 11, 8, 1.6, -90, "steel_navy")
    # A security arch at the entrance.
    for x in (-6, 6):
        r.box("steel_grey", x - 0.5, -58, 0.06, x + 0.5, -55, 9, 0.15)
        g.box("glow_green", x - 0.52, -56.8, 6, x + 0.52, -56.2, 6.6)
    r.box("steel_grey", -6.5, -58, 9, 6.5, -55, 10.2, 0.15)
    parts.rail(r, [(-6.8, -56.5), (-14, -56.5)], 0.06, 3.4, bars=2, mat="alloy")
    parts.rail(r, [(6.8, -56.5), (14, -56.5)], 0.06, 3.4, bars=2, mat="alloy")
    # Where visits wait: two sofas with a table between them.
    r.put("Sofa", -23, -21, 0.06, 0)
    r.put("Sofa", -23, -33, 0.06, 180)
    low_table(r, -23, -27, 6, 3)
    r.put("Plant", -15.6, -21.4, 0.06, 40)
    # The emblem of the base on the floor, that reads from the door.
    ring = lambda q: [(q * math.cos(a), -31 + q * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    g.rod("brass", (0, -31, 0.06), (0, -31, 0.1), 9.4, sides=40)
    g.rod("steel_green", (0, -31, 0.1), (0, -31, 0.13), 9.0, sides=40)
    g.mesh("pic_emblem", [(x, y, 0.16) for x, y, _ in ring(7.6)], [tuple(range(40))], [[(0.5 + 0.48 * math.cos(a), 0.5 + 0.48 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]])
    # ---------------------------------------------------------------- Corridor
    for x in (-13, 50):
        r.put("Extinguisher", x, 7.5, 2.6, 0)
    r.put("Bench", -22, 6.2, 0.06, 0)
    r.put("Bench", 59, 6.2, 0.06, 0)
    # ---------------------------------------------------------------- Shooting range: x -110..14, y 8..65
    # One shoots to the west, from booths at x = -20.
    for i in range(5):
        y = 15 + i * 9.6
        r.put("RangeBooth", -22, y, 0.06, -90)
        for d, off in ((-42, 0), (-62, 1.3), (-86, -1.2)):
            t = (i * 7 + int(-d)) % 3
            r.put("Target", d - t * 4, y + off, CLEAR - 11, 90 + 180)
        g.box("steel_light", -100, y - 0.1, CLEAR - 0.35, -26, y + 0.1, CLEAR)
        g.box("paint_yellow", -98, y + 4.65, 0.06, -28, y + 4.9, 0.1)
        g.text("paint_white", str(i + 1), -30, y, 0.1, 4, -90, flat=True, font="STENCIL")
    r.box("panel_dark", -22.6, 8.5, 0.06, -21.6, 10.3, 9.06)
    # To the lanes, only by a door at the end of the booths.
    q = r.to(-22.1, 58, 0.06, 90)
    q.wall("panel_dark", (0, 0), (6.5, 0), 0, 10.4, 1, [(0.45, 6.05, 0, 9)])
    parts.doorway(q.to(3.25, 0), 5.6, 9, 1, "DoorGrey", 75)
    parts.sign(r, "RANGE STAFF ONLY", -21.55, 61.2, 9.75, 6, 0.9, 90, "steel_yellow", "paint_black")
    # Bullet trap: sand, tyres and steel plates at the end.
    r.hexa("ballistic_tan", [(-109.5, 8.5, 0.06), (-101, 8.5, 0.06), (-101, 64.5, 0.06), (-109.5, 64.5, 0.06)], [(-109.5, 8.5, 9), (-108.5, 8.5, 9), (-108.5, 64.5, 9), (-109.5, 64.5, 9)])
    for i in range(5):
        r.put("Sandbags", -100, 13.9 + i * 11.3, 0.06, 90)
    for i in range(7):
        g.box("steel", -109.55, 9 + i * 7.95, 9.2, -108.8, 16.4 + i * 7.95, CLEAR - 0.1)
    for d, t in ((-42, "10"), (-62, "20"), (-86, "30")):
        g.box("paint_white", d - 0.2, 9, 0.06, d + 0.2, 64, 0.1)
        g.text("paint_white", t + " M", d + 2.4, 60, 0.1, 2.6, -90, flat=True)
    for x in (-95, -78, -60, -44, -30):  # Baffles with foam between the lanes and the ceiling.
        g.box("foam", x - 0.6, 8.6, CLEAR - 3.4, x + 0.6, 64.4, CLEAR)
    for x in (-88, -69, -52, -37, -8, 5):
        for y in (20, 36, 52):
            r.put("PanelLamp", x, y, CLEAR, 90)
    # Behind the booths: benches, weapons and rules.
    column(r, ["GunWall"], 13.5, 26, -90, [12])
    k2 = r.to(0, 0)
    loot(k2, "WeaponCabinet", 12, 48.2, 0.06, -90)
    loot(k2, "WeaponCabinet", 12, 53.8, 0.06, -90)
    loot(k2, "AmmoBox", 11.8, 58.6, 0.06, -90)
    loot(k2, "AmmoBox", 11.8, 61.6, 0.06, -84)
    # What takes the smoke of the powder out, from the booths to the trap and then through the wall.
    for y in (29.4, 47.6):
        duct(r, y, -103, -21)
    r.box("steel_grey", -108.7, 25.5, CLEAR - 4.4, -103, 51.5, CLEAR - 0.5, 0.15)
    for y in (31, 38.5, 46):
        g.box("vent", -103.02, y - 2.6, CLEAR - 3.9, -102.9, y + 2.6, CLEAR - 2.7)
    for y in (27, 38.5, 50):
        g.rod("steel_dark", (-105.8, y, CLEAR - 0.5), (-105.8, y, CLEAR), 0.12, sides=6)
    r.put("ArmoryCounter", -2, 62.8, 0.06, 0)  # Against the wall, under the screen.
    for y in (13.2, 21.4):  # Seats against the back wall, where one waits for a booth.
        r.put("Bench", 11.6, y, 0.06, -90)
    big_screen(r, "screen_status", -2, N, 10.5, 9, 5.2, 0)
    parts.sign(r, "EYE AND EAR PROTECTION REQUIRED", 13.45, 53, 11, 15, 2, -90, "steel_yellow", "paint_black")
    r.put("Extinguisher", 10, CN, 2.6, 180)
    # ---------------------------------------------------------------- Lockers: x 14..70, y 8..65
    for i in range(3):
        r.put("LockerBank", 23.5 + i * 12.2, N, 0.06, 0)
    for y in (24, 43):
        for i in range(3 if y == 24 else 2):
            x = 27 + i * 12.2
            r.put("LockerBank", x, y + 2.05, 0.06, 0)
            r.put("LockerBank", x, y + 2.15, 0.06, 180)
    for y in (17.3, 35, 54):
        for i in range(2):
            r.put("ChangingBench", 30 + i * 14, y, 0.06, 0)
    for i in range(6):
        r.put("Shower", 69.5, 60.5 - i * 5.1, 0.06, -90)
    r.box("tile", 57, 32.2, 0.06, 69.5, 32.7, 9)
    stalls(r, 69.5, 31.6, -90, 4, (1, 3))
    parts.sign(r.to(69.5, 23.2, 0, -90), "TOILETS", 0, 0, 9.6, 6, 1.3, 0, "steel_navy")
    r.put("Sinks", 61, CN, 0.06, 180)
    for i in range(6):
        loot(r, "Locker", 16, 14 + i * 2.5, 0.06, 90)
    r.put("Bin", 51.5, 11, 0.06)
    parts.sign(r.to(60.4, 32.75, 0, 180), "SHOWERS", 0, 0, 7.4, 6, 1.3, 0, "steel_navy")
    # ---------------------------------------------------------------- Control before the hatch: x 70..84, y 8..65
    lib.load(k.store, "KeypadPost")
    for x in (72.2, 81.8):
        r.box("steel_grey", x - 0.5, 19, 0.06, x + 0.5, 22, 9, 0.15)
        g.box("glow_green", x - 0.52, 20.2, 6, x + 0.52, 20.8, 6.6)
    r.box("steel_grey", 71.7, 19, 9, 82.3, 22, 10.2, 0.15)
    r.put("OfficeDesk", 75.8, 33, 0.06, 90)
    chairs(r, [(72.4, 33, 90)])
    big_screen(r, "screen_gates", 70.6, 33, 9.4, 8, 5, 90)
    loot(r, "WeaponCabinet", 72, 45, 0.06, 90)
    loot(r, "WeaponCabinet", 72, 51, 0.06, 90)
    for x in (74, 77, 80):
        loot(r, "FilingCabinet", x, 62.4, 0.06, 0)
    parts.sign(r, "AUTHORIZED PERSONNEL ONLY", 77, N, 9.4, 11.6, 1.6, 0, "steel_red")
    parts.hatch(r, "paint_yellow", 79, 42.8, 83.2, 53.2, 0.07, 3, 1, 0.4)
    r.put("KeypadPost", 82, 40.4, 0.06, 0)
    for y in (41.8, 54.2):
        r.put("RedLamp", 83.5, y, 10.9, -90)
    r.put("Extinguisher", 83.5, 28, 2.6, -90)
    # ---------------------------------------------------------------- Room of the hatch: x 84..110, y 8..65
    duct(r, 56, 84.5, 109.5)
    g.box("steel_yellow", 96.4, 9, CLEAR - 1.4, 97.6, 46, CLEAR - 1.1)  # The beam of the hoist, for what goes down.
    g.box("steel_yellow", 96.8, 9, CLEAR - 1.1, 97.2, 46, CLEAR - 0.3)
    g.box("steel_yellow", 96.4, 9, CLEAR - 0.3, 97.6, 46, CLEAR)
    g.box("steel_dark", 96, 42.6, CLEAR - 2.6, 98, 44.6, CLEAR - 1.4, 0.1)
    g.rod("steel_light", (97, 43.6, CLEAR - 4.4), (97, 43.6, CLEAR - 2.6), 0.1, sides=6)
    g.box("steel_yellow", 96.6, 43.2, CLEAR - 5.2, 97.4, 44, CLEAR - 4.4, 0.08)
    r.put("LockerBank", 95, N, 0.06, 0)
    # What moves the leaves: a pump with its two tanks and the pipes that go to both sides.
    r.box("steel_grey", 104.6, 54, 0.06, 108.8, 59, 4.2, 0.12)
    g.box("vent", 104.5, 54.6, 1, 104.6, 58.4, 3.4)
    g.box("glow_green", 104.52, 55, 3.6, 104.6, 55.6, 3.9)
    for y in (61, 63.2):
        r.drum("steel_green", 107.6, y, 0.06, 1.0, 5.4, 16)
    for i, (z, mat) in enumerate(((1.0, "steel_red"), (1.7, "steel_light"))):
        g.pipe(mat, [(108.9, 54, z), (108.9, 12 - i, z), (85, 12 - i, z), (85, 24, z)], 0.18)
    parts.sign(r, "BUNKER B1", 109.45, 25, 9.6, 12, 2.2, -90, "steel_yellow", "paint_black")
    for y in (14, 36):
        r.put("RedLamp", 109.5, y, 10.4, -90)
    release(r, 84.5, 39.4, 90)
    loot(r, "WallMedkit", 108.8, 46, 5, -90)
    r.put("Extinguisher", 109.5, 50, 2.6, -90)
    # ---------------------------------------------------------------- Vestibules: where one puts the gear on
    v = r
    for i in range(3):
        v.put("ClothesRail", -96 + i * 13, -31, 0.06, 0)
        v.put("ClothesRail", -96 + i * 13, -26, 0.06, 0)
        v.put("ChangingBench", -96 + i * 14, -41, 0.06, 0)
        v.put("ChangingBench", -96 + i * 14, -52, 0.06, 0)
        v.put("LockerBank", -109.5, -56 + i * 14, 0.06, 90)
        loot(v, "Locker", -108, -19 + i * 2.5, 0.06, 90)
    for i in range(5):
        v.put("VestStand", -98 + i * 5, -14, 0.06, 0)
        v.put("VestStand", 42.4, -13 - i * 5, 0.06, 90)
    for i in range(2):
        v.put("GearShelf", -60 + i * 11, CS, 0.06, 0)
        v.put("GearShelf", 69.5, -14.2 - i * 10.8, 0.06, -90)
        loot(v, "Locker", 68, -32 - i * 2.5, 0.06, -90)
    for y in (-21, -26, -31):
        v.put("ClothesRail", 54.5, y, 0.06, 0)
    v.put("ChangingBench", 55, -37.4, 0.06, 0)
    v.put("ChangingBench", 57.4, -52.6, 0.06, 0)
    v.put("LockerBank", 69.5, -56.6, 0.06, -90)
    for s in (-1, 1):
        crates(v, s)
    bay(r)


def bay(r):
    """Where what comes in trucks waits for the lift. x 70..110, y -65..-8; the shaft takes its corner."""
    g = r.ghost()
    lib.load(r.store, "ToolCart", "FilingCabinet")
    for y in (-15, -26.4, -37.8):
        r.put("SupplyRack", 109.5, y, 0.06, -90)
    for x, y, a in ((88.4, -11.2, 0), (94.2, -11.3, 3), (100.0, -11.2, 178)):  # Against the wall of the stairs
        r.put("CratePile", x, y, 0.06, a)
    pile(r, ("WoodenCrateShut", 85.6, -18.2, 0, 90), ("WoodenCrate", 85.6, -23.2, 0, 90), ("WoodenCrate", 85.7, -18.3, 2.94, 87))
    pile(r, ("MilitaryCrateShut", 107.2, -49.6, 0, -90), ("MilitaryCrate", 107.2, -55.4, 0, -90), ("MilitaryCrate", 107.3, -49.7, UP, -92))
    # The desk of who signs for it, beside the door of the staff, and the empty pallets.
    r.put("OfficeDesk", 73, -56, 0.06, 90)
    r.put("Armchair", 75.9, -56, 0.06, 90)
    loot(r, "FilingCabinet", 71.9, -50.6, 0.06, 90)
    for i in range(5):
        r.put("Pallet", 72.8, -31.6, 0.06 + i * 0.56, 90 + (i % 3) * 3)
    loot(r, "ToolCart", 72.4, -26.4, 0.06, 90)
    r.put("Extinguisher", 70.5, -35.2, 2.6, 90)
    parts.sign(r.to(70.5, -56, 0, 90), "DELIVERIES", 0, 0, 7, 6.4, 1.3, 0, "steel_navy")
    parts.sign(r.to(109.5, -58.4, 0, -90), "KEEP CLEAR OF THE DOOR", 0, 0, 8.4, 9.6, 1.2, 0, "steel_yellow", "paint_black")
    for x0, x1 in ((87.6, 88.2), (102.4, 103)):  # The way from the shutter to the lift, on the floor.
        g.box("paint_yellow", x0, -63.6, 0.06, x1, -34, 0.09)
    g.box("paint_yellow", 73, -34, 0.06, 103, -33.4, 0.09)
    parts.hatch(r, "paint_yellow", 88.4, -63.4, 102.2, -60.6, 0.07, 3, 1.1, 0.4)
    r.put("RedLamp", 86.2, S, 9.4, 180)


def bars(k, a, b, low, high, every=1.4):
    """Bars on y = 0 from a to b along x, with a rail below, one above and others between. Nobody goes through."""
    g = k.ghost()
    n = max(1, round((b - a) / every))
    for i in range(n + 1):
        x = a + (b - a) * i / n
        g.rod("steel_dark", (x, 0, low), (x, 0, high), 0.08, sides=5, caps=False)
    m = max(1, round((high - low) / 5))
    for i in range(m + 1):
        z = low + (high - low - 0.3) * i / m
        g.box("steel_dark", a, -0.2, z, b, 0.2, z + 0.3)
    k.collide(a, -0.15, low, b, 0.15, high)


UP = 2.81  # Height of a military crate: where the one on top goes.


def pile(r, *items):
    """Crates against a wall, some on top of others: (prop, x, y, z, yaw). Those with something on top cannot be opened."""
    lib.load(r.store, "MilitaryCrate", "WoodenCrate", "AmmoBox")
    for name in ("MilitaryCrate", "WoodenCrate"):
        r.store.props[name + "Shut"] = {a: b for a, b in r.store.props[name].items() if a != "interactive"}
    for name, x, y, z, yaw in items:
        if name.endswith("Shut"):
            r.put(name, x, y, 0.06 + z, yaw)
        else:
            loot(r, name, x, y, 0.06 + z, yaw)


def crates(v, s):
    """The pile of the corner between the lobby and the front of the building. Low under the window, and off the door."""
    pile(v, *((name, s * (40 + u), y, z, yaw) for name, u, y, z, yaw in (
        ("MilitaryCrateShut", 3.3, -62.5, 0, 180), ("MilitaryCrateShut", 8.8, -62.5, 0, 180),
        ("MilitaryCrate", 14.4, -62.5, 0, 180), ("MilitaryCrate", 20.0, -62.4, 0, 183),
        ("MilitaryCrate", 3.4, -62.5, UP, 180), ("MilitaryCrate", 8.9, -62.4, UP, 177),
        ("WoodenCrateShut", 2.9, -58.9, 0, 180), ("WoodenCrate", 7.6, -58.8, 0, 176),
        ("AmmoBox", 1.9, -58.9, 2.94, 180), ("AmmoBox", 4.3, -58.8, 2.94, 188),
    )))


def release(r, x, y, yaw):
    """Opens the hatch and its armored door from inside, so that nobody is locked in."""
    lib.load(r.store, "Lever")
    p = r.to(x, y, 0.06, yaw)
    p.put("Lever", 0, -0.95, 0)
    p.mark("Control", 0, -0.95, 0, 0, opens="Hatch", title="EMERGENCY RELEASE", release=True)
    parts.sign(p, "HATCH RELEASE", 0, 0, 6.2, 4.6, 1.1, 0, "steel_red")
    p.put("RedLamp", 0, 0, 7.8, 0)


def floor_two(k):
    r = k.of("HQ piso 2").to(0, 0, level(2))
    g = r.ghost()
    r.put("Bench", 24, 6.2, 0.06, 0)
    r.put("Bench", 70, 6.2, 0.06, 0)
    r.put("Extinguisher", -30, 7.5, 2.6, 0)
    for x, y, yaw in ((-46.6, CN, 180), (62.6, CN, 180), (-47.6, CS, 0), (63.4, CS, 0)):  # In each room, beside its door.
        r.put("Extinguisher", x, y, 2.6, yaw)
    # ---------------------------------------------------------------- Main armory: x -110..0, y 8..65
    for i in range(8):
        r.put("GunWall", -101.5 + i * 12.9, N, 0.06, 0)
    for y in (31, 43.4, 55):  # All of it behind the bars.
        r.put("GunWall" if y != 55 else "HeavyRack", -109.5, y, 0.06, 90)
        r.put("HeavyRack", -0.5, y, 0.06, -90)
    for i in range(3):
        r.put("GunRack", -92 + i * 18 + (6 if i else 0) - (0), 48, 0.06, 0)
        r.put("GunRack", -92 + i * 18 + (6 if i else 0), 38, 0.06, 0)
    r.put("MissileCradle", -24, 48, 0.06, 0)
    r.put("MissileCradle", -24, 39, 0.06, 0)
    r.put("ShellPallet", -10, 44, 0.06, 0)
    # The counter and its bars, from wall to wall: the only way in is the gate, in front of the door.
    for x in (-83, -27):
        r.put("ArmoryCounter", x, 24, 0.06, 0)
    r.put("ArmoryCounter", -69, 24, 0.06, 0)
    r.put("ArmoryCounter", -41, 24, 0.06, 0)
    for a, b, low in ((-109.5, -90, 0.06), (-90, -62, 6.4), (-62, -60, 0.06), (-60, -50, 9.4), (-50, -48, 0.06), (-48, -20, 6.4), (-20, -0.5, 0.06)):
        bars(r.to(0, 24, 0), a, b, low, CLEAR)
    for x in (-90, -62, -60, -50, -48, -20):
        r.box("steel_dark", x - 0.3, 23.7, 0.06, x + 0.3, 24.3, CLEAR)
    for x, yaw in ((-59.7, 80), (-50.3, 100)):  # The two leaves of the gate, open.
        leaf = r.to(x, 24, 0, yaw)
        bars(leaf, 0, 4.6, 0.2, 9.2, 0.9)
        for a in (0.12, 4.48):
            leaf.box("steel_dark", a - 0.12, -0.12, 0.2, a + 0.12, 0.12, 9.2)
        leaf.ghost().box("steel_light", 3.9, -0.22, 4.2, 4.5, 0.22, 5.2)
    parts.sign(r, "AUTHORIZED PERSONNEL ONLY", -55, 23.93, 10.6, 9.2, 1.3, 0, "steel_red")
    for i in range(4):
        loot(r, "WeaponCabinet", -106.8 + i * 5.6, 11, 0.06, 180)
        loot(r, "WeaponCabinet", -40 + i * 5.6, 11, 0.06, 180)
    for i in range(3):
        loot(r, "AmmoBox", -9 + i * 2.8, 9.6, 0.06, 180)
    pile(r, ("MilitaryCrate", -14, 10.5, 0, 180))
    parts.hatch(r, "paint_yellow", -60, 14, -50, 23, 0.07, 4, 1.2, 0.6)
    # ---------------------------------------------------------------- Infirmary: x 0..110, y 8..65
    for i in range(7):  # A bed under each window; monitors and curtains in front of the pillars.
        x = (i + 1) * 220 / 15
        r.put("HospitalBed", x, N, 0.06, 0)
        r.put("Monitor", x + 5.5, N - 1.6, 0.06, 0)
        if i < 6:
            r.put("Curtain", x + 110 / 15, N, 0.06, 0)
    for i in range(3):
        x = 20 + i * 12.4
        r.put("HospitalBed", x + 60, 32, 0.06, 180)
        r.put("Monitor", x + 56.4, 33.6, 0.06, 180)
        r.put("Curtain", x + 66.2, 32.35, 0.06, 180) if i < 2 else None
    r.wall("tile_mint", (68, 32), (109.5, 32), 0.06, 9, 0.5)
    r.box("tile_mint", 67.4, 31.5, 0.06, 68, 32.5, 9.4)
    # The nurses: a counter that looks to the door and two desks behind it.
    r.put("Reception", 36, 26, 0.06, 0)
    chairs(r, [(32, 28.6, 0), (40, 28.6, 0)])
    r.put("OfficeDesk", 30, 38, 0.06, 0)
    r.put("OfficeDesk", 42, 38, 0.06, 0)
    chairs(r, [(30, 41.6, 0), (42, 41.6, 0)])
    r.put("MedShelf", 21.8, CN, 0.06, 180)
    r.put("MedShelf", 45, CN, 0.06, 180)
    r.put("MedShelf", 0.5, 16.4, 0.06, 90)
    r.put("MedkitShelf", 36, CN, 0.06, 180)
    r.put("Sinks", 70, CN, 0.06, 180)
    r.put("MedShelf", 0.5, 25, 0.06, 90)
    r.put("MedShelf", 0.5, 34, 0.06, 90)
    r.put("OxygenTanks", 0.5, 43, 0.06, 90)
    r.put("OxygenTanks", 71, 31.7, 0.06, 0)
    washroom(r, (94, 22, True), 18.4, "TOILETS")
    r.put("InstrumentCart", 52, 48, 0.06, 20)
    r.put("InstrumentCart", 18, 50, 0.06, -15)
    for x in (79, 83, 87, 91):
        loot(r, "WallMedkit", x, CN + 0.7, 5, 180)
    parts.sign(r, "FIRST AID", 85, CN, 10.6, 12, 2, 180, "steel_green")
    # ---------------------------------------------------------------- Workshop of weapons: x -110..0, y -65..-8
    for i in range(4):
        r.put("PartsWall", -103 + i * 11, CS, 0.06, 0)
    for i in range(2):
        r.put("PartsWall", -36 + i * 11, CS, 0.06, 0)
    for i in range(2):
        for j in range(3):
            x, y = -88 + j * 26, -28 - i * 17
            r.put("Workbench", x, y - 2, 0.06, 0)
            r.put("Workbench", x, y + 2.0, 0.06, 180)
    for y in (-20, -32, -44, -56):
        r.put("PartsWall", -109.5, y, 0.06, 90)
    for x in (-95.33, -66, -51.33):  # Between the windows
        r.put("Lathe", x, -60.2, 0.06, 90)
    for x in (-80.67, -36.67):
        r.put("DrillPress", x, -62.6, 0.06, 180)
    r.put("ArmoryCounter", -27, -62.8, 0.06, 180)
    r.put("GunRack", -8, -44, 0.06, 90)
    r.put("GunRack", -8, -30, 0.06, 90)
    loot(r, "ToolCart", -76, -36, 0.06, 20)
    loot(r, "ToolCart", -50, -52, 0.06, -15)
    loot(r, "WeaponCabinet", -2.2, -56, 0.06, -90)
    loot(r, "WeaponCabinet", -2.2, -50, 0.06, -90)
    # ---------------------------------------------------------------- Small warehouse of resources: x 0..110, y -65..-8
    for j in range(2):
        for i in range(5):
            x = 14 + i * 13 + (30 if i > 1 else 0)
            y = (-24, -40)[j] if i < 2 else (-34, -48)[j]  # At the east they leave room before the lift.
            r.put("SupplyRack", x, y + 0.05, 0.06, 0)
            r.put("SupplyRack", x, y - 0.05 + 0.1, 0.06, 180)
    for y in (-18, -29.5, -41):
        r.put("SupplyRack", 109.5, y, 0.06, -90)
        r.put("AmmoShelf", 0.5, y, 0.06, 90)
    for x, a in ((3.2, 180), (8.5, 182), (13.8, 179), (28.5, 180), (33.8, 183), (78, 178), (83.3, 180)):  # Along the front, lower than the windows.
        r.put("CratePile", x, -62.2, 0.06, a)
    pile(r, ("WoodenCrate", 40.2, -62.6, 0, 180), ("WoodenCrate", 45, -62.6, 0, 178), ("WoodenCrate", 60, -62.6, 0, 180),
         ("MilitaryCrate", 106.6, -62.5, 0, 180), ("MilitaryCrate", 101, -62.5, 0, 180))
    for i in range(4):
        r.put("Barrel", 30 + (i % 2) * 2.7, -9.9 - (i // 2) * 2.7, 0.06)
    parts.hatch(r, "paint_yellow", 40, -52, 60, -18, 0.07, 6, 1.4, 0.6)
    loot(r, "ToolCart", 86, -11, 0.06, 0)
    r.put("Pallet", 91.6, -11, 0.06, 0)


def floor_three(k):
    r = k.of("HQ piso 3").to(0, 0, level(3))
    g = r.ghost()
    for x in (-60, 0, 44):
        r.put("Plant", x, 5.6, 0.06)
    for x in (-24, 30):
        r.put("Bench", x, 6.2, 0.06, 0)
    for x, y, yaw in ((-66, 7.5, 0), (51, 7.5, 0), (-40, CN, 180), (71, CN, 180)):
        r.put("Extinguisher", x, y, 2.6, yaw)
    r.put("FlagStand", -73, 5.6, 0.06)
    r.put("FlagStand", 73, 5.6, 0.06)
    # ---------------------------------------------------------------- Command room: x -110..14, y 8..65
    big_screen(r, "screen_map", -48, N - 0.1, 9.9, 16, 9.8, 0)
    for x, p in ((-66.5, "screen_radar"), (-29.5, "screen_status"), (-84, "screen_text"), (-12, "screen_gates")):
        big_screen(r, p, x, N - 0.1, 11.6, 11.4, 6.6, 0)
    for x, p in ((-66.5, "screen_hailguard"), (-29.5, "screen_skyward"), (-84, "screen_status"), (-12, "screen_radar")):
        big_screen(r, p, x, N - 0.1, 5.6, 6.6, 4.1, 0)
    for j, y in enumerate((53, 43)):
        for i in range(6):
            x = -81 + i * 13.2
            r.put("Workstation" if (i + j) % 3 else "StationGates", x, y, 0.06, 0)
            r.put("Armchair", x, y - 3.4, 0.06, 180)
    # The desk of who commands, behind the operators, and the control of the hatch on the wall, under the map.
    r.put("ChiefDesk", -48, 30, 0.06, 180)
    r.put("Armchair", -48, 26, 0.06, 180)
    r.put("HatchControl", -48, N, 0.06, 0)
    r.mark("Control", -48, N - 1.6, 0.06, 0, opens="Hatch", title="BUNKER HATCH")
    for i in range(7):
        r.put("ServerRack", -109.5, 20 + i * 3.3, 0.06, 90)
    for i in range(3):
        r.put("ServerRack", -106 + i * 3.3, CN, 0.06, 180)
    r.put("Whiteboard", 13.5, 32, 4, -90)
    r.put("MeetingTable", 4, 38, 0.06, 90)
    chairs(r, [(-1.6, 31 + i * 4.4, -90) for i in range(4)] + [(9.6, 31 + i * 4.4, 90) for i in range(4)])
    r.put("FlagStand", -56, 25, 0.06)
    r.put("FlagStand", -40, 25, 0.06)
    loot(r, "FilingCabinet", -30, 10.6, 0.06, 180)
    loot(r, "FilingCabinet", -27, 10.6, 0.06, 180)
    loot(r, "WeaponCabinet", -80, 11, 0.06, 180)
    # ---------------------------------------------------------------- Strategic map: x 14..110, y 8..65
    r.put("WarTable", 50, 36, 0.06, 0)
    for x in (42, 58):
        r.put("TubeLamp", x, 36, CLEAR - 7, 0)
    big_screen(r, "screen_map", 109.4, 36, 9, 19, 11.9, -90)
    r.put("Whiteboard", 14.5, 46, 4, 90)
    big_screen(r, "map", 14.6, 28, 8.4, 16, 10, 90)
    for i in range(3):
        r.put("Bookcase", 26 + i * 6.4, CN, 0.06, 180)
    r.put("MeetingTable", 88, 36, 0.06, 90)
    chairs(r, [(82.4, 29 + i * 4.6, -90) for i in range(4)] + [(93.6, 29 + i * 4.6, 90) for i in range(4)])
    for x in (22, 95.3):
        r.put("FlagStand", x - 0.6, 62.6, 0.06)
    r.put("OfficeDesk", 36, 57, 0.06, 0)
    r.put("OfficeDesk", 66, 57, 0.06, 0)
    chairs(r, [(36, 60.4, 0), (66, 60.4, 0)])
    loot(r, "FilingCabinet", 80, 10.6, 0.06, 180)
    loot(r, "FilingCabinet", 83, 10.6, 0.06, 180)
    loot(r, "FilingCabinet", 86, 10.6, 0.06, 180)
    r.put("Plant", 104, 12, 0.06)
    # ---------------------------------------------------------------- General: x -110..-58, y -65..-8
    r.put("ChiefDesk", -88, -52, 0.06, 0 + 180)  # In front of a window, with a flag at each side of it.
    r.put("Armchair", -88, -56.4, 0.06, 180)
    chairs(r, [(-91.5, -46.5, 0), (-84.5, -46.5, 0)])
    r.put("FlagStand", -95.93, -62.2, 0.06)
    r.put("FlagStand", -81.27, -62.2, 0.06)
    for i in range(3):
        r.put("Bookcase", -109.5, -50.6 + i * 14.44, 0.06, 90)  # Between the windows.
    r.put("Sofa", -100, -13, 0.06, 0)
    r.put("Sofa", -100, -28, 0.06, 180)
    low_table(r, -100, -20.5, 6, 3)
    r.put("MeetingTable", -68, -30, 0.06, 90)
    chairs(r, [(-73.5, -36.6 + i * 4.4, -90) for i in range(4)] + [(-62.5, -36.6 + i * 4.4, 90) for i in range(4)])
    r.put("Plant", -95.33, -62.4, 0.06)
    r.put("Plant", -66, -62, 0.06, 0)
    big_screen(r, "plan", -58.6, -44, 8.6, 8.4, 7, -90)
    loot(r, "WeaponCabinet", -88, -10.2, 0.06, 0)
    # ---------------------------------------------------------------- Colonel: x -58..-14
    r.put("ChiefDesk", -36.67, -53, 0.06, 180)
    r.put("Armchair", -36.67, -57.4, 0.06, 180)
    chairs(r, [(-39.67, -47.5, 0), (-33.67, -47.5, 0)])
    r.put("FlagStand", -51.93, -62.2, 0.06)
    r.put("FlagStand", -22.6, -62.2, 0.06)
    for i in range(2):
        r.put("Bookcase", -57.5, -52 + i * 6.4, 0.06, 90)
        r.put("Bookcase", -14.5, -52 + i * 6.4, 0.06, -90)
    r.put("Sofa", -55.6, -28, 0.06, 90)
    low_table(r.to(-50, -28, 0, 90), 0, 0, 6, 3)
    chairs(r, [(-45, -30.6, -90), (-45, -25.4, -90)])
    loot(r, "FilingCabinet", -16.4, -30, 0.06, -90)
    loot(r, "FilingCabinet", -16.4, -27, 0.06, -90)
    r.put("Plant", -54, -13, 0.06)
    r.put("Plant", -18, -13, 0.06)
    # ---------------------------------------------------------------- Commanders: x -14..46
    # Three offices and a meeting room, with partitions of glass; the dividing ones go between the windows.
    for x in (-3, 15, 34):
        r.put("OfficeDesk", x, -55, 0.06, 180)
        r.put("Armchair", x, -59, 0.06, 180)
        r.put("Armchair", x, -50.6, 0.06, 0)
    parts.glazed(r, (-13.5, -42), (45.5, -42), [(x + 13.5, f"COMMANDER {i + 1}") for i, x in enumerate((-3, 15, 34))], -78)
    for x in (7.5, 22):
        parts.glazed(r, (x, S), (x, -42.2))
    parts.glazed(r, (20.5, CS), (20.5, -36.2), [(6, "BRIEFING ROOM")])
    parts.glazed(r, (20.3, -36), (45.5, -36))
    r.put("MeetingTable", 33.5, -26, 0.06, 0)
    chairs(r, [(26.6 + i * 4.6, -31.6, 180) for i in range(4)] + [(26.6 + i * 4.6, -20.4, 0) for i in range(4)])
    r.put("Whiteboard", 45.5, -26, 4, -90)
    for i in range(2):
        r.put("Bookcase", -13.5, -36 + i * 6.4, 0.06, 90)
    for i in range(3):
        loot(r, "FilingCabinet", -2 + i * 2.7, -10.6, 0.06, 0)
    r.put("FlagStand", 36.07, -62.2, 0.06)
    r.put("Plant", -7.33, -62, 0.06)
    # ---------------------------------------------------------------- Sergeants: x 46..110
    for j, y in enumerate((-55, -42)):
        for x in (58, 70, 82, 94):
            r.put("OfficeDesk", x, y, 0.06, 180)
            r.put("Armchair", x, y - 3.6, 0.06, 180)
    r.put("LockerBank", 76, -23, 0.06, 0)  # Against the shaft of the lift,
    r.put("LockerBank", 102, -23.25, 0.06, 0)  # and against their washroom.
    washroom(r, (96, -23, False), -18.6, "TOILETS", "wood_dark")
    parts.glazed(r, (46.5, -35.5), (109.5, -35.5), [(17.5, "SERGEANTS"), (41.5, "SERGEANTS")], -78)  # Their desks, apart from the lockers and the table.
    r.put("Whiteboard", 46.5, -24, 4, 90)
    r.put("MeetingTable", 59.4, -21.6, 0.06, 90)  # Along the shaft: at its left one goes from the door to the desks.
    chairs(r, [(53.8, -28.4 + i * 4.6, 90) for i in range(3)] + [(65, -28.4 + i * 4.6, -90) for i in range(3)])
    for i in range(4):
        loot(r, "Locker", 85.2 + i * 2.5, -10.2, 0.06, 0)
    loot(r, "FilingCabinet", 48.6, -56, 0.06, 90)
    loot(r, "FilingCabinet", 48.6, -53, 0.06, 90)


def floor_four(k):
    r = k.of("HQ piso 4").to(0, 0, level(4))
    g = r.ghost()
    duct(r, -5.4, -86, 86)
    for x in (-30, 30):
        r.put("Extinguisher", x, 7.5, 2.6, 0)
    lib.load(k.store, "KeypadPost")
    # ---------------------------------------------------------------- The three systems
    for x0, x1, station, picture, title, opens in ((-110, -36, "StationHailguard", "screen_hailguard", "HAILGUARD", "Hailguard"), (-36, 36, "StationSkyward", "screen_skyward", "SKYWARD", "Skyward"), (36, 110, "StationIrongate", "screen_irongate", "IRONGATE 35 MM", "Irongate")):
        m = (x0 + x1) / 2
        big_screen(r, picture, m, N - 0.1, 9.35, 14.2, 8.8, 0)
        big_screen(r, "screen_radar", m - 16.5, N - 0.1, 10.4, 11, 6.9, 0)
        big_screen(r, "screen_map", m + 16.5, N - 0.1, 10.4, 11, 6.9, 0)
        parts.sign(r, title, m, N, CLEAR - 0.75 + 0.05, 16, 1.1, 0, "steel_navy")
        for j, y in enumerate((47, 33.5)):
            for i in range(4 if j else 3):
                x = m + (i - (1.5 if j else 1)) * 12.4
                r.put(station if (i + j) % 2 == 0 else "Workstation", x, y, 0.06, 0)
                r.put("Armchair", x, y - 3.4, 0.06, 180)
        r.put(station.replace("Station", "FireControl"), m, N, 0.06, 0)
        for s in (-1, 1):
            r.mark("Control", m + s * 5, N - 1.6, 0.06, 0, opens=opens, title=title)
        for i in range(5):
            r.put("ServerRack", x0 + 0.5, 22 + i * 3.3, 0.06, 90)
            r.put("ServerRack", x1 - 0.5, 22 + i * 3.3, 0.06, -90)
        r.put("RedLamp", m - 9, CN, 10.4, 180)
        r.put("RedLamp", m + 9, CN, 10.4, 180)
        loot(r, "WeaponCabinet", x0 + 14, 11, 0.06, 180)
        cables(r, CN, x0 + 0.5, x1 - 0.5, CLEAR - 0.9, 180)
    # ---------------------------------------------------------------- Control of the gates: x -110..0, y -65..-8
    # A console with a lever for each gate, under a screen with the plan of the base.
    big_screen(r, "screen_gates", -109.4, -36, 9.9, 16, 9.8, 90)
    r.put("GateControl", -109.5, -36, 0.06, 90)
    for i, (opens, title) in enumerate((("Vehicles", "VEHICLE GATE"), ("Aircraft", "AIRCRAFT GATE"), ("Hatch", "BUNKER HATCH"), ("Hangars", "HANGAR DOORS"), ("Lockdown", "BASE LOCKDOWN"))):
        r.mark("Control", -107.9, -46 + i * 5, 0.06, 90, opens=opens, title=title)
    for j, x in enumerate((-90, -74)):
        for i in range(3):
            r.put("StationGates" if (i + j) % 2 == 0 else "Workstation", x, -50 + i * 13, 0.06, 90)
            r.put("Armchair", x + 3.4, -50 + i * 13, 0.06, 90)
    for i in range(3):
        r.put("ServerRack", -0.5, -58 + i * 3.3, 0.06, -90)
        loot(r, "FilingCabinet", -2, -40 + i * 2.7, 0.06, -90)
    r.put("MeetingTable", -22, -29, 0.06, 90)
    chairs(r, [(-27.6, -35.6 + i * 4.4, -90) for i in range(4)] + [(-16.4, -35.6 + i * 4.4, 90) for i in range(4)])
    r.put("Whiteboard", -22, CS, 4, 0)
    # ---------------------------------------------------------------- Radar and servers: x 0..110, y -65..-8
    for j, y in enumerate((-33.6, -45.4, -57.2)):
        for i in range(8):
            x = 66 + i * 3.1
            r.put("ServerRack", x, y - 0.1, 0.06, 0)
            r.put("ServerRack", x, y + 0.1, 0.06, 180)
        g.box("grate", 64, y - 5.5, 0.06, 90, y - 3.6, 0.1)
    for i in range(6):
        r.put("ServerRack", 109.5, -58 + i * 3.4, 0.06, -90)
    for x in (68, 78, 88):
        g.box("duct", x - 1.2, -64.5, CLEAR - 3.4, x + 1.2, -25.4, CLEAR - 1)
        for y in (-58, -44, -31):
            g.rod("steel_dark", (x, y, CLEAR - 1), (x, y, CLEAR), 0.12, sides=6)
    g.box("duct", 66.4, -28, CLEAR - 3.6, 109.5, -25, CLEAR - 0.8)  # The one that joins them, to the wall.
    for x in (74, 84, 94, 104):
        g.box("steel_light", x - 0.12, -28.15, CLEAR - 3.75, x + 0.12, -24.85, CLEAR - 0.65)
        g.rod("steel_dark", (x, -26.5, CLEAR - 0.8), (x, -26.5, CLEAR), 0.12, sides=6)
    big_screen(r, "screen_radar", 30, S + 0.1, 9.4, 16, 10, 180)
    big_screen(r, "screen_status", 13, S + 0.1, 9.4, 12, 7.5, 180)
    big_screen(r, "screen_text", 47, S + 0.1, 9.4, 12, 7.5, 180)
    for i in range(4):
        r.put("Workstation", 12 + i * 12, -50, 0.06, 180)
        r.put("Armchair", 12 + i * 12, -46.6, 0.06, 0)
        r.put("Workstation", 12 + i * 12, -37, 0.06, 180)
        r.put("Armchair", 12 + i * 12, -33.6, 0.06, 0)
    r.wall("glass_armor", (58, -64), (58, -20), 0.06, 11, 0.2)
    for y in (-64, -53, -42, -31, -20):
        r.box("steel_dark", 57.7, y - 0.25, 0.06, 58.3, y + 0.25, 11.4)
    g.box("steel_dark", 57.7, -64, 11, 58.3, -20, 11.4)
    for i in range(3):
        r.put("ServerRack", 0.5, -30 + i * 3.3, 0.06, 90)
    loot(r, "ToolCart", 40, -14, 0.06, 0)
    r.put("OfficeDesk", 24, -24, 0.06, 0)
    r.put("Armchair", 24, -20.4, 0.06, 0)


def basement(k):
    r = k.of("HQ subsuelo").to(0, 0, level(0))
    g = r.ghost()
    cables(r, 7.5, -109.5, 89.4, CLEAR - 1, 0)
    duct(r, -4.6, -109.5, 109.5)
    for i, x in enumerate((-100, -64, -36, -12, 12, 52, 62, 84)):
        r.put("RedLamp" if i % 2 else "Extinguisher", x, 7.5, 10.4 if i % 2 else 2.6, 0)
    parts.line(r, "paint_yellow", (-109, -6.4), (109, -6.4), 0.5, 0.07)
    parts.line(r, "paint_yellow", (-109, 6.4), (109, 6.4), 0.5, 0.07)
    parts.hatch(r, "paint_yellow", 89.6, 3, 104.4, 6.1, 0.07, 3, 1, 0.4)
    release(r, 106.9, 7.5, 0)
    r.put("CratePile", -105, 3.4, 0.06, 10)
    for x in (-97.6, 105.2):
        r.put("Barrel", x, -6 if x < 0 else -4.6, 0.06)
        r.put("Barrel", x + 2.8, -6 if x < 0 else -4.8, 0.06)
    # ---------------------------------------------------------------- Vehicle parts: x -110..-50, y 8..65
    for i in range(5):
        r.put("PartsRack", -104 + i * 11.4, N - 1.75, 0.06, 0)
    for y in (22, 33.5, 45):
        r.put("PartsRack", -107.7, y, 0.06, 90)
    for x, y, a in ((-92, 48, 0), (-82, 48, 0), (-72, 48, 0)):
        r.put("EngineStand", x, y, 0.06, a)
    for x, y in ((-92, 36), (-84, 36)):
        r.put("TrackRoll", x, y, 0.06)
    for i in range(6):
        r.put("Tyres", -56 - (i % 2) * 5.2, 24 + (i // 2) * 5.4, 0.06, i * 20)
    lib.load(k.store, "JetEngine_0", "WeaponCart_0")
    r.put("JetEngine_0", -60, 47, 0.06, 0)
    loot(r, "ToolCart", -100, 28, 0.06, 90)
    pile(r, ("WoodenCrateShut", -107, 10.4, 0, 180), ("WoodenCrate", -102.2, 10.4, 0, 178), ("WoodenCrate", -106.9, 10.4, 2.94, 183), ("MilitaryCrate", -97, 10.5, 0, 180))
    pile(r, ("MilitaryCrateShut", -53.3, 10.5, 0, 180), ("MilitaryCrate", -58.9, 10.5, 0, 180), ("MilitaryCrate", -53.4, 10.5, UP, 180))
    parts.hatch(r, "paint_yellow", -88, 12, -72, 30, 0.07, 5, 1.2, 0.5)
    # ---------------------------------------------------------------- Weapon parts: x -50..0
    for i in range(4):
        r.put("PartsWall", -44 + i * 11.4, N, 0.06, 0)
    for y in (22, 33, 44):
        r.put("PartsWall", -49.5, y, 0.06, 90)
        r.put("PartsWall", -0.5, y, 0.06, -90)
    for y in (28, 40):
        r.put("Workbench", -25, y - 2, 0.06, 0)
        r.put("Workbench", -25, y + 2, 0.06, 180)
    r.put("ArmoryCounter", -25, 51, 0.06, 0)
    loot(r, "WeaponCabinet", -40, 11, 0.06, 180)
    loot(r, "WeaponCabinet", -10, 11, 0.06, 180)
    loot(r, "ToolCart", -13, 34, 0.06, 80)
    pile(r, ("MilitaryCrateShut", -46.6, 10.5, 0, 180), ("MilitaryCrate", -46.6, 10.5, UP, 180))
    pile(r, ("WoodenCrateShut", -3, 10.4, 0, 180), ("AmmoBox", -4.2, 10.4, 2.94, 180), ("AmmoBox", -1.8, 10.4, 2.94, 176))
    # ---------------------------------------------------------------- Ammunition: x 0..50
    for i in range(4):
        r.put("AmmoShelf", 6.5 + i * 11.4, N, 0.06, 0)
    for y in (22, 33, 44, 54):
        r.put("AmmoShelf", 0.5, y, 0.06, 90) if y < 54 else None
        r.put("AmmoShelf", 49.5, y, 0.06, -90) if y < 54 else None
    for i in range(3):
        r.put("ShellPallet", 15 + i * 9.5, 46, 0.06)
    r.put("MissileCradle", 25, 36, 0.06, 0)
    r.put("MissileCradle", 25, 29, 0.06, 0)
    pile(r, ("MilitaryCrateShut", 3.4, 10.5, 0, 180), ("MilitaryCrateShut", 9, 10.5, 0, 180), ("WoodenCrate", 14.2, 10.4, 0, 180),
         *(("AmmoBox", x, 10.4, UP, a) for x, a in ((2.1, 180), (4.7, 184), (7.7, 180), (10.3, 177))))
    pile(r, ("MilitaryCrateShut", 46.5, 10.5, 0, 180), ("MilitaryCrate", 40.9, 10.5, 0, 180), ("MilitaryCrate", 46.4, 10.5, UP, 180))
    parts.sign(r, "DANGER  -  EXPLOSIVES", 25, N - 2.9 + 2.9, 11.6, 18, 1.8, 0, "steel_red")
    # ---------------------------------------------------------------- Gear: x 50..89
    for i in range(3):
        r.put("GearShelf", 57.5 + i * 11.8, N, 0.06, 0)
    for y in (22, 33, 44):
        r.put("GearShelf", 88.5, y, 0.06, -90)
        r.put("GearShelf", 50.5, y, 0.06, 90)
    for x in (63.5, 76):
        for y in (32, 37, 47, 52):
            r.put("ClothesRail", x, y, 0.06, 0)
    for x in (61, 79.5):
        r.put("ChangingBench", x, 22, 0.06, 0)
    for i in range(4):
        loot(r, "Locker", 54 + i * 2.5, 10.2, 0.06, 180)
        loot(r, "Locker", 79.6 + i * 2.5, 10.2, 0.06, 180)
    # ---------------------------------------------------------------- Medicines and medkits: x -110..-60, y -65..-8
    for i in range(5):
        r.put("MedShelf", -105 + i * 9.2, S, 0.06, 180)
    for y in (-52, -42, -32, -22):
        r.put("MedkitShelf", -109.5, y, 0.06, 90)
    for y in (-52, -43, -34, -25):
        r.put("MedShelf", -60.5, y, 0.06, -90)
    for y in (-30, -42):
        r.put("MedShelf", -90, y + 0.05, 0.06, 0)
        r.put("MedShelf", -90, y + 0.0, 0.06, 180)
        r.put("MedkitShelf", -79, y + 0.05, 0.06, 0)
        r.put("MedkitShelf", -79, y, 0.06, 180)
    r.put("OxygenTanks", -102, CS, 0.06, 0)
    r.put("OxygenTanks", -98, CS, 0.06, 0)
    for x in (-74, -70, -66):
        loot(r, "WallMedkit", x, CS - 0.7, 5, 0)
    # ---------------------------------------------------------------- Operating rooms: x -60..-34 and -34..-8
    for x0 in (-60, -34):
        m = x0 + 13
        r.put("OperatingTable", m, -44, 0.06, 0)
        r.put("SurgeryLamp", m, -44, CLEAR, 0)
        r.put("Monitor", m - 4.6, -50, 0.06, 150)
        r.put("Monitor", m + 4.6, -50, 0.06, 210)
        r.put("InstrumentCart", m + 4.4, -42, 0.06, 90)
        r.put("InstrumentCart", m - 4.4, -41, 0.06, 80)
        r.put("OxygenTanks", x0 + 5, S, 0.06, 180)
        r.put("MedShelf", m + 4, S, 0.06, 180)
        r.put("Sinks", x0 + 0.5, -20, 0.06, 90)
        r.put("MedShelf", x0 + 25.5, -24, 0.06, -90)
        big_screen(r, "screen_medical", x0 + 0.6, -44, 8.4, 6.4, 4, 90)
        r.put("HospitalBed", x0 + 25.4, -15.2, 0.06, -90)
        r.put("Curtain", x0 + 0.5, -30, 0.06, 90)  # Between where they wash and the table.
        r.put("Curtain", x0 + 25.5, -30, 0.06, -90)
        g.box("tile", m - 7, -53, 0.06, m + 7, -35, 0.09)
        parts.line(r, "paint_red", (x0 + 1, -30), (x0 + 25, -30), 0.4, 0.07)
        loot(r, "WallMedkit", x0 + 25.4 - 0.7, -38, 5, -90)
    # ---------------------------------------------------------------- Vests and helmets: x -8..8, y -65..-8
    for y in (-22, -33, -44, -55):
        r.put("GearShelf", -7.5, y, 0.06, 90)
    for i in range(7):
        r.put("VestStand", 4.6, -19 - i * 5.6, 0.06, -90)
    pile(r, ("MilitaryCrate", -3.4, -62.5, 0, 180), ("MilitaryCrate", 3.4, -62.5, 0, 180))
    # ---------------------------------------------------------------- Accessories of weapons: x 8..60
    for y in (-26, -38):
        for x in (22, 34, 46):
            r.put("AccessoryCase", x, y, 0.06, 0)
    for i in range(4):
        r.put("PartsWall", 15 + i * 11.4, S, 0.06, 180) if i % 2 else r.put("GunWall", 15 + i * 11.4, S, 0.06, 180)
    for y in (-22, -34, -46):
        r.put("PartsWall", 59.5, y, 0.06, -90)
        r.put("GunWall" if y != -34 else "PartsWall", 8.5, y - 2, 0.06, 90)
    r.put("ArmoryCounter", 34, -51, 0.06, 180)
    loot(r, "WeaponCabinet", 14, -11, 0.06, 0)
    loot(r, "WeaponCabinet", 20, -11, 0.06, 0)
    pile(r, ("MilitaryCrateShut", 56.6, -10.5, 0, 0), ("AmmoBox", 55.4, -10.4, UP, 0), ("AmmoBox", 57.9, -10.4, UP, -5), ("WoodenCrate", 51.6, -10.4, 0, 0))
    # ---------------------------------------------------------------- Main storage: x 60..110
    for j, y in enumerate((-28, -42)):
        for x in (74, 86.5):
            r.put("SupplyRack", x, y + 0.05, 0.06, 0)
            r.put("SupplyRack", x, y, 0.06, 180)
    for i in range(4):
        r.put("SupplyRack", 67 + i * 11.6, S, 0.06, 180) if i < 4 else None
    for y in (-20, -32, -44):
        r.put("SupplyRack", 109.5, y, 0.06, -90)
    r.put("CratePile", 63.2, -10.8, 0.06, 0)
    r.put("CratePile", 68.6, -10.9, 0.06, 3)
    pile(r, ("WoodenCrateShut", 107.1, -10.4, 0, 0), ("WoodenCrate", 102.3, -10.4, 0, 2), ("WoodenCrate", 107, -10.4, 2.94, -3))
    pile(r, ("MilitaryCrateShut", 62.5, -40, 0, 90), ("MilitaryCrate", 62.5, -45.6, 0, 90), ("MilitaryCrate", 62.5, -40.1, UP, 90))


def build(k):
    furniture.build(k.store)
    if "Workbench" not in k.store.props:
        hangars.props(k.store)
    floor_one(k)
    floor_two(k)
    floor_three(k)
    floor_four(k)
    basement(k)
