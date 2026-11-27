#!/usr/bin/env python3
"""news-image-20261127: draw the poster (NOT the entrypoint).

Draws a 1024x1024 newspaper-style poster with PIL only, from scratch:
no photos, no downloaded assets, no network. Every shape is drawn with
PIL primitives. The output is fully deterministic: same bytes every run.

This script produced the entry.png shipped in the repository. The graded
entrypoint is main.py, which only copies that pre-rendered image: the
grader runs standard library only, so no Pillow at run time.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 draw_poster.py
"""

# How the four stories are laid out (top to bottom, two rows of two):
#  - Row one, left: Australia's sanctions, drawn as a gold shield
#    holding the scales of justice on a navy field.
#  - Row one, right: the EU deadlock, drawn as the circle of EU stars
#    around a euro sign, split by two opposing arrows.
#  - Row two, left: Japan's defence plan, drawn as a red sun over the
#    sea with a warship below and a jet crossing the sky.
#  - Row two, right: the Yogyakarta verdict, drawn as a courthouse
#    with columns and a judge's gavel.
# Headline text is wrapped to two lines and the standfirst to three,
# so no story overflows its card whatever the wording.

import math
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024

# ---- palette -------------------------------------------------------------
PAPER = (250, 247, 238)   # warm newsprint
CARD = (255, 255, 255)
INK = (26, 35, 50)        # near-black navy
RED = (178, 39, 30)
TEAL = (13, 110, 102)
SEA = (23, 92, 140)
NAVY = (30, 58, 95)
GOLD = (184, 134, 11)
GREY = (96, 102, 112)
LIGHT = (214, 232, 240)   # pale sky
SAND = (232, 222, 200)
GREEN = (46, 125, 50)
ORANGE = (230, 126, 34)
YELLOW = (244, 196, 48)
EU_BLUE = (0, 51, 153)    # European flag blue
SUN_RED = (188, 0, 45)    # Japanese rising sun
STONE = (222, 214, 198)   # courthouse stone


def typeface(size):
    """Pillow's bundled scalable font: identical on any machine with Pillow."""
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # very old Pillow without the size parameter
        return ImageFont.load_default()


def measure(pen, text, fnt, stroke=0):
    bounds = pen.textbbox((0, 0), text, font=fnt, stroke_width=stroke)
    return bounds[2] - bounds[0]


def wrap_lines(pen, text, fnt, max_w, stroke=0):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    out, current = [], ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if measure(pen, trial, fnt, stroke) <= max_w or not current:
            current = trial
        else:
            out.append(current)
            current = word
    if current:
        out.append(current)
    return out


def centred(pen, cx, y, text, fnt, fill, stroke=0):
    tw = measure(pen, text, fnt, stroke)
    pen.text((cx - tw / 2, y), text, font=fnt, fill=fill, stroke_width=stroke,
             stroke_fill=fill)


def burst(pen, cx, cy, r_out, r_in, points, fill):
    """A simple spiky burst polygon (explosion / sun)."""
    corners = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        corners.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pen.polygon(corners, fill=fill)


def star(pen, cx, cy, r, fill):
    """A five-pointed star, point up."""
    corners = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = math.pi * i / 5 - math.pi / 2
        corners.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pen.polygon(corners, fill=fill)


# ---- illustrations (all original, drawn from zero) -----------------------

