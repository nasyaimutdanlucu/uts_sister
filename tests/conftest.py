import pytest
import os
import asyncio
import tempfile
from fastapi.testclient import TestClient
from src.main import app, dedup, queue, aggregator

@pytest.fixture(scope="function")
def client(tmp_path, monkeypatch):
    dbfile = tmp_path / "dedup.db"
    dedup.db_path = str(dbfile)

    while not queue.empty():
        try: queue.get_nowait(); queue.task_done()
        except: break

    import asyncio
    asyncio.get_event_loop().run_until_complete(dedup.init())
    with TestClient(app) as c:
        yield c
