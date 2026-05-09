from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class SiteCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class SiteOut(BaseModel):
    id: UUID
    name: str
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentOut(BaseModel):
    id: int
    filename: str
    mime_type: str
    char_count: int
    uploaded_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    session_id: UUID | None = None
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    session_id: UUID
    reply: str


class MessageOut(BaseModel):
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class HistoryOut(BaseModel):
    session_id: UUID
    messages: list[MessageOut]
