/** Fetch and mutate pack metadata from the backend REST API. */
import useSWR from "swr";

const fetcher = (url: string) => fetch(url).then(response => response.json());

export function usePacks() {
  const { data, error, mutate } = useSWR<Record<string, { version: string; installed: string; size_mb: string }>>(
    "/api/packs",
    fetcher,
    { refreshInterval: 10_000 }
  );

  const download = async (language: string) => {
    await fetch(`/api/packs/${language}/download`, { method: "POST" });
    mutate();
  };

  return { packs: data, isLoading: !data && !error, error, download };
}
