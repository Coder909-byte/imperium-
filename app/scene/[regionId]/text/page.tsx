import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Shell } from "@/app/_components/shell/Shell";
import { readCampaignCatalog } from "@/app/scene/catalog";
import { publicMetadata } from "@/lib/site";
import { loadRegionContent } from "../loadContent";
import { MarkAsRead } from "./MarkAsRead";
import "./text.css";

export function generateStaticParams() {
  return readCampaignCatalog().map(({ id }) => ({ regionId: id }));
}

function findCampaign(regionId: string) {
  return readCampaignCatalog().find(entry => entry.id === regionId);
}

export async function generateMetadata(props: PageProps<"/scene/[regionId]/text">): Promise<Metadata> {
  const { regionId } = await props.params;
  const campaign = findCampaign(regionId);
  if (!campaign) return {};
  return publicMetadata({
    title: `${campaign.episode}, ${campaign.year}: text edition — Imperium`,
    description: `The full text of ${campaign.episode}, set in ${campaign.name}, ${campaign.year}, with the sources for each part.`,
    path: `/scene/${campaign.id}/text`, type: "article", image: `/scene/${campaign.id}/opengraph-image`,
  });
}

export default async function TextEditionPage(props: PageProps<"/scene/[regionId]/text">) {
  const { regionId } = await props.params;
  const campaign = findCampaign(regionId);
  const region = campaign && loadRegionContent(regionId);
  if (!campaign || !region) notFound();

  return (
    <Shell account>
      <main id="main-content" className="shell-width text-edition">
        <article aria-labelledby="edition-title">
          <header>
            <p className="shell-eyebrow">{campaign.name} · {campaign.year}</p>
            <h1 id="edition-title" className="shell-heading mt-3">{campaign.episode}</h1>
            <p className="edition-note">This is the complete text of the scene. <Link href={`/scene/${region.id}`} prefetch={false} className="shell-text-link">Watch it with pictures and narration</Link>.</p>
          </header>
          {region.beats.map((beat, index) => (
            <section key={beat.id} aria-labelledby={`beat-${beat.id}`}>
              <p className="shell-eyebrow">Part {index + 1} of {region.beats.length} · {beat.year}</p>
              <h2 id={`beat-${beat.id}`}>{beat.headline}</h2>
              <p className="edition-body">{beat.body}</p>
              {beat.hotspots.length > 0 && <>
                <h3>Look closer</h3>
                <dl>{beat.hotspots.map(hotspot => <div key={hotspot.id}><dt>{hotspot.title}</dt><dd>{hotspot.text}</dd></div>)}</dl>
              </>}
              {beat.choice && <>
                <h3>What would you do?</h3>
                <p>{beat.choice.prompt}</p>
                <ul>{beat.choice.options.map(option => <li key={option.label}><strong>{option.label}.</strong> {option.reply}</li>)}</ul>
              </>}
              {beat.sources.length > 0 && <>
                <h3>Sources</h3>
                <ul>
                  {beat.sources.map((source, position) => (
                    <li key={`${position}:${source.label}`}>{source.url ? <a href={source.url} className="shell-text-link">{source.label}</a> : source.label}</li>
                  ))}
                </ul>
              </>}
            </section>
          ))}
        </article>
        <nav aria-label="After this story" className="edition-actions">
          <MarkAsRead regionId={region.id} beatIds={region.beats.map(beat => beat.id)} />
          {campaign.quizAvailable && <Link href={`/quiz/${region.id}`} prefetch={false} className="shell-button shell-button-primary">Test yourself on {campaign.name}</Link>}
          <Link href="/atlas" prefetch={false} className="shell-button shell-button-outline">Return to the atlas</Link>
        </nav>
      </main>
    </Shell>
  );
}
