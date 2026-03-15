"""
pydantic models for the consumer_only_api service
gets: incoming request data and database rows
gives: validated typed objects for api request/response
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


class IncomingRecordModel(BaseModel):
    record_id: str  = Field(..., min_length=1)
    name: str       = Field(..., min_length=1, max_length=200)
    email: EmailStr
    status: str     = "active"
    score: float    = Field(0.0, ge=0.0, le=100.0)
    is_active: bool = True
    created_at: str = ""

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value):
        if not value.strip():
            raise ValueError("name cannot be empty or whitespace only")
        return value.strip()


class HealthResponse(BaseModel):
    status: str
    service: str
    mongo: str   = "unknown"
    mysql: str   = "unknown"
    elastic: str = "unknown"
    redis: str   = "unknown"
