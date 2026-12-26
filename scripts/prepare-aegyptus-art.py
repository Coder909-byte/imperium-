"""Compose Aegyptus's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-aegyptus-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

The city is Thomas Cole's imagined one of 1836, not a view of Alexandria. The
queen's room is a photograph of a Roman villa bedroom. Ships, the monument, the
couch and all night lighting are drawn by this script.
"""
import cv2
import numpy as np
from scene_paint import H, W, bgr, brush, crop, fill_strokes, grade, load, noise, render, shadow, smoke


def vertical(top, bottom):
    return np.linspace(top, bottom, H, dtype=np.float32)[:, None, None]


def lamp(image, x, y, size, strength=0.9):
    glow = np.zeros((H, W), np.float32)
    cv2.circle(glow, (int(x), int(y)), max(1, int(size)), 1.0, -1, cv2.LINE_AA)
    halo = cv2.GaussianBlur(glow, (0, 0), size * 3.2)[..., None] * 5
    image[:] = np.clip(image + halo * bgr("#ff9a3c") * 0.5 * strength + cv2.GaussianBlur(glow, (0, 0), size * 0.5)[..., None] * bgr("#ffe2a0") * strength, 0, 1)


def harbour(rng):
    image = crop(load("city"), 0, 60, 1920)
    return grade(image * vertical(0.92, 1.0), rng, "#fff1dc", 1.0, 0.95)


def night_city(rng):
    image = crop(load("city"), 0, 120, 1250, flip=True)
    grey = image.mean(axis=2, keepdims=True)
    image = (grey + (image - grey) * 0.45) * bgr("#4f6288") * vertical(0.42, 0.85)
    stars = rng.random((170, 2)) * (1000, 250)
    for x, y in stars:
        cv2.circle(image, (int(x), int(y)), 1, (np.array([0.75, 0.72, 0.66]) * rng.uniform(0.3, 1)).tolist(), -1, cv2.LINE_AA)
    # The procession's torches, heading for the gate that faces the enemy.
    for t in np.sort(rng.random(34)):
        lamp(image, 300 + 1230 * t, 640 - 34 * np.sin(t * 5) + rng.uniform(-7, 7), rng.uniform(2, 4.4), rng.uniform(0.5, 1))
    for x, y in ((260, 508), (840, 520), (905, 520), (975, 520), (1050, 522), (1290, 610), (1420, 610)):
        lamp(image, x, y, 5, 0.8)
    return grade(image, rng, "#ffffff", 0.72, 1.0)


def galley(image, rng, x, y, length, facing=1, oars_up=True, sail="#8e3b2c"):
    """A long oared ship. Raised oars are the salute that ends the battle."""
    hull = [(-0.5, -0.05), (-0.47, -0.13), (-0.36, -0.075), (0.36, -0.075), (0.46, -0.15), (0.5, -0.17), (0.485, -0.06), (0.56, 0.012), (0.42, 0.035), (-0.42, 0.035)]
    place = lambda px, py: (x + facing * px * length, y + py * length)
    shadow(image, x, y + length * 0.05, length * 0.56, length * 0.03, 0.5)
    mast = place(0.03, -0.5)
    brush(image, rng, place(0.03, -0.05), mast, bgr("#3a2a1c"), max(3, length * 0.012), 1)
    fill_strokes(image, rng, [place(-0.2, -0.46), place(0.25, -0.46), place(0.22, -0.2), place(0.02, -0.17), place(-0.19, -0.2)], [bgr(sail) * 1.2, bgr(sail) * 0.65], (0.08, 1), max(3, length * 0.014), length * 0.12)
    brush(image, rng, place(-0.22, -0.465), place(0.27, -0.465), bgr("#2c2016"), max(3, length * 0.012), 1)
    fill_strokes(image, rng, [place(*point) for point in hull], [bgr("#6b4a2e"), bgr("#4a3120"), bgr("#2f1f15")], (1, 0.02), max(3, length * 0.016), length * 0.16)
    brush(image, rng, place(-0.45, -0.07), place(0.46, -0.075), bgr("#b8893f"), max(2, length * 0.01), 0.9)
    for t in np.linspace(-0.36, 0.36, 19):
        tip = place(t - 0.045, -0.2 - rng.uniform(0, 0.014)) if oars_up else place(t - 0.06, 0.07)
        brush(image, rng, place(t, -0.035), tip, bgr("#c9a56a") * rng.uniform(0.8, 1.05), max(1.8, length * 0.006), 0.95)
    eye = place(0.44, -0.06)
    cv2.circle(image, (int(eye[0]), int(eye[1])), max(1, int(length * 0.009)), bgr("#efe4cb").tolist(), -1, cv2.LINE_AA)


