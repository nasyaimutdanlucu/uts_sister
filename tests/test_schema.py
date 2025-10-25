def test_invalid_schema(client):
    bad = {
        "topic":"",
        "event_id":"",
        "timestamp":"bad",
        "source":"",
        "payload":{}
    }
    r = client.post("/publish", json=bad)
    assert r.status_code == 422