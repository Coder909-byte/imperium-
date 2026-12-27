"""Compose Judaea's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-judaea-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Skies come from Cole's and Daubigny's paintings, and one floor from a museum
photograph. The rock, its palace, the ramp and every object are drawn by this
script from Josephus's description. It is not a survey of Masada.
"""
import cv2
import numpy as np
from scene_paint import CART, H, W, bgr, brush, crop, drop, fill_strokes, flames, grade, lift, load, masonry, noise, relight, remove, render, ridge, shadow, smoke, tent

ROCK = [bgr("#dba66c"), bgr("#b77f4c"), bgr("#7d5231")]
WALL = [bgr("#efe0bf"), bgr("#d3bd94"), bgr("#a08a66")]
WOOD = [bgr("#8a6440"), bgr("#5a3d25"), bgr("#3a2717")]


def desert(image, rng, top, near="#b98a58", far="#d8b483"):
    ground = crop(remove(load("road"), [CART]), 700, 1190, 980, size=(W, H - top))
    tone = ground.mean(axis=2, keepdims=True)
    tone = 0.72 + 0.9 * (tone - tone.mean())
    fall = np.linspace(0, 1, H - top, dtype=np.float32)[:, None, None]
    paint = tone * (bgr(far) * (1 - fall) + bgr(near) * fall) * 1.2
    edge = np.clip(np.arange(H - top) / 16, 0, 1)[:, None, None]
    image[top:] = image[top:] * (1 - edge) + paint * edge


def mesa(image, rng, left, right, top, base, lean=0.16):
    """A flat-topped rock, cut by gullies and paler where the light strikes."""
    height = base - top
    crown = [(x, top + rng.uniform(-5, 5)) for x in np.linspace(left, right, 16)]
    outline = [(left - height * (lean + 0.5), base), (left - height * lean, top + height * 0.5)] + crown + [(right + height * lean, top + height * 0.5), (right + height * (lean + 0.5), base)]
    middle, half = (left + right) / 2, (right - left)
    before = image.copy()
    fill_strokes(image, rng, outline, ROCK, lambda p: ((p[0] - middle) / half * 0.55, 1), 8, 62, 6)
    mask = np.abs(image - before).max(axis=2, keepdims=True) > 1e-6
    ledges = noise(rng, 60)[..., None] * 0.34 + 0.8
    image[:] = np.where(mask, np.clip(image * ledges, 0, 1), image)
    for x in np.linspace(left + 20, right - 20, 15):
        start = np.array([x + rng.uniform(-12, 12), top + rng.uniform(8, 60)])
        for _ in range(5):
            end = start + (rng.uniform(-9, 9) + (x - middle) / half * 24, height * rng.uniform(0.1, 0.19))
            if end[1] > base - 20:
                break
            brush(image, rng, start, end, bgr("#5a3a24"), rng.uniform(4, 9), 0.6)
            start = end


def summit_wall(image, rng, left, right, top, tall=26, towers=7):
    masonry(image, rng, [(left, top + 6), (left, top - tall), (right, top - tall), (right, top + 6)], WALL, 12, 30, "#9a845f")
    for x in np.linspace(left + 10, right - 10, towers):
        masonry(image, rng, [(x - 15, top + 8), (x - 15, top - tall * 1.9), (x + 15, top - tall * 1.9), (x + 15, top + 8)], WALL, 14, 20, "#9a845f")


def rock_palace(rng):
    image = crop(load("city"), 560, 10, 1130, flip=True)
    ridge(image, rng, 372, 90, "#b58f7c", 8, 420, storm=False)
    for y in np.arange(384, 424, 4):
        for _ in range(60):
            x = rng.uniform(-40, W)
            brush(image, rng, (x, y), (x + 80, y + 1), bgr("#7fa3ac") * rng.uniform(0.85, 1.15), 4, 0.85)
    desert(image, rng, 420)
    mesa(image, rng, 480, 1130, 214, 560)
    summit_wall(image, rng, 520, 1120, 214)
    # Herod's terraces, stepping down the prow of the rock.
    for step, (x, y, wide) in enumerate(((372, 236, 150), (330, 326, 156), (300, 414, 160))):
        masonry(image, rng, [(x, y + 74), (x, y + 44), (x + wide, y + 44), (x + wide, y + 74)], WALL, 14, 34, "#9a845f")
        for c in np.linspace(x + 12, x + wide - 12, 7):
            brush(image, rng, (c, y + 44), (c, y + 6), bgr("#f3e6c8"), 9, 1)
            brush(image, rng, (c + 4, y + 44), (c + 4, y + 6), bgr("#a58d68"), 3, 0.8)
        fill_strokes(image, rng, [(x - 10, y + 8), (x + 4, y - 12), (x + wide - 4, y - 12), (x + wide + 10, y + 8)], [bgr("#b4603a"), bgr("#7c3d23")], (0.1, 1), 5, 18, 7)
    path = [(1190, 560), (1070, 520), (1168, 476), (1040, 436), (1130, 396), (1010, 350), (1086, 304), (1010, 262), (1044, 222)]
    for a, b in zip(path, path[1:]):
        brush(image, rng, a, b, bgr("#f0d9a8"), 6, 0.9)
    return grade(image, rng, "#fff1da", 0.84, 0.95)


