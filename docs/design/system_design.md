# 儿童自律行为管理系统 - 系统设计文档

> 版本：v1.0
> 日期：2026-03-25

---

## 1. 系统架构设计

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                         用户层 (Client)                         │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐        │
│  │   Web 浏览器   │  │  平板设备     │  │   手机设备     │        │
│  │  Chrome/Fire  │  │  iPad/Android │  │    微信小程序  │        │
│  └───────┬───────┘  └───────┬───────┘  └───────┬───────┘        │
└──────────┼──────────────────┼──────────────────┼────────────────┘
           │                  │                  │
           └──────────────────┼──────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        接入层 (Gateway)                         │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    Nginx / Caddy                         │    │
│  │              (反向代理 + 静态资源服务)                    │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       应用层 (Application)                      │
│  ┌─────────────────┐         ┌─────────────────┐              │
│  │   前端服务       │         │   后端 API       │              │
│  │   Vue 3 + Vite  │◄────────►│   FastAPI       │              │
│  │   SPA 应用       │  REST   │   Python        │              │
│  └─────────────────┘         └────────┬────────┘              │
│                                       │                        │
│                              ┌────────▼────────┐              │
│                              │    业务逻辑      │              │
│                              │   Service Layer │              │
│                              └────────┬────────┘              │
└─────────────────────────────────────────┼──────────────────────┘
                                          │
┌─────────────────────────────────────────┼──────────────────────┐
│                        数据层 (Data)     │                       │
│                              ┌──────────▼──────────┐            │
│                              │    SQLite 数据库    │            │
│                              │   (轻量级存储)      │            │
│                              └────────────────────┘            │
│                                                                  │
│                              ┌────────────────────┐            │
│                              │    JSON 备份文件    │            │
│                              │   (数据导出)        │            │
│                              └────────────────────┘            │
└──────────────────────────────────────────────────────────────────┘
```

### 1.2 技术栈选型

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| **前端框架** | Vue 3 + Composition API | 渐进式框架，学习曲线平缓 |
| **UI 组件库** | Element Plus | Vue 3 兼容，中文友好 |
| **构建工具** | Vite | 快速启动，热更新 |
| **后端框架** | FastAPI | Python 高性能异步框架 |
| **数据库** | SQLite | 零配置，易移植 |
| **ORM** | SQLAlchemy | Python 主流 ORM |
| **认证** | JWT | 无状态认证 |
| **密码加密** | bcrypt | 安全哈希算法 |

### 1.3 模块划分

```
src/
├── backend/                      # 后端服务
│   ├── app/                      # FastAPI 应用
│   │   ├── __init__.py
│   │   ├── main.py              # 应用入口
│   │   ├── config.py            # 配置文件
│   │   ├── database.py          # 数据库连接
│   │   ├── models/              # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── child.py
│   │   │   ├── template.py
│   │   │   ├── daily_task.py
│   │   │   └── task_record.py
│   │   ├── schemas/             # Pydantic 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── child.py
│   │   │   ├── template.py
│   │   │   ├── daily_task.py
│   │   │   └── task_record.py
│   │   ├── api/                 # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py          # 认证接口
│   │   │   ├── children.py      # 孩子管理接口
│   │   │   ├── templates.py     # 模板管理接口
│   │   │   ├── tasks.py         # 每日任务接口
│   │   │   └── statistics.py    # 统计接口
│   │   ├── services/             # 业务逻辑
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── child_service.py
│   │   │   ├── template_service.py
│   │   │   ├── task_service.py
│   │   │   └── stats_service.py
│   │   └── utils/               # 工具函数
│   │       ├── __init__.py
│   │       ├── security.py      # 安全相关
│   │       └── datetime.py      # 日期时间工具
│   ├── tests/                   # 后端测试
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_children.py
│   │   ├── test_templates.py
│   │   ├── test_tasks.py
│   │   └── test_statistics.py
│   └── requirements.txt         # Python 依赖
│
├── frontend/                    # 前端应用
│   ├── public/                  # 静态资源
│   ├── src/
│   │   ├── api/                 # API 调用
│   │   │   ├── index.ts
│   │   │   ├── auth.ts
│   │   │   ├── children.ts
│   │   │   ├── templates.ts
│   │   │   ├── tasks.ts
│   │   │   └── statistics.ts
│   │   ├── components/           # 公共组件
│   │   │   ├── AppHeader.vue
│   │   │   ├── TaskCard.vue
│   │   │   ├── StatCard.vue
│   │   │   └── ProgressBar.vue
│   │   ├── views/               # 页面视图
│   │   │   ├── Login.vue
│   │   │   ├── SelectChild.vue
│   │   │   ├── Dashboard.vue
│   │   │   ├── DailyTasks.vue
│   │   │   ├── TemplateSettings.vue
│   │   │   ├── WeeklyStats.vue
│   │   │   └── HistoryStats.vue
│   │   ├── stores/               # Pinia 状态管理
│   │   │   ├── index.ts
│   │   │   ├── auth.ts
│   │   │   ├── child.ts
│   │   │   └── tasks.ts
│   │   ├── router/               # Vue Router
│   │   │   └── index.ts
│   │   ├── utils/                # 工具函数
│   │   │   └── datetime.ts
│   │   ├── App.vue
│   │   ├── main.ts
│   │   └── style.css             # 全局样式
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
│
├── data/                        # 数据目录
│   └── discipline.db            # SQLite 数据库文件
│
├── docs/                        # 文档目录
│   ├── requirement/             # 需求文档
│   └── design/                  # 设计文档
│
└── README.md                    # 项目说明
```

---

## 2. 接口设计

### 2.1 接口规范

- **协议**：RESTful API over HTTP/HTTPS
- **数据格式**：JSON
- **字符编码**：UTF-8
- **认证方式**：Bearer Token (JWT)

### 2.2 通用响应格式

```json
{
  "code": 0,           // 状态码，0=成功，非0=失败
  "message": "success", // 响应消息
  "data": {}           // 响应数据
}
```

### 2.3 认证接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | /api/auth/register | 用户注册 | 否 |
| POST | /api/auth/login | 用户登录 | 否 |
| POST | /api/auth/logout | 用户登出 | 是 |
| GET | /api/auth/me | 获取当前用户 | 是 |

#### POST /api/auth/login

**请求**
```json
{
  "username": "parent1",
  "password": "123456"
}
```

**响应**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": {
      "user_id": 1,
      "username": "parent1",
      "role": "parent"
    }
  }
}
```

