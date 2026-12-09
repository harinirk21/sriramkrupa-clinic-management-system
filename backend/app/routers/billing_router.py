# Copyright 2024-2026 Bodapati Bharat Chandra
# Licensed under the Apache License, Version 2.0
# https://www.apache.org/licenses/LICENSE-2.0

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from datetime import datetime, timezone
from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.models.user import User
from app.models.billing import Bill
from app.schemas.billing import BillCreate, BillUpdate, BillResponse

router = APIRouter(prefix="/billing", tags=["Billing"])


def _gen_bill_number() -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return f"BILL-{ts}"


@router.post("", response_model=BillResponse, status_code=201)
async def create_bill(data: BillCreate, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles("ADMIN", "RECEPTION"))):
    bill = Bill(**data.model_dump(), bill_number=_gen_bill_number())
    db.add(bill)
    await db.commit()
    await db.refresh(bill)
    return bill


@router.get("", response_model=list[BillResponse])
async def list_bills(
    patient_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = select(Bill)
    if patient_id:
        q = q.where(Bill.patient_id == patient_id)
    if status:
        q = q.where(Bill.status == status)
    result = await db.execute(q.order_by(Bill.created_at.desc()))
    return result.scalars().all()


@router.get("/{bill_id}", response_model=BillResponse)
async def get_bill(bill_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(Bill).where(Bill.id == bill_id))
    bill = result.scalar_one_or_none()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    return bill


@router.patch("/{bill_id}", response_model=BillResponse)
async def update_bill(bill_id: int, data: BillUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(require_roles("ADMIN", "RECEPTION"))):
    result = await db.execute(select(Bill).where(Bill.id == bill_id))
    bill = result.scalar_one_or_none()
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(bill, k, v)
    await db.commit()
    await db.refresh(bill)
    return bill
