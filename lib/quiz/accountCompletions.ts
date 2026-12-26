// Deliberately free of the schema library: every atlas visitor runs this,
// and validation code would cost them more than the map's own script.
function completedIds(body: unknown): string[] {
  if (typeof body !== "object" || body === null || !("completed" in body) || !Array.isArray(body.completed)) return [];
  return body.completed.filter((id: unknown): id is string => typeof id === "string");
}

/** Wreaths are decoration: a signed-out reader or an unreachable server shows none, not an error. */
export async function accountCompletions(signal: AbortSignal): Promise<string[]> {
  try {
    const response = await fetch("/api/progress/completed", { signal });
    return response.ok ? completedIds(await response.json()) : [];
  } catch { return []; }
}
