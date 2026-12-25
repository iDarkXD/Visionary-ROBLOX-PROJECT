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
    "glass_lead": ("VidrioTemplado_Gris", "B7A24A", 9),
    "ruin_ply": ("MaderaEnvejecida_Gris", None, 7),
})
mats.CLEAR["sludge"] = 0.12
mats.CLEAR["toxic_water"] = 0.42
mats.CLEAR["glass_clear"] = 0.9
mats.CLEAR["scum"] = 0.45
mats.CLEAR["glass_lead"] = 0.6
mats.CLEAR["pool_water"] = 0.55
mats.CLEAR["murk"] = 0.72
mats.CLEAR["wire_mesh"] = 0.5
mats.GLOW.update({"glow_core": ("FF6A10", 2.2), "glow_ember": ("FF5A00", 0.95), "glow_toxic": ("A6FF3C", 5), "glow_lake": ("3A840C", 0.55), "glow_pool": ("1C7CE6", 1.3)})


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
    for p in store.props.values():
        for old, new in OWN.items():
            if old in p["solids"]:
                p["solids"][new] = p["solids"].pop(old)
