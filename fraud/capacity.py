"""Compare validation-selected thresholds for a fixed, already-selected model."""

from .train import load, features, select_threshold, evaluate
import joblib, sys, json
from pathlib import Path


def run(path):
    _, val, test = load(path)
    bundle = joblib.load("artifacts/model-v1.joblib")
    model = bundle["model"]
    v, t = [model.predict_proba(features(d))[:, 1] for d in (val, test)]
    rows = []
    for budget in [0.0001, 0.00025, 0.0005, 0.001, 0.002, 0.005, 0.01]:
        threshold = select_threshold(val.isFraud, v, budget)
        rows.append(
            dict(
                budget=budget,
                threshold=threshold,
                validation=evaluate(val.isFraud, v, threshold),
                test=evaluate(test.isFraud, t, threshold),
            )
        )
    Path("capacity.json").write_text(
        json.dumps(dict(model=bundle["name"], rows=rows), indent=2, allow_nan=False)
    )


if __name__ == "__main__":
    run(sys.argv[1])
