import { expect, test } from "@playwright/test";
import { loadRegionContent } from "../app/scene/[regionId]/loadContent";
import { readQuestionBank } from "../lib/quiz/bank";

const stories = [
  { id: "britannia", entry: "Britannia AD 60–61 · 6 beats · Preview artwork" },
  { id: "aegyptus", entry: "Aegyptus 30 BC · 6 beats · Preview artwork" },
  { id: "dacia", entry: "Dacia AD 101 · 6 beats · Preview artwork" },
  { id: "graecia", entry: "Achaea 147 BC · 6 beats · Preview artwork" },
  { id: "hispania", entry: "Hispania 136 BC · 6 beats · Preview artwork" },
  { id: "judaea", entry: "Judaea AD 73 or 74 · 6 beats · Preview artwork" },
  { id: "syria", entry: "Syria AD 272 · 6 beats · Preview artwork" },
  { id: "africa_prov", entry: "Africa c. AD 158 · 6 beats · Preview artwork" },
  { id: "asia", entry: "Asia Mid-50s AD · 6 beats · Preview artwork" },
  { id: "germania", entry: "Germania AD 9 · 6 beats · Preview artwork" },
];

for (const story of stories) {
  const region = loadRegionContent(story.id);
  if (!region) throw new Error(`${story.id} missing`);
  const bank = readQuestionBank(story.id);

  test(`the atlas opens ${region.name} with its own date`, async ({ page }) => {
    await page.goto("/atlas");
    const entry = page.getByRole("button", { name: story.entry, exact: true });
    await entry.focus();
    await entry.press("Enter");
    await expect(page).toHaveURL(new RegExp(`/scene/${story.id}$`));
    await expect(page.getByRole("heading", { name: region.beats[0].headline, exact: true })).toBeVisible();
  });

  for (const width of [1440, 390]) {
    test(`all six ${region.name} beats show their backdrop, prose and sources at ${width}px`, async ({ page }) => {
      test.setTimeout(90_000);
      const problems: string[] = [];
      page.on("pageerror", error => problems.push(error.message));
      page.on("response", response => { if (response.status() >= 400) problems.push(`${response.status()} ${response.url()}`); });
      await page.setViewportSize({ width, height: 1000 });
      if (width === 390) await page.emulateMedia({ reducedMotion: "reduce" });
      await page.goto(`/scene/${story.id}`);
      const player = page.getByTestId("scene-player");
      await expect(player).toHaveAttribute("data-engine-ready", "true", { timeout: 30_000 });
      for (const [index, beat] of region.beats.entries()) {
        await page.getByRole("tab", { name: `Go to beat ${index + 1}: ${beat.headline}`, exact: true }).click();
        await expect(player).toHaveAttribute("data-visible-planes", new RegExp(beat.visibleLayers[0]));
        await expect(page.getByText(beat.body, { exact: true })).toBeVisible();
        await page.locator("details > summary").click();
        for (const source of beat.sources) await expect(page.getByText(source.label, { exact: true })).toBeVisible();
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      }
      expect(problems).toEqual([]);
    });
  }

  test(`${region.name} serves one recording per beat at its stated length`, async ({ page }) => {
    await page.goto(`/scene/${story.id}`);
    await expect(page.getByTestId("scene-player")).toHaveAttribute("data-engine-ready", "true", { timeout: 30_000 });
    await expect(page.getByText("Narration pending", { exact: true })).toHaveCount(0);
    for (const beat of region.beats) {
      const narration = beat.audio.narration;
      if (!narration) throw new Error(`${beat.id} has no recording`);
      const seconds = await page.evaluate(async url => {
        const decoder = new OfflineAudioContext(1, 1, 24_000);
        return (await decoder.decodeAudioData(await (await fetch(url)).arrayBuffer())).duration;
      }, `/assets/${region.scene.audioAssets[narration.asset]}`);
      expect(seconds, beat.id).toBeCloseTo(narration.durationMs / 1000, 1);
    }
  });

  test(`the ${region.name} quiz hides its answers and teaches after each one`, async ({ page }) => {
    test.setTimeout(60_000);
    const early: string[] = [];
    page.on("response", async response => {
      if (response.url().includes("/api/quiz/session")) early.push(await response.text());
    });
    await page.goto(`/quiz/${story.id}`);
    await page.getByRole("button", { name: "Start quiz", exact: true }).click();
    for (const [index, question] of bank.entries()) {
      const option = question.options.find(item => item.id === question.correctOptionId)!;
      await page.getByRole("radio", { name: option.text, exact: true }).check();
      await page.getByRole("button", { name: "Submit answer", exact: true }).click();
      await expect(page.getByRole("region", { name: "Answer feedback" })).toContainText(question.feedbackByOptionId[option.id]);
      await page.getByRole("button", { name: index === 4 ? "View results" : "Next question", exact: true }).click();
    }
    await expect(page.getByText(`${region.latinName} · The record`)).toBeVisible();
    expect(early.length).toBeGreaterThan(0);
    for (const body of early) expect(body).not.toMatch(/correctOptionId|feedbackByOptionId|explanation/);
  });
}
