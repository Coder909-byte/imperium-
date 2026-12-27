// Everything that keeps a painted scene moving between camera moves: the living
// parts of the paintings, emitters pinned to them, cut-out props, and the small
// burst where a reader touches the picture.
import { gsap } from "gsap";
import { Sprite, type Container, type Texture } from "pixi.js";
import type { DeviceTier, FrameTicker } from "../deviceTier";
import type { ParallaxPlane } from "../layers/ParallaxPlane";
import { loadParticleSystem } from "../particles/loadParticleSystem";
import type { ParticleField } from "../particles/ParticleField";
import { createParticleTexture } from "../particles/textures";
import { SCENE_SPACE } from "../sceneSpace";
import type { SceneBeat, ScenePlane } from "../types";
import { artToScene } from "./artSpace";
import { placedEmitterConfig } from "./placedEmitters";
import { PropActor } from "./PropActor";

const MAX_TICK_MS = 100;
const BURST_COUNT = 12;

interface PlacedField { planeId: string; field: ParticleField; baseCount: number }
type ParticleSystem = Awaited<ReturnType<typeof loadParticleSystem>>;

export interface SceneLifeOptions {
  layersContainer: Container;
  ticker: FrameTicker;
  planes: ReadonlyMap<string, ParallaxPlane>;
  defs: readonly ScenePlane[];
  textures: ReadonlyMap<string, Texture>;
}

export class SceneLife {
  private props: PropActor[] = [];
  private readonly fields: PlacedField[] = [];
  private readonly bursts = new Set<{ sprites: Sprite[]; tween: gsap.core.Animation }>();
  private burstTexture: Texture | null = null;
  private particles: ParticleSystem | null = null;
  private visible: ReadonlySet<string> = new Set();
  private reducedMotion = false;
  private tier: DeviceTier = "high";
  private lastTick = performance.now();
  private elapsedMs = 0;
  private pointer = { x: 0, y: 0 };
  private destroyed = false;

  private readonly tick = (): void => {
    const now = performance.now();
    const dt = Math.min(MAX_TICK_MS, now - this.lastTick);
    this.lastTick = now;
    if (this.reducedMotion) return;
    this.elapsedMs += dt;
    for (const id of this.visible) this.options.planes.get(id)?.setTime(this.elapsedMs / 1000);
    for (const { field } of this.fields) if (field.container.visible) field.tick(dt / 1000);
    for (const prop of this.props) prop.tick(dt);
  };

  constructor(private readonly options: SceneLifeOptions) {
    options.ticker.add(this.tick);
    if (options.defs.some(def => def.emitters?.length)) void loadParticleSystem().then(system => {
      if (this.destroyed) return;
      this.particles = system;
      this.syncFields();
    }).catch(() => { /* Atmosphere is optional; the painting still shows. */ });
  }

  applyBeat(beat: Pick<SceneBeat, "props">, visiblePlanes: ReadonlySet<string>): void {
    this.visible = visiblePlanes;
    for (const prop of this.props) prop.destroy();
    this.props = (beat.props ?? []).flatMap(def => {
      const texture = this.options.textures.get(def.assetUrl);
      if (!texture) return [];
      const prop = new PropActor(def, texture, this.reducedMotion);
      prop.setPointer(this.pointer.x, this.pointer.y);
      this.options.layersContainer.addChild(prop.container);
      return [prop];
    });
    this.syncFields();
  }

  /** Builds an emitter the first time its painting is shown, then reuses it. */
  private syncFields(): void {
    const system = this.particles;
    if (!system) return;
    for (const def of this.options.defs) {
      if (!def.emitters?.length || !this.visible.has(def.id) || this.fields.some(({ planeId }) => planeId === def.id)) continue;
      for (const emitter of def.emitters) {
        const config = placedEmitterConfig(emitter);
        const field = new system.ParticleField({ config, getBounds: () => SCENE_SPACE, count: system.resolveParticleCount(config.baseCount, this.tier, this.reducedMotion) });
        if (config.additive) field.container.blendMode = "add";
        field.container.zIndex = def.depth + 0.01;
        this.options.layersContainer.addChild(field.container);
        this.fields.push({ planeId: def.id, field, baseCount: config.baseCount });
      }
    }
    for (const { planeId, field } of this.fields) field.container.visible = this.visible.has(planeId);
  }

  setPointer(x: number, y: number): void {
    this.pointer = { x, y };
    for (const prop of this.props) prop.setPointer(x, y);
  }

  setTier(tier: DeviceTier): void {
    this.tier = tier;
    for (const plane of this.options.planes.values()) plane.setLowTier(tier === "low");
    this.recount();
  }

  setReducedMotion(reduced: boolean): void {
    this.reducedMotion = reduced;
    for (const prop of this.props) prop.setReducedMotion(reduced);
    if (reduced) this.clearBursts();
    this.recount();
  }

  private recount(): void {
    const system = this.particles;
    if (system) for (const { field, baseCount } of this.fields) field.setCount(system.resolveParticleCount(baseCount, this.tier, this.reducedMotion));
  }

  /** Answers a touch at a point on the painting. */
  react(x: number, y: number, propId?: string): void {
    this.props.find(prop => prop.def.id === propId)?.react();
    if (this.reducedMotion || this.destroyed) return;
    this.burstTexture ??= createParticleTexture("soft-dot");
    const texture = this.burstTexture;
    const at = artToScene(x, y);
    const sprites = Array.from({ length: BURST_COUNT }, () => {
      const sprite = new Sprite(texture);
      sprite.anchor.set(0.5);
      sprite.position.set(at.x, at.y);
      sprite.scale.set(0.1);
      sprite.tint = 0xffdc9a;
      sprite.blendMode = "add";
      sprite.zIndex = 0.95;
      this.options.layersContainer.addChild(sprite);
      return sprite;
    });
    const timeline = gsap.timeline({ onComplete: () => this.removeBurst(burst) });
    sprites.forEach((sprite, index) => {
      const angle = (index / BURST_COUNT) * Math.PI * 2;
      const reach = 26 + (index % 3) * 16;
      timeline.to(sprite, { x: at.x + Math.cos(angle) * reach, y: at.y + Math.sin(angle) * reach * 0.7 - 12, alpha: 0, duration: 0.7 + (index % 4) * 0.12, ease: "power2.out" }, 0);
    });
    const burst = { sprites, tween: timeline };
    this.bursts.add(burst);
  }

  private removeBurst(burst: { sprites: Sprite[]; tween: gsap.core.Animation }): void {
    burst.tween.kill();
    for (const sprite of burst.sprites) sprite.destroy();
    this.bursts.delete(burst);
  }

  private clearBursts(): void { for (const burst of [...this.bursts]) this.removeBurst(burst); }

  destroy(): void {
    if (this.destroyed) return;
    this.destroyed = true;
    this.options.ticker.remove(this.tick);
    this.clearBursts();
    for (const prop of this.props) prop.destroy();
    this.props = [];
    for (const { field } of this.fields) field.destroy();
    this.burstTexture?.destroy(true);
  }
}
