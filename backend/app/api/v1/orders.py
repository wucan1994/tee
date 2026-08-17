from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.order import Order
from app.models.user import User
from app.schemas.order import OrderCreate, OrderOut, RefundApplyRequest
from app.services import order as order_svc

router = APIRouter(prefix="/orders", tags=["订单"])


async def _get_user_order(order_no: str, user_id: int, db: AsyncSession) -> Order:
    order = await db.scalar(
        select(Order)
        .where(Order.order_no == order_no, Order.user_id == user_id)
        .options(selectinload(Order.items), selectinload(Order.logistics))
    )
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    return order


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
async def create_order(
    body: OrderCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        order = await order_svc.create_order(
            db=db,
            user_id=user.id,
            address_id=body.address_id,
            sku_ids=body.sku_ids,
            remark=body.remark,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 重新查询以加载关联
    return await db.scalar(
        select(Order)
        .where(Order.id == order.id)
        .options(selectinload(Order.items), selectinload(Order.logistics))
    )


@router.get("", response_model=list[OrderOut])
async def list_orders(
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Order)
        .where(Order.user_id == user.id)
        .options(selectinload(Order.items), selectinload(Order.logistics))
        .order_by(Order.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    if status:
        stmt = stmt.where(Order.status == status)
    rows = await db.scalars(stmt)
    return rows.all()


@router.get("/{order_no}", response_model=OrderOut)
async def get_order(
    order_no: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await _get_user_order(order_no, user.id, db)


@router.post("/{order_no}/cancel")
async def cancel_order(
    order_no: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    order = await _get_user_order(order_no, user.id, db)
    try:
        await order_svc.cancel_order(db, order, user_id=user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": "已取消"}


@router.post("/{order_no}/confirm")
async def confirm_order(
    order_no: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    order = await _get_user_order(order_no, user.id, db)
    try:
        await order_svc.confirm_order(db, order, user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": "已确认收货"}


@router.post("/{order_no}/refund")
async def apply_refund(
    order_no: str,
    body: RefundApplyRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    order = await _get_user_order(order_no, user.id, db)
    try:
        await order_svc.apply_refund(db, order, user.id, body.reason, body.images)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": "退款申请已提交"}
