"""The place for the pictures: sky, plains, acacias and people. None of it goes to the game, that has its own land and players."""

import math

import bpy
import numpy as np
from mathutils import noise

import base  # noqa: F401
import emit
import kit
import mats
import plan as P


def sky(night=False):
    if night:
        return emit.sky(0.05, 0.10, (48, 0, 60), (0.25, 0.35, 0.6), (0.6, 0.75, 1))
    return emit.sky(1.05, 3.9, (54, 0, 28), (0.74, 0.68, 0.58), (1, 0.84, 0.66))  # From the south, a bit to the east.


def tune():
    scene = bpy.context.scene
    scene.eevee.shadow_resolution_scale = 0.6


def earth():
    material = bpy.data.materials.new("Suelo (solo imagen)")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.95
    where = nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def tile(stem, scale, tint):
        node = nodes.new("ShaderNodeTexImage")
        node.image = mats._image(mats._find(stem + "_0_Color"), True)
        size = nodes.new("ShaderNodeMapping")
        size.inputs["Scale"].default_value = (1 / scale,) * 3
        links.new(where, size.inputs[0])
        links.new(size.outputs[0], node.inputs[0])
        mix = nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1
        mix.inputs[7].default_value = (*mats.linear(tint), 1)
        links.new(node.outputs[0], mix.inputs[6])
        return mix.outputs[2]

    big = nodes.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = 0.022, 8
    links.new(where, big.inputs[0])
    ramp = nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.44, 0.58
    links.new(big.outputs[0], ramp.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(ramp.outputs[0], mix.inputs["Factor"])
    links.new(tile("Pasto_Seco", 26, "A39A80"), mix.inputs[6])
    links.new(tile("Tierra_Arcillosa", 34, "A3988A"), mix.inputs[7])
    links.new(mix.outputs[2], shader.inputs["Base Color"])
    return material


def height(x, y):
    t = min(1, max(0, math.hypot(x, y) - 262) / 260)
    t = t * t * (3 - 2 * t)
    return -0.35 + t * (noise.noise((x / 330, y / 330, 1.7)) * 46 + noise.noise((x / 90, y / 90, 4.1)) * 8 + max(0, x - 700) * 0.22 + max(0, abs(y) - 900) * 0.05)


def ground():
    line = np.linspace(-1, 1, 201)
    line = np.sign(line) * (0.3 * np.abs(line) + 0.7 * np.abs(line) ** 3) * 2600
    pts = [(x, y, height(x, y)) for y in line for x in line]
    m = len(line)
    faces = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(m - 1) for i in range(m - 1)]
    hole = lambda f: all(math.hypot(*pts[v][:2]) < 200 for v in f)
    mesh = bpy.data.meshes.new("Suelo")
    mesh.from_pydata(pts, [], [f for f in faces if not hole(f)])
    mesh.materials.append(earth())
    mesh.shade_smooth()
    emit.collection("Solo imagen").objects.link(bpy.data.objects.new("Suelo (solo imagen)", mesh))


def _meshes(store, name):
    return [kit.make_mesh(f"{name} {mat}", group, mat) for mat, group in store.props[name]["solids"].items()]


def trees():
    store, rng = kit.Store(), np.random.default_rng(6)
    mats.TABLE["acacia"] = ("Hojarasca_Verde", "8E9A5E", 9)
    kinds = []
    for v in range(3):
        p = kit.prop(store, f"Acacia {v}")
        p.rod("wood_mast", (0, 0, -2), (1.0, 0.4, 11), 1.1, 0.75, 8)
        for i in range(6):
            a = i * 1.05 + rng.uniform(-0.2, 0.2)
            r = rng.uniform(6, 13)
            x, y, z = r * math.cos(a), r * math.sin(a), rng.uniform(20, 24)
            p.rod("wood_mast", (1, 0.4, 11), (x * 0.5, y * 0.5, 17), 0.55, 0.35, 6)
            p.rod("wood_mast", (x * 0.5, y * 0.5, 17), (x, y, z), 0.35, 0.12, 5)
            for w_ in range(2):
                e = np.array([x, y, z]) + rng.normal(0, 2.6, 3) + (0, 0, 1.5)
                p.rod("wood_mast", (x, y, z), e, 0.14, 0.03, 4)
            for _ in range(46 if v == 9 else 0):  # Tufts of leaves: none is left.
                b, q = rng.uniform(0, 6.28), 8.5 * math.sqrt(rng.random())
                c = np.array([x + q * math.cos(b), y + q * math.sin(b), z + 1.6 - q * q * 0.02 + rng.uniform(-0.8, 0.8)])
                u, w = rng.normal(size=3), rng.normal(size=3)
                u[2] *= 0.35
                w[2] *= 0.35
                u, w = u / np.linalg.norm(u) * 1.5, w / np.linalg.norm(w) * 1.5
                p.mesh("acacia", [c - u, c + w, c + u, c - w], [(0, 1, 2, 3), (3, 2, 1, 0)])
        kinds.append(_meshes(store, f"Acacia {v}"))
    where = emit.collection("Acacias (solo imagen)", emit.collection("Solo imagen"))
    for _ in range(170):
        r, a = 285 + 1100 * rng.random() ** 1.3, rng.uniform(0, 6.283)
        x, y = r * math.cos(a), r * math.sin(a)
        if x < 0 and abs(y) < 70:
            continue
        s, t = rng.uniform(0.8, 1.35), rng.uniform(0, 6.28)
        for mesh in kinds[rng.integers(3)]:
            ob = bpy.data.objects.new("Acacia", mesh)
            ob.location, ob.scale, ob.rotation_euler = (x, y, height(x, y)), (s, s, s), (0, 0, t)
            where.objects.link(ob)


