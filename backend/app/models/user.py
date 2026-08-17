from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    openid: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, comment="微信 openid")
    unionid: Mapped[str | None] = mapped_column(String(64), default=None, comment="微信 unionid")
    nickname: Mapped[str | None] = mapped_column(String(64), default=None, comment="微信昵称")
    avatar: Mapped[str | None] = mapped_column(String(512), default=None, comment="头像 URL")
    phone: Mapped[str | None] = mapped_column(String(20), default=None, comment="手机号")
    status: Mapped[int] = mapped_column(default=1, comment="1正常 0禁用")
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime, nullable=False, server_default=func.now(), onupdate=func.now()
    )

    addresses: Mapped[list["Address"]] = relationship("Address", back_populates="user", lazy="select")

    __table_args__ = (Index("idx_phone", "phone"),)


class Address(Base):
    __tablename__ = "addresses"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(32), nullable=False, comment="收货人姓名")
    phone: Mapped[str] = mapped_column(String(20), nullable=False, comment="手机号")
    province: Mapped[str] = mapped_column(String(32), nullable=False)
    city: Mapped[str] = mapped_column(String(32), nullable=False)
    district: Mapped[str] = mapped_column(String(32), nullable=False)
    detail: Mapped[str] = mapped_column(String(256), nullable=False, comment="详细地址")
    is_default: Mapped[int] = mapped_column(default=0, comment="1默认地址")
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False, server_default=func.now())

    user: Mapped["User"] = relationship("User", back_populates="addresses")

    __table_args__ = (Index("idx_user", "user_id"),)
