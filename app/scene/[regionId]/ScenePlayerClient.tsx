"use client";

// Thin routing glue: page.tsx is a Server Component (can't use hooks),
// so this is where `onExit` gets wired to the M3 sweep — same
// requestSweep()-then-push() pattern BackToAtlasButton already uses.
// ScenePlayer itself stays routing-agnostic (PRD generality goal).
//
// ssr:false is load-bearing, not just a bundle optimisation: Pixi has
// no meaningful server-rendered output (there's no canvas on the
// server), and server-rendering it anyway hit a real
// "Missing getServerSnapshot" crash from BeatDirector's
// useSyncExternalStore — confirmed via a real production build +
// `next start`, not assumed. Skipping SSR here is the actual fix, and
// it also keeps Pixi out of any server-side bundle entirely. Separately
// verified (see CLAUDE.md M4 entry) that this route's *client* bundle
// doesn't leak into the atlas route either.
import { useCallback, useState } from "react";
import dynamic from "next/dynamic";
import { useRouter } from "next/navigation";
import { useTransitionStore } from "@/engine/transition/transitionStore";
import type { SceneRegion } from "@/engine/scene/types";
import styles from "@/engine/scene/ScenePlayer.module.css";
import { useSceneProgress } from "@/lib/quiz/useSceneProgress";
import { describeProblem, track } from "@/lib/usage/track";
import type { SceneProblem } from "@/engine/scene/ScenePlayer";
import { resumeBeat } from "@/lib/quiz/lastBeat";

const ScenePlayer = dynamic(() => import("@/engine/scene/ScenePlayer").then((mod) => mod.ScenePlayer), {
  ssr: false,
  // Same aspect-ratio box the real player renders into — avoids a
  // layout shift between this and the mounted player.
  loading: () => <div className={styles.player} />,
});

export function ScenePlayerClient({ region, quizAvailable = false, progressAvailable = quizAvailable, previewNotice, textHref }: {
  region: SceneRegion; quizAvailable?: boolean; progressAvailable?: boolean; previewNotice?: string; textHref?: string;
}) {
  const router = useRouter();
  const requestSweep = useTransitionStore((s) => s.requestSweep);
  const recordBeat = useSceneProgress(region.id);

  // Read once: the player writes a new last beat as soon as it mounts.
  const [initialBeatId] = useState(() => progressAvailable ? resumeBeat(region.id, region.beats.map(beat => beat.id)) : undefined);

  const onBeatChange = useCallback((beatId: string) => {
    recordBeat(beatId);
    track({ name: "beat_viewed", regionId: region.id, beatId });
  }, [recordBeat, region.id]);
  const onProblem = useCallback((kind: SceneProblem, cause?: unknown) => {
    track({ name: "problem", kind, regionId: region.id, ...(cause === undefined ? {} : { detail: describeProblem(cause) }) });
  }, [region.id]);

  return <>
    {previewNotice && <aside role="note" className="border-b border-[#6e5c3b] bg-[#19150f] px-5 py-3 font-serif text-sm leading-relaxed text-[#f4ede0]">{previewNotice}</aside>}
    <ScenePlayer region={region} initialBeatId={initialBeatId} textHref={textHref} onBeatChange={progressAvailable ? onBeatChange : undefined} onProblem={progressAvailable ? onProblem : undefined}
    onQuiz={quizAvailable ? () => router.push(`/quiz/${region.id}`) : undefined}
    onExit={() => requestSweep(() => router.push("/atlas"))} />
  </>;
}
