# Germania — Varus and the three legions, AD 9

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 469–535 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | The Gallia infantry walks in beats one, two, three and four. The Gallic figures appear in beats one and three. Townspeople drawn for the project appear in beats two and five. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat one ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: fire, march, rain, night. |
| Narration | Six recordings in the existing stock voice, 1,267,800 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. |

## Sources

Cassius Dio, *Roman History* 56.19–22, Suetonius, *Augustus* 23, and Tacitus, *Annals* 1.61–62, were read online through a reading tool. The finds at Kalkriese were read in a summary on Livius.org.

## How the pictures were made

`scripts/prepare-germania-art.py` takes sky and meadow from Daubigny's landscape and surface wear from the museum photograph of a Roman bedroom. The trees, wagons, tent, fort, mask and coins are brush strokes drawn by the script. No image-generation model was used. It needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-germania-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| GE-H1 | Dio wrote about two hundred years later. Other ancient accounts differ on the course of the battle and are not used. |
| GE-H2 | The atlas shows the two Rhine provinces of about AD 85. The story happens in AD 9, east of that border, in land Rome then gave up. |
| GE-H3 | Kalkriese is widely accepted as part of the battlefield, but not by everyone. The scene reports the finds and does not claim proof. |
| GE-H4 | The deaths of Varus and his officers by their own hands are stated in one line. They are not pictured and the quiz does not ask about them. |
| GE-R1 | The province outline is simplified by hand, like the others on the map. |
| GE-R2 | The fort is generic, and the horn and mask are drawn larger than life. |
| GE-R3 | The soldiers' equipment was made for Gallia, sixty years earlier. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
