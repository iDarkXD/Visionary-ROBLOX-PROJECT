"""The network: which roads there are, of which class, and by where they go. In map space: X east, Z south, studs from the middle of the town.

route.py turns it into lines with their heights. What the other places ask for (gates, axes, levels) is all in ENDS and BLOCKS: when a
city or a village moves, only that changes.
"""

import json
import os

import land

at = lambda x, y: tuple(float(v) for v in land.at(x, y))
P = land.PLACES
H = {n: p.height for n, p in P.items()}

# lanes of each way, their width, median, shoulders (inner, outer), steepest slope, how round the curves are (studs), what the ground takes
# to go back to what it was, for each stud of height
CLASSES = {
    "highway": {"lanes": 2, "lane": 14.0, "median": 6.0, "inner": 2.0, "outer": 8.0, "grade": 0.08, "round": 260, "radius": 420, "half": 41.0},
    "road": {"lanes": 1, "lane": 14.0, "median": 0.0, "inner": 0.0, "outer": 2.0, "grade": 0.12, "round": 110, "radius": 150, "half": 16.0},
    "track": {"lanes": 1, "lane": 9.0, "median": 0.0, "inner": 0.0, "outer": 0.5, "grade": 0.15, "round": 60, "radius": 70, "half": 9.5},
    "ramp": {"lanes": 1, "lane": 14.0, "median": 0.0, "inner": 1.0, "outer": 3.0, "grade": 0.11, "round": 60, "radius": 60, "half": 9.0},
}
# Where a road goes over the highway with ramps: (road, sides of the highway that have them: 1 is the right one, how far along it they begin)
DIAMONDS = {"R6": ("A1", (1, -1), 440, (-1, 1)), "R7": ("A1", (-1,), 440, (-1,))}  # At the other way of R7 the tunnel begins.
# Ground that others level, besides the places of the map: middle, half its size, height and how far it takes to go back to the land.
def works():
    out = [(at, half, CITY["height"], 130) for at, half in (CITY_NOW if grown else [(CITY["at"], CITY["half"])])]
    out += [(*(VEGAS_NOW if grown else (VEGAS["at"], VEGAS["half"])), VEGAS["height"], 130), (FACTORIES["at"], FACTORIES["half"], FACTORIES["height"], 120)]
    out.append((tuple(P["Airfield"].at), (610.0, 465.0), H["Airfield"], 160))
    out.append(((P["PowerPlant"].at[0] - 25, P["PowerPlant"].at[1] - 175), (840.0, 610.0), H["PowerPlant"], 120))
    out.append((tuple(P["RadioTower"].at), (190.0, 150.0), H["RadioTower"], 150))
    out += [(at, half, level(at, half), 90) for at, half, _, _ in VILLAGES.values()]
    return out


_levels = {}


def level(at, half):
    """The height a village is levelled to: the mean of its ground."""
    if at not in _levels:
        x, z = land.np.meshgrid(land.np.linspace(-half[0], half[0], 21) + at[0], land.np.linspace(-half[1], half[1], 21) + at[1])
        _levels[at] = round(float(land.raw(x, z).mean()), 1)
    return _levels[at]


CLEAR = 26.0  # Free height under a bridge that goes over a road: a tank on its transporter is about 17.

