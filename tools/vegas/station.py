"""Encore Station: the buses that came from other towns. A hall with tickets and lockers, a coffee shop, an office over the roof,
and three platforms under wings of concrete. Same frame as The Little Star: x to the south, y to the east."""

import math

import fit
import neon as N
import parts
import plan as P
import shapes
import shell

AT = (7, 14)
W, D = 110, 52
HIGH = 22


def hall(k):
    s = shell.Shell(k, W, D, (0, HIGH, HIGH + 13), lambda n, side: "stucco_yellow" if n == 1 else "stucco_teal", 1.2, 51)
    s.outline[2] = (0, 18, 44, D)
    s.stairwell(0, 29, 1, 2, "paper_white", "Escalera", True, skin="stucco_teal")
    wait = s.room(1, "Sala de espera", 32, 0, 80, D, "tile_teal", "terrazzo_cream", "ceil", (0, 0), skirt="tile_blue")
    sell = s.room(1, "Taquillas", 0, 0, 32, 29, "paper_cream", "terrazzo_cream", "ceil", (3, 2), "Downlight")
    bags = s.room(1, "Consigna", 12, 29, 32, D, "plaster_green", "lino", "ceil", (2, 1), "Downlight")
    cafe = s.room(1, "Café Última Parada", 80, 0, W, 28, "paper_wine", "tile_floor", "ceil", (2, 2), "Globe")
    wc = s.room(1, "Baños", 80, 28, W, D, "tile_white", "tile_floor", "ceil", (3, 1), "Downlight", clear=13, skirt=None)
    boss = s.room(2, "Control de salidas", 12, 18, 44, D, "paper_teal", "carpet_sand", "ceil", (3, 2), "Downlight")
    s.door(1, "x", 0, 56, 14, 12, "DoorWhite", 80, True, trim="chrome_old")
    s.door(1, "x", D, 48, 9, 11, "DoorWhite", 70, True, trim="chrome_old")
    s.door(1, "x", D, 66, 9, 11, "DoorWhite", 74, True, trim="chrome_old")
    s.door(1, "x", 0, 94, 7, 10, "DoorWood", 60, True, trim="chrome_old")
    s.door(1, "y", 32, 7, 6, 9.4, "DoorWood", 70)
    s.door(1, "y", 32, 41, 7, 9.4, None, trim="chrome_old")
    s.door(1, "y", 80, 14, 8, 10, None, trim="chrome_old")
    s.door(1, "y", 80, 40, 6, 9.4, "DoorWood", 65)
    s.door(1, "x", 29, 6, 5.6, 9.2, "DoorGrey", 75)
    s.door(1, "x", D, 22, 7, 9.4, "DoorGrey", 60, True)
    s.door(2, "x", 29, 6, 5.2, 8.6, "DoorGrey", 80)
    land = s.room(2, "Rellano", 0, 18, 12, 29, "paper_white", "lino", "ceil", (1, 1), "Downlight")
    s.door(2, "y", 12, 23.5, 5.2, 8.6, "DoorWood", 70)
    s.door(2, "x", 18, 34, 5.4, 9, "DoorWhite", 70, trim="chrome_old")
    for i, c in enumerate((40, 72)):
        s.window(1, "x", 0, c, 12, 16, 1.4, i + 1, 3, 4, "chrome_old")
    for i, c in enumerate((8, 23, 84, 104)):
        s.window(1, "x", 0, c, 8, 8, 3, (1, 0, 2, 1)[i], 2, 1, "chrome_old")
    s.window(1, "y", 0, 14, 12, 8, 3, 3, 3, 1, "chrome_old")
    s.window(1, "y", W, 14, 12, 8, 3, 1, 3, 1, "chrome_old")
    s.window(2, "x", 18, 23, 12, 6.4, 3, 2, 3, 1, "chrome_old")
    s.window(2, "x", D, 28, 24, 6.4, 3, 1, 6, 1, "chrome_old")
    s.window(2, "y", 44, 36, 20, 6.4, 3, 0, 5, 1, "chrome_old")
    s.build("roof_tar", 2.8, "limestone")
    c = s.inside(wait)
    for a in (11, 24, 37):
        for b in (20, 30):
            for i in range(2):
                if (a, b, i) != (24, 30, 1):
                    c.put("PlasticSeats", a, b + i * 0.15, 0, 180 * i)
    for a, b in ((6, 13), (42, 13), (6, 40), (42, 40)):
        c.box("tile_blue", a - 1.2, b - 1.2, 0, a + 1.2, b + 1.2, 3)
        c.box("tile_teal", a - 1, b - 1, 3, a + 1, b + 1, HIGH - 1.4)
    for a in (12, 24, 36):
        for b in (12, 26, 40):
            c.put("PanelLamp", a, b, HIGH - 1.4, 90)
    f = s.side(wait, "N", 25)
    board(f.to(0, 0, 13.4))
    fit.put(s, wait, "N", 25, "MetroMap", z=8.6)
    fit.loot(s, wait, "E", 27, "VendingMachine")
    fit.put(s, wait, "E", 48, "TicketMachine")
    fit.put(s, wait, "W", 26, "TicketMachine")
    fit.put(s, wait, "W", 31, "TicketMachine")
    c.put("PopcornCart", 38, 6, 0, 30)
    for n, x, y, q in (("Suitcase0", 16, 9, 40), ("SuitcaseOpen", 29, 14, 10), ("Suitcase2", 34, 24.8, 70), ("Duffel", 10, 24.6, 0)):
        c.put(n, x, y, 0, q)
    fit.rubble(s, wait, 4, 26, "ceil")
    # Tickets: three windows with their counter
    c = s.inside(sell)
    for i in range(4):
        c.put("Counter", 5 + i * 5, 14.6, 0, 0)
    c.box("ply", 2, 11.8, 9, 23, 12.4, HIGH - 1.4)
    for i in range(4):
        c.box("wood_dark", 1.8 + i * 6.9, 11.8, 3.8, 2.4 + i * 6.9, 12.4, 9)
    for i in range(3):
        c.ghost().box("tank_glass", 2.4 + i * 6.9, 12.0, 4.6, 8.7 + i * 6.9, 12.1, 9) if i != 1 else None
        c.put("TillDesk", 5.5 + i * 6.9, 13.6, 3.8, 180)
    N.letters(c.to(12.5, 11.7), "TICKETS", 0, 11, 2.6, "amber", "BROADWAY", 0.75, 3)
    fit.put(s, sell, "N", 22, "OfficeDesk", off=2)
    fit.loot(s, sell, "N", 14.5, "FilingCabinet")
    fit.loot(s, sell, "W", 20, "WeaponCabinet")
    # Lockers
    for a in (6.5,):
        fit.put(s, bags, "W", a + 1, "LockerBank")
    fit.loot(s, bags, "W", 15.4, "Locker")
    fit.loot(s, bags, "W", 18, "Locker")
    c = s.inside(bags)
    c.put("LuggageCart", 14, 14, 0, 50)
    fit.loot_free(s, bags, 14, 5, "WoodenCrate", 12)
    # Coffee
    c = s.inside(cafe)
    for i in range(3):
        c.put("Counter", 8 + i * 5, 21, 0, 0)
        c.put("BarStool", 8 + i * 5, 16)
    c.put("SodaFountain", 13, 20.6, 3.8)
    fit.put(s, cafe, "N", 24, "DrinkFridge")
    fit.put(s, cafe, "N", 12, "MenuBoard", z=9)
    for a, b in ((25, 8), (8, 7)):
        c.put("RoundTable", a, b)
        for t in (30, 160, 270):
            c.to(a, b, 0, t).put("DinerChair", 0, 2.9)
    fit.put(s, cafe, "E", 14, "IceBox")
    fit.loot(s, cafe, "E", 20, "BunkChest")
    fit.restroom(s, wc, "N", 6, 4)
    fit.loot(s, wc, "E", 6, "WallMedkit", z=4)
    # The office over the roof: who said when each bus left
    fit.put(s, boss, "E", 17, "Workstation", off=1.8)
    fit.put(s, boss, "N", 10, "Workstation", off=1.8)
    fit.put(s, boss, "N", 22, "FilingCabinet", off=1.4)
    fit.loot(s, boss, "W", 28, "MilitaryCrate", off=1.8)
    s.inside(boss).put("CotField", 24, 9, 0, 80)
    s.inside(boss).put("Chair", 23, 20, 0, 60)
    fit.loot(s, boss, "S", 28, "AmmoBox", off=1)
    # On the low roof
    z = HIGH
    import crown

    for x, y in ((62, 30), (76, 30), (92, 40)):
        crown.box(k.to(x, y, z))
    shell.loot(k, "MilitaryCrate", 100, 12, z, 30)
    k.put("Sandbags", 100, 4, z)
    k.put("Parasol2", 50, 8, z)
    k.put("PoolChair", 55, 12, z, 20)
    return s


