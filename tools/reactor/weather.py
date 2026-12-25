"""The sky and the steam of the pictures. None of it goes to the game: there, both are effects."""

import math

import bpy
import numpy as np

import base  # noqa: F401
import emit


def sky():
    """An overcast afternoon, with a low and warm sun from the south-west."""
    return emit.sky(0.7, 3.6, (56, 0, -34), (0.60, 0.68, 0.76), (1, 0.87, 0.70))


def tune():
    scene = bpy.context.scene
    scene.eevee.volumetric_end = 6000
    scene.eevee.volumetric_samples = 96
    scene.eevee.volumetric_tile_size = "8"


def steam(store):
    """A cloud over each tower that has a mark for it."""
    where = emit.collection("Vapor (solo imagen)")
    puff = bpy.data.materials.new("Vapor")
    puff.use_nodes = True
    nodes, links = puff.node_tree.nodes, puff.node_tree.links
    nodes.clear()
    out, body = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeBsdfPrincipled")
    noise, ramp, face, times = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeValToRGB"), nodes.new("ShaderNodeLayerWeight"), nodes.new("ShaderNodeMath")
    body.inputs["Base Color"].default_value = (0.86, 0.87, 0.88, 1)
    body.inputs["Roughness"].default_value = 1
    body.inputs["Emission Color"].default_value = (0.8, 0.84, 0.9, 1)
    body.inputs["Emission Strength"].default_value = 0.16
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 6
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.30, 0.62
    face.inputs["Blend"].default_value = 0.5
    times.operation = "MULTIPLY"
    soft = nodes.new("ShaderNodeMath")  # Clear at the edge of each puff.
    soft.operation, soft.use_clamp = "MULTIPLY_ADD", True
    soft.inputs[1].default_value, soft.inputs[2].default_value = -1.6, 1.15
    links.new(face.outputs["Facing"], soft.inputs[0])
    links.new(noise.outputs[0], ramp.inputs[0])
    links.new(ramp.outputs[0], times.inputs[0])
    links.new(soft.outputs[0], times.inputs[1])
    links.new(times.outputs[0], body.inputs["Alpha"])
    links.new(body.outputs[0], out.inputs[0])
    puff.surface_render_method = "BLENDED"
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
    ball = bpy.context.object
    mesh = ball.data
    bpy.data.objects.remove(ball)
    mesh.materials.append(puff)
    mesh.shade_smooth()
    rng = np.random.default_rng(3)
    for _, name, m, data in store.marks:
        if name != "Steam":
            continue
        n = 90
        for i in range(n):
            t = i / n
            r = data["radius"] * (0.62 + 1.1 * t) * rng.uniform(0.5, 0.85)
            a, d = rng.uniform(0, 6.283), data["radius"] * (0.45 + 0.8 * t) * math.sqrt(rng.random())
            ob = bpy.data.objects.new("Vapor", mesh)
            ob.location = (m[0, 3] + math.cos(a) * d + 210 * t**1.5, m[1, 3] + math.sin(a) * d + 60 * t**1.4, m[2, 3] + data["height"] * t)
            ob.scale = (r, r, r * rng.uniform(0.7, 0.95))
            ob.rotation_euler = rng.uniform(0, 6.283, 3)
            ob.visible_shadow = i % 3 == 0
            where.objects.link(ob)


def around():
    """The land of the map around the plant, from its survey (ground.npz), and the toxic lake. Only for the pictures."""
    import os

    import kit
    import land
    import plan

    store = kit.Store()
    k = kit.Kit(store, "Entorno (solo imagen)")
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ground.npz"))
    h, kind = d["h"], d["land"]
    x0, y0, x1, y1 = land.EVERYTHING
    at = lambda i, j: (-2000 + 20 * j, 1500 - 20 * i)
    for i in range(h.shape[0] - 1):
        for j in range(h.shape[1] - 1):
            (a, b), (c, e) = at(i + 1, j), at(i, j + 1)
            if a >= x0 + 20 and c <= x1 - 20 and b >= y0 + 20 and e <= y1 - 20:
                continue
            under = c > x0 and a < x1 and e > y0 and b < y1
            z = [h[i + 1, j], h[i + 1, j + 1], h[i, j + 1], h[i, j]]
            z = [min(v - 0.15, -2.2) if under else v - 0.15 for v in z]
            p = [(a, b, z[0]), (c, b, z[1]), (c, e, z[2]), (a, e, z[3])]
            mat = "land_burnt" if min(z) < -3.5 else "land_grey" if (i * 7 + j * 13 + (i * j) % 5) % 6 == 0 else "land"
            k.ghost().mesh(mat, p, [(0, 1, 2), (0, 2, 3)])
    k.ghost().box("land", -2000, -1500, -40, 2000, 1500, -30)
    x, y, _ = plan.LAKE
    k.ghost().box("glow_lake", x - 230, y - 190, land.LAKE_WATER - 0.6, x + 230, y + 190, land.LAKE_WATER - 0.5)
    k.ghost().box("toxic_water", x - 230, y - 190, land.LAKE_WATER - 0.4, x + 230, y + 190, land.LAKE_WATER)
    emit.emit(store, "Entorno (solo imagen)")
