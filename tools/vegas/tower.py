"""The floors of rooms of the straight hotels: a corridor from end to end, a stairwell at each end and the lifts in the middle.

Some floors are shut: nobody can come in from the stairs. And the stairs fell in some places, so to get to the top one has to go from one stairwell to
the other along the floors that are open. The top can always be reached.
"""

import numpy as np

import fit
import shapes
import shell

W, D = 150, 52  # Of the whole tower.
SOUTH, NORTH = 21, 29  # The two sides of the corridor.
WIDE = 25  # Of a room.


def names(n):
    return f"Planta {n}"


def tower(k, zone, count, skin, shut=(), cut_west=(), cut_east=(), ends=None, colors=("paper_cream",), carpet="carpet_wine", wall="paper_gold", window=(9, 7.4, 2.4), frame="steel_white", seed=1, coping="coping", roof="roof_tar", first="Planta", stair="paper_white", deep=1.0):
    """ends: floor -> x where it ends, for those that lost a side. Returns the shell, and the rooms by floor."""
    z = [i * shell.STOREY for i in range(count + 1)]
    s = shell.Shell(k, W, D, z, skin, deep, seed)
    ends = ends or {}
    guests = []
    s.gaps[1] = [(x + 0.5, NORTH + 6, x + 11.5, NORTH + 22.5) for x in (0, W - 12)]  # The stairs come from the floor of below.
    for n, x in ends.items():
        s.outline[n] = (0, 0, x, D)
        s.opened.add((n, 1))
    broken = min(ends) if ends else count + 1
    s.stairwell(0, NORTH, 1, count, stair, "Escalera oeste", True, cut=cut_west, skin="wall_old")
    s.stairwell(W - 12, NORTH, 1, broken - 1, stair, "Escalera este", not ends, cut=cut_east, skin="wall_old")
    for n in range(1, count + 1):
        x1 = ends.get(n, W)
        shut_ = n in shut
        whole = n < broken
        for x in (6, W - 6):
            if x < x1 and (whole or x < 20):
                s.door(n, "x", NORTH, x, 5.4, 9, "DoorGrey", 0 if shut_ else 80, shut="inside" if shut_ else "", trim="steel_red")
        state = (4,) if shut_ else (1, 0, 2, 1, 0, 3, 1)
        wide, high, sill = window
        for i in range(6):  # Rooms of the south.
            a, b = i * WIDE, (i + 1) * WIDE
            if b <= x1 + 0.1:
                s.window(n, "x", 0, (a + b) / 2, wide, high, sill, state[(i * 3 + n) % len(state)], 3, 1, frame)
                if not shut_:
                    s.door(n, "x", SOUTH, b - 12.5, 5.2, 8.9, "DoorWood", (-70, -25, -85, -40)[(i + n) % 4])
                    r = s.room(n, f"Habitación {n}{i + 1:02d}", a, 0, b, SOUTH, colors[(i + n) % len(colors)], carpet, "ceil", (0, 0))
                    guests.append((r, 180))
        for i, a in enumerate((12, 37, 88, 113)):
            b = a + WIDE
            if b <= x1 + 0.1:
                s.window(n, "x", D, (a + b) / 2, wide, high, sill, state[(i * 2 + n * 5) % len(state)], 3, 1, frame)
                if not shut_:
                    s.door(n, "x", NORTH, a + 12.5, 5.2, 8.9, "DoorWood", (80, 35, 60)[(i + n) % 3])
                    r = s.room(n, f"Habitación {n}{i + 7:02d}", a, NORTH, b, D, colors[(i + n * 2) % len(colors)], carpet, "ceil", (0, 0))
                    guests.append((r, 0))
        if not shut_:
            s.room(n, f"Pasillo {n}", 0, SOUTH, x1, NORTH, wall, carpet, "ceil", (0, 0), dado="panel_wood", sides="NESW" if whole else "NSW")
            if x1 > 88:
                s.door(n, "x", NORTH, W / 2, 12, 10, None, trim="gold_old")
                s.room(n, f"Ascensores {n}", 62, NORTH, 88, D, wall, "marble_floor", "ceil", (2, 1), "Downlight", dado="panel_wood")
        if x1 > 88:
            s.window(n, "x", D, W / 2, 12, high, sill, 4 if shut_ else 1, 3, 1, frame)
    return s, guests


