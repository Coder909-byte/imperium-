"""Compose Asia's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-asia-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Cole's city and sky, Daubigny's sky and ground and a museum photograph are the
sources. The temple, workshop, theatre and crowd are drawn by this script.
"""
import cv2
import numpy as np
from scene_paint import CART, H, W, bgr, brush, crop, drop, fill_strokes, flames, grade, lift, load, masonry, noise, remove, render, ridge, shadow, relight

MARBLE = [bgr("#f3ead6"), bgr("#dccfb2"), bgr("#ab9b7d")]
SILVER = [bgr("#f0f3f2"), bgr("#b4bfc3"), bgr("#6d7a82")]
WOOD = [bgr("#94683f"), bgr("#6b4727"), bgr("#3f2916")]
CLOTHS = ["#a8493c", "#c79a4a", "#5b7a86", "#8a5a72", "#6f7f4c", "#d8c8a4", "#7f5a3c", "#b9734a"]
STAGE = (800, 560)


def ground(image, top, tint="#cfb086"):
    part = crop(remove(load("road"), [CART]), 700, 1190, 980, size=(W, H - top))
    tone = part.mean(axis=2, keepdims=True)
    edge = np.clip(np.arange(H - top) / 14, 0, 1)[:, None, None]
    image[top:] = image[top:] * (1 - edge) + np.clip(0.82 + 0.9 * (tone - tone.mean()), 0, 1.3) * bgr(tint) * edge


def column(image, rng, x, foot, top, wide):
    fill_strokes(image, rng, [(x - wide * 0.5, foot), (x - wide * 0.42, top), (x + wide * 0.42, top), (x + wide * 0.5, foot)], MARBLE, (0, 1), max(3, wide * 0.12), 70, 7)
    for place in (-0.25, 0, 0.25):
        brush(image, rng, (x + place * wide, foot - 4), (x + place * wide * 0.85, top + 4), bgr("#8c7c60"), max(1.4, wide * 0.05), 0.35)
    fill_strokes(image, rng, [(x - wide * 0.4, top), (x - wide * 0.75, top - wide * 0.45), (x + wide * 0.75, top - wide * 0.45), (x + wide * 0.4, top)], MARBLE, (1, 0.2), 4, 20, 8)


def person(image, rng, x, foot, tall, tint, arms=False):
    """A clothed figure in a few strokes, for distant crowds only."""
    tone = bgr(tint) * rng.uniform(0.75, 1.15)
    brush(image, rng, (x, foot), (x, foot - tall * 0.72), tone, max(3, tall * 0.34), 1)
    brush(image, rng, (x + tall * 0.1, foot), (x + tall * 0.08, foot - tall * 0.6), tone * 0.6, max(1.6, tall * 0.1), 0.8)
    if arms:
        for side in (-1, 1):
            brush(image, rng, (x + side * tall * 0.12, foot - tall * 0.62), (x + side * tall * rng.uniform(0.2, 0.36), foot - tall * rng.uniform(0.95, 1.2)), bgr("#b57e58"), max(1.6, tall * 0.09), 1)
    cv2.circle(image, (int(x), int(foot - tall * 0.86)), max(2, int(tall * 0.13)), (bgr("#b57e58") * rng.uniform(0.7, 1.1)).tolist(), -1, cv2.LINE_AA)


