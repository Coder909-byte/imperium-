"""Compose Dacia's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-dacia-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Skies, meadows and the river bank are crops of two Daubigny paintings. Mountains,
firs, tents, the bridge and the king's treasure are drawn by this script. No
real site is surveyed here.
"""
import cv2
import numpy as np
from scene_paint import H, W, bgr, brush, crop, fill_strokes, flames, grade, load, noise, remove, render, shadow, smoke


# A nineteenth-century cart on Daubigny's road, in the painting's own pixels.
CART = (1040, 1080, 180, 170)


def ridge(image, rng, base, height, colour, scale, floor=H):
    """One mountain line, painted down its slopes and fading into mist at the foot."""
    xs = np.linspace(-20, W + 20, 90)
    line = np.interp(np.arange(0, 90), np.arange(0, 91, scale), rng.random(90 // scale + 1)) + rng.normal(0, 0.035, 90)
    ys = base - height * (0.25 + 0.75 * line)
    polygon = list(zip(xs, ys)) + [(W + 20, floor), (-20, floor)]
    layer, slope = image.copy(), (noise(rng, 130) - 0.5) * 2.6
    fill_strokes(layer, rng, polygon, [bgr(colour) * 1.08, bgr(colour), bgr(colour) * 0.9], lambda p: (slope[int(np.clip(p[1], 0, H - 1)), int(np.clip(p[0], 0, W - 1))], 1), 6, 46, 5)
    # Broad light and shade break the line into spurs and gullies.
    spurs = cv2.GaussianBlur(noise(rng, 110), (0, 0), 3)[..., None]
    layer = np.clip(layer * (0.72 + 0.56 * spurs), 0, 1)
    mist = np.clip((np.arange(H) - base) / 90, 0, 0.55)[:, None, None]
    image[:] = layer * (1 - mist) + image * mist


def fir(image, rng, x, y, height, tone=1.0):
    brush(image, rng, (x, y), (x, y - height), bgr("#2a2017") * tone, max(2, height * 0.03), 1)
    for t in np.linspace(0.08, 0.98, max(9, int(height / 9))):
        reach = height * 0.24 * (1 - t) + 2
        for side in (-1, 1):
            droop = reach * rng.uniform(0.25, 0.55)
            brush(image, rng, (x, y - height * t), (x + side * reach * rng.uniform(0.75, 1.15), y - height * t + droop), bgr("#2c3b2a") * tone * rng.uniform(0.65, 1.25), max(2.2, height * 0.035), 0.95)


def meadow(image, rng, top, source_x=1500, source_y=1130, width=1050):
    part = crop(remove(load("road"), [CART]), source_x, source_y, width, size=(W, H - top))
    edge = np.clip(np.arange(H - top) / 26, 0, 1)[:, None, None]
    image[top:] = image[top:] * (1 - edge) + part * edge


def mountain_pass(rng):
    """The road into the mountains, and the oversized mushroom of Dio's story."""
    image = crop(load("road"), 200, 40, 1500)
    ridge(image, rng, 360, 230, "#6f8088", 9)
    ridge(image, rng, 430, 190, "#4c5d58", 6)
    meadow(image, rng, 452, 700, 1165, 1030)
    for x in np.concatenate([rng.uniform(-20, 520, 26), rng.uniform(1130, 1620, 24)]):
        away = abs(x - 800) / 800
        fir(image, rng, x, 470 + 60 * away + rng.uniform(-10, 14), 90 + 190 * away * rng.uniform(0.7, 1.1), 0.75 + 0.4 * (1 - away))
    x, y = 960, 636
    shadow(image, x + 10, y, 90, 15, 0.7)
    fill_strokes(image, rng, [(x - 26, y), (x - 20, y - 112), (x + 22, y - 112), (x + 30, y)], [bgr("#efe0c2"), bgr("#cdb48c"), bgr("#8d7654")], (0.03, 1), 5, 40, 7)
    dome = [(x + 112 * np.cos(t), y - 104 - 88 * np.sin(t)) for t in np.linspace(0, np.pi, 30)]
    under = [(x + 112 * np.cos(t), y - 104 + 20 * np.sin(t)) for t in np.linspace(np.pi, 0, 24)]
    fill_strokes(image, rng, dome + under, [bgr("#c98d55"), bgr("#a4673a"), bgr("#5f3a22")], lambda p: (p[1] - y + 200, x - p[0]), 5, 34, 8)
    fill_strokes(image, rng, under + [(x + 100, y - 106), (x - 100, y - 106)], [bgr("#e6d2ab"), bgr("#a08a66")], (0, 1), 3, 14, 7)
    # Scratches that suggest writing without pretending to quote it.
    for row, count in ((-160, 7), (-140, 10), (-120, 12)):
        for step in range(count):
            left = x + (step - count / 2) * 13
            brush(image, rng, (left, y + row), (left + rng.uniform(1, 7), y + row + rng.uniform(7, 11)), bgr("#2f1a0e"), 2.4, 0.95)
            if rng.random() < 0.55:
                brush(image, rng, (left + 7, y + row), (left + 4, y + row + 10), bgr("#2f1a0e"), 2, 0.95)
    return grade(image, rng, "#fff3e2", 0.82, 0.95)


def tent(image, rng, x, y, size, tone=1.0):
    shadow(image, x + size * 0.2, y + 3, size * 0.9, size * 0.08, 0.5)
    peak, depth = (x, y - size * 0.72), size * 0.7
    fill_strokes(image, rng, [(x + size * 0.5, y), peak, (x + depth, y - size * 0.76), (x + size * 0.5 + depth, y - size * 0.07)], [bgr("#8c7350") * tone, bgr("#5d4933") * tone], (0.5, 0.72), 5, size * 0.3)
    fill_strokes(image, rng, [(x - size * 0.5, y), peak, (x + size * 0.5, y)], [bgr("#c9ac7b") * tone, bgr("#96794f") * tone], (0.1, 1), 5, size * 0.3)
    fill_strokes(image, rng, [(x - size * 0.13, y), (x, y - size * 0.56), (x + size * 0.13, y)], [bgr("#1d150e")], (0, 1), 4, size * 0.2)


def field_hospital(rng):
    """Tents after the battle, strips of cloth on a line, and the altar."""
    image = crop(load("road"), 900, 30, 1500)
    ridge(image, rng, 350, 200, "#66757c", 8)
    ridge(image, rng, 410, 130, "#46524a", 5)
    meadow(image, rng, 430)
    for x in np.linspace(-10, 1610, 34):
        fir(image, rng, x + rng.uniform(-16, 16), 442 + rng.uniform(-6, 8), rng.uniform(60, 130), 0.85)
    for x, y, size in ((640, 470, 90), (800, 474, 96), (960, 470, 90), (150, 520, 190), (420, 512, 170), (1260, 530, 210)):
        tent(image, rng, x, y, size)
    for x in (560, 1120):
        brush(image, rng, (x, 600), (x + 3, 474), bgr("#4a3523"), 7, 1)
    brush(image, rng, (560, 484), (1120, 484), bgr("#3a2a1c"), 2.4, 1)
    for x in np.arange(580, 1110, 27):
        hang = rng.uniform(46, 92)
        colour = bgr("#7d2f3a") if rng.random() < 0.6 else bgr("#e4d8bf")
        fill_strokes(image, rng, [(x, 484), (x + 14, 484), (x + 14 + rng.uniform(-5, 9), 484 + hang), (x + rng.uniform(-4, 6), 484 + hang * 0.94)], [colour, colour * 0.75], (0.05, 1), 4, 26, 7)
    x, y = 1430, 640
    shadow(image, x, y, 100, 15, 0.65)
    stone = [bgr("#d8ccb4"), bgr("#a4967c"), bgr("#6a5f4e")]
    fill_strokes(image, rng, [(x - 66, y), (x - 66, y - 20), (x + 66, y - 20), (x + 66, y)], stone, (1, 0), 5, 40, 7)
    fill_strokes(image, rng, [(x - 48, y - 20), (x - 46, y - 116), (x + 46, y - 116), (x + 48, y - 20)], stone, (0, 1), 5, 44, 7)
    fill_strokes(image, rng, [(x - 62, y - 114), (x - 62, y - 136), (x + 62, y - 136), (x + 62, y - 114)], stone, (1, 0), 5, 40, 7)
    flames(image, rng, x, y - 134, 44, 60, 26)
    return grade(image, rng, "#f6ebdc", 0.8, 0.85)


def weapon_heap(image, rng, x, y, width):
    shadow(image, x, y, width * 0.62, 18, 0.65)
    for _ in range(70):
        px = x + rng.normal(0, 0.24) * width
        lift = max(0, 1 - abs(px - x) / (width * 0.5)) * width * 0.16
        angle, reach = rng.uniform(-0.5, 0.5) + (np.pi if rng.random() < 0.5 else 0), width * rng.uniform(0.12, 0.26)
        a = np.array([px, y - rng.uniform(0, 1) * lift])
        b = a + reach * np.array([np.cos(angle), np.sin(angle) * 0.5])
        brush(image, rng, a, b, bgr("#6d4c2e") * rng.uniform(0.7, 1.3), 4, 1)
        bend = b + reach * 0.4 * np.array([np.cos(angle - 0.7), np.sin(angle - 0.7)])
        brush(image, rng, b, bend, bgr("#aab0b0") * rng.uniform(0.7, 1.1), 5, 1)
    for px, py, r, colour in ((-0.3, -8, 34, "#6a3a2a"), (0.22, -14, 38, "#3f5a4c"), (0.02, -38, 34, "#8a6a34"), (0.4, -2, 28, "#6a3a2a")):
        centre = (int(x + px * width), int(y + py))
        cv2.ellipse(image, centre, (r, int(r * 0.6)), rng.uniform(-18, 18), 0, 360, bgr(colour).tolist(), -1, cv2.LINE_AA)
        cv2.ellipse(image, centre, (r, int(r * 0.6)), 0, 0, 360, bgr("#b08d4a").tolist(), 3, cv2.LINE_AA)
        cv2.circle(image, centre, max(4, r // 5), bgr("#c9a95e").tolist(), -1, cv2.LINE_AA)


def roman_camp(rng):
    image = crop(load("road"), 60, 60, 1450)
    ridge(image, rng, 330, 190, "#74838a", 7)
    ridge(image, rng, 400, 120, "#50605a", 5)
    meadow(image, rng, 420, 820, 1180, 980)
    for x in np.arange(70, W, 170):
        tent(image, rng, x, 456 + rng.uniform(-3, 3), 92, 0.95)
    top, foot = 446, 506
    fill_strokes(image, rng, [(-10, foot), (-10, top + 12), (W + 10, top + 12), (W + 10, foot)], [bgr("#6b5a3c"), bgr("#54472f"), bgr("#6b5a3c")], (1, 0.05), 6, 70)
    for x in np.arange(-6, W + 6, 15):
        if not 700 < x < 900:
            brush(image, rng, (x, foot - 26), (x + rng.uniform(-3, 3), top - rng.uniform(22, 34)), bgr("#7a5b3a") * rng.uniform(0.7, 1.2), 7, 1)
    fill_strokes(image, rng, [(700, foot + 2), (700, top - 20), (900, top - 20), (900, foot + 2)], [bgr("#8b7a5a"), bgr("#a08c68")], (1, 0), 5, 60)
    for x in (688, 912):
        fill_strokes(image, rng, [(x - 34, foot + 4), (x - 30, 330), (x + 30, 330), (x + 34, foot + 4)], [bgr("#8a6842"), bgr("#553c26")], (0, 1), 6, 60, 7)
        for y in (350, 392, 434):
            brush(image, rng, (x - 32, y), (x + 32, y), bgr("#3a291a"), 5, 0.9)
        fill_strokes(image, rng, [(x - 42, 334), (x, 292), (x + 42, 334)], [bgr("#6f4a30"), bgr("#3d291a")], (0.6, 1), 5, 30, 7)
    weapon_heap(image, rng, 800, 578, 330)
    return grade(image, rng, "#fff0dc", 0.8, 0.9)


def captive_hut(rng):
    """The hut at night where the Roman commander is held: one lamp, one cup."""
    image = np.ones((H, W, 3), np.float32) * bgr("#3a2a1c")
    for y in np.arange(0, 500, 44):
        fill_strokes(image, rng, [(0, y), (W, y + rng.uniform(-3, 3)), (W, y + 41), (0, y + 41)], [bgr("#6d4e33"), bgr("#85613f"), bgr("#5c412a")], (1, 0.01), 7, 170, 4)
        brush(image, rng, (0, y + 42), (W, y + 42), bgr("#1b120b"), 5, 0.9)
    for x in (300, 1290):
        fill_strokes(image, rng, [(x - 24, 510), (x - 22, 0), (x + 22, 0), (x + 24, 510)], [bgr("#7b5838"), bgr("#3e2b1a")], (0, 1), 6, 90)
    night = crop(load("road"), 1650, 60, 800, size=(230, 190))
    image[96:286, 960:1190] = night * bgr("#56688f") * 0.75
    for a, b in (((948, 90), (1202, 90)), ((948, 292), (1202, 292)), ((954, 88), (954, 294)), ((1196, 88), (1196, 294)), ((1036, 92), (1036, 290)), ((1114, 92), (1114, 290))):
        brush(image, rng, a, b, bgr("#2a1c11"), 13, 1)
    floor = crop(load("road"), 820, 1290, 700, size=(W, H - 500))
    image[500:] = floor * bgr("#a98b66") * 0.8
    shadow(image, 760, 626, 330, 24, 0.75)
    for x in (560, 950):
        fill_strokes(image, rng, [(x - 14, 626), (x - 12, 470), (x + 12, 470), (x + 14, 626)], [bgr("#7a5636"), bgr("#3e2a18")], (0, 1), 5, 50, 7)
    fill_strokes(image, rng, [(500, 474), (530, 432), (980, 432), (1012, 474)], [bgr("#93693f"), bgr("#b58450"), bgr("#6f4d2d")], (1, 0), 6, 90, 6)
    brush(image, rng, (500, 478), (1012, 478), bgr("#24160c"), 8, 0.9)
    fill_strokes(image, rng, [(620, 462), (640, 440), (770, 440), (764, 462)], [bgr("#ead9b4"), bgr("#c7b186")], (1, 0), 4, 40, 7)
    for y in (446, 452, 457):
        brush(image, rng, (650, y), (rng.uniform(730, 756), y), bgr("#3c2a18"), 1.8, 0.8)
    silver = [bgr("#dcd6c6"), bgr("#97938a"), bgr("#55524c")]
    fill_strokes(image, rng, [(846, 456), (858, 448), (858, 424), (838, 404), (836, 374), (896, 374), (894, 404), (874, 424), (874, 448), (888, 456)], silver, (0, 1), 4, 22, 9)
    cv2.ellipse(image, (866, 375), (29, 7), 0, 0, 360, bgr("#2c2119").tolist(), -1, cv2.LINE_AA)
    fill_strokes(image, rng, [(560, 450), (556, 436), (600, 434), (618, 442), (600, 452)], [bgr("#a5673d"), bgr("#6b3e22")], (1, 0), 4, 20, 8)
    light = np.zeros((H, W), np.float32)
    cv2.circle(light, (612, 420), 150, 1.0, -1)
    light = cv2.GaussianBlur(light, (0, 0), 170)[..., None]
    image = image * (0.62 + 1.9 * light) * (1 - light * 0.2 + light * bgr("#ffcf8a") * 0.3)
    image[96:286, 966:1184] *= 1.7
    flames(image, rng, 614, 440, 13, 40, 14)
    return grade(image, rng, "#ffe9cc", 0.64, 0.95)


def great_bridge(rng):
    """Stone piers and a timber deck, receding to the far bank."""
    image = crop(load("road"), 1000, 60, 1450)
    ridge(image, rng, 330, 200, "#6d7d85", 8, 372)
    ridge(image, rng, 366, 90, "#4a5a50", 6, 380)
    for y in np.arange(366, H + 12, 4):
        near = (y - 366) / (H - 366)
        for _ in range(int(56 - 26 * near)):
            x, reach = rng.uniform(-80, W), 30 + 140 * near * rng.uniform(0.3, 1)
            base = bgr("#8d9a98") * (1 - near) + bgr("#3b5558") * near
            brush(image, rng, (x, y + rng.uniform(-3, 3)), (x + reach, y + rng.uniform(-3, 3)), bgr("#cfd2c4") * rng.uniform(0.7, 1) if rng.random() < 0.1 else base * rng.uniform(0.78, 1.15), 3 + 7 * near, 0.8)
    # Perspective: each span is a fixed share smaller than the one before it.
    xs, scale, x = [], [], 40.0
    size = 1.0
    while len(xs) < 20:
        xs.append(x); scale.append(size); x += 262 * size; size *= 0.853
    deck = lambda s: 372 - 212 * s
    foot = lambda s: 374 + 250 * s
    for i in range(18, -1, -1):
        (xa, sa), (xb, sb) = (xs[i], scale[i]), (xs[i + 1], scale[i + 1])
        for lift, weight in ((0.0, 9), (0.16, 7)):
            points = []
            for t in np.linspace(0, 1, 9):
                s = sa + (sb - sa) * t
                points.append((xa + (xb - xa) * t, deck(s) + (110 * s) * (1 - np.sin(np.pi * t)) * (1 - lift) + 14 * s))
            for a, b in zip(points, points[1:]):
                brush(image, rng, a, b, bgr("#6d4a2c"), max(1.6, weight * sa), 1)
        for t in np.linspace(0.1, 0.9, 6):
            s = sa + (sb - sa) * t
            px = xa + (xb - xa) * t
            brush(image, rng, (px, deck(s) + 14 * s + 110 * s * (1 - np.sin(np.pi * t))), (px, deck(s)), bgr("#5b3d24"), max(1.4, 5 * s), 1)
        w = 30 * sa
        fill_strokes(image, rng, [(xa - w * 1.25, foot(sa)), (xa - w, deck(sa) + 112 * sa), (xa + w, deck(sa) + 112 * sa), (xa + w * 1.25, foot(sa))], [bgr("#d9c8a4"), bgr("#b09c78"), bgr("#6f624c")], (1, 0), max(2, 7 * sa), max(6, 30 * sa), 6)
        for t in np.arange(0.12, 1, 0.13):
            y = deck(sa) + 112 * sa + (foot(sa) - deck(sa) - 112 * sa) * t
            brush(image, rng, (xa - w, y), (xa + w, y), bgr("#5e523f"), max(1, 2.4 * sa), 0.6)
        shadow(image, xa + w, foot(sa), w * 1.8, max(2, 9 * sa), 0.45)
        for lift in (0, 13, 40):
            brush(image, rng, (xa, deck(sa) - lift * sa), (xb, deck(sb) - lift * sb), bgr("#8a6440") if lift else bgr("#54391f"), max(1.6, (14 if lift == 0 else 4) * sa), 1)
        for t in np.linspace(0, 1, 7):
            s = sa + (sb - sa) * t
            brush(image, rng, (xa + (xb - xa) * t, deck(s)), (xa + (xb - xa) * t, deck(s) - 42 * s), bgr("#7a5838"), max(1.2, 4 * s), 1)
    return grade(image, rng, "#fbf0de", 0.84, 0.92)


def hidden_river(rng):
    """The king's citadel burning above the stream where his gold was said to lie."""
    image = crop(load("road"), 300, 20, 1500) * bgr("#e6b08c")
    ridge(image, rng, 330, 230, "#57565c", 8)
    hill = [(480, 460), (600, 330), (720, 262), (1010, 256), (1130, 330), (1290, 460)]
    fill_strokes(image, rng, hill, [bgr("#4e5644"), bgr("#3b4336"), bgr("#2b3029")], lambda p: (p[0] - 860, 260), 7, 60, 6)
    fill_strokes(image, rng, [(716, 268), (720, 222), (1010, 216), (1014, 262)], [bgr("#a8977a"), bgr("#7d6e58")], (1, 0), 5, 30, 6)
    for x in np.arange(724, 1010, 24):
        brush(image, rng, (x, 222), (x, 264), bgr("#4b4033"), 2, 0.6)
    for x in (770, 868, 956):
        fill_strokes(image, rng, [(x - 26, 222), (x - 24, 176), (x + 24, 176), (x + 26, 222)], [bgr("#6a4a30"), bgr("#3a281a")], (0, 1), 5, 26, 7)
        fill_strokes(image, rng, [(x - 34, 180), (x, 146), (x + 34, 180)], [bgr("#4c3524"), bgr("#2a1d14")], (0.5, 1), 5, 22, 7)
    for x, width in ((800, 90), (930, 110)):
        smoke(image, rng, x, 178, width, 220, "#2d2724", 0.75, 0.4)
        flames(image, rng, x, 184, 44, 62, 34)
    bank = 440
    meadow(image, rng, bank, 1000, 1150, 1050)
    image[bank:] *= bgr("#d7b48f")
    for x in np.concatenate([rng.uniform(-10, 470, 20), rng.uniform(1240, 1610, 16)]):
        fir(image, rng, x, 462 + rng.uniform(-8, 26), rng.uniform(110, 240), 0.7)
    course = [(836, 452), (868, 476), (846, 502), (740, 532), (600, 566), (470, 612), (410, H + 10), (1300, H + 10), (1190, 640), (1090, 596), (1010, 560), (958, 528), (940, 500), (930, 474), (884, 452)]
    fill_strokes(image, rng, course, [bgr("#2e4446"), bgr("#5b7472"), bgr("#33494a")], (1, 0.12), 6, 74, 7)
    # Gold seen through the water: laid first, then crossed by the current.
    for _ in range(190):
        x, y = 820 + rng.normal(0, 95), 584 + rng.normal(0, 15)
        r = rng.uniform(4, 11)
        cv2.ellipse(image, (int(x), int(y)), (int(r), int(r * 0.55)), rng.uniform(-25, 25), 0, 360, (bgr("#d9a53f") * rng.uniform(0.55, 1.25)).clip(0, 1).tolist(), -1, cv2.LINE_AA)
    for x, y, r in ((740, 578, 30), (868, 566, 36), (962, 592, 28)):
        fill_strokes(image, rng, [(x - r * 0.5, y - r), (x - r, y - r * 0.2), (x - r * 0.4, y + r * 0.7), (x + r * 0.4, y + r * 0.7), (x + r, y - r * 0.2), (x + r * 0.5, y - r)], [bgr("#efc364"), bgr("#a8752a")], (0, 1), 4, 18, 8)
    for _ in range(150):
        x, y = rng.uniform(560, 1080), rng.uniform(534, H)
        brush(image, rng, (x, y), (x + rng.uniform(40, 120), y + rng.uniform(2, 9)), bgr("#7b9290") * rng.uniform(0.7, 1.2), 4, 0.6)
    return grade(image, rng, "#fff0de", 0.8, 0.95)


PLANES = {"mountain-pass": mountain_pass, "field-hospital": field_hospital, "roman-camp": roman_camp, "captive-hut": captive_hut, "great-bridge": great_bridge, "hidden-river": hidden_river}

if __name__ == "__main__":
    render(PLANES, 4000)
