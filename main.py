#!/usr/bin/env python3
"""The World in One Day - 3 December 2026.

Draws a 1024x1024 newspaper front page summing up the world news of
Thursday 3 December 2026, using only the Python standard library.
Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
Deterministic: no time, no randomness, no network.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)   # newsprint
CARD = (255, 253, 246)    # panel paper
INK = (22, 22, 22)
RED = (166, 30, 34)
NAVY = (24, 48, 88)
NAVY_D = (16, 34, 64)
GOLD = (198, 154, 60)
SKIN = (232, 195, 154)
HAIR = (228, 228, 222)
SUIT = (32, 32, 44)
SEA = (46, 110, 158)
SEA_D = (28, 76, 120)
SKY = (178, 214, 235)
SAND = (214, 178, 120)
LEAF = (46, 120, 70)
ORANGE = (224, 110, 40)
WHITE = (255, 255, 255)
GREY = (120, 120, 118)
DARK = (40, 40, 48)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 characters; '#' is on, '.' is off.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", "#    "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "#    "),
    "'": ("  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    "/": ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "(": ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ")": ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    "%": ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    "$": ("  #  ", " ####", "# # #", " ### ", "  # #", "#### ", "  #  "),
    "&": (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "*": ("     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "),
    "·": ("     ", "     ", " ### ", " ### ", " ### ", "     ", "     "),
}
# Aliases for characters that share a glyph.
FONT["’"] = FONT["'"]
FONT["—"] = FONT["-"]
FONT["–"] = FONT["-"]
FONT["•"] = FONT["·"]
FONT["×"] = FONT["X"]


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.buf[o] = c[0]
            self.buf[o + 1] = c[1]
            self.buf[o + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            o = self._off(x0, yy)
            self.buf[o:o + len(row)] = row

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            hw = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - hw, cy + dy, hw * 2 + 1, 1, c)

    def ring(self, cx, cy, r, t, c):
        for dy in range(-r, r + 1):
            hw = int(math.sqrt(max(0, r * r - dy * dy)))
            inner = int(math.sqrt(max(0, (r - t) * (r - t) - dy * dy))) if abs(dy) < r - t else 0
            self.fill_rect(cx - hw, cy + dy, hw - inner, 1, c)
            self.fill_rect(cx + inner + 1, cy + dy, hw - inner, 1, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, yy0 = pts[i]
                x1, yy1 = pts[(i + 1) % n]
                if (yy0 <= y < yy1) or (yy1 <= y < yy0):
                    t = (y - yy0) / (yy1 - yy0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                a = int(math.ceil(xs[i]))
                b = int(math.floor(xs[i + 1]))
                if b >= a:
                    self.fill_rect(a, y, b - a + 1, 1, c)

    def star(self, cx, cy, r_out, r_in, c, rot=-90.0):
        pts = []
        for i in range(10):
            ang = math.radians(rot + i * 36.0)
            r = r_out if i % 2 == 0 else r_in
            pts.append((int(cx + r * math.cos(ang)), int(cy + r * math.sin(ang))))
        self.poly(pts, c)

    # ---------------------------------------------------------------- text
    def text_w(self, s, scale):
        return sum((6 if ch != " " else 6) for ch in s) * scale - scale

    def draw_text(self, x, y, s, scale, c, align="left"):
        s = s.upper()
        if align == "center":
            x -= self.text_w(s, scale) // 2
        elif align == "right":
            x -= self.text_w(s, scale)
        cx = x
        for ch in s:
            rows = FONT.get(ch, FONT[" "])
            for r, row in enumerate(rows):
                for col, bit in enumerate(row):
                    if bit == "#":
                        self.fill_rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def wrap(self, s, maxw, scale):
        words = s.split()
        lines = []
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

# ------------------------------------------------------------ illustrations

def draw_buffett(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, NAVY)
    cx = x + w // 2
    # suit, shirt, tie
    cv.fill_rect(cx - 100, y + h - 82, 200, 82, SUIT)
    cv.poly([(cx - 12, y + h - 82), (cx + 12, y + h - 82), (cx, y + h - 38)], WHITE)
    cv.poly([(cx - 7, y + h - 78), (cx + 7, y + h - 78), (cx + 5, y + h - 52),
             (cx, y + h - 26), (cx - 5, y + h - 52)], RED)
    # head with grey hair crescent
    hy = y + 92
    cv.disc(cx, hy - 12, 56, HAIR)
    cv.disc(cx, hy, 56, SKIN)
    # glasses
    cv.ring(cx - 24, hy + 2, 15, 3, INK)
    cv.ring(cx + 24, hy + 2, 15, 3, INK)
    cv.fill_rect(cx - 10, hy + 1, 20, 2, INK)
    cv.line(cx - 39, hy, cx - 54, hy - 5, INK)
    cv.line(cx + 39, hy, cx + 54, hy - 5, INK)
    cv.fill_rect(cx - 28, hy, 7, 7, INK)
    cv.fill_rect(cx + 21, hy, 7, 7, INK)
    # nose and smile
    cv.fill_rect(cx - 2, hy + 12, 4, 12, (210, 170, 130))
    for dx, dy in ((0, 0), (0, 1)):
        cv.line(cx - 14 + dx, hy + 38 + dy, cx - 6 + dx, hy + 43 + dy, (150, 80, 70))
        cv.line(cx - 6 + dx, hy + 43 + dy, cx + 6 + dx, hy + 43 + dy, (150, 80, 70))
        cv.line(cx + 6 + dx, hy + 43 + dy, cx + 14 + dx, hy + 38 + dy, (150, 80, 70))
    # gold dollar coin
    cv.disc(x + w - 40, y + h - 40, 24, GOLD)
    cv.ring(x + w - 40, y + h - 40, 24, 3, (150, 110, 35))
    cv.draw_text(x + w - 40, y + h - 51, "$", 3, INK, align="center")


def draw_caine(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, DARK)
    # clapperboard
    bx, by = x + 30, y + 22
    cv.fill_rect(bx, by, 150, 16, WHITE)
    for i in range(5):
        sx = bx + i * 30
        cv.poly([(sx, by + 16), (sx + 15, by + 16), (sx + 30, by), (sx + 15, by)], INK)
    cv.fill_rect(bx, by + 16, 150, 54, (70, 70, 82))
    cv.fill_rect(bx + 10, by + 28, 90, 4, WHITE)
    cv.fill_rect(bx + 10, by + 42, 60, 4, WHITE)
    cv.fill_rect(bx + 10, by + 56, 110, 4, WHITE)
    # film strip
    fx, fy = x + 200, y + 26
    cv.fill_rect(fx, fy, 84, 58, (28, 28, 36))
    for i in range(4):
        cv.rect(fx + 6 + i * 20, fy + 16, 14, 26, WHITE, 2)
    for i in range(5):
        cv.fill_rect(fx + 4 + i * 17, fy + 4, 8, 6, WHITE)
        cv.fill_rect(fx + 4 + i * 17, fy + 48, 8, 6, WHITE)
    cv.star(x + w - 22, y + 20, 13, 5, GOLD)


def draw_flags(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (240, 232, 214))
    # China flag
    fx, fy = x + 16, y + 18
    cv.fill_rect(fx, fy, 118, 72, (222, 40, 30))
    cv.star(fx + 28, fy + 26, 14, 6, (255, 222, 60))
    for sx, sy in ((68, 14), (84, 24), (84, 44), (68, 54)):
        cv.star(fx + sx, fy + sy, 5, 2, (255, 222, 60))
    # North Korea flag
    gx, gy = x + 178, y + 18
    cv.fill_rect(gx, gy, 118, 72, (30, 70, 160))
    cv.fill_rect(gx, gy + 12, 118, 6, WHITE)
    cv.fill_rect(gx, gy + 54, 118, 6, WHITE)
    cv.fill_rect(gx, gy + 18, 118, 36, (220, 30, 40))
    cv.disc(gx + 40, gy + 36, 15, WHITE)
    cv.star(gx + 40, gy + 36, 11, 4, (220, 30, 40))


def draw_boat(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, SKY)
    cv.disc(x + w - 40, y + 18, 12, GOLD)
    cv.fill_rect(x, y + 54, w, h - 54, SEA)
    # waves
    for base in (y + 66, y + 92):
        prev = None
        for px in range(x + 8, x + w - 8, 6):
            py = base + int(4 * math.sin(px / 14.0))
            if prev is not None:
                cv.line(prev[0], prev[1], px, py, WHITE)
                cv.line(prev[0], prev[1] + 1, px, py + 1, WHITE)
            prev = (px, py)
    # boat
    cv.poly([(x + 70, y + 76), (x + 240, y + 76), (x + 220, y + 94), (x + 90, y + 94)],
            (120, 70, 40))
    cv.vline(x + 155, y + 30, 48, INK)
    cv.poly([(x + 158, y + 34), (x + 158, y + 72), (x + 202, y + 72)], WHITE)
    cv.poly([(x + 155, y + 30), (x + 172, y + 35), (x + 155, y + 40)], RED)
    # life ring
    cv.ring(x + 262, y + 88, 12, 4, ORANGE)


def draw_parliament(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (240, 225, 190))
    cx = x + w // 2
    # flag pole and flag
    cv.vline(cx, y + 6, 18, INK)
    cv.fill_rect(cx, y + 6, 34, 7, (255, 150, 40))
    cv.fill_rect(cx, y + 13, 34, 7, WHITE)
    cv.fill_rect(cx, y + 20, 34, 7, (20, 140, 70))
    cv.disc(cx + 17, y + 16, 3, NAVY)
    # dome and base
    cv.disc(cx, y + 62, 34, (190, 150, 100))
    cv.fill_rect(cx - 2, y + 20, 4, 10, (190, 150, 100))
    cv.fill_rect(x + 40, y + 62, 232, 36, (190, 150, 100))
    for i in range(5):
        cv.fill_rect(x + 56 + i * 44, y + 66, 10, 28, (250, 240, 220))
    cv.fill_rect(x + 30, y + 98, 252, 5, (170, 130, 85))
    # ballot box with check
    cv.fill_rect(x + 252, y + 66, 46, 32, (60, 60, 70))
    cv.fill_rect(x + 262, y + 62, 26, 4, WHITE)
    cv.line(x + 260, y + 84, x + 268, y + 92, (40, 180, 90))
    cv.line(x + 268, y + 92, x + 290, y + 72, (40, 180, 90))
    cv.line(x + 260, y + 85, x + 268, y + 93, (40, 180, 90))
    cv.line(x + 268, y + 93, x + 290, y + 73, (40, 180, 90))


def draw_island(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, SEA)
    cv.fill_rect(x, y + 78, w, h - 78, SEA_D)
    # island blob with beach
    cv.poly([(x + 56, y + 80), (x + 76, y + 52), (x + 108, y + 40), (x + 148, y + 44),
             (x + 178, y + 58), (x + 168, y + 80), (x + 118, y + 88), (x + 78, y + 86)], LEAF)
    cv.poly([(x + 60, y + 80), (x + 168, y + 80), (x + 118, y + 88), (x + 78, y + 86)], SAND)
    # palm
    cv.line(x + 118, y + 56, x + 118, y + 32, (110, 70, 30))
    for dx, dy in ((-22, -8), (-12, -16), (10, -16), (22, -8)):
        cv.line(x + 118, y + 32, x + 118 + dx, y + 32 + dy, LEAF)
    # ballot box with a red X
    cv.fill_rect(x + 218, y + 54, 62, 44, (60, 60, 70))
    cv.fill_rect(x + 230, y + 36, 38, 26, WHITE)
    cv.line(x + 234, y + 40, x + 264, y + 58, RED)
    cv.line(x + 264, y + 40, x + 234, y + 58, RED)
    cv.line(x + 235, y + 41, x + 265, y + 59, RED)
    cv.line(x + 265, y + 41, x + 235, y + 59, RED)


def draw_oil(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (250, 200, 130))
    cv.disc(x + w - 42, y + 24, 16, ORANGE)
    # derrick frame
    cv.line(x + 66, y + 96, x + 92, y + 28, INK)
    cv.line(x + 118, y + 96, x + 92, y + 28, INK)
    cv.line(x + 74, y + 74, x + 110, y + 74, INK)
    cv.line(x + 80, y + 52, x + 104, y + 52, INK)
    cv.fill_rect(x + 88, y + 22, 9, 8, INK)
    # tanker truck
    cv.fill_rect(x + 168, y + 70, 76, 26, (52, 52, 60))
    cv.fill_rect(x + 244, y + 58, 36, 38, (52, 52, 60))
    cv.fill_rect(x + 250, y + 62, 22, 14, SKY)
    cv.disc(x + 186, y + 98, 9, INK)
    cv.disc(x + 226, y + 98, 9, INK)
    cv.disc(x + 262, y + 98, 9, INK)
    cv.hline(x, y + 104, w, (120, 80, 40))


# ------------------------------------------------------------------- layout

def panel(cv, x, y, w, h, kicker, headline, deck, illu, hscale=3):
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, INK, 2)
    illu(cv, x + 2, y + 2, w - 4, 106)
    cv.draw_text(x + 12, y + 118, kicker, 2, RED)
    cv.draw_text(x + 12, y + 140, headline, hscale, INK)
    lines = cv.wrap(deck, w - 24, 2)
    yy = y + 140 + hscale * 7 + 6
    for ln in lines:
        cv.draw_text(x + 12, yy, ln, 2, INK)
        yy += 16


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.fill_rect(24, 18, 976, 6, RED)
    cv.draw_text(512, 34, "THE WORLD IN ONE DAY", 7, INK, align="center")
    cv.draw_text(512, 92, "THURSDAY 3 DECEMBER 2026", 4, RED, align="center")
    cv.fill_rect(24, 126, 976, 3, INK)

    # lead story: Buffett
    lx, ly, lw, lh = 24, 140, 976, 252
    cv.fill_rect(lx, ly, lw, lh, CARD)
    cv.rect(lx, ly, lw, lh, INK, 2)
    draw_buffett(cv, lx + 2, ly + 2, 304, lh - 4)
    tx = lx + 326
    cv.draw_text(tx, ly + 16, "OBITUARY · UNITED STATES", 2, RED)
    cv.draw_text(tx, ly + 40, "BUFFETT", 8, INK)
    cv.draw_text(tx, ly + 104, "1930 - 2026", 4, INK)
    cv.draw_text(tx, ly + 144, "ORACLE OF OMAHA DIES AT 96", 4, INK)
    body = "WORLD PAYS TRIBUTE TO THE LEGENDARY INVESTOR."
    for i, ln in enumerate(cv.wrap(body, 650, 3)):
        cv.draw_text(tx, ly + 184 + i * 26, ln, 3, INK)

    # six small panels
    pw, ph = 312, 224
    xs = (24, 356, 688)
    panel(cv, xs[0], 408, pw, ph, "CINEMA · BRITAIN", "CAINE 1933-2026",
          "TWO-TIME OSCAR WINNER DIES AT 93, AT HOME IN LONDON.", draw_caine, 3)
    panel(cv, xs[1], 408, pw, ph, "DIPLOMACY · ASIA", "XI MEETS KIM",
          "FIRST STATE VISIT TO BEIJING IN 15 YEARS.", draw_flags, 4)
    panel(cv, xs[2], 408, pw, ph, "DISASTER · WEST AFRICA", "224 DEAD AT SEA",
          "BOAT CAPSIZES OFF MAURITANIA; 224 DEAD, 171 SURVIVE.", draw_boat, 3)
    panel(cv, xs[0], 648, pw, ph, "POLITICS · INDIA", "INDIA VOTES",
          "LOK SABHA PASSED IT 363-166; RAJYA SABHA VOTES TODAY.", draw_parliament, 4)
    panel(cv, xs[1], 648, pw, ph, "PACIFIC · PAPUA N.G.", "PNG SAYS NO",
          "PARLIAMENT REJECTS BOUGAINVILLE INDEPENDENCE, 81-25.", draw_island, 4)
    panel(cv, xs[2], 648, pw, ph, "ENERGY · KENYA", "KENYA PUMPS OIL",
          "FIRST COMMERCIAL CRUDE FLOWS IN TURKANA; 20,000 BARRELS A DAY.",
          draw_oil, 3)

    # markets strip
    cv.fill_rect(24, 888, 976, 72, NAVY)
    cv.draw_text(512, 898, "MARKETS · BITCOIN BELOW $60,000 · BRENT ABOVE $95",
                 3, WHITE, align="center")
    cv.draw_text(512, 928, "GOLD $3,690 · ALSO: LOUD BOOM, SMOKE IN CENTRAL RIYADH",
                 3, WHITE, align="center")

    # footer
    cv.draw_text(512, 974, "DRAWN FROM THE DAY'S REPORTING · THURSDAY 3 DECEMBER 2026",
                 2, GREY, align="center")
    return cv


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"), build())


if __name__ == "__main__":
    main()
