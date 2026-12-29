"""Behind the stands: the galleries of the three floors, the stairs, the ways to the seats, and the rooms of the two teams with their gates."""

import math

import numpy as np

import kit
import plan as P
import ring
import rocks

Arc = ring.Ring  # Its shapes serve a straight kit too.
R = P.HALL
MID = 202  # The middle of a gallery.
DOOR, DOOR_SPRING = 3.7, 9.2
TEAMS = ((0, "Este", "teal"), (180, "Oeste", "red"))


def width(r):
    return r * math.radians(P.STEP)


def vault_line():
    a = (P.FRONT - R) / 2
    return [(MID - a * math.cos(math.pi * i / 10), 18.7 + 5.7 * math.sin(math.pi * i / 10)) for i in range(11)]


def props(store):
    w = width(R) / 2
    for name, open_ in (("Muro interior puerta", True), ("Muro interior", False)):
        p = ring.prop(store, name, R)
        p.arch("brick", 193, R, -w, w, 0, 25.8, 0, DOOR, DOOR_SPRING, 8, "trav_old", block=open_)
        p.archivolt("trav_old", R, 1, 0, DOOR, DOOR_SPRING, 0.8, 0.25)
        if not open_:
            arc = [(DOOR * math.cos(math.pi * i / 8), DOOR_SPRING + DOOR * math.sin(math.pi * i / 8)) for i in range(9)]
            pts = [(-DOOR, 0), (DOOR, 0), *arc]
            p.mesh("brick_old", [(R - 1.1, *q) for q in pts], [tuple(range(len(pts)))])
            p.mesh("brick_old", [(193.2, *q) for q in pts], [tuple(range(len(pts)))[::-1]])
            p.collide(193, -w, 0, R, w, 25.8)
        for e in (-1, 1):
            a, b = sorted((e * (DOOR - 0.1), e * (DOOR + 1.0)))
            p.box("trav_old", R - 0.5, a, DOOR_SPRING - 0.6, R + 0.35, b, DOOR_SPRING, 0.08, solid=False)
        p.box("trav_old", R - 0.3, -w - 1.0, 0, R + 0.6, -w + 1.0, 18.2, 0.1, solid=False)  # The pilaster under each rib.
        p.box("trav_old", R - 0.3, -w - 1.25, 18.2, R + 0.85, -w + 1.25, 18.9, 0.1, solid=False)
        p.sweep("trav_old", [(R - 0.3, 18.3), (R + 0.3, 18.3), (R + 0.5, 18.9), (R - 0.3, 18.9)], -w, w)
    w = width(MID) / 2
    line = vault_line()
    p = ring.prop(store, "Bóveda", MID)
    p.sweep("brick", [*line, (P.FRONT, 25.8), (R, 25.8)], -w, w)
    rib = [*line, *[(MID + (x - MID) * 0.9, z - 0.55 - 0.25 * (1 - abs(x - MID) / 7)) for x, z in line[::-1]]]
    p.sweep("trav_old", rib[::-1], -w - 0.9, -w + 0.9)
    p.box("trav_old", P.FRONT - 0.6, -w - 1.0, 0, P.FRONT + 0.2, -w + 1.0, 18.2, 0.1, solid=False)
    p.box("trav_old", P.FRONT - 0.85, -w - 1.25, 18.2, P.FRONT + 0.2, -w + 1.25, 18.9, 0.1, solid=False)
    p.collide(R, -w, 24.4, P.FRONT, w, 25.8)
    p = ring.prop(store, "Losa plana", MID)  # Over the stairs there is no room for a vault.
    p.box("trav_old", R, -w, 24.6, P.FRONT, w, 25.8)
    for y in (-w * 0.66, 0, w * 0.66):
        p.box("wood_beam", R, y - 0.4, 23.8, P.FRONT, y + 0.4, 24.6, solid=False)
    p.box("trav_old", P.FRONT - 0.6, -w - 1.0, 0, P.FRONT + 0.2, -w + 1.0, 23.8, 0.1, solid=False)
    p = ring.prop(store, "Losa con hueco", MID)
    p.box("trav_old", 203.0, -w, 24.6, P.FRONT, w, 25.8)
    p.box("trav_old", R, w - 1.9, 24.6, 203.0, w, 25.8)
    p.box("trav_old", P.FRONT - 0.6, -w - 1.0, 0, P.FRONT + 0.2, -w + 1.0, 24.6, 0.1, solid=False)
    p.box("wood_beam", 202.6, -w, 23.8, 203.4, w, 24.6, solid=False)
    p = ring.prop(store, "Piso de galería", MID)
    p.box("paving", R - 2, -w, 0, P.FRONT + 5, w, 0.2, solid=False)
    p = kit.prop(store, "Farol")  # On a wall that is at -x: an iron arm with its lamp.
    p.box("iron_plain", -0.1, -0.3, -0.5, 0.15, 0.3, 0.9, 0.05, solid=False)
    p.beam("iron_plain", (0.1, 0, 0.6), (1.5, 0, 0.9), 0.16)
    p.beam("iron_plain", (0.1, 0, -0.3), (1.1, 0, 0.8), 0.12)
    p.rod("iron_plain", (1.4, 0, 0.88), (1.4, 0, 0.45), 0.07, sides=5)
    p.rod("iron_plain", (1.4, 0, 0.45), (1.4, 0, 0.2), 0.12, 0.5, sides=8)
    p.ball("glow_lamp", 1.4, 0, -0.05, 0.33, 8, 5)
    p.light(1.6, 0, -0.4, (1, 0.74, 0.42), 0.8, 26)
    dead_lamp(store)