def paint_australia_sanctions(pen, x0, y0, x1, y1):
    """Australia sanctions: a gold shield holding the scales of justice."""
    pen.rectangle([x0, y0, x1, y1], fill=NAVY)
    # faint stars scattered on the navy field, two of them twinkling low
    for sx, sy in [(x0 + 28, y0 + 18), (x0 + 84, y0 + 12), (x0 + 150, y0 + 22),
                   (x1 - 84, y0 + 14), (x1 - 36, y0 + 26), (x0 + 210, y0 + 12),
                   (x0 + 52, y0 + 96), (x1 - 56, y0 + 100)]:
        pen.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=CARD)
    # gold shield, centre
    hx, hy = (x0 + x1) // 2, y0 + 84
    pen.polygon([(hx, hy - 62), (hx + 52, hy - 46), (hx + 52, hy + 6),
                 (hx, hy + 52), (hx - 52, hy + 6), (hx - 52, hy - 46)],
                fill=GOLD, outline=CARD, width=2)
    # scales of justice inside the shield: pole, beam, two pans
    pen.line([(hx, hy - 34), (hx, hy + 26)], fill=INK, width=3)
    pen.line([(hx - 34, hy - 26), (hx + 34, hy - 26)], fill=INK, width=3)
    pen.ellipse([hx - 4, hy - 38, hx + 4, hy - 30], fill=INK)
    for dx in (-34, 34):
        pen.line([(hx + dx, hy - 26), (hx + dx - 12, hy - 4)], fill=INK, width=2)
        pen.line([(hx + dx, hy - 26), (hx + dx + 12, hy - 4)], fill=INK, width=2)
        pen.arc([hx + dx - 13, hy - 8, hx + dx + 13, hy + 8], 0, 180,
                fill=INK, width=2)
    # red banner carrying the sanctions label
    pen.rectangle([x0, y1 - 30, x1, y1], fill=RED)
    centred(pen, (x0 + x1) // 2, y1 - 26, "SANCTIONS", typeface(17), CARD,
            stroke=1)


def paint_eu_deadlock(pen, x0, y0, x1, y1):
    """EU deadlock: the circle of stars around a euro sign, split apart."""
    pen.rectangle([x0, y0, x1, y1], fill=EU_BLUE)
    cx, cy = (x0 + x1) // 2, y0 + 72
    # circle of twelve gold stars
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        star(pen, cx + 62 * math.cos(a), cy + 62 * math.sin(a), 8, YELLOW)
    # euro sign at the centre of the circle
    centred(pen, cx, cy - 20, "EU", typeface(44), CARD, stroke=2)
    # two opposing arrows below the circle: the summit pulling apart
    ay = y1 - 56
    pen.line([(x0 + 30, ay), (cx - 44, ay)], fill=RED, width=5)
    pen.polygon([(cx - 44, ay - 10), (cx - 44, ay + 10), (cx - 28, ay)],
                fill=RED)
    pen.line([(x1 - 30, ay), (cx + 44, ay)], fill=TEAL, width=5)
    pen.polygon([(cx + 44, ay - 10), (cx + 44, ay + 10), (cx + 28, ay)],
                fill=TEAL)
    # red banner carrying the no-deal label
    pen.rectangle([x0, y1 - 30, x1, y1], fill=RED)
    centred(pen, (x0 + x1) // 2, y1 - 26, "NO DEAL  \u00b7  12+ HOURS",
            typeface(17), CARD, stroke=1)


