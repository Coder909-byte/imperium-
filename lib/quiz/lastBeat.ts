import { z } from "zod";
import { QuizId } from "@/content/quizPublicSchema";

// Separate from the viewed-beat record on purpose. That record is a set
// sent to the server and cleared on import; this is only a bookmark for
// this browser, so it must never be mistaken for progress (ADR 021).
export const LAST_BEAT_KEY = "imperium.lastBeat.v1";
const LastBeats = z.record(QuizId, QuizId);

function read(): z.infer<typeof LastBeats> {
  try { return LastBeats.parse(JSON.parse(localStorage.getItem(LAST_BEAT_KEY) ?? "{}")); }
  catch { return {}; }
}

export function rememberLastBeat(regionId: string, beatId: string): void {
  try { localStorage.setItem(LAST_BEAT_KEY, JSON.stringify({ ...read(), [regionId]: beatId })); }
  catch { /* Storage may be disabled. The scene simply starts at the beginning next time. */ }
}

/** The beat to reopen. A story left on its final beat was finished, so it starts over. */
export function resumeBeat(regionId: string, beatIds: readonly string[]): string | undefined {
  const index = beatIds.indexOf(read()[regionId]);
  return index > 0 && index < beatIds.length - 1 ? beatIds[index] : undefined;
}
