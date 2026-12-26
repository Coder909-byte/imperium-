"use client";

import { useState } from "react";
import { rememberBeat } from "@/lib/quiz/localProgress";
import { sendSceneProgress } from "@/lib/quiz/useSceneProgress";

// Reading is not observable the way stepping through beats is, so the
// reader says when they are done instead of the page guessing from scroll.
export function MarkAsRead({ regionId, beatIds }: { regionId: string; beatIds: string[] }) {
  const [status, setStatus] = useState<"idle" | "saved" | "blocked">("idle");

  function mark() {
    const saved = beatIds.map(beatId => rememberBeat(regionId, beatId)).every(Boolean);
    sendSceneProgress({ regionId, beatIds });
    setStatus(saved ? "saved" : "blocked");
  }

  return <>
    <button type="button" className="shell-button shell-button-outline" onClick={mark} disabled={status === "saved"}>
      {status === "saved" ? "Marked as read" : "Mark this story as read"}
    </button>
    <p role="status" className={status === "idle" ? "sr-only" : "w-full text-sm"}>
      {status === "saved" ? "This story now has a wreath on the atlas." : status === "blocked" ? "This browser is blocking saved data. Allow site storage, then try again." : ""}
    </p>
  </>;
}
