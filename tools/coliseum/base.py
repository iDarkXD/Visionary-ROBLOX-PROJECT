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
    "trav": ("Travertino@1_Crema", "D5C8B2", 9),
    "trav_old": ("Travertino@2_Crema", "C6B8A1", 9),
    "trav_worn": ("Travertino@3_Crema", "B9AA92", 9),
    "trav_broken": ("Travertino@3_Crema", "A89A84", 9),
    "ashlar": ("Caliza@1_Miel", "D3C3AB", 17),
    "ashlar_old": ("Caliza@1_Miel", "BBA990", 17),
    "ashlar_worn": ("Caliza@1_Crema", "A3927B", 17),
    "brick": ("LadrilloAntiguo@1_Ocre", "BFA08B", 9),
    "brick_old": ("LadrilloAntiguo@2_Ocre", "94796A", 9),
    "brick_worn": ("LadrilloAntiguo@3_Ocre", "A08370", 11),
    "core": ("MuroPiedraSeca@2_Ocre", "B5A28A", 12),  # Of the inside of the walls, seen where they broke.
    "seat": ("Travertino@1_Crema", "CDC0AA", 9),
    "seat_old": ("Travertino@2_Crema", "BBAC95", 9),
    "seat_worn": ("Travertino@3_Crema", "A99A82", 9),
    "seat_pale": ("Travertino@2_Plata", "C4B8A6", 9),
    "tread": ("Arenisca@2_Crema", "A3937A", 18),
    "paving": ("Caliza@1_Crema", "BBAA90", 22),
    "paving_out": ("Adoquin@2_Arena", "B2A48C", 19),
    "panel_red": ("Travertino@2_Rojizo", "8F6E60", 12),
    "marble": ("Marmol@2_Crema", "CDC0AE", 13),
    "marble_white": ("Marmol@2_BlancoCarrara", "C9C1B4", 13),
    "marble_dark": ("Marmol@2_Verde", "86907F", 13),
    "tile_roof": ("TejaBarro@2_Terracota", "A98B78", 12),
    "mosaic": ("BaldosaHidraulica@2_Terracota", "B3A693", 11),
    "rubble": ("Grava_Beige", "AE9B80", 12),
    # The field
    "sand": ("Arena@0_Dorada", "B7AE9C", 30),
    "sand_deep": ("Arena@0_Dorada", "CDAE7C", 26),
    "sand_dark": ("Tierra@0_Arcillosa", "D9B98E", 30),
    # Wood, iron and cloth of those who opened it again
    "wood_beam": ("MaderaRoble@2_Oscuro", "A08C78", 9),
    "wood_plank": ("MaderaEnvejecida@2_Marron", "AD9B87", 8),
    "wood_grey": ("MaderaEnvejecida@2_Gris", "B5AA9B", 8),
    "wood_mast": ("MaderaTeca@2_Envejecida", "93806B", 9),
    "iron_gate": ("HierroFundido@1_Negro", None, 6),
    "iron_plain": ("HierroFundido@0_Negro", "C9BDB2", 7),
    "steel_frame": ("AceroSolido@2_Grafito", None, 9),
    "bronze": ("Bronce@1_Natural", None, 6),
    "bronze_dark": ("Bronce@1_Oscuro", "D8C4AC", 6),
    "rusty": ("MetalOxidado@2_Marron", None, 9),
    "sheet_rust": ("ChapaCorrugada@2_Roja", "8F7062", 11),
    "sheet_zinc": ("ChapaCorrugada@2_Zinc", "978D80", 11),
    "sheet_teal": ("AceroCorten@2_BlancoTotal", "4B6764", 11),
    "sail": ("LonaMilitar@2_BlancoTotal", "A99A7E", 13),
    "sail_red": ("LonaMilitar@2_BlancoTotal", "74402F", 13),
    "sail_old": ("LonaMilitar@3_BlancoTotal", "8F8068", 13),
    "cloth_red": ("TejidoBalistico@2_BlancoTotal", "85301F", 5),
    "cloth_teal": ("TejidoBalistico@2_BlancoTotal", "1F5A60", 5),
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
    # What the explosion, the fires and the years left
    "trav_burnt": ("Travertino@3_Crema", "675D53", 9),
    "ashlar_burnt": ("Caliza@1_Crema", "5B5148", 17),
    "brick_burnt": ("LadrilloAntiguo@2_Ocre", "4C423B", 9),
    "seat_burnt": ("Travertino@3_Crema", "574E46", 9),
    "ivy": ("Hojarasca_Verde", "6F7448", 5),
    "ivy_dry": ("Hojarasca_Verde", "8A7148", 5),
    "weed": ("Pasto_Seco", "A89A66", 5),
    "bark_dead": ("MaderaEnvejecida@2_Gris", "8B8278", 7),
    "car_rust": ("MetalOxidado@2_Marron", "9A8072", 8),
    "car_burnt": ("MetalOxidado@3_Marron", "5E544E", 8),
    "car_blue": ("AceroCorten@2_BlancoTotal", "5C6A70", 9),
    "car_white": ("AceroCorten@2_BlancoTotal", "A69E90", 9),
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
