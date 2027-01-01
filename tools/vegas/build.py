"""All of Lost Vegas, in one go."""

import importlib

MODULES = ("streets", "wheel", "crown", "reef", "comet", "theatre", "coyote", "bowling", "shops", "motel", "diner", "signs", "garage", "metro",
           "lights", "palm", "keep", "arena", "chapel", "station", "motors", "circuit", "fair", "coaster", "homes", "market", "clinic", "school",
           "mall", "flats", "drivein", "lagoon", "waterpark", "studio", "bridge", "airfield")


def build(k):
    for name in MODULES:
        importlib.import_module(name).build(k)
