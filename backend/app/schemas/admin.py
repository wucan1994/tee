from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel


class BannerOut(BaseModel):
    id: int
    image: str
    link_type: str | None
    link_value: str | None
    sort: int
    is_visible: int

    model_config = {"from_attributes": True}


class BannerCreate(BaseModel):
    image: str
    link_type: str | None = None
    link_value: str | None = None
    sort: int = 0
    is_visible: int = 1


class BannerUpdate(BaseModel):
    image: str | None = None
    link_type: str | None = None
    link_value: str | None = None
    sort: int | None = None
    is_visible: int | None = None


class DashboardStats(BaseModel):
    total_orders: int
    today_orders: int
    total_gmv: Decimal
    today_gmv: Decimal
    total_users: int
    pending_orders: int
    refund_applying_orders: int
