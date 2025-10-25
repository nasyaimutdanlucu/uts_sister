import asyncio
import logging
import uvicorn
import time
from fastapi import FastAPI, HTTPException, Body, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from .models import Event
from .dedup_store import DedupStore
from .aggregator import Aggregator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Aggregator")
app = FastAPI(title="utsku")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

queue = asyncio.Queue(maxsize=10000)
dedup = DedupStore("/app/data/dedup.db")
aggregator = Aggregator(queue, dedup)
start_time = time.time()

@app.on_event("startup")
async def startup_event():
    await dedup.init()
    app.state.aggregator_task = asyncio.create_task(aggregator.run())

@app.on_event("shutdown")
async def shutdown_event():
    aggregator.stop()
    await app.state.aggregator_task

@app.post("/publish")
async def publish(payload: list[Event] | Event = Body(...)):
    events = payload if isinstance(payload, list) else [payload]
    accepted = 0
    for ev in events:
        try:
            queue.put_nowait(ev.dict())
        except asyncio.QueueFull:
            raise HTTPException(status_code=503, detail="Queue full")
    return {"received": len(events)}

@app.get("/events")
async def get_events(topic: str | None = Query(None)):
    return await dedup.list_events(topic)

@app.get("/stats")
async def get_stats():
    stats = await dedup.stats()
    return {
        "received_by_aggregator": aggregator.received,
        "unique_processed": stats.get("unique_processed", 0),
        "duplicate_dropped": aggregator.duplicate_dropped,
        "topics": stats.get("topics", []),
        "uptime_seconds": time.time() - start_time
    }

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8080)
