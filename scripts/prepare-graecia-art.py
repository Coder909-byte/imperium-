"""Compose Graecia's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-graecia-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Thomas Cole's imagined city stands in for Corinth before the war. Everything
that marks the war itself, from the money table to the burning gate, is drawn
by this script. No real site is surveyed here.
"""
import cv2
import numpy as np
from scene_paint import CART, H, W, bgr, brush, crop, drop, fill_strokes, flames, grade, lift, load, meadow, noise, remove, render, ridge, shadow, smoke, tent

STONE = [bgr("#e0cda6"), bgr("#bda57c"), bgr("#7d6a4f")]


def column(image, rng, x, foot, height, width):
    fill_strokes(image, rng, [(x - width * 0.5, foot), (x - width * 0.4, foot - height), (x + width * 0.4, foot - height), (x + width * 0.5, foot)], STONE, (0, 1), max(3, width * 0.09), height * 0.22, 7)
    for place in (-0.26, -0.08, 0.1, 0.27):
        brush(image, rng, (x + place * width, foot - 4), (x + place * width * 0.84, foot - height), bgr("#6f5d45"), max(1.6, width * 0.04), 0.4)
    fill_strokes(image, rng, [(x - width * 0.44, foot - height), (x - width * 0.72, foot - height - width * 0.3), (x + width * 0.72, foot - height - width * 0.3), (x + width * 0.44, foot - height)], STONE, (1, 0), max(3, width * 0.08), width * 0.6, 7)


def sea(image, rng, top, bottom, far="#8fa6ab", near="#3f646f"):
    for y in np.arange(top, bottom, 4):
        depth = (y - top) / max(1, bottom - top)
        for _ in range(52):
            x, reach = rng.uniform(-60, W), 30 + 70 * depth
            base = bgr(far) * (1 - depth) + bgr(near) * depth
            brush(image, rng, (x, y), (x + reach, y + rng.uniform(-2, 2)), base * rng.uniform(0.8, 1.18), 3 + 3 * depth, 0.8)


def assembly(rng):
    """The crowd in Cole's painting, standing in for a public meeting that turns ugly."""
    image = crop(load("city"), 0, 640, 1180)
    return grade(image, rng, "#ffe9cf", 0.86, 0.9)


