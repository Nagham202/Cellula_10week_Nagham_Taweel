# Report Notes: Reproducible ML Project (Week 9)

## Decisions

| # | Decision | Why |
|---|----------|-----|
| 1 | One Git repo for the whole week folder (`Cellula_9week_Nagham_Taweel/`), DVC initialized only inside `Reproducible_ml_project/` (`dvc init --subdir`) | The submission is one folder pushed to one GitHub repo. DVC supports subfolders. Rule: run `dvc` commands from inside `Reproducible_ml_project/`. |
| 2 | Folder layout: `Cellula_9week_Nagham_Taweel/project_1_cellula_mlops/{Linux_commands, Linux_research, Reproducible_ml_project}` | Follows the PDF's submission names exactly and matches my weekly repo naming. |
| 3 | Track the raw dataset with DVC right after downloading it (Step 1d), not later | The CSV is versioned from the start and can't be committed to Git by accident. |
| 4 | Virtual environment `.venv/` inside `Reproducible_ml_project/` | Only this project needs Python packages. |
| 5 | Linux assignments submitted as clean `.sh` scripts (one per assignment) in `Linux_commands/` | The mentor said shell scripts with the commands used are fine. Clean scripts are easier to read than a raw history dump. |
| 6 | `requirements.txt` pins only the 8 packages we import or run directly, with exact `==` versions | Short and readable. A full `pip freeze` would be 156 lines because MLflow and DVC pull in many sub-packages. Exact pins on the main libraries (especially scikit-learn) are what matter for getting the same results. |
| 7 | `params.yaml` in `config/` (as in the PDF), not the project root | Matches the PDF structure. DVC finds it when `dvc.yaml` names the file (`params: - config/params.yaml: ...`). |
| 8 | Remove rows with price 0, 0 bedrooms/bathrooms, or price per sqft outside 50–2000 | Removes only clear errors (e.g. $26.6M for 1180 sqft, $84k for 2630 sqft in Yarrow Point). Real expensive houses stay. Removing the top 1% of prices would drop real houses. |
| 9 | Replace `yr_renovated` with `was_renovated` (1 if renovated after built) | Fixes the "0 = never" problem and the 195 typo years in one step. No "house age" column: every sale is in 2014, so age is just `yr_built` flipped. |
| 10 | One-hot encode `city` (44 columns) for version 1; drop `statezip`, `date`, `street`, `country` | Simpler and easy to explain. Switching to `statezip` is planned as data version 2. |
| 11 | Train/test split (80/20, seed 42) done in preprocessing | Every training run and evaluation uses exactly the same test houses, so the runs are comparable. |
| 12 | MLflow backend: SQLite (`mlflow.db`) + `mlruns/` for files, instead of the folder-only `mlruns/` in the PDF | MLflow 3.18 refuses the folder-only store by default ("maintenance mode"). SQLite is the new default, needs no server, and supports the model registry. `mlruns/` still holds the saved models and plots. |
| 13 | `mlflow.db` and `mlruns/` are ignored by Git; MLflow UI screenshots go in `reports/` | They're generated output and grow with every run (each Random Forest model is several MB). Reproducibility means the runs can be recreated. |
| 14 | `log_target: true` setting, using sklearn's `TransformedTargetRegressor` | The model learns log(price) (skew 0.33 instead of 25), but `predict()` returns dollars, so the metrics are in dollars and `evaluate.py` doesn't need to know. A run with `false` shows whether the log helps. |
| 15 | Models: Linear Regression, Random Forest, Gradient Boosting (2 settings each = 6 runs), all with seed 42 | A simple baseline, plus two tree models that usually do well on tables. |
| 16 | No feature scaling | Trees split one column at a time, so scale doesn't matter. Plain Linear Regression gives the same predictions with or without scaling. |
| 17 | `train.py` starts the MLflow run and saves its ID to `models/run_id.txt`; `evaluate.py` reopens the same run to add metrics and the plot | Keeps the PDF's train/evaluate split (two DVC stages) while each experiment stays one MLflow run. |
| 18 | Each run logs tags `git_commit`, `git_dirty`, `raw_data_md5` and `train_data_md5` | Any result can be traced back to the exact code and data version. `git_dirty = True` warns that the code had uncommitted changes. |
| 19 | DVC pipeline `dvc.yaml` with 3 stages: prepare → train → evaluate. Each stage lists only the params it uses (`prepare` gets `seed` + `prepare`, `train` gets `seed` + `train`) | DVC re-runs a stage only when its own deps or params change. Changing a model setting skips `prepare`. |
| 20 | `metrics.json` and the plot use `cache: false` (stored in Git); data and models are stored by DVC | Metrics are tiny and useful to see in Git/GitHub and to compare across commits with `dvc metrics diff`. Data and models are large, so DVC keeps them. |
| 21 | Local DVC remote in a folder **outside** the repo (`~/dvc_storage/cellula_week9`) | Acts like separate storage (as a cloud bucket would) without needing an account. Outside the repo, so Git never sees it. The mentor gets the data from Kaggle and recreates everything with `dvc repro`. |
| 22 | `git_dirty` tag only checks `src/` | During `dvc exp run`, `params.yaml` and `dvc.lock` are always modified, so checking everything would mark every run dirty. Params are already logged as MLflow params and data by md5, so uncommitted *code* is the case to warn about. |
| 23 | Best model: **Gradient Boosting (200 trees, learning rate 0.1, depth 3, log target)**, registered in MLflow as `house_price_model` | Best R² (0.7259) and RMSE ($174,231). Run 4 had a slightly better MAE ($101,948) but worse RMSE, meaning more large errors; run 3 is also simpler and faster (200 vs 500 trees). |
| 24 | Final data version: **version 2** (`location_column: statezip`); its model is registered as `house_price_model` **version 2** | Better on every metric for the chosen model (R² 0.7259 → 0.7531, MAE $104,242 → $98,852). Zip codes separate cheap and expensive neighborhoods inside the same city. Version 1 stays available through the `data-v1` tag and registry version 1. |
| 25 | Reproducibility test re-computes the experiment in memory and compares with the saved results (`dvc.lock` md5s, `metrics.json`), instead of re-running `dvc repro --force` | Doesn't create MLflow runs or modify any tracked file; works on any data version. |
| 26 | `main.py` runs `dvc repro` and prints the metrics | One entry point while DVC stays the only orchestrator, so `dvc.lock` always matches the outputs. Calling the scripts directly would bypass DVC. |

