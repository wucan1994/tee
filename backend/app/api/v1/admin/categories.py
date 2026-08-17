from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.admin import Admin
from app.models.product import Category
from app.schemas.product import CategoryCreate, CategoryOut, CategoryUpdate

router = APIRouter(prefix="/admin/categories", tags=["管理-分类"])


@router.get("", response_model=list[CategoryOut])
async def list_categories(admin: Admin = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    rows = await db.scalars(select(Category).order_by(Category.sort))
    return rows.all()


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
async def create_category(
    body: CategoryCreate,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    cat = Category(**body.model_dump())
    db.add(cat)
    await db.flush()
    return cat


@router.put("/{cat_id}", response_model=CategoryOut)
async def update_category(
    cat_id: int,
    body: CategoryUpdate,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    cat = await db.scalar(select(Category).where(Category.id == cat_id))
    if not cat:
        raise HTTPException(status_code=404, detail="分类不存在")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(cat, field, value)
    return cat


@router.delete("/{cat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    cat_id: int,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    cat = await db.scalar(select(Category).where(Category.id == cat_id))
    if not cat:
        raise HTTPException(status_code=404, detail="分类不存在")
    await db.delete(cat)