def money_table(rng):
    """A lender's table in a colonnade, with the debts nobody may collect."""
    image = crop(load("city"), 640, 330, 760)
    image = cv2.GaussianBlur(image, (0, 0), 2.2)
    floor = 470
    pavement = crop(load("room"), 330, 960, 640, size=(W, H - floor)) * bgr("#d8b98f")
    image[floor:] = pavement
    for depth in (0.1, 0.3, 0.6):
        brush(image, rng, (0, floor + 216 * depth), (W, floor + 216 * depth), bgr("#84694b"), 3, 0.35)
    for x in (90, 470, 1140, 1510):
        column(image, rng, x, floor + 16, 440, 92)
    fill_strokes(image, rng, [(-10, 40), (-10, -10), (W + 10, -10), (W + 10, 40)], STONE, (1, 0), 8, 120, 5)
    shadow(image, 800, 596, 330, 24, 0.7)
    for x in (570, 1010):
        fill_strokes(image, rng, [(x - 18, 598), (x - 13, 436), (x + 13, 436), (x + 18, 598)], [bgr("#7d5735"), bgr("#432c19")], (0, 1), 5, 50, 7)
    fill_strokes(image, rng, [(510, 446), (540, 396), (1040, 396), (1072, 446)], [bgr("#a0703f"), bgr("#bb8850"), bgr("#7a5230")], (1, 0), 6, 90, 7)
    brush(image, rng, (510, 450), (1072, 450), bgr("#2e1c0f"), 9, 0.95)
    for x, y, tilt in ((600, 428, 0.05), (692, 420, -0.08), (650, 402, 0.02)):
        wax = [(x - 40, y - 22), (x + 40, y - 22 + 80 * tilt), (x + 42, y + 10 + 80 * tilt), (x - 38, y + 10)]
        fill_strokes(image, rng, wax, [bgr("#6a4425")], (1, 0), 4, 40, 8)
        fill_strokes(image, rng, [(a * 0.84 + x * 0.16, b * 0.72 + (y - 5) * 0.28) for a, b in wax], [bgr("#33261f"), bgr("#4a382c")], (1, 0), 3, 30, 8)
        for line in (-12, -5, 2):
            brush(image, rng, (x - 26, y + line), (x + rng.uniform(8, 26), y + line + 40 * tilt), bgr("#c9b48c"), 1.7, 0.85)
    for x, high in ((800, 6), (832, 9), (866, 4), (898, 7), (930, 3)):
        for step in range(high):
            cv2.ellipse(image, (x + int(rng.integers(-2, 3)), 430 - step * 6), (15, 6), 0, 0, 360, (bgr("#c9ccc4") * rng.uniform(0.62, 1)).tolist(), -1, cv2.LINE_AA)
            cv2.ellipse(image, (x, 430 - step * 6), (15, 6), 0, 0, 180, bgr("#54564f").tolist(), 1, cv2.LINE_AA)
    # A broken seal: the lender's scales tipped over and left.
    brush(image, rng, (972, 432), (1016, 366), bgr("#8d6a30"), 5, 1)
    brush(image, rng, (978, 382), (1048, 402), bgr("#8d6a30"), 4, 1)
    for x, y in ((980, 416), (1046, 432)):
        cv2.ellipse(image, (x, y), (20, 7), 0, 0, 360, bgr("#b98d42").tolist(), -1, cv2.LINE_AA)
    return grade(image, rng, "#ffefd9", 0.86, 0.95)


def freed_and_armed(rng):
    """Shackles on the ground and spears against the wall: freedom with conditions."""
    image = crop(load("road"), 1000, 200, 1450) * bgr("#fff0dc")
    ridge(image, rng, 330, 130, "#8c8f84", 8, 420, storm=False)
    meadow(image, rng, 440, 700, 1180, 1000)
    image[440:] = (image[440:].mean(axis=2, keepdims=True) * 0.7 + image[440:] * 0.3) * bgr("#f3cf9c")
    wall_top, wall_foot = 236, 474
    fill_strokes(image, rng, [(180, wall_foot), (180, wall_top), (1420, wall_top), (1420, wall_foot)], [bgr("#cdb48a"), bgr("#dcc69d"), bgr("#a38a65")], (1, 0), 8, 80, 6)
    for row, y in enumerate(np.arange(wall_top + 38, wall_foot, 40)):
        brush(image, rng, (182, y), (1418, y), bgr("#7b6547"), 2.4, 0.5)
        for x in np.arange(210 + (row % 2) * 44, 1410, 88):
            brush(image, rng, (x, y - 38), (x, y), bgr("#7b6547"), 2, 0.45)
    fill_strokes(image, rng, [(160, wall_top + 6), (196, wall_top - 44), (1404, wall_top - 44), (1440, wall_top + 6)], [bgr("#a9613b"), bgr("#8a4a2c")], (0.05, 1), 7, 34, 6)
    fill_strokes(image, rng, [(730, wall_foot), (730, 300), (870, 300), (870, wall_foot)], [bgr("#4e3320"), bgr("#2c1c10")], (0, 1), 6, 60, 7)
    for x in np.arange(260, 700, 34):
        foot = np.array([x + 20, wall_foot + 26])
        head = np.array([x + 44 + rng.uniform(-6, 6), 196 + rng.uniform(-12, 12)])
        brush(image, rng, foot, head, bgr("#6b4525"), 5, 1)
        fill_strokes(image, rng, [(head[0] - 7, head[1] + 4), (head[0] + 3, head[1] - 34), (head[0] + 9, head[1] + 4)], [bgr("#c4c8c4"), bgr("#7f8683")], (0, 1), 3, 20, 8)
    for x, tint in ((960, "#8e3524"), (1068, "#3e5b63"), (1176, "#8e3524"), (1284, "#a57d36")):
        shadow(image, x + 8, wall_foot + 26, 52, 9, 0.5)
        cv2.circle(image, (x, 446), 54, bgr("#8d6a35").tolist(), -1, cv2.LINE_AA)
        circle = [(x + 46 * np.cos(t), 446 + 46 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 30)]
        fill_strokes(image, rng, circle, [bgr(tint) * 1.15, bgr(tint) * 0.7], (0.4, 1), 5, 30, 8)
        cv2.circle(image, (x, 446), 11, bgr("#c9a55c").tolist(), -1, cv2.LINE_AA)
    for x, y in ((560, 560), (742, 584), (930, 556), (1090, 580)):
        shadow(image, x + 34, y + 6, 74, 11, 0.5)
        for side in (0, 84):
            cv2.ellipse(image, (x + side, y), (22, 12), 0, 25, 335, bgr("#3a3735").tolist(), 7, cv2.LINE_AA)
            cv2.ellipse(image, (x + side, y - 2), (22, 12), 0, 200, 330, bgr("#8b8780").tolist(), 2, cv2.LINE_AA)
        for step in range(5):
            cv2.ellipse(image, (x + 26 + step * 8, y + 6 + int(4 * np.sin(step))), (6, 4), step * 50, 0, 360, bgr("#45413d").tolist(), 2, cv2.LINE_AA)
    return grade(image, rng, "#fff0db", 0.86, 0.92)


