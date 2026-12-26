import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { completedLocally } from "./completion";
import { LAST_BEAT_KEY, rememberLastBeat, resumeBeat } from "./lastBeat";
import type { LocalProgress } from "./contracts";

const beats = { gallia: ["a", "b", "c"], italia: ["x", "y"], empty: [] };
const progress = (regions: LocalProgress["regions"]): LocalProgress => ({ version: 1, sessionIds: [], regions });

describe("story completion", () => {
  it("needs every authored beat, in any order", () => {
    expect(completedLocally(progress([{ regionId: "gallia", beatIds: ["c", "a", "b"] }, { regionId: "italia", beatIds: ["x"] }]), beats)).toEqual(["gallia"]);
  });
  it("does not count removed beats or stories without content", () => {
    expect(completedLocally(progress([{ regionId: "gallia", beatIds: ["a", "b", "old"] }, { regionId: "empty", beatIds: [] }]), beats)).toEqual([]);
  });
});

describe("resuming a story", () => {
  let store: Map<string, string>;
  beforeEach(() => {
    store = new Map();
    vi.stubGlobal("localStorage", { getItem: (key: string) => store.get(key) ?? null, setItem: (key: string, value: string) => void store.set(key, value) });
  });
  afterEach(() => vi.unstubAllGlobals());

  it("reopens a part-read story and keeps each region separate", () => {
    rememberLastBeat("gallia", "b");
    rememberLastBeat("italia", "x");
    expect(resumeBeat("gallia", beats.gallia)).toBe("b");
    expect(resumeBeat("italia", beats.italia)).toBeUndefined();
  });
  it("starts over after the final beat or when the saved beat no longer exists", () => {
    rememberLastBeat("gallia", "c");
    expect(resumeBeat("gallia", beats.gallia)).toBeUndefined();
    rememberLastBeat("gallia", "removed");
    expect(resumeBeat("gallia", beats.gallia)).toBeUndefined();
  });
  it("ignores damaged or unavailable storage", () => {
    store.set(LAST_BEAT_KEY, "{broken");
    expect(resumeBeat("gallia", beats.gallia)).toBeUndefined();
    vi.stubGlobal("localStorage", { getItem: () => { throw new Error("denied"); }, setItem: () => { throw new Error("denied"); } });
    expect(() => rememberLastBeat("gallia", "b")).not.toThrow();
    expect(resumeBeat("gallia", beats.gallia)).toBeUndefined();
  });
});
