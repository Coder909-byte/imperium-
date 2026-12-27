// One fragment pass that moves parts of a still painting: water ripples, trees
// bend, flames lick, clouds drift. Drawn as a mesh, not a filter, so it costs no
// extra full-screen pass. Every offset is zero at uTime 0 strength 0, and the
// caller stops the clock for reduced motion.
import { MAX_MOTIONS } from "./motionUniforms";

export const LIVING_VERTEX = /* glsl */ `
in vec2 aPosition;
in vec2 aUV;
out vec2 vUV;
uniform mat3 uProjectionMatrix;
uniform mat3 uWorldTransformMatrix;
uniform mat3 uTransformMatrix;
void main() {
  gl_Position = vec4((uProjectionMatrix * uWorldTransformMatrix * uTransformMatrix * vec3(aPosition, 1.0)).xy, 0.0, 1.0);
  vUV = aUV;
}`;

export const LIVING_FRAGMENT = /* glsl */ `
precision highp float;
in vec2 vUV;
out vec4 finalColor;
uniform sampler2D uTexture;
uniform vec4 uColor;
uniform float uTime;
uniform float uCount;
uniform vec2 uPointer;
uniform vec4 uArea[${MAX_MOTIONS}];
uniform vec4 uKind[${MAX_MOTIONS}];

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
float layered(vec2 p) { return noise(p) * 0.65 + noise(p * 2.13 + 7.1) * 0.35; }

void main() {
  float ground = smoothstep(0.5, 1.0, vUV.y);
  vec2 uv = vUV - uPointer * ground;
  vec2 cloudA = vec2(0.0), cloudB = vec2(0.0);
  float cloudMask = 0.0, cloudMix = 0.0, light = 1.0, warm = 0.0, fog = 0.0;
  int count = int(uCount);
  for (int i = 0; i < ${MAX_MOTIONS}; i++) {
    if (i >= count) break;
    vec4 a = uArea[i];
    vec4 k = uKind[i];
    vec2 d = (vUV - a.xy) / a.zw;
    if (abs(d.x) > 1.0 || abs(d.y) > 1.0) continue;
    float box = smoothstep(1.0, 0.72, abs(d.x)) * smoothstep(1.0, 0.72, abs(d.y));
    float t = uTime * k.z;
    float s = k.y;
    if (k.x < 1.5) {
      float near = 0.35 + 0.65 * (d.y * 0.5 + 0.5);
      float wave = sin(vUV.y * 130.0 / near + t * 2.1 + noise(vUV * vec2(9.0, 30.0) + t * 0.3) * 5.0);
      uv.x += box * s * near * 0.0024 * wave;
      uv.y += box * s * near * 0.0042 * (noise(vec2(vUV.x * 26.0 + t * 0.7, vUV.y * 90.0 - t * 0.5)) - 0.5);
      float spark = noise(vec2(vUV.x * 90.0 + t * 0.9, vUV.y * 260.0 - t * 1.4));
      light += box * s * (0.34 * smoothstep(0.76, 0.96, spark) + 0.07 * sin(vUV.x * 14.0 - t * 0.9 + vUV.y * 40.0));
    } else if (k.x < 2.5) {
      float rise = clamp(0.55 - d.y * 0.55, 0.0, 1.0);
      float lick = layered(vec2(vUV.x * 60.0, vUV.y * 34.0 + t * 3.4 + k.w * 9.0));
      uv.x += box * s * rise * 0.012 * (lick - 0.5);
      uv.y += box * s * rise * 0.03 * (layered(vec2(vUV.x * 46.0 + 3.0, vUV.y * 18.0 + t * 2.6)) - 0.42);
      float flicker = noise(vec2(t * 5.5, k.w * 31.0)) - 0.5;
      float halo = smoothstep(1.0, 0.15, length(d));
      light += halo * s * 0.42 * flicker;
      warm += halo * s * (0.05 + 0.06 * flicker);
    } else if (k.x < 3.5) {
      float bend = pow(clamp(0.5 - d.y * 0.5, 0.0, 1.0), 1.5);
      float gust = 0.55 + 0.45 * sin(t * 0.37 + vUV.x * 3.0);
      uv.x += box * s * bend * gust * (0.0062 * sin(t * 1.15 + vUV.x * 9.0 + k.w * 6.0) + 0.0036 * (noise(vec2(vUV.x * 70.0 + t * 1.5, vUV.y * 60.0)) - 0.5));
      uv.y += box * s * bend * 0.0028 * (noise(vec2(vUV.x * 80.0, vUV.y * 70.0 + t * 1.2)) - 0.5);
    } else if (k.x < 4.5) {
      float edge = smoothstep(1.0, 0.45, d.y) * smoothstep(1.0, 0.9, abs(d.x));
      float phase = t * 0.05;
      float a1 = fract(phase), b1 = fract(phase + 0.5);
      cloudA = vec2(a1 - 0.5, 0.0) * 0.07 * s;
      cloudB = vec2(b1 - 0.5, 0.0) * 0.07 * s;
      cloudMix = abs(1.0 - 2.0 * a1);
      cloudMask = max(cloudMask, edge);
    } else if (k.x < 5.5) {
      // Neighbours move together a little, so nobody is torn in half.
      float own = noise(vUV * vec2(64.0, 22.0) + k.w * 40.0);
      float hop = sin(t * 3.6 + own * 11.0);
      uv.y += box * s * 0.0042 * hop * hop;
      uv.x += box * s * 0.0009 * sin(t * 2.2 + own * 12.0);
      light += box * s * 0.1 * (own - 0.5) * sin(t * 2.0 + own * 9.0);
    } else if (k.x < 6.5) {
      float halo = smoothstep(1.0, 0.0, length(d));
      float beat = noise(vec2(t * 3.2, k.w * 57.0)) + 0.5 * noise(vec2(t * 9.0, k.w * 13.0)) - 0.6;
      light += halo * s * 0.5 * beat;
      warm += halo * s * (0.05 + 0.08 * beat);
    } else if (k.x < 7.5) {
      float loose = clamp(0.5 + d.y * 0.5, 0.0, 1.0);
      uv.x += box * s * loose * 0.0058 * sin(t * 2.3 + vUV.y * 34.0 + vUV.x * 60.0);
      uv.y += box * s * loose * 0.004 * sin(t * 1.9 + vUV.x * 80.0);
      light += box * s * loose * 0.12 * sin(t * 2.3 + vUV.y * 34.0 + vUV.x * 60.0 + 1.0);
    } else if (k.x < 8.5) {
      float bank = layered(vec2(vUV.x * 5.0 - t * 0.12, vUV.y * 12.0 + sin(t * 0.2)));
      fog = max(fog, smoothstep(1.0, 0.2, length(d)) * s * smoothstep(0.38, 0.85, bank) * 0.55);
    } else if (k.x < 9.5) {
      light -= box * s * 0.3 * smoothstep(0.42, 0.75, layered(vec2(vUV.x * 2.4 - t * 0.06, vUV.y * 3.0 - t * 0.02)));
    } else {
      float hold = smoothstep(1.0, 0.7, length(d));
      float angle = hold * s * 0.02 * sin(t * 1.05 + k.w * 6.28);
      vec2 p = (uv - a.xy) * vec2(2.33, 1.0);
      p = mat2(cos(angle), -sin(angle), sin(angle), cos(angle)) * p;
      uv = p / vec2(2.33, 1.0) + a.xy;
      uv.y += hold * s * 0.0035 * sin(t * 1.5 + k.w * 9.0);
    }
  }
  vec4 paint = texture(uTexture, uv);
  if (cloudMask > 0.0) {
    vec4 sky = mix(texture(uTexture, uv + cloudA), texture(uTexture, uv + cloudB), cloudMix);
    paint = mix(paint, sky, cloudMask);
  }
  vec3 rgb = paint.rgb * max(light, 0.0);
  rgb += paint.a * warm * vec3(1.0, 0.48, 0.16);
  float grey = dot(paint.rgb, vec3(0.33));
  rgb = mix(rgb, paint.a * mix(vec3(grey), vec3(0.80, 0.80, 0.76), 0.7), fog);
  finalColor = vec4(clamp(rgb, 0.0, 1.0), paint.a) * uColor;
}`;
