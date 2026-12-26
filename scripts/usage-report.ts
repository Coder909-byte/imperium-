// npm run usage -- [days]   Reads only. Prints the PRD §14 measures.
import { config } from "dotenv";
import { gte } from "drizzle-orm";
import { usageEvent } from "../db/schema";
import { readCampaignBeats } from "../app/scene/catalog";
import { summariseUsage } from "../lib/usage/report";

config({ path: ".env.local" });

async function report(days: number) {
  const { db, sql } = await import("../db");
  try {
    const since = new Date(Date.now() - days * 86_400_000);
    const rows = await db.select().from(usageEvent).where(gte(usageEvent.createdAt, since));
    const campaigns = Object.entries(readCampaignBeats()).map(([id, beatIds]) => ({ id, beatIds }));
    const summary = summariseUsage(rows, campaigns);
    const show = (value: number | null) => value === null ? "no visits yet" : `${value}%`;
    console.log(`Last ${days} days`);
    for (const region of summary.regions) {
      console.log(`\n${region.regionId}: ${region.visits} visits`);
      console.log(`  finished the story   ${show(region.completionPercent)}  (target over 55%)`);
      console.log(`  went on to the quiz  ${show(region.quizAttachPercent)}  (target over 35%)`);
      for (const beat of region.dropOff) console.log(`  left after ${beat.beatId}  ${show(beat.percent)}  (target under 15%)`);
    }
    console.log(`\nopened a second story  ${show(summary.secondRegionPercent)}  (target over 40%)`);
    console.log(summary.problems.length ? "\nProblems reported" : "\nNo problems reported");
    for (const problem of summary.problems) console.log(`  ${problem.name}: ${problem.count}`);
    for (const row of rows.filter(row => row.name.startsWith("problem:")).slice(-10)) console.log(`  ${row.createdAt.toISOString()} ${row.name.slice(8)} ${row.regionId ?? ""} ${row.detail ?? ""}`);
  } finally { await sql.end({ timeout: 5 }); }
}

const days = Number(process.argv[2] ?? 30);
if (!Number.isInteger(days) || days < 1) { console.error("Give a whole number of days, for example: npm run usage -- 30"); process.exitCode = 1; }
else void report(days).catch(() => { console.error("The report could not be read. Check DATABASE_URL and apply the migrations with npm run db:migrate."); process.exitCode = 1; });
