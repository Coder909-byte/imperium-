"""Compose Hispania's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-hispania-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Skies and ground are crops of Daubigny's landscape. Numantia, the siege works
and every object are drawn by this script from Appian's words, not surveyed.
"""
import cv2
import numpy as np
from scene_paint import H, W, bgr, brush, crop, drop, fill_strokes, flames, grade, lamp, lift, load, masonry, meadow, render, ridge, shadow, smoke, tent

EARTH = [bgr("#c9a46d"), bgr("#a8834f"), bgr("#7a5c37")]
STONE = [bgr("#cdb48a"), bgr("#ae9269"), bgr("#7f6749")]
WOOD = [bgr("#8a6440"), bgr("#5a3d25"), bgr("#3a2717")]


def dry_ground(image, rng, top, tint="#f4d08f", **place):
    meadow(image, rng, top, **place)
    ground = image[top:]
    ground[:] = (ground.mean(axis=2, keepdims=True) * 0.72 + ground * 0.28) * bgr(tint) * 1.25


def town(image, rng, base, left=560, right=1040, top=250, houses=26):
    """Numantia: a small walled town on a low hill."""
    hill = [(left - 260, base), (left - 60, top + 70), (left, top + 34), (right, top + 28), (right + 70, top + 66), (right + 280, base)]
    fill_strokes(image, rng, hill, [bgr("#b29a62"), bgr("#99824f"), bgr("#7c683f")], lambda p: ((p[0] - 800) / 300, 1), 7, 54, 6)
    for _ in range(houses):
        x, y = rng.uniform(left + 14, right - 60), top + rng.uniform(-24, 18)
        w, h = rng.uniform(34, 58), rng.uniform(24, 36)
        fill_strokes(image, rng, [(x, y + h), (x, y), (x + w, y), (x + w, y + h)], [bgr("#bb9b6e"), bgr("#7d6443")], (0, 1), 4, 20, 5)
        fill_strokes(image, rng, [(x - 5, y + 2), (x + w * 0.5, y - 20), (x + w + 5, y + 2)], [bgr("#9a7c48"), bgr("#5f4a2b")], (0.4, 1), 4, 18, 6)
    masonry(image, rng, [(left - 6, top + 58), (left - 2, top + 22), (right + 4, top + 18), (right + 8, top + 54)], STONE, 14, 32)


def palisade(image, rng, start, end, foot, tall):
    for x in np.arange(start, end, 13):
        brush(image, rng, (x, foot), (x + rng.uniform(-2, 2), foot - tall * rng.uniform(0.92, 1.08)), WOOD[0] * rng.uniform(0.65, 1.15), 7, 1)


def watchtower(image, rng, x, foot, tall, flag=None):
    wide = tall * 0.2
    shadow(image, x + wide * 0.6, foot, wide * 1.7, max(4, tall * 0.04), 0.5)
    for side in (-1, 1):
        brush(image, rng, (x + side * wide, foot), (x + side * wide * 0.8, foot - tall), WOOD[1], max(4, tall * 0.05), 1)
    for t in (0.18, 0.42):
        brush(image, rng, (x - wide, foot - tall * t), (x + wide, foot - tall * (t + 0.2)), WOOD[0], max(3, tall * 0.025), 1)
        brush(image, rng, (x + wide, foot - tall * t), (x - wide, foot - tall * (t + 0.2)), WOOD[2], max(3, tall * 0.025), 1)
    fill_strokes(image, rng, [(x - wide * 1.25, foot - tall * 0.66), (x - wide * 1.25, foot - tall * 0.94), (x + wide * 1.25, foot - tall * 0.94), (x + wide * 1.25, foot - tall * 0.66)], WOOD[:2], (0, 1), max(3, tall * 0.03), tall * 0.14, 7)
    fill_strokes(image, rng, [(x - wide * 1.5, foot - tall * 0.93), (x, foot - tall * 1.16), (x + wide * 1.5, foot - tall * 0.93)], [bgr("#7a5a35"), bgr("#463120")], (0.5, 1), max(3, tall * 0.03), tall * 0.1, 7)
    if flag:
        top = foot - tall * 1.52
        brush(image, rng, (x, foot - tall * 1.12), (x, top), WOOD[2], max(3, tall * 0.018), 1)
        cloth = [(x, top), (x + tall * 0.26, top + tall * 0.035), (x + tall * 0.23, top + tall * 0.1), (x + tall * 0.27, top + tall * 0.16), (x, top + tall * 0.15)]
        fill_strokes(image, rng, cloth, [bgr(flag) * 1.15, bgr(flag) * 0.75], (1, 0.15), 4, tall * 0.1, 8)


