"""
pydantic models for the producer_consumer_api service
gets: incoming kafka messages and outgoing event data
gives: validated typed objects with email checking and field constraints
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


class IncomingEventModel(BaseModel):
    record_id: str  = Field(..., min_length=1)
    name: str       = Field(..., min_length=1, max_length=200)
    email: EmailStr
    status: str     = "active"
    score: float    = Field(0.0, ge=0.0, le=100.0)
    is_active: bool = True
    created_at: str = ""
    source: Optional[str] = None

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
                    "name": "Alice Johnson",
                    "email": "alice@example.com",
                    "status": "active",
                    "score": 91.0,
                    "is_active": True,
                    "created_at": "2024-01-15T11:00:00",
                    "source": "producer_only"
                }
            ]
        }
    }


class OutgoingEventModel(BaseModel):
    record_id:    str   = Field(..., min_length=1)
    name:         str   = Field(..., min_length=1)
    email:        EmailStr
    status:       str   = "active"
    score:        float = Field(0.0, ge=0.0, le=100.0)
    is_active:    bool  = True
    description:  str   = ""
    value:        float = 0.0
    category:     str   = "general"
    processed_at: str   = ""
    source:       str   = "producer_consumer_api"

    @field_validator("value")
    @classmethod
    def value_must_not_be_negative(cls, value):
        if value < 0:
            raise ValueError("value cannot be negative")
        return value

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "record_id": "rec-001",
                    "name": "Alice Johnson",
                    "email": "alice@example.com",
                    "status": "active",
                    "score": 91.0,
                    "is_active": True,
                    "description": "enriched record",
                    "value": 15.5,
                    "category": "batch",
                    "processed_at": "2024-01-15T11:01:00",
                    "source": "producer_consumer_api"
                }
            ]
        }
    }


class HealthResponse(BaseModel):
    status: str
    service: str
    mongo: str   = "unknown"
    mysql: str   = "unknown"
    elastic: str = "unknown"
    redis: str   = "unknown"
