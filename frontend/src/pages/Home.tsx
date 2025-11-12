/** Landing page showing live suggestion preview. */
import { useEffect, useState } from "react";
import KeyboardPreview from "../components/KeyboardPreview";
import { useWebsocket } from "../hooks/useWebsocket";

export default function Home() {
  const wsUrl = `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}/ws/correct`;
  const { latest, sendText } = useWebsocket(wsUrl);
  const [input, setInput] = useState("namaste duniya");

  useEffect(() => {
    sendText(input);
  }, [input, sendText]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold mb-2">Live Suggestions</h1>
        <p className="text-white/60 text-sm">Type phonetically and observe transliteration-aware corrections.</p>
      </div>
      <input
        className="w-full bg-white/5 border border-white/10 rounded-2xl px-4 py-3 focus:outline-none"
        value={input}
        onChange={event => setInput(event.target.value)}
        placeholder="Start typing..."
      />
      <KeyboardPreview
        tokens={input.split(" ")}
        suggestions={latest ? latest.suggestions.slice(0, 3).map(item => item.correction) : ["vanakkam", "namaste", "duniya"]}
      />
    </div>
  );
}
