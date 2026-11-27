#!/usr/bin/env python3
"""Friday 27 November 2026 — the world in one image.

Draws a newspaper front page and writes /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png, or $ENTRY_OUTPUT directly).

Standard library only: a hand-built 5x7 bitmap font, a manual RGB
pixel buffer, and a PNG encoder built on struct + zlib. No Pillow,
no numpy, no network, no clock, no randomness, no external files:
two runs write byte-identical PNGs.

Layout: masthead, full-width lead story with scene art, a 2x2 story
grid with small scene art, a ticker strip, and a footer.
"""
import math
import os
import struct
import sys
import zlib

OUTPUT_PATH = os.environ.get(
    "ENTRY_OUTPUT",
    os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                 "entry.png"))

W = H = 1024
MARGIN = 34
PAPER = (246, 241, 229)
INK = (22, 22, 28)
NAVY = (24, 42, 78)
RED = (178, 34, 28)
GOLD = (197, 148, 44)
TEAL = (18, 110, 105)
GREY = (88, 84, 76)
LIGHT = (233, 226, 210)
ORANGE = (224, 110, 30)
DARKBAND = (26, 32, 54)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, written from scratch. Each glyph is 7 rows; each
# row is a 5-bit integer, bit 4 = leftmost pixel. A character cell is
# 6 units wide (5 + 1 gap). Lowercase p, q, y, g, j use the bottom
# row as a descender.
FONT = {
    " ": (0, 0, 0, 0, 0, 0, 0),
    "!": (4, 4, 4, 4, 4, 0, 4),
    '"': (10, 10, 10, 0, 0, 0, 0),
    "#": (10, 10, 31, 10, 31, 10, 10),
    "$": (4, 15, 21, 14, 9, 30, 4),
    "%": (25, 26, 2, 4, 8, 11, 19),
    "&": (14, 17, 17, 10, 20, 18, 13),
    "'": (4, 4, 8, 0, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "*": (0, 10, 4, 31, 4, 10, 0),
    "+": (0, 4, 4, 31, 4, 4, 0),
    ",": (0, 0, 0, 0, 4, 4, 8),
    "-": (0, 0, 0, 31, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 12, 12),
    "/": (1, 2, 2, 4, 4, 8, 16),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31),
    "3": (14, 17, 1, 6, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 2, 4, 4, 4),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 6),
    ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 12, 8),
    "<": (2, 4, 8, 16, 8, 4, 2),
    "=": (0, 0, 31, 0, 31, 0, 0),
    ">": (8, 4, 2, 1, 2, 4, 8),
    "?": (14, 17, 1, 2, 4, 0, 4),
    "@": (14, 17, 23, 21, 21, 17, 14),
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 14),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 6),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 25, 21, 19, 19, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "[": (14, 8, 8, 8, 8, 8, 14),
    "\\": (16, 16, 8, 8, 4, 4, 2),
    "]": (14, 2, 2, 2, 2, 2, 14),
    "^": (4, 10, 17, 0, 0, 0, 0),
    "_": (0, 0, 0, 0, 0, 0, 31),
    "`": (4, 4, 2, 0, 0, 0, 0),
    "a": (0, 0, 15, 1, 15, 17, 15),
    "b": (16, 16, 30, 17, 17, 17, 30),
    "c": (0, 0, 14, 16, 16, 17, 14),
    "d": (1, 1, 15, 17, 17, 17, 15),
    "e": (0, 0, 14, 17, 31, 16, 14),
    "f": (6, 9, 8, 30, 8, 8, 8),
    "g": (0, 15, 17, 17, 15, 1, 14),
    "h": (16, 16, 30, 17, 17, 17, 17),
    "i": (4, 0, 12, 4, 4, 4, 14),
    "j": (2, 0, 12, 2, 2, 18, 6),
    "k": (16, 16, 18, 20, 24, 20, 18),
    "l": (12, 4, 4, 4, 4, 4, 14),
    "m": (0, 0, 26, 21, 21, 21, 21),
    "n": (0, 0, 30, 17, 17, 17, 17),
    "o": (0, 0, 14, 17, 17, 17, 14),
    "p": (0, 0, 30, 17, 17, 30, 16),
    "q": (0, 0, 15, 17, 17, 15, 1),
    "r": (0, 0, 19, 25, 16, 16, 16),
    "s": (0, 0, 15, 16, 14, 1, 30),
    "t": (8, 8, 30, 8, 8, 8, 6),
    "u": (0, 0, 17, 17, 17, 19, 13),
    "v": (0, 0, 17, 17, 17, 10, 4),
    "w": (0, 0, 17, 21, 21, 21, 10),
    "x": (0, 0, 17, 10, 4, 10, 17),
    "y": (0, 0, 17, 17, 17, 14, 4),
    "z": (0, 0, 31, 2, 4, 8, 31),
    "{": (6, 4, 4, 12, 4, 4, 6),
    "|": (4, 4, 4, 4, 4, 4, 4),
    "}": (12, 2, 2, 6, 2, 2, 12),
    "~": (0, 0, 13, 21, 0, 0, 0),
    "\u2022": (0, 4, 14, 14, 14, 4, 0),   # bullet
    "\u00b7": (0, 0, 0, 12, 12, 0, 0),   # middle dot
    "\u2013": (0, 0, 0, 31, 0, 0, 0),   # en dash
    "\u2014": (0, 0, 0, 31, 0, 0, 0),   # em dash
    "\u2018": (8, 8, 4, 0, 0, 0, 0),   # left single quote
    "\u2019": (4, 4, 2, 0, 0, 0, 0),   # right single quote
    "\u201c": (10, 10, 10, 0, 0, 0, 0),  # left double quote
    "\u201d": (10, 10, 10, 0, 0, 0, 0),  # right double quote
    "\u00d7": (0, 17, 10, 4, 10, 17, 0),  # multiplication sign
}
BLANK = (0, 0, 0, 0, 0, 0, 0)

