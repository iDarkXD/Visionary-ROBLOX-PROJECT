"""Blender side: meshes from sculpts, the material, and the studio for the pictures."""
import math

import bpy
import numpy as np


def normals(P, Q):
    t = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]])
    n = np.zeros_like(P)
    for i in range(4):
        for a in range(3):
            n[:, a] += np.bincount(Q[:, i], t[:, a], len(P)).astype(np.float32)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def mesh(name, P, Q):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    k = Q.shape[1]
    me.loops.add(Q.size)
    me.loops.foreach_set("vertex_index", Q.astype(np.int32).ravel())
    me.polygons.add(len(Q))
    me.polygons.foreach_set("loop_start", np.arange(0, Q.size, k, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(Q), bool))
    me.update(calc_edges=True)
    return me


def attribute(me, name, data):
    if data.ndim == 2:
        a = me.attributes.new(name, "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([data, np.ones((len(data), 1))], 1).astype(np.float32).ravel())
    else:
        a = me.attributes.new(name, "FLOAT", "POINT")
        a.data.foreach_set("value", data.astype(np.float32))


def ball(c, r, n=72):
    """A sphere of quads, for eyes: they need more detail than the rest."""
    u, v = np.meshgrid(np.linspace(0, 2 * math.pi, n * 2, endpoint=False), np.linspace(1e-3, math.pi - 1e-3, n), indexing="ij")
    P = np.stack([np.sin(v) * np.cos(u), np.cos(v), np.sin(v) * np.sin(u)], -1).reshape(-1, 3) * r + np.asarray(c)
    i, j = np.meshgrid(np.arange(n * 2), np.arange(n - 1), indexing="ij")
    a, b = i * n + j, ((i + 1) % (n * 2)) * n + j
    Q = np.stack([b, b + 1, a + 1, a], -1).reshape(-1, 4)
    return P.astype(np.float32), Q.astype(np.int32)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device = "GPU"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    return s


def sculpt_material():
    m = bpy.data.materials.new("Sculpt")
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes, t.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")

    def at(name):
        n = N.new("ShaderNodeAttribute")
        n.attribute_name = name
        return n
    col, ro, gl, me, ki = (at(k) for k in ("Col", "Rough", "Glow", "Metal", "Kind"))
    geo = N.new("ShaderNodeNewGeometry")

    def tex(scale, detail=3):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
        L.new(geo.outputs["Position"], n.inputs["Vector"])
        return n

    def math_(op, a, b_, c=None):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b_, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    pores, grain = tex(46, 4), tex(12, 6)
    grainy = tex(120, 2)
    cloth = math_("SUBTRACT", 1, math_("MINIMUM", math_("ABSOLUTE", math_("SUBTRACT", ki.outputs["Fac"], 1), 0), 1))
    height = math_("ADD", math_("MULTIPLY", pores.outputs[0], 1), math_("MULTIPLY", math_("MULTIPLY", grainy.outputs[0], 0.7), cloth))
    hard = math_("MINIMUM", math_("MAXIMUM", math_("SUBTRACT", ki.outputs["Fac"], 1), 0), 1)
    height = math_("MULTIPLY", height, math_("SUBTRACT", 1, math_("MULTIPLY", hard, 0.72)))
    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.012
    L.new(height, bump.inputs["Height"])
    L.new(bump.outputs[0], b.inputs["Normal"])
    mix = N.new("ShaderNodeVectorMath")
    mix.operation = "SCALE"
    L.new(col.outputs["Color"], mix.inputs[0])
    L.new(math_("ADD", math_("MULTIPLY", grain.outputs[0], 0.7), math_("ADD", math_("MULTIPLY", pores.outputs[0], 0.5), 0.40)), mix.inputs["Scale"])
    L.new(mix.outputs[0], b.inputs["Base Color"])
    L.new(ro.outputs["Fac"], b.inputs["Roughness"])
    L.new(me.outputs["Fac"], b.inputs["Metallic"])
    L.new(mix.outputs[0], b.inputs["Emission Color"])
    L.new(gl.outputs["Fac"], b.inputs["Emission Strength"])
    return m


def light(name, at, to, size, power, color):
    from mathutils import Vector
    d = bpy.data.lights.new(name, "AREA")
    d.size, d.energy, d.color = size, power, color
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return o


def studio(h=5.4, floor=True, width=1.0, back=(0.028, 0.030, 0.028)):
    s = bpy.context.scene
    w = bpy.data.worlds.new("W")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.055, 0.060, 0.062, 1)
    k = h / 5.4
    light("Key", (-5.5 * k * width, -7 * k, 8 * k), (0, 0, 2.8 * k), 3.0, 1150 * k * k * width, (1.0, 0.93, 0.82))
    light("Fill", (7 * k * width, -6 * k, 3.5 * k), (0, 0, 2.6 * k), 5.0, 340 * k * k * width, (0.70, 0.82, 1.0))
    light("Rim", (4.5 * k * width, 6 * k, 7 * k), (0, 0, 3.2 * k), 2.5, 1100 * k * k * width, (0.80, 0.90, 1.0))
    light("RimL", (-5 * k * width, 5.5 * k, 5 * k), (0, 0, 3 * k), 3.0, 420 * k * k * width, (1.0, 0.78, 0.55))
    if floor:
        # It curves up behind them.
        t = np.linspace(0, math.pi / 2, 16)
        r = 7 * k
        line = [(-45 * k, 0)] + [(6 * k + r * math.sin(a), r - r * math.cos(a)) for a in t] + [(6 * k + r, 50 * k)]
        P = np.array([(x, y, z) for y, z in line for x in (-70 * k * width, 70 * k * width)], np.float32)
        me = mesh("Floor", P, np.array([[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(line) - 1)]))
        o = bpy.data.objects.new("Floor", me)
        s.collection.objects.link(o)
        m = bpy.data.materials.new("Floor")
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*back, 1)
        b.inputs["Roughness"].default_value = 0.75
        me.materials.append(m)


