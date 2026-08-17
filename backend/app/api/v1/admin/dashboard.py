from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.models.admin import Admin
from app.models.order import Order
from app.models.user import User
from app.schemas.admin import DashboardStats

router = APIRouter(prefix="/admin/dashboard", tags=["管理-看板"])


@router.get("", response_model=DashboardStats)
async def get_dashboard(admin: Admin = Depends(get_current_admin), db: AsyncSession = Depends(get_db)):
    today_start = datetime.combine(date.today(), datetime.min.time())

    total_orders = await db.scalar(select(func.count(Order.id)))
    today_orders = await db.scalar(select(func.count(Order.id)).where(Order.created_at >= today_start))

    total_gmv = await db.scalar(
        select(func.coalesce(func.sum(Order.pay_amount), 0)).where(
            Order.status.notin_(["cancelled", "pending"])
        )
    )
    today_gmv = await db.scalar(
        select(func.coalesce(func.sum(Order.pay_amount), 0)).where(
            Order.created_at >= today_start,
            Order.status.notin_(["cancelled", "pending"]),
        )
    )
    total_users = await db.scalar(select(func.count(User.id)))
    pending_orders = await db.scalar(select(func.count(Order.id)).where(Order.status == "pending"))
    refund_orders = await db.scalar(select(func.count(Order.id)).where(Order.status == "refund_applying"))

    return DashboardStats(
        total_orders=total_orders or 0,
        today_orders=today_orders or 0,
        total_gmv=Decimal(str(total_gmv or 0)),
        today_gmv=Decimal(str(today_gmv or 0)),
        total_users=total_users or 0,
        pending_orders=pending_orders or 0,
        refund_applying_orders=refund_orders or 0,
    )
