import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { Rig } from "../schema";

describe("townspeople", () => {
  it.each(["townsman_ochre", "townsman_blue", "townsman_hood"])("%s can stand, talk and walk, and carries nothing to strike with", id => {
    const rig = Rig.parse(JSON.parse(readFileSync(`content/rigs/${id}.json`, "utf8")));
    expect(rig.clips.map(clip => clip.id).sort()).toEqual(["idle", "march", "talk"]);
  });
});
