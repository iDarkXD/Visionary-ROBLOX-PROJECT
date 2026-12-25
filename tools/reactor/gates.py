"""The gates where the road goes through a fence: the one that closes the way to the zone, so that everybody has to go by the
control of radiation, and the service entrance at the west. Both were rammed: there is always a way through."""

import math

import numpy as np

import base  # noqa: F401
import kit
import parts
import plan
import shapes
from land import TOP


def leaf(k, w, h=10, bent=0.0, wheels=False, mat="steel_light"):
    """A gate of tubes and mesh from the origin to x = w. bent: degrees that its two halves make, for one that was hit."""
    x = 0.0
    q = k
    for i in range(2):
        g = q.ghost()
        n = w / 2
        for z in (0.3, h * 0.5, h):
            g.beam(mat, (0, 0, z), (n, 0, z), 0.4)
        for u in (0.2, n - 0.2):
            g.beam(mat, (u, 0, 0.1), (u, 0, h + 0.2), 0.4, up=(1, 0, 0))
        g.beam(mat, (0.2, 0, 0.4), (n - 0.2, 0, h * 0.5), 0.24)
        g.box("wire_mesh", 0.2, -0.04, 0.4, n - 0.2, 0.04, h - 0.1)
        q.collide(0, -0.3, 0, n, 0.3, h)
        if wheels:
            for u in (1.2, n - 1.2):
                g.rod("steel_dark", (u, -0.25, 0.0), (u, 0.25, 0.0), 0.45, sides=12)
        q = q.to(n, 0, 0, bent)


