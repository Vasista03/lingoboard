/** Minimal slider inspired by shadcn/ui semantics. */
interface SliderProps {
  value: number;
  onValueChange: (value: number) => void;
  label?: string;
}

export function Slider({ value, onValueChange, label }: SliderProps) {
  return (
    <label className="block space-y-1">
      {label && <span className="text-xs text-white/60">{label}</span>}
      <input
        type="range"
        min={0}
        max={1}
        step={0.05}
        value={value}
        onChange={event => onValueChange(parseFloat(event.target.value))}
        className="w-full accent-brand"
      />
    </label>
  );
}