def dead_lamp(store):
    """The same lamp, without its light."""
    p = store.props["Farol"]
    q = kit.prop(store, "Farol apagado")
    for mat, group in p["solids"].items():
        q.prop["solids"]["iron_plain" if mat.startswith("glow") else mat].extend(group)


SMOKED = {"brick": "brick_burnt", "brick_old": "brick_burnt", "trav_old": "trav_burnt"}


def smoked(store, name):
    """The same piece of wall, after a fire."""
    p = store.props[name]
    q = kit.prop(store, name + " quemado").prop
    for mat, group in p["solids"].items():
        q["solids"][SMOKED.get(mat, mat)].extend(group)
    q["colliders"].extend(p["colliders"])


def galleries(k):
    for name in ("Muro interior", "Muro interior puerta"):
        smoked(k.store, name)
    for b in range(P.BAYS):
        th, n = P.angle(b), b // 10 + 1
        fire = lambda floor: " quemado" if P.burnt(b) and b % 5 or left <= floor and abs(b - 27) <= 2 + floor else ""
        q = k.of(f"Galerías {n:02d}")
        left = P.left(b)
        r = ring.ring(q, R, th)
        w = width(R) / 2
        r.box("paving", 193, -w, -3.4, P.PLINTH, w, 0)
        r.box("trav_worn", P.PLINTH - 0.2, -w, -3.4, P.PLINTH + 1.6, w, -0.3, solid=True)
        team = b in (0, 40)
        stairs = [t for t in P.STAIRS if t != P.FALLEN_STAIRS]
        entry = any(abs(th - (t - P.STEP / 2)) < 0.1 for t in P.STAIRS)
        arrive = any(abs(th - (t + P.STEP / 2)) < 0.1 for t in stairs)
        ring.place(q, "Muro interior" + (" puerta" if entry or team else "") + fire(0), R, th)
        ring.place(q, "Muro interior" + (" puerta" if arrive or b in P.CORRIDORS else "") + fire(1), R, th, P.STOREY)
        for floor in (0, 1):
            if left <= floor:
                continue
            z = floor * P.STOREY
            first = next((c for c in P.CLIMBS if c <= b < c + 3), None) if floor else None
            kind = "Bóveda" if first is None or b == first else ("Losa plana" if b == first + 1 else "Losa con hueco")
            ring.place(q, kind, MID, th, z)
            r = ring.ring(q, MID, th)
            w = width(MID) / 2
            if kind == "Losa con hueco":
                r.box("paving", 203.0, -w, z + 25.8, P.OUT, w, z + 26)
                r.box("paving", R - 2, w - 1.9, z + 25.8, 203.0, w, z + 26)
            else:
                r.box("paving", R - 0.05, -w, z + 25.8, P.OUT, w, z + 26)
            if b % 2 == 0 and not (kind != "Bóveda"):
                ring.place(q, "Farol" if b % 4 == 0 or b % 20 == 2 else "Farol apagado", R + 0.02, th, z + 15.2)
        if left == 0:  # The front is not there: a fence where one would fall from the second floor.
            r = ring.ring(q, R, th)
            if b in P.CORRIDORS:
                rail(r, R + 0.2, -DOOR, DOOR, P.STOREY)
        r = ring.ring(q, P.FRONT, th)
        w = width(P.FRONT) / 2
        if left == 1:  # A floor without its front: it is walked as a terrace.
            rail(r, P.FRONT - 0.5, -w, w, P.STOREY)
        for floor, need in ((1, 1), (2, 2)):  # The ends of each floor.
            if left >= need:
                for e, other in ((-1, b - 1), (1, b + 1)):
                    if P.left(other) < need:
                        y = e * (w - 0.4)
                        side(r, y, floor * P.STOREY)
                if floor == 2 and left == 2:
                    rail(r, P.FRONT - 0.5, -w, w, 2 * P.STOREY)


def rail(q, x, y0, y1, z):
    """A fence of pipes along the edge of a floor."""
    n = max(1, round((y1 - y0) / 5))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        q.rod("rusty", (x, y, z), (x, y, z + 4.1), 0.16, sides=6)
    for h in (1.5, 2.8, 4.0):
        q.rod("rusty", (x, y0, z + h), (x, y1, z + h), 0.11, sides=5)
    q.collide(x - 0.2, y0, z, x + 0.2, y1, z + 5)


def side(q, y, z):
    """The same across the gallery."""
    for x in (R + 0.6, 199.2, 203.8, 208.4):
        q.rod("rusty", (x, y, z), (x, y, z + 4.1), 0.16, sides=6)
    for h in (1.5, 2.8, 4.0):
        q.rod("rusty", (R + 0.2, y, z + h), (208.8, y, z + h), 0.11, sides=5)
    q.collide(R, y - 0.2, z, P.FRONT, y + 0.2, z + 5)


def soffit(x):
    """Under the steps of the upper stands."""
    return 33.9 + (x - 164) / 2


