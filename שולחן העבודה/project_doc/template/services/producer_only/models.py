"""
pydantic models for the producer_only service
gets: raw data from databases before publishing to kafka
gives: validated event dicts with email checking and field constraints
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


# --- outgoing kafka event model ---

class KafkaEventModel(BaseModel):
    record_id: str  = Field(..., min_length=1, description="unique identifier of the record")
    name: str       = Field(..., min_length=1, max_length=200)
    email: EmailStr
    status: str     = Field("active")
    score: float    = Field(0.0, ge=0.0, le=100.0)
    is_active: bool = True
    created_at: str = Field("", description="iso format timestamp string")
    source: str     = Field("producer_only", description="which service created this event")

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
                    "email": "john.doe@example.com",
                    "status": "active",
                    "score": 72.0,
                    "is_active": True,
                    "created_at": "2024-01-15T09:00:00",
                    "source": "producer_only"
                }
            ]
        }
    }


# --- table_1 row model (wraps a mysql row for validation before publishing) ---

class Table1RowModel(BaseModel):
    id: int
    record_id: str
    name: str
    email: Optional[EmailStr] = None
    status: str    = "active"
    score: float   = 0.0
    is_active: bool = True
    created_at: str = ""


# --- table_2 row model ---

class Table2RowModel(BaseModel):
    id: int
    record_id: str
    table_1_id: int
    description: str = ""
    value: float     = 0.0
    category: str    = "general"
    processed_at: str = ""

    @field_validator("value")
    @classmethod
    def value_must_not_be_negative(cls, value):
        if value < 0:
            raise ValueError("value cannot be negative")
        return value
