import { useCallback, useState } from "react";

const key = (regionId: string) => `imperium:found:${regionId}`;

function read(regionId: string): string[] {
  try {
    const stored: unknown = JSON.parse(localStorage.getItem(key(regionId)) ?? "[]");
    return Array.isArray(stored) ? stored.filter((id): id is string => typeof id === "string") : [];
  } catch { return []; }
}

/** Which things the reader has looked at in this story, kept on this device. */
export function useDiscoveries(regionId: string) {
  const [found, setFound] = useState<ReadonlySet<string>>(() => new Set(read(regionId)));
  const discover = useCallback((id: string) => setFound(current => {
    if (current.has(id)) return current;
    const next = new Set(current).add(id);
    try { localStorage.setItem(key(regionId), JSON.stringify([...next])); } catch { /* Storage may be disabled. */ }
    return next;
  }), [regionId]);
  return { found, discover };
}
