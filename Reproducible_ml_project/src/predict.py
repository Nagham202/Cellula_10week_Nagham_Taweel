from pathlib import Path

import joblib
import pandas as pd

from data_preprocessing import add_features

# relative to this file, so it works from any folder and inside Docker
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "model.pkl"

LOCATION_COLUMN = "statezip"
LOCATION_PREFIX = f"{LOCATION_COLUMN}_"


def load_model(path=MODEL_PATH):
    return joblib.load(path)


def known_statezips(model):
    return sorted(
        column.removeprefix(LOCATION_PREFIX)
        for column in model.feature_names_in_
        if column.startswith(LOCATION_PREFIX)
    )


def prepare_features(houses, model):
    df = pd.DataFrame(houses)

    # an unknown zip would end up as all zeros and quietly give a wrong price
    unknown = set(df[LOCATION_COLUMN]) - set(known_statezips(model))
    if unknown:
        raise ValueError(f"Unknown statezip: {sorted(unknown)}")

    df = add_features(df)
    df = pd.get_dummies(df, columns=[LOCATION_COLUMN], dtype=int)

    # adds the statezip columns this house doesn't have (as 0) and puts everything in training order
    return df.reindex(columns=model.feature_names_in_, fill_value=0)


def predict_prices(houses, model):
    features = prepare_features(houses, model)
    return [float(price) for price in model.predict(features)]


if __name__ == "__main__":
    example_house = {
        "bedrooms": 3,
        "bathrooms": 2.0,
        "sqft_living": 1930,
        "sqft_lot": 11947,
        "floors": 1.0,
        "waterfront": 0,
        "view": 0,
        "condition": 4,
        "sqft_above": 1930,
        "sqft_basement": 0,
        "yr_built": 1966,
        "yr_renovated": 0,
        "statezip": "WA 98042",
    }
    model = load_model()
    price = predict_prices([example_house], model)[0]
    print(f"Predicted price: ${price:,.0f}")
