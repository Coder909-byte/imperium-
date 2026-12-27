"""Compose Syria's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-syria-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Cole's imagined city and Daubigny's sky and ground are the painted sources.
Palmyra's columns, the siege, the camel and the river are drawn by this script.
"""
import cv2
import numpy as np
from scene_paint import CART, H, W, bgr, brush, crop, drop, fill_strokes, flames, grade, lift, load, masonry, relight, remove, render, ridge, shadow, smoke

SAND = [bgr("#f0d5a2"), bgr("#d6b27c"), bgr("#a07a4c")]
WOOD = [bgr("#8a6440"), bgr("#5a3d25"), bgr("#3a2717")]


def desert(image, rng, top, near="#c0935c", far="#e2c08c"):
    ground = crop(remove(load("road"), [CART]), 700, 1190, 980, size=(W, H - top))
    tone = ground.mean(axis=2, keepdims=True)
    tone = 0.72 + 0.9 * (tone - tone.mean())
    fall = np.linspace(0, 1, H - top, dtype=np.float32)[:, None, None]
    paint = tone * (bgr(far) * (1 - fall) + bgr(near) * fall) * 1.2
    edge = np.clip(np.arange(H - top) / 16, 0, 1)[:, None, None]
    image[top:] = image[top:] * (1 - edge) + paint * edge


def column(image, rng, x, foot, tall, broken=False):
    wide = tall * (0.21 if broken else 0.12)
    top = foot - tall
    shadow(image, x + wide * 0.8, foot, wide * 1.6, max(3, wide * 0.24), 0.5)
    fill_strokes(image, rng, [(x - wide * 0.72, foot), (x - wide * 0.72, foot - wide * 0.36), (x + wide * 0.72, foot - wide * 0.36), (x + wide * 0.72, foot)], SAND, (1, 0), max(2, wide * 0.12), wide, 7)
    shaft = [(x - wide * 0.5, foot - wide * 0.3), (x - wide * 0.42, top), (x + wide * 0.42, top + (wide * 0.7 if broken else 0)), (x + wide * 0.5, foot - wide * 0.3)]
    fill_strokes(image, rng, shaft, SAND, (0, 1), max(2, wide * 0.11), tall * 0.2, 7)
    for place in (-0.26, 0, 0.26):
        brush(image, rng, (x + place * wide, foot - wide * 0.4), (x + place * wide * 0.86, top + (wide * 0.7 if broken else 0)), bgr("#7f6240"), max(1.4, wide * 0.05), 0.35)
    if not broken:
        fill_strokes(image, rng, [(x - wide * 0.45, top), (x - wide * 0.78, top - wide * 0.55), (x + wide * 0.78, top - wide * 0.55), (x + wide * 0.45, top)], SAND, (0.3, 1), max(2, wide * 0.12), wide * 0.4, 8)


def colonnade(image, rng, start, end, foot, tall, count, taper=1.0, broken=()):
    """A street of columns under one beam, shrinking towards its far end."""
    spots = []
    for index in range(count):
        t = index / (count - 1)
        size = 1 + (taper - 1) * t
        spots.append((start + (end - start) * (t if taper == 1 else (1 - (1 - t) ** 1.0)), foot - (1 - size) * tall * 0.25, tall * size))
    for (xa, ya, ta), (xb, yb, tb) in list(zip(spots, spots[1:]))[::-1]:
        if spots.index((xa, ya, ta)) in broken or spots.index((xb, yb, tb)) in broken:
            continue
        top_a, top_b = ya - ta - ta * 0.066, yb - tb - tb * 0.066
        fill_strokes(image, rng, [(xa - ta * 0.09, top_a), (xa - ta * 0.09, top_a - ta * 0.1), (xb + tb * 0.09, top_b - tb * 0.1), (xb + tb * 0.09, top_b)], SAND, (xb - xa, top_b - top_a), max(2.5, ta * 0.018), abs(xb - xa) * 0.4, 6)
    for index in range(count - 1, -1, -1):
        x, y, size = spots[index]
        column(image, rng, x, y, size * (0.55 if index in broken else 1), index in broken)


