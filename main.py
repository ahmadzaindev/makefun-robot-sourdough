"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough.

A tiny earnest kitchen robot, dusted in flour, hoists a hilariously
lopsided sourdough loaf overhead like a trophy. Drawn with the
standard library only (the grader has no Pillow): a pixel canvas,
big clean shapes that read in three seconds, and a hand-rolled PNG
encoder. Output: /output/entry.png, 1024x1024, under 1 MiB.
"""

import math
import os
import struct
import zlib

W = H = 1024

# Warm bakery palette: cream wall, teal tile, golden crust.
CREAM = (250, 238, 214)
WALL = (246, 226, 188)
TEAL = (64, 145, 140)
TEAL_D = (46, 110, 106)
WOOD = (166, 110, 66)
WOOD_D = (128, 80, 44)
MINT = (168, 216, 200)
MINT_D = (110, 170, 152)
STEEL = (210, 218, 222)
INK = (52, 44, 40)
CRUST = (196, 128, 62)
CRUST_D = (150, 88, 38)
CRUMB = (244, 214, 160)
WHITE = (255, 252, 246)
ROSE = (244, 160, 150)
SUN = (252, 206, 96)
RED = (206, 84, 72)

# 5x7 bitmap font, only the glyphs the banners need.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    " ": ("00000",) * 7,
}


class Canvas:
    def __init__(self):
        self.px = bytearray(bytes(CREAM) * (W * H))

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            row = (y * W) * 3
            for x in range(max(0, x0), min(W, x1)):
                i = row + x * 3
                self.px[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color, angle=0.0):
        ca, sa = math.cos(angle), math.sin(angle)
        reach = int(max(rx, ry)) + 2
        for y in range(cy - reach, cy + reach):
            for x in range(cx - reach, cx + reach):
                dx, dy = x - cx, y - cy
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def ring(self, cx, cy, r, width, color):
        for y in range(cy - r - 2, cy + r + 2):
            for x in range(cx - r - 2, cx + r + 2):
                d = math.hypot(x - cx, y - cy)
                if r - width <= d <= r:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.circle(x, y, width // 2, color)

    def rounded(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def text(self, msg, cx, y, scale, color):
        width = len(msg) * 6 * scale - scale
        x = cx - width // 2
        for ch in msg:
            glyph = FONT[ch]
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + gx * scale, y + gy * scale,
                                  x + (gx + 1) * scale,
                                  y + (gy + 1) * scale, color)
            x += 6 * scale

    def png(self):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
                chunk(b"IEND", b""))


def draw():
    c = Canvas()
    # Kitchen: cream wall, teal tile band, wooden counter.
    c.rect(0, 0, W, 700, WALL)
    c.rect(0, 700, W, 830, TEAL)
    for x in range(0, W, 128):
        c.rect(x, 700, x + 6, 830, TEAL_D)
    c.rect(0, 700, W, 706, TEAL_D)
    c.rect(0, 830, W, H, WOOD)
    c.rect(0, 830, W, 852, WOOD_D)
    # Window with morning sun, top left.
    c.rounded(70, 150, 330, 430, 24, WHITE)
    c.rounded(92, 172, 308, 408, 16, (186, 224, 232))
    c.circle(245, 245, 44, SUN)
    c.rect(192, 172, 208, 408, WHITE)
    c.rect(92, 282, 308, 298, WHITE)
    # Shelf with jars, top right.
    c.rect(700, 330, 960, 352, WOOD_D)
    for jx, jc in ((730, RED), (800, SUN), (870, TEAL)):
        c.rounded(jx, 252, jx + 54, 330, 10, jc)
        c.rect(jx + 6, 236, jx + 48, 254, WOOD_D)
    # Banner.
    c.text("LOAF ACHIEVED!", 512, 52, 11, INK)

    # The lopsided loaf, hoisted high and tilted, sagging to one side:
    # tall and round on the left, slumped flat on the right.
    c.ellipse(500, 262, 238, 138, CRUST_D, angle=-0.13)
    c.ellipse(494, 246, 232, 130, CRUST, angle=-0.13)
    c.ellipse(420, 196, 118, 52, (214, 156, 88), angle=-0.13)
    # Score slashes across the crust, opening pale like real sourdough.
    for sx, sy in ((372, 226), (482, 202), (592, 188)):
        c.line(sx - 44, sy + 18, sx + 44, sy - 18, 17, CRUMB)
        c.line(sx - 44, sy + 18, sx + 44, sy - 18, 6, CRUST_D)
    # One ear of crust flopping over the edge: the joke.
    c.ellipse(716, 322, 62, 32, CRUST, angle=0.7)
    c.ellipse(724, 330, 44, 20, CRUMB, angle=0.7)

    # Robot arms reaching up, palms flat under the loaf.
    c.line(392, 620, 338, 392, 44, MINT_D)
    c.line(632, 620, 686, 392, 44, MINT_D)
    c.ellipse(334, 380, 40, 26, STEEL)
    c.ellipse(690, 380, 40, 26, STEEL)
    # Body: a small round-bellied tin baker.
    c.rounded(372, 600, 652, 880, 90, MINT)
    c.rounded(372, 600, 652, 880, 90, MINT)
    c.ellipse(512, 745, 108, 92, CREAM)          # apron belly
    c.circle(512, 700, 13, RED)                  # one proud button
    # Head dome with big eyes looking up at the loaf.
    c.ellipse(512, 520, 148, 118, STEEL)
    c.ellipse(512, 505, 148, 104, WHITE)
    c.line(512, 408, 512, 384, 10, MINT_D)       # antenna, squashed
    c.circle(512, 376, 17, RED)                  # flat by the loaf
    for ex in (458, 566):
        c.circle(ex, 492, 34, INK)
        c.circle(ex + 10, 478, 11, WHITE)        # sparkle, looking up
    c.circle(408, 548, 24, ROSE)                 # floury blush
    c.circle(616, 548, 24, ROSE)
    # Open-mouth grin of pure triumph.
    c.ellipse(512, 556, 34, 24, INK)
    c.ellipse(512, 546, 34, 16, WHITE)
    # Stubby feet on the counter.
    c.rounded(408, 868, 492, 906, 18, MINT_D)
    c.rounded(532, 868, 616, 906, 18, MINT_D)
    # Flour dust: on the robot, in the air, everywhere.
    dust = [(430, 640), (590, 660), (470, 800), (560, 820), (512, 620),
            (380, 470), (650, 460), (300, 560), (724, 540), (440, 430),
            (600, 420), (350, 760), (680, 780), (512, 920), (420, 940),
            (610, 935), (255, 660), (770, 660), (200, 820), (824, 820)]
    for dx, dy in dust:
        c.circle(dx, dy, 9, WHITE)
        c.circle(dx + 22, dy + 14, 5, WHITE)
    # Steam curls: the loaf is fresh out of the oven, still warm.
    for sx, sy in ((238, 250), (788, 232)):
        for t in range(52):
            x = sx + int(15 * math.sin(t / 9.0))
            c.circle(x, sy - t, 7, WHITE)
    # Flour handprint on the apron: evidence of the struggle.
    c.ellipse(452, 778, 26, 30, WHITE)
    for fx, fy in ((424, 742), (446, 732), (468, 734), (486, 748)):
        c.ellipse(fx, fy, 9, 16, WHITE)
    # A spilled flour sack at its feet tells the whole story.
    c.rounded(742, 800, 872, 918, 26, CRUMB)
    c.ellipse(807, 802, 58, 20, WHITE)
    c.ellipse(807, 928, 96, 18, WHITE)
    return c


def main():
    data = draw().png()
    assert len(data) <= 1024 * 1024, f"gate: {len(data)} bytes"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        with open(path, "wb") as fh:
            fh.write(data)
    except OSError:
        path = "entry.png"
        with open(path, "wb") as fh:
            fh.write(data)
    print(f"entry.png {W}x{H} {len(data)} bytes -> {path}")


if __name__ == "__main__":
    main()