def refused_general(rng):
    image = crop(load("road"), 700, 60, 1500)
    ridge(image, rng, 330, 130, "#8f927f", 8, 420, storm=False)
    town(image, rng, 480, 470, 1130, 196, 34)
    dry_ground(image, rng, 452, source_x=640, source_y=1170, width=980)
    left, right, foot = 640, 960, 470
    masonry(image, rng, [(left - 190, foot + 6), (left - 190, 330), (left, 330), (left, foot + 6)], STONE)
    masonry(image, rng, [(right, foot + 6), (right, 330), (right + 190, 330), (right + 190, foot + 6)], STONE)
    for x in (left, right):
        masonry(image, rng, [(x - 52, foot + 10), (x - 46, 262), (x + 46, 262), (x + 52, foot + 10)], STONE, 34, 60)
    fill_strokes(image, rng, [(left + 46, 330), (left + 46, 288), (right - 46, 288), (right - 46, 330)], WOOD, (1, 0), 7, 70, 7)
    for a, b in ((left + 50, 798), (802, right - 50)):
        fill_strokes(image, rng, [(a, foot + 6), (a, 330), (b, 330), (b, foot + 6)], [WOOD[1], WOOD[2]], (0, 1), 7, 70, 8)
        for y in (356, 440):
            brush(image, rng, (a, y), (b, y), bgr("#8b7a5c"), 7, 1)
    # A stake with cut ropes: the general was left here and nobody came out.
    shadow(image, 806, 566, 90, 13, 0.6)
    fill_strokes(image, rng, [(792, 566), (796, 440), (816, 440), (820, 566)], WOOD, (0, 1), 5, 50, 8)
    for y in (486, 498, 510):
        brush(image, rng, (788, y), (824, y + 4), bgr("#d8bf8c"), 5, 1)
    for a, b in (((822, 500), (872, 552)), ((872, 552), (922, 560)), ((790, 508), (742, 556)), ((742, 556), (700, 562))):
        brush(image, rng, a, b, bgr("#d8bf8c"), 5, 1)
    return grade(image, rng, "#fff0d8", 0.82, 0.92)


def one_cup(rng):
    """The kit each soldier was allowed: a spit, a kettle and a cup."""
    image = crop(load("road"), 300, 80, 1450)
    ridge(image, rng, 330, 130, "#8b8c7c", 7, 420, storm=False)
    dry_ground(image, rng, 404, source_x=1450, source_y=1130, width=1050)
    for x, y, size in ((130, 440, 130), (330, 432, 110), (1240, 432, 110), (1440, 440, 130)):
        tent(image, rng, x, y, size)
    shadow(image, 800, 556, 250, 24, 0.7)
    for _ in range(18):
        x = 800 + rng.normal(0, 92)
        fill_strokes(image, rng, [(x - 26, 560), (x - 18, 540), (x + 16, 538), (x + 26, 556)], [bgr("#8f8676"), bgr("#4d463c")], (1, 0.1), 5, 20, 6)
    for a, b in (((720, 548), (880, 520)), ((728, 518), (874, 550)), ((760, 552), (842, 508))):
        brush(image, rng, a, b, WOOD[1], 15, 1)
    flames(image, rng, 800, 532, 150, 130, 80)
    for x in (630, 970):
        brush(image, rng, (x, 566), (x + (6 if x < 800 else -6), 336), WOOD[1], 11, 1)
        brush(image, rng, (x, 350), (x - 18, 322), WOOD[1], 8, 1)
        brush(image, rng, (x, 350), (x + 18, 322), WOOD[1], 8, 1)
    lift(image, "boar")
    brush(image, rng, (580, 340), (1026, 340), bgr("#6d6a66"), 7, 1)
    fill_strokes(image, rng, [(704, 344), (690, 326), (700, 306), (790, 300), (850, 310), (862, 332), (840, 352), (760, 356)], [bgr("#a85f33"), bgr("#7c3f20"), bgr("#54290f")], (1, 0.1), 6, 40, 8)
    drop(image)
    lift(image, "kettle")
    fill_strokes(image, rng, [(1110, 566), (1092, 520), (1104, 478), (1230, 478), (1242, 520), (1224, 566)], [bgr("#d5a14a"), bgr("#9b6b27"), bgr("#5b3b14")], (0.05, 1), 6, 40, 8)
    cv2.ellipse(image, (1167, 478), (64, 13), 0, 0, 360, bgr("#2a1a0c").tolist(), -1, cv2.LINE_AA)
    cv2.ellipse(image, (1167, 474), (66, 66), 0, 190, 350, bgr("#8d6a30").tolist(), 6, cv2.LINE_AA)
    drop(image)
    lift(image, "cup")
    fill_strokes(image, rng, [(420, 566), (408, 502), (482, 502), (470, 566)], [bgr("#c08852"), bgr("#7b4a27")], (0, 1), 5, 30, 8)
    cv2.ellipse(image, (445, 502), (37, 9), 0, 0, 360, bgr("#2c190c").tolist(), -1, cv2.LINE_AA)
    drop(image)
    return grade(image, rng, "#ffeed6", 0.82, 0.95)


