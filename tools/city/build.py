"""The whole city. ONLY=police,fire: only those, over the streets."""

import importlib
import os
import sys

MODULES = ("police", "fire", "bank", "homes", "towers", "leisure", "metro", "viaduct", "civic", "services", "yards", "suburbs", "borders")


def build(k):
    import streets
    only = os.environ.get("ONLY")
    for name in (only.split(",") if only else MODULES):
        if name and name != "none":
            m = importlib.import_module(name)
            streets.HOLES += getattr(m, "HOLES", [])
            streets.CLEAR += getattr(m, "CLEAR", [])
            m.build(k)
    which = os.environ.get("STREETS", "1")
    if which in "1c":
        streets.build(k)
    if which in "1o":  # o: only those of what was added around
        import outskirts
        gates = [g for n in ("suburbs", "borders") for g in getattr(sys.modules.get(n), "GATES", ())]
        outskirts.build(k, gates)
    import tidy
    tidy.tidy(k.store)
