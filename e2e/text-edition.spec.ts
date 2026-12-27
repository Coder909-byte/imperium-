import { expect, test } from "./direct-visit";
import { loadRegionContent } from "../app/scene/[regionId]/loadContent";

for (const id of ["gallia", "italia", "britannia", "aegyptus", "dacia", "graecia", "hispania", "judaea", "syria", "africa_prov", "asia", "germania"]) {
  const region = loadRegionContent(id);
  if (!region) throw new Error(`${id} missing`);

  test(`${id}'s text edition carries every beat and source without JavaScript`, async ({ browser, baseURL }) => {
    const context = await browser.newContext({ javaScriptEnabled: false, baseURL });
    const page = await context.newPage();
    await page.goto(`/scene/${id}`);
    await page.getByRole("link", { name: "Read the story as text" }).click();
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(region.episode ?? "");
    for (const beat of region.beats) {
      const part = page.getByRole("region", { name: beat.headline, exact: true });
      await expect(part.getByText(beat.body, { exact: true })).toBeVisible();
      await expect(part.getByRole("list").last().getByRole("listitem")).toHaveText(beat.sources.map(source => source.label));
    }
    await context.close();
  });
}

test("the player links to the text edition, which can mark the story finished", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/scene/gallia");
  await page.getByRole("link", { name: "Read as text" }).click();
  await expect(page).toHaveURL(/\/scene\/gallia\/text$/);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.getByRole("button", { name: "Mark this story as read" }).click();
  await expect(page.getByText("This story now has a wreath on the atlas.")).toBeVisible();
  await page.getByRole("link", { name: "Return to the atlas" }).click();
  await expect(page.getByRole("button", { name: /^Gallia 52 BC.*Story completed/ })).toBeVisible();
});

test("unwritten provinces and fixtures have no text edition", async ({ request }) => {
  for (const id of ["latium", "placeholder", "nowhere"]) expect((await request.get(`/scene/${id}/text`)).status()).toBe(404);
});
