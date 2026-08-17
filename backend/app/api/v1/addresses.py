from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import Address, User
from app.schemas.order import AddressCreate, AddressOut, AddressUpdate

router = APIRouter(prefix="/addresses", tags=["收货地址"])


@router.get("", response_model=list[AddressOut])
async def list_addresses(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = await db.scalars(
        select(Address).where(Address.user_id == user.id).order_by(Address.is_default.desc(), Address.id)
    )
    return rows.all()


@router.post("", response_model=AddressOut, status_code=status.HTTP_201_CREATED)
async def create_address(
    body: AddressCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if body.is_default:
        # 取消其他默认地址
        rows = await db.scalars(select(Address).where(Address.user_id == user.id, Address.is_default == 1))
        for a in rows.all():
            a.is_default = 0

    addr = Address(user_id=user.id, **body.model_dump())
    db.add(addr)
    await db.flush()
    return addr


@router.put("/{address_id}", response_model=AddressOut)
async def update_address(
    address_id: int,
    body: AddressUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    addr = await db.scalar(
        select(Address).where(Address.id == address_id, Address.user_id == user.id)
    )
    if not addr:
        raise HTTPException(status_code=404, detail="地址不存在")

    if body.is_default:
        rows = await db.scalars(select(Address).where(Address.user_id == user.id, Address.is_default == 1))
        for a in rows.all():
            a.is_default = 0

    for field, value in body.model_dump(exclude_none=True).items():
        setattr(addr, field, value)
    return addr


@router.delete("/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_address(
    address_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    addr = await db.scalar(
        select(Address).where(Address.id == address_id, Address.user_id == user.id)
    )
    if not addr:
        raise HTTPException(status_code=404, detail="地址不存在")
    await db.delete(addr)