# ---------------------------------------------------------------- canvas


class Canvas:
    """RGB pixel buffer with primitive drawing."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def _clip(self, x, y, w, h):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        return x0, y0, max(x1 - x0, 0), max(y1 - y0, 0)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x, y, w, h = self._clip(x, y, w, h)
        if w <= 0 or h <= 0:
            return
        row = bytes(color) * w
        stride = self.w * 3
        for yy in range(y, y + h):
            i = yy * stride + x * 3
            self.buf[i:i + w * 3] = row

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = math.isqrt(r * r - dy * dy)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def circle(self, cx, cy, r, color):
        x, y, d = 0, r, 3 - 2 * r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.set(px, py, color)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def fill_polygon(self, pts, color):
        """Scanline fill for a simple polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        ymin, ymax = min(ys), max(ys)
        n = len(pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(round(xs[i]))
                xb = int(round(xs[i + 1]))
                self.fill_rect(xa, y, xb - xa + 1, 1, color)

    def star(self, cx, cy, r_out, color):
        """Five-pointed star, point up."""
        pts = []
        for i in range(10):
            r = r_out if i % 2 == 0 else r_out * 0.45
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + int(round(r * math.cos(a))),
                        cy + int(round(r * math.sin(a)))))
        self.fill_polygon(pts, color)

    # ---- text ----
    def draw_char(self, x, y, ch, scale, color, bold=False):
        glyph = FONT.get(ch, BLANK)
        offsets = (0, 1) if bold and scale >= 2 else (0,)
        for ox in offsets:
            for row in range(7):
                bits = glyph[row]
                if not bits:
                    continue
                for col in range(5):
                    if bits >> (4 - col) & 1:
                        self.fill_rect(x + ox + col * scale,
                                       y + row * scale,
                                       scale, scale, color)

    def text_width(self, s, scale):
        if not s:
            return 0
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, color, bold=False):
        for ch in s:
            self.draw_char(x, y, ch, scale, color, bold)
            x += 6 * scale
        return x

    def text_centered(self, cx, y, s, scale, color, bold=False):
        self.text(cx - self.text_width(s, scale) // 2, y, s, scale,
                  color, bold)

    def wrap(self, text, max_w, scale):
        """Greedy word wrap; returns a list of lines fitting max_w."""
        lines = []
        for para in text.split("\n"):
            words = para.split()
            if not words:
                lines.append("")
                continue
            cur = words[0]
            for word in words[1:]:
                trial = cur + " " + word
                if self.text_width(trial, scale) <= max_w:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = word
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- PNG

def _chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def encode_png(w, h, buf):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))


# ---------------------------------------------------------------- scene art

