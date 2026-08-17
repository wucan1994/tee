from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, Integer, Numeric, String, func
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_no: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, comment="订单号")
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    address_snapshot: Mapped[dict] = mapped_column(JSON, nullable=False, comment="下单时地址快照")
    total_amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, comment="商品总金额")
    pay_amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, comment="实付金额")
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="pending",
        comment="pending/paid/shipped/completed/cancelled/refund_applying/refunding/refunded",
    )
    remark: Mapped[str | None] = mapped_column(String(256), default=None, comment="买家备注")
    wx_transaction_id: Mapped[str | None] = mapped_column(String(64), default=None, comment="微信支付交易号")
    pay_time: Mapped[DateTime | None] = mapped_column(DateTime, default=None, comment="支付时间")
    ship_time: Mapped[DateTime | None] = mapped_column(DateTime, default=None, comment="发货时间")
    complete_time: Mapped[DateTime | None] = mapped_column(DateTime, default=None, comment="完成时间")
    cancel_time: Mapped[DateTime | None] = mapped_column(DateTime, default=None)
    refund_reason: Mapped[str | None] = mapped_column(String(512), default=None, comment="退款原因")
    refund_images: Mapped[list | None] = mapped_column(JSON, default=None, comment="退款凭证图片列表")
    refund_apply_time: Mapped[DateTime | None] = mapped_column(DateTime, default=None)
    refund_time: Mapped[DateTime | None] = mapped_column(DateTime, default=None, comment="退款到账时间")
    reject_reason: Mapped[str | None] = mapped_column(String(256), default=None, comment="拒绝退款原因")
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), onupdate=func.now()
    )

    items: Mapped[list["OrderItem"]] = relationship("OrderItem", back_populates="order", lazy="select")
    logistics: Mapped["Logistics | None"] = relationship("Logistics", back_populates="order", lazy="select", uselist=False)

    __table_args__ = (
        Index("idx_user", "user_id"),
        Index("idx_status", "status"),
        Index("idx_created", "created_at"),
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False)
    order_no: Mapped[str] = mapped_column(String(32), nullable=False)
    product_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sku_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    product_snapshot: Mapped[dict] = mapped_column(JSON, nullable=False, comment="商品快照")
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, comment="下单时单价")

    order: Mapped["Order"] = relationship("Order", back_populates="items")

    __table_args__ = (
        Index("idx_order", "order_id"),
        Index("idx_order_no", "order_no"),
    )


class Logistics(Base):
    __tablename__ = "logistics"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False, unique=True)
    order_no: Mapped[str] = mapped_column(String(32), nullable=False)
    company_code: Mapped[str] = mapped_column(String(32), nullable=False, comment="快递公司代码，如 YTO")
    company_name: Mapped[str] = mapped_column(String(64), nullable=False, comment="快递公司名称")
    tracking_no: Mapped[str] = mapped_column(String(64), nullable=False, comment="快递单号")
    shipped_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False, comment="发货时间")
    last_status: Mapped[str | None] = mapped_column(String(64), default=None, comment="最新物流状态")
    last_update_at: Mapped[DateTime | None] = mapped_column(DateTime, default=None)

    order: Mapped["Order"] = relationship("Order", back_populates="logistics")

    __table_args__ = (Index("idx_order_no", "order_no"),)
