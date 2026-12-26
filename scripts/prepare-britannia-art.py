"""Compose Britannia's scene planes from public-domain paintings already in the repo.

Usage: <temporary-venv>/bin/python scripts/prepare-britannia-art.py <output-dir> [name ...]
Requires numpy and opencv-python-headless, preparation only.

Skies, ground, trees, water and the temple are crops of the source paintings.
Buildings, wreckage, fire and smoke are brush strokes drawn by this script, so
every added shape can be read, changed and reproduced. Nothing here is a survey
of a real site. Each plane has a fixed seed and renders the same every time.
"""
from pathlib import Path
import sys
import cv2
import numpy as np

W, H = 1600, 686
ROOT = Path(__file__).resolve().parent.parent / "content/assets"
SOURCES = {
    "road": ROOT / "staging/gallia/daubigny-source.jpg",
    "pond": ROOT / "staging/italia/met-river-source.jpg",
    "city": ROOT / "shell/cole-consummation.webp",
}


def load(name):
    return cv2.imread(str(SOURCES[name])).astype(np.float32) / 255


def crop(image, x, y, width, flip=False, size=(W, H)):
    height = round(width * size[1] / size[0])
    part = image[y:y + height, x:x + width]
    if part.shape[:2] != (height, width):
        raise ValueError(f"crop leaves the painting: {part.shape} for {width}x{height}")
    part = cv2.resize(part, size, interpolation=cv2.INTER_CUBIC if width < size[0] else cv2.INTER_AREA)
    return np.clip(part[:, ::-1] if flip else part, 0, 1).copy()


