"""The army that arrived as soon as it happened, and could not stop it. Orderly, and left all at once."""

import math

import numpy as np

import base
import kit
import lib
import parts
import plan
import shapes
from land import TOP


def props(store):
    if "Flare" in store.props:
        return
    p = kit.prop(store, "Flare").ghost()  # A spent flare, in its puddle of soot.
    p.rod("plastic_red", (-0.5, 0, 0.09), (0.35, 0, 0.09), 0.09, sides=6)
    p.rod("soot", (0.35, 0, 0.09), (0.55, 0, 0.09), 0.08, sides=6)
    p = kit.prop(store, "GasMask").ghost()
    p.ball("rubber", 0, 0, 0.32, 0.42, 10, 6, squash=0.8)
    for s in (-1, 1):
        p.rod("glass_dark", (s * 0.18, -0.3, 0.42), (s * 0.2, -0.46, 0.45), 0.15, sides=10)
        p.rod("steel_dark", (s * 0.18, -0.28, 0.42), (s * 0.2, -0.42, 0.45), 0.18, sides=10)
    p.rod("steel_olive", (0, -0.34, 0.2), (0, -0.74, 0.12), 0.17, sides=10)
    p = kit.prop(store, "Helmet").ghost()
    p.ball("steel_olive", 0, 0, 0.02, 0.62, 14, 5, low=0, squash=0.85)
    p.lathe("steel_olive", 0, 0, [(0.6, 0.0), (0.74, 0.0), (0.62, 0.14)], 14)
    p = kit.prop(store, "Dosimeter").ghost()  # A Geiger counter with its probe.
    p.box("steel_yellow", -0.55, -0.3, 0, 0.55, 0.3, 0.5, 0.06)
    p.box("plastic_white", -0.3, -0.24, 0.5, 0.2, 0.1, 0.53)
    p.rod("steel_dark", (-0.4, 0, 0.72), (0.4, 0, 0.72), 0.06, sides=6)
    for x in (-0.34, 0.34):
        p.box("steel_dark", x - 0.05, -0.05, 0.48, x + 0.05, 0.05, 0.72)
    p.pipe("rubber", [(0.55, 0, 0.3), (0.9, 0.2, 0.08), (1.3, 0.1, 0.08)], 0.05, 6)
    p.rod("steel_light", (1.3, 0.1, 0.1), (2.0, -0.1, 0.1), 0.1, sides=8)
    p = kit.prop(store, "WireCoil").ghost()  # Razor wire on the ground: 10 long.
    n = 9
    pts = [(10 * t / (n * 8) - 5, math.cos(t * math.pi / 4) * 1.35, 1.35 + math.sin(t * math.pi / 4) * 1.3) for t in range(n * 8 + 1)]
    for a, b in zip(pts, pts[1:]):
        p.beam("steel_light", a, b, 0.09)
    p = kit.prop(store, "RoadBlock")  # Folding barrier of the military police.
    g = p.ghost()
    for x in (-3.4, 3.4):
        for s in (-1, 1):
            g.beam("steel_light", (x, s * 1.1, 0), (x, 0, 3.7), 0.24)
    for i in range(6):
        g.box("paint_red" if i % 2 else "paint_white", -4.2 + i * 1.4, -0.16, 2.5, -2.8 + i * 1.4, 0.16, 3.5)
    g.box("steel_yellow", -1.8, -0.22, 0.9, 1.8, 0.1, 2.55)
    g.text("paint_black", "MILITARY\nCHECKPOINT", 0, -0.24, 1.75, 0.5)
    p.collide(-4.2, -0.6, 0, 4.2, 0.6, 3.6)
    for name, words, mat, ink in (("BoardEvacuate", "EVACUATION ROUTE\n<  <  <  <", "steel_navy", "paint_white"), ("BoardRadiation", "HIGH RADIATION\nMASK REQUIRED", "steel_yellow", "paint_black")):
        p = kit.prop(store, name)  # On two legs, looks to -y.
        for x in (-3.4, 3.4):
            p.ghost().box("steel_light", x - 0.18, -0.1, 0, x + 0.18, 0.2, 7)
        parts.sign(p, words, 0, -0.1, 5, 8.6, 3.6, 0, mat, ink)
        p.collide(-4.3, -0.3, 0, 4.3, 0.3, 6.8)


