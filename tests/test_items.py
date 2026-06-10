from fastapi.testclient import TestClient

from app.main import app
from app.services import items as items_service

client = TestClient(app)


def setup_function():
    items_service._items.clear()
    items_service._next_id = 1


def test_list_items_empty():
    response = client.get("/items/")
    assert response.status_code == 200
    assert response.json() == []


def test_create_item_returns_201():
    response = client.post("/items/", json={"name": "Caneta", "price": 2.5})
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["name"] == "Caneta"
    assert body["price"] == 2.5


def test_get_item_returns_200():
    client.post("/items/", json={"name": "Caderno", "price": 10.0})
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Caderno"


def test_get_item_not_found_returns_404():
    response = client.get("/items/999")
    assert response.status_code == 404


def test_create_item_invalid_payload_returns_422():
    response = client.post("/items/", json={"name": "Sem preço"})
    assert response.status_code == 422


def test_update_item_returns_200():
    client.post("/items/", json={"name": "Lápis", "price": 1.0})
    response = client.put("/items/1", json={"name": "Lápis grafite", "price": 1.5})
    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Lápis grafite", "price": 1.5}


def test_update_item_not_found_returns_404():
    response = client.put("/items/999", json={"name": "X", "price": 1.0})
    assert response.status_code == 404


def test_delete_item_returns_204():
    client.post("/items/", json={"name": "Borracha", "price": 0.5})
    response = client.delete("/items/1")
    assert response.status_code == 204
    assert client.get("/items/1").status_code == 404


def test_delete_item_not_found_returns_404():
    response = client.delete("/items/999")
    assert response.status_code == 404
