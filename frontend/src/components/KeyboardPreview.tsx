/** Mock keyboard visualisation showing suggestion chips. */
import { motion } from "framer-motion";
import SuggestionStrip from "./SuggestionStrip";

interface KeyboardPreviewProps {
  /** Tokens currently typed by the simulated user. */
  tokens: string[];
  suggestions: string[];
  onPick?: (suggestion: string) => void;
}

export default function KeyboardPreview({ tokens, suggestions, onPick }: KeyboardPreviewProps) {
  return (
    <div className="bg-white/5 rounded-3xl p-6 shadow-xl border border-white/10">
      <motion.div
        className="grid grid-cols-10 gap-2 text-center mb-4"
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
      >
        {"asdfghjkl;".split("").map(key => (
          <motion.span
            key={key}
            whileTap={{ scale: 0.95 }}
            className="py-3 rounded-2xl bg-white/10 text-white/80 text-sm font-semibold"
          >
            {key.toUpperCase()}
          </motion.span>
        ))}
      </motion.div>
      <SuggestionStrip tokens={tokens} suggestions={suggestions} onPick={onPick} />
    </div>
  );
}
