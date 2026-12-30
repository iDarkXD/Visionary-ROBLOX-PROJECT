"""One of each house, to look at them."""
import furnish, homes, skin
def build(k, what="all"):
    k = k.of("Muestra")
    skin.leaves(k.store); furnish.props(k.store)
    homes.cottage(k.to(-120, 20), "white", 3, 0.45, hurt=3)
    homes.long_house(k.to(-60, 20), "blue", 2, hurt=2)
    homes.cabin(k.to(-10, 20), "log", 3)
    homes.two_floors(k.to(40, 20), "yellow", 4, hurt=3)
    homes.tin_house(k.to(100, 20), "stucco_blue", 1, hurt=1)
    homes.cottage(k.to(-120, -50), "green", 6, flip=True)
    homes.shack(k.to(-60, -50))
    homes.cabin(k.to(-20, -50), "log_grey", 4, flip=True)
    homes.two_floors(k.to(40, -50), "white", 5, flip=True)
    homes.tin_house(k.to(100, -50), "stucco_pink", 2, flip=True)
