# Financial Fraud Detection & MLOps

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
