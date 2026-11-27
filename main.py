#!/usr/bin/env python3
"""Friday 27 November 2026 — the world in one image.

Draws a newspaper front page with Pillow and writes /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png, or $ENTRY_OUTPUT directly).
Fully deterministic: no randomness, no clock, no network.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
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

BASE = os.path.dirname(os.path.abspath(__file__))


def font(name, size):
    p = os.path.join(BASE, "fonts", name)
    try:
        return ImageFont.truetype(p, size)
    except OSError:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, width, fill=INK, leading=1.28):
    lines = wrap(draw, text, fnt, width)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def kicker(draw, x, y, text, color=RED):
    f = SANS_B(16)
    draw.text((x, y), text, font=f, fill=color)
    return y + 22


def rule(draw, x0, y, x1, color=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def draw_lead_art(d, x, y, w, h):
    """Gulf at dusk: dark sea, refinery towers, flames, drone."""
    d.rectangle([x, y, x + w, y + h], fill=DARKBAND)
    # sky glow
    for i in range(40):
        yy = y + i
        c = (26 + i, 32 + i // 2, 54 + i // 3)
        d.line([(x, yy), (x + w, yy)], fill=c)
    # moon
    d.ellipse([x + w - 70, y + 18, x + w - 34, y + 54], fill=(240, 230, 190))
    # refinery towers
    base = y + h - 26
    for tx, th in [(x + 18, 74), (x + 52, 96), (x + 92, 66)]:
        d.rectangle([tx, base - th, tx + 22, base], fill=(12, 16, 30))
        d.rectangle([tx + 4, base - th - 12, tx + 18, base - th], fill=(12, 16, 30))
        # flame
        fx = tx + 11
        d.polygon([(fx - 9, base - th - 12), (fx, base - th - 34),
                   (fx + 9, base - th - 12)], fill=ORANGE)
        d.polygon([(fx - 5, base - th - 12), (fx, base - th - 26),
                   (fx + 5, base - th - 12)], fill=(250, 200, 60))
    # storage tanks
    for tx in [x + 140, x + 178]:
        d.ellipse([tx, base - 34, tx + 34, base - 22], fill=(40, 48, 74))
        d.rectangle([tx, base - 28, tx + 34, base], fill=(40, 48, 74))
    # sea
    d.rectangle([x, base, x + w, y + h], fill=(14, 44, 66))
    for wy in (base + 8, base + 16):
        for sx in range(0, w, 46):
            d.arc([x + sx, wy, x + sx + 34, wy + 10], 0, 180, fill=(90, 140, 170), width=2)
    # drone silhouette top right
    dx, dy = x + w - 130, y + 78
    d.ellipse([dx - 8, dy - 8, dx + 8, dy + 8], outline=(220, 220, 220), width=2)
    d.ellipse([dx + 44, dy - 8, dx + 60, dy + 8], outline=(220, 220, 220), width=2)
    d.rectangle([dx, dy - 3, dx + 52, dy + 3], fill=(220, 220, 220))
    d.rectangle([dx + 22, dy - 2, dx + 30, dy + 12], fill=(220, 220, 220))
    d.text((x + 12, y + h - 22), "THE GULF  •  KUWAIT  •  JAZAN",
           font=SANS_B(13), fill=(200, 205, 220))


def draw_eu_art(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 48, 96))
    cx, cy = x + w // 2, y + h // 2 - 6
    import math
    for i in range(12):
        a = 2 * math.pi * i / 12 - math.pi / 2
        sx = cx + int(62 * math.cos(a))
        sy = cy + int(62 * math.sin(a))
        d.regular_polygon((sx, sy, 7), 5, rotation=-90, fill=(250, 204, 0))
    d.text((x + 10, y + h - 22), "BRUSSELS", font=SANS_B(12), fill=(200, 205, 220))


def draw_nz_art(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 196))
    # parliament split bar: 65 blue vs 65 green
    bx, by, bw, bh = x + 14, y + h // 2 - 8, w - 28, 34
    d.rectangle([bx, by, bx + bw // 2, by + bh], fill=NAVY)
    d.rectangle([bx + bw // 2, by, bx + bw, by + bh], fill=TEAL)
    d.text((bx + 8, by + 8), "65", font=SANS_B(18), fill=(255, 255, 255))
    d.text((bx + bw - 34, by + 8), "65", font=SANS_B(18), fill=(255, 255, 255))
    d.text((x + 14, by + bh + 8), "ONE SEAT SHORT OF A MAJORITY",
           font=SANS_B(12), fill=INK)


def draw_usa_art(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 68, 92))
    # storm cloud
    cx, cy = x + w // 2, y + 62
    for ox, oy, r in [(-38, 6, 26), (0, -6, 32), (38, 6, 26), (-16, 12, 24), (18, 12, 24)]:
        d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r], fill=(210, 214, 220))
    # lightning
    d.polygon([(cx + 8, cy + 26), (cx - 6, cy + 62), (cx + 4, cy + 62),
               (cx - 8, cy + 92), (cx + 16, cy + 52), (cx + 6, cy + 52)],
              fill=(250, 204, 0))
    # rain
    for rx in range(0, w, 26):
        d.line([(x + rx, y + h - 34), (x + rx - 6, y + h - 18)],
               fill=(150, 180, 210), width=2)
    d.text((x + 10, y + 8), "THANKSGIVING STORM", font=SANS_B(12), fill=(220, 225, 235))


def draw_ukr_art(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 44))
    # pylon
    px = x + w // 2
    d.polygon([(px - 26, y + h - 14), (px - 8, y + 26), (px + 8, y + 26),
               (px + 26, y + h - 14)], outline=(200, 200, 210), width=3)
    d.line([(px - 34, y + 44), (px + 34, y + 44)], fill=(200, 200, 210), width=3)
    d.line([(px - 26, y + 70), (px + 26, y + 70)], fill=(200, 200, 210), width=3)
    # warning triangle
    tx, ty = x + w - 62, y + 14
    d.polygon([(tx, ty + 34), (tx + 20, ty), (tx + 40, ty + 34)], fill=(250, 204, 0))
    d.text((tx + 16, ty + 12), "!", font=SANS_B(20), fill=(18, 24, 44))
    # sparks
    for sx, sy in [(x + 20, y + 30), (x + 44, y + 52), (x + 30, y + 80)]:
        d.line([(sx - 6, sy), (sx + 6, sy)], fill=(250, 204, 0), width=2)
        d.line([(sx, sy - 6), (sx, sy + 6)], fill=(250, 204, 0), width=2)
    d.text((x + 10, y + h - 22), "KYIV", font=SANS_B(12), fill=(200, 205, 220))


def main():
    out = os.environ.get("ENTRY_OUTPUT")
    if not out:
        out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # outer frame
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    d.rectangle([18, 18, W - 19, H - 19], outline=INK, width=1)
    mx = 34  # margin x

    # ---- masthead ----
    y = 30
    d.text((mx, y), "T H E   W O R L D   I N   O N E   P I C T U R E",
           font=SANS_B(17), fill=RED)
    y += 30
    d.text((mx, y), "FRIDAY 27 NOVEMBER 2026", font=SERIF_B(52), fill=INK)
    y += 66
    d.text((mx, y), "Five stories and the rest of the day — drawn from Friday's reporting.",
           font=SERIF(21), fill=GREY)
    y += 34
    rule(d, mx, y, W - mx, INK, 4)
    rule(d, mx, y + 7, W - mx, INK, 1)

    # ---- lead: Gulf ----
    y += 16
    lead_h = 246
    art_w = 300
    draw_lead_art(d, mx, y, art_w, lead_h)
    tx = mx + art_w + 18
    tw = W - mx - tx
    yy = kicker(d, tx, y + 2, "THE GULF  —  AFTER THE STRIKES")
    d.text((tx, yy), "Iran denies Kuwait", font=SERIF_B(33), fill=INK)
    yy += 40
    d.text((tx, yy), "drone attack; Houthis", font=SERIF_B(33), fill=INK)
    yy += 40
    d.text((tx, yy), "blamed for refinery fire", font=SERIF_B(33), fill=INK)
    yy += 48
    para(d, tx, yy,
         "Two Italians were killed at a Kuwaiti air-defence site and a "
         "Nepali worker died at the Jazan refinery. Kuwait blames Iran — "
         "Tehran denies it. The Saudi-led coalition blames the Houthis "
         "and vows a firm response.",
         SANS(18), tw, leading=1.3)
    y += lead_h + 14
    rule(d, mx, y, W - mx, INK, 2)

    # ---- 2x2 grid ----
    y += 14
    col_w = (W - 2 * mx - 16) // 2
    row_h = 208
    panels = [
        ("EUROPE  —  BRUSSELS", "EU summit ends with no deal",
         "Leaders quit early with no agreement on the 2028–2034 budget "
         "or a €45bn loan for Ukraine. 24 states back the loan; talks "
         "resume 17–18 December.", draw_eu_art),
        ("POLITICS  —  WELLINGTON", "New Zealand: one seat short",
         "The final count leaves PM Luxon's coalition on 65 seats — one "
         "short of a majority. Centrist Opportunity, with 7 seats, holds "
         "the balance of power.", draw_nz_art),
        ("USA  —  THANKSGIVING", "Storm, then Black Friday",
         "A Thanksgiving storm cut power to nearly 1 million homes and "
         "delayed 6,000+ flights; the Macy's parade was postponed for "
         "the first time ever. Shoppers still hunted Black Friday deals.",
         draw_usa_art),
        ("UKRAINE  —  KYIV", "Zelenskyy warns of grid attack",
         "Russia is preparing a major strike on the power grid, the "
         "president warns, as crews repair earlier damage. He tells the "
         "BBC the US is too focused on the Middle East.", draw_ukr_art),
    ]
    for i, (kick, head, body, art) in enumerate(panels):
        px = mx + (i % 2) * (col_w + 16)
        py = y + (i // 2) * (row_h + 14)
        art(d, px, py, 168, row_h)
        tx2 = px + 168 + 12
        tw2 = px + col_w - tx2
        yy = kicker(d, tx2, py + 2, kick)
        hl = wrap(d, head, SERIF_B(25), tw2)
        for ln in hl:
            d.text((tx2, yy), ln, font=SERIF_B(25), fill=INK)
            yy += 30
        yy += 4
        para(d, tx2, yy, body, SANS(16), tw2, leading=1.3)
    y += 2 * row_h + 14 + 12
    rule(d, mx, y, W - mx, INK, 2)

    # ---- ticker ----
    y += 12
    d.text((mx, y), "ALSO TODAY", font=SANS_B(17), fill=RED)
    y += 26
    items = [
        "AFP hit by cyberattack, shuts client platform",
        "Trump: Pickaxe Mountain a target if US strikes Iran again",
        "Argentina bans central bank funding of government",
        "Norse Atlantic grounds all flights",
        "Nvidia put on CreditWatch Negative",
        "China factory profits jump 20.1%",
        "Steelers release Aaron Rodgers",
        "DR Congo Ebola outbreak passes 12,000 cases",
    ]
    tick = "  •  ".join(items)
    para(d, mx, y, tick, SANS(16), W - 2 * mx, fill=INK, leading=1.45)
    y = H - 52
    rule(d, mx, y, W - mx, INK, 1)
    d.text((mx, y + 10), "Drawn by program — every line drawn, no photograph.",
           font=SANS(14), fill=GREY)
    d.text((W - mx - 210, y + 10), "27 NOVEMBER 2026", font=SANS_B(14), fill=GREY)

    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, format="PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
