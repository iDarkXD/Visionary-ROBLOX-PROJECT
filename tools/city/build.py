"""The whole city. ONLY=police,fire: only those, over the streets."""

import importlib
import os

MODULES = ("police", "fire", "bank", "homes", "towers", "leisure", "metro", "viaduct", "civic", "services", "yards")


def build(k):
    import streets
    only = os.environ.get("ONLY")
    for name in (only.split(",") if only else MODULES):
        if name and name != "none":
            m = importlib.import_module(name)
            streets.HOLES += getattr(m, "HOLES", [])
            streets.CLEAR += getattr(m, "CLEAR", [])
            m.build(k)
    if os.environ.get("STREETS", "1") == "1":
        streets.build(k)
    import tidy
    tidy.tidy(k.store)
