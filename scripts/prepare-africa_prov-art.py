"""Compose Africa's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-africa_prov-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Cole's sky, Daubigny's ground and the museum photograph of a Roman bedroom are
the sources. The house, court, fish, statuette and letters are drawn here.
"""
import cv2
import numpy as np
from scene_paint import CART, H, W, bgr, brush, crop, drop, fill_strokes, flames, grade, lift, load, masonry, remove, render, shadow, relight

LIME = [bgr("#efe2c6"), bgr("#d3bd94"), bgr("#a58a62")]
WOOD = [bgr("#94683f"), bgr("#6b4727"), bgr("#3f2916")]
TILE = [bgr("#c4704a"), bgr("#99492f"), bgr("#6b3121")]
PAPER = [bgr("#e9d5a3"), bgr("#d3b880"), bgr("#b0925c")]
INK = bgr("#23170e")


def oval(x, y, wide, tall, turn=0.0, count=28, start=0.0, end=2 * np.pi):
    t = np.linspace(start, end, count)
    a, b = wide * np.cos(t), tall * np.sin(t)
    return [(x + p * np.cos(turn) - q * np.sin(turn), y + p * np.sin(turn) + q * np.cos(turn)) for p, q in zip(a, b)]


def grain(image, x, y):
    """Wear and mottling from the museum photograph, laid over drawn wood."""
    tone = crop(load("room"), x, y, 300).mean(axis=2, keepdims=True)
    image *= np.clip(1 + (tone - tone.mean()) * 1.1, 0.6, 1.4)


