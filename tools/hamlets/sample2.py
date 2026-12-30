import furnish, buildings as B, skin
def build(k, what="all"):
    k = k.of("Muestra")
    skin.leaves(k.store); furnish.props(k.store)
    B.store(k.to(-190, 20)); B.bar(k.to(-125, 20), snow=1); B.chapel(k.to(-45, 20), hurt=2); B.garage(k.to(10, 20)); B.pumps(k.to(30, -12))
    B.office(k.to(90, 20), kind="sheriff"); B.office(k.to(150, 20), "CLINIC", "white", 2, kind="clinic")
    B.diner(k.to(-190, -70)); B.school(k.to(-110, -90)); B.barn(k.to(-55, -100)); B.sawmill(k.to(10, -90)); B.bunkhouse(k.to(95, -80)); B.office(k.to(170, -80), "ASSAY OFFICE", "stucco_yellow", 3, kind="assay", flip=True)
    B.silo(k.to(-180, -130)); B.windmill(k.to(-150, -130)); B.tank(k.to(-120, -130)); B.well(k.to(-30, -130)); B.stall(k.to(-10, -130)); B.tractor(k.to(15, -130)); B.wagon(k.to(35, -130)); B.rails(k, (30, -130), (45, -130))
    import numpy as np
    r = np.random.default_rng(1)
    B.fence(k, [(50, -130), (75, -130)], r); B.fence(k, [(80, -130), (100, -130)], r, "picket"); B.pole(k.to(110, -130)); B.mailbox(k.to(118, -130)); B.outhouse(k.to(125, -133)); B.logpile(k.to(150, -130), r)
