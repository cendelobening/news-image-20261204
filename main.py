#!/usr/bin/env python3
"""news-image-20261204 -- Sum up Friday 4 December 2026 in one image.

Pure standard library. Draws a newspaper front page (1024x1024 PNG) with
a vector canvas, a built-in 5x7 bitmap font and a hand-rolled PNG encoder.
Deterministic: no time, no randomness, no network. Output: /output/entry.png
"""
import os
import struct
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
PAPER   = (247, 243, 232)
INK     = (20, 20, 24)
NAVY    = (18, 33, 61)
NAVY_LT = (30, 52, 92)
GOLD    = (201, 162, 39)
RED     = (178, 34, 34)
RED_DK  = (139, 0, 0)
CREAM   = (255, 250, 235)
SKY     = (176, 214, 240)
SKY_DK  = (96, 149, 196)
GREEN   = (34, 120, 66)
GREEN_DK= (18, 84, 44)
GREY    = (120, 120, 124)
GREY_LT = (225, 222, 212)
WHITE   = (255, 255, 255)
BLACK   = (0, 0, 0)
TAN     = (214, 178, 120)
BROWN   = (122, 84, 40)
YELLOW  = (240, 200, 60)
ORANGE  = (224, 122, 40)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 characters, '#' = ink.
FONT = {
    "A": ("01110","10001","10001","11111","10001","10001","10001"),
    "B": ("11110","10001","10001","11110","10001","10001","11110"),
    "C": ("01111","10000","10000","10000","10000","10000","01111"),
    "D": ("11110","10001","10001","10001","10001","10001","11110"),
    "E": ("11111","10000","10000","11110","10000","10000","11111"),
    "F": ("11111","10000","10000","11110","10000","10000","10000"),
    "G": ("01111","10000","10000","10111","10001","10001","01110"),
    "H": ("10001","10001","10001","11111","10001","10001","10001"),
    "I": ("11111","00100","00100","00100","00100","00100","11111"),
    "J": ("00111","00010","00010","00010","00010","10010","01100"),
    "K": ("10001","10010","10100","11000","10100","10010","10001"),
    "L": ("10000","10000","10000","10000","10000","10000","11111"),
    "M": ("10001","11011","10101","10101","10001","10001","10001"),
    "N": ("10001","11001","11001","10101","10011","10011","10001"),
    "O": ("01110","10001","10001","10001","10001","10001","01110"),
    "P": ("11110","10001","10001","11110","10000","10000","10000"),
    "Q": ("01110","10001","10001","10001","10101","10010","01101"),
    "R": ("11110","10001","10001","11110","10100","10010","10001"),
    "S": ("01111","10000","10000","01110","00001","00001","11110"),
    "T": ("11111","00100","00100","00100","00100","00100","00100"),
    "U": ("10001","10001","10001","10001","10001","10001","01110"),
    "V": ("10001","10001","10001","10001","10001","01010","00100"),
    "W": ("10001","10001","10001","10101","10101","11011","10001"),
    "X": ("10001","10001","01010","00100","01010","10001","10001"),
    "Y": ("10001","10001","01010","00100","00100","00100","00100"),
    "Z": ("11111","00001","00010","00100","01000","10000","11111"),
    "0": ("01110","10011","10101","11001","10001","10001","01110"),
    "1": ("00100","01100","00100","00100","00100","00100","01110"),
    "2": ("01110","10001","00001","00010","00100","01000","11111"),
    "3": ("11110","00001","00001","01110","00001","00001","11110"),
    "4": ("00010","00110","01010","10010","11111","00010","00010"),
    "5": ("11111","10000","11110","00001","00001","10001","01110"),
    "6": ("01110","10000","10000","11110","10001","10001","01110"),
    "7": ("11111","00001","00010","00010","00100","00100","00100"),
    "8": ("01110","10001","10001","01110","10001","10001","01110"),
    "9": ("01110","10001","10001","01111","00001","00001","01110"),
    " ": ("00000","00000","00000","00000","00000","00000","00000"),
    ".": ("00000","00000","00000","00000","00000","01100","01100"),
    ",": ("00000","00000","00000","00000","01100","01100","01000"),
    ":": ("00000","01100","01100","00000","01100","01100","00000"),
    ";": ("00000","01100","01100","00000","01100","01100","01000"),
    "!": ("00100","00100","00100","00100","00100","00000","00100"),
    "?": ("01110","10001","00001","00010","00100","00000","00100"),
    "'": ("00100","00100","01000","00000","00000","00000","00000"),
    "-": ("00000","00000","00000","01110","00000","00000","00000"),
    "(": ("00011","00100","01000","01000","01000","00100","00011"),
    ")": ("11000","00100","00010","00010","00010","00100","11000"),
    "/": ("00001","00001","00010","00100","01000","10000","10000"),
    "&": ("01110","10001","10010","01000","10101","10010","01101"),
    "%": ("10001","10010","00010","00100","01000","01001","10001"),
    "+": ("00000","00100","00100","01110","00100","00100","00000"),
    "=": ("00000","00000","11111","00000","11111","00000","00000"),
    '"': ("01010","01010","01010","00000","00000","00000","00000"),
    "$": ("00100","01111","10100","01110","00101","11110","00100"),
    "*": ("00000","10101","01110","10101","00000","00000","00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i+3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(-(t // 2), t // 2 + 1):
                for b in range(-(t // 2), t // 2 + 1):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy; x0 += sx
            if e2 < dx:
                err += dx; y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, c)

    # ------------------------------------------------------------ text
    def text(self, x, y, s, scale, c):
        """Draw uppercase text; returns width in px."""
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "1":
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, y, s, scale, c, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        w = self.text_w(s, scale)
        self.text((x0 + x1 - w) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Word-wrap into lines that fit max_w px. Returns list of lines."""
        words, lines, cur = s.upper().split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

# ---------------------------------------------------------------- scenes
def panel_frame(cv, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 3, INK)
    cv.rect(x, y + h - 3, w, 3, INK)
    cv.rect(x, y, 3, h, INK)
    cv.rect(x + w - 3, y, 3, h, INK)

def caption(cv, x, y, w, h, tag, title, sub):
    """Caption bar at the bottom of a panel."""
    cv.rect(x, y, w, h, NAVY)
    pad = 14
    cv.rect(x + pad, y + 10, 8, 8, GOLD)
    cv.text(x + pad + 16, y + 8, tag, 2, GOLD)
    lines = cv.wrap(title, 3, w - 2 * pad)
    ty = y + 34
    for ln in lines:
        cv.text(x + pad, ty, ln, 3, WHITE)
        ty += 24
    sy = ty + 4
    for ln in cv.wrap(sub, 2, w - 2 * pad):
        cv.text(x + pad, sy, ln, 2, (200, 210, 225))
        sy += 17

def scene_huang(cv, x, y, w, h):
    """US Senate hearing: Capitol dome, desk, microphones, witness."""
    cv.rect(x, y, w, h, NAVY_LT)
    # stars strip
    for i in range(14):
        sx = x + 30 + i * 66
        cv.circle(sx, y + 22, 3, GOLD)
    # Capitol dome, left: white silhouette, dome on a colonnaded base
    dx, dy = x + 130, y + h - 96
    cv.rect(dx - 64, dy - 58, 128, 58, WHITE)          # base
    cv.rect(dx - 80, dy - 6, 160, 6, WHITE)            # plinth
    for cx in range(dx - 56, dx + 57, 18):
        cv.rect(cx, dy - 52, 6, 52, NAVY_LT)           # columns
    cv.ellipse(dx, dy - 58, 52, 34, WHITE)             # dome
    cv.rect(dx - 4, dy - 100, 8, 10, GOLD)
    cv.rect(dx - 2, dy - 112, 4, 12, GOLD)
    # hearing desk
    cv.rect(x + 330, y + h - 100, w - 360, 62, (96, 58, 32))
    cv.rect(x + 330, y + h - 100, w - 360, 10, (150, 100, 55))
    # witness: suited figure behind desk, head clear of the desk top.
    # Draw the suit first, then the head on top of it.
    wx = x + 640
    cv.poly([(wx - 58, y + h - 100), (wx + 58, y + h - 100),
             (wx + 36, y + h - 176), (wx - 36, y + h - 176)], INK)  # suit
    cv.poly([(wx - 11, y + h - 176), (wx + 11, y + h - 176),
             (wx, y + h - 100)], WHITE)                   # shirt
    cv.poly([(wx - 6, y + h - 172), (wx + 6, y + h - 172),
             (wx, y + h - 102)], RED)                     # tie
    cv.circle(wx, y + h - 142, 30, (232, 190, 150))    # head
    cv.ellipse(wx, y + h - 162, 30, 13, (40, 40, 44))  # hair
    # microphones
    for mx in (x + 470, x + 560, x + 760, x + 850):
        cv.line(mx, y + h - 100, mx, y + h - 152, INK, 4)
        cv.circle(mx, y + h - 158, 10, INK)
    # name plate on desk
    cv.rect(x + 560, y + h - 92, 180, 30, GOLD)
    cv.text(x + 572, y + h - 84, "J. HUANG", 2, INK)
    # green chip badge floating right
    cv.rect(x + w - 130, y + 30, 92, 92, GREEN)
    cv.rect(x + w - 116, y + 44, 64, 64, (16, 60, 36))
    cv.text(x + w - 108, y + 62, "AI", 4, WHITE)
    for k in range(4):
        cv.rect(x + w - 130, y + 48 + k * 20, 10, 8, GOLD)
        cv.rect(x + w - 48, y + 48 + k * 20, 10, 8, GOLD)

def scene_kim(cv, x, y, w, h):
    """Armoured train arriving in Beijing; red, gold star, Great Wall."""
    cv.rect(x, y, w, h, RED_DK)
    # gold star top-left, clear of the train
    sx, sy = x + 48, y + 46
    cv.poly([(sx, sy - 26), (sx + 8, sy - 8), (sx + 27, sy - 8),
             (sx + 12, sy + 5), (sx + 17, sy + 24), (sx, sy + 12),
             (sx - 17, sy + 24), (sx - 12, sy + 5), (sx - 27, sy - 8),
             (sx - 8, sy - 8)], GOLD)
    # Great Wall silhouette along the very bottom of the scene
    wy = y + h - 6
    cv.rect(x, wy - 8, w, 8, (120, 40, 40))
    for i, wx in enumerate(range(x + 14, x + w - 40, 52)):
        hh = 22 if i % 2 == 0 else 14
        cv.rect(wx, wy - 8 - hh, 34, hh, (120, 40, 40))
    # armoured train, riding above the wall (shifted right, clear of star)
    ty = y + h - 62
    cv.rect(x + 80, ty - 40, 130, 40, (24, 90, 48))   # locomotive
    cv.rect(x + 80, ty - 40, 130, 9, (16, 60, 34))
    cv.rect(x + 220, ty - 34, 110, 34, (30, 104, 56))  # car 1
    cv.rect(x + 340, ty - 34, 110, 34, (30, 104, 56))  # car 2
    for wx in range(x + 96, x + 440, 34):
        cv.rect(wx, ty - 30, 20, 14, GOLD)
    cv.rect(x + 70, ty - 8, 390, 8, INK)
    for wx in range(x + 102, x + 452, 56):
        cv.circle(wx, ty + 2, 10, INK)
        cv.circle(wx, ty + 2, 4, GREY)
    # track
    cv.rect(x, ty + 12, w, 4, INK)
    # small flag decal on the locomotive
    cv.rect(x + 86, ty - 36, 24, 13, RED)
    cv.circle(x + 96, ty - 29, 4, GOLD)

def scene_tsmc(cv, x, y, w, h):
    """Chip fab in the Arizona desert; big AI chip; US flag stripes."""
    cv.rect(x, y, w, h, SKY)
    # sun
    cv.circle(x + 250, y + 24, 16, YELLOW)
    # desert ground and mesas
    cv.rect(x, y + h - 30, w, 30, TAN)
    cv.poly([(x, y + h - 30), (x + 70, y + h - 62), (x + 150, y + h - 30)],
            (190, 150, 96))
    cv.poly([(x + w - 170, y + h - 30), (x + w - 90, y + h - 66),
             (x + w - 10, y + h - 30)], (190, 150, 96))
    # fab building
    fx = x + 30
    cv.rect(fx, y + 44, 200, h - 74, WHITE)
    cv.rect(fx, y + 44, 200, 12, NAVY)
    for r in range(2):
        for c in range(5):
            cv.rect(fx + 14 + c * 37, y + 66 + r * 20, 25, 13, SKY_DK)
    cv.rect(fx + 62, y + h - 52, 76, 22, NAVY)
    # big chip centre-right, kept clear of the building and the ground
    cx, cy = x + w - 118, y + 58
    cv.rect(cx - 46, cy - 46, 92, 92, INK)
    for k in range(4):
        cv.rect(cx - 58, cy - 36 + k * 20, 12, 9, GOLD)
        cv.rect(cx + 46, cy - 36 + k * 20, 12, 9, GOLD)
        cv.rect(cx - 36 + k * 20, cy - 58, 9, 12, GOLD)
        cv.rect(cx - 36 + k * 20, cy + 46, 9, 12, GOLD)
    cv.rect(cx - 32, cy - 32, 64, 64, GREEN)
    cv.text(cx - 20, cy - 11, "AI", 4, WHITE)
    cv.text(cx - 30, cy + 16, "CHIP", 2, WHITE)
    # small US flag on a pole beside the fab
    cv.line(x + 256, y + 14, x + 256, y + 52, INK, 3)
    for i in range(7):
        cv.rect(x + 256, y + 14 + i * 4, 40, 2,
                RED if i % 2 == 0 else WHITE)
    cv.rect(x + 256, y + 14, 16, 12, NAVY)

def scene_apple(cv, x, y, w, h):
    """Red apple with leaf; gold '17' winners badge."""
    cv.rect(x, y, w, h, CREAM)
    # confetti
    for (cx, cy, c) in [(x + 40, y + 30, RED), (x + 90, y + 60, GOLD),
                        (x + w - 50, y + 26, GREEN), (x + w - 90, y + 70, SKY_DK),
                        (x + 46, y + h - 60, ORANGE), (x + w - 44, y + h - 52, RED)]:
        cv.rect(cx, cy, 12, 12, c)
    # apple body: two overlapping circles + top notch
    ax, ay = x + 140, y + 40
    cv.circle(ax - 26, ay + 24, 34, RED)
    cv.circle(ax + 26, ay + 24, 34, RED)
    cv.circle(ax, ay + 42, 30, RED)
    cv.rect(ax - 5, ay - 20, 10, 26, BROWN)
    cv.ellipse(ax + 30, ay - 16, 26, 10, GREEN)
    cv.circle(ax - 14, ay + 12, 10, (255, 120, 120))  # shine
    # gold badge with 17
    bx, by = x + w - 106, y + 52
    cv.circle(bx, by, 44, GOLD)
    cv.circle(bx, by, 37, WHITE)
    cv.text(bx - 22, by - 16, "17", 5, RED_DK)
    cv.text(bx - 31, by + 20, "WINNERS", 1, INK)

def scene_mercosur(cv, x, y, w, h):
    """South America map + summit table with four flags."""
    cv.rect(x, y, w, h, (214, 232, 200))
    # map of South America (stylised polygon, wide top tapering south)
    mx, my = x + 30, y + 10
    cv.poly([(mx + 46, my), (mx + 104, my + 4), (mx + 126, my + 30),
             (mx + 116, my + 66), (mx + 88, my + 100), (mx + 64, my + 122),
             (mx + 48, my + 106), (mx + 30, my + 76), (mx + 14, my + 44),
             (mx + 24, my + 14)], TAN)
    cv.circle(mx + 70, my + 62, 7, RED)  # Montevideo marker
    cv.text(mx + 84, my + 56, "MONTEVIDEO", 2, INK)
    # summit table
    tx = x + w - 210
    cv.rect(tx, y + 40, 180, 16, BROWN)
    cv.rect(tx + 8, y + 56, 10, 66, BROWN)
    cv.rect(tx + 162, y + 56, 10, 66, BROWN)
    # four flags on the table: Brazil, Argentina, Uruguay, Paraguay
    flags = [(tx + 22, GREEN, YELLOW), (tx + 62, SKY, WHITE),
             (tx + 102, WHITE, (40, 90, 160)), (tx + 142, RED, (40, 90, 160))]
    for fx, c1, c2 in flags:
        cv.line(fx + 8, y + 40, fx + 8, y + 8, INK, 2)
        cv.rect(fx, y + 8, 26, 16, c1)
        cv.rect(fx, y + 16, 26, 8, c2)

# ---------------------------------------------------------------- PNG out
def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)

# ---------------------------------------------------------------- layout
def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead
    cv.rect(0, 0, W, 152, NAVY)
    cv.rect(0, 152, W, 4, GOLD)
    cv.text_center(16, "THE WORLD IN ONE PICTURE", 2, GOLD)
    cv.text_center(48, "FRIDAY, 4 DECEMBER 2026", 6, WHITE)
    cv.rect(232, 116, 560, 3, GOLD)
    cv.text_center(126, "FIVE STORIES THAT DEFINED THE DAY", 2, (200, 210, 225))

    # ---- hero panel: Huang / Senate
    hx, hy, hw, hh = 24, 168, 976, 296
    panel_frame(cv, hx, hy, hw, hh)
    scene_huang(cv, hx + 3, hy + 3, hw - 6, 186)
    caption(cv, hx + 3, hy + 189, hw - 6, 104, "WASHINGTON - TOP STORY",
            "HUANG GRILLED BY U.S. SENATE",
            "NVIDIA CHIEF FACES SENATORS OVER AI AND CHINA TIES")

    # ---- row 1
    y1, ph = 480, 232
    panel_frame(cv, 24, y1, 476, ph)
    scene_kim(cv, 27, y1 + 3, 470, 118)
    caption(cv, 27, y1 + 121, 470, 108, "BEIJING",
            "KIM ARRIVES IN BEIJING",
            "FIRST STATE VISIT, BY ARMOURED TRAIN")
    panel_frame(cv, 524, y1, 476, ph)
    scene_tsmc(cv, 527, y1 + 3, 470, 118)
    caption(cv, 527, y1 + 121, 470, 108, "ARIZONA, USA",
            "TRUMP AT TSMC GROUNDBREAKING",
            "NEW CHIP PLANT BREAKS GROUND")

    # ---- row 2
    y2 = 728
    panel_frame(cv, 24, y2, 476, ph)
    scene_apple(cv, 27, y2 + 3, 470, 118)
    caption(cv, 27, y2 + 121, 470, 108, "CUPERTINO",
            "APPLE NAMES 2026 APP STORE AWARDS",
            "17 APPS AND GAMES HONOURED")
    panel_frame(cv, 524, y2, 476, ph)
    scene_mercosur(cv, 527, y2 + 3, 470, 118)
    caption(cv, 527, y2 + 121, 470, 108, "MONTEVIDEO",
            "MERCOSUR SUMMIT OPENS",
            "SOUTH AMERICAN LEADERS MEET")

    # ---- footer
    cv.text_center(976, "SOURCES: REUTERS - WMO - AP - DRAWN ENTIRELY IN CODE",
                   2, GREY)

    os.makedirs("/output", exist_ok=True)
    write_png(cv, OUT)

if __name__ == "__main__":
    build()
    print("wrote", OUT)
