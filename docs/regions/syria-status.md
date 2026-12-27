# Syria — Zenobia of Palmyra, AD 272

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 457–528 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | The Gallia infantry walks in beats three, four, five and six. Townspeople drawn for the project appear in beats one, two, four and six. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat two ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: crowd, march, river, night. |
| Narration | Six recordings in the existing stock voice, 1,243,608 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. |

## Sources

Zosimus, *New History* 1.50, 1.51, 1.53–1.56, 1.59 and 1.61, was read online through a reading tool. Chapter 1.60, on the second revolt, could not be opened. The *Historia Augusta* was used only for the rival ending.

## How the pictures were made

`scripts/prepare-syria-art.py` takes skies from Cole's *Consummation* and Daubigny's landscape, and ground tones from Daubigny and the museum photograph of a Roman bedroom. The columns, walls, armour, camel, river and ruins are brush strokes drawn by the script. No image-generation model was used. It needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-syria-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| SY-H1 | Zosimus wrote more than two centuries after the events. The lookalike at Antioch and the archer at the wall rest on him alone. |
| SY-H2 | The two endings contradict each other. The story gives both and says the *Historia Augusta* is unreliable. |
| SY-H3 | The opening lines on Rome's troubles are a general summary without their own source. |
| SY-R1 | The columns are generic. This is not a reconstruction of Palmyra. |
| SY-R2 | Night at the river was chosen for the scene. Zosimus gives no time of day. |
| SY-R3 | The soldiers' equipment was made for Gallia, three centuries earlier. |
| SY-R4 | The arrow at the wall is far larger than life. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
