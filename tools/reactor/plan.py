"""Where everything of the power plant goes. Studs from the middle of the place PowerPlant of the map (see MapPlan.lua):
x to the east, y to the north, as in the kit of tools/airbase. The pass that everybody comes from is at the south.
"""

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
    "control": (9, "Control radiactivo y descontaminación", -20, -120, 120, 80, 26, "hit"),
    "medical": (10, "Zona médica", 660, -110, 130, 90, 36, "ok"),
    "fire": (11, "Bomberos y helipuerto", 690, 90, 110, 120, 30, "ok"),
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
BRIDGE = ((235, 130), (350, 130), 2 * FLOOR + 17)  # From reactor 1 to the main building, and its height.
ROADS = [
    [(340, -520), (340, -200)],
    [(-890, -200), (765, -200)],
    [(290, -200), (290, 735)],
    [(-815, -200), (-815, 735), (765, 735), (765, -200)],
    [(-330, -200), (-330, -190)],
    [(470, -200), (470, 30)],
]
CANAL = [(-160, -360), (-160, -560), (-70, -650)]
LAKE = (70, -720, 230)  # ToxicLake, which stays as it is.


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
    return wrong


if __name__ == "__main__":
    print(check() or "Nothing collides")
