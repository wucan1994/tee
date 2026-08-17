from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.redis import get_redis
from app.models.product import Product, ProductSku
from app.models.user import User
from app.schemas.cart import CartAddRequest, CartOut, CartItemOut, CartUpdateRequest

router = APIRouter(prefix="/cart", tags=["购物车"])


@router.get("", response_model=CartOut)
async def get_cart(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    redis = await get_redis()
    cart_data = await redis.hgetall(f"cart:{user.id}")

    items = []
    total = Decimal("0")

    for sku_id_str, qty_str in cart_data.items():
        sku_id = int(sku_id_str)
        quantity = int(qty_str)
        sku = await db.scalar(
            select(ProductSku).where(ProductSku.id == sku_id)
        )
        if not sku:
            continue
        product = await db.scalar(
            select(Product).where(Product.id == sku.product_id)
        )
        if not product:
            continue

        subtotal = sku.price * quantity
        total += Decimal(str(subtotal))
        items.append(
            CartItemOut(
                sku_id=sku_id,
                quantity=quantity,
                product_name=product.name,
                spec_name=sku.spec_name,
                price=sku.price,
                cover_image=product.cover_image,
                stock=sku.stock,
            )
        )

    return CartOut(items=items, total_amount=total)


@router.post("", status_code=status.HTTP_200_OK)
async def add_to_cart(
    body: CartAddRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if body.quantity <= 0:
        raise HTTPException(status_code=400, detail="数量必须大于0")

    sku = await db.scalar(select(ProductSku).where(ProductSku.id == body.sku_id))
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    if sku.stock < body.quantity:
        raise HTTPException(status_code=400, detail="库存不足")

    redis = await get_redis()
    cart_key = f"cart:{user.id}"
    current = await redis.hget(cart_key, str(body.sku_id))
    new_qty = (int(current) if current else 0) + body.quantity

    if new_qty > sku.stock:
        raise HTTPException(status_code=400, detail="超出库存数量")

    await redis.hset(cart_key, str(body.sku_id), new_qty)
    return {"message": "已加入购物车"}


@router.put("/{sku_id}")
async def update_cart_item(
    sku_id: int,
    body: CartUpdateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if body.quantity <= 0:
        raise HTTPException(status_code=400, detail="数量必须大于0")

    sku = await db.scalar(select(ProductSku).where(ProductSku.id == sku_id))
    if not sku:
        raise HTTPException(status_code=404, detail="SKU不存在")
    if body.quantity > sku.stock:
        raise HTTPException(status_code=400, detail="库存不足")

    redis = await get_redis()
    await redis.hset(f"cart:{user.id}", str(sku_id), body.quantity)
    return {"message": "已更新"}


@router.delete("/{sku_id}")
async def remove_from_cart(sku_id: int, user: User = Depends(get_current_user)):
    redis = await get_redis()
    await redis.hdel(f"cart:{user.id}", str(sku_id))
    return {"message": "已移除"}