SKIN = ("C99A78", "8A5F43", "E0B896", "6B4632")


def _person(store, name, shirt, legs, skin, how):
    """A figure of 5.4 of height, as a player: it looks to -y."""
    for key, color in (("shirt", shirt), ("legs", legs), ("skin", skin), ("hair", "2A211B"), ("gun", "26282A")):
        mats.TABLE[f"{key}{color}"] = ("ConcretoPulido_BlancoTotal", color, 9)
    p = kit.prop(store, name)
    s, l, c, h, g = f"shirt{shirt}", f"legs{legs}", f"skin{skin}", "hair2A211B", "gun26282A"
    if how == "sit":
        p.box(s, -0.8, -0.35, 0, 0.8, 0.45, 2.0, 0.15)
        for e in (-0.45, 0.45):
            p.box(l, e - 0.36, -2.0, -0.05, e + 0.36, -0.3, 0.65, 0.1)
            p.box(l, e - 0.34, -2.1, -1.9, e + 0.34, -1.45, 0.2, 0.1)
            p.box(c, e * 2.2 - 0.28, -1.2, 0.5, e * 2.2 + 0.28, 0.2, 1.1, 0.1)
        z = 2.0
    else:
        for e in (-0.45, 0.45):
            d = 0.35 * (1 if e > 0 else -1) if how == "gun" else 0
            p.box(l, e - 0.38, -0.4 - d, 0, e + 0.38, 0.4 - d, 2.2, 0.1)
        p.box(s, -0.85, -0.42, 2.1, 0.85, 0.42, 4.1, 0.15)
        z = 4.1
        if how == "gun":
            for e in (-1, 1):
                p.beam(s, (e * 1.0, 0, 3.8), (e * 0.55, -1.0, 3.3), 0.55)
                p.beam(c, (e * 0.55, -1.0, 3.3), (0.15, -1.7, 3.7), 0.42)
            p.box(g, 0.0, -3.4, 3.65, 0.22, -0.5, 4.05, 0.05)
            p.box(g, 0.02, -1.7, 3.0, 0.2, -1.3, 3.7, 0.05)
        else:
            for e in (-1, 1):
                p.box(c if how == "stand" else s, e * 1.15 - 0.27, -0.3, 2.2, e * 1.15 + 0.27, 0.3, 4.0, 0.1)
    p.box(c, -0.5, -0.5, z + 0.05, 0.5, 0.5, z + 1.15, 0.2)
    p.box(h, -0.56, -0.42, z + 0.75, 0.56, 0.58, z + 1.32, 0.2)


def people(fighters=True, crowd=260, clear=()):
    """Fighters on the field, and who looks at them."""
    store, rng = kit.Store(), np.random.default_rng(12)
    where = emit.collection("Personas (solo imagen)", emit.collection("Solo imagen"))
    names = {"red": "9C3423", "teal": "1F6F78"}
    for t, c in names.items():
        _person(store, "f" + t, c, "3A3A38", SKIN[0], "gun")
    seen = []
    for i in range(10):
        shirt = ("6E7F86", "8A6B45", "B0A58C", "59684A", "8C4A3A", "4B5A75", "A88B3D", "77736A", "C9C3B4", "5E3F55")[i]
        for how in ("sit", "stand"):
            _person(store, f"{how}{i}", shirt, ("3B3F45", "5A4A38", "46503F")[i % 3], SKIN[i % 4], how)
        seen.append(i)
    made = {n: _meshes(store, n) for n in store.props}

    def put(name, x, y, z, yaw):
        for mesh in made[name]:
            ob = bpy.data.objects.new("Persona", mesh)
            ob.location, ob.rotation_euler = (x, y, z), (0, 0, math.radians(yaw))
            where.objects.link(ob)

    if fighters:  # Four against four.
        for x, y, look in ((-58, 0, 90), (-46, 38, 60), (-52, -35, 100), (-66, 44, 80)):
            put("fred", x, y, 0.2, look)
            put("fteal", -x, -y, 0.2, look + 180)
    n = 0
    while n < crowd:
        b = rng.uniform(0, 360)
        low = rng.random() < 0.6
        j = rng.integers(0, P.ROWS_LOW) if low else rng.integers(1, P.ROWS_HIGH)
        bay = round(b / P.STEP) % P.BAYS
        if bay in (79, 0, 1, 39, 40, 41, 19, 20, 21, 59, 60, 61) and low and j < 3 or P.near_blast(bay) > 0.8 or bay in P.AISLES_HIGH:
            continue
        r0, z = (P.LOWER + j * 4, P.TERRACE + (j + 1) * 2) if low else (P.UPPER + j * 4, P.BALTEUS + j * 2)
        for i in range(min(rng.integers(1, 5), crowd - n)):  # In small groups
            a = b + math.degrees(2.4 * i / r0)
            if round(a / P.STEP) % P.BAYS in P.AISLES_HIGH:
                continue
            x, y = P.polar(r0 + 0.35, a)
            put(f"sit{rng.integers(10)}", x, y, z + P.FLOOR, a - 90 + rng.uniform(-14, 14))
            n += 1
    for r, a, z, look in clear:
        x, y = P.polar(r, a)
        put(f"stand{rng.integers(10)}", x, y, z, look)
