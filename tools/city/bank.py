"""The Golden Meridian Bank: its hall of marble with the tellers, offices over it, and below the vault behind its round door."""

import math

import numpy as np

import base  # noqa: F401
import bite
import facade as F
import hangars
import house
import kit
import parts
import rooms
import shapes
from police import bars, leaf

W, D = 90, 76
STOREYS = (17, 26, 14, 14)
HOLES = [(130 - W - 0.9, -43 - D - 0.9, 130 + 0.9, -43 + 0.9)]


def hall(p):
    k = p.k
    rng = p.rng
    for x in (12, 28, 62, 78):  # Columns of marble
        for y in (12, 27):
            k.box("marble_black", x - 1.9, y - 1.9, 0, x + 1.9, y + 1.9, 1.2)
            k.ghost().lathe("marble_green", x, y, [(1.7, 1.2), (1.5, 1.8), (1.4, 12), (1.3, 21.4), (1.8, 22.4), (2.0, 23.2)], 16)
            k.ghost().box("deco_gold", x - 2.1, y - 2.1, 23.2, x + 2.1, y + 2.1, 24.3)
            k.collide(x - 1.3, y - 1.3, 0, x + 1.3, y + 1.3, 24)
            p.taken.append((x - 1.9, y - 1.9, x + 1.9, y + 1.9))
    for i in range(9):  # The tellers, with a gate at one end
        x = 8.5 + i * 7.3
        k.put("TellerDesk", x, 37, 0.06, 0)
        k.ghost().text("brass", str(i + 1), x, 36.55, 8.1, 0.9)
    k.box("marble_green", 0.5, 35.8, 0, 4.9, 38, 3.6)
    k.box("marble_green", 70.6, 35.8, 0, 78, 38, 3.6)
    leaf(k.store)
    bars(k, (78, 37), (89.5, 37), 9, door=(4, 8.6), mat="brass")
    k.put("DoorBars", 82, 37, 0, 70, tag="door")
    p.taken.append((0.5, 35.6, 82, 38.2))
    p.keep.append((81.6, 32, 87, 43))
    for x in (20, 45, 70):
        k.put("Stanchions", x, 32.4, 0.06, 3 * (x % 3) - 3)
        p.taken.append((x - 5, 31.8, x + 5, 33))
    for x, y, a in ((8, 20, 90), (8, 29, 95), (82, 20, -90)):
        p.put("ChiefDesk", x, y, a)
    p.wall("Atm", "S", n=4, corner=True)
    for x in (37, 53):
        p.put("Couch", x, 14, 90 if x < 45 else -90)
    p.put("Rug0", 45, 14, 90, solid=False)
    g = k.ghost()  # A ring of brass and marble on the floor, and the lamp that fell on it
    shapes.ring(g, "marble_black", 45, 22, 6.6, 7.4, 0.06, 0.09, 40)
    shapes.ring(g, "marble_green", 45, 22, 3.0, 6.6, 0.06, 0.08, 40)
    c = k.to(47, 23, 0.4, 30)
    for r, z in ((4, 0.9), (2.6, 2.2), (1.3, 3.3)):
        pts = [(math.cos(a) * r, math.sin(a) * r, z + math.cos(a) * r * 0.22) for a in np.linspace(0, 2 * math.pi, 17)]
        for a, b in zip(pts, pts[1:]):
            c.ghost().beam("brass", a, b, 0.2)
        for a in pts[::2]:
            c.ghost().rod("goods_white", a, (a[0], a[1], a[2] + 0.7), 0.13, sides=6)
            c.ghost().beam("brass", a, (0.6, 0, 3.6), 0.07)
    c.ghost().rod("brass", (0, 0, 0.4), (1, 0, 4.4), 0.25, sides=8)
    c.collide(-3.6, -3.6, 0, 3.6, 3.6, 2.6)
    for i in range(40):  # Notes that flew away
        x, y, a = rng.uniform(20, 72), rng.uniform(4, 34), rng.uniform(0, 180)
        k.to(x, y, 0.1 + i * 0.0005, a).ghost().mesh("cash", [(-0.35, -0.16, 0), (0.35, -0.16, 0), (0.35, 0.16, 0), (-0.35, 0.16, 0)], [(0, 1, 2, 3)])
    q = k.to(45, 48.5, 13).ghost()  # The clock over the tellers
    q.rod("brass", (0, 0, 0), (0, -0.4, 0), 2.9, sides=28)
    q.rod("goods_white", (0, -0.4, 0), (0, -0.48, 0), 2.5, sides=28)
    q.beam("sign_black", (0, -0.52, 0), (0.9, -0.52, 1.2), 0.2)
    q.beam("sign_black", (0, -0.52, 0), (-1.7, -0.52, 1.1), 0.14)
    k.ghost().text("brass", "GOLDEN MERIDIAN BANK", 45, 48.48, 17.4, 2.2)
    p.mess(26, 1)
    p.loot("money", 3)


