"use client";

import { useEffect } from "react";
import Link from "next/link";
import { describeProblem, track } from "@/lib/usage/track";

export default function ErrorPage({ error, retry }: { error: Error & { digest?: string }; retry: () => void }) {
  useEffect(() => { track({ name: "problem", kind: "page", detail: describeProblem(error) }); }, [error]);
  return (
    <main className="mx-auto flex min-h-screen max-w-xl flex-col justify-center gap-5 bg-[#f1eadb] p-8 font-serif text-[#30271a]">
      <h1 className="text-3xl">This page did not load.</h1>
      <p className="leading-relaxed">Something failed while preparing it. Try again, or return to the atlas. Saved progress is not affected.</p>
      <p className="flex flex-wrap gap-5">
        <button type="button" onClick={retry} className="cursor-pointer underline">Try again</button>
        <Link href="/atlas" className="underline">Return to the atlas</Link>
      </p>
    </main>
  );
}
