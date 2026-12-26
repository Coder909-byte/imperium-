import { describe, expect, it, vi } from "vitest";
import robots from "./robots";
import sitemap from "./sitemap";
import { generateMetadata } from "./scene/[regionId]/page";
import { publicMetadata, siteOrigin } from "@/lib/site";

vi.mock("./scene/[regionId]/ScenePlayerClient", () => ({ ScenePlayerClient: () => null }));

const sceneMetadata = (regionId: string) => generateMetadata({ params: Promise.resolve({ regionId }), searchParams: Promise.resolve({}) });

describe("sharing and indexing", () => {
  it("lists only finished campaigns in the sitemap", () => {
    const urls = sitemap().map(entry => entry.url);
    expect(urls).toContain(`${siteOrigin()}/scene/gallia`);
    expect(urls).toContain(`${siteOrigin()}/scene/italia`);
    expect(urls).toContain(`${siteOrigin()}/scene/britannia`);
    expect(urls).toContain(`${siteOrigin()}/scene/aegyptus`);
    expect(urls).toContain(`${siteOrigin()}/scene/dacia`);
    expect(urls).toContain(`${siteOrigin()}/scene/graecia`);
    expect(urls).toContain(`${siteOrigin()}/scene/hispania`);
    expect(urls).toContain(`${siteOrigin()}/scene/judaea`);
    expect(urls).toContain(`${siteOrigin()}/scene/syria`);
    expect(urls).toContain(`${siteOrigin()}/scene/africa_prov`);
    expect(urls).toContain(`${siteOrigin()}/scene/asia`);
    expect(urls).toContain(`${siteOrigin()}/scene/germania`);
    expect(urls).toContain(`${siteOrigin()}/scene/gallia/text`);
    expect(urls.join()).not.toMatch(/placeholder|actor-stress|profile|login|dev/);
  });

  it("keeps API and development routes out of crawls and names the sitemap", () => {
    expect(robots()).toMatchObject({ rules: { disallow: ["/api/", "/dev/"] }, sitemap: `${siteOrigin()}/sitemap.xml` });
  });

  it("gives an authored scene a canonical address and its own story title", async () => {
    const metadata = await sceneMetadata("italia");
    expect(metadata.title).toBe("The Rubicon crisis, January 49 BC — Imperium");
    expect(metadata.alternates?.canonical).toBe("/scene/italia");
    expect(metadata.robots).toBeUndefined();
  });

  it.each(["latium", "placeholder", "actor-stress"])("does not offer %s for indexing", async id => {
    expect(await sceneMetadata(id)).toMatchObject({ robots: { index: false } });
  });

  it("uses the same words for search results and share cards", () => {
    const metadata = publicMetadata({ title: "A", description: "B", path: "/c" });
    expect(metadata.openGraph).toMatchObject({ title: "A", description: "B", url: "/c", images: [{ url: "/opengraph-image" }] });
    expect(metadata.twitter).toMatchObject({ card: "summary_large_image", title: "A" });
  });
});
