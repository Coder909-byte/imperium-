import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { NotYetWritten } from "./NotYetWritten";
import { ScenePlayerClient } from "./ScenePlayerClient";
import { buildSceneProps } from "./buildSceneProps";
import { loadRegionContent } from "./loadContent";
import { loadProvinceMeta } from "./loadProvince";
import { loadRigs } from "./loadRigs";
import { loadManifest } from "./loadManifest";
import { readQuestionBank } from "@/lib/quiz/bank";
import { privateMetadata, publicMetadata } from "@/lib/site";
import { readCampaignCatalog } from "../catalog";

function titleCase(slug: string): string {
  return slug
    .split(/[-_]/)
    .filter(Boolean)
    .map((word) => word[0].toUpperCase() + word.slice(1))
    .join(" ");
}

export async function generateMetadata(props: PageProps<"/scene/[regionId]">): Promise<Metadata> {
  const { regionId } = await props.params;
  const campaign = readCampaignCatalog().find(entry => entry.id === regionId);
  if (campaign) return publicMetadata({
    title: `${campaign.episode}, ${campaign.year} — Imperium`,
    description: `${campaign.episode}, told in ${campaign.beatCount} narrated scenes set in ${campaign.name}, ${campaign.year}. Every scene lists its sources.`,
    path: `/scene/${campaign.id}`, type: "article", image: `/scene/${campaign.id}/opengraph-image`,
  });
  // Coming-soon provinces and engine fixtures have nothing worth finding yet.
  const province = loadProvinceMeta(regionId);
  return privateMetadata(`${province?.name ?? titleCase(regionId)} — Imperium`);
}

export default async function ScenePage(props: PageProps<"/scene/[regionId]">) {
  const { regionId } = await props.params;
  const region = loadRegionContent(regionId);

  if (!region) {
    const province = loadProvinceMeta(regionId);
    if (!province) notFound();
    return (
      <main className="p-6">
        <NotYetWritten name={province.name} latinName={province.latinName} />
      </main>
    );
  }

  const quizAvailable = readQuestionBank().filter(question => question.regionId === regionId).length === 5;
  // Fixtures have no text edition: the catalog is what decides a story is real.
  const textHref = readCampaignCatalog().some(entry => entry.id === regionId) ? `/scene/${regionId}/text` : undefined;
  return <main>
    <h1 className="sr-only">{region.episode ?? region.name}</h1>
    {textHref && <noscript><p className="p-6">The animated scene needs JavaScript. <a className="underline" href={textHref}>Read the story as text</a>.</p></noscript>}
    <ScenePlayerClient region={buildSceneProps(region, loadRigs(), loadManifest())} quizAvailable={quizAvailable}
    progressAvailable={region.civilisation !== "Test"} previewNotice={region.scene.previewNotice} textHref={textHref} />
  </main>;
}
