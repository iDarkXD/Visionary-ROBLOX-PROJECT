"""Where things are. The middle of the quarry of the map (Plan.PLACES.Quarry) is (0, 0, 0): X east, Y north, Z up, in studs.

The pit is that of the map (quarryDepth in tools/map/MapGround.lua): 240 of radius, 80 deep, five steps, way down from the
east; and what stood there keeps its place: the crane and the office by the way, the shed and the container at the bottom.
"""

import math

from field import Way

RIM, DEEP, FLOOR, STEPS = 240.0, 80.0, 64.0, 5
RISE = DEEP / STEPS
SLOPE = 5.2  # How much a face leans, from its foot to its edge.
HALF = 12.5  # Of the haul road.
EDGE = 300.0  # What is drawn here ends there, level with the land.

# ------------------------------------------------------------------------------- The haul road


def _haul():
    points = [(345, 2, 0), (300, 0, 0), (262, -2, -0.6)]
    first, last = -12, -158
    for i in range(24):
        t = i / 23
        a = math.radians(first + (last - first) * t)
        z = -5 - (DEEP - 5) * t
        r = RIM - (RIM - FLOOR) * (-z / DEEP) + 3
        points.append((math.cos(a) * r, math.sin(a) * r, z))
    points += [(-46, -27, -DEEP), (-18, -30, -DEEP)]
    return points


HAUL = Way(_haul())

# ------------------------------------------------------------------------------- The mine

L1, L2, L3 = -DEEP, -140.0, -208.0
PORTAL = (-76.0, 18.0)  # Where the front of the entrance is. It looks to the east.

