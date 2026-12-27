"""Computes the quiet background sounds from a seed. No recordings, no model.

Each one is a loop of filtered noise shaped to suggest a place: it is an
impression, not a claim about how anywhere sounded.

Run: python scripts/synthesize-ambience.py   (needs numpy, scipy and ffmpeg)
"""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

ROOT = Path(__file__).resolve().parent.parent
OUT = "public/assets/shared/audio"
RATE, SECONDS = 22050, 12
N = RATE * SECONDS
T = np.arange(N) / RATE


def band(signal, low, high):
    """Filter in a way that wraps round, so the loop has no seam."""
    sos = butter(2, [low, high], "bandpass", fs=RATE, output="sos")
    return sosfiltfilt(sos, np.tile(signal, 3))[N:2 * N]


def noise(rng, low, high):
    out = band(rng.standard_normal(N), low, high)
    return out / out.std()


def slow(rng, waves, floor=0.0):
    """A slow swell between floor and 1 that repeats with the loop."""
    out = sum(rng.uniform(0.4, 1) * np.sin(2 * np.pi * (k * T / SECONDS + rng.random())) for k in waves)
    out = (out - out.min()) / (out.max() - out.min())
    return floor + (1 - floor) * out


def scatter(rng, count, make):
    """Lay short sounds round the loop, letting the last ones wrap."""
    out = np.zeros(N)
    for _ in range(count):
        grain = make()
        at = rng.integers(N)
        out[(at + np.arange(len(grain))) % N] += grain
    return out


def sea(rng):
    swell = slow(rng, (2, 3), 0.12) ** 1.6
    return noise(rng, 60, 420) * (0.5 + 0.5 * swell) + 0.7 * noise(rng, 500, 4200) * swell


def river(rng):
    def gurgle():
        n = rng.integers(500, 1700)
        t = np.arange(n) / RATE
        start = rng.uniform(320, 1100)
        return rng.uniform(0.2, 1) * np.sin(2 * np.pi * (start * t + rng.uniform(500, 2600) * t * t)) * np.hanning(n)
    return 0.75 * noise(rng, 350, 3600) * slow(rng, (3, 5, 8), 0.65) + 0.45 * scatter(rng, 260, gurgle)


def rain(rng):
    def drop():
        n = rng.integers(60, 260)
        return rng.uniform(0.3, 2.4) * rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 5))
    return 0.8 * noise(rng, 900, 8200) * slow(rng, (1, 2, 5), 0.7) + 0.35 * noise(rng, 90, 380) + 0.6 * scatter(rng, 900, drop)


def fire(rng):
    def crackle():
        n = rng.integers(40, 420)
        return rng.exponential(1.5) * rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 7))
    return 0.9 * noise(rng, 45, 260) * slow(rng, (4, 7, 11), 0.5) + 0.22 * noise(rng, 400, 2200) + 1.1 * scatter(rng, 240, crackle)


def crowd(rng):
    """Many made-up voices: buzzes through moving vowel shapes, never words."""
    out = np.zeros(N)
    for _ in range(34):
        pitch = rng.uniform(95, 230) * (1 + 0.05 * slow(rng, (3, 7, 13)))
        phase = np.cumsum(pitch) / RATE
        buzz = sum(np.sin(2 * np.pi * k * phase + rng.random() * 6) / k for k in range(1, 9))
        centre = rng.uniform(420, 1500)
        voice = band(buzz, centre * 0.75, centre * 1.3)
        out += voice / voice.std() * np.clip(slow(rng, rng.integers(9, 46, 5)) - 0.35, 0, 1) * rng.uniform(0.3, 1)
    return out / out.std() + 0.35 * noise(rng, 200, 1600)


def night(rng):
    out = 0.35 * noise(rng, 70, 420) * slow(rng, (1, 2), 0.4)
    for pitch, beats, level in ((4150, 16, 0.5), (4620, 21, 0.3), (3740, 12, 0.26)):
        chirp = np.clip(np.sin(2 * np.pi * (beats * T / SECONDS + rng.random())), 0, 1) ** 1.5
        out += level * np.sin(2 * np.pi * pitch * T) * chirp * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * T))
    return out


def march(rng):
    """Boots in step, a little ragged, on dry ground."""
    out = 0.12 * noise(rng, 100, 900)
    steps = 22
    for step in range(steps):
        for _ in range(9):
            n = 2600
            at = int((step + rng.normal(0, 0.035)) * N / steps)
            hit = noise_grain(rng, n)
            out[(at + np.arange(n)) % N] += hit * rng.uniform(0.3, 1)
    return out


def noise_grain(rng, n):
    raw = np.cumsum(rng.standard_normal(n))
    raw -= np.linspace(raw[0], raw[-1], n)
    grit = rng.standard_normal(n) * 0.5
    return (raw / (np.abs(raw).max() + 1e-6) * 1.3 + grit) * np.exp(-np.arange(n) / 330)


SOUNDS = {"sea": sea, "river": river, "rain": rain, "fire": fire, "crowd": crowd, "night": night, "march": march}


def main():
    path = ROOT / "content/assets/manifest.json"
    manifest = [row for row in json.loads(path.read_text()) if not row["file"].startswith(OUT)]
    (ROOT / OUT).mkdir(parents=True, exist_ok=True)
    for index, (name, make) in enumerate(SOUNDS.items()):
        seed = 4100 + index
        signal = make(np.random.default_rng(seed))
        signal = np.tanh(signal / signal.std() * 0.16 / 0.9) * 0.9
        file = f"{OUT}/{name}.mp3"
        with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
            wavfile.write(wav.name, RATE, np.round(signal * 32767).astype(np.int16))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav.name, "-map_metadata", "-1", "-b:a", "40k", str(ROOT / file)], check=True)
        digest = hashlib.sha256((ROOT / file).read_bytes()).hexdigest()
        manifest.append({
            "file": file, "source": "https://github.com/Coder909-byte/imperium-", "licence": "Project-made procedural sound", "retrieved": "2026-12-27",
            "artist": "scripts/synthesize-ambience.py", "institution": "Imperium",
            "notes": f"A background loop computed from a seed: no recording and no sound model. An impression of a place, not a reconstruction. Output SHA-256 {digest}.",
            "procedural": {"script": "scripts/synthesize-ambience.py", "name": name, "seed": seed},
            "approval": {
                "scope": "procedural-sound", "at": "2026-12-27",
                "by": "Project owner (chat 2026-12-27: make the site more interactive in all regions, without asking). Not yet reviewed by ear.",
                "rightsUrl": "https://github.com/Coder909-byte/imperium-",
                "rightsStatement": "Made by this project's own code; contains no third-party recording.",
            },
        })
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
