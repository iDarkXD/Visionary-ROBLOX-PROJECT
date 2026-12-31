"""What the radio station takes from the generators of the air base and of the plant, and the materials that it adds.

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
    # Outside: concrete that nobody has looked after in the snow. Never ConcretoArmado from level 1 nor ConcretoReforzado from level 2:
    # from afar their rusty bars look like letters or crosses.
    "walk": ("ConcretoDesgastado@1_Gris", None, 14),
    "wall": ("ConcretoReforzado@1_Gris", "D9D8D2", 16),
    "wall_old": ("ConcretoDesgastado@2_Gris", "C9C7C0", 16),
    "wall_bad": ("ConcretoEncofrado@3_Gris", "B7B3AB", 16),
    "wall_dark": ("ConcretoReforzado@1_Oscuro", None, 16),
    "fence_wall": ("ConcretoEncofrado@1_Gris", "D5D3CC", 13),
    "fence_wall_old": ("ConcretoEncofrado@2_Gris", "C2BFB7", 13),
    "facade": ("ConcretoReforzado@1_Gris", "DDD6C6", 16),
    "facade_old": ("ConcretoDesgastado@2_Gris", "D2CABA", 16),
    "facade_burnt": ("ConcretoDesgastado@2_Oscuro", "8A827A", 16),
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
mats.CLEAR["ice"] = 0.35
mats.CLEAR["glass_studio"] = 0.86
mats.CLEAR["mesh"] = 0.55
mats.GLOW.update({
    "glow_crt": ("7BFFB0", 1.4), "glow_onair": ("FF3A22", 4), "glow_fire": ("FF6A12", 3), "glow_beacon": ("FF2A18", 9), "glow_lamp": ("FFC58A", 5), "glow_meter": ("FFC46A", 1.6),
})
lib.SWAP["ConcretoArmado"] = "walk"  # The feet of the dishes of the bunker.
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
