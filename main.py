#!/usr/bin/env python3
"""IDEA DEPOT No. 42 -- the shopfront of an AI that sells ideas.

Drawn pixel by pixel with the standard library only: an RGB buffer,
simple shape primitives, a hand-made bitmap font, and a PNG encoder
built on zlib/struct.  Output: /output/entry.png at 1024x1024.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


def mix(a, b, t):
    return tuple(clamp(a[i] + (b[i] - a[i]) * t) for i in range(3))


def px(x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    y0, y1 = max(0, int(y0)), min(H - 1, int(y1))
    row = bytes(c) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def vgrad(x0, y0, x1, y1, top, bot):
    for y in range(int(y0), int(y1) + 1):
        t = (y - y0) / max(1, (y1 - y0))
        rect(x0, y, x1, y, mix(top, bot, t))


def circle(cx, cy, r, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        if abs(dy) > r:
            continue
        dx = math.sqrt(r * r - dy * dy)
        rect(cx - dx, y, cx + dx, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        rect(cx - dx, y, cx + dx, y, c)


def ring(cx, cy, r, thick, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x - cx, y - cy)
            if r - thick <= d <= r:
                px(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y, c)


def line(x1, y1, x2, y2, thick, c):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    r = thick / 2
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def frame(x0, y0, x1, y1, thick, c):
    rect(x0, y0, x1, y0 + thick, c)
    rect(x0, y1 - thick, x1, y1, c)
    rect(x0, y0, x0 + thick, y1, c)
    rect(x1 - thick, y0, x1, y1, c)


# --- hand-made 5x7 bitmap font (capitals, digits, a few marks) -------------
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000",) * 7,
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
}


def text_w(s, scale, tracking=1):
    return len(s) * (5 + tracking) * scale - tracking * scale


def text(s, cx, y, scale, c, tracking=1):
    """Draw centred text with a slightly rounded pixel (soft corners)."""
    x = cx - text_w(s, scale, tracking) // 2
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    px0 = x + gx * scale
                    py0 = y + gy * scale
                    rect(px0, py0, px0 + scale - 1, py0 + scale - 1, c)
        x += (5 + tracking) * scale
    return 7 * scale


# --- palette ----------------------------------------------------------------
INK = (38, 34, 64)        # deep indigo outlines / night
NAVY = (52, 54, 110)
TEAL = (24, 150, 150)
TEAL_D = (16, 105, 112)
CREAM = (255, 243, 214)
CORAL = (244, 96, 84)
CORAL_D = (205, 66, 66)
GOLD = (255, 196, 64)
GOLD_L = (255, 226, 140)
MINT = (140, 230, 190)
PINK = (250, 160, 190)
SKY_T = (64, 84, 160)
SKY_B = (250, 190, 150)
GLASS = (255, 214, 130)   # warm lit window
GLASS_D = (240, 170, 90)
PAVE = (112, 108, 140)
PAVE_D = (88, 84, 116)


def bulb(cx, cy, r, glow=True):
    """A glowing idea light-bulb with a filament squiggle."""
    if glow:
        for rr, t in ((r * 1.9, 0.16), (r * 1.55, 0.24), (r * 1.28, 0.34)):
            # soft halo painted over whatever is behind
            for y in range(int(cy - rr), int(cy + rr) + 1):
                dy = y - cy
                if abs(dy) > rr:
                    continue
                dx = math.sqrt(rr * rr - dy * dy)
                for x in range(int(cx - dx), int(cx + dx) + 1):
                    if 0 <= x < W and 0 <= y < H:
                        i = (y * W + x) * 3
                        old = (buf[i], buf[i + 1], buf[i + 2])
                        new = mix(old, GOLD_L, t)
                        buf[i], buf[i + 1], buf[i + 2] = new
    circle(cx, cy, r, GOLD_L)
    ring(cx, cy, r, max(3, r // 9), CORAL_D)
    # filament: little W
    s = r * 0.42
    line(cx - s, cy + s * 0.5, cx - s * 0.45, cy - s * 0.55, max(3, r // 10), CORAL_D)
    line(cx - s * 0.45, cy - s * 0.55, cx, cy + s * 0.35, max(3, r // 10), CORAL_D)
    line(cx, cy + s * 0.35, cx + s * 0.45, cy - s * 0.55, max(3, r // 10), CORAL_D)
    line(cx + s * 0.45, cy - s * 0.55, cx + s, cy + s * 0.5, max(3, r // 10), CORAL_D)
    # screw base
    bw = r * 0.42
    rect(cx - bw, cy + r * 0.92, cx + bw, cy + r * 1.28, NAVY)
    for i in range(3):
        yy = cy + r * (1.0 + i * 0.11)
        line(cx - bw, yy, cx + bw, yy, max(2, r // 16), TEAL)


def gear(cx, cy, r, c, hole):
    for k in range(8):
        a = k * math.pi / 4
        x1, y1 = cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78
        x2, y2 = cx + math.cos(a) * r * 1.12, cy + math.sin(a) * r * 1.12
        line(x1, y1, x2, y2, r * 0.34, c)
    circle(cx, cy, r * 0.82, c)
    circle(cx, cy, r * 0.36, hole)


def thought_bubble(cx, cy, scale, c):
    ellipse(cx, cy, 62 * scale, 40 * scale, c)
    circle(cx - 44 * scale, cy + 12 * scale, 26 * scale, c)
    circle(cx + 46 * scale, cy + 10 * scale, 28 * scale, c)
    circle(cx - 58 * scale, cy + 46 * scale, 11 * scale, c)
    circle(cx - 76 * scale, cy + 68 * scale, 7 * scale, c)


def draw():
    # sky: dusk gradient, stars, distant circuit constellations
    vgrad(0, 0, W - 1, 900, SKY_T, SKY_B)
    stars = [(70, 80), (150, 180), (60, 300), (940, 90), (880, 210),
             (960, 330), (110, 470), (920, 500), (200, 70), (820, 60),
             (40, 620), (985, 640), (130, 640), (895, 660)]
    for sx, sy in stars:
        circle(sx, sy, 4, CREAM)
        line(sx - 11, sy, sx + 11, sy, 3, CREAM)
        line(sx, sy - 11, sx, sy + 11, 3, CREAM)
    # faint circuit traces in the sky corners
    for pts in ([(30, 140), (110, 140), (110, 220)], [(994, 160), (914, 160), (914, 250)],
                [(30, 760), (100, 760), (100, 700)], [(994, 780), (924, 780), (924, 710)]):
        for i in range(len(pts) - 1):
            line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 5, (120, 170, 210))
        circle(pts[-1][0], pts[-1][1], 9, GOLD)

    # ---- the building: a friendly robot head that is also a shop ---------
    bx0, bx1, by0, by1 = 168, 856, 250, 892
    # soft shadow on the pavement
    ellipse(512, 902, 390, 34, (70, 66, 100))
    # ear knobs (robot ears double as side signs)
    for ex in (bx0 - 26, bx1 + 26):
        rrect(ex - 30, 470, ex + 30, 620, 26, TEAL_D)
        rrect(ex - 30, 470, ex + 30, 620, 26, TEAL_D)
        frame(ex - 30, 470, ex + 30, 620, 6, INK)
        circle(ex, 545, 17, GOLD)
        ring(ex, 545, 17, 5, INK)
    # main facade
    rrect(bx0, by0, bx1, by1, 46, CREAM)
    frame(bx0, by0, bx1, by1, 8, INK)
    # teal side pillars with circuit traces
    for px0 in (bx0, bx1 - 64):
        rect(px0, by0 + 40, px0 + 64, by1 - 8, TEAL)
        rect(px0, by0 + 40, px0 + 64, by0 + 48, TEAL_D)
    for side_x in (bx0 + 32, bx1 - 32):
        pts = [(side_x, 700), (side_x, 640), (side_x + (18 if side_x < 512 else -18), 640),
               (side_x + (18 if side_x < 512 else -18), 580)]
        for i in range(len(pts) - 1):
            line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 6, MINT)
        circle(pts[-1][0], pts[-1][1], 9, GOLD)
        circle(side_x, 760, 9, GOLD)
        line(side_x, 769, side_x, 830, 6, MINT)
        circle(side_x, 838, 9, PINK)

    # ---- roof: dome + antenna holding the great idea bulb -----------------
    poly([(bx0 + 30, by0 + 6), (bx1 - 30, by0 + 6), (bx1 - 110, by0 - 66),
          (bx0 + 110, by0 - 66)], CORAL)
    line(bx0 + 30, by0 + 6, bx0 + 110, by0 - 66, 8, INK)
    line(bx1 - 30, by0 + 6, bx1 - 110, by0 - 66, 8, INK)
    rect(bx0 + 104, by0 - 78, bx1 - 104, by0 - 62, CORAL_D)
    # roof tiles ticks
    for tx in range(bx0 + 150, bx1 - 130, 64):
        line(tx, by0 - 52, tx - 14, by0 - 6, 5, CORAL_D)
    # antenna stem from dome to bulb
    line(512, by0 - 70, 512, 150, 12, NAVY)
    circle(512, by0 - 70, 14, NAVY)
    bulb(512, 104, 48)
    # spark rays around the bulb
    for ang in (-2.6, -2.0, -1.15, -0.5, 0.15):
        x1 = 512 + math.cos(ang) * 80
        y1 = 104 + math.sin(ang) * 80
        x2 = 512 + math.cos(ang) * 102
        y2 = 104 + math.sin(ang) * 102
        line(x1, y1, x2, y2, 9, GOLD)

    # ---- sign band ---------------------------------------------------------
    rrect(232, 292, 792, 436, 30, NAVY)
    frame(232, 292, 792, 436, 7, INK)
    # marquee dots around the sign
    for dx in range(268, 770, 56):
        circle(dx, 308, 7, GOLD)
    text("IDEA DEPOT", 512, 324, 8, GOLD_L, tracking=1)
    text("PROMPTS - PLANS - DREAMS", 512, 392, 3, MINT, tracking=1)

    # ---- scalloped awning under the sign -----------------------------------
    for i, ax in enumerate(range(240, 785, 68)):
        col = CORAL if i % 2 == 0 else GOLD_L
        rect(ax, 448, ax + 68, 486, col)
        circle(ax + 34, 486, 34, col)
    line(240, 448, 784, 448, 7, INK)

    # ---- display windows ----------------------------------------------------
    def window(x0, x1):
        rrect(x0, 540, x1, 800, 26, GLASS)
        vgrad(x0 + 10, 550, x1 - 10, 790, (255, 228, 160), GLASS_D)
        rrect(x0, 540, x1, 800, 26, GLASS)  # keep corners warm
        vgrad(x0 + 10, 550, x1 - 10, 790, (255, 228, 160), GLASS_D)
        frame(x0, 540, x1, 800, 9, INK)
        line((x0 + x1) // 2, 545, (x0 + x1) // 2, 795, 7, INK)
        rect(x0 - 8, 800, x1 + 8, 820, TEAL_D)
        frame(x0 - 8, 800, x1 + 8, 820, 5, INK)

    window(252, 448)
    window(576, 772)
    # left window: thought bubble + mini bulbs for sale on a shelf
    thought_bubble(350, 622, 1.0, (255, 252, 240))
    text("IDEAS", 350, 606, 4, CORAL_D, tracking=1)
    rect(276, 742, 424, 754, NAVY)
    bulb(312, 700, 26, glow=False)
    bulb(388, 700, 26, glow=False)
    text("FRESH DAILY", 350, 764, 3, INK, tracking=0)
    # right window: gears + chat bubble (the AI at work)
    gear(662, 632, 44, TEAL_D, GLASS)
    gear(724, 690, 38, CORAL, GLASS)
    rrect(612, 724, 736, 772, 16, (255, 252, 240))
    poly([(648, 772), (676, 772), (656, 792)], (255, 252, 240))
    for i, dx in enumerate((640, 674, 708)):
        circle(dx, 748, 9, TEAL if i != 1 else CORAL)

    # ---- arched door with the robot shopkeeper ------------------------------
    dx0, dx1, dy0, dy1 = 452, 572, 596, 892
    rrect(dx0 - 14, dy0 - 14, dx1 + 14, dy1, 60, TEAL_D)
    rrect(dx0, dy0, dx1, dy1, 52, NAVY)
    frame(dx0, dy0, dx1, dy1, 7, INK)
    # door glass
    rrect(dx0 + 22, dy0 + 26, dx1 - 22, dy0 + 196, 40, (170, 225, 235))
    frame(dx0 + 22, dy0 + 26, dx1 - 22, dy0 + 196, 6, INK)
    # robot face behind the glass
    rrect(472, 648, 552, 724, 26, CREAM)
    frame(472, 648, 552, 724, 6, INK)
    line(512, 648, 512, 628, 7, INK)
    circle(512, 622, 10, CORAL)
    circle(494, 682, 11, INK)
    circle(530, 682, 11, INK)
    circle(497, 678, 4, CREAM)
    circle(533, 678, 4, CREAM)
    # smile
    for a in range(15, 166, 6):
        rad = math.radians(a)
        circle(512 + math.cos(rad) * 22, 694 + math.sin(rad) * 15, 4, CORAL_D)
    circle(478, 702, 8, PINK)
    circle(546, 702, 8, PINK)
    # door panels + knob
    frame(dx0 + 24, 812, dx1 - 24, 868, 6, TEAL)
    circle(dx1 - 30, 790, 11, GOLD)
    ring(dx1 - 30, 790, 11, 4, INK)
    text("OPEN", 512, 830, 3, GOLD_L, tracking=1)

    # ---- number plaque at the door ------------------------------------------
    rrect(596, 822, 700, 884, 14, CORAL)
    frame(596, 822, 700, 884, 6, INK)
    text("42", 648, 832, 7, CREAM, tracking=2)
    # (a hanging bulb used to sit by the left window; it read as clutter)

    # ---- pavement -------------------------------------------------------------
    rect(0, 892, W - 1, H - 1, PAVE)
    rect(0, 892, W - 1, 906, PAVE_D)
    for i, px_ in enumerate(range(-80, W + 80, 170)):
        line(px_, 1024, px_ + 60, 906, 6, PAVE_D)
    line(0, 956, W, 956, 6, PAVE_D)
    # planters with round shrubs flanking the shop
    for cx in (196, 828):
        poly([(cx - 52, 892), (cx + 52, 892), (cx + 40, 946), (cx - 40, 946)], CORAL_D)
        frame(cx - 52, 892, cx + 52, 900, 4, INK)
        circle(cx - 30, 866, 34, TEAL_D)
        circle(cx + 30, 866, 34, TEAL_D)
        circle(cx, 842, 40, TEAL)
        for fx, fy in ((cx - 26, 852), (cx + 18, 838), (cx + 34, 872), (cx - 8, 874)):
            circle(fx, fy, 8, PINK)
            circle(fx, fy, 3, GOLD)
    # welcome mat
    poly([(452, 946), (572, 946), (596, 992), (428, 992)], TEAL_D)
    text("WELCOME", 512, 958, 3, CREAM, tracking=1)


def save_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


if __name__ == "__main__":
    draw()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    size = save_png(out)
    print(f"wrote {out}: {W}x{H}, {size} bytes")
