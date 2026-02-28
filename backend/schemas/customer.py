from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CustomerBase(BaseModel):
    name: str
    website: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    financing: Optional[str] = None
    status: Optional[str] = "New Lead"
    current_stage: Optional[str] = "L1"


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    size: Optional[str] = None
    financing: Optional[str] = None
    status: Optional[str] = None
    current_stage: Optional[str] = None
    ai_score: Optional[int] = Field(None, ge=0, le=100)
    win_rate: Optional[float] = Field(None, ge=0.0, le=1.0)
    assigned_to: Optional[str] = None
    expected_revenue: Optional[float] = None
    close_date: Optional[datetime] = None


class CustomerResponse(CustomerBase):
    id: int
    ai_score: Optional[int] = 0
    win_rate: Optional[float] = 0.0
    assigned_to: Optional[str] = None
    expected_revenue: Optional[float] = None
    close_date: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