def shoot(path, at=(0, 0, 2.7), yaw=0, pitch=4, span=6.0, res=(700, 1000), samples=48, lens=85):
    """`span`: studs that fit from top to bottom."""
    from mathutils import Vector
    s = bpy.context.scene
    cam = bpy.data.objects.get("Cam")
    if not cam:
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        s.collection.objects.link(cam)
    s.camera = cam
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height, cam.data.lens = 36, lens
    dist = span * lens / 36
    a, b = math.radians(yaw), math.radians(pitch)
    cam.location = Vector(at) + Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) * dist
    cam.rotation_euler = (Vector(at) - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = res[0], res[1], 100
    s.cycles.samples, s.cycles.use_denoising = samples, True
    s.render.image_settings.file_format = "PNG" if path.endswith("png") else "JPEG"
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def sculpt_object(name, S, lo, hi, h, painter, material=None, fine=None, eyes=None):
    """Mesh of a sculpt with its colours. `fine`: (z, h), smaller cells from that height up."""
    if fine:
        P, Q = S.mesh(lo, (hi[0], hi[1], fine[0] + 0.03), h)
        P2, Q2 = S.mesh((-fine[2], lo[1], fine[0]), (fine[2], hi[1], hi[2]), fine[1])
        P, Q = np.concatenate([P, P2]), np.concatenate([Q, Q2 + len(P)])
        # Shoulders that rise over the neck, at both sides of the fine part.
        for a, b in ((lo[0], 0.03 - fine[2]), (fine[2] - 0.03, hi[0])):
            if b - a > 2 * h:
                P2, Q2 = S.mesh((a, lo[1], fine[0]), (b, hi[1], hi[2]), h)
                if len(P2):
                    P, Q = np.concatenate([P, P2]), np.concatenate([Q, Q2 + len(P)])
    else:
        P, Q = S.mesh(lo, hi, h)
    if eyes is not None:
        for q in (-1, 1):
            E = ball(eyes(eyes.ex * q, eyes.ey, eyes.ez), eyes.er * eyes.s + 0.0012)
            Q = np.concatenate([Q, E[1] + len(P)])
            P = np.concatenate([P, E[0]])
    N = normals(P, Q)
    k = painter(P, N)
    me = mesh(name, P, Q)
    for a, v in (("Col", k.color), ("Rough", k.rough), ("Glow", k.glow), ("Metal", k.metal), ("Kind", k.kind)):
        attribute(me, a, v)
    me.materials.append(material or bpy.data.materials.get("Sculpt") or sculpt_material())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o, k
