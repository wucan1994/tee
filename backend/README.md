# 茶叶销售平台 — 后端开发启动指南

## 环境要求

- Docker Desktop（启动 MySQL + Redis）
- Python 3.11+

## 快速启动

### 1. 启动数据库服务

```bash
# 在项目根目录
docker compose up -d
```

等待约 10 秒，确认服务就绪：
```bash
docker compose ps
```

### 2. 安装依赖 & 激活虚拟环境

```bash
cd backend
python3 -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
# .env 中的数据库/Redis 配置已与 docker-compose.yml 对应，无需修改即可使用
```

### 4. 执行数据库迁移

```bash
alembic upgrade head
```

### 5. 创建管理员账号

```bash
python scripts/init_admin.py admin admin123
```

### 6. 启动开发服务器

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问接口文档：http://localhost:8000/docs

---

## 目录结构

```
backend/
├── app/
│   ├── api/v1/
│   │   ├── auth.py          # 认证（管理员登录 + 微信登录）
│   │   ├── products.py      # 商品列表 / 详情 / 分类
│   │   ├── cart.py          # 购物车（Redis）
│   │   ├── addresses.py     # 收货地址 CRUD
│   │   ├── orders.py        # 用户端订单
│   │   └── admin/
│   │       ├── dashboard.py # 数据看板
│   │       ├── categories.py
│   │       ├── products.py
│   │       ├── orders.py
│   │       ├── users.py
│   │       └── banners.py
│   ├── models/              # SQLAlchemy ORM（11张表）
│   ├── schemas/             # Pydantic 请求/响应
│   ├── services/order.py    # 订单状态机 + 库存控制
│   └── core/                # config / database / redis / security
├── alembic/versions/0001_init.py
├── scripts/init_admin.py
├── requirements.txt
└── .env.example
```

## 核心接口速查

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/auth/admin/login` | 管理员登录 |
| POST | `/api/v1/auth/wx-login` | 微信登录（MVP模拟） |
| GET | `/api/v1/categories` | 分类列表 |
| GET | `/api/v1/products` | 商品列表 |
| GET | `/api/v1/products/{id}` | 商品详情 |
| GET | `/api/v1/cart` | 查看购物车 |
| POST | `/api/v1/cart` | 加入购物车 |
| POST | `/api/v1/orders` | 创建订单 |
| POST | `/api/v1/orders/{no}/cancel` | 取消订单 |
| POST | `/api/v1/orders/{no}/confirm` | 确认收货 |
| GET | `/api/v1/admin/dashboard` | 数据看板 |
| POST | `/api/v1/admin/orders/{no}/ship` | 发货 |
| POST | `/api/v1/admin/orders/{no}/refund/approve` | 同意退款 |

## MVP 说明

以下功能暂为占位，真实凭证填入后可启用：

- **微信登录**：`wx-login` 接口用 code 模拟 openid，需替换为微信 jscode2session 调用
- **微信支付**：订单创建后状态为 `pending`，需手动通过管理接口模拟；支付模块待接入
- **阿里云 SMS**：短信登录接口未实现
- **快递100**：物流查询接口未实现
- **腾讯云 COS**：图片字段暂接受 URL 字符串，上传接口待实现
