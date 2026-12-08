# run from the project folder: uvicorn app:app --app-dir src --reload
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator

from predict import MODEL_PATH, known_statezips, load_model, predict_prices

EXAMPLE_HOUSE = {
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

# the model is loaded once at startup, not on every request
state = {"model": None}


@asynccontextmanager
async def lifespan(app):
    try:
        state["model"] = load_model()
    except FileNotFoundError:
        # keep the API running so /health can show that the model is missing
        print(f"Model file not found: {MODEL_PATH}")
    yield
    state["model"] = None


app = FastAPI(
    title="House Price Prediction API",
    description="Predicts Seattle-area house prices with the Week 9 Gradient Boosting model.",
    version="1.0.0",
    lifespan=lifespan,
)


class House(BaseModel):
    # a typo like "bedroom" should be an error, not silently ignored
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": EXAMPLE_HOUSE})

    bedrooms: int = Field(ge=1, le=20)
    bathrooms: float = Field(gt=0, le=10)
    sqft_living: int = Field(gt=0, le=20000)
    sqft_lot: int = Field(gt=0, le=2000000)
    floors: float = Field(ge=1, le=4)
    waterfront: int = Field(ge=0, le=1, description="1 if the house is on the waterfront")
    view: int = Field(ge=0, le=4, description="View quality, 0 to 4")
    condition: int = Field(ge=1, le=5, description="Condition, 1 (poor) to 5 (very good)")
    sqft_above: int = Field(gt=0, le=20000)
    sqft_basement: int = Field(ge=0, le=10000)
    yr_built: int = Field(ge=1800, le=2026)
    yr_renovated: int = Field(ge=0, le=2026, description="0 if never renovated")
    statezip: str = Field(pattern=r"^WA \d{5}$", description="State and zip code, e.g. 'WA 98042'")

    @model_validator(mode="after")
    def check_areas_add_up(self):
        # this holds for every house in the dataset, so anything else is probably a typo
        if self.sqft_above + self.sqft_basement != self.sqft_living:
            raise ValueError("sqft_above + sqft_basement must equal sqft_living")
        return self


class HouseBatch(BaseModel):
    houses: list[House] = Field(min_length=1, max_length=100)


class Prediction(BaseModel):
    predicted_price: float


class BatchPrediction(BaseModel):
    count: int
    predicted_prices: list[float]


def get_model():
    if state["model"] is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")
    return state["model"]


def predict_or_422(houses):
    model = get_model()
    try:
        prices = predict_prices([house.model_dump() for house in houses], model)
    except ValueError as error:
        # the zip code looks fine but the model has never seen it
        raise HTTPException(status_code=422, detail=str(error))
    return [round(price, 2) for price in prices]


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": state["model"] is not None}


@app.get("/statezips")
def statezips():
    """The zip codes the model knows. Any other zip code is rejected."""
    return {"statezips": known_statezips(get_model())}


@app.post("/predict", response_model=Prediction)
def predict(house: House):
    return {"predicted_price": predict_or_422([house])[0]}


@app.post("/predict/batch", response_model=BatchPrediction)
def predict_batch(batch: HouseBatch):
    prices = predict_or_422(batch.houses)
    return {"count": len(prices), "predicted_prices": prices}
