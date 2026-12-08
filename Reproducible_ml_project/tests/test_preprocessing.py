import pandas as pd
import pytest

from data_preprocessing import add_features, encode_location, remove_bad_rows
from predict import prepare_features


def make_houses(**columns):
    return pd.DataFrame(columns)


def test_remove_bad_rows_keeps_good_rows():
    df = make_houses(price=[300000], bedrooms=[3], bathrooms=[2], sqft_living=[1500])
    assert len(remove_bad_rows(df, 50, 2000)) == 1


@pytest.mark.parametrize(
    "price, bedrooms, bathrooms, sqft_living",
    [
        (0, 3, 2, 1500),
        (300000, 0, 2, 1500),
        (300000, 3, 0, 1500),
        (30000, 3, 2, 1500),      # $20 per sqft, below the 50 minimum
        (9000000, 3, 2, 1500),    # $6,000 per sqft, above the 2000 maximum
    ],
)
def test_remove_bad_rows_drops_bad_rows(price, bedrooms, bathrooms, sqft_living):
    df = make_houses(price=[price], bedrooms=[bedrooms], bathrooms=[bathrooms], sqft_living=[sqft_living])
    assert len(remove_bad_rows(df, 50, 2000)) == 0


def test_add_features_creates_was_renovated():
    df = make_houses(yr_built=[1950, 1950, 1990], yr_renovated=[2005, 0, 1980])
    result = add_features(df)

    # renovated after it was built, never renovated, and a typo year before it was built
    assert result["was_renovated"].tolist() == [1, 0, 0]
    assert "yr_renovated" not in result.columns


def test_add_features_does_not_change_the_input():
    df = make_houses(yr_built=[1950], yr_renovated=[2005])
    add_features(df)
    assert "was_renovated" not in df.columns


def test_encode_location_one_hot_encodes_statezip():
    df = make_houses(
        sqft_living=[1000, 2000],
        date=["2014-05-02", "2014-05-02"],
        street=["A St", "B St"],
        city=["Seattle", "Kent"],
        country=["USA", "USA"],
        statezip=["WA 98103", "WA 98042"],
    )
    result = encode_location(df, "statezip", ["date", "street", "country"])

    assert sorted(result.columns) == ["sqft_living", "statezip_WA 98042", "statezip_WA 98103"]
    assert result["statezip_WA 98103"].tolist() == [1, 0]
    assert result["statezip_WA 98042"].tolist() == [0, 1]


def test_prepare_features_matches_model_columns(model, valid_house):
    features = prepare_features([valid_house], model)
    assert list(features.columns) == list(model.feature_names_in_)
    assert features.shape == (1, 89)


def test_prepare_features_sets_only_the_right_statezip(model, valid_house):
    features = prepare_features([valid_house], model)
    statezip_columns = [column for column in features.columns if column.startswith("statezip_")]

    assert features.loc[0, "statezip_WA 98042"] == 1
    assert features.loc[0, statezip_columns].sum() == 1


def test_prepare_features_rejects_unknown_statezip(model, valid_house):
    valid_house["statezip"] = "WA 00000"
    with pytest.raises(ValueError, match="Unknown statezip"):
        prepare_features([valid_house], model)
