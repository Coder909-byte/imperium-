"""Compose Germania's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-germania-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Daubigny's sky, meadow and road are the painted sources, with surface wear from
a museum photograph. Trees, wagons, fort, tent and finds are drawn here.
"""
import cv2
import numpy as np
from scene_paint import H, W, bgr, brush, crop, drop, fill_strokes, flames, grade, lamp, lift, load, meadow, noise, relight, render, ridge, shadow, smoke

WOOD = [bgr("#8a6440"), bgr("#5d4029"), bgr("#38261a")]
BARK = [bgr("#6f6252"), bgr("#463c31"), bgr("#28221c")]
BRONZE = [bgr("#d2a457"), bgr("#96692f"), bgr("#5b3c1a")]
SILVER = [bgr("#e4e7e2"), bgr("#a3acab"), bgr("#5d686b")]


def fog(image, top, bottom, colour, strength):
    ys = np.arange(H, dtype=np.float32)
    band = np.clip((ys - top) / 60, 0, 1) * np.clip((bottom - ys) / 60, 0, 1) * strength
    image[:] = image * (1 - band[:, None, None]) + bgr(colour) * band[:, None, None]


def trunk(image, rng, x, foot, wide, tone, lean=0.0):
    """A trunk that runs out of the picture, as very tall trees would."""
    shadow(image, x + wide * 0.6, foot, wide * 1.4, max(4, wide * 0.16), 0.5)
    shape = [(x - wide * 0.72, foot), (x - wide * 0.44, foot - wide * 0.8), (x - wide * 0.36 + lean * foot, -10), (x + wide * 0.36 + lean * foot, -10), (x + wide * 0.44, foot - wide * 0.8), (x + wide * 0.76, foot)]
    fill_strokes(image, rng, shape, [bark * tone for bark in BARK], (lean, -1), max(3, wide * 0.09), 90, 7)
    for _ in range(int(wide / 7)):
        y, side = rng.uniform(20, foot * 0.55), rng.choice((-1, 1))
        brush(image, rng, (x + lean * (foot - y), y), (x + side * wide * rng.uniform(1.0, 2.4), y - rng.uniform(10, 60)), BARK[1] * tone, max(2, wide * 0.1), 1)


def needles(image, rng, count, low, tone, reach=60):
    for _ in range(count):
        x, y = rng.uniform(-40, W + 40), rng.uniform(-30, low) * rng.uniform(0.2, 1)
        colour = bgr("#3f5236") * tone * rng.uniform(0.6, 1.35)
        for _ in range(9):
            a = np.array([x + rng.uniform(-34, 34), y + rng.uniform(-16, 16)])
            brush(image, rng, a, a + (rng.uniform(-1, 1) * reach * 0.6, rng.uniform(0.2, 1) * reach * 0.5), colour, 5, 0.85)


def forest(image, rng, floor, places, haze="#9aa392", tone=1.0):
    """Trunks from the far wood to the near, thickening out of the mist."""
    for x in rng.uniform(-20, W + 20, 44):
        trunk(image, rng, x, floor + rng.uniform(-8, 12), rng.uniform(9, 20), 1.35 * tone)
    fog(image, -200, floor + 40, haze, 0.55)
    needles(image, rng, 70, 200, 1.25 * tone)
    for x in rng.uniform(-20, W + 20, 13):
        trunk(image, rng, x, floor + rng.uniform(20, 40), rng.uniform(24, 38), 1.0 * tone)
    fog(image, -200, floor + 60, haze, 0.22)
    for x, foot, wide in places:
        trunk(image, rng, x, foot, wide, 0.8 * tone, rng.uniform(-0.03, 0.03))
    needles(image, rng, 60, 130, 0.8 * tone, 80)


