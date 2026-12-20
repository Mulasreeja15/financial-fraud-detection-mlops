"""Chronological credit-card benchmark with validation-only model selection."""

from pathlib import Path
import sys, hashlib, json, joblib
import pandas as pd, numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from lightgbm import LGBMClassifier
from xgboost import XGBClassifier
from .data import chronological_split, features
from .evaluation import evaluate, select_threshold

SHA = "76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89"


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected dataset. See README for source.")
    data = pd.read_csv(path).rename(
        columns={"Time": "TransactionDT", "Class": "isFraud"}
    )
    if not np.isfinite(data.to_numpy()).all() or not data.isFraud.isin([0, 1]).all():
        raise ValueError("Invalid features or labels")
    return chronological_split(data)


def drift(a, b):
    bins = np.unique(np.quantile(a, np.linspace(0, 1, 11))[1:-1])

    def proportions(col):
        h = np.histogram(col, [-np.inf, *bins, np.inf])[0] + 0.5
        return h / h.sum()

    p, q = proportions(a), proportions(b)
    return float(sum((p - q) * np.log(p / q)))


def train(path):
    train, val, test = load(path)
    x, y = features(train), train.isFraud
    settings = dict(
        n_estimators=160, learning_rate=0.06, max_depth=5, random_state=42, n_jobs=3
    )
    models = {
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=500)),
        "xgboost": XGBClassifier(**settings, tree_method="hist", eval_metric="aucpr"),
        "lightgbm": LGBMClassifier(
            **settings, num_leaves=24, verbosity=-1, reg_lambda=2
        ),
    }
    splits = [
        dict(
            rows=len(d),
            fraud=int(d.isFraud.sum()),
            first=int(d.TransactionDT.min()),
            last=int(d.TransactionDT.max()),
        )
        for d in [train, val, test]
    ]
    report = dict(sha256=SHA, splits=splits, models={})
    for name, model in models.items():
        model.fit(x, y)
        scores = model.predict_proba(features(val))[:, 1]
        threshold = select_threshold(val.isFraud, scores, 0.001)
        report["models"][name] = dict(
            validation_ap=float(average_precision_score(val.isFraud, scores)),
            threshold=threshold,
        )
        print(name, report["models"][name], flush=True)
    winner = max(models, key=lambda k: report["models"][k]["validation_ap"])
    report["selected"] = winner
    for name, model in models.items():
        row = report["models"][name]
        row["test"] = evaluate(
            test.isFraud, model.predict_proba(features(test))[:, 1], row["threshold"]
        )
    report["feature_psi"] = {c: drift(x[c], test[c]) for c in x.columns}
    Path("artifacts").mkdir(exist_ok=True)
    joblib.dump(
        dict(
            model=models[winner],
            name=winner,
            threshold=report["models"][winner]["threshold"],
            columns=list(x.columns),
            dataset=SHA,
        ),
        "artifacts/model-v1.joblib",
    )
    Path("benchmark.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    if "--mlflow" in sys.argv:
        import mlflow

        mlflow.set_experiment("temporal-card-risk")
        for name, row in report["models"].items():
            with mlflow.start_run(run_name=name):
                mlflow.log_params(
                    dict(
                        name=name,
                        dataset=SHA,
                        seed=42,
                        budget=0.001,
                        threshold=row["threshold"],
                    )
                )
                mlflow.log_metrics(
                    dict(validation_ap=row["validation_ap"], **row["test"])
                )
                mlflow.log_artifact("benchmark.json")


if __name__ == "__main__":
    train(sys.argv[1])
