"""
测试配置和 Fixtures

提供测试所需的共享 fixtures
"""
import pytest
import asyncio
from typing import AsyncGenerator, Generator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.models.child import Child
from app.models.template import TaskTemplate, TemplateItem
from app.services.auth import AuthService
from sqlalchemy import select


# 测试数据库 URL（内存 SQLite）
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# 测试引擎
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# 测试会话工厂
TestingSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest.fixture(scope="function")
def event_loop() -> Generator:
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """创建测试数据库会话"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestingSessionLocal() as session:
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """创建测试客户端"""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    # 禁用测试环境的限流
    app.state.limiter.reset()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
async def auth_token(client: AsyncClient, db_session: AsyncSession) -> tuple[str, int]:
    """创建认证用户并返回 token 和 user_id"""
    # 创建用户
    response = await client.post("/api/auth/register", json={
        "username": "testuser",
        "password": "testpass123"
    })
    assert response.status_code == 201
    token = response.json()["access_token"]

    # 获取用户 ID
    result = await db_session.execute(
        select(User).where(User.username == "testuser")
    )
    user = result.scalar_one()
    user_id = user.user_id

    return token, user_id


@pytest.fixture
async def child_with_template(
    client: AsyncClient,
    db_session: AsyncSession,
    auth_token: tuple[str, int]
) -> dict:
    """创建带模板的孩子"""
    token, user_id = auth_token
    headers = {"Authorization": f"Bearer {token}"}

    # 创建孩子
    response = await client.post("/api/children/", json={
        "name": "小明",
        "gender": "male"
    }, headers=headers)
    assert response.status_code == 201
    child = response.json()
    child_id = child["child_id"]

    # 创建模板
    response = await client.post(f"/api/templates/{child_id}", json={
        "items": [
            {
                "task_name": "整理房间",
                "score_type": "reward",
                "coins_per_score": 2,
                "is_required": True,
                "sort_order": 1
            },
            {
                "task_name": "按时作业",
                "score_type": "reward",
                "coins_per_score": 2,
                "is_required": True,
                "sort_order": 2
            },
            {
                "task_name": "拖延敷衍",
                "score_type": "penalty",
                "coins_per_score": 1,
                "is_required": True,
                "sort_order": 3
            }
        ]
    }, headers=headers)
    assert response.status_code == 201
    template = response.json()

    return {
        "token": token,
        "user_id": user_id,
        "child_id": child_id,
        "template_id": template["template_id"],
        "child": child,
        "template": template
    }
