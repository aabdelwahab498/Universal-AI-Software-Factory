from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "Healthy"

def test_create_and_get_product():
    payload = {"name": "Laptop Pro", "price": 1299.99, "stock": 10}
    res = client.post("/api/v1/products", json=payload)
    assert res.status_code == 201
    assert res.json()["name"] == "Laptop Pro"

    get_res = client.get("/api/v1/products")
    assert get_res.status_code == 200
    assert len(get_res.json()) >= 1

def test_create_order():
    p_res = client.post("/api/v1/products", json={"name": "Phone", "price": 699.99, "stock": 5}).json()
    order_res = client.post("/api/v1/orders", json={"product_id": p_res["id"], "quantity": 2})
    assert order_res.status_code == 201
    assert order_res.json()["product_id"] == p_res["id"]