def stairs(k):
    """From the ground to the second floor: in to a landing, and out."""
    for t in P.STAIRS:
        q = k.of(f"Escalera {P.STAIRS.index(t) + 1}").to(0, 0, 0, t)
        if t == P.FALLEN_STAIRS:  # Its arch is shut by what fell inside.
            rng = np.random.default_rng(4)
            rocks.heap(q, rng, (193.5, -7.65, 0), 9, 9, 9, many=26, big=3.2)
            q.box("brick_old", 188, -13, 0, 188.5, 0, 14)
            continue
        q.box("paving", 163, -14.1, -3.4, 193.5, 14.1, 0)
        for e in (-1, 1):
            y0, y1 = sorted((e * 12.65, e * 14.1))
            q.prism("brick", [(163.2, 0), (194.6, 0), (194.6, soffit(194.6)), (163.2, soffit(163.2))], "y", y0, y1)
            q.collide(163.2, y0, 0, 194.6, y1, 40)
        q.box("brick", 162.6, -14.1, 0, 164.2, 14.1, soffit(163.4) + 0.2)
        # The ceiling, that goes up with the seats.
        a, b = 163.2, 194.6
        q.mesh("wood_plank", [(a, -13, soffit(a)), (b, -13, soffit(b)), (b, 13, soffit(b)), (a, 13, soffit(a))], [(3, 2, 1, 0)])
        for y in (-10, -5, 0, 5, 10):
            q.beam("wood_beam", (a, y, soffit(a) - 0.4), (b, y, soffit(b) - 0.4), 0.6, 0.8)
        q.box("brick_old", 173.5, -2.65, 0, 193.5, 2.65, 30.2)
        q.box("trav_old", 173.3, -2.85, 30.2, 193.5, 2.85, 30.8, 0.1, solid=False)
        run = 1.5
        for i in range(13):
            x1 = 193.5 - i * run
            q.box("trav_worn", x1 - run, -12.65, 0, x1, -2.65, i + 1, 0.05 if i else 0)
            q.box("trav_worn", 174 + i * run, 2.65, 0, 174 + (i + 1) * run, 12.65, 13 + i + 1, 0.05)
        q.box("trav_worn", 164.2, -12.65, 0, 174, 12.65, 13)
        for y, yaw in ((-6, 0), (6, 0)):
            q.put("Farol", 164.25, y, 22, 0)
    for c in P.CLIMBS:  # And from the second to the third, along the wall of the gallery.
        q = ring.ring(k, 199, P.angle(c - 0.5), f"Galerías {c // 10 + 1:02d}")
        z, run = P.STOREY, 1.5
        for i in range(26):
            y = 6 + i * run
            q.box("trav_worn", R, y, z, 202.0, y + run, z + i + 1, 0.05 if i else 0)
            q.box("trav_old", 202.0, y, z, 202.6, y + run, z + i + 1 + (2.6 if i > 1 else 1.6))
        top = 2 * P.STOREY
        rail(ring.ring(k, MID, P.angle(c - 0.5), q.zone), 203.3, 2 * width(MID) + 0.3, 3 * width(MID) - 2.0, top)
        s = ring.ring(k, MID, P.angle(c + 1.5), q.zone)
        for x in (R + 0.4, 199, 203.3):
            s.rod("rusty", (x, 0.3, top), (x, 0.3, top + 4.1), 0.16, sides=6)
        for h in (1.5, 2.8, 4.0):
            s.rod("rusty", (R + 0.2, 0.3, top + h), (203.4, 0.3, top + h), 0.11, sides=5)
        s.collide(R, 0.1, top, 203.5, 0.5, top + 5)


def corridors(k):
    for b in P.CORRIDORS:
        q = k.of(f"Paso a las gradas {b:02d}").to(0, 0, 0, P.angle(b))
        z = P.WALK_Z
        q.box("paving", 159.8, -5, z - 1.2, 194, 5, z)
        for e in (-1, 1):
            y0, y1 = sorted((e * 3.7, e * 5))
            q.box("brick", 162.3, y0, z, 193.6, y1, 33.7)
        n = 8
        for i in range(n):  # A low vault.
            a, c = math.pi * i / n, math.pi * (i + 1) / n
            f = lambda t: (3.75 * math.cos(t), z + 5.6 + 1.9 * math.sin(t))
            q.mesh("brick_old", [(162.3, *f(a)), (193.6, *f(a)), (193.6, *f(c)), (162.3, *f(c))], [(3, 2, 1, 0)])
        q.collide(162.3, -5, 33.6, 193.6, 5, 34)
        for x in (170, 184):
            q.put("Farol", x, 3.66, z + 5.6, -90, 0.7)


