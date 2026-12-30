"""Compares the room that each piece of furniture says it takes (furnish.PIECES) with what it is."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np
import base, furnish as F, kit, nature, ruin, skin

store = kit.Store()
base.library(store)
skin.leaves(store); F.props(store); nature.props(store); ruin.props(store)
def box(p):
    if p["colliders"]:
        q = []
        for c, r, s in p["colliders"]:
            e = np.abs(np.asarray(r)) @ (np.asarray(s) / 2)
            q += [np.asarray(c) - e, np.asarray(c) + e]
        q = np.array(q)
        return q.min(0), q.max(0)
for n, (w, d, h, mid) in F.PIECES.items():
    if n not in store.props:
        print("MISSING", n); continue
    b = box(store.props[n])
    if not b: continue
    lo, hi = b
    y0, y1 = (-d / 2, d / 2) if mid else (-d, 0)
    off = max(-w / 2 - lo[0], hi[0] - w / 2, y0 - lo[1], hi[1] - y1)
    if off > 0.12:
        print(f"{n:16s} says w{w} d{d} mid{mid}: x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f}")
for n in ("WallMedkit", "Sandbags", "Barrel", "BarrelRust", "Tyres", "Generator", "LakeBoat"):
    b = box(store.props[n]); print(n, b and [np.round(v, 2).tolist() for v in b])
