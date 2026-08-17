# API 设计文档

**项目名称**：茶叶销售平台  
**版本**：v1.0  
**Base URL**：`https://api.yourdomain.com/api/v1`  
**日期**：2026-04-10

---

## 1. 通用规范

### 1.1 认证

除登录接口外，所有接口需在请求头携带 JWT：

```
Authorization: Bearer <token>
```

### 1.2 响应格式

```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

### 1.3 错误码

| code | 说明 |
|------|------|
| 0 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未登录或 token 失效 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 409 | 业务冲突（如库存不足） |
| 500 | 服务器内部错误 |

### 1.4 分页参数

```
GET /api/v1/products?page=1&page_size=20
```

分页响应结构：
```json
{
  "code": 0,
  "data": {
    "items": [],
    "total": 100,
    "page": 1,
    "page_size": 20
  }
}
```

---

## 2. 认证接口

### 2.1 小程序登录

```
POST /auth/wx-login
```

**Request:**
```json
{ "code": "wx_login_code_from_wx.login()" }
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "token": "eyJhbGci...",
    "user": {
      "id": 1,
      "nickname": "茶友",
      "avatar": "https://..."
    }
  }
}
```

---

### 2.2 发送短信验证码（H5）

```
POST /auth/sms/send
```

**Request:**
```json
{ "phone": "13800138000" }
```

**Response:**
```json
{ "code": 0, "message": "验证码已发送" }
```

---

### 2.3 短信验证码登录（H5）

```
POST /auth/sms/login
```

**Request:**
```json
{ "phone": "13800138000", "sms_code": "123456" }
```

**Response:** 同 2.1

---

## 3. 商品接口

### 3.1 获取分类列表

```
GET /categories
```

**Response:**
```json
{
  "code": 0,
  "data": [
    { "id": 1, "name": "绿茶", "sort": 1 },
    { "id": 2, "name": "红茶", "sort": 2 }
  ]
}
```

---

### 3.2 获取商品列表

```
GET /products?category_id=1&page=1&page_size=20
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "items": [
      {
        "id": 1,
        "name": "西湖龙井",
        "cover_image": "https://...",
        "min_price": 88.00,
        "status": "on_sale"
      }
    ],
    "total": 50,
    "page": 1,
    "page_size": 20
  }
}
```

---

### 3.3 获取商品详情

```
GET /products/{product_id}
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "id": 1,
    "name": "西湖龙井",
    "description": "...",
    "cover_image": "https://...",
    "images": ["https://...", "https://..."],
    "skus": [
      {
        "id": 101,
        "spec_name": "250g",
        "price": 88.00,
        "original_price": 120.00,
        "stock": 50,
        "sku_image": "https://..."
      },
      {
        "id": 102,
        "spec_name": "500g",
        "price": 168.00,
        "original_price": 220.00,
        "stock": 30,
        "sku_image": null
      }
    ]
  }
}
```

---

## 4. 购物车接口

### 4.1 获取购物车

```
GET /cart
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "items": [
      {
        "sku_id": 101,
        "product_id": 1,
        "product_name": "西湖龙井",
        "spec_name": "250g",
        "price": 88.00,
        "cover_image": "https://...",
        "quantity": 2,
        "stock": 50
      }
    ],
    "total_amount": 176.00
  }
}
```

---

### 4.2 加入购物车

```
POST /cart/add
```

**Request:**
```json
{ "sku_id": 101, "quantity": 2 }
```

---

### 4.3 更新购物车数量

```
PUT /cart/update
```

**Request:**
```json
{ "sku_id": 101, "quantity": 3 }
```

---

### 4.4 删除购物车商品

```
DELETE /cart/remove
```

**Request:**
```json
{ "sku_id": 101 }
```

---

## 5. 收货地址接口

### 5.1 获取地址列表

```
GET /addresses
```

**Response:**
```json
{
  "code": 0,
  "data": [
    {
      "id": 1,
      "name": "张三",
      "phone": "138****8000",
      "province": "浙江省",
      "city": "杭州市",
      "district": "西湖区",
      "detail": "龙井路1号",
      "is_default": true
    }
  ]
}
```

---

### 5.2 新增地址

```
POST /addresses
```

**Request:**
```json
{
  "name": "张三",
  "phone": "13800138000",
  "province": "浙江省",
  "city": "杭州市",
  "district": "西湖区",
  "detail": "龙井路1号",
  "is_default": true
}
```

---

### 5.3 编辑地址

```
PUT /addresses/{address_id}
```

**Request:** 同新增

---

### 5.4 删除地址

```
DELETE /addresses/{address_id}
```

---

## 6. 订单接口

### 6.1 创建订单

```
POST /orders
```

**Request:**
```json
{
  "address_id": 1,
  "items": [
    { "sku_id": 101, "quantity": 2 }
  ],
  "remark": "请用礼盒包装"
}
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "order_no": "20260410153022123456",
    "total_amount": 176.00,
    "pay_amount": 176.00
  }
}
```

---

### 6.2 获取订单列表

```
GET /orders?status=paid&page=1&page_size=10
```

`status` 可选值：`pending` / `paid` / `shipped` / `completed` / `cancelled` / `refund_applying` / `refunding` / `refunded`

---

### 6.3 获取订单详情

```
GET /orders/{order_no}
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "order_no": "20260410153022123456",
    "status": "shipped",
    "address": {
      "name": "张三",
      "phone": "138****8000",
      "full_address": "浙江省杭州市西湖区龙井路1号"
    },
    "items": [
      {
        "product_name": "西湖龙井",
        "spec_name": "250g",
        "cover_image": "https://...",
        "quantity": 2,
        "price": 88.00
      }
    ],
    "total_amount": 176.00,
    "pay_amount": 176.00,
    "pay_time": "2026-04-10T15:32:00Z",
    "created_at": "2026-04-10T15:30:00Z"
  }
}
```

---

### 6.4 取消订单

```
POST /orders/{order_no}/cancel
```

仅限 `pending` 状态

---

### 6.5 确认收货

```
POST /orders/{order_no}/confirm
```

仅限 `shipped` 状态

---

### 6.6 申请退款

```
POST /orders/{order_no}/refund
```

**Request:**
```json
{
  "reason": "商品与描述不符",
  "images": ["https://cos.../img1.jpg", "https://cos.../img2.jpg"]
}
```

---

### 6.7 获取退款凭证上传签名

```
POST /orders/refund-upload-token
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "upload_url": "https://cos.../...",
    "key": "refund/2026/04/10/uuid.jpg"
  }
}
```

---

## 7. 支付接口

### 7.1 发起支付（获取支付参数）

```
POST /pay/prepay
```

**Request:**
```json
{ "order_no": "20260410153022123456" }
```

**Response（小程序）：**
```json
{
  "code": 0,
  "data": {
    "pay_type": "jsapi",
    "params": {
      "appId": "wx...",
      "timeStamp": "1712750000",
      "nonceStr": "abc123",
      "package": "prepay_id=wx...",
      "signType": "RSA",
      "paySign": "..."
    }
  }
}
```

**Response（H5）：**
```json
{
  "code": 0,
  "data": {
    "pay_type": "h5",
    "mweb_url": "https://wx.tenpay.com/cgi-bin/mmpayweb-bin/checkmweb?prepay_id=..."
  }
}
```

---

### 7.2 微信支付回调（内部接口）

```
POST /pay/notify
```

由微信服务器调用，无需前端处理。后端验签后更新订单状态。

---

### 7.3 微信退款回调（内部接口）

```
POST /pay/refund-notify
```

由微信服务器调用，后端验签后更新订单状态为"已退款"并回滚库存。

---

## 8. 物流接口

### 8.1 查询物流轨迹

```
GET /orders/{order_no}/logistics
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "company": "圆通速递",
    "tracking_no": "YT1234567890",
    "status": "运输中",
    "traces": [
      {
        "time": "2026-04-10 18:00:00",
        "description": "【杭州转运中心】已发出，下一站【北京转运中心】"
      },
      {
        "time": "2026-04-10 12:00:00",
        "description": "【杭州西湖区网点】已揽收"
      }
    ]
  }
}
```

---

## 9. 管理端接口

> 所有管理端接口需携带管理员 JWT，Base Path：`/admin`

### 9.1 管理员登录

```
POST /admin/login
```

**Request:**
```json
{ "username": "admin", "password": "..." }
```

---

### 9.2 数据看板

```
GET /admin/dashboard/stats
```

**Response:**
```json
{
  "code": 0,
  "data": {
    "today_sales": 3680.00,
    "today_orders": 42,
    "pending_ship": 15,
    "pending_refund": 2,
    "weekly_trend": [
      { "date": "2026-04-04", "sales": 2100.00, "orders": 28 }
    ]
  }
}
```

---

### 9.3 商品管理

```
GET    /admin/products                    # 列表（支持筛选）
POST   /admin/products                    # 新增
GET    /admin/products/{id}               # 详情
PUT    /admin/products/{id}               # 编辑
PATCH  /admin/products/{id}/status        # 上下架 { "status": "on_sale|off_sale" }
PUT    /admin/products/{id}/skus/{sku_id}/stock  # 调整库存 { "stock": 100 }
```

---

### 9.4 分类管理

```
GET    /admin/categories
POST   /admin/categories
PUT    /admin/categories/{id}
DELETE /admin/categories/{id}
```

---

### 9.5 订单管理

```
GET  /admin/orders                        # 列表（支持按状态/时间/订单号筛选）
GET  /admin/orders/{order_no}             # 详情
POST /admin/orders/{order_no}/ship        # 发货
```

**发货 Request:**
```json
{
  "company_code": "YTO",
  "company_name": "圆通速递",
  "tracking_no": "YT1234567890"
}
```

---

### 9.6 退款审核

```
POST /admin/orders/{order_no}/refund/approve   # 同意退款
POST /admin/orders/{order_no}/refund/reject    # 拒绝退款
```

**拒绝 Request:**
```json
{ "reject_reason": "商品无质量问题，不符合退款条件" }
```

---

### 9.7 用户管理

```
GET /admin/users                          # 用户列表
GET /admin/users/{user_id}/orders         # 用户订单历史
```

---

## 10. 图片上传

商品图片由管理后台直传腾讯云 COS，流程：

```
1. 前端请求后端获取临时上传凭证
   POST /admin/upload-token { "file_type": "image/jpeg" }
   → 返回 { "upload_url": "...", "key": "products/uuid.jpg" }

2. 前端直接 PUT 到 upload_url（不经过后端）

3. 前端将返回的 key 拼接为完整 URL 存入商品信息
```
