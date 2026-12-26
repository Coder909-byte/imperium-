# M11 item-by-item audit — 2026-10-23, updated 2026-12-27

> **2026-12-27:** the owner asked for the remaining work to be carried out. L1, L2, L3, L5 and L6 are delivered and locally verified. L4 and L7 are partly delivered. L8, L9 and L10 need the owner. The paragraphs below keep the 2026-10-23 audit as written; the checklist is current.

**Status: partially delivered; remaining launch work deferred.** The owner accepts the redesigned landing/auth/profile shell and realistic relief atlas UI. Those were delivered through M1.5, the atlas continuation and M9; calling all of M11 “not started” is inaccurate. It is equally inaccurate to call sharing, monitoring or launch-wide verification complete. The next priority is a second playable region, not implementing this remainder. [Project status](project-status.md) and [ADR 019](adr/019-milestone-acceptance-and-region-workstreams.md) govern current sequencing.

## Delivered items — complete for their recorded scope

| M11 item or launch foundation | Status / repository evidence | Limit retained |
|---|---|---|
| Landing composition | **Complete; owner-accepted.** Full-width Cole painting, responsive crop, inscription-style Cinzel, public entry and honest availability. `app/(marketing)/`; [shell review](m1-5-shell-review.md). | No further cosmetic pass is scheduled. |
| Login/signup shell | **Complete; owner-accepted.** Royer account art, shared navigation, labels/native validation, loading/error/retry and submission locking. `AuthForm.tsx`, `AuthPage.tsx`. | Live Google-provider acceptance is separate. |
| Profile | **Complete; owner-accepted.** Actual XP/rank/UTC streak/history, viewed scenes, verified guest import and logout. `ProfileView.tsx`, `/profile`, M9. | No claim of achievements not implemented; dev-only sample empty state is not the live profile. |
| Relief atlas/viewport/navigation | **Complete; owner-accepted.** Four eras, approved modern relief, zoom/reset, bounded scroll, keyboard panning, availability catalog and named Coming soon routes. [Atlas review](atlas-ui-review.md), ADRs 010/017. | Accepted UI does not certify ancient topography/holding dates or hardware performance. |
| Licensed shell assets/fonts/credits | **Complete for existing assets.** Manifest, exact reproduction evidence, scoped approvals, local Cinzel/OFL and readable Georgia. | New region/OG use still needs suitable rights/scope. |
| Scoped responsive accessibility | **Implemented and locally verified.** Skip links, native form/quiz controls, focus/error announcements, DOM captions/sources, keyboard navigation and reduced-motion paths. Shell/atlas/M9/M10 captures and browser records exist. | Full cross-route accessibility and actual-device acceptance remain below; axe has recorded texture/SVG limitations. |
| Email auth/profile guards | **Implemented; isolated local integration passed.** M9's real email signup/login/logout/refresh and import checks. | No remote-provider/shared-target pass is inferred. |
| Basic metadata | **Complete only at the basic level.** Root title/description, landing/atlas/auth/quiz route titles and quiz noindex exist. | Canonicals, authored scene sharing, OG, sitemap and robots policy are not delivered. Quiz metadata also has a demonstrated Gallia-only title to correct for region two. |
| Production dev/sample guards | **Implemented and locally verified.** M8/shell production records show dev/sample routes returning 404. | Recheck in the eventual release environment; existing local evidence is retained rather than called absent. |
| CI and static content gates | **Complete for current checks.** `.github/workflows/ci.yml`: typecheck, lint, content/rig/transcript validation, unit tests and build. | Runtime mobile/Lighthouse/browser-budget certification is not currently enforced by CI. |
| Asset/route-size checks | **Locally verified.** Gallia 2,124,928 referenced bytes / 31 files; atlas 144,590 actual gzip script bytes. Existing measurement scripts remain. | These numbers are not TTI, GPU, full accessibility or Lighthouse scores. |

## Launch checklist

Each item needs its own recorded result or explicit owner deferral; the accepted shell is not a substitute. IDs below are checklist references, not new milestone numbers.