def isthmus(rng):
    """The neck of land between two seas, with the Roman camp on it."""
    image = crop(load("city"), 560, 10, 1130)
    ridge(image, rng, 300, 110, "#8b9798", 7, 330, storm=False)
    sea(image, rng, 306, 400)
    ridge(image, rng, 392, 60, "#7f8463", 9, 440, storm=False)
    meadow(image, rng, 404, 1480, 1130, 1050)
    image[404:] = image[404:] * bgr("#f6d9a6")
    for side in (-1, 1):
        coast = [(800 + side * 830, 404), (800 + side * 560, 404), (800 + side * 640, 452), (800 + side * 830, 486)]
        fill_strokes(image, rng, coast, [bgr("#6f929a"), bgr("#4d737d")], (1, 0), 5, 70, 6)
    for x, y, size in ((600, 446, 62), (690, 440, 60), (780, 444, 62), (870, 440, 60), (960, 446, 62), (1050, 442, 60)):
        tent(image, rng, x, y, size)
    for x in np.arange(540, 1120, 11):
        brush(image, rng, (x, 472), (x + rng.uniform(-2, 2), 444), bgr("#7a5b3a") * rng.uniform(0.7, 1.2), 5, 1)
    for x in (640, 960):
        smoke(image, rng, x, 440, 34, 170, "#8d867c", 0.4, 0.3)
    return grade(image, rng, "#fff1dc", 0.88, 0.92)


