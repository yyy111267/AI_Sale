from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ConversationBase(BaseModel):
    content: str
    sender: str  # sales/customer


class ConversationCreate(ConversationBase):
    customer_id: int
    sentiment: Optional[str] = None
    intent: Optional[str] = None
    ai_suggestion: Optional[str] = None


class ConversationResponse(ConversationBase):
    id: int
    customer_id: int
    sentiment: Optional[str] = None
    intent: Optional[str] = None
    ai_suggestion: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