def paint_japan_defence(pen, x0, y0, x1, y1):
    """Japan defence plan: a red sun over the sea, warship and jet."""
    pen.rectangle([x0, y0, x1, y1], fill=LIGHT)
    # rising sun, upper centre
    sx, sy = (x0 + x1) // 2, y0 + 52
    pen.ellipse([sx - 40, sy - 40, sx + 40, sy + 40], fill=SUN_RED)
    # a jet crossing the sky, upper right
    jx, jy = x1 - 66, y0 + 34
    pen.polygon([(jx - 36, jy - 4), (jx + 34, jy), (jx - 36, jy + 4)],
                fill=INK)
    pen.polygon([(jx - 14, jy), (jx - 2, jy - 14), (jx + 8, jy)],
                fill=INK)
    pen.polygon([(jx - 30, jy - 2), (jx - 22, jy - 12), (jx - 16, jy - 2)],
                fill=INK)
    # sea band across the lower half, with a second row of wavelets
    pen.rectangle([x0, y0 + 108, x1, y1], fill=SEA)
    for wx in range(x0 + 16, x1 - 10, 52):
        pen.arc([wx, y0 + 118, wx + 36, y0 + 132], 200, 340, fill=CARD, width=2)
    for wx in range(x0 + 40, x1 - 10, 52):
        pen.arc([wx, y0 + 132, wx + 30, y0 + 144], 200, 340, fill=CARD, width=2)
    # warship silhouette on the sea
    bx, by = (x0 + x1) // 2, y0 + 126
    pen.polygon([(bx - 96, by), (bx + 96, by), (bx + 78, by + 20),
                 (bx - 78, by + 20)], fill=INK)
    pen.rectangle([bx - 34, by - 22, bx + 10, by], fill=INK)
    pen.line([(bx - 12, by - 22), (bx - 12, by - 40)], fill=INK, width=3)
    pen.polygon([(bx - 12, by - 40), (bx + 22, by - 34), (bx - 12, by - 28)],
                fill=RED)
    # red banner carrying the defence-plan figure
    pen.rectangle([x0, y1 - 30, x1, y1], fill=RED)
    centred(pen, (x0 + x1) // 2, y1 - 26, "JPY 56.3 TRILLION  \u00b7  5 YEARS",
            typeface(17), CARD, stroke=1)


def paint_court_verdict(pen, x0, y0, x1, y1):
    """Yogyakarta verdict: a courthouse with columns and a gavel."""
    pen.rectangle([x0, y0, x1, y1], fill=STONE)
    cx = (x0 + x1) // 2
    # courthouse pediment and columns
    pen.polygon([(cx - 130, y0 + 52), (cx + 130, y0 + 52), (cx, y0 + 14)],
                fill=NAVY)
    pen.ellipse([cx - 12, y0 + 26, cx + 12, y0 + 50], fill=GOLD)
    pen.rectangle([x0 + 34, y0 + 52, x1 - 34, y0 + 62], fill=NAVY)
    for i in range(4):
        colx = x0 + 62 + i * 78
        pen.rectangle([colx, y0 + 62, colx + 26, y0 + 104], fill=CARD,
                      outline=INK, width=1)
    pen.rectangle([x0 + 34, y0 + 104, x1 - 34, y0 + 114], fill=NAVY)
    # judge's gavel, lower centre, head tilted, clear of the banner
    gx, gy = cx, y0 + 138
    pen.line([(gx - 56, gy + 16), (gx + 56, gy - 16)], fill=INK, width=7)
    pen.rectangle([gx - 38, gy - 28, gx - 8, gy - 6], fill=RED)
    pen.rectangle([gx + 8, gy - 22, gx + 38, gy], fill=RED)
    # red banner carrying the sentence
    pen.rectangle([x0, y1 - 30, x1, y1], fill=RED)
    centred(pen, (x0 + x1) // 2, y1 - 26, "9 YEARS IN PRISON",
            typeface(17), CARD, stroke=1)


ARTWORK = [paint_australia_sanctions, paint_eu_deadlock, paint_japan_defence,
           paint_court_verdict]

ITEMS = [
    {
        "num": "1", "color": RED, "tag": "SANCTIONS  |  AUSTRALIA",
        "headline": "AUSTRALIA SANCTIONS TWO OVER ANTISEMITIC ATTACKS",
        "sub": "Australia sanctions two people over antisemitic attacks, "
               "pointing to Iranian involvement behind the campaign.",
        "art": 0,
    },
    {
        "num": "2", "color": TEAL, "tag": "SUMMIT  |  BRUSSELS",
        "headline": "EU LEADERS DEADLOCKED ON UKRAINE AID AND BUDGET",
        "sub": "After 12+ hours at an emergency Brussels summit, EU "
               "leaders fail to agree on the EUR 1.58 trillion budget "
               "and EUR 45 billion Ukraine loan.",
        "art": 1,
    },
    {
        "num": "3", "color": SUN_RED, "tag": "DEFENCE  |  JAPAN",
        "headline": "JAPAN WEIGHS JPY 56.3 TRILLION DEFENCE PLAN",
        "sub": "Japan considers a five-year, JPY 56.3 trillion "
               "($353 billion) defence plan from fiscal 2027, its "
               "biggest military build-up in decades.",
        "art": 2,
    },
    {
        "num": "4", "color": NAVY, "tag": "COURT  |  INDONESIA",
        "headline": "DAYCARE CHIEF JAILED 9 YEARS IN ABUSE CASE",
        "sub": "An Indonesian court sentences the head of a Yogyakarta "
               "daycare foundation to nine years in prison in a child "
               "abuse case.",
        "art": 3,
    },
]