def lockers(p, color):
    """What each fighter has: a bench, a locker without door, and a rack for the weapons. 9 wide, its back at y = 0, it looks to -y."""
    p.box("wood_beam", -4.4, -1.6, 0, -4.0, 0, 8, 0.05)
    p.box("wood_beam", 4.0, -1.6, 0, 4.4, 0, 8, 0.05)
    p.box("wood_plank", -4.0, -0.25, 0, 4.0, 0, 8)
    p.box("wood_beam", -4.4, -1.7, 7.7, 4.4, 0, 8.1, 0.05)
    p.box("wood_beam", 0.4, -1.5, 0, 0.7, -0.25, 7.7)
    for z in (2.0, 5.9):
        p.box("wood_plank", 0.7, -1.5, z, 4.0, -0.25, z + 0.2)
    for z in (3.6, 6.4):  # Where the weapons rest.
        p.box("wood_beam", -3.9, -0.8, z, 0.3, -0.25, z + 0.35, solid=False)
        for i in range(4):
            p.box("iron_plain", -3.5 + i, -1.2, z + 0.05, -3.35 + i, -0.8, z + 0.5, solid=False)
    for z in (6.1, 2.2):
        p.box("cloth_" + color, 1.1, -1.35, z, 2.4, -0.4, z + 0.45, 0.12, solid=False)
    p.box("team_" + color, 2.7, -1.3, 2.2, 3.7, -0.4, 3.2, 0.06, solid=False)
    p.rod("iron_plain", (0.75, -0.7, 5.6), (3.95, -0.7, 5.6), 0.07, sides=5)
    p.box("cloth_" + color, 1.5, -0.95, 3.6, 2.9, -0.5, 5.55, 0.1, solid=False)
    for x in (-3.2, 3.2):
        p.box("wood_beam", x - 0.2, -4.3, 0, x + 0.2, -2.9, 1.7, solid=False)
    p.box("wood_plank", -4.2, -4.5, 1.7, 4.2, -2.7, 2.1, 0.05)


def grille(store, color):
    p = kit.prop(store, "Rastrillo " + color)  # It goes up 7.5 to open. Its foot is at z = 0 and it looks along x.
    w = 6.55
    for i in range(10):
        y = -w + 0.3 + i * (2 * w - 0.6) / 9
        p.box("iron_gate", -0.22, y - 0.22, 0.5, 0.22, y + 0.22, 14.2, solid=False)
        p.mesh("iron_gate", [(-0.22, y - 0.22, 0.5), (0.22, y - 0.22, 0.5), (0.22, y + 0.22, 0.5), (-0.22, y + 0.22, 0.5), (0, y, 0)], [(4, 1, 0), (4, 2, 1), (4, 3, 2), (4, 0, 3)])
    for z in (1.0, 5.2, 8.4, 11.4, 13.9):
        p.box("iron_gate", -0.32, -w, z, 0.32, w, z + 0.5, 0.05, solid=False)
    p.box("team_" + color, -0.28, -w + 0.1, 1.5, 0.28, w - 0.1, 5.2, solid=False)
    for x in (-0.3, 0.3):
        for i in range(10):
            y = -w + 0.3 + i * (2 * w - 0.6) / 9
            for z in (2.0, 4.7):
                p.ball("iron_plain", x, y, z, 0.13, 6, 4)
    p.collide(-0.3, -w, 0, 0.3, w, 14.4)


def banner(k, color, x, y, z, wide, long, face=-1):
    """A cloth that hangs from a bar, before a wall at x that looks to face."""
    q = k.ghost()
    x += face * 0.55
    q.rod("bronze_dark", (x, y - wide / 2 - 0.5, z), (x, y + wide / 2 + 0.5, z), 0.16, sides=7)
    for e in (-1, 1):
        q.ball("bronze_dark", x, y + e * (wide / 2 + 0.6), z, 0.3, 8, 5)
        q.beam("bronze_dark", (x, y + e * wide / 2, z), (x - face * 0.6, y + e * wide / 2, z), 0.16)
    n, m = 6, 5
    for side_ in (1, -1):
        pts = []
        for j in range(m + 1):
            for i in range(n + 1):
                u, v = i / n, j / m
                drop = long * v + (0.9 * (1 - abs(2 * u - 1)) if j == m else 0)
                pts.append((x + face * 0.14 * math.sin(u * 9 + v * 2) * v + side_ * 0.02, y + (u - 0.5) * wide, z - drop))
        faces = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
        q.mesh("cloth_" + color, pts, [f[::-1] for f in faces] if side_ > 0 else faces)
    # Its emblem: two bars and a lozenge, the same for both teams.
    f = x + face * 0.1
    s = wide * 0.24
    c = z - long * 0.42
    q.mesh("cloth_gold", [(f, y - s, c), (f, y, c - s * 1.3), (f, y + s, c), (f, y, c + s * 1.3)], [(0, 1, 2, 3) if face > 0 else (3, 2, 1, 0)])
    for h in (0.8, 0.84):
        a = z - long * (h - 0.62) - 0.1 if h == 0.8 else z - long * 0.74
        q.mesh("cloth_gold", [(f, y - wide * 0.42, a), (f, y + wide * 0.42, a), (f, y + wide * 0.42, a + 0.3), (f, y - wide * 0.42, a + 0.3)], [(0, 1, 2, 3) if face > 0 else (3, 2, 1, 0)])


