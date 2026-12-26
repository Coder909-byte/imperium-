"use client";

import { useCallback, useEffect, useRef } from "react";
import { rememberLastBeat } from "./lastBeat";
import { rememberBeat } from "./localProgress";
import type { ProgressInput } from "./contracts";

export function sendSceneProgress(input: ProgressInput): void {
  void fetch("/api/progress/scene", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(input), keepalive: true }).catch(() => {});
}

export function useSceneProgress(regionId: string) {
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const pending = useRef<ProgressInput | null>(null);
  const flush = useCallback(() => {
    const input = pending.current;
    pending.current = null;
    if (input) sendSceneProgress(input);
  }, []);
  useEffect(() => () => { if (timer.current) clearTimeout(timer.current); flush(); }, [flush]);
  return useCallback((beatId: string) => {
    rememberLastBeat(regionId, beatId);
    pending.current = rememberBeat(regionId, beatId) ?? { regionId, beatIds: [beatId] };
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(flush, 500);
  }, [regionId, flush]);
}
