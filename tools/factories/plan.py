"""The measures of the zone of the factories. One unit is one stud, X is east, Y is north, Z is up; the ground is 0.

It is on the west bank of the river, across from the city, between the water and the mountains. In map space: x = AT[0] + X, z = AT[1] - Y, and its
ground is at HEIGHT, that keeps it over the river. MapPlan.lua needs a new place: { at = AT, half = (270, 400), margin = 120, height = HEIGHT }.
"""

AT, HEIGHT = (-4220, -156), 19
X, Y = 270, 400

MAIN = (16, 26)  # Foundry Road, along x at y = 0: half of its road, and from its middle to the plots. It goes to the bridge.
MILL = (14, 24)  # Mill Street, along y at x = 0.
SIDE = (12, 20)  # Kiln Street and Cannery Street, along x at y = +-SIDE_AT.
SIDE_AT = 212
KERB = 0.45
RAIL = 35  # The line of the trains, along y, from the south.

# Plots: x0, y0, x1, y1
PLOTS = {
    "steel": (46, 26, 262, 192), "cement": (46, 232, 262, 392), "cars": (-262, 26, -24, 192), "arms": (-262, 232, -24, 392),
    "chemical": (46, -192, 262, -26), "cannery": (46, -392, 262, -232), "mill": (-262, -192, -24, -26), "sawmill": (-262, -392, -24, -232),
}
# Where the roads of outside arrive: the point, the direction in which one leaves and half of the road
ENTRIES = {"East": ((X, 0), (1, 0), 16), "West": ((-X, 0), (-1, 0), 16), "South": ((0, -Y), (0, -1), 14)}
WHARF = (270, 60, 306, 220)  # Over the river, on piles.
WATER = -4  # The water by the wharf.
