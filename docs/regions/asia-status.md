# Asia — The riot of the silversmiths, mid-50s AD

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** The owner told Claude to keep building and merging without asking, and to check the work in the morning. Nothing here is accepted for looks, prose or history.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 460–496 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts. |
| Figures | The clerk and the crowds are painted, and now move. Townspeople drawn for the project appear in beats one, two, three, four and six. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat five ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: crowd, fire, night. |
| Narration | Six recordings in the existing stock voice, 1,220,592 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. |

## Sources

Acts of the Apostles 19:23–41 and 20:1 were read online through a reading tool. Modern views, the size of the theatre and the inscription were read in an encyclopaedia summary, not in the scholars' own work.

## How the pictures were made

`scripts/prepare-asia-art.py` takes skies from Cole's *Consummation* and Daubigny's landscape, ground tones from Daubigny, and surface wear from the museum photograph of a Roman bedroom. The temple, workshop, theatre and people are brush strokes drawn by the script. No image-generation model was used. It needs `numpy` and `opencv-python-headless`.

```bash
<temporary-venv>/bin/python scripts/prepare-asia-art.py <output-dir>
```

The WebP files are exported at quality 80. Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| AS-H1 | Acts is the only account of the riot and is written from Paul's side. The last beat says so. |
| AS-H2 | The date is a modern estimate, usually about AD 54–57. |
| AS-H3 | The story includes a crowd shouting down a man because he is Jewish. It is told plainly. A careful reader should check the wording before release. |
| AS-H4 | The opening lines on the fame of the temple are general knowledge. The scene's sources cover the title, the stone and the shrines. |
| AS-R1 | The temple, street and theatre are simplified and not drawn from plans. |
| AS-R2 | No silver shrine has been found. Their shape is a guess from the word. |
| AS-R3 | The painted crowd does not move, so these scenes rely on camera motion. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
