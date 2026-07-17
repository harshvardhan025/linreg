// Client-side validation mirroring the backend Pydantic rules.
// Returns an object of { fieldName: "error message" }; empty => valid.
// Note: only include a field's error when it is actually invalid — we do
// not add keys for valid fields.

const RULES = {
  median_income: { gt: 0, label: "Median income" },
  house_age: { gte: 0, label: "House age" },
  avg_rooms: { gt: 0, label: "Average rooms" },
  avg_bedrooms: { gt: 0, label: "Average bedrooms" },
  population: { gt: 0, label: "Population" },
};

export function validateFeatures(values) {
  const errors = {};

  for (const [field, rule] of Object.entries(RULES)) {
    const raw = values[field];

    if (raw === "" || raw === null || raw === undefined) {
      errors[field] = `${rule.label} is required`;
      continue;
    }

    const num = Number(raw);
    if (Number.isNaN(num)) {
      errors[field] = `${rule.label} must be a number`;
      continue;
    }
    if (rule.gt !== undefined && num <= rule.gt) {
      errors[field] = `${rule.label} must be greater than ${rule.gt}`;
      continue;
    }
    if (rule.gte !== undefined && num < rule.gte) {
      errors[field] = `${rule.label} must be at least ${rule.gte}`;
    }
  }

  return errors;
}

// Convert a form's string values to the numeric payload the API expects.
export function toNumericPayload(values) {
  return Object.fromEntries(
    Object.keys(RULES).map((k) => [k, Number(values[k])])
  );
}
