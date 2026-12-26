import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { loadAtlasContent } from "./loadContent";
import { buildAtlasProps } from "./buildAtlasProps";
import { loadProvinceMeta } from "../scene/[regionId]/loadProvince";
import { loadRegionContent } from "../scene/[regionId]/loadContent";

vi.mock("node:fs", async (importOriginal) => {
  const fs = await importOriginal<typeof import("node:fs")>();
  return { ...fs, readFileSync: vi.fn(fs.readFileSync) };
});

describe("atlas scene availability", () => {
  it("lists every authored atlas preview and keeps engine fixtures out of the catalog", () => {
    const content = loadAtlasContent();
    const props = buildAtlasProps(content);
    expect(content.provinces).toHaveLength(25);
    expect(content.regions.map((region) => region.id)).toEqual(["aegyptus", "africa_prov", "asia", "britannia", "dacia", "gallia", "germania", "graecia", "hispania", "italia", "judaea", "syria"]);
    expect(props.provinces.filter((province) => province.scene !== null)).toMatchObject([
      { id: "aegyptus", scene: { beatCount: 6, year: "30 BC" } },
      { id: "africa_prov", scene: { beatCount: 6, year: "c. AD 158" } },
      { id: "asia", scene: { beatCount: 6, year: "Mid-50s AD" } },
      { id: "britannia", scene: { beatCount: 6, year: "AD 60–61" } },
      { id: "dacia", scene: { beatCount: 6, year: "AD 101" } },
      { id: "gallia", scene: { beatCount: 6, year: "52 BC" } },
      { id: "germania", scene: { beatCount: 6, year: "AD 9" } },
      { id: "graecia", scene: { beatCount: 6, year: "147 BC" } },
      { id: "hispania", scene: { beatCount: 6, year: "136 BC" } },
      { id: "italia", scene: { beatCount: 6, year: "January 49 BC" } },
      { id: "judaea", scene: { beatCount: 6, year: "AD 73 or 74" } },
      { id: "syria", scene: { beatCount: 6, year: "AD 272" } },
    ]);
    expect(props.provinces.filter((province) => province.scene === null)).toHaveLength(13);
  });

  it("preserves metadata for every actual province ID, including Africa's underscore", () => {
    const dir = join(process.cwd(), "content", "borders", "provinces");
    const ids = readdirSync(dir).filter((file) => file.endsWith(".json")).map((file) => file.slice(0, -5));
    for (const id of ids) expect(loadProvinceMeta(id)?.id).toBe(id);
    expect(loadProvinceMeta("creta")?.latinName).toBe("Creta et Cyrenaica");
    expect(loadRegionContent("creta")).toBeNull();
    expect(loadProvinceMeta("../gallia")).toBeNull();
    expect(loadRegionContent("../gallia")).toBeNull();
  });

  it("does not misreport malformed authored content as an unauthored province", () => {
    vi.mocked(readFileSync).mockReturnValueOnce("{}");
    expect(() => loadRegionContent("gallia")).toThrow();
  });

  it("rejects authored content routed under a different ID", () => {
    const region = loadRegionContent("gallia");
    vi.mocked(readFileSync).mockReturnValueOnce(JSON.stringify({ ...region, id: "wrong-region" }));
    expect(() => loadRegionContent("gallia")).toThrow("Region ID does not match its filename: gallia");
  });
});
