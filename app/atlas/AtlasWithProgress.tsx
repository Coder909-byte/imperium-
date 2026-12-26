"use client";

import { useEffect, useState } from "react";
import { AtlasMap } from "@/engine/atlas/AtlasMap";
import type { AtlasMapProps } from "@/engine/atlas/types";
import { accountCompletions } from "@/lib/quiz/accountCompletions";

type CampaignBeats = Record<string, string[]>;

// The validating reader is only fetched when this browser has something
// saved, so a first visit never downloads it.
async function localCompletions(campaignBeats: CampaignBeats): Promise<string[]> {
  try {
    if (localStorage.length === 0) return [];
    return (await import("@/lib/quiz/completion")).localCompletions(campaignBeats);
  } catch { return []; }
}

export function AtlasWithProgress({ campaignBeats, ...atlas }: Omit<AtlasMapProps, "completedStories"> & { campaignBeats: CampaignBeats }) {
  const [completed, setCompleted] = useState<ReadonlySet<string>>(() => new Set());

  useEffect(() => {
    const controller = new AbortController();
    const add = (ids: string[]) => {
      if (!controller.signal.aborted && ids.length) setCompleted(previous => new Set([...previous, ...ids]));
    };
    void localCompletions(campaignBeats).then(add);
    void accountCompletions(controller.signal).then(add);
    return () => controller.abort();
  }, [campaignBeats]);

  return <AtlasMap {...atlas} completedStories={completed} />;
}