def open_gate(rng):
    """Corinth's gate standing open under its great rock, as the fire starts."""
    image = crop(load("road"), 300, 20, 1500) * bgr("#e0a27c")
    rock = [(150, 420), (330, 300), (470, 150), (640, 92), (820, 104), (980, 84), (1130, 170), (1260, 290), (1450, 420)]
    fill_strokes(image, rng, rock, [bgr("#8c7a69"), bgr("#6c5c50"), bgr("#4a3f39")], lambda p: ((p[0] - 800) / 260, 1), 8, 70, 6)
    for x in (640, 760, 900):
        fill_strokes(image, rng, [(x - 34, 116), (x - 34, 88), (x + 34, 88), (x + 34, 116)], STONE, (1, 0), 4, 30, 6)
    for _ in range(46):
        x, y = rng.uniform(120, 1480), rng.uniform(320, 372)
        w, h = rng.uniform(40, 90), rng.uniform(34, 64)
        fill_strokes(image, rng, [(x, y + h), (x, y), (x + w, y), (x + w, y + h)], [bgr("#c9ab80"), bgr("#7d6549")], (0, 1), 5, 26, 5)
        fill_strokes(image, rng, [(x - 5, y), (x + w / 2, y - 16), (x + w + 5, y)], [bgr("#97502f"), bgr("#64321d")], (1, 0.2), 4, 20, 5)
    for x, wide, tall in ((340, 120, 260), (1120, 150, 300), (1330, 110, 230)):
        smoke(image, rng, x, 350, wide, tall, "#2c2522", 0.85, 0.35)
        flames(image, rng, x, 356, 62, 92, 46)
    meadow(image, rng, 500, 760, 1200, 900)
    image[500:] *= bgr("#dba87f")
    top, foot = 370, 520
    for a, b in ((-10, 650), (950, W + 10)):
        fill_strokes(image, rng, [(a, foot), (a, top), (b, top), (b, foot)], [bgr("#c2a67c"), bgr("#a98c66"), bgr("#c2a67c")], (1, 0), 8, 70, 7)
        for row, y in enumerate(np.arange(top + 36, foot, 36)):
            brush(image, rng, (a, y), (b, y), bgr("#5e4a35"), 2.6, 0.55)
            for x in np.arange(a + 30 + (row % 2) * 40, b, 80):
                brush(image, rng, (x, y - 34), (x, y), bgr("#5e4a35"), 2.2, 0.5)
        for x in np.arange(a + 6, b - 20, 46):
            fill_strokes(image, rng, [(x, top + 4), (x, top - 24), (x + 26, top - 24), (x + 26, top + 4)], [bgr("#c2a67c"), bgr("#8f7454")], (0, 1), 5, 20, 7)
    for x in (650, 950):
        fill_strokes(image, rng, [(x - 66, foot + 6), (x - 60, 246), (x + 60, 246), (x + 66, foot + 6)], [bgr("#d0b48a"), bgr("#a58862"), bgr("#77603f")], (1, 0), 8, 60, 7)
        for y in np.arange(284, foot, 38):
            brush(image, rng, (x - 62, y), (x + 62, y), bgr("#5e4a35"), 2.6, 0.5)
        fill_strokes(image, rng, [(x - 10, 350), (x - 10, 300), (x + 10, 300), (x + 10, 350)], [bgr("#22160d")], (0, 1), 4, 20, 8)
        for step in (-60, -20, 20):
            fill_strokes(image, rng, [(x + step, 250), (x + step, 224), (x + step + 28, 224), (x + step + 28, 250)], [bgr("#c9ad82"), bgr("#8f7454")], (0, 1), 5, 20, 7)
    fill_strokes(image, rng, [(708, 330), (708, 276), (892, 276), (892, 330)], [bgr("#c2a67c"), bgr("#9a7f5b")], (1, 0), 7, 60, 7)
    # The leaves are thrown back and nobody stands in the opening.
    fill_strokes(image, rng, [(712, 332), (888, 332), (888, foot + 4), (712, foot + 4)], [bgr("#2a1812"), bgr("#5a2c1a"), bgr("#2a1812")], (1, 0.1), 7, 50, 7)
    flames(image, rng, 800, 500, 46, 96, 40)
    for a, b in ((712, 748), (888, 852)):
        fill_strokes(image, rng, [(a, 332), (b, 350), (b, foot + 24), (a, foot + 2)], [bgr("#4a2f1a"), bgr("#2b1a0d")], (0, 1), 5, 50, 8)
    return grade(image, rng, "#fff0de", 0.84, 0.95)