def team(k, degrees, name, color, number):
    """From the gallery to the sand: a door, a passage, the room where they get ready, and the gate."""
    q = k.of(f"Puerta {name}").to(0, 0, 0, degrees)
    # The gate, that comes out of the wall of the sand.
    H, top = 16.2, 20
    for x0, x1, front in ((105.6, 109, True), (110.3, 134, False)):
        Arc.arch(q, "ashlar_old", x0, x1, -H, H, -4 if front else -1, top, 0, 6, 8, 10, "trav_old", top=False)
    q.box("paving", 105.7, -6, -4, 134, 6, 0)
    q.box("ashlar_old", 109, 6.7, -1, 110.3, H, top)
    q.box("ashlar_old", 109, -H, -1, 110.3, -6.7, top)
    f = 105.6
    Arc.archivolt(q, "trav", f, -1, 0, 6, 8, 1.3, 0.45, 10)
    q.prism("trav", [(f - 0.9, 13.8), (f + 0.2, 13.8), (f + 0.2, 16.4), (f - 1.1, 16.4)], "y", -0.9, 0.9)
    for e in (-1, 1):
        a, b = sorted((e * 5.9, e * 7.4))
        q.box("trav", f - 0.6, a, 7.2, f + 0.2, b, 8, 0.1, solid=False)
        q.box("trav_old", f - 0.4, a, 0.0, f + 0.2, b, 7.2, solid=False)
        for y in (9.4, 14.2):  # Columns at both sides.
            c = e * y
            q.box("trav_old", f - 2.6, c - 1.3, -4, f + 0.2, c + 1.3, 1.0)
            q.lathe("trav", f - 1.3, c, [(1.2, 1.0), (1.25, 1.3), (0.95, 1.6), (0.92, 2.0), (0.8, 13.8), (0.95, 14.0), (0.85, 14.3), (1.25, 15.2)], 12)
            q.box("trav", f - 2.6, c - 1.35, 15.2, f + 0.2, c + 1.35, 15.8, 0.08, solid=False)
            q.collide(f - 2.2, c - 0.9, 1, f, c + 0.9, 15.2)
        banner(q, color, f, e * 11.8, 13.6, 2.6, 8.6)
    Arc.sweep(q, "trav", [(f - 2.7, 15.8), (f + 0.3, 15.8), (f + 0.3, 20), (f - 3.3, 20), (f - 3.3, 19.2), (f - 2.5, 18.4), (f - 2.5, 16.9), (f - 2.7, 16.9)], -H, H)
    q.collide(f - 2.7, -H, 15.8, f, H, 20)
    # Over it, a terrace at the height of the fourth row, behind a parapet that hides the raised gate.
    q.box("paving", 111.6, -H, top - 0.4, 134.2, H, top)
    q.box("trav_old", 105.4, -H, top, 109, H, top + 2.6)
    q.box("trav_old", 110.3, -H, top, 111.6, H, top + 2.6)
    q.box("trav_old", 109, 6.8, top, 110.3, H, top + 2.6)
    q.box("trav_old", 109, -H, top, 110.3, -6.8, top + 2.6)
    q.box("wood_plank", 105.2, -H, top + 2.6, 111.8, H, top + 2.9, 0.08)
    g0, g1 = top + 2.9, top + 9
    for i in range(6):
        y = -H + 0.25 + i * (2 * H - 0.5) / 5
        q.box("steel_frame", 110.6, y - 0.22, g0, 111.1, y + 0.22, g1 + 0.2, solid=False)
    q.box("steel_frame", 110.6, -H, g1 - 0.15, 111.1, H, g1 + 0.15, solid=False)
    q.box("steel_frame", 110.6, -H, g0, 111.1, H, g0 + 0.3, solid=False)
    q.box("glass_clear", 110.78, -H + 0.2, g0 + 0.3, 110.92, H - 0.2, g1 - 0.15, solid=False)
    q.collide(110.6, -H - 1, g0, 111.1, H + 1, P.SHIELD)
    for e in (-1, 1):  # And its sides, down to the seats next to it.
        a, b = sorted((e * H, e * (H - 1)))
        q.box("trav_old", 111.6, a, top, 125.6, b, top + 2.6)
        q.box("trav", 111.6, a - 0.1, top + 2.6, 125.8, b + 0.1, top + 2.9, 0.08, solid=False)
    q.put("Rastrillo " + color, 109.65, 0, 0, 0, 1, f"DuelGate{number}")
    q.mark("DuelGate", 109.65, 0, 0, 180, team=number, rise=7.5)
    for s, (x, y) in enumerate(((128, -3), (128, 3), (120, -3), (120, 3))):
        q.mark("DuelSpawn", x, y, 0, 180, team=number, slot=s + 1)
    for x in (116, 128):
        for e in (-1, 1):
            q.put("Farol", x, e * 6.02, 7.2, 90 * -e, 0.8)
    # The room
    x0, x1, y1, z1 = 134, 168, 17, 15.4
    q.box("paving", x0, -y1 - 1.5, -3.4, 193.2, y1 + 1.5, 0)
    q.box("wood_plank", x0, -y1 - 1.5, z1, x1 + 1.5, y1 + 1.5, z1 + 0.5)
    for i in range(7):
        x = x0 + 2.4 + i * 4.9
        q.box("wood_beam", x - 0.45, -y1, z1 - 1.0, x + 0.45, y1, z1, 0.06, solid=False)
    for e in (-1, 1):
        a, b = sorted((e * y1, e * (y1 + 1.5)))
        q.box("brick", x0 - 1.4, e * (H - 0.1), 0, x0, e * (y1 + 1.5), z1 + 0.5)
        q.box("brick", x0, a, 0, x1 + 1.5, b, z1)
        q.box("trav_old", x0, min(e * y1, e * (y1 - 0.25)), 0, x1, max(e * y1, e * (y1 - 0.25)), 1.4, solid=False)
    for y in (-7.5, 7.5):
        for x in (145, 157):
            q.box("trav_old", x - 1.1, y - 1.1, 0, x + 1.1, y + 1.1, 1.0, 0.08)
            q.lathe("trav_old", x, y, [(1.0, 1.0), (1.05, 1.3), (0.85, 1.6), (0.75, z1 - 2.6), (1.0, z1 - 2.0)], 11)
            q.box("trav_old", x - 1.1, y - 1.1, z1 - 2.0, x + 1.1, y + 1.1, z1 - 1.0, 0.08)
            q.collide(x - 0.8, y - 0.8, 1, x + 0.8, y + 0.8, z1 - 2)
    Arc.arch(q, "brick", x1, x1 + 1.5, -y1, y1, 0, z1, 0, 4, 7, 8, "trav_old", top=False)
    Arc.archivolt(q, "trav_old", x1, -1, 0, 4, 7, 0.9, 0.25)
    s = 0
    for x in (140.5, 161.5):
        for e in (-1, 1):
            s += 1
            q.put("Puesto " + color, x, e * (y1 - 0.02), 0, 0 if e > 0 else 180)
            q.mark("DuelLocker", x, e * (y1 - 2.2), 0, 0, team=number, slot=s)
    for e in (-1, 1):
        q.put("Farol", 151, e * (y1 - 0.02), 9.6, -90 * e)
        b = q.to(151, e * (y1 - 0.02), 0, 90 * e)
        banner(b, color, 0, 0, 8.6, 3.4, 6.4, -1)
    table(q.to(151, 0), color)
    # The passage to the gallery
    for e in (-1, 1):
        a, b = sorted((e * 5, e * 6.4))
        q.box("brick", x1 + 1.5, a, 0, 193.3, b, 11.6)
    q.box("wood_plank", x1 + 1.5, -6.4, 11.4, 193.3, 6.4, 11.9)
    for x in (173, 178, 183, 188):
        q.box("wood_beam", x - 0.4, -5, 10.6, x + 0.4, 5, 11.4, 0.05, solid=False)
    q.box("brick", 192.4, 3.7, 0, 193.3, 5, 11.4)
    q.box("brick", 192.4, -5, 0, 193.3, -3.7, 11.4)
    for x, e in ((176, 1), (186, -1)):
        q.put("Farol", x, e * 4.98, 7.4, -90 * e, 0.8)
    for e in (-1, 1):  # The two leaves of the door to the gallery.
        q.put("Hoja " + color, 193.9, e * 3.66, 0, 0 if e < 0 else 180, 1, f"DuelDoor{number}")
    q.mark("DuelDoor", 194, 0, 0, 0, team=number)


