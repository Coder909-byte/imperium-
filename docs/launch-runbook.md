# Launch runbook

The steps to put Imperium online, in order. Steps marked **owner** need an account, a payment decision or a judgement that nobody else can make. Nothing here has been run against a live environment yet.

## 1. Choose the pieces (owner)

- **Hosting.** The PRD proposes Vercel. Its free plan is for non-commercial use, so it stops being an option on the day the site charges money. Any host that runs Node.js 24 also works with `npm run build` and `npm run start`.
- **Database.** Any Postgres. The PRD proposes Neon's free tier.
- **Domain.** The app needs one fixed origin. Sign-in, quizzes, share cards and the sitemap all use it.
- **Google sign-in.** An OAuth client from Google Cloud Console, with `https://<your-domain>/api/auth/callback/google` as an authorised redirect. The consent screen can point at `/privacy`.

## 2. Set the variables

Set every name in [`.env.example`](../.env.example) on the host. `BETTER_AUTH_URL` must be the exact public origin, with `https://` and no trailing path. Use a new `BETTER_AUTH_SECRET`; do not reuse the local one. The share-card and sitemap addresses are fixed at build time, so set the variables before building and rebuild after changing the domain.

## 3. Prepare the database

Look before writing. If this database has been used before, back it up and check which migrations it already has (`select * from drizzle.__drizzle_migrations`). Then, with `DATABASE_URL` pointing at it:

```bash
npm run db:migrate          # 0000 to 0003; adds tables, removes nothing
npm run db:seed-questions   # sixty questions; safe to repeat
```

Migration 0002 changes the quiz tables from an early version. On an empty database that does not matter. On one with old quiz rows, read the file first.

## 4. Deploy and check

Deploy `main` once its checks are green, then go through this list on the live address.

| Check | Expect |
|---|---|
| `/`, `/atlas`, `/scene/gallia`, `/scene/italia`, `/scene/britannia`, `/scene/aegyptus`, `/scene/dacia`, `/scene/graecia`, `/scene/hispania`, `/scene/judaea`, `/scene/syria`, `/scene/africa_prov`, `/scene/asia`, `/scene/germania` | Load over HTTPS, with sound after the first click |
| `/scene/gallia/text` | Full story with JavaScript turned off |
| `/quiz/gallia` signed out, then sign up by email | Score appears, then its XP on `/profile` |
| Google sign-in | Returns to the site signed in |
| `/dev/scene-lab`, `/dev/shell`, `/dev/narration` | 404 |
| `/robots.txt`, `/sitemap.xml` | Your domain, not `localhost` |
| A scene link pasted into a chat app | Lettered card with the story's title |
| `npm run usage -- 1` | Your own visit is counted |

To see an error report arrive, block image requests in the browser's developer tools and reload a scene. The page should say the artwork could not load, and `npm run usage` should list one `scene_artwork` problem.

## 5. Check real devices (owner)

Automated tests ran in desktop Chrome only. Play one story and one quiz, start to finish, on an Android phone and on an iPhone in Safari. Watch for stuttering, sound that does not start or does not stop when you leave, and text cut off at the edges.

## If something goes wrong

Redeploy the previous version. Migrations 0000 to 0003 only add what the new version needs, so the database can stay as it is. Usage counting fails silently by design: if the report is empty, check that migration 0003 was applied.
