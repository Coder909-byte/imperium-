"""Builds the cloaked townspeople from the owner-approved Gallic figure parts.

The infantry parts were painted with weapons. Here the head and boots are kept
and a long woollen cloak, woven from the figure's own tunic cloth, covers the
rest, so ordinary people can walk through a scene unarmed.

Run: python scripts/build-townspeople-rigs.py   (needs numpy, opencv, pillow)
"""
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / "public/assets/gallia"
OUT = ROOT / "public/assets/shared/townspeople"
MANIFEST = ROOT / "content/assets/manifest.json"
W, H = 210, 322
SOURCE_ROW = "public/assets/gallia/gallic-infantry/body.webp"

# id, source figure, cloak colour, trim colour, hooded
PEOPLE = [
    ("townsman_ochre", "gallic-infantry", (196, 158, 104), (112, 62, 40), False),
    ("townsman_blue", "gallic-infantry-blue", (112, 128, 150), (196, 170, 118), False),
    ("townsman_hood", "gallic-infantry", (142, 92, 78), (84, 50, 46), True),
]


def load(folder, name):
    return np.asarray(Image.open(PARTS / folder / f"{name}.webp").convert("RGBA")).astype(np.float32) / 255


def weave(folder):
    """Even cloth texture, with the tunic's own shading divided out."""
    body = load(folder, "body")
    patch = body[36:74, 52:104, :3].mean(axis=2)
    patch = patch / cv2.GaussianBlur(patch, (0, 0), 2.5)
    tile = np.block([[patch, patch[:, ::-1]], [patch[::-1], patch[::-1, ::-1]]])
    return np.tile(tile, (H // tile.shape[0] + 1, W // tile.shape[1] + 1))[:H, :W]


def cloak(folder, colour, trim, rng):
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    down = ys / H
    centre = W / 2 + 4 * np.sin(down * 3)
    # Narrow at the neck, over the shoulders, then falling almost straight.
    shoulder = np.sqrt(np.clip(ys / 46, 0, 1))
    half = 20 + 50 * shoulder + 26 * down ** 1.4 + 2.5 * np.sin(down * 17)
    hem = H - 8 + 5 * np.sin(xs / 13) - 6 * ((xs - centre) / half) ** 2
    across = (xs - centre) / half
    mask = np.clip((half - np.abs(xs - centre)) / 1.6, 0, 1) * np.clip((hem - ys) / 1.6, 0, 1)
    # Folds hang from the shoulder and open towards the hem.
    folds = np.zeros((H, W), np.float32)
    for place in np.linspace(-0.82, 0.82, 8) + rng.uniform(-0.06, 0.06, 8):
        line = place * (0.62 + 0.38 * down) + 0.03 * np.sin(down * 6 + place * 9)
        folds += np.exp(-((across - line) / 0.055) ** 2) * (0.35 + 0.65 * down)
        folds -= 0.6 * np.exp(-((across - line - 0.075) / 0.05) ** 2) * (0.35 + 0.65 * down)
    edge = across - (0.24 - 0.34 * down)  # the cloak's overlapping front edge
    light = 0.98 + 0.2 * across - 0.42 * across ** 2 - 0.24 * folds - 0.12 * down
    light -= 0.32 * np.exp(-(np.clip(edge, 0, 9) / 0.05)) * (edge > 0)
    image = (np.array(colour, np.float32) / 255)[None, None] * light[..., None]
    band = (np.abs(edge + 0.03) < 0.022) | (np.abs(hem - ys - 11) < 3.5)
    image[band] = (np.array(trim, np.float32) / 255) * light[band][:, None]
    image *= (0.6 + 0.4 * weave(folder))[..., None]
    outline = cv2.erode(mask, np.ones((3, 3))) < 0.9
    image[outline] *= 0.45
    return np.dstack([np.clip(image, 0, 1), mask])


def hood(head, colour, folder):
    """Cloth over the hair, leaving the face as it was painted."""
    h, w = head.shape[:2]
    pad = 10
    canvas = np.zeros((h + pad, w + pad * 2, 4), np.float32)
    canvas[pad:, pad:pad + w] = head
    ys, xs = np.mgrid[0:h + pad, 0:w + pad * 2].astype(np.float32)
    outer = ((xs - 54) / 37) ** 2 + ((ys - 48) / 42) ** 2 < 1
    outer |= (np.abs(xs - 50) < 25 + (ys - 50) * 0.16) & (ys > 44) & (ys < h + 4)
    face = ((xs - 76) / 27) ** 2 + ((ys - 54) / 35) ** 2 < 1
    cloth = (outer & ~face).astype(np.float32)
    cloth = cv2.GaussianBlur(cloth, (0, 0), 0.8)
    light = 0.95 - 0.35 * ((xs - 46) / 44) ** 2 - 0.16 * np.sin(xs / 5.5 + ys / 19)
    rim = cv2.GaussianBlur(face.astype(np.float32), (0, 0), 4)
    light -= 0.45 * rim
    texture = weave(folder)[:h + pad, :w + pad * 2]
    paint = (np.array(colour, np.float32) / 255) * (light * (0.6 + 0.4 * texture))[..., None]
    canvas[..., :3] = canvas[..., :3] * (1 - cloth[..., None]) + paint * cloth[..., None]
    canvas[..., 3] = np.maximum(canvas[..., 3] * (outer | face | (xs > 70)), cloth)
    return np.clip(canvas, 0, 1), pad


def save(array, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.round(array * 255).astype(np.uint8)).save(path, quality=84, method=6)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def track(*values):
    return [{"t": t, "rot": rot, "ease": "sine.inOut", **({"dy": dy} if dy else {})} for t, rot, dy in values]


def clips():
    stride = {
        "leg_near": track((0, -13, 0), (0.5, 8, 0), (1, -13, 0)),
        "leg_far": track((0, 13, 0), (0.5, -8, 0), (1, 13, 0)),
    }
    base = {"loop": True, "midlineExemptParts": ["leg_near", "leg_far"]}
    return [
        {"id": "idle", "durationMs": 3900, **base, "tracks": {
            "body": track((0, -0.5, 0), (0.5, 0.7, 0), (1, -0.5, 0)), "head": track((0, -1.5, 0), (0.35, 2.5, 0), (0.7, -0.5, 0), (1, -1.5, 0))}},
        {"id": "talk", "durationMs": 2100, **base, "tracks": {
            "body": track((0, -1, 0), (0.4, 1.6, 0), (0.7, -0.4, 0), (1, -1, 0)), "head": track((0, -3, 0), (0.25, 4, 0), (0.5, -2, 0), (0.75, 5, 0), (1, -3, 0))}},
        {"id": "march", "durationMs": 1240, **base, "locomotion": True, "symmetricPairs": [["leg_near", "leg_far"]], "tracks": {
            **stride, "body": track((0, 0.6, 0), (0.25, 1.2, -5), (0.5, 0.6, 0), (0.75, 1.2, -5), (1, 0.6, 0)), "head": track((0, -1, 0), (0.5, 1, 0), (1, -1, 0))}},
    ]


def main():
    manifest = json.loads(MANIFEST.read_text())
    source = next(row for row in manifest if row["file"] == SOURCE_ROW)
    prefix = "public/assets/shared/townspeople/"
    manifest = [row for row in manifest if not row["file"].startswith(prefix)]
    for index, (rig, folder, colour, trim, hooded) in enumerate(PEOPLE):
        rng = np.random.default_rng(1700 + index)
        head = load(folder, "head")
        pivot = [round(head.shape[1] * 0.48, 2), head.shape[0] - 5]
        if hooded:
            head, pad = hood(head, colour, folder)
            pivot = [pivot[0] + pad, pivot[1] + pad]
        images = {"body": cloak(folder, colour, trim, rng), "head": head}
        for name, image in images.items():
            file = f"{prefix}{rig}/{name}.webp"
            digest = save(image, ROOT / file)
            manifest.append({
                "file": file, "source": source["source"], "licence": source["licence"], "retrieved": "2026-12-27",
                "artist": source.get("artist", "AI-assisted composition"), "institution": "Imperium",
                "notes": f"Invented, representative townsperson; not a portrait and not a reconstruction of regional dress. Built by scripts/build-townspeople-rigs.py; no image-generation model was used in this step. Output SHA-256 {digest}.",
                "approval": {**source["approval"], "scope": "character-draft", "at": "2026-12-27",
                             "by": "Project owner (chat 2026-12-27: make the animation better in all regions, without asking). The finished figures have not been reviewed yet."},
                "derivation": {**source["derivation"], "modifications": "Provisional townsperson part. Head kept from the approved Gallic figure; cloak drawn by script with that figure's own cloth texture."},
            })
        legs = {name: load(folder, name).shape for name in ("leg_near", "leg_far")}
        parts = [
            {"id": "body", "texture": f"shared/townspeople/{rig}/body.webp", "size": [W, H], "pivot": [W / 2, 176], "parent": None, "rest": {"x": 0, "y": -180}, "zOrder": 3},
            {"id": "head", "texture": f"shared/townspeople/{rig}/head.webp", "size": [head.shape[1], head.shape[0]], "pivot": pivot, "parent": "body", "rest": {"x": 6, "y": -164}, "zOrder": 4},
            {"id": "leg_near", "texture": f"gallia/{folder}/leg_near.webp", "size": [legs["leg_near"][1], legs["leg_near"][0]], "pivot": [36, 5], "parent": "body", "rest": {"x": 16, "y": -5}, "zOrder": 2},
            {"id": "leg_far", "texture": f"gallia/{folder}/leg_far.webp", "size": [legs["leg_far"][1], legs["leg_far"][0]], "pivot": [40, 5], "parent": "body", "rest": {"x": -36, "y": -5}, "zOrder": 1},
        ]
        (ROOT / f"content/rigs/{rig}.json").write_text(json.dumps({"id": rig, "draft": True, "parts": parts, "clips": clips()}, indent=2) + "\n")
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
