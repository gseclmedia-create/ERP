# ERP Nomination Module

This module provides employee nomination details for CPF and other generalized nomination types. Employees can submit or update nominations while they are pending, and admins can review, approve, or reject them.

## Features
- Employee submission of nomination details (CPF or any general nomination type)
- Employee edits while nomination is pending
- Admin listing and approval/rejection updates

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## API endpoints
- `POST /nominations` Create a nomination (employee)
- `GET /nominations?employee_id=EMP-001` List employee nominations
- `PATCH /nominations/{id}` Update a pending nomination (employee)
- `GET /admin/nominations?status=pending` List nominations (admin)
- `PATCH /admin/nominations/{id}` Approve/reject/update nomination (admin)
