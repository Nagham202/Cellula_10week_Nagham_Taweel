import hashlib
import os
import subprocess

import joblib
import mlflow
import numpy as np
import pandas as pd
import yaml
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression

PARAMS_PATH = "config/params.yaml"
TRAIN_PATH = "data/processed/train.csv"
RAW_DVC_FILE = "data/raw/data.csv.dvc"
MODEL_PATH = "models/model.pkl"
RUN_ID_PATH = "models/run_id.txt"


def load_params():
    with open(PARAMS_PATH) as f:
        return yaml.safe_load(f)


def build_model(model_name, model_params, seed, log_target):
    if model_name == "linear_regression":
        model = LinearRegression()
    elif model_name == "random_forest":
        model = RandomForestRegressor(**model_params, random_state=seed)
    elif model_name == "gradient_boosting":
        model = GradientBoostingRegressor(**model_params, random_state=seed)
    else:
        raise ValueError(f"Unknown model: {model_name}")

    if log_target:
        # learns log(price) but still predicts in dollars
        model = TransformedTargetRegressor(regressor=model, func=np.log, inverse_func=np.exp)
    return model


def make_run_name(model_name, model_params, log_target):
    parts = [model_name] + [f"{key}={value}" for key, value in model_params.items()]
    parts.append("log_target" if log_target else "price_target")
    return " ".join(parts)


def get_git_info():
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    # only code changes matter here, params and data are logged separately
    changes = subprocess.run(["git", "status", "--porcelain", "src"], capture_output=True, text=True).stdout
    return commit, bool(changes.strip())


def file_md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def get_raw_data_md5():
    with open(RAW_DVC_FILE) as f:
        return yaml.safe_load(f)["outs"][0]["md5"]


def main():
    params = load_params()
    train_params = params["train"]
    model_name = train_params["model"]
    model_params = train_params.get(model_name, {})
    log_target = train_params["log_target"]

    train = pd.read_csv(TRAIN_PATH)
    X_train = train.drop(columns=["price"])
    y_train = train["price"]

    model = build_model(model_name, model_params, params["seed"], log_target)
    model.fit(X_train, y_train)

    os.makedirs("models", exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    mlflow.set_tracking_uri(params["mlflow"]["tracking_uri"])
    mlflow.set_experiment(params["mlflow"]["experiment_name"])

    git_commit, git_dirty = get_git_info()
    with mlflow.start_run(run_name=make_run_name(model_name, model_params, log_target)) as run:
        mlflow.log_params({"model": model_name, "log_target": log_target, "seed": params["seed"]})
        mlflow.log_params(model_params)
        mlflow.log_params({f"prepare.{key}": value for key, value in params["prepare"].items()})
        mlflow.set_tags({
            "git_commit": git_commit,
            "git_dirty": git_dirty,
            "raw_data_md5": get_raw_data_md5(),
            "train_data_md5": file_md5(TRAIN_PATH),
        })
        mlflow.sklearn.log_model(
            model,
            name="model",
            input_example=X_train.head(3).astype(float),
            # MLflow needs this to save tree models
            skops_trusted_types=["sklearn.tree._tree.Tree"],
        )

        with open(RUN_ID_PATH, "w") as f:
            f.write(run.info.run_id)

    print(f"Trained {model_name}, MLflow run id: {run.info.run_id}")


if __name__ == "__main__":
    main()
