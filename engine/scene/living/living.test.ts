import { describe, expect, it } from "vitest";
import { travelRemaining } from "../layers/Travel";
import { artToScene, groundShift, GROUND_SHIFT_PX, sceneToArt } from "./artSpace";
import { LOW_TIER_MOTIONS, MAX_MOTIONS, packMotions } from "./motionUniforms";
import { idleOffset } from "./PropActor";
import type { PlaneMotion } from "../types";

const motion = (kind: PlaneMotion["kind"], x = 800): PlaneMotion => ({ kind, x, y: 343, rx: 160, ry: 68.6, strength: 1.5, speed: 2 });

describe("points on the painting", () => {
  it("puts the middle of the painting at the middle of the scene, and converts back", () => {
    expect(artToScene(800, 343)).toEqual({ x: 0, y: 0 });
    const there = artToScene(1200, 500);
    const back = sceneToArt(there.x, there.y);
    expect(back.x).toBeCloseTo(1200);
    expect(back.y).toBeCloseTo(500);
  });
  it("moves near ground with the pointer and leaves the sky alone", () => {
    expect(groundShift(0)).toBe(0);
    expect(groundShift(343)).toBe(0);
    expect(groundShift(686)).toBe(GROUND_SHIFT_PX);
    expect(groundShift(600)).toBeGreaterThan(groundShift(450));
  });
});

describe("moving areas", () => {
  it("packs areas as shares of the painting", () => {
    const { area, kind, count } = packMotions([motion("water")]);
    expect(count).toBe(1);
    expect([...area.slice(0, 4)].map(value => Number(value.toFixed(3)))).toEqual([0.5, 0.5, 0.1, 0.1]);
    expect([...kind.slice(0, 3)]).toEqual([1, 1.5, 2]);
  });
  it("keeps the first authored motions on a weak device and never overflows", () => {
    const many = Array.from({ length: 12 }, (_, index) => motion("sway", index * 100));
    expect(packMotions(many, LOW_TIER_MOTIONS).count).toBe(LOW_TIER_MOTIONS);
    expect(packMotions(many).count).toBe(MAX_MOTIONS);
  });
});

describe("objects", () => {
  it("rests with no idle motion", () => expect(idleOffset(undefined, 900)).toEqual({ y: 0, rotation: 0, scale: 1 }));
  it("turns a full circle in one spin period and starts from its phase", () => {
    const spin = { kind: "spin", amount: 1, periodMs: 1000, phaseMs: 250, whileMoving: false } as const;
    expect(idleOffset(spin, 0).rotation).toBeCloseTo(90);
    expect(idleOffset(spin, 1000).rotation).toBeCloseTo(450);
  });
  it("sways within its amount", () => {
    const sway = { kind: "sway", amount: 3, periodMs: 800, phaseMs: 0, whileMoving: false } as const;
    for (let ms = 0; ms < 1600; ms += 50) expect(Math.abs(idleOffset(sway, ms).rotation)).toBeLessThanOrEqual(3);
  });
});

describe("walking in", () => {
  it("waits, only ever gets nearer, and arrives", () => {
    expect(travelRemaining(100, 500, 4000)).toBe(1);
    let last = 1;
    for (let ms = 500; ms <= 4500; ms += 100) {
      const left = travelRemaining(ms, 500, 4000);
      expect(left).toBeLessThanOrEqual(last);
      last = left;
    }
    expect(last).toBe(0);
  });
  it("slows into place without a jump", () => {
    const before = travelRemaining(3399, 0, 4000), after = travelRemaining(3401, 0, 4000);
    expect(before - after).toBeLessThan(0.002);
  });
});