def shrine(image, rng, x, foot, tall):
    """A little silver temple front with the goddess standing in the door."""
    wide = tall * 0.8
    shadow(image, x + wide * 0.1, foot + 2, wide * 0.62, tall * 0.07, 0.6)
    fill_strokes(image, rng, [(x - wide / 2, foot), (x - wide / 2, foot - tall * 0.1), (x + wide / 2, foot - tall * 0.1), (x + wide / 2, foot)], SILVER, (1, 0), max(3, tall * 0.035), wide * 0.3, 9)
    fill_strokes(image, rng, [(x - wide * 0.4, foot - tall * 0.1), (x - wide * 0.4, foot - tall * 0.66), (x + wide * 0.4, foot - tall * 0.66), (x + wide * 0.4, foot - tall * 0.1)], [bgr("#3b434a"), bgr("#242a30")], (0, 1), max(3, tall * 0.04), tall * 0.3, 9)
    fill_strokes(image, rng, [(x - tall * 0.07, foot - tall * 0.1), (x - tall * 0.1, foot - tall * 0.44), (x + tall * 0.1, foot - tall * 0.44), (x + tall * 0.07, foot - tall * 0.1)], SILVER, (0, 1), max(2, tall * 0.03), tall * 0.14, 9)
    cv2.circle(image, (int(x), int(foot - tall * 0.5)), int(tall * 0.055), SILVER[1].tolist(), -1, cv2.LINE_AA)
    fill_strokes(image, rng, [(x - tall * 0.055, foot - tall * 0.54), (x - tall * 0.04, foot - tall * 0.63), (x + tall * 0.04, foot - tall * 0.63), (x + tall * 0.055, foot - tall * 0.54)], SILVER, (0, 1), max(2, tall * 0.025), tall * 0.07, 9)
    for side in (-1, 1):
        brush(image, rng, (x + side * tall * 0.09, foot - tall * 0.38), (x + side * tall * 0.19, foot - tall * 0.33), SILVER[1], max(2, tall * 0.035), 1)
    for place in (-0.42, -0.25, 0.25, 0.42):
        fill_strokes(image, rng, [(x + wide * place - tall * 0.03, foot - tall * 0.1), (x + wide * place - tall * 0.03, foot - tall * 0.66), (x + wide * place + tall * 0.03, foot - tall * 0.66), (x + wide * place + tall * 0.03, foot - tall * 0.1)], SILVER, (0, 1), max(2, tall * 0.022), tall * 0.2, 9)
    fill_strokes(image, rng, [(x - wide * 0.54, foot - tall * 0.66), (x - wide * 0.54, foot - tall * 0.73), (x, foot - tall), (x + wide * 0.54, foot - tall * 0.73), (x + wide * 0.54, foot - tall * 0.66)], SILVER, (1, 0.1), max(3, tall * 0.035), wide * 0.3, 9)
    cv2.circle(image, (int(x), int(foot - tall * 0.79)), int(tall * 0.055), SILVER[2].tolist(), max(1, int(tall * 0.016)), cv2.LINE_AA)


def great_temple(rng):
    image = crop(load("city"), 560, 10, 1130)
    ridge(image, rng, 350, 90, "#8f9d92", 8, 430, storm=False)
    ground(image, 430)
    for step in range(4):
        fill_strokes(image, rng, [(350 - 26 * step, 424 + step * 14), (350 - 26 * step, 408 + step * 14), (1250 + 26 * step, 408 + step * 14), (1250 + 26 * step, 424 + step * 14)], MARBLE, (1, 0), 5, 110, 7)
    fill_strokes(image, rng, [(400, 412), (400, 190), (1200, 190), (1200, 412)], [bgr("#8d7c62"), bgr("#65563f"), bgr("#8d7c62")], (0, 1), 8, 80, 7)
    fill_strokes(image, rng, [(752, 412), (752, 236), (848, 236), (848, 412)], [bgr("#2f2114"), bgr("#1d140b")], (0, 1), 6, 60, 8)
    for x in np.linspace(388, 1212, 8):
        column(image, rng, x, 412, 192, 48)
    fill_strokes(image, rng, [(344, 176), (344, 146), (1256, 146), (1256, 176)], MARBLE, (1, 0), 6, 120, 8)
    fill_strokes(image, rng, [(330, 148), (800, 40), (1270, 148)], [bgr("#e9dcc0"), bgr("#c9b994")], (1, 0.05), 7, 110, 8)
    for a, b in (((330, 148), (800, 40)), ((800, 40), (1270, 148)), ((330, 148), (1270, 148))):
        brush(image, rng, a, b, bgr("#a8493c"), 8, 0.9)
    # Stalls and visitors: the temple is the town's living.
    for x, tint in ((210, "#a8493c"), (470, "#5b7a86"), (1130, "#c79a4a"), (1390, "#8a5a72")):
        shadow(image, x, 566, 94, 9, 0.5)
        for side in (-72, 72):
            brush(image, rng, (x + side, 562), (x + side, 474), WOOD[1], 6, 1)
        fill_strokes(image, rng, [(x - 76, 562), (x - 76, 530), (x + 76, 530), (x + 76, 562)], WOOD, (1, 0), 5, 50, 8)
        fill_strokes(image, rng, [(x - 88, 494), (x - 66, 460), (x + 66, 460), (x + 88, 494)], [bgr(tint) * 1.15, bgr(tint) * 0.7], (0.1, 1), 7, 34, 8)
        for place in (-44, 0, 44):
            shrine(image, rng, x + place, 531, 27)
    for x in rng.uniform(280, 1330, 34):
        person(image, rng, x, rng.uniform(478, 512), 32, rng.choice(CLOTHS))
    return grade(image, rng, "#fff3de", 0.88, 0.95)


