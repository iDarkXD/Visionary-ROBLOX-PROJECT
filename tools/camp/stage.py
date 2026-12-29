"""The place for the pictures: the sky, the ground and the forest around. None of it goes to the game, that has its own terrain and trees."""

import math
import os

import bpy
import numpy as np
from mathutils import noise

import common  # noqa: F401
import emit
import kit
import mats


def sky(night=False):
    if night:
        return emit.sky(0.05, 0.12, (40, 0, 60), (0.25, 0.35, 0.6), (0.6, 0.75, 1))
    return emit.sky(0.75, 3.8, (54, 0, -38), (0.60, 0.68, 0.78), (1, 0.89, 0.74))


def tune():
    scene = bpy.context.scene
    scene.eevee.volumetric_end = 4000
    scene.world.mist_settings.use_mist = True


def _tile(nodes, links, stem, scale, at, tint=None):
    """The colour of a texture of the game over the ground."""
    node = nodes.new("ShaderNodeTexImage")
    node.image = mats._image(mats._find(stem + "_0_Color"), True)
    size = nodes.new("ShaderNodeMapping")
    size.inputs["Scale"].default_value = (1 / scale,) * 3
    links.new(at, size.inputs[0])
    links.new(size.outputs[0], node.inputs[0])
    out = node.outputs[0]
    if tint:
        mix = nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1
        mix.inputs[7].default_value = (*mats.linear(tint), 1)
        links.new(out, mix.inputs[6])
        out = mix.outputs[2]
    return out


def earth():
    """Grass, dry leaves, trodden earth, mud and snow, mixed by the colours of the vertices: r earth, g mud, b snow."""
    material = bpy.data.materials.new("Suelo (solo imagen)")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.95
    where = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    vertex = nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "suelo"
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(vertex.outputs[0], split.inputs[0])
    spot = nodes.new("ShaderNodeTexNoise")
    spot.inputs["Scale"].default_value, spot.inputs["Detail"].default_value = 0.11, 7
    links.new(where, spot.inputs[0])

    def edge(value, soft=0.16):
        """The limits between them are not lines: noise decides in the middle."""
        add = nodes.new("ShaderNodeMath")
        add.operation = "ADD"
        links.new(value, add.inputs[0])
        links.new(spot.outputs[0], add.inputs[1])
        ramp = nodes.new("ShaderNodeMapRange")
        ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 1.0 - soft, 1.0 + soft
        links.new(add.outputs[0], ramp.inputs[0])
        return ramp.outputs[0]

    def mix(a, b, factor):
        node = nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        links.new(factor, node.inputs["Factor"])
        links.new(a, node.inputs[6])
        links.new(b, node.inputs[7])
        return node.outputs[2]

    grass = _tile(nodes, links, "Pasto_Oscuro", 14, where, "8E9A78")
    leaves = _tile(nodes, links, "Hojarasca_Seca", 11, where, "A39684")
    soil = _tile(nodes, links, "Tierra_Marron", 19, where, "A89C8C")
    mud = _tile(nodes, links, "Tierra_Negra", 16, where, "B7A894")
    snow = _tile(nodes, links, "Nieve_Sucia", 30, where, "E4E8EE")
    big = nodes.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = 0.03, 5
    links.new(where, big.inputs[0])
    patch = nodes.new("ShaderNodeMapRange")
    patch.inputs["From Min"].default_value, patch.inputs["From Max"].default_value = 0.42, 0.6
    links.new(big.outputs[0], patch.inputs[0])
    seen = mix(grass, leaves, patch.outputs[0])
    seen = mix(seen, soil, edge(split.outputs[0]))
    seen = mix(seen, mud, edge(split.outputs[1]))
    seen = mix(seen, snow, edge(split.outputs[2]))
    links.new(seen, shader.inputs["Base Color"])
    return material


def height(x, y):
    """Flat where the place is, as in the map; outside, it goes up and down."""
    import layout

    out = max(0.0, math.hypot(max(0, abs(x) - layout.FLAT[0]), max(0, abs(y) - layout.FLAT[1])))
    t = min(1, out / 160)
    t = t * t * (3 - 2 * t)
    return t * (noise.noise((x / 210, y / 210, 3.3)) * 46 + noise.noise((x / 70, y / 70, 8.1)) * 12 + max(0, x - 250) * 0.10 + max(0, abs(y) - 330) * 0.08)


def ground(whole):
    import layout

    size, n = (760, 230) if whole else (160, 24)
    line = np.linspace(-1, 1, n + 1)
    line = np.sign(line) * (0.42 * np.abs(line) + 0.58 * np.abs(line) ** 3) * size if whole else line * size
    points, colors = [], []
    for y in line:
        for x in line:
            points.append((x, y, height(x, y) - 0.02 if whole else 0))
            colors.append((*(layout.earth(x, y) if whole else (0.75, 0, 0)), 1))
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