## Steps log

### Step 1a: Folders, Git, venv
- Created the folder structure, ran `git init -b main` in the week folder, created `.venv` with Python 3.12.9.
- `.gitignore` ignores `.venv/`, `.DS_Store` (macOS only) and `__pycache__/`.

### Step 1b: requirements.txt
- Installed pandas 3.1.1, numpy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2, pyyaml 6.0.4, mlflow 3.18.0, dvc 3.67.1, pytest 9.2.0.
- Checked that `pip install -r requirements.txt`, all imports, `dvc --version` and `mlflow --version` work.

### Step 1c: Download the dataset
- The Kaggle zip contains 3 files: `data.csv`, `output.csv`, `data.dat` (the same houses in JSON format).
- `data.csv` and `output.csv` are almost identical but differ in 2 rows (lines 4339–4340), where `output.csv` has different `sqft_living` values. In `data.csv`, `sqft_living = sqft_above + sqft_basement` holds for those rows (2700 = 1280 + 1420, 590 = 590 + 0), so `data.csv` is the consistent one. **We use only `data.csv`.**
- `data.csv` has 4600 houses + 1 header row, 18 columns.
- Download method: `curl` from Kaggle's public download URL. No account or API token needed, and `curl` + `unzip` come with macOS.

### Step 1d: DVC tracks the raw data
- `dvc init --subdir` (needed because the Git repo starts two folders higher), then `dvc add data/raw/data.csv`.
- The ticket `data/raw/data.csv.dvc` stores md5 `9cb2bcd4e66b982c4e6664e6eea1ab41`, size 526795. DVC wrote `/data.csv` into `data/raw/.gitignore`.

### Step 2: Data exploration
- Script `src/explore.py`; full findings in `reports/data_exploration.md`; plot `reports/price_distribution.png`.
- Key findings: no missing values or duplicates; 49 houses with price 0; 2 extreme price outliers ($26.6M for 1180 sqft, $12.9M for 2190 sqft); 2 houses with 0 bedrooms and 0 bathrooms; 195 houses "renovated before built"; `country` has 1 value, `street` is almost unique, `date` covers only 70 days; `sqft_living = sqft_above + sqft_basement` always; price skew 25.0 vs log(price) skew 0.33.
- Decision: exploration as a script + a written report (not a notebook), so there's nothing new to install and the findings are a document the mentor can read.

