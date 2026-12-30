"""Draws the pictures of the station with Pillow: python pictures.py. Dark screens with green and amber letters, and paper on the walls. No grids of black and
white, no real emblems."""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures")
F = "C:/Windows/Fonts/"
font = lambda size, name="consola.ttf": ImageFont.truetype(F + name, size)
GREEN, DIM, AMBER, RED, INK = (126, 235, 160), (52, 118, 82), (255, 184, 76), (240, 92, 64), (8, 20, 15)


def screen(w=1024, h=768):
    im = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(im)
    return im, d


def finish(im, name, glow=True):
    if glow:
        soft = im.filter(ImageFilter.GaussianBlur(5))
        im = Image.blend(im, Image.eval(soft, lambda v: min(255, int(v * 1.5))), 0.35)
    im.save(os.path.join(OUT, name + ".png"))


def airdrop():
    im, d = screen()
    d.rectangle((0, 0, 1024, 86), fill=(18, 52, 36))
    d.text((34, 18), "SUPPLY DROP REQUEST", font=font(48, "consolab.ttf"), fill=GREEN)
    d.text((800, 30), "CH 07", font=font(34), fill=AMBER)
    # The ridge seen from above, with the ring where the crate falls.
    cx, cy = 300, 430
    for r, c in ((90, DIM), (170, DIM), (250, GREEN)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=3)
    d.line((cx - 270, cy, cx + 270, cy), fill=DIM, width=2)
    d.line((cx, cy - 270, cx, cy + 270), fill=DIM, width=2)
    d.polygon([(cx, cy - 22), (cx - 16, cy + 16), (cx + 16, cy + 16)], fill=AMBER)
    x, y = cx + 140, cy - 130
    d.rectangle((x - 13, y - 13, x + 13, y + 13), outline=RED, width=4)
    d.arc((x - 34, y - 60, x + 34, y + 8), 180, 360, fill=RED, width=4)
    d.line((x - 34, y - 26, x, y - 12), fill=RED, width=3)
    d.line((x + 34, y - 26, x, y - 12), fill=RED, width=3)
    lines = (("TOWER", "FROST RIDGE", GREEN), ("SIGNAL", "STRONG", GREEN), ("POWER", "2 BATTERIES", AMBER), ("DROP", "NEAR TOWER", GREEN), ("ARRIVAL", "40 SEC", GREEN))
    for i, (a, b, c) in enumerate(lines):
        d.text((600, 150 + i * 66), a, font=font(30), fill=DIM)
        d.text((600, 180 + i * 66), b, font=font(34, "consolab.ttf"), fill=c)
    d.rectangle((590, 540, 990, 640), outline=AMBER, width=5)
    d.text((790, 590), "HOLD TO CALL", font=font(42, "consolab.ttf"), fill=AMBER, anchor="mm")
    d.text((34, 712), "> WAITING FOR OPERATOR _", font=font(30), fill=GREEN)
    finish(im, "screen_airdrop")


def spectrum():
    im, d = screen()
    random.seed(4)
    d.text((30, 20), "BAND MONITOR  30 - 512 MHZ", font=font(38, "consolab.ttf"), fill=GREEN)
    for i in range(1, 9):
        d.line((40, 90 + i * 62, 984, 90 + i * 62), fill=(22, 58, 42), width=2)
    pts = []
    for x in range(40, 985, 4):
        v = 60 + 24 * random.random()
        for c, h, w in ((210, 300, 9), (330, 180, 14), (520, 420, 7), (700, 230, 20), (860, 330, 8)):
            v += h * math.exp(-(((x - c) / w) ** 2))
        pts.append((x, 640 - v))
    d.line(pts, fill=GREEN, width=4)
    d.text((546, 150), "121.5", font=font(32), fill=AMBER)
    d.text((884, 236), "406.0", font=font(32), fill=AMBER)
    d.text((30, 700), "NO VOICE TRAFFIC", font=font(34), fill=RED)
    finish(im, "screen_spectrum")


NODES = {"FROST RIDGE": (0.62, 0.30), "AIR BASE": (0.24, 0.66), "POWER PLANT": (0.20, 0.30), "TOWN": (0.46, 0.74), "QUARRY": (0.76, 0.62), "HARBOUR": (0.58, 0.88), "NORTH PASS": (0.86, 0.18)}
LINKS = (("FROST RIDGE", "AIR BASE"), ("FROST RIDGE", "POWER PLANT"), ("FROST RIDGE", "TOWN"), ("FROST RIDGE", "QUARRY"), ("FROST RIDGE", "NORTH PASS"), ("TOWN", "HARBOUR"), ("QUARRY", "HARBOUR"))
UP = ("NORTH PASS",)


