from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False, comment="bcrypt 哈希")
    nickname: Mapped[str | None] = mapped_column(String(32), default=None)
    login_fail_cnt: Mapped[int] = mapped_column(default=0, comment="连续登录失败次数")
    locked_until: Mapped[DateTime | None] = mapped_column(DateTime, default=None, comment="锁定到期时间")
    last_login_at: Mapped[DateTime | None] = mapped_column(DateTime, default=None)
    created_at: Mapped[DateTime] = mapped_column(DateTime, nullable=False, server_default=func.now())
