import json
import os

import joblib
import matplotlib.pyplot as plt
import mlflow
import numpy as np
import pandas as pd
import yaml
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

PARAMS_PATH = "config/params.yaml"
TEST_PATH = "data/processed/test.csv"
MODEL_PATH = "models/model.pkl"
RUN_ID_PATH = "models/run_id.txt"
METRICS_PATH = "reports/metrics.json"
PLOT_PATH = "reports/predicted_vs_actual.png"


def load_params():
    with open(PARAMS_PATH) as f:
        return yaml.safe_load(f)


def compute_metrics(y_true, y_pred):
    mse = mean_squared_error(y_true, y_pred)
    return {
        "mae": mean_absolute_error(y_true, y_pred),
        "mse": mse,
        "rmse": float(np.sqrt(mse)),
        "r2": r2_score(y_true, y_pred),
    }


def save_plot(y_true, y_pred):
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(y_true, y_pred, alpha=0.4, s=10)
    lowest, highest = y_true.min(), y_true.max()
    ax.plot([lowest, highest], [lowest, highest], color="red", linestyle="--")
    ax.set_xlabel("Actual price ($)")
    ax.set_ylabel("Predicted price ($)")
    ax.set_title("Predicted vs actual price (test set)")
    fig.tight_layout()
    fig.savefig(PLOT_PATH)
    plt.close(fig)


def main():
    params = load_params()

    test = pd.read_csv(TEST_PATH)
    X_test = test.drop(columns=["price"])
    y_test = test["price"]

    model = joblib.load(MODEL_PATH)
    y_pred = model.predict(X_test)
    metrics = compute_metrics(y_test, y_pred)

    os.makedirs("reports", exist_ok=True)
    with open(METRICS_PATH, "w") as f:
        json.dump(metrics, f, indent=2)
    save_plot(y_test, y_pred)

    with open(RUN_ID_PATH) as f:
        run_id = f.read().strip()

    mlflow.set_tracking_uri(params["mlflow"]["tracking_uri"])
    with mlflow.start_run(run_id=run_id):
        mlflow.log_metrics(metrics)
        mlflow.log_artifact(PLOT_PATH)
        mlflow.log_artifact(METRICS_PATH)

    for name, value in metrics.items():
        print(f"{name}: {value:,.4f}" if name == "r2" else f"{name}: {value:,.0f}")


if __name__ == "__main__":
    main()
