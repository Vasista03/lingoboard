/** Present a highlighted KPI metric with supporting text. */
interface MetricsCardProps {
  title: string;
  value: string;
  delta?: string;
}

export default function MetricsCard({ title, value, delta }: MetricsCardProps) {
  return (
    <div className="bg-white/5 border border-white/10 rounded-3xl p-5">
      <p className="text-sm tracking-widest text-white/60">{title}</p>
      <p className="text-3xl font-semibold mt-2">{value}</p>
      {delta && <p className="text-xs text-emerald-400">{delta}</p>}
    </div>
  );
}