def noise(rng, scale, shape=(H, W)):
    """Smooth layered noise in 0..1; scale is the largest blob in pixels."""
    total = np.zeros(shape, np.float32)
    weight = 1.0
    while scale >= 3:
        cells = rng.random((shape[0] // scale + 3, shape[1] // scale + 3)).astype(np.float32)
        total += weight * cv2.resize(cells, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
        weight, scale = weight * 0.55, scale // 2
    low, high = np.percentile(total, [1, 99])
    return np.clip((total - low) / (high - low), 0, 1)


def blend(image, colour, mask):
    mask = np.clip(mask, 0, 1)[..., None]
    image[:] = image * (1 - mask) + np.asarray(colour, np.float32) * mask


def bgr(text):
    return np.array([int(text[i:i + 2], 16) for i in (5, 3, 1)], np.float32) / 255


def brush(image, rng, start, end, colour, width, opacity=0.85):
    """One loaded stroke: parallel bristles that vary in tone and run dry."""
    start, end = np.asarray(start, float), np.asarray(end, float)
    along = end - start
    length = max(1.0, float(np.hypot(*along)))
    across = np.array([-along[1], along[0]]) / length
    reach = int(width + 4)
    x0, y0 = np.floor(np.minimum(start, end)).astype(int) - reach
    x1, y1 = np.ceil(np.maximum(start, end)).astype(int) + reach
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, image.shape[1]), min(y1, image.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    paint = image[y0:y1, x0:x1].copy()
    for offset in np.arange(-width / 2, width / 2 + 0.5, 1.6):
        a = start + across * offset + along * rng.uniform(0, 0.08) - (x0, y0)
        b = end + across * offset - along * rng.uniform(0, 0.16) - (x0, y0)
        tone = np.clip(colour * rng.uniform(0.8, 1.2) + rng.normal(0, 0.012), 0, 1)
        cv2.line(paint, np.round(a * 16).astype(int), np.round(b * 16).astype(int), tone.tolist(), 2, cv2.LINE_AA, 4)
    image[y0:y1, x0:x1] = image[y0:y1, x0:x1] * (1 - opacity) + paint * opacity


def fill_strokes(image, rng, polygon, colours, direction, width, length, coverage=5.0):
    """Cover a polygon with strokes, shading from its first colour to its last."""
    polygon = np.asarray(polygon, np.float32)
    x, y, w, h = cv2.boundingRect(polygon)
    layer = image.copy()
    for _ in range(int(coverage * w * h / (width * length)) + 12):
        point = np.array([rng.uniform(x, x + w), rng.uniform(y, y + h)])
        place = np.clip((point[0] - x) / max(w, 1), 0, 0.999) * (len(colours) - 1)
        base = colours[int(place)] * (1 - place % 1) + colours[int(place) + 1] * (place % 1) if len(colours) > 1 else colours[0]
        heading = np.asarray(direction(point) if callable(direction) else direction, float)
        heading = heading / np.hypot(*heading) * length * rng.uniform(0.6, 1.2)
        brush(layer, rng, point - heading / 2, point + heading / 2, base * rng.uniform(0.72, 1.2), width)
    mask = np.zeros(image.shape[:2], np.float32)
    cv2.fillPoly(mask, [np.round(polygon * 16).astype(int)], 1.0, cv2.LINE_AA, 4)
    mask = cv2.GaussianBlur(mask, (0, 0), 0.9)[..., None]
    image[:] = image * (1 - mask) + layer * mask


THATCH = [bgr("#8f7a4c"), bgr("#6f5b38"), bgr("#3a2f21")]
DAUB = [bgr("#8a7455"), bgr("#6a5640"), bgr("#3d3226")]


def shadow(image, x, y, width, height, strength=0.55):
    mask = np.zeros(image.shape[:2], np.float32)
    cv2.ellipse(mask, (int(x), int(y)), (int(width), int(height)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    blend(image, bgr("#14130e"), cv2.GaussianBlur(mask, (0, 0), max(2, height / 2)) * strength)


def roundhouse(image, rng, x, y, radius, door=True, tone=1.0):
    """A thatched cone over a low wall. y is where the wall meets the ground."""
    wall, eave, apex = radius * 0.34, radius * 1.16, np.array([x, y - radius * 1.5])
    shadow(image, x + radius * 0.35, y + radius * 0.04, radius * 1.35, max(4, radius * 0.16))
    curve = [(x + radius * np.cos(t), y + radius * 0.16 * np.sin(t)) for t in np.linspace(0, np.pi, 24)]
    top = [(px, py - wall) for px, py in curve]
    fill_strokes(image, rng, curve + top[::-1], [c * tone for c in DAUB], (0, 1), max(3, radius * 0.05), wall * 0.8)
    if door:
        width = radius * 0.17
        fill_strokes(image, rng, [(x - width, y + radius * 0.15), (x - width * 0.9, y - wall * 1.2), (x + width * 0.9, y - wall * 1.2), (x + width, y + radius * 0.15)],
                     [bgr("#120e0a")], (0, 1), 4, wall * 0.6)
    skirt = [(x + eave * np.cos(t), y - wall * 0.82 + eave * 0.15 * np.sin(t)) for t in np.linspace(0, np.pi, 28)]
    fill_strokes(image, rng, [tuple(apex + (radius * 0.05, 0))] + skirt + [tuple(apex - (radius * 0.05, 0))], [c * tone for c in THATCH],
                 lambda p: p - apex + (0, 1), max(3, radius * 0.045), radius * 0.42, 7)
    for px, py in skirt[1:-1]:
        brush(image, rng, (px, py - 3), (px + rng.uniform(-2, 2), py + radius * 0.06), bgr("#2a2116"), max(2, radius * 0.05), 0.6)


def timber_house(image, rng, x, y, width, height, burning=False):
    """A plain rectangular timber house seen a little from one side."""
    side, roof = width * 0.32, height * 0.75
    lit = bgr("#7d3f20") if burning else bgr("#5f4f3d")
    shadow(image, x + width * 0.6, y + 3, width * 0.8, max(4, height * 0.12), 0.45)
    front = [(x, y), (x, y - height), (x + width, y - height), (x + width, y)]
    fill_strokes(image, rng, front, [lit, lit * 0.62], (0, 1), 5, height * 0.4)
    fill_strokes(image, rng, [(x + width, y), (x + width, y - height), (x + width + side, y - height * 0.94), (x + width + side, y - height * 0.06)], [bgr("#241c16")], (0, 1), 5, height * 0.4)
    ridge = y - height - roof
    fill_strokes(image, rng, [(x - 6, y - height + 5), (x + side * 0.5, ridge), (x + width + side * 0.5, ridge), (x + width + 6, y - height + 5)],
                 [bgr("#4b3a2a"), bgr("#2d231b")], (-side * 0.5, roof), 5, roof * 0.4)
    fill_strokes(image, rng, [(x + width + 6, y - height + 5), (x + width + side * 0.5, ridge), (x + width + side + 5, y - height * 0.92)], [bgr("#1c1612")], (0.3, 1), 5, roof * 0.35)
    for place in (0.2, 0.62):
        opening = [(x + width * place, y - height * 0.2), (x + width * place, y - height * 0.7), (x + width * (place + 0.16), y - height * 0.7), (x + width * (place + 0.16), y - height * 0.2)]
        fill_strokes(image, rng, opening, [bgr("#f08a2e") if burning else bgr("#15110d")], (0, 1), 4, height * 0.25)


def flames(image, rng, x, y, width, height, count=60):
    """Tapered strokes from red to pale yellow, with their glow on nearby paint."""
    glow = np.zeros(image.shape[:2], np.float32)
    cv2.ellipse(glow, (int(x), int(y - height * 0.35)), (int(width * 0.8), int(height * 0.7)), 0, 0, 360, 1.0, -1)
    glow = cv2.GaussianBlur(glow, (0, 0), max(6, height * 0.42))[..., None]
    image[:] = np.clip(image + glow * bgr("#ff7a22") * 0.42, 0, 1)
    layer, touched = image.copy(), np.zeros(image.shape[:2], np.float32)
    for tint, size in (("#8f2a0c", 1.0), ("#d9571a", 0.8), ("#ff9a35", 0.56), ("#ffdf94", 0.3)):
        for _ in range(count):
            spread = np.clip(rng.normal(0, 0.36), -0.9, 0.9)
            tall = height * size * rng.uniform(0.3, 1.0) * max(0.18, 1 - spread * spread * 1.4)
            sway, lean = rng.uniform(-0.1, 0.1) * tall, rng.uniform(0.02, 0.24) * tall
            foot = np.array([x + spread * width * 0.62, y + rng.uniform(-3, 5)])
            thick = max(2.5, width * 0.075 * size)
            path = [foot + (sway * np.sin(t * 5) + lean * t * t, -tall * t) for t in np.linspace(0, 1, 7)]
            for step, (a, b) in enumerate(zip(path, path[1:])):
                ends, weight = (np.round(a * 16).astype(int), np.round(b * 16).astype(int)), max(1, round(thick * (1 - step / 6.5)))
                cv2.line(layer, *ends, (bgr(tint) * rng.uniform(0.85, 1.1)).tolist(), weight, cv2.LINE_AA, 4)
                cv2.line(touched, *ends, 1.0, weight + 2, cv2.LINE_AA, 4)
        layer = cv2.GaussianBlur(layer, (0, 0), 1.1)
    touched = cv2.GaussianBlur(touched, (0, 0), 1.4)[..., None]
    image[:] = image * (1 - touched) + np.clip(layer, 0, 1) * touched


def smoke(image, rng, x, y, width, height, colour="#2b2623", strength=0.8, lean=0.35):
    """A rising column that widens and leans with the wind."""
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    rise = np.clip((y - ys) / height, 0, 1.2)
    wander = (noise(rng, 160) - 0.5) * width * 0.9 * rise
    centre = x + lean * height * rise ** 1.4 + wander
    spread = width * (0.22 + 0.9 * rise)
    body = np.exp(-((xs - centre) / spread) ** 2) * (ys < y) * np.clip(1.15 - rise, 0, 1) * np.clip(rise * 9, 0, 1)
    billow = noise(rng, 90)
    mask = np.clip(body * (0.45 + billow * 1.1), 0, 1) * strength
    light = bgr(colour)[None, None] * (0.75 + 0.75 * noise(rng, 60)[..., None])
    image[:] = image * (1 - mask[..., None]) + np.clip(light, 0, 1) * mask[..., None]


def grade(image, rng, tint="#ffffff", gamma=1.0, saturation=1.0):
    image = np.clip(image, 0, 1) ** gamma
    grey = image.mean(axis=2, keepdims=True)
    image = (grey + (image - grey) * saturation) * bgr(tint)
    # One canvas weave over sources and additions keeps their surfaces alike.
    weave = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)
    return np.clip(image * (1 + 0.035 * weave[..., None]), 0, 1)


def remove(image, boxes):
    mask = np.zeros(image.shape[:2], np.uint8)
    for x, y, w, h in boxes:
        mask[y:y + h, x:x + w] = 255
    fixed = cv2.inpaint((image * 255).astype(np.uint8), mask, 7, cv2.INPAINT_TELEA)
    return fixed.astype(np.float32) / 255


# Nineteenth-century details in Daubigny's painting, in its own pixels.
CART, SPIRE, RED_HOUSE = (1070, 1090, 100, 145), (1345, 940, 48, 180), (690, 1030, 190, 110)


def road_without(*boxes):
    return remove(load("road"), boxes)


def farmstead(rng):
    image = crop(road_without(CART, SPIRE), 0, 440, 2560)
    for x, y, radius in ((1180, 398, 42), (1010, 396, 36), (505, 404, 58), (880, 408, 62)):
        roundhouse(image, rng, x, y, radius, tone=0.85)
    smoke(image, rng, 880, 318, 26, 210, "#8d8f8c", 0.5)
    roundhouse(image, rng, 270, 470, 118)
    smoke(image, rng, 270, 296, 34, 250, "#83857f", 0.5)
    fence(image, rng, [(20, 545), (150, 560), (330, 556), (450, 520)], 46)
    return grade(image, rng, gamma=0.88)


def fence(image, rng, points, height, broken=False):
    """Posts with woven rails; broken lengths lean and lose their rails."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        count = max(2, int(np.hypot(x1 - x0, y1 - y0) / (height * 0.42)))
        for i in range(count):
            t = i / count
            foot = np.array([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t])
            lean = rng.uniform(-0.9, 0.9) if broken else rng.uniform(-0.08, 0.08)
            tall = height * (rng.uniform(0.3, 1) if broken else rng.uniform(0.9, 1.08))
            brush(image, rng, foot, foot + (lean * tall, -tall), bgr("#3b2f22"), max(4, height * 0.11), 0.95)
        if not broken:
            for level in (0.3, 0.55, 0.8):
                brush(image, rng, (x0, y0 - height * level), (x1, y1 - height * level), bgr("#6b573b"), max(3, height * 0.1), 0.9)


def plundered(rng):
    image = crop(load("road"), 1240, 700, 1320, flip=True)
    image = image * np.linspace(0.95, 0.88, H, dtype=np.float32)[:, None, None]
    roundhouse(image, rng, 1390, 424, 100, tone=0.7)
    roundhouse(image, rng, 520, 420, 235, tone=0.95)
    smoke(image, rng, 1390, 285, 44, 280, "#4a4642", 0.75)
    fence(image, rng, [(800, 486), (1000, 478), (1240, 486)], 62, broken=True)
    fence(image, rng, [(1240, 486), (1420, 470), (1600, 474)], 62)
    ground = {"pot": bgr("#7a4a30"), "chest": bgr("#4d3823"), "cloth": bgr("#7c2f26")}
    for x, y, size in ((760, 520, 20), (800, 540, 15), (895, 516, 17)):
        shadow(image, x + 5, y + size * 0.7, size * 1.3, 6)
        fill_strokes(image, rng, [(x + size * np.cos(t), y + size * 0.85 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 20)], [ground["pot"], ground["pot"] * 0.35], (0.2, 1), 4, size)
        cv2.ellipse(image, (int(x - size * 0.1), int(y - size * 0.75)), (int(size * 0.5), max(2, int(size * 0.2))), 0, 0, 360, bgr("#1a100b").tolist(), -1, cv2.LINE_AA)
    shadow(image, 662, 556, 60, 9)
    fill_strokes(image, rng, [(622, 552), (620, 518), (700, 514), (704, 548)], [ground["chest"] * 1.15, ground["chest"] * 0.6], (1, -0.04), 5, 34)
    fill_strokes(image, rng, [(620, 518), (636, 502), (712, 498), (700, 514)], [bgr("#15100b")], (1, -0.04), 4, 30)
    fill_strokes(image, rng, [(636, 502), (640, 474), (716, 468), (712, 498)], [ground["chest"] * 0.8, ground["chest"] * 0.4], (1, -0.04), 5, 30)
    fill_strokes(image, rng, [(700, 566), (742, 548), (840, 566), (880, 586), (790, 592)], [ground["cloth"] * 1.2, ground["cloth"] * 0.7], (1, 0.2), 6, 40)
    return grade(image, rng, "#f4e6d2", 0.72, 0.95)


def colony(rng):
    image = crop(load("road"), 0, 0, 2560)
    image = image * bgr("#c99b7c")
    # The temple front alone, not Cole's imaginary city around it.
    source = load("city")
    outline = np.array(TEMPLE, np.float32)
    scale, place = 1.75, np.array([640, 60])
    x, y, w, h = cv2.boundingRect(outline)
    part = cv2.resize(source[y:y + h, x:x + w], None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    mask = np.zeros(part.shape[:2], np.float32)
    cv2.fillPoly(mask, [np.round((outline - (x, y)) * scale * 16).astype(int)], 1.0, cv2.LINE_AA, 4)
    mask = cv2.GaussianBlur(mask, (0, 0), 1.2)[..., None]
    view = image[place[1]:place[1] + part.shape[0], place[0]:place[0] + part.shape[1]]
    smoke(image, rng, 560, 420, 130, 430, "#2c2522", 0.9)
    smoke(image, rng, 1260, 420, 150, 430, "#2c2522", 0.92)
    view[:] = view * (1 - mask) + np.clip(part * bgr("#e8b48c") * 0.92, 0, 1) * mask
    earth = crop(load("road"), 420, 1238, 1450, size=(W, H - 424)) * bgr("#b08664") * 0.8
    earth *= np.linspace(1, 0.62, H - 424, dtype=np.float32)[:, None, None]
    edge = np.clip((np.arange(H - 424)[:, None] - 14 * noise(rng, 40, (H - 424, W))) / 9, 0, 1)[..., None]
    image[424:] = image[424:] * (1 - edge) + earth * edge
    for step, y in enumerate((436, 446, 457)):
        fill_strokes(image, rng, [(628 - step * 12, y), (628 - step * 12, y + 11), (1136 + step * 12, y + 11), (1136 + step * 12, y)], [bgr("#b98b6c") * (1 - step * 0.12), bgr("#6f4d3a")], (1, 0), 4, 60)
    for house in ((40, 462, 200, 82, False), (322, 476, 178, 70, True), (1196, 470, 186, 74, True), (1462, 462, 190, 84, False), (520, 496, 120, 46, False), (1090, 500, 126, 48, True)):
        timber_house(image, rng, *house[:4], burning=house[4])
    for x, y, width, height in ((425, 392, 170, 150), (1305, 380, 180, 170), (1165, 442, 100, 90), (110, 372, 70, 60)):
        flames(image, rng, x, y, width, height)
    for _ in range(34):
        x, y = rng.uniform(120, 1540), rng.uniform(505, 600)
        brush(image, rng, (x, y), (x + rng.uniform(20, 70), y - rng.uniform(-6, 24)), bgr("#1d1511"), rng.uniform(4, 9), 0.9)
    smoke(image, rng, 440, 300, 70, 330, "#3a2d28", 0.75)
    smoke(image, rng, 1320, 280, 80, 320, "#3a2d28", 0.75)
    return grade(image, rng, "#fff0e0", 0.84, 1.0)


# Traced round the temple front in the prepared Cole crop, in its own pixels.
TEMPLE = [(352, 500), (478, 440), (625, 506), (627, 530), (616, 538), (616, 676), (352, 676), (362, 536), (350, 524)]


def london(rng):
    image = np.clip(crop(load("pond"), 24, 80, 1140) * 1.9, 0, 1)
    sky = crop(load("road"), 0, 0, 2560) * bgr("#8a5a4c")
    value = cv2.GaussianBlur(image.min(axis=2), (0, 0), 1.0)
    rows = np.clip((330 - np.arange(H)) / 40, 0, 1)[:, None]
    mask = (np.clip((value - 0.42) / 0.2, 0, 1) * rows)[..., None]
    image = image * (1 - mask) * bgr("#8f8074") + sky * mask
    bank = 432
    glow = np.zeros((H, W), np.float32)
    cv2.ellipse(glow, (1080, 330), (560, 150), 0, 0, 360, 1.0, -1)
    image = np.clip(image + cv2.GaussianBlur(glow, (0, 0), 90)[..., None] * bgr("#d8581c") * 0.4, 0, 1)
    smoke(image, rng, 860, 380, 130, 400, "#2a211f", 0.9)
    smoke(image, rng, 1240, 380, 160, 400, "#2a211f", 0.92)
    for house in ((728, 424, 104, 40, False), (878, 418, 118, 60, True), (1046, 428, 88, 38, True), (1176, 420, 132, 52, True), (1362, 430, 98, 40, True), (1492, 422, 130, 56, False)):
        timber_house(image, rng, *house[:4], burning=house[4])
    for x, y, width, height in ((950, 336, 120, 120), (1100, 384, 80, 80), (1256, 344, 140, 150), (1420, 384, 90, 90), (1560, 360, 50, 45)):
        flames(image, rng, x, y, width, height)
    for x in np.arange(690, W, 9):
        brush(image, rng, (x, bank + rng.uniform(-6, 4)), (x + rng.uniform(20, 50), bank + rng.uniform(-4, 6)), bgr("#1b130e"), rng.uniform(5, 10), 0.9)
    # Water returns the light of the fires, broken by the painted ripples.
    depth = 170
    mirrored = cv2.GaussianBlur(image[bank - depth:bank][::-1].copy(), (0, 0), sigmaX=3, sigmaY=11)
    ripple = noise(rng, 24, (depth, W))[..., None]
    fade = (np.linspace(0.85, 0, depth)[:, None] * np.clip((np.arange(W) - 560) / 160, 0, 1)[None])[..., None]
    water = image[bank + 6:bank + 6 + depth]
    water[:] = np.clip(water + mirrored * fade * (0.25 + 0.75 * ripple) * bgr("#ffb070"), 0, 1)
    return grade(image, rng, "#fff0e4", 0.82, 0.95)


def narrow_ground(rng):
    image = crop(load("road"), 0, 440, 2560)
    meadow = crop(load("road"), 1360, 1090, 1200, size=(W, 330))
    fade = np.clip(np.arange(330) / 50, 0, 1)[:, None, None]
    image[356:] = image[356:] * (1 - fade) + meadow * fade
    trees = np.clip(load("pond") * 1.55, 0, 1)
    value = cv2.GaussianBlur(trees.min(axis=2), (0, 0), 0.8)
    leaf = np.clip((0.4 - value) / 0.1, 0, 1)
    def stand(x, y, w, h, left, base, width, flip=False, light=1.0):
        part, mask = trees[y:y + h, x:x + w], leaf[y:y + h, x:x + w].copy()
        mask *= np.clip((h - np.arange(h)) / (h * 0.16), 0, 1)[:, None]
        mask *= np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / 14, 0, 1)[None]
        size = (width, round(h * width / w))
        part, mask = cv2.resize(part, size, interpolation=cv2.INTER_CUBIC), cv2.resize(mask, size)
        if flip:
            part, mask = part[:, ::-1], mask[:, ::-1]
        top = base - size[1]
        x0, x1, y0 = max(left, 0), min(left + width, W), max(top, 0)
        view = image[y0:base, x0:x1]
        cut = mask[y0 - top:, x0 - left:x1 - left][..., None]
        view[:] = view * (1 - cut) + np.clip(part[y0 - top:, x0 - left:x1 - left] * light, 0, 1) * cut
    stand(560, 210, 600, 220, 330, 392, 560, light=0.9)
    stand(560, 210, 600, 220, 780, 394, 560, flip=True, light=0.85)
    stand(20, 70, 540, 370, -190, 500, 740)
    stand(20, 70, 540, 370, 1080, 505, 740, flip=True, light=0.92)
    return grade(image, rng, "#f3f1ea", 0.78, 0.92)


def burned_land(rng):
    image = crop(road_without(CART, SPIRE, RED_HOUSE), 0, 440, 2560, flip=True)
    scorch = noise(rng, 70) * 0.6 + noise(rng, 18) * 0.4
    burnt = np.clip((np.arange(H) - 372) / 40, 0, 1)[:, None] * np.clip((scorch - 0.24) * 3.2, 0, 0.8)
    grey = image.mean(axis=2, keepdims=True)
    image = image * (1 - burnt[..., None]) + (grey * 0.4 * bgr("#d8c9b8")) * burnt[..., None]
    for _ in range(900):
        x, y = rng.uniform(0, W), 400 + 286 * rng.random() ** 0.8
        near = (y - 380) / 306
        if burnt[min(int(y), H - 1), int(x)] > 0.45:
            brush(image, rng, (x, y), (x + rng.uniform(-5, 9) * near, y - (5 + 24 * near) * rng.uniform(0.5, 1)), bgr("#1c1814") * rng.uniform(0.8, 1.9), 1.6 + 2 * near, 0.8)
    for x, y, radius in ((1130, 415, 60), (420, 405, 44), (1290, 500, 165)):
        shadow(image, x, y, radius * 1.3, radius * 0.24, 0.8)
        for t in np.linspace(0, 2 * np.pi, 15):
            foot = np.array([x + radius * np.cos(t), y + radius * 0.17 * np.sin(t)])
            tall = radius * rng.uniform(0.12, 0.6)
            brush(image, rng, foot, foot + (rng.uniform(-0.2, 0.2) * tall, -tall), bgr("#17120e"), max(3, radius * 0.07), 0.95)
        for _ in range(4):
            foot = np.array([x + rng.uniform(-0.9, 0.5) * radius, y + rng.uniform(-0.1, 0.14) * radius])
            brush(image, rng, foot, foot + (radius * rng.uniform(0.4, 0.8), -radius * rng.uniform(0.2, 0.9)), bgr("#1d1712"), max(3, radius * 0.06), 0.9)
        smoke(image, rng, x, y - radius * 0.2, radius * 0.35, radius * 2.6, "#6d6a66", 0.55)
    return grade(image, rng, "#dfe4e8", 0.66, 0.7)


def cloaked_figure(rng):
    """Boudica from behind, following Dio's description and claiming no likeness.

    The mantle keeps real brushwork from Daubigny's field under its own dye.
    """
    image = np.ones((600, 400, 3), np.float32) * bgr("#3a2c22")
    alpha = np.zeros((600, 400), np.float32)

    def shape(points, colours, direction, width, length, coverage=7.0):
        fill_strokes(image, rng, points, colours, direction, width, length, coverage)
        cv2.fillPoly(alpha, [np.round(np.array(points, np.float32) * 16).astype(int)], 1.0, cv2.LINE_AA, 4)

    brush(image, rng, (318, 588), (300, 40), bgr("#6b4a2a"), 7, 1)
    cv2.line(alpha, (318, 588), (300, 40), 1.0, 7, cv2.LINE_AA)
    shape([(300, 46), (292, 30), (299, 2), (308, 30)], [bgr("#a9a9a2"), bgr("#6c6d69")], (0, 1), 3, 20)
    for left in (150, 206):
        shape([(left, 560), (left + 4, 590), (left + 42, 592), (left + 40, 556)], [bgr("#5a3e28"), bgr("#2e2016")], (1, 0.1), 4, 18)
    hem = [(112, 470), (104, 566), (150, 576), (206, 570), (262, 577), (290, 562), (282, 470)]
    shape(hem, [bgr("#8a6a34"), bgr("#6a3a2a"), bgr("#4a4a30"), bgr("#33261c")], (0, 1), 5, 46)
    for x in np.arange(112, 288, 17):
        brush(image, rng, (x, 474), (x - 4 + rng.uniform(-3, 3), 566), bgr("#c49a4a") * rng.uniform(0.5, 0.9), 2.4, 0.55)
    for y in (500, 524, 548):
        brush(image, rng, (108, y), (288, y + rng.uniform(-3, 3)), bgr("#7f2f24"), 3, 0.45)
    shape([(252, 176), (298, 214), (314, 262), (304, 282), (282, 268), (250, 236)], [bgr("#6b3a26"), bgr("#40251a")], (0.5, 1), 5, 34)
    shape([(296, 262), (318, 262), (320, 284), (300, 288)], [bgr("#c08a62"), bgr("#8d5f41")], (1, 0.2), 3, 12)
    mantle = [(158, 142), (118, 172), (98, 260), (84, 400), (78, 512), (128, 528), (190, 518), (246, 530), (292, 508), (282, 390), (270, 260), (258, 178), (224, 142)]
    dye = [bgr("#3f5a3c"), bgr("#34513f"), bgr("#263c30"), bgr("#18271f")]
    shape(mantle, dye, lambda p: (0.22 * (p[0] - 190) / 100, 1), 6, 90)
    mask = np.zeros((600, 400), np.float32)
    cv2.fillPoly(mask, [np.array(mantle, np.int32)], 1.0, cv2.LINE_AA)
    cloth = crop(load("road"), 1500, 1200, 260, size=(400, 600)).mean(axis=2)
    image *= 1 + ((cloth / cloth.mean()) - 1)[..., None] * mask[..., None] * 0.55
    for x in (112, 138, 170, 204, 236, 262):
        fold = [(190 + (x - 190) * (0.55 + 0.5 * t) + 4 * np.sin(t * 6 + x), 170 + 345 * t) for t in np.linspace(0, 1, 8)]
        for a, b in zip(fold, fold[1:]):
            brush(image, rng, a, b, bgr("#0f1a14"), 6, 0.5)
            brush(image, rng, np.add(a, (8, 0)), np.add(b, (8, 0)), bgr("#5f7f58"), 4, 0.35)
    shape([(164, 66), (152, 100), (160, 146), (222, 146), (230, 100), (218, 66), (192, 52)], [bgr("#a8622a"), bgr("#5e3216")], (0.05, 1), 4, 34)
    hair = [(162, 70), (146, 130), (138, 220), (146, 312), (168, 340), (186, 326), (204, 344), (228, 318), (242, 230), (236, 130), (220, 70), (192, 50)]
    shape(hair, [bgr("#c07a34"), bgr("#a4602a"), bgr("#5c3417")], lambda p: (0.12 * (p[0] - 192) / 40, 1), 4, 70, 9)
    for _ in range(46):
        x = rng.uniform(154, 230)
        brush(image, rng, (192 + (x - 192) * 0.7, rng.uniform(62, 120)), (x + rng.uniform(-6, 6), rng.uniform(230, 326)), bgr("#e0a050") * rng.uniform(0.5, 1), 2, 0.5)
    alpha = np.clip(cv2.GaussianBlur(alpha, (0, 0), 0.9), 0, 1)
    return np.dstack([np.clip(image * 0.95, 0, 1), alpha])


PLANES = {"farmstead": farmstead, "plundered-house": plundered, "colony": colony, "london": london, "narrow-ground": narrow_ground, "burned-land": burned_land, "boudica": cloaked_figure}

if __name__ == "__main__":
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    for index, (name, paint) in enumerate(PLANES.items()):
        if len(sys.argv) > 2 and name not in sys.argv[2:]:
            continue
        result = paint(np.random.default_rng(6100 + index))
        cv2.imwrite(str(output / f"{name}.png"), np.round(result * 255).astype(np.uint8))
        print(name, flush=True)