def opened(store, name):
    """The same vehicle with the doors of its cabin open. Only for those whose doors are a piece of their own."""
    new = f"{name} abierto"
    if new in store.props:
        return new
    import bmesh

    old = store.props[name]
    doors = []  # (piece, side, y0, y1, z0, z1, the vertices)
    for i, (_, mesh) in enumerate(old["meshes"]):
        b = bmesh.new()
        b.from_mesh(mesh)
        b.verts.index_update()
        seen = set()
        for v in b.verts:
            if v in seen:
                continue
            some, todo = [v], [v]
            seen.add(v)
            while todo:
                for e in todo.pop().link_edges:
                    for w in e.verts:
                        if w not in seen:
                            seen.add(w), some.append(w), todo.append(w)
            if len(some) != 8:
                continue
            c = np.array([w.co for w in some])
            lo, hi = c.min(0), c.max(0)
            s = hi - lo
            if s[0] < 0.25 and 2 < s[1] < 5 and 3 < s[2] < 7 and abs(lo[0]) > 3 and lo[2] < 5 and hi[1] < -3:
                doors.append((i, 1 if lo[0] > 0 else -1, lo, hi, [w.index for w in some]))
        b.free()
    if not doors:
        store.props[new] = old
        return new
    front = min(d[2][1] for d in doors)
    doors = [d for d in doors if d[2][1] < front + 0.3]
    p = kit.prop(store, new)
    meshes = list(old["meshes"])
    for i, s, lo, hi, index in doors:
        if meshes[i][1] is old["meshes"][i][1]:
            meshes[i] = (meshes[i][0], meshes[i][1].copy())
        verts = meshes[i][1].vertices
        a = math.radians(66 if s > 0 else 48) * s
        hinge = np.array([(lo[0] + hi[0]) / 2, lo[1]])
        turn = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        for j in index:
            q = turn @ (np.array(verts[j].co[:2]) - hinge) + hinge
            verts[j].co = (*q, verts[j].co[2])
        x = s * max(abs(lo[0]), abs(hi[0]))
        g = p.ghost()
        g.box("rubber", x - s * 0.1, lo[1] + 0.12, lo[2] + 0.12, x + s * 0.02, hi[1] - 0.12, hi[2] - 0.12)  # The dark of the cabin,
        g.box("steel_dark", x, lo[1] + 0.9, lo[2] + 0.12, x + s * 0.1, hi[1] - 0.5, lo[2] + 1.3)  # its seat,
        g.box("leather" if "leather" in base.mats.TABLE else "plastic_black", x, hi[1] - 1.1, lo[2] + 1.3, x + s * 0.1, hi[1] - 0.4, hi[2] - 0.7)
        l = g.to(*hinge, 0, math.degrees(-a))
        l.box("steel_dark", -0.05 - s * 0.12, 0.25, lo[2] + 0.25, 0.05 - s * 0.12, hi[1] - lo[1] - 0.25, lo[2] + 1.9)  # and the lining of the leaf.
    entry = store.props[new]
    entry["meshes"] = meshes
    entry["colliders"] = list(old["colliders"]) + list(entry.get("colliders", []))
    return new


def convoy(k, some, tag):
    names = sorted({q[0] for q in some})
    lib.load(k.store, *names)
    for name, x, y, yaw, state in some:
        k.put(opened(k.store, name) if state in ("ok", "left") else name, x, y, TOP, yaw)
        k.mark("Vehicle", x, y, TOP, yaw, model=name, state=str(state), convoy=tag)


def cargo(k, x, y, yaw, seed):
    """Boxes half unloaded behind a truck, against its tail, so that the free lane is not touched."""
    rng = np.random.default_rng(seed)
    c = k.to(x, y, TOP, yaw)
    lib.load(k.store, "MilitaryCrate", "AmmoBox", "WoodenCrate")
    for i, (u, v, z, a, name) in enumerate(((-1.8, 0, 0, 4, "MilitaryCrate"), (-1.7, 0.1, 2.8, -7, "MilitaryCrate"), (8.2, 0.6, -TOP, 88, "MilitaryCrate"), (8.2, 4.8, -TOP, 20, "AmmoBox"), (-4.0, 3.4, 0, 60, "AmmoBox"))):
        c.put(name, u, v, z, a + rng.uniform(-4, 4))
        c.mark("Container", u, v, z, a, prop=name)


