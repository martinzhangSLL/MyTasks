# 测试执行指南

## 测试环境准备

### 1. 安装依赖

```bash
cd src/backend
pip install -r requirements.txt
```

### 2. 配置测试环境

创建 `.env.test` 文件：

```env
# 测试环境配置
DEBUG=true
DATABASE_URL=sqlite+aiosqlite:///./test.db
JWT_SECRET=test-secret-key-for-testing-only-minimum-32-chars
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=168
CORS_ORIGINS=http://localhost:8080,http://localhost:5173
```

### 3. 启动测试服务器

```bash
# 在后台启动测试服务器
uvicorn app.main:app --reload --port 8000
```

---

## 单元测试执行

### 使用 curl 进行 API 测试

#### 认证模块测试

```bash
# AT-AUTH-001: 注册新用户
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "parent1", "password": "password123"}'

# AT-AUTH-005: 登录
curl -X POST "http://localhost:8000/api/auth/login" \
  -d "username=parent1&password=password123"

# AT-AUTH-008: 获取当前用户（需要 Token）
curl -X GET "http://localhost:8000/api/auth/me" \
  -H "Authorization: Bearer <token>"
```

#### 孩子管理测试

```bash
# AT-CHILD-001: 创建孩子
curl -X POST "http://localhost:8000/api/children/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "小明", "gender": "male"}'

# AT-CHILD-003: 获取孩子列表
curl -X GET "http://localhost:8000/api/children/" \
  -H "Authorization: Bearer <token>"
```

#### 模板管理测试

```bash
# AT-TPL-001: 创建模板
curl -X POST "http://localhost:8000/api/templates/1" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "items": [
      {"task_name": "整理房间", "score_type": "reward", "coins_per_score": 2, "is_required": true},
      {"task_name": "按时作业", "score_type": "reward", "coins_per_score": 2, "is_required": true},
      {"task_name": "拖延敷衍", "score_type": "penalty", "coins_per_score": 1, "is_required": true}
    ]
  }'
```

#### 每日任务测试

```bash
# AT-TASK-004: 加载每日任务
curl -X POST "http://localhost:8000/api/tasks/daily/1/load" \
  -H "Authorization: Bearer <token>"

# AT-TASK-009: 记录任务完成
curl -X PUT "http://localhost:8000/api/tasks/daily/1/record" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"completion_status": "completed", "score": 10, "remark": "表现很好"}'
```

#### 统计测试

```bash
# AT-STAT-001: 获取当日统计
curl -X GET "http://localhost:8000/api/statistics/daily/1" \
  -H "Authorization: Bearer <token>"

# AT-STAT-003: 获取周统计
curl -X GET "http://localhost:8000/api/statistics/weekly/1" \
  -H "Authorization: Bearer <token>"

# AT-STAT-006: 获取历史统计
curl -X GET "http://localhost:8000/api/statistics/history/1" \
  -H "Authorization: Bearer <token>"
```

---

## 使用 httpx 进行自动化测试

创建 `tests/test_api.py`：

