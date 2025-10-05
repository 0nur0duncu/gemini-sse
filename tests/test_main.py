from fastapi.testclient import TestClient
from httpx import ASGITransport
from app.main import app

client = TestClient(app, transport=ASGITransport(app=app))

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200