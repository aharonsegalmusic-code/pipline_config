"""
pydantic models for the streamlit_dashboard service
gets: data from databases
gives: validated typed objects used for display and filtering
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


class RecordModel(BaseModel):
    record_id: str  = Field(..., min_length=1, description="unique identifier")
    name: str       = Field(..., min_length=1, max_length=200)
    email: EmailStr
    status: str     = "active"
    score: float    = Field(0.0, ge=0.0, le=100.0)
    is_active: bool = True
    created_at: str = ""
    tags: list[str] = Field(default_factory=list)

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
                    "email": "jane@example.com",
                    "status": "active",
                    "score": 87.5,
                    "is_active": True,
                    "created_at": "2024-01-15T10:30:00",
                    "tags": ["vip", "verified"]
                }
            ]
        }
    }


class SubRecordModel(BaseModel):
    sub_record_id: str = Field(..., min_length=1)
    record_id: str     = Field(..., description="parent record id")
    description: str   = ""
    value: float       = Field(0.0)
    category: str      = "general"
    processed_at: str  = ""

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
                    "description": "first result",
                    "value": 42.0,
                    "category": "batch",
                    "processed_at": "2024-01-15T10:31:00"
                }
            ]
        }
    }


class LogEntryModel(BaseModel):
    timestamp: str
    level: str
    service: Optional[str] = None
    logger: str            = ""
    message: str           = ""
