"""Pydantic request and response schemas."""
from typing import Literal
from pydantic import BaseModel, Field

Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "done"]


class TicketCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    priority: Priority = "medium"


class TicketUpdate(BaseModel):
    status: Status | None = None
    priority: Priority | None = None


class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    priority: Priority
    status: Status
    created_at: str
