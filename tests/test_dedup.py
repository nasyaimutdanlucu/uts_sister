import pytest
import time
from fastapi.testclient import TestClient
from src.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_duplicate_dropped(client):
    event = {
        "topic":"t1",
        "event_id":"e1",
        "timestamp":"2025-10-24T00:00:00Z",
        "source":"s1",
        "payload":{"a":1}
    }
    
    r1 = client.post("/publish", json=event)
    assert r1.status_code == 200
    r2 = client.post("/publish", json=event) 
    assert r2.status_code == 200

    time.sleep(0.2)
    
    stats = client.get("/stats")
    assert stats.status_code == 200
    data = stats.json()
    assert data["unique_processed"] == 1
    assert data["duplicate_dropped"] >= 1
