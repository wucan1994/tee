from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.admin import Admin
from app.models.banner import Banner
from app.schemas.admin import BannerCreate, BannerOut, BannerUpdate

router = APIRouter(prefix="/admin/banners", tags=["管理-Banner"])


@router.get("", response_model=list[BannerOut])
async def list_banners(admin: Admin = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    rows = await db.scalars(select(Banner).order_by(Banner.sort))
    return rows.all()


@router.post("", response_model=BannerOut, status_code=status.HTTP_201_CREATED)
async def create_banner(
    body: BannerCreate,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    banner = Banner(**body.model_dump())
    db.add(banner)
    await db.flush()
    return banner


@router.put("/{banner_id}", response_model=BannerOut)
async def update_banner(
    banner_id: int,
    body: BannerUpdate,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    banner = await db.scalar(select(Banner).where(Banner.id == banner_id))
    if not banner:
        raise HTTPException(status_code=404, detail="Banner不存在")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(banner, field, value)
    return banner


@router.delete("/{banner_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_banner(
    banner_id: int,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    banner = await db.scalar(select(Banner).where(Banner.id == banner_id))
    if not banner:
        raise HTTPException(status_code=404, detail="Banner不存在")
    await db.delete(banner)
