"""The measures of the city. One unit is one stud, X is east, Y is north, Z is up; the ground is 0 and the middle is where its two
main streets cross.

It is for the place City of tools/map/MapPlan.lua, whose flat ground has to grow to SIZE. In map space: x = City.at.X + X, z = City.at.Y - Y.
"""

SIZE = (1320, 1040)
X, Y = 660, 520

# Half of the road, and from the middle of the street to the fronts of the buildings. A lane is 14 wide, for two cars to pass.
AVENUE = (28, 40)
STREET = (20, 30)
KERB = 0.6  # Height of the pavements, and of the ground floors.

# axis along which it runs, where, from, to, measures
STREETS = {
    "Meridian Avenue": ("x", 0, -X, X, AVENUE),
    "Union Street": ("y", 0, -Y, Y, STREET),
    "Palm Drive": ("y", -440, -350, 350, STREET),
    "Sunset Row": ("x", 350, -X, X, STREET),
    "Harbor Way": ("x", -350, -X, X, STREET),
    "Eastgate Road": ("y", 560, -350, 350, STREET),
    "Olive Street": ("y", -220, -350, 0, STREET),
    "Tower Street": ("y", 290, -350, 350, STREET),
}
# Where the roads of outside arrive: point and the direction in which one leaves
ENTRIES = {
    "East": ((X, 0), (1, 0), 28), "West": ((-X, 0), (-1, 0), 28), "North": ((0, Y), (0, 1), 20), "South": ((0, -Y), (0, -1), 20),
}

# Blocks between the streets: x0, y0, x1, y1
BLOCKS = {
    "N1": (-410, 40, -30, 320), "N2": (30, 40, 260, 320), "N3": (320, 40, 530, 320),
    "S1": (-410, -320, -250, -40), "S2": (-190, -320, -30, -40), "S3": (30, -320, 260, -40), "S4": (320, -320, 530, -40),
    "NW": (-650, 380, -30, 510), "NE": (30, 380, 650, 510), "SW": (-650, -510, -30, -380), "SE": (30, -510, 650, -380),
    "W1": (-650, 40, -470, 320), "W2": (-650, -320, -470, -40), "E1": (590, 40, 650, 320), "E2": (590, -320, 650, -40),
}

# The metro goes under Meridian Avenue from the west and turns to the south under Eastgate Road.
RAIL = -46  # Top of the rails.
TUNNEL = (22, 24)  # Half of its width, that has two tracks, and its height over the rails.
STATIONS = {"Palm Drive": (-330, 0), "Union Plaza": (62, 0), "Eastgate": (360, 0)}
BEND = 110
JUNCTION = (560, -Y)  # There the tunnel to Las Vegas begins, towards the south.

# The raised motorway: along the north, over Union Street, where a piece of it fell.
VIADUCT = {"y": 445, "deck": 36, "half": 36, "fallen": (-70, 60), "ramp": (300, 540)}
