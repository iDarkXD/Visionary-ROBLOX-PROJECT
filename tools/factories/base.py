"""What the factories take from the generators of the air base and of the plant, and the materials that they add.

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

P = "BunkerAceroNegro_BlancoTotal"  # Painted steel
mats.TABLE.update({
    # Ground
    "asphalt": ("Pavimento@2_Negro", "A5A6AA", 22), "asphalt_old": ("Pavimento@2_GrisGastado", "B4B1AA", 24), "yard": ("ConcretoDesgastado@2_Gris", "B9B5AB", 26), "yard_dark": ("ConcretoDesgastado@2_Oscuro", "B0ABA2", 26),
    "slab": ("ConcretoDesgastado@1_Gris", None, 26), "kerb": ("ConcretoPulido@2_GrisClaro", "B9B6AC", 10), "walk": ("ConcretoDesgastado@1_Gris", "BDB8AC", 12), "gravel_grey": ("Grava_Gris", "A9A49A", 14), "gravel_dark": ("Grava_Oscura", "8E8982", 12),
    "mud": ("Barro_Marron", "9C8F80", 16), "dirt": ("Tierra_Marron", "A89C8C", 24), "dry_grass": ("Pasto_Seco", "B9B79C", 18), "weed": ("Hojarasca_Seca", "9C9468", 3), "ivy": ("Hojarasca_Verde", "6E7F52", 3), "ivy_dry": ("Hojarasca_Seca", "8E7A55", 3), "bark_dead": ("MaderaEnvejecida_Gris", "8B8278", 5),
    "floor_mill": ("ConcretoPulido@2_Grafito", "A9A6A0", 22), "floor_oil": ("ConcretoPulido@3_Grafito", "7D7870", 22), "floor_grey": ("ConcretoPulido@2_GrisClaro", "A9A69E", 22), "floor_green": ("BunkerPisoEpoxico_BlancoTotal", "61766A", 20), "floor_red": ("BunkerPisoEpoxico_BlancoTotal", "7B5A4E", 20),
    "oil": ("ConcretoPulido@1_Grafito", "2B2825", 9), "puddle": ("VidrioTemplado_Gris", "5C6468", 9), "rust_stain": ("MetalOxidado@1_Marron", "7A5B48", 9),
    # Walls
    "brick": ("LadrilloAntiguo@1_Rojo", "B9A096", 9), "brick_old": ("LadrilloAntiguo@2_Rojo", "AB9388", 9), "brick_bad": ("LadrilloAntiguo@3_Rojo", "9C877C", 9), "brick_soot": ("LadrilloAntiguo@2_Quemado", "8C817A", 9), "brick_tan": ("LadrilloComun@2_Amarillo", "BCAA90", 9),
    "brick_white": ("LadrilloPintado@2_Blanco", "C5C0B4", 9), "brick_green": ("LadrilloPintado@2_Verde", "A5ABA0", 9), "brick_fire": ("LadrilloRefractario@2_Crema", "B79F85", 8), "block": ("BloqueCemento@1_Gris", "CFCBC1", 12), "block_old": ("BloqueCemento@2_Gris", "BDB8AD", 12), "block_dark": ("BloqueCemento@2_Oscuro", "A9A59C", 12),
    "concrete": ("ConcretoEncofrado@1_Gris", "D2CEC4", 14), "concrete_old": ("ConcretoEncofrado@2_Gris", "C0BBB0", 14), "concrete_dark": ("ConcretoEncofrado@2_Oscuro", "9C978E", 14), "concrete_bad": ("ConcretoReforzado@3_Gris", "B7B3AB", 16), "wall_old": ("ConcretoReforzado@2_Gris", "C9C7C0", 16), "wall_bad": ("ConcretoReforzado@3_Gris", "B7B3AB", 16), "facade_burnt": ("ConcretoReforzado@2_Oscuro", "8A827A", 16),
    "render_white": ("Estuco@2_Blanco", "C9C5BA", 15), "render_cream": ("Estuco@2_Blanco", "CBB996", 15), "stone_trim": ("Caliza@2_Crema", "B9AD97", 13), "core": ("ConcretoRoto_Gris", "B5B0A6", 9), "rubble": ("ConcretoRoto_Gris", "ADA89E", 12), "rubble_brick": ("LadrilloAntiguo@3_Rojo", "97857B", 7),
    # Sheets of the halls
    "sheet_zinc": ("ChapaCorrugada@1_Zinc", "B4B6B4", 12), "sheet_zinc_old": ("ChapaCorrugada@2_Zinc", "A39C92", 12), "sheet_blue": ("ChapaCorrugada@2_Azul", "8FA0A8", 12), "sheet_green": ("ChapaCorrugada@2_Verde", "8FA092", 12), "sheet_red": ("ChapaCorrugada@2_Roja", "A3948C", 12), "sheet_rust": ("ChapaCorrugada@3_Roja", "A08C82", 12), "sheet_white": ("ChapaCorrugada_BlancoTotal", "C6C4BA", 12), "sheet_cream": ("ChapaCorrugada_BlancoTotal", "B9A985", 12), "sheet_burnt": ("ChapaCorrugada@3_Zinc", "6B625B", 12),
    "sheet_clear": ("VidrioEsmerilado_Verdoso", "B9C2B4", 8), "insulated": ("BunkerMamparo_BlancoTotal", "C9CAC4", 12), "insulated_old": ("BunkerMamparo_BlancoTotal", "A9A79C", 12),
    # Metal
    "girder": (P, "6F7B80", 7), "girder_rust": ("MetalOxidado@1_Marron", "A08C7E", 8), "girder_green": (P, "5B7263", 7), "girder_red": (P, "7E4336", 7), "girder_blue": (P, "44586B", 7), "angle_rust": ("MetalOxidado@1_Marron", "B49E90", 8), "rust": ("MetalOxidado@1_Marron", "AE988A", 8), "rust_dark": ("MetalOxidado@2_Oscuro", "998A80", 8), "rust_red": ("MetalOxidado@1_Naranja", "A58A78", 8),
    "machine_green": (P, "5C7A68", 7), "machine_grey": (P, "7F888A", 7), "machine_blue": (P, "4A6A86", 7), "machine_cream": (P, "B7AC8C", 7), "machine_orange": (P, "B9622A", 7), "machine_red": (P, "8C3A2E", 7), "machine_yellow": (P, "BE932B", 7), "bed_steel": ("AluminioCepillado@2_Grafito", "A7A8A6", 6), "bright": ("AluminioCepillado@1_Natural", "C9CACA", 6), "stainless": ("AluminioCepillado@1_Natural", "D2D3D0", 9), "stainless_old": ("AluminioCepillado@2_Natural", "B3B0A8", 9),
    "iron_old": ("HierroFundido@2_Negro", "B0A8A2", 8), "iron_brown": ("HierroFundido@2_Pardo", "A69A90", 8), "furnace": ("HierroFundido@2_Pardo", "7F726A", 11), "tank_white": ("AceroCorten@1_BlancoTotal", "CFCCC0", 14), "tank_old": ("AceroCorten@2_BlancoTotal", "B9B2A2", 14), "tank_green": ("AceroCorten@2_BlancoTotal", "71826F", 14), "tank_grey": ("AceroCorten@2_BlancoTotal", "8F9391", 14), "tank_rust": ("AceroCorten@2_Rojizo", "A99588", 14),
    "pipe_grey": (P, "8C9293", 6), "pipe_yellow": (P, "B9912E", 6), "pipe_green": (P, "4E7258", 6), "pipe_red": (P, "8B3A30", 6), "pipe_blue": (P, "456A87", 6), "lagging": ("AluminioCepillado@2_Natural", "BDBBB4", 7), "copper": ("AceroSolido_Natural", "B8754C", 6), "deck": ("PlanchaDiamantada@1_Acero", "AEB2B4", 5), "deck_rust": ("PlanchaDiamantada@2_Acero", "A3968A", 5), "belt": ("GomaAntideslizante_Negra", "8A8A88", 5), "rail_steel": ("AceroSolido@1_Grafito", "A79C92", 6), "shutter": ("ChapaCorrugada@1_Zinc", "8FA3A5", 9), "shutter_old": ("ChapaCorrugada@2_Zinc", "96918A", 9),
    "car_white": (P, "C9C7BE", 9), "car_primer": (P, "8D8F8B", 9), "car_burnt": ("MetalOxidado@3_Marron", "5E544E", 8), "car_rust": ("MetalOxidado@2_Marron", "9A8072", 8), "lorry_red": (P, "7C2F26", 9), "lorry_blue": (P, "3A5870", 9), "lorry_green": (P, "4C6650", 9), "lorry_white": (P, "BDBCB3", 9), "brass_shell": ("Laton@1_Viejo", "C9AE73", 3),
    # Inside
    "plaster_old": ("PlacaYeso@2_Crema", "D2CCBC", 16), "plaster_green": ("PlacaYeso@1_VerdeAgua", "C3CDC2", 16), "plaster_worn": ("PlacaYeso@2_GrisAzulado", "BFC4C6", 16), "tile_old": ("AzulejoBano@2_Blanco", "D8D6CC", 8), "tile_floor": ("AzulejoBano@1_Gris", "B7B7B0", 9), "lino": ("Terrazo@1_Claro", "A9AB9F", 12), "lino_dark": ("Terrazo@1_Oscuro", "B5B2AA", 12), "carpet_old": ("Alfombra@1_Antracita", "B7B2AA", 10), "parquet": ("ParqueEspiga@1_Nogal", "B5AAA0", 9), "ceiling_old": ("BunkerTechoPaneles_BlancoMate", "C9C5B8", 12), "ceiling_tile": ("PlacaYeso@1_Blanco", "CFCBC0", 6), "smooth": ("ConcretoPulido@1_GrisClaro", "C2BFB6", 20),
    "beige": ("PlasticoIndustrial_BlancoTotal", "C2B698", 6), "beige_dark": ("PlasticoIndustrial_BlancoTotal", "8E8468", 6), "crt": ("VidrioTemplado_Gris", "39413F", 9), "paper_old": ("CartonCorrugado_BlancoTotal", "C9B88F", 4), "enamel_off": ("PlasticoIndustrial_BlancoTotal", "5A1612", 5), "lamp_dead": ("PlasticoIndustrial_BlancoTotal", "BDB8AA", 7),
    # Goods
    "timber": ("MaderaPino@1_Miel", "BFA98C", 8), "timber_grey": ("MaderaPino@2_Natural", "A39A8C", 8), "log_bark": ("MaderaEnvejecida@1_Oscura", "8E7C6C", 6), "log_end": ("MaderaRoble@1_Claro", "BFA585", 5), "plank": ("MaderaEnvejecida@1_Marron", "B0A08E", 7), "ply": ("Contrachapado@2_Natural", "B5A78F", 8), "sawdust": ("Arena_Dorada", "C2A878", 14), "cloth_red": ("TejidoBalistico_BlancoTotal", "7E3A33", 3), "cloth_blue": ("TejidoBalistico_BlancoTotal", "3F5C74", 3), "cloth_ochre": ("TejidoBalistico_BlancoTotal", "A58343", 3), "cloth_raw": ("TejidoBalistico_BlancoTotal", "C4BBA4", 3), "cloth_green": ("TejidoBalistico_BlancoTotal", "566B4E", 3), "sack": ("SacosArena_GrisTierra", "BDB6A6", 5), "coal": ("Basalto_Negro", "77736F", 9), "ore": ("Tierra_Rojiza", "9C7566", 13), "limestone": ("Caliza_Gris", "BDB8AC", 11), "clinker": ("Grava_Oscura", "807C78", 8), "cement": ("Ceniza_Clara", "ADABA6", 16), "slag": ("LavaEnfriada_Gris", "8F8883", 11), "salt": ("Ceniza_Clara", "C9C6BC", 14), "sulphur": ("Arena_Dorada", "BFB04E", 12),
    "tarp_blue": ("LonaMilitar@1_BlancoTotal", "4C6C80", 7), "tarp_green": ("LonaMilitar@1_VerdeOliva", None, 7), "paper_white": ("CartonCorrugado_BlancoTotal", "DAD3C0", 5), "acid": ("VidrioVentana_Verdoso", "9DB04E", 9), "river": ("VidrioVentana_Azulado", "6B7C74", 26), "soot_wall": ("ConcretoEncofrado@2_Oscuro", "4B4641", 14),
    "glass_wire": ("VidrioArmado_Claro", "A9B3AE", 7), "glass_dirty": ("VidrioEsmerilado_Humo", "9A9F96", 8), "peel": ("ConcretoRoto_Arena", "A79B8A", 7),
})
mats.CLEAR.update({"sheet_clear": 0.3, "glass_wire": 0.45, "glass_dirty": 0.25, "oil": 0.35, "puddle": 0.45, "rust_stain": 0.55, "acid": 0.25, "river": 0.12, "mesh": 0.55})
mats.GLOW.update({"glow_fire": ("FF6A12", 3), "glow_lamp": ("FFC58A", 5), "glow_ember": ("FF4A10", 2.2), "glow_crt": ("7BFFB0", 1.4)})
# From afar the rusty bars of ConcretoReforzado@3 (and, smaller, @2) look like red crosses, and those of ConcretoArmado@1 and @2 like letters: Roblox could take them for
# what they are not. These took their place on 2026-12-31. With BARS=1 everything is made with the textures of before, that are in the table above.
NO_BARS = {"concrete_bad": "ConcretoEncofrado@3_Gris", "wall_bad": "ConcretoEncofrado@3_Gris", "wall_old": "ConcretoReforzado@1_Gris", "facade_burnt": "ConcretoEncofrado@3_Oscuro",
           "brick_white": "LadrilloPintado@0_Blanco", "brick_green": "LadrilloPintado@0_Verde"}  # The red brick under their paint looked like splashes of blood.
if not os.environ.get("BARS"):
    for _m, _texture in NO_BARS.items():
        mats.TABLE[_m] = (_texture, *mats.TABLE[_m][1:])
    _left = [m for m, v in mats.TABLE.items() if re.match(r"ConcretoArmado@[12]|ConcretoReforzado@[23]|LadrilloPintado@[123]", v[0])]
    assert not _left, _left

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
    """The props of the others that this place uses. The net gave out: their screens are off."""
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
    lib.load(store, "Locker", "Chair", "WallMedkit", "FilingCabinet", "VendingMachine", "Sofa", "Bench", "ToolCart", "MilitaryCrate", "WoodenCrate", "AmmoBox", "WeaponCabinet", "Van_0", "Truck_0", "Truck_1", "Truck_2")
    for name in list(lib._objects):
        if name not in store.props:
            lib.load(store, name)
    for p in store.props.values():
        for old in OFF:
            if old in p["solids"]:
                p["solids"]["crt"] = p["solids"]["crt"] + p["solids"].pop(old)
    for name in ("PanelLamp", "TubeLamp"):  # Without light, and a warm one
        old = store.props[name]
        store.props[name + "Off"] = {**old, "solids": {("lamp_dead" if m.startswith("glow") else m): g for m, g in old["solids"].items()}, "lights": []}
        old["lights"] = [(p, (1, 0.88, 0.7), power * (1.0 if name == "TubeLamp" else 0.8), reach, kind) for p, c, power, reach, kind in old["lights"]]
