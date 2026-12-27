import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { Region } from "./schema";

const regions = readdirSync("content/regions").filter(name => name.endsWith(".json"))
  .map(name => Region.parse(JSON.parse(readFileSync(`content/regions/${name}`, "utf8"))))
  .filter(region => region.beats.some(beat => beat.audio.narration));

// The owner asked for no still pictures and something to do in every region.
describe("every playable story is alive", () => {
  it("covers all twelve campaigns", () => expect(regions).toHaveLength(12));

  it.each(regions.map(region => [region.id, region] as const))("%s moves, can be explored, and asks one question", (_, region) => {
    const planes = new Map(region.scene.planes.map(plane => [plane.id, plane]));
    for (const beat of region.beats) {
      const motions = beat.visibleLayers.flatMap(id => planes.get(id)?.motions ?? []);
      expect(motions.length, `${beat.id} has no moving picture`).toBeGreaterThan(0);
      expect(beat.hotspots.length, `${beat.id} has nothing to look at`).toBeGreaterThan(0);
      for (const prop of beat.props.filter(({ enter }) => enter)) {
        expect(prop.enter!.delayMs + prop.enter!.durationMs, `${prop.id} arrives after the beat is over`).toBeLessThan(beat.audio.narration!.durationMs);
      }
    }
    expect(region.beats.filter(beat => beat.choice)).toHaveLength(1);
  });
});
