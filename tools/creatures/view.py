"""Pictures of the finished ones: blender -b --factory-startup --python view.py -- out.png folder name[:clean][:clip,frame][:hide=Espada] ... (`gap=`, `span=`, `turn=`, `h=`)"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import dress, stage
a = sys.argv[sys.argv.index("--") + 1:]
opt = dict(q.split("=", 1) for q in a if "=" in q and ":" not in q)
a = [q for q in a if "=" not in q or ":" in q]
out, folder, names = a[0], a[1], a[2:]
scene = stage.reset()
GAP, SPAN = float(opt.get("gap", 4.6)), float(opt.get("span", 6.4))
turns = [float(t) for t in opt.get("turn", "-20").split(",")]
rigs = []
for i, w in enumerate(names):
    name, *more = w.split(":")
    with bpy.data.libraries.load(os.path.join(folder, name + ".blend")) as (p, q):
        q.objects, q.actions = p.objects, p.actions
    obs = [o for o in q.objects if o]
    r = next(o for o in obs if o.type == "ARMATURE")
    clean = "clean" in more
    hide = [k[5:] for k in more if k.startswith("hide=")]
    clip = next((k for k in more if "," in k and "=" not in k), "0,20").split(",")
    # Each version has a switch of its own here, to see both at once.
    seen = set()
    for o in obs:
        if o.type == "MESH" and any(o.name.split(".")[0].endswith(k) for k in hide):
            continue
        scene.collection.objects.link(o)
        o.hide_render = o.type != "MESH"
        for s in o.material_slots:
            if s.material.name in seen:
                continue
            seen.add(s.material.name)
            for n in s.material.node_tree.nodes:
                if n.type == "GROUP":
                    key = "Gore_no" if clean else "Gore_yes"
                    g = bpy.data.node_groups.get(key)
                    if not g:
                        g = n.node_tree.copy()
                        g.name = key
                        next(x for x in g.nodes if x.type == "VALUE").outputs[0].default_value = 0 if clean else 1
                    n.node_tree = g
    for k in more:
        if k.startswith("wear="):
            for o in dress.put_on(r, k[5:].split("+"), int(opt.get("cloth", 1024))):
                o.hide_render = False
            print('DONE', name, 'covered', [o.name.split('_')[-1] for o in r.children if o.hide_render])
    act = [x for x in q.actions if x][int(clip[0])]
    r.animation_data.action = act
    if act.slots:
        r.animation_data.action_slot = act.slots[0]
    r.location, r.rotation_euler = ((i - (len(names) - 1) / 2) * GAP, 0, 0), (0, 0, math.radians(turns[i % len(turns)]))
    r.scale = (float(opt.get("scale", 1)),) * 3
    rigs.append((r, int(clip[1])))
M = {}
for r, f in rigs:
    scene.frame_set(f)
    M[r.name] = {b.name: b.matrix_basis.copy() for b in r.pose.bones}
for r, f in rigs:
    r.animation_data_clear()
    if opt.get("rest"):
        for b in r.pose.bones:
            b.matrix_basis.identity()
        continue
    for b in r.pose.bones:
        b.matrix_basis = M[r.name][b.name]
bpy.context.view_layer.update()
lost = [i.name for i in bpy.data.images if i.type == "IMAGE" and i.users and not i.has_data and not os.path.exists(bpy.path.abspath(i.filepath, library=i.library))]
if lost:
    print("Error: pictures missing", len(lost), lost[:4])
W = GAP * len(names)
stage.studio(5.4, width=max(1, len(names) * 0.75), back=(0.040, 0.044, 0.046))
for q in list(bpy.data.objects):
    if q.type == "LIGHT":
        bpy.data.objects.remove(q)
for name, power, size, turn in (("Key", 3.0, 12, (48, 0, -32)), ("Fill", 1.1, 60, (65, 0, 38)), ("Rim", 2.6, 8, (-55, 0, -28))):
    l = bpy.data.lights.new(name, "SUN")
    l.energy, l.angle = power, math.radians(size)
    l.color = {"Key": (1, 0.95, 0.87), "Fill": (0.75, 0.85, 1), "Rim": (0.85, 0.92, 1)}[name]
    o = bpy.data.objects.new(name, l)
    o.rotation_euler = [math.radians(v) for v in turn]
    scene.collection.objects.link(o)
if opt.get("labels"):
    m = bpy.data.materials.new("Texto")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = (0.85, 0.83, 0.76, 1)
    b.inputs["Emission Strength"].default_value = 0.8
    for i, w in enumerate(opt["labels"].split("|")):
        c = bpy.data.curves.new("t%d" % i, "FONT")
        c.body, c.size, c.align_x = w, 0.34 * SPAN / 6.4 * float(opt.get("ls", 1)), "CENTER"
        c.materials.append(m)
        o = bpy.data.objects.new("t%d" % i, c)
        o.location, o.rotation_euler = ((i - (len(names) - 1) / 2) * GAP, float(opt.get("ly", -2.6)), float(opt.get("lz", 0.13))), (math.radians(84), 0, 0)
        scene.collection.objects.link(o)
H = int(opt.get("h", 900))
stage.shoot(out, (0, float(opt.get("y", 0)), float(opt.get("z", 2.55))), float(opt.get("yaw", 0)), float(opt.get("pitch", 6)), SPAN, (int(H * W / SPAN), H), int(opt.get("samples", 32)), 260)
print("DONE", os.path.basename(out))
