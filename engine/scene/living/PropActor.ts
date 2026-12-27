import { gsap } from "gsap";
import { Container, Sprite, type Texture } from "pixi.js";
import type { SceneProp } from "../types";
import { artLength, artToScene, groundShift } from "./artSpace";

const RADIANS = Math.PI / 180;

/** Pure. Where an idle motion puts a prop at a moment, relative to rest. */
export function idleOffset(idle: SceneProp["idle"], elapsedMs: number): { y: number; rotation: number; scale: number } {
  if (!idle) return { y: 0, rotation: 0, scale: 1 };
  const ms = elapsedMs + idle.phaseMs;
  const turn = (ms / idle.periodMs) * Math.PI * 2;
  if (idle.kind === "rock") return { y: Math.sin(turn * 0.71) * idle.amount * 1.4, rotation: Math.sin(turn) * idle.amount, scale: 1 };
  if (idle.kind === "bob") return { y: Math.sin(turn) * idle.amount, rotation: 0, scale: 1 };
  if (idle.kind === "sway") return { y: 0, rotation: Math.sin(turn) * idle.amount, scale: 1 };
  if (idle.kind === "spin") return { y: 0, rotation: (ms / idle.periodMs) * 360 * Math.sign(idle.amount), scale: 1 };
  return { y: 0, rotation: 0, scale: 1 + Math.sin(turn) * idle.amount * 0.01 };
}

export class PropActor {
  readonly container = new Container();
  private readonly sprite: Sprite;
  private readonly arrival;
  private readonly nudge = { rotation: 0, y: 0, scale: 1 };
  private readonly base: { x: number; y: number };
  private readonly tweens: gsap.core.Animation[] = [];
  private elapsed = 0;
  private readonly arrivesAt: number;

  constructor(readonly def: SceneProp, texture: Texture, private reducedMotion: boolean) {
    this.sprite = new Sprite(texture);
    this.sprite.anchor.set(def.pivot[0], def.pivot[1]);
    const fit = artLength(def.width) / texture.width;
    this.sprite.scale.set(def.flip ? -fit : fit, fit);
    this.container.addChild(this.sprite);
    this.container.zIndex = def.depth;
    this.base = artToScene(def.x, def.y);
    const enter = reducedMotion ? undefined : def.enter;
    this.arrival = { dx: enter?.dx ?? 0, dy: enter?.dy ?? 0, rotation: enter?.rotation ?? 0, scale: enter?.scale ?? 1, alpha: enter?.alpha ?? 1 };
    if (enter) this.tweens.push(gsap.to(this.arrival, { dx: 0, dy: 0, rotation: 0, scale: 1, alpha: 1, delay: enter.delayMs / 1000, duration: enter.durationMs / 1000, ease: enter.ease }));
    this.arrivesAt = enter ? enter.delayMs + enter.durationMs : 0;
    this.tick(0);
  }

  tick(dtMs: number): void {
    if (!this.reducedMotion) this.elapsed += dtMs;
    const stopped = this.def.idle?.whileMoving && this.elapsed > this.arrivesAt;
    if (stopped) this.elapsed = this.arrivesAt;
    const idle = this.reducedMotion ? idleOffset(undefined, 0) : idleOffset(this.def.idle, this.elapsed);
    this.container.x = this.base.x + artLength(this.arrival.dx);
    this.container.y = this.base.y + artLength(this.arrival.dy + idle.y + this.nudge.y);
    this.container.rotation = (this.arrival.rotation + idle.rotation + this.nudge.rotation) * RADIANS;
    this.container.scale.set(this.arrival.scale * idle.scale * this.nudge.scale);
    this.container.alpha = this.arrival.alpha;
  }

  setPointer(x: number, y: number): void {
    const shift = groundShift(this.def.y) + this.def.depth * 6;
    this.sprite.x = artLength(x * shift);
    this.sprite.y = artLength(y * shift * 0.4);
  }

  setReducedMotion(reduced: boolean): void {
    this.reducedMotion = reduced;
    if (reduced) {
      for (const tween of this.tweens) tween.progress(1);
      Object.assign(this.nudge, { rotation: 0, y: 0, scale: 1 });
    }
    this.tick(0);
  }

  /** The reader touched this object. */
  react(): void {
    if (this.reducedMotion) return;
    this.tweens.push(gsap.timeline()
      .to(this.nudge, { rotation: -5, y: -14, scale: 1.08, duration: 0.16, ease: "power2.out" })
      .to(this.nudge, { rotation: 0, y: 0, scale: 1, duration: 0.9, ease: "elastic.out(1.1, 0.4)" }));
  }

  destroy(): void {
    for (const tween of this.tweens) tween.kill();
    this.container.destroy({ children: true, texture: false });
  }
}