def network(d, x0, y0, w, h, live, dead, words, size, face="consolab.ttf"):
    at = {n: (x0 + w * a, y0 + h * b) for n, (a, b) in NODES.items()}
    for a, b in LINKS:
        ok = b in UP
        (x, y), (u, v) = at[a], at[b]
        n = 1 if ok else 13
        for i in range(0, n, 2 if n > 1 else 1):
            p, q = i / n, (i + 1) / n
            d.line((x + (u - x) * p, y + (v - y) * p, x + (u - x) * q, y + (v - y) * q), fill=live if ok else dead, width=6)
    for n, (x, y) in at.items():
        c = live if n in UP or n == "FROST RIDGE" else dead
        d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=c)
        d.text((x, y + 22), n, font=font(size, face), fill=words, anchor="ma")


def relay():
    im, d = screen(1536, 768)
    d.text((34, 22), "RELAY NETWORK", font=font(52, "consolab.ttf"), fill=GREEN)
    network(d, 20, 60, 1080, 640, GREEN, RED, (190, 235, 205), 28)
    d.line((1130, 110, 1130, 720), fill=DIM, width=3)
    for i, n in enumerate(NODES):
        ok = n in UP or n == "FROST RIDGE"
        d.text((1160, 130 + i * 78), n, font=font(28), fill=(170, 220, 190))
        d.text((1160, 162 + i * 78), "ON LINE" if ok else "NO LINK", font=font(30, "consolab.ttf"), fill=GREEN if ok else RED)
    finish(im, "screen_relay")


def log():
    im, d = screen()
    d.text((30, 20), "MESSAGE LOG", font=font(42, "consolab.ttf"), fill=GREEN)
    rows = ("04:12  PLANT      REACTOR ALARM", "04:15  PLANT      EVACUATE NOW", "04:19  AIR BASE   ACKNOWLEDGED", "04:31  TOWN       ROADS CLOSED", "04:40  PLANT      ---", "05:02  AIR BASE   HOLD THE GATE",
        "05:27  TOWN       ---", "06:10  QUARRY     NEED MEDICINE", "06:55  QUARRY     ---", "07:30  AIR BASE   ---", "08:00  ALL        ANYONE THERE?")
    for i, r in enumerate(rows):
        d.text((30, 100 + i * 54), r, font=font(34), fill=RED if r.endswith("---") else AMBER if i in (1, 10) else GREEN)
    d.text((30, 710), "> _", font=font(34), fill=GREEN)
    finish(im, "screen_log")


