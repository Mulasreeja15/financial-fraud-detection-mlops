"""Read back the latest complete set of MLflow metrics and artifacts."""

import json, math
from pathlib import Path
import mlflow
from mlflow.tracking import MlflowClient


def verify():
    expected = json.loads(Path("benchmark.json").read_text())
    client = MlflowClient()
    exp = client.get_experiment_by_name("temporal-card-risk")
    if not exp:
        raise ValueError("Run the trainer with --mlflow first")
    runs = client.search_runs(
        [exp.experiment_id], order_by=["attributes.start_time DESC"], max_results=3
    )
    report = {}
    for run in runs:
        name = run.data.params["name"]
        assert run.info.status == "FINISHED" and name not in report
        row = expected["models"][name]
        assert run.data.params["dataset"] == expected["sha256"]
        assert math.isclose(float(run.data.params["threshold"]), row["threshold"])
        metrics = dict(validation_ap=row["validation_ap"], **row["test"])
        assert all(math.isclose(run.data.metrics[k], v) for k, v in metrics.items())
        artifact = Path(client.download_artifacts(run.info.run_id, "benchmark.json"))
        assert json.loads(artifact.read_text()) == expected
        report[name] = dict(
            metrics_checked=len(metrics), status=run.info.status, matching_report=True
        )
    assert set(report) == set(expected["models"])
    Path("tracking.json").write_text(
        json.dumps(dict(mlflow=mlflow.__version__, verified=report), indent=2)
    )


if __name__ == "__main__":
    verify()