def paint_story(pen, story, x0, y0, w, h):
    color = story["color"]
    pen.rectangle([x0, y0, x0 + w, y0 + h], fill=CARD, outline=INK, width=2)
    pen.rectangle([x0, y0, x0 + w, y0 + 8], fill=color)
    # illustration panel
    px0, py0, px1, py1 = x0 + 12, y0 + 20, x0 + w - 12, y0 + 188
    pen.rectangle([px0, py0, px1, py1], outline=(190, 192, 196), width=1)
    ARTWORK[story["art"]](pen, px0, py0, px1, py1)
    # story number badge
    bx, by = px0 + 16, py0 + 16
    pen.ellipse([bx, by, bx + 30, by + 30], fill=color, outline=CARD, width=2)
    centred(pen, bx + 15, by + 4, story["num"], typeface(18), CARD, stroke=1)
    # tag
    pen.text((x0 + 16, y0 + 200), story["tag"], font=typeface(17), fill=color,
             stroke_width=1, stroke_fill=color)
    # headline (up to 2 lines)
    hl = wrap_lines(pen, story["headline"], typeface(29), w - 32, stroke=1)
    y = y0 + 226
    for line in hl[:2]:
        pen.text((x0 + 16, y), line, font=typeface(29), fill=INK,
                 stroke_width=1, stroke_fill=INK)
        y += 36
    # subtext (up to 3 lines)
    sub = wrap_lines(pen, story["sub"], typeface(19), w - 32)
    y = y0 + 226 + 36 * len(hl[:2]) + 6
    for line in sub[:3]:
        pen.text((x0 + 16, y), line, font=typeface(19), fill=GREY)
        y += 25


def main():
    sheet = Image.new("RGB", (SIZE, SIZE), PAPER)
    pen = ImageDraw.Draw(sheet)

    # outer double border
    pen.rectangle([10, 10, SIZE - 11, SIZE - 11], outline=INK, width=3)
    pen.rectangle([18, 18, SIZE - 19, SIZE - 19], outline=INK, width=1)

    # masthead: the day, named loud and clear
    centred(pen, SIZE // 2, 34, "THE WORLD IN ONE DAY", typeface(26), INK, stroke=1)
    centred(pen, SIZE // 2, 68, "FRIDAY, 27 NOVEMBER 2026", typeface(46), RED, stroke=2)
    pen.line([(60, 128), (SIZE - 60, 128)], fill=INK, width=2)
    pen.line([(60, 134), (SIZE - 60, 134)], fill=INK, width=1)
    centred(pen, SIZE // 2, 142, "Four stories that defined the day",
            typeface(20), GREY)

    # 2 x 2 grid of stories
    cw, ch, gap = 476, 384, 16
    x0, y0 = 28, 172
    for i, story in enumerate(ITEMS):
        cx = x0 + (i % 2) * (cw + gap)
        cy = y0 + (i // 2) * (ch + gap)
        paint_story(pen, story, cx, cy, cw, ch)

    # footer repeats the date so the day is unmistakable
    centred(pen, SIZE // 2, 968, "News of Friday, 27 November 2026",
            typeface(18), GREY, stroke=1)

    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    sheet.save(os.path.join(target_dir, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