def gate_convoy(k):
    k = k.of("Convoy de la entrada")
    convoy(k, plan.CONVOY_GATE, "gate")
    lane = 340
    # Its cargo goes in the space between trucks and at the edge of the road, never in the free lane.
    cargo(k, 349.4, -286, 0, 1)
    cargo(k, 349.4, -322, 0, 2)
    e = 340 + 13 + 7
    for y, a in ((-300, 8), (-338, -6)):  # Pallets and cans, on the grass at the side of the convoy.
        k.put("CratePile", e + 3, y, 0, a)
        k.put("Pallet", e + 3, y - 9, 0, a + 12)
    for i, (x, y) in enumerate(((e - 0.5, -262), (e + 1.6, -261), (e + 0.4, -264.2), (e + 0.8, -352), (e + 2.9, -353))):
        k.put("Jerrycan", x, y, 0, 40 * i)
    for x, y in ((e + 1, -318), (e + 3.6, -317), (e + 1.8, -320.6)):
        k.put("Barrel", x, y)
    # They closed the avenue behind them: the police barriers are at both sides of the free lane.
    for x, y, a in ((329.0, -212, 0), (354.5, -212, 6)):
        k.put("RoadBlock", x - (6 if x < 335 else 0), y, TOP, a)
    k.put("BoardEvacuate", 321, -238, 0, 0)
    k.put("BoardRadiation", 320.5, -352, 0, 0)
    k.put("BoardEvacuate", 319, -470, 0, 0)
    for i in range(8):  # Cones along the line in the middle.
        y = -222 - i * 21
        if i in (3, 6):
            continue
        k.put("Cone", lane + 0.2, y, TOP, i * 13)
    for x, y, a in ((341.2, -250, 20), (339, -291, 100), (341, -333, 200), (338.4, -366, 310), (341.4, -462, 60), (339.6, -495, 150)):
        k.put("Flare", x, y, TOP, a)
    for name, x, y, a in (("Helmet", 356.6, -250, 0), ("GasMask", 355.8, -290.5, 40), ("Dosimeter", 355.6, -325.4, -30), ("GasMask", 357.2, -360, 190), ("Helmet", 358.8, -346, 80), ("Helmet", 356.4, -494, 10), ("GasMask", 324.2, -214.4, 250)):
        k.put(name, x, y, TOP if 328 < x < 353 else 0, a)
    for y in (-464, -496):
        k.put("Sandbags", 364, y, 0, 90)


def first_convoy(k):
    """On the road to reactor 2: whole at the east, and worse and worse to the west."""
    k = k.of("Convoy del reactor 2")
    convoy(k, plan.CONVOY_FIRST, "first")
    for x, a in ((40, 0), (-4, 180)):
        k.put("CratePile", x, -181.5, 0.08, a)
    cargo(k, -48, -191.4, 90, 5)
    # The checkpoint that they put where the fence of the zone opens.
    for x, y, a in ((-84, -178.4, 90), (-84, -220.0, 90)):
        k.put("Barrier", x, y, 0, a)
    k.put("BoardRadiation", -76, -220, 0, 90)
    k.put("BoardRadiation", -70, -180.4, 0, 90)
    for x, y, a in ((-60, -222, 0), (-49, -222, 2), (-102, -219.6, 0)):
        k.put("Sandbags", x, y, 0, a)
    k.put("Floodlight", -70, -226, 0, -90)
    k.put("Floodlight", -66, -178, 0.08, -90)
    for x, y, a in ((-10, -201, 0), (-46, -202, 120), (-118, -200.6, 40), (-160, -203, 280)):
        k.put("Flare", x, y, TOP, a)
    for name, x, y, a in (("GasMask", -40, -184.4, 20), ("Helmet", -150, -184.6, 0), ("Dosimeter", -120, -191, 60), ("Helmet", -196, -204, 0), ("GasMask", -232, -206, 120), ("Helmet", -270, -203.4, 0)):
        k.put(name, x, y, 0 if x == -150 else TOP, a)  # That one is out of the road.


def line(k):
    """The wall that they began to put around the zone: it stops half way, with what was missing still on the ground."""
    k = k.of("Línea de contención")
    x = plan.EXCLUSION[2] + 9
    rng = np.random.default_rng(23)
    y = -166.0
    i = 0
    while y < 40:
        a = 90 + rng.uniform(-1.2, 1.2)
        if abs(y - plan.WASH_GATE[1]) < 15:  # Trucks go by here to the wash.
            y, i = y + 10.6, i + 1
            continue
        k.put("Barrier", x, y, 0, a)
        if y < -20 and i % 2 == 0:
            k.put("WireCoil", x + 0.0, y + 2, 4.3, 90)
        y += 10.6
        i += 1
    for j, (u, v, a) in enumerate(((x + 4, 54, 74), (x + 13, 47, 10), (x + 14.5, 53, 4))):
        k.put("Barrier", u, v, 0, a)
    k.put("Barrier", x + 13.8, 50, 4.4, 97)
    for v in (62, 74):
        k.put("Pallet", x + 5, v, 0, 90 + v)
    k.put("Sandbags", x + 6, 16, 0, 90)
    k.put("Sandbags", x + 6, 26.6, 0, 92)


def build(k):
    props(k.store)
    gate_convoy(k)
    first_convoy(k)
    line(k)
