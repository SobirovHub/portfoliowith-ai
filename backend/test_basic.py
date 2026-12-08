import os
os.environ["DEV_MODE"]="true"
os.environ["DATABASE_URL"]="sqlite:///./test.db"
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["ok"] is True
def test_regions():
    r = client.get("/regions")
    assert r.status_code == 200
    assert len(r.json()) >= 1