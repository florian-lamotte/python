import pytest

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/api/v1/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Bonjour"
    }

def test_read_item():
    response = client.get("/api/v1/items/read-item/42?item_name=test")

    assert response.status_code == 200
    assert response.json() == {
        "item_id": 42,
        "item_name": "test",
    }

def test_read_item_without_name():
    response = client.get("/api/v1/items/read-item/42")

    assert response.status_code == 200
    assert response.json() == {
        "item_id": 42,
        "item_name": None,
    }

@pytest.mark.parametrize(
    "item_id",
    ["abc", "1.1", "-1", "0", "invalid"],
)
def test_read_item_with_invalid_id(item_id):
    response = client.get(f"/api/v1/items/read-item/{item_id}")

    assert response.status_code == 422

def test_read_item_name_max_length():
    item_name = "a" * 100

    response = client.get(f"/api/v1/items/read-item/42?item_name={item_name}")

    assert response.status_code == 200
    
def test_read_item_name_too_long():
    item_name = "a" * 101

    response = client.get(f"/api/v1/items/read-item/42?item_name={item_name}")

    assert response.status_code == 422

def test_database_connection():
    response = client.get("/api/v1/items/test-db")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Connexion à PostgreSQL configurée"
    }

#---------- get_items ----------

def test_get_items():
    response = client.get("/api/v1/items/get_items")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_items_with_pagination():
    response = client.get("/api/v1/items/get_items?offset=10&limit=20")

    assert response.status_code == 200

@pytest.mark.parametrize(
    "params",
    [
        {"offset": -1},
        {"limit": 0},
        {"limit": 101},
    ],
)
def test_get_items_invalid_pagination(params):
    response = client.get("/api/v1/items/get_items", params=params)

    assert response.status_code == 422

#---------- create_item ----------

def test_create_item():
    payload = {
        "item_name": "Test item"
    }

    response = client.post("/api/v1/items/create_item", json=payload)

    assert response.status_code == 201
    assert response.json()["item_name"] == "Test item"