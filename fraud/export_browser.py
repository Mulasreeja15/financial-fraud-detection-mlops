"""Export split rules and leaf margins only. Only this binary numeric model is supported."""

import json, joblib
from pathlib import Path


def export():
    b = joblib.load("artifacts/model-v1.joblib")
    if b["name"] != "xgboost":
        raise ValueError("Browser scorer requires XGBoost")
    raw = json.loads(b["model"].get_booster().save_raw(raw_format="json"))["learner"]
    if raw["objective"]["name"] != "binary:logistic":
        raise ValueError("Wrong objective")
    base = json.loads(raw["learner_model_param"]["base_score"])
    trees = []
    for t in raw["gradient_booster"]["model"]["trees"]:
        if any(t["split_type"]):
            raise ValueError("Categorical splits unsupported")
        trees.append(
            list(
                zip(
                    t["left_children"],
                    t["right_children"],
                    t["split_indices"],
                    t["split_conditions"],
                )
            )
        )
    result = dict(
        columns=b["columns"],
        base=base[0] if isinstance(base, list) else base,
        threshold=b["threshold"],
        trees=trees,
    )
    Path("artifacts/browser.json").write_text(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    export()