def ring_wall(rng):
    image = crop(load("road"), 1000, 60, 1450)
    ridge(image, rng, 300, 110, "#8f927f", 8, 400, storm=False)
    town(image, rng, 420, 590, 1010, 214, 26)
    dry_ground(image, rng, 392, source_x=1480, source_y=1130, width=1050)
    # The far side of the circuit, then the near wall and its ditch.
    palisade(image, rng, 60, 1560, 414, 20)
    for x in np.arange(90, 1560, 164):
        watchtower(image, rng, x, 416, 58)
    fill_strokes(image, rng, [(-10, 566), (-10, 536), (W + 10, 536), (W + 10, 566)], [bgr("#4a3420"), bgr("#33230f")], (1, 0.05), 7, 90, 6)
    masonry(image, rng, [(-10, 536), (-10, 474), (W + 10, 474), (W + 10, 536)], EARTH, 22, 60, "#5f4527")
    palisade(image, rng, -6, W + 6, 480, 40)
    for x, flag in ((190, None), (610, None), (1030, "#b3261e"), (1450, None)):
        watchtower(image, rng, x, 532, 170, flag)
    return grade(image, rng, "#ffefd6", 0.82, 0.92)


def bladed_river(rng):
    image = crop(load("road"), 500, 40, 1450)
    ridge(image, rng, 320, 150, "#7f8576", 8, 400, storm=False)
    dry_ground(image, rng, 356, source_x=1480, source_y=1130, width=1050)
    river = [(520, 356), (1060, 356), (1330, 440), (1560, H + 10), (40, H + 10), (270, 440)]
    fill_strokes(image, rng, river, [bgr("#4b6a6e"), bgr("#7d9896"), bgr("#466468")], (1, 0.03), 6, 80, 8)
    for _ in range(90):
        x, y = rng.uniform(300, 1290), rng.uniform(366, H)
        brush(image, rng, (x, y), (x + rng.uniform(30, 110), y + rng.uniform(-2, 3)), bgr("#c3cfc6") * rng.uniform(0.7, 1.05), 3, 0.7)
    for x in (190, 1410):
        watchtower(image, rng, x, 500, 250)
    for y, left, right, size in ((420, 300, 1300, 0.7), (510, 210, 1390, 1.05)):
        for x in (left, right):
            brush(image, rng, (x, y), (190 if x < 800 else 1410, 470), bgr("#c4aa78"), 5 * size, 1)
        lift(image, "beams-far" if y == 420 else "beams-near")
        steps = 4
        width = (right - left) / steps
        for i in range(steps):
            a, b = left + i * width + 16, left + (i + 1) * width - 16
            sag = 14 * np.sin(np.pi * (i + 0.5) / steps)
            fill_strokes(image, rng, [(a, y + sag + 15 * size), (a, y + sag - 15 * size), (b, y + sag - 15 * size), (b, y + sag + 15 * size)], WOOD, (1, 0.02), 6 * size, 90, 7)
            brush(image, rng, (a - 30, y + sag), (a + 4, y + sag), bgr("#c4aa78"), 5 * size, 1)
            for x in np.arange(a + 20, b - 8, 40 * size):
                lean = rng.uniform(-10, 10)
                fill_strokes(image, rng, [(x - 6 * size, y + sag - 12 * size), (x + lean, y + sag - 58 * size), (x + 7 * size, y + sag - 12 * size)], [bgr("#e3e6e0"), bgr("#8b9393")], (lean, -40), 3, 22, 8)
                fill_strokes(image, rng, [(x + 12, y + sag + 12 * size), (x + 16 + lean, y + sag + 44 * size), (x + 24, y + sag + 12 * size)], [bgr("#aab1ae"), bgr("#626a6a")], (lean, 40), 3, 18, 8)
        drop(image)
    return grade(image, rng, "#fff0db", 0.84, 0.92)


