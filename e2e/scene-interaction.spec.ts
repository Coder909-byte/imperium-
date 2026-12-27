import { expect, test, type Page } from "@playwright/test";
import { loadRegionContent } from "../app/scene/[regionId]/loadContent";

const gallia = loadRegionContent("gallia");
if (!gallia) throw new Error("Gallia missing");
const first = gallia.beats[0].hotspots[0];
const total = gallia.beats.flatMap(beat => beat.hotspots).length;
const choiceIndex = gallia.beats.findIndex(beat => beat.choice);
const choice = gallia.beats[choiceIndex].choice!;

async function open(page: Page, path = "/scene/gallia") {
  await page.goto(path);
  await expect(page.getByTestId("scene-player")).toHaveAttribute("data-engine-ready", "true", { timeout: 30_000 });
}

test("the large play button starts the voice, and pausing keeps the reader's place", async ({ page }) => {
  // Playwright's own evaluations count as a gesture. This is a visitor who opened the link directly.
  await page.addInitScript(() => Object.defineProperty(navigator, "userActivation", { value: { hasBeenActive: false, isActive: false } }));
  await open(page);
  const player = page.getByTestId("scene-player");
  await page.getByRole("button", { name: /^Play the story/ }).click();
  await expect(player).toHaveAttribute("data-narration-state", "playing", { timeout: 20_000 });
  await expect(page.getByRole("button", { name: /^Play the story/ })).toHaveCount(0);
  await page.getByRole("button", { name: /Pause/ }).click();
  await expect(player).toHaveAttribute("data-narration-state", "paused");
  await page.getByRole("button", { name: /Play$/ }).click();
  await expect(player).toHaveAttribute("data-narration-state", "playing");
  await expect(page.getByRole("heading", { name: gallia.beats[0].headline, exact: true })).toBeVisible();
});

test("a point in the picture opens a note, Escape closes only the note, and the count is remembered", async ({ page }) => {
  await open(page);
  await expect(page.getByTestId("discoveries")).toHaveText(`Found 0 of ${total}`);
  const point = page.getByRole("button", { name: `Look closer: ${first.title}`, exact: true });
  // The camera never stands still, so the point never counts as stable.
  await point.click({ force: true });
  await expect(page.getByTestId("hotspot-note")).toContainText(first.text);
  await expect(page.getByTestId("discoveries")).toHaveText(`Found 1 of ${total}`);
  await page.keyboard.press("Escape");
  await expect(page.getByTestId("hotspot-note")).toHaveCount(0);
  await expect(point).toBeFocused();
  await expect(page).toHaveURL(/\/scene\/gallia$/);
  await page.reload();
  await expect(page.getByTestId("discoveries")).toHaveText(`Found 1 of ${total}`, { timeout: 30_000 });
});

test("the question in the story answers back without scoring anyone", async ({ page }) => {
  await open(page);
  await page.getByRole("tab", { name: new RegExp(`^Go to beat ${choiceIndex + 1}:`) }).click();
  const panel = page.getByRole("region", { name: "What would you do?" });
  await expect(panel).toContainText(choice.prompt);
  for (const option of choice.options) {
    await panel.getByRole("button", { name: option.label, exact: true }).click();
    await expect(panel.getByRole("status")).toHaveText(option.reply);
  }
});

test("a click on the map starts the voice without another press", async ({ page }) => {
  await page.goto("/atlas");
  await page.getByRole("button", { name: /^Gallia 52 BC/ }).click();
  const player = page.getByTestId("scene-player");
  await expect(player).toHaveAttribute("data-narration-state", "playing", { timeout: 40_000 });
  await expect(page.getByRole("button", { name: /^Play the story/ })).toHaveCount(0);
});

test("with reduced motion on a phone the notes and the question all work and nothing spills sideways", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await open(page);
  for (const [index, beat] of gallia.beats.entries()) {
    await page.getByRole("tab", { name: new RegExp(`^Go to beat ${index + 1}:`) }).click();
    for (const hotspot of beat.hotspots) {
      await page.getByRole("button", { name: `Look closer: ${hotspot.title}`, exact: true }).click();
      await expect(page.getByTestId("hotspot-note")).toContainText(hotspot.text);
      const box = await page.getByTestId("hotspot-note").boundingBox();
      expect(box!.x).toBeGreaterThanOrEqual(0);
      expect(box!.x + box!.width).toBeLessThanOrEqual(390);
      await page.getByTestId("hotspot-note").getByRole("button", { name: "Close" }).click();
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  }
  await expect(page.getByTestId("discoveries")).toHaveText(`Found ${total} of ${total}`);
});

test("the text edition carries every note and the question", async ({ page }) => {
  await page.goto("/scene/gallia/text");
  for (const hotspot of gallia.beats.flatMap(beat => beat.hotspots)) await expect(page.getByText(hotspot.text, { exact: true })).toBeVisible();
  await expect(page.getByText(choice.prompt, { exact: true })).toBeVisible();
});