def table(q, color):
    """A low table with the field drawn on it, for each team to plan."""
    q.box("wood_plank", -5, -2.6, 2.7, 5, 2.6, 3.1, 0.06)
    for x in (-4.4, 4.4):
        for y in (-2.0, 2.0):
            q.box("wood_beam", x - 0.3, y - 0.3, 0, x + 0.3, y + 0.3, 2.7, solid=False)
        q.beam("wood_beam", (x, -2, 0.8), (x, 2, 0.8), 0.3)
    q.beam("wood_beam", (-4.4, 0, 0.8), (4.4, 0, 0.8), 0.3)
    q.box("sail", -3.0, -2.2, 3.1, 3.0, 2.2, 3.14, solid=False)
    n = 28
    for i in range(n):  # The circle of the sand, with its two gates.
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p = [(r * math.cos(t), r * math.sin(t), 3.16) for t in (a, b) for r in (1.9, 2.02)]
        q.mesh("iron_plain", [p[0], p[1], p[3], p[2]], [(0, 1, 2, 3)])
    for x, y, w, d in ((0, 0, 0.45, 0.45), (1.35, 0, 0.1, 0.5), (-1.35, 0, 0.1, 0.5), (0, 0.95, 0.9, 0.14), (0, -0.95, 0.9, 0.14)):
        q.box("wood_beam", x - w / 2, y - d / 2, 3.14, x + w / 2, y + d / 2, 3.32, solid=False)
    for x, y, c in ((-1.7, 0.2, "red"), (-1.65, -0.25, "red"), (1.7, -0.2, "teal"), (1.65, 0.25, "teal")):
        q.drum("team_" + c, x, y, 3.14, 0.11, 0.24, 8, solid=False)
    q.box("bag", 3.5, -1.7, 3.1, 4.6, -0.6, 3.6, 0.15, solid=False)


