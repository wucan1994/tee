# 技术方案文档（TDD）

**项目名称**：茶叶销售平台  
**版本**：v1.0  
**日期**：2026-04-10

---

## 1. 技术选型

| 层级 | 技术 | 版本 | 选型理由 |
|------|------|------|----------|
| 小程序/H5 | uni-app | Vue 3 | 一套代码编译多端，条件编译处理平台差异 |
| 管理后台 | Vue 3 + Element Plus | Vue 3.x | 组件丰富，适合表单/表格密集的后台场景 |
| 后端框架 | FastAPI | 0.110+ | 异步、高性能、自动生成 Swagger 文档 |
| ORM | SQLAlchemy 2.0 | 2.x | 异步支持，类型安全 |
| 数据库迁移 | Alembic | - | 与 SQLAlchemy 配套 |
| 主数据库 | MySQL 8.0 | 8.0 | 成熟稳定，事务支持完善 |
| 缓存 | Redis 7 | 7.x | 购物车存储、库存预占、Session |
| 对象存储 | 腾讯云 COS | - | 存储商品图片、退款凭证 |
| 支付 | 微信支付 v3 | - | 小程序 JSAPI + H5 支付 |
| 物流查询 | 快递100 API | - | 免费额度充足，接入简单 |
| 短信服务 | 阿里云 SMS | - | H5 端手机号登录验证码 |
| 部署 | 腾讯云 CVM + Nginx | - | 国内备案，与微信生态兼容 |

---

## 2. 系统架构

```
┌──────────────────────────────────────────────────────────────┐
│                         客户端                                │
│  ┌─────────────────┐          ┌──────────────────────────┐   │
│  │   微信小程序     │          │   H5（微信/普通浏览器）   │   │
│  │  (uni-app 编译) │          │     (uni-app 编译)        │   │
│  └────────┬────────┘          └────────────┬─────────────┘   │
└───────────┼────────────────────────────────┼─────────────────┘
            │                                │
            └──────────────┬─────────────────┘
                           │ HTTPS
                    ┌──────▼──────┐
                    │    Nginx    │  反向代理 + 静态资源
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
   ┌──────▼──────┐  ┌──────▼──────┐  ┌─────▼──────┐
   │  FastAPI    │  │  FastAPI    │  │  管理后台   │
   │  用户端 API │  │  管理端 API │  │  静态文件   │
   └──────┬──────┘  └──────┬──────┘  └────────────┘
          └────────┬────────┘
                   │
       ┌───────────┼───────────┐
       ▼           ▼           ▼
    MySQL 8      Redis 7    腾讯云 COS
  (业务数据)  (缓存/购物车)  (图片存储)

外部服务：微信支付 API / 快递100 API / 阿里云 SMS
```

---

## 3. 目录结构

```
tea-shop/
├── frontend/                  # uni-app 小程序 + H5
│   ├── pages/
│   │   ├── index/             # 首页
│   │   ├── product/           # 商品列表、详情
│   │   ├── cart/              # 购物车
│   │   ├── order/             # 下单、订单列表、订单详情
│   │   ├── logistics/         # 物流跟踪
│   │   └── user/              # 个人中心、地址管理
│   ├── components/            # 公共组件
│   ├── store/                 # Pinia 状态管理
│   ├── utils/
│   │   ├── request.js         # 封装请求（条件编译区分小程序/H5）
│   │   └── pay.js             # 支付封装
│   ├── static/                # 静态资源
│   └── manifest.json
│
├── admin/                     # Vue 3 管理后台
│   └── src/
│       ├── views/
│       │   ├── dashboard/     # 数据看板
│       │   ├── products/      # 商品管理
│       │   ├── orders/        # 订单管理
│       │   └── users/         # 用户管理
│       ├── api/               # 接口封装
│       ├── router/
│       └── store/
│
└── backend/                   # FastAPI 后端
    ├── app/
    │   ├── api/
    │   │   ├── v1/
    │   │   │   ├── auth.py
    │   │   │   ├── products.py
    │   │   │   ├── cart.py
    │   │   │   ├── orders.py
    │   │   │   ├── pay.py
    │   │   │   ├── logistics.py
    │   │   │   └── admin/
    │   │   └── deps.py        # 依赖注入（鉴权等）
    │   ├── models/            # SQLAlchemy 模型
    │   ├── schemas/           # Pydantic 请求/响应模型
    │   ├── services/          # 业务逻辑层
    │   │   ├── wechat_pay.py
    │   │   ├── logistics.py
    │   │   └── sms.py
    │   ├── core/
    │   │   ├── config.py      # 环境变量配置
    │   │   ├── database.py    # DB 连接
    │   │   └── redis.py       # Redis 连接
    │   └── main.py
    ├── alembic/               # 数据库迁移
    ├── tests/
    ├── .env.example
    └── requirements.txt
```

---

## 4. 核心模块设计

### 4.1 认证模块

**小程序登录流程：**
```
前端 wx.login() → 获取 code
→ POST /api/auth/wx-login { code }
→ 后端调用微信 jscode2session API → 获取 openid
→ 查询或创建用户记录
→ 签发 JWT（有效期 7 天）→ 返回 token
```

**H5 登录流程：**
```
用户输入手机号 → POST /api/auth/sms/send
→ 后端生成 6 位验证码 → 存入 Redis（key: sms:{phone}，TTL 5分钟）
→ 调用阿里云 SMS 发送
→ 用户输入验证码 → POST /api/auth/sms/login
→ 后端校验验证码 → 查询或创建用户 → 签发 JWT
```

