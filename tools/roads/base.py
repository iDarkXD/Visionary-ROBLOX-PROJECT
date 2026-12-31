"""What the city takes from the generators of the air base and of the plant, and the materials that it adds.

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
MINE = [f[:-3] for f in os.listdir(HERE) if f.endswith(".py") and f != "base.py"]
_kept = {n: sys.modules.pop(n) for n in MINE if n in sys.modules}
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

for _name in (*MINE, "plan", "build", "view", "audit", "loose", "walk", "sheets", "pictures", "steady"):
    sys.modules.pop(_name, None)
sys.modules.update(_kept)
while REACTOR in sys.path:
    sys.path.remove(REACTOR)
sys.path.insert(0, HERE)
if _me is not None:
    sys.modules["base"] = _me

mats.TABLE.update({
    # Outside: concrete that nobody has looked after in the snow.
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
    "ceiling_tile": ("PlacaYeso@1_Blanco", "D6D2C8", 12),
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
    "car_burnt": ("MetalOxidado@3_Marron", "8C7E76", 8),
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
mats.CLEAR["ice"] = 0.35
mats.CLEAR["glass_dirty"] = 0.6
mats.CLEAR["glass_crumbs"] = 0.55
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

# What the city adds: the stucco, brick, stone and glass of Los Angeles, after the years and the fire.
mats.TABLE.update({
    # Fronts
    "stucco_cream": ("Estuco@2_Blanco", "DCCDB0", 14), "stucco_sand": ("Estuco@2_Blanco", "C9AF8A", 14), "stucco_rose": ("Estuco@2_Salmon", "D2B8A8", 14),
    "stucco_teal": ("Estuco@2_Celeste", "A9BDB6", 14), "stucco_yellow": ("Estuco@2_Amarillo", "CDBB92", 14), "stucco_white": ("Estuco@1_Blanco", "D9D4C8", 14),
    "stucco_bad": ("Estuco@3_Blanco", "B9AB94", 14), "stucco_burnt": ("Estuco@3_Blanco", "5A524A", 14),
    "brick_red": ("LadrilloComun@2_Rojo", "B59C92", 9), "brick_brown": ("LadrilloComun@2_Marron", "B3A496", 9), "brick_tan": ("LadrilloComun@2_Amarillo", "C0AD94", 9),
    "brick_paint": ("LadrilloPintado@2_Blanco", "C9C3B5", 9), "brick_dark": ("LadrilloAntiguo@2_Quemado", "9A8D84", 9),
    "stone": ("Caliza@1_Crema", "D3C8B4", 15), "stone_old": ("Caliza@2_Crema", "BFB29C", 15), "stone_base": ("Granito@1_Gris", "A9A6A0", 11), "granite_black": ("Granito@1_Negro", "A8A4A0", 11),
    "granite_rose": ("Granito@1_Rosado", "B39C92", 11), "travertine": ("Travertino@1_Crema", "CBBEA8", 11),
    "office_wall": ("ConcretoArmado@1_Arena", "D0C7B6", 16), "office_grey": ("ConcretoArmado@2_Gris", "C5C4BE", 16), "spandrel": ("AluminioCepillado_BlancoTotal", "54646A", 9),
    "spandrel_green": ("AluminioCepillado_BlancoTotal", "4E6A60", 9), "spandrel_bronze": ("AluminioCepillado_BlancoTotal", "6A5442", 9), "terracotta": ("Ceramica_Terracota", "A5735A", 7),
    "deco_green": ("Ceramica_Verde", "6F9385", 7), "deco_gold": ("Laton_Viejo", "C2A56C", 6), "tile_roof": ("TejaBarro@2_Terracota", "B08A74", 11), "roof_tar": ("Pavimento@2_Negro", "8E8B86", 24),
    "roof_gravel": ("Grava_Gris", "A9A49A", 15), "mullion": ("AluminioCepillado_BlancoTotal", "8E9496", 8), "mullion_dark": ("AluminioCepillado_BlancoTotal", "3C4246", 8),
    "glass_blue": ("VidrioTemplado_Azulado", "6E93A6", 13), "glass_green": ("VidrioTemplado_Verdoso", "6C8C80", 13), "glass_bronze": ("VidrioTemplado_Gris", "8A7460", 13),
    "void": ("ConcretoPulido_Grafito", "26282A", 20),
    "sign_red": ("PlasticoIndustrial_BlancoTotal", "A03A2C", 9), "sign_blue": ("PlasticoIndustrial_BlancoTotal", "2C4C74", 9), "sign_green": ("PlasticoIndustrial_BlancoTotal", "2E6348", 9),
    "sign_yellow": ("PlasticoIndustrial_BlancoTotal", "D2A23A", 9), "sign_white": ("PlasticoIndustrial_BlancoTotal", "DDD8CA", 9), "sign_black": ("PlasticoIndustrial_BlancoTotal", "24262A", 9),
    "sign_teal": ("PlasticoIndustrial_BlancoTotal", "2F7C80", 9), "sign_orange": ("PlasticoIndustrial_BlancoTotal", "C8672A", 9), "neon_off": ("PlasticoIndustrial_BlancoTotal", "B99A90", 6),
    "awning_red": ("LonaMilitar@2_BlancoTotal", "8E3B2C", 8), "awning_green": ("LonaMilitar@2_BlancoTotal", "3F5F4C", 8), "awning_tan": ("LonaMilitar@2_BlancoTotal", "B79F74", 8),
    # The streets
    "road": ("Pavimento@2_GrisGastado", "B0ACA4", 30), "road_new": ("Pavimento@1_Negro", "A09D99", 30), "road_bad": ("Pavimento@3_Negro", "8F8A83", 26),
    "pavement": ("ConcretoArmado@1_Gris", "CFC9BC", 12), "pavement_old": ("ConcretoDesgastado@2_Arena", "C5BAA6", 14), "kerb": ("ConcretoPulido_Arena", "BDB5A6", 9),
    "lot": ("ConcretoDesgastado@2_Gris", "B7AFA2", 26), "soil": ("TierraSeca_Ocre", "B9A78C", 26), "lawn": ("Pasto_Seco", "B8AE86", 20), "line_white": ("ConcretoPulido_BlancoTotal", "CFCBC0", 12),
    "line_yellow": ("ConcretoPulido_BlancoTotal", "C29A36", 12), "palm_trunk": ("MaderaEnvejecida@2_Marron", "A38F78", 4), "palm_leaf": ("Hojarasca_Verde", "7F8A54", 4), "palm_dead": ("Hojarasca_Seca", "A08C62", 4),
    "ivy": ("Hojarasca_Verde", "6F7448", 5), "tree_leaf": ("Hojarasca_Otono", "8C8452", 5), "weed": ("Pasto_Seco", "A89A66", 5),
    # Inside
    "paper_wall": ("PlacaYeso@1_Crema", "D2C6AE", 16), "paper_bad": ("PlacaYeso@2_Crema", "C8B79A", 16), "paper_blue": ("PlacaYeso@1_GrisAzulado", "B5C0C4", 16), "paper_rose": ("PlacaYeso@1_Crema", "D0B0A2", 16), "paper_green": ("PlacaYeso@1_VerdeAgua", "B4C2B2", 16), "paper_white": ("PlacaYeso@1_Blanco", "D8D4CA", 16),
    "marble_floor": ("Marmol@1_Crema", "CFC4B0", 12), "marble_green": ("Marmol@1_Verde", "9DAA98", 12), "marble_black": ("Marmol@1_NegroMarquina", "A9A7A4", 12), "checker": ("BaldosaHidraulica@2_Negra", "BDB6A8", 10),
    "vinyl": ("AzulejoBano@1_Gris", "C6C2B4", 10), "tile_store": ("AzulejoBano@1_Blanco", "D6D2C6", 9), "boards": ("MaderaRoble@2_Natural", "B9A48A", 9), "boards_dark": ("MaderaNogal@2_Natural", "AE9A88", 9),
    "carpet_wine": ("Alfombra@2_RojoVino", "B8A29A", 10), "carpet_sand": ("Alfombra@2_Arena", "BDB09A", 10), "carpet_plain": ("Alfombra@1_BlancoTotal", "7C8076", 10),
    "velvet": ("TejidoBalistico_BlancoTotal", "7A2424", 4), "velvet_dark": ("TejidoBalistico_BlancoTotal", "4A1A1C", 4), "fabric_teal": ("TejidoBalistico_BlancoTotal", "44706E", 4),
    "fabric_mustard": ("TejidoBalistico_BlancoTotal", "B08A3E", 4), "fabric_grey": ("TejidoBalistico_BlancoTotal", "77746C", 4), "fabric_cream": ("TejidoBalistico_BlancoTotal", "CFC4AC", 4), "fabric_brown": ("TejidoBalistico_BlancoTotal", "6E5140", 4),
    "cabinet_white": ("PlasticoIndustrial_BlancoTotal", "CFC8B8", 8), "cabinet_teal": ("PlasticoIndustrial_BlancoTotal", "6F8F8A", 8), "counter": ("Granito@0_Gris", "A9A59D", 8), "enamel": ("PlasticoIndustrial_BlancoTotal", "D9D5CA", 6),
    "steel_vault": ("AceroSolido@1_Natural", "C0C2C2", 9), "gold": ("Laton_Dorado", "E2BC5A", 4), "cash": ("CartonCorrugado_BlancoTotal", "8FA383", 3), "cash_band": ("CartonCorrugado_BlancoTotal", "D8CDB0", 3),
    "engine_red": ("AceroCorten@1_BlancoTotal", "A8281E", 10), "bunker_gear": ("TejidoBalistico_BlancoTotal", "9C8250", 4), "reflect": ("PlasticoIndustrial_BlancoTotal", "CFE04A", 4),
    "goods_red": ("PlasticoIndustrial_BlancoTotal", "A8402F", 4), "goods_blue": ("PlasticoIndustrial_BlancoTotal", "3B6288", 4), "goods_green": ("PlasticoIndustrial_BlancoTotal", "56794A", 4),
    "goods_yellow": ("PlasticoIndustrial_BlancoTotal", "CDA544", 4), "goods_white": ("PlasticoIndustrial_BlancoTotal", "D8D3C6", 4), "goods_brown": ("CartonCorrugado_Kraft", "C2A884", 4),
})
mats.CLEAR.update({"glass_blue": 0.28, "glass_green": 0.28, "glass_bronze": 0.25})


def dark_lamps(store):
    """There is hardly any power: the lamps that no longer light, and the others a little warmer."""
    if "PanelLampOff" in store.props:
        return
    for name in ("PanelLamp", "TubeLamp"):
        old = store.props[name]
        solids = {("radome_old" if m.startswith("glow") else m): g for m, g in old["solids"].items()}
        store.props[name + "Off"] = {**old, "solids": solids, "lights": []}
        old["lights"] = [(p, (1, 0.9, 0.74), power * 0.8, reach, kind) for p, c, power, reach, kind in old["lights"]]


# What the roads add. Those of AsfaltoVial have their line in the middle of the tile, that goes along v: see ways.py.
mats.TABLE.update({
    "yellow_1": ("AsfaltoVial@1_LineaAmarilla", "C9C6C0", 14), "yellow_2": ("AsfaltoVial@2_LineaAmarilla", "BDB7AD", 14), "yellow_3": ("AsfaltoVial@3_LineaAmarilla", "ADA598", 14),
    "white_1": ("AsfaltoVial@1_LineaBlanca", "C9C6C0", 14), "white_2": ("AsfaltoVial@2_LineaBlanca", "BDB7AD", 14), "white_3": ("AsfaltoVial@3_LineaBlanca", "ADA598", 14),
    "tar_1": ("Pavimento@1_Negro", "D0CDC8", 14), "tar_2": ("Pavimento@2_Negro", "C2BCB2", 14), "tar_3": ("Pavimento@3_Negro", "B2AA9D", 14),
    "patch_new": ("Pavimento@1_Negro", "8D8B88", 12), "patch_old": ("Pavimento@2_GrisGastado", "B9B3A8", 12), "tar_edge": ("ConcretoRoto_Oscuro", "77716A", 9),
    "road_crack": ("ConcretoRoto_Oscuro", "3E3A36", 6), "gravel_road": ("Grava_Mixta", "B4A590", 16), "verge": ("Grava_Gris", "A79C8B", 14),
    "track_earth": ("Barro_Marron", "C8B59C", 22), "track_mud": ("Barro_Marron", "93816C", 18), "track_sand": ("TierraSeca_Ocre", "CDB792", 26), "track_red": ("TierraSeca_Rojiza", "A8988C", 26),
    "crater_earth": ("Tierra_Marron", "8A7866", 14), "crater_burnt": ("Ceniza_Oscura", "5B524A", 14),
    "sand_dune": ("Arena_Dorada", "DCC79D", 22), "sand_red": ("Arena_Rojiza", "9C938D", 22), "leaves_dry": ("Hojarasca_Seca", "B7A27A", 9), "leaves_wet": ("Hojarasca_Oscura", "9A8A62", 9),
    "moss": ("Musgo_Verde", "93995F", 10), "ash_drift": ("Ceniza_Gris", "A29A90", 14), "mud": ("Barro_Marron", "9C8973", 16),
    # Beside them
    "jersey": ("ConcretoArmado@1_Gris", "CFCABE", 11), "jersey_old": ("ConcretoArmado@2_Gris", "BDB5A6", 11), "bridge_wall": ("ConcretoEncofrado@2_Gris", "C6BFB2", 15), "bridge_dark": ("ConcretoEncofrado@2_Oscuro", "A79F93", 15),
    "pier": ("ConcretoReforzado@2_Gris", "C4BCAE", 16), "pier_dark": ("ConcretoReforzado@3_Gris", "A69D8F", 16), "guard": ("AceroGalvanizado@1_Natural", "BDBEBB", 6), "guard_old": ("MetalOxidado@1_Marron", "B59C8A", 6),
    "girder": ("AceroCorten@1_BlancoTotal", "5E7466", 10), "girder_rust": ("MetalOxidado@2_Marron", "A68C7C", 9), "girder_red": ("AceroCorten@2_BlancoTotal", "8A3A2C", 10), "girder_dark": ("AceroCorten@1_Oscuro", "9A8A7E", 10),
    "sign_road": ("PlasticoIndustrial_BlancoTotal", "2B5E45", 9), "sign_brown": ("PlasticoIndustrial_BlancoTotal", "6B4A30", 9), "sign_back": ("AceroGalvanizado@2_Claro", "B4B2AC", 8), "sign_ink": ("PlasticoIndustrial_BlancoTotal", "E3E0D4", 9),
    "pole_wood": ("MaderaEnvejecida@2_Gris", "A3917C", 5), "pole_dark": ("MaderaEnvejecida@2_Gris", "7E7264", 5), "wire": ("GomaAntideslizante_Negra", "4C4B4A", 5),
    "rock": ("Piedra_Gris", "B5AA9C", 16), "rock_red": ("Arenisca_Roja", "C4A08A", 18), "rock_moss": ("Piedra_Musgosa", "A8A58C", 14),
    "tunnel_wall": ("ConcretoEncofrado@2_Gris", "9E988D", 15), "tunnel_tile": ("AzulejoBano@2_Blanco", "B9B5A6", 9), "tunnel_dark": ("ConcretoReforzado@3_Oscuro", "A39A8E", 16),
    "bridge_stone": ("MuroPiedraSeca@1_Gris", "C6BBA8", 15), "bridge_stone_dark": ("Piedra@1_Gris", "A89E90", 12),
    # The metro
    "walkway": ("ConcretoArmado@2_Gris", "8F897E", 14), "rock_deep": ("Arenisca_Roja", "7E6F68", 18),
    "lining": ("ConcretoReforzado@2_Gris", "A39C90", 17), "lining_wet": ("ConcretoReforzado@3_Oscuro", "8C867C", 17), "ballast": ("Grava_Oscura", "8D867C", 12), "sleeper": ("MaderaEnvejecida@3_Oscura", "857A6E", 5),
    "rail_steel": ("AceroSolido@2_Natural", "9C8C7E", 6), "train_blue": ("AceroCorten@1_BlancoTotal", "3F6278", 10), "train_cream": ("AceroCorten@1_BlancoTotal", "CFC6AE", 10), "train_rust": ("MetalOxidado@2_Marron", "9E8878", 9),
    # Lorries: as those of the factories.
    "lorry_red": ("AceroCorten@1_BlancoTotal", "8E3426", 10), "lorry_blue": ("AceroCorten@1_BlancoTotal", "35556E", 10), "lorry_white": ("AceroCorten@1_BlancoTotal", "C9C4B8", 10), "machine_grey": ("BunkerAceroNegro_BlancoTotal", "70777A", 7),
    "gravel_grey": ("Grava_Gris", "A9A49A", 14), "gravel_dark": ("Grava_Oscura", "8E8982", 12), "glass_crumbs": ("VidrioVentana_Azulado", "9FB4B4", 4), "glass_dirty": ("VidrioVentana_Azulado", "8C938A", 8), "machine_red": ("BunkerAceroNegro_BlancoTotal", "8E3A2C", 7), "stainless_old": ("AceroGalvanizado@1_Claro", "C5C6C2", 10), "sheet_white": ("ChapaCorrugada@1_Zinc", "C9C6BC", 10), "sheet_cream": ("ChapaCorrugada@2_Zinc", "BFB193", 10), "plank": ("MaderaEnvejecida@2_Marron", "A89680", 8),
    "steel_white_old": ("AceroCorten@1_BlancoTotal", "C8C2B2", 10), "canopy_red": ("AceroCorten@1_BlancoTotal", "9A3A2C", 12), "canopy_teal": ("AceroCorten@1_BlancoTotal", "3B7274", 12),
})
mats.GLOW.update({"glow_emergency": ("7DFFB2", 2.2), "glow_flare": ("FF5030", 7), "glow_hazard": ("FFA21E", 4)})

# The rusty bars of ConcretoArmado@1 and @2 look like letters or signs from afar, and those of ConcretoReforzado@3 (and, smaller, @2) like red crosses: Roblox could take
# them for what they are not. These took their place on 2026-12-31. With BARS=1 everything is made with the textures of before, that are above.
NO_BARS = {
    "office_wall": "ConcretoEncofrado@1_Arena", "office_grey": "ConcretoEncofrado@2_Gris", "pavement": "ConcretoDesgastado@1_Gris", "walkway": "ConcretoDesgastado@2_Gris",
    "jersey": "ConcretoEncofrado@1_Gris", "jersey_old": "ConcretoEncofrado@2_Gris",
    "wall_old": "ConcretoReforzado@1_Gris", "facade_old": "ConcretoReforzado@1_Gris", "facade_burnt": "ConcretoReforzado@1_Oscuro", "pier": "ConcretoReforzado@1_Gris", "lining": "ConcretoReforzado@1_Gris",
    "wall_bad": "ConcretoEncofrado@3_Gris", "pier_dark": "ConcretoEncofrado@3_Gris", "tunnel_dark": "ConcretoEncofrado@3_Oscuro", "lining_wet": "ConcretoEncofrado@3_Oscuro",
    "brick_paint": "LadrilloPintado@0_Blanco",  # Not used in the roads so far. The red brick under its worn paint looked like splashes of blood.
}
if not os.environ.get("BARS"):
    for _m, _texture in NO_BARS.items():
        mats.TABLE[_m] = (_texture, *mats.TABLE[_m][1:])
    _left = [m for m, v in mats.TABLE.items() if v[0].startswith(("ConcretoArmado@", "ConcretoReforzado@2", "ConcretoReforzado@3"))]
    assert not _left, _left
