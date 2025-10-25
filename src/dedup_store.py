import aiosqlite
import asyncio
import os
import json
import time
from typing import Optional, List, Dict

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS processed_events (
    topic TEXT NOT NULL,
    event_id TEXT NOT NULL,
    timestamp TEXT,
    source TEXT,
    payload TEXT,
    processed_at TEXT NOT NULL,
    PRIMARY KEY (topic, event_id)
);
"""

class DedupStore:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_lock = asyncio.Lock()
        self._init = False

    async def init(self):
        async with self._init_lock:
            if self._init: return
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(CREATE_SQL)
                await db.commit()
            self._init = True

    async def try_mark_processed(self, topic: str, event_id: str, timestamp: str, source: str, payload: dict) -> bool:
        """Return True if marked, False if already present."""
        await self.init()
        ts = time.time()
        payload_json = json.dumps(payload, ensure_ascii=False)
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute(
                    "INSERT INTO processed_events(topic, event_id, timestamp, source, payload, processed_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (topic, event_id, timestamp, source, payload_json, ts)
                )
                await db.commit()
                return True
            except aiosqlite.IntegrityError:
                return False

    async def list_events(self, topic: Optional[str] = None) -> List[Dict]:
        await self.init()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        async with aiosqlite.connect(self.db_path) as db:
            if topic:
                cur = await db.execute("SELECT topic,event_id,timestamp,source,payload,processed_at FROM processed_events WHERE topic = ? ORDER BY processed_at ASC", (topic,))
            else:
                cur = await db.execute("SELECT topic,event_id,timestamp,source,payload,processed_at FROM processed_events ORDER BY processed_at ASC")
            rows = await cur.fetchall()
            result = []
            for r in rows:
                payload = json.loads(r[4]) if r[4] else {}
                result.append({
                    "topic": r[0],
                    "event_id": r[1],
                    "timestamp": r[2],
                    "source": r[3],
                    "payload": payload,
                    "processed_at": r[5]
                })
            return result

    async def stats(self) -> Dict:
        await self.init()
        async with aiosqlite.connect(self.db_path) as db:
            cur = await db.execute("SELECT COUNT(*) FROM processed_events")
            count = await cur.fetchone()
            cur2 = await db.execute("SELECT DISTINCT topic FROM processed_events")
            rows = await cur2.fetchall()
            topics = [r[0] for r in rows]
            return {"unique_processed": int(count[0]), "topics": topics}
