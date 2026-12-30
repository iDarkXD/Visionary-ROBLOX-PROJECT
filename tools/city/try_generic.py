import generic as G
def build(k):
    G.flats(k, "Pisos A", 0, 0, 0, 84, 66, (14, 12, 12, 12, 12), "brick_red", "brick", 3, 2, ("store", "shop"), (("corner", "NE", 2, 20, 26), ("fire", "S", 2, 15)))
    G.flats(k, "Pisos B", 110, 0, 0, 100, 64, (13, 12, 12, 12), "stucco_rose", "stucco", 4, 3, ("cafe", "shop"), (("hole", "S", 70, 2, 9),), 0.2, "PALMVIEW APARTMENTS")
    G.offices(k, "Oficinas A", 240, 0, 0, 96, 78, (17,) + (13,) * 7, "office_wall", "office", 5, (("corner", "SE", 5, 26),), "HALCYON INSURANCE")