# name: points, half its width, height, how rough
WAYS = {
    "Principal": ([(-60, 18, L1), (-110, 18, L1), (-160, 20, L1), (-190, 20, L1)], 8.0, 14.0),
    "Norte": ([(-190, 30, L1), (-194, 62, L1), (-190, 92, L1), (-168, 128, L1), (-136, 154, L1), (-122, 162, L1)], 6.6, 12.5),
    "Hierro": ([(-190, 92, L1), (-222, 116, L1), (-262, 136, L1), (-300, 160, L1)], 6.6, 12.5),
    "Oeste": ([(-200, 20, L1), (-240, 16, L1), (-285, 22, L1), (-320, 24, L1)], 7.4, 13.5),
    "Ronda": ([(-300, 160, L1), (-336, 122, L1), (-350, 80, L1), (-346, 50, L1), (-334, 24, L1)], 6.0, 12.0),
    "Sur": ([(-190, 10, L1), (-186, -30, L1), (-176, -66, L1), (-150, -96, L1), (-130, -110, L1)], 6.6, 12.5),
    "Azufre": ([(-178, -62, L1), (-212, -86, L1), (-256, -106, L1)], 6.2, 12.0),
    "Rampa": ([(-262, -108, L1), (-300, -118, L1 - 5), (-350, -126, -96), (-396, -98, -108), (-412, -44, -121), (-398, 4, -132), (-362, 24, L2), (-330, 24, L2)], 7.4, 13.0),
    "Fondo": ([(-320, 24, L2), (-290, 22, L2), (-260, 28, L2), (-230, 30, L2)], 7.0, 13.0),
    "Plomo": ([(-292, 22, L2), (-290, -8, L2), (-276, -40, L2)], 6.0, 12.0),
    "Cuarzo": ([(-320, 30, L2), (-324, 66, L2), (-336, 104, L2)], 5.6, 11.5),
    "Oro": ([(-172, 48, L2), (-152, 74, L2), (-136, 100, L2)], 5.4, 11.0),
    "Sellada": ([(-172, 10, L2), (-150, -18, L2), (-134, -48, L2)], 6.0, 12.0),
    "Derrumbe": ([(-276, -40, L2), (-240, -60, L2), (-206, -68, L2), (-190, -90, L2), (-188, -122, L2), (-180, -146, L2)], 5.4, 11.0),
    # The second part of the mine: to the west, to the north and to the south
    "Poniente": ([(-330, 20, L1), (-380, 12, L1), (-430, 20, L1), (-478, 26, L1)], 7.0, 13.0),
    "SalitreW": ([(-474, 40, L1), (-458, 80, L1), (-452, 118, L1)], 6.0, 12.0),
    "SalW": ([(-490, 36, L1), (-524, 72, L1), (-544, 100, L1)], 7.0, 13.0),
    "EstanoW": ([(-494, 18, L1), (-530, -6, L1), (-556, -30, L1)], 6.0, 12.0),
    "BauxitaW": ([(-478, 12, L1), (-484, -36, L1), (-487, -80, L1)], 6.2, 12.0),
    "ZincW": ([(-305, 176, L1), (-318, 214, L1), (-318, 252, L1)], 6.2, 12.0),
    "ViejaN": ([(-124, 176, L1), (-138, 214, L1), (-166, 252, L1)], 5.6, 11.5),
    "Alta": ([(-306, 266, L1), (-250, 277, L1), (-184, 264, L1)], 5.4, 11.0),
    "ViejaS": ([(-126, -130, L1), (-150, -176, L1), (-196, -204, L1)], 5.8, 11.5),
    "Baja": ([(-262, -120, L1), (-264, -164, L1), (-218, -206, L1)], 5.4, 11.0),
    "PlataW": ([(-338, 128, L2), (-332, 168, L2), (-306, 206, L2)], 5.6, 11.5),
    "Contacto": ([(-288, 216, L2), (-240, 232, L2), (-188, 208, L2)], 5.4, 11.0),
    "AmatistaW": ([(-135, 116, L2), (-146, 156, L2), (-172, 192, L2)], 5.4, 11.0),
    "LitioW": ([(-350, 118, L2), (-400, 112, L2), (-452, 122, L2)], 5.6, 11.5),
    "CobaltoW": ([(-275, -54, L2), (-290, -98, L2), (-326, -140, L2)], 5.8, 11.5),
    "Hermana": ([(-322, -152, L2), (-262, -178, L2), (-190, -162, L2)], 5.4, 11.0),
    # The deep level
    "Honda": ([(-338, -148, L2), (-362, -152, L2 - 2), (-412, -152, -153), (-472, -122, -172), (-512, -72, -190), (-498, -26, -204), (-480, 6, L3)], 7.0, 13.0),
    "Levante": ([(-396, 30, L3), (-352, 20, L3), (-322, -8, L3)], 6.4, 12.5),
    "EsmeraldaW": ([(-352, 20, L3), (-350, 66, L3), (-320, 124, L3)], 5.6, 11.5),
    "Refugio": ([(-312, -20, L3), (-276, -10, L3), (-242, 32, L3)], 5.8, 11.5),
    "RubiW": ([(-484, 52, L3), (-524, 82, L3), (-552, 104, L3)], 5.4, 11.0),
    "DiamanteW": ([(-490, 34, L3), (-546, 16, L3), (-580, -18, L3), (-580, -54, L3)], 5.4, 11.0),
    # The third part: more coal and more iron, and what is under the pit
    "MantoW": ([(-112, 182, L1), (-98, 208, L1), (-82, 240, L1)], 6.0, 12.0),
    "TajoW": ([(-324, 178, L1), (-356, 200, L1), (-392, 224, L1)], 6.4, 12.5),
    "TajoS": ([(-438, 214, L1), (-452, 180, L1), (-452, 142, L1)], 5.8, 11.5),
    "TallerW": ([(-500, 28, L1), (-560, 34, L1), (-624, 38, L1)], 6.8, 12.5),
    "FrenteN": ([(-646, 18, L1), (-652, -16, L1), (-644, -52, L1)], 6.0, 12.0),
    "BombasW": ([(-162, 27, L2), (-110, 34, L2), (-54, 30, L2)], 6.4, 12.0),
    "HierroH": ([(-6, 38, L2), (30, 50, L2), (68, 64, L2)], 6.0, 12.0),
    "CarbonH": ([(-16, 10, L2), (8, -24, L2), (38, -52, L2)], 6.0, 12.0),
    "Vuelta": ([(104, 52, L2), (114, 0, L2), (82, -48, L2)], 5.6, 11.5),
    "LagunaW": ([(-218, 42, L3), (-176, 54, L3), (-134, 72, L3), (-98, 76, L3)], 5.8, 11.5),
    "MadreW": ([(-98, 76, L3), (-40, 74, L3), (18, 52, L3), (68, 20, L3)], 5.8, 11.5),
    "Orilla": ([(-98, 76, L3), (-90, 54, L3), (-84, 28, L3)], 5.6, 11.0),
    "Sifon": ([(-60, -44, -223.5), (-44, -70, -224.5), (-66, -90, -224.5), (-60, -110, -222.5)], 4.8, 8.0),
    "Escala": ([(-306, 142, L3), (-338, 158, L3), (-368, 158, L3), (-374, 138, L3), (-359, 131.5, L3)], 5.0, 10.5),
}
# name: middle, radii (x, y), height
ROOMS = {
    "Distribuidor": ((-192, 20, L1), (36, 26), 24),
    "Carbon": ((-120, 166, L1), (28, 22), 19),
    "Hierro": ((-304, 164, L1), (30, 25), 21),
    "Cobre": ((-122, -118, L1), (28, 24), 20),
    "Azufre": ((-262, -110, L1), (25, 21), 18),
    "Pozo": ((-320, 24, L1), (24, 21), 26),
    "PozoFondo": ((-320, 24, L2), (22, 19), 19),
    "Plomo": ((-274, -46, L2), (24, 21), 18),
    "Cuarzo": ((-340, 116, L2), (27, 25), 24),
    "Catedral": ((-204, 30, L2), (52, 40), 40),
    "Oro": ((-132, 108, L2), (22, 20), 17),
    "Uranio": ((-128, -56, L2), (25, 21), 20),
    "Cruce": ((-478, 26, L1), (30, 25), 22),
    "Salitre": ((-452, 128, L1), (24, 21), 18),
    "Sal": ((-558, 118, L1), (37, 31), 27),
    "Estano": ((-562, -40, L1), (26, 23), 19),
    "Bauxita": ((-488, -94, L1), (27, 23), 19),
    "Zinc": ((-318, 264, L1), (26, 23), 19),
    "Vieja": ((-174, 262, L1), (24, 20), 17),
    "Polvorin": ((-206, -208, L1), (23, 20), 16),
    "Plata": ((-298, 216, L2), (25, 22), 18),
    "Amatista": ((-178, 204, L2), (27, 24), 22),
    "Litio": ((-462, 124, L2), (25, 22), 18),
    "Cobalto": ((-334, -148, L2), (25, 21), 18),
    "Obsidiana": ((-176, -160, L2), (28, 24), 21),
    "Cristales": ((-440, 30, L3), (62, 46), 46),
    "Titanio": ((-314, -22, L3), (27, 23), 20),
    "Esmeralda": ((-312, 136, L3), (25, 22), 19),
    "Refugio": ((-236, 42, L3), (25, 21), 18),
    "Rubi": ((-558, 108, L3), (25, 22), 19),
    "Diamante": ((-580, -66, L3), (27, 23), 22),
    "Manto": ((-64, 264, L1), (44, 32), 17),
    "Tajo": ((-424, 238, L1), (40, 31), 27),
    "Taller": ((-650, 38, L1), (34, 25), 20),
    "Frente": ((-640, -72, L1), (30, 24), 18),
    "Bombas": ((-30, 28, L2), (30, 24), 18),
    "HierroHondo": ((94, 74, L2), (32, 26), 22),
    "CarbonHondo": ((58, -68, L2), (32, 26), 18),
    "Laguna": ((-78, -14, L3), (64, 48), 40),
    "Gruta": ((-62, -130, L3), (30, 26), 24),
    "Madre": ((94, 12, L3), (31, 26), 25),
}
PILLARS = {"Sal": ((-10, 8, 4.6), (12, -6, 5.2), (-8, -15, 3.8), (16, 14, 4.0)), "Manto": ((-17, 9, 5.0), (13, -9, 5.4), (-12, -15, 4.0), (22, 12, 4.4)), "Laguna": ((-36, -8, 4.4), (30, 4, 5.0), (-12, -27, 3.6))}  # Of the room of the salt: where they are from its middle, and how thick.
ESCAPE = (-353.0, 131.5, 3.1)  # The well of the other ladder: from the emeralds up to the quartz.
SHAFT = (-320, 38, 6.5)  # Middle and half its side: from the roof of the upper station to the lower one.
LADDER = (-310.2, 37.0, 3.1)  # The well of the ladder, beside that of the cage.
LAKE = ((-184, 22), (24, 21), -143.0)  # Middle, radii, height of its water.
WATER = -211.0  # That of the deep level, the same at both ends of its tunnel.
# Room: towards where its beach is (y), how far from its middle, how deep its water, and from where to where the bed goes down.
SHORES = {"Laguna": (1, 26, 16.0, 10, -40), "Gruta": (-1, 1, 15.0, 8, -24)}

