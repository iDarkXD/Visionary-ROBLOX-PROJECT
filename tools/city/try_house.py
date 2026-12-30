"""A small building to try the tools."""
import base, bite, house, rooms

def build(k):
    h = house.House(k, "Prueba", 0, 0, 0, 60, 44, (14, 13, 13), "brick_red", seed=3)
    h.lit = 0.7
    for n in range(3):
        h.stair(0, 23, 15, 44, 0, 3) if n == 0 else None
        if n == 0:
            h.door(0, "x", 0, 30, 10, 9.6, both=True, leaf="DoorGrey")
            h.room(0, "lobby", 0, 0, 60, 14, floor="checker")
            h.door(0, "x", 14, 40); h.door(0, "y", 15, 18.5) if False else None
            h.room(0, "laundry", 15, 14, 60, 44, floor="tile_floor")
            h.room(0, "corridor", 0, 14, 15, 23)
            h.door(0, "x", 23, 7, 5.6); h.open(0, "x", 14, 7, 7, 10)
        else:
            h.room(n, "corridor", 0, 14, 60, 23, floor="carpet_wine", wall="paper_rose")
            h.door(n, "x", 23, 7)
            h.room(n, "living", 0, 0, 22, 14, floor="boards"); h.door(n, "x", 14, 5)
            h.room(n, "kitchen", 22, 0, 40, 14, floor="vinyl"); h.door(n, "y", 22, 7)
            h.room(n, "bath", 40, 0, 60, 14, floor="tile_floor", wall="tile_old"); h.door(n, "x", 14, 50)
            h.room(n, "bedroom", 15, 23, 38, 44, floor="boards"); h.door(n, "x", 23, 26)
            h.room(n, "studio", 38, 23, 60, 44, floor="boards"); h.door(n, "x", 23, 50)
    h.door(3, "x", 23, 7)
    for s in "SENW":
        h.row(range(1, 3), s, 7, 10)
    h.row([0], "S", 7, 11, kind="shop", w=8, h=8, sill=1.5)
    h.build(rooms.furnish)
    bite.bite(h.k, ["Prueba"], bite.corner(5, 60, 44, 20, 22, 26), 1)
    bite.rubble(h.k.of("Prueba P1"), 3, 66, 50, 40, 36, 9)
