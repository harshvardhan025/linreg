// Page component that composes the form, result, and metrics together.
import PredictionForm from "../components/PredictionForm";
import ResultCard from "../components/ResultCard";
import MetricsBar from "../components/MetricsBar";
import { usePrediction } from "../hooks/usePrediction";

export default function HomePage() {
  const { result, loading, error, predict } = usePrediction();

  return (
    <main className="container">
      <header>
        <h1>🏠 Linear Regression Demo</h1>
        <p>React frontend consuming a scikit-learn model served via FastAPI.</p>
        <MetricsBar />
      </header>

      <section className="grid">
        <PredictionForm onSubmit={predict} loading={loading} />
        <ResultCard result={result} error={error} />
      </section>
    </main>
  );
}
