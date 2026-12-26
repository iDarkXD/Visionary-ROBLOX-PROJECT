"""What the army and the firemen were doing when they lost it: the command post, the line, the helicopter that fell, the
fire engines, the buses that never left and the triage. In order, and left from one minute to the next.
"""

import math

import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

import aftermath
import base
import clutter
import kit
import lib
import military
import neglect
import parts
import plan
import shapes
import vehicles
from land import SLAB, TOP

breakage = base.breakage


def tent(store, name, mat, w, d, star=False, end="canvas_grey"):
    """A field tent: its ridge goes along y and it is open at -y. 7 high at the sides, a person fits everywhere."""
    if name in store.props:
        return
    p = kit.prop(store, name)
    g = p.ghost()
    h, e, t = 12.2, 7.4, 0.12
    x, y = w / 2, d / 2
    for s in (-1, 1):
        q = [(s * (x + 1.0), -y - 0.5, e - 0.55), (s * (x + 1.0), y + 0.5, e - 0.55), (0, y + 0.5, h), (0, -y - 0.5, h)]
        if s < 0:
            q = q[::-1]
        g.mesh(mat, q + [(a, b, c + t) for a, b, c in q], kit.BOX)
        a = math.atan2(h - e, x)
        m = np.eye(4)
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = math.cos(a), s * math.sin(a), -s * math.sin(a), math.cos(a)
        m[:3, 3] = (s * x / 2, 0, (h + e) / 2)
        p.collide(-x / 2 / math.cos(a), -y, -0.1, x / 2 / math.cos(a), y, 0.2, m)
        p.box(mat, s * x - 0.06, -y, 0, s * x + 0.06, y, e)
        n = max(2, round(d / 9))
        for i in range(n + 1):  # Posts, with their ropes.
            v = -y + d * i / n
            g.rod("steel_light", (s * (x - 0.2), v, 0), (s * (x - 0.2), v, e), 0.12, sides=8)
            g.beam("steel_light", (s * (x - 0.2), v, e - 0.35), (0, v, h - 0.2), 0.18)
            g.rod("linen", (s * (x + 0.9), v, e - 0.45), (s * (x + 4), v, 0.2), 0.035, sides=4)
            g.rod("steel_dark", (s * (x + 4.1), v, 0), (s * (x + 3.9), v, 0.7), 0.08, sides=6)
        g.box(mat, s * (x - 2.4), -y - 0.12, 0, s * x, -y + 0.12, e)  # The flaps of the door, tied.
        g.rod(end, (s * (x - 2.5), -y, 0.6), (s * (x - 2.5), -y, e), 0.32, sides=8)
        p.collide(s * (x - 2.7), -y - 0.2, 0, s * x, -y + 0.2, e)
    for v in (-y, y):
        g.mesh(mat, [(-x, v - 0.05, e), (x, v - 0.05, e), (0, v - 0.05, h), (-x, v + 0.05, e), (x, v + 0.05, e), (0, v + 0.05, h)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    p.box(mat, -x, y - 0.06, 0, x, y + 0.06, e)
    g.box("canvas_grey", -x + 0.1, -y, 0, x - 0.1, y - 0.1, 0.05)
    g.beam("steel_light", (0, -y, h - 0.15), (0, y, h - 0.15), 0.18)  # The ridge, from which the lamp hangs.
    g.rod("steel_dark", (0, 0, h - 0.2), (0, 0, 9.8), 0.05, sides=6)
    g.box("steel_dark", -0.4, -2.2, 9.5, 0.4, 2.2, 9.8)
    g.box("glow", -0.3, -2.0, 9.42, 0.3, 2.0, 9.5)
    p.light(0, 0, 9, (1, 0.9, 0.72), 0.7, max(w, d) * 0.9)
    if star:
        for f in (g.to(0, -y - 0.06, 9.4), g.to(-x - 0.07, 0, 4.4, -90), g.to(x + 0.07, 0, 4.4, 90)):
            f.text("steel_navy", "MEDICAL", 0, -0.01, 0 if f.m[2, 3] > 9 else 0.4, 1.0 if f.m[2, 3] > 9 else 2.2)


def props(store):
    if "FieldTable" in store.props:
        return
    clutter.props(store)
    vehicles.props(store)
    military.props(store)
    tent(store, "TentCommand", "canvas", 28, 34)
    tent(store, "TentSleep", "canvas", 22, 30)
    tent(store, "TentMedical", "sheet", 24, 32, True, "towel")
    tent(store, "TentSmall", "canvas_grey", 16, 16)
    p = kit.prop(store, "FieldTable")  # Folding: 7 x 3.
    g = p.ghost()
    g.box("steel_olive", -3.5, -1.5, 2.7, 3.5, 1.5, 2.9)
    for x in (-3, 3):
        for s in (-1, 1):
            g.beam("steel_dark", (x, s * 1.3, 0), (x, -s * 1.3, 2.7), 0.14)
    p.collide(-3.5, -1.5, 0, 3.5, 1.5, 2.9)
    p = kit.prop(store, "FieldRadio")  # Over a table of 2.9.
    g = p.ghost()
    g.box("steel_olive", -1.4, -0.7, 0, 1.4, 0.8, 1.7, 0.08)
    g.box("steel_dark", -1.25, -0.76, 0.2, 1.25, -0.7, 1.5)
    for i in range(4):
        g.rod("alloy", (-0.9 + i * 0.6, -0.76, 0.6), (-0.9 + i * 0.6, -0.9, 0.6), 0.17, sides=10)
    g.box("glow_amber", -1.0, -0.8, 1.05, 0.2, -0.75, 1.35)
    g.rod("steel_dark", (1.2, 0.6, 1.7), (1.2, 0.6, 3.9), 0.04, sides=5)
    p = kit.prop(store, "MapSheet")  # The plant, with the rings of the dose drawn on it.
    p.ghost().picture("pic_plant_map", 5.6, 2.6, (0, -1.3, 0), 0, -90, 0.0)
    p = kit.prop(store, "Tape")  # 14 of tape between two stakes, along x from the origin.
    g = p.ghost()
    g.rod("steel_yellow", (0, 0, -0.3), (0, 0, 4.2), 0.1, sides=6)
    for i in range(14):
        z = lambda t: 3.7 - 0.7 * math.sin(math.pi * t / 14)
        g.hexa("paint_red" if i % 2 else "paint_white", [(i, -0.02, z(i) - 0.32), (i + 1, -0.02, z(i + 1) - 0.32), (i + 1, 0.02, z(i + 1) - 0.32), (i, 0.02, z(i) - 0.32)], [(i, -0.02, z(i)), (i + 1, -0.02, z(i + 1)), (i + 1, 0.02, z(i + 1)), (i, 0.02, z(i))])
    for i, m in enumerate(("flag_red", "flag_gold", "flag_green")):  # Where each one waited, by how bad he was.
        p = kit.prop(store, f"Tarp{i}")
        g = p.ghost()
        g.box(m, -8, -6.5, 0, 8, 6.5, 0.06)
        for x in (-7.6, 7.6):
            for y in (-6.1, 6.1):
                g.rod("steel_dark", (x, y, 0), (x, y, 0.35), 0.1, sides=6)
        p = kit.prop(store, f"TarpSign{i}")
        g = p.ghost()
        for x in (-2.2, 2.2):
            g.box("steel_light", x - 0.12, -0.08, 0, x + 0.12, 0.12, 6.2)
        parts.sign(p, ("IMMEDIATE", "DELAYED", "WALKING")[i], 0, -0.08, 5.1, 6, 1.9, 0, ("steel_red", "steel_yellow", "steel_green")[i], "paint_white" if i != 1 else "paint_black")
        p.collide(-3, -0.2, 0, 3, 0.2, 6)
    lib.load(store, "MilitaryCrate", "AmmoBox", "WoodenCrate", "WallMedkit", "Chair", "Dish_0", "ArmoredCar_0", "Escort_1", "Truck_2", "GunNest_0", "Helicopter_1", "Bench")
    broken_helicopter(store)


def loot(k, name, x, y, z=0, yaw=0):
    k.put(name, x, y, z, yaw)
    k.mark("Container", x, y, z, yaw, prop=name)


def dropped(k, rng, names, x0, y0, x1, y1, n, z=0, near=None):
    """Things on the ground, wherever there is room for them. near: (x, y, how far): in a pile, close to each other."""
    ends = np.array([(x, y, z, 1) for x in (x0 - 3, x1 + 3) for y in (y0 - 3, y1 + 3)]) @ k.m[:3].T
    space = neglect.Space(k.store, (ends.min(0) - (0, 0, 1), ends.max(0) + (0, 0, 14)))
    for _ in range(n * 25):
        if n <= 0:
            break
        name, yaw = names[rng.integers(len(names))], rng.uniform(0, 360)
        if near:
            a, q = rng.uniform(0, 2 * math.pi), near[2] * rng.random() ** 0.8
            x, y = near[0] + math.cos(a) * q * 1.3, near[1] + math.sin(a) * q
        else:
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        a, b = space.boxes(name, k.m @ kit.turn(yaw, (x, y, z)))
        if space.free(a + (0, 0, 0.12), b):
            k.put(name, x, y, z, yaw)
            space.add(a, b)
            n -= 1


# ------------------------------------------------------------------------------- Command post and line


def command(k):
    k = k.of("Puesto de mando")
    x0, y0, x1, y1 = plan.MILITARY["command"]
    shapes.disc(k, "gravel", (x0 + x1) / 2, (y0 + y1) / 2, 44, 0.03, 3, 0.18, 44, 0.62)
    for i in range(12):  # Around it, but where one comes from the road.
        x = x0 + 5.2 + i * 10.4
        if not -14 < x < 10:
            k.put("Sandbags", x, y1 + 1, 0, (i % 3 - 1) * 1.5)
    for s, x in ((-1, x0 - 1), (1, x1 + 1)):
        for i in range(4):
            k.put("Sandbags", x, y1 - 7 - i * 10.4, 0, 90)
    c = k.to(-4, -266, 0.0, 180)  # The tent of who gave the orders, that looks to the road.
    c.put("TentCommand", 0, 0)
    c.put("MeetingTable", 0, 2, 0.05, 90)
    for s in (-1, 1):
        c.put("MapSheet", 0, 2 + s * 3.4, 3.13, 90)
    for y, s, a in ((-3, -1, -80), (3, -1, -95), (8, -1, -90), (0, 1, 88), (6, 1, 110)):
        c.put("Chair", s * 5.4, y, 0.05, a + 180 if s > 0 else a + 180)
    for y in (-8, 0, 8):
        c.put("FieldTable", 12.0, y, 0.05, 90)
        c.put("FieldRadio", 11.6, y, 2.95, -90)
        c.put("FieldTable", -12.0, y, 0.05, 90)
    for y, name in ((-8, "Helmet"), (0.6, "Dosimeter"), (7, "GasMask"), (9.4, "Dosimeter")):
        c.put(name, -12, y, 2.95, 30 * y)
    board(c.to(0, 16.4, 3.0), "05:10  FIRST LINE LOST\n05:40  NO ANSWER\n06:00  FALL BACK", 9.6, 4.6)
    for x in (-9.5, -3.4, 5, 10.8):
        loot(c, "MilitaryCrate", x, 14.6, 0.05, 0)
    floors_papers(c, 21, -10, -14, 10, 12, 26, 0.06)
    b = k.to(33, -268, 0, 180)  # Where they slept, by turns.
    b.put("TentSleep", 0, 0)
    for s in (-1, 1):
        for i in range(4):
            b.put("CotField", s * 6.4, -9.6 + i * 6.2, 0.05, 90 * s)
    b.put("Duffel", 0.4, 12.6, 0.05, 20)
    b.put("Duffel", -3.6, 13.0, 0.05, -10)
    b.put("Backpack0", 4, 13, 0.05, 160)
    k.put("Generator", -46, -291, 0, 0)
    g = k.ghost()
    g.pipe("rubber", [(-46, -285, 0.12), (-42, -278, 0.12), (-26, -276, 0.12), (-18.2, -276, 0.12)], 0.12, 6)
    for i in range(3):
        k.put("Barrel", -30 + i * 2.7, -294, 0)
    k.put("Dish_0", -50, -254, 0, 150)
    k.mark("Antenna", -50, -254, 0)
    g.pipe("rubber", [(-44, -258, 0.12), (-30, -262, 0.12), (-18.2, -262, 0.12)], 0.1, 6)
    lib.load(k.store, "ArmoredCar_0")
    k.put(military.opened(k.store, "ArmoredCar_0"), 40, -240, 0, -90)
    k.mark("Vehicle", 40, -240, 0, -90, model="ArmoredCar_0", state="ok", convoy="command")
    for x, y, a in ((21, -236, 0), (21, -242, 4), (26.4, -237, 90), (-30, -236, 0), (-24.6, -236, 3)):
        k.put("CratePile", x, y, 0, a)
    loot(k, "WoodenCrate", -36, -236, 0, 12)
    loot(k, "AmmoBox", -36, -240.6, 0, 80)
    for x, a in ((-62, -30), (53, 30)):
        k.put("Floodlight", x, -231, 0, a + 180)
    k.put("BoardRadiation", -17, -224, 0, 180)
    p = k.to(12, -231)  # Its flag.
    p.drum("coping", 0, 0, 0, 1.0, 0.6, 12)
    p.ghost().rod("steel_light", (0, 0, 0.6), (0, 0, 26), 0.16, sides=8)
    n = 8
    pts = [(i * 1.1, 0.35 * math.sin(i * 0.9), z - i * 0.16) for z in (24.5, 19.5) for i in range(n + 1)]
    p.ghost().mesh("flag_green", pts, [(n + 1 + i, n + 2 + i, i + 1, i) for i in range(n)] + [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)])
    rng = np.random.default_rng(3)
    dropped(k, rng, ("Helmet", "GasMask", "BoxOpen", "Dosimeter", "Jerrycan"), -14, -244, 14, -228, 9)
    k.mark("CommandPost", -4, -266, 0, 180)


def floors_papers(k, seed, x0, y0, x1, y1, n, z):
    rng = np.random.default_rng(seed)
    g = k.ghost()
    for _ in range(n):
        g.to(rng.uniform(x0, x1), rng.uniform(y0, y1), z, rng.uniform(0, 360)).box("plastic_white", -0.4, -0.55, 0, 0.4, 0.55, 0.012)


def board(k, words, w, h):
    """What they wrote for who came next: its back is y = 0."""
    g = k.ghost()
    g.box("steel_light", -w / 2 - 0.15, -0.2, -0.15, w / 2 + 0.15, 0, h + 0.15)
    g.box("plastic_white", -w / 2, -0.24, 0, w / 2, -0.2, h)
    n = words.count("\n") + 1
    k.text("paint_red", words, 0, -0.26, h - h / n * 0.72, h / n * 0.5, font="HAND")


def line(k):
    """Where the wall of military.line() stops: what was still to be put, and stakes with tape where it was going to go."""
    k = k.of("Línea de contención")
    x = plan.EXCLUSION[2] + 9
    for i in range(15):
        y = 86 + i * 14
        if i in (6, 11):  # It was torn off here.
            k.ghost().rod("steel_yellow", (x, y, -0.3), (x, y, 4.2), 0.1, sides=6)
            continue
        k.put("Tape", x, y, 0, 90)
    k.put("Forklift", x + 9, 38, SLAB if x + 9 > -60 else 0, -90)
    k.put("Barrier", x + 4.7, 38, 0.56, 90)
    k.put(military.opened(k.store, "Truck_2"), x + 16, 78, 0, 180)
    k.mark("Vehicle", x + 16, 78, 0, 180, model="Truck_2", state="ok", convoy="line")
    for i in range(3):
        k.put("Barrier", x + 30, 60 + i * 3.2, 0, 0)
    k.put("Barrier", x + 30, 61.6, 4.4, 1)
    k.put("Barrier", x + 30, 64.8, 4.4, -1)
    n = k.to(x + 11, -120, 0, -90)  # A nest that looks to the reactor, between the way of the trucks and that of the people.
    n.put("GunNest_0", 0, 0, 0.08)
    loot(n, "AmmoBox", -4, 6, 0, 10)
    loot(n, "AmmoBox", -1, 6.4, 0, -20)
    n.put("Helmet", 3, 5.6, 0, 0)
    for y in (-60, 0):
        k.put("Floodlight", x + 10, y, 0, 90)


# ------------------------------------------------------------------------------- What fell, and those who put fires out


def cut(b, box):
    """Opens a hole in a skin: what is inside of the box goes away, with a clean edge."""
    x0, y0, z0, x1, y1, z1 = box
    for co, no in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, 1, 0)), ((0, y1, 0), (0, 1, 0)), ((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1))):
        near = [f for f in b.faces if all(min(v.co[i] for v in f.verts) < box[i + 3] and max(v.co[i] for v in f.verts) > box[i] for i in range(3))]
        geom = list({*near, *[e for f in near for e in f.edges], *[v for f in near for v in f.verts]})
        bmesh.ops.bisect_plane(b, geom=geom, plane_co=co, plane_no=no)
    gone = [f for f in b.faces if all(box[i] - 1e-4 < f.calc_center_median()[i] < box[i + 3] + 1e-4 for i in range(3))]
    bmesh.ops.delete(b, geom=gone, context="FACES")


