from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.admin import Admin
from app.models.user import User
from app.schemas.auth import AdminLoginRequest, Token, UserInfo, WxLoginRequest

router = APIRouter(prefix="/auth", tags=["认证"])

MAX_FAIL = 5
LOCK_MINUTES = 30


@router.post("/admin/login", response_model=Token)
async def admin_login(body: AdminLoginRequest, db: AsyncSession = Depends(get_db)):
    admin = await db.scalar(select(Admin).where(Admin.username == body.username))
    if not admin:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    # 检查锁定
    if admin.locked_until and admin.locked_until > datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账户已锁定，请30分钟后再试")

    if not verify_password(body.password, admin.password_hash):
        admin.login_fail_cnt = (admin.login_fail_cnt or 0) + 1
        if admin.login_fail_cnt >= MAX_FAIL:
            admin.locked_until = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=LOCK_MINUTES)
            admin.login_fail_cnt = 0
        await db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    admin.login_fail_cnt = 0
    admin.locked_until = None
    admin.last_login_at = datetime.now(timezone.utc).replace(tzinfo=None)
    await db.commit()

    token = create_access_token(sub=str(admin.id), role="admin")
    return Token(access_token=token)


@router.post("/wx-login", response_model=Token)
async def wx_login(body: WxLoginRequest, db: AsyncSession = Depends(get_db)):
    """微信小程序登录（MVP：直接用 code 作为 openid 模拟，真实需调微信 API）。"""
    # TODO: 调用微信 jscode2session，获取真实 openid
    fake_openid = f"mock_{body.code}"

    user = await db.scalar(select(User).where(User.openid == fake_openid))
    if not user:
        user = User(openid=fake_openid)
        db.add(user)
        await db.flush()

    token = create_access_token(sub=str(user.id), role="user")
    return Token(access_token=token)


@router.get("/me", response_model=UserInfo)
async def get_me(user: User = Depends(get_current_user)):
    return user
