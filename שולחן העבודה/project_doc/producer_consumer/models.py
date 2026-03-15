"""
pydantic models for the producer_consumer service
gets: kafka messages consumed from the input topic
gives: validated and enriched event dicts published to the output topic
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


# --- incoming message model (consumed from topic_pc_in) ---

class IncomingEventModel(BaseModel):
    record_id: str  = Field(..., min_length=1)
    name: str       = Field(..., min_length=1, max_length=200)
    email: EmailStr
    status: str     = Field("active")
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


# --- outgoing event model (published to topic_pc_out) ---

class OutgoingEventModel(BaseModel):
    record_id:    str   = Field(..., min_length=1)
    name:         str   = Field(..., min_length=1, max_length=200)
    email:        EmailStr
    status:       str   = "active"
    score:        float = Field(0.0, ge=0.0, le=100.0)
    is_active:    bool  = True
    description:  str   = ""
    value:        float = Field(0.0)
    category:     str   = "general"
    processed_at: str   = ""
    source:       str   = "producer_consumer"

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
                    "description": "enriched by producer_consumer",
                    "value": 15.5,
                    "category": "batch",
                    "processed_at": "2024-01-15T11:01:00",
                    "source": "producer_consumer"
                }
            ]
        }
    }
