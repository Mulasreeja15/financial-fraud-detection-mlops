"""Train in a fresh sandbox, leaving the currently served model untouched."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


AP_TOLERANCE = 1e-8


def eligible(candidate, reference):
    return candidate >= reference - AP_TOLERANCE


def run(dataset):
    root = Path(__file__).resolve().parents[1]
    dataset = str(Path(dataset).resolve())
    dest = root / "artifacts"
    dest.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="candidate-", dir=dest))
    shutil.copy(root / "score.js", work)
    env = dict(os.environ, PYTHONPATH=str(root), OMP_NUM_THREADS="2", OPENBLAS_NUM_THREADS="1")
    for name, args in [("train", [dataset]), ("capacity", [dataset]),
                       ("export_browser", []), ("check_browser", [dataset])]:
        subprocess.run([sys.executable, "-m", "fraud."+name, *args],
                       env=env, cwd=work, check=True)
    def metric(folder):
        report = json.loads((folder / "benchmark.json").read_text())
        return report["models"][report["selected"]]["validation_ap"]
    result = dict(candidate_ap=metric(work), reference_ap=metric(root),
                  absolute_tolerance=AP_TOLERANCE,
                  eligible_for_review=eligible(metric(work),metric(root)))
    (work / "gate.json").write_text(json.dumps(result, indent=2))
    print(work, result)
    if not result["eligible_for_review"]:
        raise SystemExit(1)


if __name__ == "__main__":
    run(sys.argv[1])
