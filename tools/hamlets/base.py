"""What the small towns take from the generators of the air base and of the plant, and the materials that they add.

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
import camp  # noqa: E402,F401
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
    # Painted boards of the houses. Their texture has five boards in a tile: house.py cuts it by them.
    "lap_white": ("MaderaEnvejecida_BlancoTotal", "EDEAE0", 5),
    "lap_old": ("MaderaEnvejecida_PinturaBlanca", "D8D2C4", 5),
    "lap_yellow": ("MaderaEnvejecida_BlancoTotal", "D9BE84", 5),
    "lap_blue": ("MaderaEnvejecida_BlancoTotal", "8FA9B4", 5),
    "lap_green": ("MaderaEnvejecida_BlancoTotal", "94A888", 5),
    "lap_pink": ("MaderaEnvejecida_BlancoTotal", "C99686", 5),
    "lap_red": ("MaderaEnvejecida_BlancoTotal", "8A3A2C", 5),
    "lap_barn": ("MaderaEnvejecida_BlancoTotal", "7E3529", 6),
    "lap_grey": ("MaderaEnvejecida@1_Gris", "C6C2B8", 5),
    "lap_brown": ("MaderaEnvejecida@1_Marron", None, 5),
    "lap_dark": ("MaderaEnvejecida@1_Oscura", None, 5),
    "lap_burnt": ("MaderaQuemada_Carbon", "B8B0AA", 5),
    "trim_white": ("Contrachapado_BlancoTotal", "DDD9CC", 11),
    "trim_dark": ("Contrachapado_BlancoTotal", "52443A", 11),
    "trim_green": ("Contrachapado_BlancoTotal", "4A6450", 11),
    "trim_blue": ("Contrachapado_BlancoTotal", "547386", 11),
    "trim_red": ("Contrachapado_BlancoTotal", "86352A", 11),
    "trim_burnt": ("MaderaQuemada_Carbon", "8C8682", 6),
    # Logs, stone, brick, stucco
    "log": ("MaderaEnvejecida_Marron", "B59F88", 5),
    "log_grey": ("MaderaEnvejecida@1_Gris", "A89C8C", 5),
    "log_end": ("MaderaAbedul_Natural", "B09C80", 4),
    "chink": ("ConcretoPulido_BlancoTotal", "A39C8C", 8),
    "stone": ("MuroPiedraSeca_Gris", "D8D2C6", 9),
    "stone_warm": ("MuroPiedraSeca_Ocre", "D2C8B8", 9),
    "brick": ("LadrilloComun@1_Rojo", "D0BDB4", 9),
    "brick_old": ("LadrilloAntiguo@1_Rojo", "C8B4AA", 9),
    "brick_bad": ("LadrilloComun@2_Rojo", "C2AEA4", 9),
    "brick_white": ("LadrilloAntiguo@1_Encalado", None, 9),
    "brick_soot": ("LadrilloAntiguo_Quemado", "8C827A", 9),
    "stucco": ("Estuco@1_Blanco", "E8E0CE", 14),
    "stucco_old": ("Estuco@2_Blanco", "DCD2BE", 14),
    "stucco_yellow": ("Estuco@1_Amarillo", "E2D8C4", 14),
    "stucco_blue": ("Estuco@1_Celeste", "D8DCD8", 14),
    "stucco_pink": ("Estuco@1_Salmon", "E0D2C6", 14),
    "stucco_bad": ("Estuco@2_Salmon", "D2C2B4", 14),
    "adobe": ("Estuco@1_Blanco", "C69C70", 14),
    "adobe_old": ("Estuco@2_Blanco", "B78C62", 14),
    "block": ("BloqueCemento@1_Gris", "C9C6BE", 10),
    "footing": ("ConcretoDesgastado@1_Gris", "B9B4A8", 14),
    "slab": ("ConcretoDesgastado@2_Gris", None, 26),
    "slab_new": ("ConcretoDesgastado@1_Gris", "D0CCC2", 20),
    # Under the boards, and over the houses
    "sheath": ("TableroOSB_Oscuro", "8F7E68", 9),
    "stud": ("MaderaPino_Natural", "B89E7C", 6),
    "stud_old": ("MaderaEnvejecida_Marron", "A08A74", 5),
    "deck_wood": ("MaderaEnvejecida_Gris", "C2B6A8", 6),
    "shingle": ("Pizarra_Oxidada", "C6C0B8", 7),
    "shingle_grey": ("Pizarra_BlancoTotal", "5C5C5A", 7),
    "shingle_green": ("Pizarra_BlancoTotal", "46554A", 7),
    "shingle_red": ("Pizarra_BlancoTotal", "6E4238", 7),
    "shingle_burnt": ("Pizarra_BlancoTotal", "2C2A28", 7),
    "shake": ("MaderaEnvejecida_Gris", "B4A898", 5),
    "tin": ("ChapaCorrugada@1_Zinc", "A9ABA8", 8),
    "tin_rust": ("ChapaCorrugada@2_Roja", "A88C7C", 8),
    "tin_old": ("ChapaCorrugada@2_Zinc", "A08E7E", 8),
    "tin_green": ("ChapaCorrugada@1_Verde", "A9AFA4", 8),
    "tin_blue": ("ChapaCorrugada@1_Azul", "9FA6A8", 8),
    "roof_tile": ("TejaBarro@1_Terracota", "C9B4A6", 7),
    "roof_tile_old": ("TejaBarro@1_Marron", "C2B4A6", 7),
    "thatch": ("Pasto_Seco", "B8A47E", 5),
    "tar": ("Pavimento@1_Negro", "8E8C88", 18),
    # Inside
    "paper_cream": ("PlacaYeso@1_Crema", "E0D6C0", 13),
    "paper_green": ("PlacaYeso@1_BlancoTotal", "A9B89A", 13),
    "paper_blue": ("PlacaYeso@1_BlancoTotal", "9DB1BC", 13),
    "paper_rose": ("PlacaYeso@1_BlancoTotal", "C9A298", 13),
    "paper_mustard": ("PlacaYeso@1_BlancoTotal", "C8AE74", 13),
    "paper_white": ("PlacaYeso@1_BlancoTotal", "D9D5CA", 13),
    "paper_bad": ("PlacaYeso@2_BlancoTotal", "CFC8B8", 13),
    "paper_worse": ("PlacaYeso@3_BlancoTotal", "BFB6A4", 13),
    "plank_wall": ("MaderaPino_Natural", "DCC4A4", 6),
    "plank_wall_dark": ("MaderaRoble@1_Oscuro", "C0B0A0", 7),
    "ceiling_home": ("PlacaYeso@1_BlancoTotal", "D6D1C4", 16),
    "ceiling_bad": ("PlacaYeso@2_BlancoTotal", "C2BAA8", 16),
    "floor_oak": ("MaderaRoble@1_Natural", "F2E6DA", 7),
    "floor_dark": ("MaderaRoble@1_Oscuro", "FFF4EA", 7),
    "floor_pine": ("MaderaPino@1_Natural", "E0CDB4", 7),
    "floor_old": ("MaderaEnvejecida@1_Marron", "E6D6C6", 6),
    "floor_checks": ("BaldosaHidraulica@1_Terracota", "CFC4B6", 7),
    "floor_blue": ("BaldosaHidraulica@1_Azul", "C9C4B8", 7),
    "floor_green": ("BaldosaHidraulica@1_Verde", "C9C4B8", 7),
    "floor_bath": ("AzulejoBano@1_Blanco", "C6C6BE", 6),
    "tile_wall": ("AzulejoBano@1_BlancoTotal", "D8D6CC", 7),
    "tile_wall_green": ("AzulejoBano@1_Menta", "D0D2C8", 7),
    "tile_wall_bad": ("AzulejoBano@2_BlancoTotal", "CFCCC0", 7),
    "carpet_beige": ("Alfombra@1_Arena", "BDB2A2", 9),
    "carpet_old_red": ("Alfombra@1_RojoVino", "B4A29A", 9),
    "carpet_old_blue": ("Alfombra@1_AzulNoche", "B9BCC0", 9),
    "enamel": ("Ceramica_Blanca", "DAD7CC", 6),
    "enamel_old": ("Ceramica_Blanca", "B8B09C", 6),
    "enamel_green": ("Ceramica_Blanca", "8FAE9C", 6),
    "enamel_red": ("Ceramica_Blanca", "9C4236", 6),
    "cab_white": ("Contrachapado_BlancoTotal", "D2CDBE", 11),
    "cab_green": ("Contrachapado_BlancoTotal", "869B82", 11),
    "cab_blue": ("Contrachapado_BlancoTotal", "748D9A", 11),
    "cab_wood": ("MaderaRoble_Natural", "DCC6AE", 7),
    "counter": ("Terrazo_Claro", "B8B2A4", 9),
    "counter_wood": ("MaderaRoble@1_Oscuro", "C8B6A2", 7),
    "oak": ("MaderaRoble_Natural", "EAD6C0", 7),
    "oak_dark": ("MaderaNogal_Natural", "D8C4B0", 7),
    "pine": ("MaderaPino_Natural", "CBB28E", 6),
    "cloth_red": ("TejidoBalistico_BlancoTotal", "7E3A32", 4),
    "cloth_green": ("TejidoBalistico_BlancoTotal", "5E6E52", 4),
    "cloth_blue": ("TejidoBalistico_BlancoTotal", "4F6678", 4),
    "cloth_brown": ("TejidoBalistico_BlancoTotal", "77604A", 4),
    "cloth_cream": ("TejidoBalistico_BlancoTotal", "CFC4AC", 4),
    "cloth_mustard": ("TejidoBalistico_BlancoTotal", "B08A44", 4),
    "cloth_grey": ("TejidoBalistico_BlancoTotal", "7C7E7C", 4),
    "mattress": ("LonaMilitar_BlancoTotal", "B9AE98", 5),
    "mattress_bad": ("LonaMilitar@1_BlancoTotal", "A8987C", 5),
    "curtain_a": ("TejidoBalistico_BlancoTotal", "A89C84", 4),
    "curtain_b": ("TejidoBalistico_BlancoTotal", "8C5A4C", 4),
    "curtain_c": ("TejidoBalistico_BlancoTotal", "6E8490", 4),
    "paper": ("CartonCorrugado_BlancoTotal", "E3DCC6", 4),
    "paper_old": ("CartonCorrugado_BlancoTotal", "C9B88F", 4),
    "book_a": ("CartonCorrugado_BlancoTotal", "7C3A30", 4),
    "book_b": ("CartonCorrugado_BlancoTotal", "3F5868", 4),
    "book_c": ("CartonCorrugado_BlancoTotal", "566446", 4),
    "book_d": ("CartonCorrugado_BlancoTotal", "B79A5C", 4),
    "crt": ("VidrioTemplado_Gris", "39413F", 9),
    "beige": ("PlasticoIndustrial_BlancoTotal", "C2B698", 6),
    "bottle_green": ("VidrioVentana_Verdoso", "4E6A44", 4),
    "bottle_brown": ("VidrioVentana_Bronce", "7A4E26", 4),
    "glass_home": ("VidrioVentana_Claro", "A9B6B8", 9),
    "stained_glass": ("Vitral_Catedral", None, 5),
    "mirror": ("Espejo_Plata", "A9ADAC", 8),
    "iron_old": ("HierroFundido_Negro", "B8B2AA", 6),
    "rusty": ("MetalOxidado@1_Marron", "B49E90", 8),
    "rusty_dark": ("MetalOxidado@2_Marron", "8E7668", 8),
    "galva": ("AceroGalvanizado@1_Natural", "B9BBBB", 9),
    "galva_old": ("AceroGalvanizado@2_Claro", "B4AC9E", 9),
    "red_paint": ("AceroCorten@1_BlancoTotal", "93372A", 10),
    "green_paint": ("AceroCorten@1_BlancoTotal", "4C6650", 10),
    "blue_paint": ("AceroCorten@1_BlancoTotal", "4F7084", 10),
    "yellow_paint": ("AceroCorten@1_BlancoTotal", "C2912E", 10),
    "white_paint": ("AceroCorten@1_BlancoTotal", "CFCBBF", 10),
    "sign_white": ("Contrachapado_BlancoTotal", "D6D0C0", 11),
    "sign_green": ("BunkerAceroNegro_BlancoTotal", "35573F", 8),
    # The ground of the villages, and what grows in it
    "road": ("Pavimento@1_GrisGastado", "B8B4AC", 24),
    "road_bad": ("Pavimento@2_GrisGastado", "ACA69C", 24),
    "road_paint": ("ConcretoPulido_BlancoTotal", "C2A24C", 12),
    "road_white": ("ConcretoPulido_BlancoTotal", "C6C2B6", 12),
    "kerb": ("ConcretoDesgastado@1_Gris", "BDB8AC", 12),
    "dirt": ("Tierra_Marron", "C2AC92", 18),
    "dirt_dry": ("TierraSeca_Ocre", "C6B498", 20),
    "dirt_dark": ("Tierra_Negra", "C4B4A4", 16),
    "lane_gravel": ("Grava_Gris", "B4ACA0", 12),
    "straw": ("Pasto_Seco", "D8BE84", 5),
    "straw_old": ("Pasto_Seco", "A89468", 5),
    "corn": ("Hojarasca_Seca", "C8B07A", 3),
    "corn_green": ("Hojarasca_Verde", "A4AC6C", 3),
    "ivy": ("Hojarasca_Verde", "8A9A6C", 2.4),
    "ivy_dry": ("Hojarasca_Seca", "9C8C70", 2.4),
    "weed": ("Pasto_Seco", "B4AC7C", 4),
    "weed_green": ("Pasto_Verde", "94A070", 4),
    "fern": ("Hojarasca_Verde", "6E8E4E", 2.4),
    "palm_leaf": ("Hojarasca_Verde", "7C9654", 3),
    "palm_dry": ("Hojarasca_Seca", "A48C60", 3),
    "bark": ("MaderaEnvejecida@2_Gris", "8B8278", 7),
    "bark_dead": ("MaderaEnvejecida_Gris", "8F877B", 6),
    "snow": ("Nieve_Blanca", "EEF2F6", 14),
    "snow_dirty": ("Nieve_Sucia", "DDE1E5", 14),
    "ice": ("Hielo_Claro", "CFE2EA", 6),
    "rubble": ("ConcretoRoto_Gris", "ADA89E", 12),
    "ply": ("Contrachapado@2_Natural", "B5A78F", 8),
    "tarp_blue": ("LonaMilitar@1_BlancoTotal", "4C6C80", 7),
    "tarp_green": ("LonaMilitar@1_VerdeOliva", None, 7),
    "car_rust": ("MetalOxidado@2_Marron", "9A8072", 8),
    "car_burnt": ("MetalOxidado@3_Marron", "5E544E", 8),
    "bag_black": ("LonaMilitar_NegroMate", "6A6A70", 4),
    "bag_white": ("LonaMilitar_BlancoTotal", "B9B7AC", 4),
    "cardboard": ("CartonCorrugado_Kraft", "B0A088", 5),
    "tarp_brown": ("LonaMilitar_Arena", "9C8468", 7),
    "cactus": ("Hojarasca_Verde", "6C8A58", 5),
    "sand": ("Arena_Dorada", "C8B28C", 22),
    "mud": ("Barro_Marron", "8A7E6C", 20),
    "pine_leaf": ("Hojarasca_Verde", "5E7258", 9),
    "snow_leaf": ("Hojarasca_Verde", "D2DCDF", 9),
    "water_pond": ("VidrioVentana_Verdoso", "4A5A3C", 14),
})
# Red brick that shows under white paint looks like splashes of blood from afar, and the rusty bars of ConcretoArmado@1 and @2 and ConcretoReforzado@2 and @3 like letters
# or crosses: Roblox could take them for what they are not. These took their place on 2026-12-31 (nothing here used the concrete with bars). With BARS=1, as in tools/city,
# everything is made with the textures of before, that are above.
CALM = {"brick_white": "LadrilloAntiguo@0_Encalado", "stucco_old": "PlacaYeso@2_BlancoTotal", "adobe_old": "Estuco@1_Blanco", "stucco_bad": "Estuco@1_Salmon"}
if not os.environ.get("BARS"):
    for _m, _texture in CALM.items():
        mats.TABLE[_m] = (_texture, *mats.TABLE[_m][1:])
    _left = [m for m, v in mats.TABLE.items() if re.match(r"ConcretoArmado@[12]|ConcretoReforzado@[23]|LadrilloPintado@[12]", v[0])]
    assert not _left, _left

mats.CLEAR.update({"ice": 0.35, "glass_home": 0.62, "bottle_green": 0.3, "bottle_brown": 0.3, "mesh": 0.55, "water_pond": 0.2, "stained_glass": 0.25})
mats.GLOW.update({"glow_fire": ("FF6A12", 3), "glow_lamp": ("FFC58A", 5), "glow_candle": ("FFB066", 6)})
kit.FONTS.update({"STENCIL": "C:/Windows/Fonts/STENCIL.TTF", "HAND": "C:/Windows/Fonts/segoeprb.ttf", "SERIF": "C:/Windows/Fonts/georgiab.ttf"})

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
    camp.props(store)
    lib.load(store, "Locker", "Chair", "WallMedkit", "FilingCabinet", "VendingMachine", "Sofa", "Bench", "ToolCart", "MilitaryCrate", "WoodenCrate", "AmmoBox", "WeaponCabinet")
    for p in store.props.values():
        for old in OFF:
            if old in p["solids"]:
                p["solids"]["crt"] = p["solids"]["crt"] + p["solids"].pop(old)
