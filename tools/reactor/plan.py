"""Where everything of the power plant goes. Studs from the middle of the place PowerPlant of the map (see MapPlan.lua):
x to the east, y to the north, as in the kit of tools/airbase. The pass that everybody comes from is at the south.
"""

import math

GROUND = -0.5  # Height of the place in map space.
FENCE = (-850, -420, 800, 770)  # The double fence around everything: x0, y0, x1, y1.
EXCLUSION = (-780, -290, -90, 690)  # The fence of the liquidators around what reactor 2 left.
MARGIN = 120  # What the ground takes to go back to what it is around.
ROAD = 26
FLOORS, FLOOR = 5, 17  # Of the main building: how many, and from one to the next.

BLAST = (-330, 130)  # Reactor 2, where it all began.
DAMAGE = (230, 420, 700)  # How far from it all is destroyed, badly broken, and partly broken.

# key: (number in the drawing, name, x, y, width, depth, height, state). state: ok, hit or ruin.
BUILDINGS = {
    "main": (1, "Edificio principal (5 pisos)", 470, 120, 240, 150, FLOORS * FLOOR + 4, "ok"),
    "reactor1": (2, "Reactor 1, operativo", 150, 130, 170, 170, 105, "hit"),
    "reactor2": (3, "Reactor 2, destrozado", -330, 130, 170, 170, 70, "ruin"),
    "tower1": (4, "Chimenea 1, con vapor", 130, 480, 250, 250, 320, "ok"),
    "tower2": (5, "Chimenea 2, destrozada", -330, 500, 250, 250, 190, "ruin"),
    "stack": (6, "Torre de ventilación a rayas", -20, 250, 26, 26, 300, "hit"),
    "turbines2": (7, "Nave de turbinas del reactor 2, en ruinas", -560, 110, 90, 240, 60, "ruin"),
    "arena": (8, "Zona del jefe", -330, -90, 200, 170, 0, "ruin"),
    "control": (9, "Control radiactivo y descontaminación", -10, -120, 100, 80, 26, "hit"),
    "medical": (10, "Zona médica", 660, -110, 130, 90, 36, "ok"),
    "fire": (11, "Bomberos y helipuerto", 686, 95, 110, 130, 30, "ok"),
    "fuel": (12, "Almacén de combustible gastado", 170, -90, 140, 100, 32, "ok"),
    "workshop": (13, "Talleres y bodega", 500, 285, 240, 110, 42, "ok"),
    "substation": (14, "Subestación eléctrica", 580, 500, 280, 220, 40, "ok"),
    "tanks": (15, "Tanques de agua", 560, 665, 240, 80, 34, "ok"),
    "pumps": (16, "Casa de bombas y canal al lago", -160, -330, 90, 60, 28, "hit"),
    "waste": (17, "Residuos radiactivos", -680, -90, 160, 120, 14, "hit"),
    "camp": (18, "Campamento de los Visionarios", -680, 360, 180, 160, 24, "ruin"),
    "graveyard": (19, "Vehículos de los liquidadores", -640, 590, 240, 140, 8, "hit"),
    "parking": (20, "Parqueadero de empleados", 560, -305, 300, 140, 0, "ok"),
    "visitors": (21, "Parqueadero de visitantes y buses", 170, -310, 200, 120, 0, "ok"),
    "gatehouse": (22, "Entrada principal y garita", 385, -395, 40, 30, 16, "ok"),
}

