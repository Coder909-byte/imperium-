import { describe, expect, it } from "vitest";
import { readCampaignCatalog } from "./catalog";
import { loadRegionContent } from "./[regionId]/loadContent";
import { buildSceneProps } from "./[regionId]/buildSceneProps";
import { loadRigs } from "./[regionId]/loadRigs";
import { loadManifest } from "./[regionId]/loadManifest";
import { readFileSync } from "node:fs";
import { z } from "zod";
import { Beat } from "@/content/schema";
import { selectPlanesForTier, selectScenePlanesForTier } from "@/engine/scene/layers/selectActivePlanes";

const RegionApproval = z.object({ beats: z.array(Beat.pick({ headline: true, body: true, sources: true })) });

/** Killing is told in words on the beats that carry it. Figures there may arrive, stand or talk, never strike. */
const onlyWalksOrStands = (beat: { actors: { clip: string }[] }) =>
  beat.actors.every(actor => ["idle", "march", "talk"].includes(actor.clip));

describe("multiple campaign integration", () => {
  it("leaves Gallia's accepted low-tier plane selection unchanged", () => {
    const gallia = loadRegionContent("gallia");
    if (!gallia) throw new Error("Gallia missing");
    const scene = buildSceneProps(gallia, loadRigs(), loadManifest());
    expect(selectScenePlanesForTier(scene.planes, "low", scene.beats)).toEqual(selectPlanesForTier(scene.planes, "low"));
  });
  it("supplies safe campaign names, episode dates and quiz availability", () => {
    const catalog = readCampaignCatalog();
    expect(catalog).toEqual([
      { id: "aegyptus", name: "Aegyptus", episode: "The last queen of Egypt", beatCount: 6, year: "30 BC", quizAvailable: true },
      { id: "africa_prov", name: "Africa Proconsularis", episode: "The trial of Apuleius", beatCount: 6, year: "c. AD 158", quizAvailable: true },
      { id: "asia", name: "Asia", episode: "The riot of the silversmiths", beatCount: 6, year: "Mid-50s AD", quizAvailable: true },
      { id: "britannia", name: "Britannia", episode: "The revolt of Boudica", beatCount: 6, year: "AD 60–61", quizAvailable: true },
      { id: "dacia", name: "Dacia Traiana", episode: "Trajan and the last king of Dacia", beatCount: 6, year: "AD 101", quizAvailable: true },
      { id: "gallia", name: "Gallia", episode: "The siege of Alesia", beatCount: 6, year: "52 BC", quizAvailable: true },
      { id: "germania", name: "Germania", episode: "Varus and the three legions", beatCount: 6, year: "AD 9", quizAvailable: true },
      { id: "graecia", name: "Achaea et Macedonia", episode: "The fall of Corinth", beatCount: 6, year: "147 BC", quizAvailable: true },
      { id: "hispania", name: "Hispaniae", episode: "The siege of Numantia", beatCount: 6, year: "136 BC", quizAvailable: true },
      { id: "italia", name: "Italia", episode: "The Rubicon crisis", beatCount: 6, year: "January 49 BC", quizAvailable: true },
      { id: "judaea", name: "Iudaea", episode: "Masada", beatCount: 6, year: "AD 73 or 74", quizAvailable: true },
      { id: "syria", name: "Syria", episode: "Zenobia of Palmyra", beatCount: 6, year: "AD 272", quizAvailable: true },
    ]);
    expect(JSON.stringify(catalog)).not.toMatch(/correctOptionId|feedbackByOptionId|explanation/);
  });

  it("gives every Britannia beat its own approved backdrop and says narration is pending", () => {
    const region = loadRegionContent("britannia");
    if (!region) throw new Error("Britannia missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/britannia/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["britannia_boudica", "gaul_warrior", "gaul_warrior_blue", "roman_infantry", "townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    // The violence of beat two is told, so she must not be staged in it.
    expect(region.beats[1].actors.map(actor => actor.rig)).not.toContain("britannia_boudica");
  });

  it("gives every Aegyptus beat its own approved backdrop and never stages the two deaths", () => {
    const region = loadRegionContent("aegyptus");
    if (!region) throw new Error("Aegyptus missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/aegyptus/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["italia_civic", "roman_infantry", "townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    expect(onlyWalksOrStands(region.beats[3])).toBe(true);
    expect(region.beats[5].actors).toEqual([]);
  });

  it("gives every Dacia beat its own approved backdrop and shows no figure that has not been checked", () => {
    const region = loadRegionContent("dacia");
    if (!region) throw new Error("Dacia missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/dacia/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["roman_infantry", "townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
  });

  it("gives every Graecia beat its own approved backdrop and reads the ruin of Corinth without staging it", () => {
    const region = loadRegionContent("graecia");
    if (!region) throw new Error("Graecia missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/graecia/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["gaul_warrior", "gaul_warrior_blue", "roman_infantry", "townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    expect(onlyWalksOrStands(region.beats[4])).toBe(true);
  });

  it("gives every Hispania beat its own approved backdrop and leaves what was done at Lutia out of the picture", () => {
    const region = loadRegionContent("hispania");
    if (!region) throw new Error("Hispania missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/hispania/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["gaul_warrior", "gaul_warrior_blue", "roman_infantry", "townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    expect(onlyWalksOrStands(region.beats[4])).toBe(true);
  });

  it("gives every Judaea beat its own approved backdrop and stages nobody in the night at Masada", () => {
    const region = loadRegionContent("judaea");
    if (!region) throw new Error("Judaea missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/judaea/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["roman_infantry", "townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    expect(region.beats[4].actors).toEqual([]);
    expect(onlyWalksOrStands(region.beats[5])).toBe(true);
  });

  it("gives every Syria beat its own approved backdrop and says that ancient writers disagree about Zenobia's end", () => {
    const region = loadRegionContent("syria");
    if (!region) throw new Error("Syria missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/syria/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["roman_infantry", "townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    expect(onlyWalksOrStands(region.beats[4])).toBe(true);
  });

  it("gives every Africa beat its own approved backdrop and lets its townspeople only walk, stand and talk", () => {
    const region = loadRegionContent("africa_prov");
    if (!region) throw new Error("Africa missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/africa_prov/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    expect(region.beats.every(onlyWalksOrStands)).toBe(true);
  });

  it("gives every Asia beat its own approved backdrop and shows no one in the crowd being harmed", () => {
    const region = loadRegionContent("asia");
    if (!region) throw new Error("Asia missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/asia/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    expect(region.beats.every(onlyWalksOrStands)).toBe(true);
  });

  it("gives every Germania beat its own approved backdrop and draws no one being killed", () => {
    const region = loadRegionContent("germania");
    if (!region) throw new Error("Germania missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(new Set(scene.beats.map(beat => beat.visibleLayers[0])).size).toBe(6);
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/germania/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["gaul_warrior", "gaul_warrior_blue", "roman_infantry", "townsman_blue", "townsman_hood", "townsman_ochre"]);
    expect(scene.audio?.narrationPending).toBe(region.beats.every(beat => !beat.audio.narration));
    expect(onlyWalksOrStands(region.beats[2])).toBe(true);
    expect(onlyWalksOrStands(region.beats[3])).toBe(true);
  });

  it("adapts complete Italia art/audio while preserving the approved prose and linked citations", () => {
    const region = loadRegionContent("italia");
    if (!region) throw new Error("Italia missing");
    const scene = buildSceneProps(region, loadRigs(), loadManifest());
    expect(scene.beats).toHaveLength(6);
    expect(region.scene.previewNotice).toBeUndefined();
    expect(scene.planes.every(plane => plane.assetUrl?.startsWith("/assets/italia/"))).toBe(true);
    expect(scene.rigs.map(rig => rig.id).sort()).toEqual(["italia_caesar", "italia_civic", "roman_infantry"]);
    expect(Object.keys(scene.audio?.assets ?? {})).toHaveLength(9);
    const approved: unknown = JSON.parse(readFileSync("docs/reviews/italia-approved-prose.json", "utf8"));
    const snapshot = RegionApproval.parse(approved);
    for (const [index, beat] of region.beats.entries()) {
      expect(beat.body).toBe(snapshot.beats[index].body);
      expect(beat.headline).toBe(snapshot.beats[index].headline);
      expect(beat.sources.filter(source => source.url)).toEqual(snapshot.beats[index].sources.filter(source => source.url));
      const narration = beat.audio.narration;
      expect(narration).toBeDefined();
      const row = loadManifest().find(row => row.file === `public/assets/${region.scene.audioAssets[narration!.asset]}`);
      expect(row?.synthesis?.transcript).toBe(beat.body);
    }
    expect(scene.beats.every(beat => beat.sources && beat.sources.length >= 3)).toBe(true);
    expect(scene.beats.every(beat => beat.camera.from && beat.camera.durationMode === "dwell")).toBe(true);
  });
});