def round_door(k, r=5.5, w=13.6, high=12.6, thick=3.0):
    """A wall of steel with a round hole, centred in x; the leaf stands open."""
    c = high / 2 - 0.3
    n = 40
    g = k.ghost()
    edge = lambda a: min(w / 2 / max(1e-6, abs(math.cos(a))), (high - c if math.sin(a) > 0 else c) / max(1e-6, abs(math.sin(a))))
    angles = sorted({2 * math.pi * i / n for i in range(n)} | {math.atan2(z, x) % (2 * math.pi) for x in (-w / 2, w / 2) for z in (-c, high - c)})
    for a, b in zip(angles, [*angles[1:], angles[0] + 2 * math.pi]):
        q = [(math.cos(a) * r, c + math.sin(a) * r), (math.cos(a) * edge(a), c + math.sin(a) * edge(a)), (math.cos(b) * edge(b), c + math.sin(b) * edge(b)), (math.cos(b) * r, c + math.sin(b) * r)]
        g.prism("steel_vault", q, "y", -thick / 2, thick / 2)
        for y in (-thick / 2, thick / 2):
            o = [(math.cos(t) * s, c + math.sin(t) * s) for t, s in ((a, r), (a, r + 0.7), (b, r + 0.7), (b, r))]
            g.prism("brass", o, "y", y - 0.12, y + 0.12)
    for s in (-1, 1):
        k.collide(s * 4.6, -thick / 2, 0, s * w / 2, thick / 2, high)
    k.collide(-w / 2, -thick / 2, 10.4, w / 2, thick / 2, high)
    k.collide(-4.6, -thick / 2, 0, 4.6, thick / 2, 1.0)
    for y in (-1, 1):  # A step at each side
        k.box("steel_dark", -3.4, y * thick / 2, 0, 3.4, y * (thick / 2 + 1.6), 0.55)
    k.put("VaultLeafRound", -w / 2 + 0.8, -thick / 2 - 1.0, c - 5.6, -112, tag="door")
    k.mark("VaultDoor", -w / 2 + 0.8, -thick / 2 - 1.0, 0, 0, width=11, height=11)


def vault(p):
    """All lined with steel: boxes on its walls, and gold behind a last grating."""
    k = p.k
    x0, x1, y0, y1 = p.x0, p.x1, p.y0, p.y1
    n = int((y1 - y0 - 1) / 10.1)
    for i in range(int((x1 - x0 - 2) / 10.1)):
        k.put("DepositBoxes", x0 + 6 + i * 10.1, y1, 0.06, 0)
        k.put("DepositBoxes", x0 + 6 + i * 10.1, y0, 0.06, 180)
    p.taken += [(x0, y1 - 1.6, x1, y1), (x0, y0, x1, y0 + 1.6)]
    x = x0 + 14
    leaf(k.store)
    bars(k, (x, y0 + 1.4), (x, y1 - 1.4), 12.4, door=(p.d / 2 - 3.7, p.d / 2 + 0.9))
    k.put("DoorBars", x, y0 + 1.4 + p.d / 2 - 3.7, 0, 90 + 75, tag="door")
    k.mark("Door", x, y0 + 1.4 + p.d / 2 - 3.7, 0, 90, width=4.4, height=8.9)
    p.taken.append((x - 0.2, y0, x + 0.2, p.cy - 2.4))
    p.taken.append((x - 0.2, p.cy + 2.4, x + 0.2, y1))
    p.keep.append((x - 4, p.cy - 2.4, x + 4, p.cy + 2.4))
    for a, b, q in ((x0 + 3, y0 + 5, 0), (x0 + 3, y1 - 5, 90), (x0 + 8.5, y1 - 4, 0), (x0 + 9, y0 + 4.4, 5)):
        p.put("GoldTrolley", a, b, q, walk=False)
    p.put("CashPallet", x0 + 3, p.cy, 90, walk=False)
    for a, b, q in ((x + 5, y0 + 4.4, 0), (x + 9.6, y0 + 4.2, 8), (x + 6, y1 - 4.2, -4), (x1 - 4, y1 - 4.4, 0)):
        p.put("CashPallet", a, b, q, walk=False)
    p.put("FieldTable", x + 12, p.cy + 4, 90)
    for i in range(30):
        u, v, a = p.rng.uniform(x, x1 - 1), p.rng.uniform(y0 + 2, y1 - 2), p.rng.uniform(0, 180)
        k.to(u, v, 0.09 + i * 0.0006, a).ghost().mesh("cash", [(-0.35, -0.16, 0), (0.35, -0.16, 0), (0.35, 0.16, 0), (-0.35, 0.16, 0)], [(0, 1, 2, 3)])
    p.loot("money", 4)
    p.loot("gold", 4)
    k.mark("Loot", x0 + 6, p.cy + 5, 0.1, 0, kind="gold")


