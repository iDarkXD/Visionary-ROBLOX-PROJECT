"""Draws the picture of the map that stands in the town (see Buildings.WorldMap, in tools/town).

    python draw_map.py <folder for the pictures> <files with the survey, from the north to the south>...

The survey is what Ground.Survey(20, ...), in MapGround.lua, returns: it comes out of Studio in several
pieces, one for each file. It makes four pictures, map1.png to map4.png (the north-west, the
north-east, the south-west and the south-east), that are to be uploaded to Roblox; their numbers go in
MAP_IMAGES, in tools/town/TownBuildings.lua.
"""

import math
import random
import struct
import sys
import zlib

WIDTH, HEIGHT = 2048, 1536  # Of the four together. Roblox has no pictures wider than 1024.
SIZE, DRAWING = (12000, 9000), (2576, 1438)  # As in MapPlan.lua.

# The colors of Plan.LANDS, in order.
LANDS = {
    "A": (222, 194, 140), "B": (92, 122, 66), "C": (66, 108, 62), "D": (232, 236, 240), "E": (150, 156, 92),
    "F": (164, 176, 62), "G": (200, 138, 98), "H": (196, 172, 98), "I": (128, 158, 80), "J": (98, 90, 84), "K": (92, 104, 66),
    "~": (74, 128, 160), "!": (186, 216, 230),
}
ROCK, SNOW = (138, 128, 118), (240, 242, 246)
WATER = "~"
TREES = {  # land: (how many, kind, color)
    "B": (0.75, "pine", (52, 78, 44)), "C": (0.65, "round", (40, 78, 42)), "D": (0.12, "pine", (84, 104, 96)),
    "H": (0.1, "round", (116, 116, 58)), "I": (0.22, "round", (78, 108, 52)), "J": (0.3, "dead", (58, 52, 48)),
    "K": (0.4, "round", (62, 76, 44)), "E": (0.08, "round", (108, 116, 62)),
}


def load(files):
    rows = []
    for name in files:
        with open(name, encoding="utf-8") as f:
            rows += [line.rstrip("\n\r") for line in f if len(line) > 100]
    lands = [line[0::2] for line in rows]
    # In steps of 4 studs up to 160, and of 14 over it.
    steps = [k * 4 - 20 if k < 45 else 160 + (k - 45) * 14 for k in range(91)]
    heights = [[steps[ord(c) - 33] for c in line[1::2]] for line in rows]
    width = min(len(line) for line in lands)
    assert all(len(line) == width for line in lands), "The rows are not as long as each other."
    return lands, heights


