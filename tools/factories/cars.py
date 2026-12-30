"""Halden Motors: the plant where cars were put together, its offices with the hall where they were sold, and the park of those that nobody came for.
Its plot is 238 by 166; Foundry Road is at its south and Mill Street at its east."""

import math

import numpy as np

import base  # noqa: F401
import kit
import machines
import parts
import shapes
import shells as S
import works as W

F = S.F


def props(store):
    if "BodyShell" in store.props:
        return
    paint = {"glass_dark", "plastic_dark", "steel_dark", "plastic_white", "plastic_red", "rubber", "alloy", "steel_grey", "steel_light", "paint_white", "road_dust", "leather", "blue_cloth"}
    for name, source, mat in (("BodyShell", "Car0", "car_primer"), ("BodyWagon", "Wagon0", "car_primer"), ("BodyRed", "Car1", "lorry_red"), ("BodyBlue", "Car1", "lorry_blue"), ("BodyWhite", "Wagon0", "car_white")):
        old = store.props[source]
        solids = {}
        for m, group in old["solids"].items():
            if m not in paint and not m.startswith(("glow", "glass")):
                solids.setdefault(mat, []).extend(group)
        store.props[name] = {**old, "solids": solids, "lights": [], "colliders": list(old["colliders"])}
    p = kit.prop(store, "Skid")  # Where a body goes along the line, 1.6 high
    g = p.ghost()
    for s in (-1, 1):
        g.box("machine_yellow", s * 2.2 - 0.3, -7.5, 1.0, s * 2.2 + 0.3, 7.5, 1.6)
        for y in (-6, 6):
            g.box("machine_grey", s * 2.2 - 0.25, y - 0.25, 0, s * 2.2 + 0.25, y + 0.25, 1.0)
    for y in (-5, 0, 5):
        g.box("machine_yellow", -2.2, y - 0.25, 1.1, 2.2, y + 0.25, 1.5)
    p.collide(-2.5, -7.5, 0, 2.5, 7.5, 1.6)
    p = kit.prop(store, "Panels")  # Doors and bonnets on their rack: 9 x 5
    g = p.ghost()
    for x in (-4.4, 4.4):
        for y in (-2.2, 2.2):
            g.box("machine_blue", x - 0.15, y - 0.15, 0, x + 0.15, y + 0.15, 5.4)
        g.box("machine_blue", x - 0.15, -2.2, 5.2, x + 0.15, 2.2, 5.4)
        g.box("machine_blue", x - 0.15, -2.2, 0.3, x + 0.15, 2.2, 0.6)
    for y in (-2.2, 2.2):
        g.box("machine_blue", -4.4, y - 0.15, 0.3, 4.4, y + 0.15, 0.6)
    for i in range(11):
        if i in (3, 7):
            continue
        x = -3.9 + i * 0.78
        g.hexa("car_primer", [(x, -2.1, 0.43), (x + 0.14, -2.1, 0.43), (x + 0.14, 2.1, 0.43), (x, 2.1, 0.43)], [(x + 0.5, -1.6, 4.6), (x + 0.64, -1.6, 4.6), (x + 0.64, 1.4, 4.6), (x + 0.5, 1.4, 4.6)])
    p.collide(-4.5, -2.3, 0, 4.5, 2.3, 5.4)
    p = kit.prop(store, "WheelStack")
    g = p.ghost()
    for i, (x, y) in enumerate(((-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5))):
        for j in range(4 - (i == 2)):
            z = 0.2 + j * 1.02
            g.lathe("rubber", x, y, [(0.75, z), (1.25, z), (1.38, z + 0.25), (1.38, z + 0.72), (1.25, z + 0.98), (0.75, z + 0.98)], 14)
            g.rod("alloy", (x, y, z + 0.2), (x, y, z + 0.75), 0.76, sides=12)
    g.box("wood_old", -2.8, -2.8, 0, 2.8, 2.8, 0.2)
    p.collide(-2.8, -2.8, 0, 2.8, 2.8, 4.2)


def build(k):
    machines.props(k.store)
    props(k.store)
    r = k.of("Automotriz").to(-262, 26)
    plant(r)
    offices(r.of("Automotriz oficinas"))
    yard(r.of("Automotriz patio"))


