import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAW_PATH = "data/raw/data.csv"
PLOT_PATH = "reports/price_distribution.png"


def section(title):
    print(f"\n--- {title} ---")


def main():
    df = pd.read_csv(RAW_PATH)

    section("Shape and column types")
    print(df.shape)
    print(df.dtypes)

    section("Missing values and duplicates")
    print("Missing values in total:", df.isna().sum().sum())
    print("Duplicate rows:", df.duplicated().sum())

    section("Summary of numeric columns")
    print(df.describe().T.round(1))

    section("Wrong or suspicious values")
    print("Houses with price 0:", (df["price"] == 0).sum())
    print("Houses with 0 bedrooms:", (df["bedrooms"] == 0).sum())
    print("Houses with 0 bathrooms:", (df["bathrooms"] == 0).sum())
    renovated_before_built = (df["yr_renovated"] > 0) & (df["yr_renovated"] < df["yr_built"])
    print("Renovated before it was built:", renovated_before_built.sum())
    print("Never renovated (yr_renovated = 0):", (df["yr_renovated"] == 0).sum())
    living_mismatch = df["sqft_living"] != df["sqft_above"] + df["sqft_basement"]
    print("sqft_living != sqft_above + sqft_basement:", living_mismatch.sum())

    section("Text columns: number of different values")
    for col in ["date", "street", "city", "statezip", "country"]:
        print(f"{col}: {df[col].nunique()}")
    print("Date range:", df["date"].min(), "to", df["date"].max())

    section("Price outliers (highest price per square foot)")
    priced = df[df["price"] > 0].copy()
    priced["price_per_sqft"] = priced["price"] / priced["sqft_living"]
    print(priced.nlargest(5, "price_per_sqft")[["price", "sqft_living", "price_per_sqft", "city"]])
    print("Median price per sqft:", round(priced["price_per_sqft"].median(), 1))

    section("Is price skewed? (0 = symmetric)")
    print("Skew of price:", round(priced["price"].skew(), 2))
    print("Skew of log(price):", round(np.log(priced["price"]).skew(), 2))

    section("Correlation with price (houses with price > 0)")
    numeric = priced.select_dtypes("number").drop(columns=["price_per_sqft"])
    print(numeric.corr()["price"].sort_values(ascending=False).round(2))

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].hist(priced["price"], bins=50)
    axes[0].set_title("price")
    axes[1].hist(np.log(priced["price"]), bins=50)
    axes[1].set_title("log(price)")
    fig.tight_layout()
    fig.savefig(PLOT_PATH)
    print(f"\nSaved plot to {PLOT_PATH}")


if __name__ == "__main__":
    main()
