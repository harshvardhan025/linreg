// Thin, reusable HTTP client for the ML API.
// Base URL comes from an env var so you can point at localhost in dev
// and a real host in production without code changes.

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!res.ok) {
    // Surface FastAPI's structured error detail when present.
    let detail = `Request failed with status ${res.status}`;
    try {
      const body = await res.json();
      if (body?.detail) {
        detail = Array.isArray(body.detail)
          ? body.detail.map((d) => d.msg).join(", ")
          : body.detail;
      }
    } catch (_) {
      /* non-JSON error body — keep default message */
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  health: () => request("/api/v1/health"),
  metrics: () => request("/api/v1/metrics"),
  predict: (features) =>
    request("/api/v1/predict", {
      method: "POST",
      body: JSON.stringify(features),
    }),
  predictBatch: (items) =>
    request("/api/v1/predict/batch", {
      method: "POST",
      body: JSON.stringify({ items }),
    }),
};