VEGAS = {"at": (4600.0, 3360.0), "half": (520.0, 300.0), "height": 148.0}  # Agreed with tools/vegas/plan.py,
FACTORIES = {"at": (-4220.0, -156.0), "half": (270.0, 400.0), "height": 19.0}  # tools/factories/plan.py
CITY = {"at": tuple(P["City"].at), "half": (660.0, 520.0), "height": H["City"]}  # and tools/city/plan.py, that has the raised highway.
# On 2026-12-31 the city grew (OUTER_ENTRIES of tools/city/plan.py). The way of each road is still looked for as if it had not, so that nothing
# else moves: route.fit() then cuts the roads where the city now ends, and takes them down to its level.
CITY_NOW = [((-2843.0, 168.5), (845.0, 845.0)), ((-2988.0, -876.5), (700.0, 200.0))]  # Middle and half of its two pieces. The north-east corner is not of it.
VEGAS_NOW = ((4810.0, 3547.0), (730.0, 487.0))  # So did Las Vegas, to the east and to the south (GROUND of tools/vegas/plan.py). Its two roads and the metro come in where they did.
# On 2027-01-01 it grew again to the west, and to the other plateau. In its own space (x east, y north, from VEGAS["at"]), as in tools/vegas/plan.py:
VEGAS_WEST = (-1340.0, -668.0, -504.0, -92.0)  # WEST: x0, y0, x1, y1 of what is filled. In the north, and in the west down to WALL_END, a wall holds it.
WALL_END = -410.0
VEGAS_FIELD = ((-1860.0, 340.0, -26.0), ((-312.0, -28.0, 392.0, 34.0), (-292.0, 34.0, -96.0, 116.0), (74.0, 34.0, 168.0, 66.0)))  # FIELD and FIELD_GROUND: the airfield
VEGAS_BRIDGE = (-1334.0, -112.0, 123.0, 332.0)  # BRIDGE: where it begins, its angle and how long it is. The canyon under it is not filled.
STRAIGHT = {"A1": 560, "R14": 110}  # How far before Las Vegas these begin to turn to its streets.
grown = False
# road: (where the city ends, its heading there, how far it takes to be on its old line, [(how far along the old one, height)] on the way up,
# from where it is as it was)
CUTS = {
    "A1b": ((-1998.0, -156.5), 90, 40, [(442, 2.89)], 442),
    "R3": ((-3028.0, -1076.5), 0, 110, [(474, 1.0)], 480),
    "R23": ((-2902.0, 1013.5), 180, 100, [(702, -3.4), (906, -3.4), (984, 4.0)], 1000),  # Level along the lorry stop, that was lowered.
    "R25": ((-3688.0, 575.5), 270, 90, [(801, 12.7), (826, 14.2), (872, 14.3)], 908),
}
LOWERED = {"Parada de Camiones": (-3.4, 8.0)}  # Stops that follow the road that was lowered: their height, and how much further from it.
HOUSE_IN_CITY = "Casa 11"  # Its lot is now in Willow Street.
RAISED = (445.0, 36.0)  # How far to the north of the middle of the city it goes, and how high it is over it.
_v = at(1590, 560), at(1755, 805), at(205, 930)

