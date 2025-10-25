from pydantic import BaseModel
from typing import Any, Dict, List, Optional
from datetime import datetime

class Event(BaseModel):
    topic: str
    event_id: str
    timestamp: datetime
    source: str
    payload: Dict[str, Any]

class PublishBatch(BaseModel):
    events: Optional[List[Event]] = None