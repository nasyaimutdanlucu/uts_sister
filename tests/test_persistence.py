from src.main import dedup

def test_persistence_after_restart(tmp_path, monkeypatch):
    dbfile = tmp_path / "dedup.db"
    dedup.db_path = str(dbfile)
    
    import asyncio, time
    asyncio.get_event_loop().run_until_complete(dedup.init())
    event = {
        "topic":"t2",
        "event_id":"e2",
        "timestamp":"2025-10-24T00:00:00Z",
        "source":"s1",
        "payload":{}
    }
    
    from src.main import queue
    queue.put_nowait(event)
    time.sleep(0.2)

    from src.dedup_store import DedupStore
    newdedup = DedupStore(str(dbfile))
    import asyncio
    asyncio.get_event_loop().run_until_complete(newdedup.init())

    ok = asyncio.get_event_loop().run_until_complete(newdedup.try_mark_processed("t2","e2","2025-10-24T00:00:00Z","s1",{}))
    assert ok is False