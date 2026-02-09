from datetime import datetime
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

from .db import Base, SessionLocal, engine
from .models import Nomination
from .schemas import (
    NominationAdminUpdate,
    NominationCreate,
    NominationOut,
    NominationUpdate,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ERP Nomination Module")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/nominations", response_model=NominationOut)
def create_nomination(payload: NominationCreate, db: Session = Depends(get_db)):
    nomination = Nomination(**payload.model_dump(), status="pending")
    db.add(nomination)
    db.commit()
    db.refresh(nomination)
    return nomination


@app.get("/nominations", response_model=list[NominationOut])
def list_nominations(
    employee_id: str = Query(..., description="Employee identifier"),
    db: Session = Depends(get_db),
):
    return (
        db.query(Nomination)
        .filter(Nomination.employee_id == employee_id)
        .order_by(Nomination.submitted_at.desc())
        .all()
    )


@app.patch("/nominations/{nomination_id}", response_model=NominationOut)
def update_nomination(
    nomination_id: int,
    payload: NominationUpdate,
    db: Session = Depends(get_db),
):
    nomination = db.get(Nomination, nomination_id)
    if not nomination:
        raise HTTPException(status_code=404, detail="Nomination not found")
    if nomination.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending nominations can be edited")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(nomination, key, value)
    db.commit()
    db.refresh(nomination)
    return nomination


@app.get("/admin/nominations", response_model=list[NominationOut])
def admin_list_nominations(
    status: str | None = Query(default=None, description="Filter by status"),
    db: Session = Depends(get_db),
):
    query = db.query(Nomination)
    if status:
        query = query.filter(Nomination.status == status)
    return query.order_by(Nomination.submitted_at.desc()).all()


@app.patch("/admin/nominations/{nomination_id}", response_model=NominationOut)
def admin_update_nomination(
    nomination_id: int,
    payload: NominationAdminUpdate,
    db: Session = Depends(get_db),
):
    nomination = db.get(Nomination, nomination_id)
    if not nomination:
        raise HTTPException(status_code=404, detail="Nomination not found")
    data = payload.model_dump(exclude_unset=True)
    if "status" in data:
        if data["status"] not in {"approved", "rejected", "pending"}:
            raise HTTPException(status_code=400, detail="Invalid status")
        nomination.status = data["status"]
        if data["status"] in {"approved", "rejected"}:
            nomination.approved_at = datetime.utcnow()
    if "approved_by" in data:
        nomination.approved_by = data["approved_by"]
    if "admin_notes" in data:
        nomination.admin_notes = data["admin_notes"]
    db.commit()
    db.refresh(nomination)
    return nomination
