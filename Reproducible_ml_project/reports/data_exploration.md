# Data Exploration Report: House Price Dataset

**Dataset:** [Kaggle: shree1992/housedata](https://www.kaggle.com/datasets/shree1992/housedata), file `data.csv`
**Script:** `src/explore.py` (run with `python src/explore.py` from the project folder)
**Plot:** `reports/price_distribution.png`

## 1. Overview

- **4600 houses, 18 columns.** Houses sold in the Seattle area (Washington state, USA).
- **Target:** `price` (sale price in US dollars).
- **No missing values** and **no duplicate rows.**
- 13 numeric columns, 5 text columns (`date`, `street`, `city`, `statezip`, `country`).

| Column | Meaning |
|---|---|
| `bedrooms`, `bathrooms`, `floors` | Room counts and number of floors (0.5 = half floor/bathroom) |
| `sqft_living`, `sqft_lot` | Living area and land area in square feet |
| `sqft_above`, `sqft_basement` | Living area above ground and in the basement |
| `waterfront` | 1 if the house faces water, else 0 |
| `view` (0–4), `condition` (1–5) | Quality scores |
| `yr_built`, `yr_renovated` | Year built; year renovated (0 = never) |
| `date` | Sale date |
| `street`, `city`, `statezip`, `country` | Address |

## 2. Problems found

| # | Problem | Count | Example / evidence |
|---|---|---|---|
| 1 | **Price is 0** | 49 houses (1.1%) | Real houses (e.g. 4 bedrooms, 2600 sqft in Seattle) listed at $0. A sale price cannot be 0, so these are missing values recorded as 0. |
| 2 | **Extreme price outliers** | 2 clear errors | A 1180 sqft house in Kent at **$26,590,000** ($22,534 per sqft) and a 2190 sqft house in Seattle at **$12,899,000** ($5,890 per sqft). The median is **$245 per sqft**. |
| 3 | **0 bedrooms and 0 bathrooms** | 2 houses | Both are large and expensive (3064 and 4810 sqft, over $1M), so the room counts are probably missing, not real. |
| 4 | **Renovated before built** | 195 houses | E.g. built 2012, renovated 1912; built 2013, renovated 1923. Looks like a typing error in the year. |
| 5 | **`yr_renovated = 0` means "never"** | 2735 houses (59%) | Using 0 as a year would confuse the models. |

## 3. Columns that add little or no information

| Column | Finding | Why it's a problem |
|---|---|---|
| `country` | 1 value (`USA`) | The same for every house, so it can't help predict anything. |
| `street` | 4525 different values for 4600 houses | Almost every house has its own street, so a model can't learn a pattern. |
| `date` | Only 70 days, May 2 – Jul 10, 2014 | Too short a period for the date to affect price much. |
| `sqft_living` | Always equals `sqft_above + sqft_basement` (0 exceptions) | One column repeats the other two. Not wrong, but redundant, and it can make Linear Regression's coefficients unstable. |

**Location columns worth keeping:** `city` (44 values; Seattle has 1573 houses, 11 cities have fewer than 10) and `statezip` (77 values, a more detailed location). Location is usually one of the strongest price factors.

## 4. The target is very skewed

| | Skew (0 = symmetric) |
|---|---|
| `price` | **25.02** |
| `log(price)` | **0.33** |

![Price vs log price](price_distribution.png)

Most houses cost under $1M, but a few cost much more, so the distribution has a long right tail. Taking the logarithm makes it close to a bell shape. This matters for **Linear Regression**, which works best when errors are similar in size across all prices. Tree models (Random Forest, Gradient Boosting) are less sensitive to it.

## 5. Which features relate to price?

Correlation with price (houses with price > 0):

| Feature | Correlation |
|---|---|
| `sqft_living` | 0.45 |
| `sqft_above` | 0.38 |
| `bathrooms` | 0.34 |
| `view` | 0.24 |
| `sqft_basement` | 0.22 |
| `bedrooms` | 0.21 |
| `floors`, `waterfront` | 0.15 |
| `sqft_lot`, `condition`, `yr_built`, `yr_renovated` | ≤ 0.05 |

The size of the house matters most. These values are pulled down by the outliers in problem 2: for example, `sqft_living` has a correlation of **0.67 with log(price)**, compared with 0.45 with raw price.

## 6. What this means for preprocessing (decided in Step 3)

| Finding | Options |
|---|---|
| Price = 0 (49 rows) | Remove the rows (we can't train on a missing target) |
| Extreme price outliers | Remove rows above a price-per-sqft limit, or remove the top x% of prices, or keep them |
| 0 bedrooms / bathrooms (2 rows) | Remove the rows (only 2) |
| Renovated before built (195 rows) | Treat as "never renovated", or remove the rows |
| `yr_renovated = 0` | Replace with a yes/no column `was_renovated` and/or a "house age" column |
| `country`, `street`, `date` | Drop |
| `city` / `statezip` | One-hot encode one of them (city is simpler: 44 columns instead of 77) |
| Skewed price | Predict `log(price)` and convert predictions back to dollars for the metrics, or predict price directly |
| `sqft_living` redundancy | Keep all three (simple), or drop `sqft_living` (or the other two) |

All of these choices will be settings in `params.yaml`, so changing them creates a new data version with DVC.
