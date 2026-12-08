import os

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

PARAMS_PATH = "config/params.yaml"
RAW_PATH = "data/raw/data.csv"
TRAIN_PATH = "data/processed/train.csv"
TEST_PATH = "data/processed/test.csv"


def load_params():
    with open(PARAMS_PATH) as f:
        return yaml.safe_load(f)


def remove_bad_rows(df, min_price_per_sqft, max_price_per_sqft):
    df = df[(df["price"] > 0) & (df["bedrooms"] > 0) & (df["bathrooms"] > 0)]
    price_per_sqft = df["price"] / df["sqft_living"]
    return df[(price_per_sqft >= min_price_per_sqft) & (price_per_sqft <= max_price_per_sqft)]


def add_features(df):
    df = df.copy()
    # 0 means never renovated, and some years are typos (earlier than yr_built)
    df["was_renovated"] = (df["yr_renovated"] > df["yr_built"]).astype(int)
    return df.drop(columns=["yr_renovated"])


def encode_location(df, location_column, drop_columns):
    unused_location = "statezip" if location_column == "city" else "city"
    df = df.drop(columns=drop_columns + [unused_location])
    return pd.get_dummies(df, columns=[location_column], dtype=int)


def main():
    params = load_params()
    prepare = params["prepare"]

    df = pd.read_csv(RAW_PATH)
    rows_before = len(df)

    df = remove_bad_rows(df, prepare["min_price_per_sqft"], prepare["max_price_per_sqft"])
    print(f"Removed {rows_before - len(df)} bad rows, {len(df)} left")

    df = add_features(df)
    df = encode_location(df, prepare["location_column"], prepare["drop_columns"])

    train, test = train_test_split(df, test_size=prepare["test_size"], random_state=params["seed"])

    os.makedirs("data/processed", exist_ok=True)
    train.to_csv(TRAIN_PATH, index=False)
    test.to_csv(TEST_PATH, index=False)
    print(f"Saved {len(train)} train rows and {len(test)} test rows with {df.shape[1]} columns")


if __name__ == "__main__":
    main()
