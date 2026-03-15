from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Event(BaseModel):
    border: str = Field(..., example="jordan")
    zone: str = Field(..., example="zone-10")
    timestamp: datetime = Field(..., example="2026-02-15T23:32:58.011404")
    people_count: int = Field(..., ge=0, example=2)
    weapons_count: int = Field(..., ge=0, example=0)
    vehicle_type: str = Field(..., example="none")
    distance_from_fence_m: float = Field(..., ge=0, example=722)
    visibility_quality: float = Field(..., ge=0, le=1, example=0.67)
    priority: Optional[str] = Field(None, example="URGENT")


def format_hits(results):
    """Extract clean results from ES response."""
    hits = results["hits"]["hits"]
    return {
        "total": results["hits"]["total"]["value"],
        "results": [{"id": h["_id"], **h["_source"]} for h in hits],
    }