# Which mineral each room has, and how much.
VEINS = {
    "Carbon": "Coal", "Hierro": "Iron", "Cobre": "Copper", "Azufre": "Sulfur", "Plomo": "Lead", "Cuarzo": "Quartz", "Oro": "Gold", "Uranio": "Uranium",
    "Salitre": "Saltpeter", "Sal": "Salt", "Estano": "Tin", "Bauxita": "Bauxite", "Zinc": "Zinc", "Plata": "Silver", "Amatista": "Amethyst", "Litio": "Lithium", "Cobalto": "Cobalt", "Obsidiana": "Obsidian",
    "Titanio": "Titanium", "Esmeralda": "Emerald", "Rubi": "Ruby", "Diamante": "Diamond",
    "Manto": "Coal", "Tajo": "Iron", "Frente": "Coal", "HierroHondo": "Iron", "CarbonHondo": "Coal", "Madre": "Gold",
}
# How many of them there are in its room: on the wall, and on the floor under those. The rarer, the fewer; the rest of the room is bare rock.
AMOUNT = {
    "Coal": (3, 2), "Iron": (3, 2), "Copper": (3, 2), "Salt": (3, 2), "Tin": (3, 2), "Sulfur": (3, 1), "Lead": (3, 1), "Saltpeter": (3, 1), "Zinc": (3, 1), "Bauxite": (3, 1),
    "Quartz": (2, 1), "Lithium": (2, 1), "Silver": (2, 1), "Cobalt": (2, 1), "Obsidian": (2, 1), "Gold": (2, 1), "Amethyst": (2, 1), "Titanium": (2, 1), "Emerald": (2, 1), "Uranium": (1, 1), "Ruby": (1, 1), "Diamond": (1, 1),
}
# What has to be mined to go on. name: gallery, how far along it, what it is made of, blows of the pick, and from which side one comes (1: along the gallery).
# Fall: the roof came down. Wall: rock that nobody opened. Boards: it was closed on purpose. Any other: a wall of that mineral.
BLOCKS = {
    "Poniente": ("Poniente", 44, "Fall", 12, 1),
    "Sal": ("SalW", 38, "Salt", 10, 1),
    "Estano": ("EstanoW", 38, "Wall", 12, 1),
    "Zinc": ("ZincW", 34, "Fall", 12, 1),
    "Vieja": ("ViejaN", 40, "Boards", 8, 1),
    "Polvorin": ("ViejaS", 44, "Boards", 8, 1),
    "Azufre": ("Baja", 40, "Fall", 12, 1),
    "Oro": ("Oro", 24, "Wall", 16, 1),
    "Amatista": ("AmatistaW", 48, "Wall", 16, 1),
    "Plata": ("PlataW", 48, "Fall", 16, 1),
    "Litio": ("LitioW", 52, "Quartz", 14, 1),
    "Obsidiana": ("Derrumbe", 78, "Fall", 16, 1),
    "Cobalto": ("CobaltoW", 44, "Wall", 16, 1),
    "Honda": ("Honda", 40, "Fall", 24, 1),
    "Titanio": ("Levante", 64, "Wall", 24, 1),
    "Esmeralda": ("Escala", 52, "Emerald", 24, -1),
    "Rubi": ("RubiW", 44, "Wall", 28, 1),
    "Diamante": ("DiamanteW", 84, "Obsidian", 36, 1),
    "Manto": ("MantoW", 32, "Coal", 10, 1),
    "Tajo": ("TajoW", 38, "Iron", 12, 1),
    "Salitre": ("TajoS", 38, "Fall", 12, 1),
    "Taller": ("TallerW", 62, "Fall", 12, 1),
    "Frente": ("FrenteN", 36, "Boards", 8, 1),
    "Bombas": ("BombasW", 54, "Fall", 16, 1),
    "Hierro": ("HierroH", 38, "Iron", 16, 1),
    "Vuelta": ("Vuelta", 54, "Wall", 16, 1),
    "Laguna": ("LagunaW", 50, "Wall", 28, 1),
    "Madre": ("MadreW", 52, "Gold", 40, 1),
}

