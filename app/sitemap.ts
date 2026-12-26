import type { MetadataRoute } from "next";
import { readCampaignCatalog } from "@/app/scene/catalog";
import { siteOrigin } from "@/lib/site";

// Only authored campaigns: fixtures and coming-soon provinces are excluded
// by the catalog itself, so a new region appears here without an edit.
export default function sitemap(): MetadataRoute.Sitemap {
  const origin = siteOrigin();
  return [
    { url: origin, priority: 1 },
    { url: `${origin}/atlas`, priority: 0.9 },
    { url: `${origin}/privacy`, priority: 0.1 },
    ...readCampaignCatalog().flatMap(({ id }) => [
      { url: `${origin}/scene/${id}`, priority: 0.8 },
      { url: `${origin}/scene/${id}/text`, priority: 0.7 },
    ]),
  ];
}
