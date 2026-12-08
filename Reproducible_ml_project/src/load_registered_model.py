import mlflow
import pandas as pd
import yaml

PARAMS_PATH = "config/params.yaml"
TEST_PATH = "data/processed/test.csv"
MODEL_URI = "models:/house_price_model/latest"


def main():
    with open(PARAMS_PATH) as f:
        params = yaml.safe_load(f)
    mlflow.set_tracking_uri(params["mlflow"]["tracking_uri"])

    model = mlflow.sklearn.load_model(MODEL_URI)

    houses = pd.read_csv(TEST_PATH).head(5)
    predictions = model.predict(houses.drop(columns=["price"]))
    for actual, predicted in zip(houses["price"], predictions):
        print(f"actual: ${actual:>12,.0f}   predicted: ${predicted:>12,.0f}")


if __name__ == "__main__":
    main()