### 2.4 孩子管理接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/children | 获取孩子列表 | 是 |
| POST | /api/children | 添加孩子 | 是 |
| PUT | /api/children/{id} | 更新孩子信息 | 是 |
| DELETE | /api/children/{id} | 删除孩子 | 是 |

#### GET /api/children

**响应**
```json
{
  "code": 0,
  "message": "success",
  "data": [
    {
      "child_id": 1,
      "name": "小明",
      "gender": "male",
      "birth_date": "2018-05-01",
      "today_completed": 3,
      "today_total": 5
    }
  ]
}
```

### 2.5 任务模板接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/templates/{child_id} | 获取孩子模板 | 是 |
| POST | /api/templates/{child_id} | 创建/更新模板 | 是 |
| DELETE | /api/templates/{child_id} | 删除模板 | 是 |

#### POST /api/templates/{child_id}

**请求**
```json
{
  "items": [
    {
      "task_name": "早起整理床铺",
      "score_type": "reward",
      "coins_per_score": 1.00,
      "is_required": true,
      "sort_order": 1
    },
    {
      "task_name": "按时完成作业",
      "score_type": "reward",
      "coins_per_score": 1.00,
      "is_required": true,
      "sort_order": 2
    }
  ]
}
```

### 2.6 每日任务接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/tasks/{child_id}/daily | 获取当日任务 | 是 |
| POST | /api/tasks/{child_id}/daily | 添加可选任务 | 是 |
| PUT | /api/tasks/{child_id}/daily/{task_id}/record | 标识任务完成 | 是 |

#### GET /api/tasks/{child_id}/daily?date=2026-03-25

