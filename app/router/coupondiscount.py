from fastapi import FastAPI,Depends,status,HTTPException
from fastapi.routing import APIRouter
from sqlalchemy import delete
from sqlalchemy.orm import selectinload
from sqlalchemy.future import select
from ..database.database import get_DB
from ..authentication.authentication import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from ..database.model import Coupon
from ..database.schema import DiscountCreate,CouponCreate,CouponBase,CouponUpdate,Login
from typing import List,Optional
router = APIRouter(
    prefix='/coupons',
    tags=['Coupons']
)

@router.post("/", response_model=CouponBase, status_code=status.HTTP_201_CREATED)
async def create_coupon(coupon_data: CouponCreate, db: AsyncSession = Depends(get_DB)):
    new_coupon = Coupon(**coupon_data.dict())
    db.add(new_coupon)
    await db.commit()
    await db.refresh(new_coupon)
    return new_coupon

@router.get('',response_model=List[CouponBase])
async def get_all_coupons(db: AsyncSession = Depends(get_DB)):
    result = await db.execute(select(Coupon).options(selectinload(Coupon.discounts)))
    coupons = result.scalars().all()
    return coupons

@router.get("/{coupon_id}", response_model=CouponBase)
async def get_coupon_by_id(coupon_id: int, db: AsyncSession = Depends(get_DB)):
    result = await db.execute(
        select(Coupon)
        .options(selectinload(Coupon.discounts))
        .where(Coupon.coupon_id == coupon_id)
    )
    coupon = result.scalars().first()
    if not coupon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found")
    return coupon


@router.put("/{coupon_id}", response_model=CouponBase)
async def update_coupon(coupon_id: int, coupon_data: CouponUpdate, db: AsyncSession = Depends(get_DB)):
    query = select(Coupon).options(selectinload(Coupon.discounts)).where(Coupon.coupon_id == coupon_id)
    result = await db.execute(query)
    coupon = result.scalars().first()
    if not coupon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found")

    for key, value in coupon_data.dict(exclude_unset=True).items():
        setattr(coupon, key, value)
    await db.commit()
    await db.refresh(coupon)
    return coupon

@router.delete("/{coupon_id}", status_code=status.HTTP_200_OK)
async def delete_coupon(coupon_id: int, db: AsyncSession = Depends(get_DB)):
    result = await db.execute(select(Coupon).where(Coupon.coupon_id == coupon_id))
    coupon = result.scalars().first()
    if not coupon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found")
    await db.delete(coupon)
    await db.commit()
    return {"detail": "Coupon deleted successfully"}