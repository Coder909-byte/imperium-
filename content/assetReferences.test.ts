import { describe, expect, it } from "vitest";
import { ManifestEntry, Region, Rig } from "./schema";
import { approvedAssetUrl, assetFile, measureRegionAssets, SCENE_ASSET_BUDGET_BYTES, validateAssetReferences } from "./assetReferences";
import galliaJson from "./regions/gallia.json";
import { adaptRig, buildSceneProps } from "../app/scene/[regionId]/buildSceneProps";

// Synthetic approval fixture; never written to the production manifest.
const row = ManifestEntry.parse({ file: "public/assets/gallia/sky.webp", source: "https://example.com/source", licence: "Public domain", retrieved: "2026-10-22" });
const approved = ManifestEntry.parse({ ...row, approval: { by: "test fixture", at: "2026-10-22", rightsUrl: "https://example.com/rights", rightsStatement: "Synthetic test rights statement" } });
const isolatedRegion = () => {
  const region = Region.parse(galliaJson);
  region.scene.planes.forEach((plane) => { plane.placeholder = true; });
  region.scene.audioAssets = {};
  region.scene.audioPlaceholder = true;
  region.beats.forEach((beat) => { delete beat.audio.cue; delete beat.audio.cueVolume; delete beat.audio.narration; delete beat.audio.bed; beat.props = []; });
  return region;
};

