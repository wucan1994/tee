from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.admin import Admin
from app.models.product import Product, ProductImage, ProductSku
from app.schemas.product import ProductCreate, ProductDetail, ProductUpdate

router = APIRouter(prefix="/admin/products", tags=["管理-商品"])


@router.get("", response_model=list[ProductDetail])
async def list_products(
    category_id: int | None = Query(None),
    status_filter: str | None = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Product)
        .options(selectinload(Product.skus), selectinload(Product.images))
        .order_by(Product.sort, Product.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    if category_id:
        stmt = stmt.where(Product.category_id == category_id)
    if status_filter:
        stmt = stmt.where(Product.status == status_filter)

    rows = await db.scalars(stmt)
    return rows.all()


@router.post("", response_model=ProductDetail, status_code=status.HTTP_201_CREATED)
async def create_product(
    body: ProductCreate,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    product = Product(
        category_id=body.category_id,
        name=body.name,
        description=body.description,
        cover_image=body.cover_image,
        status=body.status,
        sort=body.sort,
    )
    db.add(product)
    await db.flush()

    for sku_data in body.skus:
        db.add(ProductSku(product_id=product.id, **sku_data.model_dump()))

    for idx, url in enumerate(body.image_urls):
        db.add(ProductImage(product_id=product.id, url=url, sort=idx))

    await db.flush()

    return await db.scalar(
        select(Product)
        .where(Product.id == product.id)
        .options(selectinload(Product.skus), selectinload(Product.images))
    )


@router.put("/{product_id}", response_model=ProductDetail)
async def update_product(
    product_id: int,
    body: ProductUpdate,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    product = await db.scalar(
        select(Product)
        .where(Product.id == product_id)
        .options(selectinload(Product.skus), selectinload(Product.images))
    )
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")

    for field, value in body.model_dump(exclude_none=True).items():
        setattr(product, field, value)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    product = await db.scalar(select(Product).where(Product.id == product_id))
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    await db.delete(product)


from pydantic import BaseModel

class ProductStatusUpdate(BaseModel):
    status: str

@router.patch("/{product_id}/status", response_model=ProductDetail)
async def update_product_status(
    product_id: int,
    body: ProductStatusUpdate,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    product = await db.scalar(
        select(Product)
        .where(Product.id == product_id)
        .options(selectinload(Product.skus), selectinload(Product.images))
    )
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    product.status = body.status
    await db.flush()
    return product


class SkuStockUpdate(BaseModel):
    stock: int

@router.put("/{product_id}/skus/{sku_id}/stock", status_code=status.HTTP_200_OK)
async def update_sku_stock(
    product_id: int,
    sku_id: int,
    body: SkuStockUpdate,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    sku = await db.scalar(select(ProductSku).where(ProductSku.id == sku_id, ProductSku.product_id == product_id))
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    
    sku.stock = body.stock
    await db.flush()
    return {"message": "库存已更新", "stock": sku.stock}
