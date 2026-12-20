"""Serve a locally trained artifact. Never load an untrusted joblib file."""

from pathlib import Path
from functools import lru_cache
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict
import pandas as pd
import joblib, json

app = FastAPI(title="Transaction review", version="1.0")
root = Path(__file__).resolve().parents[1]


class Transaction(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, strict=True)
    features: dict[str, float]


@lru_cache
def bundle():
    path = root / "artifacts/model-v1.joblib"
    if not path.exists():
        raise HTTPException(503, "Train the model locally first")
    return joblib.load(path)


@app.get("/")
def dashboard():
    return FileResponse(root / "dashboard.html")


@app.get("/benchmark.json")
def metrics():
    return json.loads((root / "benchmark.json").read_text())


@app.post("/score")
def score(row: Transaction):
    b = bundle()
    if (
        set(row.features) != set(b["columns"])
        or row.features["Amount"] < 0
        or any(abs(v) > 1e12 for v in row.features.values())
    ):
        raise HTTPException(
            422,
            "Expected finite V1 through V28 and nonnegative Amount, magnitudes at most 1e12",
        )
    data = pd.DataFrame([row.features], columns=b["columns"])
    model = b["model"]
    risk = float(model.predict_proba(data)[0, 1])
    result = dict(
        model=b["name"],
        score=risk,
        threshold=b["threshold"],
        review=risk >= b["threshold"],
    )
    if b["name"] == "xgboost":
        import xgboost as xgb

        values = model.get_booster().predict(xgb.DMatrix(data), pred_contribs=True)[0]
        result["shap_log_odds"] = {
            k: float(v) for k, v in zip(b["columns"] + ["base"], values)
        }
    return result


@app.get("/{asset}")
def assets(asset: str):
    if asset == "browser.json":
        path = root / "artifacts" / asset
    elif asset in {"score.js", "controls.js", "capacity.json", "contributions.json"}:
        path = root / asset
    else:
        raise HTTPException(404)
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path)
