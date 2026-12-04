"""Shapes of the data the API accepts and returns."""

from typing import Literal, Optional

from pydantic import BaseModel, Field

Status = Literal["saved", "applied", "interview", "offer", "rejected"]


class JobCreate(BaseModel):
    company: str = Field(min_length=1)
    title: str = Field(min_length=1)
    url: Optional[str] = None
    description: Optional[str] = None
    status: Status = "saved"


class JobUpdate(BaseModel):
    """Every field is optional: send only what you want to change."""

    company: Optional[str] = Field(default=None, min_length=1)
    title: Optional[str] = Field(default=None, min_length=1)
    url: Optional[str] = None
    description: Optional[str] = None
    status: Optional[Status] = None


class Job(BaseModel):
    id: int
    company: str
    title: str
    url: Optional[str]
    description: Optional[str]
    status: Status
    created_at: str
    updated_at: str
