from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel, Field

import mlflow.sklearn
import numpy as np

MODEL_PATH = "model"
ml = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    ml["model"] = mlflow.sklearn.load_model(MODEL_PATH)
    print(f"Modelo cargado desde la carpeta local: {MODEL_PATH}")
    yield
    ml.clear()

app = FastAPI(title = "Churn API", lifespan = lifespan)

class ChurnRequest(BaseModel):
    features: list[float] = Field(..., min_length = 8, max_length = 8)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict")
def predict(req: ChurnRequest):
    X = np.array(req.features).reshape(1, -1)

    return {"prediction": int(ml["model"].predict(X)[0]),
            "probability_churn": round(float(ml["model"].predict_proba(X)[0, 1]), 4)}