def night_crossing(rng):
    """The sectional bridge laid over the Roman wall on a cloudy night."""
    image = crop(load("road"), 200, 40, 1500)
    ridge(image, rng, 330, 140, "#6f7a78", 8)
    dry_ground(image, rng, 430, source_x=1480, source_y=1130, width=1050)
    masonry(image, rng, [(-10, 500), (-10, 360), (W + 10, 360), (W + 10, 500)], EARTH, 28, 70, "#5f4527")
    palisade(image, rng, -6, 620, 366, 44)
    palisade(image, rng, 1010, W + 6, 366, 44)
    for x in (150, 1440):
        watchtower(image, rng, x, 500, 250)
    shadow(image, 830, 560, 330, 24, 0.7)
    fill_strokes(image, rng, [(560, 590), (720, 344), (950, 344), (1130, 590)], WOOD, (0.02, 1), 8, 80, 7)
    for t in np.linspace(0.04, 0.98, 14):
        a, b = 560 + 160 * t, 1130 - 180 * t
        y = 590 - 246 * t
        brush(image, rng, (a, y), (b, y), bgr("#a97e50") * (1.1 - 0.3 * t), 7, 0.95)
    for a, b in (((560, 590), (720, 344)), ((1130, 590), (950, 344))):
        brush(image, rng, a, b, WOOD[2], 12, 1)
    for x, y in ((760, 640), (820, 616), (884, 642), (940, 618), (700, 618)):
        cv2.ellipse(image, (x, y), (13, 9), 0, 200, 520, bgr("#59401f").tolist(), 5, cv2.LINE_AA)
    grey = image.mean(axis=2, keepdims=True)
    image = (grey + (image - grey) * 0.5) * bgr("#8fa3cc") * 0.8
    for x in (150, 1440):
        lamp(image, x, 304, 9, 1)
    for x in (330, 1250):
        lamp(image, x, 336, 5, 0.8)
    return grade(image, rng, "#ffffff", 0.7, 1.0)


def bare_hill(rng):
    """The hill after the town was pulled down."""
    image = crop(load("road"), 300, 20, 1500) * bgr("#f0bd94")
    ridge(image, rng, 330, 120, "#8a7f78", 8, 420, storm=False)
    hill = [(120, 520), (420, 330), (620, 284), (1010, 280), (1210, 334), (1490, 520)]
    fill_strokes(image, rng, hill, [bgr("#a98a58"), bgr("#8c7046"), bgr("#6b5334")], lambda p: ((p[0] - 800) / 300, 1), 7, 60, 6)
    dry_ground(image, rng, 470, "#e3b07c", source_x=640, source_y=1170, width=980)
    for x, y, w, h in ((560, 318, 90, 26), (700, 300, 110, 18), (860, 304, 84, 30), (990, 322, 100, 16), (640, 366, 120, 22), (820, 372, 90, 14), (980, 380, 120, 24)):
        masonry(image, rng, [(x, y + h), (x, y + rng.uniform(0, 8)), (x + w * 0.5, y + rng.uniform(4, 12)), (x + w, y), (x + w, y + h)], STONE, 11, 26)
    for _ in range(90):
        x = rng.normal(800, 250)
        y = rng.uniform(330, 560)
        r = rng.uniform(4, 13)
        fill_strokes(image, rng, [(x - r, y), (x - r * 0.3, y - r * 0.8), (x + r, y - r * 0.2), (x + r * 0.6, y + r * 0.5)], [bgr("#c9ad82"), bgr("#6f583b")], (1, 0.2), 3, 10, 5)
    for x in (600, 960):
        smoke(image, rng, x, 320, 50, 230, "#5a4b43", 0.5, 0.35)
    # Surrendered arms on the ground where the survivors came out.
    shadow(image, 800, 566, 210, 16, 0.6)
    for _ in range(34):
        x, y, angle = 800 + rng.normal(0, 85), 556 + rng.uniform(-12, 8), rng.uniform(-0.35, 0.35)
        reach = rng.uniform(34, 66)
        brush(image, rng, (x - reach, y - reach * angle), (x + reach, y + reach * angle), bgr("#a6aaa4") * rng.uniform(0.6, 1.1) if rng.random() < 0.5 else WOOD[0] * rng.uniform(0.7, 1.2), 5, 1)
    for x, tint in ((716, "#7a3426"), (806, "#a07a3a"), (890, "#4a5a4a")):
        cv2.ellipse(image, (x, 548), (36, 20), 0, 0, 360, bgr(tint).tolist(), -1, cv2.LINE_AA)
        cv2.ellipse(image, (x, 548), (36, 20), 0, 0, 360, bgr("#c0a060").tolist(), 3, cv2.LINE_AA)
        cv2.circle(image, (x, 546), 7, bgr("#d5b56c").tolist(), -1, cv2.LINE_AA)
    return grade(image, rng, "#ffeed8", 0.82, 0.92)


PLANES = {"refused-general": refused_general, "one-cup": one_cup, "ring-wall": ring_wall, "bladed-river": bladed_river, "night-crossing": night_crossing, "bare-hill": bare_hill}

if __name__ == "__main__":
    render(PLANES, 6000)
