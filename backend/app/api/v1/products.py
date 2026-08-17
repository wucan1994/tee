from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.product import Category, Product, ProductSku
from app.schemas.product import CategoryOut, ProductDetail, ProductListItem

router = APIRouter(prefix="/products", tags=["商品"])
cat_router = APIRouter(prefix="/categories", tags=["分类"])


@cat_router.get("", response_model=list[CategoryOut])
async def list_categories(db: AsyncSession = Depends(get_db)):
    rows = await db.scalars(
        select(Category).where(Category.is_visible == 1).order_by(Category.sort)
    )
    return rows.all()


@router.get("", response_model=list[ProductListItem])
async def list_products(
    category_id: int | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Product)
        .where(Product.status == "on_sale")
        .options(selectinload(Product.skus))
        .order_by(Product.sort, Product.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    if category_id:
        stmt = stmt.where(Product.category_id == category_id)

    rows = await db.scalars(stmt)
    result = []
    for p in rows.all():
        min_price: Decimal | None = min((s.price for s in p.skus), default=None)
        item = ProductListItem.model_validate(p)
        item.min_price = min_price
        result.append(item)
    return result


@router.get("/{product_id}", response_model=ProductDetail)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await db.scalar(
        select(Product)
        .where(Product.id == product_id, Product.status == "on_sale")
        .options(selectinload(Product.skus), selectinload(Product.images))
    )
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="商品不存在")
    return product
