"""What the camp of the Visionaries takes from the generators of the air base and of the plant, and the materials that it adds.

They are in tools/airbase and tools/reactor. Where those folders are not next to this one, VISIONARY_TOOLS says where they are.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_near = os.path.dirname(HERE)
TOOLS = _near if os.path.exists(os.path.join(_near, "reactor", "base.py")) else os.environ["VISIONARY_TOOLS"]
sys.path.insert(0, os.path.join(TOOLS, "reactor"))
import base  # noqa: E402  Of the plant: it loads those of the air base in the order that works.
import clutter  # noqa: E402,F401
import emit  # noqa: E402
import kit  # noqa: E402
import lib  # noqa: E402
import mats  # noqa: E402
import military  # noqa: E402
import parts  # noqa: E402
import response  # noqa: E402
import shapes  # noqa: E402
import vehicles  # noqa: E402

sys.path.insert(0, HERE)

mats.TABLE.update({
    # Trunks: one of the five that the tile has goes around each, see timber.py.
    "log": ("ParedTroncos_Natural", "A8A09A", 16),
    "log_dark": ("ParedTroncos_Oscura", None, 16),
    "log_grey": ("ParedTroncos_Gris", "CFC6B8", 16),
    "log_red": ("ParedTroncos_Natural", "7F746A", 16),
    "log_pale": ("ParedTroncos_Natural", "D2CCC4", 14),  # Without its bark: rails, frames of the tents.
    "log_burnt": ("ParedTroncos_Oscura", "5A5048", 12),
    "cut": ("Contrachapado_Natural", "E2CDA6", 5),  # Where the axe went through.
    # Boards: the same tile, for each to be of one piece.
    "board": ("ParedTroncos_Natural", "B9B1AA", 10),
    "board_grey": ("ParedTroncos_Gris", "D8CDBC", 10),
    "board_dark": ("ParedTroncos_Oscura", "D8CFC4", 10),
    "board_red": ("ParedTroncos_Natural", "7E6E64", 10),
    # Cloth of the tents: army canvas, and what they sewed on it.
    "tent_olive": ("LonaMilitar_VerdeOliva", "CFCBB2", 13),
    "tent_sand": ("LonaMilitar_Arena", "CBBFA6", 13),
    "tent_grey": ("LonaMilitar_GrisOscuro", "C9C3B4", 13),
    "tent_brown": ("LonaMilitar_BlancoTotal", "87694A", 13),
    "tent_ochre": ("LonaMilitar_BlancoTotal", "A27F45", 13),
    "tent_leader": ("LonaMilitar_BlancoTotal", "4B4236", 15),
    "tent_leader_old": ("LonaMilitar_BlancoTotal", "5D4F3D", 15),
    "tent_inside": ("LonaMilitar_BlancoTotal", "8C7B5E", 13),
    "horn": ("LonaMilitar_BlancoTotal", "B5A688", 6),
    "cloth_ochre": ("TejidoBalistico_BlancoTotal", "A07B3A", 4),
    "cloth_teal": ("TejidoBalistico_BlancoTotal", "4B6A66", 4),
    "cloth_wine": ("TejidoBalistico_BlancoTotal", "5E2A24", 4),
    "cloth_grey": ("TejidoBalistico_BlancoTotal", "77736A", 4),
    "burlap": ("TejidoBalistico_BlancoTotal", "9B8560", 3),
    "fur": ("Alfombra_Arena", "8C6B4B", 5),
    "fur_dark": ("Alfombra_Antracita", "8A7460", 5),
    "rug": ("Alfombra_RojoVino", "C9B6A4", 8),
    "rug_edge": ("Alfombra_Arena", "B08E50", 6),
    "hide": ("Cuero_Camel", "C9B49A", 6),
    "hide_dark": ("Cuero_Marron", None, 5),
    "straw": ("TableroOSB_Natural", "CDB27A", 6),
    # What was looted
    "scrap_zinc": ("ChapaCorrugada_Zinc", "A39C90", 12),
    "scrap_red": ("ChapaCorrugada_Roja", "A68F84", 12),
    "scrap_pale": ("AceroCorten_BlancoTotal", "847C6E", 10),
    "scrap_rust": ("AceroCorten_BlancoTotal", "70523F", 10),
    "scrap_green": ("AceroCorten_BlancoTotal", "46503F", 10),
    "strap": ("HierroFundido_Pardo", None, 5),  # Iron bands that hold the trunks together.
    "iron_old": ("HierroFundido_Negro", "B9ADA2", 5),
    "brass_old": ("Laton_Viejo", None, 4),
    "chest_red": ("ParedTroncos_Rojiza", "8F8580", 10),
    "stone": ("Piedra_Gris", "B9B2A6", 9),
    "stone_dark": ("Piedra_Basalto", "B8B0A8", 9),
    "soil": ("Tierra_Negra", None, 10),
    "leafy": ("Hojarasca_Verde", "C4CDB0", 6),
    "leafy_dark": ("Hojarasca_Verde", "8A9A72", 7),
    "snow": ("Nieve_Sucia", "E9ECEE", 12),
    "melon": ("ConcretoPulido_BlancoTotal", "B4602A", 9),
    "tomato": ("ConcretoPulido_BlancoTotal", "9A2F22", 9),
    "clay": ("Ceramica_Terracota", "C9B09A", 6),
})
mats.GLOW.update({"glow_fire": ("FF4E06", 0.4), "glow_lamp": ("FFB45A", 1.5)})


_get = mats.get


def _with_ours(name):
    """The pictures of the camp are in its own folder."""
    if name.startswith("pic_") and os.path.exists(os.path.join(HERE, "pictures", name[4:] + ".png")):
        theirs, mats.PICTURES = mats.PICTURES, os.path.join(HERE, "pictures")
        try:
            return _get(name)
        finally:
            mats.PICTURES = theirs
    return _get(name)


mats.get = _with_ours


def library(store):
    base.library(store)
    response.props(store)
    lib.load(store, "Truck_2", "Truck_4", "ToolCart", "WeaponCabinet", "Sofa")
