# House Price Prediction: Reproducible Experiments with MLflow and DVC

An end-to-end machine learning experiment on the [Kaggle House Price dataset](https://www.kaggle.com/datasets/shree1992/housedata) (4600 houses in the Seattle area), built to show how ML work can be **reproduced**, **tracked** and **versioned**:

- **DVC** versions the dataset separately from Git and runs the pipeline: `prepare → train → evaluate`.
- **MLflow** tracks every training run (parameters, metrics, model, plot, Git commit, data fingerprint) and holds the best model in its Model Registry.
- **Reproducibility:** one seed for every random step, all settings in `config/params.yaml`, pinned package versions, and a test that re-runs an experiment and checks that the results are identical.

## Results

Best model: **Gradient Boosting** (200 trees, learning rate 0.1, max depth 3), trained on log(price), on **data version 2** (location encoded by zip code). Test set: 909 houses.

| Metric | Value |
|---|---|
| MAE | $98,852 |
| RMSE | $165,370 |
| R² | 0.7531 |

Model comparison (data version 1, location encoded by city):

| Model | Settings | MAE | RMSE | R² |
|---|---|---|---|---|
| Random Forest | 100 trees, max depth 10 | $115,751 | $185,183 | 0.6904 |
| Random Forest | 300 trees, no depth limit | $108,226 | $178,548 | 0.7122 |
| **Gradient Boosting** | **200 trees, lr 0.1, depth 3** | $104,242 | **$174,231** | **0.7259** |
| Gradient Boosting | 500 trees, lr 0.05, depth 4 | **$101,948** | $176,470 | 0.7188 |
| Linear Regression | log(price) target | $138,848 | $1,017,964 | −8.3555 |
| Linear Regression | price target | $122,416 | $186,431 | 0.6862 |

Data versions (best model):

| | Version 1 (`city`, 44 columns) | Version 2 (`statezip`, 77 columns) |
|---|---|---|
| MAE | $104,242 | **$98,852** |
| RMSE | $174,231 | **$165,370** |
| R² | 0.7259 | **0.7531** |

Why Linear Regression with a log target fails: one test house (13,540 sqft) is larger than any training house, and a straight line in log(price) grows exponentially in dollars, so it predicted $32.5M for a $2.28M house. Details, the data problems found during exploration, and every design decision are in [`report_notes.md`](report_notes.md) and [`reports/data_exploration.md`](reports/data_exploration.md).

![MLflow Model Registry](reports/mlflow_registry.png)

## Project structure

```
Reproducible_ml_project/
├── config/params.yaml          all settings: seed, preprocessing, model, MLflow
├── data/
│   ├── raw/data.csv            original Kaggle file (tracked by DVC, not Git)
│   ├── raw/data.csv.dvc        DVC pointer file with the data's md5 (in Git)
│   └── processed/              train.csv / test.csv (pipeline output, DVC)
├── src/
│   ├── explore.py              data exploration (prints findings, saves a plot)
│   ├── data_preprocessing.py   cleaning, feature engineering, train/test split
│   ├── train.py                trains the model, logs the run to MLflow
│   ├── evaluate.py             MAE, MSE, RMSE, R², plot; adds them to the same MLflow run
│   └── load_registered_model.py  loads the best model from the MLflow registry
├── tests/test_reproducibility.py
├── models/                     model.pkl, run_id.txt (pipeline output, DVC)
├── reports/                    metrics.json, plots, exploration report, screenshots
├── dvc.yaml / dvc.lock         pipeline definition / exact versions of every input and output
├── main.py                     runs the whole pipeline (dvc repro) and prints the results
├── requirements.txt            pinned package versions
└── report_notes.md             decisions, problems and results log
```

**What is stored where:**

| Git | DVC | Ignored (recreated by running) |
|---|---|---|
| code, `params.yaml`, `dvc.yaml`, `dvc.lock`, `*.dvc` pointer files, `metrics.json`, plots | raw data, processed data, model | `.venv/`, `mlflow.db`, `mlruns/` |

## Setup

Requires **Python 3.12** and Git. Tested on macOS (Apple Silicon); the commands are the same on Linux.

```bash
git clone <this-repo-url>
cd <repo>/project_1_cellula_mlops/Reproducible_ml_project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

All commands below are run from `Reproducible_ml_project/` with the virtual environment active.

## Get the data

The dataset is not in Git. The author's DVC remote is a local folder, so download the original file from Kaggle (no account needed):

```bash
curl -L -o data/raw/housedata.zip https://www.kaggle.com/api/v1/datasets/download/shree1992/housedata
unzip -o data/raw/housedata.zip data.csv -d data/raw
rm data/raw/housedata.zip
```

Alternatively, download the zip from the Kaggle page in a browser and put `data.csv` in `data/raw/`. Use only `data.csv` from the zip (`output.csv` differs in two rows).

Check that it is the exact same file the project was built with:

```bash
md5 -q data/raw/data.csv      # macOS; on Linux: md5sum data/raw/data.csv
```

Expected: `9cb2bcd4e66b982c4e6664e6eea1ab41` (the same value as in `data/raw/data.csv.dvc`).

## Run the pipeline

```bash
python main.py
```

or directly `dvc repro`. Expected output at the end: `mae: 98,852`, `rmse: 165,370`, `r2: 0.7531`.

DVC only re-runs stages whose inputs changed: running it again prints `Data and pipelines are up to date.` After a fresh run, `dvc.lock` shows one change: the fingerprint of `models/run_id.txt`, because every run gets a new MLflow run ID. The data and model fingerprints stay the same.

## View the experiments in MLflow

```bash
mlflow ui --port 5001
```

Open http://127.0.0.1:5001, select **Model training** (top left), then the experiment **house-price-prediction**.

On macOS, use `--port 5001`: MLflow's default port 5000 is taken by AirPlay Receiver.

Each run stores its parameters, the four metrics, the model, the predicted-vs-actual plot, and these tags for traceability:

| Tag | Meaning |
|---|---|
| `git_commit` | the code version |
| `git_dirty` | `True` if `src/` had uncommitted changes |
| `raw_data_md5` | the raw data version (same value as in `data/raw/data.csv.dvc`) |
| `train_data_md5` | the processed training data version (same value as in `dvc.lock`) |

To register the model of the latest run and load it by name:

```bash
python -c "import mlflow; mlflow.set_tracking_uri('sqlite:///mlflow.db'); mlflow.register_model('runs:/' + open('models/run_id.txt').read().strip() + '/model', 'house_price_model')"
python src/load_registered_model.py
```

MLflow 3 stores run information in `mlflow.db` (SQLite) and files (models, plots) in `mlruns/`. Neither is in Git: running the pipeline recreates them.

## Run more experiments

Change settings without editing the file, with `dvc exp run`. The `config/params.yaml:` prefix is needed because the params file is in `config/`:

```bash
dvc exp run -S config/params.yaml:train.model=random_forest
dvc exp run -S config/params.yaml:train.model=linear_regression -S config/params.yaml:train.log_target=false
dvc exp show --no-pager --drop '.*' --keep 'Experiment|r2|mae|rmse|train.model'
```

Each experiment is also logged as an MLflow run. Apply the best one with `dvc exp apply <name>`.

## Data versions

Two versions are tagged in Git:

| Tag | Setting | Processed `train.csv` md5 |
|---|---|---|
| `data-v1` | `location_column: city` | `5fa433d841b641e0a190c7d676219ad8` |
| `data-v2` | `location_column: statezip` (current) | `1069908a367405ec2aa803f5d18d34f4` |

Compare the current version with the previous commit:

```bash
dvc params diff
dvc metrics diff
```

Go back to version 1 and return (always run `dvc checkout` right after `git checkout`):

```bash
git checkout data-v1
dvc checkout
md5 -q data/processed/train.csv     # 5fa433d841b641e0a190c7d676219ad8
dvc metrics show                    # r2 0.72594

git checkout main
dvc checkout
```

In a fresh clone, `dvc checkout` warns about **missing files**: DVC can only restore files that were already produced on that machine (and `models/run_id.txt` is unique to each MLflow run, so it never matches). Run `dvc repro` after `dvc checkout` to rebuild that version; the processed data comes out with exactly the md5 shown above.

## Reproducibility test

```bash
pytest
```

The test re-runs the experiment from `params.yaml` in memory and checks that:

1. preprocessing produces `train.csv` and `test.csv` with **exactly the md5 recorded in `dvc.lock`**, and
2. re-training the model gives **exactly the metrics saved in `reports/metrics.json`**.

It writes nothing to the project and logs nothing to MLflow.

To reproduce the **old** experiment (data version 1) with today's test, restore that version's settings, lock file and reports, then switch back:

```bash
git checkout data-v1 -- config dvc.lock reports
dvc checkout
pytest                                # 2 passed (version 1 reproduced)

git checkout main -- config dvc.lock reports
dvc checkout
```

In a fresh clone, run `dvc repro` after the first `dvc checkout` (see the note in [Data versions](#data-versions)).

## Reproducibility measures

- **Seed:** `seed: 42` in `params.yaml`, used for the train/test split and every model.
- **Configuration:** every setting lives in `config/params.yaml`; DVC tracks which stage uses which setting.
- **Dependencies:** exact versions in `requirements.txt` (Python 3.12).
- **Data:** the raw data is identified by its md5; DVC records the md5 of every input and output in `dvc.lock`.
- **Traceability:** every MLflow run records the Git commit and the data fingerprints.
