# app/api/v1/endpoints/assets.py
from __future__ import annotations
from datetime import date
from typing import List
import calendar

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user, get_current_company
from app.models.user import User
from app.models.company import Company
from app.models.asset import Asset
from app.schemas.asset import AssetCreate, AssetOut, AssetUpdate

router = APIRouter(prefix="/assets", tags=["Assets"])

def add_months(sourcedate: date, months: int) -> date:
    """Helper to add months to a date without python-dateutil."""
    month = sourcedate.month - 1 + months
    year = sourcedate.year + month // 12
    month = month % 12 + 1
    day = min(sourcedate.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)

def format_date(d: date) -> str:
    return d.strftime("%d %b %Y")

def serialize_asset(a: Asset) -> dict:
    return {
        "id": a.id,
        "asset_tag": a.asset_tag,
        "name": a.name,
        "employee_name": a.employee_name,
        "employee_id_str": a.employee_id_str,
        "employee_email": a.employee_email,
        "categories": a.categories,
        "items": a.items,
        "purchase_date_str": format_date(a.purchase_date),
        "end_date_str": format_date(a.end_date),
        "warranty_str": f"{a.warranty_months} months",
        "status": a.status,
    }

@router.get("", response_model=List[AssetOut])
async def list_assets(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company: Company = Depends(get_current_company),
):
    stmt = select(Asset).where(Asset.company_id == company.id).order_by(Asset.created_at.desc())
    result = await db.execute(stmt)
    assets = result.scalars().all()
    return [serialize_asset(a) for a in assets]

@router.post("", response_model=List[AssetOut], status_code=status.HTTP_201_CREATED)
async def create_assets(
    payload: AssetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company: Company = Depends(get_current_company),
):
    if not payload.items:
        raise HTTPException(400, "At least one item is required")

    end_d = add_months(payload.purchase_date, payload.warranty_months)
    created_assets = []
    
    for i, item in enumerate(payload.items):
        tag = f"AST-{int(payload.purchase_date.strftime('%Y%m%d'))}{i+1 if i > 0 else ''}"
        
        new_asset = Asset(
            company_id=company.id,
            asset_tag=tag,
            name=item,
            employee_name=payload.employee_name.strip(),
            employee_id_str=payload.employee_id_str.strip(),
            employee_email=payload.employee_email.strip(),
            categories=payload.categories,
            items=[item],
            purchase_date=payload.purchase_date,
            warranty_months=payload.warranty_months,
            end_date=end_d,
            status=payload.status,
        )
        db.add(new_asset)
        created_assets.append(new_asset)
    
    await db.commit()
    for asset in created_assets:
        await db.refresh(asset)
        
    return [serialize_asset(a) for a in created_assets]

@router.put("/{asset_id}", response_model=AssetOut)
async def update_asset(
    asset_id: int,
    payload: AssetUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company: Company = Depends(get_current_company),
):
    stmt = select(Asset).where(Asset.id == asset_id, Asset.company_id == company.id)
    asset = (await db.execute(stmt)).scalar_one_or_none()
    if not asset:
        raise HTTPException(404, "Asset not found")

    end_d = add_months(payload.purchase_date, payload.warranty_months)

    asset.name = payload.items[0] if payload.items else asset.name
    asset.employee_name = payload.employee_name.strip()
    asset.employee_id_str = payload.employee_id_str.strip()
    asset.employee_email = payload.employee_email.strip()
    asset.categories = payload.categories
    asset.items = payload.items
    asset.purchase_date = payload.purchase_date
    asset.warranty_months = payload.warranty_months
    asset.end_date = end_d
    asset.status = payload.status

    await db.commit()
    await db.refresh(asset)
    
    return serialize_asset(asset)

@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_asset(
    asset_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    company: Company = Depends(get_current_company),
):
    stmt = select(Asset).where(Asset.id == asset_id, Asset.company_id == company.id)
    asset = (await db.execute(stmt)).scalar_one_or_none()
    if not asset:
        raise HTTPException(404, "Asset not found")
        
    await db.delete(asset)
    await db.commit()
    return None