"""Build contributions for the 51 synthetic slider positions only."""
import json
import math
from pathlib import Path
from .api import score, Transaction


def build():
    result = []
    for i in range(51):
        v = i/10
        row = {f"V{k}":0.0 for k in range(1,29)}
        row.update(Amount=125, V4=v, V10=-v, V12=-v, V14=-v, V17=-v)
        prediction = score(Transaction(features=row))
        values = prediction["shap_log_odds"]
        if abs(1/(1+math.exp(-sum(values.values()))) - prediction["score"]) > 1e-5:
            raise ValueError("Contributions do not reconstruct the model score")
        result.append(values)
    Path("contributions.json").write_text(json.dumps(result))


if __name__ == "__main__":
    build()