def wheel(image, rng, x, y, size, dark=1.0):
    cv2.ellipse(image, (int(x), int(y)), (size, size), 0, 0, 360, (WOOD[2] * dark).tolist(), max(4, size // 6), cv2.LINE_AA)
    for t in np.linspace(0, np.pi, 5)[:-1]:
        reach = np.array([np.cos(t), np.sin(t)]) * size * 0.9
        brush(image, rng, np.array([x, y]) - reach, np.array([x, y]) + reach, WOOD[1] * dark, max(3, size * 0.12), 1)
    cv2.circle(image, (int(x), int(y)), max(4, size // 6), (WOOD[0] * dark).tolist(), -1, cv2.LINE_AA)


def wagon(image, rng, x, y, size, dark=1.0, load_colours=("#8d8168", "#a3563c", "#5f6f73")):
    shadow(image, x, y + size * 0.36, size * 1.2, size * 0.1, 0.6)
    for place, tint in zip((-0.5, 0.0, 0.48), load_colours):
        cx, w = x + place * size, size * 0.34
        fill_strokes(image, rng, [(cx - w, y - size * 0.4), (cx - w * 0.7, y - size * 0.86), (cx + w * 0.6, y - size * 0.9), (cx + w, y - size * 0.4)], [bgr(tint) * 1.1 * dark, bgr(tint) * 0.6 * dark], (1, 0.2), max(3, size * 0.05), size * 0.3, 8)
    fill_strokes(image, rng, [(x - size, y - size * 0.46), (x + size, y - size * 0.46), (x + size * 0.92, y - size * 0.06), (x - size * 0.92, y - size * 0.06)], [plank * dark for plank in WOOD], (1, 0), max(3, size * 0.05), size * 0.6, 8)
    brush(image, rng, (x + size * 0.9, y - size * 0.1), (x + size * 1.7, y + size * 0.2), WOOD[1] * dark, max(4, size * 0.07), 1)
    for side in (-0.6, 0.6):
        wheel(image, rng, x + side * size, y, int(size * 0.36), dark)


def dinner_in_the_tent(rng):
    image = np.full((H, W, 3), bgr("#7a5a38"), np.float32)
    fill_strokes(image, rng, [(-10, -10), (W + 10, -10), (W + 10, 470), (-10, 470)], [bgr("#8b6a42"), bgr("#c29a63"), bgr("#8b6a42")], lambda p: ((p[0] - 800) * 0.7, p[1] + 260), 13, 150, 6)
    for x in (120, 400, 640, 960, 1200, 1480):
        brush(image, rng, (800 + (x - 800) * 0.3, -10), (x, 470), bgr("#5d4227"), 7, 0.55)
    fill_strokes(image, rng, [(-10, H + 10), (-10, 456), (W + 10, 456), (W + 10, H + 10)], [bgr("#6f4a30"), bgr("#8a5d3c"), bgr("#5f3f29")], (1, 0.02), 10, 150, 6)
    wear = crop(load("room"), 280, 1020, 300).mean(axis=2, keepdims=True)
    image *= np.clip(1 + (wear - wear.mean()) * 0.8, 0.7, 1.3)
    fill_strokes(image, rng, [(786, 470), (788, -10), (812, -10), (814, 470)], WOOD, (0, 1), 6, 90, 9)
    # A couch for the governor and a couch for his guests.
    for x0, x1, tint in ((120, 520, "#8f2f2c"), (1080, 1480, "#3f5f63")):
        shadow(image, (x0 + x1) / 2, 556, 230, 14, 0.6)
        fill_strokes(image, rng, [(x0, 520), (x0, 440), (x1, 440), (x1, 520)], [bgr(tint) * 1.15, bgr(tint) * 0.65], (1, 0.03), 8, 70, 9)
        end = x0 if x0 < 800 else x1
        fill_strokes(image, rng, [(end - 34, 446), (end - 30, 376), (end + 30, 376), (end + 34, 446)], [bgr("#dcc9a0"), bgr("#a98f65")], (0.2, 1), 7, 40, 9)
        for x in (x0 + 18, x1 - 18):
            fill_strokes(image, rng, [(x - 9, 556), (x - 9, 516), (x + 9, 516), (x + 9, 556)], WOOD, (0, 1), 4, 26, 9)
        fill_strokes(image, rng, [(x0, 524), (x0, 510), (x1, 510), (x1, 524)], WOOD, (1, 0), 5, 70, 9)
    shadow(image, 800, 566, 190, 16, 0.6)
    for x in (680, 920):
        fill_strokes(image, rng, [(x - 9, 566), (x - 11, 470), (x + 11, 470), (x + 9, 566)], WOOD, (0, 1), 4, 34, 9)
    fill_strokes(image, rng, [(622, 478), (634, 448), (966, 448), (978, 478)], [bgr("#a9743f"), bgr("#7c4f29")], (1, 0), 6, 90, 9)
    for x, tint in ((700, SILVER), (780, SILVER), (890, BRONZE)):
        fill_strokes(image, rng, [(x - 17, 414), (x - 12, 436), (x + 12, 436), (x + 17, 414)], tint, (1, 0), 4, 20, 9)
        brush(image, rng, (x, 434), (x, 450), tint[1], 6, 1)
        brush(image, rng, (x - 12, 451), (x + 12, 451), tint[1], 4, 1)
    fill_strokes(image, rng, [(820, 450), (826, 436), (862, 436), (868, 450)], [bgr("#b56b42"), bgr("#7d4227")], (1, 0), 4, 20, 9)
    lamp(image, 846, 426, 9, 0.9)
    lamp(image, 800, 210, 13, 0.9)
    glow = np.zeros((H, W), np.float32)
    cv2.circle(glow, (815, 330), 380, 1.0, -1)
    glow = cv2.GaussianBlur(cv2.resize(glow, (W // 4, H // 4)), (0, 0), 55)
    image *= 0.42 + 0.85 * cv2.resize(glow, (W, H))[..., None]
    return grade(image, rng, "#ffeed4", 0.8, 0.95)


def wagons_in_the_forest(rng):
    image = crop(load("road"), 300, 20, 1500) * bgr("#dfe6dd")
    meadow(image, rng, 424)
    image[424:] *= bgr("#b9ab8c")
    forest(image, rng, 430, ((70, 560, 84), (330, 500, 52), (1290, 510, 58), (1530, 566, 90)))
    track = [(610, 470), (980, 470), (1240, H + 10), (300, H + 10)]
    fill_strokes(image, rng, track, [bgr("#7d664a"), bgr("#a08561"), bgr("#6e583f")], lambda p: ((p[0] - 795) * 0.6, 200), 9, 60, 5)
    for side in (-0.3, 0.32):
        for y in range(480, H, 6):
            wide = 185 + (y - 470) * 1.25
            brush(image, rng, (795 + side * wide, y), (795 + side * (wide + 9), y + 8), bgr("#46382a"), 5 + (y - 470) * 0.05, 0.7)
    wagon(image, rng, 640, 470, 46)
    lift(image, "wagon-far")
    wagon(image, rng, 930, 486, 62, 1.0, ("#a3563c", "#8d8168", "#c0a066"))
    drop(image)
    lift(image, "wagon")
    wagon(image, rng, 640, 552, 104, 1.0, ("#8d8168", "#5f6f73", "#a3563c"))
    drop(image)
    # A child's toy horse on wheels, dropped in the ruts.
    lift(image, "toy-horse")
    fill_strokes(image, rng, [(998, 572), (1002, 552), (1030, 550), (1036, 534), (1050, 536), (1046, 556), (1044, 572)], [bgr("#c08a52"), bgr("#84562e")], (1, 0.1), 4, 18, 9)
    for x in (1004, 1040):
        cv2.circle(image, (x, 577), 7, WOOD[2].tolist(), -1, cv2.LINE_AA)
    drop(image)
    return grade(image, rng, "#fbf4e2", 0.84, 0.9)


def storm_in_the_trees(rng):
    image = crop(load("road"), 900, 40, 1450) * bgr("#8b98a3")
    meadow(image, rng, 424)
    image[424:] *= bgr("#7a7d6e")
    forest(image, rng, 430, ((150, 540, 70), (1450, 548, 80)), "#7f8a8d", 0.8)
    for x, foot, turn, long, wide in ((420, 520, 0.24, 760, 46), (760, 580, -0.16, 700, 40)):
        a = np.array([x, foot], float)
        b = a + long * np.array([np.cos(turn), -np.sin(turn)])
        up = np.array([np.sin(turn), np.cos(turn)]) * wide / 2
        lift(image, f"tree-{x}")
        shadow(image, x + long * 0.42, foot + 14, long * 0.45, 18, 0.5)
        fill_strokes(image, rng, [a - up, a + up, b + up * 0.5, b - up * 0.5], BARK, b - a, 6, 90, 8)
        for _ in range(16):
            p = a + (b - a) * rng.uniform(0.45, 1)
            brush(image, rng, p, p + (rng.uniform(-60, 80), rng.uniform(-90, 50)), BARK[1], 6, 1)
        for _ in range(70):
            p = a + (b - a) * rng.uniform(0.55, 1.05) + rng.uniform(-60, 60, 2)
            brush(image, rng, p, p + rng.uniform(-26, 26, 2), bgr("#46583a") * rng.uniform(0.6, 1.2), 5, 0.9)
        for _ in range(9):
            brush(image, rng, a, a + (-rng.uniform(10, 46), rng.uniform(-22, 22)), bgr("#b08d5d"), 5, 1)
        drop(image)
    for x, y, turn in ((520, 566, 0.5), (930, 520, -0.4), (1090, 570, 0.2)):
        box = cv2.boxPoints(((x, y), (56, 92), np.degrees(turn) + 70))
        shadow(image, x + 6, y + 18, 58, 14, 0.5)
        fill_strokes(image, rng, box, [bgr("#a33a30"), bgr("#6d211c")], (np.cos(turn), np.sin(turn)), 6, 36, 9)
        cv2.circle(image, (x, y), 10, BRONZE[0].tolist(), -1, cv2.LINE_AA)
    for _ in range(1500):
        x, y, reach = rng.uniform(-60, W), rng.uniform(-30, H), rng.uniform(18, 46)
        brush(image, rng, (x, y), (x - reach * 0.34, y + reach), bgr("#c2ced3"), 1.5, rng.uniform(0.14, 0.4))
    fog(image, 380, 560, "#8c979a", 0.2)
    return grade(image, rng, "#eef3f5", 0.78, 0.86)


def burned_wagons(rng):
    image = crop(load("road"), 200, 40, 1500) * bgr("#c5c3bd")
    ridge(image, rng, 340, 110, "#4d5a48", 7, 430)
    meadow(image, rng, 418)
    image[418:] *= bgr("#8f8672")
    for x in (210, 330, 1330, 1460):
        trunk(image, rng, x, 470, 30, 0.8)
    needles(image, rng, 26, 110, 0.8)
    for x, y, size in ((400, 470, 60), (1130, 480, 70), (760, 540, 112)):
        smoke(image, rng, x, y - size * 0.3, size * 0.9, 330, "#4a4541", 0.75)
        wagon(image, rng, x, y, size, 0.7, ("#5b4f44", "#473d35", "#665648"))
        for _ in range(26):
            p = np.array([x + rng.uniform(-1, 1) * size, y - rng.uniform(0.1, 0.9) * size])
            brush(image, rng, p, p + rng.uniform(-10, 10, 2), bgr("#e0702c"), 2.6, 0.9)
        flames(image, rng, x - size * 0.45, y - size * 0.45, size * 0.4, size * 0.55, 18)
        flames(image, rng, x + size * 0.4, y - size * 0.5, size * 0.3, size * 0.4, 14)
    for x in rng.uniform(300, 1300, 50):
        y, r = rng.uniform(500, 600), rng.uniform(4, 12)
        brush(image, rng, (x, y), (x + r * 3, y + rng.uniform(-r, r)), bgr("#2a231d"), 5, 0.9)
    for _ in range(620):
        x, y, reach = rng.uniform(-60, W), rng.uniform(-30, H), rng.uniform(14, 36)
        brush(image, rng, (x, y), (x - reach * 0.3, y + reach), bgr("#c6cfd1"), 1.4, 0.2)
    return grade(image, rng, "#f4efe8", 0.62, 0.9)


def fort_at_night(rng):
    """The one fort that held out, and a horn like those that saved its people."""
    image = crop(load("road"), 900, 40, 1450) * bgr("#5d6d92")
    ridge(image, rng, 330, 120, "#3a4552", 7, 420)
    meadow(image, rng, 410)
    image[410:] *= bgr("#5c6884")
    for x in np.arange(300, 1310, 17):
        top = 300 + rng.uniform(-5, 5)
        fill_strokes(image, rng, [(x, 446), (x, top + 12), (x + 8, top), (x + 16, top + 12), (x + 16, 446)], [bgr("#75604a"), bgr("#43352a")], (0, 1), 4, 50, 6)
    fill_strokes(image, rng, [(270, 470), (300, 436), (1312, 436), (1344, 470)], [bgr("#4e5a42"), bgr("#39432f")], (1, 0), 7, 60, 7)
    for x in (330, 660, 950, 1280):
        for side in (-44, 44):
            brush(image, rng, (x + side, 448), (x + side * 0.9, 210), bgr("#5d4834"), 11, 1)
        for y in (236, 290):
            brush(image, rng, (x - 48, y), (x + 48, y), bgr("#6d543b"), 9, 1)
        fill_strokes(image, rng, [(x - 64, 206), (x - 40, 170), (x + 40, 170), (x + 64, 206)], [bgr("#6e4a35"), bgr("#3f2a1f")], (1, 0), 6, 40, 8)
        flames(image, rng, x, 262, 16, 36, 16)
    fill_strokes(image, rng, [(708, 448), (708, 316), (902, 316), (902, 448)], [bgr("#241a13"), bgr("#160f0a")], (0, 1), 7, 60, 8)
    fill_strokes(image, rng, [(816, 452), (816, 318), (858, 334), (858, 470)], [bgr("#6d543b"), bgr("#46341f")], (0, 1), 5, 50, 8)
    # The curved horn of a Roman trumpeter, larger than life in the grass.
    loop = [(800 + 118 * np.cos(t), 512 - 64 * np.sin(t)) for t in np.linspace(-0.35, np.pi * 1.45, 34)]
    lift(image, "horn")
    shadow(image, 800, 574, 170, 14, 0.55)
    for index, (a, b) in enumerate(zip(loop, loop[1:])):
        brush(image, rng, a, b, BRONZE[1], 17 - index * 0.32, 1)
        brush(image, rng, np.array(a) - (0, 4), np.array(b) - (0, 4), BRONZE[0] * 1.15, 6 - index * 0.1, 0.95)
    fill_strokes(image, rng, [(900, 524), (924, 542), (972, 590), (882, 592)], BRONZE, (1, 1), 6, 40, 9)
    brush(image, rng, (700, 478), (912, 552), WOOD[1], 8, 1)
    drop(image)
    for _ in range(900):
        x, y, reach = rng.uniform(-60, W), rng.uniform(-30, H), rng.uniform(16, 40)
        brush(image, rng, (x, y), (x - reach * 0.4, y + reach), bgr("#9fb0cc"), 1.4, 0.22)
    return grade(image, rng, "#eef2ff", 0.7, 0.92)


def mask_in_the_ground(rng):
    """An iron and silver cavalry mask and a scatter of coins in dug earth."""
    wear = crop(load("room"), 280, 1020, 300).mean(axis=2, keepdims=True)
    image = np.full((H, W, 3), bgr("#6a4c31"), np.float32)
    fill_strokes(image, rng, [(-20, -20), (W + 20, -20), (W + 20, H + 20), (-20, H + 20)], [bgr("#7a5838"), bgr("#8e6a45"), bgr("#6d4d31")], lambda p: (1, np.sin(p[0] / 120 + p[1] / 60)), 10, 60, 5)
    image *= np.clip(1 + (wear - wear.mean()) * 0.9, 0.6, 1.4) * (0.72 + 0.5 * noise(rng, 170)[..., None])
    for _ in range(170):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(4, 15)
        fill_strokes(image, rng, [(x - r, y), (x - r * 0.3, y - r * 0.8), (x + r, y - r * 0.2), (x + r * 0.5, y + r * 0.7)], [bgr("#a08a6b"), bgr("#5c4a38")], (1, 0.3), 3, 12, 6)
    t = np.linspace(0, 2 * np.pi, 40)
    face = [(800 + 132 * np.cos(a) * (1 - 0.13 * np.sin(a)), 316 + 186 * np.sin(a)) for a in t]
    pit = [(800 + 236 * np.cos(a), 330 + 246 * np.sin(a)) for a in t]
    fill_strokes(image, rng, pit, [bgr("#4a3422"), bgr("#33231a")], lambda p: (-(p[1] - 330), p[0] - 800), 9, 60, 7)
    lift(image, "mask")
    shadow(image, 822, 344, 146, 190, 0.6)
    fill_strokes(image, rng, face, [bgr("#b9bdb4"), bgr("#8f918a"), bgr("#5f5d57")], lambda p: ((p[1] - 316) * 0.4, 100), 7, 44, 9)
    for _ in range(80):
        a, r = rng.uniform(0, 6.28), rng.uniform(0, 1)
        p = np.array([800 + 118 * r * np.cos(a), 316 + 168 * r * np.sin(a)])
        brush(image, rng, p, p + rng.uniform(-13, 13, 2), bgr(rng.choice(["#8a5230", "#6e4428", "#a5714a"])), 6, 0.6)
    dark, light = bgr("#1c140e"), bgr("#e3e4da")
    for side in (-1, 1):
        fill_strokes(image, rng, [(800 + side * 24, 276), (800 + side * 50, 262), (800 + side * 82, 278), (800 + side * 50, 291)], [dark], (1, 0), 4, 18, 9)
        brush(image, rng, (800 + side * 18, 252), (800 + side * 56, 236), bgr("#55524b"), 7, 0.9)
        brush(image, rng, (800 + side * 56, 236), (800 + side * 94, 250), bgr("#55524b"), 6, 0.9)
        cv2.circle(image, (800 + side * 14, 366), 6, dark.tolist(), -1, cv2.LINE_AA)
    brush(image, rng, (793, 262), (788, 356), light, 9, 0.75)
    brush(image, rng, (808, 264), (816, 358), bgr("#55524b"), 8, 0.7)
    brush(image, rng, (784, 370), (818, 370), bgr("#55524b"), 6, 0.6)
    brush(image, rng, (762, 410), (838, 410), dark, 8, 1)
    brush(image, rng, (770, 424), (830, 424), light, 6, 0.5)
    brush(image, rng, (704, 226), (900, 226), bgr("#d7d9cf"), 6, 0.55)
    drop(image)
    for x, y, metal in ((430, 220, SILVER), (500, 420, SILVER), (380, 500, BRONZE), (560, 550, SILVER), (1130, 190, BRONZE), (1210, 380, SILVER), (1080, 520, SILVER), (1300, 520, BRONZE), (560, 130, BRONZE)):
        shadow(image, x + 5, y + 8, 31, 24, 0.6)
        ring = [(x + 28 * np.cos(a), y + 25 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 22)]
        fill_strokes(image, rng, ring, metal, (1, 0.4), 4, 24, 9)
        cv2.ellipse(image, (x, y), (22, 19), 0, 0, 360, (metal[2] * 0.9).tolist(), 2, cv2.LINE_AA)
        fill_strokes(image, rng, [(x - 8, y + 11), (x - 9, y - 6), (x, y - 13), (x + 8, y - 5), (x + 11, y + 2), (x + 5, y + 11)], [metal[2], metal[1]], (0, 1), 3, 12, 8)
    light_mask = np.zeros((H, W), np.float32)
    cv2.circle(light_mask, (780, 290), 340, 1.0, -1)
    light_mask = cv2.GaussianBlur(cv2.resize(light_mask, (W // 4, H // 4)), (0, 0), 55)
    image = relight(image, lambda paint: paint * (0.62 + 0.6 * cv2.resize(light_mask, (W, H))[..., None]))
    return grade(image, rng, "#fff2df", 0.8, 0.95)


PLANES = {"dinner-in-the-tent": dinner_in_the_tent, "wagons-in-the-forest": wagons_in_the_forest, "storm-in-the-trees": storm_in_the_trees, "burned-wagons": burned_wagons, "fort-at-night": fort_at_night, "mask-in-the-ground": mask_in_the_ground}

if __name__ == "__main__":
    render(PLANES, 11000)
