"""Vehicles that the roads add to those of the base and the plant: lorries with their trailers (the same as in the factories), a tanker, motorbikes,
caravans, and what is left of the ones that burnt or have rusted since then.
"""

import math
from collections import defaultdict

import numpy as np

import base
import kit
import mats
import shapes


def lorry(store):
    """A tractor with its trailer, that is another prop. Tractor: 18 long; its plate is at 0, 5.6, 4.6. Trailers: 44 long, their front at y = 0."""
    for i, mat in enumerate(("lorry_red", "lorry_blue", "lorry_white")):
        p = kit.prop(store, f"Tractor{i}")
        g = p.ghost()
        g.box("steel_dark", -2.0, -9, 2.2, 2.0, 10, 3.4)
        g.hexa(mat, [(-4.3, -9.6, 2), (4.3, -9.6, 2), (4.3, -2, 2), (-4.3, -2, 2)], [(-4.3, -9.4, 7.2), (4.3, -9.4, 7.2), (4.3, -2, 7.2), (-4.3, -2, 7.2)])
        g.hexa(mat, [(-4.3, -9.4, 7.2), (4.3, -9.4, 7.2), (4.3, -2, 7.2), (-4.3, -2, 7.2)], [(-4.1, -8.2, 11.2), (4.1, -8.2, 11.2), (4.1, -2, 11.2), (-4.1, -2, 11.2)])
        g.hexa("glass_dark", [(-3.8, -9.5, 7.4), (3.8, -9.5, 7.4), (3.8, -9.3, 7.4), (-3.8, -9.3, 7.4)], [(-3.6, -8.5, 10.6), (3.6, -8.5, 10.6), (3.6, -8.3, 10.6), (-3.6, -8.3, 10.6)])
        g.box("steel_dark", -3.2, -9.75, 3.2, 3.2, -9.5, 6.6)
        for z in (3.7, 4.4, 5.1, 5.8):
            g.box(mat, -3, -9.85, z, 3, -9.7, z + 0.25)
        g.box("machine_grey", -4.5, -10.4, 1.4, 4.5, -9.4, 2.8, 0.15)
        for s in (-1, 1):
            g.box("beige", s * 3.6 - 0.55, -10.5, 1.8, s * 3.6 + 0.55, -10.35, 2.5)
            x = s * 4.32
            g.mesh("glass_dark", [(x, -8.3, 7.5), (x, -4.2, 7.5), (s * 4.17, -4.2, 10.4), (s * 4.17, -7.6, 10.4)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)])
            g.box("steel_dark", s * 4.3, -7.6, 1.4, s * 3.4, -4.4, 2.2)
            g.box("steel_dark", s * 4.4, -9.2, 7.6, s * 5.4, -8.9, 9.8)
            g.rod("alloy", (s * 3.9, -1.2, 3.4), (s * 3.9, -1.2, 12.2), 0.35, sides=10)
            g.rod("alloy", (s * 3.2, 0.2, 3.1), (s * 3.2, 3, 3.1), 1.0, sides=14)
            base.vehicles.wheel(g, s * 4.4, -6.2, 1.9, 1.3, "machine_grey", flat=i == 1 and s < 0)
            for y in (5.2, 9.2):
                base.vehicles.wheel(g, s * 4.4, y, 1.9, 2.2, "machine_grey")
        g.box("steel_dark", -2.4, 4, 3.4, 2.4, 8, 4.4)
        p.collide(-4.4, -10.4, 0.6, 4.4, -2, 11.2)
        p.collide(-4.4, -2, 0, 4.4, 10, 3.6)
    for kind in ("Box0", "Box1", "Flat", "Tank", "Tip"):
        p = kit.prop(store, "Trailer" + kind)
        g = p.ghost()
        g.box("steel_dark", -1.8, 0.6, 3.6, 1.8, 43, 4.6)
        for s in (-1, 1):
            for y in (32, 36.4, 40.8):
                base.vehicles.wheel(g, s * 4.4, y, 1.9, 2.0, "machine_grey", flat=y == 40.8)
            g.box("steel_dark", s * 2.6 - 0.25, 11, 0.2, s * 2.6 + 0.25, 11.5, 4)
            g.box("steel_dark", s * 2.6 - 0.7, 10.7, 0, s * 2.6 + 0.7, 11.8, 0.3)
        g.box("enamel_off", -4.2, 43.6, 3.2, 4.2, 43.8, 3.7)
        g.box("steel_dark", -4.2, 43.2, 2.2, 4.2, 43.6, 2.7)
        for s in (-1, 1):
            g.box("steel_dark", s * 3 - 0.2, 43.2, 2.4, s * 3 + 0.2, 43.6, 4.6)
        if kind[:3] == "Box":
            m = ("sheet_white", "sheet_cream")[int(kind[3])]
            for s in (-1, 1):
                g.box(m, s * 4.45 - 0.12, 0, 4.6, s * 4.45 + 0.12, 44, 14)
                for z in (4.5, 13.9):
                    g.box("alloy", s * 4.5 - 0.2, 0, z, s * 4.5 + 0.2, 44, z + 0.35)
            g.box(m, -4.4, 0, 4.6, 4.4, 0.24, 14)
            g.box("plank", -4.4, 0, 4.5, 4.4, 44, 4.75)
            g.box(m, -4.55, 0, 13.95, 4.55, 44, 14.2)
            for s, t in ((-1, 150 if kind == "Box0" else 95), (1, 0 if kind == "Box0" else 160)):  # Its leaves
                g.to(s * 4.4, 44, 0, s * -t if t else 0).box(m, 0 if s < 0 else -4.35, -0.12, 4.8, 4.35 if s < 0 else 0, 0.12, 13.9)
            p.collide(-4.5, 0, 0, 4.5, 44, 4.75)
            for s in (-1, 1):
                p.collide(s * 4.45 - 0.2, 0, 4.7, s * 4.45 + 0.2, 44, 14)
            p.collide(-4.5, 0, 4.7, 4.5, 0.3, 14)
            p.collide(-4.5, 0, 13.9, 4.5, 44, 14.3)
        elif kind == "Flat":
            g.box("plank", -4.5, 0, 4.6, 4.5, 44, 5)
            g.box("machine_red", -4.5, 0, 5, 4.5, 0.4, 9.4)
            p.collide(-4.5, 0, 0, 4.5, 44, 5)
        elif kind == "Tank":
            g.rod("stainless_old", (0, 1.5, 9), (0, 42.5, 9), 4.4, sides=26)
            for y, t, r in ((1.5, 0.4, 3.2), (42.5, 43.6, 3.2)):
                g.rod("stainless_old", (0, y, 9), (0, t, 9), 4.4, r, 26)
            for y in (8, 18, 28, 38):
                g.rod("alloy", (0, y - 0.15, 9), (0, y + 0.15, 9), 4.48, sides=26)
                g.box("steel_dark", -3, y - 0.5, 4.4, 3, y + 0.5, 5.8)
            g.box("deck", -1, 6, 13.4, 1, 38, 13.55)
            for y in (12, 22, 32):
                g.rod("stainless_old", (0, y, 13.2), (0, y, 14.2), 1.0, sides=14)
            p.collide(-4.2, 1, 0, 4.2, 43, 13.2)
        else:
            for s in (-1, 1):
                g.hexa("machine_grey", [(s * 3.6 - 0.15, 1, 4.6), (s * 3.6 + 0.15, 1, 4.6), (s * 3.6 + 0.15, 43, 4.6), (s * 3.6 - 0.15, 43, 4.6)], [(s * 4.4 - 0.15, 0, 10.4), (s * 4.4 + 0.15, 0, 10.4), (s * 4.4 + 0.15, 44, 10.4), (s * 4.4 - 0.15, 44, 10.4)])
                for i in range(8):
                    g.box("steel_dark", s * 4.5 - 0.15, 1.5 + i * 5.8, 4.8, s * 4.5 + 0.15, 2 + i * 5.8, 10.5)
            g.box("machine_grey", -3.6, 1, 4.5, 3.6, 43, 4.8)
            for y in (0.3, 43.4):
                g.box("machine_grey", -4.3, y, 4.6, 4.3, y + 0.3, 10.3)
            shapes.heap(g, "gravel_grey", (-4.2, 1, 4.2, 43), lambda x, y: 8.6 + 1.4 * math.cos(x / 2.6) + math.sin(y / 5), 2.2, 6, 0.3)
            p.collide(-4.4, 0, 0, 4.4, 44, 10)


