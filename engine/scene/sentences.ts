/** Pure. Splits prose into sentences that join back into exactly the input. */
export function splitSentences(body: string): string[] {
  return body.match(/[^.!?]+(?:[.!?]+["'”’)]*\s*|$)/g) ?? [body];
}

// A speaker rests between sentences for about as long as this many letters take.
const PAUSE_LETTERS = 9;

/** Pure. Which sentence is being spoken once this share of a recording has
 * played. An estimate from sentence length; the recordings carry no timings. */
export function sentenceAt(sentences: readonly string[], progress: number): number {
  const weights = sentences.map(sentence => sentence.trim().length + PAUSE_LETTERS);
  const total = weights.reduce((sum, weight) => sum + weight, 0);
  let spoken = Math.min(1, Math.max(0, progress)) * total;
  for (let index = 0; index < weights.length; index += 1) {
    spoken -= weights[index];
    if (spoken < 0) return index;
  }
  return Math.max(0, sentences.length - 1);
}
