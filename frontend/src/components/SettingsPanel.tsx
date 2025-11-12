/** Control surface letting testers tweak aggressiveness and transliteration. */
import * as Switch from "@radix-ui/react-switch";
import { Slider } from "./ui/Slider";

interface SettingsPanelProps {
  aggressiveness: number;
  transliteration: boolean;
  onAggressivenessChange: (value: number) => void;
  onTransliterationChange: (value: boolean) => void;
}

export default function SettingsPanel({
  aggressiveness,
  transliteration,
  onAggressivenessChange,
  onTransliterationChange
}: SettingsPanelProps) {
  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-5 space-y-4">
      <div>
        <p className="text-sm font-semibold">Aggressiveness</p>
        <Slider
          value={aggressiveness}
          onValueChange={onAggressivenessChange}
          label="Frequency of auto-corrections"
        />
      </div>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-semibold">Transliteration</p>
          <p className="text-xs text-white/60">Latin ? Indic fallback when LID detects mismatch</p>
        </div>
        <Switch.Root
          className="w-12 h-6 bg-white/20 rounded-full relative data-[state=checked]:bg-brand"
          checked={transliteration}
          onCheckedChange={onTransliterationChange}
        >
          <Switch.Thumb className="block w-5 h-5 bg-white rounded-full shadow translate-x-1 data-[state=checked]:translate-x-6 transition" />
        </Switch.Root>
      </div>
    </div>
  );
}
