import pytest

import app as app_module


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model_loaded": True}


def test_statezips(client):
    response = client.get("/statezips")
    assert response.status_code == 200
    assert "WA 98042" in response.json()["statezips"]


def test_predict_valid_house(client, valid_house):
    response = client.post("/predict", json=valid_house)
    assert response.status_code == 200
    assert response.json()["predicted_price"] == pytest.approx(290230, abs=1)


def test_predict_batch(client, valid_house):
    response = client.post("/predict/batch", json={"houses": [valid_house, valid_house]})
    body = response.json()

    assert response.status_code == 200
    assert body["count"] == 2
    assert len(body["predicted_prices"]) == 2


@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("bedrooms", 0),
        ("bedrooms", "three"),
        ("condition", 6),
        ("waterfront", 2),
        ("sqft_living", -100),
        ("yr_built", 1500),
        ("statezip", "98042"),       # missing the "WA " part
    ],
)
def test_predict_rejects_bad_values(client, valid_house, field, bad_value):
    valid_house[field] = bad_value
    response = client.post("/predict", json=valid_house)
    assert response.status_code == 422


def test_predict_rejects_missing_field(client, valid_house):
    del valid_house["bedrooms"]
    response = client.post("/predict", json=valid_house)
    assert response.status_code == 422


def test_predict_rejects_extra_field(client, valid_house):
    valid_house["pool"] = 1
    response = client.post("/predict", json=valid_house)
    assert response.status_code == 422


def test_predict_rejects_areas_that_do_not_add_up(client, valid_house):
    valid_house["sqft_basement"] = 500
    response = client.post("/predict", json=valid_house)
    assert response.status_code == 422
    assert "must equal sqft_living" in response.text


def test_predict_rejects_unknown_statezip(client, valid_house):
    valid_house["statezip"] = "WA 00000"
    response = client.post("/predict", json=valid_house)
    assert response.status_code == 422
    assert "Unknown statezip" in response.json()["detail"]


def test_predict_batch_rejects_empty_list(client):
    response = client.post("/predict/batch", json={"houses": []})
    assert response.status_code == 422


def test_predict_batch_rejects_if_any_house_is_bad(client, valid_house):
    bad_house = {**valid_house, "bedrooms": 0}
    response = client.post("/predict/batch", json={"houses": [valid_house, bad_house]})
    assert response.status_code == 422


def test_returns_503_when_model_is_not_loaded(client, valid_house, monkeypatch):
    # pretend the model file was missing at startup
    monkeypatch.setitem(app_module.state, "model", None)

    assert client.get("/health").json()["model_loaded"] is False
    assert client.post("/predict", json=valid_house).status_code == 503
