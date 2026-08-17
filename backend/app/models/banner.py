from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Banner(Base):
    __tablename__ = "banners"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    image: Mapped[str] = mapped_column(String(512), nullable=False, comment="图片 URL")
    link_type: Mapped[str | None] = mapped_column(String(16), default=None, comment="product/url/none")
    link_value: Mapped[str | None] = mapped_column(String(256), default=None, comment="商品 ID 或外链 URL")
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_visible: Mapped[int] = mapped_column(default=1)
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False, server_default=func.now())
