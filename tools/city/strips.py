"""Low shops side by side with one front, their car park before them. Each shop is a house of its own for the game to load it alone."""

import base  # noqa: F401
import facade as F
import house
import rooms


def salon(p):
    p.wall("Sinks", "NSEW")
    p.wall("Couch", "NSEW")
    for i in range(3):
        p.wall("SwivelChair", "EW")
    p.wall("CashCounter", "NSEW")
    p.wall("WallShelf", "NSEW", n=2)
    p.mess(6, 0.4)
    p.loot("home")


def gym(p):
    for _ in range(4):
        p.loose("Bench")
    p.wall("LockerRow" if "LockerRow" in p.k.store.props else "Wardrobe", "NSEW", n=2)
    p.wall("WaterCooler", "NSEW")
    p.mess(4, 0.4)
    p.loot("clothes")


rooms.RECIPES.update(salon=salon, gym=gym)
SHOPS = {  # words, colour of the sign, floor, wall
    "store": ("QUICK MART", "sign_green", "tile_store", "paper_white"), "laundry": ("COIN LAUNDRY", "sign_blue", "tile_floor", "tile_old"), "cafe": ("SUNNY DONUTS", "sign_orange", "checker", "paper_rose"),
    "shop": ("THRIFT BARN", "sign_red", "boards", "paper_white"), "pharmacy": ("CARE DRUGS", "sign_teal", "tile_store", "paper_white"), "salon": ("SHEAR JOY", "sign_red", "checker", "paper_rose"),
    "exam": ("PET CLINIC", "sign_green", "tile_floor", "tile_mint"), "gym": ("IRON GYM", "sign_black", "smooth", "brick_paint"), "books": ("BOOK NOOK", "sign_yellow", "carpet_wine", "paper_green"),
}


def strip(k, name, x, y, yaw, kinds, w=36, d=48, skin="stucco_sand", seed=1, words=None, ruin=None, crest="tile_roof"):
    """x, y: its south west corner in its own frame; its front looks to -y. A shop is w by d; between two there is one wall for each."""
    t = k.to(x, y, 0, yaw)
    n = len(kinds)
    for i, kind in enumerate(kinds):
        title, mat, floor, wall = SHOPS[kind]
        h = house.House(t, f"{name} {i + 1}", i * (w + 2) + 1, 0, 0, w, d, (14,), skin, "paper_white", 600 + seed * 10 + i)
        h.lit = 0.35
        h.room(0, kind, 0, 0, w, 33, floor=floor, wall=wall)
        h.room(0, "storage", 0, 33, 20, d, floor="smooth", wall="brick_paint")
        h.room(0, "toilets", 20, 33, w, d, floor="tile_floor", wall="tile_old")
        h.door(0, "x", 0, 7, 6, 9.4, "Door")
        h.door(0, "x", 33, 10, leaf="DoorGrey")
        h.door(0, "x", 33, 28, leaf="DoorWhite")
        h.door(0, "x", d, 6, leaf="DoorGrey")
        for u in (16.5, 28.5):
            h.window(0, "S", u, 10.6, 8.6, 1.4, kind="shop")
        h.build(rooms.furnish)
        F.board(h, "S", w / 2, 13.6, w - 5, 2.8, title, mat, "sign_black" if mat in ("sign_yellow", "sign_orange") else "paint_white", tilt=(3 if (seed + i) % 4 == 0 else 0))
        F.roof(h, seed * 7 + i, 1, vents=1)
        if ruin and ruin[0] == i:
            import bite
            bite.bite(h.k, [h.name + " P"], bite.crater(seed, *ruin[1], 9), seed)
    long = n * (w + 2)
    q = t.of(f"{name} porche").to(0, 0, 0.7)
    q.box("smooth", 0, -9, -1, long, -1, 0)
    q.box("office_grey", -0.5, -9.4, 10.4, long + 0.5, -1.05, 11.3)
    low, high = 11.3, 13.2
    if crest:
        q.ghost().hexa(crest, [(-0.5, -9.4, low), (long + 0.5, -9.4, low), (long + 0.5, -8.4, low), (-0.5, -8.4, low)], [(-0.5, -8.6, high), (long + 0.5, -8.6, high), (long + 0.5, -8.0, high), (-0.5, -8.0, high)])
    for i in range(n + 1):
        u = min(max(1.2, i * (w + 2)), long - 1.2)
        q.box(skin, u - 0.8, -8.8, 0, u + 0.8, -7.2, 10.4)
        if i < n:
            q.put(("TrashBin", "Bench", "Newsstand", "Cart")[(i + seed) % 4], u + 20, -5, 0, 0)
    if words:  # Its sign at the road
        s = t.of(f"{name} porche").to(-6, -86, 0.6)
        for x0 in (-3, 3):
            s.box("steel_dark", x0 - 0.4, -0.4, 0, x0 + 0.4, 0.4, 18)
        s.box("sign_white", -8, -0.7, 14, 8, 0.7, 26)
        for yy, a in ((-0.72, 0), (0.72, 180)):
            s.text("sign_red", words, 0, yy, 21.6, min(2.6, 22 / len(words)), a)
            for j, kind in enumerate(kinds[:3]):
                s.ghost().text("sign_black", SHOPS[kind][0], 0, yy, 19.4 - j * 1.9, 1.2, a)
