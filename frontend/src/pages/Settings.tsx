/** Configure transliteration toggles and aggressiveness levels. */
import { useState } from "react";
import SettingsPanel from "../components/SettingsPanel";
import { updateSettings } from "../utils/api";

export default function SettingsPage() {
  const [aggressiveness, setAggressiveness] = useState(0.5);
  const [transliteration, setTransliteration] = useState(true);
  const [status, setStatus] = useState("Idle");

  const persist = async () => {
    setStatus("Saving...");
    await updateSettings({ aggressiveness, transliteration, auto_download: true });
    setStatus("Saved");
  };

  return (
    <section className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold">Runtime Settings</h2>
        <p className="text-sm text-white/60">Changes propagate instantly to the backend session.</p>
      </div>
      <SettingsPanel
        aggressiveness={aggressiveness}
        transliteration={transliteration}
        onAggressivenessChange={setAggressiveness}
        onTransliterationChange={setTransliteration}
      />
      <button className="px-6 py-3 rounded-full bg-brand" onClick={persist}>
        Save Settings
      </button>
      <p className="text-xs text-white/60">{status}</p>
    </section>
  );
}
