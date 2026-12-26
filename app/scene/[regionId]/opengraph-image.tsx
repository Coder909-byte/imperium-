import { SHARE_SIZE, shareCard } from "@/app/_components/ShareCard";
import { readCampaignCatalog } from "../catalog";

export const alt = "Imperium story title card";
export const size = SHARE_SIZE;
export const contentType = "image/png";

export default async function Image({ params }: { params: Promise<{ regionId: string }> }) {
  const { regionId } = await params;
  const campaign = readCampaignCatalog().find(entry => entry.id === regionId);
  if (!campaign) return shareCard({ eyebrow: "The atlas", title: "Coming soon", detail: "This province does not have a story yet" });
  return shareCard({ eyebrow: campaign.year, title: campaign.episode, detail: `${campaign.name} · ${campaign.beatCount} narrated scenes${campaign.quizAvailable ? " and a quiz" : ""}` });
}
