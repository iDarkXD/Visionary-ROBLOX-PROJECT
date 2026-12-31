"""One image for the small things. A floor of a building had some 38 materials, each one a mesh of its own, and most of them were a few handles, cups and
papers. Here what is small goes to a palette: an image where each material has its square, with its own texture and dye, so that all of it is one mesh.
What is large, clear or shines keeps its material, as an image that repeats cannot be in a palette.

There are three: cloth and plastics, wood and stone, and metal. They are saved where SAVE says, next to the model: they are the images to upload."""

import os

import bpy
import numpy as np

import base  # noqa: F401
import kit
import mats

SIDE, SQUARE, EDGE = 2048, 204, 10  # Pixels: of the image, of each square, and of what is repeated around its texture so that far ones do not mix.
METAL = ("Acero", "Aluminio", "Laton", "Chapa", "Hierro", "Metal", "Blindaje", "BunkerAcero", "BunkerMamparo", "Plancha", "Cobre", "Bronce", "Rejilla", "Cromo", "Titanio")
SOFT = ("Plastico", "Tejido", "Carton", "Cuero", "Lona", "Alfombra", "Goma", "Espuma", "Neon", "Cristal", "Ceramica", "Hojarasca", "Pasto", "Ceniza", "Tierra")
SHINE = {"palette_soft": (0.7, 0.0), "palette_wall": (0.85, 0.0), "palette_metal": (0.45, 0.65)}  # Roughness and metalness
ONE = 1.35  # Tiles that a piece can have of side: more would be seen stretched.
THIN = 0.35  # Unless it is thinner than this: a rail, a cable.
slots = {n: {} for n in SHINE}
swatches = {}


def which(mat):
    """The palette where a material goes, or None if it has to be itself."""
    if mat not in mats.TABLE or mat in SHINE or mats.CLEAR.get(mat) or mats.whole(mat):
        return None
    return next((n for n, of in (("palette_metal", METAL), ("palette_soft", SOFT)) if mats.TABLE[mat][0].startswith(of)), "palette_wall")


def small(mat, points):
    d = np.sort(points.max(0) - points.min(0)) / mats.scale(mat)
    return d[1] <= ONE and (d[2] <= ONE or d[1] <= THIN)


def slot(mat):
    of = slots[which(mat)]
    if mat not in of:
        of[mat] = len(of)
        if len(of) > (SIDE // SQUARE) ** 2:
            raise SystemExit("The palette is full")
    return of[mat]


def corners(local, f):
    p = local[list(f)]
    n = np.abs(np.cross(p, np.roll(p, -1, 0)).sum(0))
    axis = int(np.argmax(n))
    return p[:, (1, 2)] if axis == 0 else p[:, (0, 2)] if axis == 1 else p[:, (0, 1)]


def placed(mat, solid):
    """The same piece, with its faces on the square of its material."""
    local, world, faces, uv = solid
    n, across = slot(mat), SIDE // SQUARE
    scale, inner = mats.scale(mat), (SQUARE - 2 * EDGE) / SIDE
    x0, y0 = (n % across) * SQUARE / SIDE + EDGE / SIDE, (n // across) * SQUARE / SIDE + EDGE / SIDE
    out = []
    for i, f in enumerate(faces):
        q = np.asarray(uv[i], float) / scale if uv is not None else corners(local, f) / scale
        low, size = q.min(0), np.ptp(q, 0)
        k = np.maximum(size, 1)
        at = np.minimum(low - np.floor(low), 1 - np.minimum(size, 1))
        out.append(((q - low) / k + at) * inner + (x0, y0))
    return local, world, faces, out


def sort(solids):
    """solids: {material: pieces} of a zone or a prop. The same, with what is small in the palettes. A material that is needed as itself for something large
    keeps what is small too, as that costs nothing."""
    out, moved = {}, {}
    for mat, group in solids.items():
        to = which(mat)
        if to and all(small(mat, s[0]) for s in group):
            moved.setdefault(to, []).extend((mat, s) for s in group)
        else:
            out[mat] = list(group)
    for to, group in moved.items():
        out[to] = [placed(mat, s) for mat, s in group]
    return out


def square(mat):
    """The texture of a material with its dye, small, repeated a bit around."""
    texture, dye, _ = mats.TABLE[mat]
    m = SQUARE - 2 * EDGE
    if texture not in swatches:
        image = bpy.data.images.load(mats._find(texture + "_0_Color"), check_existing=False)
        w, h = image.size
        a = np.empty(w * h * 4, np.float32)
        image.pixels.foreach_get(a)
        a = a.reshape(h, w, 4)[..., :3]
        bpy.data.images.remove(image)
        a = np.where(a < 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
        s = max(1, min(w, h) // m)
        rows, cols = (np.arange(m) * h // m), (np.arange(m) * w // m)
        swatches[texture] = sum(a[(rows + i) % h][:, (cols + j) % w] for i in range(s) for j in range(s)) / (s * s)
    a = swatches[texture] * (np.array(mats.linear(dye)) if dye else 1)
    return np.pad(a, ((EDGE, EDGE), (EDGE, EDGE), (0, 0)), "wrap")


def paint():
    """The images, once it is known what is in them."""
    for name, of in slots.items():
        if name not in mats.made:
            continue
        a = np.full((SIDE, SIDE, 4), 1, np.float32)
        a[..., :3] = 0.2
        for mat, n in of.items():
            i, j = divmod(n, SIDE // SQUARE)
            s = square(mat)
            a[i * SQUARE : (i + 1) * SQUARE, j * SQUARE : (j + 1) * SQUARE, :3] = np.where(s < 0.0031308, s * 12.92, 1.055 * np.maximum(s, 1e-6) ** (1 / 2.4) - 0.055)
        image = bpy.data.images[name]
        image.pixels.foreach_set(a.ravel())
        image.update()
        if os.environ.get("SAVE"):
            image.filepath_raw = os.path.join(os.path.dirname(os.environ["SAVE"]), {"palette_soft": "Paleta_Mate.png", "palette_wall": "Paleta_Muros.png", "palette_metal": "Paleta_Metal.png"}[name])
            image.file_format = "PNG"
            image.save()
        image.pack()
        print("palette", name, len(of), "materials")


def materials():
    for name, (rough, metal) in SHINE.items():
        mats.TABLE[name] = (name, None, 1)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nodes, links = m.node_tree.nodes, m.node_tree.links
        shader = nodes["Principled BSDF"]
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.new(name, SIDE, SIDE)
        links.new(node.outputs["Color"], shader.inputs["Base Color"])
        shader.inputs["Roughness"].default_value, shader.inputs["Metallic"].default_value = rough, metal
        m["roblox_transparency"], m["roblox_material"], m["roblox_variant"], m["roblox_color"], m["roblox_picture"] = 0.0, "Metal" if metal else "SmoothPlastic", "", "FFFFFF", name
        mats.made[name] = m


_full, _get = mats.full_name, mats.get
mats.full_name = lambda name: name if name in SHINE else _full(name)
mats.get = lambda name: mats.made[name] if name in SHINE else _get(name)
