"""Compare browser scores with the fitted estimator without exporting rows."""

import json, joblib, subprocess, sys
import numpy as np
from pathlib import Path
from .train import load, features


def run(path):
    b = joblib.load("artifacts/model-v1.joblib")
    test = features(load(path)[2])
    sample = test.sample(n=1000, random_state=42)
    code = """const score=require('./score.js'), model=require('./artifacts/browser.json')
 const rows=JSON.parse(require('fs').readFileSync(0,'utf8'))
 console.log(JSON.stringify(rows.map(row=>score(model,row))))"""
    js = np.array(
        json.loads(
            subprocess.check_output(
                ["node", "-e", code],
                input=json.dumps(sample.to_dict("records")).encode(),
            )
        )
    )
    py = b["model"].predict_proba(sample)[:, 1]
    err = float(np.max(abs(js - py)))
    different = int(np.sum((js >= b["threshold"]) != (py >= b["threshold"])))
    assert err < 1e-5 and not different
    Path("parity.json").write_text(
        json.dumps(dict(rows=len(js), max_error=err, disagreements=different), indent=2)
    )


if __name__ == "__main__":
    run(sys.argv[1])
