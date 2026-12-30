"""How the rooms are furnished. Everything asks for a Shell and one of its rooms, so that it can be used in any building."""

import math

import numpy as np

import kit
import neon as N
import shell

DEEP = {"Locker": 1.45, "FilingCabinet": 1.45, "VendingMachine": 1.65, "WeaponCabinet": 1.45, "ToolCart": 1.25, "WoodenCrate": 1.65, "MilitaryCrate": 1.75, "AmmoBox": 0.7, "WallMedkit": 0.7, "BunkChest": 1.1, "Chair": 1.3, "Sofa": 1.8, "OfficeDesk": 1.8, "Plant": 2.2, "Shrub": 3.0}


def put(s, r, wall, along, *names, off=0.0, z=0.0, yaw=0):
    """Things against a wall of a room; more than one name: one over the other (name, z)."""
    f = s.side(r, wall, along, off)
    for n in names:
        n, h = n if isinstance(n, tuple) else (n, 0)
        f.put(n, 0, -DEEP.get(n, 0), z + h, yaw)
    return f


def loot(s, r, wall, along, name, off=0.05, z=0.0):
    f = s.side(r, wall, along, off)
    shell.loot(f, name, 0, -DEEP[name], 4.2 if name == "WallMedkit" and not z else z)


def free(s, r, x, y, name, yaw=0, z=0.0):
    """Something in the middle of a room, from its south west corner."""
    s.inside(r).put(name, x, y, z, yaw)


def loot_free(s, r, x, y, name, yaw=0, z=0.0):
    shell.loot(s.inside(r), name, x, y, z, yaw)


def rubble(s, r, seed, n=14, mat="rubble_sand", size=(0.4, 1.6), box=None):
    x0, y0, x1, y1 = box or (1.5, 1.5, r.box[2] - r.box[0] - 1.5, r.box[3] - r.box[1] - 1.5)
    shell.debris(s.inside(r), x0, y0, x1, y1, n, seed, mat, size)


def fallen(s, r, x, y, seed=0, mat="ceil", w=4, d=3):
    """A plate of the ceiling on the floor, and the hole that it left."""
    rng = np.random.default_rng(seed)
    f = s.inside(r).ghost()
    f.to(x, y, 0.05, rng.uniform(0, 90)).box(mat, -w / 2, -d / 2, 0, w / 2, d / 2, 0.25)
    f.to(x + 1, y + 1.5, 0.05, rng.uniform(0, 90)).box(mat, -w / 3, -d / 3, 0, w / 3, d / 3, 0.2)


def guest(s, f, w, d, seed, style=0, view=True):
    """A room of a hotel. f: frame of its corner at the side of the corridor, on its floor; x along the corridor, y out to the window."""
    rng = np.random.default_rng(seed)
    g = f.ghost()
    b, c = 9.0, 8.4  # The bathroom, at the left of who comes in.
    h = s_clear(s)
    # Its walls: one to the room, one to the window; the door is in the first.
    f.wall("paper_white", (b, 0.5), (b, c), 0, h, 0.5, [(3.0, 7.0, 0, 8)])
    f.wall("paper_white", (0.5, c), (b + 0.25, c), 0, h, 0.5)
    g.box("tile_white", 0.5, 0.5, 0.01, b - 0.25, c - 0.25, 0.05)
    g.box("tile_teal", b - 0.3, 0.5, 0.05, b - 0.24, 3.5, 4.5)
    for a, e, u, v in ((3.5, 3.75, 0, 8), (7.25, 7.5, 0, 8), (3.5, 7.5, 8, 8.3)):
        g.box("wood_dark", b - 0.35, a, u, b + 0.35, e, v)
    if rng.random() < 0.6:
        f.put("DoorWood", b, 3.75, 0, 90 + rng.uniform(70, 90), 0.7, tag="door")
    f.put("Bathtub", 4.2, c - 0.3, 0, 0, 1)
    f.put("Washstand", 0.6, 3.0, 0, 90, 0.95)
    f.put("Lavatory", 6.4, 0.6, 0, 180)
    if rng.random() < 0.3:
        shell.loot(f, "WallMedkit", 2.9, 1.25, 4.6, 180)
    if rng.random() < 0.6:
        f.put("DownlightOff" if rng.random() < 0.5 else "Downlight", 4.5, 4.4, h - 0.05)
    # Bed against the wall of the left or of the right, after the bathroom
    side = 1 if rng.random() < 0.5 else -1
    y = c + (d - c) / 2 + 0.4
    x = w - 0.6 if side > 0 else 0.6
    yaw = -90 if side > 0 else 90
    v = rng.integers(3)
    f.put(f"HotelBed{v}", x, y, 0, yaw)
    ends = [q for q in (-4.7, 4.7) if c + 1.6 < y + q < d - 1.6]
    for q in ends:
        f.put("BedsideTable", x, y + q, 0, yaw)
        f.put("TableLamp" if rng.random() < 0.3 else "TableLampOff", x - side * 0.9, y + q, 2.2)
    f.put(f"Painting{rng.integers(3)}", x + side * 0.02, y, 7.2, yaw)
    ox, oyaw = (0.6, 90) if side > 0 else (w - 0.6, -90)
    f.put(("Television", "Chest")[int(rng.random() < 0.3)], ox, c + 3.1, 0, oyaw)
    if rng.random() < 0.5:
        f.put("ArmSeat", ox + side * 1.1, d - 2.4, 0, oyaw - side * 12)
    if w > b + 12:
        f.put("Wardrobe", w - 0.6, 3.4, 0, -90)
    if view:
        f.put("Drapes", w / 2, d - 0.55, 0.3)
    dice = rng.random()
    mx = w / 2 + side * -3
    if dice < 0.3:
        f.put(("SuitcaseOpen", "Suitcase0", "Backpack0")[rng.integers(3)], mx, y - 2.5, 0, rng.uniform(0, 360))
    elif dice < 0.55:
        shell.loot(f, ("BunkChest", "AmmoBox", "WoodenCrate", "MilitaryCrate")[rng.integers(4)], w / 2 + 1, c + 2.2 if w > 20 else y, 0, rng.uniform(-20, 20))
    if rng.random() < 0.4:
        shell.debris(f, b + 1.5, 1.5, w - 2, d - 2, 8, seed, "ceil", (0.4, 1.5))


