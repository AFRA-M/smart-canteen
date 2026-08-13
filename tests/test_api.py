import pytest

from app import create_app
from app.database import set_database_path


@pytest.fixture
def client(tmp_path):

    database_file = tmp_path / "test_api.db"

    set_database_path(database_file)

    app = create_app()

    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client

    if database_file.exists():
        database_file.unlink()


def test_place_valid_order(client):

    response = client.post(
        "/api/orders",
        json={
            "items": [
                {
                    "product_id": 1,
                    "quantity": 2
                }
            ]
        }
    )

    assert response.status_code == 201

    data = response.get_json()

    assert data["success"] is True
    assert data["order"]["status"] == "confirmed"
    assert data["order"]["total"] == 160


def test_empty_order_is_rejected_by_api(client):

    response = client.post(
        "/api/orders",
        json={
            "items": []
        }
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert "Order cannot be empty" in data["error"]


def test_quantity_above_five_is_rejected_by_api(client):

    response = client.post(
        "/api/orders",
        json={
            "items": [
                {
                    "product_id": 1,
                    "quantity": 6
                }
            ]
        }
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert "more than 5" in data["error"]


def test_nonexistent_product_is_rejected_by_api(client):

    response = client.post(
        "/api/orders",
        json={
            "items": [
                {
                    "product_id": 999,
                    "quantity": 1
                }
            ]
        }
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert "does not exist" in data["error"]


def test_invalid_request_body_is_rejected(client):

    response = client.post(
        "/api/orders",
        json={
            "items": "invalid"
        }
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert "Items must be a list" in data["error"]