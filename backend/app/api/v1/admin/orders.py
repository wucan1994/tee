from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.admin import Admin
from app.models.order import Order
from app.models.user import User
from app.schemas.order import AdminRefundRejectRequest, AdminShipRequest, OrderOut
from app.services import order as order_svc

router = APIRouter(prefix="/admin/orders", tags=["管理-订单"])


async def _get_order(order_no: str, db: AsyncSession) -> Order:
    order = await db.scalar(
        select(Order)
        .where(Order.order_no == order_no)
        .options(selectinload(Order.items), selectinload(Order.logistics))
    )
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    return order


@router.get("", response_model=list[OrderOut])
async def list_orders(
    order_status: str | None = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Order)
        .options(selectinload(Order.items), selectinload(Order.logistics))
        .order_by(Order.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    if order_status:
        stmt = stmt.where(Order.status == order_status)
    rows = await db.scalars(stmt)
    return rows.all()


@router.get("/{order_no}", response_model=OrderOut)
async def get_order(
    order_no: str,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    return await _get_order(order_no, db)


@router.post("/{order_no}/ship")
async def ship_order(
    order_no: str,
    body: AdminShipRequest,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    order = await _get_order(order_no, db)
    try:
        await order_svc.admin_ship_order(db, order, body.company_code, body.company_name, body.tracking_no)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": "发货成功"}


@router.post("/{order_no}/refund/approve")
async def approve_refund(
    order_no: str,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    order = await _get_order(order_no, db)
    try:
        await order_svc.admin_approve_refund(db, order)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": "退款已同意"}


@router.post("/{order_no}/refund/reject")
async def reject_refund(
    order_no: str,
    body: AdminRefundRejectRequest,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    order = await _get_order(order_no, db)
    try:
        await order_svc.admin_reject_refund(db, order, body.reason)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"message": "已拒绝退款"}
