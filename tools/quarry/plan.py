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

L1, L2 = -DEEP, -140.0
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
    "Derrumbe": ([(-276, -40, L2), (-240, -60, L2), (-204, -68, L2), (-182, -66, L2)], 5.2, 11.0),  # It ends where the roof fell.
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
}
SHAFT = (-320, 38, 6.5)  # Middle and half its side: from the roof of the upper station to the lower one.
LADDER = (-310.2, 37.0, 3.1)  # The well of the ladder, beside that of the cage.
LAKE = ((-184, 22), (24, 21), -143.0)  # Middle, radii, height of its water.

# Which mineral each room has, and how much.
VEINS = {
    "Carbon": "Coal", "Hierro": "Iron", "Cobre": "Copper", "Azufre": "Sulfur", "Plomo": "Lead", "Cuarzo": "Quartz", "Oro": "Gold", "Uranio": "Uranium",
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
    "Fondo": ([(-306, 23, L2), (-290, 22, L2), (-262, 27.4, L2), (-247.5, 29.4, L2)], 0),
}
