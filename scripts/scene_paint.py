"""Brushwork shared by the scene-painting scripts. Preparation only.

Crops public-domain paintings and lays brush strokes over them with a seeded
generator, so a scene can be read, changed and rendered again exactly.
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
    "room": ROOT / "staging/italia/met-town-source.jpg",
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


def shadow(image, x, y, width, height, strength=0.55):
    mask = np.zeros(image.shape[:2], np.float32)
    cv2.ellipse(mask, (int(x), int(y)), (int(width), int(height)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    blend(image, bgr("#14130e"), cv2.GaussianBlur(mask, (0, 0), max(2, height / 2)) * strength)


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


class Parts:
    """Objects lifted off the painting so the scene can move them.

    A scene is painted twice from one seed, with each lifted object laid once on
    black and once on white. The difference is its exact transparency, and the
    painting itself comes out without it.
    """
    ground = None      # 0.0 or 1.0 while painting, None when nothing is lifted
    on_black = {}
    done = {}          # name -> [colour, alpha]
    finish = None
    _saved = None


def lift(image, name):
    if Parts.ground is None:
        return
    Parts._saved = (name, image.copy())
    image[:] = Parts.ground


def drop(image):
    if Parts.ground is None:
        return
    name, before = Parts._saved
    if Parts.ground == 0.0:
        Parts.on_black[name] = image.copy()
    else:
        black = Parts.on_black[name]
        alpha = np.clip(1 - (image - black).mean(axis=2, keepdims=True), 0, 1)
        Parts.done[name] = [np.clip(black / np.maximum(alpha, 1e-3), 0, 1), alpha]
    image[:] = before


def relight(image, change):
    """Apply a late change of light to the painting and to its lifted parts."""
    for part in Parts.done.values():
        part[0] = change(part[0])
    return change(image)


def grade(image, rng, tint="#ffffff", gamma=1.0, saturation=1.0):
    Parts.finish = (tint, gamma, saturation)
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


# A nineteenth-century cart on Daubigny's road, in the painting's own pixels.
CART = (1040, 1080, 180, 170)


def ridge(image, rng, base, height, colour, scale, floor=H, storm=True):
    """One mountain line, painted down its slopes and fading into mist at the foot."""
    xs = np.linspace(-20, W + 20, 90)
    line = np.interp(np.arange(0, 90), np.arange(0, 91, scale), rng.random(90 // scale + 1)) + rng.normal(0, 0.035, 90)
    ys = base - height * (0.25 + 0.75 * line)
    polygon = list(zip(xs, ys)) + [(W + 20, floor), (-20, floor)]
    layer, slope = image.copy(), (noise(rng, 130) - 0.5) * 2.6
    fill_strokes(layer, rng, polygon, [bgr(colour) * 1.08, bgr(colour), bgr(colour) * 0.9], lambda p: (slope[int(np.clip(p[1], 0, H - 1)), int(np.clip(p[0], 0, W - 1))], 1), 6, 46, 5)
    # Broad light and shade break the line into spurs and gullies. Left to run
    # over the sky as well, it darkens the cloud above into a storm.
    spurs = cv2.GaussianBlur(noise(rng, 110), (0, 0), 3)[..., None]
    shaded = np.clip(layer * (0.72 + 0.56 * spurs), 0, 1)
    layer = shaded if storm else np.where(np.abs(layer - image).max(axis=2, keepdims=True) > 1e-6, shaded, layer)
    mist = np.clip((np.arange(H) - base) / 90, 0, 0.55)[:, None, None]
    image[:] = layer * (1 - mist) + image * mist


def meadow(image, rng, top, source_x=1500, source_y=1130, width=1050):
    part = crop(remove(load("road"), [CART]), source_x, source_y, width, size=(W, H - top))
    edge = np.clip(np.arange(H - top) / 26, 0, 1)[:, None, None]
    image[top:] = image[top:] * (1 - edge) + part * edge


def tent(image, rng, x, y, size, tone=1.0):
    shadow(image, x + size * 0.2, y + 3, size * 0.9, size * 0.08, 0.5)
    peak, depth = (x, y - size * 0.72), size * 0.7
    fill_strokes(image, rng, [(x + size * 0.5, y), peak, (x + depth, y - size * 0.76), (x + size * 0.5 + depth, y - size * 0.07)], [bgr("#8c7350") * tone, bgr("#5d4933") * tone], (0.5, 0.72), 5, size * 0.3)
    fill_strokes(image, rng, [(x - size * 0.5, y), peak, (x + size * 0.5, y)], [bgr("#c9ac7b") * tone, bgr("#96794f") * tone], (0.1, 1), 5, size * 0.3)
    fill_strokes(image, rng, [(x - size * 0.13, y), (x, y - size * 0.56), (x + size * 0.13, y)], [bgr("#1d150e")], (0, 1), 4, size * 0.2)


def masonry(image, rng, polygon, colours, course=36, block=80, joint="#5e4a35"):
    """A block wall: strokes for the stone, then joints kept inside the shape."""
    before = image.copy()
    fill_strokes(image, rng, polygon, colours, (1, 0), 7, 66, 6)
    x, y, w, h = cv2.boundingRect(np.asarray(polygon, np.float32))
    lined = image.copy()
    for row, line in enumerate(np.arange(y + course, y + h, course)):
        brush(lined, rng, (x, line), (x + w, line), bgr(joint), 2.4, 0.55)
        for step in np.arange(x + block * (0.4 + 0.5 * (row % 2)), x + w, block):
            brush(lined, rng, (step, line - course), (step, line), bgr(joint), 2, 0.45)
    mask = np.abs(image - before).max(axis=2, keepdims=True) > 1e-6
    image[:] = np.where(mask, lined, image)


def lamp(image, x, y, size, strength=0.9):
    glow = np.zeros((H, W), np.float32)
    cv2.circle(glow, (int(x), int(y)), max(1, int(size)), 1.0, -1, cv2.LINE_AA)
    halo = cv2.GaussianBlur(glow, (0, 0), size * 3.2)[..., None] * 5
    image[:] = np.clip(image + halo * bgr("#ff9a3c") * 0.5 * strength + cv2.GaussianBlur(glow, (0, 0), size * 0.5)[..., None] * bgr("#ffe2a0") * strength, 0, 1)


def render(planes, seed):
    """Paint every plane, or only those named after the output directory."""
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    for index, (name, paint) in enumerate(planes.items()):
        if len(sys.argv) > 2 and name not in sys.argv[2:]:
            continue
        Parts.on_black, Parts.done = {}, {}
        for Parts.ground in (0.0, 1.0):
            result = paint(np.random.default_rng(seed + index))
        cv2.imwrite(str(output / f"{name}.png"), np.round(result * 255).astype(np.uint8))
        for part, (colour, alpha) in Parts.done.items():
            save_part(output / f"{name}--{part}.png", colour, alpha)
        print(name, flush=True)


def save_part(path, colour, alpha):
    """Crop a lifted object, grade it like its painting, and note where it sat."""
    tint, gamma, saturation = Parts.finish
    colour = np.clip(colour, 0, 1) ** gamma
    grey = colour.mean(axis=2, keepdims=True)
    colour = np.clip((grey + (colour - grey) * saturation) * bgr(tint), 0, 1)
    ys, xs = np.where(alpha[..., 0] > 0.03)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    cut = np.dstack([colour, alpha])[y0:y1, x0:x1]
    cv2.imwrite(str(path), np.round(cut * 255).astype(np.uint8))
    path.with_suffix(".txt").write_text(f"{x0} {y0} {x1 - x0} {y1 - y0}\n")