def broken_helicopter(store):
    """The one of the library cut in two, burnt. Its body has no glass and no doors left, and its ribs can be seen."""
    old = store.props["Helicopter_1"]
    rng = np.random.default_rng(311)
    everything = lambda b: b.verts[:] + b.edges[:] + b.faces[:]
    for name, side in (("HeliBody", -1), ("HeliTail", 1)):
        p = kit.prop(store, name)
        g = p.ghost()
        meshes, hull = [], None

        def keep(b, like, to):
            if len(b.faces):
                new = like.copy()
                b.to_mesh(new)
                new.materials.clear()
                new.materials.append(base.mats.get(to))
                meshes.append((to, new))

        for mat, mesh in old["meshes"]:
            if "idrio" in mat or "t0.55" in mat:
                continue
            rotor = mat == "SmoothPlastic #2A2D2F"
            skin = mat.startswith("BlindajeMilitar")
            b = bmesh.new()
            b.from_mesh(mesh)
            bmesh.ops.bisect_plane(b, geom=everything(b), plane_co=(0, 13, 0), plane_no=(0, 0.93, 0.36), clear_outer=side < 0, clear_inner=side > 0)
            if rotor:  # Only the roots of the blades.
                for co, no in (((5, 0, 0), (1, 0, 0)), ((-5, 0, 0), (-1, 0, 0)), ((0, 5.5, 0), (0, 1, 0)), ((0, -3.5, 0), (0, -1, 0))):
                    bmesh.ops.bisect_plane(b, geom=everything(b), plane_co=co, plane_no=no, clear_outer=True)
            if side < 0 and skin:
                hull = BVHTree.FromBMesh(b)
                for s in (-1, 1):
                    side_ = lambda y0, z0, y1, z1: (0.9 if s > 0 else -4.2, y0, z0, 4.2 if s > 0 else -0.9, y1, z1)
                    cut(b, side_(-12.4, 4.5, -8.9, 7.7))  # Where the glass of the nose was,
                    cut(b, side_(-8.3, 2.7, -5.2, 7.6))  # the doors of the pilots,
                    cut(b, side_(-3.6, 2.7, 2.2, 7.8) if s > 0 else side_(-3.2, 5.0, -0.6, 7.4))  # that of the hold, at one side; at the other its windows,
                    if s < 0:
                        cut(b, side_(0.2, 5.0, 2.8, 7.4))
                    for _ in range(9):  # and holes that the fire and the ground made.
                        y, z, w, h = rng.uniform(-10, 10), rng.uniform(2.4, 8.4), rng.uniform(0.3, 1.1), rng.uniform(0.25, 0.8)
                        cut(b, side_(y - w, z - h, y + w, z + h))
                        cut(b, side_(y - w * 0.4, z - h * 1.7, y + w * 0.7, z + h * 1.5))
                cut(b, (-3.0, -11.6, 6.2, 3.0, -8.9, 9.4))
                cut(b, (-4.4, 5.6, 5.4, -0.4, 8.6, 9.2))  # Here there is no skin: only ribs.
                cut(b, (-4.4, 8.2, 4.0, -0.6, 10.4, 7.0))
                inner = b.copy()
                bmesh.ops.reverse_faces(inner, faces=inner.faces[:])
                for v in inner.verts:
                    v.co.x *= 0.975
                    v.co.z = 5.4 + (v.co.z - 5.4) * 0.98
                keep(inner, mesh, "burnt_dark")
                inner.free()
                rest = b.copy()  # Some of the paint is still there, at the back and low.
                paint = [f for f in rest.faces if f.calc_center_median().y + 0.8 * math.sin(f.calc_center_median().z * 2.1) < 4.5]
                bmesh.ops.delete(rest, geom=paint, context="FACES")
                bmesh.ops.delete(b, geom=[f for f in b.faces if not f.calc_center_median().y + 0.8 * math.sin(f.calc_center_median().z * 2.1) < 4.5], context="FACES")
                keep(rest, mesh, "scorched")
                rest.free()
            keep(b, mesh, ("scorched" if side > 0 else "burnt") if skin else "burnt_dark")
            b.free()
        if side < 0:  # Ribs and stringers, just inside of the skin.
            rings = []
            for y in np.arange(-11, 12, 2.3):
                ring = []
                for a in np.linspace(0, 2 * math.pi, 17)[:-1]:
                    d = (math.cos(a), 0, math.sin(a))
                    hit = hull.ray_cast((0, y, 5.4), d, 6)
                    if hit[0]:
                        ring.append((d[0] * (hit[3] - 0.22), y, 5.4 + d[2] * (hit[3] - 0.22)))
                if len(ring) == 16:
                    rings.append(ring)
            for ring in rings:
                for a, b in zip(ring, ring[1:] + ring[:1]):
                    g.beam("rust", a, b, 0.2, 0.26)
            for one, two in zip(rings, rings[1:]):
                for i in range(0, 16, 2):
                    g.beam("rust", one[i], two[i], 0.13)
            g.box("burnt_dark", -2.7, -9, 2.35, 2.7, 11, 2.5)
            for x in (-1.5, 1.5):  # What is left of the seats.
                for y in (-6.6, -0.4, 5):
                    g.box("rust", x - 0.8, y - 0.8, 2.5, x + 0.8, y + 0.8, 3.7)
                    for u in (-0.7, 0.7):
                        g.rod("rust", (x + u, y + 0.8, 3.7), (x + u, y + 1.2, 6.2), 0.08, sides=5)
                    g.rod("rust", (x - 0.7, y + 1.2, 6.2), (x + 0.7, y + 1.2, 6.2), 0.08, sides=5)
            for x in (-0.9, 0, 0.9):  # The posts of the glass.
                hit = hull.ray_cast((x, -20, 6), (0, 1, 0), 20)
                if hit[0]:
                    g.beam("burnt", (x, hit[0].y + 0.4, 5.0), (x * 0.9, -9.0, 8.6), 0.14)
            for i in range(12):  # Cables that hang where it was cut.
                a = rng.uniform(0, 2 * math.pi)
                x, z = math.cos(a) * 1.9, 6 + math.sin(a) * 1.9
                g.pipe("rubber", [(x, 10.4, z), (x * 1.1, 12.4 + rng.uniform(0, 1), z - 0.3), (x * 1.2, 13 + rng.uniform(0, 1.4), z - rng.uniform(1, 2.4))], 0.07, 5)
        v = np.vstack([[q.co for q in m.vertices] for _, m in meshes])
        lo, hi = v.min(0), v.max(0)
        c, s = (lo + hi) / 2, hi - lo
        store.props[name].update(meshes=meshes, colliders=[(c, np.eye(3), s * ((0.6, 0.9, 0.7) if side < 0 else (0.35, 0.9, 0.7)))])


