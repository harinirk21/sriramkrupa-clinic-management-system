# Copyright 2024-2026 Bodapati Bharat Chandra
# Licensed under the Apache License, Version 2.0
# https://www.apache.org/licenses/LICENSE-2.0

import hmac as hmac_module
import hashlib
import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import datetime, timezone
from pydantic import BaseModel
from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.core.config import settings
from app.models.user import User
from app.models.appointment import Appointment
from app.models.billing import Bill
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentResponse

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post("", response_model=AppointmentResponse, status_code=201)
async def create_appointment(data: AppointmentCreate, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    # Auto-assign token number for the day
    result = await db.execute(
        select(func.count()).where(
            Appointment.appointment_date == data.appointment_date,
            Appointment.doctor_id == data.doctor_id,
        )
    )
    token = (result.scalar() or 0) + 1

    appt = Appointment(**data.model_dump(), token_number=token)
    db.add(appt)
    await db.commit()
    await db.refresh(appt)
    return appt


@router.get("", response_model=list[AppointmentResponse])
async def list_appointments(
    patient_id: Optional[int] = Query(None),
    doctor_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    date: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = select(Appointment)
    if patient_id:
        q = q.where(Appointment.patient_id == patient_id)
    if doctor_id:
        q = q.where(Appointment.doctor_id == doctor_id)
    if status:
        q = q.where(Appointment.status == status)
    if date:
        q = q.where(Appointment.appointment_date == date)
    result = await db.execute(q.order_by(Appointment.appointment_date.desc()))
    return result.scalars().all()


@router.get("/{appt_id}", response_model=AppointmentResponse)
async def get_appointment(appt_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(Appointment).where(Appointment.id == appt_id))
    appt = result.scalar_one_or_none()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appt


@router.patch("/{appt_id}", response_model=AppointmentResponse)
async def update_appointment(appt_id: int, data: AppointmentUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(Appointment).where(Appointment.id == appt_id))
    appt = result.scalar_one_or_none()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(appt, k, v)
    await db.commit()
    await db.refresh(appt)
    return appt


@router.delete("/{appt_id}", status_code=204)
async def cancel_appointment(appt_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    result = await db.execute(select(Appointment).where(Appointment.id == appt_id))
    appt = result.scalar_one_or_none()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    appt.status = "CANCELLED"
    await db.commit()