# name: (point, heading on leaving the place (degrees from the north, clockwise), height or None for that of the ground)
c, z = CITY["at"], CITY["height"]
v, vz = VEGAS["at"], VEGAS["height"]
f, fz = FACTORIES["at"], FACTORIES["height"]
ENDS = {
    "City E": ((c[0] + 660, c[1]), 90, z), "City W": ((c[0] - 660, c[1]), 270, z), "City N": ((c[0], c[1] - 520), 0, z), "City S": ((c[0], c[1] + 520), 180, z),
    "City High E": ((c[0] + 660, c[1] - RAISED[0]), 90, z + RAISED[1]), "City High W": ((c[0] - 660, c[1] - RAISED[0]), 270, z + RAISED[1]),
    "Factories E": ((-3950.0, -156.0), 90, fz), "Factories W": ((-4490.0, -156.0), 270, fz), "Factories S": ((-4220.0, 244.0), 180, fz),
    "Vegas W": ((v[0] - VEGAS["half"][0], v[1]), 270, vz), "Vegas N": ((4750.0, 3060.0), 0, vz),
    "Town N": (tuple(land.toward(24, 425)), 24, 0.0), "Town E": (tuple(land.toward(91, 425)), 91, 0.0), "Town S": (tuple(land.toward(180, 425)), 180, 0.0), "Town W": (tuple(land.toward(268, 425)), 268, 0.0),
    "Base": ((P["Airfield"].at[0], P["Airfield"].at[1] + 446), 180, H["Airfield"]),  # Vehicle gate of tools/airbase: y = -440.
    "Plant S": ((P["PowerPlant"].at[0] + 340, P["PowerPlant"].at[1] + 520), 180, H["PowerPlant"]),  # The road of tools/reactor/plan.py ends there,
    "Plant W": ((P["PowerPlant"].at[0] - 890, P["PowerPlant"].at[1] + 200), 270, H["PowerPlant"]),  # and there.
    "Camp W": ((P["Camp"].at[0] - 170, P["Camp"].at[1] + 11), 262, H["Camp"]), "Camp S": ((P["Camp"].at[0] - 41, P["Camp"].at[1] + 162), 184, H["Camp"]),
    "Radio": ((P["RadioTower"].at[0], P["RadioTower"].at[1] + 150), 180, H["RadioTower"]),
    "Bunker": ((P["Bunker"].at[0], P["Bunker"].at[1] + 90), 180, H["Bunker"]),
    "Coliseum W": ((P["Coliseum"].at[0] - 250, P["Coliseum"].at[1]), 270, H["Coliseum"]), "Coliseum E": ((P["Coliseum"].at[0] + 250, P["Coliseum"].at[1]), 90, H["Coliseum"]),
    "Coliseum S": ((P["Coliseum"].at[0], P["Coliseum"].at[1] + 250), 180, H["Coliseum"]),
    "Quarry": ((P["Quarry"].at[0] + 345, P["Quarry"].at[1]), 90, H["Quarry"]),
    "Ruins": ((P["Ruins"].at[0], P["Ruins"].at[1] - 194), 0, H["Ruins"]), "Pyramid": ((P["Pyramid"].at[0], P["Pyramid"].at[1] - 234), 0, H["Pyramid"]),
    "Junkyard": ((P["Junkyard"].at[0] + 60, P["Junkyard"].at[1] - 246), 10, H["Junkyard"]), "Cave": ((P["Cave"].at[0] - 6, P["Cave"].at[1] + 50), 200, H["Cave"]),
    "Junkyard W": ((P["Junkyard"].at[0] - 246, P["Junkyard"].at[1] + 20), 270, H["Junkyard"]),
    "Lake N": (at(1075, 178), 180, None),
    "Snow W": ((_v[0][0] - 210, _v[0][1]), 270, level(_v[0], (210, 160))), "Snow E": ((_v[0][0] + 210, _v[0][1]), 90, level(_v[0], (210, 160))),
    "Farm W": ((_v[1][0] - 210, _v[1][1]), 270, level(_v[1], (210, 160))), "Farm E": ((_v[1][0] + 210, _v[1][1]), 90, level(_v[1], (210, 160))),
    "Mine N": ((_v[2][0], _v[2][1] - 210), 0, level(_v[2], (160, 210))), "Mine S": ((_v[2][0], _v[2][1] + 210), 180, level(_v[2], (160, 210))),
}
VILLAGES = {"Snow": (_v[0], (210, 160), "Snow W", "Snow E"), "Farm": (_v[1], (210, 160), "Farm W", "Farm E"), "Mine": (_v[2], (160, 210), "Mine N", "Mine S")}

# Where no road goes: middle, half its size and margin. The ends of a road may be at their edge.
BLOCKS = {
    "City": (CITY["at"], CITY["half"], 60), "Factories": (f, FACTORIES["half"], 40), "Vegas": (v, VEGAS["half"], 60),
    "Base": (tuple(P["Airfield"].at), (606, 446), 60), "Plant": ((P["PowerPlant"].at[0] - 25, P["PowerPlant"].at[1] - 175), (825, 595), 30),
    "Lake": (tuple(P["ToxicLake"].at), 235, 70), "Canal": ((-2430, -2560), (110, 180), 20), "Town": ((0, 0), 420, 110), "Camp": (tuple(P["Camp"].at), (170, 160), 70),
    "Radio": (tuple(P["RadioTower"].at), (182, 142), 25), "Coliseum": (tuple(P["Coliseum"].at), 248, 60), "Quarry": (tuple(P["Quarry"].at), 285, 15),
    "Ruins": (tuple(P["Ruins"].at), (190, 190), 40), "Pyramid": (tuple(P["Pyramid"].at), (230, 230), 60), "Junkyard": (tuple(P["Junkyard"].at), 245, 50),
    "Bunker": (tuple(P["Bunker"].at), (110, 88), 20), "Cave": (tuple(P["Cave"].at), 45, 10),
    **{n: (a, h, 30) for n, (a, h, _, _) in VILLAGES.items()},
}

