"""What Lost Vegas takes from the generators of the air base and of the plant, and the materials that it adds.

They are in tools/airbase and tools/reactor; where those folders are not next to this one, VISIONARY_TOOLS says where they are.
A texture written as "ConcretoReforzado@2_Gris" is its level of damage 2.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_near = os.path.dirname(HERE)
TOOLS = _near if os.path.exists(os.path.join(_near, "reactor", "base.py")) else os.environ["VISIONARY_TOOLS"]
REACTOR = os.path.join(TOOLS, "reactor")

sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") != HERE]
_me = sys.modules.pop("base", None)
sys.path.insert(0, REACTOR)
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("base", os.path.join(REACTOR, "base.py"))
_plant = importlib.util.module_from_spec(_spec)
sys.modules["base"] = _plant  # Its modules ask for it by this name.
_spec.loader.exec_module(_plant)
import barracks  # noqa: E402,F401
import clutter  # noqa: E402,F401
import emit  # noqa: E402,F401
import furniture  # noqa: E402,F401
import grounds  # noqa: E402,F401
import hangars  # noqa: E402,F401
import kit  # noqa: E402
import lib  # noqa: E402,F401
import mats  # noqa: E402
import parts  # noqa: E402,F401
import response  # noqa: E402,F401
import shapes  # noqa: E402,F401
import vehicles  # noqa: E402,F401

for _name in ("plan", "build", "view", "audit", "loose", "walk", "sheets", "pictures", "steady"):
    sys.modules.pop(_name, None)
while REACTOR in sys.path:
    sys.path.remove(REACTOR)
sys.path.insert(0, HERE)
if _me is not None:
    sys.modules["base"] = _me

mats.TABLE.update({
    # Outside: concrete that nobody has looked after .
    "wall": ("ConcretoReforzado@1_Gris", "D9D8D2", 16),
    "wall_old": ("ConcretoReforzado@2_Gris", "C9C7C0", 16),
    "wall_bad": ("ConcretoReforzado@3_Gris", "B7B3AB", 16),
    "wall_dark": ("ConcretoReforzado@1_Oscuro", None, 16),
    "fence_wall": ("ConcretoEncofrado@1_Gris", "D5D3CC", 13),
    "fence_wall_old": ("ConcretoEncofrado@2_Gris", "C2BFB7", 13),
    "facade": ("ConcretoReforzado@1_Gris", "DDD6C6", 16),
    "facade_old": ("ConcretoReforzado@2_Gris", "D2CABA", 16),
    "facade_burnt": ("ConcretoReforzado@2_Oscuro", "8A827A", 16),
    "cladding": ("BunkerMamparo_BlancoTotal", "3E6068", 9),  # The blue green sheets between the windows.
    "cladding_old": ("BunkerMamparo_BlancoTotal", "56696A", 9),
    "band": ("ConcretoEncofrado@1_BlancoTotal", "44636A", 14),
    "slab": ("ConcretoDesgastado@2_Gris", None, 26),
    "asphalt": ("Pavimento@2_Negro", "A5A6AA", 22),
    "core": ("ConcretoRoto_Gris", "B5B0A6", 9),
    # Metal of the antenna
    "mast": ("AceroGalvanizado@1_Claro", "D2D3D2", 11),
    "mast_old": ("AceroGalvanizado@2_Claro", "C4C2BC", 11),
    "angle": ("AceroGalvanizado@1_Natural", "B9BBBB", 9),
    "angle_rust": ("MetalOxidado@1_Marron", "B49E90", 8),
    "radome": ("PlasticoIndustrial_BlancoTotal", "DAD9D1", 7),
    "radome_old": ("PlasticoIndustrial_BlancoTotal", "BDB8AA", 7),
    "radome_grey": ("PlasticoIndustrial_BlancoTotal", "8F9494", 7),
    "dish": ("AceroCorten@0_BlancoTotal", "DDDCD6", 10),
    "dish_old": ("AceroCorten@2_BlancoTotal", "B9B4A8", 10),
    "cable": ("GomaAntideslizante_Negra", "7E8082", 5),
    "deck": ("PlanchaDiamantada@1_Acero", "AEB2B4", 5),
    "deck_edge": ("BunkerAceroNegro_BlancoTotal", "C48A1E", 7),
    "red_band": ("AceroCorten@1_BlancoTotal", "A23628", 12),
    "white_band": ("AceroCorten@1_BlancoTotal", "D3CFC4", 12),
    # Doors and sheets
    "shutter": ("ChapaCorrugada@1_Zinc", "8FA3A5", 9),
    "shutter_old": ("ChapaCorrugada@2_Zinc", "96918A", 9),
    "roof_sheet": ("ChapaCorrugada@1_Zinc", "8D979A", 12),
    # Inside
    "plaster_old": ("PlacaYeso@2_Crema", "D2CCBC", 16),
    "plaster_green": ("PlacaYeso@1_VerdeAgua", "C3CDC2", 16),
    "plaster_worn": ("PlacaYeso@2_GrisAzulado", "BFC4C6", 16),
    "tile_old": ("AzulejoBano@2_Blanco", "D8D6CC", 8),
    "tile_floor": ("AzulejoBano@1_Gris", "B7B7B0", 9),
    "lino": ("Terrazo@1_Claro", "A9AB9F", 12),
    "lino_dark": ("Terrazo@1_Oscuro", "B5B2AA", 12),
    "carpet_old": ("Alfombra@1_Antracita", "B7B2AA", 10),
    "carpet_blue": ("Alfombra@1_AzulNoche", "B9BCC0", 10),
    "parquet": ("ParqueEspiga@1_Nogal", "B5AAA0", 9),
    "foam_wall": ("EspumaAcustica_Antracita", "C9C5BE", 6),
    "foam_red": ("EspumaAcustica_RojoVino", "B49A92", 6),
    "ceiling_old": ("BunkerTechoPaneles_BlancoMate", "C9C5B8", 12),
    "ceiling_tile": ("PlacaYeso@1_Blanco", "CFCBC0", 6),
    "desk_white": ("PlasticoIndustrial_BlancoTotal", "CDCBC2", 7),
    "beige": ("PlasticoIndustrial_BlancoTotal", "C2B698", 6),  # The plastic of old computers.
    "beige_dark": ("PlasticoIndustrial_BlancoTotal", "8E8468", 6),
    "crt": ("VidrioTemplado_Gris", "39413F", 9),
    "rack_grey": ("BunkerAceroNegro_BlancoTotal", "7B8284", 7),
    "rack_blue": ("BunkerAceroNegro_BlancoTotal", "47606E", 7),
    "faceplate": ("AluminioCepillado_BlancoTotal", "A7A9A6", 6),
    "faceplate_dark": ("AluminioCepillado_BlancoTotal", "3B3E40", 6),
    "paper": ("CartonCorrugado_BlancoTotal", "E3DCC6", 4),
    "paper_old": ("CartonCorrugado_BlancoTotal", "C9B88F", 4),
    "wood_studio": ("MaderaCaoba@1_Natural", "B59E90", 9),
    "enamel_off": ("PlasticoIndustrial_BlancoTotal", "5A1612", 5),
    # What came later
    "soot_wall": ("ConcretoEncofrado@2_Oscuro", "4B4641", 14),
    "car_rust": ("MetalOxidado@2_Marron", "9A8072", 8),
    "car_burnt": ("MetalOxidado@3_Marron", "5E544E", 8),
    "scrap": ("ChapaCorrugada@3_Roja", "A08C82", 12),
    "ply": ("Contrachapado@2_Natural", "B5A78F", 8),
    "tarp_blue": ("LonaMilitar@1_BlancoTotal", "4C6C80", 7),
    "tarp_green": ("LonaMilitar@1_VerdeOliva", None, 7),
    "snow": ("Nieve_Blanca", "EEF2F6", 14),
    "snow_dirty": ("Nieve_Sucia", "DDE1E5", 14),
    "ice": ("Hielo_Claro", "CFE2EA", 6),
    "glass_studio": ("VidrioVentana_Azulado", "6C7F88", 9),
    "bark": ("MaderaEnvejecida@2_Gris", "8B8278", 7),
    "rubble": ("ConcretoRoto_Gris", "ADA89E", 12),
})
mats.TABLE.update({
    # ---- Lost Vegas. Walls outside
    "stucco": ("Estuco@1_Blanco", "E6D8C0", 16), "stucco_old": ("Estuco@2_Blanco", "D6C4A8", 16), "stucco_pink": ("Estuco@2_Salmon", "E8CDBE", 16), "stucco_teal": ("Estuco@2_Celeste", "B4CDC8", 16),
    "stucco_yellow": ("Estuco@2_Amarillo", "E6D3AE", 16), "stucco_red": ("Estuco@2_Blanco", "A8503C", 16), "stucco_night": ("Estuco@2_Blanco", "4A5468", 16), "stucco_burnt": ("Estuco@3_Blanco", "6B6058", 16),
    "tower": ("ConcretoReforzado@1_Arena", "E0D6C4", 16), "tower_old": ("ConcretoReforzado@2_Arena", "CFC2AC", 16), "tower_white": ("Estuco@1_Blanco", "E9E6DC", 18), "tower_pink": ("Estuco@1_Blanco", "DDA893", 18), "tower_mint": ("Estuco@1_Blanco", "A9CBC2", 18),
    "limestone": ("Caliza@1_Crema", "E2D6C0", 17), "limestone_old": ("Caliza@1_Crema", "CBBCA2", 17), "limestone_dark": ("Caliza@2_Miel", "A79679", 17), "gold": ("Laton@1_Dorado", "E2C27C", 7), "gold_old": ("Laton@2_Viejo", "C9A868", 7),
    "brick_red": ("LadrilloComun@1_Rojo", "D8BBAC", 9), "brick_old": ("LadrilloAntiguo@2_Rojo", "C6A898", 9), "brick_paint": ("LadrilloPintado@2_Azul", "B4C4C8", 9), "block": ("BloqueCemento@1_Claro", "CFC7B8", 9),
    "board_wall": ("MaderaEnvejecida@2_Marron", "B08E70", 9), "board_red": ("MaderaEnvejecida@2_PinturaBlanca", "A55A44", 9), "board_white": ("MaderaEnvejecida@2_PinturaBlanca", "D9CFBC", 9), "beam_wood": ("MaderaRoble@2_Oscuro", "A58C74", 9),
    "tile_teal": ("Ceramica@1_Verde", "9FC4BE", 5), "tile_blue": ("Ceramica@1_Azul", "A9BED0", 5), "tile_pool": ("AzulejoBano@1_Celadon", "A8D4D8", 7), "tile_white": ("AzulejoBano@1_Blanco", "DEDCD2", 7),
    "enamel_red": ("AceroCorten@1_BlancoTotal", "A8322A", 10), "enamel_teal": ("AceroCorten@1_BlancoTotal", "2F8086", 10), "enamel_cream": ("AceroCorten@1_BlancoTotal", "DCCFB2", 10), "enamel_blue": ("AceroCorten@1_BlancoTotal", "2E4A78", 10),
    "enamel_pink": ("AceroCorten@1_BlancoTotal", "C4607E", 10), "enamel_yellow": ("AceroCorten@1_BlancoTotal", "D8A236", 10), "enamel_violet": ("AceroCorten@1_BlancoTotal", "5B4A86", 10), "enamel_dark": ("AceroCorten@1_BlancoTotal", "2A2C34", 10),
    "chrome": ("AluminioCepillado@1_Natural", "D6DADC", 6), "chrome_old": ("AluminioCepillado@2_Natural", "AEB2B2", 6), "mirror": ("Espejo_Plata", "B9C3C8", 9),
    # Ground
    "sand": ("Arena@0_Dorada", "D8BE98", 26), "sand_red": ("Arena@0_Rojiza", "CDBBA8", 30), "sidewalk": ("ConcretoPulido@1_Arena", "D2C8B6", 15), "sidewalk_red": ("Adoquin@1_Rojizo", "D6B8A8", 13), "kerb": ("ConcretoPulido@1_Arena", "C8C0B0", 9),
    "road": ("Pavimento@2_GrisGastado", "B6AEA4", 26), "road_new": ("Pavimento@1_Negro", "A8A4A0", 24), "paint_old": ("ConcretoPulido@2_BlancoTotal", "D8D2C2", 12), "paint_amber": ("ConcretoPulido@2_BlancoTotal", "D29A2C", 12),
    # Inside
    "carpet_star": ("Alfombra@1_BlancoTotal", "3C3468", 10), "carpet_wine": ("Alfombra@1_RojoVino", "C8B0B0", 10), "carpet_gold": ("Alfombra@1_BlancoTotal", "8E6A3A", 10), "carpet_teal": ("Alfombra@1_BlancoTotal", "2C5C64", 10), "carpet_sand": ("Alfombra@2_Arena", "CFC2AE", 10),
    "terrazzo_pink": ("Terrazo@1_Rosado", "DAC8C0", 14), "terrazzo_green": ("Terrazo@1_Verde", "C6D0C6", 14), "terrazzo_cream": ("Terrazo@1_Claro", "D8D0BE", 14), "marble_floor": ("Marmol@1_Crema", "D8CEBC", 13), "marble_green": ("Marmol@1_Verde", "9CA898", 13), "marble_white": ("Marmol@1_BlancoCarrara", "DCD8CE", 13),
    "paper_wine": ("PlacaYeso@1_BlancoTotal", "7A3A40", 16), "paper_gold": ("PlacaYeso@1_BlancoTotal", "B9995C", 16), "paper_teal": ("PlacaYeso@1_BlancoTotal", "3F7478", 16), "paper_cream": ("PlacaYeso@2_Crema", "DCD0B8", 16), "paper_pink": ("PlacaYeso@2_BlancoTotal", "C79A94", 16),
    "paper_night": ("PlacaYeso@1_BlancoTotal", "2C2E48", 16), "paper_violet": ("PlacaYeso@1_BlancoTotal", "56416E", 16), "paper_white": ("PlacaYeso@2_Blanco", "D6D0C2", 16), "ceil": ("PlacaYeso@2_Blanco", "CDC6B8", 12), "ceil_dark": ("PlacaYeso@1_BlancoTotal", "2A2A34", 12),
    "panel_wood": ("MaderaCaoba@1_Natural", "C2A898", 9), "floor_wood": ("ParqueEspiga@1_Miel", "CDB79A", 9), "floor_lane": ("MaderaPino@1_Miel", "DCC6A0", 12), "floor_stage": ("MaderaRoble@2_Natural", "9C8874", 9),
    "velvet": ("TejidoBalistico@1_BlancoTotal", "7E1F2A", 5), "velvet_teal": ("TejidoBalistico@1_BlancoTotal", "1F5A60", 5), "velvet_violet": ("TejidoBalistico@1_BlancoTotal", "4B3470", 5), "cloth_white": ("TejidoBalistico@1_BlancoTotal", "D8D2C4", 4), "cloth_sand": ("TejidoBalistico@1_BlancoTotal", "B69A70", 4),
    "cloth_blue": ("TejidoBalistico@1_BlancoTotal", "3C5F8A", 4), "cloth_pink": ("TejidoBalistico@1_BlancoTotal", "C46A86", 4), "cloth_yellow": ("TejidoBalistico@1_BlancoTotal", "D8A83C", 4), "cloth_green": ("TejidoBalistico@1_BlancoTotal", "4C7A4E", 4), "vinyl_red": ("Cuero@1_Vino", "E0A8A0", 4), "vinyl_teal": ("Cuero@1_BlancoTotal", "2F7C80", 4),
    "p_red": ("PlasticoIndustrial@1_BlancoTotal", "B83A30", 5), "p_blue": ("PlasticoIndustrial@1_BlancoTotal", "2F5C9C", 5), "p_yellow": ("PlasticoIndustrial@1_BlancoTotal", "DDAE34", 5), "p_teal": ("PlasticoIndustrial@1_BlancoTotal", "2E8C8C", 5), "p_pink": ("PlasticoIndustrial@1_BlancoTotal", "CC5C84", 5),
    "p_violet": ("PlasticoIndustrial@1_BlancoTotal", "5E4596", 5), "p_black": ("PlasticoIndustrial@1_BlancoTotal", "26262C", 5), "p_white": ("PlasticoIndustrial@1_BlancoTotal", "DAD6CA", 5), "p_green": ("PlasticoIndustrial@1_BlancoTotal", "4B8A48", 5),
    # Tubes and bulbs without light
    "tube_off": ("PlasticoIndustrial_BlancoTotal", "A9A296", 5), "bulb_off": ("PlasticoIndustrial_BlancoTotal", "8E8672", 5), "window_dark": ("VidrioTemplado@1_Gris", "3A4348", 9), "window_teal": ("VidrioTemplado@1_Azulado", "2F5058", 9),
    "rock_warm": ("ConcretoRoto_Gris", "C79A68", 11), "rock_rust": ("ConcretoRoto_Gris", "A86E48", 11),
    "tank_glass": ("VidrioVentana_Azulado", "8FC4CC", 9), "palm_bark": ("MaderaEnvejecida@2_Marron", "A88E70", 6), "palm_leaf": ("Hojarasca@1_Seca", "B9A470", 5), "palm_green": ("Hojarasca@1_Verde", "8C9560", 5), "coral": ("Travertino@1_Rojizo", "D89A84", 6),
    "rusty": ("MetalOxidado@1_Marron", "B49E90", 8), "cactus": ("PlasticoIndustrial@1_BlancoTotal", "66774E", 5), "rubble_sand": ("ConcretoRoto@1_Arena", "CDBFA8", 9), "roof_tar": ("Grava@1_Gris", "A9A296", 14), "roof_tile": ("TejaBarro@2_Terracota", "C49C84", 12), "track_bed": ("Grava@1_Oscura", "9A948C", 12), "rail_steel": ("AceroSolido@2_Natural", "A8A09A", 6),
})
mats.TABLE.update({
    "car_blue": ("AceroCorten@2_BlancoTotal", "5C6A70", 9), "car_white": ("AceroCorten@2_BlancoTotal", "A69E90", 9), "tyre": ("GomaAntideslizante_Negra", None, 6),
    "metro_tile": ("Ceramica@1_Azul", "C8D4D2", 6), "metro_wall": ("ConcretoEncofrado@1_Gris", "B9BAB4", 13), "metro_floor": ("Terrazo@1_Claro", "BDBBB0", 14),
})
# The rusty bars of ConcretoReforzado@2 and @3 and of ConcretoArmado@1 and @2 look like letters or red crosses from afar: Roblox could take them for what they are not.
# These, that are cracked but have no bars, took their place on 2026-12-31. With BARS=1 everything is made with the textures of before, that are above.
NO_BARS = {
    "wall_old": "ConcretoDesgastado@2_Gris", "wall_bad": "ConcretoEncofrado@3_Gris", "facade_old": "ConcretoEncofrado@2_Gris", "facade_burnt": "ConcretoEncofrado@2_Oscuro",
    "tower_old": "ConcretoDesgastado@2_Arena",
    "brick_paint": "LadrilloPintado@0_Azul",  # Its red brick under the blue paint looked like splashes.
}
if not os.environ.get("BARS"):
    for _m, _texture in NO_BARS.items():
        mats.TABLE[_m] = (_texture, *mats.TABLE[_m][1:])
    _left = [m for m, v in mats.TABLE.items() if re.match(r"ConcretoArmado@[123]|ConcretoReforzado@[23]|LadrilloPintado@[123]", v[0])]
    assert not _left, _left
mats.CLEAR["tank_glass"] = 0.72
mats.CLEAR["window_teal"] = 0.0
mats.GLOW.update({
    "neon_pink": ("FF3F8E", 2.2), "neon_cyan": ("36E0FF", 2.2), "neon_amber": ("FFA526", 2.2), "neon_lime": ("8CFF4A", 1.8), "neon_violet": ("A65CFF", 2.2), "neon_red": ("FF3B2E", 2.2), "neon_white": ("FFF0D8", 2.4), "neon_blue": ("3F7CFF", 2.2), "bulb": ("FFD28A", 3),
})
NEON = {"pink": "neon_pink", "cyan": "neon_cyan", "amber": "neon_amber", "lime": "neon_lime", "violet": "neon_violet", "red": "neon_red", "white": "neon_white", "blue": "neon_blue"}
F = "C:/Windows/Fonts/"
kit.FONTS.update({"COOPER": F + "COOPBL.TTF", "BROADWAY": F + "BROADW.TTF", "MAGNETO": F + "MAGNETOB.TTF", "BRUSH": F + "BRUSHSCI.TTF", "SHOW": F + "SHOWG.TTF", "PLAYBILL": F + "PLAYBILL.TTF", "BAUHAUS": F + "BAUHS93.TTF", "HARLOW": F + "HARLOWSI.TTF", "ROCK": F + "ROCKB.TTF"})
mats.CLEAR["ice"] = 0.35
mats.CLEAR["glass_studio"] = 0.86
mats.CLEAR["mesh"] = 0.55
mats.GLOW.update({
    "glow_crt": ("7BFFB0", 1.4), "glow_onair": ("FF3A22", 4), "glow_fire": ("FF6A12", 3), "glow_beacon": ("FF2A18", 9), "glow_lamp": ("FFC58A", 5), "glow_meter": ("FFC46A", 1.6),
})
kit.FONTS.setdefault("STENCIL", "C:/Windows/Fonts/STENCIL.TTF")

_AGED = re.compile(r"^([A-Za-z]+)@(\d)((?:_[A-Za-z]+)?)_0(_.*)?$")
_find, _full, _get = mats._find, mats.full_name, mats.get


def _level(stem):
    m = _AGED.match(stem)
    return f"{m[1]}{m[3]}_{m[2]}{m[4] or ''}" if m else stem


def _name(name):
    whole, *dye = _full(name).split(" #")
    return " #".join([_level(whole), *dye])


PLACES = [os.path.join(HERE, "pictures"), os.path.join(TOOLS, "airbase", "pictures"), mats.PICTURES]


def _material(name):
    if mats.whole(name):
        mats.PICTURES = next(p for p in PLACES if os.path.exists(os.path.join(p, name[4:] + ".png")))
    m = _get(name)
    if m.get("roblox_variant"):
        m["roblox_variant"] = _level(m["roblox_variant"])
    return m


mats._find = lambda stem: _find(_level(stem))
mats.full_name = _name
mats.get = _material

OFF = ("pic_screen_status", "pic_screen_text", "pic_screen_radar", "pic_screen_gates")


def library(store):
    """The props of the others that this place uses. There is no power: their screens are off."""
    parts.library(store)
    grounds.small_props(store)
    furniture.build(store)
    if "MilitaryBed" not in store.props:
        barracks.props(store)
    if "Range" not in store.props:
        barracks.kitchen_props(store)
    clutter.props(store)
    hangars.props(store)
    vehicles.props(store)
    response.props(store)
    lib.load(store, "Locker", "Chair", "WallMedkit", "FilingCabinet", "VendingMachine", "Sofa", "Bench", "ToolCart", "MilitaryCrate", "WoodenCrate", "AmmoBox", "WeaponCabinet")
    for p in store.props.values():
        for old in OFF:
            if old in p["solids"]:
                p["solids"]["crt"] = p["solids"]["crt"] + p["solids"].pop(old)
    store.already = set(store.props)
    import props

    props.library(store)
    import wrecks

    wrecks.props(store)