def painting_on_the_ground(rng):
    """A masterpiece used as a gaming board. """
    ground = crop(remove(load("road"), [CART]), 700, 1180, 1000)
    image = (ground.mean(axis=2, keepdims=True) * 0.6 + ground * 0.4) * bgr("#ffe0b2") * 1.15
    for _ in range(60):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 26)
        fill_strokes(image, rng, [(x - r, y), (x - r * 0.4, y - r * 0.6), (x + r * 0.8, y - r * 0.4), (x + r, y + r * 0.3), (x, y + r * 0.6)], [bgr("#cbb189"), bgr("#7f6748")], (1, 0.2), 4, 16, 5)
    panel = np.float32([(360, 118), (1230, 92), (1330, 520), (250, 548)])
    shadow(image, 800, 548, 560, 26, 0.75)
    cw, ch = 900, 440
    canvas = np.zeros((H, W, 3), np.float32)
    # A real ancient wall painting stands in, lying on its side, since nobody
    # knows what the lost picture looked like.
    garden = load("room")[416:756, 722:888]
    canvas[:ch, :cw] = np.clip(cv2.resize(cv2.rotate(garden, cv2.ROTATE_90_CLOCKWISE), (cw, ch), interpolation=cv2.INTER_CUBIC), 0, 1)
    whole = [(0, 0), (cw, 0), (cw, ch), (0, ch)]
    for a, b in zip(whole, whole[1:] + whole[:1]):
        brush(canvas, rng, a, b, bgr("#b98a42"), 26, 1)
    turn = cv2.getPerspectiveTransform(np.float32(whole), panel)
    laid = cv2.warpPerspective(canvas, turn, (W, H), flags=cv2.INTER_AREA)
    mask = np.zeros((H, W), np.float32)
    cv2.fillPoly(mask, [np.round(panel * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
    image[:] = image * (1 - mask[..., None]) + laid * mask[..., None]
    for x, y, r, pips in ((880, 420, 24, 5), (960, 452, 26, 2), (820, 470, 25, 6)):
        lift(image, f"die-{pips}")
        shadow(image, x + 6, y + r * 0.9, r * 1.4, 7, 0.6)
        fill_strokes(image, rng, [(x - r, y + r * 0.7), (x - r, y - r * 0.5), (x + r, y - r * 0.5), (x + r, y + r * 0.7)], [bgr("#f0e2c4"), bgr("#c8b48e")], (0, 1), 4, 20, 8)
        fill_strokes(image, rng, [(x - r, y - r * 0.5), (x - r * 0.5, y - r * 1.05), (x + r * 1.45, y - r * 1.05), (x + r, y - r * 0.5)], [bgr("#fff3d8")], (1, 0), 4, 20, 8)
        fill_strokes(image, rng, [(x + r, y + r * 0.7), (x + r, y - r * 0.5), (x + r * 1.45, y - r * 1.05), (x + r * 1.45, y + r * 0.1)], [bgr("#9c8865")], (0, 1), 4, 20, 8)
        spots = {2: [(-1, -1), (1, 1)], 5: [(-1, -1), (1, 1), (0, 0), (-1, 1), (1, -1)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}[pips]
        for px, py in spots:
            cv2.circle(image, (int(x + px * r * 0.5), int(y + r * 0.1 + py * r * 0.36)), 3, bgr("#2b1d12").tolist(), -1, cv2.LINE_AA)
        drop(image)
    fill_strokes(image, rng, [(1010, 372), (1000, 326), (1050, 322), (1046, 370)], [bgr("#b56a3c"), bgr("#70391d")], (0, 1), 4, 20, 8)
    cv2.ellipse(image, (1025, 325), (25, 7), 0, 0, 360, bgr("#2c1610").tolist(), -1, cv2.LINE_AA)
    return grade(image, rng, "#fff0da", 0.84, 0.95)


PLANES = {"assembly": assembly, "money-table": money_table, "freed-and-armed": freed_and_armed, "isthmus": isthmus, "open-gate": open_gate, "painting-on-the-ground": painting_on_the_ground}

if __name__ == "__main__":
    render(PLANES, 5000)