```python
"""
API 自动化测试

使用 httpx 进行异步 API 测试
"""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.fixture
async def client():
    """创建测试客户端"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

@pytest.fixture
async def auth_token(client: AsyncClient):
    """获取认证 token"""
    # 注册
    await client.post("/api/auth/register", json={
        "username": "testuser",
        "password": "testpass123"
    })
    # 登录
    response = await client.post("/api/auth/login", data={
        "username": "testuser",
        "password": "testpass123"
    })
    return response.json()["access_token"]

@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient):
    """AT-AUTH-001 + AT-AUTH-005: 注册和登录"""
    # 注册
    response = await client.post("/api/auth/register", json={
        "username": "newuser",
        "password": "password123"
    })
    assert response.status_code == 201
    assert "access_token" in response.json()

    # 登录
    response = await client.post("/api/auth/login", data={
        "username": "newuser",
        "password": "password123"
    })
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_create_and_list_children(client: AsyncClient, auth_token: str):
    """AT-CHILD-001 + AT-CHILD-003: 创建和列出孩子"""
    headers = {"Authorization": f"Bearer {auth_token}"}

    # 创建孩子
    response = await client.post("/api/children/", json={
        "name": "小明",
        "gender": "male"
    }, headers=headers)
    assert response.status_code == 201
    child_id = response.json()["child_id"]

    # 列出孩子
    response = await client.get("/api/children/", headers=headers)
    assert response.status_code == 200
    assert response.json()["total"] >= 1

    return child_id

@pytest.mark.asyncio
async def test_full_workflow(client: AsyncClient):
    """BT-FLOW-001: 完整任务管理流程"""
    # 1. 注册登录
    await client.post("/api/auth/register", json={
        "username": "flowuser",
        "password": "password123"
    })
    response = await client.post("/api/auth/login", data={
        "username": "flowuser",
        "password": "password123"
    })
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. 创建孩子
    response = await client.post("/api/children/", json={
        "name": "小红"
    }, headers=headers)
    child_id = response.json()["child_id"]

    # 3. 创建模板
    response = await client.post(f"/api/templates/{child_id}", json={
        "items": [
            {"task_name": "整理房间", "score_type": "reward", "coins_per_score": 2},
            {"task_name": "按时作业", "score_type": "reward", "coins_per_score": 2}
        ]
    }, headers=headers)
    template_id = response.json()["template_id"]

    # 4. 加载每日任务
    response = await client.post(f"/api/tasks/daily/{child_id}/load", headers=headers)
    assert response.status_code == 201
    assert len(response.json()["tasks"]) == 2

    # 5. 获取任务列表
    response = await client.get(f"/api/tasks/daily/{child_id}", headers=headers)
    tasks = response.json()["tasks"]

    # 6. 完成任务
    for task in tasks:
        await client.put(f"/api/tasks/daily/{task['daily_task_id']}/record", json={
            "completion_status": "completed",
            "score": 10
        }, headers=headers)

    # 7. 验证统计
    response = await client.get(f"/api/statistics/daily/{child_id}", headers=headers)
    stats = response.json()
    assert stats["completed_count"] == 2
    assert stats["total_count"] == 2
```

运行测试：

```bash
cd src/backend
pytest tests/test_api.py -v
```

---

## 业务测试检查清单

### 场景一：完整流程 (BT-FLOW-001)

| 步骤 | 检查点 | 验证方法 |
|------|--------|----------|
| 1 | 用户注册成功 | 检查返回 token |
| 2 | 登录成功 | 检查 token 有效性 |
| 3 | 孩子创建成功 | 检查 child_id |
| 4 | 模板创建成功 | 检查 template_id 和 items 数量 |
| 5 | 任务加载成功 | 检查任务数量与模板项一致 |
| 6 | 任务查询正确 | 检查返回任务列表 |
| 7-9 | 记录完成状态 | 检查 coins 计算 (score × coins_per_score) |
| 10 | 当日统计正确 | reward_score, penalty_score, coins |
| 11 | 周统计正确 | summary 与 daily 之和一致 |

### 场景二：多孩子隔离 (BT-MULTI-001)

| 步骤 | 检查点 | 验证方法 |
|------|--------|----------|
| 1-2 | 两个孩子的模板独立 | 模板内容不同 |
| 5-6 | 任务加载互不影响 | 每个孩子的任务只包含自己的模板 |
| 9 | 列表统计独立 | today_completed/today_total 分别正确 |

---

## 性能测试要点

### 并发测试

```bash
# 使用 Apache Bench 进行并发测试
ab -n 100 -c 10 -p data.json -T "application/json" \
   http://localhost:8000/api/auth/login
```

### 响应时间基准

| 接口 | 期望响应时间 |
|------|-------------|
| `/api/auth/login` | < 500ms |
| `/api/children/` | < 300ms |
| `/api/tasks/daily/{id}` | < 500ms |
| `/api/statistics/weekly/{id}` | < 1000ms |

---

## 异常测试用例

### 网络异常

| 场景 | 预期行为 |
|------|----------|
| 服务器不可达 | 返回连接错误 |
| 请求超时 | 返回 504 Gateway Timeout |

### 数据异常

| 场景 | 预期行为 |
|------|----------|
| 发送非法 JSON | 返回 422 Unprocessable Entity |
| 缺少必需字段 | 返回 422，包含验证错误信息 |
| 字段类型错误 | 返回 422，包含验证错误信息 |