GATES = {"main": (340, -420), "service": (-850, -200), "breach": (-850, 360)}
CHECKPOINT = (-90, -200)  # Where the road goes through the fence of the exclusion zone.
OPENINGS = [CHECKPOINT, (-780, -200), (-780, 360)]  # All those of that fence: the others are towards the service gate and the breach.
WASH_GATE = (-90, -100)  # Another one, of a single bay: trucks go by it straight to the wash of the control.
BRIDGE = ((235, 130), (350, 130), 2 * FLOOR + 17)  # From reactor 1 to the main building, and its height.
ROADS = [
    [(340, -520), (340, -200)],
    [(-890, -200), (765, -200)],
    [(290, -200), (290, 735)],
    [(-815, -200), (-815, 735), (765, 735), (765, -200)],
    [(-330, -200), (-330, -190)],
    [(470, -200), (470, 30)],
]
LANE = 12  # What every convoy leaves free of the road, for people and cars to go by.
# The army came as soon as it happened. (vehicle, x, y, yaw, state): yaw 0 looks to the south, 180 to the north and -90
# to the west. state: ok, left (askew), burnt, or how many degrees it was rolled, for those that burnt.
CONVOY_GATE = [  # The big one, that never got in: it stands in the avenue, in the lane of who arrives.
    ("Escort_0", 347.5, -232, 180, "ok"),
    ("Carrier_0", 347.5, -268, 180, "ok"),
    ("Truck_0", 347.5, -304, 180, "ok"),
    ("Truck_3", 348.0, -340, 176, "left"),
    ("Van_1", 347.0, -376, 180, "ok"),
    ("Truck_1", 347.5, -448, 180, "ok"),
    ("ArmoredCar_0", 347.5, -479, 180, "ok"),
    ("Truck_4", 348.0, -512, 183, "left"),
]
CONVOY_FIRST = [  # And the one that came first, on its way to reactor 2: the nearer, the worse.
    ("Truck_2", 60, -193, -90, "ok"),
    ("Escort_1", 18, -193, -90, "ok"),
    ("Truck_5", -26, -193, -86, "left"),
    ("Truck_0", -136, -192.5, -94, "left"),
    ("Carrier_1", -176, -192, -80, "burnt"),
    ("Truck_1", -214, -190, -112, "burnt"),
    ("ArmoredCar_1", -250, -188, -70, 90),
    ("Escort_0", -292, -186.5, -100, 180),
]
# What else the army left, as (x0, y0, x1, y1).
MILITARY = {
    "command": (-66, -300, 56, -226),  # Field command post, next to the radiation control.
    "triage": (494, -176, 584, -30),  # Of the evacuation, next to the medical building.
    "helicopter": (-196, 350, -110, 440),  # It fell while it was putting out the fire.
}
CANAL = [(-160, -360), (-160, -560), (-118, -618)]  # To the shore of the lake, as the ground of the map has it.
LAKE = (70, -720, 230)  # ToxicLake, which is redone in lake.py; its piece ToxicWater stays.


# ---- What the review of the plant (pictures/revision) asks for, decided before any of it is built, so that nothing undoes the rest.
# In the axes of the main building (its middle is the origin), where nothing else is said.
LIFT = (61.0, 18.5, 76.0, 36.0)  # Shaft of the freight lift, from the first floor to the roof: x0, y0, x1, y1 with its walls. Its doors open to the
# corridor (south) from the second floor up, and only to the loading bay (north) on the first one: it never opens behind an armored door.
LIFT_ENTRIES = {3: 85, 4: 85, 5: 45}  # Where the doors of generators, hot cells and servers go, that had it in their way.
MED_LIFT = (20.4, 8.4, 31.4, 21.0)  # Of stretchers, in the axes of the medical building: from the wall of the wash to the doors of the x-ray and of who is on call. It opens to the corridor.
EXHAUSTS = (45, 75, 105)  # x of the pipes of the generators on the north wall, between windows. They end over the roof; the old stacks are gone.
RISERS = (-107.2, -105.8)  # Where the two pipes that were at 44 and 46 go.
BUSBARS = (-45, 15)  # x of those of each turbine on the north wall: over the corridor inside, up to a gantry at the edge of the roof, and over the workshops.
FUEL_TANK = (-34, 81, 0, 89)  # Diesel, on the ground at the north, at the west of the dock; its pipe goes up by the pillar of x = 30.
HATCH = (-46, 22, 13.4)  # Of the turbines, in the east wall of the third floor, in line with their axis: middle in y, width and height.
WC = {"lockers A": (-119.4, -17, -104.4, -10.4), "lockers B": (-45.6, -17, -30.6, -10.4), "direction": (104, -13.4, 120, 1.5)}  # Of the first floor and the fifth. The others are in houses.py: "wash" of the medical building and "alarms" of the firemen.
PUMPS1 = (215, 290, 60, 40)  # Pump house 1, in the axes of the plant: middle, width and depth. Between tower 1 and reactor 1.
COOLING = {"cold": 50, "hot": 62}  # y of the pipes of the condensers in the west wall of the third floor.
DOCK_SIDE = "e"  # Trucks back up to the dock from the east, along the wall: at the north there are 18 studs.


