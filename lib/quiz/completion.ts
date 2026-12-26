import { CompletedRegions, type LocalProgress } from "./contracts";
import { readLocalProgress } from "./localProgress";

/** Regions where every authored beat has been viewed in this browser. */
export function completedLocally(progress: LocalProgress, campaignBeats: Record<string, string[]>): string[] {
  return Object.entries(campaignBeats).filter(([id, beats]) => {
    const viewed = progress.regions.find(region => region.regionId === id)?.beatIds ?? [];
    return beats.length > 0 && beats.every(beat => viewed.includes(beat));
  }).map(([id]) => id);
}

export function localCompletions(campaignBeats: Record<string, string[]>): string[] {
  try { return completedLocally(readLocalProgress(), campaignBeats); }
  catch { return []; }
}

/** Wreaths are decoration: a signed-out reader or an unreachable server shows none, not an error. */
export async function accountCompletions(signal: AbortSignal): Promise<string[]> {
  try {
    const response = await fetch("/api/progress/completed", { signal });
    return response.ok ? CompletedRegions.parse(await response.json()).completed : [];
  } catch { return []; }
}
