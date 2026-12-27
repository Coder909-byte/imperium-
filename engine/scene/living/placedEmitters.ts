// Emitters pinned to a point on the painting, unlike the frame-wide weather in
// particles/emitterConfigs.ts. Pure spawn/update maths; ParticleField runs them.
import type { PlaneEmitter, PlaneEmitterKind } from "../types";
import { fadeEnvelope } from "../particles/emitterConfigs";
import type { EmitterConfig, ParticleState } from "../particles/types";
import { artLength, artToScene } from "./artSpace";

export interface PlacedEmitterConfig extends EmitterConfig<PlaneEmitterKind> { additive: boolean }

type Recipe = (at: { x: number; y: number; width: number; size: number }) => Omit<PlacedEmitterConfig, "id">;

function drift(s: ParticleState, dt: number): void { s.age += dt; s.x += s.vx * dt; s.y += s.vy * dt; }

const RECIPES: Record<PlaneEmitterKind, Recipe> = {
  fire: ({ x, y, width, size }) => ({
    baseCount: 26, textureKind: "soft-dot", additive: true,
    spawn: (_, rand) => ({ x: x + (rand() - 0.5) * width, y: y + rand() * 4, vx: (rand() - 0.5) * 12, vy: -(46 + rand() * 60) * size, age: 0, life: 0.45 + rand() * 0.6, rotation: 0, scale: (0.34 + rand() * 0.36) * size, alpha: 0, tint: rand() < 0.35 ? 0xffc45a : 0xff6a1e }),
    update: (s, dt) => { drift(s, dt); s.vx += Math.sin(s.age * 18 + s.x) * 30 * dt; s.scale *= 1 - dt * 0.9; s.alpha = fadeEnvelope(s.age / s.life) * 0.5; },
  }),
  embers: ({ x, y, width, size }) => ({
    baseCount: 22, textureKind: "soft-dot", additive: true,
    spawn: (_, rand) => ({ x: x + (rand() - 0.5) * width, y, vx: 6 + rand() * 26, vy: -(34 + rand() * 60), age: 0, life: 2 + rand() * 3, rotation: 0, scale: (0.03 + rand() * 0.045) * size, alpha: 0, tint: rand() < 0.4 ? 0xffd37a : 0xff7a2a }),
    update: (s, dt) => { drift(s, dt); s.vx += Math.sin(s.age * 5 + s.y * 0.05) * 40 * dt; s.alpha = fadeEnvelope(s.age / s.life) * (0.6 + 0.4 * Math.sin(s.age * 17)); },
  }),
  smoke: ({ x, y, width, size }) => ({
    baseCount: 16, textureKind: "soft-dot", additive: false,
    spawn: (_, rand) => ({ x: x + (rand() - 0.5) * width, y, vx: 5 + rand() * 9, vy: -(16 + rand() * 16) * size, age: 0, life: 5 + rand() * 4, rotation: 0, scale: (0.4 + rand() * 0.4) * size, alpha: 0, tint: rand() < 0.5 ? 0x5e5750 : 0x3f3a36 }),
    update: (s, dt) => { drift(s, dt); s.scale += dt * 0.34 * size; s.vx += dt * 2.4; s.alpha = fadeEnvelope(s.age / s.life) * 0.24; },
  }),
  steam: ({ x, y, width, size }) => ({
    baseCount: 10, textureKind: "soft-dot", additive: false,
    spawn: (_, rand) => ({ x: x + (rand() - 0.5) * width, y, vx: (rand() - 0.5) * 6, vy: -(12 + rand() * 12), age: 0, life: 2 + rand() * 2, rotation: 0, scale: (0.16 + rand() * 0.16) * size, alpha: 0, tint: 0xe8e2d4 }),
    update: (s, dt) => { drift(s, dt); s.scale += dt * 0.14; s.alpha = fadeEnvelope(s.age / s.life) * 0.2; },
  }),
  glint: ({ x, y, width, size }) => ({
    baseCount: 9, textureKind: "soft-dot", additive: true,
    spawn: (_, rand) => ({ x: x + (rand() - 0.5) * width, y: y + (rand() - 0.5) * width * 0.32, vx: 0, vy: 0, age: 0, life: 0.5 + rand() * 1.4, rotation: 0, scale: (0.06 + rand() * 0.12) * size, alpha: 0, tint: 0xffe9a8 }),
    update: (s, dt) => { s.age += dt; s.alpha = Math.sin(Math.min(1, s.age / s.life) * Math.PI) * 0.9; },
  }),
  motes: ({ x, y, width, size }) => ({
    baseCount: 26, textureKind: "soft-dot", additive: true,
    spawn: (_, rand) => ({ x: x + (rand() - 0.5) * width, y: y + (rand() - 0.5) * width * 0.5, vx: (rand() - 0.5) * 9, vy: -1 - rand() * 5, age: 0, life: 5 + rand() * 6, rotation: 0, scale: (0.03 + rand() * 0.05) * size, alpha: 0, tint: 0xffe2b0 }),
    update: (s, dt) => { drift(s, dt); s.vx += Math.sin(s.age * 0.9 + s.y * 0.04) * 4 * dt; s.alpha = fadeEnvelope(s.age / s.life) * 0.55; },
  }),
  leaves: ({ x, y, width, size }) => ({
    baseCount: 14, textureKind: "streak", additive: false,
    spawn: (_, rand) => ({ x: x + (rand() - 0.5) * width, y: y - rand() * 40, vx: 14 + rand() * 34, vy: 22 + rand() * 26, age: 0, life: 5 + rand() * 4, rotation: rand() * 6, scale: (0.05 + rand() * 0.05) * size, alpha: 0, tint: [0x8a6a2c, 0x5f6a34, 0xa4843c][Math.floor(rand() * 3)] }),
    update: (s, dt) => { drift(s, dt); s.x += Math.sin(s.age * 2.6 + s.life) * 34 * dt; s.rotation += dt * (1.5 + Math.sin(s.age * 3) * 2); s.alpha = fadeEnvelope(s.age / s.life) * 0.9; },
  }),
  birds: ({ x, y, width, size }) => ({
    baseCount: 7, textureKind: "bird", additive: false,
    spawn: (_, rand) => ({ x: x - width / 2 - rand() * 80, y: y + (rand() - 0.5) * 70, vx: 26 + rand() * 16, vy: -2 + rand() * 4, age: rand() * 0.4, life: Math.max(8, (width + 160) / 34), rotation: 0, scale: (0.16 + rand() * 0.12) * size, alpha: 0, tint: 0x2a2622 }),
    update: (s, dt) => { drift(s, dt); s.y += Math.sin(s.age * 1.3 + s.life * 9 + s.scale * 80) * 7 * dt; s.rotation = Math.sin(s.age * 8 + s.scale * 400) * 0.2; s.alpha = fadeEnvelope(s.age / s.life) * 0.8; },
  }),
  splash: ({ x, y, width, size }) => ({
    baseCount: 18, textureKind: "soft-dot", additive: false,
    spawn: (_, rand) => ({ x: x + (rand() - 0.5) * width, y, vx: (rand() - 0.5) * 40, vy: -(20 + rand() * 46), age: 0, life: 0.5 + rand() * 0.5, rotation: 0, scale: (0.04 + rand() * 0.07) * size, alpha: 0, tint: 0xe6eeec }),
    update: (s, dt) => { drift(s, dt); s.vy += 110 * dt; s.alpha = fadeEnvelope(s.age / s.life) * 0.7; },
  }),
};

export function placedEmitterConfig(emitter: PlaneEmitter): PlacedEmitterConfig {
  const at = artToScene(emitter.x, emitter.y);
  return { id: emitter.kind, ...RECIPES[emitter.kind]({ ...at, width: artLength(emitter.width), size: emitter.size }) };
}
