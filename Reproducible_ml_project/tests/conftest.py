import pytest
from fastapi.testclient import TestClient

from app import EXAMPLE_HOUSE, app
from predict import load_model


# loading the model is slow, so it's loaded once for all the tests
@pytest.fixture(scope="session")
def model():
    return load_model()


# a fresh copy each time, so a test can change it without breaking the others
@pytest.fixture
def valid_house():
    return dict(EXAMPLE_HOUSE)


@pytest.fixture
def client():
    # using "with" runs the app's startup code, which loads the model
    with TestClient(app) as test_client:
        yield test_client
