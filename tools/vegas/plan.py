"""The measures of Lost Vegas. One unit is one stud, X is east, Y is north, Z is up; the ground is 0.

It is on the plateau of the south east of the map, that has to be levelled for it: in map space (tools/map/MapPlan.lua) x = AT[0] + X, z = AT[1] - Y and
the ground is HEIGHT. It takes the place of the Outpost, and fills the valley between the two plateaus of that height.
There is no gambling in it, nor anything that looks like it: it is a city of hotels, theatres and arcades (iDark, 2026-12-29). Nor alcohol.
"""

AT, HEIGHT = (4600, 3360), 148
X, Y = 520, 300  # Half of the flat ground of the first city, that is around AT.
GROUND = (-520, -674, 940, 300)  # All of it, with what was added to the east and to the south: 1460 x 974.
MARGIN = 130  # What the ground takes to go down around.
NAME = "LOST VEGAS"

KERB = 0.6  # Height of the pavements and of the ground floors.
ROAD, WALK = 31, 47  # From the middle of Comet Boulevard to its kerb, and to the fronts.
SIDE, SIDE_WALK = 16, 28  # The same of the other streets.
LANE = 12  # Half of the road around, that has no pavement on its outer side.

BOULEVARD = "Comet Boulevard"  # Along y = 0
STREETS = {"Dune Street": -290, "Lantern Street": 150}  # Along x = this, from the south lane to the north one.
RIM_Y, RIM_X = 274, 502  # Middle of the lane around.
CIRCLE, ISLAND = 62, 30  # Of the roundabout of the wheel, in its middle at (HUB, 0).
HUB = 430

# Where the roads of outside arrive: point, direction in which one leaves, half of the road
ENTRIES = {"West": ((-X, 0), (-1, 0), 41), "North": ((150, Y), (0, 1), 16)}
RAIL = -46  # Top of the rails of the metro, under the boulevard.
TUNNEL = (21, 22.3)  # Of its section inside, over the rails: half and height. A walkway at each side, 3.3 over the rails, goes on in the platforms.
JUNCTION = -400  # x where the tunnel from the main city ends and the station begins.
STATION = (-400, -170)

# The city that was added: the lane around goes on to the east and to the south, and the old one is now a street like the others.
FAR_X, FAR_Y = 922, -656  # Middle of the lane around in the east and in the south.
ENCORE = 684  # x of the street that goes around the arena, where the boulevard ends.
JUNIPER, SAGE = -76, -465  # x of the street between the houses and the fair, and y of the one through the houses.
SMALL = 5  # Pavement of these.
ZONES = {  # What each piece of ground is made of: x0, y0, x1, y1, material.
    "Norte de la avenida": (514, 47, 672, 262, "asphalt"), "Sur de la avenida": (514, -262, 672, -47, "asphalt"), "Plaza de la arena": (696, -262, 910, 262, "sidewalk_red"),
    "Casas oeste": (-504, -644, -306, -286, "sand"), "Casas este": (-274, -644, -88, -286, "sand"), "Feria": (-64, -644, 490, -286, "sand"), "Circuito": (514, -644, 910, -286, "asphalt"),
}

# Where each building is: its south west corner if it looks to the south, and how much it is turned (it looks to -y before that). See the module of each one.
LOTS = {
    "motel": (-508, 52, 190, 206), "gas": (-508, -140, 88, 90), "diner": (-408, -128, 86, 76), "signs": (-508, -258, 186, 106),
    "comet": (-258, 50, 204, 206), "theatre": (-40, 50, 158, 206), "coyote": (-258, -258, 148, 208), "bowling": (-98, -258, 118, 208), "shops": (30, -258, 88, 208),
    "crown": (182, 118, 290, 140), "reef": (182, -258, 190, 208), "garage": (384, -258, 104, 176),
    "palm": (526, 48, 140, 210), "keep": (526, -258, 140, 210), "arena": (704, -126, 204, 252), "chapel": (704, 134, 204, 124), "station": (704, -258, 204, 124),
    "motors": (520, -402, 386, 110), "circuit": (518, -640, 388, 230), "fair": (-58, -640, 544, 346),
    "homes": (-502, -640, 188, 348), "market": (-266, -453, 173, 160), "clinic": (-266, -640, 173, 163), "school": (-502, -640, 188, 163),
}


def to_map(x, y, z=0):
    return AT[0] + x, HEIGHT + z, AT[1] - y

# What goes under the ground: x0, y0, x1, y1 of each hole. The land has to be open there.
STAIRS = [(x0, e, d) for e in (1, -1) for x0, d in ((-330, -1), (-255, 1))]  # Of the metro: x where one goes in, side of the boulevard, direction down.
STAIR_Y, STAIR_RUN, STAIR_OPEN = (34.5, 43.5), 28, 19.5
POOLS = [(-435, 150, -389, 176), (278, -192, 356, -154), (198, -184, 250, -156)]
PITS = POOLS + [(min(x, x + d * STAIR_OPEN), min(e * a for a in STAIR_Y), max(x, x + d * STAIR_OPEN), max(e * a for a in STAIR_Y)) for x, e, d in STAIRS]
