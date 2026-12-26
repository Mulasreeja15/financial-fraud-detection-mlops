## GitHub Pages
After reviewing and merging this PR yourself, open Settings → Pages → Build and deployment → Source → GitHub Actions. Under Actions, run “Build and publish static demo” from main if it did not run automatically. The PR workflow builds and tests the subpath without deploying. No API keys or hosted backend are required.

URL: https://mulasreeja15.github.io/financial-fraud-detection-mlops/dashboard.html

The budget control replays the seven saved evaluations. Without a committed exported model, the synthetic feature control reconstructs the recorded model score from the corresponding precomputed TreeSHAP log-odds (including the base term); it is labeled recorded, not fresh inference. To enable exported-tree scoring, train on the checksum-verified dataset following the project README, run `python -m fraud.export_browser` and `python -m fraud.check_browser creditcard.csv`, then copy the trusted artifacts/browser.json into pages/models/browser.json on a review branch. Do not publish the dataset or joblib.

Run locally: install requirements and train, then run `python -m uvicorn fraud.api:app --host 127.0.0.1 --port 8000`. The API documentation is at http://127.0.0.1:8000/docs while the local server is running. GitHub Pages cannot run FastAPI.