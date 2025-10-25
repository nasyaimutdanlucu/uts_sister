def test_stress(client):
    import random, time
    N = 200
    dup_rate = 0.3
    evs = []
    for i in range(N):
        eid = f"id-{i if random.random()>dup_rate else i//2}"
        evs.append({
            "topic":"stress",
            "event_id":eid,
            "timestamp":"2025-10-24T00:00:00Z",
            "source":"s",
            "payload":{"i":i}
        })

    r = client.post("/publish", json=evs)
    assert r.status_code == 200
    time.sleep(1.0)
    stats = client.get("/stats").json()
    assert stats["unique_processed"] >= N*(1-dup_rate)*0.7