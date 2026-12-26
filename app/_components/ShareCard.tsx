import { readFile } from "node:fs/promises";
import { join } from "node:path";
import { ImageResponse } from "next/og";

export const SHARE_SIZE = { width: 1200, height: 630 };

// Lettering only. Scene and shell paintings are approved for those screens,
// not for share images, so this card deliberately uses no artwork.
export async function shareCard({ eyebrow, title, detail }: { eyebrow: string; title: string; detail: string }) {
  const cinzel = await readFile(join(process.cwd(), "app/_components/shell/fonts/Cinzel-Medium-static.ttf"));
  return new ImageResponse(
    <div style={{ width: "100%", height: "100%", display: "flex", padding: 28, background: "#29251e", color: "#f2ecdd", fontFamily: "Cinzel" }}>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "space-between", border: "2px solid #8b6b36", padding: "52px 60px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 26, letterSpacing: 5, color: "#d1b98d" }}>
          <span>IMPERIUM</span><span>{eyebrow}</span>
        </div>
        <div style={{ display: "flex", fontSize: title.length > 18 ? 88 : 116, lineHeight: 1.1 }}>{title}</div>
        <div style={{ display: "flex", borderTop: "1px solid #8b6b36", paddingTop: 26, fontSize: 28, color: "#e7d5b4" }}>{detail}</div>
      </div>
    </div>,
    { ...SHARE_SIZE, fonts: [{ name: "Cinzel", data: cinzel, weight: 500, style: "normal" }] },
  );
}