def s_clear(s):
    return shell.STOREY - shell.SLAB - 0.2


def booths(s, r, wall, start, end, step=6.4, skip=()):
    n = int((end - start) / step)
    for i in range(n):
        if i not in skip:
            put(s, r, wall, start + (end - start) * (i + 0.5) / n, "Booth")


def machines(s, r, wall, start, end, seed=0, alive=0.35, names=None, gap=0.45):
    """A row of machines of the arcade, back to a wall."""
    rng = np.random.default_rng(seed)
    wide = {"Arcade": 3.2, "Racer": 4.2, "Pinball": 3.2, "RollBall": 3.6, "Dance": 7.0, "Hoops": 4.2, "PhotoBooth": 6.5, "PlushShelf": 10.2}
    x, i = start, int(rng.integers(6))
    names = names or ("Arcade",)
    j = 0
    while True:
        n = names[j % len(names)]
        w = wide[n]
        if x + w > end:
            break
        name = (f"Arcade{i % 6}" if n == "Arcade" else n) + ("On" if rng.random() < alive and n not in ("PhotoBooth", "PlushShelf") else "")
        if rng.random() > 0.07:
            put(s, r, wall, x + w / 2, name, off=rng.uniform(0, 0.3))
        x += w + gap
        i += 1
        j += 1


def island(s, r, x, y, n, seed=0, alive=0.35, along="x"):
    """Two rows of machines back to back in the middle of a room."""
    rng = np.random.default_rng(seed + 70)
    f = s.inside(r).to(x, y, 0, 0 if along == "x" else 90)
    f.ghost().box("p_black", -n * 1.8, -0.12, 0, n * 1.8, 0.12, 7.6)
    f.collide(-n * 1.8, -0.15, 0, n * 1.8, 0.15, 7.6)
    i = int(rng.integers(6))
    for side in (0, 180):
        for q in range(n):
            if rng.random() < 0.08:
                continue
            f.to((q - (n - 1) / 2) * 3.6, 0, 0, side).put(f"Arcade{i % 6}" + ("On" if rng.random() < alive else ""), 0, -0.2)
            i += 1


def topple(f, x, y, z, yaw, lean, name):
    """Something that fell on its back or on its side: lean in degrees, backwards."""
    a = math.radians(lean)
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    f.to(x, y, z, yaw).tilt(m).put(name, 0, 0)


def restroom(s, r, wall, start, n=3, sinks=None, at=None):
    """Closets along a wall, and basins in front of them."""
    for i in range(n):
        put(s, r, wall, start + 2.2 + i * 4.3, "ToiletStallOpen" if i % 2 else "ToiletStall")
    other = {"N": "S", "S": "N", "E": "W", "W": "E"}[wall]
    put(s, r, sinks or other, start + 5.4 if at is None else at, "Sinks")


def office(s, r, wall="N", seed=0):
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = r.box
    long = x1 - x0 if wall in "NS" else y1 - y0
    f = s.side(r, wall, long * 0.45)
    f.put("OfficeDesk", 0, -5.2, 0, 0)
    f.put("Chair", 0.4, -2.6, 0, rng.uniform(-30, 30))
    put(s, r, wall, long - 3.8, "Bookcase")
    loot(s, r, wall, 2.0, "FilingCabinet")


def corridor_lamps(s, n, y, x0, x1, step=12, north=None, south=None, alive=0.4, seed=0, name="Sconce"):
    """Lamps at both sides of a corridor along x."""
    rng = np.random.default_rng(seed + n)
    k = s.k.to(0, 0, s.level(n))
    m = max(1, int((x1 - x0) / step))
    for i in range(m):
        x = x0 + (x1 - x0) * (i + 0.5) / m
        for line, yaw in ((north, 0), (south, 180)):
            if line is not None:
                k.put(name + ("" if rng.random() < alive else "Off"), x, line - 0.56 if yaw == 0 else line + 0.56, 6.6, yaw)


def sprite_wall(s, r, wall, along, name, size=5, z=8, lit=True):
    N.sprite(s.side(r, wall, along), name, 0, z, size, -0.15, lit)
