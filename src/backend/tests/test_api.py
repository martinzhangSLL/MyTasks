"""
API 测试用例

包含认证、孩子、模板、任务、统计模块的测试
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User
from app.models.child import Child
from app.models.daily_task import DailyTask


# ==================== 认证模块测试 ====================

@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    """AT-AUTH-001: 成功注册新用户"""
    response = await client.post("/api/auth/register", json={
        "username": "newuser",
        "password": "password123"
    })
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "user" in data
    assert data["user"]["username"] == "newuser"


@pytest.mark.asyncio
async def test_register_duplicate_username(client: AsyncClient):
    """AT-AUTH-002: 用户名已存在注册失败"""
    # 第一次注册
    await client.post("/api/auth/register", json={
        "username": "duplicate",
        "password": "password123"
    })
    # 第二次注册同一用户名
    response = await client.post("/api/auth/register", json={
        "username": "duplicate",
        "password": "password456"
    })
    assert response.status_code == 400
    assert "用户名已存在" in response.json()["detail"]


@pytest.mark.asyncio
async def test_register_invalid_username(client: AsyncClient):
    """AT-AUTH-003: 用户名格式错误注册失败"""
    response = await client.post("/api/auth/register", json={
        "username": "user@#$",
        "password": "password123"
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_short_password(client: AsyncClient):
    """AT-AUTH-004: 密码过短注册失败"""
    response = await client.post("/api/auth/register", json={
        "username": "validuser",
        "password": "12345"
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    """AT-AUTH-005: 成功登录"""
    # 先注册
    await client.post("/api/auth/register", json={
        "username": "loginuser",
        "password": "password123"
    })
    # 登录
    response = await client.post("/api/auth/login", data={
        "username": "loginuser",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    """AT-AUTH-006: 密码错误登录失败"""
    await client.post("/api/auth/register", json={
        "username": "user1",
        "password": "password123"
    })
    response = await client.post("/api/auth/login", data={
        "username": "user1",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
    assert "用户名或密码错误" in response.json()["detail"]


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """AT-AUTH-007: 用户不存在登录失败"""
    response = await client.post("/api/auth/login", data={
        "username": "nonexistent",
        "password": "password123"
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_success(client: AsyncClient, auth_token: tuple):
    """AT-AUTH-008: 成功获取当前用户信息"""
    token, user_id = auth_token
    response = await client.get("/api/auth/me", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == user_id
    assert data["username"] == "testuser"


@pytest.mark.asyncio
async def test_get_me_no_token(client: AsyncClient):
    """AT-AUTH-009: 无 token 获取用户失败"""
    response = await client.get("/api/auth/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_me_invalid_token(client: AsyncClient):
    """AT-AUTH-010: 无效 token 获取用户失败"""
    response = await client.get("/api/auth/me", headers={
        "Authorization": "Bearer invalid_token"
    })
    assert response.status_code == 401


# ==================== 孩子管理模块测试 ====================

@pytest.mark.asyncio
async def test_create_child_success(client: AsyncClient, auth_token: tuple):
    """AT-CHILD-001: 成功创建孩子"""
    token, _ = auth_token
    response = await client.post("/api/children/", json={
        "name": "小明",
        "gender": "male"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "小明"
    assert data["gender"] == "male"
    assert "child_id" in data


@pytest.mark.asyncio
async def test_create_child_unauthorized(client: AsyncClient):
    """AT-CHILD-002: 未登录创建孩子失败"""
    response = await client.post("/api/children/", json={
        "name": "小明"
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_children_success(client: AsyncClient, child_with_template: dict):
    """AT-CHILD-003: 成功获取孩子列表"""
    token = child_with_template["token"]
    response = await client.get("/api/children/", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    data = response.json()
    assert "children" in data
    assert "total" in data
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_children_empty(client: AsyncClient, auth_token: tuple):
    """AT-CHILD-004: 空孩子列表"""
    token, _ = auth_token
    response = await client.get("/api/children/", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    assert response.json()["total"] == 0


@pytest.mark.asyncio
async def test_get_child_success(client: AsyncClient, child_with_template: dict):
    """AT-CHILD-005: 成功获取孩子详情"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]
    response = await client.get(f"/api/children/{child_id}", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    assert response.json()["child_id"] == child_id


@pytest.mark.asyncio
async def test_get_child_not_found(client: AsyncClient, auth_token: tuple):
    """AT-CHILD-006: 孩子不存在"""
    token, _ = auth_token
    response = await client.get("/api/children/99999", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_child_success(client: AsyncClient, child_with_template: dict):
    """AT-CHILD-008: 成功更新孩子信息"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]
    response = await client.put(f"/api/children/{child_id}", json={
        "name": "小明 Updated"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["name"] == "小明 Updated"


@pytest.mark.asyncio
async def test_delete_child_success(client: AsyncClient, child_with_template: dict):
    """AT-CHILD-010: 成功删除孩子"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]
    response = await client.delete(f"/api/children/{child_id}", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 204


# ==================== 模板管理模块测试 ====================

@pytest.mark.asyncio
async def test_create_template_success(client: AsyncClient, child_with_template: dict):
    """AT-TPL-001: 成功创建任务模板"""
    # 模板已在 child_with_template 中创建
    assert child_with_template["template_id"] > 0
    assert len(child_with_template["template"]["items"]) == 3


@pytest.mark.asyncio
async def test_create_template_for_nonexistent_child(client: AsyncClient, auth_token: tuple):
    """AT-TPL-003: 为不存在的孩子创建模板"""
    token, _ = auth_token
    response = await client.post("/api/templates/99999", json={
        "items": [{"task_name": "测试", "score_type": "reward", "coins_per_score": 1}]
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_template_list(client: AsyncClient, child_with_template: dict):
    """AT-TPL-004: 成功获取孩子模板列表"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]
    response = await client.get(f"/api/templates/child/{child_id}", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    assert len(response.json()) >= 1


@pytest.mark.asyncio
async def test_get_template_detail(client: AsyncClient, child_with_template: dict):
    """AT-TPL-005: 成功获取模板详情"""
    token = child_with_template["token"]
    template_id = child_with_template["template_id"]
    response = await client.get(f"/api/templates/{template_id}", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    assert response.json()["template_id"] == template_id
    assert len(response.json()["items"]) == 3


@pytest.mark.asyncio
async def test_update_template_item(client: AsyncClient, child_with_template: dict):
    """AT-TPL-007: 成功更新模板项"""
    token = child_with_template["token"]
    template_id = child_with_template["template_id"]
    item_id = child_with_template["template"]["items"][0]["item_id"]
    response = await client.put(
        f"/api/templates/{template_id}/items/{item_id}",
        json={"task_name": "整理房间 Updated"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["task_name"] == "整理房间 Updated"


@pytest.mark.asyncio
async def test_delete_template_item(client: AsyncClient, child_with_template: dict):
    """AT-TPL-009: 成功删除模板项"""
    token = child_with_template["token"]
    template_id = child_with_template["template_id"]
    item_id = child_with_template["template"]["items"][0]["item_id"]
    response = await client.delete(
        f"/api/templates/{template_id}/items/{item_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 204


# ==================== 每日任务模块测试 ====================

@pytest.mark.asyncio
async def test_load_daily_tasks_success(client: AsyncClient, child_with_template: dict):
    """AT-TASK-004: 成功从模板加载每日任务"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]
    response = await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 201
    assert len(response.json()["tasks"]) == 3


@pytest.mark.asyncio
async def test_load_daily_tasks_duplicate(client: AsyncClient, child_with_template: dict):
    """AT-TASK-005: 重复加载失败"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]
    # 第一次加载
    await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })
    # 第二次加载
    response = await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 400
    assert "该日期的任务已加载" in response.json()["detail"]


@pytest.mark.asyncio
async def test_load_daily_tasks_no_template(client: AsyncClient, auth_token: tuple):
    """AT-TASK-006: 无模板加载失败"""
    token, _ = auth_token
    # 创建孩子但无模板
    response = await client.post("/api/children/", json={
        "name": "无模板孩子"
    }, headers={"Authorization": f"Bearer {token}"})
    child_id = response.json()["child_id"]

    response = await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 404
    assert "未找到任务模板" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_daily_tasks(client: AsyncClient, child_with_template: dict):
    """AT-TASK-001: 成功获取每日任务列表"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]

    # 先加载任务
    await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })

    # 获取任务
    response = await client.get(f"/api/tasks/daily/{child_id}", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    data = response.json()
    assert "tasks" in data
    assert "summary" in data
    assert len(data["tasks"]) == 3


@pytest.mark.asyncio
async def test_record_task_completion(client: AsyncClient, child_with_template: dict):
    """AT-TASK-009: 成功记录任务完成"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]

    # 加载并获取任务
    await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })
    tasks_response = await client.get(f"/api/tasks/daily/{child_id}", headers={
        "Authorization": f"Bearer {token}"
    })
    task_id = tasks_response.json()["tasks"][0]["daily_task_id"]

    # 记录完成
    response = await client.put(f"/api/tasks/daily/{task_id}/record", json={
        "completion_status": "completed",
        "score": 10
    }, headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    record = response.json()
    assert record["completion_status"] == "completed"
    assert record["score"] == 10
    # coins = score * coins_per_score = 10 * 2 = 20
    assert record["coins"] == 20


@pytest.mark.asyncio
async def test_add_optional_task(client: AsyncClient, child_with_template: dict):
    """AT-TASK-008: 成功添加可选任务"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]

    response = await client.post(f"/api/tasks/daily/{child_id}/optional", json={
        "task_name": "额外阅读",
        "score_type": "reward",
        "coins_per_score": 1
    }, headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 201
    data = response.json()
    assert data["task_name"] == "额外阅读"
    assert data["is_optional"] is True


@pytest.mark.asyncio
async def test_task_record_unauthorized(client: AsyncClient, child_with_template: dict):
    """AT-TASK-011: 无权记录其他用户的任务"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]

    # 加载任务
    await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })
    tasks_response = await client.get(f"/api/tasks/daily/{child_id}", headers={
        "Authorization": f"Bearer {token}"
    })
    task_id = tasks_response.json()["tasks"][0]["daily_task_id"]

    # 用另一个用户尝试记录
    await client.post("/api/auth/register", json={
        "username": "otheruser",
        "password": "password123"
    })
    other_login = await client.post("/api/auth/login", data={
        "username": "otheruser",
        "password": "password123"
    })
    other_token = other_login.json()["access_token"]

    response = await client.put(f"/api/tasks/daily/{task_id}/record", json={
        "completion_status": "completed",
        "score": 10
    }, headers={"Authorization": f"Bearer {other_token}"})

    assert response.status_code == 403


# ==================== 统计模块测试 ====================

@pytest.mark.asyncio
async def test_daily_statistics(client: AsyncClient, child_with_template: dict):
    """AT-STAT-001 + AT-STAT-002: 成功获取并验证当日统计"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]

    # 加载任务
    await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })

    # 获取任务列表
    tasks_response = await client.get(f"/api/tasks/daily/{child_id}", headers={
        "Authorization": f"Bearer {token}"
    })
    tasks = tasks_response.json()["tasks"]

    # 完成奖励任务
    for task in tasks[:2]:
        await client.put(f"/api/tasks/daily/{task['daily_task_id']}/record", json={
            "completion_status": "completed",
            "score": 10
        }, headers={"Authorization": f"Bearer {token}"})

    # 完成扣分任务（分值应为正数，score_type决定正负）
    await client.put(f"/api/tasks/daily/{tasks[2]['daily_task_id']}/record", json={
        "completion_status": "completed",
        "score": 5  # 分值绝对值
    }, headers={"Authorization": f"Bearer {token}"})

    # 获取统计
    response = await client.get(f"/api/statistics/daily/{child_id}", headers={
        "Authorization": f"Bearer {token}"})
    stats = response.json()

    assert stats["reward_score"] == 20  # 10 + 10
    assert stats["penalty_score"] == 5   # 5
    assert stats["coins"] == 35         # 20 + 20 + (-5) = 35 (奖励20+20，扣分-5)
    assert stats["completed_count"] == 3
    assert stats["total_count"] == 3


@pytest.mark.asyncio
async def test_weekly_statistics(client: AsyncClient, child_with_template: dict):
    """AT-STAT-003: 成功获取周统计"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]

    # 加载任务
    await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })

    response = await client.get(f"/api/statistics/weekly/{child_id}", headers={
        "Authorization": f"Bearer {token}"})
    assert response.status_code == 200

    data = response.json()
    assert "start_date" in data
    assert "end_date" in data
    assert "summary" in data
    assert "daily" in data
    assert len(data["daily"]) == 7  # 7天


@pytest.mark.asyncio
async def test_history_statistics(client: AsyncClient, child_with_template: dict):
    """AT-STAT-006: 成功获取历史统计"""
    token = child_with_template["token"]
    child_id = child_with_template["child_id"]

    # 加载任务
    await client.post(f"/api/tasks/daily/{child_id}/load", headers={
        "Authorization": f"Bearer {token}"
    })

    response = await client.get(f"/api/statistics/history/{child_id}", headers={
        "Authorization": f"Bearer {token}"})
    assert response.status_code == 200

    data = response.json()
    assert "total_reward_score" in data
    assert "total_penalty_score" in data
    assert "total_coins" in data
    assert "total_completed" in data
    assert "total_tasks" in data


# ==================== 业务场景测试 ====================

@pytest.mark.asyncio
async def test_full_workflow(client: AsyncClient):
    """BT-FLOW-001: 完整任务管理流程"""
    # 1. 注册登录
    await client.post("/api/auth/register", json={
        "username": "flowuser",
        "password": "password123"
    })
    login_response = await client.post("/api/auth/login", data={
        "username": "flowuser",
        "password": "password123"
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. 创建孩子
    child_response = await client.post("/api/children/", json={
        "name": "小红"
    }, headers=headers)
    child_id = child_response.json()["child_id"]

    # 3. 创建模板
    template_response = await client.post(f"/api/templates/{child_id}", json={
        "items": [
            {"task_name": "整理房间", "score_type": "reward", "coins_per_score": 2},
            {"task_name": "按时作业", "score_type": "reward", "coins_per_score": 2}
        ]
    }, headers=headers)
    assert template_response.status_code == 201

    # 4. 加载每日任务
    load_response = await client.post(f"/api/tasks/daily/{child_id}/load", headers=headers)
    assert load_response.status_code == 201
    assert len(load_response.json()["tasks"]) == 2

    # 5. 获取任务列表
    tasks_response = await client.get(f"/api/tasks/daily/{child_id}", headers=headers)
    tasks = tasks_response.json()["tasks"]
    assert len(tasks) == 2

    # 6. 完成任务
    for task in tasks:
        record_response = await client.put(
            f"/api/tasks/daily/{task['daily_task_id']}/record",
            json={"completion_status": "completed", "score": 10},
            headers=headers
        )
        assert record_response.status_code == 200

    # 7. 验证统计
    stats_response = await client.get(f"/api/statistics/daily/{child_id}", headers=headers)
    stats = stats_response.json()
    assert stats["completed_count"] == 2
    assert stats["total_count"] == 2
    assert stats["reward_score"] == 20
    assert stats["coins"] == 40  # 10*2 + 10*2


@pytest.mark.asyncio
async def test_multi_child_isolation(client: AsyncClient):
    """BT-MULTI-001: 多孩子数据隔离"""
    # 创建用户
    await client.post("/api/auth/register", json={
        "username": "isolateuser",
        "password": "password123"
    })
    login = await client.post("/api/auth/login", data={
        "username": "isolateuser",
        "password": "password123"
    })
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 创建两个孩子
    child_a = await client.post("/api/children/", json={"name": "A"}, headers=headers)
    child_b = await client.post("/api/children/", json={"name": "B"}, headers=headers)
    child_a_id = child_a.json()["child_id"]
    child_b_id = child_b.json()["child_id"]

    # 为 A 创建模板
    await client.post(f"/api/templates/{child_a_id}", json={
        "items": [{"task_name": "A的任务", "score_type": "reward", "coins_per_score": 1}]
    }, headers=headers)

    # 为 B 创建模板
    await client.post(f"/api/templates/{child_b_id}", json={
        "items": [{"task_name": "B的任务", "score_type": "reward", "coins_per_score": 2}]
    }, headers=headers)

    # 加载两个孩子的任务
    await client.post(f"/api/tasks/daily/{child_a_id}/load", headers=headers)
    await client.post(f"/api/tasks/daily/{child_b_id}/load", headers=headers)

    # 验证 A 的任务
    a_tasks = await client.get(f"/api/tasks/daily/{child_a_id}", headers=headers)
    assert a_tasks.json()["tasks"][0]["task_name"] == "A的任务"

    # 验证 B 的任务
    b_tasks = await client.get(f"/api/tasks/daily/{child_b_id}", headers=headers)
    assert b_tasks.json()["tasks"][0]["task_name"] == "B的任务"
