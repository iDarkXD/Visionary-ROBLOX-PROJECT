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
    import canal
    import kit
    import land
    import plan
    import shapes

    store = kit.Store()
    k = kit.Kit(store, "Entorno (solo imagen)").ghost()
    x0, y0, x1, y1 = land.EVERYTHING
    wave = shapes.Noise(5, (90, 1.0), (33, 0.6))
    lx, ly, _ = plan.LAKE
    shore = lambda x, y, z: z + 2.7 + max(0, math.hypot(x - lx, (y - ly) * 1.15) - 290) * 0.2 + 0.9 * wave(x * 0.9 + 400) + 0.7 * wave(y * 1.1 + 900)

    def tri(p):
        """The mud by the lake has an edge of its own, that cuts the triangles."""
        f = [shore(*q) for q in p]
        for sign, mat in ((1, "land"), (-1, "mud")):
            out = []
            for i in range(3):
                a, b, u, v = p[i], p[(i + 1) % 3], f[i] * sign, f[(i + 1) % 3] * sign
                if u >= 0:
                    out.append(a)
                if u * v < 0:
                    out.append(a + (b - a) * (u / (u - v)))
            if len(out) > 2:
                k.mesh(mat, out, [tuple(range(len(out)))])

    def cell(a, b, c, e, n):
        for i in range(n):
            for j in range(n):
                q = [np.array((a + (c - a) * (i + u) / n, b + (e - b) * (j + v) / n, 0.0)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
                for p in q:
                    edge = x0 + 1 < p[0] < x1 - 1 and y0 + 1 < p[1] < y1 - 1
                    p[2] = -0.3 if edge else canal.ground(p[0], p[1])
                tri([q[0], q[1], q[2]])
                tri([q[0], q[2], q[3]])

    for i in range(150):
        for j in range(200):
            a, e = -2000 + 20 * j, 1500 - 20 * i
            b, c = e - 20, a + 20
            if a >= x0 and c <= x1 and b >= y0 and e <= y1:
                continue
            cell(a, b, c, e, 5 if -280 < a < 20 and -760 < b < -500 else 1)
    k.box("land", -2000, -1500, -40, 2000, 1500, -30)
    rng = np.random.default_rng(8)
    for i in range(150):  # Bare earth: patches of any shape that lie on the hills.
        x, y, r = rng.uniform(-900, 900), rng.uniform(-1000, -560), rng.uniform(7, 26)
        n, noise = 26, shapes.Noise(800 + i, (r * 0.7, 0.6), (r * 0.22, 0.4), around=6.283 * r)
        ring = [(math.cos(6.283 * q / n) * (1 + 0.45 * noise(6.283 * q / n * r)), math.sin(6.283 * q / n) * (1 + 0.45 * noise(6.283 * q / n * r))) for q in range(n)]
        s, v = canal.T.where(x, y)
        if abs(v) < 26 + r and -10 < s < canal.T.long + 30:
            continue
        pts = [(x, y)] + [(x + a * r * t, y + b * r * t) for t in (0.33, 0.66, 1) for a, b in ring]
        z = [canal.ground(*q) for q in pts]
        if min(z) < -3 or y + r * 1.6 > y0:
            continue
        faces = [(0, q + 1, (q + 1) % n + 1) for q in range(n)] + [(1 + t * n + q, 1 + (t + 1) * n + q, 1 + (t + 1) * n + (q + 1) % n, 1 + t * n + (q + 1) % n) for t in (0, 1) for q in range(n)]
        k.mesh("land_grey", [(*q, h + 0.22) for q, h in zip(pts, z)], faces)
    x, y, _ = plan.LAKE
    k.box("glow_lake", x - 230, y - 190, canal.LAKE - 0.6, x + 230, y + 190, canal.LAKE - 0.5)
    k.box("toxic_water", x - 230, y - 190, canal.LAKE - 0.4, x + 230, y + 190, canal.LAKE)
    emit.emit(store, "Entorno (solo imagen)")
