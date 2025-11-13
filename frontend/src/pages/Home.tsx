/** Landing page showing live suggestion preview. */
import { useEffect, useState } from "react";
import KeyboardPreview from "../components/KeyboardPreview";
import { useWebsocket } from "../hooks/useWebsocket";

export default function Home() {
  const wsUrl = `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}/ws/correct`;
  const { latest, sendText } = useWebsocket(wsUrl);
  const [input, setInput] = useState("mein ghar jaa raha hu");
  const [targetLang, setTargetLang] = useState<string>("hi");

  const LANGUAGE_NAMES: Record<string, string> = {
    hi: "Hindi",
    bn: "Bengali",
    mr: "Marathi",
    te: "Telugu",
    ta: "Tamil",
    en: "English",
  };

  const replaceActiveWord = (replacement: string) => {
    const parts = input.split(/\s+/);
    if (parts.length === 0) return;
    parts[parts.length - 1] = replacement;
    const next = parts.join(" ");
    setInput(next);
    sendText(next);
  };

  useEffect(() => {
    sendText(input, undefined, targetLang);
  }, [input, targetLang, sendText]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold mb-2">Live Suggestions</h1>
        <p className="text-white/60 text-sm">Type phonetically and observe transliteration-aware corrections.</p>
      </div>
      {/* Text box */}
      <input
        className="w-full bg-white/5 border border-white/10 rounded-2xl px-4 py-3 focus:outline-none"
        value={input}
        onChange={event => setInput(event.target.value)}
        placeholder="Start typing..."
      />
      {/* Three-chip row */}
      <div className="flex items-center gap-3">
        <span className="text-xs uppercase tracking-widest text-white/50">Assist</span>
        <div className="flex gap-2">
          {/* Left: Language chip */}
          <div className="flex items-center gap-2">
            {/* Target language selector */}
            <select
              className="px-3 py-2 rounded-full bg-white/10 text-sm"
              value={targetLang}
              onChange={(e) => setTargetLang(e.target.value)}
              title="Select transliteration target language"
            >
              {Object.keys(LANGUAGE_NAMES).filter(k => k !== "en").map(code => (
                <option key={code} value={code}>{LANGUAGE_NAMES[code]}</option>
              ))}
            </select>
            {/* Show Roman transliteration and English translation of active word */}
            <span className="px-3 py-2 rounded-full bg-white/10 text-sm" title="Roman transliteration of active word">
              {latest?.roman_transliteration || "—"}
            </span>
            <span className="px-3 py-2 rounded-full bg-white/10 text-sm" title="English translation of active word">
              {latest?.translation_en || "—"}
            </span>
          </div>
          {/* Middle: Corrected sentence chip (Roman only) */}
          <button
            className="px-3 py-2 rounded-full bg-white/10 text-sm"
            onClick={() => {
              if (latest?.corrected_text) {
                setInput(latest.corrected_text);
                sendText(latest.corrected_text, undefined, targetLang);
              }
            }}
            title="Apply grammar/spelling fix"
          >
            {latest?.corrected_text ?? input}
          </button>
          {/* Right: Synonyms / Cross-language in Roman */}
          {(latest?.synonyms ?? []).map((syn) => (
            <button
              key={syn}
              className="px-3 py-2 rounded-full bg-white/10 text-sm"
              onClick={() => replaceActiveWord(syn)}
              title="Replace active word"
            >
              {syn}
            </button>
          ))}
        </div>
      </div>

      {/* Word-level suggestions (Roman) */}
      <KeyboardPreview
        tokens={input.split(" ")}
        suggestions={latest ? latest.suggestions.slice(0, 3).map(item => item.correction) : ["namaste", "duniya", "ghar"]}
        onPick={replaceActiveWord}
      />
    </div>
  );
}
