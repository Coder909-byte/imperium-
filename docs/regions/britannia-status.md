# Britannia — The revolt of Boudica, AD 60–61

**2026-12-27: playable, with narration. The owner has not reviewed it yet.** On 2026-12-27 the owner told Claude to keep building without asking, and to check the work in the morning. That instruction covers the [proposed outline](britannia-boudica-proposal.md), the prose, the pictures below and the reuse of existing figures and sound. It is not acceptance of how the result looks or reads, and it is not a historical review.

## What is in place

| Area | State |
|---|---|
| Story | Six beats, 427–545 characters each, with linked sources and a "Reading the scene" note on every beat. |
| Scenery | Six different backdrops at 1600×686, marked as drafts so the "Artwork in progress" badge stays visible. |
| Figures | A new Boudica seen from behind, after Dio 62.2. The Gallia infantry walks in beats two, four, five and six. The Gallic figures appear in beats one, three and five. Townspeople drawn for the project appear in beats one, four and six. |
| Movement and things to do | 2026-12-27, not reviewed by the owner: moving pictures and figures, 12 points to look closer at, and an unscored question in beat four ([ADR 023](../adr/023-living-scenes.md)). |
| Sound | Italia's wind and the existing cloth cue, unchanged. Calculated background loops: river, night, fire, march. |
| Narration | Six recordings in the existing stock voice, 1,312,296 bytes. A speech recogniser heard the full text in every one. **Nobody has listened to them yet**, and names may be mispronounced. |
| Quiz | Five questions, 90 XP. See [Aegyptus](aegyptus-status.md) for the current campaign total. |
| Size | 0.75 MB of the 2.5 MiB limit, which leaves room for six recordings. |

## How the pictures were made

`scripts/prepare-britannia-art.py` builds them from three public-domain paintings that were already in the repository: Daubigny's *Landscape with a Distant Village* source, his 1864 river painting, and Cole's *Consummation*. Skies, fields, trees, water and the temple front are crops of those paintings. Houses, fences, fire, smoke, charred posts and the figure of Boudica are brush strokes drawn by the script. No image-generation model was used. The same script always gives the same picture.

```bash
<temporary-venv>/bin/python scripts/prepare-britannia-art.py <output-dir>
```

It needs `numpy` and `opencv-python-headless`, for preparation only. The WebP files are exported at quality 82 (84 for the figure). Each has a manifest row with its sources and hash.

## Known limits

| ID | Limit |
|---|---|
| BR-H1 | Year given as AD 60–61. Historians disagree, and the quiz does not test it. |
| BR-H2 | Tacitus was checked claim by claim against the Loeb page through a reading tool, not from a printed edition. Dio was checked for the passages used. A specialist modern account has not been consulted. |
| BR-H3 | "He has no son" is inferred from the will, which names only daughters. The beat says so in its notes. |
| BR-H4 | Casualty and army figures are always attributed, and the text says that historians doubt them. |
| BR-R1 | Roman equipment is about a century too early. British fighters are the Gallic figures, and their dress has not been checked for Britain. Both are stated in the scene notes. |
| BR-R2 | Cole's temple is an imagined classical building. The town, waterfront and farm are drawn, not surveyed. |
| BR-R3 | Beat two states that Boudica was flogged and her daughters raped, in two short sentences, and does not picture it. |

## Still to do

1. Someone to listen to the six recordings. If the prose changes, that beat must be recorded again. The voice model could not be downloaded from the build environment.
2. The owner's verdict on the story, pictures and quiz.
3. An outside history reader, shared with the other regions under [M11](../m11-launch-scope.md).
