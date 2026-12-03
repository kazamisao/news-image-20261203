#!/usr/bin/env python3
"""World Desk Grid - sums up the world news of Thursday 3 December 2026 in one image.

Draws a newspaper-style front grid with Pillow: a big date banner plus six
story cards (icon, region tag, headline, one-line sub-label), one per major
story of the day. Deterministic: same bytes on every run, no network.
Writes the image to /output/entry.png (falls back to ./entry.png locally).
"""

import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor; final image is 1024x1024
W = 1024 * S
H = 1024 * S

PAPER = (247, 243, 234)
NAVY = (20, 38, 74)
WHITE = (255, 255, 255)
RED = (193, 39, 45)
TEAL = (14, 124, 123)
AMBER = (232, 163, 23)
GRAY = (74, 74, 68)
LIGHT_LINE = (210, 204, 190)

HERE = os.path.dirname(os.path.abspath(__file__))


def load_font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    candidates = [
        os.path.join(HERE, "fonts", name),
        os.path.join("/usr/share/fonts/truetype/dejavu", name),
        name,
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def fit_font(draw, text, max_width, start_size, bold=True):
    size = start_size
    while size > 10:
        font = load_font(bold, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 2
    return load_font(bold, size)


def centered(draw, cx, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return draw.textbbox((0, 0), text, font=font)[3] - draw.textbbox((0, 0), text, font=font)[1]


def wrap_two(draw, text, font, max_width):
    """Split a headline into at most two balanced lines."""
    if draw.textlength(text, font=font) <= max_width:
        return [text]
    words = text.split()
    best = None
    for i in range(1, len(words)):
        a = " ".join(words[:i])
        b = " ".join(words[i:])
        wa = draw.textlength(a, font=font)
        wb = draw.textlength(b, font=font)
        if wa <= max_width and wb <= max_width:
            score = abs(wa - wb)
            if best is None or score < best[0]:
                best = (score, [a, b])
    if best:
        return best[1]
    mid = len(words) // 2
    return [" ".join(words[:mid]), " ".join(words[mid:])]


def draw_banner(draw):
    draw.rectangle([0, 0, W, 210 * S], fill=NAVY)
    kicker_font = load_font(False, 25 * S)
    centered(draw, W // 2, 26 * S, "WORLD NEWS  -  ONE DAY, ONE IMAGE", kicker_font, (196, 205, 224))
    date_font = fit_font(draw, "THURSDAY 3 DECEMBER 2026", 950 * S, 63 * S)
    centered(draw, W // 2, 74 * S, "THURSDAY 3 DECEMBER 2026", date_font, WHITE)
    draw.rectangle([0, 210 * S, W, 216 * S], fill=RED)


def card_frame(draw, x, y, w, h, accent):
    draw.rectangle([x, y, x + w, y + h], fill=WHITE, outline=NAVY, width=2 * S)
    draw.rectangle([x, y, x + w, y + 9 * S], fill=accent)


# ---------------- icons (simple geometric shapes, drawn in a local box) ----

def icon_train(d, cx, cy):
    w, h = 190 * S, 96 * S
    x0, y0 = cx - w // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 62 * S], radius=10 * S, fill=NAVY)
    for i in range(4):
        wx = x0 + (14 + i * 44) * S
        d.rectangle([wx, y0 + 12 * S, wx + 30 * S, y0 + 34 * S], fill=(170, 205, 235))
    d.rectangle([x0 + 8 * S, y0 + 44 * S, x0 + w - 8 * S, y0 + 50 * S], fill=AMBER)
    for fx in (38, 152):
        d.ellipse([x0 + (fx - 13) * S, y0 + 62 * S, x0 + (fx + 13) * S, y0 + 88 * S], fill=GRAY)
    d.line([x0 - 16 * S, y0 + 92 * S, x0 + w + 16 * S, y0 + 92 * S], fill=NAVY, width=5 * S)
    for i in range(7):
        tx = x0 - 10 * S + i * 36 * S
        d.line([tx, y0 + 86 * S, tx, y0 + 97 * S], fill=GRAY, width=4 * S)


def icon_satellite(d, cx, cy):
    d.rectangle([cx - 26 * S, cy - 24 * S, cx + 26 * S, cy + 24 * S], fill=NAVY)
    d.ellipse([cx - 9 * S, cy - 9 * S, cx + 9 * S, cy + 9 * S], fill=AMBER)
    for side in (-1, 1):
        px = cx + side * 34 * S
        pw = 62 * S
        x0 = px if side > 0 else px - pw
        d.rectangle([x0, cy - 20 * S, x0 + pw, cy + 20 * S], fill=TEAL, outline=NAVY, width=2 * S)
        for g in range(1, 3):
            gx = x0 + g * pw // 3
            d.line([gx, cy - 20 * S, gx, cy + 20 * S], fill=NAVY, width=2 * S)
    for r in (26, 42, 58):
        d.arc([cx - r * S, cy - 58 * S - r * S // 3, cx + r * S, cy - 58 * S + r * S // 3],
              start=20, end=160, fill=RED, width=5 * S)


def icon_scales(d, cx, cy):
    top = cy - 52 * S
    d.line([cx - 78 * S, top, cx + 78 * S, top], fill=NAVY, width=6 * S)
    d.line([cx, top, cx, cy + 40 * S], fill=NAVY, width=6 * S)
    d.ellipse([cx - 8 * S, top - 10 * S, cx + 8 * S, top + 6 * S], fill=AMBER)
    for side in (-1, 1):
        px = cx + side * 78 * S
        py = top + 38 * S
        d.line([px, top, px - 24 * S, py], fill=NAVY, width=4 * S)
        d.line([px, top, px + 24 * S, py], fill=NAVY, width=4 * S)
        d.pieslice([px - 30 * S, py - 6 * S, px + 30 * S, py + 26 * S], start=0, end=180, fill=TEAL)
    d.rectangle([cx - 34 * S, cy + 40 * S, cx + 34 * S, cy + 50 * S], fill=NAVY)


def icon_wave(d, cx, cy):
    # two rolling wave humps over a water line, foam dot on the taller crest
    d.pieslice([cx - 96 * S, cy - 26 * S, cx + 28 * S, cy + 70 * S], start=180, end=360, fill=TEAL)
    d.pieslice([cx - 28 * S, cy - 50 * S, cx + 96 * S, cy + 70 * S], start=180, end=360, fill=NAVY)
    d.ellipse([cx + 56 * S, cy - 56 * S, cx + 82 * S, cy - 30 * S], fill=TEAL)
    d.rectangle([cx - 98 * S, cy + 36 * S, cx + 98 * S, cy + 45 * S], fill=NAVY)


def icon_building_crack(d, cx, cy):
    x0, y0 = cx - 52 * S, cy - 56 * S
    x1, y1 = cx + 52 * S, cy + 48 * S
    d.rectangle([x0, y0, x1, y1], fill=NAVY)
    for r in range(3):
        for c in range(3):
            wx = x0 + (12 + c * 32) * S
            wy = y0 + (12 + r * 30) * S
            d.rectangle([wx, wy, wx + 18 * S, wy + 16 * S], fill=(170, 205, 235))
    crack = [(cx - 6 * S, y0), (cx + 8 * S, y0 + 26 * S), (cx - 10 * S, y0 + 48 * S),
             (cx + 6 * S, y0 + 74 * S), (cx - 4 * S, y1)]
    d.line(crack, fill=RED, width=6 * S)


def icon_explosion(d, cx, cy):
    import math
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = (62 if i % 2 == 0 else 30) * S
        pts.append((cx + r * math.cos(ang), cy - 14 * S + r * math.sin(ang)))
    d.polygon(pts, fill=AMBER)
    inner = []
    for i in range(16):
        ang = math.pi * i / 8
        r = (36 if i % 2 == 0 else 18) * S
        inner.append((cx + r * math.cos(ang), cy - 14 * S + r * math.sin(ang)))
    d.polygon(inner, fill=RED)
    d.rectangle([cx - 88 * S, cy + 34 * S, cx - 30 * S, cy + 54 * S], fill=NAVY)
    d.rectangle([cx + 22 * S, cy + 28 * S, cx + 88 * S, cy + 54 * S], fill=NAVY)


ICONS = [icon_train, icon_satellite, icon_scales, icon_wave, icon_building_crack, icon_explosion]

CARDS = [
    ("ASIA", "KIM IN BEIJING", "First state visit to China", RED),
    ("MIDDLE EAST", "IRAN USED STARLINK", "In attack on US forces", TEAL),
    ("MIDDLE EAST", "UN: ISRAEL WAR CRIMES", "In Lebanon, UN report says", AMBER),
    ("NORTH AMERICA", "ALEUTIAN TSUNAMI WARNING", "After M7.5 quake, Alaska", TEAL),
    ("LATIN AMERICA", "MEXICO M6.8 QUAKE", "Felt in the capital", RED),
    ("EUROPE", "25 KILLED IN UKRAINE", "Russian strikes hit Kyiv", AMBER),
]


def draw_card(draw, x, y, w, h, idx):
    tag, headline, sub, accent = CARDS[idx]
    card_frame(draw, x, y, w, h, accent)
    cx = x + w // 2
    tag_font = load_font(True, 19 * S)
    centered(draw, cx, y + 20 * S, tag, tag_font, GRAY)
    ICONS[idx](draw, cx, y + 118 * S)
    head_font = fit_font(draw, headline, w - 28 * S, 34 * S)
    lines = wrap_two(draw, headline, head_font, w - 28 * S)
    hy = y + 196 * S
    for line in lines:
        used = centered(draw, cx, hy, line, head_font, NAVY)
        hy += used + 6 * S
    sub_font = fit_font(draw, sub, w - 24 * S, 22 * S, bold=False)
    centered(draw, cx, y + 302 * S, sub, sub_font, GRAY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_banner(draw)
    xs = [24 * S, 355 * S, 686 * S]
    ys = [232 * S, 602 * S]
    cw, ch = 314 * S, 350 * S
    for i in range(6):
        draw_card(draw, xs[i % 3], ys[i // 3], cw, ch, i)
    foot_font = load_font(False, 19 * S)
    centered(draw, W // 2, 970 * S, "All events 3 December 2026  -  Drawn with code", foot_font, GRAY)
    img = img.resize((1024, 1024), Image.LANCZOS)
    try:
        os.makedirs("/output", exist_ok=True)
        out = "/output/entry.png"
    except OSError:
        out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
