import { GlProgram, Mesh, MeshGeometry, Shader, UniformGroup, type Texture } from "pixi.js";
import type { PlaneMotion } from "../types";
import { ART_SPACE, GROUND_SHIFT_PX } from "./artSpace";
import { LIVING_FRAGMENT, LIVING_VERTEX } from "./livingShader";
import { LOW_TIER_MOTIONS, MAX_MOTIONS, packMotions } from "./motionUniforms";

/** A painting whose authored areas move. Stands in for a Sprite: centred on its
 * own origin and sized through width/height like one. */
export class LivingPicture {
  readonly view: Mesh<MeshGeometry, Shader>;
  private readonly uniforms;
  private readonly motions: readonly PlaneMotion[];

  constructor(texture: Texture, motions: readonly PlaneMotion[]) {
    this.motions = motions;
    const { area, kind, count } = packMotions(motions);
    this.uniforms = new UniformGroup({
      uTime: { value: 0, type: "f32" },
      uCount: { value: count, type: "f32" },
      uPointer: { value: new Float32Array(2), type: "vec2<f32>" },
      uArea: { value: area, type: "vec4<f32>", size: MAX_MOTIONS },
      uKind: { value: kind, type: "vec4<f32>", size: MAX_MOTIONS },
    });
    const w = texture.width / 2, h = texture.height / 2;
    this.view = new Mesh({
      geometry: new MeshGeometry({
        positions: new Float32Array([-w, -h, w, -h, w, h, -w, h]),
        uvs: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]),
        indices: new Uint32Array([0, 1, 2, 0, 2, 3]),
      }),
      shader: new Shader({
        glProgram: GlProgram.from({ vertex: LIVING_VERTEX, fragment: LIVING_FRAGMENT, name: "living-picture" }),
        resources: { uTexture: texture.source, uSampler: texture.source.style, living: this.uniforms },
      }),
    });
  }

  setTime(seconds: number): void { this.uniforms.uniforms.uTime = seconds; }

  setPointer(x: number, y: number): void {
    const pointer = this.uniforms.uniforms.uPointer;
    pointer[0] = (x * GROUND_SHIFT_PX) / ART_SPACE.width;
    pointer[1] = (y * GROUND_SHIFT_PX * 0.4) / ART_SPACE.height;
  }

  setLowTier(low: boolean): void {
    this.uniforms.uniforms.uCount = Math.min(this.motions.length, low ? LOW_TIER_MOTIONS : MAX_MOTIONS);
  }

  destroy(): void {
    const { geometry, shader } = this.view;
    this.view.destroy();
    geometry.destroy(true);
    shader?.destroy();
  }
}
