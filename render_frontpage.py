#!/usr/bin/env python3
"""Render the 3 December 2026 front page as a 1024x1024 PNG.

Pillow only, no network, no timestamps, no randomness.
"""
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = f"{FONT_DIR}/DejaVuSerif-Bold.ttf"
SERIF = f"{FONT_DIR}/DejaVuSerif.ttf"
SANS = f"{FONT_DIR}/DejaVuSans.ttf"
SANS_BOLD = f"{FONT_DIR}/DejaVuSans-Bold.ttf"

PAPER = (251, 247, 238)
INK = (17, 17, 17)
BODY = (40, 40, 40)
NAVY = (14, 30, 51)
GOLD = (201, 162, 39)
RED = (176, 42, 48)
GREY = (90, 90, 90)
DARK = (26, 26, 26)
SEA = (31, 78, 121)
SKY = (191, 217, 232)
WHITE = (255, 255, 255)
PURPLE = (90, 60, 140)
GREEN = (34, 120, 60)
MARKETS_ACCENT = (176, 120, 20)
ORANGE = (230, 126, 34)
YELLOW = (241, 196, 15)
SMOKE = (120, 120, 120)

OUT = Path(__file__).resolve().parent / "entry.png"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, max_width):
    """Greedy word-wrap by measured pixel width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_text(draw, text, path, start, minimum, max_width, max_lines):
    """Shrink by 2pt until the wrapped text fits in max_lines."""
    size = start
    while True:
        fnt = font(path, size)
        lines = wrap_text(draw, text, fnt, max_width)
        if len(lines) <= max_lines or size <= minimum:
            return fnt, lines, size
        size -= 2


def draw_lines(draw, x, y, lines, fnt, fill, line_height):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_height
    return y


def centred_x(draw, text, fnt, width=1024):
    return (width - draw.textlength(text, font=fnt)) / 2


def panel(draw, x, y, w, h, accent):
    draw.rectangle([x, y, x + w, y + h], fill=WHITE, outline=DARK, width=2)
    draw.rectangle([x, y, x + w, y + 6], fill=accent)


def main():
    img = Image.new("RGB", (1024, 1024), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead
    draw.rectangle([0, 0, 1024, 92], fill=NAVY)
    title_font = font(SERIF_BOLD, 52)
    title = "THE WORLD IN ONE IMAGE"
    draw.text((centred_x(draw, title, title_font), 10), title,
              font=title_font, fill=WHITE)
    date_font = font(SANS_BOLD, 21)
    dateline = "T H U R S D A Y   3   D E C E M B E R   2 0 2 6"
    draw.text((centred_x(draw, dateline, date_font), 62), dateline,
              font=date_font, fill=GOLD)
    draw.rectangle([0, 92, 1024, 96], fill=GOLD)

    # Lead story
    panel(draw, 20, 108, 984, 240, RED)
    kicker_font = font(SANS_BOLD, 19)
    draw.text((36, 124), "STRAIT OF HORMUZ", font=kicker_font, fill=RED)
    headline_font, headline_lines, headline_size = fit_text(
        draw, "Tanker Strikes Sea Mine, Burns in the Strait",
        SERIF_BOLD, 46, 34, 640, 2)
    headline_y = 150
    headline_lh = int(headline_size * 1.12)
    y = draw_lines(draw, 36, headline_y, headline_lines,
                   headline_font, INK, headline_lh)
    stand_font, stand_lines, stand_size = fit_text(
        draw,
        "Iran says the vessel hit a mine and caught fire; "
        "US\u2013Iran clashes at their highest since the summer.",
        SANS, 23, 18, 640, 2)
    stand_lh = int(stand_size * 1.28)
    y = draw_lines(draw, 36, y + 8, stand_lines,
                   stand_font, BODY, stand_lh)
    if y - stand_lh + stand_size > 348 - 10:
        raise ValueError("lead text does not fit")

    # Lead illustration: sky box (with border) first, then sea on top
    draw.rectangle([706, 132, 996, 330], fill=SKY, outline=DARK, width=2)
    draw.rectangle([706, 246, 996, 330], fill=SEA)
    # Two rows of white wave arcs
    for row_y, row_x0, row_x1 in ((268, 714, 967), (298, 726, 958)):
        for arc_x in range(row_x0, row_x1, 34):
            draw.arc([arc_x, row_y, arc_x + 30, row_y + 20],
                     180, 360, fill=WHITE, width=3)
    # Tanker hull with triangular bow (flat top, vertical right edge)
    draw.rectangle([734, 236, 968, 262], fill=(34, 34, 34))
    draw.polygon([(968, 236), (988, 236), (968, 262)], fill=(34, 34, 34))
    # Containers on deck
    draw.rectangle([750, 210, 802, 236], fill=RED)
    draw.rectangle([810, 210, 862, 236], fill=GOLD)
    draw.rectangle([870, 210, 922, 236], fill=SEA)
    # Funnel, flame, smoke
    draw.rectangle([930, 196, 950, 236], fill=INK)
    draw.polygon([(924, 196), (940, 158), (956, 196)], fill=ORANGE)
    draw.polygon([(932, 196), (940, 172), (948, 196)], fill=YELLOW)
    for cx, cy, r in ((942, 150, 11), (958, 140, 13), (928, 146, 9)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SMOKE)

    # Story grid
    stories = [
        ("KYIV", SEA, "Missile Hits Kyiv Shopping Centre",
         "At least 4 killed and 26 wounded in the Obolon district strike."),
        ("RIYADH", RED, "Houthi Missile over Riyadh Intercepted",
         "Falling debris injures at least 4 downtown. Syria’s navy "
         "commander is among 4 officers killed in a Houthi attack at a "
         "Saudi naval base."),
        ("JERUSALEM", PURPLE, "Eisenkot Closes In on Netanyahu",
         "Gadi Eisenkot is back on track in his bid to unseat Benjamin "
         "Netanyahu; Israel tests its new Arrow-4 missile defence."),
        ("EUROPE", GREEN, "Denmark Joins France’s Nuclear Shield",
         "Denmark signs up to France’s nuclear deterrence; Norway’s "
         "governing party removes the head of the Nobel Peace Prize "
         "committee."),
    ]
    positions = [(20, 360), (528, 360), (20, 592), (528, 592)]
    for (kicker, accent, headline, standfirst), (px, py) in zip(stories, positions):
        panel(draw, px, py, 476, 220, accent)
        draw.text((px + 16, py + 16), kicker, font=kicker_font, fill=RED)
        h_font, h_lines, h_size = fit_text(
            draw, headline, SERIF_BOLD, 38, 30, 476 - 32, 2)
        h_lh = int(h_size * 1.12)
        h_y = py + 42
        y = draw_lines(draw, px + 16, h_y, h_lines, h_font, INK, h_lh)
        s_font, s_lines, s_size = fit_text(
            draw, standfirst, SANS, 21, 17, 476 - 32, 3)
        s_lh = int(s_size * 1.26)
        y = draw_lines(draw, px + 16, y + 6, s_lines, s_font, BODY, s_lh)
        if y - s_lh + s_size > py + 220 - 10:
            raise ValueError(f"{kicker} text does not fit")

    # Markets panel
    panel(draw, 20, 824, 984, 166, MARKETS_ACCENT)
    draw.text((36, 840), "MARKETS", font=kicker_font, fill=RED)
    markets_font = font(SERIF_BOLD, 40)
    markets_y = 866
    draw.text((36, markets_y), "Bitcoin Falls to Two-Year Low",
              font=markets_font, fill=INK)
    markets_stand_font = font(SANS, 22)
    markets_stand = (
        "Nvidia\u2019s Jensen Huang tells US senators the firm\u2019s AI "
        "chips are being smuggled.")
    markets_lines = wrap_text(draw, markets_stand, markets_stand_font, 770)
    markets_lh = int(22 * 1.28)
    y = draw_lines(draw, 36, 916,
                   markets_lines, markets_stand_font, BODY, markets_lh)
    if y - markets_lh + 22 > 990 - 10:
        raise ValueError("markets text does not fit")

    # Falling-chart motif
    draw.rectangle([830, 856, 980, 962], fill=WHITE, outline=(150, 150, 150), width=1)
    points = [(838, 868), (868, 880), (898, 872),
              (928, 902), (958, 936), (972, 950)]
    draw.line(points, fill=RED, width=4)
    for px, py in points:
        draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)

    # Footer
    footer_font = font(SANS, 17)
    footer = "SIX STORIES  \u2022  ONE DAY  \u2022  3 DECEMBER 2026"
    draw.text((centred_x(draw, footer, footer_font), 999), footer,
              font=footer_font, fill=GREY)

    img.save(OUT, format="PNG")
    data = OUT.read_bytes()
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    print(f"bytes: {len(data)}")


if __name__ == "__main__":
    main()