### Step 3: params.yaml + data_preprocessing.py
- `config/params.yaml` holds the seed and the `prepare` settings; `src/data_preprocessing.py` reads them.
- Result (version 1): removed 56 bad rows (49 price 0 + 2 zero rooms + 5 price-per-sqft outliers), 4544 left; 3635 train / 909 test rows; 57 columns = `price` + 12 house features (including `was_renovated`) + 44 `city_...` columns.
- Running it twice gives identical files (same md5), so the preprocessing is deterministic.
- Train and test look alike: mean price $549,285 vs $550,287, median $464,500 vs $469,000, Seattle 34.6% vs 32.9%. No missing values and no duplicates in either.
- No balancing: balancing (oversampling, SMOTE, class weights) is for **classification** with uneven classes. This is **regression** (price is a number), so there are no classes to balance. A random split of 4544 rows already gives a representative test set, as the numbers above show.
- No missing-value filling needed: there were no NaN values; the "hidden" missing values (price 0, 0 rooms) were removed because there were few of them and a missing target can't be filled.

### Step 5: DVC pipeline + experiments
- `dvc.yaml` with prepare → train → evaluate; `dvc repro` runs all stages the first time; a second `dvc repro` skips everything ("Data and pipelines are up to date").
- Local remote `~/dvc_storage/cellula_week9`; `dvc push` sent 5 files. Tested in a scratch clone: a fresh clone + `dvc pull` restores the raw data, processed data and model.
- 5 more runs with `dvc exp run -S config/params.yaml:...` (no file editing). In every one, DVC printed `Stage 'prepare' didn't change, skipping`.
- Winner applied with `dvc exp apply owned-jaws`, committed, and pushed with `dvc push`.
- `src/load_registered_model.py` loads `models:/house_price_model/latest` from the MLflow registry and predicts 5 test houses (by model name, no run ID).

### Step 6: Data versions
- Tagged the version 1 commit as `data-v1`, changed `location_column` to `statezip`, ran `dvc repro` (all 3 stages ran because a `prepare` param changed; 90 columns instead of 57), committed and tagged `data-v2`, `dvc push`.
- `dvc params diff` showed exactly one change: `prepare.location_column city → statezip`. `dvc metrics diff` showed the metric changes (below).
- **Going back to version 1:** `git checkout data-v1` + `dvc checkout` restored `params.yaml` (city), `train.csv` (md5 `5fa433d8...`, 57 columns, identical to version 1), `metrics.json` (R² 0.72594), and `run_id.txt` = `7560d0eb...` (the MLflow run of registry version 1). `dvc status`: "Data and pipelines are up to date": nothing was re-computed, DVC took the files from its cache.
- **Back to the present:** `git checkout main` + `dvc checkout` restored version 2 (md5 `1069908a...`, R² 0.7531).
- Registered the version 2 model as `house_price_model` version 2 (run `e2cfb6b1...`, `git_dirty = False`), with a description on both registry versions. `load_registered_model.py` (which loads `latest`) now uses version 2.
- Note: the version 2 MLflow run's `git_commit` tag is `83feff3` (the `data-v1` commit), because the run happened before the `params.yaml` change was committed. The run is still fully traceable: its params show `statezip` and its `train_data_md5` is version 2's (`1069908a...`). Committing the param change first, then running, would make the tag point at the `data-v2` commit.

### Step 7: Reproducibility test, main.py, README
- `tests/test_reproducibility.py` (2 tests): preprocessing gives exactly the `train.csv`/`test.csv` md5 in `dvc.lock`; re-training gives exactly the metrics in `reports/metrics.json` (tolerance 1e-9). `pytest.ini` adds `src/` to the import path.
- Results: **2 passed on version 2; 2 passed on version 1** (after `git checkout data-v1 -- config dvc.lock reports` + `dvc checkout`).
- **Fresh-clone check (what the mentor will do):** new clone with no DVC cache → Kaggle download with `curl` → `python main.py` ran all stages and gave R² 0.7531 / MAE $98,852, identical → `pytest` 2 passed. Only the `run_id.txt` fingerprint in `dvc.lock` changed (new MLflow run ID); data and model fingerprints identical. Version 1 in the fresh clone: `dvc checkout` warns about missing files, `dvc repro` rebuilds them, `train.csv` md5 = `5fa433d8...`, tests pass.
- `README.md`: setup, data download, running, MLflow UI, experiments, data versions, the test.

## Problems and fixes