def palm(image, rng, x, foot, tall):
    bend = rng.uniform(-0.12, 0.12) * tall
    spots = [(x + bend * t * t, foot - tall * t) for t in np.linspace(0, 1, 8)]
    for a, b in zip(spots, spots[1:]):
        brush(image, rng, a, b, bgr("#7a5a38"), max(3, tall * 0.055), 1)
    head = np.array(spots[-1])
    for angle in np.linspace(np.pi * 1.06, -np.pi * 0.06, 13):
        reach = tall * rng.uniform(0.3, 0.42)
        middle = head + reach * 0.55 * np.array([np.cos(angle), -np.sin(angle) - 0.25])
        tip = head + reach * np.array([np.cos(angle) * 1.15, -np.sin(angle) * 0.5 + 0.34])
        for a, b in ((head, middle), (middle, tip)):
            brush(image, rng, a, b, bgr("#50683a") * rng.uniform(0.65, 1.25), max(3, tall * 0.035), 0.95)


def caravan_city(rng):
    image = crop(load("city"), 560, 10, 1130, flip=True)
    ridge(image, rng, 340, 110, "#b99480", 8, 420, storm=False)
    for x in np.concatenate([rng.uniform(0, 420, 8), rng.uniform(1180, 1600, 9)]):
        palm(image, rng, x, 440 + rng.uniform(-8, 8), rng.uniform(90, 150))
    desert(image, rng, 424)
    colonnade(image, rng, 560, 1240, 476, 200, 9)
    for x in (300, 420):
        masonry(image, rng, [(x - 60, 474), (x - 60, 360), (x + 60, 360), (x + 60, 474)], SAND, 24, 46, "#8a6c47")
    colonnade(image, rng, 60, 900, 566, 330, 5, 0.62)
    # Bales and jars waiting for the next caravan.
    shadow(image, 1240, 566, 200, 15, 0.55)
    for x, y, w, h, tint in ((1080, 566, 100, 62, "#8e3b34"), (1190, 566, 108, 70, "#3f6370"), (1310, 566, 96, 58, "#b98a3c"), (1140, 500, 96, 48, "#6c3f63"), (1256, 498, 92, 46, "#9a5a34")):
        fill_strokes(image, rng, [(x, y), (x + 4, y - h), (x + w - 4, y - h), (x + w, y)], [bgr(tint) * 1.2, bgr(tint) * 0.65], (1, 0.06), 6, 44, 7)
        for side in (0.28, 0.72):
            brush(image, rng, (x + w * side, y - 2), (x + w * side, y - h + 2), bgr("#e2cc9a"), 4, 0.9)
    return grade(image, rng, "#fff1da", 0.86, 0.95)


def false_emperor(rng):
    """Antioch by torchlight: an empty purple cloak carried as a captured emperor."""
    image = crop(load("city"), 0, 240, 1200)
    grey = image.mean(axis=2, keepdims=True)
    image = (grey + (image - grey) * 0.5) * bgr("#7383ad") * 0.72
    street = 470
    floor = crop(load("room"), 330, 960, 640, size=(W, H - street)) * bgr("#5b5f78") * 0.8
    image[street:] = floor
    for depth in (0.12, 0.34, 0.62):
        brush(image, rng, (0, street + 216 * depth), (W, street + 216 * depth), bgr("#22243a"), 3, 0.5)
    lift(image, "cart")
    shadow(image, 800, 574, 250, 18, 0.7)
    fill_strokes(image, rng, [(600, 540), (612, 500), (990, 500), (1002, 540)], WOOD, (1, 0), 6, 80, 7)
    drop(image)
    for x in (650, 950):
        lift(image, "wheel" if x == 650 else "wheel-far")
        cv2.circle(image, (x, 540), 44, bgr("#241509").tolist(), 9, cv2.LINE_AA)
        for t in np.linspace(0, np.pi, 5)[:-1]:
            brush(image, rng, (x - 42 * np.cos(t), 540 - 42 * np.sin(t)), (x + 42 * np.cos(t), 540 + 42 * np.sin(t)), WOOD[0], 5, 1)
        drop(image)
    lift(image, "cloak")
    brush(image, rng, (800, 504), (800, 250), WOOD[1], 11, 1)
    brush(image, rng, (740, 300), (860, 300), WOOD[1], 9, 1)
    fill_strokes(image, rng, [(722, 318), (742, 292), (784, 274), (816, 274), (858, 292), (878, 318), (886, 400), (926, 502), (674, 502), (714, 400)], [bgr("#7f2a72"), bgr("#a2458c"), bgr("#4c1645")], (0.12, 1), 8, 90, 8)
    for x in (744, 780, 820, 856):
        brush(image, rng, (x, 306), (x + (x - 800) * 0.35, 496), bgr("#35102f"), 5, 0.5)
    brush(image, rng, (690, 498), (914, 498), bgr("#d9ae52"), 7, 1)
    for t in np.linspace(np.pi * 0.95, np.pi * 0.05, 11):
        x, y = 800 + 34 * np.cos(t), 250 - 20 * np.sin(t)
        fill_strokes(image, rng, [(x - 9, y + 5), (x, y - 14), (x + 9, y + 5)], [bgr("#e2bb58"), bgr("#a57b2c")], (0, 1), 3, 10, 8)
    drop(image)
    for x, y in ((330, 400), (470, 424), (1130, 424), (1280, 400), (180, 420), (1430, 420)):
        brush(image, rng, (x, y + 4), (x + 5, 566), WOOD[1], 8, 1)
        flames(image, rng, x, y, 26, 62, 26)
    return grade(image, rng, "#ffeedd", 0.72, 1.0)