def desert_camp(rng):
    image = crop(load("city"), 560, 10, 1130)
    ridge(image, rng, 360, 80, "#b9937f", 8, 430, storm=False)
    desert(image, rng, 400)
    mesa(image, rng, 560, 1080, 176, 456, 0.1)
    summit_wall(image, rng, 580, 1062, 176, 20, 6)
    for x in np.arange(-20, W + 20, 24):
        y = 474 + 8 * np.sin(x / 130)
        fill_strokes(image, rng, [(x, y + 14), (x + 2, y - 13), (x + 25, y - 14), (x + 27, y + 14)], [bgr("#d3b283"), bgr("#80603d")], (1, 0.1), 5, 18, 6)
    for x, y, size in ((130, 566, 150), (320, 556, 130), (1270, 556, 130), (1450, 566, 150)):
        tent(image, rng, x, y, size, 1.1)
    # The water had to be carried in: skins and jars, set down in the sun.
    shadow(image, 800, 578, 220, 15, 0.6)
    for x, tall in ((650, 84), (712, 96), (778, 80), (944, 92)):
        fill_strokes(image, rng, [(x - 13, 578), (x - 27, 578 - tall * 0.5), (x - 12, 578 - tall * 0.84), (x - 14, 578 - tall), (x + 14, 578 - tall), (x + 12, 578 - tall * 0.84), (x + 27, 578 - tall * 0.5), (x + 13, 578)], [bgr("#d18f5c"), bgr("#a2623a"), bgr("#6a3a20")], (0, 1), 5, 34, 8)
        cv2.ellipse(image, (x, int(578 - tall)), (14, 4), 0, 0, 360, bgr("#35190c").tolist(), -1, cv2.LINE_AA)
    for x in (846, 890):
        fill_strokes(image, rng, [(x - 26, 578), (x - 30, 552), (x - 10, 532), (x + 8, 524), (x + 12, 538), (x + 30, 556), (x + 24, 578)], [bgr("#8d6238"), bgr("#4d311a")], (0.6, 1), 5, 24, 8)
    return grade(image, rng, "#fff0d8", 0.86, 0.95)


def siege_ramp(rng):
    image = crop(load("road"), 800, 40, 1500) * bgr("#ffe9cb")
    ridge(image, rng, 380, 70, "#b48f79", 8, 430, storm=False)
    desert(image, rng, 414)
    mesa(image, rng, 860, 1500, 150, 540, 0.06)
    summit_wall(image, rng, 880, 1490, 150, 34, 6)
    slope = [(20, 566), (884, 168), (960, 168), (1040, 566)]
    fill_strokes(image, rng, slope, [bgr("#e8cfa0"), bgr("#d2af7a"), bgr("#a47e50")], lambda p: (1, -0.42 + (p[1] - 380) / 900), 8, 66, 7)
    for t in np.linspace(0.08, 0.94, 13):
        a = np.array([20 + 864 * t, 566 - 398 * t])
        brush(image, rng, a + (4, 8), a + (rng.uniform(40, 80), 40 + 44 * (1 - t)), WOOD[1], 6, 0.75)
    # The iron-plated tower near the top, with the ram's roof below it.
    foot, x = 214, 806
    lift(image, "tower")
    shadow(image, x + 10, foot + 8, 90, 10, 0.5)
    fill_strokes(image, rng, [(x - 50, foot + 14), (x - 40, 26), (x + 40, 26), (x + 50, foot - 22)], [bgr("#8f969a"), bgr("#6a7175"), bgr("#474d51")], (0, 1), 6, 46, 7)
    for y in np.arange(56, foot, 32):
        brush(image, rng, (x - 47, y + 3), (x + 47, y - 2), bgr("#2c3033"), 4, 0.9)
        for dx in np.arange(-36, 40, 18):
            cv2.circle(image, (int(x + dx), int(y - 12)), 2, bgr("#c8cdd0").tolist(), -1, cv2.LINE_AA)
    for y in (62, 126):
        fill_strokes(image, rng, [(x + 6, y + 18), (x + 6, y - 4), (x + 30, y - 4), (x + 30, y + 18)], [bgr("#15120f")], (0, 1), 4, 16, 8)
    fill_strokes(image, rng, [(600, 300), (616, 250), (752, 188), (764, 226)], [bgr("#a07548"), bgr("#5d4026")], (1, -0.45), 6, 50, 7)
    fill_strokes(image, rng, [(612, 262), (628, 232), (744, 180), (756, 200)], [bgr("#7f5a37"), bgr("#4c331e")], (0.3, 1), 5, 24, 7)
    drop(image)
    return grade(image, rng, "#fff0d8", 0.84, 0.95)


