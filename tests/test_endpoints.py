def test_get_events_and_stats(client):
    event1 = {
        "topic":"t3",
        "event_id":"e3",
        "timestamp":"2025-10-24T00:00:00Z",
        "source":"s",
        "payload":{"x":1}
    }
    client.post("/publish", json=event1)
    
    import time
    time.sleep(0.2)
    events = client.get("/events").json()
    assert any(e['event_id']=="e3" for e in events)
    stats = client.get("/stats").json()
    assert "unique_processed" in stats