import { expect, test } from "@playwright/test";
import postgres from "postgres";
import { assertIsolatedTestDatabase } from "../lib/testDatabase";
import { headers } from "./quiz-helpers";

const sql = postgres(assertIsolatedTestDatabase(process.env.DATABASE_URL), { prepare: false, max: 1 });
test.afterAll(async () => { await sql.end({ timeout: 5 }); });

const visitOf = (page: import("@playwright/test").Page) => page.evaluate(() => sessionStorage.getItem("imperium.visit.v1"));

// Grouped, because React runs effects twice in development. The report
// counts visits, so repeats never change a figure.
test("reading and quizzing leave anonymous counts for one visit", async ({ page }) => {
  await page.goto("/scene/gallia");
  await page.getByRole("button", { name: "Next beat" }).click();
  await page.goto("/quiz/gallia");
  await page.getByRole("button", { name: "Start quiz" }).click();
  await expect(page.getByRole("radio").first()).toBeVisible();
  const visit = await visitOf(page);
  await expect.poll(async () => (await sql`select name, region_id, beat_id from usage_event where visit_id = ${visit} group by name, region_id, beat_id order by min(created_at)`).map(row => ({ ...row }))).toEqual([
    { name: "beat_viewed", region_id: "gallia", beat_id: "the-hill" },
    { name: "beat_viewed", region_id: "gallia", beat_id: "eighteen-kilometres" },
    { name: "quiz_started", region_id: "gallia", beat_id: null },
  ]);
});

test("artwork that fails to load is reported while the story stays readable", async ({ page }) => {
  await page.route("**/assets/gallia/**/*.webp", route => route.abort());
  await page.goto("/scene/gallia");
  await expect(page.getByText(/Scene artwork could not load/)).toBeVisible({ timeout: 20_000 });
  await expect(page.getByRole("heading", { name: "The hill", exact: true })).toBeVisible();
  const visit = await visitOf(page);
  await expect.poll(async () => (await sql`select region_id from usage_event where visit_id = ${visit} and name = 'problem:scene_artwork'`).length).toBe(1);
});

test("the endpoint refuses invented stories, foreign origins and identifying fields", async ({ request }) => {
  const visitId = crypto.randomUUID();
  const send = (data: object, from = headers) => request.post("/api/usage", { headers: from, data });
  expect((await send({ visitId, name: "beat_viewed", regionId: "gallia", beatId: "the-hill" })).status()).toBe(204);
  expect((await send({ visitId, name: "beat_viewed", regionId: "gallia", beatId: "invented" })).status()).toBe(400);
  expect((await send({ visitId, name: "quiz_started", regionId: "placeholder" })).status()).toBe(400);
  expect((await send({ visitId, name: "quiz_started", regionId: "gallia", email: "a@example.com" })).status()).toBe(400);
  expect((await send({ visitId, name: "quiz_started", regionId: "gallia" }, { Origin: "https://example.com" })).status()).toBe(403);
});
