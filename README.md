# EasyShop

一个基于 **FastAPI + React + TypeScript** 的全栈电商平台，采用**咒术回战**主题风格设计。

![FastAPI](https://img.shields.io/badge/FastAPI-005571?logo=fastapi)
![React](https://img.shields.io/badge/React-20232A?logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?logo=typescript)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite)

---

## 功能特性

### 用户端
- 商品浏览与搜索
- 商品详情查看（含视频展示）
- 购物车管理（增删改数量）
- 订单结算（支持优惠券、地址管理）
- 订单管理与支付（支付宝沙箱）
- 商品收藏
- 物流追踪
- 商品评价

### 管理员端
- 仪表盘数据概览（销售趋势、热销排行图表）
- 商品管理（增删改查）
- 用户管理
- 订单管理（状态流转、发货）
- 购物车管理
- 优惠券管理

---

## 技术栈

### 后端
| 技术 | 用途 |
|------|------|
| FastAPI | Web 框架 |
| SQLAlchemy 2.0 | ORM |
| SQLite | 数据库 |
| JWT | 身份认证 |
| 支付宝 SDK | 支付集成 |
| Uvicorn | ASGI 服务器 |

### 前端
| 技术 | 用途 |
|------|------|
| React 18 | UI 框架 |
| TypeScript | 类型安全 |
| Vite | 构建工具 |
| Zustand | 状态管理 |
| Axios | HTTP 请求 |
| React Router | 路由管理 |
| CSS Modules | 样式方案 |

---

## 项目结构

```
EasyShop/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # 路由层
│   │   ├── core/            # 配置、数据库、安全
│   │   ├── crud/            # 数据库操作
│   │   ├── models/          # SQLAlchemy 模型
│   │   ├── schemas/         # Pydantic 校验模型
│   │   ├── services/        # 业务逻辑
│   │   ├── main.py          # 应用入口
│   │   └── scripts/         # 数据初始化脚本
│   ├── requirements.txt
│   └── .env.example         # 环境变量模板
└── frontend/
    └── src/
        ├── api/             # API 请求封装
        ├── components/      # 公共组件
        ├── pages/           # 页面组件
        ├── layouts/         # 布局组件
        ├── store/           # 全局状态
        ├── types/           # TypeScript 类型
        ├── App.tsx          # 根组件
        └── main.tsx         # 入口文件
```

---

## 快速启动

### 环境要求

- Python 3.9+
- Node.js 16+
- npm 或 pnpm

### 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（复制 .env.example 为 .env 并填写）
copy .env.example .env

# 初始化数据库
python -m app.scripts.init_admin
python -m app.scripts.seed_products

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 访问应用

- 前端首页：http://localhost:5173
- 后端 API 文档：http://localhost:8000/docs

---

## 测试账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | `admin` | `Admin123456` |
| 普通用户 | `testuser` | `Test123456` |

---

## 核心接口

```
# 用户认证
POST   /api/v1/auth/register      # 注册
POST   /api/v1/auth/login         # 登录

# 商品
GET    /api/v1/products           # 商品列表
GET    /api/v1/products/{id}      # 商品详情

# 购物车
GET    /api/v1/cart               # 查看购物车
POST   /api/v1/cart/items         # 添加商品
PUT    /api/v1/cart/items/{id}    # 更新数量
DELETE /api/v1/cart/items/{id}    # 删除商品

# 订单
POST   /api/v1/orders             # 创建订单
GET    /api/v1/orders             # 我的订单
POST   /api/v1/orders/{id}/pay    # 发起支付

# 管理端
GET    /api/v1/admin/stats        # 数据统计
GET    /api/v1/admin/products     # 商品管理
GET    /api/v1/admin/orders       # 订单管理
```

---

## 环境变量

```env
# 数据库
DATABASE_URL=sqlite:///./ecommerce.db

# JWT
SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 支付宝（沙箱）
ALIPAY_APP_ID=your-app-id
ALIPAY_PRIVATE_KEY=your-private-key
ALIPAY_PUBLIC_KEY=your-public-key
ALIPAY_GATEWAY=https://openapi.alipaydev.com/gateway.do
```

---

## 注意事项

- 本项目数据库使用 **SQLite**，无需额外安装数据库软件
- 支付宝使用**沙箱环境**，不涉及真实资金
- 前端已配置代理，开发环境自动转发 API 请求到后端
- 默认端口：后端 **8000**，前端 **5173**

---

## 开发规范

- Python 代码遵循 PEP 8
- TypeScript 严格模式
- Commit 消息遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范
- 所有 API 接口需编写 Pydantic Schema 校验

---

## 未来计划

- [ ] 商品分类与筛选优化
- [ ] 购物车合并（登录前后）
- [ ] 消息通知系统
- [ ] 微信支付集成
- [ ] 管理员操作日志
- [ ] 数据导出功能
