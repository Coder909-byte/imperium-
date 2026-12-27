import { describe, expect, it } from "vitest";
import { sentenceAt, splitSentences } from "./sentences";

const body = "He waits. “Give me back my legions!” Then, slowly, he goes home. Why?";

describe("following the narration", () => {
  it("splits prose without losing a letter", () => {
    expect(splitSentences(body).join("")).toBe(body);
    expect(splitSentences(body)).toHaveLength(4);
  });
  it("moves from the first sentence to the last", () => {
    const sentences = splitSentences(body);
    expect(sentenceAt(sentences, 0)).toBe(0);
    expect(sentenceAt(sentences, 1)).toBe(3);
    const order = Array.from({ length: 21 }, (_, step) => sentenceAt(sentences, step / 20));
    expect(order).toEqual([...order].sort((a, b) => a - b));
  });
});