def fleet(rng):
    image = crop(load("city"), 560, 10, 1130)
    sea = 392
    for y in np.arange(sea, H + 14, 4):
        near = (y - sea) / (H - sea)
        for _ in range(int(60 - 30 * near)):
            x = rng.uniform(-60, W)
            reach = 26 + 130 * near * rng.uniform(0.3, 1)
            base = bgr("#7f8f92") * (1 - near) + bgr("#2f4a52") * near
            crest = rng.random() < 0.13
            brush(image, rng, (x, y + rng.uniform(-3, 3)), (x + reach, y + rng.uniform(-3, 3) * (1 + near)), bgr("#d9c9ae") * rng.uniform(0.75, 1) if crest else base * rng.uniform(0.75, 1.15), 3 + 8 * near * (0.4 if crest else 1), 0.8)
    for x, y, length, facing in ((250, 410, 150, 1), (470, 404, 130, 1), (1150, 404, 130, -1), (1370, 410, 150, -1), (820, 402, 110, 1)):
        galley(image, rng, x, y, length, facing, sail="#8e3b2c" if facing < 0 else "#c7b48e")
    galley(image, rng, 380, 520, 460, 1, sail="#cdb98f")
    galley(image, rng, 1210, 540, 480, -1, sail="#8a3527")
    return grade(image, rng, "#fbeeda", 0.95, 0.9)


def monument(rng):
    """A sealed tomb with one high window, seen at the end of the day."""
    image = crop(load("city"), 640, 0, 1240) * bgr("#c98f6d") * vertical(0.55, 1.0)
    image[470:] = crop(load("road"), 420, 1238, 1450, size=(W, H - 470)) * 0.9
    earth = image[470:]
    earth[:] = (earth.mean(axis=2, keepdims=True) * 0.8 + earth * 0.2) * bgr("#e0b483")
    left, right, top, base = 430, 1190, 60, 560
    shadow(image, 860, base + 8, 460, 26, 0.7)
    fill_strokes(image, rng, [(left, base), (left + 34, top), (right - 34, top), (right, base)], [bgr("#c49a69"), bgr("#a67b50"), bgr("#6f4f37")], (1, 0), 8, 70, 6)
    face = image[top:base, left:right]
    face[:] = face * 0.45 + cv2.GaussianBlur(face, (0, 0), 5) * 0.55
    for row, y in enumerate(np.arange(top + 40, base, 46)):
        brush(image, rng, (left + 6, y), (right - 6, y), bgr("#4f3827"), 2.4, 0.55)
        for x in np.arange(left + 60 + (row % 2) * 48, right - 30, 96):
            brush(image, rng, (x, y), (x + rng.uniform(-1, 1), y + 44), bgr("#4f3827"), 2, 0.45)
    fill_strokes(image, rng, [(left + 6, top + 4), (left - 12, top - 34), (right + 12, top - 34), (right - 6, top + 4)], [bgr("#d9b27c"), bgr("#7c5a3e")], (1, 0), 6, 80, 6)
    for x in np.arange(left, right, 22):
        brush(image, rng, (x + 6, top - 30), (x + 10, top), bgr("#7a4a34") if int(x / 22) % 2 else bgr("#3f5f66"), 5, 0.7)
    fill_strokes(image, rng, [(735, base), (745, 356), (885, 356), (895, base)], [bgr("#5b3a22"), bgr("#38230f")], (0, 1), 7, 60, 7)
    for y in (384, 440, 500, 540):
        brush(image, rng, (742, y), (890, y), bgr("#a27a3c"), 6, 0.9)
    fill_strokes(image, rng, [(716, 356), (712, 334), (918, 334), (914, 356)], [bgr("#dab47e"), bgr("#8a6444")], (1, 0), 6, 50, 6)
    fill_strokes(image, rng, [(764, 244), (766, 150), (866, 150), (868, 244)], [bgr("#1b110b")], (0, 1), 7, 30, 7)
    lamp(image, 846, 226, 6, 0.9)
    for x in (788, 812, 836):
        path = [(x + 3 * np.sin(t * 5 + x), 240 + 262 * t) for t in np.linspace(0, 1, 9)]
        for a, b in zip(path, path[1:]):
            brush(image, rng, a, b, bgr("#e0c48e"), 3, 0.95)
    fill_strokes(image, rng, [(762, 500), (770, 484), (862, 482), (872, 498), (858, 514), (776, 516)], [bgr("#b9a27c"), bgr("#6d5840")], (1, 0.03), 5, 34, 7)
    return grade(image, rng, "#ffeeda", 0.92, 0.95)


