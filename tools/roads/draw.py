"""Pictures from above with numpy only: the land, and lines and names over it."""

import struct
import zlib

import numpy as np

import land

FONT = {  # 5 x 7
    c: rows.split() for c, rows in {
        "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110", "C": "01111 10000 10000 10000 10000 10000 01111",
        "D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
        "G": "01111 10000 10000 10011 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001", "I": "01110 00100 00100 00100 00100 00100 01110",
        "J": "00111 00010 00010 00010 00010 10010 01100", "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
        "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
        "P": "11110 10001 10001 11110 10000 10000 10000", "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
        "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
        "V": "10001 10001 10001 10001 10001 01010 00100", "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
        "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111", "0": "01110 10001 10011 10101 11001 10001 01110",
        "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
        "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110", "6": "01110 10000 10000 11110 10001 10001 01110",
        "7": "11111 00001 00010 00100 01000 01000 01000", "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
        "-": "00000 00000 00000 11111 00000 00000 00000", ".": "00000 00000 00000 00000 00000 01100 01100", ",": "00000 00000 00000 00000 01100 00100 01000",
        "%": "11001 11010 00010 00100 01000 01011 10011", "/": "00001 00010 00010 00100 01000 01000 10000", "(": "00010 00100 01000 01000 01000 00100 00010", ")": "01000 00100 00010 00010 00010 00100 01000",
    }.items()
}


class Sheet:
    def __init__(self, step=8, x0=None, z0=None, x1=None, z1=None, base=None):
        self.step = step
        self.x0, self.z0 = (land.LOW if x0 is None else (x0, z0))
        self.x1, self.z1 = (land.HIGH if x1 is None else (x1, z1))
        if base is None:
            low, high = land.LOW, land.HIGH
            land.LOW, land.HIGH = np.array([self.x0, self.z0], float), np.array([self.x1, self.z1], float)
            x, z = np.meshgrid(np.arange(self.x0 + step / 2, self.x1, step), np.arange(self.z0 + step / 2, self.z1, step))
            land.LOW, land.HIGH = low, high
            base = land.paint(x, z, step)
        self.rgb = base

    def px(self, x, z):
        return (np.asarray(x) - self.x0) / self.step, (np.asarray(z) - self.z0) / self.step

    def disc(self, u, v, r, color, a=1.0):
        h, w = self.rgb.shape[:2]
        i0, i1, j0, j1 = int(max(v - r - 1, 0)), int(min(v + r + 2, h)), int(max(u - r - 1, 0)), int(min(u + r + 2, w))
        if i0 >= i1 or j0 >= j1:
            return
        yy, xx = np.mgrid[i0:i1, j0:j1]
        k = np.clip(r + 0.5 - np.hypot(xx - u, yy - v), 0, 1)[..., None] * a
        self.rgb[i0:i1, j0:j1] = self.rgb[i0:i1, j0:j1] * (1 - k) + np.array(color) * k

    def line(self, pts, width, color, dash=None):
        """pts in studs, width in pixels."""
        u, v = self.px(np.asarray(pts)[:, 0], np.asarray(pts)[:, 1])
        run = 0
        for a, b, c, d in zip(u, v, u[1:], v[1:]):
            n = max(1, int(np.hypot(c - a, d - b) / max(0.5, width * 0.3)))
            for i in range(n):
                t = i / n
                run += np.hypot(c - a, d - b) / n
                if dash and (run % dash) > dash * 0.55:
                    continue
                self.disc(a + (c - a) * t, b + (d - b) * t, width / 2, color)

    def text(self, words, x, z, color=(255, 255, 255), size=2, back=(20, 20, 20), align=0.5):
        u, v = self.px(x, z)
        w = len(words) * 6 * size
        u, v = int(u - w * align), int(v - 3.5 * size)
        h, wide = self.rgb.shape[:2]
        for pas, c in ((1, back), (0, color)):
            if c is None:
                continue
            for n, ch in enumerate(words.upper()):
                for r, row in enumerate(FONT.get(ch, ())):
                    for q, bit in enumerate(row):
                        if bit == "1":
                            i, j = v + r * size, u + (n * 6 + q) * size
                            self.rgb[max(i - pas, 0) : max(i + size + pas, 0), max(j - pas, 0) : max(j + size + pas, 0)] = c

    def save(self, path):
        a = np.clip(self.rgb, 0, 255).astype(np.uint8)
        h, w = a.shape[:2]
        data = b"".join(b"\0" + a[i].tobytes() for i in range(h))
        chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(data, 6)) + chunk(b"IEND", b""))
