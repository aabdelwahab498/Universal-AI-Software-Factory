from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "Healthy"

def test_create_and_get_account():
    payload = {"account_number": "1010", "account_name": "Cash Asset", "account_type": "Asset"}
    res = client.post("/api/v1/accounts", json=payload)
    assert res.status_code == 201
    assert res.json()["account_name"] == "Cash Asset"

    get_res = client.get("/api/v1/accounts")
    assert get_res.status_code == 200
    assert len(get_res.json()) >= 1