def truck(k, tractor, trailer, x, y, z=0, yaw=0, bend=0):
    """Both together: x, y is the middle of the tractor's plate."""
    r = k.to(x, y, z, yaw)
    r.put(tractor, 0, -6, 0, 0)
    r.to(0, 0, 0, bend).put(trailer, 0, -2.2, 0, 0)


def bike(store):
    p = kit.prop(store, "Bike")  # Lying on its side.
    g = p.ghost()
    for y in (-2.5, 2.4):
        g.rod("tyre", (0, y, 0.12), (0, y, 0.62), 1.15, sides=14)
        g.rod("alloy", (0, y, 0.1), (0, y, 0.66), 0.7, sides=10)
    g.box("car_red" if "car_red" in mats.TABLE else "steel_red", -0.3, -0.9, 0.1, 1.7, 0.9, 0.85, 0.15)
    g.box("steel_dark", -0.9, -0.9, 0.1, 0.2, 0.8, 0.95, 0.1)
    g.box("leather", 0.9, 0.7, 0.15, 1.5, 2.8, 0.75, 0.12)
    g.beam("alloy", (0, -2.5, 0.75), (1.9, -1.4, 0.75), 0.2)
    g.rod("alloy", (1.9, -1.5, -0.02), (1.9, -1.5, 1.9), 0.1, sides=6)
    g.rod("alloy", (-0.7, 0.4, 0.8), (-0.5, 3.2, 0.7), 0.17, sides=8)
    p.collide(-1, -3.4, 0, 1.8, 3.4, 0.9)


