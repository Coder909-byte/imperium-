# Imperium

An interactive historical atlas. Pick a province on a period map, pass through the clouds into an animated scene that tells you what happened there, then take a five-question quiz on it.

Rome comes first. The rendering engine takes content as arguments, so another civilisation needs writing and art rather than new code.

## What you can play

| Region | Episode | Contents |
|---|---|---|
| Gallia | The siege of Alesia, 52 BC | Six narrated, moving scenes to explore, and a quiz |
| Italia | The Rubicon crisis, January 49 BC | Six narrated, moving scenes to explore, and a quiz |
| Britannia | The revolt of Boudica, AD 60–61 | Six narrated, moving scenes to explore, and a quiz |
| Aegyptus | The last queen of Egypt, 30 BC | Six narrated, moving scenes to explore, and a quiz |
| Dacia | Trajan and the last king of Dacia, AD 101–106 | Six narrated, moving scenes to explore, and a quiz |
| Graecia | The fall of Corinth, 146 BC | Six narrated, moving scenes to explore, and a quiz |
| Hispania | The siege of Numantia, 134–133 BC | Six narrated, moving scenes to explore, and a quiz |
| Judaea | Masada, AD 73 or 74 | Six narrated, moving scenes to explore, and a quiz |
| Syria | Zenobia of Palmyra, AD 272 | Six narrated, moving scenes to explore, and a quiz |
| Africa | The trial of Apuleius for magic, c. AD 158 | Six narrated, moving scenes to explore, and a quiz |
| Asia | The riot of the silversmiths at Ephesus, mid-50s AD | Six narrated, moving scenes to explore, and a quiz |
| Germania | Varus and the three legions, AD 9 | Six narrated, moving scenes to explore, and a quiz |

The other 13 provinces are on the map and marked as coming soon. No account is needed for the atlas, the scenes or the quizzes. Signing in saves XP, rank, streak and history.

## Run it locally

You need Node.js 24 and a Postgres database.

```bash
npm ci
cp .env.example .env.local   # then fill in the values
npm run db:migrate           # create the tables
npm run db:seed-questions    # load the quiz questions
npm run dev                  # http://localhost:3000
```

The atlas and scenes work without a database. Quizzes, sign-in and profiles need one.

## Check it

```bash
npm run typecheck
npm run lint
npm run validate   # content, rigs, transcripts, licences and asset budgets
npm run test       # unit tests
npm run build
```

The browser tests in `e2e/` create accounts and quiz attempts, so they refuse to run against anything but a disposable local database. [Testing locally](docs/m9-testing.md) explains the setup.

## How it is organised

| Folder | Contents |
|---|---|
| `app/` | Next.js routes and API handlers |
| `engine/` | Atlas, scene player, cloud transition and audio. Never imports `content/` |
| `content/` | Regions, questions, borders and rigs as JSON, checked with Zod |
| `db/`, `lib/` | Database schema, migrations, sign-in and quiz grading |
| `tools/`, `scripts/` | Art pipeline, content checks and measurement scripts |
| `docs/` | [Product plan](docs/PRD.md), [current status](docs/project-status.md) and [decision records](docs/adr/README.md) |

## Sources and licences

Every art and audio file is listed in [`content/assets/manifest.json`](content/assets/manifest.json) with its source and licence or approval. Each scene cites its historical sources in the player.