**JWT 结构：**
```json
{
  "sub": "user_id",
  "role": "user | admin",
  "exp": 1234567890
}
```

### 4.2 商品模块

- 商品数据存 MySQL，列表接口加 Redis 缓存（TTL 10分钟）
- 商品详情含 SKU 列表，前端根据用户选择的规格展示对应价格/库存
- 图片上传至腾讯云 COS，数据库只存 URL

### 4.3 购物车模块

购物车存储在 Redis，不落库，结构如下：

```
key:   cart:{user_id}
type:  Hash
field: {sku_id}
value: {quantity}
```

结算时从 Redis 读取购物车，实时查询 MySQL 获取最新价格和库存。

### 4.4 订单模块

**订单状态机：**

```
待付款(pending)
    │ 支付成功（微信回调）
    ▼
待发货(paid)
    │ 商家发货
    ▼
已发货(shipped)
    │ 用户确认收货 / 超时自动确认（15天）
    ▼
已完成(completed)

待付款 ──→ 已取消(cancelled)   [用户主动取消 / 15分钟未支付自动取消]
待发货 ──→ 退款申请中(refund_applying)
已发货 ──→ 退款申请中(refund_applying)
退款申请中 ──→ 退款中(refunding)    [商家同意]
退款申请中 ──→ 待发货/已发货        [商家拒绝，恢复原状态]
退款中 ──→ 已退款(refunded)         [微信退款回调]
```

**订单号生成规则：**`年月日时分秒 + 6位随机数`，如 `20260410153022123456`

### 4.5 支付模块

**微信支付 JSAPI（小程序）：**
```
1. 后端调用 /v3/pay/transactions/jsapi → 获取 prepay_id
2. 后端用商户私钥签名，返回支付参数给前端
3. 前端调用 wx.requestPayment(params)
4. 微信异步 POST /api/pay/notify（需公网可访问）
5. 后端验签 → 更新订单状态 → 扣减库存
```

**微信支付 H5：**
```
1. 后端调用 /v3/pay/transactions/h5 → 获取 mweb_url
2. 前端跳转 mweb_url（在微信浏览器内唤起支付）
3. 支付完成后跳回前端页面
4. 同样通过 notify 回调更新订单
```

**退款：**
```
1. 管理员同意退款 → 后端调用 /v3/refund/domestic/refunds
2. 微信异步 POST /api/pay/refund-notify
3. 后端验签 → 更新订单状态为"已退款" → 回滚库存
```

### 4.6 库存防超卖方案

```
下单时（Redis 预占）：
  WATCH stock:{sku_id}
  GET stock:{sku_id}
  if available < quantity: 返回库存不足
  MULTI
    DECRBY stock:{sku_id} {quantity}
  EXEC  ← 若 WATCH 期间被修改则失败，重试

支付成功后（MySQL 落库）：
  UPDATE product_skus
  SET stock = stock - {quantity}
  WHERE id = {sku_id} AND stock >= {quantity}
  ← 影响行数为 0 则记录异常日志（理论上不会发生）

取消订单 / 退款成功后：
  INCRBY stock:{sku_id} {quantity}   ← Redis 回滚
  UPDATE product_skus SET stock = stock + {quantity}  ← MySQL 回滚
```

### 4.7 物流模块

- 管理员发货时填写快递公司代码（如 `YTO`）和快递单号
- 前端查询物流时，后端调用快递100实时查询接口
- 查询结果缓存 Redis 30 分钟（减少 API 调用次数）

---

## 5. 部署方案

```
腾讯云 CVM（1台，2核4G 起步）
├── Nginx
│   ├── 反向代理 → FastAPI（uvicorn，端口 8000）
│   ├── 静态文件服务 → 管理后台 dist/
│   └── HTTPS（Let's Encrypt 或腾讯云证书）
├── MySQL 8（本机或腾讯云 RDS）
├── Redis 7（本机或腾讯云 Redis）
└── Supervisor 管理 uvicorn 进程

小程序：微信开发者工具上传，微信后台审核发布
H5：Nginx 静态托管，配置合法域名
```

**域名要求：**
- 小程序合法域名需在微信公众平台配置
- 微信支付回调地址需 HTTPS
- H5 支付需在微信商户后台配置授权域名

---

## 6. 安全方案

| 风险点 | 措施 |
|--------|------|
| 支付回调伪造 | 使用微信支付 v3 RSA 验签，拒绝验签失败的请求 |
| 接口未授权访问 | 所有用户端写操作、管理端所有接口需携带有效 JWT |
| 超卖 | Redis WATCH + MySQL 行级锁双重保障 |
| 短信轰炸 | 同一手机号 60 秒内只能发送一次，每日上限 5 次 |
| 管理后台暴力破解 | 登录失败 5 次锁定 30 分钟 |
| 图片上传 | 校验文件类型和大小（最大 5MB），存 COS 不存本地 |
| SQL 注入 | 全程使用 SQLAlchemy ORM，不拼接原始 SQL |
| XSS | 前端输出内容统一转义，富文本使用白名单过滤 |

---

## 7. 关键依赖

```txt
# backend/requirements.txt
fastapi>=0.110.0
uvicorn[standard]>=0.29.0
sqlalchemy[asyncio]>=2.0.0
aiomysql>=0.2.0
alembic>=1.13.0
redis[asyncio]>=5.0.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
wechatpayv3>=1.2.0
httpx>=0.27.0
python-multipart>=0.0.9
tencentcloud-sdk-python>=3.0.0   # COS 上传
```