def before(p):
    """Where the guard sat, before the door."""
    p.put("SteelCounter", p.x1 - 5, p.cy, -90)
    hangars.loot(p.k, "Chair", p.x1 - 3, p.cy - 6, 0.06, -60)
    p.wall("Extinguisher", "NS", z=3.2, flat=True)
    p.wall("DepositBoxes", "S") if False else None
    p.k.put("RedLamp", p.x0 + 0.05, p.cy + 9, 11.5, 90)
    p.k.put("ToolCart", p.x0 + 12, p.y0 + 4, 0.06, 15) if False else hangars.loot(p.k, "ToolCart", p.x0 + 12, p.y0 + 3, 0.06, 15)
    p.taken.append((p.x0 + 9, p.y0, p.x0 + 15, p.y0 + 5))
    p.mess(8, 0.8)
    p.loot("money")


def security(p):
    p.wall("Workstation", "NW")
    p.wall("Locker", "NSEW", n=2, corner=True)
    p.wall("WeaponCabinet", "NSEW")
    p.mess(5, 0.2)
    p.loot("weapons")


def counting(p):
    p.centre("LaundryTable")
    p.wall("EvidenceShelf", "NSEW", n=2)
    p.wall("CashPallet", "NSEW", n=2, corner=True)
    p.mess(10, 0.3)
    p.loot("money", 2)


rooms.RECIPES.update(bank_hall=hall, vault=vault, vault_hall=before, security=security, counting=counting)


