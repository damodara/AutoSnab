from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class QueryRequest(BaseModel):
    cadastral_number: str = Field(..., min_length=1, max_length=50)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

    @field_validator("cadastral_number")
    def validate_cadastral_number(cls, v):
        if not v.replace(":", "").isdigit():
            raise ValueError("Cadastral number must contain only digits and colons")
        return v


class QueryResponse(BaseModel):
    result: bool
    request_id: int


class HistoryRecord(BaseModel):
    id: int
    cadastral_number: str
    latitude: float
    longitude: float
    result: Optional[bool]
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str


class UserCreate(BaseModel):
    username: str
    password: str


class UserInDB(BaseModel):
    id: int
    username: str
    hashed_password: str
