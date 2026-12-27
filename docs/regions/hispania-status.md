# Hispania — The siege of Numantia, 136–133 BC

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 430–457 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | The Gallia infantry walks in beats one, two, three and six. The Gallic figures appear in beat one. Townspeople drawn for the project appear in beats one, five and six. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 13 points to look closer at, and an unscored question in beat three ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: march, fire, river, night. |
| Narration | Six recordings in the existing stock voice, 1,180,272 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. |

## Sources

Appian, *Wars in Spain* 83 and 85–98, was read online through a reading tool. No other ancient account and no modern specialist account was consulted.

## How the pictures were made

`scripts/prepare-hispania-art.py` takes sky and ground from Daubigny's landscape, already in the repository. The town, siege works, river barrier, bridge and objects are brush strokes drawn by the script. No image-generation model was used. It needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-hispania-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| HI-H1 | Everything rests on Appian, who wrote nearly 300 years later and admired Scipio. |
| HI-H2 | Appian gives no dates in these chapters. The story uses the usual modern years. |
| HI-H3 | The army sizes are Appian's claims, and the beat says so. |
| HI-R1 | The town, wall and river are drawn from the text. The archaeology of the site was not used. |
| HI-R2 | The soldiers' equipment was made for Gallia, about 80 years later. |
| HI-R3 | The mutilation at Lutia, the suicides and the hunger are told briefly and not pictured. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