- **The dataset was committed to Git by mistake.** The first commit was made before `dvc init`/`dvc add`, so `git add .` included `data.csv` and `housedata.zip` (nothing ignored them yet). Fix (before any push): `git rm --cached data/raw/data.csv` (untrack, keep the file), `git rm data/raw/housedata.zip`, then `dvc init --subdir` + `dvc add`, then `git commit --amend` to replace the commit so the CSV is not anywhere in Git history. `dvc add` refuses files that Git already tracks, so untracking had to come first. Lesson: run `dvc add` before the first `git add .`, and check `git status` before every commit.
- VS Code's "Select Interpreter" list didn't show `.venv`, because VS Code only looks for venvs at the top of the opened folder (ours is 2 levels down). Fix: "Enter interpreter path..." and point it to `.venv/bin/python`.
- **MLflow refused `./mlruns` as tracking storage.** MLflow 3.18 raises an error: the filesystem backend is in "maintenance mode." Fix: use `sqlite:///mlflow.db` (MLflow's new default). Alternative: set `MLFLOW_ALLOW_FILE_STORE=true`, but that backend is being phased out.
- **`mlflow.sklearn.log_model` failed with "untrusted types: sklearn.tree._tree.Tree".** MLflow 3.18 saves sklearn models with *skops*, a safer format than pickle that refuses to load object types it can't verify. Tree models contain such a type. Fix: `skops_trusted_types=["sklearn.tree._tree.Tree"]`, which is safe because we created the model ourselves.
- **`dvc exp run -S train.model=...` failed** ("Key 'train' is not in struct"). Without a file prefix, `-S` targets `params.yaml` in the project root, but ours is in `config/`. Fix: `-S config/params.yaml:train.model=...`. This is the one extra cost of keeping the PDF's `config/` layout.
- **All experiment runs were tagged `git_dirty = True`.** The tag was correct: a new helper script (`src/load_registered_model.py`) was in `src/` but not yet committed while the experiments ran (and the Step 5 `dvc repro` ran before the `train.py` fix was committed). Fix: commit everything, then `dvc repro --force` to re-run the winner from a clean commit. The new run (`7560d0eb...`) has `git_dirty = False` and **exactly the same metrics** (R² 0.7259, MAE $104,242), another reproducibility check. This is the run registered as `house_price_model`. Lesson: commit before running experiments.
- **The version-1 reproducibility test failed at first** when only `params.yaml` and `dvc.lock` were restored: `metrics.json` is stored in Git (`cache: false`), so the test compared version 1's model with version 2's saved metrics. The test was right to fail. Fix: restore the whole experiment record (`git checkout data-v1 -- config dvc.lock reports`).
- **Linear Regression with log target scored R² = −8.4.** One test house is the largest in the dataset (13,540 sqft; the largest training house is 10,040 sqft), and the model predicted **$32.5M** instead of $2.28M. Reason: with a log target, a straight line in log(price) becomes **exponential** growth in dollars, so outside the training range predictions explode. Without that one house, R² = 0.72. Linear Regression on raw price: R² = 0.69. Tree models don't extrapolate, so they aren't affected. We kept the house (it's a real house, not an error) and report this as a finding.

## Results

Test set: 909 houses. All runs use seed 42 and the same data version (raw md5 `9cb2bcd4...`, train md5 `5fa433d8...`).

| Run | Model | Settings | MAE | RMSE | R² |
|---|---|---|---|---|---|
| 1 | Random Forest | 100 trees, max depth 10, log target | $115,751 | $185,183 | 0.6904 |
| 2 | Random Forest | 300 trees, no depth limit, log target | $108,226 | $178,548 | 0.7122 |
| **3** | **Gradient Boosting** | **200 trees, lr 0.1, depth 3, log target** | $104,242 | **$174,231** | **0.7259** |
| 4 | Gradient Boosting | 500 trees, lr 0.05, depth 4, log target | **$101,948** | $176,470 | 0.7188 |
| 5 | Linear Regression | log target | $138,848 | $1,017,964 | −8.3555 |
| 6 | Linear Regression | raw price | $122,416 | $186,431 | 0.6862 |

Findings:
- Gradient Boosting is best overall; tree models beat Linear Regression.
- The log target helps tree models but breaks Linear Regression (one 13,540 sqft house predicted at $32.5M; see Problems).
- Random Forest improved with more trees and no depth limit (0.690 → 0.712).
- Reproducibility: re-running the same settings gave exactly the same metrics (Step 4: run 1 and run 4 both R² = 0.69039810088275255; scratch-copy runs matched the real project to the last digit).
- **Data version 2 (statezip) vs version 1 (city), Gradient Boosting 200/0.1/3:**

  | | Version 1 (`city`) | Version 2 (`statezip`) | Change |
  |---|---|---|---|
  | Columns | 57 | 90 | +33 |
  | MAE | $104,242 | $98,852 | −$5,390 |
  | RMSE | $174,231 | $165,370 | −$8,861 |
  | R² | 0.7259 | 0.7531 | +0.027 |

- In a side test, Random Forest (100 trees, depth 10) got *worse* with statezip (R² 0.690 → 0.656): the best preprocessing depends on the model. The 6 model settings were compared on version 1 only; re-running all of them on version 2 could change the ranking.
- Limitation: the best model was chosen by test-set score. A validation set or cross-validation would give a less optimistic estimate.