def plant(r):
    """Two halls side by side, x 10..178, y 44..156. In their frame, x goes to the south and y to the east."""
    w, d, z = 112, 168, F
    q = W.across(r, 10, 44, d, w)
    b = S.Building(q, w, d, 27 - F, 1, seed=31, name="Planta")
    b.gate("x", d, 84, 20, 15, 1.0).gate("x", d, 28, 20, 15, 0.3, 1.6).gate("x", 0, 84, 20, 15, 0.75).gate("x", 0, 30, 20, 15, 1.0).gate("y", w, 42, 20, 15, 0.9).gate("y", w, 128, 20, 15, 0.0, 1.0)
    b.door(1, "y", w, 24).door(1, "y", w, 102, swing=70).door(1, "y", 0, 70, swing=75).door(1, "x", 0, 56)
    b.breach(1, "y", 0, 118, 16, 13)
    b.breach_mat = ("block_old", "block_old", "rubble")
    for y in (8, 62, 78, 94, 146, 160):
        b.window(1, "y", w, y, 10, 6, 4, cols=5)
    for y in (10, 26, 42, 56, 86, 100, 140, 156):
        b.window(1, "y", 0, y, 10, 6, 4, cols=5)
    b.footing(floor="floor_grey")
    b.outside("block_old", plinth=("concrete_dark", 2.4), upper=(12, "sheet_white"))
    b.finish()
    holes = {0: ((30, 112, 21),), 1: ((40, 36, 12), (14, 142, 9))}
    for i in (0, 1):
        h = q.to(56 * i, 0)
        S.trusses(h, 56, d, 27, 8, 12, "girder_blue", 3, True, F, (7,) if i == 0 else (), 2)
        lost, hanging = W.wounds(56, d, 27, 12, 2, holes[i], 4 + i)
        shine = {(s, 0, j) for s in (0, 1) for j in (1, 4, 7, 10)} - lost - hanging
        S.gable(h, 56, d, 27, 8, 12, 2, "sheet_zinc", "sheet_zinc_old", 0.9, lost, hanging, shine, 6 + i, "sheet_white")
        for n, (x, y, rad) in enumerate(holes[i]):
            S.sheets_on_floor(h, 5 + n + i * 3, (x - rad, y - rad, min(54, x + rad), y + rad), int(rad * 0.6), z=z)
    q.ghost().box("girder_rust", 54.9, 0, 26.6, 57.1, d, 27.3)
    # The line, in the south hall: two rails on the floor at x = 84
    g = q.ghost()
    for x in (81.8, 86.2):
        g.box("machine_yellow", x - 0.35, 6, z, x + 0.35, 162, z + 0.12)
    parts.hatch(q.to(0, 0, z), "paint_yellow", 73, 6, 76, 80, 0.02, 4, 1)
    parts.hatch(q.to(0, 0, z), "paint_yellow", 92, 6, 95, 80, 0.02, 4, 1)
    for i, y in enumerate((16, 34, 52, 70)):
        q.put("Skid", 84, y, z, 0)
        q.put(("BodyShell", "BodyWagon")[i % 2], 84, y, z + 0.75, 0)
        for s in (-1, 1):
            if (i, s) not in ((2, 1),):
                q.put("Robot", 84 + s * 9.4, y + (2 if i % 2 else -2), z, 90 * s * -1)
    machines_fallen(q, 95, 53, z)
    # The tunnel where they were painted
    p = q.to(0, 0, z)
    for x in (75, 93):
        p.wall("insulated_old", (x, 84), (x, 118), 0, 12, 0.6, [(10, 15.4, 0, 9), (19, 31, 4, 8.4)])
        S.glazing(p.to(x, 109, 4, 90), 12, 4.4, 1 if x < 80 else 0, 4, 4, 1)
    p.box("insulated_old", 74.7, 84, 12, 93.3, 118, 12.6)
    for y in (84.2, 117.8):
        p.box("insulated_old", 75.3, y - 0.2, 9.4, 92.7, y + 0.2, 12)
        for i in range(11):  # Strips of plastic at both mouths
            if i not in (3, 4, 8):
                p.ghost().box("glass_dirty", 75.6 + i * 1.6, y - 0.03, 0.8 + (i % 3) * 0.6, 77.0 + i * 1.6, y + 0.03, 9.4)
    for y in (92, 101, 110):
        p.put("PanelLamp" if y != 101 else "PanelLampOff", 84, y, 12, 90)
        p.ghost().rod("lagging", (79, y, 12.6), (79, y, 20), 1.0, sides=12)
    p.ghost().rod("lagging", (79, 88, 20), (79, 162, 20), 1.4, sides=14)
    for y in (126, 144, 160):
        p.ghost().rod("steel_dark", (79, y, 21.2), (79, y, 26), 0.08, sides=4)
    S.put(q, ("Skid", 84, 92.2, z, 0), ("BodyRed", 84, 92.2, z + 0.75, 0), ("Skid", 84, 110, z, 0), ("BodyBlue", 84, 110, z + 0.75, 0), ("DrumPallet", 71, 88, z, 90), ("DrumPallet", 71, 114, z, 88), ("Barrel", 96, 86, z, 0))
    # Where they got wheels and engine
    S.put(q, ("Skid", 84, 128, z, 0), ("BodyWhite", 84, 128, z + 0.75, 0), ("Car1", 84, 146, z, 180), ("WheelStack", 97.5, 122, z, 0), ("WheelStack", 97.5, 130, z, 4), ("WheelStack", 71, 124, z, 0), ("EngineStand", 71, 132, z, 0), ("EngineStand", 71, 138, z, 10), ("EngineStand", 71, 144, z, -6), ("ToolCart", 94, 139, z, 70), ("ToolCart", 73, 151, z, 190))
    W.lamps(q, [(a, c) for c in (24, 60, 128, 156) for a in (74, 94)], 19, 0.5, 6, 90, top=24.4)
    # The presses, in the north hall, with their crane and what they made
    for y in (18, 36, 54):
        q.put("Press", 11, y, z, 90)
        q.put("Panels", 24, y, z, 90)
    W.bridge_crane(q, 56, 1, 90, 20.4, 74, x=30, load=8)
    S.put(q, *[("Coil", 38 + (i % 3) * 5.6, 10 + (i // 3) * 5.2, z, 0) for i in range(6)], ("Coil", 40.8, 12.6, z + 4.6, 0), ("Panels", 39, 40, z, 90), ("Panels", 45, 40, z, 90), ("Panels", 39, 50.4, z, 90), ("Forklift", 43, 61, z, 30),
          ("Cabinets", 0.6, 78, z, 90), ("CabinetOpen", 0.6, 92.6, z, 90), ("Welder", 6, 105, z, 30), ("GasBottles", 3, 133, z, 90))
    # Parts: racks in rows, and benches at the walls
    for x in (20, 30, 40):
        for y in (132, 143, 154):
            if (x, y) == (40, 143):
                continue  # It fell
            q.put("PartsRack" if (x + y) % 3 else "HeavyRack", x, y, z, 90)
    S.tip(q, "PartsRack", 47, 143, z + 1.4, 90, "x", -82)
    S.put(q, ("Workbench", 2.4, 148, z, 90), ("Workbench", 109.6, 62.8, z, -90), ("Workbench", 109.6, 77.4, z, -90), ("PartsWall", 110.4, 8, z, -90), ("Locker", 110, 88, z, -90), ("Locker", 110, 91, z, -90), ("Locker", 110, 94, z, -90), ("VendingMachine", 110, 107, z, -90), ("Extinguisher", 111.95, 116, z + 3, -90), ("WallMedkit", 111.4, 97.6, z + 4.4, -90), ("WoodenCrate", 108.6, 164, z, 0), ("WoodenCrate", 4, 164.4, z, 4), ("BoxPallet", 108.6, 144.4, z, 90), ("BoxPallet", 108.6, 149.8, z, 88),
          ("HandTruck", 66, 96, z, 80), ("Skip", 63, 20, z, 90), ("BoxPallet", 60, 160, z, 0), ("BoxPallet", 66, 160.6, z, 5))
    W.lamps(q, [(a, c) for c in (30, 66, 138, 160) for a in (30,)], 17, 0.4, 8, 90, top=24.4)
    S.debris(q, 3, (4, 92, 52, 130), n=40, size=(0.3, 1.5), z=z)
    # The room of the foremen, on a deck between the halls
    W.deck(q, 50, 100, 62, 124, 13 + z, "deck", "S", ("S", 56, 17, 4.4), foot=z, girder="girder_blue")
    c = q.to(0, 0, 13 + z)
    for a, e, holes in (((50, 104), (62, 104), [(3, 9, 0, 9)]), ((62, 104), (62, 124), [(2, 18, 3, 7.4)]), ((62, 124), (50, 124), ()), ((50, 124), (50, 104), [(2, 18, 3, 7.4)])):
        c.wall("insulated_old", a, e, 0, 9.6, 0.4, holes)
    c.box("insulated_old", 49.8, 103.8, 9.6, 62.2, 124.2, 10)
    S.glazing(c.to(62, 114, 3, 90), 16, 4.4, 1, 8, 5, 1)
    S.glazing(c.to(50, 114, 3, -90), 16, 4.4, 2, 9, 5, 1)
    S.put(c, ("OfficeDesk", 59, 117.4, 0, 90), ("Chair", 55.6, 117, 0, 100), ("FilingCabinet", 51.6, 121.6, 0, 90), ("FilingCabinet", 60, 122.6, 0, 0), ("Locker", 57, 122.8, 0, 0), ("PanelLamp", 56, 114, 9.6, 90))


def machines_fallen(q, x, y, z):
    """A robot that its bolts let go."""
    S.tip(q, "Robot", x + 3, y + 1, z + 1.5, 40, "x", -78)


def offices(r):
    """x 188..232, y 92..156: the hall of sales, with big windows to the street; two floors behind."""
    q = r.to(188, 92)
    w, d = 44, 60
    b = S.Building(q, w, d, 14, 2, 11.4, seed=41, name="Ventas")
    b.windows(1, "y", w, (9, 23, 37, 51), w=11, h=8, sill=1.2, cols=3, rows=1, frame="steel_dark")
    b.windows(1, "x", 0, (9, 35), w=11, h=8, sill=1.2, cols=3, rows=1, frame="steel_dark")
    b.door(1, "x", 0, 22, 8, leaf="DoorGrey", both=True).door(1, "y", 0, 50, swing=-80)
    b.windows(2, "y", w, (8, 19, 30, 41, 52), w=7, h=6, sill=3.4).windows(2, "x", 0, (8, 22, 36), w=7, h=6, sill=3.4).windows(2, "y", 0, (8, 30, 41), w=7, h=6, sill=3.4)
    b.windows(1, "x", d, (30, 38), w=5, h=4, sill=5).windows(2, "x", d, (30,), w=7, h=6, sill=3.4)
    b.gap(1, "x", 40, 8, 12, 10).door(1, "x", 40, 32, swing=70)
    b.door(2, "x", 34, 8, 6, swing=70).door(2, "x", 34, 32, swing=-60).gap(2, "x", 40, 8, 13, 10).door(2, "x", 40, 32, swing=80)
    b.footing()
    hole = (1, 42.1, 15, 58.6)
    fall = [((22, 0.8, 43.4, 24), [(43.4, 0.8, False), (43.4, 24, True), (30, 20, True), (22, 0.8, False)])]
    b.outside("render_cream", b.top + 2.2, "plaster_old", plinth=("stone_trim", 1.0), coping="concrete_old", band="machine_red")
    b.slab(2, holes=(hole,))
    b.flat_roof("gravel_dark", broken=fall)
    b.finish()
    b.room(1, 0, 0, w, 40, "plaster_old", "lino", "ceiling_old", (3, 3))
    b.room(1, 0, 40, 16, d, "plaster_worn", "lino_dark", None, (0, 0))
    b.room(1, 16, 40, w, d, "tile_old", "tile_floor", "ceiling_old", (2, 1))
    b.room(2, 0, 0, w, 34, "plaster_green", "carpet_old", None, (0, 0))
    b.room(2, 0, 34, w, 40, "plaster_worn", "lino_dark", "ceiling_old", (3, 1))
    b.room(2, 0, 40, 16, d, "plaster_worn", "lino_dark", "ceiling_old", (0, 0), floor_holes=(hole,))
    b.room(2, 16, 40, w, d, "plaster_old", "parquet", "ceiling_old", (2, 1))
    s = q.to(0, 0, F)
    parts.stairs(s.to(4.4, 42.4, 0.06), 5.4, 7, 7.4, "smooth", rails=(False, True))
    s.box("concrete_old", 1, 49.7, 6.2, 15, 58.4, 7.06)
    parts.stairs(s.to(11.6, 49.8, 7, 180), 5.4, 7, 7.6, "smooth", rails=(False, True))
    parts.rail(q.to(0, 0, b.level(2)), [(1, 41.2), (8.6, 41.2)], 0)
    one, two = q.to(0, 0, F + 0.06), q.to(0, 0, b.level(2) + 0.06)
    for x, y, yaw, car in ((13, 24, 30, "Car3"), (33, 10.6, -72, "Wagon1"), (33, 29.8, 20, "Pickup0")):
        one.drum("machine_grey", x, y, 0, 9.4, 0.4, 28, solid=False)
        one.collide(x - 6.6, y - 6.6, 0, x + 6.6, y + 6.6, 0.4)
        one.put(car, x, y, 0.4, yaw)
    one.put("Reception", 6, 14, 0, 90, 0.9)
    S.put(one, ("Sofa", 2.4, 32.6, 0, 90), ("Plant", 2.6, 25.4, 0, 0), ("Plant", 20, 37.4, 0, 30), ("Bin", 13, 38, 0, 0),
          ("ToiletStall", 24, 58.8, 0, 0), ("ToiletStallOpen", 29.4, 58.8, 0, 0), ("Sinks", 37, 40.5, 0, 180), ("VendingMachine", 41.8, 47, 0, -90), ("Locker", 18, 48, 0, 90), ("Locker", 18, 51, 0, 90))
    S.offices(two, 5, 3, 2, 30, 32)
    S.put(two, ("ChiefDesk", 34, 52, 0, 0), ("Armchair", 34, 56, 0, 186), ("Bookcase", 22, 59.2, 0, 0), ("Sofa", 41.6, 46, 0, -90), ("Bookcase", 17, 52, 0, 90), ("Plant", 41.8, 57, 0, 0), ("Extinguisher", 20, 34.48, 3, 180))
    S.debris(two, 4, (26, 2, 42, 22), n=22, size=(0.4, 1.8))
    W.letters(q, "HALDEN MOTORS", 22, -1.1, b.top - 2.2, 3.6, 0, "machine_red", lost=(4,), fallen=(9,))
    W.letters(q, "HALDEN", w + 1.1, 30, b.top - 2.2, 4, 90, "machine_red")


def yard(r):
    """New cars in rows that nobody took: some are gone, some burnt. And a lorry that was taking them away."""
    rng = np.random.default_rng(14)
    names = ("Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0")
    g = r.ghost()
    for row, (y, yaw) in enumerate(((12, 0), (31, 180))):
        for i in range(17):
            x = 14 + i * 9.6
            if abs(x - 52) < 13 or abs(x - 138) < 13:
                continue
            g.box("paint_white", x - 4.9, y - 8.6, 0.02, x - 4.5, y + 8.6, 0.06)
            if rng.random() < 0.2 or (i, row) == (6, 0):  # There a fence fell
                continue
            n = names[int(rng.integers(len(names)))]
            if 9 <= i <= 11 and row == 1 or i in (8,):
                n = base.vehicles.charred(r.store, n)
            r.put(n, x, y, 0, yaw + rng.uniform(-3, 3))
    shapes.soot(g, 100, 28, 13, 0.07, seed=4)
    # A lorry with two cars on it
    machines.truck(r, "Tractor1", "TrailerFlat", 220, 73, 0, 97, -8)
    S.put(r, ("BoxPallet", 184, 96, 0, 90), ("BoxPallet", 184, 102, 0, 90), ("Skip", 183, 124, 0, 90), ("Transformer", 183, 148, 0, 90), ("WheelStack", 183, 112, 0, 0), ("Container0", 90, 161, 0, 0), ("Container1", 112, 161, 0, 0), ("Container2", 60, 161, 0, 0))
    W.gate(r, 200, 4, 26, 0)
    W.board(r, "HALDEN MOTORS", 164, 40, 0, 26, 7, "GATE 2", mat="machine_red")