def fence(k, a, b, name="FenceZone"):
    """Bays from a to b, made to fit."""
    a, b = np.array(a, float), np.array(b, float)
    long = float(np.hypot(*(b - a)))
    n = max(1, round(long / 20))
    f = k.to(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    for i in range(n):
        m = f.to(i * long / n, 0).m.copy()
        m[:3, 0] *= long / n / 20
        k.store.instances.append((k.zone, name, m, None))


def post(k, x, y, high=12):
    k.block("smooth", x, y, -0.4, 2.2, 2.2, high, 0.15)
    k.ghost().box("plate_yellow", x - 1.16, y - 1.16, 2.4, x + 1.16, y + 1.16, 4.4)


def lying(q, pitch):
    """A frame turned about its own x: 90 is flat on the ground."""
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    m = np.eye(4)
    m[1:3, 1:3] = [[c, -s], [s, c]]
    return q.tilt(m)


def checkpoint(k):
    """Where the road enters the zone: shut, and everybody through the control. The convoy did not wait: it took a leaf off."""
    k = k.of("Control de paso a la zona")
    x, y = plan.CHECKPOINT
    for s in (-1, 1):
        post(k, x, y + s * 14.8)
        fence(k, (x, y + s * 15.9) if s > 0 else (x, y - 30), (x, y + 30) if s > 0 else (x, y - 15.9))
    leaf(k.to(x, y - 13.6, TOP + 0.4, 90), 13.4, 10)  # That of the south, shut.
    q = k.to(x, y - 6.8, 0, 90)
    parts.sign(q, "ROAD CLOSED\nALL THROUGH CONTROL", 0, -0.24, 6.2, 11, 3.2, 0, "steel_red")
    q.ghost().box("steel_dark", -5.5, -0.24, 4.6, 5.5, -0.1, 7.8)
    e = lying(k.to(x - 15, y + 17.6, TOP + 0.05, 188), 86)  # And the other, where the truck left it.
    leaf(e, 13.4, 10, 0)
    # Before, who comes by the road is told where to go; and the way from the control is closed at its sides.
    b = k.to(56, -174.6, 0, 90)
    b.ghost().box("steel_dark", -7.5, -0.1, 6, 7.5, 0.1, 10.4)
    for u in (-6, 6):
        b.box("steel_dark", u - 0.25, -0.1, 0, u + 0.25, 0.4, 11)
    parts.sign(b, "RESTRICTED ZONE\nENTER THROUGH CONTROL  >", 0, -0.1, 8.2, 15, 4.4, 0, "steel_yellow", "paint_black")
    cx, cy, w, d = plan.BUILDINGS["control"][2:6]
    west = cx - w / 2
    fence(k, (x, cy - d / 2 - 0.7), (west - 0.9, cy - d / 2 - 0.7))
    fence(k, (west - 0.9, cy + d / 2 + 4.1), (x, cy + d / 2 + 4.1))
    fence(k, (west - 0.9, cy + d / 2), (west - 0.9, cy + d / 2 + 4.1))
    parts.sign(k.to(x + 0.0, plan.WASH_GATE[1] + 14, 0, 90), "ZONE ENTRY", 0, -0.3, 7.4, 8, 1.8, 0, "steel_yellow", "paint_black")
    k.mark("Gate", x, y, 0, 90, state="rammed")


def service(k):
    """The west entrance: two gates, one behind the other, a booth and a barrier. Who ran away did not stop to open them."""
    k = k.of("Entrada de servicio")
    x, y = plan.GATES["service"]
    n, s = y + 14.8, y - 14.8
    for u, (top, low), name in ((x, (-182.0, -221.7), "FenceBay"), (x + 14, (-185.6, -225.7), "FenceInner")):
        for v in (n, s):
            post(k, u, v)
        if top - n > 1.4:
            fence(k, (u, top), (u, n + 1.1), name)
        fence(k, (u, s - 1.1), (u, low), name)
        k.ghost().box("steel_dark", u - 0.25, s - 12, 0.02, u + 0.25, n, TOP + 0.06)  # The rail on which it slides.
    # The first, off its rail and folded, on the other side of the road; the second, slid to a side, as it was left.
    a = lying(k.to(x - 23, n + 3.4, 0.4, -160), 80)
    leaf(a, 27, 10.6, 0, True)
    leaf(k.to(x - 1.2, s - 1.4, TOP + 0.5, 84), 10, 10.6, 26, True)
    leaf(k.to(x + 15.2, s - 27.4, 0.5, 90), 27, 9.6, 0, True)
    g = k.ghost()
    for v in (s - 20, s - 8):
        g.box("steel_dark", x + 14.0, v - 0.3, 4, x + 15.15, v + 0.3, 5)
    # The barrier, up: its counterweight won when nobody was there.
    b = k.to(x + 30, s - 1.6, 0)
    b.block("steel_yellow", 0, 0, 0, 1.8, 1.8, 4)
    tip, o = np.array([0, 5.2, 25.0]), np.array([0, 0, 3.6])
    for i in range(8):
        b.ghost().beam("paint_red" if i % 2 else "paint_white", o + (tip - o) * i / 8, o + (tip - o) * (i + 1) / 8, 0.5, 0.7)
    b.ghost().box("steel_dark", -0.8, -2.4, 1.6, 0.8, -0.9, 3.4)
    # The booth of the guard.
    h = k.to(x + 31, y - 25.5)
    h.box("coping", -9, -7, -1, 9, 7, 0.7, 0.1)
    c = h.to(0, 0, 0.7)
    for p, q, hh in (((-7.6, -5.6), (7.6, -5.6), [(4, 11, 3.4, 8)]), ((7.6, -5.6), (7.6, 5.6), [(2.8, 8.4, 0, 9)]), ((7.6, 5.6), (-7.6, 5.6), [(2, 13, 3.4, 8)]), ((-7.6, 5.6), (-7.6, -5.6), [(2, 9, 3.4, 8)])):
        w = c.wall("wall", p, q, 0, 11, 0.9, hh)
        for a0, a1, z0, z1 in hh:
            if z0:
                parts.window(w.to((a0 + a1) / 2, 0, z0), a1 - a0, z1 - z0, 3, 1, glass="glass_armor")
            else:
                parts.doorway(w.to((a0 + a1) / 2, 0, 0), a1 - a0, z1, 0.9, "Door", 80)
    c.box("steel_slate", -9, -7, 11, 9, 7, 12)
    c.ghost().box("clad", -9.2, -7.2, 11.2, 9.2, 7.2, 12.8)
    c.ghost().box("epoxy_dark", -7.1, -5.1, 0, 7.1, 5.1, 0.06)
    c.put("PanelLamp", 0, 0, 11)
    c.put("OfficeDesk", 0, 2.4, 0.06, 180)
    c.put("Chair", 0.6, -1.6, 0.06, 150)
    c.put("FilingCabinet", -6.0, -4.0, 0.06, 180)
    c.mark("Container", -6.0, -4.0, 0.06, 180, prop="FilingCabinet")
    parts.sign(c.to(0, 7.2, 0, 180), "SERVICE ENTRANCE", 0, 0, 12.0, 15, 1.5, 0, "steel_navy")
    parts.sign(k.to(x - 0.02, s - 4.9, 0, -90), "SERVICE ENTRANCE\nSTOP - SHOW PASS", 0, -0.2, 6, 5.8, 2.6, 0, "steel_navy")
    for i, (u, v, a) in enumerate(((x + 6, y - 4, 20), (x + 24, y + 9, 70), (x - 9, y + 2, 130))):
        k.put("Cone", u, v, TOP, a)
    k.mark("Guard", x + 40, y - 18, 0, 90)
    k.mark("Gate", x, y, 0, 90, state="rammed")


def build(k):
    checkpoint(k)
    service(k)
