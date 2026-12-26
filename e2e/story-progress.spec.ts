import { expect, test, type Page } from "@playwright/test";

const player = (page: Page) => page.getByTestId("scene-player");
const next = (page: Page) => page.getByRole("button", { name: "Next beat" });

async function openScene(page: Page, id: string) {
  await page.goto(`/scene/${id}`);
  await expect(player(page)).toBeVisible();
}

test("a part-read story reopens at the last beat and can start over", async ({ page }) => {
  await openScene(page, "gallia");
  await expect(page.getByTestId("scene-resume")).toHaveCount(0);
  await next(page).click();
  await next(page).click();
  await expect(player(page).getByRole("heading", { level: 2 })).toHaveText("Then a second wall, facing outward");

  await openScene(page, "italia");
  await expect(page.getByTestId("scene-resume")).toHaveCount(0);

  await openScene(page, "gallia");
  await expect(page.getByTestId("scene-resume")).toContainText("Resumed at 3 of 6.");
  await page.getByRole("button", { name: "Start from the beginning" }).click();
  await expect(player(page).getByRole("heading", { level: 2 })).toHaveText("The hill");
  await expect(page.getByTestId("scene-resume")).toHaveCount(0);
});

test("finishing a story marks it on the atlas in the eras that hold it", async ({ page }) => {
  await page.goto("/atlas");
  await expect(page.getByRole("button", { name: "Open Gallia scene preview — 52 BC", exact: true })).toBeVisible();
  await expect(page.locator("[data-completed-wreath]")).toHaveCount(0);

  await openScene(page, "gallia");
  for (let step = 0; step < 5; step++) await next(page).click();
  await expect(page.getByRole("button", { name: /^Test yourself on/ })).toBeVisible();
  await page.goto("/atlas");
  await expect(page.getByRole("button", { name: "Open Gallia scene preview — 52 BC, story completed", exact: true })).toBeVisible();
  await expect(page.getByRole("button", { name: "Open Italia scene preview — January 49 BC", exact: true })).toBeVisible();
  const wreath = page.locator('[data-completed-wreath="gallia"]');
  await expect(wreath).toHaveCSS("opacity", "0");
  await page.getByRole("button", { name: /117 AD/ }).click();
  await expect(wreath).toHaveCSS("opacity", "1");
  await expect(page.locator('path[aria-label="Gallia — open scene preview, story completed"]')).toBeVisible();
  await expect(page.getByLabel("Scene status legend")).toContainText("Story completed");

  await openScene(page, "gallia");
  await expect(player(page).getByRole("heading", { level: 2 })).toHaveText("The hill");
});

test("an unreachable progress service leaves the atlas usable", async ({ page }) => {
  await page.route("**/api/progress/completed", route => route.abort());
  await page.goto("/atlas");
  await expect(page.getByRole("button", { name: /Open Gallia scene preview/ })).toBeEnabled();
  await expect(page.locator("[data-completed-wreath]")).toHaveCount(0);
});
