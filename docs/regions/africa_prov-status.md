# Africa — The trial of Apuleius, c. AD 158

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 472–537 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | Townspeople drawn for the project appear in beats one, two and four. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat three ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: sea, crowd, night. |
| Narration | Six recordings in the existing stock voice, 1,312,992 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. |

## Sources

Apuleius, *Apologia*, was read online in parts through a reading tool, in the translation by H. E. Butler and in a university translation for the later sections.

## How the pictures were made

`scripts/prepare-africa_prov-art.py` takes a sky from Cole's *Consummation*, ground from Daubigny's landscape, and a floor and surface wear from the museum photograph of a Roman bedroom. The house, hall, fish, statuette, letter and will are brush strokes drawn by the script. No image-generation model was used. It needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-africa_prov-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| AF-H1 | The speech is by the accused man. The other side's case is known only from him, and he is mocking it. |
| AF-H2 | The date is approximate. Around AD 158 or 159 is usual. |
| AF-H3 | No verdict survives. The last beat says that he is usually thought to have won. |
| AF-H4 | The statement that magic could mean death is general knowledge about Roman law and has no source of its own in the scene. |
| AF-R1 | The house, hall, letter and will are generic. None is copied from a surviving object. |
| AF-R2 | The statuette follows the usual look of Mercury and not a description in the speech. |
| AF-R3 | The marks on the letter and will are not real writing. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
