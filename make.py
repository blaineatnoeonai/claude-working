"""Draws the GIFs of Claude frantically working that the Claude review posts
on a pull request while it runs (see ``AnnounceReview`` in
``master/noeon_ci/review.py``).

    uv run --with pillow assets/claude-working/make.py

Pixel art drawn at 160x90 and scaled 3x. Seeded, so rerunning gives the same
files.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image
from PIL import ImageDraw

W, H, SCALE = 160, 90, 3
OUT = Path(__file__).parent

BG = (245, 240, 230)
ORANGE = (217, 119, 87)
ORANGE_DARK = (184, 92, 64)
INK = (40, 32, 28)
WHITE = (255, 255, 255)
SWEAT = (110, 170, 230)
DESK = (150, 105, 70)
DESK_DARK = (115, 78, 50)
GREY = (120, 120, 125)
GREY_LIGHT = (200, 200, 205)
SCREEN = (34, 38, 46)
CODE = [(120, 200, 140), (230, 190, 100), (140, 170, 240), (220, 120, 120), (200, 200, 210)]
COFFEE = (110, 70, 45)
RED = (210, 70, 60)

# The critter, 16x12. O body, D shade, K ink, W eye shine, . transparent.
BODY = [
    "...OOOOOOOOOO...",
    ".OOOOOOOOOOOOOO.",
    "OOOOOOOOOOOOOOOO",
    "OOO{e}OOOO{e}OOO",
    "OOO{f}OOOO{f}OOO",
    "OOOOOOOOOOOOOOOO",
    "OOOOOO{m}OOOOOO",
    "OOOOOO{n}OOOOOO",
    "OOOOOOOOOOOOOOOO",
    "DOOOOOOOOOOOOOOD",
    ".DDOOOOOOOOOODD.",
    "..DDD......DDD..",
]
EYES = {
    "wide": ("WKK", "KKK"),
    "squeeze": ("", ""),  # > <, drawn below
    "dizzy": ("KWK", "WKW"),
}
MOUTHS = {
    "open": ("KKKK", "KKKK"),
    "wobble": ("K..K", ".KK."),
}
COLORS = {"O": ORANGE, "D": ORANGE_DARK, "K": INK, "W": WHITE}


def critter(eyes="wide", mouth="open"):
    e, f = EYES[eyes]
    m, n = MOUTHS[mouth]
    if eyes == "squeeze":
        e = f = "OOO"
    rows = [r.format(e=e, f=f, m=m, n=n).replace(".", "O") if 2 <= i <= 8 else r
            for i, r in enumerate(BODY)]
    if eyes == "squeeze":
        rows[3] = "OOOKOOOOOOOOKOOO"
        rows[4] = "OOOOKOOOOOOKOOOO"
        rows[5] = "OOOKOOOOOOOOKOOO"
    return rows


def sprite(d: ImageDraw.ImageDraw, rows, x, y):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in COLORS:
                d.point((x + i, y + j), COLORS[ch])


def bang(d, x, y):
    """A pixel "!!"."""
    for dx in (0, 3):
        d.rectangle((x + dx, y, x + dx, y + 4), RED)
        d.point((x + dx, y + 6), RED)


def sweat(d, cx, cy, t, n=4, reach=14, seed=0):
    rng = random.Random(seed)
    for k in range(n):
        angle = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        phase = (t / 12 + k / n) % 1
        r = 6 + phase * reach
        x = cx + math.cos(angle) * r
        y = cy + math.sin(angle) * r + phase * phase * 10
        d.point((round(x), round(y)), SWEAT)
        d.point((round(x), round(y) - 1), SWEAT)


def motion_lines(d, x, y, h, t):
    for k in range(3):
        if (t + k) % 2 == 0:
            yy = y + 2 + k * (h // 3)
            d.line((x - 6, yy, x - 2, yy), GREY_LIGHT)


def save(name, frames, ms=70):
    big = [f.resize((W * SCALE, H * SCALE), Image.NEAREST) for f in frames]
    big[0].save(OUT / f"{name}.gif", save_all=True, append_images=big[1:], duration=ms, loop=0)


def desk(d, y=70):
    d.rectangle((0, y, W, y + 3), DESK)
    d.rectangle((0, y + 4, W, H), DESK_DARK)


def monitor(d, x0, y0, x1, y1, t, speed=3, seed=1):
    d.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), GREY)
    d.rectangle((x0, y0, x1, y1), SCREEN)
    d.rectangle(((x0 + x1) // 2 - 3, y1 + 3, (x0 + x1) // 2 + 3, y1 + 6), GREY)
    rng = random.Random(seed)
    lines = [(rng.randrange(0, 4) * 3, rng.randrange(6, x1 - x0 - 4), rng.choice(CODE)) for _ in range(40)]
    off = t * speed
    for k, (indent, length, color) in enumerate(lines):
        yy = y0 + 2 + k * 3 - off % (3 * 20)
        if y0 + 1 <= yy <= y1 - 2:
            d.line((x0 + 2 + indent, yy, min(x1 - 2, x0 + 2 + indent + length), yy), color)


def typing(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    desk(d)
    monitor(d, 86, 22, 146, 58, t, speed=4)
    d.rectangle((44, 66, 80, 69), GREY)
    for k in range(9):
        if (k * 5 + t * 3) % 7 < 3:
            d.point((46 + k * 4, 67), WHITE)
    jx, jy = (t % 2), (t // 2 % 2)
    cx, cy = 20 + jx, 55 - jy
    sprite(d, critter("wide" if t % 6 < 4 else "squeeze"), cx, cy)
    # Arms hammering the keyboard, with blur ghosts.
    for k, ghost in enumerate((GREY_LIGHT, ORANGE_DARK)):
        tt = t - (1 - k)
        for side, base in ((0, 52), (1, 66)):
            hit = base + ((tt + side) % 3) * 4
            lift = 64 if (tt + side) % 2 else 66
            d.line((cx + 14, cy + 7 + side, hit, lift), ghost)
    sweat(d, cx + 8, cy + 2, t, seed=t // 12)
    if t % 4 < 3:
        bang(d, cx + 6, cy - 12)
    return img


def papers(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    desk(d)
    # The pile of diffs, growing and wobbling.
    height = 6 + (t % 24) // 2
    for k in range(height):
        x = 104 + round(math.sin(k * 1.7 + t * 0.6) * 2)
        y = 68 - k * 2
        d.rectangle((x, y, x + 22, y + 1), WHITE if k % 2 else GREY_LIGHT)
    # Pages flying past.
    rng = random.Random(7)
    for k in range(7):
        speed = rng.uniform(5, 9)
        y = rng.randrange(6, 50)
        x = (W + 30 - (t * speed + k * 37)) % (W + 40) - 20
        wob = round(math.sin((t + k) * 1.3) * 2)
        d.rectangle((x, y + wob, x + 9, y + 11 + wob), WHITE)
        for ln in range(4):
            d.line((x + 2, y + wob + 2 + ln * 2, x + 2 + (ln * 3 + k) % 6, y + wob + 2 + ln * 2),
                   rng.choice(CODE[:4]))
        motion_lines(d, x + 14, y + wob, 11, t + k)
    # Claude, darting left and right to catch them.
    cx = 40 + round(math.sin(t * math.pi / 3) * 18)
    cy = 58 - (2 if t % 2 else 0)
    sprite(d, critter("wide" if t % 3 else "dizzy", "wobble" if t % 2 else "open"), cx, cy)
    d.line((cx + 2, cy + 4, cx - 3, cy - 4 - (t % 2) * 2), ORANGE_DARK)
    d.line((cx + 13, cy + 4, cx + 18, cy - 4 - ((t + 1) % 2) * 2), ORANGE_DARK)
    sweat(d, cx + 8, cy + 2, t, n=3, seed=3)
    return img


def coffee(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    desk(d)
    # Wall clock, hands racing.
    d.ellipse((16, 6, 36, 26), WHITE, outline=INK)
    for hand, rate, length in ((0, 0.7, 7), (1, 0.06, 5)):
        a = t * rate * math.pi - math.pi / 2
        d.line((26, 16, 26 + round(math.cos(a) * length), 16 + round(math.sin(a) * length)), INK if hand else RED)
    monitor(d, 60, 20, 112, 56, t, speed=5, seed=4)
    # Empty cups piling up.
    cups = 3 + (t % 24) // 4
    for k in range(cups):
        x = 118 + (k % 4) * 9
        y = 64 - (k // 4) * 8
        d.rectangle((x, y, x + 5, y + 5), WHITE, outline=GREY)
        d.point((x + 6, y + 2), GREY)
    # The fresh one, being downed.
    sx, sy = 40, 56 - (t % 2)
    sprite(d, critter("squeeze" if t % 4 < 2 else "wide"), 20, sy)
    lift = t % 6
    d.rectangle((sx, 58 - lift, sx + 5, 63 - lift), WHITE, outline=GREY)
    d.rectangle((sx + 1, 59 - lift, sx + 4, 60 - lift), COFFEE)
    d.line((34, sy + 7, sx, 61 - lift), ORANGE_DARK)
    for k in range(2):  # steam
        y = 52 - lift - ((t + k * 3) % 6)
        d.point((sx + 2 + k + (y % 2), y), GREY_LIGHT)
    sweat(d, 28, sy + 2, t, seed=5)
    if t % 6 < 4:
        bang(d, 26, sy - 12)
    return img


def arms(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    desk(d)
    screens = [(8, 22, 40, 44), (44, 10, 76, 32), (84, 10, 116, 32), (120, 22, 152, 44)]
    for k, s in enumerate(screens):
        monitor(d, *s, t, speed=3 + k, seed=10 + k)
    cx, cy = 72 + (t % 2), 55
    # Six arms, each jabbing at a different screen or the desk.
    targets = [(24, 46), (60, 34), (100, 34), (136, 46), (40, 68), (104, 68)]
    for k, (tx, ty) in enumerate(targets):
        jab = 0 if (t + k) % 3 else 4
        sx, sy = cx + (2 if tx < cx else 13), cy + 3 + k % 3 * 2
        ex = tx + (sx - tx) * jab // 20
        ey = ty + (sy - ty) * jab // 20
        d.line((sx, sy, ex, ey), ORANGE_DARK if (t + k) % 2 else ORANGE)
    sprite(d, critter("dizzy" if t % 8 < 2 else "wide", "wobble" if t % 4 < 2 else "open"), cx, cy)
    sweat(d, cx + 8, cy + 2, t, n=6, reach=18, seed=9)
    if t % 4 < 3:
        bang(d, cx + 6, cy - 12)
    return img


SCENES = {"typing": typing, "papers": papers, "coffee": coffee, "arms": arms}


def main():
    for name, draw in SCENES.items():
        save(name, [draw(t) for t in range(24)])


if __name__ == "__main__":
    main()
