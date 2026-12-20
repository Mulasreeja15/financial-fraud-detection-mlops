# Financial Fraud Detection & MLOps

An experimental transaction-risk scoring system with reproducible model evaluation and production-style monitoring.

**Status:** Development initialized. No trained models, benchmark results or deployed service yet.

## Architecture (planned)

Transaction data → schema validation → chronological split → preprocessing → model comparison → validation threshold selection → held-out evaluation → model artifact → FastAPI scoring → monitoring.

## Evaluation protocol

- Use the IEEE-CIS Fraud Detection dataset subject to its access and usage terms. Do not redistribute raw data.
- Split chronologically by TransactionDT before fitting preprocessing; keep the final test partition untouched during tuning.
- Compare logistic regression, XGBoost and LightGBM using average precision, ROC-AUC, precision, recall and false-positive rate.
- Select the operating threshold on validation data only, reporting the chosen false-positive budget and achieved recall.
- Record data provenance, random seeds, dependency versions and experiment parameters. Report only measured results.
- Monitor feature drift separately from delayed-label performance; drift alone does not establish model degradation.

## Planned deliverables

- Reproducible training CLI and MLflow experiment tracking
- Versioned inference artifact and validated FastAPI endpoint
- SHAP explanations, monitoring report and reviewer dashboard
- Automated tests, Docker packaging and CI

## References

- [IEEE-CIS Fraud Detection](https://www.kaggle.com/c/ieee-fraud-detection)
- [MLflow](https://github.com/mlflow/mlflow)
- [Evidently](https://github.com/evidentlyai/evidently)

This is a portfolio research prototype, not a production banking or automated financial decision system.
