"""The measures of the coliseum. One unit is one stud, X is east, Y is north, Z is up; the middle of the field is 0, 0, 0.

It is for the place Coliseum of tools/map/MapPlan.lua: flat ground of 260 of radius, on the plains at the east of the town.
Who comes from the town gets to the west gate. To change the building, change this; the obstacles of the field are in arena.py.
"""

import math

BAYS = 80  # Arches of each floor, as that of Rome.
STEP = 360 / BAYS
FLOOR = 0.6  # Of the ground floor, over the sand and the ground outside.

# Radii, from the sand outwards
FIELD = 110  # The sand.
PODIUM = 113  # The wall around it.
LOWER = 122  # The first seat of the lower stands.
WALK = 150  # The walk between the two stands.
UPPER = 160  # The wall that holds the upper ones.
TOP = 192  # The walk over them.
HALL = 195  # The galleries behind the stands: their inner wall,
FRONT = 209  # and their outer one,
OUT = 214  # that is the front of the building.
PLINTH = 220
SQUARE = 246  # The paving around.

# Heights
STOREY = 26
TERRACE = 12  # Behind the wall of the sand.
RISE, DEEP = 2, 4  # Of a row of seats.
ROWS_LOW = 7  # 14, 16 ... 26
BALTEUS = 36  # The top of the wall of the upper stands.
ROWS_HIGH = 8  # 38, 40 ... 52
WALK_Z, TOP_Z = 26, 52  # The walk between the stands and that over them, as high as the floors of the galleries.
ATTIC = 22
SHIELD = 60  # How high the barrier that is not seen goes over the glass around the field.
HIGH = 3 * STOREY + ATTIC
# All of it stands on FLOOR.

# By bay, counted from the east and counterclockwise. A bay has its middle at bay * STEP degrees.
EAST, NORTH, WEST, SOUTH = 0, 20, 40, 60


def mirrored(*bays):
    """The same in the four quarters."""
    return sorted({b % BAYS for q in bays for b in (q, 40 - q, 40 + q, 80 - q)})


STAIRS = [20.25, 69.75, 110.25, 159.75, 200.25, 249.75, 290.25, 339.75]  # Degrees: from the ground to the second floor.
FALLEN_STAIRS = 110.25  # This one is in the part that fell.
CORRIDORS = mirrored(2, 8, 12, 18)  # From the second floor to the walk between the stands.
CLIMBS = [9, 49, 69]  # First of the three bays of each flight from the second floor to the third.
AISLES_LOW = CORRIDORS
AISLES_HIGH = sorted(set(CORRIDORS + mirrored(5, 15)))
SIDE_STAIRS = mirrored(5, 15)  # From the walk up to the first row of the upper stands.

# How many floors of the front are left at each bay: the wave of the power plant, that is at the west and north-west, took down
# this side. Elsewhere, 4: three with arches and the attic.
# And the years after it took pieces of the rest, that are the gaps in its crown.
LEFT = {7: 3, 8: 3, 17: 3, 18: 3, 19: 3, 20: 2, 21: 2, 22: 1, 23: 0, 24: 0, 25: 0, 26: 0, 27: 0, 28: 0, 29: 0, 30: 0, 31: 1, 32: 1, 33: 2, 34: 3, 35: 3,
        43: 3, 44: 2, 45: 3, 50: 3, 51: 3, 57: 3, 58: 3, 62: 3, 63: 2, 64: 2, 65: 2, 66: 3, 71: 3, 72: 3, 73: 3}
FIRES = {18: 2, 34: 2, 44: 1, 58: 1, 64: 2, 8: 1, 73: 1}  # Where it burnt, and to how many bays at each side.


def left(bay):
    return LEFT.get(bay % BAYS, 4)


def burnt(bay):
    return any(abs((bay - f + 40) % 80 - 40) <= n for f, n in FIRES.items())


def near_blast(bay):
    """1 in the middle of what fell, 0 far from it."""
    d = abs((bay - 27 + 40) % 80 - 40)
    return max(0.0, 1 - max(0, d - 4) / 14)


def angle(bay):
    return bay * STEP


def polar(r, degrees):
    a = math.radians(degrees)
    return r * math.cos(a), r * math.sin(a)
