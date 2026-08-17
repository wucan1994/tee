"""
订单业务逻辑：
- 创建订单（Redis 库存预占 + 商品快照 + 地址快照）
- 取消订单（回滚 Redis 库存）
- 确认收货
- 申请退款
"""

import random
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import get_redis
from app.models.order import Logistics, Order, OrderItem
from app.models.product import ProductSku
from app.models.user import Address


def _gen_order_no() -> str:
    now = datetime.now()
    return now.strftime("%Y%m%d%H%M%S") + str(random.randint(100000, 999999))


async def _reserve_stock(sku_id: int, quantity: int) -> bool:
    """Redis 乐观锁预占库存，成功返回 True，库存不足返回 False。"""
    redis = await get_redis()
    stock_key = f"stock:{sku_id}"

    for _ in range(3):  # 最多重试 3 次
        async with redis.pipeline(transaction=True) as pipe:
            try:
                await pipe.watch(stock_key)
                current = await pipe.get(stock_key)
                if current is None:
                    # 首次访问，从 MySQL 加载（调用方负责保证）
                    await pipe.unwatch()
                    return False
                if int(current) < quantity:
                    await pipe.unwatch()
                    return False
                pipe.multi()
                pipe.decrby(stock_key, quantity)
                await pipe.execute()
                return True
            except Exception:
                continue
    return False


async def _release_stock(sku_id: int, quantity: int) -> None:
    """回滚 Redis 库存。"""
    redis = await get_redis()
    await redis.incrby(f"stock:{sku_id}", quantity)


async def _ensure_redis_stock(sku_id: int, db_stock: int) -> None:
    """确保 Redis 库存 key 存在（若不存在则从 MySQL 同步）。"""
    redis = await get_redis()
    key = f"stock:{sku_id}"
    exists = await redis.exists(key)
    if not exists:
        await redis.set(key, db_stock)


async def create_order(
    db: AsyncSession,
    user_id: int,
    address_id: int,
    sku_ids: list[int],
    remark: str | None,
) -> Order:
    """
    创建订单：
    1. 校验地址
    2. 从购物车取出指定 SKU
    3. Redis 预占库存
    4. 写 orders + order_items
    5. 清除购物车对应 SKU
    """
    # 1. 查地址
    addr_row = await db.scalar(
        select(Address).where(Address.id == address_id, Address.user_id == user_id)
    )
    if not addr_row:
        raise ValueError("地址不存在")

    address_snapshot = {
        "name": addr_row.name,
        "phone": addr_row.phone,
        "province": addr_row.province,
        "city": addr_row.city,
        "district": addr_row.district,
        "detail": addr_row.detail,
    }

    # 2. 查 Redis 购物车
    redis = await get_redis()
    cart_key = f"cart:{user_id}"
    cart_data = await redis.hgetall(cart_key)

    items_to_order: list[dict] = []
    reserved_skus: list[tuple[int, int]] = []  # 用于失败时回滚

    try:
        for sku_id in sku_ids:
            qty_str = cart_data.get(str(sku_id))
            if not qty_str:
                raise ValueError(f"SKU {sku_id} 不在购物车中")
            quantity = int(qty_str)

            # 查 SKU + 商品信息
            sku = await db.scalar(
                select(ProductSku).where(ProductSku.id == sku_id)
            )
            if not sku:
                raise ValueError(f"SKU {sku_id} 不存在")

            # 确保 Redis 库存 key 存在
            await _ensure_redis_stock(sku_id, sku.stock)

            # Redis 预占
            ok = await _reserve_stock(sku_id, quantity)
            if not ok:
                raise ValueError(f"商品库存不足（SKU {sku_id}）")
            reserved_skus.append((sku_id, quantity))

            # 查商品名称
            from app.models.product import Product
            product = await db.scalar(
                select(Product).where(Product.id == sku.product_id)
            )
            product_snapshot = {
                "product_name": product.name if product else "",
                "spec_name": sku.spec_name,
                "cover_image": product.cover_image if product else "",
                "price": float(sku.price),
            }

            items_to_order.append({
                "sku_id": sku_id,
                "product_id": sku.product_id,
                "quantity": quantity,
                "price": sku.price,
                "product_snapshot": product_snapshot,
            })

    except Exception:
        # 回滚已预占的库存
        for sid, qty in reserved_skus:
            await _release_stock(sid, qty)
        raise

    # 3. 计算金额
    total = sum(item["price"] * item["quantity"] for item in items_to_order)
    order_no = _gen_order_no()

    # 4. 写数据库
    order = Order(
        order_no=order_no,
        user_id=user_id,
        address_snapshot=address_snapshot,
        total_amount=total,
        pay_amount=total,
        status="pending",
        remark=remark,
    )
    db.add(order)
    await db.flush()  # 获取 order.id

    for item in items_to_order:
        db.add(
            OrderItem(
                order_id=order.id,
                order_no=order_no,
                product_id=item["product_id"],
                sku_id=item["sku_id"],
                product_snapshot=item["product_snapshot"],
                quantity=item["quantity"],
                price=item["price"],
            )
        )

    # 5. 清除购物车中已下单的 SKU
    if sku_ids:
        await redis.hdel(cart_key, *[str(s) for s in sku_ids])

    await db.flush()
    return order