def clubs_at_emesa(rng):
    """After the charge: iron-scaled horse armour on the ground, and plain clubs."""
    image = crop(load("road"), 900, 40, 1450) * bgr("#ffe9ca")
    ridge(image, rng, 350, 110, "#a78b77", 8, 430, storm=False)
    desert(image, rng, 404)
    for x in rng.uniform(0, W, 5):
        smoke(image, rng, x, 440, 90, 150, "#d5b88c", 0.45, 0.5)
    masonry(image, rng, [(1080, 420), (1080, 356), (1500, 356), (1500, 420)], SAND, 18, 40, "#8a6c47")
    for x in (1110, 1200, 1290, 1380, 1470):
        masonry(image, rng, [(x - 20, 420), (x - 20, 330), (x + 20, 330), (x + 20, 420)], SAND, 18, 24, "#8a6c47")
    shadow(image, 760, 566, 400, 22, 0.6)
    blanket = [(430, 560), (480, 486), (620, 462), (800, 470), (900, 510), (930, 566), (700, 580)]
    fill_strokes(image, rng, blanket, [bgr("#6d3a2c"), bgr("#3f2018")], (1, 0.1), 7, 60, 6)
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [np.array(blanket, np.int32)], 1)
    for row, y in enumerate(np.arange(466, 580, 11)):
        for x in np.arange(430 + (row % 2) * 9, 934, 18):
            if mask[int(min(y, H - 1)), int(x)]:
                shine = rng.uniform(0.65, 1.2)
                cv2.ellipse(image, (int(x), int(y)), (9, 10), 0, 0, 180, (bgr("#aab2b6") * shine).clip(0, 1).tolist(), -1, cv2.LINE_AA)
                cv2.ellipse(image, (int(x), int(y)), (9, 10), 0, 0, 180, bgr("#3c4346").tolist(), 1, cv2.LINE_AA)
    for a, b in (((960, 578), (1150, 530)), ((1010, 534), (1190, 576)), ((380, 584), (560, 596)), ((1210, 560), (1370, 540))):
        a, b = np.array(a, float), np.array(b, float)
        for t0, t1, width in ((0, 0.4, 11), (0.35, 0.75, 17), (0.7, 1, 25)):
            brush(image, rng, a + (b - a) * t0, a + (b - a) * t1, bgr("#94683c"), width, 1)
        brush(image, rng, a + (0, 6), b + (0, 10), bgr("#432a16"), 4, 0.8)
    for x in (300, 350):
        brush(image, rng, (x, 580), (x + 120, 350), WOOD[1], 6, 1)
        fill_strokes(image, rng, [(x + 114, 358), (x + 138, 312), (x + 128, 362)], [bgr("#c3cacc"), bgr("#767e81")], (0.4, -1), 3, 20, 8)
    return grade(image, rng, "#fff0d8", 0.84, 0.92)


