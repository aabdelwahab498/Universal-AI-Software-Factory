from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "Healthy"

def test_create_and_get_post():
    payload = {"author": "Alice", "content": "Hello World!"}
    res = client.post("/api/v1/posts", json=payload)
    assert res.status_code == 201
    assert res.json()["content"] == "Hello World!"

    get_res = client.get("/api/v1/posts")
    assert get_res.status_code == 200
    assert len(get_res.json()) >= 1
