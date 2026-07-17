# 🏠 Linear Regression — Full-Stack Industry-Ready Project

An end-to-end machine learning application:

- **Backend** — Python, scikit-learn `LinearRegression` wrapped in a `Pipeline`,
  served through a **FastAPI** REST API.
- **Frontend** — **React JS** (Vite) app that calls the API, validates input,
  and displays predictions + live model metrics.

```
linreg-project/
├── backend/
│   ├── app/
│   │   ├── api/routes.py          # HTTP endpoints
│   │   ├── core/config.py         # settings (env-driven)
│   │   ├── core/logging_config.py
│   │   ├── ml/train.py            # train + persist the model
│   │   ├── ml/artifacts/          # saved model + metrics (generated)
│   │   ├── schemas/prediction.py  # request/response contracts
│   │   ├── services/model_service.py  # load + predict
│   │   └── main.py                # FastAPI app
│   ├── data/                      # dataset (generated if missing)
│   ├── tests/test_api.py
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── api/client.js           # fetch wrapper
    │   ├── hooks/usePrediction.js  # data-fetching hook
    │   ├── utils/validation.js     # client-side validation
    │   ├── components/             # Form, Result, Metrics
    │   ├── pages/HomePage.jsx
    │   └── App.jsx / main.jsx
    ├── package.json
    └── vite.config.js
```

## 1. Backend setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Train the model (creates app/ml/artifacts/*.joblib + metrics.json)
python -m app.ml.train

# Run the API (docs at http://localhost:8000/docs)
uvicorn app.main:app --reload
```

### Key endpoints
| Method | Path                    | Purpose                     |
|--------|-------------------------|-----------------------------|
| GET    | `/api/v1/health`        | Service + model status      |
| GET    | `/api/v1/metrics`       | R², MAE, RMSE, train size   |
| POST   | `/api/v1/predict`       | Single prediction           |
| POST   | `/api/v1/predict/batch` | Multiple predictions        |

```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{"median_income":8.3,"house_age":21,"avg_rooms":6.2,"avg_bedrooms":1.1,"population":950}'
```

Run tests: `pytest`

## 2. Frontend setup

```bash
cd frontend
cp .env.example .env               # adjust VITE_API_BASE_URL if needed
npm install
npm run dev                        # http://localhost:5173
```

The React app talks to the backend through `src/api/client.js`. CORS is already
allowed for the Vite (`5173`) and CRA (`3000`) dev servers in `backend/app/core/config.py`.

## 3. Using your own data
Drop a `housing.csv` into `backend/data/` with columns:
`median_income, house_age, avg_rooms, avg_bedrooms, population, price`
then re-run `python -m app.ml.train`. To try Ridge/Lasso, just swap the
estimator in `backend/app/ml/train.py::build_pipeline()`.