def rect(key):
    _, _, x, y, w, d, _, _ = BUILDINGS[key]
    return x - w / 2, y - d / 2, x + w / 2, y + d / 2


def check():
    """What is over something else, or out of its fence."""
    wrong = []
    boxes = {k: rect(k) for k in BUILDINGS}
    over = lambda a, b, gap=0: a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap
    keys = list(boxes)
    for i, a in enumerate(keys):
        for b in keys[i + 1 :]:
            if over(boxes[a], boxes[b], 4):
                wrong.append((a, b))
    for key, b in boxes.items():
        if b[0] < FENCE[0] + 20 or b[1] < FENCE[1] + 8 or b[2] > FENCE[2] - 20 or b[3] > FENCE[3] - 20:
            wrong.append((key, "fence"))
        inside = over(b, EXCLUSION) and b[0] > EXCLUSION[0] and b[1] > EXCLUSION[1] and b[2] < EXCLUSION[2] and b[3] < EXCLUSION[3]
        if over(b, EXCLUSION) and not inside:
            wrong.append((key, "exclusion"))
        for road in ROADS:
            for (x0, y0), (x1, y1) in zip(road, road[1:]):
                r = ROAD / 2
                if over(b, (min(x0, x1) - r, min(y0, y1) - r, max(x0, x1) + r, max(y0, y1) + r)):
                    wrong.append((key, "road", (x0, y0), (x1, y1)))
    keep = {k: b for k, b in boxes.items() if k not in ("gatehouse",)}
    for key, b in MILITARY.items():
        for other, c in keep.items():
            if over(b, c, 4):
                wrong.append((key, other))
        if any(over(b, (min(p[0], q[0]) - ROAD / 2, min(p[1], q[1]) - ROAD / 2, max(p[0], q[0]) + ROAD / 2, max(p[1], q[1]) + ROAD / 2)) for road in ROADS for p, q in zip(road, road[1:])):
            wrong.append((key, "road"))
    for name, x, y, yaw, state in CONVOY_GATE + CONVOY_FIRST:
        wide, long = (13, 28) if name[:4] in ("Truc", "Esco", "Carr") else (12, 24)
        a = math.radians(yaw)
        hx, hy = (abs(math.cos(a)) * wide + abs(math.sin(a)) * long) / 2, (abs(math.sin(a)) * wide + abs(math.cos(a)) * long) / 2
        b = (x - hx, y - hy, x + hx, y + hy)
        for other, c in keep.items():
            if over(b, c, 2) and other != "arena":
                wrong.append((name, x, y, other))
        if over(b, boxes["arena"], -20):
            wrong.append((name, x, y, "arena"))
        # The other lane has to be free, and the gates too.
        free = b[0] - (340 - ROAD / 2) if x > 300 else b[1] - (-200 - ROAD / 2)
        if free < LANE - 1.5:
            wrong.append((name, x, y, "lane", round(free, 1)))
        for g in [*GATES.values(), CHECKPOINT]:
            if b[0] - 6 < g[0] < b[2] + 6 and b[1] - 6 < g[1] < b[3] + 6:
                wrong.append((name, x, y, "gate"))
    return wrong


if __name__ == "__main__":
    print(check() or "Nothing collides")
