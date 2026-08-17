from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.admin import Admin
from app.models.user import User
from app.schemas.auth import UserInfo

router = APIRouter(prefix="/admin/users", tags=["管理-用户"])


@router.get("", response_model=list[UserInfo])
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    rows = await db.scalars(
        select(User).order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    return rows.all()


@router.post("/{user_id}/disable", status_code=status.HTTP_200_OK)
async def disable_user(
    user_id: int,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.status = 0
    return {"message": "用户已禁用"}


@router.post("/{user_id}/enable", status_code=status.HTTP_200_OK)
async def enable_user(
    user_id: int,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.status = 1
    return {"message": "用户已启用"}
