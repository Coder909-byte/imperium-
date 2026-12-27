// Scene pictures are painted on a 1600x686 canvas. Everything attached to a
// picture (moving water, flames, cut-out props, things to click) is authored in
// that canvas's own pixels, so a point can be read straight off the painting.
import { SCENE_OVERSCAN, SCENE_SPACE } from "../sceneSpace";

export const ART_SPACE = { width: 1600, height: 686 } as const;
const SCENE_PER_ART = (SCENE_SPACE.width * SCENE_OVERSCAN) / ART_SPACE.width;

export function artToScene(x: number, y: number): { x: number; y: number } {
  return { x: (x - ART_SPACE.width / 2) * SCENE_PER_ART, y: (y - ART_SPACE.height / 2) * SCENE_PER_ART };
}

export function sceneToArt(x: number, y: number): { x: number; y: number } {
  return { x: x / SCENE_PER_ART + ART_SPACE.width / 2, y: y / SCENE_PER_ART + ART_SPACE.height / 2 };
}

export const artLength = (pixels: number): number => pixels * SCENE_PER_ART;

/** How far the ground at this height follows the pointer, in art pixels.
 * Ground near the viewer moves most, which gives one flat picture depth. */
export const GROUND_SHIFT_PX = 20;
export function groundShift(artY: number): number {
  const t = Math.min(1, Math.max(0, (artY / ART_SPACE.height - 0.5) / 0.5));
  return t * t * (3 - 2 * t) * GROUND_SHIFT_PX;
}