def helicopter(k):
    """It was throwing water over the reactor when it lost its rotor. It came from the south west and dragged along the ground."""
    k = k.of("Helicóptero caído")
    d = breakage.Damage(k, 31)
    x, y, yaw = -148, 392, 118  # Its nose, that is its -y, goes to the north east.
    k.put("HeliBody", x, y, 0, yaw)
    i = len(k.store.instances) - 1
    d.lay(i, (0, 1, 0), 27, 0, (x, y), 0, None, 0.9)
    k.mark("Wreck", x, y, 0, yaw, model="Helicopter")
    f = k.to(x, y, 0, yaw)
    k.put("HeliTail", *(f.m @ np.array([9, 33, 0, 1]))[:2], 0, yaw + 38)
    q = len(k.store.instances) - 1
    d.lay(q, (0, 1, 0), -62, 0, tuple((f.m @ np.array([9, 33, 0, 1]))[:2]), 0, None, 0.4)
    rng = np.random.default_rng(14)
    shapes.soot(k, x, y, 27, 0.05, "soot", 1)
    shapes.soot(k, x + 6, y - 4, 15, 0.12, "soot", 7)
    furrow = lambda u, v: max(0, 2.2 * math.exp(-((abs(u) - 6.5 - 0.05 * v) / 2.4) ** 2) * min(1, max(0, (62 - v) / 40)) * min(1, max(0, (v + 14) / 8)))  # The ground that it pushed to both sides.
    shapes.heap(f, "land_burnt", (-17, -14, 17, 62), furrow, 2.2, 4, 0.35)
    shapes.heap(f, "land_burnt", (-14, -30, 14, -13), lambda u, v: max(0, 3.4 * (1 - math.hypot(u / 13, (v + 21) / 8.5))), 2.2, 5, 0.4)
    g = f.ghost()
    loose = kit.Kit(k.store, k.zone, f.m).ghost()
    for (ax, ay, az), (bx, by, bz) in (((-13, 12, 0.22), (-27, 19, 0.22)), ((17, 20, 0.22), (23, 34, 0.22)), ((12, -14, 0.22), (27, -9, 0.22)), ((-20.4, -16.2, -1.0), (-22.6, -18.6, 9.5))):
        loose.beam("burnt_dark", (ax, ay, az), (bx, by, bz), 1.25, 0.24)  # The blades: three on the ground, one stuck in it.
        loose.beam("rust", (bx, by, bz), (bx + (bx - ax) * 0.02, by + (by - ay) * 0.02, bz + (bz - az) * 0.02), 1.0, 0.18)
    shapes.heap(f, "land_burnt", (-23, -19, -18, -13.6), lambda u, v: max(0, 1.0 * (1 - math.hypot(u + 20.5, v + 16.3) / 2.4)), 0.9, 6, 0.2)
    for _ in range(46):
        u, v = rng.normal(0, 15), rng.uniform(-24, 58)
        w, l, h = rng.uniform(0.4, 1.8), rng.uniform(0.5, 2.6), rng.uniform(0.1, 0.9)
        g.to(u, v, 0.05, rng.uniform(0, 360)).mesh("burnt" if rng.random() < 0.7 else "steel_olive", [(-w, -l, 0), (w, -l * 0.7, 0), (w * 0.8, l, h), (-w * 0.7, l * 0.8, h * 0.3)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    b = k.to(-190, 368, 0, 40)  # The bucket with which it brought water from the lake, and its ropes.
    t = np.eye(4)
    t[:3, :3] = breakage.rotation((1, 0, 0), 74)
    q = b.to(0, 0, 3.1).tilt(t).ghost()
    q.lathe("plastic_orange", 0, 0, [(0, -3.4), (2.2, -3.4), (3.2, 0), (3.4, 3.2), (3.2, 3.2), (3.0, 0), (2.0, -3.1), (0, -3.1)], 20)
    b.collide(-3.2, -3.4, 0, 3.2, 3.4, 6)
    for a in (0.5, 2.4, 4.2):
        b.ghost().pipe("steel_dark", [(math.cos(a) * 3, -2.6, 3 + math.sin(a) * 2.6), (math.cos(a) * 3, -9, 0.3), (2 * math.cos(a) + 2, -16, 0.15)], 0.07, 5)
    shapes.disc(k, "mud", -186, 362, 11, 0.03, 9, 0.4, 28)
    loot(k, "MilitaryCrate", -128, 368, 0, 30)
    loot(k, "MilitaryCrate", -170, 415, 0, 80)


def engines(k):
    """The first that arrived. They had no suits for what they found."""
    k = k.of("Bomberos junto al reactor 2")
    for x, y, yaw, burnt in ((-204, -36, 118, False), (-452, -52, -110, True), (-200, 26, 64, True)):
        name = vehicles.charred(k.store, "FireEngine") if burnt else "FireEngine"
        k.put(name, x, y, SLAB if x > -100 else 0, yaw)
        k.mark("Vehicle", x, y, 0, yaw, model="FireEngine", state="burnt" if burnt else "left")
    g = k.ghost()

    def hose(points, mat):
        p = np.array(points, float)
        fine = []
        for i in range(len(p) - 1):  # A smooth line through the points.
            a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
            for t in np.linspace(0, 1, 7)[:-1]:
                fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
        fine.append(p[-1])
        for a, b in zip(fine, fine[1:]):
            g.beam(mat, (*a, 0.22), (*b, 0.22), 0.62, 0.3)
        a, b = fine[-2], fine[-1]
        e = (b - a) / np.linalg.norm(b - a)
        g.rod("brass", (*b, 0.35), (*(b + e * 2.2), 0.35), 0.28, 0.16, 10)

    hose([(-216, -30), (-224, -20), (-216, -8), (-226, 4), (-232, 18)], "flag_red")
    hose([(-214, -44), (-222, -56), (-212, -66), (-224, -78)], "linen")
    hose([(-438, -48), (-430, -36), (-440, -22), (-432, -4)], "linen")
    rng = np.random.default_rng(8)
    dropped(k, rng, ("HardHat1", "GasMask", "HardHat1", "Dosimeter"), -222, -80, -196, 10, 9, 0.09)
    dropped(k, rng, ("HardHat1", "GasMask"), -446, -40, -434, 0, 4, 0.09)


# ------------------------------------------------------------------------------- Those who were waiting


def evacuation(k):
    """The buses came for the workers. The first one was crossed in the way out, and behind it nobody could leave."""
    k = k.of("Evacuación").to(0, 0, SLAB)
    s, rng = k.store, np.random.default_rng(77)
    for name, x, y, yaw in (("Bus0", 166, -236, 152), ("Bus0", 118, -266, 90), ("Bus1", 222, -268, -90), ("Bus0", 98, -285, 86)):
        k.put(name, x, y, 0, yaw)
        k.mark("Vehicle", x, y, 0, yaw, model=name, state="left")
    k.put("Car1", 184.5, -243.5, 0, 214)  # They tried to go by its side.
    k.put("Wagon0", 188, -262, 0, 170)
    k.put("Car0", 149, -262, 0, 96)
    k.put("Pickup0", 199, -282, 0, -120)
    for name, x, a in (("Car2", 91, 2), ("Car4", 214, 181), ("Wagon1", 246, 178), ("Car3", 256.4, 184), ("Car0", 228, 0), ("Car1", 266, 1)):
        k.put(name, x, -341, 0, a)
    # Where names were taken, with the lanes for people to wait.
    for x in (124, 146):
        t = k.to(x, -336, 0, 180)
        t.put("TentSmall", 0, 0)
        t.put("FieldTable", 0, -3, 0.05, 0)
        t.put("Chair", -1.6, 0.4, 0.05, 0)
        t.put("Chair", 2.2, 0.8, 0.05, 30)
        t.put("CratePile", 4.4, 5, 0.05, 90)
        floors_papers(t, int(x), -6, -7, 6, 6, 12, 0.06)
    for x in (116, 135, 154):
        for i in range(2):
            k.put("RoadBlock", x, -318 + i * 9.4, 0, 90)
    k.put("BoardEvacuate", 135, -297, 0, 180)
    k.put("BoardEvacuate", 196, -300, 0, 180)
    k.put("BoardRadiation", 80, -250, 0, 90)
    sign = k.to(168, -326, 0, 180)
    for x in (-6, 6):
        sign.box("steel_light", x - 0.25, -0.2, 0, x + 0.25, 0.2, 11)
    parts.sign(sign, "ASSEMBLY POINT", 0, -0.2, 9.2, 15, 3.2, 0, "steel_green")
    for x, y in ((106, -300), (112, -304), (178, -297), (207, -302), (238, -300)):  # What did not fit in the buses, in piles.
        dropped(k, rng, clutter.BAGS, x - 7, y - 6, x + 7, y + 6, 13, 0, (x, y, 5))
        k.mark("Container", x, y, 0, 0, prop="Luggage")
    dropped(k, rng, (*clutter.BAGS, "SuitcaseOpen", "HardHat0", "HardHat1", "BoxOpen", "GasMask"), 104, -314, 262, -290, 34)
    dropped(k, rng, ("SuitcaseOpen", "Backpack1", "Duffel", "HardHat0"), 150, -258, 178, -252, 5)
    k.put("Stretcher", 160, -290, 0, 70)
    k.put("Wheelchair", 187, -306, 0, 130)
    for x, a in ((88, 20), (252, 160)):
        k.put("Floodlight", x, -364, 0, a)


def triage(k):
    """By the medical building, on the paving. White tents at the west, and those who could not wait on the ground, by colours."""
    k = k.of("Triaje").to(0, 0, SLAB)
    rng = np.random.default_rng(41)
    for j, y in enumerate((-158, -122, -86)):
        t = k.to(515, y, 0, 90)
        t.put("TentMedical", 0, 0)
        for s in (-1, 1):
            for i in range(4 if j < 2 else 3):
                if (j, s, i) == (1, -1, 2):
                    continue
                t.put("CotField", s * 7.4, -10 + i * 6.8, 0.05, 90 * s)
                if (i + j) % 2 == 0:
                    t.put("DripStand", s * 4.6, -10 + i * 6.8 - 2.6, 0.05, 40 * i)
        if j < 2:
            t.put("InstrumentCart", 0.6, 6, 0.05, 20)
            loot(t, "MilitaryCrate", 0, 14.0, 0.05, 0)
        else:  # Medicines.
            t.put("MedkitShelf", -3.6, 15.4, 0.05, 0)
            t.put("FieldTable", 5, 13.6, 0.05, 0)
            t.put("Pills", 5, 13.6, 2.95, 0)
    for i, y in enumerate((-160, -122, -84)):
        t = k.to(566, y)
        t.put(f"Tarp{i}", 0, 0)
        t.put(f"TarpSign{i}", -9.2, 0, 0, -90)
        for u in range(4):
            for v in (-1, 1):
                r = rng.random()
                if r < 0.62:
                    t.put("Stretcher", -5.4 + u * 3.6, v * 3.2, 0.06, rng.uniform(-6, 6), 0.72)
                elif r < 0.75:
                    t.put("Backpack1", -5.4 + u * 3.6, v * 3, 0.06, rng.uniform(0, 360))
    k.put("Ambulance", 520, -50, 0, 12)
    k.put("Ambulance", 541, -46, 0, -168)
    k.put("Ambulance", 566, -50, 0, -90)
    for x, y, a in ((520, -50, 12), (541, -46, -168), (566, -50, -90)):
        k.mark("Vehicle", x, y, 0, a, model="Ambulance", state="left")
    k.put("Floodlight", 545, -176, 0, 180)
    k.put("Floodlight", 583, -66, 0, 90)
    b = k.to(541, -140, 0, -90)  # Whom they had already seen.
    for x in (-4, 4):
        b.box("steel_light", x - 0.12, 0, 0, x + 0.12, 0.2, 8)
    board(b.to(0, 0, 2.8), "SEEN 212\nWAITING 480\nBUSES: NONE", 9, 5)
    dropped(k, rng, ("Pills", "GasMask", "BoxOpen", "HardHat0", "Backpack1", "Suitcase0", "HardHat1"), 536, -170, 550, -70, 22)
    k.put("Wheelchair", 546, -104, 0, 200)
    k.put("Wheelchair", 549, -76, 0, 60)
    k.put("Stretcher", 543, -66, 0, 25)
    k.mark("Triage", 541, -110, 0, 0)


def build(k):
    props(k.store)
    command(k)
    line(k)
    helicopter(k)
    engines(k)
    evacuation(k)
    triage(k)


def show(k):
    props(k.store)
    k.put("HeliBody", 0, 0, 0, 0)
    k.put("HeliTail", 0, 8, 0, 0)
    k.put("FireEngine", 30, 0, 0, 0)
    k.put("FireEngine", 48, 0, 0, 180)
