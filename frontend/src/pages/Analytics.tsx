/** Visualise acceptance, latency, and accuracy metrics. */
import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import MetricsCard from "../components/MetricsCard";
import { buildLatencyTrend, buildAccuracyTrend } from "../utils/charts";

const latencyTrend = buildLatencyTrend([32, 30, 28, 31, 29, 27]);
const accuracyTrend = buildAccuracyTrend([0.8, 0.82, 0.84, 0.85, 0.86, 0.88]);

export default function AnalyticsPage() {
  return (
    <section className="space-y-6">
      <div className="grid md:grid-cols-3 gap-4">
        <MetricsCard title="Acceptance" value="84%" delta="? 2% weekly" />
        <MetricsCard title="Latency" value="32 ms" delta="? 6% vs baseline" />
        <MetricsCard title="Accuracy" value="91%" delta="? 1%" />
      </div>
      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white/5 rounded-3xl border border-white/10 p-4">
          <h3 className="font-semibold mb-2">Latency Trend (ms)</h3>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={latencyTrend}>
              <XAxis dataKey="label" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" domain={[24, 36]} />
              <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "none" }} />
              <Line type="monotone" dataKey="value" stroke="#c084fc" strokeWidth={3} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
        <div className="bg-white/5 rounded-3xl border border-white/10 p-4">
          <h3 className="font-semibold mb-2">Accuracy Trend</h3>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={accuracyTrend}>
              <XAxis dataKey="label" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" domain={[0.75, 0.9]} />
              <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "none" }} />
              <Line type="monotone" dataKey="value" stroke="#34d399" strokeWidth={3} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </section>
  );
}
