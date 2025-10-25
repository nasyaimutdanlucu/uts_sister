import asyncio
import json
import logging
from datetime import datetime
from .dedup_store import DedupStore

logger = logging.getLogger("aggregator")

class Aggregator:
    def __init__(self, queue: asyncio.Queue, store: DedupStore):
        self.queue = queue
        self.store = store
        self._stop = asyncio.Event()
        self.received = 0
        self.duplicate_dropped = 0
        
    async def process_default(self, event):
        await asyncio.sleep(0.001)
        logger.info(f"Processed event: {event['topic']} / {event['event_id']}")

    async def run(self):
        logger.info("Aggregator Mulai")
        while not self._stop.is_set():
            try:
                event = await asyncio.wait_for(self.queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue
            self.received += 1
            topic = event["topic"]
            event_id = event["event_id"]
            ok = await self.store.try_mark_processed(topic, event_id, event["timestamp"], event["source"], event["payload"])
            if not ok:
                self.duplicate_dropped += 1
                logger.info(f"Duplikat Batal: {topic}/{event_id}")
                self.queue.task_done()
                continue
            try:
                await self.process_default(event)
            except Exception as e:
                logger.exception("Proses gagal.")
                
            self.queue.task_done()

    def stop(self):
        self._stop.set()