# Round squares where several roads meet: middle and radius of the middle of its ring.
ROTARIES = {"Rotonda Este": ((-1700.0, -150.0), 190.0), "Rotonda Norte": ((-2876.0, -1980.0), 125.0)}

# In the order in which they are drawn. ends: a name of ENDS, "@Rotonda Este", or ("T", road, near here): it starts at that road.
# via: points that it passes near of. over: (road, how) where it goes over another one with a bridge, and "diamond" if there are ramps.
ROADS = [
    ("A1a", "Autopista 1, tramo elevado", "highway", "City High E", "@Rotonda Este", [], {}),
    ("A1b", "Salida de Meridian Avenue", "highway", "City E", "@Rotonda Este", [], {}),
    ("A1", "Autopista 1", "highway", "@Rotonda Este", "Vegas W", [at(1080, 795), at(1290, 846), at(1440, 850), at(1605, 850), at(1745, 1010), at(1880, 1120), at(1985, 1222), at(2085, 1272)], {}),
    ("A2a", "Autopista 2", "highway", "@Rotonda Este", "@Rotonda Norte", [(-1650, -900), (-1720, -1500), (-2150, -1900)], {}),
    ("A2", "Autopista 2", "highway", "@Rotonda Norte", "Base", [(-3500, -2180), (-4300, -2180)], {}),
    ("R1", "Vía de la Central", "road", ("T", "A2a", (-1800, -1650)), "Plant S", [(-1800, -2150)], {}),
    ("R2", "Acceso de servicio", "road", "@Rotonda Norte", "Plant W", [(-3250, -2500)], {}),
    ("R3", "Calle del Norte", "road", "City N", "@Rotonda Norte", [], {}),
    ("R4", "Carretera Vieja", "road", "@Rotonda Este", "Town W", [(-1100.0, -110.0)], {}),
    ("R5", "Vía del Coliseo", "road", "Town E", "Coliseum W", [at(1500, 742), at(1640, 737), at(1780, 716)], {}),
    ("R6", "Vía del Sur", "road", "Town S", "Pyramid", [at(1300, 960), at(1312, 1058)], {"A1": "diamond"}),
    ("R7", "Vía del Este", "road", "Coliseum S", "Junkyard", [at(2035, 830), at(1960, 920)], {"A1": "under"}),
    ("R8", "Calle del Granjero", "road", ("T", "R5", at(1690, 728)), "Farm W", [], {}),
    ("R9", "Calle del Granjero", "road", "Farm E", ("T", "R7", at(2030, 815)), [], {}),
    ("R10", "Carretera de la Nieve", "road", "Town N", "Snow W", [at(1345, 565), at(1480, 547)], {}),
    ("R12", "Carretera del Búnker", "road", "Coliseum E", "Bunker", [at(2250, 705), at(2350, 680), at(2405, 590), at(2385, 470), at(2335, 345)], {}),
    ("R11", "Carretera de la Nieve", "road", "Snow E", ("T", "R12", at(2340, 380)), [at(1750, 350), at(1850, 262), at(1960, 192), at(2080, 215), at(2200, 300)], {}),
    ("R13", "Vía de la Antena", "road", ("T", "R11", at(1870, 250)), "Radio", [], {}),
    ("R14", "Carretera del Hielo", "road", ("T", "R12", at(2345, 690)), "Vegas N", [at(2330, 800), at(2300, 930), at(2280, 1050), at(2290, 1160)], {}),
    ("R15", "Camino de la Cueva", "track", ("T", "R14", at(2292, 1165)), "Cave", [], {}),
    ("R16", "Carretera del Bosque", "road", ("T", "R10", at(1340, 545)), ("T", "R1", (-1880, -2150)), [at(1312, 492), at(1200, 430), at(1080, 392), at(960, 372)], {}),
    ("R17", "Camino del Campamento", "track", ("T", "R16", at(1300, 478)), "Camp W", [at(1330, 420), at(1378, 330)], {}),
    ("R18", "Camino del Campamento", "track", ("T", "R17", at(1365, 350)), "Camp S", [], {}),
    ("R19", "Puente de las Fábricas", "road", "City W", "Factories E", [], {}),
    ("R20", "Vía de la Selva", "road", "Factories W", "Mine N", [at(290, 740), at(195, 765)], {}),
    ("R22", "Carretera de la Selva", "road", ("T", "R20", at(196, 775)), ("T", "A2", (-4400, -2200)), [at(235, 620), at(250, 500)], {}),
    ("R23", "Vía de los Camiones", "road", "City S", "Quarry", [at(645, 830), at(668, 1000), at(640, 1130), at(520, 1178), at(440, 1200)], {}),
    ("R21", "Vía de la Cantera", "road", "Mine S", ("T", "R23", (-4400.0, 2965.0)), [at(188, 1000), (-5010.0, 2280.0), (-4900.0, 2600.0), (-4700.0, 2655.0), (-4510.0, 2760.0)], {}),
    ("R24", "Camino de las Ruinas", "track", ("T", "R23", at(668, 1010)), "Ruins", [], {}),
    ("R25", "Puente Sur", "road", ("T", "R23", (-3028.0, 560.0)), "Factories S", [(-3700, 570), (-4080, 560)], {}),
    ("R26", "Ruta del Oasis", "track", ("T", "R6", at(1318, 1115)), "Junkyard W", [at(1420, 1150), at(1462, 1215), at(1580, 1215)], {}),
    ("R27", "Sendero del Lago", "track", ("T", "R16", at(1085, 396)), "Lake N", [at(1050, 260)], {}),
]
METRO = {"half": 22.0, "high": 24.0, "rail": -46.0, "from": ((c[0] + 560, c[1] + 520), 180, z - 46), "grade": 0.05, "radius": 420, "to": ((4200.0, 3360.0), 270, 102.0), "cover": 12.0,
         "via": [(-1750.0, 1200.0), (100.0, 1560.0), (1500.0, 1850.0)], "joins": ("A1", (2535.0, 2257.0))}  # From there it goes under the highway, that climbs to the plateau: anywhere else it would come out of the ground.

