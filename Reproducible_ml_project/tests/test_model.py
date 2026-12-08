from pathlib import Path

import pandas as pd
import pytest

from predict import known_statezips, predict_prices

TEST_PATH = "data/processed/test.csv"


def test_model_loads_with_expected_inputs(model):
    assert model.n_features_in_ == 89
    assert len(known_statezips(model)) == 77


def test_prediction_is_a_positive_price(model, valid_house):
    [price] = predict_prices([valid_house], model)
    assert isinstance(price, float)
    assert price > 0


def test_prediction_matches_known_value(model, valid_house):
    # this should only change if the model is retrained
    [price] = predict_prices([valid_house], model)
    assert price == pytest.approx(290230, abs=1)


def test_same_input_gives_same_prediction(model, valid_house):
    assert predict_prices([valid_house], model) == predict_prices([valid_house], model)


def test_batch_returns_one_price_per_house(model, valid_house):
    bigger_house = {**valid_house, "sqft_living": 3000, "sqft_above": 3000, "bedrooms": 5}
    prices = predict_prices([valid_house, bigger_house, valid_house], model)

    assert len(prices) == 3
    assert prices[0] == prices[2]


@pytest.mark.skipif(not Path(TEST_PATH).exists(), reason="needs the DVC data (run dvc pull)")
def test_predictions_on_test_set_are_reasonable(model):
    test_df = pd.read_csv(TEST_PATH)
    actual = test_df["price"]
    predicted = model.predict(test_df.drop(columns=["price"]))

    r2 = 1 - ((actual - predicted) ** 2).sum() / ((actual - actual.mean()) ** 2).sum()
    # same R² as in week 9
    assert r2 == pytest.approx(0.7531, abs=0.001)
    assert (predicted > 0).all()