def insult_on_the_wall(rng):
    image = crop(load("city"), 560, 10, 1130)
    ridge(image, rng, 330, 80, "#b99480", 8, 400, storm=False)
    colonnade(image, rng, 480, 1120, 300, 130, 10)
    desert(image, rng, 480)
    masonry(image, rng, [(-10, 510), (-10, 286), (W + 10, 286), (W + 10, 510)], SAND, 34, 86, "#8a6c47")
    for x in np.arange(0, W, 62):
        masonry(image, rng, [(x, 292), (x, 254), (x + 36, 254), (x + 36, 292)], SAND, 18, 36, "#8a6c47")
    for x in (270, 1330):
        masonry(image, rng, [(x - 90, 520), (x - 84, 196), (x + 84, 196), (x + 90, 520)], SAND, 34, 70, "#8a6c47")
        for step in (-84, -34, 16, 58):
            masonry(image, rng, [(x + step, 200), (x + step, 166), (x + step + 28, 166), (x + step + 28, 200)], SAND, 16, 28, "#8a6c47")
        fill_strokes(image, rng, [(x - 11, 330), (x - 11, 266), (x + 11, 266), (x + 11, 330)], [bgr("#2b1a0d")], (0, 1), 5, 24, 8)
    # One arrow, still rising, aimed at the gap where the voice came from.
    a, b = np.array([540.0, 566.0]), np.array([770.0, 330.0])
    lift(image, "arrow")
    brush(image, rng, a, b, bgr("#f1dfb4"), 6, 1)
    fill_strokes(image, rng, [b + (-9, -3), b + (24, -26), b + (5, 10)], [bgr("#d8dddd"), bgr("#7d8688")], (1, -1), 3, 16, 9)
    for t in (0.0, 0.05, 0.1):
        p = a + (b - a) * t
        brush(image, rng, p, p + (-24, 4), bgr("#a3342b"), 5, 1)
        brush(image, rng, p, p + (-2, 26), bgr("#a3342b"), 5, 1)
    drop(image)
    return grade(image, rng, "#fff1da", 0.86, 0.95)


def camel_at_the_river(rng):
    """A saddled camel by the Euphrates at night, and the boat that was too slow."""
    image = crop(load("road"), 200, 40, 1500)
    ridge(image, rng, 330, 90, "#8b8278", 8, 380)
    for y in np.arange(352, 470, 4):
        for _ in range(56):
            x = rng.uniform(-60, W)
            brush(image, rng, (x, y), (x + rng.uniform(40, 110), y + rng.uniform(-1, 2)), bgr("#8fa7ad") * rng.uniform(0.7, 1.2), 4, 0.85)
    desert(image, rng, 462, "#a27f52", "#c7a473")
    for x in rng.uniform(0, W, 44):
        for _ in range(5):
            brush(image, rng, (x, 474), (x + rng.uniform(-16, 16), 474 - rng.uniform(26, 70)), bgr("#5d6b3c") * rng.uniform(0.6, 1.2), 3, 0.9)
    fill_strokes(image, rng, [(980, 402), (1010, 440), (1330, 440), (1376, 396), (1300, 418), (1060, 420)], WOOD, (1, 0), 6, 60, 7)
    brush(image, rng, (1120, 418), (1190, 366), WOOD[0], 5, 1)
    hide, dark = [bgr("#d8a869"), bgr("#b98549"), bgr("#7c5429")], bgr("#4a2f17")
    for x, lean in ((452, -4), (492, 6), (640, -5), (676, 6)):
        lift(image, f"camel-leg-{x}")
        fill_strokes(image, rng, [(x - 13, 440), (x - 8 + lean, 516), (x - 11 + lean, 582), (x + 13 + lean, 582), (x + 8 + lean, 516), (x + 15, 440)], hide, (0, 1), 5, 46, 8)
        drop(image)
    lift(image, "camel")
    body = [(420, 410), (452, 372), (500, 366), (536, 312), (578, 300), (612, 330), (640, 368), (690, 384), (708, 420), (680, 466), (560, 480), (452, 466)]
    fill_strokes(image, rng, body, hide, (1, 0.15), 7, 54, 8)
    neck = [(676, 440), (690, 384), (724, 404), (760, 372), (770, 296), (764, 262), (796, 260), (806, 318), (798, 392), (756, 446), (706, 462)]
    fill_strokes(image, rng, neck, hide, (0.2, 1), 6, 40, 8)
    fill_strokes(image, rng, [(756, 282), (762, 246), (792, 236), (846, 254), (866, 272), (858, 288), (812, 292), (780, 296)], hide, (1, 0.25), 5, 30, 8)
    brush(image, rng, (768, 246), (762, 226), hide[1], 8, 1)
    cv2.circle(image, (802, 258), 4, dark.tolist(), -1, cv2.LINE_AA)
    brush(image, rng, (836, 278), (862, 276), dark, 2.4, 0.9)
    brush(image, rng, (422, 412), (404, 476), hide[2], 6, 1)
    fill_strokes(image, rng, [(492, 402), (520, 326), (574, 300), (622, 330), (646, 402), (600, 446), (530, 446)], [bgr("#8d2c55"), bgr("#5e1b3b")], (0.1, 1), 6, 40, 8)
    brush(image, rng, (494, 404), (532, 448), bgr("#dcb457"), 5, 1); brush(image, rng, (532, 448), (600, 448), bgr("#dcb457"), 5, 1); brush(image, rng, (600, 448), (646, 404), bgr("#dcb457"), 5, 1)
    for a, b in (((788, 288), (700, 380)), ((770, 286), (800, 292)), ((800, 292), (806, 250))):
        brush(image, rng, a, b, bgr("#b5472f"), 4, 1)
    drop(image)

    def moonlight(paint):
        grey = paint.mean(axis=2, keepdims=True)
        return (grey + (paint - grey) * 0.72) * bgr("#a3b2d6")

    image = relight(image, moonlight)
    for x, y in rng.random((90, 2)) * (W, 170):
        cv2.circle(image, (int(x), int(y)), 1, (np.array([0.8, 0.78, 0.72]) * rng.uniform(0.4, 1)).tolist(), -1, cv2.LINE_AA)
    return grade(image, rng, "#ffffff", 0.74, 1.0)


