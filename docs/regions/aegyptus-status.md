# Aegyptus — The last queen of Egypt, 30 BC

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 443–517 characters each, with linked sources. Every beat has a "Reading the scene" note. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | The unnamed civic pair made for Italia, in beat five. The Gallia infantry walks in beat five. Townspeople drawn for the project appear in beats four and five. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat five ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: sea, night, crowd. |
| Narration | Six recordings in the existing stock voice, 1,263,936 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. |
| Size | 0.60 MB of the 2.5 MiB limit. |

## Sources

Plutarch, *Life of Antony* 74–77, 80–81 and 85–86, and Cassius Dio 51.5–17, were read online through a reading tool. No printed edition or modern specialist account was consulted. Where the two disagree, the story says so: whether Cleopatra arranged the fleet's desertion, and how she died.

## How the pictures were made

`scripts/prepare-aegyptus-art.py` builds them from three public-domain images already in the repository: Cole's *Consummation*, Daubigny's landscape and the museum photograph of a painted Roman bedroom. The ships, tomb, couch and figs are brush strokes drawn by the script. No image-generation model was used. It shares its brushes with the Britannia script through `scripts/scene_paint.py`, and needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-aegyptus-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| AE-H1 | Both main sources were written long after the events, and both favour the winner's version. |
| AE-H2 | Octavian's words and Areius's remark are Plutarch's. Neither is a transcript. |
| AE-R1 | Alexandria is Cole's imagined city. No reliable picture of the royal harbour survives. |
| AE-R2 | The tomb is drawn from the story. Its site and appearance are unknown. |
| AE-R3 | The bedroom is Roman, from near Pompeii, not Egyptian. |
| AE-R4 | The soldiers' equipment was made for Gallia and is provisional here. |
| AE-R5 | Several people kill themselves or are killed. The text says so briefly, and no scene pictures a death or a body. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
