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
    "ruin_ply": ("MaderaEnvejecida_Gris", None, 7),
})
mats.CLEAR["sludge"] = 0.12
mats.CLEAR["wire_mesh"] = 0.5
mats.GLOW.update({"glow_core": ("FF7A26", 9), "glow_toxic": ("A6FF3C", 5)})
mats.PICTURES = os.path.join(HERE, "pictures")
os.makedirs(mats.PICTURES, exist_ok=True)


def library(store):
    """Every prop of the base that the plant uses."""
    parts.library(store)
    grounds.small_props(store)
    furniture.build(store)