def burning_wall(rng):
    """The timber and earth wall alight, with the wind leaning on the flames."""
    image = crop(load("road"), 300, 20, 1500) * bgr("#9d6c55")
    desert(image, rng, 470, "#7e5636", "#8d6440")
    for a, b in ((-10, 420), (1180, W + 10)):
        masonry(image, rng, [(a, 540), (a, 210), (b, 210), (b, 540)], [c * bgr("#d9a67c") for c in WALL], 38, 92)
    for _ in range(60):
        x, y, r = rng.uniform(380, 1220), rng.uniform(520, 584), rng.uniform(9, 26)
        fill_strokes(image, rng, [(x - r, y + r * 0.5), (x - r * 0.7, y - r * 0.5), (x + r * 0.7, y - r * 0.6), (x + r, y + r * 0.4)], [WALL[1] * 0.8, WALL[2] * 0.6], (1, 0.1), 5, 20, 6)
    fill_strokes(image, rng, [(410, 530), (410, 270), (1190, 270), (1190, 530)], [bgr("#8a6138"), bgr("#6b4826")], (0.2, 1), 7, 40, 6)
    for y in np.arange(286, 530, 34):
        fill_strokes(image, rng, [(404, y + 13), (404, y - 13), (1196, y - 13), (1196, y + 13)], WOOD[:2], (1, 0.01), 6, 120, 6)
        brush(image, rng, (404, y + 15), (1196, y + 15), bgr("#1d120a"), 5, 0.9)
    for x in np.arange(440, 1190, 124):
        fill_strokes(image, rng, [(x - 11, 534), (x - 11, 256), (x + 11, 256), (x + 11, 534)], [WOOD[1], WOOD[2]], (0, 1), 5, 60, 7)
    for x, wide in ((540, 150), (800, 190), (1070, 150)):
        smoke(image, rng, x, 330, wide, 330, "#2a211d", 0.85, 0.5)
    for x, y, wide, tall in ((500, 430, 110, 170), (640, 350, 130, 200), (800, 440, 150, 240), (950, 340, 130, 200), (1100, 430, 110, 180)):
        flames(image, rng, x, y, wide, tall, 70)
    return grade(image, rng, "#ffeedb", 0.84, 1.0)


def ten_lots(rng):
    """Ten marked potsherds on a stone floor, beside a small lamp."""
    floor = crop(load("room"), 280, 1020, 300)
    tone = floor.mean(axis=2, keepdims=True)
    image = np.clip(0.5 + (tone - tone.mean()) * 0.5, 0, 1) * bgr("#c7a67c") * (0.8 + 0.4 * noise(rng, 180)[..., None])
    for a, b in (((0, 168), (W, 150)), ((0, 420), (W, 440)), ((0, 640), (W, 668)), ((420, 160), (380, 428)), ((1120, 154), (1160, 436)), ((760, 430), (740, 652)), ((200, 424), (150, 646)), ((1420, 438), (1470, 660)), ((800, 0), (806, 158))):
        brush(image, rng, a, b, bgr("#3d2b1a"), 9, 0.75)
    places = ((560, 270), (690, 226), (826, 262), (962, 224), (1080, 284), (520, 390), (656, 356), (800, 400), (936, 356), (1060, 408))
    for index, (x, y) in enumerate(places):
        turn = rng.uniform(0, 6.28)
        shape = [(x + r * np.cos(turn + t), y + r * 0.72 * np.sin(turn + t)) for t, r in zip(np.linspace(0, 5.4, 6), rng.uniform(40, 58, 6))]
        lift(image, f"lot-{index}")
        shadow(image, x + 7, y + 16, 54, 30, 0.6)
        clay = bgr("#c97f50") * rng.uniform(0.85, 1.15)
        fill_strokes(image, rng, shape, [clay * 1.12, clay * 0.75], (0.8, 0.5), 5, 34, 8)
        for a, b in zip(shape, shape[1:] + shape[:1]):
            brush(image, rng, a, b, bgr("#e6b48a"), 2.5, 0.7)
        # Ink strokes that mark each shard without spelling a name.
        for mark in range(3 + index % 3):
            left = x - 22 + mark * 11
            brush(image, rng, (left, y - rng.uniform(6, 12)), (left + rng.uniform(-3, 6), y + rng.uniform(4, 11)), bgr("#1d120c"), 3, 0.95)
            if rng.random() < 0.6:
                brush(image, rng, (left - 2, y - 7), (left + 8, y - 8), bgr("#1d120c"), 2.6, 0.95)
        drop(image)
    shadow(image, 1304, 372, 70, 26, 0.6)
    fill_strokes(image, rng, [(1246, 362), (1262, 336), (1320, 330), (1366, 344), (1350, 376), (1280, 386)], [bgr("#b56f42"), bgr("#653720")], (1, 0.1), 5, 30, 8)
    light = np.zeros((H, W), np.float32)
    cv2.circle(light, (1240, 330), 260, 1.0, -1)
    light = cv2.GaussianBlur(light, (0, 0), 230)[..., None]
    image = relight(image, lambda paint: paint * (0.42 + 1.3 * light) * (1 + light * (bgr("#ffd49a") - 0.6) * 0.6))
    flames(image, rng, 1250, 350, 18, 54, 18)
    return grade(image, rng, "#ffe9cc", 0.78, 0.95)


