import { ART_SPACE } from "./artSpace";
import type { PlaneMotion, PlaneMotionKind } from "../types";

export const MAX_MOTIONS = 8;
/** Weak devices keep the first few authored motions and drop the rest. */
export const LOW_TIER_MOTIONS = 3;

const KIND: Record<PlaneMotionKind, number> = {
  water: 1, fire: 2, sway: 3, sky: 4, crowd: 5, glow: 6, cloth: 7, mist: 8, shade: 9, rock: 10,
};

/** Pure. Packs authored motions into the shader's fixed-size arrays. */
export function packMotions(motions: readonly PlaneMotion[], limit = MAX_MOTIONS) {
  const area = new Float32Array(MAX_MOTIONS * 4);
  const kind = new Float32Array(MAX_MOTIONS * 4);
  const count = Math.min(motions.length, limit, MAX_MOTIONS);
  for (let index = 0; index < count; index += 1) {
    const motion = motions[index];
    area.set([motion.x / ART_SPACE.width, motion.y / ART_SPACE.height, motion.rx / ART_SPACE.width, motion.ry / ART_SPACE.height], index * 4);
    kind.set([KIND[motion.kind], motion.strength, motion.speed, (index * 0.618) % 1], index * 4);
  }
  return { area, kind, count };
}
