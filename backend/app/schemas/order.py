from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel


class AddressOut(BaseModel):
    id: int
    name: str
    phone: str
    province: str
    city: str
    district: str
    detail: str
    is_default: int

    model_config = {"from_attributes": True}


class AddressCreate(BaseModel):
    name: str
    phone: str
    province: str
    city: str
    district: str
    detail: str
    is_default: int = 0


class AddressUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    province: str | None = None
    city: str | None = None
    district: str | None = None
    detail: str | None = None
    is_default: int | None = None


class OrderItemOut(BaseModel):
    id: int
    sku_id: int
    product_snapshot: dict
    quantity: int
    price: Decimal

    model_config = {"from_attributes": True}


class LogisticsOut(BaseModel):
    company_code: str
    company_name: str
    tracking_no: str
    shipped_at: datetime
    last_status: str | None

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    order_no: str
    address_snapshot: dict
    total_amount: Decimal
    pay_amount: Decimal
    status: str
    remark: str | None
    pay_time: datetime | None
    ship_time: datetime | None
    complete_time: datetime | None
    cancel_time: datetime | None
    refund_reason: str | None
    refund_apply_time: datetime | None
    refund_time: datetime | None
    reject_reason: str | None
    created_at: datetime
    items: list[OrderItemOut]
    logistics: LogisticsOut | None

    model_config = {"from_attributes": True}


class OrderCreate(BaseModel):
    address_id: int
    sku_ids: list[int]  # 从购物车中选择的 sku_id 列表
    remark: str | None = None


class RefundApplyRequest(BaseModel):
    reason: str
    images: list[str] = []


class AdminShipRequest(BaseModel):
    company_code: str
    company_name: str
    tracking_no: str


class AdminRefundRejectRequest(BaseModel):
    reason: str
