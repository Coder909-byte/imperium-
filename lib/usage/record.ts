import { db } from "@/db";
import { usageEvent } from "@/db/schema";
import { readCampaignCatalog } from "@/app/scene/catalog";
import { loadRegionContent } from "@/app/scene/[regionId]/loadContent";
import type { UsageInput } from "./contracts";

/** Only real stories and beats count, so invented IDs cannot fill the report. */
export function isKnown(input: UsageInput): boolean {
  if (input.regionId === undefined) return true;
  if (!readCampaignCatalog().some(({ id }) => id === input.regionId)) return false;
  return input.name !== "beat_viewed" || Boolean(loadRegionContent(input.regionId)?.beats.some(({ id }) => id === input.beatId));
}

export async function recordUsage(input: UsageInput): Promise<void> {
  await db.insert(usageEvent).values({
    visitId: input.visitId,
    name: input.name === "problem" ? `problem:${input.kind}` : input.name,
    regionId: input.regionId ?? null,
    beatId: input.name === "beat_viewed" ? input.beatId : null,
    detail: input.name === "problem" ? input.detail ?? null : null,
  });
}
