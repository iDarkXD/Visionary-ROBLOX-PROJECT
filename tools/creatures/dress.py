"""Puts real pieces of the game on a creature, as the game does: each mesh hangs from its part of the body."""
import bpy
import numpy as np
from mathutils import Matrix

import wear

SPACE = Matrix.Translation((0, 0, 3)) @ Matrix.Diagonal((-0.01, -0.01, 0.01, 1))
DIRTY = (0.60, 0.54, 0.45)                      # Only a colour over the piece: it needs no new pictures.
MODULES = ("_FS", "_BS", "_F1", "_B1", "_CS")   # What is seen only with plates and modules on.

HATS = ("Hat", "Cap", "Hood", "Balaclava", "HelmetFAST", "HelmetMICH", "BlackOpsHelmet")       # Nothing of the hair is seen under them.


def cover(bones, clothes):
    """Hides the arms and legs that the clothes cover whole, as the game should: at a bent knee their corners come out of the cloth."""
    tall = lambda o: (min(v.co.z for v in o.data.vertices), max(v.co.z for v in o.data.vertices))
    gone = []
    for b in [o for o in bones.children if o.type == "MESH" and "Prenda" not in o]:
        part = b.get("Parte", "")
        if not any(k in part for k in ("Upper", "Lower")) or "Torso" in part or not b.name.split(".")[0].endswith(part):
            continue
        low, high = tall(b)
        for o in clothes:
            if o["Parte"] == part:
                z0, z1 = tall(o)
                if z0 < low + 0.28 and z1 > high - 0.12:
                    b.hide_render = b.hide_viewport = True
                    gone.append(part)
                    break
    return gone


def put_on(bones, pieces, size=1024, dirt=DIRTY, collection=None):
    """`pieces`: names, or name@Variant for one of its other colours. Returns the meshes."""
    out, seen = [], set()
    for spec in pieces:
        piece, _, variant = spec.partition("@")
        for o in wear.load(piece):
            if o.name.split(".")[0].endswith(MODULES):
                bpy.data.objects.remove(o)
                continue
            at, part = o.matrix_basis.copy(), o.name.split("_")[0]
            for m in o.data.materials:
                if m.name in seen:
                    continue
                seen.add(m.name)
                for n in m.node_tree.nodes:
                    if n.type == "MIX":
                        c = n.inputs[7].default_value
                        n.inputs[7].default_value = (*[a * b for a, b in zip(c[:3], dirt)], 1)
                    if n.type == "TEX_IMAGE" and n.image:
                        im = n.image
                        if variant and im.filepath.endswith("_Color.jpg"):
                            im = n.image = bpy.data.images.load(bpy.path.abspath(im.filepath, library=im.library)[:-4] + "_" + variant + ".jpg", check_existing=True)
                        if im.size[0] > size:
                            im.scale(size, size)
                            im.pack()
            (collection or bpy.context.scene.collection).objects.link(o)
            o.name = "%s_%s" % (bones.name.split(".")[0], piece + "_" + o.name.split(".")[0])
            o.parent, o.matrix_parent_inverse = None, Matrix()
            o.data = o.data.copy()
            o.data.transform(SPACE @ at)
            if (SPACE @ at).determinant() < 0:
                o.data.flip_normals()
            o.matrix_basis = Matrix()
            o.parent = bones
            o.vertex_groups.clear()
            o.vertex_groups.new(name=part).add(range(len(o.data.vertices)), 1.0, "REPLACE")
            o.modifiers.new("Rig", "ARMATURE").object = bones
            o["Parte"], o["Prenda"] = part, piece
            out.append(o)
    cover(bones, out)
    if any(p.partition("@")[0].endswith(HATS) for p in pieces):
        for o in bones.children:
            if o.name.split(".")[0].endswith("_Pelo"):
                o.hide_render = o.hide_viewport = True
    return out
