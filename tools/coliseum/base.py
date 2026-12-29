"""What the coliseum takes from the generator of the air base (tools/airbase), and the materials that it adds.

A texture written as "Travertino@2_Crema" is its level of damage 2. VISIONARY_AIRBASE says where that generator is, if it is
not beside this folder.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
AIRBASE = os.environ.get("VISIONARY_AIRBASE") or os.path.join(os.path.dirname(HERE), "airbase")

sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") != HERE]
sys.path.insert(0, AIRBASE)
import emit  # noqa: E402
import kit  # noqa: E402
import mats  # noqa: E402

for _name in ("plan", "build", "view", "audit", "coherence", "export"):
    sys.modules.pop(_name, None)
sys.path.remove(AIRBASE)
sys.path.insert(0, HERE)

mats.TABLE.update({
    # The stone of the building. The three of each kind are for no two neighbours to be alike.
    "trav": ("Travertino@0_Crema", "F1E4CF", 9),
    "trav_old": ("Travertino@1_Crema", "E6D6BC", 9),
    "trav_worn": ("Travertino@2_Crema", "DECCB0", 9),
    "trav_broken": ("Travertino@3_Crema", "D6C3A6", 9),
    "ashlar": ("Caliza@0_Miel", "F0E2CE", 17),
    "ashlar_old": ("Caliza@1_Miel", "E8D8C2", 17),
    "ashlar_worn": ("Caliza@1_Crema", "E9D3AE", 17),
    "brick": ("LadrilloAntiguo@0_Ocre", "EACDB4", 9),
    "brick_old": ("LadrilloAntiguo@1_Ocre", "B59A8A", 9),
    "brick_worn": ("LadrilloAntiguo@2_Ocre", "D2AC92", 11),
    "core": ("MuroPiedraSeca@1_Ocre", "D8C3A4", 12),  # Of the inside of the walls, seen where they broke.
    "seat": ("Travertino@0_Crema", "E9DCC6", 9),
    "seat_old": ("Travertino@1_Crema", "DCCBB0", 9),
    "seat_worn": ("Travertino@2_Crema", "D2BE9E", 9),
    "seat_pale": ("Travertino@1_Plata", "E8DAC4", 9),
    "tread": ("Arenisca@1_Crema", "CDB794", 18),
    "paving": ("Caliza@1_Crema", "F6E2C0", 22),
    "paving_out": ("Adoquin@1_Arena", "E4D3B6", 19),
    "panel_red": ("Travertino@1_Rojizo", "C9A08E", 12),
    "marble": ("Marmol@1_Crema", "F4E8D6", 13),
    "marble_white": ("Marmol@1_BlancoCarrara", "F2EADC", 13),
    "marble_dark": ("Marmol@0_Verde", "B7C2B0", 13),
    "tile_roof": ("TejaBarro@1_Terracota", "E2C4AE", 12),
    "mosaic": ("BaldosaHidraulica@1_Terracota", "E4D8C6", 11),
    "rubble": ("Grava_Beige", "D9C09C", 12),
    # The field
    "sand": ("Arena@0_Dorada", "EAD6AE", 30),
    "sand_deep": ("Arena@0_Dorada", "CDAE7C", 26),
    "sand_dark": ("Tierra@0_Arcillosa", "D9B98E", 30),
    # Wood, iron and cloth of those who opened it again
    "wood_beam": ("MaderaRoble@1_Oscuro", "C7B19A", 9),
    "wood_plank": ("MaderaEnvejecida@1_Marron", "D8C4AE", 8),
    "wood_grey": ("MaderaEnvejecida@1_Gris", "D9CDBC", 8),
    "wood_mast": ("MaderaTeca@1_Envejecida", "BFA88E", 9),
    "iron_gate": ("HierroFundido@1_Negro", None, 6),
    "iron_plain": ("HierroFundido@0_Negro", "C9BDB2", 7),
    "steel_frame": ("AceroSolido@1_Grafito", None, 9),
    "bronze": ("Bronce@1_Natural", None, 6),
    "bronze_dark": ("Bronce@1_Oscuro", "D8C4AC", 6),
    "rusty": ("MetalOxidado@1_Marron", None, 9),
    "sheet_rust": ("ChapaCorrugada@1_Roja", "B08E7E", 11),
    "sheet_zinc": ("ChapaCorrugada@1_Zinc", "C2B8AA", 11),
    "sheet_teal": ("AceroCorten@1_BlancoTotal", "4F7874", 11),
    "sail": ("LonaMilitar@0_BlancoTotal", "E4D3B0", 13),
    "sail_red": ("LonaMilitar@0_BlancoTotal", "A9503A", 13),
    "sail_old": ("LonaMilitar@1_BlancoTotal", "CDB78F", 13),
    "cloth_red": ("TejidoBalistico@0_BlancoTotal", "A23A28", 5),
    "cloth_teal": ("TejidoBalistico@0_BlancoTotal", "1F6F78", 5),
    "cloth_gold": ("TejidoBalistico@0_BlancoTotal", "C2933A", 5),
    "team_red": ("BunkerAceroNegro_BlancoTotal", "A8402C", 7),
    "team_teal": ("BunkerAceroNegro_BlancoTotal", "2B7C86", 7),
    "bag": ("SacosArena@0_Arpillera", "E6D6BA", 6),
    "concrete_old": ("ConcretoDesgastado@1_Arena", "D6CBBB", 12),
    "screen_off": ("BunkerAceroNegro_BlancoTotal", "15181B", 7),
    "chalk": ("Pizarra@0_Azulada", "6E7C7C", 14),
    "chalk_line": ("ConcretoPulido_BlancoTotal", "E9E4D6", 12),
    "glass_clear": ("VidrioBlindado_Claro", "DCE6E2", 11),
    "scrub": ("Musgo@0_Dorado", "C2B07A", 9),
    "soot_solid": ("MaderaQuemada@1_Carbon", None, 4),
    "tyre": ("GomaAntideslizante_Negra", None, 6),
})
mats.CLEAR["glass_clear"] = 0.86
mats.GLOW.update({"glow_flood": ("FFF1D6", 7), "glow_fire": ("FF6A12", 3), "glow_lamp": ("FFC070", 4), "glow_red": ("FF5A34", 3), "glow_teal": ("3FD0DC", 3)})

_AGED = re.compile(r"^([A-Za-z]+)@(\d)((?:_[A-Za-z]+)?)_0(_.*)?$")
_find, _full, _get = mats._find, mats.full_name, mats.get


def _level(stem):
    m = _AGED.match(stem)
    return f"{m[1]}{m[3]}_{m[2]}{m[4] or ''}" if m else stem


def _name(name):
    whole, *dye = _full(name).split(" #")
    return " #".join([_level(whole), *dye])


def _material(name):
    m = _get(name)
    if m.get("roblox_variant"):
        m["roblox_variant"] = _level(m["roblox_variant"])
    return m


mats._find = lambda stem: _find(_level(stem))
mats.full_name = _name
mats.get = _material
kit.FONTS["TIMES"] = "C:/Windows/Fonts/timesbd.ttf"
