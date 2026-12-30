"""The measures of the radio station. One unit is one stud, X is east, Y is north, Z is up; the ground is 0.

It is for the place RadioTower of tools/map/MapPlan.lua, in the snow of the north east. Who arrives comes from the south: there is the gate.
"""

X, Y = 180, 140  # Middle line of the outer wall.
WALL = 20
GATE = 17  # Half of its hole.
BREACH = (58, 78)  # Of the west wall, from y to y: what fell.

ANTENNA = (102, 66)
PAD = 31  # Half of its yard, that is fenced.
DECK = 152  # Height of the platform.
RESTS = (52, 102)  # And of the two where one rests.
TOP = 214  # Of the pole; its rod goes on.
HALF = 21  # Half of the platform.

MAIN = (-152, 36)  # South west corner of the main building,
W, D = 136, 70  # and its size.
STOREY = 16
FLOOR = 0.6
CLEAR = 13.6  # From a floor to its ceiling.
ROOF = FLOOR + 2 * STOREY

BARRACKS = ((-150, -62), (-106, -62), (-62, -62))  # Middle of each front, that looks to the north.
BARRACK = (36, 64)
GARAGE = (78, -64)  # Middle of its front, that looks to the north.
WORKSHOP = (149, -64)


def level(n):
    return FLOOR + (n - 1) * STOREY