**响应**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "date": "2026-03-25",
    "tasks": [
      {
        "daily_task_id": 101,
        "task_name": "早起整理床铺",
        "score_type": "reward",
        "coins_per_score": 1.00,
        "is_optional": false,
        "record": {
          "completion_status": "completed",
          "score": 5,
          "coins": 5.00
        }
      }
    ],
    "summary": {
      "total_reward_score": 18,
      "total_penalty_score": 0,
      "total_coins": 18.00,
      "completed_count": 3,
      "total_count": 4
    }
  }
}
```

### 2.7 统计接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/stats/{child_id}/daily | 当日统计 | 是 |
| GET | /api/stats/{child_id}/weekly | 周统计 | 是 |
| GET | /api/stats/{child_id}/history | 历史累计 | 是 |

#### GET /api/stats/{child_id}/weekly?start_date=2026-03-17

**响应**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "start_date": "2026-03-17",
    "end_date": "2026-03-23",
    "summary": {
      "total_reward_score": 85,
      "total_penalty_score": -12,
      "total_coins": 73.00
    },
    "daily": [
      {
        "date": "2026-03-17",
        "reward_score": 15,
        "penalty_score": -3,
        "coins": 12.00,
        "completed_count": 4,
        "total_count": 5
      }
    ]
  }
}
```

---

## 3. 部署架构设计

### 3.1 部署模式

#### 模式一：单机部署（适用于家庭使用）

```
┌─────────────────────────────────────┐
│           家庭路由器/网关            │
│                :8080               │
└────────────────┬────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│         PC/服务器 (Windows/Linux)   │
│  ┌─────────────────────────────────┐│
│  │  Nginx (端口 8080)              ││
│  │    └─► FastAPI (端口 8000)      ││
│  │    └─► Vue SPA (静态文件)        ││
│  │  ┌─────────────────────────────────┐│
│  │  │  SQLite DB (data/discipline.db)││
│  │  └─────────────────────────────────┘│
│  └─────────────────────────────────────┘
└─────────────────────────────────────┘
```

#### 模式二：云服务器部署

```
                        ┌─────────────────┐
                        │   互联网         │
                        └────────┬────────┘
                                 │
                                 ▼
┌───────────────────────────────────────────────────────────────┐
│                      云服务器 (Linux)                          │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  Nginx (端口 80/443)                                    │  │
│  │    ├─► /api/*  ──► FastAPI (Gunicorn/Uvicorn)         │  │
│  │    └─► /*      ──► Vue SPA (静态文件)                   │  │
│  │  ┌─────────────────────────────────────────────────────┐│  │
│  │  │  SQLite (可使用云盘同步实现多设备访问)               ││  │
│  │  └─────────────────────────────────────────────────────┘│  │
│  └─────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────┘
```

### 3.2 环境要求

#### 开发环境

| 组件 | 版本要求 |
|------|----------|
| Python | >= 3.9 |
| Node.js | >= 18 |
| npm/pnpm | >= 8 |

#### 生产环境

| 组件 | 最低配置 | 推荐配置 |
|------|----------|----------|
| CPU | 1核 | 2核 |
| 内存 | 1GB | 2GB |
| 磁盘 | 5GB | 10GB |
| 带宽 | 1Mbps | 5Mbps |

### 3.3 Docker 部署（可选）

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY backend/requirements.txt .
RUN pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制后端代码
COPY backend/ /app/

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 4. 安全设计

### 4.1 认证与授权

#### JWT 认证流程

```
1. 用户登录 → 后端验证密码 → 生成 JWT Token → 返回给前端
2. 前端存储 Token (localStorage)
3. 前端请求时在 Header 携带 Token: Authorization: Bearer <token>
4. 后端验证 Token 有效性 → 允许/拒绝请求
```

#### Token 配置

| 配置项 | 值 | 说明 |
|--------|-----|------|
| 算法 | HS256 | HMAC SHA-256 |
| 过期时间 | 7 天 | 可配置 |
| 刷新机制 | 无 | 重新登录 |

### 4.2 密码安全

- **加密算法**：bcrypt
- **盐值轮数**：12
- **密码强度**：至少 6 字符

```python
# 密码哈希示例
import bcrypt

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode(), salt).decode()

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())
```

### 4.3 数据安全

