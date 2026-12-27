# Dacia — Trajan and the last king of Dacia, AD 101–106

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 428–470 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | Decebalus and Trajan are not shown. The Gallia infantry walks in beats one, two, three, five and six. Townspeople drawn for the project appear in beats one, three, four and six. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat four ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: march, fire, night, river. |
| Narration | Six recordings in the existing stock voice, 1,214,880 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. |

## Sources

Cassius Dio 68.6–15 was read online through a reading tool. It survives only in later summaries. The gravestone of Tiberius Claudius Maximus was read in an encyclopaedia summary, not from the published inscription. No modern specialist account was consulted.

## How the pictures were made

`scripts/prepare-dacia-art.py` takes sky, meadow and road from Daubigny's landscape, already in the repository. Mountains, trees, buildings, the bridge and objects are brush strokes drawn by the script. No image-generation model was used. It needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-dacia-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| DA-H1 | Dio's text does not number the years. The story uses the usual modern dates for the two wars. |
| DA-H2 | The treasure story is doubted, and the beat says so. The quiz does not test it. |
| DA-H3 | Maximus's gravestone says he captured the king. Dio and Trajan's Column show the king killing himself. Both are stated. |
| DA-H4 | Every account used here is Roman. No Dacian account survives. |
| DA-R1 | The bridge's timber arches follow Trajan's Column in outline. The number and size of the spans are not to scale. |
| DA-R2 | The mountains, camp, hut and burning fort are imagined places. |
| DA-R3 | The soldiers' equipment was made for Gallia, about 150 years earlier. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
