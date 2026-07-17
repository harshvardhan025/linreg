// Presentational component for the prediction result / error states.
export default function ResultCard({ result, error }) {
  if (error) {
    return (
      <div className="card result error-card">
        <h3>Something went wrong</h3>
        <p>{error}</p>
      </div>
    );
  }

  if (!result) return null;

  const formatted = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: result.currency || "USD",
    maximumFractionDigits: 0,
  }).format(result.predicted_price);

  return (
    <div className="card result">
      <h3>Predicted Price</h3>
      <p className="price">{formatted}</p>
      <small>Model version: {result.model_version}</small>
    </div>
  );
}
