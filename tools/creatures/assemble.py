"""All the finished ones in one file, in a row, with their pictures inside.

    blender -b --factory-startup --python assemble.py -- zombies|mutations builds_folder out_folder
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import dress, stage

GAME_SIZE = 1.65        # That of the juggernauts in ZombieKinds.lua.
SETS = {
    "zombies": ("Visionary_Zombies", [("oficinista", "Zombi (oficinista)"), ("granjero", "Zombi (granjero)"), ("enfermera", "Zombi (enfermera)"), ("semi", "Semi convertido"), ("corredor", "Corredor"),
                                      ("explosivo", "Explosivo"), ("chillador", "Chillador"), ("escupidor", "Escupidor"), ("juggernaut", "Juggernaut"), ("jugger_enojado", "Jugger enojado")]),
    "mutations": ("Visionary_Mutaciones", [("inicial", "Inicial"), ("progresion", "Progresión")] + [
        ("%s_%s" % (b, f), "%s: %s" % (B, F)) for b, B in (("segador", "Segador"), ("nocturno", "Nocturno"), ("coloso", "Coloso")) for f, F in (("medio", "punto medio"), ("avanzado", "avanzada"), ("mutante", "mutante"))]),
}
SETS["simple"] = ("Visionary_Zombies_Sencillos", [("simple_comun", "Zombi común"), ("simple_corredor", "Corredor"), ("simple_explosivo", "Explosivo"), ("simple_chillador", "Chillador"), ("simple_escupidor", "Escupidor"), ("simple_semi", "Semi convertido")]
                  + [("simple_" + k, l + " vestido", w) for k, l, w in (
                      ("comun", "Zombi común", "ScrubTop DressPants HunterBoots"), ("corredor", "Corredor", "CombatShirt CamoPants DesertBoots FingerlessGloves"), ("explosivo", "Explosivo", "FirefighterJacket FirefighterPants RubberBoots"),
                      ("chillador", "Chillador", "ParamedicJacket ScrubPants Clogs"), ("escupidor", "Escupidor", "SuitJacket DressPants DressShoes"), ("semi", "Semi convertido", "HunterJacket HunterPants HunterBoots"))])
which, src, out = sys.argv[sys.argv.index("--") + 1:][:3]
title, items = SETS[which]
scene = stage.reset()
scene.render.fps = 60
x, gore, worst = 0.0, None, 0
for key, label, *wears in items:
    with bpy.data.libraries.load(os.path.join(src, key + ".blend"), link=False) as (a, b):
        b.objects, b.actions = a.objects, a.actions
    col = bpy.data.collections.new(label)
    scene.collection.children.link(col)
    for o in b.objects:
        if o.type in ("MESH", "ARMATURE"):
            col.objects.link(o)
    r = next(o for o in b.objects if o.type == "ARMATURE")
    clothes = dress.put_on(r, wears[0].split(), 1024, collection=col) if wears else []
    for a in b.actions:
        a.use_fake_user = True
    for g in [g for g in bpy.data.node_groups if g.name.split(".")[0] == "Gore"]:      # One switch for all.
        if not gore:
            gore = g
        elif g != gore:
            g.user_remap(gore)
            bpy.data.node_groups.remove(g)
    big = GAME_SIZE if key.startswith("jugger") else 1.0
    half = 2.4 * big
    x += half
    r.location, r.scale = (x, 0, 0), (big,) * 3
    c = bpy.data.curves.new("Nombre " + label, "FONT")
    c.body, c.size, c.align_x = label, 0.42, "CENTER"
    t = bpy.data.objects.new("Nombre " + label, c)
    t.location = (x, -2.0 * big, 0.02)
    col.objects.link(t)
    x += half
    worst = max([worst] + [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in list(b.objects) + clothes if o.type == "MESH"])
for name, power, turn in (("Luz", 3.0, (48, 0, -32)), ("Relleno", 1.1, (65, 0, 38)), ("Contraluz", 2.6, (-55, 0, -28))):
    l = bpy.data.lights.new(name, "SUN")
    l.energy = power
    o = bpy.data.objects.new(name, l)
    o.rotation_euler = [math.radians(v) for v in turn]
    scene.collection.objects.link(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
lost = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath, library=i.library))]
assert not lost, lost
once = {}                                       # The same file is brought in by several materials.
for i in [i for i in bpy.data.images if i.source == "FILE"]:
    k = (os.path.normcase(os.path.normpath(bpy.path.abspath(i.filepath, library=i.library))), i.colorspace_settings.name)
    if k in once:
        i.user_remap(once[k])
        bpy.data.images.remove(i)
    else:
        once[k] = i
bpy.ops.file.pack_all()
for i in bpy.data.images:
    i.filepath_raw = "//Texturas/" + os.path.basename(i.filepath.replace("\\", "/"))
os.makedirs(out, exist_ok=True)
path = os.path.join(out, title + ".blend")
bpy.ops.wm.save_as_mainfile(filepath=path, compress=False)
print("DONE", title, len(items), "creatures", len(bpy.data.images), "pictures", len(bpy.data.actions), "clips; the biggest mesh has", worst, "triangles;", os.path.getsize(path) >> 20, "MB; switches", sum(g.name.startswith("Gore") for g in bpy.data.node_groups))
