"""What the quarry takes from the generator of the air base (tools/airbase), and the materials that it adds.

VISIONARY_AIRBASE says where that generator is, if it is not beside this folder.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AIRBASE = os.environ.get("VISIONARY_AIRBASE") or os.path.join(os.path.dirname(HERE), "airbase")

sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") != HERE]
sys.path.insert(0, AIRBASE)
import barracks  # noqa: E402,F401  First: the others import each other, and this is the order that works.
import furniture  # noqa: E402
import grounds  # noqa: E402
import emit  # noqa: E402
import kit  # noqa: E402
import lib  # noqa: E402,F401
import mats  # noqa: E402
import parts  # noqa: E402

for _name in ("plan", "build", "view", "audit", "coherence", "export"):
    sys.modules.pop(_name, None)
sys.path.remove(AIRBASE)
sys.path.insert(0, HERE)

mats.TABLE.update({
    # Without spots over thin things, as in the plant.
    "steel_light": ("AceroSolido_Natural", None, 14),
    # The walls of the pit: layers of red sandstone, each with its tone.
    "wall_red": ("Arenisca_Roja", None, 30),
    "wall_deep": ("Arenisca_Roja", "B49C94", 30),
    "wall_gold": ("Arenisca_Dorada", "E6B08C", 30),
    "wall_pale": ("Arenisca_Crema", "E2B795", 30),
    "rock_red": ("Arenisca_Roja", "D8C8C0", 14),
    "rubble_red": ("Grava_Beige", "C98468", 11),
    "scree": ("Grava_Beige", "B9745A", 15),
    "dirt": ("Tierra_Arcillosa", "CFA08C", 34),
    "dirt_dark": ("Tierra_Arcillosa", "B08A7A", 28),
    "haul": ("Tierra_Arcillosa", "F0CDB4", 30),
    "dust": ("Tierra_Arcillosa", "E8BC9C", 26),
    "mud": ("Barro_Rojizo", "B09A8E", 16),
    "desert": ("Tierra_Arcillosa", "D4A894", 60),
    "stock_grey": ("Grava_Mixta", "B8B0A8", 9),
    "stock_red": ("Grava_Beige", "BF7F62", 9),
    "stock_dark": ("Grava_Oscura", None, 9),
    "cut_stone": ("Arenisca_Roja", "F0DCD0", 12),
    # Under the ground
    "mine_rock": ("Piedra_Gris", "B08F7C", 17),
    "mine_dark": ("Piedra_Gris", "8C8078", 17),
    "mine_deep": ("Piedra_Basalto", "B4ADA6", 17),
    "mine_wet": ("Piedra_Basalto", "8A9090", 17),
    "mine_floor": ("Tierra_Marron", "8F8278", 18),
    "mine_gravel": ("Grava_Oscura", "B7A79A", 10),
    "mine_roof": ("Piedra_Gris", "6E645E", 17),
    "water_mine": ("VidrioVentana_Verdoso", "2F5B57", 18),
    # Timber and iron of the miners
    "timber": ("Contrachapado_Oscuro", "C6AE96", 13),
    "timber_dark": ("Contrachapado_Oscuro", "8E7A68", 13),
    "timber_old": ("Contrachapado_BlancoTotal", "A89A86", 13),
    "sleeper": ("Contrachapado_Oscuro", "7A6A5C", 9),
    "rail": ("MetalOxidado_Oscuro", "C4B4A8", 7),
    "rail_top": ("AceroSolido_Natural", "B9B2AA", 9),
    "cart": ("MetalOxidado_Marron", "B7A193", 9),
    "cart_dark": ("HierroFundido_Pardo", None, 7),
    "mustard": ("BunkerAceroNegro_BlancoTotal", "C08A24", 8),
    "mustard_old": ("AceroCorten_BlancoTotal", "B8822C", 11),
    "mine_yellow": ("AceroCorten_BlancoTotal", "C99A2E", 12),
    "tarp": ("LonaMilitar_BlancoTotal", "8C7A5C", 7),
    "duct_yellow": ("LonaMilitar_BlancoTotal", "C49A3C", 8),
    "shed_sheet": ("ChapaCorrugada_Zinc", "B98468", 12),
    "shed_pale": ("ChapaCorrugada_Zinc", "D6B49C", 12),
    "shed_dark": ("ChapaCorrugada_Zinc", "8A6A5A", 12),
    "rust_dark": ("MetalOxidado_Oscuro", None, 8),
    "concrete_old": ("ConcretoDesgastado_Arena", "CFC2B4", 18),
    "rope_steel": ("HierroFundido_Negro", None, 5),
    "bulb_glass": ("VidrioTemplado_Gris", "C8C0A0", 5),
    "belt": ("GomaAntideslizante_Negra", None, 8),
    "red_paint": ("AceroCorten_BlancoTotal", "9C3A2A", 11),
    # The minerals
    "ore_host": ("Piedra_Gris", "A09488", 9),
    "ore_host_warm": ("Piedra_Gris", "C4A694", 9),
    "ore_host_dark": ("Piedra_Basalto", "A8A29C", 9),
    "coal": ("LavaEnfriada_Negra", "7E7E88", 7),
    "coal_shine": ("Obsidiana_Negra", "C0C4D0", 6),
    "hematite": ("HierroFundido_Pardo", "B08070", 5),
    "hematite_red": ("MetalOxidado_Marron", "D08468", 6),
    "copper_ore": ("AceroSolido_Natural", "DE7F45", 5),
    "malachite": ("CobrePatina_Turquesa", "A8E0C8", 7),
    "sulfur": ("Cuarzo_Blanco", "F2D21E", 7),
    "sulfur_deep": ("Cuarzo_Blanco", "D9A414", 7),
    "galena": ("AceroSolido_Natural", "A9ACB6", 6),
    "galena_dark": ("AceroSolido_Natural", "6F727C", 6),
    "quartz": ("Cuarzo_Blanco", "EDF2F6", 9),
    "quartz_rose": ("Cuarzo_Blanco", "D9CFE4", 9),
    "gold": ("Laton_Dorado", "FFE27A", 4),
    "gold_bright": ("AceroSolido_Natural", "FFCF5E", 4),
    "pitchblende": ("Obsidiana_Negra", "8E9A8A", 6),
})
mats.CLEAR["water_mine"] = 0.28
mats.CLEAR["bulb_glass"] = 0.5
mats.GLOW.update({
    "glow_lamp": ("FFC878", 9),
    "glow_uranium": ("6CFF3A", 1.5),
    "glow_uranium_deep": ("2FA81E", 0.8),
})


def library(store):
    parts.library(store)
    grounds.small_props(store)
    furniture.build(store)
