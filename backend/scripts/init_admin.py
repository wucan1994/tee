"""
初始化脚本：创建默认管理员账号
用法：python scripts/init_admin.py [username] [password]
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sqlalchemy import select
from app.core.database import AsyncSessionLocal, engine
from app.core.security import hash_password
from app.models.admin import Admin


async def main():
    username = sys.argv[1] if len(sys.argv) > 1 else "admin"
    password = sys.argv[2] if len(sys.argv) > 2 else "admin123"

    async with AsyncSessionLocal() as session:
        existing = await session.scalar(select(Admin).where(Admin.username == username))
        if existing:
            print(f"管理员 '{username}' 已存在")
        else:
            admin = Admin(
                username=username,
                password_hash=hash_password(password),
                nickname="超级管理员",
            )
            session.add(admin)
            await session.commit()
            print(f"管理员 '{username}' 创建成功，密码：{password}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
