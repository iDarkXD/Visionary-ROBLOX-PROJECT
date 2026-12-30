"""Everything of the roads. ONLY=ways,spans,sides,stops,traffic,metro: only those."""

import importlib
import os

MODULES = ("stops", "ways", "spans", "sides", "traffic", "metro")


def build(k):
    import metro
    import net
    import sides
    import vehicles2

    vehicles2.props(k.store)
    for v in net.net().data["lots"].values():  # Taken before anything is put beside the roads.
        sides.BUSY.append((v["at"][0], -v["at"][1], max(v["half"]) + 4))
    metro.doors()
    only = os.environ.get("ONLY")
    for name in only.split(",") if only else MODULES:
        importlib.import_module(name).build(k)