def leaf(store, color):
    p = kit.prop(store, "Hoja " + color)  # From its hinge at y = 0 to y = 3.6. 3.6 x 12.4, with its top in the arch.
    h = lambda y: DOOR_SPRING + math.sqrt(max(0, (DOOR - 0.06) ** 2 - (DOOR - 0.06 - y) ** 2))
    n = 6
    for i in range(n):
        a, b = 0.04 + i * 3.58 / n, 0.04 + (i + 1) * 3.58 / n - 0.05
        z = [(a, 0.1), (b, 0.1), (b, h(b)), (a, h(a))]
        p.prism("wood_plank", z, "x", -0.22, 0.22)
    for z in (1.6, 5.2, 8.6):
        p.box("iron_plain", -0.32, 0.05, z, 0.32, 3.5, z + 0.7, 0.05, solid=False)
        for y in (0.5, 1.4, 2.3, 3.1):
            for x in (-0.33, 0.33):
                p.ball("iron_gate", x, y, z + 0.35, 0.13, 6, 4)
    p.box("team_" + color, -0.27, 0.5, 6.1, 0.27, 3.2, 8.4, solid=False)
    p.rod("iron_plain", (-0.55, 3.1, 4.2), (-0.55, 3.1, 5.0), 0.09, sides=6)
    p.rod("iron_plain", (0.55, 3.1, 4.2), (0.55, 3.1, 5.0), 0.09, sides=6)
    for x in (-0.55, 0.55):
        for z in (4.25, 4.95):
            p.rod("iron_plain", (0, 3.1, z), (x, 3.1, z), 0.07, sides=5)
    p.collide(-0.25, -0.05, 0, 0.25, 3.67, 12.6)