def pine(name, rng, snowy):
    store = kit.Store()
    p = kit.prop(store, name)
    high = 1.0
    p.rod("log_dark", (0, 0, -0.03), (0, 0, high * 0.96), 0.022, 0.004, 7)
    tiers = 13
    for i in range(tiers):
        t = i / (tiers - 1)
        z = 0.2 + 0.74 * t
        r = 0.205 * (1 - t) ** 0.85 + 0.02
        m = 11
        pts, faces = [(0, 0, z + 0.085 + 0.02 * (1 - t))], []
        turn = rng.uniform(0, 6)
        for j in range(2 * m):
            a = turn + math.pi * j / m
            q = r * (rng.uniform(0.88, 1.12) if j % 2 == 0 else 0.52)
            pts.append((math.cos(a) * q, math.sin(a) * q, z - (0.05 if j % 2 == 0 else 0.0) * (1.2 - t)))
        for j in range(2 * m):
            faces.append((0, 1 + j, 1 + (j + 1) % (2 * m)))
            faces.append((0, 1 + (j + 1) % (2 * m), 1 + j))
        p.mesh("snow_leaf" if snowy and i % 2 else "pine_leaf", np.array(pts), faces)
    mats.TABLE["pine_leaf"] = ("Hojarasca_Verde", "4F6048", 0.32)
    mats.TABLE["snow_leaf"] = ("Hojarasca_Verde", "B9C6C4", 0.32)
    mats.TABLE["log_dark"] = mats.TABLE["log_dark"]
    return [kit.make_mesh(f"{name} {mat}", group, mat) for mat, group in store.props[name]["solids"].items()]


def forest():
    """Pines around: thick at the west and at the south, thinner and white towards the snow of the east and the north."""
    import layout

    rng = np.random.default_rng(5)
    where = emit.collection("Bosque (solo imagen)", emit.collection("Solo imagen"))
    kinds = {s: [pine(f"Pino {'nevado ' if s else ''}{i}", rng, s) for i in range(3)] for s in (False, True)}
    n = 0
    for _ in range(9000):
        x, y = rng.uniform(-720, 720, 2)
        if not layout.wild(x, y):
            continue
        cold = layout.earth(x, y)[2]
        if rng.random() < (0.45 if cold < 0.5 else 0.8):
            continue
        high = rng.uniform(38, 78)
        for mesh in kinds[cold > 0.45][rng.integers(3)]:
            ob = bpy.data.objects.new("Pino", mesh)
            ob.location = (x, y, height(x, y) - 0.5)
            ob.scale = (high, high, high)
            ob.rotation_euler = (0, 0, rng.uniform(0, 6))
            where.objects.link(ob)
        n += 1
    print("pines", n)


def zombies(store, path):
    """The designs of tools/creatures, dressed, at the marks CapturedZombie."""
    from mathutils import Matrix

    names = {"comun": "Zombi com\u00fan vestido", "corredor": "Corredor vestido", "chillador": "Chillador vestido", "escupidor": "Escupidor vestido", "semi": "Semi convertido vestido"}
    clips = {"comun": "Comun__Zombi_Perseguir", "corredor": "Corredor__Zombi_Corredor_Correr", "chillador": "Chillador__Zombi_Griton_Grito", "escupidor": "Escupidor__Zombi_Cojo", "semi": "Semi__Zombi_Cojo"}
    alert = os.environ.get("ALERT") == "1"
    for m, kind in [(m, d["kind"]) for _, name, m, d in store.marks if name == "CapturedZombie"]:
        with bpy.data.libraries.load(path) as (there, here):
            here.collections = [names[kind]]
            here.actions = [f"Simple_{clips[kind]}.001"] if alert else []
        some = here.collections[0]
        bpy.context.scene.collection.children.link(some)
        for o in list(some.all_objects):
            if o.type in ("FONT", "LIGHT"):
                bpy.data.objects.remove(o)
        rig = next(o for o in some.all_objects if o.type == "ARMATURE")
        rig.location = (0, 0, 0)
        rig.matrix_world = Matrix([list(r) for r in m]) @ Matrix.Translation((0, -2.9 if alert else 0, 0)) @ rig.matrix_basis
        if alert:
            rig.animation_data.action = here.actions[0]
            rig.animation_data.action_slot = here.actions[0].slots[0]
    bpy.context.scene.frame_set(int(os.environ.get("FRAME", "60")))