def table(rng, light=(800, 300), dim=0.4):
    """A tabletop seen from above, brightest where the lamp stands."""
    image = np.full((H, W, 3), bgr("#7a5630"), np.float32)
    fill_strokes(image, rng, [(-20, -20), (W + 20, -20), (W + 20, H + 20), (-20, H + 20)], [bgr("#8d6238"), bgr("#7a522d"), bgr("#8a6038")], (1, 0.01), 9, 280, 5)
    grain(image, 280, 1020)
    for y in (96, 262, 428, 590):
        brush(image, rng, (-10, y), (W + 10, y + 5), bgr("#2a190c"), 6, 0.75)
    glow = np.zeros((H, W), np.float32)
    cv2.circle(glow, light, 330, 1.0, -1)
    glow = cv2.GaussianBlur(cv2.resize(glow, (W // 4, H // 4)), (0, 0), 55)
    return image, dim + 0.95 * cv2.resize(glow, (W, H))[..., None]


def writing(image, rng, x, y, wide, lines, step=19, tilt=0.0):
    """Ink lines that look like a cursive hand without spelling anything."""
    for row in range(lines):
        at = 0.0
        stop = wide * (rng.uniform(0.82, 1) if row < lines - 1 else 0.45)
        while at < stop:
            word = rng.uniform(16, 46)
            for t in np.arange(at, min(at + word, stop), 6.5):
                p = np.array([x + t, y + row * step + t * tilt])
                brush(image, rng, p + (0, rng.uniform(-7, -3)), p + (rng.uniform(1, 6), rng.uniform(2, 6)), INK, 2.6, 0.9)
            at += word + 11


def house_by_the_sea(rng):
    image = crop(load("city"), 560, 10, 1130)
    for y in np.arange(292, 432, 4):
        near = (y - 292) / 140
        for _ in range(58):
            x = rng.uniform(-80, W)
            brush(image, rng, (x, y), (x + rng.uniform(40, 120), y + rng.uniform(-1, 1)), (bgr("#8fb3b8") * (1 - near) + bgr("#3f7a86") * near) * rng.uniform(0.8, 1.18), 4, 0.9)
    ground = crop(remove(load("road"), [CART]), 700, 1190, 980, size=(W, H - 424))
    tone = ground.mean(axis=2, keepdims=True)
    image[424:] = np.clip(0.8 + 0.9 * (tone - tone.mean()), 0, 1.3) * bgr("#dcbd8c")
    for x in (1010, 1190, 1330):
        lift(image, f"boat-{x}")
        fill_strokes(image, rng, [(x - 34, 350), (x - 22, 364), (x + 22, 364), (x + 38, 346)], WOOD, (1, 0), 4, 26, 7)
        brush(image, rng, (x, 354), (x, 288), WOOD[2], 4, 1)
        fill_strokes(image, rng, [(x + 3, 292), (x + 34, 336), (x + 3, 342)], [bgr("#efe0bd"), bgr("#cdb588")], (0.3, 1), 4, 24, 7)
        drop(image)
    # The house: a porch open to the sea, with a tiled roof.
    masonry(image, rng, [(250, 540), (250, 240), (560, 240), (560, 540)], LIME, 34, 84, "#b39c74")
    fill_strokes(image, rng, [(226, 246), (262, 178), (548, 178), (584, 246)], TILE, (0.05, 1), 8, 40, 8)
    for x in np.arange(236, 582, 22):
        brush(image, rng, (x, 246), (262 + (x - 226) * 0.8, 180), bgr("#5a2a1c"), 2.4, 0.55)
    fill_strokes(image, rng, [(356, 540), (356, 352), (452, 352), (452, 540)], [bgr("#4b2d18"), bgr("#2c190c")], (0, 1), 7, 60, 8)
    fill_strokes(image, rng, [(560, 292), (560, 270), (1010, 270), (1010, 292)], WOOD, (1, 0), 6, 90, 8)
    for x in (640, 760, 880, 996):
        shadow(image, x + 12, 540, 30, 6, 0.45)
        fill_strokes(image, rng, [(x - 13, 540), (x - 11, 292), (x + 11, 292), (x + 13, 540)], LIME, (0, 1), 4, 60, 8)
    for x in rng.uniform(560, 1010, 120):
        y = 272 + rng.uniform(-14, 26)
        brush(image, rng, (x, y), (x + rng.uniform(-14, 14), y + rng.uniform(5, 18)), bgr("#5f7a3a") * rng.uniform(0.7, 1.3), 7, 0.9)
    shadow(image, 800, 552, 130, 12, 0.5)
    fill_strokes(image, rng, [(700, 470), (704, 446), (892, 446), (896, 470)], [bgr("#a8493c"), bgr("#7b2f27")], (1, 0), 5, 50, 8)
    for x in (712, 884):
        fill_strokes(image, rng, [(x - 8, 548), (x - 8, 414), (x + 8, 414), (x + 8, 548)], WOOD, (0, 1), 4, 40, 8)
    fill_strokes(image, rng, [(704, 486), (704, 468), (892, 468), (892, 486)], WOOD, (1, 0), 5, 60, 8)
    return grade(image, rng, "#fff4e2", 0.88, 0.98)


def the_court(rng):
    """The governor's empty chair on its platform, inside a long hall."""
    image = np.full((H, W, 3), bgr("#7a5630"), np.float32)
    fill_strokes(image, rng, [(-10, -10), (W + 10, -10), (W + 10, 480), (-10, 480)], [bgr("#a98f69"), bgr("#c9ae83"), bgr("#a98f69")], (0.1, 1), 10, 130, 5)
    floor = crop(load("room"), 330, 960, 640, size=(W, H - 470))
    image[470:] = floor * bgr("#ead6b4")
    fill_strokes(image, rng, [(610, 470), (610, 210)] + oval(800, 210, 190, 170, 0, 20, np.pi, 2 * np.pi) + [(990, 210), (990, 470)], [bgr("#70472f"), bgr("#8d5a3b"), bgr("#70472f")], (0, 1), 9, 90, 8)
    for x in (110, 330, 540, 1060, 1270, 1490):
        fill_strokes(image, rng, [(x - 34, 500), (x - 28, 60), (x + 28, 60), (x + 34, 500)], LIME, (0, 1), 7, 110, 8)
        for place in (-14, 0, 14):
            brush(image, rng, (x + place, 70), (x + place * 1.15, 490), bgr("#927a55"), 3, 0.4)
        fill_strokes(image, rng, [(x - 30, 64), (x - 48, 22), (x + 48, 22), (x + 30, 64)], LIME, (0.2, 1), 6, 26, 8)
        shadow(image, x + 8, 504, 52, 9, 0.45)
    fill_strokes(image, rng, [(-10, 24), (-10, -10), (W + 10, -10), (W + 10, 24)], LIME, (1, 0), 7, 110, 8)
    for step, wide in ((0, 330), (1, 290), (2, 250)):
        y = 548 - step * 34
        masonry(image, rng, [(800 - wide, y), (800 - wide, y - 34), (800 + wide, y - 34), (800 + wide, y)], LIME, 40, 120, "#a08a64")
    shadow(image, 800, 446, 90, 9, 0.6)
    fill_strokes(image, rng, [(738, 446), (738, 250), (752, 232), (848, 232), (862, 250), (862, 446)], [bgr("#6d1f24"), bgr("#912f33"), bgr("#5b171c")], (0, 1), 6, 60, 8)
    fill_strokes(image, rng, [(722, 384), (722, 362), (878, 362), (878, 384)], WOOD, (1, 0), 5, 50, 8)
    for x in (730, 870):
        fill_strokes(image, rng, [(x - 9, 446), (x - 9, 312), (x + 9, 312), (x + 9, 446)], WOOD, (0, 1), 4, 40, 8)
    for x in (640, 964):
        brush(image, rng, (x, 446), (x, 316), bgr("#7f6231"), 7, 1)
        flames(image, rng, x, 314, 20, 46, 18)
    return grade(image, rng, "#fff0dc", 0.92, 0.92)


def fish_on_the_table(rng):
    image, light = table(rng, (820, 280))
    shadow(image, 780, 330, 340, 130, 0.6)
    fill_strokes(image, rng, oval(780, 306, 330, 146), [bgr("#d9c7a4"), bgr("#c2ab82")], lambda p: (-(p[1] - 306), p[0] - 780), 8, 60, 8)
    fill_strokes(image, rng, oval(780, 306, 286, 116), [bgr("#eadcbd"), bgr("#d3bf97")], lambda p: (-(p[1] - 306), p[0] - 780), 8, 60, 8)
    body = [(560, 300), (610, 256), (700, 232), (800, 238), (890, 270), (944, 298), (1006, 252), (996, 306), (1012, 358), (944, 316), (880, 344), (790, 366), (690, 366), (610, 344)]
    lift(image, "fish")
    shadow(image, 780, 330, 220, 62, 0.45)
    fill_strokes(image, rng, body, [bgr("#93a7ac"), bgr("#b9c6c4"), bgr("#7f949b")], (1, 0.05), 6, 46, 9)
    for row in range(5):
        for x in np.arange(690 + (row % 2) * 13, 900, 26):
            cv2.ellipse(image, (int(x), 262 + row * 20), (11, 10), 0, -80, 80, bgr("#5b7079").tolist(), 2, cv2.LINE_AA)
    # Opened along the belly, with the small bones laid bare.
    fill_strokes(image, rng, [(680, 340), (730, 312), (830, 312), (872, 334), (790, 356)], [bgr("#c9797a"), bgr("#a55057")], (1, 0), 5, 34, 8)
    brush(image, rng, (696, 334), (862, 332), bgr("#f2e8d2"), 5, 1)
    for x in np.arange(708, 860, 13):
        brush(image, rng, (x, 320), (x + 5, 346), bgr("#f2e8d2"), 3, 1)
    cv2.circle(image, (606, 292), 11, bgr("#efe6cb").tolist(), -1, cv2.LINE_AA)
    cv2.circle(image, (606, 292), 6, INK.tolist(), -1, cv2.LINE_AA)
    brush(image, rng, (654, 262), (644, 338), bgr("#5b7079"), 5, 0.8)
    drop(image)
    for x, y, size, turn in ((420, 180, 34, 0.4), (360, 300, 28, -0.3), (430, 430, 32, 0.9), (1180, 190, 34, 2.5), (1240, 330, 30, 3.4), (1170, 446, 32, 3.9)):
        shadow(image, x + 4, y + size * 0.6, size * 1.1, size * 0.5, 0.55)
        fan = [(x, y)] + oval(x, y, size, size, turn, 14, -0.95, 0.95)
        fill_strokes(image, rng, fan, [bgr("#eac6a0"), bgr("#c98a68")], (np.cos(turn), np.sin(turn)), 4, size, 9)
        for t in np.linspace(-0.8, 0.8, 7):
            brush(image, rng, (x, y), (x + size * np.cos(turn + t), y + size * np.sin(turn + t)), bgr("#8d5640"), 2, 0.8)
    for x, y in rng.uniform((300, 480), (1300, 570), (13, 2)):
        r = rng.uniform(9, 17)
        shadow(image, x + 3, y + r * 0.6, r * 1.1, r * 0.5, 0.5)
        fill_strokes(image, rng, oval(x, y, r, r * 0.7), [bgr("#b9b3a5"), bgr("#77736b")], (1, 0.2), 4, 14, 8)
    a, b = np.array([1050., 420.]), np.array([930., 520.])
    fill_strokes(image, rng, [a + (0, -9), b + (20, -14), b + (-26, 18), a + (10, 6)], [bgr("#d6dcdc"), bgr("#8b9698")], b - a, 4, 40, 9)
    brush(image, rng, a, a + (70, -58), WOOD[1], 18, 1)
    image = relight(image, lambda paint: paint * light)
    return grade(image, rng, "#fff0d6", 0.8, 0.95)


def ebony_mercury(rng):
    """The little dark figure in court, out of its cloth: broad hat, wings, purse."""
    image = np.full((H, W, 3), bgr("#7a5630"), np.float32)
    fill_strokes(image, rng, [(-10, -10), (W + 10, -10), (W + 10, 500), (-10, 500)], [bgr("#8a6a4a"), bgr("#b08c62"), bgr("#80603f")], (0.3, 1), 12, 120, 5)
    fill_strokes(image, rng, [(-10, H + 10), (-10, 490), (W + 10, 490), (W + 10, H + 10)], WOOD, (1, 0.01), 9, 240, 6)
    grain(image, 280, 1020)
    brush(image, rng, (-10, 492), (W + 10, 492), bgr("#c79a62"), 6, 0.8)
    shadow(image, 800, 548, 300, 26, 0.7)
    cloth = [(520, 548), (600, 508), (700, 520), (800, 500), (910, 520), (1010, 506), (1090, 552), (980, 574), (820, 566), (650, 580)]
    fill_strokes(image, rng, cloth, [bgr("#f2ead6"), bgr("#d8caa9"), bgr("#b9a884")], lambda p: (1, np.sin(p[0] / 38) * 0.7), 7, 44, 9)
    for x in (600, 690, 900, 1000):
        brush(image, rng, (x, 520), (x + 26, 566), bgr("#8d7c5a"), 5, 0.5)
    dark, sheen = [bgr("#4a3527"), bgr("#2a1c13"), bgr("#170e08")], bgr("#a07a58")
    fill_strokes(image, rng, [(716, 540), (724, 502), (876, 502), (884, 540)], dark, (1, 0), 6, 50, 9)
    for leg in ([(762, 504), (758, 420), (772, 340), (802, 340), (796, 424), (794, 504)], [(812, 504), (822, 424), (802, 340), (836, 340), (846, 424), (842, 504)]):
        fill_strokes(image, rng, leg, dark, (0, 1), 5, 46, 9)
    fill_strokes(image, rng, [(768, 352), (752, 252), (762, 224), (788, 214), (816, 214), (842, 224), (852, 252), (836, 352)], dark, (0.1, 1), 6, 46, 9)
    fill_strokes(image, rng, [(842, 226), (872, 288), (884, 352), (866, 356), (850, 296), (832, 256)], dark, (0.3, 1), 5, 36, 9)
    fill_strokes(image, rng, [(762, 226), (726, 280), (700, 316), (712, 332), (746, 298), (770, 262)], dark, (-0.5, 1), 5, 36, 9)
    fill_strokes(image, rng, oval(698, 346, 20, 26), dark, (0, 1), 5, 20, 9)
    fill_strokes(image, rng, [(790, 218), (790, 196), (814, 196), (814, 218)], dark, (0, 1), 4, 18, 9)
    fill_strokes(image, rng, oval(802, 172, 25, 32), dark, (0, 1), 5, 24, 9)
    fill_strokes(image, rng, oval(802, 152, 50, 11), dark, (1, 0), 4, 30, 9)
    fill_strokes(image, rng, oval(802, 142, 27, 16, 0, 16, np.pi, 2 * np.pi), dark, (1, 0), 4, 20, 9)
    for side in (-1, 1):
        for reach in (0, 9, 18):
            brush(image, rng, (802 + side * 26, 144 - reach * 0.3), (802 + side * (62 - reach * 0.4), 118 - reach), dark[0], 6, 1)
    # The cloak over the arm and light along the polished wood.
    fill_strokes(image, rng, [(866, 300), (902, 316), (912, 430), (882, 446), (864, 380)], [bgr("#38281d"), bgr("#1b110a")], (0.1, 1), 5, 44, 9)
    for a, b in (((764, 240), (772, 340)), ((770, 356), (764, 490)), ((816, 356), (826, 490)), ((786, 160), (786, 184)), ((860, 268), (876, 340)), ((730, 506), (870, 506)), ((880, 324), (888, 430))):
        brush(image, rng, a, b, sheen, 4, 0.75)
    glow = np.zeros((H, W), np.float32)
    cv2.circle(glow, (700, 240), 300, 1.0, -1)
    glow = cv2.GaussianBlur(cv2.resize(glow, (W // 4, H // 4)), (0, 0), 50)
    image *= 0.5 + 0.85 * cv2.resize(glow, (W, H))[..., None]
    return grade(image, rng, "#fff0da", 0.78, 0.95)


def sheet(image, rng, x, y, wide, tall):
    shadow(image, x + wide / 2 + 10, y + tall / 2 + 14, wide * 0.54, tall * 0.55, 0.5)
    fill_strokes(image, rng, [(x, y), (x + wide, y + 4), (x + wide - 4, y + tall), (x + 3, y + tall - 3)], PAPER, (1, 0.02), 6, 80, 8)
    for t in np.arange(0, tall, 9):
        brush(image, rng, (x + 4, y + t), (x + wide - 4, y + t + 2), bgr("#b1935d"), 1.6, 0.25)


def half_a_letter(rng):
    """One line shows. The rest of the letter is folded underneath."""
    image, light = table(rng, (800, 270))
    sheet(image, rng, 500, 70, 600, 470)
    writing(image, rng, 548, 118, 500, 5, 24)
    writing(image, rng, 548, 412, 500, 5, 24)
    # Dark cloth hides all but one line, as the accuser's reading did.
    for top, bottom in ((60, 236), (330, 566)):
        shape = [(430, top), (800, top - 8), (1170, top + 4), (1184, (top + bottom) / 2), (1166, bottom), (800, bottom + 7), (438, bottom - 4)]
        lift(image, "cloth-top" if top == 60 else "cloth-bottom")
        shadow(image, 806, (top + bottom) / 2 + 12, 380, (bottom - top) * 0.56, 0.6)
        fill_strokes(image, rng, shape, [bgr("#46506b"), bgr("#2f3850"), bgr("#454f69")], (1, 0.06), 9, 90, 9)
        for x in (560, 730, 950, 1080):
            brush(image, rng, (x, top + 12), (x + 18, bottom - 10), bgr("#1d2336"), 7, 0.4)
        drop(image)
    writing(image, rng, 552, 290, 490, 1, 24)
    for a, b in (((1246, 210), (1330, 430)),):
        brush(image, rng, a, b, bgr("#b08a4a"), 9, 1)
        brush(image, rng, a, np.array(a) - (9, 24), INK, 5, 1)
    fill_strokes(image, rng, oval(346, 300, 46, 40), [bgr("#5c4632"), bgr("#2b1d12")], (1, 0.2), 6, 30, 9)
    cv2.ellipse(image, (346, 296), (27, 21), 0, 0, 360, INK.tolist(), -1, cv2.LINE_AA)
    image = relight(image, lambda paint: paint * light)
    return grade(image, rng, "#fff0d8", 0.78, 0.95)


def the_sealed_will(rng):
    """A will on wax tablets, bound with cord and closed with a row of seals."""
    image, light = table(rng, (800, 290))
    shadow(image, 810, 330, 330, 190, 0.65)
    fill_strokes(image, rng, [(480, 130), (1120, 122), (1128, 494), (474, 500)], [bgr("#8a5a33"), bgr("#a5713f"), bgr("#7a4c29")], (1, 0.01), 8, 130, 9)
    for a, b in (((480, 132), (1120, 124)), ((1122, 126), (1128, 492)), ((476, 498), (1128, 493)), ((481, 132), (475, 498))):
        brush(image, rng, a, b, bgr("#4b2d17"), 9, 0.9)
    fill_strokes(image, rng, [(772, 126), (828, 126), (830, 497), (770, 498)], [bgr("#5c3a20"), bgr("#6f4727")], (0, 1), 6, 60, 9)
    for x in (786, 800, 814):
        brush(image, rng, (x, 112), (x + 2, 514), bgr("#d8c398"), 5, 1)
    for index, y in enumerate((160, 210, 260, 312, 364, 414, 464)):
        fill_strokes(image, rng, oval(800, y, 25, 20, rng.uniform(-0.3, 0.3)), [bgr("#b23a2c"), bgr("#7c2219")], (1, 0.4), 5, 20, 9)
        cv2.ellipse(image, (800, y), (13, 10), 0, 0, 360, bgr("#5d1711").tolist(), 2, cv2.LINE_AA)
        writing(image, rng, 860, y + 4, 200, 1)
        writing(image, rng, 540, y + 4, 200, 1)
    image = relight(image, lambda paint: paint * light)
    fill_strokes(image, rng, [(1204, 372), (1222, 340), (1300, 332), (1352, 350), (1332, 390), (1244, 398)], [bgr("#c0784a"), bgr("#6b3a22")], (1, 0.1), 5, 30, 8)
    flames(image, rng, 1212, 356, 18, 56, 18)
    return grade(image, rng, "#fff0d8", 0.78, 0.95)


PLANES = {"house-by-the-sea": house_by_the_sea, "the-court": the_court, "fish-on-the-table": fish_on_the_table, "ebony-mercury": ebony_mercury, "half-a-letter": half_a_letter, "the-sealed-will": the_sealed_will}

if __name__ == "__main__":
    render(PLANES, 9000)
