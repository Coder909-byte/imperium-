import type { Metadata } from "next";

export const SITE_NAME = "Imperium";

// Sign-in already depends on this being the exact public origin, so share
// links and the sitemap use it too instead of a second variable that could drift.
export function siteOrigin(): string {
  return new URL(process.env.BETTER_AUTH_URL ?? "http://localhost:3000").origin;
}

/** Complete sharing metadata for a public page. Next replaces nested
 * openGraph objects wholesale, so each page must supply the full set. */
export function publicMetadata({ title, description, path, type = "website", image = "/opengraph-image" }: {
  title: string; description: string; path: string; type?: "website" | "article"; image?: string;
}): Metadata {
  const images = [{ url: image, width: 1200, height: 630, alt: title }];
  return {
    title,
    description,
    alternates: { canonical: path },
    openGraph: { title, description, url: path, siteName: SITE_NAME, locale: "en_GB", type, images },
    twitter: { card: "summary_large_image", title, description, images },
  };
}

export const privateMetadata = (title: string): Metadata => ({ title, robots: { index: false, follow: false } });