def silver_workshop(rng):
    image = np.full((H, W, 3), bgr("#7a5630"), np.float32)
    fill_strokes(image, rng, [(-10, -10), (W + 10, -10), (W + 10, 470), (-10, 470)], [bgr("#7f6046"), bgr("#a07a57"), bgr("#7a5a40")], (1, 0.03), 11, 130, 6)
    for y in (90, 180):
        fill_strokes(image, rng, [(180, y + 16), (180, y), (1420, y), (1420, y + 16)], WOOD, (1, 0), 5, 120, 8)
    for x in np.linspace(240, 1360, 11):
        shrine(image, rng, x, 90, 66)
        shrine(image, rng, x + rng.uniform(-8, 8), 180, 72)
    fill_strokes(image, rng, [(-10, H + 10), (-10, 440), (W + 10, 440), (W + 10, H + 10)], WOOD, (1, 0.01), 9, 240, 6)
    wear = crop(load("room"), 280, 1020, 300).mean(axis=2, keepdims=True)
    image *= np.clip(1 + (wear - wear.mean()) * 0.8, 0.7, 1.3)
    brush(image, rng, (-10, 442), (W + 10, 442), bgr("#c79a62"), 6, 0.8)
    lift(image, "silver-shrine")
    shrine(image, rng, 800, 552, 290)
    drop(image)
    for x, y, tall in ((500, 540, 130), (1086, 536, 120)):
        shrine(image, rng, x, y, tall)
    # Hammer, scraps of sheet silver, and the small furnace that lights the room.
    shadow(image, 640, 588, 74, 8, 0.6)
    brush(image, rng, (566, 590), (690, 572), WOOD[0], 11, 1)
    fill_strokes(image, rng, [(676, 550), (704, 546), (714, 596), (686, 600)], [bgr("#6f757a"), bgr("#33383d")], (0, 1), 5, 24, 9)
    for x in rng.uniform(900, 1230, 15):
        y, r = rng.uniform(566, 596), rng.uniform(5, 12)
        fill_strokes(image, rng, [(x - r, y), (x, y - r * 0.6), (x + r * 1.2, y + 1), (x + 2, y + r * 0.5)], SILVER, (1, 0.2), 3, 12, 8)
    fill_strokes(image, rng, [(1240, 548), (1254, 430), (1398, 430), (1412, 548)], [bgr("#a3583a"), bgr("#6d3521")], (1, 0), 7, 40, 8)
    fill_strokes(image, rng, [(1284, 530), (1284, 478), (1326, 456), (1368, 478), (1368, 530)], [bgr("#ff9d3a"), bgr("#e2561c")], (0, 1), 6, 34, 8)
    flames(image, rng, 1326, 528, 60, 74, 40)
    glow = np.zeros((H, W), np.float32)
    cv2.circle(glow, (1000, 400), 420, 1.0, -1)
    glow = cv2.GaussianBlur(cv2.resize(glow, (W // 4, H // 4)), (0, 0), 60)
    image = relight(image, lambda paint: paint * (0.55 + 0.75 * cv2.resize(glow, (W, H))[..., None]))
    return grade(image, rng, "#ffefd6", 0.78, 0.95)


def seating(image, rng, rows=13):
    """Curved stone benches rising from the orchestra, seen from the stage side."""
    x0, y0 = STAGE
    for row in range(rows, -1, -1):
        wide, tall = 330 + row * 62, 90 + row * 37
        shape = [(x0 + wide * np.cos(t), y0 - tall * np.sin(t)) for t in np.linspace(0, np.pi, 60)]
        fill_strokes(image, rng, shape, [bgr("#c9b791"), bgr("#e6d7b4"), bgr("#bba882")], (1, 0), 9, 80, 3)
        for a, b in zip(shape, shape[1:]):
            brush(image, rng, a, b, bgr("#6f5f44"), 5, 0.75)
    for turn in np.linspace(0.25, np.pi - 0.25, 8):
        a = (x0 + 330 * np.cos(turn), y0 - 90 * np.sin(turn))
        b = (x0 + (330 + rows * 62) * np.cos(turn), y0 - (90 + rows * 37) * np.sin(turn))
        brush(image, rng, a, b, bgr("#8c7a5a"), 13, 0.75)
    ground(image, y0 - 12, "#c9ad7c")
    fill_strokes(image, rng, [(x0 + 330 * np.cos(t), y0 - 90 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 60)], [bgr("#d9c092"), bgr("#c7aa78")], (1, 0), 8, 90, 8)


def crowd(image, rng, rows, share, arms):
    x0, y0 = STAGE
    for row in range(rows, -1, -1):
        wide, tall = 330 + row * 62, 90 + row * 37
        size = 34 - row * 0.9
        for t in np.arange(0.06, np.pi - 0.05, 19 / wide):
            x = x0 + wide * np.cos(t)
            if -20 < x < W + 20 and rng.random() < share:
                person(image, rng, x + rng.uniform(-4, 4), y0 - tall * np.sin(t) + 3, size, rng.choice(CLOTHS), rng.random() < arms)


def rush_to_the_theatre(rng):
    """The hillside theatre across the square, with the streets emptying into it."""
    image = crop(load("city"), 560, 10, 1130, flip=True)
    ridge(image, rng, 330, 190, "#8d9a78", 9, 440, storm=False)
    for row in range(12, -1, -1):
        wide, tall = 170 + row * 25, 40 + row * 20
        shape = [(800 + wide * np.cos(t), 410 - tall * np.sin(t)) for t in np.linspace(0, np.pi, 50)]
        fill_strokes(image, rng, shape, [bgr("#cdbb95"), bgr("#ecdfc0"), bgr("#bba882")], (1, 0), 7, 60, 3)
        for a, b in zip(shape, shape[1:]):
            brush(image, rng, a, b, bgr("#7a694c"), 3, 0.7)
    for x in rng.normal(800, 200, 240):
        t = rng.uniform(0.2, np.pi - 0.2)
        k = rng.uniform(0, 8)
        person(image, rng, 800 + (170 + k * 25) * np.cos(t), 412 - (40 + k * 20) * np.sin(t), 13, rng.choice(CLOTHS))
    ground(image, 404, "#cbb28a")
    fill_strokes(image, rng, [(560, 424), (560, 388), (720, 388), (720, 424)], MARBLE, (1, 0), 5, 50, 7)
    fill_strokes(image, rng, [(880, 424), (880, 388), (1040, 388), (1040, 424)], MARBLE, (1, 0), 5, 50, 7)
    for side in (-1, 1):
        for x, foot, top, wide in ((330, 440, 270, 30), (440, 470, 220, 40), (590, 520, 130, 56), (770, 590, 10, 78)):
            shadow(image, 800 + side * x, foot, wide, wide * 0.14, 0.45)
            column(image, rng, 800 + side * x, foot, top, wide)
    people = sorted(((rng.uniform(0, 1), rng.normal(0, 0.42)) for _ in range(190)), key=lambda p: p[0])
    for near, across in people:
        foot = 424 + 160 * near
        person(image, rng, 800 + across * (110 + 420 * near), foot, 20 + 62 * near, rng.choice(CLOTHS), rng.random() < 0.3)
    return grade(image, rng, "#fff1da", 0.88, 0.95)


def two_hours_of_shouting(rng):
    image = crop(load("city"), 560, 10, 1130)
    seating(image, rng)
    crowd(image, rng, 13, 0.93, 0.55)
    for x in rng.normal(800, 120, 20):
        person(image, rng, x, rng.uniform(520, 596), 58, rng.choice(CLOTHS), rng.random() < 0.6)
    return grade(image, rng, "#fff0da", 0.92, 0.95)


def the_clerk_speaks(rng):
    """One man on the stage platform and a theatre that has gone quiet."""
    image = crop(load("city"), 560, 10, 1130) * bgr("#f2e2d8")
    seating(image, rng)
    crowd(image, rng, 13, 0.88, 0.0)
    image *= 0.84
    shadow(image, 800, 590, 330, 24, 0.5)
    masonry(image, rng, [(560, 640), (560, 500), (1040, 500), (1040, 640)], MARBLE, 42, 120, "#8c7c60")
    fill_strokes(image, rng, [(540, 506), (560, 478), (1040, 478), (1060, 506)], MARBLE, (1, 0), 5, 90, 8)
    lift(image, "clerk")
    shadow(image, 812, 482, 56, 7, 0.6)
    robe = [(766, 484), (770, 380), (780, 322), (800, 304), (826, 308), (842, 336), (848, 400), (850, 484)]
    fill_strokes(image, rng, robe, [bgr("#f7f0de"), bgr("#e4d8bd"), bgr("#b3a486")], (0.12, 1), 5, 54, 9)
    for a, b in (((784, 330), (842, 420)), ((780, 360), (836, 460)), ((800, 318), (846, 380)), ((790, 420), (800, 480))):
        brush(image, rng, a, b, bgr("#9c8c6d"), 4, 0.6)
    brush(image, rng, (834, 338), (882, 316), bgr("#f1e8d2"), 15, 1)
    brush(image, rng, (878, 318), (908, 296), bgr("#b57e58"), 9, 1)
    brush(image, rng, (776, 366), (752, 402), bgr("#e9dec4"), 13, 1)
    fill_strokes(image, rng, [(730, 398), (762, 390), (766, 404), (734, 412)], [bgr("#ead6a4"), bgr("#b89a62")], (1, -0.2), 4, 20, 9)
    fill_strokes(image, rng, [(794, 308), (794, 292), (812, 292), (812, 308)], [bgr("#a87350")], (0, 1), 4, 14, 9)
    cv2.ellipse(image, (803, 272), (17, 22), 0, 0, 360, bgr("#b57e58").tolist(), -1, cv2.LINE_AA)
    fill_strokes(image, rng, [(784, 268), (788, 250), (804, 245), (820, 252), (821, 264), (806, 258)], [bgr("#5a4634"), bgr("#3a2b1e")], (1, 0.1), 4, 14, 9)
    drop(image)
    return grade(image, rng, "#fff0da", 0.9, 0.95)


def the_empty_theatre(rng):
    image = crop(load("road"), 300, 20, 1500) * bgr("#f3c3a4")
    seating(image, rng)
    image *= bgr("#d9b6a6")
    for x, y, tint in ((560, 540, "#a8493c"), (1010, 506, "#5b7a86"), (330, 470, "#c79a4a"), (1240, 420, "#8a5a72"), (900, 330, "#6f7f4c"), (640, 300, "#d8c8a4")):
        shape = [(x - 46, y), (x - 18, y - 15), (x + 14, y - 9), (x + 48, y + 3), (x + 18, y + 16), (x - 22, y + 13)]
        shadow(image, x + 4, y + 10, 48, 9, 0.5)
        fill_strokes(image, rng, shape, [bgr(tint) * 1.05, bgr(tint) * 0.6], (1, 0.3), 5, 28, 8)
    for x, y in ((700, 566), (724, 572), (1120, 540), (1141, 536), (468, 520)):
        fill_strokes(image, rng, [(x - 11, y + 4), (x - 8, y - 5), (x + 9, y - 5), (x + 12, y + 4)], WOOD, (1, 0), 3, 14, 8)
    shrine(image, rng, 812, 556, 104)
    dusk = np.linspace(0.72, 1.06, H, dtype=np.float32)[:, None, None]
    image *= dusk * (0.85 + 0.3 * noise(rng, 260)[..., None])
    return grade(image, rng, "#ffeedd", 0.82, 0.92)


PLANES = {"great-temple": great_temple, "silver-workshop": silver_workshop, "rush-to-the-theatre": rush_to_the_theatre, "two-hours-of-shouting": two_hours_of_shouting, "the-clerk-speaks": the_clerk_speaks, "the-empty-theatre": the_empty_theatre}

if __name__ == "__main__":
    render(PLANES, 10000)
