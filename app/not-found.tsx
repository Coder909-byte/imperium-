import Link from "next/link";
import { Shell } from "@/app/_components/shell/Shell";
import { privateMetadata } from "@/lib/site";

export const metadata = privateMetadata("Page not found — Imperium");

export default function NotFound() {
  return (
    <Shell account>
      <main id="main-content" className="shell-width py-20">
        <p className="shell-eyebrow">404</p>
        <h1 className="shell-heading mt-3">This place is not on the map.</h1>
        <p className="mt-5 max-w-md leading-relaxed">The address does not match a province or a page. Check the spelling, or start from the atlas.</p>
        <Link href="/atlas" className="shell-button shell-button-primary mt-7">Open the atlas</Link>
      </main>
    </Shell>
  );
}