describe("approved asset boundary", () => {
  it("lets project-made sound through only under its own scope and an honest licence line", () => {
    const sound = ManifestEntry.parse({ ...approved, file: "public/assets/shared/audio/rain.mp3", licence: "Project-made procedural sound",
      procedural: { script: "scripts/synthesize-ambience.py", name: "rain", seed: 1 }, approval: { ...approved.approval, scope: "procedural-sound" } });
    expect(approvedAssetUrl("shared/audio/rain.mp3", [sound])).toBe("/assets/shared/audio/rain.mp3");
    expect(approvedAssetUrl("shared/audio/rain.mp3", [{ ...sound, licence: "CC0" }])).toBeUndefined();
    expect(approvedAssetUrl("shared/audio/rain.mp3", [{ ...sound, approval: { ...sound.approval!, scope: "asset" } }])).toBeUndefined();
    expect(approvedAssetUrl("shared/audio/rain.mp3", [sound], "structure-draft")).toBeUndefined();
  });
  it("keeps character-draft permission separate from scenery, structures and final rig art", () => {
    const source = ManifestEntry.parse({ ...approved, file: "content/assets/staging/helmet.jpg" });
    const draft = ManifestEntry.parse({ ...approved, licence: "Owner-approved provisional AI-assisted personnel",
      approval: { ...approved.approval, scope: "character-draft" },
      derivation: { kind: "ai-assisted-character-draft", sourceFile: source.file, modifications: "Interpretive infantry, not documentary reconstruction" },
    });
    const manifest = [source, draft];
    expect(approvedAssetUrl("gallia/sky.webp", manifest, "character-draft")).toBe("/assets/gallia/sky.webp");
    for (const usage of ["asset", "atmosphere", "structure-draft"] as const) expect(approvedAssetUrl("gallia/sky.webp", manifest, usage)).toBeUndefined();
    const rig = Rig.parse({ id: "fixture", draft: true,
      parts: [{ id: "body", parent: null, texture: "gallia/sky.webp", size: [10, 10], pivot: [5, 10], zOrder: 0, rest: { x: 0, y: 0 } }],
      clips: [{ id: "idle", durationMs: 1000, loop: true, tracks: {} }],
    });
    expect(adaptRig(rig, manifest).parts[0].texture).toBe("/assets/gallia/sky.webp");
    expect(() => adaptRig({ ...rig, draft: false }, manifest)).toThrow("Unapproved rig texture");
    expect(approvedAssetUrl("gallia/sky.webp", [{ ...draft, approval: { ...draft.approval!, scope: "structural-draft" } }, source], "character-draft")).toBeUndefined();
  });
  it("requires separate explicit structure-draft approval and never promotes it to final art or figure/audio use", () => {
    const source = ManifestEntry.parse({ ...approved, file: "content/assets/staging/motte.jpg" });
    const draft = ManifestEntry.parse({ ...approved, licence: "Owner-approved provisional AI-assisted structure draft",
      approval: { ...approved.approval, scope: "structural-draft" },
      derivation: { kind: "ai-assisted-structure-draft", sourceFile: source.file, modifications: "Provisional source-based rampart study" },
    });
    expect(approvedAssetUrl("gallia/sky.webp", [draft, source], "structure-draft")).toBe("/assets/gallia/sky.webp");
    expect(approvedAssetUrl("gallia/sky.webp", [draft, source])).toBeUndefined();
    expect(approvedAssetUrl("gallia/sky.webp", [draft, source], "atmosphere")).toBeUndefined();
    expect(approvedAssetUrl("gallia/sky.webp", [draft], "structure-draft")).toBeUndefined();
    expect(approvedAssetUrl("gallia/sky.webp", [{ ...draft, approval: { ...draft.approval!, scope: "atmospheric-derivative" } }, source], "structure-draft")).toBeUndefined();
  });
  it("limits owner-approved AI scenery to atmospheric planes with approved source provenance", () => {
    const source = ManifestEntry.parse({ ...approved, file: "content/assets/staging/source.jpg" });
    const edited = ManifestEntry.parse({ ...approved,
      licence: "Owner-approved AI-assisted derivative of Public domain source",
      approval: { ...approved.approval, scope: "atmospheric-derivative" },
      derivation: { kind: "ai-assisted-atmosphere", sourceFile: source.file, modifications: "Sky restoration only" },
    });
    expect(approvedAssetUrl("gallia/sky.webp", [edited, source], "atmosphere")).toBe("/assets/gallia/sky.webp");
    expect(approvedAssetUrl("gallia/sky.webp", [edited, source])).toBeUndefined();
    expect(approvedAssetUrl("gallia/sky.webp", [edited], "atmosphere")).toBeUndefined();
    expect(approvedAssetUrl("gallia/sky.webp", [edited, { ...source, approval: undefined }], "atmosphere")).toBeUndefined();
  });
  it("requires explicit human approval and refuses copyleft and unsafe paths", () => {
    expect(approvedAssetUrl("gallia/sky.webp", [row])).toBeUndefined();
    expect(approvedAssetUrl("gallia/sky.webp", [approved])).toBe("/assets/gallia/sky.webp");
    expect(approvedAssetUrl("gallia/sky.webp", [{ ...approved, licence: "CC BY-SA 4.0" }])).toBeUndefined();
    for (const path of ["../secret.webp", "gallia/../../secret.webp", "https://example.com/a.webp", "gallia/sky.webp?x=1"]) expect(assetFile(path)).toBeNull();
  });

  it("fails a missing real plane instead of disguising it with placeholder art", () => {
    const region = isolatedRegion();
    region.scene.planes[0].placeholder = false;
    expect(validateAssetReferences(region, [], () => false)).toHaveLength(2);
    expect(() => buildSceneProps(region)).toThrow("Unapproved scene plane");
    expect(buildSceneProps(region, [], [approved]).planes[0].assetUrl).toBe("/assets/gallia/sky.webp");
  });

  it("requires audio mappings when audio is no longer declared a placeholder", () => {
    const region = isolatedRegion();
    region.scene.audioPlaceholder = false;
    region.beats[0].audio.cue = "horn";
    expect(validateAssetReferences(region, [], () => false)).toEqual([
      'missing ambient bed "wind_plains"', 'the-hill: missing audio cue "horn"',
    ]);
  });

  it("counts shared assets once and fails at the unchanged strict region budget", () => {
    const region = isolatedRegion();
    region.scene.planes[0].placeholder = false;
    region.scene.planes[1].placeholder = false;
    region.scene.planes[1].asset = region.scene.planes[0].asset;
    const measured = measureRegionAssets(region, [], () => SCENE_ASSET_BUDGET_BYTES);
    expect(measured.files).toEqual(["public/assets/gallia/sky.webp"]);
    expect(measured.fits).toBe(false);
    expect(measureRegionAssets(region, [], () => SCENE_ASSET_BUDGET_BYTES - 1).fits).toBe(true);
  });
});
