import { afterEach, describe, expect, it, vi } from "vitest";
import { UsageInput } from "./contracts";
import { summariseUsage, type UsageRow } from "./report";
import { track } from "./track";

const visitId = "7f0c0a0e-6f0f-4d53-9d3c-0a4c4c1f1a11";
const row = (visit: string, name: string, regionId: string | null = "gallia", beatId: string | null = null): UsageRow => ({ visitId: visit, name, regionId, beatId });

describe("usage report", () => {
  const campaigns = [{ id: "gallia", beatIds: ["a", "b", "c"] }, { id: "italia", beatIds: ["x", "y"] }];
  const summary = summariseUsage([
    ...["a", "b", "c", "c"].map(beat => row("1", "beat_viewed", "gallia", beat)), row("1", "quiz_started"), row("1", "beat_viewed", "italia", "x"),
    ...["a", "b"].map(beat => row("2", "beat_viewed", "gallia", beat)),
    row("3", "beat_viewed", "gallia", "a"), row("3", "quiz_started"),
    row("4", "problem:narration"),
  ], campaigns);

  it("counts visits rather than repeated events", () => {
    expect(summary.regions[0]).toMatchObject({ visits: 3, completionPercent: 33.3 });
    expect(summary.regions[0].dropOff).toEqual([{ beatId: "a", percent: 33.3 }, { beatId: "b", percent: 50 }]);
  });
  it("measures quiz attach among readers who finished", () => {
    expect(summary.regions[0].quizAttachPercent).toBe(100);
    expect(summary.regions[1].quizAttachPercent).toBeNull();
  });
  it("finds visits that opened a second story and groups problems", () => {
    expect(summary.secondRegionPercent).toBe(33.3);
    expect(summary.problems).toEqual([{ name: "narration", count: 1 }]);
  });
});

describe("usage events", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("rejects extra fields, so identity cannot be added by accident", () => {
    expect(UsageInput.safeParse({ visitId, name: "quiz_started", regionId: "gallia" }).success).toBe(true);
    expect(UsageInput.safeParse({ visitId, name: "quiz_started", regionId: "gallia", email: "a@example.com" }).success).toBe(false);
    expect(UsageInput.safeParse({ visitId, name: "problem", kind: "page", detail: "x".repeat(201) }).success).toBe(false);
  });

  it.each([{ globalPrivacyControl: true, doNotTrack: null }, { doNotTrack: "1" }])("sends nothing when the browser opts out: %o", signals => {
    const fetch = vi.fn();
    vi.stubGlobal("navigator", signals);
    vi.stubGlobal("fetch", fetch);
    track({ name: "quiz_started", regionId: "gallia" });
    expect(fetch).not.toHaveBeenCalled();
  });

  it("never throws when storage is blocked", () => {
    vi.stubGlobal("navigator", { doNotTrack: null });
    vi.stubGlobal("sessionStorage", { getItem: () => { throw new Error("denied"); } });
    expect(() => track({ name: "quiz_started", regionId: "gallia" })).not.toThrow();
  });
});