| 安全措施 | 说明 |
|----------|------|
| HTTPS | 生产环境强制使用 HTTPS |
| SQL 注入防护 | 使用 SQLAlchemy ORM 参数化查询 |
| XSS 防护 | Vue 自动转义，API 返回 JSON |
| CORS | 仅允许受信任的域名 |
| 输入验证 | Pydantic 模型验证所有输入 |

### 4.4 接口安全

```python
# API 依赖：验证用户认证
async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = get_user_by_id(user_id)
    if user is None:
        raise credentials_exception
    return user
```

---

## 5. 配置设计

### 5.1 后端配置

```python
# backend/app/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    """应用配置"""

    # 应用信息
    APP_NAME: str = "儿童自律行为管理系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # 数据库配置
    DATABASE_URL: str = "sqlite:///data/discipline.db"

    # JWT 配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_DAYS: int = 7

    # CORS 配置
    CORS_ORIGINS: list = ["http://localhost:8080", "http://localhost:5173"]

    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings():
    return Settings()
```

### 5.2 环境变量

```bash
# .env 文件示例
APP_NAME="儿童自律行为管理系统"
DEBUG=false

# 数据库（可选，默认使用 SQLite）
# DATABASE_URL=sqlite:///data/discipline.db

# JWT 密钥（生产环境必须修改）
SECRET_KEY=your-very-secret-key-change-in-production

# JWT 过期天数
ACCESS_TOKEN_EXPIRE_DAYS=7
```

### 5.3 前端配置

```typescript
// frontend/src/api/index.ts
const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const API_CONFIG = {
  baseURL: BASE_URL,
  timeout: 30000,
  endpoints: {
    auth: {
      login: '/api/auth/login',
      register: '/api/auth/register',
      logout: '/api/auth/logout',
      me: '/api/auth/me'
    },
    children: '/api/children',
    templates: (childId: number) => `/api/templates/${childId}`,
    tasks: {
      daily: (childId: number) => `/api/tasks/${childId}/daily`,
      record: (childId: number, taskId: number) =>
        `/api/tasks/${childId}/daily/${taskId}/record`
    },
    stats: {
      daily: (childId: number) => `/api/stats/${childId}/daily`,
      weekly: (childId: number) => `/api/stats/${childId}/weekly`,
      history: (childId: number) => `/api/stats/${childId}/history`
    }
  }
}
```

### 5.4 配置优先级

```
命令行参数 > 环境变量 > .env 文件 > 默认值
```

---

## 6. 项目目录结构

```
discipline-manager/               # 项目根目录
│
├── backend/                      # 后端服务
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置
│   │   ├── database.py          # 数据库连接
│   │   ├── models/              # SQLAlchemy 模型
│   │   ├── schemas/              # Pydantic 模型
│   │   ├── api/                  # API 路由
│   │   ├── services/             # 业务逻辑
│   │   └── utils/                # 工具
│   ├── tests/                    # 测试
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                     # 前端应用
│   ├── public/
│   ├── src/
│   │   ├── api/                 # API 调用
│   │   ├── components/           # 组件
│   │   ├── views/                # 页面
│   │   ├── stores/               # 状态管理
│   │   ├── router/               # 路由
│   │   └── utils/                # 工具
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── .env.example
│
├── data/                        # 数据目录
│   └── .gitkeep                 # 保持目录
│
├── docs/                        # 文档目录
│   ├── requirement/              # 需求文档
│   └── design/                   # 设计文档
│
├── README.md                    # 项目说明
├── LICENSE                      # MIT 许可证
└── .gitignore                   # Git 忽略配置
```

---

## 7. 开发规范

### 7.1 Git 提交规范

```
<type>: <subject>

<body>

<footer>
```

**Type 类型**：
- feat: 新功能
- fix: 修复 bug
- refactor: 重构
- docs: 文档更新
- test: 测试相关
- chore: 构建/工具相关

### 7.2 API 命名规范

- 资源使用复数名词：`/api/children`, `/api/tasks`
- 使用 HTTP 方法表达操作：GET/POST/PUT/DELETE
- 路径小写，用横杠分隔：`/api/task-records`

### 7.3 代码格式化

- **Python**：Black + isort
- **JavaScript/TypeScript**：Prettier
- **SQL**：保留大写关键字

---

**文档版本**：v1.0
**创建日期**：2026-03-25
**最后更新**：2026-03-25