def caravan(store):
    """A trailer to live in, 17 long: its door hangs open."""
    p = kit.prop(store, "Caravan")
    g = p.ghost()
    out = [(-8, 2.0), (7.6, 2.0), (8.6, 3.6), (8.6, 8.4), (7.4, 10.0), (-7, 10.0), (-8.6, 8.4), (-8.8, 4)]
    pts = [(y, z) for y, z in out]
    g.prism("steel_white_old", pts, "x", -3.9, 3.9)
    for s in (-1, 1):
        g.box("canopy_teal", s * 3.9, -8.6, 4.2, s * 3.95, 8.5, 5.0)
        g.box("glass_dark", s * 3.9, -6.5, 5.8, s * 3.96, -3, 8.2)
        g.box("glass_dark", s * 3.9, 2.8 if s < 0 else 4.6, 5.8, s * 3.96, 6.6, 8.2)
        base.vehicles.wheel(g, s * 4.0, 1.2, 1.4, 1.0, "steel_grey", flat=s < 0)
    g.box("glass_dark", -2.6, -8.85, 5.8, 2.6, -8.6, 8.0)
    g.box("steel_dark", 3.9, 0.2, 2.2, 3.97, 3.4, 9.0)
    g.to(3.95, 0.2, 0, -28).box("steel_white_old", 0, -0.1, 2.3, 3.2, 0.1, 8.9)
    for s in (-1, 1):
        g.beam("steel_dark", (s * 2.6, -8, 2), (0, -12, 2), 0.35)
    g.rod("steel_dark", (0, -11.6, 0), (0, -11.6, 2.2), 0.18, sides=8)
    p.collide(-3.9, -8.7, 0.6, 3.9, 8.6, 10)


GLASS = ("glass", "Vidrio")
SOFT = ("tyre", "rubber", "Goma")


def spoil(store, name, new, how):
    """The same vehicle after the fire ("burnt") or the years ("rusty"): fewer materials, and it sits on its rims."""
    old = store.props[name]
    entry = {"solids": defaultdict(list), "colliders": list(old["colliders"]), "lights": [], "meshes": []}
    keep = ("steel_dark", "plastic_dark", "burnt_dark")

    def skin(mat):
        if how == "burnt":
            return None if any(q in mat for q in GLASS) or any(q in mat for q in SOFT) else "burnt_dark" if mat in keep else "car_burnt"
        if any(q in mat for q in GLASS + SOFT) or mat in keep or mat.startswith(("steel_dark", "alloy", "leather")):
            return mat
        return "car_rust"

    parts = [(skin(mat), group) for mat, group in old["solids"].items()]
    shapes_ = [(skin(title), title, mesh) for title, mesh in old.get("meshes", ())]
    drop = 0.0
    if how == "burnt":  # Without tyres it stands on its rims.
        lows = [w[:, 2].min() for to, group in parts if to for _, w, _, _ in group] + [min(v.co.z for v in m.vertices) for to, _, m in shapes_ if to and len(m.vertices)]
        drop = float(min(lows)) + 0.04
    for to, group in parts:
        if to:
            for local, world, faces, uv in group:
                entry["solids"][to].append((local, world - (0, 0, drop), faces, uv))
    for to, title, mesh in shapes_:
        if not to:
            continue
        if to != title or drop:
            mesh = mesh.copy()
            mesh.name = f"{new} {len(entry['meshes']) + 1}"
            if drop:
                for v in mesh.vertices:
                    v.co.z -= drop
            mesh.materials.clear()
            mesh.materials.append(mats.get(to))
        entry["meshes"].append((to, mesh))
    store.props[new] = entry


CIVIL = ["Car0", "Car1", "Car2", "Car3", "Car4", "Wagon0", "Wagon1", "Pickup0"]
MILITARY = ["Truck_0", "Truck_2", "Truck_3", "Mrap_0", "Mrap_1", "Carrier_0", "ArmoredCar_0"]


def props(store):
    if "Bike" in store.props:
        return
    if "Tractor0" not in store.props:
        lorry(store)
    bike(store)
    caravan(store)
    base.lib.load(store, *MILITARY, "Tank_0", "Van_1")
    for n in CIVIL + ["Bus0", "Ambulance"]:
        spoil(store, n, n + "Rusty", "rusty")
        spoil(store, n, n + "Burnt", "burnt")
    for n in ("Truck_2", "Mrap_1", "Carrier_0", "Van_1", "Tractor0"):
        spoil(store, n, n + "Burnt", "burnt")
