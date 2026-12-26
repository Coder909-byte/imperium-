import { SHARE_SIZE, shareCard } from "@/app/_components/ShareCard";

export const alt = "Imperium, an interactive historical atlas of the Roman world";
export const size = SHARE_SIZE;
export const contentType = "image/png";

export default function Image() {
  return shareCard({ eyebrow: "350 BC to 486 AD", title: "History has a place.", detail: "An interactive atlas of the Roman world" });
}