def desk(k):
    """Where one signs up for a duel, at both sides of the door of each team."""
    p = kit.prop(k.store, "Mesa de inscripción")  # Its back is at y = 0 and it looks to -y. 10 wide.
    p.box("wood_plank", -5, -4.2, 3.2, 5, -2.2, 3.5, 0.06)
    p.box("wood_grey", -4.8, -4.0, 0, 4.8, -3.7, 3.2)
    for x in (-4.8, 4.5):
        p.box("wood_beam", x, -4.05, 0, x + 0.3, -2.3, 3.2, solid=False)
    p.box("cloth_gold", -1.6, -4.26, 2.2, 1.6, -4.02, 3.53, solid=False)
    p.box("chalk", -4.4, -0.3, 5.2, 4.4, -0.1, 10.4, solid=False)
    for a, b, c, d in ((-4.7, 4.7, 4.9, 5.2), (-4.7, 4.7, 10.4, 10.7), (-4.7, -4.4, 5.2, 10.4), (4.4, 4.7, 5.2, 10.4)):
        p.box("wood_beam", a, -0.4, c, b, 0, d, solid=False)
    for i, words in enumerate(("1v1", "2v2", "3v3", "4v4")):
        p.text("chalk_line", words, -2.1 + 4.2 * (i % 2), -0.3, 8.2 - 2.3 * (i // 2), 1.7)
    p.box("sail", -2.6, -3.9, 3.5, -0.8, -2.7, 3.55, solid=False)
    p.box("leather_brown", 0.8, -3.8, 3.5, 2.8, -2.6, 3.8, 0.05, solid=False)
    p.rod("bronze", (3.8, -3.2, 3.5), (3.8, -3.2, 3.95), 0.3, 0.2, 8)
    p.box("wood_plank", -1.4, -1.7, 1.6, 1.4, -0.7, 1.9, 0.05)
    for x in (-1.2, 1.2):
        p.box("wood_beam", x - 0.12, -1.6, 0, x + 0.12, -0.8, 1.6, solid=False)
    for degrees, name, _ in TEAMS:
        for e in (-1, 1):
            th = degrees + e * 1.5 * P.STEP
            q = k.of(f"Puerta {name}").to(0, 0, 0, th)
            q.put("Mesa de inscripción", R + 0.62, 0, 0, 90)
            q.mark("DuelDesk", R + 6.4, 0, 0, 180)


def box_(k, degrees, name):
    """A box for the winners and for who judges: over the wall, at half of the field."""
    q = k.of(name).to(0, 0, 0, degrees)
    H, top = 16.2, 18
    q.box("ashlar_old", 108.2, -H, -4, 134, H, top - 0.4)
    q.box("mosaic", 108.4, -H, top - 0.4, 134.2, H, top)
    f = 108.2
    Arc.sweep(q, "trav_old", [(f - 0.6, -2), (f + 0.2, -2), (f + 0.2, 2.2), (f - 0.2, 2.2), (f - 0.6, 1.6)], -H, H)
    Arc.sweep(q, "trav", [(f - 0.3, 15.6), (f + 0.2, 15.6), (f + 0.2, 18), (f - 1.4, 18), (f - 1.4, 17.2), (f - 0.6, 16.4)], -H, H)
    for i in range(5):
        y = -H + 3.2 + i * (2 * H - 6.4) / 4
        if i < 4:
            m = (2 * H - 6.4) / 4
            q.box("panel_red" if i % 2 else "marble_dark", f - 0.12, y + 1.2, 3.6, f + 0.2, y + m - 1.2, 14, solid=False)
            for a, b, c, d in ((y + 0.8, y + m - 0.8, 3.2, 3.6), (y + 0.8, y + m - 0.8, 14, 14.4), (y + 0.8, y + 1.2, 3.6, 14), (y + m - 1.2, y + m - 0.8, 3.6, 14)):
                q.box("trav", f - 0.3, a, c, f + 0.2, b, d, solid=False)
        q.box("trav", f - 0.6, y - 0.7, 1.6, f + 0.2, y + 0.7, 15.6, 0.1, solid=False)
    # Its front, with balusters
    q.box("trav", 108.7, -H, top, 110.1, H, top + 0.5)
    q.box("trav", 108.6, -H, top + 2.6, 110.2, H, top + 3.0, 0.1)
    for i in range(30):
        y = -H + 0.6 + i * (2 * H - 1.2) / 29
        q.lathe("trav", 109.4, y, [(0.2, top + 0.5), (0.32, top + 1.1), (0.16, top + 2.0), (0.28, top + 2.6)], 6)
    q.collide(108.7, -H, top, 110.1, H, top + 3)
    for e in (-1, 1):
        a, b = sorted((e * H, e * (H - 0.9)))
        q.box("trav_old", 110.1, a, top, 125.6, b, top + 3)
    g0, g1 = top + 3.0, top + 9
    for i in range(6):
        y = -H + 0.25 + i * (2 * H - 0.5) / 5
        q.box("steel_frame", 109.1, y - 0.2, g0, 109.6, y + 0.2, g1 + 0.2, solid=False)
    q.box("steel_frame", 109.1, -H, g1 - 0.15, 109.6, H, g1 + 0.15, solid=False)
    q.box("glass_clear", 109.28, -H + 0.2, g0, 109.42, H - 0.2, g1 - 0.15, solid=False)
    q.collide(109.1, -H - 1, g0, 109.6, H + 1, P.SHIELD)
    # The canopy: four columns, a beam and a cloth over them
    z1 = top + 15
    for x in (113.5, 130.5):
        for y in (-11.5, 11.5):
            q.box("marble_white", x - 1.0, y - 1.0, top, x + 1.0, y + 1.0, top + 1.2, 0.08)
            q.lathe("marble_white", x, y, [(0.85, top + 1.2), (0.9, top + 1.5), (0.7, top + 1.8), (0.58, z1 - 2), (0.75, z1 - 1.8), (0.68, z1 - 1.5), (1.0, z1 - 0.5)], 12)
            q.box("marble_white", x - 1.0, y - 1.0, z1 - 0.5, x + 1.0, y + 1.0, z1, 0.06, solid=False)
            q.collide(x - 0.7, y - 0.7, top + 1.2, x + 0.7, y + 0.7, z1)
    for y in (-11.5, 11.5):
        q.box("wood_beam", 112, y - 0.5, z1, 132, y + 0.5, z1 + 1.1, 0.06)
    for i in range(6):
        x = 113.5 + i * 3.4
        q.box("wood_beam", x - 0.25, -12.6, z1 + 1.1, x + 0.25, 12.6, z1 + 1.6, solid=False)
    n = 15
    for up in (1, -1):
        pts = [(112.6 + 19 * i / n, y, z1 + 1.66 + up * 0.03 - 0.2 * math.sin(math.pi * (((112.6 + 19 * i / n) - 113.5) / 3.4 % 1))) for y in (-13, 13) for i in range(n + 1)]
        faces = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
        q.mesh("sail_red", pts, faces if up > 0 else [f_[::-1] for f_ in faces])
        drop = [(x, y, z) for x in (112.55 - up * 0.03,) for y, z in ((-13, z1 + 1.6), (13, z1 + 1.6))]
        m = 13
        low = [(112.55 - up * 0.03, -13 + 26 * i / (2 * m), z1 + (0.2 if i % 2 else -0.9)) for i in range(2 * m + 1)]
        high = [(112.55 - up * 0.03, -13 + 26 * i / (2 * m), z1 + 1.66) for i in range(2 * m + 1)]
        c = 2 * m + 1
        f2 = [(i, i + 1, c + i + 1, c + i) for i in range(2 * m)]
        q.mesh("sail_red", low + high, [g[::-1] for g in f2] if up > 0 else f2)
    # Seats of honour, one of them higher
    q.box("marble", 122, -4.5, top, 129, 4.5, top + 1, 0.1)
    q.box("marble", 120.6, -3, top, 122, 3, top + 0.5, 0.05)
    for y, s, z in ((0, 1.25, top + 1), (-8, 1, top), (8, 1, top)):
        c = q.to(125.8, y, z)
        c.box("marble_white", -1.4 * s, -1.4 * s, 0, 1.4 * s, 1.4 * s, 1.9, 0.08)
        c.box("marble_white", 0.9 * s, -1.4 * s, 1.9, 1.5 * s, 1.4 * s, 5.0 * s, 0.12)
        for e in (-1, 1):
            c.box("marble_white", -1.2 * s, e * 1.25 * s - 0.2, 1.9, 0.9 * s, e * 1.25 * s + 0.2, 3.0, 0.08)
        c.box("cloth_red" if y else "cloth_gold", -1.3 * s, -1.0 * s, 1.9, 0.9 * s, 1.0 * s, 2.15, 0.08, solid=False)
        q.mark("HonorSeat", 125.8, y, z, 180)
    for y in (-H + 4.4, H - 4.4):  # Down from the fourth row.
        q.box("trav_worn", 132, y - 2, top, 134, y + 2, top + 1, 0.05)

def build(k):
    store = k.store
    props(store)
    for _, _, color in TEAMS:
        lockers(kit.prop(store, "Puesto " + color), color)
        grille(store, color)
        leaf(store, color)
    k = k.to(0, 0, P.FLOOR)
    galleries(k)
    stairs(k)
    corridors(k)
    for i, (degrees, name, color) in enumerate(TEAMS):
        team(k, degrees, name, color, i + 1)
    desk(k)
    box_(k, 270, "Palco sur")
    box_(k, 90, "Palco norte")
