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

# ------------------------------------------------------------------------------- What was added around it, on 2026-12-31
# iDark wanted housing estates in the south; the north and the east have a ball park, a drive-in, low shops and some houses. All of it is flat, at 0.

GROUNDS = {"S": (-660, -1170, 1030, -520), "E": (660, -520, 1030, 520), "N": (-660, 520, 740, 920)}
LANE = (16, 24)  # A street with houses.
OUTER = {
    "Southline Boulevard": ("x", -540, -660, 1030, STREET),
    "Northline Boulevard": ("x", 540, -660, 740, STREET),
    "Eastline Avenue": ("y", 680, -540, 540, STREET),
    "Union Street": ("y", 0, -1140, -540, STREET),
    "Union Street North": ("y", 0, 540, 920, STREET),
    "Meridian Avenue": ("x", 0, 680, 1030, AVENUE),
    "Harbor Way": ("x", -350, 680, 1000, STREET),
    "Hillside Drive": ("y", 1000, -1140, 0, LANE),
    "Willow Street": ("x", -732, -660, 0, LANE),  # It comes from the south bridge (R25 of tools/roads).
    "Laurel Street": ("x", -930, -660, 1000, LANE),
    "Canyon Road": ("x", -1140, -660, 1000, LANE),
    "Orchard Lane": ("y", -230, -1140, -540, LANE),
    "Quarry Road": ("y", 126, -1170, -1140, LANE),  # The way out of the south: there R23 of tools/roads begins.
    "Hillcrest Road": ("x", 740, -330, 350, LANE),
    "Olive Lane": ("y", -330, 540, 740, LANE),
    "Tower Lane": ("y", 350, 540, 740, LANE),
}
OUTER_BLOCKS = {  # With their pavements: up to the road
    "S1": (-660, -716, -246, -560), "S2": (-214, -716, -20, -560), "S3": (-660, -914, -246, -748), "S4": (-214, -914, -20, -748),
    "S5": (-660, -1124, -246, -946), "S6": (-214, -1124, -20, -946), "Palmas": (20, -914, 984, -560), "S8": (20, -1124, 984, -946),
    "Borde sur 1": (-660, -1170, 110, -1156), "Borde sur 2": (142, -1170, 1030, -1156), "Borde este": (1016, -1156, 1030, -560), "Borde este 2": (1016, -520, 1030, -28),
    "E1": (700, 28, 1030, 520), "E2": (700, -330, 984, -28), "E3": (700, -520, 984, -370),
    "N1": (-660, 560, -346, 920), "N2": (-314, 560, -20, 724), "N3": (-346, 756, -20, 920), "N4": (20, 560, 334, 724), "N5": (20, 756, 366, 920), "N6": (366, 560, 740, 920),
}
GREEN = ("S1", "S2", "S3", "S4", "S5", "S6", "Palmas", "N1", "N2", "N3", "N5")  # Those whose inside is a garden.
OUTER_ENTRIES = {  # These take the place of East, North and South, for tools/roads
    "East": ((1030, 0), (1, 0), 28), "North": ((0, 920), (0, 1), 20), "South": ((126, -1170), (0, -1), 16), "South West": ((-660, -732), (-1, 0), 16),
}
RAMP = [(660, 445), (695, 434), (728, 421), (762, 408), (794, 393), (826, 377), (857, 358), (887, 339), (916, 318), (945, 296), (973, 273), (1000, 250), (1030, 225)]  # Where
RAMP_HALF = 54  # the motorway comes down, that is of tools/roads: nothing is put there.
HOUSE_11 = (-434, -848, -344, -758)  # A loose house of tools/hamlets that was already there.
METRO_EXIT = (848, -1065, 26)  # Stairs of the tunnel to Las Vegas, of tools/roads.
METRO_SHAFT = [(845.8, -1050.0), (833.0, -1065.3), (849.8, -1079.5), (862.7, -1064.2)]  # Its hole, that is turned. Of way_out in tools/roads/metro.py.
