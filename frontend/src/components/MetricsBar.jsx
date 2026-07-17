// Shows live model quality metrics fetched from the API on mount.
import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function MetricsBar() {
  const [metrics, setMetrics] = useState(null);

  useEffect(() => {
    api.metrics().then(setMetrics).catch(() => setMetrics(null));
  }, []);

  if (!metrics) return null;

  return (
    <div className="metrics-bar">
      <span><strong>R²</strong> {metrics.r2}</span>
      <span><strong>MAE</strong> ${metrics.mae.toLocaleString()}</span>
      <span><strong>RMSE</strong> ${metrics.rmse.toLocaleString()}</span>
      <span><strong>Train/Test</strong> {metrics.n_train}/{metrics.n_test}</span>
    </div>
  );
}
