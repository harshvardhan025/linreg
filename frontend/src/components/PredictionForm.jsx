// Controlled form that collects features, validates them, and calls the API.
import { useState } from "react";
import { validateFeatures, toNumericPayload } from "../utils/validation";

const FIELDS = [
  { name: "median_income", label: "Median Income (10k units)", placeholder: "8.3" },
  { name: "house_age", label: "House Age (years)", placeholder: "21" },
  { name: "avg_rooms", label: "Avg Rooms", placeholder: "6.2" },
  { name: "avg_bedrooms", label: "Avg Bedrooms", placeholder: "1.1" },
  { name: "population", label: "Population", placeholder: "950" },
];

const INITIAL = {
  median_income: "",
  house_age: "",
  avg_rooms: "",
  avg_bedrooms: "",
  population: "",
};

export default function PredictionForm({ onSubmit, loading }) {
  const [values, setValues] = useState(INITIAL);
  const [errors, setErrors] = useState({});

  const handleChange = (e) => {
    const { name, value } = e.target;
    setValues((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const validationErrors = validateFeatures(values);
    setErrors(validationErrors);
    if (Object.keys(validationErrors).length === 0) {
      onSubmit(toNumericPayload(values));
    }
  };

  return (
    <form className="card" onSubmit={handleSubmit} noValidate>
      <h2>House Price Predictor</h2>
      {FIELDS.map((f) => (
        <div className="field" key={f.name}>
          <label htmlFor={f.name}>{f.label}</label>
          <input
            id={f.name}
            name={f.name}
            type="number"
            step="any"
            placeholder={f.placeholder}
            value={values[f.name]}
            onChange={handleChange}
            aria-invalid={Boolean(errors[f.name])}
          />
          {errors[f.name] && <span className="error">{errors[f.name]}</span>}
        </div>
      ))}
      <button type="submit" disabled={loading}>
        {loading ? "Predicting…" : "Predict Price"}
      </button>
    </form>
  );
}