def art_gulf(cv, x, y, w, h):
    """Gulf at dusk: dark sky, moon, refinery towers with flames,
    storage tanks, sea, drone silhouette."""
    cv.fill_rect(x, y, w, h, DARKBAND)
    for i in range(40):
        yy = y + i
        cv.hline(x, yy, w, (26 + i, 32 + i // 2, 54 + i // 3))
    cv.fill_circle(x + w - 52, y + 36, 18, (240, 230, 190))
    base = y + h - 26
    for tx, th in ((x + 18, 74), (x + 52, 96), (x + 92, 66)):
        cv.fill_rect(tx, base - th, 22, th, (12, 16, 30))
        cv.fill_rect(tx + 4, base - th - 12, 14, 12, (12, 16, 30))
        fx = tx + 11
        cv.fill_polygon([(fx - 9, base - th - 12), (fx, base - th - 34),
                         (fx + 9, base - th - 12)], ORANGE)
        cv.fill_polygon([(fx - 5, base - th - 12), (fx, base - th - 26),
                         (fx + 5, base - th - 12)], (250, 200, 60))
    for tx in (x + 140, x + 178):
        cv.fill_circle(tx + 17, base - 28, 17, (40, 48, 74))
        cv.fill_rect(tx, base - 28, 34, 28, (40, 48, 74))
    cv.fill_rect(x, base, w, h - (base - y), (14, 44, 66))
    for wy in (base + 8, base + 16):
        for sx in range(0, w, 46):
            cv.hline(x + sx, wy, 34, (90, 140, 170))
    dx, dy = x + w - 130, y + 78
    cv.circle(dx, dy, 8, (220, 220, 220))
    cv.circle(dx + 52, dy, 8, (220, 220, 220))
    cv.fill_rect(dx, dy - 3, 52, 6, (220, 220, 220))
    cv.fill_rect(dx + 22, dy - 2, 8, 14, (220, 220, 220))
    cv.text(x + 12, y + 10, "THE GULF", 2, (200, 205, 220),
            bold=True)


def art_eu(cv, x, y, w, h):
    """EU flag: blue field, ring of twelve gold stars."""
    cv.fill_rect(x, y, w, h, (30, 48, 96))
    cx, cy = x + w // 2, y + h // 2 - 6
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx = cx + int(62 * math.cos(a))
        sy = cy + int(62 * math.sin(a))
        cv.star(sx, sy, 9, (250, 204, 0))
    cv.text(x + 10, y + h - 22, "BRUSSELS", 2, (200, 205, 220),
            bold=True)


def art_nz(cv, x, y, w, h):
    """Parliament split: 65 blue vs 65 green, one seat short."""
    cv.fill_rect(x, y, w, h, (232, 222, 196))
    cv.text(x + 14, y + 10, "ONE SEAT", 2, INK, bold=True)
    cv.text(x + 14, y + 28, "SHORT", 2, INK, bold=True)
    bx, by, bw, bh = x + 14, y + h // 2 - 8, w - 28, 34
    cv.fill_rect(bx, by, bw // 2, bh, NAVY)
    cv.fill_rect(bx + bw // 2, by, bw - bw // 2, bh, TEAL)
    cv.text(bx + 8, by + 8, "65", 3, (255, 255, 255), bold=True)
    cv.text(bx + bw - 40, by + 8, "65", 3, (255, 255, 255), bold=True)


def art_usa(cv, x, y, w, h):
    """Thanksgiving storm: grey cloud, gold lightning, rain."""
    cv.fill_rect(x, y, w, h, (52, 68, 92))
    cx, cy = x + w // 2, y + 62
    for ox, oy, r in ((-38, 6, 26), (0, -6, 32), (38, 6, 26),
                      (-16, 12, 24), (18, 12, 24)):
        cv.fill_circle(cx + ox, cy + oy, r, (210, 214, 220))
    cv.fill_polygon([(cx + 8, cy + 26), (cx - 6, cy + 62),
                     (cx + 4, cy + 62), (cx - 8, cy + 92),
                     (cx + 16, cy + 52), (cx + 6, cy + 52)],
                    (250, 204, 0))
    for rx in range(0, w, 26):
        cv.line(x + rx, y + h - 34, x + rx - 6, y + h - 18,
                (150, 180, 210))
    cv.text(x + 10, y + 8, "THANKSGIVING", 2, (220, 225, 235),
            bold=True)


def art_ukr(cv, x, y, w, h):
    """Power pylon at night, warning triangle, sparks."""
    cv.fill_rect(x, y, w, h, (18, 24, 44))
    px = x + w // 2
    cv.line(px - 26, y + h - 14, px - 8, y + 26, (200, 200, 210))
    cv.line(px + 26, y + h - 14, px + 8, y + 26, (200, 200, 210))
    cv.line(px - 8, y + 26, px + 8, y + 26, (200, 200, 210))
    cv.line(px - 34, y + 44, px + 34, y + 44, (200, 200, 210))
    cv.line(px - 26, y + 70, px + 26, y + 70, (200, 200, 210))
    tx, ty = x + w - 62, y + 14
    cv.fill_polygon([(tx, ty + 34), (tx + 20, ty), (tx + 40, ty + 34)],
                    (250, 204, 0))
    cv.text(tx + 14, ty + 12, "!", 3, (18, 24, 44), bold=True)
    for sx, sy in ((x + 20, y + 30), (x + 44, y + 52), (x + 30, y + 80)):
        cv.line(sx - 6, sy, sx + 6, sy, (250, 204, 0))
        cv.line(sx, sy - 6, sx, sy + 6, (250, 204, 0))
    cv.text(x + 10, y + h - 22, "KYIV", 2, (200, 205, 220), bold=True)


# ---------------------------------------------------------------- layout

def draw_panel(cv, x, y, width, kicker, headline, body, art,
               row_h=190):
    """One grid panel: scene art left, kicker + headline + body right."""
    art(cv, x, y, 168, row_h)
    tx = x + 168 + 12
    tw = x + width - tx
    cv.text(tx, y + 2, kicker, 2, RED, bold=True)
    yy = y + 2 + 14 + 6
    for line in cv.wrap(headline, tw, 3)[:2]:
        cv.text(tx, yy, line, 3, INK, bold=True)
        yy += 3 * 7 + 6
    yy += 4
    for line in cv.wrap(body, tw, 2)[:6]:
        cv.text(tx, yy, line, 2, INK)
        yy += 2 * 7 + 4
    return y + row_h


def build():
    cv = Canvas(W, H, PAPER)

    # Outer frame
    cv.fill_rect(10, 10, W - 20, 3, INK)
    cv.fill_rect(10, H - 13, W - 20, 3, INK)
    cv.fill_rect(10, 10, 3, H - 20, INK)
    cv.fill_rect(W - 13, 10, 3, H - 20, INK)
    cv.fill_rect(18, 18, W - 36, 1, INK)
    cv.fill_rect(18, H - 19, W - 36, 1, INK)
    cv.fill_rect(18, 18, 1, H - 36, INK)
    cv.fill_rect(W - 19, 18, 1, H - 36, INK)

    # ---- masthead ----
    y = 30
    cv.text(MARGIN, y, "T H E   W O R L D   I N   O N E   P I C T U R E",
            2, RED, bold=True)
    y += 30
    cv.text(MARGIN, y, "FRIDAY 27 NOVEMBER 2026", 6, INK, bold=True)
    y += 66
    cv.text(MARGIN, y,
            "Five stories and the rest of the day \u2014 drawn from "
            "Friday's reporting.",
            2, GREY)
    y += 34
    cv.fill_rect(MARGIN, y, W - 2 * MARGIN, 4, INK)
    cv.fill_rect(MARGIN, y + 7, W - 2 * MARGIN, 1, INK)

    # ---- lead: Gulf ----
    y += 16
    lead_h = 238
    art_w = 300
    art_gulf(cv, MARGIN, y, art_w, lead_h)
    tx = MARGIN + art_w + 18
    tw = W - MARGIN - tx
    yy = y + 2
    cv.text(tx, yy, "THE GULF  \u2014  AFTER THE STRIKES", 2, RED,
            bold=True)
    yy += 14 + 6
    for line in ("Iran denies Kuwait", "drone attack; Houthis",
                 "blamed for refinery fire"):
        cv.text(tx, yy, line, 4, INK, bold=True)
        yy += 4 * 7 + 6
    yy += 4
    lead_body = ("Two Italians were killed at a Kuwaiti air-defence "
                 "site and a Nepali worker died at the Jazan refinery. "
                 "Kuwait blames Iran \u2014 Tehran denies it. The "
                 "Saudi-led coalition blames the Houthis and vows a "
                 "firm response.")
    for line in cv.wrap(lead_body, tw, 2)[:5]:
        cv.text(tx, yy, line, 2, INK)
        yy += 2 * 7 + 4
    y += lead_h + 14
    cv.fill_rect(MARGIN, y, W - 2 * MARGIN, 2, INK)

    # ---- 2x2 grid ----
    y += 14
    col_w = (W - 2 * MARGIN - 16) // 2
    row_h = 190
    panels = [
        ("EUROPE  \u2014  BRUSSELS", "EU summit ends with no deal",
         "Leaders quit early with no deal on the 2028-2034 budget "
         "or a 45bn euro loan for Ukraine. Talks resume 17-18 "
         "December.",
         art_eu),
        ("POLITICS  \u2014  WELLINGTON", "New Zealand: one seat short",
         "The final count leaves Luxon's coalition on 65 seats "
         "\u2014 one short. Opportunity, with 7 seats, holds the "
         "balance.",
         art_nz),
        ("USA  \u2014  THANKSGIVING", "Storm, then Black Friday",
         "A storm cut power to nearly 1 million homes and delayed "
         "6,000+ flights. The Macy's parade was postponed for the "
         "first time.",
         art_usa),
        ("UKRAINE  \u2014  KYIV", "Zelenskyy warns of grid attack",
         "Russia is preparing a major strike on the power grid, "
         "Zelenskyy warns. He says the US is too focused on the "
         "Middle East.",
         art_ukr),
    ]
    x2 = MARGIN + col_w + 16
    left_end = draw_panel(cv, MARGIN, y, col_w, *panels[0],
                          row_h=row_h)
    right_end = draw_panel(cv, x2, y, col_w, *panels[1], row_h=row_h)
    row_end = max(left_end, right_end)
    cv.fill_rect(MARGIN, row_end + 12, W - 2 * MARGIN, 1, GREY)
    cv.vline(MARGIN + col_w + 8, y, row_end - y, GREY)
    row_y = row_end + 20
    left_end = draw_panel(cv, MARGIN, row_y, col_w, *panels[2],
                          row_h=row_h)
    right_end = draw_panel(cv, x2, row_y, col_w, *panels[3],
                           row_h=row_h)
    row_end = max(left_end, right_end)
    cv.vline(MARGIN + col_w + 8, row_y, row_end - row_y, GREY)
    y = row_end + 12
    cv.fill_rect(MARGIN, y, W - 2 * MARGIN, 2, INK)

    # ---- ticker ----
    y += 12
    cv.text(MARGIN, y, "ALSO TODAY", 2, RED, bold=True)
    y += 26
    items = [
        "AFP cyberattack shuts platform",
        "Trump: Pickaxe Mountain a target",
        "Argentina bans bank funding of state",
        "Norse Atlantic grounds all flights",
        "Nvidia on CreditWatch Negative",
        "China factory profits +20.1%",
        "Steelers release Aaron Rodgers",
        "Congo Ebola passes 12,000 cases",
    ]
    tick = "  \u2022  ".join(items)
    for line in cv.wrap(tick, W - 2 * MARGIN, 2)[:4]:
        cv.text(MARGIN, y, line, 2, INK)
        y += 2 * 7 + 4

    # ---- footer ----
    rule_y = min(y + 8, H - 48)
    cv.fill_rect(MARGIN, rule_y, W - 2 * MARGIN, 1, INK)
    cv.text(MARGIN, rule_y + 9,
            "Drawn by program \u2014 every line drawn, no photograph.",
            2, GREY)
    cv.text(W - MARGIN - cv.text_width("27 NOVEMBER 2026", 2),
            rule_y + 9, "27 NOVEMBER 2026", 2, GREY, bold=True)
    return cv


def main():
    cv = build()
    blob = encode_png(W, H, cv.buf)
    if len(blob) > 1024 * 1024:
        print("entry.png is %d bytes, over the 1 MiB cap" % len(blob),
              file=sys.stderr)
        return 1
    out_dir = os.path.dirname(OUTPUT_PATH)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as handle:
        handle.write(blob)
    print("wrote %s: %d bytes, %dx%d" % (OUTPUT_PATH, len(blob), W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
