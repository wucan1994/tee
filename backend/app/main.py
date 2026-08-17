from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import auth, products, cart, addresses, orders
from app.api.v1.admin import dashboard, categories, products as admin_products, orders as admin_orders, users, banners, upload
from app.core.redis import close_redis


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_redis()


app = FastAPI(
    title="茶叶销售平台 API",
    version="1.0.0",
    description="心悟茶 - 后端接口文档",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"code": 500, "message": "服务器内部错误"})


# 用户端路由
prefix = "/api/v1"
app.include_router(auth.router, prefix=prefix)
app.include_router(products.cat_router, prefix=prefix)
app.include_router(products.router, prefix=prefix)
app.include_router(cart.router, prefix=prefix)
app.include_router(addresses.router, prefix=prefix)
app.include_router(orders.router, prefix=prefix)

# 管理端路由
app.include_router(dashboard.router, prefix=prefix)
app.include_router(categories.router, prefix=prefix)
app.include_router(admin_products.router, prefix=prefix)
app.include_router(admin_orders.router, prefix=prefix)
app.include_router(users.router, prefix=prefix)
app.include_router(banners.router, prefix=prefix)
app.include_router(upload.router, prefix=prefix)


@app.get("/health")
async def health():
    return {"status": "ok"}
