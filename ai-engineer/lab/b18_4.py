# Purpose: step 4: an API for predictions. FastAPI with a checked input shape, the registered model loaded by its alias, and the same clean() as in training. Then the classic bug: an API that skips the cleaning gets prices as text and quietly predicts something else.
import os, time, warnings
os.environ.update(MLFLOW_DISABLE_TELEMETRY="true", DO_NOT_TRACK="1"); warnings.filterwarnings("ignore")
import logging; [logging.getLogger(n).setLevel(logging.ERROR) for n in ("mlflow", "mlflow.agent")]
import mlflow, numpy as np, pandas as pd
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from b18_1 import clean
mlflow.set_tracking_uri("sqlite:////tmp/mlflow.db"); MODEL = mlflow.lightgbm.load_model("models:/returns-model@candidate")
class Order(BaseModel):          # what a caller must send: the same fields as the export, as text where the export has text
    ordered: str; delivered: str = "NA"; category: str; price: str; city: str; payment: str; discount: str = ""; past_returns: int = Field(-1, ge=-1, le=999); first_order: str = Field("no", pattern="^(yes|no)$")
app = FastAPI()
COLS = None
@app.post("/predict")
def predict(o: Order):
    X = clean(pd.DataFrame([o.model_dump()])).drop(columns="month")[COLS]; p = float(MODEL.predict(X)[0]); return {"return_probability": round(p, 3), "model": "returns-model@candidate"}
@app.post("/predict_unclean")          # the bug: someone “simplified” it and turned the text into numbers directly
def predict_unclean(o: Order):
    X = clean(pd.DataFrame([o.model_dump()])).drop(columns="month")[COLS]; X["price"] = pd.to_numeric(pd.Series([o.price]), errors="coerce").values; return {"return_probability": round(float(MODEL.predict(X)[0]), 3)}
if __name__ == "__main__":
    from b18_2 import data
    raw, X, y, old = data(); COLS = list(X.columns); c = TestClient(app)
    o = {"ordered": "15/05/2026", "delivered": "21/05/2026", "category": "kitchen appliance", "price": "₹4,999", "city": "Bombay", "payment": "cash on delivery", "discount": "20%", "past_returns": 2, "first_order": "no"}
    r = c.post("/predict", json=o); print("POST /predict →", r.status_code, r.json())
    for bad in ({**o, "past_returns": "many"}, {**o, "first_order": "maybe"}, {k: v for k, v in o.items() if k != "price"}): r = c.post("/predict", json=bad); print("bad input →", r.status_code, r.json()["detail"][0]["msg"][:60], "|", r.json()["detail"][0]["loc"][-1])
    t = time.perf_counter(); [c.post("/predict", json=o) for _ in range(200)]; print(f"\n200 requests: {(time.perf_counter() - t) / 200 * 1000:.1f} ms each")
    test = raw[~old].head(300); a = [c.post("/predict", json=Order(**{k: (str(v) if k != "past_returns" else int(v)) for k, v in row.items() if k in Order.model_fields}).model_dump()).json()["return_probability"] for _, row in test.iterrows()]
    b = [c.post("/predict_unclean", json=Order(**{k: (str(v) if k != "past_returns" else int(v)) for k, v in row.items() if k in Order.model_fields}).model_dump()).json()["return_probability"] for _, row in test.iterrows()]
    t = pd.to_numeric(test["price"], errors="coerce").isna().mean(); print(f"300 test orders: price unreadable without cleaning in {t:.0%}; prediction changed by more than 0.05 in {np.mean(np.abs(np.array(a) - b) > .05):.0%}; no error, no warning")
