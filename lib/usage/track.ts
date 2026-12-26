import type { UsageInput } from "./contracts";

type WithoutVisit<T> = T extends unknown ? Omit<T, "visitId"> : never;
export type UsageEvent = WithoutVisit<UsageInput>;

const VISIT_KEY = "imperium.visit.v1";

function optedOut(): boolean {
  const signals = navigator as Navigator & { globalPrivacyControl?: boolean };
  return signals.globalPrivacyControl === true || navigator.doNotTrack === "1";
}

// sessionStorage ends with the tab, so nothing here can follow a reader
// from one visit to the next.
function visitId(): string {
  const existing = sessionStorage.getItem(VISIT_KEY);
  if (existing) return existing;
  const created = crypto.randomUUID();
  sessionStorage.setItem(VISIT_KEY, created);
  return created;
}

/** Fire and forget. Measurement must never delay or break the page it measures. */
export function track(event: UsageEvent): void {
  try {
    if (optedOut()) return;
    const body = JSON.stringify({ ...event, visitId: visitId() });
    void fetch("/api/usage", { method: "POST", headers: { "Content-Type": "application/json" }, body, keepalive: true }).catch(() => {});
  } catch { /* Storage or crypto unavailable: count nothing. */ }
}

export function describeProblem(cause: unknown): string {
  const text = cause instanceof Error ? `${cause.name}: ${cause.message}` : "Unknown error";
  return text.slice(0, 200);
}
