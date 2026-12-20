import json
from pathlib import Path


def read(name):
    return json.loads((Path(__file__).parents[1] / name).read_text())


def test_budget_constraints():
    rows = read("capacity.json")["rows"]
    assert len(rows) == 7
    for row in rows:
        assert row["validation"]["false_positive_rate"] <= row["budget"]
        assert row["test"]["true_positives"] + row["test"]["false_negatives"] == 77


def test_export_and_tracking_evidence():
    parity = read("parity.json")
    assert (
        parity["rows"] >= 1000
        and parity["max_error"] < 1e-6
        and parity["disagreements"] == 0
    )
    runs = read("tracking.json")["verified"]
    assert set(runs) == set(read("benchmark.json")["models"])
    for run in runs.values():
        assert (
            run["matching_report"]
            and run["status"] == "FINISHED"
            and run["metrics_checked"] == 10
        )
