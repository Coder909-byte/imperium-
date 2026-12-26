export interface UsageRow { visitId: string; name: string; regionId: string | null; beatId: string | null }
export interface CampaignShape { id: string; beatIds: string[] }

const percent = (part: number, whole: number) => whole === 0 ? null : Math.round((part / whole) * 1000) / 10;

/** PRD §14, counted in visits. A rate with no visits behind it is null, not zero. */
export function summariseUsage(rows: readonly UsageRow[], campaigns: readonly CampaignShape[]) {
  const visitsWhere = (test: (row: UsageRow) => boolean) => new Set(rows.filter(test).map(row => row.visitId));
  const regions = campaigns.map(({ id, beatIds }) => {
    const reached = beatIds.map(beatId => visitsWhere(row => row.name === "beat_viewed" && row.regionId === id && row.beatId === beatId));
    const started = visitsWhere(row => row.name === "beat_viewed" && row.regionId === id);
    const finished = reached.at(-1) ?? new Set<string>();
    const quiz = visitsWhere(row => row.name === "quiz_started" && row.regionId === id);
    return {
      regionId: id, visits: started.size,
      completionPercent: percent(finished.size, started.size),
      // The share of readers who saw this beat but not the one after it.
      dropOff: beatIds.slice(0, -1).map((beatId, index) => ({
        beatId, percent: percent([...reached[index]].filter(visit => !reached[index + 1].has(visit)).length, reached[index].size),
      })),
      quizAttachPercent: percent([...finished].filter(visit => quiz.has(visit)).length, finished.size),
    };
  });
  const perVisit = new Map<string, Set<string>>();
  for (const row of rows) if (row.name === "beat_viewed" && row.regionId) perVisit.set(row.visitId, (perVisit.get(row.visitId) ?? new Set()).add(row.regionId));
  const secondRegionPercent = percent([...perVisit.values()].filter(seen => seen.size > 1).length, perVisit.size);
  const problems = Object.entries(Object.groupBy(rows.filter(row => row.name.startsWith("problem:")), row => row.name))
    .map(([name, group]) => ({ name: name.slice(8), count: group?.length ?? 0 }));
  return { regions, secondRegionPercent, problems };
}
