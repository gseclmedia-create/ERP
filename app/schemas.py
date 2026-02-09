from datetime import datetime
from pydantic import BaseModel, Field


class NominationBase(BaseModel):
    employee_id: str = Field(..., examples=["EMP-001"])
    nominee_name: str
    relationship: str
    nomination_type: str = Field(..., examples=["CPF", "General"])
    share_percentage: int = Field(..., ge=0, le=100)


class NominationCreate(NominationBase):
    pass


class NominationUpdate(BaseModel):
    nominee_name: str | None = None
    relationship: str | None = None
    nomination_type: str | None = None
    share_percentage: int | None = Field(None, ge=0, le=100)


class NominationAdminUpdate(BaseModel):
    status: str | None = Field(default=None, examples=["approved", "rejected"])
    admin_notes: str | None = None
    approved_by: str | None = None


class NominationOut(NominationBase):
    id: int
    status: str
    submitted_at: datetime
    approved_at: datetime | None
    approved_by: str | None
    admin_notes: str | None

    class Config:
        from_attributes = True
