# Judaea — Masada, AD 73 or 74

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 410–482 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | The Gallia infantry walks in beats two, three, four and six. Townspeople drawn for the project appear in beats one and two. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat four ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: sea, march, fire, night. |
| Narration | Six recordings in the existing stock voice, 1,158,888 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. |

## Sources

Josephus, *Jewish War* 7, from the description of the rock to the end of the siege, was read online through a reading tool. Modern doubts were read in an encyclopaedia summary, not in the scholars' own work.

## How the pictures were made

`scripts/prepare-judaea-art.py` takes skies from Cole's *Consummation* and Daubigny's landscape, and ground tones from Daubigny and the museum photograph of a Roman bedroom. The rock, palace, camps, ramp, walls and objects are brush strokes drawn by the script. No image-generation model was used. It needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-judaea-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| JU-H1 | Josephus is the only ancient account of the siege. He was not there, and he wrote for Roman emperors. |
| JU-H2 | Several scholars doubt the killings happened as he says. The last beat states this, and the quiz does not test them. |
| JU-H3 | The year is given as AD 73 or 74. |
| JU-H4 | Masada matters to many people today. A reader who knows the subject well should check the wording before release. |
| JU-R1 | The rock and palace are drawn from the text and are not to scale. |
| JU-R2 | Potsherds stand for the lots. Josephus does not say what the lots were. |
| JU-R3 | The soldiers' equipment was made for Gallia and is provisional here. |
| JU-R4 | The deaths are told in plain words and not pictured. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