def smooth(heights):
    h, w = len(heights), len(heights[0])
    out = []
    for r in range(h):
        up, here, down = heights[max(r - 1, 0)], heights[r], heights[min(r + 1, h - 1)]
        out.append([(here[c] * 2 + up[c] + down[c] + here[max(c - 1, 0)] + here[min(c + 1, w - 1)]) / 6 for c in range(w)])
    return out


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def draw(lands, heights):
    rows, columns = len(lands), len(lands[0])
    rng = random.Random(4)
    heights = smooth(heights)

    def height_at(x, y):
        c, r = min(max(x, 0), columns - 1.001), min(max(y, 0), rows - 1.001)
        c0, r0 = int(c), int(r)
        u, v = c - c0, r - r0
        top = heights[r0][c0] * (1 - u) + heights[r0][c0 + 1] * u
        low = heights[r0 + 1][c0] * (1 - u) + heights[r0 + 1][c0 + 1] * u
        return top * (1 - v) + low * v

    image = []
    for py in range(HEIGHT):
        y = (py + 0.5) / HEIGHT * rows - 0.5
        line = []
        for px in range(WIDTH):
            x = (px + 0.5) / WIDTH * columns - 0.5
            r = min(max(int(y + 0.5 + rng.uniform(-0.45, 0.45)), 0), rows - 1)
            c = min(max(int(x + 0.5 + rng.uniform(-0.45, 0.45)), 0), columns - 1)
            land = lands[r][c]
            # The edges of the water are neat.
            exact = lands[min(max(int(y + 0.5), 0), rows - 1)][min(max(int(x + 0.5), 0), columns - 1)]
            if WATER in (land, exact):
                land = exact
            color = LANDS[land]
            here = height_at(x, y)
            if land not in "~!":
                slope_x, slope_y = height_at(x + 0.8, y) - height_at(x - 0.8, y), height_at(x, y + 0.8) - height_at(x, y - 0.8)
                steep = math.hypot(slope_x, slope_y)
                if land not in "G":
                    color = mix(color, ROCK, min(max((steep - 14) / 30, 0), 0.75))
                    color = mix(color, SNOW, min(max((here - 190) / 60, 0), 0.9))
                light = 1 + max(min((slope_x + slope_y) * -0.011, 0.34), -0.5)  # It comes from the north-west.
                if int((here + 400) // 45) != int((height_at(x + 0.5, y + 0.5) + 400) // 45):
                    light *= 0.9
                color = tuple(v * light for v in color)
            else:
                near = [lands[min(max(int(y + 0.5) + dy, 0), rows - 1)][min(max(int(x + 0.5) + dx, 0), columns - 1)]
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if any(other not in "~!" for other in near):
                    color = mix(color, (48, 84, 108), 0.5)
            grain = rng.uniform(0.965, 1.035)
            # Old paper: browner towards the edges.
            away = min(px, WIDTH - px, py, HEIGHT - py)
            color = mix(color, (206, 180, 132), 0.16 + 0.5 * max(0, 1 - away / 46))
            line.append([min(max(int(v * grain), 0), 255) for v in color])
        image.append(line)
    decorate(image, lands, heights, rows, columns, rng)
    return image


def decorate(image, lands, heights, rows, columns, rng):
    def put(x, y, color, t=1.0):
        x, y = int(x), int(y)
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            image[y][x] = [int(v) for v in mix(image[y][x], color, t)]

    def disc(x, y, radius, color, t=1.0):
        for dy in range(-int(radius) - 1, int(radius) + 2):
            for dx in range(-int(radius) - 1, int(radius) + 2):
                if dx * dx + dy * dy <= radius * radius:
                    put(x + dx, y + dy, color, t)

    ink = (46, 36, 28)
    places = [(330, 240, 80), (800, 245, 45), (645, 700, 110), (2035, 715, 52), (1295, 725, 92), (1320, 1180, 50), (1800, 1130, 46), (270, 1200, 50)]
    step = 13
    for gy in range(0, HEIGHT, step):
        for gx in range(0, WIDTH, step):
            x, y = gx + rng.uniform(0, step), gy + rng.uniform(0, step)
            r, c = min(int(y / HEIGHT * rows), rows - 1), min(int(x / WIDTH * columns), columns - 1)
            kind = TREES.get(lands[r][c])
            if not kind or rng.random() > kind[0] or heights[r][c] > 170:
                continue
            dx, dy = x / WIDTH * DRAWING[0], y / HEIGHT * DRAWING[1]
            if any(math.hypot(dx - p[0], dy - p[1]) < p[2] for p in places):
                continue
            shade = tuple(v * rng.uniform(0.85, 1.15) for v in kind[2])
            if kind[1] == "pine":
                for i in range(8):
                    for j in range(-(i // 2), i // 2 + 1):
                        put(x + j, y - 7 + i, shade if j <= 0 else tuple(v * 0.75 for v in shade), 0.92)
                put(x, y + 1, ink)
            elif kind[1] == "round":
                disc(x + 1, y + 1, 3.2, ink, 0.4)
                disc(x, y, 3, shade, 0.92)
                disc(x - 1, y - 1, 1.2, tuple(min(v * 1.25, 255) for v in shade), 0.8)
            else:
                for i in range(6):
                    put(x, y - i, kind[2])
                put(x - 1, y - 4, kind[2]); put(x + 1, y - 5, kind[2]); put(x + 2, y - 6, kind[2])

    def spot(dx, dy):
        return dx / DRAWING[0] * WIDTH, dy / DRAWING[1] * HEIGHT

    def studs(value):
        return value / SIZE[0] * WIDTH, value / SIZE[1] * HEIGHT

    def box(x, y, half_x, half_y, color, t=1.0):
        for yy in range(int(y - half_y), int(y + half_y) + 1):
            for xx in range(int(x - half_x), int(x + half_x) + 1):
                put(xx, yy, color, t)

    # The city: its blocks.
    x, y = spot(645, 700)
    hx, hy = studs(560)[0], studs(390)[1]
    box(x, y, hx + 2, hy + 2, ink, 0.7)
    box(x, y, hx, hy, (150, 146, 138))
    for i in range(6):
        for j in range(4):
            box(x - hx + (i + 0.5) * hx / 3, y - hy + (j + 0.5) * hy / 2, hx / 8, hy / 6, rng.choice([(104, 100, 96), (120, 106, 92), (92, 94, 100)]))
    # The coliseum and the town: rings.
    for (dx, dy), radius, color in (((2035, 715), 260, (196, 150, 120)), ((1295, 725), 280, (226, 206, 160))):
        x, y = spot(dx, dy)
        rx, ry = studs(radius)
        for yy in range(int(y - ry) - 2, int(y + ry) + 3):
            for xx in range(int(x - rx) - 2, int(x + rx) + 3):
                d = math.hypot((xx - x) / rx, (yy - y) / ry)
                if d < 1.08:
                    put(xx, yy, ink if d > 0.98 else color if d > 0.5 else tuple(v * 1.06 if v < 240 else v for v in color))
    # The runways of the airfield.
    x, y = spot(330, 240)
    for angle, length, ox, oy in ((-43, 350, -120, 20), (0, 280, 120, -34)):
        for i in range(-60, 61):
            along = length * i / 60
            px, py = studs(ox + along * math.cos(math.radians(angle))), studs(oy - along * math.sin(math.radians(angle)))
            disc(x + px[0], y + py[1], 4, (88, 84, 80))
    # The pyramid.
    x, y = spot(1320, 1180)
    size = studs(200)[0]
    for yy in range(int(-size), int(size) + 1):
        for xx in range(int(-size), int(size) + 1):
            put(x + xx, y + yy, (240, 214, 150) if yy < -abs(xx) or xx < -abs(yy) else (186, 150, 96))
    # The pit of the quarry and the toxic lake.
    x, y = spot(270, 1200)
    for i, radius in enumerate((250, 200, 150, 100)):
        disc(x, y, studs(radius)[1], tuple(v * (0.95 - i * 0.14) for v in (190, 134, 94)), 0.8)
    x, y = spot(800, 245)
    disc(x + studs(70)[0], y + studs(720)[1], studs(150)[1], (116, 214, 62))


def save(name, image, left, right, top, low):
    raw = b"".join(b"\0" + bytes(v for pixel in line[left:right] for v in pixel) for line in image[top:low])

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    with open(name, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", right - left, low - top, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    picture = draw(*load(sys.argv[2:]))
    half_x, half_y = WIDTH // 2, HEIGHT // 2
    for i in range(4):
        x, y = i % 2 * half_x, i // 2 * half_y
        save(f"{sys.argv[1]}/map{i + 1}.png", picture, x, x + half_x, y, y + half_y)
