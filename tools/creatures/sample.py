"""Pictures: blender -b --factory-startup --python sample.py -- out.png yaw name[:clean][@pose] ...   (`size=1024`, `span=5.6`, `flat`)"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
import bmesh
import body, characters, skins, stage, wear

a = sys.argv[sys.argv.index("--") + 1:]
opt = dict(q.split("=") for q in a if "=" in q)
a = [q for q in a if "=" not in q]
out, yaw, names = a[0], float(a[1]), a[2:]
SIZE, SPAN = int(opt.get("size", 1024)), float(opt.get("span", 5.8))
PARENT = {"UpperTorso": "LowerTorso", "Head": "UpperTorso"}
JOINT = {"LowerTorso": (0, 0, 2), "UpperTorso": (0, 0, 2.4), "Head": (0, 0, 4)}
for n, s in skins.SIDES:
    PARENT.update({n + "UpperArm": "UpperTorso", n + "LowerArm": n + "UpperArm", n + "Hand": n + "LowerArm", n + "UpperLeg": "LowerTorso", n + "LowerLeg": n + "UpperLeg", n + "Foot": n + "LowerLeg"})
    JOINT.update({n + "UpperArm": (1.5 * s, 0, 3.763), n + "LowerArm": (1.5 * s, 0.02, 3.035), n + "Hand": (1.5 * s, 0, 2.275), n + "UpperLeg": (0.5 * s, 0, 2), n + "LowerLeg": (0.5 * s, -0.02, 1.178), n + "Foot": (0.5 * s, 0, 0.252)})
POSES = {
    "rest": {},
    "walk": dict(LowerTorso=(-6, 0, 0), UpperTorso=(-8, 4, 6), Head=(6, -14, 8), RightUpperArm=(-36, 10, 0), RightLowerArm=(-22, 0, 0), LeftUpperArm=(-62, -10, 0), LeftLowerArm=(-10, 0, 0), RightUpperLeg=(-16, 0, 0), RightLowerLeg=(8, 0, 0), LeftUpperLeg=(20, 0, 0), LeftLowerLeg=(12, 0, 0)),
    "reach": dict(UpperTorso=(-6, -5, -8), Head=(2, 10, -10), RightUpperArm=(-66, 8, 0), RightLowerArm=(-8, 0, 0), LeftUpperArm=(-28, -10, 0), LeftLowerArm=(-24, 0, 0), RightUpperLeg=(16, 0, 0), RightLowerLeg=(10, 0, 0), LeftUpperLeg=(-18, 0, 0), LeftLowerLeg=(8, 0, 0)),
    "blade": dict(LowerTorso=(-4, 0, 0), UpperTorso=(-6, 0, -14), Head=(2, 0, 16), RightUpperArm=(24, 10, 0), RightLowerArm=(-26, 0, 0), LeftUpperArm=(-52, -10, 0), LeftLowerArm=(-24, 0, 0), RightUpperLeg=(22, 0, 0), RightLowerLeg=(14, 0, 0), LeftUpperLeg=(-22, 0, 0), LeftLowerLeg=(12, 0, 0)),
}


def matrices(pose):
    M = {}

    def get(p):
        if p not in M:
            j = Vector(JOINT[p])
            R = Euler([math.radians(q) for q in pose.get(p, (0, 0, 0))]).to_matrix().to_4x4()
            M[p] = (get(PARENT[p]) if p in PARENT else Matrix()) @ Matrix.Translation(j) @ R @ Matrix.Translation(-j)
        return M[p]
    turn = Matrix.Rotation(math.radians(pose.get("turn", 0)), 4, "Z")
    return {p: turn @ get(p) for p in skins.PARTS}


def image(name, data, color):
    n = data.shape[0]
    im = bpy.data.images.new(name, n, n, float_buffer=not color)
    im.colorspace_settings.name = "sRGB" if color else "Non-Color"
    px = np.ones((n, n, 4), np.float32)
    px[..., :3] = data if data.ndim == 3 else data[..., None]
    im.pixels.foreach_set(px.ravel())
    im.update()
    return im


def material(name, get):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    N = {}
    for k in ("color", "rough", "metal", "glow"):
        q = N[k] = t.nodes.new("ShaderNodeTexImage")
        q.image = image(name + k, get(k), k == "color")
    b.inputs["Specular IOR Level"].default_value = 0.35
    t.links.new(N["color"].outputs[0], b.inputs["Base Color"])
    t.links.new(N["rough"].outputs[0], b.inputs["Roughness"])
    t.links.new(N["metal"].outputs[0], b.inputs["Metallic"])
    q, k = t.nodes.new("ShaderNodeTexImage"), t.nodes.new("ShaderNodeNormalMap")
    q.image = image(name + "normal", get("normal"), False)
    k.uv_map = "UVMap"
    t.links.new(q.outputs[0], k.inputs["Color"])
    t.links.new(k.outputs[0], b.inputs["Normal"])
    t.links.new(N["color"].outputs[0], b.inputs["Emission Color"])
    t.links.new(N["glow"].outputs[0], b.inputs["Emission Strength"])
    return m


def put(name, me, M, x):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation((x, 0, 0)) @ M
    return o


t0 = time.time()
stage.reset()
GAP = float(opt.get("gap", 4.6))
tris = {}
for i, what in enumerate(names):
    name, _, pose = what.partition("@")
    name, _, clean = name.partition(":")
    K = body.Body(SIZE)
    extras = characters.ALL[name](K, clean != "clean")
    pose, _, turn = pose.partition("+")
    M = matrices(dict(POSES[pose or "rest"], turn=float(turn or 0)))
    x = (i - (len(names) - 1) / 2) * GAP
    mat = material(what, K.image)
    total = 0
    for part in skins.PARTS:
        P, N, Q, U = skins.body_mesh(part, K.rects, SIZE)
        me = bpy.data.meshes.new(what + part)
        me.from_pydata(P.tolist(), [], [list(dict.fromkeys(q)) for q in Q.tolist()])
        uv = me.uv_layers.new(name="UVMap")
        for l in me.loops:
            uv.data[l.index].uv = U[l.vertex_index]
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set_from_vertices(N.tolist())
        me.materials.append(mat)
        put(what + part, me, M[part], x)
        total += sum(len(p.vertices) - 2 for p in me.polygons)
    for e in extras:
        if isinstance(e, tuple) and e[0] == "suit":
            import suit
            for o, part, at in suit.load(e[1], e[2]):
                q = o.copy()                    # Free of its axis.
                q.parent = None
                bpy.context.scene.collection.objects.link(q)
                q.matrix_world = Matrix.Translation((x, 0, 0)) @ M[part] @ Matrix.Translation((0, 0, 3)) @ Matrix.Diagonal((-0.01, -0.01, 0.01, 1)) @ at
                total += sum(len(p.vertices) - 2 for p in o.data.polygons)
            continue
        if isinstance(e, tuple):                # A piece of the game, as it is.
            _, piece, part, how = e
            for o in wear.load(piece):
                bpy.context.scene.collection.objects.link(o)
                o.matrix_world = Matrix.Translation((x, 0, 0)) @ M[part] @ Matrix.Translation((0, 0, 3)) @ Matrix.Diagonal((-0.01, -0.01, 0.01, 1)) @ o.matrix_basis
                total += sum(len(p.vertices) - 2 for p in o.data.polygons)
                for m in o.data.materials:
                    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    for k, c in how.get("tint", {}).items():
                        if k in m.name:
                            q = next(n for n in m.node_tree.nodes if n.type == "MIX")
                            q.inputs[7].default_value = (*wear.linear(np.array(c, np.float32) / 255).tolist(), 1)
                    for k, g in how.get("glow", {}).items():
                        if k in m.name:
                            b.inputs["Emission Color"].default_value = (*wear.linear(np.array(how["tint"][k], np.float32) / 255).tolist(), 1)
                            b.inputs["Emission Strength"].default_value = g
            continue
        P, Q, U, maps = e.build()
        me = bpy.data.meshes.new(what + e.name)
        me.from_pydata(P.tolist(), [], [list(dict.fromkeys(q)) for q in Q.tolist()])
        uv = me.uv_layers.new(name="UVMap")
        for l in me.loops:
            uv.data[l.index].uv = U[l.vertex_index]
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(34 if e.kind == "bone" else 60))
        me.materials.append(material(what + e.name, maps.get))
        put(what + e.name, me, M[e.part], x)
        total += sum(len(p.vertices) - 2 for p in me.polygons)
    if "save" in opt:
        im = image("out", K.image("color"), True)
        im.filepath_raw, im.file_format = "%s_%s%s.png" % (opt["save"], name, "_sin_gore" if clean else ""), "PNG"
        im.save()
    print("MADE", what, total, "tris %.1fs" % (time.time() - t0), flush=True)
W = GAP * len(names)
stage.studio(5.4, width=max(1, len(names) * 0.75), back=(0.040, 0.044, 0.046))
for q in list(bpy.data.objects):                # Even lights along the row.
    if q.type == "LIGHT":
        bpy.data.objects.remove(q)
for name, power, size, turn in (("Key", 3.0, 12, (48, 0, -32)), ("Fill", 1.1, 60, (65, 0, 38)), ("Rim", 2.6, 8, (-55, 0, -28))):
    l = bpy.data.lights.new(name, "SUN")
    l.energy, l.angle = power, math.radians(size)
    l.color = {"Key": (1, 0.95, 0.87), "Fill": (0.75, 0.85, 1), "Rim": (0.85, 0.92, 1)}[name]
    o = bpy.data.objects.new(name, l)
    o.rotation_euler = [math.radians(v) for v in turn]
    bpy.context.scene.collection.objects.link(o)
stage.shoot(out, (0, float(opt.get("y", 0)), float(opt.get("z", 2.55))), yaw, float(opt.get("pitch", 6)), SPAN, (int(float(opt.get("h", 900)) * W / SPAN), int(opt.get("h", 900))), 32, 260)
print("DONE %.1fs" % (time.time() - t0))
