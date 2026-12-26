import type { MetadataRoute } from "next";
import { siteOrigin } from "@/lib/site";

// Pages that must stay out of results carry noindex themselves. Blocking
// them here as well would stop crawlers from ever reading that instruction.
export default function robots(): MetadataRoute.Robots {
  return {
    rules: { userAgent: "*", allow: "/", disallow: ["/api/", "/dev/"] },
    sitemap: `${siteOrigin()}/sitemap.xml`,
  };
}
