"""
pydantic models for the consumer_only service
gets: raw input data (from kafka messages or api payloads)
gives: validated, typed python objects with email checking and field constraints
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


# --- main record model (mirrors collection_1 / table_1) ---

class RecordModel(BaseModel):
    record_id: str = Field(..., min_length=1, description="unique identifier for the record")
    name: str      = Field(..., min_length=1, max_length=200, description="full name")
    email: EmailStr                          # pydantic validates email format automatically
    status: str    = Field("active", description="current status of the record")
    score: float   = Field(0.0, ge=0.0, le=100.0, description="score between 0 and 100")
    is_active: bool = True
    created_at: str = Field("", description="iso format timestamp string")
    tags: list[str] = Field(default_factory=list, description="list of string tags")

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value):
        if not value.strip():
            raise ValueError("name cannot be empty or whitespace only")
        return value.strip()

    @field_validator("status")
    @classmethod
    def status_must_be_valid(cls, value):
        allowed = ["active", "inactive", "pending", "archived"]
        if value not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        return value

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "record_id": "rec-001",
                    "name": "Jane Smith",
                    "email": "jane.smith@example.com",
                    "status": "active",
                    "score": 87.5,
                    "is_active": True,
                    "created_at": "2024-01-15T10:30:00",
                    "tags": ["vip", "verified"]
                }
            ]
        }
    }


# --- sub-record model (mirrors collection_2 / table_2) ---

class SubRecordModel(BaseModel):
    sub_record_id: str = Field(..., min_length=1, description="unique id for the sub-record")
    record_id: str     = Field(..., description="id of the parent record in collection_1")
    description: str   = Field("", max_length=500)
    value: float       = Field(0.0, description="numeric value associated with this record")
    category: str      = Field("general", description="category label")
    processed_at: str  = Field("", description="iso format timestamp when this was processed")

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
                    "sub_record_id": "sub-001",
                    "record_id": "rec-001",
                    "description": "first batch result",
                    "value": 42.0,
                    "category": "batch",
                    "processed_at": "2024-01-15T10:31:00"
                }
            ]
        }
    }


# --- kafka message wrapper (what the consumer receives from the topic) ---

class KafkaMessageModel(BaseModel):
    message_id: str              = Field(..., description="unique kafka message id")
    payload: dict                = Field(..., description="the actual message data")
    source: Optional[str]        = Field(None, description="which service sent this message")
    sent_at: str                 = Field("", description="iso timestamp from the producer")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message_id": "msg-0001",
                    "payload": {"record_id": "rec-001", "name": "Jane Smith"},
                    "source": "producer_only",
                    "sent_at": "2024-01-15T10:29:55"
                }
            ]
        }
    }