def build(k):
    h = house.House(k, "Banco", 130, -43, 180, W, D, STOREYS, "stone", "stone_old", seed=44, floor0=0.7 - STOREYS[0])
    h.trim, h.lit, h.inner = "boards_dark", 0.4, "paper_white"
    h.skins[0] = "wall_old"
    h.stair(60, 49, 75, D, 0, 4, "marble_floor", "stone_old")
    # The basement
    h.room(0, "vault", 0, 14, 46, 49, wall="steel_vault", floor="steel_vault", ceiling="steel_vault", lamps=(3, 2), lit=0.8, clear=13)
    h.doors.append((0, "y", 46, 31, 13.6, 12.6, "none", 0, False))
    h.room(0, "vault_hall", 49, 14, W, 49, wall="marble_green", floor="marble_floor", lamps=(2, 2), lit=0.6, clear=14)
    h.doors.append((0, "y", 49, 31, 13.6, 12.6, "none", 0, False))
    h.door(0, "x", 49, 67, leaf="DoorGrey")
    h.room(0, "server", 49, 0, W, 14, floor="lino_dark")
    h.door(0, "x", 14, 80, leaf="DoorGrey")
    h.room(0, "storage", 0, 0, 49, 14, floor="smooth", wall="wall_old")
    h.door(0, "y", 49, 7, leaf="DoorGrey")
    h.room(0, "counting", 28, 49, 60, D, floor="lino")
    h.door(0, "x", 49, 54, leaf="DoorGrey")
    h.room(0, "storage", 0, 49, 28, D, floor="smooth", wall="wall_old")
    h.door(0, "y", 28, 62, leaf="DoorGrey")
    h.room(0, "toilets", 75, 49, W, D, floor="tile_floor", wall="tile_old")
    h.door(0, "x", 49, 82, leaf="DoorGrey")
    # The hall
    h.room(1, "bank_hall", 0, 0, W, 49, wall="stone_old", floor="marble_floor", ceiling="stucco_white", lamps=(5, 2), lit=0.3, clear=24.5, base="marble_black", base_high=3)
    h.door(1, "x", 0, 45, 11, 9.6, "Door", both=True)
    h.room(1, "office", 0, 49, 26, D, floor="carpet_wine", wall="boards_dark", clear=12)
    h.door(1, "x", 49, 14)
    h.room(1, "security", 26, 49, 44, D, floor="lino", clear=12)
    h.door(1, "x", 49, 35, leaf="DoorGrey")
    h.room(1, "corridor", 44, 49, 60, D, floor="lino", clear=12)
    h.door(1, "x", 49, 52, leaf="DoorGrey")
    h.door(1, "x", 49, 67, leaf="DoorGrey")
    h.door(1, "x", D, 52, leaf="DoorGrey")
    h.room(1, "breakroom", 75, 49, W, D, floor="vinyl", clear=12)
    h.door(1, "x", 49, 82)
    # Two floors of offices
    for n in (2, 3):
        h.room(n, "corridor", 0, 39, W, 49, floor="carpet_wine", wall="paper_green")
        h.door(n, "x", 49, 67, leaf="DoorGrey")
        cut = (0, 30, 62, W) if n == 2 else (0, 24, 46, 68, W)
        kinds = ("office", "meeting", "open_office") if n == 2 else ("office", "office", "books", "office")
        for a, b, kind in zip(cut, cut[1:], kinds):
            h.room(n, kind, a, 0, b, 39, floor="carpet_sand", wall="paper_wall")
            h.door(n, "x", 39, (a + b) / 2 + 3)
        h.room(n, "open_office" if n == 2 else "refuge", 0, 49, 40, D, floor="carpet_sand", wall="paper_wall")
        h.door(n, "x", 49, 20)
        h.room(n, "storage", 40, 49, 60, D, floor="lino")
        h.door(n, "x", 49, 50)
        h.room(n, "toilets", 75, 49, W, D, floor="tile_floor", wall="tile_old")
        h.door(n, "x", 49, 82)
    for x in (13, 29, 61, 77):
        h.window(1, "S", x, 8, 14, 5, kind="tall")
    for s in "EW":
        for y in (12, 27):
            h.window(1, s, y, 8, 14, 5, kind="tall")
    for s in "SEW":
        h.row((2, 3), s, 9, 12, w=5.6, h=7.4, sill=3)
    h.row((2, 3), "N", 9, 12, w=5.6, h=7.4, sill=3, skip=(5,))
    h.build(rooms.furnish)

    b = h.floor(0)  # The wall between the vault and its hall
    b.box("steel_vault", 46.4, 14, 0, 48.6, 24.2, 15.6)
    b.box("steel_vault", 46.4, 37.8, 0, 48.6, 49, 15.6)
    b.box("steel_vault", 46.4, 24.2, 12.6, 48.6, 37.8, 15.6)
    round_door(b.to(47.5, 31, 0, 90))

    F.plinth(h, "granite_rose", 4, 0.4, "SEW", 1)
    F.cornice(h, "stone", 2.2, 2.2)
    F.bands(h, "stone", (2,), 0.9, 1.8, z=-1.2)
    F.lintels(h, "S", (2, 3), "stone")
    f = h.front("S", 1)
    f.box("granite_rose", 22, -11, -0.7, 68, -1, 0)  # The portico
    for i in range(1, 2):
        f.box("granite_rose", 20.5, -12.5, -0.7, 69.5, -11, -0.35)
    F.columns(h, "S", (25, 36, 54, 65), 0, 21, 1.7, "stucco_white", -8.3, 1)
    f.box("stone", 21, -11, 21, 69, -1, 24)
    f.ghost().text("mullion_dark", "GOLDEN MERIDIAN BANK", 45, -11, 21.7, 2.0)
    f.prism("stone", [(20, 24), (70, 24), (70, 25), (45, 33), (20, 25)], "y", -11.8, -1)
    f.ghost().prism("stone_old", [(26, 25.2), (64, 25.2), (45, 31.2)], "y", -11.95, -11.8)
    s = f.to(45, -12.0, 27.6).ghost()  # A sun of brass on it
    s.rod("deco_gold", (0, 0, 0), (0, -0.3, 0), 1.3, sides=20)
    for i in range(9):
        a = math.pi * i / 8
        s.beam("deco_gold", (math.cos(a) * 1.5, -0.15, math.sin(a) * 1.5), (math.cos(a) * 2.6, -0.15, math.sin(a) * 2.6), 0.3)
    F.dirt(h, "S", 7, 7)
    F.dirt(h, "W", 8, 5)
    F.roof(h, 12, 3)
    bite.bite(h.k, ["Banco P3", "Banco P4"], bite.corner(17, 0, 10, h.z[2] + 5, 30, 26, 9), 6)
    bite.bite(h.k, ["Banco P1"], bite.crater(18, 33, 0, h.z[0] + 4.2, 5.2), 7)  # Somebody came in from the metro
    return h