# ------------------------------------------------------------------------------- The bottom of the pit

SHED = (-20, 18, 32, 26, 15)  # Of the map, turned for the rails of the mine to go through it: middle, length, width, height.
SUMP = (30, -40, 14)  # The puddle where the water of the pit goes: middle and radius.
CONTAINER = (31, -14, 20)
CRUSHER = (11, 47, 0)  # And its turn.
TIP = 22  # Up to where the rails go, on x.
OFFICE = (285, 60, -70, 40, 30, 14)  # Middle, turn, length, width, height: as in the map.
CRANE = (270, -60, 20)
STAIRS = 44  # In which direction, from the middle, are the steps of steel (degrees from the east).
# Where a train starts to go away from the straight line of the hub.
RAILS = {
    "Principal": ([(TIP, 18, L1), (-20, 18, L1), (-110, 18, L1), (-160, 20, L1), (-200, 20, L1), (-240, 16, L1), (-285, 22, L1), (-306, 24, L1)], 0),
    "Norte": ([(-150, 19.4, L1), (-168, 20.5, L1), (-184, 28, L1), (-192, 46, L1), (-193, 66, L1), (-189, 92, L1), (-168, 128, L1), (-136, 154, L1), (-124, 162, L1)], 16),
    "Hierro": ([(-193, 66, L1), (-190, 86, L1), (-202, 102, L1), (-222, 116, L1), (-262, 136, L1), (-296, 158, L1)], 14),
    "Sur": ([(-150, 19.4, L1), (-168, 19.0, L1), (-184, 10, L1), (-189, -8, L1), (-186, -30, L1), (-176, -66, L1), (-150, -96, L1), (-131, -110, L1)], 16),
    "Poniente": ([(-352, 16.6, L1), (-380, 12, L1), (-430, 20, L1), (-462, 22, L1), (-484, 30, L1), (-502, 48, L1), (-524, 72, L1), (-541, 96, L1)], 0),
    "Levante": ([(-420, 33, L3), (-396, 30, L3), (-368, 25, L3), (-346, 14, L3), (-326, -6, L3), (-308, -20, L3), (-276, -10, L3), (-254, 16, L3)], 0),
    "Taller": ([(-592, 36, L1), (-624, 38, L1), (-676, 38, L1)], 0),
    "Bombas": ([(-84, 32.6, L2), (-54, 30, L2), (-30, 30, L2), (-6, 38, L2), (30, 50, L2), (68, 64, L2), (84, 70, L2)], 0),
    "Fondo": ([(-306, 23, L2), (-290, 22, L2), (-262, 27.4, L2), (-247.5, 29.4, L2)], 0),
}