# Ground kept beside the roads. "stop" are the ones of tools/roads: petrol stations, a motel... "house" the loose houses of tools/hamlets.
# name: (road, how far along it (0 to 1), which side (1 right, -1 left, 0 whatever is flatter), half its size (along the road, away from it))
STOPS = {
    "Gasolinera de la Autopista": ("A1", 0.36, 0, (95, 60)), "Motel del Desierto": ("R7", 0.3, 0, (85, 60)), "Área de descanso": ("A1", 0.66, 0, (100, 55)),
    "Gasolinera de la Jungla": ("R20", 0.25, 0, (75, 50)), "Restaurante de Carretera": ("R5", 0.72, 0, (70, 50)), "Control de la Milicia": ("A2", 0.45, 0, (80, 55)),
    "Depósito de Quitanieves": ("R12", 0.42, 0, (75, 55)), "Parada de Camiones": ("R23", 0.22, 0, (95, 60)),
}
HOUSES = [("R4", 0.45), ("R10", 0.35), ("R16", 0.45), ("R16", 0.75), ("R3", 0.5), ("R22", 0.6), ("R8", 0.4), ("R9", 0.5), ("R6", 0.45), ("R6", 0.85), ("R25", 0.3), ("R23", 0.42), ("R11", 0.2), ("R14", 0.3)]


def ends_now():
    """The ends of the roads at the city since it grew."""
    return {"City " + n: (CUTS[k][0], CUTS[k][1], CITY["height"]) for n, k in (("E", "A1b"), ("N", "R3"), ("S", "R23"), ("SW", "R25"))}
