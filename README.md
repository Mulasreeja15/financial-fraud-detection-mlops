# Financial Fraud Detection & MLOps

[Open the live fraud dashboard](https://sreeja-applied-ml.lustroustrout2049.chatgpt.site/) · Compare three models and move the feature slider to score a synthetic example in your browser.

How many alerts would an analyst investigate to find 61 fraudulent transactions? In the final time window, the selected XGBoost model generated **93 alerts**. Of those, 32 were false alarms. Another 16 frauds went undetected.

![Model comparison and drift dashboard on held-out transactions](review.jpg)

## Chronological backtest

The benchmark uses the [ULB credit card dataset distributed through TensorFlow](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data). The CSV contains 284,807 transactions with 492 fraud labels. The earlier IEEE-CIS loader remains separate. No raw transactions are included.

Split at 60% and 80% of distinct timestamps, keeping simultaneous transactions together. Training used 162,992 rows, validation used 61,675 and testing used 60,140. Time and labels were excluded from features. This split preserves rows as provided, including potential duplicates. It cannot guarantee separation by customer.

| Model | Validation AP | Test AP | Test precision | Recall | False alerts | Missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Logistic regression | .623 | .694 | 50.4% | 75.3% | 57 | 19 |
| XGBoost | .749 | .792 | 65.6% | 79.2% | 32 | 16 |
| LightGBM | .721 | .772 | 67.0% | 76.6% | 29 | 18 |

Average precision (AP) on validation selected XGBoost. Each model's threshold maximized validation recall at a false-positive rate of at most 0.1%. Thresholds were frozen for the last window. LightGBM produced three fewer false alerts at the cost of missing two more frauds. The short observation period and 77 test frauds limit generalization.

[Full results](benchmark.json) include ROC-AUC, confusion counts and population stability index per feature. PSI compares training quantile bins with the final window using half-count smoothing. It describes distribution shifts and cannot establish a decline in predictive performance.

## Run the local dashboard

Use Python 3.12 in a virtual environment. The dashboard reads the saved aggregate report even without training.

    pip install -r requirements.txt
    python -m uvicorn fraud.api:app --host 127.0.0.1 --port 8000

Open [the review dashboard](http://127.0.0.1:8000/) or [API documentation](http://127.0.0.1:8000/docs).

## Train and score

Download the CSV locally from the [TensorFlow mirror](https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv). The training script verifies its checksum. Run these commands in a separate terminal from the repository root.

    python -m fraud.train creditcard.csv
    python -m pytest -q

The original CPU run used scikit-learn 1.8.0, pandas 2.2.3, XGBoost CPU 3.4.1 and LightGBM 4.7.0. Add --mlflow to training for optional [MLflow](https://github.com/mlflow/mlflow) logging. The default benchmark uses local JSON and joblib.

POST /score accepts a features object with numeric V1 through V28 and Amount. Example using a fabricated feature vector for a connectivity test only.

    import requests
    features = {f"V{i}": 0.0 for i in range(1, 29)}
    features["Amount"] = 25.0
    print(requests.post("http://127.0.0.1:8000/score", json={"features": features}, timeout=15).json())

The response includes a review flag and, for XGBoost, TreeSHAP contributions in log-odds including the base term. The anonymized inputs cannot explain a customer's behavior. Only load a trusted artifact trained locally. Restart the service after retraining. This prototype does not authorize or block transactions.

## What does a tighter queue cost?

At a validation false-positive budget of 0.01%, the model caught 52 frauds and produced three false alerts on the test window. Increasing the budget to 0.1% found nine more frauds and generated 29 additional false alerts. Explore all [seven operating points](capacity.json) with the first slider. The synthetic example uses the original fixed threshold.

## Verify a run

Use the same tracking URI for training and audit. Node.js 18+ runs the JavaScript parity check. The public site runs the exported trees in the browser. FastAPI and MLflow run locally.

    python -m fraud.train creditcard.csv --mlflow
    python -m fraud.audit
    python -m fraud.capacity creditcard.csv
    python -m fraud.export_browser
    python -m fraud.check_browser creditcard.csv

The [MLflow audit](tracking.json) checked ten metrics per model, the dataset fingerprint, threshold and downloaded benchmark for three completed runs. The [browser comparison](parity.json) found zero decision differences in 1,000 sampled test rows with maximum absolute score difference below 0.00000006.

## Queue economics and stream monitoring

    python -m fraud.operations --review 5 --missed 250
    python -m fraud.operations --stream --window 10000 < events.jsonl > scores.jsonl 2> windows.log

The cost model charges $5 per review and $250 per missed fraud as illustrative assumptions. Selecting the lowest validation cost across seven budgets gives 93 test reviews and 16 misses, or $4,465 in modeled cost. Actual losses vary. The first tied minimum wins.

After training and regenerating capacity.json, supply one /score request per line. The process scores each transaction immediately. Standard error includes window summaries and any runtime diagnostics. A three-standard-error change from the validation alert rate prompts investigation. This heuristic can flag changes in traffic mix. Sparse counts, repeated tests and correlated events can make it unreliable. Incomplete windows are omitted. Confirm performance with delayed labels before replacing a model.

Build the API from the repo root and mount trusted local artifacts read-only.

    docker build -t fraud-review .
    docker run --rm -p 127.0.0.1:8000:8000 -v "${PWD}/artifacts:/app/artifacts:ro" fraud-review

## Replaying the decision path

Start a local Kafka broker on 127.0.0.1 port 9092. Create risk-input, risk-results and risk-invalid or enable local topic creation. Train the local model first. Run the bridge in one terminal, then pipe newline-delimited /score requests into the Kafka console producer in another.

    pip install kafka-python==3.0.13
    python -m fraud.queue
    kafka-console-producer.sh --bootstrap-server 127.0.0.1:9092 --topic risk-input < events.jsonl

The bridge waits for acknowledgement before committing the input offset. Consumers should deduplicate on the topic, partition and offset key because retries can repeat a result. A local Kafka 3.9.1 check sent a synthetic 125-unit transaction and an empty object. The first produced a score of 0.00010312 and the second produced a redacted validation error. The broker is for local development.

## Rebuild a candidate

    python -m fraud.retrain creditcard.csv
    python -m fraud.explain

The first command runs in a fresh candidate folder. It validates the dataset checksum, trains all three models, evaluates budgets, exports XGBoost and checks JavaScript parity. A different winning model stops export. Candidates more than 1e-8 below the reference validation average precision fail the review gate. The first hosted rerun differed by 3.5e-9. Both unrounded scores are recorded. Replaying the same dataset matched 0.74946. This tests reproducibility. Fresh labeled data would require a new reviewed checksum and evaluation split.

The candidate workflow also runs on changes to training, data, evaluation or retraining code. Only reports are uploaded. Promotion stays manual. The second command uses the current local model to regenerate the 51 synthetic TreeSHAP examples for the dashboard. Each row must reconstruct the model probability within 0.00001. These contributions describe anonymized features in log odds.