def torn(s, seed=1):
    """The edge of the floors that lost a side: broken slabs, bars and what fell on the terraces."""
    k = s.k
    rng = np.random.default_rng(seed)
    for n, (_, _, x1, _) in s.outline.items():
        z = s.level(n)
        over = s.level(n + 1) if n < len(s.z) else z + 14
        g = k.ghost()
        for lev, thick in ((over, 1.2),):
            y = 0.5
            while y < D - 1:
                w = rng.uniform(2.5, 5.5)
                out = rng.uniform(0.5, 6)
                e = min(y + w, D - 0.5)
                g.hexa("core", [(x1 - 0.2, y, lev - thick), (x1 + out, y + 0.3, lev - thick), (x1 + out * rng.uniform(0.6, 1), e - 0.2, lev - thick), (x1 - 0.2, e, lev - thick)], [(x1 - 0.2, y, lev), (x1 + out * 0.9, y + 0.4, lev), (x1 + out * 0.7, e - 0.2, lev), (x1 - 0.2, e, lev)])
                for _ in range(2):
                    q = y + rng.uniform(0, w)
                    g.rod("rusty", (x1 + out * 0.4, q, lev - 0.6), (x1 + out + rng.uniform(1, 3.5), q + rng.uniform(-0.6, 0.6), lev - 0.6 - rng.uniform(0, 2)), 0.09, sides=5)
                y = e
        for y, side in ((-0.5, 0), (D + 0.5, 1), (SOUTH, 2), (NORTH, 3)):  # Stumps of walls.
            h, x = over - z - 1.2, x1
            for i in range(3):
                h2 = h * rng.uniform(0.25, 0.75)
                g.box("core", x, y - 0.5, 0 + z, x + 2.2, y + 0.5, z + h2)
                x, h = x + 2.2, h2
        full = s.outline.get(n - 1, (0, 0, W, D))[2]
        if full > x1 + 5:
            for i in range(5):
                shapes.slab_piece(k, rng, "core", rng.uniform(x1 + 5, full - 5), rng.uniform(6, D - 6), z + 0.1, rng.uniform(5, 10), rng.uniform(4, 8), 1.1)
            shell.debris(k, x1 + 3, 3, full - 3, D - 3, 34, seed + n, "core", (0.8, 3.4), z)
            shell.debris(k, x1 + 3, 3, full - 3, D - 3, 16, seed + n + 5, "ceil", (0.5, 1.8), z)


def furnish(s, guests, seed=1, spare=0.1):
    """The rooms, the corridors and the landings of the lifts."""
    for i, (r, yaw) in enumerate(guests):
        x0, y0, x1, y1 = r.box
        f = s.k.to(x0 if yaw == 0 else x1, y0 if yaw == 0 else y1, s.level(r.n) + 0.06, yaw)
        rng = np.random.default_rng(seed * 100 + i)
        if rng.random() < spare:
            refuge(s, r, f, seed + i)
        else:
            fit.guest(s, f, WIDE, y1 - y0, seed * 1000 + i)
    for r in s.rooms:
        if r.name.startswith("Pasillo"):
            x1 = r.box[2]
            fit.corridor_lamps(s, r.n, 0, 14, x1 - 3, 25, NORTH, SOUTH, 0.4, seed)
            rng = np.random.default_rng(seed + r.n)
            c = s.inside(r)
            for _ in range(int(x1 / 38)):
                shell.debris(c, *(lambda q: (q, 1.5, q + 12, 6.5))(rng.uniform(4, x1 - 18)), 6, int(rng.integers(999)), "ceil", (0.4, 1.4))
            if rng.random() < 0.6:
                c.put("LuggageCart", 25 * rng.integers(1, max(2, int(x1 / 25))) + rng.uniform(-3, 3), 2.4, 0, 90 + rng.uniform(-10, 10))
            for q in rng.uniform(18, x1 - 8, 2):
                c.put(("Suitcase0", "Suitcase1", "Trashbags", "SuitcaseOpen")[rng.integers(4)], q, 5.8, 0, rng.uniform(0, 360))
        elif r.name.startswith("Ascensores"):
            for j, y in enumerate((6, 15.5)):
                fit.put(s, r, "W", y, "LiftDoorOpen" if (r.n + j) % 4 == 0 else "LiftDoor")
                fit.put(s, r, "E", y, "LiftDoorOpen" if (r.n + j) % 5 == 1 else "LiftDoor")
            c = s.inside(r)
            c.put("PotPalm", 2.6, 21)
            c.put("PotPalm", 23.2, 21)
            c.put("CoffeeTable", 13, 17.4)
            if r.n % 2:
                fit.loot(s, r, "N", 5.6, "VendingMachine")
            else:
                fit.put(s, r, "N", 5.6, "IceBox")
            fit.put(s, r, "N", 13, "Couch")
            c.ghost().text("gold_old", str(r.n), 13, 22.42, 10.6, 1.8, font="BROADWAY")


def refuge(s, r, f, seed):
    """A room where someone held out: mattresses, boxes and what they had."""
    rng = np.random.default_rng(seed)
    for i, (x, y) in enumerate(((4.5, 9), (12, 16.5))):
        q = f.to(x, y, 0, rng.uniform(-15, 15)).ghost()
        q.box("cloth_sand", -1.7, -3.4, 0, 1.7, 3.4, 0.7, 0.15)
        q.box("tarp_green", -1.75, -3.45, 0.3, 1.75, 0.6, 0.85, 0.1)
    f.put("Barrel", 18, 9, 0)
    shell.loot(f, ("WoodenCrate", "MilitaryCrate")[seed % 2], 21, 14, 0, rng.uniform(0, 40))
    shell.loot(f, "AmmoBox", 17, 13.4, 0, rng.uniform(0, 90))
    f.put("Backpack1", 7.6, 7, 0, 40)
    f.put("BoxOpen", 21, 5, 0, 12)
    f.put("Chest", 3.2, 1.0, 0, 180)
    shell.debris(f, 2, 2, 23, 18, 12, seed, "ceil", (0.4, 1.4))
