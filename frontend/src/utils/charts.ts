/** Helper generating series data for the analytics charts. */
export function buildLatencyTrend(latencies: number[]) {
  return latencies.map((value, index) => ({ label: `T${index + 1}`, value }));
}

export function buildAccuracyTrend(accuracies: number[]) {
  return accuracies.map((value, index) => ({ label: `W${index + 1}`, value }));
}
