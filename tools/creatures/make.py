"""One creature ready for the game: 15 rigid parts, what grows on them, textures with and without gore, skeleton and clips.

    blender -b --factory-startup --python make.py -- name out_folder [size]

Leaves name.blend, name.json and the pictures in Texturas/<Name>/. In the .blend, the node group "Gore" has one number:
1 shows everything and 0 the version for those who turn the gore off.
"""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh, bpy
import numpy as np
from mathutils import Matrix, Vector
import body, characters, plain, rig, skins, stage, suit, wear

ANIMS = os.path.join(os.path.expanduser("~"), "OneDrive", "Escritorio", "Visionary Animations")      # Only read.
Z, X, J = "Zombi.blend", "Zombi_Mas.blend", "Jugador.blend"
CLIPS = {
    "oficinista": (Z, "Zombi_Quieto", "Zombi_Perseguir"), "granjero": (Z, "Zombi_Encorvado", "Zombi_Cojo"), "enfermera": (Z, "Zombi_Tirones", "Zombi_Zarpazo"), "semi": (Z, "Zombi_Quieto", "Zombi_Cojo"),
    "corredor": (X, "Zombi_Corredor_Quieto", "Zombi_Corredor_Correr"), "explosivo": (X, "Zombi_Explosivo_Quieto", "Zombi_Explosivo_Caminar"),
    "chillador": (X, "Zombi_Griton_Quieto", "Zombi_Griton_Grito"), "escupidor": (X, "Zombi_Griton_Caminar", "Zombi_Buscar"),
    "juggernaut": ("Juggernaut.blend", "Juggernaut_Quieto", "Juggernaut_Andar"), "jugger_enojado": ("Juggernaut_Furia.blend", "Juggernaut_Furia_Quieto", "Juggernaut_Furia_Perseguir"),
}
SPANISH = {"Hair": "Pelo", "Blade": "Espada", "Sheath": "Funda", "Claws": "Garras", "Throat": "Garganta", "SacsArm": "SacosBrazo", "Sacs": "Sacos", "LumpsArm": "BultosBrazo", "LumpsHead": "BultosCabeza", "LumpsTorso": "BultosTorso",
           "Spurs": "Espolones", "Carapace": "Caparazon", "Ears": "Orejas", "Shield": "Escudo", "Greaves": "Placas", "Shoulder": "Hombrera", "Forearm": "PlacaBrazo", "Shin": "Espinillera", "Chest": "Pecho", "Brow": "Cuernos"}
for _k in ("comun", "corredor", "explosivo", "chillador", "escupidor", "semi"):       # The simple ones move like those.
    CLIPS["simple_" + _k] = CLIPS["oficinista" if _k == "comun" else _k]
CLIPS["simple_escupidor"] = (Z, "Zombi_Quieto", "Zombi_Cojo")
name, out = sys.argv[sys.argv.index("--") + 1:][:2]
SIZE = int((sys.argv[sys.argv.index("--") + 3:] or [2048])[0])
NAME = "_".join(w.capitalize() for w in name.split("_"))
SHOTS = os.path.join(out, "Texturas", NAME)
os.makedirs(SHOTS, exist_ok=True)
t0 = time.time()
log = lambda *a: print("MADE", name, "%.1fs" % (time.time() - t0), *a, flush=True)
stage.reset()
bpy.context.scene.render.fps = 60


def es(n):
    for k, v in SPANISH.items():
        if n.startswith(k):
            return v + n[len(k):]
    return n


def picture(key, data, color, quality=92):
    """Writes a picture and gives it back read from its file."""
    n = data.shape[0]
    im = bpy.data.images.new(key, n, n, float_buffer=False)
    im.colorspace_settings.name = "sRGB" if color else "Non-Color"
    px = np.ones((n, n, 4), np.float32)
    px[..., :3] = data if data.ndim == 3 else data[..., None]
    im.pixels.foreach_set(px.ravel())
    path = os.path.join(SHOTS, key + ".jpg")
    im.file_format = "JPEG"
    im.save(filepath=path, quality=quality)
    bpy.data.images.remove(im)
    im = bpy.data.images.load(path)
    im.name = key
    im.colorspace_settings.name = "sRGB" if color else "Non-Color"
    return im


def switch():
    """The node group with the number that turns the gore on and off, one for the whole file."""
    g = bpy.data.node_groups.get("Gore")
    if not g:
        g = bpy.data.node_groups.new("Gore", "ShaderNodeTree")
        g.interface.new_socket("Gore", in_out="OUTPUT", socket_type="NodeSocketFloat")
        v, o = g.nodes.new("ShaderNodeValue"), g.nodes.new("NodeGroupOutput")
        v.name = v.label = "1 = con gore, 0 = sin gore"
        v.outputs[0].default_value = 1
        o.location = (200, 0)
        g.links.new(v.outputs[0], o.inputs[0])
        g.use_fake_user = True
    return g