def board(f):
    """The table of departures: rows of little flaps, almost all stuck."""
    g = f.ghost()
    g.box("p_black", -13, -0.9, -1.4, 13, 0, 6.6)
    g.box("chrome_old", -13.4, -1, 6.6, 13.4, 0, 7)
    g.box("chrome_old", -13.4, -1, -1.8, 13.4, 0, -1.4)
    g.text("paint_amber", "DEPARTURES", 0, -0.95, 5.2, 1.2)
    for i, (a, b, c) in enumerate((("08:15", "NEW HOPE", "DELAYED"), ("09:40", "OLD QUARRY", "CANCELLED"), ("11:05", "RIVER TOWN", "CANCELLED"), ("12:30", "BIG CITY", "CANCELLED"))):
        z = 3.6 - i * 1.35
        g.box("enamel_dark", -12.6, -0.95, z - 0.25, 12.6, -0.9, z + 0.9)
        for x, w in ((-10.4, a), (-3, b), (7.6, c)):
            g.text("paint_white" if c != "DELAYED" or w != c else "paint_amber", w, x, -0.98, z, 0.85)


def front(k):
    f = k.to(56, -1.2)
    f.box("limestone", -30, -12, 14, 30, 0, 15.2, 0.2)
    f.ghost().box("enamel_teal", -30.2, -12.2, 14.2, 30.2, -11.9, 15)
    for x in (-26, -9, 9, 26):
        f.ghost().beam("chrome_old", (x, -10.6, 15.2), (x, 0, 21), 0.35)
    N.letters(f, "ENCORE STATION", 0, 15.4, 4.4, "amber", "BROADWAY", 0.8, 6, y=-11.4)
    N.tube(f.to(0, -12.4), "cyan", [(-29.6, 14.6), (29.6, 14.6)], 0.18, True)
    # A tall blade with the clock
    b = k.to(92, -3.4)
    b.box("stucco_teal", -3, -2.6, -0.6, 3, 2.2, 52, 0.4)
    for i, c in enumerate("BUS"):
        N.letters(b, c, 0, 34 - i * 7.2, 6, "pink", "BROADWAY", 1.0 if i != 1 else 0, i, y=-2.75)
    for y, yaw in ((-2.7, 0), (2.3, 180)):
        q = b.to(0, y, 46, yaw)
        q.ghost().rod("enamel_cream", (0, 0, 0), (0, -0.4, 0), 3.4, sides=24)
        q.ghost().rod("chrome_old", (0, 0, 0), (0, -0.25, 0), 3.8, sides=24)
        for a, n in ((-70, 1.8), (140, 2.7)):
            q.ghost().beam("p_black", (0, -0.5, 0), (n * math.sin(math.radians(a)), -0.5, n * math.cos(math.radians(a))), 0.1, 0.4)