def paper(w, h, tone=(214, 201, 170), seed=1):
    random.seed(seed)
    im = Image.effect_noise((w // 4, h // 4), 26).resize((w, h), Image.BICUBIC).convert("L")
    base = Image.new("RGB", (w, h), tone)
    dark = Image.new("RGB", (w, h), tuple(int(c * 0.72) for c in tone))
    base = Image.composite(base, dark, Image.eval(im, lambda v: min(255, max(0, int((v - 60) * 1.6)))))
    return base, ImageDraw.Draw(base)


def relay_map():
    im, d = paper(1536, 1024)
    random.seed(7)
    for cx, cy, n in ((960, 240, 8), (1300, 170, 6), (330, 330, 5), (1180, 640, 6), (420, 720, 4)):  # Heights
        for i in range(n):
            pts = []
            for a in range(0, 361, 10):
                t = math.radians(a)
                r = (30 + i * 26) * (1 + 0.16 * math.sin(3 * t + cx) + 0.09 * math.sin(5 * t + cy))
                pts.append((cx + math.cos(t) * r * 1.35, cy + math.sin(t) * r))
            d.line(pts, fill=(158, 134, 96), width=3)
    network(d, 40, 40, 1456, 900, (52, 104, 70), (150, 48, 36), (52, 42, 34), 34, "bahnschrift.ttf")
    d.text((60, 40), "FROST RIDGE RELAY STATION", font=font(58, "bahnschrift.ttf"), fill=(46, 38, 32))
    d.text((60, 108), "RADIO LINKS OF THE REGION", font=font(34, "bahnschrift.ttf"), fill=(96, 80, 62))
    for x, y in ((290, 300), (355, 690), (700, 790)):  # By hand: what fell.
        d.line((x - 46, y - 40, x + 46, y + 40), fill=(176, 36, 26), width=12)
        d.line((x + 46, y - 44, x - 46, y + 38), fill=(176, 36, 26), width=12)
    d.text((900, 940), "only the pass answers", font=font(44, "segoeprb.ttf"), fill=(176, 36, 26))
    finish(im, "relay_map", False)


def duty():
    im, d = paper(1024, 768, (206, 208, 200), 3)
    d.rectangle((0, 0, 1024, 100), fill=(56, 78, 86))
    d.text((512, 50), "SHIFTS AND CHANNELS", font=font(54, "bahnschrift.ttf"), fill=(232, 230, 220), anchor="mm")
    names = (("CONTROL ROOM", "A. REYES", "CH 01"), ("RADIO 1", "M. OKAFOR", "CH 03"), ("RADIO 2", "J. LINDQVIST", "CH 05"), ("SUPPLY DROPS", "TOWER DECK", "CH 07"), ("GENERATOR", "T. BRANDT", "CH 09"), ("GATE", "NOBODY LEFT", "CH 11"))
    for i, (a, b, c) in enumerate(names):
        y = 130 + i * 102
        if i % 2 == 0:
            d.rectangle((24, y - 8, 1000, y + 84), fill=(188, 194, 188))
        d.text((44, y + 20), a, font=font(38, "bahnschrift.ttf"), fill=(40, 48, 52))
        d.text((430, y + 14), b, font=font(40, "segoeprb.ttf"), fill=(150, 40, 30) if i in (3, 5) else (44, 66, 96))
        d.text((980, y + 20), c, font=font(38, "bahnschrift.ttf"), fill=(40, 48, 52), anchor="ra")
    finish(im, "duty_board", False)


def drop_poster():
    im, d = paper(768, 1024, (224, 196, 132), 5)
    d.rectangle((0, 0, 768, 150), fill=(150, 62, 34))
    d.text((384, 76), "SUPPLY DROPS", font=font(80, "bahnschrift.ttf"), fill=(240, 226, 196), anchor="mm")
    d.pieslice((214, 200, 554, 520), 180, 360, fill=(196, 92, 46))
    for x in (214, 300, 384, 468, 554):
        d.line((x, 360, 384 + (x - 384) * 0.42, 560), fill=(70, 54, 44), width=6)
    d.rectangle((306, 560, 462, 690), fill=(92, 98, 70), outline=(50, 52, 40), width=8)
    d.line((306, 625, 462, 625), fill=(50, 52, 40), width=8)
    for i, t in enumerate(("1. CLIMB THE TOWER", "2. USE THE COMPUTER", "3. BRING 2 BATTERIES", "4. WATCH THE SKY")):
        d.text((70, 736 + i * 66), t, font=font(48, "bahnschrift.ttf"), fill=(56, 42, 34))
    finish(im, "drop_poster", False)


def board():
    """What the whiteboards say: it is on those of the meeting room and of the offices."""
    im = Image.new("RGB", (1152, 672), (226, 228, 224))
    d = ImageDraw.Draw(im)
    blue, dark, red = (52, 84, 132), (62, 66, 72), (178, 62, 52)
    d.text((50, 34), "IF THE LINES GO DOWN", font=font(58, "segoeprb.ttf"), fill=blue)
    d.line((50, 118, 760, 112), fill=blue, width=5)
    for i, t in enumerate(("1. fuel for the generator", "2. two batteries, up the tower", "3. call on channel 07", "4. crate lands near the station")):
        d.text((60, 150 + i * 84), t, font=font(44, "segoepr.ttf"), fill=dark)
    d.text((60, 520), "north peak does not answer", font=font(44, "segoepr.ttf"), fill=red)
    d.line((950, 600, 950, 260), fill=dark, width=6)
    d.line((890, 260, 1010, 260), fill=dark, width=6)
    for r in (50, 90, 130):
        d.arc((950 - r, 230 - r, 950 + r, 230 + r), 215, 325, fill=red, width=6)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    finish(im, "board", False)


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in (airdrop, spectrum, relay, log, relay_map, duty, drop_poster, board):
        f()


main()
