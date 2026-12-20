"""Evaluate a queue policy and monitor fixed windows of scored events."""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def alerts(stats):
    return stats["true_positives"] + stats["false_positives"]


def choose(rows, review=5, missed=250):
    if not all(math.isfinite(v) and v >= 0 for v in (review, missed)):
        raise ValueError("Expected finite nonnegative costs")

    def cost(stats):
        return review * alerts(stats) + missed * stats["false_negatives"]

    best = min(rows, key=lambda row: cost(row["validation"]))
    return dict(budget=best["budget"], threshold=best["threshold"],
                validation_cost=cost(best["validation"]), test_cost=cost(best["test"]),
                test_alerts=alerts(best["test"]), test_missed=best["test"]["false_negatives"])


def monitor(events, reference, size=1000):
    """Two-sided score test for a change in the fraction routed to review."""
    if size < 100:
        raise ValueError("Window must contain at least 100 events")
    base = reference["validation"]
    n = alerts(base) + base["true_negatives"] + base["false_negatives"]
    count = 0
    for i, score in enumerate(events, 1):
        if type(score) not in (float, int) or not 0 <= score <= 1:
            raise ValueError("Invalid score")
        count += score >= reference["threshold"]
        if i % size:
            continue
        p = (count + alerts(base)) / (size + n)
        se = math.sqrt(p * (1-p) * (1/size + 1/n))
        z = (count/size - alerts(base)/n) / se if se else 0
        yield dict(end=i, alerts=count, rate=count/size, baseline=alerts(base)/n,
                   z=round(z, 3), investigate=abs(z) >= 3,
                   sparse=min(p, 1-p)*size < 5)
        count = 0


def stream():
    from .api import Transaction, score
    for line in sys.stdin:
        result = score(Transaction.model_validate_json(line))
        print(json.dumps(result), flush=True)
        yield result["score"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stream", action="store_true")
    parser.add_argument("--review", type=float, default=5)
    parser.add_argument("--missed", type=float, default=250)
    parser.add_argument("--window", type=int, default=10000)
    args = parser.parse_args()
    data = json.loads((ROOT / "capacity.json").read_text())
    if args.stream:
        from .api import bundle
        model = bundle()
        if model["name"] != data["model"]:
            raise ValueError("Rebuild capacity.json for this model")
        ref = next(row for row in data["rows"] if row["budget"] == .001)
        if ref["threshold"] != model["threshold"]:
            raise ValueError("Model threshold changed")
        for window in monitor(stream(), ref, args.window):
            print(json.dumps(window), file=sys.stderr, flush=True)
    else:
        print(json.dumps(choose(data["rows"], args.review, args.missed), indent=2))
