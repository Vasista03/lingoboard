/** REST helper functions for interacting with the backend. */
export async function fetchMetrics() {
  const response = await fetch("/api/metrics");
  if (!response.ok) throw new Error("Failed to load metrics");
  return response.json();
}

export async function updateSettings(payload: { aggressiveness: number; transliteration: boolean; auto_download: boolean }) {
  const response = await fetch("/api/settings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!response.ok) throw new Error("Failed to persist settings");
  return response.json();
}