async def cancel_order(db: AsyncSession, order: Order, user_id: int | None = None) -> None:
    """取消订单，回滚 Redis + MySQL 库存。"""
    if order.status != "pending":
        raise ValueError("只有待付款订单可以取消")
    if user_id and order.user_id != user_id:
        raise ValueError("无权操作此订单")

    items = order.items
    for item in items:
        await _release_stock(item.sku_id, item.quantity)

    order.status = "cancelled"
    order.cancel_time = datetime.now(timezone.utc)


async def confirm_order(db: AsyncSession, order: Order, user_id: int) -> None:
    """用户确认收货。"""
    if order.user_id != user_id:
        raise ValueError("无权操作此订单")
    if order.status != "shipped":
        raise ValueError("只有已发货订单可以确认收货")
    order.status = "completed"
    order.complete_time = datetime.now(timezone.utc)


async def apply_refund(
    db: AsyncSession, order: Order, user_id: int, reason: str, images: list[str]
) -> None:
    """申请退款。"""
    if order.user_id != user_id:
        raise ValueError("无权操作此订单")
    if order.status not in ("paid", "shipped"):
        raise ValueError("当前状态不支持申请退款")
    order.status = "refund_applying"
    order.refund_reason = reason
    order.refund_images = images
    order.refund_apply_time = datetime.now(timezone.utc)


async def admin_ship_order(db: AsyncSession, order: Order, company_code: str, company_name: str, tracking_no: str) -> None:
    """管理员发货。"""
    if order.status != "paid":
        raise ValueError("只有待发货订单可以发货")
    now = datetime.now(timezone.utc)
    order.status = "shipped"
    order.ship_time = now

    db.add(
        Logistics(
            order_id=order.id,
            order_no=order.order_no,
            company_code=company_code,
            company_name=company_name,
            tracking_no=tracking_no,
            shipped_at=now,
        )
    )


async def admin_approve_refund(db: AsyncSession, order: Order) -> None:
    """管理员同意退款（MVP：直接标记已退款，真实场景需调微信退款 API）。"""
    if order.status != "refund_applying":
        raise ValueError("订单状态不是退款申请中")
    now = datetime.now(timezone.utc)
    # MVP: 跳过微信退款 API，直接回滚库存并更新状态
    for item in order.items:
        await _release_stock(item.sku_id, item.quantity)
        # MySQL 回滚库存
        sku = await db.scalar(select(ProductSku).where(ProductSku.id == item.sku_id))
        if sku:
            sku.stock = sku.stock + item.quantity

    order.status = "refunded"
    order.refund_time = now


async def admin_reject_refund(db: AsyncSession, order: Order, reason: str) -> None:
    """管理员拒绝退款，恢复至原状态。"""
    if order.status != "refund_applying":
        raise ValueError("订单状态不是退款申请中")
    # 根据 ship_time 判断原状态
    order.status = "shipped" if order.ship_time else "paid"
    order.reject_reason = reason