- [x] **M11-L1 — Sharing/indexing.** Canonical addresses, share metadata, lettered share cards, sitemap, robots rules and noindex on account, quiz, fixture and coming-soon pages. Cards use lettering only, because no painting is approved for that use. `lib/site.ts`, `app/sitemap.ts`, `app/robots.ts`, `app/sharing.test.ts`.
- [x] **M11-L2 — Analytics.** Anonymous first-party counts instead of PostHog, with `npm run usage` for the PRD §14 measures except seven-day return ([ADR 022](adr/022-first-party-usage-and-faults.md)). Records nothing on a database without migration 0003.
- [x] **M11-L3 — Error monitoring.** Artwork, narration, ambience and page faults are recorded in the same table instead of Sentry. The local smoke event passes in `e2e/usage.spec.ts`; repeating it on the live site is a [runbook](launch-runbook.md) step.
- [ ] **M11-L4 — Full accessibility.** Delivered: automated WCAG 2.1 A/AA and best-practice scan with no violations on ten pages at 1280px and 390px (`e2e/accessibility.spec.ts`), scene landmark and heading, and control names that match their visible labels. **Remaining:** a pass by a person with a screen reader, and contrast of text over paintings, which the scan cannot judge.
- [x] **M11-L5 — Read as text.** `/scene/<id>/text` is a server-rendered article with every beat and source. It works without JavaScript and is linked from the player.
- [x] **M11-L6 — Completion/resume.** Laurel wreaths for finished stories and reopening at the last beat, with their meaning settled in [ADR 021](adr/021-story-completion-and-resume.md).
- [ ] **M11-L7 — Performance.** Lighthouse mobile profile on a local production build, 2026-12-27: landing 98, atlas 91 (86 to 87 before this work), login 98, text edition 92, quiz 99; accessibility 100 on all five. Simulated atlas time to interactive is 3.8s, above the 2.0s target. With all twelve stories the atlas scores 90 and 4.2s. **Remaining:** that gap, a real 4G measurement, and scene first interaction and frame time on a Pixel 6a class phone.
- [ ] **M11-L8 — Actual devices/browsers/networks:** Android/Pixel-class Chrome and Safari/iOS full flow, WebGL/resource lifecycle, trusted audio unlock, persisted independent switches, navigation/back/re-entry, foreground/background playback and slow/failed mobile networking. Check speaker/headphone behavior on the actual devices. Desktop 390px captures and synthetic failure tests already pass, but do not close this item.
- [ ] **M11-L9 — Approved target/release.** The steps are written in [the launch runbook](launch-runbook.md). The build includes every content file its server routes read. **Remaining, owner:** hosting, database, domain and Google client, then running the runbook. No shared database or live site has been touched.
- [ ] **M11-L10 — Release content review/decisions:** arrange the cross-region historical/asset audit and corrections process, referencing actual region issue registers such as [Gallia](regions/gallia-status.md). Decide release catalog/claims against the PRD's original twelve-region target. This is a launch decision, not a blocker on the owner's chosen next step of building region two. No need to reopen accepted Gallia for aesthetic refinement.

## Evidence allocation

Owner acceptance of the current narration/visual experience is **recorded as done**, not left as another pending taste approval. Local playback tests do not independently certify every spoken word or historical pronunciation; that limit remains explicit. Any demonstrated factual defect is tracked with the affected region, rather than calling the whole accepted region unfinished.

The original PRD targets and dated M8 device/history caveats are preserved in [the historical plan](history/2026-10-23-build-plan.md), [state log](history/2026-10-23-milestone-record.md) and unchanged ADRs/review records. Generic phone/Safari/network/GPU, launch-wide accessibility/Lighthouse, hosted-service, provider and deployment checks now have a single current home: this checklist.

Current evidence: [shell](m1-5-shell-review.md), [atlas](atlas-ui-review.md), [M9](m9-quiz-review.md), [M10](m10-audio-review.md) and their `docs/reviews/` JSON records. No M11 remainder was implemented in the 2026-10-23 reconciliation. See [region-completion checklist](region-completion-checklist.md) for the independent content-production workstream.
