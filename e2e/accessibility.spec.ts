import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

// Automated rules catch roughly the mechanical half of WCAG. They do not
// replace a screen-reader pass; docs/m11-launch-scope.md tracks that.
async function violations(page: Page) {
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"]).analyze();
  return result.violations.map(({ id, nodes }) => ({ id, targets: nodes.map(node => node.target.join(" ")).slice(0, 5) }));
}

const PAGES = [
  { path: "/", ready: "h1" },
  { path: "/atlas", ready: "h1" },
  { path: "/login", ready: "form" },
  { path: "/signup", ready: "form" },
  { path: "/scene/gallia/text", ready: "h1" },
  { path: "/scene/italia/text", ready: "h1" },
  { path: "/scene/latium", ready: "h1" },
  { path: "/scene/gallia", ready: '[data-engine-ready="true"]' },
  { path: "/scene/britannia", ready: '[data-engine-ready="true"]' },
  { path: "/scene/aegyptus", ready: '[data-engine-ready="true"]' },
  { path: "/scene/dacia", ready: '[data-engine-ready="true"]' },
  { path: "/scene/italia", ready: '[data-engine-ready="true"]' },
  { path: "/scene/graecia", ready: '[data-engine-ready="true"]' },
  { path: "/scene/hispania", ready: '[data-engine-ready="true"]' },
  { path: "/scene/judaea", ready: '[data-engine-ready="true"]' },
  { path: "/scene/syria", ready: '[data-engine-ready="true"]' },
  { path: "/scene/africa_prov", ready: '[data-engine-ready="true"]' },
  { path: "/scene/asia", ready: '[data-engine-ready="true"]' },
  { path: "/scene/germania", ready: '[data-engine-ready="true"]' },
  { path: "/quiz/gallia", ready: "h1" },
];

for (const width of [1280, 390]) for (const { path, ready } of PAGES) {
  test(`${path} at ${width}px has no automated accessibility violations`, async ({ page }) => {
    await page.setViewportSize({ width, height: 844 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto(path);
    await expect(page.locator(ready).first()).toBeVisible({ timeout: 20_000 });
    expect(await violations(page)).toEqual([]);
  });
}
