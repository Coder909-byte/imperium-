"use client";

import { useEffect, useState } from "react";
import { AtlasMap } from "@/engine/atlas/AtlasMap";
import type { AtlasMapProps } from "@/engine/atlas/types";

export function AtlasWithProgress({ campaignBeats, ...atlas }: Omit<AtlasMapProps, "completedStories"> & { campaignBeats: Record<string, string[]> }) {
  const [completed, setCompleted] = useState<ReadonlySet<string>>(() => new Set());

  // Loaded after mount so the map stays static and its first-load script
  // budget does not pay for validation code most visitors never need.
  useEffect(() => {
    const controller = new AbortController();
    void import("@/lib/quiz/completion").then(async ({ localCompletions, accountCompletions }) => {
      if (controller.signal.aborted) return;
      const local = localCompletions(campaignBeats);
      if (local.length) setCompleted(new Set(local));
      const account = await accountCompletions(controller.signal);
      if (!controller.signal.aborted && account.length) setCompleted(new Set([...local, ...account]));
    }).catch(() => {});
    return () => controller.abort();
  }, [campaignBeats]);

  return <AtlasMap {...atlas} completedStories={completed} />;
}
