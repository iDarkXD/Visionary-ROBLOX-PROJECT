"""Toilets: rows of cabins, basins and their sign. The review of the plant found none but those of the cells."""

import base  # noqa: F401
import kit
import parts
import shapes

W, D, HIGH = 5.0, 6.6, 7.4  # Of a cabin, and where its walls end.


def props(store):
    if "WC" in store.props:
        return
    p = kit.prop(store, "WC")  # Its back is at y = 0.
    g = p.ghost()
    g.box("ceramic", -1.0, -0.9, 2.0, 1.0, -0.05, 3.7, 0.08)
    g.box("steel_white", -1.05, -0.95, 3.7, 1.05, 0, 3.9)
    g.rod("alloy", (0, -0.5, 3.9), (0, -0.5, 4.0), 0.2, sides=10)
    g.rod("ceramic", (0, -1.7, 0), (0, -1.6, 1.7), 0.55, 0.95, 16)
    g.box("ceramic", -0.6, -2.0, 0, 0.6, 0, 1.6)
    g.rod("steel_white", (0, -1.75, 1.7), (0, -1.75, 1.86), 1.02, sides=18)
    g.rod("steel_dark", (0, -1.8, 1.86), (0, -1.8, 1.88), 0.62, sides=16)
    p.collide(-1, -2.7, 0, 1, 0, 3.9)
    p = kit.prop(store, "Basin")  # One, with its mirror.
    g = p.ghost()
    g.box("ceramic", -1.2, -1.7, 2.6, 1.2, 0, 3.3, 0.1)
    g.rod("steel_dark", (0, -0.9, 3.3), (0, -0.9, 3.32), 0.65, sides=16)
    g.pipe("alloy", [(0, -0.25, 3.3), (0, -0.25, 4.1), (0, -0.9, 4.0)], 0.08, 6)
    g.rod("alloy", (0, -0.5, 1.0), (0, -0.5, 2.6), 0.12, sides=8)
    g.box("alloy", -1.2, -0.08, 4.7, 1.2, 0, 7.6)
    g.box("glass_dark", -1.1, -0.1, 4.8, 1.1, -0.08, 7.5)
    p.collide(-1.2, -1.7, 0, 1.2, 0, 3.4)


def foot(g, w, y, seed):
    """Rust that climbs a little from the lower edge, higher at some places."""
    noise = shapes.Noise(seed, (0.5, 0.22), (0.17, 0.1))
    n = 18
    low = [(-w + 2 * w * i / n, y, 0.0) for i in range(n + 1)]
    high = [(x, y, max(0.1, 0.42 + noise(x + w))) for x, _, _ in low]
    g.mesh("rust_run", low + high, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)])


def cabins(f, x, y, yaw, n, swings=(70, 0, 96, 24)):
    """n cabins along a wall that is at +y; the origin is the left end of the row, for who looks at that wall. Some are ajar."""
    props(f.store)
    k = f.to(x, y, 0.06, yaw)
    g = k.ghost()
    for i in range(n + 1):
        u = min(max(i * W, 0.1), n * W - 0.1)
        k.box("pipe_white", u - 0.1, -D, 0.6, u + 0.1, -0.02, HIGH)
        g.box("alloy", u - 0.14, -D - 0.14, 0, u + 0.14, -D + 0.14, HIGH + 0.2)
    g.box("alloy", 0, -D - 0.12, HIGH, n * W, -D + 0.12, HIGH + 0.24)
    for i in range(n):
        k.put("WC", (i + 0.5) * W, 0, 0)
        a = swings[i % len(swings)]
        k.box("pipe_white", i * W + 0.14, -D - 0.08, 0.6, i * W + 1.0, -D + 0.08, HIGH)
        d = k.to((i + 1) * W - 0.16, -D, 0.6, 180 + a)  # The leaf, that opens outwards.
        d.box("pipe_white", 0.02, -0.07, 0, 3.7, 0.07, HIGH - 0.6)
        for s in (0, 180):  # Damp and rust, only at its foot.
            e = d.to(1.86, 0, 0, s)
            foot(e.ghost(), 1.84, -0.075, 8200 + i * 2 + s)
        d.ghost().rod("alloy", (3.3, -0.16, 3.0), (3.3, 0.16, 3.0), 0.14, sides=8)
        g.rod("ceramic", ((i + 0.5) * W + 1.7, -0.9, 3.2), ((i + 0.5) * W + 2.42, -0.9, 3.2), 0.32, sides=12)


def room(f, x0, y0, x1, y1, mat="tile"):
    """Its floor, over that of the place."""
    f.ghost().box(mat, x0, y0, 0.06, x1, y1, 0.09)


def sign(f, x, y, z, yaw, words="TOILETS", w=5.4):
    parts.sign(f.to(x, y, 0, yaw), words, 0, 0, z, w, 1.1, 0, "steel_navy")
