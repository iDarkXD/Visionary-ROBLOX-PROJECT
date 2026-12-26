"""What the plant takes from the generator of the air base (tools/airbase), and the materials that it adds.

Both have a plan.py: that of the base is only for its own modules, which are loaded here before the plan of the plant.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AIRBASE = os.path.join(os.path.dirname(HERE), "airbase")

sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") != HERE]
sys.path.insert(0, AIRBASE)
import barracks  # noqa: E402,F401  First: the others import each other, and this is the order that works.
import furniture  # noqa: E402
import grounds  # noqa: E402
import hangars  # noqa: E402
import interiors  # noqa: E402
import damage as breakage  # noqa: E402  Its tools: what happened to the plant is in aftermath.py.
import perimeter  # noqa: E402
import emit  # noqa: E402
import kit  # noqa: E402
import lib  # noqa: E402
import mats  # noqa: E402
import parts  # noqa: E402

from hq import mast as hq_mast  # noqa: E402,F401

for _name in ("plan", "build", "view", "audit", "coherence", "export"):
    sys.modules.pop(_name, None)
sys.path.remove(AIRBASE)
sys.path.insert(0, HERE)

mats.TABLE.update({
    # Of the base, but without spots: over thin things those of the zinc and of the carbon steel looked like camouflage.
    "steel_light": ("AceroSolido_Natural", None, 14),
    "burnt_dark": ("HierroFundido_Negro", None, 8),
    "scorched": ("BlindajeMilitar_VerdeOliva", "A39C8A", 9),
    # Outside
    "tower": ("ConcretoDesgastado_Gris", "E6E4DC", 52),
    "tower_in": ("ConcretoEncofrado_Oscuro", "C4C2BE", 40),
    "tower_burnt": ("ConcretoDesgastado_Oscuro", "A39B94", 52),
    "stained": ("ConcretoArmado_Gris", None, 18),
    "stained_dark": ("ConcretoArmado_Oscuro", None, 18),
    "cement": ("BloqueCemento_Gris", None, 14),
    "clad": ("BunkerMamparo_BlancoTotal", "4F7C82", 9),  # The teal sheets of the first reference.
    "clad_light": ("BunkerMamparo_BlancoTotal", "A9C0BF", 9),
    "clad_burnt": ("BunkerMamparo_BlancoTotal", "5B5A55", 9),
    "dome": ("BunkerPlomo_BlancoTotal", "C6C6BE", 13),
    "dome_burnt": ("BunkerPlomo_BlancoTotal", "6E675F", 13),
    "concrete_burnt": ("ConcretoReforzado_Oscuro", "8A807A", 16),
    "smooth_burnt": ("ConcretoPulido_Grafito", "8C8480", 20),
    "stripe_red": ("AceroCorten_BlancoTotal", "B23A2C", 12),
    "stripe_white": ("AceroCorten_BlancoTotal", "DAD6CB", 12),
    "pipe_white": ("AluminioCepillado_BlancoTotal", "C9CCC8", 9),
    "frame_orange": ("BunkerAceroNegro_BlancoTotal", "B5632B", 7),
    "rubble": ("ConcretoRoto_Gris", "9C9287", 13),
    "rubble_dark": ("ConcretoRoto_Oscuro", "8C827A", 11),
    # The core
    "corium": ("LavaEnfriada_ConBrasas", None, 7),
    "slag": ("LavaEnfriada_Negra", None, 9),
    "graphite": ("LavaEnfriada_BlancoTotal", "33343A", 5),
    # The land
    "land": ("Pasto_Seco", "8F95A6", 24),
    "wire_mesh": ("MallaTitanio_Natural", "A8AAA8", 5),
    "copper": ("AceroSolido_Natural", "B8754C", 6),  # Not CobrePatina: see PLAIN.
    "land_grey": ("TierraSeca_Gris", "B4A892", 30),
    "land_burnt": ("Tierra_Negra", None, 26),
    "ashes": ("Ceniza_Gris", "8E867A", 18),
    "ashes_dark": ("Ceniza_Oscura", "7A716A", 18),
    "yard": ("ConcretoDesgastado_Gris", "C9C2B2", 30),
    "asphalt_burnt": ("Pavimento_Negro", "8E8480", 22),
    "sludge": ("VidrioVentana_Verdoso", "77703C", 9),
    "toxic_water": ("VidrioVentana_Verdoso", "5E7A3A", 14),
    "scum": ("ConcretoPulido_BlancoTotal", "C6CF93", 10),
    "murk": ("ConcretoPulido_BlancoTotal", "1E3A12", 10),
    "glass_clear": ("VidrioTemplado_Gris", "5A6264", 9),  # Of the lookout: both reactors have to be seen through it.
    # The rooms of control, after the pictures of the user: mint panels that run, and the same ones dead.
    "mint": ("BunkerAceroNegro_BlancoTotal", "A9C4A6", 7),
    "mint_dark": ("BunkerAceroNegro_BlancoTotal", "6F8C74", 7),
    "mint_dead": ("BunkerAceroNegro_BlancoTotal", "76816C", 7),
    "mint_floor_dead": ("Terrazo_Claro", "77796A", 10),
    "ceiling_dead": ("ConcretoEncofrado_BlancoTotal", "8C8B80", 12),
    "pool_water": ("VidrioVentana_Azulado", "3F86C4", 9),
    "mint_floor": ("Terrazo_Claro", "B7C4AE", 10),
    "key_grey": ("PlasticoIndustrial_BlancoTotal", "A7ABA3", 5),
    "key_green": ("PlasticoIndustrial_BlancoTotal", "3F7A4C", 5),
    "key_yellow": ("PlasticoIndustrial_BlancoTotal", "D8B23A", 5),
    # The canal
    "bank": ("ConcretoArmado_Gris", "A8A496", 16),
    "bank_wet": ("ConcretoArmado_Oscuro", "5E5F48", 16),
    "bank_mark": ("ConcretoDesgastado_Oscuro", "3C3F2C", 9),
    "bank_damp": ("ConcretoDesgastado_Oscuro", "6C6A58", 9),
    "bank_joint": ("ConcretoPulido_Grafito", "3A382F", 9),
    "coping_old": ("ConcretoDesgastado_Gris", "A9A595", 12),
    "moss": ("Pasto_Seco", "55642E", 7),
    "rust_run": ("ConcretoDesgastado_Oscuro", "8A4E2A", 7),
    "mud": ("TierraSeca_Gris", "5F543F", 14),
    "mud_dry": ("TierraSeca_Gris", "8F7F62", 14),
    # The lake
    "silt": ("TierraSeca_Gris", "2E2C1C", 18),
    "silt_wet": ("TierraSeca_Gris", "453F2A", 16),
    "tide": ("TierraSeca_Gris", "3D3A24", 11),
    "crust": ("ConcretoRoto_Gris", "C2BE8A", 9),
    "crust_old": ("ConcretoRoto_Gris", "A39B78", 9),
    "planks_old": ("MaderaEnvejecida_Gris", "9C9080", 7),
    "rope": ("PlasticoIndustrial_BlancoTotal", "7E6E4C", 5),
    "mud_plate": ("TierraSeca_Gris", "6E6146", 14),
    "rock": ("ConcretoRoto_Gris", "8A877C", 9),
    "rock_wet": ("ConcretoRoto_Oscuro", "6A6C58", 9),
    "reeds": ("Pasto_Seco", "8C9684", 6),
    "bark_dead": ("MaderaEnvejecida_Gris", "8F877B", 6),
    "pit_dark": ("ConcretoPulido_Grafito", "16180F", 9),
    "pipe_old": ("AceroCorten_BlancoTotal", "8F9288", 9),
    "water_0": ("VidrioVentana_Verdoso", "3B3D1C", 16),
    "water_1": ("VidrioVentana_Verdoso", "3B421B", 16),
    "water_film": ("VidrioVentana_Verdoso", "3F4A22", 14),
    "water_deep": ("VidrioVentana_Verdoso", "22260F", 16),
    "water_fall": ("VidrioVentana_Verdoso", "7C8747", 7),
    "foam_fall": ("ConcretoPulido_BlancoTotal", "C3CC9A", 7),
    "foam_old": ("ConcretoPulido_BlancoTotal", "8D8A62", 8),
    "foam_green": ("ConcretoPulido_BlancoTotal", "8FB03F", 8),
    "scum_dark": ("ConcretoPulido_BlancoTotal", "4A4E28", 8),
    "spill": ("VidrioVentana_Verdoso", "4C5A20", 9),
    "spill_dry": ("ConcretoPulido_BlancoTotal", "5A5A34", 9),
    "glass_lead": ("VidrioTemplado_Gris", "B7A24A", 9),
    "ruin_ply": ("MaderaEnvejecida_Gris", None, 7),
})
PLAIN = {  # The image of the metal of MallaTitanio is a grid of pure black and white, that moderation can take for a QR code: here a number does its work.
    "wire_mesh": ("MallaCentral_Natural", 0.7),
    "mesh": ("MallaCentral_Negra", 0.7),
}
_get, _full_name = mats.get, mats.full_name


def _title(name):
    title = _full_name(name)
    return title.replace(mats.TABLE[name][0], PLAIN[name][0]) if name in PLAIN else title


def _material(name):
    if name not in PLAIN or _title(name) in mats.made:
        return _get(name)
    material = _get(name)
    tree = material.node_tree
    metal = tree.nodes["Principled BSDF"].inputs["Metallic"]
    for link in list(metal.links):
        node = link.from_node
        image = node.image
        tree.nodes.remove(node)
        if not image.users:
            mats.bpy.data.images.remove(image)
    metal.default_value = PLAIN[name][1]
    material["roblox_variant"] = PLAIN[name][0] + "_0"
    return material


mats.full_name, mats.get = _title, _material
_whole = lib._pieces


SWAP = {"AceroGalvanizado": "steel_light", "MallaTitanio_Negra": "mesh", "MallaTitanio": "wire_mesh", "CobrePatina": "copper"}


def _smooth(ob):
    """The same change in the vehicles and the furniture of the library."""
    out = []
    for name, mesh in _whole(ob):
        new = next((v for q, v in SWAP.items() if name.startswith(q)), None)
        if new:
            material = mats.get(new)
            mesh.materials.clear()
            mesh.materials.append(material)
            name = material.name
        out.append((name, mesh))
    return out


lib._pieces = _smooth
mats.CLEAR["sludge"] = 0.12
mats.CLEAR["toxic_water"] = 0.42
mats.CLEAR["glass_clear"] = 0.9
mats.CLEAR["scum"] = 0.45
mats.CLEAR["glass_lead"] = 0.6
mats.CLEAR.update({"water_film": 0.34, "water_0": 0.24, "water_deep": 0.6, "water_fall": 0.35, "foam_fall": 0.5, "foam_old": 0.6, "foam_green": 0.5, "scum_dark": 0.4,
    "spill": 0.3, "spill_dry": 0.5, "bank_damp": 0.45, "rust_run": 0.4, "bank_mark": 0.2, "moss": 0.12})
mats.CLEAR["pool_water"] = 0.55
mats.CLEAR["murk"] = 0.72
mats.CLEAR["wire_mesh"] = 0.5
mats.GLOW.update({"glow_core": ("FF6A10", 2.2), "glow_ember": ("FF5A00", 0.95), "glow_toxic": ("A6FF3C", 5), "glow_lake": ("3A840C", 0.55), "glow_pool": ("1C7CE6", 1.3)})

for _i in range(8):  # From the dark water of the canal to the colour of the lake.
    _t = _i / 7
    mats.GLOW[f"glow_canal_{_i}"] = ("%02X%02X%02X" % tuple(round(p + (q - p) * _t) for p, q in zip((0x30, 0x38, 0x16), (0x3A, 0x84, 0x0C))), 0.02 + 0.35 * _t**2)

LAKE = ("63803A", "5A7736", "506C31", "46602C", "3C5427", "334822", "2B3D1D", "26331A", "262B17", "272415", "231C11")  # From its shore to its deep, and to what the canal pours.
for _i, _dye in enumerate(LAKE):
    mats.TABLE[f"lake_{_i}"] = ("VidrioVentana_Verdoso", _dye, 15)
    mats.CLEAR[f"lake_{_i}"] = round(0.44 - 0.032 * _i, 2)

mats.PICTURES = os.path.join(HERE, "pictures", "screens")
kit.FONTS["HAND"] = "C:/Windows/Fonts/segoeprb.ttf"
OWN = {  # The screens of the air base that its furniture has, and what they show here: see pictures.py.
    "pic_screen_status": "pic_screen_plant_status", "pic_screen_text": "pic_screen_plant_text", "pic_screen_radar": "pic_screen_plant_core",
    "pic_screen_gates": "pic_screen_plant_gates", "pic_screen_medical": "pic_screen_plant_medical", "pic_board": "pic_plant_board", "pic_map": "pic_plant_map",
}


def library(store):
    """Every prop of the base that the plant uses."""
    parts.library(store)
    grounds.small_props(store)
    furniture.build(store)
    import steady

    steady.base(store)
    for p in store.props.values():
        for old, new in OWN.items():
            if old in p["solids"]:
                p["solids"][new] = p["solids"].pop(old)