def choose(t, a, b):
    """The colour of the version with gore (a) or without it (b)."""
    if b is None:
        return a
    g, m = t.nodes.new("ShaderNodeGroup"), t.nodes.new("ShaderNodeMix")
    g.node_tree, m.data_type = switch(), "RGBA"
    t.links.new(g.outputs[0], m.inputs[0])
    t.links.new(b, m.inputs[6]); t.links.new(a, m.inputs[7])
    return m.outputs[2]


def material(key, bloody, clean):
    """`bloody`, `clean`: the maps of each version, as arrays."""
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Specular IOR Level"].default_value = 0.35
    strong = max(float(bloody["glow"].max()), float(clean["glow"].max()))

    def node(k, suffix, color, v):
        q = [None, None]
        for i, d in enumerate((v(bloody), v(clean))):
            if i and np.abs(d - v(bloody)).max() < 0.004:       # The same in both versions.
                break
            n = q[i] = t.nodes.new("ShaderNodeTexImage")
            n.image = picture("%s%s_%s" % (key, "_SinGore" if i else "", suffix), d, color, 95 if k == "normal" else 92)
            n.location = (-900 - 300 * i, 300 - 300 * ("color", "normal", "rough", "metal", "glow").index(k))
        return choose(t, q[0].outputs[0], q[1] and q[1].outputs[0])
    t.links.new(node("color", "Color", True, lambda a: a["color"]), b.inputs["Base Color"])
    color = b.inputs["Base Color"].links[0].from_socket
    t.links.new(node("rough", "Roughness", False, lambda a: a["rough"]), b.inputs["Roughness"])
    if max(bloody["metal"].max(), clean["metal"].max()) > 0.05:
        t.links.new(node("metal", "Metalness", False, lambda a: a["metal"]), b.inputs["Metallic"])
    n = t.nodes.new("ShaderNodeNormalMap")
    n.uv_map = "UVMap"
    t.links.new(node("normal", "Normal", False, lambda a: a["normal"]), n.inputs["Color"])
    t.links.new(n.outputs[0], b.inputs["Normal"])
    if strong > 0.02:
        x = t.nodes.new("ShaderNodeMath")
        x.operation, x.inputs[1].default_value = "MULTIPLY", strong
        t.links.new(node("glow", "Emissive", False, lambda a: a["glow"] / strong), x.inputs[0])
        t.links.new(color, b.inputs["Emission Color"])
        t.links.new(x.outputs[0], b.inputs["Emission Strength"])
    return m


# ---------------------------------------------------------------------------------------- What it is made of
KINDS = ("color", "normal", "rough", "metal", "glow")
size = min(SIZE, 1024) if name.startswith("jugger") else SIZE           # Almost all of it is under the suit.
V = []
for gore in (True, False):
    K = body.Body(size)
    ex = (plain.ALL[name[7:]] if name.startswith("simple_") else characters.ALL[name])(K, gore)
    V.append(({k: K.image(k) for k in KINDS}, [(e, None if isinstance(e, tuple) else e.build()) for e in ex]))
    rects = K.rects
    del K
    log("painted", "gore" if gore else "clean")
src = rig.source(ANIMS, CLIPS.get(name, (J,))[0])
JOINT = {"LowerTorso": (0, 0, 2), "UpperTorso": (0, 0, 2.4), "Head": (0, 0, 4)}
for n, s in skins.SIDES:
    JOINT.update({n + "UpperArm": (1.5 * s, 0, 3.763), n + "LowerArm": (1.5 * s, 0.02, 3.035), n + "Hand": (1.5 * s, 0, 2.275), n + "UpperLeg": (0.5 * s, 0, 2), n + "LowerLeg": (0.5 * s, -0.02, 1.178), n + "Foot": (0.5 * s, 0, 0.252)})
bones = rig.armature(NAME, src, JOINT)
tris = {}


def put(key, me, part, at=None):
    """Hangs a mesh from its bone, whole."""
    o = bpy.data.objects.new(NAME + "_" + key, me)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = at or Matrix()
    o.parent = bones
    o.vertex_groups.new(name=part).add(range(len(me.vertices)), 1.0, "REPLACE")
    o.modifiers.new("Rig", "ARMATURE").object = bones
    o["Parte"] = part
    tris[o.name] = sum(len(p.vertices) - 2 for p in me.polygons)
    return o


