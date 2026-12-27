import type { Container } from "pixi.js";
import type { SceneActor } from "../types";

/** Pure. How far from its place an actor still is, 1 at the start and 0 on
 * arrival. Walks at an even pace and only slows over the last few steps. */
export function travelRemaining(elapsedMs: number, delayMs: number, durationMs: number): number {
  if (durationMs <= 0) return 0;
  const t = Math.min(1, Math.max(0, (elapsedMs - delayMs) / durationMs));
  const easeFrom = 0.85;
  if (t < easeFrom) return 1 - t / (easeFrom + (1 - easeFrom) / 2);
  const left = (1 - t) / (1 - easeFrom);
  return (left * left * (1 - easeFrom) / 2) / (easeFrom + (1 - easeFrom) / 2);
}

/** Moves an actor's container from its starting offset to its own place. */
export class Travel {
  private elapsed = 0;
  private arrived = false;
  constructor(private readonly container: Container, private readonly travel: NonNullable<SceneActor["travel"]>, private readonly onArrive: () => void) { this.place(); }

  tick(dtMs: number): void {
    if (this.arrived) return;
    this.elapsed += dtMs;
    this.place();
    if (this.elapsed >= this.travel.delayMs + this.travel.durationMs) this.finish();
  }

  finish(): void {
    if (this.arrived) return;
    this.arrived = true;
    this.container.position.set(0, 0);
    this.onArrive();
  }

  private place(): void {
    const left = travelRemaining(this.elapsed, this.travel.delayMs, this.travel.durationMs);
    this.container.position.set(this.travel.dx * left, this.travel.dy * left);
  }
}
