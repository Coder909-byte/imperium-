# Graecia — The fall of Corinth, 147–146 BC

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 445–493 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | The Gallia infantry walks in beats four and five. The Gallic figures appear in beat three. Townspeople drawn for the project appear in beats two and three. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat five ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: crowd, march, fire. |
| Narration | Six recordings in the existing stock voice, 1,258,344 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 80 XP. |

## Sources

Pausanias 7.14–17 and extracts from Polybius 38–39 were read online through a reading tool. Polybius was alive at the time and says he saw the soldiers playing dice on paintings. No modern specialist account was consulted.

## How the pictures were made

`scripts/prepare-graecia-art.py` uses Cole's *Consummation*, Daubigny's landscape and the museum photograph of a painted Roman bedroom, all already in the repository. Columns, coins, spears, shackles, hills, seas, gate and fire are brush strokes drawn by the script. No image-generation model was used. It needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-graecia-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| GR-H1 | Both sources blame the Achaean leaders, and Polybius knew them personally. No one speaks for Critolaus or Diaeus. |
| GR-H2 | Army sizes are Pausanias's. The beats say so. |
| GR-H3 | Pausanias dates the end of the war to 140 BC. The story follows the accepted date of 146 BC. |
| GR-R1 | Cole's painting shows a festival in an imagined city. It stands in for the crowd at Corinth. |
| GR-R2 | The painting on the ground is Roman and later than the sack. The Dionysus by Aristeides is lost. |
| GR-R3 | The soldiers' equipment was made for Gallia and is provisional here. |
| GR-R4 | The killing and enslavement at Corinth are told in the text and not pictured. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
