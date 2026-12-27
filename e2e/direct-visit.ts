import { test as base } from "@playwright/test";

export * from "@playwright/test";

/** A visitor who opened the link directly and has pressed nothing yet. Playwright's
 * own evaluations count as a gesture, which would start the story by itself. */
export const test = base.extend({
  page: async ({ page }, provide) => {
    await page.addInitScript(() => Object.defineProperty(navigator, "userActivation", { value: { hasBeenActive: false, isActive: false } }));
    await provide(page);
  },
});
