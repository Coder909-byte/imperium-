import { computeAutoplayDwellMs } from "./dwell";
import type { SceneBeat } from "./types";

// Layer reveals are independent of a slow camera move. Coupling them
// made Gallia's siege walls spend almost the entire beat translucent.
export const LAYER_REVEAL_MS = 600;

export function cameraForBeat(beat: Pick<SceneBeat, "body" | "camera" | "audio">): SceneBeat["camera"] {
  return {
    ...beat.camera,
    durationMs: beat.camera.durationMode === "dwell"
      ? Math.max(beat.camera.durationMs, computeAutoplayDwellMs(beat.body), beat.audio?.narration?.durationMs ?? 0)
      : beat.camera.durationMs,
  };
}

/** Whole minutes to watch a story through, counting the voice where there is one. */
export function storyMinutes(beats: readonly Pick<SceneBeat, "body" | "audio">[]): number {
  const total = beats.reduce((sum, beat) => sum + (beat.audio?.narration?.durationMs ?? computeAutoplayDwellMs(beat.body)), 0);
  return Math.max(1, Math.round(total / 60_000));
}
