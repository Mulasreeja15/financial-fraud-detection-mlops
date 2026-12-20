from fastapi.testclient import TestClient
from fraud.api import app, root
import pytest, math

client = TestClient(app)


def test_report():
    r = client.get("/benchmark.json").json()
    assert r["selected"] == max(
        r["models"], key=lambda k: r["models"][k]["validation_ap"]
    )
    for m in r["models"].values():
        a = m["test"]
        assert a["true_positives"] + a["false_negatives"] == r["splits"][2]["fraud"]
    assert client.get("/").status_code == 200


@pytest.mark.skipif(
    not (root / "artifacts/model-v1.joblib").exists(), reason="Train locally first"
)
def test_live():
    row = {f"V{i}": 0.0 for i in range(1, 29)}
    assert client.post("/score", json={"features": row}).status_code == 422
    row["Amount"] = 25.0
    r = client.post("/score", json={"features": row}).json()
    assert r["review"] == (r["score"] >= r["threshold"])
    if r["model"] == "xgboost":
        assert math.isclose(
            1 / (1 + math.exp(-sum(r["shap_log_odds"].values()))),
            r["score"],
            rel_tol=0.0001,
        )