def silent_court(rng):
    """The empty court at daybreak: stores full, fires low, a cistern in the floor."""
    image = crop(load("city"), 560, 10, 1130, flip=True) * bgr("#ffd9b8")
    ridge(image, rng, 330, 70, "#b28b85", 8, 380, storm=False)
    desert(image, rng, 452, "#b88d5e", "#dcbb8b")
    masonry(image, rng, [(-10, 470), (-10, 300), (W + 10, 300), (W + 10, 470)], WALL, 34, 84, "#9a845f")
    masonry(image, rng, [(80, 486), (80, 206), (520, 206), (520, 486)], WALL, 34, 84, "#9a845f")
    for x in (170, 300, 430):
        fill_strokes(image, rng, [(x - 34, 486), (x - 34, 330), (x + 34, 330), (x + 34, 486)], [bgr("#2a1b10")], (0, 1), 6, 50, 8)
    fill_strokes(image, rng, [(60, 210), (84, 180), (516, 180), (540, 210)], WOOD, (1, 0.05), 6, 60, 7)
    masonry(image, rng, [(1080, 486), (1080, 240), (1520, 240), (1520, 486)], WALL, 34, 84, "#9a845f")
    fill_strokes(image, rng, [(1090, 246), (1130, 214), (1260, 238), (1350, 208), (1512, 246)], [bgr("#3a2a20"), bgr("#1c130d")], (1, 0.3), 6, 40, 6)
    for x in (1180, 1400):
        fill_strokes(image, rng, [(x - 36, 486), (x - 36, 330), (x + 36, 330), (x + 36, 486)], [bgr("#1a100a")], (0, 1), 6, 50, 8)
        smoke(image, rng, x, 330, 70, 250, "#4b3f39", 0.65, 0.3)
    for x in (130, 240, 362, 486):
        for dy, tall in ((0, 74),):
            foot = 532 + dy
            shadow(image, x + 6, foot, 34, 8, 0.5)
            fill_strokes(image, rng, [(x - 12, foot), (x - 27, foot - tall * 0.55), (x - 12, foot - tall * 0.86), (x - 14, foot - tall), (x + 14, foot - tall), (x + 12, foot - tall * 0.86), (x + 27, foot - tall * 0.55), (x + 12, foot)], [bgr("#cf8d5a"), bgr("#6b3b21")], (0, 1), 5, 30, 8)
    # The cistern mouth, where the survivors came out.
    cv2.ellipse(image, (800, 536), (150, 44), 0, 0, 360, WALL[1].tolist(), -1, cv2.LINE_AA)
    for t in np.linspace(0, 2 * np.pi, 22):
        a = (800 + 122 * np.cos(t), 536 + 33 * np.sin(t)); b = (800 + 152 * np.cos(t), 536 + 45 * np.sin(t))
        brush(image, rng, a, b, bgr("#8b7350"), 3, 0.8)
    cv2.ellipse(image, (800, 536), (118, 31), 0, 0, 360, bgr("#150d08").tolist(), -1, cv2.LINE_AA)
    for t in (0.0, 1.0):
        brush(image, rng, (776 + 44 * t, 562), (784 + 44 * t, 470), WOOD[0], 7, 1)
    for y in (484, 506, 528, 548):
        brush(image, rng, (780, y), (826, y), WOOD[0], 5, 1)
    return grade(image, rng, "#fff0dc", 0.84, 0.92)


PLANES = {"rock-palace": rock_palace, "desert-camp": desert_camp, "siege-ramp": siege_ramp, "burning-wall": burning_wall, "ten-lots": ten_lots, "silent-court": silent_court}

if __name__ == "__main__":
    render(PLANES, 7000)
