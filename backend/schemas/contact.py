from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class ContactBase(BaseModel):
    name: str
    position: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    wechat: Optional[str] = None
    is_decision_maker: bool = False


class ContactCreate(ContactBase):
    customer_id: int


class ContactResponse(ContactBase):
    id: int
    customer_id: int
    created_at: datetime

    class Config:
        from_attributes = True