SPACE = Matrix.Translation((0, 0, 3)) @ Matrix.Diagonal((-0.01, -0.01, 0.01, 1))       # From the space of the suits to ours.
mat = material(NAME + "_Cuerpo", V[0][0], V[1][0])
for part in skins.PARTS:
    P, N, Q, U = skins.body_mesh(part, rects, size)
    if name.startswith("jugger") and part != "Head" and not (name == "jugger_enojado" and "Left" in part and ("Arm" in part or "Hand" in part)):
        c = (P.min(0) + P.max(0)) / 2           # Under the suit it is thinner, so that it does not come out at the knees.
        P = c + (P - c) * (0.84, 0.84, 0.97)
    me = bpy.data.meshes.new(NAME + "_" + part)
    me.from_pydata(P.tolist(), [], [list(dict.fromkeys(q)) for q in Q.tolist()])
    uv = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        uv.data[l.index].uv = U[l.vertex_index]
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(mat)
    put(part, me, part)
log("body")

for (e, a), (e2, a2) in zip(V[0][1], V[1][1]):
    if isinstance(e, tuple) and e[0] == "suit":
        A = suit.load(True, e[2])
        done = set()
        for o, part, at in A:
            for q in o.material_slots:
                m = q.material
                if m.name in done:
                    continue
                done.add(m.name)
                t = m.node_tree
                mix = next(n for n in t.nodes if n.type == "MIX")
                old = mix.inputs[6].links[0].from_node
                new = t.nodes.new("ShaderNodeTexImage")
                new.image = suit.used(old.image["de"], False)
                t.links.new(choose(t, old.outputs[0], new.outputs[0]), mix.inputs[6])
            k = o.name.split(".")[0] + ("_D" if part.startswith("Right") else "_I") * (("Shoulder" in o.name) or ("ArmGuard" in o.name) or ("GrenadeRow" in o.name))
            if NAME + "_" + k in tris:
                k += "2"
            me = o.data
            slots = [q.material for q in o.material_slots]
            me = me.copy()
            for i, m in enumerate(slots):
                me.materials[i] = m
            put(k, me, part, SPACE @ at)
        for im in [i for i in bpy.data.images if "_Usado" in i.name]:       # Its pictures, with the others.
            key = im.name
            p = os.path.join(SHOTS, key + ".jpg")
            im.file_format = "JPEG"
            im.save(filepath=p, quality=92, save_copy=True)
            im.filepath, im.source, im.name = p, "FILE", key
            im.reload()
        log("suit", len(A))
        continue
    if isinstance(e, tuple):
        _, piece, part, how = e
        for o in wear.load(piece):
            for m in o.data.materials:
                b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                for k, c in how.get("tint", {}).items():
                    if k in m.name:
                        next(n for n in m.node_tree.nodes if n.type == "MIX").inputs[7].default_value = (*wear.linear(np.array(c, np.float32) / 255).tolist(), 1)
                for k, g in how.get("glow", {}).items():
                    if k in m.name:
                        b.inputs["Emission Color"].default_value = (*wear.linear(np.array(how["tint"][k], np.float32) / 255).tolist(), 1)
                        b.inputs["Emission Strength"].default_value = g
            at = o.matrix_basis.copy()
            put(o.name.split(".")[0], o.data, part, SPACE @ at)
            bpy.data.objects.remove(o)
        continue
    P, Q, U, maps = a
    assert e.name == e2.name and np.allclose(P, a2[0]), "The two versions of %s are not the same" % e.name
    k = es(e.name)
    me = bpy.data.meshes.new(NAME + "_" + k)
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
    me.materials.append(material(NAME + "_" + k, maps, a2[3]))
    put(k, me, e.part)
log("pieces", len(tris), "tris", sum(tris.values()), "most", max(tris.values()))

# ---------------------------------------------------------------------------------------- Clips
branch = name.split("_")[0]
clips = CLIPS.get(name, (J, "Jugador_Quieto", "Jugador_Correr" if branch in ("segador", "inicial") else "Jugador_Caminar"))[1:]
made = [rig.copy_clip(src, bones, bpy.data.actions[c], JOINT, 2, NAME + "__" + c).name for c in clips]
arm = src.data
bpy.data.objects.remove(src)
bpy.data.armatures.remove(arm)
for a in list(bpy.data.actions):
    if a.name not in made:
        bpy.data.actions.remove(a)
bones.animation_data.action = bpy.data.actions[made[0]]
if bpy.data.actions[made[0]].slots:
    bones.animation_data.action_slot = bpy.data.actions[made[0]].slots[0]
bpy.ops.outliner.orphans_purge(do_recursive=True)
json.dump(dict(name=NAME, clips=made, tris=tris), open(os.path.join(out, name + ".json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + ".blend"), compress=True)
log("saved", len(bpy.data.images), "pictures")
