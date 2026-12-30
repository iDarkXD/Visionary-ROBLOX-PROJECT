"""The place for the pictures: a grey winter sky, the snowy hill, the mountains and the pines. None of it goes to the game, that has its own terrain and trees."""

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
        return emit.sky(0.05, 0.14, (40, 0, 60), (0.25, 0.35, 0.6), (0.6, 0.75, 1))
    return emit.sky(0.62, 3.2, (57, 0, 34), (0.58, 0.66, 0.78), (1, 0.9, 0.78))


def tune():
    bpy.context.scene.eevee.volumetric_end = 4000


def tile(nodes, links, stem, scale, at, tint):
    node = nodes.new("ShaderNodeTexImage")
    node.image = mats._image(mats._find(stem + "_0_Color"), True)
    size = nodes.new("ShaderNodeMapping")
    size.inputs["Scale"].default_value = (1 / scale,) * 3
    links.new(at, size.inputs[0])
    links.new(size.outputs[0], node.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1
    mix.inputs[7].default_value = (*mats.linear(tint), 1)
    links.new(node.outputs[0], mix.inputs[6])
    return mix.outputs[2]


def earth():
    """Snow, trodden snow and mud, by the colours of the vertices: r trodden, g mud, b rock."""
    material = bpy.data.materials.new("Suelo (solo imagen)")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.85
    where = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    vertex = nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "suelo"
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(vertex.outputs[0], split.inputs[0])
    spot = nodes.new("ShaderNodeTexNoise")
    spot.inputs["Scale"].default_value, spot.inputs["Detail"].default_value = 0.09, 7
    links.new(where, spot.inputs[0])
    seen = tile(nodes, links, "Nieve_Blanca", 34, where, "E9EEF4")
    for out, stem, scale, tint in ((0, "Nieve_Sucia", 26, "D2D2D0"), (1, "Tierra_Negra", 16, "B0A290"), (2, "Piedra_Gris", 40, "8E8F92")):
        add = nodes.new("ShaderNodeMath")
        links.new(split.outputs[out], add.inputs[0])
        links.new(spot.outputs[0], add.inputs[1])
        ramp = nodes.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.88, 1.12
        links.new(add.outputs[0], ramp.inputs[0])
        node = nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        links.new(ramp.outputs[0], node.inputs["Factor"])
        links.new(seen, node.inputs[6])
        links.new(tile(nodes, links, stem, scale, where, tint), node.inputs[7])
        seen = node.outputs[2]
    links.new(seen, shader.inputs["Base Color"])
    return material


def height(x, y):
    """Flat where the station is; outside the hill goes down, and at the east and the west there are mountains."""
    out = max(0.0, math.hypot(max(0, abs(x) - P.X - 26), max(0, abs(y) - P.Y - 30)))
    road = math.exp(-(((x + 0.00025 * min(0, y + 160) ** 2) / 26) ** 2)) if y < 0 else 0
    t = min(1, out / 190)
    t = t * t * (3 - 2 * t)
    rough = noise.noise((x / 190, y / 190, 3.3)) * 46 + noise.noise((x / 60, y / 60, 8.1)) * 12
    far = max(0.0, abs(x) - 420)
    ridge = min(1, far / 520) ** 1.25 * (330 + 210 * noise.noise((x / 330, y / 330, 1.7)) + 90 * noise.noise((x / 110, y / 110, 5.7)))
    back = min(1, max(0.0, y - 460) / 640) ** 1.3 * (250 + 200 * noise.noise((x / 300, y / 300, 9.7)))
    return t * (rough * (1 - 0.8 * road) - 34 * t) + ridge + back


def ground():
    n, size = 250, 1500
    line = np.linspace(-1, 1, n + 1)
    line = np.sign(line) * (0.3 * np.abs(line) + 0.7 * np.abs(line) ** 3) * size
    points, colors = [], []
    for y in line:
        for x in line:
            z = height(x, y)
            points.append((x, y, z - 0.03))
            inside = abs(x) < P.X and abs(y) < P.Y
            way = abs(x + 0.00025 * min(0, y + 160) ** 2) < 16 and y < -P.Y + 10
            steep = min(1, max(0, (math.hypot(height(x + 6, y) - z, height(x, y + 6) - z) / 6 - 0.75) * 2.2))
            colors.append((0.62 if inside or way else 0.2, 0.55 if way else 0.34 if inside and abs(x) < 24 and y < 40 else 0.12, steep, 1))
    m = n + 1
    faces = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(n) for i in range(n)]
    mesh = bpy.data.meshes.new("Suelo")
    mesh.from_pydata(points, [], faces)
    layer = mesh.color_attributes.new("suelo", "FLOAT_COLOR", "POINT")
    layer.data.foreach_set("color", np.array(colors, np.float32).ravel())
    mesh.materials.append(earth())
    mesh.shade_smooth()
    ob = bpy.data.objects.new("Suelo (solo imagen)", mesh)
    emit.collection("Solo imagen").objects.link(ob)


def pine(name, rng):
    store = kit.Store()
    p = kit.prop(store, name)
    p.rod("bark", (0, 0, -0.03), (0, 0, 0.96), 0.02, 0.004, 7)
    tiers = 13
    for i in range(tiers):
        t = i / (tiers - 1)
        z, r, m = 0.17 + 0.76 * t, 0.19 * (1 - t) ** 0.85 + 0.018, 11
        pts, faces, turn = [(0, 0, z + 0.085 + 0.02 * (1 - t))], [], rng.uniform(0, 6)
        for j in range(2 * m):
            a = turn + math.pi * j / m
            q = r * (rng.uniform(0.88, 1.12) if j % 2 == 0 else 0.52)
            pts.append((math.cos(a) * q, math.sin(a) * q, z - (0.05 if j % 2 == 0 else 0.0) * (1.2 - t)))
        for j in range(2 * m):
            faces += [(0, 1 + j, 1 + (j + 1) % (2 * m)), (0, 1 + (j + 1) % (2 * m), 1 + j)]
        p.mesh("snow_leaf" if i % 2 or rng.random() < 0.35 else "pine_leaf", np.array(pts), faces)
    mats.TABLE["pine_leaf"], mats.TABLE["snow_leaf"] = ("Hojarasca_Verde", "4A5C48", 0.32), ("Hojarasca_Verde", "D2DCDF", 0.32)
    return [kit.make_mesh(f"{name} {mat}", group, mat) for mat, group in store.props[name]["solids"].items()]


def trees():
    rng = np.random.default_rng(5)
    where = emit.collection("Bosque (solo imagen)", emit.collection("Solo imagen"))
    kinds = [pine(f"Pino nevado {i}", rng) for i in range(4)]
    n = 0
    for _ in range(5200):
        x, y = rng.uniform(-760, 760, 2)
        if abs(x) < P.X + 34 and abs(y) < P.Y + 34 or abs(x + 0.00025 * min(0, y + 160) ** 2) < 40 and y < 0 or noise.noise((x / 130, y / 130, 2)) < -0.05:
            continue
        z = height(x, y)
        if z > 190:
            continue
        high = rng.uniform(30, 62)
        for mesh in kinds[rng.integers(4)]:
            ob = bpy.data.objects.new("Pino", mesh)
            ob.location, ob.scale, ob.rotation_euler = (x, y, z - 0.8), (high,) * 3, (0, 0, rng.uniform(0, 6))
            where.objects.link(ob)
        n += 1
    print("pines", n)