def gymnasium(rng):
    """Cole's colonnade as the public building where the city hears its fate."""
    image = crop(load("city"), 230, 330, 900)
    pavement = 452
    floor = crop(load("room"), 330, 960, 640, size=(W, H - pavement)) * bgr("#e2c39a")
    edge = np.clip(np.arange(H - pavement) / 5, 0, 1)[:, None, None]
    image[pavement:] = image[pavement:] * (1 - edge) + floor * edge
    for y in (452, 463, 476):
        fill_strokes(image, rng, [(0, y), (W, y), (W, y + 10), (0, y + 10)], [bgr("#e0c6a0"), bgr("#b89871")], (1, 0), 4, 90)
    for x in np.linspace(-500, W + 500, 17):
        brush(image, rng, (800 + (x - 800) * 0.62, 490), (x, H + 6), bgr("#8d7253"), 3, 0.35)
    for depth in (0.12, 0.3, 0.55, 0.85):
        brush(image, rng, (0, 490 + 196 * depth), (W, 490 + 196 * depth), bgr("#8d7253"), 3, 0.3)
    return grade(image, rng, "#fff0d8", 1.0, 0.92)


def chamber(rng):
    image = crop(load("room"), 130, 560, 940) * bgr("#c7a482")
    shade = np.zeros((H, W), np.float32)
    cv2.ellipse(shade, (690, 330), (760, 420), 0, 0, 360, 1.0, -1)
    image *= 0.34 + 0.78 * cv2.GaussianBlur(shade, (0, 0), 150)[..., None]
    shadow(image, 830, 606, 400, 34, 0.75)
    gold, dark = bgr("#d3a349"), bgr("#6b4519")
    for x in (520, 1090):
        fill_strokes(image, rng, [(x, 616), (x + 8, 500), (x + 34, 500), (x + 42, 616)], [gold, dark], (0, 1), 5, 40, 7)
    fill_strokes(image, rng, [(500, 520), (500, 484), (1150, 484), (1150, 520)], [gold, gold * 0.8, dark], (1, 0), 5, 80, 7)
    fill_strokes(image, rng, [(1070, 486), (1096, 370), (1140, 352), (1168, 372), (1150, 486)], [gold, dark], (0.15, 1), 5, 50, 7)
    fill_strokes(image, rng, [(506, 486), (520, 452), (1080, 446), (1092, 486)], [bgr("#efe2c8"), bgr("#b49a7c")], (1, 0.02), 6, 90, 7)
    # An empty royal mantle and diadem stand in for the queen.
    fill_strokes(image, rng, [(640, 452), (720, 430), (960, 436), (1000, 470), (960, 566), (900, 590), (850, 520), (700, 500)], [bgr("#5f2a4c"), bgr("#7b3a5c"), bgr("#35182f")], (0.7, 1), 6, 60, 8)
    for a, b in (((700, 460), (850, 516)), ((780, 448), (900, 560)), ((880, 446), (950, 556))):
        brush(image, rng, a, b, bgr("#a8648a"), 4, 0.5)
    for t in np.linspace(0, np.pi, 14):
        cv2.circle(image, (int(1030 + 34 * np.cos(t)), int(440 - 12 * np.sin(t))), 4, bgr("#f3cf74").tolist(), -1, cv2.LINE_AA)
    shadow(image, 366, 610, 92, 16, 0.7)
    fill_strokes(image, rng, [(296, 540), (312, 606), (420, 606), (438, 540)], [bgr("#a9783f"), bgr("#5a3a1d")], (1, 0.05), 5, 26, 8)
    for x in np.arange(302, 436, 15):
        brush(image, rng, (x, 542), (x + (366 - x) * 0.16, 604), bgr("#4b2f17"), 3, 0.5)
    for _ in range(90):
        x, y = rng.uniform(306, 428), rng.uniform(520, 545)
        colour = bgr("#47304a") if rng.random() < 0.62 else bgr("#55703a")
        cv2.ellipse(image, (int(x), int(y)), (int(rng.uniform(5, 9)), int(rng.uniform(5, 8))), rng.uniform(-40, 40), 0, 360, (colour * rng.uniform(0.7, 1.4)).tolist(), -1, cv2.LINE_AA)
    lamp(image, 1300, 420, 6, 0.8)
    return grade(image, rng, "#ffeed8", 0.9, 0.92)


PLANES = {"harbour": harbour, "night-city": night_city, "fleet": fleet, "monument": monument, "gymnasium": gymnasium, "chamber": chamber}

if __name__ == "__main__":
    render(PLANES, 3000)
