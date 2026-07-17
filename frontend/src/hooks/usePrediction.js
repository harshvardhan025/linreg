// Custom hook that encapsulates the prediction call + loading/error state.
// Keeps components clean and the data-fetching logic reusable/testable.
import { useState, useCallback } from "react";
import { api } from "../api/client";

export function usePrediction() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const predict = useCallback(async (features) => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await api.predict(features);
      setResult(data);
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const reset = useCallback(() => {
    setResult(null);
    setError(null);
  }, []);

  return { result, loading, error, predict, reset };
}