def platforms(k):
    """Three islands with their wings, buses that did not leave, and the lane to the street of the east."""
    g = k.ghost()
    y0, y1 = 82, 186
    parts.plate(k, "sidewalk", 2, 0, 122, 80, -0.6, 0, [(AT[0], AT[1], AT[0] + W, AT[1] + D)])
    k.box("asphalt", 2, 80, -0.9, 122, 203, -0.5)
    for i, x in enumerate((26, 62, 98)):
        k.box("sidewalk", x - 5, y0, -0.6, x + 5, y1, 0)
        g.box("paint_old", x - 5, y0, 0, x - 4.4, y1, 0.04)
        g.box("paint_old", x + 4.4, y0, 0, x + 5, y1, 0.04)
        n = 5
        for j in range(n):
            y = y0 + 10 + j * (y1 - y0 - 20) / (n - 1)
            if (i, j) == (2, 4):
                continue
            k.hexa("limestone", [(x - 1, y - 1, 0), (x + 1, y - 1, 0), (x + 1, y + 1, 0), (x - 1, y + 1, 0)], [(x - 1.6, y - 1.2, 14), (x + 1.6, y - 1.2, 14), (x + 1.6, y + 1.2, 14), (x - 1.6, y + 1.2, 14)])
        end = y1 - (28 if i == 2 else 0)
        for e in (-1, 1):  # A wing at each side, that goes up
            a, b = sorted((x, x + e * 13))
            za, zb = (17.4, 14) if e < 0 else (14, 17.4)
            g.hexa("limestone", [(a, y0 + 2, za), (b, y0 + 2, zb), (b, end - 2, zb), (a, end - 2, za)], [(a, y0 + 2, za + (0.8 if e < 0 else 1.6)), (b, y0 + 2, zb + (1.6 if e < 0 else 0.8)), (b, end - 2, zb + (1.6 if e < 0 else 0.8)), (a, end - 2, za + (0.8 if e < 0 else 1.6))])
            for u in range(3):
                p, q = sorted((x + e * u * 13 / 3, x + e * (u + 1) * 13 / 3))
                k.collide(p, y0 + 2, 14 + u * 1.13, q, end - 2, 15.6 + u * 1.1)
            g.box("enamel_teal", x + e * 13 - 0.15, y0 + 2, 17.2, x + e * 13 + 0.15, end - 2, 18.4)
        for j, y in enumerate((y0 + 22, y0 + 44, y0 + 66)):
            k.put("PlazaBench", x - 2, y, 0, 90)
        q = k.to(x, y0 + 1.8, 0)
        g.box("steel_dark", x - 0.2, y0 + 2, 11, x + 0.2, y0 + 2.4, 14.2)
        N.letters(q, f"{i + 1}", 0, 10.4, 3.4, "cyan", "BROADWAY", i != 1, i, y=0.2, root=0.4)
        for j, y in enumerate((y0 + 20, y0 + 50, y0 + 80)):
            if y < end - 6:
                k.put("TubeAmber" if (i + j) % 2 else "TubeDead", x + 1.0, y, 13.9, 90)
    # The wing that fell
    x = 98
    k.hexa("limestone", [(x - 13, 160, 0), (x, 160, 6), (x, 184, 3), (x - 13, 184, -0.6)], [(x - 13, 160, 1.4), (x, 160, 7.4), (x, 184, 4.4), (x - 13, 184, 0.8)], solid=False)
    k.collide(x - 13, 160, -0.5, x - 6.5, 184, 2)
    k.collide(x - 6.5, 160, -0.5, x, 184, 5)
    shell.debris(k, x - 14, 156, x + 12, 190, 24, 6, "limestone_old", (0.8, 2.6), -0.5)
    for n, x, y, yaw in (("Bus0", 44, 112, 2), ("Bus1", 80, 122, 178), ("Bus1", 12, 150, 0), ("Bus0", 44, 164, -3)):
        k.put(n, x, y, -0.5, yaw)
    k.put("WreckBus", 113.6, 122, -0.4, 88)
    shell.loot(k, "WoodenCrate", 26, 140, 0, 30)
    shell.loot(k, "BunkChest", 62, 172, 0, 90)
    shell.loot(k, "ToolCart", 98, 96, 0, 90)
    for x, y in ((20, 76), (104, 76)):
        k.put("Bin", x, y)
    k.put("Trashbags", 15, 77)
    k.put("Suitcase1", 60, 100, 0, 30)
    # The booth of the guard at the way out
    b = k.to(62, 194, -0.5)
    b.box("stucco_yellow", -4, -3, 0, 4, 3, 1)
    for u in (-3.8, 3.8):
        for v in (-2.8, 2.8):
            b.box("chrome_old", u - 0.2, v - 0.2, 1, u + 0.2, v + 0.2, 10)
    b.box("stucco_yellow", -4, -3, 1, 4, -2.6, 4)
    b.box("stucco_yellow", -4, -3, 1, -3.6, 3, 4)
    b.box("stucco_yellow", 3.6, -3, 1, 4, 3, 4)
    b.box("enamel_teal", -5, -4, 10, 5, 4, 10.8)
    shell.loot(b, "Locker", 2, -1, 1, 0)
    for e in (-1, 1):
        k.box("steel_grey", 62 + e * 7 - 0.5, 194, -0.5, 62 + e * 7 + 0.5, 195, 3)
    g.beam("board_white", (69, 194.5, 2.6), (90, 194.5, 2.6), 0.4)
    g.beam("board_red", (54.6, 194.5, 2.6), (46, 194.5, 13), 0.4)


def build(k):
    x, y, w, d = P.LOTS["station"]
    k = k.of("Encore Station").to(x, y + d, P.KERB, -90)
    t = k.to(*AT)
    s = hall(t)
    front(t)
    platforms(k.of("Encore Station andenes"))
    k.put("Planter", 20, 10.2)
    k.put("PhoneBox", 40, 10.8)
    k.put("NewsBoxes", 84, 12.6)
    return s