def fallen_columns(rng):
    image = crop(load("road"), 300, 20, 1500) * bgr("#f3bf98")
    ridge(image, rng, 350, 90, "#a4857a", 8, 420, storm=False)
    desert(image, rng, 410, "#a97f50", "#d8b07e")
    colonnade(image, rng, 120, 1490, 480, 230, 11, broken=(1, 4, 5, 7, 9))
    for x, y, turn, long in ((420, 560, 0.08, 190), (760, 548, -0.1, 230), (1120, 566, 0.05, 210)):
        a = np.array([x, y], float); b = a + long * np.array([np.cos(turn), np.sin(turn)])
        up = np.array([np.sin(turn), -np.cos(turn)]) * 23
        shadow(image, x + long / 2, y + 26, long * 0.56, 11, 0.55)
        fill_strokes(image, rng, [a - up, a + up, b + up, b - up], SAND, b - a, 6, 60, 8)
        for t in (0.33, 0.66):
            brush(image, rng, a + (b - a) * t - up, a + (b - a) * t + up, bgr("#6b5134"), 4, 0.8)
        cv2.ellipse(image, (int(b[0]), int(b[1])), (9, 23), np.degrees(turn), 0, 360, (SAND[2] * 0.9).tolist(), -1, cv2.LINE_AA)
    for x in (560, 1010):
        smoke(image, rng, x, 440, 60, 270, "#5c4b42", 0.55, 0.35)
    for _ in range(60):
        x, y, r = rng.uniform(80, 1520), rng.uniform(486, 600), rng.uniform(5, 15)
        fill_strokes(image, rng, [(x - r, y), (x - r * 0.4, y - r), (x + r, y - r * 0.4), (x + r * 0.7, y + r * 0.5)], [SAND[0] * 0.95, SAND[2] * 0.8], (1, 0.2), 4, 12, 5)
    return grade(image, rng, "#ffeed8", 0.84, 0.92)


PLANES = {"caravan-city": caravan_city, "false-emperor": false_emperor, "clubs-at-emesa": clubs_at_emesa, "insult-on-the-wall": insult_on_the_wall, "camel-at-the-river": camel_at_the_river, "fallen-columns": fallen_columns}

if __name__ == "__main__":
    render(PLANES, 8000)
