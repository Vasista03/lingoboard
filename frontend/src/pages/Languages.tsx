/** Manage downloadable language packs. */
import { usePacks } from "../hooks/usePacks";

export default function LanguagesPage() {
  const { packs, isLoading, download } = usePacks();

  return (
    <section className="space-y-4">
      <div>
        <h2 className="text-2xl font-semibold">Language Packs</h2>
        <p className="text-sm text-white/60">Offline-first packs stored locally with delta updates.</p>
      </div>
      {isLoading && <p className="text-white/60">Loading packs...</p>}
      <div className="grid md:grid-cols-2 gap-4">
        {packs &&
          Object.entries(packs).map(([language, meta]) => (
            <div key={language} className="border border-white/10 rounded-2xl p-4 bg-white/5">
              <p className="text-lg font-semibold uppercase">{language}</p>
              <p className="text-sm text-white/60">Version {meta.version}</p>
              <button
                className="mt-3 px-4 py-2 rounded-full bg-brand text-white"
                onClick={() => download(language)}
              >
                {meta.installed === "true" ? "Update" : "Download"}
              </button>
            </div>
          ))}
      </div>
    </section>
  );
}
