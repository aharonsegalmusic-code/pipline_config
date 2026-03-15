"""
pydantic models for the producer_only_api service
gets: database rows and outgoing kafka event data
gives: validated typed objects with email checking and field constraints
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


class KafkaEventModel(BaseModel):
    record_id: str  = Field(..., min_length=1)
    name: str       = Field(..., min_length=1, max_length=200)
    email: EmailStr
    status: str     = "active"
    score: float    = Field(0.0, ge=0.0, le=100.0)
    is_active: bool = True
    created_at: str = ""
    source: str     = "producer_only_api"

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value):
        if not value.strip():
            raise ValueError("name cannot be empty or whitespace only")
        return value.strip()

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "record_id": "rec-001",
                    "name": "John Doe",
                    "email": "john@example.com",
                    "status": "active",
                    "score": 72.0,
                    "is_active": True,
                    "created_at": "2024-01-15T09:00:00",
                    "source": "producer_only_api"
                }
            ]
        }
    }


class Table1RowModel(BaseModel):
    id: int
    record_id: str
    name: str
    email: Optional[EmailStr] = None
    status: str    = "active"
    score: float   = 0.0
    is_active: bool = True
    created_at: str = ""


class HealthResponse(BaseModel):
    status: str
    service: str
    mongo: str   = "unknown"
    mysql: str   = "unknown"
    elastic: str = "unknown"
    redis: str   = "unknown"
