/** Display up to three real-time suggestions for the active token. */
import { motion } from "framer-motion";

interface SuggestionStripProps {
  tokens: string[];
  suggestions: string[];
  onPick?: (suggestion: string) => void;
}

export default function SuggestionStrip({ tokens, suggestions, onPick }: SuggestionStripProps) {
  return (
    <div className="flex items-center gap-3">
      <span className="text-xs uppercase tracking-widest text-white/50">Suggest</span>
      <div className="flex gap-2">
        {suggestions.map((suggestion, index) => (
          <motion.button
            key={suggestion}
            whileHover={{ scale: 1.05 }}
            className="px-4 py-2 rounded-full bg-white/10 text-sm font-medium"
            onClick={() => onPick?.(suggestion)}
          >
            {index === 0 ? "? " : ""}
            {suggestion}
          </motion.button>
        ))}
      </div>
      <span className="text-xs text-white/60">{tokens.join(" ")}</span>
    </div>
  );
}
